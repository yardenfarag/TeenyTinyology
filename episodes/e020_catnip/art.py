"""Mochi on her feet, rubbing, and rolling in the catnip (e020). Her head is `mochi.draw_head`, her colours are Mochi's own.

`cat(c, st, x, y, s, pose, ...)` draws ONE rig in every pose, so she can go from standing to flat on her back without a cut.
(x, y) = the ground under her middle; she faces the viewer's right.

A pose is a flat dict of numbers (so any two poses can be blended, see `blend` and `Track`):
  hx hy / mx my / sx sy   spine points: hips, middle, shoulders (centres of the body)
  roll                    how far she has rolled towards the viewer, degrees: 0 on her feet, 90 on her side with the belly to us,
                          180 on her back. Coat, fur and leg roots sit ON the body and travel round with it.
  fs                      how long the legs look: 1 seen from the side, less when they point at us
  tw                      twist: how many degrees the shoulders are ahead of the hips in the roll
  nx ny hr yaw            head centre, head tilt (degrees), head turn (as in mochi.draw_head)
  fnx fny fna / ffx ..    near and far front paw: place, and the way the toes point (degrees, 0 = right, 90 = down)
  hnx hny hna hnb / hf..  near and far hind paw, toes, and the direction from the toes up to the heel joint
  t1x t1y .. t4x t4y      tail: its middle points and tip (the root follows the hips)

What a real cat does here (Wikimedia photos, Bol 2017, Uenoyama 2021), and what the drawing must keep:
  1. sniff, lick, chew, chin rub, cheek rub with the head tipped over, shoulder down first, then the hips, then the roll
  2. elbows point to the tail, knees to the head, the heel joint stands well off the ground
  3. four legs in every pose, each growing out of the body (no outline across its root)
  4. on her back: spine curved, front paws folded over the chest, hind legs bent and fallen open, head tipped back
  5. the saddle goes round with the body: on her back it lies on the ground and we see the cream belly
  6. walking: hind foot, then the front foot on the same side, then the other two; planted feet do not slide
  7. the belly is the palest part, with longer, looser fur
  8. soft pink pads show when the soles face us
"""
import math
from contextlib import contextmanager

import cairo

from characters import mochi
from engine.core import TAU, Palette, clamp, ease, ellipse, hexc, lerp, mix, prog, rng, shade

@contextmanager
def coat_of(fur, far, patch, iris, under="#ffffff", belly=None):
    """The same rig as another cat (never Mochi): every colour swapped for a moment, here and in mochi.py."""
    global FUR, FAR, PATCH, UNDER, UNDER_FAR, UNDER_TAIL, CREAM
    keep = FUR, FAR, PATCH, UNDER, UNDER_FAR, UNDER_TAIL, CREAM
    km = mochi.FUR, mochi.FUR_FAR, mochi.PATCH, mochi.IRIS, mochi.CREAM
    FUR = mochi.FUR = fur
    FAR = mochi.FUR_FAR = far
    PATCH = mochi.PATCH = patch
    UNDER, UNDER_FAR, UNDER_TAIL = fur.light, far.light, patch.light
    if belly:
        CREAM = mochi.CREAM = belly
    mochi.IRIS = iris
    try:
        yield
    finally:
        FUR, FAR, PATCH, UNDER, UNDER_FAR, UNDER_TAIL, CREAM = keep
        mochi.FUR, mochi.FUR_FAR, mochi.PATCH, mochi.IRIS, mochi.CREAM = km


def grey():
    return coat_of(Palette("#b9c0c6", "#dde3e6", "#8b949c", "#4e565e"), Palette("#a3abb2", "#c4cbd0", "#7b848c", "#464e56"),
                   Palette("#6f7a85", "#97a2ac", "#515b66"), hexc("#e2b04a"), belly=hexc("#f4f6f7"))


def ginger():
    """The cats in the test: nobody we have met (not the grey one who does not care)."""
    return coat_of(Palette("#e9a765", "#f8d2a0", "#bd7433", "#5c3314"), Palette("#d08f50", "#eabd88", "#a5642b", "#512c11"),
                   Palette("#c4702f", "#e39a5a", "#8f4c1b", "#4c280f"), hexc("#a9b84c"), belly=hexc("#fff3df"))


def wild():
    return coat_of(Palette("#c9ab7e", "#e6d1ac", "#947448", "#5a4326"), Palette("#b39569", "#d2b98f", "#806340", "#4c3820"),
                   Palette("#a88656", "#cdb084", "#74572f"), hexc("#d3b04c"), belly=hexc("#f1e4c9"))


FUR, FAR, PATCH, CREAM = mochi.FUR, mochi.FUR_FAR, mochi.PATCH, mochi.CREAM
PAD = hexc("#eb9a9c")
UNDER = hexc("#fff4e4")      # the paper under her wash: watercolour is see-through, she must not be
UNDER_FAR = hexc("#f1e2cd")
UNDER_TAIL = hexc("#f6d9b4")

# her build, along the spine (0 rump, 1 hips, 2 waist, 3 shoulders, 4 neck, 5 skull): how far the surface lies from the
# spine line towards her back, her sides and her belly. Rib cage and hips are round, the waist dips between them.
SHAPE = [(0.0, 52, 56, 56), (0.5, 64, 69, 65), (1.0, 73, 80, 70), (1.5, 64, 70, 62), (2.0, 56, 58, 63), (2.45, 64, 71, 78),
         (2.85, 81, 80, 88), (3.12, 82, 77, 86), (3.6, 62, 62, 70), (4.0, 51, 51, 55), (5.0, 47, 48, 47)]
FEMUR, TIBIA, META = 96.0, 98.0, 60.0
HUM, RAD = 82.0, 92.0

STAND = dict(fs=1.0, hx=-136, hy=-232, mx=-14, my=-236, sx=108, sy=-224, roll=0, tw=0, na=-6, nx=248, ny=-338, hr=0, yaw=0.80,
             fnx=110, fny=-13, fna=0, ffx=152, ffy=-16, ffa=0, hnx=-156, hny=-12, hna=0, hnb=-114, hfx=-98, hfy=-16, hfa=0, hfb=-112,
             t1x=-240, t1y=-232, t2x=-284, t2y=-196, t3x=-326, t3y=-192, t4x=-360, t4y=-238)
