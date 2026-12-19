"""PENNY — a nummulite (Nummulites gizehensis, "she"): ONE single cell in a flat, round, coin-like shell a few centimetres wide,
alive on a warm shallow sea floor about fifty million years ago. Cream to pale sand; patient, tidy, proud of every new room.

Must-haves (checked against the old engravings of the species in pyramid stone and photos of nummulite limestone):
  1. A round coin from the front, a thin LENS from the side: thickest in the middle, a soft edge all round (about 1 : 5).
     Both sides alike. NOT a snail: no open mouth, no point, no raised coil.
  2. Outside: smooth, with many faint wavy lines that run from the middle to the edge, and a few faint rings.
  3. Cut open: a very tight flat spiral, every turn about as wide as the one before, divided into hundreds of tiny rooms by
     thin walls that curve backwards.
  4. She grows at the edge: room after room on the end of the spiral, round and round.
  5. Alive: fine see-through threads of her own body reach out from the rim, branch and join, with tiny grains moving along them.
  6. She has no eyes or mouth: the tiny face on her flat side is our cartoon touch (none on empty shells or fossils).

draw(c, st, x, y, s, ...) — (x, y) = the middle of the shell; the grown shell is about 92 local units in radius (R = 100 is its widest reach).
      grown (0 a baby of a dozen rooms .. 1 full size), threads (0..1 how far they reach), tilt (0 face-on .. 0.65 lying on the sand,
      face still visible .. 1 edge-on: the lens), spin (radians, turns the pattern, not the face), cut (0 closed .. 1 the whole flat
      side opened to show the rooms; opens like a clock hand; the face keeps a small closed cap in the middle), cap (False = no cap, no face: the whole spiral),
      alive (False = an empty shell: no face, no threads, pale empty rooms), face, blink, look, happy, t (seconds: threads sway),
      glow (0..1 her one body lights up in all the rooms), shadow, alpha
radius(grown) — current radius. floor_y(grown, tilt) — how far her lowest point is below (x, y): put her ON the sand with it.
rim_world(x, y, s, ang, grown, tilt) — a point on the rim (ang 0 = right, + = down). FACE = where the face sits. rooms(grown) — how many.
Many at once: stamp(c, st, x, y, s, kind, v, rot, tone) paints a ready-made picture of an empty shell (kind "face" "lying" "low" "side"
      "spiral" "lens"; v = variant 0..3), fast enough for thousands. pile(n, w, h) + draw_pile() = a heap; draw_stone() = cut limestone.
"""
import math

import cairo

from characters.pancake import _ink
from engine.core import TAU, Palette, clamp, ease, hexc, lerp, mix, rng, smooth_path

NAME = "Penny"
SPECIES = "nummulite (one single cell)"

SHELL = Palette("#f1e2c4", "#fffaf0", "#cfb48a", "#5d4428")
OLD = Palette("#e3d2b1", "#f6ecd8", "#b89c74", "#5d4428")          # an empty shell, weathered
WALL = hexc("#fbf3e1")
BODY = hexc("#eea877")                                             # her living cell, seen in the open rooms
BODY_D = hexc("#d98457")
EMPTY = hexc("#c4a67c")                                            # the same rooms with nobody in them
THREAD = hexc("#fff6e6")

R = 100.0
THICK = 0.21                                                       # half thickness / radius
TURNS = 11
FACE = (0.0, 5.0)


# ---------------------------------------------------------------- the spiral
def _rad(w):
    """Outer edge of the coil after w turns."""
    return 4.5 + (R - 4.5) * (max(0.0, w) / TURNS) ** 1.02


def _septa():
    out, w = [0.0], 0.45
    while w < TURNS:
        out.append(w)
        w += lerp(9.5, 8.6, w / TURNS) / (TAU * _rad(w))
    out.append(float(TURNS))
    return out


SEPTA = _septa()


def _turn(grown):
    return lerp(1.75, TURNS, clamp(grown))


def radius(grown=1.0):
    """Her mean radius, small for the baby .. about 92 for the grown shell."""
    return _mean(_turn(grown))


def _mean(w_end):
    return sum(_edge(TAU * i / 24, w_end) for i in range(24)) / 24


def rooms(grown=1.0):
    w = _turn(grown)
    return sum(1 for a in SEPTA[1:] if a <= w + 1e-9)


