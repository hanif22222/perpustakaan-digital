"""Pengukuran waktu insert, search, dan delete untuk analisis Big-O, lengkap dengan grafik untuk laporan.

Yang diukur: Array/List (DynamicArray), Linked List, BST, dan Hash Table buatan sendiri,
pada ukuran data 100, 1.000, dan 10.000 (bisa diubah dengan --ukuran).

Alur program:
  1. Menampilkan tabel Big-O teori (dari analisis_bigo.py).
  2. Mengukur waktu tiap operasi. Setiap pengukuran diulang beberapa kali dan diambil nilai tengahnya
     (median), dengan data dan urutan acak yang selalu sama selama --seed sama.
  3. Menampilkan tabel hasil, lalu membandingkan pertumbuhan waktunya dengan Big-O teori.
  4. Menyimpan hasil ke CSV dan membuat grafik PNG untuk laporan.

Catatan penting tentang grafik: matplotlib HANYA dipakai di fungsi buat_grafik() untuk menggambar
grafik laporan. Aplikasi dan semua struktur data tidak memakainya. Jika matplotlib tidak ada, pengukuran
dan CSV tetap berjalan, dan grafik bisa dibuat dari CSV dengan alat lain (misalnya Excel).

Contoh:
    python benchmark.py                        # ukuran 100, 1000, 10000
    python benchmark.py --ukuran 100 1000      # ukuran lain
    python benchmark.py --tanpa-grafik         # hanya ukur dan simpan CSV
    python benchmark.py --dari-csv hasil_benchmark/hasil_benchmark.csv   # buat ulang grafik saja
"""

import argparse
import contextlib
import csv
import gc
import io
import math
import os
import platform
import random
import statistics
import sys
import time
from datetime import datetime

from structures.array_list import DynamicArray
from structures.bst import BST
from structures.hash_table import HashTable
from structures.linked_list import LinkedList

KUNCI_TIDAK_ADA = "TIDAK-ADA"
OPERASI = ("insert", "search", "delete")
NAMA_STRUKTUR = ("Array/List", "Linked List", "BST", "Hash Table")
KOLOM_CSV = ("struktur", "operasi", "kasus", "skenario", "ukuran_data", "jumlah_operasi",
             "waktu_total_detik", "waktu_per_operasi_us")


# ---------------------------------------------------------------------------
# Struktur yang diukur. Setiap fungsi mengembalikan (insert, search, delete) untuk satu struktur baru.
# Semua dibungkus lambda dengan cara yang sama supaya beban pemanggilannya sebanding.
# ---------------------------------------------------------------------------
def _spek_array():
    s = DynamicArray()
    return (lambda k: s.insert(k)), (lambda k: s.search(k)), (lambda k: s.delete(k))


def _spek_linked_list():
    s = LinkedList()
    return (lambda k: s.insert(k)), (lambda k: s.search(k)), (lambda k: s.delete(k))


def _spek_bst():
    s = BST()
    return (lambda k: s.insert(k, k)), (lambda k: s.search(k)), (lambda k: s.delete(k))


def _spek_hash():
    try:
        s = HashTable(tampilkan_info=False)
    except TypeError:                 # versi HashTable tanpa opsi itu: pesan RESIZE disenyapkan di ukur()
        s = HashTable()
    return (lambda k: s.insert(k, k)), (lambda k: s.search(k)), (lambda k: s.delete(k))


PEMBUAT = {"Array/List": _spek_array, "Linked List": _spek_linked_list,
           "BST": _spek_bst, "Hash Table": _spek_hash}

# Kompleksitas teori yang diharapkan dari hasil ukur: (struktur, operasi, kasus) -> notasi
TEORI = {}
for _op, _nilai in (("insert", "O(1)"), ("search", "O(n)"), ("delete", "O(n)")):
    TEORI[("Array/List", _op, "rata-rata")] = _nilai
TEORI[("Linked List", "insert", "rata-rata")] = "O(1)"
TEORI[("Linked List", "search", "rata-rata")] = "O(n)"
TEORI[("Linked List", "delete", "rata-rata")] = "O(n)"
for _op in OPERASI:
    TEORI[("BST", _op, "rata-rata")] = "O(log n)"
    TEORI[("BST", _op, "terburuk")] = "O(n)"
    TEORI[("Hash Table", _op, "rata-rata")] = "O(1)"
