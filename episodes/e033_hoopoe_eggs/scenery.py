"""Painted places for episode 033 (cached bitmaps, 1080 x HH). All original, drawn in code.

Colour rules: BROWN is only ever the oil (wood and earth are grey, taupe or green here); PINK flesh only inside a body.

orchard()        a spring pasture with old trees; GROUND = the line Papaya's feet stand on; front_grass(c, t) in front of her
nest()           inside the hollow tree, dusky; FLOOR = where she stands; DOOR = the hole to the daylight (top right)
nest_light(c, t) soft daylight with slow dust, drawn over the actors; crumbs_front() wood crumbs in front of the eggs
tree_cut()       the old tree from outside with its front cut open: everything but the hollow (transparent there). Draw the nest world
                 under it with HOLLOW_K at HOLLOW (tree_cam gives both transforms for one zoom)
tree()           the same tree whole, with its hole HOLE on the near side
oil(c, t)        inside the dark oil, magnified; flesh(c, t) the pink lining of the oil pouch, magnified
shell(kind)      the egg shell cut through, magnified. TOP = its outer face, BOT = its inner face.
                 "openings": narrow channels right through (OPEN_X). "dents": shallow cups that stop (DENTS = x, half width, depth)
"""
import math

import cairo

from engine.backgrounds import HH, _cached, _grad, _grass_blades
from engine.core import TAU, W, clamp, ease, ellipse, hexc, lerp, mix, new_surface, rng, smooth_path

GROUND = 1390
FLOOR = 1400
DOOR = (800, 585, 124, 142)
HOLLOW = (540, 900)
HOLLOW_K = 0.45
NEST_MID = (540, 1060)
HOLE = (540, 800, 74, 92)
TOP, BOT = 740, 1210
OPEN_X = [(250, 1.0), (540, 1.25), (842, 0.95)]
DENTS = [(150, 74, 118), (345, 84, 150), (560, 104, 176), (772, 82, 140), (962, 76, 124)]

OIL_D, OIL_M, OIL_L = hexc("#3b2210"), hexc("#5e3919"), hexc("#8a5a2c")


def _rad(x, y, r0, r1, stops):
    g = cairo.RadialGradient(x, y, r0, x, y, r1)
    for o, col, a in stops:
        g.add_color_stop_rgba(o, col[0], col[1], col[2], a)
    return g


def _blob(c, x, y, r, col, a, squash=1.0):
    c.save()
    c.translate(x, y)
    c.scale(1, squash)
    c.set_source(_rad(0, 0, 0, r, [(0, col, a), (0.6, col, a * 0.55), (1, col, 0)]))
    c.arc(0, 0, r, 0, TAU)
    c.fill()
    c.restore()


# ================================================================ the orchard
def _tree(c, r, x, y, h, cols, trunk):
    """A round old fruit tree at a distance."""
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for dx, ty, w in ((0, 0.46, 0.085), (-0.16, 0.60, 0.05), (0.18, 0.62, 0.05)):
        c.move_to(x, y)
        c.curve_to(x, y - h * 0.25, x + dx * h * 0.5, y - h * 0.35, x + dx * h, y - h * ty)
        c.set_source_rgba(*hexc(trunk))
        c.set_line_width(h * w)
        c.stroke()
    for layer, (col, n, q) in enumerate(zip(cols, (26, 22, 18), (1.0, 0.86, 0.66))):
        for _ in range(n):
            a, d = r.uniform(0, TAU), math.sqrt(r.random()) * 0.33 * q
            cx, cy = x + h * d * math.cos(a) * 1.12 - 0.04 * h * layer, y - h * 0.66 + h * d * math.sin(a) * 0.80 - 0.035 * h * layer
            c.arc(cx, cy, h * r.uniform(0.06, 0.115) * (1.1 - 0.2 * layer), 0, TAU)
            c.set_source_rgba(*hexc(col)[:3], 0.80)
            c.fill()


