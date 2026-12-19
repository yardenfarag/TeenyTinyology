"""Backgrounds for episode 014 (cached bitmaps, all drawn in code).

paddock()      a horse farm in the west of England: hills with hedges, a stable, post-and-rail fences. PW wide: Ziggy's
               field on the left, the neighbour's on the right of the dividing fence. Animals stand at GROUND.
savannah()     an East African plain, ground at GROUND
backs(kind)    the top of an animal's back up close, BW wide, sky behind, the edge at ridge(x):
               "ziggy" (cream and brown hair) | "horse" (bay hair) | "black" | "white" | "striped" (cloth)
rail()         the top rail of the fence, at a horsefly's scale; she stands on RAIL_Y
"""
import math

import cairo

from engine.backgrounds import HH
from engine.core import TAU, W, clamp, ease, ellipse, hexc, lerp, mix, new_surface, rng, smooth_path

PW, BW = 2000, 2300
GROUND = 1430
RAIL_Y = 1235
_cache = {}


def _cached(key, fn):
    if key not in _cache:
        _cache[key] = fn()
    return _cache[key]


def _sky(c, w, y1, stops, sun=(0.7, 330, 760)):
    g = cairo.LinearGradient(0, 0, 0, y1)
    for o, col in stops:
        g.add_color_stop_rgba(o, *hexc(col))
    c.set_source(g)
    c.paint()
    g = cairo.RadialGradient(w * sun[0], sun[1], 0, w * sun[0], sun[1], sun[2])
    g.add_color_stop_rgba(0, 1, 0.98, 0.86, 0.75)
    g.add_color_stop_rgba(1, 1, 0.98, 0.86, 0)
    c.set_source(g)
    c.paint()


def _clouds(c, r, w, y0, y1, n, a=0.5):
    for _ in range(n):
        x, y, k = r.uniform(0, w), r.uniform(y0, y1), r.uniform(0.7, 1.4)
        for i in range(9):
            u = i / 8 - 0.5
            rr = (34 + 40 * (1 - abs(u) * 1.8)) * k
            g = cairo.RadialGradient(x + u * 300 * k, y - rr * 0.3, 0, x + u * 300 * k, y - rr * 0.3, rr)
            g.add_color_stop_rgba(0, 1, 1, 1, a)
            g.add_color_stop_rgba(0.6, 1, 1, 1, a * 0.6)
            g.add_color_stop_rgba(1, 1, 1, 1, 0)
            c.set_source(g)
            c.paint()


def _hill(c, w, y, amp, freq, ph, top, low):
    c.move_to(-10, HH)
    for x in range(-10, w + 21, 20):
        c.line_to(x, y + amp * math.sin(x * freq + ph) + amp * 0.4 * math.sin(x * freq * 2.3 + ph * 2))
    c.line_to(w + 20, HH)
    c.close_path()
    g = cairo.LinearGradient(0, y - amp, 0, y + 260)
    g.add_color_stop_rgba(0, *hexc(top))
    g.add_color_stop_rgba(1, *hexc(low))
    c.set_source(g)
    c.fill()


def _tree(c, r, x, y, s, cols=("#7ea45c", "#5f8a45")):
    c.set_source_rgba(*hexc("#6b553b"))
    c.rectangle(x - 5 * s, y - 70 * s, 10 * s, 74 * s)
    c.fill()
    for i in range(34):
        a, d = r.uniform(0, TAU), r.uniform(0, 1) ** 0.6
        px, py = x + math.cos(a) * d * 74 * s, y - 130 * s + math.sin(a) * d * 62 * s
        rr = r.uniform(18, 34) * s
        k = clamp((py - (y - 190 * s)) / (130 * s))
        c.arc(px, py, rr, 0, TAU)
        c.set_source_rgba(*mix(hexc(cols[0]), hexc(cols[1]), k * 0.8 + 0.2 * r.random()))
        c.fill()


def _hedge(c, r, x0, x1, y, h, cols=("#86a862", "#648b48")):
    x = x0
    while x < x1:
        rr = r.uniform(0.6, 1.0) * h
        c.arc(x, y + r.uniform(-0.15, 0.1) * h, rr, 0, TAU)
        c.set_source_rgba(*mix(hexc(cols[0]), hexc(cols[1]), r.random()))
        c.fill()
        x += h * 0.55


