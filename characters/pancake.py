"""PANCAKE — the dromedary camel (Camelus dromedarius, female, modern day). Warm sandy coat, shaggier and browner on the hump,
shoulders, throat and the back of the neck, paler on face, belly and legs; long lashes, a soft split lip. Calm, dreamy,
never in a hurry.

Must-haves (checked against photos of standing and walking dromedaries):
  1. ONE hump in the middle of the back; the back falls away steeply behind it to a low, narrow rump.
  2. The neck leaves the chest LOW, dips, then rises in a deep U to a small head held level. It never goes straight up.
  3. Deep chest, belly tucked up high in front of the hind legs; the hind legs stand clear of the body right up to the hip.
  4. Long slim legs: knobbly knee low on the front leg (it folds the foot BACK), hock pointing BACK on the hind leg.
  5. Broad flat cushion feet with two toes and a small nail on each. Never a hoof.
  6. Face: domed forehead with a woolly tuft, small round ears far back, heavy lid with two rows of long lashes, slit
     nostrils that can close, a long split upper lip that hangs over the lower one.
  7. Thin tail ending in a tuft.
  8. She PACES: both legs on one side swing together (the hind one a touch earlier).

draw(c, st, x, y, s, ...) — side view facing right; (x, y) = the ground under her middle. Flip the context to face left.
pose: phase (walk cycle in turns; move her STRIDE * s per turn and the feet stay planted) or None = standing, settle (0 walking
      .. 1 standing square), down (0 head up .. 1 lips at the ground), turn (0 profile .. 1 looking at us), nod (radians, + = nose
      down), chew (chewing cycle in turns, or None), mouth (0..1 open), blink (0 open .. 1 shut), look, happy,
      ear / ear2 (-1 back .. 1 forward; near / far), tail (phase), swish (0..1), breathe (-1..1), sway, shadow, alpha
draw_head(c, st, x, y, s, ...) — the close-up; (x, y) = the middle of the skull, s = 1 is about 210 wide. Same face parameters.
to_world(x, y, s, p) — local point to world. head_world(x, y, s, p, down, turn, nod, phase, settle) — p is (x, y, z) in head space
(MOUTH, EYE, CROWN are ready points). foot_world(x, y, s, key, phase, settle): key "nh" "nf" "fh" "ff" (near / far, hind / fore).
TOP = top of the hump, HEAD_TOP = top of the raised head, REACH = how far the nose is in front of the middle (local units).
"""
import math

import cairo
import numpy as np

from characters.ziggy import Skin, _band, _fill, _poly, _pose_limb, _smooth
from engine.core import TAU, Palette, clamp, ease, hexc, lerp, mix, rng

NAME = "Pancake"
SPECIES = "dromedary camel"

COAT = Palette("#dcb483", "#f3dcb6", "#b0814f", "#4b2f18")
FAR = Palette(*(mix(q, hexc("#5a3a22"), 0.26) for q in (COAT.base, COAT.light, COAT.dark, COAT.line)))
WOOL = hexc("#b27b45")            # the shaggy parts
WOOL_D = hexc("#8a5a30")
PALE = hexc("#f2e0c1")
SKIN = hexc("#6b4a38")            # nostrils, lids, lips
LASH = hexc("#26160d")
LOCKS = (WOOL, mix(WOOL, WOOL_D, 0.6), mix(WOOL, COAT.base, 0.3), mix(WOOL, COAT.base, 0.6), mix(WOOL, COAT.light, 0.4))
SOLE = hexc("#8d6b4d")
SHADE = (0.30, 0.17, 0.08)

U = 0.70                          # the proportions below -> local units
STRIDE = 410.0                    # how far one full cycle (two steps) carries her
DUTY = 0.62
HL = 0.86                         # head units -> local units


def _p(x, y):
    return (x - 440) * U, (y - 915) * U


def _pp(pts):
    return [_p(*q) for q in pts]


TOP = _p(490, 34)[1]
HEAD_TOP = _p(0, -4)[1]
REACH = _p(1230, 0)[0]

# ---------------------------------------------------------------- the standing animal (withers -> rump, then along the belly)
BACK = _pp([(806, 272), (770, 232), (736, 192), (700, 154), (655, 130), (610, 112), (575, 86), (545, 56), (515, 38), (482, 34), (448, 46), (415, 78), (380, 118), (340, 152),
            (295, 176), (250, 199), (209, 236), (177, 278), (157, 326)])
UNDER = _pp([(152, 352), (170, 404), (215, 428), (268, 420), (320, 434), (375, 462), (440, 484), (510, 495), (580, 504), (640, 506), (692, 488), (738, 452),
             (764, 420), (800, 380), (815, 320)])
HIND_J = _pp([(212, 290), (256, 524), (174, 712), (178, 866), (226, 915)])
HIND = _pp([(250, 244), (274, 310), (286, 400), (293, 468), (288, 520), (264, 568), (232, 622), (209, 668), (203, 706), (200, 752), (195, 806), (194, 848),
            (190, 874), (167, 876), (159, 848), (163, 800), (159, 758), (146, 728), (137, 702), (147, 664), (164, 612), (170, 552), (164, 480), (154, 400),
            (149, 336), (172, 304), (206, 256)])
FORE_J = _pp([(676, 330), (644, 482), (661, 716), (670, 864), (718, 915)])
FORE = _pp([(742, 320), (728, 410), (706, 474), (692, 520), (684, 580), (679, 640), (680, 686), (691, 712), (688, 742), (680, 768), (681, 812), (685, 848),
            (682, 874), (659, 876), (653, 846), (655, 800), (650, 766), (637, 744), (632, 714), (635, 688), (633, 640), (626, 580), (614, 520), (602, 474),
            (598, 400), (612, 320)])
FOOT_X = {True: 178, False: 670}


def _foot_shape(x0):
    return _pp([(x0 - 9, 846), (x0 + 9, 846), (x0 + 19, 866), (x0 + 30, 878), (x0 + 45, 887), (x0 + 59, 896), (x0 + 65, 906), (x0 + 58, 915), (x0 + 20, 917), (x0 - 16, 916),
                (x0 - 27, 907), (x0 - 23, 890), (x0 - 17, 870)])


# the neck: (x, y, half width) from inside the shoulder to the skull, for down = 0, 0.5, 1
NECK = [[(690, 320, 118), (765, 338, 98), (855, 360, 79), (940, 330, 66), (990, 255, 56), (1014, 170, 48), (1030, 92, 42)],
        [(690, 320, 118), (768, 350, 98), (856, 392, 78), (946, 428, 63), (1028, 430, 54), (1100, 412, 48), (1166, 408, 42)],
        [(690, 320, 118), (762, 372, 98), (824, 448, 78), (878, 540, 63), (912, 604, 54), (936, 662, 48), (954, 712, 42)]]
HEAD_AT = [(1046, 72, 0.10), (1190, 428, 0.62), (968, 738, 1.06)]


