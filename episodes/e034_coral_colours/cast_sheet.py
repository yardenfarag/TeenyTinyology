"""Cast picture for e034: Sherbet and Butter in every pose the script needs.

python -m episodes.e034_coral_colours.cast_sheet OUT.png
"""
import math
import sys

import cairo

from characters import butter as B
from characters import sherbet as S
from engine import style, text
from engine.core import clamp, ellipse, hexc, rng, rounded_rect

W, H = 3000, 5960
CREAM, DARK = hexc("#f3ead8"), hexc("#23404f")
st = style.get("illustrated")


def label(c, txt, x, y, size=36, col=CREAM):
    text.center(c, txt, x, y, size, col)


def panel(c, x, y, w, h, top, bottom):
    rounded_rect(c, x, y, w, h, 44)
    g = cairo.LinearGradient(0, y, 0, y + h)
    g.add_color_stop_rgba(0, *hexc(top))
    g.add_color_stop_rgba(1, *hexc(bottom))
    c.set_source(g)
    c.fill()


def window(c, x, y, w, h, fn):
    c.save()
    rounded_rect(c, x, y, w, h, 34)
    c.clip()
    fn()
    c.restore()


def speck(c):
    ellipse(c, 0, 0, 13, 10)
    c.set_source_rgba(*hexc("#f2845c"))
    c.fill()


def build(out):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    c.set_source_rgba(*hexc("#1c3550"))
    c.paint()
    label(c, "e034: Sherbet (coral polyp) and Butter (golden-brown alga)", W / 2, 84, 50)
    sea = ("#5aa3b4", "#2f6f8a")

    # 1 ---- Sherbet
    panel(c, 40, 150, 2920, 1010, *sea)
    S.draw(c, st, 560, 650, 1.75, t=1.0)
    label(c, "Sherbet: 12 arms, one mouth, her own stone cup", 560, 1120)
    for x, kw, txt in ((1420, dict(pigment=0.0), "brown only: the algae"), (2010, dict(algae=0.0, pigment=1.0), "her own pink, no algae"),
                       (2600, dict(algae=0.0, pigment=0.0, hungry=0.8), "neither: clear, white stone, hungry")):
        S.draw(c, st, x, 650, 1.35, t=2.0, **kw)
        label(c, txt, x, 1120)

    # 2 ---- movements
    panel(c, 40, 1190, 2920, 1010, "#4f97ab", "#2b6680")
    for i in range(8):
        S.draw(c, st, 235 + 362 * i, 1395, 0.74, t=0.2 * i, open_=i / 7, colour="purple", foot=False)
        S.draw(c, st, 235 + 362 * i, 1705, 0.74, t=0.12 * i, catch=clamp(i / 5), mouth=1.0 if i in (5, 6) else 0.0, food=speck if i < 6 else None, foot=False)
        S.draw(c, st, 235 + 362 * i, 2010, 0.74, t=0.7 * i, colour="blue", blink=i == 3, foot=False)
    label(c, "opening  ·  catching a speck and eating  ·  arms swaying, one blink", W / 2, 2175)

    # 3 ---- neighbours + branch
    panel(c, 40, 2230, 2920, 1000, *sea)
    window(c, 80, 2270, 1300, 860, lambda: S.draw_patch(c, st, 730, 2690, 0.95, t=1.0, w=1400, h=940))
    label(c, "her and her neighbours, joined by one thin skin", 730, 3190)
    for x, kw in ((1640, dict(open_=0.8)), (1990, dict(open_=0.0, pigment=0.0)), (2340, dict(open_=0.0, colour="purple")), (2690, dict(open_=0.8, algae=0.0, pigment=0.0))):
        S.draw_branch(c, x, 3060, 1.05, t=1.0, **kw)
    label(c, "one finger: arms out, brown only, with purple, bleached", 2165, 3190)

    # 4 ---- colony
    panel(c, 40, 3260, 2920, 900, "#63aebb", "#2a6480")
    for i, (col, a, p) in enumerate((("pink", 1, 1), ("purple", 1, 1), ("blue", 1, 1), ("green", 1, 1), ("pink", 1, 0))):
        S.draw_colony(c, 350 + 575 * i, 3650, 540, algae=a, pigment=p, colour=col, seed=i)
    for i, k in enumerate((1.0, 0.6, 0.25, 0.0, 0.5)):
        S.draw_colony(c, 350 + 575 * i, 4060, 540, algae=k, pigment=k, colour="blue", seed=1)
    label(c, "a colony in four colours and in brown only  ·  fading to white and coming back", W / 2, 4130)

    # 5 ---- cut open
    panel(c, 40, 4190, 2920, 830, *sea)
    S.draw_cut(c, st, 560, 4540, 1.22, t=1.0)
    label(c, "cut open: thin flesh over white stone", 560, 4990)
    window(c, 1130, 4230, 1790, 700, lambda: (panel(c, 1130, 4230, 1790, 700, "#8fd0d6", "#63aebb"),
                                             S.draw_tissue(c, st, 2025, 4555, 1.5, t=1.0)))
    label(c, "very close: her colour in the outer cells, one alga in each inner cell, stone below", 2025, 4990)

    # 6 ---- Butter
    panel(c, 40, 5050, 2920, 870, "#f7e3cf", "#e8bfa6")
    B.draw(c, st, 250, 5250, 1.30, phase=0.4)
    B.draw(c, st, 640, 5250, 1.30, phase=0.9, light=1.0, happy=1.0, sugar=0.8, bubble=1.0)
    B.draw(c, st, 1070, 5250, 1.10, phase=0.9, host=1.0)
    B.draw(c, st, 1500, 5180, 0.85, phase=0.9, swimmer=1.0)
    B.draw(c, st, 1860, 5250, 1.15, phase=0.9, stress=0.9, blink=False)
    r = rng(4)
    B.draw_crowd(c, [(2180 + 700 * r.random(), 5150 + 230 * r.random(), 16 + 24 * r.random()) for _ in range(60)], phase=1.0)
    for x, txt in ((250, "Butter"), (640, "in the sun, sugar out"), (1070, "in Sherbet's cell"), (1480, "swimming free"), (1860, "too warm"), (2530, "plain ones")):
        label(c, txt, x, 5500, 34, DARK)
    for i in range(8):
        B.draw(c, st, 190 + 190 * i, 5700, 0.62, phase=i * 0.3, divide=i / 7)
        B.draw(c, st, 1780 + 155 * i, 5680, 0.50, phase=i * 0.11, swimmer=1.0, swim=0.9, ang=0.2 * math.sin(i * 0.8))
    label(c, "one becomes two", 850, 5885, 34, DARK)
    label(c, "swimming, one picture to the next", 2320, 5885, 34, DARK)
    surf.write_to_png(out)


if __name__ == "__main__":
    build(sys.argv[1])
