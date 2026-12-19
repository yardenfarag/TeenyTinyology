"""Settings of episode 022: the kitten's room, her skin with hairs (very close), the vet's clinic, a lab dish, arms."""
import math

import cairo

from characters.lime import _cr
from engine.backgrounds import HH, _cached, _grad
from engine.core import TAU, H, W, ellipse, hexc, lerp, mix, new_surface, rng, rounded_rect, shade

FLOOR = 1180                       # kitten_room: where wall meets floor
RUG = (540, 1445)                  # middle of the rug
SKIN_Y = 1330                      # fur_skin: the surface of the skin


def kitten_room(seed=2201):
    """Sage wall, a window with afternoon light, a wicker basket, floorboards, a round rug."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, FLOOR, [(0, "#cfdccb"), (0.7, "#c0d1bf"), (1, "#afc3b0")])
        c.rectangle(0, 0, W, FLOOR)
        c.fill()
        for x in range(-20, W + 60, 74):                      # faint wallpaper stripes
            c.rectangle(x, 0, 34, FLOOR)
            c.set_source_rgba(1, 1, 1, 0.07)
            c.fill()
        wx, wy, ww, wh = 620, 300, 380, 470                   # window
        c.rectangle(wx - 20, wy - 20, ww + 40, wh + 40)
        c.set_source_rgba(*hexc("#fbf5ea"))
        c.fill()
        _grad(c, wy, wy + wh, [(0, "#bfe0ee"), (0.7, "#e6f1ea"), (1, "#f6ecd4")])
        c.rectangle(wx, wy, ww, wh)
        c.fill()
        c.save()
        c.rectangle(wx, wy, ww, wh)
        c.clip()
        for k in range(16):
            ellipse(c, wx + r.uniform(-20, ww + 20), wy + wh - r.uniform(-10, 90), r.uniform(50, 100), r.uniform(40, 80))
            c.set_source_rgba(*mix(hexc("#8fb77d"), hexc("#c3d9a2"), r.random())[:3], 0.75)
            c.fill()
        c.restore()
        c.set_source_rgba(*hexc("#fbf5ea"))
        c.rectangle(wx + ww / 2 - 7, wy, 14, wh)
        c.rectangle(wx, wy + wh * 0.42, ww, 14)
        c.fill()
        c.rectangle(wx - 44, wy + wh + 18, ww + 88, 26)
        c.set_source_rgba(*hexc("#fffaf0"))
        c.fill()
        c.rectangle(wx - 44, wy + wh + 44, ww + 88, 7)
        c.set_source_rgba(0.3, 0.3, 0.2, 0.15)
        c.fill()
        c.rectangle(0, FLOOR - 46, W, 46)                     # skirting
        c.set_source_rgba(*hexc("#f6f0e2"))
        c.fill()
        c.rectangle(0, FLOOR - 46, W, 5)
        c.set_source_rgba(0.4, 0.35, 0.25, 0.18)
        c.fill()
        _grad(c, FLOOR, HH, [(0, "#c79c6d"), (0.5, "#b98a5a"), (1, "#986b41")])
        c.rectangle(0, FLOOR, W, HH - FLOOR)
        c.fill()
        y = FLOOR
        while y < HH:
            h = 42 + (y - FLOOR) * 0.13
            c.move_to(0, y)
            c.line_to(W, y)
            c.set_source_rgba(0.36, 0.21, 0.10, 0.28)
            c.set_line_width(2.4)
            c.stroke()
            for _ in range(2):
                x = r.uniform(0, W)
                c.move_to(x, y)
                c.line_to(x, y + h)
                c.stroke()
            y += h
        for _ in range(70):
            x, yy = r.uniform(0, W), r.uniform(FLOOR + 8, HH)
            c.move_to(x, yy)
            c.curve_to(x + 40, yy + 3, x + 90, yy - 3, x + 140, yy)
            c.set_source_rgba(0.42, 0.25, 0.12, 0.12)
            c.set_line_width(1.5)
            c.stroke()
        for k, (rx, ry, col) in enumerate(((560, 150, "#e8dcc6"), (500, 131, "#d98f74"), (440, 112, "#eee3cf"), (330, 81, "#a9bfae"), (215, 52, "#eee3cf"))):
            ellipse(c, RUG[0], RUG[1], rx, ry)                # braided rug
            c.set_source_rgba(*hexc(col))
            c.fill()
        for k in range(9):
            q = 1 - k * 0.1
            ellipse(c, RUG[0], RUG[1], 552 * q, 147 * q)
            c.set_source_rgba(0.35, 0.22, 0.14, 0.16)
            c.set_line_width(3)
            c.set_dash([15, 9])
            c.stroke()
        c.set_dash([])
        c.move_to(wx, wy + wh)                                # sunlight on the floor
        c.line_to(wx + ww, wy + wh)
        c.line_to(760, 1680)
        c.line_to(150, 1680)
        c.close_path()
        g = cairo.LinearGradient(wx + 200, wy + wh, 480, 1680)
        g.add_color_stop_rgba(0, 1, 0.97, 0.82, 0.05)
        g.add_color_stop_rgba(1, 1, 0.97, 0.82, 0.20)
        c.set_source(g)
        c.fill()
        return s
    return _cached(("e022_room", seed), build)


def basket(c, x, y, s=1.0):
    """A wicker basket with a folded blanket in it; (x, y) = ground under its middle."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    ellipse(c, 0, 2, 210, 24)
    c.set_source_rgba(0.2, 0.1, 0.05, 0.22)
    c.fill()
    c.move_to(-170, -150)
    c.curve_to(-190, -60, -170, -8, -140, 0)
    c.line_to(140, 0)
    c.curve_to(170, -8, 190, -60, 170, -150)
    c.close_path()
    g = cairo.LinearGradient(0, -150, 0, 0)
    g.add_color_stop_rgba(0, *hexc("#cf9f66"))
    g.add_color_stop_rgba(1, *hexc("#8f6237"))
    c.set_source(g)
    c.fill_preserve()
    c.save()
    c.clip()
    for j in range(8):
        for i in range(-9, 10):
            o = 11 if j % 2 else 0
            ellipse(c, i * 22 + o, -140 + j * 20, 12, 8)
            c.set_source_rgba(*hexc("#e0b67e" if (i + j) % 2 else "#a87845"))
            c.fill()
    c.restore()
    c.set_source_rgba(*hexc("#4a2f1c")[:3], 0.8)
    c.set_line_width(4)
    c.stroke()
    blanket_fold(c, 0, -150)
    c.restore()


