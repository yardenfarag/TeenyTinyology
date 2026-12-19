"""Cover image for the upload pack: the opening eggs, already green, with the title (centred on x 540, a statement)."""
import os

import cairo

from engine import text as tx
from engine.core import H, W
from engine.scene import render_frame
from episodes.e032_salamander_algae import episode as ep

TITLE = ["Why salamander", "eggs turn green"]
SIZE, Y0, STEP = 114, 226, 122


def main():
    ep.label = lambda *a, **k: None                    # the title replaces the scene's top label
    tl, ctx, _, Q = ep.build("illustrated")
    tl.captions = []                                   # ... and the caption
    ctx["watermark"] = False                           # the badge would sit on the title
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    render_frame(c, Q["hook"].end, tl, ctx)            # the eggs at their greenest
    y = Y0
    for line in TITLE:
        for dx, dy, a in ((0, 6, 0.45), (-4, 2, 0.30), (4, 2, 0.30), (0, 2, 0.40)):      # a soft dark glow, no box
            tx.center(c, line, 540 + dx, y + dy, SIZE, (0.06, 0.16, 0.15), a, bold=True)
        tx.center(c, line, 540, y, SIZE, (0.995, 0.98, 0.91), 1.0, bold=True)
        y += STEP
    out = os.path.join(ep.HERE, "out", "cover.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    surf.write_to_png(out)
    print("cover", out)


if __name__ == "__main__":
    main()
