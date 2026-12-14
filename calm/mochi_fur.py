"""Mochi asleep, curled up, with real fur: the painted Mochi of the calm videos (the Shorts keep characters/mochi.py).
Same cat: cream fur, caramel saddle, cap and tail with a cream tip, pink nose, sea-green eyes.

Her parts are painted once per light (`parts(L)`) and then moved as a puppet: `draw(c, parts, x, y, s, ...)`.
Local px, origin = the middle of her on the ground, y up is negative."""
import math

import cairo
import numpy as np

from calm import paint as P
from engine.core import TAU, clamp, ease, ellipse, hexc, lerp, smooth_path

CW, CH = 1040, 560                    # canvas of every part
OX, OY = 520, 470                     # the origin inside it
CREAM, WARM, CARAMEL, DEEP = P.rgb("#f6ead8"), P.rgb("#ead3b6"), P.rgb("#d9985a"), P.rgb("#b8743c")
PINK = P.rgb("#eea79f")
HEAD = (238, -146)                    # middle of the head
EARS = ((-82, -70), (70, -82))        # their roots, from HEAD
TAIL_N = 24

BODY = [(-398, -70), (-404, -150), (-362, -236), (-268, -300), (-130, -332), (20, -324), (150, -284), (262, -214),
        (326, -124), (312, -44), (250, -4), (40, 4), (-240, 2), (-358, -14)]
HEADP = [(0, -110), (62, -102), (108, -64), (132, -8), (128, 38), (92, 76), (40, 94), (0, 97), (-40, 94), (-94, 76),
         (-132, 38), (-136, -8), (-110, -64), (-62, -102)]


def _at(pts, ox=0, oy=0):
    return lambda c: smooth_path(c, [(OX + ox + x, OY + oy + y) for x, y in pts], closed=True)


def _grid():
    y, x = np.mgrid[0:CH, 0:CW].astype(np.float32)
    return x - OX, y - OY


def _soft(x, y, cx, cy, rx, ry, edge=0.35, rot=0.0):
    """A soft-edged oval patch, 1 inside, 0 outside."""
    ca, sa = math.cos(rot), math.sin(rot)
    u, v = ((x - cx) * ca + (y - cy) * sa) / rx, (-(x - cx) * sa + (y - cy) * ca) / ry
    return 1 / (1 + np.exp(np.clip((np.hypot(u, v) - 1) / edge * 4, -40, 40)))


def _mix(a, b, k):
    return a * (1 - k[..., None]) + b * k[..., None]


def _body(L):
    x, y = _grid()
    m = P.mask(CH, CW, _at(BODY))
    haunch = P.mask(CH, CW, lambda c: ellipse(c, OX - 236, OY - 112, 150, 124, -0.15))
    wob = P.noise(CH, CW, 60, 60, 3) * 0.10
    al = np.broadcast_to(CREAM, (CH, CW, 3)) * 1.0
    al = _mix(al, WARM, np.clip((y + 150) / 170, 0, 1) * 0.55)                            # warmer underneath
    saddle = np.clip(_soft(x + wob * 300, y + wob * 200, -120, -330, 250, 118, 0.22) + _soft(x, y, -385, -165, 88, 120, 0.3), 0, 1)
    al = _mix(al, CARAMEL * (1 + 0.10 * P.noise(CH, CW, 18, 60, 4))[..., None], saddle * 0.94)
    stripes = np.clip(np.sin((x + y * 0.35) / 25 + wob * 14) - 0.35, 0, 1) * saddle * np.clip(1 - (y + 330) / 120, 0, 1)
    al = _mix(al, DEEP, stripes * 0.55)
    bump = P.gauss(haunch, 26) * 34 + P.noise(CH, CW, 46, 70, 5) * 2.2
    col = P.light(al, P.normals(m, (10, 34, 80), 1.15, bump), L)
    crease = np.clip(P.gauss(m - haunch * m, 12) * haunch, 0, 1)
    col *= (1 - 0.30 * crease * np.clip((x + 190) / 110, 0, 1))[..., None]                 # fold in front of the thigh
    col *= (1 - 0.42 * np.clip((y + 62) / 66, 0, 1) ** 1.6)[..., None]                     # darker where she meets the blanket
    # the head's shadow on her shoulder
    hs = P.gauss(P.mask(CH, CW, _at([(a * 1.02, b * 1.02) for a, b in HEADP], HEAD[0] - 16, HEAD[1] + 12)), 20)
    col *= (1 - 0.50 * hs)[..., None]

    def flow(px, py):             # back from the shoulders, over the rump and down
        u, v = (px - OX + 40) / 390, (py - OY + 40) / 300
        return np.arctan2(-u * 0.9 + 0.25, v - 0.15)
    return P.sprite(*P.hairs(col, m, flow, 42000, (10, 24), (0.7, 1.5), 11, jitter=0.07))