def _tri(k, a, b, c):
    """Through a, b, c at k = 0, 0.5, 1."""
    return a * (1 - k) * (1 - 2 * k) + 4 * b * k * (1 - k) + c * k * (2 * k - 1)


def to_world(x, y, s, p):
    return x + p[0] * s, y + p[1] * s


# ---------------------------------------------------------------- the head: rings along the skull, so it can really turn
# (x forward, top, bottom, half width); y is down, z is towards us in profile
UP = [(-56, -18, 18, 14), (-47, -40, 36, 32), (-30, -54, 43, 42), (-8, -61, 45, 46), (14, -60, 42, 46), (34, -50, 35, 41), (54, -39, 26, 34),
      (74, -33, 20, 30), (94, -31, 18, 29), (112, -31, 22, 31), (128, -28, 28, 34), (142, -19, 34, 32), (152, -5, 36, 23), (158, 12, 30, 9)]
LOW = [(-24, 10, 44, 30), (10, 12, 49, 33), (40, 14, 45, 28), (70, 8, 40, 24), (95, 4, 39, 24), (115, 4, 43, 27), (130, 6, 48, 27), (139, 8, 47, 23), (146, 16, 42, 13)]
LIP = [(80, 14), (92, 18), (106, 21), (120, 25), (134, 29), (146, 30), (153, 26)]
EYE = (25, -19, 43)
MOUTH = (152, 30, 0)
CROWN = (-8, -62, 0)
ER = 14.5


def _rings(rows, n=5):
    """Catmull-Rom between the rows."""
    out = []
    m = len(rows)
    for i in range(m - 1):
        p0, p1, p2, p3 = rows[max(0, i - 1)], rows[i], rows[i + 1], rows[min(m - 1, i + 2)]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[j] + (p2[j] - p0[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t3) for j in range(4)))
    out.append(tuple(rows[-1]))
    return np.array(out)


_ANG = np.linspace(0, TAU, 33)
_DIRS = np.linspace(0, TAU, 132, endpoint=False)
_UPR, _LOWR = _rings(UP), _rings(LOW)


def _mesh(R):
    """(rings, angles, 3) points of a ringed solid."""
    cy, h = (R[:, 1] + R[:, 2]) / 2, (R[:, 2] - R[:, 1]) / 2
    X = np.repeat(R[:, :1], len(_ANG), 1)
    return np.stack([X, cy[:, None] + h[:, None] * np.sin(_ANG), R[:, 3:4] * np.cos(_ANG)], -1)


_UPM, _LOWM = _mesh(_UPR), _mesh(_LOWR)


def _ring_at(x, R=_UPR):
    i = int(np.clip(np.searchsorted(R[:, 0], x), 1, len(R) - 1))
    f = clamp((x - R[i - 1, 0]) / max(1e-6, R[i, 0] - R[i - 1, 0]))
    return tuple(lerp(float(R[i - 1, j]), float(R[i, j]), f) for j in (1, 2, 3))


def _side(x, y, R=_UPR):
    """z of the near surface at (x, y)."""
    t, b, w = _ring_at(x, R)
    v = (y - (t + b) / 2) / max(1e-6, (b - t) / 2)
    return w * math.sqrt(max(0.0, 1 - v * v))


class Head:
    """Projects head space (x, y, z) to local units round the middle of the skull."""

    def __init__(self, turn=0.0, ang=0.0):
        psi = turn * math.pi / 2
        self.cs, self.sn = math.cos(psi), math.sin(psi)
        k = self.cs ** 2
        self.roll, self.pitch = ang * k, (ang + 0.30) * (1 - k)      # in profile a nod turns the picture, from the front it foreshortens
        self.cp, self.sp = math.cos(self.pitch), math.sin(self.pitch)
        self.cr, self.sr = math.cos(self.roll), math.sin(self.roll)

    def arr(self, m):
        x, y, z = m[..., 0], m[..., 1], m[..., 2]
        x, y = x * self.cp - y * self.sp, x * self.sp + y * self.cp
        X, Z = x * self.cs - z * self.sn, x * self.sn + z * self.cs
        k = 1 + Z / 900
        X, Y = X * k, y * k
        return np.stack([X * self.cr - Y * self.sr, X * self.sr + Y * self.cr], -1)

    def __call__(self, x, y, z=0.0):
        q = self.arr(np.array([x, y, z], float))
        return float(q[0]), float(q[1])

    def facing(self, nx, ny, nz):
        """How much a surface with this normal looks at us (1 = straight)."""
        return (nx * self.cp - ny * self.sp) * self.sn + nz * self.cs

    def outline(self, mesh, mid):
        """The silhouette of a mesh, as seen from `mid` (a point inside it)."""
        P = self.arr(mesh)
        ox, oy = self(*mid)
        P = P - np.array([ox, oy])
        a = np.concatenate([P[:-1].reshape(-1, 2), P[:, :-1].reshape(-1, 2)])
        b = np.concatenate([P[1:].reshape(-1, 2), P[:, 1:].reshape(-1, 2)])
        e = b - a
        dx, dy = np.cos(_DIRS)[:, None], np.sin(_DIRS)[:, None]
        den = dx * e[:, 1] - dy * e[:, 0]
        den = np.where(np.abs(den) < 1e-9, 1e-9, den)
        r = (a[:, 0] * e[:, 1] - a[:, 1] * e[:, 0]) / den
        u = (a[:, 0] * dy - a[:, 1] * dx) / den
        r = np.where((u >= -1e-6) & (u <= 1 + 1e-6) & (r > 0), r, 0).max(1)
        r = (np.roll(r, 1) + 2 * r + np.roll(r, -1)) / 4
        return [(float(ox + q * math.cos(t)), float(oy + q * math.sin(t))) for q, t in zip(r, _DIRS)]


# ---------------------------------------------------------------- brushes
_cache = {}


def _glow(c, x, y, r, col, a, ky=1.0, rot=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(1, ky)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, r)
    g.add_color_stop_rgba(0, col[0], col[1], col[2], a)
    g.add_color_stop_rgba(0.55, col[0], col[1], col[2], a * 0.55)
    g.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
    c.set_source(g)
    c.arc(0, 0, r, 0, TAU)
    c.fill()
    c.restore()


def _lock(c, x, y, a, ln, w, bend, col, al):
    """One tapering lock of hair from (x, y) along angle a, its tip bent sideways."""
    ca, sa = math.cos(a), math.sin(a)
    mx, my = x + ca * ln * 0.55 - sa * bend * 0.35, y + sa * ln * 0.55 + ca * bend * 0.35
    c.move_to(x - sa * w, y + ca * w)
    c.curve_to(mx - sa * w, my + ca * w, mx, my, x + ca * ln - sa * bend, y + sa * ln + ca * bend)
    c.curve_to(mx, my, mx + sa * w, my - ca * w, x + sa * w, y - ca * w)
    c.close_path()
    c.set_source_rgba(col[0], col[1], col[2], al)
    c.fill()


