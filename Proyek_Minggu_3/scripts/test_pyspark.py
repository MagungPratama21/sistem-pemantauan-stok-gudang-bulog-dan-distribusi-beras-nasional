"""Smoke test PySpark lokal menggunakan dataset sintetis proyek."""
from pathlib import Path
from pyspark.sql import SparkSession, functions as F, types as T

ROOT = Path(__file__).resolve().parents[1]
schema = T.StructType([
    T.StructField("id_transaksi", T.StringType()),
    T.StructField("tanggal", T.DateType()),
    T.StructField("id_gudang", T.StringType()),
    T.StructField("nama_gudang", T.StringType()),
    T.StructField("wilayah_gudang", T.StringType()),
    T.StructField("wilayah_tujuan", T.StringType()),
    T.StructField("jenis_beras", T.StringType()),
    *[T.StructField(name, T.IntegerType()) for name in (
        "stok_awal_ton", "penerimaan_ton", "penyaluran_ton", "stok_akhir_ton")],
    T.StructField("sumber", T.StringType()),
])
spark = (SparkSession.builder.master("local[2]").appName("Bulog-Synthetic-Smoke")
         .config("spark.sql.shuffle.partitions", "2").getOrCreate())
try:
    spark.sparkContext.setLogLevel("ERROR")
    df = spark.read.option("header", True).option("mode", "FAILFAST").schema(schema).csv(
        (ROOT / "data/transaksi_sintetis.csv").as_posix())
    count = df.count()
    distinct = df.select("id_transaksi").distinct().count()
    invalid = df.filter(
        F.col("stok_akhir_ton").isNull() |
        (F.col("stok_awal_ton") + F.col("penerimaan_ton") -
         F.col("penyaluran_ton") != F.col("stok_akhir_ton"))
    ).count()
    totals = df.agg(F.sum("penerimaan_ton").alias("masuk"),
                    F.sum("penyaluran_ton").alias("keluar")).first()
    assert count == 720 and distinct == 720 and invalid == 0
    assert totals["masuk"] == 9890 and totals["keluar"] == 11921
    print(f"LULUS PySpark {spark.version}: {count} baris, {distinct} ID unik, {invalid} saldo salah.")
    print(f"Penerimaan {totals['masuk']} ton, penyaluran {totals['keluar']} ton.")
finally:
    spark.stop()
