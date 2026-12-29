"""Pusat operasi dan penerbangan penyelamatan lepas pantai."""

from math import cos, sin

import pygame as pg

from .art import GOLD, INK, MINT, RED, WHITE, box, drone, line, panel, sea, ship, txt
from .controls import button
from .expedition import CHAPTERS
from .navigation import integrate
from .voyage import ALL_PORTS, ENDS, REGIONS

FINAL = (4, 26, 29)
ROUTES = (
    "Dermaga",
    "Sekoci",
    "Pendaratan",
    "Konvoi",
    "Evakuasi",
    "Motor lemah",
    "Konvoi",
    "Kabut",
    "Pendaratan",
    "Badai",
    "Kabut",
    "Motor lemah",
    "Konvoi",
    "Dermaga",
    "Evakuasi",
    "Badai",
    "Pendaratan",
    "Kabut",
    "Sekoci",
    "Derek",
    "Konvoi",
    "Kabut",
    "Kanal",
    "Badai",
    "Dermaga",
    "Sekoci",
    "Hembusan",
    "Pendaratan",
    "Badai",
    "Konvoi",
)
TILES = [pg.Rect(16 + 205 * (j % 3), 53 + 108 * (j // 3), 196, 99) for j in range(6)]
ACTIONS = [pg.Rect(16 + 153 * i, 308, 147, 35) for i in range(4)]


def certs(g):
    return sum(any(f"{d}-{i}" in g.stars for d in (1, 2, 3)) for i in ENDS)


def latest(g):
    for key in reversed(g.checkpoints):
        if key in {f"{d}-{i}" for d in (1, 2, 3) for i in range(30)}:
            return tuple(map(int, key.split("-")))
    return None


def enter(g):
    g.home = g.mode
    g.home_cursor = g.cursor
    from .voyage import region

    g.zone = region(g.cursor) if g.mode == "board" else 0
    g.mode = "world"
    if g.choice not in (1, 2, 3):
        g.choice = 1
    g.mission = None
    g.adventure = False


def begin(g, i, stage=0, chapter=False):
    g.chapter_op = chapter
    if stage == 1:
        g.reserve_seconds = 0
        g.survey = False
    g.shortcut = False
    g.mode = "rescue"
    if g.choice not in (1, 2, 3):
        g.choice = 1
    g.cursor = i
    g.stage = stage
    g.site = i
    g.op = CHAPTERS[i // 3][1] if chapter else ROUTES[i]
    g.time = g.hold = 0.0
    g.rx, g.rv = 85.0, 0.0
    g.state = "fly"
    g.pointer = None
    g.paused = False
    g.limit_time = (46, 39, 33)[max(1, g.choice) - 1] + (4 if stage else 0)
    if chapter:
        g.limit_time += g.aid * 3
    if stage == 3:
        g.limit_time += getattr(g, "reserve_seconds", 0)
    g.ev = 0
    g.goal = 1 if g.op not in ("Konvoi", "Kanal", "Evakuasi") else 2
    g.stops = 0

    g.confirmed = False
    g.armed = g.follow = False
    g.brief = chapter or (
        getattr(g, "interactive", False) and (stage > 0 or not getattr(g, "brief_seen", False))
    )
    g.drop_speed = g.tilt = g.tension = g.rel = g.bounce = 0.0
    g.signal = "Dek belum terkunci"
    g.clean_run = True
    g.reward = 0


def vessel(g, t, index):
    span = 48 if g.op == "Konvoi" else 28
    freq = (0.42 + 0.025 * (g.site % 5)) * (1.35 if g.op in ("Sekoci", "Evakuasi") else 1)
    phase = t * freq + g.site + index
    if g.chapter_op:
        freq2 = 0.48 + 0.04 * (g.site // 3)
        phase += 0.26 * sin(freq2 * t)
        freq += 0.26 * freq2 * cos(freq2 * t)
    scale = -span if index else span
    return (189 if index else 425) + scale * sin(phase), scale * freq * cos(phase)


def target(g, t):
    return vessel(g, t, min(g.stops, g.goal - 1))[0]


def abort(g):
    g.confirmed = False
    g.armed = g.follow = False
    g.drop_speed = 0
    g.pointer = None
    g.clean_run = False


def assist(g):
    return g.choice == 1 or g.pilot_auto


def gust(g, t):
    return (
        (2.5 * sin(3 * t) if g.shortcut else 0)
        + ALL_PORTS[g.site][5]
        + (5 if g.op in ("Badai", "Hembusan") else 1.6) * sin(1.4 * t + g.site)
    )


def clear(g):
    return g.op not in ("Derek", "Kanal") or g.time % 7 > 2.2


def step(g, dt, axis):
    from .career import persist

    if g.paused or g.brief or g.state != "fly":
        return
    old = g.time
    g.time += dt
    deck, speed = vessel(g, g.time, g.stops)
    if g.follow:
        g.pointer = deck + 0.85 * speed
    if g.pointer is not None:
        axis = max(-1, min(1, (g.pointer - g.rx - 0.48 * g.rv) / 42))
    thrust = 92 if g.op == "Motor lemah" or g.stage == 3 else 145

    def force(t, v):
        relative = v - 5 * gust(g, old + t)
        return thrust * axis - 1.4 * v - 0.006 * relative * abs(relative)

    dx, g.rv, n = integrate(g.rv, force, dt, 1e-5)
    g.ev += n
    g.rx += dx
    if not 30 < g.rx < 610:
        g.rx = max(30, min(610, g.rx))
        g.rv = 0
    g.rel = g.rv - speed
    g.tilt += min(1, dt * 6) * (18 * axis - g.tilt)
    g.tension = abs(g.rel) * g.hold / 32
    g.bounce = max(0, g.bounce - dt)
    landing = g.op == "Pendaratan"
    close = abs(g.rx - deck) < (24 if g.choice == 3 and not assist(g) else 31)
    stable = abs(g.rel) < (25 if landing else 32) and abs(g.tilt) < 14
    good = g.armed and close and stable and clear(g) and not g.bounce
    g.signal = (
        ("Pantulan" if landing else "Kait terlepas")
        if g.bounce
        else "Tunggu derek"
        if not clear(g)
        else "Dek di kanan"
        if not close and deck > g.rx
        else "Dek di kiri"
        if not close
        else "Rem perlahan"
        if not stable
        else "Spasi untuk turun"
        if not g.armed
        else "Stabil"
    )
    if not landing and g.tension > 1 and g.armed:
        abort(g)
        g.signal = "Kait terlepas"
        g.bounce = 0.6
    if landing:
        # Kecepatan dalam bagian tinggi pendekatan per detik.
        demand = (0.22 if g.hold > 0.68 else 0.70) if good else -0.75
        g.drop_speed += min(1, dt * 4) * (demand - g.drop_speed)
        g.hold = max(0, min(1, g.hold + g.drop_speed * dt))
        if g.hold == 1 and (not good or g.drop_speed > 0.36 or abs(g.rel) > 20 or abs(g.tilt) > 10):
            abort(g)
            g.bounce = 0.55
            g.hold = 0.82
    else:
        g.hold = max(0, min(1, g.hold + dt * (0.86 if good else -1.5)))
    if g.choice == 2 and not assist(g) and not landing:
        if not good:
            g.confirmed = False
        elif g.hold >= 0.95 and not g.confirmed:
            g.hold = 0.95
            g.signal = "Spasi lepas kait"
    if g.hold >= 1:
        g.stops += 1
        g.confirmed = False
        g.armed = g.follow = False
        g.pointer = None
        g.hold = int(g.stops == g.goal)
        if g.stops == g.goal:
            g.state = "clear"
            if g.chapter_op:
                from .expedition import complete

                return complete(g)
            if g.stage == 1:
                g.survey = g.clean_run
            if g.stage == 2:
                g.reserve_seconds = min(
                    10, int(max(0, g.limit_time - g.time) / 6) + 4 * int(g.shortcut)
                )
            code = "final" if g.stage == 3 else str(g.site)
            if g.stage in (1, 2):
                return
            if code not in g.rescued:
                g.reward = (
                    200
                    if g.stage == 3
                    else 35 + 5 * (g.choice - 1) * int(g.clean_run and not assist(g))
                )
                if landing and g.clean_run and not assist(g) and abs(g.rel) < 8 and abs(g.tilt) < 5:
                    g.reward += 15
                g.credits += g.reward
                g.rescued.add(code)
                persist(g)
    elif g.time >= g.limit_time:
        g.state = "timeout"


def key(g, k):
    if g.mode == "world":
        if k == pg.K_ESCAPE:
            g.mode = g.home
            g.cursor = g.home_cursor
        elif k in (pg.K_LEFT, pg.K_RIGHT, pg.K_UP, pg.K_DOWN):
            g.zone = (g.zone + {pg.K_LEFT: -1, pg.K_RIGHT: 1, pg.K_UP: -3, pg.K_DOWN: 3}[k]) % 6
        elif k == pg.K_RETURN:
            g.board(g.choice if 1 <= g.choice <= 3 else 1)
            g.select_region(g.zone)
        elif k == pg.K_f and certs(g) == 6:
            begin(g, FINAL[0], 1)
        elif k in (pg.K_h, pg.K_d):
            g.board(g.choice if 1 <= g.choice <= 3 else 1)
            g.select_region(g.zone)
            g.key(pg.K_l if k == pg.K_h else pg.K_d)
        return
    if k == pg.K_ESCAPE:
        g.board(g.choice)
        g.cursor = g.site
    elif g.brief:
        if k == pg.K_q and g.stage == 2 and getattr(g, "survey", False):
            g.shortcut = not g.shortcut
        if k in (pg.K_RETURN, pg.K_SPACE):
            g.brief = False
            g.brief_seen = True
    elif k in (pg.K_LEFT, pg.K_RIGHT) and not g.paused:
        g.pointer = None
        g.follow = False
    elif k == pg.K_h and not g.paused and g.state == "fly":
        g.manual_nav = not getattr(g, "manual_nav", False)
    elif k == pg.K_x and not g.paused and g.state == "fly":
        abort(g)
    elif k == pg.K_p and g.state == "fly":
        g.paused = not g.paused
    elif g.paused:
        return
    elif k in (pg.K_SPACE, pg.K_RETURN):
        if g.state == "timeout":
            if g.chapter_op:
                g.errors += 1
                from .career import checkpoint

                checkpoint(g)
            begin(g, g.site, g.stage, g.chapter_op)
        elif g.state == "clear":
            if g.chapter_op:
                from .voyage import ENDS

                g.chapter_op = False
                if g.site in ENDS:
                    g.board(g.choice)
                else:
                    g.begin(g.site + 1)
            elif 0 < g.stage < 3:
                begin(g, FINAL[g.stage], g.stage + 1)
            else:
                g.board(g.choice)
                g.cursor = g.site
        elif assist(g) or abs(g.rx - target(g, g.time)) <= (72 if g.choice == 2 else 32):
            if g.armed and g.hold >= 0.95:
                g.confirmed = True
            g.armed = True
            g.follow = assist(g) or g.choice == 2


def mouse(g, x, y, click):
    if g.mode == "world":
        for j, r in enumerate(TILES):
            if r.collidepoint(x, y):
                g.zone = j
    if not click:
        return
    if g.mode == "world":
        for i, r in enumerate(TILES):
            if r.collidepoint(x, y):
                g.zone = i
                return key(g, pg.K_RETURN)
        for r, k in zip(ACTIONS, (pg.K_ESCAPE, pg.K_h, pg.K_d, pg.K_f)):
            if r.collidepoint(x, y):
                return key(g, k)
    elif x < 100 and y < 45:
        key(g, pg.K_ESCAPE)
    elif g.brief or g.state != "fly":
        key(g, pg.K_RETURN)
    elif g.paused:
        key(g, pg.K_p)
    else:
        if y >= 277:
            key(g, pg.K_x if x > 520 else pg.K_SPACE)
        else:
            g.follow = False
            g.pointer = x


def draw(g, c):
    from .atlas import chart

    if g.mode == "world":
        from . import sunport as ui

        c.fill(ui.PAPER)
        box(c, ui.PINE, 0, 0, 640, 46)
        box(c, ui.BRASS, 0, 44, 640, 3)
        txt(c, "ATLAS DUNIA", 19, 14, 21, GOLD)
        txt(c, f"{len(g.chapters)}/10 bab", 177, 19, 13, WHITE)
        txt(c, f"{g.delivered} kiriman    {g.medals} medali    {g.credits} koin", 270, 20, 13, MINT)
        for j, r in enumerate(TILES):
            panel(c, *r, ui.CORAL if j == g.zone else ui.PINE, ui.SUN if j == g.zone else ui.BRASS)
            c.blit(pg.transform.scale(chart(j), (r.w - 8, 66)), (r.x + 4, r.y + 4))
            from .voyage import STARTS

            places = range(STARTS[j], ENDS[j] + 1)
            cleared = sum(any(f"{d}-{i}" in g.stars for d in (1, 2, 3)) for i in places)
            chapters = {i // 3 for i in places}
            txt(c, REGIONS[j], r.x + 9, r.y + 72, 13, WHITE)
            txt(
                c,
                f"{cleared}/{len(places)} pelabuhan   {len(chapters & g.chapters)}/{len(chapters)} bab",
                r.x + 9,
                r.y + 84,
                10,
                MINT,
            )
            txt(
                c,
                "Lulus" if any(f"{d}-{ENDS[j]}" in g.stars for d in (1, 2, 3)) else "",
                r.right - 52,
                r.y + 71,
                12,
                WHITE,
            )
        txt(
            c,
            f"{certs(g)}/6 sertifikat    {len(g.rescued - {'final'})}/30 operasi    "
            + ("Global Rescue selesai" if "final" in g.rescued else "R di peta untuk operasi"),
            22,
            278,
            13,
            ui.COCOA,
        )
        for i, (r, label) in enumerate(
            zip(
                ACTIONS,
                (
                    "Esc  Kembali",
                    "H  Hanggar",
                    "D  Harian",
                    "F  Global Rescue" if certs(g) == 6 else "Final terkunci",
                ),
            )
        ):
            button(c, r, label, i == 3 and certs(g) == 6)
        return
    t = g.time
    port = ALL_PORTS[g.site]
    from . import sunport as ui
    from .harbor import port_scene

    sea(c, port[2], t, 0, port=True)
    port_scene(c, g.site, port[2], t, 0, g.visual)
    if g.visual:
        from .ports import daylight

        daylight(c, port[2], t, g.stage)
    x = target(g, t)
    y = 237 + 4 * sin(t * 2)
    storm = g.op in ("Badai", "Hembusan") or g.stage > 1
    if storm:
        light = pg.Surface((640, 277), pg.SRCALPHA)
        light.fill(
            (239, 246, 255, 105) if 1.1 < t % 6 < 1.21 else (20, 28, 72, int(62 + 21 * sin(t)))
        )
        c.blit(light, (0, 0))
        for j in range(96):
            u = (j * 83 + gust(g, t) * t * 3) % 640
            v = (j * 31 + 190 * t) % 269
            line(c, "#9cbacd", u, v, u + 2, v + 6)
    active = min(g.stops, g.goal - 1)
    for index in range(g.goal):
        u = vessel(g, t, index)[0]
        if index == 0 and g.op in ("Sekoci", "Evakuasi"):
            box(c, INK, u - 32, y, 64, 13)
            box(c, "#ff8347", u - 31, y + 2, 62, 8)
            for offset in (-21, 19):
                box(c, GOLD, u + offset, y - 13, 7, 13)
                box(c, WHITE, u + offset, y - 19, 7, 6)
                line(c, WHITE, u + offset, y - 8, u + offset - 6, y - 13 - 6 * sin(7 * t), 2)
        else:
            ship(c, round(u), t, -1 if index else 1, port[2], round(y), alternate=bool(index))
        if index != active:
            panel(c, round(u) - 28, round(y) - 8, 56, 10, ui.COCOA, ui.BRASS)
            txt(c, "OK" if index < active else "2", u, y - 39, 15, WHITE, True)
    if g.op in ("Derek", "Kanal"):
        box(c, INK, 563, 52, 8, 205)
        box(c, GOLD, 330, 53, 241, 6)
        hook = 100 + 78 * max(0, min(1, (2.45 - t % 7) * 4, (t % 7) * 4))
        line(c, INK, x + 27, 58, x + 27, hook, 2)
        box(c, "#d8613b", x + 12, hook, 31, 17)
    color = MINT if clear(g) and abs(g.rx - x) < 31 else GOLD
    if not clear(g):
        box(c, RED, x - 45, y - 22, 90, 6)
        txt(c, "Tunggu", x, y - 44, 13, RED, True)
    else:
        box(c, color, x - 32, y - 3, 64, 4)
    if g.op == "Kabut":
        mist = pg.Surface((640, 63), pg.SRCALPHA)
        mist.fill((196, 218, 224, 134))
        c.blit(mist, (0, 144 + 20 * sin(t)))
    landing = g.op == "Pendaratan"
    h = 102 + g.hold * (y - 100) if landing else 102
    if g.state == "fly" and (assist(g) or not getattr(g, "manual_nav", False)):
        aim = target(g, t + 0.7)
        for j in range(6):
            box(c, ui.SUN, aim - 1, 162 + 7 * j, 3, 4)
        pg.draw.polygon(c, ui.SUN, [(aim - 6, 205), (aim + 6, 205), (aim, 212)])
    sprite = pg.Surface((104, 74), pg.SRCALPHA)
    drone(sprite, 52, 37, t, False, 1)
    sprite = pg.transform.rotate(sprite, -g.tilt)
    from .motion import sprite as place

    place(g, c, sprite, g.rx, h)
    if not landing:
        v = h + 13 + g.hold * (y - h - 17)
        line(c, WHITE, g.rx, h, g.rx, v, 2)
        box(c, RED, g.rx - 6, v - 3, 12, 7)
        box(c, WHITE, g.rx - 1, v - 2, 2, 5)
    panel(c, 8, 7, 624, 37, ui.PINE, ui.BRASS)
    txt(c, "Esc  Peta", 20, 18, 13, MINT)
    txt(c, port[0] + "  /  " + g.op, 115, 17, 15, GOLD)
    txt(c, f"{gust(g, t):+.1f} m/s    {max(0, g.limit_time - t):.1f} s", 442, 18, 14)
    panel(c, 9, 277, 622, 75, ui.PINE, ui.BRASS)
    txt(
        c,
        (
            "GLOBAL RESCUE  " + str(g.stage) + "/3"
            if g.stage
            else "OPERASI  " + str(g.stops + 1 if g.stops < g.goal else g.goal) + "/" + str(g.goal)
        ),
        23,
        289,
        15,
        GOLD,
    )
    box(c, "#325871", 255, 294, 338, 7)
    box(c, MINT, 255, 294, 338 * g.hold, 7)
    info = f"Turun {max(0, g.drop_speed) * 100:.0f}%/s" if landing else f"Tegangan {g.tension:.0%}"
    txt(c, f"{g.signal}     Δv {g.rel:+.0f} px/s     {info}", 24, 311, 13, MINT)
    txt(c, "← → / klik    Spasi turun    H bidik    P jeda", 24, 330, 12)
    ui.sign(c, pg.Rect(416, 311, 96, 33), "Spasi", g.armed)
    ui.sign(c, pg.Rect(522, 311, 96, 33), "X  Batal", False, 13, "red")
    if g.brief:
        title = (
            "Bab " + str(g.site // 3 + 1) + " • " + CHAPTERS[g.site // 3][0]
            if g.chapter_op
            else "Global Rescue"
            if g.stage
            else "Latihan operasi"
        )
        ui.sheet(c, (58, 68, 524, 213), title, g.op.upper())
        for j, msg in enumerate(
            (
                "Panah atau klik untuk bergerak. Kuning = dek 0,7 s lagi.",
                "Spasi mengaktifkan bantuan penuh."
                if assist(g)
                else "Spasi ≤72 px untuk kunci. Tekan lagi saat diminta."
                if g.choice == 2
                else "Spasi dalam jarak 32 px, lalu ikuti laju kapal.",
                "Jaga laju relatif dekat nol. X membatalkan pendekatan.",
                f"Bantuan +{g.aid * 3} s • "
                + ("Daratkan drone di dek." if landing else "Angkat muatan saat aman.")
                if g.chapter_op
                else "Selesaikan tanpa X untuk membuka jalur cepat."
                if g.stage == 1
                else (
                    "Q  Jalur cepat • angin naik, +4 s di Sydney"
                    if g.shortcut
                    else "Q  Jalur tenang • tekan Q untuk jalur cepat"
                )
                if g.stage == 2 and g.survey
                else "Waktu tersisa menambah cadangan di Sydney."
                if g.stage == 2
                else f"Motor lemah • cadangan +{g.reserve_seconds} s"
                if g.stage == 3
                else "Pilih Auto lepas di Pengaturan untuk bantuan penuh.",
            )
        ):
            txt(c, msg, 84, 124 + j * 26, 14, ui.PINE)
        ui.sign(c, pg.Rect(188, 230, 264, 34), "Enter   Mulai operasi", True)
        return
    if g.paused or g.state != "fly":
        final = g.stage == 3 and g.state == "clear"
        panel(c, 75, 97, 490, 135, ui.PINE, ui.BRASS)
        txt(
            c,
            "JEDA"
            if g.paused
            else "SERTIFIKAT  •  GLOBAL RESCUE"
            if final
            else f"Bab {g.site // 3 + 1} selesai  •  +{g.reward} koin"
            if g.chapter_op and g.state == "clear"
            else "Operasi selesai"
            if g.state == "clear"
            else "Waktu habis",
            320,
            118,
            20,
            GOLD,
            True,
        )
        txt(
            c,
            "Kapten Armada   /   Enam wilayah"
            if final
            else CHAPTERS[g.site // 3][2]
            if g.chapter_op and g.state == "clear"
            else f"RK45   {g.ev} evaluasi   •   {t:.1f} s     +{g.reward} koin",
            320,
            157,
            14,
            MINT,
            True,
        )
        txt(
            c,
            "P  Lanjut"
            if g.paused
            else "Enter   Coba lagi"
            if g.state == "timeout"
            else "Enter   Lanjut",
            320,
            193,
            15,
            WHITE,
            True,
        )
