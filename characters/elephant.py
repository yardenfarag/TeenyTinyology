"""The ELEPHANT — an African savanna elephant cow (Loxodonta africana), unnamed shared art (e036). Warm grey wrinkled skin with
a little red Kenyan dust on the legs, huge ears, a long ringed trunk, a cow's slim tusks. Calm, heavy, a bit comic when bitten.

Must-haves (checked against field-guide and museum pages, SANParks "African vs Asian elephants", photos of Ol Pejeta cows):
  1. HUGE ears shaped roughly like the map of Africa: broad at the top with a rounded bulge at the back, narrowing to a lobe
     that points DOWN. They cover the shoulder; the top edge is folded over. Held out from the head when alert, flapped slowly
     to cool (veins show on the back of the ear).
  2. A DIPPED (concave) back: highest at the shoulder, a dip in the middle, rising again to the hips (an Asian elephant's
     back is arched: never draw that).
  3. The trunk tip has TWO finger-like lips (the upper one longer). The trunk is ringed with folds and hangs nearly to the ground.
  4. Tusks: a cow's are slim and fairly short, coming out of a skin sheath beside the trunk root, curving forward and a little up.
  5. Wrinkled grey skin: wrinkle LINES (rings on trunk and legs, folds at elbow, knee and flank), never a noise texture.
  6. Column legs that stand straight under the body. Front leg: the elbow sits at the bottom of the chest, the "knee" is really
     the wrist, low down, and it bends FORWARD when the foot lifts, so the sole turns back. Hind leg: the knee is a true knee,
     LOW, at the belly line, and it points FORWARD. Round feet with toenails at the front.
  7. A small eye with long lashes, set halfway between the trunk root and the ear; a domed forehead.
  8. A thin tail with a tuft of long black hairs. Slow, heavy walk: hind foot, then the front foot on the same side.

draw(c, st, x, y, s, ...) — side view facing right; (x, y) = the ground under her middle. Flip the context to face left.
pose: walk (distance covered in LOCAL units: feed world_distance / s and the feet stay planted) or None, settle (0 walking ..
      1 standing square), ear (0 lying on the shoulder .. 1 held out), flap (phase in radians: the slow cooling flap; None = still),
      reach (0..1 trunk up and forward into a tree's crown, head lifted), branch (local point the trunk tip should grip while
      reaching, or None), pull (0..1 the tip curls back to the mouth with a mouthful), chew (phase in turns, or None),
      flinch (0..1 ant bites: head up, ears out, eyes screwed shut, trunk flung up and away, weight back), shake (phase in
      radians: the head shake while flinching), push (0..1 forehead and tusks against a trunk, head down, weight forward),
      lift (-1..1 head up / down), sway (idle phase), stamp (0..1 near front foot lifted), blink (0..1), look, tail (phase),
      swish (0..1), breathe (-1..1), tusks (1 normal .. 0 none), shadow, alpha
Points (all take the same pose keywords as draw): trunk_tip_world(x, y, s, **pose), trunk_line_world(x, y, s, **pose) = the
trunk's centre line from root to tip as world points (ants can walk up it), trunk_width(u) = half width at u 0 root .. 1 tip
(local units), mouth_world, forehead_world, head_world(x, y, s, p, **pose) (p in head-local units, origin at the neck pivot).
WITHERS = shoulder height, HEIGHT = top of the head, REACH_X = how far the forehead is in front of the middle (local units).
ZIGGY_K = her s when standing beside Ziggy drawn at s = 1 (cow ~2.6 m at the shoulder, foal ~0.85 m).
"""
import math

import cairo

from characters.pancake import _glow, _masked, _union
from characters.ziggy import Skin, _fill, _foot, _poly, _smooth
from engine.core import TAU, Palette, clamp, ease, hexc, lerp, mix, rng, rot_pt

NAME = None
SPECIES = "African savanna elephant"

SKIN = Palette("#9b928b", "#cbc2b9", "#6a615b", "#342c28")
FAR = Palette(*(mix(q, hexc("#3b3238"), 0.30) for q in (SKIN.base, SKIN.light, SKIN.dark, SKIN.line)))
EARP = Palette("#958c86", "#c4bbb3", "#665d58", "#342c28")
TUSK = Palette("#efe4c8", "#fffaea", "#c8b48e", "#5a4a32")
NAIL = hexc("#e9dfca")
DUST = hexc("#a87a5c")
WRINKLE = hexc("#3e3430")
SHADE = (0.16, 0.12, 0.12)

WITHERS = 605.0
HEIGHT = 660.0
ZIGGY_K = 2.03                    # 2.6 m cow beside a 0.85 m foal (Ziggy's withers = 402 local units at s = 1)
STRIDE = 520.0
DUTY = 0.66

# ---------------------------------------------------------------- body (standing, local units, ground y = 0)
TORSO = [(262, -570), (210, -598), (150, -608), (84, -592), (14, -566), (-56, -552), (-128, -562), (-196, -588), (-232, -596), (-270, -584), (-314, -552),
         (-348, -498), (-362, -440), (-356, -380), (-336, -330), (-300, -296), (-220, -284), (-120, -277), (-20, -275), (70, -282), (150, -300),
         (214, -332), (262, -374), (296, -424), (312, -474), (306, -528)]
