"""Things for episode 030: a plain gold coin, a body made of cells, the bowl of lentils, the rock face and its blocks, the sledge,
the heap of stone chips and the Great Sphinx.

coin(c, st, x, y, r)                       a made-up coin (a star on it, no real money)
body(c, st, x, y, h, t, k)                 a standing person filled with round cells; k 0..1 = how many of them have appeared
bowl(c, st, x, y, w, t, stone, steam)      a clay bowl of lentils, w = its width, (x, y) = its foot; stone 0..1 turns the lentils grey
cliff(st)                                  layer: the pale rock ledge the blocks are cut from (top at CLIFF_TOP, foot at CLIFF_FOOT)
block(c, st, x, y, w, h)                   one loose block of it
cut_block(c, st, free)                     the block from SLOT, with the ledge's own layers on its face, (0, 0) = the middle of its foot
sledge(c, st, x, y, s, t)                  a wooden sledge with a block, (x, y) = the front end of its runners
heap(c, st, x, y, w, h)                    a heap of stone chips
sphinx(st)                                 layer, W x HH: the Great Sphinx from the side, as it is today
ditch(st)                                  layer, same place: the rock wall behind it, with the same layers
"""
import math

import cairo

from characters.ziggy import _band, _poly, _smooth
from engine.backgrounds import HH
from engine.core import TAU, W, Palette, clamp, ease, ellipse, hexc, lerp, mix, rng, smooth_path
from episodes.e030_pyramid_shells import stone

_cache = {}
GOLD = Palette("#e9b04a", "#fbe0a0", "#b47a24", "#5a3a10")


def _cached(key, fn):
    if key not in _cache:
        _cache[key] = fn()
    return _cache[key]


def _ink(c, st, w=3.0, a=0.92):
    c.set_source_rgba(*st.ink[:3], a)
    c.set_line_width(w)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.stroke()


def coin(c, st, x, y, r, turn=0.0, alpha=1.0):
    """turn: 0 face on .. 1 edge on (it spins in)."""
    k = max(0.06, abs(math.cos(turn * math.pi / 2)))
    c.save()
    c.translate(x, y)
    c.scale(k, 1)
    c.push_group()
    path = lambda cc: cc.arc(0, 0, r, 0, TAU)
    path(c)
    c.set_source_rgba(*GOLD.base)
    c.fill()
    st.fill_only(c, path, GOLD, 0, 0, r, 3801)
    path(c)
    _ink(c, st, max(2.0, r * 0.035))
    for rr, col, w in ((0.84, GOLD.dark, 0.05), (0.81, GOLD.light, 0.03)):
        c.arc(0, 0, r * rr, 0, TAU)
        c.set_source_rgba(*col[:3], 0.9)
        c.set_line_width(r * w)
        c.stroke()
    for i in range(10):                             # a plain star
        a, d = -math.pi / 2 + i * TAU / 10, r * (0.50 if i % 2 == 0 else 0.22)
        (c.line_to if i else c.move_to)(math.cos(a) * d, math.sin(a) * d)
    c.close_path()
    c.set_source_rgba(*GOLD.light[:3], 0.95)
    c.fill_preserve()
    c.set_source_rgba(*GOLD.dark[:3], 1)
    c.set_line_width(r * 0.035)
    c.stroke()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


# ---------------------------------------------------------------- a body made of cells
def _body_path(c):
    """A standing person, arms a little out, 1.0 high, feet at (0, 0)."""
    c.new_sub_path()
    c.arc(0, -0.905, 0.088, 0, TAU)
    half = [(0.030, -0.835), (0.036, -0.800), (0.095, -0.780), (0.135, -0.745), (0.165, -0.640), (0.205, -0.530), (0.232, -0.440), (0.222, -0.412), (0.196, -0.420), (0.160, -0.515), (0.118, -0.615),
            (0.104, -0.655), (0.100, -0.560), (0.102, -0.480), (0.112, -0.410), (0.108, -0.300), (0.096, -0.210), (0.086, -0.070), (0.100, -0.022), (0.110, -0.004), (0.070, 0.0), (0.046, -0.010),
            (0.040, -0.200), (0.014, -0.400)]
    pts = half + [(-x, y) for x, y in half[::-1]]
    smooth_path(c, pts, closed=True)


