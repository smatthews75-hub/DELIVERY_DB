
# Database CRUD Function Specification

## 1. Travel_Log_Komentar_Pengemudi

**Input:**
- ID_Travel

**Output:**
- Nama
- Kota
- Nama_Lokasi
- Rating
- Komentar
- Tanggal

**Functions:**
- `search_data(ID_Travel)`
  - Search data based on ID_Travel.

---

## 2. Tipe

**Input:**
- Nama_Tipe
- ID_Tipe

**Output:**
- ID_Tipe
- Nama_Tipe

**Functions:**
- `insert_data(ID_Tipe, Nama_Tipe)`
  - Insert a new type.
- `update_data(ID_Tipe, Nama_Tipe)`
  - Update type name based on ID_Tipe.
- `delete_data(ID_Tipe)`
  - Delete type based on ID_Tipe.
- `load_data()`
  - Load all type data.

---

## 3. Sertifikat

**Input:**
- ID_Tipe
- Tanggal_Terbit
- ID_Sertifikat

**Output:**
- ID_Sertifikat
- ID_Orang
- ID_Tipe
- Tanggal_Terbit

**Functions:**
- `insert_data(ID_Orang, ID_Tipe)`
  - Insert a new certificate.
- `update_data(ID_Sertifikat, ID_Orang, ID_Tipe)`
  - Update certificate based on ID_Sertifikat.
- `delete_data(ID_Sertifikat)`
  - Delete certificate based on ID_Sertifikat.
- `load_data()`
  - Load all certificate data.

---

## 4. Lokasi

**Input:**
- Alamat
- Kota
- Nama_Lokasi
- ID_Lokasi

**Output:**
- ID_Lokasi
- Alamat
- Kota
- Nama_Lokasi

**Functions:**
- `insert_data(Alamat, Kota, Nama_Lokasi)`
  - Insert a new location.
- `update_data(ID_Lokasi, Alamat, Kota, Nama_Lokasi)`
  - Update location based on ID_Lokasi.
- `delete_data(ID_Lokasi)`
  - Delete location based on ID_Lokasi.
- `load_data()`
  - Load all location data.

---

## 5. Orang

**Input:**
- ID_Orang
- Nama
- Nomor_Telepon

**Output:**
- ID_Orang
- Nama
- Nomor_Telepon

**Functions:**
- `insert_data(Nama, Nomor_Telepon)`
  - Insert a new person.
- `load_data()`
  - Load all person data.
- `update_data(ID_Orang, Nama_Orang, Nomor_Telepon)`
  - Update person based on ID_Orang.
- `delete_data(ID_Orang)`
  - Delete person based on ID_Orang.

---

## 6. Komentar

**Input:**
- ID_Travel
- Rating
- Komentar
- Tanggal
- ID_Komentar
- Minimum_Rating

**Output:**
- _id
- id_travel
- rating
- komentar
- tanggal

**Functions:**
- `find_rating(Minimum_Rating)`
  - Find comments with a rating greater than or equal to Minimum_Rating.
- `insert_data(ID_Travel, Rating, Komentar, Tanggal)`
  - Insert a new comment.
- `update_data(ID_Komentar, Komentar)`
  - Update comment based on ID_Komentar.
- `delete_data(ID_Komentar)`
  - Delete comment based on ID_Komentar.
- `load_data()`
  - Load all comment data.

---

## 7. Barang

**Input:**
- Nama
- Harga
- Stok
- Kategori
- ID_Barang
- Jumlah

**Output:**
- _id
- nama
- harga
- stok
- kategori

**Functions:**
- `kurangi_stok(ID_Barang, Jumlah)`
  - Decrease item stock by the specified amount.
- `tambahkan_stok(ID_Barang, Jumlah)`
  - Increase item stock by the specified amount.
- `insert_data(Nama, Harga, Stok, Kategori)`
  - Insert a new item.
- `load_data()`
  - Load all item data.

---

## 8. Travel_Log

**Input:**
- ID_Lokasi
- ID_Orang
- Waktu_Keberangkatan
- Waktu_Kedatangan
- ID_Travel

**Output:**
- ID_Travel
- ID_Lokasi
- ID_Orang
- Waktu_Keberangkatan
- Waktu_Kedatangan

**Functions:**
- `insert_data(ID_Lokasi, ID_Orang, Waktu_Keberangkatan, Waktu_Kedatangan=None)`
  - Insert a new travel record. Waktu_Kedatangan is optional.
- `update_data(ID_Travel, ID_Lokasi, ID_Orang, Waktu_Keberangkatan, Waktu_Kedatangan=None)`
  - Update travel record based on ID_Travel.
- `delete_data(ID_Travel)`
  - Delete travel record based on ID_Travel.
- `load_data()`
  - Load all travel records.

---

## Summary

| No. | Entity | Database | Main Operations |
|---|---|---|---|
| 1 | Travel_Log_Komentar_Pengemudi | MySQL + MongoDB | Search |
| 2 | Tipe | MySQL | CRUD |
| 3 | Sertifikat | MySQL | CRUD |
| 4 | Lokasi | MySQL | CRUD |
| 5 | Orang | MySQL | CRUD |
| 6 | Komentar | MongoDB | CRUD + Find Rating |
| 7 | Barang | MongoDB | CRUD + Stock Management |
| 8 | Travel_Log | MySQL | CRUD |


---

# Login demo UAS SBD

1. Database yang sudah ada tidak perlu dibuat atau diisi ulang. Untuk database kosong, buat `db_sertifikat_perjalanan`, pilih database tersebut, jalankan DDL.sql lalu mock_data_mysql.sql sekali saja. Import JSON ke collection sesuai nama file pada database MongoDB `db_sertifikat_perjalanan_mongo`.
2. Login MySQL sebagai root, jalankan setup_user.sql. Akun user harus khusus demo. Jika sebelumnya memiliki role, cabut role tersebut juga atau gunakan akun baru; REVOKE ALL tidak mencabut role. Periksa SHOW GRANTS.
3. User: `user#2027`. Admin: password root yang sebenarnya. Jika ingin `admin#2027`, jalankan perintah ALTER USER root yang dikomentari pada setup_user.sql secara terpisah sebagai root. Jangan mengganti root tanpa mempertimbangkan aplikasi lain.
4. Jalankan `python Service.Revisi.py` dari folder ini. Pilih user atau admin, masukkan password. MySQL melakukan autentikasi langsung.
5. User dapat melihat semua halaman dan memakai Search/Cari Rating. Tombol penulisan tetap terlihat, tetapi memunculkan popup penolakan sebelum input diproses. Admin dapat memakai semua fitur yang sudah ada. Tutup aplikasi untuk mengganti akun.

MongoDB: konfigurasi koneksi lokal asli dipertahankan. Pembatasan user MongoDB dilakukan pada aplikasi dan method CRUD, bukan autentikasi server MongoDB. Akses MongoDB dari luar aplikasi tidak dibatasi oleh GRANT MySQL. User tidak membuat collection saat login.

Data mock tidak dimasukkan otomatis. File yang disertakan hanya untuk instalasi baru; jangan impor ulang jika data sudah ada. Halaman muatan_perjalanan tetap belum tersedia sebagaimana versi sebelumnya.
