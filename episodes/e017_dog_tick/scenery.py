"""Backgrounds and scenery of e017, in the series' soft painted look.

  field()                 the meadow with long grass behind the path; `tall(...)` draws swaying grass in front of him
  blade(...)              one blade of grass at Lentil's scale: wider than she is lower down, narrowing to a fine tip
  coat(...)               Biscuit's coat at Lentil's scale, seen from above (hairs like thick straw)
  coat_edge(...)          the same coat from the side, hanging in from the right; `lift` = charged hairs reach out
  ear_skin() + ear_hairs  the thin skin inside the ear, seen from the side
  lab() / glass_plate     the bench
  home()                  a room with Biscuit's rug
"""
import math

import cairo
import numpy as np

from engine import backgrounds as bg
from engine.backgrounds import HH, W
from engine.core import TAU, Palette, clamp, ease, ellipse, hexc, lerp, mix, new_surface, rng, rounded_rect, smooth_path

_cache = {}
GREEN = Palette("#86b254", "#bcd98a", "#5d8a37", "#3a5a22")
STRAW = ("#8fba5e", "#6f9f45", "#b3b866", "#5f8f3a")
HONEY = ("#dba468", "#f4cc98", "#c38a50", "#e8bb80")
CHOC = ("#8a5530", "#a56d40", "#6a4022", "#96623a")


def _cached(key, fn):
    if key not in _cache:
        _cache[key] = fn()
    return _cache[key]


def _grad(c, y0, y1, stops, a=1.0):
    g = cairo.LinearGradient(0, y0, 0, y1)
    for off, col in stops:
        q = hexc(col)
        g.add_color_stop_rgba(off, q[0], q[1], q[2], a)
    c.set_source(g)


def _leaf(c, x, y, h, lean, w, col, bend=0.0, soft=False):
    """One grass blade from the ground at (x, y): broad at the foot, a fine tip that nods over."""
    tx, ty = x + lean * h + bend, y - h
    mx, my = x + lean * h * 0.35 + bend * 0.25, y - h * 0.58
    c.move_to(x - w / 2, y)
    c.curve_to(x - w / 2, y - h * 0.3, mx - w * 0.45, my, tx, ty)
    c.curve_to(mx + w * 0.55, my + h * 0.02, x + w / 2, y - h * 0.28, x + w / 2, y)
    c.close_path()
    if soft:                                                 # the foot of the blade is lost among the others
        g = cairo.LinearGradient(0, y - h * 0.45, 0, y)
        g.add_color_stop_rgba(0, *col)
        g.add_color_stop_rgba(1, *col[:3], 0)
        c.set_source(g)
    else:
        c.set_source_rgba(*col)
    c.fill()


def _seedhead(c, x, y, h, lean, col, bend=0.0):
    tx, ty = x + lean * h + bend, y - h
    c.move_to(x, y)
    c.curve_to(x, y - h * 0.5, x + lean * h * 0.4 + bend * 0.3, y - h * 0.8, tx, ty)
    c.set_source_rgba(*col)
    c.set_line_width(3.2)
    c.stroke()
    for i in range(9):
        k = i / 8
        px, py = lerp(tx, x + lean * h * 0.72 + bend * 0.55, k * 0.42), lerp(ty, y - h * 0.84, k * 0.9)
        for m in (-1, 1):
            ellipse(c, px + m * (3 + 5 * k), py + 3, 3.2, 8, 0.5 * m)
            c.set_source_rgba(*mix(col, hexc("#e6d59a"), 0.45)[:3], 1)
            c.fill()


def field():
    """The meadow (path at y 1395) with a belt of long grass behind the path."""
    def build():
        s, c = new_surface(W, HH)
        c.set_source_surface(bg.meadow(), 0, 0)
        c.paint()
        r = rng(171)
        for row, (y, n, h0, h1, a) in enumerate(((1215, 120, 130, 250, 0.75), (1285, 120, 170, 320, 0.9), (1345, 110, 190, 380, 1.0))):
            for i in range(n):
                x = r.uniform(-30, W + 30)
                col = mix(hexc(STRAW[r.randrange(4)]), hexc("#d5dfa2"), (2 - row) * 0.22 + r.uniform(0, 0.15))
                if r.random() < 0.12:
                    _seedhead(c, x, y + r.uniform(-12, 12), r.uniform(h0, h1) * 1.15, r.uniform(-0.2, 0.2), (*col[:3], a))
                else:
                    _leaf(c, x, y + r.uniform(-12, 12), r.uniform(h0, h1), r.uniform(-0.28, 0.28), r.uniform(9, 17), (*col[:3], a), r.uniform(-22, 22), soft=True)
        return s
    return _cached("field", build)