def _cells():
    def build():
        r = rng(3811)
        sf = cairo.ImageSurface(cairo.FORMAT_A1, 600, 1060)
        cc = cairo.Context(sf)
        cc.translate(300, 1030)
        cc.scale(1000, 1000)
        _body_path(cc)
        out, grid, tries = [], {}, 0
        while len(out) < 1500 and tries < 60000:
            tries += 1
            x, y = r.uniform(-0.24, 0.24), r.uniform(-0.995, 0.0)
            if not cc.in_fill(x, y):
                continue
            q = 0.0078
            gx, gy = int(x // 0.02), int(y // 0.02)
            if any((x - a) ** 2 + (y - b) ** 2 < (1.62 * q) ** 2 for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b in grid.get((gx + i, gy + j), ())):
                continue
            grid.setdefault((gx, gy), []).append((x, y))
            out.append((x, y, q * r.uniform(0.88, 1.12), r.random(), r.random()))
        return out
    return _cached("cells", build)


CELL = [hexc("#f3bfa6"), hexc("#f6dc9c"), hexc("#b9d3b4"), hexc("#a9cdd6"), hexc("#d6bfdc")]


def body(c, st, x, y, h, t, k=1.0):
    c.save()
    c.translate(x, y)
    c.scale(h, h)
    _body_path(c)                                    # the pen line first: only its outer half shows round the filled shape
    c.set_source_rgba(*st.ink[:3], 0.95)
    c.set_line_width(0.0105)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.stroke()
    _body_path(c)
    c.set_source_rgba(*hexc("#f2e2c0"))
    c.fill()
    _body_path(c)
    c.clip()
    for i, (px, py, q, a, b) in enumerate(_cells()):
        on = clamp((k * 1.18 + py - 0.05 * b) / 0.10)     # they fill it from the feet up, like water in a glass
        if on <= 0:
            continue
        w = 0.0012 * math.sin(t * 2.2 + a * 40)
        c.arc(px + w, py + 0.0012 * math.cos(t * 1.9 + b * 40), q * on, 0, TAU)
        c.set_source_rgba(*mix(CELL[i % 5], (1, 1, 1, 1), 0.35 * max(0.0, math.sin(t * 3 + a * TAU * 3)) ** 6)[:3], 1)
        c.fill_preserve()
        c.set_source_rgba(0.36, 0.27, 0.22, 0.50)
        c.set_line_width(0.0015)
        c.stroke()
        c.arc(px + w + q * 0.1, py, q * 0.34 * on, 0, TAU)
        c.set_source_rgba(0.42, 0.34, 0.36, 0.55)
        c.fill()
    c.restore()


# ---------------------------------------------------------------- lunch
CLAY = Palette("#c07a4c", "#e3a878", "#8a4d2a", "#42210f")


def lentil(c, x, y, r, rot, col, stone_k=0.0):
    col = mix(hexc(col), hexc("#b9a37c"), stone_k)
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(1, 0.66)
    c.arc(0, 0, r, 0, TAU)
    c.restore()
    c.set_source_rgba(*col[:3], 1)
    c.fill_preserve()
    c.set_source_rgba(0.25, 0.13, 0.06, 0.65)
    c.set_line_width(max(0.8, r * 0.14))
    c.stroke()
    c.save()
    c.translate(x - r * 0.25, y - r * 0.22)
    c.rotate(rot)
    c.scale(1, 0.5)
    c.arc(0, 0, r * 0.34, 0, TAU)
    c.restore()
    c.set_source_rgba(1, 0.95, 0.82, 0.45)
    c.fill()


def bowl(c, st, x, y, w, t, stone_k=0.0, steam=1.0):
    """Lentils are drawn at true size beside the bowl: it is about 20 cm wide, a lentil 5 to 6 mm."""
    s = w / 200.0
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    st.shadow(c, 4, -1, 104, 13, 0.32)
    back = _poly(_smooth([(-100, -74), (-60, -88), (0, -92), (60, -88), (100, -74), (60, -60), (0, -56), (-60, -60)], closed=True))
    back(c)
    c.set_source_rgba(*mix(CLAY.dark, hexc("#a8987a"), stone_k)[:3], 1)
    c.fill_preserve()
    _ink(c, st, 2.6)
    r = rng(3821)
    grains = []
    for _ in range(520):
        a, d = r.uniform(0, TAU), math.sqrt(r.random())
        px, py = math.cos(a) * d * 90, -74 + math.sin(a) * d * 13 - 17 * (1 - d * d)
        grains.append((py, px, r.uniform(2.6, 3.4), r.uniform(-0.5, 0.5), r.choice(("#a8683a", "#93572e", "#b87a45", "#80502f", "#c08a55"))))
    for py, px, q, rot, col in sorted(grains):
        lentil(c, px, py, q, rot, col, stone_k)
    front = _poly(_smooth([(-101, -75), (-94, -44), (-70, -16), (-40, -2), (0, 0), (40, -2), (70, -16), (94, -44), (101, -75), (64, -62), (0, -56), (-64, -62)], closed=True))
    front(c)
    c.set_source_rgba(*CLAY.base)
    c.fill()
    st.fill_only(c, front, CLAY, 0, -36, 92, 3822)
    c.save()
    front(c)
    c.clip()
    for yy, a in ((-46, 0.55), (-38, 0.55)):          # two turned lines
        c.move_to(-104, yy - 16)
        c.curve_to(-50, yy + 5, 50, yy + 5, 104, yy - 16)
        c.set_source_rgba(*CLAY.dark[:3], a)
        c.set_line_width(2.2)
        c.stroke()
    c.restore()
    front(c)
    _ink(c, st, 3.0)
    if steam > 0:
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for i, sx in enumerate((-34, 4, 40)):
            pts = []
            for k in range(13):
                u = k / 12
                pts.append((sx + 11 * math.sin(u * 5.2 - t * 2.0 + i * 1.7) * (0.3 + u), -102 - 74 * u - 4 * math.sin(t + i)))
            g = cairo.LinearGradient(0, -102, 0, -178)
            for u in (0, 0.2, 0.5, 0.8, 1):
                g.add_color_stop_rgba(u, 1, 1, 1, 0.8 * steam * math.sin(math.pi * (u * 0.9 + 0.08)))
            c.set_source(g)
            c.set_line_join(cairo.LINE_JOIN_ROUND)
            c.move_to(*pts[0])
            for q in pts[1:]:
                c.line_to(*q)
            c.set_line_width(5.5)
            c.stroke()
    c.restore()


# ---------------------------------------------------------------- the quarry
CLIFF_TOP, CLIFF_FOOT = 1010.0, 1452.0
QPM = 205.0                                        # pixels per metre here (a worker is about 1.65 m tall)
SLOT = (404.0, 712.0, 1148.0)                      # the block that is being cut out: left, right, top


def _cliff_pts(seed, y0, amp, f):
    r = rng(seed)
    ph = [r.uniform(0, TAU) for _ in range(3)]
    return [(x, y0 + amp * (math.sin(x * f + ph[0]) + 0.5 * math.sin(x * f * 2.7 + ph[1]) + 0.25 * math.sin(x * f * 6.1 + ph[2]))) for x in range(-20, W + 41, 20)]


def cliff(st, slot=True):
    """The rock ledge. slot=True leaves out the block that is being cut (a dark recess is drawn instead)."""
    def build():
        sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, HH)
        c = cairo.Context(sf)
        top, mid = _cliff_pts(3831, CLIFF_TOP, 7, 0.006), _cliff_pts(3832, CLIFF_TOP + 46, 5, 0.008)

        def area(a, b):
            c.move_to(*a[0])
            for p in a[1:]:
                c.line_to(*p)
            for p in b[::-1]:
                c.line_to(*p)
            c.close_path()
        foot = [(x, CLIFF_FOOT + 4 * math.sin(x * 0.02)) for x, _ in top]
        area(top, mid)                               # the flat top, seen from a little above
        g = cairo.LinearGradient(0, CLIFF_TOP - 6, 0, CLIFF_TOP + 50)
        g.add_color_stop_rgba(0, *hexc("#e9d6ac"))
        g.add_color_stop_rgba(1, *hexc("#f6e8c6"))
        c.set_source(g)
        c.fill()
        c.save()
        area(mid, foot)
        c.clip()
        stone.stone_rect(c, st, -30, CLIFF_TOP + 30, W + 60, CLIFF_FOOT - CLIFF_TOP, QPM, 0.3, 0.1)
        r = rng(3833)
        for i, (yy, d) in enumerate(((1112, 10), (1196, 14), (1290, 9), (1372, 13))):      # the layers of the old sea floor
            pts = _cliff_pts(3834 + i, yy, 4, 0.01)
            for dy, col, a, w in ((0, hexc("#7c5c35"), 0.40, 3.2), (4, hexc("#fff4d8"), 0.45, 2.6)):
                for j, (x, y) in enumerate(pts):
                    (c.line_to if j else c.move_to)(x, y + dy)
                c.set_source_rgba(*col[:3], a)
                c.set_line_width(w)
                c.stroke()
        for _ in range(26):                           # cracks and stains
            x, y = r.uniform(0, W), r.uniform(CLIFF_TOP + 60, CLIFF_FOOT - 20)
            c.move_to(x, y)
            for _k in range(4):
                x, y = x + r.uniform(-9, 9), y + r.uniform(8, 26)
                c.line_to(x, y)
            c.set_source_rgba(0.35, 0.24, 0.12, 0.35)
            c.set_line_width(2.2)
            c.stroke()
        g = cairo.LinearGradient(0, CLIFF_TOP + 40, 0, CLIFF_FOOT)
        for o, a, v in ((0, 0.30, 1), (0.22, 0.0, 1), (0.6, 0.0, 0), (1, 0.34, 0)):
            g.add_color_stop_rgba(o, *((1, 0.96, 0.82) if v else (0.32, 0.20, 0.09)), a)
        c.set_source(g)
        c.paint()
        c.restore()
        for pts, w, a in ((top, 3.0, 0.75), (mid, 2.6, 0.55), (foot, 3.0, 0.65)):
            for j, p in enumerate(pts):
                (c.line_to if j else c.move_to)(*p)
            c.set_source_rgba(*st.ink[:3], a)
            c.set_line_width(w)
            c.stroke()
        if slot:
            x0, x1, y0 = SLOT                        # the hole behind the block and the cut channels round it
            e = 26
            c.rectangle(x0 - e, y0 - e, x1 - x0 + 2 * e, CLIFF_FOOT - y0 + e)
            c.set_source_rgba(*hexc("#5b4426"))
            c.fill_preserve()
            c.save()
            c.clip_preserve()
            g = cairo.LinearGradient(0, y0 - e, 0, CLIFF_FOOT)
            g.add_color_stop_rgba(0, 0.16, 0.10, 0.04, 0.75)
            g.add_color_stop_rgba(1, 0.16, 0.10, 0.04, 0.10)
            c.set_source(g)
            c.paint()
            q = rng(3841)
            for _ in range(70):                      # chisel marks
                x, y = q.uniform(x0 - e, x1 + e), q.uniform(y0 - e, CLIFF_FOOT)
                c.move_to(x, y)
                c.line_to(x + 5, y + 20)
                c.set_source_rgba(0.85, 0.70, 0.45, 0.22)
                c.set_line_width(2.5)
                c.stroke()
            c.restore()
            _ink(c, st, 3.0, 0.85)
        return sf
    return _cached(("cliff", slot), build)


