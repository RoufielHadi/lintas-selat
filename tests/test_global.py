"""Pengujian Global Express."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from test_voyage import load, pg, shot, start

from lintas import express
from lintas import navigation as nav
from lintas.gameplay import Game
from lintas.model import Config, exact_x
from lintas.voyage import CELLS, STARTS, group


class GlobalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()

    def test_maps(self):
        g = start(1)
        for n, i in enumerate(STARTS):
            self.assertEqual(g.cursor, i)
            self.assertTrue(g.unlocked(i))
            for k in group(i):
                self.assertEqual(sum(CELLS[k].colliderect(CELLS[j]) for j in group(i)), 1)
            if n >= 2:
                g.cursor = i + 2
                shot(g, "atlas10_" + str(n))
            g.key(pg.K_TAB)
        self.assertEqual(g.cursor, 0)
        for i in range(18, 30):
            g = start(1)
            g.begin(i)
            load(g)
            g.update(0.6)
            shot(g, "port10_" + str(i + 1))

    def test_company(self):
        with (
            TemporaryDirectory() as tmp,
            patch("lintas.voyage.path", return_value=Path(tmp) / "game.json"),
        ):
            g = Game(save=True)
            g.board(1)
            g.credits = 450
            g.key(pg.K_l)
            self.assertEqual(g.overlay, "company")
            for k in (pg.K_RETURN, pg.K_RETURN, pg.K_DOWN, pg.K_RETURN):
                g.key(k)
            shot(g, "kantor10")
            a = Game(save=True)
            self.assertEqual((a.branches, a.owned, a.credits), (1, 3, 20))

    def test_telemetry(self):
        w, v = nav.telemetry(41, 3, 0.8)
        self.assertAlmostEqual(w, 3, delta=0.3)
        self.assertAlmostEqual(v, 0.8, delta=0.2)
        for t, x in [(4, 0.28), (8, 0), (12, -0.28)]:
            p, f = nav.maneuver(t)
            self.assertAlmostEqual(p, x)
            self.assertAlmostEqual(
                f, (nav.maneuver(t + 1e-5)[0] - nav.maneuver(t - 1e-5)[0]) / 2e-5
            )

    def test_rk45(self):
        for v in [7, 10, 14]:
            x, n = nav.adaptive(v, 2, Config().drag, 2)
            self.assertAlmostEqual(x, exact_x(2, v, 2), 6)
            self.assertEqual(n % 7, 0)

    def test_plan(self):
        g = start(1)
        g.begin(12)
        g.key(pg.K_v)
        shot(g, "pilot10")
        self.assertTrue(nav.conflicts(g, g.plan_h, g.plan_v))
        g.key(pg.K_z)
        self.assertTrue(g.multi)
        g.key(pg.K_o)
        if not g.no_flat:
            self.assertFalse(nav.conflicts(g, g.plan_h, g.plan_v))
        g.key(pg.K_ESCAPE)
        self.assertFalse(g.multi)

    def test_worker(self):
        g = start(1)
        g.begin(29)
        g.interactive = True
        for k in (pg.K_v, pg.K_z, pg.K_g):
            g.key(k)
        g.draw(pg.Surface((640, 360)))
        g.forecast_job.result(timeout=10)
        g.update(0.1)
        self.assertIsNone(g.forecast_job)
        self.assertGreater(g.dp_reference[1], 0)
        shot(g, "lab10")
        g.key(pg.K_g)
        g.key(pg.K_ESCAPE)
        self.assertIsNone(g.forecast_job)

    def test_mouse(self):
        for n in (1, 3, 4):
            g = Game()
            g.key(pg.K_a)
            g.course = n
            express.train(g)
            if n == 3:
                for _ in range(3):
                    if g.rig != 2:
                        g.mouse(70, 330, True)
                g.mouse(230, 330, True)
            else:
                g.mouse(70, 330, True)
                for _ in range(75):
                    g.update(1 / 60)
                self.assertGreaterEqual(g.live.altitude, 18)
            if n != 4:
                self.assertTrue(g.passed_course)