def tall(c, t, x0, x1, y, h, n=60, seed=1, push=None, a=1.0):
    """Swaying long grass in front. h = (shortest, tallest). push = (x, half width, strength): blades part where he walks."""
    r = rng(seed)
    for i in range(n):
        x = lerp(x0, x1, (i + r.random()) / n)
        hh, lean, w, k = r.uniform(*h), r.uniform(-0.22, 0.22), r.uniform(10, 18), r.randrange(4)
        yy, seedy, sh = y + r.uniform(-16, 16), r.random() < 0.14, r.random()
        bend = 10 * math.sin(t * 1.5 + x * 0.012 + i * 0.4) * hh / 200
        if push:
            d = (x - push[0]) / push[1]
            if abs(d) < 1:
                bend += push[2] * (1 - abs(d)) * hh / 200 * (1 if d > 0 else -1) + 6 * math.sin(t * 11 + i) * (1 - abs(d))
        col = (*mix(hexc(STRAW[k]), hexc("#4f7d32"), 0.35 * sh)[:3], a)
        if seedy:
            _seedhead(c, x, yy, hh * 1.1, lean, col, bend)
        else:
            _leaf(c, x, yy, hh, lean, w, col, bend, soft=True)


def blade_w(d, w=420.0, ln=1250.0):
    """Width of the big blade `d` px below its tip."""
    return 3 + w * (1 - math.exp(-max(0.0, d) / ln))


def blade(c, tip, length, s=1.0, pal=GREEN, w=420.0):
    """One blade of grass standing straight up at (tip x, tip y), `s` = Lentil's scale. Veins, a middle rib, fine edge hairs."""
    x, y = tip
    n = 36
    L, R = [], []
    for i in range(n + 1):
        d = length * (i / n) ** 1.6
        hw = blade_w(d / s, w) * s / 2
        L.append((x - hw, y + d))
        R.append((x + hw, y + d))

    def path(cc):
        cc.move_to(x, y - 5 * s)
        for q in L:
            cc.line_to(*q)
        for q in R[::-1]:
            cc.line_to(*q)
        cc.close_path()
    path(c)
    g = cairo.LinearGradient(x - w * s * 0.35, 0, x + w * s * 0.35, 0)
    g.add_color_stop_rgba(0, *pal.dark[:3], 1)
    g.add_color_stop_rgba(0.35, *pal.base[:3], 1)
    g.add_color_stop_rgba(0.62, *pal.light[:3], 1)
    g.add_color_stop_rgba(1, *pal.base[:3], 1)
    c.set_source(g)
    c.fill_preserve()
    c.set_source_rgba(*pal.line[:3], 0.85)
    c.set_line_width(4.2)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.stroke()
    c.save()
    path(c)
    c.clip()
    for j in range(-4, 5):                                   # veins run along the blade and meet near the tip
        f = j / 5
        c.move_to(x, y)
        for i in range(n + 1):
            d = length * (i / n) ** 1.6
            c.line_to(x + f * blade_w(d / s, w) * s / 2, y + d)
        c.set_source_rgba(*(pal.dark if j else pal.light)[:3], 0.45 if j else 0.9)
        c.set_line_width(2.2 if j else 7 * min(1, s))
        c.stroke()
    c.restore()


def _hair(c, x0, y0, a, ln, w, col, curve=0.0, line=None):
    """A tapering hair from its root."""
    nx, ny = math.cos(a), math.sin(a)
    ex, ey = x0 + nx * ln - ny * curve, y0 + ny * ln + nx * curve
    mx, my = x0 + nx * ln * 0.5 - ny * curve * 0.15, y0 + ny * ln * 0.5 + nx * curve * 0.15
    for q, cc in (((w + 3.4), line), (w, col)) if line else ((w, col),):
        rx, ry = x0 + nx * ln * 0.10, y0 + ny * ln * 0.10    # slim at the root too, never a blunt cut end
        c.move_to(x0, y0)
        c.curve_to(rx - ny * q * 0.75, ry + nx * q * 0.75, mx - ny * q * 0.5, my + nx * q * 0.5, ex, ey)
        c.curve_to(mx + ny * q * 0.5, my - nx * q * 0.5, rx + ny * q * 0.75, ry - nx * q * 0.75, x0, y0)
        c.close_path()
        c.set_source_rgba(*cc)
        c.fill()


