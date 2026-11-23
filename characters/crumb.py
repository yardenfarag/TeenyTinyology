"""CRUMB — the house mouse (*Mus musculus*, female). Soft grey-brown back, cream belly, big round pink-lined ears,
shiny black bead eyes, pink nose, whiskers, pink hands and feet, a long thin tail. Brave, nosy, a bit too relaxed
(the parasite in her brain has taken her fear away).

draw(c, st, x, y, s, ...) — side view facing right (we see her right side), (x, y) = ground under her belly.
pose: phase (walk cycle; with walking=True the legs step and the body bobs), sniff (0..1 nose twitch amount; the
      whiskers and nose twitch with phase), lift (head angle, rad: + = nose up, - = nose down to the ground),
      ear (ear twitch -1..1), tail (sway phase), blink, happy (0..1 smile), look (pupil offset, -1..1 each),
      brain (callable(c) in HEAD-local coords: the x-ray view; a see-through window opens over the head, the brain
      is drawn at BRAIN and the callback draws on it — e.g. Cashew's cysts), xray (0..1 window strength), alpha
to_world(x, y, s, lx, ly, lift) — world point of a head-local point (e.g. BRAIN, NOSE) for a given lift
Anatomy kept in every style: ears big and round, set at the back of the head; eyes on the side of the head;
tail about as long as head + body, nearly hairless (faint rings in the real style); hind feet long, front feet small.
Real style: no smile or blush, smaller eyes, fur texture strokes, tail rings.
"""
import math

import cairo

from engine.core import TAU, Palette, ellipse, hexc, lerp, rot_pt, smooth_path

NAME = "Crumb"
SPECIES = "house mouse"
FUR = Palette("#a8968a", "#d2c4b8", "#7e6c62", "#4a3c36")
FUR_FAR = Palette("#8e7d73", "#b9aba0", "#6c5c53", "#42352f")
BELLY = Palette("#efe5d8", "#fffaf2", "#d6c8b6", "#8a7a68")
PINK = Palette("#f0aeb0", "#fcd8d8", "#d68a8e", "#8e5258")
EAR_IN = hexc("#f6bcc0")
NOSE_C = hexc("#e8838e")
FACE = hexc("#4a2a26")
WHISKER = hexc("#5a4a44")

NECK = (62, -78)          # head pivot (the head turns about it with `lift`)
NOSE = (168, -70)         # head-local nose tip
EYE = (120, -94)
BRAIN = (80, -94)         # head-local middle of the brain, behind the eye (where Cashew's cysts sit)
BRAIN_R = (30, 21)        # brain half-width / half-height


def _hp(px, py, lift):
    """Head-local point -> body-local (rotated about the neck)."""
    dx, dy = rot_pt(px - NECK[0], py - NECK[1], -lift)
    return NECK[0] + dx, NECK[1] + dy


def to_world(x, y, s, lx, ly, lift=0.0):
    bx, by = _hp(lx, ly, lift)
    return x + bx * s, y + by * s


def _head_xf(c, lift):
    c.translate(*NECK)
    c.rotate(-lift)
    c.translate(-NECK[0], -NECK[1])


def _head_path(cc, lift):
    cc.save()
    _head_xf(cc, lift)
    smooth_path(cc, [(46, -104), (84, -126), (122, -118), (150, -96), (170, -76), (166, -62),
                     (146, -54), (110, -48), (70, -46), (44, -62)], closed=True)
    cc.restore()


def _body_path(cc, bob):
    smooth_path(cc, [(-118, -40), (-112, -80 + bob), (-74, -112 + bob), (-14, -120 + bob), (40, -110 + bob),
                     (74, -84), (82, -50), (60, -26), (0, -18), (-60, -18), (-104, -24)], closed=True)


def _tail_pts(tail, n=26):
    pts = []
    for i in range(n + 1):
        u = i / n
        sw = 0.22 * math.sin(tail * 1.4 - u * 3.0) * u
        x = -112 - u * 190
        y = -36 + 34 * math.sin(u * 2.6) - 30 * u * u + sw * 120
        pts.append((x, y))
    return pts


def _leg(c, st, pal, hip, foot, w, toe_len, real):
    kx, ky = lerp(hip[0], foot[0], 0.5) - 4, lerp(hip[1], foot[1], 0.5)
    st.limb(c, [hip, (kx, ky), (foot[0], foot[1] - 4)], w, pal)
    st.ellipse(c, foot[0] + toe_len * 0.45, foot[1] - 3, toe_len, 5.5, 0.0, PINK, seed=703)


