"""Places for episode 023: a horse pasture with a wooden fence (summer, winter, spring), the same field out of focus for
close-ups, the edge of the coat seen very close, the inside of a horse's stomach, and the ground under a horse's droppings.
All surfaces are bg.HH tall (scenes are drawn STAGE_LIFT higher)."""
import math

import cairo

from engine.backgrounds import HH, _blade, _blob_trees, _cached, _grad
from engine.core import TAU, W, ellipse, hexc, lerp, mix, new_surface, rng, smooth_path

GROUND = 1400                 # pasture(): where a horse stands (world)
SOIL_TOP = 1010               # soil(): the surface
CEIL = 640                    # stomach(): the inner edge of the upper wall
RIDGE = 1270                  # stomach(): the ridge between the pale first part and the red part


def ceil_y(x):
    return CEIL + 16 * math.sin(x / 130) + 9 * math.sin(x / 51 + 1)


def ridge_y(x):
    return RIDGE + 26 * math.sin(x / 170 + 0.6) + 8 * math.sin(x / 43)


def pasture(season="summer"):
    S = {
        "summer": dict(sky=("#bfe0ea", "#dcecdc", "#f7efd0"), hill=("#a8c79a", "#93b780"), tree=("#7fa565", "#658f50"),
                       g=("#b8cf7a", "#93b556", "#6d9440", "#4d7230"), blade=("#8fb552", "#5d8a36"), wood=("#b79a76", "#8a6d4c", "#5a4329")),
        "spring": dict(sky=("#c9e4ee", "#e2f0e2", "#f8f4dc"), hill=("#b5d3a4", "#a0c48c"), tree=("#a5cb80", "#86b565"),
                       g=("#c3dd86", "#a0c863", "#78a84a", "#568538"), blade=("#9ccb5e", "#6ba043"), wood=("#b79a76", "#8a6d4c", "#5a4329")),
        "winter": dict(sky=("#bccbe0", "#dbe0ea", "#f5eae0"), hill=("#d5dfec", "#c6d4e6"), tree=("#a3aebd", "#8592a6"),
                       g=("#ffffff", "#eef3f9", "#d5e0ee", "#bccbe0"), blade=None, wood=("#a3917d", "#78644f", "#4e3f30")),
    }[season]

    def build():
        s, c = new_surface(W, HH)
        r = rng(2301)
        _grad(c, 120, 1150, [(0, S["sky"][0]), (0.6, S["sky"][1]), (1, S["sky"][2])])
        c.paint()
        for _ in range(9):                                   # soft summer clouds, each a few puffs
            x, y, k = r.uniform(-60, W + 60), r.uniform(300, 760), r.uniform(0.5, 1.2)
            for _ in range(7):
                ellipse(c, x + r.uniform(-110, 110) * k, y + r.uniform(-16, 14) * k, r.uniform(40, 90) * k, r.uniform(16, 34) * k)
                c.set_source_rgba(1, 1, 1, 0.16 if season != "winter" else 0.10)
                c.fill()
        for pts, col in (([(-60, 1010), (200, 930), (480, 985), (800, 905), (1140, 975)], S["hill"][0]),
                         ([(-60, 1080), (300, 1035), (640, 1075), (960, 1010), (1140, 1040)], S["hill"][1])):
            smooth_path(c, pts)
            c.line_to(1140, 1400)
            c.line_to(-60, 1400)
            c.close_path()
            c.set_source_rgba(*hexc(col))
            c.fill()
        if season == "winter":
            for _ in range(34):                              # bare trees
                x, h = r.choice((r.uniform(-20, 420), r.uniform(690, 1100))), r.uniform(70, 150)
                for k in range(7):
                    a = -math.pi / 2 + (k - 3) * 0.24 + r.uniform(-0.08, 0.08)
                    c.move_to(x, 1120)
                    c.curve_to(x, 1120 - h * 0.4, x + math.cos(a) * h * 0.3, 1120 - h * 0.6, x + math.cos(a) * h * 0.7, 1120 + math.sin(a) * h)
                    c.set_source_rgba(*hexc(S["tree"][k % 2])[:3], 0.6)
                    c.set_line_width(4 - 0.4 * abs(k - 3))
                    c.stroke()
        else:
            _blob_trees(c, r, 1080, S["tree"], 30, (34, 78))
        _grad(c, 1110, HH, [(0, S["g"][0]), (0.14, S["g"][1]), (0.45, S["g"][2]), (1, S["g"][3])])
        c.rectangle(0, 1112, W, HH)
        c.fill()
        for k in range(8):                                   # a wooden post and rail fence, a little way behind
            x = -50 + 168 * k
            for yy in (1128, 1166):
                c.move_to(x, yy + 3 * math.sin(k * 1.7))
                c.line_to(x + 168, yy + 3 * math.sin((k + 1) * 1.7))
                for dw, col in ((13, S["wood"][2]), (9, S["wood"][1]), (3.5, S["wood"][0])):
                    c.set_source_rgba(*hexc(col))
                    c.set_line_width(dw)
                    c.stroke_preserve()
                c.new_path()
        for k in range(8):
            x = -50 + 168 * k
            for dx, w_, col in ((0, 21, S["wood"][2]), (0, 17, S["wood"][1]), (-3.5, 6, S["wood"][0])):
                c.rectangle(x - w_ / 2 + dx, 1102 + (0 if w_ == 21 else 2), w_, 110)
                c.set_source_rgba(*hexc(col))
                c.fill()
            ellipse(c, x, 1213, 26, 6)
            c.set_source_rgba(*(hexc(S["g"][2])[:3]), 0.7)
            c.fill()
            if season == "winter":
                ellipse(c, x, 1101, 13, 6)
                c.set_source_rgba(1, 1, 1, 1)
                c.fill()
        for _ in range(150):                                 # light and dark patches, flatter with distance
            x, y = r.uniform(-40, W + 40), r.uniform(1215, HH)
            k = 0.35 + (y - 1215) / 560
            ellipse(c, x, y, r.uniform(50, 130) * k, r.uniform(6, 15) * k, r.uniform(-0.05, 0.05))
            c.set_source_rgba(*hexc(r.choice((S["g"][0], S["g"][2], S["g"][3])))[:3], 0.16)
            c.fill()
        if S["blade"]:
            for y0, y1, n, h, w_ in ((1190, 1330, 260, (10, 26), (2, 4)), (1330, 1460, 260, (20, 44), (4, 7)), (1500, HH + 40, 420, (50, 130), (7, 13))):
                for _ in range(n):
                    _blade(c, r.uniform(-20, W + 20), r.uniform(y0, y1), r.uniform(*h), r.uniform(-0.35, 0.35), r.uniform(*w_))
                    c.set_source_rgba(*mix(hexc(S["blade"][0]), hexc(S["blade"][1]), r.random())[:3], 0.65)
                    c.fill()
            for _ in range(44):                              # daisies (never yellow: the eggs are)
                x, y = r.uniform(0, W), r.choice((r.uniform(1240, 1330), r.uniform(1480, HH)))
                k = 0.25 + (y - 1200) / 700
                for q in range(8):
                    a = q * TAU / 8
                    ellipse(c, x + math.cos(a) * 9 * k, y + math.sin(a) * 6 * k, 6 * k, 3.4 * k, a)
                    c.set_source_rgba(1, 1, 0.98, 0.9)
                    c.fill()
                c.arc(x, y, 4 * k, 0, TAU)
                c.set_source_rgba(*hexc("#e6b24a" if season != "x" else "#ffffff"))
                c.fill()
        else:
            for _ in range(60):                              # a few dry stalks through the snow
                x, y = r.uniform(0, W), r.uniform(1260, HH)
                for q in range(3):
                    _blade(c, x + 5 * q, y, r.uniform(16, 46), r.uniform(-0.5, 0.5), 3)
                    c.set_source_rgba(*hexc("#b59b6b")[:3], 0.8)
                    c.fill()
        return s
    return _cached(("e023_pasture", season), build)


