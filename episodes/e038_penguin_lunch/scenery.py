"""Backgrounds and props of episode 038. World = 1080 x bg.HH (2160); scenes are drawn STAGE_LIFT (170) higher on screen.

beach(kind)     a sub-Antarctic island: snowy peaks, tussock hills, grey surf, a colony far off, dark pebbles; kind day | grey | dusk
open_sea()      under the surface, blue; lanternfish() swims in it
soup()          inside the stomach at a bacterium's scale: warm liquid, a bed of fish flakes (its top line = bed_y)
stomach()       the whole organ with folds, fish, waves of squeezing (churn) and acid drops, for the x-ray and the big view
"""
import math

import cairo

from characters import bagel
from characters.papaya import _fill, _lin, _path, _rad, _spline, _stroke, _tube
from engine import style as styles
from engine.backgrounds import HH, _cached, _grad
from engine.core import TAU, W, clamp, ellipse, hexc, lerp, mix, new_surface, rng, smooth_path

INK = hexc("#241a18")
GROUND = 1500.0


def ill():
    return styles.get("illustrated")


# ================================================================ the island
def _ridge(c, r, y, amp, step, col, seed, snow=None):
    pts = [(-40, y + amp * 0.4)]
    x = -40
    while x < W + 80:
        x += r.uniform(step * 0.6, step * 1.4)
        pts.append((x, y - r.uniform(-0.2, 1.0) * amp))
    c.move_to(-40, HH)
    for p in pts:
        c.line_to(*p)
    c.line_to(W + 80, HH)
    c.close_path()
    c.set_source(col)
    c.fill_preserve()
    if snow:
        c.save()
        c.clip()
        for (a, b), (d, e) in zip(pts, pts[1:]):              # snow lies in the hollows and on the lit side
            for _ in range(7):
                u, h = r.random(), r.uniform(20, amp * 1.1)
                px, py = lerp(a, d, u), lerp(b, e, u)
                c.move_to(px, py - 6)
                c.line_to(px + r.uniform(16, 44), py + h)
                c.line_to(px - r.uniform(4, 30), py + h * r.uniform(0.6, 1.1))
                c.close_path()
                c.set_source_rgba(*hexc(snow)[:3], 0.62)
                c.fill()
        c.restore()
    c.new_path()
    return pts


def _peaks(c):
    """Sharp island mountains: a lit and a shaded side, snow down to a ragged line."""
    for tone, base, tops in ((0.55, 850, ((60, 640, 210), (300, 590, 240), (560, 655, 220), (830, 575, 260), (1060, 650, 220))), (0.0, 900, ((-30, 700, 220), (190, 660, 200), (450, 720, 190), (700, 665, 215), (960, 690, 230)))):
        r = rng(int(tone * 100) + 7)
        haze = hexc("#cdd9df")
        for px, py, w in tops:
            def side(sg):
                q = [(px, py)]
                for i in range(1, 9):
                    u = i / 8
                    q.append((px + sg * w * (u ** 1.08) + r.uniform(-9, 9), lerp(py, base + 60, u) + r.uniform(-9, 9)))
                return q
            L, R = side(-1), side(1)
            _fill(c, L + [(px, base + 60)], mix(hexc("#8595a8"), haze, tone))
            mid = [(px + r.uniform(-16, 16) + 10 * i / 8, lerp(py, base + 60, i / 8)) for i in range(9)]
            mid[0] = (px, py)
            _fill(c, R + mid[::-1], mix(hexc("#66778d"), haze, tone))
            for poly, col in ((L, "#fbfdfd"), (R, "#cfdce8")):
                n = 6
                low = [(lerp(poly[n][0], mid[n][0], j / 8), lerp(poly[n][1], mid[n][1], j / 8) + r.uniform(-9, 9)) for j in range(9)]      # no pointed teeth: they read as pine trees
                _fill(c, poly[:n] + low + mid[:n][::-1], mix(hexc(col), haze, tone * 0.7))
            for j in range(11):                               # bare rock: thin ribs running down the slope
                u = r.uniform(0.25, 0.75)
                v = r.uniform(-0.62, 0.62)
                x, y, h_ = px + v * w * u, lerp(py, base, u), r.uniform(26, 58)
                dx = v * w * h_ / (base - py)
                _fill(c, [(x, y), (x + dx * 0.5 + r.uniform(3, 7), y + h_ * 0.45), (x + dx, y + h_), (x + dx * 0.5 - r.uniform(2, 5), y + h_ * 0.6)], mix(hexc("#74869b"), haze, tone), 0.5)


