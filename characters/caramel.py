"""CARAMEL — the horse (a light riding horse, gelding). Caramel-gold coat that darkens down the legs, long flaxen mane,
forelock and tail, a white blaze down the face, one white sock behind, soft grey-pink muzzle. Gentle, hungry, a bit itchy.

Must-haves, from photos and proportion plates:
  1. head = about 2/5 of the height at the withers; body (breast to buttock) about as long as he is tall
  2. withers and croup the same height, a slight dip of the back between them, belly rising to the flank
  3. front leg: elbow at the chest line, then knee (bends forward), short straight cannon, fetlock, sloping pastern, hoof
  4. hind leg: stifle at the flank, hock pointing BACK, a little higher than the front knee, longer cannon, one hoof per foot
  5. long wedge face, big round cheek, eye high and at the side a third of the way down, big nostril low near the lips
  6. arched neck, deep at the shoulder and slim at the throat, upright pointed ears, mane falling over the near side
  7. long tail of hair from the dock to below the hocks
  8. walk: four separate beats, near hind, near front, far hind, far front; two or three feet always on the ground
  9. at rest he can scratch a front leg with his lips and tongue: the leg goes forward, the neck folds down, the nose comes back

draw(c, st, x, y, s, ...) — standing, side view facing right, (x, y) = ground under his middle. Mirror the context to face
      him left (his stomach lies mostly on his left side, so x-ray shots face left).
pose: graze 0..1 (lips at the grass), lick 0..1 (near front leg forward, lips on the knee), nod (-1..1 small), walk (phase in
      strides or None: move x by STRIDE * s per stride and the feet stay planted), gait (0..1 fades the walk in and out),
      stamp 0..1, mouth 0..1, tongue 0..1, chew (phase), ear (-1 back .. 1 forward), tail (phase), swish 0..1, blink, happy,
      look, breathe, winter 0..1 (thicker, paler coat), raise_tail 0..1, wind (phase, hair), belly = callable(c) drawn at the
      stomach (local coords, STOMACH), belly_alpha, gulp (0..1 a lump travelling down the gullet, needs belly_alpha),
      eggs (0..1: yellow dots on the front legs; egg_size, egg_keep(i) 0..1 per dot, -1 = empty shell), ink (line width, 0.45 for close-ups),
      hairy (close-ups: fine hair on the near front leg)
draw_head(c, st, x, y, s, ang, ...) — the head alone, (x, y) = poll (between the ears), ang = direction of the face.
      cut = callable(c), cut_alpha: the head cut open along the middle (TONGUE, THROAT: points inside).
head_pose(graze, lick, nod) -> poll x, y, angle.  head_world(x, y, s, p, graze, lick, nod).  knee_world(x, y, s, lick).
"""
import math

import cairo

from engine.core import TAU, Palette, clamp, ease, ellipse, hexc, lerp, mix, rng, rot_pt, smooth_path
from engine.style import _flat_points

NAME = "Caramel"
SPECIES = "horse"
COAT = Palette("#cf9552", "#efc389", "#a06a32", "#55330f")
COAT_W = Palette("#d3a56c", "#f2d2a4", "#a97c48", "#5c3c18")
FAR = Palette("#a8733a", "#c69158", "#7d5226", "#43270b")
LEG = hexc("#7d4c22")
LEG_F = hexc("#643a18")
HAIR = Palette("#f0deb4", "#fff6dc", "#cdb27c", "#8a6c3a")
WHITE = Palette("#fbf4e6", "#ffffff", "#ddd0b8", "#8a7a60")
NOSE = Palette("#a98a7c", "#cdb0a2", "#7d6055", "#43302a")
HOOF = Palette("#6d5b4b", "#97836f", "#463a2f", "#2a211a")
TONGUE_C = Palette("#e88e92", "#f9bcba", "#c4656c", "#7a343c")
EGG = hexc("#fbe98c")
IRIS = hexc("#3a2110")

HEAD_LEN = 206
NOSTRIL = (184, 0)
LIPS = (205, 24)
TONGUE = (120, 28)            # inside the mouth, the thick of the tongue
THROAT = (34, 62)
STOMACH = (18, -352)
STRIDE = 400.0
DUTY = 0.62


# ---------------------------------------------------------------- ink
_fine_cache = {}


def _fine(st, k=1.0):
    """The same style with a smoother ink line (evenly resampled, so it has no joints on long curves), k times as wide."""
    if st.name != "illustrated":
        return st
    key = round(k, 2)
    if key not in _fine_cache:
        class Fine(type(st)):
            def ink_path(self, c, path, seed, alpha=1.0, w=3.2, amt=2.5):
                pts = _flat_points(c, path)
                if len(pts) < 2:
                    return
                if math.dist(pts[0], pts[-1]) > 0.5:
                    pts.append(pts[0])
                step, out, left = 5.0 * key, [pts[0]], 5.0 * key
                for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                    d = math.hypot(x1 - x0, y1 - y0)
                    while d >= left and d > 0:
                        x0, y0 = x0 + (x1 - x0) * left / d, y0 + (y1 - y0) * left / d
                        out.append((x0, y0))
                        d, left = d - left, step
                    left -= d
                n = len(out)
                c.set_line_cap(cairo.LINE_CAP_ROUND)
                c.set_source_rgba(*self.ink[:3], 0.92 * alpha)
                for i in range(n):
                    a, b = out[i], out[(i + 1) % n]
                    c.move_to(*a)
                    c.line_to(*b)
                    u = i / n * TAU
                    c.set_line_width(w * key * (0.88 + 0.22 * math.sin(3 * u + seed) + 0.12 * math.sin(7 * u + 2 * seed)))
                    c.stroke()
        _fine_cache[key] = Fine()
    return _fine_cache[key]


# ---------------------------------------------------------------- poses
def _quad(p0, p1, p2, t):
    """The parabola through p0 (t=0), p1 (t=0.5) and p2 (t=1)."""
    a, b, d = 2 * (t - 0.5) * (t - 1), -4 * t * (t - 1), 2 * t * (t - 0.5)
    return tuple(a * u + b * v + d * w for u, v, w in zip(p0, p1, p2))


# poll x, y, face angle | crest controls (x1, y1, x2, y2) | breast point | under-neck controls
UP = (318, -646, 0.90, 182, -512, 226, -662, 240, -368, 270, -452, 252, -540)
G_MID = (430, -452, 1.16, 196, -520, 320, -540, 238, -356, 286, -390, 326, -414)
GRAZE = (392, -226, 1.46, 196, -500, 330, -372, 224, -330, 262, -296, 296, -218)
L_MID = (420, -500, 1.50, 190, -534, 330, -586, 240, -360, 280, -402, 312, -446)
LICK = (354, -330, 2.12, 206, -552, 384, -488, 238, -350, 266, -356, 278, -352)


def _pose(graze=0.0, lick=0.0):
    if lick > 0.001:
        return _quad(UP, L_MID, LICK, ease(lick))
    return _quad(UP, G_MID, GRAZE, ease(graze))


def head_pose(graze=0.0, lick=0.0, nod=0.0):
    p = _pose(graze, lick)
    return p[0] + 10 * nod, p[1] + 26 * nod, p[2] + 0.16 * nod


def head_world(x, y, s, p=(0.0, 0.0), graze=0.0, lick=0.0, nod=0.0, flip=False):
    hx, hy, ha = head_pose(graze, lick, nod)
    px, py = rot_pt(p[0], p[1], ha)
    return x + (hx + px) * s * (-1 if flip else 1), y + (hy + py) * s


