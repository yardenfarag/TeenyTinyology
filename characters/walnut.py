"""WALNUT — the thirteen-lined ground squirrel (Ictidomys tridecemlineatus, female). A slim, long, low-slung little animal
of the open grassland, who lives in a burrow and never in a tree. Calm, tidy, a champion sleeper.

Must-haves (from reference photos and the species accounts in the episode's facts.md):
  1. slim, long body like a sausage, about four heads long with the head; belly close to the ground on four legs
  2. short legs: fore limbs half the body's depth, hind feet long, pale and flat on the ground, long slim dark claws
  3. thirteen lines along the back: seven wide dark bands with a row of pale spots down each, six thin unbroken pale lines
     between them, all running from the nape to the root of the tail and fading out low on the flank
  4. thin tail, under half the body's length, modestly furred, dark in the middle with a pale frosted edge: never a plume
  5. low wedge of a head: flat crown, long blunt snout, full cheeks; the crown is dark with pale flecks, the nose is rusty
  6. very small round ears, low and far back, hardly above the crown
  7. big dark eye, set high, halfway along the head, with a clear cream ring
  8. cream chin, throat and belly, tan-ochre cheeks, flanks and legs
  9. bolt upright on her hind legs to look around, back straight, hands on her chest, the tail flat on the ground behind
 10. runs in low bounds, back bending and stretching, tail straight out; hibernates rolled up on her rump, head under, tail round

One rig, every pose: the spine is a bendable line of eight parts, and the trunk, the stripes, the spots and the fur are
all laid out ALONG it, so they follow whatever she does. Poses are dicts of numbers and can be blended with `blend`.

draw(c, st, x, y, s, pose, ...) — side view facing right, (x, y) = the ground under her.
  pose: a dict from POSES (stand, lookout, forage, eat, tuck, ball), `blend(a, b, k)`, `walk(phase)` or `run(phase)`
  fat (0 lean in spring .. 1.5 pear-shaped in autumn, sitting up), breathe (-1..1), blink, look, ear (-1..1), chew (phase), cheek (0..1 stuffed),
  tail (-1..1 swish), shiver (0..1), t (for the shiver), inside = callable(c, A) drawn inside her, see-through, A = anchors
  (heart, liver, gut, bladder, thigh, arm: points in her own units), xray (0..1), sleepy (0..1 half-closed lids),
  far (False leaves out the two legs on the far side: while she rolls up they are hidden behind the near ones)
anchors(pose, fat) — the same points; world(x, y, s, p) — a local point in world coords; head_at(pose) — head centre, angle
STRIDE_RUN, STRIDE_WALK — how far (x s) she travels in one cycle: move x by stride * phase / TAU and the feet stay planted.
draw_back(c, st, x, y, s) — her back seen from above, straight, so all thirteen lines can be counted.
"""
import math

import cairo

from engine.core import TAU, Palette, clamp, ease, ellipse, hexc, lerp, mix, rng, rot_pt, smooth_path

NAME = "Walnut"
SPECIES = "thirteen-lined ground squirrel"

COAT = Palette("#cfa46c", "#ecd0a0", "#a0743f", "#4a3018")
FAR = Palette("#ab8250", "#c9a474", "#835c30", "#3e2813")
DARK = hexc("#553724")
DARKER = hexc("#3b2416")
PALE = hexc("#f0deb4")
CREAM = hexc("#faf0d8")
RUST = hexc("#c98a52")
SKIN = hexc("#dba58a")
FOOT = hexc("#f3dcc0")
CLAW = hexc("#4a3426")
INK = hexc("#2a1a10")

N = 52                       # samples along the spine
LEN = 304.0                  # length of the spine, rump to the back of the skull
UK = [0.0, 0.10, 0.25, 0.45, 0.62, 0.78, 0.90, 1.0]
RD = [22, 33, 45, 46, 42, 38, 33, 30]          # half depth towards the back
RV = [24, 36, 46, 48, 45, 42, 35, 30]          # half depth towards the belly
HEAD = [(-43, -2), (-36, -24), (-16, -36), (12, -36), (34, -27), (56, -16), (73, -8), (80, 4), (76, 18), (58, 27), (34, 34), (4, 39), (-24, 33), (-40, 18)]
EYE, EAR, NOSE, MOUTH = (19, -13), (-27, -10), (76, 3), (66, 17)


def _p(base, ang, head, fn, ff, hn, hf, tail, **kw):
    d = dict(base=base, ang=ang, head=head, fn=fn, ff=ff, hn=hn, hf=hf, tail=tail, hang=0.0, fpn=0.0, fpf=0.0, hpn=0.0, hpf=0.0, curl=0.0, under=0.0)
    d.update(kw)
    return d


# base = root of the tail; ang = direction of the eight spine parts (0 = forward, minus = up); head = direction of the snout;
# fn/ff = wrists (near, far), hn/hf = heels; tail = directions of its four parts; fp*/hp* = pitch of the hands / feet;
# under = 1 while her hind end is still down a hole: the tail and knees may then go below the ground line
POSES = {
    "stand": _p((-138, -76), [-.42, -.24, -.06, .03, .04, -.10, -.50, -.72], -0.06, (84, -8), (110, -9), (-122, -7), (-94, -9), [2.75, 2.9, 3.05, 3.1], fpn=0.1, fpf=0.1),
    "lookout": _p((-34, -50), [-1.02, -1.36, -1.55, -1.62, -1.58, -1.50, -1.42, -1.25], -0.10, (46, -206), (58, -214), (-12, -7), (16, -9), [2.75, 3.02, 3.14, 3.16], hang=1.0, fpn=1.15, fpf=1.0),
    "forage": _p((-118, -66), [-.82, -.62, -.30, .02, .24, .34, .30, .16], 0.52, (82, -8), (106, -9), (-84, -7), (-58, -9), [2.85, 3.0, 3.1, 3.1], fpn=0.1, fpf=0.1),
    "eat": _p((-62, -50), [-1.08, -1.30, -1.42, -1.42, -1.25, -.95, -.45, .05], 0.74, (106, -206), (118, -206), (-34, -7), (-8, -9), [2.8, 3.0, 3.1, 3.12], hang=1.0, fpn=-0.45, fpf=-0.4),
    "tuck": _p((-66, -46), [-2.00, -1.58, -1.10, -.60, -.08, .42, .84, 1.10], 1.46, (66, -10), (80, -12), (-30, -7), (-4, -9), [2.75, 2.95, 3.05, 3.1], hang=0.4, fpn=0.2, fpf=0.2, curl=0.45),
    "ball": _p((8, -45), [-3.02, -2.42, -1.76, -1.10, -.42, .26, .92, 1.52], 2.72, (44, -46), (52, -50), (18, -13), (30, -17), [.06, .02, -.14, -.62], hang=1.0, fpn=2.3, fpf=2.3, hpn=-0.1, hpf=-0.1, curl=1.0),
}


