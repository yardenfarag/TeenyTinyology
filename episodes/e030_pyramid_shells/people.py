"""The people of episode 030: small, calm, nobody in particular (the traveller is Strabo, but this is not a portrait: none survives).

Period notes: Old Kingdom workers (about 2560 BC) wore short wrapped kilts of plain linen, hair cropped short, mostly barefoot; they had
copper chisels, wooden mallets, wooden levers, ropes and sledges (no iron, no wheels, no camels). The traveller (about 25 BC) wears a Greek
tunic with a long cloak over one shoulder, sandals and a walking stick; the local man with him a plain linen tunic.

figure(c, st, x, y, s, ...) - three-quarter view facing right, (x, y) = the ground between the feet, about 400 local units tall.
   dress "kilt" | "tunic" | "cloak"; walk = cycle in turns (move him STEP * s per turn) or None; lean = torso angle (radians, + = forward);
   hand / hand2 = local targets for the near / far hand; held(c) draws what he holds, between the two arms; look, nod, blink, skin, hair
"""
import math

import cairo

from characters.ziggy import _band, _poly, _smooth
from engine.core import TAU, Palette, clamp, ease, ellipse, hexc, lerp

SKINS = [Palette("#a8693f", "#c98d5f", "#7c4726", "#3a2012"), Palette("#8f5732", "#b47a4e", "#683b1f", "#331b0f"), Palette("#b97c4e", "#d8a071", "#8a5530", "#3f2414"),
         Palette("#d3a077", "#ecc6a0", "#a5714b", "#4a2d1a")]
LINEN = Palette("#f3ead6", "#fffaf0", "#cdbd9c", "#5d4c35")
CREAM = Palette("#efe2c6", "#fbf3e0", "#c8b48c", "#5d4c35")
CLOAK = Palette("#6f8fa6", "#9db8c8", "#486577", "#22323d")
HAIRS = {"black": Palette("#2c211c", "#4b3a31", "#1a120e", "#120b08"), "brown": Palette("#5c4230", "#80614a", "#3c2a1d", "#1f140c")}
STEP = 250.0                                    # one full walking turn (two steps) in local units
HIP, SHO, THIGH, SHIN, UPPER, FORE = 206.0, 122.0, 100.0, 98.0, 70.0, 66.0


