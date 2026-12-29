"""Pixel art asli. Semua lapisan dan sprite dibuat pada kanvas 640 × 360."""

import math
import random
from functools import lru_cache

import pygame as pg

INK = "#101e36"
WHITE = "#fff4d5"
MINT = "#65f4cf"
GOLD = "#ffbd52"
RED = "#ff7964"
SEA, DECK = 255, 242
SKIES = [
    ("#21477d", "#cf7689", "#ffc084", "#fff3b5", "#995d78", "#51466a", "#337387", "#143754"),
    ("#171f4c", "#574284", "#dc7492", "#ffd391", "#643f73", "#393861", "#39668f", "#162544"),
    ("#145881", "#56b9c3", "#ffce8d", "#fff0b4", "#6097a1", "#305873", "#147f96", "#103956"),
]


def box(c, color, x, y, w, h):
    pg.draw.rect(c, color, (round(x), round(y), round(w), round(h)))


def line(c, color, x, y, u, v, width=1):
    pg.draw.line(c, color, (round(x), round(y)), (round(u), round(v)), width)


@lru_cache(None)
def font(size, bold):
    return pg.font.SysFont("Consolas,DejaVu Sans Mono,monospace", size, bold)


def txt(c, s, x, y, size=13, color=WHITE, center=False, bold=True):
    img = font(size, bold).render(str(s), False, color)
    c.blit(img, (int(x - img.get_width() / 2 if center else x), int(y)))


def panel(c, x, y, w, h, color=INK, edge="#3c5970"):
    box(c, edge, x + 3, y, w - 6, h)
    box(c, edge, x, y + 3, w, h - 6)
    box(c, color, x + 3, y + 1, w - 6, h - 2)
    box(c, color, x + 1, y + 3, w - 2, h - 6)


def title(c, x, y):
    # Huruf balok buatan sendiri, satu digit heksadesimal per baris.
    glyphs = {
        "L": [8, 8, 8, 8, 8, 8, 15],
        "I": [14, 4, 4, 4, 4, 4, 14],
        "N": [9, 13, 13, 15, 11, 11, 9],
        "T": [14, 4, 4, 4, 4, 4, 4],
        "A": [6, 9, 9, 15, 9, 9, 9],
        "S": [7, 8, 8, 6, 1, 1, 14],
        "E": [15, 8, 8, 14, 8, 8, 15],
    }
    for i, word in enumerate(("LINTAS", "SELAT")):
        p = 8 + i * 2
        for dx, dy, palette in [
            (3, 6, [INK] * 7),
            (0, 3, ["#ad4946"] * 7),
            (0, 0, [WHITE] * 4 + ["#ffdda0"] * 3 if not i else ["#ffcf56"] * 4 + ["#ff9845"] * 3),
        ]:
            u = x + dx
            for ch in word:
                for j, row in enumerate(glyphs[ch]):
                    for b in range(4):
                        if row & (8 >> b):
                            box(c, palette[j], u + b * p, y + dy + j * p, p, p)
                u += p * (4 if ch in "IT" else 5)
        y += 66


