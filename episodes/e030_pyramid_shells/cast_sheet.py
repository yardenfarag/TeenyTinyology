"""The cast picture of e030 (Pancake and Penny), for the owner to approve before any scene is made.

    .venv/Scripts/python -m episodes.e030_pyramid_shells.cast_sheet            -> for-review/e030_pyramid_shells/1_cast/e030_cast_v1.png
    .venv/Scripts/python -m episodes.e030_pyramid_shells.cast_sheet walk       -> ..._walk_v1.png (10 frames, each standing foot marked)
"""
import math
import sys
from pathlib import Path

import cairo

from characters import pancake, penny
from engine import style
from engine.core import TAU, hexc, new_surface, rounded_rect, text_center

OUT = Path(__file__).resolve().parents[2] / "for-review" / "e030_pyramid_shells" / "1_cast"
BG, INK, SEA, SAND = hexc("#e3ead0"), hexc("#33271a"), hexc("#4f93a8"), hexc("#e2cfa4")
W, H = 2600, 3760


def label(c, txt, x, y, size=30, col=INK, bold=False):
    text_center(c, txt, x, y, size, col, bold=bold)


def sheet():
    st = style.get("illustrated")
    sf, c = new_surface(W, H)
    c.set_source_rgba(*BG)
    c.paint()
    label(c, "e030: Pancake (a camel) and Penny (a nummulite)", W / 2, 66, 46, bold=True)

    # ---- Pancake
    pancake.draw(c, st, 470, 1010, 1.35)
    label(c, "Pancake, standing", 520, 1085)
    heads = (("profile", dict()), ("turning", dict(turn=0.42)), ("looking at us", dict(turn=0.95)),
             ("blink", dict(blink=1, ear=-0.4)), ("chewing, side to side", dict(chew=0.30, mouth=0.25)), ("chewing, from the front", dict(chew=0.25, turn=1.0)))
    for i, (txt, k) in enumerate(heads):
        x, y = 1440 + (i % 3) * 420, 250 + (i // 3) * 480
        pancake.draw_head(c, st, x, y, 1.25, **k)
        label(c, txt, x + 30, y + 325)

    for i in range(8):
        pancake.draw(c, st, 140 + i * 318, 1480, 0.385, phase=i / 8, tail=i * TAU / 8, swish=0.2)
    label(c, "walking: both legs on one side go together", W / 2, 1545)

    poses = (("looking at the ground", dict(down=0.62, look=(0.2, 0.6))), ("nose to the sand", dict(down=1.0, look=(0.3, 0.8))),
             ("looking at us", dict(turn=0.9, ear=0.3, swish=0.8, tail=1.6)), ("eyes closed, chewing", dict(blink=1, chew=0.3, nod=-0.06)))
    for i, (txt, k) in enumerate(poses):
        pancake.draw(c, st, (210, 850, 1500, 2130)[i], 2080, 0.66, **k)
        label(c, txt, (290, 930, 1580, 2210)[i], 2145)

    # ---- Penny, in her sea
    c.save()
    rounded_rect(c, 40, 2200, W - 80, 830, 40)
    c.clip()
    c.set_source_rgba(*SEA)
    c.paint()
    c.move_to(0, 2500)
    for k in range(27):
        c.line_to(k * 100, 2520 + 9 * math.sin(k * 0.9))
    c.line_to(W, 2640)
    c.line_to(0, 2640)
    c.close_path()
    c.set_source_rgba(*SAND)
    c.fill()
    c.rectangle(0, 2640, W, 400)
    c.set_source_rgba(*hexc("#3f7f95"))
    c.fill()
    c.restore()
    white = hexc("#fdf8ec")
    for i, (txt, k) in enumerate((("Penny, alive", dict(threads=1, shadow=False)), ("blink, threads half in", dict(threads=0.45, blink=1)),
                                  ("lying on the sea floor", dict(threads=1, tilt=0.60, shadow=True)), ("from the side: a thin lens, no face", dict(threads=0.8, tilt=1.0, shadow=True)),
                                  ("an empty shell", dict(alive=False, tilt=0.45, shadow=True)))):
        tilt = k.get("tilt", 0)
        y = 2400 if tilt == 0 else 2540 - penny.floor_y(1, tilt) * 1.12
        penny.draw(c, st, 290 + i * 505, y, 1.12, t=1.2 + i, **k)
        label(c, txt, 290 + i * 505, 2620, 30)
    for i in range(5):
        g = (0.0, 0.18, 0.42, 0.70, 1.0)[i]
        penny.draw(c, st, (170, 400, 670, 985, 1350)[i], 2810, 1.2, grown=g, cut=1, threads=0.5, t=i, look=(0.2, 0))
    label(c, "growing: new rooms round and round", 760, 3005, 30, white)
    penny.draw(c, st, 1790, 2810, 1.3, cut=0.36, t=2)
    label(c, "the side opens", 1790, 3005, 30, white)
    penny.draw(c, st, 2230, 2810, 1.3, cut=1, cap=False)
    label(c, "cut open: one cell, hundreds of rooms", 2230, 3005, 30, white)

    # ---- many, and stone
    penny.draw_pile(c, st, 610, 3500, 1.12)
    label(c, "millions of empty shells", 610, 3590)
    penny.draw_stone(c, st, 1240, 3130, 780, 400, size=0.42)
    label(c, "in limestone: round ones and thin slices", 1630, 3590)
    pancake_foot(c, st, 2110, 3110, 430, 420)
    label(c, "true size, next to Pancake's foot", 2325, 3590)
    label(c, "(the biggest ones were about 5 cm wide)", W / 2, 3680, 28)
    return sf


CM = -pancake.TOP / 210                                     # local units per centimetre if the hump is 2.1 m high


def pancake_foot(c, st, x, y, w, h):
    """Her front foot and a 4 cm Penny at the true scale."""
    s = 2.5
    c.save()
    rounded_rect(c, x, y, w, h, 24)
    c.clip()
    c.set_source_rgba(*hexc("#cfe3ea"))
    c.paint()
    c.rectangle(x, y + h - 90, w, 90)
    c.set_source_rgba(*SAND)
    c.fill()
    fx, fy = pancake.foot_world(0, 0, s, "nf")
    pancake.draw(c, st, x + 150 - fx, y + h - 60 - fy, s)
    penny.draw(c, st, x + 360, y + h - 48 - 2 * CM * s * 0.6, 2 * CM * s / penny.R, tilt=0.55, shadow=True)
    c.restore()


def walk():
    st = style.get("illustrated")
    sf, c = new_surface(2960, 1180)
    c.set_source_rgba(*BG)
    c.paint()
    s = 0.72
    for i in range(10):
        x, y = 220 + (i % 5) * 585, 530 + (i // 5) * 575
        pancake.draw(c, st, x, y, s, phase=i / 10, tail=i * TAU / 10, swish=0.2)
        c.set_source_rgba(0, 0, 0, 0.45)
        c.rectangle(x - 220, y + 1, 480, 1.5)
        c.fill()
        for key, col in (("nh", "#c0392b"), ("nf", "#c0392b"), ("fh", "#2c6fbb"), ("ff", "#2c6fbb")):
            fx, fy = pancake.foot_world(x, y, s, key, i / 10)
            down = fy > y - 1
            c.arc(fx, y + 14, 6, 0, TAU)
            c.set_source_rgba(*hexc(col))
            c.fill() if down else c.stroke()
        label(c, str(i + 1), x, y + 45, 24)
    return sf


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    if "walk" in sys.argv:
        walk().write_to_png(str(OUT / "e030_walk_v1.png"))
    else:
        sheet().write_to_png(str(OUT / "e030_cast_v1.png"))
