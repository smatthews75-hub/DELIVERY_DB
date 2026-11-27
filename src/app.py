"""
app.py  -  Aplikasi Sertifikat & Perjalanan (satu halaman Tkinter)
MySQL  : Orang+Sertifikat, Tipe, Lokasi, Travel_Log      (sql_connector.py)
MongoDB: barang, muatan_perjalanan, komentar_pengemudi    (mongo_connector.py)
Hubungan MySQL-MongoDB: id_travel (Travel_Log) dirujuk oleh muatan & komentar di MongoDB.

Jalankan:  python app.py
Install :  pip install mysql-connector-python pymongo
"""
import re
import tkinter as tk
from dataclasses import dataclass
from datetime import datetime
from tkinter import ttk, messagebox, simpledialog

from mysql.connector import Error as MySQLError
from pymongo.errors import PyMongoError

from sql_connector import MySQLDatabase
from mongo_connector import MongoDatabase


# ============================================================== util validasi
def wajib(nilai, label, maks=None):
    nilai = (nilai or "").strip()
    if not nilai:
        raise ValueError(f"{label} wajib diisi.")
    if maks and len(nilai) > maks:
        raise ValueError(f"{label} maksimal {maks} karakter.")
    return nilai


def parse_tanggal(teks, label):
    try:
        return datetime.strptime(teks.strip(), "%Y-%m-%d").strftime("%Y-%m-%d")
    except ValueError:
        raise ValueError(f"{label} harus berformat YYYY-MM-DD, contoh 2026-11-20.")


def parse_waktu(teks, label):
    teks = teks.strip()
    for f in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            return datetime.strptime(teks, f)
        except ValueError:
            pass
    raise ValueError(f"{label} harus berformat YYYY-MM-DD HH:MM[:SS], contoh 2026-11-20 08:30.")


def rupiah(n):
    try:
        return "Rp " + f"{int(n):,}".replace(",", ".")
    except (TypeError, ValueError):
        return "Rp -"


def pesan_mysql(e):
    no = getattr(e, "errno", None)
    if no in (1451, 1217):
        return ("Data tidak bisa dihapus/diubah karena masih dipakai tabel lain "
                "(ON DELETE RESTRICT).")
    if no == 1062:
        return "Data duplikat: nilai tersebut sudah ada (UNIQUE)."
    if no in (3819, 4025):
        return "Waktu kedatangan harus lebih besar dari waktu keberangkatan (CHECK)."
    if no == 1452:
        return "Data induk (orang/lokasi/tipe) tidak ditemukan (FOREIGN KEY)."
    return f"Kesalahan MySQL: {e}"


# ================================================================ definisi form
@dataclass
class Field:
    key: str
    label: str
    kind: str = "text"        # text | combo (pilih dari daftar) | combo_edit (boleh ketik)
    options: object = None    # callable(entity) -> [(nilai, label)]
    required: bool = True
    default: object = ""      # string atau callable


# ================================================================== entitas
class Entity:
    title = ""
    butuh = ()          # sumber data yang wajib tersambung: "sql" / "mongo"
    punya_detail = False
    columns = []        # (key, judul, lebar)
    fields = []
    min_label = None    # label filter angka (mis. "Harga ≥"), None = tanpa filter angka

    def __init__(self, app):
        self.app = app

    def rows(self, keyword, minval):
        raise NotImplementedError

    def validate(self, v):
        return v

    def create(self, v):
        raise NotImplementedError

    def update(self, rid, v):
        raise NotImplementedError

    def delete(self, rid):
        raise NotImplementedError