def coat_tile(dark=False, seed=1):
    """A tall strip of coat from above (W x 1400, wraps top to bottom), hairs lying downward."""
    def build():
        th = 1400
        s, c = new_surface(W, th)
        cols = [hexc(x) for x in (CHOC if dark else HONEY)]
        line = hexc("#3e2210" if dark else "#8a5a30")
        cols = [mix(q, cols[0], 0.45) for q in cols]
        c.set_source_rgba(*mix(cols[2], line, 0.30))
        c.paint()
        r = rng(700 + seed + dark)
        hairs = sorted((r.uniform(0, th), r.uniform(-60, W + 60), r.uniform(260, 460), r.uniform(-0.13, 0.13), r.uniform(10, 17), r.randrange(4), r.uniform(-30, 30))
                       for _ in range(760))
        for y, x, ln, a, w, k, cv in hairs[::-1]:
            for oy in (-th, 0, th):
                if y + oy > th + 20 or y + oy + ln < -40:
                    continue
                _hair(c, x, y + oy, math.pi / 2 + a, ln, w, (*cols[k][:3], 1), cv, (*line[:3], 0.38))
        return s
    return _cached(("coat", dark, seed), build)


def coat(c, scroll, x=0.0, y=0.0, sc=1.0, dark=False):
    """Paint the coat from above, scrolled down by `scroll` px, its top-left at (x, y)."""
    th = 1400
    surf = coat_tile(dark)
    off = scroll % th
    c.save()
    c.translate(x, y)
    c.scale(sc, sc)
    for k in (-1, 0, 1):
        c.set_source_surface(surf, 0, off + k * th)
        c.rectangle(0, off + k * th, W, th)
        c.fill()
    c.restore()


def coat_edge(c, t, x, lift=0.0, seed=3, n=300, y0=150, y1=2160, sway=1.0):
    """His flank from the side: the coat fills the frame right of x, hairs hanging down along it. lift 0..1: charged, the outer
    hairs stand away from him, toward the left."""
    r = rng(seed)
    cols = [hexc(q) for q in HONEY]
    line = hexc("#8a5a30")
    g = cairo.LinearGradient(x + 20, 0, x + 330, 0)
    g.add_color_stop_rgba(0, *mix(cols[2], line, 0.45)[:3], 0)
    g.add_color_stop_rgba(0.6, *mix(cols[2], line, 0.45)[:3], 1)
    g.add_color_stop_rgba(1, *cols[2][:3], 1)
    c.set_source(g)
    c.rectangle(x, 0, W + 200 - x, HH)
    c.fill()
    for i in range(n):
        dep = i / n                                          # 0 = far inside .. 1 = outermost
        rx = x + lerp(max(560, W - x + 60), 135, dep ** 0.8) + r.uniform(-60, 60)
        ry = r.uniform(y0 - 500, y1)
        ln = r.uniform(300, 560)
        rest = math.pi / 2 + r.uniform(-0.10, 0.30)
        up = math.pi + r.uniform(-0.62, 0.35)
        k = lift * clamp((dep - 0.35) / 0.65) * r.uniform(0.75, 1.0)
        a = lerp(rest, up, 0.82 * k) + sway * 0.03 * math.sin(t * 1.7 + i) + 0.03 * lift * math.sin(t * 8 + i * 2.1)
        ln *= lerp(1.0, 0.56, k)
        _hair(c, rx, ry, a, ln, r.uniform(9, 15), (*cols[r.randrange(4)][:3], 1), r.uniform(-30, 50) * (1 - 0.5 * k), (*line[:3], 0.6))


SKIN_Y = 1180


