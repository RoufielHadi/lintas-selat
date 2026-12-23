"""Tampilan kampanye Nusantara, dermaga dan lintasan."""

from math import cos, pi, sin

import pygame as pg

from .art import DECK, GOLD, INK, MINT, RED, WHITE, box, drone, line, panel, sea, txt
from .menus import EDGE, MODES, PALE, STEEL
from .voyage import BINS, CARGO, CELLS, GO, LABEL, MASS, SKY, Mission, collision, obstacle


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
    return " / ".join(LABEL[k] for k in g.hazards) or "Jalur bebas"


def board(g, c):
    m = Mission(g.choice, g.cursor)
    sea(c, m.port[2], g.clock, 0)
    panel(c, 20, 14, 600, 331, "#0e1c32", EDGE)
    txt(c, "Rute Nusantara", 39, 29, 23, WHITE)
    txt(c, MODES[g.choice].upper(), 250, 35, 15, MINT)
    total = sum(g.stars.get(f"{g.choice}-{i}", 0) for i in range(12))
    star(c, 515, 43, GOLD)
    txt(c, f"{total:02} / 36", 534, 35, 14, GOLD)
    line(c, EDGE, 39, 65, 601, 65)
    for i, r in enumerate(CELLS):
        active = i == g.cursor
        unlocked = g.unlocked(i)
        fill = GOLD if active else STEEL if unlocked else "#142740"
        panel(c, *r, fill, WHITE if active else EDGE)
        ink = INK if active else WHITE if unlocked else "#6883a3"
        txt(c, f"{i + 1:02}", r.centerx, r.y + 4, 18, ink, True)
        count = g.stars.get(f"{g.choice}-{i}", 0)
        if count:
            for a in range(count):
                star(c, r.centerx + 19 * (a - (count - 1) / 2), r.y + 33, INK if active else GOLD)
        else:
            txt(c, "Buka" if unlocked else "Terkunci", r.centerx, r.y + 28, 11, ink, True)
    panel(c, 39, 196, 561, 72, STEEL, EDGE)
    txt(c, m.port[0], 54, 205, 18, GOLD)
    txt(c, f"{SKY[m.sky]}    {m.total} kiriman    {6 - g.choice} cadangan", 280, 208, 13, WHITE)
    desc = " / ".join(LABEL[k] for k in m.hazards(0)) or "Latihan membidik"
    txt(c, f"{m.port[1]}    •    {desc}", 54, 237, 13, MINT)
    txt(c, "ESC Kembali     Panah pilih level", 40, 295, 13, PALE)
    ok = g.unlocked(g.cursor)
    panel(c, *GO, GOLD if ok else STEEL)
    txt(
        c,
        "ENTER  Mulai" if ok else "Selesaikan " + str(g.cursor),
        GO.centerx,
        295,
        14,
        INK if ok else WHITE,
        True,
    )