def _tail(L, k):
    """k 0..1: the tip lifted."""
    path = [(-318, -196), (-384, -138), (-402, -68), (-356, -22), (-262, -12), (-150, -14), (-50, -22), (26, -34 - 20 * k), (70, -54 - 58 * k)]
    pts = []
    n = 60
    for i in range(n + 1):
        u = i / n * (len(path) - 1)
        j = min(int(u), len(path) - 2)
        f = u - j
        p0, p1, p2, p3 = path[max(0, j - 1)], path[j], path[j + 1], path[min(len(path) - 1, j + 2)]
        pts.append(tuple(0.5 * ((2 * p1[q]) + (-p0[q] + p2[q]) * f + (2 * p0[q] - 5 * p1[q] + 4 * p2[q] - p3[q]) * f * f
                                + (-p0[q] + 3 * p1[q] - 3 * p2[q] + p3[q]) * f ** 3) for q in (0, 1)))
    rad = [lerp(37, 29, i / n) * (1 if i < n - 4 else (1 - 0.10 * (i - n + 4))) for i in range(n + 1)]
    paths = [(lambda c, i=i: (c.new_path(), c.arc(OX + pts[i][0], OY + pts[i][1], rad[i], 0, TAU))) for i in range(n + 1)]
    m = P.mask(CH, CW, *paths)
    x, y = _grid()
    q = np.array(pts, np.float32)
    ds = np.stack([np.hypot(x[::4, ::4] - a, y[::4, ::4] - b) for a, b in q])              # nearest point along the tail
    near = np.repeat(np.repeat(ds.argmin(0), 4, 0), 4, 1)[:CH, :CW].astype(np.float32)
    near = P.gauss(near, 4)
    al = np.broadcast_to(CARAMEL, (CH, CW, 3)) * 1.0
    al = _mix(al, DEEP, np.clip(np.sin(near * 0.62) - 0.3, 0, 1) * 0.5 * np.clip((50 - near) / 8, 0, 1))
    al = _mix(al, CREAM, np.clip((near - 51) / 4, 0, 1))
    col = P.light(al, P.normals(m, (7, 18), 1.5), L)
    tang = np.gradient(q, axis=0)
    ang = np.arctan2(tang[:, 1], tang[:, 0])

    def flow(px, py):
        return ang[np.clip(near[np.clip(py, 0, CH - 1).astype(int), np.clip(px, 0, CW - 1).astype(int)], 0, n).astype(int)]
    col, a = P.hairs(col, m, flow, 13000, (11, 23), (0.7, 1.5), 12, jitter=0.07, spread=0.26)
    return P.sprite(col, a * np.clip((near - 4) / 11, 0, 1))             # its root melts into her rump


def _ear(L, i):
    """One ear, drawn around its root at the middle of a small canvas."""
    S = 260
    side = -1 if i == 0 else 1
    tip = (side * 34, -92)

    def outer(c):
        c.move_to(130 - 50, 130 + 22)
        c.curve_to(130 + tip[0] - 34, 130 - 50, 130 + tip[0] - 10, 130 + tip[1], 130 + tip[0], 130 + tip[1])
        c.curve_to(130 + tip[0] + 12, 130 + tip[1] + 4, 130 + tip[0] + 30, 130 - 44, 130 + 50, 130 + 22)
        c.close_path()

    def inner(c):
        k = 0.66
        c.save()
        c.translate(130, 130 + 16)
        c.scale(k, k * 1.02)
        c.translate(-130 + side * 3, -130 - 12)
        outer(c)
        c.restore()
    m, mi = P.mask(S, S, outer), P.gauss(P.mask(S, S, inner), 3.5)
    al = np.broadcast_to(CARAMEL, (S, S, 3)) * 1.0
    al = _mix(al, PINK, mi * 0.92)
    n = P.normals(m, (8, 24), 1.1, -P.gauss(mi, 8) * 16)
    L2 = dict(L, rim=tuple(P.rgb(L["rim"]) * 1.2))
    col = P.light(al, n, L2)
    col += (P.rgb(L["sky"]) * np.array([0.5, 0.28, 0.25]) * 0.55) * mi[..., None]           # light through the thin skin
    col *= (1 - 0.35 * np.clip((np.mgrid[0:S, 0:S][0] - 110) / 50, 0, 1))[..., None]

    def flow(px, py):
        return np.arctan2(py * 0 - 1.0, (px - 130) * 0.010 + side * 0.36)
    col, a = P.hairs(col, m, flow, 2200, (7, 14), (0.7, 1.3), 20 + i, jitter=0.07)
    s = P.sprite(col, a)
    c = cairo.Context(s)                # pale tufts from the inner corner
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    rg = np.random.default_rng(30 + i)
    lum = float(np.mean(P.rgb(L["amb"]) + P.rgb(L["key"]) * 0.5 + P.rgb(L["sky"]) * 0.5))
    for _ in range(46):
        x0 = 130 - side * rg.uniform(4, 36)
        q = rg.uniform(26, 58)
        a0 = -math.pi / 2 + side * rg.uniform(0.1, 0.65)
        c.move_to(x0, 150)
        c.curve_to(x0, 150 - q * 0.5, x0 + math.cos(a0) * q * 0.6, 150 + math.sin(a0) * q * 0.8, x0 + math.cos(a0) * q, 150 + math.sin(a0) * q)
        c.set_source_rgba(*np.clip(CREAM * lum * 1.1, 0, 1), 0.38)
        c.set_line_width(1.3)
        c.stroke()
    return s