def _ink(c, pts, w, col, a=1.0):
    """A smooth pen stroke through pts, thinner at both ends."""
    _fill(c, _poly(_band(_smooth(pts), lambda t: w * 0.5 * (0.35 + 0.65 * math.sin(math.pi * (0.06 + 0.88 * t)) ** 0.6))), col, a)


def _union(c, st, parts, pal, cx, cy, r, seed, alpha=1.0, ink=50):
    """Style.silhouette with a line that stays thin on a big body: fill scaled by r, line by ink."""
    c.push_group()
    c.push_group()
    for p in parts:
        _fill(c, p, (1, 1, 1))
    mask = c.pop_group()
    c.push_group()
    for i, p in enumerate(parts):
        if st.name != "illustrated":
            st.outline(c, p, pal, cx, cy, ink, seed + i, 1.0, k=2.0)
            continue
        for dx, dy in ((0, 0), (0.7, 1.1)):                 # one unbroken pen line, a little heavier on the lower right
            c.save()
            c.translate(dx, dy)
            p(c)
            c.restore()
            c.set_source_rgba(*st.ink[:3], 0.95)
            c.set_line_width(ink * 0.092)
            c.stroke()
    c.save()
    c.set_operator(cairo.OPERATOR_DEST_OUT)
    c.set_source_rgba(0, 0, 0, 1)
    c.mask(mask)
    c.restore()
    c.pop_group_to_source()
    c.paint()
    c.push_group()
    st.fill_only(c, lambda cc: cc.rectangle(cx - 3 * r, cy - 3 * r, 6 * r, 6 * r), pal, cx, cy, r, seed, 1.0)
    c.set_source(c.pop_group())
    c.mask(mask)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)


def _fringe(c, pts, size, seed, step, side, lean, cols, line=COAT.line, wild=0.22):
    """Shaggy hair growing over an edge: first every lock in ink, then every lock in coat colours, so the tips share one thin outline.
    size(u) = length (0 = none); side 1 / -1: grows to the left / right of the path; lean: 0 straight out .. +-1 along it."""
    d = [0.0]
    for p, q in zip(pts, pts[1:]):
        d.append(d[-1] + math.dist(p, q))
    r = rng(seed)
    locks = []
    for row in range(4):                                    # an outer row with ink, then shorter ones that melt into the coat
        s = r.uniform(0, step)
        while s < d[-1]:
            j = min(len(d) - 2, int(np.searchsorted(d, s, side="right")) - 1)
            f = (s - d[j]) / max(1e-6, d[j + 1] - d[j])
            (x0, y0), (x1, y1) = pts[j], pts[j + 1]
            n = math.dist(pts[j], pts[j + 1]) or 1
            tx, ty = (x1 - x0) / n, (y1 - y0) / n
            g = size(s / d[-1])
            if g > 2:
                nx, ny = ty * side, -tx * side
                a = math.atan2(ny * (1 - abs(lean)) + ty * lean, nx * (1 - abs(lean)) + tx * lean) + r.uniform(-wild, wild)
                inset = g * (0.30 if row == 0 else r.uniform(0.35, 0.8) if row == 1 else r.uniform(0.7, 1.7))
                locks.append((row, lerp(x0, x1, f) - nx * inset, lerp(y0, y1, f) - ny * inset, a, g * (1.30 if row == 0 else 1.0) * r.uniform(0.7, 1.3),
                              0.085 * g + 1.1, g * r.uniform(-0.28, 0.28), cols[int(r.random() * len(cols))], clamp((g - 2) / 5)))
            s += step * r.uniform(0.6, 1.4)
    for row, x, y, a, ln, w, b, _, k in locks:              # (the ink starts further out, so no roots show on the coat)
        if row == 0:
            _lock(c, x + math.cos(a) * ln * 0.3, y + math.sin(a) * ln * 0.3, a, ln * 0.7 + 3.0 * k, w + 0.9, b, line, 0.95 * k)
    for row, x, y, a, ln, w, b, col, k in sorted(locks, key=lambda q: -q[0]):
        _lock(c, x, y, a, ln, w, b, col, (1.0 if row == 0 else 0.8 if row == 1 else 0.5) * (0.4 + 0.6 * k))


def _masked(c, parts, paint):
    """Run paint() and keep only what lies inside the union of parts."""
    c.save()
    c.push_group()
    paint()
    marks = c.pop_group()
    c.push_group()
    for p in parts:
        _fill(c, p, (1, 1, 1))
    mask = c.pop_group()
    c.set_source(marks)
    c.mask(mask)
    c.restore()


# ---------------------------------------------------------------- face
def _head_hairs(n):
    """(x, y, z, length, kind) on both sides of the skull, made once."""
    if n not in _cache:
        r = rng(3301)
        out = []
        while len(out) < n:
            x = r.uniform(-50, 128)
            t, b, _ = _ring_at(x)
            y = lerp(t + 3, b - 2, r.random())
            if math.hypot(x - EYE[0], y - EYE[1]) < 22:
                continue
            out.append((x, y, _side(x, y) * (1 if r.random() < 0.62 else -1), r.uniform(0.7, 1.2), r.random()))
        _cache[n] = out
    return _cache[n]


def _ear(c, st, H, side, e, pal):
    """A small round-tipped ear far back on the head."""
    bx, by = H(-36, -40, 30 * side)
    tip = H(-52 + 16 * e, -84 + 16 * max(0.0, -e), 44 * side)
    a = math.atan2(tip[1] - by, tip[0] - bx) + math.pi / 2
    L = 36
    w = 13 * clamp(0.62 + 0.38 * abs(H.facing(0.45, 0, 0.9 * side)), 0.5, 1)
    c.save()
    c.translate(bx, by)
    c.rotate(a)
    path = _poly(_smooth([(-5, 3), (-w, -L * 0.30), (-w * 1.04, -L * 0.66), (-w * 0.42, -L * 0.97), (w * 0.42, -L * 0.97), (w * 1.0, -L * 0.64),
                          (w * 0.92, -L * 0.26), (5, 3)], closed=True))
    _fill(c, path, pal.base)
    st.part(c, path, pal, 0, -L * 0.5, 26, seed=3311 + side)
    if H.facing(0.6, 0, 0.8 * side) > 0.05:
        c.save()
        path(c)
        c.clip()
        _fill(c, _poly(_smooth([(-3, 4), (-w * 0.56, -L * 0.34), (-w * 0.50, -L * 0.70), (0, -L * 0.88), (w * 0.60, -L * 0.62), (w * 0.5, -L * 0.28), (4, 4)],
                               closed=True)), hexc("#7d5640"), 0.85)
        for i in range(9):                                  # pale hairs fill the hollow
            _lock(c, -7 + i * 1.9, 2, -math.pi / 2 + (i - 4) * 0.07, L * (0.46 + 0.10 * (i % 3)), 1.5, 2, PALE, 0.85)
        c.restore()
    c.restore()


