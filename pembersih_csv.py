#!/usr/bin/env python3
"""Pembersih data CSV berbahasa Indonesia.

Merapikan file CSV yang kotor sebelum diolah lebih lanjut:
- membuang baris yang sepenuhnya kosong,
- membuang baris duplikat (menyisakan kemunculan pertama),
- merapikan spasi berlebih di awal/akhir tiap sel,
- merapikan judul kolom (huruf kecil, spasi menjadi garis bawah),
- membuang kolom yang seluruh isinya kosong (opsional),
- mengubah semua isi sel menjadi huruf kecil (opsional).

Pemisah kolom (koma, titik koma, tab, atau pipa) terdeteksi otomatis,
jadi file CSV hasil ekspor Excel Indonesia (pemisah titik koma) juga bisa
dibersihkan tanpa pengaturan tambahan.

Hanya memakai pustaka standar Python, tidak perlu instal apa pun.
"""

import argparse
import csv
import re
import sys
from pathlib import Path


def deteksi_pemisah(contoh: str) -> str:
    """Tebak pemisah kolom dari potongan awal isi file."""
    try:
        dialek = csv.Sniffer().sniff(contoh, delimiters=",;\t|")
        return dialek.delimiter
    except csv.Error:
        return ","


def rapikan_judul(judul: str) -> str:
    """Ubah judul kolom jadi huruf kecil dengan garis bawah.

    Contoh: "Nama Lengkap " -> "nama_lengkap", "No. HP" -> "no_hp".
    """
    judul = judul.strip().lower()
    judul = re.sub(r"[^a-z0-9]+", "_", judul)
    return judul.strip("_") or "kolom"


def buat_judul_unik(judul_list):
    """Pastikan tidak ada judul kolom yang sama persis."""
    hasil = []
    terpakai = {}
    for judul in judul_list:
        if judul not in terpakai:
            terpakai[judul] = 1
            hasil.append(judul)
        else:
            terpakai[judul] += 1
            hasil.append(f"{judul}_{terpakai[judul]}")
    return hasil


def bersihkan(baris_list, *, rapikan_judul_kolom=True, buang_duplikat=True,
              huruf_kecil=False, hapus_kolom_kosong=False):
    """Bersihkan daftar baris (baris pertama = judul kolom).

    Mengembalikan (baris_bersih, laporan) dengan laporan berupa dict
    berisi hitungan tiap jenis kotoran yang dibuang.
    """
    laporan = {
        "baris_awal": 0,
        "baris_kosong_dibuang": 0,
        "baris_duplikat_dibuang": 0,
        "kolom_kosong_dibuang": 0,
        "baris_akhir": 0,
    }
    if not baris_list:
        return [], laporan

    # Samakan panjang semua baris dengan baris terpanjang.
    lebar = max(len(baris) for baris in baris_list)
    baris_list = [baris + [""] * (lebar - len(baris)) for baris in baris_list]

    judul = [sel.strip() for sel in baris_list[0]]
    data = baris_list[1:]
    laporan["baris_awal"] = len(data)

    if rapikan_judul_kolom:
        judul = buat_judul_unik([rapikan_judul(j) for j in judul])

    bersih = []
    terlihat = set()
    for baris in data:
        sel_bersih = [sel.strip() for sel in baris]
        if huruf_kecil:
            sel_bersih = [sel.lower() for sel in sel_bersih]
        if all(sel == "" for sel in sel_bersih):
            laporan["baris_kosong_dibuang"] += 1
            continue
        kunci = tuple(sel_bersih)
        if buang_duplikat and kunci in terlihat:
            laporan["baris_duplikat_dibuang"] += 1
            continue
        terlihat.add(kunci)
        bersih.append(sel_bersih)

    if hapus_kolom_kosong and bersih:
        kolom_terisi = [
            i for i in range(lebar)
            if any(baris[i] != "" for baris in bersih)
        ]
        laporan["kolom_kosong_dibuang"] = lebar - len(kolom_terisi)
        if laporan["kolom_kosong_dibuang"]:
            judul = [judul[i] for i in kolom_terisi]
            bersih = [[baris[i] for i in kolom_terisi] for baris in bersih]

    laporan["baris_akhir"] = len(bersih)
    return [judul] + bersih, laporan


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Bersihkan file CSV: buang baris kosong dan duplikat, "
                    "rapikan spasi serta judul kolom."
    )
    parser.add_argument("masukan", help="file CSV yang mau dibersihkan")
    parser.add_argument(
        "-o", "--keluaran",
        help="file hasil (bawaan: nama masukan + '_bersih.csv')",
    )
    parser.add_argument(
        "--pemisah",
        help="pemisah kolom masukan, mis. ';' (bawaan: terdeteksi otomatis)",
    )
    parser.add_argument(
        "--judul-asli", action="store_true",
        help="jangan rapikan judul kolom, pakai apa adanya",
    )
    parser.add_argument(
        "--pertahankan-duplikat", action="store_true",
        help="jangan buang baris duplikat",
    )
    parser.add_argument(
        "--huruf-kecil", action="store_true",
        help="ubah semua isi sel menjadi huruf kecil",
    )
    parser.add_argument(
        "--hapus-kolom-kosong", action="store_true",
        help="buang kolom yang seluruh isinya kosong",
    )
    args = parser.parse_args(argv)

    path_masuk = Path(args.masukan)
    if not path_masuk.is_file():
        print(f"Kesalahan: file '{args.masukan}' tidak ditemukan.",
              file=sys.stderr)
        return 1

    # utf-8-sig supaya BOM dari Excel tidak ikut masuk ke judul kolom.
    isi = path_masuk.read_text(encoding="utf-8-sig", errors="replace")
    pemisah = args.pemisah or deteksi_pemisah(isi[:8192])

    baris_list = list(csv.reader(isi.splitlines(), delimiter=pemisah))
    if not baris_list:
        print("Kesalahan: file kosong, tidak ada yang bisa dibersihkan.",
              file=sys.stderr)
        return 1

    hasil, laporan = bersihkan(
        baris_list,
        rapikan_judul_kolom=not args.judul_asli,
        buang_duplikat=not args.pertahankan_duplikat,
        huruf_kecil=args.huruf_kecil,
        hapus_kolom_kosong=args.hapus_kolom_kosong,
    )

    if args.keluaran:
        path_keluar = Path(args.keluaran)
    else:
        path_keluar = path_masuk.with_name(path_masuk.stem + "_bersih.csv")

    with path_keluar.open("w", newline="", encoding="utf-8") as f:
        penulis = csv.writer(f, delimiter=pemisah)
        penulis.writerows(hasil)

    print(f"Pemisah kolom terdeteksi : {pemisah!r}")
    print(f"Baris data awal          : {laporan['baris_awal']}")
    print(f"Baris kosong dibuang     : {laporan['baris_kosong_dibuang']}")
    print(f"Baris duplikat dibuang   : {laporan['baris_duplikat_dibuang']}")
    if args.hapus_kolom_kosong:
        print(f"Kolom kosong dibuang     : {laporan['kolom_kosong_dibuang']}")
    print(f"Baris data akhir         : {laporan['baris_akhir']}")
    print(f"Hasil ditulis ke         : {path_keluar}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
