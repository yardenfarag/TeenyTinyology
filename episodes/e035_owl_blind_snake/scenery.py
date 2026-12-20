"""Painted places for episode 035 (cached bitmaps, 1080 x HH). All original, drawn in code.

Night palette: cool plum and dusk blue behind warm brown owls and a pink snake.
nest()          inside the hollow tree at night; FLOOR = where they stand; DOOR = the hole to the moonlit sky (top right)
nest_front(c)   litter lying in front of their feet;  moonlight(c, t) soft light from the hole, with dust
oak()           the oak from outside at dusk: HOLE in the trunk, BRANCH = top of the branch Chestnut lands on
ground()        grassland at night, the soil cut open: SURF = surface line, ROOM = the termites' chamber, TUNNEL = his way up
mess()          the litter on the nest floor cut open, close up: TOPL = its surface (the chicks sit on it)
"""
import math

import cairo

from characters.papaya import _fill, _lin, _path, _rad, _spline, _stroke
from engine.backgrounds import HH, _cached, _grad, _grass_blades
from engine.core import TAU, W, clamp, ellipse, hexc, lerp, mix, new_surface, rng, smooth_path

FLOOR = 1400
DOOR = (800, 560, 118, 132)
HOLE = (850, 700, 128, 142)
BRANCH = 1250
SURF = 930
ROOM = (720, 1330, 170, 92)
TUNNEL = [(612, 1350), (520, 1390), (430, 1370), (372, 1290), (400, 1200), (470, 1130), (492, 1050), (470, 985), (484, 928)]
TOPL = 950

CHIPS = ("#c9a46f", "#a37d50", "#7d5c3b", "#e0c18e", "#8f7450", "#5f4630")


def _blob(c, x, y, r, col, a, sq=1.0):
    c.save()
    c.translate(x, y)
    c.scale(1, sq)
    c.set_source(_rad(0, 0, 0, r, [(0, col, a), (0.6, col, a * 0.55), (1, col, 0)]))
    c.arc(0, 0, r, 0, TAU)
    c.fill()
    c.restore()


def _stars(c, r, x0, y0, x1, y1, n):
    for _ in range(n):
        c.arc(r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(1.0, 3.0), 0, TAU)
        c.set_source_rgba(1, 0.98, 0.88, r.uniform(0.35, 0.95))
        c.fill()


def _moon(c, x, y, r):
    _blob(c, x, y, r * 4.4, hexc("#a9bdf0"), 0.30)
    _blob(c, x, y, r * 2.0, hexc("#f4ecd6"), 0.30)
    c.arc(x, y, r, 0, TAU)
    c.set_source(_rad(x - r * 0.3, y - r * 0.3, 2, r * 1.2, [(0, hexc("#fffbe9"), 1), (1, hexc("#f0dfae"), 1)]))
    c.fill()
    for dx, dy, q in ((-0.3, -0.1, 0.20), (0.25, 0.30, 0.15), (0.28, -0.35, 0.12)):
        c.arc(x + r * dx, y + r * dy, r * q, 0, TAU)
        c.set_source_rgba(*hexc("#d9c48e")[:3], 0.5)
        c.fill()


def chip(c, x, y, L, h, a, col, ink=0.7, lw=1.6):
    """One flake of rotten wood."""
    c.save()
    c.translate(x, y)
    c.rotate(a)
    c.move_to(-L, 0)
    c.line_to(-L * 0.6, -h)
    c.line_to(L * 0.8, -h * 0.8)
    c.line_to(L, h * 0.3)
    c.line_to(-L * 0.5, h * 0.7)
    c.close_path()
    c.set_source_rgba(*col[:3], 1)
    c.fill_preserve()
    c.set_source_rgba(0.16, 0.10, 0.08, ink)
    c.set_line_width(lw)
    c.stroke()
    if L > 24:
        _stroke(c, [(-L * 0.6, -h * 0.2), (L * 0.6, -h * 0.15)], lw, (0.16, 0.10, 0.08), 0.3)
    c.restore()


