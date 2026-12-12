"""Shared marker-drawing blocks for Lessons (the whiteboard in engine/board.py).

The pen that keeps board items in sequence, cell-shaped outlines, arrows, ticks, and the automatic layout checks.
L001 and L002 carry their own older copies of some of these (their files are finished and left alone); new lessons
import from here, never from another lesson.
"""
import math

import numpy as np

from engine import board as B
from engine.core import TAU


# ================================================================ shapes (all return polylines in board coordinates)
def _normals(cl):
    out = []
    for i in range(len(cl)):
        a, b = cl[max(i - 1, 0)], cl[min(i + 1, len(cl) - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy) or 1
        out.append((-dy / d, dx / d))
    return out


def tube(cl, thick, seed=1):
    """Closed outline of a cell of width `thick` around a centre line, with round ends."""
    r = thick / 2
    ns = _normals(cl)
    left = [(p[0] + n[0] * r, p[1] + n[1] * r) for p, n in zip(cl, ns)]
    right = [(p[0] - n[0] * r, p[1] - n[1] * r) for p, n in zip(cl, ns)]

    def cap(p, n, start):
        phi = math.atan2(n[1], n[0]) + (math.pi if start else 0)
        return [(p[0] + r * math.cos(a), p[1] + r * math.sin(a))
                for a in np.linspace(phi, phi - math.pi, max(9, int(thick / 9) + 3))[1:-1]]
    loop = left + cap(cl[-1], ns[-1], False) + right[::-1] + cap(cl[0], ns[0], True) + [left[0], left[1]]
    return B.wobble(loop, seed, 1.0)


def line_cl(cx, cy, length, ang=0.0, n=12):
    ca, sa = math.cos(ang), math.sin(ang)
    return [(cx + (u - 0.5) * length * ca, cy + (u - 0.5) * length * sa) for u in np.linspace(0, 1, n)]


def rod(cx, cy, length, thick, ang=0.0, seed=1):
    """A rod-shaped cell (a capsule), `length` from tip to tip."""
    return tube(line_cl(cx, cy, length - thick, ang), thick, seed)


def oval(cx, cy, rx, ry, ang=0.0, seed=1, start=-2.2, over=0.3, amt=2.0):
    """A hand-drawn ellipse: one loop that overshoots its start a little."""
    ca, sa = math.cos(ang), math.sin(ang)
    pts = []
    for a in np.linspace(start, start + TAU + over, 72):
        x, y = rx * math.cos(a), ry * math.sin(a)
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    return B.wobble(pts, seed, amt)


def blob(cx, cy, r, seed=5, squash=0.85):
    rr = np.random.default_rng(seed)
    pts = [(cx + r * k * math.cos(a), cy + r * k * squash * math.sin(a))
           for a, k in zip(np.linspace(0, TAU, 9)[:-1], rr.uniform(0.82, 1.15, 8))]
    return B.spline(pts, closed=True, n=8)


def box(x0, y0, x1, y1, r=40, seed=3):
    pts = []
    for (qx, qy, a0) in ((x1 - r, y0 + r, -math.pi / 2), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, math.pi / 2),
                         (x0 + r, y0 + r, math.pi)):
        pts += [(qx + r * math.cos(a), qy + r * math.sin(a)) for a in np.linspace(a0, a0 + math.pi / 2, 6)]
    return B.wobble(pts + pts[:2], seed, 1.5)


def arrow(x0, y0, x1, y1, head=22, sag=0.0, seed=5):
    """A straight (or slightly sagging) marker arrow, drawn as one stroke ending in its head."""
    a = math.atan2(y1 - y0, x1 - x0)
    h1 = (x1 - head * math.cos(a - 0.45), y1 - head * math.sin(a - 0.45))
    h2 = (x1 - head * math.cos(a + 0.45), y1 - head * math.sin(a + 0.45))
    return B.line(x0, y0, x1, y1, sag=sag, seed=seed) + [h1, (x1, y1), h2]


