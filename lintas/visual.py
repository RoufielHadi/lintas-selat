"""Pixel art untuk kampanye, pada kanvas 640 × 360."""

from math import cos, degrees, sin

import pygame as pg

from .art import DECK, GOLD, INK, MINT, RED, WHITE, box, drone, line, panel, sea, txt
from .career import options
from .delivery import BONUS, GOALS, TITLES, canopy, heading
from .menus import EDGE, MODES, PALE, STEEL
from .voyage import CELLS, GO, SKY, Mission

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
    shade.fill((3, 10, 26, 190))
    c.blit(shade, (0, 0))
    n = g.overlay
    title = {
        "shop": f"Bengkel   /   {g.credits} koin",
        "settings": "Pengaturan",
        "badges": "Pencapaian",
        "pause": "Jeda",
        "restart": "Ulangi level?",
        "exit": "Keluar dari misi?",
    }[n]
    panel(c, 119, 17, 402, 327)
    txt(c, title, 141, 29, 20, GOLD)
    gap = 24 if n == "settings" else 31
    for i, row in enumerate(options(g)):
        active = i == g.tab
        panel(c, 138, 66 + gap * i, 364, gap - 3, GOLD if active else STEEL)
        txt(c, row, 151, 69 + gap * i, 14, INK if active else WHITE)
    hint = "ESC Kembali     Panah pilih   Enter ubah"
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
            "Tamatkan 36 level",
            "Buka Tab pada hasil Simulation",
        )[g.tab]
    txt(c, hint, 320, 319, 12, MINT, True)


def map_screen(g, c, star):
    m = Mission(g.choice, g.cursor)
    c.fill("#10233d")
    for j in range(24):
        line(c, "#193552", j * 32, 0, j * 32, 360)
        line(c, "#193552", 0, j * 24, 640, j * 24)
    from .dispatch import rank

    txt(
        c,
        f"{rank(g)}  •  {len(g.unique)} unik   •   {g.medals} medali",
        21,
        40,
        12,
        PALE,
    )
    txt(c, "Nusantara", 20, 10, 22, GOLD)
    txt(c, MODES[g.choice].upper(), 165, 16, 14, MINT)
    star(c, 338, 23, GOLD)
    txt(
        c,
        f"{sum(g.stars.get(f'{g.choice}-{k}', 0) for k in range(12))}/36    {g.credits} koin    Seed {g.seed}",
        355,
        15,
        13,
    )
    from .express import fleet

    fleet(g, c)
    islands = [
        [(48, 62), (85, 72), (144, 135), (157, 168), (139, 172), (91, 125)],
        [(136, 178), (208, 185), (246, 201), (185, 200)],
        [(184, 91), (219, 80), (253, 58), (263, 101), (242, 156), (190, 140), (172, 113)],
        [
            (293, 160),
            (282, 114),
            (300, 90),
            (340, 80),
            (324, 100),
            (306, 105),
            (306, 124),
            (333, 117),
            (319, 138),
            (338, 158),
            (319, 160),
            (302, 140),
        ],
        [
            (454, 106),
            (476, 99),
            (501, 124),
            (547, 112),
            (610, 133),
            (611, 195),
            (563, 174),
            (531, 150),
            (496, 149),
            (472, 126),
        ],
        [(338, 215), (375, 200), (379, 213), (345, 225)],
    ]
    for k in range(7):
        x = 245 + 17 * k
        islands.append([(x, 198), (x + 11, 196 + k % 2 * 6), (x + 15, 204), (x + 4, 206)])
    for k in range(14):
        x = 358 + k * 31 % 88
        y = 81 + k * 53 % 94
        islands.append([(x, y), (x + 9, y - 4), (x + 6, y + 10), (x + 1, y + 9)])
    for shape in islands:
        for d, col in [(4, "#17627a"), (1, "#68b99f"), (-2, "#337e79")]:
            pg.draw.polygon(c, col, [(x, y + d) for x, y in shape])
    for i, (left, right) in enumerate(zip(CELLS, CELLS[1:])):
        a, b = pg.Vector2(left.center), pg.Vector2(right.center)
        length = (b - a).length()
        for j in range(18, int(length) - 15, 7):
            pt = a.lerp(b, j / length)
            box(c, GOLD if g.unlocked(i + 1) else "#597891", pt.x, pt.y, 3, 2)
    for i, cell in enumerate(CELLS):
        x, y = cell.center
        active = i == g.cursor
        done = f"{g.choice}-{i}" in g.stars
        color = GOLD if active else MINT if done else WHITE if g.unlocked(i) else "#587390"
        if active:
            pg.draw.circle(c, GOLD, (x, y), 16 + int(2 * sin(5 * g.clock)), 1)
        pg.draw.circle(c, INK, (x, y), 13)
        pg.draw.circle(c, color, (x, y), 10)
        txt(c, str(i + 1), x, y - 7, 13, INK, True)
    panel(c, 15, 230, 610, 89)
    txt(c, f"{g.cursor + 1:02}   {m.port[0]}", 28, 238, 17, GOLD)
    rep = sum(g.stars.values())
    txt(c, f"Reputasi {rep}/108", 301, 239, 13, MINT)
    txt(c, f"{TITLES[g.cursor]}   /   {SKY[m.sky]}   /   {m.total} peti", 28, 263, 13, MINT)
    txt(c, GOALS[g.cursor], 28, 286, 13)
    for j in range(3):
        star(c, 505 + j * 22, 248, GOLD if g.stars.get(m.code, 0) > j else EDGE)
    ok = g.unlocked(g.cursor)
    panel(c, *GO, GOLD if ok else STEEL)
    label = "Lanjut" if m.code in g.checkpoints else "Mulai"
    txt(
        c,
        "Enter  " + label if ok else f"Kunci  {g.cursor:02}",
        GO.centerx,
        GO.y + 9,
        14,
        INK if ok else WHITE,
        True,
    )
    txt(
        c,
        "Esc Balik  B Bengkel   Y Trofi   N Seed   E Survival   O Opsi   D Harian",
        320,
        331,
        12,
        PALE,
        True,
    )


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
    c.blit(body, body.get_rect(center=center))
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
        if t < 1.45:
            crate(c, x, y + sin(t * 12) * 2 + max(0, t - 0.7) * 28, g.cargo)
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
        for side in (-1, 1):
            box(c, WHITE, u + side * 2, y + 2, 2, 3 + sin(20 * t) * side)
        drift = -16 * b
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


