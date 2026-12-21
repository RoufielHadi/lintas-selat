"""Tampilan piksel, telemetri, serta grafik perbandingan per penerbangan."""

from math import cos, sin

import pygame as pg

from .art import (
    DECK,
    GOLD,
    INK,
    MINT,
    RED,
    WHITE,
    box,
    drone,
    line,
    panel,
    parcel,
    sea,
    ship,
    title,
    txt,
)
from .model import RADIUS

MODES = ("Simulation", "Easy", "Normal", "Hard")
MENU = ("Main", "How to Play", "About", "Exit")
PAGES = {
    "help": [
        (
            "01   Main > Simulation atau Adventure",
            "Atur laju dan tinggi dengan panah. Enter untuk terbang.",
        ),
        (
            "02   Spasi melepas paket sebelum 8 detik",
            "Antarkan ke tiga zona hijau. Batas meleset 1,5 meter.",
        ),
        ("03   Adventure", "Tahan panah untuk akselerasi, rem, naik atau turun."),
        ("04   Saat persiapan", "M metode, E langkah, B toleransi, C parasut, Q hambatan."),
        ("05   Saat terbang", "P jeda, H bantuan, S suara. Hard tanpa bantuan."),
        ("06   Setelah tiba", "Tab grafik, F statistik, Enter lanjut, R ulang, Esc menu."),
    ],
    "about": [
        ("Lintas Selat  /  Edisi 2.0", "Roufiel Hadi  •  Teknik Informatika, POLBAN"),
        ("Navigasi", "Newton mencari waktu lepas. Interpolasi melacak kapal."),
        ("Fisika", "Biseksi mendeteksi dek. Euler dan RK4 memprediksi jarak."),
        ("Cuaca", "Monte Carlo memperkirakan risiko angin di Simulation."),
        ("Sumber", "Morales (2011), Sikorski (1982), Yang dkk. (2026)."),
        ("Aset orisinal  /  MIT", "Grafis Pygame dan audio sintetis. S untuk suara."),
    ],
}


def menu(self, c):
    t = self.clock
    sea(c, 0, t, t * 12)
    ship(c, 442 + 65 * sin(t * 0.35), t, cos(t * 0.35), 0, DECK + round(3 * sin(t * 2)))
    drone(c, 429 + 31 * sin(t * 0.65), 129 + 4 * sin(t * 2), t, True, 3)
    if self.mode == "select":
        select(self, c)
        return
    if self.mode in PAGES:
        panel(c, 49, 19, 542, 322)
        txt(c, "HOW TO PLAY" if self.mode == "help" else "ABOUT", 76, 33, 22, GOLD)
        for i, (a, b) in enumerate(PAGES[self.mode]):
            txt(c, a, 76, 68 + i * 40, 13, MINT)
            txt(c, b, 76, 84 + i * 40, 13, WHITE, False, False)
        txt(c, "ESC   Kembali ke menu", 76, 312, 13, GOLD)
        return
    txt(c, "D R O N E   /   D E L I V E R Y", 42, 19, 12, MINT)
    title(c, 40, 41)
    for i, label in enumerate(MENU):
        on = self.cursor == i
        y = 197 + 31 * i
        panel(c, 39, y, 214, 27, GOLD if on else INK, WHITE if on else "#55667b")
        txt(c, label, 68, y + 5, 15, INK if on else WHITE)
        if on:
            txt(c, ">", 49 + int(2 * sin(t * 6)), y + 5, 15, INK)
            txt(c, "ENTER", 204, y + 7, 11, INK)
    panel(c, 36, 331, 340, 20)
    txt(c, "PANAH   Pilih      ENTER   Buka      ESC   Keluar", 40, 334, 12, WHITE)

    panel(c, 487, 330, 132, 21)
    txt(c, "S  SUARA " + ("MATI" if self.muted else "AKTIF"), 551, 334, 12, GOLD, True)


