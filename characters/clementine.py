"""CLEMENTINE: an eastern chimpanzee (Pan troglodytes schweinfurthii, female). Calm, practical, knows what she is doing.

Must-haves: rounded head in coarse black hair; bare grey-brown face, darker round the eyes; a narrow brow ridge; small amber-brown
eyes set close under it; a small flat nose; a long upper lip and a wide thin mouth on a muzzle that sticks out; big round ears
standing out low on the sides; a few white hairs on the chin. Never a human smile, never eyebrows of hair.

draw_front(c, st, x, y, s, ...)    face to camera
draw_profile(c, st, x, y, s, ...)  true profile facing right: ONE eye
  eyes 0 shut .. 1 open · look (x, y) · tired 0..1 heavy lids · mouth 0 closed .. 1 lips parted · (profile only) leaf_out 0 swallowed .. 1 whole leaf at the lips · fold 0 flat .. 1 pleated ·
  hand (x, y) pinch point in head units (leaf_tip gives it) or None
(x, y) is the middle of the head, which is about 230 units tall at s = 1.

draw(c, st, x, y, s, pose="sit"|"walk", ...)   the whole chimp, side view facing right; (x, y) = the ground under her rump / middle.
  10 units = 1 cm of real chimp: arms longer than legs, no tail, no visible neck, knuckles on the ground when she walks.
  walk = phase 0..1 of the stride (STRIDE units per cycle) · unwell 0..1 head sinks, lids heavy, a hand on her belly
  feed = True: her near hand holds the leaf at her lips (leaf_out, fold, mouth as in draw_profile)
  off = (dx, dy) hand and leaf still on their way to the lips · plain = a smooth food leaf · item(c) = food held at the pinch point ·
  chew = phase in radians: lips closed, the jaw grinds, a full cheek
  grip = (x, y) pinch point in head units when there is no leaf · reach = (x, y) body point for the near hand's pinch · breathe -1..1 · head_dip lowers and tips the head
to_world(x, y, s, p) body point -> picture · HEAD / GUT body points
"""
import math

import cairo

from engine.core import Palette, clamp, ease, ellipse, hexc, lerp, mix, rng, shade, smooth_path

HAIR = Palette("#1f1b1b", "#474042", "#0f0c0c", "#080606")
SKIN = Palette("#a48573", "#c4a794", "#7a5d50", "#3a2820")
MUZZLE = Palette("#b89a86", "#d3b9a6", "#8a6b5c", "#3a2820")
EAR = Palette("#a07c6b", "#bd9b89", "#74564a", "#3a2820")
LEAF = Palette("#7f9f4e", "#a9c272", "#55753a", "#2f4522")
INK = hexc("#2a1a10")
IRIS = hexc("#8f5a26")


def _stroke(c, pts, w, col, a=1.0):
    smooth_path(c, pts)
    c.set_source_rgba(col[0], col[1], col[2], a)
    c.set_line_width(w)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.stroke()


def _soft(c, x, y, rx, ry, col, a, rot=0.0):
    """A soft-edged wash (cairo gradient), for shade with no outline."""
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(rx, ry)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
    g.add_color_stop_rgba(0, col[0], col[1], col[2], a)
    g.add_color_stop_rgba(0.55, col[0], col[1], col[2], a * 0.6)
    g.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
    c.arc(0, 0, 1, 0, math.tau)
    c.set_source(g)
    c.fill()
    c.restore()


def _hairs(c, pts, seed, away, n=11, ln=8, col=None, w=2.0):
    """Short coarse hairs along a line of points, growing away from the point `away`."""
    r = rng(seed)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        for _ in range(n):
            u = r.random()
            x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            d = math.atan2(y - away[1], x - away[0]) + r.uniform(-0.35, 0.35)
            L = ln * r.uniform(0.6, 1.2)
            q = col or shade(HAIR.base, r.uniform(-0.3, 0.16))
            c.move_to(x - math.cos(d) * L * 0.5, y - math.sin(d) * L * 0.5)
            c.line_to(x + math.cos(d + 0.2) * L, y + math.sin(d + 0.2) * L + 2)
            c.set_source_rgba(q[0], q[1], q[2], 0.9)
            c.set_line_width(w * r.uniform(0.6, 1.1))
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke()


def _coat(c, clip, seed, box, away, n):
    """Hair strokes over the inside of a shape, so the black reads as fur."""
    r = rng(seed)
    c.save()
    clip(c)
    c.clip()
    c.set_source_rgba(*HAIR.dark[:3], 0.42)                  # the style lightens the top: bring it back to black
    c.paint()
    for _ in range(n):
        x, y = r.uniform(box[0], box[2]), r.uniform(box[1], box[3])
        d = math.atan2(y - away[1], x - away[0]) + r.uniform(-0.25, 0.25)
        L = r.uniform(12, 24)
        q = shade(HAIR.base, r.uniform(-0.3, 0.34))
        c.move_to(x, y)
        c.line_to(x + math.cos(d) * L, y + math.sin(d) * L)
        c.set_source_rgba(q[0], q[1], q[2], 0.55)
        c.set_line_width(r.uniform(1.2, 2.4))
        c.stroke()
    c.restore()


