"""Cover image for the upload pack: the opening frame with the hook as the title (centred on x 540, a statement)."""
import os

import cairo

from engine import text as tx
from engine.core import H, W
from engine.scene import render_frame
from episodes.e016_monkey_millipede import episode as ep

TITLE = ["This is", 'not a snack']
SIZE, Y0, STEP = 124, 296, 132


def main():
    ep.label = lambda *a, **k: None                    # the title replaces the scene's top label
    tl, ctx, _, Q = ep.build("illustrated")
    tl.captions = []                                   # ... and the caption
    ctx["watermark"] = False                           # the badge would sit on the title
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    render_frame(c, 0.0, tl, ctx)
    y = Y0
    for line in TITLE:
        for dx, dy, a in [(5 * k[0], 5 * k[1] + 2, 0.5) for k in ((1, 0), (-1, 0), (0, 1), (0, -1), (0.7, 0.7), (-0.7, 0.7), (0.7, -0.7), (-0.7, -0.7), (0, 1.8))]:      # a dark green edge, so cream reads on a light sky
            tx.center(c, line, 540 + dx, y + dy, SIZE, (0.10, 0.18, 0.07), a, bold=True)
        tx.center(c, line, 540, y, SIZE, (0.995, 0.97, 0.90), 1.0, bold=True)
        y += STEP
    out = os.path.join(ep.HERE, "out", "cover.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    surf.write_to_png(out)
    print("cover", out)


if __name__ == "__main__":
    main()
