import csv
import unittest
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import pygame as pg

from lintas.experiment import Experiment, Settings
from lintas.gameplay import Game
from lintas.lab import BACK, EXPORT, FIELDS, ROWS, TABS, Lab, tab_rect
from lintas.menus import SHORTCUTS
from lintas.model import height


class LabTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()

    def test_menu_and_controls(self):
        g = Game()
        g.mouse(*SHORTCUTS[-1][0].center, True)
        self.assertEqual(g.mode, "lab")
        screen = pg.Surface((640, 360))
        for i in range(len(TABS)):
            g.mouse(*tab_rect(i).center, True)
            self.assertEqual(g.lab.page, i)
            g.update(0.4)
            g.draw(screen)
            for j, field in enumerate(ROWS[i]):
                self.assertEqual(g.lab.row, j)
                before = getattr(g.lab.e.settings, field)
                g.mouse(151, 85 + 38 * j, True)
                self.assertNotEqual(before, getattr(g.lab.e.settings, field))
                g.key(pg.K_LEFT)
                self.assertEqual(before, getattr(g.lab.e.settings, field))
                g.key(pg.K_DOWN)
        g.mouse(*BACK.center, True)
        self.assertEqual(g.mode, "menu")
        g.key(pg.K_l)
        g.key(pg.K_ESCAPE)
        self.assertEqual(g.mode, "menu")
        g.key(pg.K_RETURN)
        self.assertEqual(g.mode, "select")

    def test_bisection(self):
        for h in FIELDS["altitude"][1]:
            for tol in FIELDS["tol"][1]:
                e = Experiment(Settings(altitude=h, tol=tol))
                self.assertLessEqual(abs(e.time - e.reference), tol + 1e-12)
                self.assertEqual(len(e.history), e.paths[0].splits)
                for j, (a, b, mid, f) in enumerate(e.history):
                    self.assertAlmostEqual(b - a, 6 / 2**j)
                    self.assertLessEqual(a, e.reference)
                    self.assertGreaterEqual(b, e.reference)
                    self.assertEqual(f, height(mid, h, e.cfg))

    def test_replay(self):
        lab = Lab()
        lab.select(1)
        lab.key(pg.K_PERIOD)
        lab.update(2)
        self.assertEqual(lab.iteration, 1)
        lab.key(pg.K_COMMA)
        self.assertEqual(lab.iteration, 0)
        lab.key(pg.K_SPACE)
        lab.update(90)
        self.assertEqual(lab.iteration, len(lab.e.history) - 1)
        lab.key(pg.K_SPACE)
        self.assertEqual(lab.iteration, 0)

    def test_order_and_cost(self):
        for w in FIELDS["wind"][1]:
            e = Experiment(Settings(wind=w))
            for i, p in ((5, 1), (11, 4)):
                self.assertAlmostEqual(e.series[i][3], p, delta=0.04)
            self.assertEqual(e.series[2][-1], e.series[6][-1])
            self.assertGreater(e.series[2][2], e.series[6][2])
        self.assertGreater(abs(e.metrics[0][2]), e.metrics[1][2])

    def test_adaptive(self):
        e = Experiment(Settings())
        self.assertGreater(e.stability[0][1], 1)
        self.assertLess(e.stability[1][1], 1)
        self.assertTrue(any(not ok for *_, ok in e.attempts))
        for k in FIELDS["drag"][1]:
            for tol in (1e-2, 1e-8):
                e = Experiment(Settings(drag=k, adaptive_tol=tol))
                self.assertEqual(e.adaptive[-1], 7 * len(e.attempts))
                t = 0.0
                for start, h, error, ok in e.attempts:
                    self.assertAlmostEqual(start, t)
                    self.assertEqual(error <= tol, ok)
                    if ok:
                        t += h
                self.assertAlmostEqual(t, 2)
                self.assertLess(e.adaptive[1], tol * 10)

    def test_newton_and_wilson(self):
        for wind in FIELDS["wind"][1]:
            e = Experiment(Settings(wind=wind))
            b = Experiment(replace(e.settings, release=e.optimum))
            self.assertLess(abs(b.offset), 1e-9)
            self.assertAlmostEqual(e.best_probability, b.risk[-1][1])
            for _, p, lo, hi in b.risk:
                self.assertTrue(0 <= lo <= p <= hi <= 1)
            self.assertEqual(e.draws, b.draws)

    def test_missions(self):
        for page, settings in enumerate(
            (
                Settings(h=0.125),
                Settings(tol=0.0001),
                Settings(h=0.125),
                Settings(h=0.25),
                Settings(samples=128),
            )
        ):
            lab = Lab()
            lab.select(page)
            self.assertFalse(lab.goal()[1])
            lab.rebuild(settings)
            if page == 4:
                lab.key(pg.K_n)
            self.assertTrue(lab.goal()[1])

    def test_csv(self):
        with TemporaryDirectory() as folder, patch.object(Path, "home", return_value=Path(folder)):
            lab = Lab()
            lab.click(*EXPORT.center)
            lab.key(pg.K_e)
            files = list(Path(folder).rglob("*.csv"))
            self.assertEqual(len(files), 2)
            with files[0].open(encoding="utf-8-sig") as stream:
                values = {
                    (r["bagian"], r["indeks"], r["besaran"]): r["nilai"]
                    for r in csv.DictReader(stream)
                }
            self.assertEqual(float(values["kontak", "1", "T_s"]), lab.e.time)
            self.assertEqual(float(values["hasil", "1", "galat_m"]), lab.e.metrics[0][2])
        with patch.object(Experiment, "export", side_effect=PermissionError):
            lab.key(pg.K_e)
            self.assertIn("gagal", lab.message)
