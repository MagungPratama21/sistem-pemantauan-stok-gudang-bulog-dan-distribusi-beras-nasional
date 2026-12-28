CREATE DATABASE IF NOT EXISTS pantau_pangan CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE pantau_pangan;

CREATE TABLE wilayah (
  kode VARCHAR(13) NOT NULL PRIMARY KEY,
  nama VARCHAR(100) NOT NULL,
  tingkat ENUM('provinsi','kabupaten_kota','kecamatan','desa_kelurahan') NOT NULL,
  kode_induk VARCHAR(13) NULL,
  CONSTRAINT fk_wilayah_induk FOREIGN KEY (kode_induk) REFERENCES wilayah(kode),
  INDEX idx_wilayah_induk (kode_induk),
  INDEX idx_wilayah_tingkat_nama (tingkat, nama)
) ENGINE=InnoDB;

CREATE TABLE gudang (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  kode VARCHAR(30) NOT NULL UNIQUE,
  nama VARCHAR(150) NOT NULL,
  kode_wilayah VARCHAR(13) NOT NULL,
  kapasitas_ton DECIMAL(14,3) NOT NULL,
  status ENUM('aktif','pemeliharaan','nonaktif') NOT NULL DEFAULT 'aktif',
  dibuat_pada TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_gudang_wilayah FOREIGN KEY (kode_wilayah) REFERENCES wilayah(kode),
  INDEX idx_gudang_wilayah (kode_wilayah),
  CHECK (kapasitas_ton >= 0)
) ENGINE=InnoDB;

CREATE TABLE jenis_beras (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  nama VARCHAR(80) NOT NULL UNIQUE,
  keterangan VARCHAR(255) NULL
) ENGINE=InnoDB;

CREATE TABLE saldo_awal (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  gudang_id BIGINT UNSIGNED NOT NULL,
  jenis_beras_id BIGINT UNSIGNED NOT NULL,
  tanggal DATE NOT NULL,
  volume_ton DECIMAL(14,3) NOT NULL,
  CONSTRAINT fk_saldo_gudang FOREIGN KEY (gudang_id) REFERENCES gudang(id),
  CONSTRAINT fk_saldo_jenis FOREIGN KEY (jenis_beras_id) REFERENCES jenis_beras(id),
  UNIQUE KEY uq_saldo_per_hari (gudang_id, jenis_beras_id, tanggal),
  CHECK (volume_ton >= 0)
) ENGINE=InnoDB;

CREATE TABLE transaksi_logistik (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  kode_transaksi VARCHAR(40) NOT NULL UNIQUE,
  gudang_id BIGINT UNSIGNED NOT NULL,
  jenis_beras_id BIGINT UNSIGNED NOT NULL,
  jenis_transaksi ENUM('penerimaan','penyaluran','penyesuaian') NOT NULL,
  tanggal_waktu DATETIME NOT NULL,
  volume_ton DECIMAL(14,3) NOT NULL,
  kode_wilayah_tujuan VARCHAR(13) NULL,
  nomor_dokumen VARCHAR(80) NULL,
  keterangan VARCHAR(255) NULL,
  dibuat_pada TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_transaksi_gudang FOREIGN KEY (gudang_id) REFERENCES gudang(id),
  CONSTRAINT fk_transaksi_jenis FOREIGN KEY (jenis_beras_id) REFERENCES jenis_beras(id),
  CONSTRAINT fk_transaksi_tujuan FOREIGN KEY (kode_wilayah_tujuan) REFERENCES wilayah(kode),
  CHECK (volume_ton > 0),
  INDEX idx_transaksi_waktu (tanggal_waktu),
  INDEX idx_transaksi_gudang_waktu (gudang_id, tanggal_waktu),
  INDEX idx_transaksi_tujuan (kode_wilayah_tujuan, tanggal_waktu)
) ENGINE=InnoDB;

CREATE TABLE sumber_dataset (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  nama VARCHAR(180) NOT NULL,
  url VARCHAR(600) NOT NULL,
  pemilik VARCHAR(120) NOT NULL,
  frekuensi VARCHAR(40) NULL,
  terakhir_dimuat DATETIME NULL
) ENGINE=InnoDB;

