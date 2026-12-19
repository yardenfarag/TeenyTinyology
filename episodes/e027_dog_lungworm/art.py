"""Episode art: Biscuit on his feet, lying down and coughing, what is inside him, a fox at night, hands and garden things.

The standing, walking and lying Biscuit is a copy of the drawing made for e017 (episodes/e017_dog_tick/art.py), so he is the
same dog in both. Added here: `head` (a copy of biscuit.draw_head that can also open its mouth or turn it down), the x-ray
(`insides`), the cough (`jerk`), the lump of a swallow (`gulp`).

draw_dog(c, st, x, y, s, dist, walking, low, gape, sad, jerk, gulp, xray, xa, ...)   faces right; (x, y) = the ground under his middle
insides(c, st, t, ...)  lungs, heart, windpipe, food pipe, stomach, liver and gut of the STANDING dog, in his local units; paths:
                        FOOD (mouth to stomach), GUT (stomach to the way out), BLOOD (gut, liver, heart), AIR (lung up to the throat)
draw_fox(...)           a red fox walking by at night, kept small and dim
"""
import math

import cairo

from characters import biscuit, person
from engine.core import TAU, Palette, clamp, ease, ellipse, hexc, lerp, mix, rng, rot_pt, rounded_rect, smooth_path

FUR, CREAM, COLLAR, TAG = biscuit.FUR, biscuit.CREAM, biscuit.COLLAR, biscuit.TAG
FAR = Palette("#b9864e", "#d8ab74", "#8a5a30", "#5a381c")
FAR_CREAM = Palette("#e2d0b4", "#f2e6d0", "#c4ae8a", "#7a6442")
CLAW = hexc("#4a3a33")


def head(c, st, eyes=1.0, ear=0.0, happy=0.8, tongue=0.0, gape=0.0, sad=0.0, chew=0.0, look=(0.0, 0.0)):
    """biscuit.draw_head, line for line, plus: gape 0..1 opens the mouth, sad 0..1 turns the smile down, chew -1..1 moves the jaw."""
    NOSE = biscuit.NOSE
    EAR = biscuit.EAR
    real = False
    IRIS = None
    hx, hy = 0, 0
    c.save()
    c.translate(hx, hy)
    for ex_, ey_, rx, ry, col in ((0, 0, 90, 80, FUR.base), (78, 22, 56, 38, CREAM.base)):      # opaque, so paws never show through
        ellipse(c, ex_, ey_, rx, ry)
        c.set_source_rgba(*col)
        c.fill()
    # far ear (peeks behind the skull)
    st.ellipse(c, -36, -40, 34, 62, 0.5, EAR, seed=81)
    st.ellipse(c, 0, 0, 92, 82, 0.0, FUR, seed=82)
    if real:  # short fur strokes
        c.save()
        ellipse(c, 0, 0, 92, 82)
        c.clip()
        c.set_line_width(1.5)
        for i in range(60):
            a = i * 2.39996
            r = 10 + (i * 37) % 72
            px, py = math.cos(a) * r, math.sin(a) * r * 0.85
            c.move_to(px, py)
            c.line_to(px - 7, py + 3)
            c.set_source_rgba(0.42, 0.26, 0.12, 0.22)
            c.stroke()
        c.restore()
    g = max(gape, 0.22 * max(0.0, chew))
    if g > 0.02:                                             # the lower jaw swings down from the cheek
        c.save()
        c.translate(48, 40)
        c.rotate(0.62 * g)
        st.ellipse(c, 36, 8, 46, 17, 0.08, CREAM, seed=83)
        ellipse(c, 38, 0, 40, 12, 0.06)
        c.set_source_rgba(*hexc("#6a2430"))
        c.fill()
        ellipse(c, 42, 3, 30, 8, 0.06)
        c.set_source_rgba(*hexc("#ec7f8c"))
        c.fill()
        c.restore()
    # muzzle: a soft rounded snout reaching forward; the nose sits on its tip
    st.ellipse(c, 78, 22, 58, 40, 0.05, CREAM, seed=84)
    if tongue > 0:
        ellipse(c, 96, 58 + 10 * tongue, 15, 6 + 20 * tongue, 0.1)
        c.set_source_rgba(*hexc("#ec7f8c"))
        c.fill()
        st.line(c, [(96, 52), (96, 56 + 22 * tongue)], 2, hexc("#c25c6a"))
    # nose: rounded and broad, on the very tip of the snout
    c.move_to(112, 4)
    c.curve_to(118, -6, 138, -6, 140, 6)
    c.curve_to(141, 16, 132, 22, 126, 22)
    c.curve_to(118, 22, 110, 14, 112, 4)
    c.set_source_rgba(*NOSE)
    c.fill()
    c.arc(122, 3, 4, 0, TAU)
    c.set_source_rgba(1, 1, 1, 0.55)
    c.fill()
    mouth = hexc("#5a3420")
    st.line(c, [(128, 22), (126, 34)], 3, mouth)
    c.move_to(126, 34)
    if sad > 0.3:
        c.curve_to(116, 35, 100, 38, 88, 50)
    elif happy > 0.3 and st.faces:
        c.curve_to(118, 48, 98, 50, 86, 38)
    else:
        c.curve_to(118, 42, 102, 44, 90, 38)
    c.set_source_rgba(*mouth)
    c.set_line_width(3)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.stroke()
    st.eye(c, 34, -14, 15, eyes, look)
    if st.faces and eyes > 0.15:  # soft brow dot
        ellipse(c, 30 + 4 * sad, -40 - 2 * sad, 8, 5, -0.2 - 0.6 * sad)
        c.set_source_rgba(*FUR.dark[:3], 0.7)
        c.fill()
    st.blush(c, 46, 22, 14, 0.4)
    # near ear: floppy, hanging from the top of the skull, swings with `ear`
    c.save()
    c.translate(-30, -56)
    c.rotate(0.18 * ear)

    def ear_path(cc):
        cc.move_to(-10, 0)
        cc.curve_to(30, -14, 44, 10, 36, 60)
        cc.curve_to(30, 100, 6, 116, -14, 104)
        cc.curve_to(-32, 90, -34, 40, -10, 0)
        cc.close_path()

    st.part(c, ear_path, EAR, 6, 50, 60, seed=85)
    c.restore()
    c.restore()


DUTY = 0.64
STRIDE = 350.0                    # how far he travels in one full cycle of the four legs (local units)
REACH = DUTY * STRIDE / 2         # a foot goes from +REACH to -REACH under him while it carries him
PHASE = {"nh": 0.0, "nf": 0.25, "fh": 0.5, "ff": 0.75}      # touch-down, as a share of the cycle
HIP, SHOULDER = (-134, -272), (118, -262)
HIND, FORE = (104, 112, 92), (92, 112, 50)                  # thigh, shin, hock-to-toe / upper arm, forearm, wrist-to-toe
REST_H, REST_F = -150, 118        # where the paws rest, under the hip and the shoulder


def _foot(dist, key, walking, rest):
    """Paw: x offset from rest, height above the ground, how far through the swing (0 = down)."""
    u = (dist / STRIDE - PHASE[key]) % 1.0
    if u < DUTY:
        x, h, sw = lerp(REACH, -REACH, u / DUTY), 0.0, 0.0
    else:
        v = (u - DUTY) / (1 - DUTY)
        x = lerp(-REACH, REACH, v * v * (3 - 2 * v))
        h, sw = math.sin(math.pi * min(1.0, v ** 0.85)), v
    # stopping and setting off: each paw gets to or from its resting place in one small lifted step, never by sliding;
    # one diagonal pair goes, then the other, so two paws are always down
    w = clamp(2 * walking - 1) if key in ("nh", "ff") else clamp(2 * walking)
    step = 4 * w * (1 - w) * min(1.0, abs(x) / 60)
    return rest + x * w, max(h * w, 0.42 * step), sw, w


