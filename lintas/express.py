"""Ports of the World: akademi, armada dan instrumen pilot."""

from math import sin, sqrt

import pygame as pg

from . import controls
from .art import GOLD, MINT, RED, WHITE, box, drone, panel, sea, txt
from .delivery import METHODS

LESSONS = (
    ("Manifest", "Pilih obat dengan panah, lalu Enter untuk memuat."),
    ("Ketinggian", "Tahan ↑ sampai melewati 18 m."),
    ("Bidik dek", "Tekan Spasi ketika penanda masuk zona hijau."),
    ("Kabel", "Tekan C untuk memilih winch, lalu W untuk mengatur laju."),
    ("Angin", "Naik ke 19 m untuk melewati tiang. Bidik saat hijau."),
    ("Komputer", "Buka V, pilih I untuk mode teknis, lalu G untuk melihat galat."),
)


def fleet(g, c):
    name = ("Nuri  100 • standar", "Walet  92 • lincah", "Elang  115 • stabil")[g.airframe]
    cp = g.checkpoints.get(f"{g.choice}-{g.cursor}")
    if isinstance(cp, dict) and cp.get("airframe") in (0, 1, 2):
        name = "Lanjut • " + ("Nuri", "Walet", "Elang")[int(cp["airframe"])]
    panel(c, 355, 34, 268, 23, "#103f39", "#52b6a0")
    txt(c, "H   Armada   " + name, 366, 38, 12, GOLD)


def wilson(p, n):
    a = 1.96**2 / n
    b = 1.96 * sqrt(p * (1 - p) / n + a / (4 * n))
    lower = max(0, (p + a / 2 - b) / (1 + a))
    upper = min(1, (p + a / 2 + b) / (1 + a))
    return min(p, lower), max(p, upper)


def dashboard(g, c):
    rows = g.active
    best = max(range(3), key=lambda i: (rows[i]["safe"], rows[i]["success"], -rows[i]["draw"]))
    txt(c, "Alat   F3 Zoom", 28, 125, 12)
    txt(c, "Nominal", 151, 125, 12)
    txt(c, "Lepas", 223, 125, 12)
    txt(c, "Sisa daya", 338, 125, 12)
    txt(c, "Model / validasi", 449, 125, 12)
    for i, r in enumerate(rows):
        y = 144 + i * 26
        col = MINT if r["safe"] else RED
        panel(
            c,
            17,
            y,
            605,
            24,
            "#296452" if i == g.rig else "#0a332e",
            GOLD if i == g.rig else "#2d655a",
        )
        txt(c, ("›  " if i == g.rig else "   ") + METHODS[i], 25, y + 4, 14, WHITE)
        txt(
            c,
            "Saran" if i == best and r["safe"] else "Risiko" if not r["safe"] else "Dek OK",
            155,
            y + 4,
            12,
            col,
        )
        txt(c, f"{r['t']:.2f} s", 223, y + 4, 13, WHITE)
        txt(c, f"{max(0, g.battery - r['draw']):.1f}", 340, y + 4, 13, col)
        txt(
            c,
            f"{round(r['predicted'] * g.samples_n)} → {round(r['success'] * g.samples_n)}/{g.samples_n}",
            444,
            y + 4,
            13,
            WHITE,
        )
        box(c, "#385568", 543, y + 10, 66, 4)
        box(c, col, 543, y + 10, 66 * r["success"], 4)
    r = rows[g.rig]
    lo, hi = wilson(r["success"], g.samples_n)
    txt(
        c,
        f"{g.solver}   h = {0.2 / 2**g.step_index:g} s     Benturan {r['energy']:.1f} J     Interval 95%   {lo:.0%} – {hi:.0%}",
        24,
        230,
        14,
        GOLD,
    )
    from .dispatch import warning

    warning(c, g)
    controls.draw(g, c)
    txt(
        c,
        "R   Rute     "
        + (
            "Selisih tinggi • kurangi langkah"
            if abs(r["predicted"] - r["success"]) > 0.15
            else "Validasi dek setelah rintangan"
        ),
        22,
        323,
        12,
        GOLD if abs(r["predicted"] - r["success"]) > 0.15 else WHITE,
    )
    txt(c, "I   Mode teknis", 495, 323, 13, MINT)


