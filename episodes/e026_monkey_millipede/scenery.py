"""Backgrounds for e026: the strip of forest along a river in the plains of Venezuela, in sun, rain and dusk; the branch;
the flood; a branch top and the leaf litter at millipede scale."""
import math

import cairo

from engine import backgrounds as bg
from engine.core import TAU, clamp, ease, ellipse, hexc, lerp, mix, rng, smooth_path

W, HH = 1080, bg.HH
MOODS = {
    #          sky top, sky low,   far leaves,            mid leaves,             near leaves,           trunk
    "clear": ("#eef3d2", "#a9cc93", "#c3dbab", "#9cc488", "#7fb06c", "#5c9152", "#4b7f43", "#2f5c32", "#8d8a6a"),
    "rain": ("#d3ddd6", "#8fae9d", "#b3c8bb", "#8eae9e", "#6f9783", "#4d7a65", "#3d6a55", "#274b3c", "#6f7a6c"),
    "dusk": ("#4a4f7c", "#d89a78", "#5f5f88", "#4b5079", "#3d4568", "#2c3554", "#232c47", "#161d33", "#3a3c58"),
}


def _leaf(c, x, y, L, w, a, col, al=1.0):
    c.save()
    c.translate(x, y)
    c.rotate(a)
    c.move_to(0, 0)
    c.curve_to(L * 0.3, -w, L * 0.7, -w * 0.8, L, 0)
    c.curve_to(L * 0.7, w * 0.8, L * 0.3, w, 0, 0)
    c.close_path()
    c.restore()
    c.set_source_rgba(col[0], col[1], col[2], al)
    c.fill()


def _palm(c, r, x, y, h, col, trunk, al):
    c.move_to(x - 9, y)
    c.curve_to(x - 7, y - h * 0.5, x + 8, y - h * 0.8, x + 4, y - h)
    c.line_to(x + 16, y - h)
    c.curve_to(x + 20, y - h * 0.8, x + 8, y - h * 0.5, x + 11, y)
    c.close_path()
    c.set_source_rgba(*trunk[:3], al)
    c.fill()
    c.push_group()
    for i in range(11):                                      # fan leaves on short stalks, the lower ones hanging
        a = -math.pi / 2 + (i - 5) * 0.50 + r.uniform(-0.12, 0.12)
        R = r.uniform(26, 44)
        bx, by = x + 10 + math.cos(a) * R * 1.2, y - h + math.sin(a) * R * 0.8 + 14 * abs(math.cos(a))
        k = mix(col, hexc("#ffffff"), 0.05 * (i % 3))
        c.move_to(x + 10, y - h)
        c.line_to(bx, by)
        c.set_source_rgba(*k[:3], 1)
        c.set_line_width(6)
        c.stroke()
        droop = 0.28 * math.cos(a)
        for j in range(8):
            _leaf(c, bx, by, r.uniform(50, 84) * (1 - 0.06 * abs(j - 3.5)), 7, a + droop + (j - 3.5) * 0.25, k)
    c.pop_group_to_source()
    c.paint_with_alpha(al)


