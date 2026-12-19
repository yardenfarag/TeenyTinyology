"""Episode art: Biscuit on his feet (walking, standing, sniffing), hands, rabbit fur, balloon, tweezers.

Biscuit standing. He must be the same dog as characters/biscuit.py: same head (his own draw_head at HEAD_S), same coat,
cream belly and paws, teal collar, gold tag, floppy chocolate ears. Must-haves, from side photos of a vizsla, a beagle and
a Labrador and from dog gait data (a walk is a "lateral sequence": hind foot, then the front foot of the SAME side):
  1. body a little longer than tall; chest deep, reaching down to the elbows; belly line rising toward the groin;
  2. front leg straight under the shoulder: elbow points BACK, close to the chest; the wrist (carpus) sits low and folds
     backward when the foot is lifted;
  3. hind leg a Z: knee (stifle) points FORWARD, high in the flank; hock points BACK, well above the ground;
  4. he stands on his toes: compact cat-like paws, arched toes, small dark claws;
  5. footfalls: near hind, near front, far hind, far front, a quarter of a stride apart; each paw is down about 64 % of
     the time and does not slide; the hind paw lands close to where the front paw of that side just left;
  6. shoulder blade swings with the front leg, the hips tip a little, the head nods gently and is carried forward;
  7. the tail comes off the top of the rump in line with the back, carried in an easy curve, wagging;
  8. far legs darker, further up the picture.

draw_dog(c, st, x, y, s, dist=..., walking=0..1, low=0..1 (nose to the ground), static=0..1 (fur on end), ...)
    faces right; (x, y) = the ground under the middle of his body. For planted feet move x by exactly d(dist) * s.
"""
import math

import cairo

from characters import biscuit, person
from engine.core import TAU, Palette, clamp, ease, ellipse, hexc, lerp, mix, prog, rng, rot_pt, rounded_rect, smooth_path

FUR, CREAM, COLLAR, TAG = biscuit.FUR, biscuit.CREAM, biscuit.COLLAR, biscuit.TAG
FAR = Palette("#b9864e", "#d8ab74", "#8a5a30", "#5a381c")
FAR_CREAM = Palette("#e2d0b4", "#f2e6d0", "#c4ae8a", "#7a6442")
CLAW = hexc("#4a3a33")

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


HEAD_UP, HEAD_LOW = (248, -446, 0.0), (338, -140, 0.56)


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
    up = [(58, -352 + dy), (lerp(112, 150, k), lerp(-384, -372, k) + dy), (a[0] - lerp(40, 70, k), a[1] + lerp(60, -62, k)), a]
    dn = [b, (b[0] - lerp(22, 30, k), b[1] + lerp(34, -8, k)), (lerp(206, 196, k), lerp(-316, -142, k) + dy), (lerp(184, 140, k), lerp(-262, -184, k) + dy)]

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
             shadow=True, t=0.0, alpha=1.0):
    ph = TAU * dist / STRIDE
    dy_h = 5 * math.cos(2 * ph + 0.4) * walking              # the croup and the withers rise and fall in turn
    dy_f = 5 * math.cos(2 * ph + 2.0) * walking
    br = 3 * breathe
    hx, hy, ha = head_at(low, dist, walking)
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
    if static > 0:
        _static_fringe(c, static, t, dy_f, dy_h, br)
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
    # ---- collar, lying on the neck, and its tag
    ax, ay = _bez(up, lerp(0.56, 0.70, ease(low)))
    bx, by = _bez(dn, lerp(0.60, 0.36, ease(low)))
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
    q = lerp(0.72, 0.94, ease(low))                          # the tag hangs from the lowest point of the collar
    tx, ty = mx + math.cos(ang) * ln * q - 8 * (1 - ease(low)), my + math.sin(ang) * ln * q + lerp(22, 16, ease(low))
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
    biscuit.draw_head(c, st, 0, 0, eyes, ear + 0.7 * math.sin(2 * ph + 0.3) * walking - 1.6 * ha, happy, tongue)
    c.restore()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def _static_fringe(c, k, t, dy_f, dy_h, br):
    """Hair standing on end along his back, rump and flank."""
    top = [(-190, -302 + dy_h), (-176, -342 + dy_h), (-130, -366 + dy_h), (-56, -362), (30, -360), (74, -366 + dy_f)]
    low = [(130, -184 + dy_f), (66, -172 + br), (-10, -186 + br), (-70, -208 + br)]
    r = rng(44)
    for poly, sgn in ((top, -1), (low, 1)):
        for (x0, y0), (x1, y1) in zip(poly, poly[1:]):
            n = max(4, int(math.hypot(x1 - x0, y1 - y0) / 5))
            nx, ny = (y1 - y0), -(x1 - x0)
            d = math.hypot(nx, ny) or 1
            nx, ny = nx / d, ny / d
            if ny * sgn < 0:
                nx, ny = -nx, -ny
            for i in range(n * 2):
                u = (i + r.random()) / (n * 2)
                px, py = lerp(x0, x1, u), lerp(y0, y1, u)
                ln = k * r.uniform(12, 40)
                w = r.uniform(-0.45, 0.45) + 0.12 * math.sin(t * 9 + i * 1.7)
                ex, ey = px + (nx - ny * w) * ln, py + (ny + nx * w) * ln
                mx, my = px + nx * ln * 0.55, py + ny * ln * 0.55
                for lw, col in ((3.4, FUR.line), (1.6, FUR.base if i % 3 else FUR.light)):      # fine, tapering hairs
                    qx, qy = -ny * lw, nx * lw
                    bx, by = px - nx * 8, py - ny * 8
                    c.move_to(bx + qx, by + qy)
                    c.curve_to(mx + qx * 0.7, my + qy * 0.7, mx + qx * 0.5, my + qy * 0.5, ex, ey)
                    c.curve_to(mx - qx * 0.5, my - qy * 0.5, mx - qx * 0.7, my - qy * 0.7, bx - qx, by - qy)
                    c.close_path()
                    c.set_source_rgba(*col)
                    c.fill()