def knee_world(x, y, s, lick=0.0, flip=False):
    kx, ky = _fore_pose(lick, 0.0, None, 0.0)[1]
    return x + kx * s * (-1 if flip else 1), y + ky * s


# ---------------------------------------------------------------- legs
def _ik(ax, ay, bx, by, l1, l2):
    """Two links from a to b, the joint on the +x (forward) side. Returns the direction of link 1 and link 2."""
    dx, dy = bx - ax, by - ay
    d = clamp(math.hypot(dx, dy), abs(l1 - l2) + 1, (l1 + l2) * 0.9995)
    base = math.atan2(dy, dx)
    a = base - math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1))
    jx, jy = ax + l1 * math.cos(a), ay + l1 * math.sin(a)
    return a, math.atan2(by - jy, bx - jx)


FOOT = (20, 46)               # fetlock -> middle of the sole


def _foot_cycle(u, lift):
    """Foot offset (dx, dy) and fetlock flex for cycle position u (0 = the hoof lands). Planted while u < DUTY."""
    u %= 1.0
    a = STRIDE * DUTY / 2
    if u < DUTY:
        k = clamp((u - (DUTY - 0.14)) / 0.14)
        return a - STRIDE * u, 0.0, 0.55 * k * k
    v = (u - DUTY) / (1 - DUTY)
    k = v - 0.10 * math.sin(TAU * v)                         # slow away from the ground, quick through the middle
    if v < 0.4:
        flex = 0.55 + 0.75 * math.sin(math.pi / 2 * v / 0.4)
    else:
        flex = lerp(1.30, -0.10, ease((v - 0.4) / 0.55))
    return -a + 2 * a * k, -lift * math.sin(math.pi * v) ** 0.8, flex


def _sole(bx, fx, fy, flex):
    """Middle of the sole; the toe stays on the ground while the heel lifts."""
    x, y = bx + fx, fy
    if fy == 0.0 and flex > 0:
        tx, ty = rot_pt(22, 1, flex)
        x, y = x + 22 - tx, y + 1 - ty
    return x, y


def _fore_pose(lick, stamp, u, gait, far=False):
    """Elbow, knee, fetlock, flex of a front leg."""
    ex, ey = 156, -292
    fx, fy, flex = 0.0, 0.0, 0.0
    if u is not None and gait > 0:
        fx, fy, flex = (q * gait for q in _foot_cycle(u, 50))
    if not far:
        fx += 58 * ease(lick) + 26 * stamp
        fy -= 62 * stamp
        flex += 0.9 * stamp
    sole = _sole(222 if far else 178, fx, fy, flex)
    px, py = rot_pt(FOOT[0], FOOT[1], flex)
    ft = (sole[0] - px, sole[1] - py)
    l1, l2 = 142, 104.5
    ex += 0.30 * fx
    d = math.hypot(ft[0] - ex, ft[1] - ey)
    if fy == 0.0 or d > l1 + l2:                             # a loaded front leg is straight: the shoulder takes up the slack
        k = (l1 + l2) / max(d, 1)
        k = k if k < 1 else lerp(k, 1.0, clamp(flex / 0.55))
        ex, ey = ft[0] + (ex - ft[0]) * k, ft[1] + (ey - ft[1]) * k
    a1, a2 = _ik(ex, ey, ft[0], ft[1], l1, l2)
    kn = (ex + l1 * math.cos(a1), ey + l1 * math.sin(a1))
    return (ex, ey), kn, (kn[0] + l2 * math.cos(a2), kn[1] + l2 * math.sin(a2)), flex


_DELTA = math.radians(21.6)
_R, _PSI = 243.6, math.radians(11.15)


def _hind_pose(u, gait, far=False):
    """Hip, stifle, hock, fetlock, flex of a hind leg. Stifle and hock open and close together, as in a real horse."""
    hx, hy = -165, -380
    fx, fy, flex = 0.0, 0.0, 0.0
    if u is not None and gait > 0:
        fx, fy, flex = (q * gait for q in _foot_cycle(u, 34))
    sole = _sole(-124 if far else -184, fx, fy, flex)
    px, py = rot_pt(FOOT[0], FOOT[1], flex)
    ft = (sole[0] - px, sole[1] - py)
    hx += 0.16 * fx
    a1, a2 = _ik(hx, hy, ft[0], ft[1], _R, 137)
    th = a1 - _PSI
    stf = (hx + 120 * math.cos(th), hy + 120 * math.sin(th))
    hk = (stf[0] + 137 * math.cos(a2), stf[1] + 137 * math.sin(a2))
    return (hx, hy), stf, hk, (hk[0] + 128 * math.cos(th + _DELTA), hk[1] + 128 * math.sin(th + _DELTA)), flex


def _outline(joints, stations):
    """Outline round a chain of joints. stations: (segment, fraction, front width, back width)."""
    dirs = []
    for a, b in zip(joints, joints[1:]):
        d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        dirs.append(((b[0] - a[0]) / d, (b[1] - a[1]) / d, d))
    front, back = [], []
    for i, f, wf, wb in stations:
        dx, dy, d = dirs[i]
        p = joints[i][0] + dx * d * f, joints[i][1] + dy * d * f
        k = 0.0
        if f > 0.8 and i + 1 < len(dirs):                    # turn the cross-section smoothly through the joint
            k = (f - 0.8) / 0.4
        elif f < 0.2 and i > 0:
            k = -(0.2 - f) / 0.4
        if k:
            ex, ey, _ = dirs[i + (1 if k > 0 else -1)]
            dx, dy = lerp(dx, ex, abs(k)), lerp(dy, ey, abs(k))
            n = math.hypot(dx, dy) or 1
            dx, dy = dx / n, dy / n
        front.append((p[0] + dy * wf, p[1] - dx * wf))
        back.append((p[0] - dy * wb, p[1] + dx * wb))
    return front, back


FORE_ST = [(0, -0.55, 20, 44), (0, -0.20, 34, 50), (0, 0.12, 37, 45), (0, 0.34, 34, 33), (0, 0.58, 26, 24), (0, 0.80, 21, 19.5),
           (0, 0.97, 22, 20), (1, 0.07, 20, 21), (1, 0.22, 14.5, 16), (1, 0.50, 13, 15), (1, 0.78, 14, 16),
           (1, 0.97, 17.5, 20), (2, 0.45, 14, 14), (2, 1.0, 16, 14)]
HIND_ST = [(0, 0.30, 84, 92), (0, 0.80, 46, 98), (1, 0.12, 36, 78), (1, 0.34, 32, 52), (1, 0.60, 25, 30),
           (1, 0.82, 21, 21), (1, 0.95, 21, 31), (2, 0.06, 20, 25), (2, 0.20, 16, 17), (2, 0.48, 14, 15),
           (2, 0.78, 14.5, 16), (2, 0.97, 18, 21), (3, 0.45, 14.5, 14.5), (3, 1.0, 16.5, 14)]


