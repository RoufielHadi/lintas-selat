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
        self.bg.play(-1)
        self.motor.play(-1)

    def sync(self, g):
        if not self.ok:
            return
        active = not g.muted and not g.paused
        flying = g.mode in ("run", "drop", "return", "manual")
        self.bg.set_volume(g.volume / 10 * (0.23 if flying else 0.52) if active else 0)
        self.motor.set_volume(
            g.volume / 10 * (0.19 + g.live.speed * 0.009) if flying and active else 0
        )
        if active and self.last and self.last != g.mode:
            k = "hit" if g.hit else "miss"
            if g.mode not in ("win", "lose", "result"):
                k = "drop" if g.mode == "drop" else "click"
            if g.mode in ("load", "win"):
                k = g.mode
            if g.mission and g.mode in ("result", "lose") and g.crash:
                self.sfx["load"].set_volume(g.volume / 10)
                self.sfx["load"].play()
            self.sfx[k].set_volume(g.volume / 10)
            self.sfx[k].play()
        self.last = g.mode