class OrangEntity(Entity):
    title = "Pengemudi + Sertifikat (MySQL)"
    butuh = ("sql",)
    columns = [("id_orang", "ID", 50), ("nama", "Nama", 150), ("nomor_telepon", "Telepon", 120),
               ("nama_tipe", "Tipe Sertifikat", 140), ("tanggal_terbit", "Tgl Terbit", 100)]
    fields = [
        Field("nama", "Nama"),
        Field("nomor_telepon", "Nomor Telepon"),
        Field("id_tipe", "Tipe Sertifikat", "combo", lambda e: e.app.sql.opsi_tipe()),
        Field("tanggal_terbit", "Tgl Terbit (YYYY-MM-DD)", default=lambda: datetime.now().strftime("%Y-%m-%d")),
    ]

    def rows(self, kw, _):
        return [dict(r, _id=r["id_orang"], tanggal_terbit=str(r["tanggal_terbit"] or ""))
                for r in self.app.sql.list_orang(kw)]

    def validate(self, v):
        v["nama"] = wajib(v["nama"], "Nama", 100)
        v["nomor_telepon"] = wajib(v["nomor_telepon"], "Nomor telepon", 25)
        if not re.fullmatch(r"\+?[0-9]{6,24}", v["nomor_telepon"]):
            raise ValueError("Nomor telepon hanya angka (boleh diawali +), 6-25 digit.")
        if not v["id_tipe"]:
            raise ValueError("Tipe sertifikat wajib dipilih - setiap orang harus punya tepat satu sertifikat.")
        v["tanggal_terbit"] = parse_tanggal(v["tanggal_terbit"], "Tanggal terbit")
        return v

    def create(self, v):   # transaksi: INSERT Orang + INSERT Sertifikat -> COMMIT
        self.app.sql.daftar_orang(v["nama"], v["nomor_telepon"], v["id_tipe"], v["tanggal_terbit"])

    def update(self, rid, v):
        self.app.sql.ubah_orang(rid, v["nama"], v["nomor_telepon"], v["id_tipe"], v["tanggal_terbit"])

    def delete(self, rid):
        self.app.sql.hapus_orang(rid)   # transaksi; ditolak (RESTRICT) bila masih punya Travel_Log


class TipeEntity(Entity):
    title = "Tipe Sertifikat (MySQL)"
    butuh = ("sql",)
    columns = [("id_tipe", "ID", 50), ("nama_tipe", "Nama Tipe", 250),
               ("jumlah_sertifikat", "Jumlah Sertifikat", 130)]
    fields = [Field("nama_tipe", "Nama Tipe")]

    def rows(self, kw, _):
        return [dict(r, _id=r["id_tipe"]) for r in self.app.sql.list_tipe(kw)]

    def validate(self, v):
        v["nama_tipe"] = wajib(v["nama_tipe"], "Nama tipe", 100)
        return v

    def create(self, v):
        self.app.sql.tambah_tipe(v["nama_tipe"])

    def update(self, rid, v):
        self.app.sql.ubah_tipe(rid, v["nama_tipe"])

    def delete(self, rid):
        self.app.sql.hapus_tipe(rid)


class LokasiEntity(Entity):
    title = "Lokasi (MySQL)"
    butuh = ("sql",)
    columns = [("id_lokasi", "ID", 50), ("nama_lokasi", "Nama Lokasi", 150), ("alamat", "Alamat", 200),
               ("kota", "Kota", 110), ("jumlah_kunjungan", "Kunjungan", 80)]
    fields = [Field("nama_lokasi", "Nama Lokasi"), Field("alamat", "Alamat"), Field("kota", "Kota")]

    def rows(self, kw, _):
        return [dict(r, _id=r["id_lokasi"]) for r in self.app.sql.list_lokasi(kw)]

    def validate(self, v):
        v["nama_lokasi"] = wajib(v["nama_lokasi"], "Nama lokasi", 120)
        v["alamat"] = wajib(v["alamat"], "Alamat", 255)
        v["kota"] = wajib(v["kota"], "Kota", 100)
        return v

    def create(self, v):
        self.app.sql.tambah_lokasi(v["nama_lokasi"], v["alamat"], v["kota"])

    def update(self, rid, v):
        self.app.sql.ubah_lokasi(rid, v["nama_lokasi"], v["alamat"], v["kota"])

    def delete(self, rid):
        self.app.sql.hapus_lokasi(rid)


