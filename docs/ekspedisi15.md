# Lintas Selat 15.0 — Ekspedisi Maritim

Buka **dist/LintasSelat.exe** di Windows atau jalankan **python game.py** dari folder proyek setelah memasang requirements.txt. Pilih Main → Mudah → Tanjung Priok. Tekan I pada peta di pelabuhan tanpa checkpoint untuk mengganti mode. Ekspedisi dipilih saat aplikasi dibuka pertama kali. Checkpoint 13.0 mempertahankan aturan Pengiriman. Tanda • di kartu mode menandakan checkpoint.

![Peta](../bukti/gambar/peta15.png)

## Perubahan kode sumber 15.1

Tekan Tab sesudah melepas peti. Δx mengukur selisih posisi memanjang relatif kapal dan Δz mengukur selisih lateral. Δt dan ΔE menunjukkan selisih waktu dan energi benturan nominal. Lihat [Verifikasi numerik 15.1](verifikasi151.md). Gambar dan tabel perjalanan 15.0 di bawah merupakan arsip pengujian versi rilis.

## Perjalanan dan keputusan

Pada penerbangan pertama tunggu tanda LEPAS. Di Priok kedua ada kapal tunda. Naik dulu atau rem sebelum 20 m. Di Benoa, pilih apakah menghindari burung dengan kendali ketinggian atau memutar. Selesaikan pendekatan pertama di Belawan dengan menyamakan posisi dan kecepatan drone terhadap kapal.

| Tombol | Kapan | Dampak |
|---|---|---|
| I | Peta | Ekspedisi atau Pengiriman untuk level baru |
| Y | Dermaga ekspedisi dengan rintangan | Lewati rintangan terakhir, biaya 9 daya saat berangkat. Tekan lagi untuk membatalkan |
| N | Sebelum misi reguler yang memiliki dua peti | Kontrak prioritas mengganti dua peti pertama dan menambah hembusan. Pilihan alat manual dan titipan tetap aktif |
| F | Dermaga atau siap terbang | Titipan tambahan sesuai muatan atau klien |
| C / W | Sebelum terbang | Ganti alat atau atur laju winch |
| V | Dermaga atau hasil | Perencanaan atau latihan ulang melalui L |
| Tab | Terbang atau sesudah pelepasan | Instrumen pilot atau perbandingan galat |
| F9 | Selama bermain | FPS, p95 antar-frame dan waktu dari permintaan pelepasan terdeteksi hingga frame mode drop |
| X | Hasil gagal atau operasi | Ulang kiriman jika tersedia atau batalkan pendekatan |
| Q | Labuan Bajo atau pengarahan final kedua | Pindai sekoci atau pilih rute cepat bila tersedia |

Setiap target ekspedisi yang dipenuhi tanpa benturan dan dengan pengiriman berhasil memberi 25 poin. Tiga keberhasilan unik pertama per bab dan tingkat memberi masing-masing tiga detik tambahan pada operasi. Jika target di lintasan terlewat di luar Priok, kapal dapat bergeser dua meter dalam tiga detik dengan posisi dan laju yang kontinu. Koreksi berdasarkan penanda terbaru. Peluang dari komputer pilot merupakan prakiraan dengan laju dan tinggi datar. Hembusan, ayunan, perubahan laju dan keputusan di lintasan dapat menggeser waktu optimal.

![Persiapan](../bukti/gambar/benoa15.png)

| Bab | Rute | Penutup |
|---|---|---|
| 1 | Tanjung Priok, Benoa, Belawan | Pendaratan |
| 2 | Makassar, Labuan Bajo, Balikpapan | Motor lemah |
| 3 | Bitung, Sorong, Ambon | Evakuasi |
| 4 | Jayapura, Kupang, Tanjung Perak | Derek |
| 5 | Singapura, Laem Chabang, Da Nang | Kanal |
| 6 | Manila, Busan, Yokohama | Kabut |
| 7 | Lisboa, Rotterdam, Helsinki | Konvoi |
| 8 | New York, Balboa, Santos | Badai |
| 9 | Tanger Med, Dakar, Cape Town | Hembusan |
| 10 | Fremantle, Darwin, Sydney | Pendaratan |

Operasi menggantikan peti terakhir pada pelabuhan ketiga setiap bab. Tekan Enter setelah pengarahan. Spasi mengaktifkan pendekatan. Mudah dapat mengikuti otomatis. Sedang memerlukan aktivasi dalam 72 piksel dan, untuk pengangkatan, konfirmasi terakhir. Sulit memerlukan aktivasi dalam 32 piksel dan kendali manual. Enter sesudah waktu habis mengulang operasi. Menyelesaikan satu bab pertama kali memberi 60 koin di luar imbalan kontrak. Operasi bebas R dan penghargaan bab dihitung terpisah.

**Final** tersedia melalui W lalu F setelah enam sertifikat. Selesaikan Labuan Bajo tanpa membatalkan pendekatan untuk membuka pilihan Q di Cape Town. Rute cepat memberi hembusan tambahan dan cadangan empat detik di Sydney. Setiap enam detik penuh yang tersisa juga menambah satu detik, dengan total cadangan maksimal sepuluh detik. Jalur biasa tetap tersedia.

