"""LYCHEE, the flamingo (male). A greater flamingo (*Phoenicopterus roseus*): pinkish-white feathers, rose-red wing
coverts, black flight feathers, very long pink legs and neck, a bent pink bill with a black tip, pale yellow eyes.
Elegant, a little dreamy, eats with his head upside down.

draw(c, st, x, y, s, **pose): side view facing RIGHT, (x, y) = the ground between his feet; about 640 * s tall.
pose: feed (0 head up .. 1 head down in the water, upside down, bill pointing back at his feet), phase (slow sway),
      step (None standing, or a walk phase), tuck (0..1 one leg folded up), mouth (0..1 bill open), pink (0 pale .. 1),
      blink, happy, look, belly (callback drawn inside the x-rayed belly), belly_alpha, alpha
close-up: draw_head(c, st, x, y, K, ...) = head, bill and neck K times larger with normal line weights;
          head_point(x, y, K, ang, p), GAPE (where food goes in), `between` callback
helpers: bill_tip(x, y, s, feed, phase), head_world(...), to_world(x, y, s, px, py); GUT = the gut's path in body
         coordinates (a worm can lie along it); draw_gut(c, st) draws it
"""
import math

import cairo

from engine.core import Palette, clamp, ellipse, hexc, lerp, mix, smooth_path

NAME = "Lychee"
SPECIES = "flamingo"
PALE = Palette("#f3e6e0", "#fffaf6", "#c9aca4", "#8a6660")
PINK = Palette("#ffc3c8", "#ffeceb", "#e58a94", "#964a55")
COVERT = Palette("#f2606f", "#ff9c9f", "#a93746", "#6e1f2c")
LEG = Palette("#ec7f92", "#ffb3bd", "#b34b60", "#7d2f42")
BILL = Palette("#f4a3ab", "#ffd0d2", "#c76b78", "#7d3a46")
BLACK = hexc("#2b2226")
IRIS = hexc("#f2dc7a")

BODY = (0, -338)
NECK_UP = [(66, -350), (128, -338), (156, -398), (122, -462), (104, -532), (128, -594), (176, -604)]
NECK_DOWN = [(66, -350), (134, -352), (190, -300), (212, -216), (204, -130), (182, -76), (156, -58)]
NECK_W = [30, 23, 18, 16, 15, 14.5, 15]
HEAD_UP, HEAD_DOWN = 0.12, math.pi - 0.10    # the head's angle; it rolls forward and over, so feeding is upside down
BILL_TIP = (66, 33)
GUT = [(74, -352), (58, -376), (44, -340), (36, -304), (24, -340), (16, -380), (4, -340), (-4, -298), (-16, -340),
       (-24, -380), (-36, -340), (-44, -302), (-56, -336), (-66, -362), (-78, -334)]

TILLY_SIZE = 0.05    # tilly.draw size for a grown worm in his belly; true length is about 30 units of the GUT path


def _pal(pink):
    return Palette(mix(PALE.base, PINK.base, pink), mix(PALE.light, PINK.light, pink), mix(PALE.dark, PINK.dark, pink),
                   mix(PALE.line, PINK.line, pink))


def _neck(feed, phase):
    out = []
    for i, (a, b) in enumerate(zip(NECK_UP, NECK_DOWN)):
        u = i / (len(NECK_UP) - 1)
        swing = math.sin(math.pi * feed) * 150 * u             # reach forward on the way down, not through the chest
        sway = 4 * math.sin(phase * 1.1) * u * u
        out.append((lerp(a[0], b[0], feed) + swing + sway, lerp(a[1], b[1], feed) + 2 * math.sin(phase * 1.7) * u))
    return out


def _head_frame(feed, phase):
    (hx, hy), ang = _neck(feed, phase)[-1], lerp(HEAD_UP, HEAD_DOWN, feed)
    return hx + 12 * math.cos(ang), hy + 12 * math.sin(ang), ang


def to_world(x, y, s, px, py):
    return x + px * s, y + py * s


def head_world(x, y, s, feed=0.0, phase=0.0, p=(0, 0)):
    hx, hy, a = _head_frame(feed, phase)
    return to_world(x, y, s, hx + p[0] * math.cos(a) - p[1] * math.sin(a), hy + p[0] * math.sin(a) + p[1] * math.cos(a))


def bill_tip(x, y, s, feed=0.0, phase=0.0):
    return head_world(x, y, s, feed, phase, BILL_TIP)


