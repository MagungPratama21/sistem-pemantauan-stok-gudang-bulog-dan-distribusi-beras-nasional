"""Generate deterministic, fictional rice logistics records for coursework."""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WAREHOUSES = [
    ("G01", "Gudang Contoh Medan", "Sumatera Utara"),
    ("G02", "Gudang Contoh Palembang", "Sumatera Selatan"),
    ("G03", "Gudang Contoh Jakarta", "DKI Jakarta"),
    ("G04", "Gudang Contoh Semarang", "Jawa Tengah"),
    ("G05", "Gudang Contoh Makassar", "Sulawesi Selatan"),
    ("G06", "Gudang Contoh Banjarmasin", "Kalimantan Selatan"),
]
FIELDS = ["id_transaksi", "tanggal", "id_gudang", "nama_gudang",
          "wilayah_gudang", "wilayah_tujuan", "jenis_beras",
          "stok_awal_ton", "penerimaan_ton", "penyaluran_ton",
          "stok_akhir_ton", "sumber"]


def generate():
    rng = random.Random(42)
    balances = {(g[0], k): rng.randint(160, 420)
                for g in WAREHOUSES for k in ("Medium", "Premium")}
    out = ROOT / "data" / "transaksi_sintetis.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(FIELDS)
        for day in range(60):
            tanggal = (date(2026, 11, 1) + timedelta(days=day)).isoformat()
            for gid, name, region in WAREHOUSES:
                for kind in ("Medium", "Premium"):
                    key = (gid, kind)
                    opening = balances[key]
                    incoming = rng.randint(5, 22)
                    outgoing = min(opening + incoming, rng.randint(8, 25))
                    closing = opening + incoming - outgoing
                    balances[key] = closing
                    destination = rng.choice([g[2] for g in WAREHOUSES if g[0] != gid])
                    writer.writerow([f"{tanggal}-{gid}-{kind}", tanggal, gid, name,
                                     region, destination, kind, opening, incoming,
                                     outgoing, closing, "sintetis"])
    return out


if __name__ == "__main__":
    print(generate())
