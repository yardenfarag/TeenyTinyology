"""NACHO — a bacterium from between a dog's toes. A short plump tortilla-gold rod with round ends and rosy cheeks, one fine
tail at the back that spins to push it along. Warm, easy-going, loves a damp corner, smells of snacks.

draw(c, st, x, y, s, ...) — side view, head end toward +x, (x, y) = middle. Body about 190 x 92 at s = 1.
      ang, phase (tail spin, wobble), swim (0..1), blink, happy, look, munch (0..1), divide (0..1 pinches in the middle),
      tail (bool), alpha, pal, face
draw_whiff(c, x, y, t, a, ...) — a curling ribbon of smell. CORN — little chip-shaped motes in the smell.
"""
import math

import cairo

from engine.core import TAU, Palette, ellipse, hexc, lerp, rng

NAME = "Nacho"
SPECIES = "bacterium"
SKIN = Palette("#efb44a", "#ffe09a", "#bf7f1e", "#5e3a0c")
W2, H2 = 95, 46


def _rod(cc, divide=0.0):
    p = 24 * divide
    r = H2
    x = W2 - r + 22 * divide
    cc.move_to(-x, -r)
    cc.curve_to(-x * 0.4, -r, -20, -r + p, 0, -r + p)
    cc.curve_to(20, -r + p, x * 0.4, -r, x, -r)
    cc.arc(x, 0, r, -math.pi / 2, math.pi / 2)
    cc.curve_to(x * 0.4, r, 20, r - p, 0, r - p)
    cc.curve_to(-20, r - p, -x * 0.4, r, -x, r)
    cc.arc(-x, 0, r, math.pi / 2, 3 * math.pi / 2)
    cc.close_path()


def draw(c, st, x, y, s=1.0, ang=0.0, phase=0.0, swim=0.4, blink=False, happy=0.7, look=(0.0, 0.0), munch=0.0, divide=0.0,
         tail=True, alpha=1.0, pal=SKIN, face=True, seed=2200):
    c.save()
    c.translate(x, y)
    c.rotate(ang + 0.03 * swim * math.sin(phase * 6))
    c.scale(s, s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    if tail:
        amp = 6 + 12 * swim
        for col, w in ((pal.line, 7.5), (pal.base, 3.6)):
            c.move_to(-W2 + 6 - 22 * divide, 0)
            for i in range(1, 30):
                u = i / 29
                c.line_to(-W2 - 22 * divide - 120 * u, amp * min(1, u * 2.5) * math.sin(u * 10 - phase * 12))
            c.set_source_rgba(*col[:3], 1)
            c.set_line_width(w)
            c.stroke()

    def path(cc):
        _rod(cc, divide)
    path(c)
    c.set_source_rgba(*pal.base)
    c.fill()
    st.part(c, path, pal, 0, -4, 90, seed=seed)
    c.save()
    path(c)
    c.clip()
    r = rng(seed)
    for _ in range(16):                                      # toasted freckles
        ellipse(c, r.uniform(-90, 60), r.uniform(-36, 36), r.uniform(2.5, 5.5), r.uniform(2, 4), r.uniform(0, 3))
        c.set_source_rgba(*pal.dark[:3], 0.5)
        c.fill()
    ellipse(c, -18, -29, 52, 7, -0.03)
    c.set_source_rgba(1, 1, 1, 0.42)
    c.fill()
    c.restore()
    if face:
        fx = 44 + 18 * divide
        for dx in (-19, 19):
            st.eye(c, fx + dx, -9, 10.5, 0.1 if blink else 1.0, look)
        st.blush(c, fx - 32, 9, 9, 0.5)
        st.blush(c, fx + 31, 9, 8, 0.5)
        if munch > 0.05:
            ellipse(c, fx, 13, 9, 3 + 9 * munch)
            c.set_source_rgba(*hexc("#7a2f2a"))
            c.fill()
            ellipse(c, fx, 15 + 5 * munch, 5.5, 1 + 3.5 * munch)
            c.set_source_rgba(*hexc("#e98a8a"))
            c.fill()
        else:
            st.smile(c, fx, 8, 20, k=happy)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def draw_whiff(c, x, y, t, a=1.0, h=260, w=26, col="#f0b84a", off=0.0, width=13):
    """A soft curl of smell rising from (x, y)."""
    if a <= 0:
        return
    n = 44
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    pts = []
    for i in range(n + 1):
        u = i / n
        pts.append((x + w * (0.3 + u) * math.sin(u * 7 - t * 2.1 + off), y - h * u))
    for i in range(n):
        u = i / n
        al = a * 0.55 * math.sin(math.pi * min(1, u * 1.02)) ** 0.8
        c.move_to(*pts[i])
        c.line_to(*pts[i + 1])
        c.set_source_rgba(*hexc(col)[:3], al)
        c.set_line_width(width * lerp(0.5, 1.25, math.sin(math.pi * u)))
        c.stroke()


def draw_chip(c, st, x, y, s=1.0, ang=0.0, alpha=1.0):
    """A little three-cornered corn chip."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)

    def path(cc):
        cc.move_to(0, -34)
        cc.curve_to(10, -30, 34, 14, 34, 22)
        cc.curve_to(30, 30, -30, 30, -34, 22)
        cc.curve_to(-34, 14, -10, -30, 0, -34)
        cc.close_path()
    path(c)
    c.set_source_rgba(*SKIN.base[:3], alpha)
    c.fill()
    st.part(c, path, SKIN, 0, 0, 34, seed=2250, alpha=alpha)
    r = rng(3)
    for _ in range(9):
        c.arc(r.uniform(-18, 18), r.uniform(-10, 22), r.uniform(1.5, 3), 0, TAU)
        c.set_source_rgba(*SKIN.dark[:3], 0.7 * alpha)
        c.fill()
    c.restore()
