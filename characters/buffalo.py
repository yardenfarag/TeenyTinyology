"""The BUFFALO — an African (Cape) buffalo (Syncerus caffer caffer), unnamed shared art (e036). Drawn as a BULL by default for the
heavy horns (bull=False draws a cow: slimmer horns, no boss). Slate-black, heavy, short-legged; calm until lions come.

Must-haves (checked against the Ultimate Ungulate and ADW species pages, Denver Zoo fact sheet and photos of Kenyan herds):
  1. Dark grey-black, a deep heavy body on short thick legs, a low hump at the shoulder, the back nearly level to the rump.
  2. Bull: the horn bases meet in a thick, rough "boss" like a helmet over the forehead; each horn sweeps DOWN beside the
     head past the ear, then curves FORWARD and UP to a sharp tip level with the eye, behind it. A cow's horns are slimmer and have no boss.
  3. Big drooping ears fringed with long hair, hanging out and down BELOW the horns.
  4. A broad, wet, dark muzzle with a shiny nose pad; small eyes under the boss.
  5. Sparse hair: older animals show bare grey skin on shoulders and flanks; often a coat of dried mud on the legs.
  6. Cloven hooves; the front knee folds the foot BACK, the hind HOCK points BACK.
  7. A thin tail with a dark tuft, hanging to the hocks (raised when alarmed).
  8. Walk: hind foot, then the front foot on the same side. Defending, a buffalo lowers its head so the boss and horns face the
     lion, stamps and hooks the horns upward; herds bunch and face lions together.

draw(c, st, x, y, s, ...) — side view facing right; (x, y) = the ground under its middle. Flip the context to face left.
pose: walk (distance covered in LOCAL units: feed world_distance / s and the feet stay planted) or None, settle (0 walking .. 1 standing),
      graze (0 head up .. 1 muzzle at the grass), chew (phase in turns, or None), alert (0..1 head high, nose up, ears out, staring),
      defend (0..1 head low, boss and horns forward, weight forward, tail up), hook (0..1 an upward toss of the horns: animate it
      0 -> 1 -> 0 quickly), stamp (0..1 near front foot lifted: bring it down hard), nod (-1..1), ear (-1 hanging .. 1 straight out),
      blink (0..1), look, tail (phase), swish (0..1), breathe (-1..1), detail (0.2..1 share of hairs), bull (True), seed (0.. : a different animal of the herd:
      coat, mud, bare patches, horn size and spread), shadow, alpha
head_world(x, y, s, p, **pose) (p head-local, origin at the poll), muzzle_world, boss_world, horn_tip_world.
WITHERS = shoulder height, NOSE_X = how far the standing muzzle is in front of the middle (local units).
ZIGGY_K = its s when standing beside Ziggy drawn at s = 1 (buffalo ~1.5 m at the shoulder, foal ~0.85 m).
"""
import math

import cairo

from characters.elephant import _leg_outline, _normals
from characters.pancake import _glow, _masked, _union
from characters.ziggy import Skin, _fill, _foot, _poly, _pose_limb, _smooth
from engine.core import TAU, Palette, clamp, ease, hexc, lerp, mix, rng, rot_pt

NAME = None
SPECIES = "African buffalo"

COAT = Palette("#48423f", "#77706a", "#2b2725", "#141110")
HORN = Palette("#4e4842", "#8a8279", "#2e2a26", "#141110")       # smooth, dark, a little sheen
BOSSP = Palette("#6b6157", "#93887b", "#463e36", "#1c1814")      # the rough shield, a touch lighter and browner
HORN_TIP = hexc("#2c2622")
MUZ = hexc("#221d1e")
SKINP = hexc("#6f6964")           # bare skin
MUD = hexc("#8a6a4e")
SHADE = (0.07, 0.05, 0.05)
HAIR = hexc("#1d1817")

WITHERS = 458.0
ZIGGY_K = 1.56                    # 1.5 m buffalo beside a 0.85 m foal (Ziggy's withers = 402 local units at s = 1)
STRIDE = 340.0
DUTY = 0.62

