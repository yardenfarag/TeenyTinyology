"""MATCHA — a green alga that lives in salamander eggs (Oophila amblystomatis, "she"). One single round-to-oval cell, bright matcha green.

Must-haves, from microscope descriptions:
  1. ONE cell: round to slightly egg-shaped, with a thin clear wall
  2. one big green cup inside that fills the back and the sides (it catches the light), with grains and a few pale starch grains
  3. a paler window at the front, with two thin threads of equal length growing from the front tip: she swims with them, threads first
  4. once settled in the egg she loses the threads (threads = 0)
  5. never a leaf, stem or root: she is not a plant
  6. inside a salamander's cell: paler, fewer starch grains, big clear bubbles (stress)

draw(c, st, x, y, s, ...) — threads point up at ang 0, face upright; (x, y) = middle, radius about 100 at s = 1.
      ang; phase (seconds); swim 0..1 how hard the threads beat; threads 0..1 their length; light 0..1 sunlit (brighter); stress 0..1;
      divide 0..1 she widens, pinches and is two touching cells at 1; munch 0..1; blink, happy, look, face, alpha
draw_sister(c, x, y, r, seed, light, stress, threads, ang, phase, alpha) — a plain one without a face, r = radius in px, cheap enough for hundreds
split_world(x, y, s, ang) -> ((x, y), (x, y)): the middles of the two cells at size s * SPLIT_S after divide = 1
"""
import math

import cairo

from engine.core import TAU, Palette, clamp, ease, ellipse, hexc, lerp, mix, rng, rot_pt

NAME = "Matcha"
SPECIES = "green alga"
GREEN = Palette("#7fb83e", "#d3ec8e", "#4d8a28", "#2c5216")
LIT = Palette("#98d244", "#ecfba6", "#5c9f2c", "#2f5c17")
PALE = Palette("#b4c283", "#e6ebc4", "#8c9c62", "#56633a")
STARCH = hexc("#f4f3cf")
R = 100.0
SPLIT = 78.0
SPLIT_S = 0.80


def _pal(light, stress):
    def m(a, b, k):
        return tuple(mix(p, q, k) for p, q in zip(a, b))
    q = [(p.base, p.light, p.dark, p.line) for p in (GREEN, LIT, PALE)]
    return Palette(*m(m(q[0], q[1], clamp(light)), q[2], clamp(stress)))


def _thread(c, side, phase, swim, k, pal):
    """One of the two front threads: a breast-stroke beat, quick down, slow up."""
    if k <= 0.02:
        return
    b = phase * (3 + 9 * swim)
    w = 0.5 - 0.5 * math.cos(b + 0.6 * math.sin(b))
    open_ = lerp(0.35, 1.75, w * (0.35 + 0.65 * swim) + 0.12)
    pts = []
    x, y, a = side * 9.0, -R * 1.00, -math.pi / 2 + side * 0.12
    n, L = 34, 205.0 * k
    for i in range(n + 1):
        u = i / n
        pts.append((x, y))
        a += side * (open_ * 1.15 * (1 - u) * 1.6 + 0.65 * math.sin(b - 4.2 * u) * u) / n * 1.15
        x += math.cos(a) * L / n
        y += math.sin(a) * L / n
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for wd, col in ((8.5, pal.line), (4.6, mix(pal.light, pal.base, 0.25))):
        for i in range(n):
            c.move_to(*pts[i])
            c.line_to(*pts[i + 1])
            c.set_source_rgba(*col[:3], 1)
            c.set_line_width(wd * lerp(1, 0.55, i / n))
            c.stroke()


