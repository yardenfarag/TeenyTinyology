"""Render the cast (or one character) in every art style for review.

Usage: python -m characters.model_sheet [out.png] [--only mochi,pip,...] [--t 1.0]
"""
import argparse
import math
import os

import cairo

from engine.core import Palette, hexc, set_font, text_center
from engine import style as styles
from characters import (biscuit, dilly, doodle, kiwi, mango, mochi, noodle, peanut, pickle, pip, pixie, plum, poppy,
                        roly, sprinkle, sprout, toffee)

CELL_W, CELL_H = 560, 560


def _bg(c, st):
    g = cairo.LinearGradient(0, 0, 0, CELL_H)
    g.add_color_stop_rgba(0, *hexc("#fbf3e4"))
    g.add_color_stop_rgba(1, *hexc("#ecdcc0"))
    c.set_source(g)
    c.paint()


def cell_mochi(c, st, t):
    mochi.draw(c, st, 290, 430, 0.68, eyes=1.0, happy=1.0, breathe=math.sin(t * 2), tail=t)


def cell_mochi_sleep(c, st, t):
    mochi.draw(c, st, 290, 430, 0.68, eyes=0.0, breathe=math.sin(t * 2), tail=t)


def cell_pip(c, st, t):
    pip.draw(c, st, 280, 400, 1.15, phase=t * 3, happy=0.5)


def cell_pip_larva(c, st, t):
    pip.draw_larva(c, st, 470, 300, 1.05, t * 2)


def cell_peanut(c, st, t):
    peanut.draw(c, st, 270, 380, 1.55, phase=t * 4, wiggle=t * 3, happy=0.6)


def cell_noodle(c, st, t):
    pts = noodle.worm_curve((90, 420), (500, 160), t, amp=60, waves=2.0)
    noodle.draw(c, st, pts, 16, 1.0, size=0.8, happy=0.6)
    noodle.draw_egg_packet(c, st, 470, 430, 30, seed=3)
    noodle.draw_cyst(c, st, 380, 470, 22)


def cell_plum(c, st, t):
    c.set_source_rgba(*hexc("#6a4426"))
    c.set_line_width(14)
    c.move_to(120, 452)
    c.line_to(520, 440)
    c.stroke()
    plum.draw(c, st, 330, 445, 1.25, happy=1.0)


def cell_pickle(c, st, t):
    pickle.draw(c, st, 330, 420, 1.15, phase=t * 3, antenna=t * 2, happy=0.5)


def cell_pickle_xray(c, st, t):
    def inside(cc):
        doodle.draw_along(cc, st, doodle.coil_points(-72, -58, 60, 6, t, squash=0.55), 5, face=False)
    pickle.draw(c, st, 330, 420, 1.15, xray=inside, xray_alpha=1.0, antenna=t * 2)


def cell_pixie(c, st, t):
    pixie.draw(c, st, 360, 440, 1.0, happy=0.5)


def cell_pixie_rest(c, st, t):
    pixie.draw(c, st, 360, 420, 1.0, rest=1.0)
    pixie.draw_nymph(c, st, 330, 520, 1.1, t * 2)


def cell_doodle(c, st, t):
    doodle.draw_along(c, st, doodle.swim_points(470, 250, 380, t), 13, happy=0.5)
    doodle.draw_along(c, st, doodle.coil_points(170, 420, 90, 6, t), 7, face=False)
    doodle.draw_cyst(c, st, 420, 430, 34, t=t)


def cell_roly(c, st, t):
    roly.draw(c, st, 280, 300, 0.80, phase=t * 2, female=True, happy=0.5)
    roly.draw(c, st, 300, 470, 0.80 * roly.MALE_S / roly.FEMALE_S, phase=t * 2 + 1.4, female=False)
    roly.draw_manca(c, st, 462, 486, 0.26, phase=t * 3)


