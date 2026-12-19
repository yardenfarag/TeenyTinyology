"""BARLEY — the grey wolf (Canis lupus, male, Yellowstone). Grizzled buff-grey coat the colour of ripe barley, a dark saddle over
back and shoulders, pale cheeks, chest and legs, amber eyes. Quiet, watchful, steps off on his own.

Must-haves (measured on photos of standing, trotting and howling Yellowstone wolves):
  1. Long legs: the elbow sits half way up. Narrow chest, belly line that rises gently to the flank. He is NOT a dog: no barrel
     body, no curled tail, no drooping ears, no steep forehead.
  2. Long muzzle, nearly half the head, with only a shallow step up to the forehead. Black nose and lips.
  3. Wide pale cheek ruffs and a thick neck ruff, so the head flows into the neck; the neck carries the head about level with the back.
  4. Amber, slanted, almond eyes with dark rims, smaller than a cartoon dog's. Pale spot above each eye.
  5. Upright, well-furred ears with rounded tips, set wide apart, rusty behind.
  6. Big paws with long toes; the wrist is low and folds the paw BACK; the hock points BACK.
  7. Straight bushy tail hanging to the hock, dark tip and a dark spot near the root. Never curled over the back.
  8. Coat: black-tipped hairs make a saddle and a cape that ends in a pale line behind the shoulder.
  9. Walk: hind foot, then the front foot on the SAME side, then the other pair; trot: diagonal pairs. The hind paw lands in the
     print of the front paw (STRIDE is set so that it does).

draw(c, st, x, y, s, ...) — side view facing right; (x, y) = the ground under his middle. Flip the context to face left.
pose: walk (distance covered in LOCAL units: feed world_distance / s and the feet stay planted) or None = standing, gait 0 walk .. 1 trot
      (choose one per shot), settle (0 walking .. 1 standing), neck (-1 howling .. 0 level .. 1 nose at the ground), turn (0 profile
      .. 1 looking at us), nod (radians, + = nose down), mouth (0..1), tongue (0..1), blink (0..1), look, ear / ear2 (-1 flat back ..
      1 forward; near / far), tail (-0.6 tucked .. 0 hanging .. 1 straight out), wag (phase), swish (0..1), breathe (-1..1),
      coat (a key of COATS: "barley" "grey" "pale" "black" "silver"), pup (bool: a pup about three months old), detail (0.2 .. 1 share of the
      hairs: lower it for small wolves far away), shadow, alpha
draw_head(c, st, x, y, s, ...) — close-up with the ruff; (x, y) = the middle of the skull, s = 1 is about 210 wide.
head_world(x, y, s, p, ...) p = (x, y, z) in head space (NOSE, EYE, CROWN, BRAIN ready); foot_world(x, y, s, key, ...): key "nh" "nf" "fh" "ff".
prints(walked) — where the paws have already been set down (local units from the middle), for tracks in snow.
WITHERS = height of the shoulder, NOSE_X = how far the nose is in front of the middle (local units).
"""
import math

import cairo
import numpy as np

from characters.pancake import Head, _glow, _ink, _lock, _masked, _mesh, _rings, _union
from characters.ziggy import Skin, _band, _fill, _poly, _smooth
from engine.core import TAU, Palette, clamp, ease, hexc, lerp, mix, rng, rot_pt

NAME = "Barley"
SPECIES = "grey wolf"


class Coat:
    def __init__(self, base, light, dark, line, saddle, tip, pale, rust, leg, iris="#e39a26", k=1.0):
        self.pal = Palette(base, light, dark, line)
        self.far = Palette(*(mix(q, hexc("#2a2430"), 0.26) for q in (self.pal.base, self.pal.light, self.pal.dark, self.pal.line)))
        self.saddle, self.tip, self.pale, self.rust, self.leg, self.iris, self.k = hexc(saddle), hexc(tip), hexc(pale), hexc(rust), hexc(leg), hexc(iris), k


COATS = {
    "barley": Coat("#bda688", "#ead9ba", "#80694f", "#32271e", "#5d4d40", "#2f2723", "#f6ebd5", "#b57a45", "#e3cfae"),
    "grey": Coat("#98938e", "#cbc7c0", "#625e5c", "#2a2727", "#4c4848", "#242223", "#ebe7de", "#97785c", "#c4bdb1", "#cf9a3c"),
    "pale": Coat("#ddd2bf", "#f7f0e2", "#a99a83", "#4a3e32", "#a99c8b", "#6c6157", "#fffaf0", "#cda878", "#efe5d2", "#c88f35"),
    "black": Coat("#4a4547", "#6f696a", "#2e2a2d", "#171416", "#2a2629", "#161315", "#8a8380", "#5c4a40", "#57504f", "#dca63c", 0.7),
    "silver": Coat("#b9bcc0", "#e6e8ea", "#7f848b", "#2f3238", "#6b7078", "#34373d", "#f8f8f6", "#a98f78", "#dcdcdb", "#c99a3a"),
}
NOSE_C = hexc("#1d1819")
LIP_C = hexc("#2a2021")
TONGUE = hexc("#e08a8c")
TOOTH = hexc("#fbf6e8")
SHADE = (0.17, 0.13, 0.14)

U = 0.62
STRIDE, TROT = 607.0, 910.0                                # one full cycle; at these lengths the hind paw lands in the front paw's print
HL = 0.88

# ---------------------------------------------------------------- the standing animal, in photo units: ground at y = 1165
BACK = [(850, 285), (800, 300), (740, 308), (660, 316), (600, 319), (500, 315), (420, 315), (340, 325), (260, 342), (190, 366), (136, 400), (102, 446), (88, 505)]
UNDER = [(92, 570), (120, 640), (190, 690), (290, 702), (370, 706), (450, 722), (540, 741), (640, 754), (730, 757), (800, 750), (870, 734), (935, 700), (985, 655), (1010, 600),
         (1000, 520)]
HIND_J = [(190, 480), (300, 692), (118, 945), (136, 1110), (216, 1165)]
HIND = [(230, 400), (320, 500), (356, 590), (350, 668), (318, 730), (272, 792), (228, 846), (194, 896), (174, 946), (166, 1000), (162, 1060), (166, 1104), (150, 1124), (116, 1118),
        (104, 1070), (94, 1010), (84, 966), (92, 930), (122, 886), (138, 838), (130, 778), (104, 708), (84, 636), (80, 560), (98, 480), (150, 410)]
FORE_J = [(850, 400), (812, 712), (846, 1004), (858, 1106), (950, 1165)]
FORE = [(935, 560), (948, 640), (934, 704), (910, 770), (892, 840), (882, 905), (879, 960), (885, 1004), (879, 1050), (880, 1096), (872, 1120), (836, 1116), (826, 1060), (815, 1010),
        (812, 950), (806, 880), (793, 806), (774, 744), (758, 670), (780, 560), (850, 500)]
F_PAW = [(846, 1076), (868, 1076), (886, 1104), (914, 1115), (946, 1122), (972, 1138), (976, 1154), (960, 1164), (890, 1167), (850, 1165), (835, 1150), (832, 1115)]
H_PAW = [(124, 1076), (152, 1076), (169, 1104), (191, 1115), (212, 1123), (229, 1139), (232, 1154), (216, 1164), (156, 1167), (124, 1165), (111, 1150), (108, 1115)]
TOES = [(-8, 1146, 20, 18), (-34, 1143, 22, 21), (-64, 1147, 20, 18)]           # x from the toe tip, y, rx, ry
TAIL_AT = (104, 452)
# the neck, (x, y, half width with the ruff) from inside the shoulder to the skull: howling, level, nose at the ground
NECK = [[(830, 505, 190), (872, 466, 186), (916, 418, 176), (956, 366, 164), (992, 312, 150), (1022, 262, 134), (1044, 222, 116)],
        [(830, 505, 190), (888, 472, 186), (944, 444, 180), (998, 418, 172), (1048, 396, 162), (1094, 376, 147), (1132, 358, 126)],
        [(830, 505, 190), (892, 545, 184), (948, 608, 172), (994, 684, 160), (1032, 762, 146), (1062, 836, 130), (1082, 894, 112)]]
HEAD_AT = [(1070, 196, -0.80), (1160, 318, 0.22), (1100, 940, 1.02)]

# head: rings along the skull (x forward, top, bottom, half width), y down, z towards us in profile
UP = [(-64, -32, 44, 40), (-50, -50, 62, 60), (-28, -59, 68, 66), (-4, -60, 62, 64), (18, -55, 49, 55), (36, -46, 37, 42), (54, -37, 29, 32), (74, -31, 25, 26.5), (96, -27.5, 22.5, 23.5),
      (118, -25.5, 20.5, 21.5), (134, -23.5, 18, 19.5), (146, -19, 13, 14.5), (152, -12, 6, 9)]
LOW = [(-22, 20, 62, 40), (8, 16, 57, 37), (36, 16, 49, 29), (64, 16, 42.5, 22), (90, 15, 37.5, 19), (112, 14, 34, 16.5), (126, 13, 30.5, 13.5), (136, 15, 25, 8)]
NOSE_R = [(131, -25.5, -9, 8), (139, -25.5, -3, 12), (148, -22, -0.5, 12.5), (155.5, -15.5, -2.5, 9), (158.5, -11, -6, 3)]
LIPS = [(30, 25), (48, 26.5), (72, 25.5), (98, 22.5), (121, 19.5), (136, 16), (147, 9)]
EYE_P = (46, -22)
ER = 8.0
HINGE = (-8, 16)


