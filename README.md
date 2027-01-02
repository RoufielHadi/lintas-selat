<div align="center">

# Lintas Selat 17.0 · Laboratorium dan Mode Presentasi Dosen

**Lintas Selat 3D · Ekspedisi Maritim**

[Panduan Godot 4.8](archipelago/README_3D.md) · [Atlas 30 pelabuhan](archipelago/ATLAS.md) · [Google Earth KML](archipelago/pelabuhan.kml) · [Laporan 3D](docs/laporan.md#ekspedisi-3d)

[Uji kampanye](archipelago/VALIDASI_PYTHON_GODOT.md) · [Benchmark](archipelago/benchmark/README.md) · [Bukti visual](archipelago/bukti/visual) · [Kesetaraan fitur](archipelago/docs/PARITAS_2D_3D.md)

![Penerbangan Tanjung Priok](archipelago/bukti/visual/06_penerbangan.png)

Pilih Permainan baru → Mudah → Tanjung Priok → Siapkan drone → Mulai penerbangan. Untuk mencoba versi 3D, buka `archipelago/project.godot` di Godot 4.8 dan tekan F5. Unduhan Windows 17.0 di bawah berisi versi Pygame.

**Terbang dari Tanjung Priok ke Sydney. Antar peti ke dek bergerak dan selamatkan awak kapal di tengah badai.**

<a href="https://github.com/RoufielHadi/lintas-selat/releases/download/v17.0.0/LintasSelat.exe"><img src="docs/unduh-exe.svg" width="268" alt="Unduh EXE 17.0 untuk Windows 64-bit (18,6 MB)"></a>
<a href="https://github.com/RoufielHadi/lintas-selat/releases/download/v17.0.0/Lintas_Selat_170_Windows.zip"><img src="docs/unduh-zip.svg" width="268" alt="Unduh ZIP 17.0 lengkap dengan kode sumber (30,1 MB)"></a>

**Windows 64-bit** · Langsung main tanpa memasang Python · ZIP menyertakan laporan Word dan PDF

[Catatan rilis](https://github.com/RoufielHadi/lintas-selat/releases/tag/v17.0.0) · [Laboratorium 17.0](docs/laboratorium17.md) · [Panduan pemain](docs/ekspedisi15.md) · [Laporan](docs/laporan.md) · [Model numerik](docs/metode.md)

<img src="bukti/gambar/terbang15.png" width="900" alt="Drone membawa peti obat menuju kapal Aruna di Tanjung Priok">

**30 pelabuhan** · **6 wilayah** · **10 bab** · **3 tingkat kesulitan**

</div>

## Presentasi dan eksperimen 17.0

Buka `LintasSelat.exe`. Dari menu utama, pilih **L** untuk menjelajahi 10 topik laboratorium. Tekan **L → 7 → D** untuk presentasi RK4. Tekan **T** untuk tabel, **← →** untuk langkah dan **D** untuk kembali. Di laboratorium, **A** menyimpan percobaan, **B** membandingkan dan **E** mengekspor CSV serta laporan Markdown.

[Petunjuk 10 topik](docs/laboratorium17.md) · [Contoh perbandingan A/B](bukti/data/lab17/biseksi_B.md) · [Log 172 tes](bukti/data/pengujian170.txt)

![Presentasi tahapan RK4](bukti/gambar/lab17_d6.png)

<details>
<summary>Arsip laboratorium 16.0 dan perbaikan penerbangan 15.1</summary>

## Arsip laboratorium 16.0

Buka `LintasSelat.exe`. Tekan **L** di menu utama untuk membandingkan Euler dan RK4, memutar ulang biseksi, menguji stabilitas dan mencoba optimasi waktu lepas. Tekan **M** untuk misi dan **E** untuk menyimpan data CSV.

[Petunjuk eksperimen](docs/laboratorium16.md) · [Contoh CSV](bukti/data/lab16_awal.csv) · [Hasil 162 tes](bukti/data/pengujian160.txt)

![Laboratorium numerik](bukti/gambar/lab16_0.png)

## Perbaikan penerbangan dari versi 15.1

Peti yang menyentuh tepi kabin kini terdeteksi lebih akurat. Perhitungan baterai mengikuti perubahan angin selama penerbangan. Tekan **Tab** setelah melepas peti untuk membandingkan galat posisi memanjang dan lateral, waktu, serta energi benturan.

[Hasil eksperimen dan grafik](docs/verifikasi151.md) · [Data CSV](bukti/data/numerik) · [Proposal](docs/proposal.md)

</details>

## Mainkan dalam tiga langkah

1. **Unduh** [EXE](https://github.com/RoufielHadi/lintas-selat/releases/download/v17.0.0/LintasSelat.exe) untuk langsung bermain. Jika memilih [ZIP](https://github.com/RoufielHadi/lintas-selat/releases/download/v17.0.0/Lintas_Selat_170_Windows.zip), ekstrak seluruh paket lalu buka `LintasSelat17/dist/LintasSelat.exe`. Buka `LintasSelat17/docs/Format_GMBTD_170/` untuk laporan Word dan PDF. ZIP juga memuat kode sumber, contoh CSV, dan hasil uji.
2. **Pilih Main → Mudah → Tanjung Priok.** Cocokkan peti dengan pesanan menggunakan tombol panah. Tekan <kbd>Enter</kbd> untuk memuat, lalu tekan lagi setelah kait terkunci.
3. **Terbang ke kapal.** Gunakan <kbd>↑</kbd> <kbd>↓</kbd> untuk mengatur ketinggian dan <kbd>←</kbd> <kbd>→</kbd> untuk mengatur laju. Tekan <kbd>Spasi</kbd> saat muncul **LEPAS**.

## Pilih perjalananmu

| Mode | Tantangan |
| --- | --- |
| **Ekspedisi** | Tuntaskan 259 pengiriman dan 30 operasi penutup di tiga tingkat kesulitan. Kumpulkan enam sertifikat untuk membuka **Global Rescue**. |
| **Pengiriman** | Antar 289 peti. Pilih antara jatuh bebas, parasut, dan winch sesuai angin serta batas energi benturan. |
| **Simulasi** | Lepas peti pada waktu yang sama, lalu bandingkan prediksi Euler dan RK4 terhadap posisi kapal. |

Tekan <kbd>I</kbd> di peta untuk beralih antara Ekspedisi dan Pengiriman pada level baru. Tekan <kbd>C</kbd> di menu utama untuk melanjutkan checkpoint terakhir.

<p align="center">
  <img src="bukti/gambar/world15.png" width="48%" alt="Atlas enam wilayah dan progres bab">
  <img src="bukti/gambar/siap2915.png" width="48%" alt="Pengarahan sebelum terbang di Sydney">
</p>

Di Benoa, kamu bisa naik melewati kawanan burung atau menekan <kbd>Y</kbd> di dermaga untuk memutar dengan biaya 9 daya. Penuhi sasaran tambahan tanpa benturan untuk mendapat **25 poin** dan hingga **9 detik bantuan** pada operasi penutup bab.

## Komputasi numerik di balik permainan

Tekan <kbd>V</kbd> di dermaga untuk merencanakan penerbangan. Setelah melepas peti, tekan <kbd>Tab</kbd> untuk membandingkan galat posisi relatif, waktu kontak, dan energi benturan. Gunakan <kbd>F9</kbd> untuk memantau performa.

<p align="center">
  <img src="bukti/gambar/parasut15.png" width="48%" alt="Pengiriman dengan parasut">
  <img src="bukti/gambar/galat15.png" width="48%" alt="Perbandingan Euler, RK4, dan kontak fisik">
</p>

[![Windows CI](https://github.com/RoufielHadi/lintas-selat/actions/workflows/test.yml/badge.svg)](https://github.com/RoufielHadi/lintas-selat/actions/workflows/test.yml)
[150 tes otomatis](bukti/data/pengujian150.txt) · [Uji konvergensi](bukti/data/ekspedisi150.csv) · [Proposal](docs/proposal.md) · [Lisensi MIT](LICENSE)

<details>
<summary><strong>Panduan lengkap misi, kendali, dan servis</strong></summary>

## Kontrak dan servis

**N di dermaga** memilih kontrak standar atau mengganti dua peti pertama dengan obat dan elektronik dalam urutan yang dipilih. Dua pilihan prioritas membawa hembusan tambahan pada detik 2–8. Tuntaskan tanpa kesalahan untuk bonus 55–80 koin. Perhatikan suhu motor saat mengejar waktu.

**G di dermaga** mengisi sampai 80% dalam 0,8 detik dengan biaya 2 koin dari imbalan. **B** mengisi penuh dan memperbaiki rotor dalam 1,6 detik dengan biaya 5 koin. Saat terbang, **H** mengatur petunjuk. Gunakan radar untuk mengantisipasi rintangan dan **Tab** untuk melihat instrumen.

![Servis baterai](bukti/gambar/service.gif)

![Pelepasan winch](bukti/gambar/winch.gif)

[Galeri 30 pelabuhan](bukti/gambar/pelabuhan13.png) · [Hasil uji dan batas simulasi](docs/audit-gameplay.md)

**W** membuka Atlas Dunia. Gunakan panah dan Enter atau pilih wilayah dengan mouse. Di peta, **Z** memperbesar lokasi dan **R** menjalankan operasi di pelabuhan terbuka. **C** di menu melanjutkan checkpoint terakhir jika ada. Tekan **A** untuk enam latihan.

![Atlas dunia](bukti/gambar/world15.png)

Setiap pelabuhan menyediakan satu operasi di luar kampanye. Kendalikan drone dengan panah kiri dan kanan, atau klik posisi yang diinginkan. **Spasi** menurunkan kait atau memulai pendaratan. Mudah mengikuti kapal. Sedang membutuhkan kunci dalam 72 piksel. Tekan Spasi lagi saat diminta untuk melepas kait. Sulit membutuhkan aktivasi dalam 32 piksel dan koreksi manual. Bidik penanda kuning yang memproyeksikan dek 0,7 detik ke depan. Jaga selisih kecepatan tetap kecil. **X** membatalkan pendekatan. Aktifkan Auto lepas di Pengaturan untuk bantuan penuh. P menjeda. Selesaikan final di enam wilayah pada tingkat mana pun untuk membuka **W → F**. Global Rescue melintasi Labuan Bajo, Cape Town dan Sydney.

![Latihan operasi](bukti/gambar/brief12.png)

Pada pendaratan, kurangi laju horizontal dan biarkan drone mengerem saat mendekati dek. Pada pengangkatan, perhatikan tegangan kabel. Jika derek melintas, tunggu tanda merah hilang. Operasi pertama yang berhasil memberi 35 koin, dengan bonus 5 atau 10 di Sedang atau Sulit bila tanpa bantuan penuh dan tanpa pembatalan. Final memberi 200 koin sekali.

![Evakuasi](bukti/gambar/sar12.png)

Di dermaga masuk ke **V**. **F3** memperbesar bacaan pilot. Gunakan **R** untuk melihat profil rintangan dan **B** untuk mengganti tujuan optimasi. **O** menghitung kandidat di latar belakang. Tunggu hasil sebelum menekan Enter. **I** membuka tampilan teknik dan **G** membuka lab. Untuk Walet atau Elang yang dibeli, Enter menyimpan pilihan tinggi, laju dan alat per level dan muatan.

Kolom model menunjukkan prediksi metode pilihan. Validasi menghitung ulang kondisi kontak pada waktu yang sama memakai RK4 dengan langkah 0,005 s. Keduanya mengasumsikan rintangan telah dilewati. [Hasil eksperimen](bukti/data/validasi110.csv) · [Perbandingan strategi](bukti/data/strategi130.csv) · [Operasi](bukti/data/operasi120.csv)

![Validasi Precision](bukti/gambar/pilot12.png)

## Enam peta pesisir

Pilih Main dan tingkat kesulitan. Tekan **Tab** atau klik tombol kiri atas untuk berpindah peta. Indonesia, Asia, Eropa, Amerika, Afrika dan Australia masing-masing memiliki pelabuhan awal. Page Up kembali ke wilayah sebelumnya. Pilih pelabuhan dengan panah dan Enter atau klik penanda. Setiap wilayah memiliki urutan pembukaan sendiri. Harian dan Survival memakai seluruh 30 pelabuhan.

![Sydney](bukti/gambar/port10_30.png)

![Atlas Amerika](bukti/gambar/atlas10_3.png)

Bentuk pantai diadaptasi dari [Natural Earth 1:50m Land](https://www.naturalearthdata.com/downloads/50m-physical-vectors/50m-land/). Relief, cuaca dan latar bersifat ilustratif. [Audit dan pengujian ekspansi](docs/audit-asia.md).

## Memilih rute dalam mode Pengiriman

| Tingkat | Pelabuhan | Kiriman |
|---|---:|---:|
| Mudah | 30 | 89 |
| Sedang | 30 | 89 |
| Sulit | 30 | 111 |

Coba Singapura di Mudah. Buka **V**. Uji dek dapat menunjukkan 32/32, tetapi burung melintas pada 1,7 detik. Tekan **O** untuk mencari ketinggian dan laju yang lolos pemeriksaan. Jika tidak ada kandidat, ganti alat atau kendalikan ketinggian saat terbang. **Z** menambah ketidakpastian posisi, angin dan reaksi. Angka pulang sudah mengurangi 6 unit daya.

**L** di peta membuka kantor cabang. Pembelian drone menambah penghasilan saat dipakai. Semua tipe tetap tersedia untuk dipinjam. Selesaikan pelabuhan terakhir wilayah untuk mendapatkan sertifikasi.

[Simulasi 450 kombinasi](bukti/data/kontrak_global100.csv) · [Pemeriksaan navigasi](bukti/data/navigasi100.csv)

## Mulai bermain

- Tekan **A** di menu untuk membuka Akademi Pilot. Pilih latihan dengan tombol panah lalu Enter. T tetap membuka dua penerbangan latihan lama.
- Tekan **H** di peta untuk mengganti drone sebelum memulai level baru. Level yang dilanjutkan memakai drone yang sudah tersimpan.
- Buka **V** di dermaga. Tekan **I** untuk berpindah antara tampilan pilot dan teknis. **M** memilih metode, **H** memilih langkah, **G** membuka grafik galat.
- Tekan **F** untuk titipan. Di final malam Balikpapan, titipan menyebabkan penurunan performa motor kiri setelah 23 m. Servis di dermaga dengan B. Final Tanjung Perak menantang presisi di tengah badai.
- Keluar saat terbang atau saat paket jatuh menghabiskan satu kesempatan beserta daya yang sudah dipakai dan ongkos pulang. Mengurangi bantuan menjelang kontak tidak menaikkan skor.

![Akademi Pilot](bukti/gambar/akademi9.png)
![Komputer pilot](bukti/gambar/pilot10.png)

## Titipan pelabuhan

Setelah memuat peti, tekan **F** untuk menerima titipan dengan bonus 35 poin. Misalnya, untuk kapal mogok gunakan winch dan selesaikan pengiriman dalam 12 detik. Lihat [tujuh jenis titipan](docs/kampanye.md#titipan-dan-bintang) dan [hasil pengujian](docs/audit-gameplay.md).

![Hasil pengiriman dengan titipan](bukti/gambar/titipan8.png)

## Level 00 dan kendali

Tekan **T** di menu utama atau Pilih Misi. Pilih peti obat dengan panah, tekan Enter untuk memuat, tunggu pengait terkunci, lalu tekan Enter untuk terbang. Spasi melepas paket. Pada putaran pertama waktu berhenti di dekat pusat sasaran. Putaran kedua memakai angin searah 2 m/s. Enter mengulang setelah gagal, Esc keluar tanpa mengubah karier. Setelah dua keberhasilan, Enter membuka peta Mudah.

![Latihan](bukti/gambar/latih71.png)

- Kiriman kedua Priok memberi bonus 10 jika saat melintasi posisi 20 m ketinggian minimal 19 m atau waktu simulasi sudah mencapai 2,85 s. Rem dengan ← atau naik dengan ↑.
- Di dermaga konvoi, **U** menukar dua pesanan pertama sebelum terbang. **T** mengganti jalur, termasuk saat terbang.
- Pilih winch dengan **C** lalu **W** saat siap untuk mengganti laju kabel antara 3,5, 4,5 dan 5,5 m/s. Saat terbang, W kembali berfungsi sebagai kendali naik jika WASD aktif.
- **Tab** saat terbang menampilkan skor, kondisi rangka dan sisa upaya. Pada bantuan lengkap, titik putih adalah panduan dan penanda emas memakai metode yang dipilih di lab.
- **O** membuka pengaturan. Atur volume utama, musik, efek dan lingkungan secara terpisah dengan ← dan →. **F2** membisukan seluruh suara.
- Survival tidak menghabiskan servis saat baterai dan rotor sudah penuh. Jika pulang manual menghabiskan cadangan daya terakhir, gunakan Enter untuk pulang otomatis.

[Lihat uji laju kabel](bukti/data/winch70.csv) · [Kapal pesiar Benoa](bukti/gambar/benoa7.png) · [Konvoi di 24 m](bukti/gambar/tinggi7.png)

## Operasi khusus

- **D di peta** membuka tantangan berdasarkan tanggal lokal dan tingkat. Rekor disimpan terpisah dari bintang kampanye.
- **E di peta** membuka Survival dengan tiga servis. Dua kiriman sempurna beruntun memberi satu servis tambahan, begitu juga saat pindah pelabuhan. Maksimum empat servis. Jika daya tidak cukup untuk memuat kiriman berikutnya dan servis habis, putaran berakhir.
- **Q di Labuan Bajo** memindai sekoci saat drone berada pada jarak 9–35 m dari dermaga. Antar kit SAR untuk bonus 30 poin.
- **Konvoi** bermanuver di Bitung dan Tanjung Perak setelah tiga detik. Pilih lajur pesanan dengan T. Final memberi tambahan 20 poin untuk kiriman tanpa benturan.
- **Express** menggeser dek 3 m mendekat dan mengurangi tenggat 0,5 s. Bonus 25 jika waktu terbang hingga lepas ditambah servis tidak melebihi 6,6 s per kiriman secara kumulatif. **Medical** dan Benoa memberi bonus 20 bila peti utuh atau sempurna tiba dalam 10 detik. **Precision** menggerakkan sasaran, dengan bonus 30 untuk radius 0,15 m dan 10 untuk radius 0,45 m di luar pusat.
- Kombo sempurna menambah 15 poin per mata rantai sejak kiriman kedua. Total karier mencakup pengulangan. Penghitung unik mencatat nomor kiriman kampanye yang berhasil sejak versi 6.0.

Di dermaga tekan **V**, kemudian **G** untuk membuka lab. Tekan **M** untuk memilih Euler atau RK4 dan **H** untuk mengubah langkah. G kembali ke komputer dan Enter menerapkan pilihan. Dengan bantuan lengkap, tekan Tab saat terbang. Penanda emas menunjukkan prediksi yang dipilih. Lintasan bantuan dan perhitungan kontak tetap terpisah. Medali memberi 15 poin untuk kiriman manual yang berhasil dengan langkah terbesar yang memenuhi toleransi dan anggaran evaluasi. Uji ulang bila manuver mengubah kondisi pelepasan.

![Lab](bukti/gambar/lab6.png)

## Penerbangan pertama di versi 17.0

Pilih Main → Mudah → Tanjung Priok. Tekan **V** di dermaga untuk membuka Flight Computer. Pilih kontrak dengan ← →, atur tinggi dengan ↑ ↓ dan laju dengan A/D. Gunakan C untuk alat, N untuk 32 atau 64 sampel, M dan H untuk tantangan metode serta langkah. Enter menerapkan pilihan dan Esc membatalkannya. Pengaturan diterapkan sebelum terbang. Kontrak terkunci sejak lepas landas pertama hingga level berakhir.

![Perbandingan alat](bukti/gambar/komputer5.png)

Coba parasut untuk obat pertama. Pilih peti lalu tekan Enter dua kali dengan jeda pemuatan. Spasi melepas peti. Saat terbang, T memindahkan jalur konvoi dalam 1,2 detik simulasi. J mengakhiri penerbangan darurat dengan biaya tiga unit daya dan satu kesempatan. Tekan B di dermaga untuk servis keempat rotor.

Setelah kontak, tekan **V** untuk membandingkan Euler, RK4 dan kontak aktual. Spasi mengulang animasi, P menjeda, ↑ ↓ mengatur laju 0,25–2× dan ← → menggeser 0,1 s. Klik garis waktu untuk memilih posisi. L membuka latihan dari sekitar satu detik sebelum lepas. L mengulang latihan dan V kembali. Jika waktu habis, V menampilkan analisis zona. Tekan X saat hasil gagal dan kesempatan masih ada untuk kembali ke dermaga dengan konfigurasi yang sama. Jejak lepas sebelumnya terlihat jika bantuan aktif. Baterai dan kerusakan tetap berlaku.

Peluang di komputer berasal dari skenario angin sintetis dengan penerbangan datar. [Cakupan uji](docs/audit-gameplay.md) memuat hasil per kelompok prakiraan dan batas interpretasinya.

![Putar ulang](bukti/gambar/replay5.png)

[Data prakiraan](bukti/data/komputer5.csv) · [Uji jeda 0,45 detik](bukti/data/reaksi5.csv)



## Menjalankan kode sumber

Untuk efek suara tambahan lihat [panduan WAV](assets/sound/README.md). Untuk menjalankan kode sumber gunakan Python 3.13 dan Pygame 2.6.1 dari folder proyek.

```powershell
python -m pip install -r requirements.txt
python game.py
```

## Rute Indonesia dalam mode Pengiriman

Pilih **Main → Mudah, Sedang atau Sulit → level**. Gunakan panah dan Enter atau klik kartu. Level pertama setiap tingkat langsung terbuka. Selesaikan level untuk membuka pelabuhan berikutnya.

| Tingkat | Level | Kiriman | Cadangan per level | Tantangan |
|---|---:|---:|---:|---|
| Mudah | 12 | 36 | 5 | Latihan pertama di Tanjung Priok, fokus panjang |
| Sedang | 12 | 36 | 4 | Angin lebih kuat, rintangan sejak awal |
| Sulit | 12 | 45 | 3 | Rintangan ganda, lebih banyak badai dan muatan |

![Pilihan pelabuhan](bukti/gambar/peta1.png)

1. Pilih peti sesuai manifest dengan ← →. B mengganti baterai dan memperbaiki rangka. Di bawah 48 unit daya (55 untuk winch, 60 di Ambon), lakukan servis dahulu. C beralih antara jatuh bebas, parasut dan winch. Tekan T untuk mencocokkan nama kapal pada misi konvoi.
2. Tekan Enter untuk memuat lalu Enter untuk terbang. Tahan ↑ untuk melewati rintangan pada 20 m. Turun dengan ↓ menuju 12 m untuk kabel. Gunakan ← → untuk mengubah laju. Alternatifnya gunakan WASD.
3. Lepas dengan Spasi atau klik setelah melewati rintangan. Perhatikan indikator hijau, arah angin dan risiko benturan. Tekan Tab untuk grafik dan F untuk rekap setelah kontak.
4. Enter membawa drone pulang otomatis. M saat hasil antara memulai perjalanan pulang manual jika drone tidak jatuh. Lewati tiang di atas 13 m dan turun sampai 3 m atau lebih rendah sebelum 4,5 detik untuk 25 poin tambahan.

| Layar | Kontrol |
|---|---|
| Menu dan peta | O untuk volume, bantuan, kontrol, detail, layar penuh dan pelepasan otomatis. F11 mengubah layar penuh. |
| Peta | B bengkel, Y pencapaian, N mengganti seed, D harian, E Survival. Pilih nomor pelabuhan dengan klik atau panah dan Enter. |
| Penerbangan | P jeda, F2 suara, R ulang dengan konfirmasi, Esc kembali ke peta. |
| Progres | Bintang dan checkpoint disimpan di `%LOCALAPPDATA%/LintasSelat` pada Windows. Survival tidak menyimpan posisi di tengah misi. |

![Parasut terbuka](bukti/gambar/alat1.png)

[Petunjuk dan skor](docs/kampanye.md) · [117 kiriman](bukti/data/nusantara.csv) · [Uji reaksi](bukti/data/reaksi.csv) · [Perbandingan alat](bukti/data/metode4.csv) · [Daya](bukti/data/daya.csv) · [Regresi](bukti/data/regresi.csv) · [Uji hambatan](bukti/data/hambatan.csv)

</details>

<details>
<summary><strong>Praktikum, Adventure Klasik, dan contoh eksperimen</strong></summary>

## Praktikum dan Adventure Klasik

Tekan Enter pada Simulation. Untuk mengulang eksperimen Adventure versi 2.1, sorot Mudah, Sedang (dahulu Normal) atau Sulit lalu tekan **K**. Proposal dan laporan 13.0 memisahkan eksperimen klasik dan kampanye. Di kedua mode ini, selesaikan tiga kiriman dan lepas sebelum detik kedelapan. Kampanye memakai radius 1,5 m, 1,2 m di Jayapura atau 0,9 m untuk kontrak Precision.

| Mode | Paket | Kondisi |
|---|---:|---|
| Simulation | 8 | Rute tetap, eksperimen terulang, panduan Newton, risiko Monte Carlo |
| Adventure Mudah | 8 | Posisi awal acak, angin nominal, prediksi selisih lengkap |
| Adventure Sedang | 6 | Hembusan per paket, ombak 0,45 m, petunjuk terbatas |
| Adventure Sulit | 4 | Angin berubah terhadap waktu, ombak 0,95 m, tanpa bantuan |

Adventure Klasik dimulai dengan daya 100%. Manuver dan laju tinggi menguras daya lebih cepat. Baterai habis sebelum pelepasan mengakhiri misi. Rekor per mode disimpan di %LOCALAPPDATA%/LintasSelat/records.json pada Windows atau di folder pengguna jika LOCALAPPDATA tidak tersedia.

| Tahap | Tombol |
|---|---|
| Menu | Klik atau ↑ ↓ dan Enter. Panduan berisi petunjuk dan Tentang menjelaskan misi, metode numerik dan profil pengembang |
| Sebelum penerbangan pertama | L memilih Utara atau Selatan. Masing-masing punya tiga rute. |
| Simulation | A melepas sesuai prediksi, V mengaktifkan profil UAV dan C mematikan parasut. Q mengatur drag horizontal saat V aktif. |
| Persiapan | ← → laju, ↑ ↓ tinggi, C parasut, Q hambatan linear/kuadratik |
| Prediksi | M Euler/RK4, E langkah, B toleransi, G hembusan Simulation |
| Penerbangan Adventure | Tahan ← → untuk rem/akselerasi, ↑ ↓ untuk naik/turun |
| Misi | Spasi melepas, P jeda, H bantuan kecuali Sulit, S suara, R ulang, Esc menu |
| Saat paket jatuh atau setelah tiba | Tab membuka grafik selisih. F setelah tiba membuka statistik |

## Eksperimen klasik

Di Simulation Utara tekan **E lalu A** untuk Euler dengan langkah 0,5 s. Tekan **R, E, M, A** untuk mengulang dengan RK4. Perbedaan waktu lepas mengubah skor dari 78 menjadi 100. Tekan Tab untuk melihat grafik.

![Perbandingan otomatis](bukti/gambar/autoRK4.png)

Di Adventure Klasik, tekan **L** saat persiapan awal untuk mencoba Muara Kabut, Tanjung Hujan dan Selat Badai. Pitch dan roll mengubah tinggi sasaran pada Normal dan Sulit. Kabut dan hujan merupakan efek visual.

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

</details>

<details>
<summary><strong>Pengujian dan pembuatan EXE Windows</strong></summary>

## Pengujian dan distribusi

Jalankan `python uji.py` untuk 150 tes tanpa jendela. Tes memperbarui log, tangkapan layar dan tabel CSV dalam bukti/. Gunakan `python uji_interaktif.py` untuk menggabungkan simulasi, gambar dan mixer audio di 30 pelabuhan, `python uji_visual.py` untuk mengukur pergeseran kamera dan tumpang tindih, serta `python uji_prioritas.py` untuk 180 misi prioritas. Jalankan `python uji_operasi.py` untuk 360 simulasi pada empat frekuensi, `python uji_global.py` untuk navigasi dan `python uji_kontrak.py --global` untuk 450 kombinasi. Tanpa opsi --global, simulasi kontrak terbatas pada 180 kombinasi Indonesia. Nama CSV kontrak60 dan solver60 dipertahankan agar tautan lama tetap berlaku. GitHub Actions juga memeriksa kode dengan Ruff dan menjalankan demo EXE tanpa jendela.

```powershell
python -m pip install pyinstaller==6.12.0
python -m PyInstaller --noconfirm --onefile --windowed --name LintasSelat --exclude-module numpy game.py
```

Berkas Windows ada di dist/. Grafis permainan dan audio dibuat melalui kode. Foto profil lokal bersifat opsional. Letakkan FotoPembuat.png di sebelah game.py agar Tentang memuat foto. Tanpa foto, Tentang menampilkan ilustrasi drone. Untuk menyertakan foto di EXE pribadi, tambahkan `--add-data "FotoPembuat.png:."` sebelum `game.py` pada perintah PyInstaller. Simpan EXE dan ZIP berisi foto untuk pengumpulan pribadi. Game dapat berjalan tanpa audio jika perangkat tidak tersedia. Tampilan samping memproyeksikan tiga koordinat paket. Parameter tidak dikalibrasi untuk penerbangan nyata.

[Hasil](bukti/data/hasil.csv) · [Model fisika](bukti/data/fisika.csv) · [Konvergensi](bukti/data/konvergensi.csv) · [Interpolasi](bukti/data/interpolasi.csv) · [Risiko](bukti/data/risiko.csv) · [Optimasi](bukti/data/optimasi.csv) · [Log](bukti/data/pengujian.txt)

[Audit gameplay dan pengujian waktu reaksi](docs/audit-gameplay.md)

</details>
