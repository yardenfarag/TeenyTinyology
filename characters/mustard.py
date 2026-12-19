"""MUSTARD — the horsefly (band-eyed brown horsefly, Tabanus bromius, female: only females bite; they need blood to make
eggs). Stout mustard-brown body, grey-gold thorax with faint stripes, huge green eyes with one wine-red band, short stubby
antennae, clear wings held out like a delta, six legs with mustard shins and black feet. About 14 mm long. Bold,
hungry, always in a hurry, a poor judge of stripes.

Must-haves (from photos):
  1. Stout body, no waist: head as wide as the thorax, broad flattish abdomen that only narrows at the very end.
  2. Two enormous eyes that fill the head, green with ONE dark red band; in a female a narrow pale strip parts them on top.
  3. Short, thick, forward-pointing antennae (never long threads) and a short stout mouth pointing DOWN.
  4. ONE pair of wings, clear with brown veins, held out and back at rest (a delta seen from above); tiny knobs behind them.
  5. Six legs, all from the thorax; shins mustard, feet black. In flight they trail, before touchdown they reach forward.
  6. Abdomen banded: a row of pale triangles down the middle and pale patches each side.
  7. Pale hairy "beard" under the eyes and along the sides of the thorax.

draw(c, st, x, y, s, ...)     — side view facing right, (x, y) = middle of the thorax; feet on y + FEET_Y * s when standing.
pose: fly (0 standing .. 1 flying), phase (wing / leg time), reach (0..1 legs stretched out for a landing), probe (0..1
      mouth lowered to the skin), ang, squash (0..1 a bump: pressed short from the front), look, happy, alpha, walk (phase or None)
draw_top(c, st, x, y, s, ...) — from above, head up (-y) at ang = 0; fly, phase, alpha, simple (True for small sizes)
"""
import math

import cairo

from engine.core import TAU, Palette, ellipse, hexc, lerp, rng, smooth_path

NAME = "Mustard"
SPECIES = "horsefly"
FEET_Y = 74
LENGTH = 214                                                 # local units nose to tail: 14 mm in life

THORAX = Palette("#8d7c55", "#c0b083", "#5c4e33", "#2f2415")
ABDO = Palette("#bf8f35", "#e8c272", "#7d5a20", "#3a2810")
HEAD = Palette("#dccfa6", "#f6eed2", "#a89a70", "#3f321c")
DARK = hexc("#43321d")
PALE = hexc("#f0dca2")
SHIN = hexc("#c98f2e")
FOOT = hexc("#2b2119")
EYE_G = hexc("#4f9b63")
EYE_D = hexc("#1f5a42")
BAND = hexc("#7a2f3f")
WING = hexc("#f2efe2")
VEIN = hexc("#7a6240")


def _opaque(c, st, path, pal, cx, cy, r, seed):
    path(c)
    c.set_source_rgba(*pal.base)
    c.fill()
    st.part(c, path, pal, cx, cy, r, seed=seed)


def _wing_path(cc, L=158, w=52):
    """One wing, root at the origin, pointing along +x, front edge up."""
    cc.move_to(0, -5)
    cc.curve_to(L * 0.35, -w * 0.42, L * 0.80, -w * 0.42, L, -w * 0.02)
    cc.curve_to(L * 1.02, w * 0.34, L * 0.72, w * 0.64, L * 0.44, w * 0.60)
    cc.curve_to(L * 0.20, w * 0.54, L * 0.07, w * 0.30, 0, 7)
    cc.close_path()


