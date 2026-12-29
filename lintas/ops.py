"""Aturan misi khusus, tantangan integrator dan penghargaan pilot."""

from datetime import date
from math import cos, sin

from . import delivery


def daily(g, today=None):
    day = (today or date.today()).toordinal()
    g.daily = day
    g.begin((day + 5 * g.choice) % 30)


def briefing(g):
    if g.expedition:
        from .expedition import CHAPTERS

        j = g.mission.index // 3
        return f"Bab {j + 1}  •  {CHAPTERS[j][0]}"
    if g.endless:
        return f"Survival  {g.round + 1}    Servis tersisa {g.kits}"
    if g.daily:
        return "Harian   " + date.fromordinal(g.daily).isoformat()
    if g.mission.index == 5:
        return "Final I • ≥15, 0 gagal +40"
    if g.mission.index == 11:
        return "Final II • radius 0,5 m  +50"
    return (
        "Prioritas obat"
        if g.contract == 2
        else {
            1: "Darurat medis",
            4: "SAR • Q pindai sekoci",
            6: "Konvoi berganti posisi",
            11: "Final • Selat badai",
        }.get(g.mission.index, delivery.TITLES[g.mission.index])
    )


def movement(g, ship, t):
    # Pergeseran sepanjang jalur dan turunan analitiknya.
    x = v = 0
    # Jika jadwal pendekatan terlewat, nakhoda bermanuver dua meter.
    start = getattr(g, "diversion", None)
    if start is not None and t > start:
        u = min(1, (t - start) / 3)
        direction = 1 if not ship else -1
        x += direction * 2 * u * u * (3 - 2 * u)
        v += direction * 4 * u * (1 - u)
    if g.mission.index >= 18:
        from .navigation import maneuver

        scale = (0.65, 1.1, 1.35, 0.8, 0.55, 1.2, 1.05, 0.9, 1.5, 0.75, 1.25, 1.4)[
            g.mission.index - 18
        ]
        dx, dv = maneuver(t)
        direction = -1 if ship else 1
        x += dx * scale * direction
        v += dv * scale * direction
    if g.contract == 1:
        x -= 3.0
    if g.contract == 4:
        x += 0.72 * sin(1.7 * t + g.phase)
        v += 1.224 * cos(1.7 * t + g.phase)
    if g.mission.index in (4, 6, 11, 14, 17) and t > 3:
        amp = (0.65 if g.mission.index == 4 else (1.65 if g.mission.index == 11 else 1.25)) * (
            1 if ship else -1
        )
        x += amp * (1 - cos(0.88 * (t - 3)))
        v += amp * 0.88 * sin(0.88 * (t - 3))
    return x, v


def tolerance(g):
    return (
        (0.26, 0.19, 0.17, 0.16, 0.12)
        if g.solver == "Euler"
        else (0.012, 0.006, 0.004, 0.003, 0.002)
    )[g.contract] / (1 + 0.5 * (g.choice - 1) + 0.15 * (g.mission.index % 3))


def evaluate(g, steps, reference):
    # Anggaran evaluasi turunan, terpisah dari integrator kontak.
    g.epsilon = tolerance(g)
    g.budget = (480, 320, 520, 900, 720)[g.contract]
    paths = [delivery.trace(g, g.solver, h) for h in steps]
    g.step_errors = [abs(q.distance - reference.distance) for q in paths]
    g.costs = [(len(q.states) - 1) * (4 if g.solver == "RK4" else 1) for q in paths]
    g.best_step = next(
        (
            i
            for i, (e, c) in enumerate(zip(g.step_errors, g.costs))
            if e < g.epsilon and c <= g.budget
        ),
        None,
    )
    g.medal = g.best_step == g.step_index and not getattr(g, "used_auto", False)


def daily_goal(g):
    return ("Radius ≤0,50 m", "Utuh, tanpa tabrakan", "Energi < 20 J")[
        (g.daily + g.mission.index + g.leg) % 3
    ]


def bonus(g, hit):
    g.bonus = 0
    if not hit:
        g.perfect = 0
        return
    g.perfect = g.perfect + 1 if g.quality == "Sempurna" and not g.passed else 0
    g.bonus = 15 * max(0, g.perfect - 1) + 15 * int(g.medal)
    if g.daily and not g.used_auto:
        goal = (g.daily + g.mission.index + g.leg - 1) % 3
        g.daily_bonus = (
            g.radial <= 0.50,
            g.quality in ("Utuh", "Sempurna") and not g.passed,
            g.flight.energy < 20,
        )[goal]
        if g.daily_bonus:
            g.bonus += 45
    g.extra_done = g.special and fulfilled(g)
    if g.extra_done:
        g.bonus += 35
    if g.tug_clear:
        g.bonus += 10
    if not g.used_auto and g.leg == g.mission.total:
        if g.mission.index == 5 and g.battery >= 15 and not g.errors:
            g.bonus += 40
        if g.mission.index == 11 and g.radial <= 0.5 and not g.passed:
            g.bonus += 50
    if g.contract == 4:
        g.bonus += 30 if g.radial <= 0.15 else 10 if g.radial <= 0.45 else 0
    if g.contract == 1 and g.flight_seconds <= 6.6 * g.leg:
        g.bonus += 25
    if (g.contract == 2 or g.mission.index == 1) and g.elapsed <= 10 and g.quality != "Tergores":
        g.bonus += 20
    if g.mission.index == 4 and g.scanned:
        g.bonus += 30
    if g.mission.index == 11 and not g.passed:
        g.bonus += 20
    if g.endless and g.perfect == 2:
        g.kits = min(4, g.kits + 1)
    if g.expedition:
        from .expedition import award

        award(g)
    g.score += g.bonus
    if not g.endless and not g.daily:
        g.unique.add(f"{g.mission.code}-{g.leg}")


def order_request(g):
    if g.mission.index == 4:
        return "SAR"
    if g.mission.index == 1 or g.contract == 2:
        return "Klinik"
    if g.cargo == 4:
        return "Rapuh"
    if g.cargo == 2:
        return "Mesin"
    if g.convoy:
        return "Konvoi"
    if g.sky == 2:
        return "Badai"
    return "Presisi"


REQUESTS = {
    "SAR": "Sekoci • Pindai Q dan pakai winch",
    "Klinik": "Klinik • Utuh ≤10 s, coba parasut",
    "Rapuh": "Sensor • Benturan di bawah 20 J",
    "Mesin": "Kapal mogok • Winch, maksimal 12 s",
    "Konvoi": "Konvoi • Pusat dek ±0,40 m",
    "Badai": "Badai • Tanpa tabrakan, radius 0,60 m",
    "Presisi": "Dermaga • Pusat dek ±0,30 m",
}


def task(g):
    if g.special:
        return "F   " + REQUESTS[order_request(g)] + "   +35"
    if g.mission.index == 0 and g.leg == 1:
        return "Lewati kapal tunda di 19 m atau sesudah 2,85 s   +10"
    return "F   Titipan tambahan   /   " + REQUESTS[order_request(g)]


def fulfilled(g):
    return {
        "SAR": g.scanned and g.rig == 2,
        "Klinik": g.elapsed <= 10 and g.quality in ("Utuh", "Sempurna"),
        "Rapuh": g.flight.energy < 20,
        "Mesin": g.rig == 2 and g.elapsed <= 12,
        "Konvoi": g.radial <= 0.40,
        "Badai": not g.passed and g.radial <= 0.60,
        "Presisi": g.radial <= 0.30,
    }[order_request(g)]