def cut_block(c, st, free=0.0):
    x0, x1, y0 = SLOT
    w, h = x1 - x0, CLIFF_FOOT - y0
    c.save()
    c.rectangle(-w / 2, -h, w, h)
    c.clip()
    c.set_source_surface(cliff(st, False), -(x0 + x1) / 2, -CLIFF_FOOT)
    c.paint()
    g = cairo.LinearGradient(0, -h, 0, 0)            # in the open the light reaches its top edge
    g.add_color_stop_rgba(0, 1, 0.97, 0.86, 0.45 * free)
    g.add_color_stop_rgba(0.16, 1, 0.97, 0.86, 0)
    c.set_source(g)
    c.paint()
    c.restore()
    c.rectangle(-w / 2, -h, w, h)
    _ink(c, st, 3.2, 0.9)


def block(c, st, x, y, w, h, seed=0, ppm=QPM, ang=0.0, line=3.2):
    """(x, y) = the middle of its foot."""
    r = rng(3850 + seed)
    e = w * 0.012
    pts = []
    for (ax, ay), (bx, by) in zip(((-w / 2, -h), (w / 2, -h), (w / 2, 0), (-w / 2, 0)), ((w / 2, -h), (w / 2, 0), (-w / 2, 0), (-w / 2, -h))):
        for m in range(5):
            f = m / 5 + (0.03 if m == 0 else 0)
            pts.append((lerp(ax, bx, f) + r.uniform(-e, e), lerp(ay, by, f) + r.uniform(-e, e)))
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.save()
    smooth_path(c, pts, closed=True)
    c.clip()
    stone.stone_rect(c, st, -w / 2 - 6, -h - 6, w + 12, h + 12, ppm, 1.1 * seed, 0.4)
    g = cairo.LinearGradient(0, -h, 0, 0)
    for o, a, v in ((0, 0.40, 1), (0.2, 0.0, 1), (0.65, 0.0, 0), (1, 0.32, 0)):
        g.add_color_stop_rgba(o, *((1, 0.97, 0.86) if v else (0.3, 0.18, 0.08)), a)
    c.set_source(g)
    c.paint()
    c.restore()
    smooth_path(c, pts, closed=True)
    _ink(c, st, line)
    c.restore()