class TravelEntity(Entity):
    title = "Travel Log (MySQL)"
    butuh = ("sql",)
    columns = [("id_travel", "ID", 50), ("nama", "Pengemudi", 120), ("nama_lokasi", "Lokasi Tujuan", 130),
               ("waktu_keberangkatan", "Berangkat", 140), ("waktu_kedatangan", "Tiba", 140)]
    fields = [
        Field("id_orang", "Pengemudi", "combo", lambda e: e.app.sql.opsi_orang()),
        Field("id_lokasi", "Lokasi Tujuan", "combo", lambda e: e.app.sql.opsi_lokasi()),
        Field("waktu_keberangkatan", "Berangkat (YYYY-MM-DD HH:MM)",
              default=lambda: datetime.now().strftime("%Y-%m-%d %H:%M")),
        Field("waktu_kedatangan", "Tiba (kosong = belum tiba)", required=False),
    ]

    def rows(self, kw, _):
        return [dict(r, _id=r["id_travel"]) for r in self.app.sql.list_travel(kw)]

    def validate(self, v):
        if not v["id_orang"]:
            raise ValueError("Pengemudi wajib dipilih.")
        if not v["id_lokasi"]:
            raise ValueError("Lokasi tujuan wajib dipilih.")
        brk = parse_waktu(v["waktu_keberangkatan"], "Waktu keberangkatan")
        tiba = parse_waktu(v["waktu_kedatangan"], "Waktu kedatangan") if v["waktu_kedatangan"].strip() else None
        if tiba and tiba <= brk:
            raise ValueError("Waktu kedatangan harus lebih besar dari waktu keberangkatan.")
        v["waktu_keberangkatan"] = brk.strftime("%Y-%m-%d %H:%M:%S")
        v["waktu_kedatangan"] = tiba.strftime("%Y-%m-%d %H:%M:%S") if tiba else None
        return v

    def create(self, v):
        self.app.sql.tambah_travel(v["id_orang"], v["id_lokasi"], v["waktu_keberangkatan"], v["waktu_kedatangan"])

    def update(self, rid, v):
        self.app.sql.ubah_travel(rid, v["id_orang"], v["id_lokasi"], v["waktu_keberangkatan"], v["waktu_kedatangan"])

    def delete(self, rid):
        belum_tiba = not self.app.rows.get(str(rid), {}).get("waktu_kedatangan")
        self.app.sql.hapus_travel(rid)
        if self.app.mongo:   # bersihkan muatan & komentar perjalanan ini di MongoDB
            self.app.mongo.hapus_data_travel(rid, kembalikan_stok=belum_tiba)

    punya_detail = True

    def detail(self, row):
        """Gabungan data MySQL (orang, sertifikat, lokasi, waktu) + MongoDB (muatan, komentar)."""
        d = self.app.sql.detail_travel(row["_id"])
        if not d:
            return "Perjalanan tidak ditemukan."
        out = [f"PERJALANAN #{d['id_travel']}",
               f"Pengemudi : {d['nama']} ({d['nomor_telepon']}) - {d['nama_tipe'] or 'tanpa sertifikat'}",
               f"Tujuan    : {d['nama_lokasi']}, {d['alamat']}, {d['kota']}",
               f"Berangkat : {d['waktu_keberangkatan']}",
               f"Tiba      : {d['waktu_kedatangan'] or 'belum tiba'}"]
        if self.app.mongo:
            out.append("")
            out.append("Muatan (MongoDB):")
            muatan = self.app.mongo.muatan_travel(d["id_travel"])
            for m in muatan:
                out.append(f"  - {m.get('nama', '(barang dihapus)')} x{m['jumlah']}"
                           f"  [{m.get('kategori', '-')}, {rupiah(m.get('harga', 0))}]")
            if not muatan:
                out.append("  (belum ada muatan)")
            out.append("Komentar (MongoDB):")
            komentar = self.app.mongo.komentar_travel(d["id_travel"])
            for k in komentar:
                out.append(f"  - {'*' * k['rating']} ({k['rating']}/5) \"{k['komentar']}\" "
                           f"- {k['tanggal'].strftime('%Y-%m-%d %H:%M')}")
            if not komentar:
                out.append("  (belum ada komentar)")
        return "\n".join(out)


