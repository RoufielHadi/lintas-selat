"""Menu Lintas Selat. Gambar dan area klik memakai koordinat yang sama."""

from functools import lru_cache
from math import cos, sin
from pathlib import Path

import pygame as pg

from . import wharf
from .art import DECK, GOLD, INK, MINT, WHITE, box, drone, line, panel, sea, ship, title, txt

PAGES = ("help", "about")
MENU = ("Main", "How to Play", "About", "Exit")
MODES = ("Simulation", "Easy", "Medium", "Hard")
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
    ship(c, 440 + 58 * sin(t * 0.35), t, cos(t * 0.35), 0, DECK + round(3 * sin(t * 2)))
    drone(c, 429 + 31 * sin(t * 0.65), 129 + 4 * sin(t * 2), t, True, 3)


def menu(g, c):
    backdrop(g, c)
    if g.mode != "menu":
        overlay = pg.Surface(c.get_size(), pg.SRCALPHA)
        overlay.fill((4, 13, 32, 130))
        c.blit(overlay, (0, 0))
        panel(c, 39, 23, 562, 317, "#081327", "#081327")
        panel(c, 39, 19, 562, 317, NAVY, EDGE)
        headings = {"select": "Pilih Misi", "help": "How to Play", "about": "About"}
        box(c, MINT, 64, 36, 4, 18)
        txt(c, headings[g.mode], 78, 30, 23)
        txt(c, "LINTAS SELAT   /   11.0", 422, 37, 12, MINT)
        line(c, EDGE, 64, 63, 575, 63)
        {"select": select, "help": help_page, "about": about}[g.mode](g, c)
        panel(c, *BACK, STEEL, "#61839d")
        txt(c, "ESC  Kembali", BACK.centerx, BACK.y + 5, 13, WHITE, True)
        return
    panel(c, 33, 12, 223, 19, INK, EDGE)
    txt(c, "11.0  /  BEYOND THE HORIZON", 145, 15, 12, MINT, True)
    for x in (59, 232):
        box(c, INK, x, 141, 11, 190)
        box(c, "#a26249", x + 2, 142, 6, 190)
    title(c, 34, 35)
    from .horizon import latest

    wharf.sign(c, pg.Rect(307, 237, 167, 31), False)
    txt(c, "W  Atlas dunia", 390, 244, 14, MINT, True)
    if latest(g):
        wharf.sign(c, pg.Rect(480, 237, 125, 31), True)
        txt(c, "C  Lanjut", 542, 244, 14, INK, True)
    wharf.sign(c, pg.Rect(307, 273, 167, 40), False)
    wharf.sign(c, pg.Rect(480, 273, 125, 40), False)
    txt(c, "T  Latihan dasar", 390, 284, 14, MINT, True)
    txt(c, "A  Akademi", 542, 284, 14, GOLD, True)
    for i, (label, rect) in enumerate(zip(MENU, MAIN_RECTS)):
        focus = g.cursor == i
        wharf.sign(c, rect, focus)
        color = INK if focus else WHITE
        icon(c, i, rect.x + 18, rect.y + 8, INK if focus else MINT)
        wharf.lettering(
            c, ("Main", "Panduan", "Tentang", "Keluar")[i], rect.x + 45, rect.y + 7, color
        )
        if focus:
            x = rect.right - 23 + int(2 * sin(g.clock * 6))
            for j in range(5):
                box(c, INK, x + j, rect.centery - 5 + j, 3, 2)
                box(c, INK, x + j, rect.centery + 4 - j, 3, 2)
    box(c, INK, 0, 328, 640, 32)
    box(c, EDGE, 0, 328, 640, 1)
    txt(c, "PANAH", 34, 337, 13, MINT)
    txt(c, "Pilih", 78, 337, 13)
    txt(c, "ENTER", 141, 337, 13, MINT)
    txt(c, "Buka", 185, 337, 13)
    txt(c, "O   Pengaturan", 286, 337, 13, MINT)
    txt(c, "S   Suara " + ("mati" if g.muted else "aktif"), SOUND.centerx, 337, 13, GOLD, True)


