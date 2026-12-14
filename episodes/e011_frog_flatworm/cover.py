"""Cover image for the upload pack: six-legged Basil on his lily pad with the hook as the title over the water
(centred on x 540, a statement, not a question: owner, e008)."""
import os

import cairo

from engine import text as tx
from engine.core import H, W
from engine.scene import render_frame
from episodes.e011_frog_flatworm import episode as ep

TITLE = ["The frog with", "six legs"]


def main():
    ep.label = lambda *a, **k: None                    # the title replaces the scene's top label
    ep.TOP_AT = (540, 1110)
    tl, ctx, _, Q = ep.build("illustrated")
    tl.captions = []                                   # the title replaces the caption
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    render_frame(c, 0.0, tl, ctx)
    y = 420                                            # inside the safe zone, clear of the badge
    for line in TITLE:
        for dx, dy, a in ((0, 6, 0.45), (-4, 2, 0.28), (4, 2, 0.28), (0, 2, 0.35)):      # a soft dark glow, no box
            tx.center(c, line, 540 + dx, y + dy, 124, (0.04, 0.16, 0.16), a, bold=True)
        tx.center(c, line, 540, y, 124, (0.995, 0.97, 0.90), 1.0, bold=True)
        y += 134
    out = os.path.join(ep.HERE, "out", "cover.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    surf.write_to_png(out)
    print("cover", out)


if __name__ == "__main__":
    main()