class BarangEntity(Entity):
    title = "Barang (MongoDB)"
    butuh = ("mongo",)
    min_label = "Harga ≥"
    columns = [("nama", "Nama Barang", 200), ("harga", "Harga", 100), ("stok", "Stok", 70),
               ("kategori", "Kategori", 120)]
    fields = [
        Field("nama", "Nama Barang"),
        Field("harga", "Harga (Rp)"),
        Field("stok", "Stok"),
        Field("kategori", "Kategori", "combo_edit", lambda e: [(k, k) for k in e.app.mongo.kategori()]),
    ]

    def rows(self, kw, minval):
        hasil = []
        for d in self.app.mongo.list_barang(kw, minval):
            h = d.get("harga", 0)
            hasil.append(dict(d, _id=str(d["_id"]), harga=int(h) if float(h).is_integer() else h))
        return hasil

    def validate(self, v):
        v["nama"] = wajib(v["nama"], "Nama barang", 150)
        v["kategori"] = wajib(v["kategori"], "Kategori", 60)
        try:
            harga = float(v["harga"].replace(",", "."))
            stok = int(v["stok"])
        except ValueError:
            raise ValueError("Harga harus angka dan stok harus bilangan bulat.")
        if harga < 0 or stok < 0:
            raise ValueError("Harga dan stok tidak boleh negatif.")
        v["harga"] = int(harga) if harga == int(harga) else harga
        v["stok"] = stok
        return v

    def create(self, v):
        self.app.mongo.tambah_barang(v["nama"], v["harga"], v["stok"], v["kategori"])

    def update(self, rid, v):
        self.app.mongo.ubah_barang(rid, v["nama"], v["harga"], v["stok"], v["kategori"])

    def delete(self, rid):
        self.app.mongo.hapus_barang(rid)


def label_travel(app):
    return {val: lbl for val, lbl in app.sql.opsi_travel()}


class MuatanEntity(Entity):
    title = "Muatan Perjalanan (MongoDB)"
    butuh = ("sql", "mongo")
    min_label = "Jumlah ≥"
    columns = [("perjalanan", "Perjalanan (MySQL)", 220), ("nama_barang", "Barang", 160),
               ("kategori", "Kategori", 100), ("harga", "Harga", 90), ("jumlah", "Jumlah", 70)]
    fields = [
        Field("id_travel", "Perjalanan (dari MySQL)", "combo", lambda e: e.app.sql.opsi_travel()),
        Field("id_barang", "Barang", "combo", lambda e: e.app.mongo.opsi_barang()),
        Field("jumlah", "Jumlah", default="1"),
    ]

    def rows(self, kw, minval):
        label = label_travel(self.app)
        return [{
            "_id": str(d["_id"]), "id_travel": d["id_travel"], "id_barang": str(d.get("id_barang", "")),
            "perjalanan": label.get(d["id_travel"], f"#{d['id_travel']} (dihapus)"),
            "nama_barang": d.get("nama", "(barang dihapus)"), "kategori": d.get("kategori", "-"),
            "harga": d.get("harga", ""), "jumlah": d["jumlah"],
        } for d in self.app.mongo.list_muatan(kw, minval)]

    def validate(self, v):
        if not v["id_travel"]:
            raise ValueError("Perjalanan wajib dipilih.")
        if not v["id_barang"]:
            raise ValueError("Barang wajib dipilih.")
        try:
            v["jumlah"] = int(v["jumlah"])
        except ValueError:
            raise ValueError("Jumlah harus bilangan bulat.")
        if v["jumlah"] <= 0:
            raise ValueError("Jumlah harus lebih dari 0.")
        return v

    def create(self, v):   # mengurangi stok barang secara atomik
        if not self.app.sql.travel_ada(v["id_travel"]):
            raise ValueError("Perjalanan tidak ditemukan di MySQL.")
        self.app.mongo.tambah_muatan(v["id_travel"], v["id_barang"], v["jumlah"])

    def update(self, rid, v):
        self.app.mongo.ubah_muatan(rid, v["id_travel"], v["id_barang"], v["jumlah"])

    def delete(self, rid):   # stok dikembalikan
        self.app.mongo.hapus_muatan(rid)


