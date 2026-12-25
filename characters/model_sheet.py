"""Render the cast (or one character) in every art style for review.

Usage: python -m characters.model_sheet [out.png] [--only mochi,pip,...] [--t 1.0]
"""
import argparse
import math
import os

import cairo

from engine.core import Palette, ellipse, hexc, set_font, smooth_path, text_center
from engine import kit, style as styles
from characters import (basil, biscuit, button, cashew, clover, crumb, dilly, doodle, dusty, fig, hazel, kiwi, lychee, mango, maple, mochi, muffin, nacho, noodle, olive, peanut, pepper, person, pesto, pickle, pip, pixie, plum, poppy,
                        roly, sprinkle, sprout, teddy, tilly, toffee, truffle, waffle, willow)

CELL_W, CELL_H = 560, 560
PAGE = 40      # cells per image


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


def cell_peanut_clamp(c, st, t):
    # a grass blade; she has climbed it head-up and clamps her jaws on the tip
    gx, ay, sc, dip = 330, 330, 1.25, 0.5
    mx, my = peanut.to_world(gx - 12, ay, sc, -math.pi / 2, *peanut.mandible_local(dip))
    blade = [(gx + 10, 560), (gx + 4, 400), (gx, 250), (gx - 8, my + 40), (mx + 6, my + 4), (mx - 8, my - 6)]
    for col, w in (("#4f7a34", 26), ("#7fae52", 20)):
        smooth_path(c, blade)
        c.set_source_rgba(*hexc(col))
        c.set_line_width(w)
        c.set_line_cap(1)
        c.stroke()
    peanut.draw(c, st, gx - 12, ay, sc, ang=-math.pi / 2, walking=False, head_dip=dip, jaw=0.35,
                wiggle=t * 3, blink=True)


def cell_peanut_xray(c, st, t):
    def head(cc):
        wx, wy = peanut.WILLOW_SPOT
        peanut.draw_brain(cc, st, t, lambda c2: willow.draw(c2, st, wx, wy, 0.22, ang=-2.2, grown=0.0, phase=t))

    def belly(cc):
        for k, (bx, by) in enumerate(peanut.BELLY_SPOTS):
            willow.draw_cyst(cc, st, bx, by, 10.5, t + k)
    peanut.draw(c, st, 280, 400, 1.75, phase=t * 4, wiggle=t * 3, walking=False, xray_head=head, xray_belly=belly,
                xray_alpha=1.0)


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


def cell_willow(c, st, t):
    willow.draw(c, st, 190, 300, 3.4, ang=-math.pi / 2 + 0.12, grown=0.0, phase=t * 2, happy=0.5)
    willow.draw(c, st, 400, 300, 2.3, ang=-math.pi / 2 - 0.10, grown=1.0, phase=t * 2 + 1, happy=0.3)


def cell_willow_stages(c, st, t):
    willow.draw_slime_ball(c, st, 150, 190, 78, t, seed=2)
    for k in range(3):
        willow.draw_cercaria(c, st, 330 + 70 * k, 150 + 40 * (k % 2), 3.2, t + k, ang=0.3 - 0.4 * k, face=True)
    for k in range(3):
        willow.draw_cyst(c, st, 120 + 120 * k, 400 + 24 * (k % 2), 46, t + k)
    for k in range(3):
        willow.draw_egg(c, st, 440 + 26 * k, 480 - 34 * k, 2.2, ang=0.5 * k)


def cell_button(c, st, t):
    button.draw(c, st, 290, 440, 1.25, phase=t * 2, happy=0.5)


