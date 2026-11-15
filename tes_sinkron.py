"""Tes sinkronisasi: memastikan semua struktur data bekerja bersama pada sistem utama.

Yang diuji (memakai kelas model asli dan kelas Perpustakaan):
    1. Array <-> BST (data buku) sinkron saat muat, tambah, ubah, hapus
    2. Hash Table anggota sinkron dengan file anggota.csv
    3. Linked List riwayat <-> Hash Table pinjaman aktif sinkron
    4. Alur pinjam -> antre (Queue) -> kembalikan (FIFO) -> undo (Stack, LIFO)
    5. Graph rak dari Perpustakaan sama dengan graph dari muat_graph_rak (file CSV)

Jalankan dari folder paling luar project:  python tes_sinkron.py
"""
import contextlib
import io
import os

from perpustakaan import Perpustakaan, baca_csv
from structures.graph import muat_graph_rak

FOLDER = "data"


def harus_error(fungsi, kata_kunci):
    """Memastikan fungsi melempar ValueError yang pesannya memuat kata_kunci."""
    try:
        fungsi()
    except ValueError as e:
        assert kata_kunci in str(e), f"Pesan error tidak sesuai: {e}"
        return
    raise AssertionError(f"Seharusnya ValueError ({kata_kunci})")


def senyap():
    """Menyenyapkan pesan [RESIZE] dari Hash Table."""
    return contextlib.redirect_stdout(io.StringIO())


# ---------------------------------------------------------------------------
# 0) Muat data
# ---------------------------------------------------------------------------
app = Perpustakaan()
ringkas = app.muat_data(FOLDER)

baris_buku = baca_csv(os.path.join(FOLDER, "buku.csv"))
baris_anggota = baca_csv(os.path.join(FOLDER, "anggota.csv"))
baris_trx = baca_csv(os.path.join(FOLDER, "transaksi.csv"))
baris_rak = baca_csv(os.path.join(FOLDER, "rak.csv"))

assert ringkas["buku"] == len(baris_buku) >= 100
assert ringkas["anggota"] == len(baris_anggota) >= 100
assert ringkas["transaksi"] == len(baris_trx) >= 100
assert ringkas["rak"] == len(baris_rak)
assert ringkas["aksi_tercatat"] == 0

# ---------------------------------------------------------------------------
# 1) Array <-> BST (buku)
# ---------------------------------------------------------------------------
id_buku_array = [b.id_buku for b in app.daftar_buku]
assert len(app.daftar_buku) == len(app.pohon_buku) == len(baris_buku)
assert app.pohon_buku.inorder() == sorted(id_buku_array)       # BST berisi buku yang sama
for b in app.daftar_buku:
    assert app.pohon_buku.search(b.id_buku) is b               # objek yang sama di kedua struktur
assert app.pohon_buku.tinggi() < len(app.daftar_buku) // 2     # tidak miring

baru = app.tambah_buku("B901", "Buku Uji", "Penulis Uji", "Novel", 2024, "rak-nov")
assert app.cari_buku("b901") is baru is app.daftar_buku.search("B901")
assert len(app.daftar_buku) == len(app.pohon_buku) == len(baris_buku) + 1
harus_error(lambda: app.tambah_buku("B901", "X", "Y", "Z", 2020, "RAK-NOV"), "sudah dipakai")

app.ubah_buku("B901", judul="Judul Uji Diubah")
assert app.cari_buku("B901") is app.daftar_buku.search("B901")  # tetap sinkron setelah ubah
assert app.cari_buku("B901").judul == "Judul Uji Diubah"

app.hapus_buku("B901")
assert app.cari_buku("B901") is None and app.daftar_buku.search("B901") is None
assert len(app.daftar_buku) == len(app.pohon_buku) == len(baris_buku)

# ---------------------------------------------------------------------------
# 2) Hash Table anggota
# ---------------------------------------------------------------------------
assert len(app.tabel_anggota) == len(baris_anggota)
assert app.tabel_anggota.jumlah_resize() >= 1                   # 100 data pasti memicu resize
assert app.tabel_anggota.load_factor() <= app.tabel_anggota.BATAS_LOAD_FACTOR
for baris in baris_anggota:
    a = app.cari_anggota(baris["id_anggota"])
    assert a is not None and a.nama == baris["nama"] and a.kontak == baris["kontak"]
assert app.cari_anggota("A99999") is None

with senyap():
    app.tambah_anggota("A901", "Anggota Uji", "081200000901")
assert app.cari_anggota("a901").nama == "Anggota Uji"
app.hapus_anggota("A901")
assert app.cari_anggota("A901") is None
assert len(app.tabel_anggota) == len(baris_anggota)

# ---------------------------------------------------------------------------
# 3) Linked List riwayat <-> Hash Table pinjaman aktif
# ---------------------------------------------------------------------------
assert len(app.riwayat) == len(baris_trx)
assert [t.id_transaksi for t in app.riwayat] == [b["id_transaksi"] for b in baris_trx]  # urut file
aktif = app.daftar_dipinjam()
assert len(aktif) == len(app.pinjaman_aktif) == ringkas["sedang_dipinjam"]
for t in aktif:
    assert app.pinjaman_aktif.search(t.id_buku) is t            # objek sama di List dan Hash Table
    assert app.riwayat.search(t.id_transaksi) is t
    assert app.cari_buku(t.id_buku) is not None                 # buku yang dipinjam memang ada di BST
    assert app.cari_anggota(t.id_anggota) is not None           # anggota peminjam ada di Hash Table