def beach(kind="day"):
    def build():
        s, c = new_surface(W, HH)
        r = rng(38)
        sky = {"day": ("#a9c6d8", "#dfe9ea", "#f6eedd"), "grey": ("#93a3b0", "#c3ccd1", "#e2e3df"), "dusk": ("#7f86ae", "#e2a99a", "#ffd9a4")}[kind]
        _grad(c, 150, 960, [(0, sky[0]), (0.6, sky[1]), (1, sky[2])])
        c.paint()
        for _ in range(26):                                  # long soft clouds
            x, y = r.uniform(-100, W + 100), r.uniform(230, 700)
            ellipse(c, x, y, r.uniform(140, 330), r.uniform(12, 34), r.uniform(-0.04, 0.04))
            c.set_source_rgba(1, 1, 1, 0.16)
            c.fill()
        _peaks(c)
        _ridge(c, rng(9), 905, 80, 120, _lin((0, 800), (0, 1010), [(0, hexc("#7f9277"), 1), (1, hexc("#a9b48f"), 1)]), 2)
        for _ in range(420):                                 # tussock grass
            x, y = r.uniform(-10, W + 10), r.uniform(890, 985)
            h = r.uniform(8, 22)
            _stroke(c, [(x, y), (x + r.uniform(-7, 7), y - h)], 2.6, mix(hexc("#6f8159"), hexc("#c2bd86"), r.random()), 0.55)
        _grad(c, 975, 1130, [(0, "#8fa9b3"), (0.6, "#7798a6"), (1, "#a9bfc4")])
        c.rectangle(0, 975, W, 155)
        c.fill()
        for _ in range(60):
            x, y = r.uniform(-40, W), r.uniform(985, 1100)
            _stroke(c, [(x, y), (x + r.uniform(30, 110), y + r.uniform(-2, 2))], 3, hexc("#e9f1f1"), 0.35)
        c.move_to(-10, 1118)                                 # pebble beach
        for x in range(-10, W + 40, 30):
            c.line_to(x, 1118 + 9 * math.sin(x / 90) + 5 * math.sin(x / 31))
        c.line_to(W + 40, HH)
        c.line_to(-10, HH)
        c.close_path()
        c.set_source(_lin((0, 1110), (0, HH), [(0, hexc("#9b938c"), 1), (0.25, hexc("#8b827b"), 1), (1, hexc("#645c59"), 1)]))
        c.fill()
        n = 1500
        for i in range(n):                                   # stones, bigger towards us
            u = (i / n) ** 1.25
            y = 1132 + (HH - 1100) * u
            k = lerp(3, 24, u) * r.uniform(0.6, 1.4)
            x = r.uniform(-20, W + 20)
            col = mix(hexc(r.choice(("#8a817b", "#a79d93", "#6f6864", "#b9aea2", "#7b7f84"))), hexc("#645c59"), 0.25)
            ellipse(c, x, y + k * 0.25, k * 1.35, k * 0.72, r.uniform(-0.2, 0.2))
            c.set_source_rgba(0.14, 0.11, 0.10, 0.28)
            c.fill()
            ellipse(c, x, y, k * 1.3, k * 0.66, r.uniform(-0.2, 0.2))
            c.set_source_rgba(*col[:3], 0.95)
            c.fill()
            ellipse(c, x - k * 0.3, y - k * 0.2, k * 0.6, k * 0.2)
            c.set_source_rgba(1, 1, 1, 0.13)
            c.fill()
        if kind != "day":
            c.set_source_rgba(*((0.30, 0.36, 0.45, 0.20) if kind == "grey" else (0.98, 0.62, 0.38, 0.16)))
            c.paint()
        return s
    return _cached(("e038_beach", kind), build)


