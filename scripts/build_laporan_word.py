"""Menyusun draf laporan akademik berdasarkan keluaran proyek yang tersedia."""
import csv
import json
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output/laporan_word"
OUT.mkdir(parents=True, exist_ok=True)
AN = ROOT / "output/analitik_minggu4"
BP = ROOT / "output/bapanas"


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def num(n, decimals=0):
    return f"{float(n):,.{decimals}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def chart(filename, title, labels, values, unit):
    im = Image.new("RGB", (1500, 100 + 75 * len(labels)), "white")
    d = ImageDraw.Draw(im)
    font_path = Path("C:/Windows/Fonts/arial.ttf")
    font = ImageFont.truetype(str(font_path), 30) if font_path.exists() else ImageFont.load_default(size=28)
    heading = ImageFont.truetype(str(font_path), 36) if font_path.exists() else font
    d.text((25, 15), title, fill="#173f55", font=heading)
    maximum = max(values) or 1
    for i, (label, value) in enumerate(zip(labels, values)):
        y = 80 + 75*i
        d.text((25, y+8), label, fill="#202a32", font=font)
        end = 440 + int(720*value/maximum)
        d.rounded_rectangle((440, y, max(442, end), y+48), radius=5, fill="#287894")
        d.text((end+14, y+7), f"{num(value)} {unit}", fill="#202a32", font=font)
    path = OUT / filename
    im.save(path)
    return path


def hyperlink(paragraph, text, url):
    from docx.opc.constants import RELATIONSHIP_TYPE as RT
    rel = paragraph.part.relate_to(url, RT.HYPERLINK, is_external=True)
    link = OxmlElement("w:hyperlink")
    link.set(qn("r:id"), rel)
    run = OxmlElement("w:r")
    props = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "175A78")
    props.append(color)
    run.append(props)
    t = OxmlElement("w:t")
    t.text = text
    run.append(t)
    link.append(run)
    paragraph._p.append(link)


def page_number(paragraph):
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    paragraph._p.append(field)


doc = Document()
section = doc.sections[0]
section.page_width, section.page_height = Cm(21), Cm(29.7)
section.top_margin, section.bottom_margin = Cm(3), Cm(3)
section.left_margin, section.right_margin = Cm(4), Cm(3)
section.different_first_page_header_footer = True
normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(12)
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.35
for name, size in [("Title", 18), ("Heading 1", 15), ("Heading 2", 13), ("Heading 3", 12)]:
    style = doc.styles[name]
    style.font.name = "Times New Roman"
    style.font.size = Pt(size)
    style.font.color.rgb = RGBColor.from_string("000000")
    style.font.bold = True
    style.paragraph_format.keep_with_next = True
    style.paragraph_format.space_before = Pt(12)
    style.paragraph_format.space_after = Pt(6)
footer = section.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
page_number(footer)


def para(text, style=None):
    return doc.add_paragraph(text, style)


def heading(text, level=2):
    doc.add_heading(text, level)


def chapter(text):
    doc.add_page_break()
    p = doc.add_heading(text, 1)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER


def table(headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for cell, text in zip(t.rows[0].cells, headers):
        cell.text = str(text)
        shade = OxmlElement("w:shd")
        shade.set(qn("w:fill"), "DCE8EE")
        cell._tc.get_or_add_tcPr().append(shade)
    t.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
    for row in rows:
        cells = t.add_row().cells
        for cell, value in zip(cells, row):
            cell.text = str(value)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    for row in t.rows:
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.space_after = Pt(3)
                p.paragraph_format.line_spacing = 1.05
                for r in p.runs:
                    r.font.name = "Times New Roman"
                    r.font.size = Pt(10.5)
    return t


def figure(path, caption):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(path), width=Inches(5.35))
    p.paragraph_format.keep_with_next = True
    c = para(caption)
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.paragraph_format.space_after = Pt(8)
    for r in c.runs:
        r.font.size = Pt(10)
        r.italic = True


# Sampul
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("LAPORAN PROYEK BIG DATA").bold = True
p = doc.add_paragraph(style="Title")
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("Sistem Pemantauan Stok Gudang Bulog dan Distribusi Beras Nasional Berbasis Analisis Data Transaksi Logistik")
p = para("Draf laporan minggu 1–4")
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
para("")
for line in ["Disusun oleh", "Anggota 1 — Nama dan NIM", "Anggota 2 — Nama dan NIM",
             "Anggota 3 — Nama dan NIM", "", "Program Studi: [isi program studi]",
             "Institusi: [isi nama institusi]", "Tahun akademik 2026/2027"]:
    p = para(line)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER

