"""Backgrounds and props of episode 037. World = 1080 x bg.HH (2160); scenes are drawn STAGE_LIFT (170) higher on screen."""
import math

import cairo

from characters import clementine as k
from engine import style as styles
from engine.backgrounds import FLOOR_Y, HH, _cached, _grad, forest_floor
from engine.core import TAU, Palette, W, ease, ellipse, hexc, lerp, mix, new_surface, rng, rounded_rect, shade, smooth_path

INK = hexc("#2a1a10")


def ill():
    return styles.get("illustrated")


# ================================================================ the forest
def forest(kind="day"):
    """forest_floor in another light: day | rain | dawn | late."""
    def build():
        s, c = new_surface(W, HH)
        c.set_source_surface(forest_floor(), 0, 0)
        c.paint()
        if kind == "rain":
            c.set_source_rgba(0.26, 0.36, 0.42, 0.42)
            c.paint()
        elif kind == "dawn":
            g = cairo.RadialGradient(250, 900, 0, 250, 900, 1300)
            for u, col, a in ((0, "#fff0b8", 0.95), (0.16, "#ffd98c", 0.72), (0.5, "#f5b888", 0.36), (1, "#8d86b0", 0.34)):
                g.add_color_stop_rgba(u, *hexc(col)[:3], a)
            c.set_source(g)
            c.paint()
        elif kind == "late":
            c.set_source_rgba(1.0, 0.72, 0.36, 0.20)
            c.paint()
        return s
    return _cached(("e037_forest", kind), build)


def rain(c, t, a=1.0, n=90):
    r = rng(9)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for _ in range(n):
        x, sp, L, off = r.uniform(-40, W + 160), r.uniform(1500, 2100), r.uniform(46, 90), r.uniform(0, 2200)
        y = (off + t * sp) % 2300 - 60
        c.move_to(x - y * 0.05, y)
        c.line_to(x - y * 0.05 - L * 0.05, y + L)
        c.set_source_rgba(0.90, 0.96, 1.0, 0.42 * a)
        c.set_line_width(3)
        c.stroke()
    for i in range(16):                                      # drops landing on the ground
        x, y, p = r.uniform(20, W - 20), r.uniform(FLOOR_Y - 60, FLOOR_Y + 420), r.random()
        q = (t * 1.6 + p) % 1.0
        ellipse(c, x, y, 5 + 30 * q, 2 + 9 * q)
        c.set_source_rgba(0.90, 0.96, 1.0, 0.55 * a * (1 - q))
        c.set_line_width(2.5)
        c.stroke()


BUSH = (905.0, 1420.0)          # foot of the bush
SPOT = (902.0, 868.0)           # where she picks: a leaf tip hangs here (scene units, see episode.pick)


def _daisy(c, x, y, r):
    for i in range(9):
        a = i * TAU / 9
        ellipse(c, x + math.cos(a) * r * 0.72, y + math.sin(a) * r * 0.5, r * 0.46, r * 0.20, a)
        c.set_source_rgba(*hexc("#f4c430"))
        c.fill()
    ellipse(c, x, y, r * 0.36, r * 0.28)
    c.set_source_rgba(*hexc("#c98a1c"))
    c.fill()


def bush():
    """The rough-leaved plant (Aspilia): leaves in pairs up the stem, small yellow daisies."""
    def build():
        s, c = new_surface(W, HH)
        st = ill()
        r = rng(37)
        bx, by = BUSH
        for lean, h, far in ((-0.20, 560, 1), (0.30, 620, 1), (0.10, 760, 1), (-0.09, 690, 0), (0.20, 520, 0), (-0.32, 380, 0)):
            pts = []
            for i in range(9):
                u = i / 8
                pts.append((bx + math.sin(lean) * h * u * (0.6 + 0.5 * u) + 8 * math.sin(i * 1.3 + lean * 9), by - math.cos(lean) * h * u))
            for w, col in ((11, INK), (6, hexc("#6f8a45"))):
                smooth_path(c, pts)
                c.set_source_rgba(*col[:3], 1)
                c.set_line_width(w)
                c.set_line_cap(cairo.LINE_CAP_ROUND)
                c.stroke()
            for i in range(2, 9):
                x, y = pts[i]
                sc = lerp(0.98, 0.50, i / 8) * (0.9 if far else 1.0)
                for m in (-1, 1):
                    a = -math.pi / 2 + m * (1.18 + 0.12 * r.random())
                    k.leaf(c, st, x, y, sc, a + (0.42 if m > 0 else -0.42) * (1 - i / 10), 0.0)
            if not far or h > 700:
                _daisy(c, pts[-1][0], pts[-1][1] - 8, 30)
        return s
    return _cached("e037_bush", build)


