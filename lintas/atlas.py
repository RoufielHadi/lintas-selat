"""Peta pesisir pixel, enam wilayah Ports of the World."""

from base64 import b64decode
from functools import lru_cache
from math import cos, pi, sin
from zlib import decompress

import pygame as pg

from .art import GOLD, INK, MINT, WHITE, box, line, panel, txt
from .controls import button
from .delivery import GOALS, TITLES
from .geodata import GRIDS, LAYERS
from .voyage import (
    CELLS,
    COUNTRIES,
    GO,
    NAV,
    REGION,
    REGIONS,
    SKY,
    Mission,
    group,
    port_pixel,
    region,
)


@lru_cache(maxsize=6)
def chart(asia):
    size = GRIDS[asia][:2]
    return pg.image.frombytes(decompress(b64decode(LAYERS[asia])), size, "RGB")


def map_screen(g, c, star):
    from .dispatch import rank
    from .express import fleet

    asia = g.cursor >= 12
    indices = group(g.cursor)
    area = region(g.cursor)
    m = Mission(g.choice, g.cursor)
    saved = g.checkpoints.get(m.code)
    story = saved.get("expedition") is True if isinstance(saved, dict) else g.journey
    loads = f"{m.total - 1} peti + operasi" if story and g.cursor % 3 == 2 else f"{m.total} peti"
    c.fill("#14554f")
    box(c, "#ffde91", 0, 315, 640, 45)
    box(c, "#b76732", 0, 315, 640, 3)
    button(c, REGION, "TAB   " + (REGIONS[(area + 1) % 6] + " →"), True)
    txt(
        c,
        REGIONS[area].upper() + "  /  " + ("", "Mudah", "Sedang", "Sulit")[g.choice],
        176,
        10,
        16,
        GOLD,
    )
    total = sum(g.stars.get(f"{g.choice}-{k}", 0) for k in indices)
    star(c, 360, 18, GOLD)
    txt(c, f"   {total}/{len(indices) * 3}   #{g.seed}", 360, 11, 14, WHITE)
    txt(c, f"L  Kantor  •  {rank(g)}", 15, 38, 12, MINT)
    txt(c, "Z  Zoom", 262, 38, 12, GOLD)
    button(c, pg.Rect(473, 6, 74, 24), "W Atlas", False, 12)
    button(c, pg.Rect(551, 6, 80, 24), "R Operasi", g.unlocked(g.cursor), 12)
    fleet(g, c)
    c.blit(chart(area), (8, 57))
    # Hanya ruas menuju pelabuhan terpilih, tanpa jaring garis menutupi pulau.
    if g.cursor > indices.start:
        a, b = map(pg.Vector2, (port_pixel(g.cursor - 1), port_pixel(g.cursor)))
        for i in range(0, int(a.distance_to(b)), 6):
            t = i / a.distance_to(b)
            p = a.lerp(b, t)
            box(c, GOLD, p.x, p.y - 10 * sin(t * pi), 3, 2)
        phase = g.clock * 0.18 % 1
        u, v = a.lerp(b, phase)
        v -= 10 * sin(phase * pi)
        box(c, INK, u - 6, v - 2, 13, 5)
        box(c, WHITE, u - 4, v - 1, 9, 2)
        box(c, GOLD, u - 1, v - 5, 3, 11)
    for i in indices:
        x, y = CELLS[i].center
        px, py = port_pixel(i)
        line(c, WHITE, x, y, px, py, 2)
        active = i == g.cursor
        color = (
            GOLD
            if active
            else MINT
            if f"{g.choice}-{i}" in g.stars
            else WHITE
            if g.unlocked(i)
            else "#a6becc"
        )
        if active:
            pg.draw.circle(c, GOLD, (x, y), 13 + round(sin(g.clock * 5)), 1)
        if not g.unlocked(i):
            pg.draw.rect(c, INK, (x - 10, y - 10, 21, 21))
        if f"{g.choice}-{i}" in g.stars:
            pg.draw.line(c, MINT, (x - 6, y + 11), (x + 6, y + 11), 2)
        pg.draw.circle(c, INK, (x, y), 10)
        pg.draw.circle(c, color, (x, y), 8)
        txt(c, str(i + 1), x, y - 7, 12, INK, True)
    for u, v in [(376, 89)] if asia else [(592, 91)]:
        txt(c, "N", u, v - 24, 12, WHITE, True)
        for a in range(4):
            ang = a * pi / 2
            pg.draw.polygon(
                c,
                WHITE if a == 0 else "#6da9b1",
                [
                    (u + 12 * sin(ang), v - 12 * cos(ang)),
                    (u + 3 * cos(ang), v + 3 * sin(ang)),
                    (u - 3 * cos(ang), v - 3 * sin(ang)),
                ],
            )
    if asia:
        panel(c, 414, 57, 218, 258, "#174741", "#ffca43")
        txt(c, COUNTRIES[g.cursor - 12].upper(), 428, 70, 13, MINT)
        txt(c, f"{g.cursor + 1}  {m.port[0]}", 428, 91, 18, GOLD)
        txt(c, TITLES[g.cursor], 428, 121, 14)
        txt(c, f"{SKY[m.sky]}  •  {loads}", 428, 144, 13)
        txt(c, f"Angin {m.port[5] * (0.6 + 0.2 * g.choice):+.1f} m/s", 428, 165, 13, MINT)
        import textwrap

        for j, row in enumerate(textwrap.wrap(GOALS[g.cursor], 26)):
            txt(c, row, 428, 193 + j * 16, 12)
        codes = "SG TH VN PH KR JP PT NL FI US PA BR MA SN ZA AU AU AU".split()
        for i in indices:
            label = codes[i - 12]
            x, y = CELLS[i].center
            tx = x + 12 if x < 347 else x - 30
            box(c, INK, tx - 1, y - 7, 17, 13)
            txt(c, label, tx, y - 7, 12, WHITE)
    else:
        panel(c, 8, 230, 624, 85, "#174741", "#ffca43")
        txt(c, f"{g.cursor + 1:02}  {m.port[0]}", 22, 238, 17, GOLD)
        txt(c, f"{TITLES[g.cursor]}  /  {SKY[m.sky]}  /  {loads}", 22, 261, 13, MINT)
        txt(c, GOALS[g.cursor], 22, 284, 13)
        txt(c, "SAMUDRA HINDIA", 40, 200, 12, "#88bfca")
        txt(c, "PASIFIK", 536, 121, 12, "#88bfca")
        txt(c, f"Reputasi {sum(g.stars.values())}/270", 304, 240, 13, MINT)
    from .expedition import SWITCH

    label = f"Bab {g.cursor // 3 + 1} • {g.cursor % 3 + 1}/3" if story else "Pengiriman"
    button(c, SWITCH, ("• " if isinstance(saved, dict) else "I ") + label, story, 12)
    if g.zoom:
        inset = pg.Rect(0, 0, 99, 65)
        px, py = port_pixel(g.cursor)
        inset.center = px - 8, py - 57
        inset.clamp_ip(chart(area).get_rect())
        panel(c, 193, 80, 310, 225)
        c.blit(pg.transform.scale(chart(area).subsurface(inset), (297, 195)), (199, 86))
        pos = (199 + 3 * (px - 8 - inset.x), 86 + 3 * (py - 57 - inset.y))
        pg.draw.circle(c, INK, pos, 7)
        pg.draw.circle(c, GOLD, pos, 5, 2)
        txt(c, "Z  " + m.port[0] + "  •  3×", 208, 285, 12, WHITE)
    for j in range(3):
        star(c, 515 + 23 * j, 250, GOLD if g.stars.get(m.code, 0) > j else "#506e7d")
    ok = g.unlocked(g.cursor)
    button(
        c,
        GO,
        ("Enter  Lanjut" if m.code in g.checkpoints else "Enter  Mulai")
        if ok
        else f"Tamatkan {g.cursor:02}",
        ok,
    )
    for rect, _, label in NAV:
        button(c, rect, label)


