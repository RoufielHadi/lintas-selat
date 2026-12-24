# Lintas Selat 4.0 — Rute Nusantara

Panduan eksperimen dan permainan versi 4.0. Pertanyaan permainan yang diuji adalah apakah perubahan angin, gerak kapal, jenis muatan dan rintangan masih memberi pemain waktu untuk melepaskan paket ke dek.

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

Drone membawa satu peti per penerbangan. Obat, air, suku cadang, makanan, elektronik, dokumen dan kit SAR memiliki massa 0,8, 1,2, 1,0, 0,9, 0,75, 0,65 dan 1,15 kg. Kenali peti dari simbolnya. Tekan C sebelum terbang untuk mengganti alat. Pada level konvoi (4, 7 dan 12) T memilih nama kapal tujuan. Periksa label di atas kapal dan nama di telemetri. Kapal pendamping merupakan penanda visual. Perhitungan tumbukan memakai kapal pesanan.

| Alat | Model | Konsekuensi |
|---|---|---|
| Jatuh bebas | Hambatan linear dengan k = 0,2/m | Durasi pendek, risiko benturan |
| Parasut | Kanopi mengembang dari 0,32 hingga 0,80 s | Energi turun, pengaruh angin meningkat |
| Winch | Turun 4,5 m/s sambil menyelaraskan laju | Menggunakan dua unit daya per detik penurunan |

Percepatan angin mengikuti model hambatan per sumbu. Pilot memperoleh prediksi RK4 dengan langkah 0,08 s atau 0,04 s setelah peningkatan navigasi. Tab menampilkan Euler dan RK4 pada 0,05 s. Kontak menggunakan RK4 0,005 s dan 22 iterasi biseksi di dalam langkah kontak. Permukaan dua dimensi terdiri dari laut, dek miring, kabin dan kontainer. Kemiringan dan tinggi sasaran diproyeksikan ke tampilan samping. Perhitungan energi mendekati kecepatan relatif memakai gerak pusat dek. Satuan daya merupakan anggaran permainan. Angka kerusakan tidak cocok untuk menetapkan prosedur operasi drone nyata.

## Aturan dan progres

Paket rapuh (obat, elektronik, level 3 dan 12) rusak mulai 89 kali massa dalam joule. Untuk lainnya batasnya 235 kali massa. Status tergores dimulai pada 66% batas. Zona target ±1,5 m atau ±1,2 m di level 10. Batas pelepasan 10 detik, 8,6 detik di level 2 dan 9 detik untuk makanan di level lain. Waktu melambat mendekati target. Pilot otomatis hanya mengatur pelepasan. Pemain tetap harus memilih muatan dan menghindari rintangan.

Skor dasar 100 − round(50|d|/1,5) ditambah 10(n−1) untuk keberhasilan beruntun ke-n. Bonus presisi 10 poin untuk paket utuh pada |d| < 0,25 m. Goresan mengurangi 15 poin. Bantuan lintasan atau minimal memberi 10 atau 20 poin tambahan bila pelepasan otomatis mati. Satu bintang diperoleh saat selesai, dua jika gagal paling banyak sekali, tiga jika tanpa gagal dan rata-rata skor pada penyelesaian minimal 85. Koin per level adalah 10 kali bintang ditambah 5 kali indeks kesulitan (1–3).

Buka bengkel di peta dengan B. Setiap peningkatan permanen berharga 30 koin. Y menampilkan tujuh pencapaian. E memulai Endless dengan rangkaian level, skor kumulatif dan rekor putaran. N mengubah posisi rintangan secara deterministik. Profil versi 4 ada di pilot4.json dan bintang di campaign.json. Hanya hasil kiriman yang selesai disimpan. R mengulang level dan menghapus checkpoint setelah konfirmasi.

Daya berkurang selama penerbangan. Di dermaga B menjalankan servis selama 1,6 detik. Jika baterai di bawah 48 unit, isi ulang sebelum memuat. Kembali otomatis menggunakan enam unit. Pulang manual dapat menambah 25 poin jika berhasil melintasi tiang dan mendarat. Lihat [laporan bagian 12–14](laporan.md) untuk pengujian kontrol, integrasi daya dan regresi.

## Cakupan uji

Untuk setiap 117 kiriman, uji posisi membandingkan lintasan pilot 30 Hz berkecepatan 9 m/s dengan 99 seed. Ada 11.583 pasangan kiriman dan seed. Sebelum gerbang pelepasan, gerak pilot sama untuk pasangan tingkat dan urutan rintangan yang sama. Tes menggunakan kembali lintasan itu dan memeriksa jarak untuk setiap posisi bahaya. Uji penerbangan lengkap dilakukan terpisah pada seed 41 melalui dua skenario kendali. Keberhasilan pilot uji tidak mengukur tingkat keberhasilan pemain manusia.

## Bukti

[Demo](../bukti/gambar/nusantara.gif) · [Tumbukan](../bukti/gambar/jatuh.png) · [Percikan](../bukti/gambar/percikan0.png) · [Pengambilan peti](../bukti/gambar/kontak4.png) · [Pulang](../bukti/gambar/pulang4.png) · [Bengkel](../bukti/gambar/bengkel.png)