# ================================================================ inside the large intestine
def wall_y(x):
    """The floor of the gut: smooth, with broad soft folds (no fingers: those are in the small intestine)."""
    return 1300 + 38 * math.sin(x / 1080 * TAU * 1.5 + 0.5) + 10 * math.sin(x / 1080 * TAU * 4 + 1.0)


def roof_y(x):
    return 560 + 34 * math.sin(x / 1080 * TAU * 1.5 + 2.6) + 10 * math.sin(x / 1080 * TAU * 3)


def colon(sore=False):
    def build():
        s, c = new_surface(W, HH)
        r = rng(77)
        _grad(c, 0, HH, [(0, "#a85560"), (0.28, "#e7a79c"), (0.46, "#f8d6c4"), (0.62, "#eeb3a4"), (1, "#a85560")])
        c.paint()
        for x0 in (-160, 240, 640, 1040):                    # soft ring folds on the far wall
            g = cairo.LinearGradient(x0, 0, x0 + 210, 0)
            for u, a in ((0, 0), (0.5, 0.26), (1, 0)):
                g.add_color_stop_rgba(u, 0.72, 0.34, 0.36, a)
            c.set_source(g)
            c.rectangle(x0, 0, 210, HH)
            c.fill()
        for fn, sign in ((roof_y, -1), (wall_y, 1)):
            for dy, col in ((0, "#8f4149"), (7, "#d98a86"), (44, "#cf7a79"), (120, "#bd6669"), (250, "#a45158")):
                c.move_to(-20, HH if sign > 0 else 0)
                for x in range(-20, W + 21, 12):
                    c.line_to(x, fn(x) + sign * dy)
                c.line_to(W + 20, HH if sign > 0 else 0)
                c.close_path()
                c.set_source_rgba(*hexc(col))
                c.fill()
        for _ in range(26):                                  # wet glints on the floor
            x = r.uniform(0, W)
            ellipse(c, x, wall_y(x) + r.uniform(16, 34), r.uniform(18, 46), 5, 0.0)
            c.set_source_rgba(1, 0.93, 0.9, 0.35)
            c.fill()
        return s
    return _cached("e037_colon", build)


def flow(c, t, speed=1.0, a=0.5, n=26):
    """Bits drifting through the gut; speed up = the rush."""
    r = rng(12)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for _ in range(n):
        x0, v, y = r.uniform(0, 1300), r.uniform(0.7, 1.3), r.uniform(650, 1210)
        x = (x0 + t * v) % 1300 - 110
        y += 14 * math.sin(x * 0.012 + v * 9)
        L = 8 + 90 * max(0.0, speed)
        c.move_to(x, y)
        c.line_to(x - L * v, y)
        c.set_source_rgba(1, 0.97, 0.90, a * v)
        c.set_line_width(5 + 3 * v)
        c.stroke()


