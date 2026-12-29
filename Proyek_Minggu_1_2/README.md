# Pemantauan Stok Beras dan Distribusi

Prototipe akademik analisis transaksi logistik. Tahap ini mencakup keluaran minggu 1–2. Semua transaksi dan nama gudang dalam CSV bersifat sintetis.

## Isi proyek
- docs/01_ruang_lingkup.md — ruang lingkup dan referensi awal
- docs/02_rencana_kerja.md — jadwal dan pembagian tugas
- docs/03_desain_data.md — kamus data dan 5V
- docs/04_arsitektur.md — diagram Mermaid dan rancangan aliran
- data/transaksi_sintetis.csv — dataset awal
- scripts/ — generator dan validator

## Menjalankan
Gunakan Python 3.10 atau 3.11. Dari folder proyek jalankan:

```powershell
python scripts/generate_data.py
python scripts/validate_data.py
```

Untuk menyiapkan pandas dan Spark, buat virtual environment dan instal dependensi.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -c "import pandas, pyspark; print(pandas.__version__, pyspark.__version__)"
```

Spark memerlukan Java yang kompatibel, misalnya JDK 17, dan konfigurasi JAVA_HOME. Instalasi dependensi memerlukan akses internet. Pipeline Spark dan dashboard dijadwalkan pada minggu berikutnya.

## GitHub
Repositori lokal disiapkan di folder ini. Setelah tim membuat repositori GitHub, tambahkan URL remote milik tim dan lakukan push dengan akun yang memiliki izin. Nama anggota dan NIM perlu diisi pada salinan rencana progres.
