"""Pusat operasi dan penerbangan penyelamatan lepas pantai."""

from math import sin

import pygame as pg

from .art import GOLD, INK, MINT, RED, WHITE, box, drone, line, panel, sea, ship, txt
from .controls import button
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


def begin(g, i, stage=0):
    g.mode = "rescue"
    if g.choice not in (1, 2, 3):
        g.choice = 1
    g.cursor = i
    g.stage = stage
    g.site = i
    g.op = ROUTES[i]
    g.time = g.hold = 0.0
    g.rx, g.rv = 85.0, 0.0
    g.state = "fly"
    g.pointer = None
    g.paused = False
    g.limit_time = (46, 39, 33)[max(1, g.choice) - 1] + (4 if stage else 0)
    g.ev = 0
    g.goal = 1 if g.op not in ("Konvoi", "Kanal", "Evakuasi") else 2
    g.stops = 0


def target(g, t):
    i = g.site
    toward = 1 if not g.stops else -1
    span = 48 if g.op == "Konvoi" else 28
    return (425 if not g.stops else 189) + toward * span * sin(t * (0.42 + 0.025 * (i % 5)) + i)


def gust(g, t):
    return ALL_PORTS[g.site][5] + (5 if g.op in ("Badai", "Hembusan") else 1.6) * sin(
        1.4 * t + g.site
    )


def clear(g):
    return g.op not in ("Derek", "Kanal") or g.time % 7 > 2.2


def step(g, dt, axis):
    from .career import persist

    if g.paused or g.state != "fly":
        return
    old = g.time
    g.time += dt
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
    good = abs(g.rx - target(g, g.time)) <= 31 and abs(g.rv) < 42 and clear(g)
    g.hold = max(
        0, min(1, g.hold + dt * ((0.65 if g.op == "Pendaratan" else 1.05) if good else -1.8))
    )
    if g.hold >= 1:
        g.stops += 1
        g.hold = int(g.stops == g.goal)
        if g.stops == g.goal:
            g.state = "clear"
            code = "final" if g.stage == 3 else str(g.site)
            if g.stage in (1, 2):
                return
            if code not in g.rescued:
                g.credits += 200 if g.stage == 3 else 35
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
        g.mode = "board"
        g.paused = False
    elif k in (pg.K_LEFT, pg.K_RIGHT):
        g.pointer = None
    elif k == pg.K_p:
        g.paused = not g.paused
    elif k in (pg.K_SPACE, pg.K_RETURN):
        if g.state == "timeout":
            begin(g, g.site, g.stage)
        elif g.state == "clear":
            if 0 < g.stage < 3:
                begin(g, FINAL[g.stage], g.stage + 1)
            else:
                g.mode = "board"
        else:
            g.pointer = target(g, g.time)


def mouse(g, x, y, click):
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
    elif g.state != "fly":
        key(g, pg.K_RETURN)
    elif g.paused:
        key(g, pg.K_p)
    else:
        g.pointer = x


def draw(g, c):
    from .atlas import chart

    if g.mode == "world":
        c.fill("#091d32")
        txt(c, "ATLAS DUNIA", 19, 14, 21, GOLD)
        txt(c, f"{g.delivered} kiriman    {g.medals} medali    {g.credits} koin", 270, 20, 13, MINT)
        for j, r in enumerate(TILES):
            panel(c, *r, INK, GOLD if j == g.zone else "#35607a")
            c.blit(pg.transform.scale(chart(j), (r.w - 8, 66)), (r.x + 4, r.y + 4))
            txt(c, REGIONS[j], r.x + 10, r.y + 75, 14, WHITE)
            txt(
                c,
                "Lulus" if any(f"{d}-{ENDS[j]}" in g.stars for d in (1, 2, 3)) else str(j + 1),
                r.right - 52,
                r.y + 75,
                12,
                MINT,
            )
        txt(
            c,
            f"{certs(g)}/6 sertifikat    {len(g.rescued - {'final'})}/30 operasi    "
            + ("Global Rescue selesai" if "final" in g.rescued else "R di peta untuk operasi"),
            22,
            278,
            13,
            GOLD,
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
    sea(c, port[2], t, 0)
    x = target(g, t)
    y = 237 + 4 * sin(t * 2)
    storm = g.op in ("Badai", "Hembusan") or g.stage > 1
    if storm:
        for j in range(96):
            u = (j * 83 + gust(g, t) * t * 3) % 640
            v = (j * 31 + 190 * t) % 269
            line(c, "#9cbacd", u, v, u + 2, v + 6)
    if g.goal == 2:
        second = (189 if not g.stops else 425) + 14 * sin(t * 0.55)
        ship(c, round(second), t, -1, port[2], round(y - 9))
    if g.op in ("Sekoci", "Evakuasi"):
        box(c, INK, x - 32, y, 64, 13)
        box(c, "#ff8347", x - 31, y + 2, 62, 8)
        for u in (-21, 19):
            box(c, GOLD, x + u, y - 13, 7, 13)
            box(c, WHITE, x + u, y - 19, 7, 6)
            line(c, WHITE, x + u, y - 8, x + u - 6, y - 13 - 6 * sin(7 * t), 2)
    else:
        ship(c, round(x), t, 1, port[2], round(y))
    if g.op == "Derek":
        box(c, INK, 563, 52, 8, 205)
        box(c, GOLD, 330, 53, 241, 6)
        line(c, INK, x + 27, 58, x + 27, 100 + 78 * (1 if not clear(g) else 0), 2)
        box(c, "#d8613b", x + 12, 100 + 78 * (1 if not clear(g) else 0), 31, 17)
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
    h = 102 + g.hold * (y - 117) if landing else 102
    drone(c, round(g.rx), round(h), t, False, 1)
    if not landing:
        v = h + 13 + g.hold * (y - h - 17)
        line(c, WHITE, g.rx, h, g.rx, v, 2)
        box(c, RED, g.rx - 6, v - 3, 12, 7)
        box(c, WHITE, g.rx - 1, v - 2, 2, 5)
    panel(c, 8, 7, 624, 37)
    txt(c, "Esc  Peta", 20, 18, 13, MINT)
    txt(c, port[0] + "  /  " + g.op, 115, 17, 15, GOLD)
    txt(c, f"{gust(g, t):+.1f} m/s    {max(0, g.limit_time - t):.1f} s", 442, 18, 14)
    panel(c, 9, 277, 622, 75)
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
    txt(c, "← →  Kendali    Spasi  Bidik    Tahan posisi di atas dek    P  Jeda", 23, 321, 13)
    if g.paused or g.state != "fly":
        final = g.stage == 3 and g.state == "clear"
        panel(c, 75, 97, 490, 135)
        txt(
            c,
            "JEDA"
            if g.paused
            else "SERTIFIKAT  •  GLOBAL RESCUE"
            if final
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
            else f"RK45   {g.ev} evaluasi   •   {t:.1f} s",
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
