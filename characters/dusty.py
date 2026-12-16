"""DUSTY — the sloth moth (Cryptoses choloepi, female). A slim little straw-brown moth, about 2 cm across the open wings:
long narrow forewings with pale and brown streaks fanning toward the tip and a darker front edge, plain grey-brown hind
wings, a fluffy ochre head and collar, long fine feelers, big dark eyes. At rest the wings lie folded flat along her back,
so she looks like a splinter of straw among the hairs. Light on her feet, a little shy, very punctual.

draw(c, st, x, y, s, ...) — from above, head toward -y (up), (x, y) = middle of the body.
      open (0 wings folded along the back .. 1 spread), beat (wing-beat phase; only used when open > 0), ang, phase (feelers,
      legs), walk (0..1), blink, happy, look, alpha, legs (bool)
draw_caterpillar(c, st, x, y, s, ang, phase, bend) — plain pale young one with a brown head (its colours are our guess).
draw_egg(c, x, y, s) · draw_pellet(c, st, x, y, s, ang, seed) — one sloth pellet.
WING_LEN — folded length at s = 1.
"""
import math

import cairo

from engine.core import TAU, Palette, ellipse, hexc, lerp, mix, rng, smooth_path

NAME = "Dusty"
SPECIES = "sloth moth"
WING = Palette("#d9bd8c", "#f2e0bb", "#ab8752", "#5a4226")
HIND = Palette("#b0a08a", "#cfc2ae", "#87765f", "#54473a")
BODY = Palette("#c9974f", "#eac58a", "#95682c", "#503614")
PALE = Palette("#f0e2c2", "#fdf6e2", "#cdb88c", "#75603c")
DUNG = Palette("#754a28", "#a06f42", "#4a2d15", "#2a190b")
WING_LEN = 190


def _fore(cc):
    """The right forewing lying along +y from its hinge, the front edge on the +x side."""
    cc.move_to(0, 0)
    cc.curve_to(22, -4, 46, 14, 54, 60)
    cc.curve_to(60, 104, 56, 140, 46, 168)
    cc.curve_to(34, 180, 12, 172, 2, 150)
    cc.curve_to(-8, 110, -8, 50, 0, 0)
    cc.close_path()


def _hind(cc):
    cc.move_to(0, 4)
    cc.curve_to(24, 10, 52, 40, 58, 82)
    cc.curve_to(58, 116, 36, 132, 12, 124)
    cc.curve_to(-6, 110, -10, 50, 0, 4)
    cc.close_path()


def _wing(c, st, m, open_, beat, hind):
    flap = math.cos(beat) if open_ > 0 else 1.0
    squeeze = lerp(1.0, 0.42 + 0.58 * abs(flap), open_)     # seen from above, a raised wing looks narrower
    c.save()
    c.translate(m * 13, -38 if not hind else -24)
    c.scale(m * 1.0, 1.0)
    c.rotate(-(lerp(-0.07, 1.36 if not hind else 0.80, open_)))
    if open_ < 0.5:                                          # folded: a slim sliver, one wing over the other
        c.scale(squeeze * lerp(0.66, 0.94, open_ * 2), 1.04)
    else:
        c.scale(0.94, lerp(0.8, 1.0, abs(flap)))
    path, pal = (_hind, HIND) if hind else (_fore, WING)
    path(c)
    c.set_source_rgba(*pal.base)
    c.fill()
    st.part(c, path, pal, 26, 84, 70, seed=1980 + hind)
    c.save()
    path(c)
    c.clip()
    if hind:
        for k in range(5):
            st.line(c, [(2, 10), (8 + k * 12, 124)], 1.6, pal.line, 0.35)
    else:
        g = cairo.LinearGradient(10, 0, 60, 0)               # darker front edge
        g.add_color_stop_rgba(0.45, *WING.dark[:3], 0)
        g.add_color_stop_rgba(1, *hexc("#7a5a34")[:3], 0.75)
        c.set_source(g)
        c.paint()
        for k in range(8):                                   # streaks fanning to the tip
            x1 = -4 + k * 8.4
            c.move_to(2 + k * 1.4, 12)
            c.curve_to(4 + k * 3.2, 60, x1, 110, x1 + 2, 180)
            c.set_source_rgba(*(hexc("#8a6436") if k % 2 else hexc("#fbeecb"))[:3], 0.62)
            c.set_line_width(3.6 if k % 2 else 4.6)
            c.stroke()
        r = rng(7)
        for _ in range(26):
            ellipse(c, r.uniform(0, 56), r.uniform(20, 170), 1.7, 3)
            c.set_source_rgba(*hexc("#5a4226")[:3], 0.55)
            c.fill()
    c.restore()
    if not hind:                                             # a fringe of fine scales at the tip
        for k in range(11):
            u = k / 10
            px, py = lerp(50, 4, u), 164 + 12 * math.sin(math.pi * u)
            st.line(c, [(px, py), (px + 1 - 3 * u, py + 11)], 2.2, PALE.dark, 0.8)
    c.restore()