def select(g, c):
    hints = (
        "Ulangi eksperimen dan bandingkan metode dengan Tab.",
        "Belajar muat dan terbang. Waktu bidik lebih panjang.",
        "Angin menguat. Hindari burung, kabel dan tiang.",
        "Rintangan ganda, badai dan tambahan muatan.",
    )
    for i, rect in enumerate(MODE_RECTS):
        active = i == g.cursor
        wharf.sign(c, rect, active)
        ink = INK if active else WHITE
        if i:
            for k in range(3):
                box(
                    c,
                    (INK if active else MINT) if k < i else ("#cb8a2c" if active else EDGE),
                    rect.x + 14 + k * 6,
                    rect.y + 30 - 5 * k,
                    4,
                    5 + 5 * k,
                )
        else:
            icon(c, 1, rect.x + 14, rect.y + 16, INK if active else MINT)
        wharf.lettering(c, ("Rute   " if i else "") + MODES[i], 106, rect.y + 6, ink)
        txt(c, hints[i], 106, rect.y + 25, 12, INK if active else PALE, False, False)
        txt(c, "12 level" if i else "8 upaya", 509, rect.y + 6, 13, INK if active else MINT)
    panel(c, 64, 296, 220, 28, STEEL, MINT)
    txt(c, "T   Level 00   /   Latihan", 73, 302, 13, MINT)
    txt(c, "K   Klasik", 322, 303, 13, PALE)


def help_page(g, c):
    rows = (
        (
            "01   Persiapan",
            ("← →", "Pilih peti sesuai order"),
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
            ("R / Esc", "Ulang / kembali ke menu"),
        ),
    )
    for i, (heading, *keys) in enumerate(rows):
        x, y = 64 + (i % 2) * 260, 76 + (i // 2) * 107
        panel(c, x, y, 252, 99, STEEL, EDGE)
        txt(c, heading, x + 10, y + 7, 15, GOLD)
        for j, (key, desc) in enumerate(keys):
            txt(c, key, x + 10, y + 32 + j * 20, 12, MINT)
            txt(c, desc, x + 74, y + 32 + j * 20, 12, WHITE, False, False)
    txt(c, "W Atlas   R Operasi   V Komputer   F Titipan", 64, 304, 13, WHITE)


def about(g, c):
    panel(c, 64, 76, 163, 209, STEEL, EDGE)
    box(c, MINT, 89, 87, 113, 139)
    img = portrait()
    if img is not None:
        c.blit(img, (91, 89))
    else:
        box(c, INK, 91, 89, 109, 135)
        drone(c, 145, 172, g.clock, True, 1)
    txt(c, "Roufiel Hadi", 145, 230, 18, WHITE, True)
    txt(c, "Pengembang", 145, 250, 12, MINT, True)
    txt(c, "Informatika • POLBAN", 145, 266, 12, MINT, True)
    txt(c, "Beyond the Horizon", 248, 76, 22, GOLD)
    txt(c, "Pengiriman logistik dengan drone", 249, 104, 13, MINT)
    for j, s in enumerate(
        (
            "Muat peti dan kirim ke kapal di 30",
            "pelabuhan. Antisipasi angin, burung dan",
            "ombak agar paket mendarat di zona hijau.",
        )
    ):
        txt(c, s, 249, 128 + j * 16, 14, WHITE, False, False)
    line(c, EDGE, 249, 185, 575, 185)
    txt(c, "Di balik simulasi", 249, 194, 15, MINT)
    for j, s in enumerate(
        (
            "Biseksi mencari waktu jatuh. Euler dan RK4",
            "menghitung jarak. Interpolasi melacak kapal.",
            "Newton memilih waktu lepas. Monte Carlo",
            "menaksir peluang paket masuk saat berangin.",
        )
    ):
        txt(c, s, 249, 216 + j * 16, 13, WHITE, False, False)
    txt(c, "KOMPUTASI NUMERIK   /   PYTHON + PYGAME", 64, 304, 12, PALE)
