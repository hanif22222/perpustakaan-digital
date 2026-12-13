"""Penjelasan analisis kompleksitas (Big-O) yang ditampilkan di terminal.

File ini BERDIRI SENDIRI, tidak dipakai oleh main.py dan tidak ada hubungannya dengan aplikasi.
Fungsinya sebagai alat bantu laporan (seperti file tes_*.py). Isinya murni teks hasil analisis teori.

Cara menjalankan (dari folder paling luar project):
    python analisis_bigo.py              # tabel Big-O, penjelasan, dan kompleksitas fitur
    python analisis_bigo.py tabel        # hanya tabel Big-O keempat struktur data
    python analisis_bigo.py penjelasan   # hanya penjelasan kenapa kompleksitasnya begitu
    python analisis_bigo.py fitur        # hanya kompleksitas fitur aplikasi

Tabel Big-O juga ditampilkan di awal keluaran benchmark.py sebelum hasil ukur.

Analisis fitur (tampilkan_per_fitur) disusun dari kode perpustakaan.py saat ini.
Jika kode berubah, tabel FITUR di bawah perlu diperiksa ulang.

Notasi: n = jumlah data. O(1) = konstan, O(log n) = logaritmik, O(n) = linear.
"""

import textwrap

LEBAR = 100

# (struktur, operasi, best, average, worst, keterangan)
TABEL_BIGO = [
    ("Array/List", "Insert (di akhir)", "O(1)", "O(1)", "O(n)",
     "Rata-rata O(1) (amortized). O(n) hanya saat array penuh lalu kapasitas digandakan dan semua elemen disalin."),
    ("Array/List", "Search (linear)", "O(1)", "O(n)", "O(n)",
     "Best: elemen ada di posisi pertama. Worst: elemen terakhir atau tidak ada."),
    ("Array/List", "Delete (by key)", "O(n)", "O(n)", "O(n)",
     "Mencari i langkah lalu menggeser sisanya (n-i-1 langkah), totalnya selalu sekitar n. "
     "Hanya menghapus index terakhir (delete_at) yang O(1)."),
    ("Linked List", "Insert (di akhir)", "O(1)", "O(1)", "O(1)",
     "Ada penunjuk tail, jadi tidak perlu menelusuri list."),
    ("Linked List", "Search", "O(1)", "O(n)", "O(n)",
     "Best: data ada di head. Selebihnya menelusuri node satu per satu."),
    ("Linked List", "Delete (by key)", "O(1)", "O(n)", "O(n)",
     "Best: data ada di head. Memutus node itu sendiri O(1), yang mahal adalah mencarinya."),
    ("BST", "Insert", "O(1)", "O(log n)", "O(n)",
     "Best: tempat kosong langsung di bawah akar. Worst: pohon miring (data dimasukkan berurutan)."),
    ("BST", "Search", "O(1)", "O(log n)", "O(n)",
     "Best: key ada di akar. Worst: pohon miring, tingginya n."),
    ("BST", "Delete", "O(1)", "O(log n)", "O(n)",
     "Best: akar tanpa anak. Node dengan dua anak diganti inorder successor. Worst: pohon miring."),
    ("Hash Table", "Insert", "O(1)", "O(1)", "O(n)",
     "Worst: semua key menumpuk di satu slot, atau satu insert yang memicu resizing (O(n), tetapi jarang)."),
    ("Hash Table", "Search", "O(1)", "O(1)", "O(n)",
     "Rata-rata rantai pendek karena load factor dijaga di bawah 0,75 lewat resizing."),
    ("Hash Table", "Delete", "O(1)", "O(1)", "O(n)",
     "Sama seperti search, lalu memutus node dari rantai."),
]

PENJELASAN = [
    ("Array/List",
     "Elemen berjajar di memori, jadi akses lewat index langsung (O(1)). Menambah di akhir cepat, dan ketika "
     "penuh kapasitas digandakan: satu kali mahal (O(n)) tetapi jarang, sehingga rata-ratanya tetap O(1). "
     "Mencari harus menelusuri dari depan. Menghapus berarti mencari lalu menggeser elemen sesudahnya."),
    ("Linked List",
     "Node saling bertaut tanpa index. Karena ada penunjuk tail, menambah di akhir O(1). Mencari dan menghapus "
     "harus menelusuri node satu per satu, jadi O(n), kecuali datanya kebetulan ada di head."),
    ("BST",
     "Setiap perbandingan membuang satu cabang pohon. Jika pohon seimbang, tingginya sekitar log2(n), jadi "
     "O(log n). Tetapi BST biasa tidak menyeimbangkan diri: kalau ID dimasukkan berurutan, pohon menjadi satu "
     "rantai setinggi n dan semuanya berubah O(n). Karena itu data buku kami dimasukkan dalam urutan acak."),
    ("Hash Table",
     "Fungsi hash langsung menunjuk slot, tanpa menelusuri data lain. Dua key yang jatuh ke slot sama (collision) "
     "disambung dalam satu rantai (chaining). Selama load factor dijaga di bawah 0,75 lewat resizing, rantainya "
     "pendek sehingga insert, search, dan delete rata-rata O(1). Kasus terburuk O(n) terjadi jika semua key bertabrakan."),
]