def front_grass(season="summer"):
    """A strip of grass (or snow) that covers the bottom of the hooves."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(2302)
        if season == "winter":
            for _ in range(90):
                x = r.uniform(-20, W + 20)
                ellipse(c, x, GROUND + 14 + r.uniform(-5, 9), r.uniform(26, 60), r.uniform(6, 11))
                c.set_source_rgba(*mix(hexc("#ffffff"), hexc("#e3ebf5"), r.random())[:3], 0.9)
                c.fill()
            return s
        cols = ("#a3cc62", "#6ba043") if season == "spring" else ("#93b852", "#628f3a")
        for _ in range(430):
            _blade(c, r.uniform(-20, W + 20), GROUND + r.uniform(8, 26), r.uniform(12, 38), r.uniform(-0.4, 0.4), r.uniform(4, 7))
            c.set_source_rgba(*mix(hexc(cols[0]), hexc(cols[1]), r.random())[:3], 0.92)
            c.fill()
        return s
    return _cached(("e023_front", season), build)


def soft_field(tone="day"):
    """The pasture far out of focus, for close-ups of the leg and the head."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(2303)
        _grad(c, 150, 1500, [(0, "#cfe6e6"), (0.35, "#e3eecb"), (0.5, "#c4dba0"), (1, "#8fb565")])
        c.paint()
        for _ in range(95):
            x, y = r.uniform(-80, W + 80), r.uniform(150, HH)
            k = r.uniform(30, 130)
            col = ("#ffffff", "#f7f2cf", "#d7e8b0") if y < 800 else ("#b6d384", "#7fa854", "#dcebb4", "#5f8c3e")
            g = cairo.RadialGradient(x, y, k * 0.55, x, y, k)
            cc = hexc(r.choice(col))
            g.add_color_stop_rgba(0, *cc[:3], 0.20)
            g.add_color_stop_rgba(1, *cc[:3], 0)
            c.set_source(g)
            c.arc(x, y, k, 0, TAU)
            c.fill()
        return s
    return _cached(("e023_soft", tone), build)


