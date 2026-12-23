"""CHILI — an acacia ant (Crematogaster mimosae, female worker) from a whistling-thorn tree in Kenya. Reddish-brown
head and thorax, a glossy near-black HEART-SHAPED gaster she can flip up over her back. Fierce for her size,
house-proud, a loyal guard: "Touch my tree and you'll hear about it."

Must-haves (Crematogaster workers, from specimen photos and keys):
  1. Three body parts plus a TWO-segment waist: a flat low petiole, then a round postpetiole that joins the TOP of the
     gaster (not its front end): that joint is what lets her raise the gaster over her back ("cocktail ant").
  2. The gaster is heart-shaped, with the notch where the waist joins and the point at the sting; glossy, near-black.
  3. Head and thorax reddish brown; a pair of spines on the back of the thorax pointing back and up.
  4. Elbowed antennae: a long first segment, then a bead chain ending in a thicker club.
  5. Small toothed jaws; she bites and smears venom from a tiny spatula at the gaster tip (no long sting).
  6. Six legs from the thorax only, three a side, moving in two alternating tripods.
  7. Young are legless grubs; pupae are bare (no cocoon), cream, with folded legs; eggs are tiny pale ovals.
  8. About 3-4 mm long (`LENGTH_MM`), smaller than a grain of rice.

draw(c, st, x, y, s, ...) — side view facing right, (x, y) = the ground under her middle. At s = 1 she is
      LENGTH_MM * UNITS_PER_MM = 280 units long (the shared ant scale: Nugget uses the same UNITS_PER_MM).
pose: ang (rotation; she can walk up a trunk), walk (distance walked in LOCAL units, feet stay planted) or None,
      t (idle: antennae, breathing), alarm (0 .. 1 gaster raised over her back, jaws open, body up on her legs),
      bite (0 .. 1 head dips and the jaws clamp; with alarm = 1 she is gripping skin), jaw (override 0 shut .. 1 open),
      head_dip, blink (0 open .. 1 shut), happy, look, carry (None | "egg" | "larva" | "pupa" | callable(c) in head
      coords at the jaw tip), shadow, alpha, mirror (face left; set it per shot, never animate it)
mandible_world(x, y, s, ...)  world point between the jaw tips (for a bite on skin), same pose args as draw.
draw_small(...)               a low-detail ant for crowds (< ~70 px long), same pose ideas.
draw_swarm(c, st, pts, density, s, t)     many unnamed sisters running along a path of world points (e.g. out of a
      thorn and up an elephant's trunk); density = ants per 100 px of path.
draw_swarm_area(c, st, poly, density, s, t)  sisters milling inside a polygon; density = ants per 100 x 100 px.
draw_egg / draw_larva(grown, wiggle) / draw_pupa(dark) / draw_brood(...)   her young, on the same scale.

The ant rig (`Spec`, `draw_ant`) is shared with characters/nugget.py.
"""
import math

import cairo

from engine.core import TAU, Palette, clamp, ease, ellipse, hexc, lerp, mix, rng, shade

NAME = "Chili"
SPECIES = "acacia ant"
UNITS_PER_MM = 80.0          # the shared ant scale: at s = 1, 1 mm = 80 units
LENGTH_MM = 3.5

RED = Palette("#a4432b", "#e39a72", "#5a1c0e", "#2a0c06")
RED_FAR = Palette("#b8775c", "#dca58a", "#7a3e28")
BLACK = Palette("#2a1a1e", "#8a7484", "#080405", "#000000")
LEGC = Palette("#8a3a22", "#c47452", "#3e150a")
JAW = hexc("#6a2412")
INK = hexc("#2a1a10")

EGG = Palette("#fbf4e2", "#ffffff", "#d9cba8", "#9c8a66")
GRUB = Palette("#f6ecd6", "#fffaf0", "#d6c3a0", "#8f7a58")


# ---------------------------------------------------------------- geometry helpers
def _smooth(pts, closed=False, n=6):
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


def _fill(c, path, col, a=1.0):
    path(c)
    c.set_source_rgba(col[0], col[1], col[2], a * (col[3] if len(col) > 3 else 1))
    c.fill()


def _part(c, st, pts, pal, seed, cx=None, cy=None, r=None):
    """Opaque underpaint, then the styled shape (the watercolour wash alone is see-through)."""
    path = _poly(pts)
    if cx is None:
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        r = max(max(xs) - min(xs), max(ys) - min(ys)) / 2
    _fill(c, path, pal.base)
    st.part(c, path, pal, cx, cy, r, seed=seed)


def _ell_pts(cx, cy, rx, ry, rot=0.0, n=40, sq=2.0):
    """Superellipse outline (sq = 2 ellipse, bigger = squarer)."""
    out = []
    ca, sa = math.cos(rot), math.sin(rot)
    for i in range(n):
        a = i / n * TAU
        co, si = math.cos(a), math.sin(a)
        px = rx * math.copysign(abs(co) ** (2 / sq), co)
        py = ry * math.copysign(abs(si) ** (2 / sq), si)
        out.append((cx + px * ca - py * sa, cy + px * sa + py * ca))
    return out


def heart_pts(L, W, n=56, dip=0.6, plump=0.0):
    """A heart lying along +x: the notch at (0, 0), the point at (L, 0), the lobes at y = -W and +W.
    dip < 1 makes the notch shallower (an ant's gaster, not a valentine); plump rounds the straight sides out."""
    out = []
    for i in range(n):
        t = i / n * TAU
        hx = 16 * math.sin(t) ** 3
        hy = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        u = (hy + 5) / 22                       # 0 notch .. 1 point; the lobes reach about -0.32
        if u < 0:
            u *= dip
        v = hx / 16 * W * (1 + plump * math.sin(math.pi * clamp(u)) ** 0.8)
        out.append((u * L, v))
    return out


