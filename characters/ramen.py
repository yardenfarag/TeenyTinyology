"""RAMEN — a Texas blind snake (Rena dulcis, male). Looks like a shiny earthworm: pinkish brown, as thin as a shoelace, the same
thickness from head to tail. Wriggly, easily startled, completely at home in a mess.

Must-haves (checked against five photos of the species):
  1. Same thickness all along, no neck; a round blunt head and an equally blunt tail with one tiny spine at its tip.
  2. Glossy, smooth, even scales in neat rows all the way round, so he shines along the back. NO rings like an earthworm.
  3. Pinkish brown to reddish brown above, paler and pinker below.
  4. Eyes are only two small dark dots UNDER clear scales (he can tell light from dark). Tiny mouth under the snout.
  5. Moves in smooth, tight S-bends; ties himself in knots when he is picked up.

draw(c, st, pts, w, ...)     pts = points along him, HEAD FIRST; w = his half-thickness in px. look, happy -1..1, gape 0..1, eyes.
wave(...)                    points of a crawling snake: head at (x, y), heading `ang`, S-bends that travel back along him
on_path(path, d, length)     points of him lying along a path (list of points), head at distance d
TRUE SIZE on Chestnut's scale (1 unit = 0.5 mm): 400 long, half-thickness 4.5 (`LEN`, `HALF`). Up close, keep length : half-thickness
near 89 : 1 or let part of him run out of the picture or into the mess.
"""
import math

import cairo

from characters.papaya import _ccw, _fill, _lin, _path, _rad, _spline, _stroke, _tube
from engine.core import TAU, clamp, hexc, lerp, mix, rng

NAME = "Ramen"
SPECIES = "Texas blind snake"
LEN, HALF = 400.0, 4.5

INK = hexc("#3d1f1c")
BACK = hexc("#b5695a")
BACK_D = hexc("#7f3f38")
BELLY = hexc("#f0bba6")
SHINE = hexc("#ffe9dc")
EYE = hexc("#2a1517")


def wave(x, y, ang, length, amp, waves, phase, n=90, ramp=0.18):
    """Head at (x, y) looking along `ang`; the body trails behind in `waves` S-bends of height amp. phase moves the bends."""
    ca, sa = math.cos(ang), math.sin(ang)
    raw = []
    for i in range(n):
        u = i / (n - 1)
        a = amp * clamp(u / ramp + 0.15) * math.sin(TAU * waves * u - phase)
        raw.append((-length * u, a))
    y0 = raw[0][1]
    return [(x + px * ca - (py - y0) * sa, y + px * sa + (py - y0) * ca) for px, py in raw]


def _resample(pts, n):
    seg = [0.0]
    for p, q in zip(pts, pts[1:]):
        seg.append(seg[-1] + math.dist(p, q))
    tot, out, j = seg[-1], [], 0
    for i in range(n):
        d = tot * i / (n - 1)
        while j < len(seg) - 2 and seg[j + 1] < d:
            j += 1
        L = seg[j + 1] - seg[j]
        f = (d - seg[j]) / L if L > 1e-6 else 0.0
        out.append((lerp(pts[j][0], pts[j + 1][0], f), lerp(pts[j][1], pts[j + 1][1], f)))
    return out, tot


def on_path(path, d, length, n=90):
    """He lies along `path`, head at distance d from its start, his body behind him. Before the start he is bunched up there."""
    seg = [0.0]
    for p, q in zip(path, path[1:]):
        seg.append(seg[-1] + math.dist(p, q))

    def at(u):
        u = clamp(u, 0.0, seg[-1])
        for j in range(len(seg) - 1):
            if u <= seg[j + 1]:
                L = seg[j + 1] - seg[j] or 1.0
                f = (u - seg[j]) / L
                return lerp(path[j][0], path[j + 1][0], f), lerp(path[j][1], path[j + 1][1], f)
        return path[-1]
    return [at(d - length * i / (n - 1)) for i in range(n)]


