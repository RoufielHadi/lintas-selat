"""Satu sumber koordinat untuk gambar dan input mouse kampanye."""

import pygame as pg

from .art import INK, WHITE, box, panel, txt


def button(c, r, label, active=False, size=13):
    x, y, w, h = r
    light, face, base = (
        ("#fff4a8", "#ffca43", "#b96b36") if active else ("#46c9ac", "#09675c", "#124339")
    )
    panel(c, x, y + 2, w, h, base, "#48222b")
    panel(c, x, y, w, h - 2, face, light)
    box(c, light, x + 5, y + 2, w - 10, 1)
    txt(c, label, x + w // 2, y + (h - size) // 2 - 2, size, INK if active else WHITE, True)


def actions(g):
    k = g.console or g.mode
    if k in ("load", "return", "charge"):
        return [(pg.Rect(450, 243, 158, 27), pg.K_p, "P  Jeda")]
    if k == "run":
        return [
            (pg.Rect(x, 323, w, 25), key, s)
            for x, w, key, s in [
                (17, 98, pg.K_p, "P  Jeda"),
                (122, 99, pg.K_TAB, "Tab  Data"),
                (228, 126, pg.K_j, "J  Darurat"),
            ]
        ] + [(pg.Rect(449, 287, 172, 56), pg.K_SPACE, "SPASI   Lepas")]
    if k == "drop":
        return [
            (pg.Rect(20, 323, 135, 24), pg.K_TAB, "Tab   Grafik"),
            (pg.Rect(162, 323, 90, 24), pg.K_p, "P   Jeda"),
        ]
    if k == "ready":
        rows = [
            (21, 122, pg.K_c, "C  Alat"),
            (149, 91, pg.K_p, "P  Jeda"),
            (462, 154, pg.K_RETURN, "Enter  Terbang"),
        ]
        if g.convoy:
            rows.append((246, 90, pg.K_t, "T  Kapal"))
        if g.rig == 2:
            rows.append((340, 116, pg.K_w, f"W  {g.payout:g} m/s"))
        return [(pg.Rect(x, 319, w, 28), key, s) for x, w, key, s in rows]
    if k == "plan":
        return [
            (pg.Rect(x, 289, w, 25), key, s)
            for x, w, key, s in [
                (16, 36, pg.K_DOWN, "↓"),
                (55, 36, pg.K_UP, "↑"),
                (94, 36, pg.K_a, "A"),
                (133, 36, pg.K_d, "D"),
                (172, 59, pg.K_c, "C Alat"),
                (234, 70, pg.K_n, "N Uji"),
                (307, 72, pg.K_m, "M Metode"),
                (382, 59, pg.K_h, "H Δt"),
                (444, 68, pg.K_g, "G Lab"),
                (515, 108, pg.K_RETURN, "Enter Pakai"),
            ]
        ]
    if k == "cost":
        rows = [
            (24, 112, pg.K_m, "M Metode"),
            (144, 128, pg.K_h, "H Langkah"),
            (280, 200, pg.K_g, "G Kembali"),
        ]
    elif k == "practice":
        rows = [
            (26, 150, pg.K_SPACE, "Spasi Lepas"),
            (186, 122, pg.K_l, "L Ulang"),
            (320, 126, pg.K_v, "V Kembali"),
        ]
    elif k == "replay":
        rows = [(345, 123, pg.K_l, "L Latihan"), (480, 126, pg.K_v, "V Kembali")]
        if g.release is not None:
            rows += [
                (15, 96, pg.K_SPACE, "Spasi Awal"),
                (115, 77, pg.K_p, "P Jeda"),
                (196, 35, pg.K_LEFT, "←"),
                (233, 35, pg.K_RIGHT, "→"),
                (271, 35, pg.K_DOWN, "↓"),
                (309, 35, pg.K_UP, "↑"),
            ]
    else:
        return []
    return [(pg.Rect(x, 322, w, 26), key, s) for x, w, key, s in rows]


def draw(g, c, ready=False):
    for r, key, s in actions(g):
        primary = key == pg.K_RETURN or key == pg.K_SPACE and ready
        button(c, r, s, primary, 15 if r.h > 40 else 12)


def click(g, x, y):
    for r, key, _ in actions(g):
        if r.collidepoint(x, y):
            g.voyage_key(key)
            return True
    return False
