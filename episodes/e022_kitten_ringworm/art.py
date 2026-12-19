"""Props and extra figures of episode 022 (existing characters are used as they are)."""
import math
from contextlib import contextmanager

import cairo

from characters import peaches, person
from characters.lime import _cr, draw_spore
from engine import text as tx
from engine.core import TAU, Palette, ease, ellipse, hexc, lerp, mix, prog, rng, rounded_rect

INK = hexc("#3a2a1a")


@contextmanager
def black_kitten():
    """Another kitten: Peaches' rig as a black-and-white kitten with yellow-green eyes."""
    keep = {k: getattr(peaches, k) for k in ("GREY", "GREY_D", "GREY_L", "PEACH", "PEACH_D", "PEACH_L", "TONES", "IRIS", "IRIS_L")}
    peaches.GREY, peaches.GREY_D, peaches.GREY_L = hexc("#55525e"), hexc("#3d3a47"), hexc("#77737f")
    peaches.PEACH, peaches.PEACH_D, peaches.PEACH_L = peaches.GREY, peaches.GREY_D, peaches.GREY_L
    k = (peaches.GREY, peaches.GREY_D, peaches.GREY_L)
    peaches.TONES = {"grey": k, "peach": k, "white": keep["TONES"]["white"]}
    peaches.IRIS, peaches.IRIS_L = hexc("#b5b45a"), hexc("#e6e6a8")
    try:
        yield
    finally:
        for n, v in keep.items():
            setattr(peaches, n, v)


def stroke(c, pts, w, col, a=1.0):
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.set_source_rgba(*col[:3], a)
    c.set_line_width(w)
    c.stroke()


def worm(c, x, y, s, t, face=True, ink=False):
    """The worm that isn't there: pink, curled into a ring. ink=True: an old pen drawing of it."""
    pts = []
    for i in range(60):
        u = i / 59
        a = -2.2 + u * (5.2 + 0.16 * math.sin(t * 2.1))
        r = 92 + 8.5 * math.sin(u * 12 - t * 5) - 12 * u
        pts.append((r * math.cos(a), r * 0.92 * math.sin(a)))
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    if ink:
        stroke(c, pts, 38, hexc("#5b3d26"))
        stroke(c, pts, 29, hexc("#e9d6ad"))
    else:
        stroke(c, pts, 44, hexc("#8f4a4a"))
        stroke(c, pts, 36, hexc("#e8a09a"))
        stroke(c, [(p[0] - 4, p[1] - 6) for p in pts], 10, hexc("#f7c8c0"), 0.8)
    for i in range(3, 57, 4):                                # rings of the body
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        d = math.atan2(y1 - y0, x1 - x0) + math.pi / 2
        q = 15
        c.move_to(x0 - q * math.cos(d), y0 - q * math.sin(d))
        c.line_to(x0 + q * math.cos(d), y0 + q * math.sin(d))
        c.set_source_rgba(*hexc("#5b3d26" if ink else "#b86a68")[:3], 0.6)
        c.set_line_width(2.6)
        c.stroke()
    if face:
        hx, hy = pts[-1]
        for dx, dy in ((-9, -3), (7, 4)):
            c.arc(hx + dx, hy + dy - 2, 4.2, 0, TAU)
            c.set_source_rgba(0.15, 0.08, 0.06, 1)
            c.fill()
    c.restore()


