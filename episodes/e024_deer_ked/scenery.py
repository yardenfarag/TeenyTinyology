"""Backgrounds of episode 024 (all painted in code, cached).

wood_edge(season)  the edge of a wood in the Tuscan hills, ground line at EDGE_GROUND. season: late (late summer) | winter
fur(season)        a red deer's coat at a deer ked's scale (about 90 px per mm): late = red-brown, winter = grey-brown
fur_front(c, ...)  a few hairs that pass OVER the ked, drawn per frame
twig_back()        soft out-of-focus leaves and light behind a twig (macro); twig(c, t, ...) the stem she sits on; bud(c, ...) its buds
ground(season)     earth and the edges of two fallen leaves at the ked's scale (about 120 px per mm, so a leaf is far bigger than the
                   frame), the landing place at LAND; grass(c, ...) a fine blade growing out of the frame; snow, sunshine, daylight
"""
import math

import cairo

from engine.backgrounds import HH, _blob_trees, _cached, _grad, _grass_blades
from engine.core import TAU, W, ellipse, hexc, lerp, mix, new_surface, rng, smooth_path

EDGE_GROUND = 1400
LAND = (540, 1120)


def _hill(c, pts, stops, a=1.0):
    c.move_to(-40, HH)
    c.line_to(-40, pts[0][1])
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        c.curve_to((x0 + x1) / 2, y0, (x0 + x1) / 2, y1, x1, y1)
    c.line_to(W + 40, HH)
    c.close_path()
    _grad(c, min(p[1] for p in pts), max(p[1] for p in pts) + 240, stops)
    c.fill()


def _cypress(c, x, y, h, col):
    c.move_to(x, y - h)
    c.curve_to(x + h * 0.13, y - h * 0.6, x + h * 0.13, y - h * 0.2, x + h * 0.04, y)
    c.line_to(x - h * 0.04, y)
    c.curve_to(x - h * 0.13, y - h * 0.2, x - h * 0.13, y - h * 0.6, x, y - h)
    c.set_source_rgba(*hexc(col)[:3], 0.9)
    c.fill()


def _oak(c, r, x, y, h, cols, bare=False, trunk="#5f4a36", lean=0.0):
    """An oak: a real forked trunk and clumps of leaves, lit from the upper left."""
    c.set_line_cap(cairo.LINE_CAP_ROUND)

    def branch(px, py, a, ln, w, depth):
        qx, qy = px + math.cos(a) * ln, py + math.sin(a) * ln
        for ww, col, off in ((w, trunk, 0), (w * 0.3, "#8a7054", -w * 0.22)):
            c.move_to(px + off, py)
            c.curve_to(px + off + math.cos(a + 0.25) * ln * 0.4, py + math.sin(a + 0.25) * ln * 0.4, qx + off - math.cos(a) * ln * 0.2, qy - math.sin(a) * ln * 0.2, qx + off, qy)
            c.set_source_rgba(*hexc(col)[:3], 1)
            c.set_line_width(max(1.5, ww))
            c.stroke()
        tips.append((qx, qy, depth))
        if depth < (5 if bare else 3):
            for k in range(2 + (depth < 2)):
                branch(qx, qy, a + r.uniform(-0.75, 0.75), ln * r.uniform(0.6, 0.8), w * 0.62, depth + 1)
    tips = []
    branch(x, y, -math.pi / 2 + lean, h * 0.36, h * 0.085, 0)
    clumps = [t for t in tips if t[2] >= 1]
    if bare:                                                 # oaks keep a few brown leaves in winter
        for qx, qy, _ in clumps:
            for _ in range(2):
                ellipse(c, qx + r.uniform(-18, 18), qy + r.uniform(-14, 14), r.uniform(4, 8), r.uniform(3, 5), r.uniform(0, 3))
                c.set_source_rgba(*hexc(r.choice(("#a8713e", "#8d5a30", "#b98a55")))[:3], 0.7)
                c.fill()
        return
    for shade_, dx, dy, k in ((0, 10, 16, 1.0), (1, 0, 0, 0.92), (2, -12, -14, 0.62)):
        for qx, qy, _ in clumps:
            for _ in range(5):
                ellipse(c, qx + dx + r.uniform(-0.13, 0.13) * h, qy + dy + r.uniform(-0.11, 0.09) * h, r.uniform(0.05, 0.10) * h * k,
                        r.uniform(0.04, 0.07) * h * k, r.uniform(0, 3))
                c.set_source_rgba(*hexc(cols[shade_])[:3], (0.85, 0.75, 0.55)[shade_])
                c.fill()


