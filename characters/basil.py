"""BASIL, the Pacific chorus frog (male). *Pseudacris regilla* (also called the Pacific treefrog).
Fresh leaf-green back, cream belly, a dark brown stripe from the nostril through the eye to the shoulder, round toe
pads. As a tadpole: round, dark bronze-brown, pale below, eyes at the very edge of the head, a see-through tail fin.
Flatworms get in beside his growing back legs and he grows TWO EXTRA back legs (six legs in all). Reference: the photo
of this species with two extra hind legs in Johnson et al. 2002, Ecological Monographs 72:151-168, Fig. 4A.
Cheerful, bouncy, never gives up.

draw(c, st, x, y, s, ...)          side view facing RIGHT, (x, y) = the ground under his belly, about 210 * s long.
                                   leap 0 sitting .. 1 stretched out in the air, extra 0..1 (the two extra legs grow),
                                   tail 0..1 (what is left of the tadpole tail), phase, blink, happy, look, shadow
draw_top(c, st, x, y, s, ang, ...) from above, head up at ang = 0: the view where all the legs can be counted.
                                   kick 0 folded .. 1 stretched (a swimming stroke), extra, phase, blink,
                                   missing = -1 / 1: another frog whose left / right back leg never grew
draw_tadpole(c, st, x, y, s, ...)  side view facing RIGHT, (x, y) = the middle of the body. legs 0 none .. 1 grown,
                                   extra 0..1, green 0..1 (turning into a frog), inside = callback in body coordinates
helpers: BUD (where the back legs grow on the tadpole), to_world(x, y, s, ang, px, py)
TRUE SIZES: a full-grown tadpole is about 4.7 cm long (270 units), the new frog 1.2-1.8 cm, a grown frog up to 5 cm.
In Hazel's world (1 unit = 2 mm) a 3 cm frog is draw() at IN_HAZEL.
"""
import math

from engine.core import Palette, clamp, ellipse, hexc, lerp, mix, rot_pt, smooth_path
from characters.lychee import _tube

NAME = "Basil"
SPECIES = "chorus frog"
GREEN = Palette("#8fc65b", "#d3ec9c", "#4f8a38", "#2f5524")
BRONZE = Palette("#8a6a48", "#c9a676", "#4f3a28", "#33241a")
CREAM = Palette("#fbf0d2", "#fffaf0", "#d9c496", "#8a7448")
EXTRA = Palette("#a9d277", "#def2b4", "#68a048", "#3a6228")     # the extra legs: the same green, a little paler
MASK = hexc("#553826")
IRIS = hexc("#e0a94a")
BUD = (-56, 26)
UNITS_PER_MM = 270 / 47          # draw_tadpole units
IN_HAZEL = 0.073                 # draw() scale in Hazel's body units for a 3 cm frog


def to_world(x, y, s, ang, px, py):
    dx, dy = rot_pt(px * s, py * s, ang)
    return x + dx, y + dy


def _poly(pts):
    def p(cc):
        cc.move_to(*pts[0])
        for q in pts[1:]:
            cc.line_to(*q)
        cc.close_path()
    return p


def _mixpal(a, b, k):
    return Palette(mix(a.base, b.base, k), mix(a.light, b.light, k), mix(a.dark, b.dark, k), mix(a.line, b.line, k))


