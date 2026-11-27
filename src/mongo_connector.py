"""
mongo_connector.py  -  Koneksi & operasi MongoDB (PyMongo)
Database : db_sertifikat_perjalanan_mongo

Collection (semuanya terhubung ke MySQL lewat id_travel = Travel_Log.id_travel):
  barang             : nama, harga, stok, kategori                       (katalog barang)
  muatan_perjalanan  : id_travel, id_barang -> barang._id, jumlah        (barang yang diangkut)
  komentar_pengemudi : id_travel, rating, komentar, tanggal              (komentar saat/atau setelah tiba)

Tidak ada foreign key antar-database, jadi konsistensi dijaga di aplikasi:
 - muatan mengurangi stok barang secara atomik ($inc dengan syarat stok >= jumlah)
 - barang yang masih dipakai muatan tidak boleh dihapus
 - menghapus perjalanan di MySQL membersihkan muatan & komentarnya di sini

Konfigurasi: MONGO_URI (default mongodb://localhost:27017), MONGO_DATABASE
"""
import os
import re
from datetime import datetime, timedelta

from bson import ObjectId
from pymongo import MongoClient

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MONGO_DB = os.getenv("MONGO_DATABASE", "db_sertifikat_perjalanan_mongo")

SEED_BARANG = [
    ("Laptop Asus A14", 8500000, 20, "Elektronik"),
    ("Smartphone Redmi 13", 2300000, 40, "Elektronik"),
    ("Headset Bluetooth", 350000, 60, "Elektronik"),
    ("Beras Premium 5kg", 75000, 200, "Makanan"),
    ("Minyak Goreng 2L", 38000, 100, "Makanan"),
    ("Mie Instan Dus", 110000, 80, "Makanan"),
    ("Kaos Polos Katun", 65000, 100, "Pakaian"),
    ("Jaket Hoodie", 220000, 30, "Pakaian"),
    ("Kursi Kantor", 750000, 15, "Furnitur"),
    ("Meja Lipat", 420000, 0, "Furnitur"),
    ("Buku Tulis 1 Pak", 30000, 200, "Alat Tulis"),
    ("Pulpen Gel Box", 45000, 150, "Alat Tulis"),
]

# (urutan perjalanan, nama barang, jumlah)  -- urutan = urutan id_travel di MySQL
SEED_MUATAN = [
    (1, "Laptop Asus A14", 2), (1, "Headset Bluetooth", 1), (2, "Beras Premium 5kg", 20),
    (3, "Kursi Kantor", 3), (4, "Mie Instan Dus", 10), (5, "Smartphone Redmi 13", 5),
    (6, "Minyak Goreng 2L", 15), (7, "Jaket Hoodie", 4), (8, "Headset Bluetooth", 6),
    (9, "Buku Tulis 1 Pak", 30), (10, "Pulpen Gel Box", 25), (11, "Kaos Polos Katun", 12),
    (12, "Beras Premium 5kg", 30),
]
# (urutan perjalanan yang sudah tiba, rating, komentar, hari lalu)
SEED_KOMENTAR = [
    (1, 5, "Barang aman, kemasan rapi dan tiba tepat waktu.", 19),
    (2, 4, "Muatan berat tapi lokasi bongkar mudah diakses.", 18),
    (3, 3, "Kemasan agak longgar, perlu pengikat tambahan.", 17),
    (5, 2, "Alamat kurang jelas, terlambat satu jam.", 15),
    (6, 5, "Penerima ramah, bongkar muat cepat.", 14),
    (7, 4, "Barang ringan, tidak ada kendala.", 13),
    (9, 3, "Dus sedikit penyok saat diterima dari gudang.", 11),
    (10, 5, "Pengiriman lancar, jalur tol sepi.", 10),
    (11, 4, "Gudang tujuan buka sesuai jadwal.", 9),
    (12, 1, "Barang basah karena hujan, kemasan tidak kedap.", 8),
]


def _regex(teks):
    return {"$regex": re.escape(teks), "$options": "i"}


def _oid(nilai):
    return nilai if isinstance(nilai, ObjectId) else ObjectId(str(nilai))