def orchard(seed=3301):
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, 1000, [(0, "#bcdcec"), (0.55, "#e3eedd"), (1, "#f6f0d2")])
        c.paint()
        for x, y, k in ((240, 330, 1.0), (820, 250, 1.25), (610, 520, 0.8)):      # soft clouds
            for _ in range(16):
                _blob(c, x + r.gauss(0, 120) * k, y + r.gauss(0, 18) * k, r.uniform(50, 110) * k, (1, 1, 0.98), 0.22, 0.55)
        c.set_source(_rad(860, 330, 0, 760, [(0, (1, 0.97, 0.82), 0.55), (1, (1, 0.97, 0.82), 0)]))
        c.paint()
        for y0, amp, col, sd in ((850, 46, "#b9cfc0", 1.0), (905, 34, "#a6c4a0", 2.3)):      # hills
            pts = [(-20, HH), (-20, y0)] + [(x, y0 - amp * math.sin(x * 0.0046 + sd) - amp * 0.4 * math.sin(x * 0.011 + sd * 2)) for x in range(0, 1120, 40)] + [(1100, HH)]
            c.move_to(*pts[0])
            for p in pts[1:]:
                c.line_to(*p)
            c.close_path()
            c.set_source_rgba(*hexc(col))
            c.fill()
        for i in range(11):                                  # a far row of trees
            _tree(c, r, -30 + i * 114 + r.uniform(-20, 20), 968 + r.uniform(-6, 6), r.uniform(150, 215), ("#8fb48a", "#a0c397", "#b4d1a4"), "#8b8f80")
        _grad(c, 950, HH, [(0, "#b5cf86"), (0.22, "#9cc06c"), (0.5, "#82ab52"), (1, "#54803a")])
        c.rectangle(0, 958, W, HH)
        c.fill()
        for x, y, h in ((118, 1120, 520), (985, 1096, 470)):
            _blob(c, x + 20, y + 4, h * 0.42, hexc("#4f7440"), 0.5, 0.16)
            _tree(c, r, x, y, h, ("#5f9356", "#7bad66", "#9cc67c"), "#6f6a62")
        for _ in range(420):                                 # blossom on the two near trees
            x, y, h = ((118, 1120, 520), (985, 1096, 470))[r.randint(0, 1)]
            a, d = r.uniform(0, TAU), math.sqrt(r.random()) * 0.36
            c.arc(x + h * d * math.cos(a) * 1.15, y - h * 0.67 + h * d * math.sin(a) * 0.85, r.uniform(2.5, 5), 0, TAU)
            c.set_source_rgba(1, 0.96, 0.95, r.uniform(0.6, 0.95))
            c.fill()
        _grass_blades(c, r, 1000, 1260, 620, ("#a8cb74", "#86b257", "#9ac267"), (16, 46), (2, 4), 0.7)
        for k, a in ((1.0, 0.35), (0.8, 0.4), (0.55, 0.4)):      # short, sunny turf where she walks
            ellipse(c, 540, GROUND + 14, 820 * k, 74 * k)
            c.set_source_rgba(*hexc("#c5d48f")[:3], a)
            c.fill()
        for _ in range(130):                                 # small bare patches and pebbles, grey-green
            x, y = r.uniform(0, W), r.gauss(GROUND + 16, 26)
            ellipse(c, x, y, r.uniform(4, 15), r.uniform(2, 5), 0)
            c.set_source_rgba(*hexc(r.choice(("#a4ab7c", "#8f9a68", "#d6dcae")))[:3], r.uniform(0.4, 0.8))
            c.fill()
        _grass_blades(c, r, GROUND - 50, GROUND + 70, 300, ("#8db75c", "#739f47"), (10, 26), (2, 4), 0.8)
        for _ in range(60):                                  # daisies and dandelions
            x, y = r.uniform(0, W), r.uniform(1010, 1330)
            k = lerp(0.5, 1.0, (y - 1000) / 330)
            if abs(x - 540) < 430 and y > 1180 and r.random() < 0.7:
                continue
            for j in range(8):
                a = j * TAU / 8
                ellipse(c, x + math.cos(a) * 6 * k, y + math.sin(a) * 3.6 * k, 4 * k, 2.6 * k, a)
                c.set_source_rgba(1, 1, 0.97, 1)
                c.fill()
            ellipse(c, x, y, 3.4 * k, 2.4 * k, 0)
            c.set_source_rgba(*hexc("#f3c23f"))
            c.fill()
        _grass_blades(c, r, 1540, HH + 40, 420, ("#6f9e48", "#4f7d32", "#83b058"), (60, 170), (4, 9))
        return s
    return _cached(("e033_orchard", seed), build)


