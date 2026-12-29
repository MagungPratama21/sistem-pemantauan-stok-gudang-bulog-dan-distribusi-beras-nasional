from datetime import datetime
import pymysql
from pyspark.sql import SparkSession, Window, functions as F

spark = (SparkSession.builder.appName("consumer-stok")
         .config("spark.jars.packages", "org.apache.spark:spark-sql-kafka-0-10_2.13:4.2.1")
         .getOrCreate())

# 1. Baca dari Kafka
skema = ("id_transaksi STRING, tanggal STRING, id_gudang STRING, "
         "penyaluran_ton STRING, stok_akhir_ton STRING")
data = (spark.read.format("kafka")
        .option("kafka.bootstrap.servers", "localhost:9092")
        .option("subscribe", "stok-beras").load()
        .select(F.from_json(F.col("value").cast("string"), skema).alias("d")).select("d.*")
        .dropDuplicates(["id_transaksi"])
        .withColumn("tanggal", F.to_date("tanggal"))
        .withColumn("keluar", F.col("penyaluran_ton").cast("double"))
        .withColumn("stok", F.col("stok_akhir_ton").cast("double")))

# 2. Agregasi harian, rata-rata penyaluran 7 hari, status
harian = data.groupBy("id_gudang", "tanggal").agg(F.sum("stok").alias("stok"),
                                                  F.sum("keluar").alias("keluar"))
w = Window.partitionBy("id_gudang").orderBy(F.col("tanggal").desc())
akhir = (harian.withColumn("urut", F.row_number().over(w)).filter("urut <= 7")
         .groupBy("id_gudang")
         .agg(F.max("tanggal").alias("tanggal"), F.avg("keluar").alias("laju"),
              F.max(F.when(F.col("urut") == 1, F.col("stok"))).alias("stok"))
         .withColumn("cakupan", F.when(F.col("laju") > 0, F.col("stok") / F.col("laju")))
         .orderBy("id_gudang"))
akhir.show()
hasil = akhir.collect()

# 3. Simpan ke MySQL
db = pymysql.connect(host="127.0.0.1", user="root", password="", database="pantau_pangan")
c = db.cursor()
c.execute("DELETE h FROM hasil_analisis h JOIN proses_data p ON p.id=h.proses_id "
          "WHERE p.nama_proses='kafka_pyspark'")
now = datetime.now()
c.execute("INSERT INTO proses_data(nama_proses,sumber,mulai_pada,selesai_pada,jumlah_masuk,"
          "jumlah_berhasil,status) VALUES('kafka_pyspark','kafka',%s,%s,%s,%s,'selesai')",
          (now, now, data.count(), data.count()))
proses = c.lastrowid
for r in hasil:
    c.execute("SELECT id FROM gudang WHERE kode=%s", (r.id_gudang,))
    gudang = c.fetchone()[0]
    kritis = r.stok < 100 or (r.cakupan is not None and r.cakupan < 7)
    jenis = "stok_kritis" if kritis else "agregasi_stok"
    for metrik, nilai, satuan in (("stok_kafka", r.stok, "ton"), ("cakupan_kafka", r.cakupan, "hari")):
        c.execute("INSERT INTO hasil_analisis(proses_id,jenis_analisis,gudang_id,metrik,nilai,satuan,"
                  "periode_awal,periode_akhir) VALUES(%s,%s,%s,%s,%s,%s,%s,%s)",
                  (proses, jenis, gudang, metrik, nilai, satuan, r.tanggal, r.tanggal))
db.commit()
print("Total stok:", sum(r.stok for r in hasil), "ton. Tersimpan ke MySQL.")
spark.stop()
