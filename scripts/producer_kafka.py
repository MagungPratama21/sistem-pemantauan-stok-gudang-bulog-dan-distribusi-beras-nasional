import csv, json, time
from kafka import KafkaProducer

producer = KafkaProducer(bootstrap_servers="localhost:9092",
                         value_serializer=lambda v: json.dumps(v).encode("utf-8"))

with open("Proyek_Minggu_3/data/transaksi_sintetis.csv", encoding="utf-8-sig") as f:
    for nomor, baris in enumerate(csv.DictReader(f), 1):
        producer.send("stok-beras", baris)
        print(nomor, baris["id_transaksi"])
        time.sleep(0.05)

producer.flush()
print("Selesai terkirim.")
