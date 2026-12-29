"""Satu kiriman per pelabuhan dengan mixer virtual dan kalkulasi asinkron."""

import csv
from time import perf_counter

from lintas.runtime import Audio
from uji_kontrak import ROOT, fly, load, pg, start


def check():
    pg.mixer.pre_init(22050, -16, 2, 512)
    pg.init()
    audio = Audio()
    canvas = pg.Surface((640, 360))
    rows = []

    def render(g):
        g.draw(canvas)
        audio.sync(g)

    for i in range(30):
        g = start(1)
        g.interactive = True
        g.begin(i)
        render(g)
        g.battery = 20
        g.key(pg.K_b)
        for _ in range(34):
            g.update(0.05)
            render(g)
        load(g)
        render(g)
        fly(g, 20, capture=render)
        before = perf_counter()
        if g.drop_job is not None:
            render(g)
            g.drop_job.result(timeout=30)
            g.update(1 / 60)
        assert g.mode == "drop", (i, g.mode)
        render(g)
        ms = round(1000 * (perf_counter() - before), 2)
        for _ in range(160):
            g.update(0.05)
            render(g)
            if g.mode != "drop":
                break
        rows.append([i + 1, g.rig, ms, g.mode, g.hit])
        assert g.hit, (i, g.mode)
    pg.quit()
    with (ROOT / "data" / "interaktif130.csv").open("w", newline="") as f:
        csv.writer(f).writerows(
            [["level", "alat", "sisa_hingga_gambar_ms", "mode", "diterima"], *rows]
        )
    print(len(rows), max(r[2] for r in rows))


if __name__ == "__main__":
    check()
