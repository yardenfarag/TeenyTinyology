"""PEACHES — the kitten (domestic cat, *Felis catus*, female, ten weeks old). A dilute calico: white with soft blue-grey
and peach patches, milky blue-green eyes, pink nose, pink-lined ears too big for her head. Playful, wobbly, easily
distracted. Not Mochi: short-legged, round-bellied, patched, with a kitten's face.

Must-haves (from photos of 8-11 week old kittens, sitting, standing and walking):
  1. big head: about 0.6 of her body length wide, round, with a high forehead and a very short muzzle
  2. ears big and wide-set, nearly as tall as the skull, with the open side turned forward and out, pink inside
  3. eyes low on the face, round and far apart; at ten weeks the blue is turning green
  4. short thick legs: the belly hangs at about 0.4 of the shoulder height; small round paws, four toes showing
  5. front legs: elbow at the belly line, bending back; hind legs: knee forward, hock (heel) pointing back
  6. round belly, slightly arched back, no waist
  7. sitting: rump and whole hind foot flat on the ground, front legs straight, the back one long curve
  8. tail short and pointed, thick at the root, carried straight up when she is happy
  9. calico patches with ragged, furry edges; white muzzle, chest, belly and paws
 10. walking: the feet land hind-left, front-left, hind-right, front-right; a planted foot doesn't slide

draw(c, st, x, y, s, ...) — side view facing right, (x, y) = ground under her middle (always face her right: her coat is not
      the same on both sides).
  sit 0 standing .. 1 sitting · walk = cycles walked (move her by WALK_STEP * s px per cycle) · scratch 0..1 near hind foot up
  behind her ear, rake -1..1 its stroke · bat 0..1 front paw lifted, swing -1..1 · crouch 0..1 chest down, rump up ·
  stretch 0..1 in the air: front legs out ahead, hind legs out behind · lift px off the ground · pitch body tilt
  head: yaw (radians, 0 = at the camera, 1.2 = side view), nod (+ down), tilt (roll) · eyes 0..1 · ear -1..1 · mouth 0..1
  tail 0 along the ground .. 1 straight up, sway phase · patch 0 furry .. 1 bald · glow 0..1 (only the glowing hairs: draw_glow)
head_world(...), patch_world(...) — where her head and the bald patch are, with the same pose arguments.
draw_head(c, st, x, y, s, ...) — the head alone.
"""
import math

import cairo
import numpy as np

from engine.core import TAU, Palette, clamp, ease, ellipse, hexc, lerp, mix, rng, shade, smooth_path

NAME = "Peaches"
SPECIES = "kitten"
WHITE = Palette("#fbf4ea", "#fffdf8", "#d9c9b8", "#8c7767")
WHITE_FAR = Palette("#dccfc2", "#ece2d8", "#b5a495", "#75655a")
GREY, GREY_D, GREY_L = hexc("#8f97a6"), hexc("#6b7283"), hexc("#b3bac6")
PEACH, PEACH_D, PEACH_L = hexc("#efb489"), hexc("#d4905f"), hexc("#fad3b3")
SHADE = hexc("#b9a7a0")
PINK = hexc("#f0aaa4")
NOSE = hexc("#e58f8c")
IRIS, IRIS_L = hexc("#6fa6ad"), hexc("#b9dcd6")
INK = hexc("#3a2a24")
SKIN = hexc("#f1c9b8")
GLOW = hexc("#9dff4a")

WALK_STEP = 150.0          # local px she moves per walk cycle (4 steps)
DUTY = 0.68                # share of the cycle a foot is on the ground
R_PATCH = 17.0             # radius of the bald patch on her head


# ================================================================ small geometry
def _ik(p, q, a, b, side):
    """Middle joint of a two-bone limb from p to q; side +1/-1 picks which way it bends."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    d = clamp(math.hypot(dx, dy), abs(a - b) + 1, a + b - 0.5)
    base = math.atan2(dy, dx)
    k = math.acos(clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1))
    return p[0] + a * math.cos(base + side * k), p[1] + a * math.sin(base + side * k)


def _reach(p, q, lim):
    """q pulled back so that it is at most lim from p."""
    d = math.dist(p, q)
    if d <= lim:
        return q
    return lerp(p[0], q[0], lim / d), lerp(p[1], q[1], lim / d)


def _tube(pts, rad, n=9):
    """Closed outline round a polyline with a radius at every point (round ends). Same number of points every frame."""
    P = np.array(pts, float)
    R = np.array(rad, float)
    t = np.gradient(P, axis=0)
    t /= np.maximum(np.linalg.norm(t, axis=1), 1e-6)[:, None]
    nrm = np.stack([-t[:, 1], t[:, 0]], 1)
    a, b = P + nrm * R[:, None], P - nrm * R[:, None]
    a1 = math.atan2(nrm[-1][1], nrm[-1][0])
    cap1 = [(P[-1][0] + R[-1] * math.cos(a1 - math.pi * k / n), P[-1][1] + R[-1] * math.sin(a1 - math.pi * k / n)) for k in range(1, n)]
    a0 = math.atan2(-nrm[0][1], -nrm[0][0])
    cap0 = [(P[0][0] + R[0] * math.cos(a0 - math.pi * k / n), P[0][1] + R[0] * math.sin(a0 - math.pi * k / n)) for k in range(1, n)]
    return [tuple(p) for p in a] + cap1 + [tuple(p) for p in b[::-1]] + cap0


def _curve(keys, n):
    """n points on a smooth curve through the key points (Catmull-Rom); keys may carry a radius as third value."""
    K = np.array(keys, float)
    m = len(K) - 1
    out = []
    for i in range(n):
        u = i / (n - 1) * m
        j = min(int(u), m - 1)
        f = u - j
        p0, p1, p2, p3 = K[max(0, j - 1)], K[j], K[j + 1], K[min(m, j + 2)]
        out.append(0.5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3))
    return np.array(out)


class Shape(list):
    """Points of one closed outline, plus how long the fur stands off it (0 = smooth, like a paw)."""

    def __init__(self, pts, fur=0.0, seed=0):
        super().__init__([(float(p[0]), float(p[1])) for p in pts])
        self.fur, self.seed = fur, seed

    def __call__(self, cc):
        cc.move_to(*self[0])
        for q in self[1:]:
            cc.line_to(*q)
        cc.close_path()


def _poly(pts):
    return Shape(pts)


def _furry(pts, amp, every, seed, lean=0.7):
    """A slightly ragged closed outline, for the edge of a patch of colour. Deterministic per seed, so it doesn't boil."""
    P = np.array(list(pts) + [pts[0]], float)
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    n = max(8, int(round(d[-1] / every)))
    r = rng(seed)
    out = []
    for i in range(n):
        u = d[-1] * i / n
        x, y = np.interp(u, d, P[:, 0]), np.interp(u, d, P[:, 1])
        out.append((x + amp * r.uniform(-1, 1), y + amp * r.uniform(-1, 1)))
    return out


def _edge_hairs(sh):
    """Short hairs lying along the outline and standing off it a little, a fixed number per shape (no boiling)."""
    if not sh.fur:
        return None
    P = np.array(sh + [sh[0]], float)
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    n = sh.n if getattr(sh, "n", 0) else max(12, int(round(d[-1] / 4.6)))
    rg = np.random.default_rng(sh.seed)
    u = (np.arange(n) + rg.uniform(-0.45, 0.45, n)) / n * d[-1]
    L, off = rg.uniform(9, 17, n), sh.fur * rg.uniform(0.2, 1.0, n)
    at = lambda q: np.stack([np.interp(q % d[-1], d, P[:, 0]), np.interp(q % d[-1], d, P[:, 1])], 1)
    a, m, e = at(u), at(u + L * 0.55), at(u + L)
    t = at(u + L + 1.5) - at(u + L - 1.5)
    t /= np.maximum(np.linalg.norm(t, axis=1), 1e-6)[:, None]
    area = float(np.sum(P[:-1, 0] * P[1:, 1] - P[1:, 0] * P[:-1, 1]))
    nrm = np.stack([t[:, 1], -t[:, 0]], 1) * (1 if area > 0 else -1)
    return a, m + nrm * (off * 0.25)[:, None], e + nrm * off[:, None]


