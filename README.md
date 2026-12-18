# Sistem Manajemen Perpustakaan Digital

**Proyek UAS Struktur Data (PIF251315)**  
Kasus 1: Sistem Manajemen Perpustakaan Digital

Program Studi Teknik Informatika  
Fakultas Sains dan Teknologi  
Universitas Islam Negeri Sultan Syarif Kasim Riau  
Tahun Akademik 2025/2026

---

## Deskripsi

Aplikasi berbasis terminal (CLI) yang dikembangkan menggunakan Python dengan pendekatan Object-Oriented Programming (OOP) untuk mengelola sistem perpustakaan perguruan tinggi.

Aplikasi ini mencakup pengelolaan koleksi buku, anggota, peminjaman dan pengembalian, antrean peminjam, riwayat transaksi, serta lokasi rak buku.

Seluruh struktur data dibuat sendiri tanpa menggunakan struktur data siap pakai bawaan Python sebagai pengganti inti, seperti `dict`, `deque`, `heapq`, dan sejenisnya. Setiap struktur data benar-benar digunakan dalam fitur aplikasi, bukan sekadar dibuat.

> **Catatan:** Seluruh data yang digunakan merupakan data simulasi dan tidak menggunakan data pribadi yang sebenarnya.

---

## Anggota Kelompok

**Kelompok 1**

| Nama | NIM | Bagian Utama |
|---|---|---|
| M. Hanif Albaihaqi | 12550112424 | Array/List, Linked List, BST, kelas model, `generate_data.py` |
| Andra Ahlam Jonnius | 12550112368 | Stack, Queue, Hash Table, Graph (BFS/DFS), `benchmark.py`, `analisis_bigo.py` |

Menu aplikasi (`main.py` dan `perpustakaan.py`), validasi input, dokumentasi README, dan laporan dikerjakan bersama.

---

## Fitur dan Struktur Data yang Digunakan

| Fitur | Struktur Data | File |
|---|---|---|
| Daftar koleksi buku dan daftar rak | Array Dinamis | `structures/array_list.py` |
| Pencarian buku berdasarkan ID Buku | Binary Search Tree (BST) | `structures/bst.py` |
| Pencarian anggota berdasarkan ID Anggota | Hash Table (Chaining, Load Factor, Resizing) | `structures/hash_table.py` |
| Pinjaman aktif dan antrean per buku | Hash Table dan Queue | `structures/hash_table.py`, `structures/antrean.py` |
| Antrean peminjam (FIFO) | Queue | `structures/antrean.py` |
| Riwayat transaksi | Linked List | `structures/linked_list.py` |
| Pembatalan aksi terakhir (LIFO) | Stack | `structures/stack.py` |
| Keterhubungan dan rute antar rak | Graph (BFS dan DFS) | `structures/graph.py` |

---

## Menu Aplikasi

Aplikasi memiliki beberapa menu utama:

1. **Kelola Buku**
   - Melihat seluruh koleksi buku.
   - Mencari buku berdasarkan ID.
   - Menambahkan buku.
   - Mengubah informasi buku.
   - Menghapus buku.
   - Melihat lokasi rak buku.

2. **Kelola Anggota**
   - Mencari anggota.
   - Menambahkan anggota.
   - Menghapus anggota.
   - Melihat informasi Hash Table, termasuk load factor, collision, dan resizing.

3. **Peminjaman dan Pengembalian**
   - Melakukan peminjaman buku.
   - Melakukan pengembalian buku.
   - Membatalkan aksi terakhir (Undo).
   - Melihat riwayat aksi dalam Stack.
   - Melihat riwayat transaksi.
   - Melihat antrean peminjam suatu buku.
   - Melihat daftar buku yang sedang dipinjam.

4. **Rak dan Graph**
   - Melihat daftar rak.
   - Melihat adjacency list.
   - Melakukan penelusuran BFS dan DFS.
   - Melihat rute antar rak.

5. **Demo Struktur Data**
   - BST dan tiga traversal (Preorder, Inorder, Postorder).
   - Hash Table (Collision, Load Factor, Resizing).
   - Stack dan Queue.
   - Variasi Graph (berarah atau tidak berarah, berbobot atau tidak berbobot).

6. **Ringkasan Data**
   - Melihat ringkasan data perpustakaan.

---

## Aturan yang Digunakan Aplikasi

- Setiap judul buku dianggap memiliki **1 eksemplar**.
- Buku yang sedang dipinjam tidak tersedia untuk dipinjam anggota lain.
- Peminjam berikutnya akan masuk ke antrean buku tersebut.
- Saat buku dikembalikan dan terdapat antrean, anggota yang berada di posisi paling depan otomatis mendapatkan buku tersebut (FIFO).
- Data buku dimasukkan ke BST dalam urutan acak dengan seed tetap agar pohon tidak miring.
- Hash Table menggunakan metode chaining.
- Kapasitas Hash Table akan digandakan (resizing) ketika load factor melewati 0,75.
- Graph rak bersifat tidak berarah dan berbobot, dengan jarak dalam satuan meter.
- Fitur Undo membatalkan aksi peminjaman dan pengembalian. Pembatalan peminjaman otomatis dari antrean tidak mengembalikan anggota tersebut ke antrean.