def plume(c, x, y, L, a, col, ink=0.7):
    """A shed feather."""
    c.save()
    c.translate(x, y)
    c.rotate(a)
    q = _spline([(-L, 0), (-L * 0.5, -L * 0.17), (L * 0.4, -L * 0.20), (L, 0), (L * 0.4, L * 0.17), (-L * 0.5, L * 0.15)], 5, closed=True)
    _stroke(c, q, max(2, L * 0.05), (0.16, 0.10, 0.08), ink, close=True)
    _fill(c, q, hexc(col))
    for k in range(5):
        u = lerp(-0.5, 0.7, k / 4)
        _stroke(c, [(u * L - L * 0.06, -L * 0.15), (u * L, 0), (u * L - L * 0.06, L * 0.13)], L * 0.06, hexc("#5f4431"), 0.55)
    _stroke(c, [(-L * 1.25, 0), (L * 0.9, 0)], max(1.2, L * 0.03), (0.2, 0.12, 0.08), 0.8)
    c.restore()


# ================================================================ the hollow
def nest(seed=3501):
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, HH, [(0, "#3d3a55"), (0.30, "#5f5a78"), (0.60, "#8a7f93"), (1, "#4e4356")])
        c.paint()
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for i in range(300):                                  # old wood, worn smooth, curving like the wall of a jar
            x0 = r.uniform(-60, W + 60)
            f = (x0 - 540) / 600
            pts = [(540 + (x0 - 540) * (1 + 0.12 * math.sin(math.pi * j / 8)) + 9 * math.sin(j * 1.1 + i), -40 + j * 190) for j in range(9)]
            smooth_path(c, pts)
            c.set_source_rgba(*hexc(("#a79bb0", "#453e58", "#c3b4bb")[i % 3])[:3], r.uniform(0.05, 0.17) * (1.2 - 0.5 * abs(f)))
            c.set_line_width(r.uniform(2, 10))
            c.stroke()
        for i in range(15):
            ellipse(c, r.uniform(30, W - 30), r.uniform(240, 1250), r.uniform(4, 9), r.uniform(8, 20), r.uniform(-0.2, 0.2))
            c.set_source_rgba(*hexc("#332c42")[:3], 0.40)
            c.fill()
        x, y, rx, ry = DOOR
        _blob(c, x, y, 420, hexc("#c9d4f0"), 0.40, 1.05)
        _blob(c, 540, 1080, 560, hexc("#ead3bd"), 0.30, 0.9)      # a warm middle, so the brown owl stands out softly
        ellipse(c, x, y, rx + 17, ry + 17, 0.05)
        c.set_source_rgba(*hexc("#75697f"))
        c.fill()
        ellipse(c, x, y, rx, ry, 0.05)
        c.save()
        c.clip()
        _grad(c, y - ry, y + ry, [(0, "#22305a"), (0.7, "#4a6396"), (1, "#7f93b5")])
        c.paint()
        _stars(c, r, x - rx, y - ry, x + rx, y + ry, 26)
        _moon(c, x + 34, y - 36, 33)
        for i in range(9):                                    # leaves outside
            ellipse(c, x - rx + r.uniform(-6, 70), y + ry * r.uniform(0.2, 1.0), r.uniform(20, 40), r.uniform(12, 20), r.uniform(-1, 1))
            c.set_source_rgba(*hexc("#23304a"))
            c.fill()
        c.restore()
        ellipse(c, x, y, rx, ry, 0.05)
        c.set_source_rgba(*hexc("#2b2338"))
        c.set_line_width(7)
        c.stroke()
        pts = [(-30, FLOOR - 56), (140, FLOOR - 36), (330, FLOOR - 25), (560, FLOOR - 21), (780, FLOOR - 27), (960, FLOOR - 44), (1110, FLOOR - 66)]
        smooth_path(c, pts)
        c.line_to(1110, HH)
        c.line_to(-30, HH)
        c.close_path()
        _grad(c, FLOOR - 60, HH, [(0, "#bda189"), (0.14, "#96796a"), (0.45, "#6a5153"), (1, "#3a2d3c")])
        c.fill()
        for _ in range(1000):                                 # rotten wood and crumbs
            x, y = r.uniform(-10, W + 10), FLOOR - 24 + abs(r.gauss(0, 1)) * 270
            k = lerp(0.6, 1.7, clamp((y - FLOOR) / 400))
            d = clamp((y - FLOOR) / 620)
            chip(c, x, y, r.uniform(5, 16) * k, r.uniform(2, 5) * k, r.uniform(-0.8, 0.8), mix(hexc(r.choice(CHIPS)), hexc("#3c2f42"), 0.15 + 0.5 * d), 0.45, 1.3)
        for _ in range(9):
            plume(c, r.uniform(60, W - 60), r.uniform(FLOOR + 30, FLOOR + 320), r.uniform(26, 42), r.uniform(-0.6, 0.6), r.choice(("#cdb294", "#a98263", "#e4d6c4")))
        for x0 in (0, W):                                     # dark walls left and right
            c.set_source(_lin((x0, 0), (560 if x0 else 400, 0), [(0, (0.10, 0.07, 0.16), 0.55), (1, (0.10, 0.07, 0.16), 0)]))
            c.paint()
        return s
    return _cached(("e035_nest", seed), build)