def _tube(pts, ws, n=64):
    """A closed outline around a smooth spine whose half-width follows ws."""
    m = len(pts) - 1
    spine = []
    for k in range(n + 1):
        v = k / n * m
        i = min(int(v), m - 1)
        f = v - i
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(m, i + 2)]

        def cr(a, b, d, e, f=f):
            return 0.5 * (2 * b + (d - a) * f + (2 * a - 5 * b + 4 * d - e) * f * f + (3 * b - a - 3 * d + e) * f ** 3)
        spine.append((cr(p0[0], p1[0], p2[0], p3[0]), cr(p0[1], p1[1], p2[1], p3[1]), lerp(ws[i], ws[i + 1], f)))
    left, right = [], []
    for k, (x, y, w) in enumerate(spine):
        a, b = spine[max(0, k - 1)], spine[min(n, k + 1)]
        ln = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        nx, ny = -(b[1] - a[1]) / ln, (b[0] - a[0]) / ln
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    return left + right[::-1]


def _leg(c, st, hip, step, tuck, near):
    """Thigh, the backward-bending ankle half-way down, the long shank and a webbed foot."""
    pal = LEG if near else Palette(LEG.dark, LEG.base, LEG.line)
    fx, lift = hip[0] + 4, 0.0
    if step is not None:
        p = step + (0 if near else math.pi)
        fx += 46 * math.cos(p)
        lift = max(0.0, math.sin(p)) * 46
    foot = (lerp(fx, hip[0] + 34, tuck), lerp(-4 - lift, -218, tuck))
    knee = (lerp((hip[0] + fx) / 2 - 5 - lift * 0.5, hip[0] - 74, tuck), lerp(-150 - lift * 0.55, -196, tuck))
    for a, b, w0, w1 in ((hip, knee, 8.5, 5.5), (knee, foot, 5.5, 4.6)):
        pts = _tube([a, b], [w0, w1], n=12)

        def shank(cc, pts=pts):
            cc.move_to(*pts[0])
            for q in pts[1:]:
                cc.line_to(*q)
            cc.close_path()
        st.part(c, shank, pal, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 34, seed=900 + near)
    st.ellipse(c, knee[0], knee[1], 8, 10, 0.0, pal, seed=904 + near)
    droop = 0.9 * tuck + 0.5 * min(1.0, lift / 46)
    c.save()
    c.translate(*foot)
    c.rotate(droop)

    def web(cc):
        cc.move_to(-7, -5)
        cc.curve_to(10, -8, 30, -2, 43, 5)
        cc.curve_to(34, 8, 26, 5, 20, 8)
        cc.curve_to(10, 5, 2, 7, -9, 5)
        cc.close_path()
    st.part(c, web, pal, 14, 1, 26, seed=906 + near)
    c.restore()


def _scaled(path, K):
    """The same path K times larger, built without scaling the pen (a scaled context would thicken the ink)."""
    def p(cc):
        cc.save()
        cc.scale(K, K)
        path(cc)
        cc.restore()
    return p


def _lower(cc):               # the deep lower bill with its famous bend
    cc.move_to(16, 4)
    cc.curve_to(34, 6, 48, 10, 56, 20)
    cc.curve_to(62, 27, 65, 31, 66, 36)
    cc.curve_to(52, 40, 40, 30, 32, 22)
    cc.curve_to(26, 18, 20, 18, 12, 16)
    cc.close_path()


def _upper(cc):               # the slimmer upper bill lies on it like a lid
    cc.move_to(13, -11)
    cc.curve_to(34, -11, 54, -4, 64, 14)
    cc.curve_to(68, 22, 69, 28, 67, 36)
    cc.curve_to(60, 28, 56, 22, 48, 16)
    cc.curve_to(38, 10, 26, 7, 14, 7)
    cc.close_path()


