-- Mock data fiktif untuk demo UAS SBD Jimmy.
-- Jalankan DDL.sql terlebih dahulu pada database demo yang kosong.
-- ID eksplisit menjaga referensi dengan file JSON MongoDB.
-- Tidak menghapus atau menimpa data lama. Jalankan satu kali saja.
USE `db_sertifikat_perjalanan`;

START TRANSACTION;

INSERT INTO `Tipe` (`id_tipe`, `nama_tipe`) VALUES
    (1, 'Sertifikat Mobil'),
    (2, 'Sertifikat Truk'),
    (3, 'Sertifikat Motor'),
    (4, 'Sertifikat Bus'),
    (5, 'Sertifikat Pickup'),
    (6, 'Sertifikat Minibus');

INSERT INTO `Lokasi` (`id_lokasi`, `nama_lokasi`, `alamat`, `kota`) VALUES
    (1, 'Gudang Utama Jakarta', 'Jl. Demo Logistik 01', 'Jakarta'),
    (2, 'Pusat Distribusi Bekasi', 'Jl. Demo Logistik 02', 'Bekasi'),
    (3, 'Gudang Tangerang', 'Jl. Demo Logistik 03', 'Tangerang'),
    (4, 'Terminal Kargo Bandung', 'Jl. Demo Logistik 04', 'Bandung'),
    (5, 'Gudang Semarang', 'Jl. Demo Logistik 05', 'Semarang'),
    (6, 'Pusat Distribusi Surabaya', 'Jl. Demo Logistik 06', 'Surabaya'),
    (7, 'Gudang Bogor', 'Jl. Demo Logistik 07', 'Bogor'),
    (8, 'Terminal Kargo Depok', 'Jl. Demo Logistik 08', 'Depok'),
    (9, 'Gudang Cirebon', 'Jl. Demo Logistik 09', 'Cirebon'),
    (10, 'Gudang Solo', 'Jl. Demo Logistik 10', 'Surakarta');

INSERT INTO `Orang` (`id_orang`, `nama`, `nomor_telepon`) VALUES
    (1, 'Andi Pratama', '080000000001'),
    (2, 'Budi Santoso', '080000000002'),
    (3, 'Citra Lestari', '080000000003'),
    (4, 'Dewi Anggraini', '080000000004'),
    (5, 'Eko Saputra', '080000000005'),
    (6, 'Fajar Nugroho', '080000000006'),
    (7, 'Gita Maharani', '080000000007'),
    (8, 'Hadi Wijaya', '080000000008'),
    (9, 'Indra Permana', '080000000009'),
    (10, 'Joko Setiawan', '080000000010'),
    (11, 'Kartika Sari', '080000000011'),
    (12, 'Lukman Hakim', '080000000012'),
    (13, 'Maya Putri', '080000000013'),
    (14, 'Nanda Ramadhan', '080000000014'),
    (15, 'Oki Firmansyah', '080000000015'),
    (16, 'Putri Amelia', '080000000016'),
    (17, 'Rizky Maulana', '080000000017'),
    (18, 'Sinta Wulandari', '080000000018'),
    (19, 'Taufik Hidayat', '080000000019'),
    (20, 'Vina Oktavia', '080000000020');

INSERT INTO `Sertifikat` (`id_sertifikat`, `id_orang`, `id_tipe`, `tanggal_terbit`) VALUES
    (1, 1, 1, '2026-01-05'),
    (2, 2, 2, '2026-01-17'),
    (3, 3, 3, '2026-01-29'),
    (4, 4, 4, '2026-02-10'),
    (5, 5, 5, '2026-02-22'),
    (6, 6, 1, '2026-03-06'),
    (7, 7, 2, '2026-03-18'),
    (8, 8, 3, '2026-03-30'),
    (9, 9, 4, '2026-04-11'),
    (10, 10, 5, '2026-04-23'),
    (11, 11, 1, '2026-05-05'),
    (12, 12, 2, '2026-05-17'),
    (13, 13, 3, '2026-05-29'),
    (14, 14, 4, '2026-06-10'),
    (15, 15, 5, '2026-06-22'),
    (16, 16, 1, '2026-07-04'),
    (17, 17, 2, '2026-07-16'),
    (18, 18, 3, '2026-07-28');

INSERT INTO `Travel_Log` (`id_travel`, `id_orang`, `id_lokasi`, `waktu_keberangkatan`, `waktu_kedatangan`) VALUES
    (1, 1, 1, '2026-11-04 08:15:00', '2026-11-04 10:30:00'),
    (2, 2, 2, '2026-11-05 09:30:00', '2026-11-05 13:00:00'),
    (3, 3, 4, '2026-11-06 10:00:00', '2026-11-06 15:45:00'),
    (4, 4, 3, '2026-11-07 11:15:00', '2026-11-07 15:15:00'),
    (5, 5, 5, '2026-11-08 07:30:00', '2026-11-08 08:45:00'),
    (6, 6, 6, '2026-11-09 08:00:00', '2026-11-09 10:30:00'),
    (7, 7, 7, '2026-11-10 09:15:00', '2026-11-10 13:00:00'),
    (8, 8, 8, '2026-11-11 10:30:00', '2026-11-11 14:30:00'),
    (9, 9, 9, '2026-11-12 11:00:00', '2026-11-12 16:15:00'),
    (10, 10, 10, '2026-11-13 07:15:00', '2026-11-13 08:45:00'),
    (11, 11, 2, '2026-11-14 08:30:00', '2026-11-14 12:15:00'),
    (12, 12, 3, '2026-11-15 09:00:00', '2026-11-15 13:00:00'),
    (13, 13, 4, '2026-11-16 10:15:00', '2026-11-16 15:30:00'),
    (14, 14, 5, '2026-11-17 11:30:00', '2026-11-17 13:00:00'),
    (15, 15, 6, '2026-11-18 07:00:00', '2026-11-18 09:45:00'),
    (16, 16, 7, '2026-11-19 08:15:00', '2026-11-19 11:15:00'),
    (17, 17, 8, '2026-11-20 09:30:00', '2026-11-20 13:45:00'),
    (18, 18, 9, '2026-11-21 10:00:00', '2026-11-21 15:30:00'),
    (19, 1, 1, '2026-11-22 11:15:00', '2026-11-22 14:00:00'),
    (20, 2, 2, '2026-11-23 07:30:00', '2026-11-23 10:30:00'),
    (21, 3, 4, '2026-11-24 08:00:00', '2026-11-24 13:15:00'),
    (22, 1, 3, '2026-11-25 09:15:00', '2026-11-25 13:45:00'),
    (23, 5, 5, '2026-11-26 10:30:00', '2026-11-26 12:15:00'),
    (24, 6, 6, '2026-11-27 11:00:00', '2026-11-27 13:00:00'),
    (25, 7, 1, '2026-11-28 07:15:00', '2026-11-28 09:30:00'),
    (26, 8, 8, '2026-11-29 08:30:00', '2026-11-29 13:00:00'),
    (27, 9, 9, '2026-11-30 09:00:00', '2026-11-30 14:45:00'),
    (28, 10, 10, '2026-12-01 10:15:00', NULL),
    (29, 11, 2, '2026-12-02 11:30:00', NULL),
    (30, 12, 3, '2026-12-03 07:00:00', NULL);

COMMIT;
