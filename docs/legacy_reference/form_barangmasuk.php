<?php
include "koneksi.php";
include "petugas/auth.php";
$today_full = date('Y-m-d\TH:i');  // Format untuk datetime-local (YYYY-MM-DDTHH:MM)
?>

<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<title>Formulir Barang Masuk</title>

<link rel="stylesheet"
href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css">
<link rel="stylesheet" href="style.css">
<script src="https://cdn.jsdelivr.net/npm/signature_pad@4.1.7/dist/signature_pad.umd.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/html2pdf.js/0.10.1/html2pdf.bundle.min.js"></script>

<style>
body {
  font-family: Arial, sans-serif;
  background: #f2f2f2;
  margin: 20px;
}

/* FORM UTAMA */
.container-form {
  max-width: 1000px;
  margin: auto;
  background: #fff;
  border: 2px solid #000;
  padding: 18px;
}

/* HEADER */
.header {
  display: flex;
  gap: 15px;
  align-items: center;
}


.logo {
    width: 160px; /* Perbesar ukuran logo dari 90px ke 110px */
    margin-left: 1.5cm;
    margin-right: 15px;
    display: block;
    height: auto;
}

.header-info {
    text-align: center; /* Teks rata tengah secara horizontal */
    flex: 1; /* Memperlebar agar teks berada di samping logo */
}

.header-info h1 {
    color: #bf6300; /* warna oranye */
    font-weight: bold;
    font-size: 30px;
    margin: 0 0 5px 0;
    letter-spacing: 1.3px;
}

.header-info p {
  margin: 4px 0;
}

.contact {
  margin-top: 6px;
}

.contact i {
  margin-right: 6px;
}

hr {
  border: 1px solid #000;
  margin: 15px 0;
}

/* GRID */
.flex-parent {
  display: flex;
  gap: 20px;
}

.grid-left {
  flex: 1.2;
}

.grid-right {
  flex: 1;
}

/* KOTAK FORM KIRI */
.form-box {
  border: 2px solid #000;
  padding: 12px;
}

/* LABEL */
label {
  font-weight: bold;
  display: block;
  margin-top: 10px;
}

/* INPUT */
input[type=text],
input[type=number],
input[type=datetime-local],
input[type=time],
textarea {
  width: 100%;
  padding: 6px;
  margin-top: 4px;
  box-sizing: border-box;
}

textarea {
  resize: vertical;
}

/* CHECKLIST */
.ceklist-vertical label {
  font-weight: normal;
  display: flex;
  gap: 6px;
  margin-bottom: 5px;
}

/* GARIS TITIK */
.line-input {
  border-bottom: 1px dotted #000;
  height: 22px;
  margin-bottom: 10px;
}

/* NO FAKTUR */
.inline-label-input {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 10px;
}

.inline-label-input input {
  width: 45px;
  text-align: center;
}

/* BUTTON */
.btn-submit {
  background: #D35400;
  color: #fff;
  border: none;
  padding: 10px;
  font-size: 16px;
  margin-top: 15px;
  cursor: pointer;
  width: 100%;
}

.kode-box{
  justify-self:end;
  border:2px solid #000;
  padding:30px 50px;
  font-weight:700;
  font-size:20px;
  border-radius:4px;
  color:#000;

  background:#00FFFF;              /* WARNA ISI */
  box-shadow:0 2px 4px rgba(0,0,0,.15);
}

.header-title{
  text-align:center;
  font-size:26px;
  font-weight:800;
  letter-spacing:1px;
}

.kode-form{
  justify-self:end;
  border:2px solid #000;
  padding:6px 18px;
  font-weight:700;
  font-size:20px;

  background:#00FFFF;              /* WARNA ISI */
  border-radius:4px;
  box-shadow:0 2px 4px rgba(0,0,0,.15);
}

.form-title-row{
  display:grid;
  grid-template-columns: 1fr auto 1fr;
  align-items:center;
  margin:20px 0 10px;
}

.form-title-row h1,
.form-title-row .header-title{
  color: #000 !important;
}

.kop-wrapper{
  border-bottom:3px solid #000;
  padding-bottom:12px;
  margin-bottom:18px;
}
.nomor-barang-box{
  border:2px solid #000;
  padding:10px 14px;
  max-width:420px;
  background:#fff;
}

.nomor-title{
  text-align:center;
  font-weight:700;
  margin-bottom:6px;
}

.nomor-line{
  text-align:center;
  font-size:18px;
  letter-spacing:2px;
  margin-bottom:4px;
}

.nomor-line input{
  width:38px;        /* PERKECIL */
  height:26px;
  text-align:center;
  border:none;
  border-bottom:2px solid #000;
  outline:none;
  font-size:13px;
}

