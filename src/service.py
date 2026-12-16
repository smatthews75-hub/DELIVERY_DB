from mongo_connector import MongoConnector, CRUD_mongo
from mysql_connector import Connector, CRUD_MySQL

import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector


def read_number(
        entry,
        label,
        converter=int
        ):
    try:
        return converter(entry.get().strip())
    except ValueError:
        raise ValueError(f"{label} harus berupa angka yang valid.") from None


def read_id(
        entry,
        label
        ):
    value = read_number(entry,
                        label)
    if not 1 <= value <= 4294967295:
        raise ValueError(f"{label} harus berupa bilangan bulat positif yang valid.")
    return value


def read_date(
        entry
        ):
    try:
        return datetime.strptime(entry.get().strip(),
                                 "%Y-%m-%d").date()
    except ValueError:
        raise ValueError("Tanggal terbit harus berformat YYYY-MM-DD dan valid.") from None


def read_datetime(
        entry,
        optional=False
        ):
    value = entry.get().strip()
    if optional and not value:
        return None
    try:
        return datetime.strptime(value,
                                 "%Y-%m-%d %H:%M:%S")
    except ValueError:
        raise ValueError("Tanggal dan waktu harus berformat YYYY-MM-DD HH:MM:SS dan valid.") from None


def read_object_id(
        entry,
        label
        ):
    value = entry.get().strip()
    if not ObjectId.is_valid(value):
        raise ValueError(f"{label} harus berupa ObjectId (24 karakter heksadesimal).")
    return ObjectId(value)


def error_message(
        error
        ):
    if isinstance(error,
                  mysql.connector.Error):
        code = error.errno
        detail = str(error).lower()
        if code == 1045:
            return "Password yang dimasukkan salah atau akun belum tersedia."
        if code in (1142, 1143, 1227):
            return "Akses ditolak. User hanya boleh melihat data (SELECT)."
        if code in (1142, 1143, 1227):
            return "Akses ditolak. User hanya boleh melihat data (SELECT)."
        if code == 1452:
            for constraint, label in {
                "fk_sertifikat_orang": "ID Orang",
                "fk_sertifikat_tipe": "ID Tipe",
                "fk_travel_orang": "ID Orang",
                "fk_travel_lokasi": "ID Lokasi",
            }.items():
                if constraint in detail:
                    return f"{label} yang dimasukkan belum tersedia di tabel referensi."
            return "Foreign key tidak ditemukan. Periksa ID pada tabel referensi."
        if code == 1451:
            for constraint, message in {
                "fk_sertifikat_orang": "Orang masih memiliki sertifikat.",
                "fk_sertifikat_tipe": "Tipe masih digunakan oleh sertifikat.",
                "fk_travel_orang": "Orang masih memiliki riwayat perjalanan.",
                "fk_travel_lokasi": "Lokasi masih digunakan oleh Travel Log.",
            }.items():
                if constraint in detail:
                    return "Data tidak dapat dihapus. " + message
            return "Data tidak dapat dihapus karena masih direferensikan oleh tabel lain."
        if code == 1062:
            if "id_orang" in detail:
                return "Orang sudah memiliki sertifikat. Satu orang hanya boleh memiliki satu sertifikat."
            if "nama_tipe" in detail:
                return "Nama tipe sudah terdaftar. Gunakan nama yang berbeda."
            return "Data duplikat. Nilai yang harus unik sudah digunakan."
        if code in (3819, 4025):
            if "chk_waktu_perjalanan" in detail:
                return "Waktu kedatangan harus lebih besar dari waktu keberangkatan, atau dikosongkan."
            for field, label in (("nomor_telepon", "Nomor telepon"), ("nama_lokasi", "Nama lokasi"),
                                 ("nama_tipe", "Nama tipe"), ("alamat", "Alamat"), ("kota", "Kota"), ("nama", "Nama")):
                if f"_{field}_not_empty" in detail:
                    return f"{label} wajib diisi dan tidak boleh hanya spasi."
            return "Input melanggar CHECK constraint. " + str(error)
        if code == 1406:
            return "Input terlalu panjang untuk kolom database. " + str(error)
        if code in (1048, 1364):
            return "Kolom wajib belum diisi. " + str(error)
        if code in (1292, 1366, 1264):
            return "Format atau rentang nilai tidak valid. " + str(error)
    return str(error)


def form_entry(
        parent,
        label
        ):
    row = tk.Frame(parent)
    row.pack(fill="x",
             padx=10,
             pady=2)
    tk.Label(row,
             text=label,
             width=20,
             anchor="w").pack(side="left")
    entry = tk.Entry(row)
    entry.pack(side="left",
               fill="x",
               expand=True)
    return entry