def forest(mood="clear", seed=2601):
    def build():
        m = [hexc(k) for k in MOODS[mood]]
        s, c = bg.new_surface(W, HH)
        r = rng(seed)
        g = cairo.LinearGradient(0, 0, 0, HH)
        g.add_color_stop_rgba(0, *m[0])
        g.add_color_stop_rgba(0.62, *m[1])
        g.add_color_stop_rgba(1, *m[6])
        c.set_source(g)
        c.paint()
        gx, gy = (700, 520) if mood != "dusk" else (540, 1250)
        g = cairo.RadialGradient(gx, gy, 0, gx, gy, 760)
        glow = {"clear": (1, 0.99, 0.86, 0.85), "rain": (0.95, 0.98, 0.95, 0.45), "dusk": (1, 0.78, 0.55, 0.65)}[mood]
        g.add_color_stop_rgba(0, *glow)
        g.add_color_stop_rgba(1, glow[0], glow[1], glow[2], 0)
        c.set_source(g)
        c.paint()
        for x, y, h in ((150, 1800, 930), (925, 1800, 1010)):      # palms far off, on the open plain
            _palm(c, r, x, y, h, mix(m[2], m[3], 0.8), mix(m[8], m[3], 0.5), 0.32 if mood == "dusk" else 0.48)
        for x, w0, lean in ((70, 70, 24), (955, 92, -30), (760, 34, 12), (250, 26, -10)):       # trees of the river bank
            c.move_to(x - w0 / 2 + lean * 2, 0)
            c.curve_to(x - w0 / 2 + lean, 700, x - w0 / 2, 1200, x - w0 * 0.8, 1800)
            c.line_to(x + w0 * 0.8, 1800)
            c.curve_to(x + w0 / 2, 1200, x + w0 / 2 + lean, 700, x + w0 / 2 + lean * 2, 0)
            c.close_path()
            c.set_source_rgba(*m[8][:3], 0.55 if w0 > 50 else 0.35)
            c.fill()
            for k in range(int(w0 / 5)):
                px, py = x + r.uniform(-0.35, 0.35) * w0 + lean * 0.7, r.uniform(60, 1500)
                c.move_to(px, py)
                c.curve_to(px + 6, py + 50, px - 6, py + 90, px + 3, py + r.uniform(120, 220))
                c.set_source_rgba(*m[7][:3], 0.16)
                c.set_line_width(3)
                c.stroke()
        # foliage in three depths: clouds of small leaves, open in the middle where the action is
        for n, lo, hi, al, size, gap in ((900, m[3], m[2], 0.42, 34, 0.0), (900, m[5], m[4], 0.50, 42, 0.30), (620, m[7], m[6], 0.80, 56, 0.44)):
            cl = []
            for _ in range(26):
                side = r.choice((-1, 1))
                x = 540 + side * r.uniform(gap, 1.05) * 600 if r.random() < 0.62 else r.uniform(-60, W + 60)
                y = r.uniform(-60, 330 + 200 * (abs(x - 540) / 540) ** 2) if r.random() < 0.6 or abs(x - 540) < 330 else r.uniform(250, 1500)
                cl.append((x, y, r.uniform(60, 150)))
            for _ in range(n):
                x, y, R = r.choice(cl)
                a, d = r.uniform(0, TAU), R * math.sqrt(r.random())
                _leaf(c, x + math.cos(a) * d * 1.25, y + math.sin(a) * d * 0.8, size * r.uniform(0.6, 1.2), size * 0.2, r.uniform(0.2, 2.6),
                      mix(lo, hi, r.random()), al)
        for _ in range(110):                                 # undergrowth
            x, y = r.uniform(-80, W + 80), r.uniform(1560, HH + 40)
            _leaf(c, x, y, r.uniform(150, 280), r.uniform(24, 42), r.uniform(-2.7, -0.45), mix(m[6], m[7], r.random()), 0.95)
        return s
    return bg._cached(("e026_forest", mood, seed), build)


# ================================================================ the branch they live on
BW, BH, BK = 1500, 260, 2.0     # size of the branch picture and its resolution


