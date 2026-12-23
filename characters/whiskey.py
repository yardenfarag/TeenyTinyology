"""WHISKEY — the lioness (African lion, Panthera leo, female, Ol Pejeta Conservancy, Kenya). Sleek golden-tawny coat, paler cream
underparts, amber eyes. Patient, sleek, a quiet planner: she waits behind a tree until the moment is right.

Must-haves (from zoo / university fact sheets and photos of East African lionesses):
  1. Short, sleek, plain tawny coat (no spots on a grown lioness, NO mane); cream-white on the chin, throat, belly and the inside
     of the legs.
  2. Backs of the ears black (with a tawny base); ears short and ROUND, set on the top corners of a broad, round head.
  3. A long tail (about 0.8 of her shoulder height) ending in a black tuft.
  4. Face: black rim round the mouth, a dark spot where the whisker rows start, rows of small whisker dots on a pale
     muzzle, a broad pink-brown nose with a dark edge; amber eyes with ROUND pupils, a dark rim, a pale patch under each eye.
  5. Body: long and low, deep chest, heavy forelegs, big round paws (claws pulled in: never drawn), a loose belly flap
     in front of the hind legs that swings when she walks.
  6. Legs: she walks on her toes. Front: the elbow sits at the bottom of the chest, the wrist folds the paw BACK when it
     lifts. Hind: the stifle at the flank points forward, the HOCK points BACK.
  7. Walk: hind foot, then the front foot on the SAME side, then the other pair; head carried low and level.
  8. Stalk: belly near the ground, shoulder blades standing up above the back, head low and forward, eyes locked.
Different from Barley (the wolf): round head, short broad muzzle, round ears, thick forelegs, plain sleek coat, tuft tail.

draw(c, st, x, y, s, ...) — side view facing right; (x, y) = the ground under her middle. Flip the context to face left.
pose: walk (distance covered in LOCAL units: feed world_distance / s and the feet stay planted) or None, settle (0 walking ..
      1 standing), crouch (0 standing .. 1 belly near the ground: the ambush crouch; with walk = the stalk), run (gallop phase
      0..1 or None; 0 = fully stretched out, 0.5 = gathered), sit (0..1), lie (0..1: lying down, head up, forelegs forward),
      neck (added to the pose's own: -1 head high .. 1 low), turn (0 profile .. 1 face to the camera), nod (radians, + = nose
      down), mouth (0..1), yawn (0..1: mouth wide, eyes shut, ears back), blink (0..1), look (x, y), ear / ear2 (-1 flat back ..
      1 forward; near / far), tail (phase of the slow sway), swish (0..1), flick (0..1 the tip twitches), breathe (-1..1),
      coat (a key of COATS: "whiskey" "sand" "honey" "dusk"), seed (0 = Whiskey; another number = another lioness of the pride,
      with a nick in one ear), size (1.0: give the others 0.95-1.05),
      detail (0.2 .. 1), shadow, alpha
draw_head(c, st, x, y, s, turn, nod, mouth, yawn, blink, look, ear, ear2, coat, seed, neck=True) — close-up, (x, y) = the middle of the skull.
The head is drawn from outlines in three views (HEAD_UP / HEAD_LO / FEAT: profile, three-quarter, front) that morph with turn;
head, neck and trunk are ONE silhouette (one outline, one fill). The jaw hinges below the eye for the yawn.
head_world(x, y, s, p=NOSE, turn, **pose) — a head point (EYE, NOSE, MOUTH = the chin, CROWN, or (x, y) head units) in world coordinates; foot_world(x, y, s, key, **pose).
WITHERS = shoulder height (local units); NOSE_X = how far the nose is in front of the middle; ZIGGY_K = her s beside Ziggy at s = 1.
"""
import math

import cairo
import numpy as np

from characters.pancake import _glow, _ink, _lock, _masked, _union
from characters.ziggy import Skin, _band, _fill, _poly, _smooth
from engine.core import TAU, Palette, clamp, ease, hexc, lerp, mix, rng, rot_pt

NAME = "Whiskey"
SPECIES = "lioness"


class Coat:
    def __init__(self, base, light, dark, line, cream, back, nose, iris="#dc9a2c", k=1.0):
        self.pal = Palette(base, light, dark, line)
        self.far = Palette(*(mix(q, hexc("#3a2618"), 0.38) for q in (self.pal.base, self.pal.light, self.pal.dark, self.pal.line)))
        self.cream, self.back, self.nose, self.iris, self.k = hexc(cream), hexc(back), hexc(nose), hexc(iris), k
        self.ink = hexc("#22150f")                           # ear backs, tail tuft, lips


COATS = {
    "whiskey": Coat("#d69c57", "#f2d49c", "#a66a32", "#3d2412", "#f7e9cc", "#b67a3c", "#b87868"),
    "sand": Coat("#d2b486", "#f1e0bd", "#a1825a", "#3e2c1a", "#f8f0df", "#b0946c", "#c08a7a", "#d6a23a"),
    "honey": Coat("#c78746", "#e8b977", "#8f5726", "#38200e", "#f3dfbd", "#a26a34", "#b06c5c", "#e0a032"),
    "dusk": Coat("#c2a079", "#e3cba6", "#8d6d4d", "#372a1d", "#f1e5cf", "#a08462", "#a87668", "#cf9638"),
}
LIP = hexc("#25160f")
TONGUE = hexc("#f0a2a2")
MOUTH_IN = hexc("#dc8e92")
TOOTH = hexc("#fbf5e6")
SHADE = (0.24, 0.13, 0.06)

WITHERS = -452.0
ZIGGY_K = 1.11                       # her shoulder ~1.05 m vs Ziggy's ~0.85 m (and his mother's ~1.3 m at ziggy.MOTHER_K = 1.24)
STRIDE = 470.0                       # one full walking cycle (two steps)
DUTY = 0.62
DEBUG = False
HL = 1.50                            # head units -> local units

# ---------------------------------------------------------------- the standing animal (local units, ground at y = 0)
BACK = [(178, -452), (120, -444), (50, -429), (-30, -425), (-100, -432), (-165, -440), (-212, -432), (-247, -410), (-269, -372), (-279, -330), (-273, -290)]
UNDER = [(-255, -262), (-215, -266), (-180, -256), (-140, -238), (-95, -222), (-50, -223), (0, -230), (60, -226), (120, -214), (170, -205), (214, -214), (246, -240),
         (264, -280), (262, -330), (246, -376), (214, -424)]
POUCH = (-150, -20)                  # x range of the loose belly flap
FORE_J = [(168, -405), (128, -212), (148, -66), (160, -16), (228, 0)]
FORE = [(208, -400), (234, -340), (240, -290), (226, -245), (198, -212), (188, -180), (183, -140), (179, -100), (175, -72), (179, -48), (191, -36), (212, -30),
        (232, -22), (245, -10), (243, 0), (200, 2), (154, 2), (140, -4), (134, -18), (133, -40), (130, -62), (122, -100), (114, -140), (106, -180), (100, -214),
        (102, -250), (114, -300), (130, -360), (150, -410)]
HIND_J = [(-195, -395), (-150, -240), (-238, -122), (-222, -16), (-160, 0)]
HIND = [(-150, -425), (-112, -345), (-110, -282), (-122, -244), (-140, -214), (-168, -182), (-194, -152), (-204, -120), (-202, -82), (-200, -48), (-192, -33),
        (-172, -27), (-152, -17), (-141, -6), (-146, 2), (-190, 2), (-226, 2), (-238, -6), (-243, -24), (-250, -60), (-256, -98), (-265, -126), (-266, -160),
        (-271, -205), (-283, -252), (-287, -300), (-281, -352), (-256, -402), (-210, -438)]
TOES = {False: [(218, -14, 16, 14), (196, -14, 17, 15), (172, -12, 17, 13)], True: [(-158, -12, 14, 12), (-178, -13, 15, 13), (-200, -12, 15, 12)]}
TAIL_AT = (-244, -416)
TAIL_LEN = 372.0


def _xs(pts, k=0.9):
    """The traced body is drawn 10 % shorter than it was measured: a sleeker, cuter cat."""
    return [(x * k, y) for x, y in pts]


BACK, UNDER, FORE_J, FORE, HIND_J, HIND = (_xs(q) for q in (BACK, UNDER, FORE_J, FORE, HIND_J, HIND))
TOES = {h: [(x * 0.9, y, rx * 0.95, ry) for x, y, rx, ry in q] for h, q in TOES.items()}
TAIL_AT = (TAIL_AT[0] * 0.9, TAIL_AT[1])
POUCH = (POUCH[0] * 0.9, POUCH[1] * 0.9)
NECK_BASE = (204, -392)
STAND = {"nh": 0.0, "nf": 0.0, "fh": 34.0, "ff": -30.0}
PHASES = {"nh": 0.0, "nf": 0.25, "fh": 0.5, "ff": 0.75}
LAG = {"nh": 0.0, "fh": 0.07, "nf": 0.0, "ff": 0.07}     # gallop: the second foot of each pair lands a little later