class Travel_log_komentar_pengemudi(tk.Frame):
    def __init__(
            self,
            parent,
            db_mongo,
            db_MySQL
    ):
        super().__init__(parent)

        self.db_mongo = db_mongo
        self.db_MySQL = db_MySQL

        tk.Label(
            self,
            text="Travel Log - Komentar Pengemudi",
            font=("Arial", 20)
        ).pack(pady=20)

        tk.Label(
            self,
            text="Id_travel:"
        ).pack()

        self.Id_travel = tk.Entry(self)
        self.Id_travel.pack()

        tk.Button(
            self,
            text="Search",
            command=self.search_data
        ).pack(pady=10)

        table_frame = tk.Frame(self)
        self.table = ttk.Treeview(
            table_frame,
            columns=(
                "Nama",
                "Kota",
                "nama_lokasi",
                "rating",
                "komentar",
                "tanggal"
            ),
            show="headings",
            height=7
        )

        self.table.heading("Nama",
                           text="Nama")
        self.table.heading("Kota",
                           text="Kota")
        self.table.heading("nama_lokasi",
                           text="Nama Lokasi")
        self.table.heading("rating",
                           text="Rating")
        self.table.heading("komentar",
                           text="Komentar")
        self.table.heading("tanggal",
                           text="Tanggal")

        table_frame.pack(fill="both",
                         expand=True,
                         padx=10,
                         pady=10)
        scrollbar = ttk.Scrollbar(table_frame,
                                  orient="vertical",
                                  command=self.table.yview)
        scrollbar.pack(side="right",
                       fill="y")
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.pack(side="left",
                        fill="both",
                        expand=True)

    def search_data(
            self
    ):
        id_travel = read_id(self.Id_travel,
                            "ID Travel")

        for item in self.table.get_children():
            self.table.delete(item)

        travel_rows = self.db_MySQL.query_using_id_travel_from_MySQL(
            id_travel
        )

        if not travel_rows:
            raise ValueError("ID Travel tidak ditemukan di MySQL.")
        komentar_rows = list(self.db_mongo.find_komentar_by_travel(id_travel))
        if not komentar_rows:
            messagebox.showinfo("Pencarian",
                                "Perjalanan ini belum memiliki komentar.",
                                parent=self)

        for travel in travel_rows:
            nama = travel[0]
            kota = travel[1]
            nama_lokasi = travel[2]

            for komentar in komentar_rows:
                self.table.insert(
                    "",
                    tk.END,
                    values=(
                        nama,
                        kota,
                        nama_lokasi,
                        komentar["rating"],
                        komentar["komentar"],
                        komentar["tanggal"]
                    )
                )

        self.Id_travel.delete(0,
                              tk.END)


class Tipe(tk.Frame):
    def __init__(
            self,
            parent,
            db
    ):
        super().__init__(parent)
        self.db = db
        tk.Label(
            self,
            text="Tipe",
            font=("Arial", 20)
        ).pack(pady=20)

        tk.Label(self,
                 text="Nama Tipe").pack()
        self.Tipe = tk.Entry(self)
        self.Tipe.pack()

        tk.Label(self,
                 text="ID Tipe:").pack()
        self.id_tipe = tk.Entry(self)
        self.id_tipe.pack()

        tk.Button(
            self,
            text="Hapus Tipe",
            command=lambda: self.winfo_toplevel().write_action(self.delete_data)
        ).pack(pady=10)

        tk.Button(
            self,
            text="Tambah Tipe",
            command=lambda: self.winfo_toplevel().write_action(self.insert_data)
        ).pack(pady=10)
        tk.Button(
            self,
            text="Update Tipe",
            command=lambda: self.winfo_toplevel().write_action(self.update_data)
        ).pack(pady=5)
        table_frame = tk.Frame(self)
        self.table = ttk.Treeview(
            table_frame,
            columns=("id_tipe", "nama_tipe"),
            show="headings",
            height=7
        )

        self.table.heading("id_tipe",
                           text="id_tipe")
        self.table.heading("nama_tipe",
                           text="nama_tipe")

        self.table.column("id_tipe",
                          width=150)
        self.table.column("nama_tipe",
                          width=200)

        table_frame.pack(fill="both",
                         expand=True,
                         padx=10,
                         pady=10)
        scrollbar = ttk.Scrollbar(table_frame,
                                  orient="vertical",
                                  command=self.table.yview)
        scrollbar.pack(side="right",
                       fill="y")
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.pack(side="left",
                        fill="both",
                        expand=True)

        # Load data

        self.load_data()

    def update_data(
            self
            ):
        id_tipe = read_id(self.id_tipe,
                          "ID Tipe")
        self.db.update_tipe((self.Tipe.get(), id_tipe))
        self.Tipe.delete(0,
                             tk.END)
        self.id_tipe.delete(0,
                            tk.END)
        self.load_data()

    def delete_data(
            self
    ):
        id_tipe = read_id(self.id_tipe,
                          "ID Tipe")

        self.db.delete_tipe(id_tipe)
        self.Tipe.delete(0,
                             tk.END)

        self.id_tipe.delete(0,
                            tk.END)

        self.load_data()

    def load_data(
            self
    ):
        for item in self.table.get_children():
            self.table.delete(item)

        rows = self.db.query_tipe()

        for row in rows:
            self.table.insert(
                "",
                tk.END,
                values=row
            )

    def insert_data(
            self
    ):
        nama_tipe = self.Tipe.get()

        self.db.insert_tipe(nama_tipe)
        self.id_tipe.delete(0,
                            tk.END)

        self.Tipe.delete(0,
                             tk.END)

        self.load_data()