chapter("BAB I PENDAHULUAN")
heading("1.1 Latar Belakang")
para("Pemantauan persediaan beras memerlukan catatan saldo, penerimaan, dan penyaluran yang konsisten. Saldo pada suatu tanggal membantu pembaca menilai persediaan yang tersedia, sedangkan volume penyaluran menunjukkan arus keluar selama suatu periode. Kedua ukuran tersebut perlu dibedakan ketika data diringkas menurut gudang atau wilayah.")
para("BPS melaporkan produksi beras untuk konsumsi pangan penduduk sebesar 34,69 juta ton pada 2025 [1]. Angka produksi nasional memberi konteks sektor beras dan tidak menunjukkan saldo gudang Bulog. Untuk analisis distribusi, publikasi Fasilitasi Distribusi Pangan (FDP) Bapanas menyediakan catatan volume menurut asal, tujuan, komoditas, dan bulan [2].")
para("Proyek ini membangun prototipe pengolahan data logistik menggunakan PySpark. Data sintetis digunakan untuk menguji perhitungan stok gudang, sedangkan data FDP digunakan untuk menganalisis distribusi beras yang tercatat dalam program tersebut. Keduanya dianalisis secara terpisah karena data FDP tidak memuat saldo atau identitas gudang Bulog.")
heading("1.2 Rumusan Masalah")
for text in ["Bagaimana menghitung stok akhir dan laju penyaluran per gudang dari data harian?",
             "Bagaimana menetapkan indikator stok kritis dan mengevaluasi peramalan sederhana?",
             "Bagaimana merangkum volume beras FDP menurut bulan serta provinsi asal dan tujuan?"]:
    para(text, "List Number")
heading("1.3 Tujuan dan Manfaat")
para("Tujuan proyek adalah menghasilkan alur pengolahan yang dapat dijalankan ulang, ringkasan stok dan penyaluran, indikator stok kritis, serta evaluasi awal model moving average. Hasilnya mendukung pembelajaran pengolahan data terstruktur dan menyediakan dasar bagi dashboard pada tahap berikutnya.")
heading("1.4 Batasan")
para("Stok gudang berasal dari enam gudang rekaan selama 60 hari. Analisis FDP terbatas pada catatan yang tersedia dalam CSV Mei 2025. Sistem belum terhubung ke sistem operasional Bulog. Ambang peringatan merupakan asumsi akademik. Prototipe tidak digunakan untuk keputusan operasional.")

chapter("BAB II TINJAUAN PUSTAKA")
heading("2.1 Persediaan dan Penyaluran")
para("Dalam prototipe, saldo akhir dihitung dari saldo awal ditambah penerimaan dan dikurangi penyaluran. Saldo merupakan posisi pada suatu waktu. Karena itu, stok antarhari tidak dijumlahkan untuk memperoleh stok akhir periode. Volume penerimaan dan penyaluran dapat dijumlahkan sepanjang periode yang ditentukan.")
heading("2.2 Data Terstruktur dan PySpark")
para("Apache Spark menyediakan API DataFrame dan Spark SQL untuk mengolah data terstruktur [3]. Proyek menggunakan PySpark dalam mode lokal untuk membaca CSV, memeriksa tipe, mengelompokkan baris, dan menghitung agregasi. Data contoh berukuran kecil sehingga pengujian ini belum membuktikan kinerja pada skala nasional.")
heading("2.3 Karakteristik 5V")
para("Lima aspek yang dipakai dalam rancangan adalah volume, velocity, variety, veracity, dan value. Dataset saat ini berukuran kecil dan diproses secara batch. Formatnya terstruktur, sedangkan pemeriksaan tipe, satuan, ID, dan saldo membantu menjaga konsistensi. Nilai analitik terlihat pada ringkasan distribusi dan indikator stok. Pengolahan streaming dan penyimpanan terdistribusi masih menjadi kemungkinan pengembangan.")
heading("2.4 Coverage dan Moving Average")
para("Days of stock coverage memperkirakan berapa hari stok dapat mencukupi pada laju penyaluran tertentu. Prototipe membagi stok akhir dengan rata-rata penyaluran tujuh hari terakhir. Jika laju nol, coverage tidak dihitung. Moving average tujuh hari digunakan untuk memperkirakan penyaluran harian dari rata-rata tujuh pengamatan sebelumnya.")
heading("2.5 Evaluasi Peramalan")
para("Mean Absolute Error (MAE) adalah rata-rata nilai absolut selisih aktual dan prediksi. Root Mean Squared Error (RMSE) adalah akar rata-rata kuadrat selisih tersebut. Keduanya dinyatakan dalam ton pada proyek ini. Model naif yang memakai nilai hari sebelumnya digunakan sebagai pembanding.")

