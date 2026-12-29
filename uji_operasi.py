"""Pilot dengan klik posisi prediksi, 3 tingkat dan 4 frekuensi kendali."""

import csv
import os
from pathlib import Path

os.environ.update(SDL_AUDIODRIVER="dummy", SDL_VIDEODRIVER="dummy")
import pygame as pg

from lintas import horizon
from lintas.gameplay import Game
from lintas.runtime import Audio


def run():
    pg.init()
    screen = pg.Surface((640, 360))
    audio = Audio()
    rows = []
    for hz in (20, 30, 60, 120):
        for difficulty in (1, 2, 3):
            g = Game()
            g.board(difficulty)
            for i in range(30):
                horizon.begin(g, i)
                for j in range(50 * hz):
                    if j % (hz // 5) == 0:
                        if difficulty == 3 or (difficulty == 2 and not g.armed):
                            g.mouse(round(horizon.target(g, g.time + 0.7)), 161, True)
                        if not g.armed or g.signal == "Spasi lepas kait":
                            g.key(pg.K_SPACE)
                    g.update(1 / hz)
                    if hz == 20 and j % 6 == 0:
                        g.draw(screen)
                        audio.sync(g)
                    if g.state != "fly":
                        break
                rows.append([hz, difficulty, i + 1, g.op, round(g.time, 3), g.state])
    with Path("bukti/data/frekuensi120.csv").open("w", newline="") as f:
        csv.writer(f).writerows([["hz", "tingkat", "level", "operasi", "waktu", "status"], *rows])
    bad = [r for r in rows if r[-1] != "clear"]
    print(len(rows), len(bad), bad[:5], "mixer", audio.ok)
    pg.quit()
    if bad:
        raise SystemExit(1)


if __name__ == "__main__":
    run()