@lru_cache(3)
def layers(level):
    top, mid, low, light, far, near, water, deep = SKIES[level]
    sky = pg.Surface((640, 360))
    rng = random.Random(129 + level)
    for y in range(360):
        a, b, f = (
            (top, mid, y / 143)
            if y < 143
            else (mid, low, (y - 143) / 112)
            if y < SEA
            else (water, deep, (y - SEA) / 105)
        )
        box(sky, pg.Color(a).lerp(pg.Color(b), int(f * 48) / 48), 0, y, 640, 1)
    for _ in range(120):
        x, y = rng.randrange(640), rng.randrange(130)
        box(sky, mid if level != 1 else WHITE, x, y, 1, 1)
    for radius, col in [
        (52, pg.Color(mid).lerp(light, 0.23)),
        (45, pg.Color(mid).lerp(light, 0.48)),
        (40, light),
    ]:
        pg.draw.circle(sky, col, (477, 154), radius)
    clouds = pg.Surface((840, SEA), pg.SRCALPHA)
    for _ in range(26):
        x, y = rng.randrange(790), rng.randrange(23, 195)
        for j in range(8):
            w = rng.randrange(6, 32) * 2
            u = x + rng.randrange(-45, 54)
            v = y + rng.randrange(-4, 5) * 2
            box(clouds, pg.Color(mid).lerp(light, 0.27), u, v, w, 4)
            box(clouds, pg.Color(mid).lerp(light, 0.57), u, v + 4, w, 2)
    result = [sky, clouds]
    for i, color in enumerate((far, near)):
        pic = pg.Surface((960, SEA), pg.SRCALPHA)
        heights = [rng.randrange(4, 62 - i * 20) for _ in range(21)]
        heights[-1] = heights[0]
        for x in range(0, 960, 2):
            j = x // 48
            h = heights[j] + (heights[j + 1] - heights[j]) * (x % 48) / 48
            h = int(h + rng.uniform(-2, 2))
            box(pic, color, x, SEA - h, 2, h)
            if i and rng.random() < 0.25:
                box(pic, color, x, SEA - h - rng.randrange(2, 13), 4, 15)
                box(pic, GOLD, x, SEA - h + 1, 1, 1)
        if i:
            for x in (66, 563, 824):
                box(pic, INK, x - 11, 221, 24, 34)
                box(pic, WHITE, x - 5, 179, 10, 43)
                for y in (188, 205):
                    box(pic, "#dc5452", x - 5, y, 10, 8)
                box(pic, INK, x - 9, 175, 18, 5)
                box(pic, GOLD, x - 5, 168, 10, 7)
                pg.draw.polygon(pic, INK, [(x - 9, 168), (x, 159), (x + 9, 168)])
                line(pic, INK, x, 160, x, 154)
        result.append(pic)
    return result


def sea(c, level, t, camera, *, port=False):
    sky, *pics = layers(level)
    c.blit(sky, (0, 0))
    for i, pic in enumerate(pics[:1] if port else pics):
        x = -round((camera * (0.07, 0.21, 0.48)[i] + (t * 3 if not i else 0)) % pic.get_width())
        c.blit(pic, (x, 0))
        c.blit(pic, (x + pic.get_width(), 0))
    for j in range(6):
        x = (360 + j * 53 - t * 11 - camera * 0.1) % 750 - 40
        y = (42 + (j * 13) % 24 if port else 67 + (j * 37) % 78) + math.sin(t + j) * 4
        a = math.sin(7 * t + j) * 3
        line(c, INK, x - 5, y - a, x, y + 2)
        line(c, INK, x, y + 2, x + 5, y - a)
    for j in range(420):
        y = SEA + 1 + j * 47 % 103
        x = (j * 127 + math.sin(t * 2 + j) * 4 - camera * 0.65 - t * 3) % 680 - 20
        w = (j * 37 % 15 + 2) * (1 + 0.32 * math.sin(j + t * 3))
        color = (
            ("#ffd47a" if j % 2 else "#ff9470")
            if abs(x - 470) < (j * 23 % 68 + 8)
            else ("#67b5bb" if j % 3 else "#214c72")
        )
        box(c, color, x, y, w, 1 if j % 5 else 2)


