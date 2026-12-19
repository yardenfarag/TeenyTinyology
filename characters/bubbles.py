"""BUBBLES — a seal louse (Lepidophthirus macrorhini, female), about 3 mm long. She lives on southern elephant seals.

Plump, flat and broad, toffee-brown with darker claws: "they look like miniature crabs" (the scientist who studies them).
Steady, snug, completely unimpressed by the deep sea.

Must-haves (electron microscope photo in Leonardi, Soto & Negrete 2017; Wikipedia; Insects 16:574):
 1. Three parts that run into each other: a small head wider than long, sunk into a broad chest; a big round flat belly
    with a swollen rim and a dip inside it
 2. SIX short thick legs, all on the chest; the first pair small and pointed, the second and third pairs end in a huge
    claw folded inwards to clamp onto a hair
 3. Two short stubby antennae of four parts, pointing out sideways
 4. No wings, no waist
 5. Tiny flat scales all over her back (a grown louse; the young have none), longer bristles along the sides and the tail
 6. She walks slowly and low, three legs at a time, and grips hairs
Real ones have no eyes: the face is ours.

draw(c, st, x, y, s, ...) — from above, head toward -y (up), (x, y) = middle of the body, 200 units = 3.2 mm.
      ang, phase + walk (0..1 tripod walk), grip (0..1 claws clamped shut, legs pulled in), fed (0..1 belly red with blood),
      blink, sleepy (0..1 half-closed eyes), happy, look, squeeze (0..1 pressed flat by the water), shine (0..1 scales glint),
      young (a nymph: pale, no scales, smaller belly), tone (0..1 cold blue cast), alpha
draw_egg(c, st, x, y, s, ang, lid) — one egg, its foot glued to a hair; lid 0 closed .. 1 open
"""
import math

import cairo

from engine.core import TAU, Palette, clamp, ellipse, hexc, lerp, mix, rng, rot_pt, smooth_path

NAME = "Bubbles"
SPECIES = "seal louse"
BODY = Palette("#c98b4f", "#f0c78e", "#8d5729", "#472a12")
LEG = Palette("#9c5f30", "#cf945c", "#693a18", "#3a200d")
CLAW = Palette("#5e3418", "#a5713f", "#3a1e0c", "#241207")
NYMPH = Palette("#ecd0a4", "#fbeccd", "#c39a66", "#7a5a34")
EGG = Palette("#f3ead2", "#fffaf0", "#cdbb95", "#86704a")
BODY_LEN = 200
HEAD = (0, -78)


def _abdomen(cc, k=1.0):
    smooth_path(cc, [(-50, -14), (0, -18), (50, -14), (71 * k, 18), (74 * k, 52), (58 * k, 86), (28, 106), (0, 111), (-28, 106), (-58 * k, 86),
                     (-74 * k, 52), (-71 * k, 18)], closed=True)


def _thorax(cc):
    smooth_path(cc, [(-32, -66), (0, -62), (32, -66), (50, -44), (60, -10), (52, 16), (0, 22), (-52, 16), (-60, -10), (-50, -44)], closed=True)


def _head(cc):
    smooth_path(cc, [(-28, -60), (-30, -76), (-22, -92), (0, -99), (22, -92), (30, -76), (28, -60), (0, -54)], closed=True)


def _leg(c, st, m, i, root, d, grip, held=None):
    """One leg: a thick upper part and a claw that folds in towards the body. m = side, i = 0 front .. 2 back."""
    L = (32, 42, 54)[i]
    a = (-0.66, -0.10, 0.60)[i] + 0.30 * d                  # out from the body; + = backwards
    a = lerp(a, (-0.54, -0.02, 0.66)[i], grip)
    L *= 1 - 0.16 * grip
    kx, ky = root[0] + math.cos(a) * L, root[1] + math.sin(a) * L
    w = (20, 27, 29)[i]
    path = lambda cc: smooth_path(cc, [(root[0] - 6, root[1] - w * 0.55), (lerp(root[0], kx, 0.6), lerp(root[1], ky, 0.6) - w * 0.56), (kx + 3, ky - w * 0.34),
                                       (kx + 5, ky + w * 0.28), (lerp(root[0], kx, 0.6), lerp(root[1], ky, 0.6) + w * 0.52), (root[0] - 6, root[1] + w * 0.5)], closed=True)
    c.save()
    c.scale(m, 1)
    path(c)
    c.set_source_rgba(*LEG.base)
    c.fill()
    st.part(c, path, LEG, kx - 10, ky, 24, seed=2301 + i)
    if held is not None and i == 1:
        held(c, m)                                           # a hair in her grip: over the leg, under the claw
    c.translate(kx - 1, ky + 1)
    fold = lerp((0.75, 1.30, 1.45)[i], (1.1, 1.95, 2.05)[i], grip) + 0.12 * d
    c.rotate(a + fold)
    q = (0.62, 1.0, 1.08)[i]
    claw = lambda cc: smooth_path(cc, [(-7 * q, -11 * q), (12 * q, -14 * q), (34 * q, -8 * q), (50 * q, 6 * q), (54 * q, 16 * q), (40 * q, 12 * q), (22 * q, 10 * q),
                                       (6 * q, 11 * q), (-7 * q, 8 * q)], closed=True)
    claw(c)
    c.set_source_rgba(*CLAW.base)
    c.fill()
    st.part(c, claw, CLAW, 20 * q, 0, 24 * q, seed=2305 + i)
    c.move_to(4 * q, -8 * q)
    c.curve_to(18 * q, -11 * q, 32 * q, -5 * q, 42 * q, 3 * q)
    c.set_source_rgba(*CLAW.light[:3], 0.75)
    c.set_line_width(3.4 * q)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.stroke()
    c.restore()