def _eye(c, st, H, side, blink, look, detail):
    f = H.facing(0.50, 0, 0.87 * side)
    if f < 0.10:
        return
    ex, ey = H(EYE[0] + 6 * max(0.0, H.sn), EYE[1], (EYE[2] - 7 * max(0.0, H.sn)) * side)
    fw = side                                               # the far eye's front corner points the other way
    er, k = ER, ease(blink)
    c.save()
    c.translate(ex, ey)
    c.rotate(H.roll * 0.9)
    c.scale(clamp(0.45 + 0.63 * f, 0.4, 1.0) * fw * clamp((f - 0.10) / 0.15, 0.3, 1), 1)
    if blink < 0.85:
        _fill(c, _poly(_smooth([(-er * 1.35, er * 0.02), (-er * 0.85, -er * 0.82), (er * 0.10, -er * 1.10), (er * 1.0, -er * 0.62), (er * 1.45, er * 0.34),
                                (er * 0.75, er * 0.92), (-er * 0.35, er * 0.92)], closed=True)), LASH)
        c.save()
        c.scale(fw, 1)                                      # catchlights stay on the same side in both eyes
        st.eye(c, 0.8 * fw, 0, er, 1.0, look, iris=hexc("#5a3720") if detail or st.realistic else None)
        c.arc(er * 0.36, er * 0.40, er * 0.15, 0, TAU)
        c.set_source_rgba(1, 1, 1, 0.75)
        c.fill()
        c.restore()
    # the heavy upper lid: covers the top of the eye, comes down for a blink
    lid = _smooth([(-er * 1.42, er * 0.06), (-er * 0.70, lerp(-er * 0.62, er * 0.50, k)), (er * 0.20, lerp(-er * 0.68, er * 0.74, k)),
                   (er * 0.95, lerp(-er * 0.34, er * 0.62, k)), (er * 1.45, er * 0.36)])
    top = _smooth([(er * 1.45, er * 0.36), (er * 1.15, -er * 0.72), (er * 0.15, -er * 1.28), (-er * 0.95, -er * 0.98), (-er * 1.42, er * 0.06)])
    if blink < 0.85:                                        # (shut, it is just the soft skin round the eye and the lash line)
        c.save()
        _poly(lid + top)(c)
        c.clip()
        c.set_source_rgba(*mix(COAT.base, SKIN, 0.16)[:3], 1)
        c.paint()
        _glow(c, 0, -er * 0.3, er * 1.3, PALE, 0.45, 0.6)
        c.restore()
    _ink(c, top[::8] + top[-1:], 1.8, COAT.line, lerp(0.55, 0.30, k))
    _ink(c, lid[::8], 4.0, LASH, 1.0)
    for ln, lw, n in ((1.02, 1.5, 8), (0.70, 1.2, 6)):      # two rows of long lashes, longest at the front
        for i in range(n):
            u = lerp(0.16, 0.97, i / (n - 1))
            lx, ly = lid[int(u * (len(lid) - 1))]
            a = lerp(-2.15, -0.30, u) if k < 0.5 else lerp(2.0, 0.70, u)
            _lock(c, lx, ly, a, er * ln * (0.62 + 0.55 * u), lw, er * 0.16 * (1 if k < 0.5 else -1), LASH, 0.95)
    _ink(c, [(-er * 0.95, er * 0.95), (er * 0.1, er * 1.22), (er * 1.0, er * 0.98)], 1.7, COAT.line, 0.35)       # fold below
    c.restore()


def _jaw_move(chew, mouth):
    """(sideways, down) of the lower jaw: it swings out to one side and grinds back across."""
    if chew is None:
        return 0.0, 9 * mouth
    t = TAU * chew
    return 9.0 * math.sin(t), 9 * mouth + 4.6 * (0.5 - 0.5 * math.cos(t + 0.5))


def _head_parts(H, chew, mouth):
    """(upper outline, lower jaw outline, sideways, down) in head units."""
    jz, jd = _jaw_move(chew, mouth)
    low = _LOWM.copy()
    f = np.clip((low[..., 0] + 24) / 120, 0, 1.2)
    low[..., 1] += jd * f
    low[..., 2] += jz * f
    low[..., 0] += 0.22 * jz * f                            # from the side the swing reads as a small slide
    return H.outline(_UPM, (46, -2, 0)), H.outline(low, (56, 27, 0)), jz, jd