def front_grass(c, t, seed=7, n=34):
    """A thin fringe of short grass in front of her feet, moving in the wind."""
    r = rng(seed)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for _ in range(n):
        x, y, h, ph = r.uniform(-20, W + 20), r.uniform(GROUND + 46, GROUND + 90), r.uniform(22, 58), r.uniform(0, TAU)
        lean = r.uniform(-10, 10) + 5 * math.sin(t * 1.6 + ph + x * 0.006)
        c.move_to(x, y)
        c.curve_to(x, y - h * 0.5, x + lean * 0.4, y - h * 0.8, x + lean, y - h)
        c.set_source_rgba(*hexc(("#6f9e48", "#83b058", "#5d8b3c")[int(ph * 3) % 3]))
        c.set_line_width(r.uniform(3, 6))
        c.stroke()


# ================================================================ the hollow
def nest(seed=3302):
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, HH, [(0, "#93836a"), (0.28, "#cdbb98"), (0.60, "#f2e6c8"), (1, "#b39f80")])
        c.paint()
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for i in range(260):                                 # old wood, worn smooth: long soft grain, curving like the wall of a jar
            x0 = r.uniform(-60, W + 60)
            f = (x0 - 540) / 600
            pts = []
            for j in range(9):
                y = -40 + j * 190
                pts.append((540 + (x0 - 540) * (1 + 0.10 * math.sin(math.pi * j / 8)) + 9 * math.sin(j * 1.1 + i), y))
            smooth_path(c, pts)
            c.set_source_rgba(*hexc(("#e8d6b0", "#7d6748", "#fbf0d2")[i % 3])[:3], r.uniform(0.05, 0.16) * (1.2 - 0.5 * abs(f)))
            c.set_line_width(r.uniform(2, 9))
            c.stroke()
        for i in range(16):                                  # knots, cracks and beetle marks
            x, y = r.uniform(30, W - 30), r.uniform(260, 1250)
            ellipse(c, x, y, r.uniform(4, 9), r.uniform(7, 18), r.uniform(-0.2, 0.2))
            c.set_source_rgba(*hexc("#5a4430")[:3], 0.34)
            c.fill()
        x, y, rx, ry = DOOR
        for k, a in ((2.7, 0.12), (2.0, 0.16), (1.5, 0.22)):      # daylight spilling on the wall round the hole
            c.save()
            c.translate(x, y)
            c.scale(1, ry / rx)
            c.set_source(_rad(0, 0, rx * 0.8, rx * k, [(0, (1.0, 0.92, 0.66), a * 1.5), (1, (1.0, 0.90, 0.62), 0)]))
            c.arc(0, 0, rx * k, 0, TAU)
            c.fill()
            c.restore()
        ellipse(c, x, y, rx + 15, ry + 15, 0.06)
        c.set_source_rgba(*hexc("#b7aa99"))
        c.fill()
        ellipse(c, x, y, rx, ry, 0.06)
        c.set_source_rgba(*hexc("#e4efd4"))
        c.fill_preserve()
        c.save()
        c.clip()
        _grad(c, y - ry, y + ry, [(0, "#cfe6ee"), (0.55, "#eff3dc"), (1, "#b9d38c")])
        c.paint()
        for i in range(26):
            _blob(c, x + r.uniform(-rx, rx), y + ry * r.uniform(0.2, 1.0), r.uniform(20, 48), hexc(r.choice(("#93bb72", "#b4d18d", "#7fab60"))), 0.5)
        c.restore()
        ellipse(c, x, y, rx, ry, 0.06)
        c.set_source_rgba(*hexc("#4a4342"))
        c.set_line_width(7)
        c.stroke()
        # the floor: soft rotten wood and dust
        pts = [(-30, FLOOR - 52), (140, FLOOR - 34), (330, FLOOR - 24), (560, FLOOR - 20), (780, FLOOR - 26), (960, FLOOR - 42), (1110, FLOOR - 64)]
        smooth_path(c, pts)
        c.line_to(1110, HH)
        c.line_to(-30, HH)
        c.close_path()
        _grad(c, FLOOR - 60, HH, [(0, "#ecdcb6"), (0.12, "#d2bd94"), (0.4, "#a8926f"), (1, "#6d5c47")])
        c.fill()
        for _ in range(900):
            x, y = r.uniform(-10, W + 10), FLOOR - 24 + abs(r.gauss(0, 1)) * 260
            k = lerp(0.7, 1.7, clamp((y - FLOOR) / 400))
            ellipse(c, x, y, r.uniform(4, 15) * k, r.uniform(2, 5) * k, r.uniform(-0.7, 0.7))
            c.set_source_rgba(*hexc(r.choice(("#ecd9b2", "#b89e74", "#83694a", "#d9c196", "#9d835e")))[:3], r.uniform(0.4, 0.9))
            c.fill()
        for k, a in ((1.0, 0.16), (0.7, 0.18)):              # a pool of light in the middle of the floor
            ellipse(c, 540, FLOOR + 14, 470 * k, 60 * k)
            c.set_source_rgba(1.0, 0.92, 0.68, a * 1.5)
            c.fill()
        for x0 in (0, W):                                    # dark walls left and right
            g = cairo.LinearGradient(x0, 0, 540 if x0 else 380, 0)
            g.add_color_stop_rgba(0, 0.24, 0.14, 0.07, 0.42 if x0 == 0 else 0.28)
            g.add_color_stop_rgba(1, 0.24, 0.14, 0.07, 0)
            c.set_source(g)
            c.paint()
        return s
    return _cached(("e033_nest", seed), build)


