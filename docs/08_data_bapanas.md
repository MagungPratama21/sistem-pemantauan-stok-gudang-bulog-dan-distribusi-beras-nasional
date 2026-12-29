# Pengolahan data Bapanas

## Sumber
File masukan data/Data Distribusi Pangan.csv berasal dari publikasi [Fasilitasi Distribusi Pangan, pembaruan Mei 2025](https://data.badanpangan.go.id/datasetpublications/y7d/fdp_mei_2025).

## Menjalankan

```powershell
.\.venv\Scripts\python.exe scripts/pipeline_bapanas.py
```

Pipeline memeriksa header, merapikan spasi, mengonversi tahun, bulan dan volume, memeriksa satuan serta nomor sumber yang berkonflik, dan memisahkan baris ditolak. Hasil valid disimpan sebagai Parquet lokal melalui PyArrow dan dibaca kembali oleh Spark.

## Hasil
Folder output/bapanas berisi data bersih, data ditolak, metadata SHA-256, tabel agregasi beras, grafik SVG dan laporan EDA. Semua komoditas dipertahankan pada data bersih. EDA beras memakai filter komoditas Beras.

Dari 27 baris masuk, 27 valid dan 23 merupakan beras dengan total 135.155 kg. Data mencakup Februari, Maret dan Mei 2025. Tanggal awal bulan dipakai sebagai penanda periode untuk agregasi.

Data FDP mencatat penyaluran melalui program tersebut. Identitas gudang Bulog, saldo awal dan saldo akhir tidak tersedia. Data sintetis stok tetap terpisah di data/transaksi_sintetis.csv.