def round_heart_pts(L, W, n=96, notch=7.0, tip=0.40):
    """A soft heart lying along +x: two round lobes at the front (y = -W and +W), a shallow notch at (0, 0) where the
    waist joins, and a ROUND tip at (L, 0), not a spade's point (owner, e036). Built as the smooth hull of three circles."""
    r1, r2 = 0.64 * W, tip * W
    circles = [(r1 - notch, -(W - r1), r1), (r1 - notch, W - r1, r1), (L - r2, 0.0, r2)]
    pts = [(cx + r * math.cos(a), cy + r * math.sin(a)) for cx, cy, r in circles for a in (i / 90 * TAU for i in range(90))]
    pts.sort()                                    # monotone-chain convex hull
    def half(seq):
        h = []
        for p in seq:
            while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(p)
        return h
    hull = half(pts)[:-1] + half(pts[::-1])[:-1]
    # even spacing round the hull, then the notch: the middle of the front edge dips in to the joint
    seg = [math.hypot(hull[(i + 1) % len(hull)][0] - x, hull[(i + 1) % len(hull)][1] - y) for i, (x, y) in enumerate(hull)]
    tot, out, i, acc = sum(seg), [], 0, 0.0
    for k in range(n):
        d = k / n * tot
        while acc + seg[i] < d:
            acc += seg[i]
            i += 1
        f = (d - acc) / seg[i] if seg[i] else 0.0
        (ax, ay), (bx, by) = hull[i], hull[(i + 1) % len(hull)]
        x, y = ax + (bx - ax) * f, ay + (by - ay) * f
        if x < r1:
            x += notch * math.exp(-(y / (0.32 * W)) ** 2) * (1 - x / r1) ** 0.5 * 1.15
        out.append((x, y))
    return out


def _xf(pts, ox, oy, a, sx=1.0):
    ca, sa = math.cos(a), math.sin(a)
    return [(ox + px * sx * ca - py * sa, oy + px * sx * sa + py * ca) for px, py in pts]


# ---------------------------------------------------------------- the shared ant rig
class Spec:
    """Geometry and colours of one kind of ant, in local units (side view facing right, feet on y = 0)."""

    def __init__(self, **kw):
        self.__dict__.update(kw)


CHILI = Spec(
    name="chili", length=LENGTH_MM * UNITS_PER_MM,
    head=(92, -92, 31, 29, 0.12), head_sq=2.6, head_k=1.12, notch=0.0,
    neck=(62, -80), eye=(103, -98, 8.6, 5.0), brow=True,
    smile=(113, -83, 8), blush=(101, -80, 5.5),
    jaw=(119, -75, 32, "small"),
    antenna=((110, -110), 44, -1.22, 56, 2),          # socket, scape length, scape angle, funiculus length, club segments
    meso=[(60, -66), (60, -86), (48, -101), (26, -103), (9, -93), (-3, -95), (-12, -89), (-16, -76), (-9, -63), (14, -57), (42, -57)],
    spines=[((-6, -93), (-26, -117), 6.5)],
    petiole=(-25, -72, 12, 7.5, -0.28), postpet=(-41, -80, 9.5, 8.5, -0.25),
    joint=(-44, -83), gaster=("heart", 82, 42, math.pi - 0.08, 1.75), gaster_round=True,
    legs=[((46, -62), 126, 24, 12, 22), ((24, -60), 48, 38, -10, 20), ((4, -62), -98, 34, -6, 26)],   # hip, foot x, knee rise, knee shift, tarsus
    ride=-12, kx=(0.5, 0.3, 0.4), leg_w=8.0, ant_w=4.6, hind_behind=True,
    pal_head=RED, pal_body=RED, pal_far=RED_FAR, pal_gaster=BLACK, pal_leg=LEGC, jaw_col=JAW,
    cyc=92, segs=True,
)


def _foot(leg, walk, phase_off, cyc):
    """Planted-foot cycle: returns (dx, lift) of the foot relative to its rest place."""
    if walk is None:
        return 0.0, 0.0
    A = cyc * 0.5
    p = (walk / cyc + phase_off) % 1.0
    if p < 0.5:                                   # stance: the foot stays put while the body moves on
        return A / 2 - p / 0.5 * A, 0.0
    q = (p - 0.5) / 0.5
    return -A / 2 + ease(q) * A, cyc * 0.15 * math.sin(math.pi * q)


def _body_matrix(sp, lift, pitch):
    m = cairo.Matrix()
    m = m.multiply(cairo.Matrix(x0=0, y0=-lift))
    piv = (0, -60)
    r = cairo.Matrix(x0=piv[0], y0=piv[1])
    r = cairo.Matrix(x0=-piv[0], y0=-piv[1]).multiply(cairo.Matrix.init_rotate(pitch)).multiply(r)
    return r.multiply(m)


def _head_matrix(sp, dip):
    nx, ny = sp.neck
    return cairo.Matrix(x0=-nx, y0=-ny).multiply(cairo.Matrix.init_rotate(dip)).multiply(cairo.Matrix(x0=nx, y0=ny))


def _pose(sp, walk, alarm, bite, head_dip, t):
    bob = 0.0 if walk is None else 1.6 * abs(math.sin(TAU * walk / sp.cyc))
    lift = sp.ride + 11 * alarm * (1 - bite) - 4 * bite + bob + 0.8 * math.sin(t * 2.1)
    pitch = -0.05 * alarm * (1 - bite) + 0.2 * bite
    dip = head_dip + 0.6 * bite - 0.08 * alarm * (1 - bite)
    return lift, pitch, dip


def _gaster_pts(sp, alarm, breathe):
    kind, L, Wd, a0, up = sp.gaster
    jx, jy = sp.joint
    # the waist lifts a little, the gaster swings round its joint on the waist
    a = a0 + up * ease(alarm)
    if kind == "heart":
        Lb, Wb = L * (1 + 0.012 * breathe), Wd * (1 + 0.02 * breathe)
        if getattr(sp, "gaster_round", False):   # a soft round heart, not a pointed spade (owner, e036)
            pts = round_heart_pts(Lb, Wb)
        else:
            pts = heart_pts(Lb, Wb, dip=0.45, plump=0.5)
    else:                                         # a plain oval, joined at its front end
        pts = [(L / 2 + L / 2 * math.cos(u), Wd * math.sin(u)) for u in (i / 48 * TAU for i in range(48))]
    return _xf(pts, jx, jy - 6 * alarm, a), a