def _head_at(c, st, hx, hy, ang, pal, mouth, blink, look, K=1.0, between=None):
    """Bill, eye and blush for a head centred at (hx, hy) and turned by ang. K draws them K times larger with the
    same line weights (close-ups). between(c) is called in the caller's coordinates after the lower bill and
    before the upper one: food going into the gape is painted there (hole, then food, then the lip in front)."""
    def enter():
        c.save()
        c.translate(hx, hy)
        c.rotate(ang)

    def bill(path, rot, seed):
        P = _scaled(path, K)
        c.save()
        c.translate(16 * K, 4 * K)
        c.rotate(rot)
        c.translate(-16 * K, -4 * K)
        st.fill_only(c, P, BILL, 42 * K, 10 * K, 30 * K, seed=seed)
        c.save()
        c.new_path()
        P(c)
        c.clip()
        g = cairo.LinearGradient(46 * K, 6 * K, 56 * K, 14 * K)     # black tip, from the bend onward
        g.add_color_stop_rgba(0, *BLACK[:3], 0)
        g.add_color_stop_rgba(1, *BLACK[:3], 1)
        c.set_source(g)
        c.paint()
        c.restore()
        st.outline(c, P, BILL, 42 * K, 10 * K, min(44 * K, 110), seed=seed)
        c.restore()

    enter()
    bill(_lower, 0.30 * mouth, 920)
    c.restore()
    if between:
        between(c)
    enter()
    if K >= 3 and mouth > 0.05:                     # the comb-like plates along the edge, seen when the bill opens
        c.save()
        c.translate(16 * K, 4 * K)
        c.rotate(-0.16 * mouth)
        c.translate(-16 * K, -4 * K)
        for i in range(18):
            u = i / 17
            px, py = lerp(20, 58, u) * K, (7 + 14 * u * u) * K
            st.line(c, [(px, py), (px - 0.6 * K, py + 5.5 * K * mouth)], 2.0, BILL.line, 0.6)
        c.restore()
    bill(_upper, -0.16 * mouth, 921)
    st.line(c, [(24 * K, -3 * K), (30 * K, -2 * K)], 2.2 * min(K, 2.5), BILL.line, 0.7)   # nostril slit
    ex, ey = 3 * K, -5 * K
    if st.faces:
        st.blush(c, -2 * K, 10 * K, 7 * K, 0.45)
    if blink:
        st.eye(c, ex, ey, 8.5 * K / st.eye_scale * 0.9, 0.1)
    else:
        ellipse(c, ex, ey, 9 * K, 9.4 * K)
        c.set_source_rgba(*IRIS)
        c.fill_preserve()
        c.set_source_rgba(*pal.line)
        c.set_line_width(2 * min(K, 2.5))
        c.stroke()
        ellipse(c, ex + (1 + look[0] * 2) * K, ey + look[1] * 2 * K, 5.4 * K, 6 * K)
        c.set_source_rgba(0.08, 0.05, 0.05, 1)
        c.fill()
        ca, sa = math.cos(-ang), math.sin(-ang)     # the glint stays on the sky side when he is upside down
        gx, gy = -1.8 * ca + 2.6 * sa, -1.8 * sa - 2.6 * ca
        ellipse(c, ex + (1 + gx) * K, ey + gy * K, 1.9 * K, 1.9 * K)
        c.set_source_rgba(1, 1, 1, 0.95)
        c.fill()
    c.restore()


GAPE = (52, 17)               # head-local point between the two halves of the bill, where food goes in


def head_point(x, y, K, ang, p):
    """World position of the head-local point p for draw_head(c, st, x, y, K, ang)."""
    return x + (p[0] * math.cos(ang) - p[1] * math.sin(ang)) * K, y + (p[0] * math.sin(ang) + p[1] * math.cos(ang)) * K


def draw_head(c, st, x, y, K, ang=HEAD_DOWN, phase=0.0, mouth=0.0, pink=1.0, blink=False, look=(0.0, 0.0),
              between=None, alpha=1.0):
    """Close-up of the head while he eats: (x, y) = the head's centre, K = pixels per body unit (1 unit = 2 mm),
    ang = HEAD_DOWN is upside down with the bill pointing back at his feet. The neck runs up out of the picture.
    Line weights stay normal at any K. between(c): see _head_at."""
    pal = _pal(clamp(pink))
    hx, hy, ha = _head_frame(1.0, phase)
    d = ang - ha
    ca, sa = math.cos(d), math.sin(d)
    spine = [(x + ((px - hx) * ca - (py - hy) * sa) * K, y + ((px - hx) * sa + (py - hy) * ca) * K)
             for px, py in _neck(1.0, phase)[2:]]
    npts = _tube(spine, [w * K for w in NECK_W[2:]])

    def neck(cc):
        cc.move_to(*npts[0])
        for q in npts[1:]:
            cc.line_to(*q)
        cc.close_path()

    def head(cc):
        ellipse(cc, x, y, 25 * K, 20 * K, ang)

    c.push_group()
    st.silhouette(c, [neck, head], pal, x, y - 30 * K, 40 * K, seed=910)
    _head_at(c, st, x, y, ang, pal, mouth, blink, look, K, between)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)


def draw_gut(c, st, alpha=1.0):
    """The gut inside the x-rayed belly: a soft folded tube."""
    for w, col in ((17, "#b9606c"), (14, "#f3b3ac"), (7, "#fbd3c8")):
        smooth_path(c, GUT)
        c.set_source_rgba(*hexc(col)[:3], alpha)
        c.set_line_width(w)
        c.set_line_cap(1)
        c.set_line_join(1)
        c.stroke()


