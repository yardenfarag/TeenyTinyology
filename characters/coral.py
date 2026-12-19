"""CORAL, the loggerhead sea turtle (*Caretta caretta*, female). Calm, sturdy, quietly proud of her shell.
(Coral is only her name: she is a turtle, and she has nothing to do with coral reefs.)

Must-haves, checked against photos of real loggerheads:
  1. a very big head, about a quarter of the shell's length, with a heavy horn-coloured beak
  2. a heart-shaped, reddish-brown shell: widest in the front third, narrowing to a point over the tail
  3. the right plates: one neck plate, five down the middle, FIVE pairs of side plates (the first pair small and
     touching the neck plate), and a ring of small edge plates
  4. long front flippers that fly like wings (down and back, up and forward) with the tips trailing behind the arm
  5. short, broad hind flippers that steer and do not row
  6. two claws on the front edge of each front flipper
  7. brown scales with pale yellow seams on head and flippers; cream-yellow throat, underside and flipper undersides
  8. a thick neck that can turn, but never pulls back into the shell
  9. a dark eye with a heavy upper lid; nostrils at the tip of the beak; she breathes air
 10. what lives on her: turtle barnacles and tufts of algae, mostly on the back half (`city`)

She is a small 3D model drawn with ink and wash, so she can be seen from any side and truly turn:
  draw(c, st, x, y, s, **pose)       (x, y) = the middle of her shell on screen; the shell is 600 * s long from the side
pose: yaw (0 facing right, +1.57 towards the viewer, 3.14 left), pitch (+ nose up), roll (+ tips her back to the viewer),
      elev (how far above her the camera is: 0 side view .. 1.57 straight from above),
      stroke (phase of the wing beat: 0 flippers up, 3.14 down; 2*pi = one beat), amp (0 glide .. 1 full beat),
      flip (a constant lift of the front flippers, radians), sweep (a constant backward sweep), splay,
      dig (0..1: the near front flipper scoops), dig_phase, hind (phase), head_yaw, head_pitch, neck (0..1 stretch),
      mouth (0..1), bite (fn(c) = what lies between her jaws, in pixels at s = 1, x to the beak), blink (True, or 0..1 = how far the lid is down), look, happy, city (0 clean .. 1 normal .. 2 far too many
      barnacles), algae (0..1), wiped (0..1: her shell has been cleaned from the tail forward), stroke2 (phase of the far
      front flipper, when it differs: crawling on land),
      light (time in seconds for moving water light, or None), tint (r, g, b, amount), alpha, t (algae sway)
helpers: shell_pt(px, py, x, y, s, **pose) = screen point of a spot on her shell (px +50 neck .. -50 tail, py + near side);
         head_pt(...), beak_pt(...), flipper_pt(...); CITY_SPOT = a good patch for Orzo's lens
"""
import math
from functools import lru_cache

import cairo
import numpy as np

from engine.core import TAU, clamp, hexc, rng

NAME = "Coral"
SPECIES = "loggerhead sea turtle"
U = 6.0                                   # pixels per body unit at s = 1; the shell is 100 units long
INK = (0.17, 0.10, 0.07)
CITY_SPOT = (-14, 8)


def _c(h):
    return np.array(hexc(h)[:3])


SHELL, SHELL_D, SHELL_L, EDGE = _c("#955033"), _c("#5f3322"), _c("#bd7a48"), _c("#a8673e")
SEAM, SEAM_L = hexc("#5a2c1a")[:3], hexc("#e2b277")[:3]
BELLY, BELLY_D = _c("#f0dda6"), _c("#d9b873")
SKIN = _c("#ead6a4")                      # the pale skin between the scales
NECK, NECK_T = _c("#d9c7a0"), _c("#a98f72")
SCALE, SCALE_D, SCALE_L = _c("#a3603b"), _c("#78432a"), _c("#cf9658")
HORN = _c("#d9a867")
ALGAE = [hexc(h)[:3] for h in ("#8a9a55", "#a0695a", "#6f8850", "#8c5a50")]


# ================================================================ small maths
def _n(v):
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)


def _catmull(pts, per=8):
    pts = np.asarray(pts, float)
    out = []
    n = len(pts)
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        for k in range(per):
            f = k / per
            out.append(0.5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f
                              + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3))
    return np.array(out)


def _voronoi(seeds, box):
    """Cells of a small Voronoi diagram: each seed's box clipped by the half-planes to every other seed."""
    cells = []
    for i, (sx, sy) in enumerate(seeds):
        poly = [(box[0], box[1]), (box[2], box[1]), (box[2], box[3]), (box[0], box[3])]
        for j, (ox, oy) in enumerate(seeds):
            if i == j:
                continue
            mx, my, nx, ny = (sx + ox) / 2, (sy + oy) / 2, ox - sx, oy - sy
            out = []
            for a, b in zip(poly, poly[1:] + poly[:1]):
                da, db = (a[0] - mx) * nx + (a[1] - my) * ny, (b[0] - mx) * nx + (b[1] - my) * ny
                if da <= 0:
                    out.append(a)
                if (da < 0 < db) or (db < 0 < da):
                    f = da / (da - db)
                    out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
            poly = out
            if len(poly) < 3:
                break
        cells.append(np.array(poly))
    return cells


def _round_cell(poly, shrink, cut=0.24):
    """A cell pulled in from its neighbours, with its corners cut so it reads as a scale."""
    m = poly.mean(axis=0)
    p = m + (poly - m) * shrink
    out = []
    for i in range(len(p)):
        a, b = p[i], p[(i + 1) % len(p)]
        out += [a + (b - a) * cut, a + (b - a) * (1 - cut)]
    return np.array(out)


# ================================================================ the shell (body units: x to the head, y to the near side, z up)
_HALF = [(46, 0), (47.6, 7), (46, 14.5), (41, 23.5), (32, 31.5), (19, 36.8), (4, 38.6), (-11, 36.4), (-25, 30.4),
         (-37, 21.2), (-45.5, 11), (-50.5, 2.6)]
_C = np.array([3.0, 0.0])
H = 20.5
RING = 0.865                              # where the small edge plates begin


@lru_cache(None)
def _outline():
    ring = _HALF + [(x, -y) for x, y in _HALF[:0:-1]]
    d = _catmull(ring, 6) - _C
    ang = np.arctan2(d[:, 1], d[:, 0])
    i = np.argsort(ang)
    r = np.hypot(d[:, 0], d[:, 1])
    return ang[i], r[i]


def _orad(ang):
    a, r = _outline()
    base = np.interp(ang, np.concatenate([a - TAU, a, a + TAU]), np.concatenate([r, r, r]))
    back = np.clip((np.abs(ang) - 1.9) / 0.8, 0, 1)                       # the edge plates of the back half make soft teeth
    return base * (1 + 0.026 * back * np.abs(np.sin((np.abs(ang) - 0.30) / (math.pi - 0.30) * 12 * math.pi)))


def _rho(x, y):
    dx, dy = np.asarray(x, float) - _C[0], np.asarray(y, float) - _C[1]
    return np.hypot(dx, dy) / _orad(np.arctan2(dy, dx))