def _cover(c, paths, col):
    for p in paths:
        c.new_path()
        p(c)
        c.set_source_rgba(*col)
        c.fill()


def _shape(c, st, paths, pal, cx, cy, r, seed, ink=0.86):
    """One body from several shapes: one furry outline, one continuous coat, no seams where they overlap."""
    hairs = [h for h in (_edge_hairs(p) for p in paths if isinstance(p, Shape)) if h]
    mask = _clip(c, paths)

    def brush(w, col, al):
        for a, m, e in hairs:
            for i in range(len(a)):
                c.move_to(*a[i])
                c.curve_to(*m[i], *m[i], *e[i])
        c.set_source_rgba(*col[:3], al)
        c.set_line_width(w)
        c.stroke()
    c.push_group()                                            # ---- the ink line: a thin contour with hairs along it
    for p in paths:
        c.new_path()
        p(c)
        c.set_source_rgba(*INK[:3], ink)
        c.set_line_width(5.0 if getattr(p, "fur", 0) else 5.8)
        c.stroke()
    brush(2.7, INK, ink)
    c.save()
    c.set_operator(cairo.OPERATOR_DEST_OUT)
    c.set_source_rgba(0, 0, 0, 1)
    c.mask(mask)
    c.restore()
    line = c.pop_group()
    _cover(c, paths, pal.base)
    c.set_source(line)
    c.paint()
    c.push_group()                                            # ---- a light watercolour wash over the solid coat
    rnd = rng(seed)
    for _ in range(16):
        ellipse(c, cx + rnd.uniform(-r, r), cy + rnd.uniform(-r, r), rnd.uniform(r * 0.15, r * 0.5), rnd.uniform(r * 0.1, r * 0.4), rnd.uniform(0, 3))
        c.set_source_rgba(*mix(pal.base, pal.dark, rnd.uniform(0.1, 0.7))[:3], 0.07)
        c.fill()
    g = cairo.LinearGradient(cx - r * 0.2, cy - r, cx + r * 0.1, cy + r)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.20)
    g.add_color_stop_rgba(0.45, 1, 1, 1, 0)
    g.add_color_stop_rgba(1, *hexc("#8d6f72")[:3], 0.30)
    c.set_source(g)
    c.paint()
    c.pop_group_to_source()
    c.mask(mask)


def _clip(c, paths):
    """The union of the paths, as a mask."""
    c.push_group()
    _cover(c, paths, (1, 1, 1, 1))
    return c.pop_group()


def _inside(poly, x, y):
    ok, n = False, len(poly)
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i - 1], poly[i]
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            ok = not ok
    return ok


# ================================================================ the coat
# body patches in spine coordinates: u 0 = rump .. 1 = shoulders, v -1 = along the back .. 1 = belly
BODY_PATCH = [
    ("grey", [(0.50, -1.3), (0.98, -1.3), (1.06, -0.55), (0.90, 0.02), (0.74, 0.16), (0.60, -0.10), (0.48, -0.45)]),
    ("peach", [(0.16, -1.3), (0.53, -1.3), (0.50, -0.50), (0.56, 0.02), (0.42, 0.34), (0.26, 0.18), (0.16, -0.35)]),
    ("grey", [(-0.60, -1.5), (0.19, -1.4), (0.18, -0.40), (0.22, 0.02), (0.08, 0.26), (-0.06, 0.16), (-0.24, 0.30), (-0.60, 0.20)]),
]
TONES = {"grey": (GREY, GREY_D, GREY_L), "peach": (PEACH, PEACH_D, PEACH_L), "white": (hexc("#eadfd2"), hexc("#d2c2b3"), hexc("#fffdf8"))}


def _tone_at(patches, x, y):
    for kind, poly in patches:
        if _inside(poly, x, y):
            return kind
    return "white"


def _body_hairs():
    r = rng(77)
    groups = {}
    for i in range(760):
        u, v = r.uniform(-0.42, 1.10), r.uniform(-1.0, 0.98)
        kind = _tone_at(BODY_PATCH, u, v)
        if kind == "white" and r.random() < 0.45:
            continue
        j = r.choice((0, 1, 1, 2, 2))
        L = r.uniform(0.7, 1.3)
        groups.setdefault((kind, j), []).append((u, v, u - 0.075 * L, v + 0.10 * L + 0.05 * r.uniform(-1, 1)))
    return {k: np.array(v) for k, v in groups.items()}


_HAIRS = {}


def _hairs(name, fn):
    if name not in _HAIRS:
        _HAIRS[name] = fn()
    return _HAIRS[name]


def _strokes(c, a, b, col, w, alpha, bow=0.0):
    for (x0, y0), (x1, y1) in zip(a, b):
        c.move_to(x0, y0)
        if bow:
            mx, my = (x0 + x1) / 2 + (y1 - y0) * bow, (y0 + y1) / 2 - (x1 - x0) * bow
            c.curve_to(mx, my, mx, my, x1, y1)
        else:
            c.line_to(x1, y1)
    c.set_source_rgba(*col[:3], alpha)
    c.set_line_width(w)
    c.stroke()


# ================================================================ the head: a small 3D rig, so it can turn without squashing
RX, RY, RZ = 61.0, 52.0, 57.0


def _rot(p, yaw, nod):
    p = np.asarray(p, float)
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    cy, sy, cn, sn = math.cos(yaw), math.sin(yaw), math.cos(nod), math.sin(nod)
    x2, z2 = x * cy + z * sy, -x * sy + z * cy
    return np.stack([x2, y * cn + z2 * sn, -y * sn + z2 * cn], -1)


def _sph(lon, lat, k=1.0):
    """A point on the skull: lon to the viewer's right when she faces us, lat up; degrees."""
    lo, la = np.radians(lon), np.radians(lat)
    return np.stack([RX * k * np.sin(lo) * np.cos(la), -RY * k * np.sin(la), RZ * k * np.cos(lo) * np.cos(la)], -1)


HEAD_PATCH = [   # lon, lat outlines: grey over her right side (viewer's left), peach over the other
    ("grey", [(-8, 86), (-10, 62), (-13, 42), (-14, 24), (-20, 6), (-32, -10), (-52, -18), (-76, -14), (-104, 4), (-135, 30), (-150, 70)]),
    ("peach", [(8, 86), (9, 60), (13, 44), (18, 30), (34, 22), (52, 4), (74, 0), (104, 6), (135, 30), (150, 70)]),
]
SPOT = (-46, 31)           # lon, lat of the bald patch: her right temple, between eye and ear


def _head_hairs():
    r = rng(78)
    groups = {}
    for i in range(560):
        lon, lat = r.uniform(-150, 150), math.degrees(math.asin(r.uniform(-0.75, 1.0)))
        kind = _tone_at(HEAD_PATCH, lon, lat)
        if kind == "white" and (r.random() < 0.5 or (abs(lon) < 34 and lat < 6)):
            continue
        if math.hypot((lon - SPOT[0]) * math.cos(math.radians(lat)), lat - SPOT[1]) < 19:
            continue
        j = r.choice((0, 1, 1, 2, 2))
        a = math.atan2(lat + 14, lon + 1e-3)                  # out from the nose
        L = r.uniform(7, 13)
        groups.setdefault((kind, j), []).append((lon, lat, lon + L * math.cos(a) / max(0.35, math.cos(math.radians(lat))), min(89, lat + L * math.sin(a))))
    return {k: np.array(v) for k, v in groups.items()}


