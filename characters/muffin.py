"""MUFFIN — the calf (Hereford-type like her mother Clover, a few weeks old). Fluffy chestnut-red coat, white face, white
chest, belly, socks and tail tuft, pink nose, big dark eyes, knobbly long legs, no horns yet, a curl between the ears.
Wobbly, hungry, licks everything.

draw(c, st, x, y, s, ...) — standing, side view facing right, (x, y) = ground under her middle. At Clover's scale she is
      about 0.55 of her mother's height, so use the same s for both.
pose: graze (0 head up .. 1 nose at the grass, front legs spread), reach (0..1 neck low and forward, nose tipped up: drinking from the udder),
      mouth, tongue (0..1), chew (phase), tail (phase), ear (-1..1), step (walk phase or None), blink, happy, look, breathe,
      belly (callable(c), drawn clipped to the trunk: an x-ray), belly_alpha, grown (0 newborn .. 1 bigger rumen: rounder
      belly), gulp (0..1 a swallow travelling down the front of the throat; 0 and 1 = none)
draw_head(c, st, x, y, s, ang, ...) — head alone.  muzzle_world(...) — where her lips are.
RUMEN — centre of the stomach in the x-ray (local).
"""
import math

import cairo

from characters.clover import COAT, FAR, HOOF, IRIS, MUZZLE, WHITE
from engine.core import Palette, ease, ellipse, hexc, lerp, rot_pt, smooth_path

NAME = "Muffin"
SPECIES = "calf"
HEAD_LEN = 92
RUMEN = (6, -170)


def head_pose(graze=0.0, reach=0.0):
    k, r = ease(graze), ease(reach)
    hx, hy, ha = lerp(150, 168, k), lerp(-300, -78, k), lerp(0.50, 1.20, k)
    return lerp(hx, 186, r), lerp(hy, -116, r), lerp(ha, -0.30, r)


def muzzle_world(x, y, s, graze=0.0, reach=0.0):
    hx, hy, ha = head_pose(graze, reach)
    px, py = rot_pt(HEAD_LEN, 10, ha)
    return x + (hx + px) * s, y + (hy + py) * s


def _trunk(cc, breathe=0.0, grown=0.0):
    b = 2.5 * breathe + 12 * grown
    smooth_path(cc, [(-122, -232), (-50, -236), (30, -232), (86, -238), (124, -206), (122, -152), (82, -122 + b), (0, -112 + b),
                     (-76, -118 + b), (-118, -140), (-142, -182), (-140, -214)], closed=True)


def _neck(cc, hx, hy, ha, gulp=0.0):
    ex, ey = rot_pt(-12, 4, ha)
    ex, ey = hx + ex, hy + ey
    sx, sy = 82, -188
    d = math.hypot(ex - sx, ey - sy) or 1
    nx, ny = (ey - sy) / d, -(ex - sx) / d
    throat = [((sx + ex) / 2 - nx * 40, (sy + ey) / 2 - ny * 40)]
    if 0.0 < gulp < 1.0:                                     # the swallow is a bulge of the throat line itself
        throat = []
        for u in (0.16, 0.33, 0.5, 0.67, 0.84):
            w = lerp(36, 54, u) - 5 * math.sin(math.pi * u) + 24 * math.exp(-((u - gulp) / 0.17) ** 2) * math.sin(math.pi * gulp) ** 0.5
            throat.append((lerp(ex, sx, u) - nx * w, lerp(ey, sy, u) - ny * w))
    smooth_path(cc, [(sx + nx * 50, sy + ny * 50), ((sx + ex) / 2 + nx * 38, (sy + ey) / 2 + ny * 38), (ex + nx * 36, ey + ny * 36),
                     (ex - nx * 36, ey - ny * 36), *throat, (sx - nx * 54, sy - ny * 54)],
                closed=True)


def _leg(hip, foot, bend, w):
    hx, hy = hip
    fx, fy = foot
    kx, ky = lerp(hx, fx, 0.5) + bend, lerp(hy, fy, 0.52)
    ax, ay = lerp(hx, fx, 0.85) + bend * 0.1, lerp(hy, fy, 0.84)
    pts = [(hx - w[0], hy), (hx + w[0], hy), (kx + w[1], ky), (ax + w[2], ay), (fx + w[2] + 1, fy - 8), (fx - w[2] - 1, fy - 8),
           (ax - w[2], ay), (kx - w[1], ky)]
    return lambda cc: smooth_path(cc, pts, closed=True)