def moonlight(c, t, a=1.0):
    x, y, rx, ry = DOOR
    c.save()
    c.new_path()
    c.rectangle(-200, -200, W + 400, HH + 400)
    c.new_sub_path()
    ellipse(c, x, y, rx + 3, ry + 3, 0.05)
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    c.clip()
    c.set_fill_rule(cairo.FILL_RULE_WINDING)
    c.move_to(x - rx * 0.6, y - ry * 0.8)
    c.line_to(x + rx * 0.5, y + ry * 0.9)
    c.line_to(820, 1430)
    c.line_to(190, 1430)
    c.close_path()
    c.set_source(_lin((x, y), (440, 1380), [(0, (0.80, 0.87, 1.0), 0.30 * a), (1, (0.80, 0.87, 1.0), 0.03 * a)]))
    c.fill()
    c.restore()
    r = rng(61)
    for i in range(40):
        u, v, ph = r.random(), r.random(), r.uniform(0, TAU)
        px = lerp(860, lerp(200, 780, v), u) + 14 * math.sin(t * 0.5 + ph)
        py = lerp(560, 1390, u) + 12 * math.sin(t * 0.37 + ph * 2)
        c.arc(px, py, r.uniform(1.4, 3.2), 0, TAU)
        c.set_source_rgba(0.92, 0.95, 1.0, a * r.uniform(0.2, 0.6) * (0.6 + 0.4 * math.sin(t * 1.3 + ph)))
        c.fill()


def nest_front(c, x=540, y=FLOOR + 12, w=470, n=80, seed=5, k=1.0):
    """Litter lying in front of their feet, so they sit IN the nest."""
    r = rng(seed)
    for _ in range(n):
        u = r.uniform(-1, 1)
        chip(c, x + w * u, y + r.uniform(-5, 18) * k - 9 * abs(u) ** 3 * k, r.uniform(8, 20) * k, r.uniform(3, 7) * k, r.uniform(-0.8, 0.8), hexc(r.choice(CHIPS)), 0.7, 1.6 * k)


# ================================================================ the oak from outside
def _oak_leaf(c, x, y, L, a, col):
    """An oak leaf with round lobes."""
    c.save()
    c.translate(x, y)
    c.rotate(a)

    def half(i):
        u = i / 10
        return L * u, L * 0.30 * math.sin(math.pi * u ** 0.8) * (1.0 if i % 2 else 0.55)
    up = [half(i) for i in range(1, 10)]
    pts = [(0, 0)] + [(x_, -w) for x_, w in up] + [(L, 0)] + [(x_, w) for x_, w in up[::-1]]
    _fill(c, _spline(pts, 3, closed=True), col)
    _stroke(c, [(-L * 0.15, 0), (L * 0.9, 0)], max(1, L * 0.03), (0.05, 0.08, 0.12), 0.35)
    c.restore()