def sledge(c, st, x, y, s):
    """Runners, cross beams and a block; it moves to the right. (x, y) = the ground under the front end."""
    from episodes.e030_pyramid_shells.people import WOOD
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    st.shadow(c, -170, 2, 220, 14, 0.30)
    run = _poly(_smooth([(-350, -6), (-346, -26), (-60, -26), (-14, -34), (10, -52), (20, -44), (2, -14), (-30, 0), (-340, 0)], closed=True, n=5))
    run(c)
    c.set_source_rgba(*WOOD.base)
    c.fill()
    st.fill_only(c, run, WOOD, -170, -14, 170, 3861)
    run(c)
    _ink(c, st, 3.4)
    block(c, st, -178, -26, 262, 168, 3, 190, 0.0, 3.6)
    c.set_line_cap(cairo.LINE_CAP_ROUND)              # the ropes that hold it
    for bx in (-262, -100):
        c.move_to(bx, -24)
        c.curve_to(bx - 5, -90, bx + 5, -150, bx + 2, -196)
        c.set_source_rgba(*hexc("#6d4f2b"))
        c.set_line_width(8)
        c.stroke_preserve()
        c.set_source_rgba(*hexc("#c9a66f"))
        c.set_line_width(4.5)
        c.stroke()
    c.restore()