NOSE_X = 0.0                         # set below, once the pose code exists


class Body:
    """Maps a point of the standing body to the posed one: the front half turns by +bend/2 and the rear by -bend/2 round the
    middle (bend > 0 arches the back, < 0 hollows it), then the whole turns by tilt round pivot and moves by (dx, dy)."""

    def __init__(self, bend=0.0, tilt=0.0, dx=0.0, dy=0.0, pivot=(0.0, -330.0)):
        self.bend, self.tilt, self.dx, self.dy, self.pivot = bend, tilt, dx, dy, pivot

    def __call__(self, p):
        x, y = p
        w = ease(clamp((x + 90) / 180))
        cx, cy = 0.0, -330.0
        qx, qy = rot_pt(x - cx, y - cy, self.bend * (w - 0.5))
        x, y = cx + qx, cy + qy
        px, py = self.pivot
        qx, qy = rot_pt(x - px, y - py, self.tilt)
        return px + qx + self.dx, py + qy + self.dy


class LegSkin(Skin):
    """ziggy.Skin, with the top of the leg carried by the posed body instead of a bob."""

    def __init__(self, J, P, body):
        super().__init__(J, P, 0.0)
        self.body = body

    def bone(self, i, p):
        if i < 0:
            return self.body(p)
        return super().bone(i, p)

    def __call__(self, p):
        q = super().__call__(p)
        J = self.J
        if p[1] > J[2][1] + 26 and p[0] > J[3][0] + 2:        # the toes go with the paw, not with the wrist above them
            w = ease((p[0] - J[3][0] - 2) / 22) * ease((p[1] - J[2][1] - 26) / 12)
            r = self.bone(3, p)
            return lerp(q[0], r[0], w), lerp(q[1], r[1], w)
        return q


def _sub(a, b):
    return a[0] - b[0], a[1] - b[1]


def _fore(J, P0, toe, pitch, arm=0.0):
    """Front leg: the upper arm swings from the shoulder blade, the wrist folds the paw back."""
    fx, fy = rot_pt(J[3][0] - J[4][0], J[3][1] - J[4][1], pitch)
    ball = (toe[0] + fx, toe[1] + fy)
    H = J[4][1] - J[0][1]
    rel = ball[0] - (P0[0] + J[3][0] - J[0][0])
    e = rot_pt(*_sub(J[1], J[0]), -math.atan2(rel, H) * 0.85 + arm)
    P1 = (P0[0] + e[0], P0[1] + e[1])
    L1, L2 = math.dist(J[1], J[2]), math.dist(J[2], J[3])
    V = _sub(ball, P1)
    d = max(math.hypot(*V), abs(L1 - L2) + 3)
    k = max(1.0, d / (L1 + L2 - 0.3))
    L1, L2 = L1 * k, L2 * k
    ang = math.atan2(V[1], V[0]) - math.acos(clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1))
    return [P0, P1, (P1[0] + math.cos(ang) * L1, P1[1] + math.sin(ang) * L1), ball, toe]


def _hind(J, P0, toe, pitch):
    """Hind leg: stifle and hock open and close together (thigh and foot stay parallel), the hock points back."""
    fx, fy = rot_pt(J[3][0] - J[4][0], J[3][1] - J[4][1], pitch)
    ball = (toe[0] + fx, toe[1] + fy)
    F, T, C = _sub(J[1], J[0]), _sub(J[2], J[1]), _sub(J[3], J[2])
    K = (F[0] + C[0], F[1] + C[1])
    k, t = math.hypot(*K), math.hypot(*T)
    V = _sub(ball, P0)
    D = clamp(math.hypot(*V), abs(k - t) + 4, k + t - 2)
    a0 = math.atan2(K[0] * T[1] - K[1] * T[0], K[0] * T[0] + K[1] * T[1])
    a = math.copysign(math.acos(clamp((D * D - k * k - t * t) / (2 * k * t), -1, 1)), a0)
    phi = a - a0
    rx, ry = rot_pt(*T, phi)
    th = math.atan2(V[1], V[0]) - math.atan2(K[1] + ry, K[0] + rx)
    s = rot_pt(*F, th)
    P1 = (P0[0] + s[0], P0[1] + s[1])
    h = rot_pt(*T, th + phi)
    P2 = (P1[0] + h[0], P1[1] + h[1])
    return [P0, P1, P2, ball, toe]


def _two(P0, L0, L1, target, fwd=True):
    """Two-bone chain from P0 to target: the middle joint bends forward (fwd) or back."""
    V = _sub(target, P0)
    d = clamp(math.hypot(*V), abs(L0 - L1) + 2, L0 + L1 - 0.5)
    a = math.acos(clamp((L0 * L0 + d * d - L1 * L1) / (2 * L0 * d), -1, 1))
    ang = math.atan2(V[1], V[0]) + (-a if fwd else a)
    return P0[0] + math.cos(ang) * L0, P0[1] + math.sin(ang) * L0


def _hind_rest(J, P0, back=38.0, spread=0.0):
    """Folded hind leg of a sitting or lying cat: the hock on the ground, the foot flat and pointing forward."""
    L0, L1, L2 = math.dist(J[0], J[1]), math.dist(J[1], J[2]), math.dist(J[2], J[3])
    hock = (P0[0] - back + spread, -22.0)
    knee = _two(P0, L0, L1, hock, True)
    ball = (hock[0] + L2 * 0.99, -15.0)
    return [P0, knee, hock, ball, (ball[0] + 62, 0.0)]


def _fore_sit(J, body, ahead=0.0):
    """Foreleg of a sitting cat: the elbow stays at the bottom of the chest, the forearm stands straight down."""
    P0, P1 = body(J[0]), body(J[1])
    L1, L2 = math.dist(J[1], J[2]), math.dist(J[2], J[3])
    ball = (P1[0] + 26 + ahead, -16.0)
    P2 = _two(P1, L1, L2, ball, True)
    return [P0, P1, P2, ball, (ball[0] + 68, 0.0)]


def _fore_rest(J, P0, ahead=0.0):
    """Foreleg of a lying cat: elbow on the ground behind the shoulder, the forearm and paw flat in front."""
    L0, L1, L2 = math.dist(J[0], J[1]), math.dist(J[1], J[2]), math.dist(J[2], J[3])
    ey = -(L1 * math.sin(0.03) + L2 * math.sin(0.25) + 16) - 2
    dy = ey - P0[1]
    ex = P0[0] - math.sqrt(max(0.0, L0 * L0 - dy * dy)) + ahead
    P1 = (ex, ey)
    P2 = (ex + L1 * math.cos(0.03), ey + L1 * math.sin(0.03))
    P3 = (P2[0] + L2 * math.cos(0.25), P2[1] + L2 * math.sin(0.25))
    return [P0, P1, P2, P3, (P3[0] + 70, 0.0)]


# ---------------------------------------------------------------- gaits
def _step(ph, hind, A, h, fold):
    """(dx, dy, pitch) of the toes over one walking cycle: set down, carried back, peeled off, folded, swung on."""
    ph %= 1.0
    if ph < DUTY:
        u = ph / DUTY
        return A * (1 - 2 * u), 0.0, 0.80 * ease(clamp((u - 0.70) / 0.30))
    u = (ph - DUTY) / (1 - DUTY)
    x = -A + 2 * A * lerp(0.5 - 0.5 * math.cos(math.pi * u), u, 0.16)
    if u < 0.34:
        pitch = lerp(0.80, fold, ease(u / 0.34))
    elif u < 0.86:
        pitch = lerp(fold, -0.15, ease((u - 0.34) / 0.52))
    else:
        pitch = lerp(-0.15, 0.0, (u - 0.86) / 0.14)
    return x, -h * max(0.0, math.sin(math.pi * u)) ** 1.15, pitch


# the gallop, joint by joint (angle of each bone from straight down, + = pointing forward): key phases of one stride,
# 0 = stretched out in the air, ~0.2 front feet land, ~0.5 gathered (hind feet reach under the belly), ~0.8 hind feet push off
GALLOP = {
    False: [(0.00, (0.66, 1.02, 1.00, 1.62)), (0.18, (0.34, 0.40, 0.42, 1.42)), (0.36, (-0.30, -0.28, -0.10, 1.30)), (0.46, (-0.32, -0.50, -1.75, -2.35)),
            (0.57, (-0.12, 0.42, -1.80, -2.70)), (0.69, (0.08, 0.85, -0.55, -1.10)), (0.80, (0.20, 0.95, 0.10, 0.90))],
    True: [(0.00, (-0.62, -1.28, -1.25, -0.80)), (0.22, (0.40, -1.25, 0.10, 1.05)), (0.46, (0.82, -0.30, 0.55, 1.50)), (0.62, (0.42, -0.62, 0.30, 1.45)),
           (0.82, (-0.22, -0.95, 0.62, 1.40))],
}