def draw(c, st, pts, w, look=(0.0, 0.0), happy=0.6, gape=0.0, eyes=True, blink=False, head=True, tail=True, shadow=0.0, scales=True, alpha=1.0, turn=0.0, other=None):
    """pts head first. turn = how the face is rolled (-1..1). other = a colour laid over him (some other blind snake)."""
    n = int(clamp(math.dist(pts[0], pts[-1]) / max(w, 1) * 1.2 + 90, 90, 220))
    q, tot = _resample(_spline(pts, 3) if len(pts) < 40 else pts, n)
    if tot < 2 * w:
        return
    c.save()
    if alpha < 1 or other:
        c.push_group()
    ol = max(1.6, w * 0.20)
    q_full = q
    cut_h, cut_t = (w * 1.12 if head else 0.0), (w * 0.95 if tail else 0.0)      # the two ends are round caps, drawn as such
    ds = tot / (n - 1)
    ih, it = int(math.ceil(cut_h / ds)), int(math.ceil(cut_t / ds))
    if n - ih - it < 4:
        return
    q = q[ih:n - it] if it else q[ih:]
    n = len(q)
    wid = [w * (lerp(0.93, 1.0, clamp(i * ds / (3 * w))) if head else 1.0) * (lerp(0.90, 1.0, clamp((n - 1 - i) * ds / (4 * w))) if tail else 1.0) for i in range(n)]
    if shadow > 0:
        c.save()
        c.translate(0, w * 0.9)
        _stroke(c, q, w * 2.0, (0.08, 0.04, 0.03), shadow)
        c.restore()
    if tail:                                                  # a blunt end with one tiny spine
        (x0, y0), (x1, y1) = q[-3], q_full[-1]
        L = math.hypot(x1 - x0, y1 - y0) or 1
        dx, dy = (x1 - x0) / L, (y1 - y0) / L
        tx, ty = q[-1]
        _stroke(c, [(tx + dx * w * 0.9, ty + dy * w * 0.9), (tx + dx * w * 1.45, ty + dy * w * 1.45)], max(1.4, w * 0.24), INK, 1)
        _cap(c, tx, ty, wid[-1], dx, dy, ol, 1.0)
    # drawn from the tail forward in short pieces, so his own bends cross properly
    step = 6
    for a in range(n - 1, 0, -step):
        b = max(0, a - step)
        lo, hi = max(0, b - 1), min(n, a + 2)
        part, pw = q[lo:hi], wid[lo:hi]
        if len(part) < 2:
            continue
        _path(c, _tube(part, [v + ol for v in pw]))
        c.set_source_rgba(*INK[:3], 1)
        c.fill()
        _skin(c, q, wid, max(0, b - 2), min(n, a + 4), w, n, scales, ds)
    if head:
        (x0, y0), (x1, y1) = q[min(2, n - 1)], q_full[0]
        L = math.hypot(x1 - x0, y1 - y0) or 1
        _cap(c, q[0][0], q[0][1], wid[0], (x1 - x0) / L, (y1 - y0) / L, ol, 1.14)
        _skin(c, q, wid, 0, min(n, 4), w, n, False, ds)
    if eyes and head:
        _face(c, q_full, w, ds, look, happy, gape, blink, turn)
    if alpha < 1 or other:
        if other:
            c.set_operator(cairo.OPERATOR_ATOP)
            c.set_source_rgba(other[0], other[1], other[2], 0.42)
            c.paint()
            c.set_operator(cairo.OPERATOR_OVER)
        c.pop_group_to_source()
        c.paint_with_alpha(alpha)
    c.restore()


def _cap(c, x, y, r, dx, dy, ol, k):
    """A round end (k = how far it is drawn out forwards)."""
    c.save()
    c.translate(x, y)
    c.rotate(math.atan2(dy, dx))
    c.scale(k, 1)
    c.arc(0, 0, r + ol, -math.pi / 2 - 0.35, math.pi / 2 + 0.35)
    c.set_source_rgba(*INK[:3], 1)
    c.fill()
    c.restore()
    c.save()
    c.translate(x, y)
    c.rotate(math.atan2(dy, dx))
    c.scale(k, 1)
    c.arc(-0.5, 0, r, -math.pi / 2 - 0.1, math.pi / 2 + 0.1)
    c.restore()
    s = clamp(abs(dx) * 1.7)
    c.set_source(_lin((x, y - r), (x, y + r), [(0, mix(BACK, BACK_D, 0.6 * s), 1), (0.22, mix(BACK, BACK_D, 0.4 * s), 1), (0.30, mix(BACK, SHINE, 0.45 * s), 1), (0.42, BACK, 1), (0.68, BACK, 1), (0.82, mix(BACK, BELLY, s), 1), (1, mix(BACK, BELLY, s), 1)]))
    c.fill()