---

## Kebutuhan Sistem

- **Python 3.10 atau lebih baru.** Aplikasi telah diuji pada Python 3.13 dan 3.14.
- Aplikasi utama tidak membutuhkan library tambahan karena cukup menggunakan pustaka standar Python.
- `matplotlib` hanya diperlukan jika ingin membuat grafik hasil pengukuran waktu melalui `benchmark.py`.

### Instalasi

Clone repository menggunakan perintah berikut:

```bash
git clone https://github.com/hanif22222/perpustakaan-digital.git
```

Masuk ke folder proyek:

```bash
cd perpustakaan-digital
```

---

## Cara Menjalankan Aplikasi

Pastikan terminal berada di folder utama proyek, yaitu folder yang berisi file `main.py`.

Jalankan aplikasi menggunakan perintah:

```bash
python main.py
```

Pilih menu dengan mengetikkan nomor yang tersedia, kemudian tekan Enter.

**Contoh alur penggunaan:**

Buka menu 3 (Peminjaman dan Pengembalian), lakukan peminjaman buku yang sedang dipinjam hingga anggota masuk ke antrean. Kemudian, kembalikan buku tersebut dan lihat bagaimana anggota yang berada di posisi paling depan antrean otomatis mendapatkan buku.

---

## Analisis Kompleksitas (Big-O)

Untuk melihat tabel Big-O, penjelasan, dan kompleksitas setiap fitur, jalankan:

```bash
python analisis_bigo.py
```

### Benchmark

Benchmark digunakan untuk mengukur waktu operasi Insert, Search, dan Delete pada berbagai ukuran data.

Jika ingin membuat grafik hasil pengukuran, instal terlebih dahulu matplotlib:

```bash
pip install matplotlib
```

Kemudian jalankan:

```bash
python benchmark.py
```

Benchmark melakukan pengujian pada:

- 100 data.
- 1.000 data.
- 10.000 data.

Hasil pengujian disimpan dalam folder `hasil_benchmark`, yang berisi file CSV, informasi pengujian, dan grafik.

Untuk menjalankan benchmark tanpa membuat grafik:

```bash
python benchmark.py --tanpa-grafik
```

Untuk melihat pilihan perintah lainnya:

```bash
python benchmark.py --help
```

---

## Membuat Data Besar (Opsional)

Untuk membuat data simulasi dalam jumlah besar sebagai kebutuhan pengukuran dan pengujian, jalankan:

```bash
python generate_data.py
```

Program akan membuat data sebanyak 100, 1.000, dan 10.000 record di folder `data/bench`.

---

## Struktur Folder Proyek

Berikut adalah struktur folder utama proyek:

```text
perpustakaan-digital/
│
├── data/
│   ├── buku.csv
│   ├── anggota.csv
│   ├── transaksi.csv
│   ├── rak.csv
│   └── koneksi_rak.csv
│
├── models/
│   ├── __init__.py
│   ├── anggota.py
│   ├── buku.py
│   ├── rak.py
│   ├── transaksi.py
│   └── validasi.py
│
├── structures/
│   ├── __init__.py
│   ├── antrean.py
│   ├── array_list.py
│   ├── bst.py
│   ├── graph.py
│   ├── hash_table.py
│   ├── linked_list.py
│   └── stack.py
│
├── hasil_benchmark/
│   ├── grafik_insert.png
│   ├── grafik_search.png
│   ├── hasil_benchmark.csv
│   ├── info_pengujian.txt
│   └── terminal benchmark.txt
│
├── .gitignore
├── analisis_bigo.py
├── benchmark.py
├── generate_data.py
├── main.py
├── perpustakaan.py
└── README.md
```

---

## Data Simulasi

Aplikasi menggunakan beberapa file CSV sebagai sumber data simulasi.

| File | Isi Data | Jumlah |
|---|---|---:|
| `data/buku.csv` | ID Buku, Judul, Penulis, Kategori, Tahun Terbit, ID Rak | 100 |
| `data/anggota.csv` | ID Anggota, Nama, Kontak | 100 |
| `data/transaksi.csv` | ID Transaksi, ID Anggota, ID Buku, Tanggal Pinjam, Tanggal Kembali, Status | 100 |
| `data/rak.csv` | ID Rak, Nama Rak, Lokasi | 5 |
| `data/koneksi_rak.csv` | Rak Asal, Rak Tujuan, Jarak (meter) | 5 |

### Kategori Buku

Terdapat 5 kategori buku dengan masing-masing 20 judul:

1. Novel
2. Komik
3. Sejarah
4. Jurnal
5. Ilmu Pengetahuan

Setiap kategori memiliki satu rak.

### Status Transaksi

Dari total 100 data transaksi simulasi:

- 85 transaksi berstatus dikembalikan.
- 15 transaksi berstatus masih dipinjam.

---

**Sistem Manajemen Perpustakaan Digital**  
Proyek UAS Struktur Data – Kelompok 1  
Program Studi Teknik Informatika  
Universitas Islam Negeri Sultan Syarif Kasim Riau  
Tahun Akademik 2025/2026