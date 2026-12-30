"""Laboratorium Teluk Pagi. Grafik memakai satuan SI dan koordinat 640 x 360."""

from dataclasses import replace
from math import log10

import pygame as pg

from . import bench, lecture, notebook
from . import model as m
from .art import GOLD, MINT, RED, WHITE, box, line, panel, txt
from .experiment import Experiment, Settings

BG = "#081d2c"
CARD = "#103246"
GRID = "#265267"
DIM = "#accbd2"
BLUE = "#82c5ff"
TABS = (
    "Lintasan",
    "Biseksi",
    "Galat",
    "Adaptif",
    "Risiko",
    "Akar",
    "PDB",
    "Energi",
    "Kapal",
    "Optim",
)
NEWTON = pg.Rect(13, 233, 157, 28)
FIELDS = {
    "start": ("Tebakan r (s)", tuple(i / 2 for i in range(11))),
    "weight": ("Bobot biaya", (0.0, 0.1, 0.5, 1.0, 2.0, 5.0, 10.0)),
    "nodes": ("Jumlah simpul", (3, 4, 5, 7, 9, 11, 13)),
    "track": ("Waktu uji (s)", tuple(i / 4 for i in range(25))),
    "panels": ("Selang n", (2, 4, 8, 16, 32, 64)),
    "acceleration": ("Percepatan m/s²", (0, 1, 2, 3)),
    "root_tol": ("Residu ε (m)", (0.1, 0.01, 0.001, 1e-4, 1e-5, 1e-6)),
    "samples": ("Jumlah sampel", (32, 64, 128, 256, 512, 1024, 2048, 4096)),
    "seed": ("Benih", (42, 73, 101, 150, 321)),
    "drag": ("Redaman k (1/s)", (0.2, 1.0, 2.0, 4.0, 5.0, 6.0, 8.0)),
    "adaptive_tol": ("Toleransi RK45", (1e-2, 1e-3, 1e-4, 1e-5, 1e-6, 1e-7, 1e-8)),
    "h": ("Langkah h (s)", (0.5, 0.25, 0.125, 0.0625, 0.03125, 0.015625)),
    "tol": ("Toleransi (s)", (0.25, 0.1, 0.01, 0.001, 0.0001, 0.00001)),
    "altitude": ("Tinggi (m)", (10, 12, 14, 16, 18, 20, 22, 24)),
    "wind": ("Angin (m/s)", (-6, -4, -2, 0, 2, 4, 6)),
    "release": ("Lepas (s)", tuple(i / 8 for i in range(8, 41))),
}
ROWS = (
    ("h", "tol", "altitude", "wind", "release"),
    ("tol", "altitude"),
    ("h", "wind"),
    ("h", "drag", "adaptive_tol", "wind"),
    ("release", "wind", "samples", "seed"),
    ("root_tol", "altitude"),
    ("h", "wind"),
    ("panels", "acceleration", "wind"),
    ("nodes", "track"),
    ("start", "weight", "wind", "altitude"),
)
EXPORT = pg.Rect(354, 6, 84, 24)
GOAL = pg.Rect(264, 6, 83, 24)
BACK = pg.Rect(554, 6, 74, 24)
RESET = pg.Rect(13, 267, 157, 27)
PLAY = pg.Rect(445, 6, 101, 24)


def button(c, r, name, active=False):
    panel(c, *r, MINT if active else CARD, MINT if active else GRID)
    txt(c, name, r.centerx, r.centery - 7, 12, BG if active else WHITE, True)


def tab_rect(i):
    return pg.Rect(10 + 62 * i, 35, 60, 33)


def grid(c):
    for i in range(5):
        line(c, GRID, 218, 100 + 24 * i, 610, 100 + 24 * i)
    for i in range(9):
        line(c, GRID, 218 + 49 * i, 100, 218 + 49 * i, 196)


def dot(c, x, y, color, r=3):
    pg.draw.circle(c, color, (round(x), round(y)), r)