def _eye(c, x, y, r, eyes, look, tired, squash=1.0):
    """Small brown eye: dark rims, the white hardly shows, a heavy upper lid."""
    op = clamp(eyes) * (1 - 0.42 * tired)
    w, h = r * 1.35 * squash, r * 1.0
    if op < 0.12:
        _stroke(c, [(x - w, y), (x, y + h * 0.45), (x + w, y)], 3.4, INK)
        return

    def almond(cc):
        cc.move_to(x - w, y + 1)
        cc.curve_to(x - w * 0.5, y - h * 1.25 * op, x + w * 0.5, y - h * 1.25 * op, x + w, y + 1)
        cc.curve_to(x + w * 0.5, y + h * 1.05, x - w * 0.5, y + h * 1.05, x - w, y + 1)
        cc.close_path()
    c.save()
    almond(c)
    c.set_source_rgba(*hexc("#5b4236"))
    c.fill_preserve()
    c.clip()
    ex, ey = x + look[0] * r * 0.35, y + look[1] * r * 0.25
    ellipse(c, ex, ey, r * 0.92 * squash, r * 0.95)
    g = cairo.RadialGradient(ex, ey + r * 0.4, 1, ex, ey, r)
    g.add_color_stop_rgba(0, *shade(IRIS, 0.35))
    g.add_color_stop_rgba(1, *shade(IRIS, -0.25))
    c.set_source(g)
    c.fill()
    ellipse(c, ex, ey, r * 0.46 * squash, r * 0.5)
    c.set_source_rgba(0.05, 0.03, 0.02, 1)
    c.fill()
    c.restore()
    c.arc(ex - r * 0.28, ey - r * 0.30 * op, r * 0.22, 0, math.tau)
    c.set_source_rgba(1, 1, 1, 0.95)
    c.fill()
    almond(c)
    c.set_source_rgba(*INK)
    c.set_line_width(2.6)
    c.stroke()
    top = y - h * (0.93 * op)
    _stroke(c, [(x - w * 1.05, y - 1), (x, top - 1), (x + w * 1.05, y - 1)], 4.0, INK)
    _stroke(c, [(x - w * 0.95, y - h * 0.75), (x, top - h * 0.62), (x + w * 0.95, y - h * 0.75)], 2.0, SKIN.line, 0.55)
    _stroke(c, [(x - w * 0.75, y + h * 1.15), (x, y + h * 1.5), (x + w * 0.75, y + h * 1.15)], 2.0, SKIN.line, 0.45)


LEAF_BACK = Palette("#b9cc8c", "#d3e0b0", "#8ba25f", "#2f4522")
PLAIN = Palette("#8cc152", "#b6dd84", "#5d9434", "#2f4522")
LEAF_L = 190.0            # a flat leaf, in head units
PANELS = 5
LEAF_K = 1.0              # leaf size beside her head


def _bend(fold, i, n=PANELS):
    """How far panel i is folded: the end at the lips folds first, the tip last."""
    return clamp(fold * n - i)


def leaf_shape(fold, n=PANELS):
    """The leaf seen from the side as a zigzag: the corner points (bends) from the mouth end to the tip."""
    pts = [(0.0, 0.0)]
    seg = LEAF_L / n
    for i in range(n):
        a = 0.80 * _bend(fold, i, n) * (1 if i % 2 else -1)
        x, y = pts[-1]
        pts.append((x + seg * math.cos(a), y + seg * math.sin(a)))
    xn, yn = pts[-1]
    return [(x, y - yn * x / xn) for x, y in pts]            # the tip stays level, between her fingers


def leaf(c, st, x, y, s=1.0, rot=0.0, fold=1.0, k=1.0, lips=None, pinch=1.0, plain=False):
    """A rough leaf, its first end at (x, y), pointing right. fold 0 flat .. 1 pleated like an accordion, starting at the lips; the panels show
    the dark top and the pale underside in turn. k = how much is still outside the mouth (the rest has slid in).
    lips = distance from (x, y) to the lips: up to there the leaf is squeezed narrow, then it opens out
    (pinch 0..1 = how firmly). plain = a smooth, bright food leaf without hairs."""
    top = PLAIN if plain else LEAF
    if k <= 0.02:
        return
    pts = leaf_shape(fold)
    dx, dy = 0.42, -0.80                                     # the leaf's width, seen at a slant
    slide = pts[-1][0] * (1 - k)

    def half(u):
        return 33 * math.sin(math.pi * clamp(0.07 + 0.93 * u)) ** 0.75 if u < 0.999 else 0.0

    def at(u):
        q = min(u * PANELS, PANELS - 1e-6)
        i = int(q)
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        return x0 + (x1 - x0) * (q - i), y0 + (y1 - y0) * (q - i)

    def edge(u, sg):
        px, py = at(u)
        w = half(u)
        return squeeze(px + sg * w * dx, py + sg * w * dy)

    def squeeze(px, py):
        if lips is None:
            return px, py
        return px, py * lerp(1.0, lerp(0.30, 1.0, ease((px - slide - lips) / 24)), pinch)
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    if slide > 0:                                            # what has passed the lips is not drawn
        c.rectangle(0, -200, 500, 400)
        c.clip()
        c.translate(-slide, 0)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    for i in range(PANELS - 1, -1, -1):                      # the panel nearest the mouth lies on top
        us = [(i + j / 8) / PANELS for j in range(9)]
        poly = [edge(u, 1) for u in us] + [edge(u, -1) for u in reversed(us)]
        b = _bend(fold, i)
        under = i % 2 == 1 and b > 0.02
        pal = LEAF_BACK if under else top

        def path(cc, poly=poly):
            cc.move_to(*poly[0])
            for q in poly[1:]:
                cc.line_to(*q)
            cc.close_path()
        path(c)
        c.set_source_rgba(*(mix(top.base, pal.base, clamp(b * 2)) if under else pal.base)[:3], 1)
        c.fill()
        c.save()
        path(c)
        c.clip()
        (ax, ay), (bx, by) = squeeze(*at(us[0])), squeeze(*at(us[-1]))
        g = cairo.LinearGradient(ax, ay, bx, by)             # each bend is shaded, so the pleats read
        d = 0.42 * clamp(b * 1.6)
        lo, hi = ((0, d), (1, 0.0)) if i % 2 else ((0, 0.0), (1, d))
        g.add_color_stop_rgba(lo[0], 0.12, 0.2, 0.05, lo[1])
        g.add_color_stop_rgba(hi[0], 0.12, 0.2, 0.05, hi[1])
        c.set_source(g)
        c.paint()
        for j in (2, 5):                                     # side veins
            u = us[j]
            for sg in (-1, 1):
                ex, ey = edge(min(u + 0.05, us[-1]), sg)
                _stroke(c, [squeeze(*at(u)), (ex, ey)], 1.6, LEAF.line, 0.45)
        c.restore()
        _stroke(c, [squeeze(*at(u)) for u in us], 2.6, LEAF.line, 0.75)
        for sg in (-1, 1):
            r = rng(40 + i * 2 + sg)
            for j in range(0 if plain else 9):               # tiny stiff hairs along the edge
                hx, hy = edge(r.uniform(us[0], us[-1]), sg)
                c.move_to(hx, hy)
                c.line_to(hx + 2, hy + sg * dy * 8)
                c.set_source_rgba(*LEAF.line[:3], 0.8)
                c.set_line_width(1.4)
                c.stroke()
        path(c)
        c.set_source_rgba(*INK[:3], 0.9)
        c.set_line_width(2.8)
        if b < 0.02:                                      # a flat leaf has no lines between its panels
            c.new_path()
            for sg in (-1, 1):
                _stroke(c, [edge(u, sg) for u in us], 2.8, INK, 0.9)
            if i == 0:
                _stroke(c, [edge(0, 1), squeeze(*at(0)), edge(0, -1)], 2.8, INK, 0.9)
        else:
            c.stroke()
    c.restore()