TEORI[("Array/List", "search", "terburuk")] = "O(n)"
TEORI[("Linked List", "search", "terburuk")] = "O(n)"

# Kelas hasil ukur yang dianggap sejalan dengan tiap notasi teori
DIIZINKAN = {"O(1)": ("konstan", "logaritmik"),
             "O(log n)": ("konstan", "logaritmik", "di antara"),
             "O(n)": ("di antara", "linear")}


def rupiah_titik(n):
    """1000 -> '1.000' (pemisah ribuan gaya Indonesia)."""
    return f"{n:,}".replace(",", ".")


# ---------------------------------------------------------------------------
# Data kunci
# ---------------------------------------------------------------------------
def muat_kunci(n, folder_data):
    """Daftar ID buku untuk ukuran n: dari data/bench/buku_{n}.csv jika ada, jika tidak dibuat di memori
    dengan format yang sama seperti generate_data.py. Mengembalikan (daftar kunci, keterangan sumber)."""
    path = os.path.join(folder_data, f"buku_{n}.csv")
    if os.path.isfile(path):
        with open(path, newline="", encoding="utf-8-sig") as f:
            kunci = [baris["id_buku"].strip() for baris in csv.DictReader(f)]
        if len(kunci) != len(set(kunci)):
            raise ValueError(f"{path}: ada ID buku kembar.")
        return kunci, f"file {path}"
    lebar = max(3, len(str(n)))
    return [f"B{i:0{lebar}d}" for i in range(1, n + 1)], "dibuat di memori, format sama dengan generate_data.py"


# ---------------------------------------------------------------------------
# Pengukuran
# ---------------------------------------------------------------------------
def ukur(siapkan, kerja, ulang):
    """Menjalankan kerja(objek) sebanyak 'ulang' kali pada objek baru dari siapkan(), mengembalikan median
    waktu (detik). Persiapan tidak dihitung, garbage collector dimatikan saat menghitung waktu, dan
    pesan cetak (mis. [RESIZE]) disenyapkan."""
    waktu = []
    with contextlib.redirect_stdout(io.StringIO()):
        for _ in range(ulang):
            objek = siapkan()
            gc.collect()
            gc.disable()
            try:
                mulai = time.perf_counter()
                kerja(objek)
                waktu.append(time.perf_counter() - mulai)
            finally:
                gc.enable()
    return statistics.median(waktu)


def _isi(nama, urutan):
    """Membuat struktur baru lalu mengisinya dengan semua kunci menurut urutan. Tidak diukur."""
    ins, cari, hapus = PEMBUAT[nama]()
    for k in urutan:
        ins(k)
    return ins, cari, hapus


def ukur_satu_ukuran(n, kunci, args):
    """Mengukur semua struktur untuk satu ukuran data. Mengembalikan daftar baris hasil."""
    rng = random.Random(args.seed + n)
    acak = kunci[:]
    rng.shuffle(acak)
    target_cari = [rng.choice(kunci) for _ in range(args.jumlah_cari)]
    target_hapus = rng.sample(kunci, min(args.jumlah_hapus, n))
    tidak_ada = [KUNCI_TIDAK_ADA] * args.jumlah_cari
    hasil = []

    def catat(struktur, operasi, kasus, skenario, jumlah, detik):
        hasil.append({"struktur": struktur, "operasi": operasi, "kasus": kasus, "skenario": skenario,
                      "ukuran_data": n, "jumlah_operasi": jumlah, "waktu_total_detik": detik,
                      "waktu_per_operasi_us": detik / jumlah * 1_000_000})

    def loop(fungsi_ke, daftar):
        def kerja(objek):
            f = objek[fungsi_ke]
            for k in daftar:
                f(k)
        return kerja

    for nama in NAMA_STRUKTUR:
        # --- kasus rata-rata: data dimasukkan dalam urutan acak ---
        catat(nama, "insert", "rata-rata", "urutan acak", n,
              ukur(PEMBUAT[nama], loop(0, acak), args.ulang))
        catat(nama, "search", "rata-rata", "kunci acak yang ada", len(target_cari),
              ukur(lambda: _isi(nama, acak), loop(1, target_cari), args.ulang))
        catat(nama, "delete", "rata-rata", "kunci acak yang ada", len(target_hapus),
              ukur(lambda: _isi(nama, acak), loop(2, target_hapus), args.ulang))

    # --- kasus terburuk ---
    for nama in ("Array/List", "Linked List"):
        catat(nama, "search", "terburuk", "kunci tidak ada (seluruh data ditelusuri)", len(tidak_ada),
              ukur(lambda: _isi(nama, acak), loop(1, tidak_ada), args.ulang))
    catat("BST", "insert", "terburuk", "ID berurutan (pohon miring)", n,
          ukur(PEMBUAT["BST"], loop(0, kunci), args.ulang))
    catat("BST", "search", "terburuk", "pohon miring, kunci acak", len(target_cari),
          ukur(lambda: _isi("BST", kunci), loop(1, target_cari), args.ulang))
    catat("BST", "delete", "terburuk", "pohon miring, kunci acak", len(target_hapus),
          ukur(lambda: _isi("BST", kunci), loop(2, target_hapus), args.ulang))
    return hasil