def _top(x, y):
    """Height of the shell over the plan point (x, y)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    r = np.clip(_rho(x, y), 0, 1)
    g = 1 - 0.42 * np.clip((x - 12) / 62, -1.2, 1) ** 2
    rim = 1.5 + 2.6 * np.clip((x - 25) / 22, 0, 1) ** 2 - 2.0 * np.clip((-x - 20) / 30, 0, 1)
    keel = 1.5 * np.exp(-(y / 4.5) ** 2) * (0.55 + 0.45 * np.cos((x + 1) / 100 * TAU * 5)) * (1 - r ** 3)
    return rim + H * g * (1 - r ** 2.25) ** 0.82 + keel


def _lift(x, y, up=0.35):
    """Points on the shell (a little above it) and their normals."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    e = 0.8
    nx = -(_top(x + e, y) - _top(x - e, y)) / (2 * e)
    ny = -(_top(x, y + e) - _top(x, y - e)) / (2 * e)
    n = _n(np.stack([nx, ny, np.ones_like(nx)], -1))
    return np.stack([x, y, _top(x, y)], -1) + n * up, n


def _rim(a, r):
    R = float(_orad(np.array(a)))
    return _C[0] + math.cos(a) * R * r, _C[1] + math.sin(a) * R * r


def _seams():
    """The seams between the plates, as plan polylines."""
    V = [42.0, 25.0, 6.0, -13.0, -29.0, -41.5]                            # front edge of middle plate 1 .. back edge of 5
    wv = [7.0, 12.2, 12.6, 11.4, 10.0]                                    # widest half-width of each middle plate
    ws = [7.5, 7.0, 7.2, 6.6, 5.4, 5.0]                                   # half-width at its front and back seams
    lines, ring, mids = [], RING, []
    for k in range(6):
        lines.append([(V[k], -ws[k]), (V[k] - 1.2, 0), (V[k], ws[k])])
    for k in range(5):
        m = (V[k] + V[k + 1]) / 2 + (1.5 if k < 4 else 2)
        mids.append((m, wv[k]))
        for sg in (1, -1):
            lines.append([(V[k], sg * ws[k]), (m, sg * wv[k]), (V[k + 1], sg * ws[k + 1])])
    # four seams leave the corners of middle plates 1-4: they cut each side into FIVE side plates
    for (mx, my), a in zip(mids[:4], (0.82, 1.42, 2.02, 2.50)):
        ex, ey = _rim(a, ring)
        for sg in (1, -1):
            lines.append([(mx, sg * my), ((mx + ex) / 2 + 1.5, sg * (my + ey) / 2), (ex, sg * ey)])
    nuc = 0.30                                                            # the neck plate sits between +-nuc
    lines.append([_rim(a, ring) for a in np.linspace(nuc, TAU - nuc, 90)])
    for sg in (1, -1):
        lines.append([_rim(sg * nuc, 1.0), _rim(sg * nuc, ring), (V[0], sg * ws[0])])
        for k in range(1, 12):
            a = nuc + (math.pi - nuc) * k / 12
            lines.append([_rim(sg * a, ring), _rim(sg * a, 1.0)])
    lines.append([_rim(math.pi, ring), _rim(math.pi, 1.0)])
    return lines, mids


def _resample(pl, step=2.4):
    pl = np.asarray(pl, float)
    seg = np.hypot(*np.diff(pl, axis=0).T)
    d = np.concatenate([[0], np.cumsum(seg)])
    q = np.linspace(0, d[-1], max(2, int(d[-1] / step) + 1))
    return np.stack([np.interp(q, d, pl[:, 0]), np.interp(q, d, pl[:, 1])], -1)


@lru_cache(None)
def _shell():
    """Static shell: mesh points, colours, seam and grain segments."""
    nr, na = 22, 96
    rr = np.linspace(0, 1, nr + 1) ** 0.9
    aa = np.linspace(-math.pi, math.pi, na + 1)
    R = _orad(aa)
    P = np.zeros((nr + 1, na + 1, 3))
    P[..., 0] = _C[0] + rr[:, None] * np.cos(aa) * R
    P[..., 1] = _C[1] + rr[:, None] * np.sin(aa) * R
    P[..., 2] = _top(P[..., 0], P[..., 1])
    lines, mids = _seams()
    ctr = (P[:-1, :-1] + P[1:, :-1] + P[:-1, 1:] + P[1:, 1:]) / 4
    segs = np.concatenate([_resample(q, 1.2) for q in lines])
    d = np.sqrt(((ctr[..., None, :2] - segs[None, None]) ** 2).sum(-1)).min(-1)
    r = _rho(ctr[..., 0], ctr[..., 1])
    col = SHELL + (SHELL_L - SHELL) * (0.45 * np.exp(-((d - 4.5) / 3.0) ** 2))[..., None]
    col = col + (SHELL_D - col) * (0.42 * np.exp(-(d / 1.6) ** 2))[..., None]
    col = np.where((r > RING)[..., None], EDGE * 0.6 + col * 0.4, col)
    moss = np.clip(np.sin(ctr[..., 0] * 0.13 + 2.2) * np.sin(ctr[..., 1] * 0.15 + 0.6 + ctr[..., 0] * 0.06) - 0.15, 0, 1) * np.clip((20 - ctr[..., 0]) / 40, 0, 1)
    col = col + (_c("#6d6a40") - col) * (0.55 * moss)[..., None]           # an old shell wears a thin film of green
    ns = 0.5 + 0.5 * np.sin(ctr[..., 0] * 0.21 + 1.3 * np.sin(ctr[..., 1] * 0.17)) * np.cos(ctr[..., 1] * 0.19 + ctr[..., 0] * 0.05)
    col = col * (0.82 + 0.27 * ns)[..., None]
    L = []                                                                # (a, b, normal, colour, width, alpha)

    def poly(pl, col_, w, al, step=2.4, up=0.35):
        q = _resample(pl, step)
        p, n = _lift(q[:, 0], q[:, 1], up)
        for i in range(len(p) - 1):
            L.append((p[i], p[i + 1], n[i], col_, w, al))
    r_ = rng(25)
    cents = [(m - 3, 0.0) for m, _ in mids]
    cents += [(x, sg * y) for x, y in ((34, 18), (19, 23), (1, 24.5), (-17, 21), (-30, 14)) for sg in (1, -1)]
    for cx, cy in cents:                                                  # growth streaks fan out from each plate's oldest corner
        ox, oy = cx - 5.5, cy * 0.80
        for _ in range(17):
            a = r_.uniform(-1.9, 1.9) + (0 if abs(cy) < 1 else math.copysign(0.55, cy))
            l0, l1 = r_.uniform(3.0, 6.0), r_.uniform(8, 15)
            q = [(ox + math.cos(a) * ln, oy + math.sin(a) * ln) for ln in np.linspace(l0, l1, 4)]
            if min(np.sqrt(((segs - np.array(p)) ** 2).sum(-1)).min() for p in q) < 1.3 or _rho(*q[-1]) > 0.82:
                continue
            poly(q, hexc(r_.choice(("#7a3e24", "#d8935a", "#6a3420", "#e0a268")))[:3], r_.uniform(1.4, 2.6), 0.38, 3.0, 0.25)
    for q in lines:
        poly(q, SEAM_L, 5.0, 0.60, 2.4, 0.30)
    for q in lines:
        poly(q, SEAM, 2.3, 0.95, 2.4, 0.42)
    rr2 = np.linspace(1, 0, 22)                                           # the pale underside: a shallow tray under the rim
    B = np.zeros((22, na + 1, 3))
    B[..., 0] = _C[0] + rr2[:, None] * 0.97 * np.cos(aa) * R
    B[..., 1] = _C[1] + rr2[:, None] * 0.97 * np.sin(aa) * R
    zr = _top(_C[0] + np.cos(aa) * R * 0.999, _C[1] + np.sin(aa) * R * 0.999)
    B[..., 2] = zr.mean() + (zr - zr.mean()) * rr2[:, None] - 0.4 - 12.5 * (1 - rr2[:, None] ** 3.2) ** 0.75
    cb = (B[:-1, :-1] + B[1:, :-1] + B[:-1, 1:] + B[1:, 1:]) / 4
    k = 0.5 + 0.5 * np.sin(cb[..., 0] * 0.33) * np.cos(cb[..., 1] * 0.24)
    colb = BELLY + (BELLY_D - BELLY) * (0.35 * k)[..., None]
    arr = [np.array([ln[i] for ln in L]) for i in range(3)]
    return P, col, B, colb, L, arr