def _knee(hip, foot, kup, koff, kx=0.4, rest=None):
    """Knee of a leg seen from the side: the femur rises UP and OUT from the hip, so the knee sits about level with
    the top of the thorax (kup above the hip), part way (kx) towards the foot; it lifts a little more when the foot
    comes in close. Moves smoothly with the foot, so the joint never flips."""
    hx, hy = hip
    fx, fy = foot
    d = math.hypot(fx - hx, fy - hy)
    rest = rest if rest is not None else d
    up = kup + 0.25 * max(0.0, rest - d)
    return hx + (fx - hx) * kx + koff, hy - up


def _capsule(a, b, ra, rb, n=8):
    ax, ay = a
    bx, by = b
    ang = math.atan2(by - ay, bx - ax)
    pts = []
    for i in range(n + 1):                      # round cap at b
        u = ang - math.pi / 2 + math.pi * i / n
        pts.append((bx + rb * math.cos(u), by + rb * math.sin(u)))
    for i in range(n + 1):                      # round cap at a
        u = ang + math.pi / 2 + math.pi * i / n
        pts.append((ax + ra * math.cos(u), ay + ra * math.sin(u)))
    return pts


def _seg(c, st, a, b, wa, wb, pal, seed):
    pts = _capsule(a, b, wa / 2, wb / 2)
    _part(c, st, pts, pal, seed, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, max(wa, wb) * 1.2)


def leg_points(sp, bm, walk, far, alarm):
    """Hip, coxa end, knee, foot, toe of every leg on one side, in the ant's local frame."""
    out = []
    for i, (hip, fx, kup, koff, tars) in enumerate(sp.legs):
        group_a = (i != 1) if not far else (i == 1)
        dx, lift = _foot(i, walk, 0.0 if group_a else 0.5, sp.cyc)
        hx, hy = bm.transform_point(*hip)
        if far:                                   # the far legs sit a little higher and further back
            hx, hy = hx + 5, hy - 7
        spread = (8 if i == 0 else (-8 if i == 2 else 0)) * alarm
        foot = (fx + dx + spread + (8 if far else 0), -lift - (7 if far else 0))
        cdir = 1 if i == 0 else (-1 if i == 2 else 0.3)
        cox = (hx + cdir * kup * 0.1, hy + kup * 0.16)                     # the short coxa, down from the thorax
        rest = math.hypot(fx + spread - cox[0], cox[1])
        knee = _knee(cox, foot, kup * 1.22 + alarm * kup * 0.15, koff, sp.kx[i], rest)
        tdir = 1 if i == 0 else (-1 if i == 2 else math.tanh((foot[0] - hx) / 18))
        toe = (foot[0] + tdir * tars, foot[1] + 0.5 - 0.3 * lift)
        out.append(((hx, hy), cox, knee, foot, toe))
    return out


def _soft_seg(c, a, b, wa, wb, pal):
    """A far leg segment: flat colour, a faint outline (it sits behind the body)."""
    _poly(_capsule(a, b, wa / 2, wb / 2))(c)
    c.set_source_rgba(*pal.base[:3], 1)
    c.fill_preserve()
    c.set_source_rgba(*pal.dark[:3], 0.55)
    c.set_line_width(1.3)
    c.stroke()


def _claw(c, toe, tdir, w, col):
    x, y = toe
    c.move_to(x - tdir * w * 0.4, y - w * 0.2)
    c.curve_to(x + tdir * w * 0.4, y - w * 0.4, x + tdir * w * 0.9, y, x + tdir * w * 0.6, y + w * 0.5)
    c.set_source_rgba(*col[:3], 0.9)
    c.set_line_width(max(1.0, w * 0.28))
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.stroke()


def _legs(c, st, sp, bm, walk, far, alarm, k=1.0, only=None):
    pal = sp.pal_far if far else sp.pal_leg
    w = sp.leg_w * (0.9 if far else 1.0) * k
    for i, (hip, cox, knee, foot, toe) in enumerate(leg_points(sp, bm, walk, far, alarm)):
        if only is not None and i not in only:
            continue
        tdir = 1 if toe[0] >= foot[0] else -1
        if st.realistic:
            st.limb(c, [hip, cox, knee], w, pal)
            st.limb(c, [knee, foot], w * 0.7, pal)
            st.limb(c, [foot, toe], w * 0.45, pal)
            continue
        if far:
            _soft_seg(c, foot, toe, w * 0.42, w * 0.3, pal)
            _soft_seg(c, knee, foot, w * 0.75, w * 0.48, pal)
            _soft_seg(c, cox, knee, w * 0.85, w * 0.95, pal)
            _soft_seg(c, hip, cox, w * 0.95, w * 0.9, pal)
            _claw(c, toe, tdir, w * 0.6, pal.dark)
            continue
        _seg(c, st, foot, toe, w * 0.42, w * 0.3, pal, 410 + i)
        _claw(c, toe, tdir, w * 0.6, INK)
        _seg(c, st, knee, foot, w * 0.75, w * 0.48, pal, 420 + i)
        _seg(c, st, cox, knee, w * 0.85, w * 0.95, pal, 430 + i)       # the femur thickens a little to the knee
        _seg(c, st, hip, cox, w * 0.95, w * 0.9, pal, 440 + i)


def _antenna(c, st, sp, t, far, alarm, real, k=1.0):
    (sx, sy), scape, sa, fun, club = sp.antenna
    wig = math.sin(t * 3.1 + (1.7 if far else 0)) * 0.10
    sa = sa - 0.12 * alarm + wig * 0.4 + (0.10 if far else 0.0)
    ex, ey = sx + scape * math.cos(sa), sy + scape * math.sin(sa)
    fa = sa + 1.35 + wig - 0.25 * alarm + (0.06 if far else 0)       # the elbow: the funiculus points forward
    col = (sp.pal_far if far else sp.pal_leg)
    n = 9
    pts = [(ex, ey)]
    for i in range(1, n + 1):
        u = i / n
        bend = fa + 0.35 * u * u
        pts.append((pts[-1][0] + fun / n * math.cos(bend), pts[-1][1] + fun / n * math.sin(bend)))
    w = sp.ant_w * (1.0 if not far else 0.87) * k
    st.limb(c, [(sx, sy), (ex, ey)], w, col)
    st.limb(c, pts[: n - club + 1], w * 0.72, col)
    for i in range(n - club, n):                         # the club: fatter beads at the tip
        a, b = pts[i], pts[i + 1]
        cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        r = w * (0.62 + 0.12 * (i - (n - club)))
        ellipse(c, cx, cy, r * 1.25, r, math.atan2(b[1] - a[1], b[0] - a[0]))
        c.set_source_rgba(*col.base[:3], 1)
        c.fill_preserve()
        c.set_source_rgba(*INK[:3], 0.75)
        c.set_line_width(1.2)
        c.stroke()
    return pts[-1]