def wood_edge(season="late", seed=241):
    S = {
        "late": dict(sky=("#fbe7bd", "#f1ecce", "#dfe8cf"), far=("#a9bfb4", "#c3d0b6"), mid=("#9db27e", "#c2bf86"), oak=("#4d6b35", "#6b8a42", "#a3b45a"),
                     near=("#d9c47c", "#c2ab62", "#8d8144", "#55502c"), blades=("#d8be74", "#a79a52"), low=("#b9a75a", "#7b7c3c")),
        "winter": dict(sky=("#cfd9e4", "#e8e4e0", "#f2e6d6"), far=("#b4c2cc", "#ccd3d4"), mid=("#a6a893", "#b9b29a"), oak=None,
                       near=("#c0b391", "#a69873", "#75694c", "#463d2b"), blades=("#c4b489", "#95865c"), low=("#a89a6f", "#776c4a")),
    }[season]

    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, 1180, [(0, S["sky"][0]), (0.6, S["sky"][1]), (1, S["sky"][2])])
        c.paint()
        g = cairo.RadialGradient(250, 480, 0, 250, 480, 760)
        g.add_color_stop_rgba(0, 1, 0.96, 0.82, 0.95 if season == "late" else 0.6)
        g.add_color_stop_rgba(1, 1, 0.96, 0.82, 0)
        c.set_source(g)
        c.paint()
        for _ in range(12):
            ellipse(c, r.uniform(-100, W + 100), r.uniform(240, 760), r.uniform(90, 240), r.uniform(7, 18))
            c.set_source_rgba(1, 1, 1, r.uniform(0.15, 0.35))
            c.fill()
        _hill(c, [(-40, 985), (200, 905), (430, 975), (700, 890), (930, 960), (1120, 915)], [(0, S["far"][0]), (1, S["far"][1])])
        _hill(c, [(-40, 1095), (240, 1035), (560, 1090), (860, 1015), (1120, 1075)], [(0, S["mid"][0]), (1, S["mid"][1])])
        for x, y, h in ((418, 1072, 70), (448, 1078, 92), (476, 1082, 64), (648, 1072, 78)):
            _cypress(c, x, y, h, "#5f7a5c" if season == "late" else "#6c7d70")
        for _ in range(26):                                  # far hedges
            x = r.uniform(-20, W + 20)
            ellipse(c, x, r.uniform(1086, 1112), r.uniform(24, 54), r.uniform(12, 22))
            c.set_source_rgba(*(hexc("#7e9660") if season == "late" else hexc("#9a967e"))[:3], 0.6)
            c.fill()
        _hill(c, [(-40, 1150), (300, 1132), (640, 1150), (1120, 1128)], [(0, S["near"][0]), (0.5, S["near"][1])])
        # the wood stands on both sides, open in the middle
        trees = [(40, 1210, 620, 0.04), (-70, 1245, 760, 0.10), (985, 1205, 600, -0.05), (1120, 1250, 800, -0.10), (190, 1180, 330, 0.0), (872, 1178, 300, 0.02)]
        for x, y, h, lean in sorted(trees, key=lambda q: q[1]):
            _oak(c, r, x, y, h, S["oak"], season == "winter", lean=lean, trunk="#5f4a36" if season == "late" else "#6f6255")
        for _ in range(60):                                  # shrubs at the foot of the trees
            x = r.choice((r.uniform(-40, 250), r.uniform(840, W + 40)))
            ellipse(c, x, r.uniform(1200, 1258), r.uniform(22, 56), r.uniform(16, 34), r.uniform(-0.3, 0.3))
            c.set_source_rgba(*mix(hexc("#5f7a3c"), hexc("#93a052"), r.random())[:3] if season == "late" else mix(hexc("#7d6a4e"), hexc("#a08a66"), r.random())[:3], 0.65)
            c.fill()
        c.rectangle(0, 1238, W, HH)
        _grad(c, 1238, HH, [(0, S["near"][0]), (0.18, S["near"][1]), (0.55, S["near"][2]), (1, S["near"][3])])
        c.fill()
        _grass_blades(c, r, 1232, 1262, 170, S["blades"], (16, 40), (2, 4), 0.9)
        for _ in range(150):                                 # dry and green patches, shade under the trees
            x, y = r.uniform(-40, W + 40), r.uniform(1260, HH)
            k = 0.4 + (y - 1240) / 500
            ellipse(c, x, y, r.uniform(26, 90) * k, r.uniform(5, 14) * k, r.uniform(-0.1, 0.1))
            c.set_source_rgba(*hexc(r.choice(S["low"] + S["blades"]))[:3], 0.28)
            c.fill()
        _grass_blades(c, r, 1290, 1400, 240, S["blades"], (18, 52), (3, 5), 0.75)
        _grass_blades(c, r, 1470, HH + 40, 260, S["low"], (46, 130), (5, 10), 0.85)
        if season == "late":
            for _ in range(30):                              # a few late flowers
                x, y = r.uniform(0, W), r.uniform(1480, HH)
                hh = r.uniform(50, 100)
                c.move_to(x, y)
                c.line_to(x + 5, y - hh)
                c.set_source_rgba(*hexc("#7b7c3c")[:3], 0.9)
                c.set_line_width(3)
                c.stroke()
                for q in range(6):
                    ellipse(c, x + 5 + 8 * math.cos(q * TAU / 6), y - hh + 6 * math.sin(q * TAU / 6), 6, 4, q)
                    c.set_source_rgba(*hexc("#f3ead2" if int(x) % 2 else "#c9a3cf"))
                    c.fill()
                ellipse(c, x + 5, y - hh, 4, 3)
                c.set_source_rgba(*hexc("#d89a32"))
                c.fill()
        else:
            for _ in range(170):                             # fallen oak leaves
                x, y = r.uniform(0, W), r.uniform(1270, HH)
                k = 0.5 + (y - 1240) / 480
                ellipse(c, x, y, 9 * k, 4 * k, r.uniform(0, 3))
                c.set_source_rgba(*hexc(r.choice(("#9a6234", "#b98148", "#7d4d2a")))[:3], 0.75)
                c.fill()
        return s
    return _cached(("e024_edge", season, seed), build)