def birds(kind="day"):
    """Other king penguins far behind, by the water (small, feet on their own ground line), on a clear layer: paint them after the surf."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(21)
        spots = [(r.uniform(-20, W + 20), 1186 + 74 * (i / 26)) for i in range(26)]
        for i, (x, y) in enumerate(spots):
            k = lerp(0.085, 0.145, (y - 1186) / 74)
            bagel.draw(c, ill(), x, y, k, nod=r.uniform(0.2, 0.7), bend=r.choice((0, 0, 0.2, 0.7)), mirror=r.random() < 0.5, seed=i % 5, shadow=False)
        c.set_operator(cairo.OPERATOR_ATOP)                  # a little haze over them
        c.rectangle(0, 975, W, 300)
        c.set_source(_lin((0, 975), (0, 1275), [(0, hexc("#dfe6e6"), 0.42), (1, hexc("#dfe6e6"), 0.0)]))
        c.fill()
        return s
    return _cached(("e038_birds", kind), build)


def colony(kind="day"):
    """The beach with the other penguins (no moving surf)."""
    def build():
        s, c = new_surface(W, HH)
        for layer in (beach(kind), birds(kind)):
            c.set_source_surface(layer, 0, 0)
            c.paint()
        return s
    return _cached(("e038_colony", kind), build)


def surf(c, t, y=1128.0, a=1.0):
    """The edge of the sea: a wave that runs up the pebbles and slides back."""
    k = 0.5 + 0.5 * math.sin(t * 1.15)
    line = [(x, y + 40 * k + 9 * math.sin(x / 70 + t * 0.7) + 5 * math.sin(x / 26 - t)) for x in range(-20, W + 41, 20)]
    c.move_to(-20, y - 12)
    for p in line:
        c.line_to(*p)
    c.line_to(W + 20, y - 12)
    c.close_path()
    c.set_source_rgba(*hexc("#9db7be")[:3], 0.62 * a)
    c.fill()
    _stroke(c, line, 9, hexc("#ffffff"), 0.82 * a)
    _stroke(c, [(x, q - 14 - 4 * math.sin(x / 40)) for x, q in line], 4, hexc("#ffffff"), 0.42 * a)


def wind_snow(c, t, a=1.0, n=90):
    r = rng(15)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        v, y0, sz = r.uniform(520, 980), r.uniform(180, 1700), r.uniform(2.5, 6)
        x = W + 60 - (r.uniform(0, W + 160) + v * t) % (W + 160)
        y = y0 + 26 * math.sin(t * 2 + i) + (W - x) * 0.10
        c.move_to(x, y)
        c.line_to(x + sz * 3.4, y - sz * 0.5)
        c.set_source_rgba(1, 1, 1, 0.75 * a)
        c.set_line_width(sz)
        c.stroke()


# ================================================================ the sea
def open_sea():
    def build():
        s, c = new_surface(W, HH)
        r = rng(8)
        _grad(c, 150, HH, [(0, "#9fd3dc"), (0.16, "#4f9fb8"), (0.5, "#23688c"), (1, "#123a5c")])
        c.paint()
        for i in range(9):                                   # light rays
            x = -100 + i * 150 + r.uniform(-30, 30)
            c.move_to(x, 150)
            c.line_to(x + r.uniform(40, 90), 150)
            c.line_to(x + 420 + r.uniform(0, 130), HH)
            c.line_to(x + 250, HH)
            c.close_path()
            c.set_source(_lin((0, 150), (0, 1500), [(0, hexc("#ffffff"), 0.16), (1, hexc("#ffffff"), 0)]))
            c.fill()
        return s
    return _cached("e038_sea", build)


FISH = hexc("#8796a8")


def lanternfish(c, x, y, s=1.0, ang=0.0, t=0.0, fresh=1.0, eye=True, swim=0.0):
    """A lanternfish (about 9 cm): big eye, blunt head, silver-blue flank, small light organs along the belly. 220 units long, faces right."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    w = swim * math.sin(t * 13)
    top = [(108, -4), (96, -26), (66, -38), (20, -40), (-34, -26), (-74, -9)]
    bot = [(-74, 9), (-34, 24), (20, 36), (66, 36), (98, 20)]
    b = _spline([(a, q + w * 8 * clamp((20 - a) / 90)) for a, q in top + bot], 6, closed=True)
    tl = [(-68, -7 + 8 * w), (-112, -34 + 18 * w), (-101, 2 + 18 * w), (-112, 34 + 18 * w), (-68, 7 + 8 * w)]
    base, back = mix(hexc("#9c8f72"), FISH, fresh), mix(hexc("#6d6248"), hexc("#46566e"), fresh)
    for q in (tl, [(24, -38), (2, -64), (-20, -52), (-26, -29)], [(-8, 30), (-22, 50), (-44, 40), (-42, 21)]):
        _stroke(c, q, 5, INK, 1, close=True)
        _fill(c, q, mix(base, back, 0.4))
    _stroke(c, b, 6, INK, 1, close=True)
    _path(c, b)
    c.set_source(_lin((0, -40), (0, 38), [(0, back, 1), (0.42, base, 1), (0.75, mix(base, hexc("#f2f5f7"), 0.75), 1), (1, base, 1)]))
    c.fill()
    c.save()
    _path(c, b)
    c.clip()
    for i in range(9):                                       # big smooth scales
        for j in range(5):
            c.arc(-60 + i * 15 + (j % 2) * 7, -26 + j * 13, 8.5, -1.2, 1.2)
            c.set_source_rgba(*mix(back, hexc("#ffffff"), 0.35)[:3], 0.35)
            c.set_line_width(1.8)
            c.stroke()
    c.restore()
    for i in range(8):                                       # light organs
        c.arc(74 - i * 17, 26 - 0.10 * (i - 2) ** 2, 3.6, 0, TAU)
        c.set_source_rgba(*mix(hexc("#a89a70"), hexc("#bff0ff"), fresh)[:3], 0.95)
        c.fill()
    _stroke(c, [(56, -34), (48, -6), (56, 28)], 3, INK, 0.5)
    _stroke(c, [(105, 6), (90, 13), (76, 13)], 3.4, INK, 0.85)
    if eye:
        c.arc(82, -10, 15, 0, TAU)
        c.set_source_rgba(*hexc("#e9eef0"))
        c.fill_preserve()
        c.set_source_rgba(*INK[:3], 1)
        c.set_line_width(3.4)
        c.stroke()
        c.arc(82, -10, 8.5, 0, TAU)
        c.fill()
        c.arc(79, -13, 3, 0, TAU)
        c.set_source_rgba(1, 1, 1, 0.95)
        c.fill()
    c.restore()


