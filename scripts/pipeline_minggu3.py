"""Ingestion, pembersihan, dan EDA batch untuk transaksi beras sintetis."""
import argparse
import csv
import hashlib
import json
import os
import shutil
import sys
from datetime import datetime, timezone
from html import escape
from pathlib import Path

from pyspark.sql import SparkSession, Window, functions as F
import pyarrow as pa
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ["id_transaksi", "tanggal", "id_gudang", "nama_gudang", "wilayah_gudang",
          "wilayah_tujuan", "jenis_beras", "stok_awal_ton", "penerimaan_ton",
          "penyaluran_ton", "stok_akhir_ton", "sumber"]
VOLUMES = FIELDS[7:11]


def clean_data(raw):
    normalized = raw
    for name in FIELDS:
        normalized = normalized.withColumn(name, F.trim(F.regexp_replace(F.col(name), r"\s+", " ")))
    for name in ("id_gudang",):
        normalized = normalized.withColumn(name, F.upper(F.col(name)))
    normalized = normalized.withColumn("jenis_beras", F.initcap("jenis_beras"))
    normalized = normalized.withColumn("sumber", F.lower("sumber"))
    for name in ("nama_gudang", "wilayah_gudang", "wilayah_tujuan"):
        normalized = normalized.withColumn(name, F.when(
            F.lower(F.col(name)) == "dki jakarta", F.lit("DKI Jakarta")
        ).otherwise(F.initcap(F.col(name))))
    distinct = normalized.dropDuplicates(FIELDS)
    # ID yang memiliki dua versi berbeda ditolak seluruhnya.
    distinct = distinct.withColumn("_id_count", F.count("*").over(Window.partitionBy("id_transaksi")))
    invalid_number = F.lit(False)
    for name in VOLUMES:
        invalid_number = invalid_number | ~F.coalesce(F.col(name).rlike(r"^[0-9]+$"), F.lit(False))
        distinct = distinct.withColumn(name, F.expr(f"try_cast(`{name}` as bigint)"))
    distinct = distinct.withColumn("tanggal", F.expr("try_cast(tanggal as date)"))
    missing = F.lit(False)
    for name in FIELDS:
        missing = missing | F.col(name).isNull() | (F.col(name).cast("string") == "")
    negative = F.lit(False)
    for name in VOLUMES:
        negative = negative | (F.col(name) < 0)
    balance = F.col("stok_awal_ton") + F.col("penerimaan_ton") - F.col("penyaluran_ton")
    reason = F.concat_ws(" | ",
        F.when(missing, "kolom kosong atau tipe tidak valid"),
        F.when(invalid_number | negative, "volume tidak valid"),
        F.when(F.col("_id_count") > 1, "ID memiliki versi berbeda"),
        F.when(balance != F.col("stok_akhir_ton"), "saldo tidak sesuai"))
    return distinct.withColumn("alasan", reason)


def save_table(path, headers, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)


def save_local_parquet(frame, path, count, rejected=False):
    # Untuk dataset kelas yang kecil, Spark menghitung data dan Arrow menulis file lokal.
    if count > 100_000:
        raise ValueError("Ekspor lokal dibatasi 100.000 baris. Gunakan storage Spark untuk data besar.")
    schema = pa.schema([
        (name, pa.date32() if name == "tanggal" else
         pa.int64() if name in VOLUMES else pa.string()) for name in FIELDS
    ] + ([("alasan", pa.string())] if rejected else []))
    table = pa.Table.from_pylist([row.asDict() for row in frame.collect()], schema=schema)
    temporary = path.with_suffix(".tmp")
    pq.write_table(table, temporary, compression="snappy")
    temporary.replace(path)


