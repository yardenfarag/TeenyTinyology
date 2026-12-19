"""POPCORN — a gut bacterium that can break urea apart (genus Alistipes, "she"). A short plump rod with round ends, about
three times as long as wide, creamy white like a popped kernel, with buttery patches, a toasted tinge at the ends and a
soft, slightly bumpy coat. No tail: her kind does not swim, she drifts and turns. Cheerful, thrifty, never wastes a thing.

Must-haves (from the species descriptions in the episode's facts.md):
  1. a rod with rounded ends, never a ball and never a curve   2. mostly on her own, not in chains
  3. no whips, no tail, no legs                                 4. thin double coat, a little uneven, no bumps standing off it
  5. the colony is tan to brown: warm colours, never blue or green (blue is kept for nitrogen in her episode)

draw(c, st, x, y, s, ...) — (x, y) = middle. ang, blink, happy, look, munch (0..1 mouth open), squash, phase (idle wobble),
      glow (0..1: something is being taken apart inside her), inside = callable(c) drawn in her, under the face,
      face, alpha
draw_rod(c, st, x, y, s, ang, col, ...) — the plain neighbours: other gut bacteria.
draw_urea(c, x, y, s, ang, split, mark) — urea: one grey middle and two blue nitrogen balls (as in the real molecule);
      split 0..1 pulls them apart; mark = a gold ring, the scientists' label
draw_n(c, x, y, s, mark) — one nitrogen ball
"""
import math

import cairo

from engine.core import TAU, Palette, ellipse, hexc, lerp, rng

NAME = "Popcorn"
SPECIES = "gut bacterium"
SKIN = Palette("#f8ebc8", "#fffaec", "#d9b56e", "#6d4a1e")
BUTTER = hexc("#f4c95a")
TOAST = hexc("#c98b3c")
NITRO = Palette("#4f93cf", "#a9d4f4", "#2c639b", "#173a60")
MIDDLE = Palette("#a39a90", "#d2cac0", "#766d63", "#3d372f")
GOLD = hexc("#f2b84b")
L, R = 76, 50                # half length of the straight part, radius


def _outline(phase=0.0, sq=0.0):
    """A rod with a softly bumpy edge."""
    pts, n = [], 120
    l, r = L * (1 - 0.10 * sq), R * (1 + 0.12 * sq)
    per = 4 * l + TAU * r
    for i in range(n):
        d = per * i / n
        if d < 2 * l:
            x, y, nx, ny = -l + d, -r, 0, -1
        elif d < 2 * l + math.pi * r:
            a = -math.pi / 2 + (d - 2 * l) / r
            nx, ny = math.cos(a), math.sin(a)
            x, y = l + r * nx, r * ny
        elif d < 4 * l + math.pi * r:
            x, y, nx, ny = l - (d - 2 * l - math.pi * r), r, 0, 1
        else:
            a = math.pi / 2 + (d - 4 * l - math.pi * r) / r
            nx, ny = math.cos(a), math.sin(a)
            x, y = -l + r * nx, r * ny
        w = i / n * TAU
        b = 2.6 * abs(math.sin(5.5 * w + 0.4)) + 1.6 * math.sin(3 * w + 1.2) + 1.2 * math.sin(phase * 1.6 + 4 * w)
        pts.append((x + nx * b, y + ny * b))
    return pts


def _poly(pts):
    def path(cc):
        cc.move_to(*pts[0])
        for p in pts[1:]:
            cc.line_to(*p)
        cc.close_path()
    return path


