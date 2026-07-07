# Rencana Integrasi dengan MYFORM PHP Lama

Proyek Python ini berjalan mandiri. File lama `form_barangmasuk.php` disimpan di folder `docs/legacy_reference/` hanya sebagai referensi dan **tidak dijalankan oleh Flask**.

Agar data barang masuk dan keluar dari MYFORM lama muncul pada dashboard tenant, struktur data lama perlu dihubungkan dengan `tenant_id`.

## Prinsip utama

Jangan memakai NIK atau nomor WhatsApp sebagai kunci relasi utama aktivitas gudang. Nomor tersebut boleh dipakai untuk pencarian atau username, tetapi hubungan data operasional harus memakai ID internal:

```text
tenants.id -> barang_masuk.tenant_id
           -> barang_keluar.tenant_id
           -> loading_requests.tenant_id
           -> invoices.tenant_id
```

## Contoh penambahan kolom

Sesuaikan nama tabel dengan database MYFORM yang sebenarnya.

```sql
ALTER TABLE barang_masuk
ADD COLUMN tenant_id INT NULL,
ADD INDEX idx_barang_masuk_tenant_id (tenant_id);

ALTER TABLE barang_keluar
ADD COLUMN tenant_id INT NULL,
ADD INDEX idx_barang_keluar_tenant_id (tenant_id);
```

Setelah data lama sudah dipetakan, ubah menjadi wajib:

```sql
ALTER TABLE barang_masuk MODIFY tenant_id INT NOT NULL;
ALTER TABLE barang_keluar MODIFY tenant_id INT NOT NULL;
```

Jika tabel tenant Python dan tabel lama berada pada database yang sama, foreign key dapat ditambahkan setelah tipe kolom sesuai:

```sql
ALTER TABLE barang_masuk
ADD CONSTRAINT fk_barang_masuk_tenant
FOREIGN KEY (tenant_id) REFERENCES tenants(id);

ALTER TABLE barang_keluar
ADD CONSTRAINT fk_barang_keluar_tenant
FOREIGN KEY (tenant_id) REFERENCES tenants(id);
```

## Tahapan pemindahan yang aman

1. Backup database MYFORM.
2. Tambahkan tabel `tenants` dan `users` atau gunakan tabel dari aplikasi Flask.
3. Tambahkan `tenant_id` dalam keadaan boleh NULL.
4. Buat pemetaan data customer lama ke tenant yang benar.
5. Isi `tenant_id` seluruh data lama.
6. Cek apakah masih ada data tanpa tenant.
7. Setelah bersih, ubah `tenant_id` menjadi NOT NULL.
8. Ubah form barang masuk/keluar agar tenant dipilih atau diturunkan dari nomor pendaftaran yang sudah terhubung.
9. Dashboard tenant selalu mengambil data memakai `current_user.tenant_id`.

## Catatan penting

Integrasi langsung belum dilakukan karena perlu mengetahui nama tabel, nama kolom, primary key, dan hubungan data pada database MYFORM aktif. Jangan menjalankan perintah ALTER pada database produksi sebelum backup dan pengecekan struktur tabel.