def select(g, c):
    panel(c, 68, 27, 504, 304)
    txt(c, "PILIH MISI", 91, 42, 22, GOLD)
    txt(c, "SIMULASI  /  ADVENTURE", 384, 50, 12, MINT)
    for i, (a, b) in enumerate(
        [
            ("Simulation", "Eksperimen berulang, demo dan panduan Newton."),
            ("Adventure   /   Easy", "8 paket, angin tetap, bantuan lengkap."),
            ("Adventure   /   Normal", "6 paket, ombak, hembusan dan bantuan terbatas."),
            ("Adventure   /   Hard", "4 paket, angin dinamis, ombak tinggi, tanpa bantuan."),
        ]
    ):
        y = 79 + 51 * i
        focus = g.cursor == i
        panel(c, 86, y, 468, 46, GOLD if focus else "#193251")
        txt(c, a, 101, y + 4, 16, INK if focus else MINT)
        txt(c, b, 101, y + 24, 13, INK if focus else WHITE)
    txt(c, "PANAH   Pilih      ENTER   Mulai      ESC   Kembali", 320, 296, 13, WHITE, True)


def stats(g, c):
    panel(c, 99, 53, 442, 218)
    txt(
        c,
        {"win": "MISI SELESAI", "lose": "MISI GAGAL", "result": "STATISTIK"}[g.mode],
        118,
        64,
        18,
        GOLD,
    )
    txt(c, MODES[g.choice], 437, 66, 14, MINT)
    num = sum(bool(p) for _, _, _, p in g.history)
    txt(
        c,
        f"{num}/{len(g.history)} masuk    Akurasi {num / len(g.history):.0%}    Skor {g.score}",
        118,
        88,
        14,
    )
    txt(c, "RUTE                 LEPAS       SELISIH     POIN", 118, 110, 13, MINT)
    for i, (level, release, offset, score) in enumerate(g.history):
        from .model import ROUTES

        row = f"{ROUTES[level].name:18}  "
        row += (
            f"{release:5.2f} s     {offset:+6.2f} m    {score:3}"
            if release is not None
            else "Tidak dilepas              0"
        )
        txt(c, row, 118, 126 + i * 14, 12, WHITE if score else RED)
    msg = f"Rekor {g.best_score}" if g.saved else "Rekap penerbangan"
    txt(c, msg, 118, 246, 13, GOLD)
    txt(c, "F  Tutup", 452, 246, 13, MINT)


def comparison(g, c):
    panel(c, 53, 51, 534, 222)
    txt(c, "PREDIKSI DAN KONTAK", 70, 61, 16, GOLD)
    txt(c, "Selisih pusat dek (m)", 405, 64, 12, MINT)
    rows = [*g.chart, g.flight]
    offsets = [q.offset(g.route, g.release) for q in rows]
    span = max(2, max(abs(d) for d in offsets) * 1.12)
    scale = 146 / span
    box(c, "#1c4751", 381 - 1.5 * scale, 91, 3 * scale, 77)
    line(c, WHITE, 381, 89, 381, 171)
    for i, (label, d) in enumerate(zip(("Euler", "RK4", "Kontak"), offsets)):
        y = 95 + 26 * i
        color = MINT if abs(d) <= RADIUS else RED
        txt(c, f"{label:7} {d:+7.3f}", 70, y, 14, color)
        box(c, color, 381 + min(0, d) * scale, y + 3, max(2, abs(d) * scale), 9)
    txt(c, "-1,5      Zona hijau = masuk      +1,5", 381, 173, 11, MINT, True)
    a, b = g.chart
    txt(c, f"T prediksi {a.t:.5f} s    T kontak {g.flight.t:.5f} s", 70, 195, 13)
    txt(
        c,
        f"Galat jarak pada T prediksi   Euler {g.chart_errors[0]:.2e}   RK4 {g.chart_errors[1]:.2e} m",
        70,
        215,
        12,
    )
    if g.mode == "drop":
        progress = (g.elapsed - g.release) / g.flight.t
        box(c, "#244662", 70, 240, 485, 5)
        box(c, MINT, 70, 240, 485 * progress, 5)
        txt(
            c,
            f"Jarak saat ini {g.flight.point(g.elapsed - g.release)[0]:.2f} m     TAB Tutup",
            70,
            248,
            12,
            GOLD,
        )
    else:
        txt(c, "Skor memakai kontak RK4 terperinci.   TAB   Tutup", 70, 241, 13, GOLD)


