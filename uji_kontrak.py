"""Pilot deterministik seluruh pasangan pelabuhan dan kontrak, tanpa profil pengguna."""

import csv
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.update(SDL_AUDIODRIVER="dummy", SDL_VIDEODRIVER="dummy", PYGAME_HIDE_SUPPORT_PROMPT="1")
sys.path.insert(0, str(Path(__file__).resolve().parent / "tests"))
from test_voyage import ROOT, fly, load, pg, start

from lintas import delivery, dispatch


def run(job):
    d, i, k = job
    pg.init()
    g = start(d)
    g.begin(i)
    g.contract = k
    dispatch.configure(g)
    rows = []
    while g.mode == "dock":
        if k == 2:
            g.rig = 2
        power = g.battery
        load(g)
        fly(g, 20)
        rows.append(
            [
                d,
                i + 1,
                dispatch.CONTRACTS[k],
                g.leg if g.hit else g.leg + 1,
                delivery.METHODS[g.rig],
                g.release,
                g.radial,
                power,
                g.swaps,
                g.epsilon if g.release is not None else "",
                dispatch.STEPS[g.best_step]
                if g.release is not None and g.best_step is not None
                else "",
                g.bonus,
                g.reason or "OK",
                g.mode,
            ]
        )
        if not g.hit or g.mode != "result":
            break
        g.key(pg.K_RETURN)
        g.update(1.3)
    return rows


if __name__ == "__main__":
    asia = "--asia" in sys.argv
    world = "--global" in sys.argv
    ports = range(30) if world else range(12, 18) if asia else range(12)
    jobs = [(d, i, k) for d in range(1, 4) for i in ports for k in range(5)]
    with ProcessPoolExecutor(4) as pool:
        rows = [r for group in pool.map(run, jobs) for r in group]
    with (
        ROOT
        / "data"
        / ("kontrak_global100.csv" if world else "kontrak_asia90.csv" if asia else "kontrak60.csv")
    ).open("w", newline="") as f:
        csv.writer(f).writerows(
            [
                [
                    "tingkat",
                    "level",
                    "kontrak",
                    "kiriman",
                    "alat",
                    "lepas_s",
                    "radial_m",
                    "daya_awal",
                    "servis_kumulatif",
                    "toleransi",
                    "h_optimal",
                    "bonus",
                    "hasil",
                    "mode",
                ],
                *rows,
            ]
        )
    for r in rows:
        if r[-2] != "OK":
            print(r)
    wins = sum(r[-1] == "win" for r in rows)
    print(wins, len(rows))
    if (wins, len(rows)) != ((450, 1445) if world else (90, 280) if asia else (180, 585)) or any(
        r[-2] != "OK" for r in rows
    ):
        sys.exit(1)
