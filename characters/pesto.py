"""PESTO — the grass-eating bacterium (Ruminococcus flavefaciens). A round, plump, pesto-yellow ball, a little flattened
where she touches her neighbour, a tiny tuft of fine green threads on her coat (the tools she cuts fibre with). She has no
tail and cannot swim: she drifts, sticks and divides, and her daughters stay beside her in a chain. Cheerful, clingy,
always hungry.

draw(c, st, x, y, s, ...) — (x, y) = middle, radius R at s = 1.
      ang, blink, happy, look, munch (0..1 mouth open), squash (-..+), phase (threads waving), friends (int: how many plain
      daughter cells trail off to the right), divide (0..1: pinching into two faces-less halves), alpha, face (bool)
draw_rod(c, st, x, y, s, ang, col, ...) — other rumen bacteria, for crowds.
draw_fibre(c, st, pts, w, eaten, seed) — a strand of grass fibre: bundled, ridged, pale green; eaten 0..1 nibbles the edge.
draw_sugar(c, x, y, s) — a small six-sided glint. draw_acid(c, x, y, s) — a small amber drop.
"""
import math

import cairo

from engine.core import TAU, Palette, ellipse, hexc, lerp, mix, rng, smooth_path

NAME = "Pesto"
SPECIES = "bacterium"
SKIN = Palette("#e3c94a", "#fbeea0", "#b39320", "#5f4d10")
THREAD = hexc("#6f8f34")
FIBRE = Palette("#a9c06a", "#d6e2a4", "#789244", "#44551f")
R = 60


def _cell(c, st, x, y, r, phase, seed, sq=0.0, alpha=1.0):
    n = 26
    for i in range(n):                                       # the fine threads on her coat
        a = i * TAU / n + 0.05 * math.sin(phase * 2 + i)
        wob = 0.14 * math.sin(phase * 3 + i * 1.7)
        x0, y0 = x + math.cos(a) * r * 0.94, y + math.sin(a) * r * 0.94
        x1, y1 = x + math.cos(a + wob) * r * 1.2, y + math.sin(a + wob) * r * 1.2
        st.line(c, [(x0, y0), (x1, y1)], r * 0.055, THREAD, 0.85 * alpha)
        c.arc(x1, y1, r * 0.045, 0, TAU)
        c.set_source_rgba(*THREAD[:3], 0.95 * alpha)
        c.fill()

    def body(cc):
        ellipse(cc, x, y, r * (1 + 0.10 * sq), r * (1 - 0.10 * sq))
    body(c)
    c.set_source_rgba(*SKIN.base[:3], alpha)
    c.fill()
    st.part(c, body, SKIN, x, y - 4, r, seed=seed, alpha=alpha)
    c.save()
    body(c)
    c.clip()
    rr = rng(seed)
    for _ in range(9):                                       # grainy inside
        ellipse(c, x + rr.uniform(-r, r) * 0.7, y + rr.uniform(-r, r) * 0.7, r * 0.07, r * 0.06)
        c.set_source_rgba(*SKIN.dark[:3], 0.35 * alpha)
        c.fill()
    ellipse(c, x - r * 0.34, y - r * 0.55, r * 0.34, r * 0.14, -0.4)
    c.set_source_rgba(1, 1, 1, 0.5 * alpha)
    c.fill()
    c.restore()


def draw(c, st, x, y, s=1.0, ang=0.0, blink=False, happy=0.7, look=(0.0, 0.0), munch=0.0, squash=0.0, phase=0.0, friends=0,
         divide=0.0, alpha=1.0, face=True, side=1):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    for k in range(friends, 0, -1):                          # daughters in a chain, each a touch smaller
        dy = 12 * math.sin(phase * 1.4 + k * 0.9)
        _cell(c, st, side * k * R * 1.72, dy, R * 0.92, phase + k, 2100 + k, 0.0, alpha)
    if divide > 0:
        _cell(c, st, side * R * 1.72 * divide, 0, R * lerp(0.75, 0.92, divide), phase + 2, 2101, 0.0, alpha)
    _cell(c, st, 0, 0, R, phase, 2100, squash, alpha)
    if face:
        for m in (-1, 1):
            st.eye(c, m * 21, -10, 10.5, 0.1 if blink else 1.0, look)
            st.blush(c, m * 35, 10, 9, 0.5 * alpha)
        if munch > 0.05:
            c.move_to(-14, 8)                                # an open smile: corners up, so eating never looks like worry
            c.curve_to(-6, 12, 6, 12, 14, 8)
            c.curve_to(12, 18 + 16 * munch, -12, 18 + 16 * munch, -14, 8)
            c.close_path()
            c.set_source_rgba(*hexc("#7a2f2a")[:3], alpha)
            c.fill()
            ellipse(c, 0, 15 + 8 * munch, 5.5, 1 + 3 * munch)
            c.set_source_rgba(*hexc("#e98a8a")[:3], alpha)
            c.fill()
        else:
            st.smile(c, 0, 9, 22, k=happy)
    c.restore()