# ================================================================ flippers
def _flip_frames(side, front, e0, A, w0, B, phase, lag, twist, length, n=20):
    """Spine points and local frames of a flipper: every bit of it follows the shoulder a moment later."""
    S = np.array([29.0, side * 19.0, -4.5]) if front else np.array([-33.0, side * 16.0, -4.0])
    a = np.linspace(0, 1, n + 1)
    ph = phase - lag * a
    e = e0 + A * np.cos(ph) * ((0.55 + 0.45 * a) if front else a) - (0.10 * a if front else 0)
    if front:                                                             # the arm reaches out, the blade bends back at the wrist
        w = w0 - 0.42 + 0.98 / (1 + np.exp(-(a - 0.36) * 11)) - B * np.cos(ph)
    else:
        w = w0 + 0.25 * a - B * np.cos(ph)
    d = np.stack([-np.sin(w) * np.cos(e), side * np.cos(w) * np.cos(e), np.sin(e)], -1)
    p = S + np.concatenate([[[0, 0, 0]], np.cumsum(d[:-1] * length / n, axis=0)])
    nn = np.stack([np.sin(w) * np.sin(e), -side * np.cos(w) * np.sin(e), np.cos(e)], -1)      # 'up' out of the blade
    ch = np.cross(d, nn) * side                                           # chord: points to the leading edge
    tw = (twist * -np.sin(ph) * (0.3 + 0.7 * a))[:, None]                 # leading edge dips on the way down, lifts on the way up
    return a, p, d, ch * np.cos(tw) + nn * np.sin(tw), nn * np.cos(tw) - ch * np.sin(tw)


_FA = [0.0, 0.10, 0.22, 0.34, 0.46, 0.60, 0.74, 0.86, 0.95, 1.0]
_FLE = [6.5, 7.2, 7.8, 8.4, 8.0, 6.6, 5.0, 3.4, 1.7, 0.2]               # half chords: leading edge, trailing edge
_FTE = [6.5, 7.8, 9.0, 9.0, 8.3, 7.6, 6.6, 5.0, 2.9, 0.5]
_FTH = ([0, 0.3, 0.6, 1.0], [3.4, 2.5, 1.5, 0.3])
_HA = [0.0, 0.15, 0.35, 0.55, 0.75, 0.90, 1.0]
_HLE = [4.2, 4.8, 6.0, 7.4, 8.2, 6.4, 1.6]
_HTE = [4.2, 4.6, 5.6, 7.2, 8.6, 7.4, 1.8]
_HTH = ([0, 0.3, 0.6, 1.0], [2.4, 1.8, 1.0, 0.25])


def _chords(a, front):
    if front:
        return np.interp(a, _FA, _FLE), np.interp(a, _FA, _FTE), np.interp(a, *_FTH)
    return np.interp(a, _HA, _HLE), np.interp(a, _HA, _HTE) * (1 + 0.05 * np.sin(a * 21)), np.interp(a, *_HTH)


def _blade_mesh(fr, front, nv=14):
    a, p, _, ch, nn = fr
    le, te, th = _chords(a, front)
    b = np.linspace(0, TAU, nv + 1)
    cs, sn = np.cos(b), np.sin(b)
    w = np.where(cs[None] > 0, le[:, None] * cs[None], te[:, None] * cs[None])
    P = p[:, None] + ch[:, None] * w[..., None] + nn[:, None] * (th[:, None] * sn[None])[..., None]
    return P, (sn[:-1] + sn[1:]) / 2


@lru_cache(None)
def _flip_cells(front, seed):
    """Scales of a flipper in (along 0..1, across -1 trailing .. 1 leading)."""
    r = rng(seed)
    rows = ((-0.80, 13), (-0.38, 11), (0.06, 12), (0.46, 12), (0.84, 15)) if front else ((-0.74, 7), (-0.26, 7), (0.24, 7), (0.72, 8))
    seeds = [((0.02 + (i + 0.5 + r.uniform(-0.18, 0.18)) / n * 0.97) * 3.2, v + r.uniform(-0.06, 0.06)) for v, n in rows for i in range(n)]
    out = []
    for poly in _voronoi(seeds, (0.02, -0.97, 3.18, 0.97)):
        q = _round_cell(poly, 0.86)
        out.append((np.stack([q[:, 0] / 3.2, q[:, 1]], -1), r.uniform(0, 1)))
    return out


# ================================================================ head and neck
_HX = [0, 4, 8, 12, 16, 19.5, 22.5, 25, 26.8, 27.6]
_HT = [8.6, 10.2, 11.0, 10.9, 9.9, 8.5, 6.9, 5.2, 3.2, 0.4]             # top line
_HB = [-7.6, -8.4, -8.6, -8.4, -7.8, -7.2, -6.6, -6.0, -5.4, -5.0]      # under the chin (jaw shut)
_HW = [8.8, 10.6, 11.4, 11.2, 9.9, 8.4, 6.8, 5.1, 3.4, 1.6]
_MX = [9.5, 12, 15, 18, 21, 24, 26.4, 27.6]
_MZ = [-1.6, -3.0, -3.9, -4.1, -4.0, -4.1, -4.8, -5.2]                   # the mouth line


def _smooth(xs, ys, n=60):
    """The same profile without corners (a monotone-ish cubic through the points)."""
    xs, ys = np.array(xs, float), np.array(ys, float)
    g = np.gradient(ys, xs)
    q = np.linspace(xs[0], xs[-1], n)
    i = np.clip(np.searchsorted(xs, q, side="right") - 1, 0, len(xs) - 2)
    h = xs[i + 1] - xs[i]
    f = (q - xs[i]) / h
    return q, (2 * f ** 3 - 3 * f ** 2 + 1) * ys[i] + (f ** 3 - 2 * f ** 2 + f) * h * g[i] + (3 * f ** 2 - 2 * f ** 3) * ys[i + 1] + (f ** 3 - f ** 2) * h * g[i + 1]


(_HXs, _HT), (_, _HB), (_, _HW), (_MX, _MZ) = _smooth(_HX, _HT), _smooth(_HX, _HB), _smooth(_HX, _HW), _smooth(_MX, _MZ)
_HX = _HXs


