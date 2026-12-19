"""Backgrounds for e025 only. All are 1080 x bg.HH, drawn once and cached. World coordinates (the stage is lifted 170 px).

open_sea()       blue water, nothing but light: no bottom, no reef
seabed()         a plain sandy bottom, ground line SAND
surface()        the water line SURF seen from the side: sky above, sea below; surface_front() = the water in front of her
street()         on the shell at Orzo's scale: one shell plate, filmed over with green, ground line STREET
town()           on the shell at barnacle scale, ground line TOWN
beach(...)       a Florida beach at night, sand from BEACH down; beach_top() = night sand from above
dark_water()     deep blue from above, for the counting scene
moving bits:     rays(), specks(), stream(), swirl(), grains()
"""
import math

import cairo

from engine import backgrounds as bg
from engine.core import TAU, W, clamp, ease, ellipse, hexc, mix, new_surface, rng

HH = bg.HH
SAND = 1395
SURF = 760
STREET = 1340
TOWN = 1400
BEACH = 980


def _grad(c, y0, y1, stops):
    g = cairo.LinearGradient(0, y0, 0, y1)
    for o, h in stops:
        g.add_color_stop_rgba(o, *hexc(h))
    c.set_source(g)


def _blot(c, r, n, y0, y1, cols, rad=(60, 200), a=0.06):
    """Loose watercolour blooms, so no area is a flat computer gradient."""
    for _ in range(n):
        x, y, q = r.uniform(-60, W + 60), r.uniform(y0, y1), r.uniform(*rad)
        col = hexc(r.choice(cols))
        g = cairo.RadialGradient(x, y, 0, x, y, q)
        g.add_color_stop_rgba(0, *col[:3], a)
        g.add_color_stop_rgba(0.55, *col[:3], a * 0.5)
        g.add_color_stop_rgba(1, *col[:3], 0)
        c.set_source(g)
        c.arc(x, y, q, 0, TAU)
        c.fill()


def open_sea():
    def build():
        s, c = new_surface(W, HH)
        _grad(c, 0, HH, [(0, "#c9eef0"), (0.22, "#7fcbdc"), (0.55, "#3f96b8"), (1, "#1c5878")])
        c.paint()
        r = rng(251)
        _blot(c, r, 60, 0, HH, ("#e6fbf8", "#8fd6e2", "#2b7ea4", "#5bb0c8"), (90, 320), 0.07)
        return s
    return bg._cached(("e025_open",), build)


def seabed():
    def build():
        s, c = new_surface(W, HH)
        r = rng(252)
        _grad(c, 0, SAND, [(0, "#b9e6ea"), (0.35, "#79c4d4"), (0.85, "#4d9fb9"), (1, "#6fb0bd")])
        c.paint()
        _blot(c, r, 46, 0, SAND, ("#e6fbf8", "#8fd6e2", "#3a8cae"), (90, 300), 0.07)
        for k, (yy, col) in enumerate(((SAND - 210, "#7fb7bd"), (SAND - 130, "#a5bfa9"))):      # far sand, hazy
            c.move_to(0, HH)
            c.line_to(0, yy + 20)
            for x in range(0, W + 30, 30):
                c.line_to(x, yy + 22 * math.sin(x / 260 + k * 2) + 8 * math.sin(x / 90 + k))
            c.line_to(W, HH)
            c.close_path()
            c.set_source_rgba(*hexc(col)[:3], 0.75)
            c.fill()
        c.move_to(0, HH)
        c.line_to(0, SAND - 60)
        for x in range(0, W + 30, 30):
            c.line_to(x, SAND - 60 + 9 * math.sin(x / 150))
        c.line_to(W, HH)
        c.close_path()
        _grad(c, SAND - 70, HH, [(0, "#d8cba0"), (0.25, "#e7d5a6"), (1, "#c2a877")])
        c.fill()
        _blot(c, r, 40, SAND, HH, ("#f4e7c0", "#c3a873", "#d9c393"), (60, 200), 0.16)
        for k in range(17):                                               # ripples left by the waves
            y = SAND - 30 + k * k * 1.6 + k * 18
            c.move_to(-20, y)
            for x in range(-20, W + 40, 24):
                c.line_to(x, y + (5 + k * 0.5) * math.sin(x / (62 + k * 5) + k * 1.9))
            c.set_source_rgba(*hexc("#9c8354")[:3], 0.20)
            c.set_line_width(3 + k * 0.45)
            c.stroke()
        for _ in range(500):
            x, y = r.uniform(0, W), r.uniform(SAND - 50, HH)
            c.arc(x, y, r.uniform(1.0, 3.0), 0, TAU)
            c.set_source_rgba(*hexc(r.choice(("#fff6da", "#8f7850", "#b89b68")))[:3], 0.45)
            c.fill()
        for _ in range(9):                                                # bits of old shell
            x, y, q = r.uniform(20, W - 20), r.uniform(SAND + 60, SAND + 420), r.uniform(9, 19)
            c.save()
            c.translate(x, y)
            c.rotate(r.uniform(-0.6, 0.6))
            c.move_to(-q, 0)
            c.curve_to(-q, -q * 1.1, q, -q * 1.1, q, 0)
            c.curve_to(q * 0.4, q * 0.4, -q * 0.4, q * 0.4, -q, 0)
            c.set_source_rgba(*hexc(r.choice(("#f3e7d0", "#dcc3a4", "#cfae94")))[:3], 0.95)
            c.fill_preserve()
            c.set_source_rgba(0.35, 0.25, 0.16, 0.6)
            c.set_line_width(2)
            c.stroke()
            c.restore()
        return s
    return bg._cached(("e025_bed",), build)


