"""LIME — the ringworm fungus (*Microsporum canis*, "it"). A fungus is threads, not a mushroom and not a worm: pale lime-green,
see-through, branching threads (hyphae) with cross-walls, growing over the skin and into the hair; a coat of tiny round
spores round the outside of the hair; and, only in a lab dish, big rough spindle-shaped spores. Calm, quiet, stays put.
Its small face sits on the knot where its threads meet.

Must-haves (from photomicrographs of M. canis and of infected hairs):
  1. threads of one even width, branching at sharp angles, with straight cross-walls at regular distances; round tips
  2. they grow at the tips only: draw(grow) lengthens them, nothing wriggles (a fungus doesn't crawl)
  3. in a hair the threads run lengthwise inside the shaft; the spores form a thick, close-packed cuff OUTSIDE it
  4. spores: round, all one size, about as wide as a thread (2-3 thousandths of a millimetre)
  5. spindle spores (lab dish): long, pointed at both ends, a knob at one end, thick rough wall, six or more rooms
  6. the real fungus is colourless; the green is ours. Lime itself never glows: what glows is the inside of the hair

draw(c, st, x, y, s, t, grow=1, ...) — the knot with its face at (x, y) and its threads all round.
thread(c, pts, w, ...) — one thread along a path · sprout(c, x, y, s, k) — a spore sending out its first thread
Hair(...) — one of the kitten's hairs, close up: draw(c, inside=, coat=, snap=, glow=)
draw_spore, draw_spindle — spores
"""
import math

import cairo
import numpy as np

from engine.core import TAU, Palette, back_out, clamp, ease, ellipse, hexc, lerp, mix, prog, rng, shade

NAME = "Lime"
SPECIES = "ringworm fungus"
BODY = Palette("#d5e79f", "#f2fad2", "#93b54f", "#4f6d25")
LINE = hexc("#55752a")
WALL = hexc("#7c9d3f")
SPORE, SPORE_L, SPORE_D = hexc("#e3efb9"), hexc("#fbffe6"), hexc("#a3bf62")
GLOW = hexc("#8dff3f")


def _cr(keys, n):
    K = np.array(keys, float)
    m = len(K) - 1
    out = []
    for i in range(n):
        u = i / (n - 1) * m
        j = min(int(u), m - 1)
        f = u - j
        p0, p1, p2, p3 = K[max(0, j - 1)], K[j], K[j + 1], K[min(m, j + 2)]
        out.append(0.5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3))
    return np.array(out)


def _cut(P, k):
    """The first share k of a polyline."""
    if k >= 1:
        return P
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    L = d[-1] * max(k, 0.0)
    i = int(np.searchsorted(d, L))
    if i < 1:
        return P[:1]
    f = (L - d[i - 1]) / max(d[i] - d[i - 1], 1e-6)
    return np.vstack([P[:i], P[i - 1] + (P[i] - P[i - 1]) * f])


def thread(c, pts, w, k=1.0, alpha=1.0, walls=True, pal=BODY, step=3.1):
    """One fungal thread along pts (already smooth), grown to share k. Cross-walls every `step` widths."""
    P = _cut(np.asarray(pts, float), k)
    if len(P) < 2:
        return P
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)

    def run(ww, col, a, off=0.0):
        c.move_to(P[0][0], P[0][1] + off)
        for q in P[1:]:
            c.line_to(q[0], q[1] + off)
        c.set_source_rgba(*col[:3], a * alpha)
        c.set_line_width(ww)
        c.stroke()
    run(w + max(2.6, w * 0.22), LINE, 0.92)
    run(w, pal.base, 1.0)
    run(w * 0.45, mix(pal.base, pal.light, 0.8), 0.85, -w * 0.14)
    if walls:
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
        u = w * step * 0.8
        while u < d[-1] - w * 0.8:
            x, y = np.interp(u, d, P[:, 0]), np.interp(u, d, P[:, 1])
            x2, y2 = np.interp(u + 2, d, P[:, 0]), np.interp(u + 2, d, P[:, 1])
            ln = math.hypot(x2 - x, y2 - y) or 1
            nx, ny = -(y2 - y) / ln * w * 0.46, (x2 - x) / ln * w * 0.46
            c.move_to(x - nx, y - ny)
            c.line_to(x + nx, y + ny)
            c.set_source_rgba(*WALL[:3], 0.95 * alpha)
            c.set_line_width(max(1.6, w * 0.13))
            c.stroke()
            u += w * step
    return P