def _foot(c, st, path, foot, seed):
    fx, fy = foot
    c.save()
    path(c)
    c.clip()
    g = cairo.LinearGradient(0, fy - 62, 0, fy - 50)
    g.add_color_stop_rgba(0, *WHITE.base[:3], 0)
    g.add_color_stop_rgba(1, *WHITE.base[:3], 0.97)
    c.set_source(g)
    c.paint()
    c.restore()

    def hoof(cc):
        cc.move_to(fx - 14, fy - 18)
        cc.line_to(fx + 13, fy - 18)
        cc.line_to(fx + 19, fy)
        cc.line_to(fx - 17, fy)
        cc.close_path()
    st.part(c, hoof, HOOF, fx, fy - 8, 18, seed=seed)


def _skull(cc):
    ellipse(cc, 0, 0, 49, 45)


def _snout(cc):
    smooth_path(cc, [(-8, -36), (34, -30), (72, -25), (94, -14), (98, 10), (86, 30), (52, 38), (12, 42), (-18, 22)], closed=True)


def _ear(cc):
    cc.move_to(0, -9)
    cc.curve_to(22, -28, 62, -22, 76, 2)
    cc.curve_to(56, 24, 22, 22, 0, 10)
    cc.close_path()


def draw_head(c, st, x, y, s=1.0, ang=0.5, mouth=0.0, tongue=0.0, chew=0.0, ear=0.0, blink=False, happy=0.6, look=(0.0, 0.0), alpha=1.0):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    jaw = 0.36 * mouth + 0.20 * max(0.0, math.sin(chew)) ** 2
    slide = 6 * math.sin(chew * 0.5) if chew else 0.0
    c.save()
    c.translate(-30, -24)
    c.rotate(3.5 + 0.3 * ear)
    c.scale(0.86, 0.86)
    st.part(c, _ear, FAR, 36, 0, 40, seed=1951)
    c.restore()
    c.save()
    c.translate(18 + slide, 28)
    c.rotate(jaw)
    if jaw > 0.03:
        c.move_to(0, -2)
        c.line_to(66, -8)
        c.line_to(66, 8)
        c.close_path()
        c.set_source_rgba(*hexc("#8a3a44"))
        c.fill()
    if tongue > 0:
        tl = 16 + 34 * tongue
        pts = [(44, 2), (66, 0), (66 + tl * 0.6, -4 - 8 * tongue), (66 + tl, -18 - 18 * tongue)]
        for col, w in ((MUZZLE.line, 16), (hexc("#ee8a94"), 12)):
            smooth_path(c, pts)
            c.set_source_rgba(*col[:3], 1)
            c.set_line_width(w)
            c.stroke()
    st.part(c, lambda cc: smooth_path(cc, [(-6, -6), (34, -5), (68, -4), (74, 6), (60, 14), (24, 16), (0, 12)], closed=True), WHITE, 34, 4,
            40, seed=1952)
    c.restore()
    for p in (_skull, _snout):
        p(c)
        c.set_source_rgba(*WHITE.base)
        c.fill()
    st.silhouette(c, [_skull, _snout], WHITE, 26, 0, 84, seed=1953)
    c.save()
    _skull(c)
    c.clip()
    ellipse(c, -48, 10, 28, 56, 0.1)
    c.set_source_rgba(*COAT.base[:3], 0.95)
    c.fill()
    c.restore()
    st.part(c, lambda cc: smooth_path(cc, [(70, -23), (92, -15), (99, 10), (88, 28), (70, 33), (62, 6)], closed=True), MUZZLE, 82, 4, 28,
            seed=1954)
    ellipse(c, 86, -5, 6, 3.8, -0.5)
    c.set_source_rgba(*hexc("#5a2c30"))
    c.fill()
    if mouth < 0.2 and st.faces and not chew:
        c.move_to(86, 28)
        c.curve_to(74, 35 + 3 * happy, 60, 35 + 4 * happy, 48, 27 - 4 * happy)
        c.set_source_rgba(*hexc("#8a4a50"))
        c.set_line_width(3)
        c.stroke()
    st.blush(c, 42, 12, 12, 0.42)
    st.eye(c, 16, -9, 13.5, 0.1 if blink else 1.0, look, iris=IRIS if st.realistic else None)
    if st.faces and not blink:
        for k in range(3):
            a = -2.5 + k * 0.38
            st.line(c, [(16 + math.cos(a) * 15, -9 + math.sin(a) * 17), (16 + math.cos(a) * 22, -9 + math.sin(a) * 24)], 2.3,
                    hexc("#2a1a10"), 0.9)
    for k, (dx, h_) in enumerate(((-22, 13), (-13, 17), (-4, 12))):     # the curl on top
        c.move_to(dx - 7, -40)
        c.curve_to(dx - 9, -40 - h_, dx + 6, -44 - h_, dx + 10, -38 - h_ * 0.4)
        for col, w in ((COAT.line, 9), (COAT.light, 5)):
            c.set_source_rgba(*col)
            c.set_line_width(w)
            c.stroke_preserve()
        c.new_path()
    c.save()
    c.translate(-35, -16)
    c.rotate(2.75 + 0.45 * ear)
    _ear(c)
    c.set_source_rgba(*COAT.base)
    c.fill()
    st.part(c, _ear, COAT, 36, 0, 40, seed=1955)
    ellipse(c, 38, 1, 24, 9)
    c.set_source_rgba(*hexc("#f2b8ac")[:3], 0.8)
    c.fill()
    c.restore()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def draw(c, st, x, y, s=1.0, graze=0.0, reach=0.0, mouth=0.0, tongue=0.0, chew=0.0, tail=0.0, ear=0.0, step=None, blink=False,
         happy=0.6, look=(0.0, 0.0), breathe=0.0, belly=None, belly_alpha=0.0, grown=0.0, alpha=1.0, shadow=True, gulp=0.0):
    hx, hy, ha = head_pose(graze, reach)
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    if shadow:
        st.shadow(c, 0, 4, 180, 17, 0.2)

    def foot(x0, ph, amp=30):
        if step is None:
            return (x0, 0.0), 0.0
        a = step + ph
        return (x0 + amp * math.cos(a), -18 * max(0.0, math.sin(a))), 6 * math.cos(a)
    sp = 16 * ease(graze)                                    # front legs splay to reach the ground
    f1, b1 = foot(62 - sp, math.pi)
    f2, b2 = foot(-64, 0.5 * math.pi)
    for hip, f, b, w, sd in (((66, -150), f1, b1, (20, 12, 9), 1960), ((-68, -152), f2, -9 + b2, (26, 13, 9), 1962)):
        p = _leg(hip, f, b, w)
        p(c)
        c.set_source_rgba(*FAR.base)
        c.fill()
        st.part(c, p, FAR, hip[0], -70, 64, seed=sd)
        _foot(c, st, p, f, sd + 1)
    sw = math.sin(tail * 2.2)
    tp = [(-136, -216), (-156, -196), (-160 - 12 * sw, -150), (-158 - 28 * sw, -104)]
    for col, w in ((COAT.line, 12), (COAT.base, 7.5)):
        smooth_path(c, tp)
        c.set_source_rgba(*col[:3], 1)
        c.set_line_width(w)
        c.stroke()
    c.save()
    c.translate(*tp[-1])
    c.rotate(0.14 * sw)
    st.part(c, lambda cc: smooth_path(cc, [(-7, -10), (7, -10), (10, 18), (0, 38), (-10, 18)], closed=True), WHITE, 0, 12, 26, seed=1964)
    c.restore()
    f3, b3 = foot(96 + sp, 0.0)
    f4, b4 = foot(-100, 1.5 * math.pi)
    l3, l4 = _leg((90, -156), f3, b3, (28, 13, 9.5)), _leg((-98, -166), f4, -10 + b4, (36, 15, 9.5))
    paths = [lambda cc: _trunk(cc, breathe, grown), lambda cc: _neck(cc, hx, hy, ha, gulp), l3, l4]
    for p in paths:
        p(c)
        c.set_source_rgba(*COAT.base)
        c.fill()
    st.silhouette(c, paths, COAT, -6, -180, 170, seed=1966)
    c.save()
    _trunk(c, breathe, grown)
    c.clip()
    g = cairo.LinearGradient(0, -138 + 10 * grown, 0, -124 + 10 * grown)      # white belly and chest
    g.add_color_stop_rgba(0, *WHITE.base[:3], 0)
    g.add_color_stop_rgba(1, *WHITE.base[:3], 0.96)
    c.set_source(g)
    c.paint()
    c.restore()
    if belly and belly_alpha > 0:
        c.save()
        _trunk(c, breathe, grown)
        c.clip()
        c.push_group()
        c.set_source_rgba(*hexc("#f6dcd2"))
        c.paint()
        belly(c)
        c.pop_group_to_source()
        c.paint_with_alpha(belly_alpha)
        c.restore()
    _foot(c, st, l3, f3, 1968)
    _foot(c, st, l4, f4, 1969)
    draw_head(c, st, hx, hy, 1.0, ha, mouth, tongue, chew, ear, blink, happy, look)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


