# Lintas Selat 2.0

[![Windows CI](https://github.com/RoufielHadi/lintas-selat/actions/workflows/test.yml/badge.svg)](https://github.com/RoufielHadi/lintas-selat/actions/workflows/test.yml)
[Unduh rilis Windows](https://github.com/RoufielHadi/lintas-selat/releases/latest) · [Proposal](docs/proposal.md) · [Laporan](docs/laporan.md) · [Model dan arsitektur](docs/metode.md) · [Lisensi MIT](LICENSE)

Antarkan paket dari drone ke tiga kapal bergerak. Bidik bagian tengah dek hijau dalam batas ±1,5 m. Perhatikan arah kapal, tinggi gelombang dan angin. Parasut memperlambat jatuhnya paket sekaligus mengubah jarak mendatar.

![Cuplikan permainan Adventure](bukti/gambar/demo.gif)

## Mulai bermain

Di Windows x64, jalankan LintasSelat.exe dari rilis. Untuk menjalankan kode sumber gunakan Python 3.13 dan Pygame 2.6.1 dari folder proyek.

```powershell
python -m pip install -r requirements.txt
python game.py
```

Pilih **Main**, pilih mode, lalu tekan Enter untuk memulai penerbangan. Lepas paket dengan Spasi sebelum detik ke-8. Tekan Enter setelah hasil muncul. Tiga kiriman berhasil menyelesaikan permainan. Paket yang terlewat atau meleset tetap terpakai. Setiap kiriman masuk menghasilkan 50–100 poin.

| Mode | Paket | Kondisi |
|---|---:|---|
| Simulation | 8 | Rute tetap, eksperimen terulang, panduan Newton, risiko Monte Carlo |
| Adventure Easy | 8 | Posisi awal acak, angin nominal, prediksi selisih lengkap |
| Adventure Normal | 6 | Hembusan per paket, ombak 0,45 m, petunjuk terbatas |
| Adventure Hard | 4 | Angin berubah terhadap waktu, ombak 0,95 m, tanpa bantuan |

Adventure dimulai dengan daya 100%. Manuver dan laju tinggi menguras daya lebih cepat. Baterai habis sebelum pelepasan mengakhiri misi. Rekor per mode disimpan di %LOCALAPPDATA%/LintasSelat/records.json pada Windows atau di folder pengguna jika LOCALAPPDATA tidak tersedia.

| Tahap | Tombol |
|---|---|
| Menu | Klik atau ↑ ↓ dan Enter. How to Play berisi petunjuk dan About memuat kredit |
| Persiapan | ← → laju, ↑ ↓ tinggi, C parasut, Q hambatan linear/kuadratik |
| Prediksi | M Euler/RK4, E langkah, B toleransi, G hembusan Simulation |
| Penerbangan Adventure | Tahan ← → untuk rem/akselerasi, ↑ ↓ untuk naik/turun |
| Misi | Spasi melepas, P jeda, H bantuan kecuali Hard, S suara, R ulang, Esc menu |
| Saat paket jatuh atau setelah tiba | Tab membuka grafik selisih. F setelah tiba membuka statistik |

## Demo praktikum

Dari Main pilih Simulation. Tekan R sebelum setiap percobaan. Di rute pertama, D melepas otomatis pada 2,625 s. Tekan Tab untuk melihat grafik.

| Tombol | Metode | Prediksi selisih | Kontak aktual model |
|---|---|---:|---:|
| D | Euler 0,02 s | +1,135 m | +1,112 m |
| B D | Euler, toleransi 0,25 s | +1,803 m | +1,112 m |
| E D | Euler 0,5 s | +1,778 m | +1,112 m |
| E M D | RK4 0,5 s | +1,109 m | +1,112 m |

![Grafik perbandingan](bukti/gambar/banding.png)

Pada waktu lepas yang identik, prediksi dapat berubah sementara skor tetap konsisten. Tombol C lalu D memperagakan pengaruh fisik parasut pada waktu lepas yang sama. Gunakan Enter untuk memainkan sendiri dan ikuti zona hijau.

## Pengujian dan distribusi

Jalankan `python uji.py` untuk 19 tes tanpa jendela. Tes memperbarui log, tangkapan layar dan enam tabel CSV dalam bukti/. GIF merupakan rekaman terpisah. GitHub Actions juga memeriksa kode dengan Ruff dan menjalankan demo EXE tanpa jendela.

```powershell
python -m pip install pyinstaller==6.12.0
python -m PyInstaller --noconfirm --onefile --windowed --name LintasSelat --exclude-module numpy game.py
```

Berkas Windows ada di dist/. Aset visual dan audio dibuat melalui kode. Game dapat berjalan tanpa audio jika perangkat tidak tersedia. Proyek ini merupakan simulasi pendidikan dua dimensi. Parameter tidak dikalibrasi untuk penerbangan nyata.

[Hasil](bukti/data/hasil.csv) · [Model fisika](bukti/data/fisika.csv) · [Konvergensi](bukti/data/konvergensi.csv) · [Interpolasi](bukti/data/interpolasi.csv) · [Risiko](bukti/data/risiko.csv) · [Optimasi](bukti/data/optimasi.csv) · [Log](bukti/data/pengujian.txt)