def _hp(x, b, part="head"):
    """Head-local point on the skin: x along the head, b the angle round it (0 near side, pi/2 top)."""
    x, b = np.broadcast_arrays(np.asarray(x, float), np.asarray(b, float))
    t, bo, w = np.interp(x, _HX, _HT), np.interp(x, _HX, _HB), np.interp(x, _HX, _HW)
    m = np.interp(x, _MX, _MZ)
    cs, sn = np.cos(b), np.sin(b)
    cs, sn = np.sign(cs) * np.abs(cs) ** 0.86, np.sign(sn) * np.abs(sn) ** 0.92
    if part == "jaw":                                                     # lower jaw: flat on top
        return np.stack([x, w * 0.975 * cs, np.where(sn >= 0, m + 0.35 * sn, m + (m - bo) * sn)], -1)
    k = np.clip((x - 9.5) / 3, 0, 1)
    low = bo + (m - 0.25 - bo) * k if part == "head" else bo              # "whole" = jaws shut: one smooth muzzle
    z0 = np.minimum((m + 0.05) * k - 0.5 * (1 - k), t - 0.2)
    return np.stack([x, w * cs, np.where(sn >= 0, z0 + (t - z0) * sn, z0 + (z0 - low) * sn)], -1)


@lru_cache(None)
def _head_cells():
    r = rng(7)
    seeds, kinds = [], []
    for x, v in ((3, 0.0), (2.5, 0.42), (2.5, -0.42), (8.4, 0.0), (7, 0.42), (7, -0.42), (13.5, 0.22), (13.5, -0.22), (18.4, 0.20),
                 (18.4, -0.20), (11.4, 0.60), (11.4, -0.60), (24.0, 0.0)):
        seeds.append((x, (math.pi / 2 + v * 1.35) * 7.2))
        kinds.append("top" if x < 20 else None)                           # the beak itself is bare horn
    for sg in (1, -1):
        for x, v in ((2.2, 0.62), (6.4, 0.70), (3.0, 0.22), (7.2, 0.26), (11.2, 0.36), (2.2, -0.20), (6.4, -0.16), (10.4, -0.06),
                     (4.2, -0.55), (8.6, -0.48)):
            seeds.append((x + r.uniform(-0.3, 0.3), (math.pi / 2 - sg * (math.pi / 2 - v)) * 7.2))
            kinds.append("cheek")
    out = []
    for poly, kd in zip(_voronoi(seeds, (0.2, -7.2, 24.6, (math.pi + 1.0) * 7.2)), kinds):
        if kd is None:
            continue
        q = _round_cell(poly, 0.88 if kd == "top" else 0.52 + 0.16 * r.random(), 0.26)
        out.append((np.stack([q[:, 0], q[:, 1] / 7.2], -1), kd, r.random()))
    return out


def _rot(yaw, pitch):
    """Rows = the head's own axes after turning by yaw (to the near side) and lifting the nose by pitch."""
    cy, sy, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
    return np.array([[cy * cp, sy * cp, sp], [-sy, cy, 0.0], [-cy * sp, -sy * sp, cp]])


# ================================================================ the pose
class Pose:
    def __init__(self, x=0.0, y=0.0, s=1.0, yaw=0.0, pitch=0.0, roll=0.0, elev=0.18, stroke=1.2, amp=1.0, flip=0.0, sweep=0.0,
                 splay=0.0, dig=0.0, dig_phase=0.0, hind=0.0, head_yaw=0.0, head_pitch=0.0, neck=0.35, stroke2=None, **_):
        self.x, self.y, self.s = x, y, s
        cy, sy, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
        cr, sr, ce, se = math.cos(roll), math.sin(roll), math.cos(elev), math.sin(elev)
        Rr = np.array([[1, 0, 0], [0, cr, -sr], [0, sr, cr]])             # row vectors: v @ R
        Rp = np.array([[cp, 0, sp], [0, 1, 0], [-sp, 0, cp]])
        Ry = np.array([[cy, sy, 0], [-sy, cy, 0], [0, 0, 1]])
        self.W = Rr @ Rp @ Ry
        self.R = self.W @ np.array([[1, 0, 0], [0, ce, -se], [0, se, ce]])
        self.hf = _rot(head_yaw, head_pitch)
        self.neck0 = np.array([36.0, 0.0, -3.4])
        mid = _rot(head_yaw * 0.45, head_pitch * 0.5 + 0.10)[0]
        self.hb = self.neck0 + mid * (15.5 + 8 * neck) + np.array([0, 0, 4.6])
        self.fl = {}
        for side in (1, -1):
            A, B, e0, w0, ph = 0.74 * amp, 0.26 * amp, -0.06 - 0.14 * (1 - amp) + flip, 0.20 + sweep - splay, stroke if side == 1 or stroke2 is None else stroke2
            if dig and side == 1:                                         # scooping sand: low, quick strokes to the back
                e0, w0, ph = e0 + dig * (-0.75 - e0), w0 + dig * (0.15 - w0), dig_phase
                A, B = A * (1 - dig) + 0.10 * dig, B + 0.55 * dig
            self.fl[side] = _flip_frames(side, True, e0, A, w0, B, ph, 0.85, 0.55 * amp, 56.0)
            self.fl[side * 2] = _flip_frames(side, False, -0.10, 0.16, 0.98 - 0.3 * splay, 0.10, hind + side * 0.9, 0.9, 0.25, 27.0, n=12)

    def view(self, P):
        """Body points -> (screen x, screen y, depth towards the viewer in units)."""
        V = np.asarray(P, float) @ self.R
        k = 520.0 / (520.0 - V[..., 1]) * U * self.s
        return self.x + V[..., 0] * k, self.y - V[..., 2] * k, V[..., 1]

    def head(self, L):
        return self.hb + np.asarray(L, float) @ self.hf

    def pt(self, P):
        a, b, _ = self.view(P)
        return float(a), float(b)


def shell_pt(px, py, x, y, s, up=0.4, **pose):
    return Pose(x, y, s, **pose).pt(_lift(np.array([px]), np.array([py]), up)[0][0])


def head_pt(x, y, s, p=(14, 0, 3), **pose):
    q = Pose(x, y, s, **pose)
    return q.pt(q.head(p))


def beak_pt(x, y, s, **pose):
    return head_pt(x, y, s, (27.5, 0, -3.5), **pose)


def flipper_pt(x, y, s, a=0.9, side=1, **pose):
    q = Pose(x, y, s, **pose)
    return q.pt(q.fl[side][1][int(a * 20)])


# ================================================================ drawing: everything is queued with its depth, then painted back to front
_LIGHT = _n(np.array([-0.30, 0.42, 0.86]))
FACE, EDGE_INK, PATCH, STROKE, CLAW, NOSTRIL, EYE, BARNACLE, TUFT, SPOT = range(10)


def _shade(col, nw, caus=0.0):
    """Wash light: warm where it faces up, cool in shadow. nw = world normals."""
    d = nw @ _LIGHT
    k = 0.84 + 0.26 * np.clip(d, -0.30, 1) + caus
    m = np.clip(0.55 - d, 0, 1)[..., None] * 0.55
    return np.clip(col * k[..., None] * (1 - m + m * np.array([0.93, 0.93, 1.03])), 0, 1)


