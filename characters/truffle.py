"""TRUFFLE — the reindeer nose bot fly (Cephenemyia trompe). Born alive as a speck, grows up in a reindeer's throat,
turns into a round furry fly that looks like a bumblebee. Cosy, patient, curious.

draw(c, st, x, y, s, ...) — the grown fly, side view facing right, (x, y) = middle of the thorax.
      fly (0 resting, wings folded flat over the back .. 1 in flight), phase, blink, happy, ang, look, alpha,
      wings (0 crumpled, just out .. 1 ready), squirt (0..1: the tail end tucks forward under her), legs (bool)
draw_larva(c, st, x, y, s, ...) — the young one, head toward +x, (x, y) = middle. grown 0 (a pale slim speck with rows of
      fine spines) .. 1 (plump, cream turning brownish, finger-joint long); ang, bend (-1..1), phase (squirm), blink
draw_pupa(c, st, x, y, s, ang, open_) — the dark hard case it rests in under the ground; open_ 0..1 pops the cap.
LARVA_LEN — length of a grown larva at s = 1. Two dark hooks beside the mouth hold it in place.
"""
import math

import cairo

from engine.core import TAU, Palette, ellipse, hexc, lerp, mix, rng, smooth_path

NAME = "Truffle"
SPECIES = "reindeer nose bot fly"
YOUNG = Palette("#f6ead6", "#fffaf0", "#dcc7a4", "#6b5436")
GROWN = Palette("#ead3a6", "#fbeccb", "#c09a62", "#5c4020")
SPINE = hexc("#8a5c30")
CASE = Palette("#4e3527", "#7b5a45", "#2f1e15", "#1a0f09")
BLACK = Palette("#3b332e", "#6a5e55", "#211b17", "#15100d")
GOLD = Palette("#e3b04a", "#f8d98a", "#a8762a", "#5a3c12")
RUST = Palette("#d5823a", "#f0b070", "#9a5520", "#54300f")
EYE = Palette("#6a3426", "#a5604a", "#3d1a12", "#200c08")
WING = hexc("#e9eef2")
LARVA_LEN = 236


# ---------------------------------------------------------------- young
def _larva_outline(grown, bend, squirm, n=40):
    """Centre line and half widths, tail (u = 0) to head (u = 1)."""
    pts = []
    L = LARVA_LEN
    for i in range(n + 1):
        u = i / n
        x = (u - 0.5) * L
        y = -bend * 46 * (1 - (2 * u - 1) ** 2) + squirm * 7 * math.sin(u * 6.0)
        fat = lerp(24, 47, grown)
        w = fat * (math.sin(math.pi * min(1.0, 0.12 + 0.74 * u)) ** 0.5) * lerp(1.0, 0.94, u ** 2)
        if u < 0.06:
            w *= 0.62 + 0.38 * u / 0.06
        w *= 1 + 0.045 * grown * math.cos(u * TAU * 11)      # the rings bulge
        pts.append((x, y, w))
    return pts


def draw_larva(c, st, x, y, s=1.0, ang=0.0, grown=0.0, bend=0.0, phase=0.0, blink=False, happy=0.6, look=(0.0, 0.0),
               alpha=1.0, flip=False):
    pal = Palette(*(mix(a, b, grown) for a, b in zip((YOUNG.base, YOUNG.light, YOUNG.dark, YOUNG.line),
                                                   (GROWN.base, GROWN.light, GROWN.dark, GROWN.line))))
    pts = _larva_outline(grown, bend, math.sin(phase * 3.0))
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, -s if flip else s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)

    def body(cc):
        cc.move_to(pts[0][0], pts[0][1] - pts[0][2])
        for px, py, w in pts[1:]:
            cc.line_to(px, py - w)
        hx, hy, hw = pts[-1]
        cc.curve_to(hx + hw * 0.9, hy - hw * 0.9, hx + hw * 0.9, hy + hw * 0.9, hx, hy + hw)
        for px, py, w in reversed(pts[:-1]):
            cc.line_to(px, py + w)
        cc.close_path()
    hx, hy, hw = pts[-1]
    for dy in (-0.42, 0.42):                                 # the two mouth hooks
        c.move_to(hx + hw * 0.45, hy + dy * hw)
        c.curve_to(hx + hw * 1.2, hy + dy * hw * 1.3, hx + hw * 1.35, hy + dy * hw * 0.6, hx + hw * 1.05, hy + dy * hw * 0.1)
        c.set_source_rgba(*hexc("#3c2210"))
        c.set_line_width(4.5)
        c.stroke()
    body(c)
    c.set_source_rgba(*pal.base)
    c.fill()
    st.part(c, body, pal, 0, -6, 62, seed=1750)
    c.save()
    body(c)
    c.clip()
    ellipse(c, 0, 34, 130, 26)                               # rounded underside
    c.set_source_rgba(*pal.dark[:3], 0.30)
    c.fill()
    for k in range(1, 11):                                   # rings with rows of short spines
        i = int(k * len(pts) / 11.4)
        px, py, w = pts[i]
        c.move_to(px, py - w)
        c.curve_to(px + 7, py - w * 0.4, px + 7, py + w * 0.4, px, py + w)
        c.set_source_rgba(*pal.line[:3], 0.34)
        c.set_line_width(2.2)
        c.stroke()
        if k < 8:
            m = 7 if grown > 0.4 else 5
            for j in range(m):
                v = (j + 0.5) / m * 2 - 1
                bx = px + 7 + 5 * (1 - v * v)
                st.line(c, [(bx, py + v * w * 0.9), (bx - 6, py + v * w * 0.9 + 1.5)], lerp(1.8, 3.0, grown), SPINE,
                        lerp(0.55, 0.8, grown))
    c.restore()
    if grown > 0.5:                                          # the two breathing plates at the blunt tail
        for dy in (-0.32, 0.32):
            ellipse(c, pts[1][0] + 5, pts[1][1] + dy * pts[1][2], 4.5, 8)
            c.set_source_rgba(*hexc("#5a3218"))
            c.fill()
    i = int(len(pts) * 0.93)                                 # the face reads upright when she is posed head-up
    ex, ey, ew = pts[i]
    r = lerp(6.4, 9.0, grown)
    c.save()
    c.translate(ex, ey)
    c.rotate(math.pi / 2)
    for sx in (-1, 1):
        st.eye(c, sx * ew * 0.47, 0, r, 0.1 if blink else 1.0, look)
        if st.faces:
            st.blush(c, sx * ew * 0.66, r * 1.75, r * 0.75, 0.45)
    if st.faces:
        st.smile(c, 0, r * 1.5, r * 1.5, k=happy)
    c.restore()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