def cell_button_slime(c, st, t):
    x, y, sc = 262, 440, 1.32
    px, py = button.PORE

    def squeeze(cc):                               # one ball half-way out of the breathing hole
        willow.draw_slime_ball(cc, st, px + 5, py + 15, 19, t, n=6, seed=1)

    button.draw(c, st, x, y, sc, phase=t * 2 + 1, pore=1.0, blink=True, tent=0.6, out=squeeze)
    # the balls she has already dropped lie beside her (toward us) in a glistening trail
    smooth_path(c, [(x - 250, y + 40), (x - 110, y + 48), (x + 40, y + 40)])
    c.set_source_rgba(1, 1, 1, 0.55)
    c.set_line_width(22)
    c.set_line_cap(1)
    c.stroke()
    willow.draw_slime_ball(c, st, x + 20, y + 38, 25, t + 1, n=8, seed=4)
    willow.draw_slime_ball(c, st, x - 150, y + 44, 25, t + 2, n=8, seed=6)
    # sheet-only helpers: where the hole is, and the way the balls go
    wx, wy = button.pore_world(x, y, sc)
    ink = hexc("#3a2a1a")
    c.set_source_rgba(*ink[:3], 0.8)
    c.set_line_width(2.5)
    c.move_to(wx + 8, wy - 12)
    c.line_to(wx + 92, wy - 190)
    c.stroke()
    text_center(c, "breathing hole", wx + 96, wy - 200, 26, ink, bold=True)
    ax, ay = x + 14, y + 6                         # arrow: out of the hole, down her side, onto the ground
    c.set_dash([8, 7])
    c.move_to(wx + 4, wy + 50)
    c.curve_to(wx + 2, wy + 80, ax + 10, ay - 40, ax, ay)
    c.stroke()
    c.set_dash([])
    c.move_to(ax - 9, ay - 12)
    c.line_to(ax, ay + 2)
    c.line_to(ax + 11, ay - 10)
    c.stroke()


def cell_clover(c, st, t):
    clover.draw(c, st, 240, 500, 0.66, tail=t, happy=0.6, breathe=math.sin(t * 2))


def cell_clover_graze(c, st, t):
    clover.draw(c, st, 240, 500, 0.66, graze=1.0, mouth=0.5, tongue=0.7, tail=t + 1, blink=True)


def cell_clover_head(c, st, t):
    clover.draw_head(c, st, 210, 270, 1.3, ang=0.9, mouth=0.6, tongue=0.9, happy=0.4)


def cell_clover_xray(c, st, t):
    def flukes(cc):
        for k, (d, u) in enumerate(((0, 2), (1, 1), (3, 1), (4, 1))):
            (x0, y0), (x1, y1) = clover.DUCTS[d][u - 1], clover.DUCTS[d][u]
            willow.draw(cc, st, (x0 + x1) / 2, (y0 + y1) / 2, 0.36, ang=math.atan2(y1 - y0, x1 - x0), grown=1.0,
                        phase=t + k, face=False)
    clover.draw(c, st, 240, 500, 0.66, tail=t, xray=lambda cc: clover.draw_liver(cc, st, t, flukes), xray_alpha=1.0)


def cell_crumb(c, st, t):
    crumb.draw(c, st, 300, 430, 1.25, phase=t * 3, sniff=0.6, tail=t, happy=0.5)


def cell_crumb_walk(c, st, t):
    crumb.draw(c, st, 250, 330, 0.78, phase=t * 3 + 0.6, walking=True, lift=0.25, tail=t, look=(0.6, -0.4))
    crumb.draw(c, st, 330, 520, 0.78, phase=t, lift=-0.35, tail=t + 1, blink=True)


def cell_crumb_xray(c, st, t):
    def brain(cc):
        bx, by = crumb.BRAIN
        for k, (dx, dy, r) in enumerate(((-14, 2, 11.0), (12, -6, 9.0), (16, 12, 6.5))):
            cashew.draw_cyst(cc, st, bx + dx, by + dy, r, t + k, n=5, face=False, seed=k + 1)
    crumb.draw(c, st, 270, 440, 1.55, phase=t, sniff=0.3, tail=t, brain=brain, happy=0.4)


def cell_cashew(c, st, t):
    cashew.draw(c, st, 280, 300, 2.6, phase=t * 2, happy=0.6)
    cashew.draw_pair(c, st, 140, 470, 0.9, t, 0.45)
    cashew.draw_pair(c, st, 400, 470, 0.9, t, 0.95)


def cell_cashew_stages(c, st, t):
    cashew.draw_cyst(c, st, 190, 300, 150, t)
    cashew.draw_oocyst(c, st, 430, 220, 70, t, sporulated=1.0)
    cashew.draw_oocyst(c, st, 440, 420, 55, t, sporulated=0.0)


def cell_teddy(c, st, t):
    teddy.draw(c, st, 270, 400, 1.25, phase=t * 2)


def cell_teddy_walk(c, st, t):
    teddy.draw(c, st, 220, 300, 0.8, phase=t * 3, walking=True, look=(0.6, 0.0))
    teddy.draw(c, st, 330, 500, 0.8, phase=t * 3 + 1.4, walking=True, blink=True)


def cell_teddy_tun(c, st, t):
    for k, (x, y, tn) in enumerate(((150, 270, 0.35), (410, 270, 0.7), (280, 470, 1.0))):
        teddy.draw(c, st, x, y, 0.8, phase=t, tun=tn)


