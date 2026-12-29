"""Pixel art untuk kampanye, pada kanvas 640 × 360."""

from math import cos, degrees, sin

import pygame as pg

from . import motion
from .art import DECK, GOLD, INK, MINT, RED, WHITE, box, drone, line, panel, sea, txt
from .career import options
from .delivery import BONUS, canopy, heading
from .menus import PALE

SWATCH = (WHITE, "#48cfff", "#cc8c50", "#8ce287", "#8e95b3", GOLD, "#ff7745")


def crate(c, x, y, k, p=1):
    def rect(a, b, w, h, color):
        box(c, color, x + a * p, y + b * p, w * p, h * p)

    rect(-6, -5, 12, 10, INK)
    rect(-5, -4, 10, 8, SWATCH[k])
    rect(-5, 3, 10, 1, "#976953" if k != 1 else "#2487b8")
    if k == 0:
        rect(-1, -3, 2, 6, RED)
        rect(-3, -1, 6, 2, RED)
    elif k == 1:
        rect(-3, -7, 6, 3, INK)
        rect(-2, -6, 3, 1, WHITE)
        rect(-4, -3, 2, 5, WHITE)
        rect(0, -1, 4, 2, "#286891")
    elif k == 2:
        for a in (-4, 3):
            rect(a, -4, 1, 8, INK)
        for a in range(-2, 3):
            rect(a, a, 1, 1, WHITE)
    elif k == 3:
        rect(-4, 0, 8, 1, INK)
        rect(-1, -3, 2, 6, WHITE)
    elif k == 4:
        rect(-4, -3, 8, 6, INK)
        for a in range(3):
            rect(-1 + a, -2, 1, 4 - a, MINT)
    elif k == 5:
        for a in range(5):
            rect(-5 + a, -3 + a, 1, 1, INK)
            rect(4 - a, -3 + a, 1, 1, INK)
    else:
        pg.draw.circle(c, WHITE, (round(x), round(y)), 5 * p, 2 * p)
        for a in (-5, 3):
            rect(a, -1, 2, 3, RED)
        rect(-2, -2, 4, 4, INK)


