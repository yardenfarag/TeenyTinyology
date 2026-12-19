"""Painted places for episode 019 (cached bitmaps, 1080 x HH). All original, drawn in code.

prairie(season)        short open grassland, bare earth and a burrow mound; GROUND = where she stands, HOLE = the burrow's
                       mouth. season: summer | autumn | spring
burrow_mouth / burrow_lip   the mound and the hole, behind her and in front of her; hole_clip cuts her off at the near rim
burrow(season)         the ground cut open: the surface at TOP, a tunnel, and the sleeping chamber CH (x, y, rx, ry) with a
                       nest of dry grass; FLOOR = where she lies. season: autumn | winter | late
nest_front()           the strands of dry grass in front of her
gut_wall()             inside the large pouch of her gut, magnified: soft folds above, one layer of lining cells
                       (LINING top .. bottom) and a small blood vessel under it (VESSEL top .. bottom)
muscle(gaps)           long muscle fibres, magnified; GAPS = places where the fibre needs mending
"""
import math

import cairo

from engine.backgrounds import HH, _blade, _cached, _grad, _grass_blades
from engine.core import TAU, W, clamp, ellipse, hexc, lerp, mix, new_surface, rng, smooth_path

GROUND = 1400
HOLE = (540, 1392)
TOP = 560
CH = (540, 1085, 372, 250)
FLOOR = 1262
LINING = (1165, 1345)
CELL = 270                  # width of one lining cell: far bigger than a bacterium
VESSEL = (1372, 1500)
GAPS = [(300, 880), (560, 880), (820, 880)]

SEASON = {
    "summer": dict(sky=("#fbeecb", "#e6efc9", "#cfe2b4"), far=("#b9cf93", "#a5c17e"), land=("#b4cc80", "#93b55f", "#5f8a3d"), blades=("#9dbf66", "#6f9a44"), front=("#6f9c46", "#4c7730"), head="#cdb877"),
    "autumn": dict(sky=("#fbe3bd", "#f3e2bb", "#e6d9a8"), far=("#d2bf84", "#bfa86c"), land=("#dcc685", "#c5a85f", "#8d6f37"), blades=("#d4b66c", "#a98645"), front=("#b5934c", "#80602b"), head="#a8793a"),
    "spring": dict(sky=("#e4effa", "#f3f1dc", "#dcebc4"), far=("#bcd6a0", "#a9c98c"), land=("#bcd68c", "#97bf66", "#5d9140"), blades=("#a6cc70", "#79ab4c"), front=("#78ab4c", "#4f8434"), head="#d8d08a"),
}


def _stem(c, x, y, h, lean, col, head):
    """A thin grass stem with a small seed head."""
    tip = (x + lean * h, y - h)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x, y)
    c.curve_to(x + lean * h * 0.2, y - h * 0.5, x + lean * h * 0.6, y - h * 0.8, *tip)
    c.set_source_rgba(*hexc(col))
    c.set_line_width(3.4)
    c.stroke()
    a = math.atan2(-h * 0.35, lean * h * 0.55)
    for k in range(6):
        for side in (-1, 1):
            px, py = tip[0] - math.cos(a) * k * 8 + side * 3.4 * math.sin(a), tip[1] - math.sin(a) * k * 8 - side * 3.4 * math.cos(a)
            ellipse(c, px, py, 6.4, 3.1, a + side * 0.4)
            c.set_source_rgba(*hexc(head))
            c.fill()