def oak(seed=3502):
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, 1500, [(0, "#1f2a52"), (0.40, "#44558c"), (0.72, "#8f87ad"), (0.92, "#e0ab9b"), (1, "#eec3a0")])
        c.paint()
        _stars(c, r, 0, 180, W, 900, 110)
        _moon(c, 190, 470, 62)
        for y0, amp, col, sd in ((1440, 40, "#6d6a8e", 1.0), (1500, 34, "#4d5277", 2.3)):      # far woods
            pts = [(-20, HH), (-20, y0)]
            for x in range(0, 1120, 18):
                pts.append((x, y0 - amp * math.sin(x * 0.005 + sd) - 16 * abs(math.sin(x * 0.05 + sd)) - r.uniform(0, 10)))
            _path(c, pts + [(1100, HH)])
            c.set_source_rgba(*hexc(col))
            c.fill()
        _grad(c, 1560, HH, [(0, "#3d4a5e"), (1, "#1f2a38")])
        c.rectangle(0, 1580, W, HH)
        c.fill()
        _grass_blades(c, r, 1590, HH + 40, 520, ("#3f5560", "#2c3f4c", "#55707a"), (40, 150), (3, 8))
        # trunk on the right, running out of the frame, with one long branch to the left
        trunk = _spline([(664, -40), (672, 300), (660, 700), (668, 1060), (640, 1400), (575, 1620), (500, 1800), (470, HH + 60)], 8) + [(1200, HH + 60), (1200, -40)]
        branch = (_spline([(760, BRANCH - 70), (640, BRANCH - 8), (420, BRANCH + 2), (180, BRANCH - 10), (-40, BRANCH - 34)], 8)
                  + _spline([(-40, BRANCH + 16), (180, BRANCH + 48), (420, BRANCH + 74), (640, BRANCH + 110), (760, BRANCH + 220)], 8))
        for q in (trunk, branch):
            _stroke(c, q, 11, hexc("#241c2c"), 1, close=True)
        for q in (trunk, branch):
            _path(c, q)
            c.set_source(_lin((640, 0), (1080, 0), [(0, hexc("#8b7c86"), 1), (0.35, hexc("#6e606d"), 1), (1, hexc("#453a4b"), 1)]))
            c.fill()
        c.save()
        _path(c, trunk)
        c.clip()
        for i in range(520):                                  # deep ridged bark
            x, y, L = r.uniform(600, 1100), r.uniform(-60, 1700), r.uniform(50, 220)
            wob = r.uniform(0, TAU)
            smooth_path(c, [(x + 8 * math.sin(wob + k * 1.4) - max(0, (y + L * k / 5 - 1350)) * 0.3 * (1100 - x) / 500, y + L * k / 5) for k in range(6)])
            c.set_source_rgba(*hexc(("#4b3f50", "#a999a0", "#5f5160", "#bba9a8", "#362c3c")[i % 5])[:3], r.uniform(0.25, 0.6))
            c.set_line_width(r.uniform(3, 10))
            c.stroke()
        c.restore()
        c.save()
        _path(c, branch)
        c.clip()
        for i in range(130):                                  # bark along the branch
            x, v, L = r.uniform(-40, 640), r.random(), r.uniform(40, 140)
            y = BRANCH + lerp(-8, 84, v) + 12 * math.sin(x * 0.01)
            smooth_path(c, [(x + L * k / 4, y + 4 * math.sin(k * 1.7 + i) + 0.02 * L * k) for k in range(5)])
            c.set_source_rgba(*hexc(("#4b3f50", "#b3a1a3", "#5f5160")[i % 3])[:3], r.uniform(0.3, 0.6))
            c.set_line_width(r.uniform(2, 7))
            c.stroke()
        c.restore()
        _grass_blades(c, r, 1660, HH + 40, 420, ("#3f5560", "#2c3f4c", "#55707a"), (60, 170), (4, 9))      # grass in front of the trunk's foot
        x, y, rx, ry = HOLE
        ellipse(c, x, y, rx + 26, ry + 26, 0.04)              # the healed rim of the hole
        c.set_source(_lin((x - rx, y), (x + rx, y), [(0, hexc("#b5a3a0"), 1), (1, hexc("#7a6a76"), 1)]))
        c.fill_preserve()
        c.set_source_rgba(*hexc("#241c2c"))
        c.set_line_width(6)
        c.stroke()
        for k in range(26):
            a = TAU * k / 26
            _stroke(c, [(x + (rx + 4) * math.cos(a), y + (ry + 4) * math.sin(a)), (x + (rx + 20) * math.cos(a + 0.1), y + (ry + 20) * math.sin(a + 0.1))], 3, hexc("#4b3f50"), 0.45)
        ellipse(c, x, y, rx, ry, 0.04)
        c.set_source(_rad(x, y + 30, 10, rx * 1.4, [(0, hexc("#3a2d3c"), 1), (1, hexc("#1b1522"), 1)]))
        c.fill_preserve()
        c.set_source_rgba(*hexc("#1b1522"))
        c.set_line_width(5)
        c.stroke()
        for i in range(95):                                   # leaves hanging in from the top
            _oak_leaf(c, r.uniform(-30, 1110), r.gauss(150, 70) + 90 * math.sin(r.random() * 3), r.uniform(54, 96), r.uniform(0.3, 2.8), hexc(r.choice(("#2d4a50", "#3b5f5c", "#24393f", "#4c7468"))))
        return s
    return _cached(("e035_oak", seed), build)