class Build:
    """One age: the traced points in local units. A pup gets shorter legs, a bigger head, a shorter muzzle."""

    def __init__(self, pup):
        self.pup = pup
        self.k = 0.60 if pup else 1.0                       # overall size of soft things (hairs, glows)

        def p(q):
            x, y = q
            if not pup:
                return (x - 530) * U, (y - 1165) * U
            top = -(1165 - 757) * 0.39                      # shorter legs, a short round little body
            return (x - 530) * U * 0.62, (y - 1165) * 0.39 if y > 757 else top + (y - 757) * 0.50
        self.p = p
        self.back, self.under = [p(q) for q in BACK], [p(q) for q in UNDER]
        self.hj, self.fj = [p(q) for q in HIND_J], [p(q) for q in FORE_J]
        fat = 1.22 if pup else 1.0                          # pups have thick legs and big paws

        def widen(pts, J):
            out = []
            for x, y in pts:
                cx = float(np.interp(y, [j[1] for j in J], [j[0] for j in J]))
                out.append(p((cx + (x - cx) * (fat if y > 760 else 1), y)))
            return out
        self.hind, self.fore = widen(HIND, HIND_J), widen(FORE, FORE_J)
        self.hp, self.fp = widen(H_PAW, HIND_J), widen(F_PAW, FORE_J)
        f = 0.62 if pup else 1.0
        self.wn = U * (0.66 if pup else 1.0)
        self.hl = HL * (0.88 if pup else 1.0)
        if pup:                                             # the neck is short: pull the head in
            self.neck = [[(lerp(830, x, 0.86), lerp(505, y, 0.86), w) for x, y, w in row] for row in NECK]
            self.head = [(lerp(830, x, 0.90), lerp(505, y, 0.98), a) for x, y, a in HEAD_AT]
        else:
            self.neck, self.head = NECK, HEAD_AT
        self.stride, self.trot = STRIDE * f, TROT * f
        self.tail = p(TAIL_AT)
        self.tail_len = 150 if pup else 330
        self.sx = (lambda x: x if x < 36 else 36 + (x - 36) * 0.70) if pup else (lambda x: x if x < 50 else 50 + (x - 50) * 0.93)

        def sk(R):
            return [(self.sx(a), q, d, w * (1.05 if pup and a > 60 else 1)) for a, q, d, w in R]
        self.upr, self.lowr, self.nose = _rings(sk(UP)), _rings(sk(LOW)), _mesh(_rings(sk(NOSE_R), 4))
        self.upm, self.lowm = _mesh(self.upr), _mesh(self.lowr)
        self.lips = [(self.sx(a), q) for a, q in LIPS]
        self.er = ER * (1.22 if pup else 1.0)
        self.eye = (self.sx(EYE_P[0]) - (3 if pup else 0), EYE_P[1] + (2 if pup else 0))
        self.hairs = None

    def ring(self, x):
        R = self.upr
        i = int(np.clip(np.searchsorted(R[:, 0], x), 1, len(R) - 1))
        f = clamp((x - R[i - 1, 0]) / max(1e-6, R[i, 0] - R[i - 1, 0]))
        return tuple(lerp(float(R[i - 1, j]), float(R[i, j]), f) for j in (1, 2, 3))

    def side(self, x, y):
        t, b, w = self.ring(x)
        v = (y - (t + b) / 2) / max(1e-6, (b - t) / 2)
        return w * math.sqrt(max(0.0, 1 - v * v))


_B = {}


def build(pup=False):
    if pup not in _B:
        _B[pup] = Build(pup)
    return _B[pup]


WITHERS = -(1165 - 300) * U
NOSE_X = (1160 - 530) * U + 155 * HL
NOSE = (156, -10, 0)
EYE = (45, -23, 30)
CROWN = (-10, -60, 0)
BRAIN = (-8, -22, 0)


# ---------------------------------------------------------------- gait
PHASES = {"nh": 0.0, "nf": 0.25, "fh": 0.5, "ff": 0.75}
TROTS = {"nh": 0.0, "ff": 0.0, "fh": 0.5, "nf": 0.5}
STAND = {"nh": -6, "nf": 22, "fh": 104, "ff": -44}
DUTY = {0: 0.63, 1: 0.45}


def _step(ph, hind, A, duty, trot, pup):
    """(dx, dy, pitch) of the toes: set down, carried back under the body, peeled off the ground, folded, swung on."""
    ph %= 1.0
    if ph < duty:
        u = ph / duty
        return A * (1 - 2 * u), 0.0, 0.85 * ease(clamp((u - 0.70) / 0.30))
    u = (ph - duty) / (1 - duty)
    x = -A + 2 * A * lerp(0.5 - 0.5 * math.cos(math.pi * u), u, 0.16)
    fold = (1.15 if hind else 1.75) * (1.1 if trot else 1.0)
    if u < 0.34:
        pitch = lerp(0.85, fold, ease(u / 0.34))
    elif u < 0.86:
        pitch = lerp(fold, -0.20, ease((u - 0.34) / 0.52))
    else:
        pitch = lerp(-0.20, 0.0, (u - 0.86) / 0.14)
    h = ((52 if hind else 62) * (1.35 if trot else 1.0)) * (0.5 if pup else 1.0)
    return x, -h * max(0.0, math.sin(math.pi * u)) ** 1.15, pitch


def _feet(b, walk, gait, settle):
    out = {}
    tr = gait >= 0.5
    stride, duty, phs = (b.trot, DUTY[1], TROTS) if tr else (b.stride, DUTY[0], PHASES)
    f_ = 0.60 if b.pup else 1.0
    for i, (k, sx) in enumerate(STAND.items()):
        sx *= f_
        f = (sx, 0.0, 0.0)
        if walk is not None:
            f = _step(walk / stride - phs[k], k[1] == "h", stride * duty / 2, duty, tr, b.pup)
            if settle > 0:
                u = ease(clamp(settle * 1.9 - 0.3 * i))
                f = (lerp(f[0], sx, u), lerp(f[1], 0, u) - 16 * f_ * math.sin(math.pi * u) * min(1, abs(f[0] - sx) / 30), f[2] * (1 - u))
        out[k] = f
    return out


def _pose(J, hind, off, bob):
    """Posed joints for toes moved by off = (dx, dy, pitch). Front: the whole leg swings from the shoulder blade, the wrist folds the
    paw back. Hind: stifle and hock open and close together."""
    dx, dy, pitch = off
    toe = (J[4][0] + dx, J[4][1] + dy)
    fx, fy = rot_pt(J[3][0] - J[4][0], J[3][1] - J[4][1], pitch)
    ball = (toe[0] + fx, toe[1] + fy)
    P0 = (J[0][0], J[0][1] + bob)

    def sub(p, q):
        return p[0] - q[0], p[1] - q[1]
    if hind:
        F, T, C = sub(J[1], J[0]), sub(J[2], J[1]), sub(J[3], J[2])
        K = (F[0] + C[0], F[1] + C[1])
        k, t = math.hypot(*K), math.hypot(*T)
        V = sub(ball, P0)
        D = clamp(math.hypot(*V), abs(k - t) + 4, k + t - 2)
        a0 = math.atan2(K[0] * T[1] - K[1] * T[0], K[0] * T[0] + K[1] * T[1])
        a = math.copysign(math.acos(clamp((D * D - k * k - t * t) / (2 * k * t), -1, 1)), a0)
        phi = a - a0
        rx, ry = rot_pt(*T, phi)
        th = math.atan2(V[1], V[0]) - math.atan2(K[1] + ry, K[0] + rx)
        s = rot_pt(*F, th)
        P1 = (P0[0] + s[0], P0[1] + s[1])
        h = rot_pt(*T, th + phi)
        return [P0, P1, (P1[0] + h[0], P1[1] + h[1]), ball, toe]
    H = J[4][1] - J[0][1]
    lift = clamp(-dy / (0.14 * H)) * clamp(0.5 + dx / (0.5 * H))
    swing = -math.atan2(ball[0] - J[3][0], H) * 0.92 - 0.22 * lift      # a lifted leg brings its elbow a little forward
    e = rot_pt(J[1][0] - J[0][0], J[1][1] - J[0][1], swing)
    P1 = (P0[0] + e[0], P0[1] + e[1])
    L1, L2 = math.dist(J[1], J[2]), math.dist(J[2], J[3])
    V = sub(ball, P1)
    d = max(math.hypot(*V), abs(L1 - L2) + 3)
    k = max(1.0, d / (L1 + L2 - 0.3))
    L1, L2 = L1 * k, L2 * k
    ang = math.atan2(V[1], V[0]) - math.acos(clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1))
    return [P0, P1, (P1[0] + math.cos(ang) * L1, P1[1] + math.sin(ang) * L1), ball, toe]


def _tri(k, a, b, c):
    """a at k = -1, b at 0, c at 1."""
    return a * k * (k - 1) / 2 + b * (1 - k * k) + c * k * (k + 1) / 2