SNIFF = dict(STAND, hy=-230, my=-228, sx=100, sy=-204, na=14, nx=292, ny=-204, hr=12, yaw=0.80, fnx=100, ffx=158,
             t1x=-236, t1y=-252, t2x=-276, t2y=-276, t3x=-300, t3y=-322, t4x=-334, t4y=-348)
CHIN = dict(SNIFF, sx=104, sy=-208, na=-10, nx=306, ny=-236, hr=-22, yaw=0.55)            # neck stretched, chin pushed along the leaves
CHEEK = dict(SNIFF, hx=-134, sx=110, sy=-190, na=26, nx=308, ny=-172, hr=50, yaw=0.40, fnx=92, ffx=168)   # head tipped, cheek down
CHEEK2 = dict(SNIFF, hx=-134, sx=106, sy=-198, na=-22, nx=304, ny=-206, hr=-40, yaw=-0.1, fnx=96, ffx=164)  # the other cheek
BOW = dict(SNIFF, hx=-128, hy=-212, mx=-2, my=-186, sx=112, sy=-118, roll=24, tw=46, na=16, nx=276, ny=-84, hr=76, yaw=0.35,
           fnx=196, fny=-14, fna=0, ffx=226, ffy=-18, ffa=0, hnx=-144, hfx=-88, hnb=-124, hfb=-120,
           t1x=-226, t1y=-250, t2x=-272, t2y=-264, t3x=-308, t3y=-302, t4x=-330, t4y=-352)
SIDE = dict(fs=1.0, hx=-130, hy=-78, mx=-12, my=-64, sx=104, sy=-80, roll=86, tw=14, na=12, nx=252, ny=-68, hr=88, yaw=0.20,
            fnx=232, fny=20, fna=14, ffx=168, ffy=40, ffa=18, hnx=10, hny=16, hna=16, hnb=-168, hfx=-58, hfy=38, hfa=16, hfb=-160,
            t1x=-216, t1y=-46, t2x=-262, t2y=-16, t3x=-316, t3y=-8, t4x=-360, t4y=-42)
BACK = dict(fs=1.0, hx=-122, hy=-98, mx=-8, my=-60, sx=106, sy=-92, roll=172, tw=6, na=-12, nx=240, ny=-84, hr=158, yaw=0.15,
            fnx=146, fny=-216, fna=40, ffx=88, ffy=-228, ffa=20, hnx=-190, hny=-268, hna=-70, hnb=100, hfx=-66, hfy=-254, hfa=-35, hfb=140,
            t1x=-210, t1y=-74, t2x=-268, t2y=-30, t3x=-328, t3y=-26, t4x=-366, t4y=-66)
BACK2 = dict(BACK, hx=-130, hy=-92, mx=-10, my=-64, sx=110, sy=-84, roll=146, tw=-34, na=10, nx=246, ny=-76, hr=116, yaw=-0.1,
             fnx=200, fny=-186, fna=10, ffx=180, ffy=-140, ffa=30, hnx=-128, hny=-252, hna=-50, hnb=125, hfx=-26, hfy=-176, hfa=-10, hfb=160,
             t2x=-268, t2y=-40, t3x=-318, t3y=-64, t4x=-340, t4y=-116)
BACK3 = dict(BACK, hx=-116, hy=-100, mx=-2, my=-62, sx=104, sy=-98, roll=196, tw=34, na=-22, nx=238, ny=-92, hr=194, yaw=0.3,
             fnx=126, fny=-242, fna=-10, ffx=62, ffy=-214, ffa=160, hnx=-238, hny=-222, hna=-110, hnb=60, hfx=-112, hfy=-270, hfa=-60, hfb=110,
             t2x=-280, t2y=-18, t3x=-338, t3y=2, t4x=-388, t4y=-10)
BLISS = dict(SIDE, roll=98, hr=80, yaw=0.05, ny=-70, fnx=220, fny=32, fna=24, ffx=170, ffy=44, hnx=24, hny=20, hfx=-50, hfy=40)


# ------------------------------------------------------------------ blending
def _turned(a, b):
    """b as the nearest angle to a (so a heel joint never swings the long way round)."""
    return a + (b - a + 180) % 360 - 180


def blend(a, b, k):
    return {n: lerp(a[n], _turned(a[n], b[n]) if n in ("hnb", "hfb") else b[n], k) for n in a}


class Track:
    """Poses on a time line: [(t, pose), ...]; eased from key to key, held at the ends."""

    def __init__(self, keys):
        self.keys = keys

    def __call__(self, t):
        ks = self.keys
        if t <= ks[0][0]:
            return dict(ks[0][1])
        for (t0, a), (t1, b) in zip(ks, ks[1:]):
            if t < t1:
                return blend(a, b, ease(prog(t, t0, t1)))
        return dict(ks[-1][1])


class Flow(Track):
    """Like Track, but one unbroken movement through all the poses (no stop at each key)."""

    def __init__(self, keys):
        out = [(keys[0][0], dict(keys[0][1]))]
        for t, p in keys[1:]:
            q = dict(p)
            for n in ("hnb", "hfb"):
                q[n] = _turned(out[-1][1][n], q[n])
            out.append((t, q))
        self.keys = out

    def __call__(self, t):
        ks = self.keys
        if t <= ks[0][0]:
            return dict(ks[0][1])
        if t >= ks[-1][0]:
            return dict(ks[-1][1])
        i = next(j for j in range(len(ks) - 1) if t < ks[j + 1][0])
        (t0, a), (t1, b) = ks[i], ks[i + 1]
        h = t1 - t0
        f = (t - t0) / h

        def slope(j, n):
            if j in (0, len(ks) - 1):
                return 0.0
            (u, p), (v, m), (w, q) = ks[j - 1], ks[j], ks[j + 1]
            lo, hi = (m[n] - p[n]) / (v - u), (q[n] - m[n]) / (w - v)
            return 0.0 if lo * hi <= 0 else 2 * lo * hi / (lo + hi)      # never overshoots a key
        return {n: (2 * f ** 3 - 3 * f * f + 1) * a[n] + (f ** 3 - 2 * f * f + f) * h * slope(i, n) + (3 * f * f - 2 * f ** 3) * b[n]
                + (f ** 3 - f * f) * h * slope(i + 1, n) for n in a}


