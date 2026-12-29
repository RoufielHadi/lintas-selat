import os
import sys
from pathlib import Path

os.environ.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
sys.path.insert(0, str(Path(__file__).parent / "tests"))
import csv
from copy import copy
from dataclasses import replace
from statistics import median
from time import perf_counter

from test_voyage import load, pg, start

from lintas import harbor, visual
from lintas.art import drone
from lintas.voyage import collision

p = Path(__file__).parent / "bukti" / "data"
pg.init()
rows = []
for rig in range(3):
    g = start(1)
    g.begin(0)
    g.rig = rig
    load(g)
    while g.x < 54:
        g.update(1 / 60)
    times = []
    for j in range(12):
        a = copy(g)
        a.interactive = True
        t = perf_counter()
        a.key(pg.K_SPACE)
        times.append(round((perf_counter() - t) * 1000, 2))
        a.drop_job.result(timeout=30)
        a.update(0.01)
        assert a.mode == "drop"
        sx = g.route.ship(g.elapsed)
        pre = visual.camera_at(g, 0, g.x, sx)
        post = visual.camera_at(a, 0, a.x, sx, a.x)
        old = max(a.x - 85, min(a.x - 45 if rig == 2 else pre, a.x - 18))
        rows.append([rig, j + 1, round(6 * (old - pre), 3), round(6 * (post - pre), 3), times[-1]])
    print(rig, median(times), min(times), max(times))
assert len(rows) == 36 and all(r[3] == 0 for r in rows)
with (p / "rilis130.csv").open("w", newline="") as f:
    csv.writer(f).writerows(
        [["alat", "uji", "pergeseran_lama_px", "pergeseran_baru_px", "waktu_tombol_ms"], *rows]
    )
rows = []
g = start(1)
for i in range(30):
    g.begin(i)
    for j, k in enumerate(g.hazards):
        for z in (0, 6):
            g.lane_z = z
            for n in range(6):
                g.elapsed = g.clock = 1.4 + 0.12 * n
                g.x, h = g.hazard(j)
                for alt in (h + 2, h - 2) if k == "B" else (h + 0.01,) if k == "M" else (h - 0.01,):
                    g.live = replace(g.live, altitude=alt)
                    assert not collision(k, h, alt)
                    block = pg.Surface((640, 360), pg.SRCALPHA)
                    harbor.obstacles(g, block, lambda u: 180 + round((u - g.x) * 6))
                    mask = pg.mask.from_surface(block)
                    for angle in (-14, 0, 14):
                        b = pg.Surface((84, 72), pg.SRCALPHA)
                        drone(b, 42, 36, g.clock, False, health=g.rotors)
                        visual.crate(b, 42, 42, g.cargo)
                        b = pg.transform.rotate(b, angle)
                        r = b.get_rect(center=(180, 237 - round(6 * alt) - 3 * z - 6))
                        overlap = mask.overlap_area(pg.mask.from_surface(b), r.topleft)
                        rows.append([i + 1, j, k, z, n, angle, overlap])
with (p / "kontur130.csv").open("w", newline="") as f:
    csv.writer(f).writerows(
        [["level", "indeks", "jenis", "jalur", "sampel", "sudut", "piksel_tumpang_tindih"], *rows]
    )
print(len(rows), sum(int(x[-1] > 0) for x in rows), [x for x in rows if x[-1]][:4])
assert rows and not any(r[-1] for r in rows)