def _leg(joints, flex, stations):
    """(path, hoof path, at) for a leg whose joints end at the fetlock; at(p) maps foot-local points."""
    fx, fy = joints[-1]
    px, py = rot_pt(13, 25, flex)
    front, back = _outline(list(joints) + [(fx + px, fy + py)], stations)
    if stations is HIND_ST:                                  # the back of the thigh: one long line from the buttock to the hock
        hx, hy = joints[0]
        b0, b1, e = (hx - 70, hy - 30), (hx - 79, hy + 18), back[5]
        back[:5] = [b0, b1, (lerp(b1[0], e[0], 0.34) + 1, lerp(b1[1], e[1], 0.34)), (lerp(b1[0], e[0], 0.66) + 5, lerp(b1[1], e[1], 0.66))]
        front[:1] = [(hx + 40, hy - 40), front[0]]

    def path(cc):
        smooth_path(cc, front + back[::-1], closed=True)

    def at(p):
        qx, qy = rot_pt(p[0], p[1], flex)
        return fx + qx, fy + qy

    def hoof(cc):
        cc.move_to(*at((-4, 25)))
        cc.curve_to(*at((6, 20)), *at((18, 17)), *at((29, 20)))
        cc.line_to(*at((43, 44)))
        cc.curve_to(*at((43, 47)), *at((40, 47)), *at((38, 47)))
        cc.line_to(*at((-5, 47)))
        cc.curve_to(*at((-11, 46)), *at((-11, 34)), *at((-4, 25)))
        cc.close_path()
    return path, hoof, at


def _leg_finish(c, st, path, hoof, at, joints, seed, col, sock=False, y0=-250, y1=-120):
    """Darker lower leg or a white sock, tendon line, fetlock tuft, hoof."""
    c.save()
    path(c)
    c.clip()
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgba(0, *col[:3], 0)
    g.add_color_stop_rgba(1, *col[:3], 0.80)
    c.set_source(g)
    c.paint()
    kx, ky = joints[-2]
    fx, fy = joints[-1]
    if sock:
        mx, my = lerp(kx, fx, 0.42), lerp(ky, fy, 0.42)
        pts = [(mx - 40, my + 4), (mx - 14, my - 8), (mx + 4, my + 6), (mx + 18, my - 6), (mx + 40, my + 2)]
        c.move_to(*pts[0])
        for p in pts[1:]:
            c.line_to(*p)
        c.line_to(mx + 120, 40)
        c.line_to(mx - 150, 40)
        c.close_path()
        c.set_source_rgba(*WHITE.base[:3], 0.96)
        c.fill()
    for off, a, w in ((7, 0.20, 5), (-5, 0.14, 4)):          # tendon groove behind, light along the bone in front
        c.move_to(kx - off, ky + 22)
        c.line_to(fx - off, fy - 12)
        c.set_source_rgba(*((0.15, 0.06, 0.0) if off > 0 else (1, 0.95, 0.85)), a)
        c.set_line_width(w)
        c.stroke()
    c.restore()
    hx, hy = at((-13, 4))
    for k in range(4):                                       # the little tuft behind the fetlock
        ex, ey = at((-15 + k, 13 + 3 * k))
        st.line(c, [(hx + 2 * k, hy + k), (ex, ey)], 3.4, WHITE.dark if sock else col, 0.75)
    hoof(c)
    c.set_source_rgba(*HOOF.base)
    c.fill()
    cx_, cy_ = at((16, 34))
    st.part(c, hoof, HOOF, cx_, cy_, 26, seed=seed)
    for f in (0.35, 0.7):
        st.line(c, [at((lerp(-4, 27, f) - 6, 26)), at((lerp(-8, 40, f) - 6, 43))], 1.6, HOOF.line, 0.35)


# ---------------------------------------------------------------- body
def _trunk(cc, breathe=0.0):
    b = 3.5 * breathe
    smooth_path(cc, [(106, -484), (50, -470), (-20, -461), (-86, -468), (-146, -481), (-196, -472), (-230, -444),
                     (-245, -400), (-240, -356), (-196, -310), (-140, -286), (-96, -266 + b), (-20, -246 + b), (60, -238 + b),
                     (130, -246), (192, -272), (232, -318), (246, -364), (236, -412), (196, -462), (150, -486)], closed=True)


def _bez(p0, p1, p2, p3, n=22):
    out = []
    for i in range(n + 1):
        u = i / n
        a, b, d, e = (1 - u) ** 3, 3 * u * (1 - u) ** 2, 3 * u * u * (1 - u), u ** 3
        out.append((a * p0[0] + b * p1[0] + d * p2[0] + e * p3[0], a * p0[1] + b * p1[1] + d * p2[1] + e * p3[1]))
    return out


def _neck_sides(pose, nod=0.0):
    """Crest and under line of the neck, both from the body to the head."""
    hx, hy, ha = pose[0] + 10 * nod, pose[1] + 26 * nod, pose[2] + 0.16 * nod
    e = rot_pt(-16, 4, ha)
    t = rot_pt(*THROAT, ha)
    crest = _bez((96, -480), (pose[3], pose[4]), (pose[5] + 8 * nod, pose[6] + 20 * nod), (hx + e[0], hy + e[1]))
    under = _bez((pose[7], pose[8]), (pose[9], pose[10]), (pose[11] + 8 * nod, pose[12] + 20 * nod), (hx + t[0], hy + t[1]))
    return crest, under


def _neck(cc, crest, under):
    cc.move_to(*crest[0])
    for p in crest[1:]:
        cc.line_to(*p)
    for p in under[::-1]:
        cc.line_to(*p)
    cc.line_to(150, -330)
    cc.close_path()


def _lock(p, d, ln, w, curl):
    """One tapering lock of hair from p along direction d."""
    nx, ny = -d[1], d[0]
    m = p[0] + d[0] * ln * 0.5 + nx * curl, p[1] + d[1] * ln * 0.5 + ny * curl
    e = p[0] + d[0] * ln - nx * curl * 0.5, p[1] + d[1] * ln - ny * curl * 0.5

    def path(cc):
        cc.move_to(p[0] - nx * w, p[1] - ny * w)
        cc.curve_to(m[0] - nx * w, m[1] - ny * w, m[0] - nx * w * 0.7, m[1] - ny * w * 0.7, *e)
        cc.curve_to(m[0] + nx * w * 0.9, m[1] + ny * w * 0.9, m[0] + nx * w, m[1] + ny * w, p[0] + nx * w, p[1] + ny * w)
        cc.close_path()
    return path, (p, m, e)


def _hair(c, st, locks, pal, seed, cx, cy, r, strands=0.35, root=None):
    """A mass of hair: one outline round all the locks (and the band they grow from), then fine strands that follow them."""
    paths = [k[0] for k in locks] + ([root] if root else [])
    for p in paths:
        p(c)
        c.set_source_rgba(*pal.base)
        c.fill()
    st.silhouette(c, paths, pal, cx, cy, r, seed=seed)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for _, (p, m, e) in locks:
        for dx, col, a in ((-3.5, pal.dark, strands * 1.5), (3.5, pal.light, strands * 1.8)):
            c.move_to(p[0] + dx, p[1] + 2)
            c.curve_to(m[0] + dx, m[1], m[0] + dx * 0.8, m[1] + 4, lerp(m[0], e[0], 0.85), lerp(m[1], e[1], 0.85))
            c.set_source_rgba(*col[:3], min(1, a))
            c.set_line_width(2.2)
            c.stroke()


