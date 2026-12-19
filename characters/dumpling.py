"""DUMPLING — a Hawaiian bobtail squid (Euprymna scolopes, "she", about 3 cm long). A plump round body, two see-through
fins that flap like little ears, big gold-ringed eyes, short arms, and skin covered in red-brown and gold colour spots that
swell and shrink. Calm, tidy, a night owl; loves a soft bed of sand.

Must-haves (from photos of the species and the 1909 drawings of it):
  1. Body (mantle) short, plump and round at the back; on the BACK it runs into the head with no edge, underneath it ends
     in a free rim, and a short tube (the funnel) looks out from under it.
  2. Two round paddle fins, one on each flank, behind the middle, clear at the rim. They flap and ripple; the back end of
     the body stays bare between them.
  3. Head nearly as wide as the body, an eye bulging out on each side: gold-silver ring, dark pupil. At night it is wide.
  4. EIGHT short arms held together in a pointed bundle in front, a little down; suckers on the inside only. The TWO longer
     feeding tentacles have a swollen end and stay tucked away until she strikes.
  5. Evenly packed colour spots, close together on the back, smaller and fewer on the belly, over a pale shiny skin with
     gold and blue-green glints. No stripes.
  6. Digging in: she wriggles down and uses her second pair of arms to rake sand over her head and back.
  7. The light pocket sits in the middle of the body, low down, behind the funnel: a mirror above, ink round it, a clear lens
     below. It shines DOWN.
  8. The mouth is hidden between the arms: no drawn mouth. Her "smile" is the soft crease where the arms begin (happy).

draw(c, st, x, y, s, ...)         — side view, facing right (dir=-1 left), (x, y) = her middle. About 480 x 220 at s = 1.
      ang; phase (seconds: fins, arms, spots, breathing all run on it); flap 0..1 how strongly the fins beat;
      pulse 0..1 the body squeezes water out of the funnel; arms "swim" | "hunt" | "rest" | "curl" or ("a", "b", k) to blend;
      reach 0..1 tentacles shot out, aim = their angle, hold(c) = drawn at their tips; eye 0 shut .. 1 open, look;
      spots -1 small and pale .. 1 swollen and dark; glow 0..1 light from the belly; rays (bool) the light cone below her;
      xray 0..1 see-through belly with the light pocket, inside(c) drawn in it (pocket units), ink 0..1 the ink curtain;
      baby (bool) = just hatched: big head, short arms, few large spots; happy, alpha
draw_front(c, st, x, y, s, ...)   — she looks at us from the sand; (x, y) = the sand line under her. cover 0 sitting on the sand
      .. 0.5 half buried .. 1 only her eyes out; dig = None or seconds: her second pair of arms rakes sand over her; sand = Palette;
      floor(bool) draw the heap of sand in front of her; phase, eye, look, spots, alpha
draw_below(c, st, x, y, s, ...)   — seen from right below, facing right; a dark shape against the light. glow 0..1 makes her
      belly light belly light blend her into `light` (the colour of the water above her); hint = how much of her can still be made out at glow 1
      (0 = gone); phase, flap, ang, dark, alpha phase, flap, ang, dark, alpha
draw_pocket(c, st, x, y, s, ...)  — the light pocket on its own, cut open, about 320 x 260: glow, ink, inside(c), rays, alpha
to_world(x, y, s, p, ang, dir, baby) with p = EYE | BELLY | POCKET | FUNNEL | MOUTH | BACK; pocket_world(x, y, s, q, ...) for a
point q in pocket units (|x| < 95, |y| < 55 is inside); tip_world(x, y, s, reach, aim, ...) = between the two tentacle tips.
"""
import math

import cairo
import numpy as np

from engine.core import TAU, Palette, clamp, ease, ellipse, hexc, lerp, mix, rng, rot_pt, shade

NAME = "Dumpling"
SPECIES = "Hawaiian bobtail squid"

SKIN = Palette("#f0c193", "#fff0da", "#c97f4a", "#5e2a14")
FAR = Palette("#cf9468", "#e9bd92", "#9c5c34", "#4a2010")
FIN = Palette("#f6dfd0", "#fffaf4", "#d8a58c", "#7a4630")
SAND = Palette("#d9c095", "#f2e2c0", "#b0925f", "#6b5230")
RED, BROWN, GOLD, DARK = hexc("#a23c1e"), hexc("#74300f"), hexc("#d98a26"), hexc("#4c1d0c")
GLOW = hexc("#58f0dc")                 # the same blue-green as Twinkle's
GLINT = (hexc("#9ff3df"), hexc("#ffe79a"), hexc("#8fd4ff"))

# key points, side view, local units (adult)
EYE = (78, -30)
BELLY = (-70, 92)
POCKET = (-46, 40)
POCKET_K = 0.36                        # scale of the pocket inside her
FUNNEL = (74, 82)
MOUTH = (150, 12)
BACK = (-90, -96)


