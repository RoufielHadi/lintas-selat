"""Sepuluh bab. Level dan kunci bintang lama tetap dipakai."""

from math import sin

import pygame as pg

SWITCH = pg.Rect(12, 59, 111, 25)
BYPASS = pg.Rect(15, 143, 216, 26)
CHAPTERS = (
    ("Kapal pertama", "Pendaratan", "Dermaga pulih. Pinisi menanti di Makassar."),
    ("Rute pinisi", "Motor lemah", "Suku cadang tiba. Kawal armada timur."),
    ("Selat timur", "Evakuasi", "Awak selamat. Badai bergerak ke Papua."),
    ("Malam darurat", "Derek", "Alur Surabaya dibuka. Singapura memanggil."),
    ("Jalur industri", "Kanal", "Lintasan aman. Kejar jadwal Manila."),
    ("Lampu pelabuhan", "Kabut", "Suar menyala. Bawa data ke Lisboa."),
    ("Laut utara", "Konvoi", "Konvoi berlabuh. Seberangi Atlantik."),
    ("Lintas kanal", "Badai", "Kanal dibuka. Tim Afrika butuh logistik."),
    ("Tanjung angin", "Hembusan", "Stasiun aktif. Kirim bantuan ke Australia."),
    ("Feri terakhir", "Pendaratan", "Cek enam sertifikat di Atlas untuk final."),
)
# Panggilan singkat. Petunjuk selalu menyebut tindakan yang dapat dilakukan pemain.
MESSAGES = (
    "Priok • Tunggu aba-aba hijau sebelum melepas.",
    "Benoa • Rem di jalur kapal wisata atau putar lewat Y.",
    "Belawan • Sisakan daya untuk pendekatan terakhir.",
    "Makassar • Pantau arah angin di atas pinisi.",
    "Labuan Bajo • Tekan Q saat sekoci dalam jangkauan.",
    "Balikpapan • Jaga suhu motor di jalur tanker.",
    "Bitung • Waspadai drone lain di depan konvoi.",
    "Sorong • Gunakan Tab saat pandangan terbatas.",
    "Ambon • Cek daya, konsumsi di teluk lebih tinggi.",
    "Jayapura • Bidik rapat, zona dek hanya ±1,2 m.",
    "Kupang • Siapkan koreksi untuk angin depan.",
    "Perak • Jaga jarak saat konvoi bermanuver.",
    "Singapura • Perhatikan kecepatan di alur sibuk.",
    "Laem Chabang • Naik sebelum melintasi tiang.",
    "Da Nang • Cek nama kapal sebelum melepas.",
    "Manila • Perhatikan energi saat dek naik.",
    "Busan • Pilih Y di dermaga untuk memangkas risiko.",
    "Yokohama • Pantau kapal kedua lewat radar.",
    "Lisboa • Gunakan layar kapal sebagai petunjuk angin.",
    "Rotterdam • Atur laju di koridor industri.",
    "Helsinki • Ikuti perubahan arah konvoi.",
    "New York • Jangan naik di bawah kabel.",
    "Balboa • Lewati tiang dan kawanan burung.",
    "Santos • Periksa angin sebelum membuka parasut.",
    "Tanger Med • Naik melewati tiang terminal.",
    "Dakar • Baca jarak burung pada radar.",
    "Cape Town • Pantau hembusan di balik gunung.",
    "Fremantle • Turunkan ketinggian di bawah kabel.",
    "Darwin • Jaga daya di lintasan mangrove.",
    "Sydney • Bersiap mendarat setelah kiriman terakhir.",
)