class MongoDatabase:
    def __init__(self, uri=MONGO_URI, db_name=MONGO_DB):
        self.client = MongoClient(uri, serverSelectionTimeoutMS=3000)
        self.client.admin.command("ping")          # gagal cepat bila server mati
        self.db = self.client[db_name]
        self.barang = self.db["barang"]
        self.muatan = self.db["muatan_perjalanan"]
        self.komentar = self.db["komentar_pengemudi"]
        self.barang.create_index("nama")
        self.muatan.create_index("id_travel")
        self.komentar.create_index("id_travel")
        # komentar versi lama (tanpa id_travel) dibuang agar skema seragam
        self.komentar.delete_many({"id_travel": {"$exists": False}})
        self._seed_barang()

    # ------------------------------------------------------------------ seed
    def _seed_barang(self):
        if self.barang.count_documents({}) == 0:
            self.barang.insert_many(
                [{"nama": n, "harga": h, "stok": s, "kategori": k} for n, h, s, k in SEED_BARANG])

    def seed_perjalanan(self, daftar_id_travel, sudah_tiba):
        """Isi muatan & komentar contoh (hanya bila kosong). id_travel diambil dari MySQL
        sehingga selalu merujuk ke perjalanan yang benar-benar ada.
        sudah_tiba: set id_travel yang waktu_kedatangannya terisi."""
        if not daftar_id_travel:
            return
        id_barang = {d["nama"]: d["_id"] for d in self.barang.find({}, {"nama": 1})}
        if self.muatan.count_documents({}) == 0:
            for urut, nama, jumlah in SEED_MUATAN:
                if urut <= len(daftar_id_travel) and nama in id_barang:
                    try:
                        self.tambah_muatan(daftar_id_travel[urut - 1], id_barang[nama], jumlah)
                    except ValueError:      # stok tidak cukup -> lewati
                        pass
        if self.komentar.count_documents({}) == 0:
            docs = []
            for urut, rating, teks, hari in SEED_KOMENTAR:
                if urut <= len(daftar_id_travel) and daftar_id_travel[urut - 1] in sudah_tiba:
                    docs.append({
                        "id_travel": int(daftar_id_travel[urut - 1]),
                        "rating": rating,
                        "komentar": teks,
                        "tanggal": datetime.now().replace(microsecond=0) - timedelta(days=hari),
                    })
            if docs:
                self.komentar.insert_many(docs)

    # ---------------------------------------------------------------- BARANG
    def list_barang(self, keyword="", min_harga=None):
        """Filter di sisi MongoDB: $regex + $gte, dengan projection."""
        q = {}
        if keyword:
            q["$or"] = [{"nama": _regex(keyword)}, {"kategori": _regex(keyword)}]
        if min_harga is not None:
            q["harga"] = {"$gte": min_harga}
        proj = {"nama": 1, "harga": 1, "stok": 1, "kategori": 1}
        return list(self.barang.find(q, proj).sort("nama", 1))

    def tambah_barang(self, nama, harga, stok, kategori):
        return self.barang.insert_one(
            {"nama": nama, "harga": harga, "stok": stok, "kategori": kategori}).inserted_id

    def ubah_barang(self, _id, nama, harga, stok, kategori):
        return self.barang.update_one(
            {"_id": ObjectId(_id)},
            {"$set": {"nama": nama, "harga": harga, "stok": stok, "kategori": kategori}})

    def hapus_barang(self, _id):
        oid = ObjectId(_id)
        if self.muatan.count_documents({"id_barang": oid}, limit=1):
            raise ValueError("Barang tidak bisa dihapus: masih dipakai pada muatan perjalanan.")
        return self.barang.delete_one({"_id": oid})

    def diskon_kategori(self, kategori, persen):
        """update_many: kurangi harga semua barang pada satu kategori (butuh MongoDB 4.2+)."""
        faktor = 1 - persen / 100.0
        return self.barang.update_many(
            {"kategori": kategori},
            [{"$set": {"harga": {"$round": [{"$multiply": ["$harga", faktor]}, 0]}}}])

    def hapus_stok_habis(self):
        """delete_many: buang barang stok <= 0 yang tidak dipakai muatan."""
        dipakai = self.muatan.distinct("id_barang")
        return self.barang.delete_many({"stok": {"$lte": 0}, "_id": {"$nin": dipakai}})

    def kategori(self):
        return sorted(k for k in self.barang.distinct("kategori") if k)

    def opsi_barang(self):
        return [(str(d["_id"]), d["nama"])
                for d in self.barang.find({}, {"nama": 1}).sort("nama", 1)]

    # ------------------------------------------------- MUATAN (barang per perjalanan)
    def _ambil_stok(self, id_barang, jumlah):
        """Kurangi stok secara atomik; gagal bila stok kurang (tidak pernah jadi negatif)."""
        r = self.barang.update_one({"_id": _oid(id_barang), "stok": {"$gte": jumlah}},
                                   {"$inc": {"stok": -jumlah}})
        if r.matched_count == 0:
            raise ValueError("Stok barang tidak cukup atau barang tidak ditemukan.")

    def _kembalikan_stok(self, id_barang, jumlah):
        self.barang.update_one({"_id": _oid(id_barang)}, {"$inc": {"stok": jumlah}})

    @staticmethod
    def _pipeline_muatan(match=None, keyword=""):
        pipe = [{"$match": match}] if match else []
        pipe.append({"$lookup": {"from": "barang", "localField": "id_barang",
                                 "foreignField": "_id", "as": "b"}})
        pipe.append({"$unwind": {"path": "$b", "preserveNullAndEmptyArrays": True}})
        if keyword:
            pipe.append({"$match": {"b.nama": _regex(keyword)}})
        pipe.append({"$project": {"id_travel": 1, "id_barang": 1, "jumlah": 1, "nama": "$b.nama",
                                  "kategori": "$b.kategori", "harga": "$b.harga"}})
        pipe.append({"$sort": {"id_travel": 1, "nama": 1}})
        return pipe

    def list_muatan(self, keyword="", min_jumlah=None):
        match = {"jumlah": {"$gte": min_jumlah}} if min_jumlah is not None else None
        return list(self.muatan.aggregate(self._pipeline_muatan(match, keyword)))

    def muatan_travel(self, id_travel):
        return list(self.muatan.aggregate(self._pipeline_muatan({"id_travel": int(id_travel)})))

    def tambah_muatan(self, id_travel, id_barang, jumlah):
        self._ambil_stok(id_barang, jumlah)
        try:
            return self.muatan.insert_one({"id_travel": int(id_travel), "id_barang": _oid(id_barang),
                                           "jumlah": int(jumlah)}).inserted_id
        except Exception:
            self._kembalikan_stok(id_barang, jumlah)      # kompensasi
            raise

    def ubah_muatan(self, _id, id_travel, id_barang, jumlah):
        lama = self.muatan.find_one({"_id": ObjectId(_id)})
        if not lama:
            raise ValueError("Muatan tidak ditemukan.")
        self._kembalikan_stok(lama["id_barang"], lama["jumlah"])
        try:
            self._ambil_stok(id_barang, jumlah)
        except Exception:
            self._ambil_stok(lama["id_barang"], lama["jumlah"])   # pulihkan keadaan semula
            raise
        return self.muatan.update_one(
            {"_id": lama["_id"]},
            {"$set": {"id_travel": int(id_travel), "id_barang": _oid(id_barang), "jumlah": int(jumlah)}})

    def hapus_muatan(self, _id):
        lama = self.muatan.find_one({"_id": ObjectId(_id)})
        if not lama:
            return None
        hasil = self.muatan.delete_one({"_id": lama["_id"]})
        self._kembalikan_stok(lama["id_barang"], lama["jumlah"])
        return hasil

    def hapus_data_travel(self, id_travel, kembalikan_stok):
        """Dipanggil setelah perjalanan dihapus di MySQL.
        Perjalanan yang belum tiba dibatalkan -> stok muatannya dikembalikan."""
        id_travel = int(id_travel)
        if kembalikan_stok:
            for m in self.muatan.find({"id_travel": id_travel}):
                self._kembalikan_stok(m["id_barang"], m["jumlah"])
        self.muatan.delete_many({"id_travel": id_travel})
        self.komentar.delete_many({"id_travel": id_travel})

    # ----------------------------------------------------- KOMENTAR PENGEMUDI
    def list_komentar(self, keyword="", min_rating=None):
        q = {}
        if keyword:
            q["komentar"] = _regex(keyword)
        if min_rating is not None:
            q["rating"] = {"$gte": min_rating}
        proj = {"id_travel": 1, "rating": 1, "komentar": 1, "tanggal": 1}
        return list(self.komentar.find(q, proj).sort("tanggal", -1))

    def komentar_travel(self, id_travel):
        return list(self.komentar.find({"id_travel": int(id_travel)},
                                       {"rating": 1, "komentar": 1, "tanggal": 1}).sort("tanggal", 1))

    def tambah_komentar(self, id_travel, rating, teks):
        return self.komentar.insert_one({
            "id_travel": int(id_travel),
            "rating": int(rating),
            "komentar": teks,
            "tanggal": datetime.now().replace(microsecond=0),
        }).inserted_id

    def ubah_komentar(self, _id, id_travel, rating, teks):
        return self.komentar.update_one(
            {"_id": ObjectId(_id)},
            {"$set": {"id_travel": int(id_travel), "rating": int(rating), "komentar": teks}})

    def hapus_komentar(self, _id):
        return self.komentar.delete_one({"_id": ObjectId(_id)})

    def close(self):
        self.client.close()