# ---------------------------------------------------------------- the case
def draw_pupa(c, st, x, y, s=1.0, ang=0.0, open_=0.0, alpha=1.0):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()

    def whole(cc):
        smooth_path(cc, [(-84, -30), (-40, -47), (20, -49), (70, -38), (92, -10), (92, 14), (68, 40), (16, 49), (-44, 46),
                         (-84, 30), (-94, 0)], closed=True)
    if open_ > 0.01:                                         # hollow, then the cap lifting off the upper front
        ellipse(c, 62, -4, 24, 36, 0.35)
        c.set_source_rgba(*hexc("#170d08"))
        c.fill()
    c.save()
    if open_ > 0.01:
        c.move_to(-200, -200)
        c.line_to(34, -200)
        c.line_to(48, -20)
        c.line_to(96, 10)
        c.line_to(200, 200)
        c.line_to(-200, 200)
        c.close_path()
        c.clip()
    st.part(c, whole, CASE, 0, -6, 90, seed=1760)
    c.save()
    whole(c)
    c.clip()
    for k in range(9):
        px = -70 + k * 18
        c.move_to(px, -52)
        c.curve_to(px + 9, -20, px + 9, 20, px, 52)
        c.set_source_rgba(*CASE.line[:3], 0.65)
        c.set_line_width(2.6)
        c.stroke()
    ellipse(c, -4, -28, 62, 8, 0.03)
    c.set_source_rgba(1, 0.9, 0.8, 0.20)
    c.fill()
    c.restore()
    c.restore()
    if open_ > 0.01:
        c.save()
        c.translate(44 + 22 * open_, -34 - 26 * open_)
        c.rotate(0.9 * open_)
        st.part(c, lambda cc: smooth_path(cc, [(-12, -12), (22, -8), (46, 16), (44, 30), (18, 16)], closed=True), CASE, 18, 4, 34,
                seed=1761)
        c.restore()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


# ---------------------------------------------------------------- the grown fly
def _fuzz(c, cx, cy, rx, ry, rot, cols, n, ln, seed, sway=0.0, inner=0.55, a=0.9):
    """Dense soft hair over an oval, all combed backwards, a little longer at the edge."""
    r = rng(seed)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    ca, sa = math.cos(rot), math.sin(rot)
    hairs = []
    for i in range(n * 3):
        q = r.uniform(0, TAU)
        d = math.sqrt(r.uniform(inner * inner, 1.0))
        hairs.append((math.cos(q) * rx * d, math.sin(q) * ry * d, d, q, r.random(), r.choice(cols), i))
    hairs.sort(key=lambda h: -h[0])                          # front first, so each tuft lies over the one behind it
    for lx, ly, d, q, u, col, i in hairs:
        ln_ = ln * (0.55 + 0.6 * u)
        ox = math.cos(q) * ln_ * 0.45 * d - ln_ * 0.75
        oy = math.sin(q) * ln_ * 0.75 * d + 1.2 * math.sin(sway + i)
        c.move_to(cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)
        c.line_to(cx + (lx + ox) * ca - (ly + oy) * sa, cy + (lx + ox) * sa + (ly + oy) * ca)
        c.set_source_rgba(*mix(col, cols[0], 0.45)[:3], a)
        c.set_line_width(1.3 + 1.1 * u)
        c.stroke()