def nest_light(c, t, a=1.0):
    """Daylight falling in from the hole, with slow dust."""
    x, y, rx, ry = DOOR
    g = cairo.LinearGradient(x, y, 420, 1380)
    g.add_color_stop_rgba(0, 1, 0.93, 0.66, 0.42 * a)
    g.add_color_stop_rgba(1, 1, 0.91, 0.62, 0.05 * a)
    c.save()                                                 # on the wall only, never across the view through the hole
    c.new_path()
    c.rectangle(-200, -200, W + 400, HH + 400)
    c.new_sub_path()
    ellipse(c, x, y, rx + 3, ry + 3, 0.06)
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    c.clip()
    c.set_fill_rule(cairo.FILL_RULE_WINDING)
    c.move_to(x - rx * 0.6, y - ry * 0.8)
    c.line_to(x + rx * 0.4, y + ry * 0.9)
    c.line_to(800, 1420)
    c.line_to(170, 1420)
    c.close_path()
    c.set_source(g)
    c.fill()
    c.restore()
    r = rng(61)
    for i in range(40):
        u, v, ph = r.random(), r.random(), r.uniform(0, TAU)
        px = lerp(860, lerp(200, 780, v), u) + 14 * math.sin(t * 0.5 + ph)
        py = lerp(560, 1390, u) + 12 * math.sin(t * 0.37 + ph * 2)
        c.arc(px, py, r.uniform(1.4, 3.4), 0, TAU)
        c.set_source_rgba(1, 0.97, 0.84, a * r.uniform(0.2, 0.6) * (0.6 + 0.4 * math.sin(t * 1.3 + ph)))
        c.fill()


