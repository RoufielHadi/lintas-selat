"""Kampanye pelabuhan. Tiap sortie membawa satu peti dari dermaga."""

import json
import os
from dataclasses import dataclass, replace
from math import sin
from pathlib import Path
from random import Random

import pygame as pg

from . import career, delivery, dispatch, expedition, ops
from .model import Config, Route, Weather


class Lane(Route):
    def ship(self, t):
        # Segmen kampanye berlaju tetap dapat melampaui horizon tabel saat winch turun.
        return (
            super().ship(t)
            if t <= 14
            else self.positions[-1] + (t - 14) * (self.positions[-1] - self.positions[-2]) / 6
        )


CARGO = ("Obat", "Air", "Suku cadang", "Makanan", "Elektronik", "Dokumen", "Kit SAR")
MASS = (0.8, 1.2, 1.0, 0.9, 0.75, 0.65, 1.15)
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
# Asia adalah kampanye terpisah. Indeks lama 0–11 tetap untuk profil dan uji Indonesia.
ASIA = (
    ("Singapura", "Selat", 2, 0, "B", 1, 0.6, 2),
    ("Laem Chabang", "Terminal", 0, 1, "M", -2, -0.5, 2),
    ("Da Nang", "Jembatan", 1, 1, "K", 2, 0.9, 3),
    ("Manila", "Teluk", 0, 2, "BM", -3, -0.8, 3),
    ("Busan", "Bukit", 2, 1, "KM", 3, 0.7, 3),
    ("Yokohama", "Roda ria", 1, 2, "BK", -4, 1.0, 4),
)
GLOBAL = (
    ("Lisboa", "Menara", 0, 0, "B", 1, 0.55, 2),
    ("Rotterdam", "Industri", 2, 1, "M", -2, -0.6, 3),
    ("Helsinki", "Baltik", 1, 1, "BK", 3, 0.7, 4),
    ("New York", "Kota", 1, 0, "K", 2, 0.8, 2),
    ("Balboa", "Kanal", 2, 1, "BM", -2, -0.7, 3),
    ("Santos", "Pesisir", 0, 2, "KB", 3, 0.6, 4),
    ("Tanger Med", "Selat", 2, 0, "M", -1, 0.6, 2),
    ("Dakar", "Mercusuar", 0, 1, "B", 2, -0.65, 3),
    ("Cape Town", "Gunung", 1, 2, "MK", -3, 0.65, 4),
    ("Fremantle", "Terminal", 0, 0, "K", 1, 0.75, 2),
    ("Darwin", "Mangrove", 2, 1, "BM", -2, -0.7, 3),
    ("Sydney", "Teluk", 1, 2, "KB", 3, 0.8, 4),
)
ALL_PORTS = PORTS + ASIA + GLOBAL
REGIONS = ("Indonesia", "Asia", "Eropa", "Amerika", "Afrika", "Australia")
STARTS = (0, 12, 18, 21, 24, 27)
ENDS = (11, 17, 20, 23, 26, 29)


def region(i):
    return next(k for k, end in enumerate(ENDS) if i <= end)


def group(i):
    k = region(i)
    return range(STARTS[k], ENDS[k] + 1)


COUNTRIES = (
    "Singapura",
    "Thailand",
    "Vietnam",
    "Filipina",
    "Korea Selatan",
    "Jepang",
    "Portugal",
    "Belanda",
    "Finlandia",
    "Amerika Serikat",
    "Panama",
    "Brasil",
    "Maroko",
    "Senegal",
    "Afrika Selatan",
    "Australia",
    "Australia",
    "Australia",
)
LOCATIONS = (
    (106.88, -6.1),
    (115.22, -8.74),
    (98.69, 3.79),
    (119.4, -5.12),
    (119.88, -8.49),
    (116.81, -1.27),
    (125.19, 1.44),
    (131.25, -0.88),
    (128.18, -3.69),
    (140.71, -2.54),
    (123.58, -10.16),
    (112.73, -7.2),
    (103.8, 1.27),
    (100.88, 13.08),
    (108.22, 16.08),
    (120.96, 14.59),
    (129.05, 35.1),
    (139.64, 35.45),
    (-9.14, 38.7),
    (4.1, 51.95),
    (24.96, 60.16),
    (-74.04, 40.67),
    (-79.57, 8.95),
    (-46.3, -23.96),
    (-5.5, 35.89),
    (-17.43, 14.68),
    (18.43, -33.9),
    (115.74, -32.05),
    (130.84, -12.47),
    (151.21, -33.85),
)


