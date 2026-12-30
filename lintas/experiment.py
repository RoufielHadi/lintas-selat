"""Eksperimen terkontrol untuk Teluk Pagi, tanpa status kampanye."""

from dataclasses import dataclass, replace
from math import exp, log2
from random import Random

from . import model as m
from . import practicum as pr
from .express import wilson
from .navigation import integrate


@dataclass(frozen=True)
class Settings:
    start: float = 1.5
    weight: float = 0.5
    nodes: int = 4
    track: float = 2.75
    panels: int = 4
    acceleration: int = 2
    root_tol: float = 0.001
    h: float = 0.5
    tol: float = 0.001
    altitude: int = 16
    wind: int = 0
    release: float = 2.625
    samples: int = 256
    seed: int = 42
    drag: float = 5.0
    adaptive_tol: float = 1e-5


def convergence(cfg, wind):
    # T tetap dan simpul akhir sama. Jangan campur galat waktu kontak.
    end = 2.0
    exact = m.exact_x(end, cfg.speed, wind, cfg)
    for method in ("Euler", "RK4"):
        last = None
        for n in (4, 8, 16, 32, 64, 128):
            h = end / n
            path = m.horizontal(replace(cfg, method=method, h=h), wind, end, m.Weather(), 0)
            err = abs(path[-1][1] - exact)
            order = log2(last / err) if last and err else None
            yield (method, h, err, order, n * (4 if method == "RK4" else 1))
            last = err


def reference_time(height):
    # Solusi independen untuk model linear di Teluk Pagi.
    t = 2.0
    for _ in range(12):
        decay = exp(-0.2 * t)
        y = height + 49.05 * (5 * (1 - decay) - t)
        t -= y / (49.05 * (decay - 1))
    return t


