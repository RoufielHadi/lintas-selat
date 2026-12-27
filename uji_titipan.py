"""Pilot untuk titipan opsional, konfigurasi dipilih sebelum lepas landas."""

import csv
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.update(SDL_AUDIODRIVER="dummy", SDL_VIDEODRIVER="dummy", PYGAME_HIDE_SUPPORT_PROMPT="1")
sys.path.insert(0, str(Path(__file__).resolve().parent / "tests"))
from test_voyage import ROOT, fly, load, pg, start

from lintas import ops


def run(pair):
    d, i = pair
    pg.init()
    rows = []
    for j in range(4):
        g = start(d)
        g.begin(i)
        if j >= g.mission.total:
            break
        g.leg = j
        g.dock()
        job = ops.order_request(g)
        for v in (9, 10, 11, 12, 13, 14):
            g = start(d)
            g.begin(i)
            g.leg = j
            g.dock()
            g.key(pg.K_f)
            if job == "Obat" and g.rig == 0:
                g.key(pg.K_c)
            if job in ("Mesin", "SAR", "Rapuh"):
                while g.rig != 2:
                    g.key(pg.K_c)
            if v != 9:
                g.key(pg.K_v)
                for _ in range(v - 9):
                    g.key(pg.K_d)
                g.key(pg.K_RETURN)
            load(g)

            def scan(a):
                if job == "SAR" and a.x >= 10 and not a.scanned:
                    a.key(pg.K_q)

            fly(g, 20, scan)
            if g.extra_done:
                break
        rows.append([d, i + 1, j + 1, job, v, g.rig, g.elapsed, g.hit, g.extra_done])
    return rows


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        rows = [
            row
            for group in pool.map(run, [(d, i) for d in (1, 2, 3) for i in range(12)])
            for row in group
        ]
    with (ROOT / "data" / "titipan80.csv").open("w", newline="") as file:
        csv.writer(file).writerows(
            [
                [
                    "tingkat",
                    "level",
                    "kiriman",
                    "titipan",
                    "laju",
                    "alat",
                    "waktu",
                    "diterima",
                    "bonus",
                ],
                *rows,
            ]
        )
    print(len(rows), sum(r[-1] for r in rows), [r for r in rows if not r[-1]][:12])
    if len(rows) != 117 or not all(r[-1] for r in rows):
        sys.exit(1)