def port_pixel(i):
    from .geodata import GRIDS

    _, _, west, north, scale = GRIDS[region(i)]
    lon, lat = LOCATIONS[i]
    return 8 + round((lon - west) * scale), 57 + round((north - lat) * scale)


def marker(i):
    x, y = port_pixel(i)
    dx, dy = {
        1: (5, 4),
        11: (-3, -5),
        10: (0, -6),
        3: (-6, -3),
        5: (-5, -4),
        13: (-9, 5),
        14: (8, -4),
    }.get(i, (0, 0))
    return pg.Rect(x + dx - 10, y + dy - 10, 21, 21)


CELLS = [marker(i) for i in range(len(ALL_PORTS))]
REGION = pg.Rect(11, 7, 153, 26)
NAV = [
    (pg.Rect(x, 325, w, 29), key, label)
    for x, w, key, label in (
        (9, 80, pg.K_ESCAPE, "Esc Balik"),
        (92, 95, pg.K_b, "B Bengkel"),
        (190, 76, pg.K_y, "Y Trofi"),
        (269, 69, pg.K_n, "N Seed"),
        (341, 102, pg.K_e, "E Survival"),
        (446, 77, pg.K_o, "O Opsi"),
        (526, 104, pg.K_d, "D Harian"),
    )
]
BINS = [pg.Rect(19 + i * 65, 280, 62, 33) for i in range(7)]
GO = pg.Rect(482, 276, 120, 34)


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
        return ALL_PORTS[self.index]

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
        if self.index == 4:
            return 6
        if self.index == 1 and not leg:
            return 0
        return (self.index + leg + self.difficulty - 1) % len(CARGO)


def obstacle(kind, i, t):
    x = 17 + 23 * i
    if kind == "B":
        return x + 2 * sin(t * 1.8), 16 + 0.6 * sin(3 * t)
    return x, 18 if kind == "M" else 14


def collision(kind, y, h):
    if kind == "B":
        return abs(h - y) < 1.9
    return h < y if kind == "M" else h > y


def result_actions(g):
    done = g.mode != "result"
    label = (
        "Pulang"
        if not done
        else "Peta"
        if (
            g.daily
            and g.hit
            or g.endless
            and not g.hit
            or g.hit
            and g.mission.index in ENDS
            and not g.endless
        )
        else "Lanjut"
        if g.hit
        else "Ulang"
    )
    yield 15, 132, pg.K_RETURN, "Enter " + label
    if not done and g.can_return_manual:
        yield 132, 215, pg.K_m, "M Manual"
    yield 215, 315, pg.K_v, "V Replay" if g.release is not None else "V Analisis"
    if not done and not g.hit:
        yield 315, 476, pg.K_x, "X Ulang kiriman"
    yield 476, 625, pg.K_ESCAPE, "Esc Peta"