_JAW_A = {"small": 0.02, "big": 0.18}
_JAW_K = {"small": (0.42, 5.2, 0.9, 1.6), "big": (0.45, 6.8, 2.2, 2.8)}   # curl, base half-width, tip half-width, tooth


def _jaw_curve(sp, rot, far, n=14):
    """Centre line of one mandible: from its base under the front of the head it curves forward and down to a
    point, like one blade of a pair of pincers. The far one starts a little higher and further forward."""
    bx, by, L, kind = sp.jaw
    curl = _JAW_K[kind][0]
    a = _JAW_A[kind] + rot
    ox, oy = (bx + 3, by - 5) if far else (bx, by)
    ca, sa = math.cos(a), math.sin(a)
    out = []
    for i in range(n + 1):
        u = i / n
        px, py = L * (u - 0.12 * u ** 3), L * curl * u * u
        out.append((ox + px * ca - py * sa, oy + px * sa + py * ca))
    return out


def _jaw_pts(sp, rot, far):
    """Outline of one mandible: a curved blade, smooth outer (upper) edge, teeth along the inner (lower) edge."""
    bx, by, L, kind = sp.jaw
    curl, w0, w1, tooth = _JAW_K[kind]
    ctr = _jaw_curve(sp, rot, far)
    n = len(ctr) - 1
    top, bot = [], []
    for i, (x, y) in enumerate(ctr):
        u = i / n
        x0, y0 = ctr[max(0, i - 1)]
        x1, y1 = ctr[min(n, i + 1)]
        d = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = (y1 - y0) / d, -(x1 - x0) / d          # points to the outer (upper) side
        w = lerp(w0, w1, u ** 0.8)
        top.append((x + nx * w, y + ny * w))
        t = tooth if (0.3 < u < 0.92 and i % 2 == 0) else 0.0    # teeth on the inner edge
        bot.append((x - nx * (w + t), y - ny * (w + t)))
    tip = ctr[-1]
    x0, y0 = ctr[-2]
    d = math.hypot(tip[0] - x0, tip[1] - y0) or 1
    tip = (tip[0] + (tip[0] - x0) / d * w1 * 1.2, tip[1] + (tip[1] - y0) / d * w1 * 1.2)
    return top + [tip] + bot[::-1]


def _draw_jaw(c, st, sp, rot, far):
    pts = _jaw_pts(sp, rot, far)
    col = mix(sp.jaw_col, (1, 1, 1, 1), 0.22) if far else sp.jaw_col
    _fill(c, _poly(pts), col)
    c.save()                                       # darker toothed tip
    _poly(pts)(c)
    c.clip()
    tx_, ty_ = _jaw_curve(sp, rot, far)[-1]
    c.arc(tx_, ty_, sp.jaw[2] * 0.38, 0, TAU)
    c.set_source_rgba(0.1, 0.04, 0.02, 0.55 if far else 0.75)
    c.fill()
    c.restore()
    st.line(c, pts + [pts[0]], 1.2 if far else 1.7, INK, 0.6 if far else 0.9)


def _jaw_rots(jaw):
    """(near, far) mandible turns: closed, the far blade shows just past the near one; open, they part like pincers."""
    return 0.62 * jaw, -0.12 - 0.5 * jaw


def _carry(c, st, sp, what, jaw_tip):
    if what is None:
        return
    x, y = jaw_tip
    if callable(what):
        what(c)
    elif what == "egg":
        draw_egg(c, st, x + 6, y + 8, 1.0, ang=0.4)
    elif what == "larva":
        draw_larva(c, st, x - 4, y - 6, 0.5, ang=-0.5, grown=0.6)
    elif what == "pupa":
        draw_pupa(c, st, x + 20, y + 30, 0.42, ang=0.6)


def jaw_tip_local(sp, jaw=0.0):
    """Head-local point between the two mandible tips (where a bite grips, or a carried egg sits)."""
    rn, rf = _jaw_rots(jaw)
    a = _jaw_curve(sp, rn, False)[-2]
    b = _jaw_curve(sp, rf, True)[-2]
    return (a[0] + b[0]) / 2, (a[1] + b[1]) / 2


def auto_jaw(alarm=0.0, bite=0.0, carry=None, t=0.0):
    """How far the jaws open when draw() is not told: open in alarm, shut in a bite, a little apart when carrying."""
    return clamp(0.25 * (carry is not None) + 0.9 * alarm * (1 - bite) + 0.15 * math.sin(t * 2.5) ** 2 * alarm)