.nomor-note{
  font-size:15px;
  font-style:italic;
  margin-top:4px;
}

.signature-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}
.signature-item {
  text-align: center;
}
.signature-title {
  border: 1.5px solid #000;
  text-align: center;
  font-weight: bold;
  padding: 6px;
  margin-bottom: 5px;
}
.signature-canvas {
  border: 1.5px solid #000;
  width: 85%;
  height: 100px;
}

.outside-stamp {
  position: absolute;
  top: 10px;
  width: 90px;
  cursor: move;
  z-index: 9999;
  user-select: none;
  touch-action: none;
  border: 1px solid #555;
  background: white;
  box-shadow: 0 0 4px rgba(0,0,0,0.3);
}

.outside-stamp img {
  width: 100%;
  display: block;
  pointer-events: none;
  user-select: none;
}

.outside-stamp > div { /* Handle resize */
  width: 12px;
  height: 12px;
  background: red;
  position: absolute;
  right: -6px;
  bottom: -6px;
  cursor: nwse-resize;
  user-select: none;
}

</style>
</head>

<body>

<form method="POST" action="proses_simpan.php">
    <input type="hidden" name="form_type" value="form_barangmasuk">

<div class="container-form">

  <!-- HEADER -->
  <div class="header-box">
  <div class="header-inner">
        <!-- LOGO -->
        <!-- <div class="logo-area"> -->
          <img src="foto/logo.png" alt="Logo" class="logo">
        <!-- </div> -->

        <!-- JUDUL & INFO -->
        <div class="header-info h1">
            <h1>JASA TITIP BARANG MOBIL MOTOR<br>GUDANG BERSAMA KM 11</h1>

            <div class="alamat">
              Jln. Solo No. 11, Juwangen, Purwomartani, Kec. Kalasan, Yogyakarta.<br>
              Daerah Istimewa Yogyakarta 55571
            </div>

          <div class="contact-center">
                <div class="contact-row">
                    <span>
                    <i class="fa-solid fa-envelope icon email"></i>
                    JasaTitipBarangMobilMotorJogja@gmail.com
                    </span>
                </div>

                <div class="contact-row">
                    <span>
                    <i class="fa-solid fa-phone icon wa"></i>
                    0819-5356-6860
                    </span>
                    <span>
                    <i class="fa-brands fa-instagram icon ig"></i>
                    JasaTitipBarangMobilMotorJogja
                    </span>
                </div>
            </div>
        </div>

    </div>
    </div>

    <div class="form-title-row">
    <div></div>
            <h2 class="header-title">FORM BARANG MASUK</h2>
            <div class="kode-box">F2.1</div>
          </div>

  <!-- NO FAKTUR -->
  <div class="inline-label-input">
            <label>Nomor :</label>
                <?php for($i=1; $i<=4; $i++): ?>
                    <input type="text" maxlength="5" name="nomor[]" style="width: 40px; text-align:center;" required>
                <?php if($i < 4): ?><span>/</span><?php endif; ?>
                <?php endfor; ?>
  </div>

  <!-- GRID -->
  <div class="flex-parent">

    <!-- KIRI -->
    <div class="grid-left">
      <div class="form-box">

        <label>Nama Tenant <br><small style="color:#777;font-style:italic;font-size:15px;">Tenant Name</small></label>
        <input type="text" name="nama_tenant" required>

        <label>Alamat <br><small style="color:#777;font-style:italic;font-size:15px;">Address</small></label>
        <textarea name="alamat" rows="3"></textarea>

        <div style="margin-bottom:15px;">
                <label>No. HP<br><small style="color:#777;font-style:italic;font-size:15px;">Phone Number</small></label>
                <input type="tel" name="no_hp" id="no_hp" placeholder="+62 8xxx-xxxx-xxxx" maxlength="20"style="font-size:17px; padding:7px 12px;">
                </div>

        <label>No. Pendaftaran Tenant<br><small style="color:#777;font-style:italic;font-size:15px;">Tenant Registration Number</small></label>
          <?php for($i=1; $i<=4; $i++): ?>
            <input type="text" maxlength="5" name="no_pendaftaran_tenant[]" style="width: 40px; text-align:center;" required>
          <?php if($i < 4): ?><span>/</span><?php endif; ?>
          <?php endfor; ?>

      </div>

        <label>Nama Penanggung Jawab <br><small style="color:#777;font-style:italic;font-size:15px;">Person in Charge</small></label>
        <input type="text" name="nama_penanggung_jawab">

        <label>Tanggal Penitipan <br><small style="color:#777;font-style:italic;font-size:15px;">Start Date & Time </small></label>
        <input type="datetime-local" name="tanggal_penitipan" value="<?=$today_full?>" required>

        <label>Tanggal Pengambilan <br><small style="color:#777;font-style:italic;font-size:15px;">Pick-up Date & Time </small></label>
        <input type="datetime-local" name="tanggal_pengambilan" value="<?=$today_full?>" required>

        <label>Opsi Penyimpanan <br><small style="color:#777;font-style:italic;font-size:15px;">Storage Options</small></label>
        <div class="ceklist-vertical">
          <label><input type="checkbox" name="opsi_penyimpanan[]" value="Rak/Umum"> Rak/Umum</label>
          <label><input type="checkbox" name="opsi_penyimpanan[]" value="Rak Khusus"> Rak Khusus</label>
          <label><input type="checkbox" name="opsi_penyimpanan[]" value="Rak Industri"> Rak Industri</label>
        </div>

        <label>Jenis Barang <br><small style="color:#777;font-style:italic;font-size:15px;">Item Type</small></label>
        <div class="ceklist-vertical">
          <label><input type="checkbox" name="jenis_barang[]" value="Barang Pribadi"> Barang Pribadi</label>
          <label><input type="checkbox" name="jenis_barang[]" value="Barang Rumah Tangga"> Barang Rumah Tangga</label>
          <label><input type="checkbox" name="jenis_barang[]" value="Barang Kantor"> Barang Kantor</label>
          <label><input type="checkbox" name="jenis_barang[]" value="Barang Kantor"> Barang Industri</label>
        </div>

        <label>Jumlah Barang 
          <br><small style="color:#777;font-style: italic; font-size: 15px;">Quantity</small></label>
        </label>
        <input type="number" name="jumlah_barang" min="0" placeholder="Jumlah barang"> 

    </div>

    <!-- KANAN -->
    <div class="grid-right">

      <label>Nilai Taksir</label>
      <input type="text" id="nilai_taksir_rp" placeholder="Rp 0,00">
      <input type="hidden" name="nilai_taksir" id="nilai_taksir">

      <label>Deskripsi Barang <br><small style="color:#777;font-style:italic;">Item Description</small></label>
      <textarea name="deskripsi_barang" rows="3"></textarea>

      <div style="margin-bottom:15px;">
      <label>Ukuran Barang Non Kardus
          <br><small style="color:#777;font-style: italic; font-size: 15px;">Non-Boxed Item Dimensions</small>
      </label>
          <div class="ceklist-horizontal">
            <label><input type="radio" name="ukuran_barang_non_kardus" value="Small" required> Small</label>
            <label><input type="radio" name="ukuran_barang_non_kardus" value="Medium" required> Medium</label>
            <label><input type="radio" name="ukuran_barang_non_kardus" value="Large" required> Large </label>
          </div>
      </div>
      
      <div style="margin-bottom:20px;">
      <label>Layanan Tambahan <br><small style="color:#777;font-style:italic;font-size:15px;">Addittional Services</small></label>
      <textarea name="layanan_tambahan" rows="3"></textarea>
      </div>
  
