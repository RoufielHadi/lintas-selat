# Uji 12.0

131 tes lokal mencakup pembelian dan pemulihan profil, masukan mouse Akademi, peta, pergantian tampilan saat simulasi latar, spline, sensor dan RK45. Enam pemeriksaan EXE mencakup profil, Asia, seluruh peta, penerbangan pembuka dan operasi.

[Kontrak global](../bukti/data/kontrak_global100.csv) mencatat 450 kemenangan dan 1.445 penerimaan pada 20 Hz, benih 41. [Navigasi](../bukti/data/navigasi100.csv) memeriksa kiriman pertama Easy. Terdapat konflik pada 29 rencana awal dan 26 kandidat bebas konflik dari 30 pencarian. Empat pencarian tanpa kandidat hanya menyatakan keterbatasan kisi dan alat awal. Belum ada pengukuran tingkat kesulitan dengan pemain manusia.

## Temuan yang diuji ulang

Pada Precision Easy 01, 12 m, 13 m/s dan parasut, Euler h=0,20 menghasilkan 31/32 pada model dan 9/32 saat divalidasi. Pada h=0,025 hasilnya 27/32 dan 25/32. [Empat pasangan](../bukti/data/validasi110.csv) juga mencakup RK4. Perbedaan kini tampak di dasbor.

Di Tanjung Priok, Aman memilih 12 m, 9 m/s, jendela 0,345 s dan biaya 18,52 unit. Hemat memilih 16 m, 13 m/s, jendela 0,234 s dan biaya 17,01 unit. Cepat memilih 12 m dan 13 m/s. Pada [seluruh kandidat awal Easy](../bukti/data/strategi120.csv), Aman memilih 9 m/s pada 25 rute dan 11 m/s pada satu rute. Hemat memilih 13 m/s pada 24 rute dan 11 m/s pada dua rute. Cepat memilih 13 m/s pada 26 rute. Masih perlu pengujian keseimbangan pada muatan lanjutan.

[Operasi Hard](../bukti/data/operasi120.csv) mencatat satu percobaan per pelabuhan. Pilot 25 Hz mengeklik penanda prediksi dan menekan Spasi tiap 0,2 detik. Tanpa kemudi, Spasi tiap 0,4 detik berakhir dengan waktu habis pada 60 kasus Sedang dan Sulit. Uji final memberikan enam sertifikat ke profil sementara untuk memeriksa tiga tahap tanpa mengubah data pemain.

Pada [360 percobaan operasi](../bukti/data/frekuensi120.csv), satu pilot otomatis per kombinasi pelabuhan, tingkat dan frekuensi menyelesaikan seluruh rute. Ulangi dengan `python uji_operasi.py`. Pilot mengikuti penanda kuning 5 kali per detik pada Sulit. Pada Sedang, pilot mengunci dalam jangkauan dan mengonfirmasi pelepasan kait. Mudah memakai bantuan penuh. Pengujian 20 Hz juga menggambar layar dan memanggil mixer virtual secara berkala.

Uji awal versi 12 menemukan kegagalan daya pada Medical Sulit 27. Ambang servis winch kini 55 unit, atau 60 di Ambon. Uji ulang seluruh kontrak memakai benih yang sama. Hasil berlaku untuk setelan pilot uji. Penerbangan manual dengan angin dan manuver berbeda tetap dapat kehabisan daya.

## Pengujian Indonesia sejak 9.0

[Regresi Nusantara Express](../tests/test_nine.py) mencakup perubahan bantuan setelah pelepasan, pembatalan penerbangan sebelum dan sesudah pelepasan, kapal pesanan, pertukaran titipan, servis, armada, kesesuaian prediksi Euler, interval Wilson, konvergensi, enam latihan dan motor di Balikpapan.

Jalankan `python uji.py`, `python uji_nusantara.py`, `python uji_indikator.py`, `python uji_titipan.py` dan `python uji_kontrak.py`. [Log](../bukti/data/pengujian.txt) dan tabel dalam bukti/data mencerminkan pengujian saat ini. Nomor pada nama berkas lama dipertahankan agar tautan tetap berlaku.

# Uji rilis 8.0

[Sepuluh uji regresi](../tests/test_eight.py) memeriksa jalan truk, kapal tunda, batas tombol, perencanaan, titipan, indikator, servo dan perbaikan drone. Uji Hard juga mensimulasikan respons tertunda 0,45 detik.

- Jalankan `python uji_indikator.py` untuk [468 pelepasan](../bukti/data/indikator80.csv). Pilot melepas pada sinyal pertama di 20, 30, 60 dan 120 Hz. Semua diterima. Pada 20 Hz hasil awal sebelum revisi adalah 114 dari 117.
- Jalankan `python uji_titipan.py` untuk [117 titipan](../bukti/data/titipan80.csv). Pilot mencoba laju mulai 9 hingga 14 m/s sampai memperoleh bonus. Setiap kiriman diuji terpisah. Seluruhnya memiliki solusi pada benih 41.
- Jalankan `python uji_kontrak.py` untuk menguji rentetan kiriman dengan baterai yang berkurang. Seluruh 180 kombinasi level dan kontrak selesai, dengan 585 peti diterima.

