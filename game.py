"""Jalankan Lintas Selat dari folder ini dengan python game.py."""

import pygame as pg

from lintas.gameplay import Game
from lintas.motion import present
from lintas.runtime import Audio


def viewport(size):
    return pg.Rect(0, 0, 640, 360).fit(pg.Rect((0, 0), size))


def main():
    pg.mixer.pre_init(22050, -16, 2, 512)
    pg.init()
    import sys

    if "--check-lab" in sys.argv:
        from lintas.lab import TABS

        g = Game()
        g.key(pg.K_l)
        canvas = pg.Surface((640, 360))
        for i in range(len(TABS)):
            g.key(pg.K_1 + i if i < 9 else pg.K_0)
            g.key(pg.K_RIGHT)
            g.update(0.25)
            g.draw(canvas)
            g.key(pg.K_d)
            g.key(pg.K_END)
            g.draw(canvas)
            g.key(pg.K_d)
        g.key(pg.K_5)
        g.key(pg.K_n)
        ok = g.mode == "lab" and abs(g.lab.e.offset) < 1e-8
        g.key(pg.K_ESCAPE)
        pg.quit()
        raise SystemExit(0 if ok and g.mode == "menu" else 1)
    if "--check-expedition" in sys.argv:
        from lintas import horizon

        g = Game(desktop=True)
        g.interactive = True
        g.board(1)
        g.begin(2)
        g.leg = 1
        g.dock()
        c = pg.Surface((640, 360))
        w = pg.Surface((1280, 720))
        present(g, c, w)
        g.key(pg.K_RETURN)
        g.key(pg.K_SPACE)
        for j in range(1200):
            g.update(1 / 60)
            if j % 30 == 0:
                present(g, c, w)
            if g.state == "clear":
                break
        ok = g.chapters == {0} and g.state == "clear" and not horizon.latest(g)
        pg.quit()
        raise SystemExit(0 if ok else 1)
    if "--check-ports" in sys.argv:
        g = Game()
        g.interactive = True
        g.board(1)
        g.begin(0)
        g.key(pg.K_n)
        g.battery = 25
        g.key(pg.K_g)
        screen = pg.Surface((640, 360))
        g.update(0.4)
        g.draw(screen)
        g.update(0.5)
        g.rig = 2
        g.bin = g.cargo
        g.key(pg.K_RETURN)
        g.update(1.3)
        g.key(pg.K_RETURN)
        g.update(6)
        g.draw(screen)
        g.key(pg.K_SPACE)
        g.drop_job.result(timeout=30)
        g.update(0.02)
        g.draw(screen)
        pg.quit()
        raise SystemExit(0 if g.mode == "drop" and g.charter == 1 else 1)
    if "--check-profile" in sys.argv:
        from lintas.menus import portrait

        game = Game()
        game.key(pg.K_DOWN)
        game.key(pg.K_DOWN)
        game.key(pg.K_RETURN)
        game.draw(pg.Surface((640, 360)))
        ok = game.mode == "about" and portrait() is not None
        pg.quit()
        raise SystemExit(0 if ok else 1)
    if "--check-legends" in sys.argv:
        from lintas import horizon

        g = Game()
        g.interactive = True
        g.board(3)
        horizon.begin(g, 4)
        screen = pg.Surface((640, 360))
        g.draw(screen)
        g.key(pg.K_RETURN)
        for j in range(900):
            if j % 5 == 0:
                g.mouse(round(horizon.target(g, g.time + 0.7)), 161, True)
                g.key(pg.K_SPACE)
                g.draw(screen)
            g.update(0.04)
            if g.state != "fly":
                break
        pg.quit()
        raise SystemExit(0 if g.state == "clear" and g.stops == 2 else 1)
    if "--check-horizon" in sys.argv:
        g = Game()
        screen = pg.Surface((640, 360))
        for key in (pg.K_w, pg.K_RETURN, pg.K_r):
            g.key(key)
            g.draw(screen)
        for _ in range(500):
            g.key(pg.K_SPACE)
            g.update(0.04)
            if g.state == "clear":
                break
        g.draw(screen)
        pg.quit()
        raise SystemExit(0 if g.mode == "rescue" and g.state == "clear" else 1)
    if "--check-global" in sys.argv:
        from lintas.voyage import STARTS

        canvas = pg.Surface((640, 360))
        for j, i in enumerate(STARTS):
            game = Game()
            game.board(1)
            for _ in range(j):
                game.key(pg.K_TAB)
            game.draw(canvas)
            game.key(pg.K_RETURN)
            game.draw(canvas)
            if game.mode != "dock" or game.mission.index != i:
                raise SystemExit(1)
            game.key(pg.K_v)
            game.draw(canvas)
        pg.quit()
        return
    if "--check-asia" in sys.argv:
        game = Game()
        canvas = pg.Surface((640, 360))
        game.board(1)
        game.draw(canvas)
        game.key(pg.K_TAB)
        game.draw(canvas)
        game.key(pg.K_RETURN)
        game.draw(canvas)
        ok = game.mode == "dock" and game.mission.index == 12
        pg.quit()
        raise SystemExit(0 if ok else 1)
    if "--smoke-test" in sys.argv:
        game = Game()
        canvas = pg.Surface((640, 360))
        audio = Audio()
        # Main > Easy > Tanjung Priok > muat > lepas landas.
        for key in (pg.K_RETURN, pg.K_DOWN, pg.K_RETURN, pg.K_RETURN, pg.K_RETURN):
            game.key(key)
            audio.sync(game)
            game.draw(canvas)
        game.update(1.2)
        game.key(pg.K_RETURN)
        game.draw(canvas)
        audio.sync(game)
        launched = game.mode == "run" and game.elapsed == 0
        for _ in range(5):
            game.update(1 / 60)
            audio.sync(game)
            game.draw(canvas)
        game = Game()
        game.start()
        game.key(pg.K_d)
        for _ in range(300):
            game.update(1 / 60)
        game.draw(pg.Surface((640, 360)))
        pg.quit()
        raise SystemExit(0 if launched and game.hit and game.mode == "result" else 1)
    width = min(
        1280,
        max(
            640,
            min(pg.display.Info().current_w - 64, (pg.display.Info().current_h - 100) * 16 // 9),
        ),
    )
    window = pg.display.set_mode((width, width * 9 // 16))
    canvas = pg.Surface((640, 360))
    pg.display.set_caption("Lintas Selat 17.0 — Ekspedisi Maritim")
    from collections import deque
    from time import perf_counter

    clock = pg.time.Clock()
    profile = False
    intervals = deque(maxlen=180)
    last_flip = release_at = None
    latency = None
    game = Game(save=True, desktop=True)
    game.interactive = True
    audio = Audio()
    fullscreen = False
    previous = None
    alpha = 0
    fade = pg.Surface((640, 360))
    fade.fill("#111d32")
    while game.running:
        dt = min(clock.tick(60) / 1000, 0.1)
        if game.fullscreen != fullscreen:
            fullscreen = game.fullscreen
            window = (
                pg.display.set_mode((0, 0), pg.FULLSCREEN)
                if fullscreen
                else pg.display.set_mode((width, width * 9 // 16))
            )
        events = pg.event.get()
        pilot = game.sandbox if game.console == "practice" else game
        if pilot.mode in ("run", "manual") and pilot.adventure:
            held = pg.key.get_pressed()
            alt = game.mission and game.wasd
            pilot.steer(
                int(held[pg.K_RIGHT] or (alt and held[pg.K_d]) or 0)
                - int(held[pg.K_LEFT] or (alt and held[pg.K_a]) or 0),
                int(held[pg.K_UP] or (alt and held[pg.K_w]) or 0)
                - int(held[pg.K_DOWN] or (alt and held[pg.K_s]) or 0),
            )
        area = viewport(window.get_size())
        for event in events:
            if event.type == pg.QUIT:
                game.running = False
            elif event.type == pg.KEYDOWN:
                if event.key == pg.K_F9:
                    profile = not profile
                    continue
                if not (
                    game.mission
                    and game.wasd
                    and event.key == pg.K_s
                    and pilot.mode in ("manual", "run")
                ):
                    game.key(pg.K_s if event.key == pg.K_F2 else event.key)
            elif event.type == pg.MOUSEMOTION or (
                event.type == pg.MOUSEBUTTONDOWN and event.button == 1
            ):
                if not area.collidepoint(event.pos):
                    continue
                game.mouse(
                    (event.pos[0] - area.x) * 640 // area.w,
                    (event.pos[1] - area.y) * 360 // area.h,
                    event.type == pg.MOUSEBUTTONDOWN,
                )
        if getattr(game, "drop_job", None) and release_at is None:
            release_at = perf_counter()
        game.update(dt)
        audio.sync(game)
        if previous != game.mode and game.mode in (
            "menu",
            "select",
            "ready",
            "help",
            "about",
            "board",
            "dock",
        ):
            alpha = 180
        previous = game.mode
        if alpha > 0:
            fade.set_alpha(int(alpha))
            alpha = max(0, alpha - 950 * dt)
        window.fill("#241c21")
        present(game, canvas, window.subsurface(area), fade if alpha > 0 else None)
        if profile and intervals:
            p95 = sorted(intervals)[int(0.95 * len(intervals))]
            label = f"{clock.get_fps():.0f} FPS   p95 {p95:.1f} ms"
            if latency is not None:
                label += f"   Lepas {latency:.1f} ms"
            from lintas.art import font

            window.blit(
                font(16, True).render(label, True, "#ffde91", "#103f39"),
                (area.x + 10, area.y + round(area.h * 0.18)),
            )
        pg.display.flip()
        stamp = perf_counter()
        if last_flip is not None:
            intervals.append(1000 * (stamp - last_flip))
        if release_at is not None and game.mode == "drop":
            latency = 1000 * (stamp - release_at)
            release_at = None
        last_flip = stamp
    pg.quit()


if __name__ == "__main__":
    main()