def _blades(c, r, w, y0, y1, n, cols, h, lw, a=1.0):
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for _ in range(n):
        x, y, hh, lean = r.uniform(-20, w + 20), r.uniform(y0, y1), r.uniform(*h), r.uniform(-0.35, 0.35)
        c.move_to(x, y)
        c.curve_to(x + lean * hh * 0.3, y - hh * 0.5, x + lean * hh * 0.7, y - hh * 0.8, x + lean * hh, y - hh)
        c.set_source_rgba(*mix(hexc(cols[0]), hexc(cols[1]), r.random())[:3], a)
        c.set_line_width(r.uniform(*lw))
        c.stroke()


WOOD, WOOD_D, WOOD_L = hexc("#a98f6c"), hexc("#6f5a40"), hexc("#cdb592")


def _board(c, x0, y0, x1, y1, w0, w1=None):
    """One board or post from end to end, with a lit upper edge and a dark lower one."""
    w1 = w0 if w1 is None else w1
    d = math.hypot(x1 - x0, y1 - y0)
    nx, ny = -(y1 - y0) / d, (x1 - x0) / d
    for k, col in ((1.0, WOOD_D), (0.80, WOOD)):
        c.move_to(x0 - nx * w0 * k / 2, y0 - ny * w0 * k / 2)
        c.line_to(x1 - nx * w1 * k / 2, y1 - ny * w1 * k / 2)
        c.line_to(x1 + nx * w1 * k / 2, y1 + ny * w1 * k / 2)
        c.line_to(x0 + nx * w0 * k / 2, y0 + ny * w0 * k / 2)
        c.close_path()
        c.set_source_rgba(*col)
        c.fill()
    s = -1 if ny > 0 else 1
    c.move_to(x0 + s * nx * w0 * 0.26, y0 + s * ny * w0 * 0.26)
    c.line_to(x1 + s * nx * w1 * 0.26, y1 + s * ny * w1 * 0.26)
    c.set_source_rgba(*WOOD_L[:3], 0.8)
    c.set_line_width(w0 * 0.18)
    c.stroke()


def paddock():
    def build():
        s, c = new_surface(PW, HH)
        r = rng(2101)
        _sky(c, PW, 1000, [(0, "#cfe4ee"), (0.55, "#e6efe4"), (1, "#f4efd6")])
        _clouds(c, r, PW, 330, 660, 6)
        _hill(c, PW, 900, 46, 0.0031, 0.6, "#b9cf9f", "#a6c388")
        _hill(c, PW, 985, 30, 0.0024, 2.2, "#a5c583", "#93b86c")
        _hedge(c, r, -20, PW + 20, 1004, 20, ("#95b377", "#7a9d5c"))
        for x, k in ((90, 1.15), (250, 0.85), (770, 0.8), (1110, 1.2), (1230, 0.9), (1930, 1.1)):
            _tree(c, r, x, 1050, k, ("#93b36f", "#6f9752"))
        # the stable, behind the neighbour's field
        bx, by = 1540, 1080
        c.rectangle(bx, by - 120, 300, 130)
        c.set_source_rgba(*hexc("#b98a66"))
        c.fill()
        c.move_to(bx - 22, by - 116)
        c.line_to(bx + 34, by - 196)
        c.line_to(bx + 268, by - 196)
        c.line_to(bx + 322, by - 116)
        c.close_path()
        c.set_source_rgba(*hexc("#7d6a5c"))
        c.fill()
        for dx in (34, 124, 214):                            # half doors
            c.rectangle(bx + dx, by - 84, 52, 94)
            c.set_source_rgba(*hexc("#4d3d33"))
            c.fill()
            c.rectangle(bx + dx, by - 42, 52, 52)
            c.set_source_rgba(*hexc("#8a6446"))
            c.fill()
        g = cairo.LinearGradient(0, 1040, 0, HH)
        for o, col in ((0, "#a4c877"), (0.3, "#8fbc62"), (1, "#5f8c3d")):
            g.add_color_stop_rgba(o, *hexc(col))
        c.move_to(-10, HH)
        for x in range(-10, PW + 21, 20):
            c.line_to(x, 1076 + 8 * math.sin(x * 0.004))
        c.line_to(PW + 20, HH)
        c.set_source(g)
        c.fill()
        _hedge(c, r, -20, 1500, 1076, 24)
        _blades(c, r, PW, 1110, 1260, 700, ("#9cc46e", "#7aa652"), (16, 44), (2, 4), 0.7)
        # the fence behind the animals
        for y, w in ((1152, 15), (1192, 15), (1232, 15)):
            _board(c, -20, y, PW + 20, y, w)
        for x in range(60, PW, 235):
            _board(c, x, 1128, x, 1268, 24)
        # the fence between the two fields, coming towards us
        for k0, k1 in ((0.0, 1.0),):
            for dy0, dy1, w0, w1 in ((-116, -240, 15, 34), (-76, -156, 15, 34), (-36, -72, 15, 34)):
                _board(c, 986, 1268 + dy0, 1090, 1640 + dy1, w0, w1)
        for k in (0.0, 0.30, 0.95):
            x, y, h = lerp(986, 1090, k), lerp(1268, 1640, k), lerp(140, 300, k)
            _board(c, x, y - h, x, y + 6 + 8 * k, lerp(24, 52, k))
        _blades(c, r, PW, 1262, 1420, 900, ("#93c063", "#74a24a"), (22, 60), (3, 5), 0.75)
        _blades(c, r, PW, 1480, HH + 40, 1150, ("#79a950", "#527f34"), (50, 150), (4, 9))
        for _ in range(70):                                  # daisies and buttercups
            x, y = r.uniform(0, PW), r.uniform(1300, 2050)
            k = lerp(0.6, 1.5, (y - 1300) / 750)
            col = r.choice(("#fffaf0", "#ffd75e"))
            for j in range(6):
                a = j * TAU / 6
                c.arc(x + math.cos(a) * 5 * k, y + math.sin(a) * 4 * k, 3.4 * k, 0, TAU)
            c.set_source_rgba(*hexc(col))
            c.fill()
            c.arc(x, y, 3 * k, 0, TAU)
            c.set_source_rgba(*hexc("#e8a93a"))
            c.fill()
        return s
    return _cached("paddock", build)