def draw(c, st, x, y, s, feed=0.0, phase=0.0, step=None, tuck=0.0, mouth=0.0, pink=1.0, blink=False, happy=0.4,
         look=(0.0, 0.0), belly=None, belly_alpha=1.0, alpha=1.0):
    pal = _pal(clamp(pink))
    cov = Palette(*(mix(a, b, 0.25 + 0.75 * clamp(pink)) for a, b in
                    ((PALE.base, COVERT.base), (PALE.light, COVERT.light), (PALE.dark, COVERT.dark), (PALE.line, COVERT.line))))
    bx, by = BODY
    br = 1 + 0.012 * math.sin(phase * 2)
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.push_group()
    _leg(c, st, (22, -290), step, 0.0, False)
    _leg(c, st, (-8, -288), step, tuck, True)

    def tail(cc):
        cc.move_to(-78, -368)
        cc.curve_to(-112, -362, -138, -344, -150, -322)
        cc.curve_to(-126, -318, -96, -316, -74, -318)
        cc.close_path()

    def trunk(cc):
        cc.move_to(96, -352)
        cc.curve_to(88, -392 * br, 34, -404 * br, -14, -396 * br)
        cc.curve_to(-66, -388, -104, -362, -112, -334)
        cc.curve_to(-96, -300, -44, -278, 6, -278 / br)
        cc.curve_to(58, -278 / br, 102, -306, 96, -352)
        cc.close_path()

    npts = _tube(_neck(feed, phase), NECK_W)

    def neck(cc):
        cc.move_to(*npts[0])
        for q in npts[1:]:
            cc.line_to(*q)
        cc.close_path()

    hx, hy, ha = _head_frame(feed, phase)

    def head(cc):
        ellipse(cc, hx, hy, 25, 20, ha)

    st.silhouette(c, [tail, trunk, neck, head], pal, 20, -400, 190, seed=910)
    # the folded wing: black flight feathers peeping out under rose-red coverts

    def quills(cc):
        cc.move_to(-40, -326)
        cc.curve_to(-84, -332, -126, -326, -158, -306)
        cc.curve_to(-126, -300, -78, -298, -36, -306)
        cc.close_path()

    def wing(cc):
        cc.move_to(56, -360)
        cc.curve_to(30, -392, -36, -388, -72, -366)
        cc.curve_to(-100, -350, -122, -332, -136, -314)
        cc.curve_to(-96, -304, -34, -296, 8, -306)
        cc.curve_to(44, -316, 62, -338, 56, -360)
        cc.close_path()

    st.part(c, quills, Palette(BLACK, hexc("#5a4a50")), -96, -314, 50, seed=930)
    st.part(c, wing, pal, -30, -344, 80, seed=931)
    c.save()
    c.new_path()
    wing(c)
    c.clip()
    for row, (n, ry, ln) in enumerate(((7, -316, 34), (6, -336, 32), (5, -356, 28))):   # overlapping covert feathers
        for k in range(n):
            fx = -104 + row * 14 + k * 23

            def feather(cc, fx=fx, ry=ry, ln=ln):
                ellipse(cc, fx, ry + (k - n / 2) * -1.5, ln * 0.62, 11.5, -0.30)
            st.fill_only(c, feather, cov if row < 2 else pal, fx, ry, 20, seed=940 + row * 10 + k, alpha=0.9)
            st.outline(c, feather, cov, fx, ry, 22, seed=940 + row * 10 + k, alpha=0.4)
    c.restore()
    if belly and belly_alpha > 0:
        c.save()
        c.new_path()
        trunk(c)
        c.clip()
        c.push_group()
        ellipse(c, -2, -339, 92, 55)
        c.clip()
        c.set_source_rgba(*hexc("#fbe9df")[:3], 0.96)
        c.paint()
        draw_gut(c, st)
        belly(c)
        c.reset_clip()
        ellipse(c, -2, -339, 92, 55)
        c.set_source_rgba(1, 1, 1, 0.85)
        c.set_line_width(5)
        c.stroke()
        c.pop_group_to_source()
        c.paint_with_alpha(belly_alpha)
        c.restore()
    shown = belly_alpha if belly else 0.0           # (not across the x-ray window)
    for k in range(4):                              # soft feather ticks on the breast
        st.line(c, [(70 - k * 9, -318 + k * 9), (62 - k * 9, -311 + k * 9)], 2, pal.dark, 0.45 * (1 - shown))
    _head_at(c, st, hx, hy, ha, pal, mouth, blink, look)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()
