"""CHEDDAR — a bacterium from the hoopoe's smelly oil (Enterococcus faecalis, "she"). A plump cheddar-orange oval with a thick
pale coat, nearly always with a sister stuck to her. Cosy, friendly, a good house guest.

Must-haves:
  1. an egg-shaped ball, only a little longer than wide; she lives in PAIRS (sometimes a chain of four), the two long ways in line
  2. a thick smooth wall all round: a pale rim, then the dark line
  3. no tail, no hairs, no legs: she cannot swim, she only drifts and jiggles
  4. splits straight across the middle into two; the halves stay stuck together
  5. makes "germ-killers": tiny mint-green beads that leave her through the wall

draw(c, st, x, y, s, ...)   (x, y) = the middle of Cheddar's own cell, about 120 x 104 at s = 1; her sister sticks to her left side.
     ang, phase (seconds), blink, happy, look, munch 0..1, sister 0..1 (0 = alone), divide 0..1 (a new sister is pinched off), alpha,
     glow 0..1 (a soft light rim, so she can be found in a wide shot)
draw_sister(c, x, y, s, ang, seed, pair=True, alpha)   plain pairs without a face, cheap enough for a crowd
draw_other(c, x, y, s, ang, kind, seed, alpha)   the many other kinds in the oil: muted round and rod shapes (kind 0..4)
draw_germ(c, x, y, s, ang, phase, weak, alpha)   a harmful germ: a cold violet rod with fine hairs; weak 0..1 = stopped, pale
draw_killer(c, x, y, r, a)   one bead of germ-killer
"""
import math

import cairo

from engine.core import TAU, Palette, clamp, ease, ellipse, hexc, lerp, mix, rng

NAME = "Cheddar"
SPECIES = "bacterium"
PAL = Palette("#f0a43c", "#ffd98c", "#c9701f", "#6a3410")
RIM = hexc("#ffe9bd")
KILLER = hexc("#9ff0c8")
GERM = Palette("#8a7fc4", "#c6bfe8", "#564b92", "#2b2450")
OTHERS = [("rod", Palette("#b8a06a", "#dccb9c", "#80693c", "#43351a")), ("dot", Palette("#c78f84", "#e6bfb4", "#915c52", "#4a2a24")),
          ("rod", Palette("#9aa67a", "#c7cfab", "#66724a", "#333b20")), ("dot", Palette("#d8c9a4", "#f1e8cf", "#a08f68", "#544729")),
          ("rod", Palette("#b98a5a", "#dcb88e", "#805830", "#422a14"))]
RX, RY = 60, 52
GAP = 101                                # distance between the middles of two sisters


def _rad(c, x, y, r0, r1, stops, only=False):
    g = cairo.RadialGradient(x, y, r0, x, y, r1)
    for o, col, a in stops:
        g.add_color_stop_rgba(o, col[0], col[1], col[2], a)
    c.set_source(g)
    if not only:
        c.paint()


def _cells(c, cells, pal, phase, plain=False):
    """Balls that hold together: one dark line round all of them, one pale wall, then each warm inside with its grains.
    cells = [(x, y, rx, ry, seed)]."""
    for grow, col in ((3.4, pal.line), (0.0, mix(RIM, pal.light, 0.30))):
        for x, y, rx, ry, _ in cells:
            ellipse(c, x, y, rx + grow, ry + grow, 0)
            c.set_source_rgba(*col[:3], 1)
            c.fill()
        for (x, y, rx, ry, _), (x1, y1, rx1, ry1, _) in zip(cells, cells[1:]):      # a soft waist where two sisters hold on
            if abs(x1 - x) > 0.8 * RX:
                xm, w = (x + x1) / 2, 20 + grow
                c.move_to(xm - 26, -w - 13)
                c.curve_to(xm - 8, -w + 1, xm + 8, -w + 1, xm + 26, -w - 13)
                c.line_to(xm + 26, w + 13)
                c.curve_to(xm + 8, w - 1, xm - 8, w - 1, xm - 26, w + 13)
                c.close_path()
                c.set_source_rgba(*col[:3], 1)
                c.fill()
    for x, y, rx, ry, seed in sorted(cells, key=lambda q: -abs(q[0])):      # Cheddar herself last
        ellipse(c, x, y, rx - 5.5, ry - 5.5, 0)
        c.set_source_rgba(*mix(pal.dark, pal.base, 0.35)[:3], 1)
        c.set_line_width(2.2)
        c.stroke_preserve()
        c.save()
        c.clip()
        _rad(c, x - rx * 0.28, y - ry * 0.42, 2, rx * 1.35, [(0, pal.light, 1), (0.42, pal.base, 1), (1, pal.dark, 1)])
        r = rng(seed)
        for i in range(8 if plain else 18):
            a, d = r.uniform(0, TAU), math.sqrt(r.random()) * 0.80
            w = 1.5 * math.sin(phase * 1.2 + i)
            c.arc(x + rx * d * math.cos(a) + w, y + ry * d * math.sin(a), r.uniform(1.6, 3.4), 0, TAU)
            c.set_source_rgba(*(pal.dark if i % 3 else pal.light)[:3], 0.36)
            c.fill()
        c.restore()
        if not plain:                                        # a wet shine
            c.save()
            c.translate(x - rx * 0.30, y - ry * 0.56)
            c.rotate(-0.35)
            ellipse(c, 0, 0, rx * 0.28, ry * 0.10, 0)
            c.restore()
            c.set_source_rgba(1, 1, 1, 0.60)
            c.fill()


