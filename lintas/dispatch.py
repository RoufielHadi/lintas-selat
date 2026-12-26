"""Kontrak, analisis sebelum terbang dan putar ulang lintasan."""

from copy import copy
from dataclasses import replace
from math import hypot
from random import Random

import pygame as pg

from . import delivery as sim
from .art import GOLD, MINT, RED, WHITE, box, line, panel, txt
from .menus import PALE, STEEL

CONTRACTS = ("Economy", "Express", "Medical", "Storm", "Precision")
PAY = (100, 175, 250, 300, 350)
RULES = (
    "Ketentuan standar",
    "Batas lepas dipercepat 0,5 s",
    "Batas energi 70 J/kg",
    "Gelombang dan hembusan badai",
    "Radius sasaran 0,90 m",
)
RANKS = (
    "Cadet",
    "Junior Pilot",
    "Cargo Pilot",
    "Senior Pilot",
    "Maritime Specialist",
    "Master of Nusantara",
)
STEPS = (0.20, 0.10, 0.05, 0.025)


def rank(g):
    return RANKS[
        5
        if all(f"{d}-{i}" in g.stars for d in (1, 2, 3) for i in range(12))
        else sum(g.delivered >= n for n in (10, 30, 60, 100))
    ]


def configure(g):
    if g.contract == 2 and not g.rig:
        g.rig = 2 if abs(g.wind) >= 3.6 else 1
    g.deadline = g.base_deadline - (0.5 if g.contract == 1 else 0)
    g.radius = 0.9 if g.contract == 4 else 1.2 if g.mission.index == 9 else 1.5
    g.weather = (
        replace(g.base_weather, wave=0.88, swing=3.9 * (0.7 if "Stabilizer" in g.gear else 1))
        if g.contract == 3
        else g.base_weather
    )


def estimate(g, rig, method="RK4", step=0.08, n=32):
    """Penerbangan nominal datar. Sampel angin identik untuk setiap alat."""
    a = copy(g)
    a.rig = rig
    a.target = g.order_ship
    a.lane_z = 6 * a.target
    a.live = replace(g.cfg, altitude=g.plan_h, speed=g.plan_v, climb=0.0)
    v = a.live.speed
    lo, hi = g.gate / v, g.deadline - 0.001

    def trial(t, physical=False):
        a.elapsed = t
        a.x = v * t
        p = sim.trace(a, method, step, physical)
        return p.offset(a.route, t), p

    # Newton dengan turunan beda pusat dan batas waktu penerbangan.
    t = min(hi, max(lo, (a.route.ship(0) - 10) / (v - g.ship_v)))
    for _ in range(6):
        d, p = trial(t)
        if abs(d) < 0.0001:
            break
        slope = (trial(t + 0.005)[0] - trial(t - 0.005)[0]) / 0.01
        if abs(slope) < 1e-5:
            break
        t = min(hi, max(lo, t - d / slope))

    def margin(u):
        dx, p = trial(u)
        return hypot(dx, p.lateral) - g.radius

    def edge(bound):
        if margin(bound) <= 0:
            return bound
        inside = t
        for _ in range(10):
            mid = (inside + bound) * 0.5
            if margin(mid) <= 0:
                inside = mid
            else:
                bound = mid
        return inside

    span = (edge(lo), edge(hi)) if margin(t) <= 0 else None
    dx, p = trial(t, True)

    def cost(q):
        power = 1.48 + 0.013 * v * v + 0.5 * a.live.mass + 0.08 * max(0, -a.wind)
        return t * power * (1.27 if a.mission.index == 8 else 1) * (1 + 0.003 * (100 - a.hp)) + (
            2 * q.t if rig == 2 else 0
        )

    draw = cost(p)
    rng = Random(g.seed_leg)
    spread = (0.8, 1.8, 3.5)[a.sky]
    hits = 0
    for _ in range(n):
        a.wind = g.wind + rng.uniform(-spread, spread)
        err, q = trial(t, True)
        hits += int(
            q.ship_id == a.order_ship
            and q.surface == "Dek"
            and hypot(err, q.lateral) <= a.radius
            and q.energy < sim.limit(a)
            and cost(q) < g.battery
            and not a.restricted()
        )
    return dict(
        t=t,
        span=span,
        energy=p.energy,
        draw=draw,
        distance=p.distance,
        duration=p.t,
        success=hits / n,
        offset=dx,
    )


def refresh(g):
    g.forecast = [estimate(g, i, n=g.samples_n) for i in range(3)]
    g.euler = estimate(g, g.rig, "Euler", 0.08, n=1)


