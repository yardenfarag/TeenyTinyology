"""PAPAYA — the Eurasian hoopoe (Upupa epops, female). Papaya-orange head and neck, a tall fan crest with black tips, a long
thin down-curved beak, bold black-and-white wings. Graceful, house-proud, completely unbothered by her own smell.

Must-haves (checked against about fifteen photos of wild hoopoes):
  1. Crest: long feathers along the middle of the crown, each cinnamon-orange, then pale, then a black tip. Shut, it lies back
     along the head and sticks out behind like a pointed cap with the black tips in steps; open, it is a tall half-circle fan
     that starts just above the beak. Mostly shut: it opens when she lands or is excited.
  2. Beak about one and a half heads long, very thin, gently curved DOWN, dark grey with a paler base.
  3. Small round head, slim neck, plump smooth breast; pinkish cinnamon fading to a whitish belly.
  4. Folded wing: broad black and creamy white bars that fan round the shoulder, ending in black flight feathers.
  5. Tail black with ONE white band across the middle; a white rump patch.
  6. Very short legs: hardly more than the feet and the ankle show under the belly. Three toes forward, one back.
  7. Open wings are huge, broad and round at the tip: black flight feathers with one white band, the inner half barred.
  8. Flight: slow, floppy and dipping, the wings half-shutting after each beat, like a big butterfly.
  9. Walks in small quick steps, nodding; probes the ground with the beak held almost straight down.

draw(c, st, x, y, s, pose, ...)   side view facing right; (x, y) = the ground between her feet. Flip the context to face left.
   pose = a name or dict from POSES, pose("stand", head=(..), ...) or mix_pose(a, b, k). Keys:
   tilt (radians, + = breast down), dx, dy (trunk moved), head (x, y of the skull's middle), pitch (+ = beak down), yaw (degrees:
   0 profile, 90 looking at us, 180 looking back over her shoulder), crest (0 shut .. 1 open), gape (0..1), droop (0..1 near wing
   lowered off the rump), tail (radians, + = up), fan (0..1 tail spread), legs (0 hidden .. 1)
   feet = ((x, lift), (x, lift)) near and far foot, hold(c) drawn at the beak tip, blink, look, phase (idle), alpha
fly(c, st, x, y, s, beat, ...)    in the air; (x, y) = the middle of her body. beat = wing cycle in turns.
draw_head(c, st, x, y, s, ...)    head and neck only, for looking out of a hole.
draw_chick(c, st, x, y, s, ...)   a nestling: stubby beak with pale lips, short crest, fluff.  draw_egg(c, x, y, s, ...) her eggs.
walk(u) -> (pose, feet): u = cycle in turns; move her STRIDE * s per turn and the feet stay planted.
tip_world / gland_world / head_world(x, y, s, pose): world points. GLAND is the oil pouch above the tail.
SIZE: 1 unit = about 0.47 mm (28 cm from beak tip to tail tip); an egg is 56 x 39 units.
"""
import math

import cairo

from engine.core import TAU, clamp, ease, hexc, lerp, mix, rng

NAME = "Papaya"
SPECIES = "Eurasian hoopoe"

CIN = hexc("#dc9760")             # head, neck, breast
CIN_L = hexc("#f4cfa2")
CIN_D = hexc("#a8663a")
ROSE = hexc("#d9a587")            # the pinkish breast
MANTLE = hexc("#a98264")          # grey-brown upper back
ORANGE = hexc("#e68a3a")          # crest
ORANGE_D = hexc("#b9602a")
WHITE = hexc("#f8f1e4")
CREAM = hexc("#f3e2c4")
BLACK = hexc("#2b2325")
BLACK_L = hexc("#4d4143")
INK = hexc("#34211a")
BILL = hexc("#494048")
BILL_L = hexc("#8d7f80")
BILL_B = hexc("#c69a84")
LEG = hexc("#8f7d72")
LEG_D = hexc("#5d4d46")
EYE = hexc("#1d1210")
BLUE = hexc("#b4cbd2")            # new-laid egg
BROWN = hexc("#8c8350")           # painted egg
OIL = hexc("#5b3718")             # her dark nesting oil: brown means oil in this episode

STRIDE = 150.0
PIVOT = (-5.0, -95.0)
GLAND = (-136.0, -122.0)
TIP = (174.0, 40.0)               # beak tip in head space
EGG = (28.0, 19.5)                # half length, half width

TRUNK = [(40, -222), (-4, -206), (-64, -180), (-116, -140), (-150, -112), (-170, -92), (-158, -64), (-116, -44), (-54, -27),
         (2, -24), (52, -40), (92, -78), (116, -132), (109, -184), (84, -218)]
W_TOP = [(80, -192), (24, -203), (-46, -176), (-112, -130), (-174, -84), (-240, -36)]
W_BOT = [(106, -142), (74, -90), (4, -53), (-78, -38), (-160, -33), (-242, -29)]
BARS = [(0.0, 0.09, "m"), (0.165, 0.265, "c"), (0.345, 0.415, "w"), (0.487, 0.545, "w"), (0.61, 0.66, "w"), (0.715, 0.755, "w")]

_REST = dict(tilt=0.0, dx=0.0, dy=0.0, head=(80.0, -288.0), pitch=0.06, yaw=0.0, crest=0.0, gape=0.0, droop=0.0, tail=0.0, fan=0.0, legs=1.0)
POSES = {
    "stand": _REST,
    "alert": dict(_REST, tilt=-0.10, dx=2.0, dy=-4.0, head=(70.0, -306.0), pitch=-0.02, crest=1.0),
    "walk": dict(_REST, tilt=0.10, dx=4.0, head=(104.0, -262.0), pitch=0.20),
    "probe": dict(_REST, tilt=0.34, dx=2.0, dy=4.0, head=(186.0, -172.0), pitch=1.20, tail=0.05),
    "reach": dict(_REST, tilt=-0.05, head=(-18.0, -252.0), pitch=0.60, yaw=180.0, gape=0.1, droop=0.55, tail=0.10, fan=0.15),
    "belly": dict(_REST, tilt=-0.24, dy=-4.0, head=(188.0, -198.0), pitch=2.12, yaw=24.0),
    "eggs": dict(_REST, tilt=0.10, head=(178.0, -186.0), pitch=1.38),
    "sit": dict(_REST, tilt=0.16, dy=4.0, head=(98.0, -258.0), pitch=0.08, droop=0.15, tail=0.04, legs=0.0),
}


def pose(name="stand", **kw):
    p = dict(POSES[name]) if isinstance(name, str) else dict(name)
    p.update(kw)
    return p


def mix_pose(a, b, k):
    """Blend two poses (names or dicts). The head swings round the root of the neck in an arc, never straight through the body."""
    a, b = (POSES[q] if isinstance(q, str) else q for q in (a, b))
    out = {n: (lerp(a[n], b[n], k) if n != "head" else None) for n in a}
    (ax, ay), (bx, by) = a["head"], b["head"]
    ox, oy = 52.0, -205.0
    ra, rb = math.hypot(ax - ox, ay - oy), math.hypot(bx - ox, by - oy)
    ta, tb = math.atan2(ay - oy, ax - ox), math.atan2(by - oy, bx - ox)
    if abs(tb - ta) > math.pi:
        tb += TAU if tb < ta else -TAU
    r, th = lerp(ra, rb, k), lerp(ta, tb, k)
    out["head"] = (ox + r * math.cos(th), oy + r * math.sin(th))
    return out