def bar_chart(path, title, rows, unit):
    width, height = 880, max(170, 90 + 42 * len(rows))
    maximum = max((float(v) for _, v in rows), default=1) or 1
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">',
             '<rect width="100%" height="100%" fill="#f5f8fa"/>',
             f'<text x="20" y="32" font-family="Arial" font-size="20" fill="#173f55">{escape(title)}</text>']
    for i, (label, value) in enumerate(rows):
        y = 55 + i * 42
        length = 455 * float(value) / maximum
        parts += [f'<text x="20" y="{y+20}" font-family="Arial" font-size="14">{escape(str(label))}</text>',
                  f'<rect x="260" y="{y}" width="{length:.1f}" height="27" rx="3" fill="#257797"/>',
                  f'<text x="{270+length:.1f}" y="{y+19}" font-family="Arial" font-size="13">{value:,} {escape(unit)}</text>']
    path.write_text("".join(parts) + "</svg>", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=ROOT / "data/transaksi_sintetis.csv")
    args = parser.parse_args()
    with args.input.open(encoding="utf-8-sig", newline="") as f:
        if next(csv.reader(f), None) != FIELDS:
            raise ValueError("Header CSV harus sesuai skema proyek.")
    raw_dir = ROOT / "data/raw"
    curated = ROOT / "data/curated"
    out = ROOT / "output/eda"
    for p in (raw_dir, curated, out):
        p.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(args.input.read_bytes()).hexdigest()
    snapshot = raw_dir / f"transaksi_{digest[:16]}.csv"
    if not snapshot.exists():
        shutil.copy2(args.input, snapshot)
    os.environ["PYSPARK_PYTHON"] = sys.executable
    spark = (SparkSession.builder.master("local[2]").appName("Bulog-Minggu-3")
             .config("spark.sql.shuffle.partitions", "2").getOrCreate())
    try:
        spark.sparkContext.setLogLevel("ERROR")
        raw = (spark.read.option("header", True).option("mode", "FAILFAST")
               .schema(", ".join(f"`{name}` string" for name in FIELDS))
               .csv(snapshot.as_posix()).cache())
        raw_count = raw.count()
        checked = clean_data(raw).cache()
        distinct_count = checked.count()
        good = checked.filter(F.col("alasan") == "").drop("_id_count", "alasan").cache()
        bad = checked.filter(F.col("alasan") != "").drop("_id_count")
        valid_count, rejected_count = good.count(), bad.count()
        if valid_count == 0:
            raise ValueError("Tidak ada data valid untuk EDA.")
        save_local_parquet(good, curated / "transaksi.parquet", valid_count)
        save_local_parquet(bad, curated / "ditolak.parquet", rejected_count, rejected=True)
        # Baca kembali hasil penyimpanan untuk memastikan output dapat digunakan.
        clean = spark.read.parquet((curated / "transaksi.parquet").as_posix()).cache()
        assert clean.count() == valid_count
        daily = clean.groupBy("tanggal").agg(
            F.sum("stok_akhir_ton").alias("stok_akhir_ton"),
            F.sum("penerimaan_ton").alias("penerimaan_ton"),
            F.sum("penyaluran_ton").alias("penyaluran_ton")).orderBy("tanggal").collect()
        monthly = clean.withColumn("bulan", F.date_format("tanggal", "yyyy-MM")).groupBy("bulan").agg(
            F.sum("penerimaan_ton").alias("penerimaan_ton"),
            F.sum("penyaluran_ton").alias("penyaluran_ton")).orderBy("bulan").collect()
        regions = clean.groupBy("wilayah_tujuan").agg(
            F.sum("penyaluran_ton").alias("penyaluran_ton")).orderBy(
                F.desc("penyaluran_ton"), "wilayah_tujuan").collect()
        latest = (clean.withColumn("_rank", F.row_number().over(
            Window.partitionBy("id_gudang", "jenis_beras").orderBy(F.desc("tanggal"), "id_transaksi")))
            .filter("_rank = 1").drop("_rank"))
        warehouses = latest.groupBy("id_gudang", "nama_gudang").agg(
            F.sum("stok_akhir_ton").alias("stok_akhir_ton")).orderBy("id_gudang").collect()
        latest_date = latest.agg(F.max("tanggal")).first()[0]
        latest_on_date = clean.filter(F.col("tanggal") == F.lit(latest_date)).agg(
            F.sum("stok_akhir_ton")).first()[0]
        stock_stats = clean.agg(F.min("stok_akhir_ton"), F.max("stok_akhir_ton"),
                                F.avg("stok_akhir_ton")).first()
        save_table(out / "harian.csv", ["tanggal", "stok_akhir_ton", "penerimaan_ton", "penyaluran_ton"], daily)
        save_table(out / "bulanan.csv", ["bulan", "penerimaan_ton", "penyaluran_ton"], monthly)
        save_table(out / "wilayah.csv", ["wilayah_tujuan", "penyaluran_ton"], regions)
        save_table(out / "stok_terakhir.csv", ["id_gudang", "nama_gudang", "stok_akhir_ton"], warehouses)
        bar_chart(out / "distribusi_wilayah.svg", "Penyaluran menurut wilayah tujuan",
                  [(r[0], r[1]) for r in regions], "ton")
        bar_chart(out / "stok_gudang.svg", "Stok terakhir per gudang",
                  [(r[1], r[2]) for r in warehouses], "ton")
        bar_chart(out / "tren_bulanan.svg", "Penyaluran bulanan",
                  [(r[0], r[2]) for r in monthly], "ton")
        meta = {"waktu_utc": datetime.now(timezone.utc).isoformat(), "sha256": digest,
                "snapshot": str(snapshot.relative_to(ROOT)), "baris_masuk": raw_count,
                "duplikat_identik_dihapus": raw_count - distinct_count,
                "baris_valid": valid_count, "baris_ditolak": rejected_count,
                "spark": spark.version}
        (out / "metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
        total_in = sum(r[1] for r in monthly)
        total_out = sum(r[2] for r in monthly)
        lines = ["# EDA awal transaksi beras", "",
                 "Data sintetis untuk pembelajaran. Temuan tidak menggambarkan kondisi aktual Bulog.", "",
                 f"- Periode data harian {daily[0][0]} sampai {daily[-1][0]}.",
                 f"- Baris masuk {raw_count}, duplikat identik {raw_count-distinct_count}, valid {valid_count}, ditolak {rejected_count}.",
                 f"- Total penerimaan {total_in:,} ton dan penyaluran {total_out:,} ton.",
                 f"- Stok pada {latest_date} sebesar {latest_on_date:,} ton.",
                 f"- Stok akhir per baris berkisar {stock_stats[0]:,}–{stock_stats[1]:,} ton, rata-rata {stock_stats[2]:.2f} ton.",
                 f"- Tujuan dengan penyaluran terbesar {regions[0][0]}, sebesar {regions[0][1]:,} ton.", "",
                 "## Grafik", "", "![Distribusi wilayah](distribusi_wilayah.svg)", "",
                 "![Stok gudang](stok_gudang.svg)", "", "![Tren bulanan](tren_bulanan.svg)", "",
                 "## Catatan metode", "",
                 "Penyaluran dijumlahkan sepanjang periode. Stok gudang memakai saldo terakhir tiap jenis beras, sehingga saldo harian tidak dijumlahkan lintas waktu. Bulan terakhir pada dataset dapat berupa periode parsial. Baris gagal validasi disimpan di data/curated/ditolak.parquet."]
        (out / "laporan_eda.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(json.dumps(meta, indent=2))
        print(f"EDA tersedia di {out}")
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
