"""Tampilan piksel, telemetri, serta grafik perbandingan per penerbangan."""

from math import degrees, hypot, sin

import pygame as pg

from .art import (
    DECK,
    GOLD,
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
    txt,
)
from .delivery import limit
from .harbor import campaign_view, landscape, obstacles
from .menus import MODES, PAGES, menu
from .model import RADIUS


def stats(g, c):
    panel(c, 99, 53, 442, 218)
    txt(
        c,
        {"win": "MISI SELESAI", "lose": "MISI GAGAL", "result": "STATISTIK"}[g.mode],
        118,
        64,
        18,
        GOLD,
    )
    txt(c, MODES[g.choice], 437, 66, 14, MINT)
    num = sum(bool(p) for _, _, _, p in g.history)
    txt(
        c,
        f"{num}/{len(g.history)} masuk    Akurasi {num / len(g.history):.0%}    Skor {g.score}",
        118,
        88,
        14,
    )
    txt(c, "RUTE                 LEPAS       SELISIH     POIN", 118, 110, 13, MINT)
    for i, (level, release, offset, score) in enumerate(g.history):
        from .model import ROUTES

        row = f"{ROUTES[level].name:18}  "
        row += (
            f"{release:5.2f} s     {offset:+6.2f} m    {score:3}"
            if release is not None
            else "Tidak dilepas              0"
        )
        txt(c, row, 118, 126 + i * 14, 12, WHITE if score else RED)
    msg = f"Rekor {g.best_score}" if g.saved else "Rekap penerbangan"
    txt(c, msg, 118, 246, 13, GOLD)
    txt(c, "F  Tutup", 452, 246, 13, MINT)


def accepted(g, q, d):
    if not g.mission:
        return abs(d) <= RADIUS
    return (
        q.surface == "Dek"
        and q.ship_id == g.order_ship
        and hypot(d, q.lateral) <= g.radius
        and q.energy < limit(g)
        and g.release_power > (2 * q.t if g.rig == 2 else 0)
    )


def comparison(g, c):
    panel(c, 53, 51, 534, 222)
    txt(c, "PREDIKSI DAN KONTAK", 70, 61, 16, GOLD)
    txt(c, "Selisih pusat dek (m)", 405, 64, 12, MINT)
    rows = [*g.chart, g.flight]
    offsets = [q.offset(g.route, g.release) for q in rows]
    span = max(2, max(abs(d) for d in offsets) * 1.12)
    scale = 146 / span
    radius = g.radius if g.mission else RADIUS
    box(c, "#1c4751", 381 - radius * scale, 91, 2 * radius * scale, 77)
    line(c, WHITE, 381, 89, 381, 171)
    for i, (label, d) in enumerate(zip(("Euler", "RK4", "Kontak"), offsets)):
        y = 95 + 26 * i
        color = MINT if accepted(g, rows[i], d) else RED
        txt(c, f"{label:7} {d:+7.3f}", 70, y, 14, color)
        box(c, color, 381 + min(0, d) * scale, y + 3, max(2, abs(d) * scale), 9)
    txt(
        c,
        f"Zona x ±{radius:g} m   /   Hijau = lolos semua syarat"
        if g.mission
        else "-1,5      Zona hijau = masuk      +1,5",
        381,
        173,
        11,
        MINT,
        True,
    )
    a, b = g.chart
    txt(
        c,
        f"T Euler {a.t:.3f}   RK4 {b.t:.3f}   Kontak {g.flight.t:.3f} s"
        if g.mission
        else f"T prediksi {a.t:.5f} s    T kontak {g.flight.t:.5f} s",
        70,
        195,
        13,
    )
    txt(
        c,
        f"Galat jarak nominal   Euler {g.chart_errors[0]:.2e}   RK4 {g.chart_errors[1]:.2e} m",
        70,
        215,
        12,
    )
    if g.mission and getattr(g, "metrics", None):
        for j, (dx, dt, de, dz) in enumerate(g.metrics):
            label = ("Euler", "RK4")[j]
            txt(
                c,
                f"{label:5}  Δx {dx:.1e} m  Δz {dz:.1e} m  Δt {dt:.1e} s  ΔE {de:.1e} J",
                70,
                233 + 16 * j,
                11,
                MINT if j else GOLD,
            )
        return
    if g.mode == "drop":
        progress = (g.elapsed - g.release) / g.flight.t
        box(c, "#244662", 70, 240, 485, 5)
        box(c, MINT, 70, 240, 485 * progress, 5)
        txt(
            c,
            f"Jarak saat ini {g.flight.point(g.elapsed - g.release)[0]:.2f} m     TAB Tutup",
            70,
            248,
            12,
            GOLD,
        )
    else:
        txt(
            c,
            f"{'Auto' if g.auto else 'Lepas'} {g.live.method}  {g.release:.4f} s    Kontak {offsets[-1]:+.3f} m    TAB Tutup",
            70,
            241,
            13,
            GOLD,
        )


