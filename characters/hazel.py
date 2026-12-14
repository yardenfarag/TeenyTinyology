"""HAZEL, the heron (female). A great blue heron (*Ardea herodias*): slate-blue back and wings, a nearly white face, a
black band from above the eye into a long plume, a rusty-grey neck with black and white streaks down the front, shaggy
breast plumes, red-brown thighs, grey legs, a dagger-shaped dull yellow bill, yellow eyes. Stands perfectly still, then
strikes. Patient, dignified, very good at waiting.

draw(c, st, x, y, s, **pose): side view facing RIGHT, (x, y) = the ground between her feet; about 640 * s tall.
pose: coil (0 tall neck .. 1 neck pulled back in a tight S, ready), strike (0 .. 1 bill down at the water),
      step (None standing, or a walk phase), mouth (0..1 bill open), gulp (None or 0..1: a lump going down the neck),
      hold (callback(c) drawn near the bill tip, upright, behind both halves), phase, blink, look,
      belly (callback inside the x-rayed belly), belly_alpha, alpha
helpers: bill_tip(x, y, s, coil, strike, phase), head_world(...), to_world(x, y, s, px, py), STOMACH
TRUE SIZES: she stands about 1.25 m, so 1 unit = 2 mm: a 3 cm frog is 15 units long, Fig is a speck (use kit.lens).
"""
import math

import cairo

from engine.core import Palette, clamp, ellipse, hexc, lerp, smooth_path
from characters.lychee import _tube

NAME = "Hazel"
SPECIES = "heron"
SLATE = Palette("#8fa9bd", "#cfdde6", "#587388", "#33465a")
WINGP = Palette("#7593ab", "#b5cad8", "#4a667d", "#2b3d50")
QUILL = Palette("#45566a", "#7c8ea1", "#2c3949", "#1c2633")
NECKP = Palette("#c9b3a6", "#ece0d6", "#937a6e", "#5a463f")
FACEP = Palette("#f8f3ea", "#ffffff", "#cfc6ba", "#6e655c")
THIGH = Palette("#b0683f", "#dca078", "#7a4226", "#4e2a18")
LEG = Palette("#8c8a82", "#bdbab0", "#605e58", "#3c3a36")
BILL = Palette("#e6bb55", "#f9e3a0", "#b5862e", "#6e4e1a")
BLACK = hexc("#262b33")
IRIS = hexc("#f7d84e")

NECK_UP = [(56, -356), (100, -366), (118, -414), (98, -470), (92, -528), (112, -582), (146, -602)]
NECK_COIL = [(56, -356), (112, -356), (134, -402), (98, -438), (70, -478), (92, -522), (132, -528)]
NECK_DOWN = [(56, -356), (112, -352), (160, -314), (190, -254), (206, -190), (220, -134), (236, -92)]
NECK_W = [33, 25, 18, 14.5, 13, 12.5, 14]
ANG = (0.08, 0.34, 1.02)                                # head angle: tall, coiled, striking
TIP = (98, 3)                                           # bill tip, head coordinates
STOMACH = (30, -338)


def to_world(x, y, s, px, py):
    return x + px * s, y + py * s


def _neck(coil, strike, phase):
    """Joints of the neck. The strike turns each segment from the coiled pose to the stretched one, so the S unrolls
    forward and keeps its length (moving the joints in straight lines crumpled the neck half-way)."""
    base = [(lerp(u[0], k[0], coil), lerp(u[1], k[1], coil)) for u, k in zip(NECK_UP, NECK_COIL)]
    pts = [base[0]]
    for i in range(len(base) - 1):
        ax, ay = base[i + 1][0] - base[i][0], base[i + 1][1] - base[i][1]
        bx, by = NECK_DOWN[i + 1][0] - NECK_DOWN[i][0], NECK_DOWN[i + 1][1] - NECK_DOWN[i][1]
        a = lerp(math.atan2(ay, ax), math.atan2(by, bx), strike)
        ln = lerp(math.hypot(ax, ay), math.hypot(bx, by), strike)
        pts.append((pts[-1][0] + ln * math.cos(a), pts[-1][1] + ln * math.sin(a)))
    n = len(pts) - 1
    return [(px + 2.5 * math.sin(phase * 1.1) * i / n * (1 - strike), py + 2 * math.sin(phase * 1.6) * i / n)
            for i, (px, py) in enumerate(pts)]


def _head_frame(coil, strike, phase):
    hx, hy = _neck(coil, strike, phase)[-1]
    a = lerp(lerp(ANG[0], ANG[1], coil), ANG[2], strike)
    return hx + 10 * math.cos(a), hy + 10 * math.sin(a), a