# ================================================================ inside the coat
FUR_COLS = {"late": (("#6d3a1e", "#7d4523", "#5f3219"), ("#a35f33", "#b06a3a", "#93532b"), ("#c98450", "#d9995f", "#bd7743"), "#4a2410"),
            "winter": (("#5a4838", "#675342", "#4d3d30"), ("#85705a", "#927c64", "#786450"), ("#aa957a", "#b9a58a", "#9c876d"), "#352a20")}


def _hair(c, pts, w, col, deep):
    for ww, cc, dx in ((w + 4, mix(hexc(col), hexc(deep), 0.75), 0), (w, hexc(col), 0), (w * 0.28, mix(hexc(col), hexc("#ffeccb"), 0.5), -w * 0.2)):
        c.move_to(pts[0] + dx, pts[1])
        c.curve_to(pts[2] + dx, pts[3], pts[4] + dx, pts[5], pts[6] + dx, pts[7])
        c.set_source_rgba(*cc[:3], 1)
        c.set_line_width(ww)
        c.stroke()


FUR_H = HH + 900


def fur(season="late", seed=242):
    """Taller than the frame so she can climb: draw it with an offset."""
    cols = FUR_COLS[season]

    def build():
        s, c = new_surface(W, FUR_H)
        r = rng(seed)
        c.set_source_rgba(*hexc(cols[3]))
        c.paint()
        for _ in range(60):                                  # glimpses of skin
            ellipse(c, r.uniform(0, W), r.uniform(0, FUR_H), r.uniform(30, 90), r.uniform(50, 130), r.uniform(-0.3, 0.3))
            c.set_source_rgba(*hexc("#b0785c")[:3], 0.35)
            c.fill()
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for (n, w0, w1), cc in zip(((330, 9, 13), (300, 10, 15), (130, 10, 15)), cols[:3]):
            for _ in range(n):
                x, y = r.uniform(-160, W + 160), r.uniform(-300, FUR_H)
                L, dx = r.uniform(360, 760), r.uniform(-60, 110)
                _hair(c, (x, y, x + dx * 0.15, y + L * 0.35, x + dx * 0.7, y + L * 0.7, x + dx, y + L), r.uniform(w0, w1), r.choice(cc), cols[3])
        return s
    return _cached(("e024_fur", season, seed), build)


def fur_shade(c, x=540, y=1000, a=0.5):
    """A warm pool of light where she is, dark toward the edges."""
    g = cairo.RadialGradient(x, y, 230, x, y, 1080)
    g.add_color_stop_rgba(0, 0.12, 0.05, 0.02, 0)
    g.add_color_stop_rgba(1, 0.12, 0.05, 0.02, a)
    c.set_source(g)
    c.paint()