def draw_ant(c, st, sp, x, y, s, ang=0.0, walk=None, t=0.0, alarm=0.0, bite=0.0, jaw=None, head_dip=0.0,
             blink=0.0, happy=0.0, look=(0.0, 0.0), carry=None, shadow=True, alpha=1.0, mirror=False):
    if alpha <= 0:
        return
    real = st.realistic
    if jaw is None:
        jaw = auto_jaw(alarm, bite, carry, t)
    lift, pitch, dip = _pose(sp, walk, alarm, bite, head_dip, t)
    bm = _body_matrix(sp, lift, pitch)
    hm = _head_matrix(sp, dip).multiply(bm)
    breathe = math.sin(t * 2.0)

    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(-s if mirror else s, s)
    c.push_group()
    if shadow:
        st.shadow(c, -10, 3, sp.length * 0.6, sp.length * 0.045, 0.2)
    _legs(c, st, sp, bm, walk, True, alarm)
    hind_behind = getattr(sp, "hind_behind", False)
    if hind_behind:                                # the near hind leg tucks behind the waist and gaster: in front, it
        _legs(c, st, sp, bm, walk, False, alarm, only={2})        # cut the gaster off from the waist (owner, e036)

    # ---- far antenna and far jaw (behind the head)
    c.save()
    c.transform(hm)
    _antenna(c, st, sp, t, True, alarm, real)
    _draw_jaw(c, st, sp, _jaw_rots(jaw)[1], True)
    c.restore()

    # ---- body: gaster, waist, spines, thorax
    c.save()
    c.transform(bm)
    gp, ga = _gaster_pts(sp, alarm, breathe)
    gx = sum(p[0] for p in gp) / len(gp)
    gy = sum(p[1] for p in gp) / len(gp)
    _part(c, st, gp, sp.pal_gaster, 201, gx, gy, sp.gaster[1] * 0.55)
    if sp.segs:                                    # plate edges across the gaster, lighter on the shiny black
        c.save()
        _poly(gp)(c)
        c.clip()
        kind, L, Wd, a0, up = sp.gaster
        for u in ((0.36, 0.58, 0.78) if kind == "heart" else (0.42, 0.66)):
            arc = [(u * L + 0.10 * L * (1 - (v / Wd) ** 2), v) for v in (Wd * (j / 10 - 1) * 1.1 for j in range(21))]
            arc = _xf(arc, sp.joint[0], sp.joint[1] - 6 * alarm, ga)
            c.move_to(*arc[0])
            for p in arc[1:]:
                c.line_to(*p)
            c.set_source_rgba(*(sp.pal_gaster.light[:3]), 0.35 if kind == "heart" else 0.22)
            c.set_line_width(2.0)
            c.stroke()
        c.restore()
    # glossy shine along the upper lobe
    sx_, sy_ = _xf([(sp.gaster[1] * 0.28, -sp.gaster[2] * 0.52)], sp.joint[0], sp.joint[1] - 6 * alarm, ga)[0]
    st.shine(c, sx_, sy_, sp.gaster[1] * 0.2, sp.gaster[2] * 0.14, ga, 0.42)
    st.shine(c, sx_ + 6 * math.cos(ga), sy_ + 6 * math.sin(ga), sp.gaster[1] * 0.06, sp.gaster[2] * 0.05, ga, 0.7)
    px, py, prx, pry, prot = sp.petiole
    _part(c, st, _ell_pts(px, py - 2 * alarm, prx, pry, prot - 0.2 * alarm), sp.pal_body, 202, px, py, prx)
    qx, qy, qrx, qry, qrot = sp.postpet
    _part(c, st, _ell_pts(qx, qy - 6 * alarm, qrx, qry, qrot - 0.3 * alarm), sp.pal_body, 203, qx, qy, qrx)
    for (bx, by), (tx, ty), w in sp.spines:
        dx, dy = tx - bx, ty - by
        d = math.hypot(dx, dy)
        nx, ny = -dy / d * w / 2, dx / d * w / 2
        sp_pts = [(bx + nx, by + ny), (tx + nx * 0.25, ty + ny * 0.25), (tx, ty), (tx - nx * 0.25, ty - ny * 0.25), (bx - nx, by - ny)]
        _part(c, st, sp_pts, sp.pal_body, 204, (bx + tx) / 2, (by + ty) / 2, d / 2)
    mp = _smooth(sp.meso, closed=True)
    _part(c, st, mp, sp.pal_body, 205)
    mx = sum(p[0] for p in sp.meso) / len(sp.meso)
    mtop = min(p[1] for p in sp.meso)
    st.shine(c, mx + 10, mtop + 7, sp.length * 0.065, sp.length * 0.018, -0.05, 0.22)
    c.restore()

    _legs(c, st, sp, bm, walk, False, alarm, only={0, 1} if hind_behind else None)

    # ---- head
    c.save()
    c.transform(hm)
    hx, hy, hrx, hry, hrot = sp.head
    k = 1.0 if real else sp.head_k
    hp = _ell_pts(hx + (0 if real else 3), hy - (0 if real else 3), hrx * k, hry * k, hrot, n=64, sq=sp.head_sq)
    if sp.notch > 0:                               # the dent at the back of a big-headed major's head
        cx, cy = hx + (0 if real else 3), hy - (0 if real else 3)
        na = -2.15
        out = []
        for (px_, py_) in hp:
            a = math.atan2(py_ - cy, px_ - cx)
            dd = (a - na + math.pi) % TAU - math.pi
            g = math.exp(-(dd / 0.22) ** 2)
            out.append((px_ - (px_ - cx) * sp.notch * g, py_ - (py_ - cy) * sp.notch * g))
        hp = out
    _part(c, st, hp, sp.pal_head, 206, hx, hy, hrx * k)
    if sp.notch > 0:                               # the line down the middle of the head, from the dent forward
        cx, cy = hx + (0 if real else 3), hy - (0 if real else 3)
        ax, ay = cx + hrx * k * (1 - sp.notch * 0.9) * math.cos(-2.15), cy + hry * k * (1 - sp.notch * 0.9) * math.sin(-2.15)
        groove = [(ax, ay), (cx - hrx * 0.05, cy - hry * k * 0.82), (cx + hrx * 0.45, cy - hry * k * 0.62)]
        st.line(c, _smooth(groove, n=6), 2.2, shade(sp.pal_head.dark, -0.2), 0.55)
    st.shine(c, hx - 6, hy - hry * 0.62, hrx * 0.42, hry * 0.15, -0.15, 0.28)
    ex, ey, er, err = sp.eye
    st.eye(c, ex, ey, er if not real else err * 1.8, 1 - 0.92 * clamp(blink), look)
    if st.faces:
        if sp.brow:
            bw = er * 1.2
            tilt = 0.25 + 0.25 * alarm
            c.move_to(ex - bw * 0.7, ey - er * 1.55 - bw * 0.25 * tilt)
            c.line_to(ex + bw * 0.7, ey - er * 1.55 + bw * 0.45 * tilt)
            c.set_source_rgba(*shade(sp.pal_head.dark, -0.3)[:3], 0.85)
            c.set_line_width(2.6)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke()
        bx_, by_, br = sp.blush
        st.blush(c, bx_, by_, br, 0.5)
        if jaw < 0.35:
            mx_, my_, mw = sp.smile
            st.smile(c, mx_, my_, mw, hexc("#f6d2bf"), 1 + happy)
    _carry(c, st, sp, carry, jaw_tip_local(sp, jaw))     # held between the far jaw and the near one
    _draw_jaw(c, st, sp, _jaw_rots(jaw)[0], False)
    _antenna(c, st, sp, t, False, alarm, real)
    c.restore()

    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def ant_point(sp, x, y, s, p, ang=0.0, walk=None, t=0.0, alarm=0.0, bite=0.0, head_dip=0.0, head=True, mirror=False):
    """World position of local point p (in head coords if head else body coords) for this pose."""
    lift, pitch, dip = _pose(sp, walk, alarm, bite, head_dip, t)
    m = _body_matrix(sp, lift, pitch)
    if head:
        m = _head_matrix(sp, dip).multiply(m)
    lx, ly = m.transform_point(*p)
    lx *= -s if mirror else s
    ly *= s
    ca, sa = math.cos(ang), math.sin(ang)
    return x + lx * ca - ly * sa, y + lx * sa + ly * ca


