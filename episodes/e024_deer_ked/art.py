"""Extra drawings for episode 024: the walker (nobody in particular), a big dark shape out of focus, a grain of rice, her shed wings,
and what a ked may see."""
import math

import cairo

from characters import acorn, person
from characters import cinnamon as ci
from engine.core import TAU, Palette, clamp, ease, ellipse, hexc, lerp, new_surface, rng, rounded_rect, smooth_path

JACKET = Palette("#6b7448", "#98a06c", "#454c2c", "#262b17")
STRAP = Palette("#a8653a", "#d0905f", "#743f20", "#3c1f0f")
SHIRT = Palette("#e7d8b8", "#f8eed6", "#bfab82", "#675638")
HAT = Palette("#b79a68", "#dcc596", "#85693d", "#42321a")
KED_AT = (184, 268)                                          # on her jacket, in walker units from the face


def _blob(c, st, path, pal, cx, cy, r, seed):
    c.new_path()
    path(c)
    c.set_source_rgba(*pal.base)
    c.fill()
    st.part(c, path, pal, cx, cy, r, seed=seed)


def walker(c, st, x, y, s, t, blink=False, look=(0, 0), wide=0.0, mouth="smile", ang=0.0):
    """Somebody out on a walk, head and shoulders, from the front; (x, y) = middle of her face."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    _blob(c, st, lambda cc: rounded_rect(cc, -46, 108, 92, 130, 30), person.SKIN, 0, 170, 60, 4101)

    def torso(cc):
        cc.move_to(-74, 190)
        cc.curve_to(-150, 206, -196, 226, -214, 300)
        cc.curve_to(-206, 560, -206, 900, -216, 1500)
        cc.line_to(216, 1500)
        cc.curve_to(206, 900, 206, 560, 214, 300)
        cc.curve_to(196, 226, 150, 206, 74, 190)
        cc.curve_to(40, 232, -40, 232, -74, 190)
        cc.close_path()
    for m in (-1, 1):                                        # upper arms: shoulder to elbow, behind the body of the jacket
        _blob(c, st, lambda cc, m=m: smooth_path(cc, [(m * 140, 212), (m * 206, 222), (m * 258, 272), (m * 296, 390), (m * 336, 540), (m * 352, 628), (m * 326, 668),
                                                      (m * 276, 650), (m * 236, 560), (m * 190, 420)], closed=True), JACKET, m * 250, 440, 130, 4114 + m)
    _blob(c, st, torso, JACKET, 0, 420, 250, 4102)

    def shirt(cc):
        cc.move_to(-60, 194)
        cc.curve_to(-34, 236, 34, 236, 60, 194)
        cc.line_to(10, 350)
        cc.line_to(-10, 350)
        cc.close_path()
    _blob(c, st, shirt, SHIRT, 0, 260, 60, 4103)
    for m in (-1, 1):                                        # collar, backpack straps, arm seams
        _blob(c, st, lambda cc, m=m: smooth_path(cc, [(m * 58, 178), (m * 100, 204), (m * 92, 268), (m * 14, 356), (m * 10, 330), (m * 44, 240)], closed=True),
              JACKET, m * 60, 260, 60, 4104 + m)
        c.save()
        torso(c)
        c.clip()
        _blob(c, st, lambda cc, m=m: smooth_path(cc, [(m * 104, 150), (m * 146, 150), (m * 156, 380), (m * 176, 500), (m * 240, 620), (m * 240, 690), (m * 150, 590), (m * 118, 420)], closed=True),
              STRAP, m * 130, 400, 80, 4108 + m)
        c.restore()
    st.line(c, [(0, 350), (2, 700), (0, 1200)], 5, JACKET.line)
    for yy in (430, 540, 650):
        ellipse(c, 16, yy, 8, 8)
        c.set_source_rgba(*HAT.light)
        c.fill()
    for m in (-1, 1):                                        # forearms come back up: both hands hold the straps
        _blob(c, st, lambda cc, m=m: smooth_path(cc, [(m * 350, 612), (m * 334, 664), (m * 288, 670), (m * 236, 612), (m * 148, 510), (m * 196, 458), (m * 262, 520)],
                                                 closed=True), JACKET, m * 250, 570, 90, 4120 + m)
        c.save()
        c.translate(m * 168, 478)
        c.rotate(-m * 0.72)
        _blob(c, st, lambda cc: rounded_rect(cc, -46, -15, 92, 30, 13), JACKET, 0, 0, 40, 4124 + m)      # cuff
        c.restore()
        c.save()
        c.translate(m * 138, 432)
        c.scale(m, 1)
        _blob(c, st, lambda cc: smooth_path(cc, [(34, 20), (10, 42), (-26, 30), (-40, 4), (-36, -24), (-14, -38), (14, -34), (34, -12)], closed=True),
              person.SKIN, 0, 0, 40, 4128 + m)                                                           # a fist round the strap
        for yy in (-17, 0, 16):
            st.line(c, [(-36, yy - 2), (-14, yy), (4, yy + 3)], 3.5, person.SKIN.dark)
        _blob(c, st, lambda cc: ellipse(cc, 6, -36, 26, 12, -0.25), person.SKIN, 6, -36, 20, 4132 + m)   # thumb on top
        c.restore()
    c.restore()
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    person.draw_head(c, st, 0, 0, 1.0, t, blink=blink, wide=wide, mouth=mouth, look=look, glasses=False)

    def crown(cc):
        cc.move_to(-116, -92)
        cc.curve_to(-118, -246, 118, -246, 116, -92)
        cc.close_path()
    _blob(c, st, crown, HAT, 0, -150, 100, 4110)
    st.line(c, [(-112, -116), (0, -126), (112, -116)], 14, STRAP.base)
    _blob(c, st, lambda cc: smooth_path(cc, [(-200, -78), (-112, -108), (0, -116), (112, -108), (200, -78), (112, -62), (0, -72), (-112, -62)], closed=True),
          HAT, 0, -90, 170, 4111)
    c.restore()


def weave(c):
    """The cloth of her jacket, very close: thick threads over and under."""
    c.set_source_rgba(*JACKET.dark)
    c.paint()
    r = rng(4120)
    n = 62
    for j in range(-1, 20):
        for i in range(-1, 20):
            x, y = i * n, j * n
            over = (i + j) % 2
            col = JACKET.base if over else JACKET.light
            k = r.uniform(-0.06, 0.06)
            w, h = (n * 1.04, n * 0.72) if over else (n * 0.72, n * 1.04)
            rounded_rect(c, x - w / 2, y - h / 2, w, h, 22)
            c.set_source_rgba(*[clamp(v + k) for v in col[:3]], 1)
            c.fill_preserve()
            c.set_source_rgba(*JACKET.line[:3], 0.5)
            c.set_line_width(3)
            c.stroke()
            for q in (-0.2, 0.05, 0.25):
                if over:
                    c.move_to(x - w * 0.4, y + q * h)
                    c.line_to(x + w * 0.4, y + q * h - 4)
                else:
                    c.move_to(x + q * w, y - h * 0.4)
                    c.line_to(x + q * w - 4, y + h * 0.4)
                c.set_source_rgba(*JACKET.line[:3], 0.22)
                c.set_line_width(2.4)
                c.stroke()


_blur = {}


def big_dark(c, x, y, s=1.0, a=1.0):
    """Something tall and dark, far out of focus: painted tiny and scaled up, so its edge is truly soft."""
    if "s" not in _blur:
        surf, g = new_surface(60, 90)
        for k in range(14):                                  # many faint copies = a smooth falloff
            q = 1 + 0.055 * k
            g.save()
            g.translate(30, 45)
            g.scale(q, q * 0.98)
            g.set_source_rgba(0.12, 0.10, 0.08, 0.15)
            ellipse(g, 0, -22, 4.6, 6)
            g.fill()
            smooth_path(g, [(-4, -15), (4, -15), (12, -8), (13, 10), (9, 34), (-9, 34), (-13, 10), (-12, -8)], closed=True)
            g.fill()
            g.restore()
        _blur["s"] = surf
    c.save()
    c.translate(x, y)
    c.scale(20 * s, 20 * s)
    c.set_source_surface(_blur["s"], -30, -45)
    c.get_source().set_filter(cairo.FILTER_BILINEAR)
    c.paint_with_alpha(a)
    c.restore()


RICE = Palette("#fbf8ef", "#ffffff", "#e4dcc8", "#a3926f")


def rice(c, st, x, y, L, ang=0.0):
    """A grain of long rice, L long, standing on its end when ang = 0."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    k = L / 200

    def path(cc):
        cc.save()
        cc.scale(k, k)
        cc.move_to(-4, -100)
        cc.curve_to(22, -98, 31, -40, 30, 10)
        cc.curve_to(28, 62, 16, 98, 0, 100)
        cc.curve_to(-18, 98, -29, 60, -29, 8)
        cc.curve_to(-29, -40, -24, -70, -18, -84)
        cc.curve_to(-14, -86, -14, -98, -4, -100)
        cc.close_path()
        cc.restore()
    _blob(c, st, path, RICE, 0, 0, 80 * k, 4130)
    c.save()
    path(c)
    c.clip()
    c.scale(k, k)
    for dx, a in ((-12, 0.35), (4, 0.28), (16, 0.22)):
        c.move_to(dx, -92)
        c.curve_to(dx + 4, -30, dx + 4, 30, dx * 0.6, 94)
        c.set_source_rgba(*RICE.dark[:3], a)
        c.set_line_width(2.2)
        c.stroke()
    c.restore()
    c.restore()