def fur_front(c, t, hairs, season="late", part=0.0, seed=243):
    """Hairs in front of her: [(x, y top, length, lean), ...] in scene coords. They bend away a little and sway."""
    cols = FUR_COLS[season]
    r = rng(seed)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i, (x, y, L, dx) in enumerate(hairs):
        sw = 7 * math.sin(t * 1.1 + i * 1.7)
        _hair(c, (x, y, x + dx * 0.15 + sw * 0.3, y + L * 0.35, x + dx * 0.7 + sw, y + L * 0.7, x + dx + sw * 1.6, y + L), r.uniform(11, 15),
              r.choice(cols[2] + cols[1]), cols[3])


def one_hair(c, pts, w):
    """A single pale hair (two control points between its ends), to show a foot holding it."""
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    _hair(c, pts, w, "#f6cf9c", FUR_COLS["late"][3])


# ================================================================ the twig
def twig_back(seed=244):
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, HH, [(0, "#f6e9c0"), (0.45, "#d7d79a"), (0.75, "#a3ac66"), (1, "#6f7c45")])
        c.paint()
        for _ in range(70):
            x, y, q = r.uniform(-60, W + 60), r.uniform(0, HH), r.uniform(50, 170)
            g = cairo.RadialGradient(x, y, 0, x, y, q)
            col = mix(hexc("#fff3c8"), hexc("#8ea056"), min(1, max(0, (y / HH) * 1.1 + r.uniform(-0.3, 0.3))))
            a = r.uniform(0.15, 0.42)
            g.add_color_stop_rgba(0, *col[:3], a)
            g.add_color_stop_rgba(0.8, *col[:3], a * 0.75)
            g.add_color_stop_rgba(1, *col[:3], 0)
            c.set_source(g)
            c.arc(x, y, q, 0, TAU)
            c.fill()
        n = 54                                               # two huge leaves far behind, out of focus: painted tiny, scaled up
        tiny, q = new_surface(n, int(n * HH / W))
        for pts, col, vein in (([(30, -4), (24, 16), (31, 33), (44, 40), (62, 36), (62, -4)], "#88a04a", ((58, -4), (36, 34))),
                               ([(-6, 62), (12, 66), (21, 80), (18, 96), (4, 112), (-6, 112)], "#5f7a38", ((-4, 70), (14, 106)))):
            for k in range(10):
                f = 1 + 0.02 * (k - 5)
                cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
                smooth_path(q, [(cx + (x - cx) * f, cy + (y - cy) * f) for x, y in pts], closed=True)
                q.set_source_rgba(*hexc(col)[:3], 0.16)
                q.fill()
            q.move_to(*vein[0])
            q.line_to(*vein[1])
            q.set_source_rgba(*hexc("#c3cf86")[:3], 0.4)
            q.set_line_width(2.2)
            q.stroke()
        c.save()
        c.scale(W / n, W / n)
        c.set_source_surface(tiny, 0, 0)
        c.get_source().set_filter(cairo.FILTER_BILINEAR)
        c.paint()
        c.restore()
        return s
    return _cached(("e024_twig", seed), build)


