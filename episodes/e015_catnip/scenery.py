"""Backgrounds and plants for e015: a garden at the end of the day, the catnip, the silver vine, fur up close."""
import math

import cairo

from engine import backgrounds as bg
from engine.core import H, TAU, W, clamp, ease, ellipse, hexc, lerp, mix, new_surface, rng, smooth_path

HH = bg.HH
GROUND = 1440            # where Mochi stands (world)
PLANT = (850, 1452)      # foot of the catnip
_cache = {}


def _cached(key, fn):
    if key not in _cache:
        _cache[key] = fn()
    return _cache[key]


def _lin(c, y0, y1, stops):
    g = cairo.LinearGradient(0, y0, 0, y1)
    for o, col in stops:
        g.add_color_stop_rgba(o, *(hexc(col) if isinstance(col, str) else col))
    c.set_source(g)


# ================================================================ the garden
def garden(dusk=0.0):
    """dusk 0: a golden late afternoon; 1: the same garden after sunset, blue and quiet."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(201)
        _lin(c, 0, 1100, [(0, "#f6dfb4"), (0.45, "#f8e9cc"), (1, "#f3e6bd")])
        c.paint()
        g = cairo.RadialGradient(250, 420, 0, 250, 420, 760)
        g.add_color_stop_rgba(0, 1, 0.93, 0.72, 0.95)
        g.add_color_stop_rgba(1, 1, 0.9, 0.7, 0)
        c.set_source(g)
        c.paint()
        for y, a, b, n, sz in ((760, "#cfd7a0", "#b9c98e", 30, (70, 170)), (850, "#a9bf7c", "#93b06c", 30, (60, 130))):
            for _ in range(n):                               # soft trees behind the fence
                x, q = r.uniform(-80, W + 80), r.uniform(*sz)
                c.arc(x, y - q * 0.3 + r.uniform(-40, 30), q, 0, TAU)
                c.set_source_rgba(*mix(hexc(a), hexc(b), r.random())[:3], 0.9)
                c.fill()
        # a weathered wooden fence
        top, foot = 770, 1150
        for yy in (850, 1060):
            c.rectangle(-10, yy, W + 20, 30)
            c.set_source_rgba(*hexc("#a98a68"))
            c.fill()
        x = -24
        while x < W + 40:
            w = r.uniform(74, 88)
            h = top + r.uniform(-10, 12)
            c.move_to(x, foot)
            c.line_to(x, h + 34)
            c.curve_to(x + 4, h + 10, x + w * 0.3, h, x + w / 2, h)
            c.curve_to(x + w * 0.7, h, x + w - 4, h + 10, x + w, h + 34)
            c.line_to(x + w, foot)
            c.close_path()
            base = mix(hexc("#d9bd98"), hexc("#c4a37d"), r.random())
            c.set_source_rgba(*base[:3], 1)
            c.fill_preserve()
            c.set_source_rgba(*hexc("#7d6246")[:3], 0.55)
            c.set_line_width(2.6)
            c.stroke()
            for _ in range(4):                               # wood grain
                gx = x + r.uniform(10, w - 10)
                c.move_to(gx, h + 50)
                c.curve_to(gx + r.uniform(-8, 8), h + 150, gx + r.uniform(-8, 8), h + 260, gx + r.uniform(-4, 4), foot)
                c.set_source_rgba(*hexc("#8d6f50")[:3], 0.22)
                c.set_line_width(r.uniform(1.4, 2.6))
                c.stroke()
            x += w + 9
        # border plants at the foot of the fence
        for _ in range(60):
            x, q = r.uniform(-40, W + 40), r.uniform(34, 78)
            c.arc(x, 1160 - q * 0.35, q, 0, TAU)
            c.set_source_rgba(*mix(hexc("#86a862"), hexc("#6f9450"), r.random())[:3], 0.92)
            c.fill()
        for _ in range(46):
            x, y = r.uniform(0, W), r.uniform(1080, 1170)
            col = r.choice(("#f7c9b8", "#fff3dc", "#e9a7b4", "#f4d27a"))
            for k in range(5):
                a = k * TAU / 5
                c.arc(x + 7 * math.cos(a), y + 7 * math.sin(a), 5.5, 0, TAU)
                c.set_source_rgba(*hexc(col))
                c.fill()
            c.arc(x, y, 3.5, 0, TAU)
            c.set_source_rgba(*hexc("#c98a3a"))
            c.fill()
        # the lawn
        _lin(c, 1150, HH, [(0, "#a9c476"), (0.3, "#93b55f"), (1, "#5f8a3f")])
        c.move_to(0, 1168)
        c.curve_to(300, 1150, 760, 1176, W, 1156)
        c.line_to(W, HH)
        c.line_to(0, HH)
        c.close_path()
        c.fill()
        bg._grass_blades(c, r, 1180, 1420, 900, ("#a7c873", "#7da552"), (14, 42), (2, 4), 0.6)
        g = cairo.RadialGradient(430, 1430, 0, 430, 1430, 620)   # a warm pool of light where she lies
        g.add_color_stop_rgba(0, 1, 0.95, 0.66, 0.34)
        g.add_color_stop_rgba(1, 1, 0.95, 0.66, 0)
        c.set_source(g)
        c.paint()
        bg._grass_blades(c, r, 1480, HH + 30, 700, ("#84ad52", "#5f8d3c"), (30, 95), (3, 6), 0.85)
        if dusk > 0:
            c.set_operator(cairo.OPERATOR_MULTIPLY)
            c.set_source_rgba(*mix((1, 1, 1, 1), hexc("#8fa0cf"), dusk)[:3], 1)
            c.paint()
            c.set_operator(cairo.OPERATOR_OVER)
            g = cairo.RadialGradient(250, 560, 0, 250, 560, 700)
            g.add_color_stop_rgba(0, 1, 0.72, 0.5, 0.34 * dusk)
            g.add_color_stop_rgba(1, 1, 0.7, 0.5, 0)
            c.set_source(g)
            c.paint()
            for _ in range(34):                              # the first stars
                x, y = r.uniform(0, W), r.uniform(190, 640)
                c.arc(x, y, r.uniform(1.2, 2.8), 0, TAU)
                c.set_source_rgba(1, 0.98, 0.9, 0.8 * dusk)
                c.fill()
            c.push_group()                                   # a thin moon
            c.arc(800, 420, 46, 0, TAU)
            c.set_source_rgba(*hexc("#fff3cf")[:3], dusk)
            c.fill()
            c.set_operator(cairo.OPERATOR_DEST_OUT)
            c.arc(821, 407, 45, 0, TAU)
            c.set_source_rgba(0, 0, 0, 1)
            c.fill()
            c.set_operator(cairo.OPERATOR_OVER)
            c.pop_group_to_source()
            c.paint()
        return s
    return _cached(("garden", dusk), build)


def front_grass(c, t, dusk=0.0, y=1500, n=90, seed=5):
    """Blades in front of her, so she lies IN the grass. They sway a little."""
    r = rng(seed)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        x = r.uniform(-10, W + 10)
        b = y + r.uniform(-14, 60)
        h = r.uniform(22, 58)
        lean = r.uniform(-0.4, 0.4) + 0.10 * math.sin(t * 1.5 + x * 0.01)
        col = mix(hexc("#8db95a"), hexc("#5f8d3c"), r.random())
        if dusk:
            col = mix(col, hexc("#3b5560"), 0.55 * dusk)
        c.move_to(x, b)
        c.curve_to(x + lean * h * 0.3, b - h * 0.5, x + lean * h * 0.7, b - h * 0.8, x + lean * h, b - h)
        c.set_source_rgba(*col[:3], 0.95)
        c.set_line_width(r.uniform(3, 6))
        c.stroke()


# ================================================================ catnip: grey-green toothed hearts, white flower spikes
LEAF_A, LEAF_B, LEAF_IN = hexc("#8fae7c"), hexc("#6f9466"), hexc("#37502f")


def leaf_outline(L, wid, teeth=8):
    """Half outline points of a heart-shaped, round-toothed leaf pointing right, stalk at (0, 0)."""
    up = []
    m = teeth * 5
    for i in range(m + 1):
        u = i / m
        base = wid * (math.sin(math.pi * min(1, u * 1.0) ** 0.62) ** 0.85) * (1 - 0.25 * u)
        scal = 1 + 0.085 * (abs(math.sin(math.pi * teeth * u)) - 0.5) * (1 if 0.04 < u < 0.97 else 0)
        up.append((L * (u * 1.06 - 0.06 * math.sin(math.pi * min(1, u * 3.2)) - 0.0), -base * scal))
    return up


def leaf(c, x, y, L, wid, ang, tone=0.5, bite=0.0, alpha=1.0, ink=True, fold=1.0):
    """One catnip leaf. bite 0..1: how much has been chewed off the tip and edge."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    up = leaf_outline(L, wid)
    pts = up + [(a, -b * fold) for a, b in reversed(up)]

    def path():
        c.move_to(*pts[0])
        for p in pts[1:]:
            c.line_to(*p)
        c.close_path()
    c.push_group()
    path()
    col = mix(LEAF_A, LEAF_B, tone)
    g = cairo.LinearGradient(0, -wid, 0, wid)
    g.add_color_stop_rgba(0, *mix(col, (1, 1, 0.9, 1), 0.18)[:3], 1)
    g.add_color_stop_rgba(0.5, *col[:3], 1)
    g.add_color_stop_rgba(1, *mix(col, LEAF_IN, 0.22)[:3], 1)
    c.set_source(g)
    c.fill_preserve()
    if ink:
        c.set_source_rgba(*LEAF_IN[:3], 0.8)
        c.set_line_width(max(1.4, L * 0.017))
        c.stroke()
    else:
        c.new_path()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(0, 0)                                          # veins
    c.line_to(L * 0.93, 0)
    c.set_source_rgba(*mix(col, (1, 1, 0.92, 1), 0.45)[:3], 0.9)
    c.set_line_width(max(1.2, L * 0.016))
    c.stroke()
    for k in range(1, 6):
        u = k / 6.5
        for sg in (-1, 1):
            f = 1 if sg < 0 else fold
            c.move_to(L * u * 0.92, 0)
            c.curve_to(L * (u + 0.07), sg * wid * 0.35 * f, L * (u + 0.11), sg * wid * 0.55 * f, L * (u + 0.13),
                       sg * wid * f * 0.80 * (math.sin(math.pi * min(1, u + 0.13) ** 0.62) ** 0.85))
            c.set_line_width(max(0.9, L * 0.010))
            c.stroke()
    if bite > 0:                                             # round tooth marks along the tip
        c.set_operator(cairo.OPERATOR_DEST_OUT)
        for bx, by, br in ((1.0, 0.10, 0.16), (0.90, -0.34, 0.15), (0.82, 0.48, 0.15), (0.70, -0.62, 0.13), (0.62, 0.72, 0.11), (0.94, 0.3, 0.14)):
            ellipse(c, L * (bx + 0.16 * (1 - bite)), wid * by, L * br * bite, L * br * bite)
            c.set_source_rgba(0, 0, 0, 1)
            c.fill()
        c.set_operator(cairo.OPERATOR_OVER)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


