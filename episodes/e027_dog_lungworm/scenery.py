"""Backgrounds of e027, in the series' soft painted look.

  garden(night)      the back garden: fence, lettuce bed, lawn; he stands on y = GY
  front_grass(...)   swaying lawn grass in front of the actors
  lawn(night)        the same lawn at Jelly's height: grass blades like trees, wet soil; ground at y = LY
  slug_flesh()       inside Jelly's foot, at Linguini's size
  heart_map(c, ...)  lungs, right side of the heart (cut open) and the big vessel between them, seen from the front
  air_sacs() / vein  deep in the lung
  clinic()           the vet's room with the table (top at y = TABLE)
  world(c, ...)      the map card
"""
import math

import cairo

from engine import backgrounds as bg
from engine.backgrounds import HH, W
from engine.core import TAU, Palette, ellipse, hexc, lerp, mix, new_surface, rng, rounded_rect, smooth_path
from episodes.e027_dog_lungworm.mapdata import LAND

GY, LY, TABLE = 1400, 1330, 1290
_cache = {}


def _cached(key, fn):
    if key not in _cache:
        _cache[key] = fn()
    return _cache[key]


def _grad(c, y0, y1, stops, a=1.0):
    g = cairo.LinearGradient(0, y0, 0, y1)
    for off, col in stops:
        q = hexc(col)
        g.add_color_stop_rgba(off, q[0], q[1], q[2], a)
    c.set_source(g)


def _night(c, strength=0.80, moon=(800, 420)):
    c.save()
    c.set_operator(cairo.OPERATOR_MULTIPLY)
    c.set_source_rgba(*mix((1, 1, 1, 1), hexc("#54669f"), strength))
    c.paint()
    c.restore()
    if moon:
        x, y = moon
        g = cairo.RadialGradient(x, y, 30, x, y, 560)
        g.add_color_stop_rgba(0, 0.90, 0.94, 1, 0.50)
        g.add_color_stop_rgba(0.3, 0.75, 0.83, 1, 0.16)
        g.add_color_stop_rgba(1, 0.7, 0.8, 1, 0)
        c.set_source(g)
        c.paint()
        c.arc(x, y, 58, 0, TAU)
        c.set_source_rgba(*hexc("#f7f4e0"))
        c.fill()
        for dx, dy, q in ((-18, -10, 12), (14, 16, 9), (12, -22, 6)):
            c.arc(x + dx, y + dy, q, 0, TAU)
            c.set_source_rgba(*hexc("#dcdcc8")[:3], 0.8)
            c.fill()


def blade(c, x, y, h, lean, w, col, bend=0.0, rib=True):
    """One grass blade: broad at the foot, a fine tip that nods over."""
    tx, ty = x + lean * h + bend, y - h * (1 - 0.16 * abs(lean))
    mx, my = x + lean * h * 0.30 + bend * 0.25, y - h * 0.60
    c.move_to(x - w / 2, y)
    c.curve_to(x - w * 0.55, y - h * 0.3, mx - w * 0.5, my, tx, ty)
    c.curve_to(mx + w * 0.55, my + h * 0.03, x + w * 0.6, y - h * 0.28, x + w / 2, y)
    c.close_path()
    c.set_source_rgba(*col)
    c.fill()
    if rib and w > 12:
        c.move_to(x, y)
        c.curve_to(x, y - h * 0.3, mx, my, tx, ty)
        c.set_source_rgba(*mix(col, (1, 1, 0.85, 1), 0.35)[:3], 0.6 * col[3])
        c.set_line_width(max(1.5, w * 0.09))
        c.stroke()


