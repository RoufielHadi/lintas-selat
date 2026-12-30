"""Gerak dua sumbu dalam SI. Pisahkan prediksi HUD dari kontak fisik."""

from dataclasses import dataclass, replace
from math import atan, cos, cosh, expm1, log, log1p, sin, sqrt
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
    Route("Muara Kabut", (46, 38, 34, 22), 3, 3),
    Route("Tanjung Hujan", (34, 42, 46, 58), -6, 5),
    Route("Selat Badai", (42, 46, 38, 26), -3, 7),
)


@dataclass(frozen=True)
class Config:
    speed: float = 10
    altitude: float = 16
    method: str = "Euler"
    h: float = 0.02
    tol: float = 0.001
    quadratic: bool = False
    chute: bool = False
    climb: float = 0.0
    field: bool = False
    mass: float = 1.0

    @property
    def vertical_drag(self):
        # Dalkıran & Kırteke (2024), laju desain, bukan laju observasi.
        return G / 4.5**2 if self.field else self.drag

    @property
    def drag(self):
        # Kedua hukum memberi percepatan sama pada laju relatif 10 m/s.
        return (0.85 if self.chute else K) / ((10 if self.quadratic else 1) * self.mass)


@dataclass(frozen=True)
class Weather:
    wave: float = 0.0
    phase: float = 0.0
    swing: float = 0.0
    front: float = 0.0

    def attitude(self, t):
        # Sudut dalam radian, amplitudo per meter gelombang.
        return (
            0.105 * self.wave * sin(1.45 * t + self.phase),
            0.14 * self.wave * sin(2.1 * t + self.phase + 0.8),
        )

    def deck(self, t):
        pitch, roll = self.attitude(t)
        # Proyeksi vertikal titik sasaran pada lengan 1,5 dan 0,8 m.
        return self.wave * sin(1.9 * t + self.phase) + 1.5 * sin(pitch) + 0.8 * sin(roll)

    def breeze(self, t):
        wind = self.swing * sin(2.4 * t + self.phase)
        if self.front:
            from .ports import squall

            wind += self.front * squall(t, self.phase)
        return wind


def height(t, altitude, cfg=None):
    """Solusi vertikal dengan hambatan per sumbu. Arah positif ke atas."""
    cfg = cfg or Config()
    k, v = cfg.vertical_drag, cfg.climb
    if not (cfg.quadratic or cfg.field):
        return altitude - (v + G / k) * expm1(-k * t) / k - G * t / k
    terminal = sqrt(G / k)
    omega = G / terminal
    # Integralkan fase naik sampai puncak, lalu fase turun dari keadaan diam.
    if v > 0:
        theta = atan(v / terminal)
        rise = min(t, theta / omega)
        altitude += log(cos(theta - omega * rise) / cos(theta)) / k
        t -= rise
        v = 0.0
    from math import sinh

    return altitude - log(cosh(omega * t) - v / terminal * sinh(omega * t)) / k


def flight_time(altitude, tol, cfg=None, weather=Weather(), release=0.0, *, history=None):
    field = cfg is not None and cfg.field
    a, b, n = 0.0, 12.0 if field else 6.0, 0

    def gap(t):
        return height(t, altitude, cfg) - weather.deck(release + t)

    if (
        not 1e-12 <= tol <= 0.5
        or not 0 < altitude <= (47 if field else 30)
        or not gap(0) > 0 > gap(b)
    ):
        raise ValueError("Selang atau toleransi tidak sah")
    while (b - a) / 2 > tol:
        m = (a + b) / 2
        n += 1
        value = gap(m)
        if history is not None:
            history.append((a, b, m, value))
        if value > 0:
            a = m
        else:
            b = m
    return (a + b) / 2, n


def exact_x(t, speed, wind, cfg=None):
    cfg = cfg or Config()
    v, k = speed - wind, cfg.drag
    if cfg.quadratic:
        return wind * t + (1 if v >= 0 else -1) * log1p(k * abs(v) * t) / k
    return wind * t - v * expm1(-k * t) / k