def _spot_ring(k, n=30, jag=0.0, seed=3):
    r = rng(seed)
    out = []
    for i in range(n):
        a = TAU * i / n
        q = k * R_PATCH * (1 + jag * r.uniform(-1, 1)) / RX * 57.3
        out.append((SPOT[0] + q * math.cos(a) / math.cos(math.radians(SPOT[1])), SPOT[1] + q * math.sin(a)))
    return out


def _proj_poly(lonlat, yaw, nod, k=1.0):
    """Outline on the skull, projected; parts that are round the back slide to the rim."""
    a = np.array(lonlat, float)
    # more points along each edge, so that it bends with the skull
    b = np.concatenate([a[:, None] + (np.roll(a, -1, 0) - a)[:, None] * (np.arange(4) / 4)[None, :, None]], 1).reshape(-1, 2) if len(a) < 20 else a
    q = _rot(_sph(b[:, 0], b[:, 1], k), yaw, nod)
    out = []
    for x, y, z in q:
        if z < 0:
            m = math.hypot(x / RX, y / RY) or 1e-6
            f = lerp(1.0, 1.25 / m, min(1.0, -z / 14))
            x, y = x * f, y * f
        out.append((x, y))
    return out, q[:, 2]


def _ear_pts(side, yaw, nod, ear):
    tw = 0.16 * ear
    base = np.array([(side * 10, -46, 14), (side * 59, -14, 9), (side * 34, -40, -30)], float)
    tip = np.array((side * (57 + 60 * tw), -97 + 36 * abs(tw), -2 - 60 * tw), float)
    b = _rot(base, yaw, nod)
    t = _rot(tip, yaw, nod)
    return b, t


def _ear(c, st, side, yaw, nod, ear, pal, seed):
    b, t = _ear_pts(side, yaw, nod, ear)
    mid = b[:, :2].mean(0)
    ax = t[:2] - mid
    ln = math.hypot(*ax) or 1
    ax = ax / ln
    perp = np.array((-ax[1], ax[0]))
    off = (b[:, :2] - mid) @ perp
    lo, hi = mid + perp * off.min(), mid + perp * off.max()

    def path(cc):
        cc.move_to(*(lo - ax * 14))
        cc.line_to(*lo)
        p = lo + ax * ln * 0.52 - perp * 4.5
        cc.curve_to(*p, *(t[:2] - ax * 13 - perp * 6), *(t[:2] - perp * 1.5))
        cc.curve_to(*(t[:2] + ax * 2), *(t[:2] + ax * 2), *(t[:2] + perp * 1.5))
        q = hi + ax * ln * 0.52 + perp * 4.5
        cc.curve_to(*(t[:2] - ax * 13 + perp * 6), *q, *hi)
        cc.line_to(*(hi - ax * 14))
        cc.close_path()
    c.new_path()
    path(c)
    outline = Shape([q for k, q in c.copy_path_flat() if k in (cairo.PATH_MOVE_TO, cairo.PATH_LINE_TO)], 1.6, seed)
    c.new_path()
    outline.n = 54
    _shape(c, st, [outline], pal, *(mid + ax * ln * 0.4), 46, seed)
    # the open side: from the two front corners of the base up to the tip
    f0, f1 = b[0][:2], b[1][:2]
    cr = (f1[0] - f0[0]) * (t[1] - f0[1]) - (f1[1] - f0[1]) * (t[0] - f0[0])
    if cr * side < 0:
        w = math.dist(f0, f1)
        if w > 5:
            m = (f0 + f1) / 2
            q0, q1, tt = f0 + (m - f0) * 0.24, f1 + (m - f1) * 0.24, m + (t[:2] - m) * 0.86
            c.save()
            path(c)
            c.clip()
            c.move_to(*(q0 + (m - t[:2]) * 0.05))
            c.curve_to(*(lerp(q0[0], tt[0], 0.5) + (q0[0] - m[0]) * 0.28, lerp(q0[1], tt[1], 0.5)), *(tt + (q0 - m) * 0.12), *tt)
            c.curve_to(*(tt + (q1 - m) * 0.12), *(lerp(q1[0], tt[0], 0.5) + (q1[0] - m[0]) * 0.28, lerp(q1[1], tt[1], 0.5)), *(q1 + (m - t[:2]) * 0.05))
            c.close_path()
            g = cairo.LinearGradient(*tt, *m)
            g.add_color_stop_rgba(0, *mix(PINK, (1, 1, 1, 1), 0.25)[:3], 0.95)
            g.add_color_stop_rgba(1, *hexc("#cf8079")[:3], 0.95)
            c.set_source(g)
            c.fill()
            r = rng(seed)                                    # pale tufts from the inner edge
            a0 = [(lerp(q0[0], m[0], 0.5 * u), lerp(q0[1], m[1], 0.5 * u) + 8) for u in [r.random() for _ in range(11)]]
            b0 = [(p[0] + (tt[0] - m[0]) * r.uniform(0.25, 0.55) + side * w * r.uniform(0.05, 0.4), p[1] + (tt[1] - m[1]) * r.uniform(0.35, 0.7)) for p in a0]
            _strokes(c, a0, b0, hexc("#fffaf2"), 2.4, 0.85, 0.12)
            c.restore()


def _eye(c, p, n, r, open_, look, roll=0.0):
    """A kitten's eye: round, dark-rimmed, milky blue-green, big soft pupil. n = how squarely it faces us."""
    x, y = p
    w = max(0.35, n) * r
    h = r * 1.04
    c.save()
    c.translate(x, y)
    if open_ < 0.12:
        c.move_to(-w, -1)
        c.curve_to(-w * 0.5, 6, w * 0.5, 6, w, -1)
        c.set_source_rgba(*INK[:3], 0.95)
        c.set_line_width(3.4)
        c.stroke()
        c.restore()
        return

    def lids(cc, k=1.0):
        up, dn = h * k * open_, h * k * (0.45 + 0.55 * open_)
        cc.move_to(-w * k, 1.5)
        cc.curve_to(-w * k * 0.92, -up * 1.18, w * k * 0.92, -up * 1.18, w * k, 1.5)
        cc.curve_to(w * k * 0.80, dn * 1.25, -w * k * 0.80, dn * 1.25, -w * k, 1.5)
        cc.close_path()
    lids(c, 1.20)
    c.set_source_rgba(*INK[:3], 0.94)
    c.fill()
    c.save()
    lids(c)
    c.clip()
    g = cairo.RadialGradient(0, h * 0.35, r * 0.15, 0, 0, r * 1.15)
    g.add_color_stop_rgba(0, *IRIS_L)
    g.add_color_stop_rgba(0.75, *IRIS)
    g.add_color_stop_rgba(1, *shade(IRIS, -0.35))
    c.set_source(g)
    c.paint()
    lx, ly = look[0] * w * 0.26, look[1] * h * 0.22
    ellipse(c, lx, ly, w * 0.60, h * 0.70)
    c.set_source_rgba(0.07, 0.05, 0.07, 1)
    c.fill()
    g = cairo.LinearGradient(0, -h, 0, 0)                    # the upper lid's shade
    g.add_color_stop_rgba(0, 0.1, 0.05, 0.08, 0.45)
    g.add_color_stop_rgba(1, 0.1, 0.05, 0.08, 0)
    c.set_source(g)
    c.paint()
    ellipse(c, lx - w * 0.26, ly - h * 0.34, w * 0.25, h * 0.25)
    c.set_source_rgba(1, 1, 1, 0.97)
    c.fill()
    ellipse(c, lx + w * 0.26, ly + h * 0.34, w * 0.12, h * 0.12)
    c.set_source_rgba(1, 1, 1, 0.7)
    c.fill()
    c.restore()
    c.restore()