def cargo(c, x, y, t, chute):
    if chute:
        w = min(15, round(t * 35))
        if w > 1:
            for side in (-1, 1):
                line(c, WHITE, x, y - 4, x + side * w, y - w - 6)
            for j in range(-w, w + 1):
                top = y - w - 6 - int((w * w - j * j) ** 0.5 * 0.58)
                box(c, RED if (j + w) // 5 % 2 else WHITE, x + j, top, 1, y - w - 4 - top)
    sprite = pg.Surface((16, 16), pg.SRCALPHA)
    parcel(sprite, 8, 8)
    sprite = pg.transform.rotate(sprite, (7 if chute else 25) * sin(t * 5))
    c.blit(sprite, sprite.get_rect(center=(x, y)))


def scene(g, c):
    r, q, t = g.route, g.flight, g.elapsed
    sx = r.ship(t)
    dx = g.x if g.release is None else g.x + g.live.speed * (t - g.release)
    camera = min(dx * 0.8 - 23, sx - 16)
    if g.release is not None:
        px, py = q.point(t - g.release)
        px += g.x
        camera = max(camera, px - 91)

    def screen(v):
        return round((v - camera) * 6)

    sea(c, g.level, g.clock, camera * 6)
    if g.mission:
        landscape(g, c, camera)
    deck = DECK - round(g.weather.deck(t) * 6)
    pitch, roll = g.weather.attitude(t)
    direction = 1 if r.ship(min(t + 0.00001, 14)) > r.ship(max(0, t - 0.00001)) else -1
    ship(c, screen(sx), g.clock, direction, g.level, deck, pitch)
    if g.region and g.level > 0:
        for j in range(48 + 32 * g.level):
            y = (j * 59 + g.clock * 168) % 245 + 48
            x = (j * 103 + g.clock * g.wind * 8) % 640
            line(c, "#9bb8cf", x, y, x + g.wind * 0.25, y + 4)
    if g.region and g.level == 0:
        for j in range(4):
            mist = pg.Surface((640, 22), pg.SRCALPHA)
            mist.fill((215, 235, 248, 30))
            c.blit(mist, (0, 160 + j * 21 + 6 * sin(g.clock + j)))
    if g.mode == "ready" and not g.history and not g.mission:
        panel(c, 12, 53, 190, 24)
        txt(c, "L   Wilayah " + ("Selatan" if g.region else "Utara"), 23, 58, 13, GOLD)
    if not g.adventure and g.mode == "ready":
        panel(c, 390, 53, 230, 24)
        txt(c, "V   Profil UAV  " + ("4,5 m/s" if g.cfg.field else "mati"), 401, 58, 13, MINT)
    if g.weather.wave and not g.mission:
        panel(c, 392, 53, 228, 24)
        txt(c, f"Pitch {degrees(pitch):+4.1f}°   Roll {degrees(roll):+4.1f}°", 404, 58, 13, MINT)
    wind = g.wind + g.weather.breeze(t)
    for j in range(9):
        if abs(wind) > 0.2:
            x = (
                j * 143 + g.clock * 18 * g.wind - camera * 6 + sin(t * 2) * g.weather.swing * 6
            ) % 675 - 20
            line(c, "#fff1cf", x, 78 + j * 15, x + wind * 2, 78 + j * 15)
    if g.mission:
        obstacles(g, c, screen)
    body = pg.Surface((78, 64), pg.SRCALPHA)
    drone(body, 39, 32, g.clock, g.release is None)
    body = pg.transform.rotate(body, -g.tilt)
    c.blit(body, body.get_rect(center=(screen(dx), DECK - 5 - round(g.live.altitude * 6))))
    if g.release is not None:
        for j in range(0, 24, 2):
            s = q.t * j / 24
            if s > t - g.release:
                break
            x, y = q.point(s)
            box(c, WHITE, screen(g.x + x), DECK - y * 6 - 5, 2, 2)
        x, y = screen(px), round(DECK - py * 6) - 5
        if g.mode == "drop":
            cargo(c, x, y, t - g.release, g.cfg.chute)
        else:
            afloat = abs(g.offset) > 12
            if not afloat or g.fx < 0.36:
                parcel(c, x, y + round(18 * (g.fx / 0.36) ** 2) if afloat else y)
            if g.fx < 1:
                for j in range(26):
                    a = g.fx
                    box(
                        c,
                        (GOLD, MINT, WHITE)[j % 3] if g.hit else "#9feeff",
                        x + sin(j * 13) * a * 42,
                        deck - a * (40 + j * 3) + 108 * a * a,
                        2,
                        3,
                    )
    panel(c, 8, 6, 624, 40)
    fields = [
        (20, MODES[g.choice].upper(), r.name),
        (159, "KIRIM", f"{g.leg}/{g.mission.total}") if g.mission else (159, "DEK", f"{sx:.1f} m"),
        (247, "ANGIN", f"{wind:+.1f} m/s"),
        (352, "SORTI" if g.mission else "PAKET", g.left),
        (415, "SKOR", g.score),
        (483, "DAYA", f"{g.battery:.0f}%" if g.adventure else "∞"),
        (558, "WAKTU", f"{t:.2f} s"),
    ]
    for x, a, b in fields:
        txt(c, a, x, 10, 11, MINT)
        txt(c, b, x, 23, 14)
    if g.adventure:
        box(c, RED if g.battery < 20 else MINT, 10, 45, 620 * g.battery / 100, 2)


def draw(g, c):
    if g.mode == "board" or g.mission:
        campaign_view(g, c, scene, comparison)
        return
    if g.mode in ("menu", "select", *PAGES):
        menu(g, c)
        return
    scene(g, c)
    cfg = g.live
    panel(c, 8, 278, 624, 76)
    if g.mode == "ready":
        options = [
            ("← → LAJU", f"{cfg.speed} m/s"),
            ("↑ ↓ TINGGI", f"{cfg.altitude} m"),
            ("M METODE", cfg.method),
            ("E LANGKAH", f"{cfg.h} s"),
            ("B TOLERANSI", f"{cfg.tol:.5f}".rstrip("0") + " s"),
            ("Q DRAG X" if cfg.field else "Q HAMBATAN", "Kuadratik" if cfg.quadratic else "Linear"),
            ("C PARASUT", "UAV" if cfg.field else "Aktif" if cfg.chute else "Mati"),
        ]
        for x, (label, value) in zip((20, 98, 180, 260, 345, 446, 548), options):
            txt(c, label, x, 284, 11, MINT)
            txt(c, value, x, 300, 14)
        line(c, "#365876", 20, 321, 619, 321)
        txt(c, "ENTER   Terbang", 20, 328, 14, GOLD)
        if g.adventure:
            txt(c, "Tahan panah untuk bermanuver", 177, 329, 12, WHITE)
        else:
            txt(c, "G   Angin " + ("acak" if g.gust else "tetap"), 177, 329, 12, WHITE)
            txt(
                c,
                "A Auto" + ("    D Demo" if g.level == g.region == 0 else ""),
                319,
                329,
                12,
                WHITE,
            )
        txt(c, "S Suara    ESC Menu", 486, 329, 12, WHITE)
    elif g.mode == "run":
        if g.adventure:
            delta = g.prediction.offset(g.route, g.elapsed)
            tip = "Tanpa bantuan"
            if g.guide:
                tip = (
                    f"Selisih {delta:+.2f} m"
                    if g.choice == 1
                    else (
                        "Terlalu awal"
                        if delta < -1.5
                        else "Terlambat"
                        if delta > 1.5
                        else "Dek dekat"
                    )
                )
            txt(
                c,
                f"Laju {cfg.speed:.1f} m/s     Tinggi {cfg.altitude:.1f} m     {tip}",
                20,
                286,
                15,
                MINT,
            )
            txt(c, "Tahan panah: akselerasi / rem / naik / turun", 20, 307, 13)
        else:
            msg = (
                f"Lepas {g.best:.3f} s    Prediksi {g.estimated:.3f} s    Risiko angin: masuk {g.chance():.0%}"
                if g.guide
                else "Panduan nonaktif"
            )
            txt(c, msg, 20, 286, 14, MINT)
            box(c, "#385070", 22, 311, 590, 6)
            if g.guide:
                for j in range(295):
                    if abs(g.nominal.offset(g.route, j * 8 / 295)) <= RADIUS:
                        box(c, MINT, 22 + 2 * j, 310, 2, 8)
            box(c, WHITE, 21 + 590 * g.elapsed / 8, 306, 3, 16)
        txt(
            c,
            "DEMO   Otomatis pada 2,625 s"
            if g.demo
            else f"AUTO  {cfg.method}  {g.trigger:.3f} s"
            if g.auto
            else "SPASI   Lepas paket",
            20,
            328,
            14,
            GOLD,
        )
        txt(c, "P Jeda   S Suara   ESC Menu", 410, 328, 13)
    elif g.mode == "drop":
        q = g.flight
        txt(c, f"Paket mengudara    {g.elapsed - g.release:.2f} / {q.t:.3f} s", 20, 286, 15, MINT)
        txt(
            c,
            f"Prediksi {cfg.method}   {g.prediction.t:.4f} s      Kontak   {q.t:.4f} s",
            20,
            306,
            13,
        )
        txt(c, "TAB Grafik    P Jeda    ESC Menu", 20, 327, 13, GOLD)
    else:
        note = g.reason or ("Tepat sasaran" if g.hit else "Meleset")
        txt(c, note, 21, 285, 16, MINT if g.hit else RED)
        if g.release is not None:
            txt(c, f"Selisih {g.offset:+.3f} m   Lepas {g.release:.3f} s", 238, 286, 14)
            txt(
                c,
                f"Paket {g.x + g.flight.distance:.3f} m    Dek {g.route.ship(g.elapsed):.3f} m    TAB Grafik",
                21,
                307,
                13,
            )
        txt(
            c,
            "ENTER "
            + ("Lanjut" if g.mode == "result" else "Menu")
            + "    F Statistik    R Ulang    ESC Menu",
            21,
            329,
            13,
            GOLD,
        )
        if g.summary:
            stats(g, c)
    if g.compare:
        comparison(g, c)
    if g.paused:
        panel(c, 176, 144, 288, 49)
        txt(c, "JEDA    P untuk melanjutkan", 320, 159, 16, GOLD, True)
