"""Regresi untuk audit dan operasi Maritime Legends."""

import csv
import unittest

from test_voyage import ROOT, load, pg, shot, start

from lintas import dispatch, express, horizon
from lintas.gameplay import Game
from lintas.runtime import Audio
from lintas.voyage import ENDS, STARTS


class Horizon(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()

    def test_precision(self):
        g = start(1)
        g.begin(0)
        g.contract = 4
        dispatch.configure(g)
        g.plan_h, g.plan_v = 12, 13
        g.step_index = 0
        g.solver = "Euler"
        g.key(pg.K_v)
        shot(g, "pilot12")
        self.assertFalse(g.active[1]["safe"])
        rows = []
        for method, h in [("Euler", 0.2), ("Euler", 0.025), ("RK4", 0.2), ("RK4", 0.05)]:
            r = dispatch.estimate(g, 1, method, h, validate=True)
            rows.append(
                [method, h, r["t"], round(32 * r["predicted"]), round(32 * r["success"]), r["safe"]]
            )
        self.assertEqual([x[3:5] for x in rows], [[31, 9], [27, 25], [27, 27], [27, 27]])
        with (ROOT / "data" / "validasi110.csv").open("w", newline="") as f:
            csv.writer(f).writerows(
                [["metode", "h", "lepas", "model32", "kontak32", "aman"], *rows]
            )

    def test_navigation(self):
        g = start(1)
        for i in STARTS:
            g.cursor = i
            g.key(pg.K_UP)
            g.key(pg.K_DOWN)
            self.assertEqual(g.cursor, i)
        g.begin(0)
        load(g)
        for k in (pg.K_p, pg.K_DOWN, pg.K_RETURN, pg.K_ESCAPE):
            g.key(k)
        self.assertEqual(g.overlay, "pause")
        g.update(1)
        self.assertEqual(g.elapsed, 0)
        g.key(pg.K_p)
        g.update(0.6)
        self.assertGreater(g.sensor_tick, 1)

    def test_course(self):
        g = Game()
        g.interactive = True
        g.course = 5
        express.train(g)
        for k in (pg.K_v, pg.K_i, pg.K_g, pg.K_g, pg.K_RETURN):
            g.key(k)
        g.update(0.01)
        self.assertFalse(g.passed_course)
        g.key(pg.K_ESCAPE)
        g.course = 3
        express.train(g)
        before = (g.rig, g.payout)
        g.mouse(490, 331, True)
        self.assertEqual(before, (g.rig, g.payout))

    def test_async(self):
        g = start(1)
        g.begin(8)
        g.interactive = True
        for k in (pg.K_v, pg.K_o, pg.K_d):
            g.key(k)
        self.assertIsNone(g.forecast_job)
        g.update(0.2)
        g.forecast_job.result(timeout=30)
        g.update(0.02)
        self.assertEqual(g.plan_v, 10)
        g.key(pg.K_r)
        shot(g, "route11")
        g.key(pg.K_o)
        g.forecast_job.result(timeout=30)
        g.update(0.01)
        self.assertTrue(g.no_flat)

    def test_audio(self):
        a = Audio()
        if a.ok:
            self.assertGreaterEqual(a.loops["ocean"].get_length(), 10)
        g = start(1)
        g.key(pg.K_r)
        a.sync(g)

    def pilot(self, g):
        for j in range(1200):
            if g.state != "fly":
                break
            if j % 5 == 0:
                g.mouse(round(horizon.target(g, g.time + 0.7)), 161, True)
                g.key(pg.K_SPACE)
            g.update(0.04)
            if g.site == 4 and j == 84:
                shot(g, "sar12")
        self.assertEqual(g.state, "clear", g.site)

    def test_atlas(self):
        g = start(3)
        g.key(pg.K_w)
        shot(g, "world12")
        g.key(pg.K_f)
        self.assertEqual(g.mode, "world")
        g.key(pg.K_RETURN)
        with (ROOT / "data" / "operasi120.csv").open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["level", "operasi", "waktu_s", "evaluasi", "status"])
            for i in range(30):
                horizon.begin(g, i)
                self.pilot(g)
                w.writerow([i + 1, g.op, g.time, g.ev, g.state])
        self.assertEqual(len(g.rescued), 30)
        g.key(pg.K_RETURN)
        g.stars = {f"1-{i}": 2 for i in ENDS}
        g.key(pg.K_w)
        g.key(pg.K_f)
        for i in range(1, 4):
            self.assertEqual(g.stage, i)
            self.pilot(g)
            if i == 3:
                shot(g, "final12")
            g.key(pg.K_RETURN)
        self.assertIn("final", g.rescued)
        self.assertEqual(g.mode, "board")

    def test_zoom_and_preset(self):
        g = start(1)
        g.cursor = 24
        g.key(pg.K_z)
        self.assertTrue(g.zoom)
        shot(g, "zoom11")
        g.mouse(275, 178, True)
        self.assertFalse(g.zoom)
        g.airframe = 1
        g.owned = 3
        g.begin(12)
        g.interactive = True
        for k in (pg.K_v, pg.K_UP, pg.K_d, pg.K_RETURN):
            g.key(k)
        g.begin(12)
        self.assertEqual((g.live.altitude, g.live.speed), (17, 10))
        g.begin(0)
        self.assertEqual((g.live.altitude, g.live.speed), (16, 9))