def leaf_tip(fold, leaf_out):
    """Where the leaf's free tip is in draw_profile, in head units: the place for her fingers."""
    x = leaf_shape(fold)[-1][0] * leaf_out
    return 84 + LEAF_K * x - 6, 76.0


HAND = Palette("#6b5148", "#8b6f63", "#46332d", "#2a1a10")


def _finger(c, pts, w, tone=0.0):
    """A long bare finger: ink edge, skin, a crease at the joint, a nail-less rounded tip."""
    _stroke(c, pts, w + 5.5, INK)
    _stroke(c, pts, w, shade(HAND.base, tone))
    _stroke(c, [(x - w * 0.12, y - w * 0.24) for x, y in pts], w * 0.22, HAND.light, 0.55)


def _hand_far(c, x, y, rot=0.0, arm_on=True):
    """The part behind the leaf: hairy forearm, back of the hand, three curled fingers. (x, y) = the pinch point."""
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    arm = [(74, 40), (118, 34), (160, 82), (232, 176), (166, 226), (112, 134), (72, 82)]
    path = lambda cc: smooth_path(cc, arm, closed=True)
    if arm_on:                                               # head close-ups; the full body brings its own arm
        path(c)
        c.set_source_rgba(*HAIR.base)
        c.fill()
        _coat(c, path, 33, (70, 30, 235, 228), (60, 20), 150)
        path(c)
        c.set_source_rgba(*INK)
        c.set_line_width(4)
        c.stroke()
        _hairs(c, arm[1:4], 34, (110, 110), ln=9)
        _hairs(c, arm[4:7], 35, (140, 110), ln=9)
    for i in (2, 1, 0):                                      # curled into the palm, one behind the other
        _finger(c, [(86 + i * 3, 46 + i * 15), (46 + i * 5, 40 + i * 15), (52 + i * 6, 58 + i * 13), (72 + i * 4, 60 + i * 13)], 14, -0.08 - 0.05 * i)
    c.restore()


def _hand_near(c, x, y, rot=0.0, arm_on=True):
    """Thumb below and index finger above, with the leaf's tip between them."""
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    _finger(c, [(84, 64), (56, 46), (28, 24), (0, 8)], 15, 0.05)
    back = [(82, 22), (108, 22), (134, 44), (130, 82), (104, 96), (80, 80), (70, 48)]
    path = lambda cc: smooth_path(cc, back, closed=True)
    path(c)
    c.set_source_rgba(*HAND.base)
    c.fill()
    c.save()
    path(c)
    c.clip()
    _soft(c, 96, 38, 34, 26, HAND.light, 0.6)
    _soft(c, 104, 92, 44, 24, HAND.dark, 0.8)
    c.restore()
    _stroke(c, [(76, 66), (70, 48), (82, 22), (108, 22)], 3.4, INK)
    _stroke(c, [(76, 70), (84, 86), (104, 96)], 3.4, INK)
    _hairs(c, [(108, 20), (112, 46), (114, 72), (104, 98)], 36, (170, 90), n=16, ln=13)    # fur runs onto the back of the hand
    _hairs(c, [(122, 24), (126, 50), (126, 76), (116, 102)], 37, (180, 90), n=18, ln=15)
    _hairs(c, [(134, 34), (138, 56), (138, 80), (128, 106)], 38, (190, 90), n=18, ln=15)
    index = [(90, 38), (68, 12), (36, -6), (-3, -8)]
    _finger(c, index, 13, 0.0)
    _stroke(c, [(98, 46), (88, 36), (78, 24)], 11, HAND.base)            # the knuckle runs into the hand
    for x0, y0 in ((66, 11), (34, -6)):                      # creases at the joints
        _stroke(c, [(x0 - 1, y0 - 5), (x0 + 3, y0 + 5)], 2.0, HAND.line, 0.6)
    c.restore()


