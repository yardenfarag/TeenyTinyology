"""SPROUT — the hummingbird (male). A rufous-tailed hummingbird (*Amazilia tzacatl*): glittering emerald head, throat
and breast (tiny scale-like feathers), grey lower breast, whitish vent, a slightly forked chestnut tail with dusky
tips, long narrow dark wings, a small dark eye, a long straight red bill with a black tip. Zippy, always in a hurry,
a bit of a show-off. Carries flower mites (Sprinkle) in the nostrils at the base of the bill.

draw(c, st, x, y, s, **pose) — side view facing RIGHT, (x, y) = middle of the body.
pose: hover (0 perched: wings folded along the back, feet down .. 1 hovering: body upright, wings a blur),
      phase (wing time), ang (whole-bird tilt; + tips the bill down), blink, look ((dx, dy) -1..1), fluff (0..1),
      tail (0..1 fanned), happy (unused: kept for scene code), alpha, plumage (a Palette: another bird)
helpers: bill_tip(x, y, s, ang, hover) and nostril(...) give world points (where mites board and ride);
         FEET_Y: perched feet sit on y + FEET_Y * s.
"""
import math

import cairo

from engine.core import TAU, Palette, ellipse, hexc, lerp, rot_pt

NAME = "Sprout"
SPECIES = "rufous-tailed hummingbird"
GREEN = Palette("#2e8f5c", "#86cf9e", "#175634")
GLINT = hexc("#d4f7c4")
GREY = Palette("#a7a99c", "#d6d7cb", "#6c6e64")
VENT = hexc("#efe9da")
TAIL = Palette("#b35d2c", "#e19763", "#733413")
WING = Palette("#4e4950", "#8c8590", "#2a262c")
BILL = hexc("#d6463a")
BILL_DARK = hexc("#2a2224")
FEET_Y = 50

HEAD = (46, -46)
HEAD_R = 24
BILL_BASE = (66, -50)
BILL_END = (168, -42)
NOSTRIL = (72, -55)
SHOULDER = (8, -20)


def _body_tilt(hover):
    """Hovering hummingbirds hang more upright than perched ones."""
    return lerp(0.0, -0.32, hover)


def _bob(phase, hover):
    return 3 * math.sin(phase * 4) * hover


def _world(x, y, s, ang, hover, p, phase=0.0):
    """Local point p -> world, exactly as draw() places it (including the hover bob for `phase`)."""
    tilt = _body_tilt(hover)
    qx, qy = rot_pt(p[0], p[1], tilt)
    qy += _bob(phase, hover)
    px, py = rot_pt(qx * s, qy * s, ang)
    return x + px, y + py


def bill_tip(x, y, s, ang=0.0, hover=1.0, phase=0.0):
    return _world(x, y, s, ang, hover, BILL_END, phase)


def nostril(x, y, s, ang=0.0, hover=1.0, phase=0.0):
    return _world(x, y, s, ang, hover, NOSTRIL, phase)


def _tail(c, st, fan, hover=0.0):
    c.save()
    c.translate(-48, 22)
    c.rotate(-0.35 - 0.45 * hover)   # the tail carries on the body's line, down-left; hovering, it hangs lower
    n = 5
    for i in range(n):
        k = (i - (n - 1) / 2)
        a = k * (0.06 + 0.1 * fan)
        L = 62 + 6 * abs(k)  # outer feathers a little longer: a shallow fork

        def feather(cc, a=a, L=L):
            cc.save()
            cc.rotate(a)
            cc.move_to(0, -7)
            cc.curve_to(-24, -10, -L + 12, -9, -L, -6)
            cc.curve_to(-L - 3, 0, -L - 3, 2, -L, 7)
            cc.curve_to(-L + 12, 9, -24, 10, 0, 7)
            cc.close_path()
            cc.restore()

        st.part(c, feather, TAIL, -30, 0, 36, seed=520 + i)
        c.save()
        c.rotate(a)
        st.line(c, [(-L + 6, -6), (-L - 1, 0), (-L + 6, 6)], 4, TAIL.dark, 0.5)   # dusky tip
        st.line(c, [(-4, 0), (-L + 8, 0)], 0.9, TAIL.dark, 0.45)                  # shaft
        c.restore()
    c.restore()