def _gangles(q, hind):
    K = GALLOP[hind]
    n = len(K)
    q %= 1.0
    i = max(j for j in range(n) if K[j][0] <= q)
    t0, t1 = K[i][0], (K[(i + 1) % n][0] if i + 1 < n else 1.0)
    u = (q - t0) / (t1 - t0)
    a0, a1, a2, a3 = K[(i - 1) % n][1], K[i][1], K[(i + 1) % n][1], K[(i + 2) % n][1]
    u2, u3 = u * u, u * u * u
    return [0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u2 + (3 * b - a - 3 * c + d) * u3) for a, b, c, d in zip(a0, a1, a2, a3)]


def _fk(J, P0, angs):
    out = [P0]
    for i, a in enumerate(angs):
        L = math.dist(J[i], J[i + 1])
        x, y = out[-1]
        out.append((x + L * math.sin(a), y + L * math.cos(a)))
    return out


def _tri(k, a, b, c):
    """a at k = -1, b at 0, c at 1."""
    return a * k * (k - 1) / 2 + b * (1 - k * k) + c * k * (k + 1) / 2


TRUNK_PTS = None


def _trunk_pts():
    global TRUNK_PTS
    if TRUNK_PTS is None:
        TRUNK_PTS = _smooth(BACK + UNDER, closed=True, n=6)
    return TRUNK_PTS


class Pose:
    """Everything the drawing needs to know about the pose."""

    def __init__(self, walk=None, settle=0.0, crouch=0.0, run=None, sit=0.0, lie=0.0, neck=0.0, nod=0.0, size=1.0, bulk=1.0):
        cr, si, li = clamp(crouch), clamp(sit), clamp(lie)
        rest = max(si, li)
        mv = 0.0 if walk is None else 1 - settle
        # ---- the body
        bend = tilt = dy = 0.0
        pivot = (0.0, -330.0)
        bob = dxn = 0.0
        stride = STRIDE * (1 - 0.32 * cr)
        if walk is not None:
            w = 2 * TAU * walk / stride
            bob = mv * (5 + 5 * math.cos(w - 0.3)) * (1 - 0.6 * cr)
            dxn = mv * 6 * math.sin(w - 0.6)
        dy = 160 * cr * (1 - rest) + bob
        if run is not None:
            bend += -0.22 * math.cos(TAU * run)
            tilt += 0.05 * math.sin(TAU * run)
        if rest > 0:
            if si >= li:
                pivot, tilt_r = (-225.0, -300.0), -0.64
            else:
                pivot, tilt_r = (0.0, -300.0), -0.035
            tb = Body(bend, tilt_r, 0, 0, pivot)
            low = max(tb(p)[1] for p in _trunk_pts()[::3])
            tilt = lerp(tilt, tilt_r, ease(rest))
            dy = lerp(dy, -low - (3 if si >= li else 4), ease(rest))
        self.body = Body(bend, tilt, 0.0, dy, pivot)
        self.cr, self.si, self.li, self.rest, self.run, self.walk, self.mv = cr, si, li, rest, run, walk, mv
        self.size, self.bulk = size, bulk
        # ---- the legs
        self.legs = {}
        for key, sx in STAND.items():
            hind = key[1] == "h"
            J = HIND_J if hind else FORE_J
            f = (sx, 0.0, 0.0)
            if walk is not None:
                f = _step(walk / stride - PHASES[key], hind, stride * DUTY / 2, (44 if hind else 54) * (1 - 0.45 * cr), 1.15 if hind else 1.75)
                if settle > 0:
                    u = ease(clamp(settle * 1.9 - 0.3 * list(STAND).index(key)))
                    f = (lerp(f[0], sx, u), lerp(f[1], 0, u) - 14 * math.sin(math.pi * u) * min(1, abs(f[0] - sx) / 30), f[2] * (1 - u))
            if cr > 0 and not hind:
                f = (f[0] + 22 * cr, f[1], f[2])
            P0 = self.body(J[0])
            if not hind:
                P0 = (P0[0], P0[1] - 72 * cr * (1 - rest))       # the shoulder blades stand up in the crouch
            toe = (J[4][0] + f[0], J[4][1] + f[1])
            if run is not None:
                P = _fk(J, P0, _gangles(run - LAG[key], hind))
            elif hind:
                P = _hind(J, P0, toe, f[2])
            else:
                P = _fore(J, P0, toe, f[2], 0.62 * cr * (1 - rest))
            if rest > 0:
                far = key[0] == "f"
                if hind:
                    R = _hind_rest(J, self.body(J[0]), 30 if si >= li else 46, (26 if far else 0))
                elif si >= li:
                    R = _fore_sit(J, self.body, 30 if far else 0)
                else:
                    R = _fore_rest(J, self.body(J[0]), 36 if far else 0)
                k = ease(rest)
                P = [(lerp(a[0], b[0], k), lerp(a[1], b[1], k)) for a, b in zip(P, R)]
            self.legs[key] = P
        if run is not None:                                 # the lowest paw touches the ground, except in the two flights
            low = max(q[1] for P in self.legs.values() for q in P[3:])
            fly = 34 * max(0.0, math.cos(TAU * run)) ** 3 + 22 * max(0.0, -math.cos(TAU * run)) ** 6
            d = -low - fly
            self.body.dy += d
            self.legs = {k: [(q[0], q[1] + d) for q in P] for k, P in self.legs.items()}
        # ---- neck and head
        nk = clamp(neck + cr + 0.3 * mv * (1 - cr) - 0.85 * si - 0.7 * li + (0.2 if run is not None else 0.0), -1.2, 1.2)
        th = _tri(clamp(nk, -1, 1), -1.00, 0.26, 0.42)
        R = _tri(clamp(nk, -1, 1), 170, 224, 242)
        ha = _tri(clamp(nk, -1, 1), -0.02, 0.18, 0.04) + nod
        bx, by = self.body(NECK_BASE)
        tl = self.body.tilt * 0.7 + self.body.bend * 0.5
        if walk is not None:
            w = 2 * TAU * walk / stride
            by += mv * 5 * math.cos(w - 1.6) * (1 - cr)
            ha += mv * 0.035 * math.sin(w - 1.2)
        if run is not None:
            by += 14 * math.cos(2 * TAU * run - 0.6)
        self.head = (bx + R * math.cos(th + tl) + dxn, by + R * math.sin(th + tl), ha)
        self.nk = nk


# ---------------------------------------------------------------- the head: drawn outlines in three views that morph
# Head units: x forward, y down, (0, 0) = the middle of the skull; HL turns them into body units. Every entry has three
# keys: turn 0 (profile), 0.5 (three-quarter: both eyes on the front of the face, the muzzle a broad block pointing at us)
# and 1 (face to the camera, its middle line at x = 28). Lists keep the same points in the same order so they morph.
HEAD_UP = (                                                  # skull + upper jaw
    [(-70, -22), (-64, -44), (-50, -58), (-30, -65), (-10, -65), (14, -61), (38, -55.5), (62, -50), (86, -44), (106, -39), (118, -35), (124, -26),
     (125, -16), (124, -6), (126, 6), (120, 16), (100, 20), (76, 22), (52, 22), (30, 22), (10, 26), (-14, 30), (-40, 28), (-58, 16), (-68, -2)],
    [(-62, -20), (-58, -46), (-40, -64), (-12, -72), (18, -72), (46, -66), (68, -56), (80, -44), (90, -32), (100, -23), (108, -15), (110, -5),
     (108, 4), (112, 10), (110, 20), (100, 26), (88, 28), (74, 28), (56, 26), (40, 26), (24, 28), (0, 30), (-30, 24), (-52, 12), (-62, -4)],
    [(-38, -24), (-36, -46), (-20, -64), (14, -72), (42, -72), (76, -64), (92, -46), (98, -24), (96, -2), (88, 16), (76, 30), (66, 38), (58, 43),
     (48, 46), (38, 47), (28, 48), (18, 47), (8, 46), (-2, 43), (-10, 38), (-20, 30), (-32, 16), (-40, -2), (-42, -12), (-40, -18)])