PIVOT = (300, -500)               # where the head turns on the neck
# leg chains: top (inside the body), elbow / knee, wrist / ankle, foot top, sole (ground)
FORE_J = [(160, -540), (132, -342), (154, -134), (154, -56), (162, 0)]
HIND_J = [(-236, -512), (-188, -292), (-214, -110), (-222, -52), (-214, 0)]
# half widths at the five joints: (behind, in front)
FORE_W = [(80, 72), (62, 54), (43, 45), (47, 49), (56, 60)]
HIND_W = [(108, 66), (54, 60), (43, 43), (47, 47), (54, 60)]
STAND = {"nh": -8, "nf": -4, "fh": 46, "ff": 36}
PHASES = {"nh": 0.0, "nf": 0.25, "fh": 0.5, "ff": 0.75}

# ---------------------------------------------------------------- head (head-local: origin at PIVOT, facing right)
HEAD = [(-84, -120), (-40, -166), (30, -194), (110, -190), (172, -162), (218, -112), (248, -52), (266, 8), (240, 68), (204, 102), (174, 126),
        (132, 134), (92, 148), (40, 152), (-24, 132), (-82, 72), (-102, -20)]
EYE = (132, -62)
ROOT = (214, 40)                  # the trunk leaves the face here
MOUTH = (150, 128)
FOREHEAD = (254, -34)
TUSK_AT = (190, 104)
EAR_AT = (34, -150)               # top of the ear's root line
TRUNK_L = 470.0
HS = 1.12                         # head units -> local units
# trunk centre-line angles (radians in the head frame: 0 = forward, pi/2 = down) at u = 0 root .. 1 tip, and a length factor
REST = ([(0, 1.12), (0.3, 1.46), (0.65, 1.60), (0.88, 1.40), (1.0, 0.85)], 0.97)
REACH = ([(0, 0.40), (0.25, -0.30), (0.55, -0.62), (0.78, -0.34), (0.9, 0.55), (1.0, 1.45)], 1.0)
MOUTHP = ([(0, 1.42), (0.3, 1.85), (0.55, 2.75), (0.78, 3.75), (1.0, 4.30)], 0.70)
FLING = ([(0, 0.70), (0.25, -0.20), (0.5, -0.95), (0.75, -1.50), (1.0, -2.10)], 0.86)
PUSHP = ([(0, 1.55), (0.4, 1.78), (0.8, 1.92), (1.0, 1.60)], 0.82)

# the ear, ear-local (origin = top of its root line; it reaches back over the shoulder, x < 0). Shaped like the map of Africa:
# a broad top, a round bulge at the back ("West Africa"), a notch under it, then it narrows to a lobe that points down
EAR = [(0, 0), (-40, -48), (-120, -70), (-205, -62), (-262, -36), (-296, 6), (-306, 50), (-296, 92), (-288, 118), (-264, 140), (-244, 150),
       (-230, 176), (-216, 214), (-200, 256), (-178, 300), (-152, 352), (-128, 412), (-112, 378), (-100, 330), (-80, 280), (-56, 236), (-28, 196),
       (-6, 150), (4, 96), (6, 40)]
EAR_RIM = [(0, 0), (-40, -48), (-120, -70), (-205, -62), (-262, -36), (-296, 6), (-306, 50)]
VEINS = [[(-10, 60), (-80, 40), (-150, 10), (-220, -10)], [(-80, 40), (-140, 70), (-220, 90), (-272, 84)], [(-20, 150), (-90, 160), (-160, 175), (-200, 200)],
         [(-90, 160), (-120, 240), (-140, 320)], [(-150, 10), (-200, 40), (-256, 36)], [(-160, 175), (-210, 150)]]


def _prof(knots, u):
    for (a, fa), (b, fb) in zip(knots, knots[1:]):
        if u <= b:
            return lerp(fa, fb, (u - a) / (b - a))
    return knots[-1][1]


def trunk_width(u):
    """Half width of the trunk at u = 0 root .. 1 tip (local units)."""
    return lerp(60, 21, u ** 0.85)


# ---------------------------------------------------------------- the pose: one function for drawing and for the world points
def _feet(walk, settle, stamp, flinch, lean):
    out = {}
    for i, k in enumerate(("nh", "nf", "fh", "ff")):
        f = (STAND[k], 0.0, 0.0)
        if walk is not None:
            f = _foot(walk / STRIDE - PHASES[k], STRIDE * DUTY / 2, 40, DUTY)
            f = (f[0] + STAND[k], f[1], f[2] * 0.75)
            if settle > 0:
                u = ease(clamp(settle * 1.9 - 0.3 * i))
                f = (lerp(f[0], STAND[k], u), lerp(f[1], 0, u) - 12 * math.sin(math.pi * u) * min(1, abs(f[0] - STAND[k]) / 30), f[2] * (1 - u))
        out[k] = (f[0] - lean, f[1], f[2])
    lift = max(stamp, 0.35 * ease(flinch))
    if lift > 0:
        x, y, p = out["nf"]
        out["nf"] = (x - 10 * lift, y - 70 * lift, p + 0.9 * lift)
    return out


