# Audio Lintas Selat 13.0

Operasi memakai panning rotor dan isyarat kait, pengereman serta kontak. Ombak menguat dan melemah mengikuti waktu. Bunyi rantai, burung dan air bergantian tiap 5–8 detik. Saat kecepatan berlebih atau terjadi pantulan, volume musik turun selama 550 ms.

Gim memakai derau ombak tersaring 12 detik saat ocean.wav tidak tersedia. Kanal motor bergeser mengikuti posisi horizontal dan bergetar saat rotor rusak. Volume laut mengikuti angin dan cuaca. Musik panjang opsional tidak disertakan.

Mixer stereo mengatur volume efek, lingkungan, musik dan master. Efek bawaan dibuat dalam kode, termasuk rotor berbeban, servo, kait, benturan, air, peringatan, hujan, guntur dan klakson. Rekaman suasana pelabuhan eksternal tidak disertakan. Jika memiliki rekaman sendiri, simpan sebagai ocean.wav untuk loop latar.

Simpan WAV di folder ini sebelum membuka game. Versi Python dan dist/LintasSelat.exe membaca assets/sound dari folder proyek. EXE juga mengenali dist/assets/sound dan memprioritaskan berkas di sana. Tanpa WAV, game memakai audio bawaan. Untuk musik sendiri, letakkan tema.wav di folder ini. Tanpa berkas itu, musik bawaan tetap aktif.

Rekaman Sound 44 detik dapat memakai nama asli music-44s-030d585caebd.wav atau selat.wav. Rekaman itu belum disertakan. Pygame memotong audio di memori menurut batas waktu rancangan di bawah. Batas tersebut belum diperiksa dengan mendengarkan rekaman asli.

| Detik | WAV satuan | Pemicu |
|---|---|---|
| 0–2 | deck.wav | Kontak kapal |
| 2–4 | water.wav | Jatuh ke laut |
| 4–6 | crash.wav | Kecelakaan drone |
| 6–8 | canopy.wav | Parasut membuka |
| 8–10 | load.wav | Memuat peti |
| 10–12 | drop.wav | Pelepasan |
| 12–13 | click.wav | Pergantian menu |
| 13–14 | hit.wav | Berhasil |
| 14–15 | miss.wav | Gagal |
| 15–17 | win.wav | Menang |
| 17–22 | motor.wav | Rotor saat terbang |
| 22–26 | winch.wav | Kabel turun |
| 26–32 | ocean.wav | Suasana laut |
| 32–37 | rain.wav | Gerimis |
| 37–44 | storm.wav | Badai |

WAV satuan didahulukan dalam setiap folder. Rekaman lama foley.wav berdurasi 8 detik tetap didukung untuk empat efek pertama. Batas ukuran 10 MB per berkas. Gunakan WAV PCM. Jalankan python uji.py untuk memeriksa pemotongan rekaman uji dan pemicu efek.
## Detail interaksi

Rekaman detail.wav atau music-14s-e94627ae39b0.wav memiliki rancangan 14 detik. File asli belum tersedia secara lokal dan bagian akhir belum dapat diverifikasi. Masing-masing nama berikut juga bisa digunakan sebagai WAV satuan. Tanpa berkas, pemicu memakai ulang efek klik, muat atau gagal yang tersedia di game.

| Detik | Nama | Momen |
|---|---|---|
| 0–0.6 | selector.wav | Pindah pilihan |
| 0.6–1.4 | manifest.wav | Pilih peti |
| 1.4–2.3 | rig.wav | Pilih alat |
| 2.3–3.3 | target.wav | Ganti kapal |
| 3.3–4 | denied.wav | Tindakan ditolak |
| 4–5.5 | service.wav | Servis baterai |
| 5.5–6.5 | ready.wav | Peti terkunci |
| 6.5–8 | launch.wav | Lepas landas |
| 8–8.6 | aim.wav | Prediksi masuk zona |
| 8.6–9.6 | low.wav | Daya di bawah 24 |
| 9.6–10.5 | bump.wav | Benturan ringan |
| 10.5–12 | returning.wav | Pulang |
| 12–13 | dock.wav | Tiba di dermaga |
| 13–14 | chart.wav | Buka atau tutup grafik |

Isyarat bidik hanya sekali per penerbangan ketika bantuan aktif dan auto lepas mati. Prediksi mempertimbangkan jarak dua sumbu, daya winch, energi kontak, jalur dan kapal tujuan. Jeda dan mute membisukan efek.

Versi 9.0 menambahkan bunyi radio saat siap, gesekan gulungan kabel dan buih ketika kapal mendekat. Musik merendah saat daya kritis. Efek memakai sintesis lokal. Tidak ada rekaman radio manusia atau musik baru yang disertakan.

Beban motor mengatur perpaduan dua laju putar dari sampel yang sama. Pesan operator tampil sebagai teks dengan isyarat bunyi. Tidak ada rekaman suara operator.
