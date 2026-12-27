"""Regresi antarmuka, pergerakan dan misi versi 8.0."""

from unittest import TestCase
from unittest.mock import patch

from test_voyage import ROOT, fly, load, pg, shot, start

from lintas import coast, controls, delivery, ops
from lintas.art import SEA
from lintas.runtime import Audio


class Eight(TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()
        (ROOT / "gambar").mkdir(exist_ok=True, parents=True)

    def game(self, i=0):
        g = start(1)
        g.begin(i)
        return g

    def test_road(self):
        c = pg.Surface((640, 360))
        self.assertNotIn(8, coast.FREIGHT_PORTS)
        self.assertLess(coast.ROAD, SEA)
        for i in coast.FREIGHT_PORTS:
            g = self.game(i)
            for t in range(34):
                g.clock = t
                with patch("lintas.coast.box", wraps=coast.box) as pen:
                    coast.traffic(g, c, t / 2)
                    wheels = [u.args for u in pen.call_args_list if u.args[1] == "#102136"]
                    self.assertEqual(len(wheels), 9)
                    self.assertTrue(all(a[3] + a[5] == coast.ROAD for a in wheels))

    def test_tug(self):
        g = self.game()
        g.leg = 1
        g.dock()
        g.visual = False
        load(g)
        g.update(1.5)
        with patch("lintas.coast.pg.draw.polygon", wraps=pg.draw.polygon) as polygon:
            coast.waterline(g, pg.Surface((640, 360)), 0)
            self.assertTrue(polygon.called)
        shot(g, "tunda8")

    def test_click(self):
        g = self.game()
        load(g)
        g.update(1)
        g.mouse(86, 338, True)
        self.assertIsNone(g.release)
        self.assertNotEqual(g.mode, "drop")
        if g.overlay:
            g.key(pg.K_p)
        g.mouse(386, 335, True)
        self.assertEqual(g.mode, "run")
        g.mouse(530, 312, True)
        self.assertEqual(g.mode, "drop")
        g.update(7)
        g.mouse(229, 336, True)
        g.mouse(386, 335, True)
        self.assertEqual(g.console, "practice")

    def test_plan(self):
        g = self.game(3)
        g.key(pg.K_v)
        old = g.step_index
        g.mouse(406, 300, True)
        self.assertNotEqual(old, g.step_index)
        g.mouse(461, 300, True)
        self.assertEqual(g.console, "cost")
        g.mouse(277, 300, True)
        self.assertEqual(g.console, "cost")
        g.mouse(345, 335, True)
        self.assertEqual(g.console, "plan")

    def test_button_bounds(self):
        g = self.game()
        for mode in ("run", "drop", "ready", "plan", "cost", "replay", "practice"):
            if mode in ("run", "drop", "ready"):
                g.mode = mode
            else:
                g.console = mode
            g.release = 1
            rows = controls.actions(g)
            self.assertTrue(rows)
            for i, (r, _, _) in enumerate(rows):
                self.assertTrue(pg.Rect(0, 0, 640, 360).contains(r))
                self.assertFalse(any(r.colliderect(other) for other, _, _ in rows[i + 1 :]))

    def test_extra(self):
        scores = []
        for special in (False, True):
            g = self.game()
            if special:
                g.key(pg.K_f)
            load(g)
            fly(g, 20)
            self.assertTrue(g.hit)
            self.assertEqual(g.extra_done, special)
            scores.append(g.score)
        self.assertEqual(scores[1] - scores[0], 35)
        g.update(0.9)
        shot(g, "titipan8")

    def test_side_jobs(self):
        names = set()
        for i in range(12):
            g = self.game(i)
            for j in range(g.mission.total):
                g.leg = j
                g.dock()
                g.key(pg.K_f)
                names.add(ops.order_request(g))
                self.assertIn("+35", ops.task(g))
        self.assertEqual(names, set(ops.REQUESTS))

    def test_ready(self):
        g = self.game()
        load(g)
        self.assertAlmostEqual(delivery.aim_radius(g), 1.4)
        for _ in range(240):
            g.update(0.05)
            if delivery.aim_ready(g):
                break
        self.assertTrue(delivery.aim_ready(g))
        shot(g, "bidik8")
        g.key(pg.K_SPACE)
        g.update(6)
        self.assertTrue(g.hit)

    def test_servo(self):
        a = Audio()
        g = self.game()
        g.key(pg.K_c)
        g.key(pg.K_w)
        load(g)
        g.update(1)
        g.key(pg.K_SPACE)
        a.sync(g)
        if not a.external_servo:
            self.assertGreater(a.servo[3.5].get_volume(), 0)
            self.assertEqual(a.servo[4.5].get_volume(), 0)
            self.assertNotEqual(a.servo[3.5].get_raw(), a.servo[5.5].get_raw())
        g.paused = True
        a.sync(g)
        self.assertTrue(all(s.get_volume() == 0 for s in a.servo.values()))
        pg.mixer.stop()

    def test_repair(self):
        g = self.game(2)
        g.key(pg.K_f)
        self.assertEqual(ops.order_request(g), "Mesin")
        g.rig = 2
        load(g)
        shot(g, "mesin8")
        fly(g, 20)
        self.assertTrue(g.hit)
        self.assertEqual(g.extra_done, g.elapsed <= 12)
