"""Masukkan hasil Minggu 4 (data SIMULASI) ke database dashboard. Aman dijalankan ulang."""
import csv, json
from datetime import datetime
from pathlib import Path
import pymysql

SUMBER = Path(__file__).resolve().parents[1] / "output" / "analitik_minggu4"
PROSES = "impor_analitik_minggu4"
KAPASITAS = 1000  # asumsi, ton

def baca(nama):
    with open(SUMBER / nama, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

harian = sorted(baca("stok_gudang_harian.csv"), key=lambda r: (r["id_gudang"], r["tanggal"]))
terakhir = baca("peringatan_terakhir.csv")
prediksi = baca("prediksi_7_hari.csv")
metrik = json.loads((SUMBER / "metrik.json").read_text(encoding="utf-8"))

db = pymysql.connect(host="127.0.0.1", user="root", password="",
                     database="pantau_pangan", charset="utf8mb4")
c = db.cursor()

def satu(sql, *isi):
    c.execute(sql, isi)
    baris = c.fetchone()
    return baris[0] if baris else None

c.execute("INSERT IGNORE INTO jenis_beras(nama) VALUES('Campuran (simulasi)')")
jenis = satu("SELECT id FROM jenis_beras WHERE nama='Campuran (simulasi)'")

gudang, saldo_dibuat = {}, set()
for r in harian:
    kode = r["id_gudang"]
    if kode not in gudang:
        provinsi = r["wilayah_gudang"].replace("DKI ", "").replace("DI ", "")
        kp = satu("SELECT kode FROM wilayah WHERE tingkat='provinsi' AND nama LIKE %s", f"%{provinsi}%")
        # Lokasi desa hanya perwakilan provinsi, karena data simulasi tidak punya alamat
        desa = satu("SELECT kode FROM wilayah WHERE tingkat='desa_kelurahan' AND kode LIKE %s "
                    "ORDER BY kode LIMIT 1", f"{kp}.%")
        if not desa:
            raise SystemExit(f"Wilayah tidak ditemukan: {r['wilayah_gudang']}")
        c.execute("INSERT INTO gudang(kode,nama,kode_wilayah,kapasitas_ton) VALUES(%s,%s,%s,%s) "
                  "ON DUPLICATE KEY UPDATE nama=VALUES(nama)", (kode, r["nama_gudang"], desa, KAPASITAS))
        gudang[kode] = satu("SELECT id FROM gudang WHERE kode=%s", kode)
    g = gudang[kode]
    if kode not in saldo_dibuat:  # hari pertama menjadi saldo awal
        c.execute("INSERT INTO saldo_awal(gudang_id,jenis_beras_id,tanggal,volume_ton) VALUES(%s,%s,%s,%s) "
                  "ON DUPLICATE KEY UPDATE volume_ton=VALUES(volume_ton)",
                  (g, jenis, r["tanggal"], r["stok_akhir_ton"]))
        saldo_dibuat.add(kode)
        continue
    for tipe, kolom in (("penerimaan", "penerimaan_ton"), ("penyaluran", "penyaluran_ton")):
        volume = float(r[kolom] or 0)
        if volume > 0:
            c.execute("INSERT IGNORE INTO transaksi_logistik(kode_transaksi,gudang_id,jenis_beras_id,"
                      "jenis_transaksi,tanggal_waktu,volume_ton,keterangan) VALUES(%s,%s,%s,%s,%s,%s,'SIMULASI')",
                      (f"M4-{kode}-{r['tanggal']}-{tipe[:5]}", g, jenis, tipe, r["tanggal"] + " 12:00:00", volume))

# Ganti hasil analisis dari impor sebelumnya
c.execute("DELETE h FROM hasil_analisis h JOIN proses_data p ON p.id=h.proses_id WHERE p.nama_proses=%s", (PROSES,))
sekarang = datetime.now()
c.execute("INSERT INTO proses_data(nama_proses,sumber,mulai_pada,selesai_pada,jumlah_masuk,jumlah_berhasil,status) "
          "VALUES(%s,'simulasi',%s,%s,%s,%s,'selesai')", (PROSES, sekarang, sekarang, len(harian), len(harian)))
proses = c.lastrowid

def hasil(jenis_a, g, nama, nilai, satuan, tanggal):
    c.execute("INSERT INTO hasil_analisis(proses_id,jenis_analisis,gudang_id,metrik,nilai,satuan,"
              "periode_awal,periode_akhir) VALUES(%s,%s,%s,%s,%s,%s,%s,%s)",
              (proses, jenis_a, g, nama, nilai, satuan, tanggal, tanggal))

for r in terakhir:
    g, t = gudang[r["id_gudang"]], r["tanggal"]
    jenis_a = "stok_kritis" if r["status"] == "KRITIS" else "agregasi_stok"
    hasil(jenis_a, g, "stok_akhir", r["stok_akhir_ton"], "ton", t)
    if r["days_of_stock_coverage"]:
        hasil(jenis_a, g, "hari_cakupan", r["days_of_stock_coverage"], "hari", t)
for r in prediksi:
    hasil("peramalan", None, "prediksi_penyaluran", r["prediksi_penyaluran_ton"], "ton", r["tanggal"])
for kunci in ("mae_ma7", "rmse_ma7"):
    hasil("peramalan", None, kunci, metrik[kunci], "ton", metrik["tanggal_terakhir"])

db.commit()
print(f"Berhasil: {len(gudang)} gudang dan hasil analisis masuk ke dashboard.")
