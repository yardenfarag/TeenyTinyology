"""BAGEL — a king penguin (Aptenodytes patagonicus, male, about 90 cm tall). Calm, upright, patient, a very careful dad.

Must-haves (traced from photos of the species):
  1. Long slim upright body, small head, long slim beak with a slight droop at the tip.
  2. Black head (dark brown sheen); a gold comma behind the eye that narrows into a thin line round the throat.
  3. Coral plate along the LOWER half of the beak only.
  4. Silver-grey nape and back, darker further down; a black line between the grey and the white front.
  5. Orange throat patch fading through yellow into a white belly.
  6. Long narrow flippers hanging down, dark, scaly; short stiff tail; dark scaly feet with claws.
  7. One pale greenish-white, pear-shaped egg on top of the feet, under a fold of belly skin. No nest.

The whole bird is ONE outline. Every point goes through a bend along his spine (`_Spine`), so neck, markings and feathers curve together.

draw(c, st, x, y, s, ...)  side view, facing right; (x, y) = the ground under his ankle. 1 unit = 0.8 mm: he is about 1100 units tall.
   bend 0..2.3   neck and chest curl forward and down (2.2 = beak at his own feet)
   food(c)       drawn inside the open beak, clipped to the gap between the jaws
   tuck 0..1.4   the neck draws in and folds, the lower back stays upright; reach(target, turn) solves bend, nod, tuck for a beak position
   nod           head only: -0.1 beak up .. 0.45 level .. 1.2 down
   gape 0..1, blink 0..1, look (x, y), lean (radians, whole body), flip (near flipper: + = swings back/out), breathe -1..1
   walk (None or cycles): waddle; `STRIDE` units per cycle
   egg 0/1 with fold 0..1 (0 = belly fold lifted, egg in view, 1 = egg tucked in), on_feet(c) = draws something on his feet, in front of the belly
   belly(c), xray 0..1   a window into his belly, at `STOMACH` (cx, cy, rx, ry)
   mirror (faces left), swim (legs trail behind, both flippers out; rotate him about 1.4 rad), seed (small differences for the others)
world(x, y, s, p, ...) a body point -> scene; BEAK, EYE, THROAT are body points. draw_egg(c, x, y, s, ang, crack, glow, inside).
"""
import math

import cairo

from characters.papaya import _ccw, _fill, _lin, _path, _rad, _spline, _stroke, _tube
from engine.core import TAU, clamp, ellipse, hexc, lerp, mix, rng

NAME = "Bagel"
SPECIES = "king penguin"

INK = hexc("#241a18")
WHITE = hexc("#fdf9ef")
SHADE = hexc("#cfc6bd")
SILVER = hexc("#a9b1bf")
SLATE = hexc("#5a6373")
DEEP = hexc("#343a47")
BLACK = hexc("#1f1c22")
HEAD_L = hexc("#4c434a")
GOLD = hexc("#f9b52c")
ORANGE = hexc("#f28a1e")
YELLOW = hexc("#fbd75c")
CORAL = hexc("#f0764f")
CORAL_L = hexc("#ffae83")
FOOT = hexc("#4a4448")
FOOT_L = hexc("#857a7c")
EGG = hexc("#eef0e2")

STRIDE = 300.0
STOMACH = (72.0, -452.0, 80.0, 150.0)
EYE = (97.0, -1039.0)
BEAK = (322.0, -1164.0)
THROAT = (140.0, -940.0)
SPINE_X = 70.0


def _p(raw):
    """Photo pixels -> body units."""
    return [(a - 430.0, b - 1345.0) for a, b in raw]


# one closed outline: throat, down the front, leg, tail, up the back, over the head, the beak's upper edge only as far as its root
FRONT = _p([(592, 402), (602, 426), (613, 460), (621, 520), (622, 600), (616, 700), (607, 790), (596, 880), (584, 960), (569, 1030), (546, 1084), (510, 1128), (478, 1164), (458, 1205), (448, 1246), (420, 1280)])
LEG = _p([(385, 1290), (352, 1280), (334, 1250), (304, 1218), (262, 1204), (236, 1206)])
TAIL = _p([(196, 1238), (158, 1262), (108, 1268), (62, 1236), (84, 1204), (128, 1168), (176, 1130)])
BACK = _p([(198, 1090), (204, 1030), (201, 950), (200, 880), (204, 810), (214, 750), (231, 690), (255, 625), (280, 560), (304, 500), (328, 442), (350, 396), (371, 350)])
HEAD = _p([(386, 314), (406, 289), (437, 267), (482, 253), (540, 249), (584, 247), (612, 240)])
CHIN = _p([(622, 306), (611, 336), (602, 362), (595, 386)])
OUT = FRONT + LEG + TAIL + BACK + HEAD
EDGE = _p([(572, 399), (566, 414), (532, 440), (506, 466), (490, 502), (472, 552), (460, 610), (452, 652), (432, 694), (408, 726), (384, 800), (352, 880), (344, 980), (326, 1040), (306, 1064), (312, 1120), (328, 1180), (346, 1230), (350, 1300)])
COLLAR = _p([(600, 396), (566, 402), (522, 399), (482, 388), (446, 369), (418, 348), (404, 326), (380, 318), (340, 340)])
PATCH = _p([(412, 330), (415, 316), (428, 307), (446, 306), (460, 318), (467, 342), (474, 366), (492, 385), (524, 395), (560, 398), (524, 401), (488, 394), (456, 380), (430, 360)])
UPPER = _p([(560, 252), (592, 246), (624, 232), (660, 209), (694, 188), (726, 180), (754, 181), (748, 188), (716, 204), (680, 230), (640, 262), (604, 288), (574, 304), (548, 296)])
LOWER = _p([(746, 189), (728, 208), (694, 248), (656, 282), (624, 310), (602, 328), (574, 320), (560, 303), (574, 304), (604, 288), (640, 262), (680, 230), (716, 204)])
PLATE = _p([(572, 314), (574, 303), (590, 291), (618, 272), (650, 249), (676, 232), (684, 233), (668, 252), (636, 283), (612, 306), (590, 320)])
JAW = _p([(566, 306)])[0]
FLIP = _p([(352, 622), (384, 652), (410, 700), (436, 744), (468, 796), (488, 850), (496, 920), (494, 990), (480, 1056), (456, 1106), (424, 1142), (396, 1155), (372, 1149), (361, 1120), (366, 1060), (375, 990), (374, 930), (354, 880), (326, 846), (306, 800), (298, 750), (304, 690), (322, 642)])
SHOULDER = _p([(352, 690)])[0]