def cell_teddy_eggs(c, st, t):
    teddy.draw_eggs(c, st, 270, 300, 1.75, t)
    teddy.draw(c, st, 280, 500, 0.7, phase=t * 2)


def _water(c, y=0):
    c.rectangle(0, y, CELL_W, CELL_H)
    c.set_source_rgba(*hexc("#8fc7cf")[:3], 0.75)
    c.fill()


def cell_pepper(c, st, t):
    _water(c)
    pepper.draw(c, st, 300, 200, 1.2, red=0.0, phase=t, eggs=0.8, happy=0.5)
    pepper.draw(c, st, 300, 430, 1.2, red=1.0, phase=t + 0.7, happy=0.5)


def cell_pepper_tilly(c, st, t):
    _water(c)
    x, y, k = 250, 470, 1.25

    def inside(cc):
        tilly.draw_young(cc, st, *pepper.INSIDE, tilly.IN_PEPPER, phase=t)
    for i, r in enumerate((0.0, 0.35, 0.7, 1.0)):
        pepper.draw(c, st, 90 + 132 * i, 110, 0.36, red=r, phase=t + i)
    pepper.draw(c, st, x, y, k, red=0.6, phase=t, inside=inside)
    tx, ty = pepper.to_world(x, y, k, 0.0, *pepper.INSIDE)
    _pointer(c, (tx, ty), (400, 330))
    kit.lens(c, 400, 265, 92, lambda cc: (_water(cc), tilly.draw_young(cc, st, 410, 265, 1.25, phase=t)))


def _pointer(c, a, b):
    c.move_to(*a)
    c.line_to(*b)
    c.set_source_rgba(*hexc("#1e2a3a")[:3], 0.7)
    c.set_line_width(3)
    c.stroke()


def cell_tilly(c, st, t):
    pts = _smooth([(120, 130), (126, 230), (90, 340), (130, 450), (215, 440), (235, 330), (225, 200), (290, 120),
                   (360, 190), (345, 320), (360, 450), (440, 480), (480, 390), (470, 270), (500, 180)])
    tilly.draw(c, st, pts, 1.0, happy=0.6)


def cell_tilly_head(c, st, t):
    tilly.draw(c, st, _smooth([(280, 215), (286, 330), (262, 450), (290, 620), (330, 900), (200, 1200)]), 4.2, happy=0.6)


def cell_tilly_stages(c, st, t):
    tilly.draw_egg(c, st, 110, 190, 2.4)
    tilly.draw_egg(c, st, 280, 190, 2.4, crack=0.8)
    tilly.draw_larva(c, st, 450, 190, 1.9, phase=t)
    tilly.draw_young(c, st, 310, 400, 2.5, phase=t)


def cell_lychee(c, st, t):
    lychee.draw(c, st, 240, 535, 0.72, phase=t)


def cell_lychee_feed(c, st, t):
    lychee.draw(c, st, 230, 535, 0.80, phase=t, feed=1.0, mouth=0.35)
    _water(c, 440)


def cell_lychee_mid(c, st, t):
    lychee.draw(c, st, 90, 530, 0.5, phase=t, feed=0.5, step=0.8)
    lychee.draw(c, st, 420, 530, 0.5, phase=t, tuck=1.0, blink=True, pink=0.15)


def cell_lychee_xray(c, st, t):
    x, y, k = 250, 890, 1.35
    # about 6 cm of worm in a 130 cm bird
    worm = [(16, -372), (14, -362), (11, -352), (8, -343)]
    lychee.draw(c, st, x, y, k, phase=t, feed=1.0,
                belly=lambda cc: tilly.draw(cc, st, worm, lychee.TILLY_SIZE))
    tx, ty = lychee.to_world(x, y, k, 17, -368)
    _pointer(c, (tx, ty), (400, 250))
    curl = _smooth([(400, 130), (404, 185), (385, 235), (350, 290), (420, 400), (520, 420)])
    kit.lens(c, 400, 170, 100, lambda cc: (cc.set_source_rgba(*hexc("#f6c3b8")), cc.paint(),
                                           tilly.draw(cc, st, curl, 1.35, happy=0.6)))


def _smooth(pts):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 4, 4)
    cc = cairo.Context(surf)
    smooth_path(cc, pts)
    return [p for _, p in cc.copy_path_flat() if p]


def cell_basil_top(c, st, t):
    basil.draw_top(c, st, 280, 250, 1.28, phase=t)


