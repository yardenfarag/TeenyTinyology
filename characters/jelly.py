"""JELLY - the garden slug, "it" (a Spanish slug, *Arion vulgaris*; slugs are male and female at once). Rusty orange-brown,
soft and shiny, with dark tentacles. Easy-going, eats anything, never in a hurry.

Must-haves, from photos of Arion vulgaris and the John Innes Centre's slug guide:
  1. a long, low, boneless body, about six times as long as it is high when it glides, 6 to 15 cm long;
  2. the mantle: a smooth, finely grained saddle over the front third, its rounded back edge lying on top of the body;
  3. the breathing hole on the RIGHT side of the mantle, in its front half, close to the lower edge (so we see it whenever
     Jelly faces the viewer's right);
  4. behind the mantle, long keel-like wrinkles (tubercles) running in rows towards the tail;
  5. a foot fringe, paler orange with fine dark lines across it, all along the bottom and round the tail;
  6. two long upper tentacles with the eyes at the tips, two short lower ones near the mouth, all dark brown;
  7. no legs: it glides on slime, small waves run forward along the foot; a wet sheen and a shining trail behind it;
  8. when bothered it pulls the tentacles and head in and humps up into a short dome.

draw(c, st, x, y, s, ...) - side view facing right, (x, y) = the ground under the middle of the body, about 470 units long.
pose: phase (time: foot waves, tentacle sway), stretch (-1 short .. 1 long), hump 0..1 (contracted dome), lift 0..1 (head raised),
      down 0..1 (head lowered to eat), munch -1..1, tent 0..1, pore 0..1, blink, look, happy, ang, face, pal,
      inside(c) = callback drawn in local units inside the see-through body (xray 0..1)
trail(c, pts, a, w, t) - the shining slime trail along world points.   head_world / pore_world - world points.
JUV = the striped young slug's palette (the next slug in the story).
"""
import math

import cairo

from engine.core import TAU, Palette, clamp, ellipse, hexc, lerp, mix, rng, rot_pt, smooth_path

NAME = "Jelly"
SPECIES = "Spanish slug"
BODY = Palette("#c9652a", "#f2a662", "#84401a", "#4a220c")
JUV = Palette("#a9793f", "#dbb27a", "#6b4820", "#3d2810")
DARK = Palette("#5d3320", "#8d5a3e", "#3a1d10", "#241009")
FACE = hexc("#4a1d0c")
LEN = 470.0


def _pose(stretch, hump, lift, down, phase):
    L = LEN * (1 + 0.13 * stretch) * lerp(1, 0.50, hump)
    H = (1 - 0.10 * stretch) * lerp(1, 1.62, hump)
    return L, H, lift * (1 - hump), down * (1 - hump)


# top line of the body: share of the length from the tail -> height
PROF = [(0.0, 5), (0.045, 23), (0.12, 42), (0.24, 60), (0.38, 72), (0.52, 79), (0.62, 83), (0.72, 80), (0.80, 71), (0.87, 60), (0.93, 53), (0.975, 44), (1.0, 24)]


def _cr(tab, u):
    """Smooth curve through the profile points (cubic, with the slope at each point taken from its neighbours)."""
    n = len(tab)
    sl = [(tab[min(n - 1, i + 1)][1] - tab[max(0, i - 1)][1]) / (tab[min(n - 1, i + 1)][0] - tab[max(0, i - 1)][0]) for i in range(n)]
    for i in range(n - 1):
        (a, p), (b, q) = tab[i], tab[i + 1]
        if u <= b:
            h = b - a
            k = max(0.0, (u - a) / h)
            k2, k3 = k * k, k * k * k
            return (2 * k3 - 3 * k2 + 1) * p + (k3 - 2 * k2 + k) * h * sl[i] + (3 * k2 - 2 * k3) * q + (k3 - k2) * h * sl[i + 1]
    return tab[-1][1]


def _dome(u):
    return 84 * math.sin(math.pi * clamp(0.03 + 0.94 * u)) ** 0.62


class _Geo:
    def __init__(self, stretch, hump, lift, down, phase):
        self.L, self.H, self.lift, self.down = _pose(stretch, hump, lift, down, phase)
        self.hump, self.phase = hump, phase

    def rise(self, u):
        """How much the front end is raised (or lowered) off the straight line."""
        k = clamp((u - 0.70) / 0.30)
        return (70 * self.lift - 7 * self.down) * k * k

    def x(self, u):
        return (u - 0.5) * self.L - 26 * self.lift * clamp((u - 0.7) / 0.3) ** 2

    def top(self, u):
        h = lerp(_cr(PROF, u), _dome(u), self.hump) * self.H
        h *= 1 + 0.018 * math.sin(u * 15 - self.phase * 2.0)
        h *= 1 - 0.20 * self.down * clamp((u - 0.75) / 0.25)
        return -h - self.rise(u)

    def bot(self, u):
        return -self.rise(u) * 0.97

    def at(self, u, k):
        """k = 0 on the ground, 1 on the back."""
        return self.x(u), lerp(self.bot(u), self.top(u), k)


