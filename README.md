# Pembersih Data CSV

Alat baris perintah (CLI) berbahasa Indonesia untuk merapikan file CSV yang
kotor sebelum diolah lebih lanjut, misalnya data hasil entri manual atau
ekspor dari Excel. Dibuat dengan Python pustaka standar saja, tidak perlu
instal paket apa pun.

## Yang dibersihkan

- Baris yang sepenuhnya kosong dibuang.
- Baris duplikat dibuang, kemunculan pertama yang dipertahankan.
- Spasi berlebih di awal dan akhir tiap sel dirapikan.
- Judul kolom dirapikan menjadi huruf kecil dengan garis bawah,
  contoh `Nama Lengkap ` menjadi `nama_lengkap` dan `No. HP` menjadi `no_hp`.
- Opsional: kolom yang seluruh isinya kosong dibuang.
- Opsional: semua isi sel diubah menjadi huruf kecil.

Pemisah kolom terdeteksi otomatis (koma, titik koma, tab, atau pipa), jadi
file CSV hasil ekspor Excel Indonesia yang memakai titik koma langsung bisa
dibersihkan. File hasil memakai pemisah yang sama dengan file masukan.

## Cara pakai

```bash
python3 pembersih_csv.py data.csv
```

Hasilnya ditulis ke `data_bersih.csv` di folder yang sama, dan laporan
pembersihannya ditampilkan di terminal. File masukan tidak diubah.

Menentukan sendiri nama file hasil:

```bash
python3 pembersih_csv.py data.csv -o hasil.csv
```

### Opsi

| Opsi | Kegunaan |
| --- | --- |
| `-o`, `--keluaran` | Nama file hasil (bawaan: nama masukan + `_bersih.csv`) |
| `--pemisah ';'` | Paksa pemisah kolom tertentu (bawaan: terdeteksi otomatis) |
| `--judul-asli` | Judul kolom tidak dirapikan, dipakai apa adanya |
| `--pertahankan-duplikat` | Baris duplikat tidak dibuang |
| `--huruf-kecil` | Semua isi sel diubah menjadi huruf kecil |
| `--hapus-kolom-kosong` | Kolom yang seluruh isinya kosong dibuang |

## Contoh

File contoh yang kotor ada di `contoh/data-kotor.csv`:

```csv
Nama Lengkap ; Kota ; No. HP ; Catatan
 Ardan Putra ; Kediri ; 0812 ;
Budi Santoso; Jombang ; 0813 ;
 Ardan Putra ; Kediri ; 0812 ;

SITI AMINAH ; Nganjuk ; 0814 ;
; ; ;
Budi Santoso; Jombang ; 0813 ;
```

Jalankan:

```bash
python3 pembersih_csv.py contoh/data-kotor.csv --hapus-kolom-kosong
```

Laporan di terminal:

```text
Pemisah kolom terdeteksi : ';'
Baris data awal          : 7
Baris kosong dibuang     : 2
Baris duplikat dibuang   : 2
Kolom kosong dibuang     : 1
Baris data akhir         : 3
Hasil ditulis ke         : contoh/data-kotor_bersih.csv
```

Isi file hasilnya:

```csv
nama_lengkap;kota;no_hp
Ardan Putra;Kediri;0812
Budi Santoso;Jombang;0813
SITI AMINAH;Nganjuk;0814
```

## Syarat

Python 3.8 atau lebih baru. Tidak ada dependensi lain.

## Lisensi

MIT, lihat berkas [LICENSE](LICENSE).

## Versi Android

Pembersih CSV juga tersedia sebagai aplikasi Android. Unduh APK dari [GitHub Releases](https://github.com/indonlol123/pembersih-data-csv/releases/latest), lalu pasang berkas `pembersih-data-csv-v1.0.0.apk`. Kode sumber Android dan cara build ulang ada di folder [`android/`](android/).