def _mane(c, st, crest, wind, ln=92, seed=2310):
    locks = []
    n = 19

    def on(u):
        q = u * (len(crest) - 1)
        j = min(int(q), len(crest) - 2)
        f = q - j
        tx, ty = crest[j + 1][0] - crest[j][0], crest[j + 1][1] - crest[j][1]
        d = math.hypot(tx, ty) or 1
        return (lerp(crest[j][0], crest[j + 1][0], f), lerp(crest[j][1], crest[j + 1][1], f)), (-ty / d, tx / d)
    for i in range(n):
        u = 0.05 + 0.93 * i / (n - 1)
        p, (nx, ny) = on(u)
        sw = 0.09 * math.sin(wind * 1.7 - i * 0.55)
        gx, gy = 0.40 * nx - 0.12 + sw, 0.40 * ny + 0.75     # mostly gravity, a little of the neck's own slope
        g = math.hypot(gx, gy)
        L = ln * (0.55 + 0.50 * math.sin(math.pi * (0.10 + 0.80 * u))) * (1 + 0.16 * math.sin(i * 2.3) + 0.08 * math.sin(i * 5.1))
        locks.append(_lock((p[0] + nx * 4, p[1] + ny * 4), (gx / g, gy / g), L, 12, 8 * math.sin(i * 1.3 + wind)))
    top, low = [], []
    for i in range(17):                                      # the thick root of the mane, standing a little above the crest
        u = 0.01 + 0.98 * i / 16
        p, (nx, ny) = on(u)
        h = 9 * math.sin(math.pi * min(1, 0.12 + 0.88 * u)) ** 0.5
        top.append((p[0] - nx * h, p[1] - ny * h))
        low.append((p[0] + nx * 20, p[1] + ny * 20))
    _hair(c, st, locks, HAIR, seed, crest[10][0], crest[10][1] + 60, 190, root=lambda cc: smooth_path(cc, top + low[::-1], closed=True))


def _tail(c, st, phase, swish, raise_, wind):
    """The bony dock first, then long hair hanging from it; a swish runs down it like a whip."""
    k = math.sin(phase)
    pts = []
    n = 14
    a = math.radians(lerp(128, 205, raise_))
    x, y = -230, -436
    for i in range(n + 1):
        u = i / n
        pts.append((x, y))
        tgt = math.pi / 2 + 0.10 * math.sin(wind * 1.3 - u * 3)
        tgt += swish * 1.15 * math.sin(phase - 1.1 * u) * (u ** 0.5) * (1 if k > 0 else 0.35)
        a = lerp(a, tgt, 0.22 + 0.10 * u)
        x += math.cos(a) * 25.5
        y += math.sin(a) * 25.5
    left, right = [], []
    for i, p in enumerate(pts):
        u = i / n
        q, r = pts[max(0, i - 1)], pts[min(n, i + 1)]
        dx, dy = r[0] - q[0], r[1] - q[1]
        d = math.hypot(dx, dy) or 1
        w = 12 + 27 * math.sin(math.pi / 2 * min(1, u / 0.55)) ** 1.2 - 7 * max(0, u - 0.6) / 0.4
        left.append((p[0] - dy / d * w, p[1] + dx / d * w))
        right.append((p[0] + dy / d * w, p[1] - dx / d * w))

    (x0, y0), (x1, y1) = left[-1], right[-1]                 # the hair ends in uneven points, never in one tip
    dx, dy = pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1]
    d = math.hypot(dx, dy) or 1
    ends = []
    for j, out in enumerate((14, 2, 34, 12, 48, 16, 36, 6, 20)):
        f = (j + 0.5) / 9
        ends.append((lerp(x0, x1, f) + dx / d * out, lerp(y0, y1, f) + dy / d * out))

    def path(cc):
        smooth_path(cc, left + ends + right[::-1], closed=True)
    path(c)
    c.set_source_rgba(*HAIR.base)
    c.fill()
    st.part(c, path, HAIR, pts[6][0], pts[6][1], 90, seed=2320)
    for f, col, al in ((-0.6, HAIR.dark, 0.55), (-0.2, HAIR.light, 0.8), (0.2, HAIR.dark, 0.5), (0.55, HAIR.light, 0.8)):
        q = [(lerp(l[0], r[0], 0.5 + f / 2), lerp(l[1], r[1], 0.5 + f / 2)) for l, r in zip(left, right)]
        smooth_path(c, q[1:])
        c.set_source_rgba(*col[:3], al)
        c.set_line_width(2.6)
        c.stroke()


# ---------------------------------------------------------------- head (poll at the origin, face along +x)
def _face(cc):
    smooth_path(cc, [(-20, -2), (2, -24), (34, -34), (66, -33), (104, -29), (142, -24), (170, -20), (192, -13), (206, 2),
                     (208, 18), (198, 27), (172, 25), (140, 30), (104, 46), (72, 62), (44, 66), (16, 52), (-8, 30)], closed=True)


def _jaw(cc):
    """Chin and lower lip, hinged at the cheek; drawn at the origin of the hinge (70, 26)."""
    smooth_path(cc, [(-6, -6), (40, 0), (88, 0), (118, -2), (128, 6), (123, 17), (106, 20), (92, 15), (58, 22), (20, 32), (-4, 34)], closed=True)


def _ear_path(cc):
    cc.move_to(-13, 4)
    cc.curve_to(-19, -18, -13, -44, 4, -62)
    cc.curve_to(15, -44, 19, -20, 12, 4)
    cc.close_path()


def draw_tongue(c, st, x0, y0, ang, ln, w, curl=0.0, seed=2340, root=1.0):
    """A long soft tongue from (x0, y0); curl bends the tip (towards +normal). Returns its centre line."""
    pts = []
    x, y, a = x0, y0, ang
    n = 12
    for i in range(n + 1):
        pts.append((x, y))
        a += curl / n * (0.4 + 1.4 * i / n)
        x += math.cos(a) * ln / n
        y += math.sin(a) * ln / n
    if ln <= 2:
        return pts
    lft, rgt = [], []
    for i, p in enumerate(pts):
        u = i / n
        q, r = pts[max(0, i - 1)], pts[min(n, i + 1)]
        d = math.hypot(r[0] - q[0], r[1] - q[1]) or 1
        nx, ny = -(r[1] - q[1]) / d, (r[0] - q[0]) / d
        ww = w * (0.86 + 0.22 * math.sin(math.pi * u)) * lerp(root, 1.0, ease(min(1.0, u / 0.42)))
        if u > 0.72:
            ww *= math.sqrt(max(0.02, 1 - ((u - 0.72) / 0.30) ** 2))
        lft.append((p[0] + nx * ww, p[1] + ny * ww))
        rgt.append((p[0] - nx * ww, p[1] - ny * ww))

    def path(cc):
        smooth_path(cc, lft + rgt[::-1], closed=True)
    path(c)
    c.set_source_rgba(*TONGUE_C.base)
    c.fill()
    st.part(c, path, TONGUE_C, pts[6][0], pts[6][1], max(20, ln * 0.5), seed=seed)
    smooth_path(c, pts[1:-2])
    c.set_source_rgba(*TONGUE_C.dark[:3], 0.45)
    c.set_line_width(max(2, w * 0.14))
    c.stroke()
    return pts