def cell_roly_facing(c, st, t):
    roly.draw_facing(c, st, 290, 300, 0.95, phase=t * 2, grip=0.0, happy=0.4, tilt=0.45)


def cell_roly_stages(c, st, t):
    roly.draw(c, st, 290, 200, 0.70, phase=t * 2, grip=1.0)
    roly.draw_underside(c, st, 290, 420, 0.70, eggs=1.0, phase=t * 2)


def cell_mango(c, st, t):
    mango.draw(c, st, 300, 300, 0.50, phase=t * 2, happy=0.6)
    mango.draw(c, st, 300, 460, 0.50, phase=t * 2 + 1.0, mouth=1.0)


def cell_mango_front(c, st, t):
    def inside(cc):
        roly.draw_facing(cc, st, 0, 40, 0.60, phase=t * 2, grip=1.0, happy=0.3, tilt=0.70)
    mango.draw_front(c, st, 280, 290, 0.80, mouth=1.0, inside=inside, teeth=1.0, phase=t * 2)


def cell_mango_front_shut(c, st, t):
    mango.draw_front(c, st, 280, 290, 0.80, mouth=0.12, teeth=0.0, phase=t * 2)


def cell_mango_gills(c, st, t):
    mango.draw_gill_chamber(c, st, 280, 300, 0.70, phase=t * 2)
    roly.draw(c, st, 250, 300, 0.30, ang=-0.4, phase=t * 2, female=False, grip=1.0)


def cell_biscuit(c, st, t):
    biscuit.draw(c, st, 250, 470, 0.66, eyes=1.0, head=1.0, tail=t * 3, wag=0.8, happy=1.0, tongue=0.6,
                 breathe=math.sin(t * 2))


def cell_biscuit_nap(c, st, t):
    biscuit.draw_curled(c, st, 280, 470, 0.85, eyes=0.0, breathe=math.sin(t * 2), tail=t, ear=0.3)
    bx, by = biscuit.to_world(280, 470, 0.85, *biscuit.CURL_SKIN_SPOT)
    poppy.draw(c, st, bx, by - poppy.FEET_Y * 0.45, 0.45, fly=0.0, probe=1.0, fed=0.6)   # feet on his back


def cell_biscuit_xray(c, st, t):
    def worms(cc):
        dilly.draw_along(cc, st, dilly.resample(list(reversed(biscuit.ARTERY))[1:4]), 6, face=False)
    biscuit.draw(c, st, 250, 470, 0.66, eyes=1.0, head=1.0, tail=t * 3, wag=0.4,
                 xray=lambda cc: biscuit.draw_chest(cc, st, t, worms), xray_alpha=1.0)


def cell_poppy(c, st, t):
    poppy.draw(c, st, 330, 250, 1.35, fly=1.0, phase=t, happy=0.5)


def cell_poppy_bite(c, st, t):
    c.set_source_rgba(*hexc("#dba468"))
    c.rectangle(0, 470, CELL_W, 100)
    c.fill()
    poppy.draw(c, st, 300, 470 - poppy.FEET_Y * 1.35, 1.35, fly=0.0, probe=1.0, fed=0.8, phase=t)


def cell_dilly(c, st, t):
    dilly.draw_along(c, st, dilly.wiggle_points(470, 210, 400, t, amp=26), 22, happy=0.6)
    dilly.draw_along(c, st, dilly.wiggle_points(90, 420, 300, t + 1, ang=0.0, amp=22), 15, male=True, face=True)


def cell_dilly_small(c, st, t):
    dilly.draw_along(c, st, dilly.wiggle_points(420, 190, 240, t, amp=14), 14, happy=0.5)   # larva close-up
    dilly.draw_along(c, st, dilly.curl_points(280, 380, 70, t), 12, happy=0.3)             # nestled adult
    for k in range(4):
        dilly.draw_microfilaria(c, st, 120 + k * 110, 500 - 20 * (k % 2), 1.6, t + k, ang=0.2 * k, face=True)


