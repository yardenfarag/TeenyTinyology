"""Cover image for the upload pack: the first scene without captions, with the title (centred on x 540, a statement)."""
import os

import cairo

from engine import text as tx
from engine.core import H, W
from engine.scene import render_frame
from episodes.e038_penguin_lunch import episode as ep

TITLE = ["The dad with a", "packed lunch", "in his belly"]
T = 2.6                                                 # the x-ray shows the fish in his belly
SIZE, Y0, STEP = 122, 270, 128
DOWN = 160                                              # the picture moves down to leave room for the title


def main():
    ep.label = lambda *a, **k: None                     # the title replaces the scene's own label
    tl, ctx, _, Q = ep.build("illustrated")
    tl.captions = []
    ctx["watermark"] = False                            # the badge would sit on the title
    ctx["lift"] = 170 - DOWN
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    render_frame(c, T, tl, ctx)
    g = cairo.LinearGradient(0, 0, 0, 820)              # a soft shade behind the title
    g.add_color_stop_rgba(0, 0.07, 0.10, 0.06, 0.78)
    g.add_color_stop_rgba(0.66, 0.07, 0.10, 0.06, 0.50)
    g.add_color_stop_rgba(1, 0.07, 0.10, 0.06, 0.0)
    c.set_source(g)
    c.paint()
    y = Y0
    for line in TITLE:
        for dx, dy, a in ((0, 6, 0.45), (-4, 2, 0.30), (4, 2, 0.30), (0, 2, 0.40)):      # a soft dark glow, no box
            tx.center(c, line, 540 + dx, y + dy, SIZE, (0.07, 0.10, 0.06), a, bold=True)
        tx.center(c, line, 540, y, SIZE, (1.0, 0.975, 0.91), 1.0, bold=True)
        y += STEP
    out = os.path.join(ep.HERE, "out", "cover.png")
    surf.write_to_png(out)
    print("cover", out)


if __name__ == "__main__":
    main()