class Sertifikat(tk.Frame):
    def __init__(
            self,
            parent,
            db
    ):
        super().__init__(parent)
        self.db = db
        tk.Label(
            self,
            text="Sertifikat",
            font=("Arial", 20)
        ).pack(pady=20)

        tk.Label(self,
                 text="Id Orang:").pack()
        self.Orang = tk.Entry(self)
        self.Orang.pack()

        tk.Label(self,
                 text="Id Tipe:").pack()
        self.Tipe = tk.Entry(self)
        self.Tipe.pack()

        tk.Label(self,
                 text="Tanggal terbit").pack()
        self.terbit = tk.Entry(self)
        self.terbit.pack()

        tk.Label(self,
                 text="ID Sertifikat (Update/Hapus):").pack()
        self.id_sertifikat = tk.Entry(self)
        self.id_sertifikat.pack()

        actions = tk.Frame(self)
        actions.pack(pady=10)
        tk.Button(actions,
                  text="Tambah Sertifikat",
                  command=lambda: self.winfo_toplevel().write_action(self.insert_data)).pack(side="left",
                                                 padx=5)
        tk.Button(actions,
                  text="Update Sertifikat",
                  command=lambda: self.winfo_toplevel().write_action(self.update_data)).pack(side="left",
                                                 padx=5)
        tk.Button(actions,
                  text="Hapus Sertifikat",
                  command=lambda: self.winfo_toplevel().write_action(self.delete_data)).pack(side="left",
                                                 padx=5)

        table_frame = tk.Frame(self)
        self.table = ttk.Treeview(
            table_frame,
            columns=("id_sertifikat", "id_orang", "id_tipe", "tanggal_terbit"),
            show="headings",
            height=7
        )

        self.table.heading("id_sertifikat",
                           text="id_sertifikat")
        self.table.heading("id_orang",
                           text="id_orang")
        self.table.heading("id_tipe",
                           text="id_tipe")
        self.table.heading("tanggal_terbit",
                           text="tanggal_terbit")

        self.table.column("id_sertifikat",
                          width=20)
        self.table.column("id_orang",
                          width=20)
        self.table.column("id_tipe",
                          width=20)
        self.table.column("tanggal_terbit",
                          width=150)

        table_frame.pack(fill="both",
                         expand=True,
                         padx=10,
                         pady=10)
        scrollbar = ttk.Scrollbar(table_frame,
                                  orient="vertical",
                                  command=self.table.yview)
        scrollbar.pack(side="right",
                       fill="y")
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.pack(side="left",
                        fill="both",
                        expand=True)

        # Load data
        self.load_data()

    def insert_data(
            self
            ):
        data = (read_id(self.Orang,
                        "ID Orang"), read_id(self.Tipe,
                                             "ID Tipe"), read_date(self.terbit))
        self.db.insert_sertifikat(data)
        self.Orang.delete(0,
                          tk.END)
        self.Tipe.delete(0,
                         tk.END)
        self.terbit.delete(0,
                           tk.END)
        self.id_sertifikat.delete(0,
                                  tk.END)
        self.load_data()

    def update_data(
            self
            ):
        row_id = read_id(self.id_sertifikat,
                         "ID Sertifikat")
        data = (read_id(self.Orang,
                        "ID Orang"), read_id(self.Tipe,
                                             "ID Tipe"), read_date(self.terbit))
        self.db.update_sertifikat(data + (row_id,))
        self.Orang.delete(0,
                          tk.END)
        self.Tipe.delete(0,
                         tk.END)
        self.terbit.delete(0,
                           tk.END)
        self.id_sertifikat.delete(0,
                                  tk.END)
        self.load_data()

    def delete_data(
            self
            ):
        row_id = read_id(self.id_sertifikat,
                         "ID Sertifikat")
        self.db.delete_sertifikat(row_id)
        self.Orang.delete(0,
                          tk.END)
        self.Tipe.delete(0,
                         tk.END)
        self.terbit.delete(0,
                           tk.END)
        self.id_sertifikat.delete(0,
                                  tk.END)
        self.load_data()

    def load_data(
            self
    ):
        for item in self.table.get_children():
            self.table.delete(item)

        rows = self.db.query_sertifikat()

        for row in rows:
            self.table.insert(
                "",
                tk.END,
                values=row
            )