def blend(a, b, k):
    """A pose between a and b (k 0..1). Angles, points and numbers all blend."""
    out = {}
    for key, va in a.items():
        vb = b[key]
        out[key] = lerp(va, vb, k) if isinstance(va, (int, float)) else type(va)(lerp(p, q, k) for p, q in zip(va, vb))
    return out


# ---------------------------------------------------------------- gaits
def _foot(ph, a, duty, lift):
    """Foot on the ground for `duty` of the cycle, sliding back from +a to -a at the body's speed; then it swings."""
    ph = ph % 1.0
    if ph < duty:
        return lerp(a, -a, ph / duty), 0.0, 0.0
    k = (ph - duty) / (1 - duty)
    return lerp(-a, a, ease(k)), -lift * math.sin(math.pi * k), math.sin(math.pi * k) * (1 - k)


WALK_A, WALK_D, RUN_A, RUN_D = 34.0, 0.64, 62.0, 0.34
STRIDE_WALK, STRIDE_RUN = 2 * WALK_A / WALK_D, 2 * RUN_A / RUN_D


def walk(phase, graze=0.0):
    """Slow four-beat walk: hind foot, then the front foot of the same side, then the other side."""
    p = blend(POSES["stand"], POSES["forage"], graze)
    u = phase / TAU
    q = dict(p)
    for key, pk, off, x0 in (("hn", "hpn", 0.0, -112), ("fn", "fpn", 0.25, 92), ("hf", "hpf", 0.5, -100), ("ff", "fpf", 0.75, 104)):
        dx, dy, pit = _foot(-u * 0 + u + off, WALK_A, WALK_D, 15)
        q[key] = (x0 + dx, p[key][1] + dy)
        q[pk] = 0.1 * (key[0] == "f") + 0.9 * pit
    b = math.sin(2 * phase)
    q["base"] = (p["base"][0], p["base"][1] + 2.0 * b)
    q["ang"] = [a + 0.035 * math.sin(phase * 2 + i * 0.6) for i, a in enumerate(p["ang"])]
    q["head"] = p["head"] + 0.04 * math.sin(2 * phase + 1.2)
    q["tail"] = [a + 0.07 * math.sin(phase + i * 0.7) for i, a in enumerate(p["tail"])]
    return q


def run(phase):
    """Low bounds: the hind feet push together, the body stretches, the hands land, the back rounds and the feet swing under."""
    u = (phase / TAU) % 1.0
    g = math.cos(TAU * (u - 0.92))                          # +1 gathered (back round), -1 stretched out
    q = dict(POSES["stand"])
    arch = [(-.62, -.10), (-.46, -.06), (-.16, -.02), (.12, .0), (.36, .02), (.30, -.04), (-.10, -.20), (-.42, -.36)]
    q["ang"] = [lerp(b, a, (g + 1) / 2) for a, b in arch]
    q["head"] = 0.02 + 0.07 * g
    bob = math.sin(TAU * (u - 0.30))
    q["base"] = (-140 + 16 * g, -64 - 7 * g - 5 * bob)
    for key, pk, off, x0, a in (("hn", "hpn", 0.0, -100, RUN_A), ("hf", "hpf", 0.93, -90, RUN_A), ("fn", "fpn", 0.50, 88, RUN_A), ("ff", "fpf", 0.42, 98, RUN_A)):
        dx, dy, pit = _foot(u + off, a, RUN_D, 20)
        q[key] = (x0 + dx, -8 + dy)
        q[pk] = 1.2 * pit + (0.55 * clamp((-dx / a - 0.2)) if dy == 0 else 0.0)
    q["tail"] = [3.02 + 0.10 * math.sin(phase - 0.5), 3.08 + 0.14 * math.sin(phase - 1.1), 3.12 + 0.17 * math.sin(phase - 1.7), 3.14 + 0.2 * math.sin(phase - 2.3)]
    return q


# ---------------------------------------------------------------- the spine
def _interp(xs, ys, u):
    for (a, b), (p, q) in zip(zip(xs, xs[1:]), zip(ys, ys[1:])):
        if u <= b:
            return lerp(p, q, ease((u - a) / (b - a)) * 0.5 + 0.5 * (u - a) / (b - a))
    return ys[-1]


