"""Tes model, pengendali, dan ekspor bukti dari renderer game."""

import csv
import unittest
from dataclasses import replace
from math import exp, log2
from pathlib import Path
from random import Random

import pygame as pg

from lintas.gameplay import Game
from lintas.model import (
    RADIUS,
    ROUTES,
    TOLS,
    Config,
    G,
    K,
    flight_time,
    height,
    optimal_release,
    probability,
    simulate,
    step,
    wind_samples,
)

OUT = Path(__file__).resolve().parents[1] / "bukti"
R = ROUTES[0]
BASE = Config()
RELEASE = 2.625


def reference(H):
    t = 3.0
    for _ in range(12):
        t -= height(t, H) / (G / K * (exp(-K * t) - 1))
    return t


def table(name, rows):
    with (OUT / "data" / (name + ".csv")).open("w", newline="", encoding="utf8") as f:
        csv.writer(f).writerows(rows)


def frame(game, name):
    c = pg.Surface((640, 360))
    game.draw(c)
    pg.image.save(pg.transform.scale(c, (1280, 720)), str(OUT / "gambar" / (name + ".png")))


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()
        for folder in ("data", "gambar"):
            (OUT / folder).mkdir(parents=True, exist_ok=True)

    def test_biseksi(self):
        for H in range(12, 25):
            ref = reference(H)
            self.assertLess(abs(height(ref, H)), 1e-10)
            for tol in TOLS:
                t, n = flight_time(H, tol)
                self.assertLessEqual(abs(t - ref), 3 / 2**n + 1e-12)
                self.assertLessEqual(3 / 2**n, tol)

    def test_euler_rk4(self):
        for m, x, u in [("Euler", 5, 9), ("RK4", 4.758125, 9.048375)]:
            a, b = step(0, 10, 0, 0.5, m)
            self.assertAlmostEqual(a, x)
            self.assertAlmostEqual(b, u)
            for r in ROUTES:
                q = simulate(replace(BASE, method=m), r.wind)
                self.assertEqual(q.states[-1][0], q.t)
                self.assertEqual(q.point(q.t), (q.distance, 0))
                self.assertLess(q.error, 0.05 if m == "Euler" else 1e-8)

    def test_konvergensi(self):
        rows = [["metode", "h_s", "T_s", "jarak_m", "galat_m", "orde", "evaluasi"]]
        for m, order in [("Euler", 1), ("RK4", 4)]:
            prev = None
            for h in (0.5, 0.25, 0.125, 0.0625):
                q = simulate(replace(BASE, method=m, h=h), 0)
                p = log2(prev / q.error) if prev else None
                if prev:
                    self.assertAlmostEqual(p, order, delta=0.28)
                rows.append([m, h, q.t, q.distance, q.error, p, (len(q.states) - 1) * order])
                prev = q.error
        table("konvergensi", rows)

    def test_interpolasi(self):
        r = ROUTES[1]
        self.assertEqual([r.ship(t) for t in (0, 2, 4, 6, 8, 14)], [45, 43, 41, 38, 35, 29])
        rows = [["waktu_rute_s", "kapal_m", "paket_tetap_m", "selisih_m", "masuk"]]
        for t in (2, 6):
            rows.append([t, r.ship(t), 42, 42 - r.ship(t), abs(42 - r.ship(t)) <= RADIUS])
        table("interpolasi", rows)

    def test_monte_carlo(self):
        rows = [["N", "seed", "masuk", "peluang", "peluang_analitik"]]
        q = simulate(BASE, 0)
        off = q.offset(R, RELEASE)
        a = simulate(BASE, 1).distance - q.distance
        exact = (min(R.gust, (RADIUS - off) / a) - max(-R.gust, (-RADIUS - off) / a)) / (2 * R.gust)
        for n in (64, 256):
            sample = wind_samples(R, q, n)
            rng = Random(42)
            direct = [simulate(BASE, rng.uniform(-2, 2)).offset(R, RELEASE) for _ in range(n)]
            p = probability(off, sample)
            self.assertEqual(p, sum(abs(d) <= RADIUS for d in direct) / n)
            self.assertLess(abs(p - exact), 0.08)
            rows.append([n, 42, int(p * n), p, exact])
        table("risiko", rows)

    def test_newton(self):
        rows = [
            [
                "rute",
                "H_m",
                "T_s",
                "lepas_optimal_s",
                "selisih_optimal_m",
                "selisih_jika_lepas_2_625_s",
            ]
        ]
        for r in ROUTES:
            for H in (12, 16, 20, 24):
                q = simulate(replace(BASE, altitude=H), r.wind)
                s = optimal_release(r, q)
                self.assertTrue(0 <= s <= 8)
                self.assertAlmostEqual(q.offset(r, s), 0)
                rows.append([r.name, H, q.t, s, q.offset(r, s), q.offset(r, RELEASE)])
        table("optimasi", rows)

    def test_menu(self):
        g = Game()
        g.update(1)
        frame(g, "menu")
        for i, key in [(1, "help"), (2, "about")]:
            g.mouse(75, 203 + 31 * i, True)
            self.assertEqual(g.mode, key)
            frame(g, key)
            g.key(pg.K_ESCAPE)
        g.key(pg.K_DOWN)
        g.key(pg.K_RETURN)
        self.assertFalse(g.running)

    def test_eksperimen(self):
        rows = [
            [
                "kasus",
                "metode",
                "tol_s",
                "h_s",
                "lepas_s",
                "T_s",
                "T_Newton_s",
                "iterasi",
                "langkah",
                "paket_m",
                "kapal_m",
                "selisih_m",
                "galat_integrasi_m",
                "status",
            ]
        ]
        for name, keys, hit in [
            ("acuan", [], True),
            ("biseksi", [pg.K_b], False),
            ("euler", [pg.K_e], False),
            ("rk4", [pg.K_e, pg.K_m], True),
        ]:
            g = Game()
            g.start()
            for k in keys:
                g.key(k)
            g.key(pg.K_RETURN)
            g.update(RELEASE)
            if not keys:
                frame(g, "bidik")
            g.key(pg.K_SPACE)
            g.update(1.25)
            if not keys:
                frame(g, "lintasan")
            g.update(5)
            self.assertEqual(g.hit, hit)
            frame(g, name)
            q = g.flight
            rows.append(
                [
                    name,
                    g.cfg.method,
                    g.cfg.tol,
                    g.cfg.h,
                    g.release,
                    q.t,
                    reference(16),
                    q.splits,
                    len(q.states) - 1,
                    10 * RELEASE + q.distance,
                    R.ship(g.elapsed),
                    g.offset,
                    q.error,
                    "masuk" if hit else "meleset",
                ]
            )
            if name == "rk4":
                g.key(pg.K_TAB)
                self.assertTrue(g.compare)
                frame(g, "banding")
        table("hasil", rows)

    def test_menang(self):
        for method in ("Euler", "RK4"):
            g = Game()
            g.key(pg.K_RETURN)
            if method == "RK4":
                g.key(pg.K_m)
            for i in range(3):
                g.key(pg.K_RETURN)
                while g.elapsed < g.best:
                    g.update(1 / 60)
                g.key(pg.K_SPACE)
                for _ in range(125):
                    g.update(1 / 60)
                self.assertTrue(g.hit)
                if i < 2:
                    g.key(pg.K_RETURN)
            self.assertEqual((g.mode, g.left), ("win", 5))
            if method == "Euler":
                frame(g, "menang")

    def test_angin_jeda(self):
        g = Game()
        g.start()
        for k in [pg.K_g, pg.K_UP, pg.K_LEFT, pg.K_RETURN, pg.K_p]:
            g.key(k)
        g.update(3)
        self.assertEqual(g.elapsed, 0)
        g.key(pg.K_p)
        g.update(2)
        g.key(pg.K_SPACE)
        self.assertNotEqual(g.flight.wind, 0)
        self.assertEqual((g.cfg.speed, g.cfg.altitude), (9, 17))
        g.key(pg.K_SPACE)
        self.assertEqual(g.left, 7)

    def test_kehabisan_paket(self):
        g = Game()
        g.start()
        for i in range(8):
            g.key(pg.K_RETURN)
            g.update(9)
            if i < 7:
                g.key(pg.K_RETURN)
        self.assertEqual((g.mode, g.left), ("lose", 0))
        g.key(pg.K_r)
        self.assertEqual((g.mode, g.left), ("ready", 8))

    def test_demo(self):
        g = Game()
        g.start()
        g.key(pg.K_d)
        for _ in range(300):
            g.update(1 / 60)
        self.assertEqual((g.release, g.left, g.hit), (2.625, 7, True))

    def test_batas(self):
        for call in [
            lambda: flight_time(0, 0.1),
            lambda: flight_time(16, 0),
            lambda: R.ship(15),
            lambda: step(0, 10, 0, 0.1, "salah"),
        ]:
            with self.assertRaises(ValueError):
                call()