def _outer(w, w_end):
    """Outer edge at turn w. The last stretch slopes down to the turn below: a short slope while she grows, a long one when she is
    done, so the finished coin is round and has no open end."""
    k = w_end - w
    if k >= 1:
        return _rad(w)
    d = lerp(0.13, 0.80, ease(clamp((w_end / TURNS - 0.90) / 0.10)))
    return lerp(_rad(w - 1) if w > 1 else 2.0, _rad(w), ease(clamp(k / d)))


def _edge(a, w_end):
    """Radius of the outline at angle a."""
    return _outer(w_end - (w_end - a / TAU) % 1.0, w_end) * (1 + 0.005 * math.sin(2 * a + 1) + 0.004 * math.sin(5 * a))      # never a perfect circle


def _ring(w_end, n=120):
    return [(math.cos(a) * _edge(a, w_end), math.sin(a) * _edge(a, w_end)) for a in (TAU * i / n for i in range(n))]


# ---------------------------------------------------------------- the solid: a thin lens seen at any tilt
class Lens:
    def __init__(self, r, tilt):
        self.r, self.th = r, clamp(tilt) * math.pi / 2
        self.c, self.s = math.cos(self.th), math.sin(self.th)

    def z(self, x, y):
        q = (x * x + y * y) / (self.r * self.r)
        return THICK * self.r * max(0.0, 1 - q) ** 0.85

    def top(self, x, y):
        return x, y * self.c - self.z(x, y) * self.s

    def low(self, x, y):
        return x, y * self.c + self.z(x, y) * self.s

    def sees(self, x, y, up=True):
        """Is this point of the upper / lower side turned to us?"""
        q = min(0.995, (x * x + y * y) / (self.r * self.r))
        g = 1.7 * THICK * (y / self.r) * (1 - q) ** -0.15
        return g * self.s + (self.c if up else -self.c) > 0.0

    def outlines(self, ring):
        """(whole silhouette, the upper face) as point lists."""
        n = 64
        top, low, rim = [], [], []
        for i in range(n + 1):
            x = -self.r * math.cos(math.pi * i / n)
            h = math.sqrt(max(0.0, self.r * self.r - x * x))
            ys = [h * (2 * k / 20 - 1) for k in range(21)]
            top.append((x, min(self.top(x, y)[1] for y in ys)))
            low.append((x, max(self.low(x, y)[1] for y in ys)))
            rim.append((x, h * self.c))
        if self.s < 0.02:
            return ring, ring
        return top + low[::-1], top + rim[::-1]


def floor_y(grown=1.0, tilt=0.0):
    r, th = radius(grown), clamp(tilt) * math.pi / 2
    L = Lens(r, tilt)
    return max(L.low(0, r * k / 20)[1] for k in range(-20, 21)) if th > 0.02 else r


def to_world(x, y, s, p):
    return x + p[0] * s, y + p[1] * s


def rim_world(x, y, s, ang=0.0, grown=1.0, tilt=0.0):
    r = radius(grown)
    return x + math.cos(ang) * r * s, y + math.sin(ang) * r * math.cos(clamp(tilt) * math.pi / 2) * s


# ---------------------------------------------------------------- brushes
def _poly(pts):
    def path(cc):
        cc.move_to(*pts[0])
        for p in pts[1:]:
            cc.line_to(*p)
        cc.close_path()
    return path


def _fill(c, path, col, a=1.0):
    path(c)
    c.set_source_rgba(col[0], col[1], col[2], a)
    c.fill()


def _glow(c, x, y, r, col, a, ky=1.0):
    c.save()
    c.translate(x, y)
    c.scale(1, ky)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, r)
    g.add_color_stop_rgba(0, col[0], col[1], col[2], a)
    g.add_color_stop_rgba(0.55, col[0], col[1], col[2], a * 0.5)
    g.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
    c.set_source(g)
    c.arc(0, 0, r, 0, TAU)
    c.fill()
    c.restore()


_cache = {}


def _pen(c, st, pts, pal, w=2.5, a=0.92):
    """The outline: one unbroken ink line, a little heavier on the lower right."""
    if st.name != "illustrated":
        st.outline(c, _poly(pts), pal, 0, 0, 50, 3413, alpha=a)
        return
    c.push_group()
    for d in (0.0, 0.35 * w):
        c.save()
        c.translate(d * 0.6, d)
        _poly(pts)(c)
        c.restore()
        c.set_source_rgba(*st.ink[:3], 1)
        c.set_line_width(w * 0.82)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.stroke()
    c.pop_group_to_source()
    c.paint_with_alpha(a)


