"""Jalankan Lintas Selat dari folder ini dengan python game.py."""

import pygame as pg

from lintas.gameplay import Game


def main():
    pg.init()
    width = min(
        1280,
        max(
            640,
            min(pg.display.Info().current_w - 64, (pg.display.Info().current_h - 100) * 16 // 9),
        ),
    )
    window = pg.display.set_mode((width, width * 9 // 16))
    canvas = pg.Surface((640, 360))
    pg.display.set_caption("Lintas Selat | Drone Delivery")
    clock = pg.time.Clock()
    game = Game()
    while game.running:
        dt = min(clock.tick(60) / 1000, 0.1)
        game.update(dt)
        for event in pg.event.get():
            if event.type == pg.QUIT:
                game.running = False
            elif event.type == pg.KEYDOWN:
                game.key(event.key)
            elif event.type == pg.MOUSEMOTION or (
                event.type == pg.MOUSEBUTTONDOWN and event.button == 1
            ):
                game.mouse(
                    event.pos[0] * 640 // window.get_width(),
                    event.pos[1] * 360 // window.get_height(),
                    event.type == pg.MOUSEBUTTONDOWN,
                )
        game.draw(canvas)
        pg.transform.scale(canvas, window.get_size(), window)
        pg.display.flip()
    pg.quit()


if __name__ == "__main__":
    main()