def blanket_fold(c, x, y):
    for k, (dy, w, col) in enumerate(((0, 168, "#d68f86"), (-30, 158, "#e7ada2"), (-58, 142, "#d68f86"))):
        rounded_rect(c, x - w, y + dy - 26, 2 * w, 44, 22)
        c.set_source_rgba(*hexc(col))
        c.fill_preserve()
        c.set_source_rgba(*hexc("#7c423c")[:3], 0.7)
        c.set_line_width(3.5)
        c.stroke()


def blanket(c, x, y, s=1.0):
    """An old pink blanket lying rumpled on the floor, seen from the side; (x, y) = its middle on the ground."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    ellipse(c, 0, 10, 430, 34)
    c.set_source_rgba(0.2, 0.1, 0.05, 0.22)
    c.fill()

    def path():
        P = _cr([(-420, 14), (-404, -26), (-320, -52), (-210, -42), (-90, -62), (40, -48), (170, -66), (300, -46), (396, -34), (424, 12)], 60)
        c.move_to(*P[0])
        for q in P[1:]:
            c.line_to(*q)
        c.curve_to(300, 46, -300, 46, -420, 14)
        c.close_path()
    path()
    g = cairo.LinearGradient(0, -66, 0, 40)
    g.add_color_stop_rgba(0, *hexc("#eab5aa"))
    g.add_color_stop_rgba(1, *hexc("#b9736a"))
    c.set_source(g)
    c.fill_preserve()
    c.save()
    c.clip()
    for i in range(-5, 6):                                    # checks that follow the folds
        for w, a in ((26, 0.28), (6, 0.5)):
            c.move_to(i * 88 - 20, -80)
            c.curve_to(i * 88 + 14, -30, i * 88 - 18, 0, i * 88 + 10, 60)
            c.set_source_rgba(*hexc("#fff0e2")[:3], a)
            c.set_line_width(w)
            c.stroke()
    for y0 in (-30, 4):
        P = _cr([(-430, y0 + 22), (-300, y0 - 8), (-200, y0 + 4), (-90, y0 - 12), (40, y0 + 4), (170, y0 - 12), (300, y0 + 4), (430, y0 + 16)], 40)
        c.move_to(*P[0])
        for q in P[1:]:
            c.line_to(*q)
        c.set_source_rgba(*hexc("#fff0e2")[:3], 0.45)
        c.set_line_width(12)
        c.stroke()
    for x0 in (-330, -130, 90, 250):                          # folds
        c.move_to(x0, -60)
        c.curve_to(x0 + 22, -30, x0 + 6, 0, x0 + 34, 34)
        c.set_source_rgba(*hexc("#7c423c")[:3], 0.35)
        c.set_line_width(4)
        c.stroke()
    c.restore()
    path()
    c.set_source_rgba(*hexc("#6f3a35")[:3], 0.85)
    c.set_line_width(4)
    c.stroke()
    c.restore()


def fur_skin(seed=2202):
    """Down in her coat: the skin surface (SKIN_Y) cut open, soft out-of-focus hairs behind, warm light from above."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, SKIN_Y, [(0, "#fbeed9"), (0.6, "#f0dcc3"), (1, "#dfc3ab")])
        c.paint()
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for k in range(30):                                   # blurred hairs, far away
            x = r.uniform(-60, W + 60)
            lean = r.uniform(60, 260)
            col = hexc(r.choice(("#a9aebb", "#c4c8d1", "#f6e8d8", "#f1c8a6")))
            w0 = r.uniform(18, 52)
            for ww, a in ((1.5, 0.06), (1.15, 0.09), (0.8, 0.14)):
                c.move_to(x, SKIN_Y + 10)
                c.curve_to(x + lean * 0.1, SKIN_Y - 420, x + lean * 0.5, SKIN_Y - 900, x + lean, -60)
                c.set_source_rgba(*col[:3], a * 2.0)
                c.set_line_width(w0 * ww)
                c.stroke()
        _grad(c, SKIN_Y, HH, [(0, "#f3c0b0"), (0.35, "#eda999"), (1, "#d98878")])
        c.rectangle(0, SKIN_Y, W, HH - SKIN_Y)
        c.fill()
        for j in range(3):                                    # living skin: rows of cells under the dead, flat layer
            for i in range(-1, 13):
                x, y = i * 94 + 45 * (j % 2) + r.uniform(-8, 8), SKIN_Y + 108 + j * 74 + r.uniform(-6, 6)
                ellipse(c, x, y, 42, 31)
                c.set_source_rgba(*hexc("#f7cbbd")[:3], 0.75)
                c.fill()
                ellipse(c, x + 4, y + 2, 13, 11)
                c.set_source_rgba(*hexc("#c9766c")[:3], 0.55)
                c.fill()
        for j in range(4):                                    # dead flat flakes on top
            y = SKIN_Y + 8 + j * 15
            x = -40 - 30 * j
            while x < W + 40:
                L = r.uniform(90, 170)
                c.move_to(x, y + r.uniform(-3, 3))
                c.curve_to(x + L * 0.3, y - 9, x + L * 0.7, y - 9, x + L, y + r.uniform(-2, 4))
                c.curve_to(x + L * 0.7, y + 10, x + L * 0.3, y + 10, x, y)
                c.close_path()
                c.set_source_rgba(*mix(hexc("#fbe4d4"), hexc("#eec3ae"), j / 4)[:3], 1)
                c.fill_preserve()
                c.set_source_rgba(*hexc("#b67f6c")[:3], 0.5)
                c.set_line_width(2.4)
                c.stroke()
                x += L * 0.86
        return s
    return _cached(("e022_skin", seed), build)


