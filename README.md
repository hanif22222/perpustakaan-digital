# perpustakaan-digital
UAS Struktur Data - Sistem Manajemen Perpustakaan Digital
Proyek UAS mata kuliah Struktur Data (PIF251315), Kasus 1: Sistem Manajemen Perpustakaan Digital.

Program Studi Teknik Informatika, Fakultas Sains dan Teknologi, Universitas Islam Negeri Sultan Syarif Kasim Riau. Tahun akademik 2025/2026.
Deskripsi
Aplikasi berbasis terminal (CLI) yang ditulis dengan Python dan pendekatan OOP untuk mengelola perpustakaan perguruan tinggi: koleksi buku, anggota, peminjaman dan pengembalian, antrean peminjam, riwayat transaksi, dan lokasi rak.

Seluruh struktur data dibuat sendiri tanpa memakai struktur data siap pakai bawaan Python sebagai pengganti inti (tanpa dict, deque, heapq, dan sejenisnya). Setiap struktur data benar-benar dipakai oleh fitur aplikasi, bukan sekadar dibuat.

Semua data adalah data simulasi. Tidak ada data pribadi yang asli.
Anggota Kelompok (Kelompok 1)
Nama	NIM	Bagian utama
M. Hanif Albaihaqi	12550112424	Array/List, Linked List, BST, kelas model, generate_data.py
Andra Ahlam Jonnius	12550112368	Stack, Queue, Hash Table, Graph (BFS/DFS), benchmark.py, analisis_bigo.py
Menu aplikasi (main.py dan perpustakaan.py), validasi input, tes, README, dan laporan dikerjakan bersama.
Fitur dan Struktur Data yang Dipakai
Fitur	Struktur data	File
Daftar koleksi buku dan daftar rak	Array dinamis	structures/array_list.py
Cari buku berdasarkan ID Buku	BST (dengan preorder, inorder, postorder)	structures/bst.py
Cari anggota berdasarkan ID Anggota	Hash Table (chaining, load factor, resizing)	structures/hash_table.py
Pinjaman aktif dan antrean per buku	Hash Table yang berisi Queue	structures/hash_table.py, structures/antrean.py
Antrean peminjam (FIFO)	Queue	structures/antrean.py
Riwayat transaksi	Linked List	structures/linked_list.py
Batalkan aksi terakhir (LIFO)	Stack	structures/stack.py
Keterhubungan dan rute antar rak	Graph (adjacency list, BFS, DFS)	structures/graph.py
Menu aplikasi
1. Kelola buku: lihat semua, cari berdasarkan ID, tambah, ubah, hapus, lokasi rak sebuah buku.
2. Kelola anggota: cari, tambah, hapus, dan info Hash Table (load factor, collision, resizing).
3. Peminjaman dan pengembalian: pinjam, kembalikan, batalkan aksi terakhir (undo), lihat riwayat aksi (isi Stack), riwayat transaksi, antrean sebuah buku, dan daftar buku yang sedang dipinjam.
4. Rak dan graph: daftar rak, adjacency list, penelusuran BFS dan DFS, serta rute antar rak.
5. Demo struktur data: BST dan tiga traversal, Hash Table (collision, load factor, resizing), Stack dan Queue, serta variasi graph (berarah atau tidak, berbobot atau tidak).
6. Ringkasan data.
Aturan yang dipakai aplikasi
- Setiap judul buku dianggap 1 eksemplar. Buku yang sedang dipinjam tidak tersedia, dan peminjam berikutnya masuk antrean buku itu.
- Saat buku dikembalikan dan ada antrean, anggota yang paling depan otomatis meminjamnya (FIFO).
- Data buku dimasukkan ke BST dalam urutan acak (seed tetap) agar pohon tidak miring.
- Hash Table memakai chaining, dan kapasitasnya digandakan (resizing) saat load factor melewati 0,75.
- Graph rak bersifat tidak berarah dan berbobot (jarak dalam meter).
- Undo membatalkan aksi pinjam dan kembali. Membatalkan peminjaman otomatis dari antrean tidak mengembalikan anggotanya ke antrean.
Kebutuhan
- Python 3.10 atau lebih baru (diuji pada Python 3.13 dan 3.14).
- Aplikasi utama tidak membutuhkan library tambahan, cukup pustaka standar Python.
- matplotlib hanya dibutuhkan jika ingin membuat grafik hasil pengukuran waktu lewat benchmark.py. File itu berdiri sendiri dan tidak dipakai oleh aplikasi.
Cara Menjalankan
Semua perintah dijalankan dari folder paling luar project (folder yang berisi main.py), karena program membaca data dari folder data.
git clone https://github.com/hanif22222/perpustakaan-digital.git
cd perpustakaan-digital
python main.py
Pilih menu dengan mengetik nomornya, lalu tekan Enter. Contoh alur: buka menu 3 (Peminjaman), pinjam buku yang sedang dipinjam sampai masuk antrean, lalu kembalikan bukunya dan lihat anggota terdepan di antrean otomatis meminjam.
Analisis kompleksitas (Big-O)
python analisis_bigo.py   # tabel Big-O, penjelasan, dan kompleksitas tiap fitur
pip install matplotlib    # hanya jika ingin grafik
python benchmark.py       # mengukur waktu insert, search, delete pada 100, 1.000, 10.000 data
benchmark.py menyimpan hasilnya di folder hasil_benchmark (CSV, informasi pengujian, dan grafik). Gunakan python benchmark.py --tanpa-grafik untuk melewati pembuatan grafik, dan python benchmark.py --help untuk pilihan lain.
Membuat data besar (opsional)
python generate_data.py   # membuat data 100, 1.000, 10.000 record di data/bench
Struktur Folder
perpustakaan-digital/
├── data/                  data simulasi (CSV)
├── models/                kelas model: Buku, Anggota, Transaksi, Rak, dan validasi.py
├── structures/            struktur data buatan sendiri
├── hasil_benchmark/       hasil pengukuran waktu (dibuat oleh benchmark.py)
├── main.py                menu CLI
├── perpustakaan.py        logika aplikasi yang menyatukan semua struktur data
├── analisis_bigo.py       analisis Big-O di terminal (alat bantu laporan)
├── benchmark.py           pengukuran waktu dan grafik (alat bantu laporan)
├── generate_data.py       pembuat data besar untuk pengukuran waktu
├── tes_hanif.py, tes_model.py, tes_aplikasi.py, tes_sinkron.py
└── README.md
Data Simulasi
File	Isi	Jumlah
data/buku.csv	id_buku, judul, penulis, kategori, tahun_terbit, id_rak	100 (5 kategori × 20)
data/anggota.csv	id_anggota, nama, kontak	100
data/transaksi.csv	id_transaksi, id_anggota, id_buku, tanggal_pinjam, tanggal_kembali, status	100 (85 dikembalikan, 15 dipinjam)
data/rak.csv	id_rak, nama_rak, lokasi	5
data/koneksi_rak.csv	rak_asal, rak_tujuan, jarak_m	5 (untuk graph)
Kategori buku: Novel, Komik, Sejarah, Jurnal, dan Ilmu Pengetahuan, masing-masing dengan satu rak.