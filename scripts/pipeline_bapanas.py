"""Ingestion, cleaning dan EDA data Fasilitasi Distribusi Pangan Bapanas."""
import csv
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
from pyspark.sql import SparkSession, Window, functions as F

from pipeline_minggu3 import bar_chart, save_table

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/Data Distribusi Pangan.csv"
OUT = ROOT / "output/bapanas"
URL = "https://data.badanpangan.go.id/datasetpublications/y7d/fdp_mei_2025"
HEADERS = ["No", "Tahun", "Bulan", "Komoditas", "Lokasi Asal Pasokan",
           "Provinsi Asal Pasokan", "Lokasi Tujuan Pengiriman",
           "Provinsi Tujuan Pengiriman", "Volume", "Satuan"]
NAMES = ["no_sumber", "tahun", "nama_bulan", "komoditas", "lokasi_asal",
         "provinsi_asal", "lokasi_tujuan", "provinsi_tujuan", "volume_kg", "satuan"]
MONTHS = ["januari", "februari", "maret", "april", "mei", "juni", "juli",
          "agustus", "september", "oktober", "november", "desember"]
NUMBERS = ["no_sumber", "tahun", "bulan", "volume_kg"]
TEXT = ["komoditas", "lokasi_asal", "provinsi_asal", "lokasi_tujuan",
        "provinsi_tujuan", "satuan"]


def clean_data(raw):
    df = raw
    for name in NAMES:
        df = df.withColumn(name, F.trim(F.regexp_replace(F.col(name), r"\s+", " ")))
    df = df.withColumn("nama_bulan", F.lower("nama_bulan"))
    df = df.withColumn("satuan", F.lower("satuan"))
    month_map = F.create_map(*[v for i, m in enumerate(MONTHS, 1)
                               for v in (F.lit(m), F.lit(i))])
    df = df.withColumn("bulan", month_map[F.col("nama_bulan")])
    # Simpan nilai mentah untuk menjelaskan kegagalan konversi.
    df = df.withColumn("volume_asli", F.col("volume_kg"))
    numeric_bad = F.lit(False)
    for name in ("no_sumber", "tahun", "volume_kg"):
        df = df.withColumn("_ok_" + name, F.coalesce(F.col(name).rlike(r"^[0-9]+$"), F.lit(False)))
        df = df.withColumn(name, F.expr(f"try_cast(`{name}` as bigint)"))
        numeric_bad = numeric_bad | ~F.col("_ok_" + name) | F.col(name).isNull()
    df = df.withColumn("_numeric_bad", numeric_bad).drop(
        *["_ok_" + name for name in ("no_sumber", "tahun", "volume_kg")])
    df = df.withColumn("komoditas", F.initcap("komoditas"))
    missing = F.lit(False)
    for name in TEXT:
        missing = missing | F.col(name).isNull() | (F.col(name) == "")
    # Baris identik setelah normalisasi dihapus. Nomor yang berkonflik ditolak.
    df = df.dropDuplicates().withColumn("_count", F.count("*").over(Window.partitionBy("no_sumber")))
    invalid = F.concat_ws(" | ",
        F.when(missing, "kolom wajib kosong"),
        F.when(F.col("_numeric_bad") | (F.col("volume_kg") < 0), "angka tidak valid"),
        F.when(F.col("bulan").isNull() | ~F.col("tahun").between(1900, 2100), "periode tidak valid"),
        F.when(F.col("satuan") != "kg", "satuan bukan kg"),
        F.when(F.col("_count") > 1, "nomor sumber berkonflik"))
    df = df.withColumn("alasan", invalid).drop("_count", "_numeric_bad", "nama_bulan")
    return df.withColumn("periode_bulan", F.when(
        F.col("tahun").between(1900, 2100) & F.col("bulan").between(1, 12),
        F.make_date(F.col("tahun").cast("int"), F.col("bulan"), F.lit(1))))


def write_parquet(frame, path, rejected=False):
    if frame.count() > 100_000:
        raise ValueError("Ekspor lokal dibatasi 100.000 baris.")
    schema = pa.schema([(n, pa.int64()) for n in NUMBERS] +
                       [(n, pa.string()) for n in TEXT] +
                       [("volume_asli", pa.string()), ("periode_bulan", pa.date32())] +
                       ([("alasan", pa.string())] if rejected else []))
    selected = frame.select(*schema.names)
    table = pa.Table.from_pylist([r.asDict() for r in selected.collect()], schema=schema)
    tmp = path.with_suffix(".tmp")
    pq.write_table(table, tmp, compression="snappy")
    tmp.replace(path)