def _ik(a, b, l0, l1, side):
    """Middle joint between a and b (lengths l0, l1), bending to `side`."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = clamp(math.hypot(dx, dy), abs(l0 - l1) + 1, l0 + l1 - 0.5)
    k = math.hypot(dx, dy) or 1
    ux, uy = dx / k, dy / k
    e = (l0 * l0 - l1 * l1 + d * d) / (2 * d)
    h = math.sqrt(max(0.0, l0 * l0 - e * e))
    return a[0] + ux * e - uy * h * side, a[1] + uy * e + ux * h * side


def _hind(dist, key, walking, dy=0.0, lean=0.0):
    fx, h, sw, w = _foot(dist, key, walking, REST_H + lean)
    hip = (HIP[0] + (9 * (fx - REST_H) / REACH) * walking, HIP[1] + dy)
    paw = (fx, -15 - 44 * h)
    if sw > 0:                                               # lifted: the hock folds, toes trail, then reach forward
        a = lerp(-0.62, 0.50, ease(sw)) + 0.62 * math.sin(math.pi * sw)
        toe = 0.85 * math.sin(math.pi * min(1, sw * 1.15)) * (1 - sw) * w
        a = lerp(0.16, a, w)
    else:                                                    # on the ground: upright in the middle, heel rising at the end
        k = (fx - REST_H - lean) / REACH if walking > 0 else 0.0
        a = lerp(0.16, 0.16 + 0.30 * k if k > 0 else 0.16 + 0.80 * k, w)
        toe = 0.5 * max(0.0, -k - 0.62) / 0.38 * w
    paw = (paw[0], paw[1] - 30 * math.sin(toe))              # the toes pivot on the ground, they never sink into it
    hock = (paw[0] - HIND[2] * math.sin(a), paw[1] - HIND[2] * math.cos(a))
    knee = _ik(hip, hock, HIND[0], HIND[1], -1)
    return hip, knee, hock, paw, toe


def _fore(dist, key, walking, dy=0.0):
    fx, h, sw, w = _foot(dist, key, walking, REST_F)
    swing = (fx - REST_F) / REACH if walking > 0 else 0.0
    sh = (SHOULDER[0] + 20 * swing * walking, SHOULDER[1] + dy)
    paw = (fx, -14 - 40 * h)
    if sw > 0:                                               # lifted: the wrist folds back, then straightens to land
        a = -1.25 * math.sin(math.pi * min(1.0, sw * 1.05)) ** 1.2 + lerp(-0.30, 0.16, sw)
        toe = 1.0 * math.sin(math.pi * sw) * (1 - 0.6 * sw) * w
        a = lerp(-0.04, a, w)
    else:
        k = swing
        a = (0.16 * k if k > 0 else 0.42 * k) * w - 0.04
        toe = 0.5 * max(0.0, -k - 0.66) / 0.34 * w
    paw = (paw[0], paw[1] - 30 * math.sin(toe) * (0.4 if sw > 0 else 1))
    # a < 0: the paw is behind the wrist
    wrist = (paw[0] - FORE[2] * math.sin(a), paw[1] - FORE[2] * math.cos(a))
    elbow = _ik(sh, wrist, FORE[0], FORE[1], 1)
    return sh, elbow, wrist, paw, toe


def _limb(pts, ws, n=8):
    """One smooth closed outline around a bent limb: pts = joints, ws = half widths (front, back) at each joint."""
    def cr(p0, p1, p2, p3, t):
        t2, t3 = t * t, t * t * t
        return tuple(0.5 * (2 * p1[i] + (p2[i] - p0[i]) * t + (2 * p0[i] - 5 * p1[i] + 4 * p2[i] - p3[i]) * t2 +
                            (3 * p1[i] - p0[i] - 3 * p2[i] + p3[i]) * t3) for i in range(len(p1)))
    full = [(*p, *w) for p, w in zip(pts, ws)]
    line = []
    for j in range(len(full) - 1):
        a, b = full[max(0, j - 1)], full[min(len(full) - 1, j + 2)]
        for i in range(n):                                   # joints stay joints: less rounding than a plain spline
            t = i / n
            sm = cr(a, full[j], full[j + 1], b, t)
            st_ = tuple(lerp(full[j][q], full[j + 1][q], t) for q in range(4))
            line.append(tuple(lerp(st_[q], sm[q], 0.55) for q in range(4)))
    line.append(full[-1])
    fr, bk = [], []
    for i, (px, py, wf, wb) in enumerate(line):
        q0, q1 = line[max(0, i - 1)], line[min(len(line) - 1, i + 1)]
        dx, dy = q1[0] - q0[0], q1[1] - q0[1]
        d = math.hypot(dx, dy) or 1
        fr.append((px + dy / d * wf, py - dx / d * wf))      # front edge (legs run downward: +y, front = +x)
        bk.append((px - dy / d * wb, py + dx / d * wb))
    def clean(edge):                                         # drop edge points swallowed by the limb at a sharp bend (they made ink specks)
        return [p for i, p in enumerate(edge) if all(math.hypot(p[0] - q[0], p[1] - q[1]) > 0.93 * min(q[2], q[3]) for q in line)]
    ring = clean(fr) + clean(bk)[::-1]

    def path(cc):
        cc.move_to(*ring[0])
        for q in ring[1:]:
            cc.line_to(*q)
        cc.close_path()
    return path


def _hind_path(j):
    hip, knee, hock, paw, _ = j
    return _limb([(hip[0] + 6, hip[1] - 22), (lerp(hip[0], knee[0], 0.58), lerp(hip[1], knee[1], 0.58)), knee, (lerp(knee[0], hock[0], 0.55), lerp(knee[1], hock[1], 0.55)), hock, (paw[0] - 2, paw[1] + 1)],
                 [(56, 52), (50, 58), (32, 42), (20, 24), (14, 18), (16, 16)])


def _fore_path(j):
    sh, elbow, wrist, paw, _ = j
    return _limb([(sh[0] - 4, sh[1] - 6), elbow, (lerp(elbow[0], wrist[0], 0.5), lerp(elbow[1], wrist[1], 0.5)), wrist, (paw[0] - 3, paw[1] + 1)],
                 [(38, 52), (27, 31), (20, 20), (17, 17), (16, 17)])


def _paw(c, st, paw, toe, pal, seed):
    """A compact paw, toes to the right, (paw) = its middle; toe > 0 tips the toes down."""
    c.save()
    c.translate(*paw)
    c.rotate(toe)

    def path(cc):
        cc.move_to(-25, 6)
        cc.curve_to(-27, -12, -14, -24, 2, -24)
        cc.curve_to(12, -25, 20, -22, 25, -15)
        cc.curve_to(36, -16, 45, -6, 43, 5)
        cc.curve_to(43, 13, 37, 15, 30, 15)
        cc.line_to(-14, 15)
        cc.curve_to(-21, 15, -25, 12, -25, 6)
        cc.close_path()
    for cx in (41, 27):                                      # claws
        c.move_to(cx - 3, 6)
        c.curve_to(cx + 7, 5, cx + 9, 10, cx + 8, 15)
        c.curve_to(cx + 4, 14, cx, 13, cx - 4, 13)
        c.close_path()
        c.set_source_rgba(*CLAW)
        c.fill()
    path(c)
    c.set_source_rgba(*pal.base)
    c.fill()
    st.part(c, path, pal, 8, -4, 34, seed=seed)
    for gx in (12, 27):                                      # between the toes
        c.move_to(gx, -15)
        c.curve_to(gx + 6, -6, gx + 5, 5, gx + 1, 12)
        c.set_source_rgba(*pal.line[:3], 0.65)
        c.set_line_width(2.4)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()
    c.restore()


def _sock(c, path, paw, wrist, pal):
    """The cream of the paw runs a little way up the leg."""
    c.save()
    path(c)
    c.clip()
    qx, qy = lerp(paw[0], wrist[0], 0.25), lerp(paw[1], wrist[1], 0.25)
    g = cairo.RadialGradient(qx, qy, 14, qx, qy, 62)
    g.add_color_stop_rgba(0, *pal.base[:3], 0.95)
    g.add_color_stop_rgba(1, *pal.base[:3], 0)
    c.set_source(g)
    c.rectangle(qx - 70, qy - 70, 140, 140)
    c.fill()
    c.restore()


def _trunk(cc, br, dy_f, dy_h):
    smooth_path(cc, [(-190, -302 + dy_h), (-176, -342 + dy_h), (-130, -366 + dy_h), (-56, -362 + (dy_f + dy_h) / 2), (30, -360 + (dy_f + dy_h) / 2), (100, -378 + dy_f),
                     (158, -356 + dy_f), (186, -296 + dy_f), (176, -226 + dy_f), (136, -182 + dy_f + br), (66, -172 + br + dy_f), (-10, -186 + br), (-82, -212 + br * 0.5),
                     (-140, -226 + dy_h), (-178, -262 + dy_h)], closed=True)


HEAD_UP, HEAD_LOW = (248, -446, 0.0), (312, -176, 0.50)


def head_at(low=0.0, dist=0.0, walking=0.0):
    """Centre of the skull and its tilt."""
    k = ease(low)
    nod = 5 * math.cos(2 * TAU * dist / STRIDE + 0.8) * walking
    return lerp(HEAD_UP[0], HEAD_LOW[0], k) + 10 * walking * (1 - k), lerp(HEAD_UP[1], HEAD_LOW[1], k) + nod + 8 * walking * (1 - k), lerp(HEAD_UP[2], HEAD_LOW[2], k) + 0.03 * math.sin(
        TAU * dist / STRIDE) * walking


def to_world(x, y, s, p):
    return x + p[0] * s, y + p[1] * s


def ear_world(x, y, s, low=0.0, dist=0.0, walking=0.0, p=(-30, 20)):
    hx, hy, ha = head_at(low, dist, walking)
    q = rot_pt(p[0] * biscuit.HEAD_S, p[1] * biscuit.HEAD_S, ha)
    return to_world(x, y, s, (hx + q[0], hy + q[1]))


def _neck(hx, hy, ha, low, dy):
    """Neck from the withers and chest up into the skull, as one closed shape."""
    k = ease(low)
    bx, by = rot_pt(lerp(-62, -66, k), lerp(-58, -44, k), ha)
    tx, ty = rot_pt(lerp(26, 4, k), lerp(66, 84, k), ha)
    a, b = (hx + bx, hy + by), (hx + tx, hy + ty)
    up = [(58, -352 + dy), (lerp(112, 168, k), lerp(-384, -384, k) + dy), (a[0] - lerp(40, 62, k), a[1] + lerp(60, -34, k)), a]
    dn = [b, (b[0] - lerp(22, 30, k), b[1] + lerp(34, -8, k)), (lerp(206, 190, k), lerp(-316, -150, k) + dy), (lerp(184, 140, k), lerp(-262, -184, k) + dy)]

    def path(cc):
        cc.move_to(*up[0])
        cc.curve_to(*up[1], *up[2], *up[3])
        cc.line_to(hx, hy)
        cc.line_to(*b)
        cc.curve_to(*dn[1], *dn[2], *dn[3])
        cc.line_to(120, -230 + dy)
        cc.close_path()
    return path, up, dn


def _bez(p, u):
    v = 1 - u
    return tuple(v ** 3 * p[0][i] + 3 * v * v * u * p[1][i] + 3 * v * u * u * p[2][i] + u ** 3 * p[3][i] for i in (0, 1))


def _hair_flow(px, py):
    """Direction in which his coat lies: back along the body, down the legs and chest."""
    if py > -215:
        return math.pi * 0.56
    if px > 150:
        return math.pi * 0.66
    return math.pi * lerp(0.94, 0.74, clamp((py + 370) / 160))


def draw_dog(c, st, x, y, s, dist=0.0, walking=0.0, low=0.0, static=0.0, eyes=1.0, ear=0.0, happy=0.8, tongue=0.0, tail=0.0, wag=0.6, breathe=0.0,
             shadow=True, t=0.0, alpha=1.0, gape=0.0, sad=0.0, jerk=0.0, gulp=0.0, xray=None, xa=0.0, chew=0.0, look=(0.0, 0.0), front=None):
    ph = TAU * dist / STRIDE
    dy_h = 5 * math.cos(2 * ph + 0.4) * walking              # the croup and the withers rise and fall in turn
    dy_f = 5 * math.cos(2 * ph + 2.0) * walking
    br = 3 * breathe
    hx, hy, ha = head_at(low, dist, walking)
    hx, hy, ha = hx + 16 * jerk, hy + 26 * jerk, ha + 0.16 * jerk      # a cough throws the head forward and down
    br += 9 * max(0.0, -jerk) - 5 * max(0.0, jerk)
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    if shadow:
        st.shadow(c, 10, 4, 300, 24, 0.22)
        for key, fn in (("nh", _hind), ("nf", _fore), ("fh", _hind), ("ff", _fore)):     # a small dark contact under each paw that is down
            j = fn(dist, key, walking)
            hgt = clamp((-15 - j[3][1]) / 44)
            st.shadow(c, j[3][0] + 8, (2 if key[0] == "n" else -12), 48, 8, 0.34 * (1 - hgt))
    # ---- far legs
    c.save()
    c.translate(26, -13)
    for key, fn, pf, sd in (("fh", _hind, _hind_path, 1760), ("ff", _fore, _fore_path, 1764)):
        j = fn(dist, key, walking, (dy_h if key == "fh" else dy_f) + 8)
        path = pf(j)
        path(c)
        c.set_source_rgba(*FAR.base)
        c.fill()
        st.silhouette(c, [path], FAR, j[0][0], -150, 120, seed=sd)
        _sock(c, path, j[3], j[2], FAR_CREAM)
        _paw(c, st, j[3], j[4], FAR_CREAM, sd + 1)
    c.restore()
    # ---- tail: from the top of the rump, an easy upward curve
    sw = wag * math.sin(tail)
    tp = [(-168, -338 + dy_h), (-224, -356 + dy_h - 6 * sw), (-272 + 14 * sw, -396 - 14 * sw), (-292 + 46 * sw, -452 - 8 * sw), (-282 + 74 * sw, -500)]
    tail_path = _limb(tp, [(22, 22), (18, 19), (15, 17), (12, 13), (8.5, 8.5)])
    tail_path(c)
    c.set_source_rgba(*FUR.base)
    c.fill()
    st.silhouette(c, [tail_path, lambda cc: ellipse(cc, tp[-1][0], tp[-1][1], 8.6, 8.6)], FUR, -230, -420, 110, seed=1768)
    # ---- body, neck and the two near legs: one outline
    jh, jf = _hind(dist, "nh", walking, dy_h), _fore(dist, "nf", walking, dy_f)
    ph_, pf_ = _hind_path(jh), _fore_path(jf)
    neck, up, dn = _neck(hx, hy, ha, low, dy_f)
    trunk = lambda cc: _trunk(cc, br, dy_f, dy_h)
    paths = [trunk, neck, ph_, pf_]
    for p in paths:
        p(c)
        c.set_source_rgba(*FUR.base)
        c.fill()
    st.silhouette(c, paths, FUR, 0, -290, 250, seed=1770)
    # markings and light, inside the trunk and neck only
    c.push_group()
    for cx, cy, rx, ry, col, a in ((46, -172, 190, 46, CREAM.base, 0.95), (184, -232, 46, 104, CREAM.base, 0.62 * (1 - 0.7 * ease(low))), (206, -318, 40, 70, CREAM.base, 0.35 * (1 - ease(low))), (-60, -196, 110, 30, CREAM.base, 0.6),
                                   (0, -352, 200, 40, FUR.light, 0.55), (-30, -226, 120, 34, FUR.dark, 0.22)):
        g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
        g.add_color_stop_rgba(0, *col[:3], a)
        g.add_color_stop_rgba(0.55, *col[:3], a * 0.75)
        g.add_color_stop_rgba(1, *col[:3], 0)
        c.save()
        c.translate(cx, cy)
        c.scale(rx, ry)
        c.set_source(g)
        c.paint()
        c.restore()
    marks = c.pop_group()
    c.push_group()
    for p in (trunk, neck):
        p(c)
        c.set_source_rgba(1, 1, 1, 1)
        c.fill()
    both = c.pop_group()
    c.push_group()                                           # ... but never over the legs
    c.set_source(marks)
    c.mask(both)
    c.set_operator(cairo.OPERATOR_DEST_OUT)
    for p, y1 in ((ph_, -212), (pf_, -196)):
        p(c)
        g = cairo.LinearGradient(0, y1 - 50, 0, y1 + 10)
        g.add_color_stop_rgba(0, 0, 0, 0, 0)
        g.add_color_stop_rgba(1, 0, 0, 0, 1)
        c.set_source(g)
        c.fill()
    c.set_operator(cairo.OPERATOR_OVER)
    c.pop_group_to_source()
    c.paint()
    # soft contours: the shoulder, the thigh, the elbow fold
    sh, el = jf[0], jf[1]
    th = [(jh[0][0] + 58, jh[0][1] - 30), (jh[0][0] + 74, jh[0][1] + 24), (jh[1][0] + 30, jh[1][1] - 10)]
    for pts, a, w in (([(sh[0] - 48, sh[1] - 34), (sh[0] - 58, sh[1] + 20), (el[0] - 30, el[1] - 8)], 0.36, 3.2), (th, 0.36, 3.2),
                      ([(sh[0] + 44, sh[1] + 6), (sh[0] + 34, sh[1] + 44), (el[0] + 30, el[1] - 6)], 0.22, 2.6)):
        smooth_path(c, pts)
        c.set_source_rgba(*FUR.line[:3], a)
        c.set_line_width(w)
        c.stroke()
    r = rng(17)                                              # the coat: short hairs lying the way they grow
    c.push_group()
    for i in range(330):
        px, py = r.uniform(-200, 230), r.uniform(-470, -60)
        a, ln = _hair_flow(px, py) + r.uniform(-0.2, 0.2), r.uniform(8, 16)
        if static > 0:                                       # charged: the hairs lift
            a = lerp(a, -math.pi / 2 + r.uniform(-0.5, 0.5), 0.75 * static)
        c.move_to(px, py)
        c.line_to(px + math.cos(a) * ln, py + math.sin(a) * ln)
        c.set_source_rgba(*(FUR.line if i % 3 else FUR.light)[:3], 0.22 if i % 3 else 0.5)
        c.set_line_width(1.7)
        c.stroke()
    hairs = c.pop_group()
    c.push_group()
    for p in paths:
        p(c)
        c.set_source_rgba(1, 1, 1, 1)
        c.fill()
    allb = c.pop_group()
    c.set_source(hairs)
    c.mask(allb)
    for path, j, sd in ((ph_, jh, 1774), (pf_, jf, 1776)):
        _sock(c, path, j[3], j[2], CREAM)
        _paw(c, st, j[3], j[4], CREAM, sd)
    if 0 < gulp < 1:                                         # a swallow: the line of the throat bulges, and the bulge runs down
        u = 0.12 + 0.80 * gulp
        for du, rr in ((-0.10, 8), (-0.05, 13), (0, 16), (0.05, 13), (0.10, 8)):
            gx, gy = _bez(dn, clamp(u + du))
            c.arc(gx + 2, gy - 4, rr, 0, TAU)
            c.set_source_rgba(*mix(FUR.base, CREAM.base, 0.45 * (1 - u))[:3], 1)
            c.fill()
        bl = [(_bez(dn, clamp(u + d)), q) for d, q in ((-0.16, 0), (-0.08, 9), (0, 13.5), (0.08, 9), (0.16, 0))]
        smooth_path(c, [(q[0] + 2 + k * 0.5, q[1] + k * 0.8) for q, k in bl])
        c.set_source_rgba(*st.ink[:3], 0.85)
        c.set_line_width(4.2)
        c.stroke()
    if xray and xa > 0:
        c.push_group()
        c.set_source_rgba(*hexc("#f7e0d6"))
        c.paint()
        xray(c)
        c.pop_group_to_source()
        pic = c.get_source()
        c.save()
        c.push_group()
        for p in (trunk, neck):
            p(c)
            c.set_source_rgba(1, 1, 1, xa)
            c.set_operator(cairo.OPERATOR_SOURCE)
            c.fill()
        c.set_operator(cairo.OPERATOR_OVER)
        m_ = c.pop_group()
        c.set_source(pic)
        c.mask(m_)
        c.restore()
    # ---- collar, lying on the neck, and its tag
    ax, ay = _bez(up, lerp(0.56, 0.60, ease(low)))
    bx, by = _bez(dn, lerp(0.60, 0.42, ease(low)))
    ang = math.atan2(by - ay, bx - ax)
    mx, my = (ax + bx) / 2, (ay + by) / 2
    ln = math.hypot(bx - ax, by - ay) / 2 + 1
    c.save()
    c.translate(mx, my)
    c.rotate(ang)

    def band(cc):
        cc.move_to(-ln, -11)
        cc.curve_to(-ln * 0.4, 6, ln * 0.4, 6, ln, -11)
        cc.line_to(ln + 1, 9)
        cc.curve_to(ln * 0.4, 28, -ln * 0.4, 28, -ln - 1, 9)
        cc.close_path()
    band(c)
    c.set_source_rgba(*COLLAR.base)
    c.fill()
    st.part(c, band, COLLAR, 0, 6, 60, seed=1778)
    c.restore()
    tx, ty = mx + math.cos(ang) * ln * 0.72 - 8, my + math.sin(ang) * ln * 0.72 + 22
    c.save()
    c.translate(tx, ty)
    c.rotate(0.22 * math.sin(2 * ph + 0.9) * walking)
    c.arc(0, 2, 4, 0, TAU)
    c.set_source_rgba(*TAG.dark)
    c.set_line_width(3)
    c.stroke()
    st.ellipse(c, 0, 17, 13, 13, 0.0, TAG, seed=92)
    c.restore()
    # ---- head
    c.save()
    c.translate(hx, hy)
    c.rotate(ha)
    c.scale(biscuit.HEAD_S, biscuit.HEAD_S)
    if front:                                                # something held in front of the far side of his mouth (grass)
        front(c)
    head(c, st, eyes, ear + 0.7 * math.sin(2 * ph + 0.3) * walking - 1.6 * ha - 0.5 * jerk, happy, tongue, gape, sad, chew, look)
    c.restore()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


# ---------------------------------------------------------------- hands
KNIT = Palette("#7f9bb5", "#aec3d6", "#58738c", "#2c3d4e")


def hand(c, st, x, y, elbow, s=1.0):
    """The owner's hand (a jumper sleeve, not a vet's coat)."""
    person.draw_hand(c, st, x, y, elbow, s, sleeve=KNIT)


def pet_hand(c, st, x, y, ang=0.0, s=1.0, curl=0.0, arm=700, skin=None, flip=False):
    """The owner's open hand from above, fingers together, resting on him. (x, y) = the middle of the fingers; they point along
    `ang` (0 = to the left); the arm, in its blue sleeve, leaves the other way. curl 0..1 bends the fingertips (a rub)."""
    skin = skin or person.SKIN
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, -s if flip else s)                            # flip: the other hand, thumb on the other side
    f = [(-62, -34, 15), (-76, -11, 16), (-72, 13, 16), (-54, 35, 14)]        # tip x, y, half width
    fingers = []
    for tx_, ty_, w_ in f:
        tip = (tx_ + 20 * curl, ty_ + 5 * curl)
        fingers.append(_limb([(44, ty_ * 0.86), ((44 + tx_) / 2 - 4, ty_ * 0.95 - 2), tip], [(w_, w_), (w_, w_), (w_ * 0.86, w_ * 0.86)]))
        fingers.append(lambda cc, tip=tip, w_=w_: ellipse(cc, tip[0], tip[1], w_ * 0.95, w_ * 0.88))
    thumb = [_limb([(84, 42), (44, 66), (2, 66 + 6 * curl)], [(19, 19), (17, 17), (13, 13)]), lambda cc: ellipse(cc, 2, 66 + 6 * curl, 14.5, 13.5)]
    palm = [lambda cc: rounded_rect(cc, 22, -48, 98, 98, 34), lambda cc: rounded_rect(cc, 84, -36, 70, 70, 20)]
    sleeve = lambda cc: (cc.move_to(136, -50), cc.line_to(arm, -78), cc.line_to(arm, 78), cc.line_to(136, 50), cc.close_path())
    paths = palm + fingers + thumb
    for p in paths:
        c.new_path()
        p(c)
        c.set_source_rgba(*skin.base)
        c.fill()
    st.silhouette(c, paths, skin, 40, 0, 90, seed=2440)
    for (ax, ay, _), (bx, by, _) in zip(f, f[1:]):           # between the fingers
        st.line(c, [(max(ax, bx) + 12 + 20 * curl, (ay + by) / 2), (36, (ay + by) / 2 * 0.9)], 2.6, skin.line, 0.45)
    for tx_, ty_, w_ in f:                                   # nails
        ellipse(c, tx_ + 20 * curl, ty_ + 5 * curl, 7, w_ * 0.5)
        c.set_source_rgba(1, 0.93, 0.89, 0.5)
        c.fill()
    c.new_path()
    sleeve(c)
    c.set_source_rgba(*KNIT.base)
    c.fill()
    st.part(c, sleeve, KNIT, 240, 0, 120, seed=2441)
    cuff = lambda cc: rounded_rect(cc, 122, -55, 40, 110, 14)
    cuff(c)
    c.set_source_rgba(*KNIT.light)
    c.fill()
    st.part(c, cuff, KNIT, 142, 0, 50, seed=2442)
    for i in range(6):
        st.line(c, [(128, -42 + i * 17), (156, -42 + i * 17)], 2, KNIT.dark, 0.5)
    c.restore()


# ---------------------------------------------------------------- Biscuit lying down
LIE_UP, LIE_LOW = (236, -334, 0.0), (286, -232, 0.22)


def lie_head(low=0.0, lean=0.0):
    k = ease(low)
    return lerp(LIE_UP[0], LIE_LOW[0], k), lerp(LIE_UP[1], LIE_LOW[1], k) + 6 * abs(lean), lerp(LIE_UP[2], LIE_LOW[2], k) + 0.16 * lean


def lie_point(x, y, s, p, low=0.0, lean=0.0):
    """World point of a point on his head (p in the units of biscuit.draw_head; the near ear hangs round (-26, 20))."""
    hx, hy, ha = lie_head(low, lean)
    q = rot_pt(p[0] * biscuit.HEAD_S, p[1] * biscuit.HEAD_S, ha)
    return to_world(x, y, s, (hx + q[0], hy + q[1]))


LIE_PAW = (252, -20)


def draw_lie(c, st, x, y, s, eyes=1.0, low=0.0, lean=0.0, ear=0.0, happy=0.8, tongue=0.0, tail=0.0, wag=0.5, breathe=0.0, paw_up=0.0, alpha=1.0, gape=0.0, sad=0.0, jerk=0.0, look=(0.0, 0.0), deep=0.0):
    """Biscuit lying like a sphinx, facing right; (x, y) = the ground under the middle of his body. Same build as draw_dog:
    thigh folded with the knee forward and the hock flat behind it, elbows under the chest, forearms flat on the floor."""
    br = 4 * breathe
    hx, hy, ha = lie_head(low, lean)
    k_ = ease(deep)                                          # deep 0..1: the chin sinks onto his forelegs
    hx, hy, ha = lerp(hx, 300, k_), lerp(hy, -112, k_), lerp(ha, 0.10, k_)
    hx, hy, ha = hx + 14 * jerk, hy + 18 * jerk + 1.5 * breathe, ha + 0.14 * jerk
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    st.shadow(c, 20, 4, 330, 26, 0.24)
    # far foreleg
    far = _limb([(120, -60), (170, -38), (226, -32), (268, -27)], [(26, 26), (23, 23), (17, 17), (15, 15)])
    far(c)
    c.set_source_rgba(*FAR.base)
    c.fill()
    st.silhouette(c, [far], FAR, 190, -36, 60, seed=1801)
    _sock(c, far, (272, -27), (190, -34), FAR_CREAM)
    _paw(c, st, (274, -27), 0.0, FAR_CREAM, 1802)
    # tail, lying back along the floor, the end sweeping up and down
    sw = wag * math.sin(tail)
    tp = [(-170, -84), (-236, -52), (-296, -40 - 14 * max(0, sw)), (-350, -50 - 40 * max(0, sw)), (-392, -78 - 62 * max(0, sw))]
    tail_path = _limb(tp, [(24, 24), (19, 19), (16, 16), (12, 12), (8.5, 8.5)])
    tail_path(c)
    c.set_source_rgba(*FUR.base)
    c.fill()
    st.silhouette(c, [tail_path, lambda cc: ellipse(cc, tp[-1][0], tp[-1][1], 8.6, 8.6)], FUR, -270, -60, 110, seed=1803)

    def trunk(cc):
        smooth_path(cc, [(-200, -84), (-190, -148 - br), (-146, -192 - br), (-66, -206 - br), (24, -214 - br), (96, -242 - br), (156, -228), (190, -166), (188, -92),
                         (158, -30), (70, -8), (-50, -6), (-160, -14)], closed=True)

    def haunch(cc):
        smooth_path(cc, [(-196, -76), (-182, -132 - br), (-128, -168 - br), (-62, -158 - br), (-16, -114), (4, -64), (-14, -30), (-70, -14), (-150, -10), (-190, -34)], closed=True)
    neck, up, dn = _neck(hx, hy, ha, max(low * 0.4, deep), 132 + 26 * deep)
    foot = _limb([(-150, -24), (-104, -20), (-40, -16)], [(17, 17), (16, 15), (15, 15)])
    px_, py_ = LIE_PAW[0] - 14 * paw_up, LIE_PAW[1] - 96 * paw_up
    fore = _limb([(106, -66), (lerp(152, 158, paw_up), -34 - 26 * paw_up), (lerp(206, 206, paw_up), -24 - 62 * paw_up), (px_ - 4, py_)], [(34, 34), (25, 25), (17, 17), (15.5, 15.5)])
    paths = [trunk, neck, haunch, fore]
    for p in paths:
        p(c)
        c.set_source_rgba(*FUR.base)
        c.fill()
    st.silhouette(c, paths, FUR, 0, -130, 230, seed=1804)
    c.push_group()                                           # cream chest and belly, light along the back
    for cx, cy, rx, ry, col, a in ((196, -140, 48, 96, CREAM.base, 0.66), (214, -214, 40, 70, CREAM.base, 0.35), (24, -14, 96, 30, CREAM.base, 0.75), (-10, -200, 190, 34, FUR.light, 0.55)):
        g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
        g.add_color_stop_rgba(0, *col[:3], a)
        g.add_color_stop_rgba(0.55, *col[:3], a * 0.75)
        g.add_color_stop_rgba(1, *col[:3], 0)
        c.save()
        c.translate(cx, cy)
        c.scale(rx, ry)
        c.set_source(g)
        c.paint()
        c.restore()
    marks = c.pop_group()
    c.push_group()
    for p in (trunk, neck):
        p(c)
        c.set_source_rgba(1, 1, 1, 1)
        c.fill()
    both = c.pop_group()
    c.push_group()
    c.set_source(marks)
    c.mask(both)
    c.set_operator(cairo.OPERATOR_DEST_OUT)
    for p in (haunch, fore):
        p(c)
        c.set_source_rgba(0, 0, 0, 1)
        c.fill()
    c.set_operator(cairo.OPERATOR_OVER)
    c.pop_group_to_source()
    c.paint()
    for pts, a, w in (([(-128, -167 - br), (-62, -157 - br), (-16, -114), (4, -64), (-12, -32)], 0.62, 4.0),                 # the folded thigh
                      ([(52, -196), (44, -140), (70, -74), (112, -36)], 0.34, 3.2), ([(150, -60), (120, -38), (96, -34)], 0.3, 2.8)):
        smooth_path(c, pts)
        c.set_source_rgba(*FUR.line[:3], a)
        c.set_line_width(w)
        c.stroke()
    r = rng(18)
    c.push_group()
    for i in range(300):
        px, py = r.uniform(-200, 230), r.uniform(-330, -10)
        a, ln = math.pi * (0.90 if px < 150 else 0.66) + r.uniform(-0.2, 0.2), r.uniform(8, 16)
        c.move_to(px, py)
        c.line_to(px + math.cos(a) * ln, py + math.sin(a) * ln)
        c.set_source_rgba(*(FUR.line if i % 3 else FUR.light)[:3], 0.22 if i % 3 else 0.5)
        c.set_line_width(1.7)
        c.stroke()
    hairs = c.pop_group()
    c.push_group()
    for p in paths:
        p(c)
        c.set_source_rgba(1, 1, 1, 1)
        c.fill()
    allb = c.pop_group()
    c.set_source(hairs)
    c.mask(allb)
    heel = lambda cc: ellipse(cc, -150, -24, 18, 17)
    heel(c)
    c.set_source_rgba(*FUR.base)
    c.fill()
    foot(c)                                                  # the hind foot, flat on the floor in front of the hock
    c.set_source_rgba(*FUR.base)
    c.fill()
    st.silhouette(c, [foot, heel], FUR, -100, -20, 60, seed=1805)
    _sock(c, foot, (-36, -16), (-100, -20), CREAM)
    _paw(c, st, (-34, -15), 0.0, CREAM, 1806)
    _sock(c, fore, (px_, py_), (170, -34 - 40 * paw_up), CREAM)
    _paw(c, st, (px_ + 2, py_), 0.35 * paw_up, CREAM, 1807)
    ax, ay = _bez(up, 0.56)                                  # collar and tag, lying on the neck
    bx, by = _bez(dn, 0.60)
    ang = math.atan2(by - ay, bx - ax)
    mx, my = (ax + bx) / 2, (ay + by) / 2
    ln = math.hypot(bx - ax, by - ay) / 2 + 1
    c.save()
    c.translate(mx, my)
    c.rotate(ang)

    def band(cc):
        cc.move_to(-ln, -11)
        cc.curve_to(-ln * 0.4, 6, ln * 0.4, 6, ln, -11)
        cc.line_to(ln + 1, 9)
        cc.curve_to(ln * 0.4, 28, -ln * 0.4, 28, -ln - 1, 9)
        cc.close_path()
    band(c)
    c.set_source_rgba(*COLLAR.base)
    c.fill()
    st.part(c, band, COLLAR, 0, 6, 60, seed=1778)
    c.restore()
    tx, ty = mx + math.cos(ang) * ln * 0.72 - 8, my + math.sin(ang) * ln * 0.72 + 22
    c.arc(tx, ty + 2, 4, 0, TAU)
    c.set_source_rgba(*TAG.dark)
    c.set_line_width(3)
    c.stroke()
    st.ellipse(c, tx, ty + 17, 13, 13, 0.0, TAG, seed=92)
    c.save()
    c.translate(hx, hy)
    c.rotate(ha)
    c.scale(biscuit.HEAD_S, biscuit.HEAD_S)
    head(c, st, eyes, ear - 1.6 * ha - 0.5 * jerk, happy, tongue, gape, sad, 0.0, look)
    c.restore()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def lie_collar(x, y, s, low=0.0, lean=0.0, u=0.8):
    hx, hy, ha = lie_head(low, lean)
    _, up, dn = _neck(hx, hy, ha, low * 0.4, 132)
    a, b = _bez(up, 0.56), _bez(dn, 0.60)
    return to_world(x, y, s, (lerp(a[0], b[0], u), lerp(a[1], b[1], u)))




# ---------------------------------------------------------------- what is inside the standing dog (his local units)
LUNG = Palette("#f0a9ac", "#fcd6d4", "#c9767e", "#8e4650")
HEART = Palette("#c9414f", "#ee8a90", "#8c2230", "#5c141e")
GUTP = Palette("#ecc0a0", "#fbe2cc", "#c08c68", "#7d5238")
LIVER = Palette("#a8504a", "#cf827a", "#74302e", "#4a1c1c")
HEART_C = (104, -232)
PIPE_TOP = (222, -392)                                       # where throat and windpipe leave the picture, under the jaw
FOOD = [(262, -412), (226, -384), (186, -336), (130, -318), (74, -302), (40, -280), (22, -262)]
AIR = [(88, -286), (112, -300), (150, -312), (190, -352), (226, -396), (268, -420)]
GUT = [(14, -240), (-10, -222), (-40, -226), (-62, -250), (-40, -272), (-66, -292), (-104, -280), (-92, -248), (-112, -232), (-140, -252), (-128, -288), (-150, -312), (-176, -318), (-198, -316)]
BLOOD = [(-62, -250), (-30, -246), (6, -226), (40, -222), (70, -226), (98, -226)]
TRUNK_A = [(104, -254), (96, -284), (72, -300), (40, -306)]     # the vessel from the heart to the lungs
TWIGS = [[(96, -284), (118, -306), (142, -312)], [(72, -300), (64, -322), (40, -332)], [(40, -306), (14, -300), (0, -286)], [(72, -300), (56, -280), (40, -262)]]


def walk_path(path, u):
    """Point at share u of a smooth path."""
    seg = [math.dist(a, b) for a, b in zip(path, path[1:])]
    d = clamp(u) * sum(seg)
    for (a, b), L in zip(zip(path, path[1:]), seg):
        if d <= L:
            return lerp(a[0], b[0], d / L), lerp(a[1], b[1], d / L)
        d -= L
    return path[-1]


def insides(c, st, t, gut=1.0, heart=1.0, over=None, beat=None):
    """Soft map of his organs, seen from his right side."""
    br = 1 + 0.025 * math.sin(t * 2.0)
    c.save()

    def tube(path, w, pal, a=1.0):
        for col, k in ((pal.line, 1.0), (pal.base, 0.76), (pal.light, 0.22)):
            smooth_path(c, [(x, y - (w * 0.14 if k < 0.3 else 0)) for x, y in path])
            c.set_source_rgba(*col[:3], a)
            c.set_line_width(w * k)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.set_line_join(cairo.LINE_JOIN_ROUND)
            c.stroke()
    for i in range(6):                                       # ribs, far behind
        x = 10 + i * 26
        smooth_path(c, [(x + 8, -352), (x + 20, -290), (x + 4, -226), (x - 6, -196)])
        c.set_source_rgba(*hexc("#fff8f0")[:3], 0.75)
        c.set_line_width(9)
        c.stroke()

    def lung(cc):
        smooth_path(cc, [(84 + (x - 84) * br, -280 + (y + 280) * br) for x, y in
                         [(160, -306), (126, -338), (66, -342), (6, -324), (-22, -290), (-14, -262), (30, -240), (74, -232), (118, -226), (156, -244), (168, -276)]], closed=True)
    lung(c)
    c.set_source_rgba(*LUNG.base)
    c.fill()
    st.part(c, lung, LUNG, 76, -286, 96, seed=2730)
    c.save()
    lung(c)
    c.clip()
    r = rng(27)
    for _ in range(70):
        c.arc(r.uniform(-20, 166), r.uniform(-342, -228), r.uniform(2.5, 6), 0, TAU)
        c.set_source_rgba(1, 1, 1, 0.20)
        c.fill()
    c.restore()
    tube([(262, -410), (222, -380), (182, -330), (140, -306), (104, -296)], 17, Palette("#dfe3dc", "#ffffff", "#a9b3ac", "#6a766e"))     # windpipe, with its rings
    for i in range(12):
        x, y = walk_path([(256, -406), (222, -380), (182, -330), (140, -306), (108, -297)], i / 11)
        c.arc(x, y, 5.2, 0.6, 2.8)
        c.set_source_rgba(*hexc("#6a766e")[:3], 0.55)
        c.set_line_width(1.6)
        c.stroke()
    tube(FOOD, 12, GUTP)

    def liver(cc):
        smooth_path(cc, [(50, -258), (22, -268), (8, -240), (16, -206), (44, -198), (64, -218)], closed=True)
    st.part(c, liver, LIVER, 32, -232, 36, seed=2731)

    def stomach(cc):
        smooth_path(cc, [(34, -276), (6, -284), (-20, -262), (-18, -234), (4, -222), (22, -234), (16, -254)], closed=True)
    stomach(c)
    c.set_source_rgba(*GUTP.base)
    c.fill()
    st.part(c, stomach, GUTP, 6, -252, 36, seed=2732)
    tube(GUT, 19, GUTP, gut)
    tube(BLOOD, 8, Palette("#a33c50", "#d98492", "#6e2030", "#5c1826"))
    art = Palette("#b93b4c", "#e58a92", "#7c2030", "#5c1420")
    for tw in TWIGS:
        tube(tw, 7.5, art)
    tube(TRUNK_A, 14, art)
    b = 1 + 0.07 * max(0.0, math.sin(t * 7.2)) ** 4 if beat is None else beat

    def hrt(cc):
        cx, cy = HEART_C
        cc.save()
        cc.translate(cx, cy)
        cc.scale(b * 1.08, b * 1.08)
        cc.move_to(-24, -24)
        cc.curve_to(-4, -40, 30, -32, 32, -6)
        cc.curve_to(32, 16, 12, 34, -12, 38)
        cc.curve_to(-28, 26, -38, 0, -24, -24)
        cc.close_path()
        cc.restore()
    st.part(c, hrt, HEART, HEART_C[0], HEART_C[1], 40, seed=2733)
    ellipse(c, HEART_C[0] - 8, HEART_C[1] - 18, 11, 5, -0.4)
    c.set_source_rgba(1, 1, 1, 0.5)
    c.fill()
    if over:
        over(c)
    c.restore()


# ---------------------------------------------------------------- a fox at night
def draw_fox(c, st, x, y, s, dist, walking=1.0, night=1.0, low=0.15, t=0.0, flip=False):
    """A red fox: lighter than a dog, long thin black-stockinged legs, big pointed ears, narrow muzzle, thick white-tipped tail
    carried level. Same footfall order as the dog, smaller strides."""
    COAT = Palette(mix(hexc("#c8692f"), hexc("#3d4468"), 0.45 * night), mix(hexc("#e79a5c"), hexc("#5a6288"), 0.45 * night), mix(hexc("#8e431c"), hexc("#262c4c"), 0.45 * night), mix(hexc("#4c2410"), hexc("#171b33"), 0.5 * night))
    SOCK = Palette(mix(hexc("#3a2a26"), hexc("#20253f"), 0.5 * night))
    PALE = mix(hexc("#fbf0de"), hexc("#8f9ac0"), 0.45 * night)
    c.save()
    c.translate(x, y)
    c.scale(-s if flip else s, s)
    c.push_group()
    ph = TAU * dist / STRIDE
    st.shadow(c, 0, 4, 250, 18, 0.28)

    def leg_path(fn, key, dx):
        j = fn(dist, key, walking)
        return j, _limb([(j[0][0] * 0.92 + dx, -246), (j[1][0] * 0.95 + dx, j[1][1] * 0.88), (j[2][0] * 0.95 + dx, j[2][1]), (j[3][0] * 0.95 + dx, j[3][1] + 6)],
                        [(34, 36), (17, 19), (9, 10), (9, 9)] if fn is _hind else [(24, 30), (15, 16), (9, 9), (9, 9)])

    def stocking(j, thin, dx):
        c.save()
        thin(c)
        c.clip()
        g = cairo.LinearGradient(0, -128, 0, -84)
        g.add_color_stop_rgba(0, *SOCK.base[:3], 0)
        g.add_color_stop_rgba(1, *SOCK.base[:3], 0.95)
        c.set_source(g)
        c.paint()
        c.restore()
        ellipse(c, j[3][0] * 0.95 + dx + 9, j[3][1] + 7, 18, 8.5, j[4])
        c.set_source_rgba(*SOCK.base)
        c.fill()

    def leg(fn, key, dx, dark):
        j, thin = leg_path(fn, key, dx)
        pal = Palette(mix(COAT.base, COAT.dark, 0.6), COAT.light, COAT.dark, COAT.line)
        thin(c)
        c.set_source_rgba(*pal.base)
        c.fill()
        st.silhouette(c, [thin], pal, 0, -120, 90, seed=2740)
        stocking(j, thin, dx)
    leg(_hind, "fh", 16, True)
    leg(_fore, "ff", 16, True)
    sw = 8 * math.sin(ph + 1)
    tail = _limb([(-150, -262), (-214, -232 + sw * 0.4), (-296, -206 + sw), (-372, -200 + sw * 1.4), (-420, -206 + sw * 1.6)], [(15, 15), (27, 27), (36, 38), (28, 30), (5, 5)])
    tail(c)
    c.set_source_rgba(*COAT.base)
    c.fill()
    st.silhouette(c, [tail], COAT, -290, -210, 90, seed=2741)
    c.save()
    tail(c)
    c.clip()
    g = cairo.LinearGradient(-350, 0, -384, 0)
    g.add_color_stop_rgba(0, *PALE[:3], 0)
    g.add_color_stop_rgba(1, *PALE[:3], 1)
    c.set_source(g)
    c.paint()
    c.restore()
    nod = 4 * math.cos(2 * ph)
    hx, hy = 232, lerp(-330, -230, low) + nod

    def trunk(cc):
        smooth_path(cc, [(-172, -262), (-140, -306), (-60, -304), (40, -300), (112, -312), (160, -290), (166, -234), (120, -190), (40, -186), (-50, -206), (-140, -214)], closed=True)

    def neck(cc):
        (cc.move_to(60, -296), cc.curve_to(120, -306, 160, hy - 10, hx - 40, hy - 36), cc.line_to(hx + 10, hy + 32), cc.curve_to(196, hy + 60, 182, -236, 140, -200), cc.close_path())

    def skull(cc):
        cc.move_to(hx - 50, hy - 28)
        cc.curve_to(hx - 20, hy - 54, hx + 28, hy - 42, hx + 48, hy - 12)
        cc.curve_to(hx + 80, hy - 4, hx + 104, hy + 8, hx + 110, hy + 16)
        cc.curve_to(hx + 108, hy + 26, hx + 70, hy + 34, hx + 30, hy + 38)
        cc.curve_to(hx - 20, hy + 46, hx - 62, hy + 24, hx - 50, hy - 28)
        cc.close_path()

    def ear(dx, k):
        return lambda cc: (cc.move_to(hx + dx - 24, hy - 26), cc.curve_to(hx + dx - 22, hy - 62, hx + dx - 10, hy - 88 * k, hx + dx - 2, hy - 98 * k),
                           cc.curve_to(hx + dx + 14, hy - 76, hx + dx + 22, hy - 52, hx + dx + 22, hy - 30), cc.close_path())
    ear(22, 0.96)(c)
    c.set_source_rgba(*SOCK.base)
    c.fill()
    near = [leg_path(_hind, "nh", 0), leg_path(_fore, "nf", 0)]
    paths = [trunk, neck, skull, ear(-8, 1.0), near[0][1], near[1][1]]
    for p in paths:
        p(c)
        c.set_source_rgba(*COAT.base)
        c.fill()
    st.silhouette(c, paths, COAT, 0, -250, 150, seed=2742)
    c.save()                                                 # white cheek, throat and chest
    skull(c)
    c.clip()
    smooth_path(c, [(hx + 116, hy + 14), (hx + 40, hy + 12), (hx - 8, hy + 20), (hx - 46, hy + 52), (hx + 110, hy + 50)], closed=True)
    c.set_source_rgba(*PALE)
    c.fill()
    c.restore()
    smooth_path(c, [(hx - 30, hy + 34), (hx + 4, hy + 30), (176, -240), (162, -206), (148, -230)], closed=True)
    c.set_source_rgba(*PALE[:3], 0.9)
    c.fill()
    ellipse(c, hx + 108, hy + 14, 8.5, 7)
    c.set_source_rgba(*hexc("#14131c"))
    c.fill()
    st.eye(c, hx + 32, hy - 8, 7.5, 1.0, (0.5, 0.3))
    for j, thin in near:
        stocking(j, thin, 0)
    c.pop_group_to_source()
    c.paint()
    c.restore()


def droppings(c, x, y, s=1.0, seed=3, steam=False, pal=("#5b4433", "#8a6c52", "#36261b")):
    """Two or three uneven pieces, one with a twisted end and berry seeds in it. Small and plain."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    ellipse(c, 4, 2, 74, 9)
    c.set_source_rgba(0.12, 0.08, 0.04, 0.28)
    c.fill()
    r = rng(seed)
    for pts, w in (([(-58, -13), (-30, -17), (2, -13)], 27), ([(6, -12), (34, -15), (58, -11), (74, -20)], 22), ([(-30, -30), (-4, -36), (24, -31)], 23)):
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        for col, ww in ((pal[2], w + 6), (pal[0], w)):
            for q in range(len(pts) - 1):
                c.move_to(*pts[q])
                c.line_to(*pts[q + 1])
                c.set_source_rgba(*hexc(col))
                c.set_line_width(ww * (0.45 if len(pts) == 4 and q == 2 else 1))
                c.stroke()
        for q in range(len(pts) - 1):
            for k in (0.3, 0.75):
                px, py = lerp(pts[q][0], pts[q + 1][0], k), lerp(pts[q][1], pts[q + 1][1], k)
                c.new_sub_path()
                c.arc(px, py + 1, w * 0.36, -2.2, -0.9)
                c.set_source_rgba(*hexc(pal[1])[:3], 0.8)
                c.set_line_width(3)
                c.stroke()
                c.new_sub_path()
                c.arc(px + r.uniform(-6, 6), py + r.uniform(-3, 6), 2.2, 0, TAU)
                c.set_source_rgba(*hexc("#d9b98a")[:3], 0.8)
                c.fill()
    c.restore()


