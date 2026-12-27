"""Pengujian lepas saat indikator menyala pertama kali. Satu penerbangan per kasus."""

import csv
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy", PYGAME_HIDE_SUPPORT_PROMPT="1")
sys.path.insert(0, str(Path(__file__).resolve().parent / "tests"))
from test_voyage import ROOT, load, pg, start

from lintas import delivery


def test_case(job):
    hz, d, i = job
    pg.init()
    out = []
    for j in range(4):
        g = start(d)
        g.begin(i)
        if j >= g.mission.total:
            break
        g.leg = j
        g.dock()
        load(g)
        for n in range(21 * hz):
            if g.mode != "run":
                break
            k = int(g.x >= 21)
            lift = 0
            if k < len(g.hazards) and g.x < g.gate:
                h = 12.7 if g.hazards[k] == "K" else 19.3
                lift = 1 if g.live.altitude < h - 0.35 else -1 if g.live.altitude > h + 0.35 else 0
            g.steer(0, lift)
            g.update(1 / hz)
            if g.mode == "run" and delivery.aim_ready(g):
                g.key(pg.K_SPACE)
                g.update(9)
                break
        out.append(
            [hz, d, i + 1, j + 1, g.radius, g.release, getattr(g, "radial", None), g.hit, g.reason]
        )
    return out


if __name__ == "__main__":
    with ProcessPoolExecutor(5) as pool:
        rows = [
            r
            for group in pool.map(
                test_case,
                [(hz, d, i) for hz in (20, 30, 60, 120) for d in range(1, 4) for i in range(12)],
            )
            for r in group
        ]
    with (ROOT / "data" / "indikator80.csv").open("w", newline="") as f:
        csv.writer(f).writerows(
            [
                [
                    "Hz",
                    "tingkat",
                    "level",
                    "kiriman",
                    "radius_m",
                    "lepas_s",
                    "radial_m",
                    "diterima",
                    "alasan",
                ],
                *rows,
            ]
        )
    print(len(rows), sum(r[-2] for r in rows), [r for r in rows if not r[-2]][:10])
    if len(rows) != 468 or not all(r[-2] for r in rows):
        sys.exit(1)
