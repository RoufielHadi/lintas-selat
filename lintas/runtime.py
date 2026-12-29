"""Audio sintetis lokal dan rekor per mode, tanpa layanan eksternal."""

import json
import os
from array import array
from math import sin, tau
from pathlib import Path
from random import Random

import pygame as pg

from .ports import low_power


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
    "traffic": "target",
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
        self.custom_music = False
        import sys

        root = (
            Path(sys.executable).parent
            if getattr(sys, "frozen", False)
            else Path(__file__).resolve().parents[1]
        )
        for folder in [root, root.parent] if root.name.lower() == "dist" else [root]:
            try:
                path = folder / "assets" / "sound" / "tema.wav"
                if path.is_file() and path.stat().st_size < 60000000:
                    track = pg.mixer.Sound(str(path))
                    if track.get_length() > 0:
                        self.bg = track
                        self.custom_music = True
                        break
            except (OSError, pg.error):
                continue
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
        # Benturan disusun dari resonansi pendek dan transien derau.
        from math import exp

        def noise():
            return rng.uniform(-1, 1)

        def impact(t):
            return (sin(tau * 121 * t) + 0.6 * sin(tau * 337 * t)) * exp(-11 * t) + noise() * exp(
                -43 * t
            )

        def splash(t):
            return noise() * (0.55 + 0.24 * sin(47 * t)) * exp(-3 * t) + 0.65 * sin(
                tau * (210 - 135 * t) * t
            ) * exp(-9 * t)

        self.sfx.update(
            deck=sound(0.65, impact),
            water=sound(1.5, splash),
            low=sound(0.45, lambda t: sin(tau * 918 * t) * max(0, 1 - (t % 0.23) * 8)),
            crash=sound(
                0.9,
                lambda t: (
                    impact(t)
                    + noise() * exp(-4 * t)
                    + 0.4 * sin(tau * (740 - 420 * t) * t) * exp(-6 * t)
                ),
            ),
            canopy=sound(0.46, lambda t: noise() * sin(6.82 * t) ** 3 * 0.7),
            ready=sound(0.20, lambda t: impact(t % 0.11) * exp(-10 * (t % 0.11))),
            target=sound(0.38, lambda t: sin(tau * (940 - 150 * t) * t) * exp(-9 * t)),
            thunder=sound(
                2.3,
                lambda t: (
                    (sin(tau * 49 * t + 2 * sin(41 * t)) + 0.2 * noise())
                    * exp(-2 * t)
                    * (1 + 0.5 * sin(29 * t))
                ),
            ),
            horn=sound(
                1.4, lambda t: (sin(tau * 111 * t) + 0.4 * sin(tau * 166 * t)) * sin(2.24 * t) ** 2
            ),
        )
        self.thrust = sound(
            1,
            lambda t: (
                0.42 * sin(tau * 135 * t) * (1 + 0.4 * sin(tau * 24 * t)) + 0.2 * sin(tau * 271 * t)
            ),
        )
        self.harbor_mark = None
        self.weather_mark = None
        self.duck = 0
        extra = external_fx()
        # Ombak non-musikal: dua lapisan derau tersaring dan amplop pasang.
        if "ocean" not in extra:
            foam = Random(116)
            low = mid = 0.0

            def surf(t):
                nonlocal low, mid
                z = foam.uniform(-1, 1)
                low += 0.021 * (z - low)
                mid += 0.19 * (z - mid)
                pulse = 0.5 + 0.5 * sin(tau * t / 4 + 0.6 * sin(tau * t / 12))
                return (
                    (low * 2 + mid * 0.35 + z * 0.08 * pulse)
                    * (0.36 + 0.6 * pulse)
                    * min(1, t * 24, (12 - t) * 24)
                )

            extra["ocean"] = sound(12, surf)
        self.external_servo = "winch" in extra
        extra.setdefault(
            "winch",
            sound(
                1, lambda t: 0.5 * sin(tau * 367 * t + sin(tau * 13 * t)) + 0.3 * sin(tau * 110 * t)
            ),
        )
        extra.setdefault(
            "rain", sound(2, lambda t: noise() * (0.48 + 0.22 * sin(tau * 3 * t) ** 12))
        )
        extra.setdefault(
            "storm",
            sound(
                3, lambda t: noise() * (0.64 + 0.23 * sin(tau * t / 3)) + 0.3 * sin(tau * 53 * t)
            ),
        )
        self.servo = (
            {
                v: sound(
                    1,
                    lambda t: (
                        0.38 * sin(tau * round(365 * v / 4.5) * t + sin(tau * 11 * t))
                        + 0.22 * sin(tau * round(105 * v / 4.5) * t)
                    ),
                )
                for v in (3.5, 5.5)
            }
            if not self.external_servo
            else {}
        )
        # Transien di pelabuhan mengikuti aktivitas tiap lokasi.
        self.sfx["gull"] = sound(
            0.65,
            lambda t: (
                0.5 * sin(tau * (1240 * t - 430 * t * t) + 1.1 * sin(40 * t)) * sin(4.83 * t) ** 3
            ),
        )
        self.sfx["gantry"] = sound(
            0.85, lambda t: 0.45 * impact(t) + (0.28 * impact(t - 0.29) if t > 0.29 else 0)
        )
        self.sfx["chain"] = sound(0.56, lambda t: 0.18 * impact(t % 0.11) * exp(-4 * t))
        self.sfx["brake"] = sound(0.21, lambda t: impact(t) * exp(-15 * t))
        self.sfx["accept"] = sound(0.39, lambda t: impact(t % 0.19) * exp(-9 * (t % 0.19)) * 0.55)
        self.sfx["radio_open"] = sound(
            0.21, lambda t: 0.25 * noise() * exp(-16 * t) + 0.13 * sin(tau * 816 * t) * exp(-22 * t)
        )
        self.sfx["reel"] = sound(0.44, lambda t: impact(t % 0.073) * exp(-6 * t) * 0.4)
        self.sfx["wake"] = sound(
            1.25, lambda t: (0.25 * noise() + 0.15 * sin(180 * t)) * sin(2.51 * t) ** 2
        )
        self.sfx.update(
            traffic=sound(0.44, lambda t: sin(tau * (540 + 730 * t) * t) * sin(7.14 * t) ** 2),
            pump=sound(
                1.6, lambda t: sin(tau * 78 * t) * (0.4 + 0.2 * sin(17 * t)) * sin(1.963 * t) ** 2
            ),
            rigging=sound(
                0.84, lambda t: (impact(t % 0.28) * 0.5 + noise() * 0.13) * sin(3.74 * t) ** 2
            ),
        )
        # Hembusan selain ombak, amplop tanpa klik saat loop berulang.
        wind_rng = Random(792)
        smooth = 0.0

        def airflow(t):
            nonlocal smooth
            smooth += 0.08 * (wind_rng.uniform(-1, 1) - smooth)
            return smooth * (0.8 + 0.2 * sin(tau * t)) * min(1, t * 30, (2 - t) * 30)

        self.air = sound(2, airflow)
        self.motor = extra.pop("motor", self.motor)
        # Crossfade ke rekaman rotor yang sama pada 125% laju putar.
        self.fast_motor = None
        if isinstance(self.motor, pg.mixer.Sound) and self.motor.get_length() <= 4:
            raw = array("h", self.motor.get_raw())
            frames = len(raw) // channels
            # FIR binomial sebelum interpolasi 5:4. Gunakan tetangga periodik di batas loop.
            fast = array("h")
            for j in range(frames * 4 // 5):
                k, f = divmod(j * 5, 4)
                for ch in range(channels):
                    a = raw[(k - 1) % frames * channels + ch]
                    b = raw[k * channels + ch]
                    d = raw[(k + 1) % frames * channels + ch]
                    e = raw[(k + 2) % frames * channels + ch]
                    fast.append(((4 - f) * (a + 2 * b + d) + f * (b + 2 * d + e)) // 16)
            if fast:
                self.fast_motor = pg.mixer.Sound(buffer=fast)
        self.loops = {
            key: extra.pop(key) for key in ("ocean", "rain", "storm", "winch") if key in extra
        }
        self.sfx.update(extra)
        self.seen = set()
        self.servo[4.5] = self.loops["winch"]
        pg.mixer.set_num_channels(max(24, pg.mixer.get_num_channels()))
        for sound in (
            self.bg,
            self.air,
            self.motor,
            self.thrust,
            *([self.fast_motor] if self.fast_motor else []),
            *self.loops.values(),
            *[v for k, v in self.servo.items() if k != 4.5],
        ):
            sound.set_volume(0)
            channel = sound.play(-1)
            if sound is self.motor:
                self.rotor_channel = channel
            if sound is self.fast_motor:
                self.fast_channel = channel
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
                    return "traffic"
            if (
                low_power(g)
                and prev["battery"] > 0.24 * getattr(g, "capacity", 100)
                and "low" not in self.announced
            ):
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
        fx = g.volume * getattr(g, "effects", 10) / 100
        ambient = g.volume * getattr(g, "ambient", 10) / 100
        music = g.volume * getattr(g, "music", 10) / 100
        # Dinamika musik mengikuti cuaca dan kedekatan target.
        pressure = (g.mode == "rescue" and g.state == "fly") or (
            flying and g.mission and getattr(g, "sky", g.mission.sky) == 2
        )
        desired = 1.27 if pressure else 0.83 if g.mode in ("dock", "ready") else 1.0
        self.dynamics = getattr(self, "dynamics", 1.0) * 0.94 + desired * 0.06
        self.bg.set_volume(
            music
            * self.dynamics
            * (0.25 if self.custom_music else 1)
            * (
                0.08
                if pg.time.get_ticks() < self.duck or (flying and low_power(g))
                else 0.23
                if flying or g.mode == "rescue"
                else 0.52
            )
            if active
            else 0
        )
        load = (
            min(
                1,
                max(
                    0,
                    0.15
                    + 0.11 * getattr(g.live, "climb", 0)
                    + 0.2 * getattr(g.live, "mass", 1)
                    + 0.16 * abs(getattr(g, "throttle", 0)),
                ),
            )
            if flying
            else 0
        )
        self.thrust.set_volume(fx * load * 0.52 if active else 0)
        self.motor.set_volume(
            fx * (0.19 + g.live.speed * 0.009) * (1 - 0.45 * load) if flying and active else 0
        )
        at_sea = bool(g.mission) and (
            flying or g.mode in ("ready", "dock", "load", "charge", "result")
        )
        sky = getattr(g, "sky", g.mission.sky) if at_sea else 0
        if at_sea and getattr(g, "charter", 0) and 2 < g.elapsed < 8:
            sky = max(1, sky)
        if at_sea:
            from .voyage import region

            area = region(g.mission.index)
            ambient *= (0.96, 0.84, 0.7, 0.88, 1.0, 0.92)[area] * (
                0.88 + 0.12 * sin(g.clock * 0.73 + area)
            )
            if active and low_power(g):
                ambient *= 0.48
        levels = {
            "winch": 0.42 if g.mission and g.mode == "drop" and g.rig == 2 else 0,
            "ocean": (0.12 + 0.03 * sky + 0.012 * min(5, abs(getattr(g, "wind", 0))))
            if at_sea
            else 0,
            "rain": 0.20 if sky == 1 else 0,
            "storm": 0.25 if sky == 2 else 0,
        }
        if flying and active and getattr(self, "rotor_channel", None):
            pan = max(-0.55, min(0.55, (getattr(g, "x", 0) - 32) / 72))
            if g.mode == "return":
                pan = -pan
            rotors = getattr(g, "rotors", [100] * 4)
            wobble = (100 - min(rotors)) * 0.003 * (1 + sin(31 * getattr(g, "clock", 0)))
            self.rotor_channel.set_volume(
                (1 - max(0, pan)) * (1 - wobble), (1 + min(0, pan)) * (1 - wobble * 0.65)
            )
        airspeed = 0.0
        if g.mode == "rescue":
            from .horizon import gust

            airspeed = abs(g.rv / 6 - gust(g, g.time))
        elif flying and g.mission and hasattr(g, "weather"):
            airspeed = abs(g.live.speed - g.wind - g.weather.breeze(g.elapsed))
        self.air.set_volume(ambient * min(0.72, airspeed * 0.035) if active else 0)
        if g.mode == "rescue":
            levels["ocean"] = 0.19 + 0.055 * sin(g.time * (0.6 + 0.05 * (g.site % 5)))
            if getattr(self, "rotor_channel", None):
                pan = (g.rx - 320) / 460
                self.rotor_channel.set_volume(1 - max(pan, 0), 1 + min(pan, 0))
            if g.op == "Badai" or g.stage > 1:
                sky = 2
                levels["storm"] = 0.23
            levels["winch"] = (
                0.32 if g.op != "Pendaratan" and 0 < g.hold < 1 and g.state == "fly" else 0
            )
            levels["rain"] = 0.22 if g.op == "Badai" or g.stage > 1 else 0
            self.motor.set_volume(
                fx * (0.23 + 0.001 * abs(g.rv)) if active and g.state == "fly" else 0
            )
        if self.fast_motor:
            mix = (
                max(0, min(0.72, 0.05 + load * 0.6 + abs(getattr(g, "rv", 0)) * 0.004))
                if active and (flying or g.mode == "rescue")
                else 0
            )
            volume = self.motor.get_volume()
            self.fast_motor.set_volume(volume * mix)
            self.motor.set_volume(volume * (1 - mix))
            if self.fast_channel:
                pan = (
                    (g.rx - 320) / 440
                    if g.mode == "rescue"
                    else max(-0.55, min(0.55, (getattr(g, "x", 0) - 32) / 72))
                )
                self.fast_channel.set_volume(1 - max(pan, 0), 1 + min(pan, 0))
        if sky == 2:
            levels["rain"] = 0.12
        clock = g.time if g.mode == "rescue" else getattr(g, "clock", 0)

        def play_at(name, vol, pan):
            if not active or not vol:
                return
            clip = self.sfx[name]
            clip.set_volume(vol)
            ch = clip.play()
            if ch:
                ch.set_volume(1 - max(0, pan), 1 + min(0, pan))

        if self.last != g.mode:
            self.seen.clear()
            if self.last == "drop" and getattr(g, "rig", None) == 2:
                play_at("brake", fx * 0.65, 0)

        def once(name, vol, pan):
            if name not in self.seen:
                self.seen.add(name)
                play_at(name, vol, pan)

        if g.mode == "rescue" and active and not g.brief:
            pan = (g.rx - 320) / 440
            current = (g.armed, g.stops, g.bounce > 0, g.signal)
            old = getattr(self, "rescue_event", (False, 0, False, ""))
            if g.stops > old[1]:
                play_at("accept", fx * 0.84, pan)
            elif g.bounce and not old[2] or g.signal == "Rem perlahan" and old[3] != g.signal:
                play_at("brake", fx * 0.85, pan)
                self.duck = pg.time.get_ticks() + 550
            elif g.armed and not old[0]:
                play_at("reel" if g.op != "Pendaratan" else "radio_open", fx * 0.72, pan)
            self.rescue_event = current
            period = 5 + g.site % 4
            mark = (g.site, int(clock // period))
            if self.harbor_mark != mark and clock % period > 2:
                self.harbor_mark = mark
                play_at(
                    ("wake", "gull", "chain")[(mark[1] + g.site) % 3],
                    ambient * 0.48,
                    0.6 if mark[1] % 2 else -0.6,
                )
        if sky == 2 and self.weather_mark != int(clock // 6) and 1.3 <= clock % 6 < 1.55:
            self.weather_mark = int(clock // 6)
            play_at("thunder", ambient * 0.48, 0.45)
        if g.mission:
            if (
                g.mode == "run"
                and getattr(g.mission, "index", -1) == 0
                and getattr(g, "leg", 0) == 1
                and getattr(g, "x", 0) > 9
            ):
                once("horn", ambient * 0.28, 0.5)
            if g.mode in ("win", "result") and g.hit and getattr(g, "fx", 0) > 0.65:
                once("accept", fx * 0.8, 0.22)
            if g.mode == "win" and getattr(g, "fx", 0) > 1.55:
                once("horn", ambient * 0.31, 0.28)
        if at_sea and active:
            if g.mode == "run":
                from .ports import radio

                msg = radio(g)
                if msg and msg != getattr(self, "last_msg", ""):
                    play_at("radio_open", fx * 0.32, -0.25)
                self.last_msg = msg
                if g.x >= 34:
                    once("horn", ambient * 0.25, 0.55)
            if g.mode == "ready":
                once("radio_open", fx * 0.42, -0.18)
            if g.mode == "drop" and g.rig == 2:
                once("reel", fx * 0.6, 0.2)
            if g.mode == "run" and getattr(g, "x", 0) > 28:
                once("wake", ambient * 0.65, 0.60)
            port = getattr(g.mission, "index", 0)
            period = 8 + port % 5
            mark = (port, int(clock // period))
            if mark != self.harbor_mark and 2.2 <= clock % period <= 2.38:
                self.harbor_mark = mark
                from .locality import SITES

                event = SITES[port][2]
                play_at(event, ambient * 0.32, 0.52 if mark[1] % 2 else -0.52)
            from .locality import SITES, passage

            phase = passage(port, clock)
            if 0.38 < phase < 0.42 and getattr(self, "passing", None) != port:
                self.passing = port
                boat = SITES[port][0]
                play_at(
                    {
                        "pinisi": "rigging",
                        "tanker": "pump",
                        "ferry": "horn",
                        "sar": "radio_open",
                    }.get(boat, "wake"),
                    ambient * 0.39,
                    -0.24,
                )
            if phase > 0.55:
                self.passing = None
            if g.mode == "charge":
                if g.fx >= 0.25:
                    once("brake", fx * 0.46, -0.25)
                if g.fx >= (0.60 if getattr(g, "quick", False) else 1.20):
                    once("chain", fx * 0.46, 0.12)
                if g.fx >= (0.73 if getattr(g, "quick", False) else 1.46):
                    once("accept", fx * 0.5, -0.15)
            if g.mode == "load" and getattr(g, "fx", 0) >= getattr(g, "load_time", 1) * 0.62:
                once("chain", fx * 0.65, 0)
        rate = getattr(g, "payout", 4.5)
        for speed, servo in self.servo.items():
            if speed != 4.5:
                servo.set_volume(
                    fx * levels["winch"] * (rate / 4.5) if active and rate == speed else 0
                )
        if rate != 4.5 and rate in self.servo:
            levels["winch"] = 0
        for key, sound in self.loops.items():
            sound.set_volume(levels[key] * (fx if key == "winch" else ambient) if active else 0)
        if g.mode != "drop":
            self.deployed = False
        elif g.mission and g.rig == 1 and g.elapsed - g.release >= 0.32 and not self.deployed:
            self.deployed = True
            if active and "canopy" in self.sfx:
                self.sfx["canopy"].set_volume(fx)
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
                    fx
                    * 10
                    * (0.085 if cue in ("aim", "low", "traffic", "denied", "bump") else 0.05)
                )
                if cue in ("low", "traffic", "denied", "aim", "bump"):
                    self.duck = tick + 550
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
                    if key == "deck":
                        sound = (
                            "brake",
                            "water",
                            "gantry",
                            "brake",
                            "chain",
                            "radio_open",
                            "reel",
                        )[g.cargo]
                        play_at(sound, fx * 0.25, 0.18)
                    if key in self.sfx:
                        self.sfx[key].set_volume(
                            fx * min(1, 0.43 + getattr(g.flight, "energy", 30) / 95)
                        )
                        ch = self.sfx[key].play()
                        pan = max(-0.8, min(0.8, getattr(g, "offset", 0) / 22))
                        if ch:
                            ch.set_volume(1 - max(0, pan), 1 + min(0, pan))
                        if k != "win":
                            self.last = g.mode
                            return
            self.sfx[k].set_volume(fx)
            self.sfx[k].play()
        self.last = g.mode
