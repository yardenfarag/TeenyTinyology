"""Small drawings for episode 019: what is inside Walnut (muscles, heart, gut, liver), the food, the mended muscle."""
import math

import cairo

from characters import popcorn, walnut
from engine.core import TAU, Palette, back_out, clamp, ease, ellipse, hexc, lerp, rng, smooth_path

MUSCLE = Palette("#cf6a5e", "#efac9c", "#96403e", "#5c2326")
LIVER = Palette("#9a4a3c", "#c67a66", "#6f2f28", "#431a16")
GUT = Palette("#eab38e", "#f8d9bd", "#c4835f", "#7a4630")
HEART = Palette("#d94f4a", "#f39a8c", "#a52f30", "#611a1e")
NITRO = popcorn.NITRO


def _spindle(p, q, w, bow=0.0):
    """A muscle belly between two points: thin at both ends."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    d = math.hypot(dx, dy) or 1
    nx, ny = -dy / d, dx / d
    L, R = [], []
    for i in range(15):
        u = i / 14
        h = w * (math.sin(math.pi * clamp(0.04 + 0.92 * u)) ** 0.9)
        b = bow * math.sin(math.pi * u)
        x, y = lerp(p[0], q[0], u) + nx * b, lerp(p[1], q[1], u) + ny * b
        L.append((x + nx * h, y + ny * h))
        R.append((x - nx * h, y - ny * h))
    pts = L + R[::-1]

    def path(cc):
        cc.move_to(*pts[0])
        for a in pts[1:]:
            cc.line_to(*a)
        cc.close_path()
    return path, L, R


def muscle_spots(pose, fat):
    """(start, end, half width, bow) of the muscles that show from the side, in her own units."""
    b = walnut.Body(pose, fat)
    curl = pose["curl"]
    if curl > 0.6:
        return [(b.at(0.03, 0.10), b.at(0.26, 0.25), 22, 4), (b.at(0.26, 0.50), b.at(0.50, 0.50), 17, -8), (b.at(0.50, 0.50), b.at(0.74, 0.50), 17, -8), (b.at(0.74, 0.30), b.at(0.93, 0.10), 19, -5)]
    return [(b.at(0.07, 0.20), b.at(0.24, -0.75), 25, 5), (b.at(0.22, 0.52), b.at(0.46, 0.50), 15, 0), (b.at(0.45, 0.50), b.at(0.70, 0.50), 15, 0), (b.at(0.80, 0.25), b.at(0.76, -0.62), 18, -3)]


def muscles(c, pose, fat, glow=0.0, dots=0.0, mark=0.0, a=1.0, seed=3, size=1.0, was=0.0):
    """dots 0..1: how much of the new nitrogen has arrived in them; was 0..1: a dashed outline of their size in autumn."""
    r = rng(seed)
    for p, q, w, bow in muscle_spots(pose, fat):
        if was > 0:
            _spindle(p, q, w * 1.22, bow)[0](c)
            c.set_source_rgba(*MUSCLE.line[:3], 0.75 * was * a)
            c.set_line_width(2.4)
            c.set_dash([7, 5])
            c.stroke()
            c.set_dash([])
        w *= size
        path, L, R = _spindle(p, q, w, bow)
        if glow > 0:
            for k in (16, 9):
                path(c)
                c.set_source_rgba(1, 0.82, 0.42, 0.25 * glow * a)
                c.set_line_width(k)
                c.stroke()
        path(c)
        c.set_source_rgba(*MUSCLE.base[:3], a)
        c.fill_preserve()
        c.save()
        c.clip()
        for i in range(1, 6):                                # fibres run from end to end
            k = i / 6
            pts = [(lerp(l[0], m[0], k), lerp(l[1], m[1], k)) for l, m in zip(L, R)]
            smooth_path(c, pts)
            c.set_source_rgba(*(MUSCLE.light if i % 2 else MUSCLE.dark)[:3], 0.75 * a)
            c.set_line_width(2.6)
            c.stroke()
        c.restore()
        path(c)
        c.set_source_rgba(*MUSCLE.line[:3], 0.9 * a)
        c.set_line_width(2.8)
        c.stroke()
        n = 5
        for i in range(n):
            u, o = (i + 0.8) / (n + 0.6), r.uniform(-0.45, 0.45)
            k = clamp(dots * n * 1.0 - i + (0.0 if dots >= 1 else 0.0))
            if k > 0:
                j = int(u * 14)
                x, y = lerp(L[j][0], R[j][0], 0.5 + o * 0.6), lerp(L[j][1], R[j][1], 0.5 + o * 0.6)
                popcorn.draw_n(c, x, y, 0.40 * back_out(k), mark, a)


def heart(c, x, y, s, beat=0.0, a=1.0):
    """A small plump heart; beat 0..1 = squeezed."""
    c.save()
    c.translate(x, y)
    k = s * (1.0 + 0.22 * beat)
    c.scale(k, k)

    def path(cc):
        cc.move_to(0, 24)
        cc.curve_to(-34, 2, -30, -24, -12, -22)
        cc.curve_to(-4, -21, 0, -14, 0, -10)
        cc.curve_to(0, -14, 4, -21, 12, -22)
        cc.curve_to(30, -24, 34, 2, 0, 24)
        cc.close_path()
    path(c)
    g = cairo.RadialGradient(-8, -10, 2, 0, 0, 32)
    g.add_color_stop_rgba(0, *HEART.light[:3], a)
    g.add_color_stop_rgba(0.5, *HEART.base[:3], a)
    g.add_color_stop_rgba(1, *HEART.dark[:3], a)
    c.set_source(g)
    c.fill_preserve()
    c.set_source_rgba(*HEART.line[:3], a)
    c.set_line_width(2.8)
    c.stroke()
    c.restore()


def blob(c, pts, pal, a=1.0, glow=0.0):
    for k in ((18, 10) if glow > 0 else ()):
        smooth_path(c, pts, closed=True)
        c.set_source_rgba(1, 0.86, 0.45, 0.35 * glow * a)
        c.set_line_width(k)
        c.stroke()
    smooth_path(c, pts, closed=True)
    ys = [p[1] for p in pts]
    g = cairo.LinearGradient(0, min(ys), 0, max(ys))
    g.add_color_stop_rgba(0, *pal.light[:3], a)
    g.add_color_stop_rgba(0.45, *pal.base[:3], a)
    g.add_color_stop_rgba(1, *pal.dark[:3], a)
    c.set_source(g)
    c.fill_preserve()
    c.set_source_rgba(*pal.line[:3], 0.9 * a)
    c.set_line_width(2.6)
    c.stroke()


def gut(c, x, y, s=1.0, ang=0.0, crowd=1.0, t=0.0, a=1.0, glow=0.0):
    """The large pouch of her gut with its bacteria: short pale rods. crowd 0..1 = how many are in there."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    blob(c, [(-46, -8), (-30, -25), (-6, -19), (14, -27), (40, -17), (50, 4), (32, 23), (8, 18), (-14, 26), (-40, 16)], GUT, a, glow)
    r = rng(1970)
    for i in range(20):
        ang_, d = r.uniform(0, TAU), math.sqrt(r.random())
        k = clamp(crowd * 20 - i)
        if k <= 0:
            continue
        px, py = 36 * d * math.cos(ang_) + 1.5 * math.sin(t * 1.7 + i), 14 * d * math.sin(ang_) + 1.5 * math.cos(t * 1.3 + i)
        b = r.uniform(0, 3)
        dx, dy = 4.4 * math.cos(b), 4.4 * math.sin(b)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for w, col in ((7.6, popcorn.SKIN.line), (4.8, popcorn.SKIN.light)):
            c.move_to(px - dx, py - dy)
            c.line_to(px + dx, py + dy)
            c.set_source_rgba(*col[:3], a * k)
            c.set_line_width(w)
            c.stroke()
    c.restore()


