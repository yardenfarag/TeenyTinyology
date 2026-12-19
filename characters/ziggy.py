"""ZIGGY — the zebra foal (plains zebra, Equus quagga, male, a few weeks old). Cream coat with soft BROWN stripes (they
darken with age), fuzzy upright mane that runs on along his back, long knobbly legs, short face with a domed forehead,
dark velvety muzzle, big dark eyes, a short striped tail with a tuft. Springy, curious, easily surprised.

The same equine rig also draws two unnamed animals: draw_mother (grown plains zebra mare) and draw_horse (a plain bay
horse, with coat=None | "black" | "white" | "striped" for the cloth coats).

Must-haves (from photos and anatomy):
  1. Foal: withers height about 0.65 of the mother's; his legs take up well over half his height, hers about half.
  2. Front leg: elbow tucked at the bottom of the chest, the KNEE bends so the foot folds BACK; hind leg: stifle at the
     flank, the HOCK points BACK. Short sloping pastern, one solid hoof on each leg.
  3. Stripes stand upright on neck and shoulder, lean back along the ribs, then fan out and lie almost flat over the rump;
     on the legs they are rings across the leg; on the shoulder the two systems meet in a pointed arch.
  4. The mane stands up like a brush and carries the neck stripes on into it. A horse's mane hangs.
  5. Face: thin lines run down the nose, curved ones cross the cheek; the muzzle is dark.
  6. Tail: a thin striped stalk ending in a dark tuft (a horse's tail is long hair from the top).
  7. Walk: hind foot, then the front foot on the SAME side, then the other pair (near hind, near fore, far hind, far
     fore), each foot still on the ground while it bears weight. The head nods gently with the steps.
  8. Ears long, rounded and mobile, pale with a dark tip.

draw(c, st, x, y, s, ...) — side view facing right, (x, y) = the ground under his middle.
pose: walk (distance covered since the start, in LOCAL units: feed world_distance / s and the feet stay planted) or None,
      settle (0 walking .. 1 standing square: lets him stop), trot (bool), graze (0 head up .. 1 nose at the grass),
      nod (-1 .. 1 head up / down), ear, ear2 (-1 pinned back .. 1 forward; ear2 = far ear), tail (phase), swish (0..1 how
      hard the tail swings), flick (-1 over the flank .. 1 out behind; adds to the swing), stamp (0..1 near front foot up),
      blink, happy, look, breathe, lean (body lowered by this many units), shadow, alpha
head_world(x, y, s, graze, nod, p, who) and back_world(x, y, s, u, who) — world points (head-local p; u 0 withers .. 1 rump).
"""
import math

import cairo

from engine.core import TAU, Palette, clamp, ease, ellipse, hexc, lerp, mix, rng, rot_pt, shade

NAME = "Ziggy"
SPECIES = "plains zebra foal"

CREAM = Palette("#f3e8d3", "#fffaf0", "#cdbb9c", "#4a3626")
FOAL = Palette("#f4e6cc", "#fff8ea", "#d2b98f", "#57391f")
BAY = Palette("#93603a", "#bd8656", "#5f3a20", "#2e1b0f")
BLACK = hexc("#2c2422")
BROWN = hexc("#75492c")
HOOF = Palette("#4a403c", "#7d716b", "#2b2422")
HOOF_H = Palette("#57483e", "#8a786a", "#33281f")
HAIR = Palette("#33241c", "#6a5142", "#1c120d")
MUZ = hexc("#33282a")
MUZ_F = hexc("#4b3430")

MOTHER_K = 1.24                                             # mother's s for a foal drawn at s = 1 (he is 0.65 of her height)
HORSE_K = 1.45                                              # a riding horse beside him


