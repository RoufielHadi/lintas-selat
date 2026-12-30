"""Reproduksi hasil dan pasangan laporan tanpa membuka profil pemain."""

import csv
import os
from itertools import product
from pathlib import Path

os.environ.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy", PYGAME_HIDE_SUPPORT_PROMPT="1")
from lintas.experiment import Experiment, Settings
from lintas.lab import FIELDS, Lab
from lintas.notebook import report


def run():
    folder = Path(__file__).resolve().parent / "bukti" / "data" / "lab17"
    folder.mkdir(exist_ok=True, parents=True)

    def values(name):
        return FIELDS[name][1]

    lab = Lab()
    lab.select(4)
    with (folder / "kontak.csv").open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow("H tol waktu acuan residu iterasi".split())
        for h, tol in product(values("altitude"), values("tol")):
            e = Experiment(Settings(altitude=h, tol=tol))
            assert abs(e.time - e.reference) <= tol
            out.writerow([h, tol, e.time, e.reference, e.residual, len(e.history)])
    with (folder / "adaptif.csv").open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow("drag wind atol rtol galat_m evaluasi tolak".split())
        for k, w, tol in product(values("drag"), values("wind"), values("adaptive_tol")):
            e = Experiment(Settings(drag=k, wind=w, adaptive_tol=tol))
            assert abs(sum(h for _, h, _, ok in e.attempts if ok) - 2) < 1e-10
            assert e.adaptive[-1] == 7 * len(e.attempts)
            out.writerow(
                [
                    k,
                    w,
                    tol,
                    0.1 * tol,
                    e.adaptive[1],
                    e.adaptive[2],
                    sum(not a[-1] for a in e.attempts),
                ]
            )
    with (folder / "risiko.csv").open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow("tol H w r prediksi acuan analitik lulus".split())
        for w, r, p in [(0, 3, 0), (0, 2.625, 1), (6, 2.875, 0), (6, 2.5, 1)]:
            for tol in (0.25, 0.00001):
                lab.rebuild(Settings(altitude=10, tol=tol, release=r, wind=w, samples=128))
                e = lab.e
                assert e.checked[-1][1] == e.exact_p == p
                assert lab.goal()[1] == bool(p)
                out.writerow(
                    [tol, 10, w, r, e.risk[-1][1], e.checked[-1][1], e.exact_p, lab.goal()[1]]
                )
    for name, page, a, b in [
        (
            "biseksi",
            4,
            Settings(altitude=10, tol=0.25, release=3, samples=128),
            Settings(altitude=10, tol=0.00001, release=3, samples=128),
        ),
        ("langkah", 0, Settings(), Settings(h=0.25)),
    ]:
        lab.select(page)
        for suffix, cfg in (("A", a), ("B", b)):
            lab.rebuild(cfg)
            path = folder / f"{name}_{suffix}.csv"
            lab.e.export(folder).replace(path)
            if suffix == "A":
                lab.baseline = lab.e
            else:
                report(path, lab)
    print("48 kontak, 343 skenario RK45, 8 kasus risiko, 2 pasangan laporan OK")


if __name__ == "__main__":
    run()
