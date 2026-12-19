"""Cover image for the upload pack: the opening frame with the hook as the title (centred on x 540, a statement)."""
import os

import cairo

from engine import text as tx
from engine.core import H, W
from engine.scene import render_frame
from episodes.e019_squirrel_winter import episode as ep

TITLE = ["A squirrel,", "six months", "without food"]
SIZE, Y0, STEP = 108, 258, 114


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
        for dx, dy, a in ((0, 6, 0.45), (-4, 2, 0.28), (4, 2, 0.28), (0, 2, 0.35)):      # a soft dark glow, no box
            tx.center(c, line, 540 + dx, y + dy, SIZE, (0.14, 0.08, 0.03), a, bold=True)
        tx.center(c, line, 540, y, SIZE, (0.995, 0.97, 0.90), 1.0, bold=True)
        y += STEP
    out = os.path.join(ep.HERE, "out", "cover.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    surf.write_to_png(out)
    print("cover", out)


if __name__ == "__main__":
    main()