class KomentarEntity(Entity):
    title = "Komentar Pengemudi (MongoDB)"
    butuh = ("sql", "mongo")
    min_label = "Rating ≥"
    columns = [("perjalanan", "Perjalanan (MySQL)", 220), ("rating", "Rating", 60),
               ("komentar", "Komentar", 340), ("tanggal", "Tanggal", 130)]
    fields = [
        Field("id_travel", "Perjalanan (dari MySQL)", "combo", lambda e: e.app.sql.opsi_travel()),
        Field("rating", "Rating (1-5)", "combo", lambda e: [(i, str(i)) for i in range(1, 6)], default="5"),
        Field("komentar", "Komentar"),
    ]

    def rows(self, kw, minval):
        label = label_travel(self.app)
        return [{
            "_id": str(d["_id"]), "id_travel": d["id_travel"],
            "perjalanan": label.get(d["id_travel"], f"#{d['id_travel']} (dihapus)"),
            "rating": d["rating"], "komentar": d["komentar"],
            "tanggal": d["tanggal"].strftime("%Y-%m-%d %H:%M"),
        } for d in self.app.mongo.list_komentar(kw, minval)]

    def validate(self, v):
        if not v["id_travel"]:
            raise ValueError("Perjalanan wajib dipilih.")
        v["komentar"] = wajib(v["komentar"], "Komentar", 500)
        if v["rating"] not in (1, 2, 3, 4, 5):
            raise ValueError("Rating harus 1 sampai 5.")
        return v

    def create(self, v):
        if not self.app.sql.travel_ada(v["id_travel"]):
            raise ValueError("Perjalanan tidak ditemukan di MySQL.")
        self.app.mongo.tambah_komentar(v["id_travel"], v["rating"], v["komentar"])

    def update(self, rid, v):
        self.app.mongo.ubah_komentar(rid, v["id_travel"], v["rating"], v["komentar"])

    def delete(self, rid):
        self.app.mongo.hapus_komentar(rid)


