"""Semua jarak dalam meter dan semua waktu dalam detik."""

from dataclasses import dataclass
from math import expm1
from random import Random

G, K = 9.81, 0.2
RADIUS = 1.5
STEPS = (0.02, 0.5, 0.25, 0.125)
TOLS = (0.001, 0.25, 0.00001)
TIMES = (0, 4, 8, 14)


@dataclass(frozen=True)
class Route:
    name: str
    positions: tuple
    wind: float
    gust: float

    def ship(self, t):
        """Interpolasi linier antartitik rute dalam koordinat dunia."""
        if not 0 <= t <= TIMES[-1]:
            raise ValueError("Waktu di luar rute kapal")
        for i, end in enumerate(TIMES[1:]):
            if t <= end:
                f = (t - TIMES[i]) / (end - TIMES[i])
                return self.positions[i] * (1 - f) + self.positions[i + 1] * f


ROUTES = (
    Route("Teluk Pagi", (32, 40, 48, 60), 0, 2),
    Route("Karang Barat", (45, 41, 35, 29), -5, 4),
    Route("Pulau Angin", (36, 48, 56, 74), 4, 6),
)


def height(t, altitude):
    """Paket dilepas tanpa kecepatan awal vertikal."""
    return altitude - G / K * (t + expm1(-K * t) / K)


def flight_time(altitude, tol):
    a, b, count = 0.0, 6.0, 0
    if not 1e-12 <= tol <= 0.5 or not 0 < altitude <= 30:
        raise ValueError("Toleransi atau tinggi tidak sah")
    while (b - a) / 2 > tol:
        m = (a + b) / 2
        count += 1
        if height(m, altitude) > 0:
            a = m
        else:
            b = m
    return (a + b) / 2, count


def exact_x(t, speed, wind):
    """Jarak mendatar analitik untuk validasi."""
    return wind * t - (speed - wind) * expm1(-K * t) / K


def step(x, v, wind, dt, method):
    """Satu langkah sistem (x', v') = (v, k(wind-v))."""

    def slope(speed):
        return speed, K * (wind - speed)

    a, b = slope(v)
    if method == "Euler":
        return x + dt * a, v + dt * b
    if method != "RK4":
        raise ValueError("Metode harus Euler atau RK4.")
    c, d = slope(v + dt * b / 2)
    e, f = slope(v + dt * d / 2)
    g, j = slope(v + dt * f)
    return x + dt * (a + 2 * c + 2 * e + g) / 6, v + dt * (b + 2 * d + 2 * f + j) / 6


def horizontal(vx, wind, duration, h, method):
    if not 0.001 <= h <= 0.5 or not 0 < duration <= 6:
        raise ValueError("Langkah atau durasi di luar batas.")
    states = [(0.0, 0.0, vx)]
    t, x = 0.0, 0.0
    while t < duration:
        end = min(duration, len(states) * h)
        x, vx = step(x, vx, wind, end - t, method)
        t = end
        states.append((t, x, vx))
    return states


@dataclass(frozen=True)
class Config:
    speed: float = 10
    altitude: float = 16
    method: str = "Euler"
    h: float = STEPS[0]
    tol: float = TOLS[0]


@dataclass
class Flight:
    config: Config
    wind: float
    t: float
    splits: int
    states: list

    @property
    def distance(self):
        return self.states[-1][1]

    @property
    def error(self):
        return abs(self.distance - exact_x(self.t, self.config.speed, self.wind))

    def point(self, t):
        if t >= self.t:
            return self.distance, 0.0
        cfg = self.config
        s, x, v = self.states[min(int(t / cfg.h), len(self.states) - 2)]
        x, _ = step(x, v, self.wind, t - s, cfg.method)
        return x, max(0.0, height(t, cfg.altitude))

    def offset(self, route, release):
        return self.config.speed * release + self.distance - route.ship(release + self.t)


def simulate(cfg, wind):
    t, n = flight_time(cfg.altitude, cfg.tol)
    states = horizontal(cfg.speed, wind, t, cfg.h, cfg.method)
    return Flight(cfg, wind, t, n, states)


def optimal_release(route, flight, limit=8):
    """Newton untuk meminimalkan kuadrat selisih pada setiap ruas rute."""
    best, loss = 0.0, float("inf")
    for i, end in enumerate(TIMES[1:]):
        lo = max(0.0, TIMES[i] - flight.t)
        hi = min(limit, end - flight.t)
        if hi < lo:
            continue
        ship_speed = (route.positions[i + 1] - route.positions[i]) / (end - TIMES[i])
        slope = flight.config.speed - ship_speed
        delta = flight.offset(route, lo)
        # J' = 2 delta slope, J'' = 2 slope². Ruas datar memakai ujung kiri.
        r = lo if abs(slope) < 1e-12 else min(hi, max(lo, lo - delta / slope))
        value = flight.offset(route, r) ** 2
        if value < loss:
            best, loss = r, value
    return best


def wind_samples(route, flight, n=256, seed=42):
    """Perubahan jarak terhadap satu realisasi angin per lemparan.

    Sistem dan kedua integrator bersifat afin dalam w. Selisih dua simulasi
    memberi sensitivitas eksak sehingga estimasi dapat diperbarui tiap frame.
    """
    if n < 1:
        raise ValueError("Jumlah sampel harus positif")
    rng = Random(seed)
    slope = simulate(flight.config, flight.wind + 1).distance - flight.distance
    return [slope * rng.uniform(-route.gust, route.gust) for _ in range(n)]


def probability(offset, samples):
    return sum(abs(offset + dx) <= RADIUS for dx in samples) / len(samples)
