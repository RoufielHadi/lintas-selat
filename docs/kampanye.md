# Kampanye Pengiriman

Untuk sepuluh bab baru, buka [panduan Ekspedisi 15.0](ekspedisi15.md). Bagian berikut mendokumentasikan aturan dan pengukuran 13.0.

Panduan eksperimen dan permainan versi 13.0. Pertanyaan permainan yang diuji adalah apakah perubahan angin, gerak kapal, jenis muatan dan rintangan masih memberi pemain waktu untuk melepaskan paket ke dek.

## Latihan dan pilihan rute

Tekan T di menu utama untuk latihan. Peti, baterai, skor dan kemajuan disimpan terpisah selama latihan. Kampanye memiliki 90 level di luar latihan. U menukar urutan dua pesanan pertama konvoi ketika kontrak belum terkunci. Di Priok, pengiriman kedua memberi bonus untuk melewati kapal tunda setelah 2,85 s atau pada ketinggian minimal 19 m.

## Lokasi dan tantangan

Nama pelabuhan merujuk pada [Pelindo Tanjung Priok](https://pelindo.co.id/index.php/port/pelabuhan-tanjung-priok) dan [daftar cabang Pelindo dalam laporan tahunan 2024](https://pelindo.co.id/download/id-laporan-tahunan-tahun-2024#page=840). Gambar, rute kapal, jarak, cuaca dan rintangan adalah rancangan fiktif untuk permainan. Tanjung Priok dipilih sebagai latihan di air tenang. Skenario badai tidak dimaksudkan sebagai panduan penerbangan.

| Level | Pelabuhan | Kondisi dasar | Jalur pertama Easy | Peti Easy / Medium / Hard |
|---|---|---|---|---|
| 01 | Tanjung Priok | Cerah | Latihan waktu lepas | 2 / 2 / 3 |
| 02 | Benoa | Cerah | Burung | 2 / 2 / 3 |
| 03 | Belawan | Gerimis | Crane | 2 / 2 / 3 |
| 04 | Makassar | Cerah | Kabel | 3 / 3 / 4 |
| 05 | Labuan Bajo | Gerimis | Burung, kapal mendekat | 3 / 3 / 4 |
| 06 | Balikpapan | Cerah | Tiang, senja | 3 / 3 / 4 |
| 07 | Bitung | Gerimis | Kabel lalu drone | 3 / 3 / 4 |
| 08 | Sorong | Badai | Burung, dek bergelombang | 3 / 3 / 4 |
| 09 | Ambon | Gerimis | Crane lalu kabel | 3 / 3 / 4 |
| 10 | Jayapura | Badai | Drone lalu tiang | 4 / 4 / 4 |
| 11 | Kupang | Gerimis | Kabel lalu tiang | 4 / 4 / 4 |
| 12 | Tanjung Perak | Badai | Burung lalu kabel | 4 / 4 / 4 |

Urutan dua rintangan dibalik pada kiriman genap. Medium menambah burung di latihan pertama. Hard memasangkan rintangan pada setiap lintasan dan menaikkan satu tingkat cuaca di Belawan, Balikpapan, Ambon dan Kupang. Kecepatan dan arah kapal bervariasi per lokasi. Gerimis dan badai memberi amplitudo gelombang 0,4 dan 0,88 m serta tambahan angin sinusoidal.

![Ambon pada Hard](../bukti/gambar/kota8.png)

## Muatan dan metode

Drone membawa satu peti per penerbangan. Obat, air, suku cadang, makanan, elektronik, dokumen dan kit SAR memiliki massa 0,8, 1,2, 1,0, 0,9, 0,75, 0,65 dan 1,15 kg. Kenali peti dari simbolnya. Tekan C sebelum terbang untuk mengganti alat. Pada level konvoi (4, 7 dan 12) T memilih nama kapal tujuan. Periksa label di atas kapal dan nama di telemetri. Kedua kapal memiliki permukaan kontak. Mendarat di kapal yang tidak sesuai pesanan membuat pengiriman gagal.

| Alat | Model | Konsekuensi |
|---|---|---|
| Jatuh bebas | Hambatan linear dengan k = 0,2/m | Durasi pendek, risiko benturan |
| Parasut | Kanopi mengembang dari 0,32 hingga 0,80 s | Energi turun, pengaruh angin meningkat |
| Winch | Kabel terulur 4,5 m/s, peti berayun pada dua sumbu | Menggunakan dua unit daya per detik penurunan |

Percepatan angin mengikuti model hambatan per sumbu. Pilot memperoleh prediksi RK4 dengan langkah 0,08 s atau 0,04 s setelah peningkatan navigasi. Tab menampilkan Euler dan RK4 pada 0,05 s. Kontak menggunakan RK4 0,005 s dan 22 iterasi biseksi di dalam langkah kontak. Kapal Aruna dan Bima memiliki laju, fase gelombang dan posisi melintang berbeda. T memindahkan jalur target secara otomatis. Lebar dek 4,4 m dan jarak antarjalur 6 m. Posisi paket menentukan kontak dengan laut, dek, kabin atau kontainer. Energi memakai tiga komponen kecepatan relatif. Winch memakai dua sudut bandul dengan panjang berubah. Kerusakan akibat benturan bergantung pada massa dan laju. Pada rangka 50%, percepatan horizontal berkurang 22,5%, percepatan vertikal berkurang 20% dan daya untuk gerak yang sama naik 15%. Tekan B di dermaga untuk servis.

![Winch di jalur Bima](../bukti/gambar/konvoi41.png)

Satuan daya merupakan anggaran permainan. Angka kerusakan tidak cocok untuk menetapkan prosedur operasi drone nyata.

## Kontrak dan karier

Di dermaga, V membuka Flight Computer. Pemain memilih kontrak sebelum lepas landas pertama. Economy memberi 100 koin. Express memperpendek tenggat 0,5 s untuk 175 koin. Medical membatasi energi hingga 70 J/kg untuk 250 koin. Storm menggunakan cuaca badai untuk 300 koin. Precision memperkecil radius menjadi 0,90 m untuk 350 koin. Imbalan diberikan setelah level selesai.

Pangkat Cadet berubah menjadi Junior Pilot, Cargo Pilot, Senior Pilot dan Maritime Specialist setelah 10, 30, 60 dan 100 pengiriman sukses. Master of Nusantara diperoleh sesudah menuntaskan 36 level Indonesia. Profil 4.x tetap terbaca. Penghitung kiriman baru dimulai dari nol bila data lama tidak memuat jumlah tersebut.

Di dermaga tekan **V**, kemudian **G** untuk membuka lab. Tekan **M** untuk memilih Euler atau RK4 dan **H** untuk mengubah langkah. G kembali ke komputer dan Enter menerapkan pilihan. Dengan bantuan lengkap, tekan Tab saat terbang. Penanda emas menunjukkan prediksi yang dipilih. Lintasan bantuan dan perhitungan kontak tetap terpisah. Medali memberi 15 poin untuk kiriman manual yang berhasil dengan langkah terbesar yang memenuhi toleransi dan anggaran evaluasi. Uji ulang bila manuver mengubah kondisi pelepasan.

## Aturan dan progres

Paket rapuh (obat, elektronik, level 3 dan 12) rusak mulai 89 kali massa dalam joule. Untuk lainnya batasnya 235 kali massa. Status tergores dimulai pada 66% batas. Zona target ±1,5 m atau ±1,2 m di level 10. Batas pelepasan 10 detik, 8,6 detik di level 2 dan 9 detik untuk makanan di level lain. Waktu melambat mendekati target. Pilot otomatis hanya mengatur pelepasan. Pemain tetap harus memilih muatan dan menghindari rintangan.

Untuk jarak dua sumbu d dan radius R, skor dasar 100 − round(50d/R) ditambah 10(n−1) untuk keberhasilan beruntun ke-n. Bonus presisi 10 poin untuk paket utuh pada |d| < 0,25 m. Goresan mengurangi 15 poin. Bantuan lintasan atau minimal memberi 10 atau 20 poin tambahan bila pelepasan otomatis mati. Satu bintang diperoleh saat selesai, dua jika gagal paling banyak sekali, tiga jika tanpa gagal dan rata-rata skor pada penyelesaian minimal 85. Imbalan mengikuti kontrak. Bonus dihitung sebelum pemberian bintang.

Buka bengkel di peta dengan B. Harga baterai 150, motor 200, stabilizer 250, navigasi 300, pengait 175, parasut 225 dan rangka 275 koin. Y menampilkan tujuh pencapaian. E memulai Survival dengan rangkaian level, skor kumulatif dan rekor putaran. N mengubah posisi rintangan secara deterministik. Profil pilot ada di pilot4.json dan bintang di campaign.json. Hanya hasil kiriman yang selesai disimpan. R mengulang level dan menghapus checkpoint setelah konfirmasi.

Daya berkurang selama penerbangan. Di dermaga B menjalankan servis selama 1,6 detik. Jika baterai di bawah 48 unit (55 untuk winch, 60 di Ambon), isi ulang sebelum memuat. Kembali otomatis menggunakan enam unit. Pulang manual dapat menambah 25 poin jika berhasil melintasi tiang dan mendarat. Lihat [laporan bagian 3 dan 4](laporan.md) untuk pengujian kontrol, integrasi daya dan regresi.

Sesudah misi, V menampilkan lintasan atau alasan gagal sebelum pelepasan. P menjeda, panah menggeser waktu dan mengubah laju. L mengulang bagian akhir penerbangan tanpa mengubah progres. Kesalahan kapal memicu petunjuk T. Grafik Tab memeriksa sasaran, radius dua sumbu, permukaan, energi dan daya.

- **D di peta** membuka tantangan berdasarkan tanggal lokal dan tingkat. Rekor disimpan terpisah dari bintang kampanye.
- **E di peta** membuka Survival dengan tiga servis. Dua kiriman sempurna beruntun memberi satu servis tambahan, begitu juga saat pindah pelabuhan. Maksimum empat servis. Jika daya tidak cukup untuk memuat kiriman berikutnya dan servis habis, putaran berakhir.
- **Q di Labuan Bajo** memindai sekoci saat drone berada pada jarak 9–35 m dari dermaga. Antar kit SAR untuk bonus 30 poin.
- **Konvoi** bermanuver di Bitung dan Tanjung Perak setelah tiga detik. Pilih lajur pesanan dengan T. Final memberi tambahan 20 poin untuk kiriman tanpa benturan.
- **Express** menggeser dek 3 m mendekat dan mengurangi tenggat 0,5 s. Bonus 25 jika waktu terbang hingga lepas ditambah servis tidak melebihi 6,6 s per kiriman secara kumulatif. **Medical** dan Benoa memberi bonus 20 bila peti utuh atau sempurna tiba dalam 10 detik. **Precision** menggerakkan sasaran, dengan bonus 30 untuk radius 0,15 m dan 10 untuk radius 0,45 m di luar pusat.
- Kombo sempurna menambah 15 poin per mata rantai sejak kiriman kedua. Total karier mencakup pengulangan. Penghitung unik mencatat nomor kiriman kampanye yang berhasil sejak versi 9.0.

Saat pulang manual, keluar ke peta tetap memotong biaya perjalanan penuh (maksimal 9 unit) dan mempertahankan kerusakan yang sudah terjadi.

## Cakupan uji

Untuk setiap 117 kiriman, uji posisi membandingkan lintasan pilot 30 Hz berkecepatan 9 m/s dengan 99 seed. Ada 11.583 pasangan kiriman dan seed. Sebelum gerbang pelepasan, gerak pilot sama untuk pasangan tingkat dan urutan rintangan yang sama. Tes menggunakan kembali lintasan itu dan memeriksa jarak untuk setiap posisi bahaya. Uji penerbangan lengkap dilakukan terpisah pada seed 41 melalui dua skenario kendali. Keberhasilan pilot uji tidak mengukur tingkat keberhasilan pemain manusia.

## Bukti

[Demo](../bukti/gambar/nusantara.gif) · [Tumbukan](../bukti/gambar/jatuh.png) · [Percikan](../bukti/gambar/percikan0.png) · [Pengambilan peti](../bukti/gambar/kontak4.png) · [Pulang](../bukti/gambar/pulang4.png) · [Bengkel](../bukti/gambar/bengkel.png)

## Titipan dan bintang

Tekan **F** saat siap di dermaga untuk mengambil atau membatalkan titipan yang tersedia. Kiriman yang memenuhi syarat memberi **35 poin tambahan**. Bintang pada hasil menunjukkan mutu kiriman itu. Untuk mencoba lagi, periksa posisi kontak di Replay sebelum mengubah laju atau alat.

| Titipan | Sasaran |
| --- | --- |
| Presisi | Mendarat dalam radius 0,30 m |
| Rapuh | Menjaga energi benturan di bawah 20 J |
| Mesin | Memakai winch dan tiba dalam 12 detik |
| Konvoi | Mendarat dalam radius 0,40 m di kapal pesanan |
| Badai | Menghindari tabrakan dan mendarat dalam radius 0,60 m |
| SAR | Memindai sekoci dengan Q dan memakai winch |
| Obat | Tiba dalam 10 detik dengan mutu Utuh atau Sempurna |

## Armada dan kontrak Ports of the World

| Drone | Daya awal | Percepatan vertikal relatif |
| --- | --- | --- |
| Nuri | 100 | 100% |
| Walet | 92 | 122% |
| Elang | 115 | 84% |

H di peta memilih drone untuk misi baru. Peningkatan baterai memberi 25 unit. Harian dan Survival memakai Nuri. Reputasi adalah jumlah bintang terbaik dari 90 level, maksimum 270. Hadiah harian tambahan 45 poin berganti antara presisi 0,50 m, paket utuh tanpa tabrakan dan energi di bawah 20 J sesuai tanggal, pelabuhan dan urutan kiriman.

Kirim manual untuk mengejar bonus akhir. Level 6 memberi 40 poin bila semua kiriman berhasil tanpa kegagalan dan daya tersisa ≥15 unit. Pada level 12, kiriman terakhir dengan radius ≤0,50 m tanpa tabrakan memberi 50 poin. Titipan aktif di level 6 menurunkan kesehatan motor kiri menjadi 72% setelah 23 m. Angka ini parameter permainan.

Mematikan bantuan setelah terbang tidak menghapus riwayat bantuan. Pelepasan otomatis meniadakan bonus kendali manual, medali numerik serta bonus final dan harian khusus. Saat keluar di tengah penerbangan, satu upaya dan daya pulang hingga 6 unit dibebankan. Berkas simpan diperbarui saat mulai, setiap detik simulasi, saat pelepasan dan saat hasil diterima.

## Rute internasional dan kantor

Tab maju satu wilayah, Page Up mundur. Setiap wilayah terbuka dari pelabuhan pertama per tingkat. Nama dan garis pantai mengacu ke lokasi nyata. Urutan, cuaca dan rintangan dibuat untuk permainan.

| Peta | Rute |
|---|---|
| Asia | Singapura, Laem Chabang, Da Nang, Manila, Busan, Yokohama |
| Eropa | Lisboa, Rotterdam, Helsinki |
| Amerika | New York, Balboa, Santos |
| Afrika | Tanger Med, Dakar, Cape Town |
| Australia | Fremantle, Darwin, Sydney |

L membuka kantor. Cabang seharga 250 koin memberi 20 koin ditambah satu per 10 unit baterai tersisa dan 10 bila tanpa kesalahan. Walet seharga 180 dan Elang 240 memberi tambahan 15 saat dipakai setelah dibeli. Potongan sebesar 5 per servis dan 10 per kesalahan. Saldo hadiah paling sedikit nol.

![Kantor](../bukti/gambar/kantor10.png)

## Misi prioritas dan servis

**N di dermaga** memilih urutan standar, obat dahulu atau elektronik dahulu sebelum misi reguler dimulai. Dua pilihan prioritas membawa hembusan tambahan pada detik 2–8. Tuntaskan tanpa kesalahan untuk bonus 55–80 koin. Perhatikan suhu motor saat mengejar waktu.

**G di dermaga** mengisi sampai 80% dalam 0,8 detik dengan biaya 2 koin dari imbalan. **B** mengisi penuh dan memperbaiki rotor dalam 1,6 detik dengan biaya 5 koin. Saat terbang, **H** mengatur petunjuk. Gunakan radar untuk mengantisipasi rintangan dan **Tab** untuk melihat instrumen.
