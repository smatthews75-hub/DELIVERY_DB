-- db_sertifikat_perjalanan.Lokasi definition

CREATE TABLE `Lokasi` (
  `id_lokasi` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `nama_lokasi` varchar(120) NOT NULL,
  `alamat` varchar(255) NOT NULL,
  `kota` varchar(100) NOT NULL,
  PRIMARY KEY (`id_lokasi`),
  CONSTRAINT `chk_lokasi_nama_lokasi_not_empty` CHECK (char_length(trim(`nama_lokasi`)) > 0),
  CONSTRAINT `chk_lokasi_alamat_not_empty` CHECK (char_length(trim(`alamat`)) > 0),
  CONSTRAINT `chk_lokasi_kota_not_empty` CHECK (char_length(trim(`kota`)) > 0)
) ENGINE = InnoDB AUTO_INCREMENT = 8 DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_general_ci;
-- db_sertifikat_perjalanan.Orang definition

CREATE TABLE `Orang` (
  `id_orang` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `nama` varchar(100) NOT NULL,
  `nomor_telepon` varchar(25) NOT NULL,
  PRIMARY KEY (`id_orang`),
  CONSTRAINT `chk_orang_nama_not_empty` CHECK (char_length(trim(`nama`)) > 0),
  CONSTRAINT `chk_orang_nomor_telepon_not_empty` CHECK (char_length(trim(`nomor_telepon`)) > 0)
) ENGINE = InnoDB AUTO_INCREMENT = 18 DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_general_ci;
-- db_sertifikat_perjalanan.Tipe definition

CREATE TABLE `Tipe` (
  `id_tipe` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `nama_tipe` varchar(100) NOT NULL,
  PRIMARY KEY (`id_tipe`),
  UNIQUE KEY `nama_tipe` (`nama_tipe`),
  CONSTRAINT `chk_tipe_nama_tipe_not_empty` CHECK (char_length(trim(`nama_tipe`)) > 0)
) ENGINE = InnoDB AUTO_INCREMENT = 6 DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_general_ci;
-- db_sertifikat_perjalanan.Sertifikat definition

CREATE TABLE `Sertifikat` (
  `id_sertifikat` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `id_orang` int(10) unsigned NOT NULL,
  `id_tipe` int(10) unsigned NOT NULL,
  `tanggal_terbit` date NOT NULL,
  PRIMARY KEY (`id_sertifikat`),
  UNIQUE KEY `id_orang` (`id_orang`),
  KEY `fk_sertifikat_tipe` (`id_tipe`),
  CONSTRAINT `fk_sertifikat_orang` FOREIGN KEY (`id_orang`) REFERENCES `Orang` (`id_orang`) ON
UPDATE
    CASCADE,
    CONSTRAINT `fk_sertifikat_tipe` FOREIGN KEY (`id_tipe`) REFERENCES `Tipe` (`id_tipe`) ON
    UPDATE
        CASCADE
) ENGINE = InnoDB AUTO_INCREMENT = 14 DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_general_ci;
-- db_sertifikat_perjalanan.Travel_Log definition

CREATE TABLE `Travel_Log` (
  `id_travel` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `id_orang` int(10) unsigned NOT NULL,
  `id_lokasi` int(10) unsigned NOT NULL,
  `waktu_keberangkatan` datetime NOT NULL,
  `waktu_kedatangan` datetime DEFAULT NULL,
  PRIMARY KEY (`id_travel`),
  KEY `fk_travel_orang` (`id_orang`),
  KEY `fk_travel_lokasi` (`id_lokasi`),
  CONSTRAINT `fk_travel_lokasi` FOREIGN KEY (`id_lokasi`) REFERENCES `Lokasi` (`id_lokasi`) ON
UPDATE
    CASCADE,
    CONSTRAINT `fk_travel_orang` FOREIGN KEY (`id_orang`) REFERENCES `Orang` (`id_orang`) ON
    UPDATE
        CASCADE,
        CONSTRAINT `chk_waktu_perjalanan` CHECK (`waktu_kedatangan` is null
            or `waktu_keberangkatan` < `waktu_kedatangan`)
) ENGINE = InnoDB AUTO_INCREMENT = 16 DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_general_ci;