def _filaments():
    """Wavy lines from the middle to the rim, as (angle offset, start, phase, wave) — more of them join in further out."""
    if "fil" not in _cache:
        r = rng(3401)
        out = [(TAU * i / 30 + r.uniform(-0.05, 0.05), r.uniform(0.10, 0.16), r.uniform(0, TAU), r.uniform(0.05, 0.10), r.uniform(0.6, 1.0)) for i in range(30)]
        out += [(TAU * (i + 0.5) / 30 + r.uniform(-0.04, 0.04), r.uniform(0.38, 0.52), r.uniform(0, TAU), r.uniform(0.03, 0.06), r.uniform(0.5, 0.9)) for i in range(30)]
        out += [(TAU * (i + 0.25) / 60 * 1.0 + r.uniform(-0.02, 0.02), r.uniform(0.72, 0.82), r.uniform(0, TAU), 0.02, r.uniform(0.4, 0.8)) for i in range(60)]
        _cache["fil"] = out
    return _cache["fil"]


def _surface(c, L, w_end, spin, up, pal, a=1.0):
    """The faint lines and rings on one side of the shell."""
    for a0, p0, ph, wv, k in _filaments():
        run = []
        for j in range(15):
            p = lerp(p0, 0.985, j / 14)
            an = a0 + spin + 0.75 * p + wv * math.sin(11 * p + ph) / (0.35 + p)
            q = p * L.r
            x, y = math.cos(an) * q, math.sin(an) * q
            if L.sees(x, y, up):
                run.append(L.top(x, y) if up else L.low(x, y))
            elif len(run) > 2:
                break
            else:
                run = []
        if len(run) > 2:
            smooth_path(c, run)
            c.set_source_rgba(*pal.dark[:3], 0.50 * k * a)
            c.set_line_width(1.05)
            c.stroke()
    r = rng(3402)
    for p, al in ((0.30, 0.5), (0.47, 0.8), (0.63, 0.6), (0.78, 0.9), (0.90, 0.7)):          # faint growth rings, broken here and there
        b = r.uniform(0, TAU) + spin
        for k in range(2):
            run = []
            for j in range(26):
                an = b + k * 3.2 + j * 2.75 / 25
                q = p * L.r * (1 + 0.010 * math.sin(3 * an + 9 * p))
                x, y = math.cos(an) * q, math.sin(an) * q
                if L.sees(x, y, up):
                    run.append(L.top(x, y) if up else L.low(x, y))
            if len(run) > 4:
                for dy, col, o in ((0, pal.dark, 0.50), (1.5, pal.light, 0.55)):
                    smooth_path(c, [(x, y + dy) for x, y in run])
                    c.set_source_rgba(*col[:3], o * al * a)
                    c.set_line_width(1.4)
                    c.stroke()


def _rooms(c, w_end, spin, alive, glow, r0=0.0):
    """The open coil: walls are what is left between the rooms. r0: leave out everything inside this radius."""
    newest = None
    for i, (a, b) in enumerate(zip(SEPTA, SEPTA[1:])):
        if a >= w_end - 1e-6:
            break
        if _rad(b) < r0 - 6:
            continue
        b1 = min(b, w_end)
        if i == 0:                                                  # the very first room: a tiny ball
            c.new_path()
            c.arc(0, 0, _rad(0.2) - 1.0, 0, TAU)
        else:
            if b1 - a < 0.2 * (b - a):
                continue
            rm = _rad(a)
            g = 0.75 / (TAU * rm)                                   # half the thickness of a wall, as an angle
            wi = 0.9
            a0, a1 = a + g, b1 - g
            bk = 2.7 / (TAU * rm)                                   # the outer end of every wall bends backwards
            pts = []
            for k in range(4):                                      # inner edge
                w = lerp(a0, a1, k / 3)
                pts.append((w, max(_rad(w - 1) + wi if w > 1 else 1.5, 1.5)))
            if _outer((a0 + a1) / 2, w_end) - (_rad((a0 + a1) / 2 - 1) if a > 1 else 0) < 3.4:
                continue
            pts.append((a1 - bk * 0.25, lerp(_rad(a1 - 1) if a1 > 1 else 1.5, _outer(a1, w_end), 0.55)))
            for k in range(4):                                      # outer edge
                w = lerp(a1 - bk, a0 - bk * 0.8, k / 3)
                pts.append((w, max(_outer(w, w_end) - wi, (_rad(w - 1) if w > 1 else 1.5) + wi)))
            pts.append((a0 - bk * 0.25, lerp(_rad(a0 - 1) if a0 > 1 else 1.5, _outer(a0, w_end), 0.55)))
            smooth_path(c, [(math.cos(TAU * w + spin) * q, math.sin(TAU * w + spin) * q) for w, q in pts], closed=True)
        k = a / TURNS
        if alive:
            col = mix(BODY_D, BODY, clamp(k * 1.4))
            fresh = clamp(1 - (w_end - b1) * TAU * _rad(b1) / 46)     # the newest rooms are palest
            col = mix(col, hexc("#ffd9b5"), 0.65 * fresh)
            col = mix(col, hexc("#fff0c4"), 0.75 * glow)
            newest = (b1, a)
        else:
            col = mix(EMPTY, hexc("#a3845c"), 0.5 * ((i * 37) % 7) / 6)
        c.set_source_rgba(*col[:3], 1)
        c.fill()
        if alive and _rad(a) > 30:                                  # a soft light in each room
            w = (a + b1) / 2
            q = (_outer(w, w_end) + _rad(w - 1)) / 2
            c.arc(math.cos(TAU * w + spin) * q - 0.7, math.sin(TAU * w + spin) * q - 0.9, 1.3, 0, TAU)
            c.set_source_rgba(1, 0.95, 0.86, 0.5)
            c.fill()
    return newest


