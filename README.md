# Pantau Pangan

Dashboard admin untuk stok gudang Bulog dan distribusi beras nasional.

## Menjalankan aplikasi

1. Nyalakan Apache dan MySQL dari XAMPP.
2. Impor `data/skema.sql` melalui phpMyAdmin.
3. Impor `data/wilayah_indonesia.sql`.
4. Buka `http://localhost/stok%20beras/`.

Aplikasi memakai PHP dan MySQL. Wilayah memuat 38 provinsi, 514 kabupaten/kota, 7.285 kecamatan, dan 83.762 desa/kelurahan. Dashboard tidak memasukkan data transaksi contoh.

## Isi repositori

- `index.php`: antarmuka responsif.
- `layanan.php`: layanan baca dan CRUD.
- `data/skema.sql`: skema dan referensi sumber data.
- `data/wilayah_indonesia.sql`: data wilayah berjenjang.
- `data/penyesuaian_analitik.sql`: tabel proses dan keluaran analisis.
- `PETUNJUK.md`: petunjuk penggunaan dan rancangan integrasi.

Apache Kafka dan PySpark disiapkan untuk tahap ingestion dan pemrosesan. Dashboard memakai hasil yang tersimpan di MySQL.
