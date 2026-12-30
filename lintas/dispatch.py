"""Kontrak, analisis sebelum terbang dan putar ulang lintasan."""

from concurrent.futures import ThreadPoolExecutor
from copy import copy, deepcopy
from dataclasses import replace
from math import hypot
from random import Random
from threading import Event, local

import pygame as pg

from . import controls, navigation, ops
from . import delivery as sim
from .art import GOLD, MINT, RED, WHITE, box, line, panel, txt
from .menus import PALE, STEEL

CONTRACTS = ("Economy", "Express", "Medical", "Storm", "Precision")
PAY = (100, 175, 250, 300, 350)
RULES = (
    "Ketentuan standar",
    "Dek maju 3 m • Bonus cepat",
    "Batas energi 70 J/kg",
    "Gelombang dan hembusan badai",
    "Dek bergerak • radius 0,90 m",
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


def configure(g, *, suggest=True):
    if suggest and g.contract == 2 and not g.rig:
        g.rig = 2 if abs(g.wind) >= 3.6 else 1
    g.deadline = g.base_deadline - (0.5 if g.contract == 1 else 0)
    g.radius = 0.9 if g.contract == 4 else 1.2 if g.mission.index == 9 else 1.5
    g.weather = (
        replace(g.base_weather, wave=0.88, swing=3.9 * (0.7 if "Stabilizer" in g.gear else 1))
        if g.contract == 3
        else g.base_weather
    )


def estimate(g, rig, method="RK4", step=0.08, n=32, *, sample_seed=None, validate=False):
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

    def power_until(when):
        return (
            when
            * sum(
                sim.power(v, a.live.mass, a.wind + a.weather.breeze(when * (j + 0.5) / 32))
                for j in range(32)
            )
            / 32
            * (1.27 if a.mission.index == 8 else 1)
            * (1 + 0.003 * (100 - a.hp))
            + a.detour
        )

    def accepted(q, when, base):
        return (
            q.ship_id == a.order_ship
            and q.surface == "Dek"
            and hypot(q.offset(a.route, when), q.lateral) <= a.radius
            and q.energy < sim.limit(a)
            and base + (2 * q.t if rig == 2 else 0) < g.battery
            and lo <= when <= hi
            and not a.restricted()
        )

    base = power_until(t)
    nominal = sim.trace(a, "RK4", 0.005, True) if validate else p
    safe = bool(span and accepted(nominal, t, base))
    draw = base + (2 * nominal.t if rig == 2 else 0)
    seed = g.seed_leg if sample_seed is None else sample_seed
    rng = Random(seed)
    sensors = Random(seed + 134)
    spread = (0.8, 1.8, 3.5)[a.sky]
    hits = predicted = 0
    for _ in range(n):
        check_cancel()
        a.wind = g.wind + rng.uniform(-spread, spread)
        when = t
        a.x = v * t
        if getattr(g, "multi", False):
            when += sensors.uniform(-0.065, 0.065)
            a.wind += sensors.gauss(0, 0.15)
            a.x = v * when + sensors.gauss(0, 0.16)
        a.elapsed = when
        base = power_until(when)
        q = sim.trace(a, method, step, True)
        predicted += int(accepted(q, when, base))
        if validate:
            q = sim.trace(a, "RK4", 0.005, True)
        hits += int(accepted(q, when, base))
    return dict(
        predicted=predicted / n,
        t=t,
        span=span,
        energy=nominal.energy,
        draw=draw,
        distance=p.distance,
        duration=p.t,
        success=hits / n,
        offset=dx,
        safe=safe,
    )


_context = local()


class Superseded(Exception):
    pass


def check_cancel():
    flag = getattr(_context, "flag", None)
    if flag and flag.is_set():
        raise Superseded


def background(a, flag, search):
    _context.flag = flag
    try:
        return calculate(a, search)
    except Superseded:
        return None
    finally:
        _context.flag = None


_worker = ThreadPoolExecutor(max_workers=1)


def cancel(g):
    if getattr(g, "forecast_job", None):
        g.stop_job.set()
        g.forecast_job.cancel()
        g.forecast_job = None
        g.stop_job = None


def poll(g):
    job = getattr(g, "forecast_job", None)
    if job and job.done():
        a = job.result()
        g.forecast_job = None
        g.stop_job = None
        if a is None:
            return
        for field in (
            "plan_h",
            "plan_v",
            "no_flat",
            "active",
            "euler",
            "rk",
            "forecast_cache",
            "forecasts",
            "preview",
            "dp_reference",
        ):
            if hasattr(a, field):
                setattr(g, field, getattr(a, field))


def refresh(g, search=False):
    g.pending = 0
    cancel(g)
    if getattr(g, "interactive", False):
        a = copy(g)
        a.forecasts = {k: dict(v) for k, v in g.forecasts.items()}
        g.stop_job = Event()
        g.forecast_job = _worker.submit(background, a, g.stop_job, search)
    else:
        calculate(g, search)


def calculate(g, search=False):
    if search:
        pair = navigation.optimize(g)
        g.no_flat = pair is None
        if pair:
            g.plan_h, g.plan_v = pair
    key = (g.payout, g.contract, g.plan_v, g.plan_h, g.samples_n, g.battery, g.multi, g.hp)
    if key not in g.forecasts:
        if len(g.forecasts) >= 16:
            g.forecasts.pop(next(iter(g.forecasts)))
        g.forecasts[key] = {}
    cache = g.forecasts[key]
    g.forecast_cache = cache
    step = STEPS[g.step_index]
    active = (g.solver, step)
    if active not in cache:
        cache[active] = [
            estimate(g, i, g.solver, step, n=g.samples_n, validate=True) for i in range(3)
        ]
    g.active = cache[active]
    other = "Euler" if g.solver == "RK4" else "RK4"
    compare = (other, step, g.rig)
    if compare not in cache:
        cache[compare] = estimate(g, g.rig, other, step, n=1)
    g.euler, g.rk = (
        (cache[compare], g.active[g.rig]) if other == "Euler" else (g.active[g.rig], cache[compare])
    )

    if g.console == "cost":
        cost_curve(g)
    return g


def remember(g):
    if getattr(g, "training", False):
        return
    if g.tape and g.elapsed - g.tape[-1].elapsed < 0.09:
        return
    frame = copy(g)
    frame.stop_job = None
    frame.tape = []
    frame.rotors = g.rotors.copy()
    frame.passed = g.passed.copy()
    g.tape.append(frame)
    if len(g.tape) > 12:
        g.tape.pop(0)


def practice(g):
    if not g.tape:
        return
    a = deepcopy(g.tape[0])
    a.training = True
    a.save = False
    a.pilot_auto = False
    a.steer(0, 0)
    g.sandbox = a
    g.console = "practice"


def advice(g):
    if g.target != g.order_ship:
        return f"T  Pilih {g.ship_name} sesuai pesanan sebelum lepas."
    if g.crash == "power" or g.reason == "Daya habis":
        return "B  Ganti baterai di dermaga."
    if g.release is None:
        if g.crash:
            return g.reason
        return (
            "Lepas saat hijau."
            if g.zone_entry is not None
            else "Coba alat, tinggi atau laju lain di V."
        )
    if g.flight.surface in ("Kabin", "Kontainer"):
        return g.reason + "  /  Bidik bagian tengah dek."
    if g.flight.energy >= sim.limit(g) and g.flight.surface == "Dek":
        return "Benturan keras. Turunkan tinggi atau gunakan winch."
    if abs(g.flight.lateral) > g.radius:
        return "Simpangan samping besar. Coba winch."
    if g.adjust is None:
        return "Pusat di luar jangkauan. Ubah laju atau alat."
    return (
        "Laut  /  " if g.flight.surface == "Laut" else ""
    ) + f"Koreksi {g.adjust:+.2f} s  (+ lebih lambat, laju tetap)"


def review(g):
    # Simulasi ulang keadaan pelepasan dengan posisi lokal berkecepatan konstan.
    a = copy(g)
    base = g.release
    g.replay_at = 0
    g.replay_speed = 1.0
    g.replay_paused = False
    g.adjust = None
    if base is None or g.target != g.order_ship:
        return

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
    g.adjust = (
        dt if abs(error(dt)) < 0.1 and not a.restricted() and a.elapsed < g.deadline else None
    )
    g.replay_at = 0.0


def key(g, k):
    if g.console == "cost":
        if k in (pg.K_ESCAPE, pg.K_g, pg.K_RETURN, pg.K_v):
            g.console = "plan"
            refresh(g)
        elif k == pg.K_m:
            g.solver = "Euler" if g.solver == "RK4" else "RK4"
            refresh(g)
        elif k == pg.K_h:
            g.step_index = (g.step_index + 1) % len(STEPS)
            refresh(g)
        return
    if g.console == "practice":
        if k in (pg.K_ESCAPE, pg.K_v):
            g.console = "replay"
            g.sandbox = None
        elif k == pg.K_l:
            practice(g)
        elif g.sandbox.mode == "run" and k in (pg.K_SPACE, pg.K_t):
            g.sandbox.key(k)
        return
    if g.console:
        if k in (pg.K_ESCAPE, pg.K_v, pg.K_RETURN):
            if k == pg.K_ESCAPE and g.console == "plan":
                (
                    g.plan_h,
                    g.plan_v,
                    g.contract,
                    g.rig,
                    g.samples_n,
                    g.step_index,
                    g.solver,
                    g.multi,
                ) = g.prior_plan
                configure(g, suggest=False)
            if (
                k == pg.K_RETURN
                and g.console == "plan"
                and g.airframe
                and g.owned & (1 << g.airframe)
                and not g.lesson
            ):
                from .career import persist

                g.presets[f"{g.airframe}-{g.mission.code}-{g.cargo}"] = [g.plan_h, g.plan_v, g.rig]
                persist(g)
            if g.console == "plan" and k != pg.K_ESCAPE:
                g.custom_rig = True
            cancel(g)
            g.console = ""
            if g.mode in ("ready", "dock"):
                g.cfg = g.live = replace(g.live, speed=g.plan_v, altitude=g.plan_h)
            return
        if g.console == "replay":
            if k == pg.K_l:
                practice(g)
            if g.release is None:
                return
            if k == pg.K_SPACE:
                g.replay_at = 0
                g.replay_paused = False
            elif k == pg.K_p:
                g.replay_paused = not g.replay_paused
            elif k in (pg.K_LEFT, pg.K_RIGHT):
                g.replay_paused = True
                g.replay_at = max(
                    0, min(g.replay_end, g.replay_at + (0.1 if k == pg.K_RIGHT else -0.1))
                )
            elif k in (pg.K_UP, pg.K_DOWN):
                g.replay_speed = max(0.25, min(2, g.replay_speed * (2 if k == pg.K_UP else 0.5)))
            return
        if k == pg.K_F3:
            g.large_plan = not getattr(g, "large_plan", False)
            return
        if k == pg.K_o:
            refresh(g, True)
            return
        if k == pg.K_b:
            g.large_plan = False
            g.strategy = (g.strategy + 1) % len(navigation.STRATEGIES)
            g.route_tab = True
            g.no_flat = False
            return
        if k == pg.K_r:
            g.large_plan = False
            g.route_tab = not g.route_tab
            return
        if k == pg.K_z:
            g.multi = not g.multi
            refresh(g)
            return
        if k == pg.K_i:
            g.large_plan = False
            g.route_tab = False
            g.engineer = not g.engineer
            return
        if k == pg.K_g:
            g.console = "cost"
            refresh(g)
            return
        g.no_flat = False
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
        elif k == pg.K_m:
            g.solver = "Euler" if g.solver == "RK4" else "RK4"
            cancel(g)
            g.pending = 0.14
            return
        elif k == pg.K_h:
            g.step_index = (g.step_index + 1) % len(STEPS)
            cancel(g)
            g.pending = 0.14
            return
        else:
            return
        cancel(g)
        g.pending = 0.14
        return
    if k == pg.K_v and g.mode in ("dock", "ready"):
        g.prior_plan = (
            g.plan_h,
            g.plan_v,
            g.contract,
            g.rig,
            g.samples_n,
            g.step_index,
            g.solver,
            g.multi,
        )
        g.console = "plan"
        g.route_tab = False
        g.no_flat = False
        refresh(g)
    elif k == pg.K_v and g.mode in ("result", "win", "lose"):
        g.replay_end = max(q.t for q in [*g.chart, g.flight]) if g.release is not None else 0
        g.console = "replay"
        review(g)


def heading(c, label, g):
    c.fill("#123d3a")
    for i in range(0, 640, 20):
        line(c, "#174744", i, 0, i, 360)
    for i in range(0, 360, 20):
        line(c, "#174744", 0, i, 640, i)
    txt(c, label, 19, 11, 17 if len(label) > 22 else 20, WHITE)
    txt(c, rank(g) + "   /   " + str(g.delivered) + " paket", 440, 15, 12, MINT)
    line(c, STEEL, 18, 39, 620, 39)


def cost_curve(g):
    a = copy(g)
    a.target = g.order_ship
    a.live = replace(g.cfg, speed=g.plan_v, altitude=g.plan_h, climb=0)
    g.dp_reference = navigation.adaptive(g.plan_v, g.wind, a.live.drag, 2)
    a.elapsed = g.active[g.rig]["t"]
    a.x = g.plan_v * a.elapsed
    ops.evaluate(a, STEPS, sim.trace(a, h=0.005))
    g.preview = a.step_errors, a.costs, a.budget, a.epsilon


def draw(g, c):
    if getattr(g, "forecast_job", None) or (g.pending and g.console == "plan"):
        heading(c, "KOMPUTER   /   SIMULASI", g)
        txt(c, f"Menghitung {g.samples_n} sampel per alat …", 26, 168, 15, GOLD)
        controls.draw(g, c)
        return
    if g.console == "plan" and getattr(g, "large_plan", False):
        from . import sunport as ui
        from .express import wilson

        ui.sheet(c, (10, 8, 620, 344), "Bacaan pilot", "F3   Tampilan biasa")
        r = g.active[g.rig]
        lo, hi = wilson(r["success"], g.samples_n)
        for i, msg in enumerate(
            (
                f"{sim.METHODS[g.rig]}    {g.plan_h} m    {g.plan_v} m/s    {g.solver}",
                f"Lepas pada {r['t']:.2f} s     Sisa daya {g.battery - r['draw']:.1f}",
                "Kontak nominal    " + ("Lolos" if r["safe"] else "Berisiko"),
                f"Model {r['predicted']:.0%}     Validasi {round(r['success'] * g.samples_n)}/{g.samples_n}",
                f"Interval Wilson 95%     {lo:.0%} – {hi:.0%}",
                "Panah   Tinggi     A/D   Laju     C   Alat     Enter   Pakai",
            )
        ):
            txt(c, msg, 34, 68 + 44 * i, 21 if i < 5 else 16, ui.PINE)
        return
    if g.console == "cost":
        heading(c, "LAB   /   ANGGARAN KOMPUTASI", g)
        if g.academy and g.course == 5 and g.seen_engineer:
            g.visited = True
        err, cost, cap, eps = g.preview
        txt(
            c, f"{g.solver}   /   {sim.METHODS[g.rig]}   /   target < {eps:.5f} m", 23, 59, 16, GOLD
        )
        txt(
            c,
            "h (s)          Galat x (m)         Galat 0 sampai 1 m             Evaluasi",
            26,
            95,
            12,
            PALE,
        )
        from math import log10

        points = []
        for i, h in enumerate(STEPS):
            y = 122 + 34 * i
            if g.step_index == i:
                box(c, "#1b4256", 17, y - 4, 605, 28)
            color = GOLD if g.step_index == i else WHITE
            txt(c, f"{h:.3f}       {err[i]:.6f}", 26, y, 15, color)
            box(c, STEEL, 231, y + 5, 225, 7)
            box(c, color, 231, y + 5, min(225, 225 * err[i]), 7)
            line(c, MINT, 231 + 225 * eps, y, 231 + 225 * eps, y + 17)
            txt(c, f"{cost[i]} / {cap}", 480, y, 14, color)
            points.append((551 + i * 21, 135 + min(96, max(0, -log10(max(err[i], 1e-8)) * 12))))
        for a, b in zip(points, points[1:]):
            line(c, MINT, *a, *b, 2)
        for x, y in points:
            box(c, GOLD, x - 2, y - 2, 5, 5)
        txt(c, "log galat", 550, 95, 12, MINT)
        txt(c, "Medali +15   Pilih h terbesar yang lolos. Lepas manual.", 22, 263, 13, MINT)
        txt(
            c,
            f"RK45 horizontal 2 s tanpa kanopi   {g.dp_reference[0]:.5f} m   /   {g.dp_reference[1]} evaluasi",
            22,
            286,
            13,
            PALE,
        )
        controls.draw(g, c)
        return
    if g.console == "practice":
        a = g.sandbox
        a.draw(c)
        box(c, "#112335", 0, 306, 640, 54)
        message = "SPASI lepas  •  Progres tetap"
        if a.mode in ("win", "lose", "result"):
            message = "Hasil latihan" if a.release is not None else "Tanpa pelepasan"
            if a.release is not None:
                message += f"    {a.flight.energy:.1f} J    {a.radial:.2f} m"
                if g.release is not None:
                    message += f"    Δ {a.radial - g.radial:+.2f} m"
        txt(c, message, 26, 310, 12, WHITE)
        controls.draw(g, c)
        return
    if g.console == "replay":
        replay(g, c)
        return
    heading(c, f"KOMPUTER   /   {g.mission.index + 1:02}  {g.route.name}", g)
    panel(c, 16, 49, 608, 46, "#0b302e", "#438778")
    txt(c, CONTRACTS[g.contract] + "   +" + str(PAY[g.contract]), 29, 60, 16, GOLD)
    txt(c, RULES[g.contract], 203, 63, 12, WHITE)
    txt(c, "Terkunci" if g.locked else "← → Kontrak", 511, 63, 12, PALE)
    txt(
        c,
        f"↑↓ {g.plan_h} m   A/D {g.plan_v} m/s   Angin {g.wind:+.1f}    Batas {sim.limit(g):.0f} J   N={g.samples_n}   Winch {g.payout:g} m/s",
        21,
        102,
        13,
        WHITE,
    )
    if g.pending:
        txt(c, "Menghitung ulang lintasan dan sampel angin...", 26, 168, 15, GOLD)
        return
    if g.route_tab:
        return navigation.route_view(g, c)
    if not g.engineer:
        from .express import dashboard

        dashboard(g, c)
        return
    xs = (26, 152, 233, 321, 401, 465)
    for x, s in zip(xs, ("Alat", "Lepas", "Turun", "Energi", "Daya", "Peluang")):
        txt(c, s, x, 127, 12, PALE)
    for i, r in enumerate(g.active):
        y = 147 + 26 * i
        if i == g.rig:
            box(c, "#215e51", 17, y - 3, 605, 25)
        for x, s in zip(
            xs,
            (
                sim.METHODS[i],
                f"{r['t']:.2f} s",
                f"{r['duration']:.2f} s",
                f"{r['energy']:.0f} J",
                f"{r['draw']:.1f}",
                f"{round(g.samples_n * r['success'])}/{g.samples_n}",
            ),
        ):
            txt(c, s, x, y, 13, MINT if i == g.rig else WHITE)
        box(c, STEEL, 531, y + 4, 75, 6)
        box(c, MINT if r["success"] >= 0.5 else GOLD, 531, y + 4, 75 * r["success"], 6)
    r = g.active[g.rig]
    span = r["span"]
    panel(c, 16, 225, 608, 58, "#0b302e", "#438778")
    msg = f"Zona posisi   {span[0]:.2f} – {span[1]:.2f} s" if span else "Zona di luar jangkauan"
    txt(c, msg, 26, 233, 13, MINT if r["safe"] else RED)
    txt(c, f"Newton    Euler {g.euler['t']:.2f} s    RK4 {g.rk['t']:.2f} s", 307, 233, 13, GOLD)
    warning(c, g)
    controls.draw(g, c)
    txt(c, "I  Mode pilot", 505, 321, 13, MINT)
    txt(
        c,
        f"{g.solver}   h {STEPS[g.step_index]:g} s   Galat x < {ops.tolerance(g):.4f} m   Maks {(480, 320, 520, 900, 720)[g.contract]} evaluasi",
        20,
        321,
        12,
        GOLD,
    )


def replay(g, c):
    if g.release is None:
        heading(c, "ANALISIS   /   TANPA LEPAS", g)
        panel(c, 20, 71, 600, 194)
        txt(c, g.reason, 39, 89, 18, GOLD)
        txt(
            c,
            f"Terbang {g.elapsed:.2f} s    Batas {g.deadline:.2f} s    Sasaran {g.ship_name}",
            39,
            129,
            15,
            WHITE,
        )
        zone = (
            f"Zona pertama {g.zone_entry:.2f} - {g.zone_exit or g.elapsed:.2f} s"
            if g.zone_entry is not None
            else "Belum memasuki zona aman"
        )
        txt(c, zone, 39, 165, 15, MINT)
        txt(c, advice(g), 39, 210, 15, GOLD)
        controls.draw(g, c)
        return
    heading(c, "REPLAY   /   KONTAK", g)
    colors = (GOLD, "#68bcff", MINT)
    paths = [*g.chart, g.flight]
    end = max(p.t for p in paths)
    elapsed = min(end, g.replay_at)
    left = min(q[0] for p in paths for q in p.states)
    right = max(q[0] for p in paths for q in p.states)

    def deck(t):
        return sim.station(g, g.order_ship, g.release + t)[0] - g.flight.origin

    left = min(left, deck(0), deck(end)) - 2
    right = max(right, deck(0), deck(end)) + 2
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
    x = 93 + scale * (deck(elapsed) - left)
    box(c, MINT, x - 10, 202, 20, 4)
    line(c, WHITE, x, 193, x, 205)
    box(c, STEEL, 32, 212, 574, 2)
    box(c, GOLD, 32, 212, 574 * elapsed / end, 2)
    txt(
        c,
        f"{elapsed:.2f} s    {g.replay_speed:g}x" + ("   Jeda" if g.replay_paused else ""),
        32,
        88,
        12,
        WHITE,
    )
    txt(
        c,
        f"h 0,05 s    Euler {g.chart_errors[0]:.4f} m     RK4 {g.chart_errors[1]:.4f} m",
        24,
        226,
        14,
        WHITE,
    )
    txt(c, advice(g), 24, 250, 13, GOLD)
    txt(c, f"Lepas {g.release:.2f} s", 483, 250, 12, WHITE)
    if g.adjust is not None:
        txt(c, f"Bidik {g.release + g.adjust:.2f} s", 483, 273, 12, GOLD)
    if g.zone_entry is not None:
        end_zone = f"{g.zone_exit:.2f}" if g.zone_exit is not None else "..."
        txt(c, f"Zona {g.zone_entry:.2f} - {end_zone}", 434, 92, 12, PALE)
    txt(
        c,
        f"Simpangan dek {hypot(g.offset, g.flight.lateral):.2f} m   /   Energi {g.flight.energy:.1f} J   /   {g.quality}",
        24,
        274,
        13,
        MINT if g.hit else RED,
    )
    best = STEPS[g.best_step] if g.best_step is not None else None
    hint = f"Optimal {best:g} s" if best else "Ganti metode"
    txt(
        c,
        ("Medali Akurasi" if g.medal else "Tantangan")
        + "   /   "
        + hint
        + f"  {g.solver} h={STEPS[g.step_index]:g} s   {g.step_errors[g.step_index]:.4f} m   {g.costs[g.step_index]}/{g.budget} eval",
        24,
        298,
        12,
        GOLD,
    )
    controls.draw(g, c)


def warning(c, g):
    msg, reserve, risk = navigation.advice(g)
    if getattr(g, "no_flat", False):
        msg = (
            "R • "
            + " lalu ".join("12 m" if k == "K" else "19 m" for k in g.hazards)
            + " / ubah alat"
        )
    txt(c, msg, 23, 256, 12, RED if risk else MINT)
    txt(
        c,
        f"Pulang {reserve:+.1f}   Z " + ("Multi" if g.multi else "Angin") + "   O Optimasi",
        339,
        256,
        12,
        GOLD,
    )