def liver(c, x, y, s=1.0, a=1.0, glow=0.0):
    blob(c, [(x + px * s, y + py * s) for px, py in ((-34, 6), (-26, -18), (2, -26), (30, -16), (36, 6), (18, 16), (2, 8), (-12, 20))], LIVER, a, glow)


def seed_head(c, x, y, s=1.0, ang=0.0, grey=0.0, n=9, a=1.0):
    """A ripe grass seed head on its stem; (x, y) = its middle, the stem goes down."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    stem, g0, g1, ln = (hexc("#a98a4a"), hexc("#d9b25e"), hexc("#b98938"), hexc("#5a3f18"))
    if grey > 0:
        f = lambda q: tuple(lerp(v, 0.72, 0.8 * grey) for v in q[:3]) + (1,)
        stem, g0, g1 = f(stem), f(g0), f(g1)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for w, col in ((8, ln), (4.6, stem)):
        c.move_to(0, -44)
        c.curve_to(2, 20, -5, 60, 4, 120)
        c.set_source_rgba(*col[:3], a)
        c.set_line_width(w)
        c.stroke()
    for i in range(n):
        yy = 34 - 92 * i / (n - 1)
        side = -1 if i % 2 else 1
        c.save()
        c.translate(side * 8 * (1 - 0.5 * i / n), yy)
        c.rotate(side * 0.55)
        ellipse(c, 0, -7, 8.5, 15)
        c.set_source_rgba(*(g0 if i % 2 else g1)[:3], a)
        c.fill_preserve()
        c.set_source_rgba(*ln[:3], 0.9 * a)
        c.set_line_width(2.4)
        c.stroke()
        c.move_to(0, -20)
        c.line_to(side * 2, -34)
        c.set_source_rgba(*ln[:3], 0.6 * a)
        c.set_line_width(1.6)
        c.stroke()
        c.restore()
    c.restore()


def fat_drop(c, x, y, r, sq=0.0):
    c.save()
    c.translate(x, y)
    c.scale(1 + 0.25 * sq, 1 - 0.25 * sq)
    g = cairo.RadialGradient(-r * 0.35, -r * 0.4, r * 0.1, 0, 0, r)
    g.add_color_stop_rgba(0, *hexc("#fff4c4"))
    g.add_color_stop_rgba(0.6, *hexc("#f7d271"))
    g.add_color_stop_rgba(1, *hexc("#d9a23c"))
    c.arc(0, 0, r, 0, TAU)
    c.set_source(g)
    c.fill_preserve()
    c.set_source_rgba(*hexc("#7d5514"))
    c.set_line_width(3.6)
    c.stroke()
    ellipse(c, -r * 0.35, -r * 0.42, r * 0.24, r * 0.15, -0.5)
    c.set_source_rgba(1, 1, 1, 0.8)
    c.fill()
    c.restore()


def gap(c, x, y, fill=0.0, seed=0, glow=0.0, col=(1, 0.88, 0.5)):
    """A worn place in a muscle fibre; fill 0..1 closes it round the nitrogen that has landed there. Gold glow = mended; pass a dark col for "needs something"."""
    r = rng(1980 + seed)
    w, h = 78, 60
    edge = []
    for i in range(24):
        a = i * TAU / 24
        k = r.uniform(0.84, 1.12)
        edge.append((x + w * k * math.cos(a), y + h * k * math.sin(a)))
    if glow > 0:
        g = cairo.RadialGradient(x, y, 20, x, y, 190)
        g.add_color_stop_rgba(0, *col, 0.75 * glow)
        g.add_color_stop_rgba(1, *col, 0)
        c.arc(x, y, 190, 0, TAU)
        c.set_source(g)
        c.fill()
    smooth_path(c, edge, closed=True)
    c.set_source_rgba(*hexc("#4d1c20")[:3], 1 - 0.94 * fill)
    c.fill_preserve()
    c.set_source_rgba(*hexc("#f3b9a6")[:3], 0.95 * (1 - fill))
    c.set_line_width(6)
    c.stroke()
    if fill < 0.98:                                          # torn threads at both sides
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for side in (-1, 1):
            for k in range(6):
                yy = y - 40 + 16 * k
                ln = r.uniform(16, 40) + 40 * fill
                x0 = x + side * w * math.sqrt(max(0.1, 1 - ((yy - y) / (h * 1.05)) ** 2))
                c.move_to(x0 + side * 6, yy)
                c.line_to(x0 - side * ln, yy + r.uniform(-5, 5))
                c.set_source_rgba(*hexc("#eba393")[:3], 1 - fill)
                c.set_line_width(6.5)
                c.stroke()


def puddle(c, x, y, k):
    if k <= 0:
        return
    ellipse(c, x, y, 92 * k, 13 * k)
    c.set_source_rgba(*hexc("#8a6636")[:3], 0.55)
    c.fill()
    ellipse(c, x - 8, y - 1, 70 * k, 8 * k)
    c.set_source_rgba(*hexc("#f2d27a")[:3], 0.55)
    c.fill()
    ellipse(c, x - 22 * k, y - 3, 20 * k, 2.4 * k)
    c.set_source_rgba(1, 1, 0.94, 0.7)
    c.fill()