def overlay(g, c):
    shade = pg.Surface(c.get_size(), pg.SRCALPHA)
    from . import sunport as ui

    shade.fill((57, 22, 39, 154))
    c.blit(shade, (0, 0))
    n = g.overlay
    title = {
        "company": "Hanggar",
        "shop": "Bengkel",
        "settings": "Pengaturan",
        "badges": "Pencapaian",
        "pause": "Jeda",
        "restart": "Ulangi level?",
        "exit": "Keluar dari misi?",
    }[n]
    ui.sheet(c, (119, 14, 402, 333), title, "")
    if n in ("company", "shop"):
        txt(c, f"{g.credits} koin", 327, 30, 14, WHITE, True)
    if n == "pause" and g.mission:
        panel(c, 138, 237, 364, 60, ui.PINE, ui.BRASS)
        txt(c, g.route.name, 152, 244, 15, ui.PAPER)
        txt(
            c,
            f"Kiriman {g.leg}/{g.mission.total}    Daya {g.battery:.0f}    Skor {g.score}",
            152,
            270,
            13,
            ui.SUN,
        )
    if n in ("restart", "exit"):
        txt(c, "Konfirmasi pilihan sebelum melanjutkan.", 320, 158, 13, ui.CORAL, True)
    gap = 24 if n == "settings" else 31
    for i, row in enumerate(options(g)):
        active = i == g.tab
        y = 66 + gap * i
        panel(
            c,
            138,
            y,
            364,
            gap - 3,
            ui.SUN if active else "#fff9e6",
            ui.CORAL if active else "#daa86b",
        )
        if n == "settings" and i in (0, 4, 6, 7, 8):
            left, value = row.split(maxsplit=1)
            txt(c, left, 151, y + 3, 14, ui.COCOA)
            txt(c, "<", 352, y + 2, 15, ui.CORAL, True)
            txt(c, value, 414, y + 3, 13, ui.PINE, True)
            txt(c, ">", 479, y + 2, 15, ui.CORAL, True)
        elif n == "settings" and i != 9:
            label, value = row.split("  ", 1)
            txt(c, label, 151, y + 3, 14, ui.COCOA)
            txt(c, value.strip(), 414, y + 3, 13, ui.PINE, True)
        else:
            txt(c, row, 151, y + 3, 14, ui.COCOA if active else ui.PINE)
        if active:
            box(c, ui.CORAL, 140, y + 3, 4, gap - 9)
    hint = "ESC Kembali     Panah pilih   Enter ubah"
    if n == "company" and g.tab in (1, 2):
        panel(c, 138, 253, 364, 55, ui.PINE, ui.BRASS)
        tick = pg.time.get_ticks() / 1000
        y = 292 + round(3 * sin(5 * tick))
        drone(c, 191, y, tick, False, 1)
        box(c, MINT if g.tab == 1 else RED, 183, y - 19, 14, 4)
        txt(
            c,
            ("Walet   /   Lincah" if g.tab == 1 else "Elang   /   Stabil"),
            245,
            260,
            15,
            ui.PAPER,
        )
        txt(
            c,
            ("Daya 92" if g.tab == 1 else "Daya 115")
            + ("    •    Milik sendiri" if g.owned & (1 << g.tab) else "    •    Enter untuk beli"),
            245,
            282,
            12,
            ui.SUN,
        )
    if n == "company":
        hint = (
            "Komisi lokal +20, hemat daya dan tanpa gagal",
            "Drone milik sendiri memberi +15 per level",
            "Drone milik sendiri memberi +15 per level",
            "Reputasi dari bintang terbaik",
            "Tamatkan final setiap wilayah",
            "Esc  Peta",
        )[g.tab]
    if n == "shop" and g.tab < 7:
        hint = BONUS[g.tab] + "    /    Enter beli"
    if n == "exit":
        hint = (
            "Batal terbang memakai satu kesempatan."
            if g.mode in ("run", "drop")
            else "Progres terakhir tetap tersimpan."
        )
    if n == "pause" and g.tab in (3, 4) and g.mode in ("run", "drop"):
        hint = "Batal terbang memakai satu kesempatan."
    if n == "restart":
        hint = "Progres level ini akan dihapus."
    if n == "badges" and g.tab < 7:
        hint = (
            "Kirim satu peti",
            "Selisih di bawah 0,1 m",
            "Kirim saat badai",
            "Sisa daya di atas 65%",
            "Satu level tanpa gagal",
            "Tamatkan 36 level Indonesia",
            "Buka Tab pada hasil Simulation",
        )[g.tab]
    if n in ("shop", "company"):
        from .career import PRICES

        costs = PRICES if n == "shop" else (250, 180, 240)
        if g.tab < len(costs) and "koin" in options(g)[g.tab] and g.credits < costs[g.tab]:
            txt(c, f"Kurang {costs[g.tab] - g.credits} koin", 440, 32, 12, ui.SUN, True)
    txt(c, hint, 320, 316, 12, ui.PINE, True)


def map_screen(g, c, star):
    from .atlas import map_screen as draw_chart

    draw_chart(g, c, star)


