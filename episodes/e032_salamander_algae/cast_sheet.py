"""Cast picture for e032: Pretzel and Matcha in every pose the script needs.

python -m episodes.e032_salamander_algae.cast_sheet OUT.png
"""
import math
import sys

import cairo

from characters import matcha as M
from characters import pretzel as P
from engine import style, text
from engine.core import hexc, rounded_rect
from episodes.e032_salamander_algae import art as A
from episodes.e032_salamander_algae.episode import curl_at

W, H = 3000, 3960
CREAM, DARK = hexc("#f3ead8"), hexc("#2d4a50")
st = style.get("illustrated")


def label(c, txt, x, y, size=36, col=DARK):
    text.center(c, txt, x, y, size, col)


def panel(c, x, y, w, h, top, bottom):
    rounded_rect(c, x, y, w, h, 44)
    g = cairo.LinearGradient(0, y, 0, y + h)
    g.add_color_stop_rgba(0, *hexc(top))
    g.add_color_stop_rgba(1, *hexc(bottom))
    c.set_source(g)
    c.fill()


def build(out):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    c.set_source_rgba(*hexc("#234650"))
    c.paint()
    label(c, "e032: Pretzel (spotted salamander) and Matcha (green alga)", W / 2, 84, 50, CREAM)

    # 1 ---- Pretzel grown
    panel(c, 40, 150, 2920, 720, "#f5e6c0", "#e6cf9a")
    P.draw(c, st, 860, 640, 2.25, walk=0.15)
    label(c, "Pretzel, grown: 4 toes in front, 5 behind", 860, 830)
    P.draw(c, st, 2260, 400, 1.20, walk=0.4, spots=0.0, young=1.0)
    label(c, "just out of the water: no spots yet", 2260, 500)
    P.draw(c, st, 2260, 710, 1.20, walk=0.65, spots=0.55, young=0.4)
    label(c, "her spots come in", 2260, 830)

    # 2 ---- walking
    panel(c, 40, 900, 2920, 830, "#dfeadb", "#c6dacb")
    for i in range(8):
        P.draw(c, st, 400 + 730 * (i % 4), 1070 + 190 * (i // 4), 0.86, walk=i / 8)
    for i in range(4):
        P.draw_top(c, st, 400 + 730 * i, 1480, 0.95, 0, walk=i / 4)
    label(c, "one stride, from the side (8 pictures) and from above (4 pictures)", W / 2, 1690)

    # 3 ---- growing up in the egg
    panel(c, 40, 1760, 2920, 560, "#d9eedd", "#b9d8cf")
    for i, (a, txt) in enumerate(((0.02, "a dot in the egg"), (0.25, "longer"), (0.50, "head and tail"), (0.68, "eyes, first gills"), (0.85, "gills, front legs"), (1.0, "ready to hatch"))):
        x = 280 + 488 * i
        c.arc(x, 2010, 205, 0, 2 * math.pi)
        c.set_source_rgba(1, 1, 0.95, 0.45)
        c.fill_preserve()
        c.set_source_rgba(1, 1, 1, 0.9)
        c.set_line_width(6)
        c.stroke()
        A.baby_in(c, st, x, 2010, 1.32, -0.75 * min(1, a * 1.5), age=a, curl=curl_at(a))
        label(c, txt, x, 2280)

    # 4 ---- hatched
    panel(c, 40, 2350, 2920, 480, "#8fc2c4", "#4f8791")
    for i in range(3):
        P.draw_baby(c, st, 640 + 960 * i, 2550, 1.85, 0, age=1.0, curl=0.05, wag=0.42, swim=i * 2.1, gill=i, blink=1.0 if i == 1 else 0.0)
    label(c, "just hatched: three feathery gills on each side, front legs only, a clear fin (swimming; blinking in the middle)", W / 2, 2790, col=CREAM)

    # 5 ---- Matcha
    panel(c, 40, 2860, 2920, 560, "#d7ecb4", "#8cc0a0")
    M.draw(c, st, 350, 3180, 1.35, phase=0.4)
    label(c, "Matcha", 350, 3390)
    M.draw(c, st, 900, 3180, 1.35, phase=1.2, swim=1.0, light=1.0, happy=1.0)
    label(c, "in the sun", 900, 3390)
    for i, d in enumerate((0.3, 0.65, 1.0)):
        M.draw(c, st, 1420 + 330 * i, 3180, 0.86, phase=0.6, divide=d)
    label(c, "dividing", 1750, 3390)
    M.draw(c, st, 2640, 3180, 1.2, phase=0.4, threads=0.0, stress=1.0)
    label(c, "an alga inside a cell: stressed", 2640, 3390)

    # 6 ---- the eggs
    panel(c, 40, 3450, 2920, 470, "#a9d5d2", "#5c969f")
    for x, g, age, txt in ((500, 0.0, 0.0, "fresh eggs"), (1500, 0.5, 0.5, "turning green"), (2500, 1.0, 0.85, "green")):
        A.mass(c, st, 1.0, x, 3660, 0.60, green=g, age=age, with_twig=False)
        label(c, txt, x, 3896, col=CREAM)
    c.save()
    c.set_operator(cairo.OPERATOR_MULTIPLY)
    p = cairo.SurfacePattern(style._paper())
    p.set_extend(cairo.EXTEND_REFLECT)
    c.set_source(p)
    c.paint_with_alpha(0.6)
    c.restore()
    surf.write_to_png(out)


if __name__ == "__main__":
    build(sys.argv[1])