def shed(c, st, x, y, s, side, k):
    """One broken wing drifting off: k 0 at the break .. 1 gone down through the hairs. (x, y) = middle of her chest."""
    if k <= 0 or k >= 1:
        return
    wx, wy = acorn.WING_ROOT
    px = x + side * (wx * s + 90 * ease(k) * s) + 16 * math.sin(k * 9) * side
    py = y + wy * s + s * (20 * k + 330 * k * k)
    acorn.draw_wing(c, st, px, py, s, side, -side * (0.25 + 1.15 * k) + 0.18 * math.sin(k * 11), clamp((1 - k) * 4))


def ked_view(c, x, y, r, st, t, dull):
    """Her view of the deer, as small round facets: bright -> dimmer and flatter. An idea of it, not a measured picture."""
    c.save()
    c.arc(x, y, r, 0, TAU)
    c.clip()
    g = cairo.LinearGradient(0, y - r, 0, y + r)
    g.add_color_stop_rgb(0, *hexc("#fbe9bd")[:3])
    g.add_color_stop_rgb(0.74, *hexc("#e2d596")[:3])
    g.add_color_stop_rgb(0.78, *hexc("#b3a65c")[:3])
    g.add_color_stop_rgb(1, *hexc("#7f7b3e")[:3])
    c.set_source(g)
    c.paint()
    n = 46                                                   # her own drawing pushed through a tiny surface: always soft
    if "d" not in _blur:
        surf, q = new_surface(n, n)
        q.scale(n / 900, n / 900)
        ci.draw(q, st, 400, 800, 1.0, shadow=False)
        _blur["d"] = surf
    c.save()
    c.translate(x + 10 * math.sin(t * 1.1), y)
    c.scale(2 * r / n * 0.92, 2 * r / n * 0.92)
    c.set_source_surface(_blur["d"], -n / 2, -n / 2)
    c.get_source().set_filter(cairo.FILTER_BILINEAR)
    c.paint_with_alpha(lerp(1, 0.62, dull))
    c.restore()
    c.set_source_rgba(0.10, 0.07, 0.05, 0.56 * dull)
    c.paint()
    h = 17
    for j in range(int(-r / (h * 0.87)) - 1, int(r / (h * 0.87)) + 2):
        for i in range(int(-r / h) - 1, int(r / h) + 2):
            c.arc(x + (i + 0.5 * (j % 2)) * h, y + j * h * 0.87, h * 0.5, 0, TAU)
            c.set_source_rgba(0.16, 0.09, 0.04, 0.20)
            c.set_line_width(2)
            c.stroke()
    c.restore()
    for w, col in ((16, "#5a3a24"), (6, "#c99c66")):
        c.arc(x, y, r, 0, TAU)
        c.set_source_rgba(*hexc(col))
        c.set_line_width(w)
        c.stroke()


