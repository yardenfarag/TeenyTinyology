"""WAFFLE — the ear mite (Otodectes cynotis, female). Milk-white and a little see-through, a broad oval body with fine
waffle-like ridges, a small honey-brown cone of mouthparts in front, honey-brown legs: two thick pairs pointing
forward, each foot a tiny wine-glass sucker on a short stalk; the third pair trails two very long hairs; the fourth
pair is only a stub. About half a millimetre long. Homely, busy, no idea she is a bother.

draw(c, st, x, y, s, ...) — from above, head toward -y (up), (x, y) = middle of the body.
      ang (0 = heading up), phase (walk cycle), walk (0..1), blink, happy, look, egg (0..1: one big egg showing inside),
      legs6 (a newly hatched young one: three pairs of legs), kind "female" | "male" | "young", alpha
draw_egg(c, st, x, y, s, ang, crack) — smooth white long oval, slightly flat on one side; nearly half her length.
BODY_LEN — length of her body at s = 1. Real ones have no eyes: the face is ours.
"""
import math

import cairo

from engine.core import TAU, Palette, ellipse, hexc, lerp, rot_pt, smooth_path

NAME = "Waffle"
SPECIES = "ear mite"
BODY = Palette("#f4ecdb", "#fffdf6", "#d9c7a4", "#7a6040")
LEG = Palette("#c98f52", "#ecc08c", "#8f5c2c", "#4f3014")
EGG = Palette("#fbf8f0", "#ffffff", "#d8d0bf", "#8a7c62")
BODY_LEN = 200


def _seg(c, st, pts, w0, w1, alpha=1.0):
    n = len(pts) - 1
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for col, grow in ((LEG.line, 5.0), (LEG.base, 0.0)):
        for i in range(n):
            w = lerp(w0, w1, i / max(1, n - 1)) + grow
            c.move_to(*pts[i])
            c.line_to(*pts[i + 1])
            c.set_source_rgba(*col[:3], alpha)
            c.set_line_width(w)
            c.stroke()
    for i in range(n):
        a, b = pts[i], pts[i + 1]
        c.move_to(a[0] - 1.5, a[1] - 1.5)
        c.line_to(lerp(a[0], b[0], 0.8) - 1.5, lerp(a[1], b[1], 0.8) - 1.5)
        c.set_source_rgba(*LEG.light[:3], 0.65 * alpha)
        c.set_line_width(lerp(w0, w1, i / max(1, n - 1)) * 0.32)
        c.stroke()


def _sucker(c, st, x, y, a):
    """The foot: a tiny bell on a short stalk."""
    c.save()
    c.translate(x, y)
    c.rotate(a)
    st.line(c, [(0, 0), (9, 0)], 3.4, LEG.line)
    c.move_to(7, -2)
    c.curve_to(11, -3, 13, -8, 17, -9)
    c.line_to(17, 9)
    c.curve_to(13, 8, 11, 3, 7, 2)
    c.close_path()
    c.set_source_rgba(*hexc("#f6dcae"))
    c.fill_preserve()
    c.set_source_rgba(*LEG.line)
    c.set_line_width(2)
    c.stroke()
    c.restore()


def _hair(c, pts, w=2.0, a=0.8):
    smooth_path(c, pts)
    c.set_source_rgba(*LEG.line[:3], a)
    c.set_line_width(w)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.stroke()


