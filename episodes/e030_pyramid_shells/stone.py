"""The stone of episode 030: limestone full of nummulite shells, made once as a list of shells ("field") so that every shot shows the
SAME stone. Penny's shell is always at (0, 0).

Units: Penny's own units (R = 100 = the widest reach of her shell). 1 m = M units, so her shell is about 4 cm wide.
field()                    the shells of the block she ends up in: (x, y, s, kind, v, rot, tone), big ones and small broken ones
paint(c, st, box, k)       the stone inside box (units); k = device pixels per unit, used to leave out what is too small to see
stone_rect(...)            ordinary stone of the same kind, for all the other blocks and the rock face
chip(c, st, ...)           a loose piece of it, with Penny's shell in the middle
loose()                    how the same shells lay before they were pressed together (for the pile)
"""
import math

import cairo

from characters import penny
from engine.core import TAU, hexc, lerp, rng

M = 4545.0
BOX = (-4300.0, -3050.0, 4790.0, 2630.0)      # the hero block: 2.0 m wide, 1.25 m high
BASE, LIGHT, DARK = hexc("#dcc59b"), hexc("#f0e0bf"), hexc("#b3966a")
WARM = hexc("#cfae7c")
TILE_PX = 620                                  # the ordinary stone: pixels per metre
TW, TH = 1.9, 1.15                             # ... and metres
_cache = {}