def heap(c, st, x, y, w, h, seed=0):
    """A heap of stone chips standing on (x, y)."""
    def build():
        r = rng(3870 + seed)
        out = []
        for _ in range(230):
            u = r.uniform(-1, 1)
            top = -h * math.cos(u * math.pi / 2) ** 1.25
            out.append((u * w / 2, top * r.random() ** 0.8, r.uniform(0.5, 1.25), r.randrange(9999), r.random()))
        out.sort(key=lambda q: q[1])
        return out
    chips = _cached(("heap", w, h, seed), build)
    st.shadow(c, x, y + 4, w * 0.62, 24, 0.30)
    c.move_to(x - w * 0.47, y + 2)
    for k in range(21):
        u = k / 10 - 1
        c.line_to(x + u * w * 0.46, y - h * 0.86 * math.cos(u * math.pi / 2) ** 1.25)
    c.line_to(x + w * 0.47, y + 2)
    c.close_path()
    c.set_source_rgba(*hexc("#8a6c43"))
    c.fill()
    for px, py, s, sd, k in chips:
        q = rng(sd)
        z = 25 * s
        pts = [(x + px + math.cos(a) * z * q.uniform(0.7, 1.2), y + py + math.sin(a) * z * 0.66 * q.uniform(0.75, 1.15)) for a in (TAU * i / 6 + sd for i in range(6))]
        _poly(pts)(c)
        c.set_source_rgba(*mix(hexc("#f0dfb8"), hexc("#b08f61"), 0.15 + 0.7 * k)[:3], 1)
        c.fill_preserve()
        _ink(c, st, 2.0, 0.75)
        for _ in range(3):                            # a few round shells on each
            ellipse(c, x + px + q.uniform(-0.45, 0.45) * z, y + py + q.uniform(-0.3, 0.3) * z, 3.6 * s, 2.6 * s, q.uniform(-0.5, 0.5))
            c.set_source_rgba(1, 0.97, 0.87, 0.95)
            c.fill_preserve()
            c.set_source_rgba(0.35, 0.22, 0.1, 0.7)
            c.set_line_width(1.0)
            c.stroke()