def prairie(season="summer", seed=1901):
    P = SEASON[season]

    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, 960, [(0, P["sky"][0]), (0.6, P["sky"][1]), (1, P["sky"][2])])
        c.paint()
        for _ in range(9):                                   # long thin clouds
            x, y = r.uniform(0, W), r.uniform(250, 700)
            for k in range(5):
                ellipse(c, x + r.uniform(-120, 120), y + r.uniform(-12, 12), r.uniform(90, 190), r.uniform(9, 20))
                c.set_source_rgba(1, 1, 1, 0.16)
                c.fill()
        for j, (yy, amp, k) in enumerate(((880, 26, 0.0), (930, 20, 1.0))):     # low rolling land, open to the horizon
            c.move_to(-10, HH)
            for x in range(-10, W + 30, 20):
                c.line_to(x, yy + amp * math.sin(x / 230 + j * 2.1) + amp * 0.4 * math.sin(x / 90 + j))
            c.line_to(W + 30, HH)
            c.close_path()
            c.set_source_rgba(*hexc(P["far"][j]))
            c.fill()
        tx, ty = 872, 902                                    # one lonely tree, far away
        c.move_to(tx - 4, ty + 4)
        c.line_to(tx - 2, ty - 60)
        c.line_to(tx + 3, ty - 60)
        c.line_to(tx + 5, ty + 4)
        c.close_path()
        c.set_source_rgba(*hexc("#7a6248"))
        c.fill()
        leaf = {"summer": ("#86a862", "#9dbb78"), "autumn": ("#c38a45", "#d9a860"), "spring": ("#9cc07c", "#b9d69a")}[season]
        for _ in range(34):
            a, d = r.uniform(0, TAU), math.sqrt(r.random())
            c.arc(tx + 44 * d * math.cos(a), ty - 84 + 34 * d * math.sin(a), r.uniform(9, 17), 0, TAU)
            c.set_source_rgba(*mix(hexc(leaf[0]), hexc(leaf[1]), r.random())[:3], 0.85)
            c.fill()
        _grad(c, 950, HH, [(0, P["land"][0]), (0.40, P["land"][1]), (1, P["land"][2])])
        c.move_to(-10, HH)
        for x in range(-10, W + 30, 20):
            c.line_to(x, 985 + 14 * math.sin(x / 260 + 4))
        c.line_to(W + 30, HH)
        c.close_path()
        c.fill()
        for _ in range(26):                                  # soft patches of light and shade
            ellipse(c, r.uniform(0, W), r.uniform(1010, 1330), r.uniform(90, 240), r.uniform(9, 24))
            c.set_source_rgba(*hexc(r.choice(P["blades"]))[:3], 0.20)
            c.fill()
        for k in range(5):                                   # rows of short grass, taller as they come nearer
            y0 = 1000 + 75 * k
            _grass_blades(c, r, y0, y0 + 70, 170, P["blades"], (14 + 8 * k, 34 + 14 * k), (2 + 0.5 * k, 3.5 + 0.8 * k), 0.75)
        for _ in range(16):
            x = r.uniform(20, W - 20)
            if abs(x - 540) > 300:
                _stem(c, x, r.uniform(1150, 1330), r.uniform(130, 260), r.uniform(-0.2, 0.2), P["blades"][1], P["head"])
        if season != "autumn":                               # small prairie flowers
            for _ in range(30 if season == "spring" else 14):
                x, y = r.uniform(0, W), r.uniform(1020, 1330)
                col = r.choice(("#fff6e0", "#f6cf62", "#d9a6d6", "#f0a0a0"))
                for k in range(5):
                    a = k * TAU / 5
                    c.arc(x + math.cos(a) * 5, y + math.sin(a) * 4, 3.6, 0, TAU)
                    c.set_source_rgba(*hexc(col))
                    c.fill()
                c.arc(x, y, 2.6, 0, TAU)
                c.set_source_rgba(*hexc("#e0a53a"))
                c.fill()
        smooth_path(c, [(-60, 1392), (190, 1362), (540, 1346), (900, 1364), (1140, 1392), (1140, 1476), (540, 1500), (-60, 1476)], closed=True)      # bare, trodden earth
        _grad(c, 1340, 1500, [(0, "#d2ae7c"), (1, "#b48c5a")])
        c.fill()
        for _ in range(170):
            x, y = r.uniform(0, W), 1425 + r.gauss(0, 26)
            ellipse(c, x, y, r.uniform(3, 10), r.uniform(2, 5), r.uniform(0, 3))
            c.set_source_rgba(*hexc(r.choice(("#8f6b42", "#e3c79c", "#74552f")))[:3], r.uniform(0.35, 0.75))
            c.fill()
        _grass_blades(c, r, 1500, HH + 40, 420, P["front"], (60, 170), (4, 9))
        return s
    return _cached(("e019prairie", season, seed), build)


