"""Kasus tepi dek dan pemeriksaan Hermite terhadap solusi analitik tanpa gelombang."""

from dataclasses import replace

from lintas import delivery, model
from uji_kontrak import pg, start


def check():
    pg.init()
    g = start(1)
    g.begin(0)
    g.rig = 0
    g.weather = model.Weather()
    g.live = replace(g.live, climb=0.0)
    exact = replace(g.live, h=0.005, tol=1e-12)
    t, _ = model.flight_time(exact.altitude, exact.tol, exact)
    x = model.exact_x(t, exact.speed, g.wind, exact)
    for h in (0.02, 0.01, 0.005):
        p = delivery.trace(g, h=h)
        print(h, abs(p.distance - x), abs(p.t - t))
        assert abs(p.distance - x) < 1e-6 and abs(p.t - t) < 1e-7
    cx, cz, _ = delivery.station(g, 0, t)
    for offset, expected in (
        (-11.43, "Laut"),
        (-11.41, "Dek"),
        (-7, "Kabin"),
        (8, "Kontainer"),
        (11.41, "Dek"),
        (11.43, "Laut"),
    ):
        assert delivery.contact_at(g, cx + offset, cz, t)[1] == expected
    for z, outcome in ((2.01, "Dek"), (2.03, "Laut")):
        assert delivery.contact_at(g, cx, z, t)[1] == outcome
    for distance in (-16, -7, 0, 1.49, 1.51, 8, 16):
        g.x = cx + distance - x
        paths = [delivery.trace(g, h=h, physical=True) for h in (0.005, 0.0025, 0.00125)]
        flags = {
            (p.surface, p.ship_id, abs(p.offset(g.route, g.elapsed)) <= g.radius) for p in paths
        }
        print(distance, flags)
        assert len(flags) == 1
    # Klasifikasi ambang energi tepat di batas aturan.
    from copy import copy

    for margin, hit in ((-0.0001, True), (0, False), (0.0001, False)):
        a = copy(g)
        a.rig = 0
        a.x = cx - x
        a.flight = delivery.trace(a, h=0.005, physical=True)
        a.flight.energy = delivery.limit(a) + margin
        a.release = 0
        verdict = []
        a.finish = verdict.append
        delivery.arrival(a)
        assert verdict == [hit]
    pg.quit()


if __name__ == "__main__":
    check()
