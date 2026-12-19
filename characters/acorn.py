"""ACORN — a deer ked (Lipoptena andaluciensis, female), a flat blood-feeding fly that loses her wings on a deer.
Steady, stubborn, at home once she has found her deer.

Must-haves (checked against a close-up photo of the relative Lipoptena cervi and the published descriptions):
  1. flat, leathery, shiny brown body: you look down on her; a broad chest plate with a pale rear edge
  2. a short wide head set close against the chest, one modest dark-red eye on each side, two tiny knob feelers sunk in pits
  3. six strong legs from the sides of the chest, held out sideways like a crab's: thick pale upper legs, slim lower legs,
     orange feet, each with two big black claws
  4. a sack-like hind body, pale bands on brown, bristly, rounder when she is fed or carries a young one
  5. long black bristles on the chest, upper legs and hind body
  6. winged: two see-through wings with a few strong veins at the front edge, longer than the body, folded flat over each other
  7. after landing the wings break near the base: two ragged pale stubs stay behind

draw(c, st, x, y, s, ...) — from above, head up when ang = 0, (x, y) = middle of the chest. About 200 units nose to tail at s = 1
      (a real one is about 3.5 mm).
pose: wings (left, right) 0 stub .. 1 whole; spread 0 folded over the back .. 1 held out; fly (beating), phase; walk (leg phase,
      tripod gait) and step 0..1; grip 0..1 legs pulled in and claws clenched; fed 0..1; belly(c) callback seen through the hind body
      with belly_a; dim 0..1 (eyes a shade duller); blink, look, happy, mouth (the feeding tube) 0..1
draw_wing(c, st, x, y, s, side, ang, alpha) — one shed wing, (x, y) = its broken base
draw_young(c, st, x, y, s, ang, dark, ...) — the young one: 0 a smooth cream egg-shape .. 1 a shiny black case; open_ 0..1 the cap lifts
WING_ROOT, BELLY — local points
"""
import math

import cairo

from engine.core import TAU, Palette, clamp, ease, ellipse, hexc, lerp, mix, prog, rng, rot_pt, smooth_path

NAME = "Acorn"
SPECIES = "deer ked"
BODY = Palette("#8a5330", "#c08a58", "#54301a", "#2c180c")
PLATE = Palette("#7a4426", "#b87a4a", "#482613", "#27140a")
PALE = Palette("#d2ab78", "#efd6ac", "#99733f", "#4a3218")
LEG = Palette("#c99c66", "#ecca98", "#8f6536", "#452c14")
FOOT = Palette("#d27a35", "#f2ab6a", "#95501c", "#48240c")
CLAW = hexc("#1d1512")
EYE = Palette("#5c2420", "#95504a", "#361210", "#1c0807")
WING = hexc("#e9ecea")
VEIN = hexc("#6b4a2c")
CREAM = Palette("#f4ead6", "#fffaf0", "#d4c19c", "#6d5836")
CASE = Palette("#2f2422", "#6a5852", "#171010", "#0c0808")
WING_ROOT = (34, -14)
BELLY = (0, 74)


def _wing_path(cc):
    """The right wing along +y (folded back) from its root at (0, 0)."""
    cc.move_to(-4, 0)
    cc.curve_to(8, -8, 16, 8, 22, 36)
    cc.curve_to(32, 84, 34, 130, 18, 160)
    cc.curve_to(8, 178, -16, 176, -26, 152)
    cc.curve_to(-38, 116, -34, 60, -16, 22)
    cc.curve_to(-11, 12, -8, 6, -4, 0)
    cc.close_path()


