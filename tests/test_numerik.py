import unittest
from math import exp, sin

from test_voyage import load, pg, start

from lintas import delivery as D
from lintas import model as M


class NumericalRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()

    def level(self):
        g = start(1)
        g.begin(0)
        load(g)
        g.weather = M.Weather()
        g.rig = 0
        g.elapsed = 0
        return g

    def test_roof_and_clearance(self):
        g = self.level()
        t = 1.7463296443668053
        for h in (0.005, 0.0025, 0.00125):
            for delta, expected in ((-0.005, "Kabin"), (0.005, "Dek")):
                g.x = 63 + 0.4 * t - 5.82 + delta - 36 * (1 - exp(-0.25 * t))
                q = D.trace(g, h=h, physical=True)
                self.assertEqual(q.surface, expected)
                self.assertAlmostEqual(q.t, t if delta < 0 else 1.95286921946, places=6)

    def test_container_side(self):
        g = self.level()
        t = M.flight_time(15.2, 1e-12, g.live)[0]
        g.x = 63 + 0.4 * t + 6.12 - 36 * (1 - exp(-0.25 * t))
        q = D.trace(g, h=0.005, physical=True)
        self.assertEqual(q.surface, "Kontainer")
        self.assertAlmostEqual(q.t, t, places=6)

    def test_variable_wind_reference(self):
        for front in (0, 2):
            for swing in (0, 2):
                f = M.simulate(
                    M.Config(method="RK4", h=0.05), 0, M.Weather(front=front, swing=swing), 4
                )
                self.assertLess(f.error, 1e-6)

    def test_power_quadrature(self):
        for hz in (20, 120, 240):
            g = self.level()
            g.predict_campaign = lambda: None
            g.wind = -4
            g.weather = M.Weather(swing=2)
            for i in range(hz):
                g.elapsed = (i + 1) / hz
                g.pilot(1 / hz)
            n = max(hz, 120)
            values = [D.power(9, 0.8, -4 + 2 * sin(2.4 * i / n)) for i in range(n + 1)]
            total = (sum(values) - (values[0] + values[-1]) / 2) / n
            self.assertAlmostEqual(g.spent, total, places=10)