def _smooth(u):
    u = clamp(u)
    return u * u * (3 - 2 * u)


class _Spine:
    """Bends the bird along his spine: chest and neck over h 380..900, the head over h 885..1010 (h = height above the ground)."""

    STEP = 6.0

    def __init__(self, bend=0.0, nod=0.0, breathe=0.0, tall=0.5, tuck=0.0):
        self.breathe, self.tall, self.tuck = breathe, tall, tuck
        self.th, self.sp = [], []
        x, y = SPINE_X, 0.0
        for i in range(int(1300 / self.STEP)):
            h = i * self.STEP
            h_ = 380 + 90 * tuck                              # tuck: the lower back stays upright, the drawn-in neck does the bending
            a = bend * lerp(clamp((h - h_) / (900 - h_)), _smooth((h - h_) / (900 - h_)), 0.5) + nod * _smooth((h - 885) / 125)
            self.th.append(a)
            self.sp.append((x, y))
            k = self.STEP * (1 + 0.24 * tall * math.exp(-((h - 830) / 130) ** 2)) * (1 - 0.55 * tuck * _smooth((h - 470) / 110) * _smooth((930 - h) / 90))      # tall: he stretches his neck
            x += math.sin(a) * k
            y -= math.cos(a) * k

    def __call__(self, p):
        x, y = p
        h = -y
        if h <= 0:
            return x, y
        u = min(h / self.STEP, len(self.th) - 1.001)
        i = int(u)
        f = u - i
        a = lerp(self.th[i], self.th[i + 1], f)
        sx, sy = lerp(self.sp[i][0], self.sp[i + 1][0], f), lerp(self.sp[i][1], self.sp[i + 1][1], f)
        d = x - SPINE_X
        d *= 1 - 0.10 * self.tall * math.exp(-((h - 840) / 120) ** 2)
        d *= 1 - (0.32 if d > 0 else 0.24) * self.tuck * _smooth((h - 560) / 180) * _smooth((960 - h) / 80)
        d *= 1 + 0.012 * self.breathe * math.exp(-((h - 520) / 260) ** 2)
        return sx + d * math.cos(a), sy + d * math.sin(a)

    def angle(self, h):
        return self.th[int(clamp(h / self.STEP, 0, len(self.th) - 1))]

    def path(self, pts, n=6, closed=True):
        return [self(p) for p in _spline(pts, n, closed=closed)]


def _strokes(key, n, box, ln, seed=0):
    """Fixed random feather strokes [(x, y, dx, dy, tone, w)] in body units, cached."""
    k = (key, seed)
    if k not in _strokes.cache:
        r = rng(hash(key) % 1000 + seed if not isinstance(key, str) else sum(map(ord, key)) + seed)
        _strokes.cache[k] = [(r.uniform(box[0], box[2]), r.uniform(box[1], box[3]), r.uniform(-0.18, 0.18), r.uniform(*ln), r.random(), r.uniform(1.6, 3.4)) for _ in range(n)]
    return _strokes.cache[k]


_strokes.cache = {}


def _feathers(c, sp, items, cols, a, slant=0.0):
    """Batch the strokes by colour: cheap even with hundreds of them."""
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for j, col in enumerate(cols):
        for i, (x, y, dx, ln, tone, w) in enumerate(items):
            if i % len(cols) != j:
                continue
            c.move_to(*sp((x, y)))
            c.line_to(*sp((x + (dx + slant) * ln, y + ln)))
        c.set_source_rgba(*col[:3], a)
        c.set_line_width(2.0)
        c.stroke()