def draw_mouth_cut(c, st, inner=None):
    """The head cut open along the middle: nose passage, palate, the long thick tongue, throat."""
    c.set_source_rgba(*hexc("#f0bba8"))
    c.paint()
    r = rng(91)
    for _ in range(50):
        ellipse(c, r.uniform(-20, 205), r.uniform(-34, 66), r.uniform(5, 12), r.uniform(4, 8), r.uniform(0, 3))
        c.set_source_rgba(0.82, 0.45, 0.40, 0.10)
        c.fill()
    smooth_path(c, [(60, -16), (110, -16), (160, -10), (196, -4), (196, 4), (150, 2), (100, 4), (56, 10), (40, 4)], closed=True)
    c.set_source_rgba(*hexc("#b5616a"))                      # nose passage
    c.fill()
    for yy in (-9, -2):
        st.line(c, [(66, yy + 4), (110, yy), (158, yy + 3)], 3, hexc("#dc9a9c"), 0.9)
    smooth_path(c, [(212, 24), (196, 17), (150, 11), (100, 13), (60, 20), (32, 34), (18, 62), (30, 70), (48, 54), (90, 44),
                    (150, 34), (200, 32)], closed=True)
    c.set_source_rgba(*hexc("#7a2c36"))                      # mouth and throat, one dark space
    c.fill()
    smooth_path(c, [(206, 14), (150, 7), (100, 9), (58, 17)])      # hard palate
    c.set_source_rgba(*hexc("#f7e2cf"))
    c.set_line_width(5)
    c.stroke()
    smooth_path(c, [(188, 25), (160, 19), (120, 17), (80, 22), (54, 34), (40, 52), (54, 60), (84, 52), (124, 42), (164, 36)], closed=True)
    c.set_source_rgba(*TONGUE_C.base)
    c.fill_preserve()
    c.set_source_rgba(*TONGUE_C.line[:3], 0.8)
    c.set_line_width(2)
    c.stroke()
    smooth_path(c, [(60, 66), (100, 58), (150, 46), (186, 42)])      # lower jaw bone
    c.set_source_rgba(*hexc("#f7e2cf"))
    c.set_line_width(8)
    c.stroke()
    for px, py, dy in ((200, 21, 6), (186, 33, -7)):         # front teeth
        c.move_to(px - 4, py)
        c.line_to(px + 4, py)
        c.line_to(px + 3, py + dy)
        c.line_to(px - 3, py + dy)
        c.close_path()
        c.set_source_rgba(*hexc("#fff6e4"))
        c.fill()
    if inner:
        inner(c)


def _soft(c, px, py, rx, ry, col, a, rot=0.0):
    """A soft patch of light or shade."""
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
    g.add_color_stop_rgba(0, *col[:3], a)
    g.add_color_stop_rgba(0.5, *col[:3], a * 0.55)
    g.add_color_stop_rgba(1, *col[:3], 0)
    c.save()
    c.translate(px, py)
    c.rotate(rot)
    c.scale(rx, ry)
    c.set_source(g)
    c.paint()
    c.restore()