def ready(g, c):
    from .art import GOLD, MINT, WHITE, panel, txt

    if g.detour:
        message = "Koridor luar • satu rintangan dilewati, biaya 9 daya."
    elif g.leg == 0:
        message = MESSAGES[g.mission.index]
    elif g.mission.index % 3 == 2 and g.leg == g.mission.total - 2:
        message = (
            "Berikutnya • "
            + CHAPTERS[g.mission.index // 3][1]
            + "  /  bantuan +"
            + str(3 * g.aid)
            + " s"
        )
    elif g.rig == 2:
        message = "Winch • redakan ayunan sebelum menurunkan peti."
    elif g.cargo == 1:
        message = "Air • percepat perlahan agar muatan tidak berguncang."
    else:
        message = "Target tanpa tabrakan memberi +25 dan bantuan operasi."
    panel(c, 78, 34, 484, 48, "#103f39", "#bda663")
    txt(c, message, 320, 40, 13, WHITE, True)
    txt(
        c,
        GOALS[g.order_id] + "    •    C  " + ("Bebas", "Parasut", "Winch")[g.rig],
        320,
        60,
        12,
        GOLD if g.order_id != 4 else MINT,
        True,
    )


# Tugas sekunder sebelum gerbang. Kriteria berbeda per rute dan leg.
GOALS = (
    "Pelan • ≤8,2 m/s di 20 m",
    "Cepat • ≥10 m/s di 20 m",
    "Hemat • pakai ≤11 daya di 20 m",
    "Stabil • |laju naik| ≤1 di 20 m",
    "Pindai • Q pada 9–35 m",
    "Presisi • pusat ±0,40 m",
    "Lembut • benturan <20 J",
)
ORDERS = (5, 0, 3, 1, 4, 2, 1, 6, 0, 3, 2, 5, 1, 0, 3, 6, 2, 5, 3, 0, 1, 5, 0, 6, 2, 1, 3, 5, 2, 0)


def closing(g):
    return g.expedition and g.mission.index % 3 == 2 and g.leg == g.mission.total - 1


def support(g):
    prefix = f"{g.choice}-{g.mission.index // 3}/"
    return min(3, sum(code.startswith(prefix) for code in g.support))


def setup(g):
    g.swing_angle = g.swing_rate = g.slosh = g.slosh_rate = 0.0
    g.objective = None
    g.diversion = None
    g.detour = 0
    g.direct = g.hazards
    g.order_id = ORDERS[g.mission.index]
    if g.mission.index == 0 and g.leg == 1:
        g.order_id = 3
    elif g.leg and g.order_id != 4:
        g.order_id = (g.order_id + g.leg) % len(GOALS)
        if g.order_id == 4:
            g.order_id = 5


def choose_lane(g):
    if not g.expedition or not g.direct:
        return
    g.detour = 0 if g.detour else 9
    g.hazards = g.direct[:-1] if g.detour else g.direct
    g.time_scale = (0, 0.78, 0.89, 1.0)[g.choice] if g.gate else 1.0
    g.forecasts.clear()


def check(g):
    if g.objective is not None:
        return
    if g.order_id == 4:
        if g.scanned or g.x > 35:
            g.objective = g.scanned
    elif g.x >= 20 and g.order_id < 4:
        g.objective = (
            g.live.speed <= 8.2,
            g.live.speed >= 10,
            g.start_charge - g.battery <= 11,
            abs(g.live.climb) <= 1,
        )[g.order_id]
    if g.objective is False and g.mission.index > 0:
        g.diversion = g.elapsed


def award(g):
    if g.order_id == 5:
        g.objective = g.radial <= 0.4
    if g.order_id == 6:
        g.objective = g.flight.energy < 20
    if g.objective and not g.passed:
        g.bonus += 25
        g.support.add(f"{g.choice}-{g.mission.index // 3}/{g.mission.index}/{g.leg}")
        g.aid = support(g)
    else:
        g.objective = False


def operation(g):
    from . import horizon

    horizon.begin(g, g.mission.index, chapter=True)


def complete(g):
    from . import career

    g.leg += 1
    g.hit = True
    g.score += 100 if g.clean_run else 70
    first = g.mission.index // 3 not in g.chapters
    g.chapters.add(g.mission.index // 3)
    g.credits += 60 * first
    g.victory()
    career.finish_leg(g, True)
    g.reward = g.receipt + 60 * first
    g.mode = "rescue"


def wind_accel(g, v, t):
    # Autopilot mengimbangi angin rata-rata, sebagian hembusan masih terasa.
    gust = g.weather.breeze(t)
    return 0.052 * gust + 0.012 * g.wind - 0.08 * (v - 9) - 0.32 * g.slosh


def swing(g, accel, v, t, h):
    # RK4 bandul 1 m dan osilator cairan teredam. Sudut dalam radian.
    def advance(x, w, force):
        a = force(x, w)
        wb = w + h * a / 2
        b = force(x + h * w / 2, wb)
        wc = w + h * b / 2
        c = force(x + h * wb / 2, wc)
        wd = w + h * c
        d = force(x + h * wc, wd)
        return x + h * (w + 2 * wb + 2 * wc + wd) / 6, w + h * (a + 2 * b + 2 * c + d) / 6

    force = g.live.drag * (g.wind + g.weather.breeze(t) - v) - accel
    g.swing_angle, g.swing_rate = advance(
        g.swing_angle, g.swing_rate, lambda x, w: force - 9.81 * sin(x) - 1.75 * w
    )
    if g.cargo == 1:
        g.slosh, g.slosh_rate = advance(
            g.slosh, g.slosh_rate, lambda x, w: -accel - 15 * x - 2.2 * w
        )