class Rig:
    def __init__(self, walk=None, settle=0.0, reach=0.0, branch=None, pull=0.0, flinch=0.0, shake=0.0, push=0.0, lift=0.0, sway=0.0,
                 stamp=0.0, chew=None, **_):
        moving = 0.0 if walk is None else 1 - settle
        k = 0.0 if walk is None else walk / STRIDE
        self.bob = moving * 7 * (0.5 - 0.5 * math.cos(2 * TAU * k + 0.4))
        fl, pu, re = ease(flinch), ease(push), ease(reach)
        self.lean = 42 * pu - 34 * fl
        self.feet = _feet(walk, settle, stamp, flinch, self.lean)
        self.ha = (-0.20 * re - 0.26 * fl + 0.13 * fl * math.sin(shake) + 0.30 * pu - 0.16 * lift + 0.05 * moving * math.sin(2 * TAU * k + 1.0)
                   + 0.015 * math.sin(sway))
        self.hx = PIVOT[0] + self.lean + 26 * pu - 6 * fl + 8 * fl * math.sin(shake + 0.6)
        self.hy = PIVOT[1] + self.bob * 0.8 + 50 * pu - 24 * re - 14 * fl + 26 * lift
        self.jaw = 0.0 if chew is None else 0.5 - 0.5 * math.cos(chew * TAU)
        # trunk
        n = 26
        pts = [self.hp(ROOT)]
        knots = [REST, REACH, MOUTHP, FLING, PUSHP]
        wts = [0.0, re * (1 - ease(pull)), ease(pull), fl, pu]
        wts[0] = max(0.0, 1.0 - sum(wts))
        tot = sum(wts)
        L = TRUNK_L * sum(w * kn[1] for w, kn in zip(wts, knots)) / tot
        for i in range(1, n + 1):
            u = (i - 0.5) / n
            a = sum(w * _prof(kn[0], u) for w, kn in zip(wts, knots)) / tot
            a += self.ha + 0.06 * math.sin(sway * 0.7 + u * 2.4) * u + 0.32 * fl * math.sin(shake * 1.3 - u * 2.2) * u
            a += moving * 0.10 * math.sin(2 * TAU * k - u * 2.0) * u
            px, py = pts[-1]
            pts.append((px + math.cos(a) * L / n, py + math.sin(a) * L / n))
        targets = []
        if branch is not None and re > 0:
            targets.append((branch, re * (1 - ease(pull))))
        if pull > 0:
            targets.append((self.hp(MOUTH), ease(pull)))
        for (tx, ty), w in targets:                         # bend the line so the tip lands where it must
            ex, ey = (tx - pts[-1][0]) * w, (ty - pts[-1][1]) * w
            pts = [(px + ex * (i / n) ** 1.6, py + ey * (i / n) ** 1.6) for i, (px, py) in enumerate(pts)]
        self.trunk = pts

    def hp(self, p):
        """Head-local -> body-local point."""
        q = rot_pt(p[0] * HS, p[1] * HS, self.ha)
        return self.hx + q[0], self.hy + q[1]


def _w(x, y, s, p):
    return x + p[0] * s, y + p[1] * s


def trunk_line_world(x, y, s=1.0, **pose):
    return [_w(x, y, s, p) for p in Rig(**pose).trunk]


def trunk_tip_world(x, y, s=1.0, **pose):
    return _w(x, y, s, Rig(**pose).trunk[-1])


def head_world(x, y, s=1.0, p=(0.0, 0.0), **pose):
    return _w(x, y, s, Rig(**pose).hp(p))


def mouth_world(x, y, s=1.0, **pose):
    return head_world(x, y, s, MOUTH, **pose)


def forehead_world(x, y, s=1.0, **pose):
    return head_world(x, y, s, FOREHEAD, **pose)


# ---------------------------------------------------------------- legs
def _ik2(P, T, L1, L2):
    """The middle joint of a two-bone limb from P to T; it bends FORWARD (+x)."""
    V = (T[0] - P[0], T[1] - P[1])
    d = math.hypot(*V) or 1
    k = max(1.0, d / (L1 + L2 - 0.5))
    L1, L2 = L1 * k, L2 * k
    ca = clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1)
    a = math.atan2(V[1], V[0]) - math.acos(ca)
    return P[0] + math.cos(a) * L1, P[1] + math.sin(a) * L1


def _pose_leg(J, hind, off, bob):
    dx, dy, pitch = off
    toe = (J[4][0] + dx, J[4][1] + dy)
    fx, fy = rot_pt(J[3][0] - J[4][0], J[3][1] - J[4][1], pitch)
    fet = (toe[0] + fx, toe[1] + fy)
    P0 = (J[0][0], J[0][1] + bob)
    if hind:
        L1, L2 = math.dist(J[0], J[1]), math.dist(J[1], J[3])
        P1 = _ik2(P0, fet, L1, L2)
        f = math.dist(J[1], J[2]) / L2
        return [P0, P1, (lerp(P1[0], fet[0], f), lerp(P1[1], fet[1], f)), fet, toe]
    e = rot_pt(J[1][0] - J[0][0], J[1][1] - J[0][1], -0.22 * math.atan2(dx, 300))
    P1 = (P0[0] + e[0], P0[1] + e[1])
    P2 = _ik2(P1, fet, math.dist(J[1], J[2]), math.dist(J[2], J[3]))
    return [P0, P1, P2, fet, toe]


