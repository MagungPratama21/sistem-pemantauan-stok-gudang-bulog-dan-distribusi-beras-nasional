# Desain data

## Sumber dan cakupan
File data/transaksi_sintetis.csv dihasilkan oleh scripts/generate_data.py dengan seed 42. Periode simulasi 1 November–30 Desember 2026, enam gudang rekaan dan dua jenis beras. Satu baris adalah rekap harian per gudang dan jenis beras. Tanggal akhir dipilih untuk mencakup 60 hari. Wilayah tujuan pada satu baris menunjukkan tujuan utama simulasi, sehingga data tidak mewakili seluruh pengiriman nyata.

| Kolom | Tipe | Arti |
|---|---|---|
| id_transaksi | string | ID unik rekap harian |
| tanggal | date ISO | Tanggal rekap |
| id_gudang | string | Kode gudang sintetis |
| nama_gudang | string | Nama gudang sintetis |
| wilayah_gudang | string | Wilayah asal gudang |
| wilayah_tujuan | string | Wilayah tujuan penyaluran |
| jenis_beras | string | Kategori beras |
| stok_awal_ton | integer | Saldo awal hari |
| penerimaan_ton | integer | Volume masuk |
| penyaluran_ton | integer | Volume keluar |
| stok_akhir_ton | integer | Saldo akhir hari |
| sumber | string | sintetis |

## Aturan validasi
ID unik, tanggal valid, volume tidak negatif, saldo akhir mengikuti persamaan stok, dan saldo awal hari berikutnya sama dengan saldo akhir sebelumnya untuk gudang dan jenis yang sama. Stok rendah ditandai jika saldo akhir kurang dari 100 ton. Ambang ini asumsi pembelajaran, belum disahkan Bulog.

## Kecukupan dan 5V
- Volume: 720 baris untuk uji awal; skala produksi memerlukan penyimpanan terdistribusi sesuai beban.
- Velocity: batch harian; streaming dapat dipertimbangkan jika sumber mendukung.
- Variety: CSV terstruktur saat ini, potensi tambahan metadata wilayah.
- Veracity: pemeriksaan ID, tipe dan saldo; data sintetis tidak membuktikan kondisi lapangan.
- Value: saldo dan penyaluran dapat diringkas untuk mendukung pemantauan.

## Arsitektur
Lihat docs/04_arsitektur.md. Partisi yang diusulkan untuk skala lebih besar adalah tahun dan bulan pada Parquet. Data mentah disimpan terpisah dari hasil validasi.
