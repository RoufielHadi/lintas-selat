"""Kampanye pelabuhan. Tiap sortie membawa satu peti dari dermaga."""

import json
import os
from dataclasses import dataclass
from math import sin
from pathlib import Path

import pygame as pg

from .model import Config, Route, Weather

CARGO = ("Obat", "Air", "Suku cadang")
MASS = (0.8, 1.2, 1.0)
SKY = ("Cerah", "Gerimis", "Badai")
# Nama, tema, jam/palet, cuaca dasar, halangan, angin, kecepatan kapal, jumlah.
PORTS = (
    ("Tanjung Priok", "Peti kemas", 2, 0, "", 0, 0.4, 2),
    ("Benoa", "Pantai", 0, 0, "B", 1, 0.7, 2),
    ("Belawan", "Dermaga", 2, 1, "M", -2, -0.5, 2),
    ("Makassar", "Kota", 0, 0, "K", 3, 1, 3),
    ("Labuan Bajo", "Bukit", 2, 1, "B", -3, -0.9, 3),
    ("Balikpapan", "Tangki", 1, 0, "M", 4, 0.6, 3),
    ("Bitung", "Gunung", 0, 1, "KB", -4, 0.9, 3),
    ("Sorong", "Pulau", 2, 2, "B", 3, -1, 3),
    ("Ambon", "Jembatan", 1, 1, "MK", -4, 0.7, 3),
    ("Jayapura", "Teluk", 0, 2, "BM", 5, -0.8, 4),
    ("Kupang", "Savana", 2, 1, "KM", -5, 1, 4),
    ("Tanjung Perak", "Galangan", 1, 2, "BK", 5, 1.1, 4),
)
LABEL = {"B": "Burung", "M": "Tiang", "K": "Kabel"}
CELLS = [pg.Rect(39 + i % 6 * 95, 79 + i // 6 * 55, 86, 47) for i in range(12)]
BINS = [pg.Rect(34 + i * 132, 284, 122, 34) for i in range(3)]
GO = pg.Rect(448, 282, 158, 40)


def path():
    return Path(os.getenv("LOCALAPPDATA") or Path.home()) / "LintasSelat" / "campaign.json"


def load_stars():
    try:
        data = json.loads(path().read_text("utf8"))
        if isinstance(data, dict):
            return {k: v for k, v in data.items() if type(v) is int and 1 <= v <= 3}
    except (ValueError, OSError):
        pass
    return {}


@dataclass(frozen=True)
class Mission:
    difficulty: int
    index: int

    @property
    def port(self):
        return PORTS[self.index]

    @property
    def sky(self):
        return min(2, self.port[3] + int(self.difficulty == 3 and self.index in (2, 5, 8, 10)))

    @property
    def total(self):
        return min(4, self.port[7] + int(self.difficulty == 3))

    @property
    def code(self):
        return f"{self.difficulty}-{self.index}"

    def hazards(self, leg):
        seq = self.port[4]
        if self.difficulty >= 2 and not seq:
            seq = "B"
        if self.difficulty == 3 and len(seq) == 1:
            seq += "M" if seq != "M" else "K"
        if leg % 2:
            seq = seq[::-1]
        return seq

    def manifest(self, leg):
        return (self.index + leg + self.difficulty - 1) % 3


def obstacle(kind, i, t):
    x = 17 + 23 * i
    if kind == "B":
        return x + 2 * sin(t * 1.8), 16 + 0.6 * sin(3 * t)
    return x, 18 if kind == "M" else 14


def collision(kind, y, h):
    if kind == "B":
        return abs(h - y) < 1.9
    return h < y if kind == "M" else h > y


class Voyage:
    def board(self, difficulty):
        self.choice = difficulty
        self.mission = None
        self.mode = "board"
        self.paused = False
        self.cursor = next((i for i in range(12) if f"{difficulty}-{i}" not in self.stars), 11)

    def unlocked(self, i):
        return i == 0 or f"{self.choice}-{i - 1}" in self.stars

    def begin(self, i):
        self.mission = Mission(self.choice, i)
        self.score = self.leg = self.errors = self.streak = 0
        self.history = []
        self.left = self.mission.total + 6 - self.choice
        self.adventure = True
        self.gust = False
        self.region = 0
        self.guide = True
        self.paused = False
        self.dock()

    def dock(self):
        m = self.mission
        name, _, self.level, _, _, wind, v, _ = m.port
        self.cargo = m.manifest(self.leg)
        self.cfg = Config(speed=9, method="RK4", h=0.05, mass=MASS[self.cargo])
        self.phase = m.index * 0.8 + self.leg * 1.7
        self.wind = wind * (0.6 + 0.2 * self.choice) + self.leg * 0.4
        self.weather = Weather(
            (0, 0.4, 0.88)[m.sky], self.phase, (0.15, 1.1, 2.6)[m.sky] * self.choice / 2
        )
        start = 63 + self.leg * 2 + (m.index % 3)
        if len(m.hazards(self.leg)) == 2:
            start = 74 + self.leg * 1.5 - 8 * v
        self.route = Route(name, tuple(start + v * t for t in (0, 4, 8, 14)), self.wind, 0)
        self.hazards = m.hazards(self.leg)
        self.bin = (m.index + 2 * self.leg) % 3
        self.mode = "dock"
        self.demo = self.auto = self.summary = self.hit = self.compare = False
        self.elapsed = self.fx = self.x = self.tilt = self.warning = 0.0
        self.release = None
        self.battery = 100.0
        self.reason = ""
        self.steer(0, 0)
        self.prepare()

    def voyage_key(self, k):
        enter = k in (pg.K_RETURN, pg.K_KP_ENTER)
        if self.mode == "board":
            if k == pg.K_ESCAPE:
                self.mode = "select"
                self.cursor = self.choice
            elif k in (pg.K_LEFT, pg.K_RIGHT, pg.K_UP, pg.K_DOWN):
                self.cursor = (
                    self.cursor + {pg.K_LEFT: -1, pg.K_RIGHT: 1, pg.K_UP: -6, pg.K_DOWN: 6}[k]
                ) % 12
            elif (enter or k == pg.K_SPACE) and self.unlocked(self.cursor):
                self.begin(self.cursor)
            return
        if k == pg.K_ESCAPE:
            idx = self.mission.index
            self.board(self.choice)
            self.cursor = idx
        elif k == pg.K_r:
            self.begin(self.mission.index)
        elif k == pg.K_p and self.mode in ("run", "drop", "load", "return"):
            self.paused = not self.paused
        elif self.paused:
            return
        elif self.mode == "dock":
            if k in (pg.K_LEFT, pg.K_RIGHT):
                self.bin = (self.bin + (1 if k == pg.K_RIGHT else -1)) % 3
            elif enter or k == pg.K_SPACE:
                if self.bin != self.cargo:
                    self.warning = 1.6
                else:
                    self.mode = "load"
                    self.fx = 0
        elif self.mode == "ready" and (enter or k == pg.K_SPACE):
            self.launch()
        elif self.mode == "run" and k == pg.K_SPACE:
            if self.x < self.gate:
                self.warning = 0.8
            else:
                self.drop()
        elif k == pg.K_TAB and self.release is not None:
            self.compare = not self.compare
        elif enter and self.mode in ("win", "lose", "result"):
            if self.mode == "win":
                if self.mission.index == 11:
                    self.board(self.choice)
                else:
                    self.begin(self.mission.index + 1)
            elif self.mode == "lose":
                self.begin(self.mission.index)
            else:
                self.mode = "return"
                self.fx = 0
                self.compare = False

    @property
    def gate(self):
        return (0, 21, 44)[len(self.hazards)]

    def voyage_mouse(self, x, y, click):
        if self.mode == "board":
            for i, r in enumerate(CELLS):
                if r.collidepoint(x, y):
                    self.cursor = i
                    if click:
                        self.voyage_key(pg.K_RETURN)
            if click and GO.collidepoint(x, y):
                self.voyage_key(pg.K_RETURN)
            if click and pg.Rect(34, 280, 130, 48).collidepoint(x, y):
                self.voyage_key(pg.K_ESCAPE)
        elif self.mode == "dock":
            for i, r in enumerate(BINS):
                if r.collidepoint(x, y):
                    self.bin = i
            if click and GO.collidepoint(x, y):
                self.voyage_key(pg.K_RETURN)
        elif click and self.mode in ("ready", "win", "result", "lose"):
            self.voyage_key(pg.K_RETURN)
        elif click and self.mode == "run":
            self.voyage_key(pg.K_SPACE)

    def voyage_tick(self, dt):
        self.warning = max(0, self.warning - dt)
        if self.mode in ("dock", "load", "return"):
            self.fx += dt
            if self.mode == "load" and self.fx >= 1.15:
                self.mode = "ready"
            elif self.mode == "return" and self.fx >= 1.15:
                self.dock()
            return True
        if self.mode != "run":
            return False
        # Pertahankan langkah kecil untuk deteksi rintangan dan fokus membidik.
        while dt > 1e-9:
            d = min(dt, 1 / 30)
            dt -= d
            delta = self.prediction.offset(self.route, self.elapsed)
            if self.x >= self.gate and abs(delta) < 7:
                d *= (0, 0.28, 0.42, 0.54)[self.choice]
            elif self.x < self.gate:
                d *= (0, 0.78, 0.89, 1.0)[self.choice]
            self.elapsed += d
            self.pilot(d)
            for i, kind in enumerate(self.hazards):
                x, y = obstacle(kind, i, self.elapsed)
                if abs(self.x - x) < 1.5 and collision(kind, y, self.live.altitude):
                    self.reason = {
                        "B": "Burung! Naik atau turun",
                        "K": "Kabel! Terbang rendah",
                        "M": "Tiang! Terbang tinggi",
                    }[kind]
                    break
            if self.elapsed >= 10:
                self.reason = "Waktu habis. Tambah laju"
            if self.reason:
                self.left -= 1
                self.finish(False)
                break
        return True

    def settle(self, hit):
        self.streak = self.streak + 1 if hit else 0
        self.errors += int(not hit)
        self.leg += int(hit)
        self.score += max(0, self.streak - 1) * 10
        self.mode = "result"
        if self.leg == self.mission.total:
            self.mode = "win"
            self.rating = (
                1 + int(self.errors <= 1) + int(self.errors == 0 and self.score >= 85 * self.leg)
            )
            key = self.mission.code
            self.stars[key] = max(self.rating, self.stars.get(key, 0))
            self.saved = True
            if self.save:
                try:
                    dest = path()
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    tmp = dest.with_suffix(".tmp")
                    tmp.write_text(json.dumps(self.stars), "utf8")
                    tmp.replace(dest)
                except OSError:
                    self.saved = False
        elif self.left < self.mission.total - self.leg:
            self.mode = "lose"