def vessel(g, c, x, y, t, pitch, ship=0):
    s = pg.Surface((154, 84), pg.SRCALPHA)
    idx = g.mission.index
    hull = ("#ce5642", "#308dbb", "#287a80", "#c28038", "#ec6b42", "#703451")[idx % 6]
    for j in range(17):
        w = 70 - max(0, j - 3) // 2
        box(s, INK if j < 2 or j >= 15 else hull if j < 11 else "#242f50", 77 - w, 56 + j, 2 * w, 1)
    box(s, WHITE, 11, 60, 132, 2)
    for j in range(9):
        box(s, INK, 24 + j * 13, 64, 5, 3)
    box(s, INK, 12, 38, 29, 18)
    box(s, WHITE, 13, 40, 27, 16)
    for j in range(4):
        box(s, "#21517a", 15 + 6 * j, 42, 4, 5)
    box(s, hull, 10, 37, 33, 3)
    box(s, INK, 23, 17, 2, 20)
    line(s, INK, 17, 24, 32, 24, 2)
    box(s, RED if int(g.clock * 3) % 2 else GOLD, 22, 15, 4, 3)
    sign = 1 if g.wind + g.weather.breeze(t) >= 0 else -1
    for j in range(11):
        box(s, RED, 24 + j * sign, 20 + sin(j * 0.5 + g.clock * 7), 1, 3)
    if idx != 4:
        for j in range(2):
            u = 115 + j * 13
            box(s, INK, u, 46, 13, 10)
            box(s, (GOLD, hull)[j], u + 1, 47, 11, 8)
            for k in range(3):
                box(s, "#844350", u + 2 + 3 * k, 48, 1, 6)
    if idx in (1, 3):
        pg.draw.polygon(s, WHITE, [(25, 18), (40, 35), (25, 35)])
    if idx in (4, 7, 9):
        for j in range(3):
            pg.draw.circle(s, RED, (46 + 10 * j, 64), 4, 2)
    if g.contract == 4 and ship == g.order_ship:
        box(s, GOLD, 76, 49, 3, 7)
        line(s, WHITE, 74, 49, 80, 49)
    if idx == 4:
        for ring in range(2):
            pg.draw.circle(
                s, MINT if g.scanned else GOLD, (106, 35), 4 + int(8 * ((t + ring * 0.5) % 1)), 1
            )
        box(s, WHITE, 104, 31, 4, 9)
        box(s, WHITE, 102, 33, 8, 4)
    if idx == 4:
        box(s, WHITE, 122, 41, 10, 15)
        box(s, RED, 126, 42, 2, 11)
        box(s, RED, 123, 46, 8, 3)
    if idx == 5:
        for k in range(5):
            pg.draw.circle(
                s, "#938ca2", (round(23 + k * 3 * sign), 18 - k * 4 + int(2 * sin(t + k))), k + 1
            )
    w = round(6 * g.radius)
    box(s, MINT if ship == g.order_ship else RED, 77 - w, 54, 2 * w, 3)
    for side in (-1, 1):
        box(s, WHITE if int(g.clock * 4) % 2 else GOLD, 76 + (w + 3) * side, 51, 3, 5)
    if g.visual:
        # Petugas dek, lampu lambung dan tangga menuju kabin.
        crew = 48 + round(4 * sin(g.clock * 1.5 + ship))
        box(s, INK, crew - 2, 48, 5, 8)
        box(s, GOLD, crew - 2, 46, 5, 3)
        box(s, RED, crew - 1, 50, 3, 4)
        line(s, WHITE, crew + 2, 51, crew + 4, 49 + round(2 * sin(g.clock * 4)))
        for j in range(4):
            box(s, PALE, 39, 48 + j * 2, 4, 1)
        if g.level == 1:
            for j in range(4):
                box(s, GOLD, 16 + 6 * j, 43, 2, 2)
        for j in range(6):
            box(s, WHITE, 12 + j * 6, 51, 3, 1)
            box(s, GOLD, 12 + j * 22, 69, 4, 1)
        for u in (8, 137):
            box(s, INK, u, 51, 4, 5)
            box(s, WHITE, u - 1, 50, 6, 2)
        line(s, PALE, 25, 26, 41, 36)
        pg.draw.circle(s, RED, (35, 52), 3, 1)
        if idx in (0, 2, 11):
            for j in range(4):
                box(s, PALE, 115 + j * 6, 43, 4, 1)
        elif idx in (1, 7, 10):
            for j in range(6):
                box(s, WHITE, 110 + j * 6, 50, 1, 5)
            line(s, WHITE, 110, 50, 141, 50)
    direction = heading(g, ship, t)
    if direction < 0:
        s = pg.transform.flip(s, True, False)
    body = pg.transform.rotate(s, degrees(pitch))
    center = pg.Vector2(x, y) + pg.Vector2(0, -12).rotate_rad(-pitch)
    motion.sprite(g, c, body, *center)
    from .delivery import station

    speed = station(g, ship, t)[2]
    for j in range(25):
        a = (g.clock + j * 0.17) % 1
        box(
            c,
            WHITE,
            x - (1 if speed >= 0 else -1) * (65 + min(45, 30 * abs(speed)) * a),
            y + 16 + sin(j + t) * 3,
            7 * (1 - a),
            2,
        )
    if g.convoy:
        panel(c, x - 39, y - 51, 78, 17)
        name = ("Aruna", "Bima")[ship]
        txt(
            c,
            ("> " if ship == g.target else "") + name,
            x,
            y - 49,
            11,
            MINT if ship == g.order_ship else GOLD,
            True,
        )


