"""Mode presentasi. Setiap langkah membaca hasil solver dari percobaan aktif."""

from math import log10

import pygame as pg

from .art import GOLD, MINT, WHITE, box, font, line, panel, txt

DIM = "#b7d7df"
BG = "#081d2c"
OPEN = pg.Rect(136, 6, 117, 24)
EXIT = pg.Rect(517, 6, 111, 27)


def series(e, page, variant):
    if page == 0:
        return [r[1] for r in e.paths[variant % 2].states]
    if page == 1:
        return [r[-1] for r in e.history]
    if page == 2:
        return [log10(max(1e-16, r[2])) for r in e.series if r[0] == ("Euler", "RK4")[variant % 2]]
    if page == 3:
        return [r[1] for r in e.attempts]
    if page == 4:
        return [r[1] for r in e.checked]
    if page == 5:
        return [r[-1] for r in e.roots[variant % 4][1]]
    if page == 6:
        return [row[1] for row in e.odes[-1][1][1:]]
    if page == 7:
        return [p for _, p in e.energy[0]]
    if page == 8:
        return [row[1] for row in e.ships[0]]
    return [row[1] for row in e.optim[1][variant % 2][1]]


def slide(e, page, variant, j):
    s = e.settings
    if page == 0:
        path = e.paths[variant % 2]
        t, x, v = path.states[j]
        pred = e.metrics[variant % 2][-1]
        return (
            path.config.method + " / posisi x (m)",
            "d = 10r + x(T) − 32 − 2(r+T)",
            [
                f"t = {t:.6f} s    x = {x:.6f} m    v = {v:.6f} m/s",
                f"d akhir = 8 × {s.release:g} + {path.distance:.6f} − 32 − 2 × {e.time:.6f}",
                f"Prediksi {pred:+.6f} m    Acuan {e.dx_ref:+.6f} m    |Δd| = {abs(pred - e.dx_ref):.6f} m",
                f"Margin acuan = 1,5 − |d*| = {e.margin:+.5f} m",
            ],
            "Masuk menurut acuan."
            if e.margin >= 0
            else "Meleset menurut acuan meski galat integrasi bisa kecil.",
        )
    if page == 1:
        a, b, x, r = e.history[j]
        return (
            "Biseksi / f (m)",
            "t = (a + b) / 2     |ΔT akhir| ≤ 3 / 2^n",
            [
                f"({a:.8f} + {b:.8f}) / 2 = {x:.8f} s",
                f"f(t) = {s.altitude} + 49,05 [5(1 − exp(−0,2t)) − t] = {r:+.6f} m",
                f"Selang baru [{a if r <= 0 else x:.8f}, {x if r <= 0 else b:.8f}] s",
                f"T akhir = {e.time:.8f} s    Newton acuan = {e.reference:.8f} s",
            ],
            "Setelah n pembelahan, hasil adalah titik tengah selang terakhir.",
        )
    if page == 2:
        method, h, error, p, cost = e.series[j + 6 * (variant % 2)]
        old = e.series[j + 6 * (variant % 2) - 1][2]
        return (
            method + " / log10 E",
            "p = log2(E(2h) / E(h))",
            [
                f"T = 2 s   h = {h:g} s   E = {error:.6e} m",
                f"log2({old:.4e} / {error:.4e}) = {p:.5f}"
                if p
                else "Perlu satu pembagian h untuk mengestimasi orde.",
                f"Biaya = {int(2 / h)} langkah × {cost * h / 2:g} = {cost} evaluasi",
                "Acuan x(t) = wt + 5(10 − w)(1 − exp(−0,2t))",
            ],
            "Gunakan langkah terakhir untuk membandingkan orde dengan teori.",
        )
    if page == 3:
        t, h, err, ok = e.attempts[j]
        return (
            "RK45 / h (s)",
            "q = ||Δy / (atol + rtol × max(|y|,|y baru|))||₂",
            [
                f"t = {t:.7f} s    h uji = {h:.7f} s",
                f"atol = {s.adaptive_tol:g} per komponen    rtol = {s.adaptive_tol * 0.1:g}",
                f"q = {err / s.adaptive_tol:.6g}    {'≤ 1, terima' if ok else '> 1, tolak'}",
                f"{7 * (j + 1)} evaluasi sejauh ini    E akhir = {e.adaptive[1]:.3e} m",
            ],
            "Langkah ditolak tidak memajukan waktu. Galat lokal berbeda dari global.",
        )
    if page == 4:
        n, p, lo, hi = e.checked[j]
        return (
            "Risiko / p acuan",
            "p = jumlah masuk / N     |d* + A × Δw| ≤ 1,5",
            [
                f"A = T* − 5(1 − exp(−0,2T*)) = {e.sensitivity:.6f} s",
                f"p = {round(n * p)}/{n} = {p:.3%}    Wilson 95% [{lo:.2%}, {hi:.2%}]",
                f"Prediksi {e.risk[j][1]:.3%}    Analitik {e.exact_p:.3%}",
                f"ε = {s.tol:g} s    Residu vertikal {e.residual:+.5f} m",
            ],
            "Wilson mengukur variasi sampel. Bias waktu harus diperiksa terpisah.",
        )
    if page == 5:
        name, data = e.roots[variant % 4]
        a, b, x, f = data[j]
        formula = (
            "x = (a+b)/2",
            "x = b − f(b)/f′(b)",
            "x = b − f(b)(b−a)/(f(b)−f(a))",
            "x = (a f(b) − b f(a))/(f(b)−f(a))",
        )[variant % 4]
        return (
            name + " / f (m)",
            formula,
            [
                f"a = {a:.8f} s     b = {b:.8f} s",
                f"x = {x:.9f} s     f(x) = {f:+.6g} m",
                f"|f(x)| {'≤' if abs(f) <= s.root_tol else '>'} {s.root_tol:g} m",
                f"|x − T*| = {abs(x - e.reference):.3e} s",
            ],
            "Semua metode di halaman ini memakai kriteria residu yang sama.",
        )
    if page == 6:
        k = e.stages[j]
        a, b = e.odes[-1][1][j : j + 2]
        return (
            "RK4 / x (m)",
            "y baru = y + h(k1 + 2k2 + 2k3 + k4) / 6",
            [
                f"t = {a[0]:.6f} s    h = {s.h:g} s    y = (x, v)",
                "kx   " + "   ".join(f"{v:.6f}" for v in k[::2]) + "  m/s",
                "kv   " + "   ".join(f"{v:.6f}" for v in k[1::2]) + "  m/s²",
                f"x baru = {b[1]:.7f} m    v baru = {b[2]:.7f} m/s    E = {b[3]:.2e} m",
            ],
            "Dua tahap tengah mengukur kemiringan pada t + h/2.",
        )
    if page == 7:
        data, target, results = e.energy
        t, p = data[j]
        v = 9 + s.acceleration * t - s.wind
        return (
            "Daya / unit per s",
            "P = 1,88 + 0,01v² + 0,00032v³",
            [
                f"t = {t:.5f} s    v relatif = {v:.4f} m/s    P = {p:.6f}",
                f"Δt = 3/{s.panels} s    Energi eksak = {target:.6f} unit",
                f"Kiri {results[0][1]:.6f}    Trapesium {results[1][1]:.6f}",
                f"Simpson {results[2][1]:.6f}    galat = {results[2][2]:.3e}",
            ],
            "Simpson eksak untuk polinom kubik hingga batas pembulatan.",
        )
    if page == 8:
        t, y, linear, p, b = e.ships[0][j]
        return (
            "Kapal / posisi (m)",
            "S(t) = 32 + 2t + 2,5 sin(1,4t)",
            [
                f"t = {t:.3f} s    S = {y:.6f} m    Δt data = {6 / (s.nodes - 1):g} s",
                f"Linear      {linear:.6f} m    E = {abs(linear - y):.3e} m",
                f"Lagrange    {p:.6f} m    E = {abs(p - y):.3e} m",
                f"Spline      {b:.6f} m    E = {abs(b - y):.3e} m",
            ],
            "Bandingkan simpul dan titik di antaranya. Spline memakai batas natural.",
        )
    name, data, status = e.optim[1][variant % 2]
    r, cost, g, k, d, p = data[j]
    return (
        name + " / biaya J",
        "J = d² + λ(r + energi/10)",
        [
            f"r = {r:.6f} s    d = {d:+.5f} m    energi = {p:.5f} unit",
            f"J = {d:.4f}² + {s.weight:g}({r:.4f} + {p:.4f}/10) = {cost:.6f}",
            f"J′ = {g:+.5g}    J″ = {k:+.5g}",
            ("Arah −J′/J″" if not variant % 2 else "Arah −J′") + "    Status akhir: " + status,
        ],
        "Target bergerak dan angin berubah. Periksa minimum kisi dan tebakan awal.",
    )