def draw(c, st, x, y, s=1.0, ang=0.0, blink=False, happy=0.8, look=(0.0, 0.0), munch=0.0, squash=0.0, phase=0.0, glow=0.0, inside=None,
         face=True, alpha=1.0):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    body = _poly(_outline(phase, squash))
    r = rng(1960)
    body(c)
    c.set_source_rgba(*SKIN.base)
    c.fill()
    st.silhouette(c, [body], SKIN, 0, 0, 70, seed=1961)
    c.save()
    body(c)
    c.clip()
    g = cairo.RadialGradient(0, -6, 10, 0, 0, 118)           # solid cream: nothing behind her shows through
    g.add_color_stop_rgba(0, *hexc("#fff8e6"))
    g.add_color_stop_rgba(0.6, *hexc("#fbeecb"))
    g.add_color_stop_rgba(1, *hexc("#f0d9a4"))
    c.set_source(g)
    c.paint()
    for sx in (-1, 1):                                       # toasted ends
        g = cairo.RadialGradient(sx * (L + R), 8, 4, sx * (L + R), 8, 62)
        g.add_color_stop_rgba(0, *TOAST[:3], 0.62)
        g.add_color_stop_rgba(1, *TOAST[:3], 0)
        c.set_source(g)
        c.paint()
    for px, py, rx, ry in ((-82, -18, 30, 20), (-44, 30, 26, 14), (88, 20, 30, 18), (70, -34, 24, 12), (-8, -42, 26, 9)):     # butter
        g = cairo.RadialGradient(px, py, 1, px, py, rx)
        g.add_color_stop_rgba(0, *BUTTER[:3], 0.75)
        g.add_color_stop_rgba(0.6, *BUTTER[:3], 0.45)
        g.add_color_stop_rgba(1, *BUTTER[:3], 0)
        ellipse(c, px, py, rx, ry * 1.4)
        c.set_source(g)
        c.fill()
    for _ in range(26):                                      # grainy inside
        ellipse(c, r.uniform(-L - 30, L + 30), r.uniform(-R, R), r.uniform(1.8, 3.6), r.uniform(1.6, 3.0))
        c.set_source_rgba(*BUTTER[:3], 0.35)
        c.fill()
    for px, py, rx, ry in ((-70, -26, 22, 8), (-20, -32, 30, 8), (52, -28, 20, 7)):        # soft light on the puffs
        ellipse(c, px, py, rx, ry, -0.08)
        c.set_source_rgba(1, 1, 1, 0.55)
        c.fill()
    if glow > 0:
        g = cairo.RadialGradient(0, 4, 4, 0, 4, 120)
        g.add_color_stop_rgba(0, 1, 0.90, 0.52, 0.75 * glow)
        g.add_color_stop_rgba(1, 1, 0.90, 0.52, 0)
        c.set_source(g)
        c.paint()
    if inside:
        inside(c)
    c.restore()
    if face:
        for m in (-1, 1):
            st.eye(c, 4 + m * 24, -8, 11, 0.1 if blink else 1.0, look)
            g = cairo.RadialGradient(4 + m * 43, 11, 1, 4 + m * 43, 11, 13)
            g.add_color_stop_rgba(0, 1.0, 0.52, 0.48, 0.5)
            g.add_color_stop_rgba(1, 1.0, 0.52, 0.48, 0)
            c.set_source(g)
            c.arc(4 + m * 43, 11, 13, 0, TAU)
            c.fill()
        if munch > 0.05:
            c.move_to(-11, 9)
            c.curve_to(-4, 12, 12, 12, 19, 9)
            c.curve_to(17, 18 + 17 * munch, -9, 18 + 17 * munch, -11, 9)
            c.close_path()
            c.set_source_rgba(*hexc("#7a2f2a"))
            c.fill()
            ellipse(c, 4, 16 + 8 * munch, 6, 1 + 3 * munch)
            c.set_source_rgba(*hexc("#e98a8a"))
            c.fill()
        else:
            st.smile(c, 4, 10, 24, k=happy)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def draw_rod(c, st, x, y, s=1.0, ang=0.0, col="#c58f86", seed=0, alpha=1.0, round_=False, long_=1.0):
    pal = Palette(col)
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)

    def path(cc):
        if round_:
            ellipse(cc, 0, 0, 40, 38)
        else:
            cc.new_sub_path()
            cc.arc(58 * long_, 0, 32, -math.pi / 2, math.pi / 2)
            cc.arc(-58 * long_, 0, 32, math.pi / 2, 3 * math.pi / 2)
            cc.close_path()
    c.push_group()
    path(c)
    c.set_source_rgba(*pal.base)
    c.fill()
    st.silhouette(c, [path], pal, 0, 0, 56, seed=seed)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def _ball(c, x, y, r, pal, a=1.0):
    g = cairo.RadialGradient(x - r * 0.35, y - r * 0.4, r * 0.1, x, y, r)
    g.add_color_stop_rgba(0, *pal.light[:3], a)
    g.add_color_stop_rgba(0.55, *pal.base[:3], a)
    g.add_color_stop_rgba(1, *pal.dark[:3], a)
    c.arc(x, y, r, 0, TAU)
    c.set_source(g)
    c.fill_preserve()
    c.set_source_rgba(*pal.line[:3], 0.9 * a)
    c.set_line_width(max(1.2, r * 0.14))
    c.stroke()


def draw_n(c, x, y, s=1.0, mark=0.0, a=1.0):
    if mark > 0:
        g = cairo.RadialGradient(x, y, 10 * s, x, y, 34 * s)
        g.add_color_stop_rgba(0, *GOLD[:3], 0.85 * mark * a)
        g.add_color_stop_rgba(1, *GOLD[:3], 0)
        c.arc(x, y, 34 * s, 0, TAU)
        c.set_source(g)
        c.fill()
    _ball(c, x, y, 15 * s, NITRO, a)
    if mark > 0:
        c.arc(x, y, 18.5 * s, 0, TAU)
        c.set_source_rgba(*GOLD[:3], mark * a)
        c.set_line_width(4 * s)
        c.stroke()


def draw_urea(c, x, y, s=1.0, ang=0.0, split=0.0, mark=0.0, a=1.0):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    d = lerp(23, 62, split)
    if split < 0.35:
        for m in (-1, 1):
            c.move_to(0, 4)
            c.line_to(m * d, -9)
            c.set_source_rgba(*MIDDLE.line[:3], a * (1 - split / 0.35))
            c.set_line_width(7)
            c.stroke()
    _ball(c, 0, 5, 13, MIDDLE, a)
    for m in (-1, 1):
        draw_n(c, m * d, -9 - 14 * split, 1.0, mark, a)
    c.restore()