def cell_basil(c, st, t):
    basil.draw(c, st, 300, 270, 1.1, phase=t)
    basil.draw(c, st, 335, 470, 0.95, phase=t, leap=1.0)


def cell_basil_normal(c, st, t):
    basil.draw(c, st, 290, 270, 1.1, phase=t, extra=0.0)
    basil.draw_top(c, st, 150, 420, 0.55, phase=t, extra=0.0)
    basil.draw_top(c, st, 400, 400, 0.55, phase=t, kick=1.0)


def cell_basil_tadpole(c, st, t):
    _water(c)
    basil.draw_tadpole(c, st, 330, 170, 1.15, phase=t, legs=0.28)
    basil.draw_tadpole(c, st, 330, 410, 1.15, phase=t + 0.8, legs=1.0, extra=1.0, green=0.6)


def cell_fig(c, st, t):
    _water(c)
    fig.draw(c, st, 280, 200, 2.05, phase=t)


def cell_fig_stages(c, st, t):
    fig.draw_cyst(c, st, 160, 310, 108, t)
    fig.draw(c, st, 410, 310, 2.7, phase=t, tail=0.0, grown=1.0)


def cell_fig_snail(c, st, t):
    for k in range(3):
        fig.draw_egg(c, st, 200 + 80 * k, 130 - 14 * (k % 2), 2.4, ang=0.4 * k)
    fig.draw_snail(c, st, 260, 480, 1.9, phase=t)


def cell_fig_in_basil(c, st, t):
    _water(c)
    x, y, k = 330, 420, 1.3
    bx, by = basil.BUD

    def inside(cc):
        for i, (dx, dy) in enumerate(((2, -10), (14, -2), (-9, -3), (8, 6), (24, -12))):
            fig.draw_cyst(cc, st, bx + dx, by + dy, 1.6, t + i, face=False)
    basil.draw_tadpole(c, st, x, y, k, phase=t, legs=0.35, inside=inside)
    _pointer(c, basil.to_world(x, y, k, 0, bx + 2, by - 10), (330, 270))

    def glass(cc):
        cc.set_source_rgba(*hexc("#e6cfae"))
        cc.paint()
        fig.draw_cyst(cc, st, 275, 250, 50, t + 1, face=False)
        fig.draw_cyst(cc, st, 452, 244, 50, t + 2, face=False)
        fig.draw_cyst(cc, st, 360, 190, 62, t)
    kit.lens(c, 360, 190, 105, glass)


def cell_hazel(c, st, t):
    hazel.draw(c, st, 230, 540, 0.74, phase=t)


def cell_hazel_hunt(c, st, t):
    hazel.draw(c, st, 130, 535, 0.5, phase=t, coil=1.0)
    hazel.draw(c, st, 370, 535, 0.5, phase=t, coil=1.0, strike=1.0, mouth=0.5)
    _water(c, 500)


def cell_hazel_catch(c, st, t):
    hazel.draw(c, st, 160, 780, 1.2, phase=t, coil=1.0, mouth=0.5,
               hold=lambda cc: basil.draw(cc, st, 0, 4, basil.IN_HAZEL, phase=t, ang=0.5, leap=0.4))


def cell_hazel_xray(c, st, t):
    x, y, k = 280, 850, 1.25
    sx, sy = hazel.STOMACH

    def inside(cc):
        ellipse(cc, sx, sy, 1.6, 1.0)
        cc.set_source_rgba(*fig.SKIN.line)
        cc.fill()
    hazel.draw(c, st, x, y, k, phase=t, belly=inside)
    _pointer(c, hazel.to_world(x, y, k, sx, sy), (190, 270))

    def glass(cc):
        cc.set_source_rgba(*hexc("#fbdcc9"))
        cc.paint()
        fig.draw(cc, st, 170, 185, 1.35, phase=t, tail=0.0, grown=1.0)
    kit.lens(c, 170, 180, 100, glass)


# ---------------------------------------------------------------- episodes 012-016
def cell_maple(c, st, t):
    maple.draw(c, st, 250, 500, 0.72, winter=0.0, tail=t, blink=False)


def cell_maple_winter(c, st, t):
    maple.draw(c, st, 250, 500, 0.72, winter=1.0, graze=1.0, tail=t)


def cell_truffle(c, st, t):
    truffle.draw(c, st, 300, 250, 1.2, phase=t)
    truffle.draw_larva(c, st, 170, 450, 0.8, grown=0.0, phase=t)
    truffle.draw_larva(c, st, 400, 450, 0.9, grown=1.0, phase=t)


