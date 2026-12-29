import unittest

from test_voyage import load, pg, shot, start

from lintas import navigation, ports


class Ports(unittest.TestCase):
    def setUp(self):
        pg.init()
        self.g = start(1)
        self.g.begin(0)

    def test_service(self):
        g = self.g
        g.key(pg.K_n)
        self.assertEqual(g.charter, 1)
        shot(g, "prioritas13")
        g.battery = 25
        g.rotors[0] = 60
        g.key(pg.K_g)
        g.update(0.4)
        shot(g, "servis13")
        g.update(0.5)
        self.assertAlmostEqual(g.battery, 0.8 * g.capacity)
        self.assertEqual(g.rotors[0], 60)
        g.key(pg.K_b)
        g.update(1.7)
        self.assertEqual(min(g.rotors), 100)

    def test_crossing(self):
        self.assertEqual(ports.crossing("M", -3, -0.5, 3, -0.5), 0.25)
        self.assertIsNone(ports.crossing("B", -3, 1.9, 3, 1.9))
        self.assertIsNone(ports.crossing("K", -3, -1, 3, -1))

    def test_async(self):
        g = self.g
        g.rig = 2
        load(g)
        g.update(6)
        g.interactive = True
        g.key(pg.K_SPACE)
        future = g.drop_job
        g.key(pg.K_SPACE)
        self.assertIs(g.drop_job, future)
        future.result(timeout=30)
        g.update(0.01)
        self.assertEqual(g.mode, "drop")
        self.assertIsNone(g.drop_job)

    def test_radio(self):
        g = self.g
        load(g)
        g.key(pg.K_h)
        self.assertFalse(g.osd)
        g.battery = 20
        self.assertIn("Daya", ports.radio(g))

    def test_heat(self):
        g = self.g
        g.temperature = 27 - 2 * g.sky
        t = g.temperature
        ports.thermal_step(g, 4, 0.1)
        self.assertAlmostEqual(g.temperature, t + 0.332 * (1 - 0.075 * 0.05))
        self.assertEqual(ports.squall(8, 2), 0)

    def test_weighted(self):
        a = dict(success=1.0, span=(0, 0.5), draw=30, t=4, duration=2)
        b = dict(a, success=5 / 32, draw=20)
        self.assertEqual(navigation.pick({1: a, 2: b}, 3), 1)
        self.assertEqual(navigation.pick({1: a, 2: b}, 1), 2)
