"""CINNAMON — a young red deer (Cervus elaphus, a female calf, three months old in late summer). Gentle, alert, all legs and ears.

Must-haves (checked against ten photos of red deer calves taken on one 16 August, plus published descriptions):
  1. legs longer than the body is deep (about 0.6 of the height at the shoulder), thin below the knee and the hock
  2. front leg: elbow at the chest, the "knee" (really a wrist) bends FORWARD, a slim straight cannon below it
  3. hind leg: knee high up in the flank, the hock points BACKWARD, the cannon below it stands upright
  4. small split black hooves on slanted pasterns, two dew claws behind
  5. ears two thirds as long as the head, dark rim and back, pinkish-tan inside with white hairs; each turns on its own
  6. long wedge-shaped head, dark forehead and bridge of the nose, black wet nose, pale chin, big dark eye with a dark
     tear pit in front of it; no antlers (females have none)
  7. red-brown coat, pale spots already fading, two neat rows along the spine; greyish-tan neck; dark line down the back
  8. pale belly and inner legs, cream rump with a short red-brown tail
  9. walks near hind, near front, far hind, far front; each hoof stays down for 62% of the step; the head nods with it
 10. winter coat grey-brown, thicker, without spots

draw(c, st, x, y, s, ...) — standing, side view facing right, (x, y) = the ground under her middle. About 480 units at the shoulder.
pose: graze 0 head up .. 1 nose at the grass; groom (bool): head turned right round, nibbling at her own back (change to it in a cut);
      feet = four (dx, lift, flex) from gait() / walk() / None; nod; mouth; chew; ear, ear2 (near and far, -1..1); twitch 0..1 (a
      shiver of the skin over the shoulder); tail; blink; look; breathe; winter 0..1; spots 0..1; happy
walk(t, t0, t1, x0, x1, s) -> (x, feet, nod) — one walk from x0 to x1: planted hooves, then each foot steps back to rest
draw_head(c, st, x, y, s, ang, ...) — the head alone; head_world(...) / back_point(...) — world points for threads and tags
"""
import math

import cairo

from engine.core import TAU, Palette, clamp, ease, ellipse, hexc, lerp, mix, prog, rng, rot_pt, smooth_path

NAME = "Cinnamon"
SPECIES = "red deer"


def _pal(a, b, k):
    return Palette(mix(a.base, b.base, k), mix(a.light, b.light, k), mix(a.dark, b.dark, k), mix(a.line, b.line, k))


COAT_S = Palette("#b8713f", "#dc9f68", "#84481f", "#4a2813")
COAT_W = Palette("#8d7660", "#b5a089", "#62503f", "#33281e")
NECK_S = Palette("#bb9673", "#dcc0a0", "#8c6a4c", "#4e3826")
NECK_W = Palette("#8f7d69", "#b8a894", "#665645", "#372c22")
LEG_S = Palette("#bd8a5c", "#ddb388", "#8a5c38", "#4a2f1b")
LEG_W = Palette("#8f7558", "#b59c7e", "#654f3a", "#37291d")
FACE = Palette("#b39577", "#d6bea2", "#86694e", "#453324")
DARK = hexc("#4b3930")
CREAM = hexc("#f2e3c8")
HOOF = Palette("#3a302c", "#6c5d55", "#211a17")
NOSE = hexc("#231c1d")
EAR_IN = hexc("#c99a80")

HEAD_TIP = (129, 4)
MOUTH = (120, 24)
A, DUTY = 104.0, 0.62
GRAZE_FEET = [(-26.0, 0.0, 0.0), (64.0, 0.0, 0.0), (34.0, 0.0, 0.0), (-40.0, 0.0, 0.0)]      # front feet apart, as grazing deer stand
STRIDE = 2 * A / DUTY                     # how far she moves in one full walk cycle (units at s = 1)
# order of the feet: near hind, near front, far hind, far front
REST = (-182.0, 152.0, -140.0, 112.0)
PHASE = (0.0, 0.25, 0.5, 0.75)


# ================================================================ walking
def gait(phase, amp=1.0):
    """(dx, lift, flex) of each hoof at `phase` (in cycles). Planted hooves slide back exactly as fast as she moves."""
    out = []
    for i, p in enumerate(PHASE):
        u = (phase - p) % 1.0
        if u < DUTY:
            out.append((amp * A * (1 - 2 * u / DUTY), 0.0, 0.0))
        else:
            v = (u - DUTY) / (1 - DUTY)
            lift = (46 if i % 2 else 40) * math.sin(math.pi * v) ** 0.9
            flex = math.sin(math.pi * min(1.0, v ** 0.72)) * 1.0
            out.append((amp * A * (-1 + 2 * ease(v)), lift * amp, flex * amp))
    return out


