"""PRETZEL — a spotted salamander (Ambystoma maculatum, female), from a dark dot in an egg to a grown animal.

Must-haves, from photos and field guides:
  1. grown: thick, smooth, near-black body with a cool wet shine, slate-grey belly and lower sides with small white flecks
  2. two uneven rows of round yellow spots from head to tail; the ones on the head are orange
  3. broad blunt head, big dark bulging eye set high and far forward, long mouth line that turns up, a skin fold at the throat
  4. 12 upright grooves along each side between front and hind leg; tail round, almost half of her length
  5. short stout legs held out to the sides; FOUR toes in front, FIVE behind, blunt, no claws, no webs
  6. walk: each hind foot is followed by the front foot across from it; the body bends from side to side like an S (best from above)
  7. just hatched: long dusky olive body with small dark flecks, three feathery gills on each side that sweep back and up, a clear fin along the
     back and round the tail, pale belly, front legs only (the hind legs come later)
  8. in the egg: a dark ball with a pale underside, then a bean, then a curled baby with a tail and gill buds

draw(c, st, x, y, s, ...)        grown, side view facing right; (x, y) = ground under her middle. Mirror the context to face left.
      walk (phase in strides or None: move x by STRIDE * s a stride and the feet stay planted), gait 0..1, lift -1..1 head down .. up, tail (phase),
      spots 0..1 they come one after another, young 0..1 browner, blink 0..1 (1 = shut), look, happy, breathe (phase), rim 0..1 cool light on her
      back (night), alpha.   head_world / to_world give points.
draw_top(c, st, x, y, s, ang, ...)  grown, from above, heading +x at ang 0; walk as above, rim, blink.
draw_baby(c, st, x, y, s, ang, ...) egg to hatchling, side view facing right; (x, y) = her shoulder.
      age 0 ball .. 0.3 bean .. 0.6 tail and gill buds .. 1 hatchling; curl (bend of the whole body, + = tail towards the belly), swim (phase),
      wag (size of the swimming wave), legs 0..1 front legs, hind 0..1, gill (phase), blink, look, happy, inside = callable(c, tube) drawn in her
      body, see 0..1 body see-through, alpha.   baby_point(u, v, ...) = a point on her body.
"""
import math

import cairo

from engine.core import TAU, Palette, back_out, clamp, ease, ellipse, hexc, lerp, mix, prog, rng, rot_pt, smooth_path

NAME = "Pretzel"
SPECIES = "spotted salamander"
SKIN = Palette("#302b38", "#6f7087", "#17141d", "#0c0a10")
SKIN_FAR = Palette("#262230", "#4a4a5c", "#131019", "#0c0a10")
YOUNG = Palette("#5b5346", "#948b74", "#3a342b", "#1f1a14")
BELLY = hexc("#83829a")
YELLOW = Palette("#f6c92f", "#ffe88a", "#d79c14", "#5c3f08")
ORANGE = Palette("#f1892b", "#ffc27a", "#c75f12", "#5c2c08")
LARVA = Palette("#6f6a4a", "#aba67c", "#48442f", "#262217")
EGG_DARK = Palette("#463c36", "#85756a", "#2a2320", "#171210")
GILL = hexc("#b0604f")
GILL_D = hexc("#74402f")
IRIS = hexc("#c79a3e")
STRIDE = 190.0
DUTY = 0.70


# ================================================================ a bending body
class Tube:
    """A body along a centre line, with separate sizes to the back (v = -1) and to the belly (v = +1). at(u, v): u 0 tail tip .. 1 nose."""

    def __init__(self, pts, top, bot, n=90):
        self.p, self.t, self.b, self.a = [], [], [], []
        m = len(pts) - 1
        xs, ys = [q[0] for q in pts], [q[1] for q in pts]
        for i in range(n + 1):
            f = i / n * m
            k = min(int(f), m - 1)
            e = f - k

            def cr(v):
                p0, p1, p2, p3 = v[max(k - 1, 0)], v[k], v[k + 1], v[min(k + 2, m)]
                return 0.5 * (2 * p1 + (p2 - p0) * e + (2 * p0 - 5 * p1 + 4 * p2 - p3) * e * e + (3 * p1 - p0 - 3 * p2 + p3) * e ** 3)
            self.p.append((cr(xs), cr(ys)))
            self.t.append(max(0.6, cr(top)))
            self.b.append(max(0.6, cr(bot)))
        last = 0.0
        for i in range(n + 1):
            (x0, y0), (x1, y1) = self.p[max(i - 1, 0)], self.p[min(i + 1, n)]
            a = math.atan2(y1 - y0, x1 - x0)
            while a - last > math.pi:
                a -= TAU
            while a - last < -math.pi:
                a += TAU
            self.a.append(a)
            last = a
        self.n = n
        self.len = sum(math.dist(a, b) for a, b in zip(self.p, self.p[1:]))

    def at(self, u, v=0.0):
        f = clamp(u) * self.n
        k = min(int(f), self.n - 1)
        e = f - k
        x, y = lerp(self.p[k][0], self.p[k + 1][0], e), lerp(self.p[k][1], self.p[k + 1][1], e)
        a = lerp(self.a[k], self.a[k + 1], e)
        r = v * (lerp(self.b[k], self.b[k + 1], e) if v > 0 else lerp(self.t[k], self.t[k + 1], e))
        return x - math.sin(a) * r, y + math.cos(a) * r

    def ang(self, u):
        return self.a[int(clamp(u) * self.n)]

    def outline(self, u0=0.0, u1=1.0, v0=-1.0, v1=1.0, m=70, cap=True):
        us = [lerp(u0, u1, i / m) for i in range(m + 1)]
        up = [self.at(u, v0) for u in us]
        lo = [self.at(u, v1) for u in us]
        nose = []
        if cap:
            (ax, ay), (bx, by) = up[-1], lo[-1]
            cx, cy, r, a = (ax + bx) / 2, (ay + by) / 2, math.dist(up[-1], lo[-1]) / 2, math.atan2(ay - by, ax - bx)
            nose = [(cx + r * math.cos(a + math.pi * i / 12), cy + r * math.sin(a + math.pi * i / 12)) for i in range(1, 12)]
        return up + nose + lo[::-1]

    def blob(self, u, v, ru, rv, n=18, seed=0, wob=0.10):
        """A round patch painted on the skin: it bends with the body. ru in units of length, rv as a share of the half height."""
        r = rng(seed)
        p1, p2 = r.uniform(0, TAU), r.uniform(0, TAU)
        out = []
        for i in range(n):
            a = TAU * i / n
            k = 1 + wob * (math.sin(2 * a + p1) + 0.6 * math.sin(3 * a + p2))
            out.append(self.at(u + ru * k * math.cos(a) / self.len, v + rv * k * math.sin(a)))
        return out


