USE pantau_pangan;

CREATE TABLE IF NOT EXISTS proses_data (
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

CREATE TABLE IF NOT EXISTS hasil_analisis (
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