def _head_shapes(yaw, nod):
    ca, sa = math.cos(yaw), math.sin(yaw)
    rx = math.hypot(RX * ca, RZ * sa)
    skull = [(rx * math.cos(a), RY * math.sin(a)) for a in [TAU * i / 60 for i in range(60)]]
    out = [Shape(skull, 3.0, 5)]
    for side in (-1, 1):                                     # cheeks
        q = _rot((side * 34, 15, 12), yaw, nod)
        out.append(Shape([(q[0] + 31 * math.cos(a), q[1] + 28 * math.sin(a)) for a in [TAU * i / 40 for i in range(40)]], 6.0, 9 + side))
    for (p, r0, r1) in (((0, 21, 48), 26, 20), ((0, 32, 42), 17, 14)):   # muzzle, chin
        q = _rot(p, yaw, nod)
        out.append(Shape([(q[0] + r0 * math.cos(a), q[1] + r1 * math.sin(a)) for a in [TAU * i / 36 for i in range(36)]], 1.2, 12))
    return out


def _regrown(c, yaw, nod, k, vis):
    """The new coat over the place where the patch was: the same strokes as the fur round it, growing longer with k."""
    r = rng(47)
    for col, w, al in ((GREY_D, 2.2, 0.5), (GREY, 2.6, 0.9), (GREY_L, 1.7, 0.75)):
        a, b = [], []
        for i in range(22):
            q, v = 19 * math.sqrt(r.random()), r.uniform(0, TAU)
            lon, lat = SPOT[0] + q * math.cos(v) / math.cos(math.radians(SPOT[1])), SPOT[1] + q * math.sin(v)
            d = math.atan2(lat + 14, lon + 1e-3)
            L = r.uniform(7, 12) * k
            p0, p1 = _rot(_sph(lon, lat), yaw, nod), _rot(_sph(lon + L * math.cos(d) / 0.86, lat + L * math.sin(d), 1.01), yaw, nod)
            a.append(p0[:2])
            b.append(p1[:2])
        _strokes(c, a, b, col, w, al * vis * clamp(k * 1.6))


def _spot(c, yaw, nod, patch):
    """The round patch: short broken hairs, pale scaly skin. patch fades back to fur as it regrows."""
    ring, zz = _proj_poly(_spot_ring(1.0, jag=0.07), yaw, nod, 1.0)
    z = float(np.median(zz))
    vis = clamp(z / 12 + 0.4)
    if vis <= 0:
        return
    if patch < 0.99:
        _regrown(c, yaw, nod, 1 - patch, vis)
    if patch <= 0.01:
        return
    cen = np.mean(np.array(ring), 0)
    c.save()
    soft, _ = _proj_poly(_spot_ring(1.20, jag=0.05, seed=8), yaw, nod, 1.0)      # the thin fur round it
    c.new_path()
    _poly(soft)(c)
    c.set_source_rgba(*mix(GREY_L, SKIN, 0.35)[:3], 0.75 * patch * vis)
    c.fill()
    c.new_path()
    _poly(ring)(c)
    g = cairo.RadialGradient(*cen, 2, *cen, R_PATCH * 1.1)
    g.add_color_stop_rgba(0, *SKIN[:3], patch * vis)
    g.add_color_stop_rgba(0.7, *SKIN[:3], patch * vis)
    g.add_color_stop_rgba(1, *hexc("#e3a596")[:3], patch * vis)
    c.set_source(g)
    c.fill_preserve()
    c.clip()
    r = rng(41)
    a, b = [], []
    for i in range(24):                                      # stubble
        q, w = R_PATCH * math.sqrt(r.random()) * 0.98, r.uniform(0, TAU)
        lon, lat = SPOT[0] + math.degrees(q / RX) * math.cos(w) / 0.86, SPOT[1] + math.degrees(q / RX) * math.sin(w)
        p0, p1 = _rot(_sph(lon, lat), yaw, nod), _rot(_sph(lon - 3.2, lat + 3.2, 1.02), yaw, nod)
        a.append(p0[:2])
        b.append(p1[:2])
    _strokes(c, a, b, GREY_D, 1.2, 0.55 * patch * vis)
    for i in range(9):                                       # fine pale scale
        q, w = R_PATCH * math.sqrt(r.random()) * 0.9, r.uniform(0, TAU)
        p = _rot(_sph(SPOT[0] + math.degrees(q / RX) * math.cos(w) / 0.86, SPOT[1] + math.degrees(q / RX) * math.sin(w)), yaw, nod)
        ellipse(c, p[0], p[1], r.uniform(1.1, 2.0), r.uniform(0.8, 1.2), r.uniform(0, 3))
        c.set_source_rgba(1, 0.97, 0.93, 0.8 * patch * vis)
        c.fill()
    c.restore()
    # hairs round the rim lean over the edge
    a, b = [], []
    for i in range(34):
        w = TAU * i / 34
        q = math.degrees(R_PATCH / RX)
        p0 = _rot(_sph(SPOT[0] + 1.28 * q * math.cos(w) / 0.86, SPOT[1] + 1.28 * q * math.sin(w)), yaw, nod)
        p1 = _rot(_sph(SPOT[0] + (0.90 + 0.12 * (i % 3)) * q * math.cos(w + 0.10) / 0.86, SPOT[1] + (0.90 + 0.12 * (i % 3)) * q * math.sin(w + 0.10), 1.02), yaw, nod)
        a.append(p0[:2])
        b.append(p1[:2])
    _strokes(c, a[::2], b[::2], GREY, 2.2, 0.9 * vis)
    _strokes(c, a[1::2], b[1::2], GREY_D, 1.5, 0.6 * vis)


def _glow_hairs(c, yaw, nod, k, t=0.0):
    """Only the glowing hairs, for painting over a darkened scene: single hairs in and round the bald patch."""
    r = rng(43)
    vis = clamp(float(_rot(_sph(*SPOT), yaw, nod)[2]) / 12 + 0.4) * k
    if vis <= 0:
        return
    lines = []
    for i in range(52):
        q, w = math.degrees(R_PATCH / RX) * r.uniform(0.35, 1.42), r.uniform(0, TAU)
        lon, lat = SPOT[0] + q * math.cos(w) / 0.86, SPOT[1] + q * math.sin(w)
        L = r.uniform(7, 14)
        p0, p1 = _rot(_sph(lon, lat), yaw, nod), _rot(_sph(lon - L * 0.75, lat + L * 0.7, 1.03), yaw, nod)
        pm = _rot(_sph(lon - L * 0.28, lat + L * 0.42, 1.03), yaw, nod)
        lines.append((p0[:2], pm[:2], p1[:2], 0.75 + 0.25 * math.sin(t * 2.2 + i * 1.7)))
    cen = _rot(_sph(*SPOT), yaw, nod)
    c.save()
    c.set_operator(cairo.OPERATOR_ADD)
    g = cairo.RadialGradient(cen[0], cen[1], 2, cen[0], cen[1], R_PATCH * 2.6)
    g.add_color_stop_rgba(0, *GLOW[:3], 0.34 * vis)
    g.add_color_stop_rgba(1, *GLOW[:3], 0)
    c.set_source(g)
    c.arc(cen[0], cen[1], R_PATCH * 2.6, 0, TAU)
    c.fill()
    c.restore()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for w, a, col in ((4.4, 0.20, GLOW), (1.5, 0.95, GLOW), (0.6, 0.9, hexc("#efffd0"))):
        for p0, pm, p1, f in lines:
            c.move_to(*p0)
            c.curve_to(*pm, *pm, *p1)
            c.set_source_rgba(*col[:3], a * f * vis)
            c.set_line_width(w)
            c.stroke()


