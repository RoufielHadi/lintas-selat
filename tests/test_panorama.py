"""Regresi tampilan dermaga dan transisi pelepasan."""

import unittest
from unittest.mock import patch

from test_voyage import load, pg, start

from lintas import delivery, harbor, horizon, visual
from lintas.runtime import Audio


class PortView(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()

    def test_camera(self):
        for rig in range(3):
            g = start(1)
            g.begin(0)
            g.rig = rig
            load(g)
            while g.x < 54:
                g.update(0.05)
            screen = pg.Surface((640, 360))
            ref = delivery.trace(g, h=0.005)
            with patch.object(visual, "sea", wraps=visual.sea) as sea:
                g.draw(screen)
                before = sea.call_args.args[3]
                g.key(pg.K_SPACE)
                self.assertEqual(g.mode, "drop")
                g.draw(screen)
                self.assertEqual(before, sea.call_args.args[3])
            self.assertEqual(ref, delivery.trace(g, h=0.005, _reuse=g.flight))

    def test_nominal_path(self):
        g = start(3)
        for i in (1, 4, 6, 8, 11, 17, 29):
            g.begin(i)
            for rig in range(3):
                g.rig = rig
                for t in (3.0, 5.0, 7.0):
                    g.elapsed = t
                    g.x = t * g.live.speed
                    q = delivery.trace(g, h=0.005, physical=True)
                    self.assertEqual(
                        delivery.trace(g, h=0.005), delivery.trace(g, h=0.005, _reuse=q)
                    )

    def test_service(self):
        g = start(2)
        g.begin(0)
        g.battery = 25
        a = Audio()
        g.key(pg.K_b)
        frames = set()
        c = pg.Surface((640, 360))
        for _ in range(16):
            g.update(0.1)
            g.draw(c)
            a.sync(g)
            frames.add(pg.image.tobytes(c.subsurface((140, 170, 205, 43)), "RGB"))
        self.assertGreater(len(frames), 10)
        self.assertEqual(g.mode, "dock")
        self.assertEqual(g.battery, g.capacity)

    def test_gaps(self):
        for lane in (0, 3, 6):
            for k, h, alt in (("M", 18, 18), ("K", 14, 14), ("B", 16, 18), ("B", 16, 14)):
                y = harbor.obstacle_y(k, alt, h, lane)
                pivot = 237 - 6 * alt - 3 * lane
                self.assertFalse(harbor.collision(k, h, alt))
                self.assertTrue(y - 8 > pivot + 6 or y + 8 < pivot - 34)

    def test_ports(self):
        c = pg.Surface((640, 360))
        views = set()
        g = start(1)
        for i in range(30):
            g.begin(i)
            g.draw(c)
            horizon.begin(g, i)
            g.draw(c)
            views.add(pg.image.tobytes(c.subsurface((0, 160, 640, 95)), "RGB"))
        self.assertEqual(len(views), 30)