# ---------------------------------------------------------------- props
KNIT = Palette("#7f9bb5", "#aec3d6", "#58738c", "#2c3d4e")
RABBIT = Palette("#a89684", "#d2c4b2", "#776654", "#43372b")
STEEL = Palette("#b9c2c8", "#eef3f6", "#7f8a92", "#3f4950")


def hand(c, st, x, y, elbow, s=1.0):
    """The owner's hand (a jumper sleeve, not a vet's coat)."""
    person.draw_hand(c, st, x, y, elbow, s, sleeve=KNIT)


def tweezers(c, x, y, s=1.0, gap=10.0, ang=0.0, length=420):
    """Fine-tipped tweezers, tips at (x, y) pointing down-left to up-right along `ang` (0 = straight up). gap = opening at the tips."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    for m in (-1, 1):
        g = gap / 2

        def arm(cc, m=m, g=g):
            cc.move_to(m * g, 0)
            cc.curve_to(m * (g + 5), -60, m * (g * 0.5 + 34), -150, m * 22, -length)
            cc.line_to(m * 4, -length)
            cc.curve_to(m * (g * 0.4 + 16), -150, m * (g - 1), -64, m * (g - 2 if g > 2 else 0), -2)
            cc.close_path()
        arm(c)
        c.set_source_rgba(*STEEL.base)
        c.fill_preserve()
        c.set_source_rgba(*STEEL.line)
        c.set_line_width(3)
        c.stroke()
        c.move_to(m * (g + 8), -70)
        c.curve_to(m * (g * 0.5 + 27), -150, m * (g * 0.5 + 24), -200, m * 15, -length + 20)
        c.set_source_rgba(*STEEL.light)
        c.set_line_width(4)
        c.stroke()
    c.restore()


def rabbit_fur(c, st, x, y, w, t, charge=0.0, seed=5):
    """A pad of rabbit fur, fur side down, hanging from (x, y) = middle of its top edge. Soft, dense, fine hair: grey-brown
    below, sandy tips. `charge` makes the long hairs at the bottom stand out straight."""
    r = rng(seed)
    h = w * 0.30

    def pad(cc):
        smooth_path(cc, [(x - w * 0.47, y + h * 0.3), (x - w * 0.36, y + 3), (x - w * 0.1, y - 5), (x + w * 0.2, y + 2), (x + w * 0.42, y + 6), (x + w * 0.49, y + h * 0.4),
                         (x + w * 0.42, y + h * 0.9), (x + w * 0.1, y + h), (x - w * 0.2, y + h * 0.96), (x - w * 0.43, y + h * 0.85)], closed=True)
    pad(c)
    c.set_source_rgba(*RABBIT.dark)
    c.fill()
    n = int(w * 5.2)
    for i in range(n):
        v = i / n                                            # from the bottom row up, like roof tiles
        u = r.uniform(-1, 1)
        edge = math.sqrt(max(0.0, 1 - u * u))
        px = x + u * w * 0.49
        py = y + h * lerp(1.0, 0.02, v) * (0.35 + 0.65 * edge) + h * 0.12 * (1 - edge)
        low = 1 - v
        ln = r.uniform(26, 44) + 26 * low * edge
        a = math.pi / 2 - 0.62 * u * abs(u) + r.uniform(-0.30, 0.30) * (1 - 0.7 * charge * low) + 0.035 * math.sin(t * 2.6 + px * 0.03)
        nx, ny = math.cos(a), math.sin(a)
        ex, ey = px + nx * ln, py + ny * ln
        k = r.random()
        col = mix(mix(RABBIT.dark, RABBIT.base, clamp(v * 2.2)), RABBIT.light, k * 0.75) if v > 0.05 else RABBIT.line
        q = r.uniform(1.5, 2.6)
        c.move_to(px - ny * q, py + nx * q)
        c.curve_to(px + nx * ln * 0.5 - ny * q, py + ny * ln * 0.5 + nx * q, ex, ey - 4, ex, ey)
        c.curve_to(ex, ey - 4, px + nx * ln * 0.5 + ny * q, py + ny * ln * 0.5 - nx * q, px + ny * q, py - nx * q)
        c.close_path()
        c.set_source_rgba(*col[:3], 0.95)
        c.fill()


def pet_hand(c, st, x, y, ang=0.0, s=1.0, curl=0.0, arm=700, skin=None, flip=False, bend=0.0):
    """The owner's open hand from above, fingers together, resting on him. (x, y) = the middle of the fingers; they point along
    `ang` (0 = to the left); the arm, in its blue sleeve, leaves the other way and bends
    at the elbow (`bend`, px sideways at the far end). curl 0..1 bends the fingertips (a rub)."""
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
    # a relaxed arm: the forearm, a soft elbow, then the upper arm. bend = how far the shoulder end swings sideways
    el = 136 + (arm - 136) * 0.42
    sleeve = _limb([(132, 0), (lerp(136, el, 0.55), -0.02 * bend), (el, 0.10 * bend), (lerp(el, arm, 0.45), 0.46 * bend), (arm, bend)], [(43, 43), (47, 47), (53, 53), (56, 56), (62, 62)])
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
    for d, al in ((-46, 0.40), (-8, 0.55), (34, 0.40)):      # folds at the elbow
        sg = 1 if bend >= 0 else -1
        smooth_path(c, [(el + d, 0.10 * bend + sg * 49), (el + d + 12, 0.10 * bend + sg * 22), (el + d + 34, 0.10 * bend - sg * 6)])
        c.set_source_rgba(*KNIT.dark[:3], al)
        c.set_line_width(4)
        c.stroke()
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


def draw_lie(c, st, x, y, s, eyes=1.0, low=0.0, lean=0.0, ear=0.0, happy=0.8, tongue=0.0, tail=0.0, wag=0.5, breathe=0.0, paw_up=0.0, alpha=1.0):
    """Biscuit lying like a sphinx, facing right; (x, y) = the ground under the middle of his body. Same build as draw_dog:
    thigh folded with the knee forward and the hock flat behind it, elbows under the chest, forearms flat on the floor."""
    br = 4 * breathe
    hx, hy, ha = lie_head(low, lean)
    hy += 1.5 * breathe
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
    neck, up, dn = _neck(hx, hy, ha, low * 0.4, 132)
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
    biscuit.draw_head(c, st, 0, 0, eyes, ear - 1.6 * ha, happy, tongue)
    c.restore()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


EAR_IN = Palette("#e9b49c", "#f7d3c2", "#c98a70", "#6b3a26")


def lift_ear(c, st, x, y, s, k, low=0.0, lean=0.0, breathe=0.0):
    """Draw over draw_lie: his near ear folded up by k (0 hanging .. 1 up, its pale inside and the ear opening showing).
    Returns the world point of the ear's tip, where the fingers hold it."""
    hx, hy, ha = lie_head(low, lean)
    hy += 1.5 * breathe
    sy = lerp(1.0, -0.92, ease(k))                           # the flap swings up round its root: seen end-on half way
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.translate(hx, hy)
    c.rotate(ha)
    c.scale(biscuit.HEAD_S, biscuit.HEAD_S)
    c.save()                                                 # the side of his head, which the ear was covering
    c.rectangle(-72, -70, 92, 134)
    c.clip()
    ellipse(c, 0, 0, 88, 78)
    c.clip()
    st.fill_only(c, lambda cc: ellipse(cc, 0, 0, 92, 82), FUR, 0, 0, 92, seed=82)
    c.restore()
    if k > 0.25:                                             # the opening, with soft hair round it
        a = ease(prog(k, 0.25, 0.7))
        for rx, ry, col, al in ((25, 33, EAR_IN.base, 1), (17, 25, EAR_IN.dark, 0.9), (8, 15, hexc("#5a2c20"), 0.9)):
            ellipse(c, -24, -22, rx, ry, 0.15)
            c.set_source_rgba(*col[:3], al * a)
            c.fill()
        for i in range(9):
            q = -2.6 + i * 0.28
            c.move_to(-24 + 25 * math.cos(q), -22 + 33 * math.sin(q))
            c.line_to(-24 + 13 * math.cos(q + 0.25), -22 + 18 * math.sin(q + 0.25))
            c.set_source_rgba(*FUR.light[:3], 0.8 * a)
            c.set_line_width(2)
            c.stroke()
    c.translate(-30, -56)
    c.rotate(-0.30 * ease(k))
    flip = -1 if sy < 0 else 1
    h = max(abs(sy), 0.10)

    def flap(cc):
        cc.move_to(-10, 0)
        cc.curve_to(30, -14 * h * flip, 44, 10 * h * flip, 36, 60 * h * flip)
        cc.curve_to(30, 100 * h * flip, 6, 116 * h * flip, -14, 104 * h * flip)
        cc.curve_to(-32, 90 * h * flip, -34, 40 * h * flip, -10, 0)
        cc.close_path()
    pal = biscuit.EAR if sy > 0 else EAR_IN
    flap(c)
    c.set_source_rgba(*pal.base)
    c.fill()
    st.part(c, flap, pal, 6, 50 * h * flip, 60, seed=85)
    if sy < 0:                                               # a rim of the brown outside
        flap(c)
        c.set_source_rgba(*biscuit.EAR.base[:3], 0.9)
        c.set_line_width(7)
        c.stroke()
    tip = c.user_to_device(-2, 100 * h * flip)
    c.restore()
    return c.device_to_user(*tip)