# ===================================================================== aplikasi
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sertifikat & Perjalanan - MySQL + MongoDB")
        self.geometry("1180x720")
        self.minsize(960, 600)
        self.sql = None
        self.mongo = None
        galat = self._connect()

        semua = [OrangEntity(self), TipeEntity(self), LokasiEntity(self), TravelEntity(self),
                 BarangEntity(self), MuatanEntity(self), KomentarEntity(self)]
        # entitas hanya aktif bila semua sumber datanya terhubung
        # (muatan & komentar butuh MySQL dan MongoDB sekaligus, karena merujuk id_travel)
        tersedia = {"sql": self.sql, "mongo": self.mongo}
        self.entities = {e.title: e for e in semua if all(tersedia[b] for b in e.butuh)}
        self.entity = None
        self.vars, self.widgets, self.opsi, self.rev, self.rows = {}, {}, {}, {}, {}

        self._build_ui()
        if self.entities:
            self.select_entity(next(iter(self.entities)))
        if galat:
            self.after(300, lambda: messagebox.showwarning("Koneksi database", "\n\n".join(galat)))
        self.protocol("WM_DELETE_WINDOW", self._close)

    # ------------------------------------------------------------- koneksi
    def _connect(self):
        galat = []
        try:
            self.sql = MySQLDatabase()
        except Exception as e:
            galat.append(f"MySQL gagal terhubung: {e}\nPeriksa server MySQL & MYSQL_USER/MYSQL_PASSWORD.")
        try:
            self.mongo = MongoDatabase()
            if self.sql:
                trip = self.sql.list_travel()
                self.mongo.seed_perjalanan([t["id_travel"] for t in trip],
                                           {t["id_travel"] for t in trip if t["waktu_kedatangan"]})
        except Exception as e:
            galat.append(f"MongoDB gagal terhubung: {e}\nPeriksa server MongoDB (MONGO_URI).")
        self.status_db = ("MySQL: " + ("✔" if self.sql else "✘") + "   MongoDB: " + ("✔" if self.mongo else "✘"))
        return galat

    # ------------------------------------------------------------------ UI
    def _build_ui(self):
        atas = ttk.Frame(self, padding=8)
        atas.pack(fill="x")
        ttk.Label(atas, text="Data:", font=("", 10, "bold")).pack(side="left")
        self.cb_entity = ttk.Combobox(atas, state="readonly", width=36, values=list(self.entities))
        self.cb_entity.pack(side="left", padx=6)
        self.cb_entity.bind("<<ComboboxSelected>>", lambda _e: self.select_entity(self.cb_entity.get()))
        ttk.Label(atas, text=self.status_db).pack(side="right")

        isi = ttk.Frame(self, padding=(8, 0, 8, 8))
        isi.pack(fill="both", expand=True)

        kiri = ttk.LabelFrame(isi, text="Form", padding=8)
        kiri.pack(side="left", fill="y")
        self.form = ttk.Frame(kiri)
        self.form.pack(fill="x")
        tombol = ttk.Frame(kiri)
        tombol.pack(fill="x", pady=(10, 0))
        for i, (teks, cmd) in enumerate([("Tambah", self.tambah), ("Ubah", self.ubah),
                                         ("Hapus", self.hapus), ("Bersihkan", self.bersihkan)]):
            ttk.Button(tombol, text=teks, command=cmd).grid(row=i // 2, column=i % 2, padx=2, pady=2, sticky="ew")
        tombol.columnconfigure((0, 1), weight=1)
        self.extra = ttk.Frame(kiri)   # tombol massal khusus Barang
        self.extra.pack(fill="x", pady=(8, 0))

        kanan = ttk.Frame(isi)
        kanan.pack(side="left", fill="both", expand=True, padx=(8, 0))
        cari = ttk.Frame(kanan)
        cari.pack(fill="x", pady=(0, 6))
        ttk.Label(cari, text="Cari:").pack(side="left")
        self.v_cari = tk.StringVar()
        e = ttk.Entry(cari, textvariable=self.v_cari, width=26)
        e.pack(side="left", padx=4)
        e.bind("<Return>", lambda _e: self.refresh())
        self.lbl_min = ttk.Label(cari, text="")
        self.v_min = tk.StringVar()
        self.ent_min = ttk.Entry(cari, textvariable=self.v_min, width=10)
        self.ent_min.bind("<Return>", lambda _e: self.refresh())
        ttk.Button(cari, text="Cari", command=self.refresh).pack(side="left", padx=2)
        ttk.Button(cari, text="Reset", command=self.reset_cari).pack(side="left")
        self.lbl_jumlah = ttk.Label(cari, text="")
        self.lbl_jumlah.pack(side="right")

        # panel detail gabungan MySQL + MongoDB (hanya tampil untuk Travel Log)
        self.detail_box = ttk.LabelFrame(kanan, text="Detail Perjalanan (gabungan MySQL + MongoDB)", padding=4)
        self.txt_detail = tk.Text(self.detail_box, height=11, wrap="word", state="disabled",
                                  background="#f7f7f7", relief="flat")
        self.txt_detail.pack(fill="x")
        self.tree_frame = ttk.Frame(kanan)
        self.tree_frame.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(self.tree_frame, show="headings", selectmode="browse")
        sb = ttk.Scrollbar(self.tree_frame, orient="vertical", command=self.tree.yview)
        sbx = ttk.Scrollbar(self.tree_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=sb.set, xscrollcommand=sbx.set)
        sbx.pack(side="bottom", fill="x")
        sb.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_pilih)

        self.status = tk.StringVar(value="Siap.")
        ttk.Label(self, textvariable=self.status, relief="sunken", anchor="w", padding=3).pack(fill="x", side="bottom")

    def select_entity(self, judul):
        self.entity = self.entities[judul]
        self.cb_entity.set(judul)
        ent = self.entity
        # form dinamis
        for w in self.form.winfo_children():
            w.destroy()
        self.vars, self.widgets = {}, {}
        for i, f in enumerate(ent.fields):
            ttk.Label(self.form, text=f.label + (" *" if f.required else "")).grid(row=i, column=0, sticky="w", pady=3)
            self.vars[f.key] = tk.StringVar()
            if f.kind == "text":
                w = ttk.Entry(self.form, textvariable=self.vars[f.key], width=30)
            else:
                w = ttk.Combobox(self.form, textvariable=self.vars[f.key], width=28,
                                 state="readonly" if f.kind == "combo" else "normal")
            w.grid(row=i, column=1, padx=(8, 0), pady=3, sticky="ew")
            self.widgets[f.key] = w
        # kolom tabel
        self.tree.configure(columns=[c[0] for c in ent.columns])
        for key, judul_kol, lebar in ent.columns:
            self.tree.heading(key, text=judul_kol)
            self.tree.column(key, width=lebar, anchor="w", stretch=True)
        # filter angka
        if ent.min_label:
            self.lbl_min.configure(text=ent.min_label)
            self.lbl_min.pack(side="left", padx=(8, 2), before=self.lbl_jumlah)
            self.ent_min.pack(side="left", before=self.lbl_jumlah)
        else:
            self.lbl_min.pack_forget()
            self.ent_min.pack_forget()
        # tombol massal Mongo
        for w in self.extra.winfo_children():
            w.destroy()
        if ent.punya_detail:
            self.detail_box.pack(side="bottom", fill="x", pady=(6, 0), before=self.tree_frame)
        else:
            self.detail_box.pack_forget()
        if isinstance(ent, TravelEntity) and self.mongo:
            ttk.Button(self.extra, text="Catat Kedatangan + Komentar",
                       command=self.catat_kedatangan).pack(fill="x", pady=2)
        if isinstance(ent, BarangEntity):
            ttk.Button(self.extra, text="Diskon Kategori (update_many)", command=self.diskon).pack(fill="x", pady=2)
            ttk.Button(self.extra, text="Hapus Stok Habis (delete_many)", command=self.hapus_stok_habis).pack(fill="x", pady=2)
        self.v_cari.set("")
        self.v_min.set("")
        self.refresh()

    # ------------------------------------------------------------- helper form
    def _muat_opsi(self):
        for f in self.entity.fields:
            if f.kind == "text":
                continue
            opsi = f.options(self.entity)
            self.opsi[f.key] = {lbl: val for val, lbl in opsi}
            self.rev[f.key] = {str(val): lbl for val, lbl in opsi}
            self.widgets[f.key]["values"] = [lbl for _, lbl in opsi]

    def _nilai_form(self):
        v = {}
        for f in self.entity.fields:
            t = self.vars[f.key].get().strip()
            if f.kind != "text":
                t = self.opsi[f.key].get(t, t if f.kind == "combo_edit" else "")
            v[f.key] = t
        return v

    def _isi_form(self, row):
        for f in self.entity.fields:
            raw = row.get(f.key)
            raw = "" if raw is None else raw
            if f.kind == "text":
                self.vars[f.key].set(str(raw))
            elif f.kind == "combo":
                self.vars[f.key].set(self.rev[f.key].get(str(raw), ""))
            else:
                self.vars[f.key].set(str(raw))

    def bersihkan(self):
        for f in self.entity.fields:
            d = f.default() if callable(f.default) else f.default
            self.vars[f.key].set(d)
            if f.kind == "combo" and d:
                self.vars[f.key].set(self.rev.get(f.key, {}).get(str(d), d))
        self.tree.selection_remove(self.tree.selection())
        if self.entity.punya_detail:
            self._set_detail("Pilih satu perjalanan pada tabel untuk melihat detailnya.")

    def _set_detail(self, teks):
        self.txt_detail.configure(state="normal")
        self.txt_detail.delete("1.0", "end")
        self.txt_detail.insert("1.0", teks)
        self.txt_detail.configure(state="disabled")

    def reset_cari(self):
        self.v_cari.set("")
        self.v_min.set("")
        self.refresh()

    # ------------------------------------------------------------------ READ
    def refresh(self, pilih=None):
        try:
            minval = None
            if self.entity.min_label and self.v_min.get().strip():
                try:
                    minval = float(self.v_min.get().replace(",", "."))
                except ValueError:
                    raise ValueError(f"Isian '{self.entity.min_label}' harus angka.")
            self._muat_opsi()
            data = self.entity.rows(self.v_cari.get().strip(), minval)
        except Exception as e:
            self._galat(e)
            return
        self.tree.delete(*self.tree.get_children())
        self.rows = {}
        for r in data:
            iid = str(r["_id"])
            self.rows[iid] = r
            self.tree.insert("", "end", iid=iid,
                             values=[("" if r.get(k) is None else r.get(k)) for k, _, _ in self.entity.columns])
        self.lbl_jumlah.configure(text=f"{len(data)} data")
        self.bersihkan()
        if pilih is not None and str(pilih) in self.rows:   # pertahankan pilihan agar detail tetap tampil
            self.tree.selection_set(str(pilih))
            self.tree.see(str(pilih))

    def on_pilih(self, _e=None):
        sel = self.tree.selection()
        if sel:
            row = self.rows[sel[0]]
            self._isi_form(row)
            if self.entity.punya_detail:
                try:
                    self._set_detail(self.entity.detail(row))
                except Exception as e:
                    self._set_detail(f"Gagal memuat detail: {e}")

    # ------------------------------------------------------------ CREATE/UPDATE/DELETE
    def _jalankan(self, fungsi, pesan_ok, pilih=None):
        try:
            fungsi()
        except Exception as e:
            self._galat(e)
            return False
        self.status.set(pesan_ok)
        self.refresh(pilih)
        return True

    def tambah(self):
        try:
            v = self.entity.validate(self._nilai_form())
        except ValueError as e:
            return messagebox.showwarning("Input tidak valid", str(e))
        self._jalankan(lambda: self.entity.create(v), "Data berhasil ditambahkan.")

    def ubah(self):
        sel = self.tree.selection()
        if not sel:
            return messagebox.showinfo("Ubah", "Pilih data pada tabel terlebih dahulu.")
        try:
            v = self.entity.validate(self._nilai_form())
        except ValueError as e:
            return messagebox.showwarning("Input tidak valid", str(e))
        rid = self.rows[sel[0]]["_id"]
        self._jalankan(lambda: self.entity.update(rid, v), "Data berhasil diubah.", pilih=sel[0])

    def hapus(self):
        sel = self.tree.selection()
        if not sel:
            return messagebox.showinfo("Hapus", "Pilih data pada tabel terlebih dahulu.")
        if not messagebox.askyesno("Konfirmasi", "Hapus data terpilih?"):
            return
        rid = self.rows[sel[0]]["_id"]
        self._jalankan(lambda: self.entity.delete(rid), "Data berhasil dihapus.")

    # ------------------------------------- operasi lintas MySQL + MongoDB
    def catat_kedatangan(self):
        sel = self.tree.selection()
        if not sel:
            return messagebox.showinfo("Catat Kedatangan", "Pilih perjalanan pada tabel terlebih dahulu.")
        row = self.rows[sel[0]]
        if row.get("waktu_kedatangan"):
            return messagebox.showinfo("Catat Kedatangan", "Kedatangan perjalanan ini sudah tercatat.")
        teks = simpledialog.askstring("Komentar kedatangan",
                                      f"Komentar pengemudi {row['nama']} untuk perjalanan #{row['_id']}:",
                                      parent=self)
        if teks is None:
            return
        rating = simpledialog.askinteger("Rating", "Rating perjalanan (1-5):", initialvalue=5,
                                         minvalue=1, maxvalue=5, parent=self)
        if rating is None:
            return
        try:
            teks = wajib(teks, "Komentar", 500)
        except ValueError as e:
            return messagebox.showwarning("Input tidak valid", str(e))

        id_travel, id_komentar = row["_id"], None
        try:
            id_komentar = self.mongo.tambah_komentar(id_travel, rating, teks)   # 1) MongoDB
            self.sql.catat_kedatangan(id_travel)                                # 2) MySQL (transaksi)
        except Exception as e:
            if id_komentar is not None:      # MySQL gagal -> batalkan dokumen Mongo (kompensasi)
                try:
                    self.mongo.hapus_komentar(id_komentar)
                except Exception:
                    pass
            return self._galat(e)
        self.status.set(f"Kedatangan perjalanan #{id_travel} dicatat dan komentar disimpan.")
        self.refresh(pilih=id_travel)

    # --------------------------------------------------- operasi massal MongoDB
    def diskon(self):
        kat = self.vars["kategori"].get().strip()
        if not kat:
            return messagebox.showinfo("Diskon", "Isi/pilih Kategori pada form terlebih dahulu.")
        persen = simpledialog.askfloat("Diskon Kategori", f"Diskon (%) untuk kategori '{kat}':",
                                       minvalue=0.1, maxvalue=90, parent=self)
        if persen is None:
            return

        def aksi():
            hasil = self.mongo.diskon_kategori(kat, persen)
            self.status.set(f"{hasil.modified_count} barang kategori '{kat}' didiskon {persen:g}%.")
        try:
            aksi()
        except Exception as e:
            return self._galat(e)
        self.refresh()

    def hapus_stok_habis(self):
        if not messagebox.askyesno("Konfirmasi", "Hapus SEMUA barang dengan stok 0?"):
            return
        try:
            hasil = self.mongo.hapus_stok_habis()
            self.status.set(f"{hasil.deleted_count} barang stok habis dihapus.")
        except Exception as e:
            return self._galat(e)
        self.refresh()

    # ----------------------------------------------------------------- galat
    def _galat(self, e):
        if isinstance(e, MySQLError):
            pesan = pesan_mysql(e)
        elif isinstance(e, PyMongoError):
            pesan = f"Kesalahan MongoDB: {e}"
        else:
            pesan = str(e)
        self.status.set("Gagal: " + pesan.splitlines()[0])
        messagebox.showerror("Terjadi kesalahan", pesan)

    def _close(self):
        for db in (self.sql, self.mongo):
            if db:
                db.close()
        self.destroy()


if __name__ == "__main__":
    App().mainloop()
