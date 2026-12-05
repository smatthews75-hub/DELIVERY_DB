import os  # Membaca konfigurasi koneksi.
import math
from bson import ObjectId
from datetime import datetime
from pymongo import MongoClient  # Driver MongoDB untuk Python.

MONGO_URI = os.getenv("MONGO_URI",
                      "mongodb://localhost:27017")  # Alamat server MongoDB.
MONGO_DB = os.getenv("MONGO_DATABASE",
                     "db_sertifikat_perjalanan_mongo")  # Nama database MongoDB.

COLLECTIONS = {
    "barang": ["nama", "harga", "stok", "kategori"],
    "muatan_perjalanan": ["id_travel", "id_barang", "jumlah"],
    "komentar_pengemudi": ["id_travel", "rating", "komentar", "tanggal"],
}


class MognoConnector:
    def __init__(
            self,
            read_only=False
    ):
        self.client = MongoClient(
            MONGO_URI,
            serverSelectionTimeoutMS=3000
        )
        self.db = self.client[MONGO_DB]

        try:
            self.client.admin.command("ping")
            if not read_only:
                existing = self.db.list_collection_names()
                for collection in COLLECTIONS:
                    if collection not in existing:
                        self.db.create_collection(collection)
        except Exception:
            self.client.close()
            raise


class CRUD_mongo:
    def __init__(
            self,
            db,
            db_MySQL=None,
            read_only=False
    ):
        self.db = db
        self.db_MySQL = db_MySQL
        self.read_only = read_only

    def _require_write(self):
        if self.read_only:
            raise PermissionError("User hanya boleh melihat data.")

    def get_barang(
            self
    ):
        return list(
            self.db["barang"].find().sort(
                "_id"
            ))

    def get_komentar_pengemudi(
            self
    ):
        return list(
            self.db["komentar_pengemudi"].find().sort(
                "_id"
            ))

    def kurangi_stok(
            self,
            collection,
            data
    ):
        self._require_write()
        id_barang = data["_id"]
        jumlah = data["stock"]
        if type(jumlah) is not int or jumlah <= 0:
            raise ValueError("Jumlah harus lebih dari 0.")
        result = self.db["barang"].update_one(
            {"_id": id_barang, "stok": {"$gte": jumlah}},
            {"$inc": {"stok": -jumlah}},
        )
        if result.matched_count == 0:
            raise ValueError("stok tidak cukup atau barang tidak ditemukan")

    def tambahkan_stok(
            self,
            collection,
            data
    ):
        self._require_write()
        id_barang = data["_id"]
        jumlah = data["stock"]
        if type(jumlah) is not int or jumlah <= 0:
            raise ValueError("Jumlah harus lebih dari 0.")
        result = self.db["barang"].update_one(
            {"_id": id_barang},
            {"$inc": {"stok": jumlah}},
        )
        if result.matched_count == 0:
            raise ValueError("stok tidak cukup atau barang tidak ditemukan")

    def insert_barang(
            self,
            data
    ):
        self._require_write()
        result = {}
        result["nama"] = data["nama"]
        result["harga"] = data["harga"]
        result["stok"] = data["stok"]
        result["kategori"] = data["kategori"]
        if math.isnan(result["harga"]) or result["harga"] < 0 or type(result["stok"]) is not int or result["stok"] < 0:
            raise ValueError("Harga dan stok harus tidak negatif, serta harga bukan NaN.")
        if not result["nama"].strip() or not result["kategori"].strip():
            raise ValueError("Nama dan kategori wajib diisi.")
        return self.db["barang"].insert_one(result).inserted_id

    def insert_perjalanan(
            self,
            data
    ):
        self._require_write()
        result = {}
        result["id_travel"] = data["id_travel"]
        result["id_barang"] = ObjectId(str(data["id_barang"]))
        result["jumlah"] = data["jumlah"]
        if type(result["jumlah"]) is not int or result["jumlah"] <= 0:
            raise ValueError("Jumlah muatan harus lebih dari 0.")
        self._require_travel(result["id_travel"])
        if self.db["barang"].find_one({"_id": result["id_barang"]}) is None:
            raise ValueError("ID Barang tidak ditemukan.")
        return self.db["muatan_perjalanan"].insert_one(result).inserted_id

    def insert_komentar_pengemudi(
            self,
            data
    ):
        self._require_write()
        result = {}
        result["id_travel"] = data["id_travel"]
        result["rating"] = data["rating"]
        result["komentar"] = data["komentar"]
        result["tanggal"] = data["tanggal"]
        if type(result["rating"]) is not int or not 1 <= result["rating"] <= 5:
            raise ValueError("Rating harus antara 1 dan 5.")
        if not result["komentar"].strip():
            raise ValueError("Komentar wajib diisi.")
        if not isinstance(result["tanggal"], datetime):
            raise ValueError("Tanggal komentar harus berupa datetime.")
        self._require_travel(result["id_travel"])
        return self.db["komentar_pengemudi"].insert_one(result).inserted_id

    def find_rating_pengemudi(
            self,
            rating
    ):
        if type(rating) is not int or not 1 <= rating <= 5:
            raise ValueError("Minimum rating harus antara 1 dan 5.")
        return self.db["komentar_pengemudi"].find(
            {
                "rating": {"$gte": rating}
            },
            {
                "_id": 1,
                "id_travel": 1,
                "rating": 1,
                "komentar": 1,
                "tanggal": 1
            }
        )

    def find_komentar_by_travel(self, id_travel):
        return self.db["komentar_pengemudi"].find({"id_travel": id_travel})

    def update_komentar_pengemudi(
            self,
            _id,
            komentar
            ):
        self._require_write()
        if not komentar.strip():
            raise ValueError("Komentar wajib diisi.")
        result = self.db["komentar_pengemudi"].update_one(
            {"_id": _id},
            {"$set": {"komentar": komentar}}
        )
        if result.matched_count == 0:
            raise ValueError("Komentar tidak ditemukan.")
        return result

    def delete_komentar_pengemudi(
            self,
            _id
    ):
        self._require_write()
        result = self.db["komentar_pengemudi"].delete_one(
            {"_id": _id}
        )
        if result.deleted_count == 0:
            raise ValueError("Komentar tidak ditemukan.")
        return result

    def _require_travel(self, id_travel):
        if type(id_travel) is not int or id_travel <= 0:
            raise ValueError("ID Travel harus berupa bilangan bulat positif.")
        if self.db_MySQL is None:
            raise ValueError("Koneksi MySQL diperlukan untuk memeriksa ID Travel.")
        if not self.db_MySQL.query_using_id_travel_from_MySQL(id_travel):
            raise ValueError("ID Travel tidak ditemukan di MySQL.")

    def has_travel_reference(self, id_travel):
        query = {"id_travel": id_travel}
        return (self.db["komentar_pengemudi"].find_one(query) is not None
                or self.db["muatan_perjalanan"].find_one(query) is not None)