def _threads(c, L, w_end, reach, t, st):
    """Fine branching threads of her body, from the rim outwards; tiny grains run along them both ways."""
    r = rng(3403)
    flat = max(L.c, 0.20)
    n = 74
    size = L.r / R
    for i in range(n):
        a = TAU * (i + r.uniform(-0.35, 0.35)) / n
        ln = r.uniform(0.45, 1.0) ** 0.8 * 92 * lerp(0.6, 1.0, size) * ease(clamp(reach * 1.25 - 0.25 * r.random()))
        ph, bend, tw = r.uniform(0, TAU), r.uniform(-0.40, 0.40), r.uniform(0.6, 1.3)
        fork, side = r.uniform(0.35, 0.65), r.choice((-1, 1))
        sp, off = r.uniform(0.10, 0.22), r.random()
        if ln < 3:
            continue
        pts = []
        for k in range(13):
            u = k / 12
            q = _edge(a, w_end) - 2 + ln * u
            an = a + (bend * u * u + 0.07 * math.sin(t * tw + ph + 4 * u) * u + 0.035 * math.sin(9 * u + ph)) * (60 / (40 + L.r))
            pts.append((math.cos(an) * q, math.sin(an) * q * flat + (3 * u * L.s)))
        j = int(fork * 12)
        (bx, by), (cx_, cy_) = pts[j], pts[-1]
        da = math.atan2(cy_ - by, cx_ - bx) + side * 0.42
        bl = math.dist(pts[j], pts[-1]) * 0.8
        br = [(bx + math.cos(da - side * 0.10 * k) * bl * k / 5, by + math.sin(da - side * 0.10 * k) * bl * k / 5 * (flat if L.s > 0.5 else 1)) for k in range(6)]
        for line, w0 in ((pts, 2.0), (br, 1.3)):
            for lo, hi, w, al in ((0, 1.0, 1.0, 0.45), (0, 0.66, 1.4, 0.32), (0, 0.33, 1.8, 0.28)):       # thinner and fainter to the tip
                m = max(2, int(len(line) * hi))
                smooth_path(c, line[:m])
                c.set_line_width(w * w0 / 2.0)
                c.set_source_rgba(*THREAD[:3], al)
                c.stroke()
        for k in range(2):
            u = (t * sp + off + k * 0.5) % 1.0
            u = 1 - u if (i + k) % 2 else u
            x, y = pts[int(u * 12)]
            c.arc(x, y, 1.5 - 0.7 * u, 0, TAU)
            c.set_source_rgba(1, 0.90, 0.74, 0.85 * math.sin(math.pi * u))
            c.fill()