def _mound(c, hx, hy):
    smooth_path(c, [(hx - 330, hy + 34), (hx - 210, hy - 18), (hx - 110, hy - 46), (hx, hy - 52), (hx + 110, hy - 46), (hx + 220, hy - 16), (hx + 330, hy + 34),
                    (hx + 180, hy + 70), (hx, hy + 80), (hx - 180, hy + 70)], closed=True)


def _crumbs(c, r, hx, hy, n, rx, y0, y1):
    for _ in range(n):
        x = hx + r.uniform(-rx, rx)
        y = r.uniform(y0, y1)
        if ((x - hx) / 108) ** 2 + ((y - hy) / 34) ** 2 < 1.2 or ((x - hx) / 310) ** 2 + ((y - hy - 14) / 62) ** 2 > 1:
            continue
        ellipse(c, x, y, r.uniform(4, 12), r.uniform(3, 7), r.uniform(0, 3))
        c.set_source_rgba(*hexc(r.choice(("#8a6238", "#dcb985", "#6b4a28", "#c49a66")))[:3], 0.85)
        c.fill()


def burrow_mouth(c, hx=HOLE[0], hy=HOLE[1]):
    """The mound of dug earth and the dark hole (drawn behind her)."""
    r = rng(1902)
    _mound(c, hx, hy)
    _grad(c, hy - 60, hy + 80, [(0, "#cfa672"), (1, "#a87d4c")])
    c.fill_preserve()
    c.set_source_rgba(*hexc("#5c3f22")[:3], 0.55)
    c.set_line_width(3)
    c.stroke()
    _crumbs(c, r, hx, hy, 90, 300, hy - 46, hy + 70)
    ellipse(c, hx, hy, 104, 32)
    g = cairo.LinearGradient(0, hy - 32, 0, hy + 32)
    g.add_color_stop_rgba(0, *hexc("#4a3019"))
    g.add_color_stop_rgba(1, *hexc("#1d1008"))
    c.set_source(g)
    c.fill_preserve()
    c.set_source_rgba(*hexc("#3a2412"))
    c.set_line_width(4)
    c.stroke()


def burrow_lip(c, hx=HOLE[0], hy=HOLE[1]):
    """The near edge of the hole, in front of her: she comes up from behind it."""
    c.save()
    c.rectangle(hx - 340, hy, 680, 140)
    c.clip()
    c.save()
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    _mound(c, hx, hy)
    ellipse(c, hx, hy, 104, 32)
    _grad(c, hy - 60, hy + 80, [(0, "#cfa672"), (1, "#a87d4c")])
    c.fill()
    c.restore()
    _crumbs(c, rng(1902), hx, hy, 90, 300, hy - 46, hy + 70)
    c.restore()
    c.save()
    c.translate(hx, hy)
    c.scale(104, 32)
    c.arc(0, 0, 1, 0, math.pi)
    c.restore()
    c.set_source_rgba(*hexc("#4a3019")[:3], 0.9)
    c.set_line_width(5)
    c.stroke()


def hole_clip(c, hx=HOLE[0], hy=HOLE[1]):
    """Everything above the near rim of the hole: whoever stands in it is cut off there."""
    c.move_to(-200, -400)
    c.line_to(1300, -400)
    c.line_to(1300, hy)
    c.line_to(hx + 104, hy)
    c.save()
    c.translate(hx, hy)
    c.scale(104, 32)
    c.arc(0, 0, 1, 0, math.pi)
    c.restore()
    c.line_to(-200, hy)
    c.close_path()
    c.clip()


