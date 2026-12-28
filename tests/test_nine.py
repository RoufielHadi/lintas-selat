"""Regresi Nusantara Express."""

import unittest

from test_voyage import fly, load, pg, shot, start

from lintas import delivery
from lintas.express import wilson
from lintas.gameplay import Game
from uji_nusantara import convergence


class Nine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()

    def game(self, i=0):
        g = start(1)
        g.begin(i)
        return g

    def test_score(self):
        scores = []
        for switch in (False, True):
            g = self.game()
            load(g)
            for _ in range(400):
                g.update(1 / 30)
                if delivery.aim_ready(g):
                    break
            g.key(pg.K_SPACE)
            if switch:
                for k in (
                    [pg.K_p, pg.K_DOWN, pg.K_DOWN, pg.K_RETURN]
                    + [pg.K_DOWN] * 4
                    + [pg.K_RIGHT, pg.K_ESCAPE, pg.K_ESCAPE]
                ):
                    g.key(k)
                self.assertEqual(g.assist, 0)
            g.update(7)
            self.assertTrue(g.hit)
            scores.append(g.score)
        self.assertEqual(*scores)

    def test_exit(self):
        for drop in (True, False):
            g = self.game()
            load(g)
            fly(g)
            g.key(pg.K_RETURN)
            g.update(2)
            before = g.left
            load(g)
            g.update(4)
            if drop:
                g.key(pg.K_SPACE)
            energy = g.battery
            for k in (pg.K_ESCAPE, pg.K_DOWN, pg.K_RETURN, pg.K_RETURN):
                g.key(k)
            self.assertEqual((g.mode, g.leg, g.left, g.errors), ("dock", 1, before - 1, 1))
            self.assertLessEqual(g.battery, energy)

    def test_target(self):
        for i in (3, 6, 11):
            g = self.game(i)
            self.assertEqual(g.target, g.order_ship)
            g.key(pg.K_f)
            g.key(pg.K_u)
            self.assertTrue(g.special)
            self.assertEqual(g.target, g.order_ship)

    def test_service(self):
        g = self.game()
        g.key(pg.K_b)
        g.update(2)
        self.assertEqual((g.swaps, g.flight_seconds), (0, 0))

    def test_hangar(self):
        g = start(1)
        for cap in (92, 115, 100):
            g.key(pg.K_h)
            g.begin(0)
            self.assertEqual(g.capacity, cap)
            load(g)
            fly(g)
            self.assertTrue(g.hit)
            g.board(1)
            g.key(pg.K_h)
            g.begin(0)
            self.assertEqual(g.capacity, cap)
            from lintas.career import restart

            restart(g)
            g.checkpoints.clear()
            g.board(1)

    def test_solver(self):
        g = self.game()
        g.key(pg.K_v)
        shot(g, "pilot9")
        g.key(pg.K_i)
        g.key(pg.K_m)
        g.key(pg.K_h)
        g.update(0.3)
        self.assertAlmostEqual(g.euler["t"], 6.3300056, places=5)
        self.assertEqual(g.active[1], g.euler)
        shot(g, "teknis9")
        g.key(pg.K_h)
        g.update(0.3)
        self.assertAlmostEqual(g.euler["t"], 6.245021, places=5)
        g.key(pg.K_g)
        g.key(pg.K_m)
        g.key(pg.K_g)
        self.assertEqual(g.active[1], g.rk)

    def test_wilson(self):
        lo, hi = wilson(1, 32)
        self.assertAlmostEqual(hi, 1)
        self.assertTrue(0.89 < lo < 0.90)

    def test_convergence(self):
        rows = list(convergence())
        for i in (3, 7, 11, 15):
            self.assertLess(rows[i][8], rows[i][5])
            self.assertLess(rows[i][5], rows[i - 3][5])

    def test_academy(self):
        g = Game()
        g.mouse(540, 286, True)
        self.assertEqual(g.mode, "academy")
        shot(g, "akademi9")
        for i in range(6):
            self.assertEqual(g.course, i)
            g.key(pg.K_RETURN)
            g.draw(pg.Surface((640, 360)))
            if i == 0:
                g.key(pg.K_LEFT)
                g.key(pg.K_RETURN)
                g.update(1.5)
            if i == 1:
                g.steer(0, 1)
                g.update(1)
            if i in (2, 4):
                fly(g)
            if i == 3:
                g.key(pg.K_c)
                g.key(pg.K_w)
            if i == 5:
                for k in [pg.K_v, pg.K_i, pg.K_g, pg.K_g, pg.K_RETURN]:
                    g.key(k)
                    g.draw(pg.Surface((640, 360)))
            g.update(0.1)
            self.assertTrue(g.hit, i)
            g.draw(pg.Surface((640, 360)))
            g.key(pg.K_RETURN)
            self.assertEqual(g.mode, "academy")
            self.assertEqual(g.delivered, 0)

    def test_motor(self):
        g = self.game(5)
        g.key(pg.K_f)
        load(g)
        g.steer(0, 1)
        g.update(3.6)
        self.assertEqual(g.rotors[0], 72)
        shot(g, "malam9")
