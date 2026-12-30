import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import pygame as pg

from lintas import lecture
from lintas.experiment import Experiment, Settings
from lintas.gameplay import Game
from lintas.lab import FIELDS, TABS, Lab


class Lab17(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()

    def test_false_passes(self):
        lab = Lab()
        lab.select(4)
        for wind, r, p in ((0, 3.0, 0), (0, 2.625, 1), (6, 2.875, 0), (6, 2.5, 1)):
            lab.rebuild(Settings(tol=0.25, altitude=10, wind=wind, release=r, samples=128))
            self.assertEqual(lab.e.risk[-1][1], 1 - p)
            self.assertEqual(lab.e.checked[-1][1], p)
            self.assertEqual(lab.e.exact_p, p)
            self.assertEqual(lab.goal()[1], bool(p))
            self.assertAlmostEqual(lab.e.residual, 2.24363414, places=6)

    def test_previous_optimum_and_global_keys(self):
        g = Game()
        g.key(pg.K_l)
        g.key(pg.K_F11)
        g.key(pg.K_s)
        self.assertTrue(g.fullscreen and g.muted)
        g.key(pg.K_5)
        g.key(pg.K_n)
        r = g.lab.e.settings.release
        g.key(pg.K_RIGHT)
        g.key(pg.K_LEFT)
        self.assertEqual(r, g.lab.e.settings.release)

    def test_lecture(self):
        g = Game()
        c = pg.Surface((640, 360))
        g.key(pg.K_l)
        g.key(pg.K_d)
        for page in range(len(TABS)):
            g.lab.select(page)
            for _ in range(4):
                g.key(pg.K_SPACE)
                g.key(pg.K_END)
                rows = lecture.records(g.lab)[1]
                self.assertEqual(len(rows), g.lab.cursor + 1)
                for _ in range(2):
                    g.draw(c)
                    g.key(pg.K_t)
            g.key(pg.K_PLUS)
            self.assertEqual(g.lab.cursor, 0)
        g.key(pg.K_ESCAPE)
        self.assertEqual(g.mode, "lab")
        self.assertFalse(g.lab.teacher)

    def test_roots(self):
        for h in FIELDS["altitude"][1]:
            e = Experiment(Settings(altitude=h, root_tol=1e-6))
            for _, data in e.roots:
                self.assertLessEqual(abs(data[-1][3]), 1e-6)
                self.assertAlmostEqual(data[-1][2], e.reference, places=6)

    def test_order2(self):
        a, b = [Experiment(Settings(h=h)) for h in (0.125, 0.0625)]
        for i in (1, 2):
            self.assertAlmostEqual(a.odes[i][1][-1][3] / b.odes[i][1][-1][3], 4, delta=0.1)
        self.assertEqual(len(a.stages), 16)
        self.assertAlmostEqual(a.stages[0][1], -2)

    def test_quadrature(self):
        for a in (0, 1, 2, 3):
            e = Experiment(Settings(acceleration=a))
            self.assertLess(e.energy[2][2][2], 1e-11)
        b = Experiment(Settings(acceleration=3, panels=8))
        self.assertAlmostEqual(e.energy[2][1][2] / b.energy[2][1][2], 4)

    def test_spline(self):
        for n in FIELDS["nodes"][1]:
            data = Experiment(Settings(nodes=n)).ships[0]
            for i in range(0, 121, 120 // (n - 1)):
                for v in data[i][2:]:
                    self.assertAlmostEqual(v, data[i][1])

    def test_nonconvex(self):
        e = Experiment(Settings(start=1, altitude=24, wind=-6))
        self.assertEqual(e.optim[1][0][2], "Kurva nonkonveks")
        for _, rows, _ in Experiment(Settings()).optim[1]:
            self.assertLess(abs(rows[-1][2]), 1e-6)
            self.assertTrue(all(b[1] <= a[1] for a, b in zip(rows, rows[1:])))

    def test_new_missions(self):
        lab = Lab()
        for page, kwargs in enumerate(
            (dict(root_tol=1e-5), dict(h=0.0625), dict(panels=32), dict(nodes=13), dict(weight=1)),
            5,
        ):
            lab.select(page)
            lab.rebuild(Settings(**kwargs))
            self.assertTrue(lab.goal()[1])

    def test_archive(self):
        with TemporaryDirectory() as folder, patch.object(Path, "home", return_value=Path(folder)):
            lab = Lab()
            lab.key(pg.K_a)
            lab.change(1)
            lab.key(pg.K_b)
            self.assertTrue(lab.comparing)
            self.assertNotEqual(lab.e.settings, lab.baseline.settings)
            lab.key(pg.K_e)
            md = next(Path(folder).rglob("*.md"))
            self.assertIn("Perubahan parameter — h", md.read_text("utf8"))
            (md.parent / "LS17_bad.json").write_text("[]")
            another = Lab()
            another.key(pg.K_b)
            another.key(pg.K_RETURN)
            self.assertEqual(another.e.settings, Settings())