def draw_spore(c, x, y, r, alpha=1.0, face=False):
    c.arc(x, y, r, 0, TAU)
    c.set_source_rgba(*SPORE_D[:3], alpha)
    c.fill()
    g = cairo.RadialGradient(x - r * 0.3, y - r * 0.35, r * 0.1, x, y, r)
    g.add_color_stop_rgba(0, *SPORE_L[:3], alpha)
    g.add_color_stop_rgba(0.75, *SPORE[:3], alpha)
    g.add_color_stop_rgba(1, *SPORE_D[:3], alpha)
    c.arc(x, y, r * 0.9, 0, TAU)
    c.set_source(g)
    c.fill()
    c.arc(x, y, r, 0, TAU)
    c.set_source_rgba(*LINE[:3], 0.85 * alpha)
    c.set_line_width(max(1.2, r * 0.16))
    c.stroke()


ARMS = [   # angle, length, bend, branches (at, angle, length)
    (-3.00, 300, 0.25, ((0.30, 0.75, 120), (0.52, -0.75, 130), (0.76, 0.6, 90))), (-2.42, 225, -0.3, ((0.36, -0.7, 90), (0.62, 0.7, 100))),
    (-1.86, 262, 0.2, ((0.34, -0.7, 110), (0.56, 0.65, 105), (0.78, -0.6, 70))), (-1.22, 232, -0.2, ((0.42, 0.75, 120), (0.70, -0.65, 80))),
    (-0.66, 250, 0.3, ((0.30, 0.75, 100), (0.50, -0.65, 110), (0.76, 0.6, 80))), (-0.08, 310, -0.25, ((0.34, -0.75, 110), (0.54, 0.7, 125), (0.76, -0.6, 90))),
    (0.46, 262, 0.2, ((0.36, 0.7, 90), (0.58, -0.65, 105))), (2.72, 272, -0.2, ((0.40, 0.7, 100), (0.64, -0.65, 105))),
    (1.16, 185, 0.2, ((0.55, -0.7, 80),)), (1.98, 190, -0.2, ((0.5, 0.7, 85),)),
]


ARMS_SKIN = ARMS[1:5] + [      # sitting on skin: it runs along the flat dead layer, never down into the living cells
    (-3.06, 300, 0.10, ((0.28, 0.75, 110), (0.52, 0.6, 95), (0.78, 0.5, 70))), (-0.06, 310, -0.10, ((0.30, -0.75, 105), (0.54, -0.6, 100), (0.78, -0.5, 70))),
    (2.92, 235, 0.16, ((0.55, -0.22, 84),)), (0.22, 240, -0.16, ((0.55, 0.22, 84),)),
    (2.62, 118, 0.3, ()), (0.52, 118, -0.3, ()),
]


def arm_paths(arms=ARMS):
    out = []
    for a, L, b, br in arms:
        def along(a0, L0, bend, x0, y0, n=26):
            keys = [(x0, y0)]
            x, y, aa = x0, y0, a0
            for i in range(4):
                aa += bend * (0.5 if i % 2 else -0.28)
                x, y = x + L0 / 4 * math.cos(aa), y + L0 / 4 * math.sin(aa)
                keys.append((x, y))
            return _cr(keys, n)
        P = along(a, L, b, 30 * math.cos(a), 26 * math.sin(a))
        subs = []
        for at, da, l2 in br:
            i = int(at * 25)
            d = math.atan2(*(P[i + 1] - P[i])[::-1])
            subs.append((at, along(d + da, l2, -b, *P[i], n=16)))
        out.append((P, subs))
    return out