def draw_head(c, st, x, y, s=1.0, ang=0.9, mouth=0.0, tongue=0.0, tongue_curl=0.0, tongue_ang=0.35, chew=None, ear=0.3,
              blink=False, happy=0.3, look=(0.0, 0.0), flare=0.0, wind=0.0, alpha=1.0, cut=None, cut_alpha=0.0, grass=0.0,
              ink=1.0, seed=2330):
    pal = COAT
    st = _fine(st, ink * (1.0 if s <= 1.2 else max(0.42, (1.2 / s) ** 0.75)))
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    back = -0.62 + 0.42 * ear                                # upright ears; ear < 0 lays them back
    c.save()                                                 # far ear
    c.translate(14, -20)
    c.rotate(back + 0.20)
    c.scale(0.86, 0.92)
    st.part(c, _ear_path, FAR, 0, -26, 34, seed=seed + 1)
    c.restore()
    grind = 0.0 if chew is None else max(0.0, math.sin(chew))
    jaw = 0.34 * mouth + 0.10 * grind
    slide = 0.0 if chew is None else 2.5 * math.cos(chew)

    def low(cc):                                             # the lower jaw at its live angle
        cc.save()
        cc.translate(70, 26)
        cc.rotate(jaw)
        cc.translate(slide, 0)
        _jaw(cc)
        cc.restore()
    for p in (_face, low):
        p(c)
        c.set_source_rgba(*pal.base)
        c.fill()
    st.silhouette(c, [_face, low], pal, 80, 8, 66, seed=seed + 4)
    c.save()
    low(c)
    c.clip()
    g = cairo.LinearGradient(136, 0, 176, 0)
    g.add_color_stop_rgba(0, *NOSE.base[:3], 0)
    g.add_color_stop_rgba(1, *NOSE.base[:3], 0.95)
    c.set_source(g)
    c.paint()
    c.restore()
    if jaw > 0.02:                                           # dark inside, built from the live jaw angle
        tip, mid = rot_pt(122, -1, jaw), rot_pt(84, 1, jaw)
        cor = rot_pt(36, 4, jaw)
        c.move_to(70 + cor[0], 26 + cor[1])
        c.line_to(112, 30)
        c.line_to(202, 22)
        c.line_to(70 + tip[0], 26 + tip[1])
        c.line_to(70 + mid[0], 26 + mid[1])
        c.close_path()
        c.set_source_rgba(*hexc("#5c1f28"))
        c.fill()
        if mouth > 0.1:                                      # front teeth, upper and lower
            lo = rot_pt(117, -4, jaw)
            for q in ((194, 27, 0.0), (70 + lo[0], 26 + lo[1], jaw)):
                ellipse(c, q[0], q[1], 6, 4.5, q[2])
                c.set_source_rgba(*hexc("#f4ead2"))
                c.fill()
        c.move_to(70 + mid[0], 26 + mid[1])
        c.line_to(70 + tip[0], 26 + tip[1])
        c.set_source_rgba(*hexc("#4a2a22")[:3], 0.9)
        c.set_line_width(2.6)
        c.stroke()
    if tongue > 0.02:
        a = tongue_ang + jaw * 0.6
        draw_tongue(c, st, 140, 29 + 5 * jaw, a * 0.30, 60 + 60 * tongue, 12.5, tongue_curl + a * 1.1, seed=seed + 2, root=0.25)
    if jaw > 0.02 or tongue > 0.02:                          # the upper lip lies over the tongue
        c.save()
        _face(c)
        c.clip()
        c.set_source_rgba(*pal.base)
        c.paint()
        st.silhouette(c, [_face, low], pal, 80, 8, 66, seed=seed + 4)     # same seed: the same coat again, no patch
        c.restore()
    c.save()
    _face(c)
    c.clip()
    # light on the nose bone, the round cheek, the hollow in front of it
    for px, py, rx, ry, col, a in ((60, 24, 46, 42, pal.light, 0.60), (124, 22, 44, 16, pal.dark, 0.38), (50, 66, 52, 16, pal.dark, 0.42),
                                   (112, -8, 70, 12, pal.light, 0.42), (30, -14, 24, 14, pal.dark, 0.20)):
        _soft(c, px, py, rx, ry, col, a)
    g = cairo.LinearGradient(148, 0, 186, 4)                 # soft grey-pink muzzle
    g.add_color_stop_rgba(0, *NOSE.base[:3], 0)
    g.add_color_stop_rgba(1, *NOSE.base[:3], 0.92)
    c.set_source(g)
    c.paint()
    smooth_path(c, [(20, -44), (36, -24), (64, -20), (100, -18), (140, -12), (170, -8), (186, -12), (190, -30), (120, -50)], closed=True)
    c.set_source_rgba(*WHITE.base[:3], 0.95)                 # blaze, seen from the side
    c.fill()
    r = rng(9)
    for _ in range(120):                                     # short hair, down the face and round the cheek
        px, py = r.uniform(-10, 170), r.uniform(-32, 64)
        st.line(c, [(px, py), (px + 8, py + 1.5 + 0.05 * (py - 10))], 1.2, pal.line if r.random() < 0.6 else pal.light, 0.20)
    smooth_path(c, [(92, 50), (104, 34), (100, 12), (88, -2)])     # the edge of the round cheek
    c.set_source_rgba(*pal.line[:3], 0.30)
    c.set_line_width(2.6)
    c.stroke()
    smooth_path(c, [(78, 2), (112, 4), (146, 2)])            # the bone below the eye
    c.set_source_rgba(*pal.line[:3], 0.16)
    c.set_line_width(3)
    c.stroke()
    c.restore()
    if cut and cut_alpha > 0:
        c.save()
        def window(cc):                                      # only the mouth and throat are opened: eye and brow stay
            smooth_path(cc, [(-40, 70), (-24, 34), (10, 14), (52, 13), (92, 7), (126, -2), (160, -3), (196, 2), (240, 4), (240, 90), (90, 110)], closed=True)
        c.push_group()
        c.save()
        window(c)
        c.clip()
        for p in (low, _face):
            p(c)
            c.set_source_rgba(1, 1, 1, 1)
            c.fill()
        c.restore()
        whole = c.pop_group()
        c.push_group()
        draw_mouth_cut(c, st, cut)
        inside = c.pop_group()
        c.push_group()
        c.set_source(inside)
        c.mask(whole)
        c.pop_group_to_source()
        c.paint_with_alpha(cut_alpha)
        c.restore()
        c.save()                                             # the edge of the window
        _face(c)
        c.clip()
        smooth_path(c, [(-40, 70), (-24, 34), (10, 14), (52, 13), (92, 7), (126, -2), (160, -3), (196, 2), (240, 4)])
        c.set_source_rgba(*hexc("#7a4630")[:3], 0.85 * cut_alpha)
        c.set_line_width(2.6)
        c.stroke()
        c.restore()
    n = 1 + 0.35 * flare                                     # nostril: a big comma, low on the muzzle
    c.save()
    c.translate(*NOSTRIL)
    c.rotate(0.55)
    c.scale(n, n)
    c.move_to(-9, 5)
    c.curve_to(-11, -7, 2, -13, 9, -6)
    c.curve_to(12, 1, 4, 3, 2, 8)
    c.curve_to(-1, 12, -8, 11, -9, 5)
    c.close_path()
    c.set_source_rgba(*hexc("#3b2320"))
    c.fill()
    c.restore()
    c.move_to(176, -12)                                      # its rim
    c.curve_to(188, -18, 200, -8, 198, 4)
    c.set_source_rgba(*NOSE.light[:3], 0.8)
    c.set_line_width(2.6)
    c.stroke()
    if jaw > 0.02 or tongue > 0.02:                          # the edge of the upper lip
        smooth_path(c, [(128, 33), (150, 27), (172, 25), (198, 27), (208, 18), (207, 4)])
        c.set_source_rgba(*hexc("#33190e")[:3], 0.9)
        c.set_line_width(2.8)
        c.stroke()
    elif st.faces and cut_alpha < 0.5:                       # the line of the lips
        c.move_to(204, 23)
        c.curve_to(188, 27, 170, 25 + 2 * happy, 152, 24 - 5 * happy)
        c.set_source_rgba(*hexc("#4a2a22")[:3], 0.9)
        c.set_line_width(2.6)
        c.stroke()
    for k in range(5):                                       # whiskers
        st.line(c, [(184 + 3 * k, 22 + (k % 2) * 8), (192 + 4 * k, 33 + (k % 2) * 8)], 1.0, pal.line, 0.45)
    ex, ey = 62, -9                                          # eye: high, at the side
    ellipse(c, ex, ey, 19, 15, 0.12)
    c.set_source_rgba(*pal.dark[:3], 0.40)
    c.fill()
    st.eye(c, ex, ey, 13.5, 0.1 if blink else 1.0, look, iris=IRIS if st.realistic else None)
    if not blink:
        c.move_to(ex - 15, ey - 5)                           # the heavy upper lid, and lashes
        c.curve_to(ex - 8, ey - 19, ex + 9, ey - 19, ex + 15, ey - 4)
        c.set_source_rgba(*hexc("#4a2a12"))
        c.set_line_width(3.4)
        c.stroke()
        if st.faces:
            for k in range(3):
                a = -0.95 + k * 0.36
                st.line(c, [(ex + math.cos(a) * 15, ey + math.sin(a) * 16), (ex + math.cos(a) * 23, ey + math.sin(a) * 23)],
                        2.2, hexc("#3a200c"), 0.9)
    if st.faces and cut_alpha < 0.5:
        st.blush(c, 84, 20, 14, 0.28)
    c.save()                                                 # near ear, then the forelock
    c.translate(-2, -16)
    c.rotate(back)
    _ear_path(c)
    c.set_source_rgba(*pal.base)
    c.fill()
    st.part(c, _ear_path, pal, 0, -26, 34, seed=seed + 5)
    c.move_to(-6, 0)
    c.curve_to(-11, -18, -7, -38, 3, -52)
    c.curve_to(9, -38, 10, -18, 6, 0)
    c.close_path()
    c.set_source_rgba(*hexc("#8c5a3c")[:3], 0.55)
    c.fill()
    for k in range(4):
        st.line(c, [(-5 + 2.5 * k, -2), (-4 + 3 * k, -22 - 4 * (k % 2))], 2.0, HAIR.base, 0.75)
    c.restore()
    locks = []
    gx, gy = rot_pt(0, 1, -ang)                              # gravity in head coordinates
    for i, (px, py, L) in enumerate(((0, -22, 30), (6, -27, 40), (13, -31, 46), (20, -33, 40))):
        dx, dy = 0.88 + 0.25 * gx, -0.06 + 0.16 * gy + 0.05 * math.sin(wind * 1.5 + i)
        d = math.hypot(dx, dy)
        locks.append(_lock((px, py), (dx / d, dy / d), L, 7.5, 3.5 * math.sin(i * 2.1 + 0.6)))
    _hair(c, st, locks, HAIR, seed + 6, 20, -10, 50, root=lambda cc: ellipse(cc, 10, -27, 17, 7, -0.5))
    if grass > 0:
        r = rng(3)
        for k in range(7):
            a = 0.25 + 0.20 * (k - 3) + 0.1 * math.sin((chew or 0) + k)          # out between the lips, past their tips
            L = (20 + 14 * r.random()) * grass
            x0, y0 = 190 - 2 * abs(k - 3), 24 + 2.2 * (k - 3)
            st.line(c, [(x0, y0), (x0 + math.cos(a) * L * 0.5, y0 + math.sin(a) * L * 0.5),
                        (x0 + math.cos(a + 0.3) * L, y0 + math.sin(a + 0.3) * L)], 3.0, hexc("#6f9a3c" if k % 2 else "#8ab04e"))
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