def surface():
    def build():
        s, c = new_surface(W, HH)
        r = rng(253)
        _grad(c, 0, SURF, [(0, "#79c0ea"), (0.65, "#b9e3f6"), (1, "#eef8f4")])
        c.paint()
        _blot(c, r, 12, 300, SURF - 130, ("#ffffff", "#ffffff"), (70, 170), 0.5)
        _grad(c, SURF, HH, [(0, "#8fd3dc"), (0.10, "#5fb2cb"), (0.5, "#3284a8"), (1, "#184f6e")])
        c.rectangle(0, SURF, W, HH - SURF)
        c.fill()
        _blot(c, r, 40, SURF + 160, HH, ("#e6fbf8", "#8fd6e2", "#2b7ea4"), (90, 280), 0.07)
        return s
    return bg._cached(("e025_surface",), build)


def wave_y(x, t):
    return SURF + 9 * math.sin(x / 120 + t * 1.3) + 5 * math.sin(x / 47 - t * 1.9)


def surface_front(c, t, part=None):
    """The water between us and her: a thin veil and the bright line. Drawn over the turtle."""
    c.move_to(-40, HH)
    for x in range(-40, W + 60, 20):
        c.line_to(x, wave_y(x, t))
    c.line_to(W + 60, HH)
    c.close_path()
    g = cairo.LinearGradient(0, SURF, 0, SURF + 500)
    g.add_color_stop_rgba(0, *hexc("#7cc6d8")[:3], 0.22)
    g.add_color_stop_rgba(1, *hexc("#3a8cae")[:3], 0.10)
    c.set_source(g)
    c.fill()
    for off, a, lw in ((0, 0.95, 5), (14, 0.35, 9)):
        for i, x in enumerate(range(-40, W + 60, 20)):
            (c.move_to if i == 0 else c.line_to)(x, wave_y(x, t) + off)
        c.set_source_rgba(1, 1, 1, a)
        c.set_line_width(lw)
        c.stroke()


def _plate_ground(c, r, y0, scale=1.0, streaks=70):
    """The surface of one shell plate, seen almost along it."""
    c.move_to(0, HH)
    c.line_to(0, y0)
    for x in range(0, W + 20, 20):
        c.line_to(x, y0 + 8 * math.sin(x / 210 + 0.6) + 3 * math.sin(x / 61))
    c.line_to(W, HH)
    c.close_path()
    _grad(c, y0, HH, [(0, "#b8744a"), (0.10, "#9c5a39"), (0.5, "#7d442c"), (1, "#4d291c")])
    c.fill_preserve()
    c.save()
    c.clip()
    _blot(c, r, 40, y0, HH, ("#c98652", "#5c3020", "#a3633f"), (50, 190), 0.16)
    _blot(c, r, 22, y0, y0 + 330, ("#7f8a45", "#95a052"), (50, 150), 0.22)      # the film of algae
    for _ in range(streaks):
        x, y = r.uniform(-100, W), y0 + 12 + (r.random() ** 1.6) * (HH - y0)
        ln = r.uniform(60, 260) * scale
        c.move_to(x, y)
        c.curve_to(x + ln * 0.3, y + r.uniform(-9, 9), x + ln * 0.7, y + r.uniform(-9, 9), x + ln, y + r.uniform(-6, 6))
        c.set_source_rgba(*hexc(r.choice(("#4a2517", "#d8935a", "#5f3120", "#e0a268")))[:3], r.uniform(0.18, 0.42))
        c.set_line_width(r.uniform(2, 6) * scale)
        c.stroke()
    c.restore()
    for i, x in enumerate(range(0, W + 20, 20)):
        (c.move_to if i == 0 else c.line_to)(x, y0 + 8 * math.sin(x / 210 + 0.6) + 3 * math.sin(x / 61))
    c.set_source_rgba(*hexc("#3b1f14"))
    c.set_line_width(6)
    c.stroke()