def cell_nacho(c, st, t):
    nacho.draw(c, st, 320, 260, 1.5, phase=t * 4, swim=0.6)
    nacho.draw_chip(c, st, 150, 450, 1.1, -0.2)
    nacho.draw_whiff(c, 400, 520, t, 1.0, h=140)


def cell_waffle(c, st, t):
    waffle.draw(c, st, 220, 300, 1.2, phase=t * 4, walk=0.5, egg=1.0)
    waffle.draw_egg(c, st, 440, 240, 1.1)
    waffle.draw(c, st, 440, 410, 0.7, phase=t * 4, walk=0.5, kind="young")


def cell_olive(c, st, t):
    for part in ("far", "trunk", "near"):
        if part == "trunk":
            c.set_source_rgba(*hexc("#9a7a58"))
            c.rectangle(310 + olive.TRUNK_X - 48, 0, 96, CELL_H)
            c.fill()
        else:
            olive.draw(c, st, 310, 320, 1.0, part=part, green=0.8, sway=t)


def cell_dusty(c, st, t):
    dusty.draw(c, st, 160, 260, 1.1, phase=t)
    dusty.draw(c, st, 390, 220, 1.0, open_=1.0, phase=t)
    dusty.draw_pellet(c, st, 170, 480, 1.5, seed=3)
    dusty.draw_caterpillar(c, st, 380, 470, 1.1, phase=t * 3)


def cell_muffin(c, st, t):
    muffin.draw(c, st, 250, 490, 1.15, tail=t)


def cell_muffin_xray(c, st, t):
    c.save()
    c.translate(300, 490)
    c.scale(-1, 1)
    muffin.draw(c, st, 0, 0, 1.15, belly=lambda cc: muffin.draw_stomach(cc, st, t, size=0.0, glow=1.0), belly_alpha=1.0)
    c.restore()


def cell_clover_rumen(c, st, t):
    c.save()
    c.translate(320, 490)
    c.scale(-1, 1)
    clover.draw(c, st, 0, 0, 0.62, xray=lambda cc: clover.draw_rumen(cc, st, t, glow=1.0), xray_alpha=1.0)
    c.restore()


def cell_pesto(c, st, t):
    pesto.draw_fibre(c, st, [(20, 440), (280, 400), (540, 340)], 110, seed=8)
    pesto.draw(c, st, 190, 330, 1.2, friends=2, phase=t, ang=-0.15)


def cell_mochi_scratch(c, st, t):
    mochi.draw_sit(c, st, 270, 500, 0.75, scratch=1.0, rake=math.sin(t * 27), eyes=0.4)


def cell_biscuit_paws(c, st, t):
    biscuit.draw_pads(c, st, 170, 330, 0.42)
    biscuit.draw_step(c, st, 410, 500, 0.62)


def cell_person(c, st, t):
    person.draw_body(c, st, 270, 250, 0.85)
    person.draw_head(c, st, 270, 250, 0.85, t)
    person.draw_hand(c, st, 450, 330, (520, 600), 0.6)