def _face(c, st, k, ky, blink, look, happy):
    """A tiny face, k = size, ky = flattened when she lies down."""
    c.save()
    c.scale(k, k * ky)
    for sx in (-1, 1):
        st.blush(c, sx * 25, 8, 7.5, 0.50)
        if blink > 0.5:
            _ink(c, [(sx * 13.5 - 7, 0), (sx * 13.5, 4.5), (sx * 13.5 + 7, 0)], 2.8, hexc("#3a2416"))
        else:
            st.eye(c, sx * 13.5, 0, 7.6, 1.0 - 0.6 * blink, look)
            c.arc(sx * 13.5 + 2.2, 3.0, 1.2, 0, TAU)
            c.set_source_rgba(1, 1, 1, 0.75)
            c.fill()
    d = 2.4 + 3.4 * happy
    _ink(c, [(-7.5, 10.5), (-3.6, 10.5 + d * 0.8), (0, 10.5 + d), (3.6, 10.5 + d * 0.8), (7.5, 10.5)], 2.7, hexc("#5a3218"))
    c.restore()


# ---------------------------------------------------------------- Penny
def draw(c, st, x, y, s=1.0, grown=1.0, threads=0.0, tilt=0.0, spin=0.0, cut=0.0, cap=True, alive=True, face=True, blink=0.0, look=(0.0, 0.0), happy=0.6,
         t=0.0, glow=0.0, shadow=False, alpha=1.0, pal=None):
    w_end = _turn(grown)
    r = _mean(w_end)
    L = Lens(r, tilt)
    pal = pal or (SHELL if alive else OLD)
    blink = float(blink)
    face = face and alive and st.faces and L.c > 0.34 and (cap or cut < 0.001)
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    if shadow:
        st.shadow(c, 3, floor_y(grown, tilt) - 1, r * 1.12, 10 + 10 * L.s, 0.26)
    if alive and threads > 0.01:
        _threads(c, L, w_end, threads, t, st)

    ring = _ring(w_end)
    whole, upper = L.outlines(ring)
    _fill(c, _poly(whole), pal.base)
    st.fill_only(c, _poly(whole), pal, 0, 0, r, 3410)
    c.save()
    _poly(whole)(c)
    c.clip()
    if L.s > 0.3:                                                   # the underside, in shade
        _surface(c, L, w_end, -spin, False, pal, 0.8)
        _glow(c, 0, r * L.c + THICK * r * 0.9, r * 1.1, (0.36, 0.22, 0.10), 0.55 * L.s, 0.40)
    _poly(upper)(c)
    c.clip()
    _fill(c, _poly(upper), mix(pal.base, pal.light, 0.35))
    cy = -THICK * r * L.s * 0.7
    ky = max(L.c, 0.25)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, r * 1.02)                # thick in the middle, thin at the edge
    for stop, al in ((0, 0), (0.55, 0.03), (0.80, 0.14), (0.95, 0.34), (1, 0.50)):
        g.add_color_stop_rgba(stop, *pal.dark[:3], al)
    c.save()
    c.translate(0, cy * 0.6)
    c.scale(1, ky)
    c.set_source(g)
    c.paint()
    c.restore()
    _glow(c, -r * 0.30, cy - r * 0.34 * ky, r * 0.75, (1, 0.99, 0.94), 0.80, ky)
    _glow(c, r * 0.42, cy + r * 0.50 * ky, r * 0.62, pal.dark, 0.22, ky)
    _surface(c, L, w_end, spin, True, pal)
    c.restore()

    if cut > 0.001:
        c.save()
        c.scale(1, max(L.c, 0.02))
        # the opened part: from the top round like a clock hand, with a slightly broken edge
        a0, a1 = -math.pi / 2, -math.pi / 2 + TAU * clamp(cut)
        if cut < 0.999:
            def ray(a, sd):
                q = rng(sd)
                return [(math.cos(a + q.uniform(-0.05, 0.05) * (u > 0)) * r * u * 1.05, math.sin(a + q.uniform(-0.05, 0.05) * (u > 0)) * r * u * 1.05) for u in (0, 0.2, 0.36, 0.52, 0.66, 0.82, 1.0)]
            e0, e1 = ray(a0, 1), ray(a1, 2)
            arc = [(math.cos(a) * r * 1.2, math.sin(a) * r * 1.2) for a in (lerp(a0, a1, k / 40) for k in range(41))]
            _poly(e0 + arc + e1[::-1])(c)
            c.clip()
        _fill(c, _poly(ring), WALL)
        capped = cap and face
        _rooms(c, w_end, spin, alive, glow, 0.30 * r if capped else 0)
        g = cairo.RadialGradient(0, 0, r * 0.7, 0, 0, r)
        g.add_color_stop_rgba(0, 0.4, 0.2, 0.08, 0)
        g.add_color_stop_rgba(1, 0.4, 0.2, 0.08, 0.16)
        _poly(ring)(c)
        c.set_source(g)
        c.fill()
        c.restore()
        if cut < 0.999:
            c.save()
            _poly(whole)(c)
            c.clip()
            c.scale(1, max(L.c, 0.02))
            for e in (e0, e1):
                _ink(c, [(px / 1.05 * 0.995, py / 1.05 * 0.995) for px, py in e], 2.6, pal.line, 0.75)
            c.restore()
        if capped:                                          # a small closed piece of the flat side keeps her face
            q = 0.36 * r
            blob = [(math.cos(a) * q * (1 + 0.018 * math.sin(2 * a + 1) + 0.008 * math.sin(7 * a)), math.sin(a) * q * L.c * (1 + 0.018 * math.sin(2 * a + 1) + 0.008 * math.sin(7 * a)))
                    for a in (TAU * k / 60 for k in range(60))]
            _fill(c, _poly([(px + 1.2, py + 2.6) for px, py in blob]), (0.35, 0.18, 0.08), 0.30)
            _fill(c, _poly(blob), mix(pal.base, pal.light, 0.5))
            c.save()
            _poly(blob)(c)
            c.clip()
            _surface(c, L, w_end, spin, True, pal)
            _glow(c, -q * 0.3, -q * 0.4, q * 1.1, (1, 1, 0.97), 0.6)
            _glow(c, q * 0.4, q * 0.8, q, pal.dark, 0.40)
            c.restore()
            _pen(c, st, blob, pal, 1.7, 0.55)

    _pen(c, st, whole, pal)
    if L.s > 0.25:                                                  # the soft edge that runs all round
        pts = [(-r * math.cos(math.pi * k / 24), r * math.sin(math.pi * k / 24) * L.c) for k in range(1, 24)]
        _ink(c, pts, 2.2, pal.line, 0.55)
        _ink(c, [(px, py - 2.2) for px, py in pts], 2.0, pal.light, 0.8)
    if face:
        k = r / R * (1.0 if cut < 0.001 or not cap else 0.92)
        fx, fy = L.top(0, FACE[1] * k)
        c.translate(fx, fy - (2 * k if cut > 0.001 else 0))
        _face(c, st, max(k, 0.16) * 1.0, lerp(1.0, L.c, 0.80), blink, look, happy)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


