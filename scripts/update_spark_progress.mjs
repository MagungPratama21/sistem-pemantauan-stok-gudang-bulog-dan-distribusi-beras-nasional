import { pathToFileURL } from 'node:url';
const { FileBlob, SpreadsheetFile } = await import(pathToFileURL(process.argv[2]).href);
const book = await SpreadsheetFile.importXlsx(await FileBlob.load('Progres_Minggu_1_2_Diperbarui.xlsx'));
const log = book.worksheets.getItem('Catatan Progres');
log.getRange('C5:D5').values = [['Selesai', 1]];
log.getRange('E5:G5').values = [[
  'Dataset 720 baris, Excel, kamus data, 5V dan diagram tersedia. PySpark 4.2.1 dan pandas 2.3.3 dipasang di .venv. Uji Spark lokal lulus, 720 ID unik dan 0 kesalahan saldo.',
  'Peringatan winutils dan native Hadoop muncul pada Windows. Uji baca CSV dan agregasi tetap lulus.',
  'Membangun ingestion, cleaning dan EDA awal pada minggu 3.'
]];
const detail = book.worksheets.getItem('Rincian Pekerjaan');
detail.getRange('C11:E11').values = [['Selesai',
  'PySpark 4.2.1, pandas 2.3.3, Java 25. scripts/test_pyspark.py lulus untuk 720 baris.',
  'Gunakan .venv untuk pengembangan minggu 3.']];
book.recalculate();
await (await SpreadsheetFile.exportXlsx(book)).save('Progres_Minggu_1_2_PySpark.xlsx');