def _body(g):
    n = 44

    def path(cc):
        cc.move_to(g.x(0.0) - 4, -3)
        for i in range(1, n + 1):
            u = i / n
            cc.line_to(g.x(u), g.top(u))
        ex, ey0, ey1 = g.x(1.0), g.top(1.0), g.bot(1.0)
        cc.curve_to(ex + 13, ey0 + 5, ex + 13, ey1 - 4, ex - 6, ey1)
        for i in range(n, 0, -1):
            u = i / n
            cc.line_to(g.x(u), g.bot(u))
        cc.close_path()
    return path


def _dense(pts, n=8):
    out = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        for j in range(n):
            t = j / n
            out.append(tuple(0.5 * (2 * p1[q] + (p2[q] - p0[q]) * t + (2 * p0[q] - 5 * p1[q] + 4 * p2[q] - p3[q]) * t * t +
                                    (3 * p1[q] - p0[q] - 3 * p2[q] + p3[q]) * t ** 3) for q in (0, 1)))
    return out + [pts[-1]]


def _mantle(g):
    """The saddle: round at the back, narrowing over the neck."""
    u0, u1 = lerp(0.545, 0.36, g.hump), lerp(0.885, 0.95, g.hump)

    def path(cc):
        pts = []
        for i in range(17):
            u = lerp(u0 + 0.035, u1, i / 16)
            x, y = g.at(u, 1.0)
            pts.append((x, y - 1.5))
        x1, y1 = g.at(u1 + 0.012, 0.80)
        pts += [(x1 + 4, y1), g.at(u1 - 0.004, 0.46)]
        for i in range(1, 8):
            u = lerp(u1 - 0.02, u0 + 0.045, i / 8)
            pts.append(g.at(u, lerp(0.40, 0.33, math.sin(math.pi * i / 8))))
        pts += [g.at(u0 + 0.012, 0.47), g.at(u0, 0.72), g.at(u0 + 0.012, 0.93)]
        smooth_path(cc, pts, closed=True)
    return path, u0, u1


def _tentacle(c, st, base, ang, length, w0, w1, sway, pal, eye=0.0, blink=False, look=(0, 0), bend=0.25):
    if length < 4:
        return base
    bx, by = base
    n, pts = 9, []
    a, x, y = ang, bx, by
    for i in range(n + 1):
        u = i / n
        pts.append((x, y, lerp(w0, w1, u ** 0.8)))
        a = ang + (bend * (u - 0.35)) + sway * u * u
        x += math.cos(a) * length / n
        y += math.sin(a) * length / n
    lf, rt = [], []
    for i, (px, py, w) in enumerate(pts):
        q0, q1 = pts[max(0, i - 1)], pts[min(n, i + 1)]
        d = math.hypot(q1[0] - q0[0], q1[1] - q0[1]) or 1
        nx, ny = -(q1[1] - q0[1]) / d, (q1[0] - q0[0]) / d
        lf.append((px + nx * w / 2, py + ny * w / 2))
        rt.append((px - nx * w / 2, py - ny * w / 2))
    tip = pts[-1][:2]

    def stalk(cc):
        smooth_path(cc, lf + rt[::-1], closed=True)
    er = max(w1 * 0.62, eye * 1.22)
    bulb = lambda cc: ellipse(cc, tip[0], tip[1], er, er * 0.98)
    for p in (stalk, bulb):
        p(c)
        c.set_source_rgba(*pal.base)
        c.fill()
    st.silhouette(c, [stalk, bulb], pal, (bx + tip[0]) / 2, (by + tip[1]) / 2, max(20, length * 0.6), seed=2701)
    c.move_to(*pts[1][:2])
    c.line_to(*pts[-2][:2])
    c.set_source_rgba(*pal.light[:3], 0.45)
    c.set_line_width(max(1.2, w1 * 0.25))
    c.stroke()
    if eye:
        c.arc(tip[0], tip[1], eye * 1.02, 0, TAU)            # a pale rim, so the eye reads on the dark stalk
        c.set_source_rgba(*hexc("#f3d9b4"))
        c.fill()
        st.eye(c, tip[0] + look[0] * eye * 0.12, tip[1] + look[1] * eye * 0.12, eye * 0.86, 0.1 if blink else 1.0, look)
    return tip