# ---------------------------------------------------------------- shells in great numbers
def draw_lens_cut(c, st, x, y, s=1.0, rot=0.0, seed=0, alpha=1.0):
    """A fossil sliced across its thickness: a thin lens of nested layers, tiny rooms lined up towards both points."""
    r = rng(3420 + seed)
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    c.push_group()
    th = THICK * r.uniform(0.9, 1.35)

    def lens(k, n=30):
        q = R * k
        up = [(-q * math.cos(math.pi * i / n), -th * q * math.sin(math.pi * i / n) ** 1.35) for i in range(n + 1)]
        return up + [(px, -py) for px, py in up[::-1]]
    _fill(c, _poly(lens(1)), WALL)
    c.save()
    _poly(lens(1))(c)
    c.clip()
    _glow(c, 0, th * R, R, OLD.dark, 0.35, 0.3)
    c.restore()
    for i in range(7, 0, -1):
        k = i / 7.6
        _poly(lens(k))(c)
        c.set_source_rgba(*(EMPTY if i % 2 else OLD.dark)[:3], 0.75)
        c.set_line_width(1.5)
        c.stroke()
    for i in range(9):                                              # the rooms: small dark crescents on the middle line
        for sx in (-1, 1):
            q = R * (0.07 + 0.103 * i)
            c.save()
            c.translate(sx * q, 0)
            h = 2.2 + 2.6 * (1 - i / 9) if i else 3
            c.scale(1, h / 3.0)
            c.arc(0, 0, 3.0, 0, TAU)
            c.restore()
            c.set_source_rgba(*mix(EMPTY, hexc("#6f573c"), 0.6)[:3], 0.95)
            c.fill()
    _pen(c, st, lens(1), OLD, 2.6, 0.8)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


_PX = 260                                                           # sprite size
_KINDS = {"face": dict(tilt=0.0), "lying": dict(tilt=0.58), "low": dict(tilt=0.80), "side": dict(tilt=1.0), "spiral": dict(tilt=0.0, cut=1.0, cap=False)}