# From her side to her back. The legs are first tucked up against her belly, then they point at us (short, see `_ik`),
# and only then open upwards: the upper pair goes first, the lower pair follows.
TUCK = dict(blend(SIDE, BACK2, 0.34), roll=108, tw=8, hnx=-40, hny=-66, hna=2, hnb=-178, hfx=-74, hfy=-12, hfa=10, hfb=-172,
            fnx=186, fny=-66, fna=6, ffx=158, ffy=-12, ffa=14)
TURN = dict(blend(SIDE, BACK2, 0.67), roll=130, tw=-6, hnx=-66, hny=-176, hna=-26, hnb=-206, hfx=-62, hfy=-92, hfa=-4, hfb=-192,
            fnx=180, fny=-150, fna=8, ffx=160, ffy=-82, ffa=18)
OPEN = dict(blend(BACK2, BACK, 0.35), roll=150, tw=-12, hnx=-122, hny=-246, hna=-50, hnb=-236, hfx=-48, hfy=-176, hfa=-16, hfb=-206,
            fnx=172, fny=-200, fna=22, ffx=140, ffy=-160, ffa=24)


def wriggle(t, amp=1.0, speed=1.0):
    """On her back: a slow, boneless squirm from side to side. Hips and shoulders go opposite ways."""
    a = math.sin(t * 2.5 * speed)
    p = blend(BACK, BACK2, max(0.0, a) * amp) if a > 0 else blend(BACK, BACK3, -a * amp)
    b = math.sin(t * 2.5 * speed - 1.1)
    p["hx"] += 9 * b * amp
    p["sx"] -= 7 * b * amp
    p["my"] += 5 * a * amp
    p["fny"] += 14 * math.sin(t * 5.1 * speed) * amp
    p["fnx"] += 10 * math.cos(t * 5.1 * speed) * amp
    p["ffy"] += 12 * math.sin(t * 5.1 * speed + 1.9) * amp
    p["hny"] += 10 * math.sin(t * 3.7 * speed + 0.6) * amp
    p["hfx"] += 12 * math.sin(t * 3.7 * speed) * amp
    p["t4y"] += 34 * math.sin(t * 2.5 * speed - 1.6) * amp
    p["t3y"] += 14 * math.sin(t * 2.5 * speed - 0.9) * amp
    return p


def walk(dist, base=STAND, stride=150.0, lift=24.0):
    """Walking pose after `dist` units: the feet are planted at fixed places on the ground and swing forward one at a time
    (hind, same-side front, other hind, other front). Move the cat by `dist` in her own units and they do not slide."""
    p = dict(base)
    u = dist / stride
    duty = 0.64
    for leg, off in (("hn", 0.0), ("fn", 0.25), ("hf", 0.5), ("ff", 0.75)):
        ph = (u + off) % 1.0
        front = leg[0] == "f"
        home = {"hn": -128, "hf": -120, "fn": 128, "ff": 134}[leg]
        reach = stride * duty
        if ph < duty:                                        # on the ground, carried backwards under her
            fx, fy, lifted = home + reach / 2 - reach * (ph / duty), 0.0, 0.0
        else:
            k = (ph - duty) / (1 - duty)
            fx, fy = home - reach / 2 + reach * ease(k), -lift * math.sin(math.pi * k)
            lifted = math.sin(math.pi * k)
        p[leg + "x"], p[leg + "y"] = fx, (-13 if leg[1] == "n" else -15) + fy
        p[leg + "a"] = 38 * lifted if not front else 46 * lifted
        if not front:
            back = clamp((home - fx) / (reach / 2), -1, 1)
            p[leg + "b"] = -112 + 24 * back - 22 * lifted
    w = u * TAU
    p["hy"] += 3 * math.sin(2 * w)
    p["sy"] += 3 * math.sin(2 * w + 1.6)
    p["ny"] += 4 * math.sin(2 * w + 1.0)
    p["nx"] += 3 * math.sin(2 * w)
    p["t3y"] += 8 * math.sin(w)
    p["t4y"] += 18 * math.sin(w - 0.6)
    return p


# ------------------------------------------------------------------ geometry
def _spline(pts, n=10):
    """Catmull-Rom through points (tuples of any length)."""
    out = []
    m = len(pts)
    for i in range(m - 1):
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(m - 1, i + 2)]
        for j in range(n):
            t = j / n
            out.append(tuple(0.5 * (2 * b + (c_ - a) * t + (2 * a - 5 * b + 4 * c_ - d) * t * t + (3 * b - a - 3 * c_ + d) * t ** 3)
                             for a, b, c_, d in zip(p0, p1, p2, p3)))
    out.append(tuple(pts[-1]))
    return out


def _dirs(pts):
    d = []
    for i in range(len(pts)):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
        d.append(((b[0] - a[0]) / L, (b[1] - a[1]) / L))
    return d


def _tube(pts, caps=True):
    """Closed outline (a path function) of a limb given as [(x, y, radius), ...]."""
    d = _dirs(pts)
    left = [(x + dy * r, y - dx * r) for (x, y, r), (dx, dy) in zip(pts, d)]
    right = [(x - dy * r, y + dx * r) for (x, y, r), (dx, dy) in zip(pts, d)]
    out = list(left)
    for (x, y, r), (dx, dy), s in ((pts[-1], d[-1], 1), (pts[0], d[0], -1)):
        if s < 0:
            out += list(reversed(right))
        a0 = math.atan2(-dx, dy) if s > 0 else math.atan2(dx, -dy)
        out += [(x + r * math.cos(a0 + math.pi * j / 16), y + r * math.sin(a0 + math.pi * j / 16)) for j in range(1, 16)]

    def path(c):
        c.move_to(*out[0])
        for q in out[1:]:
            c.line_to(*q)
        c.close_path()
    return path


