"""Aktivitas pelabuhan di lapisan tengah dan isyarat suara yang mengikuti perahu."""

from math import sin

import pygame as pg

from .art import box, line

# Perahu, warna lambung, bunyi aktivitas dermaga
SITES = (
    ("tug", "#ff973c", "gantry"),
    ("jukung", "#f5b544", "gull"),
    ("tug", "#da7150", "chain"),
    ("pinisi", "#af5d42", "rigging"),
    ("sar", "#ff7237", "radio_open"),
    ("tanker", "#d45849", "pump"),
    ("jukung", "#57accc", "chain"),
    ("jukung", "#d19054", "wake"),
    ("ferry", "#6ec7bd", "horn"),
    ("jukung", "#e5a942", "rigging"),
    ("pinisi", "#ddb16c", "gull"),
    ("tug", "#ff9e52", "gantry"),
    ("ferry", "#db6855", "horn"),
    ("tanker", "#46a1ae", "gantry"),
    ("jukung", "#e28250", "rigging"),
    ("ferry", "#75a9c9", "wake"),
    ("tug", "#dd855b", "chain"),
    ("ferry", "#806dbc", "radio_open"),
    ("pinisi", "#d38540", "rigging"),
    ("tanker", "#56aba7", "gantry"),
    ("ferry", "#5b99bd", "chain"),
    ("ferry", "#f7a943", "horn"),
    ("tug", "#ed7550", "pump"),
    ("tanker", "#59b490", "gantry"),
    ("ferry", "#e4bb77", "radio_open"),
    ("jukung", "#f8c843", "rigging"),
    ("sar", "#ef7542", "gull"),
    ("tanker", "#ab6c50", "chain"),
    ("jukung", "#e69147", "wake"),
    ("ferry", "#4e9e77", "horn"),
)


def passage(i, t):
    return (t / (17 + i % 6 * 1.8) + (0.19 * i + 0.3)) % 1


def traffic(c, i, t, camera, wind):
    boat, paint, _ = SITES[i]
    navy = "#243b57"
    light = "#ffe4ac"
    foam = "#97dbd9"
    u = passage(i, t)
    x = round(u * 820 - 88 - camera * 0.65)
    y = round(248 + 1.6 * sin(t * 2.7 + i))
    base = round(471 - 1.95 * camera)
    if i == 1:
        # Dua sisi gapura bertingkat.
        for side in (-1, 1):
            for j in range(7):
                w = 26 - 3 * j
                a = base + side * (12 + w / 2)
                box(c, "#a45742", a - w / 2, 236 - 7 * j, w, 8)
                box(c, navy, a - w / 2 - 2, 235 - 7 * j, w + 4, 2)
                box(c, "#eaab64", a - w / 2, 237 - 7 * j, w, 1)
    elif i == 5:
        for j in range(3):
            a = base + 37 * j
            line(c, navy, a, 238, a, 145 + j * 12, 4)
            for k in range(6):
                age = (k / 6 + t * 1.6) % 1
                box(c, light if k % 2 else "#ff8461", a + age * wind, 145 + j * 12 - age * 11, 3, 4)
            line(c, "#bb866b", a, 221, a + 37, 221, 3)
    elif i in (8, 14, 18, 21):
        for j in range(6):
            a = round((t * (18 + 4 * (j % 2)) + j * 103 - camera * 1.7) % 480)
            box(c, navy, a + base - 265, 204, 11, 4)
            box(c, light, a + base - 256, 204, 3, 2)
        line(c, navy, base - 268, 208, base + 226, 208, 3)
    elif i in (6, 9, 26):
        for j in range(22):
            a = (j * 35 + wind * t * 2 - camera * 0.42) % 760 - 60
            box(c, "#b6c8c8", a, 152 + sin(j) * 5 + i % 4 * 5, 16 + j % 4 * 7, 1 + j % 2)
    elif i in (0, 2, 11, 13, 19, 22, 27):
        a = base + 43 * sin(t * 0.57)
        b = 184 + 30 * (1 + sin(0.96 * t + i)) / 2
        line(c, navy, base - 56, 162, base + 56, 162, 4)
        line(c, navy, base + 48, 162, base + 48, 236, 5)
        for k in (-8, 8):
            line(c, navy, a + k, 162, a + k, b)
        box(c, paint, a - 14, b, 29, 12)
        for k in range(6):
            box(c, navy, a - 11 + 4 * k, b + 2, 1, 8)
        box(c, light if int(t * 3) % 2 else paint, a - 2, b - 4, 4, 3)
    if boat == "pinisi":
        for off, h in ((-13, 45), (9, 53)):
            line(c, navy, x + off, y, x + off, y - h, 2)
            s = 1 if wind >= 0 else -1
            billow = round(2 * sin(t * 2) + min(4, abs(wind)))
            pg.draw.polygon(
                c,
                light,
                [
                    (x + off, y - h + 3),
                    (x + off + s * (15 + billow), y - 16),
                    (x + off + s * 14, y - 8),
                    (x + off, y - 10),
                ],
            )
            line(c, paint, x + off, y - h, x + off + s * 8, y - h + 1)
    elif boat == "jukung":
        line(c, navy, x - 17, y + 4, x + 20, y + 4, 2)
        for k in (-11, 11):
            line(c, light, x + k, y, x + k + 4, y + 4)
        box(c, paint, x - 13, y - 13, 23, 3)
        for k in (-11, 8):
            line(c, navy, x + k, y - 11, x + k, y)
    elif boat == "tanker":
        box(c, light, x - 26, y - 17, 13, 16)
        for j in range(4):
            box(c, navy, x - 9 + 9 * j, y - 8, 8, 8)
            box(c, paint, x - 9 + 9 * j, y - 9, 7, 5)
    else:
        w = 38 if boat == "ferry" else 22
        box(c, light, x - w // 2, y - 12, w, 11)
        for j in range(w // 5):
            box(c, navy, x - w // 2 + 2 + j * 5, y - 10, 3, 4)
        box(c, paint, x - w // 2 - 2, y - 14, w + 3, 2)
        if boat == "sar":
            box(c, "#ce4432", x - 2, y - 20, 5, 5)
            if int(t * 5) % 2:
                box(c, light, x - 1, y - 20, 3, 2)
        if boat == "tug":
            box(c, navy, x - 16, y - 20, 5, 16)
            box(c, paint, x - 16, y - 18, 5, 3)
    w = 31 if boat in ("tanker", "ferry", "pinisi") else 20
    pg.draw.polygon(
        c, navy, [(x - w, y - 5), (x + w, y - 6), (x + w - 7, y + 2), (x - w + 4, y + 2)]
    )
    box(c, paint, x - w + 2, y - 5, 2 * w - 5, 3)
    for j in range(12):
        a = (t * 1.2 + j / 12) % 1
        box(c, foam, x - w - 25 * a, y + 2 + 3 * a + sin(j), 5 * (1 - a), 1)
        box(
            c, paint if j % 3 else light, x + sin(t * 2 + j) * w * 0.8, 257 + j * 1.35, 3 + j % 4, 1
        )