def savannah():
    def build():
        s, c = new_surface(PW, HH)
        r = rng(2102)
        _sky(c, PW, 1060, [(0, "#f3d9a8"), (0.55, "#fbe9c4"), (1, "#fdf3d8")], (0.72, 560, 620))
        c.arc(1440, 600, 62, 0, TAU)
        c.set_source_rgba(1, 0.97, 0.84, 0.95)
        c.fill()
        _hill(c, PW, 980, 26, 0.0042, 0.4, "#cdbf94", "#d9c791")
        _hill(c, PW, 1046, 12, 0.006, 1.9, "#dcc68a", "#d6b871")

        def acacia(x, y, k, a):
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.set_source_rgba(*hexc("#7a6546", a))
            for dx, w in ((-74, 8), (-28, 9), (34, 9), (82, 7)):
                c.move_to(x, y)
                c.curve_to(x + 4 * k, y - 60 * k, x + dx * 0.4 * k, y - 120 * k, x + dx * k, y - 176 * k)
                c.set_line_width(w * k)
                c.stroke()
            for _ in range(60):                              # a flat, spreading crown
                u = r.uniform(-1, 1)
                ellipse(c, x + u * 140 * k, y - (184 + 26 * (1 - u * u) * r.random()) * k, r.uniform(18, 34) * k, r.uniform(8, 13) * k, 0)
                c.set_source_rgba(*mix(hexc("#93a060"), hexc("#6d7d45"), r.random())[:3], a)
                c.fill()
        acacia(180, 1110, 1.5, 0.95)
        acacia(760, 1085, 0.8, 0.8)
        acacia(1330, 1115, 1.35, 0.95)
        acacia(1830, 1090, 0.95, 0.85)
        g = cairo.LinearGradient(0, 1080, 0, HH)
        for o, col in ((0, "#dfc57f"), (0.35, "#cfae62"), (1, "#a88442")):
            g.add_color_stop_rgba(o, *hexc(col))
        c.rectangle(0, 1086, PW, HH)
        c.set_source(g)
        c.fill()
        _blades(c, r, PW, 1096, 1250, 1500, ("#e6cf8f", "#c7a75c"), (16, 46), (2, 4), 0.8)
        _blades(c, r, PW, 1250, 1420, 1100, ("#e0c47c", "#b8964d"), (30, 70), (3, 5), 0.8)
        _blades(c, r, PW, 1480, HH + 40, 1150, ("#dcbc6e", "#a5803d"), (70, 190), (4, 9))
        return s
    return _cached("savannah", build)


# ---------------------------------------------------------------- an animal's back, up close
def ridge(x):
    """Height of the back's edge at x (0..BW): a long shallow curve."""
    return 1225 + 0.000085 * (x - 1150) ** 2 + 5 * math.sin(x * 0.0061)


PITCH = 540.0


def _wob(x, y):
    return 16 * math.sin(y * 0.0075 + x * 0.002) + 9 * math.sin(y * 0.017 + x * 0.01)


def stripe(x, y):
    """Dark (True) or pale, for the zebra's back and the striped cloth."""
    d = y - ridge(x)
    return ((x + 0.16 * d + _wob(x, y) - 60) / PITCH) % 1.0 < 0.5


