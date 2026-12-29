"""Uji aturan pembersihan dengan data sengaja bermasalah."""
import os
import sys
from pyspark.sql import SparkSession, functions as F
from pipeline_minggu3 import FIELDS, clean_data

os.environ["PYSPARK_PYTHON"] = sys.executable
spark = (SparkSession.builder.master("local[2]").appName("Bulog-Cleaning-Test")
         .config("spark.sql.shuffle.partitions", "2").getOrCreate())
try:
    spark.sparkContext.setLogLevel("ERROR")
    base = ["A", "2026-11-01", "G01", "Gudang Contoh", "DKI Jakarta",
            "Jawa Tengah", "Medium", "100", "20", "10", "110", "sintetis"]
    def change(**changes):
        row = base.copy()
        for key, value in changes.items():
            row[FIELDS.index(key)] = value
        return row
    rows = [base, change(nama_gudang="  Gudang   Contoh  "),
            change(id_transaksi="C"), change(id_transaksi="C", penerimaan_ton="21", stok_akhir_ton="111"),
            change(id_transaksi="I", penerimaan_ton="abc"),
            change(id_transaksi="D", tanggal="bukan-tanggal"),
            change(id_transaksi="B", stok_akhir_ton="999"),
            change(id_transaksi="N", penyaluran_ton="-1")]
    checked = clean_data(spark.createDataFrame(rows, FIELDS)).cache()
    assert checked.count() == 7
    assert checked.filter(F.col("alasan") == "").count() == 1
    assert checked.filter(F.col("alasan") != "").count() == 6
    print("LULUS uji cleaning: 1 duplikat identik dihapus, 1 valid, 6 ditolak.")
finally:
    spark.stop()
