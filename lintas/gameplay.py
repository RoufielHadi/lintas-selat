"""Alur permainan dan kendali terbang."""

from dataclasses import replace
from math import hypot, pi
from random import Random

import pygame as pg

from . import career, delivery, dispatch, express, horizon
from .menus import BACK, MAIN_RECTS, MODE_RECTS, PAGES, SOUND
from .model import (
    RADIUS,
    ROUTES,
    STEPS,
    TOLS,
    Config,
    Weather,
    contact,
    optimal_release,
    probability,
    simulate,
    wind_samples,
)
from .runtime import record
from .view import draw
from .voyage import Voyage, load_stars


class Game(Voyage):
    def __init__(self, save=False, *, desktop=False):
        self.desktop = desktop
        self.rotor_phase = 0.0
        self.lesson = 0
        self.academy = False
        self.course = 0
        self.save = save
        career.init(self)
        self.mission = None
        self.stars = load_stars() if save else {}
        self.clock = 0.0
        self.mode = "menu"
        self.cursor = self.choice = 0
        self.hover = (-1, -1)
        self.running = True
        self.muted = self.paused = self.hit = False

    def start(self, choice=0, seed=None):
        self.mission = None
        self.expedition = False
        self.endless = False
        self.choice = choice
        self.adventure = choice != 0
        self.rng = Random(seed if self.adventure else 42)
        self.cfg = Config()
        self.region = 0
        self.level, self.left, self.score = 0, (8, 8, 6, 4)[choice], 0
        self.battery = 100.0
        self.history = []
        self.guide = choice < 3
        self.gust = choice >= 2
        self.new_pass()

    def new_pass(self):
        self.mode, self.paused, self.compare = "ready", False, False
        self.elapsed, self.release, self.fx = 0.0, None, 0.0
        self.route = ROUTES[3 * self.region + self.level]
        self.auto = False
        self.trigger = 2.625
        self.hit = self.demo = False
        self.reason = ""
        self.steer(0, 0)
        self.tilt = 0.0
        self.phase = 0.0
        self.summary = False
        self.x = 0.0
        if self.adventure:
            shift = self.rng.uniform(-3, 3)
            self.route = replace(
                self.route, positions=tuple(p + shift for p in self.route.positions)
            )
            self.phase = self.rng.uniform(0, 2 * pi)
        self.weather = Weather(
            (0, 0, 0.45, 0.95)[self.choice],
            self.phase,
            self.route.gust * 0.55 if self.choice == 3 else 0,
        )
        self.wind = self.route.wind
        self.prepare()

    def prepare(self):
        self.live = self.cfg
        self.flight = simulate(self.cfg, self.route.wind)
        self.estimated = optimal_release(self.route, self.flight)
        self.nominal = contact(self.cfg, self.route.wind)
        self.best = optimal_release(self.route, self.nominal)
        self.samples = wind_samples(self.route, self.flight) if not self.adventure else []
        self.prediction = self.flight
        self.chart = []

    def configure(self, k):
        cfg = self.cfg
        if k in (pg.K_LEFT, pg.K_RIGHT):
            self.cfg = replace(
                cfg, speed=max(8, min(14, cfg.speed + (1 if k == pg.K_RIGHT else -1)))
            )
        elif k in (pg.K_UP, pg.K_DOWN):
            self.cfg = replace(
                cfg, altitude=max(12, min(24, cfg.altitude + (1 if k == pg.K_UP else -1)))
            )
        elif k == pg.K_m:
            self.cfg = replace(cfg, method="RK4" if cfg.method == "Euler" else "Euler")
        elif k == pg.K_e:
            self.cfg = replace(cfg, h=STEPS[(STEPS.index(cfg.h) + 1) % len(STEPS)])
        elif k == pg.K_b:
            self.cfg = replace(cfg, tol=TOLS[(TOLS.index(cfg.tol) + 1) % len(TOLS)])
        elif k == pg.K_q:
            self.cfg = replace(cfg, quadratic=not cfg.quadratic)
        elif k == pg.K_v and not self.adventure:
            self.cfg = replace(cfg, field=not cfg.field, chute=True)
        elif k == pg.K_c:
            self.cfg = replace(cfg, chute=not cfg.chute, field=False)
        elif k == pg.K_g and not self.adventure:
            self.gust = not self.gust
        else:
            return
        self.prepare()

    def steer(self, horizontal, vertical):
        self.throttle, self.lift = (
            (0, 0) if self.lesson and not self.academy else (horizontal, vertical)
        )

    def launch(self):
        self.mode = "run"
        if self.gust:
            amp = self.route.gust
            rng = self.rng if self.adventure else Random(700 + self.left - 1)
            self.wind += rng.uniform(-amp, amp)

        # Input dan gambar pertama diproses sebelum pembaruan fisika berikutnya.
        if self.mission:
            self.battery -= self.detour
            self.spent += self.detour
            self.start_charge = self.battery
            self.max_assist = self.assist
            self.used_auto = self.pilot_auto
            self.predict_campaign()
            dispatch.remember(self)
            career.reserve(self)

    def predict_campaign(self):
        self.prediction = delivery.trace(self, h=0.04 if "Navigasi" in self.gear else 0.08)

    def drop(self):
        self.release = self.elapsed
        self.left -= 1
        args = (self.wind, self.weather, self.release, self.x)
        self.flight = contact(self.live, *args)
        self.chart = [simulate(replace(self.live, method=m), *args) for m in ("Euler", "RK4")]
        self.prediction = self.chart[int(self.live.method == "RK4")]
        self.chart_errors = [q.error for q in self.chart]
        self.mode = "drop"

    def key(self, k):
        if self.mode == "lab" and k not in (pg.K_s, pg.K_F11):
            if k == pg.K_ESCAPE:
                if self.lab.teacher:
                    return self.lab.key(pg.K_d)
                if self.lab.comparing:
                    self.lab.comparing=False
                    return
                self.mode = "menu"
                self.lab = None
                return
            return self.lab.key(k)
        if self.mode == "menu" and not self.overlay and k == pg.K_l:
            from .lab import Lab

            self.lab = Lab()
            self.mode = "lab"
            return
        if getattr(self, "drop_job", None):
            if k in (pg.K_p, pg.K_ESCAPE):
                self.after_release = k
            return
        from . import lesson

        if self.mode in ("world", "rescue") and k not in (pg.K_s, pg.K_F11):
            return horizon.key(self, k)
        if not self.overlay and self.mode in ("menu", "board"):
            if k == pg.K_w:
                return horizon.enter(self)
            if self.mode == "board" and k == pg.K_r and self.unlocked(self.cursor):
                return horizon.begin(self, self.cursor)
            if self.mode == "menu" and k == pg.K_c and horizon.latest(self):
                d, i = horizon.latest(self)
                self.board(d)
                return self.begin(i)
        if self.academy:
            return express.key(self, k)
        if self.mode == "academy":
            if k == pg.K_ESCAPE:
                self.mode = "menu"
            elif k in (pg.K_RETURN, pg.K_SPACE):
                express.train(self)
            elif k in (pg.K_LEFT, pg.K_RIGHT, pg.K_UP, pg.K_DOWN):
                self.course = (
                    self.course + {pg.K_LEFT: -1, pg.K_RIGHT: 1, pg.K_UP: -2, pg.K_DOWN: 2}[k]
                ) % 6
            return
        if not self.overlay and self.mode == "menu" and k == pg.K_a:
            self.mode = "academy"
            return
        if self.lesson and k not in (pg.K_F11, pg.K_s):
            return lesson.key(self, k)
        if not self.overlay and self.mode in ("menu", "select") and k == pg.K_t:
            return lesson.start(self)
        if self.overlay:
            career.menu_key(self, k)
            if self.mission and self.mode == "run":
                self.max_assist = max(self.max_assist, self.assist)
                self.used_auto |= self.pilot_auto
            return
        if k == pg.K_F11:
            self.fullscreen = not self.fullscreen
            return
        if k == pg.K_o and self.mode in ("menu", "board", "select"):
            career.overlay(self, "settings")
            return
        if (
            k == pg.K_TAB
            and self.mode in ("drop", "result")
            and not self.mission
            and not self.adventure
        ):
            career.award(self, 6)
            career.persist(self)
        enter = k in (pg.K_RETURN, pg.K_KP_ENTER)
        if k == pg.K_s:
            self.muted = not self.muted
            return
        if self.mode == "board" or self.mission:
            self.voyage_key(k)
            return
        if self.mode == "select" and k == pg.K_k and self.cursor:
            self.start(self.cursor)
            self.cursor = 0
            return
        if self.mode in ("menu", "select"):
            if k in (pg.K_DOWN, pg.K_UP):
                self.cursor = (self.cursor + (1 if k == pg.K_DOWN else -1)) % 4
            elif enter or k == pg.K_SPACE:
                if self.mode == "select":
                    if self.cursor:
                        self.board(self.cursor)
                        return
                    self.start(self.cursor)
                    self.cursor = 0
                elif self.cursor == 3:
                    self.running = False
                else:
                    self.mode = ("select", "help", "about")[self.cursor]
            elif k == pg.K_ESCAPE:
                if self.mode == "menu":
                    self.running = False
                else:
                    self.mode, self.cursor = "menu", 0
        elif self.mode in PAGES or k == pg.K_ESCAPE:
            if enter or k == pg.K_ESCAPE:
                self.mode, self.paused = "menu", False
        elif k == pg.K_r:
            region = self.region
            self.start(self.choice)
            if region:
                self.key(pg.K_l)
        elif k == pg.K_p and self.mode in ("run", "drop"):
            self.paused = not self.paused
        elif self.paused:
            return
        elif k == pg.K_h and self.choice < 3:
            self.guide = not self.guide
        elif self.mode == "ready":
            if k == pg.K_l and not self.history:
                self.region = 1 - self.region
                self.new_pass()
            elif k == pg.K_a and not self.adventure:
                self.auto = True
                self.trigger = min(self.estimated, 7.999)
                self.launch()
            elif k == pg.K_d and self.level == self.region == 0 and not self.adventure:
                self.demo = True
                self.launch()
            elif enter:
                self.launch()
            else:
                self.configure(k)
        elif self.mode == "drop" and k == pg.K_TAB:
            self.compare = not self.compare
        elif self.mode == "run" and k == pg.K_SPACE and not (self.demo or self.auto):
            self.drop()
        elif self.mode in ("result", "win", "lose"):
            if k == pg.K_TAB and self.release is not None:
                self.compare = not self.compare
                self.summary = False
            elif k == pg.K_f:
                self.summary = not self.summary
                self.compare = False
            elif enter:
                if self.mode == "result":
                    self.level += int(self.hit)
                    self.new_pass()
                else:
                    self.mode = "menu"

    def mouse(self, x, y, click):
        if self.mode == "lab":
            from .lab import BACK as LAB_BACK

            if click:
                if not self.lab.teacher and LAB_BACK.collidepoint(x, y):
                    return self.key(pg.K_ESCAPE)
                return self.lab.click(x, y)
            return
        from . import lesson
        from .menus import CLASSIC, SETTINGS, SHORTCUTS, TRAIN

        if getattr(self, "drop_job", None):
            return
        self.hover = x, y
        if click and not self.overlay:
            if self.mode == "menu":
                for rect, key, _ in SHORTCUTS:
                    if rect.collidepoint(x, y) and (key != pg.K_c or horizon.latest(self)):
                        return self.key(key)
            elif self.mode == "select":
                if TRAIN.collidepoint(x, y):
                    return lesson.start(self)
                if self.cursor and CLASSIC.collidepoint(x, y):
                    return self.key(pg.K_k)
        if self.mode in ("world", "rescue"):
            return horizon.mouse(self, x, y, click)
        if click and not self.overlay:
            if self.mode == "board" and (self.zoom or (243 <= x < 349 and 34 <= y <= 55)):
                return self.key(pg.K_z)
            if self.mode == "board":
                if pg.Rect(473, 6, 74, 24).collidepoint(x, y):
                    return self.key(pg.K_w)
                if pg.Rect(551, 6, 80, 24).collidepoint(x, y):
                    return self.key(pg.K_r)
        if self.mode == "academy":
            if click and pg.Rect(461, 294, 115, 28).collidepoint(x, y):
                return self.key(pg.K_ESCAPE)
            for i in range(6):
                if pg.Rect(62 + 263 * (i % 2), 103 + 46 * (i // 2), 251, 39).collidepoint(x, y):
                    self.course = i
                    if click:
                        express.train(self)
            return
        if self.academy:
            if click and not self.console and 34 <= y <= 57 and 8 <= x <= 321:
                self.key(pg.K_ESCAPE)
            elif self.console:
                self.voyage_mouse(x, y, click)
                if self.console == "plan" and self.engineer:
                    self.seen_engineer = True
            elif click and self.course == 5 and not self.passed_course and 238 <= y <= 346:
                self.key(pg.K_v)
            elif click and not self.passed_course and self.course == 0 and self.mode == "dock":
                lesson.mouse(self, x, y, click)
            elif click and y > 277:
                if self.passed_course or self.mode in ("win", "lose", "result"):
                    self.key(pg.K_RETURN)
                elif self.course == 3:
                    if 314 <= y < 345 and (20 <= x < 164 or 175 <= x < 346):
                        self.key(pg.K_c if x < 170 else pg.K_w)
                elif self.course in (1, 4) and 314 <= y < 345 and (20 <= x < 116 or 126 <= x < 222):
                    self.aim_height = 19.3 if x < 122 else 12.7
                elif self.course in (2, 4) and 236 <= x < 350 and 314 <= y < 345:
                    self.key(pg.K_SPACE)
            return
        if self.lesson:
            return lesson.mouse(self, x, y, click)
        if self.overlay:
            idx = (y - 66) // (24 if self.overlay == "settings" else 31)
            gap = 24 if self.overlay == "settings" else 31
            if 138 <= x < 502 and 0 <= idx < len(career.options(self)) and (y - 66) % gap < gap - 3:
                self.tab = idx
                if click:
                    self.key(
                        pg.K_LEFT
                        if self.overlay == "settings" and idx in (0, 4, 6, 7, 8) and 325 <= x < 381
                        else pg.K_RETURN
                    )
            return
        if self.mode == "menu" and click and SETTINGS.collidepoint(x, y):
            self.key(pg.K_o)
            return
        if self.mode == "board" or self.mission:
            self.voyage_mouse(x, y, click)
            return
        if click and self.mode == "menu" and SOUND.collidepoint(x, y):
            self.key(pg.K_s)
            return
        if click and self.mode in ("select", *PAGES) and BACK.collidepoint(x, y):
            self.key(pg.K_ESCAPE)
            return
        if self.mode not in ("menu", "select"):
            return
        for i, rect in enumerate(MAIN_RECTS if self.mode == "menu" else MODE_RECTS):
            if rect.collidepoint(x, y):
                self.cursor = i
                if click:
                    self.key(pg.K_RETURN)
                return

    def pilot(self, dt):
        if not self.adventure:
            self.x = self.elapsed * self.cfg.speed
            return
        # Sub-langkah kecil agar akselerasi dan konsumsi energi stabil pada FPS rendah.
        while dt > 0:
            d = min(dt, 1 / 120)
            wear = (100 - self.hp) / 100 if self.mission else 0
            v = self.live.speed
            control = self.throttle
            if self.mission:
                self.inertia += (self.throttle - self.inertia) * min(1, 9 * d)
                control = self.inertia * (0.7 + 0.003 * min(self.rotors))
            u = max(
                6,
                min(
                    18,
                    v
                    + (5 if self.mission and "Motor" in self.gear else 4)
                    * (1 - 0.45 * wear)
                    * (0.8 if self.mission and self.temperature > 62 else 1)
                    * control
                    * d,
                ),
            )
            if self.mission and self.expedition:
                from . import expedition

                t = self.elapsed - dt + d / 2
                u = max(6, min(18, u + d * expedition.wind_accel(self, v, t)))
                expedition.swing(self, (u - v) / d, v, t, d)
            self.x += (v + u) * d / 2
            initial_climb = climb = self.live.climb
            acc, rate = (14, 4.5) if self.mission else (8, 3)
            acc *= (1 - 0.4 * wear) * ((1, 1.22, 0.84)[self.airframe] if self.mission else 1)
            climb += max(-acc * d, min(acc * d, rate * self.lift - climb))
            h = max(10, min(24, self.live.altitude + d * climb))
            if h in (10, 24):
                climb = 0.0
            bias = (
                (self.rotors[0] + self.rotors[2] - self.rotors[1] - self.rotors[3]) * 0.04
                if self.mission
                else 0
            )
            self.tilt += (control * 11 + bias - self.wind * 0.55 - self.tilt) * d * 6
            self.live = replace(self.live, speed=u, altitude=h, climb=climb)
            old = self.battery
            self.battery = max(
                0.0,
                self.battery
                - d * (2 + 0.013 * u * u + 0.6 * abs(climb) + 0.5 * abs(self.throttle)),
            )
            if self.mission:
                # Integrasi trapesium untuk daya dengan muatan dan angin depan.
                def power(speed, vertical, moment):
                    return delivery.power(
                        speed,
                        self.cfg.mass,
                        self.wind + self.weather.breeze(moment),
                        vertical,
                        self.throttle,
                    )

                begin = self.elapsed - dt
                p0 = power(v, initial_climb, begin)
                p1 = power(u, climb, begin + d)
                draw = d * (p0 + p1) / 2 * (1 + 0.3 * wear)
                if self.mission.index == 8:
                    draw *= 1.27
                from .ports import thermal_step

                thermal_step(self, draw / d, d)
                self.spent += draw
                self.battery = max(0, old - draw)
            dt -= d
        if self.mission:
            self.predict_campaign()
        elif self.guide:
            self.prediction = simulate(self.live, self.wind, self.weather, self.elapsed, self.x)

    def update(self, dt):
        if self.mode == "lab":
            return self.lab.update(dt)
        delivery.poll_analysis(self)
        job = getattr(self, "drop_job", None)
        if job:
            if not job.done():
                return
            delivery.apply_release(self, job.result())
            key = getattr(self, "after_release", None)
            self.after_release = None
            if key:
                self.key(key)
            return
        if self.mode == "world":
            self.clock += dt
            return
        if self.mode == "rescue":
            held = pg.key.get_pressed()
            return horizon.step(self, dt, int(held[pg.K_RIGHT]) - int(held[pg.K_LEFT]))
        if self.mode == "academy":
            self.clock += dt
            return
        if self.academy:
            if self.mode == "run" and self.aim_height is not None:
                delta = self.aim_height - self.live.altitude
                self.steer(0, 1 if delta > 0.35 else -1 if delta < -0.35 else 0)
            express.progress(self)
            if self.passed_course:
                return
        if self.paused:
            return
        if self.console:
            dispatch.poll(self)
            if self.console == "plan" and self.pending:
                self.pending = max(0, self.pending - dt)
                if not self.pending:
                    dispatch.refresh(self)
            if self.console == "practice":
                if self.sandbox.mode in ("run", "drop"):
                    self.sandbox.update(dt)
                else:
                    self.sandbox.fx += dt
            elif self.console == "replay" and not self.replay_paused:
                self.replay_at = min(self.replay_end, self.replay_at + dt * self.replay_speed)
            return
        if self.lesson and self.waiting:
            return
        self.clock += dt
        if self.mission:
            rpm = (
                max(0, 1 - 2 * self.fx)
                if self.crash
                else 1 + 0.045 * self.live.climb + 0.04 * self.live.mass
            )
            self.rotor_phase += dt * rpm
        if self.mission and self.voyage_tick(dt):
            return
        if self.mode == "run":
            before = self.elapsed
            self.elapsed = min(self.trigger if self.demo or self.auto else 8.0, before + dt)
            self.pilot(self.elapsed - before)
            if (self.auto or self.demo) and self.elapsed >= self.trigger:
                self.drop()
                dt = max(0, dt - (self.elapsed - before))
            elif self.elapsed >= 8 or self.battery <= 0:
                self.left -= 1
                self.reason = "Baterai habis" if self.battery <= 0 else "Melewati batas 8 detik"
                self.finish(False)
                return
            else:
                return
        if self.mode == "drop":
            end = self.release + self.flight.t
            self.elapsed = min(end, self.elapsed + dt)
            if self.elapsed >= end:
                if self.mission:
                    if getattr(self, "analysis_job", None):
                        return
                    return delivery.arrival(self)
                self.offset = self.flight.offset(self.route, self.release)
                self.finish(abs(self.offset) <= RADIUS)
        elif self.mode in ("result", "win", "lose"):
            self.fx += dt

    def finish(self, hit):
        self.hit = hit
        self.fx = 0
        self.radial = (
            hypot(self.offset, self.flight.lateral)
            if self.mission and self.release is not None
            else abs(self.offset)
            if self.release is not None
            else 0.0
        )
        points = (
            100 - round(50 * self.radial / (self.radius if self.mission else RADIUS)) if hit else 0
        )
        self.score += points
        self.history.append(
            (
                self.level + 3 * self.region,
                self.release,
                self.offset if self.release is not None else None,
                points,
            )
        )
        if self.mission:
            if self.lesson and not hit and self.release is not None:
                dispatch.review(self)
            self.settle(hit)
            return
        self.mode = (
            "win"
            if hit and self.level == 2
            else "lose"
            if self.battery <= 0 or (not hit and not self.left)
            else "result"
        )
        self.best_score, self.saved = self.score, False
        if self.mode != "result":
            if self.save:
                self.best_score, self.saved = record(
                    ("Simulation", "Easy", "Medium", "Hard")[self.choice]
                    + (" Selatan" if self.region else ""),
                    self.score,
                )
            self.summary = True
            self.compare = False

    def chance(self):
        return probability(self.flight.offset(self.route, self.elapsed), self.samples)

    def draw(self, c):
        if self.mode == "lab":
            return self.lab.draw(c)
        if self.mode in ("world", "rescue"):
            return horizon.draw(self, c)
        if self.mode == "academy":
            return express.academy(self, c)
        if self.console:
            return dispatch.draw(self, c)
        draw(self, c)
        if self.lesson:
            from . import lesson

            if self.academy:
                express.coach(self, c)
            else:
                lesson.draw(self, c)
        if self.overlay:
            from .visual import overlay

            overlay(self, c)