# ---------------------------------------------------------------------------
# Tampilan di terminal
# ---------------------------------------------------------------------------
def info_lingkungan(args, ukuran):
    return [
        f"Tanggal pengujian    : {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"Python               : {platform.python_version()} ({platform.python_implementation()})",
        f"Sistem operasi       : {platform.platform()}",
        f"Prosesor             : {platform.processor() or 'tidak diketahui'}",
        f"Ukuran data          : {', '.join(rupiah_titik(n) for n in ukuran)} record",
        f"Metode               : waktu dengan time.perf_counter(), median dari {args.ulang} kali ulang, "
        f"garbage collector dimatikan saat mengukur",
        f"Jumlah operasi       : insert = n; search = {args.jumlah_cari} kunci acak; "
        f"delete = min({args.jumlah_hapus}, n) kunci acak",
        f"Seed acak            : {args.seed}",
    ]


def _judul_kolom(ukuran):
    return "".join(f"{rupiah_titik(n) + ' data':>15}" for n in ukuran)


def _nilai(baris, struktur, operasi, kasus, n, kolom):
    for r in baris:
        if (r["struktur"], r["operasi"], r["kasus"], r["ukuran_data"]) == (struktur, operasi, kasus, n):
            return r[kolom]
    return None


def cetak_tabel(baris, ukuran, kolom, judul, format_angka):
    print("\n" + "=" * 100)
    print(f" {judul}")
    print("=" * 100)
    for operasi in OPERASI:
        print(f"\nOperasi {operasi.upper()}")
        print(f"{'Struktur':<14}{'Kasus':<11}" + _judul_kolom(ukuran))
        print("-" * (25 + 15 * len(ukuran)))
        for struktur in NAMA_STRUKTUR:
            for kasus in ("rata-rata", "terburuk"):
                nilai = [_nilai(baris, struktur, operasi, kasus, n, kolom) for n in ukuran]
                if all(v is None for v in nilai):
                    continue
                teks = "".join(f"{format_angka(v):>15}" if v is not None else f"{'-':>15}" for v in nilai)
                print(f"{struktur:<14}{kasus:<11}{teks}")


def kelas_ukur(k):
    if k < 0.10:
        return "konstan"
    if k < 0.40:
        return "logaritmik"
    if k < 0.75:
        return "di antara"
    return "linear"