def _limb(c, st, pts, ws, pal, seed, toes=5, spread=0.9, reach=26, pad=4.0, toe_dir=None, grow=1.0):
    """A bent leg as one shape (no seams at the joints), with slim toes that end in round pads.
    pts = joints from the body outward, ws = half-widths. grow < 1 shortens the whole leg towards the first point."""
    if grow <= 0.02:
        return
    o = pts[0]
    pts = [(lerp(o[0], p[0], grow), lerp(o[1], p[1], grow)) for p in pts]
    ws = [w * (0.35 + 0.65 * grow) for w in ws]
    end, prev = pts[-1], pts[-2]
    d = toe_dir if toe_dir is not None else math.atan2(end[1] - prev[1], end[0] - prev[0])
    g = clamp((grow - 0.35) / 0.65)                     # a bud has no toes yet
    if g > 0:
        for k in range(toes):
            u = (k / (toes - 1) - 0.5) * 2
            a = d + u * spread
            ln = 1.3 * reach * g * (1 - 0.22 * abs(u))
            tip = (end[0] + math.cos(a) * ln, end[1] + math.sin(a) * ln)
            toe = _poly(_tube([end, tip], [2.6 * g, 1.7 * g], n=8))
            st.silhouette(c, [toe, lambda cc, t=tip: ellipse(cc, t[0], t[1], pad * g, pad * g)], pal,
                          (end[0] + tip[0]) / 2, (end[1] + tip[1]) / 2, 22, seed=seed + k)
    shapes = []
    for i in range(len(pts) - 1):
        shapes.append(_poly(_tube([pts[i], pts[i + 1]], [ws[i], ws[i + 1]], n=10)))
        shapes.append(lambda cc, p=pts[i + 1], w=ws[i + 1]: ellipse(cc, p[0], p[1], w, w))
    shapes.append(lambda cc, p=pts[0], w=ws[0]: ellipse(cc, p[0], p[1], w, w))
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    st.silhouette(c, shapes, pal, sum(xs) / len(xs), sum(ys) / len(ys), 46, seed=seed + 9)


def _eye(c, st, x, y, r, blink, look, rim):
    """A golden eye with a wide dark pupil under a green lid."""
    if blink:
        st.eye(c, x, y, r / st.eye_scale, 0.1)
        return
    ellipse(c, x, y, r, r)
    c.set_source_rgba(*IRIS)
    c.fill_preserve()
    c.set_source_rgba(*rim[:3], 0.95)
    c.set_line_width(max(1.6, r * 0.13))
    c.stroke()
    px, py = x + look[0] * r * 0.22, y + look[1] * r * 0.22
    ellipse(c, px, py, r * 0.78, r * 0.72)
    c.set_source_rgba(0.07, 0.04, 0.03, 1)
    c.fill()
    for dx, dy, k in ((-0.28, -0.32, 0.26), (0.28, 0.26, 0.11)):
        ellipse(c, px + dx * r, py + dy * r, r * k, r * k)
        c.set_source_rgba(1, 1, 1, 0.95)
        c.fill()


def _mix_pts(a, b, k):
    return [(lerp(p[0], q[0], k), lerp(p[1], q[1], k)) for p, q in zip(a, b)]


# ---------------------------------------------------------------- the frog, side view
def _frog_body(cc):
    cc.move_to(-94, -34)
    cc.curve_to(-96, -66, -54, -104, -8, -124)
    cc.curve_to(22, -138, 62, -142, 88, -124)
    cc.curve_to(108, -112, 118, -98, 112, -84)
    cc.curve_to(104, -68, 78, -62, 60, -52)
    cc.curve_to(44, -22, 0, -10, -44, -10)
    cc.curve_to(-78, -10, -93, -18, -94, -34)
    cc.close_path()