#        foot dx, height, lean, seed, behind her?
STEMS = [(-58, 520, -0.20, 1, True), (-20, 640, -0.07, 2, True), (26, 690, 0.04, 3, True), (64, 600, 0.15, 4, True), (96, 470, 0.30, 5, True),
         (-84, 380, -0.36, 6, True), (44, 430, 0.10, 8, False), (84, 330, 0.34, 9, False)]


def _stem(c, t, x, y, h, lean, seed, push, dusk):
    """push = (px, py, dx, dy, reach): something at (px, py) shoves nearby parts of the plant by (dx, dy)."""
    r = rng(seed * 13)
    pts = []
    for i in range(15):
        u = i / 14
        q = h * u
        sway = math.sin(t * 1.1 + seed) * 12 * u * u
        bend = lean * (0.55 + 0.75 * u)
        px, py = x + q * math.sin(bend) + sway, y - q * math.cos(bend * 0.8)
        if push:
            for (ax, ay, dx, dy, R) in push:
                k = math.exp(-(((px - ax) / R) ** 2 + ((py - ay) / R) ** 2)) * min(1.0, u * 2.2)
                px, py = px + dx * k, py + dy * k
        pts.append((px, py))
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for w, col in ((11, LEAF_IN), (7.5, mix(hexc("#a9bd8c"), hexc("#7f9c68"), r.random()))):
        smooth_path(c, pts)
        c.set_source_rgba(*col[:3], 0.95)
        c.set_line_width(w)
        c.stroke()
    n = max(4, int(h / 92))
    for k in range(n):                                       # leaves in opposite pairs, smaller towards the top
        u = 0.12 + 0.66 * k / max(1, n - 1)
        i = min(13, int(u * 14))
        f = u * 14 - i
        px, py = lerp(pts[i][0], pts[i + 1][0], f), lerp(pts[i][1], pts[i + 1][1], f)
        ta = math.atan2(pts[i + 1][1] - pts[i][1], pts[i + 1][0] - pts[i][0])
        L = lerp(112, 58, u) * r.uniform(0.9, 1.1)
        wide = 1.0 if k % 2 == 0 else 0.62
        for sg in (-1, 1):
            a = ta + sg * (1.16 + r.uniform(-0.15, 0.15)) + 0.06 * math.sin(t * 1.7 + k + seed) + sg * 0.22
            leaf(c, px, py, L * wide, L * 0.40, a, r.uniform(0.1, 0.95))
    tip = pts[-1]
    for k in range(6):                                       # the flower spike: whorls of tiny white flowers
        u = 0.80 + 0.2 * k / 5
        i = min(13, int(u * 14))
        f = min(1.0, u * 14 - i)
        px, py = lerp(pts[i][0], pts[i + 1][0], f), lerp(pts[i][1], pts[i + 1][1], f)
        q = lerp(21, 9, k / 5)
        ellipse(c, px, py, q, q * 0.72)
        c.set_source_rgba(*hexc("#93a77f")[:3], 1)
        c.fill_preserve()
        c.set_source_rgba(*LEAF_IN[:3], 0.5)
        c.set_line_width(1.6)
        c.stroke()
        for j in range(5):
            a = r.uniform(0, TAU)
            fx, fy = px + math.cos(a) * q * 0.85, py + math.sin(a) * q * 0.6
            ellipse(c, fx, fy, 5.6, 4.4, a)
            c.set_source_rgba(*hexc("#fdf8f1"))
            c.fill()
            c.arc(fx, fy, 1.4, 0, TAU)
            c.set_source_rgba(*hexc("#b58bc0"))
            c.fill()
    return tip