def _bristles(c, pts, ln, col, a=0.85, w=1.7):
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for x, y, t in pts:
        c.move_to(x, y)
        c.curve_to(x + math.cos(t) * ln * 0.5, y + math.sin(t) * ln * 0.5, x + math.cos(t + 0.15) * ln * 0.8, y + math.sin(t + 0.15) * ln * 0.8,
                   x + math.cos(t + 0.25) * ln, y + math.sin(t + 0.25) * ln)
        c.set_source_rgba(*col[:3], a)
        c.set_line_width(w)
        c.stroke()


def draw(c, st, x, y, s=1.0, ang=0.0, phase=0.0, walk=0.0, grip=0.0, fed=0.0, blink=False, sleepy=0.0, happy=0.6, look=(0.0, 0.0), squeeze=0.0,
         shine=0.0, young=False, tone=0.0, alpha=1.0, shadow=0.0, held=None):
    pal = NYMPH if young else BODY
    c.save()
    c.translate(x, y)
    if shadow > 0:
        st.shadow(c, 6 * s, 20 * s, 112 * s, 120 * s, shadow)
    c.rotate(ang + 0.045 * walk * math.sin(phase * 2))
    c.scale(s * (1 + 0.05 * squeeze), s * (1 - 0.07 * squeeze))
    c.push_group()
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    for i, root in ((2, (44, 12)), (1, (48, -22)), (0, (38, -48))):
        for m in (-1, 1):                                    # tripod walk: front and back leg of one side with the middle of the other
            tri = 0 if (i % 2 == 0) == (m > 0) else math.pi
            _leg(c, st, m, i, root, walk * math.sin(phase * 2 + tri), grip, held)
    # antennae: four stubby parts
    for m in (-1, 1):
        wig = 0.16 * math.sin(phase * 1.7 + m) * (1 - 0.8 * sleepy)
        ax, ay, t = m * 22, -84.0, (-0.32 + wig)
        for j, (ln, w) in enumerate(((10, 13), (9, 11), (8, 9), (9, 7))):
            bx, by = ax + m * math.cos(t) * ln, ay + math.sin(t) * ln
            for col, ww in ((LEG.line, w + 3.6), ((NYMPH if young else LEG).base, w)):
                c.move_to(ax, ay)
                c.line_to(bx, by)
                c.set_source_rgba(*col)
                c.set_line_width(ww)
                c.set_line_cap(cairo.LINE_CAP_ROUND)
                c.stroke()
            ax, ay = bx, by
            t -= 0.07
    k = (0.86 if young else 1.0) + 0.06 * fed
    if not young:
        pts = []
        for j in range(22):                                  # long bristles round the belly
            a = -0.35 + j / 21 * (math.pi + 0.70)
            pts.append((math.cos(a) * 70 * k, 46 + math.sin(a) * 62, a + 0.25 * math.cos(a)))
        _bristles(c, pts, 21, BODY.line)
        _bristles(c, [(m * (40 + 3 * j), -56 + 11 * j, (math.pi if m < 0 else 0) - m * (0.2 - 0.1 * j)) for m in (-1, 1) for j in range(5)], 13, BODY.line, 0.7, 1.4)
    # one body
    parts = [lambda cc: _abdomen(cc, k), _thorax, _head]
    for q in parts:
        q(c)
        c.set_source_rgba(*pal.base)
        c.fill()
    st.silhouette(c, parts, pal, 0, 10, 108, seed=2310)
    c.save()
    for q in parts:
        q(c)
    c.clip()
    red = hexc("#a3272c")
    c.save()
    c.translate(0, 48)
    c.scale(1, 1.18)
    g = cairo.RadialGradient(0, 0, 4, 0, 0, 52)              # the dip in the belly; the blood shows through there
    col = mix(pal.dark, red, clamp(fed * 1.2))
    g.add_color_stop_rgba(0, *mix(pal.light, red, clamp(fed * 1.1))[:3], lerp(0.50, 0.90, fed))
    g.add_color_stop_rgba(0.72, *mix(pal.base, red, clamp(fed * 1.1))[:3], lerp(0.30, 0.85, fed))
    g.add_color_stop_rgba(0.92, *col[:3], 0.55)
    g.add_color_stop_rgba(1, *col[:3], 0)
    c.arc(0, 0, 52, 0, TAU)
    c.set_source(g)
    c.fill()
    c.restore()
    if not young:                                            # rows of tiny flat scales, lying back
        r = rng(2311)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for row in range(27):
            yy0 = -90 + row * 7.6
            off = 3.6 if row % 2 else 0.0
            for col_ in range(-11, 12):
                xx = col_ * 7.2 + off + r.uniform(-1.8, 1.8)
                yy = yy0 + r.uniform(-1.7, 1.7)
                tilt = xx * 0.010 if yy > -30 else xx * 0.004
                ln = 6.2 + r.uniform(-1, 1)
                gl = 0.0
                if shine > 0:
                    gl = shine * max(0.0, math.sin(phase * 3 - (xx + yy) * 0.045)) ** 6
                c.move_to(xx, yy)
                c.line_to(xx - math.sin(tilt) * ln * -1, yy + math.cos(tilt) * ln)
                c.set_source_rgba(*mix(BODY.line, (1, 0.98, 0.85, 1), gl)[:3], 0.40 + 0.5 * gl)
                c.set_line_width(1.6 + 1.2 * gl)
                c.stroke()
                c.move_to(xx + 1.6, yy - 0.6)
                c.line_to(xx + 1.6 + math.sin(tilt) * ln, yy - 0.6 + math.cos(tilt) * ln * 0.8)
                c.set_source_rgba(*BODY.light[:3], 0.30)
                c.set_line_width(1.1)
                c.stroke()
        for m in (-1, 1):                                    # the two dark spots on the chest
            ellipse(c, m * 25, -28, 6.5, 9, m * 0.3)
            c.set_source_rgba(*BODY.line[:3], 0.50)
            c.fill()
    for yy, w, dip in ((-57, 30, 6), (15, 54, 7)):           # the seams: head | chest | belly
        c.move_to(-w, yy - 3)
        c.curve_to(-w * 0.4, yy + dip, w * 0.4, yy + dip, w, yy - 3)
        c.set_source_rgba(*pal.line[:3], 0.65)
        c.set_line_width(2.6)
        c.stroke()
    for j in range(4):                                       # swollen rings on the rim of the belly
        for m in (-1, 1):
            a = 0.10 + 0.34 * j
            px, py = m * math.cos(a) * 72 * k, 48 + math.sin(a) * 60
            c.move_to(px, py)
            c.line_to(px * 0.80, 48 + (py - 48) * 0.80)
            c.set_source_rgba(*pal.line[:3], 0.35)
            c.set_line_width(2.2)
            c.stroke()
    # a smooth, scale-free patch for the face
    g = cairo.RadialGradient(0, -74, 2, 0, -74, 27)
    g.add_color_stop_rgba(0, *pal.light[:3], 0.95)
    g.add_color_stop_rgba(0.7, *pal.light[:3], 0.75)
    g.add_color_stop_rgba(1, *pal.light[:3], 0)
    c.set_source(g)
    c.arc(0, -74, 27, 0, TAU)
    c.fill()
    if tone > 0:
        c.set_operator(cairo.OPERATOR_ATOP)
        c.set_source_rgba(*hexc("#4f86a8")[:3], 0.30 * tone)
        c.paint()
    c.restore()
    for m in (-1, 1):
        st.eye(c, m * 11.5, -76, 6.6, 0.1 if blink or sleepy > 0.95 else 1.0 - 0.5 * sleepy, look)
        st.blush(c, m * 19, -66, 5.5, 0.5)
    st.smile(c, 0, -66, 11, k=happy)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def draw_egg(c, st, x, y, s=1.0, ang=0.0, lid=0.0, dull=0.0, alpha=1.0):
    """(x, y) = the glued foot of the egg; it stands along -y from there, tilted by ang."""
    pal = Palette(mix(EGG.base, hexc("#9fb2b8"), dull), mix(EGG.light, hexc("#c6d3d6"), dull), mix(EGG.dark, hexc("#6f848c"), dull), EGG.line)
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    ellipse(c, 0, -2, 12, 9, 0)                              # the drop of glue
    c.set_source_rgba(*hexc("#e0c489")[:3], 0.95)
    c.fill_preserve()
    c.set_source_rgba(*EGG.line[:3], 0.8)
    c.set_line_width(2)
    c.stroke()
    path = lambda cc: smooth_path(cc, [(-7, -4), (-17, -22), (-18, -44), (-13, -58), (13, -58), (18, -44), (17, -22), (7, -4)], closed=True)
    path(c)
    c.set_source_rgba(*pal.base)
    c.fill()
    st.part(c, path, pal, 0, -32, 30, seed=2320)
    ellipse(c, -6, -38, 3.6, 12, 0.1)
    c.set_source_rgba(1, 1, 1, 0.75)
    c.fill()
    c.save()                                                 # the little lid
    c.translate(13, -58)
    c.rotate(1.9 * lid)
    cap = lambda cc: smooth_path(cc, [(-27, 2), (-22, -8), (-13, -11), (-4, -8), (1, 2), (-13, 4)], closed=True)
    cap(c)
    c.set_source_rgba(*pal.light)
    c.fill()
    st.part(c, cap, pal, -13, -3, 14, seed=2321)
    c.restore()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def world(x, y, s, ang, p):
    dx, dy = rot_pt(p[0] * s, p[1] * s, ang)
    return x + dx, y + dy