def _curve(keys, v):
    """Smooth value(s) at v from [(position, a, b, ..), ..] (cubic through uneven keys)."""
    v = max(keys[0][0], min(keys[-1][0], v))
    i = max(0, min(len(keys) - 2, next((j for j in range(len(keys) - 1) if v <= keys[j + 1][0]), 0)))
    k0, k1 = keys[i], keys[i + 1]
    p, q = keys[max(0, i - 1)], keys[min(len(keys) - 1, i + 2)]
    h = k1[0] - k0[0]
    f = (v - k0[0]) / h
    out = []
    for a, b, lo, hi in zip(k0[1:], k1[1:], p[1:], q[1:]):
        m0 = (b - lo) / (k1[0] - p[0]) * h if k1[0] > p[0] else 0.0
        m1 = (hi - a) / (q[0] - k0[0]) * h if q[0] > k0[0] else 0.0
        out.append((2 * f ** 3 - 3 * f * f + 1) * a + (f ** 3 - 2 * f * f + f) * m0 + (3 * f * f - 2 * f ** 3) * b + (f ** 3 - f * f) * m1)
    return out


def _hull(sp, dirs, side):
    """Outline of the body: side(i) = (radius above, radius below) the spine line at sample i; round at both ends."""
    up, lo = [], []
    for i, ((x, y), (dx, dy)) in enumerate(zip(sp, dirs)):
        a, b = side(i)
        up.append((x + dy * a, y - dx * a))
        lo.append((x - dy * b, y + dx * b))

    def even(q):                                             # no loops where the spine bends sharply, and a soft line
        out = [q[0]]
        for p, d in zip(q[1:], dirs[1:]):
            if (p[0] - out[-1][0]) * d[0] + (p[1] - out[-1][1]) * d[1] > 1.0:
                out.append(p)
        out[-1] = q[-1]
        for _ in range(14):
            out = [out[0]] + [((a[0] + 2 * b[0] + e[0]) / 4, (a[1] + 2 * b[1] + e[1]) / 4) for a, b, e in zip(out, out[1:], out[2:])] + [out[-1]]
        return out
    up, lo = even(up), even(lo)

    def cap(p, q, d):                                        # half an ellipse from p to q, bulging along d
        mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        r = math.hypot(p[0] - q[0], p[1] - q[1]) / 2
        return [(mx + (p[0] - mx) * math.cos(v) + d[0] * r * math.sin(v), my + (p[1] - my) * math.cos(v) + d[1] * r * math.sin(v))
                for v in (math.pi * j / 18 for j in range(1, 18))]
    out = up + cap(up[-1], lo[-1], dirs[-1]) + lo[::-1] + cap(lo[0], up[0], (-dirs[0][0], -dirs[0][1]))

    def path(c):
        c.move_to(*out[0])
        for q in out[1:]:
            c.line_to(*q)
        c.close_path()
    return path


def _tri(a, b, d):
    def path(c):
        c.move_to(*a[:2])
        c.line_to(*b[:2])
        c.line_to(*d[:2])
        c.close_path()
    return path


def _ball(x, y, r):
    return lambda c: ellipse(c, x, y, r, r)


