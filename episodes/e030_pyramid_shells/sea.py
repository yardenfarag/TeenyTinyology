"""The warm shallow sea that lay over Giza about fifty million years ago, for episode 030.

over(c, t, y, a)        a sea drawn over the desert picture: from its surface at y (scene) down, a = how solid the water is (0.3 = only an idea)
fish(c, st, ...)        a small sea fish, side view; ghost=True draws it as a pale outline (the idea of a fish)
close(st)               the sea floor near Penny, W x HH scene pixels at CLOSE_RES; 1 cm = CM pixels; the sand starts at BACK_Y
grass / urchin / coral  simple life of that sea, at the same scale (corals, sea urchins and fish are known from it)
water(st)               soft deep water for the close-ups of Penny growing
"""
import math

import cairo

from engine.backgrounds import HH
from engine.core import TAU, W, Palette, clamp, ease, ellipse, hexc, lerp, mix, rng, smooth_path

CM = 42.0
BACK_Y, FLOOR = 1205.0, 1345.0                  # back edge of the sand; where Penny rests
CLOSE_RES = 2
_cache = {}


def _cached(key, fn):
    if key not in _cache:
        _cache[key] = fn()
    return _cache[key]


def _soft(c, x, y, rx, ry, col, a):
    c.save()
    c.translate(x, y)
    c.scale(rx, ry)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
    g.add_color_stop_rgba(0, *col[:3], a)
    g.add_color_stop_rgba(0.5, *col[:3], a * 0.6)
    g.add_color_stop_rgba(1, *col[:3], 0)
    c.set_source(g)
    c.arc(0, 0, 1, 0, TAU)
    c.fill()
    c.restore()


def _wave(x, t, y, amp=1.0):
    return y + amp * (9 * math.sin(x * 0.012 + t * 1.5) + 5 * math.sin(x * 0.027 - t * 1.1 + 1) + 2.5 * math.sin(x * 0.06 + t * 2.3))


def over(c, t, y, a, rays=1.0):
    if a <= 0 or y > HH:
        return
    def top():
        c.move_to(-20, HH + 20)
        for x in range(-20, W + 21, 12):
            c.line_to(x, _wave(x, t, y))
        c.line_to(W + 20, HH + 20)
        c.close_path()
    top()
    g = cairo.LinearGradient(0, y, 0, HH)
    for o, col, k in ((0, "#86d4d8", 0.74), (0.25, "#4fb4c2", 0.84), (0.6, "#2e93a8", 0.88), (1, "#1f6f8a", 0.92)):
        g.add_color_stop_rgba(o, *hexc(col)[:3], k * a)
    c.set_source(g)
    c.fill()
    c.save()
    top()
    c.clip()
    for i in range(7):                             # slanting light
        x = 80 + 165 * i + 34 * math.sin(t * 0.35 + i * 1.7)
        w = 34 + 26 * math.sin(i * 2.3 + t * 0.5) ** 2
        g = cairo.LinearGradient(0, y, 0, y + 900)
        g.add_color_stop_rgba(0, 1, 1, 0.92, 0.26 * a * rays)
        g.add_color_stop_rgba(1, 1, 1, 0.92, 0)
        c.move_to(x, y - 20)
        c.line_to(x + w, y - 20)
        c.line_to(x + w * 2.2 - 170, y + 900)
        c.line_to(x - 60 - 170, y + 900)
        c.close_path()
        c.set_source(g)
        c.fill()
    c.restore()
    for dy, lw, al in ((0, 7, 0.85), (13, 3, 0.45)):  # the surface
        for x in range(-20, W + 21, 12):
            (c.line_to if x > -20 else c.move_to)(x, _wave(x, t, y + dy, 1 - dy * 0.02))
        c.set_source_rgba(1, 1, 1, al * min(1, 0.45 + a))
        c.set_line_width(lw)
        c.stroke()


# ---------------------------------------------------------------- life
FISH = [Palette("#f0c25c", "#fbe6a6", "#c58d2c", "#4a3312"), Palette("#8fb8cf", "#d4e8f0", "#547f9b", "#1f3542"), Palette("#e8977c", "#f8ccb8", "#b7614a", "#4b2318")]