def review(g):
    # Simulasi ulang keadaan pelepasan dengan posisi lokal berkecepatan konstan.
    a = copy(g)
    base = g.release

    def error(dt):
        a.x = g.x + g.live.speed * dt
        a.elapsed = base + dt
        p = sim.trace(a, h=0.04)
        return p.offset(a.route, a.elapsed)

    dt = 0.0
    for _ in range(4):
        slope = (error(dt + 0.005) - error(dt - 0.005)) / 0.01
        if abs(slope) < 0.01:
            break
        dt = max(
            max(-base, (g.gate - g.x) / g.live.speed),
            min(g.deadline - base, dt - error(dt) / slope),
        )
    g.adjust = dt if abs(error(dt)) < 0.1 else None
    g.replay_at = 0.0


def key(g, k):
    if g.console:
        if k in (pg.K_ESCAPE, pg.K_v, pg.K_RETURN):
            if k == pg.K_ESCAPE and g.console == "plan":
                g.plan_h, g.plan_v, g.contract, g.rig, g.samples_n, g.step_index = g.prior_plan
                configure(g)
            g.console = ""
            if g.mode in ("ready", "dock"):
                g.cfg = g.live = replace(g.live, speed=g.plan_v, altitude=g.plan_h)
            return
        if g.console == "replay":
            if k == pg.K_SPACE:
                g.replay_at = 0
            return
        if k == pg.K_c:
            g.rig = (g.rig + 1) % 3
        elif k in (pg.K_LEFT, pg.K_RIGHT) and not g.locked:
            g.contract = (g.contract + (1 if k == pg.K_RIGHT else -1)) % 5
            configure(g)
        elif k in (pg.K_UP, pg.K_DOWN):
            g.plan_h = max(10, min(24, g.plan_h + (1 if k == pg.K_UP else -1)))
        elif k in (pg.K_a, pg.K_d):
            g.plan_v = max(7, min(14, g.plan_v + (1 if k == pg.K_d else -1)))
        elif k == pg.K_n:
            g.samples_n = 64 if g.samples_n == 32 else 32
        elif k == pg.K_h:
            g.step_index = (g.step_index + 1) % len(STEPS)
            return
        else:
            return
        refresh(g)
        return
    if k == pg.K_v and g.mode in ("dock", "ready"):
        g.prior_plan = (g.plan_h, g.plan_v, g.contract, g.rig, g.samples_n, g.step_index)
        g.console = "plan"
        refresh(g)
    elif k == pg.K_v and g.mode in ("result", "win", "lose") and g.release is not None:
        g.console = "replay"
        review(g)


def heading(c, label, g):
    c.fill("#0a1626")
    for i in range(0, 640, 20):
        line(c, "#102437", i, 0, i, 360)
    for i in range(0, 360, 20):
        line(c, "#102437", 0, i, 640, i)
    txt(c, label, 19, 11, 20, WHITE)
    txt(c, rank(g) + "   /   " + str(g.delivered) + " paket", 376, 15, 12, MINT)
    line(c, STEEL, 18, 39, 620, 39)