def _face(c, st, H, up, lo, jz, jd, blink, look, happy, detail):
    """Everything on the head (the context already sits at the skull, in head units)."""
    def coat():
        # pale cheeks and muzzle, warm crown, shade under the jaw
        for (x, y, z), r, col, a, ky in (((6, 14, _side(6, 14)), 62, PALE, 0.75, 1), ((112, 4, 12), 58, PALE, 0.85, 1), ((66, 4, 20), 44, PALE, 0.5, 1),
                                         ((-14, -60, 0), 54, WOOL, 0.62, 0.8), ((150, 6, 0), 26, SKIN, 0.26, 1), ((20, 58, 10), 66, COAT.dark, 0.45, 0.5),
                                         ((58, -18, _side(58, -18)), 26, COAT.dark, 0.20, 0.7)):
            _glow(c, *H(x, y, z), r, col, a, ky)
        for side in (-1, 1):                                # dark skin round the eyes and nostrils
            if H.facing(0.50, 0, 0.87 * side) > 0.05:
                _glow(c, *H(EYE[0], EYE[1], EYE[2] * side), ER * 2.1, SKIN, lerp(0.50, 0.14, blink), 0.80)
            if H.facing(0.62, 0, 0.78 * side) > 0.05:
                _glow(c, *H(140, -8, _side(140, -8) * side), 17, SKIN, 0.50)
        for x, y, z, ln, kd in _head_hairs(620 if detail else 230):
            if H.facing((x - 40) / 260, 0, z / 46) < 0.05:
                continue
            a, b = H(x, y, z), H(x - 13 * ln, y + (4 if y > -10 else -1) * ln, z)
            d = math.dist(a, b)
            if d < 2.5:
                b, d = (a[0], a[1] - 5 * ln), 5 * ln
            _lock(c, *a, math.atan2(b[1] - a[1], b[0] - a[0]), d, 0.7 if detail else 0.8, 1.0, COAT.dark if kd < 0.45 else COAT.light if kd < 0.85 else WOOL, 0.40)
    _masked(c, (_poly(up), _poly(lo)), coat)

    back = -1 if H.sn < 0.9 else 0
    for side in (-1, 1):                                    # mouth: the upper lip's edge on each side, a dark gap when it is open
        if H.facing(0.30, 0, 0.95 * side) < 0.06:
            continue
        pts, gap = [], []
        for i, (x, y) in enumerate(LIP):
            u = i / (len(LIP) - 1)
            nx = 0.85 * clamp((x - 100) / 45)
            if H.facing(nx, 0, math.sqrt(1 - nx * nx) * side) < lerp(0.12, 0.62, max(0.0, H.sn) ** 4):
                continue                                    # round the corner of the muzzle
            z = _side(x, min(y, _ring_at(x)[1] - 12)) * side * (1 - 0.25 * u * u)
            yy = y - 6 * happy * (1 - u) ** 2 - 20 * happy * max(0.0, H.sn) ** 4 * clamp(abs(z) / 24) ** 2
            pts.append(H(x, yy, z))
            gap.append(H(x - 2 * u, yy + jd * 0.80 * min(1, 0.25 + u), z + jz * 0.8))
        pts.append(H(156, 23, 0))
        gap.append(H(153, 23 + jd * 0.8, jz * 0.7))
        s1, s2 = _smooth(pts), _smooth(gap)
        if jd > 0.8:
            _fill(c, _poly(s1 + s2[::-1]), hexc("#4a2722"))
        _ink(c, pts, 3.2, SKIN, 0.95)
        if st.faces and H.facing(0, 0, side) > 0.2:         # soft corner of the mouth
            (qx, qy), o = pts[0], back or side * -1
            _ink(c, [(qx + 4 * o, qy - 5), (qx + 5 * o, qy + 1), (qx, qy)], 2.2, SKIN, 0.6)
    # the split in the upper lip, from between the nostrils to its edge
    _ink(c, [H(x, y, 0) for x, y in ((149, -8), (156, 5), (159, 15), (156.5, 24))], 2.4, SKIN, 0.75 if H.sn > 0.15 else 0.45)
    if H.sn < 0.6:                                          # in profile: a soft line where the lip is folded
        _ink(c, [H(x, y, _side(x, y)) for x, y in ((147, 8), (142, 19), (140, 31))], 1.8, SKIN, 0.35)
    for side in (-1, 1):                                    # slit nostrils, slanting down towards the front
        if H.facing(0.62, 0, 0.78 * side) < 0.08:
            continue
        n = [H(x, y, _side(x, y) * side * (0.94 - k * max(0.0, H.sn))) for x, y, k in ((125, -19, 0.10), (133, -18, 0.20), (141, -11, 0.36), (147, -3, 0.50))]
        _fill(c, _poly(_band(_smooth(n), lambda t: 0.6 + 3.1 * math.sin(math.pi * t) ** 0.8)), hexc("#2c1812"))
        _ink(c, [(a, b - 4.6) for a, b in n], 1.8, PALE, 0.6)
        _ink(c, [(a - 1, b + 5.2) for a, b in n[1:]], 1.6, SKIN, 0.4)
    if H.sn < 0.8:                                          # cheek
        _ink(c, [H(x, y, _side(x, y)) for x, y in ((-30, 14), (-22, 33), (0, 42), (26, 40))], 2.0, COAT.line, 0.30)
    for i in range(9 if detail else 5):                     # whiskers
        x = lerp(104, 144, i / (8 if detail else 4))
        _lock(c, *H(x, 27, _side(x, 24)), 1.5 - 0.1 * (i % 3) - 0.4 * H.cs, 13, 0.7, 2, COAT.line, 0.55)
    if st.faces:
        for side in (-1, 1):
            if H.facing(0.35, 0, 0.93 * side) > 0.1:
                k = max(0.0, H.sn)
                st.blush(c, *H(46, 12, _side(46, 12) * side * (1 - 0.30 * k)), 12 - 4 * k, 0.28)
    _eye(c, st, H, -1, blink, look, detail)
    _eye(c, st, H, 1, blink, look, detail)


def _tuft(c, H, detail, sway):
    """The woolly cap between the ears."""
    r = rng(3340)
    for i in range(120 if detail else 60):
        x, z = r.uniform(-44, 24), r.uniform(-1, 1)
        z *= 30 * math.sqrt(max(0, 1 - ((x + 10) / 40) ** 2))
        y = -57 + 0.010 * z * z + 0.006 * (x + 4) ** 2
        p, q = H(x, y, z), H(x + 5, y - 8, z * 1.3)
        a = math.atan2(q[1] - p[1], q[0] - p[0]) + r.uniform(-0.6, 0.6) + 0.06 * math.sin(sway + i)
        _lock(c, *p, a, r.uniform(8, 15), 2.2, r.uniform(-5, 5), (WOOL, WOOL_D, COAT.dark, COAT.base)[i % 4], 0.9)
    if H.sn < 0.75:                                         # hair over the foot of the near ear
        bx, by = H(-37, -38, 31)
        for i in range(70):
            _lock(c, bx + r.uniform(-9, 9), by + r.uniform(-11, 3), r.uniform(1.3, 2.7), r.uniform(9, 15), 2.3, r.uniform(-3, 3),
                  (COAT.base, mix(COAT.base, WOOL, 0.5), COAT.light, COAT.base)[i % 4], 0.9)


def _head(c, st, H, parts, blink, look, happy, detail, sway, ear, seed):
    """The head over the neck: its outline shows only where it is turned; in profile it flows into the neck."""
    up, lo, jz, jd = parts
    paths = [_poly(up), _poly(lo)]
    a = clamp((H.sn - 0.10) / 0.45)
    if H.sn > 0.75:
        _ear(c, st, H, 1, ear, COAT)
    for p in paths:
        _fill(c, p, mix(COAT.base, COAT.light, 0.10))
    if a > 0:
        _union(c, st, paths, COAT, 40, 0, 110, seed, a)
    _face(c, st, H, up, lo, jz, jd, blink, look, happy, detail)
    if H.sn > 0.75:                                         # facing us, the ears stand behind the crown
        _tuft(c, H, detail, sway)
        return
    _ear(c, st, H, 1, ear, COAT)
    _tuft(c, H, detail, sway)


# ---------------------------------------------------------------- gait
PHASES = {"nh": 0.0, "nf": 0.06, "fh": 0.5, "ff": 0.56}     # pace: same-side pair together, the hind foot a touch earlier
STAND = {"nh": -14, "nf": -8, "fh": 40, "ff": 34}


def _step(ph, hind):
    """(dx, dy, pitch) of the toes at phase ph: planted and sliding back, then peeled off, folded and swung on."""
    A = STRIDE * DUTY / 2
    ph %= 1.0
    if ph < DUTY:
        u = ph / DUTY
        return A * (1 - 2 * u), 0.0, 0.55 * ease(clamp((u - 0.76) / 0.24))
    u = (ph - DUTY) / (1 - DUTY)
    x = -A + 2 * A * lerp(0.5 - 0.5 * math.cos(math.pi * u), u, 0.16)
    fold = 1.0 if hind else 1.15
    if u < 0.32:
        pitch = lerp(0.55, fold, ease(u / 0.32))
    elif u < 0.88:
        pitch = lerp(fold, -0.10, ease((u - 0.32) / 0.56))
    else:
        pitch = lerp(-0.10, 0.0, (u - 0.88) / 0.12)
    return x, -(34 if hind else 44) * math.sin(math.pi * u) ** 1.2, pitch