def _head(L):
    x, y = _grid()
    hx, hy = x - HEAD[0], y - HEAD[1]
    m = P.mask(CH, CW, _at(HEADP, *HEAD))
    al = np.broadcast_to(CREAM, (CH, CW, 3)) * 1.0
    wob = P.noise(CH, CW, 26, 26, 8) * 7
    cap = np.clip(_soft(hx + wob, hy + wob, -66, -78, 74, 66, 0.22, 0.4) + _soft(hx + wob, hy + wob, 70, -80, 68, 60, 0.22, -0.4), 0, 1)
    al = _mix(al, CARAMEL, cap * 0.95)
    stripes = np.clip(np.cos(hx / 8.5) - 0.2, 0, 1) * _soft(hx, hy, 0, -86, 34, 32, 0.4)
    al = _mix(al, DEEP, stripes * 0.55)
    muzzle = _soft(hx, hy, 0, 46, 54, 34, 0.5)
    al = _mix(al, P.rgb("#fffaf2"), muzzle * 0.9)
    for sx in (-1, 1):
        al = _mix(al, P.rgb("#f2a08f"), _soft(hx, hy, sx * 84, 34, 30, 19, 0.9) * 0.55)     # cheeks
    bump = (_soft(hx, hy, -19, 47, 24, 19, 0.5) + _soft(hx, hy, 19, 47, 24, 19, 0.5)) * 9 + _soft(hx, hy, 0, 8, 22, 40, 0.8) * 6
    bump -= (_soft(hx, hy, -58, 6, 34, 15, 0.8) + _soft(hx, hy, 58, 6, 34, 15, 0.8)) * 4
    col = P.light(al, P.normals(m, (9, 26, 52), 1.05, bump), L)
    col *= (1 - 0.30 * np.clip((hy - 50) / 50, 0, 1) ** 1.5)[..., None]

    def flow(px, py):              # out from the nose
        u, v = px - OX - HEAD[0], py - OY - HEAD[1] - 22
        return np.arctan2(v - 14, u)
    col, a = P.hairs(col, m, flow, 18000, (7, 16), (0.6, 1.3), 13, jitter=0.05, alpha=0.65)
    s = P.sprite(col, a)
    c = cairo.Context(s)
    c.translate(OX + HEAD[0], OY + HEAD[1])
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    dark = hexc("#6b4432")
    g = cairo.LinearGradient(0, 20, 0, 38)                 # nose
    lit = np.clip(P.rgb("#e98a88") * (P.rgb(L["amb"]) + P.rgb(L["sky"]) * 0.7 + P.rgb(L["key"]) * 0.6), 0, 1)
    g.add_color_stop_rgb(0, *np.clip(lit * 1.18, 0, 1))
    g.add_color_stop_rgb(1, *(lit * 0.80))
    c.move_to(-12, 24)
    c.curve_to(-7, 19, 7, 19, 12, 24)
    c.curve_to(12, 30, 5, 36, 0, 37)
    c.curve_to(-5, 36, -12, 30, -12, 24)
    c.set_source(g)
    c.fill()
    ellipse(c, -4, 24, 3.6, 1.7, -0.2)
    c.set_source_rgba(1, 1, 1, 0.55)
    c.fill()
    c.move_to(0, 37)
    c.line_to(0, 44)
    c.move_to(0, 44)
    c.curve_to(-3, 53, -17, 54, -22, 46)
    c.move_to(0, 44)
    c.curve_to(3, 53, 17, 54, 22, 46)
    c.set_source_rgba(*dark[:3], 0.72)
    c.set_line_width(2.5)
    c.stroke()
    for sx in (-1, 1):                                     # whisker dots
        for dx, dy in ((26, 40), (33, 46), (25, 50)):
            c.arc(sx * dx, dy, 1.5, 0, TAU)
            c.set_source_rgba(*dark[:3], 0.4)
            c.fill()
    return s


