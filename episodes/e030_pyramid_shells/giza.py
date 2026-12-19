"""Giza for episode 030. One place, one camera: the horizon is at HZ in every wide shot.

Pyramid: true proportions (base 230.3 m, slope 51.84 degrees, about 138 m high today and 146.6 m when new), seen almost straight on from
a low rise 1.2 km away, 12 m above its foot. Today: about 200 uneven courses of separate blocks and a broken, flat top. New: fine white
outer stone, smooth, up to a point.

today(st) / empty(st)      the whole frame with and without the pyramid (cached pictures, W x HH)
pyramid_layer(st)          only today's pyramid; cased_layer(st) only the finished white one (both fit on empty())
course_y(v)                scene y of height v (metres) on the front, for building it up course by course
Zoom                       the unbroken move from the whole pyramid into one block, into the stone, to Penny's shell
"""
import math

import cairo

from engine.backgrounds import HH
from engine.core import TAU, W, clamp, ease, hexc, lerp, mix, rng, smooth_path
from episodes.e030_pyramid_shells import stone

HZ = 1200.0
GROUND = 1440.0                                # where Pancake stands
BASE_M, NEW_M, TODAY_M = 230.33, 146.6, 138.2
EYE, DIST, FOC = 12.0, 1200.0, 4330.0
AZ = math.radians(9)
CA, SA = math.cos(AZ), math.sin(AZ)
CX = 543.0
HERO_U, HERO_V, HERO_H = 17.2, EYE - 0.625, 1.25             # the course on the horizon line, so its edges stay level at any zoom
_cache = {}


def _cached(key, fn):
    if key not in _cache:
        _cache[key] = fn()
    return _cache[key]


def project(u, w, v):
    """Pyramid metres (u along the front, w depth, v up) -> scene pixels."""
    k = FOC / (DIST - u * SA + w * CA)
    return CX + (u * CA + w * SA) * k, HZ - (v - EYE) * k


def half(v):
    return BASE_M / 2 * (1 - v / NEW_M)


def course_y(v):
    return project(0, -half(v), v)[1]


def _courses():
    """([(foot, height)], index of the hero course): uneven, thick at the bottom, thin at the top."""
    def build():
        r = rng(3101)
        out, v = [], 0.0
        while v < HERO_V - 0.6:
            h = lerp(1.45, 1.1, v / 11) * r.uniform(0.9, 1.08)
            out.append((v, h))
            v += h
        k = HERO_V / v                           # stretch the lowest ones so the hero course sits right
        out = [(a * k, h * k) for a, h in out]
        tc = len(out)
        out.append((HERO_V, HERO_H))
        v = HERO_V + HERO_H
        while v < TODAY_M:
            h = (1.15 if 30 < v < 36 else lerp(0.98, 0.50, (v / TODAY_M) ** 0.8)) * r.uniform(0.82, 1.22)
            out.append((v, h))
            v += h
        return out, tc
    return _cached("courses", build)


def _blocks():
    """[(course, face, u0, u1, tone, setback, drop, hero)] for both faces, lowest first."""
    def build():
        cs, tc = _courses()
        out = []
        for i, (v, h) in enumerate(cs):
            a = half(v)
            r = rng(3200 + i)
            for face in (0, 1):
                w0 = 1.5 if i < 30 else 1.15
                if i == tc and face == 0:        # the hero block first, the others outwards from it
                    cuts = [HERO_U - 1.03, HERO_U + 1.03]
                else:
                    c0 = r.uniform(-0.6, 0.6)
                    cuts = [c0, c0 + w0 * r.uniform(0.8, 1.3)]
                while cuts[0] > -a:
                    cuts.insert(0, cuts[0] - w0 * r.uniform(0.55, 1.6))
                while cuts[-1] < a:
                    cuts.append(cuts[-1] + w0 * r.uniform(0.55, 1.6))
                cuts = [clamp(q, -a, a) for q in cuts]
                for u0, u1 in zip(cuts, cuts[1:]):
                    if u1 - u0 < 0.15:
                        continue
                    if i == tc and face == 0 and abs(u0 + u1 - 2 * HERO_U) < 0.1:
                        out.append((i, face, u0, u1, 0.1, 0.0, 0.0, True))
                        continue
                    tone = r.gauss(0, 0.16) + 0.16 * math.sin(u0 * 0.05 + v * 0.06) * math.sin(u0 * 0.021 - v * 0.035 + 1.3)
                    if r.random() < (0.10 if max(abs(u0), abs(u1)) > a - 1.2 else 0.012) or (v > TODAY_M - 2.2 and r.random() < 0.35):
                        continue                 # a block is missing here
                    out.append((i, face, u0, u1, clamp(tone, -0.45, 0.45), r.uniform(-0.12, 0.10), clamp(r.gauss(0, 0.05), 0.0, 0.07), False))
        return out
    return _cached("blocks", build)