class Lokasi(tk.Frame):
    def __init__(
            self,
            parent,
            db
    ):
        super().__init__(parent)
        self.db = db
        tk.Label(
            self,
            text="Lokasi",
            font=("Arial", 20)
        ).pack(pady=20)

        tk.Label(self,
                 text="Alamat:").pack()
        self.Alamat = tk.Entry(self)
        self.Alamat.pack()

        tk.Label(self,
                 text="Kota:").pack()
        self.Kota = tk.Entry(self)
        self.Kota.pack()

        tk.Label(self,
                 text="Nama Lokasi").pack()
        self.Lokasi = tk.Entry(self)
        self.Lokasi.pack()

        tk.Label(self,
                 text="ID Lokasi (Update/Hapus):").pack()
        self.id_lokasi = tk.Entry(self)
        self.id_lokasi.pack()

        actions = tk.Frame(self)
        actions.pack(pady=10)
        tk.Button(actions,
                  text="Tambah Lokasi",
                  command=lambda: self.winfo_toplevel().write_action(self.insert_data)).pack(side="left",
                                                 padx=5)
        tk.Button(actions,
                  text="Update Lokasi",
                  command=lambda: self.winfo_toplevel().write_action(self.update_data)).pack(side="left",
                                                 padx=5)
        tk.Button(actions,
                  text="Hapus Lokasi",
                  command=lambda: self.winfo_toplevel().write_action(self.delete_data)).pack(side="left",
                                                 padx=5)

        table_frame = tk.Frame(self)
        self.table = ttk.Treeview(
            table_frame,
            columns=("id_lokasi", "alamat", "kota", "nama_lokasi"),
            show="headings",
            height=7
        )

        self.table.heading("id_lokasi",
                           text="id_lokasi")

        self.table.heading("alamat",
                           text="alamat")
        self.table.heading("kota",
                           text="kota")
        self.table.heading("nama_lokasi",
                           text="nama_lokasi")
        self.table.heading("id_lokasi",
                           text="id_lokasi")

        self.table.column("id_lokasi",
                          width=10)
        self.table.column("alamat",
                          width=50)
        self.table.column("kota",
                          width=150)
        self.table.column("nama_lokasi",
                          width=200)

        table_frame.pack(fill="both",
                         expand=True,
                         padx=10,
                         pady=10)
        scrollbar = ttk.Scrollbar(table_frame,
                                  orient="vertical",
                                  command=self.table.yview)
        scrollbar.pack(side="right",
                       fill="y")
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.pack(side="left",
                        fill="both",
                        expand=True)

        # Load data
        self.load_data()

    def insert_data(
            self
            ):
        data = (self.Alamat.get(), self.Kota.get(), self.Lokasi.get())
        self.db.insert_lokasi(data)
        self.Alamat.delete(0,
                           tk.END)
        self.Kota.delete(0,
                         tk.END)
        self.Lokasi.delete(0,
                           tk.END)
        self.id_lokasi.delete(0,
                              tk.END)
        self.load_data()

    def update_data(
            self
            ):
        row_id = read_id(self.id_lokasi,
                         "ID Lokasi")
        data = (self.Alamat.get(), self.Kota.get(), self.Lokasi.get())
        self.db.update_lokasi(data + (row_id,))
        self.Alamat.delete(0,
                           tk.END)
        self.Kota.delete(0,
                         tk.END)
        self.Lokasi.delete(0,
                           tk.END)
        self.id_lokasi.delete(0,
                              tk.END)
        self.load_data()

    def delete_data(
            self
            ):
        row_id = read_id(self.id_lokasi,
                         "ID Lokasi")
        self.db.delete_lokasi(row_id)
        self.Alamat.delete(0,
                           tk.END)
        self.Kota.delete(0,
                         tk.END)
        self.Lokasi.delete(0,
                           tk.END)
        self.id_lokasi.delete(0,
                              tk.END)
        self.load_data()

    def load_data(
            self
    ):
        for item in self.table.get_children():
            self.table.delete(item)

        rows = self.db.query_lokasi()

        for row in rows:
            self.table.insert(
                "",
                tk.END,
                values=row
            )


class Orang(tk.Frame):
    def __init__(
            self,
            parent,
            db
    ):
        super().__init__(parent)
        self.db = db

        tk.Label(
            self,
            text="Orang",
            font=("Arial", 20)
        ).pack(pady=20)

        tk.Label(self,
                 text="ID Orang:").pack()
        self.Id_orang = tk.Entry(self)
        self.Id_orang.pack()

        tk.Label(self,
                 text="Nama:").pack()
        self.Nama = tk.Entry(self)
        self.Nama.pack()

        tk.Label(self,
                 text="Nomor Telepon").pack()
        self.Telepon = tk.Entry(self)
        self.Telepon.pack()

        # Button untuk insert data
        tk.Button(
            self,
            text="Tambah Orang",
            command=lambda: self.winfo_toplevel().write_action(self.insert_data)
        ).pack(pady=10)

        tk.Button(
            self,
            text="Update Orang",
            command=lambda: self.winfo_toplevel().write_action(self.update_data)
        ).pack(pady=5)

        tk.Button(
            self,
            text="Hapus Orang",
            command=lambda: self.winfo_toplevel().write_action(self.delete_data)
        ).pack(pady=5)

        # Table
        table_frame = tk.Frame(self)
        self.table = ttk.Treeview(
            table_frame,
            columns=("id_orang", "nama", "nomor_telepon"),
            show="headings",
            height=7
        )

        self.table.heading("id_orang",
                           text="ID")
        self.table.heading("nama",
                           text="Nama")
        self.table.heading("nomor_telepon",
                           text="Nomor Telepon")

        self.table.column("id_orang",
                          width=50)
        self.table.column("nama",
                          width=150)
        self.table.column("nomor_telepon",
                          width=200)

        table_frame.pack(fill="both",
                         expand=True,
                         padx=10,
                         pady=10)
        scrollbar = ttk.Scrollbar(table_frame,
                                  orient="vertical",
                                  command=self.table.yview)
        scrollbar.pack(side="right",
                       fill="y")
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.pack(side="left",
                        fill="both",
                        expand=True)

        self.load_data()

    def insert_data(
            self
    ):
        nama = self.Nama.get()
        nomor_telepon = self.Telepon.get().strip()

        data = (nama, nomor_telepon)

        self.db.insert_orang(data)
        self.Id_orang.delete(0,
                             tk.END)

        # Clear Entry
        self.Nama.delete(0,
                         tk.END)
        self.Telepon.delete(0,
                            tk.END)

        # Refresh table
        self.load_data()

    def load_data(
            self
    ):
        for item in self.table.get_children():
            self.table.delete(item)

        rows = self.db.query_orang()

        for row in rows:
            self.table.insert(
                "",
                tk.END,
                values=row
            )

    def update_data(
            self
            ):
        id_orang = read_id(self.Id_orang,
                           "ID Orang")
        nama = self.Nama.get()
        nomor_telepon = self.Telepon.get().strip()
        self.db.update_orang((nama, nomor_telepon, id_orang))
        self.Id_orang.delete(0,
                             tk.END)
        self.Nama.delete(0,
                         tk.END)
        self.Telepon.delete(0,
                            tk.END)
        self.load_data()

    def delete_data(
            self
    ):
        id_orang = read_id(self.Id_orang,
                           "ID Orang")

        self.db.delete_orang(id_orang)
        self.Nama.delete(0,
                         tk.END)
        self.Telepon.delete(0,
                            tk.END)

        self.Id_orang.delete(0,
                             tk.END)

        self.load_data()


