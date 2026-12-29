# Arsitektur sistem

```mermaid
flowchart LR
  A[CSV transaksi sintetis] --> B[Ingestion batch]
  B --> C[Storage raw]
  C --> D[Validasi dan transformasi Spark]
  D --> E[Storage curated Parquet]
  E --> F[Analitik saldo dan distribusi]
  F --> G[Dashboard Streamlit]
```

## Aliran dan tanggung jawab
Ingestion membaca CSV dan mencatat sumber serta waktu pemrosesan. Storage raw menjaga salinan masukan. Validasi memeriksa tipe, ID unik, nilai negatif dan persamaan saldo. Baris gagal dipisahkan untuk pemeriksaan. Spark mengagregasi saldo terakhir per gudang dan jenis serta volume penyaluran menurut tanggal dan wilayah. Hasil disimpan dalam Parquet untuk dibaca lapisan analitik dan dashboard.

## Pilihan teknologi
Python dan pandas untuk inspeksi awal, Apache Spark untuk pemrosesan batch, CSV dan Parquet untuk penyimpanan lokal, serta Streamlit untuk prototipe dashboard berikutnya. SQLite dapat digunakan untuk tabel ringkasan kecil jika diperlukan. Kafka bersifat opsional untuk pengembangan streaming dan tidak diperlukan pada minggu 2.

## Batas implementasi
Pada minggu 2 tersedia dataset, generator dan validasi lokal. Pipeline Spark, analitik lanjutan dan dashboard masih berupa rancangan untuk minggu berikutnya. Jalur lokal yang direncanakan adalah data/raw, data/curated dan output/analytics.