def loose_hair(c, x, y, L, ang, curl=0.25, w=3.4, col="#8f97a6", alpha=1.0, spores=False):
    """One of her shed hairs; spores=True shows them as a pale cuff along half of it (for lenses)."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    pts = [(L * (u - 0.5), L * curl * math.sin(math.pi * u)) for u in [i / 16 for i in range(17)]]
    stroke(c, pts, w + 1.8, hexc("#4a3b33"), 0.45 * alpha)
    stroke(c, pts, w, hexc(col), alpha)
    if spores:
        r = rng(6)
        for i in range(44):
            u = r.uniform(0.0, 0.62)
            j = int(u * 16)
            draw_spore(c, pts[j][0] + r.uniform(-6, 6), pts[j][1] + r.choice((-1, 1)) * (w * 0.5 + r.uniform(0, w * 0.35)), w * 0.17, alpha)
    c.restore()


def calendar(c, x, y, s, k):
    """A wall calendar; k = months gone by (pages fly up and away)."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    months = ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")
    cols = ("#7fa9c9", "#8fb0d0", "#8fc09a", "#a6c97a", "#c9cf6a", "#efc85a", "#f0ad4e", "#e88f5a", "#d9795f", "#c98a5a", "#a98a86", "#7f93b0")

    def page(m, a=1.0):
        rounded_rect(c, -118, -128, 236, 270, 14)
        c.set_source_rgba(*hexc("#fffaf0")[:3], a)
        c.fill_preserve()
        c.set_source_rgba(*hexc("#6a5a4a")[:3], 0.8 * a)
        c.set_line_width(3.5)
        c.stroke()
        c.save()
        rounded_rect(c, -118, -128, 236, 270, 14)
        c.clip()
        c.rectangle(-118, -128, 236, 84)
        c.set_source_rgba(*hexc(cols[m % 12])[:3], a)
        c.fill()
        c.restore()
        tx.center(c, months[m % 12], 0, -66, 54, (1, 1, 1), a, bold=True)
        for i in range(28):
            rounded_rect(c, -98 + (i % 7) * 29, -26 + (i // 7) * 38, 20, 24, 5)
            c.set_source_rgba(*hexc("#d9cdb8")[:3], 0.85 * a)
            c.fill()
    ellipse(c, 6, 18, 124, 140)
    c.set_source_rgba(0.2, 0.2, 0.1, 0.10)
    c.fill()
    i = int(k)
    f = k - i
    page(i + 1 if f > 0 else i)
    if f > 0:
        c.save()
        c.translate(0, -128)
        c.scale(1, max(0.02, 1 - ease(f) * 1.9) if f < 0.5 else 0.02)
        c.translate(0, 128)
        page(i, 1 - ease(prog(f, 0.35, 0.5)))
        c.restore()
    rounded_rect(c, -60, -146, 120, 22, 8)
    c.set_source_rgba(*hexc("#8a6a4a"))
    c.fill()
    c.restore()


def lamp_grip(x, y, ang, s=1.0):
    return x + 268 * s * math.cos(ang), y + 268 * s * math.sin(ang)


def lamp(c, x, y, ang, s=1.0, on=0.0, light=False):
    """The vet's ultraviolet lamp: a flat head with two tubes and a magnifying glass in the middle, on a handle. (x, y) = the
    glass; ang = direction of the handle. light=True draws only the light of the tubes (paint it after darkening)."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    if light:
        for sy in (-1, 1):
            g = cairo.RadialGradient(0, sy * 78, 4, 0, sy * 78, 330)
            g.add_color_stop_rgba(0, 0.50, 0.30, 1.0, 0.50 * on)
            g.add_color_stop_rgba(0.35, 0.42, 0.24, 0.95, 0.20 * on)
            g.add_color_stop_rgba(1, 0.42, 0.24, 0.95, 0)
            c.save()
            c.set_operator(cairo.OPERATOR_ADD)
            c.set_source(g)
            c.arc(0, sy * 78, 330, 0, TAU)
            c.fill()
            c.restore()
            rounded_rect(c, -104, sy * 78 - 11, 208, 22, 11)
            c.set_source_rgba(*hexc("#c9b2ff")[:3], on)
            c.fill()
        c.restore()
        return
    for w, col in ((44, "#2c3540"), (34, "#4c5a69")):
        stroke(c, [(120, 0), (330, 0)], w, hexc(col))
    stroke(c, [(140, -8), (320, -8)], 7, hexc("#8496a8"), 0.7)
    rounded_rect(c, -150, -104, 300, 208, 70)
    c.set_source_rgba(*hexc("#2c3540"))
    c.fill()
    rounded_rect(c, -142, -96, 284, 192, 62)
    c.set_source_rgba(*hexc("#4c5a69"))
    c.fill()
    rounded_rect(c, -92, -60, 184, 120, 40)
    c.set_source_rgba(*mix(hexc("#cfe3ea"), hexc("#7a62e8"), 0.55 * on)[:3], lerp(0.9, 0.55, on))
    c.fill()
    for sy in (-1, 1):                                       # two tubes
        rounded_rect(c, -104, sy * 78 - 11, 208, 22, 11)
        c.set_source_rgba(*mix(hexc("#dfe6ec"), hexc("#b79bff"), on))
        c.fill()
    c.restore()


def darken(c, k, col=(0.20, 0.17, 0.44)):
    """The lights go off: multiply with a deep violet-blue."""
    if k <= 0:
        return
    c.save()
    c.set_operator(cairo.OPERATOR_MULTIPLY)
    c.set_source_rgba(*(lerp(1, v, k) for v in col), 1)
    c.rectangle(-600, -600, 3000, 3600)
    c.fill()
    c.restore()


def forearm(c, st, y, skin, ring_col, k, seed, flip=False, lean=0.0, dx=0.0):
    """A forearm lying across the frame, hand at one end, with a ringworm ring that grows with k (0..1): a spot first, then
    the edge moves outwards while the middle heals."""
    c.save()
    c.translate(540, y)
    if flip:
        c.scale(-1, 1)
    c.translate(dx, 0)
    c.rotate(lean)

    c.scale(0.70, 0.70)

    def arm(cc):                                             # forearm, back of the hand
        cc.move_to(-1250, -150)
        cc.curve_to(-420, -168, -80, -142, 170, -92)
        cc.curve_to(230, -78, 270, -80, 320, -96)
        cc.curve_to(390, -112, 450, -98, 470, -70)
        cc.line_to(474, 70)
        cc.curve_to(440, 100, 390, 108, 320, 96)
        cc.curve_to(270, 82, 230, 84, 170, 94)
        cc.curve_to(-80, 136, -420, 158, -1250, 150)
        cc.close_path()
    fingers = [_limb([(440, v0), (440 + L * 0.5, v0 * 1.12 + q), (440 + L, v0 * 1.16 + 2 * q)], [25, 23, 19], 12, cap=True)
               for v0, L, q in ((-58, 168, -4), (-19, 200, -2), (20, 190, 1), (57, 146, 5))]
    tips = [(440 + L - 4, v0 * 1.16 + 2 * q) for v0, L, q in ((-58, 168, -4), (-19, 200, -2), (20, 190, 1), (57, 146, 5))]
    thumb = _limb([(270, 70), (350, 128), (440, 162)], [34, 27, 20], 12, cap=True)
    ellipse(c, 0, 150, 760, 34)
    c.set_source_rgba(0.2, 0.1, 0.05, 0.13)
    c.fill()
    _fill(c, st, [thumb, arm] + fingers, skin, 0, 0, 260, seed)
    for fx, fy in tips:                                      # nails
        ellipse(c, fx - 2, fy, 13, 9)
        c.set_source_rgba(*mix(skin.light, (1, 0.9, 0.88, 1), 0.45)[:3], 0.8)
        c.fill()
    for v in (-38, 0, 38):                                   # knuckles
        st.line(c, [(420, v), (452, v * 1.04)], 3, skin.line, 0.45)
    c.save()
    c.new_path()
    arm(c)
    c.clip()
    g = cairo.LinearGradient(0, -160, 0, 160)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.20)
    g.add_color_stop_rgba(0.4, 1, 1, 1, 0)
    g.add_color_stop_rgba(1, *skin.dark[:3], 0.45)
    c.set_source(g)
    c.paint()
    r = rng(seed)
    for i in range(46):                                      # fine hairs
        x, yy = r.uniform(-620, 240), r.uniform(-120, 110)
        stroke(c, [(x, yy), (x + 16, yy + 5), (x + 30, yy + 13)], 1.8, skin.line, 0.22)
    if k > 0:                                                # ---- the ring
        c.push_group()
        R = lerp(10, 122, ease(k))
        heal = ease(prog(k, 0.22, 0.8))
        rr = rng(seed + 4)
        wob = [1 + 0.055 * math.sin(3 * a + 1) + 0.04 * math.sin(5 * a) for a in [TAU * i / 64 for i in range(64)]]

        def blob(q):
            P = [(-40 + R * q * w * math.cos(TAU * i / 64), 0 + R * 0.92 * q * w * math.sin(TAU * i / 64)) for i, w in enumerate(wob)]
            c.new_path()
            c.move_to(*P[0])
            for p in P[1:]:
                c.line_to(*p)
            c.close_path()
        for q, a in ((1.22, 0.14), (1.12, 0.22), (1.02, 0.62)):      # red, a little raised, soft outside
            blob(q)
            c.set_source_rgba(*ring_col[:3], a)
            c.fill()
        if heal > 0:
            c.set_operator(cairo.OPERATOR_DEST_OUT)
            for q, a in ((0.82, 0.40), (0.74, 0.55), (0.66, 0.60)):
                blob(q * heal ** 0.5)
                c.set_source_rgba(0, 0, 0, a * heal)
                c.fill()
            c.set_operator(cairo.OPERATOR_OVER)
        c.pop_group_to_source()
        c.paint()
        n = int(54 * ease(k)) + 6
        for i in range(n):                                   # fine pale scale along the edge
            a = rr.uniform(0, TAU)
            q = R * rr.uniform(0.84, 1.04) if heal > 0.1 else R * rr.uniform(0.1, 1.0)
            ellipse(c, -40 + q * math.cos(a), 0.92 * q * math.sin(a), rr.uniform(3, 6), rr.uniform(1.8, 3.2), a + 1.5)
            c.set_source_rgba(*mix(skin.light, (1, 1, 1, 1), 0.5)[:3], 0.75)
            c.fill()
    c.restore()
    c.restore()


def tweezers(c, x, y, ang, s=1.0, open_=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    for sg in (-1, 1):
        P = _cr([(0, sg * (1.5 + 12 * open_)), (60, sg * (9 + 8 * open_)), (150, sg * 11), (230, 0)], 24)
        stroke(c, P, 11, hexc("#5d6d78"))
        stroke(c, P, 6.5, hexc("#c9d6dd"))
    c.restore()


def petri(c, x, y, s=1.0, k=1.0):
    """A lab dish with a woolly white-and-yellow growth in it, seen at a slant. k = how far it has grown."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    ellipse(c, 0, 26, 236, 66)
    c.set_source_rgba(0.1, 0.15, 0.2, 0.18)
    c.fill()
    for dy in (18, 0):
        ellipse(c, 0, dy, 225, 72)
        c.set_source_rgba(*hexc("#dcebf0")[:3], 0.9)
        c.fill_preserve()
        c.set_source_rgba(*hexc("#6f8f9c")[:3], 0.9)
        c.set_line_width(4)
        c.stroke()
    ellipse(c, 0, 2, 206, 62)
    c.set_source_rgba(*hexc("#f0d9a6"))
    c.fill()
    r = rng(17)
    R = 118 * ease(k)
    if R > 4:
        ellipse(c, 0, 2, R * 1.12, R * 0.38)
        c.set_source_rgba(*hexc("#f2cf52")[:3], 0.85)
        c.fill()
        for i in range(150):                                 # feathery edge
            a = TAU * i / 150 + r.uniform(-0.02, 0.02)
            q = R * r.uniform(0.88, 1.16)
            stroke(c, [(R * 0.5 * math.cos(a), 2 + R * 0.17 * math.sin(a)), (q * math.cos(a), 2 + 0.34 * q * math.sin(a) - 3)], 2.4, hexc("#fffdf4"), 0.75)
        ellipse(c, 0, 0, R * 0.7, R * 0.23)
        c.set_source_rgba(*hexc("#fffdf4")[:3], 0.95)
        c.fill()
    c.restore()


def tub_back(c, x, y, s=1.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    ellipse(c, 0, 6, 350, 40)
    c.set_source_rgba(0.1, 0.1, 0.15, 0.2)
    c.fill()
    ellipse(c, 0, -190, 330, 62)
    c.set_source_rgba(*hexc("#a9c9d6"))
    c.fill_preserve()
    c.set_source_rgba(*hexc("#4d6f7d"))
    c.set_line_width(5)
    c.stroke()
    ellipse(c, 0, -172, 300, 48)
    c.set_source_rgba(*hexc("#dff1f3"))
    c.fill()
    c.restore()


def tub_front(c, x, y, s=1.0, t=0.0):
    """The front wall and the foam in front of her."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.move_to(-330, -186)
    c.curve_to(-320, -60, -300, -10, -270, 0)
    c.line_to(270, 0)
    c.curve_to(300, -10, 320, -60, 330, -186)
    c.curve_to(240, -112, -240, -112, -330, -186)
    c.close_path()
    g = cairo.LinearGradient(-330, 0, 330, 0)
    g.add_color_stop_rgba(0, *hexc("#8fb9c9"))
    g.add_color_stop_rgba(0.35, *hexc("#cde4ec"))
    g.add_color_stop_rgba(1, *hexc("#7ea8b8"))
    c.set_source(g)
    c.fill_preserve()
    c.set_source_rgba(*hexc("#4d6f7d"))
    c.set_line_width(5)
    c.stroke()
    foam(c, [(x0, -138 - 0.00062 * x0 * x0 + 6 * math.sin(x0), 34 + 9 * math.sin(x0 * 1.7)) for x0 in range(-286, 300, 38)], t)
    c.restore()


def foam(c, puffs, t=0.0):
    for lay in (0, 1):
        for i, (x, y, r) in enumerate(puffs):
            q = r * (1 + 0.04 * math.sin(t * 2 + i))
            if lay == 0:
                c.arc(x, y, q + 2.5, 0, TAU)
                c.set_source_rgba(*hexc("#8fb0bb")[:3], 0.75)
                c.fill()
            else:
                g = cairo.RadialGradient(x - q * 0.3, y - q * 0.35, 1, x, y, q)
                g.add_color_stop_rgba(0, 1, 1, 1, 1)
                g.add_color_stop_rgba(1, *hexc("#e6f2f5"))
                c.arc(x, y, q, 0, TAU)
                c.set_source(g)
                c.fill()

# ================================================================ people with arms that join (person.py has only a pinching hand
# and a child whose arms end in the air)
def _limb(pts, rads, n=26, cap=False):
    """Closed outline of a limb through pts with a radius at each, the joint softly rounded. cap=True: a round tip (fingers)."""
    P = _cr(pts, n)
    R = _cr([(r, 0) for r in rads], n)[:, 0]
    up, dn = [], []
    for i in range(n):
        a, b = P[max(0, i - 1)], P[min(n - 1, i + 1)]
        L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        up.append((P[i][0] + nx * R[i], P[i][1] + ny * R[i]))
        dn.append((P[i][0] - nx * R[i], P[i][1] - ny * R[i]))

    tip = []
    if cap:
        a0 = math.atan2(up[-1][1] - P[-1][1], up[-1][0] - P[-1][0])
        tip = [(P[-1][0] + R[-1] * math.cos(a0 - math.pi * i / 10), P[-1][1] + R[-1] * math.sin(a0 - math.pi * i / 10)) for i in range(1, 10)]

    def path(cc):
        cc.move_to(*up[0])
        for q in up[1:] + tip + dn[::-1]:
            cc.line_to(*q)
        cc.close_path()
    return path


def _joint_pts(sh, el, hd):
    """Shoulder, upper arm, elbow, forearm, wrist: straight bones, one real bend."""
    m = lambda a, b, u: (lerp(a[0], b[0], u), lerp(a[1], b[1], u))
    return [sh, m(sh, el, 0.5), m(sh, el, 0.86), m(el, hd, 0.14), m(el, hd, 0.5), hd]


def _fill(c, st, paths, pal, cx, cy, r, seed):
    for p in paths:
        c.new_path()
        p(c)
        c.set_source_rgba(*pal.base)
        c.fill()
    st.silhouette(c, paths, pal, cx, cy, r, seed=seed)


def _open_hand(ang, x, y, s, side):
    """Paths of a relaxed hand lying flat on fur: palm, four fingers side by side, a thumb. ang = where the fingers point."""
    ca, sa = math.cos(ang), math.sin(ang)

    def at(u, v):
        return x + s * (u * ca - v * sa), y + s * (u * sa + v * ca)
    out = [lambda cc: ellipse(cc, *at(16, 0), 27 * s, 22 * s, ang)]
    for i in range(4):
        v = -15 + 10 * i
        out.append(lambda cc, v=v, i=i: ellipse(cc, *at(44 + (3 if i in (1, 2) else -3), v), 21 * s, 6.6 * s, ang + 0.05 * (i - 1.5)))
    out.append(lambda cc: ellipse(cc, *at(22, 24 * side), 18 * s, 7.5 * s, ang + 0.75 * side))
    return out, [(at(34, -10 + 10 * i), at(58, -10 + 10.6 * i)) for i in range(3)]


def girl(c, st, x, y, s, t, left, right, blink=False, look=(0.0, 0.0), front=None, stroke=0.0):
    """The little girl from person.py, kneeling, with both arms round what front(c) draws on her lap. left / right = world points
    (hx, hy, finger angle) where her hands lie on it; the arms run shoulder, elbow, hand without a gap."""
    from characters.person import DRESS, HAIR, SKIN, draw_head
    X = lambda px, py: (x + s * px, y + s * py)
    for m in (-1, 1):                                        # pigtails, behind the head
        _fill(c, st, [lambda cc, m=m: ellipse(cc, *X(m * 168, -40 + 6 * math.sin(t * 2 + m)), 46 * s, 70 * s, m * 0.4)], HAIR, *X(m * 168, -40), 60 * s, 2440 + m)
    _fill(c, st, [lambda cc: rounded_rect(cc, *X(-34, 120), 68 * s, 84 * s, 24 * s)], SKIN, *X(0, 150), 40 * s, 2442)

    def skirt(cc):                                           # her lap, knees apart
        cc.move_to(*X(-140, 470))
        cc.curve_to(*X(-260, 520), *X(-330, 620), *X(-318, 742))
        cc.curve_to(*X(-200, 790), *X(200, 790), *X(318, 742))
        cc.curve_to(*X(330, 620), *X(260, 520), *X(140, 470))
        cc.close_path()

    def top(cc):
        cc.move_to(*X(-66, 180))
        cc.curve_to(*X(-112, 186), *X(-150, 204), *X(-158, 262))
        cc.curve_to(*X(-150, 360), *X(-146, 430), *X(-160, 520))
        cc.line_to(*X(160, 520))
        cc.curve_to(*X(146, 430), *X(150, 360), *X(158, 262))
        cc.curve_to(*X(150, 204), *X(112, 186), *X(66, 180))
        cc.curve_to(*X(40, 212), *X(-40, 212), *X(-66, 180))
        cc.close_path()
    arms, sleeves = [], []
    for m, (hx, hy, ha) in ((-1, left), (1, right)):         # shoulder, elbow (out to the side), hand
        sh, wr = X(m * 124, 246), (hx, hy)
        a, b = 190 * s, 178 * s                              # upper arm, forearm
        dx, dy = wr[0] - sh[0], wr[1] - sh[1]
        d = min(math.hypot(dx, dy), a + b - 2)
        th = math.acos(max(-1, min(1, (a * a + d * d - b * b) / (2 * a * d))))
        base = math.atan2(dy, dx) + m * -1 * th
        el = (sh[0] + a * math.cos(base), sh[1] + a * math.sin(base))
        arms.append((m, sh, el, wr, ha))
        e2 = (lerp(sh[0], el[0], 0.46), lerp(sh[1], el[1], 0.46))
        mid = (lerp(sh[0], el[0], 0.22), lerp(sh[1], el[1], 0.22))
        sleeves.append(_limb([X(m * 100, 226), sh, mid, e2], [30 * s, 42 * s, 45 * s, 39 * s], 18))
    _fill(c, st, [skirt, top] + sleeves, DRESS, *X(0, 460), 300 * s, 2443)
    for x0 in (-170, -60, 70, 180):                          # folds of the skirt
        st.line(c, [X(x0 * 0.62, 560), X(x0 * 0.9, 650), X(x0 * 1.05, 735)], 4 * s, DRESS.dark, 0.5)
    if front:
        front(c)
    for (m, sh, el, wr, ha), sl in zip(arms, sleeves):
        arm = _limb(_joint_pts(sh, el, wr), [29 * s, 27 * s, 25 * s, 24 * s, 21 * s, 17 * s])
        hand, gaps = _open_hand(ha, *wr, s * 1.02, -m)
        c.save()                                             # the arm starts under the sleeve: nothing of it shows on the dress
        hem = X(m * 150, 0)[0]
        c.rectangle(min(hem, hem + m * 900), y + 252 * s, 900, 2000)
        c.rectangle(x - 700, y + 330 * s, 1400, 2000)
        c.clip()
        _fill(c, st, [arm] + hand, SKIN, *el, 90 * s, 2450 + m)
        for p0, p1 in gaps:
            st.line(c, [p0, p1], 2.4, SKIN.line, 0.55)
        c.restore()
        c.save()
        edge = X(m * 152, 0)[0]                              # the outer part of the sleeve, over the arm
        c.rectangle(min(edge, edge + m * 900), y, 900, 2000)
        c.clip()
        _fill(c, st, [sl], DRESS, *X(0, 460), 300 * s, 2443)
        c.restore()
    draw_head(c, st, x, y, s * 0.92, t, ang=0.04 * math.sin(t * 1.3), blink=blink, wide=0.25, mouth="smile", look=look, glasses=False)


def vet_arm(c, st, sh, el, hand, s=1.0):
    """His near arm in the white coat, from the shoulder to the wrist, one sleeve with one bend."""
    from characters.person import COAT
    wr = (lerp(hand[0], el[0], 0.17), lerp(hand[1], el[1], 0.17))
    _fill(c, st, [_limb(_joint_pts(sh, el, wr), [60 * s, 58 * s, 52 * s, 49 * s, 42 * s, 37 * s], 30),
                  lambda cc: ellipse(cc, sh[0], sh[1], 60 * s, 60 * s)], COAT, *el, 140 * s, 2470)
    a = math.atan2(el[1] - wr[1], el[0] - wr[0])
    n = (-math.sin(a), math.cos(a))
    q = (wr[0] + 24 * s * math.cos(a), wr[1] + 24 * s * math.sin(a))      # the cuff
    st.line(c, [(q[0] - 37 * s * n[0], q[1] - 37 * s * n[1]), (q[0] + 37 * s * n[0], q[1] + 37 * s * n[1])], 4, COAT.line, 0.6)
    for u, l in ((0.0, 34), (0.5, 24)):                      # folds at the elbow
        st.line(c, [(el[0] - 30 * s + 16 * u, el[1] - 6 * s - 26 * u), (el[0] - 30 * s + l * s, el[1] - 14 * s - 30 * u)], 3.5, COAT.dark, 0.6)


def fist(c, st, x, y, ang, el, s=1.0, part="back", pal=None):
    """His hand round a handle that runs along ang: part "back" (palm and wrist) before the handle, "front" (fingers, thumb)
    after it."""
    from characters.person import SKIN
    pal = pal or SKIN
    wa = math.atan2(el[1] - y, el[0] - x)
    ca, sa = math.cos(ang), math.sin(ang)

    def at(u, v):
        return x + s * (u * ca - v * sa), y + s * (u * sa + v * ca)
    side = 1 if -math.sin(ang) * math.cos(wa) + math.cos(ang) * math.sin(wa) > 0 else -1
    if part == "back":
        _fill(c, st, [lambda cc: ellipse(cc, *at(2, 20 * side), 40 * s, 32 * s, ang),
                      _limb([(x, y), (x + 40 * s * math.cos(wa), y + 40 * s * math.sin(wa)), (x + 84 * s * math.cos(wa), y + 84 * s * math.sin(wa))],
                            [26 * s, 25 * s, 27 * s], 10)], pal, x, y, 60 * s, 2480)
        return
    for i in range(4):                                       # four fingers come over the top of the handle and curl down
        u = -29 + 19 * i
        _fill(c, st, [lambda cc, u=u: ellipse(cc, *at(u, 3 * side), 10.5 * s, 25 * s, ang + 0.08)], pal, *at(u, 0), 20 * s, 2481 + i)
    _fill(c, st, [lambda cc: ellipse(cc, *at(-38, 20 * side), 25 * s, 10.5 * s, ang + 0.5 * side)], pal, *at(-40, 20 * side), 20 * s, 2486)


def _glove():
    return Palette("#8fc6cf", "#c5e6ea", "#5d98a3", "#2c5560")


def open_glove(c, st, sh, el, x, y, ang, side, s=1.5):
    """A gloved hand lying flat at (x, y), fingers pointing along ang, on an arm that comes from sh over el."""
    pal = _glove()
    hand, gaps = _open_hand(ang, x, y, s, side)
    _fill(c, st, [_limb([(x, y), (lerp(x, el[0], 0.16), lerp(y, el[1], 0.16)), (lerp(x, el[0], 0.34), lerp(y, el[1], 0.34))], [21 * s, 21 * s, 24 * s], 10)] + hand,
          pal, x, y, 70 * s, 2490)
    for p0, p1 in gaps:
        st.line(c, [p0, p1], 2.6, pal.line, 0.6)
    vet_arm(c, st, sh, el, (lerp(x, el[0], 0.12), lerp(y, el[1], 0.12)), s * 0.80)


def medicine(c, x, y, s=1.0):
    """A brown medicine bottle with a dropper cap; (x, y) = ground under it."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    ellipse(c, 4, 2, 62, 10)
    c.set_source_rgba(0.1, 0.1, 0.15, 0.2)
    c.fill()
    rounded_rect(c, -46, -150, 92, 150, 16)
    g = cairo.LinearGradient(-46, 0, 46, 0)
    g.add_color_stop_rgba(0, *hexc("#a5652f"))
    g.add_color_stop_rgba(0.3, *hexc("#cd8a4c"))
    g.add_color_stop_rgba(1, *hexc("#84491f"))
    c.set_source(g)
    c.fill_preserve()
    c.set_source_rgba(*hexc("#4a2a14"))
    c.set_line_width(4)
    c.stroke()
    rounded_rect(c, -24, -196, 48, 48, 8)
    c.set_source_rgba(*hexc("#f4efe4"))
    c.fill_preserve()
    c.set_source_rgba(*hexc("#4a2a14"))
    c.stroke()
    rounded_rect(c, -46, -112, 92, 72, 4)
    c.set_source_rgba(*hexc("#fffaf0"))
    c.fill()
    for yy, w in ((-96, 60), (-80, 46), (-64, 54)):
        rounded_rect(c, -w / 2, yy, w, 6, 3)
        c.set_source_rgba(*hexc("#8fa7b0"))
        c.fill()
    c.restore()


@contextmanager
def ginger_kitten():
    """A third kitten: cream with ginger patches and amber eyes."""
    keep = {k: getattr(peaches, k) for k in ("GREY", "GREY_D", "GREY_L", "PEACH", "PEACH_D", "PEACH_L", "TONES", "IRIS", "IRIS_L")}
    peaches.GREY, peaches.GREY_D, peaches.GREY_L = hexc("#dd9a58"), hexc("#b97034"), hexc("#f0bd86")
    peaches.PEACH, peaches.PEACH_D, peaches.PEACH_L = peaches.GREY, peaches.GREY_D, peaches.GREY_L
    k = (peaches.GREY, peaches.GREY_D, peaches.GREY_L)
    peaches.TONES = {"grey": k, "peach": k, "white": keep["TONES"]["white"]}
    peaches.IRIS, peaches.IRIS_L = hexc("#c98a3a"), hexc("#f0cd86")
    try:
        yield
    finally:
        for n, v in keep.items():
            setattr(peaches, n, v)


def pen_back(c, x, y, w):
    """Her own corner: a washable bed in a little pen; (x, y) = ground in the middle, w = width."""
    for yy, col in ((-182, "#e9dcc4"), (-44, "#e9dcc4")):
        rounded_rect(c, x - w / 2 + 16, y - 60 + yy, w - 32, 15, 7)
        c.set_source_rgba(*hexc(col))
        c.fill_preserve()
        c.set_source_rgba(*hexc("#8a6f52")[:3], 0.7)
        c.set_line_width(3)
        c.stroke()
    for sx in (-1, 1):                                        # back posts, so the rails hang on something
        rounded_rect(c, x + sx * (w / 2 - 22) - 10, y - 258, 20, 236, 8)
        c.set_source_rgba(*hexc("#e9dcc4"))
        c.fill_preserve()
        c.set_source_rgba(*hexc("#8a6f52")[:3], 0.7)
        c.set_line_width(3)
        c.stroke()
    ellipse(c, x, y - 6, w * 0.45, 44)
    c.set_source_rgba(*hexc("#7fa9b5"))
    c.fill_preserve()
    c.set_source_rgba(*hexc("#3f6470"))
    c.set_line_width(4)
    c.stroke()
    ellipse(c, x, y - 12, w * 0.38, 31)
    c.set_source_rgba(*hexc("#cfe4e8"))
    c.fill()


def pen_front(c, x, y, w, h=176):
    """The low gate in front of her."""
    def bar(bx, by, bw, bh, r=8):
        rounded_rect(c, bx, by, bw, bh, r)
        c.set_source_rgba(*hexc("#f7eedd"))
        c.fill_preserve()
        c.set_source_rgba(*hexc("#8a6f52"))
        c.set_line_width(3.5)
        c.stroke()
    n = 7
    for i in range(1, n):
        bar(x - w / 2 + i * w / n - 7, y - h + 14, 14, h - 18, 6)
    bar(x - w / 2, y - h, w, 22)
    bar(x - w / 2, y - 30, w, 22)
    for sx in (-1, 1):
        bar(x + sx * w / 2 - 14, y - h - 22, 28, h + 32, 10)


def light_cone(c, x, y, tx_, ty_, r, a):
    """Soft violet light from the lamp at (x, y) onto a spot of radius r at (tx_, ty_). Paint after darkening."""
    d = math.hypot(tx_ - x, ty_ - y) or 1
    nx, ny = -(ty_ - y) / d, (tx_ - x) / d
    c.save()
    c.set_operator(cairo.OPERATOR_ADD)
    x, y = x + (tx_ - x) / d * 88, y + (ty_ - y) / d * 88      # from the edge of the lamp
    for k, al in [(1.35 - 0.11 * i, 0.048) for i in range(9)]:
        c.move_to(x + nx * 70 * k, y + ny * 70 * k)
        c.line_to(tx_ + nx * r * k, ty_ + ny * r * k)
        c.line_to(tx_ - nx * r * k, ty_ - ny * r * k)
        c.line_to(x - nx * 70 * k, y - ny * 70 * k)
        c.close_path()
        g = cairo.LinearGradient(x, y, tx_, ty_)
        g.add_color_stop_rgba(0, 0.52, 0.34, 1.0, al * a)
        g.add_color_stop_rgba(0.7, 0.42, 0.26, 0.92, al * a * 0.8)
        g.add_color_stop_rgba(1, 0.3, 0.16, 0.7, 0)
        c.set_source(g)
        c.fill()
    c.restore()