HEAD_LO = (                                                  # lower jaw and the deep soft chin
    [(30, 20), (60, 22), (90, 22), (112, 21), (116, 30), (112, 42), (98, 50), (74, 53), (48, 54), (22, 52), (-2, 48), (-20, 40), (-14, 26), (10, 20)],
    [(52, 24), (72, 26), (92, 26), (104, 24), (104, 32), (98, 40), (86, 46), (70, 48), (50, 46), (30, 42), (8, 36), (-12, 30), (-6, 22), (24, 22)],
    [(4, 38), (14, 40), (22, 41), (34, 41), (42, 40), (52, 38), (48, 52), (40, 59), (28, 62), (16, 59), (8, 52), (4, 46), (4, 42), (4, 40)])
GAP_UP = ([(118, 16), (100, 20), (76, 21), (52, 21), (30, 20)], [(104, 21), (94, 25), (80, 27), (66, 27), (50, 24)],
          [(50, 40), (40, 43), (28, 45), (16, 43), (6, 40)])
GAP_LO = ([(114, 21), (100, 22), (76, 22), (52, 22), (30, 20)], [(104, 24), (94, 26), (80, 27), (66, 27), (50, 25)],
          [(50, 41), (40, 44), (28, 46), (16, 44), (6, 41)])
FEAT = {
    # eyes: x, y, r, width, height (squash), tilt (+ = front corner lower), shown
    "eye_n": ((14, -45, 10, 0.86, 0.62, 0.30, 1), (14, -36, 10.5, 0.88, 0.80, 0.18, 1), (8, -30, 10.5, 1.0, 0.85, 0.14, 1)),
    "eye_f": ((14, -45, 9, 0.30, 0.62, 0.10, 0), (58, -38, 9, 0.58, 0.80, 0.10, 1), (48, -30, 10.5, 1.0, 0.85, 0.14, 1)),
    # nose leather: x, y, width, height, tilt, side-on
    "nose": ((119, -24, 15, 26, 0.0, 1), (98, -12, 24, 20, 0.06, 0.4), (28, 13, 31, 21, 0.0, 0)),
    "lip_n": ([(122, -10), (122, 4), (113, 17), (76, 22), (36, 24)], [(101, -2), (100, 9), (92, 18), (80, 22), (66, 23)],
              [(28, 23), (28, 32), (22, 38), (13, 40), (5, 40)]),
    "lip_f": ([(122, -10), (122, 4), (122, 6), (122, 7), (122, 8)], [(101, -2), (100, 9), (105, 16), (109, 18), (111, 18)],
              [(28, 23), (28, 32), (34, 38), (43, 40), (51, 40)]),
    "pad_n": ((108, 6, 22, 1), (86, 11, 20, 1), (16, 30, 17, 1)),
    "pad_f": ((114, 6, 10, 0), (106, 10, 13, 0.9), (40, 30, 17, 1)),
    "spot_n": ((96, 1, 1), (76, 5, 1), (8, 26, 1)),
    "spot_f": ((104, 1, 0), (106, 3, 0.6), (48, 26, 1)),
    # ears: base x, y, tip x, y, width, how much of the open front we see
    "ear_n": ((-36, -58, -42, -94, 25, 0.45), (-22, -64, -32, -100, 27, 0.80), (-16, -62, -28, -100, 27, 1.0)),
    "ear_f": ((-16, -62, -17, -94, 21, 0.05), (36, -68, 42, -100, 24, 0.55), (72, -62, 84, -100, 27, 1.0)),
    "crest": ((-66, -34), (-56, -40), (-30, -40)),           # where the neck's top line meets the skull
    "throat": ((-6, 48), (10, 38), (28, 56)),                 # and where the throat meets the jaw
    "nape": ((-36, 4, 38, 40), (-26, 0, 36, 34), (28, 14, 42, 44)),
    "hinge": ((2, 16), (16, 18), (28, 22)),                 # the jaw hinges below the eye
    "bridge": ([(40, -52), (76, -45), (108, -38)], [(40, -48), (70, -36), (96, -24)], [(28, -46), (28, -22), (28, 2)]),
    "crown": ((-24, -56), (-4, -62), (28, -60)),
    "chin": ((94, 44), (84, 42), (28, 54)),
    "cheek_n": ((-4, 14, 34), (-10, 8, 32), (-16, 10, 28)),
    "cheek_f": ((-4, 14, 0), (80, -4, 16), (72, 10, 28)),
}
EYE, NOSE, MOUTH, CROWN = "eye_n", "nose", "chin", "crown"   # head_world points


def _lp(a, b, u):
    if isinstance(a, (int, float)):
        return lerp(a, b, u)
    out = [_lp(p, q, u) for p, q in zip(a, b)]
    return tuple(out) if isinstance(a, tuple) else out


def _kf(keys, t):
    t = clamp(t)
    if t <= 0.5:
        return _lp(keys[0], keys[1], ease(t / 0.5))
    return _lp(keys[1], keys[2], ease((t - 0.5) / 0.5))


class Face:
    """The head at one turn and one jaw opening, in head units."""

    def __init__(self, turn=0.0, mouth=0.0):
        t = clamp(turn)
        t = 0.5 * ease(clamp((t - 0.25) / 0.25)) if t < 0.5 else t   # turn < 0.25 = a true profile (one eye)
        self.t = t
        self.fr = clamp((t - 0.5) / 0.5)                     # how far towards facing the camera
        self.f = {k: _kf(v, t) for k, v in FEAT.items()}
        e = self.f["eye_f"]                                  # the far eye only once the whole head has turned
        self.f["eye_f"] = e[:6] + (clamp((t - 0.3) / 0.12),)
        self.up = _kf(HEAD_UP, t)
        lo = _kf(HEAD_LO, t)
        self.a = a = 0.70 * mouth * (1 - self.fr)
        self.drop = 30 * mouth * self.fr
        self.hinge = self.f["hinge"]
        self.lo = [self.jaw(q) for q in lo]
        self.gap_up = _kf(GAP_UP, t)
        self.gap_lo = [self.jaw(q) for q in _kf(GAP_LO, t)]
        self.mouth = mouth
        hx, hy = self.hinge
        self.web = [(hx - 10, hy - 6), self.gap_up[-1], self.gap_lo[-1], (hx - 14, hy + 10)] if a > 0.01 else None

    def jaw(self, q):
        hx, hy = self.hinge
        x, y = rot_pt(q[0] - hx, q[1] - hy, self.a)
        return hx + x, hy + y + self.drop

    def parts(self, T=None):
        """The head's shapes for the silhouette (in body units when T is given)."""
        out = [_smooth(self.up, closed=True, n=6), _smooth(self.lo, closed=True, n=6)] + ([self.web] if self.web else [])
        return [_poly([T(q) for q in pts] if T else pts) for pts in out]


class HeadT:
    """Head units -> body units: turn by the nod, scale by HL, move to the head's place."""

    def __init__(self, hx, hy, ha):
        self.hx, self.hy, self.ca, self.sa = hx, hy, math.cos(ha), math.sin(ha)
        self.ha = ha

    def __call__(self, q):
        x, y = q[0] * HL, q[1] * HL
        return self.hx + x * self.ca - y * self.sa, self.hy + x * self.sa + y * self.ca

    def apply(self, c):
        c.translate(self.hx, self.hy)
        c.rotate(self.ha)
        c.scale(HL, HL)


def _nose_x():
    p = Pose()
    return HeadT(*p.head)(Face(0).f["nose"][:2])[0]


NOSE_X = _nose_x()


