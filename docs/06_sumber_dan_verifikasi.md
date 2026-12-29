# Sumber dan verifikasi data

## Asal dataset proyek
Dataset transaksi dibuat oleh scripts/generate_data.py dengan seed 42. Seluruh 720 baris adalah simulasi. Nama gudang, volume dan tujuan pada setiap baris bukan catatan resmi Bulog. Sumber langsung dapat diperiksa di data/transaksi_sintetis.csv dan kode generator.

Versi Excel tersedia dalam format .xlsx dan .xls di folder data. Keduanya mempunyai lembar Transaksi dan Sumber. Format .xls dibuat oleh scripts/export_legacy_xls.py.

## Referensi publik
- [BPS, Luas Panen dan Produksi Padi di Indonesia 2025](https://www.bps.go.id/id/pressrelease/2026/02/02/2545/luas-panen-padi-pada-tahun-2025-mencapai-sekitar-11-32-juta-hektare-dengan-produksi-padi-sebanyak-60-21-juta-ton-gabah-kering-giling-gkg.html) menyediakan konteks produksi nasional.
- [Satu Data Badan Pangan Nasional](https://satudata.badanpangan.go.id/) merupakan portal rujukan data publik pangan.
- [Apache Spark SQL](https://spark.apache.org/docs/latest/sql-programming-guide.html) dan [Structured Streaming](https://spark.apache.org/docs/latest/streaming/index.html) merupakan dokumentasi teknologi.

Referensi publik tersebut tidak digunakan untuk mengisi baris transaksi sintetis.

## Pemeriksaan
Validator Python memeriksa 720 baris, keunikan ID, volume nonnegatif, persamaan stok dan kesinambungan saldo. File XLS dibaca ulang melalui penyedia ACE dan menghasilkan 720 baris transaksi. Total penerimaan 9.890 ton dan penyaluran 11.921 ton merupakan hasil simulasi.

## Pekerjaan tersisa
Repositori GitHub tim belum dibuat. Nama dan NIM belum tersedia. PySpark 4.2.1 telah terpasang pada .venv proyek dan uji baca serta agregasi 720 baris berhasil.