class Voyage:
    @property
    def forecast(self):
        """Baseline RK4 h=0,08 khusus perbandingan, dihitung hanya saat diminta."""
        cache = self.forecast_cache
        if "baseline" not in cache:
            cache["baseline"] = [dispatch.estimate(self, i, n=self.samples_n) for i in range(3)]
        return cache["baseline"]

    def select_region(self, area):
        base, end = STARTS[area], ENDS[area] + 1
        self.cursor = next(
            (i for i in range(base, end) if f"{self.choice}-{i}" not in self.stars), end - 1
        )

    def board(self, difficulty):
        abroad = region(self.mission.index) if self.mission else 0
        self.daily = 0
        self.endless = False
        self.round = 0
        self.choice = difficulty
        self.expedition = self.chapter_op = False
        self.mission = None
        self.zoom = False
        self.mode = "board"
        self.paused = False
        self.select_region(abroad)

    def unlocked(self, i):
        return i in STARTS or f"{self.choice}-{i - 1}" in self.stars

    @property
    def sky(self):
        return 2 if self.contract == 3 else self.mission.sky

    def begin(self, i):
        self.chapter_op = False
        self.expedition = bool(
            self.journey and not (self.daily or self.endless or self.lesson or self.academy)
        )
        self.aid = 0
        self.reverse_route = False
        self.mission = Mission(self.choice, i)
        self.saved = True
        self.rotors = [100] * 4
        self.locked = False
        self.perfect = 0
        self.contract = (self.daily // 12 + self.choice) % 5 if self.daily else 0
        if self.daily:
            self.locked = True
        self.hp = 100
        self.temperature = 27.0
        self.charter = 0
        self.quick_count = 0
        self.level_score = 0
        if self.daily or self.endless:
            self.airframe = 0
        self.capacity = (100, 92, 115)[self.airframe] + 25 * ("Baterai" in self.gear)
        self.battery = self.capacity
        self.spent = self.flight_seconds = self.swaps = 0
        self.score = self.leg = self.errors = self.streak = 0
        self.history = []
        self.left = self.mission.total + 6 - self.choice
        self.adventure = True
        self.gust = False
        self.region = 0
        self.guide = True
        self.paused = False
        cp = self.checkpoints.get(self.mission.code)
        if (
            not self.endless
            and not self.daily
            and isinstance(cp, dict)
            and all(type(cp.get(f)) in (float, int) for f in career.FIELDS)
            and 0 <= cp["leg"] < self.mission.total
            and type(cp["leg"]) is int
        ):
            if not (self.academy or self.lesson):
                self.expedition = cp.get("expedition") is True
                self.aid = cp["aid"] if type(cp.get("aid")) is int and 0 <= cp["aid"] <= 3 else 0
            for f in career.FIELDS:
                setattr(self, f, cp[f])
            if cp.get("airframe") in (0, 1, 2):
                self.airframe = int(cp["airframe"])
                self.capacity = (100, 92, 115)[self.airframe] + 25 * ("Baterai" in self.gear)
            self.charter = cp.get("charter", 0) if cp.get("charter") in (1, 2) else 0
            self.quick_count = (
                min(self.swaps, max(0, cp["quick_count"]))
                if type(cp.get("quick_count")) is int
                else 0
            )
            if type(cp.get("temperature")) in (int, float):
                self.temperature = min(120, max(20, cp["temperature"]))
            self.battery = min(self.capacity, self.battery)
            self.reverse_route = cp.get("reverse_route") is True
            self.perfect = cp.get("perfect", 0) if type(cp.get("perfect")) is int else 0
            self.contract = cp.get("contract", 0) if cp.get("contract") in range(5) else 0
            self.locked = bool(cp.get("locked", self.leg or self.errors))
            rotors = cp.get("rotors")
            if (
                isinstance(rotors, list)
                and len(rotors) == 4
                and all(type(v) is int and 0 <= v <= 100 for v in rotors)
            ):
                self.rotors = rotors.copy()
        if self.expedition:
            self.aid = expedition.support(self)
        self.dock()

    def dock(self):
        m = self.mission
        name, _, self.level, _, _, wind, v, _ = m.port
        self.forecasts = {}
        self.no_flat = False
        from .navigation import telemetry

        self.pending = 0
        self.scanned = False
        self.bonus = 0
        self.daily_bonus = False
        self.special = self.extra_done = False
        self.max_assist, self.used_auto = self.assist, self.pilot_auto
        self.tug_clear = None
        self.instruments = False
        self.custom_rig = False
        self.payout = 4.5
        order = 1 - self.leg if self.reverse_route and self.leg < 2 else self.leg
        self.quick = False
        self.drop_job = self.analysis_job = None
        self.sensor_margin = 0.0
        self.osd = True
        self.cargo = m.manifest(order)
        if self.charter and order < 2:
            self.cargo = (0, 4)[(order + self.charter - 1) % 2]
        self.cfg = Config(speed=9, method="RK4", h=0.05, mass=MASS[self.cargo])
        self.phase = m.index * 0.8 + self.leg * 1.7
        self.wind = wind * (0.6 + 0.2 * self.choice) + self.leg * 0.4
        self.weather = Weather(
            (0, 0.4, 0.88)[m.sky],
            self.phase,
            (0.15, 1.1, 2.6)[m.sky] * self.choice / 2 * (0.7 if "Stabilizer" in self.gear else 1),
        )
        start = 63 + self.leg * 2 + (m.index % 3)
        if len(m.hazards(self.leg)) == 2:
            start = 74 + self.leg * 1.5 - 8 * v
        self.route = Lane(name, tuple(start + v * t for t in (0, 4, 8, 14)), self.wind, 0)
        self.hazards = m.hazards(self.leg)
        self.bin = (m.index + 2 * self.leg) % len(CARGO)
        self.mode = "dock"
        self.demo = self.auto = self.summary = self.hit = self.compare = False
        self.elapsed = self.fx = self.x = self.tilt = self.warning = 0.0
        self.release = None
        self.quality = ""
        self.diag = False
        self.crash = ""
        self.bump = 0
        self.passed = set()
        self.ship_v = v
        self.deadline = 8.6 if m.index == 1 else 9 if self.cargo == 3 else 10
        self.radius = 1.2 if m.index == 9 else 1.5
        self.rig = 1 if self.cargo in (0, 4) or m.index in (2, 11) else 0
        if self.rig == 1 and abs(self.wind) >= 3.6:
            self.rig = 2
        self.convoy = m.index in (3, 6, 11, 14, 17, 20, 23, 26, 29)
        self.order_ship = (m.index + order) % 2 if self.convoy else 0
        self.target = self.order_ship
        self.ship_name = ("Aruna", "Bima")[self.order_ship]
        self.base_deadline = self.deadline
        if self.expedition and m.index >= 3:
            self.weather = replace(self.weather, front=0.12 * self.choice * (1 + m.index // 9))
        if self.charter:
            self.weather = replace(self.weather, front=1.1 + 0.35 * self.choice)
        self.base_weather = self.weather
        dispatch.configure(self)
        self.lane_z = 6.0 * self.target
        self.time_scale = (0, 0.78, 0.89, 1.0)[self.choice] if self.gate else 1
        self.inertia = 0.0
        self.plan_h, self.plan_v = 16, 9
        preset = self.presets.get(f"{self.airframe}-{m.code}-{self.cargo}")
        if preset and self.airframe and self.owned & (1 << self.airframe):
            self.plan_h, self.plan_v, self.rig = preset
            self.cfg = replace(self.cfg, speed=self.plan_v, altitude=self.plan_h)
        self.medal = False
        self.tape = []
        self.ghost = None
        self.zone_entry = None
        self.zone_exit = None
        self.manual = False
        self.warning_text = ""
        self.load_time = 0.68 if "Pengait" in self.gear else 1.15
        self.seed_leg = (
            (self.daily or self.seed)
            + 100 * m.index
            + 31 * self.leg
            + self.choice
            + 37 * self.round
        )
        expedition.setup(self)
        self.sensor_wind, self.sensor_v = telemetry(self.seed_leg, self.wind, self.ship_v)
        rng = Random(self.seed_leg)
        self.shift = [rng.uniform(-0.65, 0.65) for _ in self.hazards]
        self.airlock = (1.7 + rng.uniform(0, 0.5)) if m.index in (6, 11, 17, 20, 23, 26, 29) else 0
        self.sensor_wait = 0
        self.sensor_tick = 0
        self.sensor_var = 0.04 / 12
        self.sensor_track = self.target
        self.turbulence = 0
        self.focus = 0
        self.fx = 0
        self.reason = ""
        self.steer(0, 0)
        self.prepare()
        if expedition.closing(self):
            expedition.operation(self)

    def voyage_key(self, k):
        enter = k in (pg.K_RETURN, pg.K_KP_ENTER)
        if self.mode == "board":
            if k == pg.K_i and f"{self.choice}-{self.cursor}" not in self.checkpoints:
                self.journey = not self.journey
                career.persist(self)
            elif k == pg.K_z:
                self.zoom = not self.zoom
            elif k == pg.K_TAB:
                self.select_region((region(self.cursor) + 1) % len(REGIONS))
            elif k == pg.K_PAGEUP:
                self.select_region((region(self.cursor) - 1) % len(REGIONS))
            elif k == pg.K_l:
                career.overlay(self, "company")
            elif k == pg.K_h:
                self.airframe = (self.airframe + 1) % 3
                career.persist(self)
            elif k == pg.K_b:
                career.overlay(self, "shop")
            elif k == pg.K_y:
                career.overlay(self, "badges")
            elif k == pg.K_n:
                self.seed = self.seed % 99 + 1
                career.persist(self)
            elif k == pg.K_d:
                ops.daily(self)
            elif k == pg.K_e:
                self.kits = 3
                self.endless = True
                self.round = 0
                self.begin(self.seed % 30)
            elif k == pg.K_ESCAPE:
                self.mode = "select"
                self.cursor = self.choice
            elif k in (pg.K_LEFT, pg.K_RIGHT, pg.K_UP, pg.K_DOWN):
                section = group(self.cursor)
                base, size = section.start, len(section)
                change = {
                    pg.K_LEFT: -1,
                    pg.K_RIGHT: 1,
                    pg.K_UP: -(size // 2),
                    pg.K_DOWN: size // 2,
                }[k]
                self.cursor = base + (self.cursor - base + change) % size
            elif (enter or k == pg.K_SPACE) and self.unlocked(self.cursor):
                self.begin(self.cursor)
            return
        if self.console or k == pg.K_v:
            return dispatch.key(self, k)
        if k == pg.K_n and self.mode == "dock":
            from .ports import choose

            return choose(self)
        if k == pg.K_h and self.mode == "run":
            self.osd = not self.osd
            return
        if k == pg.K_x and self.mode == "result" and not self.hit:
            ghost = (self.flight, self.release, self.lane_z) if self.release is not None else None
            payout, special = self.payout, self.special
            rig, v, h, target = self.rig, self.plan_v, self.plan_h, self.target
            self.dock()
            self.custom_rig = True
            self.payout, self.special = payout, special
            self.ghost = ghost
            self.plan_v, self.plan_h, self.target, self.rig = v, h, target, rig
            self.lane_z = 6.0 * target
            self.cfg = self.live = replace(self.live, speed=v, altitude=h)
            return
        if (
            k == pg.K_q
            and self.mode == "run"
            and self.mission.index == 4
            and not self.scanned
            and 9 <= self.x <= 35
        ):
            self.scanned = True
            return
        if k == pg.K_j and self.mode == "run":
            self.reason = "Darat darurat"
            self.crash = "emergency"
            self.left -= 1
            self.battery = max(0, self.battery - 3)
            self.spent += 3
            self.finish(False)
            return
        if k == pg.K_ESCAPE:
            if self.mode in ("run", "drop", "load", "manual", "charge") or self.endless:
                career.overlay(self, "exit")
                return
            idx = self.mission.index
            self.board(self.choice)
            self.cursor = idx
        elif k == pg.K_r:
            career.overlay(self, "restart")
        elif k == pg.K_p:
            career.overlay(self, "pause")
        elif self.paused:
            return
        elif k == pg.K_f and self.mode in ("dock", "ready"):
            self.special = not self.special
        elif (
            k == pg.K_u
            and self.mode == "dock"
            and self.convoy
            and not self.locked
            and not self.charter
        ):
            self.reverse_route = not self.reverse_route
            active, rate, v, h = self.special, self.payout, self.plan_v, self.plan_h
            self.dock()
            self.special, self.payout, self.plan_v, self.plan_h = active, rate, v, h
            self.cfg = self.live = replace(self.live, speed=v, altitude=h)
            self.target = self.order_ship
            self.lane_z = 6 * self.target
        elif k == pg.K_w and self.mode in ("dock", "ready") and self.rig == 2:
            self.custom_rig = True
            self.payout = {4.5: 3.5, 3.5: 5.5, 5.5: 4.5}[self.payout]
        elif k == pg.K_c and self.mode in ("dock", "ready"):
            self.custom_rig = True
            self.rig = (self.rig + 1) % 3
        elif k == pg.K_t and self.convoy and self.mode in ("ready", "dock", "run"):
            self.target = 1 - self.target
            if self.mode != "run":
                self.lane_z = 6.0 * self.target
        elif self.mode == "dock":
            if k == pg.K_y:
                expedition.choose_lane(self)
            elif k in (pg.K_b, pg.K_g):
                self.quick = k == pg.K_g
                if self.quick and (
                    self.battery >= 0.8 * self.capacity or self.hp <= 0 or min(self.rotors) == 0
                ):
                    self.warning_text = "Pakai servis penuh B atau langsung muat"
                    self.warning = 1.6
                    return
                if self.battery >= self.capacity and self.hp == 100 and min(self.rotors) == 100:
                    self.warning_text = "Baterai penuh dan rotor sehat."
                    self.warning = 1.5
                    return
                if self.endless:
                    if self.kits <= 0:
                        self.warning_text = "Servis habis. R ulangi atau Esc ke peta."
                        self.warning = 2
                        return
                    self.kits -= 1
                self.quick_count += int(self.quick)
                self.mode = "charge"
                self.fx = 0
                self.swaps += 1
            elif k in (pg.K_LEFT, pg.K_RIGHT):
                self.bin = (self.bin + (1 if k == pg.K_RIGHT else -1)) % len(CARGO)
            elif enter or k == pg.K_SPACE:
                if self.battery < self.minimum_power:
                    self.warning_text = "Daya rendah. Tekan B untuk ganti baterai."
                    self.warning = 2
                elif self.bin != self.cargo:
                    self.warning_text = "Peti salah. Cocokkan dengan manifest."
                    self.warning = 1.6
                else:
                    self.mode = "load"
                    self.fx = 0
        elif self.mode == "ready" and (enter or k == pg.K_SPACE):
            self.locked = True
            self.launch()
        elif self.mode == "run" and k == pg.K_SPACE:
            if (
                self.x < self.gate
                or self.restricted()
                or abs(self.lane_z - 6 * self.target) > 0.001
            ):
                self.warning = 0.8
            else:
                delivery.launch_load(self)
        elif k == pg.K_TAB and self.mode == "run":
            self.instruments = not self.instruments
        elif k == pg.K_TAB and self.release is not None:
            self.compare = not self.compare
        elif k == pg.K_f and self.mode in ("result", "win", "lose"):
            self.diag = not self.diag
            self.compare = False
        elif k == pg.K_m and self.mode == "result" and not self.crash:
            if not self.can_return_manual:
                self.warning = 2
                self.warning_text = "Daya terbatas. Enter untuk pulang otomatis."
                return
            # Manual menggantikan biaya otomatis. Checkpoint tetap aman jika dibatalkan.
            self.battery += self.return_cost
            self.spent -= self.return_cost
            self.mode = "manual"
            self.fx = 0
            self.back_h = self.live.altitude
            self.back_ok = True
            career.save_manual(self)
        elif enter and self.mode in ("win", "lose", "result"):
            if self.mode == "win":
                if self.daily:
                    self.board(self.choice)
                elif self.endless:
                    carry = self.score
                    self.begin((self.mission.index + 7) % 30)
                    self.score = self.level_score = carry
                    self.kits = min(4, self.kits + 1)
                elif self.mission.index in ENDS:
                    self.board(self.choice)
                else:
                    self.begin(self.mission.index + 1)
            elif self.mode == "lose":
                if self.endless:
                    self.board(self.choice)
                else:
                    self.begin(self.mission.index)
            else:
                self.mode = "return"
                self.fx = 0
                self.compare = False

    @property
    def can_return_manual(self):
        return not self.crash and (
            not self.endless
            or self.kits > 0
            or self.battery + self.return_cost >= self.minimum_power + 9
        )

    @property
    def minimum_power(self):
        return self.detour + (60 if self.mission.index == 8 else (55 if self.rig == 2 else 48))

    @property
    def gate(self):
        return (0, 21, 44)[len(self.hazards)]

    def voyage_mouse(self, x, y, click):
        from . import controls

        if click and self.console == "plan" and 318 <= y < 350 and 18 <= x < 113:
            return self.voyage_key(pg.K_r)
        if click and self.console == "plan" and self.route_tab and 128 <= y <= 159:
            return self.voyage_key(pg.K_b if x < 134 else pg.K_o)
        if click and self.console == "plan" and self.route_tab and 160 <= y < 278:
            return
        if click and self.console == "plan" and 250 <= y < 279 and x > 432:
            return self.voyage_key(pg.K_z if x < 531 else pg.K_o)
        if click and self.console == "plan" and 485 <= x <= 625 and 317 <= y <= 349:
            return self.voyage_key(pg.K_i)
        if click and controls.click(self, x, y):
            return
        if self.console:
            if click:
                if (
                    self.console == "replay"
                    and 32 <= x <= 606
                    and 200 <= y <= 220
                    and self.release is not None
                ):
                    self.replay_at = self.replay_end * (x - 32) / 574
                    self.replay_paused = True
                elif self.console == "plan" and 49 <= y <= 95 and 490 <= x < 624:
                    self.voyage_key(pg.K_LEFT if x < 550 else pg.K_RIGHT)
                elif self.console == "plan" and 144 <= y < 222 and 16 <= x < 624:
                    self.no_flat = False
                    self.rig = (y - 144) // 26
                    dispatch.refresh(self)
            return
        if click and self.mode == "dock" and expedition.BYPASS.collidepoint(x, y):
            return self.voyage_key(pg.K_y)
        if click and self.mode == "dock" and 15 <= x < 302 and 85 <= y < 113:
            return self.voyage_key(pg.K_n)
        if click and self.mode == "dock" and 362 <= x <= 615 and 169 <= y <= 196:
            return self.voyage_key(pg.K_f)
        if click and self.mode == "ready" and 22 <= x <= 577 and 298 <= y <= 316:
            return self.voyage_key(pg.K_f)
        if self.mode == "dock" and click and 321 <= y <= 347:
            if self.warning:
                return
            if 483 <= x <= 568:
                return self.voyage_key(pg.K_ESCAPE)
            if 316 <= x <= 464 and self.convoy and not self.locked and not self.charter:
                return self.voyage_key(pg.K_u)
            if 144 <= x <= 264:
                return self.voyage_key(pg.K_v)
            if 18 <= x <= 60:
                return self.voyage_key(pg.K_LEFT if x < 34 else pg.K_RIGHT)
            return
        if self.mode == "board":
            if click and expedition.SWITCH.collidepoint(x, y):
                return self.voyage_key(pg.K_i)
            if click and x >= 355 and 31 <= y <= 57:
                return self.voyage_key(pg.K_h)
            if click and 8 <= x <= 343 and 34 <= y <= 55:
                return self.voyage_key(pg.K_l)
            if click and REGION.collidepoint(x, y):
                return self.voyage_key(pg.K_TAB)
            for i in group(self.cursor):
                r = CELLS[i]
                if r.collidepoint(x, y):
                    self.cursor = i
                    if click:
                        self.voyage_key(pg.K_RETURN)
                    return
            if click and GO.collidepoint(x, y):
                self.voyage_key(pg.K_RETURN)
            if click:
                for rect, key, _ in NAV:
                    if rect.collidepoint(x, y):
                        return self.key(key)

        elif self.mode == "dock":
            for i, r in enumerate(BINS):
                if r.collidepoint(x, y):
                    self.bin = i
            if click and GO.collidepoint(x, y):
                self.voyage_key(pg.K_RETURN)
            if click and 241 <= y <= 270:
                if 17 <= x < 172:
                    return self.voyage_key(pg.K_c)
                if 317 <= x < 457:
                    return self.voyage_key(pg.K_g)
                if 177 <= x < 312:
                    return self.voyage_key(pg.K_b)
                if 462 <= x <= 618:
                    return self.voyage_key(pg.K_t if self.convoy else pg.K_p)
        elif click and self.mode in ("win", "result", "lose"):
            if y >= 325:
                for left, right, key, _ in result_actions(self):
                    if left <= x < right:
                        return self.voyage_key(key)
            elif 303 <= y < 325 and self.release is not None:
                self.voyage_key(pg.K_TAB)
            elif self.mode != "result" and 130 < x < 510 and 165 < y < 215:
                self.voyage_key(pg.K_f)

    def restricted(self):
        return self.airlock and self.airlock <= self.elapsed < self.airlock + 0.9

    def hazard(self, i):
        k = self.hazards[i]
        x, y = obstacle(k, i, self.elapsed)
        return x + self.shift[i], y + (0.38 * sin(self.elapsed * 2 + i) if k != "B" else 0)

    def voyage_tick(self, dt):
        self.warning = max(0, self.warning - dt)
        self.bump = max(0, self.bump - dt)
        if self.mode == "manual":
            career.return_tick(self, dt)
            return True
        if self.mode == "charge":
            self.fx += dt
            duration = 0.8 if self.quick else 1.6
            if self.fx >= duration:
                self.mode = "dock"
                self.battery = self.capacity * (0.80 if self.quick else 1)
                if not self.quick:
                    self.hp = 100
                    self.rotors = [100] * 4
                    self.temperature = 27.0
                self.fx = 0
                self.flight_seconds += duration
                career.checkpoint(self)
            return True
        if self.mode in ("dock", "load", "return"):
            self.fx += dt
            if self.mode == "load" and self.fx >= self.load_time:
                self.mode = "ready"
                self.fx = 0
            elif self.mode == "return" and self.fx >= 1.15:
                self.dock()
            return True
        if self.mode != "run":
            return False
        # Pertahankan langkah kecil untuk deteksi rintangan dan fokus membidik.
        while dt > 1e-9:
            d = min(dt, 1 / 30)
            dt -= d
            self.max_assist = max(self.max_assist, self.assist)
            self.used_auto |= self.pilot_auto
            dispatch.remember(self)
            delta = self.prediction.offset(self.route, self.elapsed)
            if self.x >= self.gate and abs(delta) < 8:
                # Sisakan waktu reaksi setelah penanda melewati pusat.
                rate = (
                    0.21
                    if self.choice == 3 and 0 < delta < self.radius
                    else (0, 0.28, 0.36, 0.42)[self.choice]
                )
                blend = min(1.0, (8 - abs(delta)) / 2)
                desired = 1 - (1 - rate) * blend * blend * (3 - 2 * blend)
            else:
                desired = (0, 0.78, 0.89, 1.0)[self.choice] if self.x < self.gate else 1
            from math import exp

            self.time_scale += (desired - self.time_scale) * (1 - exp(-d / 0.065))
            d *= self.time_scale
            previous = [self.hazard(i) for i in range(len(self.hazards))]
            x0, h0 = self.x, self.live.altitude
            self.elapsed += d
            self.flight_seconds += d
            self.lane_z += max(-5 * d, min(5 * d, 6 * self.target - self.lane_z))
            # Pada final malam, satu motor melemah di tengah lintasan bonus.
            if self.special and self.mission.index == 5 and self.x >= 23 and self.rotors[0] > 72:
                self.rotors[0] = 72
                self.warning_text = "Motor kiri 72%"
                self.warning = 1.4
            self.pilot(d)
            if self.expedition:
                expedition.check(self)
            if self.elapsed >= (self.sensor_tick + 1) * 0.2:
                from .navigation import sense

                sense(self)
            if self.save and int(self.elapsed) != int(self.elapsed - d):
                career.reserve(self)
            if (
                self.mission.index == 0
                and self.leg == 1
                and self.tug_clear is None
                and self.x >= 20
            ):
                self.tug_clear = self.elapsed >= 2.85 or self.live.altitude >= 19
            if delivery.aim_ready(self):
                if self.zone_entry is None:
                    self.zone_entry = self.elapsed
            elif self.zone_entry is not None and self.zone_exit is None:
                self.zone_exit = self.elapsed
            for i, kind in enumerate(self.hazards):
                x, y = self.hazard(i)
                from .ports import crossing

                ox, oy = previous[i]
                fraction = crossing(kind, x0 - ox, h0 - oy, self.x - x, self.live.altitude - y)
                if fraction is not None:
                    self.impact_time = self.elapsed - d + d * fraction
                    if i in self.passed:
                        continue
                    self.passed.add(i)
                    impact = (self.live.speed**2 + self.live.climb**2) / 81
                    loss = round(
                        (20 if "Rangka" in self.gear else 34)
                        * min(2, max(0.6, impact))
                        * (0.8 + 0.25 * self.live.mass)
                    )
                    rotor = (i * 2 + int(y > self.live.altitude)) % 4
                    self.rotors[rotor] = max(0, self.rotors[rotor] - loss)
                    self.hp = max(0, self.hp - loss)
                    self.bump = 0.7
                    if self.hp and (
                        abs(y - self.live.altitude) < 0.42
                        and kind != "B"
                        or kind == "B"
                        and abs(y - self.live.altitude) > 1.2
                    ):
                        self.streak = 0
                        self.tilt = 22
                        self.battery = max(0, self.battery - 4)
                        self.spent += 4
                        continue
                    if kind == "B" and self.mission.index in (6, 9):
                        kind = "D"
                    if kind == "M" and self.mission.index in (2, 8, 11):
                        kind = "C"
                    self.crash = kind
                    self.reason = {
                        "D": "Drone! Ubah ketinggian",
                        "C": "Crane! Terbang tinggi",
                        "B": "Burung! Naik atau turun",
                        "K": "Kabel! Terbang rendah",
                        "M": "Tiang! Terbang tinggi",
                    }[kind]
                    break
            if self.battery <= 0:
                self.crash = "power"
                self.reason = "Baterai habis"
            elif self.elapsed >= self.deadline:
                self.reason = "Waktu habis. Cek zona di V"
            if self.reason:
                self.left -= 1
                self.finish(False)
                break
            if self.lesson:
                from .lesson import checkpoint

                checkpoint(self)
                if self.waiting:
                    break
            if (
                self.pilot_auto
                and self.x >= self.gate
                and not self.restricted()
                and abs(self.lane_z - 6 * self.target) < 0.001
                and delivery.aim_ready(self)
                and abs(self.prediction.offset(self.route, self.elapsed)) < 0.22
            ):
                delivery.launch_load(self)
                break
        return True

    def settle(self, hit):
        self.warning = 0
        self.fx = 0
        self.streak = self.streak + 1 if hit else 0
        self.errors += int(not hit)
        self.leg += int(hit)
        self.score += max(0, self.streak - 1) * 10
        self.mode = "result"
        ops.bonus(self, hit)
        career.score_leg(self, hit)
        if self.leg == self.mission.total:
            self.victory()
        else:
            self.remaining()
        self.medal = hit and self.medal
        career.finish_leg(self, hit)

    def victory(self):
        self.mode = "win"
        self.rating = (
            1
            + int(self.errors <= 1)
            + int(self.errors == 0 and self.score - self.level_score >= 85 * self.leg)
        )
        key = self.mission.code
        if not self.endless and not self.daily:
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

    def remaining(self):
        if self.left < self.mission.total - self.leg or (
            self.endless and not self.kits and self.battery < self.minimum_power + 6
        ):
            self.mode = "lose"
        if self.mode == "result":
            # Simpan biaya pulang sebelum pemain bisa keluar lewat peta atau X.
            self.return_cost = min(6, self.battery)
            self.battery -= self.return_cost
            self.spent += self.return_cost
