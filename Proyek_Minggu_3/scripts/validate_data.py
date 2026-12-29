"""Check the generated data without changing it."""
import csv
from datetime import date, timedelta
from pathlib import Path

path = Path(__file__).resolve().parents[1] / "data" / "transaksi_sintetis.csv"
seen = set()
previous = {}
count = 0
with path.open(encoding="utf-8", newline="") as stream:
    for row in csv.DictReader(stream):
        count += 1
        ident = row["id_transaksi"]
        assert ident not in seen, f"ID ganda: {ident}"
        seen.add(ident)
        day = date.fromisoformat(row["tanggal"])
        key = (row["id_gudang"], row["jenis_beras"])
        opening, incoming, outgoing, closing = (
            int(row[k]) for k in ("stok_awal_ton", "penerimaan_ton",
                                  "penyaluran_ton", "stok_akhir_ton"))
        assert min(opening, incoming, outgoing, closing) >= 0, ident
        assert opening + incoming - outgoing == closing, ident
        if key in previous:
            last_day, last_close = previous[key]
            assert day == last_day + timedelta(days=1), ident
            assert opening == last_close, ident
        previous[key] = (day, closing)
assert count == 720, count
assert len(previous) == 12, len(previous)
print(f"LULUS: {count} baris, {len(previous)} pasangan gudang-jenis.")
