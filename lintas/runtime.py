"""Audio sintetis lokal dan rekor per mode, tanpa layanan eksternal."""

import json
import os
from array import array
from math import sin, tau
from pathlib import Path
from random import Random

import pygame as pg


def record(key, score, path=None):
    path = path or Path(os.getenv("LOCALAPPDATA") or Path.home()) / "LintasSelat" / "records.json"
    try:
        data = json.loads(path.read_text(encoding="utf8"))
        if not isinstance(data, dict) or not isinstance(data.get(key, 0), int):
            data = {}
    except (ValueError, OSError):
        data = {}
    best = max(data.get(key, 0), score)
    data[key] = best
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data), encoding="utf8")
        tmp.replace(path)
    except OSError:
        return best, False
    return best, True


# Batas waktu dalam detik sesuai susunan rekaman dari Sound.
CUES = {
    "deck": [0, 2],
    "water": [2, 4],
    "crash": [4, 6],
    "canopy": [6, 8],
    "load": [8, 10],
    "drop": [10, 12],
    "click": [12, 13],
    "hit": [13, 14],
    "miss": [14, 15],
    "win": [15, 17],
    "motor": [17, 22],
    "winch": [22, 26],
    "ocean": [26, 32],
    "rain": [32, 37],
    "storm": [37, 44],
}
PACK = "music-44s-030d585caebd"


DETAIL = {
    "selector": [0, 0.6],
    "manifest": [0.6, 1.4],
    "rig": [1.4, 2.3],
    "target": [2.3, 3.3],
    "denied": [3.3, 4],
    "service": [4, 5.5],
    "ready": [5.5, 6.5],
    "launch": [6.5, 8],
    "aim": [8, 8.6],
    "low": [8.6, 9.6],
    "bump": [9.6, 10.5],
    "returning": [10.5, 12],
    "dock": [12, 13],
    "chart": [13, 14],
}
DETAIL_PACK = "music-14s-e94627ae39b0"
# Gunakan klip bawaan bila WAV opsional belum tersedia.
BACKUP = {
    "selector": "click",
    "manifest": "click",
    "target": "click",
    "rig": "click",
    "denied": "miss",
    "service": "load",
    "ready": "click",
    "launch": "click",
    "aim": "click",
    "low": "miss",
    "bump": "miss",
    "returning": "click",
    "dock": "click",
    "chart": "click",
}


