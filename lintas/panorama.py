"""Pesisir piksel orisinal. Profil artistik per lokasi, bukan data elevasi."""

from functools import lru_cache
from math import cos, pi, sin

import pygame as pg

from .art import box, line

# Ketinggian siluet jauh, satu sampel setiap 80 piksel.
RIDGES = (
    (12, 16, 14, 18, 11, 15, 19, 13, 12),
    (25, 32, 49, 82, 59, 32, 24, 11, 15),
    (16, 13, 18, 12, 15, 11, 15, 19, 17),
    (12, 15, 22, 28, 18, 13, 18, 15, 12),
    (68, 98, 58, 47, 75, 38, 20, 34, 75),
    (32, 38, 35, 28, 17, 30, 45, 34, 32),
    (65, 73, 53, 105, 84, 57, 50, 73, 89),
    (54, 39, 24, 43, 57, 59, 36, 25, 41),
    (98, 74, 42, 36, 26, 47, 71, 93, 88),
    (68, 95, 89, 53, 39, 62, 79, 107, 68),
    (38, 35, 33, 21, 15, 15, 25, 33, 34),
    (23, 18, 14, 19, 13, 25, 17, 19, 15),
    (23, 28, 34, 22, 27, 30, 26, 32, 21),
    (21, 18, 25, 38, 49, 45, 34, 25, 18),
    (28, 45, 64, 60, 44, 36, 49, 56, 38),
    (14, 18, 23, 27, 35, 32, 25, 18, 16),
    (69, 89, 72, 54, 70, 85, 74, 41, 57),
    (25, 24, 19, 24, 30, 24, 22, 26, 24),
    (37, 46, 54, 39, 27, 36, 51, 47, 45),
    (12, 15, 13, 16, 14, 11, 13, 15, 12),
    (21, 18, 22, 24, 18, 18, 23, 21, 18),
    (32, 38, 29, 35, 40, 38, 25, 30, 28),
    (54, 77, 61, 49, 35, 29, 44, 55, 63),
    (78, 84, 63, 74, 89, 85, 72, 53, 49),
    (48, 58, 75, 70, 54, 37, 42, 63, 69),
    (29, 41, 65, 59, 43, 41, 32, 24, 19),
    (45, 82, 55, 96, 102, 100, 77, 51, 60),
    (19, 22, 18, 23, 25, 16, 14, 15, 19),
    (19, 27, 22, 28, 18, 14, 19, 26, 20),
    (37, 41, 33, 25, 18, 29, 33, 39, 42),
)
PALETTE = (
    ("#ac737d", "#805d72", "#534863", "#ffcc85"),
    ("#675680", "#494567", "#303755", "#f3b574"),
    ("#72a6af", "#528993", "#366878", "#ffdb9b"),
)


@lru_cache(maxsize=40)
def hills(i, level):
    s = pg.Surface((800, 256), pg.SRCALPHA)
    far, mid, near, lit = PALETTE[level]
    r = RIDGES[i]
    for k, col in enumerate((far, mid, near)):
        for u in range(0, 800, 2):
            f = (u - 80 + 18 * k) / 80
            j = int(f % 8)
            a = f % 1
            a = a * a * (3 - 2 * a)
            z = r[j] * (1 - a) + r[j + 1] * a
            h = round(
                z * (1 - 0.3 * k)
                + sin(u * 0.074 + i + k) * 3
                + sin(u * 0.22) * 1.4
                + (u * 13 + i) % 5 * 0.55
            )
            box(s, col, u, 255 - h, 2, h)
            if k == 2 and (u + i * 4) % 18 == 0:
                box(s, lit, u, 259 - h, 3, 1)
    return s


def ridge(c, i, level, camera):
    c.blit(hills(i, level), (-80 - round(camera * 0.40), 0))


