# Lintas Selat 3.0

[![Windows CI](https://github.com/RoufielHadi/lintas-selat/actions/workflows/test.yml/badge.svg)](https://github.com/RoufielHadi/lintas-selat/actions/workflows/test.yml)
[Unduh rilis Windows](https://github.com/RoufielHadi/lintas-selat/releases/latest) · [Proposal](docs/proposal.md) · [Laporan](docs/laporan.md) · [Model dan arsitektur](docs/metode.md) · [Lisensi MIT](LICENSE)

Pilih peti di dermaga, hindari burung dan tiang, lalu kirim muatan ke kapal bergerak. Kampanye Rute Nusantara berisi 36 level dengan total 117 pengiriman. Simulation dan Adventure Klasik tetap tersedia untuk praktikum.

![Muat, terbang dan kembali di Ambon](bukti/gambar/nusantara.gif)

## Mulai bermain

Untuk versi 3.0, gunakan sumber di branch main atau unduh artefak LintasSelat-Windows dari [build GitHub Actions](https://github.com/RoufielHadi/lintas-selat/actions/workflows/test.yml) yang berhasil. Periksa nomor versi sebelum mengunduh rilis Windows. Untuk menjalankan kode sumber gunakan Python 3.13 dan Pygame 2.6.1 dari folder proyek.

```powershell
python -m pip install -r requirements.txt
python game.py
```

## Rute Nusantara

Pilih **Main → Easy, Medium atau Hard → level**. Gunakan panah dan Enter atau klik kartu. Level pertama setiap tingkat langsung terbuka. Selesaikan level untuk membuka pelabuhan berikutnya.

| Tingkat | Level | Kiriman | Cadangan per level | Tantangan |
|---|---:|---:|---:|---|
| Easy | 12 | 36 | 5 | Latihan pertama di Tanjung Priok, fokus panjang |
| Medium | 12 | 36 | 4 | Angin lebih kuat, rintangan sejak awal |
| Hard | 12 | 45 | 3 | Rintangan ganda, lebih banyak badai dan muatan |

![Pilihan pelabuhan](bukti/gambar/peta1.png)

1. Baca manifest. Pilih peti dengan ← → dan tekan Enter untuk memuat. Salah pilih tidak menghabiskan kesempatan.
2. Tekan Enter saat siap. Tahan ↑ untuk melewati tiang atau burung pada 20 m. Turun dengan ↓ menuju 12 m untuk melewati kabel. Gunakan ← → untuk mengurangi atau menambah laju. Mulai manuver kedua setelah rintangan pertama lewat.
3. Setelah jalur bersih, waktu melambat saat prediksi mendekati target. Tekan Spasi atau klik saat penanda di zona hijau. Batas lepas 10 detik simulasi. Tab menampilkan grafik numerik.
4. Tekan Enter untuk kembali ke dermaga, mengganti baterai dan memuat peti berikutnya. Kiriman yang selesai tetap dihitung jika percobaan berikutnya gagal. Kehabisan cadangan dan gagal lagi akan mengulang level itu saja.

P menjeda, S mengatur suara, R mengulang level, Esc kembali ke peta. Bintang terbaik setiap level disimpan di `%LOCALAPPDATA%/LintasSelat/campaign.json` pada Windows. Progres di tengah level tidak disimpan ketika keluar.

[Daftar lokasi, aturan skor dan pengujian](docs/kampanye.md) · [117 kiriman](bukti/data/nusantara.csv) · [Uji reaksi](bukti/data/reaksi.csv)

## Praktikum dan Adventure Klasik

Tekan Enter pada Simulation. Untuk mengulang eksperimen Adventure versi 2.1, sorot Easy, Medium (dahulu Normal) atau Hard lalu tekan **K**. Proposal dan laporan versi 2.1 mendokumentasikan mode tersebut. Di kedua mode ini, selesaikan tiga kiriman dan lepas sebelum detik kedelapan. Batas sasaran ±1,5 m berlaku di semua mode.

| Mode | Paket | Kondisi |
|---|---:|---|
| Simulation | 8 | Rute tetap, eksperimen terulang, panduan Newton, risiko Monte Carlo |
| Adventure Easy | 8 | Posisi awal acak, angin nominal, prediksi selisih lengkap |
| Adventure Medium | 6 | Hembusan per paket, ombak 0,45 m, petunjuk terbatas |
| Adventure Hard | 4 | Angin berubah terhadap waktu, ombak 0,95 m, tanpa bantuan |

Adventure Klasik dimulai dengan daya 100%. Manuver dan laju tinggi menguras daya lebih cepat. Baterai habis sebelum pelepasan mengakhiri misi. Rekor per mode disimpan di %LOCALAPPDATA%/LintasSelat/records.json pada Windows atau di folder pengguna jika LOCALAPPDATA tidak tersedia.

| Tahap | Tombol |
|---|---|
| Menu | Klik atau ↑ ↓ dan Enter. How to Play berisi petunjuk dan About menjelaskan misi, metode numerik dan profil pengembang |
| Sebelum penerbangan pertama | L memilih Utara atau Selatan. Masing-masing punya tiga rute. |
| Simulation | A melepas sesuai prediksi, V mengaktifkan profil UAV dan C mematikan parasut. Q mengatur drag horizontal saat V aktif. |
| Persiapan | ← → laju, ↑ ↓ tinggi, C parasut, Q hambatan linear/kuadratik |
| Prediksi | M Euler/RK4, E langkah, B toleransi, G hembusan Simulation |
| Penerbangan Adventure | Tahan ← → untuk rem/akselerasi, ↑ ↓ untuk naik/turun |
| Misi | Spasi melepas, P jeda, H bantuan kecuali Hard, S suara, R ulang, Esc menu |
| Saat paket jatuh atau setelah tiba | Tab membuka grafik selisih. F setelah tiba membuka statistik |

## Eksperimen versi 2.1

Di Simulation Utara tekan **E lalu A** untuk Euler dengan langkah 0,5 s. Tekan **R, E, M, A** untuk mengulang dengan RK4. Perbedaan waktu lepas mengubah skor dari 78 menjadi 100. Tekan Tab untuk melihat grafik.

![Perbandingan otomatis](bukti/gambar/autoRK4.png)

Di Adventure Klasik, tekan **L** saat persiapan awal untuk mencoba Muara Kabut, Tanjung Hujan dan Selat Badai. Pitch dan roll mengubah tinggi sasaran pada Normal dan Hard. Kabut dan hujan merupakan efek visual.

![Selat Badai](bukti/gambar/selatan3.png)

[Skor Auto](bukti/data/auto.csv) · [18 kampanye](bukti/data/kampanye.csv) · [Data uji UAV](bukti/data/uav.csv) · [Prediksi meleset](bukti/data/prediksi_meleset.csv)

## Demo praktikum

Dari Main pilih Simulation. Tekan R sebelum setiap percobaan. Di Teluk Pagi, D melepas otomatis pada 2,625 s. Tekan Tab untuk melihat grafik.

| Tombol | Metode | Prediksi selisih | Kontak aktual model |
|---|---|---:|---:|
| D | Euler 0,02 s | +1,135 m | +1,112 m |
| B D | Euler, toleransi 0,25 s | +1,803 m | +1,112 m |
| E D | Euler 0,5 s | +1,778 m | +1,112 m |
| E M D | RK4 0,5 s | +1,109 m | +1,112 m |

![Grafik perbandingan](bukti/gambar/banding.png)

Pada waktu lepas yang identik, prediksi dapat berubah sementara skor tetap konsisten. Tombol C lalu D memperagakan pengaruh fisik parasut pada waktu lepas yang sama. Gunakan Enter untuk memainkan sendiri dan ikuti zona hijau.

## Pengujian dan distribusi

Jalankan `python uji.py` untuk 28 tes tanpa jendela. Tes memperbarui log, tangkapan layar dan dua belas tabel CSV dalam bukti/. GIF merupakan rekaman terpisah. GitHub Actions juga memeriksa kode dengan Ruff dan menjalankan demo EXE tanpa jendela.

```powershell
python -m pip install pyinstaller==6.12.0
python -m PyInstaller --noconfirm --onefile --windowed --name LintasSelat --exclude-module numpy game.py
```

Berkas Windows ada di dist/. Grafis permainan dan audio dibuat melalui kode. Foto profil lokal bersifat opsional. Letakkan FotoPembuat.png di sebelah game.py agar About memuat foto. Tanpa foto, About menampilkan ilustrasi drone. Untuk menyertakan foto di EXE pribadi, tambahkan `--add-data "FotoPembuat.png:."` sebelum `game.py` pada perintah PyInstaller. Simpan EXE dan ZIP berisi foto untuk pengumpulan pribadi. Game dapat berjalan tanpa audio jika perangkat tidak tersedia. Proyek ini merupakan simulasi pendidikan dua dimensi. Parameter tidak dikalibrasi untuk penerbangan nyata.

[Hasil](bukti/data/hasil.csv) · [Model fisika](bukti/data/fisika.csv) · [Konvergensi](bukti/data/konvergensi.csv) · [Interpolasi](bukti/data/interpolasi.csv) · [Risiko](bukti/data/risiko.csv) · [Optimasi](bukti/data/optimasi.csv) · [Log](bukti/data/pengujian.txt)