def _neck_pose(b, nk, walk, gait, settle, nod):
    bob = dx = dy = dn = 0.0
    if walk is not None:
        tr = gait >= 0.5
        m, w = 1 - settle, 2 * TAU * walk / (b.trot if tr else b.stride)
        f = 0.55 if b.pup else 1.0
        if tr:                                              # trot: one soft bounce for each diagonal pair; the head stays steady
            bob, dy, dn = m * f * (4 - 11 * math.cos(w - 2.7)), m * f * 5 * math.cos(w - 2.0), m * 0.02 * math.sin(w)
        else:
            bob, dx, dy, dn = m * f * (7 + 6 * math.cos(w - 0.3)), m * f * 7 * math.sin(w - 0.6), m * f * 9 * math.cos(w - 1.6), m * 0.045 * math.sin(w - 1.2)
    k = clamp(nk, -1, 1)
    line = []
    for i, (a, q, d) in enumerate(zip(*b.neck)):
        x, y, w = (_tri(k, a[j], q[j], d[j]) for j in range(3))
        u = (i / 6) ** 1.5
        x, y = b.p((x, y))
        line.append((x + dx * u, y + bob * (1 - 0.6 * u) + dy * u, w * b.wn))
    x, y, a = (_tri(k, *(h[j] for h in b.head)) for j in range(3))
    x, y = b.p((x, y))
    return line, (x + dx, y + bob * 0.4 + dy, a + dn + nod), bob


def head_world(x, y, s, p=NOSE, neck=0.0, turn=0.0, nod=0.0, walk=None, gait=0, settle=0.0, pup=False):
    b = build(pup)
    _, (hx, hy, ha), _ = _neck_pose(b, neck, walk, gait, settle, nod)
    qx, qy = Head(turn, ha)(b.sx(p[0]), p[1], p[2])
    return x + (hx + qx * b.hl) * s, y + (hy + qy * b.hl) * s


def foot_world(x, y, s, key="nf", walk=None, gait=0, settle=0.0, pup=False):
    b = build(pup)
    J = b.hj if key[1] == "h" else b.fj
    dx, dy, _ = _feet(b, walk, gait, settle)[key]
    return x + (J[4][0] + dx) * s, y + (J[4][1] + dy) * s


def prints(walked, gait=0, pup=False, back=6):
    """[(x relative to the body's middle now, key)] of paws already set down in the last `back` strides, nearest first."""
    b = build(pup)
    stride, duty, phs = (b.trot, DUTY[1], TROTS) if gait else (b.stride, DUTY[0], PHASES)
    out = []
    for k, ph in phs.items():
        J = b.hj if k[1] == "h" else b.fj
        n0 = math.floor(walked / stride - ph)
        for n in range(n0, n0 - back, -1):
            d = (n + ph) * stride                           # distance walked when this paw touched down
            out.append((J[4][0] + stride * duty / 2 - (walked - d), k))
    return sorted(out, key=lambda q: -q[0])


# ---------------------------------------------------------------- fur
def _hair(c, x, y, a, ln, w, bend, col, al):
    """One soft hair: pointed at both ends, a little bent."""
    ca, sa = math.cos(a), math.sin(a)
    mx, my = x + ca * ln * 0.42 + sa * bend, y + sa * ln * 0.42 - ca * bend
    ex, ey = x + ca * ln, y + sa * ln
    c.move_to(x, y)
    c.curve_to(mx - sa * w, my + ca * w, mx - sa * w, my + ca * w, ex, ey)
    c.curve_to(mx + sa * w, my - ca * w, mx + sa * w, my - ca * w, x, y)
    c.close_path()
    c.set_source_rgba(col[0], col[1], col[2], al)
    c.fill()


def _edge(c, pts, size, seed, step, side, lean, cols, line, wild=0.16):
    """Soft fur growing over an edge, in rows from the tips inwards; only now and then a tuft is long enough to break the outline
    clearly. size(u) = length, side 1 / -1 = left / right of the path, lean = how far it lies along the path (sign = direction)."""
    d = [0.0]
    for p, q in zip(pts, pts[1:]):
        d.append(d[-1] + math.dist(p, q))
    r = rng(seed)
    out = []
    for row in range(4):
        s = r.uniform(0, step)
        while s < d[-1]:
            j = min(len(d) - 2, max(0, int(np.searchsorted(d, s, side="right")) - 1))
            f = (s - d[j]) / max(1e-6, d[j + 1] - d[j])
            (x0, y0), (x1, y1) = pts[j], pts[j + 1]
            n = math.dist(pts[j], pts[j + 1]) or 1
            tx, ty = (x1 - x0) / n, (y1 - y0) / n
            g = size(s / d[-1])
            v, w, kd, bd = r.random(), r.uniform(-wild, wild), r.random(), r.uniform(-0.10, 0.10)
            if g > 1.5:
                nx, ny = ty * side, -tx * side
                a = math.atan2(ny * (1 - abs(lean)) + ty * lean, nx * (1 - abs(lean)) + tx * lean) + w
                ln = g * (0.75 + 0.95 * v ** 3 if row == 0 else 0.8 + 0.5 * v)
                inset = ln * (0.42, 0.75, 1.05, 1.5)[row]
                out.append((row, lerp(x0, x1, f) - math.cos(a) * inset, lerp(y0, y1, f) - math.sin(a) * inset, a, ln * 1.25, 0.10 * g + 1.1, g * bd, cols[int(kd * len(cols))], clamp((g - 1.5) / 5)))
            s += step * r.uniform(0.6, 1.4)
    for row, x, y, a, ln, w, b, col, k in out:
        if row == 0:
            _hair(c, x, y, a, ln + 2.5, w + 1.1, b, line, 0.9 * k)
    for row, x, y, a, ln, w, b, col, k in sorted(out, key=lambda q: q[0]):
        _hair(c, x, y, a, ln, w, b, col, (0.95, 0.85, 0.7, 0.5)[row] * (0.4 + 0.6 * k))


def _cross(poly, y):
    return sorted(x0 + (x1 - x0) * (y - y0) / (y1 - y0) for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]) if (y0 - y) * (y1 - y) < 0)


def _art(b):
    """Neck, leg and head hairs: they move with the pose, so only their places are kept."""
    if b.hairs is None:
        r = rng(3450)
        neck = sorted(((r.uniform(0.02, 0.99), r.uniform(-0.97, 0.97), r.uniform(0.7, 1.3), r.random(), i) for i in range(2000)), key=lambda h: -h[0])
        legs = {}
        for hind, pts in ((True, b.hind), (False, b.fore)):
            out, L = _smooth(pts, closed=True, n=6), []
            y0 = min(q[1] for q in out)
            while len(L) < 460:
                y = r.uniform(y0 * 0.82, -16 * b.k)
                q = _cross(out, y)
                if len(q) < 2:
                    continue
                L.append((r.uniform(q[0] + 1, q[-1] - 1), y, r.uniform(0.7, 1.3), r.random(), len(L)))
            legs[hind] = (out, L)
        head = []
        while len(head) < 1500:
            x, th = r.uniform(-60, 138), r.uniform(-math.pi / 2, 0.9)
            t, bt, w = b.ring(b.sx(x))
            y, z = (t + bt) / 2 + math.sin(th) * (bt - t) / 2, math.cos(th) * w * r.choice((-1, 1))
            if math.hypot(x - EYE_P[0], (y - EYE_P[1]) * 1.2) < 14:
                continue
            head.append((x, y, z, r.uniform(0.7, 1.25), r.random(), th))
        b.hairs = (_smooth(b.back, n=6), neck, legs, head)
    return b.hairs


RES = 2.2                                                   # pixels per local unit in the saved fur


