"""Menu Lintas Selat. Gambar dan area klik memakai koordinat yang sama."""

from functools import lru_cache
from math import cos, sin
from pathlib import Path

import pygame as pg

from . import sunport as ui
from . import wharf
from .art import DECK, INK, box, drone, line, panel, sea, ship, title, txt

PAGES = ("help", "about")
MENU = ("Main", "Panduan", "Tentang", "Keluar")
MODES = ("Simulation", "Mudah", "Sedang", "Sulit")
MAIN_RECTS = tuple(pg.Rect(34, 186 + i * 35, 225, 31) for i in range(4))
MODE_RECTS = tuple(pg.Rect(64, 75 + i * 53, 512, 47) for i in range(4))
BACK = pg.Rect(461, 298, 115, 25)
SOUND = pg.Rect(510, 331, 119, 25)
PALE = "#bcd3e2"
NAVY = "#102039"
STEEL = "#1b3452"
EDGE = "#365876"
PHOTO = Path(__file__).resolve().parents[1] / "FotoPembuat.png"


@lru_cache(maxsize=1)
def portrait():
    """Bingkai profil 4:5 pada layar, tanpa mengubah foto asli."""
    try:
        source = pg.image.load(str(PHOTO))
    except (OSError, pg.error):
        return None
    w, h = source.get_size()
    unit = max(1, min(w // 4, h // 5, round(w * 0.155)))
    area = pg.Rect(
        (w - 4 * unit) // 2, max(0, min(h - 5 * unit, round(h * 0.017))), 4 * unit, 5 * unit
    )
    if not source.get_rect().contains(area):
        return None
    return pg.transform.smoothscale(source.subsurface(area), (108, 135))


def icon(c, key, x, y, color):
    """Ikon piksel dalam bidang 14 × 14."""
    if key == 0:
        for j in range(6):
            box(c, color, x + 2 + j * 2, y + 1 + j, 2, 12 - j * 2)
    elif key == 1:
        for j in (0, 8):
            pg.draw.rect(c, color, (x + j, y + 2, 7, 10), 1)
            box(c, color, x + j + 2, y + 5, 3, 1)
            box(c, color, x + j + 2, y + 8, 3, 1)
        box(c, color, x + 7, y + 3, 1, 10)
    elif key == 2:
        pg.draw.circle(c, color, (x + 7, y + 4), 3)
        box(c, color, x + 3, y + 9, 9, 4)
        box(c, color, x + 1, y + 11, 13, 3)
    else:
        line(c, color, x + 7, y, x + 7, y + 6, 2)
        for j in (1, 13):
            box(c, color, x + j - 1, y + 4, 2, 7)
        box(c, color, x + 2, y + 11, 11, 2)
        for j in (2, 11):
            box(c, color, x + j, y + 2, 2, 2)


def backdrop(g, c):
    t = g.clock
    sea(c, 0, t, t * 12)
    wharf.beacon(c, t)
    # Posisi kapal dan garis air tetap sejajar di atas papan pintasan.
    c.scroll(dy=-25)
    c.blit(c, (0, 335), (0, 310, 640, 25))
    ship(c, 409 + 47 * sin(t * 0.35), t, cos(t * 0.35), 0, DECK - 25 + round(3 * sin(t * 2)))
    drone(c, 429 + 31 * sin(t * 0.65), 124 + 4 * sin(t * 2), t, True, 3)


SHORTCUTS = (
    (pg.Rect(307, 237, 167, 31), pg.K_w, "W   Atlas dunia"),
    (pg.Rect(480, 237, 125, 31), pg.K_c, "C   Lanjut"),
    (pg.Rect(307, 273, 167, 40), pg.K_t, "T   Latihan dasar"),
    (pg.Rect(480, 273, 125, 40), pg.K_a, "A   Akademi"),
    (pg.Rect(307, 195, 298, 34), pg.K_l, "L   Laboratorium numerik"),
)
TRAIN = pg.Rect(64, 296, 220, 28)
CLASSIC = pg.Rect(301, 296, 132, 28)
SETTINGS = pg.Rect(278, 330, 172, 29)


def menu(g, c):
    backdrop(g, c)
    hover = getattr(g, "hover", (-1, -1))
    if g.mode != "menu":
        headings = {
            "select": "Pilih perjalanan",
            "help": "Panduan pilot",
            "about": "Tentang permainan",
        }
        ui.sheet(c, (39, 19, 562, 317), headings[g.mode])
        {"select": select, "help": help_page, "about": about}[g.mode](g, c)
        ui.sign(c, BACK, "Esc  Kembali", BACK.collidepoint(hover), 12, "red")
        return
    from .horizon import latest

    ui.flags(c, g.clock)
    panel(c, 33, 9, 226, 21, ui.CORAL, ui.COCOA)
    txt(c, "16.0   EKSPEDISI MARITIM", 146, 13, 12, ui.PAPER, True)
    title(c, 34, 35)
    for x in (59, 232):
        box(c, ui.COCOA, x, 174, 11, 158)
        box(c, "#db8751", x + 2, 175, 6, 158)
    for i, (r, k, label) in enumerate(SHORTCUTS):
        if k == pg.K_c and not latest(g):
            continue
        ui.sign(c, r, label, r.collidepoint(hover), 14, ("sea", "red", "sand", "sand", "sand")[i])
    for i, (label, r) in enumerate(zip(MENU, MAIN_RECTS)):
        focus = g.cursor == i
        ink = ui.enamel(c, r, focus, ("sea", "sand", "sand", "red")[i])
        icon(c, i, r.x + 17, r.y + 7, ui.PINE if not focus and i in (1, 2) else ink)
        wharf.lettering(c, label, r.x + 46, r.y + 7, ink)
        if focus:
            x = r.right - 27 + int(2 * sin(g.clock * 6))
            for j in range(5):
                box(c, ink, x + j, r.centery - 6 + j, 3, 2)
                box(c, ink, x + j, r.centery + 3 - j, 3, 2)
    box(c, ui.COCOA, 0, 328, 640, 32)
    box(c, ui.BRASS, 0, 328, 640, 2)
    txt(c, "↑ ↓  Pilih      Enter  Buka", 35, 337, 13, ui.PAPER)
    for r, label in (
        (SETTINGS, "O   Pengaturan"),
        (SOUND, "S   Suara " + ("mati" if g.muted else "aktif")),
    ):
        txt(c, label, r.centerx, 337, 13, ui.SUN if r.collidepoint(hover) else ui.PAPER, True)


def select(g, c):
    hints = (
        "Bandingkan metode numerik dan amati galat.",
        "Angin ringan dan waktu bidik lebih panjang.",
        "Manuver lebih cepat di antara rintangan.",
        "Badai, muatan ekstra dan dua rintangan.",
    )
    for i, r in enumerate(MODE_RECTS):
        active = i == g.cursor
        ink = ui.enamel(c, r, active, "sand")
        accent = ui.COCOA if active else (ui.PINE, ui.TEAL, "#97510e", ui.CORAL)[i]
        if i:
            for k in range(3):
                box(
                    c,
                    accent if k < i else "#d8ab70",
                    r.x + 17 + k * 6,
                    r.y + 30 - 5 * k,
                    4,
                    5 + 5 * k,
                )
        else:
            icon(c, 1, r.x + 16, r.y + 15, accent)
        wharf.lettering(c, ("Simulasi", "Mudah", "Sedang", "Sulit")[i], 112, r.y + 7, ink)
        txt(c, hints[i], 112, r.y + 24, 12, ink)
        done = sum(f"{i}-{n}" in g.stars for n in range(30))
        txt(c, f"{done}/30 level" if i else "8 upaya", 474, r.y + 8, 13, accent)
        if i:
            box(c, "#dbac6b", 474, r.y + 28, 81, 4)
            box(c, accent, 474, r.y + 28, round(done * 81 / 30), 4)
    ui.sign(c, TRAIN, "T   Latihan dasar", TRAIN.collidepoint(g.hover))
    if g.cursor:
        ui.sign(c, CLASSIC, "K   Klasik", CLASSIC.collidepoint(g.hover))


def help_page(g, c):
    rows = (
        (
            "01   Persiapan",
            ("← →", "Cocokkan peti"),
            ("Enter", "Muat lalu terbang"),
            ("V", "Komputer & kontrak"),
        ),
        (
            "02   Penerbangan",
            ("← →", "Rem atau percepat"),
            ("Spasi", "Lepas di zona hijau"),
            ("↑ ↓ / J", "Manuver / darurat"),
        ),
        (
            "03   Bantuan",
            ("C / T", "Alat / kapal konvoi"),
            ("P / F2", "Jeda / suara"),
            ("B / M", "Baterai / pulang manual"),
        ),
        (
            "04   Hasil",
            ("V / L", "Analisis / latihan"),
            ("Enter", "Kembali / level baru"),
            ("I di peta", "Ekspedisi / pengiriman"),
        ),
    )
    for i, (heading, *keys) in enumerate(rows):
        x, y = 64 + (i % 2) * 260, 76 + (i // 2) * 107
        panel(c, x, y, 252, 99, "#fffae6", ui.BRASS)
        txt(c, heading, x + 10, y + 7, 15, ui.CORAL)
        for j, (key, desc) in enumerate(keys):
            txt(c, key, x + 10, y + 32 + j * 20, 12, ui.PINE)
            txt(c, desc, x + 74, y + 32 + j * 20, 12, ui.COCOA, False, True)
    txt(c, "W Atlas   R Operasi   V Komputer   N Prioritas   H HUD", 64, 304, 13, ui.COCOA)


def about(g, c):
    panel(c, 64, 76, 163, 209, "#fffae6", ui.BRASS)
    box(c, ui.PINE, 89, 87, 113, 139)
    img = portrait()
    if img is not None:
        c.blit(img, (91, 89))
    else:
        box(c, INK, 91, 89, 109, 135)
        drone(c, 145, 172, g.clock, True, 1)
    txt(c, "Roufiel Hadi", 145, 230, 18, ui.COCOA, True)
    txt(c, "Pengembang", 145, 250, 12, ui.PINE, True)
    txt(c, "Informatika • POLBAN", 145, 266, 12, ui.PINE, True)
    txt(c, "Ports of the World", 248, 76, 22, ui.CORAL)
    txt(c, "Pengiriman logistik dengan drone", 249, 104, 13, ui.PINE)
    for j, s in enumerate(
        (
            "Muat peti dan kirim ke kapal di 30",
            "pelabuhan. Antisipasi angin, burung dan",
            "ombak agar paket mendarat di zona hijau.",
        )
    ):
        txt(c, s, 249, 128 + j * 16, 14, ui.COCOA, False, False)
    line(c, ui.BRASS, 249, 185, 575, 185)
    txt(c, "Di balik simulasi", 249, 194, 15, ui.PINE)
    for j, s in enumerate(
        (
            "Biseksi mencari waktu jatuh. Euler dan RK4",
            "menghitung jarak. Interpolasi melacak kapal.",
            "Newton memilih waktu lepas. Monte Carlo",
            "menaksir peluang paket masuk saat berangin.",
        )
    ):
        txt(c, s, 249, 216 + j * 16, 13, ui.COCOA, False, False)
    txt(c, "KOMPUTASI NUMERIK   /   PYTHON + PYGAME", 64, 304, 12, ui.COCOA)