def details(c, i, level, t, camera):
    _, mid, dark, gold = PALETTE[level]
    cream = "#efe0bb" if level != 1 else "#cbb8b6"
    red = "#b95646"
    x = round(319 - camera * 0.85)

    def poly(col, *pts):
        pg.draw.polygon(c, col, pts)

    if i in (0, 2, 5, 13, 19, 22, 24, 27):
        # Gudang dan penerangan dermaga.
        for j in range(3):
            u = x - 132 + 68 * j
            h = 24 + (i + j * 3) % 5 * 4
            box(c, dark, u, 252 - h, 61, h)
            box(c, mid, u, 253 - h, 57, h - 1)
            poly(dark, (u - 4, 253 - h), (u + 30, 243 - h), (u + 63, 253 - h))
            for a in range(6):
                box(c, gold if (a + i) % 5 == 0 else dark, u + 3 + a * 9, 257 - h, 6, 3)
        for j in range(2):
            u = x + 119 + 61 * j
            line(c, dark, u, 249, u, 185 + j * 7, 3)
            box(c, dark, u - 7, 182 + j * 7, 15, 6)
            for a in range(3):
                box(c, gold, u - 6 + a * 5, 183 + j * 7, 3, 3)
    if i == 2:
        for j in range(5):
            u = x - 157 + 25 * j
            box(c, mid, u, 184, 25, 51)
            box(c, cream, u + 2, 184, 15, 48)
            box(c, gold, u + 4, 185, 3, 45)
            poly(dark, (u, 184), (u + 13, 175), (u + 25, 184))
        line(c, dark, x - 145, 174, x - 45, 174, 4)
        line(c, dark, x - 45, 174, x + 40, 218, 4)
    if i == 6:
        for j in range(2):
            u = x + 80 * j - 112
            box(c, dark, u, 214, 68, 41)
            poly(mid, (u - 5, 214), (u + 34, 199), (u + 74, 214))
            for k in range(6):
                box(c, gold, u + 5 + k * 10, 220, 6, 4)
            box(c, mid, u + 16, 230, 35, 25)
    if i in (3, 4, 7, 9, 10, 20):
        for n in range(3):
            u = (round(x + 226 * n - 230 + t * (2 + n)) % 810) - 35
            v = 246 + round(1.3 * sin(t * 1.5 + n)) - n * 3
            poly(dark, (u - 6, v), (u + 59, v - 2), (u + 50, v + 7), (u + 4, v + 7))
            line(c, gold, u + 2, v + 1, u + 52, v, 2)
            box(c, cream, u + 11, v - 7, 22, 7)
            for a in range(4):
                box(c, dark, u + 12 + 5 * a, v - 5, 3, 3)
            for a, h in ((15, 37), (36, 49)):
                line(c, dark, u + a, v, u + a, v - h, 2)
                line(c, mid, u + a, v - h, u + a + 17, v - 2)
                if i in (3, 4, 20):
                    poly(cream, (u + a + 2, v - h + 4), (u + a + 2, v - 11), (u + a + 14, v - 12))
                    line(c, gold, u + a + 4, v - h + 12, u + a + 4, v - 13)
                else:
                    line(c, red, u + a, v - h, u + a + 7, v - h + sin(t * 2 + n) * 2, 2)
            for a in range(5):
                box(c, cream, u - 4 - a * 6, v + 6 + sin(a + t * 2), 4, 1)
    if i in (8, 11, 18, 29):
        # Satu bentang utama dengan dua menara dan kendaraan berskala jauh.
        u = x - 96 if i != 29 else x - 190
        col = red if i in (8, 18) else dark
        for a in (u, u + 184):
            box(c, dark, a - 6, 195, 13, 59)
            box(c, col, a - 4, 151 if i != 29 else 184, 9, 103 if i != 29 else 70)
            box(c, cream, a - 3, 153 if i != 29 else 186, 2, 95 if i != 29 else 62)
        for j in range(-64, 249, 4):
            if i == 29 and 0 <= j <= 184:
                y = 151 + round(43 * ((j - 92) / 92) ** 2)
                box(c, dark, u + j, y, 5, 5)
                box(c, mid, u + j, y + 7, 5, 2)
                if not j % 12:
                    line(c, dark, u + j, y, u + j, 214)
            elif i == 18:
                y = (
                    154 + round(43 * (1 - ((j - 92) / 92) ** 2))
                    if 0 <= j <= 184
                    else 154 + round(0.7 * min(abs(j), abs(j - 184)))
                )
                box(c, red, u + j, y, 5, 2)
                if not j % 12:
                    line(c, col, u + j, y, u + j, 214)
            elif i in (8, 11) and not j % 12:
                line(c, cream, u + (0 if j < 92 else 184), 155, u + j, 214)
        box(c, dark, u - 68, 214, 323, 6)
        box(c, col, u - 68, 214, 323, 2)
        for j in range(7):
            a = u - 64 + (j * 47 + round(t * 8)) % 308
            box(c, mid, a, 210, 9, 4)
            box(c, gold, a + 8, 212, 2, 2)
    if i in (1, 6, 7, 10, 15, 23, 24, 28):
        for j in range(5):
            u = x + ((i * 17 + 119 * j) % 640) - 310
            v = 212 + (j * 7) % 18
            line(c, dark, u, 255, u + 4, v, 3)
            for k in range(-3, 4):
                line(c, dark, u + 4, v, u + 4 + 6 * k, v - 8 + k * k + 2 * sin(t * 0.9 + j), 3)
    if i in (12, 15, 17, 21):
        for j in range(4):
            a = x - 190 + j * 27
            h = 38 + (j * 37 + i * 11) % 46
            if i == 21 and j == 1:
                h = 112
                line(c, cream, a + 9, 145, a + 9, 121)
                box(c, red, a + 8, 120, 3, 2)
            box(c, dark, a, 255 - h, 23, h)
            box(c, mid, a + 1, 256 - h, 14, h - 1)
            for k in range(0, h - 6, 7):
                box(c, gold if k % 4 == 0 else dark, a + 3, 259 - h + k, 9, 2)
    if i == 29:
        from .atlas import opera_house

        opera_house(c, x + 165)
    if i == 21:
        a = x + 144
        box(c, dark, a - 23, 229, 46, 26)
        box(c, cream, a - 14, 217, 28, 12)
        poly("#76ad99", (a - 12, 217), (a - 4, 180), (a + 4, 180), (a + 12, 217))
        line(c, "#76ad99", a - 1, 184, a - 10, 163, 5)
        box(c, "#76ad99", a - 4, 172, 9, 9)
        for k in range(5):
            line(c, "#76ad99", a, 175, a + 4 * k - 8, 168 + abs(k - 2) * 3)
        box(c, gold, a - 12, 159, 5, 5)
    if i in (19, 27):
        for j in range(4):
            u = x - 235 + j * 28
            line(c, dark, u, 249, u, 190, 2)
            for a in range(3):
                b = 0.58 * t + 2 * a * pi / 3 + 0.3 * j
                line(c, cream, u, 190, u + 18 * cos(b), 190 + 18 * sin(b), 2)
    for j in range(22):
        u = (x + 71 * j) % 640
        for k in range(3):
            box(
                c,
                gold if level == 1 else cream,
                u + round(2 * sin(t * 1.5 + j + k)),
                256 + k * 3 + j % 3,
                6 - k,
                1,
            )
