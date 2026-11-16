"""Cover image for the upload pack: Peanut clamped on her grass tip at dusk, with the episode title over the sky."""
import os

import cairo

from engine import text as tx
from engine.core import H, W, hexc
from engine.scene import render_frame
from episodes.e007_lancet_fluke.episode import HERE, build

TITLE = ["Why is this ant", "climbing?"]


def main():
    tl, ctx, _, Q = build("illustrated")
    tl.captions = []                                   # the title replaces the caption
    t = Q["wait"].word("waiting.") + 0.3
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    render_frame(c, t, tl, ctx)
    y = 400                                            # in the open sky above her, inside the safe zone
    for line in TITLE:
        for dx, dy, a in ((0, 5, 0.35), (-3, 0, 0.2), (3, 0, 0.2)):          # a soft cream glow, no hard box
            tx.center(c, line, 520 + dx, y + dy, 104, (1, 0.98, 0.93), a, bold=True)
        tx.center(c, line, 520, y, 104, hexc("#3a2a1a"), 1.0, bold=True)
        y += 120
    out = os.path.join(HERE, "out", "cover.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    surf.write_to_png(out)
    print("cover", out)


if __name__ == "__main__":
    main()
