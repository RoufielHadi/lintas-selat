"""Pilot hanya memakai kendali pemain, tinggi dan indikator bidik."""

import csv
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import pygame as pg

from lintas.delivery import aim_ready
from lintas.gameplay import Game
from lintas.menus import MODE_RECTS, MODES
from lintas.voyage import BINS, CELLS, GO, PORTS

ROOT = Path(__file__).resolve().parents[1] / "bukti"


def shot(g, name):
    c = pg.Surface((640, 360))
    g.draw(c)
    pg.image.save(c, str(ROOT / "gambar" / (name + ".png")))


def start(d):
    g = Game()
    g.key(pg.K_RETURN)
    g.mouse(*MODE_RECTS[d].center, True)
    return g


def load(g):
    if g.battery < g.minimum_power:
        g.key(pg.K_b)
        g.update(1.7)
    if g.target != g.order_ship:
        g.key(pg.K_t)
    for _ in range(len(BINS)):
        if g.bin == g.cargo:
            break
        g.key(pg.K_RIGHT)
    assert g.bin == g.cargo and g.mode == "dock"
    g.key(pg.K_RETURN)
    g.update(1.2)
    assert g.mode == "ready"
    g.key(pg.K_RETURN)


def fly(g, hz=30, capture=None, delay=None):
    dt = 1 / hz
    window = 0
    released = False
    for _ in range(20 * hz):
        if g.mode != "run":
            break
        i = int(g.x >= 21)
        lift = 0
        if i < len(g.hazards) and g.x < g.gate:
            target = 12.7 if g.hazards[i] == "K" else 19.3
            if g.live.altitude < target - 0.35:
                lift = 1
            elif g.live.altitude > target + 0.35:
                lift = -1
        g.steer(0, lift)
        g.update(dt)
        if capture:
            capture(g)
        if g.mode == "run" and g.x >= g.gate:
            d = g.prediction.offset(g.route, g.elapsed)
            if abs(d) <= g.radius and (delay is None or aim_ready(g)):
                window += dt
            elif delay is not None:
                window = 0
            if d >= -0.15 if delay is None else window - dt >= delay - 1e-8:
                g.key(pg.K_SPACE)
                released = True
                break
    if released:
        g.update(5)
    return window


class VoyageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()
        for folder in ("gambar", "data"):
            (ROOT / folder).mkdir(exist_ok=True, parents=True)

    def test_jalur(self):
        # Setiap lepas landas harus bisa digambar sebelum update pertama.
        canvas = pg.Surface((640, 360))
        rows = [["mode", "level", "lokasi", "kiriman", "rintangan", "lepas_s", "selisih_m", "skor"]]
        for d in (1, 2, 3):
            g = start(d)
            shot(g, "peta" + str(d))
            g.key(pg.K_RETURN)
            for index, port in enumerate(PORTS):
                self.assertEqual(g.mission.index, index)
                for leg in range(g.mission.total):
                    self.assertEqual(g.mode, "dock")
                    if index == 0 and d == 1 and not leg:
                        shot(g, "dermaga")
                    load(g)
                    self.assertEqual(g.elapsed, 0)
                    g.draw(canvas)
                    self.assertEqual(g.prediction.sample(0)[4], g.lane_z)

                    def snap(game):
                        if d == 3 and leg == 0 and 6 <= game.x < 6.3:
                            shot(game, "kota" + str(index))

                    window = fly(g, 30, snap)
                    self.assertTrue(
                        g.hit,
                        (d, index, leg, g.reason, g.x, g.live.altitude, getattr(g, "offset", None)),
                    )
                    self.assertGreaterEqual(window, 0.09)
                    rows.append(
                        [
                            MODES[d],
                            index + 1,
                            port[0],
                            leg + 1,
                            g.hazards,
                            g.release,
                            g.offset,
                            g.score,
                        ]
                    )
                    if leg + 1 < g.mission.total:
                        g.key(pg.K_RETURN)
                        self.assertEqual(g.mode, "return")
                        g.update(1.2)
                self.assertEqual(g.mode, "win")
                self.assertIn(g.mission.code, g.stars)
                g.update(1)
                if index == 11:
                    shot(g, "tamat" + str(d))
                g.key(pg.K_RETURN)
            self.assertEqual(g.mode, "board")
        with (ROOT / "data" / "nusantara.csv").open("w", encoding="utf8", newline="") as f:
            csv.writer(f).writerows(rows)

    def test_reaksi(self):
        rows = [["mode", "level", "kiriman", "reaksi_s", "selisih_m"]]
        for d in (1, 2, 3):
            g = start(d)
            g.key(pg.K_RETURN)
            for i in range(len(PORTS)):
                for leg in range(g.mission.total):
                    load(g)
                    delay = fly(g, 20, delay=0.25)
                    self.assertTrue(g.hit, (d, i, leg, g.reason, getattr(g, "offset", None)))
                    rows.append([MODES[d], i + 1, leg + 1, round(delay - 1 / 20, 3), g.offset])
                    g.key(pg.K_RETURN)
                    g.update(1.2)
            self.assertEqual(g.mode, "board")
        with (ROOT / "data" / "reaksi.csv").open("w", encoding="utf8", newline="") as f:
            csv.writer(f).writerows(rows)

    def test_gudang(self):
        g = start(1)
        g.mouse(*CELLS[4].center, True)
        self.assertEqual(g.mode, "board")
        g.mouse(*CELLS[0].center, True)
        g.mouse(*BINS[1].center, True)
        g.mouse(*GO.center, True)
        self.assertEqual(g.mode, "dock")
        self.assertGreater(g.warning, 0)
        g.mouse(*BINS[0].center, True)
        g.mouse(*GO.center, True)
        g.key(pg.K_p)
        g.update(3)
        self.assertEqual(g.mode, "load")
        g.key(pg.K_p)
        g.update(2)
        self.assertEqual(g.mode, "ready")
        g.key(pg.K_ESCAPE)
        g.key(pg.K_ESCAPE)
        self.assertEqual(g.mode, "select")

    def test_rintangan(self):
        for index in (1, 2, 3):
            g = start(1)
            g.begin(index)
            for _ in range(6):
                load(g)
                g.key(pg.K_SPACE)
                self.assertEqual(g.mode, "run")
                g.update(3)
                self.assertTrue(g.reason)
                self.assertEqual(g.leg, 0)
                shot(g, "halangan" + str(index))
                if g.mode == "lose":
                    break
                g.key(pg.K_RETURN)
                g.update(2)
            self.assertEqual(g.mode, "lose")
            g.key(pg.K_RETURN)
            self.assertEqual(g.mission.index, index)
            self.assertEqual(g.errors, 0)

    def test_simpan(self):
        with (
            TemporaryDirectory() as tmp,
            patch("lintas.voyage.path", return_value=Path(tmp) / "progress.json"),
        ):
            g = Game(save=True)
            g.board(1)
            g.key(pg.K_RETURN)
            for _ in range(2):
                load(g)
                fly(g, 15)
                g.key(pg.K_RETURN)
                g.update(2)
            other = Game(save=True)
            other.board(1)
            self.assertEqual(other.cursor, 1)
            other.board(2)
            self.assertEqual(other.cursor, 0)