Hasil otomatis belum mengukur kesulitan bagi pemain baru maupun kenyamanan audio.

# Uji rilis 7.0

[Sepuluh regresi baru](../tests/test_seven.py) mencakup latihan, pemulihan setelah gagal, jeda dan replay dengan mouse, batas daya Survival, haluan, laju kabel, urutan konvoi, tampilan drone 24 m, bonus kapal tunda dan mixer. Tes haluan lama kini memeriksa bahwa kecepatan dapat berbalik tanpa memindahkan kabin. Uji visual membandingkan dua render identik dengan dan tanpa sprite drone. [Bukti](../bukti/gambar/tinggi7.png).

Laju winch 3,5 / 4,5 / 5,5 m/s memberi durasi 4,572 / 3,583 / 2,984 s dan energi 5,162 / 9,556 / 13,809 J. [Data](../bukti/data/winch70.csv). Pengujian audio otomatis memeriksa pemicu dan volume. Uji dengar dan uji pemula belum dilakukan.


Pada [585 pengiriman](../bukti/data/kontrak60.csv) pilot 20 Hz, 36 level × 5 kontrak selesai pada benih 41. Waktu lepas berubah pada seluruh 117 pasangan Economy–Express dan Economy–Precision. Langkah RK4 terbesar yang lolos adalah 0,20 s pada 34 kasus, 0,10 s pada 396 kasus, 0,05 s pada 141 kasus dan 0,025 s pada 14 kasus. [Perbandingan biaya](../bukti/data/solver60.csv) mencatat satu kasus dengan dua metode dan empat ukuran langkah.

Pengujian unit mencakup pulang manual, rekor harian, batas servis, pemindaian SAR, identitas rintangan, panel latihan, cache komputer, evaluasi turunan, trapesium dan turunan gerak kapal. [Log](../bukti/data/pengujian.txt) • [Final](../bukti/gambar/final6.png) • [SAR](../bukti/gambar/sar6.png). Hasil pilot belum mengukur kenyamanan manusia. Prakiraan angin adalah uji sintetis dan tidak memvalidasi operasi laut.

## Arsip 5.1


Pilot 20 Hz pada benih 41 menuntaskan 180 pasangan level dan kontrak (585 kiriman) tanpa peningkatan. Medical memakai winch. Di Ambon Easy, sisa 48,15 unit sempat menyebabkan kegagalan kiriman kedua. Batas muat 60 unit memicu servis sebelum kiriman kedua.

Jalankan `python uji_kontrak.py` untuk [matriks lengkap](../bukti/data/kontrak51.csv). Pilot bergerak 9 m/s, menyesuaikan tinggi untuk rintangan dan mengganti baterai di bawah ambang. Empat kontrak selain Medical memakai alat bawaan. Uji ini menunjukkan satu cara menyelesaikan setiap kombinasi pada benih awal.

## Pemeriksaan prakiraan

Pada 36 kasus Easy (12 pelabuhan × 3 alat), prakiraan 32 sampel dikelompokkan per 20 poin persentase. Untuk lima kasus di rentang 60–<80%, rata-rata 69,38% menjadi 72,97% pada 128 sampel dengan benih terpisah. Ini menguji konsistensi simulasi angin sintetis.

| Prakiraan | Kasus | Rata-rata N = 32 | Uji N = 128 |
| --- | ---: | ---: | ---: |
| 0 hingga <20% | 7 | 4,46% | 6,70% |
| 20 hingga <40% | 1 | 25,00% | 20,31% |
| 40 hingga <60% | 2 | 50,00% | 54,69% |
| 60 hingga <80% | 5 | 69,38% | 72,97% |
| 80 hingga 100% | 21 | 99,55% | 99,22% |

Kiriman pertama Economy, benih pembanding ditambah 11.000, waktu lepas tetap untuk masing-masing alat. Beberapa kelompok hanya berisi satu atau dua kasus. Hasil [kalibrasi](../bukti/data/kalibrasi51.csv) belum mengukur tingkat sukses pemain manusia atau operasi lapangan.

## Regresi

`tests/test_update51.py` memeriksa biaya pulang, pembatalan Medical, analisis tanpa lepas, salah kapal, medali, grafik, latihan terisolasi, transaksi bengkel, arah kapal dan prakiraan. [Analisis](../bukti/gambar/analisis51.png) · [Salah kapal](../bukti/gambar/kapal51.png) · [Latihan](../bukti/gambar/latihan51.png)

## Arsip audit 5.0

Di Belawan dan Jayapura pada Hard, pilot menunggu 0,45 s setelah indikator menyala. Seluruh tujuh kiriman berhasil pada benih awal setelah penyesuaian laju waktu saat membidik. Data terdapat di reaksi5.csv. Pengujian ini belum mengukur kenyamanan pemain manusia.