def curve_arrow(pts, head=24):
    sp = B.spline(pts, n=10)
    (ax, ay), (bx, by) = sp[-3], sp[-1]
    a = math.atan2(by - ay, bx - ax)
    return sp + [(bx - head * math.cos(a - 0.45), by - head * math.sin(a - 0.45)), (bx, by),
                 (bx - head * math.cos(a + 0.45), by - head * math.sin(a + 0.45))]


def double_arrow(x0, y0, x1, y1, head=16):
    a = math.atan2(y1 - y0, x1 - x0)
    tail = [(x0 + head * math.cos(a - 0.45), y0 + head * math.sin(a - 0.45)), (x0, y0),
            (x0 + head * math.cos(a + 0.45), y0 + head * math.sin(a + 0.45)), (x0, y0)]
    return tail + arrow(x0, y0, x1, y1, head=head)


def tick(x, y, s=1.0):
    """A check mark whose corner sits at (x, y)."""
    return [(x - 16 * s, y - 14 * s), (x, y), (x + 30 * s, y - 40 * s)]


def cross(x, y, s=1.0):
    """The two strokes of an X centred on (x, y)."""
    return ([(x - 18 * s, y - 18 * s), (x + 18 * s, y + 18 * s)], [(x + 18 * s, y - 18 * s), (x - 18 * s, y + 18 * s)])


def dashes(pts, on=3, off=2):
    """Cut a polyline into short pieces, for a dashed outline."""
    out, i = [], 0
    while i < len(pts) - 1:
        out.append(pts[i:i + on + 1])
        i += on + off
    return [p for p in out if len(p) > 1]


# ================================================================ the pen: one stroke at a time
class Pen:
    """Board items in sequence: each starts when it is due AND the marker is free. Records how late each item
    started after its cue (`lags`), for the lag test."""

    def __init__(self, b, title_size=100):
        self.b, self.free, self.title_size = b, 0.0, title_size
        self.lags = []               # (seconds late, cue time, what)
        self.notes = []              # warnings for the build report

    def _at(self, t, what=""):
        at = max(t, self.free + 0.08)
        self.lags.append((at - t, t, what))
        return at

    def write(self, txt, x, y, size, col, t, **kw):
        kw.setdefault("cps", 15)
        it = self.b.write(txt, x, y, size, col, self._at(t, f'"{txt}"'), **kw)
        self.free = it.t1
        return it

    def stroke(self, pts, t, dur, col, **kw):
        it = self.b.stroke(pts, self._at(t, "stroke"), dur, col, **kw)
        self.free = it.t1
        return it

    def hatch(self, pts, t, dur, col, **kw):
        it = self.b.hatch(pts, self._at(t, "hatch"), dur, col, **kw)
        self.free = it.t1
        return it

    def title(self, txt, x, y, t, size=None, cps=11):
        size = size or self.title_size
        tt = self.write(txt, x, y, size, B.NAVY, t, cps=cps)
        return self.stroke(B.line(x - 10, y + size * 0.3, x + tt.w + 10, y + size * 0.27, sag=5), self.free, 0.4,
                           B.GOLD, width=size * 0.1).t1

    def erase(self, x0, y0, x1, y1, t, dur, **kw):
        e = self.b.erase(x0, y0, x1, y1, self._at(t, "erase"), dur, **kw)
        self.free = e.t1 + B.ERASER_IN
        return e

    def wait(self, t):
        self.free = max(self.free, t)


# ================================================================ automatic checks (run before showing board frames)
def text_boxes(b, t0, t1):
    """(item, x0, y0, x1, y1) for every marker text written between t0 and t1 (board coordinates)."""
    return [(it, it.x, it.top, it.x + it.w, it.bot) for it in b.items
            if isinstance(it, B.Text) and t0 <= it.t0 <= t1]