def _lettuce(c, r, x, y, s, pal):
    for n, rad, k in ((9, 1.0, 0.0), (7, 0.72, 0.4), (5, 0.42, 0.75)):
        for i in range(n):
            a = math.pi + math.pi * (i + 0.5) / n + r.uniform(-0.1, 0.1)
            lx, ly = x + math.cos(a) * 46 * s * rad, y - 12 * s + math.sin(a) * 52 * s * rad
            pts = [(x, y - 6 * s)]
            for j in range(7):                               # frilly edge
                b = a + (j - 3) * 0.26
                q = (1.0 if j % 2 else 0.88) * s * rad
                pts.append((x + math.cos(b) * 62 * q, y - 10 * s + math.sin(b) * 66 * q))
            smooth_path(c, pts, closed=True)
            c.set_source_rgba(*mix(hexc(pal[0]), hexc(pal[1]), k + r.uniform(0, 0.25)))
            c.fill_preserve()
            c.set_source_rgba(*hexc(pal[2])[:3], 0.55)
            c.set_line_width(2)
            c.stroke()
            c.move_to(x, y - 6 * s)
            c.line_to(lx, ly)
            c.set_source_rgba(1, 1, 0.9, 0.45)
            c.set_line_width(2.4 * s)
            c.stroke()


def garden(night=False, seed=271):
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, 900, [(0, "#f7efd6"), (0.5, "#e8eed2"), (1, "#d3e2b4")])
        c.paint()
        for i in range(7):                                   # soft clouds after rain
            x, y = r.uniform(0, W), r.uniform(230, 520)
            for _ in range(6):
                ellipse(c, x + r.uniform(-90, 90), y + r.uniform(-14, 14), r.uniform(50, 100), r.uniform(18, 34))
                c.set_source_rgba(1, 1, 0.98, 0.16)
                c.fill()
        bg._blob_trees(c, r, 800, ("#a9c48c", "#8fb274"), 24, (80, 170))
        bg._blob_trees(c, r, 850, ("#86a866", "#6f9454"), 22, (60, 120))
        for i in range(17):                                  # the fence
            x, w = -20 + i * 66, 60
            col = mix(hexc("#b88a5c"), hexc("#a0734a"), r.random())
            top = 812 + r.uniform(-4, 4)
            c.move_to(x, 1080)
            c.line_to(x, top + 18)
            c.curve_to(x + 4, top, x + w - 4, top, x + w, top + 18)
            c.line_to(x + w, 1080)
            c.close_path()
            c.set_source_rgba(*col)
            c.fill_preserve()
            c.set_source_rgba(*hexc("#6a4626")[:3], 0.55)
            c.set_line_width(2.5)
            c.stroke()
            for _ in range(5):
                gx, gy = x + r.uniform(8, w - 8), r.uniform(top + 30, 960)
                c.move_to(gx, gy)
                c.curve_to(gx + 3, gy + 30, gx - 3, gy + 60, gx + 1, gy + r.uniform(60, 120))
                c.set_source_rgba(*hexc("#7d5530")[:3], 0.28)
                c.set_line_width(1.8)
                c.stroke()
        for y in (874, 1004):
            rounded_rect(c, -20, y, W + 40, 26, 5)
            c.set_source_rgba(*hexc("#9a6d44")[:3], 0.95)
            c.fill_preserve()
            c.set_source_rgba(*hexc("#6a4626")[:3], 0.5)
            c.set_line_width(2)
            c.stroke()
        for k in range(70):                                  # a climbing plant on the fence
            x, y = 900 + r.gauss(40, 70), 830 + abs(r.gauss(60, 70))
            ellipse(c, x, y, r.uniform(13, 24), r.uniform(9, 15), r.uniform(0, 3))
            c.set_source_rgba(*mix(hexc("#6f9a4c"), hexc("#4f7a3a"), r.random())[:3], 0.95)
            c.fill()
        for k in range(9):
            x, y = 905 + r.gauss(40, 60), 835 + abs(r.gauss(50, 50))
            for j in range(5):
                a = j * TAU / 5
                c.arc(x + math.cos(a) * 8, y + math.sin(a) * 8, 7, 0, TAU)
                c.set_source_rgba(*hexc("#e9a9c0"))
                c.fill()
            c.arc(x, y, 5, 0, TAU)
            c.set_source_rgba(*hexc("#fbe9a0"))
            c.fill()
        c.move_to(-20, 1060)                                 # the lettuce bed
        c.curve_to(200, 1040, 500, 1050, W + 20, 1046)
        c.line_to(W + 20, 1126)
        c.curve_to(700, 1140, 300, 1132, -20, 1140)
        c.close_path()
        c.set_source_rgba(*hexc("#7a583c"))
        c.fill()
        for _ in range(260):
            ellipse(c, r.uniform(0, W), r.uniform(1056, 1130), r.uniform(3, 9), r.uniform(2, 5), r.uniform(0, 3))
            c.set_source_rgba(*hexc(r.choice(("#8f6b4a", "#5f4229", "#a17c58")))[:3], 0.7)
            c.fill()
        for i in range(8):
            _lettuce(c, r, 60 + i * 138 + r.uniform(-12, 12), 1108 + r.uniform(-5, 5), r.uniform(0.82, 1.0),
                     ("#a8586a", "#8fb65c", "#5e2c3a") if i % 3 == 1 else ("#8dbb52", "#d3e79a", "#4c7a2c"))
        _grad(c, 1120, HH, [(0, "#a5c877"), (0.28, "#8fbb62"), (1, "#5d8b3d")])
        c.move_to(0, HH)
        for x in range(0, W + 40, 40):
            c.line_to(x, 1128 + 5 * math.sin(x / 90))
        c.line_to(W, HH)
        c.close_path()
        c.fill()
        bg._grass_blades(c, r, 1140, 1330, 800, ("#a3cb74", "#7fab55"), (14, 34), (2, 4), 0.75)
        for _ in range(46):                                  # daisies
            x, y = r.uniform(0, W), r.uniform(1160, 1350)
            q = r.uniform(3.2, 4.6)
            for j in range(6):
                a = j * TAU / 6
                c.arc(x + math.cos(a) * q * 1.3, y + math.sin(a) * q * 0.9, q * 0.8, 0, TAU)
                c.set_source_rgba(1, 1, 0.96, 0.95)
                c.fill()
            c.arc(x, y, q * 0.7, 0, TAU)
            c.set_source_rgba(*hexc("#f2c94f"))
            c.fill()
        bg._grass_blades(c, r, 1330, 1440, 520, ("#93be66", "#719d48"), (20, 44), (3, 6), 0.9)
        for _ in range(70):                                  # drops left by the rain
            c.arc(r.uniform(0, W), r.uniform(1180, 1420), r.uniform(1.6, 3.4), 0, TAU)
            c.set_source_rgba(1, 1, 1, 0.75)
            c.fill()
        bg._grass_blades(c, r, 1480, HH + 40, 520, ("#79a84f", "#527f35"), (60, 150), (5, 10))
        if night:
            _night(c)
        return s
    return _cached(("garden", night, seed), build)