def _trunk(b, name):
    """The trunk's colours and hairs, and the fur along the back and the belly: painted once, for each age and coat."""
    key = (b.pup, name)
    if key in _cache:
        return _cache[key]
    K, q_, P = COATS[name], b.k, b.p
    r = rng(3451)
    back, under = _smooth(b.back, n=6), _smooth(b.under, n=6)
    x0, y0 = P((20, 180))
    x1, y1 = P((1120, 800))
    w, h = int((x1 - x0) * RES), int((y1 - y0) * RES)

    def layer():
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
        c = cairo.Context(surf)
        c.scale(RES, RES)
        c.translate(-x0, -y0)
        return surf, c

    def R(v):
        return v * U * (0.66 if b.pup else 1)
    skin, c = layer()
    for qx, qy, rr, col, al, ky, rot in ((420, 700, 330, K.leg, 0.75, 0.42, 0.05), (700, 730, 240, K.leg, 0.70, 0.45, 0), (960, 600, 190, K.leg, 0.75, 1.1, 0), (200, 610, 170, K.leg, 0.55, 1.2, 0.2),
                                         (600, 610, 230, K.rust, 0.20, 0.5, 0), (250, 560, 150, K.rust, 0.26, 1.0, 0), (850, 560, 130, K.rust, 0.18, 1.2, 0),
                                         (430, 330, 330, K.saddle, 0.95, 0.46, 0.02), (180, 400, 170, K.saddle, 0.80, 0.8, 0), (700, 350, 260, K.saddle, 0.95, 0.60, 0), (850, 380, 190, K.saddle, 0.80, 0.9, 0.5)):
        _glow(c, *P((qx, qy)), R(rr), col, al * K.k if col is K.saddle else al, ky, rot)
    xs, ys = [q[0] for q in back[::-1]], [q[1] for q in back[::-1]]
    ux, uy = [q[0] for q in under[:-12]], [q[1] for q in under[:-12]]
    xa, xb, xt = xs[0], P((1010, 0))[0], P((850, 0))[0]
    hairs = []
    for _ in range(9000):
        x, v = r.uniform(xa, xb), r.random()
        top, bot = float(np.interp(x, xs, ys)), float(np.interp(x, ux, uy))
        if x > xt:
            top += (x - xt) * 1.1
        if x > xb - (xb - xa) * 0.16 * r.random() ** 0.6 or top > bot:
            continue
        hairs.append((x, top + 2 + v * (bot - top - 2), r.uniform(0.65, 1.35), r.random(), v, r.uniform(-0.22, 0.22)))
    hairs.sort(key=lambda g: -g[1])                         # like thatch: the upper hairs lie over the lower ones
    tone = rng(3452)
    tuft = [(tone.uniform(xa, xb), tone.uniform(P((0, 300))[1], P((0, 760))[1]), tone.uniform(-0.30, 0.30)) for _ in range(40)]
    for x, y, ln, kd, v, da in hairs:
        sad = clamp(1.30 - 2.05 * v + 0.30 * math.sin(x * 0.018 + 1) + 0.22 * da)
        a = lerp(2.98, 2.15, clamp(v * 1.15)) + 0.20 * math.sin(x * 0.045 + v * 6) + da
        for tx, ty, ta in tuft[:12]:
            d2 = ((x - tx) ** 2 + (y - ty) ** 2) / (46 * q_) ** 2
            if d2 < 3:
                a += ta * math.exp(-d2)
        if kd < 0.42:
            col, al = mix(K.pal.dark, K.tip, sad), 0.30 + 0.30 * sad
        elif kd < 0.86:
            col, al = mix(K.pale, K.pal.light, sad), 0.46 - 0.12 * sad
        else:
            col, al = mix(K.rust, K.saddle, sad), 0.35
        _hair(c, x, y, a, (19 + 7 * sad) * ln * q_ + 3, (1.15 + 0.35 * sad) * (0.65 + 0.35 * q_), (3 if kd > 0.5 else -3) * ln * q_, col, al)
    sm = _smooth([P(q) for q in ((742, 316), (716, 400), (718, 480), (745, 560), (772, 640))], n=8)
    for i in range(170):                                    # the pale edge of the cape behind the shoulder: a soft, broken line
        u = r.random()
        px, py = sm[int(u * (len(sm) - 1))]
        _hair(c, px + r.gauss(0, 9) * q_, py, 2.45 + r.uniform(-0.3, 0.3), r.uniform(16, 30) * q_, 1.5, 3, K.pale if i % 3 else K.pal.light, 0.50 * (0.4 + 0.6 * K.k) * math.sin(math.pi * clamp(u * 0.9 + 0.08)))
    _glow(c, *P((600, 778)), R(340), SHADE, 0.42, 0.20)
    _glow(c, *P((880, 770)), R(110), SHADE, 0.18, 0.6)
    dk = (K.saddle, K.tip, mix(K.saddle, K.pal.base, 0.5), K.saddle, mix(K.tip, K.pal.light, 0.5))
    lt = (K.pal.light, K.pale, K.pal.base, K.leg)
    rim, c = layer()
    _edge(c, back, lambda u: q_ * (9 + 3 * math.sin(u * 21) + 7 * clamp((0.16 - u) / 0.16)) * clamp(u * 14), 3501, 1.9, -1, 0.80, dk, K.pal.line)
    brk, c = layer()
    _edge(c, under, lambda u: q_ * 12 * clamp((u - 0.29) * 9) * clamp((0.68 - u) * 9), 3502, 1.9, -1, -0.72, lt, K.pal.line)
    _cache[key] = (x0, y0, skin, rim, brk)
    return _cache[key]


_cache = {}


# ---------------------------------------------------------------- the head
def _ear(c, st, b, H, side, e, K, detail):
    """Upright, thickly furred, wide at the base, rounded at the tip; turns with e."""
    back = max(0.0, -e)
    bx, by = H(-20, -44, 38 * side)
    tip = H(-27 + 10 * e - 34 * back, -108 + 34 * back, (54 + 6 * back) * side)
    a = math.atan2(tip[1] - by, tip[0] - bx) + math.pi / 2
    L = math.dist((bx, by), tip) * (0.86 if b.pup else 1.0)
    f = H.facing(0.62 + 0.2 * e, 0, 0.78 * side)            # how much of the open front we see
    w = 31 * clamp(0.62 + 0.42 * abs(f), 0.55, 1.0) * (1.06 if b.pup else 1)
    pal = K.pal if side > 0 or H.sn > 0.45 else K.far
    c.save()
    c.translate(bx, by)
    c.rotate(a)
    path = _poly(_smooth([(-w * 0.98, 14), (-w * 0.98, -L * 0.18), (-w * 0.72, -L * 0.58), (-w * 0.30, -L * 0.92), (w * 0.04, -L * 1.0), (w * 0.34, -L * 0.88), (w * 0.74, -L * 0.50),
                          (w * 0.98, -L * 0.12), (w * 0.94, 14)], closed=True))
    col = mix(pal.base, K.saddle, 0.45)
    _fill(c, path, col)
    st.part(c, path, Palette(col, mix(pal.light, K.rust, 0.3), mix(pal.dark, K.saddle, 0.4), pal.line), 0, -L * 0.5, 40, seed=3411 + side)
    c.save()
    path(c)
    c.clip()
    _glow(c, -w * 0.4, -L * 0.1, L * 0.7, K.rust, 0.45)
    _glow(c, 0, -L, L * 0.42, K.tip, 0.55)
    if f > 0.02:
        m = clamp(f / 0.35)
        o = w * 0.22 * (1 - f) * (1 if H.sn < 0.6 else 0) * side     # the opening sits towards the front edge in profile
        inner = _poly(_smooth([(o - w * 0.56, 10), (o - w * 0.58, -L * 0.26), (o - w * 0.36, -L * 0.62), (o * 0.6, -L * 0.86), (o + w * 0.46, -L * 0.56), (o + w * 0.58, -L * 0.2),
                               (o + w * 0.5, 10)], closed=True))
        _fill(c, inner, mix(mix(K.pale, K.pal.dark, 0.36), hexc("#b98a78"), 0.22), 0.95 * m)
        _glow(c, o, -L * 0.24, L * 0.46, hexc("#3f302d"), 0.60 * m)
        n = 34 if detail > 0.6 else 16
        for i in range(n):                                  # long pale hairs in front of the hollow
            u = i / (n - 1)
            _hair(c, o + lerp(-w * 0.60, w * 0.56, u), 12, -math.pi / 2 + (u - 0.5) * 0.7, L * (0.42 + 0.34 * ((i * 7) % 5) / 4), 1.5, (u - 0.5) * 8, K.pale if i % 3 else K.pal.light, 0.85 * m)
    c.restore()
    c.restore()


def _eye(c, b, H, side, blink, look, K):
    ex_, ey_ = b.eye
    f = H.facing(0.60, 0, 0.80 * side)
    if f < 0.08:
        return
    ex, ey = H(ex_, ey_, b.side(ex_, ey_) * side)
    er, k = b.er * (1 + 0.24 * clamp((H.sn - 0.5) * 2.2)), ease(blink)      # looking at us his eyes open a little wider
    c.save()
    c.translate(ex, ey)
    c.rotate(H.roll)
    c.scale(clamp(0.50 + 0.56 * f, 0.35, 1.0) * side, 1)
    c.rotate(0.30)                                          # slanted: the inner corner (towards the nose) sits lower
    top = _smooth([(-er * 1.42, -er * 0.10), (-er * 0.66, lerp(-er * 0.92, er * 0.12, k)), (er * 0.30, lerp(-er * 0.94, er * 0.22, k)), (er * 1.06, lerp(-er * 0.34, er * 0.30, k)),
                   (er * 1.52, er * 0.34)])
    low = _smooth([(er * 1.52, er * 0.34), (er * 0.95, er * 0.66), (er * 0.05, er * 0.90), (-er * 0.90, er * 0.56), (-er * 1.42, -er * 0.10)])
    rim = _poly(_smooth([(-er * 1.80, -er * 0.28), (-er * 0.85, lerp(-er * 1.28, -er * 0.1, k)), (er * 0.35, lerp(-er * 1.28, -er * 0.02, k)), (er * 1.22, -er * 0.52),
                         (er * 2.02, er * 0.56), (er * 1.05, er * 0.96), (er * 0.02, er * 1.18), (-er * 1.0, er * 0.80)], closed=True))
    _fill(c, rim, NOSE_C, 0.96 if blink < 0.9 else 0.35)
    if blink < 0.9:
        c.save()
        _poly(top + low)(c)
        c.clip()
        c.set_source_rgba(*mix(K.iris, hexc("#7a4a12"), 0.5)[:3], 1)
        c.paint()
        lx, ly = look[0] * er * 0.30 * side, look[1] * er * 0.22
        _fill(c, lambda cc: cc.arc(lx, ly, er * 1.06, 0, TAU), K.iris)
        _glow(c, lx, ly + er * 0.45, er * 1.05, hexc("#ffdc85"), 0.95)
        _fill(c, lambda cc: cc.arc(lx, ly, er * 0.47, 0, TAU), hexc("#130c0a"))
        g = cairo.LinearGradient(0, -er, 0, er * 0.2)       # shade of the lid
        g.add_color_stop_rgba(0, 0, 0, 0, 0.42)
        g.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.set_source(g)
        c.paint()
        for dx, dy, r_, al in ((0.32, -0.30, 0.33, 1.0), (-0.36, 0.36, 0.15, 0.75)):
            c.new_path()
            c.arc(lx + dx * er * side, ly + dy * er, er * r_, 0, TAU)
            c.set_source_rgba(1, 1, 1, al)
            c.fill()
        c.restore()
    else:
        _ink(c, low[::8] + low[-1:], 3.4, NOSE_C, 1.0)
    c.restore()