def splash(c, x, y, t, energy=80):
    scale = max(0.55, min(1.7, (energy / 80) ** 0.5))
    for i in range(23):
        a = t * (1 + i % 3 * 0.24)
        if a < 0.85:
            box(
                c,
                WHITE if i % 2 else MINT,
                x + sin(2 * i) * 45 * a * scale,
                y - (68 + i) * scale * a + 110 * a * a,
                2,
                3,
            )
    for i in range(3):
        w = int(58 * (t - i * 0.18))
        if 0 < w < 65:
            pg.draw.ellipse(c, "#abe4ff", (x - w, y - w // 6, 2 * w, 2 + w // 3), 1)
        if 0.3 < t < 1.6:
            pg.draw.circle(
                c,
                WHITE,
                (round(x + sin(i * 3 + t * 6) * 9), round(y + 28 - (t * 21 + i * 4) % 28)),
                2,
                1,
            )


def outcome(g, c, x, y):
    t = g.fx
    if g.flight.surface == "Laut":
        if g.cargo in (3, 5):
            if t < 2.2:
                crate(c, x + t * g.wind * 2, y + sin(t * 7) * 2 + max(0, t - 1.7) * 11, g.cargo)
        elif t < 1.45:
            crate(
                c,
                x,
                y
                + sin(t * 12) * 2
                + max(0, t - (0.26 if g.cargo == 2 else 0.7)) * (43 if g.cargo == 2 else 28),
                g.cargo,
            )
        splash(c, x, y + 5, t, g.flight.energy)
        for delay in (0, 0.2, 0.46):
            a = t - delay
            if 0 < a < 1.35:
                radius = round(4 + 24 * a)
                pg.draw.ellipse(
                    c,
                    WHITE if a < 0.5 else "#659bab",
                    (
                        round(x + g.wind * a - radius),
                        round(y + 4 - a * 3),
                        radius * 2,
                        round(2 + 6 * a),
                    ),
                    1,
                )
        return
    bounce = abs(sin(t * 12)) * max(0, 1 - t * 1.5) * min(13, g.flight.energy * 0.08 + 2)
    drift = 0 if g.hit else min(t, 0.55) * 12 * (1 if g.offset > 0 else -1)
    if g.rig == 1 and t < 1:
        for j in range(-13, 14):
            box(
                c,
                RED if j % 6 < 3 else WHITE,
                x + j + max(-20, min(20, 5 * g.wind)) * t,
                y - 7 - (1 - t) * (20 - j * j / 10),
                1,
                3,
            )
    if not g.hit and abs(g.offset) > 10.5 and t > 0.18:
        travel = min(1, (t - 0.18) / 0.52)
        x += round((1 if g.offset > 0 else -1) * 17 * travel)
        y += round((250 - y) * travel * travel)
        if travel >= 1:
            splash(c, x, 255, t - 0.7)
            if t > 1.35:
                return
    if g.hit:
        if t >= 1.55:
            return
        if 0.5 < t < 1.6:
            v = y - 23 - round(7 * (t - 0.5))
            line(c, MINT, x - 5, v, x - 1, v + 3, 2)
            line(c, MINT, x - 1, v + 3, x + 6, v - 4, 2)
        a = min(1, t * 1.8)
        b = max(0, min(1, (t - 0.7) * 1.6))
        u = x - 24 + 19 * a - 16 * b
        box(c, INK, u - 3, y - 6, 6, 9)
        box(c, GOLD, u - 3, y - 10, 6, 5)
        line(c, WHITE, u + 1, y - 4, u + 5, y - 9 + 8 * a, 2)
        if t > 0.7:
            line(c, GOLD, u + 2, y - 4, u + 7, y - 3, 2)
        for side in (-1, 1):
            box(c, WHITE, u + side * 2, y + 2, 2, 3 + sin(20 * t) * side)
        drift = -16 * b + (1 - b) * sin(t * 6) * min(5, g.flight.energy / 10)
        if t > 0.7:
            y -= 3
    if t < 1.5 or not g.hit:
        crate(c, x + drift, y - bounce, g.cargo)
    if t < 0.62:
        for i in range(16):
            box(
                c,
                (MINT, WHITE, GOLD)[i % 3],
                x + sin(i * 4) * 42 * t,
                y - (45 + i * 2) * t + 83 * t * t,
                2,
                2,
            )


def camera_at(g, elapsed, dx, ship_x, px=None):
    base = min(dx * 0.76 - 22, ship_x - 17)
    if px is None:
        return base
    # Sambung persis ke kamera terbang, termasuk ketika winch mengambil alih.
    goal = max(px - 85, min(dx - 45 if g.rig == 2 else base, px - 18))
    u = min(1, max(0, elapsed / 1.3))
    return base + (goal - base) * u * u * (3 - 2 * u)


def sling(g):
    if g.expedition and g.rig == 2:
        return 6 * sin(g.swing_angle)
    return round(
        3 * sin(4 * g.clock / g.live.mass**0.5) * min(1, abs(g.wind) * 0.2)
        - g.inertia * 4
        + g.tilt * 0.16
    )


def flight_scene(g, c, landscape, obstacles):
    follow = min(g.fx, 2.2) if g.mode in ("win", "lose", "result") and g.release is not None else 0
    t = g.elapsed + follow
    r = g.route
    from .delivery import elevation, station

    sx = r.ship(t)
    # Proyeksi serong untuk membedakan jalur konvoi.
    lane = g.lane_z

    def project(x, z):
        return screen(x) - 26 * z

    elapsed = 0 if g.release is None else g.elapsed - g.release
    dx = g.x + g.live.speed * elapsed
    px = None
    if g.release is not None:
        px, py = g.flight.point(elapsed)
        px += g.x
        if follow and g.flight.ship_id is not None:
            sid = g.flight.ship_id
            px = station(g, sid, t)[0] + g.offset
            py += elevation(g, sid, t, g.offset, g.flight.lateral) - elevation(
                g, sid, g.elapsed, g.offset, g.flight.lateral
            )
        if g.rig == 2:
            dx = g.x + g.flight.sample(min(elapsed, g.flight.t))[6]
    camera = camera_at(g, elapsed, dx, sx, px)

    def screen(x):
        return 6 * (x - camera) + 26 * lane

    sea(c, g.level, g.clock, camera * 6, port=True)
    landscape(g, c, camera)
    if g.visual:
        from .express import glints

        glints(g, c, camera)
    if g.visual:
        if g.level == 1:
            q = pg.Surface((640, 276), pg.SRCALPHA)
            q.fill((9, 11, 44, 65))
            c.blit(q, (0, 0))
            pg.draw.polygon(
                c,
                "#e3d88d",
                [
                    (80, 198),
                    (int(122 + 60 * sin(g.clock)), 168),
                    (int(120 + 60 * sin(g.clock)), 179),
                ],
            )
        if g.mission.index in (2, 7):
            for j in range(3):
                q = pg.Surface((640, 26), pg.SRCALPHA)
                q.fill((205, 234, 252, 47))
                c.blit(q, (0, 124 + j * 32 + 4 * sin(g.clock + j)))
        for j in range(32):
            u = (j * 53 + g.clock * 17 * g.wind) % 640
            if g.sky:
                line(c, PALE, u, 259 + j % 16, u + 3 + 2 * sin(j + g.clock * 8), 259 + j % 16)
            if g.level == 1:
                box(c, GOLD, u, 253 + 10 * sin(j * 4), 2, 1)
    if g.airlock and t < g.airlock + 1:
        u = round(300 - 165 * (t - g.airlock))
        box(c, INK, u, 71, 32, 10)
        box(c, RED, u + 27, 74, 31, 3)
        arm = round(28 * sin(41 * g.clock))
        line(c, WHITE, u + 16 - arm, 67, u + 16 + arm, 67, 2)
        box(c, INK, u + 14, 67, 3, 5)
        box(c, "#8ad9e6", u + 2, 72, 9, 6)
        box(c, WHITE, u + 14, 74, 9, 3)
        box(c, WHITE, u + 17, 71, 3, 9)
        line(c, INK, u + 4, 84, u + 28, 84, 2)
        for offset in (7, 23):
            box(c, INK, u + offset, 80, 2, 5)
        line(c, WHITE, u + 55, 75 + 5 * sin(32 * g.clock), u + 55, 75 - 5 * sin(32 * g.clock), 2)
        if int(g.clock * 5) % 2:
            box(c, RED, u + 24, 69, 3, 2)
    for ship in [1, 0] if g.convoy else [0]:
        cx, cz, _ = station(g, ship, t)
        pitch = g.weather.attitude(t + 0.73 * ship)[0]
        if g.mode == "win" and g.hit:
            cx += heading(g, ship, t) * min(120, max(0, g.fx - 1.55) ** 2 * 4)
        if g.visual:
            for j in range(8):
                u = project(cx, cz) + sin(g.clock * 3 + j) * 4
                box(c, "#225471", u - 57 + 5 * j, 256 + j * 2, 112 - 9 * j, 1)
                box(c, "#d59869", u - 46 + j * 3, 256 + j * 2, 14 - j, 1)
        if g.visual:
            for j in range(18):
                age = (t * 0.73 + j / 18) % 1
                wx = project(cx, cz) - heading(g, ship, t) * (55 + age * (34 + 18 * abs(g.ship_v)))
                box(
                    c,
                    WHITE if j % 3 else MINT,
                    wx,
                    252 - 3 * cz + age * 15 + sin(t * 4 + j) * 2,
                    8 * (1 - age),
                    1,
                )
        vessel(g, c, project(cx, cz), DECK - 6 * elevation(g, ship, t) - 3 * cz, t, pitch, ship)
    if g.ghost and g.mode == "run" and g.assist:
        old, when, z = g.ghost
        for i in range(24):
            a, b = old.point(old.t * i / 23)
            box(c, "#3494e0", project(old.origin + a, z), DECK - 5 - 6 * b - 3 * z, 2, 2)
        panel(c, 412, 64, 176, 21)
        txt(c, f"Lepas lalu {when:.2f} s", 424, 67, 12, WHITE)
    if not g.crash or g.fx < 0.35:
        obstacles(g, c, lambda u: project(u, lane))
    x = project(dx, lane)
    y = DECK - 5 - 6 * g.live.altitude - 3 * lane
    angle = -g.tilt + sin(10 * g.clock) * min(4, abs(g.wind) * 0.42)
    if g.crash and g.crash != "emergency":
        a = min(1.1, g.fx)
        x -= round(22 * sin(a * 2))
        y = min(254, y + round(175 * a * a))
        angle += a * (230 if g.crash == "K" else 415)
        if g.crash == "K" and a < 0.55:
            line(c, GOLD, x - 15, 94, x, y)
        if g.crash in ("D", "C", "M") and a < 0.72:
            for i in range(9):
                box(
                    c,
                    RED if g.crash == "D" else GOLD,
                    x + sin(6 * i) * a * 64,
                    y - 70 * a + i * 4,
                    3,
                    3,
                )
        if g.crash == "B":
            for j in range(4):
                u = x + int(75 * a * (j - 1.5))
                v = 145 - 90 * a + j * 9
                for side in (-1, 1):
                    line(c, WHITE, u, v, u + 10 * side, v - 6 * sin(a * 27 + j), 2)
        for j in range(14):
            if a < 0.5:
                box(c, GOLD, x + sin(j) * 48 * a, y - 24 + cos(j) * 50 * a, 3, 2)
        if y >= 254:
            splash(c, x, 255, g.fx - ((254 - (DECK - 5 - 6 * g.live.altitude)) / 175) ** 0.5)
    if g.crash == "emergency":
        y += (230 - y) * min(1, g.fx) ** 0.8
        box(c, MINT, x - 28, 244, 56, 4)
    if not g.crash or y < 254:
        body = pg.Surface((84, 72), pg.SRCALPHA)
        drone(body, 42, 36, g.rotor_phase, False, health=g.rotors)
        box(body, (GOLD, MINT, RED)[g.airframe], 35, 17, 14, 4)
        if g.visual:
            for j in range(14):
                life = (j / 14 + 1.4 * g.clock) % 1
                radius = round((11 + life * 29) * (24 - g.live.altitude) / 16)
                if radius > 3:
                    box(
                        c,
                        PALE if j % 2 else MINT,
                        x + (-1) ** j * radius,
                        257 + (j % 3) * 3 + life * 5,
                        4,
                        1,
                    )
            pg.draw.ellipse(c, "#14526a", (round(x) - 20, 260, 41, 4))
            for side in (-1, 1):
                box(body, MINT if side > 0 else RED, 41 + 21 * side, 17, 3, 2)
            if int(g.clock * 4) % 4 == 0:
                box(body, WHITE, 40, 14, 4, 2)
        if min(g.rotors) < 85 and g.visual:
            for j in range(7):
                age = (g.clock + j / 7) % 1
                pg.draw.circle(
                    c,
                    "#8693a0",
                    (round(x - 8 - 27 * age), round(y - 21 - 24 * age + 3 * sin(9 * age))),
                    round(1 + age * 4),
                )
        for i, health in enumerate(g.rotors):
            if health < 100:
                sx = 21 + 42 * (i // 2)
                sy = 13 + 5 * (i % 2)
                if int(g.clock * 7) % 2:
                    line(body, GOLD, sx, sy, sx + 4, sy - 3)
                box(body, RED, 20 + 40 * (i % 2), 20 + 9 * (i // 2), 5, 4)
        if g.release is None:
            swing = sling(g)
            for side in (-1, 1):
                line(body, WHITE, 42 + side * 7, 32, 42 + swing + side * 4, 39)
            crate(body, 42 + swing, 42, g.cargo)
        body = pg.transform.rotate(body, angle)
        g.draw_center = round(x * getattr(g, "pixel_scale", 1))
        motion.sprite(g, c, body, x, y - 6)
        from .ports import low_power

        if low_power(g) and int(g.clock * 8) % 2:
            pg.draw.circle(c, RED, (x, int(y - 32)), 4)
    if g.release is None and g.mode == "run" and g.assist and g.x >= g.gate:
        for j in range(1, 18 if g.assist == 2 else 10):
            a, b, _, _, z, *_ = g.prediction.sample(g.prediction.t * j / 18)
            box(c, WHITE, project(g.x + a, z), DECK - 5 - 6 * b - 3 * z, 2, 2)
    if g.release is not None:
        z = g.flight.sample(min(elapsed, g.flight.t))[4]
        u = project(px, z) + round(getattr(g, "release_swing", 0) * max(0, 1 - elapsed / 0.22) ** 2)
        v = DECK - 5 - 6 * py - 3 * z
        if g.mode == "drop":
            if g.rig == 2:
                sag = 3 * sin(elapsed * 9) * max(0, 1 - elapsed)
                mid = ((x + u) / 2 + sag, (y + v) / 2)
                motion.cable(g, c, WHITE, (x, y - 5), mid)
                motion.cable(g, c, WHITE, mid, (u, v))
                box(c, GOLD, u - 2, v - 8, 4, 4)
            if g.rig == 1:
                f = canopy(elapsed)
                w = round((21 if "Parasut" in g.gear else 17) * f)
                lean = round(f * (1.1 * (g.wind + g.weather.breeze(t)) + 2 * sin(elapsed * 6)))
                chute = pg.Surface((50, 42), pg.SRCALPHA)
                for side in (-1, 1):
                    motion.cable(g, c, WHITE, (u, v - 4), (u + lean + side * w, v - 4 - 22 * f))
                for j in range(-w, w + 1):
                    h = int((w * w - j * j) ** 0.5 * 0.64)
                    box(
                        chute,
                        RED if (j + w) // 6 % 2 else WHITE,
                        25 + j,
                        38 - h + round(f * sin(j * 0.36 + g.clock * 6)),
                        1,
                        h + 2,
                    )
                if f > 0:
                    motion.sprite(g, c, chute, u + lean, v - 22 - 22 * f)
            parcel = pg.Surface((20, 20), pg.SRCALPHA)
            crate(parcel, 10, 10, g.cargo)
            motion.sprite(g, c, parcel, u, v)
        else:
            if g.rig == 2 and g.fx < 1:
                a = g.fx**0.72
                hx = u + (x - u) * a
                hy = v + (y - 6 - v) * a
                line(c, WHITE, x, y - 6, hx, hy)
                box(c, GOLD, hx - 2, hy, 4, 3)
            outcome(g, c, u, v)
    from .wharf import telemetry

    telemetry(c, g, t)
    if g.mode == "run" and g.assist == 2 and g.instruments and not g.lesson and g.x >= g.gate:
        from .delivery import trace
        from .dispatch import STEPS

        q = trace(g, g.solver, STEPS[g.step_index])
        xx = project(g.x + q.distance, q.sample(q.t)[4])
        yy = round(DECK - 5 - 6 * q.point(q.t)[1] - 3 * lane)
        pg.draw.circle(c, GOLD, (round(xx), yy), 5, 1)
        line(c, GOLD, xx - 7, yy, xx + 7, yy)
        txt(
            c,
            f"{g.solver} {STEPS[g.step_index]:g}",
            max(46, min(594, xx)),
            min(258, yy + 9),
            11,
            GOLD,
            True,
        )
    if g.special and g.cargo == 2 and g.mode in ("ready", "run", "drop"):
        cx, cz, _ = station(g, g.order_ship, t)
        sx = project(cx, cz) - 48 * heading(g, g.order_ship, t)
        for j in range(9):
            age = (t * 0.6 + j / 9) % 1
            pg.draw.circle(
                c,
                "#6e6870",
                (round(sx + age * g.wind * 5), round(182 - 38 * age)),
                round(2 + age * 4),
            )
    if g.mode == "run" and g.mission.index == 4:
        active = 9 <= g.x <= 35
        txt(
            c,
            "SAR +30" if g.scanned else "Q  PINDAI" if active else "SAR  9-35 m",
            540,
            107,
            13,
            MINT if g.scanned else GOLD,
            True,
        )
        if active or g.scanned:
            pg.draw.circle(
                c,
                MINT if g.scanned else GOLD,
                (project(dx, lane), 185),
                10 + int(g.clock * 33) % 35,
                1,
            )
    if g.bump > 0 and not g.crash:
        txt(c, "BENTURAN RINGAN", 320, 110, 17, RED, True)


def manual(g, c):
    sea(c, g.level, g.clock, 0)
    x = round(560 - 100 * g.fx)
    box(c, INK, 12, 243, 178, 21)
    box(c, MINT, 57, 240, 113, 4)
    box(c, INK, 382, 177, 6, 80)
    box(c, RED, 379, 173, 12, 7)
    drone(c, x, round(237 - g.back_h * 5), g.clock, False)
    panel(c, 12, 16, 616, 54)
    txt(c, "Pulang manual     ↑ ↓  Atur tinggi", 30, 24, 17, GOLD)
    txt(c, "Lewati tiang di atas 13 m, lalu turun ke 3 m untuk bonus 25.", 30, 49, 13)
    panel(c, 12, 286, 616, 52)
    txt(
        c,
        f"Tinggi {g.back_h:.1f} m   •   {max(0, 4.5 - g.fx):.1f} s   •   "
        + ("Jalur aman" if g.back_ok else "Tanpa bonus"),
        32,
        301,
        16,
        MINT,
    )
