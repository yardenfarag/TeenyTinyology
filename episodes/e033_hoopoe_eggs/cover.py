"""Cover image for the upload pack: Papaya painting her eggs, closer than in the video, with the title (centred on x 540, a statement)."""
import os

import cairo

from engine import text as tx
from engine.core import H, W
from engine.scene import render_frame
from episodes.e033_hoopoe_eggs import episode as ep
from episodes.e033_hoopoe_eggs import scenery

TITLE = ["The bird that", "paints her eggs"]
T = 0.7                                                 # beak on the half-painted egg, crest open
SIZE, Y0, STEP = 118, 300, 126
ZOOM, FX, FY = 1.22, 470, 1290                          # the point that stays put while the picture comes closer


def main():
    scenery.DOOR = (880, 215) + tuple(scenery.DOOR[2:])  # the nest hole moves out of the picture: its rim would cross the title
    ep.label = lambda *a, **k: None                     # the title replaces the scene's own label
    tl, ctx, _, Q = ep.build("illustrated")
    tl.captions = []
    ctx["watermark"] = False                            # the badge would sit on the title
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    raw = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(W * ZOOM), int(H * ZOOM))      # drawn large, so the closer picture stays sharp
    rc = cairo.Context(raw)
    rc.scale(ZOOM, ZOOM)
    render_frame(rc, T, tl, ctx)
    c.set_source_surface(raw, -FX * (ZOOM - 1), -FY * (ZOOM - 1))
    c.paint()
    g = cairo.LinearGradient(0, 0, 0, 640)               # a soft shade behind the title
    g.add_color_stop_rgba(0, 0.22, 0.13, 0.05, 0.62)
    g.add_color_stop_rgba(0.65, 0.22, 0.13, 0.05, 0.50)
    g.add_color_stop_rgba(1, 0.22, 0.13, 0.05, 0.0)
    c.set_source(g)
    c.paint()
    y = Y0
    for line in TITLE:
        for dx, dy, a in ((0, 6, 0.45), (-4, 2, 0.30), (4, 2, 0.30), (0, 2, 0.40)):      # a soft dark glow, no box
            tx.center(c, line, 540 + dx, y + dy, SIZE, (0.20, 0.11, 0.04), a, bold=True)
        tx.center(c, line, 540, y, SIZE, (1.0, 0.975, 0.91), 1.0, bold=True)
        y += STEP
    out = os.path.join(ep.HERE, "out", "cover.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    surf.write_to_png(out)
    print("cover", out)


if __name__ == "__main__":
    main()