def _fish_paths(w):
    """Body, tail, back fin, belly fin; w = tail beat -1..1. Nose at x 62, tail at about -62."""
    b = 7 * w
    body = [(62, 2), (48, -14), (18, -27), (-16, -22), (-42, -7 + b * 0.4), (-42, 6 + b * 0.4), (-16, 21), (18, 25), (46, 14)]
    tail = [(-38, -5 + b * 0.4), (-66, -27 + b), (-60, -2 + b), (-66, 24 + b), (-38, 5 + b * 0.4)]
    back = [(26, -22), (16, -41), (6, -36), (-4, -40), (-14, -33), (-26, -32), (-30, -12)]
    low = [(2, 20), (-8, 36), (-22, 32), (-24, 14)]
    return body, tail, back, low


def fish(c, st, x, y, s, t, pal=0, left=False, ghost=False, alpha=1.0, ang=0.0):
    if alpha <= 0:
        return
    p = FISH[pal % 3]
    w = math.sin(t * 9 + pal * 2 + x * 0.0)
    body, tail, back, low = _fish_paths(w)
    c.save()
    c.translate(x, y)
    c.rotate(-ang if left else ang)
    c.scale(-s if left else s, s)
    c.push_group()
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    if ghost:
        for pts in (tail, back, low, body):
            smooth_path(c, pts, closed=True)
            c.set_source_rgba(1, 1, 1, 0.30)
            c.fill_preserve()
            c.set_source_rgba(1, 1, 1, 0.95)
            c.set_line_width(3.2)
            c.stroke()
        c.arc(40, -5, 4.5, 0, TAU)
        c.set_source_rgba(1, 1, 1, 1)
        c.fill()
    else:
        for pts, k in ((tail, 0.25), (back, 0.35), (low, 0.35)):
            smooth_path(c, pts, closed=True)
            c.set_source_rgba(*mix(p.base, p.dark, k)[:3], 1)
            c.fill_preserve()
            c.set_source_rgba(*st.ink[:3], 0.8)
            c.set_line_width(2.4)
            c.stroke()
        path = lambda cc: smooth_path(cc, body, closed=True)
        path(c)
        c.set_source_rgba(*p.base[:3], 1)
        c.fill()
        st.fill_only(c, path, p, 8, 0, 46, 3701 + pal)
        c.save()
        path(c)
        c.clip()
        _soft(c, 10, 22, 60, 20, p.light, 0.9)
        c.move_to(30, -24)                          # gill cover
        c.curve_to(20, -10, 20, 8, 30, 22)
        c.set_source_rgba(*p.dark[:3], 0.8)
        c.set_line_width(2.4)
        c.stroke()
        c.restore()
        path(c)
        c.set_source_rgba(*st.ink[:3], 0.9)
        c.set_line_width(2.8)
        c.stroke()
        smooth_path(c, [(18, 4), (2, 14 + 3 * w), (0, 4)], closed=True)
        c.set_source_rgba(*p.dark[:3], 0.9)
        c.fill()
        st.eye(c, 42, -5, 7, 1.0, (0.3, 0))
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def grass(c, t, x, y, n, h, seed, w=13.0, cols=("#5f9c6a", "#3f7a58"), a=1.0, sway=1.0):
    """A tuft of sea grass: flat ribbons, all bending the same way with the slow swell."""
    r = rng(seed)
    for i in range(n):
        bx, hh, ph = x + r.uniform(-1, 1) * n * 5.5, h * r.uniform(0.55, 1.1), r.uniform(0, 1.2)
        lean = r.uniform(-0.12, 0.12)
        col = mix(hexc(cols[0]), hexc(cols[1]), r.random())
        pts = []
        for k in range(9):
            u = k / 8
            b = (0.20 * math.sin(t * 0.9 + ph + x * 0.004) + 0.07 * math.sin(t * 2.1 + ph * 3 + 3 * u)) * sway
            pts.append((bx + hh * (lean * u + b * u * u), y - hh * u * (1 - 0.10 * u)))
        for side, al, k2 in ((1.0, 1.0, 0.0), (0.35, 0.5, 0.35)):
            lft = [(px - w * 0.5 * side * (1 - 0.65 * (j / 8) ** 2), py) for j, (px, py) in enumerate(pts)]
            rgt = [(px + w * 0.5 * side * (1 - 0.65 * (j / 8) ** 2), py) for j, (px, py) in enumerate(pts)]
            smooth_path(c, lft + rgt[::-1], closed=True)
            c.set_source_rgba(*mix(col, (1, 1, 0.8, 1), k2)[:3], al * a)
            c.fill()