def crumbs_front(c, x=540, y=FLOOR + 8, w=250, n=44, seed=5, k=1.0):
    """Wood crumbs lying in front of the eggs, so the eggs sit IN the nest."""
    r = rng(seed)
    for _ in range(n):
        u = r.uniform(-1, 1)
        px, py = x + w * u, y + r.uniform(-4, 15) * k - 9 * abs(u) ** 3 * k
        c.save()
        c.translate(px, py)
        c.rotate(r.uniform(-0.8, 0.8))
        L, h = r.uniform(7, 19) * k, r.uniform(3, 6.5) * k
        c.move_to(-L, 0)
        c.line_to(-L * 0.6, -h)
        c.line_to(L * 0.8, -h * 0.8)
        c.line_to(L, h * 0.3)
        c.line_to(-L * 0.5, h * 0.6)
        c.close_path()
        c.set_source_rgba(*hexc(r.choice(("#ecd8b0", "#c4aa7e", "#a0865f", "#d8c195"))))
        c.fill_preserve()
        c.set_source_rgba(*hexc("#4a4342")[:3], 0.7)
        c.set_line_width(1.6 * k)
        c.stroke()
        c.restore()


# ================================================================ the old tree
def _hollow_path(c, grow=0.0):
    """The cut in the trunk: a pear-shaped room and a short passage to the hole on the right (tree coordinates)."""
    x, y = HOLLOW
    pts = []
    for i in range(40):
        a = TAU * i / 40
        rx = 238 + 8 * math.sin(3 * a + 1) + grow
        ry = (262 if math.sin(a) > 0 else 300) + 7 * math.sin(4 * a) + grow
        pts.append((x + rx * math.cos(a), y + ry * math.sin(a)))
    smooth_path(c, pts, closed=True)


def _bark(c, r, x0, x1, y0, y1, n=420):
    """Grey, deeply ridged bark."""
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        f = r.uniform(-1, 1)
        y = r.uniform(y0 - 60, y1)
        L = r.uniform(60, 260)
        x = lerp(x0, x1, 0.5 + 0.5 * math.sin(f * math.pi / 2))
        wob = r.uniform(0, TAU)
        pts = [(x + 8 * math.sin(wob + k * 1.4) + (x - (x0 + x1) / 2) * 0.10 * clamp((y + L * k / 5 - 1300) / 260) * 3, y + L * k / 5) for k in range(6)]
        smooth_path(c, pts)
        c.set_source_rgba(*hexc(("#5d5a58", "#a9a59b", "#777269", "#c0bcae", "#4a4748")[i % 5])[:3], r.uniform(0.25, 0.65))
        c.set_line_width(r.uniform(3, 11) * (1 - 0.5 * abs(f)))
        c.stroke()


def _trunk_path(c):
    pts = [(196, -40), (214, 300), (222, 700), (206, 1080), (170, 1330), (40, 1520), (-60, 1580), (1140, 1590), (1030, 1530), (908, 1340), (872, 1080), (858, 700), (866, 300), (886, -40)]
    c.move_to(*pts[0])
    for p0, p1, p2, p3 in ((pts[0], pts[1], pts[2], pts[3]), (pts[3], pts[4], pts[5], pts[6])):
        c.curve_to(*p1, *p2, *p3)
    c.line_to(*pts[7])
    for p0, p1, p2, p3 in ((pts[7], pts[8], pts[9], pts[10]), (pts[10], pts[11], pts[12], pts[13])):
        c.curve_to(*p1, *p2, *p3)
    c.close_path()


