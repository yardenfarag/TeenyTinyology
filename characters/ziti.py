"""ZITI: a nodule worm (Oesophagostomum stephanostomum, male) from a chimpanzee's gut. Clingy, comfortable, hard to move.

Must-haves: a round, smooth, ivory thread, no segments; a small swollen collar behind the blunt mouth end, which holds on to the
gut wall; a brown gut line showing through the middle; a tail that ends in a small umbrella-like fan (males have it).
Really about 2 cm long and 25 times longer than wide; drawn stouter so his face can be seen.

draw(c, st, pts, w, ...)   pts = any line of points, HEAD FIRST; w = thickness. The face stays upright whichever way he lies.
  blink 0..1 · look (x, y) · mood -1 worried .. 1 content · hold 0..1 mouth pressed on whatever he holds · seed for the others
wave(x, y, length, t, ang, amp)   a wriggling line of points starting at the head
draw_young(c, st, x, y, s, t)     the thread-thin young worm that is swallowed with plants (no face)
"""
import math

import cairo

from engine.core import Palette, clamp, ellipse, hexc, lerp, shade, smooth_path

BODY = Palette("#fff6e0", "#fffdf5", "#ecd3a4", "#6d4a26")
OTHERS = [Palette("#f8ecd0", "#fdf7e8", "#dcc190", "#6d4a26"), Palette("#fbeedb", "#fff8ee", "#e2c4a2", "#6d4a26"),
          Palette("#f2e6c8", "#fbf3df", "#d3b684", "#6d4a26")]
GUTLINE = hexc("#a5744a")
INK = hexc("#2a1a10")


def wave(x, y, length=300, t=0.0, ang=0.0, amp=26.0, turns=1.4, n=16):
    """The head stays put at (x, y); the wriggle grows toward the tail."""
    out = []
    for i in range(n):
        u = i / (n - 1)
        a = amp * min(1.0, u * 2.2) * math.sin(turns * math.tau * u - t * 3.0)
        d = length * u
        out.append((x + math.cos(ang) * d - math.sin(ang) * a, y + math.sin(ang) * d + math.cos(ang) * a))
    return out