def _leg_outline(J, W):
    """Standing outline: a tube round the joint chain, its own width behind and in front; flat sole."""
    ch = _smooth(J[:4] + [(J[4][0], 0.0)], n=10)
    seg = [0.0]
    for p, q in zip(ch, ch[1:]):
        seg.append(seg[-1] + math.dist(p, q))
    jd = [0.0]
    for p, q in zip(J, J[1:] + [(J[4][0], 0.0)]):
        jd.append(jd[-1] + math.dist(p, q))
    jd = jd[:5]
    jd[-1] = seg[-1]
    back, front = [], []
    for i, (x, y) in enumerate(ch):
        x0, y0 = ch[max(0, i - 1)]
        x1, y1 = ch[min(len(ch) - 1, i + 1)]
        d = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / d, (x1 - x0) / d               # points behind (-x) on a leg that goes down
        t = seg[i] * jd[-1] / seg[-1]
        j = 0
        while j < 3 and t > jd[j + 1]:
            j += 1
        f = ease(clamp((t - jd[j]) / (jd[j + 1] - jd[j])))
        wb, wf = lerp(W[j][0], W[j + 1][0], f), lerp(W[j][1], W[j + 1][1], f)
        if i == len(ch) - 1:
            back.append((x - wb, 0.0))
            front.append((x + wf, -12.0))
            front.append((x + wf - 10, 0.0))
            continue
        back.append((x + nx * wb, y + ny * wb))
        front.append((x - nx * wf, y - ny * wf))
    return back + front[::-1]


_ART = {}


def _art():
    if not _ART:
        for hind, J, W in ((True, HIND_J, HIND_W), (False, FORE_J, FORE_W)):
            out = _leg_outline(J, W)
            rings = []
            r = rng(4100 + hind)
            for k in range(16):                              # wrinkle rings across the leg, denser near the foot
                yy = lerp(J[1][1] - 60, -24, (k / 15) ** 0.8)
                xs = [p[0] for p in _cross(out, yy)]
                if len(xs) >= 2:
                    a, b = min(xs), max(xs)
                    u0, u1 = r.uniform(0.05, 0.3), r.uniform(0.65, 0.95)
                    sag = r.uniform(3, 9)
                    rings.append([(lerp(a, b, u), yy + sag * math.sin(math.pi * u) + 2 * math.sin(9 * u + k)) for u in (u0 + (u1 - u0) * j / 6 for j in range(7))])
            _ART[hind] = dict(out=out, rings=rings)
        _ART["torso"] = _smooth(TORSO, closed=True, n=6)
    return _ART


def _cross(poly, y):
    out = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        if (p[1] - y) * (q[1] - y) < 0:
            f = (y - p[1]) / (q[1] - p[1])
            out.append((lerp(p[0], q[0], f), y))
    return out


def _foot_marks(c, sk, hind, far):
    """Toenails along the front of the foot and a pale rim at the sole."""
    J = HIND_J if hind else FORE_J
    x0 = J[4][0]
    nails = [(x0 + 46, -14, 11), (x0 + 26, -9, 12), (x0 + 4, -7, 10)] if not hind else [(x0 + 44, -12, 10), (x0 + 24, -8, 11)]
    for nx, ny, r in nails:
        px, py = sk.bone(3, (nx, ny))
        c.save()
        c.translate(px, py)
        c.rotate(sk.rot[3][0])
        c.move_to(-r, 3)
        c.curve_to(-r, -r * 1.25, r, -r * 1.25, r, 3)
        c.close_path()
        col = mix(NAIL, FAR.base, 0.45) if far else NAIL
        c.set_source_rgba(*col[:3], 0.95)
        c.fill_preserve()
        c.set_source_rgba(*WRINKLE[:3], 0.55)
        c.set_line_width(2.0)
        c.stroke()
        c.restore()


# ---------------------------------------------------------------- ear
def _ear_path(c, out, far=False):
    pts = _smooth(EAR, closed=True, n=6)

    def path(cc):
        cc.move_to(*pts[0])
        for p in pts[1:]:
            cc.line_to(*p)
        cc.close_path()
    return path


def _ear_frame(c, R, out, far):
    ex, ey = R.hp((EAR_AT[0] + (26 if far else 0), EAR_AT[1] - (8 + 30 * out if far else 0)))
    c.translate(ex, ey)
    c.rotate(R.ha * 0.85 - 0.12 * out)
    c.scale(HS * (1 - 0.40 * out), HS * (1 + 0.05 * out))


def _ear_shadow(c, R, out):
    """The near ear's soft shadow on neck and shoulder (call inside the body mask); further off when the ear is held out."""
    c.save()
    _ear_frame(c, R, out, False)
    path = _ear_path(c, out)
    for k in range(9):
        c.save()
        c.translate(-4 - (5 + 5 * k) * (0.4 + out), 4 + 2 * k)
        path(c)
        c.set_source_rgba(*SHADE, 0.035 + 0.02 * out)
        c.fill()
        c.restore()
    c.restore()


