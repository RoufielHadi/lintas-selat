"""Integrasi penerbangan kampanye dalam satuan SI."""

from dataclasses import dataclass
from math import cos, hypot, sin

METHODS = ("Jatuh bebas", "Parasut", "Winch")
TITLES = (
    "Latihan dek",
    "Obat darurat",
    "Peti rapuh",
    "Dua kapal",
    "Pencarian SAR",
    "Final I • Terminal malam",
    "Konvoi",
    "Badai",
    "Baterai terbatas",
    "Presisi",
    "Lintasan jauh",
    "Final II • Badai selat",
    "Selat sibuk",
    "Dermaga timur",
    "Konvoi malam",
    "Hujan teluk",
    "Jalur ganda",
    "Final Asia",
    "Muara Tejo",
    "Terminal barat",
    "Konvoi Baltik",
    "Lintasan Hudson",
    "Terusan",
    "Badai Atlantik",
    "Jalur selat",
    "Tanjung barat",
    "Konvoi selatan",
    "Pelabuhan barat",
    "Musim hujan",
    "Final Pasifik",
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
    "Hindari burung",
    "Naik di atas tiang",
    "Periksa kapal tujuan",
    "Antisipasi angin badai",
    "Ikuti urutan rintangan",
    "Jaga posisi saat konvoi berbelok",
    "Lewati burung di muara",
    "Awasi tiang di terminal",
    "Jaga jarak dari kabel",
    "Turun sebelum kabel",
    "Naik melintasi terminal",
    "Ikuti kapal saat badai",
    "Hindari tiang",
    "Antisipasi burung",
    "Ganti ketinggian sebelum kabel",
    "Terbang di bawah kabel",
    "Jaga jarak dari burung",
    "Bidik kapal di tengah badai",
)
UPGRADES = ("Baterai", "Motor", "Stabilizer", "Navigasi", "Pengait", "Parasut", "Rangka")
BONUS = (
    "Kapasitas +25 unit",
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


def power(speed, mass, wind, climb=0, throttle=0):
    return (
        1.48
        + 0.010 * (speed - wind) ** 2
        + 0.00032 * abs(speed - wind) ** 3
        + 0.5 * mass
        + 0.6 * abs(climb)
        + 0.5 * abs(throttle)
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
    ship_id: int | None = None
    correction: float = 0
    lateral: float = 0
    cubic: bool = False

    @property
    def distance(self):
        return self.point(self.t)[0]

    def sample(self, t):
        j = min(len(self.states) - 2, max(0, int(t / self.h)))
        f = min(1, max(0, t / self.h - j))
        left, right = self.states[j : j + 2]
        out = [a + f * (b - a) for a, b in zip(left, right)]
        if self.cubic:
            # Hermite posisi dan turunannya di dalam langkah RK4.
            for i, k in ((0, 2), (1, 3), (4, 5)):
                delta = right[i] - left[i]
                a, b = left[k] * self.h, right[k] * self.h
                c = 3 * delta - 2 * a - b
                d = a + b - 2 * delta
                out[i] = left[i] + f * (a + f * (c + f * d))
                out[k] = (a + f * (2 * c + 3 * f * d)) / self.h
        return tuple(out)

    def peak_tension(self):
        """Estimasi gaya kabel dari percepatan diskret tanpa hambatan udara."""
        if len(self.states[0]) < 7:
            return 0.0
        return self.config.mass * max(
            hypot((b[2] - a[2]) / self.h, 9.81 + (b[3] - a[3]) / self.h, (b[5] - a[5]) / self.h)
            for a, b in zip(self.states, self.states[1:])
        )

    def point(self, t):
        return self.sample(min(self.t, t))[:2]

    def offset(self, route, release):
        return self.origin + self.distance - route.ship(self.release + self.t) - self.correction


def station(g, ship, t):
    """Pusat dek x, z dan kecepatan memanjang. Kapal kedua bergerak relatif."""
    from .ops import movement

    dx, dv = movement(g, ship, t)
    x = g.route.ship(t) + dx
    v = g.ship_v + dv
    # Kapal bermanuver di jalur sempit.
    if g.mission.index in (6, 9, 11):
        x += 0.95 * (1 - cos(1.3 * t))
        v += 1.235 * sin(1.3 * t)
    if ship == 0:
        return x, 0.0, v
    return x - 2.4 + 0.17 * t + 0.35 * sin(t), 6.0, v + 0.17 + 0.35 * cos(t)


def heading(g, ship, t):
    # Mundur saat bermanuver tidak memutar badan kapal atau zona kontak.
    return 1 if g.ship_v >= 0 else -1


def elevation(g, ship, t, d=0, z=0):
    phase = t + ship * 0.73
    pitch, roll = g.weather.attitude(phase)
    return g.weather.deck(phase) + sin(pitch) * d + sin(roll) * z


HALF_WIDTHS = (0.18, 0.25, 0.22, 0.24, 0.19, 0.14, 0.26)


def edge_samples(g, path, j):
    """Sampel kedua sisi batas kapal sebelum mencari akar tinggi per permukaan."""
    lo, hi = j * path.h, (j + 1) * path.h
    half = HALF_WIDTHS[g.cargo]
    length, width = 11.6 - half, 2.2 - half
    edges = (-length, -10.9 - half, -6 + half, 6.3 - half, 10.5 + half, length)
    cuts = set()
    for ship in range(1 + int(g.convoy)):

        def relative(t, state):
            moment = path.release + t
            cx, cz, _ = station(g, ship, moment)
            return (path.origin + state[0] - cx) * heading(g, ship, moment), state[4] - cz

        left = relative(lo, path.states[j])
        right = relative(hi, path.states[j + 1])
        for axis, limits in enumerate((edges, (-width, width))):
            low, high = sorted((left[axis], right[axis]))
            for edge in limits:
                if not low <= edge <= high or low == high:
                    continue
                a, b = lo, hi
                for _ in range(36):
                    m = (a + b) / 2
                    if (relative(m, path.sample(m))[axis] < edge) == (left[axis] < right[axis]):
                        a = m
                    else:
                        b = m
                cuts.update((a, b))
    return sorted(cuts)


def contact_at(g, x, z, t):
    for ship in range(1 + int(g.convoy)):
        cx, cz, _ = station(g, ship, t)
        d = x - cx
        # Setengah lebar peti (m). Pusat alas harus memiliki dukungan penuh.
        half = HALF_WIDTHS[g.cargo]
        if abs(d) + half > 11.6 or abs(z - cz) + half > 2.2:
            continue
        y = elevation(g, ship, t, d, z - cz)
        u = d * heading(g, ship, t)
        if -10.9 - half <= u <= -6 + half:
            return y + 3, "Kabin", ship
        if 6.3 - half <= u <= 10.5 + half and g.mission.index != 4:
            return y + 1.6, "Kontainer", ship
        return y, "Dek", ship
    return -13 / 6, "Laut", None


def trace(g, method="RK4", h=0.06, physical=False, *, _reuse=None):
    cfg = g.live
    r = g.elapsed
    lane = g.target
    z0 = 6.0 * lane
    payout = getattr(g, "payout", 4.5)

    # Dua sudut bandul kecil dengan panjang kabel berubah dan redaman.
    def slope(t, s):
        wind = g.wind + g.weather.breeze(r + t)
        cross = 0.32 * g.weather.breeze(r + t + 0.6)
        if g.rig == 2:
            x, v, a, w, b, q = s
            length = 1 + payout * t
            accel = 1.65 * (station(g, lane, r + t)[2] - v)
            damp = 2 * payout / length + 0.65
            return (
                v,
                accel,
                w,
                (cfg.drag * (wind - v) - accel - 9.81 * sin(a)) / length - damp * w,
                q,
                (cfg.drag * cross - 9.81 * sin(b)) / length - damp * q,
            )
        x, y, v, b, z, vz = s
        k = cfg.drag
        if g.rig == 1:
            k += (1.02 + 0.28 * ("Parasut" in g.gear)) * canopy(t) / cfg.mass
        return v, b, k * (wind - v), -9.81 - k * b, vz, k * (cross - vz)

    def world(t, s):
        if g.rig != 2:
            return s
        x, v, a, w, b, q = s
        length = 1 + payout * t
        return (
            x + length * sin(a) * cos(b),
            cfg.altitude + 1 - length * cos(a) * cos(b),
            v + payout * sin(a) * cos(b) + length * (cos(a) * cos(b) * w - sin(a) * sin(b) * q),
            -payout * cos(a) * cos(b) + length * (sin(a) * cos(b) * w + cos(a) * sin(b) * q),
            z0 + length * sin(b),
            payout * sin(b) + length * cos(b) * q,
            x,
        )

    state = (
        (0.0, cfg.speed, getattr(g, "swing_angle", 0.0), getattr(g, "swing_rate", 0.0), 0.0, 0.0)
        if g.rig == 2
        else (0.0, cfg.altitude, cfg.speed, cfg.climb, z0, 0.0)
    )
    states = [world(0, state)]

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

    p = Path(cfg, r, g.x, states, h, 0, cubic=method == "RK4")

    def gap(t, s):
        if physical:
            floor, name, ship = contact_at(g, g.x + s[0], s[4], r + t)
        else:
            floor, name, ship = elevation(g, lane, r + t), "Dek", lane
        return s[1] - floor, name, ship

    # Satu peluncuran memiliki lintasan yang sama hingga permukaan kontak.
    # Hanya gunakan ulang langkah RK4 identik. Uji batas dek tetap independen.
    if _reuse is not None and gap((len(_reuse.states) - 1) * h, _reuse.states[-1])[0] <= 0:
        states.extend(_reuse.states[1:])
    for j in range(int(10 / h)):
        if j + 1 < len(states):
            s = states[j + 1]
        else:
            state = next_state(state, j * h)
            s = world((j + 1) * h, state)
            states.append(s)
        lo, hi = j * h, (j + 1) * h
        if physical:
            for cut in edge_samples(g, p, j):
                if gap(cut, p.sample(cut))[0] <= 0:
                    hi = cut
                    break
                lo = cut
            else:
                if gap(hi, s)[0] > 0:
                    continue
            break
        if gap(hi, s)[0] <= 0:
            break
    else:
        raise ValueError("Kontak tidak ditemukan")
    del states[j + 2 :]
    for _ in range(22):
        mid = (lo + hi) / 2
        if gap(mid, p.sample(mid))[0] > 0:
            lo = mid
        else:
            hi = mid
    p.t = hi
    s = p.sample(hi)
    _, p.surface, p.ship_id = gap(hi, s)
    u = hi + r
    ship = lane if p.ship_id is None else p.ship_id
    cx, cz, v = station(g, ship, u)
    p.correction = cx - g.route.ship(u)
    p.lateral = s[4] - cz
    d = g.x + s[0] - cx if physical else 0.0
    vy = (
        elevation(g, ship, u + 0.001, d, p.lateral) - elevation(g, ship, u - 0.001, d, p.lateral)
    ) / 0.002
    if p.ship_id is None:
        vy = v = 0
    p.energy = 0.5 * cfg.mass * ((s[2] - v) ** 2 + (s[3] - vy) ** 2 + s[5] ** 2)
    return p


def release_data(g):
    """Hanya membaca salinan keadaan saat Spasi, tanpa mixer atau penyimpanan."""
    g.flight = trace(g, h=0.005, physical=True)
    return analysis_data(g)


def analysis_data(g):
    g.chart = [trace(g, m, 0.05) for m in ("Euler", "RK4")]
    g.prediction = g.chart[1]
    reference = trace(g, h=0.005, _reuse=g.flight)
    g.chart_errors = [abs(q.distance - reference.distance) for q in g.chart]
    g.metrics = [
        (
            abs(q.offset(g.route, g.release) - reference.offset(g.route, g.release)),
            abs(q.t - reference.t),
            abs(q.energy - reference.energy),
            abs(q.lateral - reference.lateral),
        )
        for q in g.chart
    ]
    from .dispatch import STEPS
    from .ops import evaluate

    evaluate(g, STEPS, reference)
    return {
        name: getattr(g, name)
        for name in (
            "flight",
            "chart",
            "prediction",
            "chart_errors",
            "metrics",
            "epsilon",
            "budget",
            "step_errors",
            "costs",
            "best_step",
            "medal",
        )
    }


def launch_load(g):
    from copy import copy

    from .dispatch import _worker
    from .visual import sling

    if getattr(g, "drop_job", None):
        return
    g.release_swing = 0 if g.expedition and g.rig == 2 else sling(g)
    g.release_power = g.battery
    sample = copy(g)
    sample.release = sample.elapsed
    if getattr(g, "interactive", False) and not g.lesson and not getattr(g, "training", False):
        g.drop_job = _worker.submit(
            physical_first if getattr(g, "desktop", False) else release_data, sample
        )
    else:
        apply_release(g, release_data(sample))


def physical_first(sample):
    from .dispatch import _worker

    sample.flight = trace(sample, h=0.005, physical=True)
    return {"flight": sample.flight, "analysis_job": _worker.submit(analysis_data, sample)}


def poll_analysis(g):
    job = getattr(g, "analysis_job", None)
    if job and job.done():
        for key, value in job.result().items():
            setattr(g, key, value)
        g.analysis_job = None


def apply_release(g, values):
    g.drop_job = None
    g.release = g.elapsed
    g.left -= 1
    for name, value in values.items():
        setattr(g, name, value)
    g.mode = "drop"
    g.fx = 0
    if g.rig == 2:
        g.max_tension = g.flight.peak_tension()
        g.battery = max(0, g.battery - 2 * g.flight.t)
        g.spent += 2 * g.flight.t
    from .career import reserve

    reserve(g)


def limit(g):
    return (
        70 if g.contract == 2 else 89 if g.cargo in (0, 4) or g.mission.index in (2, 11) else 235
    ) * g.cfg.mass


AIM_MARGIN = 0.10


def aim_radius(g):
    """Cadangan untuk prediksi nominal. Kontak tetap memakai radius fisik."""
    return g.radius - AIM_MARGIN


def aim_ready(g):
    """Saran pelepasan, bukan jaminan kontak dengan dek bergelombang."""
    p = g.prediction
    if (
        abs(g.lane_z - 6 * g.target) > 0.001
        or g.x < g.gate
        or g.restricted()
        or g.target != g.order_ship
        or not hasattr(p, "lateral")
    ):
        return False
    threshold = limit(g)
    return (
        hypot(p.offset(g.route, g.elapsed), p.lateral) <= aim_radius(g)
        and p.energy < threshold
        and (g.rig != 2 or g.battery > 2 * p.t)
    )


def arrival(g):
    g.offset = g.flight.offset(g.route, g.release)
    energy = g.flight.energy
    threshold = limit(g)
    g.quality = (
        "Utuh" if energy < threshold * 0.66 else "Tergores" if energy < threshold else "Rusak"
    )
    if g.flight.surface == "Laut":
        g.reason = "Jatuh ke laut"
        g.quality = "Hilang"
    elif g.flight.surface != "Dek":
        g.reason = "Mengenai " + g.flight.surface.lower()
    elif g.flight.ship_id != g.order_ship:
        g.reason = "Salah kapal"
    elif hypot(g.offset, g.flight.lateral) > g.radius:
        g.reason = "Di luar zona"
    elif g.quality == "Rusak":
        g.reason = "Benturan keras"
    elif g.battery <= 0:
        g.reason = "Daya habis"
    elif hypot(g.offset, g.flight.lateral) < 0.25 and g.quality == "Utuh":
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
