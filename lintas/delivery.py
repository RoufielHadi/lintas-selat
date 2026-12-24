"""Integrasi penerbangan kampanye dalam satuan SI."""

from dataclasses import dataclass
from math import sin

METHODS = ("Jatuh bebas", "Parasut", "Winch")
TITLES = (
    "Latihan dek",
    "Obat darurat",
    "Peti rapuh",
    "Dua kapal",
    "Pencarian SAR",
    "Operasi malam",
    "Konvoi",
    "Badai",
    "Baterai terbatas",
    "Presisi",
    "Lintasan jauh",
    "Operasi akhir",
)
GOALS = (
    "Kirim ke dek hijau",
    "Lepas sebelum 8,6 s",
    "Gunakan parasut atau winch",
    "Pilih kapal sesuai manifest",
    "Kirim pelampung ke sekoci",
    "Ikuti lampu dek",
    "Pilih kapal konvoi",
    "Hadapi angin berubah",
    "Cadangan daya terbatas",
    "Bidik dalam ±1,2 m",
    "Jaga daya untuk pulang",
    "Konvoi dan kargo rapuh",
)
UPGRADES = ("Baterai", "Motor", "Stabilizer", "Navigasi", "Pengait", "Parasut", "Rangka")
BONUS = (
    "Kapasitas +25%",
    "Akselerasi +25%",
    "Hembusan -30%",
    "Prediksi lebih teliti",
    "Muat 40% lebih cepat",
    "Kanopi lebih lebar",
    "Tahan benturan ringan",
)
BADGES = (
    "Penerbangan pertama",
    "Pendaratan presisi",
    "Penakluk badai",
    "Hemat energi",
    "Tanpa gagal",
    "Master Nusantara",
    "Ahli numerik",
)


def canopy(t):
    u = min(1, max(0, (t - 0.32) / 0.48))
    return u * u * (3 - 2 * u)


@dataclass
class Path:
    config: object
    release: float
    origin: float
    states: list
    h: float
    t: float
    surface: str = "Dek"
    energy: float = 0

    @property
    def distance(self):
        return self.point(self.t)[0]

    def sample(self, t):
        j = min(len(self.states) - 2, max(0, int(t / self.h)))
        f = min(1, max(0, t / self.h - j))
        return tuple(a + f * (b - a) for a, b in zip(self.states[j], self.states[j + 1]))

    def point(self, t):
        return self.sample(min(self.t, t))[:2]

    def offset(self, route, release):
        return self.origin + self.distance - route.ship(self.release + self.t)


def surface(g, x, when):
    d = x - g.route.ship(when)
    tilt = g.weather.attitude(when)[0]
    y = g.weather.deck(when) + sin(tilt) * d
    u = d * g.direction
    if abs(d) > 11.6:
        return -13 / 6, "Laut"
    if -10.9 <= u <= -6:
        return y + 3.0, "Kabin"
    if 6.3 <= u <= 10.5 and g.mission.index != 4:
        return y + 1.6, "Kontainer"
    return y, "Dek"


def trace(g, method="RK4", h=0.06, physical=False):
    cfg = g.live
    r = g.elapsed
    states = [(0.0, cfg.altitude, cfg.speed, cfg.climb)]

    # Winch mengikuti kecepatan kapal setelah pengereman horizontal.
    def slope(t, s):
        x, y, v, b = s
        if g.rig == 2:
            return v, -4.5, 4 * (g.ship_v - v), 0.0
        k = cfg.drag
        if g.rig == 1:
            k += (1.02 + 0.28 * ("Parasut" in g.gear)) * canopy(t) / cfg.mass
        return v, b, k * (g.wind + g.weather.breeze(r + t) - v), -9.81 - k * b

    def shift(s, d, k):
        return tuple(a + k * b for a, b in zip(s, d))

    def next_state(s, t):
        a = slope(t, s)
        if method == "Euler":
            return shift(s, a, h)
        b = slope(t + h / 2, shift(s, a, h / 2))
        c = slope(t + h / 2, shift(s, b, h / 2))
        d = slope(t + h, shift(s, c, h))
        return tuple(
            v + h * (i + 2 * j + 2 * k + last) / 6 for v, i, j, k, last in zip(s, a, b, c, d)
        )

    p = Path(cfg, r, g.x, states, h, 0)

    def gap(t, s):
        if physical:
            floor, name = surface(g, g.x + s[0], r + t)
        else:
            floor, name = g.weather.deck(r + t), "Dek"
        return s[1] - floor, name

    for j in range(int(10 / h)):
        s = next_state(states[-1], j * h)
        states.append(s)
        if gap((j + 1) * h, s)[0] <= 0:
            break
    else:
        raise ValueError("Kontak tidak ditemukan")
    lo, hi = j * h, (j + 1) * h
    for _ in range(22):
        mid = (lo + hi) / 2
        if gap(mid, p.sample(mid))[0] > 0:
            lo = mid
        else:
            hi = mid
    p.t = hi
    s = p.sample(hi)
    p.surface = gap(hi, s)[1]
    u = hi + r
    vy = (g.weather.deck(u + 0.001) - g.weather.deck(u - 0.001)) / 0.002
    p.energy = (
        0.5 * cfg.mass * ((s[2] - g.ship_v) ** 2 + ((-4.5 if g.rig == 2 else s[3]) - vy) ** 2)
    )
    return p


def launch_load(g):
    g.release = g.elapsed
    g.left -= 1
    g.flight = trace(g, h=0.005, physical=True)
    g.chart = [trace(g, m, 0.05) for m in ("Euler", "RK4")]
    g.prediction = g.chart[1]
    reference = trace(g, h=0.005)
    g.chart_errors = [abs(q.distance - reference.distance) for q in g.chart]
    g.mode = "drop"
    g.fx = 0
    if g.rig == 2:
        g.battery = max(0, g.battery - 2 * g.flight.t)
        g.spent += 2 * g.flight.t


def arrival(g):
    g.offset = g.flight.offset(g.route, g.release)
    energy = g.flight.energy
    fragile = g.cargo in (0, 4) or g.mission.index in (2, 11)
    limit = (89 if fragile else 235) * g.cfg.mass
    g.quality = "Utuh" if energy < limit * 0.66 else "Tergores" if energy < limit else "Rusak"
    if g.flight.surface == "Laut":
        g.reason = "Jatuh ke laut"
        g.quality = "Hilang"
    elif g.flight.surface != "Dek":
        g.reason = "Mengenai " + g.flight.surface.lower()
    elif g.target != g.order_ship:
        g.reason = "Salah kapal"
    elif abs(g.offset) > g.radius:
        g.reason = "Di luar zona"
    elif g.quality == "Rusak":
        g.reason = "Benturan keras"
    elif g.battery <= 0:
        g.reason = "Daya habis"
    elif abs(g.offset) < 0.25 and g.quality == "Utuh":
        g.quality = "Sempurna"
    g.finish(not g.reason)


def fit_drag(times, relative):
    """Regresi ln kecepatan relatif terhadap waktu, untuk eksperimen linear."""
    from math import log

    if len(times) != len(relative) or len(times) < 2:
        raise ValueError("Dua sampel atau lebih")
    mean = sum(times) / len(times)
    denom = sum((t - mean) ** 2 for t in times)
    if not denom or min(relative) <= 0:
        raise ValueError("Sampel tidak sah")
    return -sum((t - mean) * log(v) for t, v in zip(times, relative)) / denom
