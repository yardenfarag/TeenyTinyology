"""COCONUT — the wedge-capped capuchin monkey (Cebus olivaceus, male). Quick hands, a dark wedge-shaped cap that points
down between his eyes, a pale furry frame around a bare pinkish face, cream shoulders, brown back and dark hands, feet and
tail. Clever, nosy, very good at finding things.

Must-haves (checked against photos of the species and of other Cebus):
  1. Slim and long-limbed: trunk about 2.5 heads long, arm (with hand) and leg (with foot) each longer than the trunk.
  2. The tail is at least as long as head and body together, thickly furred, darkest at the end, the tip usually curled;
     it hangs, props him up or goes around a branch. It is never a cat's thin whip.
  3. Black-brown wedge on the crown, its point running down as a thin line between the eyes. No tufts or horns of hair.
  4. Cream fur frames a bare pink-grey face; eyes close together and forward-facing, brown; nose flat and wide apart with the
     nostrils opening to the sides; a wide, thin, straight mouth. Small round ears low on the sides of the head.
  5. Fur goes from dark chestnut on the back to cream on the chest, shoulders and upper arms, then darkens down every limb.
  6. Hands and feet are dark and bare, with five long digits. The big toe stands apart and grips like a thumb.
  7. Sits on his rump with a rounded back, knees up in front of the belly, feet holding the branch. Never upright like a
     person, never cross-legged.
  8. Walks on all fours on flat palms and soles, elbows pointing back, knees forward and never straight; the feet go hind,
     opposite front, other hind, opposite front (the order most monkeys use on branches).

draw(c, st, x, y, s, pose, ...) — side view facing right; (x, y) is the point on the branch under him (branch top at y).
      Flip the context to face left. `pose` is a dict from sit(), walk(), blend(); see POSE KEYS below.
      yaw 0 looks straight at us .. 1.4 profile to the right (negative: left); pitch + looks down; roll tilts the head.
      eyes 0 shut .. 1 open; look; mouth 0 shut .. 1 open; bite(c) draws what he holds in his mouth (head-local, between the lips);
      carry(c) draws what he holds (local), just behind his near hand; drool 0..1; breathe -1..1; pal = another monkey's coat;
      wet = {"back" | "low" | "chest" | "tail": 0..1}: fur soaked with the millipede's liquid (dark pointed locks with a shine);
      part "all" | "tail" | "body" (draw the tail behind the branch and the body in front of it).
rub_chest / rub_shoulder / rub_low / rub_tail(k) put the palm ON the fur; go from one to the next with swing(), not blend(), or the arm folds up.
head_world / to_world / hand_world — world points. walk(phase) keeps every standing foot still if he moves STRIDE per cycle.

POSE KEYS: spine (5 points rump..neck), w (5 half-widths), head, hip_n/hip_f, sh_n/sh_f, foot_n/foot_f (ankles), hand_n/hand_f
(wrists), bend_n/bend_f (elbow side, 1 = natural), ha_n/ha_f (hand angle), curl_n/curl_f (finger curl), fa_n/fa_f (foot angle),
tail (6 points), far_front (0/1: the far arm goes in front of the belly).
"""
import math

import cairo

from engine.core import TAU, Palette, clamp, ease, ellipse, hexc, lerp, mix, rng, shade, smooth_path

NAME = "Coconut"
SPECIES = "wedge-capped capuchin monkey"

COAT = dict(back=hexc("#5d3a26"), flank=hexc("#916846"), cream=hexc("#e6d2ab"), belly=hexc("#b89670"), thigh=hexc("#83593a"),
            dark=hexc("#3b281e"), cap=hexc("#2a1b14"), face=hexc("#f2e5c9"), tail=hexc("#65432d"), tip=hexc("#33221a"),
            skin=hexc("#dcae9a"))
# group mates: the same animal, other shades (the field team told them apart by coat and face)
MATE_A = dict(COAT, back=hexc("#6e4a30"), flank=hexc("#a88058"), cream=hexc("#eddfc0"), belly=hexc("#c6a883"), thigh=hexc("#97704b"),
              tail=hexc("#7a5538"), skin=hexc("#d9a593"))
MATE_B = dict(COAT, back=hexc("#4a3325"), flank=hexc("#7b5b42"), cream=hexc("#d8c5a3"), belly=hexc("#a08564"), thigh=hexc("#6e4e38"),
              tail=hexc("#54392a"), skin=hexc("#cf9f8f"), face=hexc("#e6d8bd"))
MATE_C = dict(COAT, back=hexc("#7a4b2d"), flank=hexc("#b07f52"), cream=hexc("#f0dfba"), belly=hexc("#cfae84"), thigh=hexc("#a27249"),
              tail=hexc("#85563a"), skin=hexc("#e2b6a2"))
PAW = Palette("#4a3830", "#7d665a", "#33251f", "#1c120d")
INK = hexc("#22150d")
UPPER, FORE = 124, 122          # arm
THIGH, SHIN = 146, 142          # leg
STRIDE = 300                    # how far one full step cycle carries him
DUTY = 0.64
HR = 61                         # head radius


