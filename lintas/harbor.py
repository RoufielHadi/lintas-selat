"""Tampilan kampanye Nusantara, dermaga dan lintasan."""

from math import cos, pi, sin

import pygame as pg

from . import controls, delivery, dispatch, ops, visual
from .art import DECK, GOLD, INK, MINT, RED, WHITE, box, drone, line, panel, sea, txt
from .delivery import METHODS, aim_ready
from .menus import EDGE, MODES, PALE, STEEL
from .voyage import BINS, CARGO, ENDS, GO, LABEL, MASS, REGIONS, SKY, collision, region


def star(c, x, y, color):
    pg.draw.polygon(
        c,
        color,
        [
            (
                x + round(sin(i * pi / 5) * (4 if i % 2 else 9)),
                y - round(cos(i * pi / 5) * (4 if i % 2 else 9)),
            )
            for i in range(10)
        ],
    )


def order(g):
    names = dict(LABEL)
    if g.mission.index in (6, 9):
        names["B"] = "Drone"
    if g.mission.index in (2, 8, 11):
        names["M"] = "Crane"
    return " / ".join(names[k] for k in g.hazards) or "Jalur bebas"


def landscape(g, c, camera):
    m = g.mission
    t = g.clock
    # Siluet pelabuhan fiktif dengan motif berbeda di setiap lokasi.
    for j in range(7):
        x = int(j * 115 - camera * 1.2 + 31 * m.index) % 790 - 80
        y = 214 + (j * 29 + m.index * 11) % 29
        col = ("#374666", "#473454", "#245269")[g.level]
        if m.index >= 12:
            from .atlas import skyline

            skyline(c, m.index, j, x, t)
        elif m.index in (0, 2, 11):
            if j % 2 or m.index == 11:
                for k in (0, 42):
                    line(c, col, x + k, 254, x + k, 184, 5)
                    line(c, col, x + k, 236, x + 42 - k, 186, 3)
                line(c, col, x - 18, 185, x + 83, 185, 5)
                line(c, col, x, 184, x + 14, 161, 3)
                line(c, col, x + 14, 161, x + 70, 184, 2)
                hook = x + 41 + 22 * sin(t * 0.61 + j)
                hy = 204 + 9 * cos(t * 1.6 + j)
                line(c, col, hook, 185, hook, hy)
                box(c, GOLD, hook - 2, hy, 5, 3)
                box(c, "#c66842", hook - 8, hy + 3, 16, 7)
            for k in range(5):
                box(c, col, x + k % 3 * 27, 220 - 14 * (k // 3), 26, 13)
                box(
                    c,
                    ("#bc6b4e", "#548e94", "#d4a657")[(j + k) % 3],
                    x + k % 3 * 27 + 1,
                    221 - 14 * (k // 3),
                    24,
                    9,
                )
                if g.visual:
                    for rib in range(5):
                        box(c, col, x + k % 3 * 27 + 4 + 4 * rib, 222 - 14 * (k // 3), 1, 7)
        elif m.index in (3, 8):
            if m.index == 8:
                line(c, col, x, 254, x, 169, 5)
                for k in range(-6, 7):
                    line(c, col, x, 172, x + 10 * k, 227)
                box(c, col, x - 58, 227, 116, 5)
            else:
                for k in range(4):
                    h = 16 + ((k + j * 3) * 31) % 62
                    box(c, col, x + 22 * k, 255 - h, 21, h)
                    for a in range(0, h - 6, 8):
                        box(c, GOLD, x + 22 * k + 4, 259 - h + a, 4, 2)
                        box(c, "#8abfc3", x + 22 * k + 12, 259 - h + a, 4, 2)
        elif m.index == 5:
            box(c, col, x, y - 8, 76, 263 - y)
            pg.draw.ellipse(c, col, (x, y - 14, 76, 14))
            box(c, col, x + 82, y - 35, 8, 290 - y)
            box(c, RED, x + 82, y - 36, 8, 4)
            line(c, PALE, x + 1, y, x + 74, y)
        else:
            h = (22, 18, 34, 25, 49, 34, 85, 26, 47, 62, 16, 23)[m.index] + j * 19 % 29
            pg.draw.polygon(c, col, [(x - 54, 255), (x, 255 - h), (x + 21, 263 - h), (x + 88, 255)])
            if m.index in (1, 7, 10):
                line(c, INK, x + 27, 254, x + 31, y - 8, 4)
                for a in (-1, 1):
                    for b in range(3):
                        line(c, col, x + 31, y - 8, x + 31 + a * (19 - 4 * b), y + 7 - 11 * b, 4)
            if m.index in (4, 9):
                box(c, GOLD, x, 239, 3, 2)
                box(c, WHITE, x + 7, 236, 4, 2)
    if g.visual:
        from .coast import shoreline

        shoreline(g, c, camera)
        if g.sky == 2 and t % 6 < 0.22:
            flash = pg.Surface((640, 275), pg.SRCALPHA)
            flash.fill((166, 205, 249, int(66 * (1 - t % 6 / 0.22))))
            c.blit(flash, (0, 0))
        for j in range(40):
            x = (j * 31 + t * 4) % 640
            box(c, PALE, x, 260 + sin(t * 2 + j) * 3, 4, 1)
    from .coast import waterline

    waterline(g, c, camera)
    if g.visual and m.index in (6, 9, 11):
        mist = pg.Surface((640, 210), pg.SRCALPHA)
        for i in range(12):
            pg.draw.ellipse(
                mist,
                (190, 212, 232, 26),
                ((i * 91 - t * 12) % 820 - 160, 145 + (i % 3) * 13, 190, 31),
            )
        c.blit(mist, (0, 0))
    if not g.sky:
        return
    shade = pg.Surface((640, 360), pg.SRCALPHA)
    shade.fill((12, 30, 61, 49 if g.sky == 1 else 90))
    c.blit(shade, (0, 0))
    if g.sky == 2 and t % 6 < 0.26:
        for x, y, u, v in [(485, 0, 458, 80), (458, 80, 475, 76), (475, 76, 443, 125)]:
            line(c, "#c4e8ff", x, y, u, v, 3)
    for j in range(60 if g.sky == 1 else 180):
        x = (j * 73 + t * g.wind * 10) % 650
        y = (j * 53 + t * (120 + 70 * g.sky)) % 360
        line(c, "#99bfd3", x, y, x + g.wind * 0.5, y + 3 * g.sky)


def obstacles(g, c, screen):
    for i, kind in enumerate(g.hazards):
        u, h = g.hazard(i)
        x = screen(u)
        y = DECK - 5 - round(6 * h)
        if g.x > u + 2:
            continue
        danger = collision(kind, h, g.live.altitude) or (
            kind == "B" and abs(g.live.altitude - 16) < 2.5
        )
        tint = RED if danger else MINT
        if kind == "B" and g.mission.index in (6, 9):
            drone(c, x, y, g.clock, False)
            box(c, RED if int(g.clock * 6) % 2 else GOLD, x - 16, y - 14, 5, 4)
        elif kind == "B":
            for j in range(3):
                a = x + 14 * (j - 1)
                b = y - 11 + (j % 2) * 5
                wing = round(6 * sin(g.clock * 12 + j))
                for side in (-1, 1):
                    line(c, WHITE, a, b, a + 9 * side, b - wing, 2)
                box(c, INK, a - 4, b, 8, 3)
                box(c, GOLD, a - 6, b, 3, 2)
        elif kind == "M" and g.mission.index in (2, 8, 11):
            box(c, INK, x - 18, 242, 34, 13)
            box(c, GOLD, x - 18, 242, 34, 3)
            line(c, GOLD, x - 5, 252, x - 5, y, 5)
            for k in range(y + 10, 240, 11):
                line(c, INK, x - 7, k, x - 3, k - 3, 2)
            box(c, RED if int(g.clock * 3) % 2 else WHITE, x - 8, y - 5, 6, 4)
            line(c, INK, x - 10, y, x + 19, y, 4)
            reach = x + 6 + 10 * sin(g.elapsed * 1.7)
            drop = 18 + 6 * sin(g.elapsed * 2.5)
            line(c, INK, reach, y, reach, y + drop)
            box(c, RED, reach - 8, y + drop, 16, 10)
            for j in range(4):
                box(c, GOLD, reach - 7 + 4 * j, y + drop + 1, 1, 8)
        elif kind == "M":
            box(c, INK, x - 4, y, 9, 255 - y)
            for a in range(y, 250, 12):
                box(c, RED, x - 3, a, 7, 6)
            box(c, GOLD, x - 6, y - 2, 13, 5)
            box(c, INK, x - 15, 249, 30, 8)
        else:
            line(c, INK, x, 0, x, 75, 2)
            box(c, GOLD, x - 5, 71, 10, 6)
            line(c, INK, x, 75, x, y - 21, 4)
            for j in range(81, y - 21, 12):
                box(c, GOLD, x - 2, j, 5, 5)
            box(c, RED, x - 9, y - 24, 18, 5)
        y -= 11 if kind == "B" else 20 if kind == "K" else 0
        for side in (-1, 1):
            a = x + side * 25
            line(c, tint, a, y - 13, a, y + 13, 2)
            line(c, tint, a, y - 13, a - 5 * side, y - 13, 2)
            line(c, tint, a, y + 13, a - 5 * side, y + 13, 2)
        panel(c, x - 33, 78, 66, 18, INK, tint)
        txt(c, ("↓ 12 m" if kind == "K" else "↑ 20 m") if danger else "AMAN", x, 81, 11, tint, True)


def dock(g, c):
    sea(c, g.level, g.clock, 0)
    landscape(g, c, 0)
    if not g.lesson:
        panel(c, 14, 12, 612, 64)
        txt(
            c, f"{MODES[g.choice]}  /  {g.mission.index + 1:02}    {g.route.name}", 29, 21, 19, GOLD
        )
        txt(c, f"{SKY[g.sky]}    {order(g)}    Angin {g.wind:+.1f} m/s", 29, 49, 13, PALE)
        txt(c, f"KIRIMAN  {g.leg + 1}/{g.mission.total}", 484, 25, 14, MINT)
        txt(c, dispatch.CONTRACTS[g.contract], 485, 49, 12, GOLD)
        if g.daily:
            panel(c, 14, 83, 333, 25)
            txt(c, "Bonus harian +45   " + ops.daily_goal(g), 23, 88, 13, GOLD)
    box(c, INK, 0, 230, 343, 17)
    for i in range(14):
        box(c, "#bf7651", i * 25, 230, 24, 5)
        box(c, "#744553", i * 25, 236, 22, 6)
    for i in range(4):
        box(c, INK, 22 + i * 94, 246, 13, 34)
    t = min(1, g.fx / (g.load_time if g.mode == "load" else 1.6 if g.mode == "charge" else 1.15))
    x = 244 + 445 * (1 - t) ** 2 if g.mode == "return" else 244
    y = 160 + 3 * sin(g.clock * 4)
    if g.mode == "return":
        y += 48 * max(0, (t - 0.62) / 0.38)
        box(c, INK, 201, 220, 86, 10)
        for k in range(6):
            box(c, MINT, 205 + k * 14, 220, 9, 3)
    elif g.mode == "dock":
        y += 48
    elif g.mode == "load":
        y += 48 * max(0, 1 - t * 3)

    drone(c, x, y, g.clock, False, 2)
    box(c, (GOLD, MINT, RED)[g.airframe], x - 14, y - 38, 28, 8)
    if g.mode != "return":
        a = t if g.mode == "load" else 0
        px = 90 + 154 * min(1, a * 1.6)
        py = 207 - max(0, a - 0.625) * 76
        box(c, INK, 48, 221, 236, 10)
        for j in range(17):
            box(c, PALE, 51 + 13 * j, 223, 7, 3)
        if g.mode == "load":
            hook = min(py - 14, y + 6 + 42 * min(1, a * 1.7))
            for sign in (-1, 1):
                line(c, WHITE, x + sign * 12, y, x + sign * 5, hook)
                box(c, MINT if a >= 0.625 else GOLD, x + sign * 5 - 2, hook, 5, 4)
        from .wharf import dockhand

        dockhand(c, g, a)
        visual.crate(c, px, py, g.bin, 3)
    panel(c, 363, 93, 252, 130)
    txt(c, ops.briefing(g), 376, 101, 13, MINT)
    txt(c, f"{CARGO[g.cargo]}   {MASS[g.cargo]} kg", 376, 124, 17, WHITE)
    txt(
        c,
        f"Cadangan {g.left - g.mission.total + g.leg}    Daya {g.battery:.0f}/{g.capacity}",
        376,
        151,
        13,
        GOLD,
    )
    if g.lesson:
        txt(c, "Peti obat untuk Aruna", 376, 175, 12, PALE)
    else:
        panel(c, 371, 172, 236, 22, STEEL, GOLD if g.special else EDGE)
        txt(
            c,
            "F   "
            + ("Titipan aktif  +35" if g.special else "Titipan " + ops.order_request(g) + "  +35"),
            378,
            176,
            12,
            GOLD,
        )
    txt(
        c,
        f"B Ganti daya (min. {g.minimum_power})"
        if g.battery < g.minimum_power
        else f"{g.ship_name}   /   {METHODS[g.rig]}",
        376,
        196,
        12,
        RED if g.battery < g.minimum_power else MINT,
    )
    panel(c, 10, 238, 619, 114)
    txt(c, "C  " + METHODS[g.rig], 25, 249, 14, GOLD)
    txt(c, "B  Ganti baterai", 226, 249, 13, WHITE)
    txt(c, "T  " + ("Aruna", "Bima")[g.target] if g.convoy else "P  Jeda", 453, 249, 13, MINT)
    if g.mode == "dock":
        for j, r in enumerate(BINS):
            panel(c, *r, GOLD if j == g.bin else STEEL)
            visual.crate(c, r.centerx, r.centery, j, 2)
        controls.button(c, GO, "Enter  Muat", g.bin == g.cargo, 14)
        txt(
            c,
            g.warning_text if g.warning else "",
            25,
            327,
            13,
            RED if g.warning else WHITE,
        )
        if not g.warning:
            txt(c, f"← → {CARGO[g.bin]}", 22, 327, 12)
            txt(c, "V   Komputer", 150, 327, 12)
            if g.convoy and not g.locked:
                txt(c, "U   Tukar urutan", 325, 327, 12, GOLD)
            txt(c, "Esc   Peta", 488, 327, 12)
    else:
        txt(
            c,
            {
                "load": "Mengunci muatan",
                "return": "Kembali ke dermaga",
                "charge": "Mengganti baterai dan servis",
            }[g.mode],
            320,
            285,
            16,
            GOLD,
            True,
        )
        box(c, STEEL, 64, 320, 512, 6)
        box(c, MINT, 64, 320, 512 * t, 6)


def campaign_view(g, c, scene, comparison):
    if g.mode == "board":
        return visual.map_screen(g, c, star)
    if g.mode == "manual":
        return visual.manual(g, c)
    if g.mode in ("dock", "load", "return", "charge"):
        dock(g, c)
    else:
        visual.flight_scene(g, c, landscape, obstacles)
        if g.mode == "run" and g.mission.index != 4:
            goal = {
                1: f"Ekspres {6.6 * (g.leg + 1) - g.flight_seconds:.1f} s",
                2: f"Medis {10 - g.elapsed:.1f} s",
                4: "Pusat ±0,15 m",
            }.get(g.contract)
            if g.mission.index == 1 and g.contract == 0:
                goal = f"Darurat {10 - g.elapsed:.1f} s"
            if goal:
                panel(c, 228, 36, 156, 21)
                txt(c, goal, 306, 40, 12, GOLD, True)
        if g.pilot_auto:
            txt(c, "AUTO", 32, 80, 13, GOLD)
        if g.endless:
            txt(c, f"S{g.round + 1} • B {g.kits}", 526, 82, 12, GOLD)
        if g.daily:
            txt(c, "HARIAN", 539, 82, 13, GOLD)
        if (
            g.mode == "run"
            and g.mission.index in (6, 11, 14, 17, 20, 23, 26, 29)
            and 3 <= g.elapsed < 5
        ):
            txt(
                c,
                "FINAL • FORMASI BERUBAH" if g.mission.index == 11 else "KONVOI BERMANUVER",
                320,
                104,
                14,
                GOLD,
                True,
            )
        panel(c, 9, 277, 622, 77)
        if g.mode == "ready":
            txt(
                c,
                f"{CARGO[g.cargo]}   →   {g.ship_name}      {METHODS[g.rig]}   /   batas {delivery.limit(g):.1f} J",
                22,
                282,
                14,
                GOLD,
            )
            txt(c, ops.task(g), 22, 300, 12)
            controls.draw(g, c)
        elif g.mode == "run":
            delta = g.prediction.offset(g.route, g.elapsed)
            blocked = g.x < g.gate or g.restricted()
            msg = (
                "Lewati rintangan dulu"
                if blocked
                else "SPASI  LEPAS!"
                if aim_ready(g)
                else "Dekati tengah sasaran"
                if abs(delta) <= g.radius
                else "Dek terlewat"
                if delta > 0
                else "Dek mendekat"
            )
            if blocked and g.x >= 21 and len(g.hazards) > 1:
                msg = "Rintangan kedua"
            if g.mission.index == 0 and not g.leg and g.choice == 1 and delta < -7:
                msg = "Tunggu dek mendekat"
            if g.mission.index == 7 and g.elapsed % 4 < 0.65 and blocked:
                msg = "Sinyal lemah"
            if abs(g.lane_z - 6 * g.target) > 0.001:
                msg = "Pindah jalur..."
            elif g.restricted():
                msg = "Helikopter! Tunggu"
            elif g.target != g.order_ship:
                msg = "T pilih " + g.ship_name
            elif not blocked and g.assist == 0:
                msg = "Bidik dek secara manual"
            elif not blocked and g.prediction.energy > delivery.limit(g):
                msg = "Risiko rusak!"
            if g.mission.index == 0 and g.leg == 1 and g.x < 20:
                msg = "+10   Naik ke 19 m atau rem" if g.elapsed < 2.85 else "Jalur tunda bebas"
            if g.special and g.mission.index == 5 and g.rotors[0] <= 72:
                panel(c, 450, 61, 178, 23)
                txt(c, f"Rotor kiri {g.rotors[0]}% • Servis", 455, 66, 12, GOLD)
            if g.special and not g.instruments:
                panel(c, 391, 35, 242, 23)
                txt(c, ops.REQUESTS[ops.order_request(g)], 397, 39, 11, GOLD)
            if g.instruments:
                panel(c, 386, 36, 248, 64)
                txt(
                    c,
                    f"Angin {g.sensor_wind:+.1f}   KF {g.sensor_v:+.2f}   Lepas ~{getattr(g, 'sensor_wait', 0):.1f} s",
                    393,
                    77,
                    11,
                    MINT,
                )
                txt(c, f"Skor {g.score}   Rangka {g.hp}%   Sisa {g.left}", 393, 40, 12)
                txt(c, f"{g.solver}   Emas = prediksi   Putih = bantu", 393, 58, 11, GOLD)
            ready = bool(g.assist and aim_ready(g))
            if blocked and not g.restricted() and g.x < g.gate and g.target == g.order_ship:
                idx = int(g.x >= 21 and len(g.hazards) > 1)
                kind = g.hazards[idx]
                hx, _ = g.hazard(idx)
                msg = ("↓ 12 m" if kind == "K" else "↑ 19 m") + f"    {max(0, hx - g.x):.0f} m"
            txt(c, "◎   LEPAS" if ready else msg, 20, 282, 14, RED if g.warning else MINT)
            if blocked and g.x < g.gate:
                for j, k in enumerate(g.hazards):
                    pos, _ = g.hazard(j)
                    marker = 27 + int(pos / g.gate * 390)
                    box(c, GOLD if g.x <= pos else MINT, marker - 2, 302, 4, 15)
                box(c, WHITE, 27 + 390 * g.x / g.gate, 302, 3, 15)
            txt(c, f"{g.live.speed:.1f} m/s", 359, 283, 12, WHITE)
            if blocked and g.x < g.gate:
                pass
            elif g.assist and not (blocked and g.mission.index == 7 and g.elapsed % 4 < 0.65):
                box(c, EDGE, 21, 307, 405, 6)
                half = round(31 * delivery.aim_radius(g))
                box(c, MINT if ready else PALE, 223 - half, 304, 2 * half, 12)
                box(c, GOLD, 220 + max(-199, min(199, 31 * delta)), 301, 6, 19)
            else:
                txt(c, "Bidik pusat dek", 22, 304, 12, PALE)
            controls.draw(g, c, ready)
        elif g.mode == "drop":
            txt(c, f"{CARGO[g.cargo]}   →   {g.ship_name}", 25, 284, 15, GOLD)
            box(c, STEEL, 25, 308, 585, 5)
            box(c, MINT, 25, 308, 585 * (g.elapsed - g.release) / g.flight.t, 5)
            if g.rig == 2:
                txt(c, f"Beban kabel ~{g.flight.peak_tension():.1f} N maks.", 340, 284, 13, MINT)
            controls.draw(g, c)
        else:
            done = g.mode in ("win", "lose")
            if done and g.fx > (1.55 if g.hit else 0.7):
                panel(c, 132, 96, 376, 124)
                final = g.mission.index in ENDS and not g.endless
                msg = (
                    (
                        (REGIONS[region(g.mission.index)] + " ") + MODES[g.choice] + " tamat!"
                        if final
                        else "Level selesai"
                    )
                    if g.hit
                    else "Cadangan habis"
                )
                txt(c, msg, 320, 110, 21, GOLD, True)
                if g.hit:
                    for i in range(3):
                        star(c, 290 + 30 * i, 155, GOLD if i < g.rating else EDGE)
                for j in range(32 if g.hit else 0):
                    x = 105 + 430 * (j * 37 % 43) / 43
                    y = 78 + int((j * 79 + g.fx * (32 + j)) % 178)
                    if x < 134 or x > 506 or y > 220 or y < 94:
                        box(c, (GOLD, MINT, WHITE)[j % 3], x, y, 4, 3)
                txt(
                    c,
                    "Gagal menyimpan"
                    if g.hit and not g.saved
                    else f"Skor {g.score}   +{g.receipt} koin   F Detail"
                    if g.hit
                    else f"Skor {g.score}   F Detail",
                    320,
                    183,
                    14,
                    WHITE,
                    True,
                )
            if g.daily and g.mode == "win":
                txt(
                    c,
                    f"Rekor harian {g.daily_best.get(f'{g.daily}-{g.choice}', 0)}",
                    320,
                    221,
                    13,
                    MINT,
                    True,
                )
            if not done and not g.hit:
                txt(
                    c,
                    f"Sisa {g.left}   •   Daya {g.battery:.0f}   •   Pulang −{g.return_cost:.0f}",
                    319,
                    286,
                    12,
                    GOLD,
                )
            if g.release is None and g.zone_entry is not None:
                end_zone = g.zone_exit or g.elapsed
                txt(
                    c,
                    f"Zona {g.zone_entry:.2f} - {end_zone:.2f} s   Kurangi laju sebelum membidik.",
                    25,
                    309,
                    13,
                    WHITE,
                )
            note = g.reason or (
                f"Tepat sasaran!  Kombo x{g.streak}"
                if g.hit
                else "Terlalu awal"
                if g.offset < 0
                else "Terlambat"
            )
            if g.hit:
                note = (
                    "Titipan berhasil  +35"
                    if g.extra_done
                    else "Titipan terlewat"
                    if g.special
                    else "Diterima • " + g.ship_name
                )
                rating = 3 if g.quality == "Sempurna" else 2 if g.quality == "Utuh" else 1
                for i in range(3):
                    star(c, 269 + i * 23, 295, GOLD if i < rating else EDGE)
            if g.hit and g.daily_bonus:
                note = "Bonus harian +45"
            if g.hit and g.used_auto:
                note = "Diterima • otomatis" if not g.extra_done else "Titipan +35 • auto"
            txt(c, note, 25, 286, 15, MINT if g.hit else RED)
            if g.hit:
                txt(c, f"+{g.bonus} bonus  •  Sempurna ×{g.perfect}", 350, 287, 13, GOLD)
            if g.release is not None:
                txt(
                    c,
                    f"{g.quality}   {g.flight.energy:.0f} J    {g.offset:+.2f} m    TAB Grafik   Daya terpakai {g.spent:.0f}",
                    25,
                    309,
                    13,
                )
            from .voyage import result_actions

            for left, _, _, label in result_actions(g):
                txt(c, label, left + 6, 330, 13, GOLD)
            if g.warning and g.warning_text:
                panel(c, 112, 243, 420, 28)
                txt(c, g.warning_text, 320, 249, 13, GOLD, True)
        if g.compare:
            comparison(g, c)
        elif g.diag and g.mode in ("win", "lose", "result"):
            panel(c, 122, 78, 396, 181)
            txt(c, "Catatan penerbangan", 146, 91, 19, GOLD)
            for j, label in enumerate(
                [
                    f"Akurasi {100 * g.leg / max(1, g.leg + g.errors):.1f}%     Kombo {g.streak}",
                    f"Daya terpakai {g.spent:.1f}    Ganti {g.swaps} kali",
                    f"Terbang + servis {g.flight_seconds:.2f} s",
                    f"Koin {g.credits}   Rotor " + " / ".join(map(str, g.rotors)),
                    "F Tutup",
                ]
            ):
                txt(c, label, 146, 126 + 23 * j, 14, MINT if j == 4 else WHITE)
