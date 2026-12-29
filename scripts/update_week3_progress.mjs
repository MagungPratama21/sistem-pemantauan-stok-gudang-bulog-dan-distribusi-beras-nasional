import { pathToFileURL } from 'node:url';
const { FileBlob, SpreadsheetFile } = await import(pathToFileURL(process.argv[2]).href);
const book = await SpreadsheetFile.importXlsx(await FileBlob.load('Progres_Minggu_1_2_PySpark.xlsx'));
const log = book.worksheets.getItem('Catatan Progres');
log.getRange('C6:G6').values = [[
  'Selesai', 1,
  'Ingestion CSV ke snapshot raw, cleaning Spark, pemisahan data ditolak, penyimpanan Parquet lokal, EDA dan grafik selesai. 720 baris valid, 0 ditolak. Uji data bermasalah lulus.',
  'Penulisan Hadoop langsung memerlukan winutils di Windows. Digunakan PyArrow untuk Parquet lokal.',
  'Minggu 4 melakukan agregasi analitik, deteksi stok kritis dan evaluasi metode peramalan.'
]];
log.getRange('C6:G6').format.wrapText = true;
const detail = book.worksheets.getItem('Rincian Pekerjaan');
detail.getRange('A13').write([
 [3,'Ingestion batch','Selesai','Snapshot SHA-256 di data/raw dan metadata EDA','Jalankan ulang jika sumber berubah'],
 [3,'Cleaning Spark','Selesai','720 valid, 0 ditolak; uji 6 baris bermasalah lulus','Tinjau aturan validasi'],
 [3,'Penyimpanan Parquet','Selesai','data/curated/transaksi.parquet dan ditolak.parquet','Ekspor lokal via PyArrow'],
 [3,'EDA dan grafik','Selesai','output/eda berisi CSV, SVG, metadata dan laporan','Gunakan hasil untuk minggu 4'],
 [3,'Panduan dan pengujian','Selesai','docs/07_panduan_minggu3.md, scripts/test_cleaning_minggu3.py','Tinjau bersama tim']
]);
detail.getRange('A13:E17').format.wrapText = true;
detail.getRange('A13:E17').format.rowHeight = 48;
book.recalculate();
await (await SpreadsheetFile.exportXlsx(book)).save('Progres_Minggu_1_3.xlsx');