def leaves(c, t, seed=12):
    """A few near twigs under the branch, moving in the night wind."""
    r = rng(seed)
    for i in range(16):
        x, y = r.uniform(-20, 520), BRANCH + r.uniform(40, 80)
        _oak_leaf(c, x, y, r.uniform(48, 76), 1.4 + r.uniform(-0.5, 0.5) + 0.10 * math.sin(t * 1.4 + i), hexc(("#3b5f5c", "#4c7468", "#2d4a50")[i % 3]))


# ================================================================ the ground, cut open
def ground(seed=3503):
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, SURF, [(0, "#1c2750"), (0.55, "#3d5187"), (1, "#8290b4")])
        c.paint()
        _stars(c, r, 0, 180, W, 640, 90)
        _moon(c, 800, 400, 56)
        for y0, col, sd in ((790, "#5b6d95", 0.5), (850, "#435578", 2.0)):
            pts = [(-20, SURF + 40), (-20, y0)] + [(x, y0 - 20 * math.sin(x * 0.006 + sd) - 12 * abs(math.sin(x * 0.04 + sd))) for x in range(0, 1120, 14)] + [(1100, SURF + 40)]
            _path(c, pts)
            c.set_source_rgba(*hexc(col))
            c.fill()
        # the foot of the nest tree, left
        tr = _spline([(150, -40), (158, 300), (150, 620), (176, 800), (262, SURF + 6)], 8) + [(262, SURF + 60), (-60, SURF + 60), (-60, -40)]
        _stroke(c, tr, 10, hexc("#1d1826"), 1, close=True)
        _path(c, tr)
        c.set_source(_lin((0, 0), (220, 0), [(0, hexc("#453a4b"), 1), (1, hexc("#85757f"), 1)]))
        c.fill()
        c.save()
        _path(c, tr)
        c.clip()
        for i in range(170):
            x, y, L = r.uniform(-40, 240), r.uniform(-60, SURF), r.uniform(50, 180)
            smooth_path(c, [(x + 7 * math.sin(i + k * 1.4) + max(0, y + L * k / 5 - 640) * 0.35 * (x + 40) / 260, y + L * k / 5) for k in range(6)])
            c.set_source_rgba(*hexc(("#4b3f50", "#a999a0", "#362c3c", "#b5a3a0")[i % 4])[:3], r.uniform(0.25, 0.6))
            c.set_line_width(r.uniform(3, 9))
            c.stroke()
        c.restore()
        _grass_blades(c, r, SURF - 10, SURF + 24, 420, ("#4d6a70", "#385058", "#6d8a88"), (26, 92), (3, 6))
        pts = [(-20, SURF)] + [(x, SURF + 5 * math.sin(x * 0.013) + 3 * math.sin(x * 0.05)) for x in range(0, 1100, 30)] + [(1100, HH), (-20, HH)]
        _path(c, pts)
        _grad(c, SURF, HH, [(0, "#5a4038"), (0.10, "#7a5747"), (0.45, "#8f6951"), (1, "#5c4340")])
        c.fill()
        for _ in range(1500):                                 # crumbs of earth
            ellipse(c, r.uniform(0, W), r.uniform(SURF + 8, HH), r.uniform(2, 9), r.uniform(2, 6), r.uniform(0, 3))
            c.set_source_rgba(*hexc(r.choice(("#4c352f", "#a98062", "#6d4d3f", "#c29a76")))[:3], r.uniform(0.2, 0.55))
            c.fill()
        for _ in range(34):                                   # stones
            x, y, k = r.uniform(0, W), r.uniform(SURF + 60, HH), r.uniform(12, 34)
            if math.hypot((x - ROOM[0]) / 260, (y - ROOM[1]) / 160) < 1 or any(math.dist((x, y), p) < 78 for p in TUNNEL):
                continue
            q = _spline([(x + k * math.cos(a) * r.uniform(0.8, 1.2), y + 0.7 * k * math.sin(a) * r.uniform(0.8, 1.2)) for a in [TAU * j / 7 for j in range(7)]], 5, closed=True)
            _stroke(c, q, 4, hexc("#3a2a2a"), 0.8, close=True)
            _fill(c, q, hexc(r.choice(("#b7a596", "#9a8a86", "#c9b79c"))))
        for i in range(30):                                   # fine roots
            p = [(r.uniform(0, W), SURF + 4)]
            for k in range(6):
                p.append((p[-1][0] + r.uniform(-20, 20), p[-1][1] + r.uniform(14, 46)))
            _stroke(c, _spline(p, 5), r.uniform(1.5, 4), hexc("#d8bf9c"), 0.45)
        x, y, rx, ry = ROOM                                   # his tunnel and the termites' room
        c.save()
        c.rectangle(0, SURF - 4, W, HH)
        c.clip()
        for grow, col in ((7, "#3a2523"), (0, "#4d322c")):
            _stroke(c, _spline(TUNNEL, 10), 46 + 2 * grow, hexc(col), 1)
            q = _spline([(x + (rx + grow) * math.cos(a) * (1 + 0.05 * math.sin(3 * a)), y + (ry + grow) * math.sin(a) * (1 + 0.06 * math.sin(4 * a + 1))) for a in [TAU * j / 18 for j in range(18)]], 5, closed=True)
            _fill(c, q, hexc(col))
        _blob(c, x, y + 10, 190, hexc("#a97352"), 0.35, 0.55)
        c.restore()
        return s
    return _cached(("e035_ground", seed), build)


