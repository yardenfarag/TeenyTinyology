"""Cover image for the upload pack: red Pepper, big, among clear shrimp, with the hook as the title over the water
(centred on x 540, a statement, not a question: owner, e008)."""
import os

import cairo

from engine import text as tx
from engine.core import H, W, hexc
from engine.scene import render_frame
from episodes.e010_flamingo_tapeworm import episode as ep

TITLE = ["A worm turned", "this shrimp red"]


def main():
    ep.label = lambda *a, **k: None                    # the title replaces the scene's top label
    ep.MATES[1] = (150, 1330, 0.7, 0.55, False)        # out from behind the title
    tl, ctx, _, Q = ep.build("illustrated")
    tl.captions = []                                   # the title replaces the caption
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    render_frame(c, 0.3, tl, ctx)
    y = 440                                            # over the water, inside the safe zone, clear of the badge
    for line in TITLE:
        for dx, dy, a in ((0, 5, 0.35), (-3, 0, 0.2), (3, 0, 0.2)):          # a soft cream glow, no hard box
            tx.center(c, line, 540 + dx, y + dy, 108, (1, 0.98, 0.93), a, bold=True)
        tx.center(c, line, 540, y, 108, hexc("#3a2a1a"), 1.0, bold=True)
        y += 122
    out = os.path.join(ep.HERE, "out", "cover.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    surf.write_to_png(out)
    print("cover", out)


if __name__ == "__main__":
    main()
