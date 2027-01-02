# Audit struktur 17.0 dan batas migrasi

game.py menjalankan aplikasi Pygame. voyage menyusun kampanye 12 + 6 + 12 lokasi. Identitas profil bergantung pada indeks sehingga urutan harus tetap. Atlas regional memakai Natural Earth, sementara panorama.hills menginterpolasi sembilan sampel ilustratif. Koordinat kota belum cukup untuk penerbangan dekat dermaga.

model memisahkan x' = v, v' = k(w-v) atau k(w-v)|w-v| dari gerak vertikal. Euler, Heun, Midpoint dan RK4 mengintegrasikan horizontal. Biseksi mencari waktu kontak, interpolasi linier mengikuti kapal. delivery dan gameplay memakai hasil simulasi. practicum, experiment, lecture dan notebook menangani materi, eksperimen, presentasi dan arsip. Rujuk [metode](../docs/metode.md), [lab](../docs/laboratorium17.md) dan [laporan](../docs/laporan.md). Pertahankan Python untuk seluruh topik dan profil. Bandingkan integrator dalam kasus satu dimensi dahulu sebelum mengaktifkan gaya tiga dimensi.

## Implementasi Godot

main.gd menangani transisi, kontak, progres, alat dan kamera. console.gd menggambar HUD serta menu pada kanvas 1280 × 720. campaign.py membaca Mission, CHAPTERS dan TITLES lalu menulis campaign.json. landscape.gd membangun satu mesh lokasi aktif dan MultiMesh. fleet.gd menyusun model prosedural. flight.gd menjalankan solver tanpa rendering, sedangkan lab.gd menambahkan RKF45 dan eksperimen. Profil Godot memakai user://ekspedisi.cfg. Checkpoint disimpan per kesulitan dan pelabuhan. Pengaturan tombol serta preset berada di pilihan.cfg.

## Catatan sebelum migrasi

Proyek Godot terpisah membaca medan lokal. Pisahkan langkah SI dari kamera, lalu uji kontak kapal sebelum memigrasikan operasi, arsip dan progres. Jangan tulis ke profil 17.0.

Inventaris statis mencakup 246 berkas bukti yang dihitung, tanpa memvalidasi isi setiap bukti. Tabel merangkum impor internal langsung dari AST.