def _wing_shape(c, a=1.0, cut=0.0):
    """Membrane and veins; `cut` drops the part nearest the root (a shed wing has a ragged base)."""
    c.save()
    if cut:
        c.move_to(-60, 20)
        for i, q in enumerate((-22, -10, -2, 6, 14, 22)):
            c.line_to(q, 14 + (6 if i % 2 else 0))
        c.line_to(60, 18)
        c.line_to(60, 240)
        c.line_to(-60, 240)
        c.close_path()
        c.clip()
    _wing_path(c)
    c.set_source_rgba(*WING[:3], 0.50 * a)
    c.fill_preserve()
    g = cairo.LinearGradient(-30, 0, 30, 60)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.0)
    g.add_color_stop_rgba(0.5, 0.95, 0.9, 1.0, 0.28 * a)
    g.add_color_stop_rgba(1, 1, 1, 1, 0.0)
    c.set_source(g)
    c.fill_preserve()
    c.set_source_rgba(*VEIN[:3], 0.85 * a)
    c.set_line_width(2.6)
    c.stroke()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for pts, w in (([(0, 4), (17, 40), (26, 92), (25, 128)], 4.6), ([(-1, 6), (9, 46), (16, 96), (15, 150)], 3.0),
                   ([(-3, 8), (-2, 60), (1, 110), (-4, 168)], 2.0), ([(-6, 14), (-16, 66), (-18, 120), (-22, 154)], 1.6),
                   ([(-1, 56), (11, 60)], 1.8), ([(0, 92), (15, 98)], 1.8)):
        smooth_path(c, pts)
        c.set_source_rgba(*VEIN[:3], 0.80 * a)
        c.set_line_width(w)
        c.stroke()
    c.restore()


def draw_wing(c, st, x, y, s=1.0, side=1, ang=0.0, alpha=1.0):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s * side, s)
    _wing_shape(c, alpha, cut=1)
    c.restore()


def _ik(ax, ay, bx, by, l1, l2, side):
    dx, dy = bx - ax, by - ay
    d = max(1e-3, math.hypot(dx, dy))
    m = min(d, (l1 + l2) * 0.998)
    ca = clamp((l1 * l1 + m * m - l2 * l2) / (2 * l1 * m), -1, 1)
    h, al = l1 * math.sqrt(1 - ca * ca), l1 * ca
    ux, uy = dx / d, dy / d
    return ax + ux * al + side * uy * h, ay + uy * al - side * ux * h


# hip, where the foot rests, upper and lower leg length, which way the knee points (right side)
LEGS = (((30, -40), (88, -112), 50, 56, 1), ((36, -8), (116, -2), 54, 58, 1), ((30, 20), (104, 84), 56, 62, 1))