TORSO = [(214, -430), (160, -470), (110, -496), (60, -490), (0, -468), (-70, -450), (-150, -438), (-216, -436), (-262, -434), (-306, -414), (-336, -380),
         (-350, -330), (-348, -278), (-326, -236), (-290, -214), (-232, -204), (-150, -186), (-50, -176), (60, -180), (150, -194), (226, -204),
         (270, -244), (292, -300), (298, -364), (282, -418)]
POLL = (282, -408)
HS = 1.28                         # head units -> local units
FORE_J = [(150, -380), (124, -190), (138, -96), (140, -32), (160, 0)]
HIND_J = [(-238, -396), (-184, -222), (-276, -126), (-268, -32), (-248, 0)]
FORE_W = [(78, 68), (56, 50), (31, 27), (23, 23), (25, 29)]
HIND_W = [(108, 68), (74, 54), (32, 24), (22, 22), (25, 29)]
STAND = {"nh": -6, "nf": -4, "fh": 38, "ff": 30}
PHASES = {"nh": 0.0, "nf": 0.25, "fh": 0.5, "ff": 0.75}

# head-local, origin at the poll; a short deep head, the face sloping steeply down to a broad square muzzle
HEAD = [(-42, -8), (-10, -30), (36, -30), (62, -8), (80, 26), (96, 62), (110, 94), (128, 110), (144, 120), (150, 146), (148, 172), (134, 188),
        (104, 194), (74, 192), (42, 182), (10, 164), (-18, 136), (-38, 98), (-52, 54), (-56, 14)]
EYE = (70, 36)
MUZZLE = (142, 156)
# the boss: a low, flat, ridged shield across the top of the head
BOSS = [(-42, -4), (-38, -24), (-10, -36), (34, -36), (60, -24), (68, -4), (48, 6), (12, 0), (-20, 6)]
# the horn in side view: out and DOWN past the ear, round under, then FORWARD and UP; the pointed tip rises behind and above the eye
HORN_C = [(26, -20), (0, 8), (-24, 40), (-38, 76), (-38, 102), (-20, 118), (4, 114), (22, 98), (32, 78), (36, 62)]
HORN_COW = [(22, -20), (2, 6), (-16, 36), (-26, 64), (-20, 86), (0, 92), (18, 76), (26, 54)]
# the ear hangs DOWN below the horn: broad, a fringe along its lower edge. Ear-local: origin at its root, +y = straight down
EAR_ROOT = (-30, 88)
EAR = [(0, 0), (-18, 4), (-34, 20), (-42, 46), (-38, 72), (-24, 86), (-8, 80), (4, 60), (8, 32), (6, 8)]
EAR_FRINGE = [(-42, 46), (-38, 72), (-24, 86), (-8, 80), (4, 60)]


# ---------------------------------------------------------------- the herd: one look per seed
class Look:
    def __init__(self, seed, bull):
        r = rng(5300 + seed * 17)
        brown = 0.0 if seed == 0 else r.uniform(0.0, 0.35)
        self.pal = Palette(*(mix(q, hexc("#5a3a26"), brown) for q in (COAT.base, COAT.light, COAT.dark, COAT.line)))
        self.far = Palette(*(mix(q, hexc("#141012"), 0.30) for q in (self.pal.base, self.pal.light, self.pal.dark, self.pal.line)))
        self.horn = 1.0 if seed == 0 else r.uniform(0.86, 1.10)
        self.spread = 0.0 if seed == 0 else r.uniform(-0.08, 0.08)
        self.mud = 0.45 if seed == 0 else r.uniform(0.1, 0.7)
        self.bare = 0.6 if seed == 0 else r.uniform(0.0, 1.0)
        self.patches = [(r.uniform(-260, 160), r.uniform(-400, -240), r.uniform(40, 90), r.uniform(0.4, 0.8)) for _ in range(4)]
        self.bull = bull
        self.seed = seed


