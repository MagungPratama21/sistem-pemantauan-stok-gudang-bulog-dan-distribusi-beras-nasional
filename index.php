<?php
$judul = 'Pantau Pangan';
?><!doctype html>
<html lang="id">
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#f4f5f6"><title><?= htmlspecialchars($judul) ?></title>
  <link rel="stylesheet" href="aset/gaya/tampilan.css">
</head>
<body>
<aside class="sidebar" id="sidebar">
  <button class="brand" id="toggleSidebar" type="button" aria-label="Kecilkan navigasi" aria-expanded="true">
    <svg class="brand-mark" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 19h16M5 19V9l7-4 7 4v10M9 19v-6h6v6M3 9l9-6 9 6"/></svg>
    <span class="brand-text">Pantau Pangan</span>
  </button>
  <nav class="nav-list" aria-label="Navigasi utama">
    <a class="nav-link active" href="#beranda" data-page="beranda" aria-label="Beranda" title="Beranda"><svg class="nav-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="m3 10 9-7 9 7M5 9v11h14V9M9 20v-7h6v7"/></svg><span class="nav-text">Beranda</span></a>
    <a class="nav-link" href="#laporan" data-page="laporan" aria-label="Laporan" title="Laporan"><svg class="nav-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3h9l4 4v14H6zM14 3v5h5M9 12h7M9 16h7"/></svg><span class="nav-text">Laporan</span></a>
    <a class="nav-link" href="#gudang" data-page="gudang" aria-label="Data Gudang" title="Data Gudang"><svg class="nav-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="m3 9 9-6 9 6M5 9v11h14V9M8 20v-7h8v7M9 10h.01M15 10h.01"/></svg><span class="nav-text">Data Gudang</span></a>
    <a class="nav-link" href="#distribusi" data-page="distribusi" aria-label="Distribusi" title="Distribusi"><svg class="nav-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h15l-3-3M20 17H5l3 3"/></svg><span class="nav-text">Distribusi</span></a>
    <a class="nav-link" href="#analisa" data-page="analisa" aria-label="Analisa" title="Analisa"><svg class="nav-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 19V5M4 19h17M8 15l4-4 3 2 5-6"/><circle cx="20" cy="7" r="1"/></svg><span class="nav-text">Analisa</span></a>
  </nav>
</aside>
<main class="main-area">
  <section class="content" id="content" aria-live="polite"></section>
</main>
<nav class="bottom-nav" aria-label="Navigasi utama">
  <a class="nav-link active" href="#beranda" data-page="beranda" aria-label="Beranda" title="Beranda"><svg class="nav-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="m3 10 9-7 9 7M5 9v11h14V9M9 20v-7h6v7"/></svg><span class="nav-text">Beranda</span></a>
  <a class="nav-link" href="#laporan" data-page="laporan" aria-label="Laporan" title="Laporan"><svg class="nav-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3h9l4 4v14H6zM14 3v5h5M9 12h7M9 16h7"/></svg><span class="nav-text">Laporan</span></a>
  <a class="nav-link" href="#gudang" data-page="gudang" aria-label="Data Gudang" title="Data Gudang"><svg class="nav-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="m3 9 9-6 9 6M5 9v11h14V9M8 20v-7h8v7M9 10h.01M15 10h.01"/></svg><span class="nav-text">Data Gudang</span></a>
  <a class="nav-link" href="#distribusi" data-page="distribusi" aria-label="Distribusi" title="Distribusi"><svg class="nav-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h15l-3-3M20 17H5l3 3"/></svg><span class="nav-text">Distribusi</span></a>
  <a class="nav-link" href="#analisa" data-page="analisa" aria-label="Analisa" title="Analisa"><svg class="nav-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 19V5M4 19h17M8 15l4-4 3 2 5-6"/><circle cx="20" cy="7" r="1"/></svg><span class="nav-text">Analisa</span></a>
</nav>
<div class="toast" id="toast" role="status"></div>
<script src="aset/skrip/beranda.js"></script>
</body></html>
