# Panduan minggu 3

## Menjalankan di VS Code

Buka folder proyek dan terminal PowerShell, lalu jalankan

```powershell
.\.venv\Scripts\python.exe scripts/pipeline_minggu3.py
.\.venv\Scripts\python.exe scripts/test_cleaning_minggu3.py
```

Spark memakai Java yang tersedia. Peringatan winutils dapat muncul di Windows. Pipeline memakai PyArrow untuk menulis Parquet lokal karena penulisan Hadoop pada Windows memerlukan konfigurasi tambahan.

## Alur

1. CSV sumber diperiksa header-nya dan disalin ke data/raw dengan nama berbasis SHA-256.
2. Spark membaca kolom sebagai teks, merapikan spasi dan kapitalisasi, lalu menghapus duplikat identik.
3. Spark memeriksa tipe tanggal dan volume, nilai kosong, ID yang memiliki versi berbeda, serta persamaan saldo. Baris gagal dipisahkan beserta alasan.
4. Data valid dan ditolak disimpan sebagai Parquet lokal. Spark membaca kembali data valid untuk agregasi.
5. Hasil EDA disimpan di output/eda berupa CSV, grafik SVG, metadata dan laporan Markdown.

Ekspor lokal dibatasi 100.000 baris per kelompok untuk menjaga penggunaan memori. Untuk volume besar diperlukan penyimpanan terdistribusi dan penulis Spark yang sesuai. Menjalankan ulang pipeline mengganti hasil turunan Parquet dan EDA, sementara snapshot mentah dipertahankan.

## Interpretasi

Dataset sepenuhnya sintetis. Jumlah penerimaan dan penyaluran dijumlahkan sepanjang periode. Stok merupakan saldo pada suatu tanggal. Stok terakhir per gudang dihitung dari saldo terakhir tiap jenis beras. Periode Desember berakhir tanggal 30.