def _soft_field(c, r, w):
    _sky(c, w, 1300, [(0, "#cfe4ea"), (0.5, "#e2edd6"), (0.8, "#c6dba2"), (1, "#a9c881")], (0.5, 420, 900))
    for _ in range(120):                                     # a far, blurred field and hedge
        x, y, rr = r.uniform(0, w), r.uniform(860, 1500), r.uniform(50, 130)
        col = mix(hexc("#b4cf8c"), hexc("#86ad5f"), r.random())
        g = cairo.RadialGradient(x, y, 0, x, y, rr)
        g.add_color_stop_rgba(0, *col[:3], 0.45)
        g.add_color_stop_rgba(0.7, *col[:3], 0.30)
        g.add_color_stop_rgba(1, *col[:3], 0)
        c.set_source(g)
        c.arc(x, y, rr, 0, TAU)
        c.fill()


def _edge(c):
    c.move_to(-10, HH + 10)
    for x in range(-10, BW + 21, 10):
        c.line_to(x, ridge(x))
    c.line_to(BW + 20, HH + 10)
    c.close_path()


HAIR = {"ziggy": (("#f4e7cf", "#e2cda8", "#fff9ec"), ("#75492c", "#5d3820", "#94623f")),
        "horse": (("#8f5d38", "#73462a", "#b27c50"),) * 2}
CLOTH = {"black": ("#26262c", "#3a3a43"), "white": ("#f8f7f3", "#ffffff"), "striped": ("#f0ede5", "#ffffff")}


def backs(kind):
    def build():
        s, c = new_surface(BW, HH)
        r = rng(2103)
        _soft_field(c, r, BW)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        if kind in HAIR:
            pale, dark = HAIR[kind]
            _edge(c)
            c.set_source_rgba(*hexc(pale[0]))
            c.fill()
            if kind == "ziggy":
                c.save()
                _edge(c)
                c.clip()
                for k in range(-2, int(BW / PITCH) + 4):
                    a, b = [], []
                    for j in range(34):
                        y = 1180 + j * 30
                        x = k * PITCH + 60
                        for _ in range(3):
                            x = k * PITCH + 60 - 0.16 * (y - ridge(x)) - _wob(x, y)
                        a.append((x, y))
                        b.append((x + PITCH * 0.5, y))
                    c.move_to(*a[0])
                    for p in a[1:] + b[::-1]:
                        c.line_to(*p)
                    c.close_path()
                    c.set_source_rgba(*hexc(dark[0]))
                    c.fill()
                c.restore()
            rows = []
            for _ in range(15000):                           # the coat: short hairs lying back and down
                x = r.uniform(-20, BW + 40)
                rows.append((ridge(x) + r.uniform(0, 1) ** 1.25 * 830, x))
            for y, x in sorted(rows, reverse=True):
                y = min(y, HH + 20)
                set_ = dark if (kind == "ziggy" and stripe(x, y)) else pale
                L = r.uniform(34, 62)
                d = clamp((y - ridge(x)) / 200)
                a = lerp(0.12, 0.62, d) + r.uniform(-0.12, 0.12)
                c.move_to(x, y)
                c.curve_to(x - L * 0.4, y + L * 0.4 * math.sin(a) - 3, x - L * 0.7, y + L * 0.7 * math.sin(a), x - L * math.cos(a), y + L * math.sin(a))
                c.set_source_rgba(*hexc(r.choice(set_))[:3], 0.62)
                c.set_line_width(r.uniform(2.2, 4.4))
                c.stroke()
            for i in range(1500):                            # hairs that break the edge
                x = r.uniform(-10, BW + 20)
                y = ridge(x) + r.uniform(-1, 14)
                set_ = dark if (kind == "ziggy" and stripe(x, y)) else pale
                L = r.uniform(24, 46) * (1.35 if kind == "ziggy" else 1)
                c.move_to(x, y + 4)
                c.curve_to(x - L * 0.3, y - L * 0.20, x - L * 0.7, y - L * 0.30, x - L, y - L * r.uniform(0.10, 0.34))
                c.set_source_rgba(*hexc(r.choice(set_))[:3], 0.9)
                c.set_line_width(r.uniform(2.4, 4.6))
                c.stroke()
        else:
            base, light = CLOTH[kind]
            _edge(c)
            c.set_source_rgba(*hexc(base))
            c.fill()
            c.save()
            _edge(c)
            c.clip()
            if kind == "striped":
                for k in range(-2, int(BW / PITCH) + 4):
                    x0 = k * PITCH + 60
                    smooth_path(c, [(x0, 1170), (x0 - 18, 1500), (x0 - 70, HH + 30), (x0 + PITCH * 0.5 - 70, HH + 30), (x0 + PITCH * 0.5 - 18, 1500), (x0 + PITCH * 0.5, 1170)], closed=False)
                    c.close_path()
                    c.set_source_rgba(*hexc("#26252a"))
                    c.fill()
            for k in range(-220, 420):                       # the weave
                for sx, al in ((1, 0.10), (-1, 0.07)):
                    c.move_to(k * 11 + (0 if sx > 0 else 600), 1190)
                    c.line_to(k * 11 + sx * 900 + (0 if sx > 0 else 600), HH)
                    c.set_source_rgba(*((1, 1, 1) if kind == "black" else (0.35, 0.3, 0.25)), al)
                    c.set_line_width(2.4)
                    c.stroke()
            for x0 in (310, 980, 1650, 2120):                # soft folds
                for w, al in ((90, 0.05), (50, 0.06), (18, 0.07)):
                    smooth_path(c, [(x0, 1200), (x0 + 60, 1500), (x0 + 40, HH)])
                    c.set_source_rgba(0.1, 0.08, 0.1, al)
                    c.set_line_width(w)
                    c.stroke()
            c.restore()
            for dy, al, lw in ((7, 0.5, 8), (20, 0.16, 18)):  # light along the rounded edge
                for x in range(0, BW + 1, 10):
                    (c.move_to if x == 0 else c.line_to)(x, ridge(x) + dy)
                c.set_source_rgba(*hexc(light)[:3], al)
                c.set_line_width(lw)
                c.stroke()
        c.save()                                             # shade down the side
        _edge(c)
        c.clip()
        g = cairo.LinearGradient(0, 1230, 0, HH)
        g.add_color_stop_rgba(0, 1, 0.95, 0.8, 0.14)
        g.add_color_stop_rgba(0.16, 1, 0.95, 0.8, 0.0)
        g.add_color_stop_rgba(0.35, 0.16, 0.08, 0.04, 0.06)
        g.add_color_stop_rgba(1, 0.16, 0.08, 0.04, 0.50)
        c.set_source(g)
        c.paint()
        c.restore()
        return s
    return _cached(("back", kind), build)


