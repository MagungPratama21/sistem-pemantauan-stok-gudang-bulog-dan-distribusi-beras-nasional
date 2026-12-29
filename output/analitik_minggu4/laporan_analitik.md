# Analitik minggu 4

Stok dan peramalan memakai data sintetis. Rute Bapanas dianalisis terpisah.

- Tanggal stok terakhir 2026-12-30, total 798 ton.
- Gudang berstatus kritis G01, G03, G04, G06.
- Ambang simulasi stok < 100 ton atau coverage < 7 hari.
- MA7 satu langkah, 7 hari uji, MAE 22.08 ton dan RMSE 25.05 ton.
- Pembanding naif, MAE 32.43 ton dan RMSE 38.23 ton.
- Prediksi 7 hari memakai rata-rata bergerak rekursif dari 7 nilai terakhir.
- Evaluasi satu langkah memakai aktual hari sebelumnya, sehingga hasilnya tidak mengukur galat prediksi multi-langkah.
- Coverage = stok akhir / rata-rata penyaluran 7 hari. Jika laju nol, coverage kosong.
- Ambang adalah asumsi akademik, belum disahkan Bulog.
- Rute bulanan FDP tersedia di bapanas_rute_bulanan.csv. [Sumber Bapanas](https://data.badanpangan.go.id/datasetpublications/y7d/fdp_mei_2025).
- Klasterisasi tidak digunakan karena hanya ada enam gudang sintetis.

![Stok](stok_terakhir.svg)

![Prediksi](prediksi_penyaluran.svg)