def _cell(c, x, y, r, pal, seed, stress, light, phase, detail=True):
    """The round body: clear wall, pale front, green cup, grains."""
    def shape(cc, k=1.0):
        ellipse(cc, x, y, r * k * 0.97, r * k * 1.03)
    shape(c, 1.07)                                                            # the thin clear wall
    c.set_source_rgba(*pal.light[:3], 0.35)
    c.fill_preserve()
    c.set_source_rgba(*pal.line[:3], 0.45)
    c.set_line_width(max(0.8, r * 0.018))
    c.stroke()
    shape(c)
    g = cairo.RadialGradient(x - r * 0.15, y - r * 0.40, r * 0.05, x, y, r * 1.05)
    g.add_color_stop_rgba(0, *pal.light[:3], 1)
    g.add_color_stop_rgba(0.55, *mix(pal.light, pal.base, 0.75)[:3], 1)
    g.add_color_stop_rgba(1, *pal.base[:3], 1)
    c.set_source(g)
    c.fill()
    c.save()
    shape(c)
    c.clip()
    c.push_group()                                                           # the green cup: everything but a window at the front
    c.rectangle(x - r * 1.2, y - r * 1.2, r * 2.4, r * 2.4)
    c.set_source_rgba(*pal.dark[:3], 0.72)
    c.fill()
    c.set_operator(cairo.OPERATOR_DEST_OUT)
    g = cairo.RadialGradient(x, y - r * 0.10, r * 0.50, x, y - r * 0.10, r * 0.86)
    g.add_color_stop_rgba(0, 0, 0, 0, 1)
    g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.set_source(g)
    c.paint()
    c.pop_group_to_source()
    c.paint()
    if detail:
        rnd = rng(seed)
        for i in range(60):
            a, d = rnd.uniform(0, TAU), rnd.uniform(0.55, 0.97)
            px, py = x + math.cos(a) * d * r, y + math.sin(a) * d * r
            c.arc(px, py, r * rnd.uniform(0.015, 0.045), 0, TAU)
            c.set_source_rgba(*(pal.line if i % 2 else pal.light)[:3], 0.28)
            c.fill()
        for i in range(int(lerp(9, 3, stress))):                             # starch: her stored food
            a = rnd.uniform(0.1, math.pi - 0.1)
            d = rnd.uniform(0.70, 0.86)
            ellipse(c, x + math.cos(a) * d * r, y + math.sin(a) * d * r, r * 0.060, r * 0.042, a)
            c.set_source_rgba(*STARCH[:3], 0.9)
            c.fill()
        if stress > 0.02:                                                    # big clear bubbles
            for i, (bx, by, br) in enumerate(((-0.62, 0.36, 0.22), (0.58, 0.44, 0.25), (0.02, 0.74, 0.19), (-0.66, -0.28, 0.15), (0.70, -0.16, 0.14))):
                c.arc(x + bx * r + 1.5 * math.sin(phase + i), y + by * r, br * r * stress, 0, TAU)
                c.set_source_rgba(0.96, 0.97, 0.88, 0.62)
                c.fill_preserve()
                c.set_source_rgba(*pal.line[:3], 0.35)
                c.set_line_width(r * 0.018)
                c.stroke()
    g = cairo.LinearGradient(x, y + r * 0.3, x, y + r * 1.05)
    g.add_color_stop_rgba(0, *pal.line[:3], 0)
    g.add_color_stop_rgba(1, *pal.line[:3], 0.30)
    c.set_source(g)
    c.paint()
    c.restore()
    shape(c)
    c.set_source_rgba(*pal.line[:3], 0.95)
    c.set_line_width(max(1.0, r * 0.042))
    c.stroke()
    ellipse(c, x - r * 0.46, y - r * 0.60, r * 0.22, r * 0.085, -0.62)          # wet glint
    c.set_source_rgba(1, 1, 1, 0.55 + 0.25 * light)
    c.fill()


def _face(c, x, y, r, blink, happy, look, munch, stress, pal, blush=1.0):
    k = r / 100.0
    c.save()
    c.translate(x, y - 4 * k)
    c.scale(k, k)
    dark = hexc("#20300f")
    for sg in (-1, 1):
        ex, ey = 30 * sg, -8
        if blink:
            c.move_to(ex - 12, ey)
            c.curve_to(ex - 5, ey + 7, ex + 5, ey + 7, ex + 12, ey)
            c.set_source_rgba(*dark[:3], 1)
            c.set_line_width(4)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke()
        else:
            ellipse(c, ex + look[0] * 3, ey + look[1] * 3, 11.5, 14 - 2 * stress)
            c.set_source_rgba(*dark[:3], 1)
            c.fill()
            c.arc(ex - 3.5 + look[0] * 3.6, ey - 5 + look[1] * 3.4, 4.2, 0, TAU)
            c.set_source_rgba(1, 1, 1, 0.97)
            c.fill()
            c.arc(ex + 4 + look[0] * 3.4, ey + 5 + look[1] * 3, 1.9, 0, TAU)
            c.set_source_rgba(1, 1, 1, 0.8)
            c.fill()
        if stress > 0.3:                                                     # worried brows
            c.move_to(ex - 11 * sg, ey - 24)
            c.line_to(ex + 10 * sg, ey - 19)
            c.set_source_rgba(*dark[:3], 0.8 * stress)
            c.set_line_width(3.6)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke()
        ellipse(c, 48 * sg, 13, 11, 6.5)
        c.set_source_rgba(1.0, 0.56, 0.50, 0.42 * (1 - 0.8 * stress) * blush)
        c.fill()
    if munch > 0.05:
        ellipse(c, 0, 19, 8, 3 + 8 * munch)
        c.set_source_rgba(*hexc("#5c2a1c")[:3], 1)
        c.fill()
    else:
        c.move_to(-12, 16)
        c.curve_to(-6, 16 + 11 * happy, 6, 16 + 11 * happy, 12, 16)
        c.set_source_rgba(*dark[:3], 1)
        c.set_line_width(4)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()
    c.restore()