# ---------------------------------------------------------------- Chili
def draw(c, st, x, y, s=1.0, **kw):
    draw_ant(c, st, CHILI, x, y, s, **kw)


def mandible_world(x, y, s, **kw):
    """World point between the jaw tips; takes the same pose keywords as draw()."""
    jaw = kw.pop("jaw", None)
    carry = kw.pop("carry", None)
    for k in ("blink", "happy", "look", "shadow", "alpha"):
        kw.pop(k, None)
    if jaw is None:
        jaw = auto_jaw(kw.get("alarm", 0.0), kw.get("bite", 0.0), carry, kw.get("t", 0.0))
    return ant_point(CHILI, x, y, s, jaw_tip_local(CHILI, jaw), **kw)


# ---------------------------------------------------------------- crowds
def draw_small(c, st, x, y, s, ang=0.0, phase=0.0, alarm=0.0, mirror=False, sp=None, alpha=1.0):
    """A low-detail ant for crowds: plain fills and thin ink, legs ticking. Reads at 25-70 px long."""
    sp = sp or CHILI
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(-s if mirror else s, s)
    lw = 1.1 / max(s, 0.02)
    ink = (0.16, 0.09, 0.06, 0.85 * alpha)
    lift = 8 * alarm
    for i, (hip, fx, length, koff, tars) in enumerate(sp.legs):      # legs: two tripods
        for side in (0, 1):
            g = (i != 1) ^ side
            q = phase + (0.5 if g else 0.0)
            sw = math.sin(TAU * q) * sp.cyc * 0.22
            up = max(0.0, math.cos(TAU * q)) * 10
            hx, hy = hip[0], hip[1] - lift
            fx_, fy_ = fx + sw + (8 if side else 0), -up - (3 if side else 0)
            kx, ky = _knee((hx, hy), (fx_, fy_), length * 1.3, koff, sp.kx[i], math.hypot(fx - hx, hy))
            c.move_to(hx, hy)
            c.line_to(kx, ky)
            c.line_to(fx_, fy_)
            c.set_source_rgba(*(shade(sp.pal_leg.base, -0.35 if side else -0.1)[:3]), alpha)
            c.set_line_width(lw * (3.2 if not side else 2.6))
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke()
    c.translate(0, -lift)
    gp, ga = _gaster_pts(sp, alarm, 0.0)
    for pts, pal in ((gp, sp.pal_gaster), (_ell_pts(*sp.postpet[:4]), sp.pal_body), (_ell_pts(*sp.petiole[:4]), sp.pal_body),
                     (_smooth(sp.meso, True, 3), sp.pal_body), (_ell_pts(sp.head[0] + 3, sp.head[1] - 3, sp.head[2] * sp.head_k,
                                                                         sp.head[3] * sp.head_k, sp.head[4], 24, sp.head_sq), sp.pal_head)):
        _poly(pts)(c)
        c.set_source_rgba(*pal.base[:3], alpha)
        c.fill_preserve()
        c.set_source_rgba(*ink[:3], ink[3])
        c.set_line_width(lw * 1.6)
        c.stroke()
    for (bx, by), (tx, ty), w in sp.spines:
        c.move_to(bx, by)
        c.line_to(tx, ty)
        c.set_source_rgba(*sp.pal_body.dark[:3], alpha)
        c.set_line_width(lw * 2.2)
        c.stroke()
    sx_, sy_ = _xf([(sp.gaster[1] * 0.3, -sp.gaster[2] * 0.5)], sp.joint[0], sp.joint[1] - 6 * alarm, ga)[0]
    ellipse(c, sx_, sy_, sp.gaster[1] * 0.16, sp.gaster[2] * 0.12, ga)
    c.set_source_rgba(1, 1, 1, 0.45 * alpha)
    c.fill()
    ex, ey, er, _ = sp.eye
    c.arc(ex, ey, er * 0.75, 0, TAU)
    c.set_source_rgba(0.05, 0.03, 0.02, alpha)
    c.fill()
    (ax, ay), scape, sa, fun, club = sp.antenna
    exx, eyy = ax + scape * math.cos(sa), ay + scape * math.sin(sa)
    c.move_to(ax, ay)
    c.line_to(exx, eyy)
    c.line_to(exx + fun * math.cos(sa + 1.4), eyy + fun * math.sin(sa + 1.4))
    c.set_source_rgba(*sp.pal_leg.dark[:3], alpha)
    c.set_line_width(lw * 2.4)
    c.stroke()
    c.restore()


def _along(pts, d):
    """Point and heading at arc length d along a polyline."""
    for a, b in zip(pts, pts[1:]):
        seg = math.hypot(b[0] - a[0], b[1] - a[1])
        if d <= seg or b is pts[-1]:
            u = clamp(d / seg) if seg else 0
            return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u), math.atan2(b[1] - a[1], b[0] - a[0])
        d -= seg
    a, b = pts[-2], pts[-1]
    return b, math.atan2(b[1] - a[1], b[0] - a[0])