def collar_over(c, st, x, y, s, low=0.0, lean=0.0, lift=0.0, breathe=0.0, u0=0.16, u1=1.0):
    """The lower part of his collar again, drawn OVER fingers that are slipped under it; lift = px it is held away from the neck."""
    hx, hy, ha = lie_head(low, lean)
    hy += 1.5 * breathe
    _, up, dn = _neck(hx, hy, ha, low * 0.4, 132)
    a, b = _bez(up, 0.56), _bez(dn, 0.60)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    nx, ny = -math.sin(ang), math.cos(ang)
    c.save()
    c.translate(x, y)
    c.scale(s, s)

    def p(u, off):
        arc = math.sin(math.pi * clamp((u - u0) / (u1 - u0)))
        sag = 4 * (1 - (2 * u - 1) ** 2)
        d = off + sag + lift * arc
        return lerp(a[0], b[0], u) + nx * d, lerp(a[1], b[1], u) + ny * d
    us = [u0 + (u1 - u0) * i / 10 for i in range(11)]

    def band(cc):
        smooth_path(cc, [p(u, -11) for u in us])
        for u in us[::-1]:
            cc.line_to(*p(u, 11 + 8 * (1 - (2 * u - 1) ** 2)))
        cc.close_path()
    band(c)
    c.set_source_rgba(*COLLAR.base)
    c.fill()
    st.part(c, band, COLLAR, *p(0.5, 4), 60, seed=1778)
    for off in (-11, 11):
        smooth_path(c, [p(u, off + (8 * (1 - (2 * u - 1) ** 2) if off > 0 else 0)) for u in us])
        c.set_source_rgba(*COLLAR.line[:3], 0.9)
        c.set_line_width(4)
        c.stroke()
    c.restore()