def _ear(c, st, e, side, K, far, ev, nick, yawn):
    """Round ear; the back is black with a tawny base, the front pale with long hairs. e = (base x, y, tip x, y, width, front)."""
    bx, by, tx, ty, w, f = e
    back = max(0.0, -ev) + 0.6 * yawn
    tx, ty = tx + 8 * ev - 20 * back, ty + 20 * back
    f = clamp(f + 0.10 * ev - 0.3 * back, 0, 1)
    a = math.atan2(ty - by, tx - bx) + math.pi / 2
    L = math.dist((bx, by), (tx, ty))
    w = w * clamp(0.62 + 0.42 * f, 0.6, 1.0)
    c.save()
    c.translate(bx, by)
    c.rotate(a)
    c.scale(side, 1)
    path = _poly(_smooth([(-w * 0.95, 14), (-w * 1.02, -L * 0.30), (-w * 0.82, -L * 0.72), (-w * 0.38, -L * 0.98), (w * 0.08, -L * 1.0), (w * 0.55, -L * 0.88),
                          (w * 0.92, -L * 0.55), (w * 1.0, -L * 0.15), (w * 0.92, 14)], closed=True))
    if nick:                                                # an old nick out of the rim
        c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        c.rectangle(-200, -300, 400, 500)
        c.move_to(w * 1.4, -L * 0.72)
        c.line_to(w * 0.40, -L * 0.58)
        c.line_to(w * 1.4, -L * 0.42)
        c.close_path()
        c.clip()
        c.set_fill_rule(cairo.FILL_RULE_WINDING)
    pal = K.far if far else K.pal
    _fill(c, path, pal.base)
    st.part(c, path, pal, 0, -L * 0.5, 34, seed=4411 + (1 if far else 0))
    c.save()
    path(c)
    c.clip()
    bk = clamp(1.2 - 1.25 * f)                              # the black back shows when the ear turns away
    _glow(c, 0, -L * 1.0, L * 0.80, K.ink, 0.85 * bk, 0.8)
    _glow(c, 0, -L * 1.08, L * 0.42, K.ink, 0.85 * clamp(bk + 0.3))
    if f > 0.25:
        m = clamp((f - 0.25) / 0.35)
        o = -w * 0.14 * (1 - f)
        inner = _poly(_smooth([(o - w * 0.62, 12), (o - w * 0.66, -L * 0.34), (o - w * 0.36, -L * 0.74), (o + w * 0.10, -L * 0.82), (o + w * 0.52, -L * 0.56),
                               (o + w * 0.62, -L * 0.16), (o + w * 0.52, 12)], closed=True))
        _fill(c, inner, mix(K.cream, hexc("#c99a86"), 0.35), 0.95 * m)
        _glow(c, o, -L * 0.10, L * 0.50, hexc("#5a3a2e"), 0.45 * m)
        for i in range(14):                                 # long pale hairs over the hollow
            u = i / 13
            _lock(c, o + lerp(-w * 0.6, w * 0.55, u), 12, -math.pi / 2 + (u - 0.5) * 0.6, L * (0.40 + 0.22 * ((i * 7) % 5) / 4), 1.5, (u - 0.5) * 6,
                  K.cream if i % 3 else mix(K.cream, K.pal.light, 0.5), 0.85 * m)
    c.restore()
    c.restore()


def _eye(c, e, side, blink, look, K, ek=1.0):
    """Almond eye with a dark rim, amber iris and a ROUND pupil. side -1 mirrors it (the far eye from the front)."""
    ex, ey, er, sx, sy, rot, shown = e
    if shown < 0.05:
        return
    er, k = er * ek, ease(blink)
    c.save()
    c.translate(ex, ey)
    c.rotate(rot * side)
    c.scale(sx * side, sy)
    top = _smooth([(-er * 1.30, er * 0.05), (-er * 0.70, lerp(-er * 0.92, er * 0.30, k)), (er * 0.25, lerp(-er * 1.0, er * 0.38, k)), (er * 1.0, lerp(-er * 0.55, er * 0.40, k)),
                   (er * 1.45, er * 0.30)])
    low = _smooth([(er * 1.45, er * 0.30), (er * 0.95, er * 0.80), (er * 0.0, er * 0.98), (-er * 0.85, er * 0.70), (-er * 1.30, er * 0.05)])
    rim = _poly(_smooth([(-er * 1.55, -er * 0.02), (-er * 0.82, lerp(-er * 1.16, er * 0.12, k)), (er * 0.30, lerp(-er * 1.24, er * 0.20, k)), (er * 1.18, lerp(-er * 0.78, er * 0.25, k)),
                         (er * 1.85, er * 0.36), (er * 1.10, er * 1.02), (er * 0.0, er * 1.22), (-er * 1.00, er * 0.92)], closed=True))
    _fill(c, rim, LIP, 0.95 * shown)
    if blink < 0.9:
        c.save()
        _poly(top + low)(c)
        c.clip()
        c.set_source_rgba(*mix(K.iris, hexc("#7a4a12"), 0.45)[:3], shown)
        c.paint()
        lx, ly = look[0] * er * 0.30 * side, look[1] * er * 0.22
        _fill(c, lambda cc: cc.arc(lx, ly + er * 0.08, er * 1.0, 0, TAU), K.iris, shown)
        _glow(c, lx, ly + er * 0.50, er * 1.0, hexc("#ffe08a"), 0.9 * shown)
        _fill(c, lambda cc: cc.arc(lx, ly + er * 0.08, er * 0.44, 0, TAU), hexc("#120a08"), shown)
        g = cairo.LinearGradient(0, -er, 0, er * 0.1)       # the lid's shadow on the top of the eye
        g.add_color_stop_rgba(0, 0, 0, 0, 0.45 * shown)
        g.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.set_source(g)
        c.paint()
        for dx, dy, r_, al in ((0.30, -0.26, 0.28, 1.0), (-0.34, 0.40, 0.13, 0.75)):
            c.new_path()
            c.arc(lx + dx * er * side, ly + dy * er, er * r_, 0, TAU)
            c.set_source_rgba(1, 1, 1, al * shown)
            c.fill()
        c.restore()
    else:
        _ink(c, low[::6] + low[-1:], 3.0, LIP, shown)
    c.restore()


def _nose(c, F, K):
    """Broad nose leather, pink-tan, darker at the very front and along its edge."""
    x, y, w, h, rot, so = F.f["nose"]
    pts = [(-w * 0.50, -h * 0.42), (-w * 0.2, -h * 0.55), (w * 0.2, -h * 0.55), (w * 0.50, -h * 0.42), (w * 0.44, -h * 0.05), (w * 0.16, h * 0.36), (0, h * 0.50),
           (-w * 0.16, h * 0.36), (-w * 0.44, -h * 0.05)]
    if so > 0:                                              # from the side: the front edge is the straight one
        pts = [(lerp(px, px * 0.8 + (w * 0.25 if px > 0 else 0), so), py) for px, py in pts]
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    path = _poly(_smooth(pts, closed=True, n=4))
    _fill(c, path, K.nose)
    c.save()
    path(c)
    c.clip()
    _glow(c, w * 0.30 * so, h * 0.25, max(w, h) * 0.55, LIP, 0.55, 0.8)   # darker towards the tip
    _glow(c, -w * 0.1, -h * 0.30, w * 0.35, (1, 0.86, 0.80), 0.55, 0.5)
    c.restore()
    _ink(c, _smooth(pts + pts[:1], n=4), 1.8, mix(K.nose, LIP, 0.7), 0.85)
    for q in (-1, 1):                                       # the nostrils curl out at the lower corners
        if so > 0.6 and q < 0:
            continue
        nx = q * w * 0.30 if so < 0.6 else w * 0.32
        _ink(c, [(nx, -h * 0.02), (nx * 1.05 + q * 1.5, h * 0.12), (nx * 0.7, h * 0.20)], 2.6, LIP, 0.9)
    c.restore()


def _mouth_open(c, F, tongue, K):
    """The yawn: soft pink inside, the tongue lying in the lower jaw, the big white canines."""
    if F.mouth < 0.03:
        return
    up, lo = _smooth(F.gap_up, n=6), _smooth(F.gap_lo, n=6)
    gap = _poly(up + lo[::-1])
    _fill(c, gap, MOUTH_IN)
    c.save()
    gap(c)
    c.clip()
    back, front = lerp_pt(F.gap_up[-1], F.gap_lo[-1], 0.5), lerp_pt(F.gap_up[0], F.gap_lo[0], 0.5)
    g = cairo.LinearGradient(*back, *front)                 # deeper rose at the back, soft pink at the front
    g.add_color_stop_rgba(0, *hexc("#b46a72")[:3], 0.9)
    g.add_color_stop_rgba(0.6, *MOUTH_IN[:3], 0)
    c.set_source(g)
    c.paint()
    for i in range(4):                                      # the ridges on the roof of the mouth
        p = lerp_pt(F.gap_up[1], F.gap_up[3], 0.25 + 0.15 * i)
        _ink(c, [(p[0], p[1] + 3), (p[0] - 2, p[1] + 6)], 1.6, hexc("#c27c84"), 0.5)
    n = len(lo)
    tg = [lerp_pt(lo[i], up[i], 0.16 + 0.10 * tongue) for i in range(int(n * 0.08), int(n * 0.85))]
    if len(tg) > 2:
        _fill(c, _poly(_band(tg, lambda u: 9 * (0.55 + 0.45 * math.sin(math.pi * min(1.0, u * 1.25))))), TONGUE, 0.95)
        _ink(c, tg[2:-2], 1.4, hexc("#d07c84"), 0.45)
    c.restore()
    _ink(c, up, 3.0, LIP, 0.85)                              # dark rims along both lips
    _ink(c, lo, 3.4, LIP, 0.9)
    if F.mouth < 0.30:                                       # only a real yawn shows the big teeth
        return
    k = clamp((F.mouth - 0.3) / 0.4)
    pairs = [(F.gap_up[1], F.gap_lo[1], 16, 0.8), (F.gap_lo[1], F.gap_up[1], 12, 0.8)]
    if F.fr > 0.3:                                           # from the front, the other pair too
        pairs += [(F.gap_up[3], F.gap_lo[3], 16, -0.8), (F.gap_lo[3], F.gap_up[3], 12, -0.8)]
    for p, q, ln, bend in pairs:
        dx, dy = q[0] - p[0], q[1] - p[1]
        d = max(1e-6, math.hypot(dx, dy))
        _lock(c, p[0], p[1], math.atan2(dy, dx), min(ln, d * 0.5) * k, 3.4, bend, TOOTH, 1)


