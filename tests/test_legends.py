"""Uji manual terprogram, tanpa akses ke pengendali internal."""

import csv
import unittest
from math import hypot

from test_voyage import ROOT, pg, shot, start

from lintas import delivery, horizon, navigation


class Legends(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()

    def test_no_space_skip(self):
        for d in (2, 3):
            g = start(d)
            for i in range(30):
                horizon.begin(g, i)
                for _ in range(110):
                    if g.state != "fly":
                        break
                    g.key(pg.K_SPACE)
                    for j in range(10):
                        g.update(0.04)
                self.assertEqual(g.state, "timeout")

    def test_access(self):
        g = start(3)
        g.pilot_auto = True
        g.interactive = True
        g.key(pg.K_r)
        g.update(2)
        self.assertEqual(g.time, 0)
        shot(g, "brief12")
        g.key(pg.K_RETURN)
        g.key(pg.K_SPACE)
        for _ in range(500):
            g.update(0.04)
        self.assertEqual(g.state, "clear")

    def test_landing_abort(self):
        g = start(3)
        horizon.begin(g, 2)
        g.rx, g.rv = horizon.vessel(g, 0, 0)
        g.armed = True
        g.hold = 0.99
        g.drop_speed = 0.8
        g.update(0.04)
        self.assertGreater(g.bounce, 0)
        g.key(pg.K_x)
        self.assertFalse(g.armed)
        self.assertLess(g.hold, 1)

    def test_console(self):
        g = start(2)
        g.key(pg.K_l)
        g.key(pg.K_DOWN)
        shot(g, "armada12")
        g.key(pg.K_ESCAPE)
        g.begin(0)
        g.key(pg.K_v)
        g.key(pg.K_F3)
        shot(g, "large12")
        self.assertTrue(g.large_plan)

    def test_gps(self):
        rows = []
        g = start(1)
        for i in range(30):
            g.begin(i)
            g.target = g.order_ship
            g.instruments = True
            for j in range(10):
                g.elapsed = (j + 1) / 5
                g.x = g.elapsed * g.live.speed
                navigation.sense(g)
            ref = delivery.station(g, g.target, g.elapsed)[2]
            row = [i + 1]
            for v in (g.raw_v, g.sensor_v):
                wait, _ = navigation.sensor_plan(g, v)
                from copy import copy

                a = copy(g)
                a.elapsed += wait
                a.x += a.live.speed * wait
                a.lane_z = 6 * a.target
                q = delivery.trace(a, "RK4", 0.005, True)
                row.extend([abs(v - ref), wait, hypot(q.offset(a.route, a.elapsed), q.lateral)])
            rows.append(row)
        with (ROOT / "data" / "sensor120.csv").open("w", newline="") as f:
            csv.writer(f).writerows(
                [
                    [
                        "level",
                        "gps_error",
                        "gps_wait",
                        "gps_radial",
                        "kf_error",
                        "kf_wait",
                        "kf_radial",
                    ],
                    *rows,
                ]
            )
        self.assertEqual(len(rows), 30)