def draw(c, st, x, y, s, leap=0.0, extra=1.0, tail=0.0, phase=0.0, blink=False, happy=0.5, look=(0.0, 0.0),
         shadow=False, ang=0.0, alpha=1.0):
    k = clamp(leap)
    br = math.sin(phase * 2)
    far = Palette(GREEN.dark, GREEN.base, GREEN.line)
    if shadow:
        st.shadow(c, x, y + 4 * s, 130 * s, 15 * s)
    c.save()
    c.translate(x, y)
    c.rotate(ang - 0.18 * k)
    c.scale(s, s)
    c.push_group()
    if tail > 0.02:                                   # the last of the tadpole tail
        pts = _tube([(-84, -34), (-84 - 60 * tail, -30), (-84 - 120 * tail, -22)], [17, 10 * tail + 3, 2], n=20)
        st.part(c, _poly(pts), _mixpal(GREEN, BRONZE, 0.5), -110, -30, 50, seed=1001)
    # far side: arm, then hind leg
    _limb(c, st, _mix_pts([(52, -56), (70, -30), (84, -6)], [(56, -60), (84, -50), (114, -56)], k), [10, 7, 5.5], far, 1010,
          toes=4, toe_dir=lerp(0.0, -0.2, k), reach=20, spread=0.42)
    _limb(c, st, _mix_pts([(-62, -36), (-4, -40), (-58, -8), (-18, -3)],
                          [(-70, -44), (-126, -56), (-186, -42), (-222, -38)], k), [17, 11, 7, 5], far, 1020,
          toe_dir=lerp(-0.02, math.pi, k), reach=28, spread=0.34)
    if extra > 0:                                     # extra leg on the far side, trailing from the hip
        w = 4 * math.sin(phase * 1.7)
        _limb(c, st, _mix_pts([(-78, -44), (-124, -74 + w), (-158, -44 + w), (-178, -20 + w)],
                              [(-78, -40), (-128, -78 + w), (-172, -86 + w), (-204, -80 + w)], k), [13, 9, 6, 4.5], EXTRA, 1030,
              toe_dir=lerp(2.2, math.pi, k), reach=22, spread=0.6, grow=extra)
    st.part(c, _frog_body, GREEN, 5, -74, 104, seed=1000)
    c.save()
    c.new_path()
    _frog_body(c)
    c.clip()
    smooth_path(c, [(124, -90), (70, -74), (36, -46 + br), (-30, -30 + br), (-100, -18), (-100, 10), (130, 10)], closed=True)
    c.set_source_rgba(*CREAM.base[:3], 0.95)
    c.fill()
    for dx, dy, r in ((-52, -74, 8), (-22, -96, 6.5), (-64, -50, 5.5), (-20, -68, 5), (14, -112, 5)):  # soft spots
        ellipse(c, dx, dy, r * 1.3, r, -0.6)
        c.set_source_rgba(*GREEN.dark[:3], 0.42)
        c.fill()
    smooth_path(c, [(114, -100), (84, -112), (44, -100), (8, -82), (-8, -62), (14, -64), (46, -80), (82, -94), (114, -92)],
                closed=True)
    c.set_source_rgba(*MASK[:3], 0.92)                # nostril, through the eye, to the shoulder
    c.fill()
    c.restore()
    st.outline(c, _frog_body, GREEN, 5, -74, 104, seed=1000)
    # near side
    if extra > 0:                                     # second extra leg, from just under the hip
        w = 4 * math.sin(phase * 1.7 + 1.3)
        _limb(c, st, _mix_pts([(-76, -24), (-112, -38 + w * 0.5), (-142, -14), (-160, -3)],
                              [(-76, -26), (-118, -14 + w), (-160, 2 + w), (-190, 18 + w)], k), [13, 9, 6, 4.5], EXTRA, 1040,
              toe_dir=lerp(math.pi, 2.6, k), reach=22, spread=0.42, grow=extra)
    _limb(c, st, _mix_pts([(-60, -40), (0, -44), (-62, -9), (-10, -3)],
                          [(-66, -36), (-120, -30), (-186, -16), (-226, -8)], k), [25, 12, 8, 5], GREEN, 1050,
          toe_dir=lerp(-0.02, math.pi, k), reach=32, spread=0.34)
    _limb(c, st, _mix_pts([(34, -56), (30, -28), (50, -4)], [(40, -56), (70, -40), (102, -44)], k), [12, 8, 6], GREEN, 1060,
          toes=4, toe_dir=lerp(-0.02, -0.1, k), reach=24, spread=0.42)
    # head: the eye sits on a bump at the top
    ex, ey, r = 62, -120, 19
    st.part(c, lambda cc: ellipse(cc, ex, ey - 1, r + 5, r + 5), GREEN, ex, ey, 26, seed=1070)
    _eye(c, st, ex + 1, ey, r, blink, look, GREEN.line)
    ellipse(c, 107, -106, 2.2, 1.8)
    c.set_source_rgba(*GREEN.line)
    c.fill()
    if st.faces:
        st.blush(c, 62, -82, 10, 0.5)
        c.move_to(112, -86)                           # a long frog mouth, turned up at the corner
        sad = clamp(-happy)                           # happy < 0: the mouth turns down
        c.curve_to(98, lerp(-74 + 3 * happy, -91, sad), 80, lerp(-74 + 3 * happy, -90, sad), 68, lerp(-86 - 3 * happy, -78, sad))
        c.set_source_rgba(*GREEN.line)
        c.set_line_width(3)
        c.set_line_cap(1)
        c.stroke()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