class Body:
    """The bent trunk: points along the spine and any point (u, o), o = +1 on the back's edge .. -1 on the belly's."""

    def __init__(self, pose, fat=0.35, breathe=0.0, wobble=0.0, t=0.0):
        self.pose = pose
        ang = pose["ang"]
        x, y = pose["base"]
        self.pts, self.nrm, self.th = [], [], []
        step = LEN / (N - 1)
        for i in range(N):
            u = i / (N - 1)
            f = clamp(u * 8 - 0.5, 0, 7)
            j = min(6, int(f))
            a = lerp(ang[j], ang[j + 1], f - j) + wobble * 0.03 * math.sin(t * 70 + u * 9)
            if i:
                x, y = x + math.cos(a) * step, y + math.sin(a) * step
            self.pts.append((x, y))
            self.nrm.append((math.sin(a), -math.cos(a)))
            self.th.append(a)
        curl = pose["curl"]
        self.rd, self.rv = [], []
        for i in range(N):
            u = i / (N - 1)
            mid = math.sin(math.pi * clamp(u * 1.06)) ** 0.8
            b = 2.2 * breathe * mid
            self.rd.append(_interp(UK, RD, u) * (1 + 0.24 * max(0.0, fat - 0.3) * mid) + b * 0.6 + 4 * curl * mid)
            self.rv.append(_interp(UK, RV, u) * (1 + (0.95 * (1 - curl) + 0.15 * curl) * fat * mid + 0.75 * (1 - curl) * pose["hang"] * max(0.0, fat - 0.6) * math.exp(-((u - 0.24) / 0.15) ** 2)) + b * (1 + fat))   # sitting up and very fat: it sags to the hips

    def at(self, u, o=0.0):
        f = clamp(u) * (N - 1)
        i = min(N - 2, int(f))
        k = f - i
        px, py = lerp(self.pts[i][0], self.pts[i + 1][0], k), lerp(self.pts[i][1], self.pts[i + 1][1], k)
        nx, ny = lerp(self.nrm[i][0], self.nrm[i + 1][0], k), lerp(self.nrm[i][1], self.nrm[i + 1][1], k)
        r = lerp(self.rd[i], self.rd[i + 1], k) * o if o >= 0 else lerp(self.rv[i], self.rv[i + 1], k) * o
        return px + nx * r, py + ny * r

    def ang(self, u):
        return self.th[int(clamp(u) * (N - 1))]

    def path(self, cc):
        top = [self.at(i / (N - 1), 1) for i in range(N)]
        bot = [self.at(i / (N - 1), -1) for i in range(N)]
        a0, a1 = self.th[0], self.th[-1]
        rump = []
        for k in range(1, 8):                               # a round rump
            w = math.pi * k / 8
            o = math.cos(w)
            q = self.at(0, o)
            rump.append((q[0] - 9 * math.sin(w) * math.cos(a0), q[1] - 9 * math.sin(w) * math.sin(a0)))
        front = (self.pts[-1][0] + 24 * math.cos(a1), self.pts[-1][1] + 24 * math.sin(a1))
        cc.move_to(*top[0])
        for q in top[1:] + [front] + bot[::-1] + rump[::-1]:
            cc.line_to(*q)
        cc.close_path()


def _elev(phi):
    """Offset on screen of a line phi radians round the body from the middle of the back, seen from a little above."""
    return math.cos(phi + 0.42)


def head_at(pose, fat=0.35):
    b = Body(pose, fat)
    a = b.th[-1]
    return b.pts[-1][0] + 24 * math.cos(a), b.pts[-1][1] + 24 * math.sin(a), pose["head"]


def anchors(pose, fat=0.35):
    b = Body(pose, fat)
    hx, hy, ha = head_at(pose, fat)
    out = {"heart": b.at(0.74, -0.42), "liver": b.at(0.58, -0.40), "gut": b.at(0.36, -0.45), "bladder": b.at(0.12, -0.62), "thigh": b.at(0.15, -0.25),
           "arm": b.at(0.80, -0.35), "back": b.at(0.5, 1.0), "head": (hx, hy)}
    for k, p in (("nose", NOSE), ("mouth", MOUTH), ("eye", EYE)):
        dx, dy = rot_pt(p[0], p[1], ha)
        out[k] = (hx + dx, hy + dy)
    return out


def world(x, y, s, p, flip=1):
    return x + flip * p[0] * s, y + p[1] * s


# ---------------------------------------------------------------- small shape helpers
def _capsule(p, r0, q, r1):
    """Closed outline round two circles: one tapering part of a limb."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    d = math.hypot(dx, dy) or 0.01
    a = math.atan2(dy, dx)
    b = math.acos(clamp((r0 - r1) / d, -1, 1))

    def path(cc):
        cc.new_sub_path()
        cc.arc(p[0], p[1], r0, a + b, a - b + TAU)
        cc.arc(q[0], q[1], r1, a - b, a + b)
        cc.close_path()
    return path


def _ik(a, b, l1, l2, side):
    """The joint between a and b for two bones; side = which way it bends."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = clamp(math.hypot(dx, dy), abs(l1 - l2) + 1, l1 + l2 - 0.5)
    base = math.atan2(dy, dx)
    k = math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1))
    return a[0] + l1 * math.cos(base + side * k), a[1] + l1 * math.sin(base + side * k)


def _rot(p, o, a):
    x, y = rot_pt(p[0], p[1], a)
    return o[0] + x, o[1] + y


def _hind(b, heel, pitch, far):
    """Thigh, shin and the long flat foot. The knee points forward, the heel back."""
    hip = b.at(0.15, -0.12)
    if far:
        hip = (hip[0] + 12, hip[1] - 4)
    ank = (heel[0] + 2, heel[1] - 7)
    if pitch:                                               # the heel lifts and the toes stay
        ox, oy = rot_pt(-44, 0, pitch)
        ank = (heel[0] + 46 + ox, heel[1] - 7 + oy)
    knee = _ik(hip, ank, 44, 42, -1)
    knee = (knee[0], min(knee[1], -24 + 400 * b.pose["under"]))
    toe = _rot((46, 5), ank, pitch)
    return dict(hip=hip, knee=knee, ank=ank, toe=toe, pitch=pitch,
                paths=[_capsule(hip, 41, knee, 21), _capsule(knee, 20, ank, 9.5), _capsule(ank, 9, toe, 6.5)])


def _fore(b, wrist, pitch, far, hang):
    """Upper arm, forearm and a small hand. The elbow points back."""
    sh = b.at(0.80, -0.30)
    if far:
        sh = (sh[0] + 14, sh[1] - 3)
    w = (wrist[0], wrist[1] - 3)
    el = _ik(sh, w, 38, 44, 1)
    d = math.hypot(w[0] - el[0], w[1] - el[1])
    if d > 46:                                              # never stretch the arm: the hand lifts instead
        w = (el[0] + (w[0] - el[0]) * 46 / d, el[1] + (w[1] - el[1]) * 46 / d)
    tip = _rot((20, 4), w, pitch)
    return dict(hip=sh, knee=el, ank=w, toe=tip, pitch=pitch, paths=[_capsule(sh, 25, el, 13), _capsule(el, 12.5, w, 7.5), _capsule(w, 7.5, tip, 5.5)])