def lie_collar(x, y, s, low=0.0, lean=0.0, u=0.8):
    hx, hy, ha = lie_head(low, lean)
    _, up, dn = _neck(hx, hy, ha, low * 0.4, 132)
    a, b = _bez(up, 0.56), _bez(dn, 0.60)
    return to_world(x, y, s, (lerp(a[0], b[0], u), lerp(a[1], b[1], u)))


def balloon(c, st, x, y, r, t):
    pal = Palette("#e5736b", "#ffb9b0", "#b5453f", "#6e211d")

    def path(cc):
        cc.move_to(x, y + r * 1.12)
        cc.curve_to(x - r * 0.75, y + r * 0.85, x - r * 1.05, y + r * 0.1, x - r * 0.95, y - r * 0.25)
        cc.curve_to(x - r * 0.8, y - r * 1.15, x + r * 0.8, y - r * 1.15, x + r * 0.95, y - r * 0.25)
        cc.curve_to(x + r * 1.05, y + r * 0.1, x + r * 0.75, y + r * 0.85, x, y + r * 1.12)
        cc.close_path()
    path(c)
    c.set_source_rgba(*pal.base)
    c.fill()
    st.part(c, path, pal, x, y, r, seed=1795)
    ellipse(c, x - r * 0.38, y - r * 0.42, r * 0.16, r * 0.28, 0.5)
    c.set_source_rgba(1, 1, 1, 0.55)
    c.fill()
    c.move_to(x - 8, y + r * 1.2)
    c.line_to(x + 8, y + r * 1.2)
    c.line_to(x, y + r * 1.06)
    c.close_path()
    c.set_source_rgba(*pal.dark)
    c.fill()