# ---------------------------------------------------------------- the frog, from above
def _top_body(cc):
    cc.move_to(0, -92)
    cc.curve_to(24, -92, 42, -74, 46, -50)
    cc.curve_to(50, -22, 52, 4, 46, 30)
    cc.curve_to(40, 62, 22, 84, 0, 86)
    cc.curve_to(-22, 84, -40, 62, -46, 30)
    cc.curve_to(-52, 4, -50, -22, -46, -50)
    cc.curve_to(-42, -74, -24, -92, 0, -92)
    cc.close_path()


def draw_top(c, st, x, y, s, ang=0.0, kick=0.0, extra=1.0, phase=0.0, blink=False, look=(0.0, 0.0), alpha=1.0,
             missing=0):
    k = clamp(kick)
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    for sd in (-1, 1):
        w = 5 * math.sin(phase * 1.6 + sd)

        def m(pts, sd=sd):
            return [(sd * p[0], p[1]) for p in pts]

        def a(v, sd=sd):                              # a direction on the right-hand side, mirrored for the left
            return v if sd > 0 else math.pi - v
        if extra > 0:                                 # the two extra legs trail out between the normal ones
            _limb(c, st, m(_mix_pts([(14, 70), (40, 112), (22, 152 + w), (34, 184 + w)],
                                    [(12, 72), (28, 120), (24, 168), (30, 204)], k)), [13, 9, 6, 4.5], EXTRA, 1140 + 20 * sd,
                  toe_dir=a(lerp(1.2, 1.5, k)), reach=24, spread=0.75, grow=extra)
        _limb(c, st, m(_mix_pts([(28, 54), (98, 40), (64, 92), (112, 112)],
                                [(30, 56), (74, 108), (84, 162), (104, 202)], k)), [19, 12, 7.5, 5.5], GREEN, 1100 + 20 * sd,
              toe_dir=a(lerp(0.3, 1.2, k)), reach=31, spread=0.7, grow=0.30 if sd == missing else 1.0)
        _limb(c, st, m(_mix_pts([(40, -28), (82, -16), (92, -58)], [(40, -26), (74, 8), (82, 44)], k)), [11, 7.5, 5.5], GREEN,
              1180 + 20 * sd, toes=4, toe_dir=a(lerp(-1.3, 1.4, k)), reach=22, spread=0.85)
    st.part(c, _top_body, GREEN, 0, -4, 92, seed=1090)
    c.save()
    c.new_path()
    _top_body(c)
    c.clip()
    for sd in (-1, 1):                                # the dark stripe shows along the edge of the head
        smooth_path(c, [(sd * 22, -92), (sd * 48, -66), (sd * 52, -10), (sd * 42, -10), (sd * 38, -50), (sd * 18, -82)],
                    closed=True)
        c.set_source_rgba(*MASK[:3], 0.85)
        c.fill()
    for px, py, r in ((-14, -18, 7), (16, 4, 8), (-18, 28, 8), (12, 44, 6.5), (2, -36, 5), (-4, 62, 5)):
        ellipse(c, px, py, r, r * 1.35, 0.3)
        c.set_source_rgba(*GREEN.dark[:3], 0.45)
        c.fill()
    c.restore()
    for sd in (-1, 1):
        ex, ey = sd * 36, -60
        st.part(c, lambda cc: ellipse(cc, ex, ey, 20, 20), GREEN, ex, ey, 20, seed=1096 + sd)
        c.save()                                      # keep the glints upright whichever way he points
        c.translate(ex + sd * 2, ey - 1)
        c.rotate(-ang)
        _eye(c, st, 0, 0, 15, blink, look, GREEN.line)
        c.restore()
        ellipse(c, sd * 7, -84, 1.9, 1.6)
        c.set_source_rgba(*GREEN.line)
        c.fill()
        if st.faces:
            st.blush(c, sd * 17, -64, 6.5, 0.45)
    if st.faces:
        st.smile(c, 0, -72, 17, GREEN.line, 0.9)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


# ---------------------------------------------------------------- the tadpole
def _tad_body(cc):
    cc.move_to(70, 4)
    cc.curve_to(68, -34, 30, -50, -6, -48)
    cc.curve_to(-42, -46, -66, -26, -72, -6)
    cc.curve_to(-74, 18, -52, 38, -18, 44)
    cc.curve_to(26, 50, 70, 40, 70, 4)
    cc.close_path()