def catnip(c, t, part="all", push=None, at=PLANT, s=1.0, dusk=0.0):
    c.save()
    c.translate(*at)
    c.scale(s, s)
    c.translate(-at[0], -at[1])
    if part in ("all", "back"):
        g = cairo.RadialGradient(at[0], at[1], 0, at[0], at[1], 190)
        g.add_color_stop_rgba(0, 0.1, 0.2, 0.05, 0.35)
        g.add_color_stop_rgba(1, 0.1, 0.2, 0.05, 0)
        c.save()
        c.translate(0, at[1] * 0.82)
        c.scale(1, 0.18)
        c.set_source(g)
        c.paint()
        c.restore()
    for dx, h, lean, seed, behind in STEMS:
        if part == "all" or (part == "back") == behind:
            _stem(c, t, at[0] + dx, at[1], h, lean, seed, push, dusk)
    c.restore()


def cheek_leaves(c, t, x, y, drag, k=1.0):
    """Leaves that swing in from the plant, lie along her cheek with their broad sides, and are dragged along by it.
    (x, y) = where the cheek touches; drag -1..1 = up..down."""
    if k <= 0:
        return
    for i, (dx, dy, L, a, tone) in enumerate(((126, 64, 112, 0.50, 0.35), (98, 118, 116, 0.62, 0.75), (44, 150, 104, 0.30, 0.2))):
        sw = 0.05 * math.sin(t * 2.1 + i)
        away = 1 - k
        bx, by = x + dx + (150 + 20 * i) * away, y + dy + 30 * drag + 10 * away
        leaf(c, bx, by, L, L * 0.40, -math.pi / 2 - a + 0.9 * away - 0.50 * drag + sw, tone)