def follicle(c, x, w, depth=330):
    """The little pit a hair stands in (drawn before the hair): a dark rim on the skin, then down to the hair's root."""
    c.move_to(x - w * 0.95, SKIN_Y + 6)
    c.curve_to(x - w * 0.70, SKIN_Y + 60, x - w * 0.70, SKIN_Y + depth * 0.6, x - w * 0.80, SKIN_Y + depth * 0.86)
    c.curve_to(x - w * 0.80, SKIN_Y + depth * 1.28, x + w * 0.80, SKIN_Y + depth * 1.28, x + w * 0.80, SKIN_Y + depth * 0.86)
    c.curve_to(x + w * 0.70, SKIN_Y + depth * 0.6, x + w * 0.70, SKIN_Y + 60, x + w * 0.95, SKIN_Y + 6)
    c.close_path()
    g = cairo.LinearGradient(0, SKIN_Y, 0, SKIN_Y + depth)
    g.add_color_stop_rgba(0, *hexc("#c98475"))
    g.add_color_stop_rgba(0.3, *hexc("#e2a08f"))
    g.add_color_stop_rgba(1, *hexc("#e9b3a2"))
    c.set_source(g)
    c.fill_preserve()
    c.set_source_rgba(*hexc("#a9665a")[:3], 0.8)
    c.set_line_width(4)
    c.stroke()
    ellipse(c, x, SKIN_Y + depth * 0.94, w * 0.60, depth * 0.17)      # the root
    c.set_source_rgba(*hexc("#efd9c4"))
    c.fill_preserve()
    c.set_source_rgba(*hexc("#8d6250")[:3], 0.8)
    c.set_line_width(4)
    c.stroke()