def front_grass(c, t, y=1470, h=(54, 104), n=64, seed=5, night=False, x0=-20, x1=W + 20, col=("#6d9c45", "#8fbd60")):
    r = rng(seed)
    for i in range(n):
        x = lerp(x0, x1, (i + r.random()) / n)
        q = mix(hexc(col[0]), hexc(col[1]), r.random())
        if night:                                            # True, or how far into the night
            q = mix(q, hexc("#2c3a63"), 0.62 * float(night))
        hh = r.uniform(*h)
        blade(c, x, y + r.uniform(0, 34), hh, r.uniform(-0.45, 0.45), r.uniform(7, 12), q, bend=4 * math.sin(t * 1.4 + x * 0.013))


def lawn(night=False, seed=272):
    """Down among the grass, at the height of a slug."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, HH, [(0, "#eaf0cf"), (0.35, "#cfe0a2"), (0.6, "#9cc06c"), (1, "#5f8a3e")])
        c.paint()
        for i in range(16):                                  # far, out of focus
            x, y, q = r.uniform(0, W), r.uniform(300, 1050), r.uniform(50, 150)
            g = cairo.RadialGradient(x, y, 0, x, y, q)
            col = hexc(r.choice(("#f6f4d8", "#bcd888", "#e4d3a6", "#a9cf7c")))
            g.add_color_stop_rgba(0, *col[:3], 0.5)
            g.add_color_stop_rgba(0.75, *col[:3], 0.32)
            g.add_color_stop_rgba(1, *col[:3], 0)
            c.set_source(g)
            c.arc(x, y, q, 0, TAU)
            c.fill()
        layers = ((26, 500, 900, 22, 40, "#b5d388", "#9dc16c", 0.55, 1270),
                  (22, 420, 860, 28, 52, "#93bd62", "#78a64a", 0.85, 1290),
                  (15, 260, 640, 30, 56, "#7eae4e", "#5f9038", 1.0, 1305))
        for layer, (n, h0, h1, w0, w1, c0, c1, a, base) in enumerate(layers):
            for i in range(n):
                x = r.uniform(-60, W + 60)
                if layer == 2 and 200 < x < 880:             # keep the stage clear for the actors
                    continue
                q = mix(hexc(c0), hexc(c1), r.random())
                blade(c, x, base + 20, r.uniform(h0, h1), r.uniform(-0.42, 0.42), r.uniform(w0, w1), (*q[:3], a))
        c.move_to(0, HH)                                     # wet soil with moss
        for x in range(0, W + 30, 30):
            c.line_to(x, 1288 + 9 * math.sin(x / 70) + 5 * math.sin(x / 23))
        c.line_to(W, HH)
        c.close_path()
        _grad(c, 1280, HH, [(0, "#8a6a46"), (0.12, "#775638"), (1, "#4a331f")])
        c.fill()
        for _ in range(420):
            y = 1300 + (r.random() ** 1.2) * 800
            q = 1 + (y - 1300) / 400
            ellipse(c, r.uniform(0, W), y, r.uniform(4, 14) * q, r.uniform(3, 8) * q, r.uniform(0, 3))
            c.set_source_rgba(*hexc(r.choice(("#9a7850", "#5f4329", "#82603c", "#a98a60", "#6f5233")))[:3], 0.65)
            c.fill()
        for _ in range(500):
            ellipse(c, r.uniform(0, W), 1290 + abs(r.gauss(0, 26)), r.uniform(3, 9), r.uniform(3, 8))
            c.set_source_rgba(*mix(hexc("#86ad4c"), hexc("#5d8434"), r.random())[:3], 0.8)
            c.fill()
        for _ in range(40):
            x, y, rr = r.uniform(0, W), r.uniform(1370, 1700), r.uniform(5, 13)
            ellipse(c, x, y, rr * 1.4, rr * 0.8)
            c.set_source_rgba(0.85, 0.94, 1, 0.30)
            c.fill()
            ellipse(c, x - rr * 0.4, y - rr * 0.3, rr * 0.5, rr * 0.2)
            c.set_source_rgba(1, 1, 1, 0.7)
            c.fill()
        if night:
            _night(c, 0.74, moon=None)
            g = cairo.RadialGradient(760, 420, 20, 760, 420, 900)
            g.add_color_stop_rgba(0, 0.80, 0.88, 1, 0.42)
            g.add_color_stop_rgba(1, 0.7, 0.8, 1, 0)
            c.set_source(g)
            c.paint()
        return s
    return _cached(("lawn", night, seed), build)


def slug_flesh(seed=273):
    """The muscle of a slug's foot, huge: crossing soft fibres and round gland cells."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, HH, [(0, "#c47738"), (0.35, "#eab273"), (0.6, "#f0c08a"), (1, "#b4662e")])
        c.paint()
        for i in range(150):
            y, a = r.uniform(-60, HH + 60), r.uniform(-0.5, 0.5)
            x = r.uniform(-200, W)
            L = r.uniform(300, 800)
            c.move_to(x, y)
            c.curve_to(x + L * 0.3, y + L * 0.2 * a - 30, x + L * 0.7, y + L * 0.8 * a + 30, x + L, y + L * a)
            c.set_source_rgba(*hexc(r.choice(("#fbdcae", "#d98e4c", "#f6cc98", "#b9692f")))[:3], 0.30)
            c.set_line_width(r.uniform(8, 30))
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke()
        for i in range(34):
            x, y, q = r.uniform(0, W), r.uniform(0, HH), r.uniform(34, 84)
            if abs(x - 540) < 300 and abs(y - 1060) < 260:
                continue
            ellipse(c, x, y, q, q * 0.82, r.uniform(0, 3))
            c.set_source_rgba(*hexc("#fbe4bd")[:3], 0.50)
            c.fill_preserve()
            c.set_source_rgba(*hexc("#b06a34")[:3], 0.40)
            c.set_line_width(4)
            c.stroke()
            ellipse(c, x + q * 0.2, y, q * 0.28, q * 0.25)
            c.set_source_rgba(*hexc("#b9743c")[:3], 0.45)
            c.fill()
        return s
    return _cached(("flesh", seed), build)