PAWS = ((291, -3, 1), (183, 1, -1))       # middle of each front paw on the ground, which way it leans


def _paws(L):
    """Two round front paws tucked under her chin, seen from the front: a soft wrist and four toes each."""
    out, oa = np.zeros((CH, CW, 3), np.float32), np.zeros((CH, CW), np.float32)
    x, y = _grid()
    chin = P.gauss(P.mask(CH, CW, _at(HEADP, HEAD[0], HEAD[1] + 5)), 9)
    for k, (px, py, lean) in enumerate(PAWS):
        toes = [(px + dx + lean * 2, py - 17 + dy, rx, ry) for dx, dy, rx, ry in ((-32, -5, 19, 18), (-12, -1, 19, 19), (12, -1, 19, 19), (32, -5, 19, 18))]
        wrist = lambda c: smooth_path(c, [(OX + px + a, OY + py + b) for a, b in (
            (-30, -72), (30, -72), (43, -46), (50, -20), (36, -4), (0, 0), (-36, -4), (-50, -20), (-43, -46))], closed=True)
        pads = [lambda c, q=q: ellipse(c, OX + q[0], OY + q[1], q[2], q[3]) for q in toes]
        m = P.mask(CH, CW, wrist, *pads)
        bump, cleft = np.zeros((CH, CW), np.float32), np.zeros((CH, CW), np.float32)
        for q in toes:                                                # each toe is its own little cushion
            bump += np.sqrt(np.clip(1 - ((x - q[0]) / (q[2] * 1.12)) ** 2 - ((y - q[1]) / (q[3] * 1.25)) ** 2, 0, 1)) * 5
        for q0, q1 in zip(toes, toes[1:]):
            cx = (q0[0] + q1[0]) / 2
            cleft += np.exp(-((x - cx - (y - py + 8) * (cx - px) * 0.006) / 2.1) ** 2) * np.clip((y - (py - 24)) / 12, 0, 1)
        al = np.broadcast_to(P.rgb("#fbf1e2"), (CH, CW, 3)) * 1.0
        col = P.light(al, P.normals(m, (5, 14, 26), 1.0, P.gauss(bump, 2)), L)
        col *= (1 - 0.30 * np.clip(cleft, 0, 1))[..., None]
        col *= (1 - 0.52 * chin)[..., None]                           # under the chin it is dark
        col *= (1 - 0.22 * np.clip((y - py + 10) / 14, 0, 1) ** 1.5)[..., None]
        if out.any():                                                 # soft shadow on the paw behind
            out *= (1 - 0.35 * P.gauss(m, 6))[..., None]
        c_, a_ = P.hairs(col, m, lambda hx, hy: np.full(len(hx), math.pi / 2) + (hx - OX - px) * -0.010, 5200, (2.5, 5.0), (0.5, 1.0), 40 + k,
                         jitter=0.04, spread=0.35, alpha=0.6)
        out, oa = P.over(out, oa, c_, a_)
    return P.sprite(out, oa)


def parts(L):
    """Everything that does not depend on the pose, by name. Tail frames are made when asked for (`tail`)."""
    return {"body": _body(L), "head": _head(L), "ear0": _ear(L, 0), "ear1": _ear(L, 1), "paws": _paws(L), "tail0": _tail(L, 0.0)}


def tail(L, i):
    return _tail(L, i / (TAIL_N - 1))