from datetime import datetime


class Komentar(tk.Frame):
    def __init__(
            self,
            parent,
            db,
            db_MySQL
    ):
        super().__init__(parent)
        self.db = db
        self.db_MySQL = db_MySQL

        tk.Label(
            self,
            text="Komentar Pengemudi",
            font=("Arial", 20)
        ).pack(pady=20)

        self.id_travel = form_entry(self,
                                    "ID_travel")

        self.rating = form_entry(self,
                                 "Rating")

        self.komentar = form_entry(self,
                                   "Komentar")

        self.tanggal = form_entry(self,
                                  "Tanggal")

        self.id_komentar = form_entry(self,
                                      "ID Komentar (_id):")

        self.rating_cari = form_entry(self,
                                      "Minimum Rating:")

        tk.Button(
            self,
            text="Tambah Komentar",
            command=lambda: self.winfo_toplevel().write_action(self.insert_data)
        ).pack(pady=10)

        tk.Button(
            self,
            text="Update Komentar",
            command=lambda: self.winfo_toplevel().write_action(self.update_data)
        ).pack(pady=5)

        tk.Button(
            self,
            text="Hapus Komentar",
            command=lambda: self.winfo_toplevel().write_action(self.delete_data)
        ).pack(pady=5)

        tk.Button(
            self,
            text="Cari Rating",
            command=self.find_rating
        ).pack(pady=5)

        table_frame = tk.Frame(self)
        self.table = ttk.Treeview(
            table_frame,
            columns=("_id", "id_travel", "rating", "komentar", "tanggal"),
            show="headings",
            height=7
        )

        self.table.bind(
            "<Motion>",
            self.copy_id_on_hover
        )

        self.table.heading("_id",
                           text="_id")
        self.table.heading("id_travel",
                           text="ID Travel")
        self.table.heading("rating",
                           text="Rating")
        self.table.heading("komentar",
                           text="Komentar")
        self.table.heading("tanggal",
                           text="Tanggal")

        table_frame.pack(fill="both",
                         expand=True,
                         padx=10,
                         pady=10)
        scrollbar = ttk.Scrollbar(table_frame,
                                  orient="vertical",
                                  command=self.table.yview)
        scrollbar.pack(side="right",
                       fill="y")
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.pack(side="left",
                        fill="both",
                        expand=True)

        self.load_data()

    def find_rating(
            self
    ):
        rating = read_number(self.rating_cari,
                             "Minimum rating")

        rows = self.db.find_rating_pengemudi(rating)

        for item in self.table.get_children():
            self.table.delete(item)

        for row in rows:
            self.table.insert(
                "",
                tk.END,
                values=(
                    row["_id"],
                    row["id_travel"],
                    row["rating"],
                    row["komentar"],
                    row["tanggal"]
                )
            )

        self.rating_cari.delete(0,
                                tk.END)
        if not self.table.get_children():
            messagebox.showinfo("Pencarian",
                                "Tidak ada komentar dengan rating tersebut.",
                                parent=self)

    def update_data(
            self
    ):
        _id = read_object_id(self.id_komentar,
                             "ID Komentar")
        komentar = self.komentar.get()

        self.db.update_komentar_pengemudi(_id,
                                          komentar)

        self.id_komentar.delete(0,
                                tk.END)
        self.komentar.delete(0,
                             tk.END)

        self.load_data()

    def delete_data(
            self
    ):
        _id = read_object_id(self.id_komentar,
                             "ID Komentar")

        self.db.delete_komentar_pengemudi(_id)

        self.id_komentar.delete(0,
                                tk.END)

        self.load_data()

    def insert_data(
            self
    ):
        data = {
            "id_travel": read_id(self.id_travel,
                                 "ID Travel"),
            "rating": read_number(self.rating,
                                  "Rating"),
            "komentar": self.komentar.get(),
            "tanggal": read_datetime(self.tanggal)
        }

        self.db.insert_komentar_pengemudi(data)

        self.id_travel.delete(0,
                              tk.END)
        self.rating.delete(0,
                           tk.END)
        self.komentar.delete(0,
                             tk.END)
        self.tanggal.delete(0,
                            tk.END)

        self.load_data()

    def load_data(
            self
    ):
        for item in self.table.get_children():
            self.table.delete(item)

        rows = self.db.get_komentar_pengemudi()

        for row in rows:
            self.table.insert(
                "",
                tk.END,
                values=(
                    row["_id"],
                    row["id_travel"],
                    row["rating"],
                    row["komentar"],
                    row["tanggal"]
                )
            )

    def copy_id_on_hover(
            self,
            event
            ):
        item = self.table.identify_row(event.y)

        if not item or item == getattr(self,
                                       "_hovered_item",
                                       None):
            return

        self._hovered_item = item

        mongo_id = str(
            self.table.item(item,
                            "values")[0]
        )

        self.clipboard_clear()
        self.clipboard_append(mongo_id)
        self.update()