def split_world(x, y, s, ang=0.0):
    a, b = rot_pt(-SPLIT, 0, ang), rot_pt(SPLIT, 0, ang)
    return (x + a[0] * s, y + a[1] * s), (x + b[0] * s, y + b[1] * s)


def draw(c, st, x, y, s=1.0, ang=0.0, phase=0.0, swim=0.4, threads=1.0, light=0.0, stress=0.0, divide=0.0, munch=0.0, blink=False, happy=0.8,
         look=(0.0, 0.0), face=True, alpha=1.0, seed=3201, blush=1.0, face_size=1.0):
    pal = _pal(light, stress)
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    if alpha < 1:
        c.push_group()
    q = 0.012 * math.sin(phase * 2.2)
    c.scale(1 + q, 1 - q)
    for sg in (-1, 1):
        _thread(c, sg, phase, swim, threads * (1 - ease(divide * 2)), pal)
    if divide > 0.001:
        d = SPLIT * ease(divide)
        r = R * lerp(1.0, SPLIT_S, ease(divide))
        for sg in (1, -1):                                                   # each half keeps to its own side, so she pinches in the middle
            c.save()
            c.rectangle(0 if sg > 0 else -400, -400, 400, 800)
            c.clip()
            _cell(c, sg * d, 0, r, pal, seed + (sg > 0), stress, light, phase)
            c.restore()
        if divide < 0.5:                                                     # the seam fades in
            w = 1 - divide / 0.5
            g = cairo.RadialGradient(0, 0, 0, 0, 0, r * 0.75)
            g.add_color_stop_rgba(0, *mix(pal.light, pal.base, 0.6)[:3], 0.95 * w)
            g.add_color_stop_rgba(1, *mix(pal.light, pal.base, 0.6)[:3], 0)
            ellipse(c, 0, 0, r * 0.75, r * 0.80)
            c.set_source(g)
            c.fill()
        fx = -d
    else:
        r = R
        _cell(c, 0, 0, r, pal, seed, stress, light, phase)
        fx = 0
    if face:
        _face(c, fx, 0, r * face_size, blink, happy * (1 - 1.25 * stress), look, munch, stress, pal, blush)
    if alpha < 1:
        c.pop_group_to_source()
        c.paint_with_alpha(alpha)
    c.restore()


_sprites = {}


def draw_sister(c, x, y, r, seed=0, light=0.0, stress=0.0, threads=0.0, ang=0.0, phase=0.0, alpha=1.0):
    """A plain sister; bigger ones get the same inside as Matcha, small ones come from a small picture cache."""
    pal = _pal(light, stress)
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    if threads > 0.02 and r > 3:
        c.save()
        c.scale(r / R, r / R)
        for sg in (-1, 1):
            _thread(c, sg, phase + seed, 0.8, threads, pal)
        c.restore()
    if r > 30:
        if alpha < 1:
            c.push_group()
        _cell(c, 0, 0, r, pal, 100 + seed, stress, light, phase + seed, detail=r > 20)
        if alpha < 1:
            c.pop_group_to_source()
            c.paint_with_alpha(alpha)
    else:
        key = (round(clamp(light) * 4), round(clamp(stress) * 4), seed % 6)
        if key not in _sprites:
            surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 96, 96)
            cc = cairo.Context(surf)
            _cell(cc, 48, 48, 42, _pal(key[0] / 4, key[1] / 4), 100 + key[2], key[1] / 4, key[0] / 4, 0)
            _sprites[key] = surf
        c.scale(r / 42, r / 42)
        c.set_source_surface(_sprites[key], -48, -48)
        c.paint_with_alpha(alpha)
    c.restore()
