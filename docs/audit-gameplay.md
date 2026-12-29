# Hasil pengujian Ports of the World 13.0

[142 tes](../bukti/data/pengujian.txt) dan tujuh pemeriksaan EXE Windows mencakup profil, peta, operasi, pembukaan kampanye, servis cepat dan pelepasan asinkron.

| Percobaan | Hasil | Cakupan |
|---|---|---|
| [Prioritas](../bukti/data/prioritas130.csv) | 180 kemenangan, 578 peti diterima | 30 lokasi × 3 tingkat × 2 urutan |
| [Kamera](../bukti/data/rilis130.csv) | 0 piksel pada 36 pelepasan | Tiga alat di Priok, lonjakan winch model lama 60,23 px |
| [Kontur](../bukti/data/kontur130.csv) | 0 tumpang tindih dari 2.124 pose aman | Dua jalur, tiga kemiringan, enam waktu per rintangan di Easy |
| [Alur interaktif](../bukti/data/interaktif130.csv) | 30 peti pertama diterima | Servis, terbang, lepas, gambar dan mixer virtual pada Easy |
| [Operasi](../bukti/data/frekuensi120.csv) | 360 selesai | 20, 30, 60 dan 120 Hz |
| [Sensor](../bukti/data/sensor130.csv) | Galat laju rata-rata 0,174 → 0,093 m/s | GPS sintetis dibanding Kalman adaptif pada 30 rute |
| [Strategi](../bukti/data/strategi130.csv) | 104 pilihan dari 120 | Empat tujuan pada 30 rute |

Waktu tombol mengukur pengajuan pekerjaan ke latar belakang. Dalam uji terpisah, sisa waktu dari kembalinya fungsi pilot sampai gambar pelepasan di permukaan virtual memiliki median 20,76 ms dan maksimum 43,31 ms. Ini mencakup sisa antrean kerja, menggambar dan memperbarui audio. Angka tersebut bergantung pada mesin dan tidak mengukur latensi layar fisik. Kontur diperiksa pada beberapa pose tanpa menyapu semua kemungkinan gerak. Galeri menggambarkan ciri visual lokasi dengan skala artistik. Audio diuji lewat mixer virtual.

[Kontrak global](../bukti/data/kontrak_global100.csv) mencatat 450 kemenangan dan 1.445 penerimaan pada 20 Hz, benih 41. [Navigasi](../bukti/data/navigasi100.csv) memeriksa kiriman pertama Easy. Terdapat konflik pada 29 rencana awal dan 26 kandidat bebas konflik dari 30 pencarian. Di Ambon, Kupang, Busan dan Cape Town, kisi awal tidak menemukan pilihan datar. Gunakan kendali ketinggian atau ubah setelan. Belum ada pengukuran tingkat kesulitan dengan pemain manusia.

## Acuan gambar

[Galeri 30 panorama](../bukti/gambar/pelabuhan13.png) memakai gambar piksel yang dibuat lewat kode. Beberapa acuan untuk bentuk terminal, profil pesisir, jembatan dan bangunan dapat dilihat di [Tanjung Priok](https://www.npct1.co.id/npct1-achieves-unprecedented-performance-milestone-at-tanjung-priok-port-with-athens-glory-1741661209), [Labuan Bajo](https://www.indonesia.travel/uk/en/travel-ideas/marine/enjoy-a-serene-sunset-in-labuan-bajo-at-these-5-spots), [Makassar](https://www.indonesia.travel/us/en/destination/sulawesi/south-sulawesi/makassar---pinisi-schooner), [Da Nang](https://vietnam.travel/things-to-do/must-visit-places-in-da-nang/), [Lisboa](https://www.visitlisboa.com/pt-pt/locais/ponte-25-de-abril), [Yokohama](https://www.yokohamajapan.com/en/article/what-to-do/), [Cape Town](https://www.waterfront.co.za/eat-and-drink/with-a-view), [Sydney](https://www.sydney.com/destinations/sydney/sydney-city/city-centre/destination-information/sydney).