def coat_edge():
    """Very close: the front edge of the leg. Dense brown hair on the right, lying downwards, soft green light on the left."""
    def build():
        s, c = new_surface(W, HH)
        c.set_source_surface(soft_field(), 0, 0)
        c.paint()
        r = rng(2304)

        def edge(y):
            return 800 + 26 * math.sin(y / 210) - (y - 400) * 0.05
        c.move_to(edge(0) + 40, 0)
        for y in range(0, HH + 60, 60):
            c.line_to(edge(y) + 40, y)
        c.line_to(W + 20, HH)
        c.line_to(W + 20, 0)
        c.close_path()
        c.set_source_rgba(*hexc("#5c3617"))
        c.fill()
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for i in range(2600):
            d = r.random()
            x0 = lerp(W + 60, edge(0) + 10, d ** 0.7)
            y0 = r.uniform(-260, HH)
            x0 += edge(max(0, y0)) - edge(0)
            L = r.uniform(170, 330)
            lean = -r.uniform(14, 70) * (0.5 + d)
            col = mix(mix(hexc("#4a2a10"), hexc("#9a6531"), r.random()), hexc("#d9a263"), 0.55 * r.random() ** 3)
            c.move_to(x0, y0)
            c.curve_to(x0 - 4, y0 + L * 0.4, x0 + lean * 0.5, y0 + L * 0.75, x0 + lean, y0 + L)
            c.set_source_rgba(*col[:3], 0.8)
            c.set_line_width(r.uniform(2.5, 5.5))
            c.stroke()
        return s
    return _cached(("e023_edge",), build)


