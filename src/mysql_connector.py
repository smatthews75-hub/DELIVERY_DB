import mysql.connector


class Connector:
    def connecting(self, role, password):
        if role not in ("user", "admin"):
            raise ValueError("Pilihan login tidak valid.")

        connection = mysql.connector.connect(
            host="localhost",
            user="root" if role == "admin" else "user",
            password=password,
            database="db_sertifikat_perjalanan",
            autocommit=False
        )
        try:
            cursor = connection.cursor()
        except mysql.connector.Error:
            connection.close()
            raise
        return connection, cursor

    def disconnecting(self, connection, cursor):
        try:
            cursor.close()
        finally:
            connection.close()


class CRUD_MySQL:
    def __init__(self, cursor, connection):
        self.cursor = cursor
        self.connection = connection

    # =========================
    # QUERY
    # =========================

    def query_using_id_travel_from_MySQL(self, id_travel):
        try:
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

        except mysql.connector.Error:
            self.connection.rollback()
            raise

    def query_orang(self):
        try:
            self.cursor.execute("SELECT id_orang, nama, nomor_telepon FROM Orang")
            rows = self.cursor.fetchall()
            self.connection.commit()
            return rows

        except mysql.connector.Error:
            self.connection.rollback()
            raise

    def query_travel_log(self):
        try:
            self.cursor.execute(
                """
                SELECT id_travel,
                       id_lokasi,
                       id_orang,
                       waktu_keberangkatan,
                       waktu_kedatangan
                FROM Travel_Log
                """
            )
            rows = self.cursor.fetchall()
            self.connection.commit()
            return rows

        except mysql.connector.Error:
            self.connection.rollback()
            raise

    def query_sertifikat(self):
        try:
            self.cursor.execute("SELECT id_sertifikat, id_orang, id_tipe, tanggal_terbit FROM Sertifikat")
            rows = self.cursor.fetchall()
            self.connection.commit()
            return rows

        except mysql.connector.Error:
            self.connection.rollback()
            raise

    def query_tipe(self):
        try:
            self.cursor.execute("SELECT id_tipe, nama_tipe FROM Tipe")
            rows = self.cursor.fetchall()
            self.connection.commit()
            return rows

        except mysql.connector.Error:
            self.connection.rollback()
            raise

    def query_lokasi(self):
        try:
            self.cursor.execute(
                """
                SELECT id_lokasi, alamat, kota, nama_lokasi
                FROM Lokasi
                """
            )
            rows = self.cursor.fetchall()
            self.connection.commit()
            return rows

        except mysql.connector.Error:
            self.connection.rollback()
            raise

    # INSERT

    def insert_orang(self, data):
        try:
            nama, nomor_telepon = data

            self.cursor.execute(
                """
                INSERT INTO Orang (nama, nomor_telepon)
                VALUES (%s, %s)
                """,
                (nama, nomor_telepon)
            )
            self.connection.commit()

        except (mysql.connector.Error, ValueError, TypeError):
            self.connection.rollback()
            raise

    def insert_tipe(self, data):
        try:
            nama_tipe = data

            self.cursor.execute(
                """
                INSERT INTO Tipe (nama_tipe)
                VALUES (%s)
                """,
                (nama_tipe,)
            )
            self.connection.commit()

        except (mysql.connector.Error, ValueError, TypeError):
            self.connection.rollback()
            raise

    def insert_lokasi(self, data):
        try:
            alamat, kota, nama_lokasi = data

            self.cursor.execute(
                """
                INSERT INTO Lokasi (alamat, kota, nama_lokasi)
                VALUES (%s, %s, %s)
                """,
                (alamat, kota, nama_lokasi)
            )
            self.connection.commit()

        except (mysql.connector.Error, ValueError, TypeError):
            self.connection.rollback()
            raise

    def insert_sertifikat(self, data):
        try:
            id_orang, id_tipe, tanggal_terbit = data

            self.cursor.execute(
                "SELECT id_orang FROM Orang WHERE id_orang = %s LIMIT 1",
                (id_orang,)
            )
            if self.cursor.fetchone() is None:
                raise ValueError("ID Orang tidak ditemukan.")

            self.cursor.execute(
                "SELECT id_tipe FROM Tipe WHERE id_tipe = %s LIMIT 1",
                (id_tipe,)
            )
            if self.cursor.fetchone() is None:
                raise ValueError("ID Tipe tidak ditemukan.")

            self.cursor.execute(
                "SELECT id_sertifikat FROM Sertifikat WHERE id_orang = %s",
                (id_orang,)
            )
            if self.cursor.fetchone() is not None:
                raise ValueError("Orang sudah memiliki sertifikat.")

            self.cursor.execute(
                """
                INSERT INTO Sertifikat (id_orang, id_tipe, tanggal_terbit)
                VALUES (%s, %s, %s)
                """,
                (id_orang, id_tipe, tanggal_terbit)
            )
            self.connection.commit()

        except (mysql.connector.Error, ValueError, TypeError):
            self.connection.rollback()
            raise

    def insert_travel_log(self, data):
        try:
            id_lokasi, id_orang, waktu_keberangkatan, waktu_kedatangan = data

            self.cursor.execute(
                "SELECT id_orang FROM Orang WHERE id_orang = %s LIMIT 1",
                (id_orang,)
            )
            if self.cursor.fetchone() is None:
                raise ValueError("ID Orang tidak ditemukan.")

            self.cursor.execute(
                "SELECT id_sertifikat FROM Sertifikat WHERE id_orang = %s LIMIT 1",
                (id_orang,)
            )
            if self.cursor.fetchone() is None:
                raise ValueError("Orang belum memiliki sertifikat.")

            self.cursor.execute(
                "SELECT id_lokasi FROM Lokasi WHERE id_lokasi = %s LIMIT 1",
                (id_lokasi,)
            )
            if self.cursor.fetchone() is None:
                raise ValueError("ID Lokasi tidak ditemukan.")

            self.cursor.execute(
                """
                INSERT INTO Travel_Log (id_lokasi, id_orang, waktu_keberangkatan, waktu_kedatangan)
                VALUES (%s, %s, %s, %s)
                """,
                (id_lokasi, id_orang, waktu_keberangkatan, waktu_kedatangan)
            )
            self.connection.commit()

        except (mysql.connector.Error, ValueError, TypeError):
            self.connection.rollback()
            raise

    # UPDATE

    def update_orang(self, data):
        try:
            nama, nomor_telepon, id_orang = data

            self.cursor.execute(
                "SELECT id_orang FROM Orang WHERE id_orang = %s LIMIT 1",
                (id_orang,)
            )
            if self.cursor.fetchone() is None:
                raise ValueError("ID Orang tidak ditemukan.")

            self.cursor.execute(
                """
                UPDATE Orang
                SET nama = %s,
                    nomor_telepon = %s
                WHERE id_orang = %s
                """,
                (nama, nomor_telepon, id_orang)
            )
            self.connection.commit()

        except (mysql.connector.Error, ValueError, TypeError):
            self.connection.rollback()
            raise

    def update_tipe(self, data):
        try:
            nama_tipe, id_tipe = data

            self.cursor.execute(
                "SELECT id_tipe FROM Tipe WHERE id_tipe = %s LIMIT 1",
                (id_tipe,)
            )
            if self.cursor.fetchone() is None:
                raise ValueError("ID Tipe tidak ditemukan.")

            self.cursor.execute(
                """
                UPDATE Tipe
                SET nama_tipe = %s
                WHERE id_tipe = %s
                """,
                (nama_tipe, id_tipe)
            )
            self.connection.commit()

        except (mysql.connector.Error, ValueError, TypeError):
            self.connection.rollback()
            raise

    def update_lokasi(self, data):
        try:
            alamat, kota, nama_lokasi, id_lokasi = data

            self.cursor.execute(
                "SELECT id_lokasi FROM Lokasi WHERE id_lokasi = %s LIMIT 1",
                (id_lokasi,)
            )
            if self.cursor.fetchone() is None:
                raise ValueError("ID Lokasi tidak ditemukan.")

            self.cursor.execute(
                """
                UPDATE Lokasi
                SET alamat = %s,
                    kota = %s,
                    nama_lokasi = %s
                WHERE id_lokasi = %s
                """,
                (alamat, kota, nama_lokasi, id_lokasi)
            )
            self.connection.commit()

        except (mysql.connector.Error, ValueError, TypeError):
            self.connection.rollback()
            raise

    def update_sertifikat(self, data):
        try:
            id_orang, id_tipe, tanggal_terbit, id_sertifikat = data

            self.cursor.execute(
                "SELECT id_orang FROM Sertifikat WHERE id_sertifikat = %s LIMIT 1",
                (id_sertifikat,)
            )
            sertifikat = self.cursor.fetchone()
            if sertifikat is None:
                raise ValueError("ID Sertifikat tidak ditemukan.")

            pemilik_lama = sertifikat[0]
            if id_orang != pemilik_lama:
                self.cursor.execute(
                    "SELECT id_travel FROM Travel_Log WHERE id_orang = %s LIMIT 1",
                    (pemilik_lama,)
                )
                if self.cursor.fetchone() is not None:
                    raise ValueError("Pemilik sertifikat masih memiliki riwayat perjalanan.")

            self.cursor.execute(
                "SELECT id_orang FROM Orang WHERE id_orang = %s LIMIT 1",
                (id_orang,)
            )
            if self.cursor.fetchone() is None:
                raise ValueError("ID Orang tidak ditemukan.")

            self.cursor.execute(
                "SELECT id_tipe FROM Tipe WHERE id_tipe = %s LIMIT 1",
                (id_tipe,)
            )
            if self.cursor.fetchone() is None:
                raise ValueError("ID Tipe tidak ditemukan.")

            # Abaikan sertifikat yang sedang diedit saat mencari duplikat.
            self.cursor.execute(
                """
                SELECT id_sertifikat FROM Sertifikat
                WHERE id_orang = %s AND id_sertifikat <> %s
                """,
                (id_orang, id_sertifikat)
            )
            if self.cursor.fetchone() is not None:
                raise ValueError("Orang sudah memiliki sertifikat.")

            self.cursor.execute(
                """
                UPDATE Sertifikat
                SET id_orang = %s,
                    id_tipe = %s,
                    tanggal_terbit = %s
                WHERE id_sertifikat = %s
                """,
                (id_orang, id_tipe, tanggal_terbit, id_sertifikat)
            )
            self.connection.commit()

        except (mysql.connector.Error, ValueError, TypeError):
            self.connection.rollback()
            raise

    def update_travel_log(self, data):
        try:
            id_lokasi, id_orang, waktu_keberangkatan, waktu_kedatangan, id_travel = data

            self.cursor.execute(
                "SELECT id_travel FROM Travel_Log WHERE id_travel = %s LIMIT 1",
                (id_travel,)
            )
            if self.cursor.fetchone() is None:
                raise ValueError("ID Travel tidak ditemukan.")

            self.cursor.execute(
                "SELECT id_orang FROM Orang WHERE id_orang = %s LIMIT 1",
                (id_orang,)
            )
            if self.cursor.fetchone() is None:
                raise ValueError("ID Orang tidak ditemukan.")

            self.cursor.execute(
                "SELECT id_sertifikat FROM Sertifikat WHERE id_orang = %s LIMIT 1",
                (id_orang,)
            )
            if self.cursor.fetchone() is None:
                raise ValueError("Orang belum memiliki sertifikat.")

            self.cursor.execute(
                "SELECT id_lokasi FROM Lokasi WHERE id_lokasi = %s LIMIT 1",
                (id_lokasi,)
            )
            if self.cursor.fetchone() is None:
                raise ValueError("ID Lokasi tidak ditemukan.")

            self.cursor.execute(
                """
                UPDATE Travel_Log
                SET id_lokasi = %s,
                    id_orang = %s,
                    waktu_keberangkatan = %s,
                    waktu_kedatangan = %s
                WHERE id_travel = %s
                """,
                (id_lokasi, id_orang, waktu_keberangkatan, waktu_kedatangan, id_travel)
            )
            self.connection.commit()

        except (mysql.connector.Error, ValueError, TypeError):
            self.connection.rollback()
            raise

    def update_nomor_telepon(self, data):
        try:
            nomor_telepon, id_orang = data

            self.cursor.execute(
                "SELECT id_orang FROM Orang WHERE id_orang = %s LIMIT 1",
                (id_orang,)
            )
            if self.cursor.fetchone() is None:
                raise ValueError("ID Orang tidak ditemukan.")

            self.cursor.execute(
                """
                UPDATE Orang
                SET nomor_telepon = %s
                WHERE id_orang = %s
                """,
                (nomor_telepon, id_orang)
            )
            self.connection.commit()

        except (mysql.connector.Error, ValueError, TypeError):
            self.connection.rollback()
            raise

    # DELETE

    def delete_orang(self, data):
        try:
            id_orang = data

            self.cursor.execute(
                "SELECT id_orang FROM Orang WHERE id_orang = %s LIMIT 1",
                (id_orang,)
            )
            if self.cursor.fetchone() is None:
                raise ValueError("ID Orang tidak ditemukan.")

            self.cursor.execute(
                "DELETE FROM Orang WHERE id_orang = %s",
                (id_orang,)
            )
            self.connection.commit()

        except (mysql.connector.Error, ValueError, TypeError):
            self.connection.rollback()
            raise

    def delete_tipe(self, data):
        try:
            id_tipe = data

            self.cursor.execute(
                "SELECT id_tipe FROM Tipe WHERE id_tipe = %s LIMIT 1",
                (id_tipe,)
            )
            if self.cursor.fetchone() is None:
                raise ValueError("ID Tipe tidak ditemukan.")

            self.cursor.execute(
                "DELETE FROM Tipe WHERE id_tipe = %s",
                (id_tipe,)
            )
            self.connection.commit()

        except (mysql.connector.Error, ValueError, TypeError):
            self.connection.rollback()
            raise

    def delete_lokasi(self, data):
        try:
            id_lokasi = data

            self.cursor.execute(
                "SELECT id_lokasi FROM Lokasi WHERE id_lokasi = %s LIMIT 1",
                (id_lokasi,)
            )
            if self.cursor.fetchone() is None:
                raise ValueError("ID Lokasi tidak ditemukan.")

            self.cursor.execute(
                "DELETE FROM Lokasi WHERE id_lokasi = %s",
                (id_lokasi,)
            )
            self.connection.commit()

        except (mysql.connector.Error, ValueError, TypeError):
            self.connection.rollback()
            raise

    def delete_sertifikat(self, data):
        try:
            id_sertifikat = data

            self.cursor.execute(
                "SELECT id_orang FROM Sertifikat WHERE id_sertifikat = %s LIMIT 1",
                (id_sertifikat,)
            )
            sertifikat = self.cursor.fetchone()
            if sertifikat is None:
                raise ValueError("ID Sertifikat tidak ditemukan.")

            pemilik_lama = sertifikat[0]
            self.cursor.execute(
                "SELECT id_travel FROM Travel_Log WHERE id_orang = %s LIMIT 1",
                (pemilik_lama,)
            )
            if self.cursor.fetchone() is not None:
                raise ValueError("Pemilik sertifikat masih memiliki riwayat perjalanan.")

            self.cursor.execute(
                "DELETE FROM Sertifikat WHERE id_sertifikat = %s",
                (id_sertifikat,)
            )
            self.connection.commit()

        except (mysql.connector.Error, ValueError, TypeError):
            self.connection.rollback()
            raise

    def delete_travel_log(self, data):
        try:
            id_travel = data

            self.cursor.execute(
                "SELECT id_travel FROM Travel_Log WHERE id_travel = %s LIMIT 1",
                (id_travel,)
            )
            if self.cursor.fetchone() is None:
                raise ValueError("ID Travel tidak ditemukan.")

            self.cursor.execute(
                "DELETE FROM Travel_Log WHERE id_travel = %s",
                (id_travel,)
            )
            self.connection.commit()

        except (mysql.connector.Error, ValueError, TypeError):
            self.connection.rollback()
            raise