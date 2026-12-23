"""Tes model, pengendali, dan ekspor bukti dari renderer game."""

import csv
import unittest
from dataclasses import replace
from math import exp, log2
from pathlib import Path
from random import Random

import pygame as pg

from lintas.gameplay import Game
from lintas.menus import BACK, MAIN_RECTS, MODE_RECTS, PHOTO, SOUND, portrait
from lintas.model import (
    RADIUS,
    ROUTES,
    TOLS,
    Config,
    G,
    K,
    Weather,
    contact,
    flight_time,
    height,
    optimal_release,
    probability,
    simulate,
    step,
    wind_samples,
)
from lintas.runtime import Audio, record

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
    if name == "about" and PHOTO.is_file():
        name = "profil-lokal"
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
            g.mouse(*MAIN_RECTS[i].center, True)
            self.assertEqual(g.mode, key)
            frame(g, key)
            g.mouse(145, 151, True)
            self.assertEqual(g.mode, key)
            if key == "about" and PHOTO.is_file():
                self.assertEqual(portrait().get_size(), (108, 135))
            g.mouse(*BACK.center, True)
            self.assertEqual(g.mode, "menu")
        g.mouse(*SOUND.center, True)
        self.assertTrue(g.muted)
        g.mouse(*MAIN_RECTS[0].center, True)
        self.assertEqual(g.mode, "select")
        g.mouse(130, MODE_RECTS[1].bottom + 1, True)
        self.assertEqual(g.mode, "select")
        g.mouse(*BACK.center, True)
        g.mouse(*MAIN_RECTS[2].center, False)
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
                "prediksi",
                "T_kontak",
                "selisih_kontak_m",
                "hasil",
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
            self.assertTrue(g.hit)
            self.assertEqual(abs(g.prediction.offset(R, RELEASE)) <= RADIUS, hit)
            frame(g, name)
            q = g.prediction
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
                    R.ship(RELEASE + q.t),
                    q.offset(R, RELEASE),
                    q.error,
                    "masuk" if hit else "meleset",
                    g.flight.t,
                    g.offset,
                    "masuk" if g.hit else "meleset",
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

    def test_kontak_presisi(self):
        # Regresi 6.552 kombinasi seluruh menu simulasi awal.
        from itertools import product

        from lintas.model import STEPS

        misses = {}
        failed = [["rute", "V", "H", "metode", "h", "tol", "selisih_m"]]
        for r, v, H, m, h, tol in product(
            ROUTES, range(8, 15), range(12, 25), ["Euler", "RK4"], STEPS, TOLS
        ):
            cfg = Config(v, H, m, h, tol)
            pred = simulate(cfg, r.wind)
            s = optimal_release(r, pred)
            actual = contact(cfg, r.wind, release=s)
            self.assertLess(abs(height(actual.t, H)), 1e-6)
            corrected = optimal_release(r, actual)
            self.assertLess(abs(actual.offset(r, corrected)), 1e-7)
            self.assertLess(abs(actual.point(actual.t - 1e-6)[1]), 0.00005)
            self.assertLess(actual.error, 1e-8)

            if abs(actual.offset(r, s)) > RADIUS:
                misses[tol] = misses.get(tol, 0) + 1
                failed.append([r.name, v, H, m, h, tol, actual.offset(r, s)])
        self.assertEqual(misses, {0.25: 268, 0.001: 1, 1e-05: 1})
        table("prediksi_meleset", failed)

    def test_gelombang_parasut_drag(self):
        rows = [["kuadratik", "parasut", "T_s", "jarak_m", "selisih_m"]]
        for quad in (False, True):
            for chute in (False, True):
                cfg = replace(BASE, quadratic=quad, chute=chute)
                q = contact(cfg, 0, release=RELEASE)
                self.assertLess(q.error, 1e-7)
                rows.append([quad, chute, q.t, q.distance, q.offset(R, RELEASE)])
                for climb in (-3, 0, 3):
                    weather = Weather(0.95, 1, 3)
                    cfg2 = replace(cfg, climb=climb)
                    a = contact(cfg2, -3, weather, 2)
                    self.assertAlmostEqual(height(a.t, 16, cfg2), weather.deck(a.t + 2), places=6)
                    self.assertLess(a.error, 1e-6)
        table("fisika", rows)

    def test_adventure(self):
        for i, budget in enumerate((8, 6, 4), 1):
            g = Game()
            g.key(pg.K_RETURN)
            frame(g, "pilih")
            g.mouse(*MODE_RECTS[i].center, False)
            g.key(pg.K_k)
            self.assertEqual((g.choice, g.left), (i, budget))
            g.key(pg.K_c)
            g.key(pg.K_q)
            g.key(pg.K_RETURN)
            g.steer(1, 1)
            g.update(0.5)
            self.assertGreater(g.live.speed, 10)
            self.assertGreater(g.live.altitude, 16)
            energy = g.battery
            g.key(pg.K_p)
            g.update(1)
            self.assertEqual(g.battery, energy)
            g.key(pg.K_p)
            g.steer(-1, 0)
            g.update(0.5)
            self.assertAlmostEqual(g.live.speed, 10)
            g.steer(0, 0)
            g.update(1.6)
            g.key(pg.K_SPACE)
            g.update(1.3)
            # Pastikan HUD berfungsi saat simulasi berjalan.
            g.draw(pg.Surface((640, 360)))
            g.update(5)
            self.assertIn(g.mode, ("result", "lose"))
        g.start(3, seed=19)
        g.key(pg.K_h)
        self.assertFalse(g.guide)
        g.battery = 0.01
        g.key(pg.K_RETURN)
        g.update(0.1)
        self.assertEqual(g.mode, "lose")

    def test_skenario_terulang(self):
        g = Game()
        for choice in (1, 2, 3):
            g.start(choice, seed=19)
            g.key(pg.K_c)
            g.key(pg.K_RETURN)
            g.update(2)
            g.key(pg.K_SPACE)
            g.update(1.3)
            frame(g, "adventure" + str(choice))
            first = g.flight.distance
            g.start(choice, seed=19)
            g.key(pg.K_c)
            g.key(pg.K_RETURN)
            g.update(2)
            g.key(pg.K_SPACE)
            self.assertEqual(first, g.flight.distance)

    def test_auto(self):
        rows = [["metode", "h_s", "lepas_s", "selisih_m", "skor"]]
        for method in ("Euler", "RK4"):
            g = Game()
            g.start()
            g.key(pg.K_e)
            if method == "RK4":
                g.key(pg.K_m)
            g.key(pg.K_a)
            g.update(7)
            self.assertEqual(g.mode, "result")
            self.assertAlmostEqual(g.release, g.estimated)
            rows.append([method, g.cfg.h, g.release, g.offset, g.score])
            g.key(pg.K_TAB)
            frame(g, "auto" + method)
        self.assertGreater(rows[2][-1], rows[1][-1])
        table("auto", rows)

    def test_profil_uav(self):
        g = Game()
        g.start()
        g.key(pg.K_v)
        self.assertTrue(g.cfg.field and g.cfg.chute)
        self.assertLess(contact(replace(g.cfg, altitude=24), 0).t, 6)
        t, _ = flight_time(47, 1e-9, g.cfg)
        self.assertAlmostEqual(height(t, 47, g.cfg), 0, places=7)
        self.assertLess(abs(t - 11), 0.5)
        table(
            "uav",
            [
                [
                    "H_m",
                    "desain_m_s",
                    "c_y",
                    "T_model",
                    "T_ukur",
                    "v_rerata_model",
                    "v_ukur",
                    "galat_T_persen",
                ],
                [47, 4.5, g.cfg.vertical_drag, t, 11, 47 / t, 4.27, 100 * abs(t - 11) / 11],
            ],
        )
        g.key(pg.K_c)
        self.assertFalse(g.cfg.field or g.cfg.chute)

    def test_kampanye(self):
        rows = [["wilayah", "mode", "seed", "rute", "lepas_s", "selisih_m", "skor_total", "daya"]]
        for region in range(2):
            for mode in (1, 2, 3):
                for seed in (19, 42, 2026):
                    g = Game()
                    g.start(mode, seed=seed)
                    if region:
                        g.key(pg.K_l)
                    for level in range(3):
                        self.assertEqual(g.route.name, ROUTES[region * 3 + level].name)
                        g.key(pg.K_RETURN)
                        # Pilot uji memakai prakiraan RK4 setiap 1/30 s.
                        while g.mode == "run":
                            g.update(1 / 30)
                            pred = simulate(
                                replace(g.live, method="RK4", h=0.1),
                                g.wind,
                                g.weather,
                                g.elapsed,
                                g.x,
                            )
                            if pred.offset(g.route, g.elapsed) >= -0.15:
                                break
                        self.assertEqual(g.mode, "run")
                        g.key(pg.K_SPACE)
                        if region and mode == 3 and seed == 19:
                            g.update(0.65)
                            frame(g, "selatan" + str(level + 1))
                        g.update(6)
                        self.assertTrue(g.hit)
                        rows.append(
                            [
                                region,
                                mode,
                                seed,
                                g.route.name,
                                g.release,
                                g.offset,
                                g.score,
                                g.battery,
                            ]
                        )
                        if level < 2:
                            g.key(pg.K_RETURN)
                    self.assertEqual(g.mode, "win")
        table("kampanye", rows)

    def test_sudut_dek(self):
        w = Weather(0.95, 0.4)
        p, r = w.attitude(2)
        from math import sin

        self.assertAlmostEqual(w.deck(2), 0.95 * sin(4.2) + 1.5 * sin(p) + 0.8 * sin(r))
        self.assertNotEqual(contact(BASE, 0, w).t, contact(BASE, 0).t)

    def test_audio(self):
        g = Game()
        audio = Audio()
        audio.sync(g)
        g.key(pg.K_s)
        self.assertTrue(g.muted)
        g.start()
        audio.sync(g)
        if audio.ok:
            self.assertEqual(audio.bg.get_volume(), 0)
            self.assertGreater(audio.motor.get_length(), 0.9)

    def test_rekor(self):
        from uuid import uuid4

        path = OUT / "data" / (uuid4().hex + ".tmp")
        try:
            self.assertEqual(record("Hard", 90, path), (90, True))
            self.assertEqual(record("Hard", 40, path), (90, True))
            self.assertEqual(record("Normal", 14, path), (14, True))
        finally:
            path.unlink(missing_ok=True)
