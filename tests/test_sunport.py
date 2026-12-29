"""Regresi tata letak dan masukan menu."""

import unittest

from test_voyage import pg, start

from game import Game, viewport
from lintas.menus import CLASSIC, MAIN_RECTS, MODE_RECTS, SHORTCUTS


class MenuTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()

    def test_mouse(self):
        g = Game()
        g.mouse(476, 249, True)
        self.assertEqual(g.mode, "menu")
        g.mouse(*SHORTCUTS[0][0].center, True)
        self.assertEqual(g.mode, "world")
        g.key(pg.K_ESCAPE)
        g.mouse(*MAIN_RECTS[0].center, True)
        g.mouse(*MODE_RECTS[1].center, False)
        g.mouse(*CLASSIC.center, True)
        self.assertTrue(g.adventure)

    def test_audio_arrows(self):
        g = Game()
        g.key(pg.K_o)
        before = g.volume
        g.mouse(352, 75, True)
        self.assertEqual(g.volume, before - 1)
        g.mouse(479, 75, True)
        self.assertEqual(g.volume, before)
        g.draw(pg.Surface((640, 360)))

    def test_panels(self):
        c = pg.Surface((640, 360))
        for mode in ("help", "about", "menu", "select", "academy"):
            g = Game()
            g.mode = mode
            g.draw(c)
        for k in (pg.K_l, pg.K_o, pg.K_b, pg.K_y):
            g = start(1)
            g.key(k)
            g.draw(c)
        for size in ((1280, 1024), (1920, 1080), (2560, 1080)):
            area = viewport(size)
            self.assertAlmostEqual(area.width / area.height, 16 / 9, places=2)
            pg.transform.scale(c, area.size, pg.Surface(size).subsurface(area))

    def test_pause_result(self):
        g = start(1)
        g.key(pg.K_r)
        g.state = "clear"
        g.key(pg.K_p)
        self.assertFalse(g.paused)
        g.key(pg.K_RETURN)
        self.assertEqual(g.mode, "board")
        before = g.clock
        g.update(0.2)
        self.assertGreater(g.clock, before)