ROCK, ROCK_L, ROCK_D = hexc("#dcc194"), hexc("#f2e0b6"), hexc("#a8865a")
SIDE = (0.36, 0.22, 0.12, 1)


def _poly(c, p):
    c.move_to(*p[0])
    for q in p[1:]:
        c.line_to(*q)
    c.close_path()


def pyramid(c, st, z=1.0, box=None):
    """Today's pyramid. z = device pixels per scene pixel; box = what is visible (scene pixels)."""
    cs, _ = _courses()
    ppm = z * FOC / (DIST - half(EYE) * CA)
    x0, y0, x1, y1 = box or (-200, -200, 1300, HH)
    a0, at = half(0), half(TODAY_M - 1)          # the dark behind the joints: the whole silhouette
    for q, col in (([project(-a0, -a0, 0), project(a0, -a0, 0), project(at, -at, TODAY_M - 1), project(-at, -at, TODAY_M - 1)], "#7d5d38"),
                   ([project(a0, -a0, 0), project(a0, a0, 0), project(at, at, TODAY_M - 1), project(at, -at, TODAY_M - 1)], "#5c432a")):
        _poly(c, q)
        c.set_source_rgba(*hexc(col))
        c.fill()
    gap = 0.03 if ppm > 12 else 0.05
    lw = clamp(ppm * 0.035, 0.0, 3.4)
    for i, face, u0, u1, tone, back, drop, hero in _blocks():
        v, h = cs[i]
        a = half(v) + back
        ua, ub, v0, v1 = u0 + gap, u1 - gap, v + gap * 0.5, v + h * (1 - drop) - gap * 0.5
        if face == 0:
            q = [project(ua, -a, v0), project(ub, -a, v0), project(ub, -a, v1), project(ua, -a, v1)]
        else:
            q = [project(a, ua, v0), project(a, ub, v0), project(a, ub, v1), project(a, ua, v1)]
        if q[1][0] < x0 or q[0][0] > x1 or q[0][1] < y0 - 2 or q[3][1] > y1:
            continue
        col = mix(ROCK, ROCK_L, tone * 2) if tone > 0 else mix(ROCK, ROCK_D, -tone * 2)
        if face:
            col = mix(col, SIDE, 0.42)
        if ppm < 30:                              # far away: one flat colour and a lit upper edge
            _poly(c, q)
            c.set_source_rgba(*col[:3], 1)
            c.fill_preserve()
            c.set_source_rgba(*st.ink[:3], clamp((ppm - 10) / 40) * 0.8)
            c.set_line_width(0.9 / z)
            c.stroke()
            if ppm > 6:
                c.move_to(*q[3])
                c.line_to(*q[2])
                c.set_source_rgba(1, 0.96, 0.82, 0.12 if face else 0.30)
                c.set_line_width(0.9 / z)
                c.stroke()
            continue
        r = rng(i * 977 + int(u0 * 131) + face)
        n = 3 if ppm < 60 else 6
        pts = []
        for (ax, ay), (bx, by) in zip(q, q[1:] + q[:1]):     # worn edges and corners
            j = (0.012 if hero else 0.022) * ppm / z
            for m in range(n):
                f = m / n + (0.03 if m == 0 else 0)
                pts.append((lerp(ax, bx, f) + r.uniform(-j, j), lerp(ay, by, f) + r.uniform(-j, j)))
        smooth_path(c, pts, closed=True)
        c.set_source_rgba(*col[:3], 1)
        c.fill()
        c.save()
        smooth_path(c, pts, closed=True)
        c.clip()
        bw, bh = q[1][0] - q[0][0], q[0][1] - q[3][1]
        if hero and ppm > 60:                     # Penny's block: the very shells of stone.field()
            k = ppm / stone.M
            s = k / z
            B = stone.BOX
            ox, oy = q[0][0] + bw / 2 - (B[0] + B[2]) / 2 * s, (q[0][1] + q[3][1]) / 2 - (B[1] + B[3]) / 2 * s
            c.save()
            c.translate(ox, oy)
            c.scale(s, s)
            stone.paint(c, st, (max(B[0] - 200, (x0 - ox) / s - 80), max(B[1] - 200, (y0 - oy) / s - 80),
                                min(B[2] + 200, (x1 - ox) / s + 80), min(B[3] + 200, (y1 - oy) / s + 80)), k)
            c.restore()
            c.set_source_rgba(*col[:3], 0.45 * (1 - clamp((ppm - 60) / 260)))       # from far away no more speckled than its neighbours
            c.paint()
        else:
            stone.stone_rect(c, st, q[0][0] - 2, q[3][1] - 2, bw + 4, bh + 4, ppm / z, r.uniform(0, 5), r.uniform(0, 5))
            c.set_source_rgba(*col[:3], 0.8 if face else 0.45 - 0.27 * clamp((ppm - 60) / 200))
            c.paint()
        g = cairo.LinearGradient(0, q[3][1], 0, q[0][1])      # lit along the top, shaded below
        g.add_color_stop_rgba(0, 1, 0.97, 0.86, 0.34)
        g.add_color_stop_rgba(0.22, 1, 0.97, 0.86, 0.0)
        g.add_color_stop_rgba(0.72, 0.3, 0.18, 0.08, 0.0)
        g.add_color_stop_rgba(1, 0.3, 0.18, 0.08, 0.34)
        c.set_source(g)
        c.paint()
        c.restore()
        smooth_path(c, pts, closed=True)
        c.set_source_rgba(*st.ink[:3], clamp((ppm - 10) / 40) * 0.85)
        c.set_line_width(lw / z)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.stroke()
    if ppm < 40:                                  # the pen line round the whole thing, following the steps
        r = rng(3301)
        c.set_source_rgba(*st.ink[:3], 0.85)
        c.set_line_width(2.4 / z)
        for s in (-1, 1):
            for i, (v, h) in enumerate(cs):
                o = half(v) + r.uniform(-0.5, 0.15)
                for e in (v, v + h):
                    (c.line_to if i or e > v else c.move_to)(*project(s * o, s * o, e))
            c.stroke()
        t0, t1 = project(-at, -at, TODAY_M), project(at, at, TODAY_M)
        c.move_to(*t0)
        for dx, dy in ((8, -2), (15, 1), (24, -3)):
            c.line_to(t0[0] + dx, t0[1] + dy)
        c.line_to(*t1)
        c.stroke()