def step(x, v, wind, dt, method, cfg=None, weather=Weather(), time=0, *, stages=None):
    cfg = cfg or Config()

    def slope(u, s):
        rel = wind + weather.breeze(time + s) - u
        return u, cfg.drag * rel * (abs(rel) if cfg.quadratic else 1)

    a, b = slope(v, 0)
    if method == "Euler":
        return x + dt * a, v + dt * b
    if method == "Heun":
        c, d = slope(v + dt * b, dt)
        return x + dt * (a + c) / 2, v + dt * (b + d) / 2
    if method == "Midpoint":
        c, d = slope(v + dt * b / 2, dt / 2)
        return x + dt * c, v + dt * d
    if method != "RK4":
        raise ValueError("Metode tidak dikenal")
    c, d = slope(v + dt * b / 2, dt / 2)
    e, f = slope(v + dt * d / 2, dt / 2)
    g, j = slope(v + dt * f, dt)
    if stages is not None:
        stages.append((a, b, c, d, e, f, g, j))
    return x + dt * (a + 2 * c + 2 * e + g) / 6, v + dt * (b + 2 * d + 2 * f + j) / 6


def horizontal(cfg, wind, duration, weather, release):
    if not 0.001 <= cfg.h <= 0.5 or not 0 < duration <= (12 if cfg.field else 6):
        raise ValueError("Langkah tidak sah")
    t, x, v = 0.0, 0.0, cfg.speed
    states = [(t, x, v)]
    while t < duration:
        end = min(duration, len(states) * cfg.h)
        x, v = step(x, v, wind, end - t, cfg.method, cfg, weather, release + t)
        t = end
        states.append((t, x, v))
    return states


@dataclass
class Flight:
    config: Config
    wind: float
    t: float
    splits: int
    states: list
    weather: Weather
    release: float
    origin: float

    @property
    def distance(self):
        return self.states[-1][1]

    @property
    def error(self):
        if self.weather.swing or self.weather.front:
            ref = horizontal(
                replace(self.config, method="RK4", h=0.001),
                self.wind,
                self.t,
                self.weather,
                self.release,
            )[-1][1]
        else:
            ref = exact_x(self.t, self.config.speed, self.wind, self.config)
        return abs(self.distance - ref)

    def point(self, t):
        """Posisi relatif horizontal dan ketinggian dunia sejak pelepasan."""
        cfg = self.config
        if t >= self.t:
            return self.distance, self.weather.deck(self.release + self.t)
        i = min(int(t / cfg.h), len(self.states) - 2)
        s, x, v = self.states[i]
        x, _ = step(x, v, self.wind, t - s, cfg.method, cfg, self.weather, self.release + s)
        return x, height(t, cfg.altitude, cfg)

    def offset(self, route, release):
        return (
            self.origin
            + self.config.speed * (release - self.release)
            + self.distance
            - route.ship(release + self.t)
        )


def simulate(cfg, wind, weather=Weather(), release=0.0, origin=None):
    t, n = flight_time(cfg.altitude, cfg.tol, cfg, weather, release)
    states = horizontal(cfg, wind, t, weather, release)
    return Flight(
        cfg, wind, t, n, states, weather, release, cfg.speed * release if origin is None else origin
    )


def contact(cfg, wind, weather=Weather(), release=0.0, origin=None):
    """Skor dan animasi selalu memakai waktu kontak yang dipertajam."""
    return simulate(replace(cfg, method="RK4", h=0.005, tol=1e-9), wind, weather, release, origin)


def optimal_release(route, flight, limit=8):
    """Satu langkah Newton per ruas untuk prediksi angin konstan dan dek rata."""
    best, loss = 0.0, float("inf")
    for i, end in enumerate(TIMES[1:]):
        lo = max(0.0, TIMES[i] - flight.t)
        hi = min(limit, end - flight.t)
        if hi < lo:
            continue
        u = (route.positions[i + 1] - route.positions[i]) / (end - TIMES[i])
        slope = flight.config.speed - u
        delta = flight.offset(route, lo)
        r = lo if abs(slope) < 1e-12 else min(hi, max(lo, lo - delta / slope))
        value = flight.offset(route, r) ** 2
        if value < loss:
            best, loss = r, value
    return best


def wind_samples(route, flight, n=256, seed=42):
    if n < 1:
        raise ValueError("Jumlah sampel tidak sah")
    rng = Random(seed)

    def distance(delta):
        return (
            horizontal(
                flight.config, flight.wind + delta, flight.t, flight.weather, flight.release
            )[-1][1]
            - flight.distance
        )

    # Hanya hambatan linear yang memberi jarak afin terhadap angin.
    slope = distance(1)
    draws = [rng.uniform(-route.gust, route.gust) for _ in range(n)]
    return [distance(x) if flight.config.quadratic else slope * x for x in draws]


def probability(offset, samples):
    return sum(abs(offset + dx) <= RADIUS for dx in samples) / len(samples)
