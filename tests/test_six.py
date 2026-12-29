"""Regresi versi 6, bukti misi khusus dan ketelitian numerik."""

import csv
import unittest
from dataclasses import replace
from datetime import date

from test_voyage import ROOT, fly, load, pg, shot, start

from lintas import delivery, dispatch, ops
from lintas.model import Weather


class Six(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()

    def first(self):
        g = start(1)
        g.begin(0)
        load(g)
        fly(g)
        self.assertTrue(g.hit)
        return g

    def test_return_abort(self):
        g = self.first()
        g.key(pg.K_m)
        g.steer(0, -1)
        g.update(1.8)
        self.assertEqual(g.hp, 85)
        g.key(pg.K_ESCAPE)
        g.key(pg.K_DOWN)
        g.key(pg.K_RETURN)
        g.begin(0)
        self.assertEqual((g.hp, g.leg), (85, 1))
        self.assertAlmostEqual(g.battery, g.release_power - 9)
        self.assertEqual(len(g.unique), 1)

    def test_daily_isolated(self):
        g = self.first()
        old = g.checkpoints.copy()
        g.board(1)
        today = date(2027, 1, 1)
        ops.daily(g, today)
        self.assertTrue(g.locked)
        shot(g, "harian6")
        while g.mode == "dock":
            if g.contract == 2:
                g.rig = 2
            load(g)
            fly(g, 20)
            self.assertTrue(g.hit)
            if g.mode == "result":
                g.key(pg.K_RETURN)
                g.update(1.3)
        self.assertEqual(g.mode, "win")
        self.assertEqual(g.checkpoints, old)
        self.assertEqual(g.daily_best[f"{today.toordinal()}-1"], g.score)
        g.key(pg.K_RETURN)
        self.assertFalse(g.daily)

    def test_survival(self):
        g = start(1)
        g.key(pg.K_e)
        g.key(pg.K_b)
        self.assertEqual(g.kits, 3)
        for _ in range(3):
            g.battery = 30
            g.key(pg.K_b)
            g.update(1.7)
        self.assertEqual(g.kits, 0)
        g.key(pg.K_b)
        self.assertEqual(g.mode, "dock")
        shot(g, "survival6")

    def test_sar(self):
        g = start(1)
        g.begin(4)
        load(g)
        g.key(pg.K_q)
        self.assertFalse(g.scanned)
        g.steer(0, 1)
        while g.x < 9.5 and g.mode == "run":
            g.update(1 / 30)
        g.key(pg.K_q)
        self.assertTrue(g.scanned)
        shot(g, "sar6")
        fly(g)
        self.assertTrue(g.hit)
        self.assertGreaterEqual(g.bonus, 30)

    def test_crash_drone(self):
        g = start(3)
        g.begin(9)
        load(g)
        g.update(3)
        self.assertEqual(g.crash, "D")
        g.update(0.17)
        shot(g, "tabrak6")

    def test_practice_result(self):
        g = self.first()
        g.key(pg.K_v)
        g.key(pg.K_l)
        g.key(pg.K_SPACE)
        g.update(6)
        shot(g, "latih6")
        self.assertEqual(g.leg, 1)
        self.assertEqual(g.sandbox.mode, "result")

    def test_lab(self):
        g = start(1)
        g.begin(0)
        g.key(pg.K_v)
        self.assertFalse(g.forecast[0]["safe"])
        self.assertTrue(g.forecast[1]["safe"])
        cached = g.forecast
        g.key(pg.K_g)
        shot(g, "lab6")
        self.assertEqual(g.console, "cost")
        g.key(pg.K_m)
        self.assertEqual(g.solver, "Euler")
        self.assertLess(g.preview[1][0], 80)
        g.key(pg.K_g)
        g.key(pg.K_UP)
        g.key(pg.K_DOWN)
        g.update(0.2)
        self.assertIs(g.forecast, cached)
        g.key(pg.K_ESCAPE)
        self.assertEqual(g.solver, "RK4")

    def test_solver_cost(self):
        rows = [["metode", "h", "galat_m", "evaluasi", "ambang", "anggaran", "medali"]]
        for solver in ("Euler", "RK4"):
            g = start(1)
            g.begin(0)
            g.solver = solver
            load(g)
            fly(g, 20)
            self.assertTrue(g.hit)
            for i, h in enumerate(dispatch.STEPS):
                rows.append(
                    [solver, h, g.step_errors[i], g.costs[i], g.epsilon, g.budget, i == g.best_step]
                )
        self.assertEqual(rows[1][3] * 4, rows[5][3])
        with (ROOT / "data" / "solver60.csv").open("w", newline="") as f:
            csv.writer(f).writerows(rows)

    def test_trapezoid(self):
        rows = [["massa", "daya_program", "acuan"]]
        for mass in (0.8, 1.2):
            g = start(1)
            g.begin(0)
            load(g)
            g.cfg = g.live = replace(g.cfg, mass=mass)
            g.weather = Weather()
            for _ in range(90):
                g.update(1 / 30)
            exact = 3 * delivery.power(9, mass, 0)
            self.assertAlmostEqual(
                g.spent, 3 * (1.48 + 0.010 * 81 + 0.00032 * 729 + 0.5 * mass), places=10
            )
            rows.append([mass, g.spent, exact])
        with (ROOT / "data" / "trapesium.csv").open("w", newline="") as f:
            csv.writer(f).writerows(rows)

    def test_convoy_derivative(self):
        g = start(3)
        g.begin(11)
        g.contract = 4
        dispatch.configure(g)
        for t in (2, 4, 6, 10):
            for ship in (0, 1):

                def pos(u):
                    return delivery.station(g, ship, u)[0]

                self.assertAlmostEqual(
                    (pos(t + 0.0001) - pos(t - 0.0001)) / 0.0002,
                    delivery.station(g, ship, t)[2],
                    places=5,
                )
        load(g)
        g.steer(0, 1)
        g.update(1)
        g.steer(0, 0)
        g.update(2.3)
        shot(g, "final6")
