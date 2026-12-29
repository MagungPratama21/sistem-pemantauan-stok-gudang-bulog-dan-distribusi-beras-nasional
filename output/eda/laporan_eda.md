# EDA awal transaksi beras

Data sintetis untuk pembelajaran. Temuan tidak menggambarkan kondisi aktual Bulog.

- Periode data harian 2026-11-01 sampai 2026-12-30.
- Baris masuk 720, duplikat identik 0, valid 720, ditolak 0.
- Total penerimaan 9,890 ton dan penyaluran 11,921 ton.
- Stok pada 2026-12-30 sebesar 798 ton.
- Stok akhir per baris berkisar 0–376 ton, rata-rata 140.27 ton.
- Tujuan dengan penyaluran terbesar Sumatera Utara, sebesar 2,272 ton.

## Grafik

![Distribusi wilayah](distribusi_wilayah.svg)

![Stok gudang](stok_gudang.svg)

![Tren bulanan](tren_bulanan.svg)

## Catatan metode

Penyaluran dijumlahkan sepanjang periode. Stok gudang memakai saldo terakhir tiap jenis beras, sehingga saldo harian tidak dijumlahkan lintas waktu. Bulan terakhir pada dataset dapat berupa periode parsial. Baris gagal validasi disimpan di data/curated/ditolak.