def walk(t, t0, t1, x0, x1, s):
    """Walk from x0 to x1 (world units) between t0 and t1. Before t0 and after t1 she stands; the hooves shuffle into and
    out of the walk one after the other, so nothing slides."""
    d = abs(x1 - x0) / s
    k = prog(t, t0, t1)
    u = lerp(k, ease(k), 0.45)
    x = lerp(x0, x1, u)
    end = d / STRIDE
    ph = u * end
    feet = gait(ph)
    if t < t0:                                               # stepping into the first pose
        g = gait(0.0)
        feet = [_settle(f, prog(t, t0 - 0.75 + 0.12 * i, t0 - 0.30 + 0.12 * i), True) for i, f in enumerate(g)]
    elif t > t1:
        g = gait(end)
        feet = [_settle(f, prog(t, t1 + 0.04 + 0.17 * i, t1 + 0.42 + 0.17 * i), False) for i, f in enumerate(g)]
    going = prog(t, t0 - 0.2, t0 + 0.3) * (1 - prog(t, t1 - 0.2, t1 + 0.4))
    return x, feet, going * math.sin(ph * 2 * TAU + 0.8)


def _settle(f, k, into):
    e = ease(k)
    dx, lift, flex = f
    if into:
        return dx * e, lift * e + 22 * math.sin(math.pi * k) * (abs(dx) > 8), 0.6 * math.sin(math.pi * k) * (abs(dx) > 8) + flex * e
    return dx * (1 - e), lift * (1 - e) + 22 * math.sin(math.pi * k) * (abs(dx) > 8), flex * (1 - e) + 0.5 * math.sin(math.pi * k) * (abs(dx) > 8)