def sparks(c, t, pts, a=1.0, size=30, seed=3):
    """Static crackles near `pts`: little jagged flashes with a white core and a gold edge, blinking on and off out of step."""
    if a <= 0:
        return
    for i, (px, py) in enumerate(pts):
        on = math.sin(t * 10 + i * 2.7 + seed)
        if on < -0.15:
            continue
        r = rng(int(t * 8) * 31 + i * 7 + seed)
        an = r.uniform(-2.4, -0.7)
        q = [(px, py)]
        for j in range(4):
            an += (1.05 if j % 2 else -1.05) + r.uniform(-0.2, 0.2)
            q.append((q[-1][0] + math.cos(an) * size, q[-1][1] + math.sin(an) * size))
        al = a * min(1, (on + 0.15) * 3)
        for w, col in ((size * 0.62, (1, 0.93, 0.55, 0.30)), (size * 0.34, (0.80, 0.50, 0.06, 1)), (size * 0.24, (1.0, 0.82, 0.22, 1)), (size * 0.11, (1, 1, 0.95, 1))):
            c.move_to(*q[0])
            for p in q[1:]:
                c.line_to(*p)
            c.set_source_rgba(*col[:3], col[3] * al)
            c.set_line_width(w)
            c.set_line_join(cairo.LINE_JOIN_ROUND)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke()


def pull_lines(c, t, x0, y0, x1, y1, a=1.0, n=4, spread=80):
    """The pull itself: soft curved dashes drifting across the gap from (x0, y0) to (x1, y1)."""
    if a <= 0:
        return
    c.save()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        v = (i + 0.5) / n * 2 - 1
        c.move_to(x0, y0 + v * spread * 0.45)
        c.curve_to(lerp(x0, x1, 0.35), lerp(y0, y1, 0.35) + v * spread * 1.2, lerp(x0, x1, 0.65), lerp(y0, y1, 0.65) + v * spread * 1.3, x1, y1 + v * spread)
        for w, col, al in ((15, (0.80, 0.50, 0.06), 0.34), (9, (1, 0.97, 0.80), 0.95)):
            c.set_source_rgba(*col, al * a)
            c.set_line_width(w)
            c.set_dash([8, 34], -t * 100 - i * 13)
            (c.stroke_preserve if w > 9 else c.stroke)()
    c.restore()