def _eyes(c, open_, L):
    for sx in (-1, 1):
        x, y, w = sx * 57, 4, 23
        if open_ > 0.06:                # a sleepy eye: the upper lid only ever comes half way up
            h = 25 * open_
            c.save()
            c.move_to(x - w, y + 4)
            c.curve_to(x - w * 0.6, y + 4 - h * 1.3, x + w * 0.6, y + 4 - h * 1.3, x + w, y + 4)
            c.curve_to(x + w * 0.6, y + 17, x - w * 0.6, y + 17, x - w, y + 4)
            c.close_path()
            c.clip()
            g = cairo.RadialGradient(x - 3, y, 2, x, y, 24)
            g.add_color_stop_rgb(0, *hexc("#9fe0c6")[:3])
            g.add_color_stop_rgb(1, *hexc("#3f8f7a")[:3])
            c.set_source(g)
            c.paint()
            ellipse(c, x, y + 1, 10, 15)
            c.set_source_rgb(0.07, 0.05, 0.05)
            c.fill()
            c.arc(x - 6, y - 5, 4.6, 0, TAU)
            c.set_source_rgba(1, 1, 1, 0.95)
            c.fill()
            g = cairo.LinearGradient(0, y + 4 - h, 0, y + 10)
            g.add_color_stop_rgba(0, 0.1, 0.05, 0.05, 0.55)
            g.add_color_stop_rgba(1, 0.1, 0.05, 0.05, 0)
            c.set_source(g)
            c.paint()
            c.restore()
        top = y + 4 - 25 * open_ * 0.98 if open_ > 0.06 else y + 14     # the lid line: a soft, tapering curve
        c.move_to(x - w, y + 3)
        c.curve_to(x - w * 0.55, top + 1.5, x + w * 0.55, top + 1.5, x + w, y + 3)
        c.curve_to(x + w * 0.55, top + 6.5, x - w * 0.55, top + 6.5, x - w, y + 3)
        c.close_path()
        c.set_source_rgba(0.28, 0.16, 0.12, 0.92)
        c.fill()


def _whiskers(c, sway, bright):
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for sx in (-1, 1):
        for k, (ex, ey) in enumerate(((128, 22), (138, 46), (122, 70))):
            x0, y0 = sx * 29, 42 + k * 5
            ey += sway * (2 + k)
            for j in range(12):         # tapering
                u0, u1 = j / 12, (j + 1) / 12
                f = lambda u: (lerp(x0, sx * ex, u), lerp(y0, ey, u) - 14 * math.sin(math.pi * u * 0.8) * (1 - k * 0.35))
                c.move_to(*f(u0))
                c.line_to(*f(u1))
                c.set_source_rgba(bright, bright, bright * 0.96, 0.75 * (1 - 0.75 * u0))
                c.set_line_width(2.1 * (1 - 0.75 * u0))
                c.stroke()


def draw(c, p, L, x, y, s, t=0.0, breathe=0.0, ears=(0.0, 0.0), tail_img=None, open_=0.0, nudge=0.0):
    """p = parts(L). breathe -1..1, ears = twitch of each ear, open_ 0..1 a sleepy peek, nudge 0..1 the head lifts a bit."""
    def put(img, ox=OX, oy=OY, a=1.0):
        c.set_source_surface(img, -ox, -oy)
        c.get_source().set_filter(cairo.FILTER_GOOD if s < 1 else cairo.FILTER_BILINEAR)
        c.paint_with_alpha(a)
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.save()                                              # the body swells with each breath
    c.scale(1 + 0.004 * breathe, 1 + 0.017 * breathe)
    put(p["body"])
    c.restore()
    put(p["paws"])
    c.save()
    c.translate(HEAD[0], HEAD[1] + 60)
    c.rotate(0.006 * breathe - 0.045 * nudge)
    c.translate(0, -60 - 1.8 * breathe - 9 * nudge)
    for i, (ex, ey) in enumerate(EARS):
        c.save()
        c.translate(ex, ey)
        c.rotate((-0.16 if i == 0 else 0.16) + 0.22 * ears[i])
        put(p[f"ear{i}"], 130, 130)
        c.restore()
    c.save()
    c.translate(-HEAD[0], -HEAD[1])
    put(p["head"])
    c.restore()
    _eyes(c, clamp(open_), L)
    _whiskers(c, 0.5 * breathe + 2 * nudge, clamp(0.55 + float(np.mean(P.rgb(L["key"]))) * 0.4 + float(np.mean(P.rgb(L["sky"]))) * 0.3))
    c.restore()
    put(tail_img or p["tail0"])
    c.restore()


def twitch(t, t0, dur=0.55):
    u = (t - t0) / dur
    return math.sin(u * TAU * 1.5) * (1 - u) if 0 < u < 1 else 0.0


def flick(t, t0, up=1.1, hold=0.7, down=1.8):
    """Tail tip: up, a pause, down. 0..1"""
    return ease((t - t0) / up) * (1 - ease((t - t0 - up - hold) / down))