def _ik(a, b, l1, l2, way, deep=0.0):
    """Joint between a and b for two bones, bending towards the direction `way`.
    deep 0..1: the limb points at us. Its missing length lies in depth, so the joint keeps its side when the paw swings past."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = max(1.0, math.hypot(dx, dy))
    if deep > 0:
        D = max(d, lerp(d, (l1 + l2) * 0.86, deep))
        e = (dx / D, dy / D, math.sqrt(max(0.0, 1 - (d / D) ** 2)))
        dot = way[0] * e[0] + way[1] * e[1]
        w = [way[0] - dot * e[0], way[1] - dot * e[1], -dot * e[2]]
        wl = math.sqrt(sum(v * v for v in w))
        if wl > 0.05 and D < l1 + l2:
            u = (l1 * l1 - l2 * l2 + D * D) / (2 * D)
            h = math.sqrt(max(0.0, l1 * l1 - u * u))
            return (a[0] + e[0] * u + w[0] / wl * h, a[1] + e[1] * u + w[1] / wl * h)
    if d > (l1 + l2) * 0.985:                                # out of reach: the leg stretches a little
        k = d / ((l1 + l2) * 0.985)
        l1, l2 = l1 * k, l2 * k
    if d < abs(l1 - l2) + 4:
        d = abs(l1 - l2) + 4
    u = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = math.sqrt(max(0.0, l1 * l1 - u * u))
    ex, ey = dx / max(1.0, math.hypot(dx, dy)), dy / max(1.0, math.hypot(dx, dy))
    q = [(a[0] + ex * u - ey * h * s, a[1] + ey * u + ex * h * s) for s in (1, -1)]
    return max(q, key=lambda p: (p[0] - a[0]) * way[0] + (p[1] - a[1]) * way[1])


def _under(c, parts, col):
    for p in parts:
        p(c)
        c.set_source_rgba(*col[:3], 1)
        c.fill()


def _mixpal(a, b, k):
    return Palette(mix(a.base, b.base, k), mix(a.light, b.light, k), mix(a.dark, b.dark, k), mix(a.line, b.line, k))


# ------------------------------------------------------------------ the cat
def cat(c, st, x, y, s, pose, eyes=1.0, happy=0.0, ear=0.0, tongue=0.0, breathe=0.0, pads=0.0, shadow=1.0, paws_front=None,
        oil=0.0, glow=0.0, stripes=None, t=0.0, head=True, press=0.0):
    """paws_front: draw the front legs over the head (default: once she is past lying on her side).
    press 0..1: her cheek is pushed against something on the right: the face gives a little.
    oil 0..1: a soft green-gold shine on the fur that touched the leaves.
    glow 0..1: her own feel-good chemicals, gold specks spreading from her head through her body."""
    P = pose
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    if shadow:
        low = clamp((P["roll"]) / 80)
        st.shadow(c, (P["hx"] + P["sx"]) / 2 + 14, 4, lerp(250, 330, low), lerp(20, 26, low), 0.20 * shadow)
    br = 1 + 0.02 * breathe

    # ---- the body: one bent tube from the rump to the base of the skull
    hr = math.radians(P["hr"])
    head_c = (P["nx"], P["ny"])
    lx, ly = -24 * P["yaw"], 9                               # where the skull meets the neck, in the head's own frame
    nape = (head_c[0] + lx * math.cos(hr) - ly * math.sin(hr), head_c[1] + lx * math.sin(hr) + ly * math.cos(hr))
    ax = (P["sx"] - P["hx"], P["sy"] - P["hy"])
    al = math.hypot(*ax) or 1
    ax = (ax[0] / al, ax[1] / al)
    hp, sh = (P["hx"], P["hy"]), (P["sx"], P["sy"])
    sag = P["my"] - (hp[1] + sh[1]) / 2                      # how the back is bent: the rump follows the same curve
    nk = (nape[0] - sh[0], nape[1] - sh[1])
    nl = math.hypot(*nk) or 1
    arch = P["na"]                                           # the neck bends: + up over the shoulder, then down to the head
    keys = [(hp[0] - 46 * ax[0], hp[1] - 46 * ax[1] - 0.30 * sag + 6), hp, (P["mx"], P["my"]), sh,
            (lerp(sh[0], nape[0], 0.56) + nk[1] / nl * arch, lerp(sh[1], nape[1], 0.56) - nk[0] / nl * arch), nape]
    sp = _spline(keys, 14)
    dirs = _dirs(sp)
    n = len(sp) - 1
    girth = [_curve(SHAPE, i / 14) for i in range(n + 1)]
    girth = [(a, b * br, d * br) for a, b, d in girth]

    def roll_at(u):
        return P["roll"] + P["tw"] * (clamp(u) - 0.40)

    def reach(i, th):
        """Distance from the spine line to her surface at sample i, th degrees round the body."""
        k = math.cos(math.radians(th))
        a, b, d = girth[i]
        return lerp(b, a if k > 0 else d, k * k)

    def at(u, th):
        """Point on the body: u 0 rump .. 1 skull, th degrees round it (0 back, 180 belly); returns x, y, depth (>0 towards us)."""
        i = clamp(u) * n
        i0 = min(int(i), n - 1)
        f = i - i0
        px, py = (lerp(a, b, f) for a, b in zip(sp[i0], sp[i0 + 1]))
        dx, dy = dirs[i0]
        r = lerp(reach(i0, th), reach(i0 + 1, th), f)
        a = math.radians(th - roll_at(u))
        if u < 0:                                            # round the end of the rump
            v = min(1.0, -u / 0.12) * math.pi / 2
            px, py, r = px - dx * 54 * math.sin(v), py - dy * 54 * math.sin(v), r * math.cos(v)
        o = math.cos(a) * r
        return px + dy * o, py - dx * o, math.sin(a)

    def root(u, th, k):
        px, py, z = at(u, th)
        qx, qy, _ = at(u, th + 180)
        cx, cy = (px + qx) / 2, (py + qy) / 2
        return lerp(cx, px, k), lerp(cy, py, k), z

    # ---- legs
    fwd = lambda u: dirs[min(n, int(u * n))]
    legs = []
    deep = ease(clamp((P["roll"] - 92) / 20)) * ease(clamp((176 - P["roll"]) / 24))
    for nm, th in (("fn", 146), ("ff", 214), ("hn", 140), ("hf", 220)):
        front = nm[0] == "f"
        u = 0.60 if front else 0.17
        rx, ry, z = root(u, th, 0.48 if front else 0.36)
        d = fwd(u)
        px, py, pa = P[nm + "x"], P[nm + "y"], math.radians(P[nm + "a"])
        if front:
            wx, wy = px - 10 * math.cos(pa) + 8 * math.sin(pa), py - 10 * math.sin(pa) - 10 * math.cos(pa)
            el = _ik((rx, ry), (wx, wy), HUM * P["fs"], RAD * P["fs"], (-d[0], -d[1]), deep)
            j = [(rx, ry, 40), (*el, 27), (wx, wy, 18.5), (px, py, 17)]
        else:
            hb = math.radians(P[nm + "b"])
            hk = (px + META * P["fs"] * math.cos(hb) - 6 * math.cos(pa), py + META * P["fs"] * math.sin(hb) - 6 * math.sin(pa))
            kn = _ik((rx, ry), hk, FEMUR * P["fs"], TIBIA * P["fs"], d, deep)
            j = [(rx, ry, 62), (*kn, 40), (*hk, 19), (lerp(hk[0], px, 0.6), lerp(hk[1], py, 0.6), 17), (px, py, 17)]
        legs.append(dict(nm=nm, z=z, j=j, pa=pa, front=front))

    def draw_leg(L, behind):
        pal = _mixpal(FAR, FUR, clamp((L["z"] + 0.25) / 0.5))
        j, pa = L["j"], L["pa"]
        pts = _spline(j, 14)
        pts = [(a, b, max(9.0, r)) for a, b, r in pts]
        px, py = j[-1][0] + 9 * math.cos(pa), j[-1][1] + 9 * math.sin(pa)
        paw = lambda cc: ellipse(cc, px, py, 29, 19, pa)
        parts = [_tube(pts), paw] + [_ball(*q) for q in j[1:-1]]
        ham = 1 - clamp((P["roll"] - 34) / 40)
        if not L["front"] and ham > 0.05:                    # the back of the thigh runs straight down to the heel joint
            a, b = j[0], j[2]
            parts.append(_tube(_spline([(a[0] - 10, a[1], 54 * ham), (lerp(a[0], b[0], 0.55) - 1, lerp(a[1], b[1], 0.55), 31 * ham),
                                        (b[0], b[1], 18 * ham)], 10)))
            parts.append(_tri(a, j[1], b))
        seed = {"fn": 45, "ff": 46, "hn": 47, "hf": 48}[L["nm"]]
        c.push_group()
        _under(c, parts, mix(UNDER_FAR, UNDER, clamp((L["z"] + 0.25) / 0.5)))
        st.silhouette(c, parts, pal, (j[0][0] + px) / 2, (j[0][1] + py) / 2, 90, seed=seed)
        _toes(c, px, py, pa, pads if L["z"] > -0.2 or P["roll"] > 120 else 0.0)
        # inner fur strokes along the leg
        for k in range(5, len(pts) - 9, 5):
            a, b, r = pts[k]
            dx, dy = pts[k + 1][0] - a, pts[k + 1][1] - b
            q = math.hypot(dx, dy) or 1
            o = r * (0.45 if k % 2 else -0.35)
            X, Y = a - dy / q * o, b + dx / q * o
            c.move_to(X, Y)
            c.line_to(X + dx / q * 13, Y + dy / q * 13)
            c.set_source_rgba(*FUR.dark[:3], 0.30)
            c.set_line_width(2)
            c.stroke()
        leg = c.pop_group()
        if behind:
            c.set_source(leg)
            c.paint()
            return
        # its root melts into the body (no outline across it), but a paw folded back over the root stays whole.
        # The mask is drawn tiny and stretched, so it has no hard edge anywhere.
        q = 11.0
        small = cairo.ImageSurface(cairo.FORMAT_ARGB32, 92, 72)
        m = cairo.Context(small)
        m.set_source_rgba(0, 0, 0, 1)
        m.paint()
        m.scale(1 / q, 1 / q)
        m.translate(500, 560)
        m.set_operator(cairo.OPERATOR_DEST_OUT)
        rx, ry, rr = j[0]
        kx, ky, kr = j[1]
        r0 = rr + 11
        g = cairo.RadialGradient(rx, ry, r0, rx, ry, max(r0 + 8, rr * 1.04 + math.hypot(kx - rx, ky - ry) * 0.40))
        g.add_color_stop_rgba(0, 0, 0, 0, 1)
        g.add_color_stop_rgba(1, 0, 0, 0, 0)
        m.set_source(g)
        m.paint()
        m.set_operator(cairo.OPERATOR_OVER)
        wx, wy = j[2][:2]
        g = cairo.LinearGradient(lerp(kx, wx, 0.10), lerp(ky, wy, 0.10), lerp(kx, wx, 0.55), lerp(ky, wy, 0.55))
        g.add_color_stop_rgba(0, 0, 0, 0, 0)
        g.add_color_stop_rgba(1, 0, 0, 0, 1)
        m.set_source(g)
        _tube([(a, b, r + 7) for a, b, r in pts[14:]])(m)
        m.fill()
        ellipse(m, px, py, 39, 29, pa)
        m.set_source_rgba(0, 0, 0, 1)
        m.fill()
        small.flush()
        soft = cairo.SurfacePattern(small)
        soft.set_filter(cairo.FILTER_BILINEAR)
        soft.set_extend(cairo.EXTEND_PAD)
        soft.set_matrix(cairo.Matrix(1 / q, 0, 0, 1 / q, 500 / q, 560 / q))
        c.set_source(leg)
        c.mask(soft)

    c.push_group()
    ink = getattr(st, "ink", FUR.line)

    # ---- tail, from the end of the spine
    bx, by, _ = at(0.03, lerp(28, 60, clamp(P["roll"] / 180)))
    bx2 = keys[0][0] - 46 * ax[0], keys[0][1] - 46 * ax[1]
    rt = (lerp(bx, bx2[0], 0.6), lerp(by, bx2[1], 0.6))
    tp = _spline([(*rt, 20), (P["t1x"], P["t1y"], 18.5), (P["t2x"], P["t2y"], 17), (P["t3x"], P["t3y"], 15.5), (P["t4x"], P["t4y"], 12)], 7)

    def tail():
        path = _tube(tp)
        _under(c, [path], UNDER_TAIL)
        st.silhouette(c, [path], PATCH, P["t2x"], P["t2y"], 90, seed=51)
        c.save()
        path(c)
        c.clip()
        ex, ey = tp[-1][:2]
        g = cairo.RadialGradient(ex, ey, 0, ex, ey, 46)
        g.add_color_stop_rgba(0, *CREAM[:3], 1)
        g.add_color_stop_rgba(0.6, *CREAM[:3], 1)
        g.add_color_stop_rgba(1, *CREAM[:3], 0)
        c.set_source(g)
        c.paint()
        c.restore()
        for k in range(2, len(tp) - 6, 2):
            (a, b, r), (a2, b2, _) = tp[k], tp[k + 1]
            q = math.hypot(a2 - a, b2 - b) or 1
            for o in (-0.4, 0.3):
                X, Y = a - (b2 - b) / q * r * o, b + (a2 - a) / q * r * o
                c.move_to(X, Y)
                c.line_to(X + (a2 - a) / q * 12, Y + (b2 - b) / q * 12)
                c.set_source_rgba(*PATCH.dark[:3], 0.35)
                c.set_line_width(2)
                c.stroke()

    back = [L for L in legs if L["z"] <= 0]
    fore = [L for L in legs if L["z"] > 0]
    for L in fore:                                           # which leg lies on top: keep it while they cross, change when they are apart
        L["top"] = L["z"] + (0.9 if L["nm"][1] == "n" and 60 < P["roll"] < 127 else 0.0)
    tail()
    for L in back:
        draw_leg(L, True)

    # ---- body
    body = [_hull(sp, dirs, lambda i: (reach(i, roll_at(i / n)), reach(i, roll_at(i / n) + 180)))]
    for L in fore:                                           # the upper part of every near leg belongs to the body's outline
        a, b = L["j"][0], L["j"][1]
        k = 0.62 if L["front"] else 0.80
        body.append(_tube([(a[0], a[1], a[2] - 2), (lerp(a[0], b[0], k / 2), lerp(a[1], b[1], k / 2), lerp(a[2], b[2], k / 2) - 2),
                           (lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k) - 3)]))
        ham = 1 - clamp((P["roll"] - 34) / 40)
        if not L["front"] and ham > 0.05:
            b = L["j"][2]
            body.append(_tube(_spline([(a[0] - 10, a[1], 52 * ham), (lerp(a[0], b[0], 0.55) - 1, lerp(a[1], b[1], 0.55), 29 * ham)], 6)))
            body.append(_tri(a, L["j"][1], (lerp(a[0], b[0], 0.6), lerp(a[1], b[1], 0.6))))
    _under(c, body, UNDER)
    bcx, bcy = P["mx"], P["my"]
    st.silhouette(c, body, FUR, bcx, bcy, 210, seed=31)
    c.save()
    c.push_group()
    _coat(c, st, at, roll_at, bcx, bcy, stripes)
    coat = c.pop_group()
    c.push_group()
    for p in body:
        p(c)
        c.set_source_rgba(1, 1, 1, 1)
        c.fill()
    m = c.pop_group()
    c.set_source(coat)
    c.mask(m)
    c.restore()

    if paws_front is None:
        paws_front = P["roll"] > 100

    def the_head():
        c.save()
        c.translate(*head_c)
        c.scale(1 - 0.10 * press, 1 + 0.045 * press)
        c.rotate(hr)
        _under(c, [mochi.head_path_fn(P["yaw"])], UNDER)
        mochi.draw_head(c, st, 0, 0, 1.0, P["yaw"], eyes, tongue, ear, happy)
        c.restore()

    for L in sorted(fore, key=lambda L: L["top"]):
        if not (L["front"] and paws_front):
            draw_leg(L, False)
    if head:
        the_head()
    if paws_front:
        for L in back:                                       # legs in the air stand clear of the body: the far one behind
            pass
        for L in sorted(fore, key=lambda L: L["top"]):
            if L["front"]:
                draw_leg(L, False)
    if glow > 0:
        r = rng(19)
        for i in range(64):
            u = 0.97 - ((t * 0.30 + r.random()) % 1.0) * 0.93
            px, py, z = at(u, roll_at(u) + r.uniform(18, 162))
            rad = r.uniform(5, 9.5)
            a = glow * (0.6 + 0.4 * math.sin(t * 4 + i * 2.1)) * min(1.0, (u - 0.04) * 8)
            g = cairo.RadialGradient(px, py, 0, px, py, rad * 2.1)
            g.add_color_stop_rgba(0, 1, 0.93, 0.55, max(0.0, a))
            g.add_color_stop_rgba(0.4, 1, 0.75, 0.25, max(0.0, 0.85 * a))
            g.add_color_stop_rgba(1, 1, 0.65, 0.2, 0)
            c.set_source(g)
            c.arc(px, py, rad * 2.1, 0, TAU)
            c.fill()
    if oil > 0:
        r = rng(8)
        for i in range(26):
            px, py, z = at(r.uniform(0.2, 0.95), r.uniform(0, 360))
            if z > 0:
                a = oil * z * (0.45 + 0.4 * math.sin(t * 3 + i * 1.7))
                g = cairo.RadialGradient(px, py, 0, px, py, 11)
                g.add_color_stop_rgba(0, 0.93, 0.93, 0.45, max(0.0, a))
                g.add_color_stop_rgba(1, 0.75, 0.85, 0.35, 0)
                c.set_source(g)
                c.arc(px, py, 11, 0, TAU)
                c.fill()
    c.pop_group_to_source()
    c.paint()
    c.restore()


def _coat(c, st, at, roll_at, cx, cy, stripes=None):
    """The saddle, the pale belly and the fur strokes, all fixed to the body's surface."""
    def band(th, half, u0, u1, e=2.0, wob=0.0):
        """A soft oval on the body: angles th +- half at its widest, along u0..u1."""
        top, bot = [], []
        m = 44
        for i in range(m + 1):
            f = i / m
            u = max(-0.12, lerp(u0, u1, f))
            h = half * math.sqrt(max(0.0, 1 - abs(2 * f - 1) ** e)) + 0.01
            h *= 1 + wob * (0.55 * math.sin(f * 11 + 1.0) + 0.45 * math.sin(f * 23 + 2.4))
            R = roll_at(u)
            c0 = (th - R) % 360
            best = None
            for o in (-360, 0, 360):                         # the part of [c0-h, c0+h] that faces us (0..180)
                a, b = max(0.0, c0 - h + o), min(180.0, c0 + h + o)
                if b > a and (best is None or b - a > best[1] - best[0]):
                    best = (a, b)
            if best is None:
                continue
            x0, y0, _ = at(u, best[0] + R)
            x1, y1, _ = at(u, best[1] + R)
            if best[0] <= 0.01:                              # run past the edge, so no sliver of cream shows there
                mx, my, _ = at(u, 90 + R)
                x0, y0 = mx + (x0 - mx) * 1.12, my + (y0 - my) * 1.12
            if best[1] >= 179.99:
                mx, my, _ = at(u, 90 + R)
                x1, y1 = mx + (x1 - mx) * 1.12, my + (y1 - my) * 1.12
            top.append((x0, y0))
            bot.append((x1, y1))
        if len(top) < 3:
            return None
        q = top + bot[::-1]

        def path(cc):
            cc.move_to(*q[0])
            for p in q[1:]:
                cc.line_to(*p)
            cc.close_path()
        return path

    for k in range(9):                                       # pale belly, soft-edged
        half, a = 92 - 7 * k, 0.15
        p = band(180, half, 0.13 + 0.03 * k, 0.99 - 0.004 * k)
        if p:
            p(c)
            c.set_source_rgba(*CREAM[:3], a)
            c.fill()
    for k in range(7):                                       # her white chest and throat
        p = band(180, 88 - 10 * k, 0.56 + 0.014 * k, 0.97 - 0.012 * k)
        if p:
            p(c)
            c.set_source_rgba(*CREAM[:3], 0.20)
            c.fill()
    c.push_group()                                           # the saddle lies over her back and thins out down her side
    for k, (half, a) in enumerate(((92, 0.16), (85, 0.22), (78, 0.30), (70, 0.45), (60, 0.65), (48, 1.0))):
        p = band(5, half, -0.16 + 0.010 * k, 0.60 - 0.016 * k, 2.2, 0.10)
        if p:
            p(c)
            c.set_source_rgba(0, 0, 0, a)
            c.fill()
    fade = c.pop_group()
    p = band(5, 100, -0.16, 0.62, 2.2)
    if p:
        c.push_group()
        st.fill_only(c, p, PATCH, cx - 60, cy, 130, seed=32)
        c.pop_group_to_source()
        c.mask(fade)
    r = rng(78)
    for _ in range(150):                                     # its edge is fur: caramel hairs run on into the cream
        u = r.uniform(-0.06, 0.60)
        side = r.choice((-1, 1))
        h = 74 * math.sqrt(max(0.0, 1 - abs(2 * (u + 0.16) / 0.76 - 1) ** 2.2))
        th = 5 + side * (h + r.uniform(-16, 20))
        x0, y0, z = at(u + 0.02, th)
        if z < 0.05:
            continue
        x1, y1, _ = at(max(-0.11, u - 0.035), th + side * 9)
        c.move_to(x0, y0)
        c.line_to(x1, y1)
        c.set_source_rgba(*mix(PATCH.base, PATCH.dark, r.uniform(0, 0.35))[:3], 0.50 * min(1.0, z * 2))
        c.set_line_width(r.uniform(2.0, 3.4))
        c.stroke()
    if stripes is not None:                                  # a striped wild cat
        for k in range(9):
            u = 0.08 + 0.095 * k
            p = band(0, 112, u, u + 0.042, 1.5)
            if p:
                p(c)
                c.set_source_rgba(*stripes[:3], 0.55)
                c.fill()
    r = rng(77)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(230):                                     # fur: short strokes that lie towards the tail
        u, th = r.uniform(0.02, 0.97), r.uniform(0, 360)
        x0, y0, z = at(u, th)
        if z < 0.12:
            continue
        belly = abs((th - 180 + 180) % 360 - 180) < 75
        L = r.uniform(0.030, 0.05) * (1.5 if belly else 1.0)
        x1, y1, _ = at(max(0.0, u - L), th + r.uniform(-9, 9))
        saddle = u < 0.5 and (th < 52 or th > 308)
        col = PATCH.dark if saddle else FUR.dark
        c.move_to(x0, y0)
        c.line_to(x1, y1)
        c.set_source_rgba(*col[:3], (0.42 if saddle else 0.34) * min(1.0, z * 1.6))
        c.set_line_width(r.uniform(1.5, 2.5))
        c.stroke()
    g = cairo.LinearGradient(0, cy - 60, 0, cy + 95)         # the underside turns away from the light
    g.add_color_stop_rgba(0, 0.45, 0.28, 0.16, 0)
    g.add_color_stop_rgba(1, 0.45, 0.28, 0.16, 0.20)
    c.set_source(g)
    c.paint()