def butterfly(c, x, y, s, t, ang=0.0):
    """A small white butterfly: two pairs of wings beating, a slim dark body."""
    beat = 0.18 + 0.82 * abs(math.sin(t * 13))
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    for m in (-1, 1):
        c.save()
        c.scale(1, m * beat)
        for pts, col in (([(-4, 2), (-34, 22), (-38, 48), (-14, 52), (4, 22)], "#f0ecd6"), ([(0, 2), (4, 40), (26, 66), (46, 58), (36, 28), (14, 4)], "#fdfaf0")):
            smooth_path(c, pts, closed=True)
            c.set_source_rgba(*hexc(col))
            c.fill_preserve()
            c.set_source_rgba(*hexc("#8d8366"))
            c.set_line_width(2)
            c.stroke()
        ellipse(c, 38, 56, 9, 7)
        c.set_source_rgba(*hexc("#7d7768")[:3], 0.8)
        c.fill()
        c.arc(22, 38, 4, 0, TAU)
        c.fill()
        c.restore()
    ellipse(c, 0, 0, 24, 4.5)
    c.set_source_rgba(*hexc("#4c463a"))
    c.fill()
    for m in (-1, 1):
        c.move_to(22, 0)
        c.curve_to(32, m * 3, 38, m * 9, 43, m * 12)
        c.set_line_width(1.6)
        c.stroke()
    c.restore()


def fingertip(c, st, x, y, w):
    """A fingertip from below, filling the width: (x, y) = the top of the tip; w = its width."""
    skin = person.SKIN

    def path(cc):
        cc.move_to(x - w / 2, y + w * 1.6)
        cc.line_to(x - w / 2, y + w * 0.62)
        cc.curve_to(x - w / 2, y + w * 0.12, x - w * 0.28, y, x, y)
        cc.curve_to(x + w * 0.28, y, x + w / 2, y + w * 0.12, x + w / 2, y + w * 0.62)
        cc.line_to(x + w / 2, y + w * 1.6)
        cc.close_path()
    path(c)
    c.set_source_rgba(*skin.base)
    c.fill()
    c.save()
    path(c)
    c.clip()
    cx, cy = x + w * 0.03, y + w * 0.46
    c.push_group()
    for i in range(1, 22):                                   # the loops of a fingerprint, faint, fading out toward the edges
        q = i * w * 0.026
        c.new_path()
        c.save()
        c.translate(cx, cy + q * 0.25)
        c.scale(0.80, 1.06)
        c.arc(0, 0, q, math.pi * 0.93, TAU + math.pi * 0.07)
        c.restore()
        c.line_to(cx + q * 0.9, cy + q * 1.1)
        c.set_source_rgba(*skin.dark[:3], 0.20)
        c.set_line_width(w * 0.006)
        c.stroke()
    ridges = c.pop_group()
    g = cairo.RadialGradient(cx, cy - w * 0.10, w * 0.10, cx, cy - w * 0.10, w * 0.46)
    g.add_color_stop_rgba(0, 0, 0, 0, 1)
    g.add_color_stop_rgba(0.55, 0, 0, 0, 0.8)
    g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.set_source(ridges)
    c.mask(g)
    for dy, al in ((1.34, 0.55), (1.385, 0.35)):             # the crease at the first joint
        smooth_path(c, [(x - w * 0.5, y + w * (dy - 0.02)), (x - w * 0.2, y + w * (dy + 0.012)), (x + w * 0.2, y + w * (dy + 0.008)), (x + w * 0.5, y + w * (dy - 0.025))])
        c.set_source_rgba(*skin.dark[:3], al)
        c.set_line_width(w * 0.010)
        c.stroke()
    g = cairo.LinearGradient(x - w / 2, 0, x + w / 2, 0)     # round: darker toward both sides
    for o, al in ((0, 0.45), (0.22, 0), (0.80, 0), (1, 0.5)):
        g.add_color_stop_rgba(o, *skin.dark[:3], al)
    c.set_source(g)
    c.paint()
    c.restore()
    path(c)                                                  # one smooth brown line, exactly on the edge
    c.set_source_rgba(*skin.line[:3], 0.9)
    c.set_line_width(5)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.stroke()


