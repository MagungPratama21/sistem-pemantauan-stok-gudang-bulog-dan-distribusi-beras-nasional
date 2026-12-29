# Catatan progres minggu 1–2

## Minggu 1
Dokumen ruang lingkup, pertanyaan analitik, studi literatur awal, rencana kerja dan usulan pembagian tugas tersedia. Struktur repositori lokal disiapkan. Sumber transaksi dipilih berupa simulasi karena data transaksi resmi belum tersedia dalam proyek.

Kendala yang perlu ditindaklanjuti adalah identitas anggota dan akses repositori GitHub tim. Nama dan NIM belum diberikan.

## Minggu 2
Dataset sintetis 720 baris, kamus data, rancangan 5V, diagram arsitektur dan generator tersedia. Validasi lokal memeriksa ID, saldo, nilai nonnegatif dan kesinambungan saldo harian. Hasil pemeriksaan lulus.

PySpark 4.2.1 dan pandas 2.3.3 telah dipasang dalam .venv proyek. Java 25 terdeteksi. Uji Spark lokal berhasil membaca 720 baris, menemukan 720 ID unik, dan menghasilkan 0 kesalahan saldo. Total penerimaan 9.890 ton dan penyaluran 11.921 ton. Spark menampilkan peringatan winutils dan pustaka native Hadoop pada Windows, tetapi pengujian ini lulus.

Rencana minggu 3 adalah membuat ingestion dan cleaning, kemudian melakukan eksplorasi awal distribusi stok serta penyaluran.

Catatan untuk dosen belum diisi karena belum ada masukan yang diberikan.

## Minggu 3
Ingestion, cleaning Spark dan EDA awal telah dijalankan. Dari 720 baris masuk, 720 valid dan 0 ditolak. Uji terpisah dengan data bermasalah menghasilkan 1 duplikat identik dihapus, 1 baris valid dan 6 baris ditolak.

Hasil Parquet tersedia di data/curated, sedangkan tabel, grafik dan laporan berada di output/eda. Untuk penulisan lokal di Windows digunakan PyArrow karena Hadoop meminta winutils. Panduan tersedia di docs/07_panduan_minggu3.md.