def skyline(c, i, j, x, t):
    if i >= 18:
        return overseas(c, i, j, x, t)
    dark = "#213952" if i in (14, 17) else "#335269"
    light = "#71a4ae"
    if i in (12, 15):
        for k in range(5):
            h = 24 + (k * 23 + j * 33) % 58
            u = x + 20 * k
            box(c, dark, u, 255 - h, 18, h)
            for a in range(0, h - 8, 8):
                box(c, light, u + 2, 259 - h + a, 13, 2)
        if i == 12 and j == 1:
            for k in range(3):
                box(c, "#d5d9c9", x + 25 * k, 160, 16, 95)
            box(c, GOLD, x - 7, 155, 84, 6)
            for a in range(163, 246, 5):
                for k in range(3):
                    box(c, "#517485", x + 25 * k + 2, a, 12, 3)
            for a in range(6):
                box(c, "#639061", x + 6 + a * 10, 151, 6, 4)
        if i == 15 and j == 5:
            box(c, "#efe2bc", x, 225, 58, 30)
            pg.draw.circle(c, "#ba5d48", (x + 29, 225), 11)
            box(c, dark, x + 27, 231, 5, 24)
    elif i == 13:
        box(c, dark, x, 242, 113, 13)
        for k in range(6):
            box(
                c,
                ("#c85841", "#d3a254", "#608fa7")[k % 3],
                x + k % 3 * 22,
                232 - 11 * (k // 3),
                21,
                10,
            )
        line(c, dark, x + 9, 244, x + 24, 168, 5)
        line(c, dark, x + 45, 244, x + 29, 168, 4)
        line(c, dark, x - 10, 177, x + 89, 177, 5)
        u = x + 39 + 22 * sin(t + j)
        line(c, dark, u, 177, u, 207)
        box(c, GOLD, u - 5, 207, 10, 5)
    elif i == 14:
        box(c, dark, x, 232, 120, 23)
        for a in range(0, 120, 3):
            y = 211 - 18 * sin((a + j * 115) * 0.046)
            box(c, GOLD, x + a, y, 4, 6)
            if a % 12 == 0:
                line(c, light, x + a, y + 5, x + a, 230)
        box(c, "#df8846", x, 229, 117, 4)
        if j == 6:
            line(c, GOLD, x + 35, 193, x + 52, 176, 6)
            box(c, GOLD, x + 49, 174, 21, 9)
            box(c, INK, x + 55, 175, 3, 3)
            line(c, GOLD, x + 48, 177, x + 37, 165, 3)
            line(c, GOLD, x + 55, 176, x + 49, 165, 2)
    elif i == 16:
        box(c, dark, x, 222, 115, 33)
        for k in range(16):
            u = x + k % 6 * 15
            v = 231 - k // 6 * 14 - round(11 * sin((j * 115 + u - x + 18) * 0.023))
            box(c, dark, u, v, 15, 255 - v)
            box(c, ("#d0785a", "#76aaa2", "#c4a679")[(j + k) % 3], u, v, 14, 14)
            box(c, INK, u + 3, v + 4, 4, 5)
    else:
        box(c, dark, x, 212, 112, 43)
        if j == 5:
            pg.draw.circle(c, "#cc8091", (x + 36, 179), 38, 2)
            for k in range(14):
                a = t * 0.16 + k * pi / 7
                u, v = x + 36 + 38 * sin(a), 179 - 38 * cos(a)
                line(c, light, x + 36, 179, u, v)
                box(c, GOLD, u - 2, v, 5, 5)
            for d in (-1, 1):
                line(c, dark, x + 36, 179, x + 36 + d * 21, 236, 4)
        else:
            for k in range(3):
                box(c, dark, x + k * 30, 177 + k * 9, 27, 56)
                for h in range(4):
                    box(c, GOLD, x + k * 30 + 3, 182 + k * 9 + h * 7, 16, 2)


def overseas(c, i, j, x, t):
    """Dermaga, bangunan dan penanda lokal pada bidang paralaks."""
    dark, mid, glass = ("#233e56", "#47748a", "#89b8bb")
    cream, red = "#eee1b9", "#cd6947"

    def poly(col, *points):
        pg.draw.polygon(c, col, [(x + a, b) for a, b in points])

    if i in (23, 24, 28) and j in (0, 4):
        peak = 198 + int(13 * sin(j))
        poly(mid, (-26, 256), (19, peak), (89, peak + 2), (142, 256))
        poly("#356273", (3, 256), (32, peak + 9), (47, peak + 8), (31, 241), (80, 217), (132, 256))
    for k in range(6):
        u = x + k * 19
        h = 10 + (j * 31 + k * 17 + i) % (81 if i == 21 else 32 if i in (18, 20, 23, 29) else 14)
        if i == 28:
            box(c, dark, u, 240, 4, 15)
            for a in range(4):
                pg.draw.circle(
                    c, ("#21595a", "#407d65")[a % 2], (u + a * 5, 248 - h // 2 - a % 2 * 4), 8
                )
            continue
        box(c, dark, u, 255 - h, 18, h)
        box(c, mid, u, 255 - h, 12, h)
        for v in range(258 - h, 253, 6):
            box(c, cream if (v + j) % 7 == 0 else glass, u + 2, v, 8, 2)
        if i in (18, 20, 23):
            poly(
                red if i != 20 else dark,
                (k * 19 - 1, 255 - h),
                (k * 19 + 8, 247 - h),
                (k * 19 + 18, 255 - h),
            )
    feature = j == round(((370 - 31 * i) % 790) / 115) % 7
    if i in (19, 22, 27) and j % 2 == 0:
        col = red if i == 19 else glass if i == 22 else "#e6ad61"
        for a in (13, 55):
            line(c, dark, x + a, 254, x + 34, 177, 5)
            line(c, col, x + a, 254, x + 34, 177, 2)
        line(c, col, x + 4, 203, x + 103, 203, 5)
        line(c, col, x + 34, 177, x + 100, 203, 2)
        u = x + 73 + round(17 * sin(t * 0.63 + j))
        y = 222 + round(10 * sin(t + j))
        line(c, dark, u, 205, u, y)
        box(c, red, u - 10, y, 21, 9)
        for a in range(5):
            box(c, dark, u - 8 + 4 * a, y + 1, 1, 7)
    if feature and i == 26:
        poly(
            "#32566b",
            (-47, 249),
            (-6, 218),
            (9, 179),
            (15, 150),
            (94, 151),
            (104, 167),
            (126, 209),
            (168, 249),
        )
        for a in range(10):
            u = 14 + 8 * a
            poly(
                "#42687a",
                (u, 153),
                (u + 5, 153),
                (u + 3, 172 + a % 4 * 8),
                (u - 6, 193 + a % 3 * 7),
            )
        poly(
            "#233f58", (-45, 250), (8, 225), (21, 207), (55, 218), (76, 190), (105, 228), (161, 250)
        )
        for a in range(4):
            box(c, "#91acb7", x + 6 + 17 * a + 9 * sin(t * 0.36), 146 - a % 2 * 3, 31, 3)
    if feature and i in (18, 20, 21, 25, 28):
        y = {18: 190, 20: 185, 21: 145, 25: 183, 28: 201}[i]
        col = mid if i == 21 else cream
        box(c, col, x + 31, y, 23, 255 - y)
        box(c, dark, x + 47, y, 7, 255 - y)
        for v in range(y + 6, 249, 9):
            box(c, glass if i == 21 else dark, x + 36, v, 6, 4)
        box(c, dark, x + 28, y - 4, 29, 5)
        if i == 18:
            for a in range(5):
                box(c, cream, x + 28 + a * 6, y - 9, 4, 7)
        elif i == 25:
            box(c, red, x + 31, y + 21, 23, 10)
            box(c, GOLD, x + 37, y - 14, 11, 10)
            if sin(t * 2) > 0:
                line(c, cream, x + 42, y - 10, x + 82, y - 12, 2)
        else:
            poly(dark, (30, y - 4), (42, y - 28), (54, y - 4))
            box(c, red, x + 41, y - 30, 3, 3)
    if feature and i in (23, 24, 26):
        for u in (x + 14, x + 50, x + 88):
            line(c, dark, u, 252, u + 3, 211, 3)
            for k in range(-2, 3):
                line(c, "#245953", u + 3, 211, u + 3 + 7 * k, 203 + 3 * k * k + sin(t) * 2, 4)
    box(c, dark, x, 253, 117, 3)
    for a in range(3):
        box(c, cream, x + 13 + 37 * a, 251, 3, 2)


def opera_house(c, x):
    cream, glass, mid, dark = "#eee1b9", "#89b8bb", "#47748a", "#233e56"

    def poly(col, *points):
        pg.draw.polygon(c, col, [(x + a, b) for a, b in points])

    box(c, dark, x - 8, 245, 126, 10)
    for u, h in ((0, 43), (27, 67), (54, 52), (80, 34)):
        poly(cream, (u, 245), (u - 6, 245 - h), (u + 13, 252 - h), (u + 34, 245))
        poly(glass, (u + 2, 244), (u, 255 - h), (u + 13, 252 - h), (u + 30, 244))
        poly(mid, (u + 8, 244), (u + 15, 264 - h), (u + 24, 244))