chapter("BAB III METODOLOGI")
heading("3.1 Sumber dan Cakupan Data")
table(["Sumber", "Cakupan dan penggunaan"], [
    ["Simulasi Python", "720 baris, 6 gudang, 2 jenis beras, 1 November–30 Desember 2026. Digunakan untuk stok dan peramalan."],
    ["Bapanas, FDP Mei 2025", "27 baris, termasuk 23 baris beras. Digunakan untuk analisis distribusi menurut bulan dan provinsi."]])
para("Satu baris simulasi mewakili rekap harian per gudang dan jenis beras. Volume dinyatakan dalam ton. Data Bapanas menggunakan kg dan hanya menyediakan periode setingkat bulan. Sumber Bapanas tidak menyediakan identitas gudang Bulog atau saldo stok.")
heading("3.2 Ingestion dan Pembersihan")
para("CSV dibaca dengan skema kolom yang ditentukan. Untuk data sintetis, proses merapikan teks, memeriksa tanggal dan volume, menghapus duplikat identik, menolak ID yang berkonflik, serta memeriksa persamaan saldo. Untuk Bapanas, proses memeriksa nama kolom, periode, satuan kg, volume, dan nomor sumber. Baris yang gagal disimpan terpisah beserta alasan.")
para("Hasil valid disimpan sebagai Parquet lokal melalui PyArrow dan dibaca kembali oleh Spark. Pendekatan ini dipilih untuk menghindari kendala penulisan Hadoop pada Windows dalam lingkungan pengujian. Ekspor lokal dibatasi untuk dataset kecil.")
heading("3.3 Agregasi dan Peringatan")
para("Stok dan penyaluran dari dua jenis beras dijumlahkan per gudang dan tanggal. Laju penyaluran dihitung sebagai rata-rata tujuh hari, termasuk hari pengamatan. Status kritis ditetapkan jika stok kurang dari 100 ton atau coverage kurang dari tujuh hari. Ambang ini merupakan asumsi pengujian.")
heading("3.4 Evaluasi dan Peramalan")
para("Tujuh hari terakhir digunakan untuk evaluasi satu langkah. Setiap prediksi moving average memakai tujuh aktual sebelumnya dan model naif memakai aktual hari sebelumnya. Prediksi tujuh hari ke depan dibuat secara rekursif dengan memasukkan prediksi sebelumnya ke jendela rata-rata. Evaluasi satu langkah belum mengukur galat seluruh horizon tujuh hari.")
heading("3.5 Analisis Distribusi Bapanas")
para("Baris dengan komoditas beras dipilih dari data valid. Volume dijumlahkan berdasarkan bulan serta pasangan provinsi asal dan tujuan. Bulan yang tidak tersedia tidak diisi dengan nol. Tidak dilakukan peramalan Bapanas karena hanya tersedia tiga bulan beras yang tidak berurutan.")

metrics = json.loads((AN / "metrik.json").read_text(encoding="utf-8"))
last = read_csv(AN / "peringatan_terakhir.csv")
monthly = read_csv(BP / "beras_bulanan.csv")
forecast = read_csv(AN / "prediksi_7_hari.csv")
chapter("BAB IV HASIL DAN PEMBAHASAN")
heading("4.1 Hasil Validasi")
para("Pipeline sintetis menghasilkan 720 baris valid. Pada pengujian terpisah, satu duplikat identik dihapus dan enam baris bermasalah ditolak. Data Bapanas menghasilkan 27 baris valid tanpa penolakan atau duplikat yang dihapus. Dari jumlah tersebut, 23 baris berisi komoditas beras.")
heading("4.2 Stok dan Peringatan")
para("Pada 30 Desember 2026, stok terakhir dalam simulasi berjumlah 798 ton. Empat dari enam gudang memenuhi kriteria kritis. G04 memiliki stok 109 ton dan tetap berstatus kritis karena coverage sekitar 3,39 hari.")
table(["Gudang", "Stok (ton)", "Coverage (hari)", "Status"],
      [[r["id_gudang"], num(r["stok_akhir_ton"]), num(r["days_of_stock_coverage"], 2),
        r["status"]] for r in last])
stock_chart = chart("stok.png", "Stok terakhir per gudang simulasi",
                    [r["id_gudang"] for r in last], [int(r["stok_akhir_ton"]) for r in last], "ton")