# ---------------------------------------------------------------- sky and desert
def sky(c, top="#92c5e4", mid="#cfe6ee", low="#fdeccb", sun=(0.80, 400, 560)):
    g = cairo.LinearGradient(0, 120, 0, HZ + 40)
    for o, col in ((0, hexc(top)), (0.50, hexc(mid)), (0.80, mix(hexc(mid), hexc(low), 0.75)), (1, hexc(low))):
        g.add_color_stop_rgba(o, *col)
    c.set_source(g)
    c.paint()
    x, y, r = W * sun[0], sun[1], sun[2]
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, 1, 0.98, 0.86, 0.75)
    g.add_color_stop_rgba(0.12, 1, 0.97, 0.82, 0.55)
    g.add_color_stop_rgba(1, 1, 0.97, 0.82, 0)
    c.set_source(g)
    c.paint()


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


def _wisps(c, r, n=5, y0=330, y1=760):
    for _ in range(n):
        x, y, k = r.uniform(0, W), r.uniform(y0, y1), r.uniform(0.8, 1.6)
        for i in range(11):
            u = i / 10 - 0.5
            rr = (16 + 22 * (1 - abs(u) * 1.8)) * k
            _soft(c, x + u * 360 * k, y - 8 * math.sin(u * 5), rr * 2.6, rr, (1, 1, 1), 0.34)


def _dune(c, y, amp, f, ph, top, low, hgt=200):
    c.move_to(-60, HH + 60)
    for x in range(-60, W + 61, 12):
        c.line_to(x, y + amp * math.sin(x * f + ph) + amp * 0.4 * math.sin(x * f * 2.3 + ph * 2))
    c.line_to(W + 60, HH + 60)
    c.close_path()
    g = cairo.LinearGradient(0, y - amp, 0, y + hgt)
    g.add_color_stop_rgba(0, *hexc(top))
    g.add_color_stop_rgba(1, *hexc(low))
    c.set_source(g)
    c.fill()


def _desert(c):
    """The flat rock and sand from the horizon down."""
    r = rng(3401)
    _dune(c, HZ - 9, 5, 0.006, 0.8, "#e9d3a4", "#dfc48f")
    g = cairo.LinearGradient(0, HZ - 4, 0, HH)
    for o, col in ((0, "#ead4a5"), (0.16, "#e3c78f"), (0.5, "#d7b577"), (1, "#b98f55")):
        g.add_color_stop_rgba(o, *hexc(col))
    c.rectangle(-60, HZ + 2, W + 120, HH)
    c.set_source(g)
    c.fill()
    for i in range(46):                           # long soft ripples and patches of bare pale rock
        f = r.random() ** 1.3
        w = lerp(60, 380, f) * r.uniform(0.6, 1.4)
        _soft(c, r.uniform(-100, W + 100), lerp(HZ + 18, HH, f), w, w * 0.055, (0.99, 0.93, 0.78) if i % 3 else (0.48, 0.32, 0.16), 0.34 if i % 3 else 0.17)