def cargo(c, x, y, t, chute):
    if chute:
        w = min(15, round(t * 35))
        if w > 1:
            for side in (-1, 1):
                line(c, WHITE, x, y - 4, x + side * w, y - w - 6)
            for j in range(-w, w + 1):
                top = y - w - 6 - int((w * w - j * j) ** 0.5 * 0.58)
                box(c, RED if (j + w) // 5 % 2 else WHITE, x + j, top, 1, y - w - 4 - top)
    sprite = pg.Surface((16, 16), pg.SRCALPHA)
    parcel(sprite, 8, 8)
    sprite = pg.transform.rotate(sprite, (7 if chute else 25) * sin(t * 5))
    c.blit(sprite, sprite.get_rect(center=(x, y)))


def scene(g, c):
    r, q, t = g.route, g.flight, g.elapsed
    sx = r.ship(t)
    dx = g.x if g.release is None else g.x + g.live.speed * (t - g.release)
    camera = min(dx * 0.8 - 23, sx - 16)
    if g.release is not None:
        px, py = q.point(t - g.release)
        px += g.x
        camera = max(camera, px - 91)

    def screen(v):
        return round((v - camera) * 6)

    sea(c, g.level, g.clock, camera * 6)
    deck = DECK - round(g.weather.deck(t) * 6)
    ship(c, screen(sx), g.clock, r.positions[1] - r.positions[0], g.level, deck)
    wind = g.wind + g.weather.breeze(t)
    for j in range(9):
        if abs(wind) > 0.2:
            x = (
                j * 143 + g.clock * 18 * g.wind - camera * 6 + sin(t * 2) * g.weather.swing * 6
            ) % 675 - 20
            line(c, "#fff1cf", x, 78 + j * 15, x + wind * 2, 78 + j * 15)
    body = pg.Surface((78, 64), pg.SRCALPHA)
    drone(body, 39, 32, g.clock, g.release is None)
    body = pg.transform.rotate(body, -g.tilt)
    c.blit(body, body.get_rect(center=(screen(dx), DECK - 5 - round(g.live.altitude * 6))))
    if g.release is not None:
        for j in range(0, 24, 2):
            s = q.t * j / 24
            if s > t - g.release:
                break
            x, y = q.point(s)
            box(c, WHITE, screen(g.x + x), DECK - y * 6 - 5, 2, 2)
        x, y = screen(px), round(DECK - py * 6) - 5
        if g.mode == "drop":
            cargo(c, x, y, t - g.release, g.cfg.chute)
        else:
            afloat = abs(g.offset) > 12
            if not afloat or g.fx < 0.36:
                parcel(c, x, y + round(18 * (g.fx / 0.36) ** 2) if afloat else y)
            if g.fx < 1:
                for j in range(26):
                    a = g.fx
                    box(
                        c,
                        (GOLD, MINT, WHITE)[j % 3] if g.hit else "#9feeff",
                        x + sin(j * 13) * a * 42,
                        deck - a * (40 + j * 3) + 108 * a * a,
                        2,
                        3,
                    )
    panel(c, 8, 6, 624, 40)
    fields = [
        (20, MODES[g.choice].upper(), r.name),
        (159, "DEK", f"{sx:.1f} m"),
        (247, "ANGIN", f"{wind:+.1f} m/s"),
        (352, "PAKET", g.left),
        (415, "SKOR", g.score),
        (483, "DAYA", f"{g.battery:.0f}%" if g.adventure else "∞"),
        (558, "WAKTU", f"{t:.2f} s"),
    ]
    for x, a, b in fields:
        txt(c, a, x, 10, 11, MINT)
        txt(c, b, x, 23, 14)
    if g.adventure:
        box(c, RED if g.battery < 20 else MINT, 10, 45, 620 * g.battery / 100, 2)


def draw(g, c):
    if g.mode in ("menu", "select", *PAGES):
        menu(g, c)
        return
    scene(g, c)
    cfg = g.live
    panel(c, 8, 278, 624, 76)
    if g.mode == "ready":
        txt(
            c,
            f"{cfg.speed} m/s   {cfg.altitude} m   {cfg.method}   h {cfg.h} s   ε {cfg.tol:g} s   "
            + ("Kuadratik" if cfg.quadratic else "Linear")
            + ("   Parasut" if cfg.chute else "   Bebas"),
            20,
            285,
            13,
            MINT,
        )
        txt(
            c,
            "Panah: laju/tinggi   M Metode   E Langkah   B Toleransi   Q Drag   C Parasut",
            20,
            306,
            12,
        )
        msg = "ENTER Terbang    S Suara    ESC Menu"
        if not g.adventure:
            msg += (
                "    G Angin "
                + ("acak" if g.gust else "tetap")
                + ("    D Demo" if g.level == 0 else "")
            )
        txt(c, msg, 20, 327, 13, GOLD)
    elif g.mode == "run":
        if g.adventure:
            delta = g.prediction.offset(g.route, g.elapsed)
            tip = "Tanpa bantuan"
            if g.guide:
                tip = (
                    f"Selisih {delta:+.2f} m"
                    if g.choice == 1
                    else (
                        "Terlalu awal"
                        if delta < -1.5
                        else "Terlambat"
                        if delta > 1.5
                        else "Dek dekat"
                    )
                )
            txt(
                c,
                f"Laju {cfg.speed:.1f} m/s     Tinggi {cfg.altitude:.1f} m     {tip}",
                20,
                286,
                15,
                MINT,
            )
            txt(c, "Tahan panah: akselerasi / rem / naik / turun", 20, 307, 13)
        else:
            msg = (
                f"Lepas {g.best:.3f} s    Prediksi {g.estimated:.3f} s    Risiko angin: masuk {g.chance():.0%}"
                if g.guide
                else "Panduan nonaktif"
            )
            txt(c, msg, 20, 286, 14, MINT)
            box(c, "#385070", 22, 311, 590, 6)
            if g.guide:
                for j in range(295):
                    if abs(g.nominal.offset(g.route, j * 8 / 295)) <= RADIUS:
                        box(c, MINT, 22 + 2 * j, 310, 2, 8)
            box(c, WHITE, 21 + 590 * g.elapsed / 8, 306, 3, 16)
        txt(
            c,
            "DEMO   Otomatis pada 2,625 s" if g.demo else "SPASI   Lepas paket",
            20,
            328,
            14,
            GOLD,
        )
        txt(c, "P Jeda   S Suara   ESC Menu", 410, 328, 13)
    elif g.mode == "drop":
        q = g.flight
        txt(c, f"Paket mengudara    {g.elapsed - g.release:.2f} / {q.t:.3f} s", 20, 286, 15, MINT)
        txt(
            c,
            f"Prediksi {cfg.method}   {g.prediction.t:.4f} s      Kontak   {q.t:.4f} s",
            20,
            306,
            13,
        )
        txt(c, "TAB Grafik    P Jeda    ESC Menu", 20, 327, 13, GOLD)
    else:
        note = g.reason or ("Tepat sasaran" if g.hit else "Meleset")
        txt(c, note, 21, 285, 16, MINT if g.hit else RED)
        if g.release is not None:
            txt(c, f"Selisih {g.offset:+.3f} m   Lepas {g.release:.3f} s", 238, 286, 14)
            txt(
                c,
                f"Paket {g.x + g.flight.distance:.3f} m    Dek {g.route.ship(g.elapsed):.3f} m    TAB Grafik",
                21,
                307,
                13,
            )
        txt(
            c,
            "ENTER "
            + ("Lanjut" if g.mode == "result" else "Menu")
            + "    F Statistik    R Ulang    ESC Menu",
            21,
            329,
            13,
            GOLD,
        )
        if g.summary:
            stats(g, c)
    if g.compare:
        comparison(g, c)
    if g.paused:
        panel(c, 176, 144, 288, 49)
        txt(c, "JEDA    P untuk melanjutkan", 320, 159, 16, GOLD, True)