def flight_scene(g, c, landscape, obstacles):
    follow = min(g.fx, 2.2) if g.mode in ("win", "lose", "result") and g.release is not None else 0
    t = g.elapsed + follow
    r = g.route
    from .delivery import elevation, station

    sx = r.ship(t)
    # Proyeksi serong untuk membedakan jalur konvoi.
    lane = g.lane_z

    def project(x, z):
        return screen(x) - round(26 * z)

    elapsed = 0 if g.release is None else g.elapsed - g.release
    dx = g.x + g.live.speed * elapsed
    camera = min(dx * 0.76 - 22, sx - 17)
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
            camera = dx - 45
        camera = max(px - 85, min(camera, px - 18))

    def screen(x):
        return round(6 * (x - camera)) + round(26 * lane)

    sea(c, g.level, g.clock, camera * 6)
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
        u = round(600 - 150 * t)
        box(c, INK, u, 98, 32, 10)
        box(c, RED, u + 27, 101, 31, 3)
        line(c, WHITE, u - 10, 94, u + 45, 94, 2)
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
        vessel(g, c, project(cx, cz), DECK - 6 * elevation(g, ship, t) - 3 * cz, t, pitch, ship)
    if g.ghost and g.mode == "run" and g.assist:
        old, when, z = g.ghost
        for i in range(24):
            a, b = old.point(old.t * i / 23)
            box(c, "#3494e0", project(old.origin + a, z), DECK - 5 - 6 * b - 3 * z, 2, 2)
        panel(c, 412, 64, 176, 21)
        txt(c, f"Lepas lalu {when:.2f} s", 424, 67, 12, WHITE)
    if g.release is None:
        obstacles(g, c, lambda u: project(u, lane))
    x = project(dx, lane)
    y = DECK - 5 - round(6 * g.live.altitude) - 3 * lane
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
                box(body, RED, 20 + 40 * (i % 2), 20 + 9 * (i // 2), 5, 4)
        if g.release is None:
            swing = round(
                3 * sin(4 * g.clock / g.live.mass**0.5) * min(1, abs(g.wind) * 0.2)
                - g.inertia * 4
                + g.tilt * 0.16
            )
            for side in (-1, 1):
                line(body, WHITE, 42 + side * 7, 32, 42 + swing + side * 4, 39)
            crate(body, 42 + swing, 42, g.cargo)
        body = pg.transform.rotate(body, angle)
        c.blit(body, body.get_rect(center=(x, round(y - 6))))
        if g.battery < 24 and int(g.clock * 8) % 2:
            pg.draw.circle(c, RED, (x, int(y - 32)), 4)
    if g.release is None and g.mode == "run" and g.assist and g.x >= g.gate:
        for j in range(1, 18 if g.assist == 2 else 10):
            a, b, _, _, z, *_ = g.prediction.sample(g.prediction.t * j / 18)
            box(c, WHITE, project(g.x + a, z), DECK - 5 - 6 * b - 3 * z, 2, 2)
    if g.release is not None:
        z = g.flight.sample(min(elapsed, g.flight.t))[4]
        u = project(px, z)
        v = round(DECK - 5 - 6 * py - 3 * z)
        if g.mode == "drop":
            if g.rig == 2:
                sag = 3 * sin(elapsed * 9) * max(0, 1 - elapsed)
                mid = ((x + u) / 2 + sag, (y + v) / 2)
                line(c, WHITE, x, y - 5, *mid, 2)
                line(c, WHITE, *mid, u, v, 2)
                box(c, GOLD, u - 2, v - 8, 4, 4)
            if g.rig == 1:
                f = canopy(elapsed)
                w = round((21 if "Parasut" in g.gear else 17) * f)
                lean = round(f * (1.1 * g.wind + 2 * sin(elapsed * 6)))
                for side in (-1, 1):
                    line(c, WHITE, u, v - 4, u + lean + side * w, v - 4 - 22 * f)
                for j in range(-w, w + 1):
                    h = int((w * w - j * j) ** 0.5 * 0.64)
                    box(
                        c,
                        RED if (j + w) // 6 % 2 else WHITE,
                        u + lean + j,
                        v - 5 - 22 * f - h + round(f * sin(j * 0.36 + g.clock * 6)),
                        1,
                        h + 2,
                    )
            crate(c, u, v, g.cargo)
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
        pg.draw.circle(c, GOLD, (xx, yy), 5, 1)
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