def _ear(c, st, R, out, far, seed):
    """The ear in its own frame. out 0 lying on the shoulder .. 1 held out (it swings forward, so it looks narrower,
    and its free back edge shows its thickness)."""
    fa = clamp((out - 0.5) / 0.12)
    if far and fa <= 0:
        return
    c.save()
    _ear_frame(c, R, out, far)
    path = _ear_path(c, out)
    pal = FAR if far else EARP
    _fill(c, path, pal.base, 1.0 if not far else fa)
    st.fill_only(c, path, pal, -150, 150, 210, seed=seed, alpha=1.0 if not far else fa)
    ring = _smooth(EAR, closed=True, n=6)                   # a lighter pen line than the body's: the ear is thin skin
    ink = st.ink if st.name == "illustrated" else pal.line
    st.line(c, ring + ring[:1], 2.6, ink, (0.62 if not far else 0.4 * fa))
    if not far:
        c.save()
        path(c)
        c.clip()
        _glow(c, -40, 60, 170, SHADE, 0.22 + 0.2 * out)      # darker toward the root, where it cups
        for k, v in enumerate(VEINS):                       # veins on the back of the ear
            st.line(c, _smooth(v, n=5), 3.2 if k < 3 else 2.4, SKIN.light, 0.30)
            st.line(c, [(px + 1.5, py + 2) for px, py in _smooth(v, n=5)], 1.6, WRINKLE, 0.22)
        rim = _smooth(EAR_RIM, n=6)                         # the folded top edge
        st.line(c, [(px - 2, py + 14) for px, py in rim[2:]], 10, SKIN.light, 0.35)
        st.line(c, [(px - 2, py + 22) for px, py in rim[2:]], 2.2, WRINKLE, 0.45)
        if out > 0.05:                                      # held out: the free edge turns toward us and shows its thickness
            edge = _smooth(EAR[5:15], n=5)
            st.line(c, [(px + 9, py) for px, py in edge], 12, SKIN.light, 0.45 * out)
        for k in range(7):                                  # a few soft creases from the root
            a = 2.4 + 0.22 * k
            st.line(c, _smooth([(0, 70 + 14 * k), (math.cos(a) * 60, 70 + 14 * k + math.sin(a) * 30), (math.cos(a) * 120, 60 + 18 * k + math.sin(a) * 60)], n=4),
                    1.8, WRINKLE, 0.18)
        c.restore()
    c.restore()