def _feet(phase, settle):
    out = {}
    for i, (k, sx) in enumerate(STAND.items()):
        f = (sx, 0.0, 0.0)
        if phase is not None:
            f = _step(phase - PHASES[k], k[1] == "h")
            if settle > 0:
                u = ease(clamp(settle * 1.9 - 0.3 * i))
                f = (lerp(f[0], sx, u), lerp(f[1], 0, u) - 12 * math.sin(math.pi * u) * min(1, abs(f[0] - sx) / 30), f[2] * (1 - u))
        out[k] = f
    return out


def _neck_pose(down, phase, settle, nod):
    """(neck rows, (head x, head y, angle), body bob). Walking, the body sinks when the weight changes sides and the head glides."""
    bob = dx = dy = dn = 0.0
    if phase is not None:
        m, w = 1 - settle, 2 * TAU * phase
        bob, dx, dy, dn = m * 8 * (0.5 + 0.5 * math.cos(w - 0.3)), m * 12 * math.sin(w - 0.6), m * 7 * math.cos(w - 1.4), m * 0.05 * math.sin(w - 1.0)
    k = clamp(down)
    line = []
    for i, (a, b, d) in enumerate(zip(*NECK)):
        x, y, w = (_tri(k, a[j], b[j], d[j]) for j in range(3))
        u = (i / 6) ** 1.5
        x, y = _p(x, y)
        line.append((x + dx * u, y + bob * (1 - 0.6 * u) + dy * u, w * U))
    x, y, a = (_tri(k, *(h[j] for h in HEAD_AT)) for j in range(3))
    x, y = _p(x, y)
    return line, (x + dx, y + bob * 0.4 + dy, a + dn + nod), bob


def head_world(x, y, s, p=MOUTH, down=0.0, turn=0.0, nod=0.0, phase=None, settle=0.0):
    _, (hx, hy, ha), _ = _neck_pose(down, phase, settle, nod)
    qx, qy = Head(turn, ha)(*p)
    return x + (hx + qx * HL) * s, y + (hy + qy * HL) * s


def foot_world(x, y, s, key="nf", phase=None, settle=0.0):
    J = HIND_J if key[1] == "h" else FORE_J
    dx, dy, _ = _feet(phase, settle)[key]
    return x + (J[4][0] + dx) * s, y + (J[4][1] + dy) * s


# ---------------------------------------------------------------- coat, made once in the standing pose
def _cross(poly, y):
    return sorted(x0 + (x1 - x0) * (y - y0) / (y1 - y0) for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]) if (y0 - y) * (y1 - y) < 0)


def _art():
    if "art" not in _cache:
        r = rng(3350)
        back = _smooth(BACK, n=6)
        xs, ys = [q[0] for q in back[::-1]], [q[1] for q in back[::-1]]
        hairs = []
        for _ in range(2300):
            x, v = r.uniform(-196, 222), r.random() ** 1.25
            y0 = float(np.interp(x, xs, ys))
            if x > 120 + 102 * r.random() ** 0.5:            # thins out where the neck begins
                continue
            hairs.append((x, y0 + 4 + v * (-292 - y0), r.uniform(0.7, 1.3), r.random(), v))
        hairs.sort(key=lambda h: -h[1])                     # like thatch: the upper locks lie over the lower ones
        neck = sorted(((r.uniform(0.09, 0.97), r.uniform(-0.96, 0.96), r.uniform(0.7, 1.3), r.random()) for _ in range(1000)), key=lambda h: -h[0])
        legs = {}
        for hind, pts in ((True, HIND), (False, FORE)):
            out, L = _smooth(pts, closed=True, n=6), []
            y0 = min(q[1] for q in out)
            while len(L) < 260:
                y = r.uniform(y0 + 30, -44)
                a, *_, b = _cross(out, y)
                L.append((r.uniform(a + 2, b - 2), y, r.uniform(0.7, 1.3), r.random()))
            legs[hind] = (out, L)
        _cache["art"] = (back, hairs, neck, legs)
    return _cache["art"]


def _wool(x, v):
    """How shaggy the coat is at x, v (0 back .. 1 belly): the hump and the shoulder cape."""
    return clamp(max(math.exp(-((x - 36) / 105) ** 2) * clamp(1.15 - 1.5 * v), math.exp(-((x - 178) / 62) ** 2) * clamp(1.3 - 1.25 * v)))


def _tail(c, st, phase, swish, bob):
    x, y = _p(170, 318)
    N, L = 14, 196
    pts = [(x + 10, y + bob)]
    for i in range(1, N + 1):
        u = i / N
        a = math.pi / 2 + 1.05 * (1 - u) ** 2.2 + 0.10 + (0.07 + 0.55 * swish) * math.sin(phase - 1.5 * u) * (0.25 + u)
        px, py = pts[-1]
        pts.append((px + math.cos(a) * L / N, py + math.sin(a) * L / N))
    sm = _smooth(pts, n=4)
    path = _poly(_band(sm[:int(len(sm) * 0.72)], lambda t: lerp(10, 5.0, t)))
    _fill(c, path, COAT.base)
    st.part(c, path, COAT, *pts[4], 50, seed=3360)
    r = rng(3361)
    tx, ty = sm[-1]
    locks = []
    for k in range(34):                                     # the tuft: long hairs leaving the last third
        i = int(r.uniform(0.50, 0.80) * (len(sm) - 2))
        (x0, y0), (x1, y1) = sm[i], sm[i + 1]
        a = lerp(math.atan2(y1 - y0, x1 - x0), math.atan2(ty - y0, tx - x0), 0.6) + r.uniform(-0.17, 0.17)
        locks.append((x0 + r.uniform(-3, 3), y0, a, math.dist((x0, y0), (tx, ty)) * r.uniform(0.75, 1.12), 3.2, r.uniform(-5, 5), (WOOL_D, hexc("#6b4426"), WOOL)[k % 3]))
    for px, py, a, ln, w, b, _ in locks:
        _lock(c, px, py, a, ln + 3, w + 1.6, b, COAT.line, 0.95)
    for px, py, a, ln, w, b, col in locks:
        _lock(c, px, py, a, ln, w, b, col, 1.0)


def _leg_coat(c, leg, far):
    sk, out, foot, hairs = leg
    c.save()
    c.push_group()
    (ax, ay), (bx, by) = sk.P[2], sk.P[4]
    k = 0.6 if far else 1.0
    _glow(c, ax, ay, 70, PALE, 0.45 * k)                    # pale lower legs
    _glow(c, (ax + bx) / 2, (ay + by) / 2, 66, PALE, 0.55 * k)
    if far:
        y1 = _p(0, 505)[1]
        g = cairo.LinearGradient(0, y1 - 70, 0, y1 + 90)    # shade under the body
        g.add_color_stop_rgba(0, 0.16, 0.09, 0.04, 0.50)
        g.add_color_stop_rgba(1, 0.16, 0.09, 0.04, 0.0)
        c.set_source(g)
        c.paint()
    g = c.pop_group()
    c.push_group()
    _fill(c, _poly(out), (1, 1, 1))
    _fill(c, _poly(foot), (1, 1, 1))
    m = c.pop_group()
    c.set_source(g)
    c.mask(m)
    c.restore()
    for x, y, ln, kd in hairs:
        p, q = sk((x, y)), sk((x - 1.5, y + 11 * ln))
        _lock(c, *p, math.atan2(q[1] - p[1], q[0] - p[0]), 13 * ln, 0.8, 1.5, COAT.dark if kd < 0.5 else COAT.light, 0.38 if y > -290 else 0.30)