def urchin(c, st, x, y, r, t):
    """A small sea urchin (about 5 cm with its spines)."""
    q = rng(3711)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(54):
        a = math.pi + math.pi * (i + q.uniform(-0.3, 0.3)) / 53
        ln = r * q.uniform(1.40, 1.75)
        wv = 0.05 * math.sin(t * 1.4 + i * 0.7)
        c.move_to(x + math.cos(a) * r * 0.7, y - r * 0.42 + math.sin(a) * r * 0.6)
        c.line_to(x + math.cos(a + wv) * ln, y - r * 0.42 + math.sin(a + wv) * ln * 0.85)
        c.set_source_rgba(*hexc("#5d3a52" if i % 3 else "#8a5f7c"))
        c.set_line_width(r * 0.065)
        c.stroke()
    pal = Palette("#8b5a78", "#c596b0", "#5c3650", "#2c1826")
    st.part(c, lambda cc: smooth_path(cc, [(x - r * 0.92, y - r * 0.25), (x - r * 0.62, y - r * 0.9), (x, y - r * 1.12), (x + r * 0.62, y - r * 0.9), (x + r * 0.92, y - r * 0.25), (x, y + r * 0.02)], closed=True),
            pal, x, y - r * 0.5, r * 0.8, seed=3712)
    for i in range(26):
        a, d = q.uniform(math.pi, TAU), q.uniform(0.1, 0.75)
        px, py = x + math.cos(a) * d * r, y - r * 0.35 + math.sin(a) * d * r * 0.8
        c.move_to(px, py)
        c.line_to(px + math.cos(a) * r * 0.26, py + math.sin(a) * r * 0.24)
        c.set_source_rgba(*hexc("#4b2c42"))
        c.set_line_width(r * 0.05)
        c.stroke()


def coral(c, st, x, y, h, seed=3721, pal=None, a=1.0):
    """A small branching coral."""
    r = rng(seed)
    pal = pal or Palette("#f0b9a2", "#fbe0d2", "#c9826b", "#5d3024")
    lines = []

    def grow(px, py, ang, ln, w, d):
        qx, qy = px + math.cos(ang) * ln, py + math.sin(ang) * ln
        lines.append((px, py, qx, qy, w))
        if d:
            for s in (-1, 1):
                grow(qx, qy, ang + s * r.uniform(0.25, 0.5), ln * r.uniform(0.66, 0.85), w * 0.78, d - 1)
    for i in (-1, 0, 1):
        grow(x + i * h * 0.08, y, -math.pi / 2 + i * 0.46, h * 0.30, h * 0.085, 4)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for col, dw in ((st.ink, 5.0), (pal.base, 0.0)):
        for x0, y0, x1, y1, w in lines:
            c.move_to(x0, y0)
            c.line_to(x1, y1)
            c.set_source_rgba(*col[:3], a)
            c.set_line_width(w + dw)
            c.stroke()
    for x0, y0, x1, y1, w in lines:
        c.move_to(x0 - w * 0.2, y0)
        c.line_to(x1 - w * 0.2, y1)
        c.set_source_rgba(*pal.light[:3], 0.8 * a)
        c.set_line_width(w * 0.3)
        c.stroke()
        for k in range(3):                          # the little cups the coral animals sit in
            f = (k + 0.5) / 3
            c.arc(lerp(x0, x1, f) + w * 0.22 * (-1) ** k, lerp(y0, y1, f), max(0.9, w * 0.13), 0, TAU)
            c.set_source_rgba(*pal.dark[:3], 0.65 * a)
            c.fill()