def lerp_pt(a, b, u):
    return lerp(a[0], b[0], u), lerp(a[1], b[1], u)


def _face_coat(c, F, K, detail, seed):
    """Markings painted inside the head (the caller clips to the body's silhouette)."""
    f = F.f
    _glow(c, *f["crown"], 54, K.back, 0.45 * K.k, 0.8)                           # a darker crown and nose bridge
    for (x, y), r_, al in zip(f["bridge"], (22, 18, 14), (0.40, 0.40, 0.32)):
        _glow(c, x, y, r_, K.back, al)
    for key, vis in (("cheek_n", 1.0), ("cheek_f", clamp(F.t * 2))):            # pale cheeks
        x, y, r_ = f[key]
        if r_ > 1:
            _glow(c, x, y, r_, K.cream, 0.55 * vis)
    for key in ("pad_n", "pad_f"):                                               # full, pale whisker pads
        x, y, r_, vis = f[key]
        _glow(c, x, y, r_ * 1.25, K.cream, 1.0 * vis, 0.85)
        _glow(c, x, y + 3, r_ * 0.85, (1, 0.98, 0.94), 0.85 * vis, 0.8)
        _glow(c, x - 2, y + r_ * 0.75, r_ * 0.9, K.pal.dark, 0.18 * vis, 0.35)    # a soft shadow under the full pad
    _glow(c, *f["chin"], 34, K.cream, 1.0, 0.75)
    _glow(c, *f["chin"], 22, (1, 0.98, 0.94), 0.8, 0.7)                               # white chin
    _glow(c, f["chin"][0] - 30 * (1 - F.fr), f["chin"][1] + 4, 36, K.cream, 0.7, 0.6)
    for key, side in (("eye_n", 1), ("eye_f", -1)):                              # the pale patch under each eye, a pale brow above
        ex, ey, er, sx, sy, rot, shown = f[key]
        if shown < 0.05:
            continue
        _glow(c, ex + 3 * sx * side, ey + er * 1.25, er * 1.7, K.cream, 1.0 * shown, 0.45)
        _glow(c, ex + 3 * sx * side, ey + er * 1.15, er * 1.1, (1, 0.97, 0.90), 0.75 * shown, 0.4)
        _glow(c, ex, ey - er * 1.2, er * 1.3, K.cream, 0.45 * shown, 0.45)
    r = rng(seed + 3)
    x0, y0 = min(p[0] for p in F.up), min(p[1] for p in F.up)
    x1, y1 = max(p[0] for p in F.up), max(p[1] for p in F.lo)
    for _ in range(int(200 * detail)):                                           # short sleek hairs lying back
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        _lock(c, x, y, math.pi + 0.25 + r.uniform(-0.2, 0.2), 8, 0.7, 0.4, K.pal.dark if r.random() < 0.5 else K.pal.light, 0.28)