def draw_head(c, st, x, y, s=1.0, yaw=0.35, nod=0.0, tilt=0.0, eyes=1.0, look=(0.0, 0.0), ear=0.0, mouth=0.0, happy=0.5, patch=1.0):
    """Her head, centred on the skull at (x, y)."""
    c.save()
    c.translate(x, y)
    c.rotate(tilt)
    c.scale(s, s)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)

    def P(p):
        return _rot(p, yaw, nod)
    pals = {-1: Palette(GREY, GREY_L, GREY_D), 1: Palette(PEACH, PEACH_L, PEACH_D)}
    order = (1, -1) if yaw > 0 else (-1, 1)                   # the far ear first
    for side in order:
        _ear(c, st, side, yaw, nod, ear if side == -1 else 0.6 * ear, pals[side], 620 + side)

    shapes = _head_shapes(yaw, nod)
    _shape(c, st, shapes, WHITE, 0, -4, 78, 630)
    mask = _clip(c, shapes)
    c.push_group()                                            # ---- the coat, clipped to the head
    for kind, poly in HEAD_PATCH:
        pts, _ = _proj_poly(poly, yaw, nod, 1.02)
        base = TONES[kind][0]
        c.new_path()
        _poly(pts)(c)
        c.set_source_rgba(*base[:3], 0.96)
        c.fill()
    for (kind, j), h in _hairs("head", _head_hairs).items():
        a, b = P(_sph(h[:, 0], h[:, 1], 1.02)), P(_sph(h[:, 2], h[:, 3], 1.02))
        ok = a[:, 2] > 3
        _strokes(c, a[ok, :2], b[ok, :2], TONES[kind][j], 2.5 if j != 1 else 2.0, 0.60 if kind != "white" else 0.42, 0.10)
    g = cairo.RadialGradient(-10, -30, 20, 0, 6, 84)          # roundness
    g.add_color_stop_rgba(0, 1, 1, 1, 0.16)
    g.add_color_stop_rgba(0.55, 1, 1, 1, 0)
    g.add_color_stop_rgba(1, *hexc("#6a4b4a")[:3], 0.30)
    c.set_source(g)
    c.paint()
    _spot(c, yaw, nod, patch)
    # ---- muzzle: two soft pads, chin
    for sd in (-1, 1):
        q = P((sd * 11.5, 23, 63))
        if q[2] < -6:
            continue
        g = cairo.RadialGradient(q[0] - 2, q[1] - 4, 0, q[0], q[1], 17)
        g.add_color_stop_rgba(0, 1, 1, 1, 1)
        g.add_color_stop_rgba(0.6, 1, 0.99, 0.96, 0.9)
        g.add_color_stop_rgba(1, 1, 0.99, 0.96, 0)
        c.set_source(g)
        ellipse(c, q[0], q[1], 17, 14)
        c.fill()
    c.pop_group_to_source()
    c.mask(mask)

    # ---- eyes
    for sd in (-1, 1):
        nrm = _rot((math.sin(math.radians(24 * sd)), 0.0, math.cos(math.radians(24))), yaw, nod)
        q = P((sd * 27, -1, 48))
        if nrm[2] > 0.24:
            _eye(c, (q[0], q[1]), nrm[2], 13.6, eyes, look)
    # ---- nose, mouth
    n, m0 = P((0, 11, 73)), P((0, 22, 73))
    nw = 8.2 * max(0.45, math.cos(yaw))
    if mouth > 0.02:
        q = P((0, 30, 62))
        ellipse(c, q[0], q[1] + 3 * mouth, 8 * max(0.5, math.cos(yaw)), 3 + 8 * mouth)
        c.set_source_rgba(*hexc("#8e3b44"))
        c.fill()
        ellipse(c, q[0], q[1] + 7 * mouth, 5 * max(0.5, math.cos(yaw)), 4 * mouth)
        c.set_source_rgba(*hexc("#ef9097"))
        c.fill()
    c.move_to(n[0] - nw, n[1] - 3.5)
    c.curve_to(n[0] - nw * 0.5, n[1] - 6.5, n[0] + nw * 0.5, n[1] - 6.5, n[0] + nw, n[1] - 3.5)
    c.curve_to(n[0] + nw * 0.8, n[1] + 2, n[0] + nw * 0.3, n[1] + 5, n[0], n[1] + 5.5)
    c.curve_to(n[0] - nw * 0.3, n[1] + 5, n[0] - nw * 0.8, n[1] + 2, n[0] - nw, n[1] - 3.5)
    c.close_path()
    c.set_source_rgba(*NOSE)
    c.fill_preserve()
    c.set_source_rgba(*hexc("#a4585a")[:3], 0.7)
    c.set_line_width(1.3)
    c.stroke()
    ellipse(c, n[0] - nw * 0.25, n[1] - 3.4, nw * 0.32, 1.2)
    c.set_source_rgba(1, 1, 1, 0.6)
    c.fill()
    c.move_to(n[0], n[1] + 5.5)
    c.line_to(m0[0], m0[1] + 1)
    for sd in (-1, 1):
        e = P((sd * (13 + 2 * happy), 26 - 3.5 * happy, 60))
        if sd * math.sin(yaw) > 0.8:
            continue
        c.move_to(m0[0], m0[1] + 1)
        mid = P((sd * 7, 30.5, 66))
        c.curve_to(lerp(m0[0], mid[0], 0.5), mid[1], mid[0], mid[1], e[0], e[1])
    c.set_source_rgba(*hexc("#6a4440")[:3], 0.9)
    c.set_line_width(2.1)
    c.stroke()
    # ---- whiskers
    for sd in (-1, 1):
        vis = clamp(1.1 - 1.2 * max(0.0, sd * math.sin(yaw)))
        for k, (ex, ey) in enumerate(((46, -9), (52, 3), (46, 15))):
            p0 = P((sd * (15 + k), 20 + 4 * k, 60))
            out = sd * max(0.45, math.cos(yaw)) if sd * math.sin(yaw) >= 0 else sd * (0.7 + 0.3 * math.cos(yaw))
            e = (p0[0] + out * ex, p0[1] + ey + 3 * ear)
            c.move_to(p0[0], p0[1])
            c.curve_to(p0[0] + out * ex * 0.4, p0[1] + ey * 0.2 - 4, p0[0] + out * ex * 0.75, p0[1] + ey * 0.8 - 4, *e)
            c.set_source_rgba(1, 1, 1, 0.9 * vis)
            c.set_line_width(1.9)
            c.stroke()
    c.restore()


