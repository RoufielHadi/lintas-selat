"""Uji penghalusan proyeksi Full HD dengan input datar yang sama seperti audit 13."""

import csv
from statistics import median
from time import perf_counter_ns

from lintas import motion
from lintas.runtime import Audio
from uji_kontrak import ROOT, load, pg, start


def measure():
    pg.mixer.pre_init(22050, -16, 2, 512)
    pg.init()
    audio = Audio()
    screen = pg.Surface((1920, 1080))
    canvas = pg.Surface((640, 360))
    rows = []
    for i in (0, 11, 17, 26, 29):
        g = start(1)
        g.journey = True
        g.begin(i)
        load(g)
        for frame in range(300):
            stamp = perf_counter_ns()
            g.update(1 / 60)
            audio.sync(g)
            motion.present(g, canvas, screen)
            elapsed = (perf_counter_ns() - stamp) / 1e6
            rows.append([i, frame, g.mode, g.draw_center, elapsed])
            if g.mode != "run":
                break
    data = sorted(row[-1] for row in rows[30:])
    xs = [r[3] for r in rows if r[0] == 0]
    print(len(rows), len(xs), len(set(xs)), max(abs(a - b) for a, b in zip(xs, xs[1:])))
    print(
        median(data),
        data[int(0.95 * len(data))],
        data[int(0.99 * len(data))],
        max(data),
        sum(x > 1000 / 60 for x in data),
    )
    assert len(set(xs)) >= 190
    (ROOT / "data").mkdir(parents=True, exist_ok=True)
    with (ROOT / "data" / "gerak150.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["port_index", "frame", "mode", "screen_x", "ms"])
        w.writerows(rows)
    pg.quit()


if __name__ == "__main__":
    measure()