# ---------------------------------------------------------------------------
# 4) Alur pinjam -> antre -> kembalikan -> undo
# ---------------------------------------------------------------------------
id_anggota = [b["id_anggota"] for b in baris_anggota]
a1, a2, a3 = id_anggota[0], id_anggota[1], id_anggota[2]
bebas = next(b.id_buku for b in app.daftar_buku if app.pinjaman_aktif.search(b.id_buku) is None)
n_riwayat = len(app.riwayat)
n_aktif = len(app.pinjaman_aktif)

# a1 meminjam buku bebas: Linked List + Hash Table + Stack terisi
status, t1 = app.pinjam(a1, bebas, "2026-11-12")
assert status == "DIPINJAM" and t1.sedang_dipinjam()
assert len(app.riwayat) == n_riwayat + 1 and app.riwayat.search(t1.id_transaksi) is t1
assert app.pinjaman_aktif.search(bebas) is t1 and len(app.pinjaman_aktif) == n_aktif + 1
assert app.riwayat_aksi.peek().jenis == "PINJAM" and app.riwayat_aksi.peek().transaksi is t1

# a2 dan a3 mengantre (Queue) karena buku sedang dipinjam
assert app.pinjam(a2, bebas, "2026-11-12") == ("ANTRE", 1)
assert app.pinjam(a3, bebas, "2026-11-12") == ("ANTRE", 2)
assert len(app.riwayat) == n_riwayat + 1                         # antre tidak menambah riwayat
assert len(app.antrean_untuk(bebas)) == 2 and app.antrean_untuk(bebas).front() == a2
harus_error(lambda: app.pinjam(a2, bebas), "sudah ada dalam antrean")
harus_error(lambda: app.pinjam(a1, bebas), "sedang meminjam")
harus_error(lambda: app.hapus_buku(bebas), "sedang dipinjam")

# kembalikan: a2 (terdepan) otomatis meminjam -> prinsip FIFO
lama, berikut = app.kembalikan(bebas, "2026-11-13")
assert lama is t1 and not t1.sedang_dipinjam() and t1.tanggal_kembali == "2026-11-13"
assert berikut.id_anggota == a2 and berikut.sedang_dipinjam()
assert app.pinjaman_aktif.search(bebas) is berikut
assert len(app.riwayat) == n_riwayat + 2
assert len(app.antrean_untuk(bebas)) == 1 and app.antrean_untuk(bebas).front() == a3
assert len(app.riwayat_aksi) == 3                                # PINJAM, KEMBALI, PINJAM (antrean)

# undo (Stack, LIFO): PINJAM a2 -> KEMBALI a1 -> PINJAM a1
aksi = app.batalkan_aksi_terakhir()
assert aksi.jenis == "PINJAM" and aksi.transaksi is berikut
assert app.pinjaman_aktif.search(bebas) is None and len(app.riwayat) == n_riwayat + 1
aksi = app.batalkan_aksi_terakhir()
assert aksi.jenis == "KEMBALI" and aksi.transaksi is t1 and t1.sedang_dipinjam()
assert app.pinjaman_aktif.search(bebas) is t1
aksi = app.batalkan_aksi_terakhir()
assert aksi.jenis == "PINJAM" and aksi.transaksi is t1
assert app.pinjaman_aktif.search(bebas) is None
assert len(app.riwayat) == n_riwayat and len(app.pinjaman_aktif) == n_aktif
assert app.riwayat_aksi.is_empty()
harus_error(lambda: app.batalkan_aksi_terakhir(), "Tidak ada aksi")

# input tidak valid / data tidak ditemukan
harus_error(lambda: app.pinjam("A99999", bebas), "tidak ditemukan")
harus_error(lambda: app.pinjam(a1, "B99999"), "tidak ditemukan")
harus_error(lambda: app.kembalikan(bebas), "tidak sedang dipinjam")

# ---------------------------------------------------------------------------
# 5) Graph rak: Perpustakaan vs muat_graph_rak (path diberikan eksplisit)
# ---------------------------------------------------------------------------
graph_csv = muat_graph_rak(os.path.join(FOLDER, "rak.csv"),
                           os.path.join(FOLDER, "koneksi_rak.csv"))
graph_app = app.graph_rak
assert graph_app.jumlah_simpul() == graph_csv.jumlah_simpul() == len(baris_rak)
assert graph_app.jumlah_sisi() == graph_csv.jumlah_sisi()
assert graph_app.daftar_simpul() == graph_csv.daftar_simpul()
awal = graph_app.daftar_simpul()[0]
assert graph_app.bfs(awal) == graph_csv.bfs(awal)
assert graph_app.dfs(awal) == graph_csv.dfs(awal)
assert sorted(graph_app.bfs(awal)) == sorted(graph_app.dfs(awal)) == sorted(graph_app.daftar_simpul())
for s in graph_app.daftar_simpul():                              # graph tidak berarah: tetangga timbal balik
    for tetangga in graph_app.tetangga(s):
        assert s in graph_app.tetangga(tetangga)

# setiap buku menunjuk rak yang ada di graph; rute dari rak buku ke rak lain ada
for b in app.daftar_buku:
    assert graph_app.cari_indeks(b.id_rak) != -1
buku, rak = app.lokasi_buku(bebas)
tujuan = next(s for s in graph_app.daftar_simpul() if s != rak.id_rak)
rute, total = app.rute_rak(rak.id_rak, tujuan)
assert rute[0] == rak.id_rak and rute[-1] == tujuan and total > 0
harus_error(lambda: app.rute_rak(rak.id_rak, "RAK-XXX"), "harus ada")

print("SINKRONISASI LULUS: Array, BST, Hash Table, Linked List, Stack, Queue, dan Graph "
      "bekerja bersama pada sistem utama")