def _stones(c, foot=True, near=True):
    """Fallen blocks along the foot of the pyramid, pebbles nearer to us."""
    out = []
    if foot:
        r, a0 = rng(3403), half(0)
        for _ in range(330):
            u, w = r.uniform(-a0 - 8, a0 + 8), -a0 - abs(r.gauss(0, 7)) - 0.5
            if r.random() < 0.22:
                u, w = a0 + abs(r.gauss(0, 6)), r.uniform(-a0, a0)
            x, y = project(u, w, 0)
            out.append((x, y, r.uniform(0.35, 1.5) * 1.9, r.random(), r.uniform(0.55, 0.9), r.randrange(9999)))
    if near:
        r = rng(3404)
        for _ in range(150):
            f = r.random() ** 1.4
            out.append((r.uniform(-20, W + 20), lerp(HZ + 70, HH, f), lerp(1.8, 8, f) * r.uniform(0.5, 1.4), r.random(), 0.55, r.randrange(9999)))
    out.sort(key=lambda q: q[1])
    for x, y, s, k, ky, sd in out:
        q = rng(sd)
        c.save()
        c.translate(x, y)
        c.save()
        c.scale(1, 0.3)
        c.arc(s * 0.3, s * 0.4, s * 1.35, 0, TAU)
        c.restore()
        c.set_source_rgba(0.35, 0.22, 0.10, 0.28)
        c.fill()
        _poly(c, [(math.cos(a) * s * q.uniform(0.85, 1.15), -s * ky * 0.5 + math.sin(a) * s * ky * q.uniform(0.75, 1.1)) for a in (TAU * i / 7 + 0.3 for i in range(7))])
        c.set_source_rgba(*mix(ROCK_L, ROCK_D, 0.15 + 0.6 * k)[:3], 1)
        c.fill_preserve()
        c.set_source_rgba(0.30, 0.19, 0.10, 0.5)
        c.set_line_width(max(0.4, s * 0.07))
        c.stroke()
        c.restore()


def world(c, st, z=1.0, box=None, pyr=True):
    sky(c)
    _wisps(c, rng(3402))
    _dune(c, HZ - 22, 9, 0.0051, 2.2, "#eedcb4", "#e6cf9f")
    _desert(c)
    if pyr:
        _soft(c, CX + 60, HZ + 52, 560, 26, (0.4, 0.26, 0.12), 0.40)
        pyramid(c, st, z, box)
    _stones(c, foot=pyr)


def _surface(draw, alpha=False):
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32 if alpha else cairo.FORMAT_RGB24, W, HH)
    draw(cairo.Context(sf))
    return sf


def today(st):
    return _cached("today", lambda: _surface(lambda c: world(c, st)))


def empty(st):
    return _cached("empty", lambda: _surface(lambda c: world(c, st, pyr=False)))


def pyramid_layer(st, rubble=True):
    def draw(c):
        _soft(c, CX + 60, HZ + 52, 560, 26, (0.4, 0.26, 0.12), 0.40)
        pyramid(c, st)
        if rubble:
            _stones(c, near=False)
    return _cached(("layer", rubble), lambda: _surface(draw, alpha=True))