<div class="nomor-barang-box">
  <div class="nomor-title">Nomor Barang</div>

  <div class="nomor-line">
    <input type="text" name="nomor_barang[]" maxlength="6">
    /
    <input type="text" name="nomor_barang[]" maxlength="6">
    /
    <input type="text" name="nomor_barang[]" maxlength="6">
    /
    <input type="text" name="nomor_barang[]" maxlength="6">
    /
    <input type="text" name="nomor_barang[]" maxlength="6">
    /
    <input type="text" name="nomor_barang[]" maxlength="6">
    /
    <input type="text" name="nomor_barang[]" maxlength="6">
  </div>
</div>
<div class="nomor-note">*Diisi oleh petugas</div>

<p style="text-align:justify; font-size:15px; line-height:1.6;">
*Dalam hal barang tidak diambil serta pemilik tidak dapat dihubungi selama jangka waktu 7 × 24 jam, pihak kami berhak melakukan lelang atas barang tersebut sesuai ketentuan yang berlaku.
</p>

      <p class="tanggal-kota">Yogyakarta, <?=date('d-m-Y')?></p>

     <div class="signature-grid">
<div class="signature-item">
  <div class="signature-title">Customer</div>
  <canvas id="signature-pad-customer" class="signature-canvas" width="300" height="150" style="border:1.5px solid black; width:85%; height:100px;"></canvas>
  <button type="button" onclick="clearSignature('customer')">Clear</button>
  <input type="hidden" name="ttd_customer" id="ttd_customer" />