def _paint_trunk(seed):
    s, c = new_surface(W, HH)
    r = rng(seed)
    c.set_source_surface(orchard(), 0, 0)
    c.paint()
    _blob(c, 540, 1570, 700, hexc("#3f5f33"), 0.6, 0.16)
    _trunk_path(c)
    c.set_source_rgba(*hexc("#3c3838"))
    c.set_line_width(9)
    c.stroke_preserve()
    c.save()
    c.clip()
    g = cairo.LinearGradient(190, 0, 890, 0)
    for o, col in ((0, "#57534f"), (0.22, "#8b867c"), (0.60, "#a39d90"), (0.85, "#827c73"), (1, "#4f4b49")):
        g.add_color_stop_rgba(o, *hexc(col))
    c.set_source(g)
    c.paint()
    _bark(c, r, 170, 910, 0, 1600)
    for _ in range(26):                                      # moss and pale lichen
        x, y = r.uniform(200, 420), r.uniform(60, 1500)
        _blob(c, x, y, r.uniform(20, 60), hexc(r.choice(("#8fae63", "#b9c79b", "#7c9a55"))), r.uniform(0.2, 0.45), 1.4)
    g = cairo.LinearGradient(190, 0, 890, 0)
    for o, a in ((0, 0.45), (0.25, 0.0), (0.8, 0.0), (1, 0.42)):
        g.add_color_stop_rgba(o, 0.13, 0.10, 0.12, a)
    c.set_source(g)
    c.paint()
    c.restore()
    _blob(c, 540, 1610, 820, hexc("#5f8c41"), 1.0, 0.10)
    _grass_blades(c, r, 1520, 1600, 260, ("#6f9e48", "#83b058", "#5d8b3c"), (40, 120), (4, 8))
    _grass_blades(c, r, 1600, 1690, 320, ("#6f9e48", "#83b058", "#5d8b3c"), (60, 130), (4, 9))
    _grass_blades(c, r, 1620, HH + 40, 320, ("#6f9e48", "#4f7d32", "#83b058"), (60, 170), (4, 9))
    return s, c, r


def tree_cut(seed=3303):
    def build():
        s, c, r = _paint_trunk(seed)
        _hollow_path(c, 30)                                  # the pale edge of the cut wood
        c.set_source_rgba(*hexc("#3c3838"))
        c.set_line_width(6)
        c.stroke_preserve()
        c.set_source_rgba(*hexc("#e2d8c2"))
        c.fill()
        for k in range(1, 4):
            _hollow_path(c, 30 - 8 * k)
            c.set_source_rgba(*hexc("#b9ad97")[:3], 0.8)
            c.set_line_width(2)
            c.stroke()
        _hollow_path(c)
        c.set_operator(cairo.OPERATOR_CLEAR)
        c.fill()
        c.set_operator(cairo.OPERATOR_OVER)
        _hollow_path(c)
        c.set_source_rgba(*hexc("#3c3838"))
        c.set_line_width(6)
        c.stroke()
        return s
    return _cached(("e033_tree_cut", seed), build)


def tree(seed=3303):
    def build():
        s, c, r = _paint_trunk(seed)
        x, y, rx, ry = HOLE
        for k, col in ((26, "#4a4646"), (20, "#b9b2a3"), (8, "#d8cfbb")):      # a healed lip of wood round the hole
            ellipse(c, x, y, rx + k, ry + k, 0.04)
            c.set_source_rgba(*hexc(col))
            c.fill()
        ellipse(c, x, y, rx, ry, 0.04)
        c.set_source(_rad(x + 10, y + 26, 8, 120, [(0, hexc("#232021"), 1), (1, hexc("#4a4445"), 1)]))
        c.fill()
        return s
    return _cached(("e033_tree", seed), build)


def tree_cam(c, z, sx=540.0, sy=1060.0):
    """Nest world -> scene, for a zoom z (1 = the nest fills the frame, HOLLOW_K = the whole tree)."""
    c.translate(sx, sy)
    c.scale(z, z)
    c.translate(-NEST_MID[0], -NEST_MID[1])