def _branch_surf(seed, th):
    def build():
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(BW * BK), int(BH * BK))
        c = cairo.Context(s)
        c.scale(BK, BK)
        r = rng(seed)
        top = 60
        up = [(x, top + 3.0 * math.sin(x * 0.011 + seed) * (0.5 + 0.5 * math.sin(x * 0.004))) for x in range(0, BW + 1, 50)]
        dn = [(x, top + th + 7 * math.sin(x * 0.009 + 2 + seed) + 4 * math.sin(x * 0.031)) for x in range(BW, -1, -50)]

        def path(cc):
            smooth_path(cc, up)
            cc.line_to(*dn[0])
            for p in dn[1:]:
                cc.line_to(*p)
            cc.close_path()
        path(c)
        g = cairo.LinearGradient(0, top, 0, top + th)
        for u, k in ((0, "#b59c7c"), (0.25, "#9a8064"), (0.65, "#6f5944"), (1, "#463629")):
            g.add_color_stop_rgba(u, *hexc(k))
        c.set_source(g)
        c.fill_preserve()
        c.save()
        c.clip()
        for _ in range(420):                                 # bark runs along the branch
            x, y, L = r.uniform(-40, BW), top + th * r.random(), r.uniform(30, 120)
            c.move_to(x, y)
            c.curve_to(x + L * 0.3, y + r.uniform(-5, 5), x + L * 0.7, y + r.uniform(-5, 5), x + L, y + r.uniform(-3, 3))
            c.set_source_rgba(*hexc(r.choice(("#3d2f23", "#54432f", "#c9b28f", "#84705a")))[:3], r.uniform(0.2, 0.5))
            c.set_line_width(r.uniform(1.2, 3.4))
            c.stroke()
        for _ in range(26):                                  # lichen
            x, y, R = r.uniform(0, BW), top + th * r.uniform(0.05, 0.8), r.uniform(6, 20)
            for _k in range(9):
                ellipse(c, x + r.uniform(-R, R), y + r.uniform(-R, R) * 0.5, R * r.uniform(0.2, 0.5), R * r.uniform(0.15, 0.35))
                c.set_source_rgba(*hexc(r.choice(("#cfd8bd", "#b6c69f", "#dfe3cf")))[:3], 0.42)
                c.fill()
        c.restore()
        path(c)
        c.set_source_rgba(*hexc("#2a1f15")[:3], 0.9)
        c.set_line_width(3.6)
        c.stroke()
        for _ in range(230):                                 # moss in patches on the top
            k = r.choice((120, 410, 700, 1010, 1330))
            x = k + r.gauss(0, 46)
            y = top + 2 + r.uniform(0, 12) * r.random()
            c.move_to(x, y + 4)
            c.line_to(x + r.uniform(-5, 5), y - r.uniform(2, 10))
            c.set_source_rgba(*mix(hexc("#6f8d3e"), hexc("#a6bb62"), r.random())[:3], 0.95)
            c.set_line_width(r.uniform(2, 3.6))
            c.stroke()
        return s
    return bg._cached(("e026_branch", seed, th), build)


def branch(c, y, x0=-120, th=58, seed=3, s=1.0):
    """The branch, its top at y."""
    c.save()
    c.translate(x0, y - 60 * s)
    c.scale(s / BK, s / BK)
    c.set_source_surface(_branch_surf(seed, th), 0, 0)
    c.get_source().set_filter(cairo.FILTER_GOOD)
    c.paint()
    c.restore()


def sprig(c, x, y, t, flip=1, n=6, seed=1, s=1.0, dark=False):
    """A leafy twig growing from the branch, moving a little in the air."""
    r = rng(seed)
    c.save()
    c.translate(x, y)
    c.scale(flip * s, s)
    c.rotate(0.02 * math.sin(t * 1.3 + seed))
    pts = [(0, 0), (40, -34), (92, -52), (150, -60)]
    smooth_path(c, pts)
    c.set_source_rgba(*hexc("#4f3f2c"))
    c.set_line_width(7)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.stroke()
    cols = ("#33583b", "#223f2c") if dark else ("#6ea050", "#3f7438")
    for i in range(n):
        u = (i + 0.6) / n
        k = u * 3
        j = min(2, int(k))
        px, py = lerp(pts[j][0], pts[j + 1][0], k - j), lerp(pts[j][1], pts[j + 1][1], k - j)
        a = (-0.9 if i % 2 else 0.7) + 0.06 * math.sin(t * 1.7 + i) - 0.2
        L, w = r.uniform(74, 100), r.uniform(17, 23)
        _leaf(c, px, py, L + 4, w + 3, a, hexc("#22361c"))
        _leaf(c, px, py, L, w, a, mix(hexc(cols[0]), hexc(cols[1]), r.random()))
        c.move_to(px, py)
        c.line_to(px + math.cos(a) * L * 0.9, py + math.sin(a) * L * 0.9)
        c.set_source_rgba(1, 1, 0.85, 0.3)
        c.set_line_width(2)
        c.stroke()
    c.restore()


# ================================================================ weather
def rain(c, t, a=1.0, n=150, y0=120, y1=2150, seed=8):
    if a <= 0:
        return
    r = rng(seed)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for _ in range(n):
        x, sp, L, o = r.uniform(-60, W + 120), r.uniform(1500, 2300), r.uniform(34, 78), r.random()
        y = y0 + (o * (y1 - y0) + t * sp) % (y1 - y0)
        c.move_to(x - (y - y0) * 0.06, y)
        c.line_to(x - (y - y0) * 0.06 - L * 0.06, y + L)
        c.set_source_rgba(0.95, 0.98, 1.0, a * r.uniform(0.40, 0.80))
        c.set_line_width(r.uniform(1.8, 3.4))
        c.stroke()