# ---------------------------------------------------------------- small geometry helpers
def _smooth(pts, closed=False, n=8):
    """Dense Catmull-Rom polyline through pts."""
    m = len(pts)
    out = []
    for i in range(m if closed else m - 1):
        p0 = pts[i - 1] if (i > 0 or closed) else pts[i]
        p1, p2 = pts[i], pts[(i + 1) % m]
        p3 = pts[(i + 2) % m] if (i + 2 < m or closed) else p2
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[j] + (p2[j] - p0[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    if not closed:
        out.append(tuple(pts[-1]))
    return out


def _poly(pts):
    def path(cc):
        cc.move_to(*pts[0])
        for p in pts[1:]:
            cc.line_to(*p)
        cc.close_path()
    return path


def _band(center, width):
    """A closed ribbon round a centre line; width(t) = half width at 0..1."""
    n = len(center)
    a, b = [], []
    for i, (x, y) in enumerate(center):
        x0, y0 = center[max(0, i - 1)]
        x1, y1 = center[min(n - 1, i + 1)]
        d = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / d, (x1 - x0) / d
        w = width(i / (n - 1))
        a.append((x + nx * w, y + ny * w))
        b.append((x - nx * w, y - ny * w))
    return a + b[::-1]


def _pw(x, knots):
    """Piecewise-linear map through (x, y) knots, extended past both ends."""
    i = 0
    while i < len(knots) - 2 and x > knots[i + 1][0]:
        i += 1
    (a, fa), (b, fb) = knots[i], knots[i + 1]
    return fa + (x - a) * (fb - fa) / (b - a)


def _fill(c, path, col, a=1.0):
    path(c)
    c.set_source_rgba(col[0], col[1], col[2], a)
    c.fill()


def _solid(c, st, path, pal, cx, cy, r, seed):
    """An opaque underpaint, then the styled shape."""
    _fill(c, path, pal.base)
    st.part(c, path, pal, cx, cy, r, seed=seed)


# ---------------------------------------------------------------- the grown zebra, standing: everything else is a warp of it
TRUNK = [(112, -502), (60, -490), (0, -479), (-70, -483), (-140, -494), (-195, -482), (-235, -448), (-262, -390), (-256, -320),
         (-200, -270), (-118, -238), (-60, -216), (20, -203), (90, -210), (140, -232), (200, -272), (241, -325), (238, -385), (196, -450)]
SPINE = [(-235, -448), (-195, -482), (-140, -494), (-70, -483), (0, -479), (60, -490), (112, -502)]
HIND_J = [(-180, -400), (-118, -262), (-222, -189), (-208, -46), (-172, 0)]
HIND = [(-140, -440), (-102, -340), (-86, -274), (-106, -238), (-150, -214), (-190, -192), (-203, -164), (-201, -110), (-199, -66), (-193, -47),
        (-188, -24), (-213, -24), (-222, -44), (-219, -66), (-222, -110), (-229, -156), (-249, -186), (-250, -200), (-236, -222), (-228, -250), (-242, -300), (-262, -372), (-228, -445)]
FORE_J = [(150, -400), (120, -262), (129, -148), (127, -45), (166, 0)]
FORE = [(196, -370), (186, -305), (166, -255), (150, -205), (144, -165), (147, -147), (140, -126), (137, -90), (137, -58), (140, -44),
        (148, -24), (123, -24), (116, -44), (118, -60), (117, -90), (114, -124), (111, -147), (112, -170), (103, -215), (88, -262), (84, -320), (110, -390)]
H_HOOF = [(-189, -27), (-173, 0), (-215, 0), (-213, -25)]
F_HOOF = [(147, -27), (165, 0), (121, 0), (123, -25)]
# body-stripe guides, from the spine down; the last ones lie flat over the rump (they start on its back edge)
GUIDES = [[(138, -500), (172, -440), (204, -370), (226, -292)], [(76, -494), (104, -440), (128, -385), (146, -330)],
          [(14, -481), (44, -400), (66, -310), (74, -208)], [(-56, -482), (-18, -400), (12, -305), (24, -200)],
          [(-126, -494), (-78, -420), (-40, -325), (-26, -208)], [(-186, -486), (-132, -432), (-88, -345), (-70, -226)],
          [(-236, -452), (-184, -424), (-124, -355), (-96, -256)], [(-262, -392), (-214, -384), (-150, -334), (-104, -262)],
          [(-264, -318), (-218, -320), (-162, -296), (-112, -250)], [(-246, -258), (-216, -262), (-172, -252), (-130, -232)]]


class Build:
    """One animal: how the grown zebra's drawing is stretched, plus its head, neck, colours and tail."""

    def __init__(self, **k):
        self.__dict__.update(k)
        self.kx = (self.xs[1] - self.xs[0]) / 503.0

    def tx(self, x):
        return self.xs[0] + (x + 262) * self.kx

    def trunk(self, p):
        return self.tx(p[0]), _pw(p[1], self.ty)

    def leg(self, p, hind):
        J = HIND_J if hind else FORE_J
        cx = -222 if hind else 129
        k = lerp(self.kx, self.lk, ease(clamp((p[1] - J[1][1] + 40) / 80)))
        return self.tx(cx) + (p[0] - cx) * k, _pw(p[1], self.hy if hind else self.fy)

    def spine(self, u):
        """A point on the back, u = 0 at the withers .. 1 at the rump."""
        x = lerp(112, -215, u)
        return self.trunk((x, _pw(x, SPINE)))


ADULT = Build(kind="zebra", xs=(-262, 241), ty=[(-502, -502), (-203, -203)], hy=[(-502, -502), (0, 0)], fy=[(-502, -502), (0, 0)], lk=1.0, hl=1.0, mane=40,
              head=((330, -590, 0.92), (352, -150, 1.28)), stride=370, pal=CREAM, ink=BLACK, muz=MUZ, tail=(300, 26), foal=0)
FOAL_B = Build(kind="zebra", xs=(-166, 154), ty=[(-502, -402), (-203, -238)], hy=[(-502, -402), (-262, -246), (-189, -172), (-46, -41), (0, 0)],
               fy=[(-502, -402), (-262, -246), (-148, -138), (-45, -41), (0, 0)], lk=0.80, hl=0.85, mane=34, head=((230, -496, 0.72), (238, -108, 1.30)), stride=310,
               pal=FOAL, ink=BROWN, muz=MUZ_F, tail=(182, 19), foal=1)
HORSE_B = Build(kind="horse", xs=(-268, 250), ty=[(-502, -500), (-203, -226)], hy=[(-502, -500), (0, 0)], fy=[(-502, -500), (0, 0)], lk=0.98, hl=0.98, mane=0,
                head=((372, -640, 0.84), (372, -148, 1.28)), stride=390, pal=BAY, ink=BLACK, muz=hexc("#3a2a24"), tail=(330, 40), foal=0)
WHO = {"ziggy": FOAL_B, "mother": ADULT, "horse": HORSE_B}


# ---------------------------------------------------------------- legs: skeleton, gait, skinning
def _foot(ph, A, h, duty):
    """(dx, dy, pitch) of the toe at phase ph: planted and sliding back under the body, then lifted, folded and swung on."""
    ph %= 1.0
    if ph < duty:
        u = ph / duty
        return A * (1 - 2 * u), 0.0, 0.72 * ease(clamp((u - 0.74) / 0.26))
    u = (ph - duty) / (1 - duty)
    x = -A + 2 * A * lerp(0.5 - 0.5 * math.cos(math.pi * u), u, 0.14)
    if u < 0.3:
        pitch = lerp(0.72, 1.25, ease(u / 0.3))
    elif u < 0.85:
        pitch = lerp(1.25, -0.08, ease((u - 0.3) / 0.55))
    else:
        pitch = lerp(-0.08, 0.0, (u - 0.85) / 0.15)
    return x, -h * max(0.0, math.sin(math.pi * u)) ** 1.2, pitch


def _pose_limb(J, hind, off, bob):
    """Posed joints for a toe moved by off = (dx, dy, pitch)."""
    dx, dy, pitch = off
    toe = (J[4][0] + dx, J[4][1] + dy)
    fx, fy = rot_pt(J[3][0] - J[4][0], J[3][1] - J[4][1], pitch)
    fet = (toe[0] + fx, toe[1] + fy)
    P0 = (J[0][0], J[0][1] + bob)

    def sub(a, b):
        return a[0] - b[0], a[1] - b[1]
    if hind:                                                # stifle and hock fold together (thigh and cannon stay parallel)
        F, T, C = sub(J[1], J[0]), sub(J[2], J[1]), sub(J[3], J[2])
        K = (F[0] + C[0], F[1] + C[1])
        k, t = math.hypot(*K), math.hypot(*T)
        V = sub(fet, P0)
        D = clamp(math.hypot(*V), abs(k - t) + 4, k + t - 2)
        a0 = math.atan2(K[0] * T[1] - K[1] * T[0], K[0] * T[0] + K[1] * T[1])
        a = math.copysign(math.acos(clamp((D * D - k * k - t * t) / (2 * k * t), -1, 1)), a0)
        phi = a - a0
        rx, ry = rot_pt(*T, phi)
        th = math.atan2(V[1], V[0]) - math.atan2(K[1] + ry, K[0] + rx)
        s = rot_pt(*F, th)
        P1 = (P0[0] + s[0], P0[1] + s[1])
        h = rot_pt(*T, th + phi)
        return [P0, P1, (P1[0] + h[0], P1[1] + h[1]), fet, toe]
    e = rot_pt(J[1][0] - J[0][0], J[1][1] - J[0][1], -0.30 * math.atan2(dx, 260))      # the elbow follows the foot a little
    P1 = (P0[0] + e[0], P0[1] + e[1])
    L1, L2 = math.dist(J[1], J[2]), math.dist(J[2], J[3])
    V = sub(fet, P1)
    d = math.hypot(*V)
    k = max(1.0, d / (L1 + L2 - 0.4))
    L1, L2 = L1 * k, L2 * k
    ca = clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1)
    ang = math.atan2(V[1], V[0]) - math.acos(ca)            # the knee swings forward, the foot folds back
    return [P0, P1, (P1[0] + math.cos(ang) * L1, P1[1] + math.sin(ang) * L1), fet, toe]


class Skin:
    """Moves points of the standing drawing with the posed bones (smooth blending at every joint)."""

    def __init__(self, J, P, bob):
        self.J, self.P, self.bob = J, P, bob
        h = abs(J[2][1])
        top = abs(J[0][1])
        self.cut = [(-0.86 * top, 0.16 * top), (J[1][1], 0.15 * h), (J[2][1], 0.09 * h), (J[3][1], 0.06 * h)]
        self.rot = []
        for i in range(4):
            a, b, p, q = J[i], J[i + 1], P[i], P[i + 1]
            ax = math.atan2(b[1] - a[1], b[0] - a[0])
            self.rot.append((math.atan2(q[1] - p[1], q[0] - p[0]) - ax, math.dist(p, q) / math.dist(a, b), ax))

    def bone(self, i, p):
        if i < 0:
            return p[0], p[1] + self.bob
        th, k, ax = self.rot[i]
        u, v = rot_pt(p[0] - self.J[i][0], p[1] - self.J[i][1], -ax)
        dx, dy = rot_pt(u * k, v, ax + th)
        return self.P[i][0] + dx, self.P[i][1] + dy

    def whole(self, pts, yc):
        """Moves a ring as one piece, by the joint its middle lies at (point by point it would fold at a bent stifle)."""
        y, hw = self.cut[1]
        w = ease(clamp((yc - y + hw) / (2 * hw)))
        return [tuple(lerp(m, n, w) for m, n in zip(self.bone(0, p), self.bone(1, p))) for p in pts]

    def __call__(self, p):
        i = -1
        for k, (yc, hw) in enumerate(self.cut):
            if p[1] > yc + hw:
                i = k
            elif p[1] > yc - hw:
                w = ease((p[1] - yc + hw) / (2 * hw))
                a, b = self.bone(k - 1, p), self.bone(k, p)
                return lerp(a[0], b[0], w), lerp(a[1], b[1], w)
            else:
                break
        return self.bone(i, p)


PHASES = {"nh": 0.0, "nf": 0.25, "fh": 0.5, "ff": 0.75}      # contact order is set by 1 - phase: see _feet
TROT = {"nh": 0.0, "ff": 0.0, "fh": 0.5, "nf": 0.5}         # diagonal pairs
STAND = {"nh": (-16, 0, 0), "nf": (-4, 0, 0), "fh": (40, 0, 0), "ff": (30, 0, 0)}


def _feet(b, walk, settle, trot, stamp):
    out = {}
    duty, ph0 = (0.46, TROT) if trot else (0.64, PHASES)
    for i, k in enumerate(("nh", "nf", "fh", "ff")):
        sx = STAND[k][0] * (0.72 if b.foal else 1.0)
        f = (sx, 0.0, 0.0)
        if walk is not None:
            stride = b.stride * (1.25 if trot else 1.0)
            # a foot that lands a quarter of a stride LATER is a quarter BEHIND in phase
            f = _foot(walk / stride - ph0[k], stride * duty / 2, (46 if trot else 34) * (0.9 if b.foal else 1.0), duty)
            if settle > 0:
                u = ease(clamp(settle * 1.9 - 0.3 * i))
                f = (lerp(f[0], sx, u), lerp(f[1], 0, u) - 14 * math.sin(math.pi * u) * min(1, abs(f[0] - sx) / 30), f[2] * (1 - u))
        out[k] = f
    if stamp > 0:
        x, y, p = out["nf"]
        out["nf"] = (x - 6 * stamp, y - 74 * stamp, p + 1.15 * stamp)
    return out


# ---------------------------------------------------------------- head
HEAD = [(-40, -46), (-18, -55), (14, -52), (58, -41), (102, -30), (136, -25), (155, -14), (163, 2), (160, 17), (150, 24), (149, 34), (134, 42),
        (112, 37), (78, 38), (46, 49), (14, 56), (-18, 52), (-40, 30), (-50, -6)]
HEAD_F = [(-40, -42), (-22, -56), (8, -60), (42, -50), (74, -33), (100, -24), (117, -15), (125, 0), (122, 15), (113, 21), (111, 31), (98, 37),
          (80, 34), (56, 37), (32, 47), (4, 52), (-22, 47), (-42, 26), (-49, -6)]
# three thin lines down the nose, then bands that curve round the cheek (rings round the muzzle)
FACE = [([(-6, -60), (40, -50), (80, -38), (116, -28)], 3.2), ([(2, -46), (30, -46), (80, -30), (116, -19)], 2.8), ([(50, -34), (82, -21), (112, -9)], 2.8),
        ([(106, -4), (97, 12), (102, 40)], 4.4), ([(90, -10), (77, 8), (84, 40)], 5.2), ([(72, -16), (56, 8), (64, 46)], 5.8), ([(50, -6), (36, 14), (43, 54)], 5.8),
        ([(18, -6), (16, 20), (25, 58)], 5.4), ([(5, -26), (-3, 8), (7, 60)], 5.4), ([(-9, -50), (-20, -4), (-12, 58)], 5.4), ([(-27, -52), (-38, -10), (-33, 40)], 4.8)]
FACE_F = [([(-8, -64), (26, -58), (58, -43), (88, -27)], 2.9), ([(0, -46), (24, -47), (58, -32), (86, -17)], 2.5), ([(42, -32), (64, -18), (84, -7)], 2.5),
          ([(82, -2), (75, 12), (79, 36)], 3.8), ([(70, -9), (58, 8), (63, 38)], 4.6), ([(55, -15), (43, 8), (48, 42)], 5.0), ([(42, 0), (28, 16), (32, 50)], 5.0),
          ([(14, 0), (12, 22), (17, 54)], 4.8), ([(1, -18), (-5, 10), (2, 56)], 4.8), ([(-12, -50), (-21, -4), (-15, 54)], 4.8), ([(-28, -50), (-38, -10), (-34, 34)], 4.4)]
EYE = {0: (30, -23, 12.5), 1: (25, -20, 15.0)}


def head_pose(b, graze=0.0, nod=0.0):
    k = ease(graze)
    (x0, y0, a0), (x1, y1, a1) = b.head
    n = nod * (1 - 0.5 * k)
    return lerp(x0, x1, k) + 50 * math.sin(math.pi * k) + 16 * n, lerp(y0, y1, k) + 40 * n, lerp(a0, a1, k) + 0.24 * n


def head_world(x, y, s, graze=0.0, nod=0.0, p=(0.0, 0.0), who="ziggy"):
    b = WHO[who]
    hx, hy, ha = head_pose(b, graze, nod)
    px, py = rot_pt(p[0] * b.hl, p[1] * b.hl, ha)
    return x + (hx + px) * s, y + (hy + py) * s


def back_world(x, y, s, u=0.5, who="ziggy"):
    px, py = WHO[who].spine(u)
    return x + px * s, y + py * s


def _ear(c, st, b, pal, ink, ang, far=False):
    """A long rounded ear, root at the origin, pointing up (-y) at ang = 0."""
    L, w = (58, 16) if b.kind == "horse" else (82, 23) if b.foal else (76, 23)
    c.save()
    c.rotate(ang)
    path = _poly(_smooth([(-10, 6), (-w, -L * 0.40), (-w * 0.80, -L * 0.78), (1, -L), (w * 0.72, -L * 0.74), (w * 0.92, -L * 0.36), (10, 6)], closed=True))
    _solid(c, st, path, pal, 0, -L * 0.5, L * 0.6, 2111)
    c.save()
    path(c)
    c.clip()
    c.set_source_rgba(*ink)
    if b.kind == "zebra":
        c.rectangle(-40, -L - 4, 80, L * 0.24)
        if far:
            c.rectangle(-40, -L * 0.56, 80, L * 0.14)
        c.fill()
    if not far:                                             # the hollow, with pale hairs
        _fill(c, _poly(_smooth([(-3, 2), (-w * 0.50, -L * 0.42), (-1, -L * 0.86), (w * 0.52, -L * 0.42), (5, 2)], closed=True)),
              mix(hexc("#6a4c42"), pal.dark, 0.3), 0.92)
        for i in range(6):
            st.line(c, [(-9 + i * 3.4, -2), (-6 + i * 2.4, -L * (0.34 + 0.05 * (i % 3)))], 1.8, pal.light, 0.7)
    c.restore()
    c.restore()


def _glow(c, x, y, r, col, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, col[0], col[1], col[2], a)
    g.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
    c.set_source(g)
    c.paint()


def _head_marks(c, st, b, pal, ink, happy):
    f = b.foal
    c.save()
    _poly(_smooth(HEAD_F if f else HEAD, closed=True))(c)
    c.clip()
    if b.kind == "zebra":
        for pts, w in FACE_F if f else FACE:
            _fill(c, _poly(_band(_smooth(pts), lambda t, w=w: w * (0.35 + 0.75 * math.sin(math.pi * (0.12 + 0.76 * t))))), ink, 0.93)
    else:
        _glow(c, 10, 20, 70, pal.light, 0.35)                # a rounder cheek
    x1 = 122 if f else 158
    g = cairo.LinearGradient(x1 - 48, -8, x1 - 14, 2)        # dark velvet muzzle
    for stop, a in ((0, 0), (0.55, 0.75), (1, 1)):
        g.add_color_stop_rgba(stop, *b.muz[:3], a)
    c.set_source(g)
    c.paint()
    if b.kind == "zebra":                                   # a rusty patch where the stripes end on the nose
        _glow(c, x1 - 42, -22, 22, (0.60, 0.36, 0.20), 0.55)
    g = cairo.LinearGradient(0, 18, 0, 56)                   # shade under the jaw
    g.add_color_stop_rgba(0, 0.25, 0.14, 0.06, 0)
    g.add_color_stop_rgba(1, 0.25, 0.14, 0.06, 0.28)
    c.set_source(g)
    c.paint()
    c.restore()
    # jowl: a soft line, not an outline, so the head stays one piece with the neck
    st.line(c, _smooth([(-34, 2), (-30, 28), (-8, 46), (20, 47)] if f else [(-38, 2), (-34, 30), (-10, 50), (22, 52)]), 2.4, pal.line, 0.42)
    nx, ny = (112, -4) if f else (148, -6)
    ellipse(c, nx, ny, 6.8 if f else 8.5, 4.4, 0.9)
    c.set_source_rgba(0.07, 0.04, 0.04, 1)
    c.fill()
    c.arc(nx - 2, ny - 7, 7, -2.6, -0.4)
    c.set_source_rgba(1, 0.9, 0.85, 0.28)
    c.set_line_width(2)
    c.stroke()
    if st.faces:
        d = 5 * happy
        m = [(119, 16), (104, 22 + d), (86, 19 + d), (75, 15 - d)] if f else [(156, 19), (140, 26 + d), (118, 23 + d), (104, 18 - d)]
        st.line(c, _smooth(m), 2.8, mix(b.muz, hexc("#d8a596"), 0.50))


def _draw_eye(c, st, b, blink, look):
    ex, ey, er = EYE[b.foal]
    ring = b.ink if b.kind == "zebra" else hexc("#4a2c18")
    ellipse(c, ex, ey, er * 1.42, er * 1.20, 0.3)            # dark skin round the eye
    c.set_source_rgba(*ring[:3], 0.9)
    c.fill()
    if blink:                                               # the lid comes down: pale skin, a dark lash line at the bottom
        ellipse(c, ex, ey - 1, er * 1.14, er * 0.98, 0.3)
        c.set_source_rgba(*mix(b.pal.base, b.pal.dark, 0.45)[:3], 1)
        c.fill()
        lid = _smooth([(ex - er * 1.10, ey + er * 0.02), (ex - er * 0.45, ey + er * 0.56), (ex + er * 0.45, ey + er * 0.66), (ex + er * 1.10, ey + er * 0.30)])
        st.line(c, lid, 4.2, hexc("#1c120d"), 1.0)
        for k in (0.30, 0.55, 0.80):
            px, py = lid[int(k * (len(lid) - 1))]
            st.line(c, [(px, py), (px + 2.5, py + er * 0.42)], 2.4, hexc("#1c120d"), 0.95)
        return
    st.eye(c, ex, ey, er, 1.0, look, iris=hexc("#3a2416") if st.realistic else None)
    c.arc(ex + er * 0.35, ey + er * 0.4, er * 0.15, 0, TAU)
    c.set_source_rgba(1, 1, 1, 0.75)
    c.fill()
    for k in range(3):
        a = -2.35 + k * 0.40
        st.line(c, [(ex + math.cos(a) * er * 1.15, ey + math.sin(a) * er * 1.15), (ex + math.cos(a) * er * 1.75, ey + math.sin(a) * er * 1.7)], 2.4, hexc("#1c120d"), 0.95)


# ---------------------------------------------------------------- neck, mane, tail
def _neck(b, hx, hy, ha, bob, graze=0.0):
    """(crest, throat): the two edges of the neck, from the body to the head."""
    h = b.hl
    (ax, ay), (bx, by) = b.trunk((112, -502)), b.trunk((243, -336))
    px, py = rot_pt((-34 if b.foal else -32) * h, (-48 if b.foal else -50) * h, ha)
    qx, qy = rot_pt((-6 if b.foal else 0) * h, 48 * h, ha)

    def curve(p, q, bulge, n=20):
        dx, dy = q[0] - p[0], q[1] - p[1]
        m = ((p[0] + q[0]) / 2 + dy * bulge, (p[1] + q[1]) / 2 - dx * bulge)
        return [((1 - u) ** 2 * p[0] + 2 * u * (1 - u) * m[0] + u * u * q[0], (1 - u) ** 2 * p[1] + 2 * u * (1 - u) * m[1] + u * u * q[1])
                for u in (i / n for i in range(n + 1))]
    return curve((ax, ay + bob), (hx + px, hy + py), lerp(0.10 if b.kind == "zebra" else 0.14, 0.17, graze)), curve((bx, by + bob), (hx + qx, hy + qy), lerp(0.13, -0.10, graze))


NECK_N = 8


def _mane(c, st, b, crest, sway, ink, over):
    """The upright brush: its outline goes behind the neck, its hairs (over=True) grow out across the crest line."""
    n = len(crest) - 1
    top, root, hs = [], [], []
    M = 52
    rnd = rng(2120)
    for i in range(M + 1):
        u = i / M
        j = min(n - 1, int(u * n))
        f = u * n - j
        x, y = lerp(crest[j][0], crest[j + 1][0], f), lerp(crest[j][1], crest[j + 1][1], f)
        dx, dy = crest[j + 1][0] - crest[j][0], crest[j + 1][1] - crest[j][1]
        d = math.hypot(dx, dy) or 1
        nx, ny = dy / d, -dx / d                            # outward
        h = b.mane * (0.35 + 0.75 * math.sin(math.pi * min(1.0, 0.10 + 0.72 * u))) * rnd.uniform(0.86, 1.08)
        lean = 0.22 + 0.12 * math.sin(sway + u * 4)
        root.append((x - nx * 7, y - ny * 7))
        top.append((x + (nx + dx / d * lean) * h, y + (ny + dy / d * lean) * h))
        hs.append(u)
    path = _poly(root + top[::-1])
    if not over:
        _solid(c, st, path, b.pal, sum(p[0] for p in top) / len(top), sum(p[1] for p in top) / len(top), 80, 2121)
        for p, q, u in zip(root, top, hs):
            st.line(c, [p, (lerp(p[0], q[0], 0.9), lerp(p[1], q[1], 0.9))], 8, ink if ((u * NECK_N) % 1.0) < 0.56 else b.pal.light, 0.9)
        return
    m = len(hs) - 1
    for i in range(3 * m + 1):                              # fine tapering hairs, coloured by the stripe they grow from
        a, f = min(m - 1, i // 3), (i / 3) - min(m - 1, i // 3)
        u = lerp(hs[a], hs[a + 1], f)
        p = [lerp(root[a][j], root[a + 1][j], f) for j in (0, 1)]
        q = [lerp(top[a][j], top[a + 1][j], f) for j in (0, 1)]
        g = rnd.uniform(0.88, 0.99)
        e = (lerp(p[0], q[0], g), lerp(p[1], q[1], g))
        r0 = rnd.uniform(-0.04, 0.08)
        p = (lerp(p[0], q[0], r0), lerp(p[1], q[1], r0))
        dark = ((u * NECK_N) % 1.0) < 0.56
        dx, dy = e[0] - p[0], e[1] - p[1]
        d = math.hypot(dx, dy) or 1
        hw = 2.6 if b.foal else 3.0
        hair = _poly([(p[0] - dy / d * hw, p[1] + dx / d * hw), e, (p[0] + dy / d * hw, p[1] - dx / d * hw)])
        _fill(c, hair, ink if dark else b.pal.light, 0.95)
        if not dark:                                        # pale hairs have dark tips too
            t0 = (lerp(p[0], e[0], 0.66), lerp(p[1], e[1], 0.66))
            _fill(c, _poly([(t0[0] - dy / d * hw * 0.6, t0[1] + dx / d * hw * 0.6), e, (t0[0] + dy / d * hw * 0.6, t0[1] - dx / d * hw * 0.6)]), ink, 0.8)


def _horse_mane(c, st, crest, sway):
    """A hanging mane: one sheet of hair with a ragged edge, falling over the near side of the neck."""
    n = len(crest) - 1
    M = 34
    top, tips = [], []
    for i in range(M + 1):
        u = 0.04 + 0.96 * i / M
        j = min(n - 1, int(u * n))
        f = u * n - j
        x, y = lerp(crest[j][0], crest[j + 1][0], f), lerp(crest[j][1], crest[j + 1][1], f)
        dx, dy = crest[j + 1][0] - crest[j][0], crest[j + 1][1] - crest[j][1]
        d = math.hypot(dx, dy) or 1
        nx, ny = -dy / d, dx / d                            # inward, over the neck
        L = (46 + 26 * math.sin(math.pi * min(1, 0.15 + 0.75 * u))) * (1.0 if i % 3 else 0.80) + 5 * math.sin(i * 1.9)
        top.append((x - nx * 6, y - ny * 6))
        tips.append((x + nx * L * 0.55 + 5 * math.sin(sway + i * 0.35), y + ny * L * 0.55 + L * 0.62))
    _solid(c, st, _poly(top + tips[::-1]), HAIR, *crest[n // 2], 110, 2130)
    for i in range(1, M):
        (x0, y0), (x1, y1) = top[i], tips[i]
        st.line(c, _smooth([(x0, y0), (lerp(x0, x1, 0.55) + 5, lerp(y0, y1, 0.45)), (lerp(x0, x1, 0.94), lerp(y0, y1, 0.94))], n=4), 1.8, HAIR.light if i % 2 else HAIR.line, 0.45)


def _tail(c, st, b, phase, swish, flick, bob, ink):
    L, w = b.tail
    x, y = b.trunk((-240, -446))
    N = 14
    pts = [(x + 8, y + 4 + bob)]
    for i in range(1, N + 1):
        u = i / N
        sway = (0.10 + 0.62 * swish) * math.sin(phase - 1.5 * u) * (0.25 + 1.0 * u)
        ang = math.pi / 2 + 1.0 * (1 - u) ** 2.4 - 0.06 + sway + 1.15 * flick * (0.35 + 0.75 * u)
        px, py = pts[-1]
        pts.append((px + math.cos(ang) * L / N, py + math.sin(ang) * L / N))
    if b.kind == "horse":
        _solid(c, st, _poly(_band(_smooth(pts, n=4), lambda t: w * (0.03 + 0.97 * math.sin(math.pi * min(1, 0.12 + 0.88 * t)) ** 0.9))),
               HAIR, *pts[7], 90, 2140)
        for k in (-0.55, -0.15, 0.25, 0.6):
            st.line(c, [(px + k * w * 0.8, py) for px, py in pts[1:-1]], 2, HAIR.light, 0.35)
        return
    tuft = 8
    hair = Palette(mix(ink, (0, 0, 0, 1), 0.12))
    stalk = _poly(_band(_smooth(pts[:tuft + 1], n=4), lambda t: lerp(w * 0.62, w * 0.36, t)))
    _solid(c, st, stalk, b.pal, *pts[4], 40, 2142)
    c.save()
    stalk(c)
    c.clip()
    for (x0, y0), (x1, y1) in zip(pts[:tuft], pts[1:]):
        mx, my, d = (x0 + x1) / 2, (y0 + y1) / 2, math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / d, (x1 - x0) / d
        st.line(c, [(mx - nx * w, my - ny * w), (mx + nx * w, my + ny * w)], L / N * 0.46, ink, 0.95)
    c.restore()
    _solid(c, st, _poly(_band(_smooth(pts[tuft - 2:]), lambda t: w * (0.34 + 0.72 * math.sin(math.pi * t ** 0.85)) * (1 - 0.5 * t ** 3))), hair, *pts[11], 46, 2141)
    for k in (-0.45, -0.15, 0.15, 0.45):
        st.line(c, _smooth([(px + k * w * 0.9 * math.sin(math.pi * (i + 1) / (N - tuft + 2)), py) for i, (px, py) in enumerate(pts[tuft - 1:-1])]), 1.8, hair.light, 0.35)


# ---------------------------------------------------------------- stripes (made once per build, in standing coords)
def _guide(u):
    i = min(len(GUIDES) - 2, max(0, int(u)))
    f = u - i
    return [(lerp(p[0], q[0], f), lerp(p[1], q[1], f)) for p, q in zip(GUIDES[i], GUIDES[i + 1])]


def _body_stripes(b):
    """Closed bands, spine to belly. Each is as wide as the room between its neighbours allows."""
    out = []
    r = rng(2150)
    STEP = 0.56
    u, i = 0.14, 0
    while u < 8.9:
        g = [b.trunk(p) for p in _smooth(_guide(u), n=8)]
        near = [b.trunk(p) for p in _smooth(_guide(u - STEP / 2), n=8)]
        far = [b.trunk(p) for p in _smooth(_guide(u + STEP / 2), n=8)]
        room = [math.dist(p, q) for p, q in zip(near, far)]
        ph = r.uniform(0, TAU)

        def width(t, room=room, ph=ph):
            j = min(len(room) - 1, int(t * len(room)))
            return room[j] * 0.29 * lerp(1.0, 0.45, ease((t - 0.6) / 0.4)) * (0.94 + 0.10 * math.sin(7 * t + ph)) * min(1.0, (1.02 - t) * 12)
        if 0.6 < u < 1.3:                                    # over the shoulder it stops where the leg's arches begin
            g, room[:] = g[:int(len(g) * 0.90)], room[:int(len(g) * 0.90)]
        if u > 5.4:                                          # rump stripes start past the edge, so none lets go of it when the leg swings
            (x0, y0), (x1, y1) = g[0], g[2]
            d = math.hypot(x1 - x0, y1 - y0)
            g.insert(0, (x0 - (x1 - x0) / d * 34, y0 - (y1 - y0) / d * 34))
        out.append(_band(g, width))
        if i in (4, 6, 8, 9):                                # a short wedge from the spine: stripes fork
            g2 = [b.trunk(p) for p in _smooth(_guide(u + STEP / 2), n=8)]
            m = int(len(g2) * 0.36)
            out.append(_band(g2[:m], lambda t, room=room: room[0] * 0.10 * (1 - t) ** 0.7))
        u += STEP
        i += 1
    return out


def _leg_stripes(b, hind):
    """Rings across the leg: pointed arches on the shoulder, slanting over the thigh, level below."""
    out = []
    r = rng(2160 + hind)
    if hind:
        ax, n = [(-168, -292) if b.foal else (-180, -256), (-194, -232), (-216, -204), (-220, -170), (-212, -130), (-209, -90), (-208, -56)], 12
    else:
        ax, n = [(156, -352), (144, -306), (132, -256), (130, -205), (129, -165), (128, -120), (127, -85), (127, -56)], 14
    line = _smooth([b.leg(p, hind) for p in ax], n=10)
    for i in range(n):
        t = (i + 0.15) / n
        x, y = line[int(t * (len(line) - 1))]
        w = lerp(8.0, 4.4, t) * r.uniform(0.85, 1.12) * (0.85 if b.foal else 1.0)
        if hind:
            arch, slope, R = 0.0, lerp(0.58, 0.0, ease(t / 0.42)) * 0.75, 58 if t < 0.3 else 46
        else:
            arch, slope, R = lerp(46, 4, ease(t / 0.36)) * b.kx, 0.0, lerp(40, 70, t / 0.22) * b.kx if t < 0.22 else 50
        top = not hind and t < 0.28
        pts = [(x + v * R, y + arch * abs(v) ** 1.5 + slope * v * R + 1.5 * math.sin(3 * v + i)) for v in (j / 5 - 1 for j in range(11))]
        if hind and t < 0.3:                                 # the thigh rings fade out before the flank
            out.append((y, _band(pts, lambda q, w=w: w * min(1.0, 1.35 * (1.04 - q)))))
            continue
        out.append((top, _band(pts, (lambda q, w=w: w * (0.12 + 0.80 * math.sin(math.pi * q))) if top else (lambda q, w=w: w * (0.60 + 0.40 * abs(2 * q - 1))))))
    return out


_ART = {}


def _art(b):
    if id(b) not in _ART:
        legs = {h: dict(J=[b.leg(p, h) for p in (HIND_J if h else FORE_J)], out=_smooth([b.leg(p, h) for p in (HIND if h else FORE)], closed=True, n=6),
                        hoof=[b.leg(p, h) for p in (H_HOOF if h else F_HOOF)], rings=_leg_stripes(b, h) if b.kind == "zebra" else []) for h in (True, False)}
        _ART[id(b)] = dict(legs=legs, trunk=_smooth([b.trunk(p) for p in TRUNK], closed=True, n=6), body=_body_stripes(b) if b.kind == "zebra" else [])
    return _ART[id(b)]


# ---------------------------------------------------------------- cloth coats for the horse
CLOTH = {"black": Palette("#212127", "#4a4a55", "#121217"), "white": Palette("#faf9f6", "#ffffff", "#d5d1c7", "#5a5448"),
         "striped": Palette("#f1eee6", "#ffffff", "#c8c2b4", "#4a443a")}


def _cloth(c, st, b, kind, crest, throat, bob, sway):
    pal = CLOTH[kind]
    dark = hexc("#2a2628")
    n = len(crest)
    i1 = int(n * 0.86)
    hem = -232
    top = [b.trunk(p) for p in ((112, -508), (60, -497), (0, -486), (-70, -490), (-140, -501), (-195, -490), (-238, -455), (-268, -392))]
    xs = [-274, -274, -250, -190, -120, -50, 20, 90, 150, 205]
    ys = [-330, hem - 14, hem, hem + 2, hem - 1, hem + 2, hem, hem + 2, hem - 8, hem - 40]
    low = [(b.tx(x) + 4 * math.sin(sway + x * 0.02), y + bob) for x, y in zip(xs, ys)]
    tr = [(x + 4, y) for x, y in throat[:i1]]
    cr = [(x - 2, y - 5) for x, y in crest[1:i1]]
    edge = (lerp(tr[-1][0], cr[-1][0], 0.5) - 5, lerp(tr[-1][1], cr[-1][1], 0.5) + 4)
    out = _smooth([(x, y + bob) for x, y in top[1:]] + low + tr[2::4], n=5) + [tr[-1], edge] + _smooth(cr[::-4] + [(top[0][0] - 12, top[0][1] + 2 + bob), (top[1][0], top[1][1] + bob)], n=5)
    path = _poly(out)
    _solid(c, st, path, pal, 0, -370 + bob, 240, 2170)
    c.save()
    path(c)
    c.clip()
    if kind == "striped":
        r = rng(8)
        x = -300
        while x < 160:                                      # printed stripes, a little uneven
            w = r.uniform(9, 14)
            _fill(c, _poly(_band(_smooth([(x - 26, -520 + bob), (x + r.uniform(-9, 9), -420 + bob), (x + 14 + r.uniform(-8, 8), -320 + bob), (x + 12, -200 + bob)]),
                                 lambda t, w=w: w)), dark)
            x += 2 * w + r.uniform(13, 18)
        for k in range(8):
            j = int((0.08 + 0.11 * k) * (n - 1))
            p, q = crest[j], throat[max(0, j - 1)]
            _fill(c, _poly(_band(_smooth([(p[0], p[1] - 8), (lerp(p[0], q[0], 0.5) + 10, lerp(p[1], q[1], 0.5)), (q[0] + 6, q[1])]), lambda t: 9.5)), dark)
    for x0, x1 in ((118, 168), (-150, -130), (-30, -12), (60, 66)):      # soft folds
        st.line(c, _smooth([(x0, -480 + bob), ((x0 + x1) / 2 + 8, -380 + bob), (x1, -236 + bob)]), 5, pal.dark, 0.30)
    g = cairo.LinearGradient(0, -340 + bob, 0, hem + bob)
    g.add_color_stop_rgba(0, 0.1, 0.06, 0.1, 0)
    g.add_color_stop_rgba(1, 0.1, 0.06, 0.1, 0.22)
    c.set_source(g)
    c.paint()
    c.restore()
    st.line(c, _smooth([(x, y - 9) for x, y in low[2:]], n=5), 2.2, pal.light if kind == "black" else pal.dark, 0.8)    # hem seam


# ---------------------------------------------------------------- the whole animal
def _draw(c, st, b, x, y, s, walk=None, settle=0.0, trot=False, graze=0.0, nod=0.0, ear=0.0, ear2=None, tail=0.0, swish=0.0, flick=0.0, stamp=0.0,
          blink=False, happy=0.6, look=(0.0, 0.0), breathe=0.0, shadow=True, alpha=1.0, coat=None, sway=0.0, lean=0.0):
    pal, ink = b.pal, b.ink
    zebra = b.kind == "zebra"
    seed = (2100 if zebra else 2300) + b.foal * 50
    art = _art(b)
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    feet = _feet(b, walk, settle, trot, stamp)
    moving = 0.0 if walk is None else 1 - settle
    k = 0.0 if walk is None else walk / (b.stride * (1.25 if trot else 1.0))
    bob = lean + moving * (-13 if trot else 5) * (0.5 - 0.5 * math.cos(2 * TAU * k + (0.9 if trot else 0.3)))
    nod = nod + 0.20 * moving * math.sin(2 * TAU * k + 0.8)
    if shadow:
        st.shadow(c, b.tx(0), 5, (b.xs[1] - b.xs[0]) * 0.62, 20, 0.24)
    hx, hy, ha = head_pose(b, graze, nod)
    hy += bob * 0.8
    crest, throat = _neck(b, hx, hy, ha, bob, ease(graze))

    legs = {}
    for key in ("fh", "ff", "nh", "nf"):
        a = art["legs"][key[1] == "h"]
        sk = Skin(a["J"], _pose_limb(a["J"], key[1] == "h", feet[key], bob), bob)
        legs[key] = (sk, [sk(p) for p in a["out"]], [sk.bone(3, p) for p in a["hoof"]], a["rings"])

    def hoof_of(key):
        sk, out, hoof, _ = legs[key]
        c.save()                                            # the leg darkens towards the hoof
        _poly(out)(c)
        c.clip()
        if zebra:
            g = cairo.LinearGradient(lerp(sk.P[2][0], sk.P[3][0], 0.82), lerp(sk.P[2][1], sk.P[3][1], 0.82), *sk.P[4])
            g.add_color_stop_rgba(0, *ink[:3], 0)
            g.add_color_stop_rgba(0.75, *ink[:3], 0.8)
        else:                                               # a bay horse's black points
            (kx, ky), (fx, fy) = sk.P[2], sk.P[3]
            d = math.dist(sk.P[2], sk.P[3])
            ux, uy = (fx - kx) / d, (fy - ky) / d
            g = cairo.RadialGradient(kx, ky, 16, kx, ky, 92)
            g.add_color_stop_rgba(0, *ink[:3], 0.92)
            g.add_color_stop_rgba(1, *ink[:3], 0)
            c.set_source(g)
            c.paint()
            g = cairo.LinearGradient(kx - ux * 4, ky - uy * 4, kx + ux * 34, ky + uy * 34)
            g.add_color_stop_rgba(0, *ink[:3], 0)
            g.add_color_stop_rgba(1, *ink[:3], 0.92)
        c.set_source(g)
        c.paint()
        c.restore()
        _solid(c, st, _poly(hoof), HOOF if zebra else HOOF_H, *hoof[0], 20, seed + 7)

    def dim(p):
        return Palette(*(mix(q, hexc("#4a3424"), 0.24) for q in (p.base, p.light, p.dark, p.line)))
    for key in ("fh", "ff"):                                # far legs, a tone darker
        sk, out, hoof, rings = legs[key]
        path = _poly(out)
        _solid(c, st, path, dim(pal), *sk.P[1], 110, seed + 3)
        c.save()
        path(c)
        c.clip()
        for _, q in rings:
            _fill(c, _poly(sk.whole(q, _) if _ not in (True, False) else [sk(p) for p in q]), mix(ink, hexc("#4a3424"), 0.2), 0.88)
        ys = b.trunk((0, -203))[1]
        g = cairo.LinearGradient(0, ys - 40, 0, ys + 70)     # shade under the body
        g.add_color_stop_rgba(0, 0.12, 0.07, 0.04, 0.50)
        g.add_color_stop_rgba(1, 0.12, 0.07, 0.04, 0)
        c.set_source(g)
        c.paint()
        c.restore()
        hoof_of(key)
    over = flick < -0.12                                    # flung forward over the flank: in front of the body
    if not over:
        _tail(c, st, b, tail, swish, flick, bob, ink)

    def ear_at(px, py, e, p, far):
        c.save()
        c.translate(hx, hy)
        c.rotate(ha)
        c.scale(b.hl, b.hl)
        c.translate(px, py)
        _ear(c, st, b, p, ink, -0.18 + 0.5 * e - ha * 0.35 + (0.25 if far else 0.0) - 0.45 * max(0.0, -e), far)
        c.restore()
    ear_at(-16, -48, ear if ear2 is None else ear2, dim(pal), True)
    if zebra:
        _mane(c, st, b, crest, sway, ink, False)

    # one silhouette: trunk, neck, head and the two near legs
    cyb = b.trunk((0, -330))[1]
    trunk = [(px, py + bob + (3 * breathe * clamp((py - cyb) / 60) if b.tx(-150) < px < b.tx(130) else 0)) for px, py in art["trunk"]]
    neck = crest + throat[::-1] + [(px, py + bob) for px, py in (b.trunk((130, -380)), b.trunk((60, -440)))]
    head = []
    for p in _smooth(HEAD_F if b.foal else HEAD, closed=True):
        q = rot_pt(p[0] * b.hl, p[1] * b.hl, ha)
        head.append((hx + q[0], hy + q[1]))
    parts = [_poly(trunk), _poly(neck), _poly(head), _poly(legs["nh"][1]), _poly(legs["nf"][1])]
    for p in parts:
        _fill(c, p, pal.base)
    st.silhouette(c, parts, pal, 20, -300, 230 if b.foal else 300, seed=seed)

    # everything painted on the coat, kept inside that silhouette
    c.save()
    c.push_group()
    yb, yt = b.trunk((0, -203))[1] + bob, b.trunk((0, -502))[1] + bob
    for (cx_, cy_), rr in ((legs["nh"][0].bone(0, b.leg((-176, -350), True)), 120), (legs["nf"][0].bone(0, b.leg((150, -350), False)), 100)):
        _glow(c, cx_, cy_, rr * (0.7 if b.foal else 1), (1, 0.96, 0.86), 0.16)     # light on thigh and shoulder
    if zebra:
        sh, sf = legs["nh"][0], legs["nf"][0]
        lx, rx = b.tx(-120), b.tx(84)
        for q in art["body"]:                               # the rump moves with the thigh, the shoulder with the arm
            pts = []
            for p in q:
                w, w2 = ease((lx - p[0]) / 50), ease((p[0] - rx) / 40)
                a, h, f_ = (p[0], p[1] + bob), sh.bone(0, p), sf(p)
                pts.append(tuple(lerp(lerp(a[j], h[j], w), f_[j], w2) for j in (0, 1)))
            _fill(c, _poly(pts), ink, 0.95)
        n = len(crest) - 1
        W = math.dist(crest[0], crest[-1]) / NECK_N * 0.29
        for i in range(NECK_N):                             # neck stripes, carried on by the mane
            u = (i + 0.28) / NECK_N
            p, q = crest[int(round(u * n))], throat[int(round(clamp(u * 0.96 + 0.02) * n))]
            m = (lerp(p[0], q[0], 0.5) + 9 * math.cos(ha), lerp(p[1], q[1], 0.5) + 9 * math.sin(ha))
            _fill(c, _poly(_band(_smooth([(p[0], p[1] - 2), m, q], n=10),
                                 lambda t, i=i: W * (1.0 - 0.55 * ease((t - 0.35) / 0.65)) * (0.95 + 0.08 * math.sin(9 * t + i)))), ink, 0.95)
        for key in ("nh", "nf"):
            sk, out, hoof, rings = legs[key]
            for top, q in rings:                            # the shoulder arches run out over the body, the rest stay on the leg
                c.save()
                if not top:
                    c.set_fill_rule(cairo.FILL_RULE_WINDING)
                    _poly(out)(c)
                    c.clip()
                _fill(c, _poly(sk.whole(q, top) if top not in (True, False) else [sk(p) for p in q]), ink, 0.95)
                c.restore()
    else:
        g = cairo.LinearGradient(0, -500, 0, -200)           # a shine along the bay back
        g.add_color_stop_rgba(0, 1, 0.82, 0.6, 0.20)
        g.add_color_stop_rgba(0.4, 1, 0.82, 0.6, 0.0)
        c.set_source(g)
        c.paint()
    _fill(c, _poly(head), shade(pal.base, 0.05))             # the head covers the neck stripes
    c.save()
    c.translate(hx, hy)
    c.rotate(ha)
    c.scale(b.hl, b.hl)
    _head_marks(c, st, b, pal, ink, happy)
    c.restore()
    c.save()                                                # a round belly in shade
    c.translate(b.tx(0), yb + 14)
    c.scale(1, 0.46)
    _glow(c, 0, 0, 250 * b.kx, (0.26, 0.15, 0.08), 0.62)
    c.restore()
    r = rng(seed + 11)
    for _ in range(150):                                    # short hair, lying back and down
        px, py = r.uniform(b.xs[0], b.xs[1] + 60), r.uniform(yt - 60, yb)
        ln = r.uniform(7, 13)
        st.line(c, [(px, py), (px - ln, py + ln * 0.6)], 1.4, pal.line, 0.13)
    marks = c.pop_group()
    c.push_group()
    for p in parts:
        _fill(c, p, (1, 1, 1))
    mask = c.pop_group()
    c.set_source(marks)
    c.mask(mask)
    c.restore()
    for key, rest in (("nh", [(-92, -290), (-86, -262), (-104, -240)]), ("nf", [(80, -300), (84, -268), (98, -240)])):
        sk = legs[key][0]                                   # flank fold and elbow: short soft lines that seat the legs in the body
        st.line(c, _smooth([sk(b.leg(p, key == "nh")) for p in rest]), 2.6, pal.line, 0.55)
        hoof_of(key)
    if zebra:
        _mane(c, st, b, crest, sway, ink, True)
        if b.foal:                                          # the fuzz runs on down his back
            for i in range(90):
                px, py = b.spine(i / 89)
                st.line(c, [(px + 3, py + 3 + bob), (px - 3, py - 6 - 2.5 * (i % 3) + bob)], 2.6, ink if i % 9 < 6 else pal.dark, 0.85)
    else:
        _horse_mane(c, st, crest, sway)
    if coat:
        _cloth(c, st, b, coat, crest, throat, bob, sway)
    c.save()                                                # face on top
    c.translate(hx, hy)
    c.rotate(ha)
    c.scale(b.hl, b.hl)
    if st.faces:
        st.blush(c, *((54, 12, 12) if b.foal else (64, 12, 13)), 0.30)
    _draw_eye(c, st, b, blink, look)
    c.restore()
    ear_at(-28, -44, ear, pal, False)
    if b.kind == "horse":                                   # forelock
        c.save()
        c.translate(hx, hy)
        c.rotate(ha)
        c.scale(b.hl, b.hl)
        _solid(c, st, _poly(_smooth([(-30, -50), (-6, -62), (26, -50), (40, -36), (10, -42), (-12, -42)], closed=True)), HAIR, 0, -50, 30, 2190)
        c.restore()
    if over:
        _tail(c, st, b, tail, swish, flick, bob, ink)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def draw(c, st, x, y, s=1.0, **kw):
    _draw(c, st, FOAL_B, x, y, s, **kw)


def draw_mother(c, st, x, y, s=1.0, **kw):
    """A grown plains zebra mare (unnamed). Use MOTHER_K * the foal's s for the true scale."""
    _draw(c, st, ADULT, x, y, s, **kw)


def draw_horse(c, st, x, y, s=1.0, coat=None, **kw):
    """A plain bay horse (unnamed); coat = None | "black" | "white" | "striped"."""
    _draw(c, st, HORSE_B, x, y, s, coat=coat, **kw)