def _jp(p, a):
    """A point of the lower jaw swung down round its hinge by a."""
    x, y = rot_pt(p[0] - HINGE[0], p[1] - HINGE[1], a)
    return HINGE[0] + x, HINGE[1] + y


def _head_parts(b, H, mouth):
    a = 0.50 * mouth
    m = b.lowm.copy()
    ca, sa = math.cos(a), math.sin(a)
    x, y = m[..., 0] - HINGE[0], m[..., 1] - HINGE[1]
    m[..., 0], m[..., 1] = HINGE[0] + x * ca - y * sa, HINGE[1] + x * sa + y * ca
    return H.outline(b.upm, (46, -10, 0)), H.outline(m, (*_jp((b.sx(50), 24), a), 0)), a


def _mouth(c, b, H, a, tongue):
    """The open mouth, seen from the side or the front: dark, with a tongue and the corner teeth."""
    if a < 0.03:
        return
    sides = [q for q in (-1, 1) if H.facing(0.25, 0, 0.97 * q) > -0.15]
    ups = {q: [H(x, y - 3, b.side(x, min(y, 12)) * 0.82 * q) for x, y in b.lips] for q in sides}
    los = {q: [H(*_jp((b.sx(v), 18), a), 13 * q) for v in (28, 50, 80, 110, 128)] for q in sides}
    up, lo = ups[sides[-1]], los[sides[-1]]
    if len(sides) > 1:
        up, lo = ups[-1] + up[::-1], los[-1] + lo[::-1]
    gap = _poly(up + lo[::-1])
    _fill(c, gap, hexc("#3a1d22"))
    c.save()
    gap(c)
    c.clip()
    t = [H(*_jp((b.sx(q), 16 - 7 * math.sin(math.pi * i / 4) - 3 * tongue), a), 0) for i, q in enumerate((30, 52, 78, 102, 120))]
    _fill(c, _poly(_band(_smooth(t), lambda u: 8.5 * (1 - 0.45 * u))), TONGUE)
    c.restore()
    for q in sides:                                         # fangs and cheek teeth
        if H.facing(0.5, 0, 0.86 * q) < 0.1:
            continue
        for x, y, ln, w, jaw in ((122, 15, 12, 2.9, 0), (112, 13, -10, 2.4, 1), (96, 18, 5, 2.4, 0), (82, 19, 5, 2.6, 0)):
            z, x = (12 if jaw else 13) * q, b.sx(x)
            p0 = H(*(_jp((x, y), a) if jaw else (x, y)), z)
            p1 = H(*(_jp((x - 1, y + ln), a) if jaw else (x - 2, y + ln)), z)
            _lock(c, *p0, math.atan2(p1[1] - p0[1], p1[0] - p0[0]), math.dist(p0, p1), w, 0.6, TOOTH, 1)


