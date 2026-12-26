"""Kasus v5 dapat direproduksi tanpa menyentuh profil pilot."""

import csv
import unittest

from test_voyage import ROOT, fly, load, pg, shot, start

from lintas import delivery, dispatch


class DispatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()

    def test_computer(self):
        g = start(1)
        g.begin(0)
        g.key(pg.K_v)
        shot(g, "komputer5")
        r = g.forecast[1]
        self.assertLess(r["span"][0], r["t"])
        self.assertLess(r["t"], r["span"][1])
        self.assertEqual(r, dispatch.estimate(g, 1))
        self.assertGreater(r["success"], g.forecast[0]["success"])
        self.assertEqual(g.battery, 100)
        g.key(pg.K_h)
        g.key(pg.K_UP)
        g.key(pg.K_d)
        g.key(pg.K_RETURN)
        self.assertEqual((g.live.altitude, g.live.speed), (17, 10))

    def test_contracts(self):
        for i in range(5):
            g = start(1)
            g.begin(0)
            g.contract = i
            dispatch.configure(g)
            for j in range(2):
                load(g)
                fly(g)
                self.assertTrue(g.hit, (i, g.reason))
                if not j:
                    g.key(pg.K_RETURN)
                    g.update(1.3)
                    self.assertTrue(g.locked)
            self.assertEqual(g.credits, dispatch.PAY[i])
            self.assertEqual(g.delivered, 2)

    def test_replay(self):
        g = start(1)
        g.begin(0)
        g.step_index = 0
        load(g)
        fly(g)
        g.key(pg.K_v)
        g.update(1.8)
        shot(g, "replay5")
        self.assertIsNotNone(g.adjust)
        g.key(pg.K_SPACE)
        self.assertEqual(g.replay_at, 0)
        g.key(pg.K_ESCAPE)
        self.assertEqual(g.mode, "result")
        self.assertTrue(g.medal)

    def test_emergency(self):
        g = start(2)
        g.begin(3)
        load(g)
        g.key(pg.K_t)
        g.update(0.4)
        self.assertTrue(0 < g.lane_z < 6)
        self.assertFalse(delivery.aim_ready(g))
        left = g.left
        g.key(pg.K_j)
        g.update(1)
        shot(g, "darurat5")
        g.key(pg.K_x)
        self.assertEqual((g.left, g.leg, g.mode), (left - 1, 0, "dock"))
        g.rotors[0] = 20
        g.key(pg.K_b)
        g.update(2)
        self.assertEqual(min(g.rotors), 100)

    def test_forecasts(self):
        rows = [
            [
                "level",
                "kontrak",
                "alat",
                "N",
                "lepas_s",
                "awal_s",
                "akhir_s",
                "energi_J",
                "daya",
                "peluang",
            ]
        ]
        for level in (0, 7, 9, 11):
            g = start(1)
            g.begin(level)
            for n in (32, 64):
                for i in range(3):
                    q = dispatch.estimate(g, i, n=n)
                    self.assertTrue(0 <= q["success"] <= 1)
                    rows.append(
                        [
                            level + 1,
                            "Economy",
                            delivery.METHODS[i],
                            n,
                            q["t"],
                            *(q["span"] or ("", "")),
                            q["energy"],
                            q["draw"],
                            q["success"],
                        ]
                    )
        with (ROOT / "data" / "komputer5.csv").open("w", newline="") as f:
            csv.writer(f).writerows(rows)

    def test_hard_windows(self):
        rows = [["level", "kiriman", "jeda_s", "hasil", "selisih_m"]]
        for i in (2, 9):
            g = start(3)
            g.begin(i)
            for j in range(g.mission.total):
                g.begin(i)
                g.leg = j
                g.dock()
                load(g)
                fly(g, 20, delay=0.45)
                self.assertTrue(g.hit, (i, j, g.reason))
                rows.append([i + 1, j + 1, 0.45, g.hit, g.offset])
        with (ROOT / "data" / "reaksi5.csv").open("w", newline="") as f:
            csv.writer(f).writerows(rows)

    def test_ranks(self):
        g = start(1)
        for i, n in enumerate((0, 10, 30, 60, 100)):
            g.delivered = n
            self.assertEqual(dispatch.rank(g), dispatch.RANKS[i])
        g.stars = {f"{d}-{i}": 1 for i in range(12) for d in (1, 2, 3)}
        self.assertEqual(dispatch.rank(g), dispatch.RANKS[-1])

    def test_retry(self):
        g = start(1)
        g.begin(0)
        load(g)
        g.update(2)
        g.key(pg.K_SPACE)
        g.update(7)
        self.assertFalse(g.hit)
        g.key(pg.K_x)
        self.assertIsNotNone(g.ghost)
        load(g)
        g.update(0.2)
        shot(g, "ulang5")
        fly(g)
        self.assertTrue(g.hit)

    def test_cancel_and_checkpoint(self):
        g = start(1)
        g.begin(0)
        g.key(pg.K_v)
        g.key(pg.K_RIGHT)
        self.assertEqual(g.deadline, 9.5)
        g.key(pg.K_ESCAPE)
        self.assertEqual(g.deadline, 10)
        g.contract = 4
        dispatch.configure(g)
        load(g)
        fly(g)
        g.begin(0)
        self.assertEqual((g.contract, g.radius, g.leg), (4, 0.9, 1))
