"""Regresi audit 5.0 serta validasi silang pada skenario angin sintetis."""

import csv
import unittest
from copy import deepcopy

from test_voyage import ROOT, fly, load, pg, shot, start

from lintas import career, delivery, dispatch, view


class UpdateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()

    def game(self, i=0):
        g = start(1)
        g.begin(i)
        return g

    def test_return_paths(self):
        g = self.game()
        load(g)
        fly(g)
        cost = g.release_power - 6
        self.assertAlmostEqual(g.battery, cost)
        for key in [pg.K_RETURN, pg.K_ESCAPE, pg.K_m]:
            a = deepcopy(g)
            a.key(key)
            if key == pg.K_ESCAPE:
                a.key(pg.K_RETURN)
            else:
                a.update(5)
            self.assertEqual(a.mode, "dock")
            self.assertAlmostEqual(a.battery, cost - (3 if key == pg.K_m else 0))
            a.begin(0)
            self.assertAlmostEqual(a.battery, cost - (3 if key == pg.K_m else 0))

    def test_no_false_medal(self):
        g = self.game()
        g.step_index = 0
        load(g)
        g.update(1)
        g.key(pg.K_SPACE)
        g.update(6)
        self.assertEqual(g.flight.surface, "Laut")
        self.assertFalse(g.medal)
        self.assertEqual(g.medals, 0)
        g.key(pg.K_x)
        self.assertAlmostEqual(g.battery, g.release_power - 6)

    def test_medical_cancel(self):
        g = self.game()
        g.contract = 2
        dispatch.configure(g)
        while g.rig:
            g.key(pg.K_c)
        g.key(pg.K_v)
        g.key(pg.K_RIGHT)
        g.key(pg.K_ESCAPE)
        self.assertEqual((g.rig, g.contract), (0, 2))

    def test_timeout(self):
        g = self.game()
        load(g)
        g.update(20)
        g.key(pg.K_v)
        self.assertEqual(g.console, "replay")
        self.assertIsNotNone(g.zone_entry)
        shot(g, "analisis51")
        g.key(pg.K_v)
        g.key(pg.K_x)
        self.assertEqual(g.mode, "dock")

    def test_wrong_ship(self):
        g = self.game(3)
        load(g)
        g.key(pg.K_t)
        fly(g)
        g.key(pg.K_v)
        self.assertIsNone(g.adjust)
        self.assertIn(g.ship_name, dispatch.advice(g))
        self.assertFalse(view.accepted(g, g.flight, g.offset))
        shot(g, "kapal51")

    def test_graph(self):
        g = self.game()
        load(g)
        fly(g)
        p = g.flight
        self.assertTrue(view.accepted(g, p, g.offset))
        for k, v in [("lateral", 2), ("surface", "Kabin"), ("energy", delivery.limit(g))]:
            q = deepcopy(p)
            setattr(q, k, v)
            self.assertFalse(view.accepted(g, q, g.offset))
        g.release_power = 0
        self.assertFalse(view.accepted(g, p, g.offset))

    def test_practice(self):
        g = self.game()
        load(g)
        fly(g)
        before = deepcopy(
            (g.checkpoints, g.history, g.stars, g.credits, g.delivered, g.battery, g.medals)
        )
        g.key(pg.K_v)
        g.key(pg.K_DOWN)
        g.update(1)
        self.assertEqual(g.replay_at, 0.5)
        g.key(pg.K_LEFT)
        g.update(2)
        self.assertEqual(g.replay_at, 0.4)
        g.mouse(319, 212, True)
        self.assertAlmostEqual(g.replay_at, g.replay_end / 2)
        g.key(pg.K_l)
        self.assertFalse(g.sandbox.save)
        shot(g, "latihan51")
        g.key(pg.K_SPACE)
        g.update(7)
        self.assertEqual(g.sandbox.mode, "result")
        g.key(pg.K_l)
        self.assertEqual(g.sandbox.mode, "run")
        g.key(pg.K_ESCAPE)
        self.assertEqual(
            before, (g.checkpoints, g.history, g.stars, g.credits, g.delivered, g.battery, g.medals)
        )

    def test_shop(self):
        g = start(1)
        g.key(pg.K_b)
        for i, price in enumerate(career.PRICES):
            g.tab = i
            g.credits = price - 1
            g.key(pg.K_RETURN)
            self.assertNotIn(delivery.UPGRADES[i], g.gear)
            g.credits += 1
            g.key(pg.K_RETURN)
            self.assertEqual(g.credits, 0)

    def test_course(self):
        g = self.game(9)
        for t in (1, 3):
            x, z, v = delivery.station(g, 0, t)
            # Arus mengubah tanda kecepatan, tetapi haluan Jayapura tetap ke kiri.
            self.assertEqual(v > 0, t == 1)
            self.assertEqual(delivery.heading(g, 0, t), -1)
            self.assertEqual(
                delivery.contact_at(g, x - 8 * delivery.heading(g, 0, t), z, t)[1], "Kabin"
            )

    def test_holdout(self):
        groups = [[] for _ in range(5)]
        for i in range(12):
            g = self.game(i)
            for rig in range(3):
                p = dispatch.estimate(g, rig, n=32)
                q = dispatch.estimate(g, rig, n=128, sample_seed=10000 + g.seed_leg)
                self.assertEqual(p["t"], q["t"])
                groups[min(4, int(5 * p["success"]))].append((p["success"], q["success"]))
        with (ROOT / "data" / "kalibrasi51.csv").open("w", newline="") as f:
            out = csv.writer(f)
            out.writerow(["persen_min", "persen_maks", "kasus", "prediksi32", "uji128"])
            for j, items in enumerate(groups):
                out.writerow(
                    [20 * j, 20 * (j + 1), len(items), *[sum(x) / len(x) for x in zip(*items)]]
                )
        self.assertEqual(sum(map(len, groups)), 36)
