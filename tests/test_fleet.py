"""Uji geometri, respons drone dan pemilihan berkas audio."""

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import MagicMock, patch

from test_voyage import load, pg, shot, start

from lintas.delivery import contact_at, launch_load, station, trace
from lintas.runtime import external_fx


class FleetTests(TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()

    def test_lane(self):
        g = start(1)
        g.begin(3)
        x, _, _ = station(g, 0, 2)
        self.assertEqual([contact_at(g, x, z, 2)[2] for z in (0, 3, 6)], [0, None, 1])
        self.assertNotEqual(station(g, 0, 2)[2], station(g, 1, 2)[2])
        load(g)
        g.elapsed = 6
        g.x = 54
        g.rig = 2
        launch_load(g)
        g.update(0.85)
        shot(g, "konvoi41")

    def test_winch(self):
        g = start(3)
        g.begin(7)
        load(g)
        g.rig = 2
        p = trace(g, h=0.01)
        self.assertLess(abs(p.distance - trace(g, h=0.005).distance), 0.005)
        self.assertGreater(max(abs(s[0] - s[6]) for s in p.states), 0.25)
        self.assertGreater(max(abs(s[4]) for s in p.states), 0.001)
        for i, (x, y, _, _, z, _, a) in enumerate(p.states):
            self.assertAlmostEqual(
                (x - a) ** 2 + (g.live.altitude + 1 - y) ** 2 + z * z,
                (1 + 4.5 * i * p.h) ** 2,
                places=7,
            )

    def test_damage(self):
        def run(hp):
            g = start(1)
            g.begin(0)
            load(g)
            g.hp = hp
            g.steer(1, 1)
            g.pilot(0.2)
            return g.live.speed, g.live.climb, g.battery

        for a, b in zip(run(50), run(100)):
            self.assertLess(a, b)

    def test_wav(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            self.assertEqual(external_fx(folder), {})
            (folder / "foley.wav").touch()
            (folder / "deck.wav").touch()
            with (
                patch("lintas.runtime.pg.mixer.get_init", return_value=(8, -16, 1)),
                patch("lintas.runtime.pg.mixer.Sound") as loader,
            ):
                reel = MagicMock()
                reel.get_length.return_value = 8
                reel.get_raw.return_value = bytes(range(128))
                deck = MagicMock()
                deck.get_length.return_value = 1
                loader.side_effect = [reel, 1, 2, 3, 4, deck]
                self.assertEqual(external_fx(folder), dict(deck=deck, water=2, crash=3, canopy=4))
                self.assertEqual(loader.call_args_list[3].kwargs["buffer"], bytes(range(64, 96)))
            self.assertEqual(external_fx(folder), {})

    def test_sound_pack(self):
        import wave

        from lintas.runtime import CUES, PACK

        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            with wave.open(str(folder / (PACK + ".wav")), "wb") as wav:
                wav.setparams((2, 2, 48000, 0, "NONE", "NONE"))
                wav.writeframes(bytes(44 * 48000 * 4))
            sounds = external_fx(folder)
            self.assertEqual(set(sounds), set(CUES))
            for key, (begin, end) in CUES.items():
                self.assertAlmostEqual(sounds[key].get_length(), end - begin, places=2)

    def test_sound_events(self):
        from types import SimpleNamespace as State

        from lintas.runtime import CUES, Audio

        sounds = {k: MagicMock() for k in CUES}
        with patch("lintas.runtime.external_fx", return_value=sounds.copy()):
            audio = Audio()
        g = State(
            mission=State(sky=1, index=0),
            clock=1,
            charter=0,
            x=5,
            temperature=27,
            battery=85,
            restricted=lambda: False,
            ship_name="Aruna",
            cargo=0,
            live=State(speed=9),
            mode="ready",
            hit=False,
            muted=False,
            paused=False,
            volume=8,
            rig=1,
            release=1,
            elapsed=1,
            crash="",
            flight=State(surface="Dek"),
        )

        def step(mode):
            g.mode = mode
            audio.sync(g)

        step("ready")
        step("load")
        step("run")
        self.assertGreater(sounds["rain"].set_volume.call_args.args[0], 0)
        step("drop")
        sounds["canopy"].play.assert_not_called()
        g.elapsed = 1.4
        step("drop")
        step("drop")
        sounds["canopy"].play.assert_called_once()
        step("win")
        g.rig = 2
        g.mission.sky = 2
        step("drop")
        for key in ("ocean", "storm", "motor", "winch"):
            self.assertGreater(sounds[key].set_volume.call_args.args[0], 0)
        g.paused = True
        step("drop")
        for key in ("ocean", "storm", "motor", "rain", "winch"):
            sounds[key].set_volume.assert_called_with(0)
        g.paused = False
        g.flight.surface = "Laut"
        step("result")
        step("run")
        g.crash = "K"
        step("lose")
        g.mission = None
        step("run")
        step("result")
        g.hit = True
        step("run")
        step("result")
        for k in CUES:
            self.assertTrue(sounds[k].play.called, k)
        pg.mixer.stop()

    def test_detail_wav(self):
        import wave

        from lintas.runtime import DETAIL, external_fx

        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            with wave.open(str(folder / "detail.wav"), "wb") as wav:
                wav.setparams((2, 2, 48000, 0, "NONE", "NONE"))
                wav.writeframes(bytes(14 * 48000 * 4))
            clips = external_fx(folder)
            self.assertEqual(set(clips), set(DETAIL))
            for key, (begin, end) in DETAIL.items():
                self.assertAlmostEqual(clips[key].get_length(), end - begin, places=3)

    def test_detail_triggers(self):
        from lintas.runtime import DETAIL, Audio

        g = start(1)
        g.begin(0)
        effects = {key: MagicMock() for key in DETAIL}
        with patch("lintas.runtime.external_fx", return_value=effects.copy()):
            a = Audio()

        def sync(mode):
            g.mode = mode
            a.sync(g)

        sync("board")
        g.cursor += 1
        sync("board")
        sync("dock")
        a.next_click = 0
        for key in ("bin", "rig", "target", "warning"):
            setattr(g, key, getattr(g, key) + 1)
            sync("dock")
        sync("charge")
        sync("dock")
        sync("ready")
        sync("run")
        g.battery = 22
        sync("run")
        g.bump = 0.7
        sync("run")
        g.compare = True
        sync("run")
        with patch("lintas.delivery.aim_ready", return_value=True):
            g.assist = 0
            sync("run")
            effects["aim"].play.assert_not_called()
            g.assist = 2
            sync("run")
            sync("run")
            effects["aim"].play.assert_called_once()
        sync("return")
        for key in DETAIL:
            self.assertTrue(effects[key].play.called, key)
        pg.mixer.stop()

    def test_aim_lock(self):
        from lintas.delivery import aim_ready

        g = start(1)
        g.begin(0)
        load(g)
        g.update(0.05)
        g.x = 60
        g.prediction = MagicMock(lateral=0.0, energy=1.0, t=2)
        g.prediction.offset.return_value = g.radius - 0.01
        self.assertFalse(aim_ready(g))
        g.prediction.offset.return_value = g.radius - 0.11
        self.assertTrue(aim_ready(g))
        g.prediction.lateral = 0.5
        self.assertFalse(aim_ready(g))
        g.prediction.lateral = 0
        g.prediction.energy = 500
        self.assertFalse(aim_ready(g))
        g.prediction.energy = 1
        g.rig = 2
        g.battery = 3
        self.assertFalse(aim_ready(g))