def flood(c, t, y, a=1.0, dusk=False):
    """Brown-green flood water standing between the trees, its surface at y, with rings where the rain hits."""
    if a <= 0:
        return
    g = cairo.LinearGradient(0, y, 0, y + 620)
    cols = ("#a3b8a2", "#6f8f7c", "#3f5f52") if not dusk else ("#8a7a92", "#4d4f74", "#262f4c")
    for u, k in zip((0, 0.25, 1), cols):
        g.add_color_stop_rgba(u, *hexc(k)[:3], 0.94 * a)
    c.rectangle(0, y, W, HH - y + 20)
    c.set_source(g)
    c.fill()
    c.move_to(0, y)
    for x in range(0, W + 40, 30):
        c.line_to(x, y + 2.5 * math.sin(x * 0.02 + t * 1.6))
    c.set_source_rgba(1, 1, 1, 0.55 * a)
    c.set_line_width(4)
    c.stroke()
    r = rng(44)
    for i in range(26):                                      # long soft reflections
        x, yy, L = r.uniform(0, W), y + 20 + 560 * r.random() ** 1.4, r.uniform(60, 220)
        x += 14 * math.sin(t * 0.8 + i)
        c.move_to(x, yy)
        c.line_to(x + L, yy)
        c.set_source_rgba(1, 1, 1, 0.13 * a)
        c.set_line_width(r.uniform(3, 7))
        c.stroke()
    for i in range(30):                                      # rain rings
        o, x0, d = r.random(), r.uniform(20, W - 20), r.random() ** 1.2
        u = (t * 1.1 + o) % 1.0
        ellipse(c, x0, y + 16 + 520 * d, (10 + 46 * u) * (0.6 + d), (3 + 12 * u) * (0.6 + d))
        c.set_source_rgba(1, 1, 1, 0.5 * a * (1 - u))
        c.set_line_width(2.6)
        c.stroke()


# ================================================================ millipede scale
TOP_Y = 1010        # where the branch top starts (the far edge); she walks at about 1240


