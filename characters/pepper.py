"""PEPPER, the brine shrimp (female). *Artemia parthenogenetica*, a Mediterranean brine shrimp (an all-female kind).
Almost see-through until a tapeworm (Tilly) moves in and she turns red. Busy, cheerful, always eating.

Must-haves: swims BELLY-UP (her legs wave above her, normal for every brine shrimp), eleven pairs of leafy legs that
beat in a wave, two dark eyes on stalks, small feelers (only males have big graspers), a pouch for eggs just behind
the legs, a long thin ringed tail end with a small fork.

draw(c, st, x, y, s, **pose): side view, head to the RIGHT, (x, y) = middle of the leg-bearing part.
pose: red (0 see-through .. 1 red, full of orange fat drops), phase (leg beat), ang, eggs (0..1 eggs in the pouch),
      inside (callback drawn in body coordinates, under the skin; INSIDE is the spot for Tilly), blink, happy, look, alpha
helpers: to_world(x, y, s, ang, px, py); MOUTH (local point where food goes in); LENGTH (body length at s = 1)
"""
import math

from engine.core import TAU, Palette, clamp, ellipse, hexc, lerp, mix, rng, rot_pt, smooth_path

NAME = "Pepper"
SPECIES = "brine shrimp"
CLEAR = Palette("#c9dfd8", "#f2fbf7", "#7fa39b", "#4d6f68")
RED = Palette("#e0523c", "#ff9a7c", "#9c2a22", "#5e1512")
DROP = hexc("#ff9a2e")
GUT = hexc("#6f8f3e")
LENGTH = 335
INSIDE = (18, 2)
MOUTH = (96, -14)
LEGS = 11


def _pal(red):
    return Palette(mix(CLEAR.base, RED.base, red), mix(CLEAR.light, RED.light, red), mix(CLEAR.dark, RED.dark, red),
                   mix(CLEAR.line, RED.line, red))


def to_world(x, y, s, ang, px, py):
    a, b = rot_pt(px * s, py * s, ang)
    return x + a, y + b


def _bend(px, phase):
    """The tail end sways gently; the front stays put."""
    k = clamp((-px - 40) / 170)
    return 13 * k * k * math.sin(phase * 1.3)


def _body_pts(phase):
    top = [(138, -22), (112, -29), (88, -24), (50, -23), (0, -22), (-48, -16), (-80, -11), (-130, -8), (-178, -6)]
    bot = [(-178, 6), (-130, 9), (-80, 12), (-48, 19), (0, 26), (50, 26), (88, 25), (112, 29), (138, 23), (149, 1)]
    return [(x, y + _bend(x, phase)) for x, y in top + bot]


def _leg(c, st, k, phase, pal, near, a):
    """One leafy leg, pointing up from the belly, sweeping in a wave from tail to head."""
    u = k / (LEGS - 1)
    bx = lerp(-44, 76, u)
    ln = 56 * (0.72 + 0.28 * math.sin(math.pi * (0.15 + 0.75 * u)))
    sw = 0.42 * math.sin(phase * 5 - k * 0.62 + (0 if near else 0.5))
    c.save()
    c.translate(bx + (0 if near else 5), -17)
    c.rotate(sw - 0.10)

    def leaf(cc):
        cc.move_to(-5, 3)
        cc.curve_to(-13, -ln * 0.35, -11, -ln * 0.8, 1, -ln)
        cc.curve_to(9, -ln * 0.78, 10, -ln * 0.3, 5, 3)
        cc.close_path()

    st.fill_only(c, leaf, pal, 0, -ln / 2, ln * 0.5, seed=700 + k, alpha=a * (0.62 if near else 0.34))
    if near:
        st.outline(c, leaf, pal, 0, -ln / 2, 34, seed=700 + k, alpha=0.62)
        for j in range(4):      # the comb of fine hairs that catches food
            hy = -ln * (0.42 + 0.15 * j)
            st.line(c, [(5, hy), (13, hy - 5)], 1.1, pal.line, 0.45)
    c.restore()


