"""Validasi fisika baru, progres dan UI."""

import csv
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import pygame as pg
from test_voyage import ROOT, fly, load, shot, start

from lintas.delivery import canopy, fit_drag, trace
from lintas.gameplay import Game
from lintas.model import contact


class DeliveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()

    def test_trajectory(self):
        g = start(1)
        g.begin(0)
        load(g)
        g.update(3)
        q = trace(g, h=0.005)
        a = contact(g.live, g.wind, g.weather, g.elapsed, g.x)
        if g.rig == 1:
            self.assertGreater(q.t, a.t)
        g.rig = 0
        b = trace(g, h=0.005)
        self.assertAlmostEqual(a.t, b.t, places=4)
        self.assertAlmostEqual(a.distance, b.distance, places=4)
        self.assertEqual([canopy(t) for t in (0, 0.32, 0.9)], [0, 0, 1])
        rows = [["metode", "T_s", "jarak_m", "energi_J", "massa_kg"]]
        from lintas.delivery import METHODS

        for g.rig, method in enumerate(METHODS):
            q = trace(g, h=0.005)
            rows.append([method, q.t, q.distance, q.energy, g.live.mass])
        self.assertGreater(rows[1][3], rows[2][3])
        self.assertGreater(rows[2][3], rows[3][3])
        with (ROOT / "data" / "metode4.csv").open("w", newline="") as f:
            csv.writer(f).writerows(rows)

    def test_regresi(self):
        from lintas.model import Config, simulate

        rows = [["h", "k_fit", "k_input", "galat"]]
        for h in (0.5, 0.02):
            a = simulate(Config(h=h), 0)
            k = fit_drag([r[0] for r in a.states], [r[2] for r in a.states])
            rows.append([h, k, 0.2, abs(k - 0.2)])
        self.assertLess(rows[2][-1], rows[1][-1])
        with (ROOT / "data" / "regresi.csv").open("w", newline="") as f:
            csv.writer(f).writerows(rows)

    def test_baterai(self):
        rows = [["massa_kg", "waktu_s", "daya_terpakai"]]
        from dataclasses import replace

        for mass in (0.8, 1.2):
            g = start(1)
            g.begin(0)
            load(g)
            g.cfg = g.live = replace(g.cfg, mass=mass)
            for _ in range(90):
                g.update(1 / 30)
            rows.append([mass, g.elapsed, g.spent])
        self.assertAlmostEqual(rows[2][-1] - rows[1][-1], 0.6)
        with (ROOT / "data" / "daya.csv").open("w", newline="") as f:
            csv.writer(f).writerows(rows)

    def test_animasi(self):
        for mode in range(3):
            g = start(1)
            g.begin(0)
            g.rig = mode
            load(g)
            g.update(3)
            g.key(pg.K_SPACE)
            g.update(0.96)
            shot(g, "alat" + str(mode))
            g.key(pg.K_TAB)
            shot(g, "grafik" + str(mode))
            g.key(pg.K_TAB)
            g.update(7)
            self.assertEqual(g.fx, 0)
            self.assertEqual(g.flight.surface, "Laut")
            g.update(0.2)
            shot(g, "percikan" + str(mode))
        g = start(1)
        g.begin(2)
        load(g)
        g.update(3)
        g.update(0.34)
        self.assertTrue(g.crash)
        shot(g, "jatuh")

    def test_progress(self):
        with (
            TemporaryDirectory() as tmp,
            patch("lintas.voyage.path", return_value=Path(tmp) / "campaign.json"),
        ):
            g = Game(save=True)
            g.board(1)
            g.begin(0)
            load(g)
            fly(g)
            self.assertTrue(g.hit)
            g.update(0.45)
            shot(g, "kontak4")
            g.key(pg.K_m)
            g.update(1.1)
            shot(g, "pulang4")
            g.steer(0, 0)
            g.update(1)
            g.steer(0, -1)
            g.update(2.5)
            other = Game(save=True)
            other.board(1)
            other.begin(0)
            self.assertEqual(other.leg, 1)
            other.key(pg.K_r)
            other.key(pg.K_DOWN)
            other.key(pg.K_RETURN)
            self.assertEqual(other.leg, 0)

    def test_bengkel(self):
        g = start(2)
        g.credits = 152
        g.key(pg.K_b)
        shot(g, "bengkel")
        g.key(pg.K_RETURN)
        self.assertIn("Baterai", g.gear)
        self.assertEqual(g.credits, 2)
        g.key(pg.K_ESCAPE)
        g.key(pg.K_e)
        self.assertTrue(g.endless)
        self.assertEqual(g.capacity, 125)
        g.key(pg.K_p)
        shot(g, "jeda")
        g.key(pg.K_p)
        g.key(pg.K_ESCAPE)
        g.key(pg.K_DOWN)
        g.key(pg.K_RETURN)
        self.assertEqual(g.mode, "board")

    def test_target(self):
        g = start(1)
        g.begin(3)
        load(g)
        g.key(pg.K_t)
        fly(g)
        self.assertFalse(g.hit)
        self.assertEqual(g.reason, "Salah kapal")

    def test_seed(self):
        # Gerak pilot sebelum gerbang tidak bergantung pada seed.
        # Periksa seluruh posisi terhadap lintasan vertikal yang sama.
        from random import Random

        from lintas.voyage import collision

        cache = {}
        total = 0
        for d in (1, 2, 3):
            for i in range(12):
                g = start(d)
                g.begin(i)
                for leg in range(g.mission.total):
                    g.leg = leg
                    g.dock()
                    key = (d, g.hazards)
                    if key not in cache:
                        frames = []
                        g.launch()
                        while g.x < g.gate:
                            j = int(g.x >= 21)
                            goal = 12.7 if g.hazards[j] == "K" else 19.3
                            g.steer(
                                0,
                                int(g.live.altitude < goal - 0.35)
                                - int(g.live.altitude > goal + 0.35),
                            )
                            g.update(1 / 30)
                            self.assertEqual(g.mode, "run")
                            for idx, kind in enumerate(g.hazards):
                                u, h = g.hazard(idx)
                                if collision(kind, h, g.live.altitude):
                                    frames.append((idx, u - g.shift[idx] - g.x))
                        cache[key] = frames
                    for seed in range(1, 100):
                        rng = Random(seed + 100 * i + 31 * leg + d)
                        shifts = [rng.uniform(-0.65, 0.65) for _ in g.hazards]
                        self.assertTrue(
                            all(abs(delta + shifts[j]) >= 1.5 for j, delta in cache[key]),
                            (d, i, leg, seed),
                        )
                        total += 1
        self.assertEqual(total, 11583)

    def test_hambatan_terukur(self):
        # Serway & Jewett, edisi 6, tabel 6.2. Regresi gaya melalui titik asal.
        speeds = (1.01, 1.40, 1.63, 2.00, 2.25, 2.40, 2.57, 2.80, 3.05, 3.22)
        forces = (0.016, 0.032, 0.048, 0.064, 0.080, 0.097, 0.113, 0.129, 0.145, 0.161)
        rows = [["pangkat", "koefisien", "MAE_uji_N"]]
        for n in (1, 2):
            coef = sum(f * v**n for f, v in zip(forces[:7], speeds[:7])) / sum(
                v ** (2 * n) for v in speeds[:7]
            )
            mae = sum(abs(f - coef * v**n) for f, v in zip(forces[7:], speeds[7:])) / 3
            rows.append([n, coef, mae])
        self.assertLess(rows[2][-1], rows[1][-1])
        with (ROOT / "data" / "hambatan.csv").open("w", newline="") as f:
            csv.writer(f).writerows(rows)

    def test_auto_kampanye(self):
        g = start(1)
        g.begin(0)
        g.pilot_auto = True
        load(g)
        for _ in range(450):
            g.update(1 / 20)
            if g.mode == "result":
                break
        self.assertTrue(g.hit)
        g.key(pg.K_f)
        shot(g, "statistik4")
        g.key(pg.K_RETURN)
        g.update(1.3)
        g.battery = 5
        g.key(pg.K_RETURN)
        self.assertEqual(g.mode, "dock")
        g.key(pg.K_b)
        g.update(2)
        self.assertEqual(g.battery, 100)