def branch_top(seed=2610):
    """The broad top of the branch, seen from a millipede's height: ridged bark, moss cushions, lichen; blurred forest behind."""
    def build():
        s, c = bg.new_surface(W, HH)
        r = rng(seed)
        g = cairo.LinearGradient(0, 0, 0, TOP_Y)
        for u, k in ((0, "#c4d6bd"), (0.6, "#a3c090"), (1, "#7f9f6c")):
            g.add_color_stop_rgba(u, *hexc(k))
        c.set_source(g)
        c.paint()
        for _ in range(60):
            x, y, R = r.uniform(-60, W + 60), r.uniform(-40, TOP_Y), r.uniform(50, 150)
            g = cairo.RadialGradient(x, y, 0, x, y, R)
            k = mix(hexc("#dcebc8"), hexc("#5f8a5a"), r.random())
            g.add_color_stop_rgba(0, *k[:3], 0.45)
            g.add_color_stop_rgba(0.75, *k[:3], 0.35)
            g.add_color_stop_rgba(1, *k[:3], 0.0)
            c.set_source(g)
            c.arc(x, y, R, 0, TAU)
            c.fill()

        def top(x):
            return TOP_Y + 14 * math.sin(x * 0.007 + 1) + 7 * math.sin(x * 0.023)
        c.move_to(-10, top(-10))
        for x in range(0, W + 30, 12):
            c.line_to(x, top(x))
        c.line_to(W + 20, HH)
        c.line_to(-20, HH)
        c.close_path()
        g = cairo.LinearGradient(0, TOP_Y, 0, HH)
        for u, k in ((0, "#8c7458"), (0.2, "#a58a69"), (0.55, "#80684e"), (1, "#4a3a2b")):
            g.add_color_stop_rgba(u, *hexc(k))
        c.set_source(g)
        c.fill_preserve()
        c.save()
        c.clip()
        for _ in range(760):                                 # ridges get bigger as they come nearer
            d = r.random() ** 0.8
            y = TOP_Y + 6 + (HH - TOP_Y) * d
            x, L, w = r.uniform(-120, W), lerp(50, 260, d) * r.uniform(0.6, 1.2), lerp(1.5, 8, d) * r.uniform(0.5, 1.2)
            c.move_to(x, y)
            c.curve_to(x + L * 0.3, y + r.uniform(-9, 9) * (0.4 + d), x + L * 0.7, y + r.uniform(-9, 9) * (0.4 + d), x + L, y + r.uniform(-5, 5))
            c.set_source_rgba(*hexc(r.choice(("#46362a", "#5d4a37", "#cdb792", "#927a5e", "#3b2d22")))[:3], r.uniform(0.22, 0.5))
            c.set_line_width(w)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke()
        for _ in range(16):
            d = r.random()
            x, y, R = r.uniform(0, W), TOP_Y + 40 + (HH - TOP_Y) * d, lerp(16, 60, d)
            for _k in range(16):
                ellipse(c, x + r.gauss(0, R * 0.8), y + r.gauss(0, R * 0.25), R * r.uniform(0.15, 0.45), R * r.uniform(0.08, 0.2))
                c.set_source_rgba(*hexc(r.choice(("#cdd8ba", "#b2c49b", "#dde3cc")))[:3], 0.4)
                c.fill()
        c.restore()
        for _ in range(620):                                 # moss cushions along the far edge
            x, h = r.choice((90, 360, 800, 1010)) + r.gauss(0, 62), r.uniform(8, 26)
            y = top(x) + r.uniform(-2, 14)
            c.move_to(x, y + 8)
            c.curve_to(x + r.uniform(-4, 4), y - h * 0.5, x + r.uniform(-8, 8), y - h * 0.8, x + r.uniform(-12, 12), y - h)
            c.set_source_rgba(*mix(hexc("#5f7f35"), hexc("#aac268"), r.random())[:3], 0.95)
            c.set_line_width(3 + h * 0.05)
            c.stroke()
        return s
    return bg._cached(("e026_top", seed), build)


LITTER_Y = 1000


def _litter_leaf(c, r, x, y, L, w, a, col, curl=0.0):
    _leaf(c, x + 3, y + 8, L, w * 1.04, a, hexc("#20150c"), 0.35)
    _leaf(c, x, y, L, w, a, hexc(col), 1.0)
    c.save()
    c.translate(x, y)
    c.rotate(a)
    c.move_to(0, 0)
    c.line_to(L * 0.94, 0)
    c.set_source_rgba(1, 0.92, 0.72, 0.35)
    c.set_line_width(max(1.6, L * 0.014))
    c.stroke()
    for k in range(1, 7):
        for m in (-1, 1):
            c.move_to(L * k / 8, 0)
            c.line_to(L * k / 8 + L * 0.09, m * w * 0.62 * math.sin(math.pi * k / 8))
            c.set_source_rgba(1, 0.92, 0.72, 0.20)
            c.set_line_width(max(1, L * 0.008))
            c.stroke()
    c.restore()


