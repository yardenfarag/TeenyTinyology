"""The cougar of e031 (unnamed extra): one calm standing pose on a rock, facing left, head turned to us. Body, legs and tail follow the
proportions of photos of cougars in snow: rump higher than the shoulders, small head, thick forelegs, a tail almost as long as the body.

draw(c, st, x, y, s, ...) — (x, y) = the ground under the middle; s = 1 is about 690 wide with the tail.
pose: wag (phase of the tail tip), breathe (-1..1), blink (0..1), look (dx, dy), nod, turn (-1 .. 1 small head turn), alpha
draw_droppings / draw_track: what it leaves behind in the snow."""
import math

import cairo
import numpy as np

from characters.barley import _cross, _edge, _hair
from characters.pancake import _glow, _ink, _masked, _union
from characters.ziggy import _band, _fill, _poly, _smooth
from engine.core import TAU, Palette, clamp, ease, hexc, lerp, mix, rng

PAL = Palette("#b98d60", "#dfc196", "#805c3c", "#38281c")
FAR = Palette(*(mix(q, hexc("#2a2430"), 0.28) for q in (PAL.base, PAL.light, PAL.dark, PAL.line)))
PALE, DARK, RUST = hexc("#f3e4ca"), hexc("#3a2b24"), hexc("#9a6336")
EYE, NOSE = hexc("#b9a24a"), hexc("#b5786a")

BACK = [(118, 232), (150, 205), (185, 191), (235, 180), (275, 159), (310, 140), (350, 127), (400, 120), (470, 117), (520, 117), (560, 127), (592, 148), (620, 172), (640, 205), (645, 245)]
BELLY = [(632, 285), (612, 322), (580, 338), (520, 330), (440, 320), (395, 322), (370, 332), (340, 344), (300, 354), (255, 362), (212, 362), (175, 346), (140, 312), (116, 270)]
FORE = [(232, 370), (232, 415), (222, 438), (201, 455), (180, 462), (167, 472), (172, 480), (210, 481), (236, 480), (250, 468), (258, 446), (272, 418), (288, 386), (312, 345), (320, 290), (250, 290)]
HIND = [(392, 335), (404, 365), (420, 385), (429, 405), (424, 424), (402, 440), (372, 451), (345, 455), (331, 462), (331, 474), (346, 480), (380, 480), (432, 480), (460, 471), (477, 446), (485, 424),
        (482, 398), (490, 366), (520, 320), (500, 250), (410, 260)]
HIND2 = [(500, 360), (503, 410), (520, 430), (526, 445), (521, 457), (507, 466), (505, 476), (540, 480), (566, 478), (577, 455), (590, 427), (592, 408), (581, 394), (571, 370), (566, 340), (510, 330)]
TAIL = [(600, 190), (628, 190), (644, 235), (643, 295), (648, 350), (668, 400), (700, 434), (733, 452), (768, 452)]
OX, OY = 430, 480


def _p(q):
    """Photo point to local: everything above the paws is lifted, so the legs are long and the body slim."""
    x, y = q
    return (x - OX) * 1.04, y - 46 * clamp((446 - y) / 90) - OY


_fur = {}


def _hairs():
    if not _fur:
        r, L = rng(6100), []
        xs, ys = [q[0] for q in BACK], [q[1] for q in BACK]
        ux, uy = [q[0] for q in BELLY[::-1]], [q[1] for q in BELLY[::-1]]
        while len(L) < 3600:
            x, v = r.uniform(125, 640), r.random()
            t, b = float(np.interp(x, xs, ys)), float(np.interp(x, ux, uy))
            L.append((*_p((x, lerp(t, b, v))), v, r.random(), r.uniform(0.7, 1.3), r.uniform(-0.25, 0.25)))
        _fur["b"] = sorted(L, key=lambda h: -h[1])
    return _fur["b"]


def _leg_hairs(c, pts, pal, seed, n=300, al=0.32):
    poly, r = _smooth([_p(q) for q in pts], closed=True), rng(seed)
    for _ in range(n):
        y, kd, u, a = r.uniform(-175, -22), r.random(), r.random(), r.uniform(-0.2, 0.2)
        q = _cross(poly, y)
        if len(q) > 1:
            _hair(c, lerp(q[0] + 3, q[-1] - 5, u), y, 1.45 + a, 11, 1.0, 1, pal.dark if kd < 0.5 else pal.light, al)