def _quads(P, col, q, out, caus=None, wrap=True, bias=0.0, ref=None, open_=False):
    """Queue a mesh: its visible faces, and ink where the surface turns away from the viewer. `ref` = a point (or one per
    row) inside the shape, used to tell the outside from the inside. open_ = no ink round the two open ends (they sit inside a neighbour)."""
    sx, sy, dp = q.view(P)
    n = _n(np.cross(P[1:, :-1] - P[:-1, 1:], P[1:, 1:] - P[:-1, :-1]))
    ctr = (P[:-1, :-1] + P[1:, 1:] + P[1:, :-1] + P[:-1, 1:]) / 4
    if ref is None:
        ref = P.reshape(-1, 3).mean(0)
    sign = np.sign(((ctr - ref) * n).sum(-1).sum())                        # one sign for the whole mesh: it is wound one way
    n = n * sign
    vis = (((np.array([0.0, 520.0, 0.0]) - ctr @ q.R) * (n @ q.R)).sum(-1)) > 1e-6
    nw = n @ q.W
    d = (dp[:-1, :-1] + dp[1:, 1:] + dp[1:, :-1] + dp[:-1, 1:]) / 4 + bias
    cz = 0.0
    if caus is not None:                                                  # the net of light that water throws on a back
        w = ctr @ q.W
        X, Y = w[..., 0], w[..., 1]
        g = np.sin(X * 0.16 + 1.3 * np.sin(Y * 0.11 + caus * 1.1) + caus * 1.7) * np.sin(Y * 0.17 + 1.2 * np.sin(X * 0.10 - caus * 0.9) - caus * 1.3)
        cz = 0.22 * np.clip(1 - np.abs(g) * 3.2, 0, 1) * np.clip(nw[..., 2], 0, 1)
    c3 = _shade(col, nw, cz).tolist()
    sx, sy, d = sx.tolist(), sy.tolist(), d.tolist()
    nu, nv = vis.shape
    V = np.zeros((nu + 2, nv + 2), bool)
    V[1:-1, 1:-1] = vis
    if wrap:
        V[1:-1, 0], V[1:-1, -1] = vis[:, -1], vis[:, 0]
    if open_:
        V[0] = True
        if open_ is True:
            V[-1] = True
    V = V.tolist()
    lo = (np.minimum(np.minimum(dp[:-1, :-1], dp[1:, 1:]), np.minimum(dp[1:, :-1], dp[:-1, 1:])) + bias - 1.2).tolist()
    for i in range(nu):
        x0, x1, y0, y1 = sx[i], sx[i + 1], sy[i], sy[i + 1]
        for j in range(nv):
            if not V[i + 1][j + 1]:
                continue
            a, b, e, f = (x0[j], y0[j]), (x1[j], y1[j]), (x1[j + 1], y1[j + 1]), (x0[j + 1], y0[j + 1])
            dd = d[i][j]
            out.append((dd, FACE, a, b, e, f, c3[i][j]))
            for hidden, p, r in ((V[i + 1][j], a, b), (V[i + 1][j + 2], f, e), (V[i][j + 1], a, f), (V[i + 2][j + 1], b, e)):
                if not hidden:
                    out.append((lo[i][j], EDGE_INK, p, r))


def _patch(pts, n, col, q, out, bias=0.9, alpha=1.0):
    """Queue a small flat patch (a scale) lying on the skin."""
    if (n @ q.R)[1] < 0.05:
        return
    sx, sy, dp = q.view(pts)
    out.append((float(dp.mean()) + bias, PATCH, sx.tolist(), sy.tolist(), _shade(col[None], (n @ q.W)[None])[0].tolist(), alpha))


def _frame_at(p, n, t1, q):
    """2D affine frame of a small disc lying at p with normal n; t1 = its own 'right'."""
    t1 = _n(t1 - n * (t1 @ n))
    ox, oy, d = q.view(p)
    ax, ay, _ = q.view(p + t1)
    bx, by, _ = q.view(p + np.cross(n, t1))
    return tuple(float(v) for v in (ax - ox, ay - oy, bx - ox, by - oy, ox, oy)), float(d), float((n @ q.R)[1])


def draw_barnacle_top(c, r, seed=0, feed=0.0, k=1.0):
    """A turtle barnacle (*Chelonibia*) from above, centred, radius r: six plates round a hexagonal door."""
    off = rng(seed).uniform(0, 1)
    pts = []
    for i in range(24):
        a = i / 24 * TAU
        pts.append((math.cos(a) * r * (1 + 0.04 * math.sin(a * 3 + seed)), math.sin(a) * r * (0.93 + 0.04 * math.cos(a * 2 + seed))))
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.close_path()
    g = cairo.RadialGradient(-r * 0.3, -r * 0.35, r * 0.1, 0, 0, r * 1.05)
    g.add_color_stop_rgb(0, *hexc("#fbf6ea")[:3])
    g.add_color_stop_rgb(0.6, *hexc("#e6dac4")[:3])
    g.add_color_stop_rgb(1, *hexc("#b9a68c")[:3])
    c.set_source(g)
    c.fill_preserve()
    c.set_source_rgb(*INK)
    c.set_line_width(max(0.07 * r, 0.30) * k)
    c.stroke()
    for i in range(6):
        a = off + i * TAU / 6
        c.move_to(math.cos(a) * r * 0.40, math.sin(a) * r * 0.36)
        c.line_to(math.cos(a) * r * 0.97, math.sin(a) * r * 0.90)
    c.set_source_rgba(*hexc("#7d6a55")[:3], 0.9)
    c.set_line_width(max(0.065 * r, 0.22) * k)
    c.stroke()
    c.save()
    c.scale(1, 0.86)
    c.arc(0, 0, r * 0.40, 0, TAU)
    c.restore()
    c.set_source_rgb(*hexc("#5d4b40")[:3])
    c.fill()
    for sg in (-1, 1):                                                    # the two little doors
        c.save()
        c.rotate(off)
        c.translate(0, sg * r * (0.10 + 0.07 * feed))
        c.scale(1, 0.42)
        c.arc(0, 0, r * 0.28, 0, TAU)
        c.restore()
        c.set_source_rgb(*hexc("#d8c9ae")[:3])
        c.fill()


@lru_cache(None)
def _town(level):
    """Where barnacles and algae sit: (plan x, plan y, radius, seed). Mostly the middle and the back of the shell."""
    r = rng(146)
    barn, tuft = [], []
    n, tries = {0: 0, 1: 13, 2: 74}[level], 0
    while len(barn) < n and tries < 4000:
        tries += 1
        x, y = r.uniform(-44, 40 if level == 2 else 22), r.uniform(-34, 34)
        rad = r.uniform(1.9, 3.5) if level == 1 else r.uniform(1.8, 4.6)
        if _rho(x, y) > 0.90 or (level == 1 and math.hypot(x - CITY_SPOT[0], y - CITY_SPOT[1]) < 4.5):
            continue
        if all(math.hypot(x - a, y - b) > (rad + q) * 0.98 for a, b, q, _ in barn):
            barn.append((x, y, rad, len(barn)))
    r = rng(34)
    while len(tuft) < (0 if level == 0 else 42):
        x, y = r.uniform(-46, 24), r.uniform(-34, 34)
        if _rho(x, y) < 0.95 and all(math.hypot(x - a, y - b) > q for a, b, q, _ in barn):
            tuft.append((x, y, r.uniform(2.4, 5.2), len(tuft)))
    return barn, tuft


