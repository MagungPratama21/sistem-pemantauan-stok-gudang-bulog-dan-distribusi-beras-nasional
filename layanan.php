<?php
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
try {
    require __DIR__ . '/konfigurasi/basis_data.php';
    $aksi = $_GET['aksi'] ?? $_POST['aksi'] ?? '';
    if ($_SERVER['REQUEST_METHOD'] === 'GET' && $aksi === 'wilayah') {
        $parent = trim($_GET['induk'] ?? '');
        if ($parent === '') {
            $stmt = $db->prepare("SELECT kode, nama, tingkat FROM wilayah WHERE tingkat='provinsi' ORDER BY nama");
            $stmt->execute();
        } else {
            $stmt = $db->prepare('SELECT kode, nama, tingkat FROM wilayah WHERE kode_induk=? ORDER BY nama');
            $stmt->bind_param('s', $parent);
            $stmt->execute();
        }
        echo json_encode(['data' => $stmt->get_result()->fetch_all(MYSQLI_ASSOC)], JSON_UNESCAPED_UNICODE);
        exit;
    }
    if ($_SERVER['REQUEST_METHOD'] === 'GET' && $aksi === 'ringkasan') {
        $counts = $db->query("SELECT COUNT(*) AS total_gudang, COALESCE(SUM(CASE WHEN status='aktif' THEN 1 ELSE 0 END),0) AS gudang_aktif, COALESCE(SUM(kapasitas_ton),0) AS kapasitas FROM gudang")->fetch_assoc();
        $stok = $db->query("SELECT SUM(s.volume_ton + COALESCE((SELECT SUM(CASE WHEN t.jenis_transaksi='penerimaan' THEN t.volume_ton WHEN t.jenis_transaksi='penyaluran' THEN -t.volume_ton ELSE t.volume_ton END) FROM transaksi_logistik t WHERE t.gudang_id=s.gudang_id AND t.jenis_beras_id=s.jenis_beras_id AND DATE(t.tanggal_waktu)>s.tanggal),0)) AS total FROM saldo_awal s WHERE s.tanggal=(SELECT MAX(s2.tanggal) FROM saldo_awal s2 WHERE s2.gudang_id=s.gudang_id AND s2.jenis_beras_id=s.jenis_beras_id AND s2.tanggal<=CURRENT_DATE())")->fetch_assoc()['total'];
        $bulan = $db->query("SELECT COALESCE(SUM(CASE WHEN jenis_transaksi='penerimaan' THEN volume_ton ELSE 0 END),0) AS masuk, COALESCE(SUM(CASE WHEN jenis_transaksi='penyaluran' THEN volume_ton ELSE 0 END),0) AS keluar FROM transaksi_logistik WHERE tanggal_waktu >= DATE_FORMAT(CURRENT_DATE(),'%Y-%m-01')")->fetch_assoc();
        $trendResult=$db->query("SELECT DATE_FORMAT(tanggal_waktu,'%Y-%m') AS bulan, DATE_FORMAT(tanggal_waktu,'%b %y') AS label, SUM(CASE WHEN jenis_transaksi='penerimaan' THEN volume_ton ELSE 0 END) AS masuk, SUM(CASE WHEN jenis_transaksi='penyaluran' THEN volume_ton ELSE 0 END) AS keluar FROM transaksi_logistik GROUP BY DATE_FORMAT(tanggal_waktu,'%Y-%m'), DATE_FORMAT(tanggal_waktu,'%b %y') ORDER BY bulan DESC LIMIT 12");
        $tren=array_reverse($trendResult->fetch_all(MYSQLI_ASSOC));
        $recent = $db->query("SELECT t.id,t.jenis_transaksi,t.tanggal_waktu,t.volume_ton,j.nama AS jenis_beras,g.nama AS gudang,w.nama AS wilayah FROM transaksi_logistik t JOIN gudang g ON g.id=t.gudang_id JOIN jenis_beras j ON j.id=t.jenis_beras_id JOIN wilayah w ON w.kode=g.kode_wilayah ORDER BY t.tanggal_waktu DESC,t.id DESC LIMIT 8")->fetch_all(MYSQLI_ASSOC);
        $sebaran=$db->query("SELECT p.kode,p.nama AS provinsi,SUM(g.kapasitas_ton) AS kapasitas_ton,SUM(COALESCE(s.stok,0)) AS stok_ton,COUNT(s.gudang_id) AS gudang_berstok FROM gudang g JOIN wilayah v ON v.kode=g.kode_wilayah JOIN wilayah k ON k.kode=v.kode_induk JOIN wilayah r ON r.kode=k.kode_induk JOIN wilayah p ON p.kode=r.kode_induk LEFT JOIN (SELECT s1.gudang_id,SUM(s1.volume_ton+COALESCE((SELECT SUM(CASE WHEN t.jenis_transaksi='penerimaan' THEN t.volume_ton WHEN t.jenis_transaksi='penyaluran' THEN -t.volume_ton ELSE t.volume_ton END) FROM transaksi_logistik t WHERE t.gudang_id=s1.gudang_id AND t.jenis_beras_id=s1.jenis_beras_id AND DATE(t.tanggal_waktu)>s1.tanggal),0)) AS stok FROM saldo_awal s1 WHERE s1.tanggal=(SELECT MAX(s2.tanggal) FROM saldo_awal s2 WHERE s2.gudang_id=s1.gudang_id AND s2.jenis_beras_id=s1.jenis_beras_id AND s2.tanggal<=CURRENT_DATE()) GROUP BY s1.gudang_id) s ON s.gudang_id=g.id GROUP BY p.kode,p.nama HAVING COUNT(s.gudang_id)>0 ORDER BY stok_ton DESC")->fetch_all(MYSQLI_ASSOC);
        echo json_encode(['data'=>['total_gudang'=>(int)$counts['total_gudang'],'gudang_aktif'=>(int)$counts['gudang_aktif'],'kapasitas_ton'=>(float)$counts['kapasitas'],'stok_ton'=>$stok===null?null:(float)$stok,'penerimaan_bulan_ini'=>(float)$bulan['masuk'],'penyaluran_bulan_ini'=>(float)$bulan['keluar'],'tren'=>$tren,'sebaran'=>$sebaran,'transaksi'=>$recent]],JSON_UNESCAPED_UNICODE);
        exit;
    }
    if ($_SERVER['REQUEST_METHOD'] === 'GET' && $aksi === 'gudang') {
        $sql="SELECT g.id,g.kode,g.nama,g.kode_wilayah,g.kapasitas_ton,g.status,v.nama AS desa,k.nama AS kecamatan,r.nama AS kabupaten,p.nama AS provinsi,COALESCE(s.stok,0) AS stok FROM gudang g JOIN wilayah v ON v.kode=g.kode_wilayah LEFT JOIN wilayah k ON k.kode=v.kode_induk LEFT JOIN wilayah r ON r.kode=k.kode_induk LEFT JOIN wilayah p ON p.kode=r.kode_induk LEFT JOIN (SELECT s1.gudang_id,SUM(s1.volume_ton+COALESCE((SELECT SUM(CASE WHEN t.jenis_transaksi='penerimaan' THEN t.volume_ton WHEN t.jenis_transaksi='penyaluran' THEN -t.volume_ton ELSE t.volume_ton END) FROM transaksi_logistik t WHERE t.gudang_id=s1.gudang_id AND t.jenis_beras_id=s1.jenis_beras_id AND DATE(t.tanggal_waktu)>s1.tanggal),0)) AS stok FROM saldo_awal s1 WHERE s1.tanggal=(SELECT MAX(s2.tanggal) FROM saldo_awal s2 WHERE s2.gudang_id=s1.gudang_id AND s2.jenis_beras_id=s1.jenis_beras_id AND s2.tanggal<=CURRENT_DATE()) GROUP BY s1.gudang_id) s ON s.gudang_id=g.id ORDER BY g.nama";
        echo json_encode(['data'=>$db->query($sql)->fetch_all(MYSQLI_ASSOC)],JSON_UNESCAPED_UNICODE); exit;
    }
    if ($_SERVER['REQUEST_METHOD'] === 'GET' && $aksi === 'saldo') {
        $rows=$db->query('SELECT s.id,s.gudang_id,s.jenis_beras_id,s.tanggal,s.volume_ton,g.nama AS gudang,j.nama AS jenis_beras FROM saldo_awal s JOIN gudang g ON g.id=s.gudang_id JOIN jenis_beras j ON j.id=s.jenis_beras_id ORDER BY s.tanggal DESC,s.id DESC')->fetch_all(MYSQLI_ASSOC);
        echo json_encode(['data'=>$rows],JSON_UNESCAPED_UNICODE); exit;
    }
    if ($_SERVER['REQUEST_METHOD'] === 'GET' && $aksi === 'transaksi') {
        $rows=$db->query("SELECT t.id,t.kode_transaksi,t.gudang_id,t.jenis_beras_id,t.kode_wilayah_tujuan,t.jenis_transaksi,t.tanggal_waktu,t.volume_ton,t.nomor_dokumen,t.keterangan,j.nama AS jenis_beras,g.nama AS gudang,w.nama AS wilayah,tujuan.nama AS tujuan FROM transaksi_logistik t JOIN gudang g ON g.id=t.gudang_id JOIN jenis_beras j ON j.id=t.jenis_beras_id JOIN wilayah w ON w.kode=g.kode_wilayah LEFT JOIN wilayah tujuan ON tujuan.kode=t.kode_wilayah_tujuan ORDER BY t.tanggal_waktu DESC,t.id DESC LIMIT 250")->fetch_all(MYSQLI_ASSOC);
        echo json_encode(['data'=>$rows],JSON_UNESCAPED_UNICODE); exit;
    }
    if ($_SERVER['REQUEST_METHOD'] === 'GET' && $aksi === 'pilihan') {
        echo json_encode(['gudang'=>$db->query('SELECT id,nama,kode_wilayah,status FROM gudang ORDER BY nama')->fetch_all(MYSQLI_ASSOC),'jenis'=>$db->query('SELECT id,nama FROM jenis_beras ORDER BY nama')->fetch_all(MYSQLI_ASSOC)],JSON_UNESCAPED_UNICODE); exit;
    }
    if ($_SERVER['REQUEST_METHOD'] === 'GET' && $aksi === 'analisa') {
        $rows=$db->query("SELECT h.id,h.jenis_analisis,h.gudang_id,h.kode_wilayah,h.metrik,h.nilai,h.satuan,h.periode_awal,h.periode_akhir,h.dibuat_pada,p.nama_proses,p.sumber,p.status AS status_proses,g.nama AS gudang,w.nama AS wilayah FROM hasil_analisis h JOIN proses_data p ON p.id=h.proses_id LEFT JOIN gudang g ON g.id=h.gudang_id LEFT JOIN wilayah w ON w.kode=h.kode_wilayah WHERE p.status='selesai' ORDER BY h.dibuat_pada DESC,h.id DESC LIMIT 100")->fetch_all(MYSQLI_ASSOC);
        echo json_encode(['data'=>$rows],JSON_UNESCAPED_UNICODE); exit;
    }
    if ($_SERVER['REQUEST_METHOD'] === 'POST') {
        $nama=trim($_POST['nama']??'');
        if ($aksi === 'tambah_gudang') {
            $kode=strtoupper(trim($_POST['kode']??'')); $wilayah=trim($_POST['kode_wilayah']??''); $kapasitas=(float)($_POST['kapasitas_ton']??0);
            if ($kode===''||$nama===''||$wilayah===''||$kapasitas<=0) throw new RuntimeException('Lengkapi nama, kode, wilayah, dan kapasitas gudang.');
            $stmt=$db->prepare('INSERT INTO gudang(kode,nama,kode_wilayah,kapasitas_ton) VALUES(?,?,?,?)'); $stmt->bind_param('sssd',$kode,$nama,$wilayah,$kapasitas); $stmt->execute();
            echo json_encode(['berhasil'=>true,'pesan'=>'Data gudang tersimpan.'],JSON_UNESCAPED_UNICODE); exit;
        }
        if ($aksi === 'ubah_gudang') {
            $id=(int)($_POST['id']??0); $kode=strtoupper(trim($_POST['kode']??'')); $wilayah=trim($_POST['kode_wilayah']??''); $kapasitas=(float)($_POST['kapasitas_ton']??0); $status=$_POST['status']??'aktif';
            if(!$id||$kode===''||$nama===''||$wilayah===''||$kapasitas<=0||!in_array($status,['aktif','pemeliharaan','nonaktif'],true)) throw new RuntimeException('Periksa data gudang.');
            $stmt=$db->prepare('UPDATE gudang SET kode=?,nama=?,kode_wilayah=?,kapasitas_ton=?,status=? WHERE id=?'); $stmt->bind_param('sssdsi',$kode,$nama,$wilayah,$kapasitas,$status,$id); $stmt->execute();
            echo json_encode(['berhasil'=>true,'pesan'=>'Data gudang diperbarui.'],JSON_UNESCAPED_UNICODE); exit;
        }
        if ($aksi === 'hapus_gudang') {
            $id=(int)($_POST['id']??0); if(!$id) throw new RuntimeException('Gudang tidak ditemukan.');
            $stmt=$db->prepare('SELECT (SELECT COUNT(*) FROM saldo_awal WHERE gudang_id=?) + (SELECT COUNT(*) FROM transaksi_logistik WHERE gudang_id=?) AS terkait'); $stmt->bind_param('ii',$id,$id); $stmt->execute(); $terkait=(int)$stmt->get_result()->fetch_assoc()['terkait'];
            if($terkait){$stmt=$db->prepare("UPDATE gudang SET status='nonaktif' WHERE id=?");$stmt->bind_param('i',$id);$stmt->execute();$pesan='Gudang dinonaktifkan agar riwayat tetap tersimpan.';}else{$stmt=$db->prepare('DELETE FROM gudang WHERE id=?');$stmt->bind_param('i',$id);$stmt->execute();$pesan='Gudang dihapus.';}
            echo json_encode(['berhasil'=>true,'pesan'=>$pesan],JSON_UNESCAPED_UNICODE); exit;
        }
        if ($aksi === 'tambah_saldo') {
            $gudang=(int)($_POST['gudang_id']??0); $jenis=trim($_POST['jenis_beras']??''); $tanggal=trim($_POST['tanggal']??''); $volume=(float)($_POST['volume_ton']??-1);
            if(!$gudang||$jenis===''||$tanggal===''||$volume<0) throw new RuntimeException('Lengkapi gudang, jenis beras, tanggal, dan stok awal.');
            $db->begin_transaction(); $stmt=$db->prepare('INSERT INTO jenis_beras(nama) VALUES(?) ON DUPLICATE KEY UPDATE id=LAST_INSERT_ID(id)'); $stmt->bind_param('s',$jenis); $stmt->execute(); $jenisId=(int)$db->insert_id;
            $stmt=$db->prepare('INSERT INTO saldo_awal(gudang_id,jenis_beras_id,tanggal,volume_ton) VALUES(?,?,?,?) ON DUPLICATE KEY UPDATE volume_ton=VALUES(volume_ton)'); $stmt->bind_param('iisd',$gudang,$jenisId,$tanggal,$volume); $stmt->execute(); $db->commit();
            echo json_encode(['berhasil'=>true,'pesan'=>'Stok awal tersimpan.'],JSON_UNESCAPED_UNICODE); exit;
        }
        if ($aksi === 'ubah_saldo') {
            $id=(int)($_POST['id']??0); $gudang=(int)($_POST['gudang_id']??0); $jenis=trim($_POST['jenis_beras']??''); $tanggal=trim($_POST['tanggal']??''); $volume=(float)($_POST['volume_ton']??-1);
            if(!$id||!$gudang||$jenis===''||$tanggal===''||$volume<0) throw new RuntimeException('Periksa data saldo awal.');
            $db->begin_transaction(); $stmt=$db->prepare('INSERT INTO jenis_beras(nama) VALUES(?) ON DUPLICATE KEY UPDATE id=LAST_INSERT_ID(id)'); $stmt->bind_param('s',$jenis); $stmt->execute(); $jenisId=(int)$db->insert_id;
            $stmt=$db->prepare('UPDATE saldo_awal SET gudang_id=?,jenis_beras_id=?,tanggal=?,volume_ton=? WHERE id=?'); $stmt->bind_param('iisdi',$gudang,$jenisId,$tanggal,$volume,$id); $stmt->execute(); $db->commit();
            echo json_encode(['berhasil'=>true,'pesan'=>'Saldo awal diperbarui.'],JSON_UNESCAPED_UNICODE); exit;
        }
        if ($aksi === 'hapus_saldo') {
            $id=(int)($_POST['id']??0); if(!$id) throw new RuntimeException('Saldo awal tidak ditemukan.'); $stmt=$db->prepare('DELETE FROM saldo_awal WHERE id=?'); $stmt->bind_param('i',$id); $stmt->execute();
            echo json_encode(['berhasil'=>true,'pesan'=>'Saldo awal dihapus.'],JSON_UNESCAPED_UNICODE); exit;
        }
        if ($aksi === 'tambah_transaksi') {
            $gudang=(int)($_POST['gudang_id']??0); $jenis=trim($_POST['jenis_beras']??''); $tipe=$_POST['jenis_transaksi']??''; $tanggal=trim($_POST['tanggal_waktu']??''); $volume=(float)($_POST['volume_ton']??0); $tujuan=trim($_POST['kode_wilayah_tujuan']??''); $dokumen=trim($_POST['nomor_dokumen']??''); $ket=trim($_POST['keterangan']??'');
            if(!$gudang||$jenis===''||!in_array($tipe,['penerimaan','penyaluran','penyesuaian'],true)||$tanggal===''||$volume<=0) throw new RuntimeException('Lengkapi semua data transaksi dengan volume lebih dari nol.');
            if($tipe==='penyaluran'&&$tujuan==='') throw new RuntimeException('Pilih wilayah tujuan penyaluran.');
            $db->begin_transaction(); $stmt=$db->prepare('INSERT INTO jenis_beras(nama) VALUES(?) ON DUPLICATE KEY UPDATE id=LAST_INSERT_ID(id)'); $stmt->bind_param('s',$jenis); $stmt->execute(); $jenisId=(int)$db->insert_id;
            $tanggal=str_replace('T',' ',$tanggal); $kode='TRX-'.date('ymd').'-'.strtoupper(bin2hex(random_bytes(3))); $stmt=$db->prepare('INSERT INTO transaksi_logistik(kode_transaksi,gudang_id,jenis_beras_id,jenis_transaksi,tanggal_waktu,volume_ton,kode_wilayah_tujuan,nomor_dokumen,keterangan) VALUES(?,?,?,?,?,?,?,?,?)'); $dest=$tujuan===''?null:$tujuan; $doc=$dokumen===''?null:$dokumen; $note=$ket===''?null:$ket; $stmt->bind_param('siissdsss',$kode,$gudang,$jenisId,$tipe,$tanggal,$volume,$dest,$doc,$note); $stmt->execute(); $db->commit();
            echo json_encode(['berhasil'=>true,'pesan'=>'Transaksi tersimpan.'],JSON_UNESCAPED_UNICODE); exit;
        }
        if ($aksi === 'ubah_transaksi') {
            $id=(int)($_POST['id']??0); $gudang=(int)($_POST['gudang_id']??0); $jenis=trim($_POST['jenis_beras']??''); $tipe=$_POST['jenis_transaksi']??''; $tanggal=str_replace('T',' ',trim($_POST['tanggal_waktu']??'')); $volume=(float)($_POST['volume_ton']??0); $tujuan=trim($_POST['kode_wilayah_tujuan']??''); $dokumen=trim($_POST['nomor_dokumen']??''); $ket=trim($_POST['keterangan']??'');
            if(!$id||!$gudang||$jenis===''||!in_array($tipe,['penerimaan','penyaluran','penyesuaian'],true)||$tanggal===''||$volume<=0) throw new RuntimeException('Periksa data transaksi.');
            if($tipe==='penyaluran'&&$tujuan==='') throw new RuntimeException('Pilih wilayah tujuan penyaluran.');
            $db->begin_transaction(); $stmt=$db->prepare('INSERT INTO jenis_beras(nama) VALUES(?) ON DUPLICATE KEY UPDATE id=LAST_INSERT_ID(id)'); $stmt->bind_param('s',$jenis); $stmt->execute(); $jenisId=(int)$db->insert_id;
            $dest=$tujuan===''?null:$tujuan; $doc=$dokumen===''?null:$dokumen; $note=$ket===''?null:$ket; $stmt=$db->prepare('UPDATE transaksi_logistik SET gudang_id=?,jenis_beras_id=?,jenis_transaksi=?,tanggal_waktu=?,volume_ton=?,kode_wilayah_tujuan=?,nomor_dokumen=?,keterangan=? WHERE id=?'); $stmt->bind_param('iissdsssi',$gudang,$jenisId,$tipe,$tanggal,$volume,$dest,$doc,$note,$id); $stmt->execute(); $db->commit();
            echo json_encode(['berhasil'=>true,'pesan'=>'Transaksi diperbarui.'],JSON_UNESCAPED_UNICODE); exit;
        }
        if ($aksi === 'hapus_transaksi') {
            $id=(int)($_POST['id']??0); if(!$id) throw new RuntimeException('Transaksi tidak ditemukan.'); $stmt=$db->prepare('DELETE FROM transaksi_logistik WHERE id=?'); $stmt->bind_param('i',$id); $stmt->execute();
            echo json_encode(['berhasil'=>true,'pesan'=>'Transaksi dihapus.'],JSON_UNESCAPED_UNICODE); exit;
        }
    }
    http_response_code(404); echo json_encode(['pesan'=>'Permintaan tidak ditemukan.'],JSON_UNESCAPED_UNICODE);
} catch (Throwable $e) {
    if (isset($db) && $db->thread_id) { try { $db->rollback(); } catch (Throwable $ignored) {} }
    http_response_code($e instanceof RuntimeException ? 422 : 503);
    echo json_encode(['pesan'=>$e instanceof RuntimeException?$e->getMessage():'Basis data belum siap. Periksa data/skema.sql dan data/wilayah_indonesia.sql di phpMyAdmin.'],JSON_UNESCAPED_UNICODE);
}