def head_world(x, y, s, coil=0.0, strike=0.0, phase=0.0, p=(0, 0)):
    hx, hy, a = _head_frame(coil, strike, phase)
    return to_world(x, y, s, hx + p[0] * math.cos(a) - p[1] * math.sin(a), hy + p[0] * math.sin(a) + p[1] * math.cos(a))


def bill_tip(x, y, s, coil=0.0, strike=0.0, phase=0.0):
    return head_world(x, y, s, coil, strike, phase, TIP)


def _poly(pts):
    def p(cc):
        cc.move_to(*pts[0])
        for q in pts[1:]:
            cc.line_to(*q)
        cc.close_path()
    return p


def _leg(c, st, hip, step, near):
    """Red-brown feathered thigh, a long grey shank with the backward-bending ankle, long thin toes."""
    pal = LEG if near else Palette(LEG.dark, LEG.base, LEG.line)
    th = THIGH if near else Palette(THIGH.dark, THIGH.base, THIGH.line)
    fx, lift = hip[0] + 6, 0.0
    if step is not None:
        p = step + (0 if near else math.pi)
        fx += 44 * math.cos(p)
        lift = max(0.0, math.sin(p)) * 44
    foot = (fx, -5 - lift)
    knee = ((hip[0] + fx) / 2 - 7 - lift * 0.5, -152 - lift * 0.5)
    droop = 0.5 * min(1.0, lift / 44)
    for dx, dy in ((-24, 4), (40, 5), (30, 8), (46, 0)):           # toes
        q = (foot[0] + dx * math.cos(droop) - dy * math.sin(droop), foot[1] + dx * math.sin(droop) + dy * math.cos(droop))
        st.part(c, _poly(_tube([foot, q], [3.4, 1.8], n=8)), pal, q[0], q[1], 18, seed=1400 + near)
    for a, b, w0, w1 in ((hip, knee, 8, 5.2), (knee, foot, 5.2, 4.4)):
        st.part(c, _poly(_tube([a, b], [w0, w1], n=12)), pal, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 34, seed=1402 + near)
    st.ellipse(c, knee[0], knee[1], 7.5, 9, 0.0, pal, seed=1404 + near)
    m = (lerp(hip[0], knee[0], 0.62), lerp(hip[1], knee[1], 0.62))
    st.part(c, _poly(_tube([(hip[0], hip[1] - 14), ((hip[0] + m[0]) / 2, (hip[1] + m[1]) / 2 - 4), m], [25, 19, 7], n=20)),
            th, hip[0], hip[1] + 24, 42, seed=1406 + near)


def _head(c, st, hx, hy, ang, mouth, blink, look, hold):
    c.save()
    c.translate(hx, hy)
    c.rotate(ang)

    def plume(cc):                                      # black band over the eye into a long trailing plume
        cc.move_to(20, -13)
        cc.curve_to(4, -23, -16, -20, -30, -10)
        cc.curve_to(-54, 2, -78, 20, -108, 25)
        cc.curve_to(-76, 6, -46, -1, -22, -2)
        cc.curve_to(-8, -5, 4, -9, 20, -9)
        cc.close_path()

    def lower(cc):
        cc.move_to(14, 3)
        cc.line_to(91, 3.2)
        cc.curve_to(95, 3.6, 95, 5.4, 90, 6)          # a small round tip: ink and colour end together
        cc.curve_to(64, 11, 40, 14, 12, 12)
        cc.close_path()

    def upper(cc):
        cc.move_to(14, -10)
        cc.curve_to(40, -9, 70, -4.5, 94, 2)
        cc.curve_to(98, 3.2, 98, 5, 93, 5)
        cc.line_to(14, 5)
        cc.close_path()
    if hold:                                            # both halves of the bill close over what she holds
        c.save()
        c.translate(TIP[0] - 12, TIP[1])
        c.rotate(-ang)
        hold(c)
        c.restore()
    c.save()
    c.translate(14, 4)
    c.rotate(0.24 * mouth)
    c.translate(-14, -4)
    st.part(c, lower, BILL, 50, 6, 40, seed=1420)
    c.restore()
    c.save()
    c.translate(14, 4)
    c.rotate(-0.16 * mouth)
    c.translate(-14, -4)
    st.part(c, upper, BILL, 50, -2, 40, seed=1421)
    st.line(c, [(30, -4), (46, -2)], 2.2, BILL.line, 0.7)
    c.restore()
    c.new_path()
    plume(c)
    c.set_source_rgba(*BLACK)
    c.fill()
    ex, ey = 6, -3
    if st.faces:
        st.blush(c, 0, 10, 6, 0.4)
    if blink:
        st.eye(c, ex, ey, 7.5 / st.eye_scale, 0.1)
    else:
        ellipse(c, ex, ey, 9, 9)
        c.set_source_rgba(*IRIS)
        c.fill_preserve()
        c.set_source_rgba(*BLACK)
        c.set_line_width(2)
        c.stroke()
        ellipse(c, ex + 1 + look[0] * 2, ey + look[1] * 2, 5.8, 6.2)
        c.set_source_rgba(0.06, 0.05, 0.06, 1)
        c.fill()
        ellipse(c, ex - 1.0, ey - 2.8, 2.1, 2.1)
        c.set_source_rgba(1, 1, 1, 0.95)
        c.fill()
    c.restore()


