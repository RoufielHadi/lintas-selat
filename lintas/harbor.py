"""Tampilan kampanye Nusantara, dermaga dan lintasan."""

from math import cos, pi, sin

import pygame as pg

from . import controls, delivery, dispatch, ops, visual
from . import sunport as ui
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
    t = g.clock
    port_scene(c, g.mission.index, g.level, t, camera, g.visual)
    if g.visual:
        from .ports import daylight

        daylight(c, g.level, t, g.leg)
    weather_scene(g, c, camera)


def port_scene(c, index, level, t, camera, visual):
    from .panorama import details, ridge

    ridge(c, index, level, camera)
    for j in range(7):
        x = int(j * 115 - camera * 1.2 + 31 * index) % 790 - 80
        y = 214 + (j * 29 + index * 11) % 29
        col = ("#374666", "#473454", "#245269")[level]
        if index >= 12:
            from .atlas import skyline

            skyline(c, index, j, x, t)
        elif index in (0, 2, 11):
            box(c, col, x, 231, 116, 24)
            if (j % 2 and index != 2) or (index == 2 and j in (1, 4)) or index == 11:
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
                if visual:
                    for rib in range(5):
                        box(c, col, x + k % 3 * 27 + 4 + 4 * rib, 222 - 14 * (k // 3), 1, 7)
        elif index == 8:
            continue
        elif index == 3:
            for k in range(4):
                h = 16 + ((k + j * 3) * 31) % 62
                box(c, col, x + 22 * k, 255 - h, 21, h)
                for a in range(0, h - 6, 8):
                    box(c, GOLD, x + 22 * k + 4, 259 - h + a, 4, 2)
                    box(c, "#8abfc3", x + 22 * k + 12, 259 - h + a, 4, 2)
        elif index == 5:
            box(c, col, x, y - 8, 76, 263 - y)
            pg.draw.ellipse(c, col, (x, y - 14, 76, 14))
            box(c, col, x + 82, y - 35, 8, 290 - y)
            box(c, RED, x + 82, y - 36, 8, 4)
            line(c, PALE, x + 1, y, x + 74, y)
        elif index in (1, 7, 10):
            h = (22, 18, 34, 25, 49, 34, 85, 26, 47, 62, 16, 23)[index] + j * 19 % 29
            pg.draw.polygon(c, col, [(x - 54, 255), (x, 255 - h), (x + 21, 263 - h), (x + 88, 255)])
            if index in (1, 7, 10):
                line(c, INK, x + 27, 254, x + 31, y - 8, 4)
                for a in (-1, 1):
                    for b in range(3):
                        line(c, col, x + 31, y - 8, x + 31 + a * (19 - 4 * b), y + 7 - 11 * b, 4)

    if visual:
        details(c, index, level, t, camera)
        from .locality import traffic
        from .voyage import ALL_PORTS

        traffic(c, index, t, camera, ALL_PORTS[index][5])


def weather_scene(g, c, camera):
    t, m = g.clock, g.mission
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
    front = g.charter and 2 < g.elapsed < 8
    if not g.sky and not front:
        return
    shade = pg.Surface((640, 360), pg.SRCALPHA)
    strength = sin(pi * (g.elapsed - 2) / 6) ** 2 if front else 0
    shade.fill((12, 30, 61, round((0, 49, 90)[g.sky] + 32 * strength)))
    c.blit(shade, (0, 0))
    if g.sky == 2 and t % 6 < 0.26:
        for x, y, u, v in [(485, 0, 458, 80), (458, 80, 475, 76), (475, 76, 443, 125)]:
            line(c, "#c4e8ff", x, y, u, v, 3)
    for j in range(60 if g.sky == 1 else 180 if g.sky == 2 else round(38 * strength)):
        x = (j * 73 + t * g.wind * 10) % 650
        y = (j * 53 + t * (120 + 70 * g.sky)) % 360
        line(c, "#99bfd3", x, y, x + g.wind * 0.5, y + 3 * max(1, g.sky))


def obstacle_y(kind, altitude, height, lane):
    # Acuan tinggi adalah peti. Rotor berada sekitar 32 piksel di atasnya.
    anchor = DECK - 5 - 6 * height - 3 * lane
    if kind == "M":
        return round(anchor + 16)
    if kind == "K":
        return round(anchor - 43)
    return round(anchor - 10 + 23 * max(-1, min(1, (altitude - height) / 1.9)))


def obstacles(g, c, screen):
    for i, kind in enumerate(g.hazards):
        u, h = g.hazard(i)
        x = screen(u)
        if x < -50 or x > 690:
            continue
        y = obstacle_y(kind, g.live.altitude, h, g.lane_z)
        danger = collision(kind, h, g.live.altitude)
        tint = RED if danger else MINT
        if kind == "B" and g.mission.index in (6, 9):
            rival = pg.Surface((68, 34), pg.SRCALPHA)
            drone(rival, 34, 31, g.clock, False)
            c.blit(pg.transform.scale(rival, (34, 16)), (x - 17, y - 8))
            box(c, RED, x - 4, y, 8, 3)
        elif kind == "B":
            for j in range(3):
                a = x + 13 * (j - 1)
                b = y + (j % 2) * 3
                wing = round(4 * sin(g.clock * 9 + j))
                for side in (-1, 1):
                    line(c, WHITE, a, b, a + 8 * side, b - wing, 2)
                box(c, INK, a - 3, b, 6, 2)
                box(c, GOLD, a - 5, b, 2, 2)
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
            line(c, INK, x, 0, x, y - 4, 4)
            for j in range(30, y - 6, 11):
                box(c, GOLD, x - 2, j, 5, 4)
            box(c, INK, x - 10, y - 6, 20, 7)
            box(c, RED, x - 9, y - 5, 18, 4)
        if g.release is not None or g.x > u + 1.5:
            continue
        # Status hanya menyatakan ruang vertikal pada saat ini.
        label = ("↓ 12 m" if kind == "K" else "↑ 20 m") if danger else "Ruang OK"
        top = 34 if x < 225 and not g.expedition else 59
        if g.expedition and g.mode == "ready":
            top = 85
        if x < 225 and g.live.altitude > 22:
            top = 160
        if x >= 350 and g.instruments:
            top = 105
        panel(c, x - 32, top, 64, 17, ui.PINE if not danger else ui.COCOA, tint)
        txt(c, label, x, top + 2, 11, tint, True)
        for side in (-1, 1):
            a = x + side * 25
            line(c, tint, a, y - 5, a, y + 5, 2)


def service(c, t, g):
    # Modul lama turun ke rel kiri. Modul pengganti masuk dari kanan.
    def ease(v):
        v = max(0, min(1, v))
        return v * v * (3 - 2 * v)

    x = 244
    box(c, ui.COCOA, 144, 211, 198, 10)
    for u in range(146, 341, 9):
        box(c, ui.BRASS, u, 212, 6, 2)
    for side, f, ratio in ((-1, t, g.battery / g.capacity), (1, 1 - t, 0.8 if g.quick else 1)):
        u = x + side * round(79 * ease((f - 0.18) / 0.28))
        v = round(174 + 26 * ease(f / 0.18))
        box(c, INK, u - 16, v - 2, 32, 14)
        box(c, ui.PAPER, u - 14, v, 28, 10)
        for k in range(5):
            box(
                c,
                (ui.TEAL if side > 0 else ui.CORAL) if k < round(5 * ratio) else ui.COCOA,
                u - 12 + k * 5,
                v + 2,
                4,
                6,
            )
        box(c, ui.BRASS, u - 6, v + 12, 12, max(0, 212 - v - 12))
    panel(c, 146, 100, 198, 26, ui.PINE, ui.BRASS)
    txt(
        c,
        "Lepas baterai" if t < 0.42 else "Pasang baterai" if t < 0.86 else "Cek rotor",
        245,
        106,
        13,
        WHITE,
        True,
    )


def dock(g, c):
    sea(c, g.level, g.clock, 0, port=True)
    landscape(g, c, 0)
    if not g.lesson:
        panel(c, 14, 12, 612, 64, ui.PINE, ui.BRASS)
        box(c, ui.CORAL, 17, 16, 5, 56)
        txt(
            c, f"{MODES[g.choice]}  /  {g.mission.index + 1:02}    {g.route.name}", 29, 21, 19, GOLD
        )
        txt(c, f"{SKY[g.sky]}    {order(g)}    Angin {g.wind:+.1f} m/s", 29, 49, 13, PALE)
        total = g.mission.total - int(g.expedition and g.mission.index % 3 == 2)
        txt(c, f"KIRIMAN  {g.leg + 1}/{total}", 484, 25, 14, MINT)
        txt(
            c,
            ("+ Operasi" if total < g.mission.total else dispatch.CONTRACTS[g.contract]),
            485,
            49,
            12,
            GOLD,
        )
        if g.daily:
            panel(c, 14, 83, 333, 25, ui.PINE, ui.BRASS)
            txt(c, "Bonus harian +45   " + ops.daily_goal(g), 23, 88, 13, GOLD)
    box(c, INK, 0, 230, 343, 17)
    for i in range(14):
        box(c, "#bf7651", i * 25, 230, 24, 5)
        box(c, "#744553", i * 25, 236, 22, 6)
    for i in range(4):
        box(c, INK, 22 + i * 94, 246, 13, 34)
    t = min(
        1,
        g.fx
        / (
            g.load_time
            if g.mode == "load"
            else (0.8 if g.quick else 1.6)
            if g.mode == "charge"
            else 1.15
        ),
    )
    x = 244 + 445 * (1 - t) ** 2 if g.mode == "return" else 244
    y = 160 if g.mode in ("dock", "charge") else 160 + 3 * sin(g.clock * 4)
    if g.mode == "return":
        y += 48 * max(0, (t - 0.62) / 0.38)
        box(c, INK, 201, 220, 86, 10)
        for k in range(6):
            box(c, MINT, 205 + k * 14, 220, 9, 3)
    elif g.mode in ("dock", "charge"):
        y += 48
    elif g.mode == "load":
        y += 48 * max(0, 1 - t * 3)

    if g.mode in ("dock", "charge"):
        for u in (222, 256):
            box(c, ui.COCOA, u, 203, 12, 19)
            box(c, ui.SUN, u, 203, 12, 3)
    drone(c, x, y, 0 if g.mode in ("charge", "dock") else g.clock, False, 2)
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
    if g.mode == "charge":
        service(c, t, g)
    from .ports import charter_allowed, premium

    # Formulir muatan. Tempat tombol dan bidang klik mengikuti tata letak dermaga.
    panel(c, 362, 88, 258, 143, ui.COCOA, ui.COCOA)
    panel(c, 364, 89, 254, 138, ui.PAPER, ui.BRASS)
    box(c, ui.PINE, 366, 91, 250, 22)
    txt(c, ops.briefing(g), 375, 95, 12, ui.PAPER)
    for i in range(12):
        box(c, ui.SAND, 373 + i * 20, 144, 13, 1)
    visual.crate(c, 388, 128, g.cargo, 2)
    txt(c, f"{CARGO[g.cargo]}   {MASS[g.cargo]} kg", 411, 119, 15, ui.COCOA)
    txt(
        c,
        f"Daya {g.battery:.0f}/{g.capacity}   Rotor {min(g.rotors)}%   {g.temperature:.0f}°",
        375,
        150,
        12,
        ui.PINE,
    )
    if g.mode == "charge":
        for j in range(20):
            box(c, ui.TEAL if j < round(t * 20) else ui.SAND, 377 + 11 * j, 180, 9, 6)
    elif g.lesson:
        txt(c, "Peti obat untuk Aruna", 376, 175, 12, ui.PINE)
    else:
        panel(c, 371, 171, 238, 22, ui.CORAL if g.special else ui.PINE, ui.BRASS)
        txt(
            c,
            "F   "
            + ("Titipan aktif  +35" if g.special else "Titipan " + ops.order_request(g) + "  +35"),
            378,
            175,
            12,
            WHITE,
        )
    note = (
        f"Servis   {t:.0%}"
        if g.mode == "charge"
        else f"Isi daya dulu • min. {g.minimum_power}"
        if g.battery < g.minimum_power
        else f"{g.ship_name}   /   {METHODS[g.rig]}   /   +{g.left - g.mission.total + g.leg} peti"
    )
    txt(c, note, 376, 201, 12, ui.CORAL if g.battery < g.minimum_power else ui.PINE)
    if g.mode == "dock" and (charter_allowed(g) or (g.charter and not g.locked)):
        label = ("N   Kontrak prioritas", "Obat → Elektronik", "Elektronik → Obat")[g.charter]
        if g.charter:
            label = ("N   " if charter_allowed(g) else "") + label + f"  +{premium(g)} bersih"
        ui.sign(c, pg.Rect(15, 85, 287, 28), label, bool(g.charter), 12)
        if g.charter:
            panel(c, 15, 114, 287, 22, ui.PINE, ui.BRASS)
            txt(c, "Ganti 2 peti  •  Hembusan 2–8 s", 23, 118, 11, WHITE)
    if g.expedition and g.mode == "dock":
        from .expedition import BYPASS, GOALS

        if g.direct:
            ui.sign(
                c,
                BYPASS,
                "Y  Memutar • −9 daya" if g.detour else "Y  Hindari 1 rintangan −9",
                bool(g.detour),
                12,
            )
        row = 114 if charter_allowed(g) else 85
        if not g.charter or g.locked:
            panel(c, 15, row, 287, 25, ui.PINE, ui.BRASS)
            txt(c, "+25  " + GOALS[g.order_id], 22, row + 5, 12, GOLD)
    panel(c, 10, 238, 619, 114, ui.PINE, ui.BRASS)
    if g.mode == "dock":
        for x, w, msg in (
            (17, 155, "C   " + METHODS[g.rig]),
            (177, 135, "B Penuh  −5"),
            (317, 140, "G 80%  −2"),
            (462, 156, "T  " + ("Aruna", "Bima")[g.target] if g.convoy else "P  Jeda"),
        ):
            ui.sign(c, pg.Rect(x, 243, w, 27), msg, False, 12)
    else:
        txt(c, g.route.name, 25, 249, 14, GOLD)
        txt(c, "Tim dermaga", 226, 249, 13, WHITE)
        controls.draw(g, c)
    if g.mode == "dock":
        for j, r in enumerate(BINS):
            ui.enamel(c, r, j == g.bin, "sand")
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
            if g.convoy and not g.locked and not g.charter:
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
        if g.mode == "run" and g.osd:
            from .ports import radio

            message = radio(g)
            if message and not g.instruments and not g.special:
                panel(c, 388, 34, 245, 23, ui.PINE, ui.BRASS)
                txt(c, message, 395, 39, 11, WHITE)
        if g.mode == "run" and g.mission.index != 4:
            goal = {
                1: f"Ekspres {6.6 * (g.leg + 1) - g.flight_seconds:.1f} s",
                2: f"Medis {10 - g.elapsed:.1f} s",
                4: "Pusat ±0,15 m",
            }.get(g.contract)
            if g.mission.index == 1 and g.contract == 0:
                goal = f"Darurat {10 - g.elapsed:.1f} s"
            if goal:
                panel(c, 228, 36, 156, 21, ui.PINE, ui.BRASS)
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
        panel(c, 9, 277, 622, 77, ui.PINE, ui.BRASS)
        box(c, ui.PINE, 13, 280, 614, 19)
        if g.mode == "ready":
            if g.expedition:
                from .expedition import ready as briefing

                briefing(g, c)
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
                panel(c, 450, 61, 178, 23, ui.PINE, ui.BRASS)
                txt(c, f"Rotor kiri {g.rotors[0]}% • Servis", 455, 66, 12, GOLD)
            if g.special and not g.instruments:
                panel(c, 391, 35, 242, 23, ui.PINE, ui.BRASS)
                txt(c, ops.REQUESTS[ops.order_request(g)], 397, 39, 11, GOLD)
            if g.instruments:
                panel(c, 386, 36, 248, 64, ui.PINE, ui.BRASS)
                txt(
                    c,
                    f"KF {g.sensor_v:+.2f}   Lepas {g.sensor_wait:.1f} ±{g.sensor_margin:.1f} s",
                    393,
                    77,
                    11,
                    MINT,
                )
                txt(
                    c,
                    f"Rotor {min(g.rotors)}%    {g.temperature:.0f}°C    {g.left} peti",
                    393,
                    40,
                    12,
                )
                txt(c, f"{g.solver}   Emas = prediksi   Putih = bantu", 393, 58, 11, GOLD)
            ready = bool(g.assist and aim_ready(g))
            if blocked and not g.restricted() and g.x < g.gate and g.target == g.order_ship:
                idx = int(g.x >= 21 and len(g.hazards) > 1)
                kind = g.hazards[idx]
                hx, _ = g.hazard(idx)
                msg = ("↓ 12 m" if kind == "K" else "↑ 19 m") + f"    {max(0, hx - g.x):.0f} m"
            if g.expedition and g.osd and not g.instruments:
                from .expedition import GOALS

                label = (
                    GOALS[g.order_id]
                    if g.objective is None
                    else ("Target tercapai" if g.objective else "Target terlewat")
                )
                if g.objective is None and (g.order_id <= 4):
                    label = label.split(" di ")[0] + (
                        f"  {g.x:.0f}/20 m" if g.order_id < 4 else f"  {g.x:.0f} m"
                    )
                panel(c, 8, 35, 216, 22, ui.PINE, ui.BRASS)
                txt(c, label, 14, 39, 11, GOLD)
            if g.drop_job:
                msg = "Kait terbuka"
                ready = False
            elif not g.osd and not ready and not g.warning:
                msg = "H   Tampilkan bantuan"
            txt(c, "LEPAS" if ready else msg, 20, 282, 14, RED if g.warning else MINT)
            if blocked and g.x < g.gate:
                for j, k in enumerate(g.hazards):
                    pos, _ = g.hazard(j)
                    marker = 27 + int(pos / g.gate * 390)
                    box(c, GOLD if g.x <= pos else MINT, marker - 2, 302, 4, 15)
                box(c, WHITE, 27 + 390 * g.x / g.gate, 302, 3, 15)
            txt(c, f"{g.live.speed:.1f} m/s", 359, 283, 12, WHITE)
            if g.osd:
                from .ports import radar

                radar(c, g)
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
                txt(c, f"Beban kabel ~{g.max_tension:.1f} N maks.", 340, 284, 13, MINT)
            controls.draw(g, c)
        else:
            done = g.mode in ("win", "lose")
            if done and g.fx > (1.55 if g.hit else 0.7):
                panel(c, 132, 96, 376, 124, ui.PINE, ui.BRASS)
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
            if g.expedition and g.hit and g.objective:
                note = "Target +25  •  Bantuan " + str(g.aid)
            if not g.hit and not g.warning and g.release is not None:
                panel(c, 75, 242, 490, 25, ui.PINE, ui.BRASS)
                tip = (
                    "Pilih parasut atau winch dengan C"
                    if g.quality == "Rusak"
                    else "T  Pilih " + g.ship_name
                    if g.target != g.order_ship
                    else f"Selisih {g.offset:+.2f} m • Lepas "
                    + ("lebih awal" if g.offset > 0 else "lebih lambat")
                )
                txt(c, tip, 320, 247, 13, GOLD, True)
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
                panel(c, 112, 243, 420, 28, ui.PINE, ui.BRASS)
                txt(c, g.warning_text, 320, 249, 13, GOLD, True)
        if g.compare and getattr(g, "analysis_job", None):
            txt(c, "Menghitung galat…", 320, 105, 14, GOLD, True)
        elif g.compare:
            comparison(g, c)
        elif g.diag and g.mode in ("win", "lose", "result"):
            panel(c, 122, 78, 396, 181, ui.PINE, ui.BRASS)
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