# ---------------------------------------------------------------- the stomach, for x-ray shots (local body coordinates)
def draw_stomach(c, size=1.0):
    """A horse's single small stomach: the pale first part on top (no acid made here), the red part below it."""
    x, y = STOMACH

    def path(cc):
        smooth_path(cc, [(x + 34, y - 40), (x + 2, y - 50), (x - 34, y - 34), (x - 44, y + 4), (x - 18, y + 38), (x + 30, y + 42),
                         (x + 66, y + 22), (x + 74, y + 6), (x + 58, y - 2), (x + 44, y - 12)], closed=True)
    c.save()
    c.translate(x, y)
    c.scale(size, size)
    c.translate(-x, -y)
    path(c)
    c.set_source_rgba(*hexc("#c9585a"))
    c.fill()
    c.save()
    path(c)
    c.clip()
    c.move_to(x - 80, y - 80)
    c.line_to(x + 100, y - 80)
    c.line_to(x + 60, y - 6)
    c.curve_to(x + 30, y + 10, x - 16, y - 6, x - 60, y + 14)
    c.close_path()
    c.set_source_rgba(*hexc("#f4e0c8"))
    c.fill_preserve()
    c.set_source_rgba(*hexc("#a8685c"))
    c.set_line_width(2.4)
    c.stroke()
    c.restore()
    path(c)
    c.set_source_rgba(*hexc("#8a4640"))
    c.set_line_width(3)
    c.stroke()
    c.restore()


def gullet(graze=0.0, lick=0.0, nod=0.0):
    """The food pipe, local coordinates: throat, down the neck, through the chest, the top of the stomach."""
    crest, under = _neck_sides(_pose(graze, lick), nod)
    pts = [(lerp(a[0], b[0], 0.74), lerp(a[1], b[1], 0.74)) for a, b in zip(crest[::-4], under[::-4])]
    return pts[:5] + [(176, -392), (110, -398), (STOMACH[0] + 36, STOMACH[1] - 38)]


def path_at(pts, k):
    seg = [math.dist(p, q) for p, q in zip(pts, pts[1:])]
    d = clamp(k, 0, 1) * sum(seg)
    for (p, q), L in zip(zip(pts, pts[1:]), seg):
        if d <= L:
            f = d / L if L else 0
            return lerp(p[0], q[0], f), lerp(p[1], q[1], f)
        d -= L
    return pts[-1]


# ---------------------------------------------------------------- the dots
def egg_spots(joints, leg=0, n=None):
    """Where the dots sit (local units), thickest on the forearm and round the knee."""
    e, kn, ft = joints[:3]
    r = rng(8 + leg)
    out = []
    for i in range(n or (46 if leg == 0 else 16)):
        u, v, a = clamp(r.gauss(0.44, 0.17), 0.16, 0.90), r.uniform(-0.72, 0.72), r.uniform(-0.25, 0.25)
        if u < 0.576:
            f = u / 0.576
            x, y, w = lerp(e[0], kn[0], f), lerp(e[1], kn[1], f), lerp(36, 18, f)
        else:
            f = (u - 0.576) / 0.424
            x, y, w = lerp(kn[0], ft[0], f), lerp(kn[1], ft[1], f), 13
        out.append((x + v * w, y, a))
    return out


def _eggs(c, joints, k, leg, size=2.3, keep=None):
    """Yellow dots on a front leg. k = share of them already there; keep(i) -> 0..1 how much of dot i is left, -1 = empty shell."""
    spots = egg_spots(joints, leg)
    for i, (x, y, a) in enumerate(spots):
        q = 1.0 if keep is None or leg else keep(i)
        if i >= len(spots) * k or q == 0:
            continue
        if q < 0:                                            # licked: an empty, pale, see-through shell, its lid gone
            ellipse(c, x, y, size * 0.62, size * 1.25, a)
            c.set_source_rgba(1, 0.97, 0.86, 0.34)
            c.fill_preserve()
            c.set_source_rgba(1, 0.97, 0.86, 0.75)
            c.set_line_width(size * 0.20)
            c.stroke()
            continue
        ellipse(c, x + 0.35 * size, y + 0.5 * size, size * 0.62 * q, size * 1.25 * q, a)     # its small shadow on the coat
        c.set_source_rgba(0.16, 0.07, 0.0, 0.35)
        c.fill()
        ellipse(c, x, y, size * 0.62 * q, size * 1.25 * q, a)
        c.set_source_rgba(*EGG)
        c.fill()
        ellipse(c, x - size * 0.16, y - size * 0.35, size * 0.2 * q, size * 0.45 * q, a)
        c.set_source_rgba(1, 1, 0.94, 0.9)
        c.fill()


def _leg_hair(c, st, joints, path, seed=77):
    """For close-ups: short sleek hair lying down the front leg, and the long muscles under it."""
    e, kn, ft = joints[:3]
    c.save()
    path(c)
    c.clip()
    for pts, a, lw in (([(e[0] + 14, e[1] + 6), (lerp(e[0], kn[0], 0.45) + 9, lerp(e[1], kn[1], 0.45)), (kn[0] + 4, kn[1] - 26)], 0.20, 4.5),
                       ([(e[0] - 14, e[1] + 10), (lerp(e[0], kn[0], 0.5) - 9, lerp(e[1], kn[1], 0.5)), (kn[0] - 7, kn[1] - 22)], 0.16, 4.0)):
        smooth_path(c, pts)
        c.set_source_rgba(*COAT.line[:3], a)
        c.set_line_width(lw)
        c.stroke()
    _soft(c, kn[0] + 4, kn[1] - 2, 17, 20, COAT.light, 0.35)  # the knee, round and bony
    r = rng(seed)
    for _ in range(1500):
        u = r.uniform(-0.25, 1.06)
        if u < 0.576:
            f = u / 0.576
            x, y, w = lerp(e[0], kn[0], f), lerp(e[1], kn[1], f), lerp(48, 24, max(0, f))
        else:
            f = (u - 0.576) / 0.424
            x, y, w = lerp(kn[0], ft[0], f), lerp(kn[1], ft[1], f), 22
        x += r.uniform(-1, 1) * w
        L, d = r.uniform(5, 11), r.uniform(-1.6, 1.0)
        col = COAT.line if r.random() < 0.5 else COAT.light
        c.move_to(x, y)
        c.curve_to(x + d * 0.2, y + L * 0.4, x + d * 0.6, y + L * 0.8, x + d, y + L)
        c.set_source_rgba(*col[:3], 0.30 * clamp((u + 0.25) / 0.3))
        c.set_line_width(0.55)
        c.stroke()
    c.restore()