def _wing(c, st, alpha=1.0, L=158, w=52, veins=True):
    _wing_path(c, L, w)
    c.set_source_rgba(*WING[:3], 0.50 * alpha)
    c.fill_preserve()
    c.set_source_rgba(*VEIN[:3], 0.75 * alpha)
    c.set_line_width(2.4)
    c.stroke()
    if not veins:
        return
    c.save()
    _wing_path(c, L, w)
    c.clip()
    g = cairo.LinearGradient(0, 0, L, 0)
    g.add_color_stop_rgba(0, 0.70, 0.52, 0.22, 0.35 * alpha)
    g.add_color_stop_rgba(0.4, 0.70, 0.52, 0.22, 0.05 * alpha)
    g.add_color_stop_rgba(1, 0.45, 0.38, 0.25, 0.16 * alpha)
    c.set_source(g)
    c.paint()
    k = w / 52
    for pts, lw in (([(0, -3), (60, -15 * k), (120, -17 * k), (152, -8 * k)], 3.4), ([(0, 0), (54, -4 * k), (96, -6 * k), (150, 4 * k)], 2.2),
                    ([(54, -4 * k), (84, 6 * k), (122, 12 * k), (146, 18 * k)], 1.8), ([(84, 6 * k), (92, 20 * k), (118, 28 * k)], 1.8),
                    ([(0, 2), (40, 12 * k), (72, 22 * k), (92, 30 * k)], 1.9), ([(72, 22 * k), (92, 20 * k)], 1.6), ([(16, 8), (34, 20 * k), (44, 30 * k)], 1.5)):
        smooth_path(c, [(x * L / 158, y) for x, y in pts])
        c.set_source_rgba(*VEIN[:3], 0.7 * alpha)
        c.set_line_width(lw)
        c.stroke()
    c.restore()


def _beating(c, st, phase, near):
    """The wings in flight: a soft fan where they sweep, and one sharp wing in it."""
    c.save()
    c.translate(-4, -30)
    for k in range(5):                                       # the blur
        a = -math.pi + 0.20 + 0.30 * k
        c.save()
        c.rotate(a if near else a - 0.16)
        _wing_path(c, 150, 40)
        c.set_source_rgba(*WING[:3], 0.15 if near else 0.10)
        c.fill()
        c.restore()
    a = -math.pi + 0.80 + 0.66 * math.sin(phase * 34 + (0 if near else 0.5))
    c.rotate(a if near else a - 0.16)
    _wing(c, st, 0.85 if near else 0.45, 152, 42)
    c.restore()


# legs: hip, knee, ankle, toe for the three poses
STAND = [((24, 30), (58, 24), (66, 56), (84, 74)), ((4, 34), (22, 36), (20, 62), (30, 74)), ((-16, 32), (-46, 20), (-58, 56), (-74, 74))]
TRAIL = [((24, 30), (40, 48), (20, 62), (6, 74)), ((4, 34), (2, 60), (-26, 72), (-44, 84)), ((-16, 32), (-40, 52), (-76, 58), (-100, 70))]
REACH = [((24, 30), (62, 34), (86, 58), (104, 78)), ((4, 34), (34, 54), (44, 82), (58, 98)), ((-16, 32), (-20, 64), (-12, 92), (0, 108))]


def _legs(c, st, fly, phase, reach, far, walk):
    for i in range(3):
        a = [(lerp(p[0], q[0], fly), lerp(p[1], q[1], fly)) for p, q in zip(STAND[i], TRAIL[i])]
        a = [(lerp(p[0], q[0], reach), lerp(p[1], q[1], reach)) for p, q in zip(a, REACH[i])]
        if walk is not None and fly < 0.5:                   # tripod walk: front and hind of one side with the middle of the other
            w = walk + (math.pi if (i == 1) != far else 0)
            dx, dy = 9 * math.cos(w), -7 * max(0.0, math.sin(w))
            a = [a[0], (a[1][0] + dx * 0.4, a[1][1] + dy), (a[2][0] + dx * 0.8, a[2][1] + dy), (a[3][0] + dx, a[3][1] + dy)]
        if far:
            a = [(x + (13 if i < 2 else 11), y - 3 * (1 - k / 3)) for k, (x, y) in enumerate(a)]
        sw = 3 * math.sin(phase * 5 + i) * fly
        a = [(x + sw * k / 3, y) for k, (x, y) in enumerate(a)]
        al = 0.75 if far else 1.0
        st.line(c, a[:2], 9.5, THORAX.dark, al)
        st.line(c, a[1:3], 7.5, THORAX.line, al)
        st.line(c, a[1:3], 5.2, SHIN, al)
        st.line(c, a[2:], 5.0, FOOT, al)
        c.arc(a[3][0] + 2, a[3][1] - 1, 3.4, 0, TAU)
        c.set_source_rgba(*FOOT[:3], al)
        c.fill()


def _abdomen(cc):
    smooth_path(cc, [(-14, -32), (-54, -38), (-98, -30), (-126, -10), (-130, 8), (-116, 24), (-78, 36), (-34, 36), (-10, 24)], closed=True)