def label(c, text, y, size, color, x=20, max_width=600):
    while size > 11 and font(size, True).size(text)[0] > max_width:
        size -= 1
    txt(c, text, x, y, size, color)


def draw(lab, c, name, field):
    c.fill(BG)
    e, i, v = lab.e, lab.page, lab.variant
    vals = series(e, i, v)
    j = lab.cursor % len(vals)
    title, formula, details, summary = slide(e, i, v, j)
    label(c, f"PRESENTASI DOSEN   /   {(i + 1) % 10} {name}   /   {title}", 12, 15, MINT, 16, 488)
    panel(c, *EXIT, "#103246", DIM)
    txt(c, "D   Kembali", 572, 13, 13, WHITE, True)
    if lab.table:
        return table(lab, c, title, j)
    panel(c, 12, 44, 615, 117, "#103246", "#29586b")
    label(c, formula, 57, 18, GOLD, 23, 374)
    txt(c, f"Langkah {j + 1} / {len(vals)}", 23, 91, 16, WHITE)
    label(c, f"{field[0]} = {field[1]:g}", 124, 15, MINT, 23, 360)
    lo, hi = min(vals), max(vals)
    pts = [
        (
            413 + round(193 * k / max(1, len(vals) - 1)),
            131 - round(66 * (val - lo) / max(1e-15, hi - lo)),
        )
        for k, val in enumerate(vals)
    ]
    for y in (65, 98, 131):
        line(c, "#386076", 411, y, 609, y)
    if len(pts) > 1:
        pg.draw.aalines(c, MINT, False, pts)
    pg.draw.circle(c, GOLD, pts[j], 5)
    txt(c, f"{lo:.3g} ... {hi:.3g}", 510, 140, 11, DIM, True)
    for n, text in enumerate(details):
        label(c, text, 169 + n * 25, 16, WHITE if n != 3 else MINT)
    label(c, lab.message or summary, 277, 14, GOLD)
    box(c, "#103246", 0, 303, 640, 57)
    label(c, "← → Langkah   ↑ ↓ Parameter   − + Ubah   Tab Halaman   E Ekspor", 310, 13, WHITE)
    label(
        c,
        "Spasi  Ganti metode" if i in (0, 2, 5, 9) else "Home / End  Langkah awal / akhir",
        332,
        13,
        DIM,
    )
    txt(c, "T Tabel   1–9 / 0 Topik", 419, 332, 13, DIM)