def draw(c, st, x, y, s, coil=0.0, strike=0.0, step=None, mouth=0.0, gulp=None, hold=None, phase=0.0, blink=False,
         look=(0.0, 0.0), belly=None, belly_alpha=1.0, alpha=1.0):
    coil, strike = clamp(coil), clamp(strike)
    br = 1 + 0.012 * math.sin(phase * 2)
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.push_group()
    _leg(c, st, (20, -292), step, False)
    _leg(c, st, (-10, -290), step, True)

    def trunk(cc):
        cc.move_to(88, -356)
        cc.curve_to(82, -394 * br, 30, -406 * br, -16, -394 * br)
        cc.curve_to(-70, -378, -120, -338, -156, -292)
        cc.curve_to(-120, -286, -60, -284, -10, -280 / br)
        cc.curve_to(50, -280 / br, 96, -312, 88, -356)
        cc.close_path()
    nk = _neck(coil, strike, phase)
    ws = list(NECK_W)
    npts = _tube(nk, ws, n=80)
    hx, hy, ha = _head_frame(coil, strike, phase)

    def head(cc):
        ellipse(cc, hx, hy, 24, 17.5, ha)
    shapes = [trunk, _poly(npts), head]      # one body: no seam where the neck joins
    if gulp is not None:                                # a lump sliding down bulges the neck's own outline
        v = (1 - clamp(gulp)) * (len(nk) - 1)
        i = min(int(v), len(nk) - 2)
        gx, gy = lerp(nk[i][0], nk[i + 1][0], v - i), lerp(nk[i][1], nk[i + 1][1], v - i)
        gw = lerp(ws[i], ws[i + 1], v - i) + 5
        shapes.append(lambda cc: ellipse(cc, gx, gy, gw, gw))
    st.silhouette(c, shapes, NECKP, 110, -470, 150, seed=1440)
    c.save()                                            # slate-blue body, fading into the rusty neck at the chest
    c.new_path()
    trunk(c)
    c.clip()
    c.push_group()
    st.fill_only(c, trunk, SLATE, -20, -340, 120, seed=1430)
    tone = c.pop_group()
    g = cairo.LinearGradient(34, 0, 88, 0)
    g.add_color_stop_rgba(0, 0, 0, 0, 1)
    g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.set_source(tone)
    c.mask(g)
    c.restore()
    c.save()                                            # a pale stripe with dark flecks down the front of the neck
    c.new_path()
    _poly(npts)(c)
    c.clip()

    def along(v, off):
        i = min(int(v), len(nk) - 2)
        f = v - i
        p0, p1 = nk[i], nk[i + 1]
        q0, q1 = nk[max(0, i - 1)], nk[min(len(nk) - 1, i + 2)]
        d0 = (p1[0] - q0[0], p1[1] - q0[1])             # smoothed direction, so the stripe bends with the neck
        d1 = (q1[0] - p0[0], q1[1] - p0[1])
        d = math.atan2(lerp(d0[1], d1[1], f), lerp(d0[0], d1[0], f))
        h = f * f * (3 - 2 * f)
        w = lerp(ws[i], ws[i + 1], f) * off
        m = f * (1 - f) * 0.16                          # follow the curve between the joints
        px = lerp(p0[0], p1[0], lerp(f, h, 0.2)) + m * (d0[0] - d1[0])
        py = lerp(p0[1], p1[1], lerp(f, h, 0.2)) + m * (d0[1] - d1[1])
        return px - math.sin(d) * w, py + math.cos(d) * w, d
    smooth_path(c, [along(0.9 + k * 0.245, 0.60)[:2] for k in range(20)])
    c.set_source_rgba(*FACEP.base[:3], 0.8)
    c.set_line_width(11)
    c.set_line_cap(1)
    c.stroke()
    for k in range(24):
        px, py, d = along(1.0 + k * 0.188, 0.60 + (0.26 if k % 2 else -0.26))
        d += 0.25 if k % 2 else -0.25
        ln = 4.6 + 1.6 * math.sin(k * 2.1)
        c.move_to(px - math.cos(d) * ln, py - math.sin(d) * ln)
        c.line_to(px + math.cos(d) * ln, py + math.sin(d) * ln)
        c.set_source_rgba(*BLACK[:3], 0.78)
        c.set_line_width(2.6)
        c.stroke()
    c.restore()
    c.save()                                            # the pale face
    c.new_path()
    head(c)
    c.clip()
    ellipse(c, hx + 2, hy + 2, 23, 16, ha)
    c.set_source_rgba(*FACEP.base[:3], 0.97)
    c.fill()
    c.restore()
    if not st.realistic:
        st.outline(c, head, FACEP, hx, hy, 24, seed=1441, alpha=0.8)
    for k in range(7):                                  # long soft breast plumes, hanging loose
        x0, y0 = 50 + k * 7.5, -338 + 1.5 * k
        sw = 3 * math.sin(phase * 1.3 + k * 0.7)
        ln = (46, 60, 70, 74, 68, 56, 42)[k]
        pts = _tube([(x0, y0), (x0 + 4, y0 + ln * 0.5), (x0 - 5 + sw, y0 + ln)], [5.4, 4.2, 0.6], n=16)
        st.fill_only(c, _poly(pts), FACEP if k % 2 else NECKP, x0, y0 + ln / 2, 36, seed=1450 + k)
        c.new_path()
        _poly(pts)(c)
        c.set_source_rgba(*NECKP.line[:3], 0.55)
        c.set_line_width(1.3)
        c.stroke()

    def quills(cc):
        cc.move_to(-30, -330)
        cc.curve_to(-84, -330, -136, -312, -176, -280)
        cc.curve_to(-130, -280, -70, -286, -24, -302)
        cc.close_path()

    def wing(cc):
        cc.move_to(54, -366)
        cc.curve_to(24, -396, -38, -388, -78, -362)
        cc.curve_to(-108, -342, -134, -318, -150, -300)
        cc.curve_to(-104, -292, -40, -292, 4, -306)
        cc.curve_to(42, -318, 60, -342, 54, -366)
        cc.close_path()
    st.part(c, quills, QUILL, -100, -304, 60, seed=1460)
    st.part(c, wing, WINGP, -40, -340, 90, seed=1461)
    c.save()
    c.new_path()
    wing(c)
    c.clip()
    for row, (n, ry, ln, rx) in enumerate(((7, -312, 44, -128), (6, -336, 40, -96), (5, -360, 34, -66))):
        for k in range(n):
            fx = rx + k * 25

            def feather(cc, fx=fx, ry=ry, ln=ln):
                ellipse(cc, fx, ry, ln * 0.62, 12, -0.42)
            st.fill_only(c, feather, SLATE if row % 2 else WINGP, fx, ry, 22, seed=1470 + row * 10 + k, alpha=0.85)
            st.outline(c, feather, WINGP, fx, ry, 22, seed=1470 + row * 10 + k, alpha=0.38)
    ellipse(c, 44, -358, 17, 24, 0.5)                   # the black patch at the bend of the wing
    c.set_source_rgba(*BLACK[:3], 0.85)
    c.fill()
    c.restore()
    if belly and belly_alpha > 0:
        c.save()
        c.push_group()
        ellipse(c, 0, -340, 78, 46)
        c.clip()
        c.set_source_rgba(*hexc("#fbe9df")[:3], 0.97)
        c.paint()
        smooth_path(c, [(74, -366), (50, -356), (56, -326), (24, -312), (-6, -322), (-8, -346), (16, -362), (40, -364)],
                    closed=True)
        c.set_source_rgba(*hexc("#f0aba3")[:3], 1)      # the stomach
        c.fill_preserve()
        c.set_source_rgba(*hexc("#b9606c")[:3], 1)
        c.set_line_width(3)
        c.stroke()
        for w, col in ((13, "#b9606c"), (9, "#f3b3ac")):  # and the start of the gut
            smooth_path(c, [(-4, -330), (-26, -322), (-34, -344), (-48, -360), (-58, -336), (-72, -330)])
            c.set_source_rgba(*hexc(col)[:3], 1)
            c.set_line_width(w)
            c.set_line_cap(1)
            c.stroke()
        belly(c)
        c.reset_clip()
        ellipse(c, 0, -340, 78, 46)
        c.set_source_rgba(1, 1, 1, 0.9)
        c.set_line_width(5)
        c.stroke()
        c.pop_group_to_source()
        c.paint_with_alpha(belly_alpha)
        c.restore()
    _head(c, st, hx, hy, ha, mouth, blink, look, hold)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()