def draw(c, st, x, y, s=1.0, blink=False, look=(0.0, 0.0), mouth=0.0, happy=0.6, city=1.0, algae=None, wiped=0.0, light=None, tint=None, alpha=1.0,
         t=0.0, spots=None, bite=None, **pose):
    q = Pose(x, y, s, **pose)
    out = []
    # ---------------------------------------------------------------- shell
    P, col, B, colb, L, (A0, B0, N0) = _shell()
    _quads(P, col, q, out, caus=light, ref=np.array([3.0, 0, -60.0]), open_="start")
    _quads(B, colb, q, out, bias=-1.5, ref=np.array([3.0, 0, 40.0]))
    f = N0 @ q.R[:, 1]
    ax, ay, ad = q.view(A0)
    bx, by, bd = q.view(B0)
    for i in np.nonzero(f > 0.02)[0].tolist():
        _, _, _, co, w, al = L[i]
        out.append(((ad[i] + bd[i]) / 2 + 1.3, STROKE, ax[i], ay[i], bx[i], by[i], co, w * min(1, 0.45 + f[i]), al))
    # ---------------------------------------------------------------- the skin folds where flippers and neck leave the shell
    for cx, rx, ry, rz in ((31, 13, 22, 8.2), (-31, 13, 18, 6.5)):
        u, v = np.linspace(-math.pi / 2, math.pi / 2, 9), np.linspace(0, TAU, 19)
        M = np.stack([cx + rx * np.sin(u)[:, None] * np.ones_like(v), ry * np.cos(u)[:, None] * np.cos(v), -4.2 + rz * np.cos(u)[:, None] * np.sin(v)], -1)
        _quads(M, np.broadcast_to(NECK, (8, 18, 3)), q, out, bias=-2.0)
    # ---------------------------------------------------------------- flippers
    for key, fr in q.fl.items():
        _flipper(q, out, fr, abs(key) == 1)
    # ---------------------------------------------------------------- tail: a short stub in a female
    u, v = np.linspace(0, 1, 6), np.linspace(0, TAU, 11)
    rad = (3.0 * (1 - u) ** 0.7 + 0.2)[:, None]
    M = np.stack([np.broadcast_to((-44 - 11 * u)[:, None], (6, 11)), rad * np.cos(v), -6.5 + 0.9 * rad * np.sin(v) + (1.5 * u)[:, None]], -1)
    _quads(M, np.broadcast_to(NECK, (5, 10, 3)), q, out, bias=-1)
    _neck(q, out)
    _head(q, out, mouth, happy)
    _living(q, out, city, min(1.0, city) if algae is None else algae, t, -52 + 104 * wiped)
    for px, py, fn in spots or ():                                        # extra things on the shell: (plan x, plan y, fn(c))
        p, n = _lift(np.array([px]), np.array([py]), 0.5)
        fr_, d_, fc = _frame_at(p[0], n[0], np.array([1.0, 0, 0]), q)
        if fc > 0.05:
            out.append((d_ + 3.0, SPOT, fr_, fn))
    if bite:                                                              # between the far and the near side of the beak
        m = math.tan(0.25 * mouth) * 13
        ox, oy, d = q.view(q.head((22.5, 0, -4.2 - m)))
        ax, ay, _ = q.view(q.head((23.5, 0, -4.2 - m)))
        a_, k_ = math.atan2(float(ay - oy), float(ax - ox)), s
        out.append((float(d) + 1.0, SPOT, (math.cos(a_) * k_, math.sin(a_) * k_, -math.sin(a_) * k_, math.cos(a_) * k_, float(ox), float(oy)), bite))
    _paint(c, out, s, blink, look, alpha, tint)


def _flipper(q, out, fr, front):
    M, sn = _blade_mesh(fr, front)
    m = len(fr[0]) - 1
    base = np.broadcast_to(np.where((sn > 0)[None, :, None], SKIN * 0.96, BELLY), (m, len(sn), 3))
    _quads(M, base, q, out, ref=((fr[1][:-1] + fr[1][1:]) / 2)[:, None], open_=True)
    le, te, th = _chords(fr[0], front)
    for cell, u in _flip_cells(front, 11 if front else 12):
        aa, vv = np.clip(cell[:, 0], 0, 1), cell[:, 1]
        idx = aa * m
        i0 = np.clip(idx.astype(int), 0, m - 1)
        fz = (idx - i0)[:, None]
        pc, ch, nn = (A[i0] * (1 - fz) + A[i0 + 1] * fz for A in (fr[1], fr[3], fr[4]))
        half = np.where(vv > 0, np.interp(aa, fr[0], le), np.interp(aa, fr[0], te))
        thick = np.interp(aa, fr[0], th) * np.sqrt(np.clip(1 - vv ** 2, 0, 1))
        edge = float(np.abs(vv).mean())
        for up in (1, -1):
            pts = pc + ch * (vv * half)[:, None] + nn * (up * (thick + 0.25))[:, None]
            n = _n(nn.mean(0) * up + ch.mean(0) * vv.mean() * 0.35)
            if up == 1:
                _patch(pts, n, SCALE * (0.86 + 0.26 * u) if edge < 0.62 else SCALE_L * (0.90 + 0.14 * u), q, out, bias=2.4)
            elif edge > 0.45 or aa.mean() > 0.55:                         # underneath: cream, soft orange spots near the edge and the tip
                mid = pts.mean(0)
                _patch(mid + (pts - mid) * 0.62, n, SCALE_L, q, out, bias=2.4, alpha=0.55)
    if front:                                                             # two claws on the front edge
        for ac, ln in ((0.40, 3.4), (0.56, 2.6)):
            i = int(ac * m)
            p0 = fr[1][i] + fr[3][i] * le[i] * 0.92
            x0, y0, d0 = q.view(p0)
            x1, y1, _ = q.view(p0 + _n(fr[3][i] * 0.8 + fr[2][i] * 0.8) * ln)
            out.append((float(d0) + 0.6, CLAW, float(x0), float(y0), float(x1), float(y1)))


def _neck(q, out):
    nu, nv = 18, 36
    u, v = np.linspace(0, 1, nu + 1), np.linspace(0, TAU, nv + 1)
    p0, p3 = q.neck0 - np.array([7.0, 0, 0.5]), q.hb + q.hf[0] * 2.0
    ln = np.linalg.norm(p3 - p0) / 3
    p1, p2 = p0 + np.array([1.0, 0, 0.05]) * ln, p3 - q.hf[0] * ln
    U_ = u[:, None]
    sp = (1 - U_) ** 3 * p0 + 3 * U_ * (1 - U_) ** 2 * p1 + 3 * U_ ** 2 * (1 - U_) * p2 + U_ ** 3 * p3
    tg = _n(np.gradient(sp, axis=0))
    nr = _n(np.cross(np.array([0, 0, 1.0]), tg))
    uz = np.cross(tg, nr)
    wr = 1 + 0.018 * np.sin(u * 34)                                       # folds in the skin
    rw, rh = np.interp(u, [0, 0.5, 1], [13.0, 10.6, 9.4]) * wr, np.interp(u, [0, 0.35, 1], [6.8, 7.6, 8.4]) * wr
    M = sp[:, None] + nr[:, None] * (rw[:, None] * np.cos(v))[..., None] + uz[:, None] * (rh[:, None] * np.sin(v))[..., None]
    cap = 2.4 + 0.95 * np.clip(M[..., 0] - 46.0, 0, None)                  # the neck comes out from under the rim, never through it
    M[..., 2] = np.minimum(M[..., 2], cap)
    sv = np.sin((v[:-1] + v[1:]) / 2)
    cn = NECK + (NECK_T - NECK) * np.clip(sv * 1.1 + 0.15, 0, 1)[None, :, None] * 0.8
    mc = (M[:-1, :-1] + M[1:, 1:]) / 2
    under = np.where(_rho(mc[..., 0], mc[..., 1]) < 1.0, -30.0, 0.0)      # the first stretch lies under the rim of the shell
    _quads(M, cn * (0.965 + 0.05 * np.sin(u[:-1] * 34))[:, None, None], q, out, bias=under, ref=((sp[:-1] + sp[1:]) / 2)[:, None], open_=True)