from bson import ObjectId


class Barang(tk.Frame):
    def __init__(
            self,
            parent,
            db
    ):
        super().__init__(parent)
        self.db = db

        tk.Label(
            self,
            text="Barang",
            font=("Arial", 20)
        ).pack(pady=20)

        self.Nama = form_entry(self,
                               "Nama:")

        self.harga = form_entry(self,
                                "harga")

        self.stok = form_entry(self,
                               "stok:")

        self.Kategori = form_entry(self,
                                   "Kategori")

        self.id_barang = form_entry(self,
                                    "ID Barang (_id):")

        self.jumlah = form_entry(self,
                                 "Jumlah:")

        tk.Button(
            self,
            text="Tambah Barang",
            command=lambda: self.winfo_toplevel().write_action(self.insert_data)
        ).pack(pady=10)

        tk.Button(
            self,
            text="Kurangi Stok",
            command=lambda: self.winfo_toplevel().write_action(self.kurangi_stok)
        ).pack(pady=5)

        tk.Button(
            self,
            text="Tambahkan Stok",
            command=lambda: self.winfo_toplevel().write_action(self.tambahkan_stok)
        ).pack(pady=5)

        table_frame = tk.Frame(self)
        self.table = ttk.Treeview(
            table_frame,
            columns=("_id", "nama", "harga", "stok", "kategori"),
            show="headings",
            height=7
        )

        self.table.bind(
            "<Motion>",
            self.copy_id_on_hover
        )

        self.table.heading("_id",
                           text="ID Barang")
        self.table.heading("nama",
                           text="nama")
        self.table.heading("harga",
                           text="harga Barang")
        self.table.heading("stok",
                           text="stok")
        self.table.heading("kategori",
                           text="kategori")

        table_frame.pack(fill="both",
                         expand=True,
                         padx=10,
                         pady=10)
        scrollbar = ttk.Scrollbar(table_frame,
                                  orient="vertical",
                                  command=self.table.yview)
        scrollbar.pack(side="right",
                       fill="y")
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.pack(side="left",
                        fill="both",
                        expand=True)

        self.load_data()

    def copy_id_on_hover(
            self,
            event
            ):
        item = self.table.identify_row(event.y)

        if not item or item == getattr(self,
                                       "_hovered_item",
                                       None):
            return

        self._hovered_item = item

        mongo_id = str(
            self.table.item(item,
                            "values")[0]
        )

        self.clipboard_clear()
        self.clipboard_append(mongo_id)
        self.update()

    def kurangi_stok(
            self
    ):
        data = {
            "_id": read_object_id(self.id_barang,
                                  "ID Barang"),
            "stock": read_number(self.jumlah,
                                 "Jumlah")
        }

        self.db.kurangi_stok("barang",
                             data)

        self.id_barang.delete(0,
                              tk.END)
        self.jumlah.delete(0,
                           tk.END)

        self.load_data()

    def tambahkan_stok(
            self
    ):
        data = {
            "_id": read_object_id(self.id_barang,
                                  "ID Barang"),
            "stock": read_number(self.jumlah,
                                 "Jumlah")
        }

        self.db.tambahkan_stok("barang",
                               data)

        self.id_barang.delete(0,
                              tk.END)
        self.jumlah.delete(0,
                           tk.END)

        self.load_data()

    def insert_data(
            self
    ):
        data = {
            "nama": self.Nama.get(),
            "harga": read_number(self.harga,
                                 "Harga",
                                 float),
            "stok": read_number(self.stok,
                                "Stok"),
            "kategori": self.Kategori.get()
        }

        self.db.insert_barang(data)

        self.Nama.delete(0,
                         tk.END)
        self.harga.delete(0,
                          tk.END)
        self.stok.delete(0,
                         tk.END)
        self.Kategori.delete(0,
                             tk.END)

        self.load_data()

    def load_data(
            self
    ):
        for item in self.table.get_children():
            self.table.delete(item)

        rows = self.db.get_barang()

        for row in rows:
            self.table.insert(
                "",
                tk.END,
                values=(
                    row["_id"],
                    row["nama"],
                    row["harga"],
                    row["stok"],
                    row["kategori"]
                )
            )