def mouth_leaf(c, mouth, out, ang, L=118, wid=25, s=1.0):
    """A leaf held in her mouth: `out` (world units) of it still sticks out, towards `ang`; the rest is already eaten."""
    if out <= 2:
        return
    c.save()
    c.translate(*mouth)
    c.rotate(ang)
    c.move_to(0, 0)                                          # only what is in front of her lips: the edge curves round them
    for px, py in ((0, -8), (5, -15), (16, -24), (40, -60), (600, -200), (600, 200), (40, 60), (16, 24), (5, 15), (0, 8)):
        c.line_to(px * s, py * s)
    c.close_path()
    c.clip()
    c.scale(s, s)
    c.move_to(out / s - 4, 0)                                # its stalk
    c.curve_to(out / s + 8, 0, out / s + 14, 3, out / s + 22, 8)
    c.set_source_rgba(*LEAF_IN[:3], 0.9)
    c.set_line_width(5)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.stroke()
    leaf(c, out / s, 0, L, wid, math.pi, 0.15)
    c.restore()


def loose_leaves(c, t, pts, k=1.0):
    """Torn leaves on the grass. pts = [(x, y, length, angle, when 0..1), ...]"""
    for i, (x, y, L, a, w) in enumerate(pts):
        q = clamp((k - w) / 0.12)
        if q > 0:
            leaf(c, x, y - 60 * (1 - ease(q)), L, L * 0.40, a + 1.4 * (1 - q), 0.3 + 0.12 * (i % 4), bite=0.55 if i % 3 == 0 else 0.0,
                 alpha=min(1.0, q * 2), fold=0.8)