</div>

<div class="signature-item">
  <div class="signature-title">Front Liner</div>
  <canvas id="signature-pad-frontliner" class="signature-canvas" width="300" height="150" style="border:1.5px solid black; width:85%; height:110px; position: relative;"></canvas>
  <button type="button" onclick="clearSignature('frontliner')">Clear</button>
  <button type="button" onclick="initOutsideStamp('frontliner')">Tambah Stempel</button>
  <input type="hidden" name="ttd_frontliner" id="ttd_frontliner" />
</div>

<div class="signature-item">
  <div class="signature-title">Gudang</div>
  <canvas id="signature-pad-gudang" class="signature-canvas" width="300" height="150" style="border:1.5px solid black; width:85%; height:110px;"></canvas>
  <button type="button" onclick="clearSignature('gudang')">Clear</button>
  <button type="button" onclick="initOutsideStamp('gudang')">Tambah Stempel</button>
  <input type="hidden" name="ttd_gudang" id="ttd_gudang" />
</div>

<div class="signature-item">
  <div class="signature-title">Security</div>
  <canvas id="signature-pad-security" class="signature-canvas" width="300" height="150" style="border:1.5px solid black; width:85%; height:110px;"></canvas>
  <button type="button" onclick="clearSignature('security')">Clear</button>
  <button type="button" onclick="initOutsideStamp('security')">Tambah Stempel</button>
  <input type="hidden" name="ttd_security" id="ttd_security" />
</div>

</div>

    </div>
  </div>

  <button class="btn-submit">Simpan Data</button>

</div>
</form>
<script>
document.addEventListener("DOMContentLoaded", function () {

    /* ================= NILAI TAKSIR ================= */
    const taksirRp = document.getElementById('nilai_taksir_rp');
    const taksirReal = document.getElementById('nilai_taksir');

    if (taksirRp && taksirReal) {
        taksirRp.addEventListener('input', function () {
            let val = this.value.replace(/[^0-9,]/g, '');
            let parts = val.split(',');
            let angka = parts[0];
            let desimal = parts[1] || '';

            angka = angka.replace(/\B(?=(\d{3})+(?!\d))/g, '.');

            if (desimal.length > 2) desimal = desimal.substring(0, 2);

            this.value = 'Rp ' + angka + (desimal ? ',' + desimal : '');
            taksirReal.value = (parts[0] || '0') + (desimal ? '.' + desimal : '');
        });
    }

    /* ================= NO HP ================= */
    const hpInput = document.getElementById('no_hp');

    if (hpInput) {
        hpInput.addEventListener('focus', function () {
            if (this.value.trim() === '') {
                this.value = '+62 ';
            }
        });

        hpInput.addEventListener('input', function () {
            let val = this.value.replace(/[^0-9]/g, '');

            if (val.startsWith('62')) {
                val = val.substring(2);
            }

            if (val.startsWith('0')) {
                val = val.substring(1);
            }

            if (val.length > 12) val = val.substring(0, 12);

            let p1 = val.substring(0, 3);
            let p2 = val.substring(3, 7);
            let p3 = val.substring(7, 11);

            if (val.length > 7) {
                this.value = '+62 ' + p1 + '-' + p2 + '-' + p3;
            } 
            else if (val.length > 3) {
                this.value = '+62 ' + p1 + '-' + p2;
            } 
            else {
                this.value = '+62 ' + p1;
            }
        });
    }

    /* ================= DOWNLOAD PDF ================= */
    function downloadPDF() {
        const element = document.querySelector('.container-form');
        const options = {
            margin: 0.5,
            filename: 'Form_Barang_Masuk_F2.1.pdf',
            image: { type: 'jpeg', quality: 0.98 },
            html2canvas: { scale: 2 },
            jsPDF: { unit: 'in', format: 'letter', orientation: 'portrait' }
        };
        html2pdf().set(options).from(element).save();
    }

    /* ================= SIGNATURE PAD ================= */
    // Inisialisasi SignaturePad untuk semua canvas
    const signaturePadCustomer = new SignaturePad(document.getElementById('signature-pad-customer'));
    const signaturePadFrontliner = new SignaturePad(document.getElementById('signature-pad-frontliner'));
    const signaturePadGudang = new SignaturePad(document.getElementById('signature-pad-gudang'));
    const signaturePadSecurity = new SignaturePad(document.getElementById('signature-pad-security'));

    // Objek untuk akses SignaturePad yang aman
    const signaturePads = {
        customer: signaturePadCustomer,
        frontliner: signaturePadFrontliner,
        gudang: signaturePadGudang,
        security: signaturePadSecurity
    };

    // Simpan data base64 ke input hidden saat form disubmit
    document.querySelector('form').addEventListener('submit', function () {
        document.getElementById('ttd_customer').value = signaturePadCustomer.toDataURL();
        document.getElementById('ttd_frontliner').value = signaturePadFrontliner.toDataURL();
        document.getElementById('ttd_gudang').value = signaturePadGudang.toDataURL();
        document.getElementById('ttd_security').value = signaturePadSecurity.toDataURL();
    });

});