# ================================================================ the body rig
def _pose(sit=0.0, walk=None, scratch=0.0, rake=0.0, bat=0.0, swing=0.0, crouch=0.0, stretch=0.0, breathe=0.0, sway=0.0, tail=0.0,
          **_):
    """Joint positions in local px (ground y 0, facing right)."""
    k, sc, cr, sx = ease(sit), ease(scratch), ease(crouch), ease(stretch)
    bob = roll = 0.0
    feet = {}
    if walk is not None:
        bob = 2.6 * math.cos(2 * TAU * walk)
        roll = math.sin(TAU * walk)
    # hips and shoulders
    H = [lerp(-74, -58, k), lerp(-116, -58, k) + bob + 2.5 * roll * (walk is not None)]
    S = [lerp(58, 34, k), lerp(-120, -150, k) + bob - 2.5 * roll * (walk is not None)]
    H[1] += 2 * cr
    S[0] += 10 * cr
    S[1] += 46 * cr
    H[0] -= 6 * sx
    S[0] += 14 * sx
    S[0] -= 7 * sc
    S[1] -= 1.4 * breathe
    bend = lerp(8, 30, k) + 10 * cr - 8 * sx + 1.2 * breathe
    # feet: (x, y, heel) heel = direction of the long hind foot, from the toes back to the hock
    stand = {"hn": (-62, 0), "hf": (-88, 0), "fn": (52, 0), "ff": (78, 0)}
    seat = {"hn": (12, 0), "hf": (30, 0), "fn": (54, 0), "ff": (80, 0)}
    offs = {"hn": 0.0, "fn": 0.25, "hf": 0.5, "ff": 0.75}      # order in which the feet land
    for n in stand:
        x, y = lerp(stand[n][0], seat[n][0], k), 0.0
        lift = 0.0
        if walk is not None:
            mid = {"hn": -74, "hf": -74, "fn": 60, "ff": 60}[n]
            u = (walk - offs[n]) % 1.0
            half = WALK_STEP * DUTY / 2
            if u < DUTY:
                x = mid + lerp(half, -half, u / DUTY)
            else:
                v = (u - DUTY) / (1 - DUTY)
                x = mid + lerp(-half, half, ease(v))
                lift = math.sin(math.pi * v) ** 0.8
                y = -24 * lift
        feet[n] = [x, y, lift]
    if cr > 0:
        for n, dx in (("fn", 72), ("ff", 80), ("hn", 6), ("hf", 6)):
            feet[n][0] += dx * cr
    if sx > 0:
        for n, (tx, ty) in (("fn", (178, -98)), ("ff", (190, -118)), ("hn", (-196, -60)), ("hf", (-206, -78))):
            feet[n][0], feet[n][1] = lerp(feet[n][0], tx, sx), lerp(feet[n][1], ty, sx)
            feet[n][2] = max(feet[n][2], sx)
    # head
    hx = lerp(104, 58, k) + 16 * cr + 16 * sx - 10 * sc
    hy = lerp(-186, -232, k) + 0.6 * bob + 54 * cr + 4 * sx - 1.8 * breathe + 8 * sc
    return dict(H=H, S=S, bend=bend, feet=feet, head=(hx, hy), k=k, sc=sc, cr=cr, sx=sx, bat=ease(bat), swing=swing, rake=rake, walk=walk)


def _spine(p, n=15):
    H, S = p["H"], p["S"]
    dx, dy = S[0] - H[0], S[1] - H[1]
    d = math.hypot(dx, dy) or 1
    nx, ny = dy / d, -dx / d                                  # towards her back
    cx, cy = (H[0] + S[0]) / 2 + nx * p["bend"] * 2, (H[1] + S[1]) / 2 + ny * p["bend"] * 2
    u = np.linspace(0, 1, n)
    x = (1 - u) ** 2 * H[0] + 2 * u * (1 - u) * cx + u * u * S[0]
    y = (1 - u) ** 2 * H[1] + 2 * u * (1 - u) * cy + u * u * S[1]
    return u, x, y


def _frame(p, U, V):
    """Spine coordinates -> local px."""
    H, S = p["H"], p["S"]
    dx, dy = S[0] - H[0], S[1] - H[1]
    d = math.hypot(dx, dy) or 1
    nx, ny = dy / d, -dx / d
    cx, cy = (H[0] + S[0]) / 2 + nx * p["bend"] * 2, (H[1] + S[1]) / 2 + ny * p["bend"] * 2
    U, V = np.asarray(U, float), np.asarray(V, float)
    u = np.clip(U, 0, 1)
    x = (1 - u) ** 2 * H[0] + 2 * u * (1 - u) * cx + u * u * S[0]
    y = (1 - u) ** 2 * H[1] + 2 * u * (1 - u) * cy + u * u * S[1]
    tx = 2 * (1 - u) * (cx - H[0]) + 2 * u * (S[0] - cx)
    ty = 2 * (1 - u) * (cy - H[1]) + 2 * u * (S[1] - cy)
    ln = np.maximum(np.hypot(tx, ty), 1e-6)
    tx, ty = tx / ln, ty / ln
    over = (U - u) * d                                        # past the ends: carry on along the tangent
    r = _rad(u, V, p["k"])
    return x + tx * over + ty * (-V) * r, y + ty * over - tx * (-V) * r


def _rad(u, V, k=0.0):
    """Body radius: rounder below (the belly) than above."""
    u = np.asarray(u, float)
    back = 44 + 2 * np.sin(math.pi * u) - 4 * u
    belly = 45 + 13 * np.sin(math.pi * np.clip(u * 1.05, 0, 1)) + 2 * k
    return np.where(np.asarray(V) < 0, back, belly)


def _body_poly(p):
    u = np.linspace(0, 1, 18)
    bx, by = _frame(p, u, -np.ones_like(u))
    vx, vy = _frame(p, u, np.ones_like(u))
    out = list(zip(bx, by))
    S, H = (float(_frame(p, 1, 0)[0]), float(_frame(p, 1, 0)[1])), (float(_frame(p, 0, 0)[0]), float(_frame(p, 0, 0)[1]))

    def cap(cen, a, b, n=8):
        r0, r1 = math.dist(cen, a), math.dist(cen, b)
        a0, a1 = math.atan2(a[1] - cen[1], a[0] - cen[0]), math.atan2(b[1] - cen[1], b[0] - cen[0])
        while a1 < a0:
            a1 += TAU
        return [(cen[0] + lerp(r0, r1, i / n) * math.cos(lerp(a0, a1, i / n)), cen[1] + lerp(r0, r1, i / n) * math.sin(lerp(a0, a1, i / n))) for i in range(1, n)]
    out += cap(S, out[-1], (vx[-1], vy[-1]))
    out += list(zip(vx[::-1], vy[::-1]))
    out += cap(H, out[-1], out[0])
    return [(float(a), float(b)) for a, b in out]


def _hind(p, n):
    """hip, knee, hock, toes of a hind leg."""
    near = n == "hn"
    fx, fy, lift = p["feet"][n]
    hip = (p["H"][0] + (6 if near else 2), p["H"][1] + lerp(2, 8, p["k"]))
    # the long hind foot: flat on the ground when she sits, steep when she stands
    a = lerp(math.radians(118 - 26 * lift), math.radians(176), p["k"])
    if p["walk"] is not None and lift == 0:
        mid = -74
        a = math.radians(lerp(128, 84, clamp((mid + 51 - fx) / 102)))     # rolls over the toes as she pushes off
    a = lerp(a, math.radians(24), p["sx"])
    a = lerp(a, math.radians(140), p["cr"])
    M = 40
    toe = (fx, fy - 9)
    hock = (toe[0] + M * math.cos(a), toe[1] - M * math.sin(a))
    if p["k"] > 0.5:
        hock = (hock[0], min(hock[1], -13))
    hock = _reach(hip, hock, 101)
    knee = _ik(hip, hock, 52, 51, -1)
    if near and p["sc"] > 0:                                  # up behind the ear
        hx, hy = p["head"]
        tgt = (hx - 46 + 5 * p["rake"], hy + 34 + 12 * p["rake"])
        k = p["sc"]
        kn = (p["H"][0] + 46, p["H"][1] - 18 + 4 * p["rake"])
        hk = (tgt[0] - 18 + 3 * p["rake"], tgt[1] + 37)
        knee = (lerp(knee[0], kn[0], k), lerp(knee[1], kn[1], k))
        hock = (lerp(hock[0], hk[0], k), lerp(hock[1], hk[1], k) )
        toe = (lerp(toe[0], tgt[0], k), lerp(toe[1], tgt[1], k))
    return hip, knee, hock, toe


def _fore(p, n):
    near = n == "fn"
    fx, fy, lift = p["feet"][n]
    sh = (p["S"][0] + lerp(2 if near else 12, 14 if near else 26, p["k"]), p["S"][1] + lerp(24, 41, p["k"]))
    wrist = (fx - 5 - 10 * lift * (1 - p["sx"]), fy - 22 + 4 * lift)
    toe = (fx + 5 - 4 * lift * (1 - p["sx"]), fy - 9 + 3 * lift)
    if near and p["bat"] > 0:
        k, sw = p["bat"], p["swing"]
        w2 = (sh[0] + 66 + 14 * sw, sh[1] - 2 + 34 * sw)
        wrist = (lerp(wrist[0], w2[0], k), lerp(wrist[1], w2[1], k))
        toe = (lerp(toe[0], w2[0] + 17, k), lerp(toe[1], w2[1] + 3 + 8 * sw, k))
    wrist2 = _reach(sh, wrist, 87)
    toe = (toe[0] + wrist2[0] - wrist[0], toe[1] + wrist2[1] - wrist[1])
    elbow = _ik(sh, wrist2, 43, 45, 1)
    elbow = (elbow[0], lerp(elbow[1], min(elbow[1], -19), p["cr"]))            # forearms flat on the ground, not through it
    return sh, elbow, wrist2, toe