def _wing_shape(cc, L=124):
    """Long and narrow, almost straight leading edge, swept pointed tip (a hummingbird's 'hand' wing)."""
    cc.move_to(0, -5)
    cc.curve_to(30, -12, 80, -13, L, -4)
    cc.curve_to(L - 18, 4, 60, 12, 22, 11)
    cc.curve_to(10, 10, 2, 7, 0, 4)
    cc.close_path()


def _primaries(c, st, alpha):
    for k in range(5):  # feather edges along the trailing half
        x0 = 40 + k * 16
        st.line(c, [(x0, 9 - k * 1.2), (x0 + 22, -2 - k * 0.6)], 0.9, WING.light, 0.45 * alpha)


def _wing(c, st, hover, phase, near):
    c.save()
    c.translate(*SHOULDER)
    if hover < 0.5:  # folded along the side; the tips reach the tail
        c.translate(2, -4)
        c.rotate(2.72)
        a = 1.0 if near else 0.7
        st.part(c, _wing_shape, WING, 60, 0, 60, seed=540 + near, alpha=a)
        _primaries(c, st, a)
        c.restore()
        return
    # hovering: a pale blur sweeping through the stroke + the wing itself at its current angle
    beat = math.sin(phase * 22 + (0 if near else 0.7))
    lo, hi = -2.55, -0.85
    c.save()
    c.move_to(0, 0)
    c.arc(0, 0, 122, lo, hi)
    c.close_path()
    g = cairo.RadialGradient(0, 0, 10, 0, 0, 124)
    g.add_color_stop_rgba(0, *WING.light[:3], 0.0)
    g.add_color_stop_rgba(0.6, *WING.light[:3], 0.16 if near else 0.1)
    g.add_color_stop_rgba(1, *WING.light[:3], 0.03)
    c.set_source(g)
    c.fill()
    c.restore()
    c.rotate(lerp(lo + 0.2, hi - 0.2, 0.5 + 0.5 * beat))
    a = 0.8 if near else 0.45
    st.part(c, _wing_shape, WING, 60, 0, 60, seed=542 + near, alpha=a)
    _primaries(c, st, a)
    c.restore()