def draw_swarm(c, st, pts, density, s=0.16, t=0.0, seed=1, width=14.0, speed=60.0, alarm=0.6, sp=None, fade=0.0,
               detail=False):
    """Many unnamed sisters running along the path `pts` (world points, from where they pour out to where they go).
    density = ants per 100 px of path; s = their size (s = 0.16 -> about 45 px long); speed in px per second;
    width = how far they stray either side of the path. fade > 0 fades them in over the first `fade` px of path.
    detail=True draws each one with the full rig (slower; for ants bigger than ~70 px)."""
    sp = sp or CHILI
    pts = [tuple(p) for p in pts]
    L = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))
    if L <= 0:
        return
    n = max(1, int(density * L / 100))
    r = rng(seed)
    mirror = pts[-1][0] < pts[0][0]           # one facing for the whole column: an ant never flips mid-path
    items = []
    for i in range(n):
        base = (i + r.uniform(-0.35, 0.35)) / n * L
        sp_k = r.uniform(0.8, 1.2)
        d = (base + t * speed * sp_k) % L
        (px, py), a = _along(pts, d)
        off = r.uniform(-width, width)
        px, py = px - math.sin(a) * off, py + math.cos(a) * off
        jit = r.uniform(-0.25, 0.25) + 0.12 * math.sin(t * 3 + i)
        heading = a + jit
        if mirror:
            heading = a - math.pi + jit
        ss = s * r.uniform(0.88, 1.1)
        al = clamp(d / fade) if fade > 0 else 1.0
        al *= clamp((L - d) / 30)
        items.append((py, px, heading, ss, t * speed * sp_k / (sp.cyc * ss) + r.random(), al))
    for py, px, heading, ss, ph, al in sorted(items):
        if detail:
            draw_ant(c, st, sp, px, py, ss, ang=heading, walk=ph * sp.cyc, t=ph, alarm=alarm, shadow=False,
                     alpha=al, mirror=mirror)
        else:
            draw_small(c, st, px, py, ss, ang=heading, phase=ph, alarm=alarm, mirror=mirror, sp=sp, alpha=al)


def _inside(poly, x, y):
    n = len(poly)
    ins = False
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi + 1e-9) + xi:
            ins = not ins
        j = i
    return ins


def draw_swarm_area(c, st, poly, density, s=0.16, t=0.0, seed=2, alarm=0.6, sp=None, wander=18.0):
    """Sisters milling over an area (world polygon); density = ants per 100 x 100 px. Each wanders on a small loop."""
    sp = sp or CHILI
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    area = 0.0
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        area += ax * by - bx * ay
    n = max(1, int(density * abs(area) / 2 / 10000))
    r = rng(seed)
    items = []
    tries = 0
    while len(items) < n and tries < n * 30:
        tries += 1
        px, py = r.uniform(x0, x1), r.uniform(y0, y1)
        if not _inside(poly, px, py):
            continue
        ph0, w = r.uniform(0, TAU), r.uniform(0.5, 1.0) * r.choice((-1, 1))
        a = ph0 + w * t
        qx, qy = px + wander * math.cos(a), py + wander * 0.7 * math.sin(a)
        heading = a + math.pi / 2 * (1 if w > 0 else -1)
        mirror = math.cos(heading) < 0
        if mirror:
            heading -= math.pi
        items.append((qy, qx, heading, s * r.uniform(0.85, 1.1), t * 1.6 + r.random(), mirror))
    for qy, qx, heading, ss, ph, mirror in sorted(items):
        draw_small(c, st, qx, qy, ss, ang=heading, phase=ph, alarm=alarm, mirror=mirror, sp=sp)