def ear_skin():
    """Thin pink skin seen from the side, cut open below the line at SKIN_Y; soft brown light above (the shade of the ear flap)."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(91)
        _grad(c, 0, SKIN_Y, [(0, "#a8764c"), (0.45, "#d2a274"), (1, "#f1d2ae")])
        c.paint()
        for _ in range(60):                                  # blurred hairs far behind
            x, y = r.uniform(-60, W + 60), r.uniform(60, SKIN_Y)
            _hair(c, x, SKIN_Y + 10, -math.pi / 2 + r.uniform(-0.5, 0.3), r.uniform(300, 900), r.uniform(12, 24), (*hexc("#8a5530")[:3], 0.16), r.uniform(-120, 120))
        _grad(c, SKIN_Y, HH, [(0, "#f3b9aa"), (0.6, "#eba596"), (1, "#e2967f")])
        c.rectangle(0, SKIN_Y, W, HH - SKIN_Y)
        c.fill()
        for _ in range(60):
            x, y = r.uniform(-40, W), r.uniform(SKIN_Y + 90, HH - 20)
            c.move_to(x, y)
            c.curve_to(x + 50, y - 18, x + 100, y + 18, x + 150, y)
            c.set_source_rgba(1, 0.9, 0.86, 0.3)
            c.set_line_width(3)
            c.stroke()
        c.rectangle(0, SKIN_Y, W, 46)
        c.set_source_rgba(*hexc("#f8d6c8"))
        c.fill()
        for dy, col, w in ((0, "#b8755f", 5), (46, "#d98c7a", 3)):
            c.move_to(0, SKIN_Y + dy)
            for x in range(0, W + 20, 20):
                c.line_to(x, SKIN_Y + dy + 3 * math.sin(x / (50 + dy)))
            c.set_source_rgba(*hexc(col)[:3], 0.85 if dy == 0 else 0.5)
            c.set_line_width(w)
            c.stroke()
        return s
    return _cached("ear_skin", build)


def ear_hairs(c, t, xs, h=560, seed=5, a=1.0):
    """Single hairs of the ear in focus, growing out of the skin."""
    r = rng(seed)
    for i, x in enumerate(xs):
        an = -math.pi / 2 + r.uniform(-0.35, 0.15) + 0.02 * math.sin(t * 1.6 + i)
        _hair(c, x, SKIN_Y + 6, an, h * r.uniform(0.7, 1.25), 15, (*hexc(CHOC[i % 4])[:3], a), r.uniform(-90, 60), (*hexc("#3e2210")[:3], 0.7 * a))
        ellipse(c, x, SKIN_Y + 5, 17, 6)
        c.set_source_rgba(*hexc("#d08d7a")[:3], 0.8 * a)
        c.fill()


BENCH_Y = 1330


def lab():
    def build():
        s, c = new_surface(W, HH)
        r = rng(33)
        _grad(c, 0, BENCH_Y, [(0, "#e3edf0"), (0.6, "#eef3ee"), (1, "#f6f1e2")])
        c.paint()
        c.rectangle(0, 700, W, 26)                           # a shelf, out of focus
        c.set_source_rgba(*hexc("#cdbb9c"))
        c.fill()
        c.rectangle(0, 726, W, 10)
        c.set_source_rgba(0.4, 0.35, 0.3, 0.12)
        c.fill()
        for x, w, h, col in ((70, 90, 150, "#9fc3cf"), (190, 60, 190, "#cfe0d4"), (280, 110, 120, "#e2c9a0"), (640, 80, 170, "#cfe0d4"), (750, 120, 130, "#b7cfe0"), (900, 70, 180, "#d9c3cf")):
            rounded_rect(c, x, 700 - h, w, h, 14)
            c.set_source_rgba(*hexc(col)[:3], 0.65)
            c.fill()
            rounded_rect(c, x + w * 0.3, 700 - h - 24, w * 0.4, 26, 6)
            c.set_source_rgba(*hexc("#b9a98e")[:3], 0.7)
            c.fill()
            rounded_rect(c, x + 12, 700 - h + 14, 12, h - 34, 6)
            c.set_source_rgba(1, 1, 1, 0.5)
            c.fill()
        _grad(c, BENCH_Y, HH, [(0, "#d9c4a0"), (0.15, "#cdb48c"), (1, "#ab8f66")])
        c.rectangle(0, BENCH_Y, W, HH - BENCH_Y)
        c.fill()
        c.rectangle(0, BENCH_Y, W, 12)
        c.set_source_rgba(1, 0.96, 0.86, 0.7)
        c.fill()
        for _ in range(26):
            x, y = r.uniform(-80, W), r.uniform(BENCH_Y + 40, HH - 20)
            c.move_to(x, y)
            c.curve_to(x + 80, y - 5, x + 160, y + 5, x + 240, y)
            c.set_source_rgba(0.45, 0.32, 0.18, 0.16)
            c.set_line_width(2.5)
            c.stroke()
        return s
    return _cached("lab", build)


def lab_close():
    """The same bench out of focus, for the close view."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(35)
        _grad(c, 0, HH, [(0, "#dfeaee"), (0.55, "#f3f2ea"), (0.8, "#e9dcc2"), (1, "#d3bd96")])
        c.paint()
        for _ in range(16):
            c.arc(r.uniform(0, W), r.uniform(150, 1500), r.uniform(60, 150), 0, TAU)
            c.set_source_rgba(*hexc(r.choice(("#cfe2e8", "#ffffff", "#f5e6c6")))[:3], 0.35)
            c.fill()
        return s
    return _cached("lab_close", build)