def _diatom(c, x, y, L, a, al=1.0):
    """A single-celled golden alga: a little glass boat with a stripe."""
    c.save()
    c.translate(x, y)
    c.rotate(a)
    c.move_to(-L, 0)
    c.curve_to(-L * 0.4, -L * 0.36, L * 0.4, -L * 0.36, L, 0)
    c.curve_to(L * 0.4, L * 0.36, -L * 0.4, L * 0.36, -L, 0)
    c.set_source_rgba(*hexc("#c9ac45")[:3], 0.95 * al)
    c.fill_preserve()
    c.set_source_rgba(*hexc("#5f4a18")[:3], al)
    c.set_line_width(max(1.4, L * 0.07))
    c.stroke()
    c.move_to(-L * 0.8, 0)
    c.line_to(L * 0.8, 0)
    c.set_source_rgba(*hexc("#fff0b4")[:3], 0.8 * al)
    c.set_line_width(max(1.2, L * 0.07))
    c.stroke()
    c.restore()


def street():
    """Orzo's scale: about 1 mm across the frame. The out-of-focus cliffs behind are barnacle walls."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(254)
        _grad(c, 0, STREET, [(0, "#a8dbe0"), (0.5, "#6bb3c4"), (1, "#8fb9ae")])
        c.paint()
        _blot(c, r, 40, 0, STREET, ("#e8faf6", "#4e9db4", "#a9dcd9"), (90, 280), 0.10)
        for x0, x1, top, a in ((-260, 250, 500, 0.55), (880, 1420, 380, 0.55)):      # barnacle walls far behind, blurred
            for k in range(9):
                d = k * 7
                c.move_to(x0 - d, STREET + 30)
                c.curve_to(x0 - d + 60, top - d, x1 + d - 100, top - d + 30, x1 + d, STREET + 30)
                c.close_path()
                c.set_source_rgba(*hexc("#d9cdb4")[:3], a / 7)
                c.fill()
        _plate_ground(c, r, STREET, 1.6, 60)
        for _ in range(34):
            x, y = r.uniform(0, W), STREET + 12 + r.random() ** 1.4 * 420
            _diatom(c, x, y, r.uniform(9, 17) * (1 + (y - STREET) / 500), r.uniform(-0.5, 0.5), 0.95)
        return s
    return bg._cached(("e025_street",), build)


def town():
    def build():
        s, c = new_surface(W, HH)
        r = rng(255)
        _grad(c, 0, TOWN, [(0, "#bfe8ec"), (0.45, "#74bfd2"), (1, "#4b9ab3")])
        c.paint()
        _blot(c, r, 40, 0, TOWN, ("#e8faf6", "#4e9db4", "#a9dcd9"), (90, 280), 0.10)
        for k, (yy, col, a) in enumerate(((TOWN - 150, "#8d9c95", 0.6), (TOWN - 70, "#9a7a62", 0.75))):      # the shell curving away
            c.move_to(0, HH)
            c.line_to(0, yy + 60)
            c.curve_to(300, yy - 30, 780, yy - 30, W, yy + 60)
            c.line_to(W, HH)
            c.close_path()
            c.set_source_rgba(*hexc(col)[:3], a)
            c.fill()
        _plate_ground(c, r, TOWN, 0.7, 120)
        return s
    return bg._cached(("e025_town",), build)


def beach():
    """Night on the nesting beach: calm sea, stars, the sand a soft blue-grey."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(256)
        _grad(c, 0, BEACH - 120, [(0, "#131f3a"), (0.55, "#27406a"), (1, "#5a7593")])
        c.paint()
        for _ in range(150):
            x, y = r.uniform(0, W), r.uniform(0, BEACH - 190)
            c.arc(x, y, r.uniform(0.8, 2.6), 0, TAU)
            c.set_source_rgba(1, 0.98, 0.88, r.uniform(0.3, 0.95))
            c.fill()
        g = cairo.RadialGradient(800, 430, 30, 800, 430, 260)
        g.add_color_stop_rgba(0, 1, 0.97, 0.85, 0.40)
        g.add_color_stop_rgba(1, 1, 0.97, 0.85, 0)
        c.set_source(g)
        c.paint()
        c.arc(800, 430, 52, 0, TAU)
        c.set_source_rgba(*hexc("#fbf2d8"))
        c.fill()
        for dx, dy, q in ((-16, -10, 11), (14, 12, 15), (10, -22, 7)):
            c.arc(800 + dx, 430 + dy, q, 0, TAU)
            c.set_source_rgba(*hexc("#e3d6b4")[:3], 0.6)
            c.fill()
        _grad(c, BEACH - 130, BEACH, [(0, "#2c4a6c"), (1, "#3f6585")])
        c.rectangle(0, BEACH - 130, W, 160)
        c.fill()
        for _ in range(70):                                               # the moon's road on the water
            y = r.uniform(BEACH - 124, BEACH - 14)
            x = 800 + r.gauss(0, 34 + (y - BEACH + 130) * 0.6)
            c.move_to(x - 16, y)
            c.line_to(x + 16, y)
            c.set_source_rgba(1, 0.96, 0.82, 0.30)
            c.set_line_width(3)
            c.stroke()
        c.move_to(0, HH)
        c.line_to(0, BEACH + 14)
        for x in range(0, W + 30, 30):
            c.line_to(x, BEACH + 12 * math.sin(x / 170 + 1))
        c.line_to(W, HH)
        c.close_path()
        _grad(c, BEACH - 10, HH, [(0, "#4c5f78"), (0.12, "#7d8494"), (0.5, "#9a9794"), (1, "#6f6d70")])
        c.fill_preserve()
        c.save()
        c.clip()
        _blot(c, r, 46, BEACH, HH, ("#b9b4a8", "#59627a", "#8b8d96"), (60, 220), 0.14)
        for _ in range(900):
            x, y = r.uniform(0, W), r.uniform(BEACH, HH)
            c.arc(x, y, r.uniform(0.8, 2.6), 0, TAU)
            c.set_source_rgba(*hexc(r.choice(("#d9d4c6", "#474d60")))[:3], 0.35)
            c.fill()
        c.restore()
        for i, x in enumerate(range(0, W + 30, 30)):                      # the last thin wash of foam
            (c.move_to if i == 0 else c.line_to)(x, BEACH + 12 * math.sin(x / 170 + 1) - 2)
        c.set_source_rgba(0.93, 0.96, 1.0, 0.75)
        c.set_line_width(7)
        c.stroke()
        return s
    return bg._cached(("e025_beach",), build)