# ================================================================ geometry
def _spline(pts, n=26):
    out, m = [], len(pts)
    for k in range(n):
        u = k / (n - 1) * (m - 1)
        i = min(int(u), m - 2)
        t = u - i
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, m - 1)]
        out.append(tuple(0.5 * (2 * p1[j] + (p2[j] - p0[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    return out


def _interp(vals, u):
    k = clamp(u) * (len(vals) - 1)
    i = min(int(k), len(vals) - 2)
    return lerp(vals[i], vals[i + 1], ease(k - i) * 0.5 + (k - i) * 0.5)


class Tube:
    """A bendy body part: a centre line and a half-width along it. v = +1 is the back (or the front of a hanging limb)."""

    def __init__(self, pts, widths, n=28):
        self.c = _spline(pts, n)
        self.n = n
        self.w = [_interp(widths, i / (n - 1)) for i in range(n)]
        self.t = []
        for i in range(n):
            a, b = self.c[max(i - 1, 0)], self.c[min(i + 1, n - 1)]
            d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
            self.t.append(((b[0] - a[0]) / d, (b[1] - a[1]) / d))

    def at(self, u, v=0.0):
        k = clamp(u) * (self.n - 1)
        i = min(int(k), self.n - 2)
        f = k - i
        tx, ty = lerp(self.t[i][0], self.t[i + 1][0], f), lerp(self.t[i][1], self.t[i + 1][1], f)
        w = lerp(self.w[i], self.w[i + 1], f) * v
        return lerp(self.c[i][0], self.c[i + 1][0], f) + ty * w, lerp(self.c[i][1], self.c[i + 1][1], f) - tx * w, tx, ty

    def edge(self, v, a=0.0, b=1.0, m=40):
        return [self.at(lerp(a, b, i / (m - 1)), v)[:2] for i in range(m)]

    def path(self, c):
        """The closed outline, with round ends."""
        l, r = self.edge(1.0), self.edge(-1.0)
        c.move_to(*l[0])
        for p in l[1:]:
            c.line_to(*p)
        for (p, w, t, sgn) in ((self.c[-1], self.w[-1], self.t[-1], 1), (self.c[0], self.w[0], self.t[0], -1)):
            a0 = math.atan2(-t[0] * sgn, t[1] * sgn)
            for k in range(1, 8):
                a = a0 + math.pi * k / 8
                c.line_to(p[0] + math.cos(a) * w, p[1] + math.sin(a) * w)
            if sgn == 1:
                for q in reversed(r):
                    c.line_to(*q)
        c.close_path()


def _furry(c, tube, col, seed, n, ln, grav=0.10, ink=(0.0, 1.0), ink_a=0.55, sway=0.0, caps=True, end_hair=0, end_hair1=0, way=1, rim=1.0, tone=1.0):
    """Paint a tube: smooth colour along and across it with soft shading, a thin ink edge on the stretch `ink`, then short, fine
    hair lying along the limb. The outline stays smooth; only a few small tufts break it. col(u, v) -> colour;
    way = 1: the hair points from u = 0 to u = 1, -1: the other way (a back: from the neck to the rump)."""
    m = tube.n
    if caps:
        for i, u in ((0, 0.0), (m - 1, 1.0)):
            c.arc(tube.c[i][0], tube.c[i][1], tube.w[i], 0, TAU)
            c.set_source_rgba(*col(u, 0.0))
            c.fill()
    for i in range(m - 1):
        a, b = i / (m - 1), min(1.0, (i + 1.35) / (m - 1))
        p1, p2 = tube.at(a, 1.0), tube.at(a, -1.0)
        q1, q2 = tube.at(b, 1.0), tube.at(b, -1.0)
        g = cairo.LinearGradient(p1[0], p1[1], p2[0], p2[1])
        for v in (1.0, 0.5, 0.0, -0.5, -1.0):
            k = col(a, v)
            k = shade(k, -0.16 * max(0.0, -v) + 0.06 * max(0.0, v) - 0.08 * (abs(v) > 0.9))
            g.add_color_stop_rgba((1 - v) / 2, *k)
        c.move_to(p1[0], p1[1])
        c.line_to(q1[0], q1[1])
        c.line_to(q2[0], q2[1])
        c.line_to(p2[0], p2[1])
        c.close_path()
        c.set_source(g)
        c.fill()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    for end, count in ((0, end_hair), (1, end_hair1)):       # the round ends (a rump, the root of a neck) get hair too
        if not count:
            continue
        j = -end
        r, w = rng(seed + 77 + end), tube.w[j]
        (x0, y0), (tx, ty) = tube.c[j], tube.t[j]
        if end:
            tx, ty = -tx, -ty
        a0 = math.atan2(-ty, -tx)
        sg = way if end == 0 else -way                       # +1: the hair comes in from the end, -1: it runs out over it
        for i in range(count):
            a, d = a0 + r.uniform(-1.75, 1.75), w * math.sqrt(r.uniform(0.0, 0.94))
            v = math.sin(a - a0) * d / w
            k = shade(col(float(end), -v if end else v), (r.uniform(-0.13, 0.11) - 0.06 * clamp(-v if not end else 0)) * tone)
            px, py = x0 + math.cos(a) * d, y0 + math.sin(a) * d
            L = ln * r.uniform(0.45, 0.9)
            dx, dy = tx * sg + math.cos(a) * 0.12, ty * sg + math.sin(a) * 0.12 + grav
            if sg < 0:
                L *= clamp(1.25 - d / w, 0.3, 1.0)
            c.move_to(px, py)
            c.line_to(px + dx * L, py + dy * L)
            c.set_source_rgba(k[0], k[1], k[2], 0.6)
            c.set_line_width(r.uniform(1.0, 2.2))
            c.stroke()
    def folded(q):
        """Inside a sharp bend the edge of the tube runs through the tube itself: nothing is drawn there."""
        return any(math.hypot(q[0] - a[0], q[1] - a[1]) < w * 0.90 for a, w in zip(tube.c, tube.w))
    if ink_a > 0:
        for v in (1.0, -1.0):
            e = tube.edge(v, ink[0], ink[1], 34)
            for i, (p, q) in enumerate(zip(e, e[1:])):
                if folded(p):
                    continue
                f = min(1.0, i / 8 if ink[0] > 0 else 1.0)
                c.move_to(*p)
                c.line_to(*q)
                c.set_source_rgba(*INK[:3], ink_a * f)
                c.set_line_width(2.0)
                c.stroke()
    r = rng(seed)
    for i in range(int(n * 2.1)):                            # the coat: fine hairs lying flat
        u, v = r.random(), r.uniform(-0.93, 0.93)
        px, py, tx, ty = tube.at(u, v)
        L = ln * r.uniform(0.45, 0.85)
        sp = 0.10 * v + r.uniform(-0.10, 0.10) + sway * 0.03 * math.sin(u * 5 + sway)
        dx, dy = tx * way + ty * sp, ty * way - tx * sp + grav
        d = math.hypot(dx, dy) or 1
        dx, dy = dx / d * L, dy / d * L
        k = shade(col(u, v), r.uniform(-0.13, 0.12) * tone)
        c.move_to(px, py)
        c.curve_to(px + dx * 0.35, py + dy * 0.35, px + dx * 0.7, py + dy * 0.7 + grav * 2, px + dx, py + dy + grav * 3)
        c.set_source_rgba(k[0], k[1], k[2], 0.55)
        c.set_line_width(r.uniform(0.9, 2.1))
        c.stroke()
    if rim > 0:                                              # the edge: very short hair almost flat against the outline, and here and there a tuft
        span = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(tube.c, tube.c[1:]))
        for v in (1.0, -1.0):
            tuft, left = False, 0
            for i in range(int(span / 2.6)):
                u = (i + r.random()) / int(span / 2.6)
                if left <= 0:
                    tuft = r.random() < 0.20
                    left = r.randrange(3, 6) if tuft else r.randrange(8, 20)
                left -= 1
                px, py, tx, ty = tube.at(u, v * 0.97)
                if folded((px, py)):
                    continue
                L = ln * (r.uniform(0.48, 0.72) if tuft else r.uniform(0.30, 0.48)) * rim
                out = 0.42 if tuft else 0.16
                dx, dy = tx * way + ty * v * out, ty * way - tx * v * out + grav * 0.4
                k = shade(col(u, v), -0.10 * (v < 0) + r.uniform(-0.12, 0.08) * tone)
                c.move_to(px, py)
                c.line_to(px + dx * L, py + dy * L)
                c.set_source_rgba(k[0], k[1], k[2], 0.95)
                c.set_line_width(r.uniform(1.6, 2.8))
                c.stroke()


def _ik(a, b, l1, l2, side=1.0):
    """Middle joint of a two-part limb. side scales how far it stands out (it passes through 0 as the arm turns in depth)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy) or 1e-6
    dd = min(d, (l1 + l2) * 0.995)
    b = (a[0] + dx / d * dd, a[1] + dy / d * dd)
    q = (l1 * l1 - l2 * l2 + dd * dd) / (2 * dd)
    h = math.sqrt(max(0.0, l1 * l1 - q * q))
    ux, uy = dx / d, dy / d
    return (a[0] + ux * q - uy * h * side, a[1] + uy * q + ux * h * side), b


# ================================================================ poses
def sit(**kw):
    """On his rump, back rounded, knees up, feet holding the branch, near hand on the knee."""
    p = dict(spine=[(-24, -56), (-54, -130), (-48, -212), (-6, -290), (48, -342)], w=[58, 75, 74, 62, 42], head=(92, -404),
             hip_n=(-12, -74), hip_f=(18, -78), sh_n=(18, -286), sh_f=(54, -288),
             foot_n=(112, -26), foot_f=(158, -28), hand_n=(128, -176), hand_f=(176, -182), bend_n=1.0, bend_f=1.0,
             ha_n=0.5, ha_f=0.6, curl_n=0.45, curl_f=0.45, fa_n=0.0, fa_f=0.0,
             tail=[(-58, -44), (-118, -8), (-150, 92), (-128, 214), (-150, 318), (-206, 372)], far_front=0.0)
    p.update(kw)
    return p


def to_mouth(**kw):
    """Near hand at his lips, elbow down."""
    return sit(**dict(dict(hand_n=(124, -318), ha_n=-1.45, curl_n=0.9, head=(94, -402)), **kw))


def _palm_on(tube, u, v, turn, lift=0.0):
    """Wrist and hand angle that put the palm on the fur at (u, v), fingers towards the rump (turn = extra turn of the hand)."""
    x, y, tx, ty = tube.at(u, v)
    a = math.atan2(-ty, -tx)
    a = (a - TAU if a > 0 else a) + turn                     # -2 pi .. 0: the way round the hand really turns (chest, over the shoulder, back)
    return (x - math.cos(a) * 30 + ty * lift, y - math.sin(a) * 30 - tx * lift), a


def rub_shoulder(k=0.0, **kw):
    """Near hand over the shoulder, the palm flat on the edge of the back, stroking down it (k -1 top .. 1 lower)."""
    sp = [(-24, -56), (-58, -130), (-54, -212), (-4, -288), (58, -334)]
    h, a = _palm_on(Tube(sp, sit()["w"], 34), 0.70 - 0.10 * k, 0.96, 0.10, 5)
    return sit(**dict(dict(hand_n=h, ha_n=a, curl_n=0.45, bend_n=0.42, head=(116, -388), spine=sp), **kw))


def rub_low(k=0.0, **kw):
    """Elbow back, the palm flat on the edge of the lower back, up and down (k -1 up .. 1 down)."""
    p = sit()
    h, a = _palm_on(Tube(p["spine"], p["w"], 34), 0.36 - 0.10 * k, 0.94, -0.25, 5)
    return sit(**dict(dict(hand_n=h, ha_n=a, curl_n=0.45, bend_n=0.62, head=(100, -400), sh_n=(6, -282)), **kw))


def rub_chest(k=0.0, **kw):
    """Elbow back, the near palm flat on the pale fur of the chest, up and down (k -1 down .. 1 up)."""
    return sit(**dict(dict(hand_n=(8 + 9 * k, -222 - 26 * k), ha_n=-0.98 + 0.08 * k, curl_n=0.45, bend_n=0.72, head=(98, -398)), **kw))


def rub_tail(k=0.0, **kw):
    """The tail comes round beside him and his near hand runs along it (k -1 near the root .. 1 towards the tip)."""
    tail = [(-58, -44), (-130, -18), (-204, -46), (-222, -128), (-176, -204), (-206, -266)]
    x, y, tx, ty = Tube(tail, [27, 25, 24, 23, 20, 11], 44).at(0.60 + 0.08 * k, -0.35)
    a = 2.55 - TAU
    return sit(**dict(dict(hand_n=(x - math.cos(a) * 34, y - math.sin(a) * 34), ha_n=a, curl_n=0.70, bend_n=0.50, sh_n=(2, -280), head=(88, -402), tail=tail), **kw))


def swing(a, b, k, way=0):
    """Like blend(), but the near hand travels round the shoulder, so the arm keeps its length and never folds up through it.
    way 0: the short way; -1: in front of the chest and past the cheek (chest <-> over the shoulder)."""
    out = blend(a, b, k)
    if k <= 0 or k >= 1:
        return out
    (ra, qa), (rb, qb) = [(math.hypot(p["hand_n"][0] - p["sh_n"][0], p["hand_n"][1] - p["sh_n"][1]),
                           math.atan2(p["hand_n"][1] - p["sh_n"][1], p["hand_n"][0] - p["sh_n"][0])) for p in (a, b)]
    d = (qb - qa + math.pi) % TAU - math.pi
    up = b["ha_n"] < a["ha_n"]                               # the hand turns up and over on the way to the back, and down again on the way home
    if way and up and d > 0:
        d -= TAU
    if way and not up and d < 0:
        d += TAU
    r, q = lerp(ra, rb, k) + (26 if way else 0) * math.sin(math.pi * k), qa + d * k
    out["hand_n"] = (out["sh_n"][0] + math.cos(q) * r, out["sh_n"][1] + math.sin(q) * r)
    if way:
        out["bend_n"] = lerp(out["bend_n"], 0.95, math.sin(math.pi * k))
    return out


def reach(**kw):
    """Leaning forward over his feet, near hand down on the branch in front of him."""
    return sit(**dict(dict(spine=[(-24, -56), (-52, -126), (-34, -204), (34, -262), (104, -290)], head=(168, -326), sh_n=(86, -240), sh_f=(120, -246),
                           hand_n=(214, -36), ha_n=0.85, curl_n=0.6, hand_f=(206, -150)), **kw))


def sleep(**kw):
    """Asleep the way capuchins rest on a branch: hunched, chin on the chest, hands between the knees."""
    return sit(**dict(dict(spine=[(-24, -54), (-58, -122), (-56, -198), (-14, -268), (42, -306)], head=(86, -344), sh_n=(14, -264), sh_f=(48, -266),
                           hand_n=(122, -146), ha_n=1.0, hand_f=(160, -150), ha_f=1.1,
                           tail=[(-58, -44), (-104, 6), (-40, 62), (60, 66), (150, 44), (206, 70)]), **kw))


def _cycle(u, reach, lift):
    """One foot: (x relative to the joint, height, pitch). u 0 = it lands; stands still on the branch until DUTY."""
    u %= 1.0
    if u < DUTY:
        return lerp(reach, -reach, u / DUTY), 0.0, 0.55 * ease(clamp((u / DUTY - 0.72) / 0.28))
    k = (u - DUTY) / (1 - DUTY)
    return lerp(-reach, reach, ease(k)), -lift * math.sin(math.pi * k) ** 0.8, lerp(0.75, -0.18, ease(k)) * math.sin(math.pi * min(1, k + 0.25))


def walk(phase, gait=1.0, **kw):
    """Walking along the branch. phase in cycles (1 = one full stride = STRIDE). gait 0 = standing."""
    reach = STRIDE * DUTY / 2
    pos = {}
    for key, off, jx, lift in (("foot_n", 0.0, -132, 34), ("hand_f", 0.27, 112, 36), ("foot_f", 0.5, -132, 34), ("hand_n", 0.77, 112, 36)):
        dx, dy, a = _cycle(phase - off, reach, lift)
        stand = {"foot_n": -34, "foot_f": 34, "hand_n": -26, "hand_f": 34}[key]
        a *= gait * (0.9 if "foot" in key else 1.1)
        px, py = (64, 24) if "foot" in key else (34, 22)     # the ball of the foot / the knuckles stay put while the heel lifts
        qx, qy = px * math.cos(a) - py * math.sin(a), px * math.sin(a) + py * math.cos(a)
        pos[key] = (jx + lerp(stand, dx, gait) + px - qx, dy * gait + py - qy, a)
    w = TAU * phase
    b1, b2 = 5 * gait * math.sin(2 * w), 5 * gait * math.sin(2 * w + 1.3)
    sw = 4 * gait * math.sin(w)
    p = dict(spine=[(-166, -232 + b1), (-92, -246 + b1 + sw), (6, -238 + b2), (104, -238 + b2 - sw), (176, -278 + b2)], w=[50, 58, 60, 56, 38],
             head=(226, -318 + 0.6 * b2 + 2 * math.sin(2 * w + 0.6) * gait),
             hip_n=(-134, -238 + b1 + sw), hip_f=(-122, -232 + b1 - sw), sh_n=(108, -226 + b2 - sw), sh_f=(122, -228 + b2 + sw),
             foot_n=(pos["foot_n"][0] - 6, -28 + pos["foot_n"][1]), foot_f=(pos["foot_f"][0] - 2, -30 + pos["foot_f"][1]),
             hand_n=(pos["hand_n"][0], -24 + pos["hand_n"][1]), hand_f=(pos["hand_f"][0] + 4, -26 + pos["hand_f"][1]),
             bend_n=1.0, bend_f=1.0, ha_n=0.24 + pos["hand_n"][2], ha_f=0.24 + pos["hand_f"][2],
             curl_n=clamp(0.30 - 0.2 * pos["hand_n"][2]), curl_f=clamp(0.30 - 0.2 * pos["hand_f"][2]), fa_n=pos["foot_n"][2], fa_f=pos["foot_f"][2],
             tail=[(-196, -244 + b1), (-268, -262 + b1), (-352, -206 + 8 * math.sin(w)), (-404, -110 + 12 * math.sin(w - 0.6)),
                   (-396, -20 + 12 * math.sin(w - 1.1)), (-328, 4 + 10 * math.sin(w - 1.5))], far_front=0.0)
    p.update(kw)
    return p


def blend(a, b, k):
    """Between two poses (k already eased by the caller)."""
    out = {}
    for key in a:
        u, v = a[key], b[key]
        if isinstance(u, (int, float)):
            out[key] = lerp(u, v, k)
        elif isinstance(u, tuple):
            out[key] = (lerp(u[0], v[0], k), lerp(u[1], v[1], k))
        elif isinstance(u[0], tuple):
            out[key] = [(lerp(p[0], q[0], k), lerp(p[1], q[1], k)) for p, q in zip(u, v)]
        else:
            out[key] = [lerp(p, q, k) for p, q in zip(u, v)]
    return out


def to_world(x, y, s, p, flip=False):
    return x + (-1 if flip else 1) * p[0] * s, y + p[1] * s


def head_world(x, y, s, pose, p=(0.0, 0.0), flip=False):
    return to_world(x, y, s, (pose["head"][0] + p[0], pose["head"][1] + p[1]), flip)


def hand_tip(pose, near=True, d=34):
    """The middle of the closed hand (local): where a held thing goes."""
    k = "n" if near else "f"
    a = pose["ha_" + k]
    h = pose["hand_" + k]
    return h[0] + math.cos(a) * d, h[1] + math.sin(a) * d


def hand_world(x, y, s, pose, near=True, flip=False, d=34):
    return to_world(x, y, s, hand_tip(pose, near, d), flip)


# ================================================================ hands and feet
def _digit(c, pts, w0, w1, col, line=True):
    n = len(pts) - 1
    for grow, k in ((2.6, PAW.line), (0.0, col)):
        if grow and not line:
            continue
        for i in range(n):
            c.move_to(*pts[i])
            c.line_to(*pts[i + 1])
            c.set_source_rgba(*k)
            c.set_line_width(lerp(w0, w1, i / max(1, n - 1)) + grow)
            c.stroke()


def _finger(x, y, a, lens, curl, turn):
    pts = [(x, y)]
    for i, L in enumerate(lens):
        x, y = x + math.cos(a) * L, y + math.sin(a) * L
        pts.append((x, y))
        a += turn * curl * (0.75 + 0.25 * i)
    return _spline(pts, 8)


def _hand(c, x, y, ang, curl, far=False, turn=1):
    """Back of the hand: a short palm, four long fingers, a thumb that stands apart. curl 0 flat .. 1 closed round something."""
    col = shade(PAW.base, -0.18) if far else PAW.base
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    _digit(c, _finger(8, 7 * turn, 0.75 * turn, (13, 12), curl * 0.7, -turn * 0.5), 9.5, 7.5, shade(col, -0.12))         # thumb
    for i in (3, 2, 1, 0):
        yy = (-9.5 + 6.2 * i) * turn
        fan = (-0.20 + 0.14 * i) * (1 - 0.6 * curl) * turn
        _digit(c, _finger(26, yy, fan, ((17, 14, 10), (18, 16, 11), (18, 15, 10), (14, 12, 8))[i], curl * 1.25, turn), 8.6, 6.2, shade(col, 0.05 * i))

    def palm(cc):
        smooth_path(cc, [(-10, -11), (8, -14), (29, -13), (33, 0), (28, 12), (8, 13), (-10, 10)], closed=True)
    palm(c)
    c.set_source_rgba(*col)
    c.fill_preserve()
    c.set_source_rgba(*PAW.line[:3], 0.85)
    c.set_line_width(2.4)
    c.stroke()
    for i in range(3):                                       # tendons catch the light
        c.move_to(4, (-6 + 5 * i) * turn)
        c.line_to(25, (-8 + 6.4 * i) * turn)
        c.set_source_rgba(*PAW.light[:3], 0.5)
        c.set_line_width(2.0)
        c.stroke()
    c.restore()


def _foot(c, x, y, ang, grip, far=False):
    """(x, y) = the ankle, 26 above the branch. Long flat sole, four toes folding over the near edge, the big toe apart."""
    col = shade(PAW.base, -0.18) if far else PAW.base
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    for i in (0, 1, 2, 3):
        a = 0.10 + 0.02 * i
        _digit(c, _finger(62 - 4 * i, 12 + 3.2 * i, a, ((14, 13, 10), (15, 14, 10), (14, 13, 9), (12, 11, 8))[i], 0.35 + 0.55 * grip, 1), 9.2, 6.8, shade(col, 0.05 * i))

    def sole(cc):
        smooth_path(cc, [(-28, 8), (-26, -6), (-8, -14), (14, -10), (44, 2), (68, 6), (72, 18), (58, 27), (20, 27), (-16, 26), (-27, 19)], closed=True)
    sole(c)
    c.set_source_rgba(*col)
    c.fill_preserve()
    c.set_source_rgba(*PAW.line[:3], 0.85)
    c.set_line_width(2.4)
    c.stroke()
    c.move_to(-6, -4)
    c.curve_to(16, 0, 34, 8, 58, 12)
    c.set_source_rgba(*PAW.light[:3], 0.5)
    c.set_line_width(2.4)
    c.stroke()
    _digit(c, _finger(26, 18, 0.55 + 0.35 * grip, (16, 15), 0.5 * grip, 1), 11.5, 9.0, shade(col, 0.10))      # the gripping big toe
    c.restore()


# ================================================================ the head (a real turn, not a squashed drawing)
def _unit(p):
    d = math.sqrt(sum(q * q for q in p)) or 1
    return p[0] / d, p[1] / d, p[2] / d


def _rot(p, yaw, pitch):
    """Head space (x to his left as we face him = our right, y up, z out of the face) -> screen x, y (down), depth."""
    x = p[0] * math.cos(yaw) + p[2] * math.sin(yaw)
    z = p[2] * math.cos(yaw) - p[0] * math.sin(yaw)
    y = -p[1] * math.cos(pitch) + z * math.sin(pitch)
    zz = z * math.cos(pitch) + p[1] * math.sin(pitch)
    return x, y, zz


def _ball(r):
    z, a = r.uniform(-1, 1), r.uniform(0, TAU)
    k = math.sqrt(1 - z * z)
    return k * math.cos(a), z, k * math.sin(a)


_SKULL = None


def _skull_hairs():
    """Root points on the head with their kind, once."""
    global _SKULL
    if _SKULL is None:
        r = rng(5100)
        out = []
        while len(out) < 3300:
            p = _ball(r)
            x, y, z = p
            if z > 0.3 and (x / 0.58) ** 2 + ((y + 0.35) / 0.48) ** 2 < 1:
                continue                                     # the bare face
            wedge = (y - 0.20) * 1.0 + 0.02
            if z > 0 and y > 0.20 and abs(x) < wedge:
                kind, m = "cap", 0.0
            elif z <= 0 and y > 0.10 and abs(x) < 0.78 + 0.2 * -z:
                kind, m = "cap", clamp((0.55 - y) * 1.6)
            elif z > 0.02 or (y < -0.45 and z > -0.25):
                kind, m = "face", clamp((0.55 - z) * 1.25)
            else:
                kind, m = "back", clamp(-z)
            out.append((p, kind, m, r.random(), r.uniform(-0.25, 0.25)))
        _SKULL = out
    return _SKULL


def _skin_poly(yaw, pitch, k=1.0):
    pts = []
    for i in range(28):
        a = i / 28 * TAU
        x, y = 0.58 * k * math.cos(a), -0.35 + 0.48 * k * math.sin(a)
        if math.sin(a) > 0:                                  # two arches over the eyes, a dip where the dark line runs down
            y += 0.07 * k * abs(math.cos(a)) ** 0.5 * math.sin(a) - 0.05 * max(0, 1 - abs(x) / 0.12)
        z = math.sqrt(max(0.05, 1 - x * x - y * y))
        sx, sy, sz = _rot((x, y, z), yaw, pitch)
        if sz < 0.12:                                        # round the side of the head: stay on its edge
            d = math.hypot(sx, sy) or 1
            sx, sy = sx / d * 0.99, sy / d * 0.99
        pts.append((sx * HR, sy * HR * 0.98))
    return pts


def draw_head(c, st, x, y, s=1.0, yaw=0.7, pitch=0.0, roll=0.0, eyes=1.0, look=(0.0, 0.0), mouth=0.0, bite=None, drool=0.0, brow=0.0,
              ear=0.0, pal=None, t=0.0, smile=0.45):
    pal = pal or COAT
    c.save()
    c.translate(x, y)
    c.rotate(roll)
    c.scale(s * 0.95, s)                                     # a little taller than wide
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    P = lambda p, k=1.0: tuple(q * HR * k for q in _rot(p, yaw, pitch))

    def ear_at(m):
        ex, ey, ez = P((m * 0.99, -0.06, -0.10))
        face = -m * math.sin(yaw)                            # how much of the ear's flat side we see
        if face < -0.45:
            return
        w, h = 9 + 15 * abs(face), 23
        a = m * 0.10 * math.cos(yaw) + 0.05 * ear
        ox = ex + m * 6 * math.cos(yaw)
        skin = mix(pal["skin"], PAW.base, 0.30)
        ellipse(c, ox, ey, w, h, a)
        c.set_source_rgba(*skin)
        c.fill_preserve()
        c.set_source_rgba(*INK[:3], 0.8)
        c.set_line_width(2.4)
        c.stroke()
        ellipse(c, ox + 1.5 * m, ey + 1, w * 0.58, h * 0.62, a)
        c.set_source_rgba(*shade(skin, -0.38))
        c.fill()
    for m in (-1, 1):                                        # the ear on the far side first
        if -m * math.sin(yaw) < 0.15:
            ear_at(m)

    ellipse(c, 0, -2, HR * 0.95, HR * 0.90)
    c.set_source_rgba(*mix(pal["face"], pal["flank"], 0.25))
    c.fill()

    def hairs(front):
        for i, (p, kind, m, q, jig) in enumerate(_skull_hairs()):
            sx, sy, sz = _rot(p, yaw, pitch)
            if sz < -0.10:
                continue
            f = (0.0, -0.30, 0.95)                           # hair runs away from the face
            dot = sum(a * b for a, b in zip(p, f))
            d = _unit(tuple(a - b * dot for a, b in zip(p, f)))
            dx, dy, _ = _rot(d, yaw, pitch)
            dy += 0.30 if kind != "cap" else 0.05
            L = {"cap": 7.5, "face": 8.0, "back": 9.5}[kind] * (0.7 + 0.5 * q)
            if kind == "cap":
                col = mix(pal["cap"], pal["back"], m * 0.7)
            elif kind == "face":
                col = mix(pal["face"], pal["cream"], 0.15 + 0.6 * m)
                col = mix(col, pal["flank"], min(0.85, 0.50 * m * m + 1.5 * max(0.0, abs(p[0]) - 0.62) + (0.15 if p[1] > 0.30 and abs(p[0]) > 0.5 else 0.0)))
            else:
                col = mix(pal["flank"], pal["back"], 0.25 + 0.5 * m)
            col = shade(col, (q - 0.5) * 0.17 - 0.14 * clamp(sy * 0.9 - 0.2))
            px, py = sx * HR, sy * HR * (0.98 if sy < 0 else 0.98 - 0.12 * sy)
            if sy > 0.45:
                L *= lerp(0.8, 0.35, clamp((sy - 0.45) / 0.4))
            c.move_to(px, py)
            c.line_to(px + (dx + dy * jig) * L, py + (dy - dx * jig) * L)
            c.set_source_rgba(col[0], col[1], col[2], 0.92)
            c.set_line_width(1.1 + 1.1 * q + (0.9 if kind == "cap" else 0.2))
            c.stroke()
    # a thin ink edge under the hair, so the head stands off the body
    ellipse(c, 0, -2, HR * 1.0, HR * 0.95)
    c.set_source_rgba(*INK[:3], 0.30)
    c.set_line_width(4)
    c.stroke()
    hairs(True)

    # ---- the bare face
    poly = _skin_poly(yaw, pitch)
    skin = pal["skin"]
    smooth_path(c, poly, closed=True)
    c.set_source_rgba(*skin)
    c.fill()
    c.save()
    smooth_path(c, poly, closed=True)
    c.clip()
    ex0 = P((0.0, -0.17, 0.98))
    g = cairo.RadialGradient(ex0[0], ex0[1], 4, ex0[0], ex0[1], 40)
    g.add_color_stop_rgba(0, *shade(skin, -0.18)[:3], 0.45)   # greyer between and around the eyes
    g.add_color_stop_rgba(1, *skin[:3], 0.0)
    c.set_source(g)
    c.paint()
    c.restore()
    r = rng(5200)
    for i in range(110):                                     # short pale hair over the edge of the bare skin
        a = r.uniform(0, TAU)
        x0, y0 = 0.63 * math.cos(a), -0.35 + 0.53 * math.sin(a)
        z0 = math.sqrt(max(0.04, 1 - x0 * x0 - y0 * y0))
        sx, sy, sz = _rot((x0, y0, z0), yaw, pitch)
        if sz < 0.05 or y0 < -0.48:                          # none on the chin: from the side they look like teeth
            continue
        dx, dy, _ = _rot((math.cos(a) * 0.4, math.sin(a) * 0.4, 0), yaw, pitch)
        c.move_to((sx - dx * 0.06) * HR, (sy - dy * 0.06) * HR)
        k = 0.28 if sy < 0.45 else 0.10
        c.line_to((sx + dx * k) * HR, (sy + dy * k + 0.02) * HR)
        c.set_source_rgba(*shade(pal["face"], r.uniform(-0.10, 0.10))[:3], 0.9)
        c.set_line_width(r.uniform(1.2, 2.2))
        c.stroke()
    last = None                                              # the dark line from the point of the cap to the nose
    for i in range(9):
        yy = lerp(0.34, -0.22, i / 8)
        sx, sy, sz = P((0.0, yy, math.sqrt(1 - yy * yy)), 1.0)
        if last and sz > 0:
            c.move_to(*last)
            c.line_to(sx, sy)
            c.set_source_rgba(*pal["cap"][:3], lerp(0.95, 0.35, i / 8))
            c.set_line_width(lerp(10, 2.6, (i / 8) ** 0.6))
            c.stroke()
        last = (sx, sy)

    # ---- muzzle: lower jaw, what he holds in his mouth, upper lip and nose
    mx, my, mz = P((0.0, -0.575, 0.74))
    mw, mh = lerp(26, 22.5, abs(math.sin(yaw))), 18.5
    lip = mix(skin, hexc("#8d6f68"), 0.22)
    jd = 15 * mouth
    if mouth > 0.02:
        ellipse(c, mx, my + 7 + jd, mw * 0.76, 12 + 0.2 * jd)
        c.set_source_rgba(*shade(lip, -0.06))
        c.fill_preserve()
        c.set_source_rgba(*INK[:3], 0.7)
        c.set_line_width(2.4)
        c.stroke()
        ellipse(c, mx + 3 * math.sin(yaw), my + 7 + jd * 0.40, mw * 0.64, 4 + jd * 0.58)
        c.set_source_rgba(*hexc("#5b2a2a"))
        c.fill()
    if bite:
        c.save()
        c.translate(mx + 4 * math.sin(yaw), my + 8)
        bite(c)
        c.restore()
    ellipse(c, mx, my - (3 * mouth), mw, mh * (1 - 0.26 * min(1, mouth * 1.5)), 0)
    g = cairo.RadialGradient(mx - 5, my - 10, 2, mx, my, 28)
    g.add_color_stop_rgba(0, *shade(skin, 0.16))
    g.add_color_stop_rgba(0.75, *shade(skin, -0.04))
    g.add_color_stop_rgba(1, *shade(skin, -0.16))
    c.set_source(g)
    c.fill()
    # mouth line: wide, thin, almost straight
    pts = []
    for i in range(15):
        a = lerp(-1.02, 1.02, i / 14)
        p = (0.40 * math.sin(a), -0.672 + 0.16 * smile * abs(math.sin(a)) ** 2.2, 0.66 + 0.40 * math.cos(a))
        sx, sy, sz = P(p)
        nx = _rot((math.sin(a), 0, math.cos(a)), yaw, pitch)[2]
        if nx > -0.05:
            y_ = sy + 2
            if mouth > 0:                                    # an open mouth: the line becomes the edge of the upper lip
                q = math.sqrt(max(0.0, 1 - ((sx - mx) / mw) ** 2))
                y_ = lerp(y_, my - 3 * mouth + mh * (1 - 0.26 * min(1, mouth * 1.5)) * q - 1, ease(clamp(mouth * 6)))
            pts.append((sx, y_))
    if len(pts) > 2:
        smooth_path(c, pts)
        c.set_source_rgba(*hexc("#6a4034")[:3], 0.9)
        c.set_line_width(2.0)
        c.stroke()
    # nose: flat, nostrils far apart and opening sideways
    nx, ny, nz = P((0.0, -0.38, 1.06))
    nw = lerp(12.5, 9, abs(math.sin(yaw)))
    b0, b1 = P((0.0, -0.06, 0.96)), P((0.0, -0.30, 1.04))
    for w_, k_ in ((15, -0.10), (7, 0.05)):
        c.move_to(b0[0], b0[1])
        c.line_to(b1[0], b1[1])
        c.line_to(nx, ny)
        c.set_source_rgba(*shade(skin, k_)[:3], 0.8)
        c.set_line_width(w_)
        c.stroke()
    ellipse(c, nx, ny, nw, 6.8)
    c.set_source_rgba(*mix(skin, hexc("#7b615c"), 0.42))
    c.fill()
    for m in (-1, 1):
        qx, qy, qz = P((m * 0.155, -0.40, 1.05))
        if _rot((m * 0.8, -0.1, 0.6), yaw, pitch)[2] > -0.12:
            ellipse(c, qx, qy + 0.5, 1.9 + 1.2 * abs(math.sin(yaw)), 3.4, m * 0.75 * math.cos(yaw))
            c.set_source_rgba(*hexc("#33201c"))
            c.fill()
    ellipse(c, nx - 1.5, ny - 4.2, 4, 1.4)
    c.set_source_rgba(1, 1, 1, 0.22)
    c.fill()

    # ---- eyes
    for m in (-1, 1):
        n3 = _unit((m * 0.285, -0.14, 0.95))
        qx, qy, qz = P(n3, 0.96)
        facing = qz / HR
        if facing < 0.10:
            continue
        fx = clamp(0.28 + 0.80 * facing, 0.36, 1.0)
        R = 11.2

        def lid(cc, R=R):
            """The edge of the upper lid, always an arch, so he never frowns; shut, it hangs softly the other way."""
            ye, yc = lerp(R * 0.45, -R * 0.12, eyes), lerp(R * 0.72, -R * 0.98, eyes)
            q = (4 * yc - ye) / 3
            cc.move_to(-R * 1.04, ye)
            cc.curve_to(-R * 0.62, q, R * 0.62, q, R * 1.04, ye)
        c.save()
        c.translate(qx, qy)
        c.scale(fx, 1.0)
        g = cairo.RadialGradient(0, 1, R * 0.9, 0, 1, R * 1.7)  # the darker skin around the eye, soft
        g.add_color_stop_rgba(0, *shade(skin, -0.30)[:3], 0.65)
        g.add_color_stop_rgba(1, *shade(skin, -0.20)[:3], 0.0)
        c.arc(0, 1, R * 1.7, 0, TAU)
        c.set_source(g)
        c.fill()
        if eyes > 0.12:
            c.save()
            ellipse(c, 0, 0, R, R * 1.04)
            c.clip()
            g = cairo.RadialGradient(0, 4, 1, 0, 0, R)
            g.add_color_stop_rgba(0, *hexc("#b87434"))
            g.add_color_stop_rgba(1, *hexc("#4a2612"))
            c.set_source(g)
            c.paint()
            lx, ly = look[0] * 3.2, look[1] * 3.0
            ellipse(c, lx, ly, R * 0.60, R * 0.64)
            c.set_source_rgba(0.05, 0.03, 0.02, 1)
            c.fill()
            c.arc(lx - 3.2, ly - 4.0, 3.3, 0, TAU)
            c.set_source_rgba(1, 1, 1, 0.95)
            c.fill()
            c.arc(lx + 3.4, ly + 4.0, 1.5, 0, TAU)
            c.set_source_rgba(1, 1, 1, 0.55)
            c.fill()
            if eyes < 0.98:
                lid(c)
                c.line_to(R * 1.3, -R * 1.6)
                c.line_to(-R * 1.3, -R * 1.6)
                c.close_path()
                c.set_source_rgba(*shade(skin, -0.16))
                c.fill()
            c.restore()
        lid(c)
        c.set_source_rgba(*INK[:3], 0.85)
        c.set_line_width(1.9)
        c.stroke()
        c.restore()
        bx, by, _ = P(_unit((m * 0.33, 0.14 + 0.06 * brow, 0.92)), 1.0)      # soft pale brow hairs
        for j in range(5):
            c.move_to(bx + (j - 2) * 5 * fx, by + abs(j - 2) * 1.2)
            c.line_to(bx + (j - 2) * 6.6 * fx + m * 2, by - 8 + abs(j - 2) * 1.6)
            c.set_source_rgba(*pal["face"][:3], 0.9)
            c.set_line_width(2.8)
            c.stroke()
    for m in (-1, 1):                                        # the ear we look at, over the fur
        if -m * math.sin(yaw) >= 0.15:
            ear_at(m)
            ex, ey, _ = P((m * 0.90, -0.04, 0.10))
            r = rng(5210 + m)
            for j in range(34):                              # cheek fur lies over the front rim of the ear
                a = r.uniform(-1.25, 1.25)
                q = math.copysign(1, yaw) * r.uniform(-6, 9)
                L = r.uniform(9, 17)
                c.move_to(ex + q, ey + 24 * math.sin(a))
                c.line_to(ex + q - L * math.copysign(1, yaw) * (0.75 + 0.25 * math.cos(a)), ey + 25 * math.sin(a) + L * r.uniform(0.1, 0.6))
                c.set_source_rgba(*shade(mix(pal["face"], mix(pal["cream"], pal["flank"], 0.3), r.random()), r.uniform(-0.12, 0.06))[:3], 0.95)
                c.set_line_width(r.uniform(1.8, 3.0))
                c.stroke()
    c.restore()


# ================================================================ the body
def _arm_cols(pal, far):
    k = -0.22 if far else 0.0

    def col(u, v):
        a = mix(pal["cream"], pal["flank"], ease(clamp((u - 0.30) / 0.30)))
        a = mix(a, pal["dark"], ease(clamp((u - 0.56) / 0.36)))
        return shade(mix(a, pal["flank"], 0.62) if far else a, k * 0.8)
    return col


def _leg_cols(pal, far):
    k = -0.22 if far else 0.0

    def col(u, v):
        a = mix(pal["thigh"], pal["flank"], 0.5 * clamp(v) * (1 - u))
        a = mix(a, pal["dark"], ease(clamp((u - 0.45) / 0.45)))
        return shade(a, k)
    return col


def _limb_soft(c, root, r, fn):
    """Draw a limb whose root melts into the body."""
    c.push_group()
    fn()
    g = c.pop_group()
    m = cairo.RadialGradient(root[0], root[1], r * 0.45, root[0], root[1], r)
    m.add_color_stop_rgba(0, 0, 0, 0, 0)
    m.add_color_stop_rgba(1, 0, 0, 0, 1)
    c.set_source(g)
    c.mask(m)


def _arm(c, p, k, pal, seed, sway, carry=None, hand=True):
    far = k == "f"
    S, H = p["sh_" + k], p["hand_" + k]
    if far and p["far_front"] < 0.5:
        S = (S[0] - 13, S[1] + 5)
    E, H = _ik(S, H, UPPER, FORE, p["bend_" + k])
    a = p["ha_" + k]
    mid = lambda A, B, f: (lerp(A[0], B[0], f), lerp(A[1], B[1], f))
    tb = Tube([S, mid(S, E, 0.55), E, mid(E, H, 0.5), H], [33, 27, 22.5, 18.5, 13.5], 26)

    def fur():
        _furry(c, tb, _arm_cols(pal, far), seed, 330, 17, ink=(0.0 if far else 0.52, 1.0), sway=sway, caps=far, end_hair=80 if far else 0)
    if far:                                                  # its root never has the body behind it: always solid
        fur()
    else:
        _limb_soft(c, S, 62, fur)
        i0 = int(tb.n * 0.47)                                # the forearm again on top, whole: a folded arm lies over its own upper arm and never melts into it
        low = Tube(tb.c[i0:], tb.w[i0:], 16)
        u0, cols = i0 / (tb.n - 1), _arm_cols(pal, far)
        _furry(c, low, lambda u, v: cols(lerp(u0, 1.0, u), v), seed + 1, 190, 17, ink=(0.10, 1.0), sway=sway, caps=False, end_hair=90)
    if carry:
        carry(c)
    if hand:
        _hand(c, H[0], H[1], a, p["curl_" + k], far)
        r = rng(seed + 9)
        for i in range(16):                                  # a cuff of fur over the wrist
            q = r.uniform(-1, 1)
            px, py, tx, ty = tb.at(r.uniform(0.90, 1.0), q)
            c.move_to(px, py)
            c.line_to(px + tx * 9 + ty * 2 * q, py + ty * 9 - tx * 2 * q)
            c.set_source_rgba(*shade(pal["dark"], r.uniform(-0.06, 0.10) - (0.2 if far else 0)))
            c.set_line_width(2.4)
            c.stroke()


def _leg(c, p, k, pal, seed, sway):
    far = k == "f"
    Hp, A = p["hip_" + k], p["foot_" + k]
    K, A = _ik(Hp, A, THIGH, SHIN, -1.0)
    mid = lambda a, b, f: (lerp(a[0], b[0], f), lerp(a[1], b[1], f))
    tb = Tube([Hp, mid(Hp, K, 0.5), K, mid(K, A, 0.5), A], [47, 41, 30, 22, 14.5], 28)
    _foot(c, A[0], A[1], p["fa_" + k], 1.0 - min(1.0, abs(p["fa_" + k]) * 1.3), far)

    def fur():
        _furry(c, tb, _leg_cols(pal, far), seed, 400, 18, ink=(0.0 if far else 0.60, 1.0), sway=sway, caps=far)
    if far:
        fur()
    else:
        _limb_soft(c, Hp, 70, fur)


def tail_tube(p):
    return Tube(p["tail"], [27, 25, 24, 23, 20, 11], 44)


def _tail(c, p, pal, seed, sway):
    def col(u, v):
        return mix(mix(pal["back"], pal["tail"], clamp(u * 4)), pal["tip"], ease(clamp((u - 0.45) / 0.5)))
    _furry(c, tail_tube(p), col, seed, 520, 19, grav=0.04, ink=(0.0, 1.0), ink_a=0.0, sway=sway, rim=1.8, end_hair1=70)


WET = dict(back=(0.50, 0.93, 0.42, 0.97), low=(0.16, 0.46, 0.45, 0.97), chest=(0.52, 0.86, -0.82, -0.10))      # where the liquid ends up: u0, u1, v0, v1 on the trunk


def _wet(c, tube, area, a, seed, way=-1, t=0.0):
    """Fur that is wet with the millipede's brown liquid: a dark stain, the hair stuck together in pointed locks, and a shine."""
    u0, u1, v0, v1 = area
    r = rng(seed)
    um, vm, hu, hv = (u0 + u1) / 2, (v0 + v1) / 2, (u1 - u0) / 2, (v1 - v0) / 2
    span = sum(math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(tube.c, tube.c[1:])) * (u1 - u0)
    n = max(6, int(span / 7))

    def spot(k=1.0):
        b, d = r.uniform(0, TAU), math.sqrt(r.random()) * k
        return clamp(um + hu * d * math.cos(b)), vm + hv * d * math.sin(b)
    c.save()
    c.new_path()
    tube.path(c)
    c.clip()
    for _ in range(34):                                      # the stain, soft at its edge, never past the outline
        u, v = spot(0.85)
        x, y, _tx, _ty = tube.at(u, v)
        R = r.uniform(15, 27)
        g = cairo.RadialGradient(x, y, 0, x, y, R)
        g.add_color_stop_rgba(0, 0.25, 0.12, 0.04, 0.32 * a)
        g.add_color_stop_rgba(1, 0.25, 0.12, 0.04, 0.0)
        c.set_source(g)
        c.arc(x, y, R, 0, TAU)
        c.fill()
    c.restore()
    locks = []
    for _ in range(n * 3):
        u, v = spot()
        x, y, tx, ty = tube.at(u, v)
        L, w, sk = r.uniform(20, 36), r.uniform(3.4, 6.2), r.uniform(-0.22, 0.22)
        dx, dy = tx * way + ty * sk, ty * way - tx * sk + 0.10
        locks.append((x, y, dx, dy, L, w, r.random()))
    for x, y, dx, dy, L, w, q in locks:                      # hair stuck together: broad at the root, one point
        c.move_to(x - dx * L * 0.25, y - dy * L * 0.25)
        c.curve_to(x - dy * w * 1.3 + dx * L * 0.1, y + dx * w * 1.3 + dy * L * 0.1, x - dy * w * 0.5 + dx * L * 0.7, y + dx * w * 0.5 + dy * L * 0.7, x + dx * L, y + dy * L)
        c.curve_to(x + dy * w * 0.5 + dx * L * 0.7, y - dx * w * 0.5 + dy * L * 0.7, x + dy * w * 1.3 + dx * L * 0.1, y - dx * w * 1.3 + dy * L * 0.1, x - dx * L * 0.25, y - dy * L * 0.25)
        c.close_path()
        k = mix(hexc("#3a2010"), hexc("#6b4218"), q)
        c.set_source_rgba(k[0], k[1], k[2], 0.55 * a)
        c.fill()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i, (x, y, dx, dy, L, w, q) in enumerate(locks):      # the light runs along some of them
        if i % 3 == 2:
            continue
        gl = 0.70 + 0.30 * math.sin(t * 2.6 + q * 9)
        ox, oy, e = x - dy * w * 0.25, y + dx * w * 0.25, 0.35 + 0.40 * q
        for wd, al, a0, a1 in ((3.4, 0.20, 0.0, e), (1.3, 0.80 * (0.35 + 0.65 * q), 0.10, e - 0.10)):      # a soft gloss with a thin bright line in it
            c.move_to(ox + dx * L * a0, oy + dy * L * a0)
            c.line_to(ox + dx * L * a1, oy + dy * L * a1)
            c.set_source_rgba(1.0, 0.87, 0.64, al * gl * a)
            c.set_line_width(wd)
            c.stroke()
    for i in range(7):                                       # a few brown beads still hanging in the fur
        u, v = spot(0.95)
        x, y, _tx, _ty = tube.at(u, v)
        R = r.uniform(2.6, 4.4) * a + 0.01
        ellipse(c, x, y + 1, R * 0.9, R * 1.15)
        c.set_source_rgba(0.30, 0.15, 0.04, 0.95 * a)
        c.fill()
        c.arc(x - R * 0.3, y - R * 0.3, R * 0.34, 0, TAU)
        c.set_source_rgba(1, 0.95, 0.80, 0.95 * a)
        c.fill()


def _drool(c, x, y, yaw, pitch, roll, mouth, drool, t):
    """Strings of spit from the lower lip (drawn after the outline, so they stay clear)."""
    c.save()
    c.translate(x, y)
    c.rotate(roll)
    c.scale(0.95, 1.0)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    mx, my, _ = (q * HR for q in _rot((0.0, -0.575, 0.74), yaw, pitch))
    y0 = my + 15 + 13 * mouth                                # the edge of the lower lip
    c.move_to(mx - 13, y0 - 3.5)                             # wet along the lip
    c.curve_to(mx - 6, y0 + 1.5, mx + 6, y0 + 1.5, mx + 14, y0 - 3.5)
    c.set_source_rgba(0.97, 0.99, 1.0, 0.55 * drool)
    c.set_line_width(2.0)
    c.stroke()
    for j, (dx, L, w0, sp) in enumerate(((-7, 30, 2.6, 0.31), (2, 46, 3.2, 0.23), (9.5, 16, 2.0, 0.43))):
        u = (t * sp + j * 0.37) % 1.0                        # each string slowly stretches, thins and draws back
        L *= drool * (0.55 + 0.45 * math.sin(math.pi * u))
        y_, sw = y0 - 3.5 * (dx / 13) ** 2, 1.8 * math.sin(t * 2.3 + j)
        lean = lambda q: mx + dx + sw * q * q
        c.move_to(mx + dx - w0, y_ - 1)                      # broad where it leaves the lip, a thread further down, a little heavier near its end
        c.curve_to(mx + dx - 0.6, y_ + L * 0.16, lean(0.4) - 0.5, y_ + L * 0.4, lean(0.75) - 0.45, y_ + L * 0.74)
        c.curve_to(lean(0.88) - 1.5, y_ + L * 0.86, lean(0.95) - 1.6, y_ + L * 0.95, lean(1.0), y_ + L)
        c.curve_to(lean(0.95) + 1.5, y_ + L * 0.94, lean(0.88) + 1.2, y_ + L * 0.86, lean(0.75) + 0.45, y_ + L * 0.74)
        c.curve_to(lean(0.4) + 0.5, y_ + L * 0.4, mx + dx + 0.6, y_ + L * 0.16, mx + dx + w0, y_ - 1)
        c.close_path()
        c.set_source_rgba(0.95, 0.98, 1.0, 0.72)
        c.fill()
    c.restore()


def draw(c, st, x, y, s, pose, yaw=0.7, pitch=0.0, roll=0.0, eyes=1.0, blink=False, look=(0.0, 0.0), mouth=0.0, bite=None, carry=None, carry_f=None, drool=0.0,
         breathe=0.0, brow=0.0, sway=0.0, pal=None, part="all", alpha=1.0, t=0.0, head=True, ear=0.0, over=None, smile=0.45, wet=None):
    """over(c): drawn on top of the near arm (local coords). wet: {"back" | "low" | "chest" | "tail": 0..1}, fur soaked with the millipede's liquid."""
    pal = pal or COAT
    p = pose
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    if alpha < 1:
        c.push_group()
    if part in ("all", "tail"):
        def tail():
            _tail(c, p, pal, 5301, sway)
            if wet and wet.get("tail"):
                _wet(c, tail_tube(p), (0.44, 0.82, -0.8, 0.6), wet["tail"], 5405, 1, t)
        _outlined(c, tail, [q for q in p["tail"]], 60)
    if part in ("all", "body"):
        box = list(p["spine"]) + [p["head"]] + [p[q] for q in ("hand_n", "hand_f", "foot_n", "foot_f", "sh_n", "hip_n")]
        _outlined(c, lambda: _whole(c, st, p, pal, yaw, pitch, roll, eyes, blink, look, mouth, bite, carry, carry_f, 0.0, breathe, brow, sway, t, head, ear, over, smile, wet), box, 190)
        if drool > 0 and head:
            _drool(c, p["head"][0], p["head"][1], yaw, pitch, roll, mouth, drool, t)
    if alpha < 1:
        c.pop_group_to_source()
        c.paint_with_alpha(alpha)
    c.restore()


def _outlined(c, fn, box, pad, w=2.3):
    """Draw with one soft ink outline round everything, so he reads as one animal in front of another."""
    xs, ys = [q[0] for q in box], [q[1] for q in box]
    c.save()
    c.rectangle(min(xs) - pad, min(ys) - pad, max(xs) - min(xs) + 2 * pad, max(ys) - min(ys) + 2 * pad)
    c.clip()
    c.push_group()
    fn()
    g = c.pop_group()
    k = g
    for _ in range(3):                                       # only what is really solid gets an outline, not the soft root of a limb
        c.push_group()
        c.set_source(k)
        c.mask(k)
        k = c.pop_group()
    for i in range(10):
        a = i / 10 * TAU
        c.save()
        c.translate(math.cos(a) * w, math.sin(a) * w)
        c.set_source_rgba(*INK[:3], 0.62)
        c.mask(k)
        c.restore()
    c.set_source(g)
    c.paint()
    c.restore()


def _whole(c, st, p, pal, yaw, pitch, roll, eyes, blink, look, mouth, bite, carry, carry_f, drool, breathe, brow, sway, t, head, ear, over, smile, wet=None):
    if p["far_front"] < 0.5:
        _arm(c, p, "f", pal, 5310, sway, carry_f)
    _leg(c, p, "f", pal, 5320, sway)
    b = 3.0 * breathe
    w = list(p["w"])
    w[1], w[2], w[3] = w[1] + b * 0.5, w[2] + b, w[3] + b
    body = Tube(p["spine"], w, 34)

    def col(u, v):
        back = mix(pal["back"], pal["flank"], 0.25 * u)
        under = mix(pal["belly"], pal["cream"], ease(clamp((u - 0.45) / 0.35)))
        k = ease(clamp((v + 0.35 + 0.55 * clamp((0.75 - u) * 1.6) - 0.25) / 1.0))      # cream reaches further up at the shoulder
        mid = mix(under, pal["flank"], ease(clamp(k * 1.9)))
        return mix(mid, back, ease(clamp(k * 1.9 - 0.9)))
    _furry(c, body, col, 5330, 1250, 23, grav=0.14, ink_a=0.0, sway=sway, end_hair=170, end_hair1=110, way=-1)
    for i, (k, area) in enumerate(WET.items()):
        if wet and wet.get(k):
            _wet(c, body, area, wet[k], 5400 + i, -1, t)
    if p["far_front"] >= 0.5:
        _arm(c, p, "f", pal, 5310, sway, carry_f)
    _leg(c, p, "n", pal, 5340, sway)
    if head:
        hx, hy = p["head"]
        nk = p["spine"][-1]
        tb = Tube([nk, ((nk[0] + hx) / 2, (nk[1] + hy) / 2), (hx - 4, hy + 8)], [38, 41, 40], 10)
        _furry(c, tb, lambda u, v: mix(pal["cream"], pal["flank"], ease(clamp(v * 0.9 + 0.35))), 5350, 260, 21, grav=0.2, ink_a=0.0, caps=False, way=-1)
        draw_head(c, st, hx, hy, 1.0, yaw, pitch, roll, 0.0 if blink else eyes, look, mouth, bite, drool, brow, ear, pal, t, smile)
    _arm(c, p, "n", pal, 5360, sway, carry)
    if over:
        over(c)
