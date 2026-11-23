"""Cover image for the upload pack: Crumb right up at sleeping Mochi's paws, the title over the wall (centred on x 540,
a statement, not a question: owner, e008)."""
import os

import cairo

from engine import text as tx
from engine.core import H, W, hexc
from engine.scene import render_frame
from episodes.e008_mochi_toxo.episode import HERE, build

TITLE = ["This mouse isn't", "scared of cats"]


def main():
    tl, ctx, _, Q = build("illustrated")
    tl.captions = []                                   # the title replaces the caption
    t = Q["scared"].word("all") + 0.2                  # she has stopped at Mochi's paws; the teaser pill is gone
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    render_frame(c, t, tl, ctx)
    y = 430                                            # over the wall, inside the safe zone, clear of the badge
    for line in TITLE:
        for dx, dy, a in ((0, 5, 0.35), (-3, 0, 0.2), (3, 0, 0.2)):          # a soft cream glow, no hard box
            tx.center(c, line, 540 + dx, y + dy, 100, (1, 0.98, 0.93), a, bold=True)
        tx.center(c, line, 540, y, 100, hexc("#3a2a1a"), 1.0, bold=True)
        y += 116
    out = os.path.join(HERE, "out", "cover.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    surf.write_to_png(out)
    print("cover", out)


if __name__ == "__main__":
    main()
