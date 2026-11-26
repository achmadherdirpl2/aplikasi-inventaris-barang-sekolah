SIP - SISTEM INVENTARIS BARANG SEKOLAH
======================================

FITUR
- Login admin
- Dashboard ringkasan aset
- CRUD data barang (tambah, edit, hapus, cari)
- Kelola kategori dan ruangan
- Transaksi barang masuk dan keluar (stok diperbarui otomatis)
- Laporan Excel (.xlsx) dan PDF
- Database lokal SQLite agar aplikasi langsung dapat dicoba tanpa konfigurasi server

LOGIN AWAL
Username: admin
Password: admin123

CARA MENJALANKAN DI WINDOWS / VS CODE
1. Ekstrak ZIP ke folder.
2. Install Python 3.10 atau lebih baru.
3. Buka folder melalui VS Code.
4. Buka Terminal > New Terminal.
5. Jalankan:
   py -m pip install -r requirements.txt
6. Jalankan:
   py main.py

Database inventaris.db akan dibuat otomatis saat pertama kali aplikasi dibuka.
Jangan menghapus file inventaris.db jika ingin menyimpan data.

EKSPOR
Menu Laporan menyediakan ekspor Excel dan PDF. File dibuat pada lokasi yang kamu pilih.

CATATAN MYSQL / XAMPP
Aplikasi versi siap-jalankan ini memakai SQLite lokal agar tidak gagal saat MySQL/XAMPP
belum aktif. File database_mysql.sql disertakan sebagai rancangan skema MySQL untuk
pengembangan/penyesuaian tahap berikutnya. requirements.txt juga menyertakan driver
mysql-connector-python. Untuk tugas yang mewajibkan koneksi MySQL aktif, database layer
perlu dikonfigurasi ke server MySQL sekolah/lokal sebelum presentasi.

KEAMANAN
Ganti password awal sebelum aplikasi dipakai untuk data sungguhan. Akun demo admin
hanya untuk percobaan awal.

TEMA TAMPILAN
Versi ini menggunakan tema terang (putih, biru muda, dan aksen biru), bukan latar hitam.