def draw(c, st, x, y, s=1.0, open_=0.0, beat=0.0, ang=0.0, phase=0.0, walk=0.0, blink=False, happy=0.6, look=(0.0, 0.0),
         alpha=1.0, legs=True):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    if legs:
        for m in (-1, 1):
            for i, (bx, by, fx, fy) in enumerate(((14, -50, 44, -92), (16, -34, 58, -34), (14, -18, 50, 26))):
                d = 9 * walk * math.sin(phase * 8 + i * 2.1 + (0 if m > 0 else math.pi))
                st.line(c, [(m * bx, by), (m * lerp(bx, fx, 0.6), by + (fy - by) * 0.3 - 5), (m * fx, fy + d)], 4.2, BODY.dark)
    for m in (-1, 1):
        _wing(c, st, m, open_, beat, 1)

    def abdomen(cc):
        smooth_path(cc, [(-13, -28), (13, -28), (17, 20), (12, 74), (0, 92), (-12, 74), (-17, 20)], closed=True)
    abdomen(c)
    c.set_source_rgba(*BODY.base)
    c.fill()
    st.part(c, abdomen, BODY, 0, 20, 60, seed=1984)
    for k in range(5):
        yy = -6 + k * 17
        st.line(c, [(-14, yy), (0, yy + 5), (14, yy)], 2.2, BODY.line, 0.45)
    for m in (-1, 1):
        _wing(c, st, m, open_, beat + 0.5, 0)
    # fluffy collar and head
    r = rng(12)
    st.ellipse(c, 0, -40, 25, 23, 0, BODY, seed=1985)
    for _ in range(110):
        a, d = r.uniform(0, TAU), math.sqrt(r.random())
        px, py = math.cos(a) * 23 * d, -40 + math.sin(a) * 21 * d
        st.line(c, [(px, py), (px * 1.12, py + 9)], 2.2, mix(BODY.light, BODY.dark, r.random()), 0.85)
    for m in (-1, 1):                                        # feelers
        w = 5 * math.sin(phase * 2.3 + m)
        smooth_path(c, [(m * 9, -84), (m * 24, -116 + w * 0.4), (m * 46, -146 + w), (m * 74, -164 + 1.6 * w)])
        c.set_source_rgba(*BODY.line)
        c.set_line_width(2.8)
        c.stroke()
        st.line(c, [(m * 5, -88), (m * 8, -104)], 6, BODY.base)                                  # mouth feelers
    st.ellipse(c, 0, -70, 24, 21, 0, PALE, seed=1986)
    for _ in range(60):
        a = r.uniform(0, TAU)
        px, py = math.cos(a) * 17, -70 + math.sin(a) * 14
        st.line(c, [(px, py), (px * 1.35, -70 + (py + 70) * 1.3 + 3)], 2.0, mix(PALE.light, PALE.dark, r.random()), 0.8)
    for m in (-1, 1):
        st.eye(c, m * 14, -75, 9.4, 0.1 if blink else 1.0, look)
        st.blush(c, m * 17, -61, 6, 0.45)
    st.smile(c, 0, -64, 11, k=happy)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def draw_caterpillar(c, st, x, y, s=1.0, ang=0.0, phase=0.0, bend=0.3, blink=False, alpha=1.0):
    """Head toward +x."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    n = 10
    P = Palette("#efe2c0", "#fff9e6", "#cfba88", "#7d683e")
    pts = [((i - n / 2) * 15 * (1 - 0.05 * math.sin(phase)), -bend * 14 * math.sin(phase + i * 0.7)) for i in range(n)]
    paths = [(lambda cc, p=p, i=i: ellipse(cc, p[0], p[1], 12.5, 14 - 4 * (i == 0))) for i, p in enumerate(pts)]
    for i, p in enumerate(pts[1:-1]):
        st.line(c, [(p[0], p[1] + 10), (p[0] + 2, p[1] + 18)], 4, P.dark)
    for p in paths:
        p(c)
        c.set_source_rgba(*P.base)
        c.fill()
    st.silhouette(c, paths, P, 0, 0, 40, seed=1990)
    for p in pts[1:]:
        c.move_to(p[0] - 7, p[1] - 12)
        c.curve_to(p[0] - 4, p[1] - 4, p[0] - 4, p[1] + 4, p[0] - 7, p[1] + 12)
        c.set_source_rgba(*P.line[:3], 0.35)
        c.set_line_width(1.8)
        c.stroke()
    hx, hy = pts[-1][0] + 14, pts[-1][1]
    st.ellipse(c, hx, hy, 15, 14, 0, BODY, seed=1991)
    st.eye(c, hx + 3, hy - 3, 6, 0.1 if blink else 1.0)
    st.smile(c, hx + 7, hy + 5, 8)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def draw_egg(c, x, y, s=1.0, alpha=1.0):
    ellipse(c, x, y, 7 * s, 5.2 * s, 0.2)
    c.set_source_rgba(*PALE.light[:3], alpha)
    c.fill_preserve()
    c.set_source_rgba(*PALE.line[:3], 0.8 * alpha)
    c.set_line_width(1.6 * s)
    c.stroke()


def draw_pellet(c, st, x, y, s=1.0, ang=0.0, seed=0, alpha=1.0):
    r = rng(seed)
    pts = []
    for k in range(10):
        a = k * TAU / 10
        pts.append((math.cos(a) * 34 * r.uniform(0.9, 1.08), math.sin(a) * 24 * r.uniform(0.88, 1.1)))
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)

    def path(cc):
        smooth_path(cc, pts, closed=True)
    path(c)
    c.set_source_rgba(*DUNG.base[:3], alpha)
    c.fill()
    st.part(c, path, DUNG, 0, -2, 34, seed=2000 + seed, alpha=alpha)
    c.save()
    path(c)
    c.clip()
    for _ in range(16):                                      # bits of chewed leaf
        px, py, a = r.uniform(-30, 30), r.uniform(-20, 20), r.uniform(0, 3)
        st.line(c, [(px, py), (px + 7 * math.cos(a), py + 7 * math.sin(a))], 2.2, r.choice((DUNG.light, hexc("#8d8a50"))), 0.7 * alpha)
    c.restore()
    c.restore()