![Operasi pertama](../bukti/gambar/operasi15.png)

## Tahapan perubahan

- **13.1** menyatukan ambang baterai 24%, memperbaiki tombol Jeda, mempertahankan setelan saat N dipilih, memperjelas pesanan Klinik dan memperpanjang batas integrasi horizontal untuk model field.
- **13.5** memindahkan proyeksi sprite terbang ke resolusi keluaran. Kamera tetap mengikuti drone. Faktor perlambatan memakai transisi halus dan filter eksponensial. Data kontak tersedia sebelum grafik perbandingan selesai.
- **14.0** menambahkan sepuluh bab, tujuh sasaran, operasi terintegrasi, jalur memutar, serta Harian dan Survival di 30 lokasi. Jumlah lokasi asli tetap 12, 6, 3, 3, 3 dan 3. Atlas menampilkan progres per bab dan wilayah.
- **14.5** menambahkan aktivitas kapal dan dermaga, pantulan, pergerakan derek, gapura, pinisi, feri, serta suara lingkungan berdasarkan lokasi. Peringatan lalu lintas memiliki bunyi tersendiri. Lapisan angin mengikuti laju relatif. Dinamika volume musik lama mengikuti keadaan operasi. Efek motor cepat memakai penyaringan dan interpolasi.
- **15.0** menghubungkan angin, respons laju, muatan cair, ayunan winch dan bantuan antarmisi. Global Rescue membawa keputusan dari tahap sebelumnya.

## Model dan pengujian

Model ekspedisi memakai sublangkah pilot maksimal 1/120 s. Gaya efektif angin memengaruhi laju drone dengan kompensasi terbatas. Cairan dimodelkan sebagai osilator teredam dengan percepatan −a − 15x − 2,2v. Sebelum pelepasan, ayunan satu meter diintegrasikan dengan RK4. Sudut dan laju sudut diteruskan ke model kabel memanjang. Konstanta angin, redaman, daya dan suhu adalah parameter permainan. Profil lokasi dan cuaca merupakan ilustrasi.

Saat kontak, posisi RK4 di antara dua langkah memakai interpolasi Hermite kubik beserta turunannya. Waktu kontak diperhalus dengan biseksi. Euler tetap memakai interpolasi linear. Tabel Tab mengukur simpangan relatif kapal, waktu dan energi terhadap acuan nominal RK4 langkah 0,005 s. Skor menggunakan kontak fisik yang mempertimbangkan permukaan dan batas dek.

![Perbandingan numerik](../bukti/gambar/galat15.png)

| Perintah | Bukti dan cakupan |
|---|---|
| python uji.py | [150 tes](../bukti/data/pengujian150.txt) termasuk checkpoint, servis, alat dan penyimpanan. Pengetesan proyek menulis ulang bukti lama, gunakan salinan saat perlu mempertahankannya |
| python uji_ekspedisi.py | [259 kontak](../bukti/data/ekspedisi150.csv) dan 30 operasi di tiga tingkat. Setiap tingkat memakai profil sementara tersendiri |
| python uji_ekspedisi.py --standar | [289 kontak](../bukti/data/kontak150.csv) pada kampanye Pengiriman |
| python uji_batas.py | [Kasus analitik dan tepi](../bukti/data/batas150.txt) pada dek datar tanpa angin berubah, laut, kabin, kontainer, radius dan batas energi |
| python uji_gerak.py | [828 frame virtual](../bukti/data/gerak150.csv) pada lima lokasi |
| Pemeriksaan paket Windows | [Delapan skenario EXE](../bukti/data/windows150.txt) |

Untuk 548 pelepasan sukses pada jalur langsung, ID kapal dan permukaan tetap sama pada h = 0,005, 0,0025 dan 0,00125 s. Perbedaan maksimum antara langkah terbesar dan terkecil kurang dari 0,000001 m pada posisi relatif, 0,000001 s pada waktu dan 0,000001 J pada energi. Ini uji konsistensi untuk sampel tertentu. Skenario tabrakan di batas diskontinu dan kalibrasi fisika lapangan memerlukan pengujian tersendiri.

Di Priok, proyeksi pusat drone dalam 300 frame pada 1920 × 1080 menghasilkan 194 koordinat horizontal berbeda, sebelumnya 66. Lompatan terbesar satu piksel keluaran. Sesudah 30 frame pemanasan keseluruhan, median 7,79 ms, p95 9,71 ms dan p99 10,61 ms. Satu dari 798 frame melewati 16,67 ms. Empat lokasi selain Priok berakhir saat drone datar menabrak rintangan. Pengukuran menggunakan mixer dan layar virtual, tanpa waktu monitor fisik, profil tersimpan atau flip. F9 memakai interval antar-flip aplikasi ketika berjalan.

Uji pemain yang masih diperlukan meliputi keterbacaan instruksi, variasi strategi, pengenalan tempat tanpa label, kenyamanan gerak di monitor asli dan keseimbangan peringatan audio saat badai.
