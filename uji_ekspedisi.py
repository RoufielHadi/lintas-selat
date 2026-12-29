"""Regresi perjalanan dan konvergensi kontak fisik pada tiga langkah waktu."""

import csv
import sys
from copy import copy

from lintas import delivery, horizon
from uji_kontrak import ROOT, fly, load, pg, start


def operation(g):
    if g.brief:
        g.key(pg.K_RETURN)
    for j in range(1600):
        if g.state != "fly":
            break
        if j % 5 == 0:
            g.mouse(round(horizon.target(g, g.time + 0.7)), 161, True)
            g.key(pg.K_SPACE)
        g.update(0.04)
    assert g.state == "clear", (g.site, g.choice, g.time)


def audit(story):
    pg.init()
    rows = []
    for d in range(1, 4):
        g = start(d)
        g.journey = story
        for i in range(30):
            g.begin(i)
            while g.mode == "dock":
                load(g)
                fly(g, 20)
                if not g.hit:
                    print("Gagal", d, i, g.leg, g.reason, g.offset, flush=True)
                    break
                a = copy(g)
                a.elapsed = g.release
                p = g.flight
                q = delivery.trace(a, h=0.0025, physical=True)
                r = delivery.trace(a, h=0.00125, physical=True)
                assert (p.ship_id, p.surface) == (q.ship_id, q.surface) == (r.ship_id, r.surface)
                rows.append(
                    [
                        d,
                        i + 1,
                        g.leg,
                        g.rig,
                        abs(p.distance - q.distance),
                        abs(q.distance - r.distance),
                        abs(p.t - r.t),
                        abs(p.energy - r.energy),
                        abs(p.offset(g.route, p.release) - r.offset(g.route, r.release)),
                    ]
                )
                if g.mode == "result":
                    g.key(pg.K_RETURN)
                    g.update(1.3)
            if g.mode == "rescue":
                assert g.chapter_op
                operation(g)
        print(d, len(rows), len(g.chapters), len(g.stars), flush=True)
        assert len(g.stars) == 30 and len(g.chapters) == (10 if story else 0)
    (ROOT / "data").mkdir(exist_ok=True, parents=True)
    with (ROOT / "data" / ("ekspedisi150.csv" if story else "kontak150.csv")).open(
        "w", newline=""
    ) as f:
        w = csv.writer(f)
        w.writerow(
            [
                "tingkat",
                "lokasi",
                "leg",
                "alat",
                "dx_5_2.5ms_m",
                "dx_2.5_1.25ms_m",
                "dt_s",
                "dE_J",
                "drel_m",
            ]
        )
        w.writerows(rows)
    print([max(r[i] for r in rows) for i in range(4, 9)])
    assert len(rows) == (259 if story else 289)
    assert max(r[-1] for r in rows) < 1e-4 and max(r[-2] for r in rows) < 0.001
    pg.quit()


if __name__ == "__main__":
    audit("--standar" not in sys.argv)
