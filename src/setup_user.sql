-- Jalankan sebagai root setelah database dan tabel tersedia.
-- Gunakan akun user@localhost khusus demo, bukan akun yang dipakai proyek lain.
CREATE USER IF NOT EXISTS 'user'@'localhost' IDENTIFIED BY 'user#2027';
ALTER USER 'user'@'localhost' IDENTIFIED BY 'user#2027';
REVOKE ALL PRIVILEGES, GRANT OPTION FROM 'user'@'localhost';
GRANT SELECT ON `db_sertifikat_perjalanan`.* TO 'user'@'localhost';
SHOW GRANTS FOR 'user'@'localhost';

-- OPSIONAL: jalankan baris berikut secara terpisah jika ingin password root admin#2027.
-- Perubahan password root juga memengaruhi aplikasi lain yang menggunakan root.
-- ALTER USER 'root'@'localhost' IDENTIFIED BY 'admin#2027';