def rail():
    """The top rail of the fence, weathered wood, at her scale; the field far behind is a blur."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(2104)
        _soft_field(c, r, W)
        c.rectangle(-10, RAIL_Y, W + 20, 560)
        g = cairo.LinearGradient(0, RAIL_Y, 0, RAIL_Y + 560)
        for o, col in ((0, "#d8c3a0"), (0.07, "#bfa680"), (0.6, "#a08662"), (1, "#7d6646")):
            g.add_color_stop_rgba(o, *hexc(col))
        c.set_source(g)
        c.fill()
        c.rectangle(-10, RAIL_Y + 560, W + 20, HH)
        g = cairo.LinearGradient(0, RAIL_Y + 560, 0, HH)
        g.add_color_stop_rgba(0, *hexc("#5f7c40"))
        g.add_color_stop_rgba(1, *hexc("#86ad5f"))
        c.set_source(g)
        c.fill()
        for i in range(34):                                  # the grain
            y = RAIL_Y + 22 + i * 16 + r.uniform(-5, 5)
            pts = [(x, y + 7 * math.sin(x * 0.006 + i * 0.7) + 22 * math.exp(-((x - 800) / 90) ** 2) * (1 if i > 12 else -1) * math.exp(-((i - 12.5) / 6) ** 2)) for x in range(-20, W + 60, 40)]
            smooth_path(c, pts)
            c.set_source_rgba(*hexc(r.choice(("#8a7050", "#6f583c", "#cdb58e")))[:3], r.uniform(0.25, 0.6))
            c.set_line_width(r.uniform(2, 5))
            c.stroke()
        ellipse(c, 800, RAIL_Y + 22 + 12.5 * 16, 40, 24, 0)  # a knot
        c.set_source_rgba(*hexc("#6a5238", 0.75))
        c.fill()
        for _ in range(26):                                  # lichen
            x, y = r.uniform(0, W), RAIL_Y + r.uniform(6, 300)
            for _ in range(7):
                ellipse(c, x + r.uniform(-24, 24), y + r.uniform(-8, 12), r.uniform(6, 15), r.uniform(4, 9), r.uniform(0, 3))
                c.set_source_rgba(*hexc(r.choice(("#c9cfa2", "#aab98a", "#e0dba8")))[:3], 0.5)
                c.fill()
        return s
    return _cached("rail", build)