# ================================================================ the stomach
MEAL = [(-34, 96, 0.52, 0.25), (34, 104, 0.52, 2.9), (0, 58, 0.55, -0.15), (-40, 20, 0.50, 2.75), (36, 12, 0.52, 0.35), (-4, -26, 0.52, -0.30), (30, -62, 0.46, 2.85), (-34, -70, 0.42, 0.4)]


def stomach(c, t, churn=1.0, acid=1.0, fresh=1.0, level=1.0, ox=None, oy=None, glow=0.0):
    """The stomach in Bagel's body units, centred on bagel.STOMACH: a muscular bag with folds, full of fish."""
    cx, cy, rx, ry = bagel.STOMACH
    cx, cy = cx if ox is None else ox, cy if oy is None else oy
    c.save()
    c.set_source(_rad(cx, cy, 10, 230, [(0, hexc("#e79a8c"), 1), (1, hexc("#a34d55"), 1)]))
    c.paint()
    c.translate(cx, cy)

    def edge(a):
        w = churn * (0.085 * math.sin(3 * a - t * 5.5) + 0.035 * math.sin(5 * a + t * 4))
        k = 0.88 + w + 0.018 * math.sin(9 * a)
        return rx * k * math.cos(a), ry * k * math.sin(a)
    out = [edge(TAU * i / 90) for i in range(90)]
    _stroke(c, out, 20, hexc("#8e3b46"), 1, close=True)
    _path(c, out)
    c.set_source(_rad(0, -20, 10, 170, [(0, hexc("#ffd9b8"), 1), (0.65, hexc("#f4b498"), 1), (1, hexc("#cf7a74"), 1)]))
    c.fill()
    _stroke(c, out, 11, hexc("#d98483"), 1, close=True)
    c.save()
    _path(c, out)
    c.clip()
    for i in range(-3, 4):                                   # long folds
        q = [(i * 26 + 7 * math.sin(v * 3 + i + churn * math.sin(t * 2)), -170 + 340 * v) for v in [j / 14 for j in range(15)]]
        _stroke(c, q, 7, hexc("#c46f6b"), 0.28)
    n = int(round(len(MEAL) * level))
    for i, (x, y, k, a) in enumerate(MEAL[:n]):
        j = churn * 9
        lanternfish(c, x + j * math.sin(t * 3.1 + i * 1.9), y + j * 0.7 * math.cos(t * 2.7 + i), k, a + 0.12 * churn * math.sin(t * 2 + i), t, fresh)
    _stroke(c, out, 27, hexc("#8e3b46"), 0.55, close=True)     # the wall's rim lies over the fish
    _stroke(c, out, 22, hexc("#d98483"), 1, close=True)
    if acid > 0.01:
        r = rng(6)
        for i in range(16):                                  # drops of acid from the wall
            a, off = r.uniform(0, TAU), r.random()
            u = (t * 0.55 + off) % 1.0
            x, y = edge(a)
            ellipse(c, x * (0.93 - 0.5 * u), y * (0.93 - 0.5 * u), 6.5 * (1 - 0.4 * u), 8.5 * (1 - 0.4 * u))
            c.set_source_rgba(*hexc("#c9e04a")[:3], 0.95 * acid * (1 - u))
            c.fill_preserve()
            c.set_source_rgba(*hexc("#6d7f16")[:3], 0.7 * acid * (1 - u))
            c.set_line_width(1.8)
            c.stroke()
    if glow > 0:
        c.set_source(_rad(0, 0, 10, 170, [(0, hexc("#ffe58e"), 0.65 * glow), (1, hexc("#ffe58e"), 0)]))
        c.paint()
    c.restore()
    c.restore()