Di Sorong, Easy, kiriman pertama, benih 41, tinggi 16 m dan laju 9 m/s, parasut berhasil pada 5 dari 32 sampel (15,63%). Winch berhasil pada 25 dari 32 (78,13%), tetapi kebutuhan daya naik dari 13,72 ke 23,44 unit. Ketika hanya N dinaikkan ke 64, hasilnya 13/64 dan 53/64. Persentase ini mengukur skenario angin sintetis, tanpa mengukur keterampilan pemain menghindari rintangan.

[Uji ulang](../bukti/data/reaksi5.csv) · [Prakiraan](../bukti/data/komputer5.csv)

## Arsip pembanding 4.1

Temuan dan rekomendasi berikut dicatat sebelum perubahan 5.0. Pengujian versi 5.0 memakai radius aktual serta pemeriksaan energi dan daya untuk pilot dengan jeda.

## Temuan dari permainan

Pada 20 pembaruan per detik, pilot uji menghindari rintangan dengan mengubah tinggi dan mempertahankan laju awal 9 m/s. Setiap kiriman dimulai terpisah dengan baterai penuh dan alat bawaan. Ini mengisolasi waktu pelepasan. Tidak ada peserta manusia dalam pengujian.

| Pemicu lepas | Easy | Medium | Hard |
|---|---|---|---|
| Jeda 0,25 detik | 36/36 | 36/36 | 45/45 |
| Jeda 0,45 detik | 36/36 | 36/36 | 42/45 |
| Otomatis | 36/36 | 36/36 | 45/45 |

Pilot dari tests/test_voyage.py memakai ambang horizontal 1,5 m di semua level. Ia menunggu di dalam zona secara kontinu dan mengulang hitungan bila keluar. Pada tiga kegagalan waktu habis, pilot tidak sempat melepas peti. Pesan tambah laju bisa menyesatkan karena laju yang lebih besar juga dapat memperpendek waktu membidik. Lihat [351 percobaan](../bukti/data/audit_reaksi.csv).

Uji ulang khusus Belawan dan Jayapura menggunakan aim_ready sebagai pemicu, termasuk radius Jayapura 1,2 m dan simpangan melintang. Pada jeda 0,25 detik, hasilnya 19/19. Pada 0,45 detik, hasilnya 14/19. Kegagalan terjadi pada Hard Belawan kiriman 2 dan 3 serta Hard Jayapura kiriman 1, 2 dan 4. Kolom jendela_s mencatat penghitung saat uji berakhir, bukan durasi maksimum zona. Lihat [38 percobaan tambahan](../bukti/data/audit_bidik.csv).

## Perubahan yang sudah diterapkan

Pesan pelepasan dan bunyi bidik manual kini memakai satu pemeriksaan prediksi RK4. Jarak dihitung dari dua sumbu. Pengait dengan daya kurang, muatan berisiko rusak, salah kapal dan jalur terlarang tidak memicu anjuran lepas. Kontak aktual tetap menentukan keberhasilan. Lihat [daftar isyarat suara](../assets/sound/README.md).

## Rekomendasi berurutan

1. **Latihan ulang lima kiriman sulit.** Tampilkan waktu masuk dan keluar zona, waktu tombol ditekan serta jejak percobaan sebelumnya. Temukan batas zona dengan biseksi pada selang yang mengapit perubahan tanda jarak dikurangi radius. Pemain dapat belajar mengurangi laju sebelum membidik. Ukur apakah jumlah gagal karena waktu turun tanpa memperbesar dek.
2. **Pilihan kontrak.** Di dermaga, tawarkan pengiriman cepat atau aman untuk rute yang sama. Bandingkan energi benturan, waktu dan sisa daya tiga alat menggunakan RK4. Pemain memilih risiko sebelum berangkat. Pertahankan kontrak standar untuk akses level berikutnya.
3. **Perkiraan cuaca yang bisa dipakai.** Gunakan Monte Carlo dengan sampel angin yang sama untuk setiap alat. Tampilkan peluang masuk dan batas energi pada kondisi kampanye. Jangan menyalin peluang Simulation karena model dek dan anginnya berbeda. Uji dengan benih angin terpisah.
4. **Konvoi dengan perpindahan jalur.** Saat ini tombol T langsung memindahkan jalur. Beri waktu transisi dan tunjukkan titik temu menggunakan interpolasi. Periksa kembali seluruh level konvoi agar waktu pindah tidak membuat misi buntu.
5. **Tantangan akurasi.** Saat rekap, tampilkan prediksi Euler, RK4 dan titik kontak. Beri medali opsional untuk memilih langkah terbesar yang menjaga galat di bawah 0,1 m pada waktu sama. Pertahankan skor pengiriman berdasarkan kontak aktual.
6. **Konsistensi skor.** Hitung bintang setelah bonus dan penalti muatan di career.finish_leg agar skor final dan ambang tiga bintang sejalan. Gunakan jarak dua sumbu juga untuk bonus presisi, yang kini hanya melihat selisih memanjang.
