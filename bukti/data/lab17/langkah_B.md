# Lintas Selat 17.0 · Laporan eksperimen

Halaman 1 · Buat Euler dan RK4 sama-sama masuk dek dengan h ≥ 0,125 s.

Hasil B lulus

[Data terperinci B](langkah_B.csv)

A adalah konfigurasi arsip. B adalah konfigurasi saat ekspor. Tanda kosong berarti belum ada A.

Perubahan parameter — h

| Parameter | A | B |
|---|---:|---:|
| start | 1.5 | 1.5 |
| weight | 0.5 | 0.5 |
| nodes | 4 | 4 |
| track | 2.75 | 2.75 |
| panels | 4 | 4 |
| acceleration | 2 | 2 |
| root_tol | 0.001 | 0.001 |
| h | 0.5 | 0.25 |
| tol | 0.001 | 0.001 |
| altitude | 16 | 16 |
| wind | 0 | 0 |
| release | 2.625 | 2.625 |
| samples | 256 | 256 |
| seed | 42 | 42 |
| drag | 5.0 | 5.0 |
| adaptive_tol | 1e-05 | 1e-05 |

| Besaran | A | B | B − A |
|---|---:|---:|---:|
| T (s) | 1.9211426 | 1.9211426 | +0 |
| Residu (m) | 0.0086426258 | 0.0086426258 | +0 |
| Galat waktu (s) | 0.00055224511 | 0.00055224511 | +0 |
| Galat total Euler (m) | 0.66626323 | 0.32442148 | -0.341842 |
| Galat total RK4 (m) | 0.0026665009 | 0.0026566184 | -9.88245e-06 |
| Margin (m) | 0.38841899 | 0.38841899 | +0 |
| Evaluasi RK45 | 154 | 154 | +0 |
| Galat RK45 (m) | 2.1245375e-07 | 2.1245375e-07 | +0 |
| P prediksi | 0.7890625 | 0.7890625 | +0 |
| P acuan sampel | 0.7890625 | 0.7890625 | +0 |
| P analitik | 0.79768674 | 0.79768674 | +0 |
| T Newton (s) | 2.4863857 | 2.4863845 | -1.23531e-06 |
| Iterasi Biseksi | 15 | 15 | +0 |
| Iterasi Newton | 2 | 2 | +0 |
| Iterasi Secant | 6 | 6 | +0 |
| Iterasi Regula Falsi | 13 | 13 | +0 |
| Galat Euler (m) | 0.7110023 | 0.34498074 | -0.366022 |
| Galat Heun (m) | 0.024095229 | 0.0058001628 | -0.0182951 |
| Galat Midpoint (m) | 0.024095229 | 0.0058001628 | -0.0182951 |
| Galat RK4 (m) | 1.2144093e-05 | 7.2797643e-07 | -1.14161e-05 |
| Galat Kiri (unit) | 0.83331 | 0.83331 | +0 |
| Galat Trapesium (unit) | 0.02421 | 0.02421 | +0 |
| Galat Simpson (unit) | 1.7763568e-15 | 1.7763568e-15 | +0 |
| E Linear (m) | 1.5581694 | 1.5581694 | +0 |
| E Lagrange (m) | 1.4354012 | 1.4354012 | +0 |
| E Spline (m) | 1.4475015 | 1.4475015 | +0 |
| J Newton | 1.6578658 | 1.6578658 | +0 |
| J Gradien | 1.6578658 | 1.6578658 | +0 |

## Interpretasi

Prediksi 78.91%, sampel acuan 78.91%, peluang analitik 79.77%.
Selang Wilson mencakup ketidakpastian sampel. Periksa bias waktu secara terpisah.
Residu vertikal +0.00864263 m. Margin acuan +0.388419 m. Margin negatif berarti meleset.
Satuan SI. h, tol, start, track dan release dalam s. root_tol dalam m. drag dalam 1/s. Energi dalam unit baterai.
Uji PDB, redaman, energi dan pelacakan memakai skenario terpisah. Periksa kesamaan parameter sebelum menarik kesimpulan.