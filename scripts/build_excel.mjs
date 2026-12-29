import fs from 'node:fs/promises';
import { pathToFileURL } from 'node:url';
const { Workbook, FileBlob, SpreadsheetFile } = await import(pathToFileURL(process.argv[2]).href);
const csv = await fs.readFile('data/transaksi_sintetis.csv', 'utf8');
const rows = csv.trimEnd().split(/\r?\n/).map(line => line.split(','));
for (let i = 1; i < rows.length; i++) {
  for (let j = 7; j <= 10; j++) rows[i][j] = Number(rows[i][j]);
}
const wb = Workbook.create({defaultFont:'Calibri'});
const data = wb.worksheets.add('Transaksi');
data.getRange('A1').write(rows);
data.getRange('A1:L1').format = {fill:'#17435C',font:{bold:true,color:'#FFFFFF'}};
data.getRange('A1:L721').format.columnWidth = 19;
data.getRange('A:A').format.columnWidth = 32;
data.getRange('D:F').format.columnWidth = 27;
data.getRange('H2:K721').format.numberFormat = '#,##0';
data.freezePanes.freezeRows(1);
const src = wb.worksheets.add('Sumber');
const refs = [
 ['Jenis','Sumber / tautan','Keterangan'],
 ['Dataset utama','data/transaksi_sintetis.csv','Dihasilkan scripts/generate_data.py, seed 42. Seluruh transaksi dan gudang rekaan.'],
 ['Konteks statistik','https://www.bps.go.id/id/pressrelease/2026/02/02/2545/luas-panen-padi-pada-tahun-2025-mencapai-sekitar-11-32-juta-hektare-dengan-produksi-padi-sebanyak-60-21-juta-ton-gabah-kering-giling-gkg.html','BPS, produksi padi dan beras 2025. Bukan sumber transaksi simulasi.'],
 ['Portal pangan','https://satudata.badanpangan.go.id/','Rujukan pencarian data publik pangan. Tidak digunakan sebagai sumber baris transaksi.'],
 ['Teknologi','https://spark.apache.org/docs/latest/sql-programming-guide.html','Dokumentasi Apache Spark SQL.'],
 ['Teknologi','https://spark.apache.org/docs/latest/streaming/index.html','Rujukan streaming untuk pengembangan opsional.'],
 ['Aturan','stok akhir = stok awal + penerimaan - penyaluran','Volume dalam ton. Ambang 100 ton merupakan asumsi simulasi.']
];
src.getRange('A1').write(refs);
src.getRange('A1:C1').format = {fill:'#17435C',font:{bold:true,color:'#FFFFFF'}};
src.getRange('A:A').format.columnWidth = 22;
src.getRange('B:B').format.columnWidth = 80;
src.getRange('C:C').format.columnWidth = 75;
src.getRange('B2:C7').format.wrapText = true;
src.getRange('A2:C7').format.rowHeight = 52;
wb.recalculate();
await (await SpreadsheetFile.exportXlsx(wb)).save('data/Dataset_Stok_Beras_Sintetis.xlsx');

const progress = await SpreadsheetFile.importXlsx(await FileBlob.load('Progres_Minggu_1_2.xlsx'));
const log = progress.worksheets.getItem('Catatan Progres');
log.getRange('E4:G5').values = [
 ['Menyusun latar belakang, rumusan masalah, tujuan, batasan, pertanyaan analitik, studi literatur awal, jadwal dan pembagian peran. Struktur Git lokal tersedia.',
  'Nama dan NIM belum diberikan. Repositori GitHub tim belum dibuat.',
  'Menyepakati identitas dan pembagian tugas serta membuat repositori GitHub tim.'],
 ['Membuat 720 baris transaksi sintetis, CSV, XLSX dan XLS, kamus data, analisis 5V, diagram arsitektur, generator dan validator. Validasi 720 baris lulus. Menambahkan tautan sumber konteks.',
  'Data transaksi asli Bulog belum tersedia. pandas tersedia pada Python runtime; PySpark belum terpasang. Java terdeteksi, kompatibilitas Spark belum diuji.',
  'Menyiapkan lingkungan Spark, lalu membangun ingestion, cleaning dan EDA.']
];
const detail = progress.worksheets.add('Rincian Pekerjaan');
const tasks = [
 ['Minggu','Kegiatan','Status','Bukti / hasil','Tindak lanjut'],
 [1,'Analisis judul dan ruang lingkup','Selesai','docs/01_ruang_lingkup.md','Tinjau bersama tim'],
 [1,'Studi literatur awal','Selesai','Referensi BPS, Badan Pangan Nasional dan Apache Spark','Tambah referensi bila diperlukan'],
 [1,'Jadwal dan pembagian peran','Selesai','docs/02_rencana_kerja.md','Isi nama dan NIM'],
 [1,'Repositori lokal','Selesai','Struktur folder dan Git lokal','Buat GitHub dan hubungkan remote'],
 [1,'Repositori GitHub tim','Belum Mulai','Belum dibuat oleh tim','Buat repositori tim'],
 [2,'Dataset sintetis','Selesai','720 baris CSV dan Excel, 6 gudang contoh, 2 jenis beras','Gunakan untuk tahap berikutnya'],
 [2,'Generator dan validasi','Selesai','scripts/generate_data.py dan scripts/validate_data.py, hasil lulus','Jalankan kembali jika data berubah'],
 [2,'Kamus data dan 5V','Selesai','docs/03_desain_data.md','Tinjau definisi kolom'],
 [2,'Diagram arsitektur','Selesai','docs/04_arsitektur.md dan docs/arsitektur.svg','Implementasikan pipeline minggu 3'],
 [2,'Persiapan Spark','Sebagian','requirements.txt tersedia; pandas terdeteksi, PySpark belum terpasang','Pasang JDK kompatibel dan PySpark, uji Spark'],
 [2,'Excel dan sumber','Selesai','data/Dataset_Stok_Beras_Sintetis.xlsx dan .xls, sheet Sumber. XLS dibaca ulang dengan ACE, 720 baris.','Gunakan sumber sesuai keterangannya']
];
detail.getRange('A1').write(tasks);
detail.getRange('A1:E1').format = {fill:'#17435C',font:{bold:true,color:'#FFFFFF'}};
detail.getRange('A:A').format.columnWidth = 12;
detail.getRange('B:C').format.columnWidth = 28;
detail.getRange('D:E').format.columnWidth = 58;
detail.getRange('A2:E12').format.wrapText = true;
detail.getRange('A2:E12').format.rowHeight = 46;
detail.freezePanes.freezeRows(1);
progress.recalculate();
await (await SpreadsheetFile.exportXlsx(progress)).save('Progres_Minggu_1_2_Diperbarui.xlsx');