CREATE TABLE harga_eceran (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  sumber_id BIGINT UNSIGNED NOT NULL,
  kode_wilayah VARCHAR(13) NOT NULL,
  jenis_beras_id BIGINT UNSIGNED NOT NULL,
  periode DATE NOT NULL,
  harga_rupiah_per_kg DECIMAL(12,2) NOT NULL,
  CONSTRAINT fk_harga_sumber FOREIGN KEY (sumber_id) REFERENCES sumber_dataset(id),
  CONSTRAINT fk_harga_wilayah FOREIGN KEY (kode_wilayah) REFERENCES wilayah(kode),
  CONSTRAINT fk_harga_jenis FOREIGN KEY (jenis_beras_id) REFERENCES jenis_beras(id),
  UNIQUE KEY uq_harga_periode (sumber_id, kode_wilayah, jenis_beras_id, periode),
  INDEX idx_harga_wilayah_periode (kode_wilayah, periode),
  CHECK (harga_rupiah_per_kg >= 0)
) ENGINE=InnoDB;

CREATE TABLE penyaluran_fdp (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  sumber_id BIGINT UNSIGNED NOT NULL,
  tahun SMALLINT UNSIGNED NOT NULL,
  bulan TINYINT UNSIGNED NOT NULL,
  komoditas VARCHAR(100) NOT NULL,
  lokasi_asal VARCHAR(180) NULL,
  provinsi_asal VARCHAR(100) NULL,
  lokasi_tujuan VARCHAR(180) NULL,
  provinsi_tujuan VARCHAR(100) NULL,
  volume DECIMAL(16,3) NOT NULL,
  satuan VARCHAR(20) NOT NULL,
  CONSTRAINT fk_fdp_sumber FOREIGN KEY (sumber_id) REFERENCES sumber_dataset(id),
  INDEX idx_fdp_periode (tahun, bulan),
  INDEX idx_fdp_tujuan (provinsi_tujuan, tahun, bulan),
  CHECK (bulan BETWEEN 1 AND 12),
  CHECK (volume >= 0)
) ENGINE=InnoDB;

CREATE TABLE proses_data (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  nama_proses VARCHAR(120) NOT NULL,
  sumber VARCHAR(80) NOT NULL,
  mulai_pada DATETIME NOT NULL,
  selesai_pada DATETIME NULL,
  jumlah_masuk BIGINT UNSIGNED NOT NULL DEFAULT 0,
  jumlah_berhasil BIGINT UNSIGNED NOT NULL DEFAULT 0,
  status ENUM('berjalan','selesai','gagal') NOT NULL DEFAULT 'berjalan',
  catatan VARCHAR(500) NULL,
  INDEX idx_proses_status_mulai (status, mulai_pada)
) ENGINE=InnoDB;

CREATE TABLE hasil_analisis (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  proses_id BIGINT UNSIGNED NOT NULL,
  jenis_analisis ENUM('agregasi_stok','stok_kritis','pola_distribusi','peramalan','klasterisasi') NOT NULL,
  gudang_id BIGINT UNSIGNED NULL,
  kode_wilayah VARCHAR(13) NULL,
  metrik VARCHAR(80) NOT NULL,
  nilai DECIMAL(18,4) NULL,
  satuan VARCHAR(30) NULL,
  periode_awal DATE NULL,
  periode_akhir DATE NULL,
  dibuat_pada TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_analisis_proses FOREIGN KEY (proses_id) REFERENCES proses_data(id),
  CONSTRAINT fk_analisis_gudang FOREIGN KEY (gudang_id) REFERENCES gudang(id),
  CONSTRAINT fk_analisis_wilayah FOREIGN KEY (kode_wilayah) REFERENCES wilayah(kode),
  INDEX idx_analisis_jenis_periode (jenis_analisis, periode_akhir),
  INDEX idx_analisis_gudang (gudang_id, metrik)
) ENGINE=InnoDB;

INSERT INTO sumber_dataset (nama, url, pemilik, frekuensi) VALUES
('Harga Eceran SP2KP Kemendag', 'https://datanonkom.pertanian.go.id/master/harga/kemendag/eceran?tab=kabkota&komoditas=0111001002&tahun=2026&bulan=12&kedalaman=provinsi&provinsi=32&dari=2024&sampai=2026&grup=', 'Kementerian Perdagangan melalui Satu Data Pertanian', 'Harian, agregat bulanan'),
('Volume Penyaluran Fasilitasi Distribusi Pangan Mei 2025', 'https://data.badanpangan.go.id/datasetpublications/y7d/fdp_mei_2025', 'Badan Pangan Nasional', 'Bulanan');

-- Stok dihitung dari saldo awal ditambah penerimaan dan penyesuaian,
-- lalu dikurangi penyaluran hingga tanggal yang diminta.