# ------------------------------------------------------------------ face to camera
def draw_front(c, st, x, y, s=1.0, eyes=1.0, look=(0.0, 0.0), tired=0.0, mouth=0.0, roll=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(roll)
    c.scale(s, s)
    for m in (-1, 1):                                        # ears stand out low on the sides, hair in front of their root
        st.part(c, lambda cc: ellipse(cc, m * 112, 2, 33, 43, m * 0.16), EAR, m * 112, 2, 43, 3)
        _soft(c, m * 108, 6, 21, 29, EAR.dark, 0.85, m * 0.16)
        _stroke(c, [(m * 122, -26), (m * 133, 0), (m * 122, 28)], 2.4, EAR.line, 0.5)
        _stroke(c, [(m * 104, -14), (m * 112, 2), (m * 103, 18)], 2.6, EAR.line, 0.55)
    half = [(0, -118), (50, -110), (86, -76), (100, -26), (97, 24), (86, 66), (62, 98), (30, 116), (0, 121)]
    head = half + [(-a, b) for a, b in half[-2:0:-1]]
    hp = lambda cc: smooth_path(cc, head, closed=True)
    st.part(c, hp, HAIR, 0, 0, 60, 1)
    _coat(c, hp, 21, (-105, -120, 105, 122), (0, 0), 420)
    _hairs(c, head + head[:1], 4, (0, 0))
    # bare face: a heart at the brow, narrow at the cheekbones, full at the muzzle
    fh = [(0, -46), (30, -58), (62, -46), (74, -16), (66, 14), (66, 44), (62, 74), (42, 100), (0, 110)]
    face = fh + [(-a, b) for a, b in fh[-2:0:-1]]
    fp = lambda cc: smooth_path(cc, face, closed=True)
    st.fill_only(c, fp, SKIN, 0, 20, 90, 2)
    c.save()
    fp(c)
    c.clip()
    for m in (-1, 1):
        _soft(c, m * 31, -14, 33, 27, SKIN.dark, 0.95)       # dark, deep eye sockets
        _soft(c, m * 58, 22, 22, 34, SKIN.dark, 0.5)
    _soft(c, 0, -2, 13, 28, SKIN.light, 0.5)
    c.restore()
    # muzzle: one broad, forward-swelling shape
    mh = [(0, 14), (30, 18), (54, 36), (62, 62), (50, 88), (26, 103), (0, 107)]
    muz = mh + [(-a, b) for a, b in mh[-2:0:-1]]
    mp = lambda cc: smooth_path(cc, muz, closed=True)
    st.fill_only(c, mp, MUZZLE, 0, 60, 62, 6)
    c.save()
    mp(c)
    c.clip()
    _soft(c, 0, 48, 42, 20, MUZZLE.light, 0.65)
    _soft(c, 0, 110, 60, 22, MUZZLE.dark, 0.7)
    c.restore()
    for m in (-1, 1):
        _stroke(c, [(m * 26, 17), (m * 50, 32), (m * 60, 56)], 2.4, SKIN.line, 0.45)
    # brow ridge: a narrow bar with a dip in the middle
    bar = [(-68, -32), (-50, -50), (-24, -50), (0, -40), (24, -50), (50, -50), (68, -32), (46, -34), (22, -34), (0, -27), (-22, -34), (-46, -34)]
    st.fill_only(c, lambda cc: smooth_path(cc, bar, closed=True), SKIN, 0, -42, 40, 9)
    _stroke(c, [(-68, -31), (-46, -33), (-22, -33), (0, -26), (22, -33), (46, -33), (68, -31)], 3.0, SKIN.line, 0.75)
    for m in (-1, 1):
        _eye(c, m * 31, -13, 12.5, eyes, look, tired)
    # flat nose: two comma nostrils under a low, wide arch
    _stroke(c, [(-21, 24), (-15, 12), (0, 8), (15, 12), (21, 24)], 2.8, SKIN.line, 0.75)
    for m in (-1, 1):
        ellipse(c, m * 9.5, 23, 6.2, 3.6, m * 0.45)
        c.set_source_rgba(*INK)
        c.fill()
    _stroke(c, [(0, 25), (0, 33)], 2.0, SKIN.line, 0.5)
    for i in range(-3, 4):                                   # fine wrinkles on the long upper lip
        _stroke(c, [(i * 11, 58 - abs(i)), (i * 11.8, 67 - abs(i) * 1.4)], 1.5, SKIN.line, 0.28)
    lip = [(-54, 75), (-32, 74), (0, 75), (32, 74), (54, 75)]
    if mouth > 0.03:
        op = 15 * mouth
        c.new_path()
        smooth_path(c, lip + [(28, 77 + op), (0, 79 + op), (-28, 77 + op)], closed=True)
        c.set_source_rgba(*hexc("#5a2a28"))
        c.fill()
    _stroke(c, lip, 4.0, INK, 0.95)
    _stroke(c, [(-26, 88 + 12 * mouth), (0, 91 + 12 * mouth), (26, 88 + 12 * mouth)], 2.0, SKIN.line, 0.4)
    _hairs(c, [(-26, 101), (0, 106), (26, 101)], 12, (0, 60), n=9, ln=9, col=hexc("#e9e2d8"), w=1.7)
    r = rng(31)
    inner = [(-72, -30), (-60, -50), (-30, -61), (0, -50), (30, -61), (60, -50), (72, -30)]
    _hairs(c, inner, 14, (0, 10), n=6, ln=10)                # hair edge falls away from the brow
    c.restore()


# ------------------------------------------------------------------ true profile, facing right
def draw_profile(c, st, x, y, s=1.0, eyes=1.0, look=(0.0, 0.0), tired=0.0, mouth=0.0, leaf_out=0.0, fold=1.0, hand=None, pitch=0.0, flip=False, attached=None, off=(0.0, 0.0), plain=False, item=None, chew=None):
    c.save()
    c.translate(x, y)
    if flip:
        c.scale(-1, 1)
    c.rotate(pitch)
    c.scale(s, s)
    m = mouth
    upper = [(60, 74), (84, 72), (106, 67 - 2 * m), (124, 62 - 4 * m)]          # edge of the upper lip, corner to front
    under = [(60, 74), (84, 75 + 7 * m), (106, 76 + 13 * m), (128, 74 + 17 * m)]  # edge of the lower lip
    mouth_y = 68 + 7 * m
    jx, jy = (6.5 * math.cos(chew), 6.0 + 6.0 * math.sin(chew)) if chew is not None else (0.0, 0.0)      # the jaw grinds, lips closed
    if hand is not None:
        _hand_far(c, *hand)
    c.push_group()
    # one silhouette: round skull, brow, dished bridge, long lips, small receding chin
    front = [(34, -98), (62, -74), (77, -53), (78, -39), (67, -21), (71, -3), (83, 9), (97, 17), (113, 29), (122, 44), (124, 62 - 4 * m)]
    lower = [(128 + jx, 74 + 17 * m + jy), (120 + jx, 93 + 16 * m + jy), (97 + jx, 107 + 13 * m + jy), (56, 111 + 5 * m + 0.5 * jy)]
    back = [(8, 104), (-38, 98), (-78, 70), (-102, 26), (-104, -24), (-82, -74), (-38, -106), (0, -109)]
    head = front + lower + back
    hp = lambda cc: smooth_path(cc, head, closed=True)
    if attached is None:
        st.part(c, hp, HAIR, -5, 0, 60, 1)
        _coat(c, hp, 22, (-110, -112, 60, 106), (90, 10), 380)
    else:
        attached(c, hp)                                      # the body draws head + neck + trunk as one shape
    skin = [(66, -60), *front[2:], *lower[:3], (62, 94 + 6 * m), (44, 66), (34, 30), (26, -6), (34, -38), (50, -54)]
    sp = lambda cc: smooth_path(cc, skin, closed=True)
    st.fill_only(c, sp, SKIN, 70, 20, 80, 2)
    c.save()
    sp(c)
    c.clip()
    _soft(c, 50, -16, 31, 26, SKIN.dark, 0.95)
    _soft(c, 96, 50, 48, 40, MUZZLE.light, 0.75, 0.3)
    _soft(c, 80, 104, 60, 22, MUZZLE.dark, 0.7)
    c.restore()
    c.save()                                                 # ink the bare front edge again over the skin
    _stroke(c, [(62, -74), *front[2:]], 3.4, INK, 0.95)
    _stroke(c, lower[:3], 3.4, INK, 0.95)
    c.restore()
    if chew is not None:                                     # a full cheek
        _soft(c, 76 + 0.5 * jx, 82 + 0.6 * jy, 22, 17, MUZZLE.light, 0.95)
        _stroke(c, [(60, 66), (54 + 0.4 * jx, 80 + 0.5 * jy), (62, 97 + 0.6 * jy)], 2.6, SKIN.line, 0.6)
    for i in range(4):                                       # wrinkles on the long upper lip
        _stroke(c, [(82 + i * 10, 54 - i), (81 + i * 10, 62 - i)], 1.5, SKIN.line, 0.28)
    # brow ridge: a ledge above the eye
    st.fill_only(c, lambda cc: smooth_path(cc, [(36, -40), (52, -53), (75, -51), (76, -37), (56, -36)], closed=True), SKIN, 58, -45, 24, 9)
    _stroke(c, [(32, -34), (54, -36), (75, -35)], 3.0, SKIN.line, 0.8)
    _eye(c, 52, -16, 12.5, eyes, look, tired, 0.82)
    _stroke(c, [(66, 2), (62, 16), (68, 30)], 2.2, SKIN.line, 0.5)
    ellipse(c, 84, 18, 6.0, 3.4, 0.6)
    c.set_source_rgba(*INK)
    c.fill()
    _stroke(c, [(74, 10), (74, 22), (84, 27)], 2.4, SKIN.line, 0.7)
    if m > 0.03:                                             # a real gap between the lips, open at the front
        gap = lambda cc: (smooth_path(cc, upper), [cc.line_to(*q) for q in ((150, 58 - 4 * m), (150, 74 + 17 * m), *reversed(under))],
                          cc.close_path())
        c.save()
        c.set_operator(cairo.OPERATOR_DEST_OUT)
        c.new_path()
        gap(c)
        c.set_source_rgba(0, 0, 0, 1)
        c.fill()
        c.restore()
        c.save()
        gap(c)
        c.clip()
        c.move_to(50, 40)                                    # inside of the mouth (the far lips curve round), and the tongue
        c.line_to(122, 40)
        c.line_to(upper[-1][0] - 1, upper[-1][1])
        c.curve_to(110, 68, 110, 72 + 14 * m, under[-1][0] - 3, under[-1][1])
        c.line_to(122, 130)
        c.line_to(50, 130)
        c.close_path()
        c.set_source_rgba(*hexc("#4a2220"))
        c.fill()
        ellipse(c, 92, 84 + 15 * m, 26, 11, 0.05)
        c.set_source_rgba(*hexc("#c9777a"))
        c.fill()
        c.restore()
    c.pop_group_to_source()
    c.paint()
    if leaf_out > 0:
        c.save()                                             # seen through the gap, and in front of the lips
        away = math.hypot(*off)
        if away < 45:
            c.new_path()
            if m > 0.03:
                gap(c)
            c.rectangle(122, -60, 400, 300)
            c.clip()
        leaf(c, st, 84 + off[0], mouth_y + off[1], LEAF_K, 0.03, fold, leaf_out, lips=38, pinch=1 - ease(away / 60), plain=plain)
        c.restore()
    _stroke(c, upper, 4.0, INK, 0.95)
    if m > 0.03:
        _stroke(c, under, 4.0, INK, 0.95)
        _stroke(c, [(q[0] - 2, q[1] + 8) for q in under[1:]], 2.2, MUZZLE.light, 0.8)
        _stroke(c, [(q[0] - 2, q[1] - 6) for q in upper[1:]], 2.2, MUZZLE.light, 0.7)
    if hand is not None:
        if item:
            c.save()
            c.translate(hand[0], hand[1])
            item(c)
            c.restore()
        _hand_near(c, *hand)
    _hairs(c, [(74, 104 + 8 * m), (94, 102 + 9 * m), (110, 94 + 10 * m)], 12, (80, 50), n=8, ln=8, col=hexc("#e9e2d8"), w=1.7)
    _hairs(c, [(50, -56), (34, -38), (26, -6), (34, 30), (44, 66), (62, 95)], 15, (110, 10), n=7, ln=11)
    if attached is None:
        _hairs(c, [(52, 104), *back, (34, -98), (60, -76)], 5, (10, 0))
    else:
        _hairs(c, [(-82, -74), (-38, -106), (0, -109), (34, -98), (60, -76)], 5, (10, 0))
    # ear: big, round, level with the eye, over the hair
    st.part(c, lambda cc: ellipse(cc, -18, 0, 31, 40, -0.12), EAR, -18, 0, 40, 3)
    _soft(c, -12, 4, 20, 26, EAR.dark, 0.9)
    _stroke(c, [(-2, -27), (-24, -29), (-37, -6), (-30, 20)], 2.6, EAR.line, 0.55)
    _stroke(c, [(4, -4), (-6, 4), (0, 16)], 3.0, EAR.line, 0.7)
    c.restore()


# ------------------------------------------------------------------ the whole chimp
STRIDE = 419.35         # body units moved per cycle, so planted feet stay put (2 x reach 130 / 0.62)
SIT_HEAD, WALK_HEAD = (190.0, -690.0), (395.0, -590.0)
GUT = (45.0, -215.0)                  # sitting: middle of the belly, for a lens or an x-ray
UPPER, FORE, THIGH, SHIN = 285.0, 268.0, 275.0, 240.0


def to_world(x, y, s, p, flip=False):
    return x + (-p[0] if flip else p[0]) * s, y + p[1] * s


def _ik(a, b, l1, l2, side):
    """Middle joint of a two-bone limb from a to b; side +1 / -1 picks the way it bends."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = min(max(math.hypot(dx, dy), 1.0), (l1 + l2) * 0.985)
    u = math.atan2(dy, dx)
    k = math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1))
    return a[0] + l1 * math.cos(u + side * k), a[1] + l1 * math.sin(u + side * k)


def _tube(pts, ws, n=9):
    """Outline points of a limb: a smooth centre line with a width at every point."""
    mid, wid = [], []
    m = len(pts)
    for i in range(m - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, m - 1)]
        for j in range(n + (i == m - 2)):
            t = j / n
            q = [0.5 * (2 * p1[k] + (p2[k] - p0[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t
                        + (3 * p1[k] - p0[k] - 3 * p2[k] + p3[k]) * t ** 3) for k in (0, 1)]
            mid.append(q)
            wid.append(lerp(ws[i], ws[i + 1], ease(t)))
    a, b = [], []
    for i, (x, y) in enumerate(mid):
        x0, y0 = mid[max(i - 1, 0)]
        x1, y1 = mid[min(i + 1, len(mid) - 1)]
        ln = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / ln, (x1 - x0) / ln
        a.append((x + nx * wid[i] / 2, y + ny * wid[i] / 2))
        b.append((x - nx * wid[i] / 2, y - ny * wid[i] / 2))
    return mid, a, b


def _limb(c, st, pts, ws, seed, far=False, body=None, solid=0.0):
    """A hairy limb: black fur lying along it, a pale rim so it stands off the black body behind it.
    solid 0..1 = the lower half stays whole even where it folds back over the root (a forearm across the belly)."""
    mid, a, b = _tube(pts, ws)
    path = lambda cc: smooth_path(cc, a + b[::-1], closed=True)
    if not far:
        c.push_group()
    st.part(c, path, HAIR, *mid[len(mid) // 2], 60, seed)
    r = rng(seed + 50)
    c.save()
    path(c)
    c.clip()
    c.set_source_rgba(*HAIR.dark[:3], 0.70 if far else 0.42)
    c.paint()
    for _ in range(int(len(mid) * 13)):
        i = r.randrange(len(mid) - 1)
        v = r.random()
        x, y = lerp(a[i][0], b[i][0], v), lerp(a[i][1], b[i][1], v)
        d = math.atan2(mid[i + 1][1] - mid[i][1], mid[i + 1][0] - mid[i][0]) + r.uniform(-0.3, 0.3)
        ln = r.uniform(18, 34)
        c.move_to(x, y)
        c.line_to(x + math.cos(d) * ln, y + math.sin(d) * ln)
        q = shade(HAIR.base, r.uniform(-0.3, 0.05 if far else 0.36))
        c.set_source_rgba(q[0], q[1], q[2], 0.55)
        c.set_line_width(r.uniform(1.6, 3.0))
        c.stroke()
    c.restore()
    if not far:
        for e in (a, b):
            _stroke(c, e[3:-2], 3.0, shade(HAIR.light, 0.12), 0.55)
    for e in (a, b):
        for i in range(2, len(e) - 1):
            ex, ey = e[i + 1][0] - e[i][0], e[i + 1][1] - e[i][1]
            mx, my = mid[i + 1][0] - mid[i][0], mid[i + 1][1] - mid[i][1]
            tight = ex * mx + ey * my < 0.45 * (mx * mx + my * my)   # inside of a tight bend: no room for hair
            for _ in range(5):
                u = r.random()
                x, y = lerp(e[i][0], e[i + 1][0], u), lerp(e[i][1], e[i + 1][1], u)
                along = math.atan2(e[i + 1][1] - e[i][1], e[i + 1][0] - e[i][0])
                out = math.atan2(y - mid[i][1], x - mid[i][0])
                hx = math.cos(along) * 0.9 + math.cos(out) * 0.45
                hy = math.sin(along) * 0.9 + math.sin(out) * 0.45
                ln = r.uniform(9, 19)
                c.move_to(x, y)
                c.line_to(x + hx * ln, y + hy * ln)
                q = shade(HAIR.base, r.uniform(-0.3, 0.1))
                c.set_source_rgba(q[0], q[1], q[2], 0.9)
                c.set_line_width(r.uniform(1.6, 2.6))
                if tight:
                    c.new_path()
                else:
                    c.stroke()
    back = (2 * mid[-1][0] - mid[-3][0], 2 * mid[-1][1] - mid[-3][1])
    cuff = (2 * mid[-4][0] - back[0], 2 * mid[-4][1] - back[1])
    _hairs(c, [a[-1], mid[-1], b[-1]], seed + 90, cuff, n=26, ln=17, w=2.6)  # a ragged cuff at the wrist / ankle
    if not far:
        grp = c.pop_group()
        (x0, y0), (x1, y1) = pts[0], pts[1]
        ln = math.hypot(x1 - x0, y1 - y0) or 1
        ux, uy = (x1 - x0) / ln, (y1 - y0) / ln
        g = cairo.LinearGradient(x0 + ux * 8, y0 + uy * 8, x0 + ux * 150, y0 + uy * 150)
        g.add_color_stop_rgba(0, 0, 0, 0, 0)
        g.add_color_stop_rgba(1, 0, 0, 0, 1)
        c.save()                                             # the root fades only where the body is behind it
        if body:
            c.new_path()
            smooth_path(c, body, closed=True)
            c.clip()
        c.set_source(grp)
        c.mask(g)
        if solid > 0:
            c.push_group()
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.set_line_join(cairo.LINE_JOIN_ROUND)
            for i, q in enumerate(mid[9:]):
                (c.line_to if i else c.move_to)(*q)
            c.line_to(2 * mid[-1][0] - mid[-3][0], 2 * mid[-1][1] - mid[-3][1])
            c.set_source_rgba(0, 0, 0, 1)
            c.set_line_width(max(ws) * 1.05)
            c.stroke()
            keep = c.pop_group()
            c.push_group()
            c.set_source(grp)
            c.mask(keep)
            c.pop_group_to_source()
            c.paint_with_alpha(solid)
        c.restore()
        if body:
            c.save()
            c.new_path()
            c.rectangle(-2000, -2000, 4000, 4000)
            smooth_path(c, body, closed=True)
            c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
            c.clip()
            c.set_source(grp)
            c.paint()
            c.restore()


def _bare(c, pts, tone=0.0, w=4.5):
    path = lambda cc: smooth_path(cc, pts, closed=True)
    path(c)
    c.set_source_rgba(*shade(HAND.base, tone))
    c.fill_preserve()
    c.set_source_rgba(*INK)
    c.set_line_width(w)
    c.stroke()


def _foot(c, x, y, rot=0.0, far=False):
    """A bare chimp foot from the side, ankle at (x, y): long toes, the big toe standing apart like a thumb."""
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    tn = -0.25 if far else 0.0
    for i in (2, 1, 0):
        _finger(c, [(92 + i * 4, 6 - i * 5), (128 + i * 7, 6 - i * 7), (152 + i * 9, 19 - i * 5)], 17, tn - 0.05 * i)
    _bare(c, [(-34, -18), (10, -34), (58, -22), (108, -8), (118, 14), (84, 28), (20, 28), (-34, 27), (-48, 8)], tn)
    _finger(c, [(52, 4), (80, 8), (100, 21)], 18, tn + 0.05)
    c.restore()


def _fist(c, x, y, rot=0.0, far=False):
    """Knuckle-walking hand, wrist at (x, y): the back of the hand comes straight down, the fingers fold under, knuckles on the ground."""
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    tn = -0.25 if far else 0.0
    _finger(c, [(-22, 26), (-34, 48), (-28, 66)], 15, tn - 0.05)                                        # thumb, off the ground
    _bare(c, [(-30, -8), (28, -8), (42, 30), (44, 62), (30, 78), (-12, 76), (-28, 40)], tn)
    for i in range(3):
        _finger(c, [(34 - i * 19, 68), (18 - i * 19, 86), (-6 - i * 17, 83)], 15, tn + 0.04 - 0.05 * i)
    c.restore()


def _rest_hand(c, x, y, rot=0.0, far=False):
    """A relaxed hand, wrist at (x, y), pointing along rot: long fingers hanging a little curled."""
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    tn = -0.25 if far else 0.0
    _finger(c, [(26, 20), (58, 38), (84, 36)], 14, tn - 0.05)
    for i in (3, 2, 1, 0):
        _finger(c, [(70, -20 + i * 13), (118, -20 + i * 14), (150 - i * 5, 2 + i * 12)], 14, tn - 0.04 * i)
    _bare(c, [(-14, -28), (36, -34), (82, -26), (92, 4), (78, 26), (30, 30), (-14, 26)], tn)
    c.restore()


def _step(u, mid, reach, base, lift):
    """Foot / knuckle path: on the ground for 62% of the cycle, sliding back, then lifted forward. Returns x, y and the lift."""
    u %= 1.0
    if u < 0.62:
        return mid + reach * (1 - 2 * u / 0.62), base, 0.0
    k = (u - 0.62) / 0.38
    h = math.sin(math.pi * k)
    return mid - reach + 2 * reach * ease(k), base - lift * h, h


def draw(c, st, x, y, s=1.0, pose="sit", walk=0.0, unwell=0.0, feed=False, reach=None, breathe=0.0, head_dip=0.0, eyes=1.0,
         look=(0.0, 0.0), mouth=0.0, leaf_out=0.0, fold=1.0, off=(0.0, 0.0), plain=False, item=None, grip=None, flip=False, shadow=True, chew=None):
    c.save()
    c.translate(x, y)
    c.scale(-s if flip else s, s)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    sit = pose == "sit"
    if shadow:
        st.shadow(c, 90 if sit else 20, 4, 330 if sit else 480, 34, 0.30)
    br = 5 * breathe
    dip = clamp(head_dip + 0.8 * unwell)
    if sit:
        hx, hy, pitch = SIT_HEAD[0] + 62 * dip, SIT_HEAD[1] + 104 * dip + br * 0.8, 0.46 * dip
        trunk = [(112 + 40 * dip, -640 + 70 * dip), (36 + 24 * dip, -590 + 36 * dip), (-46 + 6 * dip, -500 + 12 * dip), (-112 - br * 0.6, -370), (-138, -215), (-132, -80), (-88, -8), (20, 2), (112, -14),
                 (176 + br, -120), (190 + br, -250), (180 + br, -370), (205 + br, -480), (232 + 30 * dip, -570 + 80 * dip), (240 + 50 * dip, -640 + 100 * dip)]
        sh, shf = (88.0 + 10 * dip, -500.0 + 16 * dip), (128.0, -470.0 + 8 * dip)
        hip, hipf = (-8.0, -108.0), (46.0, -112.0)
        ank, ankf = (258.0, -28.0), (322.0, -34.0)
        knee, kneef = _ik(hip, ank, THIGH, SHIN, -1), _ik(hipf, ankf, THIGH, SHIN, -1)
    else:
        bob = 7 * math.cos(walk * 2 * math.tau)
        hx, hy, pitch = WALK_HEAD[0] + 10 * dip, WALK_HEAD[1] + bob + 60 * dip, 0.05 + 0.25 * dip
        trunk = [(326, -640 + bob + 40 * dip), (214, -628 + bob), (60, -594 + bob), (-90, -558 + bob), (-222, -512 + bob), (-306, -436), (-322, -346), (-262, -286),
                 (-126, -300 - br), (16, -298 - br), (134, -318 - br), (252, -366 + bob), (346, -436 + bob + 20 * dip), (420, -500 + bob + 40 * dip)]
        sh, shf = (212.0, -520.0 + bob), (262.0, -512.0 + bob)
        hip, hipf = (-214.0, -392.0 + bob * 0.5), (-176.0, -396.0 + bob * 0.5)

    def fingers(p, sc=1.0):                                  # head point -> body point
        ca, sa = math.cos(pitch), math.sin(pitch)
        return hx + p[0] * ca - p[1] * sa, hy + p[0] * sa + p[1] * ca

    # ---- far side
    if sit:
        _foot(c, *ankf, far=True)
        _limb(c, st, [hipf, kneef, ankf], [150, 118, 74], 61, far=True)
        wf = (kneef[0] + 40, kneef[1] - 34)
        ef = _ik(shf, wf, UPPER, FORE, 1)
        _rest_hand(c, *wf, 0.75, far=True)
        _limb(c, st, [shf, ef, wf], [120, 96, 62], 62, far=True)
    else:
        xf, yf, lf = _step(walk + 0.5, -150, 130, -30, 62)
        _foot(c, xf, yf, 0.45 * lf, far=True)
        kf = _ik(hipf, (xf, yf), THIGH, SHIN, -1)
        _limb(c, st, [hipf, kf, (xf, yf)], [160, 116, 72], 61, far=True)
        xa, ya, la = _step(walk + 0.10, 270, 130, -92, 58)
        _fist(c, xa, ya, 0.6 * la, far=True)
        ef = _ik(shf, (xa, ya), UPPER, FORE, 1)
        _limb(c, st, [shf, ef, (xa, ya)], [124, 98, 64], 62, far=True)

    # ---- head, neck and trunk: one shape
    def one_shape(cc, hp):
        def head(c2):
            hp(c2)
        cc.save()                                            # we are in head space: step back to body space
        cc.rotate(-pitch)
        cc.translate(-hx, -hy)

        def head_in_body(c2):
            c2.save()
            c2.translate(hx, hy)
            c2.rotate(pitch)
            head(c2)
            c2.restore()
        body = lambda c2: smooth_path(c2, trunk, closed=True)
        mx, my = (30, -330) if sit else (20, -450)
        st.silhouette(cc, [body, head_in_body], HAIR, mx, my, 70, 1)
        cc.push_group()
        for p in (body, head_in_body):
            cc.new_path()
            p(cc)
            cc.set_source_rgba(1, 1, 1, 1)
            cc.fill()
        mask = cc.pop_group()
        cc.push_group()
        cc.set_source_rgba(*HAIR.dark[:3], 0.42)
        cc.paint()
        r = rng(70)
        x0, x1 = min(p[0] for p in trunk), hx + 70
        y0, y1 = hy - 115, max(p[1] for p in trunk)
        spine = trunk[:7]                                    # fur runs down the body from the head
        for _ in range(1500):
            px, py = r.uniform(x0, x1), r.uniform(y0, y1)
            qx, qy = px - hx, py - hy
            if math.hypot(qx, qy) < 118:
                d = math.atan2(py - (hy + 10), px - (hx + 90))
            elif sit:
                d = math.pi * (0.60 if px < 60 else 0.52)
            else:
                d = math.pi * (0.90 - 0.28 * clamp((py + 560) / 260))
            d += r.uniform(-0.28, 0.28)
            ln = r.uniform(18, 38)
            cc.move_to(px, py)
            cc.line_to(px + math.cos(d) * ln, py + math.sin(d) * ln)
            q = shade(HAIR.base, r.uniform(-0.3, 0.34))
            cc.set_source_rgba(q[0], q[1], q[2], 0.55)
            cc.set_line_width(r.uniform(1.6, 3.0))
            cc.stroke()
        cc.pop_group_to_source()
        cc.mask(mask)
        _hairs(cc, spine, 71, (120, -300) if sit else (0, -300), n=26, ln=15, w=2.6)
        tail = trunk[9:13] if sit else trunk[7:12]
        _hairs(cc, tail, 72, (0, -300) if sit else (0, -520), n=22, ln=14, w=2.6)
        cc.restore()

    hand = None
    if feed:
        px, py = grip or leaf_tip(fold, max(leaf_out, 0.42))
        hand = (px + off[0], py + off[1], 0.98, False)
    draw_profile(c, st, hx, hy, 1.0, eyes=eyes, look=look, tired=unwell, mouth=mouth, leaf_out=leaf_out, fold=fold, hand=hand, pitch=pitch,
                 attached=one_shape, off=off, plain=plain, item=item, chew=chew)

    # ---- near side
    if sit:
        _foot(c, *ank)
        _limb(c, st, [hip, knee, ank], [176, 128, 78], 63, body=trunk)
        if feed or reach:
            rot = 0.98 if feed else 0.30
            ox, oy = 118 * math.cos(0.52 + rot), 118 * math.sin(0.52 + rot)          # pinch point -> wrist
            if feed:
                wr = fingers((hand[0] + ox, hand[1] + oy))
            else:
                _hand_far(c, *reach, rot + math.pi, False)
                _hand_near(c, *reach, rot + math.pi, False)
                wr = (reach[0] - ox, reach[1] - oy)
            el = _ik(sh, wr, UPPER, FORE, 1)
            _limb(c, st, [sh, el, wr], [138, 104, 66], 64, body=trunk)
        else:
            a = (knee[0] + 26, knee[1] - 40)                 # forearm over her knee, or her hand on her belly
            b = (84.0, -376.0)
            wr = (lerp(a[0], b[0], unwell), lerp(a[1], b[1], unwell))
            el = _ik(sh, wr, UPPER, FORE, 1)
            el = (lerp(el[0], sh[0] - 128, unwell), lerp(el[1], sh[1] + 178, unwell))
            _rest_hand(c, *wr, lerp(0.75, 0.34, unwell))
            _limb(c, st, [sh, el, wr], [138, 104, 64], 64, body=trunk, solid=ease(clamp(unwell * 2)))
    else:
        xn, yn, ln_ = _step(walk, -190, 130, -30, 62)
        _foot(c, xn, yn, 0.45 * ln_)
        kn = _ik(hip, (xn, yn), THIGH, SHIN, -1)
        _limb(c, st, [hip, kn, (xn, yn)], [186, 128, 76], 63, body=trunk)
        xa, ya, la = _step(walk + 0.60, 225, 130, -92, 58)
        _fist(c, xa, ya, 0.6 * la)
        el = _ik(sh, (xa, ya), UPPER, FORE, 1)
        _limb(c, st, [sh, el, (xa, ya)], [142, 108, 68], 64, body=trunk)
    c.restore()
