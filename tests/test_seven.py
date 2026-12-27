"""Regresi 7.0 dan eksperimen laju kabel."""

import csv
import unittest
from dataclasses import replace

from test_voyage import ROOT, Game, fly, load, pg, shot, start

from lintas import delivery
from lintas.runtime import Audio


class Seven(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()
        for folder in ("data", "gambar"):
            (ROOT / folder).mkdir(exist_ok=True, parents=True)

    def test_tutorial(self):
        g = Game()
        g.credits = 230
        shot(g, "utama7")
        g.mouse(466, 286, True)
        self.assertEqual(g.lesson, 1)
        shot(g, "muat7")
        for n in (1, 2):
            load(g)
            for _ in range(320):
                g.update(0.05)
                if g.waiting or n == 2 and abs(g.prediction.offset(g.route, g.elapsed)) < 0.24:
                    break
            shot(g, "latih7" + str(n - 1))
            if n == 1:
                t = g.elapsed
                g.update(2)
                self.assertTrue(g.waiting)
                self.assertEqual(t, g.elapsed)
            g.key(pg.K_SPACE)
            g.update(6)
            self.assertTrue(g.hit)
            g.key(pg.K_RETURN)
        self.assertEqual((g.mode, g.credits, g.stars, g.unique), ("board", 230, {}, set()))

    def test_retry(self):
        g = Game()
        g.key(pg.K_t)
        load(g)
        g.update(10)
        g.key(pg.K_SPACE)
        g.update(6)
        g.key(pg.K_RETURN)
        load(g)
        g.update(4)
        g.key(pg.K_SPACE)
        g.update(6)
        self.assertFalse(g.hit)
        g.key(pg.K_RETURN)
        self.assertEqual((g.mode, g.errors), ("run", 0))
        self.assertAlmostEqual(g.x, 33, delta=0.31)
        g.key(pg.K_ESCAPE)
        self.assertEqual(g.mode, "menu")

    def test_mouse(self):
        g = start(1)
        g.begin(0)
        g.mouse(480, 253, True)
        self.assertEqual(g.overlay, "pause")
        g.key(pg.K_p)
        load(g)
        g.update(1)
        shot(g, "priok7")
        g.key(pg.K_SPACE)
        g.update(7)
        shot(g, "gagal7")
        g.mouse(229, 336, True)
        self.assertEqual(g.console, "replay")

    def test_return(self):
        g = start(1)
        g.begin(0)
        g.endless = True
        g.kits = 0
        g.battery = 74
        load(g)
        fly(g, 20)
        g.key(pg.K_m)
        self.assertEqual(g.mode, "result")
        g.key(pg.K_RETURN)
        g.update(1.3)
        self.assertGreaterEqual(g.battery, g.minimum_power)

    def test_heading(self):
        g = start(3)
        for i in (6, 9, 11):
            g.begin(i)
            for ship in range(1 + int(g.convoy)):
                self.assertEqual(len({delivery.heading(g, ship, k / 100) for k in range(1001)}), 1)
                for t in (0, 1, 2, 3, 4, 5):
                    x, z, _ = delivery.station(g, ship, t)
                    sign = delivery.heading(g, ship, t)
                    self.assertEqual(delivery.contact_at(g, x - sign * 8, z, t)[1], "Kabin")
                    self.assertEqual(delivery.contact_at(g, x + 11.55, z, t)[1], "Laut")

    def test_winch(self):
        rows = []
        for rate in (3.5, 4.5, 5.5):
            g = start(1)
            g.begin(0)
            g.key(pg.K_c)
            for _ in range(3):
                if g.payout == rate:
                    break
                g.key(pg.K_w)
            self.assertEqual(rate, g.payout)
            load(g)
            g.update(6)
            p = delivery.trace(g, h=0.005)
            rows.append([rate, p.t, p.energy, p.distance])
        for a, b in zip(rows, rows[1:]):
            self.assertGreater(a[1], b[1])
            self.assertLess(a[2], b[2])
        with (ROOT / "data" / "winch70.csv").open("w", newline="") as f:
            csv.writer(f).writerows([["laju_m_s", "durasi_s", "energi_J", "jarak_m"], *rows])

    def test_choice(self):
        g = start(3)
        g.begin(11)
        old = g.cargo, g.order_ship
        g.key(pg.K_u)
        self.assertNotEqual(g.order_ship, old[1])
        load(g)
        fly(g, 20)
        self.assertTrue(g.hit)
        g.key(pg.K_RETURN)
        g.update(1.3)
        self.assertEqual((g.cargo, g.order_ship), old)

    def test_hud(self):
        g = start(3)
        g.begin(11)
        g.target = g.order_ship
        g.lane_z = g.target * 6
        g.cfg = g.live = replace(g.live, altitude=24)
        load(g)
        g.update(0.3)
        shot(g, "tinggi7")
        c = pg.Surface((640, 360))
        g.draw(c)
        # Bandingkan render yang sama tanpa badan drone untuk mengisolasi
        # piksel rotor dan rangka dari warna latar serta ikon HUD.
        from unittest.mock import patch

        without = c.copy()
        with patch("lintas.visual.drone"):
            g.draw(without)
        visible = [
            y
            for x in range(65, 210)
            for y in range(110)
            if c.get_at((x, y)) != without.get_at((x, y))
        ]
        self.assertGreater(len(visible), 200)
        self.assertGreater(min(visible), 30)
        g = start(1)
        g.begin(1)
        load(g)
        g.update(0.45)
        shot(g, "benoa7")

    def test_tug(self):
        scores = []
        for lift in (0, 1):
            g = start(1)
            g.begin(0)
            g.leg = 1
            g.dock()
            load(g)
            g.steer(0, lift)
            g.update(2.4)
            self.assertEqual(g.tug_clear, bool(lift))
            g.steer(0, 0)
            g.key(pg.K_TAB)
            self.assertTrue(g.instruments)
            g.draw(pg.Surface((640, 360)))
            from lintas.ops import bonus

            g.quality = "Utuh"
            bonus(g, True)
            scores.append(g.bonus)
        self.assertEqual(scores[1] - scores[0], 10)

    def test_mixer(self):
        g = start(1)
        g.begin(1)
        a = Audio()
        self.assertTrue(
            {"deck", "water", "crash", "low", "canopy", "horn", "thunder"} <= a.sfx.keys()
        )
        g.effects = 0
        load(g)
        a.sync(g)
        self.assertEqual(a.motor.get_volume(), 0)
        g.effects = 10
        a.sync(g)
        self.assertGreater(a.thrust.get_volume(), 0)
        pg.mixer.stop()