# (fitur, rincian operasi, kompleksitas rata-rata, struktur penentu)
FITUR = [
    ("Cari buku (ID)", "BST search", "O(log n)", "BST"),
    ("Cari anggota (ID)", "Hash Table search", "O(1)", "Hash Table"),
    ("Pinjam buku (tersedia)",
     "cari anggota O(1) + cari buku O(log n) + cek pinjaman aktif O(1) + Linked List insert O(1) + "
     "Hash Table insert O(1) + Stack push O(1)", "O(log n)", "BST"),
    ("Pinjam buku (antre)",
     "cari anggota O(1) + cari buku O(log n) + cek penanda antre O(1) + Queue enqueue O(1)", "O(log n)", "BST"),
    ("Kembalikan buku",
     "cek pinjaman aktif O(1) + Stack push O(1) + Queue dequeue O(1) + (jika ada antrean) meminjamkan otomatis O(log n)",
     "O(log n)", "BST"),
    ("Undo pinjam", "Stack pop O(1) + Linked List delete menelusuri riwayat", "O(n)", "Linked List"),
    ("Undo kembali", "Stack pop O(1) + Hash Table insert O(1)", "O(1)", "Stack, Hash Table"),
    ("Riwayat satu anggota", "menelusuri seluruh Linked List riwayat", "O(n)", "Linked List"),
    ("Hapus anggota", "mengecek pinjaman aktif dengan menelusuri seluruh riwayat", "O(n)", "Linked List"),
    ("Tambah buku", "cek ID di BST O(log n) + Array insert O(1) + BST insert O(log n)", "O(log n)", "BST"),
    ("Ubah buku", "cari di BST O(log n) + mencari index di Array secara linear O(n) + BST insert", "O(n)", "Array"),
    ("Hapus buku", "Array delete (cari + geser) O(n) + BST delete O(log n)", "O(n)", "Array"),
    ("Lihat semua buku", "membaca seluruh Array", "O(n)", "Array"),
    ("Memuat data buku saat mulai",
     "tiap buku dicek ID kembar dengan Array search O(n), jadi n kali O(n)", "O(n^2)", "Array"),
]

KESIMPULAN_FITUR = (
    "Fitur yang paling sering dipakai (cari, pinjam, kembalikan) cepat karena bertumpu pada BST dan Hash Table. "
    "Fitur yang harus menelusuri Linked List atau Array (undo pinjam, hapus anggota, ubah dan hapus buku, memuat "
    "data) bersifat O(n) atau lebih. Untuk 100 data itu tidak terasa, tetapi akan terasa pada data besar. "
    "Perbaikan yang mungkin: cek ID kembar saat memuat memakai hasil insert BST (O(log n)), dan mencatat "
    "transaksi aktif per anggota di Hash Table agar hapus anggota tidak perlu menelusuri riwayat."
)


def _tulis(teks, indent=0):
    print(textwrap.fill(teks, width=LEBAR, initial_indent=" " * indent, subsequent_indent=" " * indent))


def tampilkan_tabel_bigo():
    """Tabel Big-O keempat struktur data (best, average, worst) beserta keterangannya."""
    print("\n" + "=" * LEBAR)
    print(" TABEL BIG-O (n = jumlah data)")
    print("=" * LEBAR)
    print(f"{'Struktur':<12}{'Operasi':<19}{'Best':<7}{'Average':<10}{'Worst':<7}")
    print("-" * LEBAR)
    terakhir = None
    for struktur, operasi, best, rata, worst, ket in TABEL_BIGO:
        if terakhir is not None and struktur != terakhir:
            print("-" * LEBAR)
        terakhir = struktur
        print(f"{struktur:<12}{operasi:<19}{best:<7}{rata:<10}{worst:<7}")
        _tulis(ket, indent=4)
    print("-" * LEBAR)
    print("Best = kasus paling cepat, Average = kasus rata-rata (data acak), Worst = kasus paling lambat.")


def tampilkan_penjelasan():
    """Penjelasan singkat kenapa tiap struktur data punya kompleksitas seperti di tabel."""
    print("\n" + "=" * LEBAR)
    print(" KENAPA KOMPLEKSITASNYA BEGITU")
    print("=" * LEBAR)
    for nama, teks in PENJELASAN:
        print(f"\n{nama}")
        _tulis(teks, indent=2)


def tampilkan_per_fitur():
    """Kompleksitas fitur aplikasi (analisis keseluruhan), disusun dari perpustakaan.py."""
    print("\n" + "=" * LEBAR)
    print(" KOMPLEKSITAS FITUR APLIKASI (rata-rata, n = jumlah data)")
    print("=" * LEBAR)
    for fitur, rincian, kompleks, penentu in FITUR:
        print(f"\n{fitur:<30} {kompleks:<9} penentu: {penentu}")
        _tulis(rincian, indent=4)
    print()
    _tulis("Kesimpulan: " + KESIMPULAN_FITUR)


def main(argumen):
    bagian = argumen[0].lower() if argumen else "semua"
    if bagian not in ("semua", "tabel", "penjelasan", "fitur"):
        print("Pilihan tidak dikenal. Gunakan: tabel, penjelasan, atau fitur (kosongkan untuk menampilkan semuanya).")
        return 1
    if bagian in ("semua", "tabel"):
        tampilkan_tabel_bigo()
    if bagian in ("semua", "penjelasan"):
        tampilkan_penjelasan()
    if bagian in ("semua", "fitur"):
        tampilkan_per_fitur()
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main(sys.argv[1:]))