# ---------------------------------------------------------------- the heart and the lungs, from the front
HX, HY = 540, 1120
WALL = Palette("#cf5560", "#f0989a", "#93303e", "#5a1822")
BLOODC = hexc("#8f2638")
PIPE = Palette("#dfe3dc", "#ffffff", "#a9b3ac", "#6a766e")
# the way she lies: head up in the big vessel, tail down in the chamber
SPOT = [(560, 800), (548, 850), (566, 905), (556, 965), (520, 1020), (494, 1080), (500, 1140), (536, 1180)]


def heart_map(c, st, t):
    """Two lungs, the heart between them; the right side of the heart (on the viewer's left) cut open to show its chamber
    and the big vessel that leaves it, splits in two and branches into both lungs."""
    br = 1 + 0.018 * math.sin(t * 1.9)
    b = 0.030 * max(0.0, math.sin(t * 6.2)) ** 4
    LP = Palette("#eea6a8", "#fbd5d2", "#c4727a", "#8a424c")

    def mirror(pts, m):
        return [(540 + m * (x - 540) * br, 930 + (y - 930) * br) for x, y in pts]

    def tube(path, w, pal=WALL, inner=None):
        for col, k in ((pal.line, 1.0), (pal.base, 0.88), (inner or pal.light, 0.60 if inner else 0.2)):
            smooth_path(c, path)
            c.set_source_rgba(*col[:3], 1)
            c.set_line_width(w * k)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.set_line_join(cairo.LINE_JOIN_ROUND)
            c.stroke()
    edge = [(654, 590), (690, 540), (752, 534), (826, 606), (900, 760), (940, 960), (936, 1180), (880, 1300), (800, 1280), (730, 1200), (700, 1080), (668, 940), (650, 760)]
    for m in (-1, 1):
        def lung(cc, m=m):
            smooth_path(cc, mirror(edge, m), closed=True)
        st.part(c, lung, LP, 540 + m * 260, 930, 330, seed=2760 + m)
        c.save()
        lung(c)
        c.clip()
        r = rng(2762 + m)
        for _ in range(170):
            c.arc(540 + m * r.uniform(90, 420), r.uniform(520, 1310), r.uniform(6, 17), 0, TAU)
            c.set_source_rgba(1, 1, 1, 0.14)
            c.fill()
        smooth_path(c, mirror([(650, 900), (760, 980), (930, 1000)], m))
        c.set_source_rgba(*LP.line[:3], 0.4)
        c.set_line_width(5)
        c.stroke()
        c.restore()
    tube([(540, 470), (540, 560), (540, 660)], 62, PIPE)     # windpipe
    for m in (-1, 1):
        tube([(540, 655), (540 + m * 60, 700), (540 + m * 140, 740)], 42, PIPE)
    for i in range(8):
        c.new_sub_path()
        c.arc(540, 462 + i * 27, 27, 0.5, math.pi - 0.5)
        c.set_source_rgba(*hexc("#8a968e")[:3], 0.7)
        c.set_line_width(4)
        c.stroke()
    for m in (-1, 1):                                        # branches in the lungs
        for tw, w in (([(700, 860), (780, 900), (840, 990)], 30), ([(720, 866), (790, 800), (810, 700)], 26),
                      ([(780, 900), (800, 1010), (790, 1120)], 22), ([(790, 800), (860, 830), (900, 900)], 18)):
            tube(mirror(tw, m), w)
        tube([(556, 806), (556 + m * 80, 806), (540 + m * 190, 872)], 74, inner=BLOODC)
    hs = 1 + b

    def hp(x, y):
        return HX + (x - HX) * hs, HY + (y - HY) * hs

    def heart(cc):
        smooth_path(cc, [hp(*q) for q in [(420, 960), (470, 920), (540, 930), (610, 925), (690, 960), (726, 1050), (706, 1160), (640, 1262), (566, 1316), (500, 1282), (430, 1200), (390, 1090), (392, 1010)]], closed=True)
    tube([(430, 700), (426, 820), (440, 960)], 60, Palette("#8b4a68", "#c08aa0", "#5c2c44", "#3c1828"))       # the big vein bringing the blood in
    heart(c)
    c.set_source_rgba(*WALL.base)
    c.fill()
    st.part(c, heart, WALL, 550, 1110, 200, seed=2766)
    smooth_path(c, [hp(*q) for q in [(640, 950), (620, 1060), (596, 1180), (560, 1300)]])
    c.set_source_rgba(*WALL.line[:3], 0.6)
    c.set_line_width(6)
    c.stroke()
    for pth in ([(660, 1000), (680, 1080), (650, 1160)], [(676, 1080), (700, 1120)], [(668, 1040), (640, 1090)]):
        smooth_path(c, [hp(*q) for q in pth])
        c.set_source_rgba(*hexc("#f4b7a0")[:3], 0.75)
        c.set_line_width(7)
        c.stroke()

    def room(cc):                                            # the open chamber, running up into the vessel
        smooth_path(cc, [hp(*q) for q in [(524, 880), (588, 880), (590, 960), (584, 1040), (566, 1130), (548, 1214), (516, 1224), (466, 1170), (434, 1090), (436, 1020), (480, 985), (518, 950)]], closed=True)
    for k, col in ((20, WALL.line), (12, hexc("#f3b3b0"))):
        room(c)
        c.set_source_rgba(*col)
        c.set_line_width(k)
        c.stroke()
    c.save()
    room(c)
    c.clip()
    g = cairo.RadialGradient(530, 1010, 20, 520, 1080, 240)
    g.add_color_stop_rgba(0, *hexc("#b03a4a"))
    g.add_color_stop_rgba(1, *hexc("#75192a"))
    c.set_source(g)
    c.paint()
    for i in range(5):                                       # ridges of muscle inside
        smooth_path(c, [hp(444 + i * 22, 1090 + i * 20), hp(470 + i * 16, 1130 + i * 16), hp(486 + i * 12, 1190 + i * 8)])
        c.set_source_rgba(*hexc("#c9596a")[:3], 0.45)
        c.set_line_width(9)
        c.stroke()
    c.restore()
    for k, col in ((92, WALL.line), (80, hexc("#f3b3b0")), (64, BLOODC)):          # the vessel up from the chamber, open as well
        smooth_path(c, [(556, 800), (554, 860), (555, 905), (554, 950)])
        c.set_source_rgba(*col)
        c.set_line_width(k)
        c.set_line_cap(cairo.LINE_CAP_BUTT)
        c.stroke()
    for m in (-1, 1):
        smooth_path(c, [(556, 806), (556 + m * 80, 806), (540 + m * 170, 862)])
        c.set_source_rgba(*BLOODC)
        c.set_line_width(46)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()