def _toes(c, px, py, pa, pads):
    c.save()
    c.translate(px, py)
    c.rotate(pa)
    if pads > 0:
        for (tx, ty, rx, ry) in ((-6, 1, 10, 8.5), (12, -10, 4.6, 4), (18, -3.2, 4.6, 4), (18, 4.6, 4.6, 4), (11, 11, 4.4, 3.8)):
            ellipse(c, tx, ty, rx, ry)
            c.set_source_rgba(*PAD[:3], 0.9 * pads)
            c.fill()
    if pads < 1:
        for dy in (-5, 5):
            c.move_to(13, dy - 1)
            c.curve_to(19, dy - 1, 24, dy, 27, dy * 1.1)
            c.set_source_rgba(*shade(FUR.dark, -0.1)[:3], 0.8 * (1 - pads))
            c.set_line_width(2.2)
            c.stroke()
    c.restore()


MOUTH_AT = (52, 33)          # head-local, when she looks right


def tongue(c, x, y, s, pose, k, up):
    """A pink tongue reaching forward out of her mouth. k 0..1 how far out; up 0..1 sweeps it from below the leaf to above it."""
    if k <= 0.02:
        return
    c.save()
    c.translate(*head_point(x, y, s, pose, MOUTH_AT))
    c.rotate(math.radians(pose["hr"]) + lerp(0.75, -0.25, up))
    c.scale(s, s)
    L = 14 + 34 * k
    c.translate(-4, -4)
    c.move_to(0, -5)                                         # a soft spoon: narrow at the lips, wide and round at the tip
    c.curve_to(L * 0.35, -9, L * 0.62, -13 - 3 * up, L * 0.86, -10 - 3 * up)
    c.curve_to(L * 1.08, -7, L * 1.08, 6, L * 0.86, 9)
    c.curve_to(L * 0.62, 12, L * 0.35, 8, 0, 5)
    c.curve_to(-6, 3, -6, -3, 0, -5)
    c.close_path()
    c.set_source_rgba(*hexc("#f0919c"))
    c.fill_preserve()
    c.set_source_rgba(*hexc("#8e3f4b")[:3], 0.75)
    c.set_line_width(1.8)
    c.stroke()
    c.move_to(L * 0.18, -0.5)
    c.curve_to(L * 0.4, -1.5, L * 0.6, -1.5, L * 0.80, -2)
    c.set_source_rgba(*hexc("#c85f6e")[:3], 0.65)
    c.set_line_width(1.8)
    c.stroke()
    c.restore()


def head_point(x, y, s, pose, p=(0, 0)):
    """World point of a head-local point (the nose is about (54, 12) when she looks right)."""
    a = math.radians(pose["hr"])
    return (x + s * (pose["nx"] + p[0] * math.cos(a) - p[1] * math.sin(a)), y + s * (pose["ny"] + p[0] * math.sin(a) + p[1] * math.cos(a)))