def scent(c, t, x, y, n=5, h=240, spread=90, a=0.5, seed=1, col=(0.97, 0.99, 0.80), w=5.0):
    """Thin wavy ribbons of smell drifting up from (x, y)."""
    if a <= 0:
        return
    r = rng(seed)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        ox, ph, sp = r.uniform(-spread, spread), r.uniform(0, 6), r.uniform(0.22, 0.34)
        u0 = (t * sp + r.random()) % 1.0
        pts = []
        for j in range(14):
            u = u0 + 0.30 * j / 13
            pts.append((x + ox * (0.5 + 0.7 * u) + 15 * math.sin(u * 13 + ph), y - h * u))
        al = a * math.sin(math.pi * clamp(u0 + 0.05)) ** 0.8
        for j in range(13):
            q = math.sin(math.pi * (j + 0.5) / 13)
            c.move_to(*pts[j])
            c.line_to(*pts[j + 1])
            c.set_source_rgba(*col, al * q)
            c.set_line_width(w * (0.5 + 0.6 * q))
            c.stroke()


# ================================================================ silver vine (another plant: climbing, oval pointed leaves, some with silver-white tips)
def silver_vine(c, t, x, y, s=1.0, push=None, seed=3):
    """A cut branch hanging from (x, y) to the lower left; leaves as in photos of Actinidia polygama."""
    r = rng(seed)
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    pts = []
    for i in range(12):
        u = i / 11
        px, py = -330 * u - 30 * math.sin(u * 3), 40 + 250 * u * u + 8 * math.sin(t * 1.2 + u * 3) * u
        if push:
            k = math.exp(-((u - push[0]) / 0.3) ** 2)
            px, py = px + push[1] * k, py + push[2] * k
        pts.append((px, py))
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for w, col in ((12, "#5a3a26"), (8, "#a8714c")):
        smooth_path(c, pts)
        c.set_source_rgba(*hexc(col))
        c.set_line_width(w)
        c.stroke()
    for k in range(9):
        i = 1 + k
        px, py = pts[i]
        a = 0.95 + (0.75 if k % 2 else -0.75) + r.uniform(-0.2, 0.2) + 0.05 * math.sin(t * 1.5 + k)
        L, wd = r.uniform(108, 140), r.uniform(44, 54)
        white = k in (2, 5, 6, 8)
        c.save()
        c.translate(px, py)
        c.rotate(a + math.pi / 2 * 0.35)
        c.move_to(0, 0)
        c.line_to(18, 0)
        c.set_source_rgba(*hexc("#b4654c"))
        c.set_line_width(4)
        c.stroke()
        c.translate(16, 0)

        def path():
            c.move_to(0, 0)
            c.curve_to(L * 0.10, -wd * 1.05, L * 0.55, -wd * 1.05, L, 0)
            c.curve_to(L * 0.55, wd * 1.05, L * 0.10, wd * 1.05, 0, 0)
            c.close_path()
        path()
        g = cairo.LinearGradient(0, 0, L, 0)
        col = mix(hexc("#5f9158"), hexc("#477a48"), r.random())
        g.add_color_stop_rgba(0, *col[:3], 1)
        if white:
            g.add_color_stop_rgba(0.42, *col[:3], 1)
            g.add_color_stop_rgba(0.58, *hexc("#eef1e6"))
            g.add_color_stop_rgba(1, *hexc("#fbfbf4"))
        else:
            g.add_color_stop_rgba(1, *mix(col, (1, 1, 1, 1), 0.12)[:3], 1)
        c.set_source(g)
        c.fill_preserve()
        c.set_source_rgba(*hexc("#27431f")[:3], 0.85)
        c.set_line_width(2.4)
        c.stroke()
        c.move_to(0, 0)
        c.line_to(L * 0.94, 0)
        for j in range(1, 5):
            for sg in (-1, 1):
                c.move_to(L * j / 5.6, 0)
                c.curve_to(L * (j / 5.6 + 0.10), sg * wd * 0.3, L * (j / 5.6 + 0.16), sg * wd * 0.5, L * (j / 5.6 + 0.2), sg * wd * 0.62 * (1 - j / 8))
        c.set_source_rgba(0.85, 0.93, 0.75, 0.6)
        c.set_line_width(1.8)
        c.stroke()
        c.restore()
    c.restore()