class Experiment:
    def __init__(self, settings):
        self.settings = s = settings
        cfg = self.cfg = m.Config(h=s.h, tol=s.tol, altitude=s.altitude)
        self.ships = pr.ships(s)
        self.energy = pr.energy(s)
        self.roots = list(pr.roots(s))
        self.history = []
        t, _ = m.flight_time(s.altitude, s.tol, cfg, history=self.history)
        self.time = t
        self.residual = m.height(t, s.altitude, cfg)
        self.reference = reference_time(s.altitude)
        self.optim = pr.optimize(s, self.reference)
        self.exact = m.exact_x(t, cfg.speed, s.wind, cfg)
        self.route = m.ROUTES[0]
        self.paths = [
            m.simulate(replace(cfg, method=name), s.wind, release=s.release)
            for name in ("Euler", "RK4")
        ]
        self.metrics = []
        for f in self.paths:
            error = abs(f.distance - self.exact)
            cost = (len(f.states) - 1) * (4 if f.config.method == "RK4" else 1)
            self.metrics.append(
                (
                    f.config.method,
                    f.distance,
                    error,
                    100 * error / abs(self.exact),
                    cost,
                    f.offset(self.route, s.release),
                )
            )
        self.stages = []
        self.odes = list(pr.odes(s, self.stages))
        self.series = list(convergence(cfg, s.wind))

        # Uji stabilitas terpisah, durasi dua detik, v' = k(w-v).
        self.attempts = []
        x, v, cost = integrate(
            cfg.speed,
            lambda t, v: s.drag * (s.wind - v),
            2,
            s.adaptive_tol,
            rtol=0.1 * s.adaptive_tol,
            history=self.attempts,
        )
        test = replace(cfg, mass=m.K / s.drag)
        target = m.exact_x(2, cfg.speed, s.wind, test)
        self.adaptive = (x, abs(x - target), cost)
        z = -s.drag * s.h
        self.stability = []
        for name, gain in (("Euler", 1 + z), ("RK4", 1 + z + z * z / 2 + z**3 / 6 + z**4 / 24)):
            path = m.horizontal(replace(test, method=name), s.wind, 2, m.Weather(), 0)
            self.stability.append(
                (
                    name,
                    abs(gain),
                    abs(path[-1][1] - target),
                    (len(path) - 1) * (4 if name == "RK4" else 1),
                )
            )

        flight = self.paths[1]
        self.optimum = m.optimal_release(self.route, flight)
        self.offset = flight.offset(self.route, s.release)
        self.best_offset = flight.offset(self.route, self.optimum)
        self.draws = m.wind_samples(self.route, flight, s.samples, s.seed)
        tstar = self.reference
        self.sensitivity = tstar - 5 * (1 - exp(-0.2 * tstar))
        self.dx_ref = (
            8 * s.release
            + 50 * (1 - exp(-0.2 * tstar))
            + self.sensitivity * s.wind
            - 32
            - 2 * tstar
        )
        rng = Random(s.seed)
        self.gusts = [rng.uniform(-2, 2) for _ in range(s.samples)]
        self.verified = [self.dx_ref + self.sensitivity * w for w in self.gusts]
        self.margin = m.RADIUS - abs(self.dx_ref)
        self.total = [abs(r[-1] - self.dx_ref) for r in self.metrics]
        self.exact_p = (
            max(
                0,
                min(2, (m.RADIUS - self.dx_ref) / self.sensitivity)
                - max(-2, (-m.RADIUS - self.dx_ref) / self.sensitivity),
            )
            / 4
        )
        self.seeds = []
        for seed in dict.fromkeys((s.seed, 42, 73, 101)):
            rng = Random(seed)
            rate = (
                sum(
                    abs(self.dx_ref + self.sensitivity * rng.uniform(-2, 2)) <= m.RADIUS
                    for _ in range(s.samples)
                )
                / s.samples
            )
            self.seeds.append((seed, rate))
        self.checked = []
        self.risk = []
        for n in (32, 64, 128, 256, 512, 1024, 2048, 4096):
            if n > s.samples:
                break
            p = m.probability(self.offset, self.draws[:n])
            q = sum(abs(d) <= m.RADIUS for d in self.verified[:n]) / n
            self.checked.append((n, q, *wilson(q, n)))
            self.risk.append((n, p, *wilson(p, n)))
        self.newton_checked = (
            sum(abs(d + 8 * (self.optimum - s.release)) <= m.RADIUS for d in self.verified)
            / s.samples
        )
        self.best_probability = m.probability(self.best_offset, self.draws)

    def export(self, folder=None):
        """Satu berkas panjang dengan satu baris per besaran dan indeks iterasi."""
        import csv
        from dataclasses import asdict
        from datetime import datetime
        from pathlib import Path

        folder = folder or Path.home() / "LintasSelat" / "Lab"
        folder.mkdir(parents=True, exist_ok=True)
        dest = folder / datetime.now().strftime("LS17_%Y%m%d_%H%M%S_%f.csv")
        with dest.open("x", newline="", encoding="utf-8-sig") as file:
            writer = csv.writer(file)
            writer.writerow(["bagian", "indeks", "besaran", "nilai"])

            def table(section, names, rows):
                for i, row in enumerate(rows, 1):
                    for key, val in zip(names.split(), row, strict=True):
                        writer.writerow([section, i, key, val])

            table(
                "model",
                "versi v0_m_s g_m_s2 k_lintasan_s_inv radius_m rentang_angin_m_s rtol_RK45",
                [("17.0", 10, 9.81, 0.2, m.RADIUS, 2, 0.1 * self.settings.adaptive_tol)],
            )
            table(
                "putusan",
                "sukses_prediksi sukses_acuan lulus_risiko",
                [
                    (
                        round(self.risk[-1][1] * self.settings.samples),
                        round(self.checked[-1][1] * self.settings.samples),
                        self.checked[-1][2] >= 0.95 and self.settings.samples <= 128,
                    )
                ],
            )
            cfg = asdict(self.settings)
            table("parameter", " ".join(cfg), [cfg.values()])
            table(
                "kontak",
                "T_s acuan_s galat_s residu_m x_analitik_m",
                [
                    (
                        self.time,
                        self.reference,
                        abs(self.time - self.reference),
                        self.residual,
                        self.exact,
                    )
                ],
            )
            table(
                "validasi",
                "offset_m margin_m peluang_eksak masuk",
                [(self.dx_ref, self.margin, self.exact_p, self.margin >= 0)],
            )
            table(
                "propagasi",
                "metode galat_total_m masuk_prediksi",
                [(r[0], v, abs(r[-1]) <= m.RADIUS) for r, v in zip(self.metrics, self.total)],
            )
            for solver, rows, status in self.optim[1]:
                table(
                    "optim_" + solver,
                    "r_s J turunan kelengkungan offset_m energi status_akhir",
                    [(*r, status) for r in rows],
                )
            table("kapal", "t_s acuan_m linear_m lagrange_m spline_m", self.ships[0])
            table("daya", "t_s unit_per_s", self.energy[0])
            table(
                "integral",
                "metode energi galat acuan",
                [(name, x, err, self.energy[1]) for name, x, err in self.energy[2]],
            )
            for method, rows in self.roots:
                table("akar_" + method, "a_s b_s x_s residu_m", rows)
            table("biseksi", "a_s b_s tengah_s f_m", self.history)
            table("hasil", "metode x_m galat_m relatif_persen evaluasi offset_m", self.metrics)
            for f in self.paths:
                table(f.config.method, "t_s x_m v_m_s", f.states)
            table("konvergensi", "metode h_s galat_m orde evaluasi", self.series)
            table("stabilitas", "metode penguatan galat_m evaluasi", self.stability)
            for method, rows, cost in self.odes:
                table("ode_" + method, "t_s x_m v_m_s galat_m evaluasi", rows)
            table("tahap_RK4", "k1x k1v k2x k2v k3x k3v k4x k4v", self.stages)
            table("RK45", "t_s h_s estimasi diterima", self.attempts)
            table("adaptif", "x_m galat_m evaluasi", [self.adaptive])
            table("benih", "seed p_acuan", self.seeds)
            table(
                "sampel",
                "angin_delta_m_s prediksi_m acuan_m masuk_prediksi masuk_acuan",
                [
                    (w, self.offset + x, d, abs(self.offset + x) <= m.RADIUS, abs(d) <= m.RADIUS)
                    for w, x, d in zip(self.gusts, self.draws, self.verified)
                ],
            )
            table("wilson_acuan", "N p bawah95 atas95", self.checked)
            table("peluang", "N p bawah95 atas95", self.risk)
            table(
                "Newton",
                "waktu_s offset_m peluang peluang_acuan",
                [(self.optimum, self.best_offset, self.best_probability, self.newton_checked)],
            )
        return dest