def drop(c, x, y, s, a=1.0):
    """A drop of blood."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.move_to(0, -62)
    c.curve_to(10, -34, 42, -6, 42, 22)
    c.curve_to(42, 48, 22, 62, 0, 62)
    c.curve_to(-22, 62, -42, 48, -42, 22)
    c.curve_to(-42, -6, -10, -34, 0, -62)
    c.close_path()
    c.set_source_rgba(*hexc("#b8423a")[:3], a)
    c.fill_preserve()
    c.set_source_rgba(*hexc("#5c1a17")[:3], a)
    c.set_line_width(4)
    c.stroke()
    ellipse(c, -16, 16, 8, 18, 0.3)
    c.set_source_rgba(1, 0.85, 0.8, 0.55 * a)
    c.fill()
    c.restore()


def arrow(c, pts, k, col="#8a5a3a", w=6):
    """A dashed curved arrow (an idea, not a proven path) growing from the first point to the last."""
    if k <= 0:
        return
    (x0, y0), (x1, y1), (x2, y2) = pts

    def q(u):
        return (1 - u) ** 2 * x0 + 2 * u * (1 - u) * x1 + u * u * x2, (1 - u) ** 2 * y0 + 2 * u * (1 - u) * y1 + u * u * y2
    c.set_source_rgba(*hexc(col))
    c.set_line_width(w)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_dash([20, 16])
    c.move_to(*q(0))
    for i in range(1, 31):
        c.line_to(*q(k * i / 30))
    c.stroke()
    c.set_dash([])
    if k > 0.9:
        (ax, ay), (bx, by) = q(0.93), q(1.0)
        a = math.atan2(by - ay, bx - ax)
        for m in (-1, 1):
            c.move_to(bx, by)
            c.line_to(bx - 30 * math.cos(a + m * 0.5), by - 30 * math.sin(a + m * 0.5))
        c.stroke()
