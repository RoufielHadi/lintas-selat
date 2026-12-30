"""Grafik dan tabel percobaan lanjutan."""

from math import isfinite

import pygame as pg

from .art import GOLD, MINT, RED, WHITE, box, line, txt

BLUE = "#82c5ff"
DIM = "#accbd2"
COLORS = (GOLD, MINT, BLUE, RED)


def plot(c, title, series, marks=(), fill=False):
    """Kurva memakai rentang dan skala bersama."""
    txt(c, title, 191, 80, 12, WHITE)
    points = [pt for _, data in series for pt in data]
    xs, ys = zip(*points)
    xmin, xmax = min(xs), max(xs)
    ymin, ymax = min(ys), max(ys)
    if fill:
        ymin = min(0, ymin)

    def loc(x, y):
        return round(256 + 350 * (x - xmin) / max(1e-12, xmax - xmin)), round(
            180 - 78 * (y - ymin) / max(1e-12, ymax - ymin)
        )

    for i in range(3):
        y = ymin + (ymax - ymin) * i / 2
        _, v = loc(xmin, y)
        line(c, "#325366", 256, v, 606, v)
        txt(c, f"{y:.3g}", 190, v - 6, 11, DIM)
    for x in [xmin, (xmin + xmax) / 2, xmax]:
        txt(c, f"{x:.3g}", loc(x, ymin)[0], 184, 11, DIM, True)
    if ymin < 0 < ymax:
        pg.draw.line(c, DIM, loc(xmin, 0), loc(xmax, 0))
    for color, data in series:
        pts = [loc(x, y) for x, y in data if isfinite(y)]
        if len(pts) > 1:
            pg.draw.aalines(c, color, False, pts)
        for pt in pts if len(pts) <= 16 else []:
            pg.draw.circle(c, color, pt, 2)
    for x, y, color in marks:
        pg.draw.circle(c, color, loc(x, y), 4, 1)


def row(c, i, text, color):
    txt(c, text, 191, 201 + i * 22, 12, color)


def root_view(c, e):
    from .model import height

    points = [(i / 20, height(i / 20, e.settings.altitude)) for i in range(121)]
    plot(
        c,
        "f(t) dalam m   /   waktu (s)   •   target |f| ≤ ε",
        [(WHITE, points)],
        [(data[-1][2], 0, color) for (_, data), color in zip(e.roots, COLORS)],
    )
    for i, (name, data) in enumerate(e.roots):
        _, _, x, r = data[-1]
        row(c, i, f"{name:12} n={len(data):2}   T={x:.7f} s   f={r:+.2e} m", COLORS[i])
    return "Semua metode memakai batas residu (m). D untuk tabel iterasi."


def odes(c, e):
    from math import log10

    series = []
    for i, (method, rows, cost) in enumerate(e.odes):
        series.append((COLORS[i], [(t, log10(max(err, 1e-16))) for t, _, _, err, _ in rows[1:]]))
        t, x, v, err, n = rows[-1]
        row(c, i, f"{method:8} x={x:8.5f} m    E={err:.2e} m   {n:3} eval", COLORS[i])
    plot(c, "log10 |galat x| (m) terhadap waktu (s)", series)
    return "Heun dan titik tengah berimpit pada PDB linear ini. D untuk k1–k4."


def power(c, e):
    data, target, results = e.energy
    plot(c, "Daya (unit/s) terhadap waktu (s)   •   Arsiran kiri", [(WHITE, data)], fill=True)
    peak = max(v for _, v in data)
    for i, (_, value) in enumerate(data[:-1]):
        x = 256 + 350 * i / (len(data) - 1)
        h = 78 * value / peak
        for j in range(0, int(350 / (len(data) - 1)), 3):
            line(c, "#2a7475", x + j, 180, x + j, 182 - h)
    for i, (name, val, err) in enumerate(results):
        row(c, i, f"{name:10}  E={val:.7f} unit      galat={err:.2e}", COLORS[i])
    row(c, 3, f"Acuan analitik {target:.7f} unit    durasi 3 s", WHITE)
    return "Daya kubik dengan laju linear. Bandingkan galat saat n digandakan."


def ships(c, e):
    rows, point = e.ships
    series = [
        (color, [(r[0], r[i]) for r in rows]) for i, color in enumerate((WHITE, *COLORS[:3]), 1)
    ]
    plot(
        c,
        "Posisi kapal (m) terhadap waktu (s)  •  putih = acuan",
        series,
        [(point[0], point[1], WHITE)],
    )
    for i, name in enumerate(("Linear", "Lagrange", "Spline")):
        val = point[i + 2]
        peak = max(abs(r[i + 2] - r[1]) for r in rows)
        row(
            c,
            i,
            f"{name:9} x={val:6.3f} m   E={abs(val - point[1]):.2e}   maks={peak:.3g}",
            COLORS[i],
        )
    row(c, 3, f"Acuan {point[1]:.4f} m   •   interval {6 / (e.settings.nodes - 1):g} s", WHITE)
    return "Maks = galat terbesar pada 121 waktu uji. Coba titik di antara simpul."


def histogram(c, e):
    values = e.verified
    low, high = min(-1.6, min(values)), max(1.6, max(values))

    def x(v):
        return 208 + 391 * (v - low) / (high - low)

    bins = [0] * 24
    for v in values:
        bins[min(23, int(24 * (v - low) / (high - low)))] += 1
    txt(c, "Offset acuan (m)    •    arsiran = zona masuk ±1,5 m", 192, 81, 12, WHITE)
    box(c, "#1a5657", x(-1.5), 101, x(1.5) - x(-1.5), 98)
    for i, count in enumerate(bins):
        h = 60 * count / max(bins)
        box(c, BLUE, 208 + 391 * i / 24, 163 - h, 14, h)
    for i, v in enumerate(values[:256]):
        pg.draw.circle(c, MINT if abs(v) <= 1.5 else RED, (round(x(v)), 170 + i % 26), 1)
    for val in [low, high]:
        txt(c, f"{val:.2f}", x(val), 199, 11, DIM, True)
    txt(
        c,
        f"p eksak {e.exact_p:.2%}   Sebaran {min(256, len(values))} titik   p per benih",
        191,
        218,
        12,
        WHITE,
    )
    for i, (seed, p) in enumerate(e.seeds):
        txt(c, f"{seed}: {p:.1%}", 192 + i * 103, 250, 12, COLORS[i])
    return f"H  Wilson   •   24 kelas, maksimum {max(bins)} sampel. Merah = luar."


def optim(c, e):
    curve, trials = e.optim
    marks = [(r, j, COLORS[i]) for i, (_, rows, _) in enumerate(trials) for r, j, *_ in rows]
    plot(c, "Biaya J vs lepas r (s)  •  lingkaran = iterasi", [(WHITE, curve)], marks)
    for i, (name, rows, status) in enumerate(trials):
        r, j, *_ = rows[-1]
        row(c, i, f"{name:7} {len(rows) - 1:3}x  r={r:.4f}  J={j:.4f}  {status}", COLORS[i])
    r, j = min(curve, key=lambda p: p[1])
    row(c, 2, f"Minimum kisi 0,025 s    r={r:.3f} s    J={j:.5f}", WHITE)
    row(c, 3, "J = d² + bobot × (r + energi/10)   •   0 ≤ r ≤ 5 s", DIM)
    return "Kapal bermanuver, angin berubah. Coba tebakan lain jika Newton gagal."