def _thorax(cc):
    smooth_path(cc, [(-34, -26), (-8, -44), (24, -38), (42, -14), (40, 14), (20, 36), (-14, 38), (-36, 20)], closed=True)


def _eye(cc):
    smooth_path(cc, [(40, -32), (62, -37), (82, -22), (88, 0), (78, 18), (56, 23), (42, 12), (36, -10)], closed=True)


def draw(c, st, x, y, s=1.0, fly=0.0, phase=0.0, reach=0.0, probe=0.0, ang=0.0, squash=0.0, look=(0.0, 0.0), happy=0.6, alpha=1.0, walk=None):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s * (1 - 0.30 * squash), s * (1 + 0.16 * squash))
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    _legs(c, st, fly, phase, reach, True, walk)
    if fly > 0.5:
        _beating(c, st, phase, False)
    else:
        c.save()
        c.translate(-6, -32)
        c.rotate(math.pi + 0.30)
        c.scale(1, -0.62)
        _wing(c, st, 0.75)
        c.restore()
    _opaque(c, st, _abdomen, ABDO, -70, 0, 60, 2401)
    c.save()
    _abdomen(c)
    c.clip()
    for i, bx in enumerate((-30, -54, -78, -101, -120)):     # dark bands with a pale patch in each
        c.move_to(bx, -50)
        c.curve_to(bx + 9, -16, bx + 9, 14, bx + 2, 46)
        c.set_source_rgba(*DARK[:3], 0.62)
        c.set_line_width(12 - i)
        c.stroke()
        ellipse(c, bx - 11, -8, 8 - i * 0.7, 10 - i, 0.3)
        c.set_source_rgba(*PALE[:3], 0.75)
        c.fill()
    g = cairo.LinearGradient(0, 4, 0, 40)
    g.add_color_stop_rgba(0, 0.2, 0.1, 0.02, 0)
    g.add_color_stop_rgba(1, 0.2, 0.1, 0.02, 0.35)
    c.set_source(g)
    c.paint()
    c.restore()
    _opaque(c, st, _thorax, THORAX, 4, -2, 46, 2402)
    c.save()
    _thorax(c)
    c.clip()
    for yy, a in ((-34, 0.8), (-22, 0.65), (-8, 0.45)):      # faint stripes along the back
        c.move_to(-40, yy + 12)
        c.curve_to(-12, yy - 2, 18, yy - 2, 48, yy + 18)
        c.set_source_rgba(*HEAD.base[:3], a)
        c.set_line_width(4.5)
        c.stroke()
    r = rng(24)
    for _ in range(46):                                      # fuzz
        px, py = r.uniform(-34, 40), r.uniform(-30, 38)
        st.line(c, [(px, py), (px - 6, py + 5)], 1.5, HEAD.light, 0.45)
    c.restore()
    for i in range(9):                                       # pale hairs along the side
        px = -28 + i * 7
        st.line(c, [(px, 27 + 5 * math.sin(i)), (px - 4, 39 + 4 * math.sin(i * 1.7))], 1.8, HEAD.base, 0.8)
    ellipse(c, -26, -16, 6, 4.5, 0.4)                        # the knob behind the wing
    c.set_source_rgba(*PALE)
    c.fill_preserve()
    c.set_source_rgba(*THORAX.line)
    c.set_line_width(1.6)
    c.stroke()
    # mouth: short and stout, pointing down
    p = 12 * probe
    for pts, w, col in (([(64, 22), (64, 40 + p * 0.4), (60, 60 + p)], 12, FOOT), ([(64, 22), (64, 40 + p * 0.4), (60, 58 + p)], 7, hexc("#5a4630")),
                        ([(72, 20), (76, 34), (70, 48)], 9, HEAD.line), ([(72, 20), (76, 34), (70, 47)], 6, HEAD.base)):
        smooth_path(c, pts)
        c.set_source_rgba(*col[:3], 1)
        c.set_line_width(w)
        c.stroke()

    def face(cc):
        smooth_path(cc, [(44, -34), (64, -38), (86, -22), (95, 2), (86, 24), (66, 34), (46, 26), (37, 0)], closed=True)
    _opaque(c, st, face, HEAD, 64, 0, 36, 2403)
    for i in range(7):                                       # the beard
        st.line(c, [(50 + i * 5, 26 + 3 * math.sin(i)), (47 + i * 5, 37 + 3 * math.sin(i * 2))], 2.2, HEAD.light, 0.9)
    # the great eye
    _eye(c)
    c.set_source_rgba(*EYE_G)
    c.fill()
    c.save()
    _eye(c)
    c.clip()
    g = cairo.RadialGradient(54, -20, 3, 62, -6, 38)
    g.add_color_stop_rgba(0, 0.78, 0.90, 0.48, 0.95)
    g.add_color_stop_rgba(0.5, *EYE_G[:3], 0.6)
    g.add_color_stop_rgba(1, *EYE_D[:3], 0.95)
    c.set_source(g)
    c.paint()
    c.move_to(30, -2)                                        # its one band
    c.curve_to(52, -12, 72, -10, 94, 4)
    c.set_source_rgba(*BAND[:3], 0.88)
    c.set_line_width(9)
    c.stroke()
    for i in range(9):                                       # hundreds of tiny lenses, hinted
        for j in range(9):
            c.arc(38 + i * 6 + 3 * (j % 2), -36 + j * 7, 1.1, 0, TAU)
            c.set_source_rgba(0, 0.15, 0.1, 0.16)
            c.fill()
    g = cairo.RadialGradient(66 + 7 * look[0], -4 + 7 * look[1], 1, 66 + 7 * look[0], -4 + 7 * look[1], 14)
    g.add_color_stop_rgba(0, 0.04, 0.08, 0.06, 0.92)         # the dark spot that follows you round a fly's eye
    g.add_color_stop_rgba(0.62, 0.04, 0.08, 0.06, 0.80)
    g.add_color_stop_rgba(1, 0.04, 0.08, 0.06, 0)
    c.set_source(g)
    c.paint()
    c.restore()
    st.ink_path(c, _eye, 2404, 0.9, w=2.6, amt=0.8) if hasattr(st, "ink_path") else None
    c.arc(60 + 5 * look[0], -15 + 4 * look[1], 5.4, 0, TAU)
    c.set_source_rgba(1, 1, 1, 0.95)
    c.fill()
    c.arc(71 + 5 * look[0], 1 + 4 * look[1], 2.2, 0, TAU)
    c.set_source_rgba(1, 1, 1, 0.7)
    c.fill()
    # antennae: short, thick, pointing forward
    for dx, dy, a in ((-5, -5, 0.8), (0, 0, 1.0)):
        st.line(c, [(86 + dx, -10 + dy), (95 + dx, -16 + dy)], 8, FOOT, a)
        st.line(c, [(95 + dx, -16 + dy), (106 + dx, -20 + dy), (117 + dx, -16 + dy)], 5.4, FOOT, a)
    if st.faces:
        st.blush(c, 84, 16, 6.5, 0.45)
        c.move_to(79, 24)
        c.curve_to(83, 26 + 5 * happy, 89, 24 + 5 * happy, 91, 17 + 3 * happy)
        c.set_source_rgba(*HEAD.line)
        c.set_line_width(2.6)
        c.stroke()
    # near wing and legs
    _legs(c, st, fly, phase, reach, False, walk)
    if fly > 0.5:
        _beating(c, st, phase, True)
    else:
        c.save()
        c.translate(-2, -28)
        c.rotate(math.pi - 0.14)
        c.scale(1, -0.86)
        _wing(c, st)
        c.restore()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