def draw(c, st, x, y, s, hover=1.0, phase=0.0, ang=0.0, blink=False, happy=0.0, look=(0.0, 0.0), fluff=0.0,
         tail=0.0, alpha=1.0, plumage=None):
    green = plumage or GREEN      # plumage: another hummingbird's greens (e006: "another hummingbird will come by")
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.translate(0, _bob(phase, hover))  # hover bob
    c.rotate(_body_tilt(hover))
    puff = 1 + 0.08 * fluff
    _wing(c, st, hover, phase, near=False)
    _tail(c, st, tail, hover)
    legc = hexc("#3b3236")
    if hover < 0.5:  # tiny feet grip the perch
        for lx in (-4, 8):
            st.line(c, [(lx, 26), (lx + 1, FEET_Y)], 3.4, legc)
            for d in (-7, 0, 7):
                st.line(c, [(lx + 1, FEET_Y), (lx + 1 + d, FEET_Y + 2)], 2.4, legc)
    else:  # tucked up under the belly feathers
        st.line(c, [(-2, 28), (-10, 36)], 3, legc, 0.8)

    def body(cc):
        ellipse(cc, 0, 0, 60 * puff, 31 * puff, -0.5)

    def neck(cc):
        ellipse(cc, 28, -26, 28, 23, -0.75)

    def head(cc):
        ellipse(cc, HEAD[0], HEAD[1], HEAD_R, HEAD_R * 0.95, 0.0)

    st.silhouette(c, [body, neck, head], green, 10, -16, 70, seed=500)
    c.save()  # plumage zones, clipped to the bird
    c.new_path()
    body(c)
    neck(c)
    head(c)
    c.clip()
    ellipse(c, 6, 20, 52, 20, -0.5)       # grey lower breast + belly
    c.set_source_rgba(*GREY.base[:3], 0.95)
    c.fill()
    ellipse(c, -32, 30, 16, 10, -0.5)     # whitish vent
    c.set_source_rgba(*VENT[:3], 0.95)
    c.fill()
    for i in range(22):  # glittering throat + breast: rows of tiny scale feathers
        gx = 34 + (i % 6) * 6.5 - (i // 6) * 7
        gy = -32 + (i // 6) * 7 + (i % 2) * 2
        c.arc(gx, gy, 3.6, 0.3, math.pi - 0.3)
        c.set_source_rgba(*green.light[:3], 0.55)
        c.set_line_width(1.6)
        c.stroke()
        if i % 5 == 2:
            c.arc(gx, gy + 1, 1.1, 0, TAU)
            c.set_source_rgba(*GLINT[:3], 0.9)
            c.fill()
    for i in range(16):  # back + crown: soft scallops
        fx = -38 + (i % 8) * 11 + (i // 8) * 5
        fy = -18 - (i % 8) * 4.5 + (i // 8) * 9
        c.arc(fx, fy, 6, 0.4, math.pi - 0.4)
        c.set_source_rgba(*green.dark[:3], 0.22)
        c.set_line_width(1.1)
        c.stroke()
    c.restore()
    st.shine(c, 40, -62, 10, 4.5, -0.3, 0.25)
    # bill: long, straight, red with a black tip
    bx0, by0 = BILL_BASE
    bx1, by1 = BILL_END

    def bill(cc):
        cc.move_to(bx0 - 4, by0 - 6.5)
        cc.curve_to(bx0 + 30, by0 - 5.5, bx1 - 30, by1 - 2.5, bx1, by1)
        cc.curve_to(bx1 - 30, by1 + 1.5, bx0 + 30, by0 + 5.5, bx0 - 4, by0 + 6.5)
        cc.close_path()

    c.save()
    bill(c)
    c.clip()
    bill(c)
    c.set_source_rgba(*BILL)
    c.fill()
    g = cairo.LinearGradient(lerp(bx0, bx1, 0.55), 0, lerp(bx0, bx1, 0.75), 0)
    g.add_color_stop_rgba(0, *BILL_DARK[:3], 0.0)
    g.add_color_stop_rgba(1, *BILL_DARK[:3], 1.0)
    c.rectangle(bx0, -200, 300, 400)
    c.set_source(g)
    c.fill()
    c.restore()
    st.outline(c, bill, Palette(BILL), (bx0 + bx1) / 2, (by0 + by1) / 2, 50, seed=560)
    st.line(c, [(bx0 + 4, by0 + 0.5), (lerp(bx0, bx1, 0.9), lerp(by0, by1, 0.9))], 1.0, BILL_DARK, 0.4)
    # nostril: a small slit under a feather flap at the base of the upper bill (where the mites ride)
    ellipse(c, NOSTRIL[0], NOSTRIL[1], 4, 1.5, 0.08)
    c.set_source_rgba(*BILL_DARK[:3], 0.75)
    c.fill()
    c.move_to(NOSTRIL[0] - 5, NOSTRIL[1] - 1.2)            # the little feathered flap over it (operculum)
    c.curve_to(NOSTRIL[0] - 2, NOSTRIL[1] - 4, NOSTRIL[0] + 2, NOSTRIL[1] - 4, NOSTRIL[0] + 5, NOSTRIL[1] - 1.8)
    c.set_source_rgba(*green.light[:3], 0.85)
    c.set_line_width(0.9)
    c.stroke()
    # eye: small and dark, a soft dark patch around it, one catchlight
    ex, ey = HEAD[0] + 8, HEAD[1] - 5
    ellipse(c, ex - 1, ey + 1, 9, 7, 0.2)
    c.set_source_rgba(*green.dark[:3], 0.45)
    c.fill()
    if blink:
        st.line(c, [(ex - 5, ey + 1), (ex + 5, ey + 1)], 2, hexc("#1a1414"))
    else:
        c.arc(ex + look[0], ey + look[1], 5.2, 0, TAU)
        c.set_source_rgba(0.06, 0.04, 0.04, 1)
        c.fill()
        c.arc(ex - 1.6 + look[0], ey - 1.8 + look[1], 1.6, 0, TAU)
        c.set_source_rgba(1, 1, 1, 0.9)
        c.fill()
    _wing(c, st, hover, phase, near=True)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()