# ================================================================ the oil, magnified
def oil_base(seed=3304):
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, HH, [(0, "#4a2c14"), (0.45, "#6b421e"), (1, "#3a2110")])
        c.paint()
        for _ in range(60):
            _blob(c, r.uniform(0, W), r.uniform(0, HH), r.uniform(120, 360), mix(OIL_L, OIL_D, r.random()), r.uniform(0.10, 0.30), r.uniform(0.4, 0.9))
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for i in range(46):                                  # thick, slow streaks
            y, x = r.uniform(0, HH), r.uniform(-200, W)
            pts = [(x + k * 110, y + 34 * math.sin(k * 0.8 + i) + k * 6) for k in range(7)]
            smooth_path(c, pts)
            c.set_source_rgba(*mix(OIL_L, hexc("#c58b4a"), r.random() * 0.5)[:3], r.uniform(0.05, 0.14))
            c.set_line_width(r.uniform(8, 34))
            c.stroke()
        return s
    return _cached(("e033_oil", seed), build)


def oil(c, t, a=1.0):
    c.save()
    c.translate(540, 1080)
    c.scale(1.12, 1.12)
    c.rotate(0.02 * math.sin(t * 0.3))
    c.translate(-540 + 24 * math.sin(t * 0.23), -1080 + 22 * math.sin(t * 0.19 + 1))
    c.set_source_surface(oil_base(), 0, 0)
    c.paint_with_alpha(a)
    c.restore()
    r = rng(88)
    for i in range(22):                                      # fat drops that glide past
        x = (r.uniform(0, W) + t * r.uniform(6, 22)) % (W + 160) - 80
        y = r.uniform(180, 2000) + 20 * math.sin(t * 0.4 + i)
        q = r.uniform(14, 46)
        c.arc(x, y, q, 0, TAU)
        c.set_source(_rad(x - q * 0.3, y - q * 0.4, 1, q * 1.2, [(0, hexc("#d9a25c"), 0.30 * a), (0.6, hexc("#9a6530"), 0.16 * a), (1, hexc("#c58b4a"), 0.30 * a)]))
        c.fill()


def flesh(c, t):
    """The inside of the pouch: pink, soft, warm (a living lining, so pink is allowed here)."""
    c.set_source_surface(_flesh(), 0, 0)
    c.paint()


def _flesh(seed=3305):
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, HH, [(0, "#e7a099"), (0.5, "#f2b9ae"), (1, "#c97b78")])
        c.paint()
        for i in range(70):
            y = r.uniform(0, HH)
            pts = [(-40 + k * 200, y + 30 * math.sin(k * 1.1 + i)) for k in range(7)]
            smooth_path(c, pts)
            c.set_source_rgba(*hexc(("#f9d3c8", "#c9726f", "#e7968d")[i % 3])[:3], r.uniform(0.10, 0.25))
            c.set_line_width(r.uniform(8, 30))
            c.stroke()
        return s
    return _cached(("e033_flesh", seed), build)