def key(lab, k):
    if k == pg.K_t:
        lab.table = not lab.table
    elif k == pg.K_SPACE:
        lab.variant += 1
        lab.cursor = 0
    elif k in (pg.K_LEFT, pg.K_RIGHT, pg.K_HOME, pg.K_END):
        n = len(series(lab.e, lab.page, lab.variant))
        if k in (pg.K_HOME, pg.K_END):
            lab.cursor = 0 if k == pg.K_HOME else n - 1
        else:
            lab.cursor = (lab.cursor + (1 if k == pg.K_RIGHT else -1)) % n
    elif k in (pg.K_MINUS, pg.K_KP_MINUS, pg.K_EQUALS, pg.K_PLUS, pg.K_KP_PLUS):
        lab.change(-1 if k in (pg.K_MINUS, pg.K_KP_MINUS) else 1)
    else:
        return False
    return True


def records(lab):
    e, v, i = lab.e, lab.variant, lab.page
    if i == 0:
        return "t(s) x(m) v(m/s)", e.paths[v % 2].states
    if i == 1:
        return "a(s) b(s) tengah(s) f(m)", e.history
    if i == 2:
        return "h(s) E(m) orde eval", [r[1:] for r in e.series if r[0] == ("Euler", "RK4")[v % 2]]
    if i == 3:
        return "t(s) h(s) q diterima", [
            (t, h, err / e.settings.adaptive_tol, "ya" if ok else "tidak")
            for t, h, err, ok in e.attempts
        ]
    if i == 4:
        return "N p_pred p_acuan bawah95 atas95", [
            (r[0], p[1], *r[1:]) for p, r in zip(e.risk, e.checked)
        ]
    if i == 5:
        return "a(s) b(s) x(s) f(m)", e.roots[v % 4][1]
    if i == 6:
        return "t(s) x(m) v(m/s) E(m) eval", e.odes[-1][1][1:]
    if i == 7:
        return "t(s) P(unit/s)", e.energy[0]
    if i == 8:
        return "t(s) acuan linear Lagrange spline", e.ships[0]
    return "r(s) J J′ J″ d(m)", [r[:5] for r in e.optim[1][v % 2][1]]


def table(lab, c, title, j):
    names, rows = records(lab)
    start = max(0, min(len(rows) - 10, j - 4))
    txt(c, "Tabel langkah  /  " + title, 16, 47, 15, GOLD)
    for offset, values in enumerate([names.split(), *rows[start : start + 10]]):
        y = 74 + 22 * offset
        active = offset > 0 and start + offset - 1 == j
        if active:
            box(c, "#17534e", 12, y - 2, 616, 21)
        if offset:
            txt(c, start + offset, 18, y, 13, DIM)
        for col, val in enumerate(values):
            display = "—" if val is None else f"{val:.7g}" if isinstance(val, float) else str(val)
            label(c, display, y, 13, MINT if not offset else WHITE, 65 + col * 110, 107)
    txt(c, "← → Langkah    Spasi Metode    T Rumus    E Ekspor    D Kembali", 15, 332, 13, GOLD)
    if lab.message:
        label(c, lab.message, 313, 12, WHITE)