# ---------------------------------------------------------------- pose
def _feet(walk, settle, stamp, lean):
    out = {}
    for i, k in enumerate(("nh", "nf", "fh", "ff")):
        f = (STAND[k], 0.0, 0.0)
        if walk is not None:
            f = _foot(walk / STRIDE - PHASES[k], STRIDE * DUTY / 2, 34, DUTY)
            f = (f[0] + STAND[k], f[1], f[2])
            if settle > 0:
                u = ease(clamp(settle * 1.9 - 0.3 * i))
                f = (lerp(f[0], STAND[k], u), lerp(f[1], 0, u) - 10 * math.sin(math.pi * u) * min(1, abs(f[0] - STAND[k]) / 30), f[2] * (1 - u))
        out[k] = (f[0] - lean, f[1], f[2])
    if stamp > 0:
        x, y, p = out["nf"]
        out["nf"] = (x + 6 * stamp, y - 62 * stamp, p + 1.0 * stamp)
    return out


class Rig:
    def __init__(self, walk=None, settle=0.0, graze=0.0, alert=0.0, defend=0.0, hook=0.0, stamp=0.0, nod=0.0, chew=None, **_):
        moving = 0.0 if walk is None else 1 - settle
        k = 0.0 if walk is None else walk / STRIDE
        self.bob = moving * 6 * (0.5 - 0.5 * math.cos(2 * TAU * k + 0.4))
        g, a, d, h = ease(graze), ease(alert), ease(defend), hook
        self.lean = 16 * d
        self.drop = 14 * d                                   # the front end sinks a little
        self.feet = _feet(walk, settle, stamp, self.lean)
        px, py, ha = POLL[0], POLL[1], 0.0
        for (tx, ty, ta), w in (((322, -232, 0.20), g), ((292, -476, -0.55), a), ((326, -262, 0.80), d)):
            px, py, ha = lerp(px, tx, w), lerp(py, ty, w), lerp(ha, ta, w)
        ha += -0.62 * h + 0.10 * nod + 0.06 * moving * math.sin(2 * TAU * k + 1.0) * (1 - g)
        py += -46 * h + 16 * nod + self.bob * 0.8
        self.hx, self.hy, self.ha = px + self.lean, py + self.drop * 0.6, ha
        self.jaw = 0.0 if chew is None else 0.5 - 0.5 * math.cos(chew * TAU)

    def hp(self, p):
        q = rot_pt(p[0] * HS, p[1] * HS, self.ha)
        return self.hx + q[0], self.hy + q[1]


def _w(x, y, s, p):
    return x + p[0] * s, y + p[1] * s


def head_world(x, y, s=1.0, p=(0.0, 0.0), **pose):
    return _w(x, y, s, Rig(**pose).hp(p))


def muzzle_world(x, y, s=1.0, **pose):
    return head_world(x, y, s, MUZZLE, **pose)


def boss_world(x, y, s=1.0, **pose):
    return head_world(x, y, s, (14, -30), **pose)


def horn_tip_world(x, y, s=1.0, **pose):
    return head_world(x, y, s, HORN_C[-1], **pose)


NOSE_X = POLL[0] + MUZZLE[0] * HS

# ---------------------------------------------------------------- art
_ART = {}


def _art():
    if not _ART:
        for hind, J, W in ((True, HIND_J, HIND_W), (False, FORE_J, FORE_W)):
            out = _leg_outline(J, W)
            hoof = J[3][1] + 6
            _ART[hind] = dict(out=out, hoof=[p for p in out if p[1] > hoof - 2])
        _ART["torso"] = _smooth(TORSO, closed=True, n=6)
    return _ART


