"""Elemen pelabuhan dan huruf navigasi buatan sendiri."""

from math import sin

import pygame as pg

from .art import GOLD, INK, MINT, WHITE, box, line, panel, txt

# Baris huruf kapital 5 x 7, dari atas ke bawah.
ROWS = dict(
    zip(
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
        (
            (14, 17, 17, 31, 17, 17, 17),
            (30, 17, 17, 30, 17, 17, 30),
            (15, 16, 16, 16, 16, 16, 15),
            (30, 17, 17, 17, 17, 17, 30),
            (31, 16, 16, 30, 16, 16, 31),
            (31, 16, 16, 30, 16, 16, 16),
            (15, 16, 16, 23, 17, 17, 14),
            (17, 17, 17, 31, 17, 17, 17),
            (14, 4, 4, 4, 4, 4, 14),
            (7, 2, 2, 2, 2, 18, 12),
            (17, 18, 20, 24, 20, 18, 17),
            (16, 16, 16, 16, 16, 16, 31),
            (17, 27, 21, 21, 17, 17, 17),
            (17, 25, 25, 21, 19, 19, 17),
            (14, 17, 17, 17, 17, 17, 14),
            (30, 17, 17, 30, 16, 16, 16),
            (14, 17, 17, 17, 21, 18, 13),
            (30, 17, 17, 30, 20, 18, 17),
            (15, 16, 16, 14, 1, 1, 30),
            (31, 4, 4, 4, 4, 4, 4),
            (17, 17, 17, 17, 17, 17, 14),
            (17, 17, 17, 17, 17, 10, 4),
            (17, 17, 17, 21, 21, 27, 17),
            (17, 17, 10, 4, 10, 17, 17),
            (17, 17, 10, 4, 4, 4, 4),
            (31, 1, 2, 4, 8, 16, 31),
        ),
    )
)


def lettering(c, label, x, y, color):
    for char in label.upper():
        for row, bits in enumerate(ROWS.get(char, ())):
            for a in range(5):
                if bits & 16 >> a:
                    box(c, color, x + 2 * a, y + 2 * row, 2, 2)
        x += 8 if char == " " else 12


def sign(c, r, focus):
    x, y, w, h = r
    panel(c, x, y + 2, w, h, "#4d3440", INK)
    panel(c, x, y, w, h - 3, "#ffbc51" if focus else "#236075", "#fff1b5" if focus else "#65b5b4")
    box(c, "#ffda82" if focus else "#34778a", x + 3, y + 3, w - 6, 7)
    box(c, "#b36943" if focus else "#193950", x + 3, y + h - 7, w - 6, 3)
    for u in (x + 6, x + w - 10):
        box(c, INK, u, y + h // 2 - 2, 4, 4)
        box(c, WHITE, u, y + h // 2 - 2, 2, 2)


def beacon(c, t):
    # Mercusuar tanjung dan ombak.
    for x in (296, 577):
        y = 206 if x == 577 else 252
        for j in range(6):
            u = x + 9 * j
            box(c, "#21374c", u, y + 30 - j % 3 * 4, 10, 22)
    x = 574
    box(c, INK, x - 26, 228, 56, 25)
    box(c, "#52606a", x - 24, 229, 47, 5)
    for j in range(90):
        width = 9 + j // 12
        box(c, INK, x - width - 2, 141 + j, 2 * width + 4, 1)
        box(c, WHITE if j // 18 % 2 == 0 else "#e9684b", x - width, 141 + j, width * 2, 1)
        box(c, "#b88a74" if j // 18 % 2 == 0 else "#aa4645", x + 3, 141 + j, width - 3, 1)
    for k in range(3):
        box(c, INK, x - 4, 151 + k * 24, 4, 8)
    box(c, INK, x - 18, 136, 36, 6)
    box(c, INK, x - 11, 118, 22, 18)
    box(c, GOLD, x - 8, 121, 16, 12)
    box(c, WHITE, x - 4, 121, 7, 12)
    pg.draw.polygon(c, "#9f4543", [(x - 16, 118), (x, 105), (x + 16, 118)])
    line(c, INK, x, 105, x, 95, 2)
    box(c, GOLD, x - 1, 94, 4, 3)
    beam = pg.Surface((640, 360), pg.SRCALPHA)
    u = x + 190 * sin(t * 0.75)
    pg.draw.polygon(beam, (255, 240, 170, 53), [(x, 126), (u, 96), (u, 149)])
    c.blit(beam, (0, 0))
    for j in range(10):
        box(c, "#f4c479", x + sin(j + t * 3) * 4, 258 + j * 3, 10 - j, 1)


def dockhand(c, g, a):
    u = 45 + 110 * min(1, a * 2)
    # Petugas dengan pelindung kepala dan rompi reflektif.
    box(c, INK, u - 6, 200, 12, 19)
    for side in (-1, 1):
        box(c, INK, u + side * 4 - 2, 217 + 2 * sin(24 * a) * side, 5, 6)
    box(c, "#ea7940", u - 5, 204, 11, 11)
    box(c, WHITE, u - 5, 210, 11, 2)
    box(c, "#d68e64", u - 4, 195, 9, 8)
    box(c, INK, u + 2, 197, 2, 2)
    box(c, GOLD, u - 6, 191, 12, 5)
    box(c, WHITE, u - 6, 195, 15, 1)
    line(c, GOLD, u + 4, 206, u + 13, 207 - round(a * 10), 3)
    for x in (16, 318):
        box(c, INK, x, 200, 10, 30)
        box(c, MINT if g.mode == "load" and a > 0.62 else GOLD, x + 2, 202, 6, 6)
        for j in range(3):
            box(c, WHITE, x + 1, 212 + j * 6, 8, 2)
    for j in range(7):
        x = 28 + j * 44
        box(c, "#653f41", x, 231, 3, 4)
        box(c, "#ffc27a", x + 3, 231, 17, 1)


def telemetry(c, g, t):
    from . import sunport as ui

    for x, w in [(7, 182), (193, 131), (328, 86), (418, 86), (508, 125)]:
        panel(c, x, 3, w, 26, ui.PINE if x != 7 else ui.TEAL, ui.BRASS)
    txt(c, g.route.name, 15, 9, 13, WHITE)
    txt(
        c,
        f"{g.leg}/{g.mission.total - int(g.expedition and g.mission.index % 3 == 2)}",
        151,
        9,
        13,
        GOLD,
    )
    wind = g.wind + g.weather.breeze(t)
    for j in range(3):
        box(c, MINT, 203 + j * 2, 11 + 4 * j, 13 - j * 2, 2)
    txt(c, f"{'→' if wind >= 0 else '←'} {abs(wind):.1f} m/s", 223, 9, 12)
    txt(c, f"↑ {g.live.altitude:.1f} m", 337, 9, 12, GOLD)
    left = max(0, g.deadline - (g.elapsed if g.release is None else g.release))
    pg.draw.circle(c, WHITE, (432, 16), 7, 1)
    line(c, WHITE, 432, 16, 432, 11)
    line(c, WHITE, 432, 16, 436, 16)
    txt(c, f"{left:.1f} s", 447, 9, 12, GOLD if left < 2 else WHITE)
    from .ports import low_power

    frac = g.battery / g.capacity
    box(c, WHITE, 519, 10, 44, 12)
    box(c, WHITE, 563, 13, 3, 6)
    box(c, INK, 521, 12, 40, 8)
    box(c, "#ff7251" if low_power(g) else MINT, 521, 12, round(40 * frac), 8)
    txt(c, f"{frac:.0%}", 576, 9, 13)