# ================================================================ geometry
def _ik(a, b, l1, l2, side):
    """The middle joint between a and b; side = +1 bends toward +x, -1 toward -x."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = max(1e-3, math.hypot(dx, dy))
    m = min(d, (l1 + l2) * 0.9995)
    ca = clamp((l1 * l1 + m * m - l2 * l2) / (2 * l1 * m), -1, 1)
    h, along_ = l1 * math.sqrt(1 - ca * ca), l1 * ca * d / m
    ux, uy = dx / d, dy / d
    nx, ny = (uy, -ux)                                       # for a leg pointing down this is +x
    return a[0] + ux * along_ + side * nx * h, a[1] + uy * along_ + side * ny * h


def _foot(rest, f):
    dx, lift, flex = f
    hx, hy = rest + dx, -lift
    vx, vy = rot_pt(13, 41, 1.05 * flex)
    return (hx, hy), (hx - vx, hy - vy), 1.05 * flex


def _front(rest, f, by):
    hoof, fet, fl = _foot(rest, f)
    dx = f[0]
    ex = rest - 8 + 0.30 * dx
    stance_f = rest + dx - 13
    ey = -42 - math.sqrt(max(1.0, 247.0 ** 2 - (stance_f - ex) ** 2)) + by * 0.5
    el = (ex, ey)
    kn = _ik(el, fet, 137, 112, 1)
    sh = (rest + 8 + 0.10 * dx, -396 + by)
    return [sh, el, kn, fet, hoof], fl


def _hind(rest, f, by):
    hoof, fet, fl = _foot(rest, f)
    dx = f[0]
    st_ = (rest + 70 + 0.50 * dx, -300 + 0.002 * dx * dx + by * 0.6)
    hk = _ik(st_, fet, 158, 122, -1)
    hip = (rest + 34 + 0.06 * dx, -402 + by)
    return [hip, st_, hk, fet, hoof], fl


def _tube(pts, wf, wb):
    """A limb outline: joint points with a front and a back half-width at each, smoothed."""
    n = len(pts)
    fr, bk = [], []
    for i, (px, py) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        nx, ny = (b[1] - a[1]) / d, -(b[0] - a[0]) / d       # +x side of a limb that points down
        fr.append((px + nx * wf[i], py + ny * wf[i]))
        bk.append((px - nx * wb[i], py - ny * wb[i]))
    return fr + bk[::-1]


def _mid(p, q, k):
    return lerp(p[0], q[0], k), lerp(p[1], q[1], k)


def _front_path(j):
    sh, el, kn, fe, hf = j
    co = _mid(fe, hf, 0.60)
    pts = [sh, el, _mid(el, kn, 0.5), _mid(el, kn, 0.86), kn, _mid(kn, fe, 0.22), _mid(kn, fe, 0.65), fe, co]
    out = _tube(pts, (46, 35, 22, 16.5, 17.5, 13, 10.5, 12.5, 12), (50, 33, 20, 15.5, 15.5, 12.5, 11, 14.5, 11))
    return lambda cc: smooth_path(cc, out, closed=True)


def _hind_path(j):
    """Thigh and leg in one outline. The back of the thigh runs from the seat straight down to the hock."""
    hp, sf, hk, fe, hf = j
    co = _mid(fe, hf, 0.60)
    low = [_mid(sf, hk, 0.5), _mid(sf, hk, 0.84), hk, _mid(hk, fe, 0.20), _mid(hk, fe, 0.65), fe, co]
    out = _tube([sf] + low, (46, 26, 17.5, 16.5, 14, 11, 12.5, 12), (60, 34, 17, 22, 15, 11.5, 14.5, 11))[1:-1]
    seat = hp[0] - 70
    front = [(hp[0] + 64, hp[1] - 24), (lerp(hp[0] + 92, sf[0] + 50, 0.7), sf[1] - 46), (sf[0] + 42, sf[1] + 2)]
    back = [(lerp(seat - 4, sf[0] - 66, 0.45), sf[1] - 4), (seat - 6, hp[1] + 38), (seat + 2, hp[1] - 10), (seat + 40, hp[1] - 44)]
    pts = front + out + back
    return lambda cc: smooth_path(cc, pts, closed=True)


def _hoof(c, st, j, fl, seed, far=False):
    """Two slim pointed toes and the dew claws, turned with the pastern."""
    fe, hf = j[3], j[4]
    c.save()
    c.translate(*hf)
    c.rotate(fl)
    st.ellipse(c, -21, -33, 4.5, 7, 0.5, HOOF, seed=seed + 2)
    if not far:                                              # the second toe, half behind the first
        c.save()
        c.translate(8, -1)
        st.part(c, _toe, HOOF, 0, -8, 14, seed=seed + 1)
        c.restore()
    st.part(c, _toe, HOOF, 0, -8, 16, seed=seed)
    c.restore()


def _toe(cc):
    cc.move_to(-15, -19)
    cc.curve_to(-6, -23, 3, -22, 8, -18)
    cc.curve_to(15, -11, 21, -4, 23, 0)
    cc.line_to(-15, 0)
    cc.curve_to(-18, -6, -18, -13, -15, -19)
    cc.close_path()


def _trunk(cc, b, by, tw=0.0, t=0.0, winter=0.0):
    w = 8 * winter
    j = [5 * tw * math.sin(t * 46 + i * 1.9) for i in range(4)]
    smooth_path(cc, [(-206, -440 + by), (-176, -478 + by), (-120, -488 + by - w * .3), (-40, -474 + by + j[0] * .4), (40, -470 + by + j[1]),
                     (108, -484 + by + j[2]), (164, -472 + by), (204, -408 + by), (205, -354 + by), (172, -296 + by + w), (110, -272 + by * .6 + w + b),
                     (20, -268 + by * .5 + w + b * 1.4), (-60, -284 + by * .5 + w + b), (-120, -330 + by), (-176, -360 + by), (-216, -400 + by)],
                closed=True)


# ---------------------------------------------------------------- head and neck placement
def head_pose(graze=0.0, nod=0.0, groom=False, by=0.0):
    """Skull centre, muzzle angle and whether the head is flipped (looking back along her body)."""
    if groom:
        return 108 + 5 * nod, -556 + 7 * nod + by, 0.56 + 0.10 * nod, True
    k = ease(graze)
    hx = lerp(256, 318, k) + 46 * math.sin(math.pi * k)
    hy = lerp(-604, -126, k)
    return hx + 5 * nod, hy + 9 * nod + by * (1 - k), lerp(0.36, 1.12, k) + 0.05 * nod, False


def head_world(x, y, s, graze=0.0, nod=0.0, p=(0.0, 0.0), groom=False):
    hx, hy, ha, fl = head_pose(graze, nod, groom)
    px, py = rot_pt(p[0], p[1], ha)
    return x + (hx + (-px if fl else px)) * s, y + (hy + py) * s


def back_point(x, y, s, u=0.5):
    """A point on her upper back: u 0 at the rump .. 1 at the shoulder."""
    return x + lerp(-120, 112, u) * s, y + lerp(-452, -448, u) * s


def _neck(hx, hy, ha, fl, k, groom, by, winter):
    """Edges (top, front) of the neck from the shoulders to the back of the skull."""
    if groom:
        b, ctl, e = (122, -352 + by), (280, -506 + by), (hx + 6, hy + 2)
        wa, wb, fl0, fl1 = 68, 41, 10, 0
    else:
        ex, ey = rot_pt(-6, 2, ha)
        e = (hx + ex, hy + ey)
        b = (lerp(104, 120, k), lerp(-372, -386, k) + by)
        ctl = ((b[0] + e[0]) / 2 + lerp(34, 52, k), (b[1] + e[1]) / 2 + lerp(46, -44, k))
        wa, wb, fl0, fl1 = 84, 39, lerp(36, 8, k), 4
    wa, wb = wa + 5 * winter, wb + 7 * winter
    top, front, n = [], [], 34
    for i in range(n + 1):
        u = i / n
        px = (1 - u) ** 2 * b[0] + 2 * u * (1 - u) * ctl[0] + u * u * e[0]
        py = (1 - u) ** 2 * b[1] + 2 * u * (1 - u) * ctl[1] + u * u * e[1]
        dx = 2 * (1 - u) * (ctl[0] - b[0]) + 2 * u * (e[0] - ctl[0])
        dy = 2 * (1 - u) * (ctl[1] - b[1]) + 2 * u * (e[1] - ctl[1])
        d = math.hypot(dx, dy) or 1
        w = lerp(wa, wb, 1 - (1 - u) ** 1.7)
        tq = 1.0
        tp, fr_ = (tq, 1 - 0.75 * max(0.0, (u - 0.86) / 0.14) ** 2) if not groom else (1 - 0.5 * max(0.0, (u - 0.88) / 0.12) ** 2,) * 2
        rnd = math.sqrt(max(0.0, 1 - max(0.0, 1 - u / 0.10) ** 2))        # a round end inside the shoulders, never a corner
        top.append((px + dy / d * (w * tp + fl0 * (1 - u) ** 2.6) * rnd, py - dx / d * (w * tp + fl0 * (1 - u) ** 2.6) * rnd))
        front.append((px - dy / d * (w * fr_ + fl1 * (1 - u) ** 2) * rnd, py + dx / d * (w * fr_ + fl1 * (1 - u) ** 2) * rnd))
    if not groom:                                            # the nape runs in one sweep up to the poll, between the ears
        m = int(n * 0.66)
        p0, p1 = top[m - 1], top[m]
        tx, ty = rot_pt(-26, -40, ha)
        end = (hx + tx, hy + ty)
        d = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) or 1
        ln = math.dist(p1, end) * 0.55
        q = (p1[0] + (p1[0] - p0[0]) / d * ln, p1[1] + (p1[1] - p0[1]) / d * ln)
        for i in range(m, n + 1):
            v = (i - m) / (n - m)
            top[i] = tuple((1 - v) ** 2 * p1[a] + 2 * v * (1 - v) * q[a] + v * v * end[a] for a in (0, 1))
    return top, front


def _poly(cc, top, front):
    cc.move_to(*top[0])
    for q in top[1:] + front[::-1]:
        cc.line_to(*q)
    cc.close_path()


# ================================================================ head
def _skull(cc):
    smooth_path(cc, [(-40, -20), (-24, -42), (4, -46), (32, -38), (62, -25), (94, -15), (116, -13), (129, -4), (130, 8), (122, 18), (112, 27),
                     (96, 30), (66, 31), (34, 41), (2, 49), (-26, 42), (-42, 14)], closed=True)


def _jaw(cc):
    smooth_path(cc, [(-2, -6), (44, -10), (82, -7), (97, -2), (96, 8), (84, 12), (44, 11), (4, 9)], closed=True)


def _ear_path(cc):
    """Leaf shape along +x: a narrow tube at the base, widest before the middle, a pointed tip."""
    cc.move_to(-4, -11)
    cc.curve_to(14, -26, 44, -34, 70, -25)
    cc.curve_to(90, -17, 103, -5, 110, 4)
    cc.curve_to(94, 14, 66, 25, 40, 23)
    cc.curve_to(22, 22, 8, 16, -4, 11)
    cc.close_path()


def _ear(c, st, pal, seed, inner=True):
    _ear_path(c)
    c.set_source_rgba(*pal.base)
    c.fill()
    st.part(c, _ear_path, pal, 50, 0, 52, seed=seed)
    c.save()
    _ear_path(c)
    c.clip()
    if inner:
        smooth_path(c, [(8, 2), (26, -17), (58, -20), (84, -9), (97, 2), (74, 12), (42, 16), (18, 11)], closed=True)
        c.set_source_rgba(*EAR_IN)
        c.fill()
        g = cairo.LinearGradient(0, -20, 0, 20)
        g.add_color_stop_rgba(0, *DARK[:3], 0.55)
        g.add_color_stop_rgba(0.6, *DARK[:3], 0.0)
        smooth_path(c, [(8, 2), (26, -17), (58, -20), (84, -9), (97, 2), (74, 12), (42, 16), (18, 11)], closed=True)
        c.set_source(g)
        c.fill()
        r = rng(seed)
        for _ in range(26):                                  # white hairs growing out of the base and the lower rim
            x0, y0 = r.uniform(2, 46), r.uniform(3, 17)
            ln = r.uniform(16, 34)
            c.move_to(x0, y0)
            c.curve_to(x0 + ln * 0.4, y0 - 5, x0 + ln * 0.7, y0 - 9, x0 + ln, y0 - r.uniform(6, 16))
            c.set_source_rgba(1, 0.97, 0.9, 0.6)
            c.set_line_width(1.4)
            c.stroke()
    else:
        r = rng(seed)
        for _ in range(34):
            x0, y0 = r.uniform(0, 96), r.uniform(-24, 20)
            st.line(c, [(x0, y0), (x0 + 11, y0 + r.uniform(-1, 2))], 1.5, pal.line, 0.22)
    c.restore()
    c.move_to(86, -18)                                       # the dark tip
    c.curve_to(98, -10, 104, -3, 110, 4)
    c.curve_to(104, 9, 96, 12, 88, 15)
    c.set_source_rgba(*DARK[:3], 0.6)
    c.set_line_width(5)
    c.stroke()


def draw_head(c, st, x, y, s=1.0, ang=0.36, flip=False, winter=0.0, mouth=0.0, chew=0.0, ear=0.0, ear2=0.0, blink=False, happy=0.5,
              look=(0.0, 0.0), alpha=1.0, joined=None):
    face = _pal(FACE, NECK_W, 0.6 * winter)
    back = Palette(mix(face.base, DARK, 0.42), mix(face.light, DARK, 0.3), mix(face.dark, DARK, 0.5), face.line)
    c.save()
    c.translate(x, y)
    c.scale(-s if flip else s, s)
    c.rotate(ang)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.save()                                                 # far ear
    c.translate(-12, -36)
    c.rotate(-1.92 - ang * 0.5 + 0.42 * ear2)
    c.scale(0.92, 0.80)
    _ear(c, st, back, 3011, inner=False)
    c.restore()
    jaw = 0.34 * mouth + 0.11 * max(0.0, math.sin(chew)) ** 2
    slide = 3.0 * math.cos(chew) if chew else 0.0
    c.save()                                                 # lower jaw
    c.translate(20 + slide, 21)
    c.rotate(jaw)
    if jaw > 0.05:
        c.move_to(20, -4)
        c.line_to(94, -14)
        c.line_to(94, 4)
        c.close_path()
        c.set_source_rgba(*hexc("#6a2f35"))
        c.fill()
    jp = Palette(CREAM, "#fff6e4", "#c9b291", face.line)
    _jaw(c)
    c.set_source_rgba(*jp.base)
    c.fill()
    st.part(c, _jaw, jp, 48, 2, 46, seed=3012)
    c.restore()
    if joined:                                               # on the body: the cheek melts into the neck, no line round the back
        c.push_group()
        _skull(c)
        c.set_source_rgba(*face.base)
        c.fill()
        st.fill_only(c, _skull, face, 40, -2, 84, seed=3013)
        c.save()
        _skull(c)
        c.clip()
        st.outline(c, _skull, face, 40, -2, 84, seed=3013)
        c.restore()
        g_ = c.pop_group()
        m_ = cairo.LinearGradient(-42, 6, 2, -4)
        m_.add_color_stop_rgba(0, 0, 0, 0, 0)
        m_.add_color_stop_rgba(0.25, 0, 0, 0, 0.0)
        m_.add_color_stop_rgba(1, 0, 0, 0, 1)
        c.set_source(g_)
        c.mask(m_)
        st.line(c, [(-12, 44), (6, 46), (24, 42), (40, 36)], 2.6, face.line, 0.7)      # the corner of the jaw
    else:
        _skull(c)
        c.set_source_rgba(*face.base)
        c.fill()
        st.part(c, _skull, face, 40, -2, 84, seed=3013)
    c.save()
    _skull(c)
    c.clip()
    for w_, a in ((30, 0.22), (20, 0.30), (11, 0.34)):       # dark forehead and bridge of the nose, soft below
        smooth_path(c, [(-34, -40), (-4, -50), (30, -41), (64, -27), (98, -16), (124, -10)])
        c.set_source_rgba(*DARK[:3], a)
        c.set_line_width(w_ * 1.7)
        c.stroke()
    for cx_, cy_, rx, ry, col, a in ((2, 34, 46, 20, CREAM, 0.50), (70, 28, 48, 10, CREAM, 0.75), (34, -8, 30, 20, CREAM, 0.36),
                                     (-30, 8, 26, 34, NECK_S.light, 0.0 if joined else 0.35)):
        g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
        g.add_color_stop_rgba(0, *col[:3], a)
        g.add_color_stop_rgba(1, *col[:3], 0)
        c.save()
        c.translate(cx_, cy_)
        c.scale(rx, ry)
        c.set_source(g)
        c.paint()
        c.restore()
    r = rng(3014)
    for _ in range(150):                                     # short fur, lying back from the nose
        px, py = r.uniform(-40, 112), r.uniform(-46, 44)
        st.line(c, [(px, py), (px - 8, py + r.uniform(-1.5, 3.5))], 1.3, face.line if r.random() < 0.6 else CREAM, 0.16)
    smooth_path(c, [(104, -22), (134, -14), (138, 12), (124, 17), (112, 10), (106, -2)], closed=True)      # the muzzle darkens
    g = cairo.RadialGradient(128, 0, 4, 122, 0, 32)
    g.add_color_stop_rgba(0, *NOSE[:3], 0.95)
    g.add_color_stop_rgba(0.55, *NOSE[:3], 0.75)
    g.add_color_stop_rgba(1, *NOSE[:3], 0)
    c.set_source(g)
    c.fill()
    c.restore()
    # wet nose: pad, nostril, highlight
    smooth_path(c, [(110, -13), (122, -12), (131, -4), (131, 7), (122, 10), (113, 2)], closed=True)
    c.set_source_rgba(*NOSE)
    c.fill()
    ellipse(c, 120, -8, 6.5, 2.6, 0.30)
    c.set_source_rgba(0.86, 0.92, 1.0, 0.75)
    c.fill()
    c.move_to(114, -1)
    c.curve_to(117, -6, 124, -4, 124, 2)
    c.set_source_rgba(0.05, 0.03, 0.04, 1)
    c.set_line_width(3.4)
    c.stroke()
    c.move_to(125, 13)                                       # mouth line
    c.curve_to(114, 22, 98, 23, 84, 21 - 4 * happy)
    if st.faces:
        c.curve_to(79, 20 - 5 * happy, 76, 18 - 6 * happy, 74, 15 - 7 * happy)
    c.set_source_rgba(*hexc("#3a2720")[:3], 0.9)
    c.set_line_width(2.8)
    c.stroke()
    for k in range(5):                                       # a few whiskers
        c.move_to(108 - 5 * k, 15 + 2 * k)
        c.curve_to(116 - 5 * k, 26 + 2 * k, 120 - 6 * k, 34 + 2 * k, 118 - 8 * k, 42 + k)
        c.set_source_rgba(*hexc("#3a2a20")[:3], 0.35)
        c.set_line_width(1.0)
        c.stroke()
    # tear pit, eye
    c.move_to(50, -1)
    c.curve_to(56, 4, 62, 8, 68, 10)
    c.set_source_rgba(*DARK[:3], 0.75)
    c.set_line_width(4.0)
    c.stroke()
    ex, ey = 31, -10
    smooth_path(c, [(ex - 19, ey - 1), (ex - 8, ey - 15), (ex + 9, ey - 14), (ex + 21, ey + 6), (ex + 6, ey + 14), (ex - 11, ey + 12)], closed=True)
    c.set_source_rgba(*DARK[:3], 0.40)
    c.fill()
    if st.faces:
        st.blush(c, 26, 22, 14, 0.26)
    st.eye(c, ex, ey, 13.2, 0.1 if blink else 1.0, look, iris=hexc("#3a2416") if st.realistic else None)
    if st.faces and not blink:
        c.move_to(ex - 14, ey - 2)                           # upper lid and lashes
        c.curve_to(ex - 9, ey - 18, ex + 8, ey - 18, ex + 13, ey - 5)
        c.set_source_rgba(*hexc("#1c1210"))
        c.set_line_width(3.2)
        c.stroke()
        for k in range(4):
            a = -2.75 + k * 0.33
            st.line(c, [(ex + math.cos(a) * 14, ey + math.sin(a) * 15), (ex + math.cos(a) * 21, ey + math.sin(a) * 22)], 2.0, hexc("#1c1210"), 0.9)
    c.save()                                                 # near ear
    c.translate(-27, -26)
    c.rotate(-2.62 - ang * 0.45 + 0.55 * ear)
    _ear(c, st, back, 3015, inner=True)
    c.restore()
    for k in range(7):                                       # fur where the ear joins
        st.line(c, [(-20 - k * 2.6, -31 + k * 2.6), (-30 - k * 2.4, -34 + k * 3.2)], 3.0, face.base, 0.9)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


# ================================================================ whole animal
def _spots():
    r = rng(3030)
    out = []
    for row, (y0, n, x0, x1) in enumerate(((-468, 15, -190, 150), (-450, 14, -186, 146))):      # two neat rows by the spine
        for i in range(n):
            x = lerp(x0, x1, (i + 0.5 * row) / n)
            out.append((x, y0 + (7 if abs(x) < 70 else 0) + r.uniform(-3, 3), r.uniform(6.5, 8.5), 0.95))
    tries = 0
    while len(out) < 92 and tries < 4000:
        tries += 1
        x, y = r.uniform(-196, 158), r.uniform(-434, -322)
        if all(math.hypot(x - q[0], (y - q[1]) * 1.3) > 25 for q in out):
            out.append((x, y, r.uniform(5.5, 9), lerp(0.9, 0.45, (y + 434) / 112)))
    return out


SPOTS = _spots()


def _glow(c, cx, cy, rx, ry, col, a, rot=0.0):
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
    g.add_color_stop_rgba(0, *col[:3], a)
    g.add_color_stop_rgba(0.55, *col[:3], a * 0.55)
    g.add_color_stop_rgba(1, *col[:3], 0)
    c.save()
    c.translate(cx, cy)
    c.rotate(rot)
    c.scale(rx, ry)
    c.arc(0, 0, 1, 0, TAU)
    c.set_source(g)
    c.fill()
    c.restore()


def draw(c, st, x, y, s, graze=0.0, groom=False, feet=None, nod=0.0, mouth=0.0, chew=0.0, ear=0.0, ear2=0.0, twitch=0.0, tail=0.0, t=0.0,
         blink=False, happy=0.5, look=(0.0, 0.0), breathe=0.0, winter=0.0, spots=0.75, alpha=1.0, shadow=True, flip=False):
    coat, neck, legp = _pal(COAT_S, COAT_W, winter), _pal(NECK_S, NECK_W, winter), _pal(LEG_S, LEG_W, winter)
    far = Palette(mix(legp.base, legp.dark, 0.55), mix(legp.light, legp.dark, 0.5), legp.dark, legp.line)
    feet = feet or [(0.0, 0.0, 0.0)] * 4
    by = -3.5 * abs(nod) + 8 * ease(graze) * 0.5
    k = ease(graze)
    hx, hy, ha, hf = head_pose(graze, nod, groom, by)
    c.save()
    c.translate(x, y)
    c.scale(-s if flip else s, s)
    if shadow:
        st.shadow(c, 0, 2, 260, 20, 0.26)
        for i in range(4):
            if feet[i][1] < 12:
                st.shadow(c, REST[i] + feet[i][0] + 2, 1, 40, 7, 0.28)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    # ---- far legs
    for i, fn, pf, sd in ((2, _hind, _hind_path, 3040), (3, _front, _front_path, 3044)):
        j, fl = fn(REST[i], feet[i], by)
        p = pf(j)
        _hoof(c, st, j, fl, sd + 1, far=True)
        st.silhouette(c, [p], far, REST[i], -170, 110, seed=sd)
        p(c)
        c.set_source_rgba(*far.base[:3], 0.5)
        c.fill()
        c.save()
        p(c)
        c.clip()
        _glow(c, j[3][0], j[3][1] + 10, 26, 46, DARK, 0.45)
        _glow(c, REST[i], -300, 110, 90, DARK, 0.35)
        c.restore()
    jh, flh = _hind(REST[0], feet[0], by)
    jf, flf = _front(REST[1], feet[1], by)
    top, front = _neck(hx, hy, ha, hf, k, groom, by, winter)
    # ---- tail: short, hangs over the cream rump
    tw = 0.25 * math.sin(tail) + 0.10

    def tail_path(cc):
        smooth_path(cc, [(10, -12), (-8, -10), (-20, 10), (-24, 38), (-17, 58), (-7, 50), (1, 28), (12, 8)], closed=True)
    ph, pf = _hind_path(jh), _front_path(jf)
    trunk = lambda cc: _trunk(cc, 3 * breathe, by, twitch, t, winter)
    neckp = lambda cc: _poly(cc, top, front)
    _hoof(c, st, jh, flh, 3050)
    _hoof(c, st, jf, flf, 3054)
    def skull_w(cc):                                        # her skull in body coordinates: one outline from nape to nose
        cc.save()
        cc.translate(hx, hy)
        cc.scale(-1 if hf else 1, 1)
        cc.rotate(ha)
        _skull(cc)
        cc.restore()
    paths = [trunk, neckp, ph, pf, skull_w]
    for p in paths:
        p(c)
        c.set_source_rgba(*coat.base)
        c.fill()
    st.silhouette(c, paths, coat, -10, -330, 260, seed=3060)

    # ---- markings, clipped to the union of the body shapes
    c.push_group()
    for p in paths:
        p(c)
        c.set_source_rgba(1, 1, 1, 1)
        c.fill()
    mask = c.pop_group()
    c.push_group()
    c.save()                                                 # paler legs, darker toward the hoof
    for p, j in ((ph, jh), (pf, jf)):
        c.save()
        p(c)
        c.clip()
        g = cairo.LinearGradient(0, -352, 0, -250)
        g.add_color_stop_rgba(0, *legp.base[:3], 0)
        g.add_color_stop_rgba(1, *legp.base[:3], 0.92)
        c.set_source(g)
        c.paint()
        _glow(c, j[3][0] + 4, j[3][1] + 22, 30, 44, DARK, 0.50)
        jx, jy = j[2]
        _glow(c, jx + (9 if p is pf else 8), jy - 4, 20, 34, CREAM, 0.30)
        _glow(c, jx - (12 if p is pf else 18), jy + 10, 12, 60, legp.dark, 0.40)
        c.restore()
    c.restore()
    for i in range(5, len(front) - 1, 3):                    # greyish-tan neck, strongest along the throat
        u = i / len(front)
        _glow(c, *_mid(top[i], front[i], 0.60), 78 - 24 * u, 78 - 24 * u, neck.base, 0.44 * min(1, 0.1 + 1.7 * u))
        _glow(c, *_mid(top[i], front[i], 0.92), 46, 46, neck.light, 0.34 * min(1, 2 * u))
    c.save()
    trunk(c)
    c.clip()
    _glow(c, -14, -262 + by * .5, 176, 46, CREAM, 0.95)       # pale belly
    c.restore()
    _glow(c, 192, -344 + by, 46, 74, neck.light, 0.45)       # chest
    _glow(c, -226, -372 + by, 46, 78, CREAM, 1.0)            # cream rump
    _glow(c, -224, -330 + by, 34, 70, CREAM, 0.9)
    _glow(c, -60, -330 + by, 60, 100, coat.dark, 0.42, 0.35)  # hollow of the flank, in front of the thigh
    _glow(c, 62, -336 + by, 34, 84, coat.dark, 0.36, -0.2)   # behind the shoulder
    _glow(c, -134, -420 + by, 74, 54, coat.light, 0.42)      # round of the haunch
    _glow(c, 122, -410 + by, 46, 66, coat.light, 0.34)       # shoulder
    _glow(c, 0, -440 + by, 120, 26, coat.light, 0.28)
    if spots > 0:
        r = rng(3031)
        for sx, sy, q, a in SPOTS:
            dxs = 4 * twitch * math.sin(t * 46 + sx * 0.05) if sx > 0 else 0
            _glow(c, sx + dxs, sy + by, q * 1.15, q * 0.85, CREAM, 0.75 * a * spots, -0.35)
            for m in range(6):                               # each spot is a tuft of pale hairs, not a printed dot
                ox, oy = r.uniform(-q * 0.7, q * 0.7), r.uniform(-q * 0.55, q * 0.55)
                c.move_to(sx + ox + q * 0.35 + dxs, sy + oy - q * 0.2 + by)
                c.line_to(sx + ox - q * 0.5 + dxs, sy + oy + q * 0.3 + by)
                c.set_source_rgba(*CREAM[:3], 0.55 * a * spots)
                c.set_line_width(q * 0.34)
                c.stroke()
    r = rng(3032)
    for _ in range(int(560 + 200 * winter)):                 # coat hairs, lying back and down
        px, py = r.uniform(-232, 206), r.uniform(-488, -262)
        ln = r.uniform(9, 17) * lerp(1.0, 1.35, winter)
        o = 3 * twitch * math.sin(t * 46 + px * 0.06) if px > 0 else 0
        q = r.random()
        st.line(c, [(px + o, py + by), (px - ln + o, py + ln * 0.55 + by)], 1.5, coat.line if q < 0.5 else coat.light, 0.17 if q < 0.5 else 0.28)
    for i in range(170):                                     # neck hairs follow the neck
        u, v = r.uniform(0.28, 1), r.random()
        a_ = int(u * (len(top) - 2))
        p0, p1 = _mid(top[a_ + 1], front[a_ + 1], v), _mid(top[a_], front[a_], v)
        d = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) or 1
        st.line(c, [p0, (p0[0] + (p1[0] - p0[0]) / d * 13, p0[1] + (p1[1] - p0[1]) / d * 13)], 1.5, neck.line if i % 2 else neck.light, 0.20)
    # the dark line from the poll down the neck and along the back
    spine = [(_mid(top[i], front[i], 0.03)) for i in range(int(len(top) * 0.80), 14, -3)]
    if groom:
        spine = []
    if k > 0.5 and not groom:
        spine += [(176, -456 + by)]
    spine += [(116, -478 + by), (40, -466 + by), (-40, -470 + by), (-120, -483 + by), (-178, -472 + by)]
    for w_, a in ((20, 0.14), (11, 0.22), (6, 0.22)):
        smooth_path(c, spine)
        c.set_source_rgba(*DARK[:3], a)
        c.set_line_width(w_)
        c.stroke()
    # ---- contour lines that give the limbs their form
    for pts, a in (([_mid(jh[0], jh[1], 0.35), (jh[1][0] + 40, jh[1][1] - 22), (jh[1][0] + 38, jh[1][1] + 18)], 0.50),
                   ([(jf[1][0] - 46, jf[1][1] - 66), (jf[1][0] - 38, jf[1][1] - 24), (jf[1][0] - 26, jf[1][1] + 10)], 0.42)):
        if pts[0][0] < -100:
            pts = [(jh[1][0] + 24, jh[1][1] - 82), (jh[1][0] + 47, jh[1][1] - 34), (jh[1][0] + 40, jh[1][1] + 10), (jh[1][0] + 18, jh[1][1] + 44)]
        smooth_path(c, pts)
        c.set_source_rgba(*coat.line[:3], a)
        c.set_line_width(2.6)
        c.stroke()
    marks = c.pop_group()
    c.save()
    c.set_source(marks)
    c.mask(mask)
    c.restore()
    c.save()
    c.translate(-211, -436 + by)
    c.rotate(tw)
    tail_path(c)
    c.set_source_rgba(*coat.base)
    c.fill()
    st.part(c, tail_path, coat, -8, 20, 34, seed=3062)
    c.restore()
    draw_head(c, st, hx, hy, 1.0, ha, hf, winter, mouth, chew, ear, ear2, blink, happy, look, joined=neck)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()