def _head(q, out, mouth, happy):
    big = q.s > 1.5                                                       # a close-up gets a finer mesh
    hx = np.interp(np.linspace(0, 1, 40 if big else 17), [0, 0.75, 1], [0, 23, 27.6])
    hb = np.linspace(-math.pi, math.pi, 65 if big else 33)
    xc, bc = np.meshgrid((hx[:-1] + hx[1:]) / 2, (hb[:-1] + hb[1:]) / 2, indexing="ij")
    col = SKIN + (SKIN * -0.20) * np.clip((np.sin(bc) - 0.42) * 2.6, 0, 1)[..., None]
    col = col + (HORN - col) * np.clip((xc - 20.0) / 3.0, 0, 1)[..., None] * 0.85
    smud = np.exp(-((xc - 22.0 + 2.0 * np.sin(bc)) / 1.5) ** 2) * np.exp(-((np.sin(bc) - 0.30) / 0.30) ** 2)      # the dark smudge on the beak
    col = col + (SCALE_D - col) * smud[..., None] * 0.75
    col = col + (NECK * 0.96 - col) * np.clip(1 - xc / 4.5, 0, 1)[..., None] * 0.7                # the neck's skin runs on into the cheek
    M = _hp(hx[:, None], hb[None], "head" if mouth > 0.03 else "whole")
    M[-1] = np.array([28.3, 0, -2.0])                                      # close the beak
    _quads(q.head(M), col, q, out, bias=0.6, ref=q.head((13, 0, 0)), open_=True)
    for cell, kd, u in _head_cells():                                     # plates on top, brown spots on the cheeks
        m = cell.mean(0)
        c0 = _hp(m[0], m[1])
        if m[0] > 9.5 and np.interp(m[0], _MX, _MZ) + 1.5 > c0[2]:
            continue
        n = _n(np.cross(_hp(m[0] + 0.6, m[1]) - _hp(m[0] - 0.6, m[1]), _hp(m[0], m[1] + 0.12) - _hp(m[0], m[1] - 0.12)))
        n = n if n @ (c0 - np.array([m[0], 0, 0])) > 0 else -n
        co = (SCALE_D * 0.35 + SCALE * 0.65) * (0.86 + 0.22 * u) if kd == "top" else SCALE * (0.82 + 0.2 * u)
        _patch(q.head(_hp(cell[:, 0], cell[:, 1]) + n * 0.22), n @ q.hf, co, q, out, bias=6.0, alpha=0.95 if kd == "top" else 0.85)
    if mouth > 0.03:
        _jaw(q, out, mouth, big)
    _face(q, out, happy)


def _jaw(q, out, mouth, big):
    """The lower jaw, hinged under the back corner of her eye."""
    jx, jb = np.linspace(8.5, 26.6, 26 if big else 11), np.linspace(-math.pi, math.pi, 49 if big else 23)
    hz, ang = np.array([9.5, 0.0, -2.0]), -0.50 * mouth
    rel = _hp(jx[:, None], jb[None], "jaw") - hz
    JM = np.stack([hz[0] + rel[..., 0] * math.cos(ang) - rel[..., 2] * math.sin(ang), rel[..., 1],
                   hz[2] + rel[..., 0] * math.sin(ang) + rel[..., 2] * math.cos(ang)], -1)
    xj, bj = np.meshgrid((jx[:-1] + jx[1:]) / 2, (jb[:-1] + jb[1:]) / 2, indexing="ij")
    cj = BELLY + (HORN - BELLY) * np.clip((xj - 18) / 4, 0, 1)[..., None]
    JM[-1] = JM[-1].mean(0)
    cj = np.where((np.sin(bj) > 0.02)[..., None], _c("#b5605a"), cj)       # inside of the mouth
    _quads(q.head(JM), cj, q, out, bias=0.45, open_=True)


def _face(q, out, happy):
    """Mouth line, nostrils, eyes."""
    mx = np.linspace(10.2, 27.4, 18)
    for side in (1, -1):
        bm = np.interp(mx, [10.2, 27.4], [-0.10, -0.30])
        pl = np.stack([mx, side * np.interp(mx, _HX, _HW) * 1.005 * np.cos(bm) ** 0.86, np.interp(mx, _MX, _MZ)], -1)
        pl[:3, 2] += np.array([1.3, 0.7, 0.25]) * happy                   # the corner of her mouth turns up
        n = _n(np.array([0.2, side, -0.05])) @ q.hf
        X, Y, D = q.view(q.head(pl))
        if (n @ q.R)[1] > 0.02:
            for i in range(17):
                out.append((float(D[i]) + 6.5, STROKE, X[i], Y[i], X[i + 1], Y[i + 1], INK, 2.9, 0.95))
        fr_, d_, fc = _frame_at(q.head((26.1, side * 1.5, 1.2)), _n(np.array([0.75, side * 0.5, 0.5])) @ q.hf, q.hf[0], q)
        if fc > 0.2:
            out.append((d_ + 7.0, NOSTRIL, fr_))
        flipy = np.array([1, side, 1])
        e0, en = _hp(17.2, 0.52) * flipy, _n(np.array([0.22, 1.0, 0.16])) * flipy
        fr_, d_, fc = _frame_at(q.head(e0 + en * 0.35), en @ q.hf, q.hf[0], q)
        if fc > 0.04:
            out.append((d_ + 14.0, EYE, fr_))


def _living(q, out, city, algae, t, wiped=-52):
    """Barnacles and algae on her back."""
    lv = 0 if city < 0.05 else (2 if city > 1.5 else 1)
    barn, tuft = _town(lv)
    k = clamp(city) if lv == 1 else 1.0
    fwd = np.array([1.0, 0, 0])
    for bx, by, r, sd in barn:
        if bx < wiped:
            continue
        p, n = _lift(np.array([bx]), np.array([by]), 0.5)
        fr_, d_, fc = _frame_at(p[0], n[0], fwd, q)
        if fc > 0.20:                                                     # one that faces away would float above the shell's edge
            rx, ry, _ = q.view(p[0] + n[0] * r * 0.42 * k)
            out.append((d_ + 2.0 + 0.2 * r, BARNACLE, fr_, r * k, sd, float(rx) - fr_[4], float(ry) - fr_[5]))
    if algae <= 0.02:
        return
    for x, y, ln, sd in tuft:
        if x < wiped:
            continue
        p, n = _lift(np.array([x]), np.array([y]), 0.1)
        if (n[0] @ q.R)[1] < -0.15:
            continue
        rr = rng(900 + sd)
        blades = []
        for b in range(9):
            a, sw = rr.uniform(-1.1, 1.1), 0.35 * math.sin(t * 1.7 + sd + b * 0.7)
            h = np.arange(5) / 4 * ln * algae * (0.62 + 0.34 * math.sin(b * 2.1 + sd))
            off = np.stack([-0.55 * h - 0.06 * h * h, (a * 0.7 + sw * np.arange(5) / 4) * h + a * 0.8, np.zeros(5)], -1)
            X, Y, D = q.view(p[0] + n[0] * (h * 0.8)[:, None] + off)
            blades.append((X.tolist(), Y.tolist()))
        out.append((float(D.mean()) + 1.8, TUFT, blades, ALGAE[sd % 4]))