def bud(c, x, y, s, ang):
    """A leaf bud about as long as she is (3-4 mm): smooth, pointed, a few thin overlapping scales; its foot at (x, y)."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)

    def shape():
        c.move_to(-58, 4)
        c.curve_to(-96, -110, -62, -270, 0, -370)
        c.curve_to(62, -270, 96, -110, 58, 4)
        c.close_path()
    ellipse(c, 0, 6, 74, 24)
    c.set_source_rgba(*hexc("#6a4c30"))
    c.fill_preserve()
    c.set_source_rgba(*hexc("#3f2c1c"))
    c.set_line_width(5)
    c.stroke()
    shape()
    g = cairo.LinearGradient(-84, 0, 88, 0)
    for u, col in ((0, "#b98d56"), (0.38, "#a3713f"), (1, "#5d3a20")):
        g.add_color_stop_rgba(u, *hexc(col))
    c.set_source(g)
    c.fill_preserve()
    c.save()
    c.clip()
    for k, (y0, y1, m) in enumerate(((-250, -60, 1), (-190, 10, -1), (-110, 60, 1), (-50, 90, -1))):      # each scale wraps half round the bud
        c.move_to(-m * 100, y1)
        c.curve_to(-m * 70, y0 + 60, -m * 10, y0, m * 18, y0 - 34)
        c.curve_to(m * 50, y0 + 20, m * 84, y0 + 80, m * 100, y1 + 40)
        c.line_to(m * 100, 120)
        c.line_to(-m * 100, 120)
        c.close_path()
        c.set_source_rgba(*hexc(("#a97a46", "#98683a", "#a3743f", "#8d5f34")[k])[:3], 0.55)
        c.fill_preserve()
        c.set_source_rgba(*hexc("#432a17")[:3], 0.7)
        c.set_line_width(3.5)
        c.stroke()
    c.move_to(-46, -40)
    c.curve_to(-66, -130, -42, -240, -8, -320)
    c.set_source_rgba(1, 0.92, 0.74, 0.35)
    c.set_line_width(12)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.stroke()
    c.restore()
    shape()
    c.set_source_rgba(*hexc("#3a2414"))
    c.set_line_width(6)
    c.stroke()
    c.restore()


def lichen(c, x, y):
    """A crust of grey-green lichen on the bark."""
    r = rng(249)
    for k in range(46):
        a, d = r.uniform(0, TAU), math.sqrt(r.random())
        ellipse(c, x + math.cos(a) * 46 * d, y + math.sin(a) * 120 * d, r.uniform(9, 22), r.uniform(8, 18), r.uniform(0, 3))
        c.set_source_rgba(*hexc(r.choice(("#b9c4a0", "#a7b58e", "#cdd4b6")))[:3], 0.75)
        c.fill_preserve()
        c.set_source_rgba(*hexc("#6f7c5c")[:3], 0.35)
        c.set_line_width(2)
        c.stroke()


TWIG = 305                      # half the width of the branch she sits on: all six feet stand on bark


def _twig_bark(x, seed=245):
    def edge(y, m):
        return x + m * (TWIG + 9 * math.sin(y * 0.0052 + m) + 5 * math.sin(y * 0.017 + 2 * m))

    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)

        def shape():
            ys = range(-60, HH + 90, 50)
            smooth_path(c, [(edge(y, -1), y) for y in ys] + [(edge(y, 1), y) for y in reversed(ys)], closed=True)
        shape()
        g = cairo.LinearGradient(x - TWIG, 0, x + TWIG, 0)
        for u, col in ((0, "#8d7a5e"), (0.14, "#b7a382"), (0.36, "#d3c19e"), (0.62, "#b9a584"), (0.86, "#8a765a"), (1, "#5f4e3a")):
            g.add_color_stop_rgba(u, *hexc(col))
        c.set_source(g)
        c.fill()
        c.save()
        shape()
        c.clip()
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for _ in range(46):                                  # broad soft patches
            px, py = x + r.uniform(-1, 1) * TWIG, r.uniform(0, HH)
            ellipse(c, px, py, r.uniform(26, 80), r.uniform(60, 190), 0)
            c.set_source_rgba(*hexc(r.choice(("#e6d7b6", "#9c8867", "#a9a07c")))[:3], 0.13)
            c.fill()
        for _ in range(130):                                 # long fine seams that follow the branch
            u, y, L = r.uniform(-0.97, 0.97), r.uniform(-100, HH), r.uniform(70, 330)
            px, d = x + u * TWIG, r.uniform(-9, 9)
            for o, col, a, w in ((2.5, "#f0e4c6", 0.4, 0.8), (0, "#5c4932", 0.5, 1.0)):
                c.move_to(px + o, y)
                c.curve_to(px + d + o, y + L * 0.3, px - d + o, y + L * 0.7, px + d * 0.4 + o, y + L)
                c.set_source_rgba(*hexc(col)[:3], a)
                c.set_line_width(w * r.uniform(1.8, 4.2))
                c.stroke()
        for _ in range(34):                                  # breathing pores: small raised lips
            px, py, q = x + r.uniform(-0.9, 0.9) * TWIG, r.uniform(0, HH), r.uniform(9, 17)
            ellipse(c, px, py + 2, q, q * 0.5, 0)
            c.set_source_rgba(*hexc("#6b563c")[:3], 0.6)
            c.fill()
            ellipse(c, px, py, q * 0.86, q * 0.34, 0)
            c.set_source_rgba(*hexc("#ead9b4")[:3], 0.85)
            c.fill()
        c.restore()
        shape()
        c.set_source_rgba(*hexc("#4a3826"))
        c.set_line_width(6)
        c.stroke()
        return s
    return _cached(("e024_twig_bark", x, seed), build)


def twig(c, t, x=540, shade=0.0):
    """The young branch she sits on, about as thick as she is wide with her legs out, swaying a little. shade: something
    big comes between it and the light, from the right. Returns the sway at height y as a function."""
    def sway(y):
        return 7 * math.sin(t * 1.3)
    c.save()
    c.translate(sway(0), 0)
    c.set_source_surface(_twig_bark(x), 0, 0)
    c.paint()
    if shade > 0:
        edge_ = lerp(x + 2.2 * TWIG, x - 0.5 * TWIG, shade)
        g = cairo.LinearGradient(edge_, 0, edge_ + 420, 0)
        g.add_color_stop_rgba(0, 0.10, 0.07, 0.05, 0)
        g.add_color_stop_rgba(1, 0.10, 0.07, 0.05, 0.66)
        c.set_source(g)
        c.mask_surface(_twig_bark(x), 0, 0)
    c.restore()
    return sway


def oak_leaf(c, x, y, L, ang, cols=("#7f9444", "#a9b860", "#4f6029"), a=1.0):
    """A lobed oak leaf, stalk at (x, y), pointing along ang."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(L / 100, L / 100)
    up = [(0, -2), (14, -9), (21, -20), (31, -14), (38, -27), (51, -19), (58, -31), (70, -20), (80, -22), (90, -10), (100, 0)]
    pts = up + [(px, -py) for px, py in reversed(up[:-1])]
    smooth_path(c, pts, closed=True)
    c.set_source_rgba(*hexc(cols[0])[:3], a)
    c.fill_preserve()
    c.set_source_rgba(*hexc(cols[2])[:3], a)
    c.set_line_width(1.2)
    c.stroke()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for p, q, w in [((-14, 0), (97, 0), 1.6)] + [((u, 0), (u + 17, m * 17), 0.8) for u in (14, 32, 50, 66) for m in (-1, 1)]:
        c.move_to(*p)
        c.line_to(*q)
        c.set_source_rgba(*hexc(cols[1])[:3], a)
        c.set_line_width(w)
        c.stroke()
    c.restore()