def _face(c, st, F, K, blink, look, tongue, detail):
    """Eyes, nose, mouth, whiskers: drawn over the silhouette."""
    f = F.f
    ek = 0.85 if st.realistic else 1.0
    _mouth_open(c, F, tongue, K)
    for key, vis in (("spot_n", 1), ("spot_f", 1)):                              # the dark spot where the whisker rows start
        x, y, a = f[key]
        if a > 0.05:
            _glow(c, x, y, 6, K.ink, 0.85 * a, 0.8)
    for key in ("pad_n", "pad_f"):                                               # rows of whisker dots
        x, y, r_, vis = f[key]
        if vis < 0.1:
            continue
        for i in range(10):
            dx, dy = (i % 4 - 1.5) * r_ * 0.26, (i // 4 - 1) * r_ * 0.28 + (i % 2) * 1.2
            _fill(c, lambda cc, p0=(x + dx, y + dy): cc.arc(*p0, 1.25, 0, TAU), LIP, 0.6 * vis)
    for key, vis in (("lip_n", 1.0), ("lip_f", clamp(F.t * 2.2))):              # the small dark mouth line under the nose
        if vis > 0.05 and F.mouth < 0.03:
            _ink(c, f[key][:3], 3.2, LIP, 0.92 * vis)
            _ink(c, f[key][2:], 3.4, LIP, 0.92 * vis)
        elif vis > 0.05:
            _ink(c, f[key][:2], 3.0, LIP, 0.92 * vis)
    _nose(c, F, K)
    if F.mouth < 0.03 and F.t > 0.2:                                            # a soft line where the chin lies over the throat
        _ink(c, [F.lo[i] for i in (5, 6, 7, 8, 9)], 2.2, K.pal.line, 0.30 * clamp((F.t - 0.2) * 3) * (1 - F.fr))
    if detail > 0.4:                                        # whiskers: long, pale, fanning out from the pads
        for key, a0 in (("pad_n", lerp(0.55, math.pi - 0.45, clamp(F.t * 2))), ("pad_f", 0.40)):
            x, y, r_, vis = f[key]
            if vis < 0.1:
                continue
            for i in range(5):
                a = a0 + (i - 2) * 0.16 * (1 if a0 < 1.6 else -1)
                _lock(c, x + math.cos(a) * r_ * 0.45, y + 3, a, 40 + 4 * (i % 3), 0.55, 3 - i, (1, 0.98, 0.94), 0.75 * vis)
    for key, side in (("eye_n", 1), ("eye_f", -1)):
        ex, ey, er, sx, sy, rot, shown = f[key]
        if shown > 0.05 and F.fr < 0.6:                    # a short dark line runs forward and down from the front corner
            fx, fy = ex + er * 1.55 * sx * side * math.cos(rot), ey + er * 1.55 * sx * math.sin(rot) + er * 0.2 * sy
            _ink(c, [(fx - 2 * side, fy - 0.5), (fx + er * 0.7 * side, fy + er * 0.35), (fx + er * 1.3 * side, fy + er * 0.75)], 2.4, LIP,
                 0.55 * shown * (1 - F.fr / 0.6))
    if F.mouth < 0.03:
        mx_, my_ = f["lip_n"][-1]
        _glow(c, mx_ + 2, my_, 7, K.ink, 0.55 * (1 - F.fr), 0.7)
    _eye(c, f["eye_f"], -1, blink, look, K, ek)
    _eye(c, f["eye_n"], 1, blink, look, K, ek)


def _head_draw(c, st, F, T, K, parts, blink, look, tongue, detail, seed):
    """Everything on the head after the silhouette is down."""
    def coat():
        c.save()
        T.apply(c)
        _face_coat(c, F, K, detail, seed)
        c.restore()
    _masked(c, parts, coat)
    c.save()
    T.apply(c)
    _face(c, st, F, K, blink, look, tongue, detail)
    c.restore()


def _ears(c, st, F, T, K, ear, ear2, nick, yawn):
    c.save()
    T.apply(c)
    _ear(c, st, F.f["ear_f"], 1 if F.t < 0.75 else -1, K, True, ear2, nick < 0 and nick, yawn)
    _ear(c, st, F.f["ear_n"], 1, K, False, ear, nick > 0 and nick, yawn)
    c.restore()


def _neck_parts(p, F, T):
    """The neck: one band from the shoulders up to the back of the skull and the throat, plus the nape."""
    body = p.body
    crest0, thr0 = body((135, -450)), body((236, -300))
    crest1, thr1 = T(F.f["crest"]), T(F.f["throat"])
    mid = body((194, -380))

    def curve(a, b, bulge, n=16):
        dx, dy = b[0] - a[0], b[1] - a[1]
        m = ((a[0] + b[0]) / 2 + dy * bulge, (a[1] + b[1]) / 2 - dx * bulge)
        return [((1 - u) ** 2 * a[0] + 2 * u * (1 - u) * m[0] + u * u * b[0], (1 - u) ** 2 * a[1] + 2 * u * (1 - u) * m[1] + u * u * b[1])
                for u in (i / n for i in range(n + 1))]
    crest = curve(crest0, crest1, 0.10 - 0.08 * clamp(p.nk))
    throat = curve(thr0, thr1, -0.12)
    nx, ny, rx, ry = F.f["nape"]
    nape = _poly([T((nx + rx * math.cos(t), ny + ry * math.sin(t))) for t in np.linspace(0, TAU, 24, endpoint=False)])
    return [_poly(crest + throat[::-1] + [mid]), nape], crest, throat


# ---------------------------------------------------------------- tail
def _tail_pts(p, tail, swish, flick, up, bob=0.0):
    """The tail's centre line; anything that would go under the ground runs along it instead."""
    x, y = p.body(TAIL_AT)
    N = 20
    pts = [(x, y)]
    base = lerp(math.pi / 2 + 0.22, math.pi + 0.02, clamp(up)) if up >= 0 else math.pi / 2 + 0.22 + 0.25 * up
    base += p.body.tilt + p.body.bend * -0.5 + 0.75 * p.si
    curl = 0.95 * (1 - clamp(up)) if p.rest < 0.5 else 0.0
    for i in range(1, N + 1):
        u = i / N
        a = base + 0.80 * (1 - u) ** 2.2 * (1 - clamp(up)) + curl * ease((u - 0.62) / 0.38) + 0.10 * clamp(up) * u
        a += max(0.0, up) * (0.75 * u - 0.30) + (0.05 + 0.30 * swish + 0.12 * max(0.0, up)) * math.sin(tail - 1.6 * u) * (0.2 + u)
        a += flick * 0.7 * math.sin(tail * 3.1 - 2.4 * u) * ease((u - 0.6) / 0.4)
        px, py = pts[-1]
        dx, dy = math.cos(a) * TAIL_LEN / N, math.sin(a) * TAIL_LEN / N
        if py + dy > -9:                                    # on the ground: lie along it
            sgn = -1 if (p.si > 0.3 or dx <= 0) else 1
            d = TAIL_LEN / N
            lift = flick * 26 * ease((u - 0.75) / 0.25) * (0.6 + 0.4 * math.sin(tail * 2.3))
            pts.append((px + sgn * d * 0.98, -9 - lift))
            continue
        pts.append((px + dx, py + dy))
    return pts


def _tail(c, st, K, pts, detail, front=False):
    sm = _smooth(pts, n=4)

    def wd(t):
        return lerp(13, 7.5, t ** 0.7)
    n = len(sm)
    stalk = sm[:int(n * 0.90) + 1]
    path = _poly(_band(stalk, lambda t: wd(t * 0.9)))
    _fill(c, path, K.pal.base)
    _union(c, st, [path], K.pal, *pts[6], 80, 4460, ink=34)

    def coat():
        for i in range(0, len(stalk), 4):
            _glow(c, *stalk[i], 16, K.cream if not front else K.pal.light, 0.30)
        _glow(c, *stalk[-1], 26, K.back, 0.55)
    _masked(c, [path], coat)
    tuft = sm[int(n * 0.84):]                               # the black tuft: a fat brush of hair at the end
    tp = _poly(_band(tuft, lambda t: 15 * math.sin(math.pi * clamp(0.08 + 0.92 * t)) ** 0.7 + 6 * (1 - t)))
    _fill(c, tp, K.ink)
    _union(c, st, [tp], Palette(K.ink, mix(K.ink, K.pal.dark, 0.5), K.ink, K.ink), *tuft[len(tuft) // 2], 30, 4461, ink=30)
    (x0, y0), (x1, y1) = tuft[0], tuft[-1]
    a = math.atan2(y1 - y0, x1 - x0)
    r = rng(4462)
    for i in range(int(18 * detail) + 6):                   # a few hairs fanning out past the end
        u = r.uniform(0.2, 1.0)
        bx, by = tuft[int(u * (len(tuft) - 1))]
        _lock(c, bx, by, a + r.uniform(-0.6, 0.6), r.uniform(8, 18), 1.8, r.uniform(-3, 3), K.ink, 0.85)
    _glow(c, *tuft[len(tuft) // 3], 8, mix(K.ink, K.pal.dark, 0.6), 0.5)


# ---------------------------------------------------------------- legs and paws
def _paw_parts(sk, hind):
    out = []
    for x, y, rx, ry in TOES[hind]:
        out.append([sk.bone(3, (x + rx * math.cos(t), y + ry * math.sin(t))) for t in np.linspace(0, TAU, 16, endpoint=False)])
    return out


def _paw_marks(c, sk, hind, K, far):
    """Soft lines between the toes; the claws stay hidden."""
    for x, y, rx, ry in TOES[hind][1:]:
        _ink(c, [sk.bone(3, (x + rx * math.cos(t), y + ry * math.sin(t))) for t in (-1.35, -0.8, -0.2, 0.4)], 2.4, K.pal.line, 0.45 if far else 0.6)


def _leg_coat(c, sk, hind, K, far):
    P = sk.P
    k = 0.6 if far else 1.0
    if hind:                                                # pale inner thigh and back of the shin, a lit haunch
        _glow(c, lerp(P[1][0], P[2][0], 0.5) - 12, lerp(P[1][1], P[2][1], 0.5), 50, K.cream, 0.70 * k, 0.8)
        _glow(c, lerp(P[0][0], P[1][0], 0.75) + 10, lerp(P[0][1], P[1][1], 0.75) + 10, 40, K.cream, 0.55 * k, 0.8)     # inner thigh by the flank
        _glow(c, *P[2], 30, K.cream, 0.35 * k)
    else:                                                   # the back of the foreleg and the paw are paler
        for u in (0.2, 0.5, 0.8):
            _glow(c, lerp(P[1][0], P[2][0], u) - 16, lerp(P[1][1], P[2][1], u), 32, K.cream, 0.70 * k)
        _glow(c, *P[2], 34, K.pal.light, 0.4 * k)
    _glow(c, *P[3], 40, K.pal.light, 0.45 * k)
    if far:
        g = cairo.LinearGradient(P[0][0], P[0][1], P[2][0], P[2][1] + 60)
        g.add_color_stop_rgba(0, 0.13, 0.07, 0.04, 0.55)
        g.add_color_stop_rgba(1, 0.13, 0.07, 0.04, 0.10)
        c.set_source(g)
        c.paint()


# ---------------------------------------------------------------- the whole animal
def draw(c, st, x, y, s=1.0, walk=None, settle=0.0, crouch=0.0, run=None, sit=0.0, lie=0.0, neck=0.0, turn=0.0, nod=0.0, mouth=0.0, yawn=0.0, tongue=0.4,
         blink=0.0, look=(0.0, 0.0), ear=0.2, ear2=None, tail=0.0, swish=0.0, flick=0.0, breathe=0.0, coat="whiskey", seed=0, size=1.0, detail=1.0,
         shadow=True, alpha=1.0):
    K = COATS[coat]
    nick = 0 if seed == 0 else (1 if seed % 3 == 1 else -1 if seed % 3 == 2 else 0)
    yw = ease(yawn)
    mouth = max(mouth, yw)
    blink = max(float(blink), clamp(yw * 1.3 - 0.15) * 0.92)
    ear = ear - 0.6 * yw
    ear2 = ear if ear2 is None else ear2 - 0.6 * yw
    nod = nod - 0.22 * yw
    p = Pose(walk, settle, crouch, run, sit, lie, neck, nod)
    body = p.body
    hx, hy, ha = p.head
    if run is not None:
        tail_up = 0.75 + 0.1 * math.sin(TAU * run)
    else:
        tail_up = -0.25 * p.cr
    c.save()
    c.translate(x, y)
    c.scale(s * size, s * size)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    if shadow:
        st.shadow(c, 10 + 40 * p.li, 4, 330 + 60 * p.li, 20, 0.26)
    legs = {}
    for key in STAND:
        hind = key[1] == "h"
        J = HIND_J if hind else FORE_J
        sk = LegSkin(J, p.legs[key], body)
        legs[key] = (sk, [(q[0], min(q[1], 2.0)) for q in (sk(v) for v in _smooth(HIND if hind else FORE, closed=True, n=6))], _paw_parts(sk, hind))
    tpts = _tail_pts(p, tail, swish, flick, tail_up)
    tail_front = False
    for key in ("fh", "ff"):                                # far legs, a tone darker
        sk, out, paw = legs[key]
        parts = [_poly(out)] + [_poly(q) for q in paw]
        for q in parts:
            _fill(c, q, K.far.base)
        _union(c, st, parts, K.far, *sk.P[1], 150, 4405, ink=36)
        _masked(c, parts, lambda sk=sk, key=key: _leg_coat(c, sk, key == "fh", K, True))
        _paw_marks(c, sk, key == "fh", K, True)
    if not tail_front:
        _tail(c, st, K, tpts, detail)

    F = Face(turn, mouth)
    T = HeadT(hx, hy, ha)
    _ears(c, st, F, T, K, ear, ear2, nick, yw)             # both ears sit behind the skull's outline

    # ---- trunk (posed), with the belly flap swinging and the breath in the ribs
    sway = 0.0
    if p.walk is not None:
        sway = p.mv * math.sin(2 * TAU * p.walk / STRIDE - 1.0)
    if p.run is not None:
        sway = math.sin(TAU * p.run - 1.2) * 1.4
    trunk = []
    for q in _trunk_pts():
        qx, qy = q
        if qy > -260 and POUCH[0] - 40 < qx < POUCH[1] + 40:
            u = math.sin(math.pi * clamp((qx - POUCH[0] + 40) / (POUCH[1] - POUCH[0] + 80)))
            qx, qy = qx + 9 * sway * u, qy + (11 + 3 * abs(sway)) * u * (1 - p.rest)
        if -60 < qx < 200 and qy > -300:
            qy += 3 * breathe * clamp((qy + 300) / 80)
        trunk.append(body((qx, qy)))
    # ---- neck and head: part of the same silhouette as the trunk (one outline, one fill)
    neck_parts, crest, throat = _neck_parts(p, F, T)
    head_parts = F.parts(T)
    parts = [_poly(trunk)] + neck_parts + head_parts
    for key in ("nh", "nf"):
        parts += [_poly(legs[key][1])] + [_poly(q) for q in legs[key][2]]
    for q in parts:
        _fill(c, q, K.pal.base)
    _union(c, st, parts, K.pal, 0, body((0, -330))[1], 330, 4400 + seed, ink=40)

    def coat_():
        # a darker back, a cream belly and chest, light on the shoulder and the haunch
        for i in range(0, 11):
            bx, by = body(BACK[min(i, len(BACK) - 1)])
            _glow(c, bx, by + 6, 70, K.back, 0.42 * K.k, 0.6)
        c.save()                                            # the cream belly and chest stay on the trunk
        _poly(trunk)(c)
        c.clip()
        for qx in range(-170, 216, 22):
            bx, by = body((qx, -220 + (8 if -135 < qx < -18 else 0)))
            _glow(c, bx, by, 58, K.cream, 1.0, 0.50)
        for q, r_, col, al in (((228, -300), 64, K.cream, 0.85), ((200, -240), 50, K.cream, 0.75), ((236, -350), 50, K.cream, 0.6)):
            _glow(c, *body(q), r_, col, al)
        c.restore()
        for q, r_, col, al in (((153, -350), 90, K.pal.light, 0.35), ((-180, -350), 100, K.pal.light, 0.35), ((-36, -330), 120, K.pal.light, 0.15)):
            _glow(c, *body(q), r_, col, al)
        for i in range(0, len(throat), 3):                  # pale throat
            px, py = throat[i]
            qx, qy = crest[min(i, len(crest) - 1)]
            _glow(c, lerp(px, qx, 0.22), lerp(py, qy, 0.22), 46, K.cream, 0.85)
            _glow(c, lerp(px, qx, 0.85), lerp(py, qy, 0.85), 40, K.back, 0.25 * K.k)
        for key in ("nh", "nf"):
            _leg_coat(c, legs[key][0], key == "nh", K, False)
        _glow(c, *body((-36, -218)), 200, SHADE, 0.30, 0.22)  # shade under the belly
        r = rng(4470 + seed)
        for _ in range(int(320 * detail)):                  # short sleek hairs, lying back
            qx, qy = r.uniform(-234, 225), r.uniform(-440, -228)
            a, b = body((qx, qy)), body((qx - 12, qy + 4))
            _lock(c, *a, math.atan2(b[1] - a[1], b[0] - a[0]), 13, 0.9, 0.6, K.pal.dark if r.random() < 0.55 else K.pal.light, 0.22)
    _masked(c, parts, coat_)
    # soft lines that seat the legs in the body: elbow, the edge of the haunch, the belly flap
    skf, skh = legs["nf"][0], legs["nh"][0]
    _ink(c, [skf(q) for q in ((101, -250), (94, -214), (101, -186))], 2.6, K.pal.line, 0.45)
    _ink(c, [skf(q) for q in ((209, -330), (205, -270), (191, -232))], 2.2, K.pal.line, 0.25)
    _ink(c, [skh(q) for q in ((-104, -330), (-101, -280), (-112, -244), (-126, -216))], 2.6, K.pal.line, 0.40)
    pa, pb = POUCH
    _ink(c, [body((qx + 9 * sway * math.sin(math.pi * (qx - pa) / (pb - pa)), -226 + 2 * math.sin(math.pi * (qx - pa) / (pb - pa)))) for qx in np.linspace(pa + 10, pb - 10, 6)], 2.0,
         K.pal.line, 0.35 * (1 - p.rest))
    _paw_marks(c, skh, True, K, False)
    _paw_marks(c, skf, False, K, False)
    if tail_front:
        _tail(c, st, K, tpts, detail, True)

    if DEBUG:
        for key, P in p.legs.items():
            c.move_to(*P[0])
            for q in P[1:]:
                c.line_to(*q)
            c.set_source_rgba(1, 0, 0, 1) if key[0] == "n" else c.set_source_rgba(0, 0, 1, 1)
            c.set_line_width(4)
            c.stroke()
            for q in P:
                c.arc(q[0], q[1], 7, 0, TAU)
                c.fill()
    _head_draw(c, st, F, T, K, parts, blink, look, tongue, detail, 4440 + seed)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def head_world(x, y, s, p=NOSE, turn=0.0, size=1.0, **pose):
    """A head point in world coordinates: p = EYE, NOSE, MOUTH (the chin), CROWN, or (x, y) in head units."""
    P = Pose(**{k: v for k, v in pose.items() if k in ("walk", "settle", "crouch", "run", "sit", "lie", "neck", "nod")})
    q = Face(turn).f[p][:2] if isinstance(p, str) else p
    qx, qy = HeadT(*P.head)(q)
    k = s * size
    return x + qx * k, y + qy * k


def foot_world(x, y, s, key="nf", size=1.0, **pose):
    P = Pose(**pose)
    tx, ty = P.legs[key][4]
    return x + tx * s * size, y + ty * s * size


def draw_head(c, st, x, y, s=1.0, turn=0.0, nod=0.0, mouth=0.0, yawn=0.0, tongue=0.4, blink=0.0, look=(0.0, 0.0), ear=0.2, ear2=None, coat="whiskey",
              seed=0, detail=1.0, neck=True, alpha=1.0):
    """Close-up of the head (x, y = the middle of the skull; s = 1 is about 200 wide), the neck fading out below."""
    K = COATS[coat]
    nick = 0 if seed == 0 else (1 if seed % 3 == 1 else -1 if seed % 3 == 2 else 0)
    yw = ease(yawn)
    mouth = max(mouth, yw)
    blink = max(float(blink), clamp(yw * 1.3 - 0.15) * 0.92)
    ear = ear - 0.6 * yw
    ear2 = ear if ear2 is None else ear2 - 0.6 * yw
    F = Face(turn, mouth)
    T = HeadT(0.0, 0.0, 0.12 + nod - 0.35 * yw)
    c.save()
    c.translate(x, y)
    c.scale(s / HL, s / HL)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    _ears(c, st, F, T, K, ear, ear2, nick, yw)
    parts = F.parts(T)
    if neck:
        q = F.fr
        cx_, cy_ = T(F.f["crest"])
        tx_, ty_ = T(F.f["throat"])
        back = [(cx_, cy_), (cx_ - 40, cy_ + 90), (cx_ - 80, cy_ + 200), (cx_ - 100, cy_ + 330)]
        thr = [(tx_ + 110, ty_ + 300), (tx_ + 60, ty_ + 160), (tx_ + 10, ty_ + 50), (tx_, ty_)]
        if q > 0:                                           # from the front: a broad column under the face
            mx_ = T((28, 0))[0]
            back = [lerp_pt(a_, b_, q) for a_, b_ in zip(back, [T((-34, -10)), (mx_ - 120, 90), (mx_ - 136, 200), (mx_ - 146, 330)])]
            thr = [lerp_pt(a_, b_, q) for a_, b_ in zip(thr, [(mx_ + 146, 330), (mx_ + 136, 200), (mx_ + 120, 90), T((90, -10))])]
        back, thr = _smooth(back, n=8), _smooth(thr, n=8)
        parts = [_poly(back + thr)] + parts
    for q_ in parts:
        _fill(c, q_, K.pal.base)
    _union(c, st, parts, K.pal, 0, 0, 260, 4490 + seed, ink=34)
    if neck:
        tx_, ty_ = T(F.f["throat"])
        _masked(c, parts, lambda: (_glow(c, tx_ + 30, ty_ + 120, 110, K.cream, 0.85, 1.4), _glow(c, tx_ - 160, ty_ + 80, 110, K.back, 0.4)))
    _head_draw(c, st, F, T, K, parts, blink, look, tongue, detail, 4440 + seed)
    g = c.pop_group()
    c.set_source(g)
    if neck:
        m = cairo.LinearGradient(0, 200, 0, 330)
        m.add_color_stop_rgba(0, 0, 0, 0, alpha)
        m.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.mask(m)
    else:
        c.paint_with_alpha(alpha)
    c.restore()