def poly(pts):
    def path(c):
        c.move_to(*pts[0])
        for p in pts[1:]:
            c.line_to(*p)
        c.close_path()
    return path


def _round_off(pts, k, n=200, w=9):
    """The same closed outline with its corners melted away (for the egg and the early baby); k 0..1."""
    d = [0.0]
    ring = pts + pts[:1]
    for p, q in zip(ring, ring[1:]):
        d.append(d[-1] + math.dist(p, q))
    out, j = [], 0
    for i in range(n):
        e = d[-1] * i / n
        while d[j + 1] < e:
            j += 1
        u = (e - d[j]) / max(1e-6, d[j + 1] - d[j])
        out.append((lerp(ring[j][0], ring[j + 1][0], u), lerp(ring[j][1], ring[j + 1][1], u)))
    soft = out
    for _ in range(2):
        soft = [(sum(soft[(i + m) % n][0] for m in range(-w, w + 1)) / (2 * w + 1), sum(soft[(i + m) % n][1] for m in range(-w, w + 1)) / (2 * w + 1)) for i in range(n)]
    return [(lerp(a[0], b[0], k), lerp(a[1], b[1], k)) for a, b in zip(out, soft)]


def loop(pts):
    return lambda c: smooth_path(c, pts, closed=True)


def ink(c, pts, w, col, a=0.9, closed=True, seed=0.0):
    """One smooth pen line whose width breathes a little."""
    n = len(pts)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    if a < 1:                                                                # see-through lines in one stroke: overlapping pieces would show as beads
        c.move_to(*pts[0])
        for q in pts[1:]:
            c.line_to(*q)
        if closed:
            c.close_path()
        c.set_source_rgba(*col[:3], a)
        c.set_line_width(w)
        c.stroke()
        return
    c.set_source_rgba(*col[:3], 1)
    for i in range(n if closed else n - 1):
        c.move_to(*pts[i])
        c.line_to(*pts[(i + 1) % n])
        c.set_line_width(w * (0.85 + 0.28 * math.sin(i * 0.11 + seed)))
        c.stroke()