# ================================================================ the ground
def ground(season="winter", seed=246):
    """Fallen oak leaves and crumbs of earth from just above; a clear hollow at LAND."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, HH, [(0, "#5f4730"), (1, "#38281a")])
        c.paint()
        for _ in range(520):
            ellipse(c, r.uniform(0, W), r.uniform(0, HH), r.uniform(8, 34), r.uniform(6, 22), r.uniform(0, 3))
            c.set_source_rgba(*hexc(r.choice(("#4a3522", "#6d5238", "#82664a", "#2f2116")))[:3], 0.55)
            c.fill()
        for pts, tip, cols in (
                ([(-80, 560), (90, 610), (210, 700), (330, 690), (420, 610), (540, 600), (650, 660), (760, 640), (850, 540), (980, 520), (1160, 560), (1160, -80), (-80, -80)],
                 ((1120, -160), (250, 640)), ("#9a6538", "#d3a56e", "#4d2f18")),
                ([(-80, 1760), (70, 1700), (150, 1600), (290, 1560), (400, 1620), (520, 1660), (640, 1600), (780, 1580), (880, 1650), (1000, 1630), (1160, 1560), (1160, 2300), (-80, 2300)],
                 ((-60, 2330), (840, 1610)), ("#a9713f", "#ddb27a", "#54351c"))):
            def edge(dx=0, dy=0, pts=pts):
                smooth_path(c, [(x + dx, y + dy) for x, y in pts], closed=True)
            for k in range(6):                               # soft shadow on the earth
                edge(6, 8 + 7 * k)
                c.set_source_rgba(0.07, 0.04, 0.02, 0.13)
                c.fill()
            edge()
            c.set_source_rgba(*hexc(cols[0]))
            c.fill_preserve()
            c.save()
            c.clip()
            for _ in range(420):                             # mottled, dry
                ellipse(c, r.uniform(-40, W + 40), r.uniform(-60, HH + 60), r.uniform(20, 90), r.uniform(14, 60), r.uniform(0, 3))
                c.set_source_rgba(*hexc(r.choice(("#8a5730", "#b07a46", "#7a4a28", "#c08d56")))[:3], 0.16)
                c.fill()
            for _ in range(14):                              # big soft patches, darker and lighter
                px, py, q = r.uniform(0, W), r.uniform(0, HH), r.uniform(160, 360)
                g = cairo.RadialGradient(px, py, 0, px, py, q)
                cc = hexc(r.choice(("#5a3318", "#d9a468", "#6d3f1f")))
                g.add_color_stop_rgba(0, *cc[:3], 0.34)
                g.add_color_stop_rgba(1, *cc[:3], 0)
                c.set_source(g)
                c.paint()
            (ax, ay), (bx, by) = tip                         # a curved midrib, a few curving side veins, and the fine net between them
            L = math.hypot(bx - ax, by - ay)
            ux, uy = (bx - ax) / L, (by - ay) / L
            bend = lambda u: (lerp(ax, bx, u) - uy * 90 * math.sin(math.pi * u), lerp(ay, by, u) + ux * 90 * math.sin(math.pi * u))
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.set_line_join(cairo.LINE_JOIN_ROUND)
            for _ in range(1500):                            # small irregular cells
                x, y, q, a0 = r.uniform(-40, W + 40), r.uniform(-60, HH + 60), r.uniform(13, 26), r.uniform(0, 1)
                for j in range(7):
                    a = a0 + j * TAU / 6
                    (c.line_to if j else c.move_to)(x + q * math.cos(a), y + q * 0.8 * math.sin(a))
                c.set_source_rgba(*hexc(cols[2] if r.random() < 0.6 else cols[1])[:3], 0.15)
                c.set_line_width(2)
                c.stroke()

            def vein(p0, dx, dy, ln, w0, depth):
                a = math.atan2(dy, dx)
                pts_, (x, y) = [p0], p0
                turn = r.uniform(-0.10, 0.10)
                for j in range(9):
                    a += turn + r.uniform(-0.07, 0.07)
                    x, y = x + math.cos(a) * ln / 9, y + math.sin(a) * ln / 9
                    pts_.append((x, y))
                for extra, col, o in ((5, cols[2], 3), (0, cols[1], 0)):      # the whole shadow first, then the whole vein: no beads
                    for j, (p, q) in enumerate(zip(pts_, pts_[1:])):
                        c.move_to(p[0], p[1] + o)
                        c.line_to(q[0], q[1] + o)
                        c.set_source_rgba(*hexc(col))
                        c.set_line_width(w0 * (1 - 0.75 * j / 9) + extra)
                        c.stroke()
                for j, q in enumerate(pts_[1:]):
                    w = w0 * (1 - 0.75 * j / 9)
                    if depth and j in (2, 4, 6):
                        m = 1 if j % 4 else -1
                        vein(q, math.cos(a + m * 0.9), math.sin(a + m * 0.9), ln * 0.35, w * 0.5, 0)
            for u in (0.30, 0.62, 0.90):
                px, py = bend(u)
                for m in (-1, 1):
                    vein((px, py), ux * 0.72 - m * uy * r.uniform(0.5, 0.9), uy * 0.72 + m * ux * r.uniform(0.5, 0.9), r.uniform(560, 760), 13, 1)
            mid = [bend(i / 30) for i in range(31)]
            for k, extra, col, o in ((1, 9, cols[2], 5), (1, 0, cols[1], 0), (0.25, 0, "#f3d8a8", -5)):
                for j, (p, q) in enumerate(zip(mid, mid[1:])):
                    c.move_to(p[0], p[1] + o)
                    c.line_to(q[0], q[1] + o)
                    c.set_source_rgba(*hexc(col))
                    c.set_line_width(lerp(40, 12, j / 29) * k + extra)
                    c.stroke()
            c.restore()
            edge()
            c.set_source_rgba(*hexc(cols[2]))
            c.set_line_width(7)
            c.stroke()
        g = cairo.RadialGradient(*LAND, 80, *LAND, 520)
        g.add_color_stop_rgba(0, *hexc("#6a4e34")[:3], 0.85)
        g.add_color_stop_rgba(0.5, *hexc("#5d4530")[:3], 0.5)
        g.add_color_stop_rgba(1, *hexc("#4a3421")[:3], 0)
        c.set_source(g)
        c.paint()
        for _ in range(240):
            a, d = r.uniform(0, TAU), math.sqrt(r.random())
            ellipse(c, LAND[0] + math.cos(a) * 420 * d, LAND[1] + math.sin(a) * 400 * d, r.uniform(5, 20), r.uniform(4, 13), r.uniform(0, 3))
            c.set_source_rgba(*hexc(r.choice(("#7d6046", "#4a3522", "#94765a", "#3a2919")))[:3], 0.65)
            c.fill()
        if season == "winter":
            for _ in range(260):                             # a little frost on the edges
                x, y = r.uniform(0, W), r.uniform(0, HH)
                c.arc(x, y, r.uniform(1.5, 4), 0, TAU)
                c.set_source_rgba(0.93, 0.97, 1, r.uniform(0.3, 0.8))
                c.fill()
        return s
    return _cached(("e024_ground", season, seed), build)


def grass(c, x, y, w, lean, k, t):
    """One fine blade of grass at this scale: as thick as her leg is long, and it leaves the top of the frame."""
    if k <= 0.01:
        return
    H = 1750 * k
    b = 34 * math.sin(t * 1.3)
    tx_, ty_ = x + (lean + b) * k, y - H
    mx, my = x + lean * 0.12 * k, y - H * 0.55

    def blade(q):
        c.move_to(x - w * 0.5 * q, y)
        c.curve_to(x - w * 0.55 * q, y - H * 0.3, mx - w * 0.5 * q, my, tx_, ty_)
        c.curve_to(mx + w * 0.5 * q, my, x + w * 0.55 * q, y - H * 0.3, x + w * 0.5 * q, y)
        c.close_path()
    blade(1)
    g = cairo.LinearGradient(x - w / 2, 0, x + w / 2, 0)
    for u, col in ((0, "#b4c96a"), (0.45, "#8bab4b"), (1, "#5f7f32")):
        g.add_color_stop_rgba(u, *hexc(col))
    c.set_source(g)
    c.fill_preserve()
    c.set_source_rgba(*hexc("#3f5a24"))
    c.set_line_width(3.5)
    c.stroke()
    c.save()
    blade(1)
    c.clip()
    for dx in (-0.26, 0.0, 0.26):
        c.move_to(x + dx * w, y)
        c.curve_to(x + dx * w, y - H * 0.3, mx + dx * w * 0.9, my, tx_, ty_)
        c.set_source_rgba(*hexc("#dbe79c" if dx else "#4d6a28")[:3], 0.5)
        c.set_line_width(3)
        c.stroke()
    c.restore()
    r = rng(int(x) + 7)                                      # crumbs of earth round its foot
    for _ in range(16):
        ellipse(c, x + r.uniform(-1.1, 1.1) * w, y + r.uniform(-10, 14), r.uniform(9, 22), r.uniform(7, 14), r.uniform(0, 3))
        c.set_source_rgba(*hexc(r.choice(("#4a3522", "#5d4530", "#6d5238", "#3a2919")))[:3], 1)
        c.fill()


def foliage(c, x, y, rx, ry, seed=247):
    """A clump of oak leaves, same paint as the trees."""
    r = rng(seed)
    for cols, n, k in (("#4d6b35", 26, 1.0), ("#6b8a42", 24, 0.9), ("#a3b45a", 12, 0.7)):
        for _ in range(n):
            a, d = r.uniform(0, TAU), math.sqrt(r.random()) * k
            ellipse(c, x + math.cos(a) * rx * d, y + math.sin(a) * ry * d, r.uniform(26, 46), r.uniform(20, 34), r.uniform(0, 3))
            c.set_source_rgba(*hexc(cols)[:3], 0.8 if k > 0.8 else 0.5)
            c.fill()


def snow(c, t, n, a, seed=248):
    """A light, slow snowfall."""
    r = rng(seed)
    for i in range(n):
        x, y, v, q = r.uniform(-60, W + 60), r.uniform(0, HH), r.uniform(60, 130), r.uniform(3, 8)
        yy = (y + v * t) % (HH + 40) - 20
        xx = x + 26 * math.sin(t * 0.9 + i) + 12 * math.sin(yy * 0.01)
        c.arc(xx, yy, q, 0, TAU)
        c.set_source_rgba(1, 1, 1, a * (0.55 + 0.45 * math.sin(i)))
        c.fill()


def sunshine(c, k):
    """Broad warm sunlight from the upper right."""
    if k <= 0:
        return
    g = cairo.RadialGradient(900, 260, 60, 900, 260, 1500)
    g.add_color_stop_rgba(0, 1, 0.90, 0.56, 0.42 * k)
    g.add_color_stop_rgba(0.6, 1, 0.84, 0.46, 0.14 * k)
    g.add_color_stop_rgba(1, 1, 0.84, 0.46, 0)
    c.set_source(g)
    c.paint()


def daylight(c, warm, cold):
    """Tint for the season: multiply, never a grey wash."""
    c.save()
    c.set_operator(cairo.OPERATOR_MULTIPLY)
    for a, col in ((warm, "#ffe3ad"), (cold, "#b9cdea")):
        if a > 0:
            c.set_source_rgba(*mix((1, 1, 1, 1), hexc(col), a)[:3], 1)
            c.paint()
    c.restore()