class Travel_log(tk.Frame):
    def __init__(
            self,
            parent,
            db,
            db_mongo
    ):
        super().__init__(parent)
        self.db = db
        self.db_mongo = db_mongo

        tk.Label(
            self,
            text="Travel Log",
            font=("Arial", 20)
        ).pack(pady=20)

        tk.Label(self,
                 text="Id_lokasi:").pack()
        self.Id_lokasi = tk.Entry(self)
        self.Id_lokasi.pack()

        tk.Label(self,
                 text="Id_orang").pack()
        self.Id_orang = tk.Entry(self)
        self.Id_orang.pack()

        tk.Label(self,
                 text="waktu_keberangkatan:").pack()
        self.waktu_keberangkatan = tk.Entry(self)
        self.waktu_keberangkatan.pack()

        tk.Label(self,
                 text="waktu_kedatangan").pack()
        self.waktu_kedatangan = tk.Entry(self)
        self.waktu_kedatangan.pack()

        tk.Label(self,
                 text="ID Travel (Update/Hapus):").pack()
        self.id_travel = tk.Entry(self)
        self.id_travel.pack()

        actions = tk.Frame(self)
        actions.pack(pady=10)
        tk.Button(actions,
                  text="Tambah Travel Log",
                  command=lambda: self.winfo_toplevel().write_action(self.insert_data)).pack(side="left",
                                                 padx=5)
        tk.Button(actions,
                  text="Update Travel Log",
                  command=lambda: self.winfo_toplevel().write_action(self.update_data)).pack(side="left",
                                                 padx=5)
        tk.Button(actions,
                  text="Hapus Travel Log",
                  command=lambda: self.winfo_toplevel().write_action(self.delete_data)).pack(side="left",
                                                 padx=5)

        table_frame = tk.Frame(self)
        self.table = ttk.Treeview(
            table_frame,
            columns=("ID_travel", "Id_lokasi", "Id_orang", "waktu_keberangkatan", "waktu_kedatangan"),
            show="headings",
            height=7
        )
        self.table.heading("ID_travel",
                           text="ID_travel")
        self.table.heading("Id_lokasi",
                           text="Id_lokasi")
        self.table.heading("Id_orang",
                           text="Id_orang")
        self.table.heading("waktu_keberangkatan",
                           text="waktu_keberangkatan")
        self.table.heading("waktu_kedatangan",
                           text="waktu_kedatangan")

        table_frame.pack(fill="both",
                         expand=True,
                         padx=10,
                         pady=10)
        scrollbar = ttk.Scrollbar(table_frame,
                                  orient="vertical",
                                  command=self.table.yview)
        scrollbar.pack(side="right",
                       fill="y")
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.pack(side="left",
                        fill="both",
                        expand=True)

        self.load_data()

    def insert_data(
            self
            ):
        data = (read_id(self.Id_lokasi,
                        "ID Lokasi"), read_id(self.Id_orang,
                                              "ID Orang"), read_datetime(self.waktu_keberangkatan),
                read_datetime(self.waktu_kedatangan,
                              optional=True))
        self.db.insert_travel_log(data)
        self.Id_lokasi.delete(0,
                              tk.END)
        self.Id_orang.delete(0,
                             tk.END)
        self.waktu_keberangkatan.delete(0,
                                        tk.END)
        self.waktu_kedatangan.delete(0,
                                     tk.END)
        self.id_travel.delete(0,
                              tk.END)
        self.load_data()

    def update_data(
            self
            ):
        row_id = read_id(self.id_travel,
                         "ID Travel")
        data = (read_id(self.Id_lokasi,
                        "ID Lokasi"), read_id(self.Id_orang,
                                              "ID Orang"), read_datetime(self.waktu_keberangkatan),
                read_datetime(self.waktu_kedatangan,
                              optional=True))
        self.db.update_travel_log(data + (row_id,))
        self.Id_lokasi.delete(0,
                              tk.END)
        self.Id_orang.delete(0,
                             tk.END)
        self.waktu_keberangkatan.delete(0,
                                        tk.END)
        self.waktu_kedatangan.delete(0,
                                     tk.END)
        self.id_travel.delete(0,
                              tk.END)
        self.load_data()

    def delete_data(
            self
            ):
        row_id = read_id(self.id_travel,
                         "ID Travel")
        if self.db_mongo.has_travel_reference(row_id):
            raise ValueError("Travel Log masih digunakan oleh komentar atau muatan di MongoDB. Hapus referensinya terlebih dahulu.")
        self.db.delete_travel_log(row_id)
        self.Id_lokasi.delete(0,
                              tk.END)
        self.Id_orang.delete(0,
                             tk.END)
        self.waktu_keberangkatan.delete(0,
                                        tk.END)
        self.waktu_kedatangan.delete(0,
                                     tk.END)
        self.id_travel.delete(0,
                              tk.END)
        self.load_data()

    def load_data(
            self
    ):
        for item in self.table.get_children():
            self.table.delete(item)

        rows = self.db.query_travel_log()

        for row in rows:
            self.table.insert(
                "",
                tk.END,
                values=row
            )