def external_fx(folder=None):
    """Prioritas tertinggi untuk WAV satuan di samping aplikasi."""
    import sys

    mixer = pg.mixer.get_init()
    if not mixer:
        return {}
    rate, fmt, channels = mixer
    stride = rate * channels * (abs(fmt) // 8)
    if folder is None:
        root = (
            Path(sys.executable).parent
            if getattr(sys, "frozen", False)
            else Path(__file__).resolve().parents[1]
        )
        if root.name.lower() == "dist":
            return {
                **external_fx(root.parent / "assets" / "sound"),
                **external_fx(root / "assets" / "sound"),
            }
        folder = root / "assets" / "sound"
    effects = {}
    for key in ("foley", PACK, "selat", DETAIL_PACK, "detail", *CUES, *DETAIL):
        file = folder / (key + ".wav")
        try:
            if not file.is_file() or file.stat().st_size > 10000000:
                continue
            clip = pg.mixer.Sound(str(file))
            if key in CUES or key in DETAIL:
                if clip.get_length() > 0:
                    effects[key] = clip
                continue
            small = key in (DETAIL_PACK, "detail")
            duration = 14 if small else 8 if key == "foley" else 44
            if abs(clip.get_length() - duration) > 0.01:
                continue
            raw = clip.get_raw()
            for name, (start, end) in (DETAIL if small else CUES).items():
                if end <= duration:
                    effects[name] = pg.mixer.Sound(
                        buffer=raw[
                            round(start * rate) * (stride // rate) : round(end * rate)
                            * (stride // rate)
                        ]
                    )
        except (pg.error, OSError, ValueError):
            continue
    return effects


class Audio:
    """Sintesis nada, deru rotor dan percikan dalam PCM mono 16 bit."""

    def __init__(self):
        self.ok = bool(pg.mixer.get_init())
        self.last = None
        if not self.ok:
            return
        rate, fmt, channels = pg.mixer.get_init()
        if fmt != -16:
            self.ok = False
            return
        rng = Random(31)

        def sound(duration, fn):
            buf = array("h")
            for i in range(round(rate * duration)):
                sample = int(7000 * fn(i / rate))
                for _ in range(channels):
                    buf.append(sample)
            return pg.mixer.Sound(buffer=buf)

        notes = (220, 330, 440, 494, 392, 330, 294, 196, 220, 330, 523, 494, 440, 392, 330, 294)

        def music(t):
            f = notes[int(t * 4) % 16]
            return (
                0.25 * sin(tau * f * t) + 0.12 * sin(tau * 2 * f * t) + 0.15 * sin(tau * f * t / 2)
            ) * (1 - t * 4 % 1)

        self.bg = sound(4, music)
        self.motor = sound(
            1,
            lambda t: (
                (0.35 * sin(tau * 91 * t) + 0.2 * sin(tau * 183 * t))
                * (1 + 0.4 * sin(tau * 17 * t))
            ),
        )
        self.sfx = {
            "drop": sound(0.25, lambda t: sin(tau * (720 - 970 * t) * t) * (1 - 4 * t)),
            "hit": sound(
                0.48,
                lambda t: sin(tau * (523, 659, 784)[min(2, int(t / 0.16))] * t) * (1 - t / 0.48),
            ),
            "miss": sound(
                0.42, lambda t: (rng.uniform(-1, 1) + 0.4 * sin(tau * 84 * t)) * (1 - t / 0.42) ** 2
            ),
            "load": sound(
                0.35, lambda t: sin(tau * (330 if t < 0.18 else 495) * t) * max(0, 1 - t / 0.35)
            ),
            "win": sound(
                0.88,
                lambda t: (
                    sin(tau * (523, 659, 784, 1047)[min(3, int(t / 0.22))] * t) * (1 - t / 0.88)
                ),
            ),
            "click": sound(0.07, lambda t: 0.5 * sin(tau * 560 * t) * (1 - t / 0.07)),
        }
        extra = external_fx()
        self.motor = extra.pop("motor", self.motor)
        self.loops = {
            key: extra.pop(key) for key in ("ocean", "rain", "storm", "winch") if key in extra
        }
        self.sfx.update(extra)
        pg.mixer.set_num_channels(max(16, pg.mixer.get_num_channels()))
        for sound in (self.bg, self.motor, *self.loops.values()):
            sound.set_volume(0)
            sound.play(-1)
        self.deployed = False
        self.previous = {}
        self.announced = set()
        self.next_click = 0

    def detail(self, g):
        """Satu isyarat saat nilai berubah. Peringatan penerbangan hanya sekali per sorti."""
        now = {
            k: getattr(g, k, 0)
            for k in ("cursor", "bin", "rig", "target", "compare", "warning", "bump", "battery")
        }
        prev, self.previous = self.previous, now
        if self.last != g.mode:
            if g.mode == "run":
                self.announced.clear()
            return None
        if now["warning"] > prev["warning"]:
            return "denied"
        if now["bump"] > prev["bump"]:
            return "bump"
        if now["compare"] != prev["compare"]:
            return "chart"
        if g.mode == "run" and g.mission:
            if getattr(g, "scanned", False) and "sonar" not in self.announced:
                self.announced.add("sonar")
                return "target"
            if getattr(g.mission, "index", -1) in (6, 9) and "traffic" not in self.announced:
                if any(
                    kind == "B" and 0 < g.hazard(i)[0] - g.x < 10
                    for i, kind in enumerate(g.hazards)
                ):
                    self.announced.add("traffic")
                    return "low"
            if now["battery"] < 24 <= prev["battery"] and "low" not in self.announced:
                self.announced.add("low")
                return "low"
            if getattr(g, "assist", 0) and not g.pilot_auto and "aim" not in self.announced:
                from .delivery import aim_ready

                if aim_ready(g):
                    self.announced.add("aim")
                    return "aim"
        for attr, key in (
            ("target", "target"),
            ("rig", "rig"),
            ("bin", "manifest"),
            ("cursor", "selector"),
        ):
            if now[attr] != prev[attr]:
                return key
        return None

    def sync(self, g):
        if not self.ok:
            return
        active = not g.muted and not g.paused
        flying = g.mode in ("run", "drop", "return", "manual")
        self.bg.set_volume(g.volume / 10 * (0.23 if flying else 0.52) if active else 0)
        self.motor.set_volume(
            g.volume / 10 * (0.19 + g.live.speed * 0.009) if flying and active else 0
        )
        at_sea = bool(g.mission) and (
            flying or g.mode in ("ready", "dock", "load", "charge", "result")
        )
        sky = getattr(g, "sky", g.mission.sky) if at_sea else 0
        levels = {
            "winch": 0.42 if g.mission and g.mode == "drop" and g.rig == 2 else 0,
            "ocean": 0.14 if at_sea else 0,
            "rain": 0.20 if sky == 1 else 0,
            "storm": 0.25 if sky == 2 else 0,
        }
        for key, sound in self.loops.items():
            sound.set_volume(levels[key] * g.volume / 10 if active else 0)
        if g.mode != "drop":
            self.deployed = False
        elif g.mission and g.rig == 1 and g.elapsed - g.release >= 0.32 and not self.deployed:
            self.deployed = True
            if active and "canopy" in self.sfx:
                self.sfx["canopy"].set_volume(g.volume / 10)
                self.sfx["canopy"].play()
        if not active:
            for effect in self.sfx.values():
                effect.stop()
        cue = self.detail(g)
        if cue and active:
            tick = pg.time.get_ticks()
            if cue not in ("selector", "manifest") or tick >= self.next_click:
                self.next_click = tick + 90
                clip = self.sfx.get(cue, self.sfx[BACKUP[cue]])
                clip.set_volume(
                    g.volume * (0.085 if cue in ("aim", "low", "denied", "bump") else 0.05)
                )
                clip.play()
        if active and self.last and self.last != g.mode:
            k = "hit" if g.hit else "miss"
            if g.mode not in ("win", "lose", "result"):
                k = "drop" if g.mode == "drop" else "click"
            if g.mode in ("load", "win"):
                k = g.mode
            if g.mission:
                event = {
                    "charge": "service",
                    "ready": "ready",
                    "run": "launch",
                    "return": "returning",
                    "dock": "dock",
                }.get(g.mode)
                if event:
                    k = event if event in self.sfx else BACKUP[event]
            if g.mission and g.mode in ("result", "lose", "win"):
                if g.crash == "emergency":
                    k = "dock" if "dock" in self.sfx else "click"
                elif g.crash:
                    k = "crash" if "crash" in self.sfx else "miss"
                elif self.last == "drop":
                    key = "water" if g.flight.surface == "Laut" else "deck"
                    if key in self.sfx:
                        self.sfx[key].set_volume(g.volume / 10)
                        self.sfx[key].play()
                        if k != "win":
                            self.last = g.mode
                            return
            self.sfx[k].set_volume(g.volume / 10)
            self.sfx[k].play()
        self.last = g.mode
