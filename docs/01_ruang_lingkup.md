# Sistem Pemantauan Stok Gudang Bulog dan Distribusi Beras Nasional Berbasis Analisis Data Transaksi Logistik

## Latar belakang
Pemantauan persediaan beras memerlukan catatan penerimaan dan penyaluran yang konsisten di setiap gudang. Perbedaan waktu pencatatan dan variasi kebutuhan wilayah dapat menyulitkan identifikasi stok yang perlu diperhatikan. Proyek ini merancang prototipe analitik untuk merangkum posisi stok dan arus distribusi. Sebagai konteks, BPS mencatat produksi beras untuk konsumsi pangan penduduk sebesar 34,69 juta ton pada 2025 [1]. Angka produksi nasional tersebut tidak mewakili stok gudang Bulog.

## Rumusan masalah
1. Bagaimana menghitung stok akhir per gudang dari transaksi penerimaan dan penyaluran?
2. Gudang mana yang memiliki persediaan rendah dibandingkan ambang simulasi?
3. Bagaimana volume penyaluran berubah menurut waktu dan wilayah tujuan?

## Tujuan dan manfaat
Menyediakan rancangan sistem yang menghitung saldo stok, mengelompokkan distribusi, dan menampilkan indikator stok rendah. Prototipe membantu pembelajaran pengolahan data logistik dan mendukung penelaahan pola distribusi oleh pengguna akademik.

## Ruang lingkup
- Data awal berupa transaksi sintetis harian dari gudang contoh di beberapa wilayah Indonesia. Nama dan kode gudang merupakan rekaan.
- Unit volume ton. Stok akhir = stok awal + penerimaan − penyaluran. Satu baris mewakili satu transaksi agregat harian per gudang, jenis beras, dan tujuan.
- Analisis mencakup saldo, penyaluran menurut tujuan, dan peringatan berdasarkan ambang contoh. Angka tidak digunakan untuk keputusan operasional Bulog.
- Integrasi sistem resmi, data pribadi, optimasi rute, dan transaksi waktu nyata berada di luar cakupan awal.

## Pertanyaan analitik
Saldo terakhir berapa per gudang dan jenis? Gudang mana berada di bawah ambang 100 ton pada akhir periode? Ke wilayah mana penyaluran terbesar? Bagaimana tren penyaluran mingguan?

## Studi literatur awal
BPS [1] menyediakan konteks produksi beras agregat. Portal Satu Data Badan Pangan Nasional [2] dapat ditinjau untuk indikator pangan publik. Keduanya belum menyediakan bukti transaksi rinci yang dipakai dalam prototipe ini. Spark SQL dan DataFrame mendukung pemrosesan terstruktur [3]. Dokumentasi Structured Streaming [4] menjadi rujukan jika ingestion dikembangkan menjadi aliran data. Untuk tahap awal dipilih pemrosesan batch CSV.

## Keputusan sumber
Gunakan dataset sintetis yang dapat diregenerasi dengan seed tetap. Data publik dipakai sebagai konteks, tidak dicampurkan sebagai transaksi. Jika akses data resmi diperoleh, validasi izin, cakupan, satuan, dan definisi sebelum mengganti sumber.

## Referensi
1. BPS, Luas Panen dan Produksi Padi di Indonesia 2025 (Angka Tetap), 2026. https://www.bps.go.id/id/pressrelease/2026/02/02/2545/luas-panen-padi-pada-tahun-2025-mencapai-sekitar-11-32-juta-hektare-dengan-produksi-padi-sebanyak-60-21-juta-ton-gabah-kering-giling-gkg.html
2. Badan Pangan Nasional, portal Satu Data. https://satudata.badanpangan.go.id/
3. Apache Spark, SQL and DataFrames Guide. https://spark.apache.org/docs/latest/sql-programming-guide.html
4. Apache Spark, Structured Streaming Programming Guide. https://spark.apache.org/docs/latest/streaming/index.html
