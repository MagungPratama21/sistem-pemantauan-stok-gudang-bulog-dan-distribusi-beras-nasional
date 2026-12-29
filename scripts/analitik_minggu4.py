"""Agregasi stok, peringatan, evaluasi moving average dan distribusi Bapanas."""
import csv
import json
import math
import os
import sys
from datetime import date, timedelta
from pathlib import Path

from pyspark.sql import SparkSession, Window, functions as F
from pipeline_minggu3 import FIELDS, clean_data as clean_stock, save_table, bar_chart
from pipeline_bapanas import (SOURCE as BAPANAS, URL, NAMES as B_NAMES,
                              clean_data as clean_bapanas)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output/analitik_minggu4"
STOCK_LIMIT = 100
COVER_LIMIT = 7
WINDOW = 7
HORIZON = 7
HOLDOUT = 7


def csv_input(spark, path, names):
    return (spark.read.option("header", True).option("multiLine", True)
            .option("mode", "FAILFAST").schema(", ".join(n + " string" for n in names))
            .csv(path.as_posix()))


def line_chart(path, history, forecast):
    points = [(str(r["tanggal"]), float(r["penyaluran_ton"])) for r in history]
    future = [(str(d), float(v)) for d, v in forecast]
    all_values = [v for _, v in points + future]
    maximum = max(all_values, default=1) * 1.15 or 1
    width, height, left, top, plot_w, plot_h = 900, 350, 70, 45, 780, 240
    def xy(i, v):
        return left + i * plot_w / max(1, len(all_values)-1), top + plot_h * (1-v/maximum)
    def poly(seq, start):
        return " ".join(f"{x:.1f},{y:.1f}" for x, y in
                        (xy(i+start, v) for i, (_, v) in enumerate(seq)))
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">',
             '<rect width="100%" height="100%" fill="#f5f8fa"/>',
             '<text x="20" y="26" font-family="Arial" font-size="20" fill="#173f55">Penyaluran harian dan prediksi 7 hari</text>']
    for i in range(5):
        v = maximum*i/4
        _, y = xy(0, v)
        parts.append(f'<path d="M{left} {y:.1f}h{plot_w}" stroke="#d5dfe4"/>')
        parts.append(f'<text x="8" y="{y+4:.1f}" font-family="Arial" font-size="12">{v:.0f} t</text>')
    parts.append(f'<polyline points="{poly(points,0)}" fill="none" stroke="#257797" stroke-width="2"/>')
    parts.append(f'<polyline points="{poly(points[-1:]+future,len(points)-1)}" fill="none" stroke="#c65d32" stroke-width="3" stroke-dasharray="6 4"/>')
    parts.append(f'<text x="{left}" y="310" font-family="Arial" font-size="12">{points[0][0]}</text>')
    parts.append(f'<text x="{left+plot_w}" y="310" text-anchor="end" font-family="Arial" font-size="12">{future[-1][0]}</text>')
    parts.append('<text x="70" y="337" font-family="Arial" font-size="13" fill="#257797">Biru: historis</text><text x="230" y="337" font-family="Arial" font-size="13" fill="#c65d32">Jingga: prediksi</text></svg>')
    path.write_text("".join(parts), encoding="utf-8")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    os.environ["PYSPARK_PYTHON"] = sys.executable
    spark = (SparkSession.builder.master("local[2]").appName("Bulog-Analitik-Minggu4")
             .config("spark.sql.shuffle.partitions", "2").getOrCreate())
    try:
        spark.sparkContext.setLogLevel("ERROR")
        raw = csv_input(spark, ROOT / "data/transaksi_sintetis.csv", FIELDS)
        checked = clean_stock(raw).cache()
        if checked.filter(F.col("alasan") != "").count():
            raise ValueError("Data stok memiliki baris tidak valid. Periksa sumber sebelum analisis.")
        stock = checked.drop("alasan", "_id_count").cache()
        daily = stock.groupBy("tanggal", "id_gudang", "nama_gudang", "wilayah_gudang").agg(
            F.sum("stok_akhir_ton").alias("stok_akhir_ton"),
            F.sum("penerimaan_ton").alias("penerimaan_ton"),
            F.sum("penyaluran_ton").alias("penyaluran_ton"))
        w = Window.partitionBy("id_gudang").orderBy("tanggal").rowsBetween(-WINDOW+1, 0)
        coverage = (daily.withColumn("_n", F.count("*").over(w))
                    .withColumn("laju_7h_ton_per_hari", F.when(F.col("_n") == WINDOW,
                         F.avg("penyaluran_ton").over(w)))
                    .withColumn("days_of_stock_coverage", F.when(
                        F.col("laju_7h_ton_per_hari") > 0,
                        F.col("stok_akhir_ton") / F.col("laju_7h_ton_per_hari")))
                    .withColumn("status", F.when(
                        (F.col("stok_akhir_ton") < STOCK_LIMIT) |
                        (F.col("days_of_stock_coverage") < COVER_LIMIT), "KRITIS")
                        .when(F.col("laju_7h_ton_per_hari") == 0, "TANPA_PENYALURAN")
                        .when(F.col("_n") < WINDOW, "RIWAYAT_PENDEK")
                        .otherwise("NORMAL")).drop("_n").cache())
        latest_date = coverage.agg(F.max("tanggal")).first()[0]
        latest = coverage.filter(F.col("tanggal") == F.lit(latest_date)).orderBy("id_gudang").collect()
        history = stock.groupBy("tanggal").agg(
            F.sum("stok_akhir_ton").alias("stok_akhir_ton"),
            F.sum("penyaluran_ton").alias("penyaluran_ton")).orderBy("tanggal").collect()
        if len(history) < WINDOW + HOLDOUT:
            raise ValueError("Riwayat tidak cukup untuk evaluasi moving average.")
        if any(history[i]["tanggal"] - history[i-1]["tanggal"] != timedelta(days=1)
               for i in range(1, len(history))):
            raise ValueError("Riwayat harian memiliki tanggal kosong.")
        save_table(OUT / "stok_gudang_harian.csv",
                   ["tanggal", "id_gudang", "nama_gudang", "wilayah_gudang", "stok_akhir_ton",
                    "penerimaan_ton", "penyaluran_ton", "laju_7h_ton_per_hari",
                    "days_of_stock_coverage", "status"],
                   coverage.orderBy("tanggal", "id_gudang").collect())
        save_table(OUT / "peringatan_terakhir.csv",
                   ["tanggal", "id_gudang", "nama_gudang", "wilayah_gudang", "stok_akhir_ton",
                    "penerimaan_ton", "penyaluran_ton", "laju_7h_ton_per_hari",
                    "days_of_stock_coverage", "status"], latest)

        # Evaluasi satu langkah. Setiap prediksi hanya memakai hari sebelum tanggal target.
        evaluation = []
        values = [float(r["penyaluran_ton"]) for r in history]
        for i in range(len(values)-HOLDOUT, len(values)):
            ma = sum(values[i-WINDOW:i]) / WINDOW
            evaluation.append((history[i]["tanggal"], values[i], ma, values[i-1],
                               abs(values[i]-ma), (values[i]-ma)**2))
        mae = sum(r[4] for r in evaluation) / HOLDOUT
        rmse = math.sqrt(sum(r[5] for r in evaluation) / HOLDOUT)
        naive_mae = sum(abs(r[1]-r[3]) for r in evaluation) / HOLDOUT
        naive_rmse = math.sqrt(sum((r[1]-r[3])**2 for r in evaluation) / HOLDOUT)
        save_table(OUT / "evaluasi_ma.csv",
                   ["tanggal", "aktual_ton", "ma7_ton", "naif_ton", "abs_error_ma", "squared_error_ma"],
                   evaluation)
        recent = values[-WINDOW:]
        forecast = []
        for day in range(1, HORIZON+1):
            pred = sum(recent[-WINDOW:]) / WINDOW
            forecast.append((latest_date + timedelta(days=day), round(pred, 3)))
            recent.append(pred)
        save_table(OUT / "prediksi_7_hari.csv", ["tanggal", "prediksi_penyaluran_ton"], forecast)
        line_chart(OUT / "prediksi_penyaluran.svg", history, forecast)
        bar_chart(OUT / "stok_terakhir.svg", "Stok terakhir per gudang sintetis",
                  [(r["nama_gudang"], r["stok_akhir_ton"]) for r in latest], "ton")

        # Bapanas berdiri sendiri, tanpa menganggap rute FDP sebagai gudang Bulog.
        b = clean_bapanas(csv_input(spark, BAPANAS, B_NAMES)).filter(F.col("alasan") == "")
        rice = b.filter(F.lower("komoditas") == "beras")
        broutes = rice.groupBy("periode_bulan", "provinsi_asal", "provinsi_tujuan").agg(
            F.sum("volume_kg").alias("volume_kg")).orderBy(
                "periode_bulan", "provinsi_asal", "provinsi_tujuan").collect()
        save_table(OUT / "bapanas_rute_bulanan.csv",
                   ["periode_bulan", "provinsi_asal", "provinsi_tujuan", "volume_kg"], broutes)
        critical = [r["id_gudang"] for r in latest if r["status"] == "KRITIS"]
        latest_stock = sum(r["stok_akhir_ton"] for r in latest)
        metrics = {"tanggal_terakhir": str(latest_date), "stok_terakhir_ton": latest_stock,
                   "gudang_kritis": critical, "ambang_stok_ton": STOCK_LIMIT,
                   "ambang_coverage_hari": COVER_LIMIT, "window_hari": WINDOW,
                   "holdout_hari": HOLDOUT, "mae_ma7": mae, "rmse_ma7": rmse,
                   "mae_naif": naive_mae, "rmse_naif": naive_rmse,
                   "bapanas_sumber": URL, "spark": spark.version}
        (OUT / "metrik.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")
        report = ["# Analitik minggu 4", "",
                  "Stok dan peramalan memakai data sintetis. Rute Bapanas dianalisis terpisah.", "",
                  f"- Tanggal stok terakhir {latest_date}, total {latest_stock:,} ton.",
                  f"- Gudang berstatus kritis {', '.join(critical) or 'tidak ada'}.",
                  f"- Ambang simulasi stok < {STOCK_LIMIT} ton atau coverage < {COVER_LIMIT} hari.",
                  f"- MA7 satu langkah, {HOLDOUT} hari uji, MAE {mae:.2f} ton dan RMSE {rmse:.2f} ton.",
                  f"- Pembanding naif, MAE {naive_mae:.2f} ton dan RMSE {naive_rmse:.2f} ton.",
                  "- Prediksi 7 hari memakai rata-rata bergerak rekursif dari 7 nilai terakhir.",
                  "- Evaluasi satu langkah memakai aktual hari sebelumnya, sehingga hasilnya tidak mengukur galat prediksi multi-langkah.",
                  "- Coverage = stok akhir / rata-rata penyaluran 7 hari. Jika laju nol, coverage kosong.",
                  "- Ambang adalah asumsi akademik, belum disahkan Bulog.",
                  f"- Rute bulanan FDP tersedia di bapanas_rute_bulanan.csv. [Sumber Bapanas]({URL}).",
                  "- Klasterisasi tidak digunakan karena hanya ada enam gudang sintetis.",
                  "", "![Stok](stok_terakhir.svg)", "", "![Prediksi](prediksi_penyaluran.svg)"]
        (OUT / "laporan_analitik.md").write_text("\n".join(report)+"\n", encoding="utf-8")
        print(json.dumps(metrics, indent=2, ensure_ascii=False))
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
