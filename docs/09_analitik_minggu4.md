# Analitik minggu 4

## Menjalankan

```powershell
.\.venv\Scripts\python.exe scripts/analitik_minggu4.py
```

Hasil tersedia di output/analitik_minggu4. Sumber stok adalah transaksi_sintetis.csv. Sumber distribusi resmi adalah Data Distribusi Pangan.csv dari Bapanas. Kedua sumber dianalisis terpisah.

## Agregasi dan peringatan

Stok akhir dijumlahkan per gudang dan tanggal dari dua jenis beras. Volume penyaluran adalah jumlah volume keluar pada tanggal tersebut. Laju penyaluran memakai rata-rata harian 7 hari terakhir, termasuk hari pengamatan. Coverage dihitung dari stok akhir dibagi laju tersebut. Coverage kosong jika riwayat belum 7 hari atau laju nol.

Status kritis diberikan bila stok gudang kurang dari 100 ton atau coverage kurang dari 7 hari. Ambang berlaku untuk simulasi akademik dan belum disahkan Bulog. Jika laju nol dan stok tidak di bawah ambang, statusnya tanpa penyaluran.

## Peramalan

Target adalah total penyaluran harian enam gudang sintetis. Moving average 7 hari dievaluasi dengan prediksi satu langkah pada 7 hari terakhir. Setiap prediksi memakai tujuh aktual sebelumnya. Pembanding naif memakai aktual hari sebelumnya. MAE dan RMSE dinyatakan dalam ton. Prediksi 7 hari berikutnya memakai rata-rata bergerak rekursif, sehingga nilai prediksi sebelumnya masuk ke jendela berikutnya.

Hasil evaluasi satu langkah belum mengukur galat prediksi rekursif tujuh langkah. Data sintetis tidak dapat dipakai untuk menilai kondisi nyata Bulog.

## Distribusi Bapanas

Rute beras FDP dijumlahkan menurut bulan, provinsi asal dan provinsi tujuan dalam kg. Periode yang tersedia hanya Februari, Maret dan Mei 2025. Tidak dilakukan peramalan dari tiga bulan yang tidak berurutan. Klasterisasi gudang belum digunakan karena jumlah gudang simulasi hanya enam.
