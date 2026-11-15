"""SPRINKLE — the hummingbird flower mite (*Proctolaelaps kirmsei*, female). About half a millimetre long: an oval,
pale-honey body covered by one back shield with paired fine hairs (setae), eight slim jointed legs fanning out from
the FRONT half of the body, the first pair held forward like feelers (mesostigmatid mites walk on six legs and feel
the way with the front two), and a small pointed tip of mouthparts (two tiny pincers between two palps).
Tiny, plucky, a determined little traveller. Lives in firebush flowers, rides between them in a hummingbird's nose.

draw_top(c, st, x, y, s, **pose) — the MAIN view: from above (how mites are usually seen), facing RIGHT,
      (x, y) = middle of the body. Use `ang` to point her anywhere.
draw(c, st, x, y, s, **pose) — side view facing RIGHT, (x, y) = middle of the body; feet at y + FEET_Y * s.
pose: phase (walk/run cycle time), run (0..1 bigger, faster strides), feel (feeler wave time), tuck (0..1 legs
      folded in: riding / hiding), face (None = style default; True/False forces it), blink, happy, ang, alpha
draw_egg(c, st, x, y, s, ang) — a pale oval egg.
Real mites of this kind have NO eyes. The "real" style never draws a face; elsewhere the face is two tiny dots.
"""
import math

import cairo

from engine.core import TAU, Palette, ellipse, hexc, lerp

NAME = "Sprinkle"
SPECIES = "hummingbird flower mite"
BODY = Palette("#e3b96e", "#f8e2b0", "#a0703a")
SHIELD = Palette("#d4a35a", "#efcd8c", "#8c5c2a")
LEG = Palette("#cf9d5a", "#f1d4a0", "#87592a")
EGG = Palette("#f7efd9", "#ffffff", "#cdbf9c")
FEET_Y = 40


def _chain(c, st, pts, w0, w1, alpha, hairs=True):
    """A jointed leg: segments that taper from w0 to w1, a pale bead at each joint, a hair on each segment."""
    n = len(pts) - 1
    for i in range(n):
        w = lerp(w0, w1, i / max(1, n - 1))
        a, b = pts[i], pts[i + 1]
        st.line(c, [a, b], w, LEG.dark, alpha)
        st.line(c, [a, b], w * 0.5, LEG.base, alpha)
        if hairs:
            mx, my = lerp(a[0], b[0], 0.6), lerp(a[1], b[1], 0.6)
            dx, dy = b[0] - a[0], b[1] - a[1]
            L = math.hypot(dx, dy) or 1
            nx, ny = -dy / L, dx / L
            st.line(c, [(mx, my), (mx + nx * 5 + dx / L * 4, my + ny * 5 + dy / L * 4)], 0.9, LEG.dark, 0.6 * alpha)
    for p in pts[1:-1]:
        c.arc(p[0], p[1], w1 * 0.45, 0, TAU)
        c.set_source_rgba(*LEG.light[:3], 0.75 * alpha)
        c.fill()


def _face(st, real, face):
    return (not real) if face is None else face


# ------------------------------------------------------------------ top view
# hips (x, y>0 side) and resting knee / foot for legs I..IV; mirrored for the other side
_TOP_LEGS = [
    ((30, 15), (52, 28), (70, 34), (92, 30)),     # I: forward, a feeler
    ((18, 23), (30, 44), (40, 58), (46, 70)),     # II
    ((4, 27), (0, 50), (-6, 64), (-10, 76)),      # III
    ((-10, 26), (-26, 44), (-40, 56), (-56, 64)),  # IV: back
]


def _shield(cc):
    ellipse(cc, -2, 0, 44, 30)