def _leg(c, st, pts, pal, pale):
    path = _poly(_smooth([_p(q) for q in pts], closed=True))
    _fill(c, path, pal.base)
    _union(c, st, [path], pal, _p(pts[0])[0] + 30, -100, 110, 6110, ink=34)

    def coat():
        toe = min(pts, key=lambda q: q[0])
        _glow(c, *_p((toe[0] + 40, 470)), 70, pale, 0.45, 0.5)
        g = cairo.LinearGradient(0, -190, 0, -80)
        g.add_color_stop_rgba(0, 0.1, 0.07, 0.08, 0.45)
        g.add_color_stop_rgba(1, 0.1, 0.07, 0.08, 0)
        c.set_source(g)
        c.paint()
    _masked(c, [path], coat)
    _leg_hairs(c, pts, pal, 6111)
    _toes(c, pts, pal)


def _toes(c, pts, pal):
    x0 = min(q[0] for q in pts)
    for dx in (14, 27, 41):
        _ink(c, [_p((x0 + dx + 3, 463)), _p((x0 + dx - 2, 470)), _p((x0 + dx, 478))], 2.4, pal.line, 0.7)


def _head(c, st, blink, look, turn, seed=6150, neck=True):
    """neck: the right side melts into the neck; False = the head alone, with a furry edge all round."""
    t = 9 * turn
    for q in (-1, 1):                                       # short round ears, dark behind
        bx, by = 36 * q + t * 0.3, -44
        ear = _poly(_smooth([(bx - 19 * q, by + 4), (bx - 12 * q, by - 24), (bx + 8 * q, by - 38), (bx + 24 * q, by - 26), (bx + 22 * q, by + 4), (bx + 10 * q, by + 22)], closed=True))
        st.part(c, ear, Palette("#8f6f52", "#b8946c", "#4e3b30", "#38281c"), bx, by - 10, 30, seed=seed + q)
        _fill(c, _poly(_smooth([(bx - 8 * q, by + 2), (bx - 4 * q, by - 18), (bx + 7 * q, by - 28), (bx + 16 * q, by - 18), (bx + 13 * q, by + 4)], closed=True)), mix(PALE, PAL.dark, 0.35), 0.95)
        for i in range(9):
            _hair(c, bx + lerp(-10, 12, i / 8) * q, by + 6, -math.pi / 2 + (i / 8 - 0.5) * 0.5 * q, 22 + 5 * (i % 3), 1.2, 1, PALE, 0.8)
    half = [(0, -55), (22, -52), (38, -40), (47, -18), (49, 4), (45, 24), (36, 42), (27, 59), (15, 71), (0, 75)]
    path = _poly(_smooth(half + [(-a, b) for a, b in half[-2:0:-1]], closed=True))
    right = _smooth(half)                                   # fur breaks the edge of the head instead of a drawn line
    left = [(-a, b) for a, b in right]
    ln = lambda u: 5 + 6 * math.sin(math.pi * clamp((u - 0.15) / 0.8))
    if neck:                                                # the cheek hairs run over into the neck
        r = rng(6170)
        for _ in range(420):
            y, v, kd = r.uniform(-48, 62), r.random(), r.random()
            x = float(np.interp(y, [b for _, b in right], [a for a, _ in right]))
            _hair(c, x - 8 + 22 * v, y + 8 * v, lerp(-0.25, 1.05, (y + 48) / 110) + r.uniform(-0.2, 0.2), r.uniform(14, 26), 1.7, 2, (PAL.base, PAL.dark, PAL.light, RUST)[int(kd * 4)], 0.55 * (1 - 0.6 * v))
    _edge(c, right, ln, 6171, 2.0, 1, 0.55, (PAL.dark, PAL.base, PAL.light), PAL.base if neck else PAL.line)
    _edge(c, left, ln, 6172, 2.0, -1, 0.55, (PAL.light, PAL.base, PAL.base), PAL.line)
    _fill(c, path, PAL.base)

    def coat():
        _glow(c, 0, -50, 46, RUST, 0.22, 0.7)
        _glow(c, 0, -20, 60, PAL.dark, 0.22)
        for q in (-1, 1):
            _glow(c, 46 * q, 22, 30, PALE, 0.55)
            _glow(c, 27 * q + t, -21, 17, PALE, 0.85, 0.5, 0.25 * q)
            _glow(c, 31 * q + t, 10, 17, PALE, 0.85, 0.55)
            _glow(c, 15 * q + t, -8, 15, mix(PAL.dark, DARK, 0.3), 0.55, 1.3)        # shade beside the bridge
        _glow(c, t, 0, 15, PAL.light, 0.8, 1.7)
        _glow(c, t, 66, 34, PALE, 1.0, 0.7)
        r = rng(6160)
        for _ in range(420):
            x, y, kd = r.uniform(-58, 58), r.uniform(-56, 40), r.random()
            if math.hypot(abs(x - t) - 27, y + 5) < 13:
                continue
            a = math.atan2(y - 8, x - t)
            _hair(c, x, y, a, 8, 0.9, 1, PAL.dark if kd < 0.5 else PALE, 0.30)
    _masked(c, [path], coat)
    r = rng(6173)                                           # short hairs over the rim, so that the face has no hard edge
    for i in range(300):
        q, j = (1 if i % 2 else -1), r.randrange(6, len(right) - 4)
        (x, y), kd = right[j], r.random()
        _hair(c, (x - r.uniform(2, 12)) * q, y, math.pi / 2 - q * lerp(1.5, 0.25, clamp((y + 50) / 110)), r.uniform(9, 15), 1.3, 1, PALE if kd < 0.35 else PAL.light if kd < 0.6 else PAL.base if kd < 0.85 else PAL.dark, 0.6)
    for q in (-1, 1):                                       # the white muzzle with its dark bars
        _glow(c, 31 * q + t * 1.4, 34, 15, DARK, 1.0, 1.2)
        _fill(c, lambda cc, q=q: (cc.save(), cc.translate(14 * q + t * 1.6, 40), cc.rotate(0.25 * q), cc.scale(19, 15.5), cc.arc(0, 0, 1, 0, TAU), cc.restore()), hexc("#fbf3e4"))
        for i in range(6):
            _fill(c, lambda cc, i=i, q=q: cc.arc((12 + 5 * (i % 3)) * q + t * 1.6, 35 + 6 * (i // 3), 1.0, 0, TAU), DARK, 0.6)
        for i in range(4):
            x, y = (18 + 3 * i % 5) * q + t * 1.6, 35 + 3 * i
            a = (0.10 + 0.13 * i) if q > 0 else math.pi - (0.10 + 0.13 * i)
            _hair(c, x, y, a, 48 - 3 * i, 0.7, 4 * q, hexc("#fffaf0"), 0.85)
    _fill(c, lambda cc: (cc.save(), cc.translate(t * 1.5, 60), cc.scale(15, 9), cc.arc(0, 0, 1, 0, TAU), cc.restore()), hexc("#fbf3e4"))
    nx = t * 1.7
    _fill(c, _poly(_smooth([(nx - 13, 18), (nx, 15), (nx + 13, 18), (nx + 8, 26), (nx, 31), (nx - 8, 26)], closed=True)), NOSE)
    _ink(c, _smooth([(nx - 14, 18), (nx, 14.5), (nx + 14, 18)]), 2.6, DARK, 0.85)
    for q in (-1, 1):
        _ink(c, _smooth([(nx + 12 * q, 20), (nx + 8 * q, 26), (nx + 1 * q, 31)]), 2.2, DARK, 0.8)
        _ink(c, _smooth([(nx, 31), (nx, 42), (nx + 9 * q, 49.5), (nx + 21 * q, 50), (nx + 30 * q, 47)]), 2.8, DARK, 0.9)
        _fill(c, lambda cc, q=q: cc.arc(nx + 6 * q, 23.5, 2.0, 0, TAU), DARK)
        c.save()                                            # eyes
        c.translate(25 * q + t, -6)
        c.scale(q * 0.84, 0.84)
        c.rotate(-0.14)
        k = ease(blink)
        top = _smooth([(-12, 3.5), (-5, lerp(-6.5, 3, k)), (4, lerp(-7.5, 3, k)), (12, lerp(-1.5, 1.5, k))])
        low = _smooth([(12, lerp(-1.5, 1.5, k)), (6, 6.0), (-2, 6.5), (-12, 3.5)])
        _fill(c, _poly(_smooth([(-18, 8), (-6, lerp(-10, 0, k)), (5, lerp(-11, 0, k)), (15, -3), (8, 9.5), (-3, 9.5)], closed=True)), DARK, 0.95)
        if blink < 0.9:
            c.save()
            _poly(top + low)(c)
            c.clip()
            c.set_source_rgba(*EYE[:3], 1)
            c.paint()
            lx, ly = look[0] * 3 * q, look[1] * 2
            _glow(c, lx, 4, 8, hexc("#f3e7a0"), 0.8)
            _fill(c, lambda cc: cc.arc(lx, ly - 0.5, 3.5, 0, TAU), hexc("#130c0a"))
            g = cairo.LinearGradient(0, -8, 0, 1)
            g.add_color_stop_rgba(0, 0, 0, 0, 0.6)
            g.add_color_stop_rgba(1, 0, 0, 0, 0)
            c.set_source(g)
            c.paint()
            _fill(c, lambda cc: cc.arc(lx + 2.6 * q, ly - 2.8, 1.7, 0, TAU), (1, 1, 1), 0.95)
            c.restore()
        c.restore()


def draw(c, st, x, y, s=1.0, wag=0.0, breathe=0.0, blink=0.0, look=(0.0, 0.0), nod=0.0, turn=0.0, alpha=1.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    _leg(c, st, HIND2, FAR, PAL.light)
    _leg(c, st, [(a + 62, b) for a, b in FORE], FAR, PAL.light)
    tl = []
    for i, q in enumerate(TAIL):
        u = i / (len(TAIL) - 1)
        tl.append((_p(q)[0] + 10 * u * u * math.sin(wag), _p(q)[1] - 34 * u ** 3 * (0.5 + 0.5 * math.sin(wag - 1.0))))
    sm = _smooth(tl, n=8)
    tw = lambda u: lerp(21, 26, math.sin(math.pi * clamp(u * 0.9))) * (1 if u < 0.88 else math.sqrt(max(0.02, 1 - ((u - 0.88) / 0.12) ** 2)))
    band = _band(sm, tw)
    tail = _poly(band)
    back = [_p(q) for q in _smooth(BACK, n=8)]
    belly = _smooth([(_p(q)[0], _p(q)[1] + (3 * breathe if 250 < q[0] < 560 else 0)) for q in BELLY], n=8)
    legs = [_poly(_smooth([_p(q) for q in pts], closed=True)) for pts in (HIND, FORE)]

    def tcoat():
        for i in range(0, len(sm), 4):
            _glow(c, sm[i][0] - 12, sm[i][1], 24, PAL.light, 0.35)
            _glow(c, sm[i][0] + 16, sm[i][1], 24, RUST, 0.30)
        _glow(c, *sm[-1], 46, DARK, 1.0)
        _glow(c, *sm[-5], 26, DARK, 0.7)
        r = rng(6120)
        for _ in range(420):
            i = r.randrange(len(sm) - 1)
            v, kd = r.uniform(-0.95, 0.95), r.random()
            (xa, ya), (xb, yb) = sm[i], sm[i + 1]
            a, w = math.atan2(yb - ya, xb - xa), tw(i / len(sm))
            _hair(c, xa - math.sin(a) * w * v, ya + math.cos(a) * w * v, a + 0.25 * v, 13, 1.1, 1, PAL.dark if kd < 0.5 else PAL.light, 0.4)
    parts = [_poly(back + belly), tail] + legs
    for p in parts:
        _fill(c, p, PAL.base)
    _union(c, st, parts, PAL, -20, -340, 340, 6102, ink=36)

    def coat():
        for q, r_, col, al, ky in (((430, 110), 330, RUST, 0.50, 0.42), ((470, 120), 260, PAL.dark, 0.45, 0.35), ((300, 365), 190, PALE, 0.70, 0.35), ((190, 365), 90, PALE, 0.85, 0.7),
                                   ((470, 250), 120, PAL.light, 0.40, 1.0), ((560, 330), 90, PALE, 0.55, 0.8), ((290, 250), 110, PAL.light, 0.30, 1), ((385, 300), 60, PAL.dark, 0.30, 1.8),
                                   ((330, 310), 60, PAL.dark, 0.28, 1.2), ((230, 440), 120, PAL.light, 0.55, 1.2), ((400, 470), 100, PAL.light, 0.5, 0.4), ((470, 440), 50, PAL.dark, 0.3, 1)):
            _glow(c, *_p(q), r_, col, al, ky)
        for hx, hy, v, kd, ln, da in _hairs():
            a = lerp(0.15, 0.95, v) + da + 0.25 * math.sin(hx * 0.02)
            _hair(c, hx, hy, a, 13 * ln, 1.1, 1.5 if kd > 0.5 else -1.5, PAL.dark if kd < 0.45 else PALE if kd < 0.9 else RUST, 0.32)
        _glow(c, *_p((160, 300)), 95, PAL.dark, 0.50)        # the shade of the head on the neck
        tcoat()
    _masked(c, parts, coat)
    _leg_hairs(c, FORE, PAL, 6112)
    _leg_hairs(c, HIND, PAL, 6113)
    _edge(c, back, lambda u: 7 * clamp((0.86 - u) * 12), 6103, 2.2, 1, 0.80, (PAL.dark, RUST, PAL.base), PAL.line)
    _edge(c, belly, lambda u: 9 * (clamp((u - 0.40) * 12) * clamp((0.56 - u) * 12) + clamp((u - 0.74) * 12) * clamp((0.98 - u) * 8)), 6104, 2.2, 1, -0.6, (PALE, PAL.light, PAL.base), PAL.line)
    for pts, a in ([(392, 235), (384, 270), (383, 310), (392, 345)], 0.45), ([(320, 285), (318, 320), (308, 345)], 0.40):      # thigh and shoulder folds
        _ink(c, _smooth([_p(q) for q in pts]), 2.6, PAL.line, a)
    _toes(c, HIND, PAL)
    _toes(c, FORE, PAL)
    c.save()
    c.translate(*_p((132, 262)))
    c.rotate(nod)
    c.scale(1.0, 1.0)
    _head(c, st, blink, look, turn)
    c.restore()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def draw_track(c, x, y, s=1.0, rot=0.0, flat=0.5, cat=True, alpha=1.0, shade=(0.42, 0.52, 0.68)):
    """One paw print pressed in snow. Cat: round, no claw marks, wide three-lobed pad. Wolf: longer, with claw marks."""
    c.save()
    c.translate(x, y)
    c.scale(s, s * flat)
    c.rotate(rot)
    toes = ((-25, -22, -0.35), (-10, -40, -0.12), (11, -41, 0.10), (26, -25, 0.35)) if cat else ((-19, -20, -0.18), (-9, -47, -0.05), (9, -47, 0.05), (19, -20, 0.18))
    r = rng(int(x * 7 + y))
    for dy, col, al in ((3.5, (1, 1, 1), 0.85), (0, shade, 0.80), (-2, mix(shade, (0.2, 0.26, 0.40), 0.4), 0.45)):
        k = 1.0 if dy >= 0 else 0.72
        for tx, ty, a in toes:
            _fill(c, lambda cc: (cc.save(), cc.translate(tx, ty + dy), cc.rotate(a), cc.scale(9.5 * k, 12.5 * k), cc.arc(0, 0, 1, 0, TAU), cc.restore()), col, al * alpha)
            if not cat:
                _hair(c, tx * 1.05, ty + dy - 12, -math.pi / 2 + a * 0.6, 11 * k, 2.2, 0, col, al * alpha)
        w = 24 if cat else 18
        pad = [(-w, 12), (-w * 0.6, -8), (0, -14), (w * 0.6, -8), (w, 12), (w * 0.62, 21), (w * 0.3, 16), (0, 21), (-w * 0.3, 16), (-w * 0.62, 21)]
        _fill(c, _poly(_smooth([(a * k, b * k + dy) for a, b in pad], closed=True)), col, al * alpha)
    c.restore()


def draw_droppings(c, st, x, y, s=1.0):
    """Cougar droppings on the snow: a few short, dark, segmented pieces."""
    P = Palette("#6b5140", "#927358", "#46342a", "#2a1e18")
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    _glow(c, 4, 16, 70, (0.35, 0.42, 0.55), 0.45, 0.28)
    for px, py, rot, n in ((-26, 6, 0.15, 3), (24, 8, -0.22, 3), (0, -10, 0.05, 2)):
        c.save()
        c.translate(px, py)
        c.rotate(rot)
        for i in range(n):
            e = 1 - 0.25 * (i == n - 1)
            path = _poly(_smooth([(-13 + (i - (n - 1) / 2) * 18 + 13 * 1.0 * math.cos(t) + 13, 10.5 * e * math.sin(t)) for t in np.linspace(0, TAU, 10, endpoint=False)], closed=True))
            st.part(c, path, P, (i - 1) * 18, -3, 14, seed=6200 + i)
        c.restore()
    c.restore()