# ---------------------------------------------------------------- garden things
BOWL = Palette("#5f8fa8", "#a6c9d8", "#3c6378", "#213a48")
BALL = Palette("#d94f45", "#f59a8c", "#98302c", "#5a1a18")


def bowl(c, st, x, y, s=1.0, water=True, ang=0.0):
    """His water bowl; (x, y) = middle of the foot."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    st.shadow(c, 0, 3, 130, 14, 0.25)

    def side(cc):
        cc.move_to(-92, -62)
        cc.line_to(92, -62)
        cc.curve_to(98, -30, 112, -12, 116, 0)
        cc.line_to(-116, 0)
        cc.curve_to(-112, -12, -98, -30, -92, -62)
        cc.close_path()
    side(c)
    c.set_source_rgba(*BOWL.base)
    c.fill()
    st.part(c, side, BOWL, 0, -30, 100, seed=2750)
    ellipse(c, 0, -62, 93, 19)
    c.set_source_rgba(*BOWL.light)
    c.fill_preserve()
    c.set_source_rgba(*BOWL.line)
    c.set_line_width(4)
    c.stroke()
    ellipse(c, 0, -59, 78, 13)
    c.set_source_rgba(*(hexc("#bfe0ea") if water else BOWL.dark))
    c.fill()
    if water:
        ellipse(c, -24, -61, 26, 3.5)
        c.set_source_rgba(1, 1, 1, 0.7)
        c.fill()
    c.restore()


def ball(c, st, x, y, r=48, ang=0.0):
    """His rubber ball; (x, y) = middle."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.arc(0, 0, r, 0, TAU)
    c.set_source_rgba(*BALL.base)
    c.fill()
    st.ellipse(c, 0, 0, r, r, 0, BALL, seed=2751)
    c.save()
    c.arc(0, 0, r, 0, TAU)
    c.clip()
    smooth_path(c, [(-r * 1.1, -r * 0.1), (-r * 0.3, r * 0.28), (r * 0.4, r * 0.2), (r * 1.1, -r * 0.3)])
    c.set_source_rgba(*hexc("#fbeedb"))
    c.set_line_width(r * 0.30)
    c.stroke()
    c.restore()
    ellipse(c, -r * 0.35, -r * 0.5, r * 0.22, r * 0.12, -0.5)
    c.set_source_rgba(1, 1, 1, 0.55)
    c.fill()
    c.restore()


def treat(c, st, x, y, s=1.0, ang=0.0, bite=0.0):
    """A bone-shaped dog biscuit."""
    pal = Palette("#d9a55c", "#f3cf94", "#a87434", "#6a4318")
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    paths = [lambda cc: rounded_rect(cc, -30, -12, 60, 24, 8)] + [(lambda cc, a=a, b=b: ellipse(cc, a * 32, b * 11, 14, 13)) for a in (-1, 1) for b in (-1, 1)]
    if bite > 0:
        c.rectangle(-60, -40, 120 * (1 - bite), 80)
        c.clip()
    for p in paths:
        p(c)
        c.set_source_rgba(*pal.base)
        c.fill()
    st.silhouette(c, paths, pal, 0, 0, 36, seed=2752)
    for dx in (-12, 2, 16):
        c.arc(dx, 0, 2.4, 0, TAU)
        c.set_source_rgba(*pal.dark)
        c.fill()
    c.restore()