def climb_clip(c, hx, hy, drop=0.0):
    """For climbing out: cut off at the near rim, but free to the right of the hole, where her hands and feet land.
    drop lowers the cut until nothing is cut any more (her tail slides out last)."""
    c.move_to(-200, -400)
    c.line_to(1300, -400)
    c.line_to(1300, 1700)
    c.line_to(hx + 104, 1700)
    c.line_to(hx + 104, hy + drop)
    c.save()
    c.translate(hx, hy + drop)
    c.scale(104, 32)
    c.arc(0, 0, 1, 0, math.pi)
    c.restore()
    c.line_to(-200, hy + drop)
    c.close_path()
    c.clip()


def rim_line(c, hx, hy, a):
    """The near edge of the hole, once more in front of her."""
    if a <= 0:
        return
    c.save()
    c.translate(hx, hy)
    c.scale(104, 32)
    c.arc(0, 0, 1, 0.12, math.pi)
    c.restore()
    c.set_source_rgba(*hexc("#4a3019")[:3], 0.9 * a)
    c.set_line_width(5)
    c.stroke()


# ================================================================ underground
def _tunnel(c, w):
    """The way in: from the surface down to the chamber."""
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(168, TOP - 30)
    c.curve_to(150, TOP + 120, 90, TOP + 250, 150, TOP + 360)
    c.curve_to(180, TOP + 430, 230, TOP + 470, 300, TOP + 500)
    c.set_line_width(w)
    c.stroke()


def _chamber(cc, g=0.0):
    x, y, rx, ry = CH
    r = rng(1905)
    pts = []
    for i in range(22):
        a = i * TAU / 22
        k = 1 + 0.030 * math.sin(3 * a + 1) + 0.018 * math.sin(7 * a) + r.uniform(-0.012, 0.012)
        pts.append((x + math.cos(a) * (rx + g) * k, y + math.sin(a) * (ry + g) * k))
    smooth_path(cc, pts, closed=True)