class Lab:
    def __init__(self):
        self.table=False
        self.teacher = False
        self.comparing = False
        self.baseline = None
        self.histogram = False
        self.details = False
        self.goals = False
        self.page = 0
        self.row = 0
        self.rebuild(Settings())

    def rebuild(self, settings):
        self.cursor = 0
        self.e = Experiment(settings)
        self.elapsed = 0
        self.playing = True
        self.message = ""

    def update(self, dt):
        if self.playing:
            self.elapsed += dt

    def change(self, direction):
        key = ROWS[self.page][self.row]
        options = FIELDS[key][1]
        s = self.e.settings
        options = (
            sorted(set(options) | {getattr(s, key), self.e.optimum})
            if key == "release"
            else options
        )
        index = options.index(getattr(s, key))
        self.rebuild(replace(s, **{key: options[(index + direction) % len(options)]}))

    def select(self, i):
        self.cursor = self.variant = 0
        self.page = i % len(TABS)
        self.row = 0
        self.elapsed = 0
        self.message = ""
        self.playing = True

    def recall(self, i):
        self.record = i % len(self.records)
        self.scroll = 0
        self.baseline = Experiment(self.records[self.record][1])

    def key(self, k):
        self.message = ""
        if k == pg.K_d and not self.comparing:
            self.table=False
            self.teacher = not self.teacher
            self.cursor = self.variant = 0
            return
        if self.teacher and (lecture.key(self, k) or k in (pg.K_b, pg.K_m)):
            return
        if k == pg.K_b:
            if self.comparing:
                self.comparing = False
                return
            self.records = notebook.history(FIELDS)
            if not self.records:
                self.message = "Tekan A untuk menyimpan percobaan pertama."
                return
            self.recall(0)
            self.comparing = True
            return
        if self.comparing and k != pg.K_e:
            if k in (pg.K_LEFT, pg.K_RIGHT):
                self.recall(self.record + (1 if k == pg.K_RIGHT else -1))
            if k in (pg.K_UP, pg.K_DOWN):
                self.scroll = max(
                    0,
                    min(
                        len(notebook.values(self.e)) - 9,
                        self.scroll + (1 if k == pg.K_DOWN else -1),
                    ),
                )
            if k == pg.K_RETURN:
                self.rebuild(self.baseline.settings)
                self.select(self.records[self.record][2])
                self.comparing = False
            return
        if k == pg.K_a:
            try:
                notebook.save(self)
                self.baseline = self.e
                self.message = "A tersimpan. Ubah parameter lalu tekan B untuk membandingkan."
            except OSError:
                self.message = "Gagal menyimpan riwayat."
        elif k == pg.K_h and self.page == 4:
            self.histogram = not self.histogram
        elif k == pg.K_p:
            self.details = not self.details
        elif k == pg.K_e:
            try:
                self.comparing = False
                path = self.e.export()
                notebook.report(path, self)
                self.message = f"CSV + MD: ~/LintasSelat/Lab/{path.name}"
            except OSError:
                self.message = "CSV gagal disimpan. Periksa izin folder pengguna dan ruang disk."
        elif k == pg.K_m:
            self.message = ""
            self.goals = not self.goals
        elif k == pg.K_TAB:
            self.select(self.page + 1)
        elif k == pg.K_0 and len(TABS) == 10:
            self.select(9)
        elif pg.K_1 <= k <= min(pg.K_9, pg.K_1 + len(TABS) - 1):
            self.select(k - pg.K_1)
        elif k in (pg.K_UP, pg.K_DOWN):
            self.row = (self.row + (1 if k == pg.K_DOWN else -1)) % len(ROWS[self.page])
        elif k in (pg.K_LEFT, pg.K_RIGHT):
            self.change(1 if k == pg.K_RIGHT else -1)
        elif k == pg.K_n and self.page == 4:
            self.rebuild(replace(self.e.settings, release=self.e.optimum))
        elif k == pg.K_r:
            self.rebuild(Settings())
        elif k == pg.K_SPACE and self.page < 2:
            if self.page == 1 and self.iteration == len(self.e.history) - 1:
                self.elapsed = 0
                self.playing = True
            else:
                self.playing = not self.playing
        elif self.page == 1 and k in (pg.K_COMMA, pg.K_PERIOD):
            self.playing = False
            self.elapsed = 0.5 * max(
                0, min(len(self.e.history) - 1, self.iteration + (1 if k == pg.K_PERIOD else -1))
            )

    def click(self, x, y):
        if self.teacher:
            if lecture.EXIT.collidepoint(x, y):
                self.key(pg.K_d)
            return
        if self.comparing:
            return
        if lecture.OPEN.collidepoint(x, y):
            return self.key(pg.K_d)
        for i in range(len(TABS)):
            if tab_rect(i).collidepoint(x, y):
                return self.select(i)
        for i in range(len(ROWS[self.page])):
            if pg.Rect(13, 74 + 38 * i, 157, 36).collidepoint(x, y):
                self.row = i
                if x < 49 or x > 135:
                    self.change(1 if x > 135 else -1)
                return
        if self.page == 4 and NEWTON.collidepoint(x, y):
            self.key(pg.K_n)
        if RESET.collidepoint(x, y):
            self.key(pg.K_r)
        if EXPORT.collidepoint(x, y):
            self.key(pg.K_e)
        if GOAL.collidepoint(x, y):
            self.key(pg.K_m)
        if self.page == 1 and 173 <= y < 204 and 13 <= x < 170:
            self.key(pg.K_COMMA if x < 91 else pg.K_PERIOD)
        if PLAY.collidepoint(x, y):
            self.key(pg.K_SPACE)

    @property
    def iteration(self):
        return min(int(self.elapsed * 2), len(self.e.history) - 1)

    def draw(self, c):
        if self.comparing:
            return notebook.comparison(self, c)
        if self.teacher:
            field = ROWS[self.page][self.row]
            return lecture.draw(
                self, c, TABS[self.page], (FIELDS[field][0], getattr(self.e.settings, field))
            )
        c.fill(BG)
        txt(c, "LAB NUMERIK", 14, 9, 16, MINT)
        button(c, lecture.OPEN, "D   Mode Dosen")
        button(c, GOAL, "M  Misi", self.goals)
        button(c, EXPORT, "E  CSV")
        button(c, BACK, "Esc Menu")
        if self.page < 2:
            replay = self.page == 1 and self.iteration == len(self.e.history) - 1
            button(c, PLAY, "Ulang" if replay else ("Jeda" if self.playing else "Lanjut"))
        else:
            txt(c, f"h = {self.e.settings.h:g} s", 493, 11, 12, MINT, True)
        for i, name in enumerate(TABS):
            r = tab_rect(i)
            active = i == self.page
            panel(c, *r, MINT if active else CARD, MINT if active else GRID)
            txt(c, (i + 1) % 10, r.centerx, 36, 10, BG if active else DIM, True)
            txt(c, name, r.centerx, 49, 11, BG if active else WHITE, True)
        for i, key in enumerate(ROWS[self.page]):
            y = 74 + 38 * i
            active = i == self.row
            panel(c, 13, y, 157, 36, CARD, MINT if active else GRID)
            name = FIELDS[key][0]
            txt(c, name, 91, y + 2, 11, DIM, True)
            txt(c, f"{getattr(self.e.settings, key):g}", 91, y + 15, 15, WHITE, True)
            for x, label in ((30, "<"), (153, ">")):
                txt(c, label, x, y + 9, 15, MINT if active else DIM, True)
        button(c, RESET, "R   Atur ulang")
        panel(c, 180, 74, 448, 220, CARD, GRID)
        hint = (
            self.trajectory,
            self.bisection,
            self.errors,
            self.adaptive,
            self.risk,
            self.roots,
            self.odes,
            self.power,
            self.ships,
            self.optim,
        )[self.page](c)
        ink = GOLD
        if self.goals:
            hint, done = self.goal()
            if done:
                hint = "LULUS   " + hint
                ink = MINT
        txt(c, self.message or hint, 14, 303, 12, ink)
        box(c, GRID, 0, 326, 640, 1)
        extra = (
            "Spasi  Jeda",
            "Spasi  Jeda",
            "p  Orde teramati",
            "Merah  Ditolak",
            "H Histogram · N Newton",
            "D  Iterasi",
            "D  Rincian",
            "D  Rincian",
            "D  Rincian",
            "D  Rincian",
        )[self.page]
        txt(
            c,
            "A Simpan  B Riwayat  D Dosen  ↑↓ Pilih  ←→ Ubah  R Reset   " + extra,
            14,
            335,
            12,
            DIM,
        )

    def trajectory(self, c):
        e = self.e
        s = e.settings
        txt(c, "Tinggi (m)", 191, 80, 11, DIM)
        txt(c, "Euler", 320, 80, 12, GOLD)
        txt(c, "RK4", 383, 80, 12, MINT)
        txt(c, "Jarak (m)", 545, 80, 11, DIM)
        grid(c)
        target = e.route.ship(s.release + e.time) - s.release * e.cfg.speed
        left = min(0, target - m.RADIUS)
        contact = m.exact_x(e.reference, 10, s.wind, e.cfg)
        right = max(contact, target + m.RADIUS, *(f.distance for f in e.paths))

        def px(x):
            return round(218 + 392 * (x - left) / (right - left))

        low = min(0, e.residual)
        deck = round(100 + 96 * s.altitude / (s.altitude - low))
        line(c, DIM, 218, deck, 610, deck)
        box(
            c,
            BLUE,
            px(target - m.RADIUS),
            deck - 1,
            px(target + m.RADIUS) - px(target - m.RADIUS),
            4,
        )
        for x in (left, right):
            txt(c, f"{x:.1f}", px(x), 201, 10, DIM, True)
        txt(c, s.altitude, 191, 95, 11, DIM)
        txt(c, "0", 199, deck - 8, 11, DIM)
        t = min(e.time, self.elapsed % (e.time + 1))

        def sample(path, t):
            return px(path.point(t)[0]), round(
                100 + 96 * (s.altitude - m.height(t, s.altitude, e.cfg)) / (s.altitude - low)
            )

        for i in range(0, 96, 3):
            u = e.reference * i / 96
            dot(
                c,
                px(m.exact_x(u, 10, s.wind, e.cfg)),
                100 + 96 * (s.altitude - m.height(u, s.altitude, e.cfg)) / (s.altitude - low),
                WHITE,
                1,
            )
        for path, color in zip(e.paths, (GOLD, MINT)):
            points = [sample(path, e.time * i / 96) for i in range(97)]
            pg.draw.aalines(c, color, False, points)
            x, y = sample(path, t)
            if color == GOLD:
                dot(c, x, y, color, 4)
            else:
                box(c, color, x - 2, y - 2, 5, 5)
            x, y = points[-1]
            for u in range(min(deck, y), max(deck, y), 4):
                line(c, RED, x, u, x, u + 1)
        pg.draw.circle(c, WHITE, (px(contact), deck), 5, 1)
        if self.details:
            txt(
                c,
                f"T*={e.reference:.6f} s   |ΔT|={abs(e.time - e.reference):.3g} s   f(T)={e.residual:+.4g} m",
                191,
                215,
                12,
                WHITE,
            )
            txt(
                c,
                f"Offset acuan {e.dx_ref:+.4f} m    Margin {e.margin:+.4f} m",
                191,
                240,
                12,
                MINT if e.margin >= 0 else RED,
            )
            txt(
                c,
                f"Galat total (m)   Euler {e.total[0]:.3g}   RK4 {e.total[1]:.3g}",
                191,
                265,
                12,
                GOLD,
            )
            return "P  Kembali   •   Lingkaran putih = kontak acuan. Margin negatif = luar."
        txt(c, "Metode    x (m)    |galat| m     Relatif   Eval   Bidik", 191, 218, 12, DIM)
        for i, (name, x, err, pct, cost, dx) in enumerate(e.metrics):
            txt(
                c,
                f"{name:5}  {x:8.4f}   {err:10.3e}   {pct:8.2g}%   {cost:3}   {'Masuk' if abs(dx) <= m.RADIUS else 'Luar'}",
                191,
                239 + 22 * i,
                12,
                (GOLD, MINT)[i],
            )
        mismatch = any((abs(r[-1]) <= m.RADIUS) != (e.margin >= 0) for r in e.metrics)
        return (
            f"P  Galat total   T={e.time:.5f} s   Acuan: {'Masuk' if e.margin >= 0 else 'Luar'}   "
            + ("Prediksi berbeda!" if mismatch else "Dek ±1,5 m")
        )

    def bisection(self, c):
        e = self.e
        button(c, pg.Rect(13, 173, 76, 30), ",  Balik")
        button(c, pg.Rect(94, 173, 76, 30), ".  Maju")
        j = self.iteration
        a, b, mid, f = e.history[j]
        txt(
            c,
            f"Pembelahan {j + 1}/{len(e.history)}   •   sumbu waktu diperbesar tiap langkah",
            193,
            83,
            12,
            MINT,
        )
        line(c, DIM, 218, 145, 590, 145, 2)
        line(c, MINT, 218 if f > 0 else 404, 145, 404 if f > 0 else 590, 145, 2)
        line(c, GOLD, 404 if f > 0 else 218, 145, 590 if f > 0 else 404, 145, 5)
        for i, v in enumerate((a, mid, b)):
            x = 218 + 186 * i
            line(c, WHITE, x, 137, x, 154)
            txt(c, ("a", "tengah", "b")[i], x, 114, 12, DIM, True)
            txt(c, f"{v:.6f}", x, 161, 12, WHITE, True)
        dot(c, 218 + 372 * (e.reference - a) / (b - a), 145, MINT, 5)
        txt(c, f"f(tengah) = {f:+.6f} m    Emas = selang berikutnya", 193, 189, 12, GOLD)
        txt(c, f"Hasil akhir   T = {e.time:.8f} s    n = {len(e.history)}", 193, 219, 13, WHITE)
        txt(
            c,
            f"|ΔT| = {abs(e.time - e.reference):.3e} s   ≤   {3 / 2 ** len(e.history):.3e} s",
            193,
            242,
            12,
            MINT,
        )
        txt(c, f"Residu tinggi = {e.residual:+.6f} m", 193, 266, 12, WHITE)
        return "Koma / titik  Mundur / maju satu iterasi. Titik hijau = akar acuan."

    def errors(self, c):
        e = self.e
        txt(c, "log10 galat x (m)     T tetap 2 s        h dibagi dua →", 190, 80, 12, DIM)
        txt(c, "p = log2(E lama / E)", 16, 170, 12, WHITE)
        txt(c, "Euler: 1 evaluasi", 16, 196, 12, GOLD)
        txt(c, "RK4: 4 per langkah", 16, 216, 12, MINT)
        grid(c)
        for i, v in enumerate((1, -2, -5, -8, -11)):
            txt(c, v, 191, 94 + 24 * i, 11, DIM)
        for i, color in enumerate((GOLD, MINT)):
            rows = e.series[i * 6 : i * 6 + 6]
            pts = []
            for j, (name, h, err, p, cost) in enumerate(rows):
                x = 218 + 76 * j
                y = 100 + 8 * (1 - log10(max(err, 1e-14)))
                pts.append((x, y))
                dot(c, x, y, color, 5 if h == e.settings.h else 2)
                if not i:
                    txt(c, f"{h:g}", x, 205, 10, DIM, True)
                if h == e.settings.h:
                    order = f"{p:.3f}" if p is not None else "  -  "
                    txt(
                        c,
                        f"{name:5}  E={err:.2e} m   p={order}   {cost:3} evaluasi",
                        192,
                        229 + 25 * i,
                        12,
                        color,
                    )
            pg.draw.aalines(c, color, False, pts)
        return "p = log2(E(h) / E(h/2)). Target orde Euler 1 dan RK4 4."

    def adaptive(self, c):
        e = self.e
        txt(c, "RK45   h (s) per percobaan", 192, 81, 12, WHITE)
        txt(c, "Diterima", 445, 81, 12, MINT)
        txt(c, "Ditolak", 537, 81, 12, RED)
        grid(c)
        txt(c, "h tetap hanya untuk", 19, 228, 12, DIM)
        txt(c, "Euler dan RK4", 19, 245, 12, DIM)
        scale = max(a[1] for a in e.attempts)
        txt(c, f"{scale:.2g}", 185, 95, 11, DIM)
        txt(c, "0", 196, 189, 11, DIM)
        w = 390 / len(e.attempts)
        for i, (_, h, _, ok) in enumerate(e.attempts):
            size = max(2, 95 * h / scale)
            box(c, MINT if ok else RED, 219 + i * w, 196 - size, max(1, w - 1), size)
        accepted = sum(a[-1] for a in e.attempts)
        _, err, n = e.adaptive
        txt(
            c,
            f"RK45   {accepted} lolos / {len(e.attempts) - accepted} ditolak   E={err:.1e} m   {n} eval",
            190,
            207,
            12,
            MINT,
        )
        for i, (name, gain, error, cost) in enumerate(e.stability):
            state = "Stabil" if gain < 1 else ("Batas" if gain == 1 else "Tak stabil")
            txt(
                c,
                f"{name:5} |R|={gain:.3f}  {state:10} E={error:.1e} m   {cost} eval",
                190,
                235 + i * 23,
                12,
                GOLD if gain < 1 else RED,
            )
        return "Uji 2 s: v' = k(w-v). Kecilkan h sampai |R| < 1 untuk kedua metode."

    def risk(self, c):
        button(c, NEWTON, "N   Pakai Newton")
        e = self.e
        if self.histogram:
            return bench.histogram(c, e)
        n, p, lo, hi = e.checked[-1]
        txt(c, f"H={e.settings.altitude} m  T={e.time:.3f} s", 498, 80, 11, DIM)
        txt(c, f"Acuan Wilson 95%   ε={e.settings.tol:g} s", 192, 80, 12, WHITE)
        grid(c)
        for i, text in enumerate(("100%", "50%", "0%")):
            txt(c, text, 188, 94 + i * 48, 11, DIM)
        for i, (count, val, lower, upper) in enumerate(e.checked):
            x = 242 + 48 * i
            line(c, BLUE, x, 196 - upper * 96, x, 196 - lower * 96, 3)
            dot(c, x, 196 - val * 96, MINT, 4)
            txt(c, count, x, 199, 10, DIM, True)
        txt(c, f"N={n}   p={p:.2%}   IK 95% [{lo:.2%}, {hi:.2%}]", 192, 218, 12, MINT)
        txt(
            c,
            f"Prediksi {e.risk[-1][1]:.1%}   Acuan {p:.1%}   Residu {e.residual:+.4f} m",
            192,
            241,
            12,
            RED if abs(p - e.risk[-1][1]) > 0.05 else WHITE,
        )
        txt(
            c,
            f"Newton r={e.optimum:.5f} s   prediksi {e.best_probability:.1%}   acuan {e.newton_checked:.1%}",
            192,
            265,
            12,
            GOLD,
        )
        return f"H  Histogram   •   p eksak {e.exact_p:.2%}   •   N meminimalkan d² nominal."

    def roots(self, c):
        return bench.root_view(c, self.e)

    def odes(self, c):
        return bench.odes(c, self.e)

    def power(self, c):
        return bench.power(c, self.e)

    def ships(self, c):
        return bench.ships(c, self.e)

    def optim(self, c):
        return bench.optim(c, self.e)

    def goal(self):
        e = self.e
        if self.page == 6:
            return "Capai galat Heun < 0,001 m dalam ≤ 100 evaluasi.", e.odes[1][1][-1][
                3
            ] < 0.001 and e.odes[1][1][-1][4] <= 100
        if self.page == 7:
            return (
                "Trapesium: galat < 0,002 unit pada a = 2 m/s².",
                e.settings.acceleration == 2 and e.energy[2][1][2] < 0.002,
            )
        if self.page == 8:
            return "Turunkan galat maksimum spline di bawah 0,1 m.", max(
                abs(r[-1] - r[1]) for r in e.ships[0]
            ) < 0.1
        if self.page == 9:
            return (
                "Capai J Newton ≤ minimum kisi + 0,001 dengan bobot ≥ 1.",
                e.settings.weight >= 1
                and e.optim[1][0][1][-1][1] <= min(v for _, v in e.optim[0]) + 0.001,
            )
        if self.page == 5:
            return "Capai residu ≤ 0,0001 m pada keempat metode.", all(
                abs(r[-1][-1]) <= 1e-4 for _, r in e.roots
            )
        if self.page == 0:
            return (
                "Buat Euler dan RK4 sama-sama masuk dek dengan h ≥ 0,125 s.",
                abs(e.dx_ref) <= m.RADIUS
                and e.settings.h >= 0.125
                and all(abs(r[-1]) <= m.RADIUS for r in e.metrics),
            )
        if self.page == 1:
            return "Capai |residu| < 0,002 m dalam maksimal 16 pembelahan.", abs(
                e.residual
            ) < 0.002 and len(e.history) <= 16
        if self.page == 2:
            rk = next(r for r in e.series if r[0] == "RK4" and r[1] == e.settings.h)
            return "Capai galat RK4 < 1e-7 m dengan maksimal 64 evaluasi.", rk[2] < 1e-7 and rk[
                -1
            ] <= 64
        if self.page == 3:
            return (
                "Stabilkan Euler dan RK4 pada k ≥ 5 tanpa mengubah durasi.",
                e.settings.drag >= 5 and all(r[1] < 1 for r in e.stability),
            )
        return "Capai batas bawah Wilson ≥ 95% dengan maksimal 128 sampel.", e.checked[-1][
            2
        ] >= 0.95 and e.settings.samples <= 128
