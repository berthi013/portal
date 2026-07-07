# Portal Customer & Tenant Gudang Bersama KM 11

Aplikasi web berbasis **Python Flask** yang mengikuti alur:

1. Customer membuka company profile dan melihat layanan.
2. Customer mengirim Form Pengajuan Pemesanan.
3. Pengajuan masuk ke dashboard frontliner.
4. Frontliner memverifikasi dan menentukan status.
5. Saat disetujui, frontliner membuat akun tenant.
6. Tenant login dan hanya melihat data berdasarkan `tenant_id` miliknya.
7. Tenant dapat melihat aktivitas barang, pengajuan loading/unloading, invoice, dan chat.

## Fitur yang sudah tersedia

- Landing page company profile yang responsif.
- Form pengajuan customer + upload foto/PDF maksimal 5 MB.
- Kode pengajuan dan halaman cek status.
- Login role `frontliner` dan `tenant`.
- Persetujuan pengajuan sekaligus pembuatan Tenant dan User.
- Password disimpan menggunakan hash Werkzeug.
- Wajib ganti password pada login pertama untuk akun hasil persetujuan.
- Dashboard tenant: total barang masuk, keluar, estimasi tersimpan, loading, tagihan.
- Aktivitas barang masuk/keluar.
- Pengajuan loading/unloading dan perubahan status oleh frontliner.
- Pembuatan invoice dan perubahan status.
- Chat tenant–frontliner.
- CSRF protection sederhana berbasis session.
- Batas akses role dan isolasi data tenant.
- SQLite untuk penggunaan awal, serta dukungan MariaDB/MySQL melalui `DATABASE_URL`.

## Instalasi cepat di Windows

### Cara otomatis

1. Ekstrak folder proyek.
2. Pastikan Python 3.11+ sudah terpasang dan opsi **Add Python to PATH** dicentang.
3. Klik dua kali `install_windows.bat`.
4. Setelah selesai, klik dua kali `run_windows.bat`.
5. Browser akan membuka `http://127.0.0.1:5000`.

### Akun demo

- Frontliner
  - Username: `frontliner`
  - Password: `Frontliner123!`
- Tenant
  - Username: `081234567890`
  - Password: `Tenant123!`
  - ID Tenant: `TNT-DEMO-001`

## Instalasi manual

```bat
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python seed.py
python run.py
```

## Menggunakan MariaDB dari XAMPP

1. Jalankan Apache dan MySQL dari XAMPP.
2. Buat database:

```sql
CREATE DATABASE tenant_portal CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

3. Salin `.env.example` menjadi `.env`.
4. Ubah konfigurasi:

```env
SECRET_KEY=ganti-dengan-random-string-panjang
DATABASE_URL=mysql+pymysql://root:@localhost/tenant_portal
```

Jika user MySQL memakai password:

```env
DATABASE_URL=mysql+pymysql://root:PASSWORD_ANDA@localhost/tenant_portal
```

5. Jalankan kembali:

```bat
python seed.py
python run.py
```

> `seed.py` menghapus dan membuat ulang seluruh tabel. Jangan jalankan pada database produksi yang sudah berisi data penting.

## Struktur penting

```text
run.py                         Titik menjalankan aplikasi
seed.py                        Membuat database dan data demo
portal/models.py               Struktur tabel database
portal/routes_public.py        Landing, daftar, dan cek status
portal/routes_auth.py          Login, logout, ubah password
portal/routes_tenant.py        Seluruh halaman tenant
portal/routes_frontliner.py    Dashboard dan proses frontliner
portal/templates/              Tampilan HTML
portal/static/                 CSS, JavaScript, dan SVG
portal/uploads/applications/   Lampiran pengajuan
```

## Prinsip keamanan tenant

Akun tenant mempunyai `tenant_id`. Route tenant **tidak menerima tenant_id dari URL atau form** untuk mengambil data. Semua query memakai:

```python
current_user.tenant_id
```

Contoh:

```python
InventoryTransaction.query.filter_by(
    tenant_id=current_user.tenant_id
).all()
```

Dengan konsep ini, tenant A tidak dapat mengganti parameter untuk membuka data tenant B.

## Integrasi ke sistem MYFORM lama

Aplikasi ini dibuat sebagai proyek Python mandiri. Integrasi dengan tabel barang masuk/keluar MYFORM dapat dilakukan dengan salah satu cara:

1. Menggunakan database MariaDB yang sama dan menambahkan `tenant_id` pada tabel terkait.
2. Membuat tabel relasi antara nomor pendaftaran customer dan `tenant_id`.
3. Mengambil data laporan dari tabel lama melalui query SQLAlchemy, tetapi tetap memfilter `tenant_id`.

Untuk integrasi produksi, setiap tabel operasional seperti `barang_masuk`, `barang_keluar`, `loading`, `invoice`, dan `chat` sebaiknya mempunyai kolom `tenant_id` yang memiliki foreign key ke tabel `tenants.id`.

## Catatan produksi

- Ganti `SECRET_KEY`.
- Matikan `debug=True` pada `run.py`.
- Gunakan HTTPS saat dipasang online.
- Atur backup database dan folder upload.
- Gunakan server WSGI seperti Waitress atau Gunicorn, bukan Flask development server.
- Jangan mengirim password awal melalui grup umum. Kirim melalui kontak customer yang telah diverifikasi.
