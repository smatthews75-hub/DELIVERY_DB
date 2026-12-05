
import mysql.connector


class Connector:
    def connecting(self, role, password):
        if role not in ("user", "admin"):
            raise ValueError("Pilihan login tidak valid.")
        connection = mysql.connector.connect(
            host="localhost",
            user="root" if role == "admin" else "user",
            password=password,
            database="db_sertifikat_perjalanan"
        )
        cursor = connection.cursor()
        return connection, cursor

    def disconnecting(self, connection, cursor):
        cursor.close()
        connection.close()


class CRUD_MySQL:
    def __init__(self, cursor, connection):
        self.cursor = cursor
        self.connection = connection

    def query_using_id_travel_from_MySQL(self, id_travel):
        self.cursor.execute(
            """
            SELECT O.nama,
                   L.kota,
                   L.nama_lokasi
            FROM Travel_Log AS TL
                     JOIN Orang AS O
                          ON TL.id_orang = O.id_orang
                     JOIN Lokasi AS L
                          ON L.id_lokasi = TL.id_lokasi
            WHERE TL.id_travel = %s
            """,
            (id_travel,)
        )
        rows = self.cursor.fetchall()
        self.connection.commit()
        return rows

    def query_orang(self):
        self.cursor.execute(
            """
            SELECT *
            FROM Orang
            """
        )
        rows = self.cursor.fetchall()
        self.connection.commit()
        return rows

    def query_travel_log(self):
        self.cursor.execute(
            """
            SELECT id_travel, id_lokasi, id_orang,
                   waktu_keberangkatan, waktu_kedatangan
            FROM Travel_Log
            """
        )
        rows = self.cursor.fetchall()
        self.connection.commit()
        return rows

    def query_sertifikat(self):
        self.cursor.execute(
            """
            SELECT *
            FROM Sertifikat
            """
        )
        rows = self.cursor.fetchall()
        self.connection.commit()
        return rows

    def query_tipe(self):
        self.cursor.execute(
            """
            SELECT *
            FROM Tipe
            """
        )
        rows = self.cursor.fetchall()
        self.connection.commit()
        return rows

    def query_lokasi(self):
        self.cursor.execute(
            """
            SELECT id_lokasi, alamat, kota, nama_lokasi
            FROM Lokasi
            """
        )
        rows = self.cursor.fetchall()
        self.connection.commit()
        return rows


    def _write(self, query, params, target=None):
        try:
            self.cursor.execute(query, params)
            if target is not None and self.cursor.rowcount == 0:
                table, primary_key, row_id = target
                self.cursor.execute(
                    f"SELECT 1 FROM `{table}` WHERE `{primary_key}` = %s LIMIT 1",
                    (row_id,)
                )
                if self.cursor.fetchone() is None:
                    raise ValueError(f"ID {row_id} tidak ditemukan di tabel {table}.")
            self.connection.commit()
        except (mysql.connector.Error, ValueError):
            self.connection.rollback()
            raise

    def _delete(self, query, row_id, table):
        try:
            self.cursor.execute(query, (row_id,))
            if self.cursor.rowcount == 0:
                raise ValueError(f"ID {row_id} tidak ditemukan di tabel {table}.")
            self.connection.commit()
        except (mysql.connector.Error, ValueError):
            self.connection.rollback()
            raise

    def _require_certificate(self, id_orang):
        self.cursor.execute("SELECT 1 FROM Orang WHERE id_orang = %s LIMIT 1", (id_orang,))
        if self.cursor.fetchone() is None:
            raise ValueError("ID Orang tidak ditemukan.")
        self.cursor.execute("SELECT 1 FROM Sertifikat WHERE id_orang = %s LIMIT 1", (id_orang,))
        if self.cursor.fetchone() is None:
            raise ValueError("Orang belum memiliki sertifikat.")

    def _check_certificate_owner(self, id_sertifikat, new_owner=None):
        self.cursor.execute(
            "SELECT id_orang FROM Sertifikat WHERE id_sertifikat = %s",
            (id_sertifikat,)
        )
        row = self.cursor.fetchone()
        if row is None:
            raise ValueError("ID Sertifikat tidak ditemukan.")
        if new_owner != row[0]:
            self.cursor.execute("SELECT 1 FROM Travel_Log WHERE id_orang = %s LIMIT 1", (row[0],))
            if self.cursor.fetchone() is not None:
                raise ValueError("Sertifikat tidak dapat dihapus atau dipindahkan karena pemiliknya masih memiliki riwayat perjalanan.")

    def insert_travel_log(self, data):
        id_lokasi, id_orang, waktu_keberangkatan, waktu_kedatangan = data
        try:
            self._require_certificate(id_orang)
            self._write(
                """INSERT INTO Travel_Log
                   (id_lokasi, id_orang, waktu_keberangkatan, waktu_kedatangan)
                   VALUES (%s, %s, %s, %s)""", data
            )
        except (mysql.connector.Error, ValueError):
            self.connection.rollback()
            raise

    def insert_orang(self, data):
        self._write("INSERT INTO Orang (nama, nomor_telepon) VALUES (%s, %s)", data)

    def insert_tipe(self, data):
        self._write("INSERT INTO Tipe (nama_tipe) VALUES (%s)", (data,))

    def insert_sertifikat(self, data):
        self._write(
            "INSERT INTO Sertifikat (id_orang, id_tipe, tanggal_terbit) VALUES (%s, %s, %s)", data
        )

    def insert_lokasi(self, data):
        self._write("INSERT INTO Lokasi (alamat, kota, nama_lokasi) VALUES (%s, %s, %s)", data)

    def update_nomor_telepon(self, data):
        nomor_telepon, id_orang = data
        self._write("UPDATE Orang SET nomor_telepon = %s WHERE id_orang = %s", data,
                    ("Orang", "id_orang", id_orang))

    def update_orang(self, data):
        nama, nomor_telepon, id_orang = data
        self._write("UPDATE Orang SET nama = %s, nomor_telepon = %s WHERE id_orang = %s", data,
                    ("Orang", "id_orang", id_orang))

    def update_tipe(self, data):
        nama_tipe, id_tipe = data
        self._write("UPDATE Tipe SET nama_tipe = %s WHERE id_tipe = %s", data,
                    ("Tipe", "id_tipe", id_tipe))

    def update_lokasi(self, data):
        alamat, kota, nama_lokasi, id_lokasi = data
        self._write("UPDATE Lokasi SET alamat = %s, kota = %s, nama_lokasi = %s WHERE id_lokasi = %s", data,
                    ("Lokasi", "id_lokasi", id_lokasi))

    def update_sertifikat(self, data):
        id_orang, id_tipe, tanggal_terbit, id_sertifikat = data
        try:
            self._check_certificate_owner(id_sertifikat, id_orang)
            self._write("UPDATE Sertifikat SET id_orang = %s, id_tipe = %s, tanggal_terbit = %s WHERE id_sertifikat = %s", data,
                        ("Sertifikat", "id_sertifikat", id_sertifikat))
        except (mysql.connector.Error, ValueError):
            self.connection.rollback()
            raise

    def update_travel_log(self, data):
        id_lokasi, id_orang, waktu_keberangkatan, waktu_kedatangan, id_travel = data
        try:
            self._require_certificate(id_orang)
            self._write("""UPDATE Travel_Log SET id_lokasi = %s, id_orang = %s,
                           waktu_keberangkatan = %s, waktu_kedatangan = %s WHERE id_travel = %s""", data,
                        ("Travel_Log", "id_travel", id_travel))
        except (mysql.connector.Error, ValueError):
            self.connection.rollback()
            raise

    def delete_tipe(self, data):
        self._delete("DELETE FROM Tipe WHERE id_tipe = %s", data, "Tipe")

    def delete_orang(self, data):
        self._delete("DELETE FROM Orang WHERE id_orang = %s", data, "Orang")

    def delete_lokasi(self, data):
        self._delete("DELETE FROM Lokasi WHERE id_lokasi = %s", data, "Lokasi")

    def delete_sertifikat(self, data):
        try:
            self._check_certificate_owner(data)
            self._delete("DELETE FROM Sertifikat WHERE id_sertifikat = %s", data, "Sertifikat")
        except (mysql.connector.Error, ValueError):
            self.connection.rollback()
            raise

    def delete_travel_log(self, data):
        self._delete("DELETE FROM Travel_Log WHERE id_travel = %s", data, "Travel_Log")