def landscape(g, c, camera):
    m = g.mission
    t = g.clock
    # Siluet pelabuhan fiktif dengan motif berbeda di setiap lokasi.
    for j in range(7):
        x = int(j * 115 - camera * 1.2 + 31 * m.index) % 790 - 80
        y = 214 + (j * 29 + m.index * 11) % 29
        col = ("#374666", "#473454", "#245269")[g.level]
        if m.index in (0, 2, 11):
            if j % 2 or m.index == 11:
                for k in (0, 42):
                    line(c, col, x + k, 254, x + k, 184, 5)
                    line(c, col, x + k, 236, x + 42 - k, 186, 3)
                line(c, col, x - 18, 185, x + 83, 185, 5)
                line(c, col, x, 184, x + 14, 161, 3)
                line(c, col, x + 14, 161, x + 70, 184, 2)
                line(c, col, x + 68, 185, x + 68, 208)
                box(c, GOLD, x + 66, 208, 5, 3)
            for k in range(5):
                box(c, col, x + k % 3 * 27, 241 - 14 * (k // 3), 26, 13)
                box(
                    c,
                    ("#bc6b4e", "#548e94", "#d4a657")[(j + k) % 3],
                    x + k % 3 * 27 + 1,
                    242 - 14 * (k // 3),
                    24,
                    9,
                )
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
    if not m.sky:
        return
    shade = pg.Surface((640, 360), pg.SRCALPHA)
    shade.fill((12, 30, 61, 54 if m.sky == 1 else 116))
    c.blit(shade, (0, 0))
    if m.sky == 2 and t % 6 < 0.26:
        for x, y, u, v in [(485, 0, 458, 80), (458, 80, 475, 76), (475, 76, 443, 125)]:
            line(c, "#c4e8ff", x, y, u, v, 3)
    for j in range(60 if m.sky == 1 else 180):
        x = (j * 73 + t * g.wind * 10) % 650
        y = (j * 53 + t * (120 + 70 * m.sky)) % 360
        line(c, "#99bfd3", x, y, x + g.wind * 0.5, y + 3 * m.sky)


def obstacles(g, c, screen):
    for i, kind in enumerate(g.hazards):
        u, h = obstacle(kind, i, g.elapsed)
        x = screen(u)
        y = DECK - 5 - round(6 * h)
        if g.x > u + 2:
            continue
        danger = collision(kind, h, g.live.altitude) or (
            kind == "B" and abs(g.live.altitude - 16) < 2.5
        )
        tint = RED if danger else MINT
        if kind == "B":
            for j in range(3):
                a = x + 14 * (j - 1)
                b = y - 11 + (j % 2) * 5
                wing = round(6 * sin(g.clock * 12 + j))
                for side in (-1, 1):
                    line(c, WHITE, a, b, a + 9 * side, b - wing, 2)
                box(c, INK, a - 4, b, 8, 3)
                box(c, GOLD, a - 6, b, 3, 2)
        elif kind == "M":
            box(c, INK, x - 4, y, 9, 255 - y)
            for a in range(y, 250, 12):
                box(c, RED, x - 3, a, 7, 6)
            box(c, GOLD, x - 6, y - 2, 13, 5)
            box(c, INK, x - 15, 249, 30, 8)
        else:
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
    panel(c, 14, 12, 612, 64)
    txt(c, f"{MODES[g.choice]}  /  {g.mission.index + 1:02}    {g.route.name}", 29, 21, 19, GOLD)
    txt(c, f"{SKY[g.mission.sky]}    {order(g)}    Angin {g.wind:+.1f} m/s", 29, 49, 13, PALE)
    txt(c, f"KIRIMAN  {g.leg + 1}/{g.mission.total}", 484, 25, 14, MINT)
    box(c, INK, 0, 230, 343, 17)
    for i in range(14):
        box(c, "#bf7651", i * 25, 230, 24, 5)
        box(c, "#744553", i * 25, 236, 22, 6)
    for i in range(4):
        box(c, INK, 22 + i * 94, 246, 13, 34)
    t = min(1, g.fx / 1.15)
    x = 244 + 445 * (1 - t) ** 2 if g.mode == "return" else 244
    y = 160 + 3 * sin(g.clock * 4)
    drone(c, x, y, g.clock, False, 2)
    if g.mode != "return":
        a = t if g.mode == "load" else 0
        px = 90 + 154 * min(1, a * 1.6)
        py = 207 - max(0, a - 0.625) * 76
        box(c, INK, 48, 221, 236, 10)
        for j in range(17):
            box(c, PALE, 51 + 13 * j, 223, 7, 3)
        box(c, INK, px - 18, py - 14, 36, 28)
        box(c, (WHITE, "#64d4ef", GOLD)[g.bin], px - 16, py - 12, 32, 24)
        txt(c, (" + ", "H2O", "BOX")[g.bin], px, py - 9, 15, RED if not g.bin else INK, True)
    panel(c, 363, 103, 252, 119)
    txt(c, "MANIFEST KAPAL", 380, 117, 13, MINT)
    txt(c, f"{CARGO[g.cargo]}  {MASS[g.cargo]} kg", 380, 140, 18, WHITE)
    txt(c, f"Cadangan   {g.left - g.mission.total + g.leg}", 380, 175, 13, PALE)
    txt(c, "Baterai diganti di dermaga", 380, 196, 12, PALE)
    panel(c, 12, 274, 616, 78)
    if g.mode == "dock":
        for j, r in enumerate(BINS):
            panel(c, *r, GOLD if j == g.bin else STEEL)
            txt(c, CARGO[j], r.centerx, r.y + 9, 14, INK if j == g.bin else WHITE, True)
        panel(c, *GO, MINT)
        txt(c, "ENTER  Muat", GO.centerx, 294, 14, INK, True)
        txt(
            c,
            "Peti salah. Cocokkan dengan manifest."
            if g.warning
            else "← → Pilih peti sesuai manifest              ESC Peta",
            34,
            329,
            13,
            RED if g.warning else WHITE,
        )
    else:
        txt(
            c,
            "Kembali ke dermaga" if g.mode == "return" else "Mengunci muatan",
            320,
            290,
            16,
            GOLD,
            True,
        )
        box(c, STEEL, 64, 323, 512, 6)
        box(c, MINT, 64, 323, 512 * t, 6)


def campaign_view(g, c, scene, comparison):
    if g.mode == "board":
        return board(g, c)
    if g.mode in ("dock", "load", "return"):
        dock(g, c)
    else:
        scene(g, c)
        panel(c, 12, 52, 616, 22)
        txt(
            c,
            f"LV {g.mission.index + 1:02}   {SKY[g.mission.sky]}   {CARGO[g.cargo]}    {order(g)}",
            22,
            56,
            12,
            GOLD,
        )
        txt(c, f"Tinggi {g.live.altitude:4.1f} m", 506, 56, 12, MINT)
        panel(c, 9, 277, 622, 77)
        if g.mode == "ready":
            txt(c, "ENTER  Terbang      ↑ ↓ Ketinggian      ← → Laju", 26, 287, 15, GOLD)
            txt(c, "Tiang / burung: naik ke 20 m. Kabel: turun ke 12 m.", 26, 310, 13)
            txt(c, "SPASI saat penanda di zona hijau. Batas 10 detik.", 26, 331, 13, MINT)
        elif g.mode == "run":
            delta = g.prediction.offset(g.route, g.elapsed)
            blocked = g.x < g.gate
            msg = (
                "Lewati rintangan dulu"
                if blocked
                else "SPASI  LEPAS!"
                if abs(delta) <= 1.5
                else "Dek terlewat"
                if delta > 0
                else "Dek mendekat"
            )
            if blocked and g.x >= 21 and len(g.hazards) > 1:
                msg = "Rintangan kedua"
            txt(c, msg, 24, 285, 16, RED if g.warning else MINT)
            txt(c, f"{g.live.speed:4.1f} m/s    Target {delta:+5.1f} m", 362, 287, 14)
            box(c, EDGE, 27, 313, 586, 8)
            box(c, MINT if not blocked else PALE, 275, 310, 90, 14)
            box(c, GOLD, 317 + min(290, max(-290, 30 * delta)), 305, 6, 23)
            txt(c, "↑ ↓ Manuver    ← → Laju    SPASI Lepas    P Jeda    ESC Peta", 24, 333, 12)
        elif g.mode == "drop":
            txt(c, "Paket mengudara", 25, 289, 16, GOLD)
            box(c, STEEL, 25, 315, 585, 5)
            box(c, MINT, 25, 315, 585 * (g.elapsed - g.release) / g.flight.t, 5)
            txt(c, "TAB Grafik numerik    P Jeda", 25, 332, 12)
        else:
            done = g.mode in ("win", "lose")
            if done:
                panel(c, 132, 96, 376, 124)
                final = g.mission.index == 11
                msg = (
                    (MODES[g.choice] + " tamat!" if final else "Level selesai")
                    if g.hit
                    else "Cadangan habis"
                )
                txt(c, msg, 320, 110, 21, GOLD, True)
                if g.hit:
                    for i in range(3):
                        star(c, 290 + 30 * i, 155, GOLD if i < g.rating else EDGE)
                for j in range(32):
                    x = 105 + 430 * (j * 37 % 43) / 43
                    y = 78 + int((j * 79 + g.fx * (32 + j)) % 178)
                    if x < 134 or x > 506 or y > 220 or y < 94:
                        box(c, (GOLD, MINT, WHITE)[j % 3], x, y, 4, 3)
                txt(
                    c,
                    "Gagal menyimpan"
                    if g.hit and not g.saved
                    else f"Skor {g.score}    Gagal {g.errors}    Kombo {g.streak}",
                    320,
                    183,
                    14,
                    WHITE,
                    True,
                )
            note = g.reason or (
                f"Tepat sasaran!  Kombo x{g.streak}"
                if g.hit
                else "Terlalu awal"
                if g.offset < 0
                else "Terlambat"
            )
            txt(c, note, 25, 286, 16, MINT if g.hit else RED)
            if g.release is not None:
                txt(c, f"Selisih {g.offset:+.2f} m    TAB Grafik", 25, 309, 13)
            nxt = (
                "Peta"
                if g.mode == "win" and g.mission.index == 11
                else "Level berikut"
                if g.mode == "win"
                else "Coba lagi"
                if g.mode == "lose"
                else "Pulang ke dermaga"
            )
            txt(c, "ENTER " + nxt + "      R Ulang level    ESC Peta", 25, 330, 13, GOLD)
        if g.compare:
            comparison(g, c)
    if g.paused:
        panel(c, 175, 136, 290, 48)
        txt(c, "JEDA    P untuk lanjut", 320, 152, 15, WHITE, True)