def ground_grass(c, t, seed=14, x0=-20, x1=1100):
    """Near grass on the surface line, moving a little."""
    r = rng(seed)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(60):
        x, h, ph = r.uniform(x0, x1), r.uniform(20, 58), r.uniform(0, TAU)
        lean = r.uniform(-10, 10) + 5 * math.sin(t * 1.6 + ph + x * 0.006)
        if abs(x - TUNNEL[-1][0]) < 46:
            continue
        y = SURF + 12
        c.move_to(x, y)
        c.curve_to(x, y - h * 0.5, x + lean * 0.4, y - h * 0.8, x + lean, y - h)
        c.set_source_rgba(*hexc(("#4d6a70", "#6d8a88", "#385058")[i % 3]))
        c.set_line_width(3 + 3 * abs(math.sin(i * 1.7)))
        c.stroke()


# ================================================================ the litter, cut open
def mess(seed=3504):
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, TOPL + 100, [(0, "#3d3a55"), (0.5, "#6b6480"), (1, "#97899a")])
        c.paint()
        for i in range(160):
            x0 = r.uniform(-60, W + 60)
            smooth_path(c, [(x0 + 9 * math.sin(j * 1.1 + i), -40 + j * 140) for j in range(9)])
            c.set_source_rgba(*hexc(("#a79bb0", "#453e58", "#c3b4bb")[i % 3])[:3], r.uniform(0.05, 0.16))
            c.set_line_width(r.uniform(3, 12))
            c.stroke()
        _blob(c, 540, 760, 560, hexc("#ead3bd"), 0.30, 0.7)
        pts = [(-20, TOPL)] + [(x, TOPL + 8 * math.sin(x * 0.011 + 1) + 5 * math.sin(x * 0.04)) for x in range(0, 1100, 30)] + [(1100, HH), (-20, HH)]
        _path(c, pts)
        _grad(c, TOPL, HH, [(0, "#8b6a52"), (0.25, "#6b4d40"), (1, "#3a2a30")])
        c.fill()
        c.save()
        _path(c, pts)
        c.clip()
        for layer in range(3):                                # flakes lying over each other, darker further down
            for _ in range(260):
                x, y = r.uniform(-30, W + 30), r.uniform(TOPL - 5, HH)
                d = clamp((y - TOPL) / 900)
                chip(c, x, y, r.uniform(18, 62), r.uniform(6, 17), r.uniform(-0.6, 0.6), mix(hexc(r.choice(CHIPS)), hexc("#3a2a30"), lerp(0.50, 0.28, layer / 2) + 0.28 * d), 0.6, 2.4)
        for _ in range(13):
            plume(c, r.uniform(30, W - 30), r.uniform(TOPL + 60, HH - 200), r.uniform(50, 84), r.uniform(-0.8, 0.8), r.choice(("#bfa184", "#977255", "#d3c2ae")))
        for i in range(9):                                    # beetle wing cases
            x, y, a = r.uniform(40, W - 40), r.uniform(TOPL + 70, HH - 250), r.uniform(0, 3)
            ellipse(c, x, y, 25, 11, a)
            c.set_source_rgba(*hexc("#2f4a52"))
            c.fill_preserve()
            c.set_source_rgba(*hexc("#171b22"))
            c.set_line_width(3)
            c.stroke()
            ellipse(c, x - 4, y - 4, 13, 3, a)
            c.set_source_rgba(0.75, 0.95, 0.95, 0.4)
            c.fill()
        for i in range(5):                                    # fish bones: leftovers
            x, y, a = (150, 420, 700, 930, 560)[i], (1190, 1500, 1180, 1440, 1760)[i], r.uniform(-0.5, 0.5)
            c.save()
            c.translate(x, y)
            c.rotate(a)
            for col, lw in (("#2a1c1e", 9), ("#efe4cb", 5)):
                _stroke(c, [(-62, 0), (62, 0)], lw, hexc(col), 1)
                for k in range(7):
                    for sg in (-1, 1):
                        _stroke(c, [(-48 + 15 * k, 0), (-58 + 15 * k, sg * (22 - abs(k - 3) * 3))], lw * 0.7, hexc(col), 1)
            c.restore()
        c.set_source(_lin((0, TOPL), (0, HH), [(0, (0.10, 0.06, 0.10), 0.0), (1, (0.10, 0.06, 0.10), 0.45)]))
        c.paint()
        c.restore()
        return s
    return _cached(("e035_mess", seed), build)


def mess_top(c, seed=6):
    """The surface of the litter, in front of the chicks' feet."""
    r = rng(seed)
    for _ in range(70):
        chip(c, r.uniform(-20, W + 20), TOPL + r.uniform(-6, 26), r.uniform(18, 50), r.uniform(6, 14), r.uniform(-0.4, 0.4), hexc(r.choice(CHIPS)), 0.7, 2.4)
