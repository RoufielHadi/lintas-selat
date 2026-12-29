"""Siluet lapis tengah. Semua koordinat dalam piksel kanvas."""

from math import sin

import pygame as pg

from .art import box, line


def shoreline(g, c, camera):
    i, t = g.mission.index, g.clock
    dark, light, glass = "#2e4c66", "#c4d4d3", "#527c91"
    gold = "#e8b96a"
    x = int(370 - camera * 2.1)
    if i == 1:
        # Kapal pesiar bertingkat di belakang terminal.
        x -= 105
        pg.draw.polygon(c, dark, [(x, 238), (x + 230, 238), (x + 210, 253), (x + 10, 253)])
        for j in range(4):
            y = 229 - j * 9
            box(c, light, x + 8 + j * 7, y, 203 - j * 17, 9)
            for k in range(22 - j * 2):
                box(c, glass, x + 12 + j * 7 + k * 9, y + 2, 6, 4)
        box(c, dark, x + 52, 188, 20, 14)
        box(c, "#b75648", x + 52, 192, 20, 5)
        for j in range(7):
            box(c, "#d98e52", x + 43 + j * 18, 230, 14, 5)
        line(c, light, x + 158, 203, x + 158, 179, 2)
        line(c, light, x + 148, 185, x + 166, 185, 2)
        line(c, glass, x - 36, 252, x + 24, 225, 5)
    elif i in (0, 2, 11):
        if i == 11:
            for j in range(3):
                u = x + 48 * j
                box(c, dark, u, 186 - j * 12, 12, 66 + j * 12)
                for k in range(3):
                    box(c, "#9c5255", u, 191 - j * 12 + k * 10, 12, 4)
                for k in range(10):
                    age = (k / 10 + t * 0.22) % 1
                    pg.draw.circle(
                        c,
                        "#695773",
                        (int(u + 6 + age * g.wind * 7), int(186 - j * 12 - age * 38)),
                        int(2 + age * 6),
                    )
    elif i in (4, 6, 7, 9, 10):
        for j in range(28):
            u = (x + 19 * j) % 690 - 21
            h = int(4 + 13 * (1 + sin(j * 2.6 + i)))
            if i in (4, 7):
                h //= 2
            if i == 10:
                line(c, dark, u, 250, u + 3, 250 - h, 2)
                box(c, glass, u - 6, 247 - h, 19, 4)
            else:
                box(c, glass, u, 254 - h, 15, h)
                pg.draw.polygon(c, dark, [(u - 2, 254 - h), (u + 8, 248 - h), (u + 17, 254 - h)])
                box(c, gold, u + 3, 257 - h, 3, 2)
                if h > 12:
                    box(c, light, u + 9, 262 - h, 3, 3)
    else:
        for k in range(6):
            u = x + 31 * k
            box(c, dark, u, 235, 4, 20)
            box(c, gold, u - 1, 234, 6, 3)
            line(c, light, u, 237, u + 31, 250)
    for j in range(13):
        u = (x + 91 * j) % 640
        for k in range(4):
            box(
                c,
                gold if g.level == 1 else glass,
                u + sin(t * 3 + j + k) * 3,
                257 + k * 4,
                8 - k,
                1,
            )


ROAD = 236
FREIGHT_PORTS = (0, 2, 11)


def traffic(g, c, camera):
    """Posisi roda selalu terikat jalan, semua lapisan memakai kamera dermaga."""
    shift = round(camera * 1.2)
    box(c, "#405968", 0, ROAD - 3, 640, 8)
    box(c, "#ffdda0", 0, ROAD, 640, 1)
    box(c, "#213956", 0, ROAD + 5, 640, 14)
    box(c, "#55707a", 0, ROAD + 6, 640, 4)
    for j in range(18):
        u = (40 * j - shift) % 720 - 40
        box(c, "#bbcebd", u, ROAD + 2, 11, 1)
        box(c, "#152b46", u, ROAD + 8, 6, 11)
        box(c, "#859b98", u + 1, ROAD + 8, 2, 8)
        box(c, "#d39952", u + 15, ROAD + 6, 9, 2)
    if not g.visual:
        return
    for j in range(3):
        # Berhenti di bawah spreader selama tiga detik, lalu bawa peti.
        t = (g.clock + j * 12) % 36
        x = round(-40 - shift + min(t, 16.5) * 720 / 33 + max(0, t - 19.5) * 720 / 33)
        if x < -40:
            x += 720
        stop = 16.5 <= t <= 19.5
        if stop:
            line(c, "#334454", x + 9, 168, x + 9, 222, 2)
            box(c, "#ffd059", x - 2, 170, 23, 5)
        y = ROAD
        box(c, "#1a3346", x - 1, y - 1, 31, 2)
        box(c, "#13283e", x, y - 5, 28, 3)
        if t >= 16.5:
            v = y - 14 - round(43 * max(0, 1 - (t - 16.5) / 2) ** 2)
            box(c, ("#a95441", "#3c687c", "#507d76")[j], x, v, 18, 9)
            for k in range(4):
                box(c, "#92a59c", x + 2 + k * 4, v + 1, 1, 7)
            if stop:
                box(c, "#f6bd54", x - 1, v - 4, 20, 3)
                box(c, "#ee563d", x - 2, y - 6, 3, 3)
        box(c, "#f2b153", x + 19, y - 11, 8, 7)
        box(c, "#223f59", x + 22, y - 10, 5, 3)
        box(c, "#fff0bb", x + 27, y - 6, 2, 2)
        for dx in (3, 12, 22):
            box(c, "#102136", x + dx, y - 5, 5, 5)
            box(c, "#b6c7c4", x + dx + 1, y - 4, 2, 2)


def waterline(g, c, camera):
    i, t = g.mission.index, g.clock
    dark, light, glass = "#23374f", "#e1e1c8", "#527c91"
    if i in FREIGHT_PORTS:
        traffic(g, c, camera)
    if i in FREIGHT_PORTS and (g.visual or i == 0 and g.leg == 1):
        u = int((t * 8 - camera * 2 + 100) % 725) - 54
        if i == 0 and g.leg == 1 and g.mode in ("run", "drop"):
            u = round(6 * (20 - camera) - 27 + max(0, g.elapsed - 2.1) * 55)
        v = 250 + round(sin(2 * t))
        pg.draw.polygon(c, dark, [(u, v), (u + 59, v), (u + 51, v + 9), (u + 8, v + 9)])
        box(c, "#bc624a", u + 5, v + 2, 47, 3)
        box(c, light, u + 21, v - 13, 21, 13)
        for j in range(3):
            box(c, glass, u + 23 + j * 6, v - 11, 4, 5)
        for j in range(4):
            pg.draw.circle(c, "#172b43", (u + 11 + 10 * j, v + 4), 3, 2)
        line(c, dark, u + 30, v - 13, u + 30, v - 22, 2)
        for k in range(10):
            box(c, light, u - k * 3, v + 7 + sin(k + t * 5) * 2, 3, 1)
        if i == 0 and g.leg == 1 and g.mode == "run" and g.x < 20:
            box(c, "#ffcc54", u + 25, v - 28, 9, 4)
            for j in range(5):
                box(c, "#ffcd69", u + 27, 130 + j * 19, 2, 6)
    if g.visual:
        for j in range(36):
            x = (j * 87 - round(camera * 2)) % 640
            y = 256 + j % 5 * 4
            box(
                c, "#ecbc79" if g.level == 1 else "#7ec0bd", x + 4 * sin(t * 2 + j), y, 2 + j % 6, 1
            )