def _foot_marks(c, st, leg, hind, far):
    sk, _, foot, _ = leg
    x0 = FOOT_X[hind]

    def q(px, py):
        return sk.bone(3, _p(px, py))
    c.save()
    _poly(foot)(c)
    c.clip()
    _fill(c, _poly([q(x0 - 40, 909), q(x0 + 80, 909), q(x0 + 80, 930), q(x0 - 40, 930)]), SOLE, 0.80)        # the soft sole
    c.restore()
    _ink(c, [q(x0 + 31, 884), q(x0 + 37, 896), q(x0 + 36, 911)], 1.8, COAT.line, 0.60)            # between the two toes
    for dx, w in ((59, 1.0), (30, 0.8)):                                                                     # a small nail on each toe
        n = [q(x0 + dx - 6 * w, 896), q(x0 + dx + 2, 899), q(x0 + dx + 5, 907), q(x0 + dx - 5 * w, 906)]
        _fill(c, _poly(_smooth(n, closed=True, n=5)), hexc("#6a4c38"), 0.7 if far else 0.9)
    if not hind:                                            # folds on the knobbly knee
        for d in (-16, 3):
            a, b = sk(_p(644, 720 + d)), sk(_p(680, 716 + d))
            _ink(c, [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 4), b], 1.8, COAT.line, 0.30)