# ================================================================ inside, at a bacterium's scale
def bed_y(x):
    return 1330 + 22 * math.sin(x / 190 + 0.6) + 9 * math.sin(x / 61)


def soup():
    def build():
        s, c = new_surface(W, HH)
        r = rng(52)
        _grad(c, 150, HH, [(0, "#b9605a"), (0.24, "#e39a7c"), (0.48, "#fbd6a8"), (0.68, "#eeb088"), (1, "#a9564e")])
        c.paint()
        for _ in range(16):                                  # the folded wall, far out of focus
            x = r.uniform(-60, W + 60)
            c.set_source(_rad(x, r.uniform(180, 520), 10, r.uniform(120, 230), [(0, hexc("#c9706a"), 0.34), (1, hexc("#c9706a"), 0)]))
            c.paint()
        for _ in range(46):                                  # blurred crumbs and oil drops
            x, y, q = r.uniform(0, W), r.uniform(350, 1250), r.uniform(12, 60)
            c.set_source(_rad(x, y, q * 0.2, q, [(0, hexc("#fff0c8"), 0.34), (0.8, hexc("#fff0c8"), 0.16), (1, hexc("#fff0c8"), 0)]))
            c.paint()
        for k, (dy, a, b) in enumerate((( -70, "#d9917c", "#b46a5e"), (0, "#f4c8b4", "#c98374"))):      # fish meat: rows of muscle flakes
            def top(x, dy=dy, k=k):
                return bed_y(x + 170 * (1 - k)) + dy
            c.move_to(-20, HH)
            for x in range(-20, W + 31, 15):
                c.line_to(x, top(x))
            c.line_to(W + 30, HH)
            c.close_path()
            c.set_source(_lin((0, 1250), (0, 1900), [(0, hexc(a), 1), (1, hexc(b), 1)]))
            c.fill_preserve()
            c.save()
            c.clip()
            for i in range(-3, 15):
                x0 = i * 98 + 40 * (1 - k)
                q = [(x0 + 58 * math.sin(v * math.pi), 1180 + 800 * v) for v in [j / 12 for j in range(13)]]
                _stroke(c, q, 15, hexc("#fff1e4"), 0.50 if k else 0.25)
                _stroke(c, [(x + 9, y) for x, y in q], 4, hexc("#b86f62"), 0.30)
                if k:
                    for j in range(26):
                        y = 1290 + j * 30
                        x = x0 + 58 * math.sin(math.pi * (y - 1180) / 800)
                        _stroke(c, [(x + 18, y), (x + 86, y + 10)], 2.2, hexc("#d48f80"), 0.45)
            c.restore()
            c.new_path()
            if k:
                line = [(x, top(x)) for x in range(-20, W + 31, 15)]
                _stroke(c, line, 7, hexc("#fff3e6"), 0.75)
                _stroke(c, [(x, y - 5) for x, y in line], 4, hexc("#8f4a42"), 0.85)
        return s
    return _cached("e038_soup", build)