# ---------------------------------------------------------------- trunk, tusks, face
def _trunk(c, st, R, pal, seed, detail):
    pts = _smooth(R.trunk, n=3)
    n = len(pts)
    a, b = [], []
    for i, (x, y) in enumerate(pts):
        x0, y0 = pts[max(0, i - 1)]
        x1, y1 = pts[min(n - 1, i + 1)]
        d = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / d, (x1 - x0) / d
        w = trunk_width(i / (n - 1))
        a.append((x + nx * w, y + ny * w))
        b.append((x - nx * w, y - ny * w))
    # the tip: a slightly flared rim and two fingers, the upper (dorsal) one longer
    (x1, y1), (x0, y0) = pts[-1], pts[-3]
    d = math.hypot(x1 - x0, y1 - y0) or 1
    tx, ty = (x1 - x0) / d, (y1 - y0) / d
    nx, ny = -ty, tx                                        # +n = side a
    w = trunk_width(1.0)
    fa = [(x1 + nx * w * 1.10 + tx * 4, y1 + ny * w * 1.10 + ty * 4), (x1 + nx * w * 0.80 + tx * 16, y1 + ny * w * 0.80 + ty * 16),
          (x1 + nx * w * 0.35 + tx * 14, y1 + ny * w * 0.35 + ty * 14)]
    fb = [(x1 - nx * w * 0.30 + tx * 18, y1 - ny * w * 0.30 + ty * 18), (x1 - nx * w * 0.80 + tx * 30, y1 - ny * w * 0.80 + ty * 30),
          (x1 - nx * w * 1.16 + tx * 8, y1 - ny * w * 1.16 + ty * 8)]
    outline = a + fa + [(x1 + tx * 6, y1 + ty * 6)] + fb + b[::-1]
    path = _poly(outline)
    c.push_group()
    _fill(c, path, pal.base)
    st.fill_only(c, path, pal, 0, -380, 420, seed)
    c.save()
    path(c)
    c.clip()
    for i in range(3, n - 2, 2 if detail > 0.5 else 4):     # rings of folds across the trunk
        (px, py) = pts[i]
        p1, p2 = a[i], b[i]
        nxt = pts[min(n - 1, i + 1)]
        mx, my = (p1[0] + p2[0]) / 2 + (nxt[0] - px) * 0.8, (p1[1] + p2[1]) / 2 + (nxt[1] - py) * 0.8
        st.line(c, _smooth([(lerp(p1[0], p2[0], 0.12), lerp(p1[1], p2[1], 0.12)), (mx, my), (lerp(p1[0], p2[0], 0.88), lerp(p1[1], p2[1], 0.88))], n=4),
                1.6 + 0.8 * (i % 3 == 0), WRINKLE, 0.30 if i % 3 else 0.42)
    st.line(c, [(lerp(p[0], q[0], 0.28), lerp(p[1], q[1], 0.28)) for p, q in zip(a, b)][1:], 7, pal.light, 0.22)   # light on the near side
    c.restore()
    grp = c.pop_group()
    (rx, ry), (qx, qy) = pts[0], pts[max(2, n // 7)]
    g = cairo.LinearGradient(rx, ry, qx, qy)                 # the root melts into the face
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0, 0, 0, 1)
    c.set_source(grp)
    c.mask(g)
    # ink only along the two sides and round the tip, fading in from the face, so the root grows out of the head
    k0 = max(2, n // 9)
    ink = st.ink if st.name == "illustrated" else pal.line
    for side in (a, b):
        for i in range(k0, n - 1):
            al = clamp((i - k0) / 6)
            st.line(c, [side[i], side[i + 1]], 3.6, ink, 0.9 * al)
    st.line(c, _smooth(a[-2:] + fa + [(x1 + tx * 6, y1 + ty * 6)] + fb + [b[-1], b[-2]], n=3), 3.2, ink, 0.9)
    # the nostril opening between the fingers
    c.arc(x1 + tx * 9 - nx * w * 0.1, y1 + ty * 9 - ny * w * 0.1, w * 0.28, 0, TAU)
    c.set_source_rgba(*WRINKLE[:3], 0.7)
    c.fill()


def _tusk(c, st, R, scale, far):
    if scale <= 0.01:
        return
    bx, by = TUSK_AT
    L = 120 * scale
    pts = [R.hp((bx - 6 + (14 if far else 0), by - 10 - (8 if far else 0)))]
    a = 1.05
    for i in range(10):
        a -= 0.12
        px, py = pts[-1]
        q = rot_pt(math.cos(a) * L / 10, math.sin(a) * L / 10, R.ha)
        pts.append((px + q[0], py + q[1]))
    pal = Palette(*(mix(q, hexc("#6a5a48"), 0.35) for q in (TUSK.base, TUSK.light, TUSK.dark, TUSK.line))) if far else TUSK
    band = _poly([(x + nx, y + ny) for (x, y), (nx, ny) in zip(pts, _normals(pts, lambda t: 15 * (1 - 0.82 * t ** 1.3)))] +
                 [(x - nx, y - ny) for (x, y), (nx, ny) in zip(pts, _normals(pts, lambda t: 15 * (1 - 0.82 * t ** 1.3)))][::-1])
    _fill(c, band, pal.base)
    st.part(c, band, pal, *pts[4], 50, seed=4170 + far)
    st.line(c, pts[2:-1], 3, pal.light, 0.7)
    if not far:                                             # the lip of skin the tusk grows out of: a soft collar, no outline of its own
        (sx, sy), (qx, qy) = pts[0], pts[2]
        a = math.atan2(qy - sy, qx - sx)
        c.save()
        c.translate(lerp(sx, qx, 0.55), lerp(sy, qy, 0.55))
        c.rotate(a)
        c.scale(1, 0.62)
        c.arc(-4, 0, 22, 0, TAU)
        c.set_source_rgba(*SKIN.base[:3], 1)
        c.fill()
        c.arc(-4, 0, 21, -1.1, 1.1)
        c.set_source_rgba(*WRINKLE[:3], 0.55)
        c.set_line_width(2.8)
        c.stroke()
        c.restore()


def _normals(pts, width):
    n = len(pts)
    out = []
    for i in range(n):
        x0, y0 = pts[max(0, i - 1)]
        x1, y1 = pts[min(n - 1, i + 1)]
        d = math.hypot(x1 - x0, y1 - y0) or 1
        w = width(i / (n - 1))
        out.append((-(y1 - y0) / d * w, (x1 - x0) / d * w))
    return out


def _lip(R):
    """The pointed lower lip under the trunk root; it drops a little when she chews."""
    jo = 8 * R.jaw
    return [R.hp(p) for p in _smooth([(104, 126), (144, 126 + jo * 0.4), (166, 130 + jo), (156, 144 + jo), (128, 150 + jo * 0.7), (108, 140)], closed=True, n=5)]


def _face(c, st, R, blink, look, flinch, jaw, pal):
    c.save()
    c.translate(R.hx, R.hy)
    c.rotate(R.ha)
    ex, ey = EYE
    # temple hollow, cheek and the wrinkles round the eye
    _glow(c, ex - 30, ey - 46, 52, SHADE, 0.16, ky=0.7)
    for k, r in enumerate((24, 33, 43)):
        c.arc(ex, ey + 2, r, math.pi * 0.95, math.pi * 1.85)
        c.set_source_rgba(*WRINKLE[:3], 0.30 - 0.06 * k)
        c.set_line_width(1.8)
        c.stroke()
    for k in range(3):
        st.line(c, _smooth([(ex - 10 + 10 * k, ey + 26), (ex + 2 + 12 * k, ey + 40 + 4 * k), (ex + 20 + 14 * k, ey + 50 + 6 * k)], n=3), 1.6, WRINKLE, 0.25)
    st.line(c, _smooth([(60, 70), (100, 96), (140, 104)], n=4), 2.2, WRINKLE, 0.35)          # the line of the cheek
    # the mouth: a soft crease from the corner forward under the trunk root (the lower lip is part of the body's silhouette)
    jo = 8 * jaw
    st.line(c, _smooth([(92, 130), (118, 134 + jo * 0.3), (150, 132 + jo * 0.6), (174, 130 + jo)], n=4), 2.6, WRINKLE, 0.7)
    st.line(c, _smooth([(116, 150 + jo * 0.6), (140, 158 + jo * 0.8)], n=3), 1.6, WRINKLE, 0.3)
    # the eye: small, a heavy upper lid, long lashes
    er = 9.5
    shut = clamp(max(blink, 0.75 * ease(flinch)))
    c.save()
    c.translate(ex, ey)
    c.rotate(-0.12)
    c.scale(1.25, 1)
    c.arc(0, 0, er * 1.55, 0, TAU)
    c.restore()
    c.set_source_rgba(*mix(pal.dark, WRINKLE, 0.4)[:3], 0.85)
    c.fill()
    if shut < 0.85:
        st.eye(c, ex, ey + 2 * shut, er, 1 - shut, look, iris=hexc("#5a3a22") if st.realistic else None)
        if shut > 0.05:                                       # the lid comes down over it
            c.save()
            c.rectangle(ex - 30, ey - 30, 60, 30 + 2 * er * (shut - 0.5))
            c.clip()
            c.arc(ex, ey, er * 1.4, 0, TAU)
            c.set_source_rgba(*mix(pal.base, pal.dark, 0.3)[:3], 1)
            c.fill()
            c.restore()
    lid_y = ey - er * 1.0 + 2 * er * shut
    lid = _smooth([(ex - er * 1.6, ey - 1 + 4 * shut), (ex - er * 0.5, lid_y - 3), (ex + er * 0.7, lid_y - 2), (ex + er * 1.6, ey + 2 + 3 * shut)], n=5)
    st.line(c, lid, 3.4, WRINKLE, 0.95)
    for k in range(5):                                      # lashes, longest in the middle, swept forward and down
        q = lid[int((0.25 + 0.14 * k) * (len(lid) - 1))]
        L = 9 + 5 * math.sin(math.pi * (0.2 + 0.15 * k))
        a = -1.25 + 0.30 * k + (1.6 if shut > 0.6 else 0)
        st.line(c, [q, (q[0] + math.cos(a) * L, q[1] + math.sin(a) * L)], 2.0, hexc("#1d1513"), 0.9)
    if st.faces and flinch < 0.3:                           # a soft brow: calm, a little amused
        st.line(c, _smooth([(ex - 24, ey - 26), (ex - 4, ey - 34), (ex + 20, ey - 30)], n=4), 2.2, WRINKLE, 0.35)
    if st.faces and flinch > 0.3:                           # screwed up
        st.line(c, _smooth([(ex - 22, ey - 22), (ex - 2, ey - 30), (ex + 18, ey - 34)], n=4), 2.6, WRINKLE, 0.6)
    c.restore()


def _tail(c, st, phase, swish, bob, up):
    x, y = (-352, -480 + bob)
    N = 12
    L = 300
    pts = [(x + 6, y)]
    for i in range(1, N + 1):
        u = i / N
        sway = (0.08 + 0.4 * swish) * math.sin(phase - 1.6 * u) * (0.3 + u)
        a = math.pi / 2 + 0.38 * (1 - u) ** 2 - 0.05 + sway - up * (1.0 - 0.6 * u)
        px, py = pts[-1]
        pts.append((px + math.cos(a) * L / N, py + math.sin(a) * L / N))
    nrm = _normals(pts, lambda t: lerp(11, 5, t))
    band = _poly([(x_ + nx, y_ + ny) for (x_, y_), (nx, ny) in zip(pts, nrm)] + [(x_ - nx, y_ - ny) for (x_, y_), (nx, ny) in zip(pts, nrm)][::-1])
    _fill(c, band, SKIN.base)
    st.part(c, band, SKIN, *pts[5], 40, seed=4190)
    tx, ty = pts[-1]
    a0 = math.atan2(pts[-1][1] - pts[-3][1], pts[-1][0] - pts[-3][0])
    r = rng(4191)
    for k in range(13):                                     # the tuft: long, stiff black hairs
        a = a0 + r.uniform(-0.35, 0.35)
        ln = r.uniform(34, 62)
        sx, sy = tx - math.cos(a0) * r.uniform(4, 20), ty - math.sin(a0) * r.uniform(4, 20)
        st.line(c, [(sx, sy), (sx + math.cos(a) * ln * 0.5 + r.uniform(-3, 3), sy + math.sin(a) * ln * 0.5), (sx + math.cos(a) * ln, sy + math.sin(a) * ln)],
                2.4, hexc("#1a1414"), 0.9)


# ---------------------------------------------------------------- the whole elephant
def draw(c, st, x, y, s=1.0, walk=None, settle=0.0, ear=0.3, flap=None, reach=0.0, branch=None, pull=0.0, chew=None, flinch=0.0, shake=0.0,
         push=0.0, lift=0.0, sway=0.0, stamp=0.0, blink=0.0, look=(0.0, 0.0), tail=0.0, swish=0.0, breathe=0.0, tusks=1.0, shadow=True, alpha=1.0,
         detail=1.0):
    R = Rig(walk=walk, settle=settle, reach=reach, branch=branch, pull=pull, flinch=flinch, shake=shake, push=push, lift=lift, sway=sway,
            stamp=stamp, chew=chew)
    art = _art()
    out = clamp(max(ear, ease(flinch)) + (0.0 if flap is None else 0.22 * (0.5 - 0.5 * math.cos(flap))))
    bob = R.bob
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    if shadow:
        st.shadow(c, 0, 6, 480, 34, 0.26)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.translate(R.lean, 0)

    legs = {}
    for key in ("fh", "ff", "nh", "nf"):
        hind = key[1] == "h"
        J = HIND_J if hind else FORE_J
        sk = Skin(J, _pose_leg(J, hind, R.feet[key], bob), bob)
        a = art[hind]
        legs[key] = (sk, [sk(p) for p in a["out"]], [[sk(p) for p in ring] for ring in a["rings"]])

    _ear(c, st, R, out, True, 4150)                         # far ear: only its top shows above the neck when held out
    _tusk(c, st, R, tusks * 0.92, True)
    for key in ("fh", "ff"):                                # far legs, a tone darker, the body's shade across their tops
        sk, outl, rings = legs[key]
        path = _poly(outl)
        _fill(c, path, FAR.base)
        st.part(c, path, FAR, *sk.P[1], 160, seed=4110 + (key == "ff"))
        c.save()
        path(c)
        c.clip()
        g = cairo.LinearGradient(0, -260, 0, -120)
        g.add_color_stop_rgba(0, *SHADE, 0.55)
        g.add_color_stop_rgba(1, *SHADE, 0)
        c.set_source(g)
        c.paint()
        for ring in rings:
            st.line(c, ring, 2.0, WRINKLE, 0.28)
        c.restore()
        _foot_marks(c, sk, key == "fh", True)
    _tail(c, st, tail, swish, bob, 0.35 * ease(flinch))

    # one body: torso, neck, head and the near legs
    torso = [(px, py + bob + (4 * breathe * clamp((py + 400) / 150) if -200 < px < 200 else 0)) for px, py in art["torso"]]
    head = [R.hp(p) for p in _smooth(HEAD, closed=True, n=6)]
    neck = [(236, -582 + bob), R.hp((-40, -160)), R.hp((-50, 60)), R.hp((10, 140)), (292, -392 + bob), (240, -450 + bob)]
    parts = [_poly(torso), _poly(neck), _poly(head), _poly(_lip(R)), _poly(legs["nh"][1]), _poly(legs["nf"][1])]
    for p in parts:
        _fill(c, p, SKIN.base)
    _union(c, st, parts, SKIN, 0, -380, 420, 4100, ink=40)

    def marks():
        _ear_shadow(c, R, out)
        _glow(c, 40, -560 + bob, 300, SKIN.light, 0.22, ky=0.4)                   # light along the back
        _glow(c, -200, -470 + bob, 140, SKIN.light, 0.14)
        c.save()                                                                  # the round belly in shade
        c.translate(-20, -215 + bob)
        c.scale(1, 0.40)
        _glow(c, 0, 0, 340, SHADE, 0.50)
        c.restore()
        g = cairo.LinearGradient(0, -170, 0, 0)                                    # red dust on the legs
        g.add_color_stop_rgba(0, *DUST[:3], 0)
        g.add_color_stop_rgba(1, *DUST[:3], 0.42)
        c.set_source(g)
        c.paint()
        sh, sf = legs["nh"][0], legs["nf"][0]
        # folds that seat the legs in the body: the thigh's front edge, the flank crease, the elbow
        for pts, w, a, sk in (([(-300, -540), (-250, -470), (-205, -380), (-178, -300)], 2.6, 0.40, sh),
                              ([(-150, -420), (-160, -350), (-150, -270)], 2.0, 0.30, None), ([(-120, -440), (-128, -360), (-122, -300)], 1.6, 0.22, None),
                              ([(70, -420), (90, -330), (96, -258)], 2.2, 0.32, sf), ([(40, -380), (52, -320), (54, -262)], 1.6, 0.22, None),
                              ([(-60, -560), (-40, -520), (-30, -470)], 1.4, 0.18, None), ([(0, -548), (16, -500)], 1.4, 0.16, None),
                              ([(-260, -280), (-210, -262), (-160, -270)], 1.8, 0.28, sh)):
            q = [(px, py + bob) for px, py in pts] if sk is None else [sk(p) for p in pts]
            st.line(c, _smooth(q, n=5), w, WRINKLE, a)
        for key in ("nh", "nf"):
            sk, outl, rings = legs[key]
            c.save()
            _poly(outl)(c)
            c.clip()
            for ring in rings:
                st.line(c, ring, 2.0, WRINKLE, 0.30)
            kx, ky = sk.P[1]
            if key == "nh":                                                       # the knee cap, low and pointing forward
                st.line(c, _smooth([(kx + 30, ky - 30), (kx + 50, ky + 4), (kx + 34, ky + 34)], n=4), 2.4, WRINKLE, 0.38)
            c.restore()
        r = rng(4120)
        for _ in range(int(60 * detail)):                                         # loose crossing creases over the hide
            px, py = r.uniform(-330, 260), r.uniform(-560, -260)
            a = r.uniform(-0.4, 0.4) + (1.2 if r.random() < 0.5 else 0)
            ln = r.uniform(14, 34)
            st.line(c, [(px, py + bob), (px + math.cos(a) * ln, py + bob + math.sin(a) * ln)], 1.3, WRINKLE, 0.10)
    _masked(c, parts, marks)
    for key in ("nh", "nf"):
        _foot_marks(c, legs[key][0], key == "nh", False)

    _face(c, st, R, blink, look, flinch, R.jaw, SKIN)
    _trunk(c, st, R, SKIN, 4130, detail)
    _tusk(c, st, R, tusks, False)
    _ear(c, st, R, out, False, 4140)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()
