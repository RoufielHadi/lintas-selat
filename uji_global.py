"""Pengukuran pada kiriman pertama Easy, benih bawaan, tanpa peningkatan."""

import csv
from pathlib import Path

from lintas import dispatch
from lintas import navigation as nav
from lintas.gameplay import Game
from lintas.model import exact_x
from lintas.voyage import ALL_PORTS


def run():
    out = Path(__file__).parent / "bukti" / "data" / "navigasi100.csv"
    with (
        out.open("w", newline="", encoding="utf8") as f,
        (out.parent / "strategi120.csv").open("w", newline="", encoding="utf8") as report,
    ):
        strategies = csv.writer(report)
        strategies.writerow(
            ["pelabuhan", "tujuan", "tinggi", "laju", "lepas_s", "jendela_s", "daya", "kontak32"]
        )
        w = csv.writer(f)
        w.writerow(
            "level pelabuhan konflik_awal dek32 multi32 daya_pulang h_m v_ms konflik_akhir rk45_m evaluasi galat_m angin_err gps_err".split()
        )
        for i, port in enumerate(ALL_PORTS):
            g = Game()
            g.board(1)
            g.begin(i)
            a = dispatch.estimate(g, g.rig, step=0.05, validate=True)
            g.multi = True
            b = dispatch.estimate(g, g.rig, step=0.05, validate=True)
            g.multi = False
            h, v = g.plan_h, g.plan_v
            hits = nav.conflicts(g, h, v)
            pair = nav.optimize(g)
            for idx, label in enumerate(("Aman", "Hemat", "Cepat")):
                g.strategy = idx
                choice = pair if idx == 0 else nav.optimize(g)
                if not choice:
                    strategies.writerow([port[0], label, "", "", "", "", "", ""])
                    continue
                g.plan_h, g.plan_v = choice
                r = dispatch.estimate(g, g.rig, step=0.05, validate=True)
                strategies.writerow(
                    [
                        port[0],
                        label,
                        *choice,
                        r["t"],
                        r["span"][1] - r["span"][0] if r["span"] else 0,
                        r["draw"],
                        round(32 * r["success"]),
                    ]
                )
                g.plan_h, g.plan_v = h, v
            x, n = nav.adaptive(v, g.wind, g.cfg.drag, 2)
            err = abs(x - exact_x(2, v, g.wind, g.cfg))
            assert err < 1e-6
            after = len(nav.conflicts(g, *pair)) if pair else ""
            assert not after
            w.writerow(
                [
                    i + 1,
                    port[0],
                    len(hits),
                    round(32 * a["success"]),
                    round(32 * b["success"]),
                    round(g.battery - a["draw"] - 6, 2),
                    *(pair or ("", "")),
                    after,
                    x,
                    n,
                    err,
                    g.sensor_wind - g.wind,
                    g.sensor_v - g.ship_v,
                ]
            )


if __name__ == "__main__":
    run()