# ================================================================ fur, close up (a mosquito's view)
def flank(seed=220):
    """Mochi's side filling the bottom of the frame, soft garden behind: thousands of fine hairs (about 60 px per mm)."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _lin(c, 0, 1300, [(0, "#f2e2b4"), (0.5, "#dfe0ab"), (1, "#b7cb88")])
        c.paint()
        for _ in range(46):                                  # out-of-focus garden
            x, y, q = r.uniform(0, W), r.uniform(150, 1250), r.uniform(30, 120)
            g = cairo.RadialGradient(x, y, 0, x, y, q)
            col = hexc(r.choice(("#fff6d8", "#cfe0a0", "#f6d9b8", "#a9c884")))
            g.add_color_stop_rgba(0, *col[:3], 0.5)
            g.add_color_stop_rgba(0.85, *col[:3], 0.35)
            g.add_color_stop_rgba(1, *col[:3], 0)
            c.set_source(g)
            c.arc(x, y, q, 0, TAU)
            c.fill()
        c.set_line_cap(cairo.LINE_CAP_ROUND)

        def skin(x):
            return 1330 - 70 * math.sin(math.pi * (x + 150) / 1400)
        c.move_to(0, skin(0))
        for x in range(0, W + 20, 20):
            c.line_to(x, skin(x))
        c.line_to(W, HH)
        c.line_to(0, HH)
        c.close_path()
        _lin(c, 1250, HH, [(0, "#f3dfc2"), (1, "#d9b48a")])
        c.fill()
        for row in range(26):                                # rows of hairs, back to front
            base = 1290 + row * 36
            for _ in range(120):
                x = r.uniform(-60, W + 60)
                y = base + skin(x) - 1290 + r.uniform(-16, 16)
                L = r.uniform(90, 190)
                lean = -0.75 + r.uniform(-0.25, 0.25)
                cream = r.random() < 0.72 + 0.25 * math.sin(x / 170.0)
                col = mix(hexc("#fffaf0"), hexc("#e3c9a6"), r.random()) if cream else mix(hexc("#e2a868"), hexc("#bf7f42"), r.random())
                c.move_to(x, y)
                c.curve_to(x + lean * L * 0.2, y - L * 0.4, x + lean * L * 0.6, y - L * 0.7, x + lean * L, y - L * 0.86)
                c.set_source_rgba(*col[:3], 0.85)
                c.set_line_width(r.uniform(2.4, 5))
                c.stroke()
        return s
    return _cached(("flank", seed), build)


def fur_lens(c, t, x, y, r_, k):
    """Inside the lens: single hairs, a crushed bit of leaf, and its oil running along them. k 0..1 = how far the oil has got."""
    c.set_source_rgba(*hexc("#f2dfc6"))
    c.paint()
    r = rng(41)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    hairs = []
    for i in range(26):
        ox = x - r_ * 1.5 + i * r_ * 0.125
        bend = r.uniform(-20, 20)
        col = mix(hexc("#fffaf0"), hexc("#dfa365"), clamp(r.uniform(-1.0, 0.7)))
        P = [(ox, y + r_ * 1.1), (ox + r_ * 0.28, y + r_ * 0.3), (ox + r_ * 0.52 + bend, y - r_ * 0.4), (ox + r_ * 0.9 + bend, y - r_ * 1.15)]
        hairs.append(P)
        for w, cc in ((15, hexc("#b08a62")), (11, col)):
            c.move_to(*P[0])
            c.curve_to(*P[1], *P[2], *P[3])
            c.set_source_rgba(*cc[:3], 0.9)
            c.set_line_width(w)
            c.stroke()
    leaf(c, x - r_ * 0.95, y + r_ * 0.52, r_ * 0.95, r_ * 0.40, -0.35 + 0.03 * math.sin(t * 5), 0.6, bite=0.8)

    def on(P, u):
        v = 1 - u
        return tuple(v ** 3 * P[0][j] + 3 * v * v * u * P[1][j] + 3 * v * u * u * P[2][j] + u ** 3 * P[3][j] for j in (0, 1))
    for i in range(46):                                      # droplets of oil, spreading from the leaf over the hairs
        P = hairs[r.randrange(4, 22)]
        u0, u1, w = 0.36, r.uniform(0.22, 0.9), r.uniform(0, 0.55)
        q = ease(clamp((k - w) / 0.4))
        if q <= 0:
            continue
        px, py = on(P, lerp(u0, u1, q))
        rad = r.uniform(6, 13) * (0.5 + 0.5 * q)
        g = cairo.RadialGradient(px - rad * 0.3, py - rad * 0.4, 0, px, py, rad)
        g.add_color_stop_rgba(0, 1, 1, 0.80, 1)
        g.add_color_stop_rgba(0.5, 0.91, 0.86, 0.34, 0.95)
        g.add_color_stop_rgba(1, 0.66, 0.66, 0.16, 0.9)
        c.set_source(g)
        ellipse(c, px, py, rad, rad * 1.25, 0.3)
        c.fill()


def scent_dots(c, t, x, y, n, a=1.0, spread=190, h=330, seed=4, t0=None, first=None):
    """n equal puffs of scent floating above a leaf: countable, so one leaf can be compared with another.
    first: when the first puff comes (the others start at t0)."""
    r = rng(seed)
    for i in range(n):
        u = (i + 0.5) / n
        ang = -math.pi / 2 + (r.uniform(-1, 1)) * 1.05
        d = lerp(0.30, 1.0, math.sqrt(u)) * h
        k = 1.0 if t0 is None else ease(clamp((t - (first if i == 0 and first is not None else t0 + 0.05 * i)) / 0.45))
        if k <= 0:
            continue
        ox, oy = math.cos(ang) * d * spread / 190, math.sin(ang) * d
        if n > 1:                                            # loose rows of four, so every puff can be seen
            ox, oy = ((i % 4) - 1.5) * spread * 0.95 + r.uniform(-22, 22), -h * (0.22 + 0.80 * (i // 4) / (n / 4 - 1)) + r.uniform(-18, 18)
            ox *= 0.62 + 0.38 * -oy / h
            if i == 0 and first is not None:                 # alone at first, right over its leaf
                g = ease(clamp((t - t0) / 0.5))
                ox, oy = ox * g, lerp(-130, oy, g)
        px = x + ox * k + 12 * math.sin(t * 1.7 + i * 1.7)
        py = y + oy * k + 14 * math.sin(t * 1.4 + i)
        rad = 19 * (0.5 + 0.5 * k)
        g = cairo.RadialGradient(px - 5, py - 6, 0, px, py, rad)
        g.add_color_stop_rgba(0, 1, 1, 0.86, a * k)
        g.add_color_stop_rgba(0.6, 0.86, 0.90, 0.52, 0.95 * a * k)
        g.add_color_stop_rgba(1, 0.55, 0.68, 0.30, 0.85 * a * k)
        c.set_source(g)
        c.arc(px, py, rad, 0, TAU)
        c.fill()
