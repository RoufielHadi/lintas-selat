"""Prakiraan terbang datar, sensor sintetis dan manuver kapal."""

from copy import copy
from math import hypot
from random import Random


def maneuver(t):
    # Spline kubik alami, simpul tiap 4 s, simpangan dalam meter.
    # Kurvatur di simpul memecahkan sistem tridiagonal berskala h=4.
    if t < 0 or t >= 16:
        return 0.0, 0.0
    y = (0.0, 0.28, 0.0, -0.28, 0.0)
    m = (0.0, -0.0525, 0.0, 0.0525, 0.0)
    k = int(t / 4)
    b = t / 4 - k
    a = 1 - b
    return (
        a * y[k] + b * y[k + 1] + 16 * ((a**3 - a) * m[k] + (b**3 - b) * m[k + 1]) / 6,
        (y[k + 1] - y[k]) / 4 + 4 * ((1 - 3 * a * a) * m[k] + (3 * b * b - 1) * m[k + 1]) / 6,
    )


def conflicts(g, h, v):
    from .voyage import collision, obstacle

    out = []
    for i, k in enumerate(g.hazards):
        center = 17 + 23 * i
        for tick in range(int((center - 5) / v * 60), int((center + 5) / v * 60) + 1):
            t = tick / 60
            x, y = obstacle(k, i, t)
            from math import sin

            x += g.shift[i]
            if k != "B":
                y += 0.38 * sin(t * 2 + i)
            if abs(v * t - x) < 1.5 and collision(k, y, h):
                out.append((k, t, x))
                break
    return out


def advice(g):
    r = g.active[g.rig]
    hits = conflicts(g, g.plan_h, g.plan_v)
    reserve = g.battery - r["draw"] - 6
    if hits:
        k, t, x = hits[0]
        name = {"B": "Burung", "M": "Tiang", "K": "Kabel"}[k]
        if k == "B" and g.mission.index in (6, 9):
            name = "Drone"
        if k == "M" and g.mission.index in (2, 8, 11):
            name = "Crane"
        msg = f"{name} {x:.0f} m • {t:.1f} s • " + ("turun ke 12 m" if k == "K" else "naik ke 19 m")
    elif g.target != g.order_ship:
        msg = "T • Pilih kapal pesanan"
    elif not r["safe"]:
        msg = "Periksa alat atau waktu"
    else:
        msg = "Datar • jalur bebas pada rencana"
    return msg, reserve, bool(hits or g.target != g.order_ship or not r["safe"] or reserve < 0)


STRATEGIES = ("Aman", "Hemat", "Cepat", "Seimbang")


def grid(g):
    """Semua rute datar yang lolos kontak nominal, pada sampel berpasangan."""
    from .dispatch import check_cancel, estimate

    choices = {}
    for h in (12, 16, 19, 21):
        for v in (9, 11, 13):
            check_cancel()
            if conflicts(g, h, v):
                continue
            a = copy(g)
            a.plan_h, a.plan_v = h, v
            r = estimate(a, g.rig, "RK4", 0.05, n=32, validate=True)
            if r["safe"] and r["draw"] + 6 < g.battery and r["success"] > 0:
                choices[h, v] = r
    return choices


def pick(choices, strategy):
    from .express import wilson

    def objective(pair):
        r = choices[pair]
        width = r["span"][1] - r["span"][0]
        lower = wilson(r["success"], 32)[0]
        elapsed = r["t"] + r["duration"]
        cost = r["draw"]
        # Skala tetap, termasuk jika hanya satu jalur yang lolos.
        compromise = (
            0.45 * (1 - lower)
            + 0.25 * cost / 50
            + 0.20 * elapsed / 12
            + 0.10 * (1 - min(width / 0.5, 1))
        )
        return (
            (-lower, -width, cost),
            (cost, -lower, elapsed),
            (elapsed, -lower, cost),
            (compromise, -lower, cost),
        )[strategy]

    return min(choices, key=objective, default=None)


def optimize(g):
    return pick(grid(g), g.strategy)


def telemetry(seed, wind, ship_v):
    # Estimasi kecepatan dari GPS (Kalman skalar) dan rerata angin dari sensor
    # yang dikalibrasi dengan regresi linear dua parameter.
    rng = Random(seed)
    x = [-4.0, -2.0, 0.0, 2.0, 4.0]
    y = [1.04 * v + 0.18 + rng.gauss(0, 0.025) for v in x]
    slope = sum(a * b for a, b in zip(x, y)) / sum(a * a for a in x)
    bias = sum(y) / len(y)
    estimate = 0.0
    variance = 1.0
    total = 0.0
    for _ in range(12):
        variance += 0.0004
        gain = variance / (variance + 0.04)
        estimate += gain * (ship_v + rng.gauss(0, 0.2) - estimate)
        variance *= 1 - gain
        total += (wind * 1.04 + 0.18 + rng.gauss(0, 0.3) - bias) / slope
    return total / 12, estimate


def adaptive(speed, wind, k, duration, tol=1e-7):
    """Dormand–Prince RK5(4). Gerak horizontal linear tanpa kanopi."""
    x, _, n = integrate(speed, lambda t, v: k * (wind - v), duration, tol)
    return x, n