def _skin(c, q, wid, lo, hi, w, n, scales, ds):
    part, pw = q[lo:hi], wid[lo:hi]
    nrm, sid = [], []
    for i in range(lo, hi):
        a, b = q[max(0, i - 1)], q[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L, dx / L
        nrm.append((nx, ny))
        sid.append(clamp(-ny * 1.7, -1.0, 1.0))               # which side is up on the page (light comes from above): 0 = he runs straight up or down
    j = len(part) - (1 if hi < n and len(part) > 4 else 0)    # the ground colour stops one step short of the stripes: no seam between pieces
    _path(c, _tube(part[:j], pw[:j]))
    c.set_source_rgba(*BACK[:3], 1)
    c.fill()

    def band(off, half, col, a):                              # a stripe that thins out where he turns
        pts = [(p[0] + m[0] * v * off * s, p[1] + m[1] * v * off * s) for p, m, v, s in zip(part, nrm, pw, sid)]
        _path(c, _tube(pts, [max(0.05, v * half * abs(s)) for v, s in zip(pw, sid)]))
        c.set_source_rgba(col[0], col[1], col[2], a)
        c.fill()

    def line(off, width, col, a):
        pts = [(p[0] + m[0] * v * off * s, p[1] + m[1] * v * off * s) for p, m, v, s in zip(part, nrm, pw, sid)]
        c.move_to(*pts[0])
        for p in pts[1:]:
            c.line_to(*p)
        c.set_line_cap(cairo.LINE_CAP_BUTT)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.set_source_rgba(col[0], col[1], col[2], a)
        c.set_line_width(width)
        c.stroke()
    m = min(pw) / w
    band(-0.58, 0.40, mix(BACK, BELLY, 0.45), 1.0)
    band(-0.72, 0.26, BELLY, 1.0)
    band(0.74, 0.24, mix(BACK, BACK_D, 0.6), 1.0)
    if scales and w > 9:                                      # neat rows of smooth scales
        every = max(1, int(round(w * 0.46 / ds)))
        for i in range(lo, hi):
            if i % every or wid[i] < 0.5 * w:
                continue
            p, (nx, ny), v = q[i], nrm[i - lo], wid[i]
            a, b = q[max(0, i - 1)], q[min(n - 1, i + 1)]
            L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
            tx, ty = (b[0] - a[0]) / L, (b[1] - a[1]) / L
            for k in range(-2, 3):
                o = (k + 0.5 * ((i // every) % 2)) * 0.40
                if abs(o) > 0.9:
                    continue
                x, y = p[0] + nx * v * o, p[1] + ny * v * o
                c.move_to(x - nx * v * 0.2 - tx * v * 0.10, y - ny * v * 0.2 - ty * v * 0.10)
                c.curve_to(x + tx * v * 0.22, y + ty * v * 0.22, x + tx * v * 0.22, y + ty * v * 0.22, x + nx * v * 0.2 - tx * v * 0.10, y + ny * v * 0.2 - ty * v * 0.10)
                c.set_source_rgba(*BACK_D[:3], 0.42)
                c.set_line_width(max(1.0, w * 0.055))
                c.stroke()
    line(0.34, w * 0.22 * m, SHINE, 0.62)
    line(0.36, w * 0.09 * m, (1, 1, 1), 0.75)


def _face(c, q, w, ds, look, happy, gape, blink, turn):
    (hx, hy), (bx, by) = q[0], q[min(len(q) - 1, max(3, int(2 * w / ds)))]
    L = math.hypot(hx - bx, hy - by) or 1
    fx, fy = (hx - bx) / L, (hy - by) / L                     # forward
    nx, ny = -fy, fx
    if ny > 0:
        nx, ny = -nx, -ny                                     # n = up on the page
    cx, cy = hx - fx * w * 1.02, hy - fy * w * 1.02

    def P(f, u):
        return cx + fx * f * w + nx * u * w, cy + fy * f * w + ny * u * w
    c.set_source(_rad(*P(0.2, 0.2), 1, w * 1.3, [(0, mix(BACK, BELLY, 0.55), 0.85), (1, mix(BACK, BELLY, 0.55), 0.0)]))
    c.arc(*P(0.05, 0), w * 0.93, 0, TAU)
    c.fill()
    up = 0.22 + 0.2 * turn
    for f, u, k in ((0.42, up + 0.10, 0.82), (-0.22, up + 0.02, 1.0)):      # two small dark dots under clear scales, the far one ahead
        x, y = P(f, u)
        r = w * 0.205 * k
        if blink:
            _stroke(c, [(x - fx * r, y - fy * r), (x + fx * r, y + fy * r)], max(1.2, w * 0.08), EYE, 1)
            continue
        c.arc(x, y, r * 1.5, 0, TAU)
        c.set_source_rgba(*BELLY[:3], 0.55)
        c.fill()
        c.arc(x + look[0] * r * 0.25, y + look[1] * r * 0.25, r, 0, TAU)
        c.set_source_rgba(*EYE[:3], 1)
        c.fill()
        c.arc(x - r * 0.28, y - r * 0.38, r * 0.36, 0, TAU)
        c.set_source_rgba(1, 1, 1, 0.95)
        c.fill()
    if gape > 0.03:
        x, y = P(0.50, -0.46)
        c.save()
        c.translate(x, y)
        c.rotate(math.atan2(fy, fx))
        c.scale(1, 0.4 + 0.6 * gape)
        c.arc(0, 0, w * 0.30, 0, TAU)
        c.restore()
        c.set_source_rgba(*hexc("#7c2f31")[:3], 1)
        c.fill_preserve()
        c.set_source_rgba(*INK[:3], 1)
        c.set_line_width(max(1.2, w * 0.08))
        c.stroke()
    else:
        a, m, b = P(0.66, -0.26), P(0.22, -0.44 - 0.22 * happy), P(-0.26, -0.30)
        c.move_to(*a)
        c.curve_to(lerp(a[0], m[0], 0.7), lerp(a[1], m[1], 0.9), lerp(b[0], m[0], 0.7), lerp(b[1], m[1], 0.9), *b)
        c.set_source_rgba(*INK[:3], 0.95)
        c.set_line_width(max(1.2, w * 0.095))
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()
    x, y = P(-0.45, -0.12)
    c.arc(x, y, w * 0.20, 0, TAU)
    c.set_source_rgba(1, 0.45, 0.45, 0.35)
    c.fill()


def coil_on(bx, by, r, w, t, length=400.0, turns=2.2, swing=1.0):
    """Wrapped round something thin and upright at (bx, by) (Chestnut's beak) and hanging down on both sides.
    Returns (back, front, whole): pieces to draw behind and in front of it. Head first in `whole`."""
    pts = []
    hang1, hang2 = length * 0.36, length * 0.32
    n1, n2, n3 = 40, 72, 30
    rise = turns * w * 2.55
    for i in range(n1):                                       # the head end: out to one side, then up, waving
        u = 1 - i / n1
        pts.append((bx + r + hang1 * (0.80 * u - 0.10 * math.sin(math.pi * u)) + 9 * u * math.sin(t * 8 + 4 * u) * swing,
                    by - rise / 2 + hang1 * (0.62 * math.sin(math.pi * 0.62 * u) - 0.30 * u * u) + 20 * u * math.sin(t * 5.5 + 3 * u) * swing))
    for i in range(n2):                                       # round and round the beak
        a = TAU * turns * i / n2
        pts.append((bx + r * math.cos(a), by + (i / n2 - 0.5) * rise + r * 0.30 * math.sin(a)))
    ex, ey = pts[-1]
    for i in range(1, n3 + 1):                                # the tail end hangs and lashes
        u = i / n3
        pts.append((ex - 14 * u + 24 * u * math.sin(t * 6.5 - 5.0 * u) * swing, ey + hang2 * u))
    raw = []
    back, front = [], []
    i0, side = 0, True
    for i in range(n2):
        a = (TAU * turns * i / n2) % TAU
        s_ = math.sin(a) >= 0                                 # lower half of each loop passes in front
        if s_ != side:
            raw.append((side, i0, i))
            i0, side = i, s_
    raw.append((side, i0, n2 - 1))
    for sd, a, b in raw:                                      # each half loop reaches a little past the edge, under its neighbour
        (front if sd else back).append(pts[n1 + max(0, a - 3):n1 + min(n2, b + 4)])
    return pts, pts[:n1 + 4], pts[n1 + n2 - 4:], back, front