def _muzzle(b, H):
    """Outline of the muzzle on the picture: the far cheek's hairs must stay behind it."""
    P = []
    for v in (44, 60, 80, 100, 120, 140, 154):
        t, bt, w = b.ring(b.sx(v))
        for i in range(14):
            an = TAU * i / 14
            P.append(H(b.sx(v), (t + bt) / 2 + math.sin(an) * ((bt - t) / 2 + (10 if math.sin(an) > 0 else 0)), w * math.cos(an)))
    P.sort()
    hull = []
    for seq in (P, P[::-1]):                                # the convex hull, one side after the other
        h = []
        for q in seq:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (q[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(q)
        hull += h[:-1]
    return hull


def _ruffs(c, b, H, K, detail, wind, behind, sides=(-1, 1)):
    """The wide cheek ruffs: layers of long soft hairs sweeping back and out from the cheeks, dark behind, pale in front.
    behind = the ones under the jaw, which the muzzle covers."""
    r = rng(3420)
    L = []
    for i in range(int(620 * clamp(detail + 0.2))):
        th = r.uniform(-0.70, 1.62)                         # 0 = out to the side, pi/2 = under the jaw
        q_ = 1 if i % 2 else -1
        row, kd, v1, w1 = r.random(), r.random(), r.uniform(0.8, 1.25), r.uniform(-0.12, 0.12)
        x = lerp(-58, 4, row)
        t, bt, w = b.ring(x)
        y, z = (t + bt) / 2 + 6 + math.sin(th) * (bt - t) * 0.46, w * 0.97 * math.cos(th) * q_
        if q_ not in sides:
            continue
        if (th > 0.55 + 0.9 * (1 - clamp(H.sn * 1.6))) != behind or (not behind and H.facing(0.10, 0, q_ * math.cos(th)) < -0.2):
            continue
        ln = lerp(58, 26, row) * v1 * (0.8 if b.pup else 1) * lerp(1, 0.7, clamp(-th))
        p, q = H(x, y, z), H(x - ln * 0.74, y + ln * (0.42 + 0.45 * max(0, math.sin(th))), z + ln * 0.46 * q_ * math.cos(th))
        L.append((row, p, q, kd, th, w1))
    L.sort(key=lambda h: h[0])
    for row, p, q, kd, th, w1 in L:
        a, d = math.atan2(q[1] - p[1], q[0] - p[0]) + w1 + 0.04 * math.sin(wind + 9 * kd), math.dist(p, q) + 4
        dark = clamp((-0.05 - th) * 3 + 0.2)
        col = mix(mix(K.pale, K.pal.light, kd * 0.8), mix(K.pal.base, K.saddle, kd), dark)
        if row < 0.40 and kd < 0.40:
            _hair(c, *p, a, d + 2, 3.0, (kd - 0.5) * 8, mix(K.pal.dark, K.tip, 0.25), 0.50)
        _hair(c, *p, a, d, 2.1, (kd - 0.5) * 8, col, 0.90)


def _face(c, b, H, up, lo, a, K, blink, look, detail, calm, tongue):
    ex, ey = b.eye
    sx = b.sx

    def coat():
        k = K.k
        for (x, y), r_, col, al, ky in (((-14, -56), 66, K.saddle, 0.95 * k, 0.9), ((22, -50), 40, K.saddle, 0.75 * k, 0.85), ((-36, -8), 44, K.rust, 0.34, 1)):
            _glow(c, *H(x, y, 0 if y < -40 else b.side(x, y)), r_, col, al, ky)
        for q in (-1, 1):
            f = H.facing(0.35, 0, 0.94 * q)
            if f > 0.02:
                m = clamp(f * 2.2)
                for x, y, r_, al in ((8, 24, 42, 1.0), (38, 14, 32, 1.0), (sx(74), 10, 28, 1.0), (sx(98), 8, 25, 0.95), (sx(124), 6, 20, 0.95), (-24, 38, 40, 0.9)):
                    _glow(c, *H(x, y, b.side(x, y) * q), r_, K.pale, al * m)
                _glow(c, *H(ex - 4, ey - 17, b.side(ex - 4, ey - 17) * q), 14, K.pale, 0.95 * m, 0.65, 0.3)              # the pale spot over the eye
                for x, y, r_, al in ((-20, 5, 15, 0.65), (-34, 14, 15, 0.50), (-48, 26, 15, 0.32)):                      # the dark line back from the eye
                    _glow(c, *H(ex + x, ey + y, b.side(ex + x, ey + y) * q), r_, K.saddle, al * m * k, 0.55, 0.6)
                _glow(c, *H(sx(70), -10, b.side(sx(70), -10) * q), 13, K.saddle, 0.32 * m * k, 0.6)                      # shade under the bridge
        _glow(c, *H(50, 40, 0), 60, K.pale, 0.8, 0.5)        # chin and throat
        for x, y, r_, al in ((30, -46, 22, 0.6), (56, -37, 18, 0.70), (sx(80), -31, 15, 0.66), (sx(104), -27, 13, 0.60), (sx(122), -25, 11, 0.45)):      # grey-brown bridge of the nose
            _glow(c, *H(x, y, 0), r_ * (1 + 0.15 * H.sn), mix(K.saddle, K.rust, 0.45), al, 0.85)
        for x, y, z, ln, kd, th in _art(b)[3][:int(1500 * clamp(detail))]:
            if H.facing(clamp(x / 160, 0.0, 0.55), math.sin(th) * 0.8, math.cos(th) * (1 if z > 0 else -1)) < 0.06:
                continue
            x2, w = sx(x), 1.0 if x < 40 else 0.6
            p, q = H(x2, y, z), H(x2 - 15 * ln * w, y + (5 if y > -8 else -2) * ln * w, z * 1.04)
            d = math.dist(p, q)
            if d < 2.5:
                q, d = (p[0], p[1] - 5 * ln), 5 * ln
            dark = y < -26 or (x < 16 and y < 2)
            col = (K.tip if kd < 0.35 else K.saddle if kd < 0.6 else K.pal.light) if dark else (K.pal.dark if kd < 0.28 else K.pale)
            _hair(c, *p, math.atan2(q[1] - p[1], q[0] - p[0]), d, 0.95, 1.0, col, 0.42 if dark else 0.36)
        _glow(c, *H(20, 50, 0), 46, SHADE, 0.22, 0.4)
    _masked(c, (_poly(up), _poly(lo)), coat)
    if detail > 0.3:                                        # the crown is furry: short hairs over its outline
        r = rng(3442)
        cx, cy = H(-10, -10, 0)
        for p, q in zip(up, up[1:] + up[:1]):
            n = math.dist(p, q)
            v = [r.random() for _ in range(int(n * 1.1) + 1)]
            if p[1] > cy - 22 or p[0] > H(30, -50, 0)[0] + 26 * H.sn:
                continue
            for u in v:
                x, y = lerp(p[0], q[0], u), lerp(p[1], q[1], u)
                a_ = math.atan2(y - cy, x - cx)
                a_ += (-1 if math.cos(a_) >= 0 else 1) * -0.9 * H.sn if H.sn > 0.4 else -0.95
                _hair(c, x - 8 * math.cos(a_), y - 8 * math.sin(a_), a_, 11 + 7 * ((u * 37) % 1), 1.5, 1, (K.saddle, K.tip, K.pal.base)[int(u * 97) % 3], 0.85)
    _mouth(c, b, H, a, tongue)

    for q in (-1, 1):                                       # black lips
        if H.facing(0.30, 0, 0.95 * q) < 0.05:
            continue
        pts = []
        for i, (x, y) in enumerate(b.lips):
            if i <= (H.sn > 0.75) + (H.sn > 0.9) - 1:
                continue
            nx = 0.85 * clamp((x - sx(96)) / 44)
            if H.facing(nx, 0, math.sqrt(1 - nx * nx) * q) < lerp(0.10, 0.45, max(0.0, H.sn) ** 4):
                continue
            pts.append(H(x, y - 7 * calm * (1 - i / 6) ** 3, b.side(x, min(y, b.ring(x)[1] - 3)) * q))
        if H.sn > 0.5:
            pts.append(H(sx(149), 9, 0))
        if len(pts) > 2:
            _ink(c, pts, 4.4 if a < 0.03 else 5.2, LIP_C, 0.95)
            if a >= 0.03:
                _ink(c, [pts[0]] + [H(*_jp((sx(v), 15 if v > 100 else 17), a), (13 if v < 120 else 8) * q) for v in (30, 52, 80, 108, 126)], 4.6, LIP_C, 0.95)
    _fill(c, _poly(H.outline(b.nose, (sx(147), -11, 0))), NOSE_C)       # the nose pad
    _glow(c, *H(sx(146), -20, 0), 8, (0.75, 0.75, 0.8), 0.55, 0.5)
    for q in (-1, 1):
        if H.facing(0.6, 0, 0.8 * q) > 0.1:
            c.save()
            c.translate(*H(sx(152), -9.5, 6.4 * q))
            c.rotate(H.roll + 0.5 * q)
            c.scale(1, 0.62)
            _fill(c, lambda cc: cc.arc(0, 0, 3.2, 0, TAU), (0, 0, 0), 0.9)
            c.restore()
    if H.sn > 0.15:
        _ink(c, [H(sx(157), -4, 0), H(sx(153), 3, 0), H(sx(149), 9, 0)], 2.4, LIP_C, 0.9)
    if detail > 0.5:
        for q in (-1, 1):                                   # whisker spots and whiskers
            if H.facing(0.35, 0, 0.94 * q) < 0.12:
                continue
            for i in range(9):
                x, y = sx(lerp(100, 130, (i % 3) / 2)), 5 * (i // 3)
                p0 = H(x, y, b.side(x, y) * q)
                _fill(c, lambda cc, p0=p0: cc.arc(*p0, 0.9, 0, TAU), LIP_C, 0.5)
                if i % 2 == 0:
                    p1 = H(x - 16, y + 9 + i, (b.side(x, y) + 30) * q)
                    _lock(c, *p0, math.atan2(p1[1] - p0[1], p1[0] - p0[0]), 34 + 3 * (i % 5), 0.55, 5, hexc("#4a4040"), 0.55)


def _head(c, st, b, H, parts, K, blink, look, detail, wind, ear, ear2, mouth, tongue, calm, seed, xray=None, xa=0.0):
    up, lo, a = parts
    front = H.sn > 0.62
    if front:
        _ear(c, st, b, H, -1, ear2, K, detail)
        _ear(c, st, b, H, 1, ear, K, detail)
    _ruffs(c, b, H, K, detail, wind, True)
    for p in (up, lo):
        _fill(c, _poly(p), K.pal.base)
    o = clamp((H.sn - 0.78) / 0.2)
    c.push_group()                                          # in profile the skull melts into the neck; the muzzle keeps its line
    _union(c, st, [_poly(up), _poly(lo)], K.pal, 40, 0, 110, seed, 1.0, ink=34)
    g = c.pop_group()
    c.set_source(g)
    if o < 1:
        m = cairo.LinearGradient(*H(-6, 0, 0), *H(34, 0, 0))
        m.add_color_stop_rgba(0, 0, 0, 0, o)
        m.add_color_stop_rgba(1, 0, 0, 0, 1)
        c.mask(m)
    else:
        c.paint()
    _face(c, b, H, up, lo, a, K, blink, look, detail, calm, tongue)
    if H.sn > 0.3:
        c.save()
        c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        c.rectangle(-700, -700, 1400, 1400)
        _poly(_muzzle(b, H))(c)
        c.clip()
        _ruffs(c, b, H, K, detail, wind, False, (-1,))
        c.restore()
    _ruffs(c, b, H, K, detail, wind, False, (1,))
    c.save()                                                # the far eye never sticks out past the head
    _poly(up)(c)
    c.clip()
    _eye(c, b, H, -1, blink, look, K)
    c.restore()
    _eye(c, b, H, 1, blink, look, K)
    if tongue > 0 and a > 0.03:
        j = [H(*_jp((b.sx(v), q), a), z) for v, q, z in ((92, 12, 2), (114, 9, 5), (129, 12, 10))]
        e = j[-1]
        pts = _smooth(j + [(e[0] + 5, e[1] + 10 * tongue), (e[0] + 4, e[1] + 22 * tongue), (e[0] + 1, e[1] + 32 * tongue)])
        band = _band(pts, lambda u: 8.5 if u < 0.80 else 7.9 * math.sqrt(max(0.0, 1 - ((u - 0.80) / 0.20) ** 2)) + 0.6)
        _fill(c, _poly(band), TONGUE)
        n_ = len(band)
        _ink(c, band[int(n_ * 0.22):int(n_ * 0.78)], 2.4, hexc("#6a2c36"), 0.9)
        _ink(c, pts[int(len(pts) * 0.35):int(len(pts) * 0.86)], 2.0, hexc("#b8606a"), 0.7)
    if xray:
        c.push_group()
        xray(c, H)
        c.pop_group_to_source()
        c.paint_with_alpha(xa)
    if not front:
        _ear(c, st, b, H, 1, ear, K, detail)
        if detail > 0.3:                                    # hair over the root of the ear
            r = rng(3440)
            bx, by = H(-24, -40, 34)
            for i in range(60):
                _hair(c, bx + r.uniform(-24, 26), by + r.uniform(-6, 12), math.pi * 0.98 + r.uniform(-0.5, 0.35) + H.roll, r.uniform(14, 24), 2.0, r.uniform(-3, 3),
                      (K.saddle, K.pal.base, K.tip, K.pal.dark)[i % 4], 0.75)


# ---------------------------------------------------------------- body pieces
def _tail(c, st, b, K, up, wag, swish, bob, detail):
    x, y = b.tail
    L, N = b.tail_len, 16
    pts = [(x + 14 * b.k, y + bob - 6 * b.k)]
    base = math.pi / 2 + 0.10 + up * 1.30                   # hanging .. straight out behind
    for i in range(1, N + 1):
        u = i / N
        a = base + 0.34 * (1 - u) ** 2 - 0.20 * u * max(0.0, up) + (0.05 + 0.34 * swish) * math.sin(wag - 1.7 * u) * (0.2 + u)
        px, py = pts[-1]
        pts.append((px + math.cos(a) * L / N, py + math.sin(a) * L / N))
    sm = _smooth(pts, n=4)

    def wd(t):
        return b.wn / U * lerp(15, 31, math.sin(math.pi * clamp(t * 0.82 + 0.02)) ** 0.9) * (1 if t < 0.60 else max(0.06, 1 - ((t - 0.60) / 0.40) ** 2) ** 0.62)
    path = _poly(_band(sm, wd))
    col = mix(K.pal.base, K.saddle, 0.25)
    _fill(c, path, col)
    _union(c, st, [path], Palette(col, K.pal.light, K.pal.dark, K.pal.line), *pts[8], 120, 3360, ink=34)

    def coat():
        for i in range(0, len(sm), 5):
            u = i / (len(sm) - 1)
            x0, y0 = sm[i]
            _glow(c, x0 + 14 * b.k, y0, 34 * b.k + 8, K.pale if u < 0.8 else K.saddle, 0.45)
            _glow(c, x0 - 22 * b.k, y0, 30 * b.k + 8, K.saddle, 0.5)
        _glow(c, *pts[4], 24 * b.k, K.tip, 0.75)            # the dark gland spot
        _glow(c, *pts[-1], 44 * b.k, K.tip, 0.95)
    _masked(c, [path], coat)
    h = len(sm) * 2 // 2
    rim = _band(sm, wd)
    far_, near_ = rim[:h], rim[h:][::-1]
    for pts_, sd, cols in ((far_, 1, (K.saddle, K.tip, K.pal.base)), (near_, -1, (K.pal.light, K.pal.base, K.saddle))):
        pts_ = pts_[6:]
        _edge(c, pts_, lambda u: b.k * 11 * clamp(u * 4), 3475 + sd, 2.6 / clamp(detail + 0.1, 0.3, 1), -sd, 0.86, cols if sd < 0 else cols, K.pal.line)
    r = rng(3470)
    n = len(sm)
    for _ in range(int(420 * clamp(detail + 0.1))):
        u, v, kd, ln, bd = r.random(), r.uniform(-0.95, 0.95), r.random(), r.uniform(20, 34), r.uniform(-5, 5)
        i = min(n - 2, int(u * (n - 1)))
        (x0, y0), (x1, y1) = sm[i], sm[i + 1]
        d = math.dist(sm[i], sm[i + 1]) or 1
        nx, ny, w = -(y1 - y0) / d, (x1 - x0) / d, wd(u)
        cl = K.tip if u > 0.88 else K.saddle if v > 0.2 or kd < 0.3 else K.pale if kd < 0.75 else K.pal.base
        _hair(c, x0 + nx * w * v, y0 + ny * w * v, math.atan2(y1 - y0, x1 - x0) + 0.22 * v, (ln + 12) * b.k, 1.6 * b.k + 0.4, bd * 0.6, cl, 0.62)


def _leg_coat(c, b, leg, hind, far, K, detail):
    sk, out, paw, hairs = leg
    P = sk.P
    c.save()
    c.push_group()
    k = 0.55 if far else 1.0
    for i, r_ in ((1, 90), (2, 80), (3, 70)):
        _glow(c, *P[i], r_ * b.k, K.leg, (0.45 if i == 1 else 0.85) * k)
    _glow(c, (P[1][0] + P[2][0]) / 2, (P[1][1] + P[2][1]) / 2, 84 * b.k, K.leg, 0.8 * k)
    if not hind:                                            # the dark line down the front of the foreleg
        for u in (0.15, 0.4, 0.65, 0.9):
            _glow(c, lerp(P[1][0], P[2][0], u) + 26 * b.k, lerp(P[1][1], P[2][1], u), 22 * b.k, K.saddle, 0.34 * k)
    else:
        _glow(c, P[2][0] - 16 * b.k, P[2][1], 34 * b.k, K.saddle, 0.45 * k)
    if far:
        y1 = b.p((0, 757))[1]
        g = cairo.LinearGradient(0, y1 - 40, 0, y1 + 110)
        g.add_color_stop_rgba(0, 0.10, 0.08, 0.10, 0.50)
        g.add_color_stop_rgba(1, 0.10, 0.08, 0.10, 0.06)
        c.set_source(g)
        c.paint()
    g = c.pop_group()
    c.push_group()
    _fill(c, _poly(out), (1, 1, 1))
    for p in paw:
        _fill(c, _poly(p), (1, 1, 1))
    m = c.pop_group()
    c.set_source(g)
    c.mask(m)
    c.restore()
    for x, y, ln, kd, i in hairs[:int(460 * clamp(detail))]:
        p, q = sk((x, y)), sk((x - 4 * b.k, y + 14 * ln * b.k))
        _hair(c, *p, math.atan2(q[1] - p[1], q[0] - p[0]), 14 * ln * b.k + 2, 0.85, 1.0, K.pal.dark if kd < 0.5 else K.pale, 0.34 * k)


def _paw(b, sk, hind):
    """The paw and its toes, each a closed outline, carried by the last bone."""
    x0 = 222 if hind else 968
    f = 1.10 if b.pup else 1.0
    out = [[sk.bone(3, v) for v in _smooth(b.hp if hind else b.fp, closed=True, n=5)]]
    for dx, y, rx, ry in TOES:
        out.append([sk.bone(3, b.p((x0 + dx + rx * f * math.cos(t), y + ry * math.sin(t)))) for t in np.linspace(0, TAU, 18, endpoint=False)])
    return out


def _paw_marks(c, b, leg, hind, far, K):
    sk = leg[0]
    x0 = 222 if hind else 968

    def q(x, y):
        return sk.bone(3, b.p((x, y)))
    for dx, y, rx, ry in TOES[1:]:                          # each toe's front edge over the one before
        _ink(c, [q(x0 + dx + rx * math.cos(t), y + ry * math.sin(t)) for t in (-1.25, -0.7, -0.15, 0.4, 0.85)], 2.4 * b.k + 0.5, K.pal.line, 0.70)
    for dx, y, rx, ry in TOES:                              # short dark claws
        a, e = q(x0 + dx + rx * 0.66, y + 6), q(x0 + dx + rx * 1.28, y + 17)
        _lock(c, *a, math.atan2(e[1] - a[1], e[0] - a[0]), math.dist(a, e), 2.4 * b.k + 0.4, -1, hexc("#2a2322"), 0.6 if far else 0.9)


# ---------------------------------------------------------------- the whole animal
def draw(c, st, x, y, s=1.0, walk=None, gait=0, settle=0.0, neck=0.0, turn=0.0, nod=0.0, mouth=0.0, tongue=0.0, blink=0.0, look=(0.0, 0.0), ear=0.2, ear2=None, tail=0.0,
         wag=0.0, swish=0.0, breathe=0.0, wind=0.0, calm=0.15, coat="barley", pup=False, detail=1.0, shadow=True, alpha=1.0, xray=None, xa=0.0):
    b, K = build(pup), COATS[coat]
    back, nhairs, lart, _ = _art(b)
    tx0, ty0, skin, rim, brim = _trunk(b, coat)
    ear2 = ear if ear2 is None else ear2
    seed, q_, P = 3400, b.k, b.p
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    feet = _feet(b, walk, gait, settle)
    nk, (hx, hy, ha), bob = _neck_pose(b, neck, walk, gait, settle, nod)
    if shadow:
        st.shadow(c, 20 * q_, 4, 300 * (0.62 if pup else 1), 17 * q_ + 3, 0.26)
    legs = {}
    for key in STAND:
        hind = key[1] == "h"
        J = b.hj if hind else b.fj
        sk = Skin(J, _pose(J, hind, feet[key], bob), bob)
        legs[key] = (sk, [sk(q) for q in lart[hind][0]], _paw(b, sk, hind), lart[hind][1])
    for key in ("fh", "ff"):                                # far legs, a tone darker
        sk, out, paw, _ = legs[key]
        parts = [_poly(out)] + [_poly(p) for p in paw]
        for p in parts:
            _fill(c, p, K.far.base)
        _union(c, st, parts, K.far, *sk.P[1], 150, seed + 5, ink=36)
        _leg_coat(c, b, legs[key], key == "fh", True, K, detail)
        _paw_marks(c, b, legs[key], key == "fh", True, K)
    _tail(c, st, b, K, tail, wag, swish, bob, detail)

    H = Head(turn, ha)
    hp = _head_parts(b, H, mouth)
    if H.sn <= 0.62:
        c.save()
        c.translate(hx, hy)
        c.scale(b.hl, b.hl)
        _ear(c, st, b, H, -1, ear2, K, detail)
        c.restore()

    cen = _smooth([(p, q) for p, q, _ in nk], n=8)          # the neck: one smooth band
    m = len(cen)

    def nw(t):
        v = clamp(t) * 6
        i = min(5, int(v))
        return lerp(nk[i][2], nk[i + 1][2], ease(v - i))
    nrm, under, crest = [], [], []
    for i, (px, py) in enumerate(cen):
        p, q = cen[max(0, i - 1)], cen[min(m - 1, i + 1)]
        d = math.dist(p, q) or 1
        nx, ny, w = -(q[1] - p[1]) / d, (q[0] - p[0]) / d, nw(i / (m - 1))
        nrm.append((nx, ny))
        v = w * (1 - 0.42 * clamp((i / (m - 1) - 0.72) / 0.28) ** 2)      # the throat curves in under the jaw
        under.append((px + nx * v, py + ny * v))
        crest.append((px - nx * w, py - ny * w))
    edge = [(px, py + bob) for px, py in back]
    if neck > 0 or pup:                                       # head down: the line of the back runs on over the withers into the neck
        j0 = next((i for i, q in enumerate(crest) if i > m * 0.40 * clamp(neck) and q[0] > edge[0][0] + 70 * q_), m // 2)
        p0, p1, p3 = edge[4], edge[0], crest[j0]
        e0, e3 = math.dist(p1, p3) * 0.28, math.dist(p1, p3) * 0.40
        d0, d3 = math.dist(p0, p1) or 1, math.dist(crest[j0], crest[j0 + 3]) or 1
        a1 = (p1[0] + (p1[0] - p0[0]) / d0 * e0, p1[1] + (p1[1] - p0[1]) / d0 * e0)
        a2 = (p3[0] - (crest[j0 + 3][0] - p3[0]) / d3 * e3, p3[1] - (crest[j0 + 3][1] - p3[1]) / d3 * e3)
        crest = [tuple((1 - u) ** 3 * p1[q] + 3 * u * (1 - u) ** 2 * a1[q] + 3 * u * u * (1 - u) * a2[q] + u ** 3 * p3[q] for q in (0, 1)) for u in np.linspace(0, 1, 14)] + crest[j0 + 1:]
    mid, ytop = P((560, 0))[0], P((0, 660))[1]
    belly = [(px, py + bob + (3 * breathe * q_ * clamp(2 - 2 * abs(px - mid) / (190 * q_)) if py > ytop else 0)) for px, py in _smooth(b.under, n=6)]
    up, lo = ([(hx + p * b.hl, hy + q * b.hl) for p, q in pts] for pts in hp[:2])
    nape = _poly([(hx + (math.cos(t) * 62 - 18 * math.cos(ha)) * b.hl, hy + (math.sin(t) * 58 - 18 * math.sin(ha)) * b.hl) for t in np.linspace(0, TAU, 30)])       # fills the corner between neck and skull
    parts = [_poly(edge + belly), _poly(under + crest[::-1]), nape]
    if H.sn < 0.62:
        parts += [_poly(up), _poly(lo)]
    for key in ("nh", "nf"):
        parts += [_poly(legs[key][1])] + [_poly(p) for p in legs[key][2]]
    for p in parts:
        _fill(c, p, K.pal.base)
    _union(c, st, parts, K.pal, 30 * q_, P((0, 560))[1], 330 * q_, seed, ink=40)

    def saved(surf, dy=0.0):
        c.save()
        c.translate(tx0, ty0 + bob + dy)
        c.scale(1 / RES, 1 / RES)
        c.set_source_surface(surf, 0, 0)
        c.paint()
        c.restore()

    def coat_():
        saved(skin)
        for i in range(0, m, 5):                            # neck: dark crest, pale throat
            (px, py), (nx, ny), w = cen[i], nrm[i], nw(i / (m - 1))
            _glow(c, px - nx * w * 0.9, py - ny * w * 0.9, w * 1.05, K.saddle, 0.50 * K.k)
            _glow(c, px + nx * w * 0.8, py + ny * w * 0.8, w * 1.0, K.pale, 0.42)
            _glow(c, px + nx * w * 0.1, py + ny * w * 0.1, w * 0.7, K.rust, 0.10)
        for u, v, ln, kd, i in nhairs:                      # the ruff lies back and down, long
            if i > 2000 * detail or u < 0.22 * (kd * 7 % 1):
                continue
            j = min(m - 2, int(u * (m - 1)))
            (px, py), (nx, ny), w = cen[j], nrm[j], nw(u)
            a = math.atan2(cen[j][1] - cen[j + 1][1], cen[j][0] - cen[j + 1][0]) - 0.42 * (0.4 + v) + 0.05 * math.sin(wind + 5 * kd + 3 * u)
            sad = clamp(0.25 - 1.1 * v)
            if kd < 0.40:
                col, al = mix(K.pal.dark, K.tip, sad), 0.42 + 0.30 * sad
            elif kd < 0.85:
                col, al = mix(K.pale, K.pal.light, sad), 0.55 - 0.15 * sad
            else:
                col, al = mix(K.rust, K.saddle, sad), 0.28
            _hair(c, px + nx * w * v, py + ny * w * v, a, (27 + 7 * abs(v)) * ln * q_ + 3, 1.45 * (0.6 + 0.4 * q_), (4 if kd > 0.5 else -4) * ln * q_, col, al)
        for key in ("nh", "nf"):
            _leg_coat(c, b, legs[key], key == "nh", False, K, detail)
    _masked(c, parts, coat_)
    step = 2.1 / clamp(detail + 0.1, 0.3, 1)
    dk = (K.saddle, K.tip, mix(K.saddle, K.pal.base, 0.5), K.saddle)
    lt = (K.pal.light, K.pale, K.pal.base, K.leg)
    saved(rim)
    saved(brim, 3 * breathe * q_)
    if neck < 0.3:                                          # the chest below the ruff
        _edge(c, belly, lambda u: q_ * 16 * clamp((u - 0.80) * 9) * clamp((lerp(0.91, 1.0, clamp(-neck)) - u) * 14), 3505, step, -1, -0.72, lt, K.pal.line)
    _edge(c, crest, lambda u: q_ * 17 * ease(clamp(u / (0.35 if neck <= 0 else 0.12))) * clamp((1.0 - u) * 7), 3503, step, 1, -0.80, dk, K.pal.line)
    _edge(c, under, lambda u: q_ * 20 * ease(clamp((u - 0.02 - 0.30 * clamp(neck)) / 0.30)) * clamp((1.03 - u) * 7), 3504, step, -1, -0.74, lt, K.pal.line)
    for key, rest, a in (("nh", [(356, 600), (350, 668), (318, 730)], 0.45), ("nf", [(762, 690), (772, 740), (788, 800)], 0.50), ("nf", [(948, 640), (938, 700), (916, 765)], 0.30)):
        _ink(c, [legs[key][0](P(q)) for q in rest], 2.6 * q_ + 0.4, K.pal.line, a)
    _paw_marks(c, b, legs["nh"], True, False, K)
    _paw_marks(c, b, legs["nf"], False, False, K)

    c.translate(hx, hy)
    c.scale(b.hl, b.hl)
    _head(c, st, b, H, hp, K, float(blink), look, detail * 0.6, wind, ear, ear2, mouth, tongue, calm, seed + 9, xray, xa)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def draw_head(c, st, x, y, s=1.0, turn=0.0, nod=0.0, mouth=0.0, tongue=0.0, blink=0.0, look=(0.0, 0.0), ear=0.3, ear2=None, wind=0.0, calm=0.15, coat="barley", pup=False, ruff=True,
              alpha=1.0, xray=None, xa=0.0):
    """Close-up: the head with the thick ruff fading out below."""
    b, K = build(pup), COATS[coat]
    ear2 = ear if ear2 is None else ear2
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    H = Head(turn, nod)
    hp = _head_parts(b, H, mouth)
    if H.sn <= 0.62:
        _ear(c, st, b, H, -1, ear2, K, 1)
    if ruff:
        q = H.cs                                            # from the front the neck drops straight down behind the face
        back = _smooth([(lerp(-60, -34, q), -34), (-92, 24), (lerp(-124, -150, q), 100), (lerp(-146, -214, q), 190), (lerp(-160, -268, q), 280)], n=8)
        thr = _smooth([(lerp(160, 96, q), 290), (lerp(146, 92, q), 200), (lerp(124, 78, q), 120), (lerp(92, 50, q), 62), (lerp(56, 10, q), 34)], n=8)
        path = _poly(back + thr)
        _fill(c, path, K.pal.base)
        _union(c, st, [path], K.pal, 0, 130, 220, 3380, ink=36)

        def coat_():
            for px, py, rr, col, al in ((back[20][0], 130, 100, K.saddle, 0.75 * K.k), (lerp(0, 50, q), 190, 110, K.pale, 0.85), (lerp(0, 30, q), 90, 80, K.pale, 0.6),
                                        (lerp(124, back[20][0], q), 130, 100, K.saddle, 0.7 * K.k)):
                _glow(c, px, py, rr, col, al, 1.5)
            r = rng(3383)
            for _ in range(2200):
                v, w, kd, da, ln, bd = r.random(), r.random(), r.random(), r.uniform(-0.2, 0.2), r.uniform(0.7, 1.3), r.uniform(-8, 8)
                j = min(len(back) - 1, int(v * len(back)))
                p0, p1 = back[j], thr[-1 - j]
                g = lerp(clamp((abs(w - 0.5) - 0.28) * 5), clamp((0.40 - w) * 2.6), q)
                a = lerp(math.pi / 2 + (0.5 - w) * 1.0, lerp(1.95, 1.50, w) + (0.45 if w < 0.3 else 0), q)
                col = mix(K.pal.dark, K.tip, g) if kd < 0.36 else mix(K.pale, K.pal.light, g) if kd < 0.86 else mix(K.rust, K.saddle, g)
                _hair(c, lerp(p0[0], p1[0], w), lerp(p0[1], p1[1], w), a + da + 0.04 * math.sin(wind + 5 * kd), 34 * ln, 1.7, bd * 0.6, col, 0.5)
            _glow(c, 10, 66, 74, SHADE, 0.35, 0.5)
        _masked(c, [path], coat_)
        side = (K.pal.base, K.saddle, K.pal.light)
        _edge(c, back, lambda u: 24 * clamp(u * 6), 3381, 2.0, -1, 0.74, (K.saddle, K.tip, K.pal.dark, K.pal.base) if q > 0.4 else side, K.pal.line)
        _edge(c, thr, lambda u: 25 * clamp((1.02 - u) * 5), 3382, 2.0, -1, -0.74, (K.pal.light, K.pale, K.pal.base, K.leg) if q > 0.4 else side, K.pal.line)
    _head(c, st, b, H, hp, K, float(blink), look, 1.0, wind, ear, ear2, mouth, tongue, calm, 3380, xray, xa)
    g = c.pop_group()
    c.set_source(g)
    if ruff:
        m = cairo.LinearGradient(0, 170, 0, 275)
        m.add_color_stop_rgba(0, 0, 0, 0, alpha)
        m.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.mask(m)
    else:
        c.paint_with_alpha(alpha)
    c.restore()