def beach_top():
    """Night sand seen from above."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(257)
        _grad(c, 0, HH, [(0, "#6a7288"), (0.5, "#8a8a90"), (1, "#62657a")])
        c.paint()
        _blot(c, r, 80, 0, HH, ("#b9b4a8", "#59627a", "#9a9698", "#454d68"), (60, 220), 0.14)
        for _ in range(1600):
            x, y = r.uniform(0, W), r.uniform(0, HH)
            c.arc(x, y, r.uniform(0.8, 2.8), 0, TAU)
            c.set_source_rgba(*hexc(r.choice(("#dcd7ca", "#3f465c")))[:3], 0.40)
            c.fill()
        return s
    return bg._cached(("e025_beachtop",), build)


def dark_water():
    def build():
        s, c = new_surface(W, HH)
        r = rng(258)
        g = cairo.RadialGradient(540, 1000, 120, 540, 1040, 1250)
        g.add_color_stop_rgba(0, *hexc("#2f7394"))
        g.add_color_stop_rgba(0.5, *hexc("#1c4d6d"))
        g.add_color_stop_rgba(1, *hexc("#0d2a44"))
        c.set_source(g)
        c.paint()
        _blot(c, r, 50, 0, HH, ("#4f9ab4", "#0d2a44", "#2b6c8c"), (90, 300), 0.08)
        return s
    return bg._cached(("e025_dark",), build)


# ================================================================ moving bits
def rays(c, t, a=0.13, n=7, x0=160, spread=160):
    """Shafts of light from above, slowly sliding."""
    for i in range(n):
        x = x0 + i * spread + 40 * math.sin(t * 0.31 + i * 1.7) - 260
        w = 46 + 26 * math.sin(i * 2.3 + t * 0.4)
        g = cairo.LinearGradient(0, 0, 0, 1500)
        al = a * (0.55 + 0.45 * math.sin(t * 0.7 + i * 2.1))
        g.add_color_stop_rgba(0, 1, 1, 0.93, al)
        g.add_color_stop_rgba(1, 1, 1, 0.93, 0)
        c.move_to(x, 0)
        c.line_to(x + w, 0)
        c.line_to(x + w + 420, 1500)
        c.line_to(x + 250, 1500)
        c.close_path()
        c.set_source(g)
        c.fill()


def specks(c, t, vx=-60.0, vy=0.0, n=60, seed=5, a=0.5, y0=170, y1=2090, r0=(1.4, 4.2)):
    """Drifting specks: they slide backwards past a swimmer, so the swim has speed."""
    r = rng(2600 + seed)
    for _ in range(n):
        x0, yy, q, k = r.uniform(0, W + 80), r.uniform(y0, y1), r.uniform(*r0), r.uniform(0.5, 1.3)
        x = (x0 + vx * k * t) % (W + 80) - 40
        y = y0 + (yy - y0 + vy * k * t + 8 * math.sin(t * 0.8 + x0)) % (y1 - y0)
        c.arc(x, y, q, 0, TAU)
        c.set_source_rgba(1, 1, 0.94, a * k * 0.7)
        c.fill()


def stream(c, t, y0, y1, n=16, seed=1, speed=900.0, a=0.5, L=(90, 260)):
    """Fast water: thin streaks running left to right."""
    r = rng(2700 + seed)
    for _ in range(n):
        ln, yy, k, x0 = r.uniform(*L), r.uniform(y0, y1), r.uniform(0.75, 1.25), r.uniform(0, W + 600)
        x = (x0 + speed * k * t) % (W + 600) - 300
        y = yy + 6 * math.sin(t * 3 + x0)
        g = cairo.LinearGradient(x - ln, 0, x, 0)
        g.add_color_stop_rgba(0, 1, 1, 1, 0)
        g.add_color_stop_rgba(1, 1, 1, 1, a)
        c.move_to(x - ln, y)
        c.curve_to(x - ln * 0.6, y - 5, x - ln * 0.3, y + 5, x, y)
        c.set_source(g)
        c.set_line_width(r.uniform(3, 6))
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()


def swirl(c, t, x, y, rx, ry, a=1.0, n=3, sp=0.9):
    """Slow water: a lazy spiral."""
    for i in range(n):
        ph = t * sp + i * TAU / n
        pts = []
        for k in range(22):
            u = k / 21
            q = 1 - 0.75 * u
            pts.append((x + math.cos(ph + u * 4.2) * rx * q, y + math.sin(ph + u * 4.2) * ry * q))
        for k in range(21):
            c.move_to(*pts[k])
            c.line_to(*pts[k + 1])
            c.set_source_rgba(1, 1, 1, a * 0.75 * math.sin(math.pi * (k + 1) / 22))
            c.set_line_width(5)
            c.stroke()


def grains(c, t, x, y, k, n=90, seed=3, spread=(420, 300), back=1.0, size=(3, 9), a=1.0):
    """A cloud of sand thrown up from (x, y): k 0..1 how far it has spread; it drifts up and over, then sinks."""
    if k <= 0:
        return
    r = rng(2800 + seed)
    for _ in range(n):
        an, d, q, ph = r.uniform(-math.pi * 0.98, -math.pi * 0.08), r.random() ** 0.6, r.uniform(*size), r.uniform(0, 6)
        kk = ease(clamp(k * 1.5 - 0.5 * d))
        px = x + math.cos(an) * spread[0] * d * kk - back * 60 * kk + 14 * math.sin(t * 1.1 + ph)
        py = y + math.sin(an) * spread[1] * d * kk + 16 * math.sin(t * 0.8 + ph * 2)
        ellipse(c, px, py, q, q * 0.8, ph)
        c.set_source_rgba(*mix(hexc("#f1e0b2"), hexc("#b08f5a"), r.random())[:3], a * (0.9 - 0.45 * d) * min(1, k * 4))
        c.fill()


def cloud(c, t, x, y, k, rx=330, ry=190, a=0.5):
    """The soft milky part of the stirred-up sand."""
    if k <= 0:
        return
    r = rng(91)
    for i in range(16):
        dx, dy, q = r.uniform(-1, 1), r.uniform(-1, 0.25), r.uniform(0.35, 0.65)
        px, py, rad = x + dx * rx * k + 12 * math.sin(t * 0.6 + i), y + dy * ry * k, q * ry * (0.4 + 0.8 * k)
        g = cairo.RadialGradient(px, py, 0, px, py, rad)
        g.add_color_stop_rgba(0, 0.93, 0.85, 0.66, a * 0.42)
        g.add_color_stop_rgba(1, 0.93, 0.85, 0.66, 0)
        c.set_source(g)
        c.arc(px, py, rad, 0, TAU)
        c.fill()