def cell_kiwi(c, st, t):
    kiwi.draw(c, st, 280, 300, 0.95, phase=t * 2, happy=0.5, pinch=0.4, look=(0.2, 0.1))


def cell_kiwi_guard(c, st, t):
    def sac(cc):
        toffee.draw_sac(cc, st, 0, 112, 0.62, eggs=1.0, phase=t * 2, happy=0.4, stalk=False)
    kiwi.draw(c, st, 280, 290, 0.95, phase=t * 2, happy=0.8, raise_=0.8, pinch=0.6, sac=sac, claw=0.8)


def cell_kiwi_xray(c, st, t):
    def roots(cc):
        toffee.draw_roots(cc, st, 0, 0, 1.0, grow=1.0, seed=1, arms=6, length=100)
    kiwi.draw(c, st, 280, 300, 0.95, phase=t * 2, happy=0.2, xray=roots, xray_alpha=0.9)


def cell_kiwi_under(c, st, t):
    # left: a male's narrow flap · middle: a mother crab's wide flap opened off her eggs · right: Kiwi's
    # widened flap opened off Toffee's sac
    kiwi.draw_underside(c, st, 100, 300, 0.40, flap=0.0, phase=t * 2)
    kiwi.draw_underside(c, st, 280, 300, 0.40, flap=1.0, lift=0.85, eggs=1.0, phase=t * 2 + 0.5)

    def sac(cc):
        toffee.draw_sac(cc, st, 0, 28, 1.0, eggs=0.7, phase=t * 2, stalk=False, happy=0.3)
    kiwi.draw_underside(c, st, 460, 300, 0.40, flap=1.0, lift=0.85, under=sac, phase=t * 2 + 1)


def cell_toffee(c, st, t):
    toffee.draw_larva(c, st, 150, 150, 2.4, phase=t, happy=0.5)
    toffee.draw_male(c, st, 150, 250, 2.4, phase=t + 1)
    toffee.draw_kentrogon(c, st, 400, 160, 2.2, inject=0.6)
    toffee.draw_sac(c, st, 180, 420, 1.1, eggs=0.8, phase=t * 2, happy=0.5, males=1.0)
    toffee.draw_roots(c, st, 420, 400, 0.9, grow=1.0, seed=2, arms=5, length=70)
    for k in range(4):
        toffee.draw_nauplius(c, st, 430 + 25 * (k % 2), 250 + 22 * k, 1.3, phase=t + k, ang=-0.4 * k)


def cell_sprout(c, st, t):
    sprout.draw(c, st, 220, 330, 1.25, hover=1.0, phase=t, happy=0.6, ang=0.05)


def cell_sprout_perch(c, st, t):
    c.set_source_rgba(*hexc("#6a4426"))
    c.set_line_width(10)
    c.move_to(80, 452)
    c.line_to(500, 440)
    c.stroke()
    sprout.draw(c, st, 250, 448 - sprout.FEET_Y * 1.25, 1.25, hover=0.0, happy=0.4)


def cell_sprinkle(c, st, t):
    sprinkle.draw_top(c, st, 250, 300, 2.6, phase=t, feel=t, face=True)


def cell_sprinkle_true(c, st, t):
    sprinkle.draw_top(c, st, 250, 300, 2.6, phase=t + 0.3, feel=t, face=False)


def cell_sprinkle_side(c, st, t):
    sprinkle.draw(c, st, 220, 260, 2.4, phase=t * 1.3, run=1.0, feel=t * 2)
    sprinkle.draw(c, st, 200, 450, 1.8, tuck=1.0, blink=True)
    for k in range(3):
        sprinkle.draw_egg(c, st, 380 + 46 * k, 470 - 10 * (k % 2), 1.6, ang=0.3 * k)


