"""Progres lokal, bengkel dan kendali kampanye."""

import json

import pygame as pg

from . import voyage
from .delivery import BADGES, UPGRADES


def init(g):
    g.journey = getattr(g, "desktop", False)
    g.expedition = g.chapter_op = False
    g.chapters = set()
    g.support = set()
    g.aid = 0
    g.airframe = 0
    g.engineer = False
    g.presets = {}
    g.zoom = False
    g.strategy = 0
    g.route_tab = False
    g.resume_pause = False
    g.multi = False
    g.no_flat = False
    g.daily = 0
    g.daily_best = {}
    g.rescued = set()
    g.unique = set()
    g.kits = 3
    g.solver = "RK4"
    g.delivered = 0
    g.console = ""
    g.samples_n = 32
    g.step_index = 2
    g.medals = 0
    g.overlay = None
    g.tab = 0
    g.endless = False
    g.round = 0
    g.volume = 6
    g.effects, g.ambient, g.music = 10, 8, 6
    g.visual = True
    g.wasd = True
    g.fullscreen = False
    g.assist = 2
    g.pilot_auto = False
    g.branches = 0
    g.owned = 1
    g.receipt = 0
    g.credits = 0
    g.gear = set()
    g.badges = set()
    g.checkpoints = {}
    g.record_run = 0
    g.seed = 41
    if not g.save:
        return
    try:
        data = json.loads(voyage.path().with_name("pilot4.json").read_text("utf8"))
        if not isinstance(data, dict):
            return
        for k in (
            "delivered",
            "medals",
            "credits",
            "airframe",
            "branches",
            "owned",
            "record_run",
            "effects",
            "ambient",
            "music",
            "volume",
            "assist",
            "seed",
        ):
            if type(data.get(k)) is int:
                setattr(g, k, max(0, data[k]))
        if isinstance(data.get("chapters"), list):
            g.chapters = {v for v in data["chapters"] if type(v) is int and 0 <= v < 10}
        for k in ("wasd", "visual", "pilot_auto", "journey"):
            if type(data.get(k)) is bool:
                setattr(g, k, data[k])
        for name in ("volume", "effects", "ambient", "music"):
            setattr(g, name, min(10, getattr(g, name)))
        g.airframe = min(g.airframe, 2)
        g.assist = min(g.assist, 2)
        if isinstance(data.get("daily_best"), dict):
            g.daily_best = {k: v for k, v in data["daily_best"].items() if type(v) is int}
        for k in ("gear", "badges", "unique", "rescued", "support"):
            if isinstance(data.get(k), list):
                setattr(g, k, set(a for a in data[k] if isinstance(a, str)))
        if isinstance(data.get("presets"), dict):
            for key, val in data["presets"].items():
                if (
                    isinstance(val, list)
                    and len(val) == 3
                    and all(type(x) is int for x in val)
                    and 10 <= val[0] <= 24
                    and 7 <= val[1] <= 14
                    and 0 <= val[2] <= 2
                ):
                    g.presets[key] = val
        if isinstance(data.get("checkpoints"), dict):
            g.checkpoints = data["checkpoints"]
    except (OSError, ValueError):
        pass


def persist(g):
    if not g.save:
        return
    try:
        dest = voyage.path().with_name("pilot4.json")
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_suffix(".tmp")
        data = {
            k: getattr(g, k)
            for k in (
                "volume",
                "effects",
                "ambient",
                "music",
                "visual",
                "wasd",
                "assist",
                "pilot_auto",
                "credits",
                "seed",
                "presets",
                "journey",
                "checkpoints",
                "airframe",
                "branches",
                "owned",
                "record_run",
                "delivered",
                "medals",
                "daily_best",
            )
        }
        tmp.write_text(
            json.dumps(
                dict(
                    data,
                    chapters=sorted(g.chapters),
                    support=sorted(g.support),
                    rescued=sorted(g.rescued),
                    unique=sorted(g.unique),
                    gear=sorted(g.gear),
                    badges=sorted(g.badges),
                )
            ),
            "utf8",
        )
        tmp.replace(dest)
    except OSError:
        g.saved = False


FIELDS = (
    "leg",
    "left",
    "errors",
    "score",
    "streak",
    "battery",
    "hp",
    "spent",
    "flight_seconds",
    "swaps",
)


def reserve(g):
    """Simpan biaya pembatalan. Penyelesaian normal mengganti cadangan ini."""
    if g.daily or g.endless or g.lesson or getattr(g, "training", False):
        return
    from copy import copy

    a = copy(g)
    a.left -= int(g.mode == "run")
    a.errors += 1
    a.perfect = a.streak = 0
    cost = min(6, a.battery)
    a.spent += cost
    a.battery -= cost
    if a.left < a.mission.total - a.leg:
        a.mode = "lose"
    checkpoint(a)
    if not a.saved:
        g.saved = False