def poppy_seed(c, x, y, L):
    """One poppy seed, L px long: a blue-grey kidney with a net of ridges."""
    c.save()
    c.translate(x, y)
    c.rotate(-0.35)
    c.scale(L / 100, L / 100)

    def path(cc):
        smooth_path(cc, [(-50, 4), (-40, -26), (-6, -38), (34, -30), (50, 0), (38, 28), (14, 24), (-4, 14), (-22, 24), (-42, 24)], closed=True)
    c.save()
    c.translate(4, 12)
    path(c)
    c.set_source_rgba(0.35, 0.18, 0.1, 0.28)
    c.fill()
    c.restore()
    path(c)
    c.set_source_rgba(*hexc("#59606f"))
    c.fill_preserve()
    c.set_source_rgba(*hexc("#22262f"))
    c.set_line_width(5)
    c.stroke()
    c.save()
    path(c)
    c.clip()
    for i in range(-3, 4):
        for j in range(-3, 3):
            px, py = i * 17 + (8 if j % 2 else 0), j * 14
            for k in range(7):
                a = k * TAU / 6
                (c.line_to if k else c.move_to)(px + 9.5 * math.cos(a), py + 8 * math.sin(a))
            c.set_source_rgba(*hexc("#8b93a3")[:3], 0.75)
            c.set_line_width(2.2)
            c.stroke()
    ellipse(c, -8, -20, 26, 8, -0.1)
    c.set_source_rgba(1, 1, 1, 0.22)
    c.fill()
    c.restore()
    c.restore()


def tick_tool(c, st, x, y, s=1.0, ang=0.0):
    """A vet's tick tool from above: a slim plastic handle whose flat end is split by a narrow V, like a tiny crowbar.
    (x, y) = the point of the V; the handle runs up and to the right."""
    pal = Palette("#6fa564", "#b1d6a2", "#46773e", "#22401d")
    c.save()
    c.translate(x, y)
    c.rotate(ang - 0.62)
    c.scale(s, s)

    def path(cc):
        cc.move_to(0, 0)                                     # the V
        cc.line_to(-58, -13)
        cc.curve_to(-70, -18, -66, -30, -52, -31)
        cc.curve_to(-18, -33, 14, -26, 40, -15)
        cc.line_to(214, -13)
        cc.curve_to(240, -12, 240, 12, 214, 13)
        cc.line_to(40, 15)
        cc.curve_to(14, 26, -18, 33, -52, 31)
        cc.curve_to(-66, 30, -70, 18, -58, 13)
        cc.close_path()
    path(c)
    c.set_source_rgba(*pal.base)
    c.fill()
    st.part(c, path, pal, 70, 0, 120, seed=1850)
    st.line(c, [(60, -4), (206, -4)], 4, pal.light, 0.8)
    c.restore()