| Berkas | Keterangan modul | Impor lokal |
|---|---|---|
| game.py | Jalankan Lintas Selat dari folder ini dengan python game.py. | horizon, lintas.art, lintas.gameplay, lintas.lab, lintas.menus, lintas.motion, lintas.runtime, lintas.voyage |
| lintas/__init__.py | Simulasi pengiriman dari drone ke kapal bergerak. |  |
| lintas/art.py | Pixel art asli. Semua lapisan dan sprite dibuat pada kanvas 640 × 360. |  |
| lintas/atlas.py | Peta pesisir pixel, enam wilayah Ports of the World. | art, controls, delivery, dispatch, expedition, express, geodata, voyage |
| lintas/bench.py | Grafik dan tabel percobaan lanjutan. | art, model |
| lintas/career.py | Progres lokal, bengkel dan kendali kampanye. | delivery, dispatch, ports, voyage |
| lintas/coast.py | Siluet lapis tengah. Semua koordinat dalam piksel kanvas. | art |
| lintas/controls.py | Satu sumber koordinat untuk gambar dan input mouse kampanye. | art |
| lintas/delivery.py | Integrasi penerbangan kampanye dalam satuan SI. | career, dispatch, ops, visual |
| lintas/dispatch.py | Kontrak, analisis sebelum terbang dan putar ulang lintasan. | art, career, controls, delivery, express, menus, navigation, ops, sunport |
| lintas/expedition.py | Sepuluh bab. Level dan kunci bintang lama tetap dipakai. | art, career, horizon |
| lintas/experiment.py | Eksperimen terkontrol untuk Teluk Pagi, tanpa status kampanye. | express, model, navigation, practicum |
| lintas/express.py | Ports of the World: akademi, armada dan instrumen pilot. | art, controls, delivery, dispatch, lesson, sunport |
| lintas/gameplay.py | Alur permainan dan kendali terbang. | career, delivery, dispatch, expedition, express, horizon, lab, lesson, menus, model, ports, runtime, view, visual, voyage |
| lintas/geodata.py | Natural Earth 1:50m Land, domain publik. Raster RGB pixel, barat ke timur. Warna relief bersifat i |  |
| lintas/harbor.py | Tampilan kampanye Nusantara, dermaga dan lintasan. | art, atlas, coast, controls, delivery, dispatch, expedition, locality, menus, ops, panorama, ports, sunport, visual, voyage, wharf |
| lintas/horizon.py | Pusat operasi dan penerbangan penyelamatan lepas pantai. | art, atlas, career, controls, expedition, harbor, motion, navigation, ports, sunport, voyage |
| lintas/lab.py | Laboratorium Teluk Pagi. Grafik memakai satuan SI dan koordinat 640 x 360. | art, bench, experiment, lecture, model, notebook |
| lintas/lecture.py | Mode presentasi. Setiap langkah membaca hasil solver dari percobaan aktif. | art |
| lintas/lesson.py | Dua penerbangan latihan dengan status terpisah dari karier. | art, delivery, model, voyage |
| lintas/locality.py | Aktivitas pelabuhan di lapisan tengah dan isyarat suara yang mengikuti perahu. | art |
| lintas/menus.py | Menu Lintas Selat. Gambar dan area klik memakai koordinat yang sama. | art, horizon, sunport, wharf |
| lintas/model.py | Gerak dua sumbu dalam SI. Pisahkan prediksi HUD dari kontak fisik. | ports |
| lintas/motion.py | Komposisi sprite di layar fisik. HUD dan panorama tetap pada grid pixel art. |  |
| lintas/navigation.py | Prakiraan terbang datar, sensor sintetis dan manuver kapal. | art, controls, delivery, dispatch, express, voyage |
| lintas/notebook.py | Arsip pengguna terpisah dari penyimpanan kampanye. | art, experiment |
| lintas/ops.py | Aturan misi khusus, tantangan integrator dan penghargaan pilot. | delivery, expedition, navigation |
| lintas/panorama.py | Pesisir piksel orisinal. Profil artistik per lokasi, bukan data elevasi. | art, atlas |
| lintas/ports.py | Mekanik regional Ports of the World. Semua parameter adalah model game. | art, delivery, expedition, ops, sunport |
| lintas/practicum.py | Percobaan pelengkap untuk laboratorium. Waktu dalam s, jarak dalam m. | delivery, model |
| lintas/runtime.py | Audio sintetis lokal dan rekor per mode, tanpa layanan eksternal. | delivery, horizon, locality, ports, voyage |
| lintas/sunport.py | Aksen dermaga, papan penunjuk dan lembar peta. | art |
| lintas/view.py | Tampilan piksel, telemetri, serta grafik perbandingan per penerbangan. | art, delivery, harbor, menus, model |
| lintas/visual.py | Pixel art untuk kampanye, pada kanvas 640 × 360. | art, atlas, career, delivery, dispatch, express, menus, motion, ports, sunport, wharf |
| lintas/voyage.py | Kampanye pelabuhan. Tiap sortie membawa satu peti dari dermaga. | career, controls, delivery, dispatch, expedition, geodata, lesson, model, navigation, ops, ports |
| lintas/wharf.py | Elemen pelabuhan dan huruf navigasi buatan sendiri. | art, ports, sunport |
| tests/test_atlas.py | Peta Asia dan progres terpisah. | lintas.voyage |
| tests/test_delivery.py | Validasi fisika baru, progres dan UI. | lintas.delivery, lintas.gameplay, lintas.model, lintas.voyage |
| tests/test_dispatch.py | Kasus v5 dapat direproduksi tanpa menyentuh profil pilot. | delivery, dispatch |
| tests/test_eight.py | Regresi antarmuka, pergerakan dan misi versi 8.0. | coast, controls, delivery, lintas.art, lintas.runtime, ops |
| tests/test_expedition.py |  | career, delivery, expedition, horizon, lintas.gameplay, model, motion, ports, voyage |
| tests/test_fleet.py | Uji geometri, respons drone dan pemilihan berkas audio. | lintas.delivery, lintas.runtime |
| tests/test_game.py | Tes model, pengendali, dan ekspor bukti dari renderer game. | lintas.gameplay, lintas.menus, lintas.model, lintas.runtime |
| tests/test_global.py | Pengujian Global Express. | express, lintas.gameplay, lintas.model, lintas.voyage, navigation |
| tests/test_horizon.py | Regresi untuk audit dan operasi Maritime Legends. | dispatch, express, horizon, lintas.gameplay, lintas.runtime, lintas.voyage |
| tests/test_lab.py |  | lintas.experiment, lintas.gameplay, lintas.lab, lintas.menus, lintas.model |
| tests/test_lab17.py |  | lecture, lintas.experiment, lintas.gameplay, lintas.lab |
| tests/test_legends.py | Uji manual terprogram, tanpa akses ke pengendali internal. | delivery, horizon, navigation |
| tests/test_nine.py | Regresi Nusantara Express. | delivery, lintas.career, lintas.express, lintas.gameplay |
| tests/test_numerik.py |  | delivery, model |
| tests/test_panorama.py | Regresi tampilan dermaga dan transisi pelepasan. | delivery, harbor, horizon, lintas.runtime, visual |
| tests/test_ports.py |  | navigation, ports |
| tests/test_seven.py | Regresi 7.0 dan eksperimen laju kabel. | delivery, lintas.ops, lintas.runtime |
| tests/test_six.py | Regresi versi 6, bukti misi khusus dan ketelitian numerik. | delivery, dispatch, lintas.model, ops |
| tests/test_sunport.py | Regresi tata letak dan masukan menu. | lintas.menus |
| tests/test_update51.py | Regresi audit 5.0 serta validasi silang pada skenario angin sintetis. | career, delivery, dispatch, view |
| tests/test_voyage.py | Pilot hanya memakai kendali pemain, tinggi dan indikator bidik. | lintas.delivery, lintas.gameplay, lintas.menus, lintas.voyage |
| uji.py | Jalankan pengujian dan perbarui folder bukti tanpa membuka jendela. |  |
| uji_batas.py | Kasus tepi dek dan pemeriksaan Hermite terhadap solusi analitik tanpa gelombang. | delivery, model |
| uji_ekspedisi.py | Regresi perjalanan dan konvergensi kontak fisik pada tiga langkah waktu. | delivery, horizon |
| uji_gerak.py | Uji penghalusan proyeksi Full HD dengan input datar yang sama seperti audit 13. | lintas.runtime, motion |
| uji_global.py | Pengukuran pada kiriman pertama Easy, benih bawaan, tanpa peningkatan. | dispatch, lintas.gameplay, lintas.model, lintas.voyage, navigation |
| uji_indikator.py | Pengujian lepas saat indikator menyala pertama kali. Satu penerbangan per kasus. | delivery |
| uji_interaktif.py | Satu kiriman per pelabuhan dengan mixer virtual dan kalkulasi asinkron. | lintas.runtime |
| uji_kontrak.py | Pilot deterministik seluruh pasangan pelabuhan dan kontrak, tanpa profil pengguna. | delivery, dispatch |
| uji_lab17.py | Reproduksi hasil dan pasangan laporan tanpa membuka profil pemain. | lintas.experiment, lintas.lab, lintas.notebook |
| uji_numerik.py | Jalankan dengan Python dari lingkungan game. Tidak memakai profil pemain. | delivery, lintas.express, model |
| uji_nusantara.py | Validasi konvergensi dan simulasi angin. Jalankan dari folder game. | delivery, dispatch, lintas.express, lintas.gameplay, lintas.model |
| uji_operasi.py | Pilot dengan klik posisi prediksi, 3 tingkat dan 4 frekuensi kendali. | horizon, lintas.gameplay, lintas.runtime |
| uji_prioritas.py | Uji dua urutan, per pelabuhan dan tingkat, tanpa menyentuh profil pengguna. |  |
| uji_titipan.py | Pilot untuk titipan opsional, konfigurasi dipilih sebelum lepas landas. | ops |
| uji_visual.py |  | harbor, lintas.art, lintas.voyage, visual |
