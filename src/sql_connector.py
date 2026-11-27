"""
sql_connector.py  -  Koneksi & operasi MySQL (mysql-connector-python)
Database : db_sertifikat_perjalanan  (Orang, Tipe, Sertifikat, Lokasi, Travel_Log)

Konfigurasi bisa diubah lewat environment variable:
MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DATABASE
"""
import os
from contextlib import contextmanager

import mysql.connector

CONFIG = {
    "host": os.getenv("MYSQL_HOST", "localhost"),
    "port": int(os.getenv("MYSQL_PORT", "3306")),
    "user": os.getenv("MYSQL_USER", "root"),
    "password": os.getenv("MYSQL_PASSWORD", "Data_NIGG3R!"),
}
DB_NAME = os.getenv("MYSQL_DATABASE", "db_sertifikat_perjalanan")

# DDL sama dengan Modul 11 (dibuat IF NOT EXISTS agar aman dijalankan berulang)
DDL = [
    """CREATE TABLE IF NOT EXISTS Orang (
        id_orang INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
        nama VARCHAR(100) NOT NULL,
        nomor_telepon VARCHAR(25) NOT NULL
    ) ENGINE=InnoDB""",
    """CREATE TABLE IF NOT EXISTS Tipe (
        id_tipe INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
        nama_tipe VARCHAR(100) NOT NULL UNIQUE
    ) ENGINE=InnoDB""",
    """CREATE TABLE IF NOT EXISTS Lokasi (
        id_lokasi INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
        nama_lokasi VARCHAR(120) NOT NULL,
        alamat VARCHAR(255) NOT NULL,
        kota VARCHAR(100) NOT NULL
    ) ENGINE=InnoDB""",
    """CREATE TABLE IF NOT EXISTS Sertifikat (
        id_sertifikat INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
        id_orang INT UNSIGNED NOT NULL UNIQUE,
        id_tipe INT UNSIGNED NOT NULL,
        tanggal_terbit DATE NOT NULL,
        CONSTRAINT fk_sertifikat_orang FOREIGN KEY (id_orang) REFERENCES Orang(id_orang)
            ON DELETE RESTRICT ON UPDATE CASCADE,
        CONSTRAINT fk_sertifikat_tipe FOREIGN KEY (id_tipe) REFERENCES Tipe(id_tipe)
            ON DELETE RESTRICT ON UPDATE CASCADE
    ) ENGINE=InnoDB""",
    """CREATE TABLE IF NOT EXISTS Travel_Log (
        id_travel INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
        id_orang INT UNSIGNED NOT NULL,
        id_lokasi INT UNSIGNED NOT NULL,
        waktu_keberangkatan DATETIME NOT NULL,
        waktu_kedatangan DATETIME NULL,
        CONSTRAINT chk_waktu_perjalanan CHECK (
            waktu_kedatangan IS NULL OR waktu_keberangkatan < waktu_kedatangan),
        CONSTRAINT fk_travel_orang FOREIGN KEY (id_orang) REFERENCES Orang(id_orang)
            ON DELETE RESTRICT ON UPDATE CASCADE,
        CONSTRAINT fk_travel_lokasi FOREIGN KEY (id_lokasi) REFERENCES Lokasi(id_lokasi)
            ON DELETE RESTRICT ON UPDATE CASCADE
    ) ENGINE=InnoDB""",
]

SEED_TIPE = ["Sertifikat Mobil", "Sertifikat Truk", "Sertifikat Motor"]
SEED_LOKASI = [
    ("Gedung A", "Jl. Merdeka 10", "Jakarta"),
    ("Gedung B", "Jl. Sudirman 20", "Jakarta"),
    ("Gedung C", "Jl. Asia Afrika 30", "Bandung"),
    ("Gedung D", "Jl. Tunjungan 40", "Surabaya"),
    ("Gedung E", "Jl. Pemuda 50", "Semarang"),
]
# (nama, telepon, id_tipe, tanggal_terbit)
SEED_ORANG = [
    ("Andi", "0811111111", 1, "2026-01-01"),
    ("Budi", "0822222222", 2, "2026-02-01"),
    ("Citra", "0833333333", 1, "2026-03-01"),
    ("Dewi", "0844444444", 3, "2026-03-15"),
    ("Eko", "0855555555", 2, "2026-04-01"),
    ("Fajar", "0866666666", 1, "2026-04-20"),
    ("Gita", "0877777777", 3, "2026-05-05"),
    ("Hadi", "0888888888", 2, "2026-06-10"),
]
# (urutan orang, urutan lokasi, berangkat, tiba / None)
SEED_TRAVEL = [
    (1, 1, "2026-11-01 08:00:00", "2026-11-01 09:00:00"),
    (1, 2, "2026-11-02 10:00:00", "2026-11-02 11:00:00"),
    (2, 1, "2026-11-03 08:30:00", "2026-11-03 09:30:00"),
    (1, 1, "2026-11-04 13:00:00", None),
    (3, 3, "2026-11-05 07:00:00", "2026-11-05 10:30:00"),
    (4, 4, "2026-11-06 06:00:00", "2026-11-06 14:00:00"),
    (5, 5, "2026-11-07 09:00:00", "2026-11-07 12:15:00"),
    (6, 2, "2026-11-08 15:00:00", None),
    (2, 3, "2026-11-09 08:00:00", "2026-11-09 11:45:00"),
    (3, 3, "2026-11-10 07:30:00", "2026-11-10 11:00:00"),
    (7, 1, "2026-11-11 10:00:00", "2026-11-11 11:10:00"),
    (8, 4, "2026-11-12 05:30:00", "2026-11-12 13:30:00"),
    (1, 5, "2026-11-13 09:00:00", "2026-11-13 12:00:00"),
    (4, 1, "2026-11-14 14:00:00", None),
]