def _leg(c, st, i, side, walk, step, grip, fly, phase, seed):
    (hx, hy), (fx, fy), l1, l2, kn = LEGS[i]
    ph = walk * TAU + (0 if (i + (side > 0)) % 2 else math.pi)        # two sets of three feet take turns
    sw = math.sin(ph)
    up = max(0.0, math.cos(ph)) * step
    fx, fy = fx + 5 * up, fy - 17 * sw * step
    if grip:
        fx, fy = lerp(fx, fx * 0.86, grip), lerp(fy, fy * 0.94, grip)
    if fly:                                                  # in the air the legs trail loosely
        fx, fy = lerp(fx, fx * 0.86, fly), lerp(fy, fy * 0.6 + 44 + 6 * i + 4 * math.sin(phase * 0.8 + i), fly)
    kx, ky = _ik(hx, hy, fx, fy, l1, l2, kn)
    c.save()
    c.scale(side, 1)
    # upper leg: thick and pale
    d = math.hypot(kx - hx, ky - hy) or 1
    ux, uy = (kx - hx) / d, (ky - hy) / d
    nx, ny = -uy, ux

    def femur(cc):
        pts = [(hx - ux * 4 + nx * 7, hy - uy * 4 + ny * 7), (hx + ux * d * .35 + nx * 14, hy + uy * d * .35 + ny * 14),
               (hx + ux * d * .8 + nx * 10, hy + uy * d * .8 + ny * 10), (kx + ux * 5, ky + uy * 5),
               (hx + ux * d * .8 - nx * 9, hy + uy * d * .8 - ny * 9), (hx + ux * d * .35 - nx * 13, hy + uy * d * .35 - ny * 13),
               (hx - ux * 4 - nx * 7, hy - uy * 4 - ny * 7)]
        smooth_path(cc, pts, closed=True)
    # lower leg: slim, then the orange foot of short joints
    ax, ay = lerp(kx, fx, 0.66), lerp(ky, fy, 0.66)
    e = math.hypot(fx - kx, fy - ky) or 1
    vx, vy = (fx - kx) / e, (fy - ky) / e
    mx, my = -vy, vx

    def tibia(cc):
        smooth_path(cc, [(kx - vx * 4 + mx * 6, ky - vy * 4 + my * 6), (lerp(kx, ax, .6) + mx * 7, lerp(ky, ay, .6) + my * 7), (ax + mx * 5, ay + my * 5),
                         (ax - mx * 5, ay - my * 5), (lerp(kx, ax, .6) - mx * 6, lerp(ky, ay, .6) - my * 6), (kx - vx * 4 - mx * 6, ky - vy * 4 - my * 6)],
                    closed=True)
    for k in (-1, 1):                                        # two strong curved claws, like little grappling hooks
        o = 1 - 0.45 * grip
        c.move_to(fx + mx * 2 * k, fy + my * 2 * k)
        c.curve_to(fx + vx * 7 + mx * 9 * o * k, fy + vy * 7 + my * 9 * o * k, fx + vx * 13 + mx * 11 * o * k, fy + vy * 13 + my * 11 * o * k,
                   fx + vx * 19 + mx * 7 * o * k, fy + vy * 19 + my * 7 * o * k)
        c.set_source_rgba(*CLAW)
        c.set_line_width(3.6)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()
    for j in range(4):
        u = (j + 0.5) / 4
        st.ellipse(c, lerp(ax, fx, u), lerp(ay, fy, u), 6.2, 5.2, math.atan2(vy, vx), FOOT, seed=seed + j)
    for p, pal, r_ in ((tibia, LEG, 26), (femur, LEG, 30)):
        p(c)
        c.set_source_rgba(*pal.base)
        c.fill()
        st.part(c, p, pal, (hx + kx) / 2, (hy + ky) / 2, r_, seed=seed + 5)
    r = rng(seed)
    for j in range(7):                                       # black bristles on the upper leg, a few on the lower
        u = 0.15 + 0.12 * j
        bx, by_ = hx + ux * d * u - nx * 10, hy + uy * d * u - ny * 10
        st.line(c, [(bx, by_), (bx - nx * 11 + ux * 5, by_ - ny * 11 + uy * 5)], 1.8, CLAW, 0.85)
    for j in range(4):
        u = 0.15 + 0.14 * j
        bx, by_ = lerp(kx, fx, u) - mx * 6, lerp(ky, fy, u) - my * 6
        st.line(c, [(bx, by_), (bx - mx * 8 + vx * 5, by_ - my * 8 + vy * 5)], 1.5, CLAW, 0.8)
    c.restore()


def foot(i, side, grip=0.0):
    """Local point of a planted foot (leg i = 0 front .. 2 back) and the direction it points in: where its two hooks close."""
    (hx, hy), (fx, fy), l1, l2, kn = LEGS[i]
    fx, fy = lerp(fx, fx * 0.86, grip), lerp(fy, fy * 0.94, grip)
    kx, ky = _ik(hx, hy, fx, fy, l1, l2, kn)
    e = math.hypot(fx - kx, fy - ky) or 1
    return (side * fx, fy), (side * (fx - kx) / e, (fy - ky) / e)


def _chest(cc):
    smooth_path(cc, [(0, -58), (24, -54), (41, -36), (46, -8), (38, 18), (20, 30), (0, 33), (-20, 30), (-38, 18), (-46, -8), (-41, -36), (-24, -54)],
                closed=True)


def _hind(cc, fed):
    w, h = lerp(38, 56, fed), lerp(50, 66, fed)
    smooth_path(cc, [(0, 22), (22, 25), (w, 22 + h * .52), (w * .96, 22 + h * 1.05), (w * .55, 22 + h * 1.48), (0, 22 + h * 1.56),
                     (-w * .55, 22 + h * 1.48), (-w * .96, 22 + h * 1.05), (-w, 22 + h * .52), (-22, 25)], closed=True)