def draw_tadpole(c, st, x, y, s, ang=0.0, phase=0.0, legs=0.25, extra=0.0, green=0.0, blink=False, happy=0.5,
                 look=(0.0, 0.0), inside=None, swim=1.0, alpha=1.0):
    pal = _mixpal(BRONZE, GREEN, clamp(green))
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()

    def wave(u):                                      # the tail beats more towards the tip
        return 20 * swim * u * u * math.sin(phase * 3.2 - u * 3.4)
    n = 22
    sp = [(-58 - 142 * i / n, wave(i / n)) for i in range(n + 1)]
    fin_h = [math.sin(math.pi * min(1, 0.22 + 0.78 * i / n)) ** 0.8 if i < n else 0.0 for i in range(n + 1)]
    up = [(px, py - 34 * h - 3) for h, (px, py) in zip(fin_h, sp)]
    dn = [(px, py + 27 * h + 3) for h, (px, py) in zip(fin_h, sp)]

    def fin(cc):
        smooth_path(cc, up + dn[::-1], closed=True)
    st.part(c, fin, Palette(mix(pal.light, (1, 1, 1, 1), 0.25), None, pal.base, pal.line), -130, 0, 60, seed=1200, alpha=0.62)
    core = _tube([sp[0], sp[7], sp[14], sp[n]], [21, 13, 7, 1.5], n=30)
    st.fill_only(c, _poly(core), pal, -120, 0, 60, seed=1201)
    for i in range(2, 13):                            # the V-shaped muscle blocks of the tail
        px, py = sp[i]
        h = lerp(15, 4, i / 14)
        st.line(c, [(px - 4, py - h), (px + 3, py), (px - 4, py + h)], 1.8, pal.dark, 0.5)
    bx, by = BUD

    def leg(dx, dy, p, seed, g, turn=0.0):
        w = 5 * math.sin(phase * 1.8 + seed)
        pts = [rot_pt(px, py, turn) for px, py in ((0, 0), (-26, 22 + w * 0.4), (-56, 12 + w), (-80, 26 + w))]
        pts = [(bx + dx + px, by + dy + py) for px, py in pts]
        _limb(c, st, pts, [12, 8, 5.5, 4], p, seed, reach=20, spread=0.6, pad=3.6, toe_dir=2.7 + turn, grow=g)
    lp = _mixpal(pal, GREEN, 0.35)
    far = Palette(lp.dark, lp.base, lp.line)
    ep_ = _mixpal(EXTRA, lp, 0.45 * (1 - clamp(green)))
    fan = clamp(extra * 1.6)                          # the four legs fan out from one hip, the extra two in the middle
    leg(20, -2, far, 1210, legs, turn=-0.95 * fan)
    st.part(c, _tad_body, pal, 0, 0, 72, seed=1202)
    c.save()
    c.new_path()
    _tad_body(c)
    c.clip()
    smooth_path(c, [(76, 18), (30, 24), (-20, 26), (-76, 14), (-80, 60), (80, 60)], closed=True)
    c.set_source_rgba(*CREAM.base[:3], 0.80)
    c.fill()
    for i in range(16):                               # bronze sheen: tiny flecks
        a = i * 2.4
        rr = 12 + 2.7 * i
        ellipse(c, -14 + math.cos(a) * rr, -16 + math.sin(a) * rr * 0.45, 2.1, 1.6)
        c.set_source_rgba(*hexc("#f0cf8a")[:3], 0.55)
        c.fill()
    c.restore()
    st.outline(c, _tad_body, pal, 0, 0, 72, seed=1202)
    if extra > 0:
        leg(8, 4, ep_, 1230, extra * legs, turn=-0.50)
        leg(0, 2, ep_, 1220, extra * legs, turn=-0.04)
    leg(0, 0, lp, 1240, legs, turn=0.44 * fan)
    if inside:
        inside(c)
    _eye(c, st, 40, -14, 14, blink, look, pal.line)
    if st.faces:
        st.blush(c, 30, 8, 8, 0.5)
        st.smile(c, 54, 8, 15, pal.line, 0.8 + 0.5 * happy)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()
