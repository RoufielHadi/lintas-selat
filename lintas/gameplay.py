"""Pengendali misi, menu dan tampilan simulasi."""

from dataclasses import replace
from math import cos, sin
from random import Random

import pygame as pg

from .art import (
    DECK,
    GOLD,
    INK,
    MINT,
    RED,
    WHITE,
    box,
    drone,
    line,
    panel,
    parcel,
    sea,
    ship,
    title,
    txt,
)
from .model import (
    RADIUS,
    ROUTES,
    STEPS,
    TOLS,
    Config,
    optimal_release,
    probability,
    simulate,
    wind_samples,
)

MENU = ("Main", "How to Play", "About", "Exit")
PAGES = {
    "help": [
        ("01   Siapkan drone", "Kiri/kanan mengatur laju. Atas/bawah mengatur tinggi."),
        ("02   Enter untuk terbang", "Perhatikan jarak kapal dan indikator waktu pelepasan."),
        ("03   Spasi untuk melepas", "Paket mewarisi laju drone. Bidik zona hijau ±1,5 m."),
        ("04   Antarkan tiga paket", "Tersedia 8 paket. Enter mengulang rute atau lanjut."),
        ("Kontrol tambahan", "H bantuan   P jeda   Tab hasil   Esc menu   R ulang"),
        ("Saat persiapan", "M metode   E langkah   B toleransi   G hembusan acak"),
    ],
    "about": [
        ("Lintas Selat   /   Drone Delivery", "Simulasi logistik maritim untuk Komputasi Numerik."),
        ("Pengembang", "Roufiel Hadi   •   Teknik Informatika, POLBAN"),
        ("Fisika", "Biseksi mencari waktu jatuh. Euler/RK4 menghitung jarak."),
        ("Navigasi", "Interpolasi posisi kapal dan optimasi waktu dengan Newton."),
        ("Risiko", "Monte Carlo menaksir peluang saat angin berubah."),
        ("Referensi", "Morales (2011), Sikorski (1982), Yang dkk. (2026)."),
    ],
}