def main():
    with SOURCE.open(encoding="utf-8-sig", newline="") as f:
        if next(csv.reader(f), None) != HEADERS:
            raise ValueError("Header CSV Bapanas tidak sesuai.")
    OUT.mkdir(parents=True, exist_ok=True)
    os.environ["PYSPARK_PYTHON"] = sys.executable
    spark = (SparkSession.builder.master("local[2]").appName("Bapanas-Distribusi")
             .config("spark.sql.shuffle.partitions", "2").getOrCreate())
    try:
        spark.sparkContext.setLogLevel("ERROR")
        raw = (spark.read.option("header", True).option("multiLine", True)
               .option("mode", "FAILFAST").schema(", ".join(n + " string" for n in NAMES))
               .csv(SOURCE.as_posix()).cache())
        raw_count = raw.count()
        checked = clean_data(raw).cache()
        checked_count = checked.count()
        good = checked.filter(F.col("alasan") == "").drop("alasan").cache()
        bad = checked.filter(F.col("alasan") != "")
        good_count, bad_count = good.count(), bad.count()
        if not good_count:
            raise ValueError("Tidak ada data valid.")
        write_parquet(good, OUT / "distribusi_bersih.parquet")
        write_parquet(bad, OUT / "ditolak.parquet", rejected=True)
        clean = spark.read.parquet((OUT / "distribusi_bersih.parquet").as_posix()).cache()
        rice = clean.filter(F.lower("komoditas") == "beras").cache()
        rice_count = rice.count()
        if not rice_count:
            raise ValueError("Tidak ada data beras untuk EDA.")
        monthly = rice.groupBy("periode_bulan").agg(
            F.sum("volume_kg").alias("volume_kg"), F.count("*").alias("jumlah_baris")
        ).orderBy("periode_bulan").collect()
        regions = rice.groupBy("provinsi_tujuan").agg(F.sum("volume_kg").alias("volume_kg")
            ).orderBy(F.desc("volume_kg"), "provinsi_tujuan").collect()
        routes = rice.groupBy("provinsi_asal", "provinsi_tujuan").agg(
            F.sum("volume_kg").alias("volume_kg")
        ).orderBy(F.desc("volume_kg"), "provinsi_asal", "provinsi_tujuan").collect()
        save_table(OUT / "beras_bulanan.csv", ["periode_bulan", "volume_kg", "jumlah_baris"], monthly)
        save_table(OUT / "beras_provinsi_tujuan.csv", ["provinsi_tujuan", "volume_kg"], regions)
        save_table(OUT / "beras_rute_provinsi.csv", ["provinsi_asal", "provinsi_tujuan", "volume_kg"], routes)
        bar_chart(OUT / "beras_bulanan.svg", "Volume beras per bulan",
                  [(str(r[0])[:7], r[1]) for r in monthly], "kg")
        bar_chart(OUT / "beras_tujuan.svg", "Volume beras menurut provinsi tujuan",
                  [(r[0], r[1]) for r in regions], "kg")
        total = sum(r[1] for r in monthly)
        meta = {"sumber": URL, "file": SOURCE.name,
                "sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                "waktu_utc": datetime.now(timezone.utc).isoformat(), "spark": spark.version,
                "baris_masuk": raw_count, "duplikat_dihapus": raw_count-checked_count,
                "baris_valid": good_count, "baris_ditolak": bad_count,
                "baris_beras": rice_count, "volume_beras_kg": total}
        (OUT / "metadata.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
        report = ["# EDA distribusi beras Bapanas", "",
                  f"Sumber resmi FDP Mei 2025: {URL}", "",
                  f"- Baris masuk {raw_count}, valid {good_count}, ditolak {bad_count}, duplikat {raw_count-checked_count}.",
                  f"- Beras {rice_count} baris dengan total {total:,} kg ({total/1000:,.3f} ton).",
                  f"- Provinsi tujuan terbesar dalam data ini {regions[0][0]} dengan {regions[0][1]:,} kg.",
                  "", "## Grafik", "", "![Bulanan](beras_bulanan.svg)", "",
                  "![Tujuan](beras_tujuan.svg)", "", "## Batas interpretasi", "",
                  "Data mencatat volume melalui program Fasilitasi Distribusi Pangan. Periode hanya setingkat bulan. "
                  "Tanggal pada periode_bulan adalah penanda awal bulan untuk pengelompokan. "
                  "Data tidak memuat saldo atau identitas gudang Bulog. Angka tidak mewakili seluruh distribusi nasional."]
        (OUT / "laporan_eda.md").write_text("\n".join(report)+"\n", encoding="utf-8")
        print(json.dumps(meta, indent=2, ensure_ascii=False))
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