def draw(g, c):
    if g.console == "replay":
        replay(g, c)
        return
    heading(c, "FLIGHT COMPUTER   /   05", g)
    panel(c, 16, 49, 608, 46)
    txt(c, CONTRACTS[g.contract] + "   +" + str(PAY[g.contract]), 29, 60, 16, GOLD)
    txt(c, RULES[g.contract], 203, 63, 12, WHITE)
    txt(c, "Terkunci" if g.locked else "← → Kontrak", 511, 63, 12, PALE)
    txt(
        c,
        f"Nominal   {g.plan_h} m   /   {g.plan_v} m/s     Angin {g.wind:+.1f} m/s     Batas {sim.limit(g):.0f} J     N = {g.samples_n}",
        21,
        102,
        13,
        WHITE,
    )
    xs = (26, 152, 233, 321, 401, 480)
    for x, s in zip(xs, ("Alat", "Lepas", "Turun", "Energi", "Daya", "Peluang")):
        txt(c, s, x, 127, 12, PALE)
    for i, r in enumerate(g.forecast):
        y = 147 + 26 * i
        if i == g.rig:
            box(c, "#184254", 17, y - 3, 605, 25)
        for x, s in zip(
            xs,
            (
                sim.METHODS[i],
                f"{r['t']:.2f} s",
                f"{r['duration']:.2f} s",
                f"{r['energy']:.0f} J",
                f"{r['draw']:.1f}",
                f"{100 * r['success']:.0f}%",
            ),
        ):
            txt(c, s, x, y, 13, MINT if i == g.rig else WHITE)
        box(c, STEEL, 531, y + 4, 75, 6)
        box(c, MINT if r["success"] >= 0.5 else GOLD, 531, y + 4, 75 * r["success"], 6)
    r = g.forecast[g.rig]
    span = r["span"]
    panel(c, 16, 225, 608, 58)
    msg = f"Zona RK4   {span[0]:.2f} – {span[1]:.2f} s" if span else "Zona di luar jangkauan"
    txt(c, msg, 26, 233, 13, MINT if span else RED)
    txt(c, f"Newton    Euler {g.euler['t']:.2f} s    RK4 {r['t']:.2f} s", 307, 233, 13, GOLD)
    txt(
        c,
        "Asumsi terbang datar ke kapal pesanan. Hindari rintangan secara manual.",
        26,
        257,
        12,
        PALE,
    )
    txt(
        c,
        "↑ ↓ Tinggi   A/D Laju   C Alat   N Sampel   H Langkah   ENTER Terapkan",
        20,
        293,
        13,
        WHITE,
    )
    txt(
        c,
        f"Tantangan galat < 0,10 m   /   h = {STEPS[g.step_index]:.3f} s     Kontrak berlaku satu level",
        20,
        321,
        12,
        GOLD,
    )


def replay(g, c):
    heading(c, "REPLAY   /   KONTAK", g)
    colors = (GOLD, "#68bcff", MINT)
    paths = [*g.chart, g.flight]
    end = max(p.t for p in paths)
    elapsed = min(end, g.replay_at)
    left = min(q[0] for p in paths for q in p.states)
    right = max(q[0] for p in paths for q in p.states)
    scale = 490 / max(1, right - left)
    for i, (p, color) in enumerate(zip(paths, colors)):
        txt(c, f"{('Euler', 'RK4', 'Kontak')[i]}   {p.distance:.2f} m", 26 + i * 205, 53, 14, color)
    panel(c, 17, 80, 604, 138)
    for j in range(1, 5):
        line(c, STEEL, 32, 88 + j * 24, 606, 88 + j * 24)
    for i, (p, color) in enumerate(zip(paths, colors)):

        def pos(t):
            x, y = p.point(t)
            return int(93 + scale * (x - left)), int(198 - 100 * y / g.live.altitude)

        pts = [pos(p.t * k / 60) for k in range(61)]
        for j in range(60):
            if i == 2 or j % 3 == i:
                pg.draw.line(c, color, pts[j], pts[j + 1], 1)
        pg.draw.circle(c, color, pos(elapsed), 7 - 2 * i, 1 if i < 2 else 0)
    txt(c, f"{elapsed:.2f} s", 32, 92, 12, WHITE)
    txt(
        c,
        f"Galat jarak    Euler {g.chart_errors[0]:.4f} m     RK4 {g.chart_errors[1]:.4f} m",
        24,
        226,
        14,
        WHITE,
    )
    advice = (
        "Pusat di luar jangkauan"
        if g.adjust is None
        else f"Koreksi lepas {g.adjust:+.2f} s  (+ lebih lambat)"
    )
    txt(c, advice, 24, 250, 13, GOLD)
    txt(c, f"Lepas {g.release:.2f} s", 464, 250, 12, WHITE)
    if g.zone_entry is not None:
        end_zone = f"{g.zone_exit:.2f}" if g.zone_exit is not None else "..."
        txt(c, f"Zona {g.zone_entry:.2f} - {end_zone}", 434, 92, 12, PALE)
    txt(
        c,
        f"Simpangan dek {hypot(g.offset, g.flight.lateral):.2f} m   /   Energi {g.flight.energy:.1f} J   /   {g.quality}",
        24,
        274,
        13,
        MINT,
    )
    best = next((v for v, e in zip(STEPS, g.step_errors) if e < 0.1), None)
    hint = f"h terbesar {best:g} s" if best else "Perkecil langkah"
    txt(
        c,
        ("Medali Akurasi" if g.medal else "Tantangan")
        + "   /   "
        + hint
        + f"    Pilihan {STEPS[g.step_index]:g} s",
        24,
        298,
        13,
        GOLD,
    )
    txt(
        c, "SPASI Putar ulang     V Kembali     Koreksi mengasumsikan laju tetap", 24, 328, 12, PALE
    )
