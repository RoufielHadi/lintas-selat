"""Komposisi sprite di layar fisik. HUD dan panorama tetap pada grid pixel art."""

import pygame as pg


def sprite(g, canvas, image, x, y):
    queue = getattr(g, "sprites", None)
    if queue is None:
        canvas.blit(image, image.get_rect(center=(round(x), round(y))))
    else:
        queue.append((image, x, y))


def cable(g, c, color, a, b):
    if getattr(g, "sprites", None) is None:
        pg.draw.line(c, color, a, b, 2)
    else:
        g.sprites.append((color, a, b))


def present(game, canvas, output, fade=None):
    """Skalakan koordinat kontinu sebelum pembulatan, termasuk kabel dan penanda."""
    width, height = output.get_size()
    sx, sy = width / 640, height / 360

    def pos(x, y):
        return round(x * sx), round(y * sy)

    moving = game.mode in ("run", "drop", "rescue") and not (
        game.console
        or game.overlay
        or game.lesson
        or game.academy
        or game.paused
        or getattr(game, "compare", False)
        or getattr(game, "instruments", False)
        or (game.mode == "rescue" and (game.brief or game.state != "fly"))
    )
    game.pixel_scale = sx if moving else 1
    game.sprites = [] if moving else None
    try:
        game.draw(canvas)
        if fade:
            canvas.blit(fade, (0, 0))
        pg.transform.scale(canvas, output.get_size(), output)
        if not game.sprites:
            return
        clip = output.get_clip()
        top = 45 if game.mode == "rescue" else 30
        output.set_clip((0, round(top * sy), width, round((277 - top) * sy)))
        try:
            for image, x, y in game.sprites:
                if isinstance(image, pg.Surface):
                    size = pos(*image.get_size())
                    scaled = pg.transform.scale(image, size)
                    output.blit(scaled, scaled.get_rect(center=pos(x, y)))
                else:
                    pg.draw.line(output, image, pos(*x), pos(*y), max(1, round(2 * sx)))
        finally:
            output.set_clip(clip)
    finally:
        game.sprites = None
