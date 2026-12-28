"""Dua penerbangan latihan dengan status terpisah dari karier."""

from dataclasses import replace

import pygame as pg

from .art import GOLD, MINT, WHITE, panel, txt
from .delivery import aim_ready
from .model import Weather
from .voyage import BINS, GO


def start(g):
    origin = vars(g).copy()
    g.__init__()
    g.origin = origin
    g.interactive = origin.get("interactive", False)
    for key in ("volume", "muted", "fullscreen", "visual", "wasd", "music", "effects", "ambient"):
        setattr(g, key, origin[key])
    g.board(1)
    stage(g, 1)


def stage(g, n):
    g.lesson = n
    g.begin(0)
    g.bin = 1 if n == 1 else g.cargo
    g.wind = 0 if n == 1 else 2
    g.route = replace(g.route, wind=g.wind)
    g.weather = Weather()
    g.assist = 1
    g.waiting = False
    g.check = None


def leave(g, play=False):
    old = g.origin
    old.update(muted=g.muted, fullscreen=g.fullscreen)
    vars(g).clear()
    vars(g).update(old)
    if play:
        g.board(1)


def checkpoint(g):
    if g.lesson and g.mode == "run":
        if g.x >= 33 and g.check is None:
            g.check = vars(g).copy()
            g.check["tape"] = list(g.tape)
            g.check["history"] = list(g.history)
        if g.lesson == 1 and aim_ready(g) and abs(g.prediction.offset(g.route, g.elapsed)) < 0.32:
            g.waiting = True


def key(g, k):
    ok = k in (pg.K_RETURN, pg.K_KP_ENTER, pg.K_SPACE)
    if k == pg.K_ESCAPE:
        leave(g)
    elif k == pg.K_p:
        g.paused = not g.paused
    elif g.paused:
        return
    elif g.mode == "dock" and (k in (pg.K_LEFT, pg.K_RIGHT) or ok):
        g.voyage_key(k)
    elif g.mode == "ready" and ok:
        g.voyage_key(pg.K_RETURN)
    elif g.mode == "run" and ok and (g.waiting or g.lesson == 2):
        g.waiting = False
        g.voyage_key(pg.K_SPACE)
    elif g.mode in ("result", "win", "lose") and ok:
        if g.hit:
            if g.lesson == 1:
                g.first = (g.flight, g.release, g.lane_z)
                stage(g, 2)
                g.ghost = g.first
            else:
                leave(g, True)
        elif g.check:
            saved = g.check
            ghost = (g.flight, g.release, g.lane_z) if g.release is not None else g.ghost
            vars(g).update(saved)
            g.check = saved
            g.tape = list(saved["tape"])
            g.history = list(saved["history"])
            g.ghost = ghost
            g.steer(0, 0)
        else:
            stage(g, g.lesson)
            if g.lesson == 2:
                g.ghost = g.first


def mouse(g, x, y, click):
    if not click:
        return
    if x > 525 and y < 40:
        return key(g, pg.K_ESCAPE)
    if g.mode == "dock":
        for i, r in enumerate(BINS):
            if r.collidepoint(x, y):
                g.bin = i
        if not GO.collidepoint(x, y):
            return
    if g.mode == "dock" or (y >= 277 and x < 550):
        key(g, pg.K_SPACE)


def draw(g, c):
    panel(c, 10, 5, 620, 30)
    txt(c, f"LEVEL 00     {g.lesson}/2    Tanjung Priok", 22, 12, 14, MINT)
    txt(c, f"Angin {g.wind:+.0f} m/s", 344, 12, 14, WHITE)
    txt(c, "Esc  Keluar", 534, 12, 13, GOLD)
    if g.paused:
        panel(c, 186, 134, 268, 55)
        txt(c, "P   Lanjut latihan", 320, 151, 17, MINT, True)
        return
    if g.mode == "dock":
        panel(c, 10, 237, 619, 35)
        txt(
            c,
            "Enter   Muat obat" if g.bin == g.cargo else "← →   Pilih peti obat",
            26,
            245,
            16,
            MINT,
        )
        pg.draw.rect(c, MINT, BINS[g.cargo].inflate(4, 4), 2)
        panel(c, 13, 316, 612, 35)
        txt(
            c,
            "Tanpa angin" if g.lesson == 1 else "Angin searah • Coba lepas lebih awal.",
            26,
            326,
            13,
        )
    elif g.mode in ("run", "ready", "win", "result", "lose"):
        panel(c, 9, 277, 622, 77)
        if g.mode == "ready":
            msg = "Enter   Terbang"
            hint = (
                "Drone maju sendiri."
                if g.lesson == 1
                else "Jejak biru menunjukkan penerbangan pertama."
            )
        elif g.mode == "run":
            msg = (
                "Spasi   Lepas sekarang"
                if aim_ready(g) and (g.lesson == 2 or g.waiting)
                else "Tunggu tanda emas mendekati tengah"
            )
            hint = "Waktu berhenti sampai kamu melepas." if g.waiting else "Ikuti penanda emas."
            from .art import box

            d = g.prediction.offset(g.route, g.elapsed)
            box(c, "#395072", 45, 334, 550, 5)
            box(c, MINT, 278, 331, 84, 11)
            box(c, GOLD, 317 + max(-272, min(272, 30 * d)), 326, 6, 21)
        else:
            msg = (
                ("Obat diterima" if g.lesson == 1 else "Latihan selesai")
                if g.hit
                else (
                    "Lepas lebih awal"
                    if g.release is None or g.offset > 0
                    else "Tunggu sedikit lagi"
                )
            )
            if not g.hit and g.release is not None and g.adjust is not None:
                msg = f"Coba {abs(g.adjust):.2f} s lebih " + ("awal" if g.adjust < 0 else "lambat")
            hint = (
                ("Enter   Coba dengan angin" if g.lesson == 1 else "Enter   Buka peta Easy")
                if g.hit
                else "Enter   Coba lagi tanpa penalti"
            )
        txt(c, msg, 25, 284, 16, MINT)
        txt(c, hint, 25, 307, 13, WHITE)
