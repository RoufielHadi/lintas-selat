"""Validasi konvergensi dan simulasi angin. Jalankan dari folder game."""

import csv
import os
from dataclasses import replace
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
from lintas import delivery, dispatch
from lintas.express import wilson
from lintas.gameplay import Game
from lintas.model import Config, Weather, exact_x, horizontal


def convergence():
    for quadratic in (False, True):
        cfg = Config(quadratic=quadratic)
        ref = exact_x(2, 10, 2, cfg)
        for method, p in (("Euler", 1), ("RK4", 4)):
            prev = None
            for h in (0.2, 0.1, 0.05, 0.025):
                steps = horizontal(replace(cfg, h=h, method=method), 2, 2, Weather(), 0)
                x = steps[-1][1]
                extrap = x + (x - prev) / (2**p - 1) if prev is not None else None
                yield [
                    int(quadratic),
                    method,
                    h,
                    x,
                    ref,
                    abs(x - ref),
                    (len(steps) - 1) * p,
                    extrap,
                    abs(extrap - ref) if extrap is not None else None,
                ]
                prev = x


def save(name, header, rows):
    with (Path(__file__).parent / "bukti" / "data" / (name + "90.csv")).open("w", newline="") as f:
        csv.writer(f).writerows([header, *rows])


def main():
    rows = list(convergence())
    assert all(rows[i][5] < rows[i - 1][5] for i in range(16) if i % 4)
    save(
        "konvergensi",
        [
            "kuadratik",
            "metode",
            "h",
            "x",
            "eksak",
            "galat",
            "evaluasi",
            "richardson",
            "galat_ekstrapolasi",
        ],
        rows,
    )
    g = Game()
    g.board(1)
    g.begin(0)
    g.contract = 3
    dispatch.configure(g)
    wind = []
    for seed in (41, 73, 109):
        for n in (128, 256, 512, 1024):
            r = dispatch.estimate(g, 1, "RK4", 0.05, n=n, sample_seed=seed)
            p = r["success"]
            wind.append([seed, n, round(n * p), p, *wilson(p, n)])
    save("angin", ["seed", "n", "diterima", "proporsi", "wilson_bawah", "wilson_atas"], wind)
    print(wind[0], wind[3])
    contacts = []
    for i in range(12):
        g.begin(i)
        for rig in range(3):
            g.rig = rig
            t = dispatch.estimate(g, rig, n=1)["t"]
            g.elapsed = t
            g.x = t * g.live.speed
            a, b = [delivery.trace(g, h=h, physical=True) for h in (0.005, 0.0025)]
            contacts.append(
                [
                    i + 1,
                    rig,
                    t,
                    a.distance,
                    b.distance,
                    abs(a.distance - b.distance),
                    abs(a.energy - b.energy),
                    a.surface,
                    b.surface,
                ]
            )
    save(
        "kontak",
        [
            "level",
            "alat",
            "lepas",
            "x_005",
            "x_0025",
            "selisih_m",
            "selisih_J",
            "permukaan_a",
            "permukaan_b",
        ],
        contacts,
    )
    print(max(r[5] for r in contacts), max(r[6] for r in contacts))


if __name__ == "__main__":
    main()