def integrate(speed, acceleration, duration, tol=1e-7, *, history=None, rtol=None):
    """Langkah adaptif untuk posisi dan laju satu sumbu."""
    rows = (
        (1 / 5,),
        (3 / 40, 9 / 40),
        (44 / 45, -56 / 15, 32 / 9),
        (19372 / 6561, -25360 / 2187, 64448 / 6561, -212 / 729),
        (9017 / 3168, -355 / 33, 46732 / 5247, 49 / 176, -5103 / 18656),
        (35 / 384, 0, 500 / 1113, 125 / 192, -2187 / 6784, 11 / 84),
    )
    low = (5179 / 57600, 0, 7571 / 16695, 393 / 640, -92097 / 339200, 187 / 2100, 1 / 40)
    t, x, v, h, n = 0.0, 0.0, speed, 0.2, 0
    while t < duration - 1e-12:
        h = min(h, duration - t)
        stages = [(v, acceleration(t, v))]

        def advance(b):
            return tuple(
                z + h * sum(a * s[j] for a, s in zip(b, stages)) for j, z in enumerate((x, v))
            )

        for row in rows:
            u, w = advance(row)
            stages.append((w, acceleration(t + sum(row) * h, w)))
        a, b = advance(low)
        if rtol is None:
            err = hypot(a - u, b - w)
        else:
            # atol_x = tol m, atol_v = tol m/s. Simpan tol * norma agar
            # pengendali langkah dan riwayat tetap membandingkan err dengan tol.
            sx = tol + rtol * max(abs(x), abs(u))
            sv = tol + rtol * max(abs(v), abs(w))
            err = tol * hypot((a - u) / sx, (b - w) / sv)
        n += 7
        if history is not None:
            history.append((t, h, err, err <= tol))
        if err <= tol:
            t, x, v = t + h, u, w
        if n > 7000:
            raise ValueError("Toleransi terlalu kecil")
        h *= min(3, max(0.2, 0.9 * (tol / max(err, 1e-18)) ** 0.2))
    return x, v, n


def sense(g):
    """Telemetri sintetis 5 Hz, Kalman skalar dan perataan angin."""
    from .delivery import station

    g.sensor_tick += 1
    t = g.sensor_tick / 5
    rng = Random(g.seed_leg * 101 + g.sensor_tick)
    if g.target != g.sensor_track:
        g.sensor_var = 1
        g.sensor_track = g.target
    g.raw_v = station(g, g.target, t)[2] + rng.gauss(0, 0.2)
    innovation = abs(g.raw_v - g.sensor_v)
    # Adaptasi hanya dari pengukuran saat ini dan estimasi sebelumnya.
    g.sensor_q = 0.004 + min(0.08, 0.28 * max(0, innovation - 0.25) ** 2)
    g.sensor_var += g.sensor_q
    gain = g.sensor_var / (g.sensor_var + 0.04)
    g.sensor_v += gain * (g.raw_v - g.sensor_v)
    g.sensor_var *= 1 - gain
    breeze = g.wind + g.weather.breeze(t)
    raw = 1.04 * breeze + 0.18 + rng.gauss(0, 0.3)
    g.sensor_wind += 0.35 * ((raw - 0.18) / 1.04 - g.sensor_wind)
    if g.instruments:
        g.sensor_wait, duration = sensor_plan(g, g.sensor_v)
        g.sensor_margin = (
            1.96
            * g.sensor_var**0.5
            * (g.sensor_wait + duration)
            / max(0.5, g.live.speed - g.sensor_v)
        )


def sensor_plan(g, velocity):
    """Waktu tunggu lokal. Posisi dek saat ini diketahui, laju dianggap tetap."""
    from .delivery import station, trace

    a = copy(g)
    a.wind = g.sensor_wind - g.weather.breeze(g.elapsed)
    p = trace(a, "RK4", 0.05, False)
    x = station(g, g.target, g.elapsed)[0]
    closing = g.live.speed - velocity
    wait = (x + velocity * p.t - g.x - p.distance) / max(0.5, closing)
    return max(0, min(g.deadline - g.elapsed, wait)), p.t


def route_view(g, c):
    from . import controls
    from .art import GOLD, MINT, RED, WHITE, box, line, panel, txt

    panel(c, 16, 124, 608, 155, "#0b302e", "#438778")
    strategy = STRATEGIES[g.strategy]
    txt(c, f"B   {strategy}    /    O   Cari jalur", 29, 135, 15, GOLD)
    txt(
        c,
        "Tanpa jalur datar" if g.no_flat else "Penampang rute",
        605 - 145,
        135,
        13,
        RED if g.no_flat else MINT,
    )
    y = 243 - 4 * (g.plan_h - 8)
    line(c, MINT, 37, y, 595, y, 2)
    line(c, WHITE, 37, 244, 600, 244)
    hits = conflicts(g, g.plan_h, g.plan_v)
    hints = []
    for i, k in enumerate(g.hazards):
        u = 37 + int(7 * (17 + 23 * i + g.shift[i]))
        col = RED if any(h[0] == k for h in hits) else GOLD
        if k == "K":
            box(c, col, u, 164, 5, 55)
        elif k == "M":
            box(c, col, u, 203, 5, 41)
        else:
            box(c, col, u - 5, 204, 14, 15)
        note = {"B": "Burung • 19 m", "K": "Kabel • 12 m", "M": "Tiang • 19 m"}[k]
        txt(c, note, u, 167, 12, WHITE, True)
        hints.append(f"{(17 + 23 * i + g.shift[i]) / g.plan_v:.1f}s " + note)
    txt(c, "  →  ".join(hints) or "Koridor tanpa rintangan", 30, 251, 12, WHITE)
    controls.draw(g, c)
    txt(c, "R  Pilot      B  Tujuan      O  Optimasi      I  Teknik", 25, 324, 13, MINT)