# ---------------------------------------------------------------- her young (same scale as her: 80 units = 1 mm)
def draw_egg(c, st, x, y, s=1.0, ang=0.0):
    """An egg, about 0.5 mm: a tiny glossy pale oval."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    _part(c, st, _ell_pts(0, 0, 21, 14), EGG, 301, 0, 0, 21)
    st.shine(c, -6, -5, 7, 3.5, -0.3, 0.6)
    c.restore()


def larva_pts(grown=1.0, wiggle=0.0, n=22):
    """Centre line of a curled grub (a plump C), tail end first, head end last; and its half-widths."""
    L = lerp(60, 165, grown)
    curl = 2.1 + 0.2 * math.sin(wiggle)
    R = L / curl
    wmax = L * 0.25
    pts, ws = [], []
    for i in range(n):
        u = i / (n - 1)
        a = -math.pi / 2 - curl / 2 + curl * u
        pts.append((R * math.cos(a) * 1.05, R * math.sin(a) + R * 0.9))
        w = wmax * (0.62 + 0.38 * math.sin(math.pi * min(1.0, (u + 0.08) / 0.7)))
        if u > 0.58:                                    # the narrow, bent neck end
            w *= lerp(1.0, 0.45, ease((u - 0.58) / 0.42))
        ws.append(w)
    return pts, ws


def draw_larva(c, st, x, y, s=1.0, ang=0.0, grown=1.0, wiggle=0.0):
    """A legless grub: plump, cream-white, curled into a C, the small head tucked at one end; no eyes, no legs."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    ctr, ws = larva_pts(grown, wiggle)
    n = len(ctr)
    circles = [(lambda cc, p=p, w=w: ellipse(cc, p[0], p[1], w, w)) for p, w in zip(ctr, ws)]
    for p, w in zip(ctr, ws):                           # opaque underpaint
        c.arc(p[0], p[1], w, 0, TAU)
        c.set_source_rgba(*GRUB.base[:3], 1)
        c.fill()
    xs = [p[0] for p in ctr]
    ys = [p[1] for p in ctr]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    st.silhouette(c, circles, GRUB, cx, cy, max(ws) * 1.6, seed=302)
    for i in range(2, n - 5, 3):                        # creases on her back (the outer side of the C)
        a0, a1 = ctr[i - 1], ctr[i + 1]
        dx, dy = a1[0] - a0[0], a1[1] - a0[1]
        d = math.hypot(dx, dy) or 1
        nx, ny = dy / d, -dx / d
        px, py = ctr[i]
        w = ws[i]
        c.move_to(px + nx * w * 0.98, py + ny * w * 0.98)
        c.curve_to(px + nx * w * 0.7 - dx / d * 3, py + ny * w * 0.7 - dy / d * 3,
                   px + nx * w * 0.45, py + ny * w * 0.45, px + nx * w * 0.3, py + ny * w * 0.3)
        c.set_source_rgba(*GRUB.dark[:3], 0.45)
        c.set_line_width(1.8)
        c.stroke()
    hx, hy = ctr[-1]                                    # the little head at the inner end
    hx2, hy2 = ctr[-3]
    ha = math.atan2(hy - hy2, hx - hx2)
    hr = ws[-1] * 1.05
    _part(c, st, _ell_pts(hx + hr * 0.5 * math.cos(ha), hy + hr * 0.5 * math.sin(ha), hr, hr * 0.85, ha),
          Palette("#efe0c2", "#fff6e6", "#c9b48d"), 303, hx, hy, hr)
    c.arc(hx + hr * 1.2 * math.cos(ha), hy + hr * 1.2 * math.sin(ha), max(1.6, hr * 0.18), 0, TAU)   # the mouth
    c.set_source_rgba(0.55, 0.35, 0.2, 0.8)
    c.fill()
    st.shine(c, ctr[n // 3][0], ctr[n // 3][1] - ws[n // 3] * 0.4, ws[n // 3] * 0.45, ws[n // 3] * 0.2, 0.3, 0.4)
    c.restore()


def draw_pupa(c, st, x, y, s=1.0, ang=0.0, dark=0.0, sp=None):
    """A bare pupa (no cocoon in this ant family): a pale, still copy of the grown ant, curled a little, head bowed,
    legs and antennae folded tight under her. dark 0 cream .. 1 eyes and body darkening just before she comes out."""
    sp = sp or CHILI
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    body = Palette(mix(hexc("#f3e7cf"), sp.pal_body.base, 0.45 * dark), "#fffaf0",
                   mix(hexc("#cdb58e"), sp.pal_body.dark, 0.4 * dark))
    gast = Palette(mix(hexc("#efe2c8"), sp.pal_gaster.base, 0.5 * dark), "#fffaf0",
                   mix(hexc("#c9b18a"), sp.pal_gaster.dark, 0.4 * dark))
    limb = Palette(mix(hexc("#e8d8b8"), sp.pal_leg.base, 0.4 * dark), "#fffaf0", mix(hexc("#b89c70"), sp.pal_leg.dark, 0.4 * dark))
    kind, L, Wd, a0, up = sp.gaster
    gp = _xf(round_heart_pts(L * 0.95, Wd * 0.95) if kind == "heart" else
             [(L / 2 + L / 2 * math.cos(u), Wd * math.sin(u)) for u in (i / 40 * TAU for i in range(40))],
             sp.joint[0], sp.joint[1] + 4, a0 - 0.55)              # gaster curled down and under
    _part(c, st, gp, gast, 311)
    _part(c, st, _ell_pts(*sp.postpet), body, 312, sp.postpet[0], sp.postpet[1], sp.postpet[2])
    _part(c, st, _ell_pts(*sp.petiole), body, 313, sp.petiole[0], sp.petiole[1], sp.petiole[2])
    for (bx, by), (tx, ty), w in sp.spines:
        st.line(c, [(bx, by), (bx + (tx - bx) * 0.6, by + (ty - by) * 0.6)], w * 0.8, body.dark, 0.6)
    _part(c, st, _smooth(sp.meso, True), body, 314)
    hx, hy, hrx, hry, hrot = sp.head
    c.save()
    c.translate(*sp.neck)
    c.rotate(0.95)                                     # head bowed onto her chest
    c.translate(-sp.neck[0], -sp.neck[1])
    _part(c, st, _ell_pts(hx, hy, hrx, hry, hrot, 48, sp.head_sq), body, 315, hx, hy, hrx)
    ex, ey, er, err = sp.eye
    ellipse(c, ex, ey, err * 1.3, err * 1.6, 0.2)
    c.set_source_rgba(*mix(hexc("#e2cfb0"), hexc("#1a0f0a"), dark)[:3], 0.9)
    c.fill()
    c.restore()
    for i, (hip, fx, length, koff, tars) in enumerate(sp.legs):      # legs folded flat under her, knees forward
        hx_, hy_ = hip
        kx, ky = hx_ - 12 + 3 * i, hy_ + 16 + 2 * i
        fx_, fy_ = hx_ + 26 - 9 * i, hy_ + 22 + 3 * i
        _seg(c, st, (hx_, hy_), (kx, ky), 12, 11, limb, 320 + i)
        _seg(c, st, (kx, ky), (fx_, fy_), 11, 8, limb, 330 + i)
    c.restore()


def draw_brood(c, st, x, y, s=1.0, eggs=6, larvae=3, pupae=2, seed=4, t=0.0, spread=1.0):
    """A heap of young the way ants keep them: eggs in a clump, grubs of several sizes, pupae to one side."""
    r = rng(seed)
    for k in range(pupae):
        draw_pupa(c, st, x + (110 + 120 * k) * s * spread, y - 10 * s, s * 0.5, ang=r.uniform(-0.3, 0.3),
                  dark=0.3 * k)
    for k in range(larvae):
        g = [1.0, 0.6, 0.35, 0.8, 0.5][k % 5]
        draw_larva(c, st, x + (-80 + 70 * k) * s * spread, y - 30 * s * g, s * 0.45,
                   ang=r.uniform(-0.6, 0.6), grown=g, wiggle=t * 1.3 + k)
    for k in range(eggs):
        a = k * 2.4
        rr = 14 * math.sqrt(k)
        draw_egg(c, st, x - 150 * s * spread + rr * math.cos(a) * s, y - 14 * s + rr * math.sin(a) * 0.6 * s, s * 0.8,
                 ang=r.uniform(0, 3))