# ================================================================ geometry
def _smooth(pts, closed=False, n=8):
    m, out = len(pts), []
    for i in range(m if closed else m - 1):
        p0 = pts[i - 1] if (i > 0 or closed) else pts[i]
        p1, p2 = pts[i], pts[(i + 1) % m]
        p3 = pts[(i + 2) % m] if (i + 2 < m or closed) else p2
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * p1[j] + (p2[j] - p0[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                    + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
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


def _trace(c, pts):
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)


def _normals(pts):
    out, n = [], len(pts)
    for i in range(n):
        (x0, y0), (x1, y1) = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        d = math.hypot(x1 - x0, y1 - y0) or 1
        out.append((-(y1 - y0) / d, (x1 - x0) / d))
    return out


def _band(pts, width):
    """A ribbon round a centre line with a round tip; width(u) = half width."""
    n, nm = len(pts), _normals(pts)
    a = [(p[0] + m[0] * width(i / (n - 1)), p[1] + m[1] * width(i / (n - 1))) for i, (p, m) in enumerate(zip(pts, nm))]
    b = [(p[0] - m[0] * width(i / (n - 1)), p[1] - m[1] * width(i / (n - 1))) for i, (p, m) in enumerate(zip(pts, nm))]
    (tx, ty), w = pts[-1], width(1.0)
    a0 = math.atan2(nm[-1][1], nm[-1][0])
    cap = [(tx + math.cos(a0 - math.pi * k / 6) * w, ty + math.sin(a0 - math.pi * k / 6) * w) for k in range(1, 6)]
    return a + cap + b[::-1]


def _radial(c, x, y, r, stops):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    for o, col, a in stops:
        g.add_color_stop_rgba(o, col[0], col[1], col[2], a)
    c.set_source(g)
    c.paint()


def _line(c, pts, w, col, a):
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    _trace(c, pts)
    c.set_source_rgba(col[0], col[1], col[2], a)
    c.set_line_width(w)
    c.stroke()


def _taper(c, pts, w, col, a):
    """A line that swells in the middle and thins out at both ends."""
    _poly(_band(pts, lambda u: max(0.25, w / 2 * math.sin(math.pi * clamp(u, 0.02, 0.98)) ** 0.7)))(c)
    c.set_source_rgba(col[0], col[1], col[2], a)
    c.fill()


def _masked(c, paths, paint):
    """paint(c), kept inside the union of paths."""
    c.push_group()
    paint()
    marks = c.pop_group()
    c.push_group()
    for p in paths:
        p(c)
        c.set_source_rgba(1, 1, 1, 1)
        c.fill()
    mask = c.pop_group()
    c.set_source(marks)
    c.mask(mask)


# ================================================================ colour spots
_FIB = {}


def _dome(n, seed):
    """n even points on a half ball seen from the front: (angle, radius 0..1, size, colour number, own phase)."""
    if (n, seed) not in _FIB:
        r, out, ga = rng(seed), [], math.pi * (3 - math.sqrt(5))
        for i in range(n):
            z = 1 - (i + 0.5) / n
            out.append((i * ga + r.uniform(-0.022, 0.022) / max(0.2, math.sqrt(1 - z * z)), min(0.995, math.sqrt(1 - z * z) * r.uniform(0.992, 1.008)),
                        r.choice((0.6, 0.75, 0.9, 1.0, 1.0, 1.1, 1.25)), r.random(), r.uniform(0, TAU)))
        _FIB[(n, seed)] = out
    return _FIB[(n, seed)]


def _spot(c, x, y, r, sq, rot, col, a):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(max(0.16, sq), 1)
    c.new_sub_path()
    c.arc(0, 0, r, 0, TAU)
    c.restore()
    c.set_source_rgba(col[0], col[1], col[2], a)
    c.fill()


def _spot_col(k):
    return RED if k < 0.50 else BROWN if k < 0.80 else GOLD


def _swell(phase, ph, spots):
    return clamp(0.86 + 0.42 * spots + 0.13 * math.sin(phase * 1.7 + ph), 0.2, 1.6)


def _ball_spots(c, outline, centre, n, size, phase, spots, seed, weight=lambda x, y: 1.0, big=1.0):
    """Spots wrapped round a body part: squeezed and darker towards its edge, so it reads as round."""
    cx, cy = centre
    polar = sorted((math.atan2(y - cy, x - cx), math.hypot(x - cx, y - cy)) for x, y in outline)

    def radius(a):
        a = math.atan2(math.sin(a), math.cos(a))
        lo, hi = 0, len(polar) - 1
        if a <= polar[0][0] or a >= polar[-1][0]:
            return (polar[0][1] + polar[-1][1]) / 2
        while hi - lo > 1:
            m = (lo + hi) // 2
            lo, hi = (m, hi) if polar[m][0] <= a else (lo, m)
        f = (a - polar[lo][0]) / ((polar[hi][0] - polar[lo][0]) or 1)
        return lerp(polar[lo][1], polar[hi][1], f)
    for a, r, k, kind, ph in _dome(n, seed):
        R = radius(a)
        x, y = cx + math.cos(a) * R * r, cy + math.sin(a) * R * r
        w = weight(x, y)
        if w < 0.12 or kind * 0.9 > w * 1.5:
            continue
        z = math.sqrt(max(0.0, 1 - r * r))
        q = size * k * _swell(phase, ph, spots) * lerp(0.6, 1.0, min(1, w)) * big
        col = _spot_col((kind * 7.3) % 1.0)
        if col is GOLD:
            _spot(c, x, y, q * 1.2, z, a, col, 0.62)
        else:
            _spot(c, x, y, q * 1.28, z, a, GOLD, 0.30)
            _spot(c, x, y, q, z, a, col, lerp(0.62, 0.86, clamp(0.5 + 0.5 * spots)) * lerp(0.75, 1, min(1, w)))


def _glints(c, outline, centre, n, phase, seed, size=2.6, a=0.8):
    cx, cy = centre
    r = rng(seed)
    for i in range(n):
        an, d = r.uniform(0, TAU), math.sqrt(r.random()) * 0.86
        j = min(outline, key=lambda p: abs(math.remainder(math.atan2(p[1] - cy, p[0] - cx) - an, TAU)))
        R = math.hypot(j[0] - cx, j[1] - cy)
        tw = 0.55 + 0.45 * math.sin(phase * 1.9 + i * 2.1)
        ellipse(c, cx + math.cos(an) * R * d, cy + math.sin(an) * R * d, size * r.uniform(0.6, 1.3), size * r.uniform(0.35, 0.7), r.uniform(0, 3))
        c.set_source_rgba(*GLINT[i % 3][:3], a * tw)
        c.fill()


# ================================================================ eye
def _eye(c, st, x, y, r, open_, look, spots=0.0, tilt=0.0, shut_skin=SKIN):
    """A bulging squid eye: a pale lid ring, a gold-silver iris, a wide dark pupil."""
    c.save()
    c.translate(x, y)
    c.rotate(tilt)
    R = r * 1.30
    ellipse(c, 0, 0, R, R * 0.98)                            # the lid: a soft round bulge in the skin
    g = cairo.RadialGradient(-r * 0.3, -r * 0.6, r * 0.2, 0, 0, R)
    g.add_color_stop_rgba(0, *shut_skin.light[:3], 1)
    g.add_color_stop_rgba(0.75, *mix(shut_skin.light, shut_skin.base, 0.55)[:3], 1)
    g.add_color_stop_rgba(1, *shut_skin.base[:3], 1)
    c.set_source(g)
    c.fill()
    c.save()
    ellipse(c, 0, 0, R, R * 0.98)
    c.clip()
    for i in range(26):                                      # fine spots on the lid
        a = i / 26 * TAU + 0.13 * (i % 3)
        d = R * (0.90 if i % 2 else 0.985)
        _spot(c, math.cos(a) * d, math.sin(a) * d, r * 0.062 * (1 + 0.4 * spots), 0.75, a, RED if i % 3 else BROWN, 0.8)
    if open_ < 0.6:
        for i in range(34):
            a, d = i * 2.4, r * 0.98 * math.sqrt((i + 0.5) / 34)
            if abs(math.sin(a) * d) > r * 0.12:
                _spot(c, math.cos(a) * d, math.sin(a) * d, r * 0.060, 0.9, a, RED if i % 3 else GOLD, 0.65)
    c.restore()
    _line(c, [(math.cos(a) * R, math.sin(a) * R * 0.98) for a in (math.pi * (0.92 + 1.16 * i / 30) for i in range(31))], max(1.6, r * 0.05), hexc("#3a1a0d"), 0.55)
    if open_ < 0.12:
        _taper(c, [(r * (2 * i / 16 - 1), r * 0.34 * math.sin(math.pi * i / 16)) for i in range(17)], max(3.0, r * 0.17), hexc("#2c120a"), 1)
        c.restore()
        return
    top, bot = r * min(1, open_) * 0.90, r * min(1, 0.12 + 0.88 * open_)

    def slit(cc):
        cc.save()
        cc.scale(1, top / r)
        cc.arc(0, 0, r, math.pi, TAU)
        cc.restore()
        cc.save()
        cc.scale(1, bot / r)
        cc.arc(0, 0, r, 0, math.pi)
        cc.restore()
        cc.close_path()
    c.save()
    slit(c)
    c.clip()
    g = cairo.RadialGradient(0, 0, r * 0.45, 0, 0, r)
    g.add_color_stop_rgba(0, *hexc("#6e4216"))
    g.add_color_stop_rgba(0.55, *hexc("#b97a26"))
    g.add_color_stop_rgba(0.82, *hexc("#efc46a"))
    g.add_color_stop_rgba(1, *hexc("#a8763a"))
    c.set_source(g)
    c.paint()
    for i in range(40):                                      # fine rays in the iris
        a = i / 40 * TAU
        _line(c, [(math.cos(a) * r * 0.74, math.sin(a) * r * 0.74), (math.cos(a) * r * 0.97, math.sin(a) * r * 0.97)], 1.1, hexc("#9a6a22") if i % 2 else (1, 1, 0.9), 0.35)
    _radial(c, -r * 0.2, r * 0.85, r * 0.8, [(0, GLINT[0], 0.65), (1, GLINT[0], 0)])
    lx, ly = look[0] * r * 0.13, look[1] * r * 0.11
    kx, ky = (0.74, 0.30) if st.realistic else (0.81, 0.80)
    ellipse(c, lx, ly, r * kx, r * ky)
    g = cairo.RadialGradient(lx, ly + r * 0.5, 0, lx, ly, r * 0.8)
    g.add_color_stop_rgba(0, *hexc("#2b3f57"))
    g.add_color_stop_rgba(0.7, *hexc("#10131f"))
    g.add_color_stop_rgba(1, *hexc("#0a0910"))
    c.set_source(g)
    c.fill()
    g = cairo.LinearGradient(0, -top, 0, -top + r * 0.5)     # the lid's shadow on the eye
    g.add_color_stop_rgba(0, 0.1, 0.03, 0.0, 0.55)
    g.add_color_stop_rgba(1, 0.1, 0.03, 0.0, 0)
    c.set_source(g)
    c.paint()
    if not st.realistic:
        ellipse(c, lx - r * 0.27, ly - r * 0.29 * min(1, open_), r * 0.22, r * 0.24 * min(1, open_ + 0.1), -0.4)
        c.set_source_rgba(1, 1, 1, 0.97)
        c.fill()
        c.arc(lx + r * 0.28, ly + r * 0.30, r * 0.095, 0, TAU)
        c.set_source_rgba(1, 1, 1, 0.8)
        c.fill()
    c.restore()
    slit(c)
    c.set_source_rgba(*hexc("#2c120a")[:3], 0.95)
    c.set_line_width(max(1.8, r * 0.065))
    c.stroke()
    _taper(c, [(r * 1.02 * math.cos(a), top * 1.02 * math.sin(a)) for a in (math.pi * (1.04 + 0.92 * i / 18) for i in range(19))], r * 0.15, hexc("#2c120a"), 1)
    c.restore()


# ================================================================ side view
MANTLE = [(-204, 2), (-194, -44), (-160, -80), (-110, -99), (-52, -102), (0, -93), (36, -78), (48, -20), (40, 40), (22, 68), (-20, 86),
          (-76, 95), (-132, 86), (-176, 56)]
HEAD = [(14, -84), (44, -90), (78, -92), (110, -78), (130, -50), (139, -14), (134, 18), (114, 44), (80, 57), (40, 58), (10, 40), (0, -20)]
ARM_ROOT = [(116, -42), (124, -18), (120, 8), (104, 30)]        # pairs 1 (back) .. 4 (belly), near side
ARM_W = [17, 19, 19, 17]
ARM_L = [146, 158, 156, 142]
# angle of each arm at its root, middle and tip
POSES = {
    "swim": [(0.06, 0.42, 0.40), (0.06, 0.28, 0.30), (0.05, 0.12, 0.16), (-0.02, -0.02, 0.04)],
    "hunt": [(-0.50, -0.30, 0.62), (-0.18, -0.10, 0.45), (0.26, 0.22, -0.28), (0.60, 0.42, -0.45)],
    "rest": [(0.40, 1.05, 0.75), (0.45, 1.05, 0.50), (0.55, 1.10, 0.30), (0.70, 1.20, 0.30)],
    "curl": [(-0.30, -0.45, -2.10), (-0.05, -0.10, -1.30), (0.18, 0.45, 1.70), (0.45, 0.80, 2.60)],
}


def _pose(arms):
    if isinstance(arms, str):
        return POSES[arms]
    a, b, k = arms
    return [tuple(lerp(p, q, k) for p, q in zip(u, v)) for u, v in zip(POSES[a], POSES[b])]


def _arm(root, angs, L, phase, i, wave=0.15, n=22):
    pts = [root]
    for j in range(n):
        u = (j + 0.5) / n
        a = lerp(angs[0], angs[1], ease(u * 2)) if u < 0.5 else lerp(angs[1], angs[2], ease(u * 2 - 1))
        a += wave * u * math.sin(phase * 2.6 - 3.2 * u + i * 0.5)
        pts.append((pts[-1][0] + math.cos(a) * L / n, pts[-1][1] + math.sin(a) * L / n))
    return pts


def _arm_w(w):
    return lambda u: w * (1 - 0.80 * u ** 1.15) * (1 + 0.10 * math.sin(math.pi * u))


def _shade_arm(c, pts, w, off, wd, col, a):
    """One soft band along an arm, off = where across it (-1..1), wd = how wide."""
    n, nm = len(pts), _normals(pts)
    q = [(p[0] + m[0] * w(i / (n - 1)) * off, p[1] + m[1] * w(i / (n - 1)) * off) for i, (p, m) in enumerate(zip(pts, nm))]
    for k in (1.0, 0.8, 0.6, 0.4, 0.2):
        _poly(_band(q, lambda u: max(0.2, w(u) * wd * k)))(c)
        c.set_source_rgba(col[0], col[1], col[2], a / 3.6)
        c.fill()


def _suckers(c, pts, w, side, a=1.0, u0=0.16):
    """Two rows of pale suckers along the inside edge."""
    n, nm = len(pts), _normals(pts)
    k = int(13)
    for i in range(k):
        u = lerp(u0, 0.95, i / (k - 1))
        j = min(n - 1, int(u * (n - 1)))
        ww = _arm_w(w)(u)
        for row in (0.58, 0.16):
            x, y = pts[j][0] + nm[j][0] * ww * row * side, pts[j][1] + nm[j][1] * ww * row * side
            r = max(1.1, ww * 0.27)
            c.arc(x, y, r, 0, TAU)
            c.set_source_rgba(*hexc("#fff3e4")[:3], 0.95 * a)
            c.fill_preserve()
            c.set_source_rgba(*hexc("#8a4128")[:3], 0.75 * a)
            c.set_line_width(max(0.8, r * 0.3))
            c.stroke()
            c.arc(x, y, r * 0.35, 0, TAU)
            c.set_source_rgba(*hexc("#b06a4c")[:3], 0.8 * a)
            c.fill()


def _arm_spots(c, pts, w, phase, spots, seed, dim=0.0):
    r, n, nm = rng(seed), len(pts), _normals(pts)
    for i in range(26):
        u = (i + r.random()) / 26
        j = min(n - 1, int(u * (n - 1)))
        ww = _arm_w(w)(u)
        v = (-0.55, 0.05, 0.6)[i % 3] + r.uniform(-0.15, 0.15)
        q = max(1.0, ww * 0.21 * r.uniform(0.75, 1.3)) * _swell(phase, i, spots)
        col = _spot_col(r.random())
        _spot(c, pts[j][0] + nm[j][0] * ww * v, pts[j][1] + nm[j][1] * ww * v, q, 0.8, math.atan2(nm[j][1], nm[j][0]), mix(col, DARK, dim), 0.8)


def _fin(c, st, root, H, flap, phase, near, spots, seed, dim=0.0, lift=0.0, alpha=1.0):
    """A round paddle hinged on the flank. A wave runs from its front edge to its back edge, the rim lagging the root."""
    (x0, y0), (x1, y1) = root
    mx, my, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2

    def at(k, rho):
        """k = -1 front end .. 1 back end of the paddle, rho = 0 root .. 1 rim."""
        u = (k + 1) / 2
        th = lift + flap * 1.05 * math.sin(phase * 5.2 - 1.5 * u - 0.9 * rho) + 0.10 * math.sin(phase * 2.1 - 2 * u)
        out = H * rho * math.sqrt(max(0.0, 1 - (k * 0.985) ** 2)) ** 0.85
        wide = lerp(0.80, 1.16, rho)
        bx, by = mx + hx * k * wide, my + hy * k * wide - 6 * (1 - k * k) * (1 - rho)
        side = 0.50 if near else -0.34                       # the paddle comes towards us (a little down) or goes away (a little up)
        return bx - out * 0.16 * math.cos(th) - out * 0.06, by + out * (side * math.cos(th) - math.sin(th))
    ks = [math.sin(math.pi * (i / 40 - 0.5)) for i in range(41)]
    rim = [at(k, 1.0) for k in ks]
    base = [at(k, 0.0) for k in ks]
    shape = _poly(rim + base[::-1])
    pal = FIN
    c.push_group()
    shape(c)
    ux, uy = (rim[20][0] - base[20][0]), (rim[20][1] - base[20][1])
    g = cairo.LinearGradient(base[20][0], base[20][1], base[20][0] + ux, base[20][1] + uy)
    g.add_color_stop_rgba(0, *mix(SKIN.base, DARK, 0.10 + dim)[:3], 0.96)
    g.add_color_stop_rgba(0.35, *mix(pal.dark, pal.base, 0.55 - dim)[:3], 0.86)
    g.add_color_stop_rgba(0.75, *mix(pal.base, pal.dark, dim)[:3], 0.66)
    g.add_color_stop_rgba(1, *mix(pal.light, pal.dark, dim)[:3], 0.74)
    c.set_source(g)
    c.fill()
    c.save()
    shape(c)
    c.clip()
    for i in range(1, 22):                                   # fine muscle lines, root to rim
        k = -1 + 2 * i / 22
        _line(c, [at(k, q / 6) for q in range(7)], 1.3, pal.dark if i % 2 else pal.light, 0.42)
    r = rng(seed)
    for i in range(54):                                      # spots only on the inner half
        k, rho = r.uniform(-0.92, 0.92), r.random() ** 1.5 * 0.66
        px, py = at(k, rho)
        _spot(c, px, py, lerp(4.8, 1.8, rho / 0.66) * _swell(phase, i, spots), 0.8, 0, mix(_spot_col(r.random()), DARK, dim), lerp(0.85, 0.45, rho / 0.66))
    _line(c, rim, 9, (1, 1, 1), 0.28)                        # the clear rim catches the light
    c.restore()
    _poly(_band(rim, lambda u: 1.5 + 0.45 * math.sin(9 * u)))(c)
    c.set_source_rgba(*hexc("#3a1a0d")[:3], 0.85)
    c.fill()
    if near:
        _taper(c, base, 5, DARK, 0.45)
    c.pop_group_to_source()
    c.paint_with_alpha(0.97 * alpha)


def _funnel(c, st, pulse, phase, H):
    w = 12.5 + 5 * pulse + 1.0 * math.sin(phase * 2.2)
    pts = _smooth([H((14, 52)), H((34, 70)), H((54, 78)), H(FUNNEL)], n=6)
    pth = _poly(_band(pts, lambda u: w * lerp(1.15, 0.72, u)))
    pth(c)
    c.set_source_rgba(*mix(SKIN.light, SKIN.base, 0.35))
    c.fill()
    st.silhouette(c, [pth], Palette("#f3d4b8", "#fff4e6", "#cf9670", "#5e2a14"), *pts[len(pts) // 2], 26, seed=2907)
    (x1, y1), (nx, ny) = pts[-1], _normals(pts)[-1]
    ellipse(c, x1 + 3, y1 + 1, w * 0.26, w * 0.60, math.atan2(-nx, ny))
    c.set_source_rgba(*hexc("#6e3320")[:3], 0.85)
    c.fill()


def _tentacles(c, st, reach, aim, phase, root):
    """Two thin stalks with a swollen, sucker-covered end. Returns the tips."""
    tips = []
    L = 320 * reach
    for i, off in ((1, -12), (0, 4)):                        # far one first
        a = aim + (-0.055 if i else 0.045)
        pts = []
        for j in range(25):
            u = j / 24
            sag = 14 * math.sin(math.pi * u) * (1 if i else -0.4) * reach
            px, py = rot_pt(L * u, off + sag + 4 * (1 - reach) * math.sin(phase * 3 + 5 * u), a)
            pts.append((root[0] + px, root[1] + py))
        dim = 0.18 * i
        pal = Palette(mix(hexc("#f1b793"), DARK, dim), mix(SKIN.light, DARK, dim), mix(hexc("#c27a58"), DARK, dim), SKIN.line)
        thin = 6.4 - 1.6 * reach
        f = min(0.34, 62 / max(L, 1))                        # the swollen end

        def width(u, thin=thin, f=f):
            k = clamp((u - (1 - f)) / f)
            return thin + 9.5 * math.sin(math.pi * min(1, k * 0.94) ** 0.8) * min(1, reach * 1.8) - 2.5 * k
        pth = _poly(_band(pts, width))
        pth(c)
        c.set_source_rgba(*pal.base)
        c.fill()
        st.silhouette(c, [pth], pal, *pts[14], 34, seed=2920 + i)
        nm = _normals(pts)
        for j in range(22):                                  # sparse spots along the stalk
            u = 0.06 + (1 - f - 0.08) * j / 21
            q = pts[int(u * 24)]
            _spot(c, q[0], q[1] + (-1.5 if j % 2 else 1.5), 1.9, 0.9, 0, RED, 0.6)
        for j in range(13):
            u = lerp(1 - f * 0.92, 0.985, j / 12)
            k = u * 24
            m = min(23, int(k))
            x, y = lerp(pts[m][0], pts[m + 1][0], k - m), lerp(pts[m][1], pts[m + 1][1], k - m)
            for row in (0.15, 0.62):
                r = max(1.2, width(u) * 0.20)
                c.arc(x + nm[m][0] * width(u) * row, y + nm[m][1] * width(u) * row, r, 0, TAU)
                c.set_source_rgba(*hexc("#fff3e4")[:3], 1)
                c.fill_preserve()
                c.set_source_rgba(*hexc("#8a4128")[:3], 0.8)
                c.set_line_width(0.9)
                c.stroke()
        tips.append(pts[-1])
    return ((tips[0][0] + tips[1][0]) / 2, (tips[0][1] + tips[1][1]) / 2)


TENT_ROOT = (150, 8)


def _build(baby):
    return dict(m=0.84, mh=0.92, h=1.10, arm=0.52, aw=0.86, eye=41.0, n=84, big=1.75, hn=34) if baby else \
        dict(m=1.0, mh=1.0, h=1.0, arm=1.0, aw=1.0, eye=35.5, n=620, big=1.0, hn=230)


def _maps(b, phase, pulse):
    br = 0.012 * math.sin(phase * 1.9)

    def M(p):                                                # body: hinged at the neck, squeezes and fills
        kx, ky = b["m"] * (1 + 0.05 * pulse), b["mh"] * (1 - 0.13 * pulse + br)
        back = clamp((30 - p[0]) / 120)
        return 30 + (p[0] - 30) * kx, p[1] * lerp(1.0 if b["mh"] == 1 else 0.97, ky, ease(back))

    def Hd(p):
        return 60 + (p[0] - 60) * b["h"], -10 + (p[1] + 10) * b["h"]
    return M, Hd


def _inv(x, y, s, p, ang, dir):
    px, py = rot_pt(p[0], p[1], ang)
    return x + dir * px * s, y + py * s


def to_world(x, y, s, p, ang=0.0, dir=1, baby=False):
    """World position of a side-view point (EYE, POCKET, FUNNEL, ...)."""
    M, Hd = _maps(_build(baby), 0.0, 0.0)
    q = Hd(p) if p[0] > 34 else M(p)
    return _inv(x, y, s, q, ang, dir)


def pocket_world(x, y, s, q=(0, 0), ang=0.0, dir=1, baby=False):
    M, _ = _maps(_build(baby), 0.0, 0.0)
    px, py = M(POCKET)
    return _inv(x, y, s, (px + q[0] * POCKET_K, py + q[1] * POCKET_K), ang, dir)


def tip_world(x, y, s, reach=1.0, aim=0.06, ang=0.0, dir=1):
    px, py = rot_pt(320 * reach, -6, aim - 0.005)
    return _inv(x, y, s, (TENT_ROOT[0] + px, TENT_ROOT[1] + py), ang, dir)


def draw(c, st, x, y, s=1.0, ang=0.0, dir=1, phase=0.0, flap=0.7, pulse=0.0, arms="swim", reach=0.0, aim=0.06, hold=None, eye=1.0, look=(0.15, 0.1),
         spots=0.0, glow=0.0, rays=True, xray=0.0, inside=None, ink=0.0, baby=False, happy=0.6, alpha=1.0):
    b = _build(baby)
    M, Hd = _maps(b, phase, pulse)
    pose = _pose(arms)
    c.save()
    c.translate(x, y)
    c.scale(dir, 1)
    c.rotate(ang)
    c.scale(s, s)
    px, py = M(POCKET)
    shine = glow * (1 - 0.92 * ink)
    if rays and shine > 0:
        _light_below(c, px, M(BELLY)[1] - 14, shine * alpha)
    c.rectangle(-290, -300, 610 if reach <= 0.02 else 1100, 600)  # only her own box is composited: much faster
    c.clip()
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)

    mantle = [M(p) for p in _smooth(MANTLE, closed=True)]
    head = [Hd(p) for p in _smooth(HEAD, closed=True)]
    SHOW = {"swim": 0.0, "rest": 0.0, "hunt": 1.0, "curl": 1.0}           # how much of the sucker side can be seen
    curled = SHOW[arms] if isinstance(arms, str) else lerp(SHOW[arms[0]], SHOW[arms[1]], clamp(arms[2]))
    near, far = [], []
    for i in range(4):
        root = Hd(ARM_ROOT[i])
        back = (root[0] - 26, root[1] + (6 - 4 * i))         # the root is buried in the head: no joint shows
        near.append([back] + _arm(root, pose[i], ARM_L[i] * b["arm"], phase, i))
        fr = Hd((ARM_ROOT[i][0] + 10, ARM_ROOT[i][1] - 11 + 3 * i))
        a = tuple(q - (0.12 - 0.05 * i) for q in pose[i])
        far.append(_arm(fr, a, ARM_L[i] * b["arm"] * 0.95, phase + 0.5, i))
    W = [w * b["aw"] for w in ARM_W]

    # ---- behind the body
    k = b["m"]
    _fin(c, st, (M((-52, -74)), M((-154, -56))), 84 * k, flap, phase - 0.10, False, spots, 2931, 0.16, lift=0.30)
    for i in range(4):
        pth = _poly(_band(far[i], _arm_w(W[i] * 0.92)))
        pth(c)
        c.set_source_rgba(*FAR.base)
        c.fill()
        st.silhouette(c, [pth], FAR, *far[i][10], 50, seed=2940 + i)
        _arm_spots(c, far[i], W[i] * 0.9, phase, spots, 2950 + i, 0.25)
        if curled:
            _suckers(c, far[i], W[i] * 0.9, 1 if i < 2 else -1, 0.85 * curled)
    fx, fy = Hd((100, -66))                                   # the far eye bulges up behind the head
    ellipse(c, fx, fy, 27 * b["h"], 25 * b["h"])
    c.set_source_rgba(*FAR.base)
    c.fill()
    st.silhouette(c, [lambda cc: ellipse(cc, fx, fy, 27 * b["h"], 25 * b["h"])], FAR, fx, fy, 30, seed=2946)
    for i in range(9):
        _spot(c, fx - 18 + 4.6 * i, fy - 15 + 6 * (i % 3) - 4 * math.sin(i * 0.35), 3.0, 0.8, 0, mix(RED, DARK, 0.2), 0.8)
    _funnel(c, st, pulse, phase, Hd)
    tent = Hd(TENT_ROOT)
    tip = None
    if reach > 0.02:
        tip = _tentacles(c, st, reach, aim, phase, tent)
        if hold:
            c.save()
            c.translate(*tip)
            hold(c)
            c.restore()

    # ---- one silhouette: body, head and the four near arms
    arm_paths = [_poly(_band(a, _arm_w(W[i]))) for i, a in enumerate(near)]
    parts = [_poly(mantle), _poly(head)] + arm_paths
    for p in parts:
        p(c)
        c.set_source_rgba(*SKIN.base)
        c.fill()
    st.silhouette(c, parts, SKIN, 0, 0, 62, seed=2900)
    mc = M((-76, -4))
    hc = Hd((72, -16))
    ecx, ecy = Hd(EYE)

    def skin():
        g = cairo.LinearGradient(0, -100, 0, 100)            # warm back, pale pearly belly
        for o, col, a in ((0, "#dd8c46", 0.92), (0.30, "#eaa96c", 0.86), (0.62, "#f6d3b0", 0.86), (1, "#fbeadf", 0.92)):
            g.add_color_stop_rgba(o, *hexc(col)[:3], a)
        c.set_source(g)
        c.paint()
        for i in (3, 2, 1, 0):                               # arms, each rounded by its own light and shade
            q = near[i]
            c.save()
            arm_paths[i](c)
            c.clip()
            c.set_source_rgba(*mix(hexc("#e7a063"), hexc("#f3cda8"), i / 3)[:3], 1)
            c.paint()
            for off, col, a, wd in ((0.85, hexc("#8e4420"), 0.45, 0.62), (-0.35, (1, 0.95, 0.85), 0.42, 0.36)):
                _shade_arm(c, q, _arm_w(W[i]), off, wd, col, a)
            _arm_spots(c, q, W[i], phase, spots, 2960 + i)
            if curled:
                _suckers(c, q, W[i], 1 if i < 2 else -1, curled)
            c.restore()
        # head and body lie over the arm roots and fade into them
        for cx, cy in (hc,):
            c.save()
            parts[1](c)
            c.clip()
            x0, x1 = Hd((100, 0))[0], Hd((138, 0))[0]
            g = cairo.LinearGradient(x0, 0, x1, 0)
            g.add_color_stop_rgba(0, 1, 1, 1, 1)
            g.add_color_stop_rgba(1, 1, 1, 1, 0)
            c.push_group()
            g2 = cairo.LinearGradient(0, cy - 76, 0, cy + 76)
            for o, col in ((0, "#dd8c46"), (0.40, "#efb680"), (1, "#f8dfc8")):
                g2.add_color_stop_rgba(o, *hexc(col)[:3], 1)
            c.set_source(g2)
            c.paint()
            _ball_spots(c, head, hc, b["hn"], 4.3 * b["h"], phase, spots, 2971, lambda X, Y: lerp(1.0, 0.35, clamp((Y + 20) / 70)), b["big"] ** 0.7)
            c.pop_group_to_source()
            c.mask(g)
            c.restore()
        # the body, its free rim underneath
        c.save()
        parts[0](c)
        c.clip()
        g = cairo.LinearGradient(0, M((0, -102))[1], 0, M((0, 95))[1])
        for o, col in ((0, "#d98440"), (0.22, "#e7a263"), (0.55, "#f4cda6"), (0.80, "#fae3d4"), (1, "#efd2cf")):
            g.add_color_stop_rgba(o, *hexc(col)[:3], 1)
        c.push_group()
        c.set_source(g)
        c.paint()
        _radial(c, *M((-104, -52)), 92, [(0, (1, 0.97, 0.88), 0.50), (0.5, (1, 0.95, 0.82), 0.20), (1, (1, 0.95, 0.8), 0)])
        _radial(c, *M((-128, 30)), 70, [(0, GLINT[0], 0.26), (1, GLINT[0], 0)])
        _radial(c, *M((-20, 8)), 60, [(0, GLINT[1], 0.25), (1, GLINT[1], 0)])
        _ball_spots(c, mantle, mc, b["n"], 4.9, phase, spots, 2970, lambda X, Y: lerp(1.0, 0.16, ease(clamp((Y + 10) / 88))), b["big"])
        _glints(c, mantle, mc, 46 if not baby else 14, phase, 2975)
        g = cairo.RadialGradient(mc[0] - 14, mc[1] - 22, 70, mc[0], mc[1], 136)  # the far side turns into shade
        g.add_color_stop_rgba(0, 0.36, 0.10, 0.06, 0)
        g.add_color_stop_rgba(0.72, 0.36, 0.10, 0.06, 0.03)
        g.add_color_stop_rgba(1, 0.36, 0.10, 0.06, 0.40)
        c.set_source(g)
        c.paint()
        c.pop_group_to_source()
        g = cairo.LinearGradient(M((24, 0))[0], 0, M((44, 0))[0], 0)  # on the back the skin runs on into the head
        g.add_color_stop_rgba(0, 1, 1, 1, 1)
        g.add_color_stop_rgba(1, 1, 1, 1, 0)
        c.mask(g)
        c.restore()
    _masked(c, parts, skin)
    if baby:                                                 # hatchlings are half see-through
        _masked(c, parts[:1], lambda: _radial(c, *M((-60, 20)), 120, [(0, (0.80, 0.93, 0.96), 0.30), (1, (0.8, 0.93, 0.96), 0.08)]))

    # ---- belly light and the see-through window
    if glow > 0 and xray < 1:
        def belly():
            _radial(c, px, py + 16, 128, [(0, (0.86, 1, 0.97), 0.95 * shine), (0.35, GLOW, 0.72 * shine), (1, GLOW, 0)])
        c.push_group()
        _masked(c, parts[:2], belly)
        c.pop_group_to_source()
        c.paint_with_alpha(1 - 0.7 * xray)
    if xray > 0:
        c.push_group()

        def window():
            g = cairo.RadialGradient(px, py - 4, 44, px, py - 4, 84)
            g.add_color_stop_rgba(0, *hexc("#8f4a4a")[:3], 0.94)
            g.add_color_stop_rgba(0.70, *hexc("#b56a5c")[:3], 0.80)
            g.add_color_stop_rgba(1, *hexc("#e0a184")[:3], 0)
            c.set_source(g)
            c.paint()
        _masked(c, parts[:1], window)
        draw_pocket(c, st, px, py, POCKET_K, glow=glow, ink=ink, inside=inside, rays=False, phase=phase)
        c.pop_group_to_source()
        c.paint_with_alpha(xray)

    # ---- lines that sit on top: the free rim of the body, folds between the arms
    rim = _smooth([M((34, -34)), M((45, 0)), M((40, 38)), M((22, 66))], n=8)
    c.push_group()
    for wd, q0 in ((14, 7), (11, 5.5), (8, 4), (5, 2.5)):     # the rim's shadow on the neck
        _taper(c, [(q[0] + q0, q[1]) for q in rim[:-3]], wd, hexc("#8c3f1e"), 0.11)
    _taper(c, rim, 5.0, hexc("#3a1a0d"), 0.85)
    c.pop_group_to_source()
    c.paint()
    for i in range(3):
        nm = _normals(near[i])
        e = [(p[0] + m[0] * _arm_w(W[i])(j / 22), p[1] + m[1] * _arm_w(W[i])(j / 22)) for j, (p, m) in enumerate(zip(near[i], nm))]
        seg = e[3:]
        _poly(_band(seg, lambda u: 0.15 + 1.15 * ease(u * 5)))(c)  # ink between the arms, growing out of the head
        c.set_source_rgba(*hexc("#3a1a0d")[:3], 0.85)
        c.fill()
    _fin(c, st, (M((-58, -34)), M((-166, -30))), 88 * k, flap, phase, True, spots, 2930, 0.0, lift=0.12, alpha=1 - 0.72 * xray)   # she is see-through there

    # ---- face
    if st.faces:
        cr = _smooth([Hd((99, 30)), Hd((108, 33 + 3 * happy)), Hd((118, 30 + 2 * happy)), Hd((125, 21))], n=6)
        _taper(c, cr, 3.6, hexc("#5a2413"), 0.80)
        q = Hd((80, 24))
        _masked(c, parts[:2], lambda: _radial(c, q[0], q[1] + 4, 20 * b["h"], [(0, (1.0, 0.45, 0.42), 0.50), (0.5, (1, 0.45, 0.42), 0.25), (1, (1, 0.45, 0.42), 0)]))
    _eye(c, st, ecx, ecy, b["eye"], eye, look, spots, tilt=0.05)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


_BEAM = []


def _light_below(c, x, y, a, h=300, w0=44, w1=170):
    """Soft blue-green light falling from the belly: no hard edge (made once, with a little noise so it never bands)."""
    if not _BEAM:
        n = 360
        v = (np.arange(n) + 0.5)[:, None] / n
        u = np.abs((np.arange(n) + 0.5)[None, :] / n - 0.5) * 2
        half = w0 / w1 + (1 - w0 / w1) * v
        e = np.clip(u / half, 0, 1)
        al = 0.62 * (1 - e * e * (3 - 2 * e)) * (1 - v) ** 1.7 * np.clip(v / 0.02, 0, 1)
        al = np.clip(al * 255 + np.random.default_rng(29).uniform(-0.5, 0.5, al.shape), 0, 255)
        buf = np.zeros((n, n, 4), np.uint8)
        for k, q in enumerate((GLOW[2], GLOW[1], GLOW[0], 1.0)):
            buf[..., k] = np.round(al * q)
        _BEAM.append((cairo.ImageSurface.create_for_data(bytearray(buf.tobytes()), cairo.FORMAT_ARGB32, n, n, n * 4), n))
    surf, n = _BEAM[0]
    c.save()
    c.translate(x - w1, y)
    c.scale(2 * w1 / n, h / n)
    c.set_source_surface(surf, 0, 0)
    c.paint_with_alpha(clamp(a))
    c.restore()


# ================================================================ the light pocket
CHAMBER = [(-92, 8), (-88, -34), (-66, -64), (-30, -77), (6, -80), (42, -74), (72, -58), (89, -30), (92, 8), (80, 40), (46, 58), (0, 63), (-46, 58), (-80, 40)]


def draw_pocket(c, st, x, y, s=1.0, glow=0.0, ink=0.0, inside=None, rays=True, phase=0.0, alpha=1.0):
    """The light pocket cut open: ink all round, a silvery mirror above, a room for the bacteria, a clear lens below."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    shine = glow * (1 - 0.94 * ease(ink))
    if rays and shine > 0:
        _light_below(c, 0, 84, shine * alpha, h=330, w0=84, w1=240)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    INKP = Palette("#3c2b45", "#6b5577", "#22172a", "#150d1b")
    sac = _smooth([(-128, 34), (-137, -22), (-120, -80), (-74, -122), (-18, -139), (40, -137), (92, -114), (128, -72), (138, -18), (128, 34), (108, 58), (94, 36),
                   (60, 0), (0, -20), (-60, 0), (-94, 36), (-108, 58)], closed=True)
    _poly(sac)(c)
    c.set_source_rgba(*INKP.base)
    c.fill()
    st.silhouette(c, [_poly(sac)], INKP, 0, -20, 62, seed=2981)
    c.save()
    _poly(sac)(c)
    c.clip()
    _radial(c, -54, -112, 92, [(0, INKP.light, 0.75), (1, INKP.light, 0)])
    for i in range(7):                                       # ink swirling slowly in its bag
        a = -2.75 + 0.36 * i + 0.06 * math.sin(phase + i)
        d = 6 * math.sin(phase * 0.8 + 2.1 * i)
        q = [(math.cos(a + 0.030 * j) * (116 + d + 0.7 * j), -6 + math.sin(a + 0.030 * j) * (114 + d + 0.7 * j)) for j in range(13)]
        _taper(c, q, 8, INKP.dark, 0.45)
    c.restore()
    wall = _smooth([(p[0] * 1.25, p[1] * 1.22 - 2) for p in CHAMBER], closed=True)       # the mirror, thick at the top
    c.save()
    c.rectangle(-200, -200, 400, 236)
    c.clip()
    g = cairo.LinearGradient(-110, -80, 110, 20)
    for o, col in ((0, "#9fb2be"), (0.22, "#f4fbff"), (0.42, "#cfd9de"), (0.6, "#fff6d8"), (0.8, "#e8f4fa"), (1, "#93a6b3")):
        g.add_color_stop_rgba(o, *hexc(col))
    _poly(wall)(c)
    c.set_source(g)
    c.fill()
    for k in (1.20, 1.16):
        q = _smooth([(p[0] * k, p[1] * (k - 0.02) - 1.5) for p in CHAMBER], closed=True)
        _line(c, q + q[:1], 1.4, hexc("#7d8b98"), 0.55)
    _line(c, wall + wall[:1], 2.8, hexc("#22172a"), 0.85)
    c.restore()
    lens = _smooth([(-100, 34), (-58, 58), (0, 66), (58, 58), (100, 34), (97, 62), (62, 92), (0, 104), (-62, 92), (-97, 62)], closed=True)
    _poly(lens)(c)
    g = cairo.LinearGradient(0, 40, 0, 104)
    g.add_color_stop_rgba(0, *mix(hexc("#86aebf"), hexc("#b9fff0"), shine)[:3], 0.95)
    g.add_color_stop_rgba(1, *mix(hexc("#cfe4ec"), hexc("#effffa"), shine)[:3], 0.95)
    c.set_source(g)
    c.fill()
    _line(c, lens + lens[:1], 2.8, hexc("#2c3d4a"), 0.85)
    _taper(c, _smooth([(-72, 72), (-44, 84), (-8, 90)]), 6, (1, 1, 1), 0.8)
    skin = _smooth([(p[0] * 1.11, p[1] * 1.09) for p in CHAMBER], closed=True)            # soft living wall, rosy
    _poly(skin)(c)
    c.set_source_rgba(*mix(hexc("#c98383"), hexc("#f0b9a6"), 0.6 * glow))
    c.fill()
    _line(c, skin + skin[:1], 2.2, hexc("#54262c"), 0.75)
    soft = []
    for i in range(96):                                      # its inner edge is gently cushioned
        p0, p1 = CHAMBER[int(i / 96 * 14)], CHAMBER[(int(i / 96 * 14) + 1) % 14]
        f = i / 96 * 14 % 1
        k = 1.0 - 0.045 * abs(math.sin(i / 96 * math.pi * 11 + 0.15 * math.sin(phase * 1.3)))
        soft.append((lerp(p0[0], p1[0], f) * k, lerp(p0[1], p1[1], f) * k))
    soft = _smooth(soft, closed=True, n=3)
    _poly(soft)(c)
    c.set_source_rgba(*mix(hexc("#17323f"), hexc("#1fa79d"), glow))
    c.fill()
    c.save()
    _poly(soft)(c)
    c.clip()
    _radial(c, 0, 0, 112, [(0, mix(hexc("#2b5666"), hexc("#d8fff6"), glow), 0.95), (0.5, mix(hexc("#234a5a"), GLOW, glow), 0.75), (1, mix(hexc("#17323f"), GLOW, glow), 0)])
    if inside:
        c.save()
        inside(c)
        c.restore()
    c.restore()
    _line(c, soft + soft[:1], 2.6, hexc("#54262c"), 0.85)
    if ink > 0.01:                                           # the ink slides in between the room and the lens, from both sides
        k = ease(ink)
        for sg in (-1, 1):
            e = lerp(78, -9, k)
            w = 2.5 * math.sin(phase * 2.2 + sg)
            f = [(116, 18), (lerp(116, e, 0.45), lerp(26, 46, k)), (e + 9, 55 + w), (e, 71), (e + 10, 88 - w), (lerp(116, e, 0.45), lerp(78, 89, k)), (114, 62), (126, 40)]
            _poly([(sg * p[0], p[1]) for p in _smooth(f, closed=True)])(c)
            fade = ease(ink / 0.22)                          # it soaks out of the bag first, then slides
            c.set_source_rgba(*INKP.base[:3], 0.98 * fade)
            c.fill()
            _taper(c, [(sg * p[0], p[1]) for p in _smooth(f[:7])], 4.4, INKP.line, 0.9 * fade)
            _taper(c, [(sg * (p[0] + 10), p[1] + 8) for p in _smooth(f[:3])], 5.0, INKP.light, 0.6 * k)
    if shine > 0:
        c.set_operator(cairo.OPERATOR_ADD)
        _radial(c, 0, 20, 170, [(0, GLOW, 0.26 * shine), (1, GLOW, 0)])
        c.set_operator(cairo.OPERATOR_OVER)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


# ================================================================ front view, in the sand
F_BODY = [(-118, -70), (-112, -128), (-78, -178), (-28, -200), (28, -200), (78, -178), (112, -128), (118, -70), (104, -20), (50, 4), (-50, 4), (-104, -20)]
F_HEAD = [(-112, -84), (-92, -116), (-58, -120), (-24, -104), (0, -100), (24, -104), (58, -120), (92, -116), (112, -84), (108, -50), (84, -22), (52, -4), (0, 4),
          (-52, -4), (-84, -22), (-108, -50)]
F_EYE = (72, -80)


def _f_arm(i, sg, phase):
    """Arm pair i (0 middle .. 3 outer) of the resting bundle: down, then the tips curl outwards on the sand."""
    x0 = (12, 35, 56, 74)[i]
    root = (sg * x0, (-30, -32, -36, -42)[i])
    a0 = (1.50, 1.38, 1.18, 0.98)[i]
    end = (0.55, 0.30, 0.05, -0.15)[i]
    L = (78, 88, 92, 88)[i]
    pts = [root]
    for j in range(16):
        u = (j + 0.5) / 16
        a = lerp(a0, end, ease((u - 0.25) / 0.75)) - 1.3 * max(0, u - 0.72) * (3.0 + 0.3 * math.sin(phase * 1.6 + i))
        pts.append((pts[-1][0] + sg * math.cos(a) * L / 16, pts[-1][1] + math.sin(a) * L / 16))
    return pts


def _rake(k, sg, phase):
    """The second arm during one stroke, k 0..1: out to the sand at her side, scoop, up and over the head, back."""
    keys = [(0.10, 0.40, 0.10), (0.30, 0.30, -0.75), (-0.35, -0.75, -1.35), (-0.55, -1.35, -3.00), (-0.20, -0.75, -1.9)]
    q = (k % 1.0) * 5
    i = int(q) % 5
    f = ease(q - int(q))
    a = [lerp(u, v, f) for u, v in zip(keys[i], keys[(i + 1) % 5])]
    return [(sg * p[0], p[1]) for p in _arm((74, -52), a, 186, phase, 1, wave=0.05, n=26)]


def _fin_front(c, phase, spots):
    """A fin seen from the front: a thin, clear, wavy paddle. The root is the y axis, it grows towards +x."""
    rim = []
    for j in range(41):
        q = math.sin(math.pi * (j / 40 - 0.5))
        out = 74 * math.sqrt(max(0.0, 1 - q * q)) ** 0.85
        rim.append((out, 46 * q * 1.12 - 0.30 * out + 7 * math.sin(phase * 3.0 - 2.2 * q) * out / 74))
    root = [(-8, -46), (-8, 46)]
    shape = _poly(rim + root[::-1])
    shape(c)
    g = cairo.LinearGradient(0, 0, 76, -20)
    g.add_color_stop_rgba(0, *SKIN.base[:3], 0.95)
    g.add_color_stop_rgba(0.45, *mix(FIN.base, SKIN.base, 0.3)[:3], 0.80)
    g.add_color_stop_rgba(1, *FIN.light[:3], 0.62)
    c.set_source(g)
    c.fill()
    for j in range(3, 38, 2):
        _line(c, [(0, 46 * math.sin(math.pi * (j / 40 - 0.5)) * 0.9), rim[j]], 1.3, FIN.dark if j % 4 == 1 else FIN.light, 0.45)
    r = rng(3081)
    for i in range(34):
        j, rho = r.randrange(5, 36), r.random() ** 1.4 * 0.62
        y0 = 46 * math.sin(math.pi * (j / 40 - 0.5)) * 0.9
        _spot(c, rim[j][0] * rho, lerp(y0, rim[j][1], rho), lerp(4.6, 1.8, rho / 0.62) * _swell(phase, i, spots), 0.8, 0, _spot_col(r.random()), 0.7)
    _poly(_band(rim, lambda u: 1.5 + 0.4 * math.sin(8 * u)))(c)
    c.set_source_rgba(*hexc("#3a1a0d")[:3], 0.85)
    c.fill()


def _crest(top, wide):
    """A heap of sand: x -> y of its upper edge."""
    return lambda x: lerp(36, top, math.exp(-(x / wide) ** 2 * 1.25)) + 3.4 * math.sin(x * 0.045 + 1) + 1.8 * math.sin(x * 0.11)


def _heap(c, f, sand, seed):
    xs = [-300 + 10 * i for i in range(61)]
    top = [(q, f(q)) for q in xs]
    path = _poly(top + [(300, 120), (-300, 120)])
    c.push_group()
    path(c)
    g = cairo.LinearGradient(0, f(0) - 4, 0, f(0) + 110)
    g.add_color_stop_rgba(0, *mix(sand.light, sand.base, 0.35)[:3], 1)
    g.add_color_stop_rgba(0.6, *sand.base[:3], 1)
    c.set_source(g)
    c.fill()
    c.save()
    path(c)
    c.clip()
    r = rng(seed)
    for _ in range(900):
        gx, gy = r.uniform(-300, 300), r.uniform(-90, 110)
        ellipse(c, gx, gy, r.uniform(1.4, 4.4), r.uniform(1.2, 3.2), r.uniform(0, 3))
        c.set_source_rgba(*r.choice((sand.light, sand.dark, sand.dark, hexc("#8d7a5c"), hexc("#fbf3e0")))[:3], 0.55)
        c.fill()
    c.restore()
    _line(c, top, 2.2, sand.line, 0.30)
    for q in range(60):                                      # a broken, grainy top edge
        for m in range(4):
            gx = xs[q] + r.uniform(0, 10)
            ellipse(c, gx, f(gx) + r.uniform(-2.5, 2.5), r.uniform(2, 4.6), r.uniform(1.6, 3.4), r.uniform(0, 3))
            c.set_source_rgba(*r.choice((sand.base, sand.light, sand.light, sand.dark))[:3], 1)
            c.fill()
    heap = c.pop_group()
    c.push_group()                                           # feathered at the sides and below, to sit in any sand floor
    g = cairo.LinearGradient(0, 56, 0, 104)
    g.add_color_stop_rgba(0, 1, 1, 1, 1)
    g.add_color_stop_rgba(1, 1, 1, 1, 0)
    c.set_source(g)
    c.paint()
    c.set_operator(cairo.OPERATOR_DEST_IN)
    g = cairo.LinearGradient(-300, 0, 300, 0)
    for o, al in ((0, 0), (0.2, 1), (0.8, 1), (1, 0)):
        g.add_color_stop_rgba(o, 1, 1, 1, al)
    c.set_source(g)
    c.paint()
    c.set_operator(cairo.OPERATOR_OVER)
    m = c.pop_group()
    c.set_source(heap)
    c.mask(m)


def draw_front(c, st, x, y, s=1.0, cover=0.0, dig=None, phase=0.0, eye=1.0, look=(0.0, 0.0), spots=0.0, sand=SAND, floor=True, happy=0.6, alpha=1.0, lift=0.0, dig_out=0.0):
    """In the sand, seen from the front. lift = how far she has risen out of it (own units; the sand and the line she is cut at stay put),
    dig_out 0..1 = the two raking arms slip down under the sand."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.rectangle(-340, -340, 680, 480)
    c.clip()
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    sink = 62 * ease(cover * 2) + 72 * ease(cover * 2 - 1)
    rise = 64 * ease(cover * 2 - 1)                          # her eyes stay up while the rest of her goes down
    br = 1 + 0.014 * math.sin(phase * 1.9)
    wig = 0.0 if dig is None else 3.0 * math.sin(dig * 9) * (1 - dig_out)
    c.save()
    c.rectangle(-400, -400, 800, 446)                        # what is under the sand stays under it
    c.clip()
    c.translate(wig, sink - lift)

    body = [(p[0] * br, -10 + (p[1] + 10) * br) for p in _smooth(F_BODY, closed=True)]
    head = _smooth(F_HEAD, closed=True)
    arms, W = [], (15, 16, 16, 15)
    for i in range(4):
        for sg in (-1, 1):
            if i == 2 and dig is not None:
                continue
            arms.append((i, sg, _f_arm(i, sg, phase)))
    tuck = ease(cover * 2.2)
    for sg in (-1, 1):                                       # the fins, standing out from her sides and rippling; folded away in the sand
        if tuck < 0.98:
            c.save()
            c.translate(sg * 96, -112)
            c.rotate(sg * (0.10 + 0.5 * tuck))
            c.scale(sg * (1 - 0.8 * tuck), 1)
            _fin_front(c, phase + 0.2 * sg, spots)
            c.restore()
    apaths = [_poly(_band(a, _arm_w(W[i]))) for i, sg, a in arms]
    parts = [_poly(body), _poly(head)] + apaths
    for p in parts:
        p(c)
        c.set_source_rgba(*SKIN.base)
        c.fill()
    st.silhouette(c, parts, SKIN, 0, -80, 62, seed=3000)

    def skin():
        g = cairo.LinearGradient(0, -204, 0, 40)
        for o, col in ((0, "#d98440"), (0.35, "#e8a466"), (0.7, "#f2c497"), (1, "#f8dfc8")):
            g.add_color_stop_rgba(o, *hexc(col)[:3], 1)
        c.set_source(g)
        c.paint()
        c.save()
        parts[0](c)
        c.clip()
        _radial(c, -34, -164, 74, [(0, (1, 0.97, 0.88), 0.45), (1, (1, 0.95, 0.8), 0)])
        _ball_spots(c, body, (0, -100), 300, 6.0, phase, spots, 3010)
        _glints(c, body, (0, -100), 34, phase, 3011)
        g = cairo.RadialGradient(0, -116, 60, 0, -100, 128)
        g.add_color_stop_rgba(0, 0.36, 0.10, 0.06, 0)
        g.add_color_stop_rgba(1, 0.36, 0.10, 0.06, 0.34)
        c.set_source(g)
        c.paint()
        c.restore()
        order = sorted(range(len(arms)), key=lambda q: -arms[q][0])
        for q in order:
            i, sg, a = arms[q]
            c.save()
            apaths[q](c)
            c.clip()
            c.set_source_rgba(*mix(hexc("#eeb27c"), hexc("#e09a5c"), i / 3)[:3], 1)
            c.paint()
            for off, col, al, wd in ((-0.8 * sg, hexc("#8e4420"), 0.42, 0.62), (0.4 * sg, (1, 0.95, 0.85), 0.38, 0.36)):
                _shade_arm(c, a, _arm_w(W[i]), off, wd, col, al)
            _arm_spots(c, a, W[i], phase, spots, 3020 + i + 5 * (sg > 0))
            c.restore()
            edge = _band(a, _arm_w(W[i]))[4:-4]
            _poly(_band(edge, lambda u: 0.1 + 1.1 * ease(min(u, 1 - u) * 5)))(c)
            c.set_source_rgba(*hexc("#3a1a0d")[:3], 0.80)
            c.fill()
        c.save()                                             # the head lies on top and fades into the arms
        parts[1](c)
        c.clip()
        c.push_group()
        g2 = cairo.LinearGradient(0, -120, 0, 4)
        for o, col in ((0, "#e39a58"), (0.45, "#f0bb88"), (1, "#f4cfa8")):
            g2.add_color_stop_rgba(o, *hexc(col)[:3], 1)
        c.set_source(g2)
        c.paint()
        _ball_spots(c, [(112 * math.cos(TAU * j / 60), -56 + 78 * math.sin(TAU * j / 60)) for j in range(60)], (0, -56), 210, 5.4, phase, spots, 3012,
                    lambda X, Y: clamp((Y + 100) / 10))
        _glints(c, head, (0, -66), 16, phase, 3013)
        c.pop_group_to_source()
        g = cairo.LinearGradient(0, -120, 0, -4)
        for o, al in ((0, 0), (0.22, 1), (0.66, 1), (1, 0)):
            g.add_color_stop_rgba(o, 1, 1, 1, al)
        c.mask(g)
        c.restore()
    _masked(c, parts, skin)
    if st.faces:
        _taper(c, _smooth([(-17, -50), (-9, -45 + 3 * happy), (0, -44 + 4 * happy), (9, -45 + 3 * happy), (17, -50)]), 4.0, hexc("#5a2413"), 0.85)
        for sg in (-1, 1):
            c.save()
            parts[1](c)
            c.clip()
            _radial(c, sg * 46, -42, 20, [(0, (1.0, 0.45, 0.42), 0.50), (1, (1, 0.45, 0.42), 0)])
            c.restore()

    r = rng(3030)                                            # sand stuck to her back and head
    nstuck = int(240 * clamp((cover - 0.12) / 0.6))
    if nstuck:
        def stuck():
            for _ in range(nstuck):
                a, d = r.uniform(0, TAU), math.sqrt(r.random())
                gx, gy = 112 * d * math.cos(a), -112 + 88 * d * math.sin(a)
                ellipse(c, gx, gy, r.uniform(2.5, 5.5), r.uniform(2, 4), r.uniform(0, 3))
                c.set_source_rgba(*r.choice((sand.base, sand.light, sand.dark))[:3], 0.95)
                c.fill()
        _masked(c, parts[:2], stuck)
    c.restore()

    def rakers():
        for sg in (-1, 1):
            k = (dig * 0.60 + (0.5 if sg > 0 else 0.0)) % 1.0
            a = [(p[0] + wig, p[1] + sink * lerp(1, 0.45, q / 26)) for q, p in enumerate(_rake(k, sg, phase))]
            pth = _poly(_band(a, _arm_w(17)))
            c.push_group()
            pth(c)
            c.set_source_rgba(*SKIN.base)
            c.fill()
            st.silhouette(c, [pth], SKIN, *a[8], 62, seed=3040)
            c.save()
            pth(c)
            c.clip()
            c.set_source_rgba(*hexc("#eba76c"))
            c.paint()
            _shade_arm(c, a, _arm_w(17), 0.8 * sg, 0.6, hexc("#8e4420"), 0.42)
            _shade_arm(c, a, _arm_w(17), -0.4 * sg, 0.36, (1, 0.95, 0.85), 0.38)
            _arm_spots(c, a, 17, phase, spots, 3041)
            _suckers(c, a, 17, -sg, 1.0, 0.36)
            c.restore()
            c.pop_group_to_source()
            g = cairo.RadialGradient(a[0][0], a[0][1], 12, a[0][0], a[0][1], 34)         # the root melts into her skin
            g.add_color_stop_rgba(0, 1, 1, 1, 0)
            g.add_color_stop_rgba(1, 1, 1, 1, 1)
            c.mask(g)
            rr = rng(3050 + sg)                              # grains carried up, then dropped over her
            lift = clamp((k - 0.24) / 0.12) * (1 - clamp((k - 0.80) / 0.10))
            fall = clamp((k - 0.56) / 0.36)
            for q in range(46):
                u0, j = rr.random(), rr.randrange(15, 27)
                fx = a[j][0] + rr.uniform(-11, 11) - sg * 30 * fall * rr.random()
                fy = a[j][1] + rr.uniform(-12, 10) + 80 * fall * fall * u0
                ellipse(c, fx, fy, rr.uniform(2.2, 4.6), rr.uniform(2, 3.6), rr.uniform(0, 3))
                c.set_source_rgba(*rr.choice((sand.base, sand.light, sand.dark))[:3], lift)
                c.fill()
    ey = F_EYE[1] + sink - rise
    crest = _crest(lerp(36, ey + 25, ease(cover * 2)), 190)
    if floor and cover > 0.5:                                # the sand closes over her back ...
        _heap(c, _crest(lerp(40, -80, ease(cover * 2 - 1)), 168), sand, 3061)
    if dig is not None:
        c.save()
        if floor:                                            # arms go into the sand, they do not lie on it like glass
            xs = [-340 + 20 * i for i in range(35)]
            _poly([(-340, -400), (340, -400)] + [(q, crest(q) + 4) for q in xs[::-1]])(c)
            c.clip()
        c.translate(0, 215 * dig_out)
        rakers()
        c.restore()
    for sg in (-1, 1):                                       # ... and the eyes always look out of it
        _eye(c, st, sg * F_EYE[0] + wig, ey - lift, 32, eye, look, spots, tilt=sg * 0.10)
    if floor:
        _heap(c, crest, sand, 3060)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


# ================================================================ from below
B_MANTLE = [(-206, 0), (-196, -42), (-160, -74), (-100, -87), (-40, -84), (14, -70), (34, -40), (40, 0), (34, 40), (14, 70), (-40, 84), (-100, 87), (-160, 74), (-196, 42)]
B_HEAD = [(6, -52), (40, -70), (72, -82), (102, -74), (118, -50), (126, 0), (118, 50), (102, 74), (72, 82), (40, 70), (6, 52)]


def draw_below(c, st, x, y, s=1.0, ang=0.0, phase=0.0, flap=0.7, glow=0.0, hint=0.12, light="#9fd8ea", dark="#12283d", alpha=1.0):
    """From straight below. glow 0 = a dark shape against the light .. 1 = her belly light has the colour of the water above."""
    lt, dk = hexc(light) if isinstance(light, str) else light, hexc(dark) if isinstance(dark, str) else dark
    k = ease(glow)
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.rectangle(-280, -230, 620, 460)
    c.clip()
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    br = 1 + 0.012 * math.sin(phase * 1.9)
    mantle = [(p[0], p[1] * br) for p in _smooth(B_MANTLE, closed=True)]
    head = _smooth(B_HEAD, closed=True)
    arms = []
    for i in range(4):
        for sg in (-1, 1):
            root = (108 - 7 * i, sg * (9 + 17 * i))
            a0 = (0.02, 0.05, 0.06, 0.04)[i]
            arms.append(_arm(root, (sg * a0, -sg * (0.02 + 0.075 * i), -sg * (0.03 + 0.03 * i)), (164, 178, 172, 156)[i], phase, i + (4 if sg > 0 else 0), wave=0.08))
    ap = [_poly(_band([(a[0][0] - 24, a[0][1])] + a, _arm_w(15))) for a in arms]
    fins, rims = [], []
    for sg in (-1, 1):
        pts, root = [], []
        for j in range(33):
            q = math.sin(math.pi * (j / 32 - 0.5))
            th = flap * 0.85 * math.sin(phase * 5.2 - 1.4 * (q + 1) / 2 - 0.8) + 0.25
            out = 84 * math.sqrt(max(0.0, 1 - q * q)) ** 0.9 * math.cos(th) ** 0.8
            pts.append((-96 - 62 * q - 0.10 * out, sg * (80 + out)))
            root.append((-96 - 46 * q, sg * 72))
        fins.append(_poly(pts + root[::-1]))
        rims.append(pts)
    parts = [_poly(mantle), _poly(head)] + ap
    for f, rim in zip(fins, rims):                           # the fins let some light through
        f(c)
        c.set_source_rgba(*mix(dk, lt, 0.34)[:3], 0.88)
        c.fill()
        for j in range(3, 31, 3):
            _line(c, [(lerp(-96, rim[j][0], 0.75), math.copysign(80, rim[j][1])), rim[j]], 1.4, dk, 0.35)
        _line(c, rim, 3.0, dk, 0.75)
    for p in parts:
        p(c)
        c.set_source_rgba(*dk)
        c.fill()

    def belly():                                             # faint forms, so she stays a squid and not a blob
        _radial(c, -90, 0, 118, [(0, mix(dk, lt, 0.24), 0.9), (0.6, mix(dk, lt, 0.12), 0.6), (1, dk, 0)])
        _radial(c, 78, 0, 70, [(0, mix(dk, lt, 0.16), 0.8), (1, dk, 0)])
        for sg in (-1, 1):
            _radial(c, 82, sg * 62, 24, [(0, mix(dk, lt, 0.42), 0.9), (0.6, mix(dk, lt, 0.28), 0.7), (1, dk, 0)])
        for a, d, q, kind, ph in _dome(150, 3101):
            _spot(c, -88 + 112 * d * math.cos(a), 80 * d * math.sin(a), 3.0 * q, math.sqrt(1 - d * d), a, shade(dk, -0.45), 0.6)
        for a in arms:
            _line(c, a[2:], 2.2, mix(dk, lt, 0.30), 0.55)
    _masked(c, parts, belly)
    _line(c, _smooth([(20, -66), (36, -38), (41, 0), (36, 38), (20, 66)]), 3.2, shade(dk, -0.4), 0.8)
    fn = _poly(_band(_smooth([(26, 0), (56, 0), (84, 0)]), lambda u: lerp(17, 11, u)))
    c.save()                                                 # it looks out from under the rim
    c.rectangle(41, -60, 120, 120)
    c.clip()
    fn(c)
    c.set_source_rgba(*mix(dk, lt, 0.22))
    c.fill_preserve()
    c.set_source_rgba(*shade(dk, -0.4)[:3], 0.8)
    c.set_line_width(2.6)
    c.stroke()
    ellipse(c, 84, 0, 4, 8)
    c.set_source_rgba(*shade(dk, -0.5))
    c.fill()
    c.restore()
    shape = c.pop_group()
    c.push_group()
    c.set_source(shape)
    c.paint()
    if k > 0:                                                # the light spreads from the pocket until she has the colour of the water
        c.set_operator(cairo.OPERATOR_ATOP)
        near, far = min(1 - 0.5 * hint, 1.35 * k), min(1 - hint, clamp(1.25 * k - 0.18))
        _radial(c, -40, 0, 330, [(0, mix(lt, (1, 1, 1, 1), 0.20 * (1 - k)), near), (0.30, mix(lt, GLOW, 0.30 * (1 - k)), lerp(near, far, 0.35)), (1, lt, far)])
        for sg in (-1, 1):                                   # two lobes of the light pocket
            _radial(c, -40, sg * 17, 34, [(0, (0.93, 1, 0.98), 0.95 * math.sin(math.pi * min(1, k * 0.72 + 0.1)) * min(1, k * 8)), (1, GLOW, 0)])
        c.set_operator(cairo.OPERATOR_OVER)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def below_world(x, y, s, p=(-40, 0), ang=0.0):
    """World position of a from-below point; the default is the light pocket."""
    px, py = rot_pt(p[0], p[1], ang)
    return x + px * s, y + py * s
