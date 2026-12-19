"""Cast picture for e033: Papaya and Cheddar in every pose the script needs.

python -m episodes.e033_hoopoe_eggs.cast_sheet OUT.png
"""
import math
import sys

import cairo

from characters import cheddar as C
from characters import papaya as P
from engine import style, text
from engine.core import hexc, rng, rounded_rect

W, H = 3000, 4760
CREAM = hexc("#f3ead8")
INK = hexc("#3b2a1e")
st = style.get("illustrated")


def label(c, txt, x, y, size=36, col=INK):
    text.center(c, txt, x, y, size, col)


def panel(c, y, h, top, bottom):
    c.save()
    rounded_rect(c, 40, y, 2920, h, 44)
    g = cairo.LinearGradient(0, y, 0, y + h)
    g.add_color_stop_rgba(0, *hexc(top))
    g.add_color_stop_rgba(1, *hexc(bottom))
    c.set_source(g)
    c.fill_preserve()
    c.clip()


def build(out):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    c.set_source_rgba(*hexc("#4a3a2c"))
    c.paint()
    label(c, "e033: Papaya (Eurasian hoopoe) and Cheddar (bacterium in her nesting oil)", W / 2, 84, 50, CREAM)

    # 1 ---- the portraits
    panel(c, 150, 820, "#dfe6cf", "#b9c79a")
    P.draw(c, st, 540, 880, 1.5, "stand", shadow=0.3, phase=0.4)
    label(c, "Papaya, crest folded", 540, 944)
    P.draw(c, st, 1450, 880, 1.5, "alert", shadow=0.3, phase=0.9)
    label(c, "alert: the crest opens like a fan", 1450, 944)
    for i in range(5):
        P.draw_head(c, st, 2250 + 290 * (i % 2) + (145 if i == 4 else 0), 330 + 235 * (i // 2), 0.95, crest=i / 4, root=(-36, 90))
    label(c, "crest opening", 2400, 944)
    c.restore()

    # 2 ---- motion
    panel(c, 1000, 420, "#d3dcb8", "#a9ba86")
    for i in range(8):
        p, f = P.walk(i / 8)
        P.draw(c, st, 250 + 356 * i, 1330, 0.76, p, f, shadow=0.3)
    label(c, "walking: small steps with a nod, 8 frames", W / 2, 1396)
    c.restore()
    panel(c, 1450, 1040, "#c7dbe4", "#dfe7dc")
    for i in range(8):
        P.fly(c, st, 400 + 730 * (i % 4), 1780 + 430 * (i // 4), 0.74, i / 8)
    label(c, "flying: one slow, floppy wingbeat, 8 frames", W / 2, 2460)
    c.restore()

    # 3 ---- what she does
    panel(c, 2520, 640, "#e6dcc4", "#c9b892")
    for x, n, txt, oil in ((490, "probe", "probing the ground", None), (1180, "reach", "reaching the oil pouch above her tail", (1, 1)),
                           (1900, "belly", "spreading oil on her belly", None), (2590, "sit", "sitting on the eggs", None)):
        P.draw(c, st, x, 3060, 1.22, n, oil=oil, shadow=0.3, phase=0.3)
        label(c, txt, x, 3128)
    c.restore()

    # 4 ---- eggs and chicks
    panel(c, 3190, 520, "#efe6d2", "#d8c8a4")
    for i in range(5):
        P.draw_egg(c, 200 + 300 * i, 3390, 4.3, -0.1, k=i / 4, seed=i + 1)
    label(c, "new laid: pale blue", 290, 3580)
    label(c, "day by day, as she paints", 800, 3580)
    label(c, "brown", 1400, 3580)
    for i, (yaw, gape) in enumerate(((0, 0.0), (35, 0.5), (60, 1.0), (20, 1.0))):
        P.draw_chick(c, st, 1790 + 310 * i, 3570, 1.75, yaw=yaw, gape=gape, phase=i)
    label(c, "chicks begging", 2260, 3670)
    c.restore()

    # 5 ---- Cheddar
    panel(c, 3740, 980, "#6e4522", "#3c2211")
    C.draw(c, st, 520, 4020, 2.5, phase=0.3)
    label(c, "Cheddar (the twin cell behind her is a sister)", 520, 4290, col=CREAM)
    C.draw(c, st, 1400, 4020, 1.7, phase=0.5, munch=0.9)
    label(c, "eating", 1400, 4290, col=CREAM)
    C.draw(c, st, 2050, 4020, 1.7, phase=0.9, divide=0.8)
    label(c, "dividing", 2050, 4290, col=CREAM)
    for i in range(4):
        C.draw_sister(c, 2510 + 210 * (i % 2), 3900 + 200 * (i // 2), 1.0, 0.7 * i, i, phase=i)
    label(c, "her sisters", 2620, 4290, col=CREAM)
    for i in range(5):
        C.draw_other(c, 230 + 230 * i, 4490, 1.25, 0.4 * i, i, i, phase=i)
    label(c, "other bacteria in the oil", 690, 4650, col=CREAM)
    for i, w in enumerate((0.0, 0.5, 1.0)):
        C.draw_germ(c, 1480 + 280 * i, 4490, 1.25, 0.3, phase=i, weak=w, seed=i)
    label(c, "a harmful germ: healthy, then weak", 1760, 4650, col=CREAM)
    r = rng(5)
    for i in range(26):
        a, d = i * 2.4, math.sqrt((i + 0.5) / 26)
        C.draw_killer(c, 2520 + 190 * d * math.cos(a), 4490 + 80 * d * math.sin(a), r.uniform(8, 12))
    label(c, "the germ-killers she makes", 2520, 4650, col=CREAM)
    c.restore()

    c.set_operator(cairo.OPERATOR_MULTIPLY)
    p = cairo.SurfacePattern(style._paper())
    p.set_extend(cairo.EXTEND_REFLECT)
    c.set_source(p)
    c.paint_with_alpha(0.6)
    surf.write_to_png(out)


if __name__ == "__main__":
    build(sys.argv[1])