figure(stock_chart, "Gambar 1. Stok akhir per gudang sintetis, 30 Desember 2026.")
heading("4.3 Peramalan dan Evaluasi")
table(["Model", "MAE (ton)", "RMSE (ton)"], [
    ["Moving average 7 hari", num(metrics["mae_ma7"], 2), num(metrics["rmse_ma7"], 2)],
    ["Naif", num(metrics["mae_naif"], 2), num(metrics["rmse_naif"], 2)]])
para("Pada tujuh hari uji, moving average menghasilkan MAE dan RMSE lebih rendah daripada model naif. Kesimpulan ini terbatas pada data sintetis dan periode evaluasi tersebut. Prediksi rekursif tujuh hari berikutnya berkisar sekitar 178–187 ton per hari.")
table(["Tanggal", "Prediksi (ton)"], [[r["tanggal"], num(r["prediksi_penyaluran_ton"], 3)] for r in forecast])
heading("4.4 Distribusi Beras Bapanas")
para("Sebanyak 23 baris beras dalam data FDP mencatat volume 135.155 kg. Tujuan Jawa Barat mencakup 110.155 kg dan Maluku 25.000 kg. Catatan ini menggambarkan cakupan program dalam file yang dianalisis.")
table(["Bulan 2025", "Volume (kg)"], [[{"02":"Februari","03":"Maret","05":"Mei"}[r["periode_bulan"][5:7]],
      num(r["volume_kg"])] for r in monthly])
bp_chart = chart("bapanas.png", "Volume beras FDP menurut bulan",
                 [{"02":"Februari","03":"Maret","05":"Mei"}[r["periode_bulan"][5:7]] for r in monthly],
                 [int(r["volume_kg"]) for r in monthly], "kg")
figure(bp_chart, "Gambar 2. Volume beras FDP pada bulan yang tersedia.")
heading("4.5 Keterbatasan")
para("Data stok masih sintetis dan ambang kritis belum disahkan Bulog. Data FDP mencakup penyaluran program yang tercatat dalam file, dengan asal dan tujuan yang terbatas. Kedua sumber tidak memiliki pengenal penghubung yang membuktikan bahwa penyaluran FDP berasal dari gudang simulasi. Hasil keduanya tidak digabungkan sebagai transaksi Bulog.")

chapter("BAB V KESIMPULAN DAN SARAN")
para("Bagian ini disiapkan untuk dilanjutkan oleh tim setelah evaluasi akhir dan dashboard selesai.")
heading("5.1 Kesimpulan")
para("[Tim melengkapi kesimpulan berdasarkan hasil Bab IV dan hasil dashboard yang telah diuji.]")
heading("5.2 Saran")
para("[Tim melengkapi saran pengembangan, termasuk kebutuhan data stok resmi dan perluasan cakupan distribusi.]")
heading("Catatan Kelanjutan Minggu 5")
para("Bangun dashboard untuk stok simulasi, status kritis, tren penyaluran, dan distribusi FDP Bapanas. Tampilkan label sumber dan satuan pada setiap tampilan. Setelah pengujian dashboard, lengkapi Bab V dengan hasil yang benar-benar telah diverifikasi.")

chapter("DAFTAR PUSTAKA")
refs = [
    ("[1] Badan Pusat Statistik. 2026. Luas Panen dan Produksi Padi di Indonesia 2025 (Angka Tetap). ",
     "Publikasi BPS", "https://www.bps.go.id/id/pressrelease/2026/02/02/2545/luas-panen-padi-pada-tahun-2025-mencapai-sekitar-11-32-juta-hektare-dengan-produksi-padi-sebanyak-60-21-juta-ton-gabah-kering-giling-gkg.html"),
    ("[2] Badan Pangan Nasional. 2025. Volume Penyaluran Komoditas Pangan Melalui Fasilitasi Distribusi Pangan, Update Data Mei 2025. ",
     "Open Data Pangan", "https://data.badanpangan.go.id/datasetpublications/y7d/fdp_mei_2025"),
    ("[3] Apache Software Foundation. SQL and DataFrames Guide. ",
     "Apache Spark", "https://spark.apache.org/docs/latest/sql-programming-guide.html")]
for text, label, url in refs:
    p = para(text)
    hyperlink(p, label, url)
para("Sumber internal proyek meliputi generator data sintetis, kode pipeline PySpark, metadata pengolahan Bapanas, serta keluaran analitik minggu 4 di folder output.")
doc.core_properties.title = "Laporan Proyek Pemantauan Stok dan Distribusi Beras"
doc.core_properties.subject = "Draf minggu 1–4"
doc.save(ROOT / "Laporan_Proyek_Bulog_Minggu_1_4.docx")
print("Laporan Word selesai.")