def ship(c, x, t, direction, level, deck=DECK, pitch=0, alternate=False):
    """Bagian tengah dek hijau berada tepat pada koordinat sasaran."""
    x = round(x)
    s = pg.Surface((144, 66), pg.SRCALPHA)
    hull = (
        (INK, "#70566e", "#d8b673", "#865f46")
        if alternate
        else (INK, "#243960", "#e66643", "#913c44")
    )
    for j, w in enumerate([70, 69, 68, 66, 64, 62, 60, 58, 56, 54]):
        box(
            s,
            hull[0 if j == 0 else 1 if j < 5 else 2 if j < 8 else 3],
            72 - w,
            46 + 2 * j,
            w * 2,
            2,
        )
    for u in (14, 26, 38, 105, 117, 129):
        box(s, INK, u, 50, 6, 4)
        box(s, "#7592a2", u, 50, 4, 1)
    box(s, INK, 9, 24, 33, 22)
    box(s, WHITE, 11, 25, 29, 21)
    box(s, "#e49662", 11, 38, 29, 3)
    for j in range(4):
        box(s, "#244667", 13 + 7 * j, 28, 5, 6)
        box(s, "#67ccc7", 13 + 7 * j, 28, 4, 2)
    box(s, INK, 6, 21, 39, 4)
    box(s, RED, 9, 20, 32, 2)
    box(s, INK, 21, 4, 2, 17)
    box(s, INK, 14, 11, 16, 2)
    box(s, GOLD if t % 1 < 0.5 else RED, 20, 2, 4, 3)
    box(s, RED, 24, 5, 9 + int(2 * math.sin(t * 9)), 4)
    for j, col in enumerate(("#dc6a42", "#32888e", GOLD)):
        u = 91 + 19 * (j % 2)
        y = 34 - 12 * (j // 2)
        box(s, INK, u, y, 19, 12)
        box(s, col, u + 1, y + 1, 17, 10)
        for k in range(4):
            box(s, "#643950", u + 3 + 4 * k, y + 2, 1, 8)
    box(s, INK, 58, 43, 28, 4)
    box(s, MINT, 63, 43, 18, 3)
    for u in (60, 82):
        box(s, WHITE if int(t * 3) % 2 else MINT, u, 39, 3, 5)
    if direction < 0:
        s = pg.transform.flip(s, True, False)
    if pitch:
        # Putar terhadap sasaran, bukan pusat sprite.
        pivot = pg.Vector2(0, -10).rotate_rad(-pitch)
        s = pg.transform.rotate(s, math.degrees(pitch))
        c.blit(s, s.get_rect(center=(round(x + pivot.x), round(deck + pivot.y))))
    else:
        c.blit(s, (x - 72, deck - 43))
    for j in range(32):
        age = (t * 1.4 + j * 0.13) % 1
        box(
            c,
            "#91e5d5" if j % 2 else WHITE,
            x - direction * (50 + age * 61),
            deck + SEA - DECK + 4 + age * 9 + (j % 6),
            8 * (1 - age),
            1,
        )
    for j in range(3):
        box(c, MINT, x - 6 + j * 2, deck - 13 + j * 2 + 2 * math.sin(t * 4), 12 - j * 4, 2)


def parcel(c, x, y, p=1):
    for col, u, v, w, h in [
        (INK, -5, -5, 10, 10),
        ("#cd642b", -4, -4, 8, 8),
        (GOLD, -4, -4, 8, 5),
        (WHITE, -1, -4, 2, 8),
        ("#fff6c2", -3, -3, 2, 1),
    ]:
        box(c, col, x + u * p, y + v * p, w * p, h * p)


def drone(c, x, y, t, loaded=True, p=1, health=None):
    """Empat rotor dengan dua fase putar, lampu dan dudukan kargo."""

    def rect(color, u, v, w, h):
        box(c, color, x + u * p, y + v * p, w * p, h * p)

    for side in (-1, 1):
        for j in range(2):
            u = side * (14 + j * 7)
            v = -23 + j * 5
            line(c, INK, x, y - 12 * p, x + u * p, y + (v + 2) * p, p * 3)
            rpm = (35 + side + 2 * j) * (
                0.3 + 0.007 * health[2 * j + int(side > 0)] if health else 1
            )
            r = round(2 + abs(math.sin(rpm * t + side + j)) * 8)
            rect(INK, u - r, v - 2, r * 2 + 1, 1)
            rect("#b6dbdf", u - r, v - 3, r * 2 + 1, 1)
            rect(INK, u - 2, v - 1, 5, 5)
            rect(GOLD, u - 2, v, 5, 2)
        rect(INK, side * 8 - 1, -11, 2, 8)
        rect(INK, side * 8 - 3, -4, 6, 2)
    rect(INK, -13, -18, 26, 9)
    rect(INK, -9, -20, 18, 13)
    rect(WHITE, -11, -17, 22, 6)
    rect("#9abcc9", -9, -11, 18, 2)
    rect(GOLD, -7, -19, 14, 5)
    rect("#d4532f", -7, -15, 14, 2)
    rect(INK, 3, -16, 7, 5)
    rect(MINT, 6, -15, 3, 2)
    rect(RED if t % 0.64 < 0.32 else WHITE, -12, -15, 3, 2)
    rect(INK, -3, -8, 6, 4)
    if loaded:
        parcel(c, x, y, p)