def cased_layer(st):
    """The finished pyramid: smooth fine white stone, up to a point."""
    def face(v0, v1, side):
        a, b = half(v0), half(v1)
        if side:
            return [project(a, -a, v0), project(a, a, v0), project(b, b, v1), project(b, -b, v1)]
        return [project(-a, -a, v0), project(a, -a, v0), project(b, -b, v1), project(-b, -b, v1)]

    def draw(c):
        _soft(c, CX + 60, HZ + 52, 560, 26, (0.4, 0.26, 0.12), 0.40)
        for side, col in ((0, "#f7efdc"), (1, "#cdbb9a")):
            q = face(0, NEW_M - 0.02, side)
            _poly(c, q)
            g = cairo.LinearGradient(0, q[2][1], 0, q[0][1])
            g.add_color_stop_rgba(0, *mix(hexc(col), (1, 1, 1, 1), 0.35))
            g.add_color_stop_rgba(1, *mix(hexc(col), hexc("#d8c49c"), 0.35))
            c.set_source(g)
            c.fill()
        r = rng(3501)
        v = 0.0
        while v < NEW_M - 4:                      # very faint courses
            for side in (0, 1):
                q = face(v, v + 1, side)
                c.move_to(*q[0])
                c.line_to(*q[1])
                c.set_source_rgba(0.55, 0.42, 0.24, r.uniform(0.07, 0.20))
                c.set_line_width(0.8)
                c.stroke()
            v += r.uniform(1.2, 2.6)
        for _ in range(60):
            v = r.uniform(0, 110)
            a = half(v + 8)
            _soft(c, *project(r.uniform(-a, a) * 0.85, -a, v), r.uniform(20, 60), r.uniform(3, 9), (0.75, 0.62, 0.40), 0.16)
        a0 = half(0)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        for pts, al, lw in ((((-a0, -a0, 0), (0, 0, NEW_M), (a0, a0, 0)), 0.85, 2.6), (((0, 0, NEW_M), (a0, -a0, 0)), 0.35, 1.6)):
            c.move_to(*project(*pts[0]))
            for p in pts[1:]:
                c.line_to(*project(*p))
            c.set_source_rgba(*st.ink[:3], al)
            c.set_line_width(lw)
            c.stroke()
    return _cached("cased", lambda: _surface(draw, alpha=True))


# ---------------------------------------------------------------- the unbroken zoom
class Zoom:
    """Shows the scene at zoom z with Penny's shell at (sx, sy). Pictures at rising resolution, each about twice as fine as the last,
    lie on top of each other, all painted from the same stones, so nothing jumps on the way in."""
    STEP = 2.15
    L, UP, DOWN = 960, 1750, 1700                  # how far a picture reaches from the target, in its own pixels

    def __init__(self, st):
        self.st = st
        a = half(HERO_V)
        p, q = project(HERO_U - 1, -a, HERO_V + 0.015), project(HERO_U + 1, -a, HERO_V + HERO_H - 0.015)
        self.u = FOC / (DIST - HERO_U * SA - a * CA) / stone.M   # scene pixels per shell unit at z = 1
        B = stone.BOX
        self.T = ((p[0] + q[0]) / 2 - (B[0] + B[2]) / 2 * self.u, (p[1] + q[1]) / 2 - (B[1] + B[3]) / 2 * self.u)

    def z_for(self, s):
        """The zoom at which Penny's shell is drawn at scale s (radius about 92 s)."""
        return s / self.u

    def level(self, k):
        def build():
            z = self.STEP ** k
            w, h, e = 2 * self.L, self.UP + self.DOWN, 110
            sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
            c = cairo.Context(sf)
            c.translate(self.L, self.UP)
            c.scale(z, z)
            c.translate(-self.T[0], -self.T[1])
            world(c, self.st, z, (self.T[0] - self.L / z, self.T[1] - self.UP / z, self.T[0] + self.L / z, self.T[1] + self.DOWN / z))
            c.identity_matrix()                    # soft edges, so the finer picture melts into the coarser one
            c.set_operator(cairo.OPERATOR_DEST_OUT)
            for (x0, y0, x1, y1), box in (((0, 0, e, 0), (0, 0, e, h)), ((w, 0, w - e, 0), (w - e, 0, e, h)), ((0, 0, 0, e), (0, 0, w, e)), ((0, h, 0, h - e), (0, h - e, w, e))):
                g = cairo.LinearGradient(x0, y0, x1, y1)
                g.add_color_stop_rgba(0, 0, 0, 0, 1)
                g.add_color_stop_rgba(1, 0, 0, 0, 0)
                c.set_source(g)
                c.rectangle(*box)
                c.fill()
            return sf
        return _cached(("zoom", k), build)

    def draw(self, c, z, sx, sy):
        z = max(z, 1.0)
        lv = math.log(z) / math.log(self.STEP)
        k = int(math.floor(lv + 1e-9))
        c.save()
        c.translate(sx, sy)
        if k == 0:
            c.save()
            c.scale(z, z)
            c.translate(-self.T[0], -self.T[1])
            c.set_source_surface(today(self.st), 0, 0)
            c.get_source().set_extend(cairo.EXTEND_PAD)
            c.paint()
            c.restore()
        for j, a in ((k, 1.0), (k + 1, ease(clamp((lv - k - 0.31) / 0.34)))):
            if j == 0 or a <= 0:
                continue
            f = z / self.STEP ** j
            c.save()
            c.scale(f, f)
            c.set_source_surface(self.level(j), -self.L, -self.UP)
            c.get_source().set_filter(cairo.FILTER_GOOD)
            c.paint_with_alpha(a)
            c.restore()
        c.restore()