class LoginPage(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        form = tk.Frame(self)
        form.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(form, text="Login sebagai:").pack()
        self.login_role = ttk.Combobox(form,
                                       values=("user", "admin"),
                                       state="readonly")
        self.login_role.set("user")
        self.login_role.pack(pady=5)
        tk.Label(form, text="Password:").pack()
        self.login_password = tk.Entry(form, show="*")
        self.login_password.pack(pady=5)
        tk.Button(form, text="Login", command=parent.login).pack(pady=10)
        self.login_password.bind("<Return>", lambda event: parent.login())
        self.login_password.focus_set()



class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.MySQL = Connector()
        self.mongo = None
        self.connection = None
        self.cursor = None
        self.role = None
        self.protocol("WM_DELETE_WINDOW", self.close_app)

        self.title("Login")
        self.geometry("1150x700")
        self.login_frame = LoginPage(self)
        self.login_frame.pack(fill="both", expand=True)

    def login(self):
        role = self.login_frame.login_role.get()
        password = self.login_frame.login_password.get()

        try:
            self.connection, self.cursor = self.MySQL.connecting(role, password)

        except mysql.connector.Error as e:
            messagebox.showerror(
                "Login gagal",
                error_message(e),
                parent=self
            )

            self.login_frame.login_password.delete(0, tk.END)
            self.login_frame.login_password.focus_set()
            return

        try:
            self.role = role
            self.mongo = MongoConnector(read_only=(role == "user"))
            self.login_frame.pack_forget()
            self.build_main()
        except Exception as e:
            for widget in (getattr(self, "sidebar", None), getattr(self, "content", None)):
                if widget is not None and widget.winfo_exists():
                    widget.destroy()
            self.close_connections()
            self.role = None
            self.title("Login")
            self.login_frame.pack(fill="both", expand=True)
            messagebox.showerror("Gagal menjalankan aplikasi", error_message(e), parent=self)
            self.login_frame.login_password.delete(0, tk.END)
            return

        self.login_frame.destroy()

    def write_action(self, action):
        if self.role != "admin":
            messagebox.showerror("Akses ditolak", "User hanya boleh melihat data (SELECT).", parent=self)
            return
        action()

    def close_connections(self):
        if self.mongo is not None:
            self.mongo.client.close()
            self.mongo = None
        if self.connection is not None:
            try:
                self.MySQL.disconnecting(self.connection, self.cursor)
            finally:
                self.connection = None
                self.cursor = None

    def close_app(self):
        try:
            self.close_connections()
        finally:
            self.destroy()

    def build_main(self):
        crud_sql = CRUD_MySQL(self.cursor, self.connection)
        crud_mongo = CRUD_mongo(self.mongo.db, crud_sql,
                                read_only=(self.role == "user"))

        self.title("Navigation Example - " + self.role)

        # Sidebar
        self.sidebar = tk.Frame(
            self,
            bg="#333333",
            width=150
        )
        self.sidebar.pack(side="left",
                          fill="y")
        self.sidebar.pack_propagate(False)

        # Content area
        self.content = tk.Frame(self)
        self.content.pack(
            side="right",
            fill="both",
            expand=True
        )

        # Create pages
        self.pages = {
            "Orang": Orang(self.content,
                           crud_sql),
            "Lokasi": Lokasi(self.content,
                             crud_sql),
            "Sertifikat": Sertifikat(self.content,
                                     crud_sql),
            "travel_log": Travel_log(self.content,
                                     crud_sql,
                                     crud_mongo),
            "Tipe": Tipe(self.content,
                         crud_sql),
            "barang": Barang(self.content,
                             crud_mongo),
            "komentar": Komentar(self.content,
                                 crud_mongo,
                                 crud_sql),
            "special_page": Travel_log_komentar_pengemudi(self.content,
                                                          crud_mongo,
                                                          crud_sql)
        }

        # Atur lebar kolom agar ID dan data terlihat saat demo.
        for page in self.pages.values():
            for column in page.table["columns"]:
                width = 200 if column == "_id" else 140
                page.table.column(column,
                                  width=width,
                                  minwidth=50)

        # Navigation buttons
        for page_name in self.pages:
            tk.Button(
                self.sidebar,
                text=page_name,
                command=lambda
                    name=page_name: self.show_page(name)
            ).pack(fill="x",
                   padx=5,
                   pady=5)

        # Display initial page
        self.show_page("Orang")

    def report_callback_exception(
            self,
            exc,
            value,
            traceback
            ):
        messagebox.showerror("Error",
                             error_message(value),
                             parent=self)

    def show_page(
            self,
            page_name
    ):
        page = self.pages[page_name]
        if hasattr(page,
                   "load_data"):
            page.load_data()
        else:
            page.table.delete(*page.table.get_children())

        # Hide all pages
        for other_page in self.pages.values():
            other_page.pack_forget()
        page.pack(fill="both",
                  expand=True)


if __name__ == "__main__":
    app = MainWindow()
    app.mainloop()