def _head(cc):
    smooth_path(cc, [(0, -100), (15, -98), (30, -88), (37, -72), (30, -56), (12, -50), (-12, -50), (-30, -56), (-37, -72), (-30, -88), (-15, -98)],
                closed=True)


def draw(c, st, x, y, s=1.0, ang=0.0, wings=(0.0, 0.0), spread=0.0, fly=0.0, phase=0.0, walk=0.0, step=0.0, grip=0.0, fed=0.0, belly=None,
         belly_a=0.0, dim=0.0, blink=False, look=(0.0, 0.0), happy=0.6, mouth=0.0, alpha=1.0, shadow=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    if shadow:
        g = cairo.RadialGradient(4, 22, 20, 4, 22, 128)
        g.add_color_stop_rgba(0, 0.15, 0.07, 0.02, 0.42 * shadow)
        g.add_color_stop_rgba(1, 0.15, 0.07, 0.02, 0)
        c.set_source(g)
        c.arc(4, 22, 128, 0, TAU)
        c.fill()
    if mouth > 0.02:                                         # the thin feeding tube slides out of its sheath
        st.line(c, [(0, -92), (0, -100 - 24 * mouth)], 4.5, hexc("#3a1c10"))
        st.line(c, [(0, -96), (0, -100 - 22 * mouth)], 1.8, hexc("#c9604a"))
    for side in (-1, 1):
        for i in (2, 0, 1):
            _leg(c, st, i, side, walk, step, grip, fly, phase, 3110 + 10 * i + (side > 0) * 5)
    # ---- hind body
    hp = lambda cc: _hind(cc, fed)
    hp(c)
    c.set_source_rgba(*BODY.base)
    c.fill()
    st.part(c, hp, BODY, 0, 70, 70, seed=3150)
    c.save()
    hp(c)
    c.clip()
    h = lerp(50, 66, fed)
    for k, v in enumerate((0.42, 0.74, 1.04, 1.32)):         # pale patches on both sides, dark seams between the rings
        yy = 22 + h * v
        for m in (-1, 1):
            w = lerp(38, 56, fed)
            smooth_path(c, [(m * w * 0.16, yy + 2), (m * w * 0.55, yy - 5), (m * w * 1.1, yy - 9), (m * w * 1.1, yy + 4), (m * w * 0.55, yy + 6)], closed=True)
            c.set_source_rgba(*PALE.light[:3], 0.42)
            c.fill()
        smooth_path(c, [(-60, yy + h * 0.10), (0, yy + h * 0.17), (60, yy + h * 0.10)])
        c.set_source_rgba(*BODY.line[:3], 0.30)
        c.set_line_width(2)
        c.stroke()
    ellipse(c, -16, 40, 16, 34, 0.2)
    c.set_source_rgba(1, 0.95, 0.85, 0.14)
    c.fill()
    if belly and belly_a > 0:
        c.push_group()
        g = cairo.RadialGradient(0, 76, 10, 0, 76, 74)
        g.add_color_stop_rgba(0, *hexc("#f7cdb4"))
        g.add_color_stop_rgba(0.65, *hexc("#eba98c"))
        g.add_color_stop_rgba(1, *BODY.base)
        c.set_source(g)
        c.paint()
        belly(c)
        c.pop_group_to_source()
        c.paint_with_alpha(belly_a)
    c.restore()
    r = rng(3151)
    for k in range(26):                                      # bristles round the hind edge
        a = lerp(0.12, 0.88, k / 25) * math.pi
        w = lerp(38, 56, fed)
        bx, by_ = math.cos(a) * w * 0.98, 22 + h * 0.80 + math.sin(a) * h * 0.74
        ln = r.uniform(9, 16)
        st.line(c, [(bx, by_), (bx + math.cos(a) * ln * 0.8, by_ + math.sin(a) * ln + 2)], 1.6, CLAW, 0.8)
    # ---- head, set close against the chest
    _head(c)
    c.set_source_rgba(*PALE.dark)
    c.fill()
    hp_ = Palette(mix(BODY.base, PALE.base, 0.45), mix(BODY.light, PALE.light, 0.5), BODY.base, BODY.line)
    st.part(c, _head, hp_, 0, -78, 36, seed=3163)
    for m in (-1, 1):                                        # one modest dark-red eye on each side of the head
        ellipse(c, m * 8.5, -97, 5.5, 4.2, m * 0.4)          # the short knob feelers, each in its pit
        c.set_source_rgba(*BODY.dark)
        c.fill()
        st.line(c, [(m * 9, -99), (m * 13, -108)], 1.8, CLAW)
        st.line(c, [(m * 8, -99), (m * 7, -108)], 1.5, CLAW)
        ex, ey = m * 26.5, -76
        if blink:
            st.line(c, [(ex - 8, ey - 1), (ex, ey + 4), (ex + 8, ey - 1)], 3, CLAW)
            continue
        ellipse(c, ex, ey, 10.5, 14.5, m * -0.22)
        c.set_source_rgba(*mix(EYE.dark, hexc("#453733"), 0.75 * dim))
        c.fill_preserve()
        c.set_source_rgba(*EYE.line)
        c.set_line_width(2.6)
        c.stroke()
        c.save()
        ellipse(c, ex, ey, 10.5, 14.5, m * -0.22)
        c.clip()
        ellipse(c, ex + 2, ey + 8, 9, 8)                     # a dark-red glow low in the eye
        c.set_source_rgba(*EYE.light[:3], 0.55 * (1 - 0.85 * dim))
        c.fill()
        c.restore()
        if st.faces:
            lx, ly = look[0] * 2.2, look[1] * 2.6
            ellipse(c, ex - 3 + lx, ey - 5 + ly, 3.6, 4.4)
            c.set_source_rgba(1, 1, 1, 0.95 - 0.55 * dim)
            c.fill()
            ellipse(c, ex + 3.4 + lx, ey + 4 + ly, 1.6, 2.0)
            c.set_source_rgba(1, 1, 1, 0.8 - 0.6 * dim)
            c.fill()
    if st.faces:
        for m in (-1, 1):
            st.blush(c, m * 15, -62.5, 5.2, 0.45)
        st.smile(c, 0, -69, 13, hexc("#3a1a0c"), k=happy)
    # ---- chest plate
    _chest(c)
    c.set_source_rgba(*PLATE.base)
    c.fill()
    st.part(c, _chest, PLATE, 0, -14, 46, seed=3170)
    c.save()
    _chest(c)
    c.clip()
    smooth_path(c, [(-44, 10), (-24, 22), (0, 24), (24, 22), (44, 10), (30, 40), (0, 46), (-30, 40)], closed=True)      # the pale rear edge
    c.set_source_rgba(*PALE.base[:3], 0.85)
    c.fill()
    for pts in ([(0, -54), (0, 18)], [(-34, -14), (-12, -8), (12, -8), (34, -14)]):      # the seams of the plate
        smooth_path(c, pts)
        c.set_source_rgba(*PLATE.line[:3], 0.6)
        c.set_line_width(2)
        c.stroke()
    ellipse(c, -19, -33, 11, 6, -0.6)                        # leathery shine
    c.set_source_rgba(1, 0.94, 0.84, 0.50)
    c.fill()
    ellipse(c, 18, -30, 7, 3.5, 0.6)
    c.set_source_rgba(1, 0.94, 0.84, 0.28)
    c.fill()
    c.restore()
    for bx, by_, dx in ((-30, -40, -8), (30, -40, 8), (-38, -20, -11), (38, -20, 11), (-14, -20, -3), (14, -20, 3), (-13, 4, -2), (13, 4, 2),
                        (-27, 14, -7), (27, 14, 7), (-9, 20, -2), (9, 20, 2)):
        st.line(c, [(bx, by_), (bx + dx * 0.6, by_ + 9), (bx + dx, by_ + 19)], 1.9, CLAW, 0.9)
    # ---- wings or stubs
    beat = math.sin(phase * 40)
    for side, k in ((-1, wings[0]), (1, wings[1])):
        rx, ry = WING_ROOT[0] * side, WING_ROOT[1]
        if k > 0.5:
            copies = ((0.30, 0.55), (-0.30, 0.55), (0, 0.35)) if fly > 0.5 else ((0.0, 1.0),)
            for off, a in copies:
                fold = 0.19 + 0.06 * (side > 0)              # folded: both lie along the back, one over the other
                sp = max(spread, fly)
                w_a = lerp(fold, -1.75, sp) + (0.42 * beat + off) * fly
                c.save()
                c.translate(rx, ry)
                c.scale(side, 1)
                c.rotate(w_a)
                _wing_shape(c, a)
                c.restore()
        else:                                                # the ragged stub
            c.save()
            c.translate(rx, ry)
            c.scale(side, 1)
            c.rotate(-0.55)

            def stub(cc):
                cc.move_to(-7, -2)
                cc.line_to(8, -4)
                cc.line_to(11, 12)
                cc.line_to(6, 9)
                cc.line_to(3, 16)
                cc.line_to(-2, 10)
                cc.line_to(-7, 13)
                cc.close_path()
            st.part(c, stub, Palette("#e6dcc6", "#fbf6ea", "#b8a684", "#5a4630"), 0, 5, 12, seed=3180 + side)
            c.restore()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


# ================================================================ the young one
def _young_path(cc):
    smooth_path(cc, [(0, -46), (22, -40), (36, -18), (38, 8), (28, 34), (10, 46), (-10, 46), (-28, 34), (-38, 8), (-36, -18), (-22, -40)], closed=True)


def draw_young(c, st, x, y, s=1.0, ang=0.0, dark=0.0, open_=0.0, alpha=1.0, outline=True):
    pal = Palette(mix(CREAM.base, CASE.base, dark), mix(CREAM.light, CASE.light, dark), mix(CREAM.dark, CASE.dark, dark), mix(CREAM.line, CASE.line, dark))
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    c.save()
    if open_ > 0.01:
        ellipse(c, 0, -20, 35, 9)
        c.set_source_rgba(*hexc("#0c0706"))
        c.fill_preserve()
        c.set_source_rgba(*CASE.light)
        c.set_line_width(3)
        c.stroke()
        c.move_to(-80, -20)
        c.line_to(-35, -20)
        c.curve_to(-30, -9, 30, -9, 35, -20)
        c.line_to(80, -20)
        c.line_to(80, 90)
        c.line_to(-80, 90)
        c.close_path()
        c.clip()
    _young_path(c)
    c.set_source_rgba(*pal.base)
    c.fill()
    st.part(c, _young_path, pal, 0, -4, 44, seed=3190)
    c.save()
    _young_path(c)
    c.clip()
    for m in (-1, 1):                                        # rows of small pits down the sides
        for j in range(6):
            ellipse(c, m * (24 + 5 * math.sin(math.pi * j / 5)), -26 + 11 * j, 2.2, 1.6)
            c.set_source_rgba(*pal.line[:3], 0.35)
            c.fill()
    ellipse(c, 0, 45, 14, 9)                                 # the dark plate at the tail end
    c.set_source_rgba(*hexc("#1a0f0c")[:3], 0.75)
    c.fill()
    ellipse(c, -13, -14, 7, 19, 0.35)
    c.set_source_rgba(1, 1, 1, lerp(0.55, 0.42, dark))
    c.fill()
    ellipse(c, -17, 14, 3, 6, 0.2)
    c.set_source_rgba(1, 1, 1, 0.3)
    c.fill()
    c.restore()
    c.restore()
    if open_ > 0.01:                                         # the cap tips off
        c.save()
        c.translate(30 * open_, -30 - 26 * open_)
        c.rotate(1.2 * open_)
        st.part(c, lambda cc: smooth_path(cc, [(-30, 6), (-20, -10), (0, -17), (20, -10), (30, 6), (0, 11)], closed=True), pal, 0, -4, 26, seed=3191)
        c.restore()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()