def _make(box, seed, hero):
    """Shells scattered without overlaps: round ones seen flat, sliced ones with their rooms, thin slices lying in layers."""
    x0, y0, x1, y1 = box
    r = rng(seed)
    G = 120.0
    grid, big = {}, []

    def free(x, y, rx, ry):
        gx, gy = int(x // G), int(y // G)
        for i in range(gx - 2, gx + 3):
            for j in range(gy - 2, gy + 3):
                for a, b, p, q in grid.get((i, j), ()):
                    if ((x - a) / (rx + p) * 1.04) ** 2 + ((y - b) / (ry + q) * 1.04) ** 2 < 1:
                        return False
        return True

    def put(x, y, s, kind, v, rot, tone):
        grid.setdefault((int(x // G), int(y // G)), []).append((x, y, 100 * s, 100 * s * (0.30 if kind == "lens" else 1)))
        big.append((x, y, s, kind, v, rot, tone))
    if hero:
        put(0, 0, 1.0, "face", 0, 0.0, 0.0)
    n = int((x1 - x0) * (y1 - y0) / 12500)
    for _ in range(n * 9):
        if len(big) >= n:
            break
        k = r.random()
        kind = "lens" if k < 0.50 else "face" if k < 0.75 else "spiral"
        s = r.uniform(0.28, 0.80) if r.random() < 0.8 else r.uniform(0.8, 1.02)
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        if not free(x, y, 100 * s, 100 * s * (0.30 if kind == "lens" else 1)):
            continue
        put(x, y, s, kind, r.randrange(4), r.gauss(0, 0.17) if kind == "lens" else r.uniform(0, TAU), r.uniform(-0.30, 0.15))
    small = [(r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(0.07, 0.24), "lens" if r.random() < 0.8 else "face", r.randrange(4), r.gauss(0, 0.35), r.uniform(-0.5, 0.0))
             for _ in range(n * 5)]
    if hero:
        small = [q for q in small if math.hypot(q[0], q[1]) > 125]
    clouds = [(r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(90, 520), r.choice((LIGHT, DARK, WARM)), r.uniform(0.12, 0.30)) for _ in range(int(n * 0.6))]
    return big, small, clouds


def field():
    if "field" not in _cache:
        _cache["field"] = _make(BOX, 3001, True)
    return _cache["field"]


def shell(c, st, x, y, s, kind, v, rot, tone, k, alpha=1.0):
    """One empty shell; drawn afresh when it is big on screen, else a ready-made picture."""
    if 100 * s * k < 115:
        penny.stamp(c, st, x, y, s, kind, v, rot, tone, alpha)
        return
    c.save()
    c.translate(x, y)
    if kind == "lens":
        penny.draw_lens_cut(c, st, 0, 0, s, rot, v % 4, alpha)
    elif kind == "spiral":
        penny.draw(c, st, 0, 0, s, alive=False, cut=1.0, cap=False, spin=rot, alpha=alpha)
    else:
        penny.draw(c, st, 0, 0, s, alive=False, spin=rot, alpha=alpha)
    c.restore()


def glow(c, x, y, r, col, a, ky=0.6):
    c.save()
    c.translate(x, y)
    c.scale(1, ky)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, r)
    g.add_color_stop_rgba(0, *col[:3], a)
    g.add_color_stop_rgba(0.5, *col[:3], a * 0.55)
    g.add_color_stop_rgba(1, *col[:3], 0)
    c.set_source(g)
    c.arc(0, 0, r, 0, TAU)
    c.fill()
    c.restore()


def _cells(box, q=200.0):
    for i in range(int(box[0] // q), int(box[2] // q) + 1):
        for j in range(int(box[1] // q), int(box[3] // q) + 1):
            yield i * q, j * q, q, i * 7919 + j * 104729


def paint(c, st, box, k, fld=None, hero=True):
    big, small, clouds = fld or field()
    x0, y0, x1, y1 = box
    c.rectangle(x0, y0, x1 - x0, y1 - y0)
    c.set_source_rgba(*BASE)
    c.fill()

    def near(x, y, m):
        return x0 - m < x < x1 + m and y0 - m < y < y1 + m
    for x, y, r, col, a in clouds:
        if r * k > 1.5 and near(x, y, r):
            glow(c, x, y, r, col, a)
    if k > 0.75:                                             # shell sand between them
        for X, Y, q, seed in _cells(box):
            r = rng(seed)
            for _ in range(170):
                x, y = X + r.random() * q, Y + r.random() * q
                col = r.choice((LIGHT, DARK, penny.WALL, hexc("#a88a5e")))
                c.save()
                c.translate(x, y)
                c.rotate(r.uniform(-0.7, 0.7))
                c.scale(r.uniform(1, 4.2), r.uniform(0.7, 1.4))
                c.arc(0, 0, 1, 0, TAU)
                c.restore()
                c.set_source_rgba(*col[:3], r.uniform(0.25, 0.6))
                c.fill()
    for x, y, s, kind, v, rot, tone in small:
        if 100 * s * k > 1.3 and near(x, y, 100 * s):
            shell(c, st, x, y, s, kind, v, rot, tone, k, 0.75)
    for x, y, s, kind, v, rot, tone in big:
        if not near(x, y, 110 * s) or 100 * s * k < 0.9:
            continue
        c.save()                                             # a thin shade on one side: they stand out of the stone a little
        c.translate(x + 2.5, y + 4)
        c.rotate(rot if kind == "lens" else 0)
        c.scale(100 * s * 0.96, 100 * s * (0.26 if kind == "lens" else 0.95))
        c.arc(0, 0, 1, 0, TAU)
        c.restore()
        c.set_source_rgba(0.30, 0.19, 0.08, 0.30)
        c.fill()
        shell(c, st, x, y, s, kind, v, rot, tone, k)
    if k > 0.45:                                             # a dusting of stone over everything, so they sit IN it
        for X, Y, q, seed in _cells(box):
            r = rng(seed + 5)
            for _ in range(26):
                x, y, rr, a, ky = X + r.random() * q, Y + r.random() * q, r.uniform(6, 26), r.uniform(0.12, 0.42), r.uniform(0.3, 0.8)
                if not hero or math.hypot(x, y) > 80:
                    glow(c, x, y, rr, BASE, a, ky)


def _tile(st):
    if "tile" not in _cache:
        w, h = TW * M, TH * M
        k = TILE_PX / M
        sf = cairo.ImageSurface(cairo.FORMAT_RGB24, int(TW * TILE_PX), int(TH * TILE_PX))
        c = cairo.Context(sf)
        c.scale(k, k)
        paint(c, st, (0, 0, w, h), k, _make((-60, -60, w + 60, h + 60), 3007, False), hero=False)
        _cache["tile"] = sf
    return _cache["tile"]


def stone_rect(c, st, x, y, w, h, ppm, ox=0.0, oy=0.0):
    """Fill the rectangle with ordinary stone at ppm pixels per metre (only the fill; clip or outline it yourself)."""
    c.save()
    c.rectangle(x, y, w, h)
    c.clip()
    c.translate(x - ox * ppm, y - oy * ppm)
    c.scale(ppm / TILE_PX, ppm / TILE_PX)
    p = cairo.SurfacePattern(_tile(st))
    p.set_extend(cairo.EXTEND_REFLECT)
    p.set_filter(cairo.FILTER_GOOD)
    c.set_source(p)
    c.paint()
    c.restore()


CHIP = [(-330, -60), (-300, -190), (-190, -262), (-40, -282), (110, -258), (236, -206), (322, -96), (338, 30), (270, 150), (150, 214), (10, 236), (-150, 222), (-262, 160),
        (-322, 60)]


def _chip_surface(st, k):
    key = ("chip", round(k, 2))
    if key not in _cache:
        m = 400
        sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(2 * m * k), int(2 * m * k))
        c = cairo.Context(sf)
        c.scale(k, k)
        c.translate(m, m)
        r = rng(3021)
        pts = []
        for a, b in zip(CHIP, CHIP[1:] + CHIP[:1]):
            for i in range(4):
                f = i / 4
                j = 7 if i else 0
                pts.append((lerp(a[0], b[0], f) + r.uniform(-j, j), lerp(a[1], b[1], f) + r.uniform(-j, j)))

        def path(dy=0):
            for i, (x, y) in enumerate(pts):
                (c.line_to if i else c.move_to)(x, y + dy)
            c.close_path()
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        path(48)                                             # its thickness, below
        c.set_source_rgba(*st.ink[:3], 0.95)
        c.set_line_width(9)
        c.stroke()
        for i in range(16, 0, -1):
            path(i * 3)
            c.set_source_rgba(*hexc("#8f7148" if i > 13 else "#a3835a"))
            c.fill()
        c.save()
        path()
        c.clip()
        paint(c, st, (-390, -330, 390, 300), k)
        g = cairo.LinearGradient(0, -280, 0, 240)
        for o, al, w in ((0, 0.28, 1), (0.3, 0, 1), (0.75, 0, 0), (1, 0.26, 0)):
            g.add_color_stop_rgba(o, *((1, 0.97, 0.86) if w else (0.3, 0.18, 0.08)), al)
        c.set_source(g)
        c.paint()
        c.restore()
        path()
        c.set_source_rgba(*st.ink[:3], 0.95)
        c.set_line_width(4.5)
        c.stroke()
        _cache[key] = (sf, m)
    return _cache[key]


def chip(c, st, x, y, s, rot=0.0, res=1.5):
    """A loose piece of the stone, Penny's shell at (x, y)."""
    sf, m = _chip_surface(st, res)
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s / res, s / res)
    c.set_source_surface(sf, -m * res, -m * res)
    c.get_source().set_filter(cairo.FILTER_GOOD)
    c.paint()
    c.restore()


def patch(c, st, x, y, s, hw, hh, res, alpha=1.0):
    """The stone round Penny's shell, hw x hh units to each side, her shell at (x, y) at scale s (made once at res pixels per unit)."""
    key = ("patch", hw, hh, res)
    if key not in _cache:
        sf = cairo.ImageSurface(cairo.FORMAT_RGB24, int(2 * hw * res), int(2 * hh * res))
        cc = cairo.Context(sf)
        cc.scale(res, res)
        cc.translate(hw, hh)
        paint(cc, st, (-hw, -hh, hw, hh), res)
        _cache[key] = sf
    c.save()
    c.translate(x, y)
    c.scale(s / res, s / res)
    c.set_source_surface(_cache[key], -hw * res, -hh * res)
    c.get_source().set_filter(cairo.FILTER_GOOD)
    c.paint_with_alpha(alpha)
    c.restore()


# ---------------------------------------------------------------- before it was stone
PUFF = 1.22                                    # how much higher the loose pile was


def loose(x0=-640, x1=640, y0=-1280, y1=1180):
    """The same shells as a loose pile: (stone shell, loose x, loose y, loose rot, loose kind), lowest first."""
    key = ("loose", x0, x1, y0, y1)
    if key not in _cache:
        r = rng(3031)
        out = []
        big, small, _ = field()
        for q in big + small[::2]:
            x, y, s, kind, v, rot, tone = q
            if not (x0 < x < x1 and y0 < y < y1) or (x == 0 and y == 0):
                continue
            if kind == "lens":
                lk, lr = r.choice(("low", "low", "side", "lying")), r.gauss(0, 0.38)
            else:
                lk, lr = r.choice(("lying", "low", "lying", "face")), r.gauss(0, 0.32)
            out.append((q, x + r.uniform(-22, 22), y * PUFF + r.uniform(-14, 14), lr, lk))
        out.sort(key=lambda p: -p[2])
        _cache[key] = out
    return _cache[key]