def draw_top(c, st, x, y, s, phase=0.0, run=0.0, feel=0.0, tuck=0.0, face=None, blink=False, happy=0.0, ang=0.0,
             alpha=1.0):
    real = st.realistic
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    speed = 6 + 8 * run
    for side in (1, -1):
        for i, leg in enumerate(_TOP_LEGS):
            hip = leg[0]
            if i == 0:  # feeler: waves, does not walk
                w = math.sin(feel * 3 + (0 if side > 0 else 1.4))
                pts = [hip, (leg[1][0], leg[1][1] + 3 * w), (leg[2][0] + 2 * w, leg[2][1] + 4 * w),
                       (leg[3][0] + 4 * w, leg[3][1] + 7 * w)]
            else:  # alternating tripods: the two sides and neighbouring legs are half a cycle apart
                ph = phase * speed + i * math.pi + (0 if side > 0 else math.pi)
                sw = math.sin(ph) * (7 + 9 * run)
                pts = [hip] + [(px + sw * k / 3, py) for k, (px, py) in enumerate(leg[1:], start=1)]
            pts = [(lerp(px, hip[0] + (px - hip[0]) * 0.35, tuck), lerp(py, hip[1] + (py - hip[1]) * 0.3, tuck))
                   for px, py in pts]
            pts = [(px, py * side) for px, py in pts]
            _chain(c, st, pts, 5.0 if i else 4.2, 3.0 if i else 2.4, 1.0)
            if i == 0:  # sensory hairs at the feeler tip
                tx, ty = pts[-1]
                for k in range(3):
                    a = -0.6 + 0.6 * k
                    st.line(c, [(tx, ty), (tx + 7 * math.cos(a), ty + 7 * math.sin(a))], 1.0, LEG.dark, 0.7)
    # mouthparts: a small pointed tip — two palps either side of a pair of tiny pincers
    for sd in (1, -1):
        _chain(c, st, [(40, 6 * sd), (50, 9 * sd), (58, 8 * sd)], 3.2, 2.4, 1.0, hairs=False)
        st.line(c, [(40, 2 * sd), (56, 1.5 * sd)], 2.0, LEG.dark, 0.9)

    def snout(cc):
        cc.move_to(37, -7)
        cc.curve_to(43, -6, 47, -3, 48, 0)
        cc.curve_to(47, 3, 43, 6, 37, 7)
        cc.close_path()

    st.silhouette(c, [_shield, snout], BODY, 0, 0, 44, seed=620)
    c.save()  # the shield: a faint rim just inside the body edge, paired hairs, a soft dome highlight
    _shield(c)
    c.clip()
    ellipse(c, -2, 0, 38, 25)
    c.set_source_rgba(*SHIELD.base[:3], 0.55)
    c.fill()
    ellipse(c, -2, 0, 38, 25)
    c.set_source_rgba(*SHIELD.dark[:3], 0.35)
    c.set_line_width(1.2)
    c.stroke()
    for (hx, hy, L) in ((26, 9, 6), (16, 15, 6), (6, 9, 5), (-4, 17, 6), (-14, 8, 5), (-22, 18, 7), (-30, 6, 6)):
        for sd in (1, -1):  # setae point backwards
            st.line(c, [(hx, hy * sd), (hx - L, hy * sd + 1.5 * sd)], 1.0, SHIELD.dark, 0.65)
    c.restore()
    for sd in (1, -1):  # a few long hairs off the back edge
        for hy in (8, 18):
            bx = -2 - 44 * math.sqrt(max(0.0, 1 - (hy / 30) ** 2))
            st.line(c, [(bx + 2, hy * sd), (bx - 9, hy * sd * 1.25)], 1.1, SHIELD.dark, 0.7)
    st.shine(c, -10, -9, 18, 7, -0.15, 0.3)
    if _face(st, real, face):
        for sd in (1, -1):
            if blink:
                st.line(c, [(28, 6 * sd - 2), (28, 6 * sd + 2)], 1.6, hexc("#2a1a10"))
            else:
                c.arc(28, 6 * sd, 2.6, 0, TAU)
                c.set_source_rgba(0.1, 0.06, 0.03, 1)
                c.fill()
                c.arc(27.2, 6 * sd - 0.9, 0.9, 0, TAU)
                c.set_source_rgba(1, 1, 1, 0.9)
                c.fill()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


# ------------------------------------------------------------------ side view
def _side_legs(c, st, phase, run, tuck, far):
    """Legs II–IV walk; leg I (front) is held forward as a feeler."""
    alpha = 0.55 if far else 1.0
    off = math.pi if far else 0.0
    hips = [(16, 12), (2, 15), (-12, 14)]
    reach = [24, 2, -24]
    for i, (hx, hy) in enumerate(hips):
        ph = phase * (6 + 8 * run) + i * math.pi + off
        swing = math.sin(ph) * (6 + 9 * run)
        lift = max(0.0, math.cos(ph)) * (5 + 5 * run)
        fx = hx + reach[i] + swing + (5 if far else 0)
        kx = hx + reach[i] * 0.55 + swing * 0.5
        pts = [(hx, hy), (kx, hy - 6 - lift * 0.3), (lerp(kx, fx, 0.6), FEET_Y * 0.55 - lift * 0.6),
               (fx, FEET_Y - lift)]
        pts = [(lerp(px, hx, tuck * 0.6), lerp(py, hy + 4, tuck)) for px, py in pts]
        _chain(c, st, pts, 4.6, 2.8, alpha)