def sprite(st, kind="face", v=0, px=_PX):
    """A ready-made picture of an empty shell (made once), px wide; its middle at px / 2, its radius 0.44 * px."""
    key = (st.name, kind, v % 4, px)
    if key not in _cache:
        sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, px, px)
        c = cairo.Context(sf)
        if px < _PX:
            c.scale(px / _PX, px / _PX)
            c.set_source_surface(sprite(st, kind, v), 0, 0)
            c.paint()
        elif kind == "lens":
            draw_lens_cut(c, st, px / 2, px / 2, 0.44 * px / R, 0, v % 4)
        else:
            draw(c, st, px / 2, px / 2, 0.44 * px / R, alive=False, spin=1.7 * (v % 4) + 0.4, **_KINDS[kind])
        _cache[key] = sf
    return _cache[key]


def stamp(c, st, x, y, s, kind="face", v=0, rot=0.0, tone=0.0, alpha=1.0):
    """Paint a ready-made empty shell, radius R * s. tone -1 darker (deeper, older) .. 1 lighter."""
    big = R * s * abs(c.user_to_device_distance(1, 0)[0] or c.user_to_device_distance(0, 1)[0] or 1)
    px = _PX if big > 70 else 130 if big > 34 else 64
    sf = sprite(st, kind, v, px)
    k = R * s / (0.44 * px)
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(k, k)
    c.translate(-px / 2, -px / 2)
    c.set_source_surface(sf, 0, 0)
    c.get_source().set_filter(cairo.FILTER_BILINEAR)
    c.paint_with_alpha(alpha)
    if tone:
        c.set_source_rgba(*((0.34, 0.24, 0.15) if tone < 0 else (1, 0.98, 0.92)), abs(tone) * 0.55 * alpha)
        c.mask_surface(sf, 0, 0)
    c.restore()


def pile(n=420, w=900, h=250, size=0.40, seed=1):
    """A heap of shells round (0, 0) = the middle of its foot: [(x, y, s, kind, v, rot, tone)], drawn in this order (far ones first).
    They lie the way flat shells settle: mostly on their flat sides, leaning outwards on the slopes."""
    r = rng(3430 + seed)
    out = []
    for i in range(n):
        x = math.copysign(1 - (1 - r.random()) ** 0.62, r.random() - 0.5)          # -1 .. 1, denser in the middle
        top = -h * math.cos(x * math.pi / 2) ** 1.35
        y = lerp(top, 0, r.random() ** 0.85) + r.uniform(-4, 8)
        k = r.random()
        kind = "lying" if k < 0.50 else "low" if k < 0.88 else "side" if k < 0.96 else "face"
        out.append((x * w / 2, y, size * r.uniform(0.62, 1.12), kind, r.randrange(4), r.uniform(-0.26, 0.26) + 0.50 * math.sin(x * math.pi / 2) * (0.35 + 0.65 * (y / -h)), r.uniform(-0.50, 0.12)))
    out.sort(key=lambda q: q[1])
    return out


def draw_pile(c, st, x, y, s=1.0, shells=None, upto=1.0):
    """Draw a pile() standing on (x, y). upto 0..1 = how many of them have come down (give them their own fall in the scene)."""
    shells = shells or pile()
    n = len(shells)
    if upto > 0.5:                                                  # shade between them, so no gap shows the background
        a = clamp((upto - 0.5) * 2)
        hw, h = max(abs(q[0]) for q in shells) * 0.90, -min(q[1] for q in shells) * 0.84
        _fill(c, _poly([(x + hw * u * s, y + (4 - h * math.cos(u * math.pi / 2) ** 1.35) * s) for u in (k / 20 - 1 for k in range(41))]), hexc("#8d7350"), a)
    for i, (px, py, ss, kind, v, rot, tone) in enumerate(shells):
        if (i * 7919) % n < upto * n:
            stamp(c, st, x + px * s, y + py * s, ss * s, kind, v, rot, tone)