def motes(c, t, n=34, a=1.0, seed=3):
    """Crumbs drifting in the warm liquid."""
    r = rng(seed)
    for i in range(n):
        x = (r.uniform(0, W + 120) + 16 * t * r.uniform(0.4, 1.3)) % (W + 120) - 60
        y = r.uniform(420, 1270) + 16 * math.sin(t * 0.9 + i * 1.7)
        q = r.uniform(3, 9)
        ellipse(c, x, y, q * 1.3, q, i + t * 0.3)
        c.set_source_rgba(*(hexc("#fff3d6") if i % 3 else hexc("#c77a62"))[:3], 0.55 * a)
        c.fill()


def flake(c, x, y, s, ang, bites=0.0, bad=0.0):
    """A loose flake of fish meat; bites 0..1 eats it from the left. 200 x 110 units."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    k = lerp(-100, 70, bites)
    left = [(k, -34), (k + 16, -20), (k + 2, -4), (k + 17, 12), (k + 3, 28)] if bites > 0.02 else [(-100, -30), (-108, 0), (-98, 30)]
    q = left + [(max(k + 20, -50), 50), (max(k + 26, 10), 54), (86, 40), (104, 6), (92, -34), (max(k + 26, 30), -52), (max(k + 20, -50), -48)]
    q = _spline(q, 5, closed=True)
    _stroke(c, q, 7, INK, 0.95, close=True)
    a, b = mix(hexc("#fbdccb"), hexc("#b9b07a"), bad), mix(hexc("#e59f8c"), hexc("#7f7a45"), bad)
    _path(c, q)
    c.set_source(_lin((0, -52), (0, 54), [(0, a, 1), (1, b, 1)]))
    c.fill()
    c.save()
    _path(c, q)
    c.clip()
    for i in range(-2, 5):
        _stroke(c, _spline([(i * 44 - 40, -60), (i * 44 - 8, 0), (i * 44 - 40, 60)], 5), 9, hexc("#fff4ea"), 0.62)
        _stroke(c, _spline([(i * 44 - 33, -60), (i * 44, 0), (i * 44 - 33, 60)], 5), 2.6, hexc("#b9705f"), 0.40)
    c.restore()
    c.restore()


def thermometer(c, x, y, h, k, a=1.0):
    """k 0..1 = how high the red stands."""
    c.push_group()
    from engine.core import rounded_rect
    rounded_rect(c, x - 24, y - h, 48, h + 20, 24)
    c.set_source_rgba(*hexc("#fffaf0"))
    c.fill_preserve()
    c.set_source_rgba(*INK[:3], 1)
    c.set_line_width(6)
    c.stroke()
    c.arc(x, y + 34, 42, 0, TAU)
    c.set_source_rgba(*INK[:3], 1)
    c.fill()
    c.arc(x, y + 34, 36, 0, TAU)
    c.set_source(_rad(x - 10, y + 22, 3, 40, [(0, hexc("#ff9a86"), 1), (1, hexc("#d9402f"), 1)]))
    c.fill()
    top = lerp(y - 10, y - h + 40, k)
    rounded_rect(c, x - 10, top, 20, y + 20 - top, 10)
    c.set_source_rgba(*hexc("#df4a38"))
    c.fill()
    for i in range(6):
        yy = lerp(y - 20, y - h + 40, i / 5)
        _stroke(c, [(x + 12, yy), (x + 22, yy)], 4, INK, 0.7)
    c.pop_group_to_source()
    c.paint_with_alpha(a)