# ---------------------------------------------------------------- the whole animal
def draw(c, st, x, y, s=1.0, phase=None, settle=0.0, down=0.0, turn=0.0, nod=0.0, chew=None, mouth=0.0, blink=0.0, look=(0.0, 0.0), happy=0.6,
         ear=0.0, ear2=None, tail=0.0, swish=0.0, breathe=0.0, sway=0.0, shadow=True, alpha=1.0):
    seed = 3300
    back, hairs, nhairs, lart = _art()
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    feet = _feet(phase, settle)
    neck, (hx, hy, ha), bob = _neck_pose(down, phase, settle, nod)
    if shadow:
        st.shadow(c, 10, 4, 290, 20, 0.24)

    legs = {}
    for key in STAND:
        hind = key[1] == "h"
        J = HIND_J if hind else FORE_J
        sk = Skin(J, _pose_limb(J, hind, feet[key], bob), bob)
        legs[key] = (sk, [sk(q) for q in lart[hind][0]], [sk.bone(3, q) for q in _smooth(_foot_shape(FOOT_X[hind]), closed=True, n=5)], lart[hind][1])
    for key in ("fh", "ff"):                                # far legs, a tone darker
        sk, out, foot, _ = legs[key]
        parts = [_poly(out), _poly(foot)]
        for p in parts:
            _fill(c, p, FAR.base)
        _union(c, st, parts, FAR, *sk.P[1], 150, seed + 5)
        _leg_coat(c, legs[key], True)
        _foot_marks(c, st, legs[key], key == "fh", True)
    _tail(c, st, tail, swish, bob)

    H = Head(turn, ha)
    hp = _head_parts(H, chew, mouth)
    c.save()
    c.translate(hx, hy)
    c.scale(HL, HL)
    _ear(c, st, H, -1, ear if ear2 is None else ear2, FAR if turn < 0.5 else COAT)
    c.restore()

    # the neck: one smooth band, shaggy along the crest and the throat
    cen = _smooth([(a, b) for a, b, _ in neck], n=8)
    m = len(cen)

    def nw(t):
        v = clamp(t) * 6
        i = min(5, int(v))
        return lerp(neck[i][2], neck[i + 1][2], ease(v - i))
    nrm, under, crest = [], [], []
    for i, (px, py) in enumerate(cen):
        a, b = cen[max(0, i - 1)], cen[min(m - 1, i + 1)]
        d = math.dist(a, b) or 1
        nx, ny, w = -(b[1] - a[1]) / d, (b[0] - a[0]) / d, nw(i / (m - 1))
        nrm.append((nx, ny))
        under.append((px + nx * w, py + ny * w))
        crest.append((px - nx * w, py - ny * w))
    edge = [(px, py + bob) for px, py in back]
    belly = [(px, py + bob + (4 * breathe * clamp(1 - abs(px - 20) / 150) if py > -340 else 0)) for px, py in _smooth(UNDER, n=6)]
    up, lo = ([(hx + a * HL, hy + b * HL) for a, b in pts] for pts in hp[:2])
    parts = [_poly(edge + belly), _poly(under + crest[::-1]), _poly(up), _poly(lo)]
    for key in ("nh", "nf"):
        parts += [_poly(legs[key][1]), _poly(legs[key][2])]
    for p in parts:
        _fill(c, p, COAT.base)
    _union(c, st, parts, COAT, 30, -330, 330, seed)

    def coat():
        for px, py, rr, col, al, ky, rot in ((30, TOP + 60, 200, WOOL, 0.80, 0.72, 0), (182, -470, 120, WOOL, 0.60, 1.1, -0.25), (-120, -440, 110, WOOL, 0.22, 0.9, 0), (-96, -380, 70, SHADE, 0.16, 1.6, 0.1), (112, -370, 60, SHADE, 0.15, 1.7, -0.1),
                                             (30, -318, 190, PALE, 0.62, 0.36, 0.06), (186, -330, 76, PALE, 0.30, 1.2, 0), (-152, -330, 86, PALE, 0.42, 1.5, 0.1),
                                             (90, -402, 110, PALE, 0.22, 0.6, 0)):
            _glow(c, px, py + bob, rr, col, al, ky, rot)
        for i in range(2, m, 6):                            # neck: warm crest, paler side
            (px, py), (nx, ny), w = cen[i], nrm[i], nw(i / (m - 1))
            _glow(c, px - nx * w, py - ny * w, w * 1.15, WOOL, 0.30)
            _glow(c, px + nx * w * 0.35, py + ny * w * 0.35, w * 0.9, PALE, 0.14)
            if i / m > 0.62:
                _glow(c, px + nx * w, py + ny * w, w * 0.8, WOOL, 0.34)
        for px, py, ln, kd, v in hairs:                     # long woolly locks on hump and shoulder, short flat hair elsewhere
            w = _wool(px, v)
            a = lerp(2.55, 1.95, clamp(v * 1.2)) + 0.35 * math.sin(px * 0.045 + v * 5) * w
            if kd < 0.42:
                col, al = mix(COAT.dark, WOOL_D, w), 0.32 + 0.28 * w
            elif kd < 0.82:
                col, al = mix(COAT.light, COAT.base, w * 0.7), 0.34 + 0.22 * w
            else:
                col, al = WOOL, 0.35 + 0.25 * w
            _lock(c, px, py + bob, a, (14 + 9 * w) * ln, 0.8 + 1.1 * w, (2 + 6 * w) * (1 if kd > 0.5 else -0.6), col, al)
        for u, v, ln, kd in nhairs:                         # neck hair lies back towards the body, long on crest and throat
            if u < 0.08 + 0.24 * (kd * 7 % 1):              # thins out over the shoulder
                continue
            i = min(m - 2, int(u * (m - 1)))
            (px, py), (nx, ny), w = cen[i], nrm[i], nw(u)
            beard = ease(clamp((u - 0.55) / 0.25)) * clamp((v - 0.1) * 1.6)
            mane = ease(clamp((u - 0.15) / 0.3)) * clamp((-v - 0.25) * 1.7)
            g = max(beard, mane)
            a = math.atan2(cen[i][1] - cen[i + 1][1], cen[i][0] - cen[i + 1][0]) - 0.35 - 0.75 * beard + 0.35 * mane
            if kd < 0.45:
                col, al = mix(COAT.dark, WOOL_D, g), 0.30 + 0.35 * g
            else:
                col, al = mix(COAT.light, WOOL, g * 0.8), 0.32 + 0.25 * g
            _lock(c, px + nx * w * v, py + ny * w * v, a, (14 + 10 * g) * ln, 0.8 + 1.2 * g, (1.5 + 4 * g) * (1 if kd > 0.5 else -1), col, al)
        _glow(c, 40, _p(0, 512)[1] + bob, 250, SHADE, 0.50, 0.24)                  # round belly in shade
        i = int(m * 0.36)
        _glow(c, cen[i][0] + nrm[i][0] * nw(0.36), cen[i][1] + nrm[i][1] * nw(0.36), 120, SHADE, 0.30 * (1 - 0.6 * down), 0.26)
        for key in ("nh", "nf"):
            _leg_coat(c, legs[key], False)
    _masked(c, parts, coat)
    wool = LOCKS
    _fringe(c, edge, lambda u: 15 * _wool(edge[int(u * (len(edge) - 1))][0], 0) - 1.5, 3373, 3.4, -1, 0.62, wool)
    _fringe(c, crest, lambda u: 19 * ease(clamp((u - 0.02) / 0.40)) * clamp((1.02 - u) * 9), 3371, 3.4, 1, -0.60, wool)
    _fringe(c, under, lambda u: 27 * ease(clamp((u - 0.50) / 0.30)) * clamp((1.0 - u) * 7), 3372, 3.4, -1, -0.62, wool)
    for key, rest, a in (("nh", [(276, 300), (288, 380), (291, 450), (288, 505)], 0.60), ("nf", [(602, 400), (600, 450), (608, 495)], 0.55),
                         ("nf", [(734, 380), (722, 430), (706, 470)], 0.35)):
        _ink(c, [legs[key][0](_p(*q)) for q in rest], 2.6, COAT.line, a)      # flank, elbow, shoulder: soft lines that seat the legs
    _foot_marks(c, st, legs["nh"], True, False)
    _foot_marks(c, st, legs["nf"], False, False)

    c.translate(hx, hy)
    c.scale(HL, HL)
    _head(c, st, H, hp, float(blink), look, happy, False, sway, ear, seed + 9)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def draw_head(c, st, x, y, s=1.0, turn=0.0, nod=0.0, chew=None, mouth=0.0, blink=0.0, look=(0.0, 0.0), happy=0.6, ear=0.0, ear2=None, sway=0.0,
              neck=True, alpha=1.0):
    """Close-up: the head and the top of the neck (fading out below), with more hair and a brown iris."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    H = Head(turn, 0.10 + nod)
    hp = _head_parts(H, chew, mouth)
    _ear(c, st, H, -1, ear if ear2 is None else ear2, FAR if turn < 0.5 else COAT)
    parts = [_poly(hp[0]), _poly(hp[1])]
    if neck:
        o = lerp(-20, 0, clamp(turn))
        q = H.cs                                            # from the front the neck drops straight down behind the face
        crest = _smooth([(o - 34, -24), (o - lerp(44, 56, q), 16), (o - lerp(48, 74, q), 80), (o - lerp(54, 92, q), 160), (o - lerp(62, 118, q), 236)], n=8)
        throat = _smooth([(o + lerp(62, 18, q), 250), (o + lerp(54, 40, q), 180), (o + lerp(48, 46, q), 110), (o + 42, 60), (o + 34, 30)], n=8)
        npath = _poly(crest + throat)
        parts.append(npath)
    for p in parts:
        _fill(c, p, COAT.base)
    _union(c, st, parts, COAT, 20, 60, 190, 3380, ink=46)
    if neck:
        def coat():
            for px, py, rr, col, al in ((o - 80, 120, 80, WOOL, 0.75), (o + 40, 110, 66, WOOL, 0.75), (o - 20, 130, 60, PALE, 0.35)):
                _glow(c, px, py, rr, col, al, 1.6)
            r = rng(3383)
            for _ in range(900):
                v, q, kd = r.random(), r.random(), r.random()
                j = min(len(crest) - 1, int(v * len(crest)))
                a, b = crest[j], throat[-1 - j]
                g = max(clamp((0.35 - q) * 3), clamp((q - 0.6) * 3))
                _lock(c, lerp(a[0], b[0], q), lerp(a[1], b[1], q), 1.75 - 0.5 * q + r.uniform(-0.2, 0.2) + (0.35 if q < 0.3 else 0), (15 + 16 * g) * r.uniform(0.7, 1.3),
                      1.3 + 1.4 * g, r.uniform(-6, 6), mix(COAT.dark, WOOL_D, g) if kd < 0.45 else mix(COAT.light, WOOL, g * 0.8), 0.45 + 0.25 * g)
            _glow(c, o + 6, 62, 70, SHADE, 0.45, 0.5)
        _masked(c, [npath], coat)
        wool = LOCKS
        _fringe(c, crest, lambda u: 21 * clamp(u * 7), 3381, 3.0, -1, 0.60, wool)
        _fringe(c, throat, lambda u: 30 * clamp((1.02 - u) * 4), 3382, 3.0, -1, -0.62, wool)
    _head(c, st, H, hp, float(blink), look, happy, True, sway, ear, 3380)
    g = c.pop_group()
    c.set_source(g)
    if neck:                                                # the neck melts away below
        m = cairo.LinearGradient(0, 150, 0, 235)
        m.add_color_stop_rgba(0, 0, 0, 0, alpha)
        m.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.mask(m)
    else:
        c.paint_with_alpha(alpha)
    c.restore()
