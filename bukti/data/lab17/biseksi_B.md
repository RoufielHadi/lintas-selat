# Lintas Selat 17.0 · Laporan eksperimen

Halaman 5 · Capai batas bawah Wilson ≥ 95% dengan maksimal 128 sampel.

Hasil B belum lulus

[Data terperinci B](biseksi_B.csv)

A adalah konfigurasi arsip. B adalah konfigurasi saat ekspor. Tanda kosong berarti belum ada A.

Perubahan parameter — tol

| Parameter | A | B |
|---|---:|---:|
| start | 1.5 | 1.5 |
| weight | 0.5 | 0.5 |
| nodes | 4 | 4 |
| track | 2.75 | 2.75 |
| panels | 4 | 4 |
| acceleration | 2 | 2 |
| root_tol | 0.001 | 0.001 |
| h | 0.5 | 0.5 |
| tol | 0.25 | 1e-05 |
| altitude | 10 | 10 |
| wind | 0 | 0 |
| release | 3 | 3 |
| samples | 128 | 128 |
| seed | 42 | 42 |
| drag | 5.0 | 5.0 |
| adaptive_tol | 1e-05 | 1e-05 |

| Besaran | A | B | B − A |
|---|---:|---:|---:|
| T (s) | 1.3125 | 1.4991589 | +0.186659 |
| Residu (m) | 2.2436341 | 2.2116584e-05 | -2.24361 |
| Galat waktu (s) | 0.1866606 | 1.740537e-06 | -0.186659 |
| Galat total Euler (m) | 0.54829881 | 0.59032023 | +0.0420214 |
| Galat total RK4 (m) | 1.0358743 | 1.9454374e-05 | -1.03585 |
| Margin (m) | -0.45454881 | -0.45454881 | +0 |
| Evaluasi RK45 | 154 | 154 | +0 |
| Galat RK45 (m) | 2.1245375e-07 | 2.1245375e-07 | +0 |
| P prediksi | 1 | 0 | -1 |
| P acuan sampel | 0 | 0 | +0 |
| P analitik | 0 | 0 | +0 |
| T Newton (s) | 2.8851657 | 2.7556838 | -0.129482 |
| Iterasi Biseksi | 15 | 15 | +0 |
| Iterasi Newton | 3 | 3 | +0 |
| Iterasi Secant | 7 | 7 | +0 |
| Iterasi Regula Falsi | 16 | 16 | +0 |
| Galat Euler (m) | 0.7110023 | 0.7110023 | +0 |
| Galat Heun (m) | 0.024095229 | 0.024095229 | +0 |
| Galat Midpoint (m) | 0.024095229 | 0.024095229 | +0 |
| Galat RK4 (m) | 1.2144093e-05 | 1.2144093e-05 | +0 |
| Galat Kiri (unit) | 0.83331 | 0.83331 | +0 |
| Galat Trapesium (unit) | 0.02421 | 0.02421 | +0 |
| Galat Simpson (unit) | 1.7763568e-15 | 1.7763568e-15 | +0 |
| E Linear (m) | 1.5581694 | 1.5581694 | +0 |
| E Lagrange (m) | 1.4354012 | 1.4354012 | +0 |
| E Spline (m) | 1.4475015 | 1.4475015 | +0 |
| J Newton | 1.7240156 | 1.7240156 | +0 |
| J Gradien | 1.7240156 | 1.7240156 | +0 |

## Interpretasi

Prediksi 0.00%, sampel acuan 0.00%, peluang analitik 0.00%.
Selang Wilson mencakup ketidakpastian sampel. Periksa bias waktu secara terpisah.
Residu vertikal +2.21166e-05 m. Margin acuan -0.454549 m. Margin negatif berarti meleset.
Satuan SI. h, tol, start, track dan release dalam s. root_tol dalam m. drag dalam 1/s. Energi dalam unit baterai.
Uji PDB, redaman, energi dan pelacakan memakai skenario terpisah. Periksa kesamaan parameter sebelum menarik kesimpulan.