def stomach(sore=0):
    """Inside a horse's stomach: the pale, tough first part above, a ridge across, the red soft part that makes acid below."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(2305)
        _grad(c, CEIL - 80, RIDGE, [(0, "#e9c7ad"), (0.5, "#f1d6bd"), (1, "#eccbb0")])
        c.paint()
        for _ in range(26):                                  # wide soft folds of the first part
            x, y = r.uniform(-100, W + 100), r.uniform(CEIL, RIDGE - 40)
            L, h = r.uniform(160, 420), r.uniform(10, 24)
            for dy, col, a in ((h * 0.7, "#c9987c", 0.22), (0, "#fff0de", 0.30)):
                smooth_path(c, [(x - L / 2, y + dy), (x - L / 5, y + dy - h), (x + L / 5, y + dy + h * 0.5), (x + L / 2, y + dy - h * 0.3)])
                c.set_source_rgba(*hexc(col)[:3], a)
                c.set_line_width(h)
                c.set_line_cap(cairo.LINE_CAP_ROUND)
                c.stroke()

        def red(cc, d=0):
            cc.move_to(-20, ridge_y(-20) + d)
            for x in range(-20, W + 40, 20):
                cc.line_to(x, ridge_y(x) + d)
            cc.line_to(W + 20, HH)
            cc.line_to(-20, HH)
            cc.close_path()
        red(c, -22)
        c.set_source_rgba(*hexc("#b98468"))
        c.fill()
        red(c, -14)
        c.set_source_rgba(*hexc("#f3d9c2"))
        c.fill()
        red(c)
        _grad(c, RIDGE, HH, [(0, "#d9696a"), (0.3, "#c24f55"), (1, "#8f3038")])
        c.fill()
        c.save()
        red(c)
        c.clip()
        for _ in range(150):                                 # glistening velvet folds
            x, y = r.uniform(-40, W + 40), r.uniform(RIDGE, HH)
            w_ = r.uniform(40, 130)
            smooth_path(c, [(x - w_, y), (x - w_ * 0.3, y - 16), (x + w_ * 0.4, y + 10), (x + w_, y - 6)])
            c.set_source_rgba(*hexc(r.choice(("#f0a09a", "#8f2f3a", "#e27a78")))[:3], 0.28)
            c.set_line_width(r.uniform(8, 20))
            c.stroke()
        c.restore()
        c.move_to(-20, 0)                                    # the upper wall, cut open
        c.line_to(W + 20, 0)
        for x in range(W + 20, -40, -20):
            c.line_to(x, ceil_y(x))
        c.close_path()
        _grad(c, 120, CEIL, [(0, "#a94f4c"), (0.55, "#c67366"), (0.80, "#dd9a84"), (1, "#f0cdb2")])
        c.fill()
        for k, (off, col, lw) in enumerate(((0, "#a8685c", 6), (-34, "#c98a76", 4), (-120, "#8f403e", 5))):
            for x in range(-20, W + 40, 20):
                y = ceil_y(x) + off
                c.line_to(x, y) if x > -20 else c.move_to(x, y)
            c.set_source_rgba(*hexc(col)[:3], 0.7)
            c.set_line_width(lw)
            c.stroke()
        for _ in range(260):                                 # muscle strands in the cut wall
            x, y = r.uniform(-40, W), r.uniform(140, CEIL - 130)
            c.move_to(x, y)
            c.line_to(x + r.uniform(50, 130), y + r.uniform(-4, 4))
            c.set_source_rgba(*hexc(r.choice(("#8f403e", "#d98a7a")))[:3], 0.25)
            c.set_line_width(r.uniform(3, 8))
            c.stroke()
        if sore:                                             # where many have held on: raw red pits
            for i in range(34):
                x, y, k0 = r.uniform(0, W), r.uniform(CEIL + 30, RIDGE - 60), r.uniform(0.6, 1.25)
                for k, col, a in ((1.0, "#dc8f76", 0.55), (0.72, "#cc6a5c", 0.6), (0.45, "#b34a48", 0.55)):
                    pts = [(x + math.cos(j * TAU / 9) * 46 * k * k0 * r.uniform(0.75, 1.2), y + math.sin(j * TAU / 9) * 26 * k * k0 * r.uniform(0.75, 1.2))
                           for j in range(9)]
                    smooth_path(c, pts, closed=True)
                    c.set_source_rgba(*hexc(col)[:3], a)
                    c.fill()
        return s
    return _cached(("e023_stomach", sore), build)


def soil():
    """The ground cut open, only the top hand's width: short grass, dark loose earth, pale roots."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(2306)
        c.set_source_surface(soft_field(), 0, -330)
        c.paint()
        for _ in range(70):
            _blade(c, r.uniform(-40, W + 40), SOIL_TOP + 20, r.uniform(90, 300), r.uniform(-0.3, 0.3), r.uniform(18, 40))
            c.set_source_rgba(*hexc(r.choice(("#9cc163", "#7fa84c")))[:3], 0.40)
            c.fill()

        def top(x):
            return SOIL_TOP + 9 * math.sin(x / 120 + 1) + 4 * math.sin(x / 37)
        c.move_to(-20, HH)
        for x in range(-20, W + 40, 20):
            c.line_to(x, top(x))
        c.line_to(W + 20, HH)
        c.close_path()
        _grad(c, SOIL_TOP, HH, [(0, "#5d4029"), (0.12, "#7a5638"), (0.4, "#67472d"), (1, "#3f2a1a")])
        c.fill()
        for _ in range(520):                                 # crumbs, pebbles
            x = r.uniform(0, W)
            y = r.uniform(SOIL_TOP + 26, HH)
            ellipse(c, x, y, r.uniform(5, 24), r.uniform(4, 14), r.uniform(0, 3))
            c.set_source_rgba(*hexc(r.choice(("#8d6746", "#4b3220", "#a37c57", "#39261a")))[:3], r.uniform(0.25, 0.6))
            c.fill()
        for _ in range(34):                                  # roots
            x, y = r.uniform(0, W), SOIL_TOP + 10
            c.move_to(x, y)
            for _ in range(4):
                nx, ny = x + r.uniform(-46, 46), y + r.uniform(30, 90)
                c.curve_to(x, y + 22, nx, ny - 22, nx, ny)
                x, y = nx, ny
            c.set_source_rgba(*hexc("#d8c09a")[:3], 0.40)
            c.set_line_width(r.uniform(2, 4))
            c.stroke()
        for _ in range(260):
            x = r.uniform(-20, W + 20)
            _blade(c, x, top(x) + 12, r.uniform(26, 96), r.uniform(-0.45, 0.45), r.uniform(6, 13))
            c.set_source_rgba(*mix(hexc("#9ccb5e"), hexc("#5f8f3a"), r.random())[:3], 0.95)
            c.fill()
        return s
    return _cached(("e023_soil",), build)