def flow(c, t, a=1.0, n=80, seed=4):
    """Blood moving through the open heart: specks, far too small for single cells at this scale."""
    r = rng(seed)
    way = [(470, 1030), (470, 1110), (510, 1160), (540, 1080), (552, 980), (554, 880), (556, 812)]
    for i in range(n):
        u = (t * 0.22 + r.random()) % 1.0
        m = r.choice((-1, 1))
        o, rad = r.uniform(-20, 20), r.uniform(2.2, 4.4)
        if u < 0.7:
            k = u / 0.7 * (len(way) - 1)
            j = min(len(way) - 2, int(k))
            x, y = lerp(way[j][0], way[j + 1][0], k - j) + o, lerp(way[j][1], way[j + 1][1], k - j) + o * 0.3
        else:
            k = (u - 0.7) / 0.3
            x, y = 556 + m * 170 * k, 808 + 56 * k * k + o * 0.6
        c.arc(x, y, rad, 0, TAU)
        c.set_source_rgba(*hexc("#e58088")[:3], 0.6 * a * min(1, (1 - u) * 6, u * 8))
        c.fill()


# ---------------------------------------------------------------- deep in the lung
SACS = [(210, 620, 150), (480, 560, 165), (770, 610, 160), (980, 760, 150), (110, 880, 150), (960, 1060, 165), (120, 1170, 160), (330, 1330, 170), (640, 1380, 180), (900, 1370, 160)]