def fmt_dt(value):
    """datetime -> 'YYYY-MM-DD HH:MM:SS' ('' bila NULL)."""
    return value.strftime("%Y-%m-%d %H:%M:%S") if value else ""


class MySQLDatabase:
    def __init__(self):
        # 1) pastikan database ada
        boot = mysql.connector.connect(**CONFIG)
        try:
            cur = boot.cursor()
            cur.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}`")
            cur.close()
        finally:
            boot.close()
        # 2) koneksi utama; autocommit ON, transaksi dibuka eksplisit via transaction()
        self.conn = mysql.connector.connect(database=DB_NAME, autocommit=True, **CONFIG)
        cur = self.conn.cursor()
        for stmt in DDL:
            cur.execute(stmt)
        cur.close()
        self._seed()

    # ------------------------------------------------------------ util dasar
    def _ensure(self):
        self.conn.ping(reconnect=True, attempts=3, delay=1)

    def fetch(self, sql, params=()):
        self._ensure()
        cur = self.conn.cursor(dictionary=True)
        try:
            cur.execute(sql, params)
            return cur.fetchall()
        finally:
            cur.close()

    def execute(self, sql, params=()):
        self._ensure()
        cur = self.conn.cursor()
        try:
            cur.execute(sql, params)
            return cur.lastrowid
        finally:
            cur.close()

    @contextmanager
    def transaction(self):
        """START TRANSACTION ... COMMIT; ROLLBACK otomatis bila ada error."""
        self._ensure()
        cur = self.conn.cursor(dictionary=True)
        self.conn.start_transaction()
        try:
            yield cur
            self.conn.commit()
        except Exception:
            self.conn.rollback()
            raise
        finally:
            cur.close()

    def _kosong(self, tabel):
        return not self.fetch(f"SELECT 1 AS x FROM {tabel} LIMIT 1")

    def _seed(self):
        if self._kosong("Tipe"):
            for nama in SEED_TIPE:
                self.execute("INSERT INTO Tipe (nama_tipe) VALUES (%s)", (nama,))
        if self._kosong("Lokasi"):
            for row in SEED_LOKASI:
                self.execute("INSERT INTO Lokasi (nama_lokasi, alamat, kota) VALUES (%s,%s,%s)", row)
        if self._kosong("Orang"):
            for nama, telp, tipe, tgl in SEED_ORANG:
                self.daftar_orang(nama, telp, tipe, tgl)
        if self._kosong("Travel_Log"):
            orang = [r["id_orang"] for r in self.fetch("SELECT id_orang FROM Orang ORDER BY id_orang")]
            lokasi = [r["id_lokasi"] for r in self.fetch("SELECT id_lokasi FROM Lokasi ORDER BY id_lokasi")]
            for o, l, brk, tba in SEED_TRAVEL:
                if o <= len(orang) and l <= len(lokasi):
                    self.tambah_travel(orang[o - 1], lokasi[l - 1], brk, tba)

    # -------------------------------------------- ORANG + SERTIFIKAT (1 : 1)
    def daftar_orang(self, nama, telp, id_tipe, tanggal_terbit):
        """Orang & sertifikatnya didaftarkan dalam SATU transaksi:
        bila salah satu INSERT gagal, keduanya di-ROLLBACK (tidak ada orang tanpa sertifikat)."""
        with self.transaction() as cur:
            cur.execute("INSERT INTO Orang (nama, nomor_telepon) VALUES (%s,%s)", (nama, telp))
            id_orang = cur.lastrowid
            cur.execute(
                "INSERT INTO Sertifikat (id_orang, id_tipe, tanggal_terbit) VALUES (%s,%s,%s)",
                (id_orang, id_tipe, tanggal_terbit),
            )
        return id_orang

    def list_orang(self, keyword=""):
        k = f"%{keyword}%"
        return self.fetch(
            """SELECT o.id_orang, o.nama, o.nomor_telepon, s.id_sertifikat, s.id_tipe,
                      t.nama_tipe, s.tanggal_terbit
               FROM Orang o
               LEFT JOIN Sertifikat s ON s.id_orang = o.id_orang
               LEFT JOIN Tipe t ON t.id_tipe = s.id_tipe
               WHERE o.nama LIKE %s OR o.nomor_telepon LIKE %s OR t.nama_tipe LIKE %s
               ORDER BY o.id_orang""",
            (k, k, k),
        )

    def ubah_orang(self, id_orang, nama, telp, id_tipe, tanggal_terbit):
        with self.transaction() as cur:
            cur.execute("UPDATE Orang SET nama=%s, nomor_telepon=%s WHERE id_orang=%s",
                        (nama, telp, id_orang))
            cur.execute("SELECT 1 AS x FROM Sertifikat WHERE id_orang=%s", (id_orang,))
            if cur.fetchone():
                cur.execute("UPDATE Sertifikat SET id_tipe=%s, tanggal_terbit=%s WHERE id_orang=%s",
                            (id_tipe, tanggal_terbit, id_orang))
            else:
                cur.execute("INSERT INTO Sertifikat (id_orang, id_tipe, tanggal_terbit) VALUES (%s,%s,%s)",
                            (id_orang, id_tipe, tanggal_terbit))

    def hapus_orang(self, id_orang):
        """Hapus sertifikat lalu orang dalam satu transaksi.
        Jika orang masih punya Travel_Log (ON DELETE RESTRICT) -> error & ROLLBACK."""
        with self.transaction() as cur:
            cur.execute("DELETE FROM Sertifikat WHERE id_orang=%s", (id_orang,))
            cur.execute("DELETE FROM Orang WHERE id_orang=%s", (id_orang,))

    # ------------------------------------------------------------ TIPE (1 : N)
    def list_tipe(self, keyword=""):
        return self.fetch(
            """SELECT t.id_tipe, t.nama_tipe, COUNT(s.id_sertifikat) AS jumlah_sertifikat
               FROM Tipe t LEFT JOIN Sertifikat s ON s.id_tipe = t.id_tipe
               WHERE t.nama_tipe LIKE %s
               GROUP BY t.id_tipe, t.nama_tipe ORDER BY t.id_tipe""",
            (f"%{keyword}%",),
        )

    def tambah_tipe(self, nama):
        return self.execute("INSERT INTO Tipe (nama_tipe) VALUES (%s)", (nama,))

    def ubah_tipe(self, id_tipe, nama):
        self.execute("UPDATE Tipe SET nama_tipe=%s WHERE id_tipe=%s", (nama, id_tipe))

    def hapus_tipe(self, id_tipe):
        self.execute("DELETE FROM Tipe WHERE id_tipe=%s", (id_tipe,))

    # ------------------------------------------------------------------ LOKASI
    def list_lokasi(self, keyword=""):
        k = f"%{keyword}%"
        return self.fetch(
            """SELECT l.id_lokasi, l.nama_lokasi, l.alamat, l.kota, COUNT(tl.id_travel) AS jumlah_kunjungan
               FROM Lokasi l LEFT JOIN Travel_Log tl ON tl.id_lokasi = l.id_lokasi
               WHERE l.nama_lokasi LIKE %s OR l.alamat LIKE %s OR l.kota LIKE %s
               GROUP BY l.id_lokasi, l.nama_lokasi, l.alamat, l.kota ORDER BY l.id_lokasi""",
            (k, k, k),
        )

    def tambah_lokasi(self, nama, alamat, kota):
        return self.execute("INSERT INTO Lokasi (nama_lokasi, alamat, kota) VALUES (%s,%s,%s)",
                            (nama, alamat, kota))

    def ubah_lokasi(self, id_lokasi, nama, alamat, kota):
        self.execute("UPDATE Lokasi SET nama_lokasi=%s, alamat=%s, kota=%s WHERE id_lokasi=%s",
                     (nama, alamat, kota, id_lokasi))

    def hapus_lokasi(self, id_lokasi):
        self.execute("DELETE FROM Lokasi WHERE id_lokasi=%s", (id_lokasi,))

    # --------------------------------------------- TRAVEL_LOG (M : N Orang-Lokasi)
    def list_travel(self, keyword=""):
        k = f"%{keyword}%"
        rows = self.fetch(
            """SELECT tl.id_travel, tl.id_orang, tl.id_lokasi, o.nama, l.nama_lokasi,
                      tl.waktu_keberangkatan, tl.waktu_kedatangan
               FROM Travel_Log tl
               JOIN Orang o ON o.id_orang = tl.id_orang
               JOIN Lokasi l ON l.id_lokasi = tl.id_lokasi
               WHERE o.nama LIKE %s OR l.nama_lokasi LIKE %s
               ORDER BY tl.id_travel""",
            (k, k),
        )
        for r in rows:
            r["waktu_keberangkatan"] = fmt_dt(r["waktu_keberangkatan"])
            r["waktu_kedatangan"] = fmt_dt(r["waktu_kedatangan"])
        return rows

    def tambah_travel(self, id_orang, id_lokasi, berangkat, tiba):
        return self.execute(
            """INSERT INTO Travel_Log (id_orang, id_lokasi, waktu_keberangkatan, waktu_kedatangan)
               VALUES (%s,%s,%s,%s)""",
            (id_orang, id_lokasi, berangkat, tiba),
        )

    def ubah_travel(self, id_travel, id_orang, id_lokasi, berangkat, tiba):
        self.execute(
            """UPDATE Travel_Log SET id_orang=%s, id_lokasi=%s,
                      waktu_keberangkatan=%s, waktu_kedatangan=%s WHERE id_travel=%s""",
            (id_orang, id_lokasi, berangkat, tiba, id_travel),
        )

    def hapus_travel(self, id_travel):
        self.execute("DELETE FROM Travel_Log WHERE id_travel=%s", (id_travel,))

    def travel_ada(self, id_travel):
        return bool(self.fetch("SELECT 1 AS x FROM Travel_Log WHERE id_travel=%s", (id_travel,)))

    def detail_travel(self, id_travel):
        """Satu perjalanan lengkap (join 5 tabel) untuk panel Detail."""
        rows = self.fetch(
            """SELECT tl.id_travel, o.nama, o.nomor_telepon, t.nama_tipe,
                      l.nama_lokasi, l.alamat, l.kota, tl.waktu_keberangkatan, tl.waktu_kedatangan
               FROM Travel_Log tl
               JOIN Orang o ON o.id_orang = tl.id_orang
               LEFT JOIN Sertifikat s ON s.id_orang = o.id_orang
               LEFT JOIN Tipe t ON t.id_tipe = s.id_tipe
               JOIN Lokasi l ON l.id_lokasi = tl.id_lokasi
               WHERE tl.id_travel = %s""",
            (id_travel,),
        )
        if not rows:
            return None
        r = rows[0]
        r["waktu_keberangkatan"] = fmt_dt(r["waktu_keberangkatan"])
        r["waktu_kedatangan"] = fmt_dt(r["waktu_kedatangan"])
        return r

    def catat_kedatangan(self, id_travel):
        """Isi waktu_kedatangan (transaksi). GREATEST menjamin tiba > berangkat (aturan CHECK)."""
        with self.transaction() as cur:
            cur.execute("SELECT waktu_kedatangan FROM Travel_Log WHERE id_travel=%s FOR UPDATE",
                        (id_travel,))
            r = cur.fetchone()
            if not r:
                raise ValueError("Perjalanan tidak ditemukan.")
            if r["waktu_kedatangan"] is not None:
                raise ValueError("Waktu kedatangan perjalanan ini sudah tercatat.")
            cur.execute(
                """UPDATE Travel_Log
                   SET waktu_kedatangan = GREATEST(NOW(), waktu_keberangkatan + INTERVAL 1 SECOND)
                   WHERE id_travel=%s""",
                (id_travel,),
            )

    # ----------------------------------------------------- daftar untuk combobox
    def opsi_orang(self):
        return [(r["id_orang"], f"{r['id_orang']} - {r['nama']}")
                for r in self.fetch("SELECT id_orang, nama FROM Orang ORDER BY id_orang")]

    def opsi_tipe(self):
        return [(r["id_tipe"], r["nama_tipe"])
                for r in self.fetch("SELECT id_tipe, nama_tipe FROM Tipe ORDER BY id_tipe")]

    def opsi_travel(self):
        return [(r["id_travel"], f"#{r['id_travel']} {r['nama']} \u2192 {r['nama_lokasi']}")
                for r in self.fetch(
                    """SELECT tl.id_travel, o.nama, l.nama_lokasi FROM Travel_Log tl
                       JOIN Orang o ON o.id_orang = tl.id_orang
                       JOIN Lokasi l ON l.id_lokasi = tl.id_lokasi ORDER BY tl.id_travel""")]

    def opsi_lokasi(self):
        return [(r["id_lokasi"], f"{r['id_lokasi']} - {r['nama_lokasi']} ({r['kota']})")
                for r in self.fetch("SELECT id_lokasi, nama_lokasi, kota FROM Lokasi ORDER BY id_lokasi")]

    def close(self):
        try:
            self.conn.close()
        except Exception:
            pass