# ================================================================ the scientist's tray
def tray():
    def build():
        s, c = new_surface(W, HH)
        r = rng(5)
        _grad(c, 0, HH, [(0, "#b98d5f"), (1, "#8f6540")])
        c.paint()
        for i in range(9):
            y = i * 250 + 40
            c.rectangle(0, y, W, 5)
            c.set_source_rgba(0.28, 0.16, 0.08, 0.35)
            c.fill()
            for _ in range(7):
                yy = y + r.uniform(20, 230)
                smooth_path(c, [(x, yy + 7 * math.sin(x * 0.008 + i)) for x in range(-20, W + 90, 90)])
                c.set_source_rgba(0.30, 0.17, 0.08, 0.13)
                c.set_line_width(3)
                c.stroke()
        for g, a in ((26, 0.07), (14, 0.10), (6, 0.12)):
            rounded_rect(c, 60 - g, 500 - g + 16, 960 + 2 * g, 1010 + 2 * g, 70)
            c.set_source_rgba(0.12, 0.06, 0.02, a)
            c.fill()
        for ins, col in ((0, "#f7f5ee"), (26, "#d9dcd6"), (34, "#e9ece6")):
            rounded_rect(c, 60 + ins, 500 + ins, 960 - 2 * ins, 1010 - 2 * ins, 70 - ins)
            c.set_source_rgba(*hexc(col))
            c.fill()
        rounded_rect(c, 60, 500, 960, 1010, 70)
        c.set_source_rgba(*INK[:3], 0.75)
        c.set_line_width(4)
        c.stroke()
        return s
    return _cached("e037_tray", build)


def tweezers(c, x, y, ang, open_=0.0):
    """Tips at (x, y), the two arms running off along ang, out of the frame."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for m in (-1, 1):
        g = 5 + 16 * open_
        pts = [(0, m * g * 0.5), (120, m * (13 + g)), (420, m * 40), (800, m * 22), (1300, m * 10)]
        for w, col in ((24, INK), (17, hexc("#aeb8bf")), (5, hexc("#e8eef1"))):
            smooth_path(c, pts if w > 6 else [(a, b - 3) for a, b in pts])
            c.set_source_rgba(*col[:3], 1)
            c.set_line_width(w)
            c.stroke()
    c.restore()


def paperclip(c, x, y, L):
    """A paperclip lying flat, L long, its left end at (x, y)."""
    h = L * 0.24
    pts = lambda a, b, y0, y1: (a, b, y0, y1)
    for w, col in ((L * 0.045 + 5, INK), (L * 0.045, hexc("#8fa0ab")), (L * 0.012, hexc("#dfe8ec"))):
        c.new_path()
        r1, r2, r3 = h / 2, h * 0.39, h * 0.28
        c.move_to(x + L * 0.30, y - r1)
        c.line_to(x + L - r1, y - r1)
        c.arc(x + L - r1, y, r1, -math.pi / 2, math.pi / 2)
        c.line_to(x + r2, y + r1)
        c.arc(x + r2 + 1, y + r1 - r2, r2, math.pi / 2, 1.5 * math.pi)
        c.line_to(x + L * 0.80, y + r1 - 2 * r2)
        c.arc(x + L * 0.80, y + r1 - 2 * r2 + r3, r3, -math.pi / 2, math.pi / 2)
        c.line_to(x + L * 0.26, y + r1 - 2 * r2 + 2 * r3)
        c.set_source_rgba(*col[:3], 1)
        c.set_line_width(w)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()


FIG = Palette("#c8643c", "#ec9a68", "#8d3a22", "#4a1e12")


def fig(c, x, y, r, bite=0.0):
    """A small ripe wild fig; bite 0..1 takes the left side away and shows the seedy inside."""
    st = ill()
    pts = [(0, -1.12), (0.42, -0.80), (0.92, -0.10), (0.78, 0.62), (0, 0.95), (-0.78, 0.62), (-0.92, -0.10), (-0.42, -0.80)]
    c.save()
    c.translate(x, y)
    if bite > 0:
        c.rectangle(-r + 2 * r * bite * 0.7, -2 * r, 4 * r, 4 * r)
        c.clip()
    st.part(c, lambda cc: smooth_path(cc, [(a * r, b * r) for a, b in pts], closed=True), FIG, 0, 0, r, 4)
    if bite > 0:
        ellipse(c, -r + 2 * r * bite * 0.7, 0, r * 0.26, r * 0.78)
        c.set_source_rgba(*hexc("#f6d7b0"))
        c.fill()
        for i in range(7):
            ellipse(c, -r + 2 * r * bite * 0.7 + r * 0.10, r * (-0.55 + 0.18 * i), r * 0.05, r * 0.05)
            c.set_source_rgba(*hexc("#a8452e"))
            c.fill()
    c.restore()