def cetak_perbandingan_teori(baris, ukuran):
    """Membandingkan pertumbuhan waktu per operasi (ukuran terkecil ke terbesar) dengan Big-O teori."""
    if len(ukuran) < 2:
        return
    n1, n2 = ukuran[0], ukuran[-1]
    print("\n" + "=" * 100)
    print(f" HASIL UKUR DIBANDINGKAN DENGAN BIG-O (data {rupiah_titik(n1)} -> {rupiah_titik(n2)}, "
          f"x{n2 // n1 if n2 % n1 == 0 else round(n2 / n1, 1)} lebih banyak)")
    print("=" * 100)
    print("Rasio = waktu per operasi di data terbesar / terkecil. Pangkat k dihitung dari rasio = (n2/n1)^k:")
    print("k mendekati 0 berarti konstan, sekitar 0,15 berarti logaritmik, mendekati 1 berarti linear.\n")
    print(f"{'Struktur':<13}{'Operasi':<8}{'Kasus':<10}{'Rasio':>9}{'k':>7}  {'Ukur':<11}{'Teori':<9}Sejalan?")
    print("-" * 80)
    ada_beda = False
    for struktur in NAMA_STRUKTUR:
        for operasi in OPERASI:
            for kasus in ("rata-rata", "terburuk"):
                t1 = _nilai(baris, struktur, operasi, kasus, n1, "waktu_per_operasi_us")
                t2 = _nilai(baris, struktur, operasi, kasus, n2, "waktu_per_operasi_us")
                if t1 is None or t2 is None or t1 <= 0:
                    continue
                rasio = t2 / t1
                k = math.log(rasio) / math.log(n2 / n1)
                kelas = kelas_ukur(k)
                teori = TEORI.get((struktur, operasi, kasus), "?")
                sejalan = kelas in DIIZINKAN.get(teori, ())
                ada_beda = ada_beda or not sejalan
                print(f"{struktur:<13}{operasi:<8}{kasus:<10}{rasio:>9.1f}{k:>7.2f}  {kelas:<11}{teori:<9}"
                      f"{'ya' if sejalan else 'PERLU DICEK'}")
    print("\nCatatan: waktu sangat kecil (di bawah satu mikrodetik) mudah terpengaruh gangguan sistem, dan data yang "
          "makin besar bisa mengisi cache prosesor lebih penuh sehingga waktu naik sedikit walau O(1). Selisih "
          "seperti itu wajar dan perlu dijelaskan di laporan.")
    if ada_beda:
        print("Ada hasil yang tidak sejalan dengan teori. Jalankan ulang (hasil bisa dipengaruhi program lain yang "
              "sedang berjalan) dan jelaskan kemungkinan penyebabnya di laporan.")