def draw(c, st, x, y, s=1.0, ang=0.0, phase=0.0, blink=False, happy=0.8, look=(0.0, 0.0), munch=0.0, sister=1.0, divide=0.0, alpha=1.0, glow=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(ang + 0.05 * math.sin(phase * 1.1))
    c.scale(s, s)
    if alpha < 1:
        c.push_group()
    b = 0.012 * math.sin(phase * 2.2)
    cells = []
    if sister > 0:
        k = ease(clamp(sister))
        cells.append((-GAP * k, 1.2 * math.sin(phase * 1.3), RX * 0.96 * k, RY * 0.96 * k, 12))
    cells.append((0, 0, RX * (1 + b), RY * (1 - b), 7))
    if divide > 0:                                           # a new one, pinched off on the right
        k = ease(clamp(divide))
        cells.append((GAP * k, 0, RX * lerp(0.9, 0.95, k), RY * lerp(0.9, 0.95, k), 31))
    if glow > 0:                                             # a soft light rim: finds her among her sisters in a wide shot
        for x1, y1, rx1, ry1, _ in cells:
            ellipse(c, x1, y1, rx1 + 34, ry1 + 34, 0)
            c.save()
            c.clip()
            _rad(c, x1, y1, ry1 * 0.9, rx1 + 34, [(0, (1.0, 0.95, 0.74), 0.85 * glow), (0.35, (1.0, 0.92, 0.66), 0.45 * glow), (1, (1.0, 0.90, 0.60), 0.0)])
            c.restore()
    _cells(c, cells, PAL, phase)
    for dx in (-18, 18):
        st.eye(c, dx, -3, 11.5, 0.1 if blink else 1.0, look)
    for dx in (-33, 33):
        ellipse(c, dx, 14, 9, 7, 0)
        c.save()
        c.clip()
        _rad(c, dx, 14, 0, 10, [(0, (0.95, 0.30, 0.25), 0.50), (1, (0.95, 0.30, 0.25), 0.0)])
        c.restore()
    if munch > 0.35:
        ellipse(c, 0, 18, 8.5, 3 + 8 * munch)
        c.set_source_rgba(*hexc("#5a2412"))
        c.fill()
        ellipse(c, 0, 19.5 + 6 * munch, 4.6, 0.4 + 2.6 * munch)
        c.set_source_rgba(*hexc("#f08f7c"))
        c.fill()
    else:
        st.smile(c, 0, 13, 19, col=hexc("#5a2412"), k=happy)
    if alpha < 1:
        c.pop_group_to_source()
        c.paint_with_alpha(alpha)
    c.restore()


def draw_sister(c, x, y, s=1.0, ang=0.0, seed=0, pair=True, phase=0.0, alpha=1.0):
    c.save()
    c.translate(x, y)
    c.rotate(ang + 0.06 * math.sin(phase * 1.2 + seed))
    c.scale(s, s)
    if alpha < 1:
        c.push_group()
    k = 0.92 + 0.10 * ((seed * 0.618) % 1)
    cells = [(-GAP / 2, 0, RX * k, RY * k, 100 + seed), (GAP / 2, 0, RX * (1.9 - k), RY * (1.9 - k), 200 + seed)] if pair else [(0, 0, RX * k, RY * k, 100 + seed)]
    _cells(c, cells, PAL, phase, True)
    if alpha < 1:
        c.pop_group_to_source()
        c.paint_with_alpha(alpha)
    c.restore()


def _rod(c, half, r):
    c.new_sub_path()
    c.arc(half - r, 0, r, -math.pi / 2, math.pi / 2)
    c.arc(-half + r, 0, r, math.pi / 2, math.pi * 1.5)
    c.close_path()


def draw_other(c, x, y, s=1.0, ang=0.0, kind=0, seed=0, phase=0.0, alpha=1.0):
    shape, pal = OTHERS[kind % len(OTHERS)]
    q = (seed * 0.618) % 1
    c.save()
    c.translate(x, y)
    c.rotate(ang + 0.05 * math.sin(phase + seed * 1.7))
    c.scale(s, s)
    if alpha < 1:
        c.push_group()
    if shape == "rod":
        _rod(c, lerp(74, 104, q), lerp(27, 34, 1 - q))
    else:
        ellipse(c, 0, 0, lerp(40, 50, q), lerp(38, 46, q), 0)
    c.set_source_rgba(*pal.line[:3], 1)
    c.set_line_width(6.5)
    c.stroke_preserve()
    c.save()
    c.clip()
    _rad(c, -14, -18, 2, 104, [(0, pal.light, 1), (0.5, pal.base, 1), (1, pal.dark, 1)])
    r = rng(400 + seed)
    for i in range(8):
        c.arc(r.uniform(-70, 70), r.uniform(-24, 24), r.uniform(2.5, 5), 0, TAU)
        c.set_source_rgba(*pal.dark[:3], 0.4)
        c.fill()
    c.restore()
    if alpha < 1:
        c.pop_group_to_source()
        c.paint_with_alpha(alpha)
    c.restore()


def draw_germ(c, x, y, s=1.0, ang=0.0, phase=0.0, weak=0.0, seed=0, alpha=1.0):
    pal = GERM
    grey = hexc("#b9b4ad")
    base, light, dark, line = (mix(v, grey, 0.75 * weak) for v in (pal.base, pal.light, pal.dark, pal.line))
    c.save()
    c.translate(x, y)
    c.rotate(ang + 0.05 * (1 - weak) * math.sin(phase * 3 + seed))
    c.scale(s, s)
    if alpha < 1:
        c.push_group()
    r = rng(700 + seed)
    for i in range(22):                                      # fine hairs that wave
        a = TAU * i / 22 + r.uniform(-0.1, 0.1)
        ex, ey = 58 * max(-1, min(1, 1.6 * math.cos(a))) + 24 * math.cos(a), 30 * math.sin(a)
        n = math.atan2(math.sin(a) * 1.4, math.cos(a))
        L = 26 * (1 - 0.6 * weak)
        w = 0.35 * math.sin(phase * 7 + i * 0.9) * (1 - weak)
        c.move_to(ex, ey)
        c.curve_to(ex + L * 0.4 * math.cos(n), ey + L * 0.4 * math.sin(n), ex + L * 0.8 * math.cos(n + w), ey + L * 0.8 * math.sin(n + w), ex + L * math.cos(n + 1.6 * w), ey + L * math.sin(n + 1.6 * w))
        c.set_source_rgba(*line[:3], 0.8)
        c.set_line_width(3)
        c.stroke()
    _rod(c, 88, 33 * (1 - 0.12 * weak))
    c.set_source_rgba(*line[:3], 1)
    c.set_line_width(6.5)
    c.stroke_preserve()
    c.save()
    c.clip()
    _rad(c, -20, -22, 2, 110, [(0, light, 1), (0.45, base, 1), (1, dark, 1)])
    for i in range(9):
        c.arc(r.uniform(-64, 64), r.uniform(-20, 20), r.uniform(2.5, 5), 0, TAU)
        c.set_source_rgba(*dark[:3], 0.5)
        c.fill()
    c.restore()
    if alpha < 1:
        c.pop_group_to_source()
        c.paint_with_alpha(alpha)
    c.restore()


def draw_killer(c, x, y, r=9.0, a=1.0):
    if a <= 0:
        return
    _rad(c, x, y, 0, r * 2.6, [(0, KILLER, 0.55 * a), (1, KILLER, 0.0)], only=True)
    c.arc(x, y, r * 2.6, 0, TAU)
    c.fill()
    c.arc(x, y, r, 0, TAU)
    c.set_source_rgba(*KILLER[:3], a)
    c.fill_preserve()
    c.set_source_rgba(*hexc("#2f7d5c")[:3], 0.85 * a)
    c.set_line_width(max(1.2, r * 0.22))
    c.stroke()
    c.arc(x - r * 0.3, y - r * 0.35, r * 0.28, 0, TAU)
    c.set_source_rgba(1, 1, 1, 0.9 * a)
    c.fill()