def draw(c, st, x, y, s, phase=0.0, walking=False, sniff=0.5, lift=0.0, ear=0.0, tail=0.0, blink=False,
         happy=0.0, look=(0.0, 0.0), brain=None, xray=1.0, alpha=1.0):
    real = st.realistic
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    st.shadow(c, -10, 2, 130, 12, 0.22)
    step = math.sin(phase * 2) if walking else 0.0
    bob = 3.0 * abs(math.sin(phase * 2)) if walking else 1.2 * math.sin(phase * 0.8)
    tw = sniff * math.sin(phase * 9.0)        # nose / whisker twitch

    # tail (behind everything), tapering
    tp = _tail_pts(tail)
    for i in range(len(tp) - 1):
        w = lerp(9.0, 2.2, i / (len(tp) - 1))
        st.limb(c, [tp[i], tp[i + 1]], w, PINK)
    if real:
        for i in range(2, len(tp) - 1):
            st.line(c, [(tp[i][0], tp[i][1] - 3), (tp[i][0], tp[i][1] + 3)], 0.8, PINK.line, 0.35)

    # far legs
    _leg(c, st, FUR_FAR, (40, -40), (54 - 10 * step, 0), 9, 9, real)
    _leg(c, st, FUR_FAR, (-70, -40), (-66 + 12 * step, 0), 11, 16, real)
    # far ear
    ex, ey = _hp(78, -122, lift)
    st.ellipse(c, ex - 8, ey - 6, 26, 30, -0.3 - lift, FUR_FAR, seed=704)

    # body + head as one silhouette
    st.silhouette(c, [lambda cc: _body_path(cc, bob), lambda cc: _head_path(cc, lift)], FUR, 0, -80, 140, seed=700)
    c.save()                                  # cream belly and chin, inside the silhouette
    c.new_path()
    _body_path(c, bob)
    _head_path(c, lift)
    c.set_fill_rule(cairo.FILL_RULE_WINDING)
    c.clip()
    c.new_path()
    st.fill_only(c, lambda cc: ellipse(cc, -10, -18, 104, 34, 0.0), BELLY, -10, -18, 90, seed=701)
    c.save()
    _head_xf(c, lift)
    st.fill_only(c, lambda cc: ellipse(cc, 122, -50, 46, 14, -0.15), BELLY, 122, -50, 40, seed=702)
    c.restore()
    if real:                                  # fur strokes
        for k in range(46):
            px = -110 + k * 4.6
            py = -110 + 22 * math.sin(k * 0.7) + (k % 5) * 14
            st.line(c, [(px, py), (px - 7, py + 4)], 1.0, FUR.line, 0.25)
    else:
        ellipse(c, -20, -104 + bob, 60, 10, -0.08)   # soft light along the back
        c.set_source_rgba(1, 1, 1, 0.16)
        c.fill()
    c.restore()

    # near legs: hind foot long, front foot small
    st.fill_only(c, lambda cc: ellipse(cc, -60, -52, 40, 36, 0.2), FUR, -60, -52, 40, seed=705)   # haunch
    c.new_path()
    ink = st.ink if st.name == "illustrated" else FUR.line
    st.line(c, [(-60 + 38 * math.cos(a), -52 + 38 * math.sin(a)) for a in [-1.9 + k * 0.17 for k in range(11)]],
            2.2, ink, 0.45)
    _leg(c, st, FUR, (-58, -36), (-52 - 12 * step, 0), 12, 18, real)
    _leg(c, st, FUR, (52, -44), (62 + 10 * step, 0), 10, 9, real)

    # head details (in head-local coords)
    c.save()
    _head_xf(c, lift)
    xr = xray if brain is not None else 0.0
    tw_e = 0.12 * ear                                           # near ear (fades back in an x-ray)
    st.part(c, lambda cc: ellipse(cc, 96, -132, 30, 34, -0.25 + tw_e), FUR, 96, -132, 32, seed=707,
            alpha=1 - 0.55 * xr)
    ellipse(c, 98, -128, 20, 24, -0.25 + tw_e)
    c.set_source_rgba(*EAR_IN[:3], 0.9 * (1 - 0.55 * xr))
    c.fill()
    if brain is not None and xray > 0:
        c.save()
        _head_path(c, 0.0)
        ellipse(c, 96, -132, 30, 34, -0.25 + tw_e)
        c.set_fill_rule(cairo.FILL_RULE_WINDING)
        c.clip()
        c.new_path()
        ellipse(c, BRAIN[0] - 2, BRAIN[1] - 2, 42, 34, -0.1)        # the see-through window
        c.set_source_rgba(*hexc("#fff4ec")[:3], 0.82 * xray)
        c.fill()
        c.push_group()
        st.part(c, lambda cc: ellipse(cc, BRAIN[0], BRAIN[1], BRAIN_R[0], BRAIN_R[1], -0.12),
                Palette("#f1c4c4", "#fde6e4", "#d99a9e", "#9a5a62"), BRAIN[0], BRAIN[1], BRAIN_R[0], seed=706)
        for k in range(4):                                          # brain folds
            a = -0.9 + k * 0.55
            st.line(c, [(BRAIN[0] - 18 + k * 11, BRAIN[1] - 10), (BRAIN[0] - 14 + k * 11 + 6 * math.sin(a),
                                                                   BRAIN[1] + 4)], 1.6, hexc("#b9737a"), 0.6)
        brain(c)
        c.pop_group_to_source()
        c.paint_with_alpha(xray)
        c.restore()
    # eye
    st.eye(c, EYE[0], EYE[1], 9.5, 0.1 if blink else 1.0, look)
    # nose, whiskers, mouth
    nx, ny = NOSE[0] + 1.2 * tw, NOSE[1] - 0.8 * abs(tw)
    for k, (a, ln) in enumerate(((-0.32, 44), (-0.05, 50), (0.22, 44))):
        a += 0.05 * tw
        wx, wy = nx - 12, ny + 4
        st.line(c, [(wx, wy), (wx + math.cos(a) * ln * 0.55, wy + math.sin(a) * ln * 0.55 - 2),
                    (wx + math.cos(a) * ln, wy + math.sin(a) * ln)], 1.4, WHISKER, 0.7)
    st.ellipse(c, nx, ny, 7.5, 6.0, 0.0, Palette(NOSE_C), seed=708)
    st.blush(c, 132, -68, 9, 0.45)
    st.smile(c, 156, -58, 11, FACE, 1 + happy)
    c.restore()

    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()