def _hoof(c, st, sk, hind, far, pal):
    """A cloven hoof: dark, with the split showing, and a small dewclaw behind the fetlock."""
    J = HIND_J if hind else FORE_J
    x0 = J[4][0]
    pts = [(x0 - 22, -30), (x0 + 6, -32), (x0 + 22, -8), (x0 + 26, 0), (x0 - 24, 0)]
    q = [sk.bone(3, p) for p in pts]
    path = _poly(_smooth(q, closed=True, n=4))
    col = Palette("#2a2420", "#4e443c", "#191412", "#0c0908") if not far else Palette("#1f1a18", "#3a322d", "#120e0c", "#0a0807")
    _fill(c, path, col.base)
    st.part(c, path, col, *q[0], 24, seed=5340 + hind)
    a, b = sk.bone(3, (x0 + 2, -26)), sk.bone(3, (x0 + 8, 0))
    st.line(c, [a, b], 2.2, (0.55, 0.5, 0.45), 0.6)
    d = sk.bone(3, (x0 - 24, -38))
    c.save()
    c.translate(*d)
    c.scale(1, 0.6)
    c.arc(0, 0, 5, 0, TAU)
    c.restore()
    c.set_source_rgba(*mix(col.base, pal.dark, 0.5)[:3], 0.9)
    c.fill()


