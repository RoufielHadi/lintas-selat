"""Uji dua urutan, per pelabuhan dan tingkat, tanpa menyentuh profil pengguna."""

import csv
from concurrent.futures import ProcessPoolExecutor

from uji_kontrak import ROOT, fly, load, pg, start


def check(job):
    d, i, n = job
    pg.init()
    g = start(d)
    g.begin(i)
    for _ in range(n):
        g.key(pg.K_n)
    assert g.charter == n
    peak = 27
    while g.mode == "dock":
        if g.cargo in (0, 4):
            g.rig = 2
        load(g)
        fly(g, 20)
        peak = max(peak, g.temperature)
        if g.mode != "result" or not g.hit:
            break
        g.key(pg.K_RETURN)
        g.update(1.3)
    return d, i + 1, n, g.leg, g.mode, g.reason, round(peak, 2), g.swaps, g.receipt


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        rows = list(
            pool.map(check, [(d, i, n) for d in (1, 2, 3) for i in range(30) for n in (1, 2)])
        )
    with (ROOT / "data" / "prioritas130.csv").open("w", newline="") as f:
        csv.writer(f).writerows(
            [
                [
                    "tingkat",
                    "level",
                    "prioritas",
                    "diterima",
                    "hasil",
                    "sebab",
                    "suhu",
                    "servis",
                    "koin",
                ],
                *rows,
            ]
        )
    print(sum(x[4] == "win" for x in rows), len(rows), [x for x in rows if x[4] != "win"][:10])