# ---------------------------------------------------------------- the Great Sphinx
def ditch(st):
    """The Sphinx stands in a cut-out hollow: behind it the ground it was carved from, with the very same layers (same numbers as in sphinx())."""
    def build():
        sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W + 240, HH)      # 120 pixels wider on each side
        c = cairo.Context(sf)
        K, OX, OY = 12.6, 182.0, 1300.0
        P = lambda pts: [(OX + x * K, OY - y * K) for x, y in pts]
        q = rng(3886)
        # as high as its back, so only the head stood above the ground; open in front of the paws
        top = [(x, max(0.0, 15.6 - 0.035 * x + 0.25 * math.sin(x * 0.21 + 1) + 0.14 * math.sin(x * 0.73) - 14.6 * ease(clamp((x - 56) / 13)))) for x in range(-16, 71)]
        wall = P(top + [(70, 0), (-16, 0)])
        c.save()
        _poly(wall)(c)
        c.clip()
        g = cairo.LinearGradient(0, OY - 16 * K, 0, OY)
        for o, col in ((0, "#cfae78"), (0.5, "#a98350"), (1, "#86643a")):
            g.add_color_stop_rgba(o, *hexc(col))
        c.set_source(g)
        c.paint()
        r = rng(3881)
        yy, dark, over = 12.6, False, [(15.3, 0.7, False), (14.6, 0.8, True), (13.8, 0.6, False), (13.2, 0.6, True)]      # four more above its back
        while yy > 0.2:
            here, over = over[:1], over[1:]
            if here:
                (y_, th, dark_), keep = here[0], (yy, dark)
                yy, dark = y_, dark_
            else:
                th, keep = r.uniform(0.45, 1.05), None
            pts = [(x, yy + 0.16 * math.sin(x * 0.35 + yy) + 0.10 * math.sin(x * 1.1 + yy * 3) + 0.02 * x * 0.4) for x in range(-17, 76)]
            low = [(x, y - th * (0.75 + 0.35 * math.sin(x * 0.6 + yy * 2))) for x, y in pts]
            _poly(P(pts + low[::-1]))(c)
            c.set_source_rgba(*(hexc("#5f4420") if dark else hexc("#e2c792"))[:3], 0.42 if dark else 0.30)
            c.fill()
            if dark:
                for j, p in enumerate(P(pts)):
                    (c.line_to if j else c.move_to)(*p)
                c.set_source_rgba(0.29, 0.19, 0.09, 0.50)
                c.set_line_width(2.2)
                c.stroke()
            if keep:
                yy, dark = keep
                continue
            dark = not dark
            yy -= th
        for _ in range(46):                           # the upright marks of the tools
            x, y = q.uniform(-14, 58), q.uniform(0.5, 14)
            c.move_to(*P([(x, y)])[0])
            c.line_to(*P([(x + q.uniform(-0.15, 0.15), y - q.uniform(0.8, 2.2))])[0])
            c.set_source_rgba(0.29, 0.19, 0.09, 0.22)
            c.set_line_width(2)
            c.stroke()
        c.restore()
        for j, p in enumerate(P(top)):
            (c.line_to if j else c.move_to)(*p)
        _ink(c, st, 3.0, 0.75)
        return sf
    return _cached("ditch", build)