# ================================================================ the egg shell, cut through
def shell(kind="openings", seed=3306):
    """Outside above (dusky air), the shell as tall pale crystals, the thin skin under it, the egg white below."""
    def channel(c, x, k, grow=0.0):
        w = 23 * k + grow
        c.move_to(x - w * 2.1, TOP - 2 - grow)
        c.curve_to(x - w * 1.0, TOP + 40, x - w * 0.9, TOP + 90, x - w, TOP + 220)
        c.curve_to(x - w * 0.9, TOP + 360, x - w * 1.1, BOT - 60, x - w * 1.5, BOT + 2 + grow)
        c.line_to(x + w * 1.5, BOT + 2 + grow)
        c.curve_to(x + w * 1.1, BOT - 60, x + w * 1.1, TOP + 360, x + w, TOP + 220)
        c.curve_to(x + w * 0.9, TOP + 90, x + w * 1.0, TOP + 40, x + w * 2.1, TOP - 2 - grow)
        c.close_path()

    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, TOP, [(0, "#4b4850"), (0.6, "#77717a"), (1, "#a49da0")])      # the air of the nest
        c.paint()
        for _ in range(30):
            _blob(c, r.uniform(0, W), r.uniform(100, TOP), r.uniform(80, 220), hexc("#c9c0bd"), 0.10)
        _grad(c, BOT, HH, [(0, "#fbf3dc"), (0.25, "#f7e7bd"), (1, "#eccb86")])       # egg white, then the glow of the yolk
        c.rectangle(0, BOT, W, HH - BOT)
        c.fill()
        _grad(c, TOP, BOT, [(0, "#b9d3da"), (0.10, "#cfe0e2"), (0.35, "#e6ebe6"), (1, "#f4efe2")])      # blue outside, chalk inside
        c.rectangle(0, TOP, W, BOT - TOP)
        c.fill()
        x = -10.0
        while x < W + 20:                                    # tall crystal columns
            w = r.uniform(26, 54)
            pts = [(x + 4 * math.sin(k * 1.3 + x), lerp(TOP + 26, BOT - 34, k / 6)) for k in range(7)]
            smooth_path(c, pts)
            c.set_source_rgba(*hexc("#8fa9ae")[:3], 0.36)
            c.set_line_width(3)
            c.stroke()
            g = cairo.LinearGradient(x, 0, x + w, 0)
            g.add_color_stop_rgba(0, 1, 1, 1, 0.34)
            g.add_color_stop_rgba(0.5, 1, 1, 1, 0.0)
            c.rectangle(x, TOP + 24, w, BOT - TOP - 52)
            c.set_source(g)
            c.fill()
            ellipse(c, x + w / 2, BOT - 18, w * 0.46, 24, 0)      # the round feet of the columns
            c.set_source_rgba(*hexc("#fbf8ee"))
            c.fill_preserve()
            c.set_source_rgba(*hexc("#b9b29f")[:3], 0.6)
            c.set_line_width(2.4)
            c.stroke()
            x += w
        for _ in range(420):
            c.arc(r.uniform(0, W), r.uniform(TOP + 10, BOT - 40), r.uniform(1, 3), 0, TAU)
            c.set_source_rgba(*hexc(r.choice(("#8fa9ae", "#ffffff")))[:3], 0.4)
            c.fill()
        for y, w, col in ((BOT + 8, 22, "#f6e3d2"), (BOT + 26, 9, "#e2c4ac")):      # the thin skin inside the shell
            c.move_to(-10, y)
            for k in range(12):
                c.line_to(k * 100, y + 3 * math.sin(k * 1.7))
            c.set_source_rgba(*hexc(col))
            c.set_line_width(w)
            c.stroke()
        line = hexc("#4f6067")
        if kind == "openings":
            for x, k in OPEN_X:
                channel(c, x, k, 3)
                c.set_source_rgba(*line)
                c.fill()
                channel(c, x, k)
                g = cairo.LinearGradient(0, TOP, 0, BOT)
                g.add_color_stop_rgba(0, *hexc("#8f8890"))
                g.add_color_stop_rgba(1, *hexc("#d9cfc0"))
                c.set_source(g)
                c.fill()
        else:
            for x, w, d in DENTS:
                for grow, col in ((4, line), (0, hexc("#8f8890"))):
                    dent_path(c, x, w + grow, d + grow)
                    c.set_source_rgba(*col)
                    c.fill()
        c.set_source_rgba(*line)                             # the outer face, broken where something opens into it
        c.set_line_width(6)
        edges = [(x - 23 * k * 2.1, x + 23 * k * 2.1) for x, k in OPEN_X] if kind == "openings" else [(x - w, x + w) for x, w, d in DENTS]
        x0 = -10
        for a, b in edges + [(W + 10, W + 10)]:
            c.move_to(x0, TOP)
            c.line_to(a, TOP)
            c.stroke()
            x0 = b
        return s
    return _cached(("e033_shell", kind, seed), build)


def dent_path(c, x, w, d, top=None):
    """A shallow cup in the outer face: wide at the top, round and closed at the bottom."""
    y = TOP - 4 if top is None else top
    c.move_to(x - w, y)
    c.curve_to(x - w * 0.82, TOP + d * 0.30, x - w * 0.78, TOP + d, x, TOP + d)
    c.curve_to(x + w * 0.78, TOP + d, x + w * 0.82, TOP + d * 0.30, x + w, y)
    c.close_path()