_PATHS = {}


def draw(c, st, x, y, s, t=0.0, grow=1.0, w=14.0, eyes=1.0, look=(0.0, 0.0), happy=0.7, face=True, alpha=1.0, skip=(), skin=False):
    """The whole tangle. grow 0..1: how far its threads have grown. They only ever get longer; the knot just breathes.
    skin=True: sitting on skin, (x, y) about 45 px above its surface (at s=1): no thread goes below the flat dead layer."""
    if skin not in _PATHS:
        _PATHS[skin] = arm_paths(ARMS_SKIN if skin else ARMS)
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    if alpha < 1:
        c.push_group()
    for i, (P, subs) in enumerate(_PATHS[skin]):
        if i in skip:
            continue
        k = clamp(grow * 1.35 - 0.035 * (i * 3 % 10))
        for at, Q in subs:
            kk = prog(k, at, 1.0)
            if kk > 0.02:
                thread(c, Q, w * 0.86, kk)
        thread(c, P, w, k)
    # the knot: the same threads, wound over each other
    br = 1 + 0.018 * math.sin(t * 1.7)
    c.scale(br, br)
    ellipse(c, 0, 0, 58, 50)
    c.set_source_rgba(*LINE[:3], 1)
    c.fill()
    r = rng(5)
    for i in range(17):
        a = TAU * i / 17 * 3.0 + r.uniform(-0.2, 0.2)
        b = a + r.uniform(1.7, 2.5)
        q0, q1 = (50 * math.cos(a), 43 * math.sin(a)), (50 * math.cos(b), 43 * math.sin(b))
        m = ((q0[0] + q1[0]) / 2 * 1.35 + r.uniform(-8, 8), (q0[1] + q1[1]) / 2 * 1.35 + r.uniform(-8, 8))
        thread(c, _cr([q0, m, q1], 18), w)
    ellipse(c, 0, 0, 37, 30)                                   # the smooth place in the middle where the face is
    g = cairo.RadialGradient(-8, -10, 4, 0, 0, 40)
    g.add_color_stop_rgba(0, *BODY.light[:3], 1)
    g.add_color_stop_rgba(0.78, *BODY.base[:3], 1)
    g.add_color_stop_rgba(1, *BODY.base[:3], 0.0)
    c.set_source(g)
    c.fill()
    if face:
        for sd in (-1, 1):
            st.eye(c, sd * 14.5, -3, 7.4, eyes, look)
            st.blush(c, sd * 25, 8, 6.5, 0.4)
        st.smile(c, 0, 8, 13, hexc("#3f5a1c"), 0.9 * happy + 0.1)
    if alpha < 1:
        c.pop_group_to_source()
        c.paint_with_alpha(alpha)
    c.restore()


