import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from test_voyage import fly, load, pg, start

from lintas import career, delivery, expedition, horizon, model, motion, ports, voyage
from lintas.gameplay import Game


class Expedition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()

    def test_controls(self):
        g = start(1)
        g.begin(0)
        for k in (pg.K_f, pg.K_c, pg.K_w, pg.K_n):
            g.key(k)
        self.assertEqual((g.rig, g.payout, g.special), (2, 3.5, True))
        g.battery, g.capacity = 30, 140
        self.assertTrue(ports.low_power(g))
        g.key(pg.K_g)
        g.mouse(490, 254, True)
        self.assertTrue(g.paused)
        self.assertFalse(any(expedition.SWITCH.colliderect(r) for r in voyage.CELLS))

    def test_checkpoint(self):
        with (
            TemporaryDirectory() as tmp,
            patch("lintas.voyage.path", return_value=Path(tmp) / "stars.json"),
        ):
            g = Game(save=True, desktop=True)
            g.board(1)
            g.begin(2)
            load(g)
            fly(g, 20)
            self.assertTrue(g.hit)
            g = Game(save=True, desktop=True)
            g.key(pg.K_c)
            self.assertTrue(g.brief and g.chapter_op)
            g.key(pg.K_RETURN)
            g.update(60 / 60)
            g.key(pg.K_SPACE)
            for _ in range(500):
                g.update(0.04)
                if g.state == "clear":
                    break
            self.assertEqual(g.state, "clear")
            self.assertIn(0, g.chapters)
            self.assertNotIn("1-2", g.checkpoints)
            g.key(pg.K_RETURN)
            self.assertEqual(g.mission.index, 3)
            other = Game(save=True, desktop=True)
            self.assertIn(0, other.chapters)
            self.assertEqual(g.credits, other.credits)

    def test_legacy(self):
        g = start(1)
        g.begin(2)
        g.leg = 1
        career.checkpoint(g)
        del g.checkpoints["1-2"]["expedition"]
        g.journey = True
        g.begin(2)
        self.assertFalse(g.expedition)
        self.assertEqual(g.mode, "dock")

    def test_long(self):
        cfg = model.Config(altitude=30, field=True, chute=True)
        self.assertGreater(model.simulate(cfg, 0).t, 6)

    def test_winched(self):
        g = start(1)
        g.journey = True
        g.begin(0)
        g.rig = 2
        load(g)
        g.steer(-1, 0)
        g.update(0.45)
        self.assertGreater(abs(g.swing_angle), 0.03)
        p = delivery.trace(g, h=0.005)
        q = delivery.trace(g, h=0.0025)
        self.assertNotEqual(p.sample(0)[0], 0)
        self.assertAlmostEqual(p.distance, q.distance, places=5)

    def test_async(self):
        g = Game(desktop=True)
        g.board(1)
        g.begin(0)
        g.interactive = True
        load(g)
        g.update(6)
        g.key(pg.K_SPACE)
        g.drop_job.result(timeout=30)
        g.update(0.01)
        self.assertEqual(g.mode, "drop")
        canvas = pg.Surface((640, 360))
        motion.present(g, canvas, pg.Surface((1280, 720)))
        g.analysis_job.result(timeout=30)
        g.update(0.02)
        self.assertEqual(len(g.metrics), 2)
        self.assertIsNone(g.analysis_job)

    def test_detour(self):
        g = start(1)
        g.journey = True
        g.begin(1)
        g.mouse(*expedition.BYPASS.center, True)
        self.assertEqual(g.hazards, "")
        g.key(pg.K_n)
        self.assertEqual(g.detour, 9)
        load(g)
        self.assertEqual((g.battery, g.spent), (91, 9))
        self.assertEqual(g.gate, 0)

    def test_final(self):
        g = start(1)
        horizon.begin(g, 26, 2)
        g.brief = g.survey = True
        g.key(pg.K_q)
        self.assertTrue(g.shortcut)
        g.key(pg.K_RETURN)
        self.assertFalse(g.brief)