# ================================================================ small geometry
def _rot(p, a, o=(0.0, 0.0)):
    ca, sa = math.cos(a), math.sin(a)
    x, y = p[0] - o[0], p[1] - o[1]
    return o[0] + x * ca - y * sa, o[1] + x * sa + y * ca


def _spline(pts, n=8, closed=False):
    out = []
    m = len(pts)
    for i in range(m if closed else m - 1):
        p0 = pts[i - 1] if (i > 0 or closed) else pts[i]
        p1, p2 = pts[i], pts[(i + 1) % m]
        p3 = pts[(i + 2) % m] if (i + 2 < m or closed) else p2
        for j in range(n):
            t = j / n
            out.append(tuple(0.5 * (2 * p1[k] + (p2[k] - p0[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t
                                    + (3 * p1[k] - p0[k] - 3 * p2[k] + p3[k]) * t ** 3) for k in (0, 1)))
    if not closed:
        out.append(tuple(pts[-1]))
    return out


def _ccw(pts):
    a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1]))
    return pts if a > 0 else pts[::-1]


def _path(c, pts):
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.close_path()


def _fill(c, pts, col, a=1.0):
    _path(c, pts)
    c.set_source_rgba(col[0], col[1], col[2], a)
    c.fill()


def _stroke(c, pts, w, col, a=1.0, close=False):
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    if close:
        c.close_path()
    c.set_source_rgba(col[0], col[1], col[2], a)
    c.set_line_width(w)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.stroke()