def _toes(c, st, L, n, spread, ln, pal):
    """Slim toes with long dark claws."""
    tx, ty = L["toe"]
    for i in range(n):
        f = (i - (n - 1) / 2) / max(1, n - 1)
        a = L["pitch"] + 0.10 + spread * f
        p0 = (tx - 5 * math.cos(L["pitch"]), ty - 1 + 4 * f)
        p1 = (p0[0] + ln * math.cos(a), p0[1] + ln * math.sin(a) * 0.7)
        p2 = (p1[0] + 8 * math.cos(a + 0.45), p1[1] + 8 * math.sin(a + 0.45) * 0.8)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for w, col in ((7.0, pal.line), (4.8, FOOT if pal is COAT else mix(pal.base, SKIN, 0.3))):
            c.move_to(*p0)
            c.line_to(*p1)
            c.set_source_rgba(*col[:3], 1)
            c.set_line_width(w)
            c.stroke()
        c.move_to(*p1)
        c.line_to(*p2)
        c.set_source_rgba(*CLAW)
        c.set_line_width(2.8)
        c.stroke()
    back = _rot((-16, -1), L["toe"], L["pitch"])              # the toes grow out of the foot, no seam
    _capsule(back, 6.4, (tx - 3, ty - 0.5), 4.6)(c)
    c.set_source_rgba(*(FOOT if pal is COAT else pal.base)[:3], 1)
    c.fill()


# ---------------------------------------------------------------- tail
def _tail_pts(b, swish):
    x, y = b.pts[0]
    a0 = b.th[0]
    k = b.pose["curl"] ** 3                                 # rolled up, the tail comes round along the ground
    x, y = x + 4 * math.cos(a0) - 34 * k, y + 4 * math.sin(a0) + 32 * k
    angs = b.pose["tail"]
    pts, n = [(x, y)], 28
    for i in range(1, n + 1):
        f = clamp(i / n * 4 - 0.5, 0, 3)
        j = min(2, int(f))
        a = lerp(angs[j], angs[j + 1], f - j) + swish * 0.35 * (i / n) ** 1.5
        x, y = x + math.cos(a) * 5.9, min(max(y, -7 + 400 * b.pose["under"]), y + math.sin(a) * 5.9)      # it lies on the ground, never in it
        pts.append((x, y))
    return pts