def _paw(toe, ang, r=(21, 12.5)):
    ca, sa = math.cos(ang), math.sin(ang)
    return [(toe[0] + r[0] * math.cos(a) * ca - r[1] * math.sin(a) * sa, toe[1] + r[0] * math.cos(a) * sa + r[1] * math.sin(a) * ca)
            for a in [TAU * i / 26 for i in range(26)]]


def _leg_paths(J, kind, p, seed):
    if kind == "hind":
        hip, knee, hock, toe = J
        mid = _curve([(*hip, 45), (*knee, 30), (*hock, 14.5)], 14)
        thigh = Shape(_tube(mid[:, :2], mid[:, 2]), 3.4, seed)
        foot = _tube([hock, ((hock[0] + toe[0]) / 2, (hock[1] + toe[1]) / 2), toe], [14, 12.5, 12.5])
        ang = math.atan2(toe[1] - hock[1], toe[0] - hock[0])
        ang = ang * (0.15 if p["feet"]["hn"][2] < 0.02 and p["sc"] < 0.1 else 0.45) if abs(ang) < 1.7 else 0.0
        if p["sc"] > 0.1:
            ang = lerp(0, math.atan2(toe[1] - hock[1], toe[0] - hock[0]), p["sc"])
        if p["sx"] > 0:
            ang = lerp(ang, -0.5, p["sx"])
        paw = _paw((toe[0] + 4 * (1 - 1.6 * p["sx"]), toe[1]), ang, (20 - 4 * p["sx"], 12))
        return [thigh, _poly(foot), _poly(paw)], ang
    sh, el, wr, toe = J
    mid = _curve([(*sh, 34), (*el, 21), (*wr, 14.5)], 14)
    arm = Shape(_tube(mid[:, :2], mid[:, 2]), 2.8, seed)
    ang = 0.55 * clamp(math.atan2(toe[1] - wr[1], toe[0] - wr[0]) - 0.9, -1.2, 1.2) if p["bat"] < 0.1 or seed % 2 else 0.35 * p["swing"]
    return [arm, _poly(_tube([wr, ((wr[0] + toe[0]) / 2, (wr[1] + toe[1]) / 2), toe], [14.5, 13, 12])), _poly(_paw((toe[0] + 4, toe[1]), ang, (19, 12.5)))], ang


def _toes(c, toe, ang, col=INK, a=0.55):
    for d in (3, 11):
        x0, y0 = toe[0] + 4 + d * math.cos(ang), toe[1] + d * math.sin(ang)
        c.move_to(x0 + 1.5, y0 - 2)
        c.curve_to(x0 + 4, y0 + 2, x0 + 4, y0 + 6, x0 + 2, y0 + 10)
    c.set_source_rgba(*col[:3], a)
    c.set_line_width(2.0)
    c.stroke()


def _tail_path(p, tail, sway):
    k = p["k"]
    rx, ry = _frame(p, -0.02, -0.55)
    rx, ry = float(rx) - 22 * (1 - k) - 16 * k, float(ry) + 6 * (1 - k) + 18 * k
    up = ease(tail)
    w = math.sin(sway)
    if k > 0.5 and up < 0.5:                                  # along the ground behind her, the tip curling
        keys = [(rx + 18, min(ry, -26), 16), (rx - 20, -17, 15), (rx - 62, -12, 12.5), (rx - 100, -14 - 5 * (1 + w), 9.5), (rx - 126, -30 - 12 * w, 5.0)]
    else:
        a0 = lerp(2.75, 1.92, up)                             # direction of the root (pi/2 = straight up)
        keys, x, y, a = [(rx + 20, ry + 8, 16)], rx, ry, a0
        for i, (L, r) in enumerate(((34, 15), (34, 13.5), (33, 11.5), (30, 9), (24, 4.5))):
            a += lerp(0.10, -0.16, up) + 0.13 * w * (i - 0.6) * 0.55
            x, y = x + L * math.cos(a), y - L * math.sin(a)
            keys.append((x, y, r))
    return _curve(keys, 22)


def _xf(x, y, s, pitch, lift):
    """Local point -> world, for a body turned by pitch round its middle and lifted off the ground."""
    ca, sa = math.cos(pitch), math.sin(pitch)

    def f(px, py):
        qx, qy = px, py + 100
        return x + s * (qx * ca - qy * sa), y + s * (qx * sa + qy * ca - 100 - lift)
    return f


def head_world(x, y, s, p=(0.0, 0.0), tilt=0.0, pitch=0.0, lift=0.0, **kw):
    """World point of the head-local point p."""
    hx, hy = _pose(**kw)["head"]
    ca, sa = math.cos(tilt), math.sin(tilt)
    return _xf(x, y, s, pitch, lift)(hx + HK * (p[0] * ca - p[1] * sa), hy + HK * (p[0] * sa + p[1] * ca))


HK = 1.04                  # head scale on the body


def patch_world(x, y, s, yaw=0.35, nod=0.0, tilt=0.0, **kw):
    q = _rot(_sph(*SPOT), yaw, nod)
    return head_world(x, y, s, (q[0], q[1]), tilt, **kw)


def draw_glow(c, x, y, s, k=1.0, t=0.0, yaw=0.35, nod=0.0, tilt=0.0, pitch=0.0, lift=0.0, **kw):
    """The glowing hairs alone, at the same pose: paint them after darkening the scene."""
    hx, hy = _pose(**kw)["head"]
    c.save()
    c.translate(*_xf(x, y, s, pitch, lift)(hx, hy))
    c.rotate(pitch + tilt)
    c.scale(s * HK, s * HK)
    _glow_hairs(c, yaw, nod, k, t)
    c.restore()