def burrow(season="winter", seed=1903):
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        snow = season in ("winter", "late")
        sky = {"winter": ("#8ba3c4", "#c3d0e2", "#e8ecf3"), "late": ("#a9c1de", "#e3e3e4", "#fbe9c8"), "autumn": ("#f4d9ad", "#f7e7c6", "#eadbac")}[season]
        _grad(c, 100, TOP, [(0, sky[0]), (0.6, sky[1]), (1, sky[2])])
        c.paint()
        dry = ("#c9ac68", "#a08247")
        for _ in range(60):                                  # dry stems standing over the snow
            x, hh = r.uniform(-20, W + 20), r.uniform(60, 190)
            if 90 < x < 250:
                continue
            _blade(c, x, TOP + 20, hh, r.uniform(-0.35, 0.35), r.uniform(6, 13))
            c.set_source_rgba(*mix(hexc(dry[0]), hexc(dry[1]), r.random())[:3], 0.8)
            c.fill()
        c.move_to(-20, TOP)
        for x in range(-20, W + 40, 20):
            c.line_to(x, TOP + 9 * math.sin(x / 140) + 5 * math.sin(x / 52))
        c.line_to(W + 20, HH)
        c.line_to(-20, HH)
        c.close_path()
        _grad(c, TOP, HH, [(0, "#86674a"), (0.18, "#74563b"), (0.6, "#5b412b"), (1, "#3c2a1b")])
        c.fill()
        for k in range(5):                                   # layers in the earth
            y = TOP + 90 + 210 * k
            c.move_to(-20, y)
            for x in range(-20, W + 40, 30):
                c.line_to(x, y + 16 * math.sin(x / 190 + k) + 7 * math.sin(x / 70 + 2 * k))
            c.set_source_rgba(*hexc("#a98660" if k % 2 else "#3d2a1a")[:3], 0.16)
            c.set_line_width(26)
            c.stroke()
        for _ in range(420):
            x, y = r.uniform(0, W), r.uniform(TOP + 30, HH)
            ellipse(c, x, y, r.uniform(3, 15), r.uniform(2, 9), r.uniform(0, 3))
            c.set_source_rgba(*hexc(r.choice(("#9a7a54", "#4b3522", "#b79a72", "#38271a")))[:3], r.uniform(0.2, 0.5))
            c.fill()
        for _ in range(26):                                  # grass roots
            x, y = r.uniform(0, W), TOP + 8
            c.move_to(x, y)
            for _ in range(4):
                nx, ny = x + r.uniform(-36, 36), y + r.uniform(24, 70)
                c.curve_to(x, y + 20, nx, ny - 20, nx, ny)
                x, y = nx, ny
            c.set_source_rgba(*hexc("#cfb58b")[:3], 0.45)
            c.set_line_width(r.uniform(1.6, 3.6))
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke()
        c.save()                                             # tunnel and chamber: a dark rim, then the hollow
        c.move_to(-20, HH)                                   # nothing of the tunnel above the ground line
        for x in range(-20, W + 40, 20):
            c.line_to(x, TOP + 2 + 9 * math.sin(x / 140) + 5 * math.sin(x / 52))
        c.line_to(W + 20, HH)
        c.close_path()
        c.clip()
        c.set_source_rgba(*hexc("#33200f"))
        _tunnel(c, 128)
        _chamber(c, 14)
        c.fill()
        c.set_source_rgba(*hexc("#5c4028"))
        _tunnel(c, 104)
        if season != "autumn":                               # she plugs the way in with earth before the cold
            depth = 150 if season == "winter" else 120
            c.push_group()
            c.save()
            c.move_to(40, TOP - 4)
            for x in range(40, 320, 14):                     # a rough lower end, not a ruled one
                c.line_to(x, TOP + depth + 13 * math.sin(x / 11) + 9 * math.sin(x / 5.3 + 1) + 16 * math.sin((x - 60) / 45))
            c.line_to(320, TOP - 4)
            c.close_path()
            c.clip()
            c.set_source_rgba(*hexc("#7a5b3d"))
            c.paint()
            q = rng(1908)
            for _ in range(90):
                ellipse(c, q.uniform(70, 260), q.uniform(TOP, TOP + depth + 20), q.uniform(6, 17), q.uniform(5, 12), q.uniform(0, 3))
                c.set_source_rgba(*hexc(q.choice(("#93714c", "#5f452c", "#a98761")))[:3], 0.8)
                c.fill()
            c.restore()
            plug = c.pop_group()
            c.push_group()
            c.set_source_rgba(0, 0, 0, 1)
            _tunnel(c, 104)
            hollow = c.pop_group()
            c.set_source(plug)
            c.mask(hollow)
        c.restore()
        _chamber(c)
        g = cairo.RadialGradient(CH[0], CH[1] + 30, 40, CH[0], CH[1], CH[2] * 1.05)
        g.add_color_stop_rgba(0, *hexc("#a9825a"))
        g.add_color_stop_rgba(0.55, *hexc("#80603f"))
        g.add_color_stop_rgba(1, *hexc("#4a3320"))
        c.set_source(g)
        c.fill()
        c.save()
        _chamber(c)
        c.clip()
        for _ in range(120):                                 # scratch marks in the wall
            a, d = r.uniform(math.pi, TAU), r.uniform(0.6, 0.98)
            x, y = CH[0] + CH[2] * d * math.cos(a), CH[1] + CH[3] * d * math.sin(a)
            c.move_to(x, y)
            c.line_to(x + r.uniform(-16, 16), y + r.uniform(5, 16))
            c.set_source_rgba(*hexc(r.choice(("#3c2817", "#b8946a")))[:3], 0.3)
            c.set_line_width(3)
            c.stroke()
        _straw(c, rng(1906), 520, 0)
        c.restore()
        if snow:
            c.move_to(-20, TOP + 10)
            dep = 46 if season == "winter" else 24
            for x in range(-20, W + 40, 20):
                k = clamp(abs(x - 168) / 110) if season == "late" else 1.0
                c.line_to(x, TOP + 9 * math.sin(x / 140) - dep * k - 8 * math.sin(x / 95 + 1) * k)
            for x in range(W + 20, -40, -20):
                c.line_to(x, TOP + 9 * math.sin(x / 140) + 12)
            c.close_path()
            g = cairo.LinearGradient(0, TOP - 60, 0, TOP + 20)
            g.add_color_stop_rgba(0, 1, 1, 1, 1)
            g.add_color_stop_rgba(1, *hexc("#c4d3e8"))
            c.set_source(g)
            c.fill()
        else:
            _grass_blades(c, r, TOP, TOP + 18, 150, ("#cbb06a", "#a1813f"), (26, 74), (4, 8), 0.95)
        return s
    return _cached(("e019burrow", season, seed), build)