def head_world(x, y, s, ang=0.0, stretch=0.0, lift=0.0, down=0.0, hump=0.0, flip=False):
    g = _Geo(stretch, hump, lift, down, 0)
    px, py = g.at(0.985, 0.35)
    px, py = rot_pt(px * s, py * s, ang)
    return x + (-px if flip else px), y + py


def pore_world(x, y, s, stretch=0.0, hump=0.0):
    px, py = _Geo(stretch, hump, 0, 0, 0).at(lerp(0.775, 0.72, hump), 0.50)
    return x + px * s, y + py * s


def draw(c, st, x, y, s, phase=0.0, stretch=0.0, hump=0.0, lift=0.0, down=0.0, munch=0.0, tent=1.0, pore=0.35, blink=False, look=(0.0, 0.0),
         happy=0.5, ang=0.0, face=True, pal=BODY, inside=None, xray=0.0, shadow=True, alpha=1.0, flip=False, seed=0):
    g = _Geo(stretch, hump, lift, down, phase)
    tent = tent * (1 - 0.96 * hump)
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(-s if flip else s, s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    if shadow:
        st.shadow(c, 0, 4, g.L * 0.56, 15, 0.26)
    sway = 0.10 * math.sin(phase * 1.3)
    far = Palette(mix(DARK.base, DARK.dark, 0.3), DARK.base, DARK.dark, DARK.line)
    # ---- the far tentacles
    _tentacle(c, st, g.at(0.935, 0.80), -1.28 + 0.5 * g.down, 72 * tent, 13, 6.2, sway + 0.05, far, eye=9.2 * max(0.3, tent), blink=blink, look=look)
    _tentacle(c, st, g.at(0.985, 0.36), 0.28, 13 * tent, 7.5, 5.5, -sway, far)
    body = _body(g)
    body(c)
    c.set_source_rgba(*pal.base)
    c.fill()
    st.silhouette(c, [body], pal, 0, -44, 120, seed=2710 + seed)
    r = rng(2712 + seed)
    c.save()
    body(c)
    c.clip()
    # ---- light from above, darker low on the flank
    gr = cairo.LinearGradient(0, -84 * g.H, 0, 0)
    gr.add_color_stop_rgba(0, *pal.light[:3], 0.55)
    gr.add_color_stop_rgba(0.35, *pal.light[:3], 0.08)
    gr.add_color_stop_rgba(0.75, *pal.dark[:3], 0.10)
    gr.add_color_stop_rgba(1, *pal.dark[:3], 0.45)
    c.set_source(gr)
    c.paint()
    # ---- long wrinkles in rows, following the body to the tail
    mu0 = lerp(0.545, 0.36, g.hump)
    rows = 8
    for j in range(rows):
        k = lerp(0.24, 0.96, j / (rows - 1))
        u = 0.015 + 0.02 * (j % 2)
        while u < mu0 + 0.05:
            ln = r.uniform(0.070, 0.125) * lerp(0.6, 1.0, clamp(u / 0.25))
            a, m, b = g.at(u, k * lerp(0.86, 1, u / 0.6)), g.at(u + ln / 2, k), g.at(u + ln, k)
            hh = 3.9 * g.H * lerp(0.45, 1.0, clamp(u / 0.25))
            c.move_to(*a)
            c.curve_to(m[0] - ln * g.L * 0.2, m[1] - hh, m[0] + ln * g.L * 0.2, m[1] - hh, *b)
            c.curve_to(m[0] + ln * g.L * 0.2, m[1] + hh, m[0] - ln * g.L * 0.2, m[1] + hh, *a)
            c.set_source_rgba(*mix(pal.base, pal.light, r.uniform(0.15, 0.75))[:3], 0.72)
            c.fill_preserve()
            c.set_source_rgba(*pal.dark[:3], 0.62)
            c.set_line_width(1.7)
            c.stroke()
            u += ln + 0.008
    # ---- neck: fine creases from the mantle to the head
    for j in range(6):
        k = lerp(0.2, 0.85, j / 5)
        p, q = g.at(0.885, k), g.at(0.955, k * 0.92)
        c.move_to(*p)
        c.line_to(*q)
        c.set_source_rgba(*pal.dark[:3], 0.4)
        c.set_line_width(1.6)
        c.stroke()
    hx, hy = g.at(0.99, 0.6)
    gh = cairo.RadialGradient(hx, hy, 4, hx, hy, 62)         # the head is darker
    gh.add_color_stop_rgba(0, *DARK.base[:3], 0.60)
    gh.add_color_stop_rgba(1, *DARK.base[:3], 0)
    c.set_source(gh)
    c.paint()
    if pal is JUV:                                           # the young ones wear a dark stripe along the side
        for i in range(40):
            u = lerp(0.03, 0.90, i / 39)
            c.line_to(*g.at(u, 0.62))
        c.set_source_rgba(*pal.line[:3], 0.55)
        c.set_line_width(9)
        c.stroke()
    c.restore()
    # ---- the mantle
    mpath, u0, u1 = _mantle(g)
    c.save()                                                 # it lies on top: a soft shadow under its back edge
    body(c)
    c.clip()
    c.translate(-5, 4)
    mpath(c)
    c.set_source_rgba(*pal.dark[:3], 0.45)
    c.fill()
    c.restore()
    mp = Palette(mix(pal.base, pal.light, 0.16), pal.light, pal.dark, pal.line)
    mpath(c)
    c.set_source_rgba(*mp.base)
    c.fill()
    mx, my = g.at((u0 + u1) / 2, 0.7)
    st.fill_only(c, mpath, mp, mx, my, 74, seed=2714 + seed)
    edge = [g.at(u0 + 0.09, 1.0), g.at(u0 + 0.035, 0.985), g.at(u0 + 0.008, 0.90), g.at(u0, 0.72), g.at(u0 + 0.012, 0.47), g.at(u0 + 0.05, 0.36), g.at(lerp(u0, u1, 0.35), 0.325),
            g.at(lerp(u0, u1, 0.62), 0.33), g.at(lerp(u0, u1, 0.86), 0.40), g.at(u1 + 0.004, 0.55), g.at(u1 + 0.014, 0.75)]
    ed = _dense(edge)
    for k_, (a_, b_) in enumerate(zip(ed, ed[1:])):
        q_ = k_ / (len(ed) - 2)
        c.move_to(*a_)
        c.line_to(*b_)
        c.set_source_rgba(*mix(pal.line, pal.base, lerp(0.05, 0.75, clamp((q_ - 0.5) / 0.5)))[:3], clamp(q_ * 12))
        c.set_line_width(lerp(3.4, 1.8, q_))
        c.stroke()
    c.save()
    mpath(c)
    c.clip()
    for i in range(230):                                     # fine grain, like orange peel
        px, py = g.at(r.uniform(u0, u1 + 0.02), r.uniform(0.3, 1.0))
        ellipse(c, px, py, r.uniform(1.6, 3.2), r.uniform(1.1, 2.0), r.uniform(-0.4, 0.4))
        c.set_source_rgba(*(pal.light if i % 2 else pal.dark)[:3], 0.40 if i % 2 else 0.28)
        c.fill()
    if pal is JUV:
        for i in range(20):
            c.line_to(*g.at(lerp(u0 - 0.01, u1 + 0.02, i / 19), 0.70 + 0.10 * math.sin(math.pi * i / 19)))
        c.set_source_rgba(*pal.line[:3], 0.5)
        c.set_line_width(8)
        c.stroke()
    c.restore()
    # ---- the breathing hole, with a darker rim
    px, py = g.at(lerp(0.775, 0.72, g.hump), 0.50)
    pr = lerp(3.0, 9.5, pore)
    ellipse(c, px, py, pr + 4.5, pr * 0.8 + 4, -0.2)
    c.set_source_rgba(*pal.dark[:3], 0.55)
    c.fill()
    ellipse(c, px, py, pr, pr * 0.78, -0.2)
    c.set_source_rgba(*hexc("#2c130a"))
    c.fill()
    ellipse(c, px - 1, py + pr * 0.8 + 2.4, pr * 0.8, 1.7, -0.1)
    c.set_source_rgba(1, 0.92, 0.8, 0.55)
    c.fill()
    # ---- what is inside
    if inside and xray > 0:
        c.save()
        body(c)
        c.clip()
        c.push_group()
        c.set_source_rgba(*hexc("#f6cfa0"))
        c.paint()
        inside(c)
        c.pop_group_to_source()
        c.paint_with_alpha(xray)
        c.restore()
    # ---- the foot fringe, small waves running forward along it
    fr = Palette("#e79a4c", "#ffd09a", "#a75a22", pal.line) if pal is BODY else Palette("#c79a5a", "#ecd0a0", "#7d5a2a", pal.line)
    up, lo, n = [], [], 60
    for i in range(n + 1):
        u = lerp(-0.006, 0.99, i / n)
        wv = 1.5 * math.sin(u * 46 - phase * 7.0)
        hh = 15.5 * min(1.0, 0.55 + u * 6) * (1 - 0.72 * clamp((u - 0.86) / 0.13)) + wv * (u < 0.93)
        bx, by = g.x(max(0, u)) - (5 if i == 0 else 0), g.bot(max(0, u))
        up.append((bx, by - hh))
        lo.append((bx, by + 1.5 - 0.7 * wv))

    def fringe(cc):
        cc.move_to(*up[0])
        for q in up[1:] + lo[::-1]:
            cc.line_to(*q)
        cc.close_path()
    fringe(c)
    c.set_source_rgba(*fr.base)
    c.fill_preserve()
    c.set_source_rgba(*fr.line[:3], 0.75)
    c.set_line_width(2.4)
    c.stroke()
    for i in range(1, n):                                    # the fine dark lines across the fringe
        c.move_to(up[i][0], up[i][1] + 2.5)
        c.line_to(lo[i][0] + 1.5, lo[i][1] - 1.5)
        c.set_source_rgba(*fr.dark[:3], 0.8 if i % 3 else 1)
        c.set_line_width(1.6 if i % 3 else 2.3)
        c.stroke()
    # ---- wet: broken highlights along the back and on the mantle
    q = rng(2719)
    for i in range(34):
        u = q.uniform(0.10, 0.90)
        if mu0 - 0.03 < u < mu0 + 0.03:
            continue
        k = q.uniform(0.80, 0.93) if i % 4 else q.uniform(0.55, 0.75)
        sl = math.atan2(g.top(u + 0.02) - g.top(u - 0.02), g.x(u + 0.02) - g.x(u - 0.02))
        hx0, hy0 = g.at(u + 0.004 * math.sin(phase + i), k)
        ellipse(c, hx0, hy0, q.uniform(4, 15) * (1.25 if u > mu0 else 1), q.uniform(1.2, 2.8) * g.H, sl)
        c.set_source_rgba(1, 0.98, 0.93, q.uniform(0.35, 0.8) * (1 if i % 4 else 0.6))
        c.fill()
    # ---- face and the near tentacles
    _tentacle(c, st, g.at(1.0, 0.24), 0.30 + 0.15 * munch, 15 * tent, 8.5, 6.2, sway, DARK)
    _tentacle(c, st, g.at(0.945, 0.86), -0.88 + 0.55 * g.down, 88 * tent, 16, 7.4, sway, DARK, eye=11.2 * max(0.3, tent), blink=blink, look=look, bend=0.3)
    if face and st.faces and g.hump < 0.5:
        fx, fy = g.at(0.965, 0.36)
        st.blush(c, fx - 16, fy - 5, 8, 0.6)
        if munch:
            ellipse(c, fx + 8, fy + 3, 5.5, 2.5 + 3.5 * abs(munch))
            c.set_source_rgba(*hexc("#3a120a"))
            c.fill()
        else:
            st.smile(c, fx + 2, fy + 2, 15, hexc("#2c0e06"), 0.5 + 0.7 * happy)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def trail(c, pts, a=1.0, w=26.0, t=0.0):
    """A thin film of dried slime: faint, silvery, catching the light in patches that twinkle."""
    if a <= 0 or len(pts) < 2:
        return
    c.save()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    for ww, al in ((w, 0.20), (w * 0.72, 0.22)):
        c.move_to(*pts[0])
        for p in pts[1:]:
            c.line_to(*p)
        c.set_source_rgba(0.93, 0.97, 1, al * a)
        c.set_line_width(ww)
        c.stroke()
    r = rng(77)
    seg = list(zip(pts, pts[1:]))
    for i in range(int(len(seg) * 1.6)):
        (x0, y0), (x1, y1) = seg[int(r.random() * len(seg))]
        k, o = r.random(), r.uniform(-0.34, 0.34) * w
        d = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / d, (x1 - x0) / d
        px, py = lerp(x0, x1, k) + nx * o, lerp(y0, y1, k) + ny * o
        tw = 0.45 + 0.55 * math.sin(t * 2.2 + i * 1.9)
        ellipse(c, px, py, r.uniform(5, 13), r.uniform(1.2, 2.4), math.atan2(y1 - y0, x1 - x0))
        c.set_source_rgba(1, 1, 1, 0.85 * a * max(0.12, tw))
        c.fill()
    c.restore()
