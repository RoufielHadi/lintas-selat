# Lintas Selat • Drone Delivery

Antarkan paket dari drone ke tiga kapal bergerak dengan delapan paket. Perhatikan arah kapal dan angin sebelum melepas muatan. Pusat paket harus mendarat dalam jarak 1,5 m dari pusat dek hijau.

![Cuplikan dari menu hingga pengiriman pertama](bukti/gambar/demo.gif)

## Menjalankan game

Gunakan Python 3.13 dan Pygame 2.6.1. Dari folder yang memuat game.py, jalankan di PowerShell.

```powershell
python -m pip install -r requirements.txt
python game.py
```

Pilih **Main** dengan mouse atau tombol panah dan Enter. Tekan Enter lagi untuk terbang. Di Teluk Pagi, coba lepas paket sekitar 2,48 s dengan setelan awal. Tekan Tab setelah paket jatuh untuk membandingkan hasil Euler dan RK4.

| Tahap | Kontrol |
|---|---|
| Menu | ↑ ↓ dan Enter atau klik Main, How to Play, About, Exit |
| Persiapan | ← → mengatur laju 8–14 m/s, ↑ ↓ mengatur tinggi 12–24 m |
| Metode | M mengganti Euler/RK4, E memilih langkah, B memilih toleransi |
| Angin | G mengaktifkan satu hembusan acak per paket. Nilainya tetap selama jatuh |
| Misi | Enter terbang, Spasi melepas, P menjeda, H menampilkan atau menyembunyikan petunjuk |
| Hasil | Tab membandingkan, Enter lanjut, R mulai ulang, Esc kembali ke menu |
| Demo | D saat persiapan rute pertama melepas otomatis pada 2,625 s |

Setiap lintasan dimulai kembali pada waktu rute nol. Melewati batas delapan detik menghabiskan satu paket. Setiap kiriman yang masuk memberi 50–100 poin sesuai ketepatan. Jika hembusan dimatikan, simulasi memakai angin nominal. Indikator peluang tetap menampilkan risiko jika hembusan terjadi.

## Eksperimen

Tekan R untuk kembali ke setelan awal sebelum setiap baris. Gunakan D setelah menekan tombol tambahan.

| Kasus | Tombol tambahan | Selisih terhadap dek | Hasil |
|---|---|---:|---|
| A | Tanpa perubahan | +1,135 m | Masuk |
| B | B | +1,803 m | Meleset |
| C | E | +1,778 m | Meleset |
| D | E lalu M | +1,109 m | Masuk |

A–B menguji toleransi biseksi. A–C menguji langkah Euler. C–D menguji pengaruh metode. Jalankan `python uji.py` untuk memperbarui 13 tes, lima tabel CSV, log dan tangkapan layar tanpa membuka jendela.

- [Metode, asumsi dan hasil](docs/metode.md)
- [Hasil simulasi](bukti/data/hasil.csv) dan [konvergensi](bukti/data/konvergensi.csv)
- [Interpolasi kapal](bukti/data/interpolasi.csv), [risiko angin](bukti/data/risiko.csv), [optimasi waktu](bukti/data/optimasi.csv)
- [Log pengujian](bukti/data/pengujian.txt)

## Struktur proyek

| Lokasi | Isi |
|---|---|
| game.py | Titik masuk, event dan tampilan |
| lintas/art.py | Sprite pixel art, rotor, ombak, awan, kota dan efek paralaks |
| lintas/gameplay.py | Menu, kontrol, aturan dan panel perbandingan |
| lintas/model.py | Model gerak dan fungsi numerik |
| tests/test_game.py | Uji unit, skenario dan ekspor bukti |
| bukti/ | Data numerik, cuplikan dan tangkapan layar |
| docs/ | Dokumentasi teknis |

Seluruh ilustrasi digambar langsung dengan Pygame pada kanvas 640 × 360. Game menggunakan font monospace sistem dan dapat dimainkan secara luring setelah instalasi. Ini adalah simulasi pendidikan dua dimensi. Parameter permainan tidak dikalibrasi untuk operasi drone di laut.