def _side_feeler(c, st, feel, tuck, far):
    alpha = 0.55 if far else 1.0
    w = math.sin(feel * 3 + (1.3 if far else 0))
    pts = [(28, 6), (48, -6 + 3 * w), (66, -14 + 5 * w), (86, -18 + 8 * w)]
    pts = [(lerp(px, 28 + (px - 28) * 0.3, tuck), lerp(py, 6, tuck)) for px, py in pts]
    _chain(c, st, pts, 4.0, 2.4, alpha)


def draw(c, st, x, y, s, phase=0.0, run=0.0, feel=0.0, tuck=0.0, face=None, blink=False, happy=0.0, ang=0.0,
         alpha=1.0):
    real = st.realistic
    c.save()
    c.translate(x, y)
    c.rotate(ang - 0.06 * run)
    c.scale(s, s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.translate(0, -1.2 * abs(math.sin(phase * (6 + 8 * run))) * (1 + run))  # trot bounce
    _side_feeler(c, st, feel, tuck, far=True)
    _side_legs(c, st, phase, run, tuck, far=True)

    def body(cc):  # a low dome: flat underside, rounded back
        cc.move_to(-42, 8)
        cc.curve_to(-46, -14, -26, -28, 0, -28)
        cc.curve_to(26, -28, 42, -14, 40, 4)
        cc.curve_to(38, 14, 20, 18, 0, 18)
        cc.curve_to(-22, 18, -40, 16, -42, 8)
        cc.close_path()

    def snout(cc):  # mouthparts continue the body forward, low down
        cc.move_to(32, -2)
        cc.curve_to(44, 0, 52, 4, 54, 7)
        cc.curve_to(50, 11, 42, 13, 32, 13)
        cc.close_path()

    st.silhouette(c, [body, snout], BODY, 0, 0, 44, seed=600)
    st.line(c, [(40, 5), (52, 9), (58, 15)], 2.4, LEG.dark, 0.8)  # a palp
    c.save()
    body(c)
    c.clip()
    c.move_to(-46, 4)  # the shield's lower edge
    c.curve_to(-20, 10, 20, 10, 44, 0)
    c.line_to(44, -40)
    c.line_to(-46, -40)
    c.close_path()
    c.set_source_rgba(*SHIELD.base[:3], 0.55)
    c.fill()
    c.restore()
    for i, hx in enumerate((-34, -20, -6, 8, 22)):  # setae along the back, pointing back
        hy = -26 + (hx / 40) ** 2 * 14
        st.line(c, [(hx, hy), (hx - 7, hy - 4)], 1.1, SHIELD.dark, 0.7)
    st.shine(c, -6, -17, 16, 5, -0.05, 0.3)
    if _face(st, real, face):
        ex, ey = 24, -6
        if blink:
            st.line(c, [(ex - 3, ey), (ex + 3, ey)], 1.8, hexc("#2a1a10"))
        else:
            c.arc(ex, ey, 3.4, 0, TAU)
            c.set_source_rgba(0.1, 0.06, 0.03, 1)
            c.fill()
            c.arc(ex - 1, ey - 1.2, 1.1, 0, TAU)
            c.set_source_rgba(1, 1, 1, 0.9)
            c.fill()
        st.blush(c, ex + 4, ey + 9, 4, 0.3 + 0.2 * happy)
    _side_legs(c, st, phase, run, tuck, far=False)
    _side_feeler(c, st, feel, tuck, far=False)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def draw_egg(c, st, x, y, s, ang=0.0, alpha=1.0):
    st.ellipse(c, x, y, 16 * s, 11 * s, ang, EGG, seed=610, alpha=alpha)
    st.shine(c, x - 4 * s, y - 4 * s, 5 * s, 2.5 * s, ang, 0.5 * alpha)