// VARIABEL GLOBAL UNTUK STEMPEL (di luar DOMContentLoaded agar bisa diakses semua fungsi)
let stamps = {
    customer: null,
    frontliner: null,
    gudang: null,
    security: null
};

// Fungsi global untuk Clear (agar bisa diakses oleh onclick)
window.clearSignature = function (type) {
    let signaturePads;
    if (type == 'customer') {
        signaturePads = { customer: new SignaturePad(document.getElementById('signature-pad-customer')) };
    } else if (type == 'frontliner') {
        signaturePads = { frontliner: new SignaturePad(document.getElementById('signature-pad-frontliner')) };
    } else if (type == 'gudang') {
        signaturePads = { gudang: new SignaturePad(document.getElementById('signature-pad-gudang')) };
    } else if (type == 'security') {
        signaturePads = { security: new SignaturePad(document.getElementById('signature-pad-security')) };
    }
    try {
        console.log(`Clearing for ${type}`);
        signaturePads[type].clear();
        if (stamps[type]) {
            stamps[type].remove();
            stamps[type] = null;
            console.log(`Stempel ${type} dihapus.`);
        }
        console.log(`Tandatangan dan stempel ${type} telah dihapus.`);
    } catch (error) {
        console.error('Error clearing signature:', error);
        alert('Gagal menghapus tandatangan. Periksa konsol untuk detail.');
    }
};

// Fungsi global untuk initOutsideStamp (alias untuk addStamp, agar tombol HTML berfungsi)
window.initOutsideStamp = function (type) {
    console.log(`initOutsideStamp called for ${type}`);
    addStamp(type);
};

// Fungsi global untuk Tambah Stempel (agar bisa diakses oleh onclick)
window.addStamp = function (type) {
    console.log(`addStamp called for ${type}`);

    if (stamps[type]) {
        alert('Stempel sudah ada untuk ' + type);
        return;
    }

    // Gunakan canvas sebagai parent
    const canvas = document.getElementById(`signature-pad-${type}`);
    if (!canvas) {
        console.error(`Canvas signature-pad-${type} tidak ditemukan.`);
        return;
    }

    let stampImageSrc;
    switch (type) {
        case 'customer':
            stampImageSrc = 'foto/stempel_customer.png';
            break;
        case 'frontliner':
            stampImageSrc = 'foto/stempel_kantor.png';
            break;
        case 'gudang':
            stampImageSrc = 'foto/stempel_g.png';
            break;
        case 'security':
            stampImageSrc = 'foto/stempel_s.png';
            break;
        default:
            stampImageSrc = 'foto/stempel_kantor.png';
    }

    const stampDiv = document.createElement('div');
    stampDiv.className = 'stamp';
    stampDiv.style.position = 'absolute';
    stampDiv.style.left = '10px';
    stampDiv.style.top = '10px';
    stampDiv.style.width = '50px';
    stampDiv.style.height = '50px';
    stampDiv.style.cursor = 'move';
    stampDiv.style.zIndex = '10';

    const img = document.createElement('img');
    img.src = stampImageSrc;
    img.alt = 'Stempel';
    img.style.width = '100%';
    img.style.height = '100%';
    stampDiv.appendChild(img);
    canvas.appendChild(stampDiv);

    stamps[type] = stampDiv;  // Simpan ke global stamps
    console.log(`Stempel ${type} ditambahkan.`);

    // Event listener untuk drag
    let isDragging = false;
    let offsetX, offsetY;

    stampDiv.addEventListener('mousedown', function (e) {
        isDragging = true;
        offsetX = e.clientX - stampDiv.offsetLeft;
        offsetY = e.clientY - stampDiv.offsetTop;
        stampDiv.style.cursor = 'grabbing';
    });

    document.addEventListener('mousemove', function (e) {
        if (isDragging) {
            stampDiv.style.left = (e.clientX - offsetX) + 'px';
            stampDiv.style.top = (e.clientY - offsetY) + 'px';
        }
    });

    document.addEventListener('mouseup', function () {
        isDragging = false;
        stampDiv.style.cursor = 'move';
    });
};

</script>
</body>
</html>