def draw(c, st, x, y, s, red=0.0, phase=0.0, ang=0.0, eggs=0.0, inside=None, blink=False, happy=0.3,
         look=(0.0, 0.0), alpha=1.0):
    red = clamp(red)
    pal = _pal(red)
    a = lerp(0.55, 0.86, red)           # how solid her skin is
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    for k in range(LEGS):
        _leg(c, st, k, phase, pal, False, a)
    # tail fork
    ty = _bend(-178, phase)
    for d in (-1, 1):
        def lobe(cc, d=d):
            ellipse(cc, -190, ty + d * 6, 15, 4.6, -d * 0.35)
        st.fill_only(c, lobe, pal, -190, ty, 15, seed=731 + d, alpha=a)
        st.outline(c, lobe, pal, -190, ty, 30, seed=731 + d, alpha=0.8)
        for j in range(3):
            st.line(c, [(-201, ty + d * (7 + j * 2)), (-214, ty + d * (6 + j * 6))], 1.1, pal.line, 0.5)
    # pouch for eggs, just behind the legs on the belly (= upper) side
    py0 = -24 + _bend(-66, phase)

    def pouch(cc):
        ellipse(cc, -66, py0, 21 + 3 * eggs, 13 + 5 * eggs, -0.12)
    st.fill_only(c, pouch, pal, -66, py0, 22, seed=735, alpha=a)
    if eggs > 0.02:
        rnd = rng(12)
        for _ in range(int(16 * eggs)):
            t, r = rnd.uniform(0, TAU), math.sqrt(rnd.random())
            ellipse(c, -66 + math.cos(t) * r * 16, py0 + math.sin(t) * r * 10, 3.6, 3.6)
            c.set_source_rgba(*hexc("#b98a55")[:3], 0.9)
            c.fill()
    st.outline(c, pouch, pal, -66, py0, 34, seed=735, alpha=0.8)

    pts = _body_pts(phase)

    def body(cc):
        smooth_path(cc, pts, closed=True)
    st.fill_only(c, body, pal, 0, 0, 120, seed=740, alpha=a)
    c.save()
    c.new_path()
    body(c)
    c.clip()
    # the gut: a straight green line of swallowed algae, all the way down
    c.save()
    c.set_line_cap(1)
    c.move_to(104, 4)
    for gx in range(90, -176, -12):
        c.line_to(gx, 5 + _bend(gx, phase))
    c.set_source_rgba(*mix(GUT, RED.dark, 0.55 * red)[:3], lerp(0.6, 0.42, red))
    c.set_line_width(8)
    c.stroke()
    c.restore()
    for gx in range(-60, -176, -15):    # rings of the tail end
        gy = _bend(gx, phase)
        st.line(c, [(gx, gy - 12), (gx - 2, gy), (gx, gy + 12)], 1.5, pal.line, 0.4)
    if red > 0.02:                      # orange fat drops fill her up
        rnd = rng(31)
        for i in range(70):
            dx, dy, r = rnd.uniform(-170, 120), rnd.uniform(-1, 1), rnd.uniform(2.4, 5.2)
            if i / 70 > red:
                continue
            half = lerp(6, 21, clamp((dx + 100) / 90))
            ellipse(c, dx, dy * half + _bend(dx, phase), r, r)
            c.set_source_rgba(*DROP[:3], 0.78)
            c.fill()
            ellipse(c, dx - r * 0.3, dy * half + _bend(dx, phase) - r * 0.35, r * 0.3, r * 0.3)
            c.set_source_rgba(1, 1, 1, 0.6)
            c.fill()
    if inside:
        inside(c)
    c.restore()
    st.outline(c, body, pal, 0, 0, 56, seed=740, alpha=lerp(0.72, 0.95, red))
    st.shine(c, 60, -13, 26, 3.6, 0.0, 0.35)
    for k in range(LEGS):
        _leg(c, st, k, phase, pal, True, a)
    # feelers
    for d, ln in ((-1, 30), (1, 24)):
        w = 3 * math.sin(phase * 2 + d)
        st.line(c, [(146, 6 + d * 4), (158, 8 + d * 7 + w * 0.4), (148 + ln, 8 + d * 13 + w)], 2.6, pal.line, 0.8)
    # eyes on stalks, close together above the smile so she reads as one little face
    for ex, ey, r, near in ((143, -42, 12, False), (114, -46, 13.5, True)):
        foot = (133, -20) if not near else (113, -24)
        st.line(c, [foot, (ex, ey)], 11, pal.line, 0.85)
        st.line(c, [foot, (ex, ey)], 7, pal.light, 1.0)
        if st.faces:
            st.eye(c, ex, ey, r, 0.1 if blink else 1.0, look)
        else:
            ellipse(c, ex, ey, r * 0.8, r * 0.8)
            c.set_source_rgba(0.08, 0.05, 0.05, 1)
            c.fill()
    if st.faces:
        st.blush(c, 106, 4, 7.5, 0.5)
        st.blush(c, 141, 3, 5.5, 0.5)
        st.smile(c, 125, -3, 14, pal.line, k=0.8 + 0.5 * happy)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()
