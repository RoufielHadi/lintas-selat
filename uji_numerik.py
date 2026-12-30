"""Jalankan dengan Python dari lingkungan game. Tidak memakai profil pemain."""

import csv
import math
import sys
from dataclasses import replace
from math import exp, log2, sin
from pathlib import Path

from lintas import delivery as D
from lintas import model as M
from lintas.express import wilson
from uji_kontrak import load, pg, start

out = Path(__file__).resolve().parent / "bukti" / "data" / "numerik"
out.mkdir(exist_ok=True, parents=True)
pg.init()


def save(name, fields, rows):
    with (out / (name + ".csv")).open("w", newline="", encoding="utf8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(fields.split())
        w.writerows(rows)
    print(name, *rows, sep="\n")


def height(t, k):
    return 16 + 9.81 * ((1 - exp(-k * t)) / k - t) / k


def root(y, k):
    t = 2.0
    for _ in range(10):
        t -= (height(t, k) - y) / (9.81 * (exp(-k * t) - 1) / k)
    assert abs(height(t, k) - y) < 1e-11
    return t


ref = root(0, 0.2)
print("T acuan", ref)
rows = []
for tol in [0.25, 0.1, 0.01, 0.001, 0.00001]:
    t, n = M.flight_time(16, tol)
    rows.append([tol, n, t, abs(t - ref), abs(height(t, 0.2)), 3 / 2**n])
    assert abs(t - ref) <= tol
save("biseksi", "tol_s n T_s galat_s residu_m batas_s", rows)


def priok(story=False):
    g = start(1)
    g.journey = story
    g.begin(0)
    load(g)
    g.weather = M.Weather()
    g.rig = 0
    g.live = replace(g.live, climb=0.0)
    g.elapsed = 0
    assert (g.cargo, g.wind, g.live.speed, g.live.drag, g.live.altitude) == (0, 0, 9, 0.25, 16)
    return g


g = priok(True)
rows = []
for method in ["Euler", "RK4"]:
    prev = None
    for n in [4, 8, 16, 32, 64]:
        h = 1 / n
        x, y = D.trace(g, method, h).sample(1)[:2]
        ex = abs(x - 36 * (1 - exp(-0.25)))
        ey = abs(y - height(1, 0.25))
        rows.append([method, h, ex, ey, log2(prev / ex) if prev else None])
        prev = ex
assert abs(rows[-1][-1] - (1 if method == "Euler" else 4)) < 0.05
save("orde", "metode h_s galat_x_m galat_y_m orde_x", rows)

top = root(3, 0.25)
g.x = 63 + 0.4 * top - 5.825 - 36 * (1 - exp(-0.25 * top))
print("x awal, t atap", g.x, top)
rows = []
for h in [0.02, 0.01, 0.005, 0.0025, 0.00125, 0.000625, 0.0003125]:
    q = D.trace(g, h=h, physical=True)
    assert q.surface == "Kabin" and abs(q.t - top) < 1e-4
    rows.append([h, q.surface, q.t, q.t - top, q.distance])
save("kontak", "h_s objek T_s selisih_s jarak_m", rows)


def power(t):
    v = 13 - 2 * sin(2.4 * t)
    return 1.88 + 0.01 * v * v + 0.00032 * v**3


def midpoint(n):
    return math.fsum(power((i + 0.5) / n) for i in range(n)) / n


ref = midpoint(200000)
assert abs(ref - midpoint(100000)) < 1e-10
print("E acuan", ref)
rows = []
prev = None
for hz in [20, 40, 80, 120, 240, 480, 960]:
    g = priok()
    g.predict_campaign = lambda: None
    g.wind = -4
    g.weather = M.Weather(swing=2)
    for i in range(hz):
        g.elapsed = (i + 1) / hz
        g.pilot(1 / hz)
    e = abs(g.spent - ref)
    trap = sum((power(i / hz) + power((i + 1) / hz)) / (2 * hz) for i in range(hz))
    rows.append([hz, g.spent, e, log2(prev / e) if hz >= 240 else None, abs(trap - ref)])
    prev = e
assert abs(rows[-1][3] - 2) < 0.05
save("energi", "Hz konsumsi galat_game orde_game galat_trapesium_dua_ujung", rows)

rows = []
for tol in [0.25, 0.001, 0.00001]:
    f = M.simulate(M.Config(tol=tol), 0, release=2.625)
    dx = f.offset(M.ROUTES[0], 2.625)
    rows.append([tol, f.t, f.error, dx, abs(dx) <= M.RADIUS])
save("sasaran", "tol_s T_s galat_integrasi_m offset_m masuk_prediksi", rows)
rows = []
for h in [0.05, 0.025, 0.0125]:
    w = M.Weather(front=2)
    f = M.simulate(M.Config(method="RK4", h=h), 0, w, 4)
    fine = M.horizontal(replace(f.config, h=0.002), 0, f.t, w, 4)[-1][1]
    assert abs(f.error - abs(f.distance - fine)) < 1e-10
    rows.append([h, f.distance, f.error, abs(f.distance - fine)])
save("front", "h_s jarak_m galat_Flight_m beda_RK4_h002_m", rows)
route = M.ROUTES[0]
f = M.simulate(M.Config(), 0, release=2.625)
offset = f.offset(route, 2.625)
rows = []
for seed in (42, 73, 101):
    for n in (64, 256, 1024, 4096):
        prob = M.probability(offset, M.wind_samples(route, f, n, seed))
        rows.append([seed, n, prob, *wilson(prob, n)])
save("peluang", "benih n estimasi bawah95 atas95", rows)
for t, x in zip(M.TIMES, route.positions, strict=True):
    assert route.ship(t) == x
assert route.ship(2) == 36
opt = M.optimal_release(route, f)
assert abs(f.offset(route, opt)) < 1e-9
print("Newton", opt)
pg.quit()

# Grafik opsional. Semua CSV tetap dihasilkan tanpa Matplotlib.
try:
    import matplotlib
except ImportError:
    sys.exit(0)
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


def read(name):
    with (out / (name + ".csv")).open() as f:
        return list(csv.DictReader(f))


fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), layout="constrained")
for ax in axes:
    ax.grid(True, which="major", color="#dae2ea")
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_axisbelow(True)
for method, c in zip(["Euler", "RK4"], ["#b44610", "#006b78"]):
    data = [r for r in read("orde") if r["metode"] == method]
    axes[0].semilogy([float(r["galat_x_m"]) for r in data], "o-", color=c, label=method, lw=2)
axes[0].set(
    xticks=range(5),
    xticklabels=["1/4", "1/8", "1/16", "1/32", "1/64"],
    xlabel="Langkah h (s)",
    ylabel="Galat absolut x (m)",
    title="Posisi peti setelah 1 detik",
)
data = read("energi")
for key, name, c in [
    ("galat_game", "Game terkoreksi", "#b44610"),
    ("galat_trapesium_dua_ujung", "Tanpa sublangkah", "#006b78"),
]:
    axes[1].semilogy([float(r[key]) for r in data], "o-", color=c, label=name, lw=2)
axes[1].set(
    xticks=range(len(data)),
    xticklabels=[r["Hz"] for r in data],
    xlabel="Frekuensi pembaruan (Hz)",
    ylabel="Galat absolut (unit baterai)",
    title="Konsumsi selama 1 detik dengan hembusan",
)
for ax in axes:
    ax.legend(frameon=False)
fig.suptitle(
    "Lintas Selat 15.1   /   Konvergensi numerik", fontsize=16, weight="bold", color="#153450"
)
fig.savefig(out / "konvergensi.png", dpi=160)