def check_layout(b, t0, t1, frame=(1920, 1080), safe=(60, 60, 1860, 980), min_size=50, pad=4):
    """Layout problems on a board made of frame-sized regions: text outside its region's safe area, text smaller
    than `min_size`, two texts overlapping, drawings outside the safe area. Returns a list of strings."""
    out = []
    boxes = text_boxes(b, t0, t1)
    for it, x0, y0, x1, y1 in boxes:
        ox, oy = (x0 // frame[0]) * frame[0], (y0 // frame[1]) * frame[1]
        if x0 - ox < safe[0] or y0 - oy < safe[1] or x1 - ox > safe[2] or y1 - oy > safe[3]:
            out.append(f'outside safe area: "{it.txt}" local ({x0 - ox:.0f}, {y0 - oy:.0f})-({x1 - ox:.0f}, {y1 - oy:.0f})')
        if it.size < min_size:
            out.append(f'text below {min_size} px: "{it.txt}" ({it.size})')
    for i, (a, ax0, ay0, ax1, ay1) in enumerate(boxes):
        for bb, bx0, by0, bx1, by1 in boxes[i + 1:]:
            if ax0 < bx1 - pad and bx0 < ax1 - pad and ay0 < by1 - pad and by0 < ay1 - pad:
                out.append(f'texts overlap: "{a.txt}" and "{bb.txt}"')
    for it in b.items:
        if isinstance(it, B.Stroke) and t0 <= it.t0 <= t1:
            xs, ys = [p[0] for p in it.pts], [p[1] for p in it.pts]
            ox, oy = (min(xs) // frame[0]) * frame[0], (min(ys) // frame[1]) * frame[1]
            if min(xs) - ox < safe[0] - 20 or max(xs) - ox > safe[2] + 20 or min(ys) - oy < safe[1] - 20 \
                    or max(ys) - oy > safe[3] + 20:
                out.append(f"drawing outside safe area: stroke at {it.t0:.1f}s, local x {min(xs) - ox:.0f}-"
                           f"{max(xs) - ox:.0f}, y {min(ys) - oy:.0f}-{max(ys) - oy:.0f}")
    return out


def strokes_on_text(b, t0, t1, step=6.0):
    """Marker lines that run through a piece of writing: (stroke start time, text) pairs. The text box used here is
    the core of the letters (no ascender / descender room), so underlines and arrows that stop beside a word pass."""
    texts = [it for it in b.items if isinstance(it, B.Text) and t0 <= it.t0 <= t1]
    out = []
    for it in b.items:
        if not isinstance(it, B.Stroke) or not (t0 <= it.t0 <= t1) or len(it.pts) < 2:
            continue
        pts = []
        for (ax, ay), (bx, by) in zip(it.pts, it.pts[1:]):
            n = max(1, int(math.hypot(bx - ax, by - ay) / step))
            pts += [(ax + (bx - ax) * i / n, ay + (by - ay) * i / n) for i in range(n + 1)]
        for tx in texts:
            x0, x1, y0, y1 = tx.x + 6, tx.x + tx.w - 6, tx.y - tx.size * 0.55, tx.y + tx.size * 0.08
            if any(x0 < x < x1 and y0 < y < y1 for x, y in pts):
                out.append((it.t0, tx.txt))
    return out


def still_stretches(b, t0, t1, limit=5.0):
    """Stretches longer than `limit` seconds in which nothing is being written, drawn, erased or moved."""
    spans = [(it.t0, it.t1) for it in b.items] + [(e.t0, e.t1) for e in b.erases] + [(m[0], m[1]) for m in b.cam.moves]
    spans = sorted(s for s in spans if s[1] >= t0 and s[0] <= t1)
    out, busy = [], t0
    for s0, s1 in spans:
        if s0 - busy > limit:
            out.append((busy, s0))
        busy = max(busy, s1)
    if t1 - busy > limit:
        out.append((busy, t1))
    return out