# ---------------------------------------------------------------- from above
def draw_top(c, st, x, y, s=1.0, ang=0.0, fly=0.0, phase=0.0, alpha=1.0, simple=False):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    for sx in (-1, 1):                                       # six legs, all from the thorax
        for pts in ([(26, -30), (54, -56), (64, -86), (60, -108)], [(34, -8), (72, -4), (92, 18), (104, 36)], [(28, 12), (58, 40), (66, 82), (80, 112)]):
            k = lerp(1.0, 0.72, fly)
            p = [(sx * (26 + (px - 26) * k), py) for px, py in pts]
            st.line(c, p[:2], 9, THORAX.dark)
            st.line(c, p[1:3], 7.5, THORAX.line)
            st.line(c, p[1:3], 5.2, SHIN)
            st.line(c, p[2:], 5, FOOT)

    def abdomen(cc):
        smooth_path(cc, [(-34, 18), (-42, 52), (-38, 96), (-20, 126), (0, 134), (20, 126), (38, 96), (42, 52), (34, 18), (0, 8)], closed=True)

    def thorax(cc):
        smooth_path(cc, [(-28, -46), (-40, -16), (-34, 18), (0, 30), (34, 18), (40, -16), (28, -46), (0, -52)], closed=True)
    _opaque(c, st, abdomen, ABDO, 0, 70, 62, 2411)
    c.save()
    abdomen(c)
    c.clip()
    for i, by in enumerate((34, 58, 82, 105, 124)):
        c.move_to(-50, by)
        c.curve_to(-20, by + 7, 20, by + 7, 50, by)
        c.set_source_rgba(*DARK[:3], 0.66)
        c.set_line_width(13 - i)
        c.stroke()
        c.move_to(-7 + i * 0.6, by + 10)                     # pale triangles down the middle
        c.line_to(7 - i * 0.6, by + 10)
        c.line_to(0, by - 7)
        c.close_path()
        c.set_source_rgba(*PALE[:3], 0.9)
        c.fill()
        for sx in (-1, 1):
            ellipse(c, sx * (25 - 2.6 * i), by + 3, 7 - i * 0.8, 6.5 - i * 0.6, 0.5 * sx)
            c.fill()
    c.restore()
    _opaque(c, st, thorax, THORAX, 0, -10, 44, 2412)
    c.save()
    thorax(c)
    c.clip()
    for px in (-24, -11, 0, 11, 24):
        c.move_to(px * 0.8, -56)
        c.curve_to(px, -30, px, 0, px * 0.8, 28)
        c.set_source_rgba(*HEAD.base[:3], 0.6)
        c.set_line_width(3.6)
        c.stroke()
    c.restore()
    if not simple:
        for i in range(16):
            a = TAU * i / 16
            st.line(c, [(36 * math.cos(a), -12 + 34 * math.sin(a)), (45 * math.cos(a), -12 + 43 * math.sin(a))], 2, HEAD.base, 0.7)

    def head(cc):
        smooth_path(cc, [(-46, -62), (-40, -86), (-16, -100), (0, -98), (16, -100), (40, -86), (46, -62), (30, -50), (0, -47), (-30, -50)], closed=True)
    for sx in (-1, 1):
        st.line(c, [(sx * 6, -97), (sx * 11, -108), (sx * 16, -122)], 5.6, FOOT)
    _opaque(c, st, head, HEAD, 0, -74, 44, 2413)
    c.save()
    head(c)
    c.clip()
    for sx in (-1, 1):
        def eye(cc, sx=sx):
            smooth_path(cc, [(sx * 5, -54), (sx * 6, -92), (sx * 22, -98), (sx * 42, -84), (sx * 46, -62), (sx * 28, -50)], closed=True)
        eye(c)
        g = cairo.RadialGradient(sx * 24, -84, 2, sx * 26, -74, 34)
        g.add_color_stop_rgba(0, 0.80, 0.90, 0.50, 1)
        g.add_color_stop_rgba(0.5, *EYE_G[:3], 1)
        g.add_color_stop_rgba(1, *EYE_D[:3], 1)
        c.set_source(g)
        c.fill()
        c.save()
        eye(c)
        c.clip()
        c.move_to(sx * 2, -72)
        c.curve_to(sx * 18, -80, sx * 34, -76, sx * 50, -64)
        c.set_source_rgba(*BAND[:3], 0.9)
        c.set_line_width(8)
        c.stroke()
        c.restore()
        c.arc(sx * 24 - 4, -86, 4.6, 0, TAU)
        c.set_source_rgba(1, 1, 1, 0.9)
        c.fill()
    c.restore()
    for sx in (-1, 1):                                       # the wings, held out like a delta
        c.save()
        c.translate(sx * 26, -18)
        c.scale(sx, 1)
        if fly > 0.5:
            for k in range(4):
                c.save()
                c.rotate(-0.35 + 0.36 * k)
                _wing_path(c, 150, 40)
                c.set_source_rgba(*WING[:3], 0.20)
                c.fill()
                c.restore()
            c.rotate(0.20 + 0.5 * math.sin(phase * 34))
            _wing(c, st, 0.8, 152, 42, not simple)
        else:
            c.rotate(1.02)
            c.scale(1, -1)
            _wing(c, st, 1.0, 158, 52, not simple)
        c.restore()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()