def litter(seed=2620, rainy=False):
    """Fallen leaves on the forest floor, from low down: dark trees behind, the ground from LITTER_Y to the front."""
    def build():
        s, c = bg.new_surface(W, HH)
        r = rng(seed)
        g = cairo.LinearGradient(0, 0, 0, LITTER_Y + 40)
        for u, k in ((0, "#9fb59f" if rainy else "#b9d0a0"), (0.6, "#7b9a80" if rainy else "#93b47c"), (1, "#4f6b52" if rainy else "#5f8050")):
            g.add_color_stop_rgba(u, *hexc(k))
        c.set_source(g)
        c.paint()
        for _ in range(16):
            x, w0 = r.uniform(0, W), r.uniform(16, 70)
            c.rectangle(x, 0, w0, LITTER_Y + 20)
            c.set_source_rgba(*hexc("#3e5140")[:3], 0.18)
            c.fill()
        for _ in range(90):
            _leaf(c, r.uniform(-60, W + 60), LITTER_Y + r.uniform(-60, 30), r.uniform(80, 190), r.uniform(14, 30), r.uniform(-2.6, -0.5),
                  mix(hexc("#4d7a45"), hexc("#2f5538"), r.random()), 0.75)
        g = cairo.LinearGradient(0, LITTER_Y, 0, HH)
        g.add_color_stop_rgba(0, *hexc("#54452e"))
        g.add_color_stop_rgba(1, *hexc("#2d2115"))
        c.rectangle(0, LITTER_Y, W, HH)
        c.set_source(g)
        c.fill()
        cols = ("#8a5f38", "#a9794a", "#6f4a2b", "#b8935a", "#75703c", "#5a3e27", "#93683d")
        for _ in range(150):                                 # plants and moss hide the far edge of the ground
            x, y = r.uniform(-30, W + 30), LITTER_Y + r.uniform(0, 16)
            _leaf(c, x, y, r.uniform(26, 80), r.uniform(5, 10), r.uniform(-2.6, -0.5), mix(hexc("#55803f"), hexc("#34572f"), r.random()), 0.95)
        for i in range(900):                                 # far to near
            d = (i / 900) ** 1.25
            y = LITTER_Y + 6 + (HH - LITTER_Y) * d
            L = lerp(44, 300, d) * r.uniform(0.7, 1.15)
            a = r.uniform(-0.5, 0.5) + r.choice((0, math.pi))
            _litter_leaf(c, r, r.uniform(-100, W + 100), y, L, L * r.uniform(0.10, 0.17), a, r.choice(cols))
        return s
    return bg._cached(("e026_litter", seed, rainy), build)


def log(c, x, y, L=640, R=96, seed=7):
    """A fallen log lying on the leaves; (x, y) = its left end on the ground."""
    r = rng(seed)

    def path(cc):
        cc.move_to(x, y - 2 * R)
        cc.curve_to(x + L * 0.3, y - 2.12 * R, x + L * 0.7, y - 1.92 * R, x + L, y - 2 * R)
        cc.curve_to(x + L + R * 0.5, y - 1.8 * R, x + L + R * 0.5, y - 0.2 * R, x + L, y)
        cc.line_to(x, y)
        cc.close_path()
    path(c)
    g = cairo.LinearGradient(0, y - 2 * R, 0, y)
    for u, k in ((0, "#8b9a5c"), (0.12, "#7d6a4c"), (0.5, "#6a543d"), (1, "#33271c")):
        g.add_color_stop_rgba(u, *hexc(k))
    c.set_source(g)
    c.fill_preserve()
    c.save()
    c.clip()
    for _ in range(150):
        px, py, ln = x + r.uniform(-0.1, 1) * L, y - r.random() * 2 * R, r.uniform(40, 160)
        c.move_to(px, py)
        c.curve_to(px + ln * 0.3, py + r.uniform(-6, 6), px + ln * 0.7, py + r.uniform(-6, 6), px + ln, py)
        c.set_source_rgba(*hexc(r.choice(("#2c2118", "#a58c69", "#4a3a2a")))[:3], 0.4)
        c.set_line_width(r.uniform(2, 5))
        c.stroke()
    c.restore()
    path(c)
    c.set_source_rgba(*hexc("#22190f")[:3], 0.9)
    c.set_line_width(4)
    c.stroke()
    ellipse(c, x + 2, y - R, R * 0.42, R)                     # the broken, hollow end
    c.set_source_rgba(*hexc("#b39a72"))
    c.fill_preserve()
    c.set_source_rgba(*hexc("#22190f")[:3], 0.9)
    c.set_line_width(4)
    c.stroke()
    ellipse(c, x + 4, y - R * 0.94, R * 0.29, R * 0.74)
    c.set_source_rgba(*hexc("#1d140d"))
    c.fill()
    for _ in range(170):
        px = x + r.uniform(0.02, 1.02) * L
        c.move_to(px, y - 2 * R + 8)
        c.line_to(px + r.uniform(-5, 5), y - 2 * R - r.uniform(2, 16))
        c.set_source_rgba(*mix(hexc("#5f7f35"), hexc("#a5bd62"), r.random())[:3], 0.95)
        c.set_line_width(4)
        c.stroke()