def checkpoint(g):
    if g.endless or g.daily:
        return
    if g.mode in ("win", "lose"):
        g.checkpoints.pop(g.mission.code, None)
    else:
        g.checkpoints.pop(g.mission.code, None)
        g.checkpoints[g.mission.code] = dict(
            {f: getattr(g, f) for f in FIELDS},
            airframe=g.airframe,
            reverse_route=g.reverse_route,
            perfect=g.perfect,
            contract=g.contract,
            locked=g.locked,
            rotors=g.rotors.copy(),
            temperature=g.temperature,
            quick_count=g.quick_count,
            charter=g.charter,
            expedition=g.expedition,
            aid=g.aid,
        )
    persist(g)


def save_manual(g):
    # Pembatalan menyelesaikan perjalanan dengan biaya penuh dan tanpa bonus.
    if g.endless or g.daily:
        return
    cp = g.checkpoints[g.mission.code]
    cost = min(g.battery, 2 * (4.5 - g.fx))
    cp.update(hp=g.hp, battery=g.battery - cost, spent=g.spent + cost)
    persist(g)


def award(g, idx):
    g.badges.add(BADGES[idx])


def score_leg(g, hit):
    if hit:
        g.delivered += 1
        g.medals += int(g.medal)
        award(g, 0)
        if g.radial < 0.1:
            award(g, 1)
        if g.sky == 2:
            award(g, 2)
        if g.battery > 65:
            award(g, 3)
        g.score += (
            10 * (2 - max(g.assist, g.max_assist)) * int(not (g.pilot_auto or g.used_auto))
            + 10 * (g.quality == "Sempurna")
            - 15 * (g.quality == "Tergores")
        )


def finish_leg(g, hit):
    from .dispatch import PAY

    if g.mode == "win":
        if not g.errors:
            award(g, 4)
        if all(f"{d}-{i}" in g.stars for d in (1, 2, 3) for i in range(12)):
            award(g, 5)
        # Nilai kontrak standar tetap. Cabang memberi komisi untuk kiriman bersih.
        local = g.branches & (1 << voyage.region(g.mission.index))
        bonus = 0
        if local:
            bonus = 20 + int(g.battery / 10) + 10 * int(not g.errors)
        if g.airframe and g.owned & (1 << g.airframe):
            bonus += 15
        from .ports import premium

        if g.charter and g.errors == 0:
            bonus += premium(g)
        g.receipt = max(
            0, PAY[g.contract] + bonus - 5 * g.swaps + 3 * g.quick_count - 10 * g.errors
        )
        g.credits += g.receipt
        if g.endless:
            g.round += 1
            g.record_run = max(g.record_run, g.round)
    if g.daily and g.mode == "win":
        key = f"{g.daily}-{g.choice}"
        g.daily_best[key] = max(g.daily_best.get(key, 0), g.score)
    if g.endless or g.daily:
        persist(g)
    else:
        checkpoint(g)


def overlay(g, name):
    if name == "restart":
        g.resume_pause = g.overlay == "pause"
    g.overlay = name
    g.tab = 0
    g.paused = name is not None


PRICES = (150, 200, 250, 300, 175, 225, 275)


def options(g):
    if g.overlay == "company":
        r = voyage.region(g.cursor)
        offices = g.branches.bit_count()
        cert = sum(1 for i in voyage.ENDS if any(f"{d}-{i}" in g.stars for d in (1, 2, 3)))
        return [
            f"Cabang {voyage.REGIONS[r]}   " + ("Aktif" if g.branches & (1 << r) else "250 koin"),
            "Walet    " + ("Milik sendiri" if g.owned & 2 else "Beli 180 koin"),
            "Elang    " + ("Milik sendiri" if g.owned & 4 else "Beli 240 koin"),
            f"Reputasi {sum(g.stars.values())}/270    Cabang {offices}/6",
            f"Sertifikasi wilayah    {cert}/6",
            "Kembali",
        ]
    if g.overlay == "pause":
        return ["Lanjut", "Ulang level", "Pengaturan", "Ke peta", "Menu utama"]
    if g.overlay == "exit":
        return ["Batal", "Keluar ke peta"]
    if g.overlay == "restart":
        return ["Batal", "Ulang dari awal"]
    if g.overlay == "shop":
        return [
            n + ("   Terpasang" if n in g.gear else f"   {price} koin")
            for n, price in zip(UPGRADES, PRICES)
        ] + ["Kembali"]
    if g.overlay == "badges":
        return [("✓  " if n in g.badges else "-  ") + n for n in BADGES] + ["Kembali"]
    return [
        f"Volume       {g.volume}/10",
        "Layar penuh  " + ("Ya" if g.fullscreen else "Tidak"),
        "Detail       " + ("Tinggi" if g.visual else "Ringan"),
        "Kendali      " + ("Panah + WASD" if g.wasd else "Panah"),
        "Bantuan      " + ("Minimal", "Lintasan", "Lengkap")[g.assist],
        "Auto lepas   " + ("Ya" if g.pilot_auto else "Tidak"),
        f"Efek         {g.effects}/10",
        f"Lingkungan   {g.ambient}/10",
        f"Musik        {g.music}/10",
        "Kembali",
    ]