def draw(c, st, x, y, s, yaw=0.35, nod=0.0, tilt=0.0, eyes=1.0, look=(0.0, 0.0), ear=0.0, mouth=0.0, happy=0.5, patch=1.0, tail=None,
         sway=0.0, pitch=0.0, lift=0.0, shadow=True, **kw):
    p = _pose(sway=sway, **kw)
    if tail is None:
        tail = 0.0 if p["k"] > 0.5 else 0.8
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    if shadow:
        a = 0.24 * clamp(1 - lift / 260)
        st.shadow(c, lerp(6, -10, p["k"]), 4, lerp(150, 135, p["k"]) * (1 - 0.2 * clamp(lift / 260)), 17, a)
    c.translate(0, -100 - lift)
    c.rotate(pitch)
    c.translate(0, 100)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)

    # ---- far legs, in shadow
    for n in ("hf", "ff"):
        J = _hind(p, n) if n == "hf" else _fore(p, n)
        paths, ang = _leg_paths(J, "hind" if n == "hf" else "fore", p, 701 if n == "hf" else 703)
        _shape(c, st, paths, WHITE_FAR, J[2][0], J[2][1], 70, 640)
        _toes(c, J[3], ang, a=0.4)

    # ---- tail
    T = _tail_path(p, tail, sway)
    tp = [Shape(_tube(T[:, :2], T[:, 2]), 4.6, 711)]
    _shape(c, st, tp, Palette(GREY, GREY_L, GREY_D), T[10][0], T[10][1], 60, 650)
    m = _clip(c, tp)
    c.push_group()
    for a, b, col in ((6, 12, PEACH), (7, 11, PEACH), (18, 22, hexc("#fffaf2")), (19, 22, hexc("#fffaf2"))):
        for i in range(a, min(b, 21)):
            c.move_to(*T[i][:2])
            c.line_to(*T[i + 1][:2])
        c.set_source_rgba(*col[:3], 0.62)
        c.set_line_width(40)
        c.set_line_cap(cairo.LINE_CAP_BUTT)
        c.stroke()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    r = rng(712)
    a, b = [], []
    for i in range(60):
        j = r.randrange(1, 19)
        q, tn = T[j], T[j + 2][:2] - T[j][:2]
        o = r.uniform(-0.9, 0.9) * q[2]
        ln = math.hypot(*tn) or 1
        p0 = (q[0] - tn[1] / ln * o, q[1] + tn[0] / ln * o)
        a.append(p0)
        b.append((p0[0] + tn[0] * 0.8, p0[1] + tn[1] * 0.8))
    _strokes(c, a[::2], b[::2], GREY_D, 2.0, 0.45)
    _strokes(c, a[1::2], b[1::2], (1, 1, 1), 2.0, 0.30)
    c.pop_group_to_source()
    c.mask(m)

    # ---- body, near thigh, neck: one animal, one outline
    body = Shape(_body_poly(p), 4.4, 720)
    hx, hy = p["head"]
    nk = _frame(p, 0.97, -0.28)
    neck = Shape(_tube(_curve([(float(nk[0]), float(nk[1])), ((float(nk[0]) + hx) / 2 + 2, (float(nk[1]) + hy) / 2 + 4), (hx - 4, hy + 10)], 10),
                        [46, 46, 46, 45, 45, 44, 43, 42, 41, 40]), 4.6, 721)
    Jh, Jf = _hind(p, "hn"), _fore(p, "fn")
    up = p["sc"] > 0.02
    hind, ah = _leg_paths(Jh, "hind", p, 705)
    fore, af = _leg_paths(Jf, "fore", p, 706)
    body_p = [body, neck]
    raised = p["bat"] > 0.05
    trunk = body_p + ([] if up else hind) + ([] if raised else fore)
    if up:                                                    # the thigh stays part of the trunk; the shin swings in front
        mid = _curve([(*Jh[0], 46), ((Jh[0][0] + Jh[1][0]) / 2, (Jh[0][1] + Jh[1][1]) / 2, 39), (*Jh[1], 27)], 8)
        thigh = Shape(_tube(mid[:, :2], mid[:, 2]), 3.4, 705)
        trunk = trunk + [thigh]
    _shape(c, st, trunk, WHITE, 0, -110, 190, 660)

    def coat(paths):
        mask = _clip(c, paths)
        c.push_group()
        for kind, poly in BODY_PATCH:
            q = np.array(poly)
            qq = np.concatenate([q[:, None] + (np.roll(q, -1, 0) - q)[:, None] * (np.arange(5) / 5)[None, :, None]], 1).reshape(-1, 2)
            X, Y = _frame(p, qq[:, 0], qq[:, 1])
            c.new_path()
            _poly(_furry([(float(a_), float(b_)) for a_, b_ in zip(X, Y)], 4.5, 7, 730, 0.3))(c)
            c.set_source_rgba(*TONES[kind][0][:3], 0.96)
            if TONES["grey"] is TONES["peach"]:              # a one-colour coat (another kitten): no pale seam between the patches
                c.fill_preserve()
                c.set_line_width(9)
                c.stroke()
            else:
                c.fill()
        for (kind, j), h in _hairs("body", _body_hairs).items():
            x0, y0 = _frame(p, h[:, 0], h[:, 1])
            x1, y1 = _frame(p, h[:, 2], h[:, 3])
            _strokes(c, list(zip(x0, y0)), list(zip(x1, y1)), TONES[kind][j], 2.7 if j != 1 else 2.2, 0.62 if kind != "white" else 0.40, 0.10)
        g = cairo.RadialGradient(hx - 6, hy + 46, 8, hx - 6, hy + 46, 62)          # under her chin
        g.add_color_stop_rgba(0, *hexc("#8a6f6a")[:3], 0.34)
        g.add_color_stop_rgba(1, *hexc("#8a6f6a")[:3], 0)
        c.set_source(g)
        c.paint()
        c.pop_group_to_source()
        c.mask(mask)
    coat(trunk)

    def leg_line(J, rads, sign, u0, u1, a=0.5):
        """One edge of a near leg, where it crosses the body."""
        mid = _curve([(*J[0], rads[0]), (*J[1], rads[1]), (*J[2], rads[2])], 22)
        t = np.gradient(mid[:, :2], axis=0)
        t /= np.maximum(np.linalg.norm(t, axis=1), 1e-6)[:, None]
        e = mid[:, :2] + np.stack([-t[:, 1], t[:, 0]], 1) * (sign * mid[:, 2])[:, None]
        i0, i1 = int(u0 * 21), int(u1 * 21)
        st.line(c, [tuple(q) for q in e[i0:i1 + 1]], 2.3, INK, a, seed=4)
    if not up:
        leg_line(Jh, (45, 30, 14.5), -1, 0.36, lerp(0.86, 0.50, clamp(p["k"] * 2)), 0.40 * clamp(1.25 - 0.045 * max(0.0, -Jh[3][1] - 8)))        # front edge of the thigh
        _toes(c, Jh[3], ah)
    if not raised:
        leg_line(Jf, (34, 21, 14.5), 1, 0.42, 0.80, 0.42 * (1 - clamp(p["k"] * 2)))         # back edge of the front leg
        leg_line(Jf, (34, 21, 14.5), -1, 0.50, 0.80, 0.25)
        _toes(c, Jf[3], af)

    if raised:
        arm = _curve([(*Jf[0], 27), (*Jf[1], 19), (*Jf[2], 13.5)], 14)
        c.push_group()
        _shape(c, st, [Shape(_tube(arm[:, :2], arm[:, 2]), 2.8, 709), fore[1], fore[2]], WHITE, Jf[2][0], Jf[2][1], 70, 662)
        c.set_operator(cairo.OPERATOR_DEST_OUT)                 # its root melts into the shoulder
        g = cairo.RadialGradient(*Jf[0], 24, *Jf[0], 46)
        g.add_color_stop_rgba(0, 0, 0, 0, 1)
        g.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.set_source(g)
        c.paint()
        c.set_operator(cairo.OPERATOR_OVER)
        c.pop_group_to_source()
        c.paint()
        _toes(c, Jf[3], af)

    # ---- head
    draw_head(c, st, hx, hy, HK, yaw, nod, tilt, eyes, look, ear, mouth, happy, patch)

    if up:                                                    # the shin and foot, in front of her cheek
        sh = _curve([(*Jh[1], 25), ((Jh[1][0] + Jh[2][0]) / 2, (Jh[1][1] + Jh[2][1]) / 2, 19), (*Jh[2], 13.5)], 10)
        paths = [Shape(_tube(sh[:, :2], sh[:, 2]), 2.8, 707), hind[1], hind[2]]
        c.push_group()
        _shape(c, st, paths, WHITE, Jh[2][0], Jh[2][1], 70, 663)
        c.set_operator(cairo.OPERATOR_DEST_OUT)                 # its root melts into the thigh
        g = cairo.RadialGradient(Jh[1][0], Jh[1][1] + 6, 18, Jh[1][0], Jh[1][1] + 6, 46)
        g.add_color_stop_rgba(0, 0, 0, 0, 1)
        g.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.set_source(g)
        c.paint()
        c.set_operator(cairo.OPERATOR_OVER)
        c.pop_group_to_source()
        c.paint_with_alpha(clamp(p["sc"] * 5))
        _toes(c, Jh[3], ah)
    c.restore()