def _paint(c, out, s, blink, look, alpha, tint):
    lw = clamp(s, 0.2, 1.8) ** 0.75
    grp = alpha < 1 or tint
    if grp:
        c.push_group()
    c.save()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    out.sort(key=lambda o: o[0])
    for o in out:
        k = o[1]
        if k == FACE:
            c.move_to(*o[2])
            c.line_to(*o[3])
            c.line_to(*o[4])
            c.line_to(*o[5])
            c.close_path()
            c.set_source_rgb(*o[6])
            c.fill_preserve()
            c.set_line_width(1.1)
            c.stroke()
        elif k == EDGE_INK:
            c.move_to(*o[2])
            c.line_to(*o[3])
            c.set_source_rgb(*INK)
            c.set_line_width(7.4 * lw)
            c.stroke()
        elif k == PATCH:
            X, Y = o[2], o[3]
            n = len(X)
            c.move_to((X[-1] + X[0]) / 2, (Y[-1] + Y[0]) / 2)
            for i in range(n):
                j = (i + 1) % n
                c.curve_to(X[i], Y[i], X[i], Y[i], (X[i] + X[j]) / 2, (Y[i] + Y[j]) / 2)
            c.close_path()
            c.set_source_rgba(*o[4], o[5])
            c.fill()
        elif k == STROKE:
            c.move_to(o[2], o[3])
            c.line_to(o[4], o[5])
            c.set_source_rgba(*o[6], o[8])
            c.set_line_width(o[7] * lw)
            c.stroke()
        elif k == CLAW:
            for w, co in ((9.0, INK), (5.0, hexc("#5b4030")[:3])):
                c.move_to(o[2], o[3])
                c.line_to(o[4], o[5])
                c.set_source_rgb(*co)
                c.set_line_width(w * lw)
                c.stroke()
        elif k == NOSTRIL:
            c.save()
            c.transform(cairo.Matrix(*o[2]))
            c.scale(1.5, 1)
            c.arc(0, 0, 0.55, 0, TAU)
            c.restore()
            c.set_source_rgb(*INK)
            c.fill()
        elif k == EYE:
            _eye(c, o[2], blink, look)
        elif k == BARNACLE:
            _barnacle(c, *o[2:])
        elif k == TUFT:
            for X, Y in o[2]:
                for w, co in ((3.3, [v * 0.42 for v in o[3]]), (1.9, o[3])):
                    c.move_to(X[0], Y[0])
                    c.curve_to(X[1], Y[1], X[2], Y[2], X[3], Y[3])
                    c.line_to(X[4], Y[4])
                    c.set_source_rgb(*co)
                    c.set_line_width(w * lw)
                    c.stroke()
        else:
            c.save()
            c.transform(cairo.Matrix(*o[2]))
            o[3](c)
            c.restore()
    c.restore()
    if grp:
        if tint:
            c.set_operator(cairo.OPERATOR_ATOP)
            c.set_source_rgba(*tint)
            c.paint()
            c.set_operator(cairo.OPERATOR_OVER)
        c.pop_group_to_source()
        c.paint_with_alpha(alpha)


def _barnacle(c, m, r, seed, dx, dy):
    """A low dome on the shell: its shadow, its skirt, then the six plates on top."""
    for f, rad, col in ((0.0, 1.16, (0.15, 0.08, 0.04, 0.45)), (0.0, 1.05, (*INK, 1)), (0.5, 0.99, (*hexc("#c8b698")[:3], 1)), (1.0, 0, None)):
        c.save()
        c.transform(cairo.Matrix(m[0], m[1], m[2], m[3], m[4] + dx * f, m[5] + dy * f))
        if col:
            c.arc(0, 0, r * rad, 0, TAU)
            c.set_source_rgba(*col)
            c.fill()
        else:
            draw_barnacle_top(c, r * 0.88, seed)
        c.restore()


def _eye(c, m, blink, look):
    """A dark, gentle eye under a heavy lid, lying on the side of her head. Local: x to the beak, y down on screen."""
    c.save()
    c.transform(cairo.Matrix(*m))
    if m[3] < 0:
        c.scale(1, -1)
    R = 3.5
    c.save()
    c.scale(1.28, 1.16)
    c.arc(0, 0, R, 0, TAU)
    c.restore()
    c.set_source_rgb(*hexc("#6b3f2a")[:3])
    c.fill()
    if blink is True or (not isinstance(blink, bool) and blink > 0.8):
        c.arc(0, 0, R * 1.02, 0, TAU)
        c.set_source_rgb(*hexc("#c08a58")[:3])
        c.fill()
        c.move_to(-R, 0.2)
        c.curve_to(-R * 0.4, R * 0.55, R * 0.4, R * 0.55, R, 0.2)
        c.set_source_rgb(*INK)
        c.set_line_width(0.55)
        c.stroke()
        c.restore()
        return
    c.arc(0, 0, R, 0, TAU)
    c.set_source_rgb(0.09, 0.05, 0.04)
    c.fill()
    lx, ly = look[0] * 0.55, look[1] * 0.55
    c.arc(lx, ly, R * 0.80, 0, TAU)
    g = cairo.RadialGradient(lx, ly + R * 0.3, 0.2, lx, ly, R * 0.82)
    g.add_color_stop_rgb(0, *hexc("#8a5a34")[:3])
    g.add_color_stop_rgb(1, *hexc("#3c2416")[:3])
    c.set_source(g)
    c.fill()
    c.arc(lx, ly, R * 0.50, 0, TAU)
    c.set_source_rgb(0.04, 0.02, 0.02)
    c.fill()
    for dx, dy, r, a in ((-0.30, -0.36, 0.27, 0.97), (0.30, 0.32, 0.12, 0.8)):
        c.arc(lx + dx * R, ly + dy * R, r * R, 0, TAU)
        c.set_source_rgba(1, 1, 1, a)
        c.fill()
    lid = 0.0 if isinstance(blink, bool) else blink                       # the heavy upper lid
    yl = -R * (0.62 - 1.2 * lid)
    c.move_to(-R * 1.30, R * 0.12)
    c.curve_to(-R * 1.05, -R * 1.42, R * 0.85, -R * 1.50, R * 1.26, -R * 0.16)
    c.curve_to(R * 0.75, yl - R * 0.30, -R * 0.55, yl - R * 0.24, -R * 1.30, R * 0.12)
    c.close_path()
    c.set_source_rgb(*hexc("#b27a4c")[:3])
    c.fill_preserve()
    c.set_source_rgb(*INK)
    c.set_line_width(0.42)
    c.stroke()
    c.move_to(-R * 0.95, R * 0.75)
    c.curve_to(-R * 0.3, R * 1.22, R * 0.5, R * 1.18, R * 1.05, R * 0.6)
    c.set_source_rgba(*INK, 0.7)
    c.set_line_width(0.34)
    c.stroke()
    c.restore()