def _resample(pts, n=48):
    fine = []
    m = len(pts)
    for i in range(m - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, m - 1)]
        for j in range(12):
            t = j / 12
            fine.append(tuple(0.5 * (2 * p1[k] + (p2[k] - p0[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t
                                     + (3 * p1[k] - p0[k] - 3 * p2[k] + p3[k]) * t ** 3) for k in (0, 1)))
    fine.append(tuple(pts[-1]))
    acc = [0.0]
    for a, b in zip(fine, fine[1:]):
        acc.append(acc[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    out, j = [], 0
    for i in range(n):
        d = acc[-1] * i / (n - 1)
        while j < len(acc) - 2 and acc[j + 1] < d:
            j += 1
        k = clamp((d - acc[j]) / ((acc[j + 1] - acc[j]) or 1))
        out.append((lerp(fine[j][0], fine[j + 1][0], k), lerp(fine[j][1], fine[j + 1][1], k)))
    return out


def _width(u):
    """Thickness along the body: blunt mouth, collar, neck, stout middle, thin tail."""
    head = 1.20 * math.exp(-(abs(u - 0.060) / 0.082) ** 3)
    body = min(1.0, 0.84 + 0.9 * u) * (1 - 0.84 * clamp((u - 0.66) / 0.34) ** 1.5)
    return max(head, body) * (0.62 + 0.38 * math.sqrt(min(1.0, u / 0.045)))


def _line(c, pts, w, col, a=1.0):
    smooth_path(c, pts)
    c.set_source_rgba(col[0], col[1], col[2], a)
    c.set_line_width(w)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.stroke()


def draw(c, st, pts, w=30.0, face=True, blink=0.0, look=(0.0, 0.0), mood=0.4, hold=0.0, seed=0):
    pal = BODY if seed == 0 else OTHERS[seed % 3]
    p = _resample(pts)
    n = len(p)
    nor = []
    for i in range(n):
        a, b = p[max(i - 4, 0)], p[min(i + 4, n - 1)]
        ln = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        nor.append((-(b[1] - a[1]) / ln, (b[0] - a[0]) / ln))
    side = lambda v: [(p[i][0] + nor[i][0] * _width(i / (n - 1)) * w * v, p[i][1] + nor[i][1] * _width(i / (n - 1)) * w * v) for i in range(n)]
    tx, ty = p[-1]
    a = math.atan2(p[-1][1] - p[-3][1], p[-1][0] - p[-3][0])
    fan = [(tx - math.cos(a) * w * 0.25, ty - math.sin(a) * w * 0.25)]           # the tail fan, behind the body
    for k in range(5):
        q = a + (k - 2) * 0.46
        rr = w * 0.50
        fan.append((tx + math.cos(q) * rr, ty + math.sin(q) * rr))
    st.part(c, lambda cc: smooth_path(cc, fan, closed=True), pal, tx, ty, w * 0.6, 9 + seed, 0.95)
    for k in range(5):
        _line(c, [(tx, ty), fan[k + 1]], max(1.2, w * 0.05), pal.line, 0.45)
    L, R = side(0.5), side(-0.5)
    path = lambda cc: smooth_path(cc, L + R[::-1], closed=True)
    st.part(c, path, pal, *p[n // 2], w * 1.6, 3 + seed)
    c.save()
    path(c)
    c.clip()
    _line(c, side(0.34)[2:-2], w * 0.26, pal.dark, 0.35)     # round body: shade on one side, light on the other
    _line(c, side(-0.24)[2:-3], w * 0.15, pal.light, 0.9)
    _line(c, side(0.06)[8:-3], w * 0.17, GUTLINE, 0.38)
    c.restore()
    i = 5                                                    # crease behind the collar
    _line(c, [L[i + 1], (p[i + 2][0], p[i + 2][1]), R[i + 1]], max(1.4, w * 0.06), pal.line, 0.45)
    if hold > 0:
        hx, hy = p[0]
        a0 = math.atan2(p[0][1] - p[2][1], p[0][0] - p[2][0])
        for k in (-1, 0, 1):                                 # the tiny crown of the mouth pressed on
            q = a0 + k * 0.6
            _line(c, [(hx, hy), (hx + math.cos(q) * w * 0.13 * hold, hy + math.sin(q) * w * 0.13 * hold)], w * 0.10, pal.line, 0.8)
    if face and st.faces:
        fx, fy = p[3]
        r = w * 0.17
        for m in (-1, 1):
            ex, ey = fx + m * w * 0.27, fy - w * 0.10
            if blink > 0.6:
                _line(c, [(ex - r, ey), (ex, ey + r * 0.6), (ex + r, ey)], w * 0.07, INK)
            else:
                st.eye(c, ex, ey, r, 1 - blink, look)
        if mood < 0:
            for m in (-1, 1):
                _line(c, [(fx + m * w * 0.40, fy - w * 0.36), (fx + m * w * 0.18, fy - w * (0.36 + 0.12 * -mood))], w * 0.06, INK, 0.85)
        st.blush(c, fx - w * 0.44, fy + w * 0.14, w * 0.10, 0.45)
        st.blush(c, fx + w * 0.44, fy + w * 0.14, w * 0.10, 0.45)
        k = 1.0 if mood >= 0 else -0.8
        st.smile(c, fx, fy + w * (0.17 if mood >= 0 else 0.24), w * 0.26, k=k)
    return p


def draw_young(c, st, x, y, s=1.0, t=0.0, ang=0.0):
    pts = wave(x, y, 64 * s, t, ang, 8 * s, 1.1, 10)
    _line(c, pts, 8.5 * s, BODY.line, 0.9)
    _line(c, pts, 5.0 * s, BODY.base)