# ---------------------------------------------------------------- stomach x-ray (trunk-local coords, e016)
def draw_stomach(c, st, t=0.0, size=0.0, hot="rumen", milk=0.0, glow=0.0):
    """One stomach, four chambers. size 0 = newborn (small rumen, big last chamber) .. 1 = months later (the rumen rules).
    hot: the chamber that matters now ("rumen" | "last"), the others are drawn pale. milk 0..1 fills the last chamber.
    A simple map, not an anatomy plate: sizes follow facts.md row 5, the small middle chamber's exact place is ours."""
    k = ease(size)
    pal, pale = Palette("#d08a72", "#f2bfa4", "#9a5540", "#5a2c20"), Palette("#e6bfae", "#f8e0d4", "#c49684", "#9a6c5c")
    ru = (lerp(-34, -34, k), lerp(-196, -180, k), lerp(36, 92, k), lerp(23, 48, k))
    la = (lerp(0, 40, k), lerp(-150, -138, k), lerp(74, 46, k), lerp(26, 15, k))
    re_ = (lerp(26, 72, k), lerp(-192, -170, k), lerp(16, 24, k), lerp(14, 22, k))
    om = (lerp(56, 84, k), lerp(-168, -142, k), 12, 11)
    gullet = [(150, -226), (104, -214), (re_[0] + 6, re_[1] - 4)]
    groove = [(150, -226), (104, -214), (om[0] + 2, om[1] - 4), (la[0] + la[2] * 0.55, la[1])]
    for way, p in ((gullet, pal if hot == "rumen" else pale), (groove, pal if hot == "last" else pale)):
        st.line(c, way, 12, p.line, 0.9)
        st.line(c, way, 8, p.base)
    for (x, y, rx, ry), name, sd in ((om, "", 1972), (re_, "", 1973), (la, "last", 1974), (ru, "rumen", 1975)):
        p = pal if hot == name else pale
        path = lambda cc, x=x, y=y, rx=rx, ry=ry: ellipse(cc, x, y, rx, ry, -0.06)
        path(c)
        c.set_source_rgba(*p.base)
        c.fill()
        if name == "last" and milk > 0:
            c.save()
            path(c)
            c.clip()
            lv = y + ry - 2 * ry * 0.82 * milk
            c.move_to(x - 120, y + 60)
            for i in range(25):
                c.line_to(x - 120 + i * 10, lv + 2.5 * math.sin(i * 0.8 + t * 4))
            c.line_to(x + 120, y + 60)
            c.close_path()
            c.set_source_rgba(1, 0.99, 0.95, 0.96)
            c.fill()
            c.restore()
        if name == "rumen" and glow > 0:
            c.save()
            path(c)
            c.clip()
            c.set_source_rgba(1, 0.86, 0.4, 0.45 * glow)
            c.paint()
            for i in range(int(14 + 40 * k)):
                a, d = i * 2.4, math.sqrt(((i * 37) % 100) / 100)
                c.arc(x + math.cos(a) * rx * 0.85 * d + 2 * math.sin(t + i), y + math.sin(a) * ry * 0.85 * d + 2 * math.cos(t * 1.3 + i), 3.1, 0, 2 * math.pi)
                c.set_source_rgba(*hexc("#f7e27a")[:3], glow)
                c.fill_preserve()
                c.set_source_rgba(*hexc("#7a5f10")[:3], 0.8 * glow)
                c.set_line_width(1)
                c.stroke()
            c.restore()
        path(c)
        c.set_source_rgba(*p.line)
        c.set_line_width(4)
        c.stroke()