def _straw(c, r, n, front):
    """The nest: a bowl of dry grass. front = only the strands that lie before her."""
    x0, y0, rx, ry = CH
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        u = r.uniform(-1, 1)
        rim = FLOOR - 30 - 92 * u * u                         # higher at the sides
        if front:
            y = r.uniform(FLOOR - 24 - 40 * u * u, FLOOR + 58)
        else:
            y = r.uniform(rim, FLOOR + 70)
        x = x0 + u * (rx - 26)
        a = 0.55 * u * -1 + r.uniform(-0.5, 0.5)
        ln = r.uniform(50, 130)
        bend = r.uniform(-16, 16)
        dx, dy = math.cos(a) * ln / 2, math.sin(a) * ln / 2
        for w, col in ((8.0, "#5f4520"), (5.0, r.choice(("#dcbd78", "#c6a25a", "#eed79c", "#b18c48")))):
            c.move_to(x - dx, y - dy)
            c.curve_to(x - dx * 0.3, y - dy * 0.3 + bend, x + dx * 0.3, y + dy * 0.3 + bend, x + dx, y + dy)
            c.set_source_rgba(*hexc(col)[:3], 0.75 if w > 6 else 1)
            c.set_line_width(w)
            c.stroke()


def nest_front():
    def build():
        s, c = new_surface(W, HH)
        c.save()
        _chamber(c)
        c.clip()
        _straw(c, rng(1907), 210, 1)
        c.restore()
        return s
    return _cached(("e019nest",), build)


# ================================================================ inside her
def gut_wall(seed=1910):
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, LINING[0], [(0, "#8a4a3c"), (0.35, "#c98a6a"), (0.75, "#eec39c"), (1, "#f0c8a4")])
        c.paint()
        g = cairo.RadialGradient(540, 860, 40, 540, 860, 720)
        g.add_color_stop_rgba(0, 1, 0.93, 0.78, 0.55)
        g.add_color_stop_rgba(1, 1, 0.93, 0.78, 0)
        c.set_source(g)
        c.paint()
        for k, (yy, col) in enumerate(((430, "#7a3c34"), (350, "#a35a4c"), (270, "#8a463c"))):       # the far wall: soft wide folds
            c.move_to(-20, 0)
            for x in range(-20, W + 40, 20):
                c.line_to(x, yy + 46 * math.sin(x / 150 + 1.7 * k) + 18 * math.sin(x / 61 + k))
            c.line_to(W + 20, 0)
            c.close_path()
            c.set_source_rgba(*hexc(col)[:3], 0.85)
            c.fill()
        for _ in range(70):                                  # out-of-focus crumbs in the soup
            ellipse(c, r.uniform(0, W), r.uniform(480, 1180), r.uniform(8, 34), r.uniform(6, 20), r.uniform(0, 3))
            c.set_source_rgba(*hexc(r.choice(("#c99a62", "#fff0d2", "#b5794f")))[:3], 0.16)
            c.fill()
        c.rectangle(0, LINING[0], W, HH)                     # tissue below the lining
        _grad(c, LINING[0], HH, [(0, "#e7a08e"), (0.3, "#d98a7c"), (1, "#a8564e")])
        c.fill()
        n, w = 5, float(CELL)
        for i in range(n):                                   # one row of tall lining cells, round tops, a nucleus each
            x = -w / 2 + i * w + w / 2
            top = LINING[0] + r.uniform(-5, 5)
            c.move_to(x - w / 2 + 3, LINING[1])
            c.line_to(x - w / 2 + 3, top + 34)
            c.curve_to(x - w / 2 + 8, top - 4, x + w / 2 - 8, top - 4, x + w / 2 - 3, top + 34)
            c.line_to(x + w / 2 - 3, LINING[1])
            c.close_path()
            g = cairo.LinearGradient(0, top, 0, LINING[1])
            g.add_color_stop_rgba(0, *hexc("#fbd8c4"))
            g.add_color_stop_rgba(1, *hexc("#eaa592"))
            c.set_source(g)
            c.fill_preserve()
            c.set_source_rgba(*hexc("#9c5548")[:3], 0.75)
            c.set_line_width(3.2)
            c.stroke()
            ellipse(c, x + r.uniform(-12, 12), lerp(top, LINING[1], 0.60), 50, 40)
            c.set_source_rgba(*hexc("#b5655f")[:3], 0.65)
            c.fill()
            for k in range(25):                              # the brush edge on top
                xx = x - w / 2 + 12 + k * (w - 24) / 24
                yy = top + 6 + 22 * (abs(k - 12) / 12) ** 3
                c.move_to(xx, yy)
                c.line_to(xx, yy - 15)
                c.set_source_rgba(*hexc("#f7c6b0"))
                c.set_line_width(4)
                c.set_line_cap(cairo.LINE_CAP_ROUND)
                c.stroke()
        y0, y1 = VESSEL                                      # the small blood vessel
        for grow, col in ((12, "#8f3a38"), (0, "#cf5a50")):
            c.move_to(-20, y0 - grow)
            for x in range(-20, W + 40, 20):
                c.line_to(x, y0 - grow + 7 * math.sin(x / 170))
            for x in range(W + 20, -40, -20):
                c.line_to(x, y1 + grow + 7 * math.sin(x / 170 + 0.4))
            c.close_path()
            c.set_source_rgba(*hexc(col))
            c.fill()
        return s
    return _cached(("e019gut", seed), build)


