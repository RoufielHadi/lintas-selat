"""Peta Asia dan progres terpisah."""

import csv
import unittest

from test_voyage import ROOT, fly, load, pg, shot, start

from lintas.voyage import CELLS, NAV, REGION


class AtlasTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()
        for folder in ("gambar", "data"):
            (ROOT / folder).mkdir(exist_ok=True, parents=True)

    def test_map(self):
        g = start(1)
        shot(g, "atlas_id")
        g.mouse(*REGION.center, True)
        self.assertEqual(g.cursor, 12)
        shot(g, "atlas_asia")
        for group in [CELLS[:12], CELLS[12:18]]:
            for r in group:
                self.assertEqual(len(r.collidelistall(group)), 1)
        g.mouse(*CELLS[13].center, True)
        self.assertEqual(g.mode, "board")
        g.mouse(*CELLS[12].center, True)
        self.assertEqual(g.mission.index, 12)
        g.key(pg.K_ESCAPE)
        self.assertEqual(g.cursor, 12)
        g.key(pg.K_PAGEUP)
        self.assertEqual(g.cursor, 0)
        g.mouse(*NAV[5][0].center, True)
        self.assertEqual(g.overlay, "settings")

    def test_asia(self):
        rows = []
        for d in (1, 2, 3):
            g = start(d)
            g.key(pg.K_TAB)
            g.key(pg.K_RETURN)
            for i in range(12, 18):
                self.assertEqual(g.mission.index, i)
                self.assertTrue(g.unlocked(i))
                for j in range(g.mission.total):
                    load(g)
                    if d == 1 and j == 0:
                        shot(g, "asia" + str(i + 1))
                    fly(g, 20)
                    rows.append([d, i + 1, g.route.name, j + 1, g.release, g.radial, g.hit])
                    self.assertTrue(g.hit, (d, i, j, g.reason, g.radial))
                    if g.mode == "result":
                        g.key(pg.K_RETURN)
                        g.update(1.4)
                self.assertEqual(g.mode, "win")
                g.key(pg.K_RETURN)
            self.assertEqual((g.mode, g.cursor), ("board", 17))
            self.assertFalse(g.unlocked(1))
        with (ROOT / "data" / "asia90.csv").open("w", newline="") as f:
            csv.writer(f).writerows(
                [
                    ["tingkat", "level", "pelabuhan", "kiriman", "lepas_s", "radial_m", "diterima"],
                    *rows,
                ]
            )
