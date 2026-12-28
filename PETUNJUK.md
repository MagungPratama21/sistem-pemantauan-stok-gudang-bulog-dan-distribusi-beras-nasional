# Pantau Pangan

Dashboard admin untuk proyek pemantauan stok gudang dan distribusi beras. Dashboard tidak mengisi transaksi atau stok contoh. Angka dan grafik baru muncul dari data yang dimasukkan ke MySQL.

## Menjalankan di XAMPP

1. Jalankan Apache dan MySQL.
2. Jika basis data belum dibuat, impor `data/skema.sql` melalui phpMyAdmin.
3. Impor `data/wilayah_indonesia.sql`. Berkas ini memuat 91.599 wilayah: provinsi, kabupaten/kota, kecamatan, dan desa/kelurahan.
4. Buka `http://localhost/stok%20beras/`.

Sambungan lokal ada di `konfigurasi/basis_data.php`. Pengaturan awal memakai akun `root` tanpa kata sandi. Sesuaikan berkas itu jika konfigurasi MySQL XAMPP berbeda.

## Fungsi yang tersedia

- Tambah gudang dengan pilihan provinsi, kabupaten/kota, kecamatan, dan desa/kelurahan.
- Catat saldo awal per gudang, jenis beras, dan tanggal.
- Catat penerimaan, penyaluran, serta penyesuaian stok.
- Ubah dan hapus gudang, saldo awal, serta transaksi. Gudang yang memiliki riwayat dinonaktifkan agar relasi data tetap utuh.
- Lihat transaksi terbaru, unduh laporan CSV dari catatan yang sudah tersimpan, dan lihat indikator stok rendah.
- Dashboard menampilkan skeleton selama tiga detik saat pertama kali dibuka. Perpindahan menu setelah itu berjalan langsung.

## Struktur data

`wilayah` menyimpan kode wilayah dan kode induk dari dataset rujukan. `gudang` menyimpan kapasitas dan lokasi. `saldo_awal` dan `transaksi_logistik` menjadi dasar perhitungan stok. `harga_eceran` dan `penyaluran_fdp` dipisahkan sebagai data pembanding publik.

Dashboard ini tidak memuat transaksi contoh. Halaman Analisa memakai saldo dan transaksi tersimpan. Hasil pada tabel `hasil_analisis` muncul setelah job PySpark menulis keluaran.

## Integrasi yang disiapkan

- Apache Kafka dapat menerima aliran transaksi ketika ingestion real-time mulai dibangun.
- PySpark dapat membersihkan dan mengagregasi transaksi, menghitung stok dan laju distribusi, lalu menyiapkan deteksi stok kritis, hari cakupan stok, peramalan, atau klasterisasi sesuai rencana mingguan.
- MySQL menyimpan data gudang dan transaksi untuk dashboard, serta tabel `proses_data` dan `hasil_analisis` untuk status job dan keluaran analitik.
- Apache pada XAMPP menyajikan antarmuka PHP. Docker, pandas, dan scikit-learn tidak dibutuhkan untuk pekerjaan dashboard dan basis data saat ini.

Tabel integrasi Kafka dan PySpark tersedia pada `data/skema.sql`. Jika database sudah memakai skema lama dari tahap pengerjaan ini, jalankan `data/penyesuaian_analitik.sql` melalui phpMyAdmin.

## Rujukan

- Referensi wilayah berisi kode dan nama provinsi, kabupaten/kota, kecamatan, dan desa/kelurahan. Sumber: [cahyadsn/wilayah](https://github.com/cahyadsn/wilayah), lisensi MIT, rujukan Kepmendagri No. 300.2.2-2430 Tahun 2025.
- Data harga eceran: [SP2KP Kemendag](https://datanonkom.pertanian.go.id/master/harga/kemendag/eceran?tab=kabkota&komoditas=0111001002&tahun=2026&bulan=12&kedalaman=provinsi&provinsi=32&dari=2024&sampai=2026&grup=).
- Data penyaluran fasilitasi distribusi: [Badan Pangan Nasional](https://data.badanpangan.go.id/datasetpublications/y7d/fdp_mei_2025).