# ---------------------------------------------------------------- the close sea floor
def close(st):
    def build():
        K = CLOSE_RES
        sf = cairo.ImageSurface(cairo.FORMAT_RGB24, W * K, HH * K)
        c = cairo.Context(sf)
        c.scale(K, K)
        r = rng(3731)
        g = cairo.LinearGradient(0, 0, 0, BACK_Y + 40)
        for o, col in ((0, "#c6ece5"), (0.25, "#8dd0cf"), (0.62, "#54a6b0"), (1, "#3d8a9b")):
            g.add_color_stop_rgba(o, *hexc(col))
        c.set_source(g)
        c.paint()
        for i in range(5):                          # far, hazy mounds of coral and sand
            x, w, h = r.uniform(0, W), r.uniform(170, 330), r.uniform(70, 190)
            c.move_to(x - w, BACK_Y + 30)
            c.curve_to(x - w * 0.6, BACK_Y - h * 0.9, x - w * 0.2, BACK_Y - h * 1.1, x, BACK_Y - h)
            c.curve_to(x + w * 0.4, BACK_Y - h * 0.9, x + w * 0.7, BACK_Y - h * 0.5, x + w, BACK_Y + 30)
            c.close_path()
            c.set_source_rgba(*hexc("#3b8395")[:3], 0.40)
            c.fill()
        g = cairo.LinearGradient(0, BACK_Y - 10, 0, HH)
        for o, col in ((0, "#7fb3ad"), (0.10, "#b9c6a6"), (0.26, "#dccd9f"), (0.6, "#cdb583"), (1, "#9b8358")):
            g.add_color_stop_rgba(o, *hexc(col))
        c.move_to(-20, HH + 20)
        for x in range(-20, W + 21, 10):
            c.line_to(x, BACK_Y + 10 * math.sin(x * 0.006 + 1) + 4 * math.sin(x * 0.021))
        c.line_to(W + 20, HH + 20)
        c.close_path()
        c.set_source(g)
        c.fill()
        for i in range(34):                         # soft ripples in the sand
            f = r.random()
            y, w = lerp(BACK_Y + 34, HH, f), lerp(90, 420, f) * r.uniform(0.6, 1.3)
            _soft(c, r.uniform(-60, W + 60), y, w, w * 0.06, (1, 0.97, 0.84) if i % 2 else (0.38, 0.30, 0.18), 0.32 if i % 2 else 0.20)
        for _ in range(5200):                       # sand grains and broken shell
            f = r.random() ** 0.8
            y = lerp(BACK_Y + 20, HH, f)
            s = lerp(0.5, 2.6, f) * r.uniform(0.4, 1.3)
            ellipse(c, r.uniform(0, W), y, s * 1.4, s * 0.8, r.uniform(0, 3))
            c.set_source_rgba(*hexc(r.choice(("#fff6df", "#8d7448", "#a98f60", "#f3e4be", "#c39a6b")))[:3], r.uniform(0.25, 0.7))
            c.fill()
        _soft(c, W / 2, FLOOR + 10, 520, 120, (1, 0.98, 0.86), 0.35)
        return sf
    return _cached("close", build)


def caustics(c, t, y0, y1, a=0.4):
    """Moving nets of light on the sand."""
    r = rng(3741)
    for i in range(26):
        f = r.random()
        y, w = lerp(y0, y1, f), lerp(50, 170, f) * r.uniform(0.6, 1.4)
        x = r.uniform(-80, W + 80) + 26 * math.sin(t * 0.8 + i * 1.3)
        al = a * (0.5 + 0.5 * math.sin(t * 1.3 + i * 2.1))
        c.move_to(x - w, y)
        c.curve_to(x - w * 0.4, y - 0.10 * w, x + w * 0.2, y + 0.12 * w, x + w, y - 0.02 * w)
        c.curve_to(x + w * 0.2, y + 0.20 * w, x - w * 0.4, y + 0.02 * w, x - w, y)
        c.set_source_rgba(1, 1, 0.92, al)
        c.fill()


