"""Aksen dermaga, papan penunjuk dan lembar peta."""

from math import cos, pi, sin

import pygame as pg

from .art import box, line, panel, txt

COCOA = "#49252c"
PAPER = "#fff0c9"
SUN = "#ffca43"
PINE = "#10544e"
TEAL = "#097369"
CORAL = "#b33e32"
SAND = "#f5d797"
BRASS = "#dd8842"


def wheel(c, x, y, r, col):
    for i in range(8):
        a = i * pi / 4
        line(c, col, x, y, x + r * cos(a), y + r * sin(a), 2)
    pg.draw.circle(c, col, (x, y), int(r * 0.73), 2)
    pg.draw.circle(c, col, (x, y), 3)


def sheet(c, r, heading, tag="LINTAS SELAT    15.1"):
    x, y, w, h = r
    panel(c, x - 2, y + 3, w + 4, h + 1, COCOA, COCOA)
    panel(c, x, y, w, h, BRASS, COCOA)
    panel(c, x + 3, y + 3, w - 6, h - 7, PAPER, "#ffdc88")
    panel(c, x + 5, y + 5, w - 10, 39, TEAL, PINE)
    box(c, PINE, x + 6, y + 40, w - 12, 4)
    wheel(c, x + 27, y + 23, 13, SUN)
    txt(c, heading, x + 50, y + 11, 20, PAPER)
    if tag:
        txt(c, tag, x + w - 90, y + 17, 12, PAPER, True)
    for dx in (9, w - 14):
        for dy in (9, h - 16):
            box(c, COCOA, x + dx, y + dy, 5, 5)
            box(c, SUN, x + dx, y + dy, 4, 4)
            box(c, PAPER, x + dx, y + dy, 2, 2)
    for dx in range(22, w - 24, 11):
        box(c, "#d99e60", x + dx, y + h - 10, 6, 1)


def enamel(c, r, active=False, style="sea"):
    x, y, w, h = r
    face, top, low, ink = {
        "sea": (TEAL, "#44c9a3", "#104840", PAPER),
        "red": (CORAL, "#ff8962", "#882c34", PAPER),
        "sand": (PAPER, "#fffceb", "#db9c58", COCOA),
        "sun": (SUN, "#fff8a3", "#f18834", COCOA),
    }["sun" if active else style]
    panel(c, x, y, w, h, COCOA, COCOA)
    panel(c, x + 2, y + 2, w - 4, h - 5, face, low)
    box(c, top, x + 5, y + 2, w - 10, 2)
    box(c, low, x + 4, y + h - 6, w - 8, 3)
    if h >= 30:
        for u in (x + 6, x + w - 9):
            box(c, low, u, y + h // 2 - 2, 3, 4)
            box(c, top, u, y + h // 2 - 2, 2, 2)
    return ink


def sign(c, r, label, active=False, size=13, style="sea"):
    col = enamel(c, r, active, style)
    txt(c, label, r.centerx, r.centery - size // 2 - 2, size, col, True)


def flags(c, t):
    for start, end, h in ((265, 452, 28), (452, 650, 40)):
        prev = (start, -4)
        for j in range(1, 25):
            u = j / 24
            x = start + (end - start) * u
            y = -4 + h * 4 * u * (1 - u)
            line(c, COCOA, *prev, x, y, 2)
            prev = x, y
            if j % 3 == 1:
                col = ("#ff6848", SUN, "#29d5ad", PAPER)[(j // 3) % 4]
                for k in range(13):
                    box(c, col, x - 6 + k // 2 + sin(t * 3 + j) * k * 0.25, y + 1 + k, 13 - k, 1)