def draw_rod(c, st, x, y, s=1.0, ang=0.0, col="#b98fb0", seed=0, alpha=1.0, round_=False):
    pal = Palette(col)
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)

    def path(cc):
        if round_:
            ellipse(cc, 0, 0, 22, 21)
        else:
            cc.new_sub_path()
            cc.arc(26, 0, 17, -math.pi / 2, math.pi / 2)
            cc.arc(-26, 0, 17, math.pi / 2, 3 * math.pi / 2)
            cc.close_path()
    path(c)
    c.set_source_rgba(*pal.base[:3], alpha)
    c.fill()
    st.part(c, path, pal, 0, 0, 34, seed=seed, alpha=alpha)
    c.restore()


def draw_fibre(c, st, pts, w=60, eaten=0.0, seed=0, alpha=1.0, pal=FIBRE, bites=None):
    """pts: the centre line. bites = [(u 0..1, side -1|1, size 0..1), ...]: round nibbles out of the edge."""
    c.save()
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    for ww, col in ((w + 7, pal.line), (w, pal.base)):
        smooth_path(c, pts)
        c.set_source_rgba(*col)
        c.set_line_width(ww)
        c.stroke()
    smooth_path(c, pts)
    flat = [p for k, p in c.copy_path_flat() if p]
    c.new_path()
    r = rng(seed)
    for k in range(7):                                       # strands bundled along it
        off = (k - 3) / 3.4 * w * 0.5
        q = []
        for i, (px, py) in enumerate(flat):
            a, b = flat[max(0, i - 1)], flat[min(len(flat) - 1, i + 1)]
            d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
            o = off + 1.6 * math.sin(i * 0.8 + k * 2)
            q.append((px - (b[1] - a[1]) / d * o, py + (b[0] - a[0]) / d * o))
        c.move_to(*q[0])
        for p in q[1:]:
            c.line_to(*p)
        c.set_source_rgba(*(pal.light if k % 2 else pal.dark)[:3], 0.55)
        c.set_line_width(w * r.uniform(0.04, 0.08))
        c.stroke()
    if bites:
        n = len(flat) - 1
        c.set_operator(cairo.OPERATOR_DEST_OUT)
        for u, side, size in bites:
            if size <= 0:
                continue
            i = min(n - 1, int(u * n))
            a, b = flat[i], flat[i + 1]
            d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
            cx, cy = a[0] - (b[1] - a[1]) / d * side * w * 0.60, a[1] + (b[0] - a[0]) / d * side * w * 0.60
            c.arc(cx, cy, w * 0.46 * size, 0, TAU)
            c.set_source_rgba(0, 0, 0, 1)
            c.fill()
        c.set_operator(cairo.OPERATOR_OVER)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def draw_sugar(c, x, y, s=1.0, ang=0.0, alpha=1.0):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    for k in range(6):
        a = k * TAU / 6
        (c.move_to if k == 0 else c.line_to)(13 * math.cos(a), 13 * math.sin(a))
    c.close_path()
    c.set_source_rgba(1, 1, 1, 0.96 * alpha)
    c.fill_preserve()
    c.set_source_rgba(*hexc("#7f8f9c")[:3], alpha)
    c.set_line_width(3)
    c.stroke()
    c.move_to(-5, -4)
    c.line_to(1, -8)
    c.set_source_rgba(*hexc("#b9c9d4")[:3], alpha)
    c.set_line_width(2.4)
    c.stroke()
    c.restore()


def draw_acid(c, x, y, s=1.0, alpha=1.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.move_to(0, -17)
    c.curve_to(5, -7, 12, 0, 12, 7)
    c.arc(0, 7, 12, 0, math.pi)
    c.curve_to(-12, 0, -5, -7, 0, -17)
    c.close_path()
    c.set_source_rgba(*hexc("#f2a03c")[:3], 0.95 * alpha)
    c.fill_preserve()
    c.set_source_rgba(*hexc("#8a4d10")[:3], alpha)
    c.set_line_width(2.6)
    c.stroke()
    ellipse(c, -4, 5, 2.6, 4.4, 0.3)
    c.set_source_rgba(1, 1, 1, 0.7 * alpha)
    c.fill()
    c.restore()