CELLS = {
    "mochi": [("Mochi", cell_mochi), ("Mochi (napping)", cell_mochi_sleep)],
    "pip": [("Pip", cell_pip), ("Pip (larva)", cell_pip_larva)],
    "peanut": [("Peanut", cell_peanut)],
    "noodle": [("Noodle", cell_noodle)],
    "plum": [("Plum", cell_plum)],
    "pickle": [("Pickle", cell_pickle), ("Pickle (x-ray: Doodle coiled)", cell_pickle_xray)],
    "pixie": [("Pixie", cell_pixie), ("Pixie resting + as a nymph", cell_pixie_rest)],
    "doodle": [("Doodle (swimming, coiled, cyst)", cell_doodle)],
    "roly": [("Roly (female, male, manca)", cell_roly),
             ("Roly gripping + her brood pouch", cell_roly_stages),
             ("Roly head-on (looking back out at us)", cell_roly_facing)],
    "mango": [("Mango (swimming, mouth open)", cell_mango),
              ("Mango head-on: Roly in place, tooth patch", cell_mango_front),
              ("Mango head-on, mouth nearly shut", cell_mango_front_shut),
              ("Mango's gill chamber (Roly as a male)", cell_mango_gills)],
    "biscuit": [("Biscuit", cell_biscuit), ("Biscuit napping (Poppy biting)", cell_biscuit_nap),
                ("Biscuit x-ray: lungs, heart, Dilly", cell_biscuit_xray)],
    "poppy": [("Poppy flying", cell_poppy), ("Poppy biting, fed", cell_poppy_bite)],
    "dilly": [("Dilly + a male (coiled tail)", cell_dilly), ("Dilly: larva, nestled, babies", cell_dilly_small)],
    "kiwi": [("Kiwi", cell_kiwi), ("Kiwi guards the sac", cell_kiwi_guard),
             ("Kiwi x-ray: Toffee's roots", cell_kiwi_xray),
             ("Belly: male · mother · Kiwi", cell_kiwi_under)],
    "toffee": [("Toffee: larva, male, needle, sac, roots", cell_toffee)],
    "sprout": [("Sprout hovering", cell_sprout), ("Sprout perched", cell_sprout_perch)],
    "sprinkle": [("Sprinkle from above (tiny face)", cell_sprinkle),
                 ("From above: no eyes (true to life)", cell_sprinkle_true),
                 ("Side: running · tucked in · eggs", cell_sprinkle_side)],
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out", nargs="?", default="model_sheet.png")
    ap.add_argument("--only", default="")
    ap.add_argument("--t", type=float, default=1.0)
    a = ap.parse_args()
    keys = [k for k in CELLS if not a.only or k in a.only.split(",")]
    cells = [cell for k in keys for cell in CELLS[k]]
    names = ["cute", "real", "illustrated"]
    head = 70
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, CELL_W * len(names), head + CELL_H * len(cells))
    c = cairo.Context(surf)
    c.set_source_rgba(*hexc("#2b2622"))
    c.paint()
    for j, n in enumerate(names):
        text_center(c, {"cute": "A · Cute", "real": "B · Realistic", "illustrated": "C · Illustrated"}[n],
                    CELL_W * j + CELL_W / 2, 50, 40, (1, 1, 1), bold=True)
    for i, (label, fn) in enumerate(cells):
        for j, n in enumerate(names):
            st = styles.get(n)
            c.save()
            c.translate(CELL_W * j, head + CELL_H * i)
            c.rectangle(0, 0, CELL_W - 4, CELL_H - 4)
            c.clip()
            _bg(c, st)
            fn(c, st, a.t)
            if n == "illustrated":
                c.set_operator(cairo.OPERATOR_MULTIPLY)
                c.set_source_surface(styles._paper(), 0, 0)
                c.paint()
                c.set_operator(cairo.OPERATOR_OVER)
            set_font(c, 30, bold=True)
            text_center(c, label, CELL_W / 2, 44, 30, hexc("#3a2a1a"), bold=True)
            c.restore()
    surf.write_to_png(a.out)
    print("wrote", os.path.abspath(a.out))


if __name__ == "__main__":
    main()
