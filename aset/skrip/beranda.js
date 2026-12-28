const namaHalaman = {
  beranda: 'Beranda',
  laporan: 'Laporan',
  gudang: 'Data Gudang',
  distribusi: 'Distribusi',
  analisa: 'Analisa'
};

const isi = document.querySelector('#content');
let timerKerangka;
let timerPesan;

// Amankan teks sebelum ditampilkan.
function aman(nilai) {
  return String(nilai ?? '').replace(/[&<>"']/g, karakter => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  })[karakter]);
}

// Format angka Indonesia.
function angka(nilai, desimal = 0) {
  if (nilai === null || nilai === undefined) return 'Belum ada data';
  return Number(nilai).toLocaleString('id-ID', {
    minimumFractionDigits: desimal,
    maximumFractionDigits: desimal
  });
}

// Format tanggal tabel.
function tanggal(nilai) {
  if (!nilai) return '-';
  return new Date(String(nilai).replace(' ', 'T')).toLocaleDateString('id-ID', {
    day: '2-digit', month: 'short', year: 'numeric'
  });
}

// Ambil data dari PHP.
async function ambil(aksi) {
  const respons = await fetch(`layanan.php?aksi=${encodeURIComponent(aksi)}`);
  const hasil = await respons.json();
  if (!respons.ok) throw new Error(hasil.pesan || 'Data gagal dimuat.');
  return hasil;
}

// Buat tombol halaman.
function tombol(label, atribut = '') {
  return `<button class="button ${atribut ? 'primary' : ''}" ${atribut}>${label}</button>`;
}

// Tampilkan judul halaman.
function judul(teks, aksi = '') {
  return `<header class="page-title"><h1>${teks}</h1><div class="actions">${aksi}</div></header>`;
}

// Tampilkan angka ringkas.
function kartu(label, nilai, satuan = '') {
  const teks = nilai === null ? 'Belum ada data' : `${angka(nilai)}${satuan ? ` <small>${satuan}</small>` : ''}`;
  return `<article class="card"><div class="metric-label">${label}</div><div class="metric-value ${nilai === null ? 'empty' : ''}">${teks}</div></article>`;
}

// Tampilkan keadaan kosong.
function kosong(teks, jenis = '') {
  return `<div class="empty-panel"><strong>${teks}</strong>${jenis ? tombol('Tambah data', `data-modal="${jenis}"`) : ''}</div>`;
}

// Susun tabel data.
function tabel(kolom, baris, pesan = 'Belum ada data', tambah = '') {
  if (!baris.length) return kosong(pesan, tambah);
  return `<div class="table-scroll"><table class="table"><thead><tr>${kolom.map(x => `<th>${x}</th>`).join('')}</tr></thead><tbody>${baris.join('')}</tbody></table></div>`;
}

// Gambar tren bulanan.
function gambarTren(baris) {
  const svg = document.querySelector('#grafikTren');
  if (!svg) return;
  if (!baris.length) {
    svg.closest('.chart').innerHTML = kosong('Belum ada transaksi', 'transaksi');
    return;
  }
  const lebar = 680, tinggi = 170, kiri = 36, kanan = 8, atas = 9, bawah = 25;
  const lebarPlot = lebar - kiri - kanan, tinggiPlot = tinggi - atas - bawah;
  const maks = Math.max(1, ...baris.flatMap(x => [Number(x.masuk), Number(x.keluar)]));
  const titik = kunci => baris.map((x, i) => {
    const xPos = kiri + i * lebarPlot / Math.max(1, baris.length - 1);
    const yPos = atas + tinggiPlot - Number(x[kunci]) / maks * tinggiPlot;
    return `${xPos},${yPos}`;
  }).join(' ');
  const garis = [0, .25, .5, .75, 1].map(bagian => {
    const y = atas + tinggiPlot - bagian * tinggiPlot;
    return `<line class="chart-gridline" x1="${kiri}" y1="${y}" x2="${lebar - kanan}" y2="${y}"/><text class="chart-tick" x="0" y="${y + 3}">${angka(maks * bagian)}</text>`;
  }).join('');
  const label = baris.map((x, i) => {
    if (i % Math.ceil(baris.length / 6) !== 0 && i !== baris.length - 1) return '';
    return `<text class="chart-tick" text-anchor="middle" x="${kiri + i * lebarPlot / Math.max(1, baris.length - 1)}" y="${tinggi - 3}">${aman(x.label)}</text>`;
  }).join('');
  svg.innerHTML = `${garis}<polyline class="chart-in" points="${titik('masuk')}"/><polyline class="chart-out" points="${titik('keluar')}"/>${label}`;
}

// Hitung persentase kapasitas.
function lingkaran(terisi, kapasitas) {
  const keliling = 251.2;
  if (terisi === null || !kapasitas) {
    return `<div class="donut-area"><div class="donut"><svg viewBox="0 0 100 100" aria-hidden="true"><circle class="track" cx="50" cy="50" r="40"/></svg><div class="donut-center"><strong>-</strong><span>Belum ada data</span></div></div></div>`;
  }
  const persen = Math.min(100, Number(terisi) / Number(kapasitas) * 100);
  return `<div class="donut-area"><div class="donut"><svg viewBox="0 0 100 100" aria-hidden="true"><circle class="track" cx="50" cy="50" r="40"/><circle class="value" cx="50" cy="50" r="40" style="stroke-dashoffset:${keliling * (1 - persen / 100)}"/></svg><div class="donut-center"><strong>${persen.toFixed(1).replace('.', ',')}%</strong><span>terpakai</span></div></div><div class="legend"><div class="legend-line"><span>Stok</span><b>${angka(terisi, 1)} ton</b></div><div class="legend-line"><span>Kapasitas</span><b>${angka(kapasitas, 1)} ton</b></div><div class="legend-line"><span>Tersedia</span><b>${angka(Math.max(0, kapasitas - terisi), 1)} ton</b></div></div></div>`;
}

// Susun sebaran provinsi.
function sebaranProvinsi(baris) {
  if (!baris.length) return kosong('Belum ada sebaran stok');
  const terbesar = Math.max(...baris.map(x => Number(x.stok_ton)));
  return `<div class="region-bars">${baris.map(x => `<div class="region-bar-row"><span>${aman(x.provinsi)}</span><div class="bar-track"><div class="bar-fill" style="width:${terbesar ? Math.max(2, Number(x.stok_ton) / terbesar * 100) : 0}%"></div></div><b>${angka(x.stok_ton, 3)} ton</b></div>`).join('')}</div>`;
}

// Muat ringkasan utama.
async function muatBeranda() {
  const d = (await ambil('ringkasan')).data;
  const aksi = `${tombol('Tambah stok awal', 'data-modal="saldo"')}${tombol('Tambah transaksi', 'data-modal="transaksi"')}`;
  isi.innerHTML = judul('Pemantauan stok', aksi) +
    `<div class="cards">${kartu('Stok tercatat', d.stok_ton, 'ton')}${kartu('Penerimaan bulan ini', d.penerimaan_bulan_ini, 'ton')}${kartu('Penyaluran bulan ini', d.penyaluran_bulan_ini, 'ton')}${kartu('Gudang aktif', d.gudang_aktif, 'lokasi')}</div>` +
    `<div class="layout-two"><section class="panel"><div class="panel-head"><h2>Tren penerimaan dan penyaluran</h2></div><div class="chart"><svg id="grafikTren" role="img" aria-label="Tren transaksi"></svg></div></section><section class="panel"><div class="panel-head"><h2>Kapasitas gudang</h2></div>${lingkaran(d.stok_ton, d.kapasitas_ton)}</section></div>` +
    `<section class="panel section"><div class="panel-head"><h2>Sebaran stok per provinsi</h2></div>${sebaranProvinsi(d.sebaran || [])}</section>` +
    `<section class="panel"><div class="panel-head"><h2>Transaksi terbaru</h2><button class="button" data-goto="distribusi">Buka distribusi</button></div>${tabel(['Tanggal','Gudang','Wilayah','Jenis beras','Transaksi','Volume'], (d.transaksi || []).map(x => `<tr><td>${tanggal(x.tanggal_waktu)}</td><td class="strong">${aman(x.gudang)}</td><td>${aman(x.wilayah)}</td><td>${aman(x.jenis_beras)}</td><td>${aman(x.jenis_transaksi)}</td><td>${angka(x.volume_ton, 3)} ton</td></tr>`), 'Belum ada transaksi', 'transaksi')}</section>`;
  gambarTren(d.tren || []);
}

// Muat gudang dan saldo.
async function muatGudang() {
  const [gd, sd] = await Promise.all([ambil('gudang'), ambil('saldo')]);
  const aksi = `${tombol('Tambah stok awal', 'data-modal="saldo"')}${tombol('Tambah gudang', 'data-modal="gudang"')}`;
  const gudang = gd.data || [], saldo = sd.data || [];
  const barisGudang = gudang.map(x => `<tr><td>${aman(x.kode)}</td><td class="strong">${aman(x.nama)}</td><td>${aman(x.provinsi)}</td><td>${aman(x.kabupaten)}</td><td>${aman(x.kecamatan)}</td><td>${aman(x.desa)}</td><td>${angka(x.stok, 3)} ton</td><td>${angka(x.kapasitas_ton, 3)} ton</td><td><span class="status ${x.status === 'aktif' ? '' : 'warn'}">${aman(x.status)}</span></td><td class="table-actions"><button class="button" data-ubah="gudang" data-id="${x.id}">Ubah</button><button class="button" data-hapus="gudang" data-id="${x.id}">Hapus</button></td></tr>`);
  const barisSaldo = saldo.map(x => `<tr><td class="strong">${aman(x.gudang)}</td><td>${aman(x.jenis_beras)}</td><td>${tanggal(x.tanggal)}</td><td>${angka(x.volume_ton, 3)} ton</td><td class="table-actions"><button class="button" data-ubah="saldo" data-id="${x.id}">Ubah</button><button class="button" data-hapus="saldo" data-id="${x.id}">Hapus</button></td></tr>`);
  isi.innerHTML = judul('Data Gudang', aksi) +
    `<section class="panel section"><div class="panel-head"><h2>Gudang</h2></div>${tabel(['Kode','Nama gudang','Provinsi','Kabupaten/kota','Kecamatan','Desa/kelurahan','Stok','Kapasitas','Status','Aksi'], barisGudang, 'Belum ada gudang', 'gudang')}</section>` +
    `<section class="panel"><div class="panel-head"><h2>Saldo awal</h2></div>${tabel(['Gudang','Jenis beras','Tanggal','Volume','Aksi'], barisSaldo, 'Belum ada saldo awal', 'saldo')}</section>`;
}

// Muat transaksi distribusi.
async function muatDistribusi() {
  const d = (await ambil('transaksi')).data || [];
  isi.innerHTML = judul('Distribusi', tombol('Tambah transaksi', 'data-modal="transaksi"')) +
    `<section class="panel"><div class="panel-head"><h2>Riwayat transaksi</h2></div>${tabel(['Nomor dokumen','Tanggal','Gudang','Wilayah asal','Tujuan','Jenis beras','Jenis transaksi','Volume','Aksi'], d.map(x => `<tr><td>${aman(x.nomor_dokumen || x.kode_transaksi)}</td><td>${tanggal(x.tanggal_waktu)}</td><td class="strong">${aman(x.gudang)}</td><td>${aman(x.wilayah)}</td><td>${aman(x.tujuan || '-')}</td><td>${aman(x.jenis_beras)}</td><td>${aman(x.jenis_transaksi)}</td><td>${angka(x.volume_ton, 3)} ton</td><td class="table-actions"><button class="button" data-ubah="transaksi" data-id="${x.id}">Ubah</button><button class="button" data-hapus="transaksi" data-id="${x.id}">Hapus</button></td></tr>`), 'Belum ada transaksi', 'transaksi')}</section>`;
}

// Muat laporan tersimpan.
async function muatLaporan() {
  const [td, gd] = await Promise.all([ambil('transaksi'), ambil('gudang')]);
  const data = td.data || [], gudang = gd.data || [];
  isi.innerHTML = judul('Laporan', tombol('Unduh CSV', 'id="unduhCsv"')) +
    `<div class="cards">${kartu('Total transaksi', data.length, 'catatan')}${kartu('Penerimaan', data.filter(x => x.jenis_transaksi === 'penerimaan').reduce((a, x) => a + Number(x.volume_ton), 0), 'ton')}${kartu('Penyaluran', data.filter(x => x.jenis_transaksi === 'penyaluran').reduce((a, x) => a + Number(x.volume_ton), 0), 'ton')}${kartu('Gudang tercatat', gudang.length, 'lokasi')}</div>` +
    `<section class="panel"><div class="panel-head"><h2>Rincian transaksi</h2></div>${tabel(['Nomor dokumen','Tanggal','Gudang','Wilayah','Jenis beras','Transaksi','Volume'], data.map(x => `<tr><td>${aman(x.nomor_dokumen || x.kode_transaksi)}</td><td>${tanggal(x.tanggal_waktu)}</td><td>${aman(x.gudang)}</td><td>${aman(x.wilayah)}</td><td>${aman(x.jenis_beras)}</td><td>${aman(x.jenis_transaksi)}</td><td>${angka(x.volume_ton, 3)} ton</td></tr>`))}</section>`;
  document.querySelector('#unduhCsv')?.addEventListener('click', () => unduhCsv(data));
}

// Muat indikator analisis.
async function muatAnalisa() {
  const [rd, gd, ad] = await Promise.all([ambil('ringkasan'), ambil('gudang'), ambil('analisa')]);
  const d = rd.data, gudang = gd.data || [], hasil = ad.data || [];
  const kritis = gudang.filter(x => Number(x.kapasitas_ton) > 0 && Number(x.stok) / Number(x.kapasitas_ton) < .2);
  const baris = kritis.map(x => `<tr><td class="strong">${aman(x.nama)}</td><td>${aman(x.provinsi)}</td><td>${angka(x.stok, 3)} ton</td><td>${angka(x.kapasitas_ton, 3)} ton</td><td><span class="status warn">Stok rendah</span></td></tr>`);
  isi.innerHTML = judul('Analisa') +
    `<div class="cards">${kartu('Stok tercatat', d.stok_ton, 'ton')}${kartu('Penerimaan bulan ini', d.penerimaan_bulan_ini, 'ton')}${kartu('Penyaluran bulan ini', d.penyaluran_bulan_ini, 'ton')}${kartu('Gudang perlu perhatian', kritis.length, 'lokasi')}</div>` +
    `<section class="panel section"><div class="panel-head"><h2>Peringatan stok rendah</h2></div>${tabel(['Gudang','Provinsi','Stok','Kapasitas','Kondisi'], baris, 'Belum ada peringatan')}</section>` +
    `<section class="panel section"><div class="panel-head"><h2>Cakupan stok</h2></div>${d.stok_ton !== null && Number(d.penyaluran_bulan_ini) > 0 ? `<div class="empty-panel"><strong>${angka(d.stok_ton / (d.penyaluran_bulan_ini / 30), 1)} hari</strong></div>` : kosong('Belum dapat dihitung')}</section>` +
    (hasil.length ? `<section class="panel"><div class="panel-head"><h2>Hasil analisis tersimpan</h2></div>${tabel(['Jenis','Metrik','Nilai','Gudang/wilayah','Periode'], hasil.map(x => `<tr><td>${aman(x.jenis_analisis)}</td><td>${aman(x.metrik)}</td><td>${angka(x.nilai, 2)} ${aman(x.satuan || '')}</td><td>${aman(x.gudang || x.wilayah || '-')}</td><td>${tanggal(x.periode_awal)} - ${tanggal(x.periode_akhir)}</td></tr>`))}</section>` : '');
}

const halaman = { beranda: muatBeranda, laporan: muatLaporan, gudang: muatGudang, distribusi: muatDistribusi, analisa: muatAnalisa };

// Ganti halaman tanpa jeda.
async function bukaHalaman(nama) {
  const tujuan = halaman[nama] ? nama : 'beranda';
  clearTimeout(timerKerangka);
  document.querySelectorAll('.nav-link').forEach(link => {
    const aktif = link.dataset.page === tujuan;
    link.classList.toggle('active', aktif);
    if (aktif) link.setAttribute('aria-current', 'page');
    else link.removeAttribute('aria-current');
  });
  history.replaceState(null, '', `#${tujuan}`);
  isi.style.animation = 'none';
  void isi.offsetWidth;
  isi.style.animation = '';
  try {
    await halaman[tujuan]();
  } catch {
    isi.innerHTML = judul(namaHalaman[tujuan]) + '<div class="alert">Basis data belum siap.</div>';
  }
}

// Tampilkan pesan singkat.
function pesan(teks) {
  const bidang = document.querySelector('#toast');
  bidang.textContent = teks;
  bidang.classList.add('show');
  clearTimeout(timerPesan);
  timerPesan = setTimeout(() => bidang.classList.remove('show'), 2600);
}

// Unduh transaksi tersimpan.
function unduhCsv(baris) {
  if (!baris.length) return pesan('Belum ada data.');
  const kepala = ['Nomor dokumen','Tanggal','Gudang','Wilayah','Tujuan','Jenis beras','Transaksi','Volume ton'];
  const nilai = baris.map(x => [x.nomor_dokumen || x.kode_transaksi, x.tanggal_waktu, x.gudang, x.wilayah, x.tujuan || '', x.jenis_beras, x.jenis_transaksi, x.volume_ton]);
  const isiCsv = [kepala, ...nilai].map(b => b.map(x => `"${String(x ?? '').replace(/"/g, '""')}"`).join(',')).join('\r\n');
  const tautan = document.createElement('a');
  tautan.href = URL.createObjectURL(new Blob(['\ufeff' + isiCsv], { type: 'text/csv;charset=utf-8' }));
  tautan.download = 'laporan-transaksi.csv';
  tautan.click();
  setTimeout(() => URL.revokeObjectURL(tautan.href), 1000);
}

// Siapkan pilihan lokasi.
function kolomWilayah(wajib, namaBidang = 'kode_wilayah') {
  const isiSelect = [
    ['provinsi', 'provinsi'], ['kabupaten_kota', 'kabupaten/kota'],
    ['kecamatan', 'kecamatan'], ['desa_kelurahan', 'desa/kelurahan']
  ];
  return `<div class="field full"><label>Wilayah</label><div class="form-grid region-chain">${isiSelect.map(([tingkat, label], i) => `<select class="region-select" data-level="${tingkat}" ${i ? 'disabled' : ''} ${wajib ? 'required' : ''}><option value="">Pilih ${label}</option></select>`).join('')}<input type="hidden" name="${namaBidang}" class="region-code"></div></div>`;
}

// Isi pilihan wilayah berjenjang.
async function pasangWilayah(wadah, kodeAwal = '', wajib = false) {
  const pilih = [...wadah.querySelectorAll('.region-select')];
  const kode = wadah.querySelector('.region-code');
  const ambilAnak = async induk => {
    const alamat = induk ? `layanan.php?aksi=wilayah&induk=${encodeURIComponent(induk)}` : 'layanan.php?aksi=wilayah';
    const hasil = await fetch(alamat);
    if (!hasil.ok) throw new Error('Wilayah gagal dimuat.');
    return (await hasil.json()).data || [];
  };
  const isiPilihan = async (indeks, induk, terpilih = '') => {
    const data = await ambilAnak(induk);
    const label = ['provinsi', 'kabupaten/kota', 'kecamatan', 'desa/kelurahan'][indeks];
    pilih[indeks].innerHTML = `<option value="">Pilih ${label}</option>` + data.map(x => `<option value="${aman(x.kode)}">${aman(x.nama)}</option>`).join('');
    pilih[indeks].disabled = false;
    pilih[indeks].value = terpilih;
  };
  try {
    const bagianKode = kodeAwal ? kodeAwal.split('.') : [];
    await isiPilihan(0, '', bagianKode[0] || '');
    for (let i = 1; i < bagianKode.length; i++) await isiPilihan(i, bagianKode.slice(0, i).join('.'), bagianKode[i]);
    kode.value = kodeAwal;
  } catch {
    pesan('Daftar wilayah gagal dimuat.');
  }
  pilih.forEach((select, indeks) => select.addEventListener('change', async () => {
    for (let i = indeks + 1; i < pilih.length; i++) {
      pilih[i].innerHTML = `<option value="">Pilih ${['provinsi', 'kabupaten/kota', 'kecamatan', 'desa/kelurahan'][i]}</option>`;
      pilih[i].disabled = true;
    }
    kode.value = select.value;
    if (indeks < pilih.length - 1 && select.value) {
      try {
        await isiPilihan(indeks + 1, pilih.slice(0, indeks + 1).map(x => x.value).join('.'));
      } catch {
        pesan('Daftar wilayah gagal dimuat.');
      }
    }
    const tujuanWajib = wajib || wadah.querySelector('[name="jenis_transaksi"]')?.value === 'penyaluran';
    pilih.forEach(x => x.required = tujuanWajib && !x.disabled);
  }));
}

// Isi pilihan gudang.
async function pasangGudang(wadah, terpilih = '') {
  const data = await ambil('pilihan');
  wadah.querySelectorAll('.pilihan-gudang').forEach(select => {
    select.innerHTML = '<option value="">Pilih gudang</option>' + data.gudang.map(x => `<option value="${x.id}" ${x.status !== 'aktif' && String(x.id) !== String(terpilih) ? 'disabled' : ''}>${aman(x.nama)}${x.status !== 'aktif' ? ` (${aman(x.status)})` : ''}</option>`).join('');
    select.value = terpilih ? String(terpilih) : '';
  });
}

// Tampilkan formulir CRUD.
async function bukaForm(jenis, rekaman = null) {
  const ubah = Boolean(rekaman);
  const aksi = `${ubah ? 'ubah' : 'tambah'}_${jenis}`;
  const judulForm = `${ubah ? 'Ubah' : 'Tambah'} ${{ gudang: 'gudang', saldo: 'saldo awal', transaksi: 'transaksi' }[jenis]}`;
  const gudangFields = `<div class="field"><label>Kode gudang</label><input name="kode" maxlength="30" required value="${aman(rekaman?.kode || '')}"></div><div class="field"><label>Nama gudang</label><input name="nama" maxlength="150" required value="${aman(rekaman?.nama || '')}"></div><div class="field"><label>Kapasitas (ton)</label><input name="kapasitas_ton" type="number" min="0.001" step="0.001" required value="${aman(rekaman?.kapasitas_ton || '')}"></div>${ubah ? `<div class="field"><label>Status</label><select name="status"><option value="aktif" ${rekaman.status === 'aktif' ? 'selected' : ''}>Aktif</option><option value="pemeliharaan" ${rekaman.status === 'pemeliharaan' ? 'selected' : ''}>Pemeliharaan</option><option value="nonaktif" ${rekaman.status === 'nonaktif' ? 'selected' : ''}>Nonaktif</option></select></div>` : ''}${kolomWilayah(true)}`;
  const saldoFields = `<div class="field"><label>Gudang</label><select name="gudang_id" class="pilihan-gudang" required><option value="">Pilih gudang</option></select></div><div class="field"><label>Jenis beras</label><input name="jenis_beras" maxlength="80" required value="${aman(rekaman?.jenis_beras || '')}"></div><div class="field"><label>Tanggal saldo awal</label><input name="tanggal" type="date" required value="${aman(rekaman?.tanggal || new Date().toISOString().slice(0, 10))}"></div><div class="field"><label>Stok (ton)</label><input name="volume_ton" type="number" min="0" step="0.001" required value="${aman(rekaman?.volume_ton ?? '')}"></div>`;
  const waktuLokal = new Date(Date.now() - new Date().getTimezoneOffset() * 60000).toISOString().slice(0, 16);
  const transaksiFields = `<div class="field"><label>Jenis transaksi</label><select name="jenis_transaksi" required>${['penerimaan', 'penyaluran', 'penyesuaian'].map(x => `<option value="${x}" ${rekaman?.jenis_transaksi === x ? 'selected' : ''}>${x[0].toUpperCase() + x.slice(1)}</option>`).join('')}</select></div><div class="field"><label>Gudang</label><select name="gudang_id" class="pilihan-gudang" required><option value="">Pilih gudang</option></select></div><div class="field"><label>Jenis beras</label><input name="jenis_beras" maxlength="80" required value="${aman(rekaman?.jenis_beras || '')}"></div><div class="field"><label>Volume (ton)</label><input name="volume_ton" type="number" min="0.001" step="0.001" required value="${aman(rekaman?.volume_ton ?? '')}"></div><div class="field"><label>Tanggal dan waktu</label><input name="tanggal_waktu" type="datetime-local" required value="${aman(String(rekaman?.tanggal_waktu || waktuLokal).replace(' ', 'T').slice(0, 16))}"></div><div class="field"><label>Nomor dokumen</label><input name="nomor_dokumen" maxlength="80" value="${aman(rekaman?.nomor_dokumen || '')}"></div>${kolomWilayah(false, 'kode_wilayah_tujuan')}<div class="field full"><label>Catatan</label><textarea name="keterangan" rows="2" maxlength="255">${aman(rekaman?.keterangan || '')}</textarea></div>`;
  const bidang = { gudang: gudangFields, saldo: saldoFields, transaksi: transaksiFields }[jenis];
  const latar = document.createElement('div');
  latar.className = 'modal-backdrop';
  latar.innerHTML = `<section class="modal" role="dialog" aria-modal="true" aria-labelledby="judulForm"><header class="modal-head"><h2 id="judulForm">${judulForm}</h2><button class="modal-close" type="button" aria-label="Tutup">Tutup</button></header><form class="modal-form" data-form="${jenis}"><input type="hidden" name="aksi" value="${aksi}">${ubah ? `<input type="hidden" name="id" value="${rekaman.id}">` : ''}<div class="form-grid">${bidang}</div><div class="modal-actions"><button class="button modal-close" type="button">Batal</button><button class="button primary" type="submit">Simpan</button></div></form></section>`;
  document.body.append(latar);
  latar.querySelectorAll('.modal-close').forEach(tombolTutup => tombolTutup.addEventListener('click', () => latar.remove()));
  latar.addEventListener('click', e => { if (e.target === latar) latar.remove(); });
  if (jenis !== 'gudang') await pasangGudang(latar, rekaman?.gudang_id);
  if (jenis === 'gudang') await pasangWilayah(latar, rekaman?.kode_wilayah || '', true);
  if (jenis === 'transaksi') await pasangWilayah(latar, rekaman?.kode_wilayah_tujuan || '', rekaman?.jenis_transaksi === 'penyaluran');
  const pilihanTipe = latar.querySelector('[name="jenis_transaksi"]');
  pilihanTipe?.addEventListener('change', () => {
    const wajib = pilihanTipe.value === 'penyaluran';
    latar.querySelectorAll('.region-select').forEach(select => select.required = wajib && !select.disabled);
  });
  latar.querySelector('input:not([type="hidden"]),select')?.focus();
}

// Ambil rekaman untuk ubah.
async function ubahRekaman(jenis, id) {
  const hasil = (await ambil(jenis)).data || [];
  const rekaman = hasil.find(x => Number(x.id) === Number(id));
  if (rekaman) await bukaForm(jenis, rekaman);
}

// Minta konfirmasi hapus.
function konfirmasiHapus(jenis, id) {
  const nama = { gudang: 'gudang', saldo: 'saldo awal', transaksi: 'transaksi' }[jenis];
  const latar = document.createElement('div');
  latar.className = 'modal-backdrop';
  latar.innerHTML = `<section class="modal modal-confirm" role="dialog" aria-modal="true"><header class="modal-head"><h2>Hapus ${nama}?</h2><button class="modal-close" type="button">Batal</button></header><div class="modal-actions"><button class="button modal-close" type="button">Batal</button><button class="button danger" type="button" data-konfirmasi>Hapus</button></div></section>`;
  document.body.append(latar);
  latar.querySelectorAll('.modal-close').forEach(tombolTutup => tombolTutup.addEventListener('click', () => latar.remove()));
  latar.querySelector('[data-konfirmasi]').addEventListener('click', async e => {
    const tombolHapus = e.currentTarget;
    tombolHapus.disabled = true;
    const data = new FormData();
    data.set('aksi', `hapus_${jenis}`);
    data.set('id', id);
    try {
      const hasil = await fetch('layanan.php', { method: 'POST', body: data });
      const isiJawaban = await hasil.json();
      if (!hasil.ok) throw new Error(isiJawaban.pesan || 'Data gagal dihapus.');
      latar.remove();
      pesan(isiJawaban.pesan);
      await bukaHalaman(jenis === 'gudang' || jenis === 'saldo' ? 'gudang' : 'distribusi');
    } catch (salah) {
      pesan(salah.message);
      tombolHapus.disabled = false;
    }
  });
}

// Simpan perubahan data.
async function simpanForm(form, peristiwa) {
  peristiwa.preventDefault();
  const tombolSimpan = form.querySelector('[type="submit"]');
  tombolSimpan.disabled = true;
  const data = new FormData(form);
  const jenis = form.dataset.form;
  if (jenis === 'gudang') data.set('kode_wilayah', form.querySelector('.region-code').value);
  if (jenis === 'transaksi' && form.querySelector('[name="jenis_transaksi"]').value !== 'penyaluran') data.set('kode_wilayah_tujuan', '');
  try {
    const respons = await fetch('layanan.php', { method: 'POST', body: data });
    const hasil = await respons.json();
    if (!respons.ok) throw new Error(hasil.pesan || 'Data gagal disimpan.');
    form.closest('.modal-backdrop').remove();
    pesan(hasil.pesan);
    await bukaHalaman(jenis === 'gudang' || jenis === 'saldo' ? 'gudang' : 'distribusi');
  } catch (salah) {
    pesan(salah.message);
    tombolSimpan.disabled = false;
  }
}

// Tangani interaksi halaman.
function pasangInteraksi() {
  document.querySelectorAll('.nav-link').forEach(link => link.addEventListener('click', e => {
    e.preventDefault();
    bukaHalaman(link.dataset.page);
  }));
  isi.addEventListener('click', async e => {
    const tambah = e.target.closest('[data-modal]');
    const pindah = e.target.closest('[data-goto]');
    const ubah = e.target.closest('[data-ubah]');
    const hapus = e.target.closest('[data-hapus]');
    if (tambah) await bukaForm(tambah.dataset.modal);
    if (pindah) await bukaHalaman(pindah.dataset.goto);
    if (ubah) await ubahRekaman(ubah.dataset.ubah, ubah.dataset.id);
    if (hapus) konfirmasiHapus(hapus.dataset.hapus, hapus.dataset.id);
  });
  document.addEventListener('submit', e => {
    const form = e.target.closest('[data-form]');
    if (form) simpanForm(form, e);
  });
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape') document.querySelector('.modal-backdrop')?.remove();
  });
}

pasangInteraksi();
document.querySelector('#toggleSidebar').addEventListener('click', () => {
  const ciut = document.body.classList.toggle('navigasi-ciut');
  localStorage.setItem('navigasi-ciut', ciut ? '1' : '0');
  document.querySelector('#toggleSidebar').setAttribute('aria-expanded', String(!ciut));
  document.querySelector('#toggleSidebar').setAttribute('aria-label', ciut ? 'Besarkan navigasi' : 'Kecilkan navigasi');
});
if (localStorage.getItem('navigasi-ciut') === '1') {
  document.body.classList.add('navigasi-ciut');
  document.querySelector('#toggleSidebar').setAttribute('aria-expanded', 'false');
  document.querySelector('#toggleSidebar').setAttribute('aria-label', 'Besarkan navigasi');
}

isi.innerHTML = '<div class="skeleton"><div class="sk-title"></div><div class="sk-cards">' + '<div class="sk-card"></div>'.repeat(4) + '</div><div class="sk-panel"></div><div class="sk-panel" style="height:150px"></div></div>';
timerKerangka = setTimeout(() => bukaHalaman(location.hash.slice(1) || 'beranda'), 3000);
