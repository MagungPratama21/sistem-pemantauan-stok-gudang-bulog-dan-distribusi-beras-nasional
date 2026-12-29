"""Export the synthetic CSV to an Excel 97–2003 BIFF8 workbook."""
import csv
import math
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
P = struct.pack


def record(code, data=b""):
    return P("<HH", code, len(data)) + data


def bof(kind):
    return record(0x0809, P("<HHHHII", 0x0600, kind, 0x0DBB, 0x07CC, 0x41, 0x06))


def unicode_string(value, short=False):
    raw = value.encode("utf-16le")
    return P("<B" if short else "<H", len(raw) // 2) + b"\x01" + raw


def worksheet(rows):
    out = [bof(0x0010), record(0x0200, P("<IIHHH", 0, len(rows), 0, max(map(len, rows)), 0))]
    for r, row in enumerate(rows):
        for c, value in enumerate(row):
            if isinstance(value, (int, float)):
                out.append(record(0x0203, P("<HHHd", r, c, 1, float(value))))
            else:
                out.append(record(0x0204, P("<HHH", r, c, 1) + unicode_string(str(value))))
    out.append(record(0x023E, P("<HHHIHHI", 0x06B6, 0, 0, 0x0040, 0, 0, 0)))
    out.append(record(0x000A))
    return b"".join(out)


def compound(stream):
    # CFB version 3, one ordinary workbook stream, directory and FAT sectors.
    end, free, fatmark = 0xFFFFFFFE, 0xFFFFFFFF, 0xFFFFFFFD
    size = len(stream)
    count = math.ceil(size / 512)
    fats = 1
    while (count + 1 + fats) > fats * 128:
        fats += 1
    directory_sector = count
    fat_sectors = list(range(count + 1, count + 1 + fats))
    header = bytearray(512)
    header[:8] = bytes.fromhex("D0CF11E0A1B11AE1")
    struct.pack_into("<HHHHH", header, 24, 0x003E, 3, 0xFFFE, 9, 6)
    struct.pack_into("<IIIIIIIII", header, 40, 0, fats, directory_sector, 0, 4096, end, 0, end, 0)
    struct.pack_into("<109I", header, 76, *(fat_sectors + [free] * (109 - fats)))

    def entry(name, kind, child, start, length):
        e = bytearray(128)
        encoded = (name + "\0").encode("utf-16le")
        e[:len(encoded)] = encoded
        struct.pack_into("<HBBIII", e, 64, len(encoded), kind, 1, free, free, child)
        struct.pack_into("<IQ", e, 116, start, length)
        return e

    directory = entry("Root Entry", 5, 1, end, 0) + entry("Workbook", 2, free, 0, size)
    directory += bytes(512 - len(directory))
    fat = [free] * (fats * 128)
    for i in range(count):
        fat[i] = i + 1 if i + 1 < count else end
    fat[directory_sector] = end
    for i in fat_sectors:
        fat[i] = fatmark
    return bytes(header) + stream.ljust(count * 512, b"\0") + directory + P(f"<{len(fat)}I", *fat)


with (ROOT / "data/transaksi_sintetis.csv").open(encoding="utf-8", newline="") as f:
    rows = list(csv.reader(f))
for row in rows[1:]:
    row[7:11] = list(map(int, row[7:11]))
sources = [
    ["Jenis", "Sumber", "Keterangan"],
    ["Dataset", "scripts/generate_data.py", "Simulasi seed 42; bukan transaksi Bulog."],
    ["CSV", "data/transaksi_sintetis.csv", "Sumber langsung lembar Transaksi."],
    ["Konteks", "https://www.bps.go.id/id/pressrelease/2026/02/02/2545/luas-panen-padi-pada-tahun-2025-mencapai-sekitar-11-32-juta-hektare-dengan-produksi-padi-sebanyak-60-21-juta-ton-gabah-kering-giling-gkg.html", "Statistik produksi, bukan transaksi simulasi."],
    ["Portal", "https://satudata.badanpangan.go.id/", "Rujukan data pangan publik."],
]
sheets = [("Transaksi", worksheet(rows)), ("Sumber", worksheet(sources))]
font = record(0x0031, P("<HHHHHBBBB", 200, 0, 0x7FFF, 400, 0, 0, 0, 0, 0) + unicode_string("Arial", True))
xf = record(0x00E0, bytes(4) + bytes.fromhex("F5FF") + bytes(14)) + record(0x00E0, bytes(20))
window = record(0x003D, P("<9H", 0, 0, 16000, 9000, 0x0038, 0, 0, 1, 600))
prefix = bof(0x0005) + record(0x0042, P("<H", 1200)) + record(0x0022, P("<H", 0)) + window + font + xf
def bounds(offset, name):
    return record(0x0085, P("<IBB", offset, 0, 0) + unicode_string(name, True))
placeholder = b"".join(bounds(0, name) for name, _ in sheets)
offset = len(prefix) + len(placeholder) + 4
entries = []
for name, content in sheets:
    entries.append(bounds(offset, name))
    offset += len(content)
stream = prefix + b"".join(entries) + record(0x000A) + b"".join(s[1] for s in sheets)
target = ROOT / "data/Dataset_Stok_Beras_Sintetis.xls"
target.write_bytes(compound(stream))
print(target)