def clinic(seed=2203):
    """A calm examining room: pale blue wall, tiles, a cupboard with jars, a blind."""
    def build():
        s, c = new_surface(W, HH)
        _grad(c, 0, 1500, [(0, "#e3eef2"), (1, "#c3d8df")])
        c.paint()
        for x in range(0, 1200, 108):
            for y in range(930, 1600, 108):
                rounded_rect(c, x + 4, y + 4, 100, 100, 7)
                c.set_source_rgba(1, 1, 1, 0.34)
                c.fill()
        c.rectangle(0, 908, W, 14)
        c.set_source_rgba(*hexc("#8fb2bd"))
        c.fill()
        rounded_rect(c, 60, 300, 330, 380, 14)                # a window with a blind
        c.set_source_rgba(*hexc("#fbf8f0"))
        c.fill()
        _grad(c, 320, 660, [(0, "#d5ecf4"), (1, "#f5f2e2")])
        c.rectangle(80, 320, 290, 340)
        c.fill()
        for k in range(9):
            c.rectangle(74, 322 + k * 22, 302, 14)
            c.set_source_rgba(*hexc("#f2e9d8"))
            c.fill()
            c.rectangle(74, 336 + k * 22, 302, 3)
            c.set_source_rgba(0.3, 0.35, 0.4, 0.16)
            c.fill()
        rounded_rect(c, 660, 640, 380, 20, 8)                 # shelf
        c.set_source_rgba(*hexc("#b98a5a"))
        c.fill()
        for x, w, h, col in ((690, 46, 92, "#e7b04a"), (752, 38, 122, "#7fb0a8"), (806, 54, 74, "#d98a7a"), (876, 40, 104, "#9db7d4"), (934, 62, 64, "#efe3c8")):
            rounded_rect(c, x, 640 - h, w, h, 8)
            c.set_source_rgba(*hexc(col))
            c.fill()
            rounded_rect(c, x + 6, 640 - h - 12, w - 12, 14, 4)
            c.set_source_rgba(*hexc("#5a6570"))
            c.fill()
            rounded_rect(c, x + 5, 640 - h * 0.6, w - 10, h * 0.3, 3)
            c.set_source_rgba(1, 1, 1, 0.75)
            c.fill()
        return s
    return _cached(("e022_clinic", seed), build)