def _horn(c, st, R, L, far):
    pts = _smooth(HORN_C if L.bull else HORN_COW, n=6)
    k = L.horn * (1.0 if L.bull else 0.8)
    cx, cy = pts[0]
    pts = [(cx + (px - cx) * k * (1 + L.spread), cy + (py - cy) * k) for px, py in pts]
    (x1, y1), (x0, y0) = pts[-1], pts[-4]
    d = math.hypot(x1 - x0, y1 - y0) or 1
    pts.append((x1 + (x1 - x0) / d * 12, y1 + (y1 - y0) / d * 12))   # a sharp point
    if far:
        pts = [(px + 16, py + 4) for px, py in pts]
    w0 = 24 if L.bull else 13
    nrm = _normals(pts, lambda t: w0 * (1 - t ** 0.85) + 0.4)
    world = [R.hp(p) for p in pts]
    a = [R.hp((px + nx, py + ny)) for (px, py), (nx, ny) in zip(pts, nrm)]
    b = [R.hp((px - nx, py - ny)) for (px, py), (nx, ny) in zip(pts, nrm)]
    path = _poly(a + b[::-1])
    pal = Palette(*(mix(q, hexc("#1a1614"), 0.35) for q in (HORN.base, HORN.light, HORN.dark, HORN.line))) if far else HORN
    _fill(c, path, pal.base)
    st.part(c, path, pal, *world[len(world) // 3], 60, seed=5320 + far)
    c.save()
    path(c)
    c.clip()
    n = len(world)
    g = cairo.LinearGradient(*world[int(n * 0.55)], *world[-1])   # the tip darkens to black
    g.add_color_stop_rgba(0, *HORN_TIP[:3], 0)
    g.add_color_stop_rgba(1, *HORN_TIP[:3], 0.95)
    c.set_source(g)
    c.paint()
    if not far:
        st.line(c, [lerp2(p, q, 0.28) for p, q in zip(a, b)][3:-5], 4.0, pal.light, 0.55)    # the sheen
        for i in (2, 5):                                     # two faint rings where it leaves the boss
            st.line(c, [lerp2(a[i], b[i], 0.1), lerp2(a[i], b[i], 0.9)], 1.4, pal.dark, 0.35)
    c.restore()


def lerp2(p, q, t):
    return (lerp(p[0], q[0], t), lerp(p[1], q[1], t))


def _boss(c, st, R, L):
    if not L.bull:
        return
    pts = [R.hp(p) for p in _smooth(BOSS, closed=True, n=6)]
    path = _poly(pts)
    _fill(c, path, BOSSP.base)
    st.part(c, path, BOSSP, *R.hp((14, -20)), 50, seed=5330)
    c.save()
    path(c)
    c.clip()
    r = rng(5331)
    for k in range(9):                                     # deep rough furrows across the boss
        x0 = -30 + k * 12 + r.uniform(-3, 3)
        st.line(c, [R.hp((x0, -40)), R.hp((x0 + r.uniform(-6, 6), -20)), R.hp((x0 + r.uniform(-4, 8), 2))], 2.0, BOSSP.dark, 0.7)
    _glow(c, *R.hp((10, -32)), 34, BOSSP.light, 0.30)
    c.restore()


def _ear_pts(R, e, shape):
    """Ear points in world: it hangs from its root under the horn by its own weight (it follows the head's tilt only a
    little); e > 0 lifts it out sideways, so from the side it looks shorter and points back."""
    rx, ry = R.hp(EAR_ROOT)
    turn = 0.35 * R.ha + 0.95 * max(0.0, e) - 0.15 * min(0.0, e)
    k = HS * (1 - 0.30 * max(0.0, e))
    return [(rx + q[0], ry + q[1]) for q in (rot_pt(px * HS, py * k, turn) for px, py in shape)]


def _ear(c, st, R, L, ear, alert):
    e = clamp(ear + alert, -1, 1)
    pts = _ear_pts(R, e, _smooth(EAR, closed=True, n=5))
    path = _poly(pts)
    pal = Palette(*(mix(q, hexc("#1a1514"), 0.10) for q in (L.pal.base, L.pal.light, L.pal.dark, L.pal.line)))
    _fill(c, path, pal.base)
    st.fill_only(c, path, pal, 0, -330, 330, seed=5350)       # the body's own wash, so it is the same dark coat
    c.save()
    path(c)
    c.clip()
    inner = _ear_pts(R, e, [(-4, 10), (-16, 22), (-20, 44), (-12, 58), (-2, 44), (0, 22)])
    _fill(c, _poly(_smooth(inner, closed=True, n=4)), mix(pal.base, hexc("#6e5a54"), 0.55), 0.55 * max(0.2, e))   # the inside shows a little
    c.restore()
    ink = st.ink if st.name == "illustrated" else pal.line
    st.line(c, pts + pts[:1], 2.4, ink, 0.8)
    r = rng(5351)                                           # a dark fringe of long hair along the lower edge
    for px, py in _ear_pts(R, e, _smooth(EAR_FRINGE, n=4))[1:]:
        for _ in range(3):
            ln = r.uniform(9, 17)
            a = math.pi / 2 + r.uniform(-0.45, 0.45)
            st.line(c, [(px, py), (px + math.cos(a) * ln, py + math.sin(a) * ln)], 2.0, HAIR, 0.9)


def _face(c, st, R, L, blink, look, alert, defend):
    pal = L.pal
    c.save()
    c.translate(R.hx, R.hy)
    c.rotate(R.ha)
    c.scale(HS, HS)
    # muzzle: broad, dark and wet
    mz = _poly(_smooth([(104, 96), (130, 108), (148, 120), (156, 146), (156, 176), (140, 194), (104, 198), (92, 164), (94, 120)], closed=True, n=4))
    c.save()
    _poly(_smooth(HEAD, closed=True, n=6))(c)
    c.clip()
    _fill(c, mz, MUZ, 0.95)
    _glow(c, 136, 128, 16, (1, 1, 1), 0.30, ky=0.7)       # the wet shine
    c.restore()
    st.line(c, _smooth([(146, 134), (140, 148), (128, 152)], n=3), 3.2, (0.04, 0.03, 0.03), 0.95)   # nostril
    st.line(c, _smooth([(92, 182), (116, 186 + 4 * R.jaw), (142, 184)], n=3), 2.2, (0.04, 0.03, 0.03), 0.7)   # mouth
    # cheek and brow
    st.line(c, _smooth([(0, 140), (34, 162), (72, 176)], n=4), 2.0, pal.light, 0.35)
    ex, ey = EYE
    c.arc(ex, ey, 13, 0, TAU)
    c.set_source_rgba(*mix(pal.dark, (0, 0, 0, 1), 0.3)[:3], 0.9)
    c.fill()
    shut = clamp(blink)
    if shut < 0.8:
        st.eye(c, ex, ey, 7.5, 1 - shut, look, iris=hexc("#3a2418") if st.realistic else None)
    else:
        st.line(c, _smooth([(ex - 9, ey), (ex, ey + 4), (ex + 9, ey + 1)], n=3), 2.6, (0.05, 0.04, 0.04), 1)
    c.arc(ex, ey, 10.5, math.pi * 1.05, math.pi * 1.9)        # the brow ring
    c.set_source_rgba(*pal.light[:3], 0.55)
    c.set_line_width(2.2)
    c.stroke()
    if st.faces:
        k = clamp(defend + alert * 0.5)
        st.line(c, _smooth([(ex - 16, ey - 14 + 4 * k), (ex - 2, ey - 18), (ex + 14, ey - 16 - 4 * k)], n=3), 2.4, pal.light, 0.5)
    c.restore()


def _tail(c, st, phase, swish, bob, up, pal):
    x, y = (-326, -386 + bob)
    N = 12
    L = 250
    pts = [(x, y)]
    for i in range(1, N + 1):
        u = i / N
        sway = (0.08 + 0.4 * swish) * math.sin(phase - 1.6 * u) * (0.3 + u)
        a = math.pi / 2 + 0.55 * (1 - u) ** 2 - 0.08 + sway - up * (1.3 - 0.9 * u)
        px, py = pts[-1]
        pts.append((px + math.cos(a) * L / N, py + math.sin(a) * L / N))
    nrm = _normals(pts, lambda t: lerp(9, 4.5, t))
    band = _poly([(px + nx, py + ny) for (px, py), (nx, ny) in zip(pts, nrm)] + [(px - nx, py - ny) for (px, py), (nx, ny) in zip(pts, nrm)][::-1])
    _fill(c, band, pal.base)
    st.part(c, band, pal, *pts[5], 30, seed=5360)
    tx, ty = pts[-1]
    a0 = math.atan2(pts[-1][1] - pts[-3][1], pts[-1][0] - pts[-3][0])
    r = rng(5361)
    for k in range(16):
        a = a0 + r.uniform(-0.3, 0.3)
        ln = r.uniform(26, 48)
        sx, sy = tx - math.cos(a0) * r.uniform(2, 26), ty - math.sin(a0) * r.uniform(2, 26)
        st.line(c, [(sx, sy), (sx + math.cos(a) * ln, sy + math.sin(a) * ln)], 2.6, HAIR, 0.92)


# ---------------------------------------------------------------- the whole buffalo
def draw(c, st, x, y, s=1.0, walk=None, settle=0.0, graze=0.0, chew=None, alert=0.0, defend=0.0, hook=0.0, stamp=0.0, nod=0.0, ear=0.0,
         blink=0.0, look=(0.0, 0.0), tail=0.0, swish=0.0, breathe=0.0, bull=True, seed=0, shadow=True, alpha=1.0, detail=1.0):
    L = Look(seed, bull)
    R = Rig(walk=walk, settle=settle, graze=graze, alert=alert, defend=defend, hook=hook, stamp=stamp, nod=nod, chew=chew)
    art = _art()
    bob = R.bob
    pal = L.pal
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    if shadow:
        st.shadow(c, 0, 5, 400, 28, 0.28)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.translate(R.lean, 0)

    legs = {}
    for key in ("fh", "ff", "nh", "nf"):
        hind = key[1] == "h"
        J = HIND_J if hind else FORE_J
        b = bob + (R.drop if not hind else 0)
        sk = Skin(J, _pose_limb(J, hind, R.feet[key], b), b)
        legs[key] = (sk, [sk(p) for p in art[hind]["out"]])

    _horn(c, st, R, L, True)
    for key in ("fh", "ff"):
        sk, outl = legs[key]
        path = _poly(outl)
        _fill(c, path, L.far.base)
        st.part(c, path, L.far, *sk.P[1], 110, seed=5310 + (key == "ff"))
        c.save()
        path(c)
        c.clip()
        g = cairo.LinearGradient(0, -200, 0, -60)
        g.add_color_stop_rgba(0, *SHADE, 0.6)
        g.add_color_stop_rgba(1, *SHADE, 0)
        c.set_source(g)
        c.paint()
        g = cairo.LinearGradient(0, -110, 0, 0)
        g.add_color_stop_rgba(0, *MUD[:3], 0)
        g.add_color_stop_rgba(1, *MUD[:3], 0.5 * L.mud)
        c.set_source(g)
        c.paint()
        c.restore()
        _hoof(c, st, sk, key == "fh", True, pal)
    _tail(c, st, tail, swish, bob, 0.8 * ease(defend) + 0.3 * ease(alert), pal)

    def front(p):                                           # the front end sinks when it defends
        return p[0], p[1] + bob + R.drop * clamp((p[0] + 60) / 260)
    torso = [front((px, py + (3 * breathe * clamp((py + 300) / 120) if -200 < px < 160 else 0))) for px, py in art["torso"]]
    head = [R.hp(p) for p in _smooth(HEAD, closed=True, n=6)]
    neck = [front((100, -466)), front((180, -446)), R.hp((-30, -28)), R.hp((-56, 20)), R.hp((-36, 100)), R.hp((0, 160)), R.hp((34, 182)), front((262, -222)), front((286, -256)),
            front((240, -330))]
    parts = [_poly(torso), _poly(neck), _poly(head), _poly(legs["nh"][1]), _poly(legs["nf"][1])]
    for p in parts:
        _fill(c, p, pal.base)
    _union(c, st, parts, pal, 0, -330, 330, 5300, ink=36)

    def marks():
        _glow(c, 0, -450 + bob, 320, pal.light, 0.34, ky=0.30)               # light along the back and the hump
        _glow(c, 110, -440 + bob, 110, pal.light, 0.22)
        _glow(c, *R.hp((40, 40)), 90, pal.light, 0.16)
        for px, py, rr, a in L.patches:                                       # bare grey skin on an older animal
            _glow(c, px, py + bob, rr, SKINP, 0.30 * a * L.bare, ky=0.6)
        c.save()                                                              # deep belly in shade
        c.translate(-40, -180 + bob)
        c.scale(1, 0.35)
        _glow(c, 0, 0, 360, SHADE, 0.6)
        c.restore()
        g = cairo.LinearGradient(0, -120, 0, 0)                               # dried mud on the legs
        g.add_color_stop_rgba(0, *MUD[:3], 0)
        g.add_color_stop_rgba(1, *MUD[:3], 0.55 * L.mud)
        c.set_source(g)
        c.paint()
        sh, sf = legs["nh"][0], legs["nf"][0]
        for pts, w, a, sk in (([(-300, -400), (-250, -330), (-214, -250)], 2.4, 0.45, sh), ([(-150, -360), (-160, -280), (-150, -210)], 1.8, 0.3, None),
                              ([(84, -380), (100, -290), (104, -210)], 2.4, 0.42, sf), ([(170, -440), (220, -380), (250, -300)], 1.8, 0.3, None)):
            q = [front(p) for p in pts] if sk is None else [sk(p) for p in pts]
            st.line(c, _smooth(q, n=5), w, pal.light, a)
        r = rng(5370 + L.seed)
        for _ in range(int(140 * detail)):                                    # sparse coarse hair
            px, py = r.uniform(-340, 280), r.uniform(-460, -200)
            ln = r.uniform(8, 16)
            st.line(c, [front((px, py)), front((px - ln * 0.6, py + ln))], 1.4, pal.light, 0.16)
        for key in ("nh", "nf"):                                              # the knee and the hock
            sk = legs[key][0]
            kx, ky = sk.P[2]
            st.line(c, _smooth([(kx - 12, ky - 18), (kx - 16 if key == "nh" else kx + 12, ky), (kx - 8, ky + 18)], n=3), 1.8, pal.light, 0.4)
    _masked(c, parts, marks)
    for key in ("nh", "nf"):
        _hoof(c, st, legs[key][0], key == "nh", False, pal)

    _face(c, st, R, L, blink, look, alert, defend)
    _ear(c, st, R, L, ear, alert)
    _horn(c, st, R, L, False)
    _boss(c, st, R, L)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()