def sphinx(st):
    """Seen from its side, looking right, (73 m long, 20 m high): a lion's body worn into layers, a smaller, better kept head, no nose."""
    def build():
        sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, HH)
        c = cairo.Context(sf)
        K = 12.6                                      # pixels per metre
        OX, OY = 62.0, 1300.0

        def P(pts):
            return [(OX + x * K, OY - y * K) for x, y in pts]
        pal = Palette("#d9b981", "#f1ddb0", "#a88150", "#4a3219")
        body = _smooth(P([(0.5, 0), (0.2, 3.5), (1.0, 7.2), (3.4, 10.2), (7.5, 11.6), (12, 11.3), (17, 10.6), (23, 10.8), (30, 11.3), (37, 11.8), (43, 12.3), (47.5, 12.4), (51.5, 12.0), (55.2, 10.6),
                          (56.6, 7.8), (56.2, 5.0), (57.5, 3.9), (63, 3.7), (69, 3.6), (72.2, 3.1), (73.0, 1.4), (72.8, 0)]), closed=True, n=8)
        haunch = P([(3.5, 0.6), (3.4, 5.0), (6.0, 8.4), (10.2, 8.8), (14.2, 6.8), (16.2, 3.4), (20, 2.6), (24, 2.2), (25, 0.8)])
        # the headcloth behind, then the head
        neck = _smooth(P([(43.2, 11.6), (43.0, 14.2), (43.8, 17.2), (46.0, 19.6), (49.2, 20.6), (52.2, 20.2), (54.0, 18.6), (54.5, 16.8), (54.7, 14.6), (54.0, 12.6), (52.6, 11.0), (48, 10.4)]), closed=True, n=8)
        for path, w in ((body, 1), (neck, 1)):
            _poly(path)(c)
            c.set_source_rgba(*pal.base)
            c.fill()
        c.save()
        _poly(body)(c)
        c.clip()
        stone_top = OY - 13 * K
        r = rng(3881)
        g = cairo.LinearGradient(0, stone_top, 0, OY)
        for o, col in ((0, "#e6cb96"), (0.5, "#d3b079"), (1, "#c39c64")):
            g.add_color_stop_rgba(o, *hexc(col))
        c.set_source(g)
        c.paint()
        yy, dark = 12.6, False
        while yy > 0.2:                               # hard and soft layers, worn in and out
            th = r.uniform(0.45, 1.05)
            pts = [(x, yy + 0.16 * math.sin(x * 0.35 + yy) + 0.10 * math.sin(x * 1.1 + yy * 3) + 0.02 * x * 0.4) for x in range(-1, 76, 1)]
            low = [(x, y - th * (0.75 + 0.35 * math.sin(x * 0.6 + yy * 2))) for x, y in pts]
            _poly(P(pts + low[::-1]))(c)
            c.set_source_rgba(*(hexc("#8f6a3c") if dark else hexc("#f4e2b8"))[:3], 0.38 if dark else 0.34)
            c.fill()
            if dark:
                for j, q in enumerate(P(pts)):
                    (c.line_to if j else c.move_to)(*q)
                c.set_source_rgba(0.29, 0.19, 0.09, 0.55)
                c.set_line_width(2.4)
                c.stroke()
            dark = not dark
            yy -= th
        for _ in range(150):
            x, y = r.uniform(0, 73), r.uniform(0, 12)
            ellipse(c, OX + x * K, OY - y * K, r.uniform(3, 12), r.uniform(1.5, 4), 0)
            c.set_source_rgba(0.36, 0.23, 0.10, r.uniform(0.08, 0.25))
            c.fill()
        for row in range(5):                           # repair blocks along the paws and the foot
            y0 = 0.1 + row * 0.72
            x = -0.5
            while x < 74:
                w = r.uniform(0.9, 1.9)
                if (x > 57 or (row < 3 and not 27 < x < 31)) and r.random() < 0.93:
                    X, Y = OX + x * K, OY - (y0 + 0.72) * K
                    c.rectangle(X + 0.8, Y + 0.8, w * K - 1.6, 0.72 * K - 1.6)
                    c.set_source_rgba(*mix(hexc("#ecd5a2"), hexc("#b98f58"), r.random() * 0.75)[:3], 0.95)
                    c.fill_preserve()
                    c.set_source_rgba(0.30, 0.2, 0.1, 0.45)
                    c.set_line_width(1.0)
                    c.stroke()
                x += w
        g = cairo.LinearGradient(0, stone_top, 0, OY)
        g.add_color_stop_rgba(0, 1, 0.97, 0.84, 0.35)
        g.add_color_stop_rgba(0.35, 1, 0.97, 0.84, 0)
        g.add_color_stop_rgba(0.7, 0.3, 0.18, 0.08, 0)
        g.add_color_stop_rgba(1, 0.3, 0.18, 0.08, 0.30)
        c.set_source(g)
        c.paint()
        c.restore()
        _poly(body)(c)
        _ink(c, st, 3.6)
        for j, q in enumerate(_smooth(haunch, n=8)):   # the folded hind leg
            (c.line_to if j else c.move_to)(*q)
        _ink(c, st, 3.0, 0.65)
        for pts, a in (([(47.6, 11.4), (51.0, 8.2), (53.4, 5.2), (56.4, 4.4)], 0.55), ([(69.8, 3.4), (69.4, 2.2), (69.6, 1.0)], 0.6), ([(71.2, 3.2), (70.9, 2.0), (71.1, 0.8)], 0.6),
                       ([(1.2, 2.0), (6, 1.4), (14, 1.6), (21, 1.0), (27, 1.4), (28.6, 2.6)], 0.35)):     # shoulder, toes, tail
            for j, q in enumerate(_smooth(P(pts), n=6)):
                (c.line_to if j else c.move_to)(*q)
            _ink(c, st, 2.8, a)

        # ---- the head: a face in profile, the striped headcloth
        c.save()
        _poly(neck)(c)
        c.clip()
        g = cairo.LinearGradient(0, OY - 21 * K, 0, OY - 10 * K)
        g.add_color_stop_rgba(0, *hexc("#efd9aa"))
        g.add_color_stop_rgba(1, *hexc("#c9a368"))
        c.set_source(g)
        c.paint()
        for i in range(13):                            # stripes of the cloth
            y = 19.6 - i * 0.72
            pts = _smooth(P([(42.6, y - 1.4), (46.0, y - 0.35), (49.4, y)]), n=6)
            for j, q in enumerate(pts):
                (c.line_to if j else c.move_to)(*q)
            c.set_source_rgba(0.42, 0.28, 0.13, 0.55)
            c.set_line_width(2.6)
            c.stroke()
        c.restore()
        _poly(neck)(c)
        _ink(c, st, 3.4)
        face = _smooth(P([(49.2, 18.7), (51.6, 19.0), (53.7, 18.6), (54.5, 17.9), (54.6, 17.3), (54.45, 16.8), (54.35, 16.1), (54.5, 15.6), (54.85, 15.25), (54.65, 14.95), (54.8, 14.6), (54.45, 14.25), (54.35, 13.6),
                          (53.4, 13.0), (51.8, 13.0), (50.2, 13.7), (49.3, 15.2), (49.0, 17.0)]), closed=True, n=7)
        _poly(face)(c)
        c.set_source_rgba(*hexc("#e9cf9b"))
        c.fill()
        st.fill_only(c, _poly(face), Palette("#e6ca94", "#f6e6bf", "#b28d58", "#4a3219"), OX + 52 * K, OY - 16 * K, 3.2 * K, 3883)
        _poly(face)(c)
        _ink(c, st, 2.8)
        for pts, w, a in (([(49.3, 18.4), (51.7, 18.7), (53.9, 18.2)], 3.4, 0.55), ([(52.3, 17.5), (53.2, 17.75), (54.1, 17.45)], 2.6, 0.8), ([(52.4, 16.85), (53.1, 17.15), (53.9, 16.8)], 2.4, 0.9),
                          ([(52.4, 16.85), (53.1, 16.6), (53.9, 16.8)], 2.0, 0.7), ([(53.2, 14.9), (54.0, 15.0), (54.7, 14.95)], 2.4, 0.8), ([(50.2, 17.2), (49.75, 16.5), (49.9, 15.7), (50.5, 15.4), (50.7, 16.1), (50.6, 17.0), (50.2, 17.2)], 2.4, 0.8)):
            for j, q in enumerate(_smooth(P(pts), n=5)):
                (c.line_to if j else c.move_to)(*q)
            _ink(c, st, w, a)
        c.save()
        _poly(face)(c)
        c.clip()
        for px, py, rx, ry, a in ((54.6, 16.3, 0.75, 0.6, 0.5), (51.5, 13.2, 2.2, 0.5, 0.30)):      # where the nose broke off; shade under the jaw
            ellipse(c, OX + px * K, OY - py * K, rx * K, ry * K, 0)
            c.set_source_rgba(0.40, 0.26, 0.12, a)
            c.fill()
        c.restore()
        return sf
    return _cached("sphinx", build)