def lawn(gb):
    """Spring grass at ground level: soft field behind, the ground (line y = gb) running down towards the viewer."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(2311)
        c.set_source_surface(soft_field(), 0, -330)
        c.paint()
        for _ in range(90):
            _blade(c, r.uniform(-40, W + 40), gb + 10, r.uniform(90, 280), r.uniform(-0.3, 0.3), r.uniform(16, 36))
            c.set_source_rgba(*hexc(r.choice(("#9cc163", "#7fa84c")))[:3], 0.40)
            c.fill()
        _grad(c, gb - 40, HH, [(0, "#7fb04a"), (0.2, "#6a9a3e"), (1, "#44702a")])
        c.rectangle(0, gb - 12, W, HH)
        c.fill()
        for i in range(900):
            y = gb + (HH - gb) * (i / 900) ** 1.3
            k = 0.5 + 1.1 * (y - gb) / (HH - gb)
            _blade(c, r.uniform(-40, W + 40), y + 30 * k, r.uniform(40, 110) * k, r.uniform(-0.45, 0.45), r.uniform(7, 14) * k)
            c.set_source_rgba(*mix(hexc("#95c457"), hexc("#4f7f30"), r.random())[:3], 0.55)
            c.fill()
        return s
    return _cached(("e023_lawn", gb), build)


def lawn_front(gb):
    """The blades in front of whatever stands on the ground line."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(2312)
        for _ in range(230):
            _blade(c, r.uniform(-30, W + 30), gb + r.uniform(26, 60), r.uniform(44, 96), r.uniform(-0.45, 0.45), r.uniform(7, 14))
            c.set_source_rgba(*mix(hexc("#9ccb5e"), hexc("#5f8f3a"), r.random())[:3], 0.97)
            c.fill()
        return s
    return _cached(("e023_lawn_front", gb), build)