def air_sacs(seed=274):
    """Round air sacs packed like grapes, a blood vessel winding between them."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, HH, [(0, "#c9747c"), (0.5, "#e7a09c"), (1, "#b2606a")])
        c.paint()
        more = [(r.uniform(-60, W + 60), y, r.uniform(110, 170)) for y in (330, 1580, 1740, 1900, 2060) for _ in range(6)]
        for x, y, q in more + SACS:
            g = cairo.RadialGradient(x - q * 0.3, y - q * 0.35, q * 0.1, x, y, q)
            g.add_color_stop_rgba(0, *hexc("#fff2ea"))
            g.add_color_stop_rgba(0.7, *hexc("#f8cfc6"))
            g.add_color_stop_rgba(1, *hexc("#e39a96"))
            c.arc(x, y, q, 0, TAU)
            c.set_source(g)
            c.fill_preserve()
            c.set_source_rgba(*hexc("#a24c56")[:3], 0.75)
            c.set_line_width(7)
            c.stroke()
            for k in range(3):                               # the fine net of blood vessels on each sac
                a0 = r.uniform(0, TAU)
                c.new_sub_path()
                c.arc(x, y, q * 0.92, a0, a0 + r.uniform(0.8, 1.5))
                c.set_source_rgba(*hexc("#c9485a")[:3], 0.55)
                c.set_line_width(8)
                c.set_line_cap(cairo.LINE_CAP_ROUND)
                c.stroke()
        return s
    return _cached(("sacs", seed), build)


VEIN = [(-80, 1010), (120, 1020), (300, 985), (470, 1010), (640, 1080), (800, 1040), (870, 900), (800, 800), (660, 770), (520, 800), (400, 770), (330, 700)]


def vein(c, w=112):
    """The small blood vessel between the sacs, cut open so the eggs inside it can be seen."""
    for col, k in (("#6e2030", 1.10), ("#cf5560", 1.0), ("#f0a3a2", 0.80), ("#a5303f", 0.72)):
        smooth_path(c, VEIN)
        c.set_source_rgba(*hexc(col))
        c.set_line_width(w * k)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.stroke()


# ---------------------------------------------------------------- the vet's room
def clinic(seed=275):
    def build():
        s, c = new_surface(W, HH)
        _grad(c, 0, 1300, [(0, "#e6efe6"), (1, "#cfe0d6")])
        c.paint()
        g = cairo.RadialGradient(300, 420, 30, 300, 420, 800)
        g.add_color_stop_rgba(0, 1, 1, 0.92, 0.75)
        g.add_color_stop_rgba(1, 1, 1, 0.92, 0)
        c.set_source(g)
        c.paint()
        for x in range(0, W, 120):                           # panelled wall
            c.move_to(x, 900)
            c.line_to(x, 1300)
            c.set_source_rgba(*hexc("#9dbcae")[:3], 0.35)
            c.set_line_width(3)
            c.stroke()
        rounded_rect(c, -10, 884, W + 20, 18, 4)
        c.set_source_rgba(*hexc("#b4cdbf"))
        c.fill()
        rounded_rect(c, 700, 740, 330, 18, 5)                # shelf with jars
        c.set_source_rgba(*hexc("#b98c5e"))
        c.fill()
        for x, h, col in ((740, 92, "#f1c9a2"), (806, 116, "#a9cfd8"), (872, 84, "#f2e2a0"), (940, 104, "#d9b4c8")):
            rounded_rect(c, x - 25, 740 - h, 50, h, 10)
            c.set_source_rgba(*hexc(col)[:3], 0.95)
            c.fill_preserve()
            c.set_source_rgba(*hexc("#5d6d66")[:3], 0.6)
            c.set_line_width(3)
            c.stroke()
            rounded_rect(c, x - 21, 740 - h - 14, 42, 16, 5)
            c.set_source_rgba(*hexc("#7d8f88"))
            c.fill()
        rounded_rect(c, 46, 560, 212, 290, 10)               # a calendar with a paw on it
        c.set_source_rgba(*hexc("#fffaf0"))
        c.fill_preserve()
        c.set_source_rgba(*hexc("#8fae9f"))
        c.set_line_width(7)
        c.stroke()
        for x, y, a, b in ((152, 640, 27, 22), (119, 609, 10, 13), (140, 591, 10, 14), (164, 591, 10, 14), (185, 609, 10, 13)):
            ellipse(c, x, y, a, b)
            c.set_source_rgba(*hexc("#7fb0a0"))
            c.fill()
        for i in range(12):
            rounded_rect(c, 57 + (i % 4) * 50, 694 + (i // 4) * 44, 40, 36, 6)
            c.set_source_rgba(*hexc("#dfe9e0"))
            c.fill()
        _grad(c, TABLE + 64, HH, [(0, "#a9c4b8"), (1, "#7d9c90")])
        c.rectangle(0, TABLE + 64, W, HH)
        c.fill()
        _grad(c, TABLE, TABLE + 70, [(0, "#dfe6e8"), (1, "#b3c0c5")])
        rounded_rect(c, -40, TABLE - 6, W + 80, 70, 14)      # the table
        c.fill_preserve()
        c.set_source_rgba(*hexc("#6f7f86"))
        c.set_line_width(4)
        c.stroke()
        rounded_rect(c, 20, TABLE - 20, W - 40, 24, 10)      # a soft blanket
        c.set_source_rgba(*hexc("#8fb7c9"))
        c.fill()
        return s
    return _cached(("clinic", seed), build)


# ---------------------------------------------------------------- the map
K = 25.0                                                     # px per degree of latitude
KX = K * math.cos(math.radians(50))


def geo(lon, lat):
    return 540 + (lon - 9.0) * KX, 900 - (lat - 50.0) * K


def world(c, t, dx=0.0, show=1.0, can=0.0):
    """Sea and land; `show` colours the countries where the worm is established, `can` the Atlantic corner of Canada."""
    c.save()
    c.set_source_rgba(*hexc("#c8dcde"))
    c.paint()
    o = (dx * 0.6 + 10 * math.sin(t * 0.8)) % 160
    for i in range(34):                                      # quiet waves
        y = 150 + i * 60
        for x in range(-520 + (i % 2) * 80, W + 400, 160):
            c.move_to(x + o, y)
            c.curve_to(x + 20 + o, y - 8, x + 40 + o, y + 8, x + 60 + o, y)
            c.set_source_rgba(1, 1, 1, 0.35)
            c.set_line_width(3)
            c.stroke()
    c.translate(dx, 0)
    base, hot = hexc("#efe2c0"), hexc("#e58a66")

    def trace(pts):
        c.move_to(*pts[0])
        for p in pts[1:]:
            c.line_to(*p)
        c.close_path()
    for pas in (0, 1):
        for kind, poly in LAND:
            pts = [geo(*p) for p in poly]
            if max(p[0] for p in pts) + dx < -300 or min(p[0] for p in pts) + dx > W + 300:
                continue
            trace(pts)
            if pas == 0:
                c.set_source_rgba(*hexc("#7fa3a8")[:3], 0.55)
                c.set_line_width(11)
                c.set_line_join(cairo.LINE_JOIN_ROUND)
                c.stroke()
                continue
            c.set_source_rgba(*(mix(base, hot, 0.85 * show) if kind == 1 else base))
            c.fill()
            if kind == 2 and can > 0:
                c.save()
                trace(pts)
                c.clip()
                for lon, lat, q in ((-56.0, 48.6, 4.1), (-63.2, 45.1, 2.5)):
                    x, y = geo(lon, lat)
                    g = cairo.RadialGradient(x, y, 0, x, y, q * K)
                    g.add_color_stop_rgba(0, *hot[:3], 0.95 * can)
                    g.add_color_stop_rgba(0.72, *hot[:3], 0.85 * can)
                    g.add_color_stop_rgba(1, *hot[:3], 0)
                    c.set_source(g)
                    c.arc(x, y, q * K, 0, TAU)
                    c.fill()
                c.restore()
            trace(pts)
            c.set_source_rgba(*hexc("#8a6a48")[:3], 0.85)
            c.set_line_width(2.4)
            c.stroke()
    c.restore()