def _tail(c, st, b, swish):
    pts = _tail_pts(b, swish)
    n = len(pts)
    half = [lerp(10, 7.5, i / (n - 1)) * (1 if i < n - 4 else (n - i) / 4.2) for i in range(n)]
    if b.pose["curl"] > 0.5:
        half = [h * min(1.0, 0.1 + i / 6) for i, h in enumerate(half)]
    nor = []
    for i in range(n):
        p, q = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        d = math.hypot(q[0] - p[0], q[1] - p[1]) or 1
        nor.append((-(q[1] - p[1]) / d, (q[0] - p[0]) / d, (q[0] - p[0]) / d, (q[1] - p[1]) / d))

    def path(cc):
        cc.move_to(pts[0][0] + nor[0][0] * half[0], pts[0][1] + nor[0][1] * half[0])
        for i in range(1, n):
            cc.line_to(pts[i][0] + nor[i][0] * half[i], pts[i][1] + nor[i][1] * half[i])
        for i in range(n - 1, -1, -1):
            cc.line_to(pts[i][0] - nor[i][0] * half[i], pts[i][1] - nor[i][1] * half[i])
        cc.close_path()
    r = rng(1907)
    hairs = []
    for _ in range(230):                                    # a thin, uneven frosted fringe, swept towards the tip
        f = r.uniform(1, n - 1)
        j, side = int(f), r.choice((-1, 1))
        nx, ny, tx, ty = nor[j]
        ln = r.uniform(11, 21) * (0.75 + 0.35 * f / n)
        sp = r.uniform(0.14, 0.50)
        o = r.uniform(0.35, 0.95) * half[j]
        x0, y0 = pts[j][0] + side * nx * o, pts[j][1] + side * ny * o
        hairs.append((x0, y0, x0 + side * nx * ln * sp + tx * ln, y0 + side * ny * ln * sp + ty * ln, r.random()))
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    path(c)
    c.set_source_rgba(*COAT.base)
    c.fill()
    st.silhouette(c, [path], COAT, pts[n // 2][0], pts[n // 2][1], 44, seed=1908)
    for w, col, al in ((3.4, COAT.line, 0.55), (1.7, None, 0.95)):
        for x0, y0, x1, y1, q in hairs:
            c.move_to(x0, y0)
            c.line_to(x1, y1)
            c.set_source_rgba(*(col or (PALE if q > 0.4 else (COAT.light if q > 0.15 else DARK)))[:3], al)
            c.set_line_width(w)
            c.stroke()
    for k in range(90):                                     # dark middle
        i = int(r.uniform(0, n - 3))
        nx, ny, tx, ty = nor[i]
        o = r.gauss(0, 0.42) * half[i]
        x0, y0 = pts[i][0] + nx * o, pts[i][1] + ny * o
        c.move_to(x0, y0)
        c.line_to(x0 + tx * 11, y0 + ty * 11)
        c.set_source_rgba(*DARK[:3], 0.7)
        c.set_line_width(2.4)
        c.stroke()


# ---------------------------------------------------------------- coat
PALE_LINES = [(-0.23, 2.6), (0.23, 4.2), (0.69, 5.0), (1.15, 4.6)]      # (angle round the body, width): four of the six show
SPOT_ROWS = [(0.0, 2.6), (0.46, 3.5), (0.92, 3.6), (1.38, 2.6)]         # four of the seven dark bands


def _coat(c, b):
    """Painted inside the trunk's outline: cream belly, the dark saddle, pale lines, rows of spots, fur."""
    n = 40
    us = [i / n for i in range(n + 1)]

    def band(o_top, o_low, u0=0.0, u1=1.0):
        pts = [b.at(lerp(u0, u1, u), o_top) for u in us] + [b.at(lerp(u0, u1, u), o_low) for u in us[::-1]]
        c.move_to(*pts[0])
        for q in pts[1:]:
            c.line_to(*q)
        c.close_path()
    for k in range(6):                                      # belly: cream, softly up into the tan flank
        band(-0.46 - 0.08 * k, -1.2)
        c.set_source_rgba(*CREAM[:3], 0.24)
        c.fill()
    for o, a in ((-0.46, 0.16), (-0.38, 0.22), (-0.28, 0.34), (-0.18, 0.45), (-0.02, 1.0)):      # the dark saddle, fading low on the flank
        band(1.15, o, 0.02, 0.985)
        c.set_source_rgba(*DARK[:3], a)
        c.fill()
    band(1.15, 0.66, 0.0, 1.0)
    c.set_source_rgba(*DARKER[:3], 0.35)
    c.fill()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    for phi, w in PALE_LINES:
        o = _elev(phi)
        for i in range(n):
            u = i / n
            e = min(1.0, u * 9, (1 - u) * 12 + 0.2)
            c.move_to(*b.at(u, o))
            c.line_to(*b.at(u + 1.15 / n, o))
            c.set_source_rgba(*PALE[:3], 0.95 if phi < 0.9 else 0.85)
            c.set_line_width(w * (0.35 + 0.65 * e) * (1 + 0.16 * math.sin(i * 2.1 + phi * 9)))
            c.stroke()
    for phi, w in SPOT_ROWS:
        o, k = _elev(phi), 22
        for i in range(k):
            u = 0.05 + 0.90 * (i + 0.5 * (int(phi * 10) % 2)) / k
            px, py = b.at(u, o)
            ellipse(c, px, py, w * 1.25, w * (0.62 if phi < 0.1 else 0.8), b.ang(u))
            c.set_source_rgba(*PALE[:3], 0.95 if phi < 1 else 0.7)
            c.fill()
    r = rng(1913)
    for _ in range(430):                                    # hairs lie along the body, towards the tail
        u, o = r.random(), r.uniform(-1, 1)
        x0, y0 = b.at(u, o)
        a = b.ang(u) + math.pi - 0.28 * (1 - max(0, o)) * (1 if o < 0.4 else 0)
        ln = r.uniform(7, 13)
        if o > -0.04:
            col, al = (PALE, 0.20) if r.random() < 0.4 else (DARKER, 0.40)
        elif o > -0.55:
            col, al = (DARK, 0.36) if r.random() < 0.45 else (PALE, 0.55)
        else:
            col, al = (COAT.dark, 0.25) if r.random() < 0.5 else (CREAM, 0.8)
        c.move_to(x0, y0)
        c.line_to(x0 + math.cos(a) * ln, y0 + math.sin(a) * ln)
        c.set_source_rgba(*col[:3], al)
        c.set_line_width(1.8)
        c.stroke()


def _rim(c, b, a=0.8):
    """Short hairs along the outline, so she looks soft and not like a sausage."""
    r = rng(1914)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(112):
        u, side = r.uniform(0.02, 0.9), 1 if i % 2 else -1
        x0, y0 = b.at(u, 0.97 * side)
        th = b.ang(u) + math.pi + side * 0.42
        ln = r.uniform(7, 12)
        c.move_to(x0, y0)
        c.line_to(x0 + math.cos(th) * ln, y0 + math.sin(th) * ln)
        c.set_source_rgba(*(DARKER if side > 0 else COAT.dark)[:3], a * 0.75)
        c.set_line_width(2.0)
        c.stroke()


def _leg_coat(c, b, L, hind, seed):
    """The near leg lies over the trunk: tan, melting into the flank at the top, with a soft line where it stands out."""
    hip, knee, ank = L["hip"], L["knee"], L["ank"]
    c.save()
    c.push_group()
    for p in L["paths"]:
        p(c)
        c.set_source_rgba(*COAT.base)
        c.fill()
    r = rng(seed)
    for _ in range(120 if hind else 70):
        k = r.random()
        q0, q1, rad = (hip, knee, lerp(40, 20, k)) if r.random() < 0.6 else (knee, ank, lerp(18, 8, k))
        o = r.uniform(-1, 1)
        d = math.hypot(q1[0] - q0[0], q1[1] - q0[1]) or 1
        nx, ny = -(q1[1] - q0[1]) / d, (q1[0] - q0[0]) / d
        if not hind:
            rad *= 0.6
        x0, y0 = lerp(q0[0], q1[0], k) + nx * o * rad, lerp(q0[1], q1[1], k) + ny * o * rad
        a = math.atan2(q1[1] - q0[1], q1[0] - q0[0]) + (0.5 if hind else 0.2)
        ln = r.uniform(7, 12)
        c.move_to(x0, y0)
        c.line_to(x0 + math.cos(a) * ln, y0 + math.sin(a) * ln)
        c.set_source_rgba(*((DARK, PALE, RUST)[r.randrange(3)])[:3], 0.40)
        c.set_line_width(1.8)
        c.stroke()
    L["paths"][2](c)                                        # pale feet and hands
    c.set_source_rgba(*FOOT[:3], 0.97)
    c.fill()
    g = c.pop_group()
    # fade the upper end into the coat of the trunk
    R = 46 if hind else 30
    top = b.at(0.15, 0.22) if hind else b.at(0.80, 0.05)
    d = math.hypot(top[0] - ank[0], top[1] - ank[1]) or 1
    m = cairo.LinearGradient(top[0], top[1], top[0] + (ank[0] - top[0]) * min(1, R / d), top[1] + (ank[1] - top[1]) * min(1, R / d))
    m.add_color_stop_rgba(0, 0, 0, 0, 0)
    m.add_color_stop_rgba(1, 0, 0, 0, 1)
    c.set_source(g)
    c.mask(m)
    c.restore()


def _haunch(c, st, b, k):
    """Rolled up, the near thigh lies folded over the belly and the hind foot points at her nose."""
    c.push_group()
    foot = _capsule((-14, -10), 9.0, (24, -9), 7.5)
    thigh = lambda cc: ellipse(cc, -42, -42, 45, 36, -0.62)
    foot(c)
    c.set_source_rgba(*FOOT[:3], 1)
    c.fill()
    st.ink_path(c, foot, 1951, 1.0, 3.2, 1.6)
    for i in range(4):                                      # toes
        c.move_to(18 + 3 * i, -12.5 + 3.4 * i)
        c.line_to(29 + 2 * i, -12.0 + 3.0 * i)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_source_rgba(*CLAW)
        c.set_line_width(2.6)
        c.stroke()
    c.save()
    b.path(c)
    c.clip()
    c.push_group()
    thigh(c)
    c.set_source_rgba(*COAT.base)
    c.fill()
    r = rng(1952)
    for _ in range(150):
        a, d = r.uniform(0, TAU), math.sqrt(r.random()) * 0.94
        x0, y0 = -42 + 43 * d * math.cos(a), -42 + 36 * d * math.sin(a)
        c.move_to(x0, y0)
        c.line_to(x0 + r.uniform(4, 9), y0 + r.uniform(3, 9))
        c.set_source_rgba(*((DARK, PALE, RUST)[r.randrange(3)])[:3], 0.42)
        c.set_line_width(1.8)
        c.stroke()
    g = c.pop_group()
    m = cairo.RadialGradient(-14, -26, 30, -20, -32, 66)     # melts into the striped back on the far side
    m.add_color_stop_rgba(0, 0, 0, 0, 1)
    m.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.set_source(g)
    c.mask(m)
    c.restore()
    for i in range(22):                                     # the edge of the thigh over the belly
        a0, a1 = -1.75 + 2.35 * i / 22, -1.75 + 2.35 * (i + 1) / 22
        ca, sa = math.cos(-0.62), math.sin(-0.62)
        for j, a in enumerate((a0, a1)):
            ex, ey = 45 * math.cos(a), 36 * math.sin(a)
            p = (-42 + ex * ca - ey * sa, -42 + ex * sa + ey * ca)
            c.line_to(*p) if j else c.move_to(*p)
        c.set_source_rgba(*COAT.line[:3], 0.8 * math.sin(math.pi * min(1.0, 0.08 + i / 22)) ** 0.6)
        c.set_line_width(3.0)
        c.stroke()
    c.pop_group_to_source()
    c.paint_with_alpha(k)


def _leg_line(c, b, L, hind):
    """The edge of the near leg where it crosses the trunk."""
    c.save()
    b.path(c)
    c.clip()
    (hx, hy), (kx, ky), (ax, ay) = L["hip"], L["knee"], L["ank"]
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    R0, R1 = (41, 21) if hind else (24, 13)
    a = math.atan2(ky - hy, kx - hx)
    side = -1
    pts = []
    for i in range(13):                                     # round the front of the thigh, over the knee
        k = i / 12
        rr = lerp(R0, R1, k)
        pts.append((lerp(hx, kx, k) + math.cos(a + side * math.pi / 2) * rr, lerp(hy, ky, k) + math.sin(a + side * math.pi / 2) * rr))
    for i in range(1, 8):
        aa = a - math.pi / 2 + i / 7 * 1.5
        pts.append((kx + math.cos(aa) * R1, ky + math.sin(aa) * R1))
    n = len(pts)
    for i in range(n - 1):
        c.move_to(*pts[i])
        c.line_to(*pts[i + 1])
        c.set_source_rgba(*COAT.line[:3], 0.62 * ease(clamp((i - 1) / 7)))
        c.set_line_width(3.0)
        c.stroke()
    c.restore()


# ---------------------------------------------------------------- head
def _head_path(cheek):
    pts = [(x - (6 * cheek if i in (11, 12) else 0), y + (12 * cheek if i in (10, 11, 12) else 0)) for i, (x, y) in enumerate(HEAD)]
    return lambda cc: smooth_path(cc, pts, closed=True)


def _in_head(path, hx, hy, ha):
    def p(cc):
        cc.save()
        cc.translate(hx, hy)
        cc.rotate(ha)
        path(cc)
        cc.restore()
    return p


def _face_fur(c, path):
    """Head coords: cream chin and cheeks, rusty nose, dark flecked crown."""
    c.save()
    path(c)
    c.clip()
    g = cairo.LinearGradient(0, -2, 0, 40)                   # cream chin and cheeks
    g.add_color_stop_rgba(0, *CREAM[:3], 0)
    g.add_color_stop_rgba(0.75, *CREAM[:3], 0.92)
    c.set_source(g)
    c.paint()
    g = cairo.RadialGradient(76, 2, 4, 62, 2, 40)            # rusty nose
    g.add_color_stop_rgba(0, *RUST[:3], 0.95)
    g.add_color_stop_rgba(1, *RUST[:3], 0)
    c.set_source(g)
    c.paint()
    smooth_path(c, [(-60, -50), (70, -50), (46, -24), (22, -29), (-6, -27), (-26, -20), (-46, -2), (-60, 0)], closed=True)
    c.set_source_rgba(*DARK[:3], 0.72)                       # dark crown ...
    c.fill()
    r = rng(1920)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for _ in range(64):                                     # ... with pale flecks
        x0, y0 = r.uniform(-42, 48), r.uniform(-40, -20)
        c.move_to(x0, y0)
        c.line_to(x0 - r.uniform(5, 9), y0 + r.uniform(0, 3))
        c.set_source_rgba(*(PALE if r.random() < 0.7 else DARKER)[:3], 0.8)
        c.set_line_width(2.0)
        c.stroke()
    for _ in range(90):                                     # short face fur
        x0, y0 = r.uniform(-40, 70), r.uniform(-18, 34)
        c.move_to(x0, y0)
        c.line_to(x0 - r.uniform(5, 9), y0 + r.uniform(1, 5))
        c.set_source_rgba(*((RUST, CREAM, COAT.dark)[r.randrange(3)])[:3], 0.35)
        c.set_line_width(1.6)
        c.stroke()
    c.restore()


def _face(c, st, path, blink, look, ear, chew, happy, sleepy):
    ex, ey = EYE                                            # cream ring, open to the front and the back
    ellipse(c, ex + 1, ey, 18.5, 15.5, 0.12)
    c.set_source_rgba(*CREAM[:3], 0.97)
    c.fill()
    st.line(c, [(ex + 13, ey + 5), (ex + 24, ey + 11)], 2.4, DARK, 0.5)
    st.line(c, [(ex - 13, ey + 2), (ex - 23, ey + 3)], 2.4, DARK, 0.45)
    # the small low ear
    c.save()
    c.translate(*EAR)
    c.rotate(-0.30 + 0.22 * ear)
    c.scale(0.86, 0.86)

    def lobe(cc):
        smooth_path(cc, [(9, 8), (10, -6), (2, -17), (-9, -15), (-13, -3), (-8, 10), (2, 13)], closed=True)
    lobe(c)
    c.set_source_rgba(*COAT.base)
    c.fill()
    st.part(c, lobe, COAT, 0, 0, 16, seed=1922)
    smooth_path(c, [(5, 5), (5, -5), (0, -11), (-6, -9), (-8, -1), (-4, 6)], closed=True)
    c.set_source_rgba(*hexc("#a8694e")[:3], 0.85)
    c.fill()
    c.restore()
    if blink or sleepy > 0.85:                               # furry lids meet in a soft line
        ellipse(c, ex + 0.5, ey, 14, 11.5, 0.12)
        c.set_source_rgba(*COAT.light)
        c.fill()
        st.eye(c, ex, ey + 1, 13, 0.1, (0, 0))
    else:
        st.eye(c, ex, ey, 12, 1.0, look)
        if sleepy > 0.05:
            c.save()
            ellipse(c, ex, ey, 12.4, 14)
            c.clip()
            c.rectangle(ex - 16, ey - 17, 32, 30 * sleepy)
            c.set_source_rgba(*COAT.light)
            c.fill()
            c.restore()
            st.line(c, [(ex - 11, ey - 17 + 30 * sleepy), (ex + 11, ey - 17 + 30 * sleepy)], 2.6, INK, 0.9)
    if st.faces:
        g = cairo.RadialGradient(10, 15, 1, 10, 15, 15)
        g.add_color_stop_rgba(0, 1.0, 0.50, 0.48, 0.34)
        g.add_color_stop_rgba(1, 1.0, 0.50, 0.48, 0)
        ellipse(c, 10, 15, 15, 10)
        c.set_source(g)
        c.fill()
    jaw = 2.4 * max(0.0, math.sin(chew))                     # the mouth line, low on the snout
    c.move_to(76, 13)
    c.curve_to(68, 19 + jaw, 56, 19 + jaw, 47, 14 + jaw - 3 * happy)
    c.set_source_rgba(*INK[:3], 0.85)
    c.set_line_width(2.6)
    c.stroke()
    ellipse(c, 77.5, 3.5, 6.2, 5.2, 0.5)                     # nose
    c.set_source_rgba(*hexc("#8a5247"))
    c.fill()
    ellipse(c, 78.5, 2, 2.2, 1.4, 0.4)
    c.set_source_rgba(1, 1, 1, 0.5)
    c.fill()
    for i, (a, ln) in enumerate(((-0.30, 34), (0.02, 40), (0.34, 36), (0.62, 28))):        # whiskers sweep back and down
        c.move_to(60 - 2 * i, 9 + 2 * i)
        c.curve_to(50, 14 + 5 * i, 40, 10 + 14 * a + 5 * i, 60 - ln, 14 + ln * a * 0.9 + 4 * i)
        c.set_source_rgba(*INK[:3], 0.5)
        c.set_line_width(1.5)
        c.stroke()


# ---------------------------------------------------------------- the whole animal
def draw(c, st, x, y, s=1.0, pose=None, fat=0.35, breathe=0.0, blink=False, look=(0.0, 0.0), ear=0.0, chew=0.0, cheek=0.0, tail=0.0,
         shiver=0.0, t=0.0, inside=None, xray=0.0, sleepy=0.0, shadow=True, happy=0.5, alpha=1.0, far=True):
    pose = pose or POSES["stand"]
    curl = pose["curl"]
    b = Body(pose, fat, breathe, shiver, t)
    jx = shiver * 1.6 * math.sin(t * 83)
    c.save()
    c.translate(x + jx * s, y)
    if shadow:
        st.shadow(c, pose["base"][0] * s * (1 - curl) * 0.2, 2, (170 - 50 * curl) * s, 15 * s, 0.26)
    c.scale(s, s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    hn, hf = _hind(b, pose["hn"], pose["hpn"], False), _hind(b, pose["hf"], pose["hpf"], True)
    fn, ff = _fore(b, pose["fn"], pose["fpn"], False, pose["hang"]), _fore(b, pose["ff"], pose["fpf"], True, pose["hang"])
    th = b.th[-1]
    hx, hy, ha = b.pts[-1][0] + 24 * math.cos(th), b.pts[-1][1] + 24 * math.sin(th), pose["head"]
    if curl < 0.75:
        _tail(c, st, b, tail)
    for L, nt, sp, ln in ((hf, 4, 0.5, 10), (ff, 4, 0.8, 9)) if far else ():                # far legs, darker
        for p in L["paths"]:
            p(c)
            c.set_source_rgba(*FAR.base)
            c.fill()
        st.silhouette(c, L["paths"], FAR, L["knee"][0], L["knee"][1], 30, seed=1930)
        if curl < 0.9:
            _toes(c, st, L, nt, sp, ln, FAR)
    hp = _head_path(cheek)
    HP = _in_head(hp, hx, hy, ha)
    near = [b.path, HP] + hn["paths"] + fn["paths"]
    full = ease(clamp((curl - 0.12) / 0.6))                 # tucking in: the fluffy belly sinks down and closes the middle
    if full > 0.02:
        mx, my = b.at(0.5, lerp(-0.45, -1.0, full))
        my += 26 * (1 - curl)
        near.append(lambda cc: ellipse(cc, mx, my, lerp(46, 60, full), lerp(30, 52, full)))
    for p in near:
        p(c)
        c.set_source_rgba(*COAT.base)
        c.fill()
    _rim(c, b)
    st.silhouette(c, near, COAT, 0, b.pts[N // 2][1], 68, seed=1931)
    c.save()
    b.path(c)
    if full > 0.02:
        near[-1](c)
    c.clip()
    if full > 0.02:
        near[-1](c)
        g = cairo.RadialGradient(mx, my + 8, 8, mx, my + 8, lerp(44, 56, full))      # soft at the rim: no hard disc on her flank
        g.add_color_stop_rgba(0, *CREAM[:3], 0.9)
        g.add_color_stop_rgba(0.62, *CREAM[:3], 0.8)
        g.add_color_stop_rgba(1, *CREAM[:3], 0.0)
        c.set_source(g)
        c.fill()
        r = rng(1935)
        for _ in range(70):
            x0, y0 = mx + r.uniform(-52, 52) * full, my + r.uniform(-46, 50) * full
            c.move_to(x0, y0)
            c.line_to(x0 + r.uniform(-4, 4), y0 + r.uniform(7, 12))
            c.set_source_rgba(*(COAT.base if r.random() < 0.6 else COAT.dark)[:3], 0.35)
            c.set_line_width(1.8)
            c.stroke()
    c.push_group()
    _coat(c, b)
    g = c.pop_group()
    (x0, y0), (x1, y1) = b.at(0.86), b.at(1.0)               # the lines fade out on the nape, under the flecked crown
    m = cairo.LinearGradient(x0, y0, x1, y1)
    m.add_color_stop_rgba(0, 0, 0, 0, 1)
    m.add_color_stop_rgba(1, 0, 0, 0, 0)
    if curl < 0.7:
        c.set_source(g)
        c.mask(m)
    else:
        c.set_source(g)
        c.paint()
    c.restore()
    if inside and xray > 0 and curl < 0.3:
        _xray(c, b, near, inside, xray, anchors(pose, fat))
    if curl < 0.75:
        _leg_coat(c, b, fn, False, 1941)
    _leg_coat(c, b, hn, True, 1940)
    _leg_line(c, b, hn, True)
    if curl < 0.75:
        _leg_line(c, b, fn, False)
    for L, nt, sp, ln in ((hn, 5, 0.55, 11), (fn, 4, 0.85, 10)):
        if curl < 0.9:
            _toes(c, st, L, nt, sp, ln, COAT)
    if full > 0.02:
        _haunch(c, st, b, full)
    c.save()                                                # head
    c.translate(hx, hy)
    c.rotate(ha)
    e = ease(clamp((curl - 0.2) / 0.3))
    c.push_group()                                          # the face melts into the neck: no edge behind the cheek
    c.save()
    hp(c)
    c.clip()
    c.set_source_rgba(*COAT.base)
    c.paint()
    c.restore()
    _face_fur(c, hp)
    g = c.pop_group()
    m = cairo.RadialGradient(32, 2, 46, 32, 2, 74)
    m.add_color_stop_rgba(0, 0, 0, 0, 1)
    m.add_color_stop_rgba(1, 0, 0, 0, e)
    c.set_source(g)
    c.mask(m)
    _face(c, st, hp, blink, look, ear, chew, happy, sleepy)
    if e > 0:
        st.ink_path(c, hp, 1932, e, 3.2, 1.6) if hasattr(st, "ink_path") else None
    c.restore()
    if inside and xray > 0 and curl >= 0.3:
        _xray(c, b, near, inside, xray, anchors(pose, fat))
    if curl >= 0.75:
        _tail(c, st, b, tail)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def _xray(c, b, near, inside, a, A):
    """A pale see-through wash over her, with inside(c, A) drawn in it."""
    c.save()
    c.push_group()
    for p in near:
        p(c)
        c.set_source_rgba(1, 0.955, 0.87, 0.80)
        c.fill()
    m = c.pop_group()
    c.push_group()
    c.set_source(m)
    c.paint()
    inside(c, A)
    g = c.pop_group()
    c.push_group()
    for p in near:
        p(c)
        c.set_source_rgba(1, 1, 1, 1)
        c.fill()
    mk = c.pop_group()
    c.push_group()
    c.set_source(g)
    c.mask(mk)
    c.pop_group_to_source()
    c.paint_with_alpha(a)
    c.restore()


def draw_back(c, st, x, y, s=1.0, k=1.0):
    """Her back from straight above, nose up the page: seven dark bands, six pale lines. k = how far the lines have grown."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    w = 100

    def trunk(cc):
        smooth_path(cc, [(0, -215), (58, -190), (84, -110), (w, 0), (96, 110), (70, 190), (0, 214), (-70, 190), (-96, 110), (-w, 0), (-84, -110), (-58, -190)], closed=True)
    trunk(c)
    c.set_source_rgba(*COAT.base)
    c.fill()
    st.silhouette(c, [trunk], COAT, 0, 0, 70, seed=1950)
    c.save()
    trunk(c)
    c.clip()

    def line(f, i0, i1, wd, col, al=1.0):
        pts = []
        for i in range(41):
            yy = lerp(i0, i1, i / 40)
            half = 100 * math.sqrt(max(0.05, 1 - (yy / 245) ** 2))
            pts.append((f * half, yy))
        smooth_path(c, pts)
        c.set_source_rgba(*col[:3], al)
        c.set_line_width(wd)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()
    y1 = lerp(-205, 205, k)
    for i in range(7):
        line((i - 3) * 0.265, -205, y1, 21, DARK)
    for i in range(6):
        line((i - 2.5) * 0.265, -205, y1, 7, PALE)
    for i in range(7):
        for j in range(17):
            yy = -190 + 23.5 * j + 8 * (i % 2)
            if yy < y1:
                half = 100 * math.sqrt(max(0.05, 1 - (yy / 245) ** 2))
                ellipse(c, (i - 3) * 0.265 * half, yy, 4.4, 5.8)
                c.set_source_rgba(*PALE)
                c.fill()
    r = rng(1951)
    for _ in range(260):
        x0, y0 = r.uniform(-100, 100), r.uniform(-210, 205)
        c.move_to(x0, y0)
        c.line_to(x0 + x0 * 0.03, y0 + r.uniform(8, 14))
        c.set_source_rgba(*((DARKER, PALE, RUST)[r.randrange(3)])[:3], 0.28)
        c.set_line_width(1.8)
        c.stroke()
    c.restore()
    c.restore()