class Game:
    def __init__(self):
        self.clock = 0.0
        self.mode = "menu"
        self.cursor = 0
        self.running = True
        self.paused = False

    def start(self):
        self.cfg = Config()
        self.level, self.left, self.score = 0, 8, 0
        self.guide, self.gust = True, False
        self.prepare()

    def prepare(self):
        self.mode, self.paused, self.compare = "ready", False, False
        self.elapsed, self.release, self.fx = 0.0, None, 0.0
        self.route = ROUTES[self.level]
        self.flight = simulate(self.cfg, self.route.wind)
        self.best = optimal_release(self.route, self.flight)
        self.samples = wind_samples(self.route, self.flight)
        self.hit = False
        self.demo = False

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
        elif k == pg.K_g:
            self.gust = not self.gust
        self.prepare()

    def drop(self):
        self.release = self.elapsed
        self.left -= 1
        if self.gust:
            amp = self.route.gust
            wind = self.route.wind + Random(700 + self.left).uniform(-amp, amp)
            self.flight = simulate(self.cfg, wind)
        self.mode = "drop"

    def key(self, k):
        enter = k in (pg.K_RETURN, pg.K_KP_ENTER)
        if self.mode == "menu":
            if k in (pg.K_DOWN, pg.K_UP):
                self.cursor = (self.cursor + (1 if k == pg.K_DOWN else -1)) % 4
            elif enter or k == pg.K_SPACE:
                if self.cursor == 0:
                    self.start()
                elif self.cursor == 3:
                    self.running = False
                else:
                    self.mode = ("", "help", "about")[self.cursor]
            elif k == pg.K_ESCAPE:
                self.running = False
        elif self.mode in PAGES or k == pg.K_ESCAPE:
            if enter or k == pg.K_ESCAPE:
                self.mode = "menu"
                self.paused = False
        elif k == pg.K_r:
            self.start()
        elif k == pg.K_p and self.mode in ("run", "drop"):
            self.paused = not self.paused
        elif self.paused:
            return
        elif k == pg.K_h:
            self.guide = not self.guide
        elif self.mode == "ready":
            if k == pg.K_d and self.level == 0:
                self.demo = True
                self.mode = "run"
            elif enter:
                self.mode = "run"
            else:
                self.configure(k)
        elif self.mode == "run" and k == pg.K_SPACE and not self.demo:
            self.drop()
        elif self.mode in ("result", "win", "lose"):
            if k == pg.K_TAB and self.release is not None:
                self.compare = not self.compare
            elif enter:
                if self.mode == "result":
                    self.level += int(self.hit)
                    self.prepare()
                else:
                    self.mode = "menu"

    def mouse(self, x, y, click):
        if self.mode == "menu" and 39 <= x <= 253 and 197 <= y < 321 and (y - 197) % 31 < 27:
            self.cursor = (y - 197) // 31
            if click:
                self.key(pg.K_RETURN)
        elif click and self.mode in PAGES:
            self.key(pg.K_ESCAPE)

    def update(self, dt):
        if self.paused:
            return
        self.clock += dt
        if self.mode == "run":
            self.elapsed = min(8.0, self.elapsed + dt)
            if self.demo and self.elapsed >= 2.625:
                remainder = self.elapsed - 2.625
                self.elapsed = 2.625
                self.drop()
                self.elapsed += remainder
            elif self.elapsed >= 8:
                self.left -= 1
                self.finish(False)
        elif self.mode == "drop":
            end = self.release + self.flight.t
            self.elapsed = min(end, self.elapsed + dt)
            if self.elapsed >= end:
                self.offset = self.flight.offset(self.route, self.release)
                self.finish(abs(self.offset) <= RADIUS)
        elif self.mode in ("result", "win", "lose"):
            self.fx += dt

    def finish(self, hit):
        self.hit = hit
        if hit:
            self.score += 100 - round(50 * abs(self.offset) / RADIUS)
        self.mode = (
            "win" if hit and self.level == 2 else "lose" if not hit and not self.left else "result"
        )

    def menu(self, c):
        t = self.clock
        sea(c, 0, t, t * 12)
        ship(c, 442 + 65 * sin(t * 0.35), t, cos(t * 0.35), 0)
        drone(c, 429 + 31 * sin(t * 0.65), 129 + 4 * sin(t * 2), t, True, 3)
        if self.mode in PAGES:
            panel(c, 49, 19, 542, 322)
            txt(c, "HOW TO PLAY" if self.mode == "help" else "ABOUT", 76, 33, 22, GOLD)
            for i, (a, b) in enumerate(PAGES[self.mode]):
                txt(c, a, 76, 68 + i * 40, 13, MINT)
                txt(c, b, 76, 84 + i * 40, 13, WHITE, False, False)
            txt(c, "ESC   Kembali ke menu", 76, 312, 13, GOLD)
            return
        txt(c, "D R O N E   /   D E L I V E R Y", 42, 19, 12, MINT)
        title(c, 40, 41)
        for i, label in enumerate(MENU):
            on = self.cursor == i
            y = 197 + 31 * i
            panel(c, 39, y, 214, 27, GOLD if on else INK, WHITE if on else "#55667b")
            txt(c, label, 68, y + 5, 15, INK if on else WHITE)
            if on:
                txt(c, ">", 49 + int(2 * sin(t * 6)), y + 5, 15, INK)
                txt(c, "ENTER", 204, y + 7, 11, INK)
        panel(c, 36, 331, 340, 20)
        txt(c, "PANAH   Pilih      ENTER   Buka      ESC   Keluar", 40, 334, 12, WHITE)

    def comparison(self, c):
        panel(c, 82, 82, 476, 143)
        txt(c, f"SIMULASI ULANG   •   t jatuh {self.flight.t:.6f} s", 99, 95, 15, GOLD)
        txt(c, "Metode     Jarak      Galat X      Selisih     Hasil", 99, 122, 13, MINT)
        for i, m in enumerate(("Euler", "RK4")):
            q = simulate(replace(self.cfg, method=m), self.flight.wind)
            dx = q.offset(self.route, self.release)
            msg = f"{m:8} {q.distance:7.3f} m   {q.error:.2e} m   {dx:+6.3f} m    "
            txt(c, msg + ("Masuk" if abs(dx) <= RADIUS else "Meleset"), 99, 143 + 20 * i, 13, WHITE)
        txt(c, "Galat X terhadap jarak analitik pada waktu yang sama.", 99, 194, 12, MINT)

    def draw(self, c):
        if self.mode == "menu" or self.mode in PAGES:
            self.menu(c)
            return
        cfg, r, q = self.cfg, self.route, self.flight
        t = self.elapsed
        sx = r.ship(t)
        dx = cfg.speed * t
        camera = min(dx * 0.8 - 23, sx - 16)
        if self.release is not None:
            px, py = q.point(t - self.release)
            px += self.release * cfg.speed
            camera = max(camera, px - 91)
        screen = lambda world: round((world - camera) * 6)
        sea(c, self.level, self.clock, camera * 6)
        ship(c, screen(sx), self.clock, r.positions[1] - r.positions[0], self.level)
        if q.wind:
            for j in range(8):
                u = (j * 143 + self.clock * 18 * q.wind - camera * 6) % 675 - 20
                line(c, "#fff1cf", u, 78 + j * 15, u + q.wind * 2, 78 + j * 15)
        drone(c, screen(dx), DECK - cfg.altitude * 6, self.clock, self.release is None)
        done = self.mode in ("result", "win", "lose")
        if self.release is not None:
            for j in range(0, 25, 2):
                s = q.t * j / 24
                if s > t - self.release:
                    break
                x, y = q.point(s)
                box(c, WHITE, screen(self.release * cfg.speed + x), DECK - y * 6 + 4, 2, 2)
            x, y = screen(px), DECK - py * 6
            if not done or self.hit or self.fx < 0.45 or abs(self.offset) < 12:
                parcel(c, x, y - 5 if done else y)
            if done and self.fx < 1:
                for j in range(26):
                    a = self.fx
                    box(
                        c,
                        (GOLD, MINT, WHITE)[j % 3] if self.hit else "#9feeff",
                        x + sin(j * 13) * a * 42,
                        DECK - a * (40 + j * 3) + 108 * a * a,
                        2,
                        3,
                    )
        panel(c, 8, 7, 624, 40)
        fields = [
            (21, f"RUTE 0{self.level + 1} / 03", r.name),
            (166, "KAPAL", f"{sx:.1f} m"),
            (263, "ANGIN", f"{q.wind:+.1f} m/s"),
            (381, "PAKET", str(self.left) + " / 8"),
            (477, "SKOR", str(self.score)),
            (553, "WAKTU", f"{t:.2f} s"),
        ]
        for x, a, b in fields:
            txt(c, a, x, 11, 11, MINT)
            txt(c, b, x, 24, 15)
        panel(c, 8, 278, 624, 76)
        if self.mode == "ready":
            txt(
                c,
                f"Laju {cfg.speed} m/s    Tinggi {cfg.altitude} m    Angin {'acak' if self.gust else 'tetap'}    {cfg.method}    h {cfg.h} s    ε {cfg.tol:g} s",
                20,
                286,
                13,
                MINT,
            )
            txt(
                c,
                "← → Laju   ↑ ↓ Tinggi   G Angin   M Metode   E Langkah   B Toleransi",
                20,
                306,
                13,
            )
            txt(
                c,
                "ENTER   Terbang      H   Bantuan "
                + ("aktif" if self.guide else "mati")
                + "    ESC Menu"
                + ("    D Demo" if self.level == 0 else ""),
                20,
                328,
                14,
                GOLD,
            )
        elif not done:
            if self.mode == "run":
                offset = q.offset(r, t)
                chance = probability(offset, self.samples)
                msg = (
                    f"Saran {self.best:.2f} s    Peluang saat ada hembusan {chance:.0%}"
                    if self.guide
                    else "Amati gerak dek dan laju drone."
                )
                txt(c, msg, 22, 287, 14, MINT)
                box(c, "#385070", 22, 311, 590, 6)
                if self.guide:
                    for j in range(295):
                        if abs(q.offset(r, j * 8 / 295)) <= RADIUS:
                            box(c, MINT, 22 + 2 * j, 310, 2, 8)
                box(c, WHITE, 21 + 590 * t / 8, 306, 3, 16)
                txt(
                    c,
                    "DEMO   Otomatis pada 2,625 s"
                    if self.demo
                    else "SPASI   Lepas sekarang"
                    if self.guide and abs(offset) <= RADIUS
                    else "SPASI   Lepas paket",
                    22,
                    327,
                    15,
                    GOLD,
                )
            else:
                txt(
                    c, f"Paket mengudara    {t - self.release:.2f} / {q.t:.3f} s", 22, 291, 16, MINT
                )
                txt(
                    c,
                    f"{cfg.method}    {len(q.states) - 1} langkah    Biseksi {q.splits} iterasi",
                    22,
                    322,
                    14,
                )
            txt(c, "P   Jeda    ESC   Menu", 435, 328, 13)
        else:
            note = (
                "SEMUA TERKIRIM"
                if self.mode == "win"
                else "PAKET HABIS"
                if self.mode == "lose"
                else "TEPAT SASARAN"
                if self.hit
                else "MELESET"
            )
            txt(c, note, 21, 287, 16, MINT if self.hit else RED)
            if self.release is None:
                txt(c, "Batas waktu pelepasan 8 detik terlewati.", 21, 307, 13)
            else:
                txt(c, f"Selisih {self.offset:+.3f} m    Lepas {self.release:.3f} s", 216, 287, 14)
                txt(
                    c,
                    f"Paket {px:.3f} m    Dek {sx:.3f} m    {cfg.method}    TAB   Bandingkan",
                    21,
                    307,
                    13,
                )
            txt(
                c,
                "ENTER   "
                + ("Lanjut" if self.mode == "result" else "Menu")
                + "      R   Ulang dari awal      ESC   Menu",
                21,
                329,
                13,
                GOLD,
            )
            if self.compare:
                self.comparison(c)
        if self.paused:
            panel(c, 176, 144, 288, 49)
            txt(c, "JEDA    P untuk melanjutkan", 320, 159, 16, GOLD, True)
