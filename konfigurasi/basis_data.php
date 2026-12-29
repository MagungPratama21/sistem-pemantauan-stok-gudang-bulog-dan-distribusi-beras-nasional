<?php
// Sambungan MySQL lokal XAMPP.
mysqli_report(MYSQLI_REPORT_ERROR | MYSQLI_REPORT_STRICT);
$db = new mysqli('127.0.0.1', 'root', '', 'pantau_pangan');
$db->set_charset('utf8mb4');
