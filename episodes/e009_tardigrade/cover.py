"""Cover image for the upload pack: the close-up of Teddy walking on the moss (the episode's biggest view of her),
the hook as the title over the moss (centred on x 540, a statement, not a question: owner, e008)."""
import os

import cairo

from engine import text as tx
from engine.core import H, W, hexc
from engine.scene import render_frame
from episodes.e009_tardigrade import episode as ep

TITLE = ["This tiny animal", "survived space"]


def main():
    ep.label = lambda *a, **k: None                    # the title replaces the scene's top label
    tl, ctx, _, Q = ep.build("illustrated")
    tl.captions = []                                   # the title replaces the caption
    t = Q["legs"].word("claws") + 0.3                  # the push-in on her legs and claws
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    render_frame(c, t, tl, ctx)
    y = 470                                            # over the moss, inside the safe zone, clear of the badge
    for line in TITLE:
        for dx, dy, a in ((0, 5, 0.35), (-3, 0, 0.2), (3, 0, 0.2)):          # a soft cream glow, no hard box
            tx.center(c, line, 540 + dx, y + dy, 100, (1, 0.98, 0.93), a, bold=True)
        tx.center(c, line, 540, y, 100, hexc("#3a2a1a"), 1.0, bold=True)
        y += 116
    out = os.path.join(ep.HERE, "out", "cover.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    surf.write_to_png(out)
    print("cover", out)


if __name__ == "__main__":
    main()