def taper(c, pts, w0, w1, col, a=1.0, n=14):
    out = []
    m = len(pts) - 1
    for i in range(m * n + 1):
        k = min(i // n, m - 1)
        e = i / n - k
        out.append((lerp(pts[k][0], pts[k + 1][0], e), lerp(pts[k][1], pts[k + 1][1], e)))
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgba(*col[:3], a)
    for i in range(len(out) - 1):
        c.move_to(*out[i])
        c.line_to(*out[i + 1])
        c.set_line_width(lerp(w0, w1, i / (len(out) - 1)))
        c.stroke()


def _eye(c, x, y, r, blink=0.0, look=(0, 0), iris=None, ring=None):
    """A dark bulging eye with a thin gold ring; blink 1 = shut."""
    open_ = 1 - clamp(blink)
    if ring:
        ellipse(c, x, y, r * 1.28, r * 1.2)
        c.set_source_rgba(*ring[:3], 1)
        c.fill()
    if open_ < 0.18:
        c.move_to(x - r, y)
        c.curve_to(x - r * 0.4, y + r * 0.5, x + r * 0.4, y + r * 0.5, x + r, y)
        c.set_source_rgba(0.05, 0.03, 0.04, 1)
        c.set_line_width(r * 0.22)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()
        return
    c.save()
    c.translate(x, y)
    c.scale(1, open_)
    c.arc(0, 0, r, 0, TAU)
    c.set_source_rgba(*(iris or IRIS)[:3], 1)
    c.fill()
    c.arc(look[0] * r * 0.14, look[1] * r * 0.14, r * 0.86, 0, TAU)
    c.set_source_rgba(0.05, 0.035, 0.05, 1)
    c.fill()
    c.arc(-r * 0.30 + look[0] * r * 0.1, -r * 0.36, r * 0.30, 0, TAU)
    c.set_source_rgba(1, 1, 1, 0.96)
    c.fill()
    c.arc(r * 0.34, r * 0.30, r * 0.13, 0, TAU)
    c.set_source_rgba(1, 1, 1, 0.75)
    c.fill()
    c.restore()


def _mix(a, b, k):
    return Palette(*(mix(p, q, k) for p, q in ((a.base, b.base), (a.light, b.light), (a.dark, b.dark), (a.line, b.line))))


# ================================================================ legs (grown)
def _ik(ax, ay, bx, by, l1, l2, side):
    """Joint between a (hip) and b (ankle); side +1 / -1 chooses which way it points."""
    d = max(1e-3, math.hypot(bx - ax, by - ay))
    d2 = clamp(d, abs(l1 - l2) + 0.5, l1 + l2 - 0.5)
    k = clamp((l1 * l1 + d2 * d2 - l2 * l2) / (2 * l1 * d2), -1, 1)
    a = math.atan2(by - ay, bx - ax) + side * math.acos(k)
    return ax + math.cos(a) * l1, ay + math.sin(a) * l1


def _limb_path(p, q, r, w):
    """Outline of a two-part limb p -> q -> r with widths w = (root, joint, wrist)."""
    pts = []
    for i in range(25):
        u = i / 24
        x = (1 - u) ** 2 * p[0] + 2 * u * (1 - u) * (2 * q[0] - (p[0] + r[0]) / 2) + u * u * r[0]
        y = (1 - u) ** 2 * p[1] + 2 * u * (1 - u) * (2 * q[1] - (p[1] + r[1]) / 2) + u * u * r[1]
        pts.append((x, y))
    up, lo = [], []
    for i, (x, y) in enumerate(pts):
        u = i / 24
        a = math.atan2(pts[min(i + 1, 24)][1] - pts[max(i - 1, 0)][1], pts[min(i + 1, 24)][0] - pts[max(i - 1, 0)][0])
        h = (lerp(w[0], w[1], u * 2) if u < 0.5 else lerp(w[1], w[2], u * 2 - 1)) / 2
        up.append((x - math.sin(a) * h, y + math.cos(a) * h))
        lo.append((x + math.sin(a) * h, y - math.cos(a) * h))
    return up + lo[::-1]


def _toe(x, y, dx, dy, w):
    """A blunt toe from (x, y) along (dx, dy): a little thinner in the middle, round at the tip."""
    L = math.hypot(dx, dy) or 1
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    up = [(x + ux * L * u + nx * w * k, y + uy * L * u + ny * w * k) for u, k in ((0, 0.62), (0.45, 0.46), (0.82, 0.50))]
    lo = [(x + ux * L * u - nx * w * k, y + uy * L * u - ny * w * k) for u, k in ((0.82, 0.50), (0.45, 0.46), (0, 0.62))]
    return up + [(x + ux * (L + w * 0.1), y + uy * (L + w * 0.1))] + lo


def _paint_union(c, paths, pal, box, line=3.0, sheen=0.5, melt=None):
    """Several shapes as one wet-skinned part: one ink line round all of them, one soft fill, a cool shine at the top.
    melt = (x, y, r0, r1): see-through inside r0, solid outside r1, so a leg grows out of the body without a seam."""
    x, y, r = box
    c.push_group()
    for p in paths:
        p(c)
        c.set_source_rgba(*pal.line[:3], 1)
        c.set_line_width(line * 2)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.stroke()
    c.push_group()
    for p in paths:
        p(c)
        c.set_source_rgba(*pal.base[:3], 1)
        c.fill()
    c.set_operator(cairo.OPERATOR_ATOP)
    g = cairo.LinearGradient(x, y - r, x, y + r)
    g.add_color_stop_rgba(0, *pal.light[:3], 0.55 * sheen)
    g.add_color_stop_rgba(0.5, *pal.light[:3], 0.0)
    g.add_color_stop_rgba(1, *pal.dark[:3], 0.7)
    c.set_source(g)
    c.paint()
    c.pop_group_to_source()
    c.paint()
    c.pop_group_to_source()
    if melt:
        g = cairo.RadialGradient(melt[0], melt[1], melt[2], melt[0], melt[1], melt[3])
        g.add_color_stop_rgba(0, 0, 0, 0, 0)
        g.add_color_stop_rgba(1, 0, 0, 0, 1)
        c.mask(g)
    else:
        c.paint()


FRONT_TOES = ((-2, 33), (32, 42), (68, 41), (114, 32))                     # (direction on the ground: 0 ahead, 90 towards us; length)
HIND_TOES = ((14, 33), (42, 42), (70, 45), (98, 42), (132, 33))


def _leg_side(c, root, foot, front, pal, air=0.0, far=False, spots=1.0):
    ax, ay = foot[0] - 3, foot[1] - 11
    l1, l2 = (46, 44) if front else (50, 47)
    q = _ik(root[0], root[1], ax, ay, l1, l2, 1 if front else -1)           # elbow points back, knee points ahead
    w = (36, 27, 18) if front else (42, 31, 20)
    toes = []
    sy = -0.34 if far else 0.62
    for deg, L in (FRONT_TOES if front else HIND_TOES):
        a = math.radians(deg + (0 if front else 26 * clamp((root[0] - foot[0] - 12) / 45)))      # foot far behind: the toes turn back, clear of the shin
        dx, dy = math.cos(a) * L, math.sin(a) * L * sy + (0 if far else 4)
        dx, dy = rot_pt(dx, dy, 0.75 * air)
        toes.append(poly(_toe(foot[0] + dx * 0.10, foot[1] - 6 + dy * 0.10, dx, dy, 7.6)))

    def palm(cc):
        ellipse(cc, foot[0] + 1, foot[1] - 7, 11.5, 8, 0.5 * air)

    def hip(cc):                                                             # round top, so no corner shows where the leg fades into the body
        ellipse(cc, root[0], root[1], w[0] / 2, w[0] / 2)
    _paint_union(c, [poly(_limb_path(root, q, (ax, ay), w)), hip] + toes + [palm], pal, (root[0], (root[1] + foot[1]) / 2 - 8, 56), sheen=0.75, melt=None if far else (root[0], root[1], 13, 35))
    if not far and spots > 0:                                                # one or two small yellow spots on the upper leg
        for dx, dy, r in ((lerp(root[0], q[0], 0.80), lerp(root[1], q[1], 0.80), 6.5), (lerp(q[0], ax, 0.4), lerp(q[1], ay, 0.4), 4.8)):
            ellipse(c, dx, dy, r * spots, r * 0.9 * spots)
            c.set_source_rgba(*YELLOW.base[:3], 1)
            c.fill()


def _foot(phase, home, reach, gait, lift=20):
    """Foot place in body coords at this phase of the stride: planted and sliding back with the ground, then swung ahead."""
    p = phase % 1.0
    if p < DUTY:
        return home + reach * (0.5 - p / DUTY) * gait, 0.0, 0.0
    k = (p - DUTY) / (1 - DUTY)
    return home + reach * (-0.5 + ease(k)) * gait, -lift * math.sin(math.pi * k) * gait, math.sin(math.pi * min(1, k * 1.25)) * gait


# ================================================================ grown, side view
SPOTS = [  # (u along the body, v, radius along, share of half height, orange)
    (0.745, -0.70, 10, 0.22, 1), (0.706, -0.38, 11, 0.24, 1), (0.672, -0.68, 11, 0.24, 0.6), (0.630, -0.36, 12, 0.23, 0), (0.590, -0.62, 13, 0.24, 0), (0.538, -0.34, 12, 0.22, 0),
    (0.488, -0.64, 14, 0.24, 0), (0.440, -0.38, 12, 0.22, 0), (0.392, -0.66, 13, 0.24, 0), (0.345, -0.36, 11, 0.24, 0), (0.300, -0.58, 12, 0.28, 0), (0.252, -0.34, 10, 0.30, 0),
    (0.206, -0.52, 10, 0.34, 0), (0.160, -0.30, 9, 0.36, 0), (0.115, -0.42, 8, 0.40, 0), (0.072, -0.2, 6, 0.45, 0)]


def _body_side(lift, tail, breathe):
    h = 22 * lift
    b = 1 + 0.02 * math.sin(breathe)
    w = [7 * math.sin(tail - i * 0.9) * k for i, k in enumerate((1.0, 0.7, 0.35))]
    pts = [(-356, -9 + 0.3 * w[0]), (-290, -13 + 0.4 * w[1]), (-215, -24 + 0.3 * w[2]), (-140, -44), (-70, -60), (15, -66), (95, -67), (150, -71 - 0.25 * h), (192, -80 - 0.7 * h),
           (228, -85 - 1.0 * h), (258, -85 - 1.2 * h), (276, -84 - 1.3 * h), (287, -84 - 1.4 * h)]
    top = [0.8, 10, 21, 32, 41, 46 * b, 43, 37, 32, 37, 39, 38, 34]
    bot = [0.8, 8, 17, 29, 41, 46 * b, 42, 35, 31, 29, 27, 26, 24]
    return Tube(pts, top, bot)


def _spot(c, pts, pal, k):
    if k <= 0:
        return
    cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    pts = [(lerp(cx, x, k), lerp(cy, y, k)) for x, y in pts]
    loop(pts)(c)
    c.set_source_rgba(*pal.dark[:3], 1)
    c.fill()
    loop([(lerp(cx, x, 0.88) - 0.5, lerp(cy, y, 0.88) - 1.2) for x, y in pts])(c)
    c.set_source_rgba(*pal.base[:3], 1)
    c.fill()
    loop([(lerp(cx, x, 0.42) - 1.5, lerp(cy, y, 0.38) - 2.5) for x, y in pts])(c)
    c.set_source_rgba(*pal.light[:3], 0.55)
    c.fill()


def draw(c, st, x, y, s=1.0, walk=None, gait=1.0, lift=0.0, tail=0.0, spots=1.0, young=0.0, blink=0.0, look=(0, 0), happy=0.8, breathe=0.0, rim=0.0, alpha=1.0):
    ph = walk if walk is not None else 0.0
    g = gait if walk is not None else 0.0
    pal, far = _mix(SKIN, YOUNG, young), _mix(SKIN_FAR, YOUNG, young * 0.7)
    bob = -2.2 * math.cos(ph * TAU * 2) * g
    T = _body_side(lift + 0.10 * math.sin(ph * TAU) * g, tail + ph * TAU, breathe)
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.push_group()
    reach = STRIDE * DUTY
    feet = {k: _foot(ph + o, hx, reach, g) for k, o, hx in (("nh", 0.0, -66), ("ff", 0.95, 152), ("fh", 0.5, -56), ("nf", 0.45, 142))}
    still = {"nh": -92, "ff": 178, "fh": -44, "nf": 128}                     # standing still: feet a little apart so all four read
    feet = {k: (lerp(still[k], v[0], g), v[1], v[2]) for k, v in feet.items()}
    c.save()
    c.translate(0, bob)
    for k, root, fr in (("fh", (-72, -50), False), ("ff", (126, -56), True)):
        f = feet[k]
        _leg_side(c, root, (f[0] + 10, f[1] - 13 - bob), fr, far, f[2], far=True)
    out = T.outline()
    path = poly(out)
    c.push_group()
    path(c)
    c.set_source_rgba(*pal.base[:3], 1)
    c.fill()
    c.save()
    path(c)
    c.clip()
    for i in range(12):                                                      # slate lower side and belly, in soft steps
        poly(T.outline(0.0, 1.0, 0.12 + 0.075 * i, 1.2, cap=True))(c)
        c.set_source_rgba(*mix(BELLY, pal.light, 0.35 * young)[:3], 0.11)
        c.fill()
    for i in range(9):                                                       # wet shine along the back
        poly(T.outline(0.03, 0.99 - 0.022 * i, -0.96 + 0.018 * i, -0.20 - 0.055 * i, cap=False))(c)
        c.set_source_rgba(*pal.light[:3], 0.075)
        c.fill()
    for i in range(12):                                                      # the upright grooves between the legs
        u = lerp(0.365, 0.625, i / 11)
        pts = [T.at(u + 0.004 * math.sin(v * 2.2), v) for v in (-0.55, -0.2, 0.2, 0.55, 0.85)]
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        smooth_path(c, pts)
        c.set_source_rgba(*pal.dark[:3], 0.75)
        c.set_line_width(3.2)
        c.stroke()
        smooth_path(c, [(px + 3.0, py) for px, py in pts])
        c.set_source_rgba(*pal.light[:3], 0.20)
        c.set_line_width(2.4)
        c.stroke()
    r = rng(11)
    for _ in range(95):                                                      # small white flecks low on the side
        u, v = r.uniform(0.14, 0.97), r.uniform(0.22, 0.98)
        px, py = T.at(u, v)
        c.arc(px, py, r.uniform(0.7, 1.8), 0, TAU)
        c.set_source_rgba(0.93, 0.95, 1, r.uniform(0.25, 0.7))
        c.fill()
    c.restore()
    ink(c, out, 3.6, pal.line, 1, seed=1)
    for i, (u, v, ru, rv, o) in enumerate(SPOTS):
        f = i / len(SPOTS) * 0.8
        k = back_out(prog(spots, f, f + 0.2)) if 0.01 < spots < 1 else (spots if spots >= 1 else 0)
        _spot(c, T.blob(u, v, ru, rv * 1.12, seed=40 + i), _mix(YELLOW, ORANGE, o), k)
    if rim > 0:
        ink(c, [T.at(0.02 + 0.93 * i / 70, -0.97) for i in range(71)], 3.4, hexc("#b9cdea"), 0.75 * rim, closed=False)
    c.pop_group_to_source()
    c.paint()
    e = T.at(0.806, -0.50)                                                   # the head: mouth, nostril, eye
    c.save()
    c.translate(*e)
    c.rotate(T.ang(0.86))
    jaw = [(60, 22), (46, 28 + 1.0 * happy), (18, 33), (-12, 32 - 3 * happy), (-25, 25 - 9 * happy)]    # long mouth line, turned up at the corner
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    smooth_path(c, jaw)
    c.set_source_rgba(0.03, 0.02, 0.04, 0.95)
    c.set_line_width(3.4)
    c.stroke()
    smooth_path(c, [(px, py + 3.6) for px, py in jaw[:-1]])
    c.set_source_rgba(*mix(BELLY, (1, 1, 1, 1), 0.35)[:3], 0.55)
    c.set_line_width(2.2)
    c.stroke()
    ellipse(c, 57, 4, 2.4, 1.9)
    c.set_source_rgba(0.02, 0.01, 0.03, 0.95)
    c.fill()
    ellipse(c, -1, 0, 21, 20)                                                # the bulge the eye sits in
    c.set_source_rgba(*mix(pal.base, pal.light, 0.25)[:3], 1)
    c.fill()
    _eye(c, 1, -1, 15.5, blink, look)
    c.arc(1, -1, 18.5, math.pi * 1.12, math.pi * 1.9)
    c.set_source_rgba(*pal.light[:3], 0.8)
    c.set_line_width(2.4)
    c.stroke()
    c.restore()
    smooth_path(c, [T.at(0.700 + 0.012 * math.sin(v * 3), v) for v in (0.05, 0.35, 0.65, 0.95)])
    c.set_source_rgba(*pal.dark[:3], 0.8)
    c.set_line_width(3.2)
    c.stroke()
    for k, root, fr in (("nh", (-84, -42), False), ("nf", (136, -48), True)):
        f = feet[k]
        _leg_side(c, root, (f[0], f[1] + 17 - bob), fr, pal, f[2], spots=clamp(spots * 3 - 2))
    c.restore()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def to_world(x, y, s, p):
    return x + p[0] * s, y + p[1] * s


def head_world(x, y, s, lift=0.0):
    p = _body_side(lift, 0, 0).at(0.806, -0.4)
    return x + p[0] * s, y + p[1] * s


# ================================================================ grown, from above
def _spine_top(ph, g, tail):
    """Centre line from tail tip to nose, x ahead: hips and shoulders turn against each other, so the trunk bends like a C, one way and then the other."""
    A = 0.44 * g
    psi_s, psi_p = A * math.sin(ph * TAU), -A * math.sin(ph * TAU)
    n = 12
    L = 218.0
    tr = [(0.0, 0.0)]
    for i in range(n):                                                       # trunk: hips -> shoulders
        a = lerp(psi_p, psi_s, (i + 0.5) / n)
        tr.append((tr[-1][0] + math.cos(a) * L / n, tr[-1][1] + math.sin(a) * L / n))
    mx, ends = (tr[0][0] + tr[-1][0]) / 2, (tr[0][1] + tr[-1][1]) / 2
    my = ends + 0.5 * (tr[n // 2][1] - ends)
    tr = [(px - mx + 20, py - my) for px, py in tr]
    neck = [tr[-1]]
    for i in range(5):                                                       # neck and head turn back to look where she is going
        a = psi_s * (0.45 - 0.16 * i)
        neck.append((neck[-1][0] + math.cos(a) * 24, neck[-1][1] + math.sin(a) * 24))
    tl = [tr[0]]
    for i in range(14):                                                      # the tail follows in a lazy wave
        u = (i + 0.5) / 14
        a = psi_p * (1 - u) + (0.30 * g + 0.22 * (1 - g)) * u ** 0.7 * 1.6 * math.sin(ph * TAU - 2.6 * u + tail)
        tl.append((tl[-1][0] - math.cos(a) * 17.0, tl[-1][1] - math.sin(a) * 17.0))
    return tl[::-1] + tr[1:] + neck[1:], tr[0], tr[-1], psi_p, psi_s


TOP_SPOTS = [(0.905, 0.52, 10, 0.19, 1), (0.895, -0.50, 10, 0.19, 1), (0.855, -0.40, 9, 0.22, 1), (0.845, 0.46, 10, 0.24, 1), (0.80, -0.55, 12, 0.23, 0.2), (0.775, 0.50, 12, 0.23, 0.2),
             (0.725, -0.42, 13, 0.21, 0), (0.70, 0.56, 13, 0.21, 0), (0.66, -0.58, 13, 0.21, 0), (0.625, 0.44, 12, 0.20, 0), (0.58, -0.46, 13, 0.21, 0), (0.55, 0.58, 13, 0.21, 0),
             (0.505, -0.58, 12, 0.21, 0), (0.47, 0.44, 12, 0.22, 0), (0.43, -0.40, 12, 0.25, 0), (0.395, 0.50, 11, 0.26, 0), (0.35, -0.48, 11, 0.28, 0), (0.31, 0.40, 10, 0.30, 0),
             (0.265, -0.40, 10, 0.34, 0), (0.22, 0.34, 9, 0.36, 0), (0.17, -0.30, 8, 0.42, 0), (0.12, 0.22, 7, 0.46, 0)]
TOP_WIDTH = [(0, 0.8), (0.10, 9), (0.22, 16), (0.34, 24), (0.43, 31), (0.50, 38), (0.60, 43), (0.70, 41), (0.77, 35), (0.83, 31), (0.875, 38), (0.93, 42), (0.965, 41), (1.0, 34)]


def _leg_top(c, root, foot, front, side, pal, air, heading):
    """Seen from above: upper leg out to the side, lower leg forward or back to the foot, toes spread."""
    l1, l2 = (56, 46) if front else (60, 50)
    toes = []
    lens_ = (27, 37, 38, 28) if front else (24, 35, 41, 38, 27)
    n = len(lens_)
    base = (0.50 if front else 1.38) * side + heading                        # hind toes point out and back, clear of the shin, so all five show
    for i in range(n):
        f = (i / (n - 1) - 0.5) * (2.0 if front else 2.25)
        L = lens_[i if side > 0 else n - 1 - i]
        a = base + f * (1 - 0.35 * air)
        toes.append(poly(_toe(foot[0] + math.cos(a) * 4, foot[1] + math.sin(a) * 4, math.cos(a) * L, math.sin(a) * L, 8.4)))
    q = _ik(root[0], root[1], foot[0], foot[1], l1, l2, (1 if front else -1) * side)

    def palm(cc):
        ellipse(cc, foot[0], foot[1], 12.5, 11.5, base)
    _paint_union(c, [poly(_limb_path(root, q, foot, (36, 29, 20) if front else (42, 33, 21)))] + toes + [palm], pal, (root[0], root[1], 90), sheen=0.65, melt=(root[0], root[1], 2, 8))
    for k, r in ((0.72, 6.0), (1.0, 4.6)):
        ellipse(c, lerp(root[0], q[0], k), lerp(root[1], q[1], k), r, r)
        c.set_source_rgba(*YELLOW.base[:3], 1)
        c.fill()


def draw_top(c, st, x, y, s=1.0, ang=0.0, walk=None, gait=1.0, tail=0.0, rim=0.0, blink=0.0, shadow=0.35, alpha=1.0):
    ph = walk if walk is not None else 0.0
    g = gait if walk is not None else 0.0
    pal = SKIN
    pts, hip, sho, ap, as_ = _spine_top(ph, g, tail)
    n = len(pts)

    def w(u):
        for (u0, w0), (u1, w1) in zip(TOP_WIDTH, TOP_WIDTH[1:]):
            if u <= u1:
                return lerp(w0, w1, (u - u0) / (u1 - u0))
        return TOP_WIDTH[-1][1]
    ws = [w(i / (n - 1)) for i in range(n)]
    T = Tube(pts, ws, ws, n=120)
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    if shadow:
        c.save()
        c.translate(*rot_pt(7, 16, -ang))
        poly(T.outline())(c)
        c.set_source_rgba(0.02, 0.03, 0.06, shadow)
        c.fill()
        c.restore()
    reach = STRIDE * DUTY
    for k, o, fr, side in (("lh", 0.0, False, -1), ("rf", 0.95, True, 1), ("rh", 0.5, False, 1), ("lf", 0.45, True, -1)):
        fx, up, air = _foot(ph + o, 0, reach, g)
        a, r0 = (as_, sho) if fr else (ap, hip)
        root = (r0[0] - math.sin(a) * side * 10, r0[1] + math.cos(a) * side * 10)
        stand = {"lh": -14, "rf": 18, "rh": 20, "lf": -12}[k] * (1 - g)
        foot = ((134 if fr else -86) + fx + stand, side * ((84 if fr else 88) - 7 * air))
        _leg_top(c, root, foot, fr, side, pal, air, 0.5 * a)
    out = T.outline(m=110)
    path = poly(out)
    path(c)
    c.set_source_rgba(*pal.base[:3], 1)
    c.fill()
    c.save()
    path(c)
    c.clip()
    for i in range(10):
        poly(T.outline(0.02, 0.995 - 0.012 * i, -0.72 + 0.066 * i, 0.72 - 0.066 * i, cap=False))(c)
        c.set_source_rgba(*pal.light[:3], 0.055)
        c.fill()
    for sg in (-1, 1):
        poly(T.outline(0.1, 1.0, 0.80 * sg, 1.1 * sg, cap=False))(c)
        c.set_source_rgba(*BELLY[:3], 0.30)
        c.fill()
        for i in range(12):
            u = lerp(0.475, 0.735, i / 11)
            smooth_path(c, [T.at(u - 0.006, 0.30 * sg), T.at(u, 0.62 * sg), T.at(u + 0.002, 0.98 * sg)])
            c.set_source_rgba(*pal.dark[:3], 0.7)
            c.set_line_width(3)
            c.stroke()
    r = rng(17)
    for _ in range(60):
        u, v = r.uniform(0.15, 0.98), r.choice((-1, 1)) * r.uniform(0.72, 0.98)
        c.arc(*T.at(u, v), r.uniform(0.7, 1.6), 0, TAU)
        c.set_source_rgba(0.93, 0.95, 1, r.uniform(0.25, 0.65))
        c.fill()
    c.restore()
    ink(c, out, 3.6, pal.line, 1, seed=2)
    for i, (u, v, ru, rv, o) in enumerate(TOP_SPOTS):
        _spot(c, T.blob(u, v, ru, rv * 1.1, seed=70 + i), _mix(YELLOW, ORANGE, o), 1.0)
    if rim > 0:
        sg = -1 if math.cos(ang) > 0 else 1
        ink(c, [T.at(0.03 + 0.92 * i / 80, 0.96 * sg) for i in range(81)], 3.2, hexc("#b9cdea"), 0.7 * rim, closed=False)
    for sg in (-1, 1):                                                       # eyes: two bulges at the sides of the head
        ex, ey = T.at(0.942, 0.74 * sg)
        ellipse(c, ex, ey, 14.5, 13, T.ang(0.94))
        c.set_source_rgba(*mix(pal.base, pal.light, 0.22)[:3], 1)
        c.fill()
        _eye(c, *T.at(0.945, 0.82 * sg), 10.5, blink, (0.4, 0.2 * sg))
        nx, ny = T.at(0.995, 0.36 * sg)
        ellipse(c, nx + 5, ny, 1.9, 1.6)
        c.set_source_rgba(0.02, 0.01, 0.03, 0.95)
        c.fill()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


# ================================================================ egg to hatchling
def _baby_tube(age, curl, swim, wag):
    k1 = ease(prog(age, 0.05, 0.35))                                         # ball -> bean
    k2 = ease(prog(age, 0.30, 0.65))                                         # bean -> head, tail bud
    k3 = ease(prog(age, 0.60, 1.0))                                          # -> hatchling
    LB = lerp(lerp(lerp(34, 92, k1), 196, k2), 292, k3)                      # shoulder to tail tip
    LH = lerp(lerp(lerp(34, 40, k1), 50, k2), 62, k3)                        # shoulder to nose
    n = 60
    back = [(0.0, 0.0)]
    for i in range(n):
        u = (i + 0.5) / n
        a = curl * u ** 1.1 + wag * (0.15 + 0.85 * u) * math.sin(swim - 4.2 * u)
        back.append((back[-1][0] - math.cos(a) * LB / n, back[-1][1] + math.sin(a) * LB / n))
    head = []
    m = 26
    hx, hy = 0.0, 0.0
    for i in range(m):
        a = -(curl * 0.16) * (i + 0.5) / m + 0.10 * wag * math.sin(swim + 1)
        hx, hy = hx + math.cos(a) * LH / m, hy - math.sin(a) * LH / m
        head.append((hx, hy))
    pts = back[::-1] + head

    def prof(u, lead):
        """Half height at u (0 tail tip .. 1 nose); lead -1 back, +1 belly."""
        ball = math.sqrt(max(0.0, 1 - (2 * u - 1) ** 2)) * 36
        bean = (max(0.0, 1 - abs(2 * u - 1) ** 3.0)) ** 0.55 * 29 * (1.0 if lead < 0 else 1.14)
        S = LB / (LB + LH)
        if u < S:
            q = u / S                                                         # tail tip .. shoulder
            bud = lerp(1.5, 21, ease(min(1, q * 1.25)) ** 0.9) + (14 if lead > 0 else 2) * math.sin(math.pi * clamp((q - 0.40) / 0.60))
            lar = lerp(1.5, 17 if lead < 0 else 14, ease(prog(q, 0.0, 0.62))) + (3 if lead < 0 else 9) * math.sin(math.pi * clamp((q - 0.45) / 0.58))
        else:
            q = (u - S) / (1 - S)
            bud = lerp(21, 27, ease(q / 0.5)) if q < 0.5 else 27 * math.sqrt(max(0.0005, 1 - ((q - 0.5) / 0.5001) ** 2))
            lar = (lerp(17, 24, ease(q * 2)) if q < 0.5 else 24 * math.sqrt(max(0.0005, 1 - ((q - 0.5) / 0.5001) ** 2))) * (1.0 if lead < 0 else 0.94)
        return lerp(lerp(lerp(ball, bean, k1), bud, k2), lar, k3)
    d = [0.0]                                                                # u by length, so the profile sits on the right part of the body
    for p, q in zip(pts, pts[1:]):
        d.append(d[-1] + math.dist(p, q))
    us = [v / d[-1] for v in d]
    T = Tube(pts, [prof(u, -1) for u in us], [prof(u, 1) for u in us], n=170)
    return T, n / (len(pts) - 1), k1, k2, k3                                 # the second value is the shoulder's place in Tube.at


def baby_point(u, v, age=1.0, curl=0.0, swim=0.0, wag=0.0):
    """Local point on her body: u 0 tail tip .. 1 nose by index of the centre line, v -1 back .. 1 belly."""
    return _baby_tube(age, curl, swim, wag)[0].at(u, v)


def baby_world(x, y, s, ang, p):
    q = rot_pt(p[0] * s, p[1] * s, ang)
    return x + q[0], y + q[1]


def _gills(c, root, a0, L, phase, k, far=False):
    """Three feathery gills from just behind the head, swept back and up."""
    for j in range(3):
        a = a0 - 0.40 * (j - 0.6) + 0.10 * math.sin(phase * 1.6 + j)
        ln = L * (1.0, 1.12, 0.92)[j] * k
        stem = []
        for i in range(13):
            u = i / 12
            b = a + 0.55 * u * u + 0.10 * math.sin(phase * 2.1 + 2.2 * u + j)
            stem.append((root[0] + 4 * j + math.cos(b) * ln * u, root[1] - 2 * j + math.sin(b) * ln * u))
        col, dk = (mix(GILL, LARVA.dark, 0.45), GILL_D) if far else (GILL, GILL_D)
        for i in range(2, 13):                                               # the fine filaments, on both sides
            (x0, y0), (x1, y1) = stem[i - 1], stem[i]
            h = math.atan2(y1 - y0, x1 - x0)
            fl = 13 * k * math.sin(math.pi * (0.16 + 0.80 * i / 12)) * (1 + 0.12 * math.sin(phase * 3 + i))
            for sg in (-1, 1):
                q = h + sg * 0.95
                c.move_to(x1, y1)
                c.line_to(x1 + math.cos(q) * fl, y1 + math.sin(q) * fl)
                c.set_source_rgba(*mix(col, (1, 0.8, 0.72, 1), 0.28)[:3], 0.95)
                c.set_line_width(2.5)
                c.set_line_cap(cairo.LINE_CAP_ROUND)
                c.stroke()
        taper(c, stem, 6.2 * k, 2.0 * k, dk, n=2)
        taper(c, stem, 3.6 * k, 1.2 * k, col, n=2)


def _baby_leg(c, x, y, k, ang, n, pal, phase):
    """A thin soft leg with n tiny toes."""
    a = ang + 0.16 * math.sin(phase)
    kx, ky = x + math.cos(a) * 24 * k, y + math.sin(a) * 24 * k
    b = a + 0.75
    fx, fy = kx + math.cos(b) * 20 * k, ky + math.sin(b) * 20 * k
    for wd, col in ((11.0, pal.line), (7.2, mix(pal.base, pal.light, 0.35))):
        for i in range(n):
            q = b + (i / (n - 1) - 0.5) * 1.5
            taper(c, [(fx, fy), (fx + math.cos(q) * 11 * k, fy + math.sin(q) * 11 * k)], wd * 0.50 * k, wd * 0.30 * k, col, n=4)
        taper(c, [(x, y), (kx, ky), (fx, fy)], wd * k, wd * 0.72 * k, col, n=6)


def draw_baby(c, st, x, y, s=1.0, ang=0.0, age=1.0, curl=0.0, swim=0.0, wag=0.0, legs=None, hind=0.0, gill=0.0, blink=0.0, look=(0, 0), happy=0.8, inside=None, see=0.0, face=True, alpha=1.0):
    T, S, k1, k2, k3 = _baby_tube(age, curl, swim, wag)
    pal = _mix(EGG_DARK, LARVA, k3 * 0.95)
    legs = k3 if legs is None else legs
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    gk = ease(prog(age, 0.55, 1.0))
    if gk > 0.05:
        _gills(c, T.at(S + 0.035, -0.45), math.pi + 0.80, 54, gill + 1.4, gk, far=True)
    fk = ease(prog(age, 0.45, 0.95))                                         # the clear fin: along the back, round the tail, back along its underside
    if fk > 0.02:
        m = 46
        up, lo = [], []
        for i in range(m + 1):
            f = 1 - i / m
            u = S * 0.93 * i / m
            h = 26 * fk * (f ** 0.55) * (1 - f ** 7)
            g = 21 * fk * clamp((f - 0.34) / 0.3) ** 0.8 * (1 - f ** 7)
            a = T.ang(u)
            (px, py), (qx, qy) = T.at(u, -1), T.at(u, 1)
            up.append((px + math.sin(a) * h, py - math.cos(a) * h))
            lo.append((qx - math.sin(a) * g, qy + math.cos(a) * g))
        poly(up + lo[::-1])(c)
        c.set_source_rgba(*mix(pal.light, (1, 1, 1, 1), 0.35)[:3], 0.42)
        c.fill()
        ink(c, up, 2.0, pal.dark, 0.65, closed=False)
        ink(c, lo, 2.0, pal.dark, 0.5, closed=False)
        r = rng(5)
        for _ in range(26):
            i = r.randrange(3, m - 6)
            e = r.uniform(0.2, 0.85)
            p, q = up[i], T.at(S * 0.93 * i / m, -1)
            c.arc(lerp(q[0], p[0], e), lerp(q[1], p[1], e), r.uniform(1.0, 2.2), 0, TAU)
            c.set_source_rgba(*pal.dark[:3], 0.55 * fk)
            c.fill()
    if hind > 0.02:
        _baby_leg(c, *T.at(S * 0.50, 0.7), hind * 0.9, math.pi * 0.62, 5, pal, gill * 1.2 + 2)
    out = T.outline(m=90)
    if k2 < 1:
        out = _round_off(out, 1 - ease(prog(k2, 0.5, 1)))
    path = poly(out)
    c.push_group()
    path(c)
    c.set_source_rgba(*pal.base[:3], 1)
    c.fill()
    c.save()
    path(c)
    c.clip()
    pale = mix(hexc("#d9cba6"), hexc("#e8dcc0"), k3)
    for i in range(30):                                                      # pale underside, with the yolk
        poly(T.outline(0.36 * k2 - 0.0083 * i * k2, 1.0, 0.08 + 0.0283 * i + 0.1 * (1 - k1), 1.2, cap=True))(c)
        c.set_source_rgba(*pale[:3], 0.050 * k1)
        c.fill()
    for i in range(24):
        poly(T.outline(0.04, 0.97, -0.95 + 0.0067 * i, -0.15 - 0.02 * i, cap=False))(c)
        c.set_source_rgba(*pal.light[:3], 0.026 * k1)
        c.fill()
    if k1 < 1:                                                               # the egg itself: dark on top, cream below, softly round
        mx, my = T.at(0.5)
        g = cairo.LinearGradient(mx, my - 36, mx, my + 36)
        for p, col, al in ((0.0, pal.light, 0.55), (0.35, pal.light, 0.0), (0.50, pale, 0.0), (0.78, pale, 0.80), (1.0, pale, 0.95)):
            g.add_color_stop_rgba(p, *col[:3], al * (1 - k1))
        c.set_source(g)
        c.paint()
        g = cairo.RadialGradient(mx - 12, my - 14, 2, mx - 12, my - 14, 20)
        g.add_color_stop_rgba(0, 1, 1, 1, 0.45 * (1 - k1))
        g.add_color_stop_rgba(1, 1, 1, 1, 0)
        c.set_source(g)
        c.paint()
    if k2 > 0.2:
        r = rng(8)
        for _ in range(120):                                                 # dusky flecks on the back and head
            u, v = r.uniform(0.03, 0.97), r.uniform(-0.95, 0.35)
            c.arc(*T.at(u, v), r.uniform(1.1, 3.0), 0, TAU)
            c.set_source_rgba(*pal.dark[:3], 0.55 * k2)
            c.fill()
    c.restore()
    ink(c, out, 3.0, pal.line, 1, seed=3)
    c.pop_group_to_source()
    c.paint_with_alpha(1 - 0.62 * see)
    if inside:
        c.save()
        path(c)
        c.clip()
        inside(c, T)
        c.restore()
    if gk > 0.05:
        _gills(c, T.at(S + 0.015, 0.0), math.pi + 0.42, 66, gill, gk)
    if legs > 0.03:
        _baby_leg(c, *T.at(S * 0.955, 0.62), legs, math.pi * 0.60, 4, pal, gill * 1.3)
    ek = ease(prog(age, 0.40, 0.72))
    if ek > 0.02 and face:
        u = S + (1 - S) * 0.60
        c.save()
        c.translate(*T.at(u, -0.22))
        c.rotate(T.ang(u))
        _eye(c, 2, 0, 9.2 * ek, blink, look, ring=mix(pal.base, pal.light, 0.4))
        c.restore()
        c.save()
        path(c)                                                              # mouth and nostril never reach past her snout
        c.clip()
        c.translate(*T.at(u, -0.22))
        c.rotate(T.ang(u))
        c.scale(0.80 + 0.20 * k3, 0.80 + 0.20 * k3)
        if ek > 0.5:
            smooth_path(c, [(25, 10.5), (16, 14.5), (5, 15 + 0.5 * happy), (-6, 12.5 - 2.5 * happy)])
            c.set_source_rgba(*pal.line[:3], 0.9)
            c.set_line_width(2.6)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke()
        ellipse(c, 24, 1, 1.5, 1.2)
        c.set_source_rgba(*pal.line[:3], 0.8 * ek)
        c.fill()
        c.restore()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()