RUG_Y = 1400


def home():
    """A calm room: the window, a skirting board, floorboards and Biscuit's rug (middle of the rug at y 1400)."""
    def build():
        s, c = new_surface(W, HH)
        c.set_source_surface(bg.room(), 0, 0)
        c.paint()
        r = rng(37)
        _grad(c, 1190, HH, [(0, "#d6a874"), (0.5, "#c69462"), (1, "#a8764a")])       # the floor again, without the cat's cushion
        c.rectangle(0, 1190, W, HH - 1190)
        c.fill()
        y = 1190
        while y < HH:
            h = 40 + (y - 1190) * 0.12
            for pts in [((0, y), (W, y))] + [((x, y), (x, y + h)) for x in (r.uniform(0, W), r.uniform(0, W))]:
                c.move_to(*pts[0])
                c.line_to(*pts[1])
                c.set_source_rgba(0.45, 0.28, 0.14, 0.25)
                c.set_line_width(2)
                c.stroke()
            y += h
        for k, col in ((1.0, "#6f93a8"), (0.93, "#f3e8d2"), (0.88, "#8fb0bf")):
            ellipse(c, 540, RUG_Y + 8, 640 * k, 132 * k)
            c.set_source_rgba(*hexc(col))
            c.fill()
        for _ in range(900):                                 # woven threads
            a, d = r.uniform(0, TAU), math.sqrt(r.random()) * 0.86
            x, y = 540 + 640 * d * math.cos(a), RUG_Y + 8 + 132 * d * math.sin(a)
            c.move_to(x, y)
            c.line_to(x + 13, y)
            c.set_source_rgba(*hexc(r.choice(("#a9c6d2", "#7698ab")))[:3], 0.55)
            c.set_line_width(2)
            c.stroke()
        return s
    return _cached("home", build)


def blurred(key, fn, k=7):
    """A still picture out of focus: drawn very small, then stretched. fn(c) draws in frame coordinates. Cached."""
    def build():
        a = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // k, HH // k)
        q = cairo.Context(a)
        q.scale(1 / k, 1 / k)
        fn(q)
        return a
    return _cached(("blur", key), build), k


def soft(c, small, k):
    """Paint a small picture stretched over the frame, softly (three shifted passes hide the pixels)."""
    for ox, oy, a in ((0, 0, 1.0), (k * 0.6, k * 0.4, 0.5), (-k * 0.5, k * 0.7, 0.34)):
        c.save()
        c.translate(ox, oy)
        c.scale(k, k)
        c.set_source_surface(small, 0, 0)
        c.get_source().set_filter(cairo.FILTER_BILINEAR)
        c.get_source().set_extend(cairo.EXTEND_PAD)
        c.paint_with_alpha(a)
        c.restore()


def live_blur(c, fn, box, k=7):
    """Something that moves, out of focus: fn(c) is drawn small every frame. box = (x, y, w, h) in frame coordinates."""
    x, y, w, h = box
    a = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(w / k) + 4, int(h / k) + 4)
    q = cairo.Context(a)
    q.translate(2, 2)
    q.scale(1 / k, 1 / k)
    q.translate(-x, -y)
    fn(q)
    a.flush()                                                # soften the small picture itself, so no stair-steps show when it is stretched
    p = np.ndarray((a.get_height(), a.get_stride() // 4, 4), np.uint8, a.get_data())
    q_ = p.astype(np.float32)
    for ax in (0, 1):
        q_ = (np.roll(q_, 1, ax) + 2 * q_ + np.roll(q_, -1, ax)) / 4
    p[:] = np.rint(q_).astype(np.uint8)
    a.mark_dirty()
    c.save()
    c.translate(x - 2 * k, y - 2 * k)
    c.scale(k, k)
    c.set_source_surface(a, 0, 0)
    c.get_source().set_filter(cairo.FILTER_BILINEAR)
    c.paint()
    c.restore()


def field_wide(c):
    """The field twice as wide (the second half is its mirror image, so the seam is invisible)."""
    def build():
        s, q = new_surface(2 * W, HH)
        f = field()
        for _ in range(2):
            q.set_antialias(cairo.ANTIALIAS_NONE)
            q.rectangle(0, 0, W, HH)
            q.save()
            q.clip()
            q.set_source_surface(f, 0, 0)
            q.paint()
            q.restore()
            q.translate(2 * W, 0)
            q.scale(-1, 1)
        return s
    c.set_source_surface(_cached("field_wide", build), 0, 0)
    c.paint()