def jar(c, x, y, s=1.0):
    """A small glass jar with its lid screwed on; (x, y) = middle of its foot."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    ellipse(c, 0, 2, 48, 9)
    c.set_source_rgba(0.25, 0.15, 0.08, 0.22)
    c.fill()
    rounded_rect(c, -40, -92, 80, 92, 16)
    c.set_source_rgba(0.86, 0.94, 0.95, 0.55)
    c.fill_preserve()
    c.set_source_rgba(*hexc("#5d7d88"))
    c.set_line_width(4)
    c.stroke()
    rounded_rect(c, -36, -112, 72, 24, 7)
    c.set_source_rgba(*hexc("#f2b84b"))
    c.fill_preserve()
    c.set_source_rgba(*hexc("#8a6420"))
    c.set_line_width(3.5)
    c.stroke()
    rounded_rect(c, -28, -80, 9, 60, 4)
    c.set_source_rgba(1, 1, 1, 0.75)
    c.fill()
    c.restore()


def rising_hair(c, x, y, r, target, t, k, seed=9):
    """Fine hairs standing up from a head (top arc of radius r at (x, y)) toward a charged balloon."""
    q = rng(seed)
    for i in range(46):
        a = -math.pi / 2 + lerp(-1.05, 1.05, i / 45) + q.uniform(-0.03, 0.03)
        x0, y0 = x + math.cos(a) * r, y + math.sin(a) * r * 1.2
        ln = q.uniform(60, 130) * k
        d = math.atan2(target[1] - y0, target[0] - x0)
        b = a + 0.55 * math.sin(d - a) + 0.05 * math.sin(t * 9 + i)
        ex, ey = x0 + math.cos(b) * ln, y0 + math.sin(b) * ln
        c.move_to(x0 - math.cos(a) * 12, y0 - math.sin(a) * 12)
        c.curve_to(x0 + math.cos(a) * ln * 0.4, y0 + math.sin(a) * ln * 0.4, ex - math.cos(b) * ln * 0.3, ey - math.sin(b) * ln * 0.3, ex, ey)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_source_rgba(*(person.HAIR.base if i % 3 else person.HAIR.light))
        c.set_line_width(3.4)
        c.stroke()


def drop(c, x, y, r):
    """A drop of blood."""
    if r <= 0:
        return
    c.move_to(x, y - r * 1.5)
    c.curve_to(x + r * 0.35, y - r * 0.8, x + r, y - r * 0.35, x + r, y + r * 0.2)
    c.curve_to(x + r, y + r * 1.25, x - r, y + r * 1.25, x - r, y + r * 0.2)
    c.curve_to(x - r, y - r * 0.35, x - r * 0.35, y - r * 0.8, x, y - r * 1.5)
    c.close_path()
    c.set_source_rgba(*hexc("#c93a3c"))
    c.fill_preserve()
    c.set_source_rgba(*hexc("#701a1c"))
    c.set_line_width(3.5)
    c.stroke()
    ellipse(c, x - r * 0.35, y, r * 0.18, r * 0.34, 0.3)
    c.set_source_rgba(1, 1, 1, 0.6)
    c.fill()


def draw_girl(c, st, x, y, s, t, blink=False, wide=0.0, look=(0.0, 0.0)):
    """A little girl from the front, sitting with her hands in her lap; (x, y) = middle of her face. Same face as
    person.draw_child, with shoulders, sleeves and arms that join."""
    pal, skin, hair = person.DRESS, person.SKIN, person.HAIR
    br = 3 * math.sin(t * 2.0)
    c.save()
    c.translate(x, y)
    c.scale(s, s)

    def blob(paths, pl, cx, cy, r, seed):
        for p in paths:
            c.new_path()
            p(c)
            c.set_source_rgba(*pl.base)
            c.fill()
        st.silhouette(c, paths, pl, cx, cy, r, seed=seed)
    for m in (-1, 1):
        blob([lambda cc, m=m: ellipse(cc, m * 168, -40 + 5 * math.sin(t * 2 + m), 46, 70, m * 0.4)], hair, m * 168, -40, 60, 1840 + m)

    def neck(cc):                                            # widens into the shoulders
        cc.move_to(-38, 100)
        cc.curve_to(-38, 168, -46, 186, -92, 204 - br)
        cc.curve_to(-60, 246, 60, 246, 92, 204 - br)
        cc.curve_to(46, 186, 38, 168, 38, 100)
        cc.close_path()
    blob([neck], skin, 0, 150, 60, 1843)

    def bodice(cc):                                          # round neckline, sloping shoulders, waist, skirt
        cc.move_to(-66, 186 - br)
        cc.curve_to(-40, 232, 40, 232, 66, 186 - br)
        cc.curve_to(104, 194 - br, 138, 204 - br, 156, 236 - br)
        cc.curve_to(146, 330, 124, 400, 128, 450)
        cc.curve_to(176, 520, 214, 600, 226, 760)
        cc.line_to(-226, 760)
        cc.curve_to(-214, 600, -176, 520, -128, 450)
        cc.curve_to(-124, 400, -146, 330, -156, 236 - br)
        cc.curve_to(-138, 204 - br, -104, 194 - br, -66, 186 - br)
        cc.close_path()

    def sleeve(m):                                           # a short sleeve that grows out of the shoulder
        def path(cc):
            cc.move_to(m * 84, 192 - br)
            cc.curve_to(m * 150, 196 - br, m * 186, 232 - br, m * 206, 330)
            cc.curve_to(m * 190, 350, m * 150, 356, m * 128, 344)
            cc.curve_to(m * 124, 300, m * 110, 250, m * 84, 192 - br)
            cc.close_path()
        return path
    blob([bodice], pal, 0, 430, 260, 1845)
    for m in (-1, 1):                                        # shoulder, elbow, and the forearm in to her lap
        arm = _limb([(m * 160, 290 - br), (m * 178, 390), (m * 186, 480), (m * 140, 580), (m * 52, 660)], [(30, 30), (27, 27), (26, 26), (24, 24), (19, 19)])
        blob([arm], skin, m * 170, 440, 120, 1848 + m)
        blob([sleeve(m)], pal, m * 150, 270, 90, 1851 + m)
        smooth_path(c, [(m * 203, 318), (m * 168, 336), (m * 130, 331)])                     # the hem
        c.set_source_rgba(*pal.line[:3], 0.35)
        c.set_line_width(3)
        c.stroke()
    c.restore()
    person.draw_head(c, st, x, y, s * 0.92, t, ang=0.03 * math.sin(t * 1.3), blink=blink, wide=wide, mouth="smile", look=look, glasses=False)