# ---------------------------------------------------------------- the whole horse
def draw(c, st, x, y, s, graze=0.0, lick=0.0, nod=0.0, walk=None, gait=1.0, stamp=0.0, mouth=0.0, tongue=0.0, tongue_curl=0.0,
         chew=None, ear=0.3, tail=0.0, swish=0.0, raise_tail=0.0, blink=False, happy=0.3, look=(0.0, 0.0), breathe=0.0,
         wind=0.0, flare=0.0, winter=0.0, belly=None, belly_alpha=0.0, gulp=None, eggs=0.0, shadow=True, alpha=1.0, grass=0.0,
         cut=None, cut_alpha=0.0, ink=1.0, egg_size=2.3, egg_keep=None, egg_far=True, hairy=False, tongue_ang=0.35):
    st = _fine(st, ink)
    g_ = 0.0 if walk is None else gait
    bob = 0.0
    if g_ > 0:
        bob = 4.5 * math.cos(2 * TAU * walk + 0.6) * g_      # the body rises and falls twice a stride
        nod = nod + 0.40 * g_ * math.sin(2 * TAU * walk + 1.2)     # and the head nods with it
    crest, under = _neck_sides(_pose(graze, lick), nod)
    hx, hy, ha = head_pose(graze, lick, nod)
    coat = COAT if winter <= 0 else Palette(*(mix(a, b, winter) for a, b in zip(
        (COAT.base, COAT.light, COAT.dark, COAT.line), (COAT_W.base, COAT_W.light, COAT_W.dark, COAT_W.line))))
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    if shadow:
        st.shadow(c, 0, 2, 300, 20, 0.26)

    def ph(o):
        return None if walk is None else walk + o
    # four beats: near hind 0, near front 1/4, far hind 1/2, far front 3/4
    nh, nf = _hind_pose(ph(0.0), g_), _fore_pose(lick, stamp, ph(-0.25), g_)
    fh, ff = _hind_pose(ph(-0.5), g_, far=True), _fore_pose(0.0, 0.0, ph(-0.75), g_, far=True)
    for joints, stn, sd in ((fh, HIND_ST, 2350), (ff, FORE_ST, 2360)):
        path, hoof, at = _leg(joints[:-1], joints[-1], stn)
        path(c)
        c.set_source_rgba(*FAR.base)
        c.fill()
        st.part(c, path, FAR, joints[0][0], -170, 70, seed=sd)
        _leg_finish(c, st, path, hoof, at, joints[:-1], sd + 3, LEG_F)
    if eggs > 0 and egg_far:
        _eggs(c, ff, eggs, 1, egg_size)
    c.save()
    c.translate(0, bob * 0.6)
    _tail(c, st, tail, swish, raise_tail, wind)
    c.restore()
    hp, hh, hat = _leg(nh[:-1], nh[-1], HIND_ST)
    fp, fh_, fat = _leg(nf[:-1], nf[-1], FORE_ST)

    def trunk(cc):
        cc.save()
        cc.translate(0, bob * 0.6)
        _trunk(cc, breathe)
        cc.restore()
    paths = [trunk, lambda cc: _neck(cc, crest, under), fp, hp]
    for p in paths:
        p(c)
        c.set_source_rgba(*coat.base)
        c.fill()
    st.silhouette(c, paths, coat, 0, -330, 250, seed=2300)
    # everything painted on the coat, kept inside the silhouette
    c.push_group()
    lg = cairo.LinearGradient(0, -500, 0, -220)
    lg.add_color_stop_rgba(0, *coat.light[:3], 0.55)
    lg.add_color_stop_rgba(0.42, *coat.light[:3], 0.0)
    lg.add_color_stop_rgba(0.62, *coat.dark[:3], 0.0)
    lg.add_color_stop_rgba(1, *coat.dark[:3], 0.55)
    c.set_source(lg)
    c.paint()
    hipx, shx = nh[0][0], nf[0][0]
    for px, py, rx, ry, col, a, rot in (
            (hipx - 4, -424, 66, 42, coat.light, 0.60, 0.1), (hipx - 10, -330, 40, 70, coat.light, 0.28, 0.2),
            (-104, -306, 22, 60, coat.dark, 0.50, 0.25), (-232, -330, 26, 70, coat.dark, 0.40, 0.0),
            (shx + 16, -400, 40, 74, coat.light, 0.42, 0.35), (112, -380, 20, 92, coat.dark, 0.30, 0.22),
            (206, -322, 34, 40, coat.light, 0.30, 0.0), (186, -282, 50, 18, coat.dark, 0.45, -0.3),
            (20, -390, 80, 40, coat.light, 0.26, 0.0), (-150, -250, 24, 40, coat.dark, 0.25, 0.5)):
        _soft(c, px, py, rx, ry, col, a, rot)
    for i, (p, q) in enumerate(zip(crest[2:], under[2:])):   # the neck: a light crest, a dark groove above the windpipe
        if i % 3 == 0:
            _soft(c, lerp(p[0], q[0], 0.36), lerp(p[1], q[1], 0.36), 36, 30, coat.light, 0.20)
            _soft(c, lerp(p[0], q[0], 0.80), lerp(p[1], q[1], 0.80), 20, 22, coat.dark, 0.16)
    tx, ty = rot_pt(30, 44, ha)
    _soft(c, hx + tx, hy + ty, 46, 46, coat.dark, 0.50)      # shadow under the cheek
    for pts, a, lw in (([(-118, -330), (-104, -300), (-108, -272)], 0.34, 3.2), ([(112, -330), (124, -300), (140, -282)], 0.26, 3.0),
                       ([(224, -402), (212, -372), (216, -340)], 0.18, 3.0)):     # flank fold, elbow, breast
        smooth_path(c, pts)
        c.set_source_rgba(*coat.line[:3], a)
        c.set_line_width(lw)
        c.stroke()
    r = rng(17)
    for _ in range(330):                                     # hair, lying back and down
        px, py = r.uniform(-246, 250), r.uniform(-486, -240)
        L = r.uniform(7, 13) * (1 + 0.8 * winter)
        a = 2.75 - 0.5 * (px + 250) / 500 - 0.35 * (py + 360) / 120
        st.line(c, [(px, py), (px + math.cos(a) * L, py + math.sin(a) * L)], 1.3, coat.line if r.random() < 0.6 else coat.light, 0.20)
    marks = c.pop_group()
    c.push_group()
    for p in paths:
        p(c)
        c.set_source_rgba(1, 1, 1, 1)
        c.fill()
    mask = c.pop_group()
    c.set_source(marks)
    c.mask(mask)
    for joints, path, hoof, at, sd, sock in ((nh, hp, hh, hat, 2370, True), (nf, fp, fh_, fat, 2374, False)):
        _leg_finish(c, st, path, hoof, at, joints[:-1], sd, LEG, sock)
    if hairy:
        _leg_hair(c, st, nf, fp)
    if eggs > 0:
        _eggs(c, nf, eggs, 0, egg_size, egg_keep)
    if belly_alpha > 0:                                      # the window in his side, and the food pipe leading to it
        sx, sy = STOMACH
        c.push_group()
        ellipse(c, sx + 14, sy + 4, 112, 78, -0.04)
        c.set_source_rgba(*hexc("#f6cbb4"))
        c.fill_preserve()
        c.set_source_rgba(*hexc("#8a4a30")[:3], 0.7)
        c.set_line_width(3)
        c.stroke()
        pipe = gullet(graze, lick, nod)
        for wd, col in ((19, "#8a4640"), (13, "#eba89a")):
            smooth_path(c, pipe)
            c.set_source_rgba(*hexc(col))
            c.set_line_width(wd)
            c.stroke()
        draw_stomach(c)
        if gulp is not None and 0 < gulp < 1:
            gx, gy = path_at(pipe, gulp)
            _soft(c, gx, gy, 17, 17, hexc("#ffe9c9"), 1.0)
        if belly:
            belly(c)
        c.pop_group_to_source()
        c.paint_with_alpha(belly_alpha)
    _mane(c, st, crest, wind)
    draw_head(c, st, hx, hy, 1.0, ha, mouth=mouth, tongue=tongue, tongue_curl=tongue_curl, chew=chew, ear=ear, blink=blink,
              happy=happy, look=look, flare=flare, wind=wind, grass=grass, cut=cut, cut_alpha=cut_alpha, ink=ink, tongue_ang=tongue_ang)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()
