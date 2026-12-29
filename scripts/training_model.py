from pyspark.sql import SparkSession, Window, functions as F
from pyspark.ml.feature import VectorAssembler
from pyspark.ml.regression import LinearRegression

spark = SparkSession.builder.appName("training").getOrCreate()
data = spark.read.csv("Proyek_Minggu_3/data/transaksi_sintetis.csv", header=True, inferSchema=True)
harian = data.groupBy("tanggal").agg(F.sum("penyaluran_ton").alias("keluar"))

# Fitur: penyaluran 1 hari lalu, 7 hari lalu, dan rata-rata 7 hari sebelumnya
w = Window.orderBy("tanggal")
df = (harian.withColumn("lag1", F.lag("keluar", 1).over(w))
      .withColumn("lag7", F.lag("keluar", 7).over(w))
      .withColumn("ma7", F.avg("keluar").over(w.rowsBetween(-7, -1)))
      .dropna())
df = VectorAssembler(inputCols=["lag1", "lag7", "ma7"], outputCol="fitur").transform(df)

# 7 hari terakhir untuk uji, sisanya untuk latih
batas = df.orderBy(F.col("tanggal").desc()).limit(7).agg(F.min("tanggal")).first()[0]
latih, uji = df.filter(F.col("tanggal") < batas), df.filter(F.col("tanggal") >= batas)
model = LinearRegression(featuresCol="fitur", labelCol="keluar").fit(latih)
hasil = model.transform(uji).orderBy("tanggal")
hasil.select("tanggal", "keluar", "ma7", "prediction").show()

print("Data latih:", latih.count(), "hari | Data uji:", uji.count(), "hari")
for nama, kolom in (("Regresi Linear", "prediction"), ("Moving Average 7", "ma7"), ("Naif", "lag1")):
    galat = F.col("keluar") - F.col(kolom)
    m = hasil.agg(F.avg(F.abs(galat)), F.sqrt(F.avg(galat * galat))).first()
    print(f"{nama}: MAE={m[0]:.2f} RMSE={m[1]:.2f}")
spark.stop()
