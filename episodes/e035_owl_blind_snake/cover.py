"""Cover image for the upload pack: the first scene without captions, with the title (centred on x 540, a statement)."""
import os

import cairo

from engine import text as tx
from engine.core import H, W
from engine.scene import render_frame
from episodes.e035_owl_blind_snake import episode as ep
from episodes.e035_owl_blind_snake import scenery

TITLE = ["The owl with", "live snakes", "in her nest"]
T = 2.1                                                 # she looks down at Ramen
SIZE, Y0, STEP = 122, 270, 128
DOWN = 250                                              # the picture moves down to leave room for the title


def main():
    scenery.DOOR = (2400, 560) + tuple(scenery.DOOR[2:])  # the nest hole moves out of the picture: its rim would cross the title
    ep.label = lambda *a, **k: None                     # the title replaces the scene's own label
    tl, ctx, _, Q = ep.build("illustrated")
    tl.captions = []
    ctx["watermark"] = False                            # the badge would sit on the title
    ctx["lift"] = 170 - DOWN
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    render_frame(c, T, tl, ctx)
    c.save()                                            # the wall of the hollow goes on above the picture
    c.rectangle(0, 0, W, DOWN + 2)
    c.clip()
    c.translate(0, 2 * DOWN)
    c.scale(1, -1)
    c.set_source_surface(_copy(surf), 0, 0)
    c.paint()
    c.restore()
    g = cairo.LinearGradient(0, 0, 0, 820)              # a soft shade behind the title
    g.add_color_stop_rgba(0, 0.09, 0.07, 0.14, 0.80)
    g.add_color_stop_rgba(0.66, 0.09, 0.07, 0.14, 0.55)
    g.add_color_stop_rgba(1, 0.09, 0.07, 0.14, 0.0)
    c.set_source(g)
    c.paint()
    y = Y0
    for line in TITLE:
        for dx, dy, a in ((0, 6, 0.45), (-4, 2, 0.30), (4, 2, 0.30), (0, 2, 0.40)):      # a soft dark glow, no box
            tx.center(c, line, 540 + dx, y + dy, SIZE, (0.10, 0.07, 0.12), a, bold=True)
        tx.center(c, line, 540, y, SIZE, (1.0, 0.975, 0.91), 1.0, bold=True)
        y += STEP
    out = os.path.join(ep.HERE, "out", "cover.png")
    surf.write_to_png(out)
    print("cover", out)


def _copy(s):
    s.flush()
    d = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    k = cairo.Context(d)
    k.set_source_surface(s, 0, 0)
    k.paint()
    return d


if __name__ == "__main__":
    main()
