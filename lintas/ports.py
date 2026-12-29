"""Mekanik regional Ports of the World. Semua parameter adalah model game."""

from math import sin


def crossing(kind, x0, y0, x1, y1):
    """Potong segmen relatif terhadap zona terbuka rintangan. Waktu fraksional."""
    lo, hi = 0.0, 1.0
    bounds = [(x0, x1, 1.5), (-x0, -x1, 1.5)]
    if kind == "B":
        bounds.extend([(y0, y1, 1.9), (-y0, -y1, 1.9)])
    elif kind == "M":
        bounds.append((y0, y1, 0))
    else:
        bounds.append((-y0, -y1, 0))
    for start, end, limit in bounds:
        if start >= limit and end >= limit:
            return None
        if start >= limit:
            lo = max(lo, (limit - start) / (end - start))
        elif end >= limit:
            hi = min(hi, (limit - start) / (end - start))
    return lo if lo < hi else None


def thermal_step(g, power, dt):
    """Trapesium eksplisit. Daya dalam unit permainan per detik."""
    ambient = 27 - 2 * g.sky

    def rate(t):
        return 0.83 * power * (1 + (100 - min(g.rotors)) * 0.004) - 0.075 * (t - ambient)

    initial = rate(g.temperature)
    g.temperature += dt * (initial + rate(g.temperature + dt * initial)) / 2


def squall(t, phase):
    if not 2 < t < 8:
        return 0.0
    return sin((t - 2) * 0.5235987755982988) ** 2 * sin(1.6 * t + phase)


def premium(g):
    return 55 + 5 * min(5, sum(g.stars.values()) // 15)


def charter_allowed(g):
    return not (
        g.endless
        or g.daily
        or g.lesson
        or g.locked
        or g.leg
        or g.errors
        or g.academy
        or (g.expedition and g.mission.total == 2 and g.mission.index % 3 == 2)
    )


def low_power(g):
    return getattr(g, "battery", 100) <= 0.24 * getattr(g, "capacity", 100)


def choose(g):
    if not charter_allowed(g):
        return
    g.charter = (g.charter + 1) % 3
    g.reverse_route = False
    detour = g.detour
    custom = g.custom_rig
    settings = g.rig, g.payout, g.plan_h, g.plan_v
    active, previous = g.special, g.cargo
    g.dock()
    if detour:
        from .expedition import choose_lane

        choose_lane(g)
    if custom:
        from dataclasses import replace

        g.rig, g.payout, g.plan_h, g.plan_v = settings
        g.custom_rig = True
        g.cfg = g.live = replace(g.cfg, altitude=g.plan_h, speed=g.plan_v)
    g.special = active
    if active and previous != g.cargo:
        from .ops import order_request

        g.warning_text = "Titipan aktif • " + order_request(g) + "   F untuk batal"
        g.warning = 1.8


def radio(g):
    if low_power(g):
        return "PILOT   Daya rendah"
    if g.temperature > 62:
        return "MOTOR   Panas • kurangi laju"
    if g.restricted():
        return "ATC   Jalur ditutup sementara"
    if getattr(g, "diversion", None) is not None and g.elapsed - g.diversion < 2:
        return "ATC   Kapal bergeser 2 m"
    if g.charter and 1 < g.elapsed < 3:
        return "ATC   Angin berubah di depan"
    if g.elapsed < 1.5:
        return f"{g.ship_name.upper()}   Kami siap menerima"
    if g.target != g.order_ship:
        return "ATC   Periksa kapal tujuan"
    if g.x >= g.gate:
        return f"{g.ship_name.upper()}   Dek terbuka"
    return ""


def radar(c, g):
    from . import sunport as ui
    from .art import GOLD, MINT, RED, WHITE, box, panel, txt
    from .delivery import station

    panel(c, 361, 322, 76, 26, ui.COCOA, ui.BRASS)
    box(c, ui.TEAL, 366, 336, 65, 1)

    def loc(x):
        return 366 + min(63, max(0, round(0.69 * x)))

    for j in range(len(g.hazards)):
        h, _ = g.hazard(j)
        box(c, RED, loc(h), 332, 2, 9)
    for i in range(1 + int(g.convoy)):
        box(
            c,
            MINT if i == g.order_ship else GOLD,
            loc(station(g, i, g.elapsed)[0]) - 2,
            338 - 8 * i,
            6,
            3,
        )
    box(c, WHITE, loc(g.x), 329, 3, 7)
    txt(c, "H", 366, 323, 9, GOLD)


def daylight(c, level, t, leg):
    import pygame as pg

    # Satu siklus pencahayaan artistik dipercepat.
    phase = (t / 120 + 0.22 * leg + 0.25 * level) % 1
    colors = (
        (255, 182, 119, 22),
        (255, 239, 187, 6),
        (218, 98, 64, 35),
        (17, 25, 76, 86),
        (255, 182, 119, 22),
    )
    k = int(phase * 4)
    tint = pg.Color(*colors[k]).lerp(colors[k + 1], phase * 4 - k)
    layer = pg.Surface((640, 276), pg.SRCALPHA)
    layer.fill(tint)
    c.blit(layer, (0, 0))