CELLS = {
    "maple": [("Maple, summer", cell_maple), ("Maple, winter, grazing", cell_maple_winter)],
    "truffle": [("Truffle: fly, newborn, full-grown young", cell_truffle)],
    "nacho": [("Nacho", cell_nacho)],
    "waffle": [("Waffle, her egg, a young one", cell_waffle)],
    "olive": [("Olive", cell_olive)],
    "dusty": [("Dusty: resting, open, dung, caterpillar", cell_dusty)],
    "muffin": [("Muffin", cell_muffin), ("Muffin x-ray: four chambers, newborn", cell_muffin_xray)],
    "pesto": [("Pesto and her chain on grass fibre", cell_pesto), ("Clover x-ray: the rumen", cell_clover_rumen)],
    "person": [("The vet (nobody in particular)", cell_person)],
    "basil": [("Basil: six legs, seen from above", cell_basil_top), ("Sitting · jumping", cell_basil),
              ("Normal legs · swimming with six", cell_basil_normal),
              ("Tadpole: back legs start · then four", cell_basil_tadpole)],
    "fig": [("Fig, the swimmer", cell_fig), ("Resting in her coat · grown up", cell_fig_stages),
            ("Her eggs · the pond snail (no name)", cell_fig_snail),
            ("Beside Basil's leg (size is a guess)", cell_fig_in_basil)],
    "hazel": [("Hazel", cell_hazel), ("Waiting · striking", cell_hazel_hunt), ("The catch, at true size", cell_hazel_catch),
              ("Fig is a speck inside her", cell_hazel_xray)],
    "pepper": [("Pepper: see-through, then red", cell_pepper), ("Turning red · Tilly at her true size", cell_pepper_tilly)],
    "tilly": [("Tilly grown up: a long flat ribbon", cell_tilly), ("Her head, close up", cell_tilly_head),
              ("Egg · hatching · just hatched · resting", cell_tilly_stages)],
    "lychee": [("Lychee", cell_lychee), ("Lychee eating, head upside down", cell_lychee_feed),
               ("Walking · one-leg nap, pale", cell_lychee_mid), ("Tilly at true size in his gut", cell_lychee_xray)],
    "mochi": [("Mochi", cell_mochi), ("Mochi (napping)", cell_mochi_sleep), ("Mochi scratching", cell_mochi_scratch)],
    "pip": [("Pip", cell_pip), ("Pip (larva)", cell_pip_larva)],
    "peanut": [("Peanut", cell_peanut), ("Peanut clamped on a grass tip", cell_peanut_clamp),
               ("Peanut x-ray: Willow + her sisters", cell_peanut_xray)],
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
                ("Biscuit x-ray: lungs, heart, Dilly", cell_biscuit_xray),
                ("Biscuit's paw: pads · stepping", cell_biscuit_paws)],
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
    "button": [("Button", cell_button), ("Slime balls come out of her side", cell_button_slime)],
    "clover": [("Clover", cell_clover), ("Clover grazing", cell_clover_graze),
               ("Clover close up, tongue out", cell_clover_head),
               ("Clover x-ray: liver, bile ducts, flukes", cell_clover_xray)],
    "willow": [("Willow: young (in the ant) · adult", cell_willow),
               ("Slime ball, swimmers, cysts, eggs", cell_willow_stages)],
    "crumb": [("Crumb", cell_crumb), ("Crumb walking · sniffing the ground", cell_crumb_walk),
              ("Crumb x-ray: cysts in her brain", cell_crumb_xray)],
    "cashew": [("Cashew · making copies", cell_cashew),
               ("Cyst (brain) · oocyst ready · fresh", cell_cashew_stages)],
    "teddy": [("Teddy", cell_teddy), ("Teddy walking (slow, rolling)", cell_teddy_walk),
              ("Drying up: curling into a tun", cell_teddy_tun),
              ("Eggs in her shed skin", cell_teddy_eggs)],
}

# e036 on: each character's cells live in characters/cells/<name>.py
from characters.cells import (bagel as _ca, buffalo as _cb, chili as _cc, clementine as _cl, elephant as _ce, nugget as _cn,  # noqa: E402
                              whiskey as _cw, ziti as _cz)

for _m, _k in ((_cc, "CELLS_CHILI"), (_cn, "CELLS_NUGGET"), (_ce, "CELLS_ELEPHANT"), (_cb, "CELLS_BUFFALO"), (_cw, "CELLS_WHISKEY"),
               (_cl, "CELLS_CLEMENTINE"), (_cz, "CELLS_ZITI"),
               (_ca, "CELLS_BAGEL"), (_ca, "CELLS_PUFF"), (_ca, "CELLS_TATER")):
    CELLS.update(getattr(_m, _k))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out", nargs="?", default="model_sheet.png")
    ap.add_argument("--only", default="")
    ap.add_argument("--t", type=float, default=1.0)
    a = ap.parse_args()
    keys = [k for k in CELLS if not a.only or k in a.only.split(",")]
    cells = [cell for k in keys for cell in CELLS[k]]
    for i in range(0, len(cells), PAGE):        # cairo images stop at 32767 px, so a long cast runs over several files
        root, ext = os.path.splitext(a.out)
        sheet(cells[i:i + PAGE], a.out if i == 0 else f"{root}_{i // PAGE + 1}{ext}", a.t)


def sheet(cells, out, t):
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
            fn(c, st, t)
            if n == "illustrated":
                c.set_operator(cairo.OPERATOR_MULTIPLY)
                c.set_source_surface(styles._paper(), 0, 0)
                c.paint()
                c.set_operator(cairo.OPERATOR_OVER)
            set_font(c, 30, bold=True)
            text_center(c, label, CELL_W / 2, 44, 30, hexc("#3a2a1a"), bold=True)
            c.restore()
    surf.write_to_png(out)
    print("wrote", os.path.abspath(out))


if __name__ == "__main__":
    main()