def _wing(c, st, fly, phase, side, wings):
    beat = math.sin(phase * 42 + side * 0.5)
    ghosts = 2 if fly > 0.5 else 1
    for g in range(ghosts):
        a = lerp(-0.10 - 0.06 * side, 0.95 + 0.45 * beat + (g - 0.5) * 0.20, fly)
        c.save()
        c.translate(-4, -38)
        c.rotate(a)
        c.scale(lerp(0.35, 1, wings), lerp(0.7, 1, wings))

        def path(cc):
            cc.move_to(4, 0)
            cc.curve_to(-40, -34, -112, -44, -150, -14)
            cc.curve_to(-162, 4, -140, 26, -104, 26)
            cc.curve_to(-60, 26, -20, 16, 4, 0)
            cc.close_path()
        path(c)
        c.set_source_rgba(*WING[:3], (0.62 if ghosts == 1 else (0.42, 0.18)[g]))
        c.fill_preserve()
        c.set_source_rgba(*BLACK.dark[:3], 0.75 if ghosts == 1 else (0.5, 0.12)[g])
        c.set_line_width(2.4)
        c.stroke()
        for pts in ([(0, -1), (-70, -24), (-146, -14)], [(0, 0), (-70, -8), (-150, 0)], [(-20, 4), (-70, 8), (-118, 22)],
                    [(-84, -10), (-92, 8)], [(-108, -20), (-116, 4)]):
            st.line(c, pts, 1.7, BLACK.dark, 0.5 if ghosts == 1 else 0.2)
        c.restore()


def draw(c, st, x, y, s=1.0, fly=1.0, phase=0.0, blink=False, happy=0.7, ang=0.0, look=(0.0, 0.0), alpha=1.0, wings=1.0,
         squirt=0.0, legs=True, mouth=True):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    _wing(c, st, fly, phase, 1, wings)
    if legs:
        for k, (bx, fx, fy) in enumerate(((20, 44, 96), (0, -2, 102), (-18, -56, 96))):
            if fly > 0.5:
                fx, fy = fx * 0.7 - 18, fy * 0.82
            for off, pal, a in ((10, BLACK.light, 0.8), (0, BLACK.base, 1.0)):
                st.line(c, [(bx + off, 30), ((bx + fx) / 2 + off + 6, 54), (fx + off, fy - 8), (fx + off + 12, fy)], 7, pal, a)
    # abdomen: dark at the waist, a pale band, rusty tip
    bend = 0.28 + 0.9 * squirt
    c.save()
    c.translate(-32, 4)
    c.rotate(-bend)
    st.ellipse(c, -42, 4, 60, 43, 0.0, BLACK, seed=1770)
    _fuzz(c, -42, 4, 56, 40, 0, [BLACK.base, BLACK.dark, BLACK.light], 120, 12, 1771, phase, inner=0.3)
    _fuzz(c, -44, 4, 34, 42, 0, [GOLD.light, GOLD.base], 130, 11, 1772, phase, inner=0.35)
    _fuzz(c, -82, 5, 22, 28, 0, [RUST.base, RUST.light, RUST.dark], 150, 15, 1773, phase, inner=0.1)
    c.restore()
    # thorax: golden fur with a black bar across it between the wings
    st.ellipse(c, 0, 0, 50, 45, 0.0, GOLD, seed=1775)
    _fuzz(c, 0, 0, 48, 43, 0, [GOLD.base, GOLD.light, GOLD.dark], 260, 13, 1776, phase, inner=0.2)
    _fuzz(c, -6, -14, 13, 32, 0.08, [BLACK.base, BLACK.dark], 110, 9, 1777, phase, inner=0.0)
    # head: wide, pale furry face, big eyes set apart, no biting mouth
    st.ellipse(c, 58, 4, 27, 31, 0.0, GOLD, seed=1779)
    _fuzz(c, 60, 14, 23, 20, 0, [GOLD.light, hexc("#fff1c8")], 90, 9, 1780, phase, inner=0.1)
    st.ellipse(c, 60, -8, 17, 21, 0.12, EYE, seed=1781)
    if st.faces:
        st.eye(c, 63, -8, 12, 0.1 if blink else 1.0, look)
        st.blush(c, 66, 19, 8, 0.45)
        if mouth:                                            # hide it when the line says she has none
            st.smile(c, 76, 18, 14, hexc("#4a2c10"), happy)
    for dy in (0, 5):                                        # short stubby feelers with a fine bristle
        st.line(c, [(82, -8 + dy), (90, -5 + dy)], 5, BLACK.base)
        st.line(c, [(89, -6 + dy), (99, -14 + dy)], 1.8, BLACK.base)
    _wing(c, st, fly, phase, 0, wings)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()