def stone_surface(st, w, h, size=0.40, n=None, seed=1, ragged=7):
    """A block of limestone full of nummulites, made once: coins seen face-on, sliced spirals, thin lens slices lying in layers."""
    key = ("stone", st.name, int(w), int(h), size, n, seed, ragged)
    if key in _cache:
        return _cache[key]
    m = 14
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(w) + 2 * m, int(h) + 2 * m)
    c = cairo.Context(sf)
    c.translate(m, m)
    r = rng(3440 + seed)
    edge = []
    for (x0, y0), (x1, y1) in (((0, 0), (w, 0)), ((w, 0), (w, h)), ((w, h), (0, h)), ((0, h), (0, 0))):
        k = max(3, int(math.dist((x0, y0), (x1, y1)) / 70))
        for i in range(k):
            f = i / k
            j = ragged * 0.5
            edge.append((lerp(x0, x1, f) + r.uniform(-j, j) * (0.3 if i == 0 else 1), lerp(y0, y1, f) + r.uniform(-j, j) * (0.3 if i == 0 else 1)))
    path = _poly(edge)
    base = Palette("#dcc59b", "#f0e0bf", "#b3966a", "#4f3a22")
    _fill(c, path, base.base)
    st.fill_only(c, path, base, w / 2, h / 2, max(w, h) / 2, 3441 + seed)
    c.save()
    path(c)
    c.clip()
    for _ in range(int(w * h / 5200)):                              # cloudy patches
        _glow(c, r.uniform(0, w), r.uniform(0, h), r.uniform(30, 110), r.choice((base.light, base.dark, hexc("#cfae7c"))), r.uniform(0.15, 0.35), 0.5)
    for _ in range(int(w * h / 90)):                                # shell sand between them
        c.save()
        c.translate(r.uniform(0, w), r.uniform(0, h))
        c.rotate(r.uniform(-0.7, 0.7))
        c.scale(r.uniform(1, 4.2), r.uniform(0.7, 1.4))
        c.arc(0, 0, 1, 0, TAU)
        c.restore()
        c.set_source_rgba(*r.choice((base.light, base.dark, WALL, hexc("#a88a5e")))[:3], r.uniform(0.25, 0.6))
        c.fill()
    n = n or int(1.9 * w * h / (math.pi * (R * size) ** 2) + 6)
    for _ in range(n * 5):                                          # broken and small ones first
        stamp(c, st, r.uniform(0, w), r.uniform(0, h), size * r.uniform(0.14, 0.40), "lens" if r.random() < 0.8 else "face", r.randrange(4), r.gauss(0, 0.35), r.uniform(-0.5, 0.0), r.uniform(0.45, 0.9))
    put = []
    for i in range(n * 14):
        if len(put) >= n:
            break
        k = r.random()
        kind = "lens" if k < 0.50 else "face" if k < 0.74 else "spiral"
        s = size * (r.uniform(0.55, 1.1) if kind != "lens" else r.uniform(0.5, 1.15))
        x, y = r.uniform(-10, w + 10), r.uniform(-10, h + 10)
        rx, ry = R * s, R * s * (0.30 if kind == "lens" else 1)
        if any(((x - a) / (rx + p) * 1.06) ** 2 + ((y - b) / (ry + q) * 1.06) ** 2 < 1 for a, b, p, q in put):
            continue
        put.append((x, y, rx, ry))
        rot = r.gauss(0, 0.20) if kind == "lens" else r.uniform(0, TAU)
        c.save()                                                    # a thin shadow on one side: they stand out of the stone a little
        c.translate(x + 1.5, y + 2.5)
        c.rotate(rot if kind == "lens" else 0)
        c.scale(rx * 1.02, ry * 1.03 * (0.85 if kind == "lens" else 1))
        c.arc(0, 0, 1, 0, TAU)
        c.restore()
        c.set_source_rgba(0.30, 0.19, 0.08, 0.30)
        c.fill()
        stamp(c, st, x, y, s, kind, r.randrange(4), rot, r.uniform(-0.30, 0.15))
    for _ in range(int(w * h / 900)):                               # a dusting of stone over everything, so they sit IN it
        _glow(c, r.uniform(0, w), r.uniform(0, h), r.uniform(5, 20), base.base, r.uniform(0.15, 0.5), r.uniform(0.3, 0.8))
    g = cairo.LinearGradient(0, 0, 0, h)
    g.add_color_stop_rgba(0, 1, 0.97, 0.86, 0.22)
    g.add_color_stop_rgba(0.3, 1, 0.97, 0.86, 0.0)
    g.add_color_stop_rgba(0.8, 0.3, 0.18, 0.08, 0.0)
    g.add_color_stop_rgba(1, 0.3, 0.18, 0.08, 0.28)
    c.set_source(g)
    c.paint()
    c.restore()
    st.outline(c, path, base, w / 2, h / 2, 60, 3442 + seed)
    _cache[key] = (sf, m)
    return _cache[key]


def draw_stone(c, st, x, y, w, h, s=1.0, **kw):
    """The limestone block with its top left corner at (x, y), w x h local units, scaled by s."""
    sf, m = stone_surface(st, w, h, **kw)
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.set_source_surface(sf, -m, -m)
    c.paint()
    c.restore()
