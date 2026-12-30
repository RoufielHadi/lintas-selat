"""Percobaan pelengkap untuk laboratorium. Waktu dalam s, jarak dalam m."""

from math import exp

from . import model as m

ROOTS = ("Biseksi", "Newton", "Secant", "Regula Falsi")


def roots(s):
    def f(t):
        return m.height(t, s.altitude)

    for name in ROOTS:
        a, b = 0.0, 6.0
        if name == "Newton":
            b = 2.0
        rows = []
        for _ in range(80):
            if name == "Biseksi":
                x = (a + b) / 2
            elif name == "Newton":
                x = b - f(b) / (49.05 * (exp(-0.2 * b) - 1))
            else:
                x = b - f(b) * (b - a) / (f(b) - f(a))
            value = f(x)
            rows.append((a, b, x, value))
            # Satu kriteria untuk semua metode di halaman ini.
            if abs(value) <= s.root_tol:
                break
            if name in ("Newton", "Secant"):
                a, b = b, x
            elif value > 0:
                a = x
            else:
                b = x
        yield name, rows


def odes(s, stages):
    for method, cost in (("Euler", 1), ("Heun", 2), ("Midpoint", 2), ("RK4", 4)):
        x, v = 0.0, 10.0
        rows = [(0.0, x, v, 0.0, 0)]
        for i in range(1, round(2 / s.h) + 1):
            x, v = m.step(x, v, s.wind, s.h, method, stages=stages)
            t = i * s.h
            rows.append((t, x, v, abs(x - m.exact_x(t, 10, s.wind)), i * cost))
        yield method, rows, cost


def energy(s):
    # Drone sehat, laju awal 9 m/s, percepatan konstan nonnegatif, peti 0.8 kg.
    from .delivery import power

    v, a, n = 9 - s.wind, s.acceleration, s.panels
    dt = 3 / n
    pts = [(i * dt, power(9 + a * i * dt, 0.8, s.wind)) for i in range(n + 1)]

    def integral(p):
        return ((v + 3 * a) ** (p + 1) - v ** (p + 1)) / (a * (p + 1)) if a else 3 * v**p

    exact = 3 * 1.88 + 0.01 * integral(2) + 0.00032 * integral(3)
    y = [val for _, val in pts]
    values = [
        dt * sum(y[:-1]),
        dt * (sum(y) - (y[0] + y[-1]) / 2),
        dt / 3 * (y[0] + y[-1] + 4 * sum(y[1:-1:2]) + 2 * sum(y[2:-1:2])),
    ]
    return (
        pts,
        exact,
        [(name, x, abs(x - exact)) for name, x in zip(("Kiri", "Trapesium", "Simpson"), values)],
    )


def ship_position(t):
    from math import sin

    return 32 + 2 * t + 2.5 * sin(1.4 * t)


def ships(s):
    # Spline kubik natural, eliminasi tridiagonal untuk kisi seragam.
    n = s.nodes - 1
    h = 6 / n
    y = [ship_position(i * h) for i in range(n + 1)]
    diag = [4.0] * (n + 1)
    d = [0.0] + [6 * (y[i - 1] - 2 * y[i] + y[i + 1]) / h**2 for i in range(1, n)] + [0.0]
    for i in range(2, n):
        diag[i] -= 1 / diag[i - 1]
        d[i] -= d[i - 1] / diag[i - 1]
    for i in range(n - 1, 0, -1):
        d[i] = (d[i] - d[i + 1]) / diag[i]

    def sample(t):
        from math import prod

        i = min(n - 1, int(t / h))
        u = t / h - i
        linear = (1 - u) * y[i] + u * y[i + 1]
        poly = sum(
            v * prod((t / h - j) / (k - j) for j in range(n + 1) if j != k) for k, v in enumerate(y)
        )
        cubic = linear + h * h / 6 * (((1 - u) ** 3 - (1 - u)) * d[i] + (u**3 - u) * d[i + 1])
        return t, ship_position(t), linear, poly, cubic

    return [sample(i / 20) for i in range(121)], sample(s.track)


def objective(s, t, r):
    """Biaya tak berdimensi: simpangan/1m, waktu/1s, energi pra-lepas/10 unit."""
    from math import cos, sin

    a = t - 5 * (1 - exp(-0.2 * t))
    w = s.wind + 2 * sin(2 * r)
    d = 10 * r + 10 * (t - a) + a * w - ship_position(r + t)
    dp = 8 + 4 * a * cos(2 * r) - 3.5 * cos(1.4 * (r + t))
    dd = -8 * a * sin(2 * r) + 4.9 * sin(1.4 * (r + t))
    power = 3 + 0.08 * s.wind**2
    penalty = s.weight * (1 + power / 10)
    return d * d + penalty * r, 2 * d * dp + penalty, 2 * (dp * dp + d * dd), d, power * r


def optimize(s, t):
    def f(r):
        return objective(s, t, r)

    curve = [(i / 40, f(i / 40)[0]) for i in range(201)]
    trials = []
    for name in ("Newton", "Gradien"):
        r = s.start
        rows = []
        status = "Batas iterasi"
        for _ in range(101):
            j, g, curvature, d, energy = f(r)
            rows.append((r, j, g, curvature, d, energy))
            if abs(g) < 1e-6 or (r == 0 and g > 0) or (r == 5 and g < 0):
                status = "Stasioner" if 0 < r < 5 else "Batas domain"
                break
            if name == "Newton":
                if curvature <= 1e-10:
                    status = "Kurva nonkonveks"
                    break
                step = 1 / curvature
            else:
                step = 0.01
            for _ in range(30):
                nxt = max(0, min(5, r - step * g))
                if f(nxt)[0] <= j + 0.0001 * g * (nxt - r):
                    break
                step *= 0.5
            else:
                status = "Langkah gagal"
                break
            r = nxt
        trials.append((name, rows, status))
    return curve, trials