def restart(g):
    if not (g.daily or g.endless):
        g.checkpoints.pop(g.mission.code, None)
    persist(g)
    g.begin(g.mission.index)


def menu_key(g, k):
    n = g.overlay
    if k in (pg.K_ESCAPE, pg.K_p):
        overlay(
            g,
            "pause"
            if (n == "settings" and g.mission) or (n == "restart" and g.resume_pause)
            else None,
        )
        return
    if k in (pg.K_UP, pg.K_DOWN):
        g.tab = (g.tab + (1 if k == pg.K_DOWN else -1)) % len(options(g))
        return
    if k not in (pg.K_RETURN, pg.K_KP_ENTER, pg.K_LEFT, pg.K_RIGHT, pg.K_SPACE):
        return
    i = g.tab
    if n != "settings" and k in (pg.K_LEFT, pg.K_RIGHT):
        return
    if g.mode in ("run", "drop") and ((n == "pause" and i in (3, 4)) or (n == "exit" and i)):
        reserve(g)
    if n == "pause":
        overlay(g, [None, "restart", "settings", None, None][i])
        if i == 3:
            g.board(g.choice)
        if i == 4:
            g.mission = None
            g.mode = "menu"
            g.cursor = 0
    elif n in ("exit", "restart"):
        overlay(g, "pause" if not i and n == "restart" and g.resume_pause else None)
        if i and n == "exit":
            g.board(g.choice)
        elif i:
            restart(g)
    elif n == "company" and i < 5:
        if i > 2:
            return
        field = "branches" if not i else "owned"
        bit = 1 << (voyage.region(g.cursor) if not i else i)
        price = (250, 180, 240)[i]
        if not getattr(g, field) & bit and g.credits >= price:
            setattr(g, field, getattr(g, field) | bit)
            g.credits -= price
            persist(g)
    elif n == "shop" and i < 7:
        name = UPGRADES[i]
        if name not in g.gear and g.credits >= PRICES[i]:
            g.gear.add(name)
            g.credits -= PRICES[i]
            persist(g)
    elif n == "settings" and i < 9:
        delta = -1 if k == pg.K_LEFT else 1
        if i == 0:
            g.volume = (g.volume + delta) % 11
        elif i == 1:
            g.fullscreen = not g.fullscreen
        elif i == 2:
            g.visual = not g.visual
        elif i == 3:
            g.wasd = not g.wasd
        elif i == 4:
            g.assist = (g.assist + delta) % 3
        elif i == 5:
            g.pilot_auto = not g.pilot_auto
        else:
            field = ("effects", "ambient", "music")[i - 6]
            setattr(g, field, (getattr(g, field) + delta) % 11)
        persist(g)
    else:
        overlay(
            g,
            "pause"
            if (n == "settings" and g.mission) or (n == "restart" and g.resume_pause)
            else None,
        )


def return_tick(g, dt):
    dt = min(dt, 4.5 - g.fx)
    g.fx += dt
    cost = min(g.battery, 2 * dt)
    g.battery -= cost
    g.spent += cost
    g.back_h = max(0, min(24, g.back_h + g.lift * 10 * dt))
    if g.back_ok and ((1.5 < g.fx < 1.95 and g.back_h < 13) or g.battery <= 0):
        g.hp = max(1, g.hp - 15)
        g.back_ok = False
        save_manual(g)
    if g.fx >= 4.5:
        if g.back_ok and g.back_h <= 3:
            g.score += 25
        if g.endless and not g.kits and g.battery < g.minimum_power - 1e-7:
            g.mode = "lose"
            g.reason = "Daya dan servis habis"
            return
        g.battery = round(g.battery, 9)
        g.dock()
        checkpoint(g)