# ================================================================ parts
def _foot(c, dx, dy, dark=0.0, lift=0.0, back=0.0):
    """Three thick scaly toes with a web between them, each with one strong dark claw."""
    c.save()
    c.translate(-38 + dx, -38 + dy)
    c.rotate(-0.5 * lift + back)
    c.translate(38, 38)
    base, light = mix(FOOT, BLACK, dark), mix(FOOT_L, FOOT, dark)
    toes = [((-20, -36), (40, -34), (100, -31), (150, -20)), ((-30, -28), (34, -20), (98, -11), (150, 0)), ((-40, -22), (8, -8), (56, 5), (100, 12))]
    parts, lines = [], []
    for t in toes:
        q = _spline(t, 6)
        n = len(q)
        w = [lerp(20, 12.5, i / (n - 1)) + 2.2 * math.exp(-((i / (n - 1) - 0.88) / 0.08) ** 2) for i in range(n)]      # a soft knuckle before the claw
        a = math.atan2(q[-1][1] - q[-2][1], q[-1][0] - q[-2][0])
        cap = [(q[-1][0] + w[-1] * math.cos(a + v), q[-1][1] + w[-1] * math.sin(a + v)) for v in [math.pi / 2 - math.pi * m / 8 for m in range(9)]]
        parts.append((_tube(q, w), cap))
        lines.append((q, w, a))
    pad = _spline([(-78, -44), (-62, -80), (-24, -86), (10, -58), (40, -34), (20, 0), (-40, 7), (-74, -6)], 5, closed=True)
    (f, m_, k_) = [t[-1] for t in toes]
    web = _spline([(-20, -50), (70, -40), (118, -24), (112, -12), (120, -4), (84, 4), (72, 10), (10, 2)], 5, closed=True)
    claws = []
    for q, w, a in lines:
        x, y = q[-1]
        ca, sa = math.cos(a), math.sin(a)
        raw = _spline([(2, -8), (16, -9), (30, -3), (39, 9), (26, 5), (12, 6), (2, 7)], 4, closed=True)
        claws.append([(x + px * ca - py * sa, y + px * sa + py * ca) for px, py in raw])
    for q in claws + [web, pad]:
        _stroke(c, q, 7, INK, 1, close=True)
    for q, cap in parts:
        _stroke(c, q, 7, INK, 1, close=True)
        _stroke(c, cap, 7, INK, 1)
    _fill(c, web, mix(base, BLACK, 0.45))
    g = _lin((0, -84), (0, 18), [(0, light, 1), (0.5, base, 1), (1, mix(base, BLACK, 0.5), 1)])
    for i, (q, cap) in enumerate(parts):
        cl = claws[i]
        _fill(c, cl, mix(hexc("#3a3336"), BLACK, dark))
        _stroke(c, [cl[2], cl[6], cl[10]], 2.6, hexc("#9b9094"), 0.6)
        if i:
            _stroke(c, q[:len(q) // 2], 4, INK, 0.45)          # the toe's own edge over the web
        for z in (q, cap):
            _path(c, z)
            c.set_source(g)
            c.fill()
    _path(c, pad)
    c.set_source(g)
    c.fill()
    r = rng(4)
    for q, w, a in lines:                                     # scales wrap over each toe, smaller towards the claw
        i = 3.0
        n = len(q) - 1
        while i < n - 0.6:
            u = i / n
            x, y, h = q[int(i)][0], q[int(i)][1], w[int(i)]
            _stroke(c, [(x - 5, y - h * 0.86), (x + 3 + r.uniform(-1, 1), y - h * 0.35), (x + 1, y + h * r.uniform(0.05, 0.35))], 2.0, mix(light, hexc("#b9adac"), 0.2), r.uniform(0.12, 0.42))
            i += lerp(1.5, 0.9, u) * r.uniform(0.7, 1.35)
    for _ in range(34):                                       # pebbly skin over the instep
        x, y = r.uniform(-64, 14), r.uniform(-72, -10)
        if abs(x + 28) / 44 + abs(y + 40) / 44 < 1:
            c.arc(x, y, r.uniform(2.5, 4.5), 3.5, 5.9)
            c.set_source_rgba(*light[:3], 0.5)
            c.set_line_width(1.8)
            c.stroke()
    c.restore()


def egg_path(L=62.0, B=46.0, n=60):
    """Pear-shaped egg lying down, blunt end on the left."""
    pts = []
    for i in range(n):
        a = TAU * i / n
        k = 1 - 0.17 * math.cos(a) - 0.05 * math.cos(2 * a)
        pts.append((L * math.cos(a), B * math.sin(a) * k))
    return pts


def draw_egg(c, x, y, s=1.0, ang=0.0, glow=0.0, inside=None, crack=0.0, half=None):
    """(x, y) = middle; 124 x 92 units (10 x 7.5 cm). crack 0..1 grows a crack round the blunt end; half = "cap" / "cup" draws only that part of a
    broken shell; glow lights it from inside, with inside(c) as a soft shadow."""
    p = egg_path()
    zig = [(-22 + (7 if i % 2 else -7), -54 + 108 * i / 11) for i in range(12)]
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    if half:
        c.push_group()
        c.save()
        c.move_to(*zig[0])
        for q in zig[1:]:
            c.line_to(*q)
        far = -140 if half == "cap" else 140
        c.line_to(far, 90)
        c.line_to(far, -90)
        c.close_path()
        c.clip()
    _stroke(c, p, 7, INK, 1, close=True)
    _path(c, p)
    c.set_source(_rad(-18, -24, 4, 92, [(0, hexc("#ffffff"), 1), (0.5, EGG, 1), (1, hexc("#b5c1ac"), 1)]))
    c.fill()
    c.save()
    _path(c, p)
    c.clip()
    for (ax, ay, dx, dy, tone, w) in _strokes("egg", 46, (-60, -46, 60, 46), (1, 3)):
        c.arc(ax, ay, 0.8 + 1.4 * tone, 0, TAU)
        c.set_source_rgba(*hexc("#8f9a80")[:3], 0.30)
        c.fill()
    if glow > 0:
        c.set_source(_rad(-6, 0, 6, 70, [(0, hexc("#ffe08a"), 0.95 * glow), (0.7, hexc("#ffb95a"), 0.75 * glow), (1, hexc("#e8894a"), 0.45 * glow)]))
        c.paint()
        if inside:
            c.push_group()
            inside(c)
            c.pop_group_to_source()
            c.paint_with_alpha(glow)
    c.restore()
    if half:
        c.restore()
        c.save()
        _path(c, p)
        c.clip()
        _stroke(c, zig, 5, INK, 0.9)
        c.restore()
        c.pop_group_to_source()
        c.paint()
    elif crack > 0:
        n = crack * (len(zig) - 1)
        q = zig[:int(n) + 1]
        if int(n) < len(zig) - 1:
            a, b = zig[int(n)], zig[int(n) + 1]
            q = q + [(lerp(a[0], b[0], n % 1), lerp(a[1], b[1], n % 1))]
        c.save()
        _path(c, p)
        c.clip()
        if len(q) > 1:
            _stroke(c, q, 4.5, INK, 0.95)
            for i in range(1, len(q) - 1, 3):
                _stroke(c, [q[i], (q[i][0] - 14, q[i][1] + 5), (q[i][0] - 20, q[i][1] - 3)], 2.6, INK, 0.8)
        c.restore()
    c.restore()


def _fold(c, k, breathe=0.0, edge_only=False, over=None):
    """The fold of feathered belly skin that comes down over the egg."""
    if k <= 0.01:
        return
    b = lerp(-196, -18, k)
    out = lerp(90, 178, k) + 2 * breathe
    pts = [(lerp(136, 134, k), -440), (lerp(131, 146, k), lerp(-315, -350, k)), (lerp(112, 160, k), lerp(-262, -260, k)), (lerp(101, 180, k), lerp(-248, -165, k)), (out, lerp(-234, -88, k)), (lerp(66, 140, k), b - 14 + 6 * k), (lerp(40, 70, k), b), (lerp(14, 0, k), b - 6), (lerp(-6, -46, k), lerp(-200, -60, k)), (-34, -190), (-10, -300)]
    p = _spline(pts, 7, closed=True)
    n = len(p)
    r = rng(12)
    h0, h1 = int(n * 0.40), int(n * 0.68)
    q = []
    for i, (px, py) in enumerate(p):                          # a ragged, feathery hem
        if h0 <= i <= h1:
            m = math.sin(math.pi * (i - h0) / (h1 - h0)) ** 0.5
            nx, ny = p[min(n - 1, i + 1)]
            for v in (0.0, 0.5):
                q.append((lerp(px, nx, v), lerp(py, ny, v)))
                q.append((lerp(px, nx, v + 0.25) - 2, lerp(py, ny, v + 0.25) + r.uniform(3, 8) * m))
        else:
            q.append((px, py))
    i0 = int(n * 0.03)
    edge = q[i0:h0 + 1]
    hem = q[h0:h0 + (h1 - h0 + 1) * 4]
    if edge_only:                                             # drawn BEFORE the body: what sticks out of the belly gets the same outline
        _stroke(c, edge, 9, INK, 1)
        return
    if over:                                                  # in front of the egg the edge is drawn again
        c.save()
        _path(c, over)
        c.clip()
        _stroke(c, edge, 9, INK, 1)
        c.restore()
    c.push_group()                                            # its top melts into the belly
    _stroke(c, [(x_ - 1, y_ + 7) for x_, y_ in hem], 13, hexc("#6d5f58"), 0.30)       # a soft shadow under the hem
    _stroke(c, hem, 4.5, hexc("#6d5f58"), 0.95)
    _path(c, q)
    c.set_source(_lin((-46, 0), (190, 0), [(0, SHADE, 0.0), (0.16, SHADE, 0.6), (0.30, mix(WHITE, SHADE, 0.45), 1), (0.6, WHITE, 1), (1, mix(WHITE, SHADE, 0.35), 1)]))
    c.fill()
    c.save()
    _path(c, q)
    c.clip()
    c.set_source(_lin((0, b - 90), (0, b + 10), [(0, SHADE, 0), (1, hexc("#b0a59c"), 0.45)]))
    c.paint()
    c.restore()
    c.save()
    _path(c, p)
    c.clip()
    for (x, y, dx, ln, tone, w) in _strokes("fold", 200, (-30, -330, 180, -20), (12, 24)):
        if y + ln < b + 20:
            _stroke(c, [(x, y), (x + dx * ln, y + ln)], 2.2, hexc("#b9aea4"), 0.40)
    c.restore()
    c.pop_group_to_source()
    c.mask(_lin((0, lerp(-330, -436, min(1, k * 5))), (0, lerp(-232, -386, min(1, k * 5))), [(0, WHITE, 0.0), (1, WHITE, 1.0)]))


def _flipper(c, sp, flip, seed, dark=0.0, ink=1.0):
    ca, sa = math.cos(flip), math.sin(flip)

    def tr(p):
        dx, dy = p[0] - SHOULDER[0], p[1] - SHOULDER[1]
        return sp((SHOULDER[0] + dx * ca - dy * sa, SHOULDER[1] + dx * sa + dy * ca))
    raw = _spline(FLIP, 6, closed=True)
    pts = [tr(p) for p in raw]
    n = len(pts)
    a, b = int(n * 0.09), int(n * 0.86)
    _stroke(c, pts[a:b], 7, INK, ink)
    c.save()
    _path(c, pts)
    top, tip = tr(FLIP[0]), tr(FLIP[11])
    c.set_source(_lin(top, tip, [(0, mix(SLATE, DEEP, 0.35 + dark), 0.0), (0.16, mix(SLATE, DEEP, 0.4 + dark), 1), (0.55, mix(DEEP, BLACK, dark), 1), (1, mix(DEEP, BLACK, 0.55), 1)]))
    c.fill_preserve()
    c.clip()
    r0 = _strokes("flip", 420, (-140, -620, 70, -190), (7, 12), 0)      # rows of tiny scale feathers
    for j, col in enumerate((mix(SILVER, SLATE, 0.3), mix(DEEP, BLACK, 0.6))):
        for i, (x, y, dx, ln, tone, w) in enumerate(r0):
            if i % 2 == j:
                c.move_to(*tr((x, y)))
                c.line_to(*tr((x - 3, y + ln)))
        c.set_source_rgba(*col[:3], 0.42)
        c.set_line_width(3)
        c.stroke()
    q = [tr(p) for p in _spline(_p([(398, 690), (446, 780), (474, 860), (482, 930), (478, 1000), (462, 1060)]), 6)]
    _stroke(c, q, 9, SILVER, 0.32)
    c.restore()


def _beak(c, sp, gape, food=None):
    ca, sa = math.cos(0.42 * gape), math.sin(0.42 * gape)

    def low(p):
        dx, dy = p[0] - JAW[0], p[1] - JAW[1]
        return sp((JAW[0] + dx * ca - dy * sa, JAW[1] + dx * sa + dy * ca))
    lo = [low(p) for p in _spline(LOWER, 5, closed=True)]
    up = sp.path(UPPER, 5)
    if gape > 0.03:                                           # the inside of the mouth, between the two halves
        m = [sp(JAW), sp(_p([(640, 262)])[0]), sp(_p([(706, 214)])[0]), low(_p([(706, 214)])[0]), low(_p([(640, 262)])[0])]
        u_, l_ = m[2], m[3]                                   # the soft web of the mouth curves in between the tips
        ctl = lerp((u_[0] + l_[0]) / 2, m[0][0], 0.62), lerp((u_[1] + l_[1]) / 2, m[0][1], 0.62)
        web = [((1 - v) ** 2 * u_[0] + 2 * v * (1 - v) * ctl[0] + v * v * l_[0], (1 - v) ** 2 * u_[1] + 2 * v * (1 - v) * ctl[1] + v * v * l_[1]) for v in [j / 12 for j in range(1, 12)]]
        m = _ccw(m[:3] + web + m[3:])
        _path(c, m)
        c.set_source(_lin(m[0], ((u_[0] + l_[0]) / 2, (u_[1] + l_[1]) / 2), [(0, hexc("#7c2f33"), 1), (0.7, hexc("#c4625a"), 1), (1, hexc("#d07a6c"), 1)]))
        c.fill()
        t = [sp(JAW), low(_p([(630, 268)])[0]), low(_p([(676, 236)])[0])]
        q = _spline(t, 6)
        _fill(c, _tube(q, [lerp(9, 3, i / (len(q) - 1)) for i in range(len(q))]), hexc("#e58c84"))
    if food and gape > 0.03:                                  # food slides between the jaws, never over his face
        a, u_, l_ = sp(JAW), sp(BEAK), low(BEAK)
        c.save()
        _path(c, [a, (a[0] + 2 * (u_[0] - a[0]), a[1] + 2 * (u_[1] - a[1])), (a[0] + 2 * (l_[0] - a[0]), a[1] + 2 * (l_[1] - a[1]))])
        c.clip()
        food(c)
        c.restore()
    n = len(lo)
    _stroke(c, lo[:int(n * 0.45)], 7, INK, 1)
    _path(c, lo)
    c.set_source_rgba(*BLACK[:3], 1)
    c.fill()
    pl = [low(p) for p in _spline(PLATE, 6, closed=True)]
    _path(c, pl)
    a, b = low(_p([(576, 316)])[0]), low(_p([(684, 233)])[0])
    c.set_source(_lin(a, b, [(0, CORAL, 1), (0.45, CORAL_L, 1), (0.8, CORAL, 1), (1, hexc("#8b4a78"), 1)]))
    c.fill()
    _stroke(c, [low(p) for p in _spline(_p([(588, 304), (612, 288), (640, 266)]), 5)], 4, hexc("#ffe0cc"), 0.65)
    n = len(up)
    _stroke(c, up[int(n * 0.10):int(n * 0.84)], 6, INK, 1)
    _stroke(c, up[int(n * 0.55):], 5, BLACK, 1)
    _path(c, up)
    c.set_source_rgba(*BLACK[:3], 1)
    c.fill()
    _stroke(c, sp.path(_p([(622, 243), (662, 217), (698, 196), (730, 187)]), 5, False), 4.5, hexc("#8d8894"), 0.75)
    _stroke(c, sp.path(_p([(610, 268), (650, 244), (690, 214), (722, 196)]), 5, False), 2.4, hexc("#6b6570"), 0.7)


def _eye(c, sp, blink, look, r=16.5):
    x, y = sp(EYE)
    a = sp.angle(-EYE[1]) - 0.42
    c.save()
    c.translate(x, y)
    c.rotate(a)
    c.scale(1.12, 1)
    c.arc(0, 0, r + 6, 0, TAU)                                # a soft lighter ring, so the dark eye reads on the dark head
    c.set_source(_rad(0, 0, r * 0.8, r + 6, [(0, hexc("#75666a"), 0.9), (1, hexc("#4c434a"), 0)]))
    c.fill()
    if blink > 0.7:
        ellipse(c, 0, 0, r, r * 0.86)
        c.set_source_rgba(*hexc("#3a3136")[:3], 1)
        c.fill()
        _stroke(c, [(-r, 0), (-r * 0.5, 6), (0, 8), (r * 0.5, 6), (r, 0)], 3.0, hexc("#c0b0b2"), 1)
        c.restore()
        return
    ellipse(c, 0, 0, r, r * (1 - 0.85 * blink))
    c.save()
    c.clip()
    c.set_source(_rad(-3, -4, 1, r, [(0, hexc("#b9825a"), 1), (0.7, hexc("#8a5a3c"), 1), (1, hexc("#57372a"), 1)]))
    c.paint()
    c.arc(look[0] * 3, look[1] * 3, r * 0.62, 0, TAU)
    c.set_source_rgba(0.04, 0.03, 0.04, 1)
    c.fill()
    c.arc(look[0] * 3 - 4.5, look[1] * 3 - 5, r * 0.27, 0, TAU)
    c.set_source_rgba(1, 1, 1, 0.98)
    c.fill()
    c.arc(look[0] * 3 + 4, look[1] * 3 + 5, r * 0.12, 0, TAU)
    c.set_source_rgba(1, 1, 1, 0.7)
    c.fill()
    c.restore()
    c.restore()


SWIM_TAIL = [(-96, -150), (-92, -60), (-112, 30), (-150, 72), (-186, 34), (-208, -60), (-224, -170)]


def _body(c, sp, seed, swim=False):
    if swim:                                                  # one smooth spindle: tail in line with the back, the neck drawn in
        ctrl = FRONT + LEG[:3] + SWIM_TAIL + BACK[1:-6] + _p([(300, 545), (372, 398), (440, 292), (500, 252), (545, 246), (582, 250), (598, 268), (594, 300)])
        out = _spline([sp(p) for p in ctrl], 6) + [sp(p) for p in CHIN]
    elif sp.tuck > 0:                                         # neck folded: the throat is one soft curve, never a pinch
        w = 0.9 * _smooth(sp.tuck / 0.45)
        ctrl = [sp(p) for p in OUT]
        i0 = len(FRONT + LEG + TAIL + BACK) - 4               # and no dent in the nape
        for _ in range(3):
            old = list(ctrl)
            for i in range(i0, i0 + 6):
                ctrl[i] = tuple(lerp(old[i][m], (old[i - 1][m] + old[i + 1][m]) / 2, 0.6 * _smooth(sp.tuck / 0.12)) for m in (0, 1))
        A, Z = ctrl[0], ctrl[6]
        gap = math.hypot(Z[0] - A[0], Z[1] - A[1])
        arc = 0.16 * _smooth((gap - 130) / 130)               # tightly folded: loose throat skin fills the gap instead of a slit
        for i in range(1, 6):
            u = i / 6
            q = lerp(A[0], Z[0], u), lerp(A[1], Z[1], u) - arc * gap * math.sin(math.pi * u)
            ctrl[i] = lerp(ctrl[i][0], q[0], w), lerp(ctrl[i][1], q[1], w)
        out = _spline(ctrl, 6) + [sp(p) for p in CHIN]
    else:
        out = [sp(p) for p in _spline(OUT, 6)] + [sp(p) for p in CHIN]
    for i in range(8):                                        # stiff tail feathers, each with its own tip
        u = i / 7
        a, b = _p([(lerp(186, 236, u), lerp(1120, 1200, u)), (lerp(34, 176, u ** 0.8), lerp(1222, 1284, math.sin(u * 2.2)))])
        if swim:
            a, b = (lerp(-205, -108, u), -150), (lerp(-216, -92, u), 96 + 34 * math.sin(math.pi * u))
        q = _tube(_spline([sp(a), ((sp(a)[0] + b[0]) / 2, (sp(a)[1] + b[1]) / 2 + 4), b], 4), [12, 13, 13, 12, 10, 9, 7, 5, 2])
        _stroke(c, q, 5, INK, 1, close=True)
        _fill(c, q, mix(DEEP, SLATE, 0.5 * (i % 2)))
    _stroke(c, out, 9, INK, 1, close=True)
    c.save()
    _path(c, out)
    c.clip()
    c.set_source_rgba(*WHITE[:3], 1)
    c.paint()
    c.set_source(_lin((-120, 0), (200, 0), [(0, SHADE, 0.75), (0.55, SHADE, 0.12), (0.8, SHADE, 0.0), (1, SHADE, 0.65)]))
    c.paint()
    _feathers(c, sp, _strokes("belly", 520, (-130, -900, 200, -70), (12, 26), seed), (hexc("#c9bfb6"), hexc("#ffffff")), 0.38)
    tx, ty = sp(THROAT)
    c.set_source(_rad(tx, ty, 10, 400, [(0, ORANGE, 1), (0.16, hexc("#f79c26"), 1), (0.34, YELLOW, 0.95), (0.62, hexc("#fcecae"), 0.65), (1, WHITE, 0)]))
    c.paint()
    _feathers(c, sp, _strokes("breast", 260, (20, -930, 195, -640), (12, 24), seed), (hexc("#e88d1c"), hexc("#fff0b8")), 0.30)
    # ---- the grey back
    edge = _spline(EDGE, 6)
    far = [(-60, 200), (-420, 200)] + [(-420 if i < 17 else -330, -20 * i) for i in range(1, 60)] + [(-40, -1200), (140, -1010)]
    back = [sp(p) for p in edge] + [sp(p) if p[1] < 0 else p for p in far]
    c.save()
    _path(c, back)
    nx, ny = sp((0, -935))
    c.set_source(_rad(nx, ny, 20, 760, [(0, hexc("#c3cad5"), 1), (0.22, SILVER, 1), (0.48, SLATE, 1), (0.8, DEEP, 1), (1, mix(DEEP, BLACK, 0.3), 1)]))
    c.fill_preserve()
    c.clip()
    _feathers(c, sp, _strokes("back", 1100, (-240, -1010, 130, -70), (11, 20), seed), (hexc("#dfe5ee"), BLACK, SLATE), 0.30, slant=-0.12)
    c.restore()
    e = [sp(p) for p in edge]                                 # the black line, thin at the throat, wide at the shoulder
    n = len(e)
    _fill(c, _tube(e, [lerp(2.5, 17, _smooth(i / (n * 0.36))) if i < n * 0.5 else lerp(17, 7, (i / n - 0.5) / 0.5) for i in range(n)]), BLACK, 0.96)
    # tail feathers
    for i in range(0 if swim else 9):
        u = i / 8
        _stroke(c, [sp(p) for p in _p([(lerp(214, 262, u), lerp(1120, 1190, u)), (lerp(72, 206, u), lerp(1228, 1256, u))])], 3, SLATE if i % 2 else BLACK, 0.7)
    # ---- the black head
    chin = ((260, -1180), (260, -950)) if sp.tuck < 0.05 else ((300, -1180), (230, -1010), (176, -985))      # folded: keep clear of the breast
    head = [sp(p) for p in _spline(COLLAR, 6)] + [sp(p) for p in ((-160, -1100), (0, -1180)) + chin]
    c.save()
    _path(c, head)
    hx, hy = sp((60, -1080))
    c.set_source(_rad(hx, hy, 6, 150, [(0, HEAD_L, 1), (0.45, hexc("#2f282d"), 1), (1, BLACK, 1)]))
    c.fill_preserve()
    c.clip()
    items = _strokes("head", 260, (-60, -1100, 180, -945), (9, 15), seed)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i, (x, y, dx, ln, tone, w) in enumerate(items):       # short feathers, swept back from the beak
        c.move_to(*sp((x, y)))
        c.line_to(*sp((x - ln, y + ln * (0.35 + dx))))
    c.set_source_rgba(*hexc("#857a80")[:3], 0.26)
    c.set_line_width(2.4)
    c.stroke()
    c.restore()
    pa = sp.path(PATCH, 6)
    a, b = sp(_p([(440, 306)])[0]), sp(_p([(500, 398)])[0])
    _path(c, pa)
    c.set_source(_lin(a, b, [(0, YELLOW, 1), (0.35, GOLD, 1), (1, ORANGE, 1)]))
    c.fill()
    c.save()
    _path(c, pa)
    c.clip()
    for (x, y, dx, ln, tone, w) in _strokes("patch", 46, (-22, -1042, 70, -950), (10, 16), seed):
        _stroke(c, [sp((x, y)), sp((x + 3, y + ln))], 2.2, hexc("#fff0b0") if tone > 0.5 else hexc("#d9780f"), 0.5)
    c.restore()
    c.restore()


def _xray(c, a, inside):
    """A soft-edged window into his belly."""
    cx, cy, rx, ry = STOMACH
    k = 0.6 + 0.4 * a
    c.push_group()
    ellipse(c, cx, cy, rx * k + 13, ry * k + 13)
    c.set_source_rgba(*hexc("#fff6da")[:3], 0.95)
    c.fill()
    ellipse(c, cx, cy, rx * k + 5, ry * k + 5)
    c.set_source_rgba(*GOLD[:3], 1)
    c.fill()
    c.save()
    ellipse(c, cx, cy, rx * k, ry * k)
    c.clip()
    inside(c)
    c.restore()
    c.pop_group_to_source()
    c.paint_with_alpha(clamp(a * 1.4))


def draw(c, st, x, y, s=1.0, bend=0.0, nod=0.42, gape=0.0, blink=0.0, look=(0.0, 0.0), lean=0.0, flip=0.0, breathe=0.0, walk=None, egg=0, fold=1.0, on_feet=None, belly=None,
         xray=1.0, mirror=False, swim=False, seed=0, shadow=True, egg_glow=0.0, egg_inside=None, egg_crack=0.0, tuck=0.0, food=None):
    sp = _Spine(bend, nod, breathe, tuck=tuck)
    c.save()
    c.translate(x, y)
    c.scale(-s if mirror else s, s)
    if shadow and not swim:
        st.shadow(c, 20, 14, 250, 30, 0.30)
    dy = 0.0
    f1 = f2 = (0.0, 0.0, 0.0)
    if walk is not None:
        ph = walk * TAU
        lean = lean + 0.055 * math.sin(ph)
        dy = -9 * abs(math.sin(ph))

        def step(p):
            u = (p / TAU) % 1.0
            if u < 0.5:                                       # on the ground, moving back under him
                return lerp(75, -75, u * 2), 0.0, 0.0
            k = (u - 0.5) * 2
            return lerp(-75, 75, _smooth(k)), -34 * math.sin(math.pi * k), 0.5 * math.sin(math.pi * k)
        f1, f2 = step(ph), step(ph + math.pi)
    if swim:
        for d in (18, 0):
            _foot(c, -34, -18 - d, 0.4 if d else 0.1, back=1.75)
        _flipper(c, sp, flip - 0.62, seed, dark=0.45)
    else:
        _foot(c, 44 + f2[0], -26 + f2[1], 0.45, f2[2])
        _foot(c, f1[0], f1[1], 0.0, f1[2])
    c.save()
    c.translate(0, dy - 30)
    c.rotate(lean)
    c.translate(0, 30)
    if egg or on_feet:
        _fold(c, fold, breathe, edge_only=True)
    _body(c, sp, seed, swim)
    _beak(c, sp, gape, food)
    _beak_root(c, sp)
    _eye(c, sp, blink, look)
    c.restore()
    if egg or on_feet:
        if egg:
            draw_egg(c, 108, -76, 1.0, -0.10, glow=egg_glow, inside=egg_inside, crack=egg_crack)
        c.save()
        c.translate(0, -30)
        c.rotate(lean)
        c.translate(0, 30)
        ca_, sa_ = math.cos(-0.10), math.sin(-0.10)
        _fold(c, fold, breathe, over=[(108 + 1.05 * (ax * ca_ - ay * sa_), -76 + 1.05 * (ax * sa_ + ay * ca_)) for ax, ay in egg_path()] if egg else None)
        c.restore()
        if on_feet:                                           # the chick stands out in front of the pale belly
            on_feet(c)
    c.save()
    c.translate(0, dy - 30)
    c.rotate(lean)
    c.translate(0, 30)
    if belly and xray > 0.01:
        _xray(c, xray, belly)
    _flipper(c, sp, flip + 0.012 * breathe, seed)
    c.restore()
    c.restore()


def _beak_root(c, sp):
    """Feathers of the face lie over the root of the beak."""
    q = sp.path(_p([(530, 262), (560, 252), (604, 245), (612, 252), (592, 268), (570, 284), (552, 296), (530, 300)]), 5)
    a, b = sp(_p([(536, 280)])[0]), sp(_p([(576, 268)])[0])
    _path(c, q)
    c.set_source(_lin(a, b, [(0, BLACK, 0), (1, BLACK, 1)]))
    c.fill()


def reach(target, turn, tuck=1.0):
    """The (bend, nod, tuck) that put his beak tip at `target` (body units) with the beak turned `turn` (2.0 = straight down)."""
    key = (round(target[0]), round(target[1]), round(turn, 2), round(tuck, 2))
    if key not in reach.cache:
        best = None
        lo, hi, tl, th = turn - 1.3, turn + 0.35, 0.0, tuck
        for _ in range(4):
            for i in range(13):
                for j in range(7):
                    be, tk = lerp(lo, hi, i / 12), lerp(tl, th, j / 6)
                    x, y = _Spine(be, turn - be, tuck=tk)(BEAK)
                    e = (x - target[0]) ** 2 + (y - target[1]) ** 2 + 60 * (turn - be) ** 2
                    if best is None or e < best[0]:
                        best = (e, be, turn - be, tk)
            w, v = (hi - lo) / 6, (th - tl) / 4
            lo, hi, tl, th = best[1] - w, best[1] + w, max(0.0, best[3] - v), min(1.4, best[3] + v)
            hi = min(hi, turn + 0.40)                         # the head never cocks far back on a bent neck: it kinks the nape
        reach.cache[key] = best[1:]
    return reach.cache[key]


reach.cache = {}


def world(x, y, s, p, bend=0.0, nod=0.42, lean=0.0, mirror=False):
    """A body point (BEAK, EYE, ...) in scene coordinates."""
    a, b = _Spine(bend, nod)(p)
    b += 30
    a, b = a * math.cos(lean) - b * math.sin(lean), a * math.sin(lean) + b * math.cos(lean) - 30
    return x + (-s if mirror else s) * a, y + s * b