def academy(g, c):
    sea(c, 2, g.clock, 0)
    from . import sunport as ui

    ui.sheet(c, (37, 18, 566, 324), "Akademi pilot", "6 LATIHAN")
    txt(c, "Pilih keterampilan yang ingin kamu latih.", 64, 72, 14, ui.PINE)
    drone(c, 534, 91, g.clock, False, 1)
    for i, (title, _) in enumerate(LESSONS):
        controls.button(
            c,
            pg.Rect(62 + 263 * (i % 2), 103 + 46 * (i // 2), 251, 39),
            f"0{i + 1}   {title}",
            i == g.course,
            15,
        )
    txt(c, LESSONS[g.course][1], 62, 254, 13, ui.COCOA)
    txt(c, "Panah   Pilih       Enter   Mulai", 62, 300, 14, ui.PINE)
    ui.sign(c, pg.Rect(461, 294, 115, 28), "Esc  Kembali", False, 12, "red")


def train(g):
    from . import lesson

    n = g.course
    lesson.start(g)
    g.course = n
    g.academy = True
    g.aim_height = None
    g.seen_engineer = False
    g.visited = False
    g.passed_course = False
    g.lesson = 2
    g.begin(2 if n == 4 else 0)
    g.bin = 1 if n == 0 else g.cargo
    g.waiting = False
    if n in (1, 2, 3, 4):
        g.mode = "ready"
        if n != 3:
            g.launch()


def key(g, k):
    from . import lesson

    n = g.course
    if k == pg.K_ESCAPE and g.console:
        g.voyage_key(k)
        return
    if k == pg.K_ESCAPE or (
        (g.passed_course or g.mode in ("result", "win", "lose")) and k in (pg.K_RETURN, pg.K_SPACE)
    ):
        done = g.hit
        lesson.leave(g)
        g.course = (n + int(done)) % 6
        return
    if k == pg.K_p and not g.console:
        g.paused = not g.paused
        return
    if g.paused or g.passed_course:
        return
    if n == 5 and (g.console or k == pg.K_v):
        g.voyage_key(k)
        if g.console == "plan" and g.engineer:
            g.seen_engineer = True
        return
    if (
        (n == 0 and k in (pg.K_LEFT, pg.K_RIGHT, pg.K_RETURN, pg.K_SPACE))
        or (n == 3 and k in (pg.K_c, pg.K_w))
        or (n in (2, 4) and k == pg.K_SPACE and g.mode == "run")
    ):
        g.voyage_key(k)
    progress(g)


def progress(g):
    n = g.course
    if g.mode in ("result", "win", "lose"):
        return
    if (
        (n == 0 and g.mode == "ready")
        or (n == 1 and g.live.altitude >= 18)
        or (n == 3 and g.rig == 2 and g.payout != 4.5)
        or (n == 5 and getattr(g, "visited", False) and not g.console)
    ):
        g.passed_course = True
        g.hit = True
        g.fx = 0
        g.radial = 0
        g.quality = "Utuh"


def coach(g, c):
    n = g.course
    panel(c, 8, 34, 313, 23)
    txt(c, f"Latihan 0{n + 1}   {LESSONS[n][0]}    Esc  Keluar", 18, 39, 12, GOLD)
    if g.paused:
        panel(c, 175, 135, 290, 50)
        txt(c, "P   Lanjut latihan", 320, 151, 16, MINT, True)
        return
    if n == 5 and not g.passed_course:
        panel(c, 9, 238, 621, 108)
        txt(c, "V   Buka komputer penerbangan", 23, 251, 16, GOLD)
        txt(c, "I   Lihat data teknis    G   Buka grafik galat", 23, 282, 14, MINT)
        txt(c, "G   Kembali ke komputer    Enter   Selesaikan", 23, 311, 13)
        return
    if n == 0 and not g.passed_course:
        panel(c, 8, 237, 624, 39)
        txt(c, LESSONS[0][1], 22, 249, 13, MINT)
        return
    panel(c, 8, 277, 624, 77)
    if g.passed_course or g.mode in ("win", "result", "lose"):
        msg = "Lulus • Enter untuk kembali" if g.hit else "Coba lagi • Enter untuk kembali"
    else:
        msg = LESSONS[n][1]
        if n == 3:
            msg += f"   {METHODS[g.rig]}  {g.payout:g} m/s"
        if n in (2, 4):
            from .delivery import aim_ready

            if aim_ready(g):
                msg = "Spasi   Lepas sekarang!"
    if n in (2, 4) and g.mode == "run":
        delta = g.prediction.offset(g.route, g.elapsed)
        box(c, "#586d84", 369, 332, 234, 3)
        box(c, MINT, 471, 330, 30, 7)
        box(c, GOLD, 484 + max(-115, min(115, delta * 11)), 326, 4, 15)
    txt(c, msg, 20, 288, 13, MINT)
    if g.passed_course or g.mode in ("win", "lose", "result"):
        controls.button(c, pg.Rect(20, 314, 168, 31), "Kembali", True)
        return
    if n in (1, 4):
        controls.button(c, pg.Rect(20, 314, 96, 31), "Naik", g.aim_height == 19.3)
        controls.button(c, pg.Rect(126, 314, 96, 31), "Turun", g.aim_height == 12.7)
    if n in (2, 4):
        controls.button(c, pg.Rect(236, 314, 114, 31), "Lepas", True)
    if n == 3:
        controls.button(c, pg.Rect(20, 314, 144, 31), "C   Ganti alat", False)
        controls.button(c, pg.Rect(175, 314, 171, 31), "W   Laju kabel", True)


def glints(g, c, camera):
    for i in range(17):
        x = (59 * i - camera * 3) % 650
        y = 258 + (i * 11) % 16
        for j in range(3):
            box(
                c,
                "#fbd988" if g.level == 1 and i % 3 == 0 else "#79c4c8",
                x + 3 * sin(i + g.clock * 2 + j),
                y + j * 2,
                2 + 3 * j,
                1,
            )
    if g.level == 1:
        for i in range(19):
            box(
                c,
                WHITE if sin(i + g.clock) > 0 else "#8d9dcb",
                (i * 151 - camera * 0.3) % 640,
                39 + i * 31 % 72,
                1,
                1,
            )
    for i in range(3):
        x = round((i * 201 + g.clock * 8 - camera) % 710) - 35
        y = 64 + i * 15
        for j in range(6):
            box(
                c,
                "#eed2af" if g.level == 0 else "#85a8bc",
                x + j * 7,
                y + int(sin(i + j) * 3),
                12,
                2,
            )