def draw(c, st, x, y, s=1.0, ang=0.0, phase=0.0, walk=0.0, blink=False, happy=0.6, look=(0.0, 0.0), egg=0.0, kind="female",
         alpha=1.0):
    young = kind == "young"
    c.save()
    c.translate(x, y)
    c.rotate(ang + 0.04 * walk * math.sin(phase * 2))
    c.scale(s, s)
    c.push_group()
    c.set_line_join(cairo.LINE_JOIN_ROUND)

    def sw(k):                                               # legs of a pair step alternately
        return walk * math.sin(phase * 2 + k)
    for m in (-1, 1):
        for i, (bx, by, kx, ky, fx, fy) in enumerate(((38, -62, 66, -98, 62, -140), (56, -38, 100, -70, 118, -112))):
            d = 13 * sw(i * math.pi + (0 if m > 0 else math.pi))
            foot = (m * (fx + 0.3 * d), fy - d)
            knee = (m * kx, ky - 0.55 * d)
            _seg(c, st, [(m * bx, by), knee, foot], 22, 13)
            _sucker(c, st, *foot, math.atan2(foot[1] - knee[1], foot[0] - knee[0]))
            for q in (0.4, 0.75):                            # a few stiff hairs
                px, py = lerp(knee[0], foot[0], q), lerp(knee[1], foot[1], q)
                _hair(c, [(px, py), (px + m * 10, py + 1), (px + m * 18, py - 4)], 1.5, 0.6)
        # third pair: points back, two very long trailing hairs (a male's end in suckers too)
        d = 11 * sw(2.2 + (0 if m > 0 else math.pi))
        if kind == "male":
            foot = (m * 92, 118 - d)
            _seg(c, st, [(m * 52, 34), (m * 88, 66 - 0.5 * d), foot], 18, 11)
            _sucker(c, st, *foot, math.atan2(50, m * 8))
            foot4 = (m * 46, 112 + d)
            _seg(c, st, [(m * 34, 62), (m * 48, 88), foot4], 11, 8)
            _sucker(c, st, *foot4, math.pi / 2)
        else:
            foot = (m * 92, 92 - d)
            _seg(c, st, [(m * 54, 30), (m * 88, 50 - 0.5 * d), foot], 15, 9)
            w = 10 * math.sin(phase * 1.3 + m)
            _hair(c, [foot, (m * 102, 150 - d), (m * 100 + w, 210), (m * 84 + 1.6 * w, 262)], 2.4)
            _hair(c, [foot, (m * 92, 140 - d), (m * 82 + w, 188), (m * 70 + 1.5 * w, 224)], 2.0)
            if not young:                                    # fourth pair: a stub with one bristle
                _seg(c, st, [(m * 34, 62), (m * 49, 88), (m * 56, 110)], 10, 7)
                _hair(c, [(m * 45, 84), (m * 52, 104), (m * 50, 122)], 1.8)
        for k in (0, 1):                                     # hairs at the rear end
            _hair(c, [(m * (12 + 12 * k), 88), (m * (18 + 18 * k), 122), (m * (16 + 24 * k), 150)], 1.7, 0.7)
    # mouthparts: a blunt honey-brown cone
    st.part(c, lambda cc: smooth_path(cc, [(-21, -80), (-13, -108), (-4, -121), (4, -121), (13, -108), (21, -80)], closed=True),
            LEG, 0, -100, 24, seed=1801)
    st.line(c, [(0, -120), (0, -98)], 2.0, LEG.line, 0.8)

    def body(cc):
        smooth_path(cc, [(-24, -94), (24, -94), (56, -62), (72, -14), (68, 40), (42, 84), (12, 97), (-12, 97), (-42, 84), (-68, 40),
                         (-72, -14), (-56, -62)], closed=True)
    body(c)
    c.set_source_rgba(*BODY.base)
    c.fill()
    st.part(c, body, BODY, 0, 0, 96, seed=1802)
    c.save()
    body(c)
    c.clip()
    c.set_line_width(1.5)                                    # fine wavy ridges, like a fingerprint
    for k in range(13):
        yy = -34 + k * 11
        c.move_to(-74, yy + 9)
        c.curve_to(-34, yy - 7, 34, yy - 7, 74, yy + 9)
        c.set_source_rgba(*BODY.line[:3], 0.17)
        c.stroke()
    if egg > 0:                                              # one egg at a time shows through
        ellipse(c, 6, 40, 27 * egg, 42 * egg, 0.1)
        c.set_source_rgba(1, 1, 0.97, 0.9)
        c.fill_preserve()
        c.set_source_rgba(*EGG.line[:3], 0.5)
        c.set_line_width(2)
        c.stroke()
    for m in (-1, 1):                                        # amber plates where the legs join
        c.move_to(m * 20, -78)
        c.curve_to(m * 30, -62, m * 34, -50, m * 26, -38)
        c.set_source_rgba(*LEG.base[:3], 0.0)
        c.set_line_width(4)
        c.stroke()
    c.restore()
    r = 10.5
    for m in (-1, 1):
        st.eye(c, m * 22, -50, r, 0.1 if blink else 1.0, look)
        st.blush(c, m * 38, -32, 10, 0.45)
    st.smile(c, 0, -37, 17, k=happy)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def draw_egg(c, st, x, y, s=1.0, ang=0.0, crack=0.0, alpha=1.0):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)

    def path(cc):
        smooth_path(cc, [(-44, 0), (-32, -19), (0, -25), (32, -20), (46, -1), (34, 17), (0, 20), (-32, 16)], closed=True)
    path(c)
    c.set_source_rgba(*EGG.base[:3], alpha)
    c.fill()
    st.part(c, path, EGG, 0, -4, 42, seed=1805, alpha=alpha)
    ellipse(c, -8, -11, 18, 4.5, -0.1)
    c.set_source_rgba(1, 1, 1, 0.8 * alpha)
    c.fill()
    if crack > 0:
        pts = [(10, -24), (4, -13), (14, -5), (5, 5), (12, 18)]
        st.line(c, pts[:max(2, int(1 + crack * 4.01))], 2.6, EGG.line, alpha)
    c.restore()


def world(x, y, s, ang, p):
    dx, dy = rot_pt(p[0] * s, p[1] * s, ang)
    return x + dx, y + dy