# ---------------------------------------------------------------------------
# Simpan dan baca CSV
# ---------------------------------------------------------------------------
def simpan_csv(baris, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        penulis = csv.DictWriter(f, fieldnames=KOLOM_CSV)
        penulis.writeheader()
        for r in baris:
            penulis.writerow({**r, "waktu_total_detik": f"{r['waktu_total_detik']:.9f}",
                              "waktu_per_operasi_us": f"{r['waktu_per_operasi_us']:.6f}"})


def baca_csv(path):
    if not os.path.isfile(path):
        raise FileNotFoundError(f"File CSV hasil benchmark tidak ditemukan: {path}")
    with open(path, newline="", encoding="utf-8") as f:
        hasil = []
        for nomor, r in enumerate(csv.DictReader(f), start=2):
            try:
                hasil.append({"struktur": r["struktur"], "operasi": r["operasi"], "kasus": r["kasus"],
                              "skenario": r["skenario"], "ukuran_data": int(r["ukuran_data"]),
                              "jumlah_operasi": int(r["jumlah_operasi"]),
                              "waktu_total_detik": float(r["waktu_total_detik"]),
                              "waktu_per_operasi_us": float(r["waktu_per_operasi_us"])})
            except (KeyError, ValueError) as e:
                raise ValueError(f"{path} baris {nomor}: data tidak valid ({e})")
    if not hasil:
        raise ValueError(f"{path}: tidak ada data.")
    return hasil


# ---------------------------------------------------------------------------
# Grafik (satu-satunya bagian yang memakai matplotlib)
# ---------------------------------------------------------------------------
WARNA = {"Array/List": "#1f77b4", "Linked List": "#ff7f0e", "BST": "#2ca02c", "Hash Table": "#d62728"}
PENANDA = {"Array/List": "o", "Linked List": "s", "BST": "^", "Hash Table": "D"}


def buat_grafik(baris, folder):
    """Membuat grafik PNG dari hasil ukur. Mengembalikan daftar path file yang dibuat."""
    try:
        import matplotlib
        matplotlib.use("Agg")                       # tanpa jendela, langsung simpan ke file
        import matplotlib.pyplot as plt
        from matplotlib.ticker import NullFormatter
    except ImportError:
        print("\n[!] matplotlib belum terpasang, grafik dilewati. Pasang dengan: pip install matplotlib")
        print("    Hasil ukur tetap tersimpan di CSV dan bisa dibuat grafiknya dari file itu.")
        return []

    ukuran = sorted({r["ukuran_data"] for r in baris})
    label_ukuran = [rupiah_titik(n) for n in ukuran]
    dibuat = []

    def deret(struktur, operasi, kasus, kolom):
        titik = sorted((r["ukuran_data"], r[kolom]) for r in baris
                       if (r["struktur"], r["operasi"], r["kasus"]) == (struktur, operasi, kasus))
        return [x for x, _ in titik], [y for _, y in titik]

    def rapikan_sumbu(ax, judul_y):
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xticks(ukuran)
        ax.set_xticklabels(label_ukuran)
        ax.xaxis.set_minor_formatter(NullFormatter())
        ax.set_xlabel("Jumlah data (n)")
        ax.set_ylabel(judul_y)
        ax.grid(True, which="major", alpha=0.35)

    # 1) satu grafik per operasi: waktu per operasi lawan ukuran data
    for operasi in OPERASI:
        fig, ax = plt.subplots(figsize=(7.5, 4.8))
        for struktur in NAMA_STRUKTUR:
            for kasus, gaya in (("rata-rata", "-"), ("terburuk", "--")):
                x, y = deret(struktur, operasi, kasus, "waktu_per_operasi_us")
                if not x:
                    continue
                nama = struktur if kasus == "rata-rata" else f"{struktur} (terburuk)"
                ax.plot(x, y, gaya, marker=PENANDA[struktur] if kasus == "rata-rata" else "x",
                        color=WARNA[struktur], label=nama, linewidth=1.8, markersize=6)
        rapikan_sumbu(ax, "Waktu rata-rata per operasi (mikrodetik)")
        ax.set_title(f"Waktu {operasi} per operasi pada berbagai ukuran data\n(skala logaritmik pada kedua sumbu)")
        ax.legend(fontsize=8, loc="best")
        fig.tight_layout()
        path = os.path.join(folder, f"grafik_{operasi}.png")
        fig.savefig(path, dpi=200)
        plt.close(fig)
        dibuat.append(path)

    # 2) BST: urutan acak lawan berurutan (miring)
    fig, sumbu = plt.subplots(1, 3, figsize=(11, 4.2), sharey=False)
    for ax, operasi in zip(sumbu, OPERASI):
        for kasus, nama, gaya in (("rata-rata", "Urutan acak (seimbang)", "-"),
                                  ("terburuk", "Urutan berurutan (miring)", "--")):
            x, y = deret("BST", operasi, kasus, "waktu_per_operasi_us")
            if x:
                ax.plot(x, y, gaya, marker="^", color=WARNA["BST"] if kasus == "rata-rata" else "#7f0000",
                        label=nama, linewidth=1.8)
        rapikan_sumbu(ax, "Waktu per operasi (mikrodetik)")
        ax.set_title(operasi)
        ax.legend(fontsize=8)
    fig.suptitle("BST: pengaruh urutan data terhadap waktu (skala logaritmik)")
    fig.tight_layout()
    path = os.path.join(folder, "grafik_bst_acak_vs_miring.png")
    fig.savefig(path, dpi=200)
    plt.close(fig)
    dibuat.append(path)

    # 3) batang: waktu total di ukuran terbesar (kasus rata-rata)
    n_besar = ukuran[-1]
    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    lebar = 0.2
    for i, struktur in enumerate(NAMA_STRUKTUR):
        nilai = []
        for operasi in OPERASI:
            v = [r["waktu_total_detik"] for r in baris
                 if (r["struktur"], r["operasi"], r["kasus"], r["ukuran_data"]) == (struktur, operasi, "rata-rata", n_besar)]
            nilai.append(v[0] if v else float("nan"))
        ax.bar([j + (i - 1.5) * lebar for j in range(len(OPERASI))], nilai, lebar,
               color=WARNA[struktur], label=struktur)
    ax.set_xticks(range(len(OPERASI)))
    ax.set_xticklabels([o.capitalize() for o in OPERASI])
    ax.set_yscale("log")
    ax.set_ylabel("Waktu total (detik, skala logaritmik)")
    ax.set_title(f"Perbandingan waktu total pada {rupiah_titik(n_besar)} data (kasus rata-rata)")
    ax.grid(True, axis="y", which="major", alpha=0.35)
    ax.legend(fontsize=8)
    fig.tight_layout()
    path = os.path.join(folder, f"grafik_batang_{n_besar}_data.png")
    fig.savefig(path, dpi=200)
    plt.close(fig)
    dibuat.append(path)
    return dibuat


# ---------------------------------------------------------------------------
# Program utama
# ---------------------------------------------------------------------------
def baca_argumen():
    p = argparse.ArgumentParser(description="Mengukur waktu insert/search/delete dan membuat grafik untuk laporan.")
    p.add_argument("--ukuran", type=int, nargs="+", default=[100, 1000, 10000],
                   help="ukuran data yang diukur (default: 100 1000 10000)")
    p.add_argument("--ulang", type=int, default=3, help="berapa kali tiap pengukuran diulang (default 3)")
    p.add_argument("--jumlah-cari", type=int, default=1000, help="jumlah pencarian per ukuran (default 1000)")
    p.add_argument("--jumlah-hapus", type=int, default=1000, help="jumlah penghapusan per ukuran (default 1000)")
    p.add_argument("--seed", type=int, default=42, help="seed acak (default 42)")
    p.add_argument("--data", default=os.path.join("data", "bench"),
                   help="folder data dari generate_data.py (default data/bench)")
    p.add_argument("--keluar", default="hasil_benchmark", help="folder hasil (default hasil_benchmark)")
    p.add_argument("--tanpa-grafik", action="store_true", help="hanya ukur dan simpan CSV")
    p.add_argument("--tanpa-teori", action="store_true", help="jangan tampilkan tabel Big-O di awal")
    p.add_argument("--dari-csv", metavar="FILE", help="tidak mengukur, buat ulang grafik dari CSV hasil sebelumnya")
    args = p.parse_args()
    if args.ulang < 1 or args.jumlah_cari < 1 or args.jumlah_hapus < 1:
        p.error("--ulang, --jumlah-cari, dan --jumlah-hapus minimal 1")
    if any(n < 10 for n in args.ukuran):
        p.error("ukuran data minimal 10")
    args.ukuran = sorted(set(args.ukuran))
    return args


def main():
    args = baca_argumen()
    os.makedirs(args.keluar, exist_ok=True)

    if args.dari_csv:
        baris = baca_csv(args.dari_csv)
        print(f"Membuat ulang grafik dari {args.dari_csv} ...")
        for path in buat_grafik(baris, args.keluar):
            print(f"  grafik tersimpan: {path}")
        return

    if not args.tanpa_teori:
        try:
            from analisis_bigo import tampilkan_tabel_bigo
            tampilkan_tabel_bigo()
        except ImportError:
            print("(analisis_bigo.py tidak ditemukan, tabel teori dilewati)")

    print("\n" + "=" * 100)
    print(" PENGUKURAN WAKTU")
    print("=" * 100)
    for baris_info in info_lingkungan(args, args.ukuran):
        print(baris_info)
    print()

    semua = []
    mulai_total = time.perf_counter()
    for n in args.ukuran:
        kunci, sumber = muat_kunci(n, args.data)
        if len(kunci) != n:
            print(f"[!] {sumber} berisi {len(kunci)} ID, bukan {n}. Ukuran yang dipakai: {len(kunci)}.")
            n = len(kunci)
        mulai = time.perf_counter()
        print(f"Mengukur {rupiah_titik(n):>7} data ({sumber}) ...", end=" ", flush=True)
        semua.extend(ukur_satu_ukuran(n, kunci, args))
        print(f"selesai ({time.perf_counter() - mulai:.1f} detik)")
    ukuran = sorted({r["ukuran_data"] for r in semua})

    path_csv = os.path.join(args.keluar, "hasil_benchmark.csv")
    simpan_csv(semua, path_csv)
    with open(os.path.join(args.keluar, "info_pengujian.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(info_lingkungan(args, ukuran)) + "\n")

    cetak_tabel(semua, ukuran, "waktu_total_detik", "WAKTU TOTAL (detik) untuk seluruh operasi pada tiap ukuran data",
                lambda v: f"{v:.6f}")
    cetak_tabel(semua, ukuran, "waktu_per_operasi_us", "WAKTU RATA-RATA PER OPERASI (mikrodetik)",
                lambda v: f"{v:.2f}")
    cetak_perbandingan_teori(semua, ukuran)

    print("\n" + "=" * 100)
    print(f" Selesai dalam {time.perf_counter() - mulai_total:.1f} detik. Hasil tersimpan di folder '{args.keluar}':")
    print(f"   {path_csv}   (bahan tabel 5.3 di laporan)")
    print(f"   {os.path.join(args.keluar, 'info_pengujian.txt')}   (perangkat dan metode pengukuran)")
    if not args.tanpa_grafik:
        for path in buat_grafik(semua, args.keluar):
            print(f"   {path}")


if __name__ == "__main__":
    try:
        main()
    except (FileNotFoundError, ValueError) as e:
        print(f"[!] {e}")
        sys.exit(1)