def table(c, y=1462):
    c.rectangle(-60, y, 1200, 800)
    g = cairo.LinearGradient(0, y, 0, y + 560)
    g.add_color_stop_rgba(0, *hexc("#dfe4e4"))
    g.add_color_stop_rgba(0.06, *hexc("#b9c3c6"))
    g.add_color_stop_rgba(1, *hexc("#87949a"))
    c.set_source(g)
    c.fill()
    c.rectangle(-60, y, 1200, 10)
    c.set_source_rgba(1, 1, 1, 0.85)
    c.fill()


def towel(c, x, y, s=1.0):
    """A folded towel for her to sit on (its top is at y)."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    for k, (dy, w, col) in enumerate(((22, 300, "#8fb7ae"), (0, 288, "#b4d3cb"))):
        rounded_rect(c, -w, dy - 4, 2 * w, 28, 14)
        c.set_source_rgba(*hexc(col))
        c.fill_preserve()
        c.set_source_rgba(*hexc("#3f655e")[:3], 0.7)
        c.set_line_width(3.5)
        c.stroke()
    c.restore()


def wool(c, x, y, r, roll=0.0, col="#d9795f", tail=None):
    """A ball of wool; roll = angle it has turned. tail = points of the loose end."""
    base = hexc(col)
    if tail:
        for w, cc in ((9, shade(base, -0.5)), (5.5, base)):
            c.move_to(*tail[0])
            for q in tail[1:]:
                c.line_to(*q)
            c.set_source_rgba(*cc[:3], 1)
            c.set_line_width(w)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke()
    ellipse(c, x, y + r * 0.98, r * 1.0, r * 0.14)
    c.set_source_rgba(0.2, 0.1, 0.05, 0.22)
    c.fill()
    c.arc(x, y, r, 0, TAU)
    g = cairo.RadialGradient(x - r * 0.35, y - r * 0.4, r * 0.1, x, y, r)
    g.add_color_stop_rgba(0, *shade(base, 0.32))
    g.add_color_stop_rgba(0.7, *base)
    g.add_color_stop_rgba(1, *shade(base, -0.28))
    c.set_source(g)
    c.fill()
    c.save()
    c.arc(x, y, r, 0, TAU)
    c.clip()
    c.translate(x, y)
    c.rotate(roll)
    for a, n in ((0.4, 7), (1.5, 6), (2.6, 6)):
        c.save()
        c.rotate(a)
        for i in range(n):
            v = (i - (n - 1) / 2) / n * 1.7 * r
            c.move_to(-r * 1.1, v)
            c.curve_to(-r * 0.4, v - r * 0.35, r * 0.4, v - r * 0.35, r * 1.1, v)
            c.set_source_rgba(*(shade(base, -0.38) if i % 2 else shade(base, 0.35))[:3], 0.55)
            c.set_line_width(r * 0.055)
            c.stroke()
        c.restore()
    c.restore()
    c.arc(x, y, r, 0, TAU)
    c.set_source_rgba(*hexc("#5c2b20")[:3], 0.9)
    c.set_line_width(4)
    c.stroke()


def dish_bg(seed=2204):
    """Through the microscope: pale blue-grey light."""
    def build():
        s, c = new_surface(W, HH)
        g = cairo.RadialGradient(540, 900, 60, 540, 900, 1100)
        g.add_color_stop_rgba(0, *hexc("#f7f6fb"))
        g.add_color_stop_rgba(1, *hexc("#cfd5e6"))
        c.set_source(g)
        c.paint()
        return s
    return _cached(("e022_dish", seed), build)
