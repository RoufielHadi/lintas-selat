# Lintas Selat 9.0 — audit dan ekspansi Asia

Pilih Main, pilih Easy, Medium atau Hard, lalu tekan Tab di peta. Tombol wilayah juga dapat diklik. Nomor 1–12 mempertahankan progres Indonesia. Nomor 13–18 terbuka berurutan mulai Singapura, terpisah untuk tiap tingkat. Ada 54 level dengan 173 pengiriman jika setiap rute ditempuh sekali.

![Indonesia](../bukti/gambar/atlas_id.png)
![Asia](../bukti/gambar/atlas_asia.png)

| Pelabuhan | Negara | Tantangan permainan |
|---|---|---|
| [13 Singapura](../bukti/gambar/asia13.png) | Singapura | Burung di lintasan menuju kapal |
| [14 Laem Chabang](../bukti/gambar/asia14.png) | Thailand | Melewati tiang saat gerimis |
| [15 Da Nang](../bukti/gambar/asia15.png) | Vietnam | Kabel dan kapal konvoi pada malam hari |
| [16 Manila](../bukti/gambar/asia16.png) | Filipina | Burung dan tiang di tengah badai |
| [17 Busan](../bukti/gambar/asia17.png) | Korea Selatan | Berganti ketinggian antara kabel dan tiang |
| [18 Yokohama](../bukti/gambar/asia18.png) | Jepang | Konvoi bermanuver di tengah badai malam |

Data garis pantai berasal dari [Natural Earth Land 1:50m](https://www.naturalearthdata.com/downloads/50m-physical-vectors/50m-land/) yang tersedia dalam [domain publik](https://www.naturalearthdata.com/about/terms-of-use/). Dua raster disimpan lokal dengan proyeksi equirektangular. Penanda diletakkan di sekitar pelabuhan dan sebagian digeser untuk keterbacaan. Garis penghubung menunjukkan urutan level. Relief, bangunan, cuaca dan angin adalah ilustrasi untuk permainan. Jangan gunakan peta untuk navigasi.

## Temuan prioritas

1. **Risiko rute dan risiko pendaratan.** Pada kiriman pertama Easy di setiap lokasi Asia, gunakan Nuri tanpa peningkatan, Economy, benih 41, alat bawaan, 9 m/s, tinggi 16 m dan RK4 dengan langkah 0,05 s. Perbarui pada 20 Hz tanpa memberi perintah manuver. Tunggu waktu rekomendasi sebelum menekan Spasi. Keenam drone menabrak sebelum detik 1,8 meskipun lima prakiraan memberi 32/32 keberhasilan dalam model angin. [Catatan percobaan](../bukti/data/asia_datar90.csv). Komputer sudah menyebut asumsi terbang datar. Pisahkan status izin lintasan dari peluang kontak. Tampilkan rintangan pertama dan perkiraan waktu ke sana di sebelah rekomendasi alat.
2. **Gameplay dan aksesibilitas.** Pilot yang menyesuaikan ketinggian dan waktu lepas menuntaskan semua kiriman Asia. Pilot memakai data posisi dan langkah waktu tetap. Keberhasilan itu belum mengukur beban pemain baru. Ukur berapa kali pemain mengulang sebelum lolos dan waktu respons nyata. Sediakan latihan pendek sebelum hambatan pertama. Pertahankan pilihan melewati latihan.
3. **UX.** Klik Opsi lama tidak melalui penangan pengaturan utama. Tombol peta sekarang berbagi batas gambar dan input. Esc di komputer Akademi kembali satu tingkat. Beberapa latihan masih membutuhkan keyboard. Tampilkan tombol naik, turun, alat dan winch untuk pemain mouse.
4. **Grafik dan animasi.** Siluet enam lokasi, roda ria, lampu jembatan dan crane memberi ciri visual. Latar masih memakai pola berulang. Ombak belum sepenuhnya mengikuti gerak lambung. Kaitkan percikan dengan kecepatan relatif dan tambah petunjuk kedalaman jalur konvoi. Gunakan bentuk berbeda untuk marker terkunci dan selesai agar warna tidak menjadi satu-satunya petunjuk.
5. **Audio.** Musik bawaan berdurasi empat detik dan diputar ulang. Efek latar dibagi dalam tiga kelompok pelabuhan. Gunakan variasi suara pada jarak berbeda, transisi cuaca, dan jeda singkat saat peringatan berbunyi. Audio diperiksa melalui mixer virtual, tanpa penilaian dengar manusia.
6. **Numerik dan kinerja.** Saat membuka komputer, evaluasi lama menghitung tiga prediksi tambahan pada h = 0,08 s untuk pembanding. Kini pembanding dihitung ketika diminta. Jumlah panggilan estimasi turun dari tujuh ke empat. Pada enam pembukaan awal Easy waktu lokal turun dari 0,47–0,69 s ke 0,22–0,32 s. Pengukuran ini indikatif karena proses lain juga berjalan. Perhitungan masih sinkron. Pertimbangkan pembagian kerja Monte Carlo per bingkai dan penghentian sampel lama ketika konfigurasi berubah. Ulangi dengan beberapa benih serta galat sensor sebelum menarik kesimpulan fisik.

## Bukti

- [Log tes](../bukti/data/pengujian.txt) dari python uji.py mencakup dua uji peta baru. Delapan tes terkait peta, komputer dan akademi juga diulang setelah optimasi.
- [Kampanye Asia](../bukti/data/asia90.csv) mencakup 56 pengiriman pada tiga tingkat. [Lima kontrak](../bukti/data/kontrak_asia90.csv) diuji melalui python uji_kontrak.py --asia dengan 90 kombinasi dan 280 pengiriman berhasil. Medical memakai winch.
- EXE diuji dengan --check-asia, --smoke-test dan --check-profile. Pengujian ini memeriksa pembukaan dan alur utama. Uji pengalaman pemain tetap diperlukan.