def rays(c, t, a=1.0, y1=1500):
    for i in range(6):
        x = 120 + 190 * i + 40 * math.sin(t * 0.33 + i * 1.7)
        w = 44 + 34 * math.sin(i * 2.3 + t * 0.45) ** 2
        g = cairo.LinearGradient(0, 0, 0, y1)
        g.add_color_stop_rgba(0, 1, 1, 0.92, 0.20 * a)
        g.add_color_stop_rgba(1, 1, 1, 0.92, 0)
        c.move_to(x, -20)
        c.line_to(x + w, -20)
        c.line_to(x + w * 2.4 - 260, y1)
        c.line_to(x - 70 - 260, y1)
        c.close_path()
        c.set_source(g)
        c.fill()


def motes(c, t, n=46, seed=3751, a=0.5):
    r = rng(seed)
    for i in range(n):
        x = (r.uniform(0, W) + t * r.uniform(-9, 14)) % W
        y = 300 + (r.uniform(0, 1500) - t * r.uniform(2, 10)) % 1500
        c.arc(x + 8 * math.sin(t * 0.8 + i), y, r.uniform(1.2, 3.2), 0, TAU)
        c.set_source_rgba(1, 1, 0.94, a * r.uniform(0.3, 1))
        c.fill()


def bubbles(c, t, x, y, t0, n=9, spread=70, up=420, seed=3761, life=2.0):
    r = rng(seed)
    for i in range(n):
        s = t0 + r.uniform(0, 0.7)
        k = (t - s) / life
        rr, ox, al = r.uniform(4, 11), r.uniform(-spread, spread), r.uniform(0.6, 1)
        if not 0 < k < 1:
            continue
        bx, by = x + ox + 10 * math.sin(t * 4 + i), y - up * k
        c.arc(bx, by, rr, 0, TAU)
        c.set_source_rgba(1, 1, 1, 0.18 * al * (1 - k))
        c.fill_preserve()
        c.set_source_rgba(1, 1, 1, 0.85 * al * (1 - k ** 3))
        c.set_line_width(2.4)
        c.stroke()


SAND = 1395.0                                    # water(): where a close-up Penny stands


def water(st):
    def build():
        sf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, HH)
        c = cairo.Context(sf)
        r = rng(3771)
        g = cairo.LinearGradient(0, 100, 0, SAND)
        for o, col in ((0, "#7fc4c6"), (0.4, "#4a98a6"), (1, "#2f7488")):
            g.add_color_stop_rgba(o, *hexc(col))
        c.set_source(g)
        c.paint()
        for _ in range(26):                         # out-of-focus sea grass and light
            x, y, q = r.uniform(0, W), r.uniform(300, SAND), r.uniform(50, 170)
            _soft(c, x, y, q, q, hexc(r.choice(("#7cc3bd", "#3d8a8e", "#a6dcd2", "#2c6b7e"))), 0.22)
        for _ in range(12):
            x = r.uniform(0, W)
            _soft(c, x, SAND - 120, r.uniform(24, 44), r.uniform(160, 330), hexc("#2f7468"), 0.28)
        g = cairo.LinearGradient(0, SAND - 60, 0, HH)
        for o, col in ((0, "#86aea0"), (0.10, "#c6c39a"), (0.3, "#d9c896"), (1, "#a08a5c")):
            g.add_color_stop_rgba(o, *hexc(col))
        c.move_to(-20, HH + 20)
        for x in range(-20, W + 21, 10):
            c.line_to(x, SAND - 34 + 8 * math.sin(x * 0.005 + 2))
        c.line_to(W + 20, HH + 20)
        c.close_path()
        c.set_source(g)
        c.fill()
        for _ in range(1500):
            f = r.random()
            s = lerp(1.0, 4.4, f) * r.uniform(0.5, 1.3)
            ellipse(c, r.uniform(0, W), lerp(SAND - 24, HH, f), s * 1.4, s * 0.8, r.uniform(0, 3))
            c.set_source_rgba(*hexc(r.choice(("#fff6df", "#8d7448", "#a98f60", "#f3e4be", "#c39a6b")))[:3], r.uniform(0.2, 0.6))
            c.fill()
        return sf
    return _cached("water", build)