def _tube(mid, widths):
    """Outline of a band along mid (points) with half-widths."""
    n = len(mid)
    left, right = [], []
    for i in range(n):
        a, b = mid[max(0, i - 1)], mid[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        w = widths[i]
        left.append((mid[i][0] + nx * w, mid[i][1] + ny * w))
        right.append((mid[i][0] - nx * w, mid[i][1] - ny * w))
    return left + right[::-1]


def _hull(pts):
    pts = sorted(set((round(x, 3), round(y, 3)) for x, y in pts))

    def half(ps):
        h = []
        for p in ps:
            while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(p)
        return h
    a, b = half(pts), half(pts[::-1])
    return a[:-1] + b[:-1]


def _lin(p0, p1, stops):
    g = cairo.LinearGradient(*p0, *p1)
    for o, col, a in stops:
        g.add_color_stop_rgba(o, col[0], col[1], col[2], a)
    return g


def _rad(x, y, r0, r1, stops):
    g = cairo.RadialGradient(x, y, r0, x, y, r1)
    for o, col, a in stops:
        g.add_color_stop_rgba(o, col[0], col[1], col[2], a)
    return g


# ================================================================ the head, in three dimensions
class _Head:
    """Head space: x forward, y down, z towards the viewer at yaw 0. The skull's middle is (0, 0, 0)."""

    def __init__(self, x, y, pitch, yaw, s=1.0):
        self.x, self.y, self.s = x, y, s
        self.cp, self.sp = math.cos(pitch), math.sin(pitch)
        a = math.radians(yaw)
        self.cy, self.sy = math.cos(a), math.sin(a)
        self.pitch, self.yaw = pitch, yaw

    def __call__(self, x, y, z=0.0):
        u, v = x * self.cp - y * self.sp, x * self.sp + y * self.cp
        d = u * self.sy + z * self.cy
        k = self.s * (1 + d * 0.0011)
        return self.x + (u * self.cy - z * self.sy) * k, self.y + (v + 0.10 * d) * k

    def depth(self, x, y, z=0.0):
        return (x * self.cp - y * self.sp) * self.sy + z * self.cy


SKULL = ((0, 0, 37), (20, 4, 28), (40, 9, 14))


def _skull(h, grow=0.0, chick=0.0):
    pts = []
    for x, y, r in SKULL:
        cx, cy = h(x * (1 - 0.15 * chick), y)
        for i in range(28):
            a = TAU * i / 28
            pts.append((cx + (r + grow) * h.s * math.cos(a), cy + (r + grow) * h.s * math.sin(a)))
    return _hull(pts)


CREST_N = 15


def _draw_crest(c, h, k, sway, row, length=1.0):
    """One side of the crest; row -1 = far feathers, +1 = near ones. k 0 shut .. 1 open."""
    n = 12
    for i in range(CREST_N - 1, -1, -1):                      # front feathers lie over the ones behind
        if row < 0 and i % 2:
            continue
        f = min(1.0, (i + (0.5 if row < 0 else 0.0)) / (CREST_N - 1))
        ra = math.radians(lerp(52, 152, f))                   # where it grows on the crown (0 = towards the beak, 90 = top)
        rx, ry = 31 * math.cos(ra) + 4, -33 * math.sin(ra) + 2
        shut, open_ = math.radians(lerp(156, 177, f ** 0.6)), math.radians(lerp(62, 190, f))
        d = lerp(shut, open_, k) + 0.045 * math.sin(sway + row + i * 0.7) * (0.25 + k)
        ln = lerp(48 + 74 * math.sin(math.pi * clamp(0.80 * f)) ** 1.3, 62 + 62 * math.sin(math.pi * clamp(0.12 + 0.80 * f)) ** 0.8, k) * length
        w = lerp(5.6, 9.5, k) * (0.6 + 0.4 * length)
        z0, splay = 5 * row, (0.10 + 0.05 * math.sin(i * 2.1)) * row
        nx, ny = -math.sin(d), -math.cos(d)
        bend = lerp(0.10, 0.16, k) * (1 if i > 4 else -0.4)
        mid, wid = [], []
        for j in range(n + 1):
            u = j / n
            a = d + bend * u * u
            mid.append((rx + ln * u * math.cos(a), ry - ln * u * math.sin(a), z0 + ln * u * splay))
            wid.append(w * (0.30 + 0.75 * math.sin(math.pi * min(1.0, 0.08 + 0.55 * u)) ** 1.2) * (1 - max(0.0, (u - 0.86) / 0.14) ** 2.2 * 0.86))

        def edge(sg, a=0, b=n):
            return [h(mid[j][0] + nx * wid[j] * sg, mid[j][1] + ny * wid[j] * sg, mid[j][2]) for j in range(a, b + 1)]

        def band(a, b):
            return edge(1, a, b) + edge(-1, a, b)[::-1]
        dark = 0.22 if row < 0 else 0.0
        col = mix(mix(ORANGE, CIN, 0.25 * (i % 3) / 2), ORANGE_D, dark + 0.10 * (i % 2))
        _stroke(c, edge(1, 4, n) + edge(-1, 4, n)[::-1], 3.0 * h.s, INK, 0.85)     # the line starts outside the head: the roots melt into the crown
        _fill(c, band(0, n), col)
        _fill(c, band(8, 10), mix(WHITE, ORANGE, 0.25 + dark), 0.95 if i > 3 else 0.55)
        _fill(c, band(10, n), mix(BLACK, BLACK_L, 0.25 * (row < 0)))
        _stroke(c, [h(*mid[j]) for j in range(3, 10)], 1.3 * h.s, ORANGE_D, 0.5)


def _draw_bill(c, h, gape=0.0, length=1.0, chick=0.0):
    n = 18
    for side in (1, -1):                                      # lower half, then upper
        o = gape * 0.10 * (1 if side > 0 else -0.55)
        mid, wid = [], []
        for j in range(n + 1):
            u = j / n
            dx, dy = 130 * length * u, (5 * u + 25 * u * u) * length
            w = lerp(8.2, 1.5, u ** 0.75)
            mid.append((44 + dx * math.cos(o) - dy * math.sin(o), 10 + dx * math.sin(o) + dy * math.cos(o) + side * w * 0.46))
            wid.append(w * 0.56)
        pts = [h(*p) for p in mid]
        near = [w * (1 + 0.45 * (1 - abs(h.cy))) * h.s * (1 + h.depth(*p) * 0.0011) for p, w in zip(mid, wid)]
        if math.dist(pts[0], pts[-1]) < 26 * h.s:             # looking straight at us: a short soft cone
            near = [max(w, 5.5 * h.s * (1 - 0.6 * j / len(near))) for j, w in enumerate(near)]
        out = _tube(pts, near)
        m = len(pts)
        _stroke(c, out[2:m] + out[m:2 * m - 2], 3.2 * h.s, INK, 0.92)
        base = mix(BILL_B, hexc("#e8c36a"), 0.5 * chick)
        c.set_source(_lin(pts[0], pts[-1], [(0, CIN, 0.0), (0.06, base, 0.9), (0.22, BILL_L, 1), (0.5, BILL, 1), (1, mix(BILL, BLACK, 0.5), 1)]))
        _path(c, out)
        c.fill()
        if side < 0:
            _stroke(c, [(p[0], p[1] - near[j] * 0.35) for j, p in enumerate(pts)][1:13], 1.5 * h.s, (1, 1, 1), 0.28)


def _draw_eye(c, h, zside, blink, look, big=1.0):
    ex, ey, ez = 13, -5, 29 * zside
    face = clamp((h.depth(ex, ey, ez) / 29 + 0.12) / 0.75)    # how much it faces us
    if face <= 0.05:
        return
    x, y = h(ex, ey, ez)
    r = 9.4 * big * h.s
    c.save()
    c.translate(x, y)
    c.rotate(h.pitch * h.cy)
    c.scale(lerp(0.35, 1.0, face), 1)
    if blink > 0.6:
        c.arc(0, -r * 0.3, r, 0.25, math.pi - 0.25)
        c.set_source_rgba(*INK[:3], 0.95)
        c.set_line_width(2.6 * h.s)
        c.stroke()
        c.restore()
        return
    c.arc(0, 0, r * 1.22, 0, TAU)                             # a thin ring of pale skin
    c.set_source_rgba(*CIN_L[:3], 0.9)
    c.fill()
    c.scale(1, 1 - 0.8 * blink)
    c.arc(0, 0, r, 0, TAU)
    c.set_source_rgba(*EYE[:3], 1)
    c.fill()
    c.arc(look[0] * 1.6 + 0.5, r * 0.28 + look[1] * 1.5, r * 0.62, 0, TAU)
    c.set_source_rgba(*hexc("#6b3f28")[:3], 0.55)
    c.fill()
    c.arc(look[0] * 1.6, look[1] * 1.5, r * 0.5, 0, TAU)
    c.set_source_rgba(0.04, 0.02, 0.02, 1)
    c.fill()
    for dx, dy, rr, a in ((-0.32, -0.38, 0.32, 0.97), (0.34, 0.30, 0.14, 0.75)):
        c.arc(dx * r, dy * r, rr * r, 0, TAU)
        c.set_source_rgba(1, 1, 1, a)
        c.fill()
    c.restore()


def _head_front(c, h, blink, look, chick=0.0):
    """Everything painted on the head: the paler cheek, fine feathers, the corner of the beak, the eyes."""
    c.save()
    _path(c, _skull(h))
    c.clip()
    x, y = h(0, 0)
    c.set_source(_rad(*h(8, -14, 10), 2, 48 * h.s, [(0, CIN_L, 0.50), (0.7, CIN, 0.0), (1, CIN, 0.0)]))
    c.paint()
    r = rng(41)
    for i in range(70):                                       # tiny feathers, lying back from the beak
        fx, fy, fz = r.uniform(-34, 36), r.uniform(-30, 32), r.choice((-1, 1)) * r.uniform(8, 30)
        if h.depth(fx, fy, fz) < 4:
            continue
        ln = r.uniform(6, 11)
        a = math.pi - 0.25 * fy / 30
        _stroke(c, [h(fx, fy, fz), h(fx + ln * math.cos(a), fy - ln * math.sin(a) * 0.5 + 1.5, fz)], 1.3 * h.s, CIN_D if i % 3 else CIN_L, 0.30)
    c.restore()
    for sg in (1, -1):
        if h.depth(34, 12, 12 * sg) > 2:                      # the corner of the mouth turns up a little
            _stroke(c, [h(48, 11, 7 * sg), h(38, 11.5, 12 * sg), h(29, 8.5, 17 * sg)], 2.0 * h.s, INK, 0.65)
        if h.depth(6, 12, 30 * sg) > 10:
            bx, by = h(4, 13, 27 * sg)
            c.set_source(_rad(bx, by, 0, 13 * h.s, [(0, (0.95, 0.42, 0.36), 0.34), (1, (0.95, 0.42, 0.36), 0.0)]))
            c.arc(bx, by, 13 * h.s, 0, TAU)
            c.fill()
        _draw_eye(c, h, sg, blink, look, 1.0 + 0.1 * chick)


# ================================================================ neck
def _neck(root, up, head, k=1.0, base_w=50.0):
    """Centre line and half-widths of the neck, from its root in the trunk to the back of the skull."""
    hx, hy = head(-8, 10)
    dx, ny = (-0.62 * head.cp - 0.48 * head.sp) * head.cy, 0.85
    ln = math.hypot(dx, ny)
    dx, ny = dx / ln, ny / ln
    d = math.dist(root, (hx, hy))
    p1 = (root[0] + up[0] * d * 0.42, root[1] + up[1] * d * 0.42)
    p2 = (hx + dx * d * 0.36, hy + ny * d * 0.36)
    mid, wid = [], []
    for j in range(23):
        t = j / 22
        b = ((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3)
        mid.append(tuple(b[0] * root[q] + b[1] * p1[q] + b[2] * p2[q] + b[3] * (hx, hy)[q] for q in (0, 1)))
        wid.append(lerp(base_w, 28.0 * k, ease(min(1.0, t * 1.15))) * (1.0 - 0.45 * max(0.0, (t - 0.72) / 0.28)))      # tapers inside the skull, so no corner sticks out
    return mid, wid


def _strands(c, mid, wid, n, seed):
    """Fine feather strokes that follow the neck."""
    r = rng(seed)
    m = len(mid) - 1
    for i in range(n):
        u, v, ln = r.uniform(0.05, 0.98), r.uniform(-0.9, 0.9), r.uniform(0.05, 0.09)
        pts = []
        for q in (0, 1):
            f = clamp(u - q * ln) * m
            j = min(int(f), m - 1)
            e = f - j
            px, py = (lerp(mid[j][k], mid[j + 1][k], e) for k in (0, 1))
            dx, dy = mid[j + 1][0] - mid[j][0], mid[j + 1][1] - mid[j][1]
            ll = math.hypot(dx, dy) or 1
            w = lerp(wid[j], wid[j + 1], e) * v
            pts.append((px - dy / ll * w, py + dx / ll * w))
        _stroke(c, pts, 1.5, CIN_D if i % 5 < 3 else CIN_L, 0.30)


# ================================================================ the folded wing, tail, legs
def _wing_at(u, v):
    f = clamp(u) * (len(W_TOP) - 1)
    i = min(int(f), len(W_TOP) - 2)
    e = f - i

    def cr(P):
        p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        return [0.5 * (2 * p1[k] + (p2[k] - p0[k]) * e + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * e * e
                       + (3 * p1[k] - p0[k] - 3 * p2[k] + p3[k]) * e ** 3) for k in (0, 1)]
    a, b = cr(W_TOP), cr(W_BOT)
    return lerp(a[0], b[0], v), lerp(a[1], b[1], v)


def _skew(u, v, q):
    if u <= 0.09:
        return u - 0.04 * v
    return u + (0.030 * math.sin(v * 3.0) + 0.018 * (q % 2) - 0.05 * v) * (1 - abs(2 * u - 1) * 0.5)


def _folded_wing(c, T):
    """The shut wing. T maps trunk space to the canvas."""
    N, rows, m = 30, 6, 5
    rim = [T(_wing_at(j / N, 0)) for j in range(N + 1)] + [T(_wing_at(j / N, 1)) for j in range(N, -1, -1)]
    _stroke(c, rim, 5.0, INK, 0.9, close=True)
    _fill(c, rim, BLACK)
    c.save()
    _path(c, rim)
    c.clip()
    for q in range(rows):                                     # each row of feathers carries the bars a little further on
        vs = [lerp(q / rows, (q + 1) / rows, e / m) for e in range(m + 1)]
        for a, b, kind in BARS:
            col = {"m": MANTLE, "c": CREAM, "w": WHITE}[kind]
            top = [T(_wing_at(_skew(a, v, q) + 0.010 * math.sin(math.pi * e / m), v)) for e, v in enumerate(vs)]
            bot = [T(_wing_at(_skew(b, v, q) + 0.016 * math.sin(math.pi * e / m), v)) for e, v in enumerate(vs)]
            _fill(c, top + bot[::-1], col)
    for q in range(1, rows):                                  # the edges of the long feathers
        pts = [T(_wing_at(lerp(0.10, 1.0, j / 24), q / rows)) for j in range(25)]
        _stroke(c, pts, 1.5, BLACK, 0.38)
        _stroke(c, [(x, y + 1.6) for x, y in pts], 1.1, (1, 1, 1), 0.16)
    for q in range(4):                                        # long primaries at the tip
        _stroke(c, [T(_wing_at(lerp(0.76, 1.0, j / 10), 0.18 + 0.2 * q)) for j in range(11)], 1.6, BLACK_L, 0.95)
    r = rng(17)
    for i in range(46):
        u, v = r.uniform(0.0, 0.75), r.random()
        _stroke(c, [T(_wing_at(u, v)), T(_wing_at(u + 0.03, v + 0.01))], 1.2, INK if i % 2 else (1, 1, 1), 0.13)
    c.set_source(_lin(T((-40, -205)), T((-40, -30)), [(0, (1, 1, 1), 0.20), (0.45, (1, 1, 1), 0.0), (1, (0.12, 0.05, 0.05), 0.30)]))
    c.paint()
    c.restore()


def _tail(c, base, ang, fan, ln=168.0):
    """Tail feathers from base, pointing along ang (radians, y down). fan 0 shut .. 1 spread."""
    n = 6
    us = (0, .15, .3, .42, .56, .7, .85, .95, 1.0)
    feathers = []
    for i in range(n):
        f = (i / (n - 1) - 0.5) * 2
        a = ang + f * lerp(0.035, 0.46, fan)
        off = f * lerp(6, 10, fan)
        bx, by = base[0] - math.sin(ang) * off, base[1] + math.cos(ang) * off
        L = ln * (1 - 0.06 * f * f)
        w1 = lerp(9.5, 17, fan)
        mid = [(bx + math.cos(a) * L * u, by + math.sin(a) * L * u) for u in us]
        wid = [lerp(7, w1, u) for u in us[:-1]] + [w1 * 0.45]
        feathers.append((mid, wid, _tube(mid, wid)))
    for _, _, p in feathers:
        _stroke(c, p, 5, INK, 0.9, close=True)
    for i, (mid, wid, p) in enumerate(feathers):
        _fill(c, p, mix(BLACK, BLACK_L, 0.25 * (i % 2)))
        _fill(c, _tube(mid[3:6], wid[3:6]), WHITE)
        _stroke(c, [mid[0], mid[-1]], 1.3, BLACK_L, 0.9)
        _stroke(c, p, 1.0, BLACK, 0.5, close=True)


def _foot(c, x, y, s=1.0, curl=0.0, far=False, grip=False):
    """Three toes forward, one back; (x, y) = under the ankle."""
    col = mix(LEG, LEG_D, 0.55 if far else 0.0)
    for dx, dy, ln in ((34, 1.5, 1), (30, 6, 1), (22, -3, 1), (-20, 2, 0.8)):
        tip = (x + dx * s, y + (dy + (9 if grip else 0) + curl * 16) * s)
        knee = (x + dx * 0.5 * s, y + (dy * 0.4 - 4 - curl * 2) * s)
        for w, cc in ((7.0, INK), (4.4, col)):
            _stroke(c, [(x, y - 3 * s), knee, tip], w * s, cc, 1)
        _stroke(c, [tip, (tip[0] + 5 * s * (1 if dx > 0 else -1), tip[1] + 3 * s)], 2.2 * s, INK, 1)


def _leg(c, hip, foot, s=1.0, far=False, thigh=True):
    """A short leg: feathered thigh, thin shank, the ankle bending BACK."""
    fx, fy = foot
    ank = (lerp(hip[0], fx, 0.50) - 15 * s, lerp(hip[1], fy, 0.50) + 2)
    col = mix(LEG, LEG_D, 0.55 if far else 0.0)
    for w, cc in ((10, INK), (6.4, col)):
        _stroke(c, [hip, ank, (fx, fy - 2 * s)], w * s, cc, 1)
    for k in range(3):
        px, py = lerp(ank[0], fx, 0.3 + 0.2 * k), lerp(ank[1], fy, 0.3 + 0.2 * k)
        _stroke(c, [(px - 3 * s, py), (px + 3 * s, py + 1)], 1.2, LEG_D, 0.8)
    if thigh:
        m = (lerp(hip[0], ank[0], 0.75), lerp(hip[1], ank[1], 0.75))
        t = _tube([(hip[0] + 4, hip[1] - 18), hip, m], [26 * s, 21 * s, 9 * s])
        _stroke(c, t, 4, INK, 0.85, close=True)
        _fill(c, t, mix(CREAM, CIN, 0.40 if far else 0.10))


# ================================================================ the whole bird
def _frame(p):
    """Trunk space -> local space."""
    a, dx, dy = p["tilt"], p["dx"], p["dy"]

    def T(q):
        x, y = _rot(q, a, PIVOT)
        return x + dx, y + dy
    return T


def head_of(p):
    return _Head(p["head"][0], p["head"][1], p["pitch"], p["yaw"])


def tip_world(x, y, s, p):
    h = head_of(p)(*TIP)
    return x + h[0] * s, y + h[1] * s


def head_world(x, y, s, p, q=(0, 0, 0)):
    h = head_of(p)(*q)
    return x + h[0] * s, y + h[1] * s


def trunk_world(x, y, s, p, q):
    h = _frame(p)(q)
    return x + h[0] * s, y + h[1] * s


def gland_world(x, y, s, p):
    return trunk_world(x, y, s, p, GLAND)


def _body(c, polys, T, mid, wid, belly=1.0):
    """Trunk, neck and skull as one shape: one outline, one coat."""
    polys = [_ccw(list(q)) for q in polys]
    for q in polys:
        _stroke(c, q, 6.4, INK, 1.0, close=True)
    c.save()
    for q in polys:
        _path(c, q)
    c.clip()
    c.set_source(_lin(T((20, -235)), T((-10, -20)), [(0, mix(CIN, CIN_L, 0.10), 1), (0.45, mix(CIN, ROSE, 0.45), 1), (0.78, mix(ROSE, WHITE, 0.55), 1), (1, mix(WHITE, CREAM, 0.4), 1)]))
    c.paint()
    r = rng(23)
    for i in range(150):                                      # breast and belly feathers
        x, y = r.uniform(-150, 112), r.uniform(-220, -28)
        _stroke(c, [T((x, y)), T((x - r.uniform(7, 14), y + r.uniform(3, 9)))], 1.5, CIN_D if i % 3 else WHITE, 0.22)
    for i in range(9):                                        # dark streaks along the flank
        x = 34 - i * 17
        _stroke(c, [T((x, -52 + abs(i - 3) * 1.5)), T((x - 18, -40 + abs(i - 3) * 1.2))], 2.2, BLACK_L, 0.45)
    c.set_source(_rad(*T((-60, -205)), 10, 120, [(0, MANTLE, 0.85), (0.6, MANTLE, 0.45), (1, MANTLE, 0.0)]))      # grey-brown upper back
    c.paint()
    _strands(c, mid, wid, 90, 5)
    c.set_source(_rad(*T((86, -155)), 4, 70, [(0, CIN_L, 0.50), (1, CIN_L, 0.0)]))      # light on the breast, shade under the belly
    c.paint()
    c.set_source(_lin(T((0, -70)), T((0, -18)), [(0, (0.25, 0.10, 0.06), 0.0), (1, (0.25, 0.10, 0.06), 0.26 * belly)]))
    c.paint()
    c.restore()


def oil_colour(dark):
    """White oil outside the nesting season, dark brown while she nests."""
    return mix(hexc("#f1e4c6"), OIL, dark)


def gland(c, x, y, s, ang=0.0, dark=1.0, drop=0.0, a=1.0):
    """The oil pouch above the tail: a small bump with a tuft of tiny feathers, and the drop of oil it gives."""
    c.save()
    c.push_group()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    col = oil_colour(dark)
    for w, cc in ((15, INK), (10.5, mix(hexc("#e6b79b"), hexc("#a4704f"), 0.6 * dark))):
        _stroke(c, [(0, 2), (-4, -9)], w, cc, 1)
    for i in range(5):
        q = -1.75 + 0.24 * (i - 2)
        _stroke(c, [(-4, -12), (-4 + 11 * math.cos(q), -12 + 11 * math.sin(q))], 2.0, mix(WHITE, col, 0.7), 1)
    if drop > 0:
        c.arc(-5, -20, 6.0 * drop, 0, TAU)
        c.set_source_rgba(*INK[:3], 0.9)
        c.set_line_width(2)
        c.stroke_preserve()
        c.set_source_rgba(*col[:3], 1)
        c.fill()
        c.arc(-7, -22, 1.8 * drop, 0, TAU)
        c.set_source_rgba(1, 1, 1, 0.8)
        c.fill()
    c.pop_group_to_source()
    c.paint_with_alpha(a)
    c.restore()


def _held(c, h, hold):
    if hold:
        c.save()
        c.translate(*h(*TIP))
        hold(c)
        c.restore()


def draw(c, st, x, y, s, p="stand", feet=((14.0, 0.0), (-14.0, 0.0)), hold=None, blink=0.0, look=(0.0, 0.0), phase=0.0, shadow=0.0,
         oil=None, grip=False, alpha=1.0):
    """oil = None, or (dark 0..1, drop 0..1): show the oil pouch (needs the wing lowered: the "reach" pose)."""
    p = dict(POSES[p]) if isinstance(p, str) else dict(p)
    br = math.sin(phase * 2.0)
    p["dy"] += -1.2 * br
    p["head"] = (p["head"][0] + 1.0 * math.sin(phase * 0.9), p["head"][1] - 1.6 * br)
    T, h = _frame(p), head_of(p)
    c.save()
    if alpha < 1:
        c.push_group()
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    if shadow > 0:
        c.save()
        c.translate(-20, 4)
        c.scale(1, 0.09)
        c.set_source(_rad(0, 0, 0, 210, [(0, (0.12, 0.07, 0.04), shadow), (1, (0.12, 0.07, 0.04), 0)]))
        c.arc(0, 0, 210, 0, TAU)
        c.fill()
        c.restore()
    if p["legs"] > 0:
        for i, far in ((1, True), (0, False)):
            fx, lift = feet[i]
            _leg(c, T((-6 + (8 if far else 0), -50)), (fx, -3 - lift), far=far)
            _foot(c, fx, -3 - lift, curl=min(1.0, lift / 22), far=far, grip=grip)
    _tail(c, T((-150, -84)), math.atan2(88, -160) + p["tilt"] + p["tail"], p["fan"])
    trunk = [T(q) for q in _spline(TRUNK, 7, closed=True)]
    fwd = clamp((p["head"][0] - 100) / 70)                    # a head held low and forward pulls the neck forward
    lean = 0.28 + p["tilt"] + 0.80 * fwd
    up = (math.sin(lean), -math.cos(lean))
    root = T((52 + 4 * fwd, -196 + 26 * fwd))
    mid, wid = _neck(root, up, h)
    ball = [(root[0] + 50 * math.cos(TAU * i / 40), root[1] + 50 * math.sin(TAU * i / 40)) for i in range(40)]      # the round root of the neck
    sk = _skull(h)
    front = h.cy > -0.2                                       # otherwise the head hangs over the near side of the back
    _draw_crest(c, h, p["crest"], phase * 1.3, -1)
    toward = h.sy > 0.5                                       # the beak points at us: it goes in front of the face
    if front and not toward:
        _held(c, h, hold)
        _draw_bill(c, h, p["gape"])
    _body(c, [trunk, ball, _tube(mid, wid), sk], T, mid, wid)
    c.save()                                                  # white rump, seen when the wing is lowered
    _path(c, trunk)
    c.clip()
    c.set_source(_rad(*T((-128, -108)), 4, 46, [(0, WHITE, 0.95), (1, WHITE, 0.0)]))
    c.paint()
    c.restore()
    dr = p["droop"]

    def TW(q):
        a = T(_rot(q, -0.17 * dr, (60, -150)))
        return a[0] - 4 * dr, a[1] + 10 * dr
    if oil:
        gx, gy = T(GLAND)
        gland(c, gx, gy, 0.72, p["tilt"] - 0.50, *oil)
    _folded_wing(c, TW)
    if front and p["pitch"] > 1.7:                            # reaching down to her own belly: the beak lies over the breast
        _draw_bill(c, h, p["gape"])
        _held(c, h, hold)
        _stroke(c, _ccw(sk), 5.0, INK, clamp((p["pitch"] - 1.7) / 0.3), close=True)
        c.save()
        _path(c, _ccw(sk))
        c.clip()
        c.set_source_rgba(*mix(CIN, CIN_L, 0.08)[:3], 1)
        c.paint()
        c.restore()
    if not front:
        n = len(mid) // 2
        parts = [_ccw(_tube(mid[n - 4:], wid[n - 4:])), _ccw(sk)]
        if not toward:
            _draw_bill(c, h, p["gape"])
        _stroke(c, parts[1], 6.0, INK, 1.0, close=True)
        c.save()
        for z in parts:
            _path(c, z)
        c.clip()
        c.set_source_rgba(*mix(CIN, CIN_L, 0.08)[:3], 1)
        c.paint()
        _strands(c, mid, wid, 90, 5)
        c.restore()
        if not toward:
            _held(c, h, hold)
    _draw_crest(c, h, p["crest"], phase * 1.3, 1)
    _head_front(c, h, blink, look)
    if toward:
        _draw_bill(c, h, p["gape"])
        _held(c, h, hold)
    c.restore()
    if alpha < 1:
        c.pop_group_to_source()
        c.paint_with_alpha(alpha)
    c.restore()


# ================================================================ walking
def walk(u, k=1.0, name="walk"):
    """One walking cycle (two steps). Returns pose, feet. Planted feet slide back at exactly the speed she moves."""
    duty = 0.58
    feet = []
    for ph in (0.0, 0.5):
        f = (u + ph) % 1.0
        if f < duty:
            feet.append((STRIDE * (duty / 2 - f) + 6, 0.0))
        else:
            e = (f - duty) / (1 - duty)
            feet.append((STRIDE * duty * (ease(e) - 0.5) + 6, 20 * math.sin(math.pi * e)))
    v = (u * 2) % 1.0                                         # each step: the head stays where it is, then darts forward
    still = 0.62
    nod = (0.5 - v / still) if v < still else (-0.5 + ease((v - still) / (1 - still)))
    p = pose(name)
    p["head"] = (p["head"][0] + 46 * still * nod * k, p["head"][1] + 3 * math.cos(TAU * v) * k)
    p["dy"] += -3.0 * math.cos(2 * TAU * u + 0.6) * k
    p["tilt"] += 0.025 * math.sin(2 * TAU * u) * k
    p["pitch"] += 0.05 * math.sin(TAU * v) * k
    return p, tuple(feet)


# ================================================================ flight
EL = math.radians(21)


def _wing3(c, side, phi, spread, sweep, wrist, org, far, tuck=0.0):
    """One open wing, in three dimensions seen from a little above. phi = up angle of the arm, spread 0..1 (feathers fanned),
    sweep (radians back), wrist = extra up angle of the hand, tuck 0..1 = the arm is pulled in to the body."""
    def at(out, back):
        """out along the span, back along the chord; the hand bends a bit further than the arm."""
        out *= 1 - 0.90 * tuck
        o1, o2 = min(out, 135.0), max(0.0, out - 135.0)
        Y = o1 * math.sin(phi) + o2 * math.sin(phi + wrist) - back * 0.16 * math.cos(phi)
        Z = (12 + o1 * math.cos(phi) + o2 * math.cos(phi + wrist)) * side
        X = -back - o2 * math.sin(sweep)
        return org[0] + X + Z * 0.07, org[1] - Y * math.cos(EL) + Z * math.sin(EL)

    feathers = []
    for i in range(10):                                       # primaries, the outermost first
        f = i / 9
        a = lerp(lerp(0.62, 0.10, spread), lerp(1.30, 1.42, spread), f ** 0.9)
        feathers.append(("p", i, lerp(205, 140, f), lerp(-12, 8, f), a, lerp(232, 178, f) * (0.90 if i == 0 else 1.0), 18 if i else 13))
    for i in range(9):
        f = i / 8
        feathers.append(("s", i, lerp(132, 8, f), lerp(8, 20, f), lerp(1.45, 1.66, f), lerp(172, 138, f), 19))
    dim = 0.30 if far else 0.0

    def strip(ro, rb, a, ln, w, u0, u1, n=6):
        lf, rt = [], []
        for j in range(n + 1 + (5 if u1 == 1 else 0)):
            u = lerp(u0, u1, j / n) if j < n else (1 - (1 - max(u0, (n - 1) / n)) * (1 - (j - n + 1) / 6) ** 2 if u1 == 1 else u1)
            aa = a + 0.10 * u * u
            o, b = ro + ln * u * math.cos(aa), rb + ln * u * math.sin(aa)
            ww = w * (0.45 + 0.55 * min(1, u * 2.2)) * (math.sqrt(max(0.0, 1 - ((u - 0.86) / 0.14) ** 2)) if u > 0.86 else 1.0)
            no, nb = -math.sin(aa) * ww, math.cos(aa) * ww
            lf.append(at(o + no, b + nb))
            rt.append(at(o - no, b - nb))
        return lf + rt[::-1]
    black, white = mix(BLACK, BLACK_L, 0.10 + dim), mix(WHITE, hexc("#b9aca6"), dim)
    outs = [strip(*q[2:], 0, 1, 14) for q in feathers]
    for q in outs:
        _stroke(c, q, 5, INK, 0.9, close=True)
    for (kind, i, ro, rb, a, ln, w), q in zip(feathers, outs):
        _fill(c, q, black)
        if kind == "p":
            bars = [(0.70, 0.83)] if i < 7 else [(0.93, 1.0), (0.66, 0.74)]
        else:
            bars = [(0.36, 0.45), (0.55, 0.64), (0.74, 0.83), (0.95, 1.0)]
        for u0, u1 in bars:
            _fill(c, strip(ro, rb, a, ln, w, u0, u1, 5), white)
        _stroke(c, [at(ro + ln * u * math.cos(a + 0.10 * u * u), rb + ln * u * math.sin(a + 0.10 * u * u)) for u in (0.1, 0.4, 0.7, 0.95)], 1.2, BLACK_L, 0.9)
        _stroke(c, q, 1.3, mix(BLACK, BLACK_L, 0.5), 0.8, close=True)
    for b0, ln0, cols in ((10, 92, (BLACK, CREAM)), (0, 58, (CREAM, BLACK)), (-6, 34, (MANTLE, MANTLE))):
        for i in range(13):                                   # small feathers that cover the roots
            f = i / 12
            ro = lerp(206, 6, f)
            q = (ro, b0 + (-12 if ro > 140 else lerp(-8, 6, f)), lerp(0.95, 1.62, min(1, f * 1.7)), ln0 * lerp(0.75, 1.0, min(1, f * 2)), 13)
            out = strip(*q, 0, 1, 10)
            _fill(c, out, mix(cols[0], hexc("#6b5a55"), dim))
            _fill(c, strip(*q, 0.30, 0.62, 4), mix(cols[1], hexc("#6b5a55"), dim))
            _stroke(c, out, 1.0, INK, 0.45, close=True)
    lead = [at(o, b) for o, b in ((2, -8), (40, -16), (90, -22), (135, -24), (172, -20), (208, -10))]
    lead = _spline(lead, 5)
    m = len(lead)
    arm = _tube(lead, [lerp(9.5, 3.5, j / (m - 1)) * min(1.0, 0.35 + 0.65 * min(j, m - 1 - j) / 2) for j in range(m)])
    col = mix(mix(MANTLE, CIN, 0.35), hexc("#6b5040"), dim)
    _stroke(c, arm[2:m] + arm[m:2 * m - 2], 3.2, INK, 0.75)
    _fill(c, arm, col)
    if not far and tuck < 0.4:                                # the shoulder melts into the body
        c.set_source(_rad(*lead[0], 2, 30, [(0, CIN, 1), (0.5, CIN, 0.8), (1, CIN, 0.0)]))
        c.arc(*lead[0], 30, 0, TAU)
        c.fill()


def wing_cycle(beat):
    """Wing angle, spread, sweep and wrist for a moment of the beat: a slow deep stroke down, then a half-shut flop up."""
    b = beat % 1.0
    down = 0.46
    if b < down:
        k = ease(b / down)
        return lerp(1.02, -0.62, k), lerp(0.75, 1.0, math.sin(math.pi * min(0.5, b / down))), 0.10, lerp(0.18, -0.30, k)
    k = ease((b - down) / (1 - down))
    q = math.sin(math.pi * (b - down) / (1 - down))
    return lerp(-0.62, 1.02, k), lerp(1.0, 0.75, k) - 0.65 * q, 0.10 + 0.75 * q, lerp(-0.30, 0.18, k) - 0.55 * q


def dip(beat):
    """How far the body sinks (+) or is pushed up (-) during the beat, in units."""
    return 16 * math.cos(TAU * (beat - 0.50))


FLY_O = (-20.0, -125.0)


def fly(c, st, x, y, s, beat, tilt=0.0, crest=0.0, fan=0.15, pitch=0.10, legs=0.0, hold=None, blink=0.0, wings=None, look=(0, 0), phase=0.0, alpha=1.0, brake=0.0, settle=0.0, tuck=0.0):
    """tilt: whole body (radians, - = climbing). wings = (phi, spread, sweep, wrist) overrides the beat. brake 0..1 = landing: body up.
    settle 0..1 (with brake 0.48) = the standing shape, so a cut to draw("stand") at (x + 20 s, y + 125 s) does not jump.
    legs 0..1 = stretched down and forward. tuck 0..1 = the wings fold against the body."""
    def _air(q):                                             # standing trunk space -> the level body in the air
        return _rot((q[0] - FLY_O[0], (q[1] - FLY_O[1]) * lerp(0.68, 1.0, settle)), 0.46)

    w = wings or wing_cycle(beat)
    c.save()
    if alpha < 1:
        c.push_group()
    c.save()
    c.translate(x, y + dip(beat) * s)
    c.scale(s, s)
    body = tilt - 0.95 * brake
    c.rotate(body)
    if tuck < 0.95:
        _wing3(c, -1, *w, (34, -26), True, tuck)
    _tail(c, _air((-146, -88)), math.pi - 0.04 + 0.1 * brake, max(fan, brake))
    if legs > 0:
        for q in (8, -8):
            hp = _air((lerp(-34, -6, settle) + q, -50))
            dx, dy = _rot((30 + q, 62), -body)
            gx, gy = _rot(((14 if q < 0 else -14) - FLY_O[0], -3 - FLY_O[1]), -body)      # where the foot stands after the landing
            ft = (lerp(hp[0] + dx * legs, gx, settle), lerp(hp[1] + dy * legs, gy, settle))
            _leg(c, hp, ft, 0.95, far=q > 0, thigh=legs > 0.5)
            c.save()
            c.translate(*ft)
            c.rotate(-body)
            _foot(c, 0, 0, 0.95, curl=0.75 * (1 - settle), far=q > 0)
            c.restore()
    sx, sy = _rot((POSES["stand"]["head"][0] - FLY_O[0], POSES["stand"]["head"][1] - FLY_O[1]), -body)
    h = _Head(lerp(152 - 16 * brake, sx, settle), lerp(-44 - 34 * brake, sy, settle), lerp(pitch - body * 0.75, 0.06 - body, settle), 0.0)
    trunk = [_air(q) for q in _spline(TRUNK, 7, closed=True)]
    a = -0.35 - 0.3 * brake
    mid, wid = _neck(_air((70, -172)), (math.cos(a), math.sin(a)), h, base_w=42)
    _draw_crest(c, h, crest, phase * 1.3, -1)
    _held(c, h, hold)
    _draw_bill(c, h)
    _body(c, [trunk, _tube(mid, wid), _skull(h)], _air, mid, wid, belly=0.7)
    _draw_crest(c, h, crest, phase * 1.3, 1)
    _head_front(c, h, blink, look)
    if tuck > 0.45:
        _folded_wing(c, _air)
    if tuck < 0.60:
        _wing3(c, 1, *w, (34, -18), False, tuck)
    c.restore()
    if alpha < 1:
        c.pop_group_to_source()
        c.paint_with_alpha(alpha)
    c.restore()


# ================================================================ looking out of a hole
def draw_head(c, st, x, y, s, yaw=0.0, pitch=0.05, crest=0.0, gape=0.0, blink=0.0, look=(0, 0), phase=0.0, hold=None, root=(-46.0, 118.0), base_w=52.0):
    """Head and neck; (x, y) = the skull's middle, root = where the neck comes from. The caller hides the root."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    h = _Head(0, 0, pitch, yaw)
    mid, wid = _neck(root, (0.25, -0.97), h, base_w=base_w)
    toward = h.sy > 0.5                                       # the beak points at us: it goes in front of the face
    _draw_crest(c, h, crest, phase * 1.3, -1)
    _held(c, h, hold)
    if not toward:
        _draw_bill(c, h, gape)
    _body(c, [_tube(mid, wid), _skull(h)], lambda q: (q[0] - 60, q[1] + 260), mid, wid, belly=0.0)
    _draw_crest(c, h, crest, phase * 1.3, 1)
    _head_front(c, h, blink, look)
    if toward:
        _draw_bill(c, h, gape)
    c.restore()


# ================================================================ eggs
def egg_path(c, rx=EGG[0], ry=EGG[1]):
    """A blunt egg lying on its side, the narrower end to the right."""
    pts = []
    for i in range(48):
        a = TAU * i / 48
        pts.append((rx * math.cos(a), ry * math.sin(a) * (1 - 0.13 * math.cos(a) - 0.04 * math.cos(a) ** 2)))
    _path(c, pts)


def egg_colour(k):
    """0 = new laid, milky blue-grey .. 1 = greenish brown."""
    return mix(mix(BLUE, hexc("#a3a88a"), min(1, 1.6 * k)), BROWN, ease(clamp(k * 1.5 - 0.5)))


def draw_egg(c, x, y, s, ang=0.0, k=0.0, seed=1, patch=None, see=None, crack=0.0, ink=1.0):
    """k = painted 0..1 for the whole egg; patch = [(px, py, r, a), ...] wet smears of oil in egg units;
    see(c) = see-through: draws the inside, in egg units; crack 0..1; ink = line width (0.4 for big close-ups)."""
    rx, ry = EGG
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    egg_path(c)
    c.set_source_rgba(*INK[:3], 0.95)
    c.set_line_width(3.2 * ink)
    c.stroke()
    c.save()
    egg_path(c)
    c.clip()
    col = egg_colour(k)
    c.set_source_rgba(*col[:3], 1)
    c.paint()
    r = rng(seed * 7 + 3)
    for i in range(26):                                       # uneven, smeared paint; on a clean egg only a whisper of it
        c.save()
        c.translate(r.uniform(-rx, rx), r.uniform(-ry, ry))
        c.rotate(r.uniform(-0.6, 0.6))
        c.scale(1, 0.35)
        c.arc(0, 0, r.uniform(4, 11), 0, TAU)
        c.restore()
        c.set_source_rgba(*(OIL if i % 3 else hexc("#b7ad78"))[:3], 0.02 + 0.14 * k)
        c.fill()
    for _ in range(40):                                       # tiny dents
        c.arc(r.uniform(-rx, rx), r.uniform(-ry, ry), 0.55, 0, TAU)
        c.set_source_rgba(*mix(col, INK, 0.45)[:3], 0.30)
        c.fill()
    for px, py, pr, a in patch or ():
        c.set_source(_rad(px, py, pr * 0.25, pr, [(0, OIL, 0.80 * a), (0.7, OIL, 0.60 * a), (1, OIL, 0.0)]))
        c.arc(px, py, pr, 0, TAU)
        c.fill()
    g = cairo.RadialGradient(-rx * 0.30, -ry * 0.50, 1, -rx * 0.1, -ry * 0.1, rx * 1.25)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.55)
    g.add_color_stop_rgba(0.35, 1, 1, 1, 0.08)
    g.add_color_stop_rgba(1, 0.12, 0.07, 0.05, 0.50)
    c.set_source(g)
    c.paint()
    if see:
        see(c)
    if crack > 0:
        pts = [(-4, -ry), (1, -11), (-5, -5), (3, 1), (-3, 7), (2, 12), (-2, ry)]
        _stroke(c, pts[:max(2, int(round(len(pts) * crack)))], 1.8, INK, 0.9)
    c.restore()
    c.restore()


# ================================================================ chicks
def draw_chick(c, st, x, y, s, gape=0.0, yaw=35.0, pitch=-0.35, crest=0.25, blink=0.0, look=(0, 0), phase=0.0, reach=0.0):
    """A nestling about ten days old, sitting; (x, y) = where it sits. Pale wide lips, stubby beak, fluff and feather stubs."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    h = _Head(12 + 8 * reach, -118 - 20 * reach + 1.5 * math.sin(phase * 2.2), pitch, yaw, 0.88)
    body = _spline([(-58, -40), (-62, -66), (-40, -92), (0, -100), (34, -84), (50, -52), (46, -18), (20, -2), (-26, -2), (-52, -14)], 6, closed=True)
    mid, wid = _neck((-2, -62), (0.15, -0.98), h, base_w=34)
    wid = [w * 0.88 for w in wid]
    toward = h.sy > 0.42
    _draw_crest(c, h, crest, phase, -1, 0.42)
    if not toward:
        _draw_bill(c, h, 2.6 * gape, 0.40, chick=1)
    polys = [_ccw(body), _ccw(_tube(mid, wid)), _ccw(_skull(h, 1.0, 1.0))]
    r = rng(9)
    for i in range(46):                                       # wisps of down outside the line
        a = r.uniform(math.pi * 0.95, math.pi * 2.02)
        px, py = -6 + 56 * math.cos(a), -46 + 52 * math.sin(a)
        _stroke(c, [(px, py), (px + 13 * math.cos(a + 0.4), py + 13 * math.sin(a + 0.3))], 1.6, WHITE, 0.75)
    for q in polys:
        _stroke(c, q, 5.2, INK, 1, close=True)
    c.save()
    for q in polys:
        _path(c, q)
    c.clip()
    c.set_source(_lin((0, -150), (0, 0), [(0, mix(CIN, MANTLE, 0.15), 1), (0.5, mix(CIN, ROSE, 0.6), 1), (1, mix(ROSE, WHITE, 0.65), 1)]))
    c.paint()
    for i in range(120):
        px, py = r.uniform(-60, 52), r.uniform(-140, -4)
        _stroke(c, [(px, py), (px + r.uniform(-5, 3), py + r.uniform(7, 13))], 1.6, WHITE if i % 2 else CIN_D, 0.35)
    c.restore()
    _folded_wing(c, lambda q: (q[0] * 0.33 - 10, q[1] * 0.33 - 8))      # a short, still growing wing
    _draw_crest(c, h, crest, phase, 1, 0.42)
    _head_front(c, h, blink, look, chick=1)
    if toward:
        _draw_bill(c, h, 2.6 * gape, 0.40, chick=1)
    for sg in (1, -1):                                        # swollen pale lips at the corner of the beak
        if h.depth(34, 12, 14 * sg) > 0:
            g = 0.26 * gape
            corner = h(32, 10, 16 * sg)
            up, lo = ([h(44 + d * math.cos(a), 10 + d * math.sin(a), (10 - d * 0.16) * sg) for d in (3, 10, 17)] for a in (-0.55 * g, g))
            if gape > 0.05:
                _fill(c, [corner] + up + lo[::-1], hexc("#e0655a"))
            for lip in ([corner] + up, [corner] + lo):
                q = _spline(lip, 5)
                t = _tube(q, [0.6 + 3.0 * math.sin(math.pi * (0.12 + 0.86 * i / (len(q) - 1))) for i in range(len(q))])
                _stroke(c, t, 2.0, CIN_D, 0.8, close=True)
                _fill(c, t, hexc("#f9e9c4"))
    c.restore()