def muscle(seed=1911):
    """Long fibres running across, with fine cross stripes. Three gaps in the middle fibre need mending."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, HH, [(0, "#8c3a3a"), (0.5, "#b4534e"), (1, "#7c3234")])
        c.paint()
        ys = [300, 490, 680, 880, 1080, 1270, 1460, 1650, 1840]
        for i, y in enumerate(ys):
            h = 88 if i != 3 else 98
            c.rectangle(-20, y - h, W + 40, 2 * h)
            g = cairo.LinearGradient(0, y - h, 0, y + h)
            for o, col in ((0, "#8e3b3b"), (0.18, "#c96a60"), (0.42, "#eba393"), (0.7, "#cf7468"), (1, "#8a3838")):
                g.add_color_stop_rgba(o, *hexc(col))
            c.set_source(g)
            c.fill()
            c.save()
            c.rectangle(-20, y - h, W + 40, 2 * h)
            c.clip()
            x = -20
            while x < W + 20:                                # the fine cross stripes of muscle
                c.move_to(x, y - h)
                c.curve_to(x + 13, y - h * 0.4, x + 13, y + h * 0.4, x, y + h)
                c.set_source_rgba(*hexc("#93403f")[:3], 0.30)
                c.set_line_width(8)
                c.stroke()
                x += 27
            for k in range(7):                               # threads along the fibre
                yy = y - h + 2 * h * (k + 0.5) / 7
                c.move_to(-20, yy)
                c.curve_to(300, yy + r.uniform(-5, 5), 700, yy + r.uniform(-5, 5), W + 20, yy)
                c.set_source_rgba(1, 0.86, 0.78, 0.16)
                c.set_line_width(3)
                c.stroke()
            c.restore()
            for yy in (y - h, y + h):
                c.move_to(-20, yy)
                c.line_to(W + 20, yy)
                c.set_source_rgba(*hexc("#5c2326")[:3], 0.8)
                c.set_line_width(5)
                c.stroke()
            ellipse(c, r.uniform(100, 980), y - h + 12, 40, 8)        # a nucleus at the edge
            c.set_source_rgba(*hexc("#7c3a52")[:3], 0.6)
            c.fill()
        return s
    return _cached(("e019muscle", seed), build)