def _ik(a, b, l1, l2, side):
    """The joint between a and b (knee / elbow); side +1 bends it one way, -1 the other. Returns (joint, end)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy) or 1e-6
    m = clamp(d, abs(l1 - l2) + 1, l1 + l2 - 0.5)
    e = (a[0] + dx / d * m, a[1] + dy / d * m)
    q = (l1 * l1 - l2 * l2 + m * m) / (2 * m)
    h = math.sqrt(max(0.0, l1 * l1 - q * q)) * side
    ux, uy = dx / d, dy / d
    return (a[0] + ux * q - uy * h, a[1] + uy * q + ux * h), e


def _shape(c, st, path, pal, cx, cy, r, seed, w=3.0):
    path(c)
    c.set_source_rgba(*pal.base[:3], 1)
    c.fill()
    st.fill_only(c, path, pal, cx, cy, r, seed)
    path(c)
    c.set_source_rgba(*st.ink[:3], 0.92)
    c.set_line_width(w)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.stroke()


def _limb(c, st, pts, ws, pal, seed, w=3.0):
    sm = _smooth(pts, n=6)
    n = len(ws) - 1

    def width(u):
        i = min(n - 1, int(u * n))
        return lerp(ws[i], ws[i + 1], ease(u * n - i))
    out = _band(sm, width)
    (x0, y0), (x1, y1) = sm[0], sm[1]
    a0 = math.atan2(y1 - y0, x1 - x0)                        # a round end at the shoulder / hip
    out += [(x0 + math.cos(a0 - math.pi / 2 - math.pi * k / 8) * ws[0], y0 + math.sin(a0 - math.pi / 2 - math.pi * k / 8) * ws[0]) for k in range(1, 8)]
    path = _poly(out)
    mid = pts[len(pts) // 2]
    _shape(c, st, path, pal, mid[0], mid[1], 60, seed, w)
    return path


def _foot(c, st, ankle, pitch, pal, seed, sandal):
    c.save()
    c.translate(*ankle)
    c.rotate(pitch)
    path = _poly(_smooth([(-12, -10), (-15, 4), (-12, 13), (10, 14), (38, 14), (42, 7), (28, -1), (12, -12)], closed=True, n=5))
    _shape(c, st, path, pal, 8, 2, 26, seed)
    if sandal:
        c.set_source_rgba(*hexc("#6a4526"))
        c.set_line_width(5)
        c.move_to(-16, 16)
        c.line_to(42, 16)
        c.stroke()
        c.set_line_width(3.4)
        for x0, y0, x1, y1 in ((-13, 0, 12, -11), (12, 13, 25, -2)):
            c.move_to(x0, y0)
            c.line_to(x1, y1)
            c.stroke()
    c.restore()


def _gait(ph):
    """(dx, dy, pitch) of one foot at phase ph: planted and sliding back, then swung forward."""
    ph %= 1.0
    if ph < 0.6:
        u = ph / 0.6
        return STEP * 0.3 * (1 - 2 * u), 0.0, 0.5 * ease(clamp((u - 0.7) / 0.3))
    u = (ph - 0.6) / 0.4
    return STEP * 0.3 * (2 * ease(u) - 1), -20 * math.sin(math.pi * u), lerp(0.5, -0.18, ease(u)) * (1 - clamp((u - 0.85) / 0.15))


def _head(c, st, x, y, ang, skin, hair, blink, look, beard, t, band):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    neck = _poly(_smooth([(-19, 14), (-23, 62), (14, 62), (12, 22)], closed=True, n=5))
    _shape(c, st, neck, skin, -4, 36, 30, 3620)
    back = _poly(_smooth([(-39, -6), (-34, -38), (-4, -52), (24, -44), (36, -20), (20, -8), (-10, 22), (-28, 22)], closed=True, n=6))
    _shape(c, st, back, hair, -6, -16, 44, 3621)
    face = _poly(_smooth([(-14, -24), (14, -36), (33, -20), (37, 0), (42, 8), (35, 15), (31, 30), (14, 41), (-6, 33), (-19, 14)], closed=True, n=6))
    _shape(c, st, face, skin, 8, 2, 40, 3622)
    if beard:
        path = _poly(_smooth([(-19, 12), (-8, 20), (14, 21), (35, 20), (34, 34), (20, 51), (2, 46), (-14, 34)], closed=True, n=6))
        _shape(c, st, path, hair, 8, 32, 26, 3623, 2.4)
    fringe = _poly(_smooth([(-30, 4), (-38, -24), (-18, -50), (16, -51), (36, -32), (34, -23), (14, -31), (-10, -24), (-17, 0), (-22, 12)], closed=True, n=6))
    _shape(c, st, fringe, hair, -4, -26, 40, 3624)
    ellipse(c, -17, 5, 7.5, 11, -0.15)                       # ear
    c.set_source_rgba(*skin.base)
    c.fill_preserve()
    c.set_source_rgba(*st.ink[:3], 0.9)
    c.set_line_width(2.4)
    c.stroke()
    if band:                                                 # a strip of linen round the head
        c.move_to(-37, -17)
        c.curve_to(-14, -30, 14, -38, 37, -27)
        c.set_source_rgba(*LINEN.base)
        c.set_line_width(9)
        c.stroke()
    for ex, k in ((28, 0.82), (8, 1.0)):
        if blink:
            c.move_to(ex - 5, -2)
            c.curve_to(ex - 2, 1, ex + 2, 1, ex + 5, -2)
            c.set_source_rgba(0.12, 0.06, 0.03, 1)
            c.set_line_width(2.6)
            c.stroke()
        else:
            st.eye(c, ex, -3, 5.6 * k, 1.0, look)
        c.move_to(ex - 7, -17)
        c.curve_to(ex - 2, -20.5, ex + 2, -20.5, ex + 6, -17.5)
        c.set_source_rgba(*hair.dark[:3], 0.9)
        c.set_line_width(3)
        c.stroke()
    c.move_to(34, 1)                                         # nose
    c.curve_to(41, 6, 41, 11, 33, 12)
    c.set_source_rgba(*skin.dark[:3], 0.9)
    c.set_line_width(2.6)
    c.stroke()
    st.blush(c, 4, 12, 7, 0.30)
    c.move_to(14, 23)
    c.curve_to(19, 27, 25, 27, 30, 22)
    c.set_source_rgba(*hexc("#5a2718"))
    c.set_line_width(2.8)
    c.stroke()
    c.restore()


def figure(c, st, x, y, s=1.0, dress="kilt", walk=None, lean=0.0, crouch=0.0, hand=None, hand2=None, held=None, front=None, nod=0.0, blink=False, look=(0.2, 0.1),
           skin=0, hair="black", beard=False, band=False, t=0.0, left=False, stance=34.0, shadow=True):
    sk, hr = SKINS[skin], HAIRS[hair]
    c.save()
    c.translate(x, y)
    c.scale(-s if left else s, s)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    if shadow:
        st.shadow(c, 4, 2, 96, 13, 0.30)
    if walk is None:
        feet = [(-stance * 0.5 + 2, -12, 0.0), (stance * 0.5 + 8, -15, 0.0)]          # near, far
        bob = 1.2 * math.sin(t * 1.9)
    else:
        f = [_gait(walk), _gait(walk + 0.5)]
        feet = [(q[0] - 4, -12 + q[1], q[2]) for q in f]
        feet = [(q[0], q[1] - 34 * math.sin(max(0.0, q[2])), q[2]) for q in feet]
        feet[1] = (feet[1][0] + 6, feet[1][1] - 3, feet[1][2])
        bob = 5 * math.cos(2 * TAU * walk)
    hx, hy = 14 * lean - 20 * crouch, -HIP + bob + 62 * crouch
    sx, sy = hx + math.sin(lean) * SHO, hy - math.cos(lean) * SHO
    long_ = dress == "cloak"
    sandal = dress != "kilt"
    swing = 0.0 if walk is None else math.sin(TAU * walk)
    h1 = hand or (sx + 6 - 46 * swing, sy + 122 + 4 * math.sin(t * 1.7))
    h2 = hand2 or (sx + 16 + 46 * swing, sy + 118)

    def arm(h, dx, seed, pal_skin):
        a = (sx + dx, sy + 8)
        e, w = _ik(a, h, UPPER, FORE, 1.0 if h[0] > a[0] + 8 else 0.6)
        _limb(c, st, [a, e, w], (14, 11.5, 8.5), pal_skin, seed)
        ellipse(c, w[0], w[1], 11, 11.5, 0)
        c.set_source_rgba(*pal_skin.base)
        c.fill_preserve()
        c.set_source_rgba(*st.ink[:3], 0.9)
        c.set_line_width(2.8)
        c.stroke()
        return a, e, w

    def leg(i, dx, seed):
        fx, fy, pitch = feet[i]
        k, a = _ik((hx + dx, hy), (fx, fy), THIGH, SHIN, -1.0)
        if not long_:
            _limb(c, st, [(hx + dx, hy), k, a], (21, 15.5, 9.5), sk, seed)
        else:
            _limb(c, st, [((hx + a[0]) / 2, (hy + a[1]) / 2), a], (12, 9), sk, seed)
        _foot(c, st, a, pitch, sk, seed + 1, sandal)
        return k
    arm(h2, 12, 3601, sk)
    if held:
        held(c)
    k2 = leg(1, 9, 3604)
    k1 = leg(0, -7, 3607)

    if dress == "kilt":
        back = _poly(_smooth([(hx - 24, hy + 4), (sx - 33, sy + 40), (sx - 36, sy + 10), (sx - 16, sy - 8), (sx + 14, sy - 8), (sx + 32, sy + 8), (sx + 30, sy + 42), (hx + 24, hy + 4)], closed=True, n=6))
        _shape(c, st, back, sk, (hx + sx) / 2, (hy + sy) / 2, 80, 3610)
        c.move_to(sx + 4, sy + 34)                            # chest and belly, one soft line each
        c.curve_to(sx + 14, sy + 40, sx + 22, sy + 38, sx + 27, sy + 32)
        c.set_source_rgba(*sk.dark[:3], 0.6)
        c.set_line_width(2.4)
        c.stroke()
        l, r = min(k1[0], k2[0]) - 24, max(k1[0], k2[0]) + 25
        hem = max(k1[1], k2[1]) - 8
        kilt = _poly(_smooth([(hx - 25, hy - 16), (hx - 31, hy + 24), (l, hem), ((l + r) / 2, hem + 8), (r, hem - 2), (hx + 32, hy + 22), (hx + 25, hy - 16), (hx, hy - 12)], closed=True, n=6))
        _shape(c, st, kilt, LINEN, hx, hy + 40, 70, 3612)
        c.set_source_rgba(*LINEN.dark[:3], 0.75)
        c.set_line_width(2.4)
        for u in (0.25, 0.5, 0.74):
            c.move_to(lerp(hx - 16, hx + 22, u), hy + 2)
            c.curve_to(lerp(hx - 18, hx + 25, u), hy + 36, lerp(l, r, u) + 4, hem - 34, lerp(l, r, u), hem - 4)
            c.stroke()
        c.move_to(hx - 25, hy - 12)                           # the knotted waist
        c.curve_to(hx - 8, hy - 5, hx + 10, hy - 5, hx + 25, hy - 12)
        c.set_source_rgba(*LINEN.dark)
        c.set_line_width(7)
        c.stroke()
    else:
        low = -34 if long_ else -112
        l, r = min(feet[0][0], feet[1][0]) - 28, max(feet[0][0], feet[1][0]) + 30
        if not long_:
            l, r = min(k1[0], k2[0]) - 30, max(k1[0], k2[0]) + 32
        gown = _poly(_smooth([(sx - 14, sy - 10), (sx - 38, sy + 10), (sx - 35, sy + 54), (hx - 34, hy + 8), (l, low - 6), ((l + r) / 2, low + 3), (r, low - 8), (hx + 35, hy + 6), (sx + 34, sy + 50),
                              (sx + 35, sy + 10), (sx + 14, sy - 10)], closed=True, n=6))
        _shape(c, st, gown, CREAM if long_ else LINEN, hx, hy, 130, 3613)
        c.set_source_rgba(*CREAM.dark[:3], 0.8)
        c.set_line_width(2.5)
        for u in (0.2, 0.42, 0.62, 0.82):
            c.move_to(lerp(hx - 24, hx + 26, u), hy + 4)
            c.curve_to(lerp(hx - 26, hx + 30, u), hy + 50, lerp(l, r, u) + 5, low - 50, lerp(l, r, u), low - 8)
            c.stroke()
        c.move_to(hx - 33, hy - 2)
        c.curve_to(hx - 10, hy + 8, hx + 12, hy + 8, hx + 34, hy - 2)
        c.set_source_rgba(*hexc("#8a6a45"))
        c.set_line_width(5)
        c.stroke()
        if long_:                                             # the cloak: over the far shoulder, round the back, across the front
            cl = _poly(_smooth([(sx + 30, sy + 2), (sx + 8, sy - 13), (sx - 22, sy - 8), (sx - 44, sy + 18), (sx - 42, sy + 70), (hx - 44, hy + 20), (l - 6, low - 40), (l + 16, low - 22),
                                ((l + r) / 2 + 6, low - 34), (r - 2, low - 74), (hx + 41, hy + 4), (hx + 22, hy - 22), (sx + 4, sy + 62), (sx + 2, sy + 30)], closed=True, n=6))
            _shape(c, st, cl, CLOAK, hx - 10, hy, 120, 3614)
            c.save()
            cl(c)
            c.clip()
            c.set_source_rgba(*CLOAK.dark[:3], 0.9)
            c.set_line_width(3)
            for a, b, d in (((sx + 6, sy + 10), (sx - 18, sy + 80), (l + 34, low - 60)), ((sx - 16, sy + 8), (sx - 34, sy + 90), (l + 12, low - 70)), ((hx + 26, hy - 8), (hx + 10, hy + 40), (l + 64, low - 44)),
                            ((hx + 34, hy + 10), (hx + 30, hy + 50), (r - 34, low - 66))):
                c.move_to(*a)
                c.curve_to(*b, *b, *d)
                c.stroke()
            c.restore()
    if front:
        front(c)
    _head(c, st, sx + 8 + 30 * math.sin(lean), sy - 50 * math.cos(lean * 0.5), lean * 0.4 + nod, sk, hr, blink, look, beard, t, band)
    if long_:
        a = (sx - 8, sy + 8)
        e, w = _ik(a, h1, UPPER, FORE, 1.0)
    arm(h1, -8, 3616, sk)
    if long_:
        _limb(c, st, [(sx - 8, sy + 4), (lerp(a[0], e[0], 0.72), lerp(a[1], e[1], 0.72))], (22, 17), CLOAK, 3617)
    elif dress == "tunic":
        a = (sx - 8, sy + 8)
        e, w = _ik(a, h1, UPPER, FORE, 1.0 if h1[0] > a[0] + 8 else 0.6)
        _limb(c, st, [(sx - 8, sy + 4), (lerp(a[0], e[0], 0.55), lerp(a[1], e[1], 0.55))], (21, 17), LINEN, 3618)
    c.restore()


# ---------------------------------------------------------------- tools
WOOD = Palette("#a57c4d", "#c9a272", "#77552f", "#3a2614")
COPPER = Palette("#c87b4a", "#eeb287", "#934f2a", "#4a2512")


def stick(c, st, x0, y0, x1, y1, w0=5.0, w1=4.0, pal=WOOD):
    _limb(c, st, [(x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2), (x1, y1)], (w0, (w0 + w1) / 2, w1), pal, 3630, 2.6)


def mallet(c, st, x, y, ang):
    """A wooden mallet, the hand at (x, y), its head towards ang."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    stick(c, st, -16, 0, 34, 0, 5, 5)
    _shape(c, st, _poly(_smooth([(30, -20), (34, -24), (66, -24), (71, -18), (71, 18), (66, 24), (34, 24), (30, 20)], closed=True, n=4)), WOOD, 50, 0, 30, 3631, 2.8)
    c.restore()


def chisel(c, st, x, y, ang):
    """A copper chisel, the hand at (x, y), the point towards ang."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    _shape(c, st, _poly([(-24, -5.5), (40, -5.5), (52, -7.5), (52, 7.5), (40, 5.5), (-24, 5.5)]), COPPER, 10, 0, 30, 3632, 2.6)
    c.restore()