def sprout(c, x, y, s, k, ang=-0.4):
    """A spore: k 0 = round, then swelling, then its first thread grows out (1 = a short branching thread)."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    kk = ease(prog(k, 0.2, 1.0))
    if kk > 0:
        P = _cr([(0, 0), (34 * math.cos(ang), 34 * math.sin(ang)), (74 * math.cos(ang + 0.25), 74 * math.sin(ang + 0.25)), (122 * math.cos(ang), 122 * math.sin(ang))], 24)
        if kk > 0.6:
            d = ang + 0.95
            thread(c, _cr([P[13], P[13] + 24 * np.array((math.cos(d), math.sin(d))), P[13] + 52 * np.array((math.cos(d - 0.2), math.sin(d - 0.2)))], 12), 13, prog(kk, 0.6, 1))
        thread(c, P, 15, kk)
    draw_spore(c, 0, 0, 13 * (1 + 0.35 * ease(prog(k, 0, 0.25))))
    c.restore()


STAIN = Palette("#8fc1dd", "#d8eef7", "#3f86ad", "#1f5574")      # in the lab the spores are stained blue so that they show


def draw_spindle(c, x, y, s, ang=0.0, rooms=7, alpha=1.0, pal=STAIN):
    """The big spore it only makes in a lab dish: pointed at both ends, a thick rough wall, rooms in a row, a knob at one
    end and the stub of its stalk at the other."""
    L, w = 150.0, 40.0
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)

    def prof(u):                                                 # half width: a spindle, widest just before the middle
        return 5 + w * math.sin(math.pi * u ** 0.92) ** 1.35
    r = rng(8)
    n = 56
    up, dn = [], []
    for i in range(n + 1):
        u = i / n
        q = 2.6 * r.uniform(0.5, 1.2) if i % 2 else 0.0
        up.append((-L + 2 * L * u, -prof(u) - q))
        dn.append((-L + 2 * L * u, prof(u) + q))
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(-L - 34, -4)                                       # the stalk
    c.line_to(-L + 4, -4)
    c.line_to(-L + 4, 4)
    c.line_to(-L - 34, 4)
    c.close_path()
    c.set_source_rgba(*pal.base[:3], alpha)
    c.fill_preserve()
    c.set_source_rgba(*pal.line[:3], alpha)
    c.set_line_width(3)
    c.stroke()
    ring = up + [(L + 8, -7), (L + 15, -2), (L + 14, 5), (L + 6, 8)] + dn[::-1]
    c.move_to(*ring[0])
    for p in ring[1:]:
        c.line_to(*p)
    c.close_path()
    c.set_source_rgba(*pal.dark[:3], alpha)                      # the thick wall
    c.fill_preserve()
    c.set_source_rgba(*pal.line[:3], alpha)
    c.set_line_width(4)
    c.stroke()
    for i in range(rooms):                                       # the rooms
        u0, u1 = 0.06 + 0.88 * i / rooms, 0.06 + 0.88 * (i + 1) / rooms
        x0, x1 = -L + 2 * L * u0 + 2.6, -L + 2 * L * u1 - 2.6
        h0, h1 = max(2.0, prof(u0) - 8), max(2.0, prof(u1) - 8)
        hm = max(2.5, prof((u0 + u1) / 2) - 7)
        c.move_to(x0, -h0)
        c.curve_to(x0, -hm, x1, -hm, x1, -h1)
        c.curve_to(x1 + 2, -h1 * 0.3, x1 + 2, h1 * 0.3, x1, h1)
        c.curve_to(x1, hm, x0, hm, x0, h0)
        c.curve_to(x0 + 2, h0 * 0.3, x0 + 2, -h0 * 0.3, x0, -h0)
        c.close_path()
        g = cairo.LinearGradient(0, -hm, 0, hm)
        g.add_color_stop_rgba(0, *pal.light[:3], alpha)
        g.add_color_stop_rgba(1, *pal.base[:3], alpha)
        c.set_source(g)
        c.fill()
        for _ in range(5):
            c.arc(r.uniform(x0 + 5, x1 - 5), r.uniform(-hm, hm) * 0.6, r.uniform(1.2, 2.6), 0, TAU)
            c.set_source_rgba(*pal.dark[:3], 0.5 * alpha)
            c.fill()
    c.restore()


class Hair:
    """One of the kitten's hairs, seen very close: a tapering shaft with overlapping scales and a ladder of air rooms
    down the middle. pts run from the root to the tip."""

    def __init__(self, keys, w=120.0, w1=60.0, col="#f3e6d6", seed=1, n=60, low=0.0):
        """low: share of the length (from the root) that lies in living skin, where no fungus grows."""
        self.P = _cr(keys, n)
        self.n = n
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(self.P, axis=0).T))])
        self.d = d
        self.W = np.array([lerp(w, w1, ease(u / d[-1])) for u in d])
        T = np.gradient(self.P, axis=0)
        T /= np.maximum(np.linalg.norm(T, axis=1), 1e-6)[:, None]
        self.T = T
        self.N = np.stack([-T[:, 1], T[:, 0]], 1)
        self.col = hexc(col)
        self.seed = seed
        r = rng(seed)
        self.spores = []                                          # (along 0..1, across -1..1, size, when)
        L = d[-1]
        u = 0.0
        step = 15.0
        row = 0
        while u < L:
            for v in np.linspace(-1.16, 1.16, 9):
                jit = 0.5 * step if row % 2 else 0
                self.spores.append(((u + jit + r.uniform(-3, 3)) / L, float(v) + r.uniform(-0.05, 0.05), r.uniform(0.85, 1.12), r.random()))
            u += step
            row += 1
        self.low = low
        self.inner = []
        for q, (v0, ph, u0, u1) in enumerate(((-0.42, 0.0, 0.02, 0.62), (0.36, 1.7, 0.05, 0.72), (-0.02, 3.1, 0.08, 0.52))):
            self.inner.append((v0, ph, low + u0, low + u1))

    def at(self, u, v=0.0):
        """Point at share u of its length, v -1..1 across."""
        q = clamp(u) * self.d[-1]
        x = np.interp(q, self.d, self.P[:, 0])
        y = np.interp(q, self.d, self.P[:, 1])
        nx, ny = np.interp(q, self.d, self.N[:, 0]), np.interp(q, self.d, self.N[:, 1])
        w = np.interp(q, self.d, self.W) / 2
        return float(x + nx * w * v), float(y + ny * w * v)

    def outline(self, c, u0=0.0, u1=1.0, k=1.0, jag0=False, jag1=False):
        us = np.linspace(u0, u1, 34)
        a, b = [self.at(u, -k) for u in us], [self.at(u, k) for u in us]
        r = rng(self.seed + 9)
        c.move_to(*a[0])
        for q in a[1:]:
            c.line_to(*q)
        if jag1:                                                  # a broken end: uneven splinters
            for i in range(1, 7):
                v = -k + 2 * k * i / 7
                c.line_to(*self.at(u1 + (0.028 if i % 2 else -0.012) * r.uniform(0.6, 1.3), v))
        for q in b[::-1]:
            c.line_to(*q)
        if jag0:
            for i in range(6, 0, -1):
                v = -k + 2 * k * i / 7
                c.line_to(*self.at(u0 + (0.028 if i % 2 else -0.012) * r.uniform(0.6, 1.3), v))
        c.close_path()

    def draw(self, c, inside=0.0, coat=0.0, u0=0.0, u1=1.0, jag0=False, jag1=False, glow=0.0, alpha=1.0, sick=None, spore=8.6, dim=0.0):
        """inside 0..1: threads grown up the inside · coat 0..1: the cuff of spores round it · glow 0..1: the inside shines ·
        dim 0..1: in the dark · sick: how worn the hair looks (default = inside)."""
        sick = inside if sick is None else sick
        base = mix(self.col, hexc("#d9c9a2"), 0.5 * sick)
        dark = mix(shade(base, -0.42), hexc("#1b1440"), 0.55 * dim)
        base = mix(base, hexc("#2c2160"), 0.80 * dim)
        c.save()
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        self.outline(c, u0, u1, 1.0, jag0, jag1)
        c.set_source_rgba(*base[:3], alpha)
        c.fill()
        c.save()
        self.outline(c, u0, u1, 1.0, jag0, jag1)
        c.clip()
        for v, w, col, a in ((-0.80, 0.34, dark, 0.22), (0.86, 0.5, dark, 0.34), (-0.34, 0.20, (1, 1, 1), 0.5 * (1 - 0.8 * dim))):      # roundness
            us = np.linspace(max(0, u0 - 0.02), min(1, u1 + 0.03), 30)
            c.move_to(*self.at(us[0], v))
            for u in us[1:]:
                c.line_to(*self.at(u, v))
            c.set_source_rgba(*col[:3], a * alpha)
            c.set_line_width(float(np.mean(self.W)) * w)
            c.stroke()
        L = self.d[-1]
        for u in np.arange(0, L, 25.0):                            # the ladder of air rooms down the middle
            p, q = self.at(u / L, -0.20), self.at(u / L, 0.20)
            m = self.at((u + 11) / L, 0)
            c.move_to(*p)
            c.curve_to(*m, *m, *q)
            c.set_source_rgba(*dark[:3], 0.20 * alpha * (1 - 0.7 * sick))
            c.set_line_width(9)
            c.stroke()
        r = rng(self.seed + 2)
        for i, u in enumerate(np.arange(0, L, 21.0)):              # overlapping scales, pointing to the tip
            v0 = r.uniform(-1, -0.4) if i % 2 else r.uniform(-0.3, 0.2)
            v1 = v0 + r.uniform(0.7, 1.1)
            a, b = self.at(u / L, v0), self.at(u / L, v1)
            m = self.at((u + 15) / L, (v0 + v1) / 2)
            c.move_to(*a)
            c.curve_to(*m, *m, *b)
            c.set_source_rgba(*dark[:3], (0.34 + 0.2 * sick) * alpha)
            c.set_line_width(2.2)
            c.stroke()
        if glow > 0:
            c.save()
            c.set_operator(cairo.OPERATOR_ADD)
            c.set_line_cap(cairo.LINE_CAP_BUTT)
            us = np.linspace(max(u0, self.low), min(u1, 0.80), 26)
            for w, a in ((1.5, 0.20), (0.9, 0.30), (0.45, 0.45)):
                c.move_to(*self.at(us[0], 0))
                for u in us[1:]:
                    c.line_to(*self.at(u, 0))
                g = cairo.LinearGradient(*self.at(us[0], 0), *self.at(us[0] + 0.10, 0))      # it fades out towards the living root
                g.add_color_stop_rgba(0, *GLOW[:3], 0)
                g.add_color_stop_rgba(1, *GLOW[:3], a * glow)
                c.set_source(g)
                c.set_line_width(float(np.mean(self.W)) * w)
                c.stroke()
            c.restore()
        if inside > 0:
            for v0, ph, a0, a1 in self.inner:
                us = np.linspace(a0, a1, 40)
                pts = [self.at(u, v0 + 0.20 * math.sin(u * 17 + ph)) for u in us]
                kk = clamp((lerp(0, 1, inside) * 1.0))
                thread(c, pts, 15, kk, alpha * (0.80 - 0.45 * dim))
        c.restore()
        self.outline(c, u0, u1, 1.0, jag0, jag1)
        c.set_source_rgba(*mix(hexc("#5a4234"), hexc("#140f33"), dim)[:3], 0.9 * alpha)
        c.set_line_width(4.6)
        c.stroke()
        if coat > 0:
            for u, v, k, when in self.spores:
                if not (max(u0, self.low) <= u <= u1) or u > 0.80:
                    continue
                if abs(v) < 0.72 and when > 0.40:                  # a window over the middle, so the threads inside stay visible
                    continue
                kk = back_out(prog(coat, 0.35 * when + 0.45 * u, 0.35 * when + 0.45 * u + 0.2))
                if kk <= 0.02:
                    continue
                x, y = self.at(u, v)
                if dim > 0:
                    c.arc(x, y, spore * k * kk, 0, TAU)
                    c.set_source_rgba(*hexc("#5d5796")[:3], alpha)
                    c.fill_preserve()
                    c.set_source_rgba(*hexc("#1d1742")[:3], 0.9 * alpha)
                    c.set_line_width(1.8)
                    c.stroke()
                else:
                    draw_spore(c, x, y, spore * k * kk, alpha)
        c.restore()
