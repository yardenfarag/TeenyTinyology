"""POTATO — a southern elephant seal (Mirounga leonina, male), from newborn pup to a sleek youngster who dives.

Born with a loose, woolly, jet-black coat; by three to four weeks he is a fat barrel and the black coat falls out in patches,
leaving a short silver one (darker back, pale belly). Enormous round black eyes, a blunt broad muzzle with long
whiskers. Dreamy, trusting, always a little sleepy.

Must-haves (photos: Commons, South Georgia / Macquarie / Heard Island; Fish 1988; Tennett 2018):
 1. One smooth heavy body, thickest at the chest, no neck to speak of: the round head sinks into folds of skin
 2. NO ear flaps, only a pinhole behind the eye. NO big nose: only grown males have the trunk
 3. Very large, round, black, forward-set eyes; a dark mask round them; a few stiff bristles above each eye
 4. Short front flippers low on the chest, five claws each; on land he rests on them, in the water they lie flat on his sides
 5. Two long back flippers that always trail behind, five grooved toes each, the OUTER toes longest (a notched fan).
    They cannot fold forward and do nothing on land
 6. On land he hunches: the chest is heaved up and forward, lands, then the hind end is pulled up under an arched back
 7. In water the back flippers do the work, sweeping from SIDE TO SIDE like a fish's tail, opening into a fan on each stroke
 8. Newborn: skinny, 125 cm, wrinkled, head too big for him. Weaned: three times as heavy, round as a barrel
 9. Grown females (his mother, no name): 2.6-3 m, fawn-brown, scarred neck folds, a plain blunt face
Scale: 400 units = 1 metre, so mother and pup share the same s.

draw(c, st, x, y, s, ...) — on land, side view facing right, (x, y) = the ground under his middle.
      grow 0 newborn .. 1 fat weaner, coat 0 black .. 1 silver (patchy in between), mum=True: the grown female,
      raise_ (0 head down on the sand .. 1 head high), yaw (0 looks at us .. 1 side view), tilt, blink, look, mouth (0..1),
      happy, breathe (-1..1), crawl (None or a phase: 1.0 = one hunch, moves STRIDE * body length forward),
      go (0..1 size of the hunch), wave (front flipper lifted, 0..1), tail (phase of the idle back flippers), wet
draw_swim(c, st, x, y, s, ang, beat, ...) — swimming, seen from the side; ang = heading, beat = stroke phase (radians)
draw_top(c, st, x, y, s, ang, beat, ...) — swimming, seen from his back: here the side-to-side sweep shows best
draw_flipper(c, st, x, y, L, ang, spread) — one back flipper alone, for close-ups
world points: hind_tip(...), swim_hind(...), top_hind(...), head_world(...)
"""
import math

import cairo

from engine.core import TAU, Palette, clamp, ease, ellipse, hexc, lerp, mix, prog, rng, rot_pt, smooth_path

NAME = "Potato"
SPECIES = "southern elephant seal"
BLACK = Palette("#3d3633", "#6f6560", "#211c1a", "#171210")
SILVER = Palette("#a9a6a0", "#dcd9d2", "#716d69", "#3b3633")
FAWN = Palette("#a98c6e", "#d8c2a2", "#725a44", "#3f3024")
CLAW = hexc("#1d1816")
INK = hexc("#17100d")

# st: (x, height of the back above the ground) from the tail root to the neck; head (x, y, R); flipper lengths
NEWBORN = dict(st=[(-205, 30), (-165, 58), (-105, 88), (-35, 102), (45, 108), (110, 106), (160, 98)], head=(196, -74, 50),
               ff=82, hf=100, eye=0.245)
WEANER = dict(st=[(-235, 40), (-185, 92), (-115, 152), (-30, 180), (60, 178), (130, 150), (178, 122)], head=(214, -84, 55),
              ff=84, hf=104, eye=0.225)
COW = dict(st=[(-470, 62), (-395, 120), (-255, 188), (-70, 232), (130, 238), (290, 200), (385, 160)], head=(446, -112, 80),
           ff=150, hf=190, eye=0.165)
SWIM = [(-272, 13), (-230, 23), (-165, 41), (-85, 61), (10, 71), (95, 67), (160, 56)]     # half-thickness, sleek
TOP = [(-268, 15), (-228, 24), (-165, 43), (-90, 65), (0, 77), (85, 73), (150, 61)]
STRIDE = 0.26                                                                             # of body length per hunch


def _mixed(grow):
    k = ease(clamp(grow))
    a, b = NEWBORN, WEANER
    return dict(st=[(lerp(p[0], q[0], k), lerp(p[1], q[1], k)) for p, q in zip(a["st"], b["st"])],
                head=tuple(lerp(p, q, k) for p, q in zip(a["head"], b["head"])), ff=lerp(a["ff"], b["ff"], k),
                hf=lerp(a["hf"], b["hf"], k), eye=lerp(a["eye"], b["eye"], k))


def _cat(pts, n=7):
    """Dense Catmull-Rom points (any number of coordinates)."""
    out = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        for j in range(n):
            u = j / n
            out.append(tuple(0.5 * (2 * b + (cc - a) * u + (2 * a - 5 * b + 4 * cc - d) * u * u + (3 * b - a - 3 * cc + d) * u ** 3)
                             for a, b, cc, d in zip(p0, p1, p2, p3)))
    out.append(tuple(pts[-1]))
    return out


class _Body:
    """A bendable body: centre line + half-thickness; everything on it is placed by (u 0 tail..1 neck, v -1 belly..1 back)."""

    def __init__(self, line, floor=None):
        self.p = _cat(line)                                  # (x, y, half)
        self.floor = floor
        n = len(self.p)
        self.n = []
        for i in range(n):
            a, b = self.p[max(0, i - 1)], self.p[min(n - 1, i + 1)]
            d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
            self.n.append(((b[1] - a[1]) / d, -(b[0] - a[0]) / d))          # points to the back

    def _i(self, u):
        f = clamp(u) * (len(self.p) - 1)
        i = min(int(f), len(self.p) - 2)
        return i, f - i

    def at(self, u, v=0.0):
        i, k = self._i(u)
        x, y, h = (lerp(a, b, k) for a, b in zip(self.p[i], self.p[i + 1]))
        nx, ny = (lerp(a, b, k) for a, b in zip(self.n[i], self.n[i + 1]))
        yy = y + ny * h * v
        return x + nx * h * v, min(yy, self.floor) if self.floor is not None else yy

    def tangent(self, u):
        a, b = self.at(u - 0.02), self.at(u + 0.02)
        return math.atan2(b[1] - a[1], b[0] - a[0])

    def half(self, u):
        i, k = self._i(u)
        return lerp(self.p[i][2], self.p[i + 1][2], k)

    def path(self, c, v0=-1.0, v1=1.0, n=90):
        pts = [self.at(i / n, v1) for i in range(n + 1)] + [self.at(1 - i / n, v0) for i in range(n + 1)]
        c.move_to(*pts[0])
        for p in pts[1:]:
            c.line_to(*p)
        c.close_path()


def _solid(c, path, col):
    path(c)
    c.set_source_rgba(*col[:3], 1)
    c.fill()


def _dim(pal, k):
    f = lambda col: (col[0] * (1 - k), col[1] * (1 - k), col[2] * (1 - k), 1)
    return Palette(f(pal.base), f(pal.light), f(pal.dark), pal.line)


def _pal(coat, mum):
    if mum:
        return FAWN
    k = clamp(coat)
    return Palette(*(mix(getattr(BLACK, n), getattr(SILVER, n), k) for n in ("base", "light", "dark", "line")))


# ---------------------------------------------------------------- flippers
def _fan(L, spread):
    """Outline and toe tips of a back flipper pointing along +x from its ankle. Outer toes longest: a notched, webbed fan."""
    w = lerp(0.27, 0.74, spread)
    tips = [(L * (0.99, 0.92, 0.88, 0.92, 0.99)[k], L * w * (k - 2) / 4) for k in range(5)]
    r = [L * q * lerp(0.8, 1.15, spread) for q in (0.070, 0.048, 0.044, 0.048, 0.070)]
    out = [(0, -L * 0.125), (L * 0.28, -L * (0.135 + 0.07 * spread)), (L * 0.70, tips[0][1] * 0.95 - r[0])]
    for i, (x, y) in enumerate(tips):
        out += [(x - r[i] * 0.5, y - r[i] * 0.95), (x + r[i] * 0.35, y), (x - r[i] * 0.5, y + r[i] * 0.95)]
        if i < 4:
            nx, ny = tips[i + 1]
            out.append((min(x, nx) - L * lerp(0.035, 0.060, spread), (y + r[i] * 0.95 + ny - r[i + 1] * 0.95) / 2))
    out += [(L * 0.70, tips[4][1] * 0.95 + r[4]), (L * 0.28, L * (0.135 + 0.07 * spread)), (0, L * 0.125)]
    return out, tips


def _root_fade(c, x0, x1):
    """Paint the current group, melting in from x0 to x1 along the flipper, so it grows out of the body without a seam."""
    g = c.pop_group()
    m = cairo.LinearGradient(x0, 0, x1, 0)
    m.add_color_stop_rgba(0, 0, 0, 0, 0)
    m.add_color_stop_rgba(1, 0, 0, 0, 1)
    c.set_source(g)
    c.mask(m)


def draw_flipper(c, st, x, y, L, ang, spread=0.2, pal=SILVER, squeeze=1.0, dark=0.0, alpha=1.0, fade=True):
    """squeeze: foreshortening of its length (a sweep towards or away from us)."""
    p = _dim(pal, dark)
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(max(0.12, squeeze), 1)
    c.push_group()
    out, tips = _fan(L, spread)
    path = lambda cc: smooth_path(cc, out, closed=True)
    _solid(c, path, p.base)
    st.fill_only(c, path, p, L * 0.5, 0, L * 0.5, seed=2201, alpha=alpha)
    c.save()
    path(c)
    c.clip()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i, (tx, ty) in enumerate(tips):                      # the bones of the toes, and the grooves between them
        c.move_to(L * 0.06, ty * 0.25)
        c.curve_to(L * 0.35, ty * 0.55, L * 0.6, ty * 0.88, tx - 2, ty)
        c.set_source_rgba(*p.light[:3], 0.42)
        c.set_line_width(L * 0.050)
        c.stroke()
        if i < 4:
            gy = (ty + tips[i + 1][1]) / 2
            c.move_to(L * 0.26, gy * 0.45)
            c.curve_to(L * 0.42, gy * 0.65, L * 0.60, gy * 0.92, L * 0.90, gy)
            c.set_source_rgba(*p.line[:3], 0.60)
            c.set_line_width(max(1.2, L * 0.016))
            c.stroke()
    c.restore()
    st.line(c, _cat(out[1:-1], 4), 2.9, getattr(st, "ink", p.line), 0.88)
    if fade:
        _root_fade(c, L * 0.02, L * 0.20)
    else:
        c.pop_group_to_source()
        c.paint()
    c.restore()


def _front(c, st, x, y, L, ang, pal, dark=0.0, seed=2210, squeeze=1.0):
    """Front flipper from its root along `ang`: a short broad hand with five claws. Open at the shoulder: no seam."""
    p = _dim(pal, dark)
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(squeeze, 1)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    pts = [(-0.12 * L, -0.15 * L), (0.18 * L, -0.19 * L), (0.50 * L, -0.20 * L), (0.80 * L, -0.17 * L), (0.97 * L, -0.08 * L), (1.0 * L, 0.02 * L),
           (0.92 * L, 0.12 * L), (0.72 * L, 0.19 * L), (0.42 * L, 0.18 * L), (0.12 * L, 0.17 * L), (-0.12 * L, 0.13 * L)]
    path = lambda cc: smooth_path(cc, pts, closed=True)
    for k in range(5):                                       # claws first, so they grow from under the skin
        a = (0.985 - 0.016 * (k - 1.5) ** 2) * L
        yy = (-0.105 + 0.052 * k) * L
        c.move_to(a - 0.06 * L, yy - 0.020 * L)
        c.curve_to(a + 0.04 * L, yy - 0.022 * L, a + 0.08 * L, yy, a + 0.105 * L, yy + 0.022 * L)
        c.curve_to(a + 0.05 * L, yy + 0.024 * L, a, yy + 0.022 * L, a - 0.06 * L, yy + 0.020 * L)
        c.close_path()
        c.set_source_rgba(*CLAW)
        c.fill()
    _solid(c, path, p.base)
    st.fill_only(c, path, p, 0.5 * L, 0, 0.5 * L, seed=seed)
    st.line(c, _cat(pts[1:-1], 4), 2.9, getattr(st, "ink", p.line), 0.85)
    for k in range(4):
        yy = (-0.09 + 0.06 * k) * L
        c.move_to(0.50 * L, yy * 0.9)
        c.line_to(0.88 * L, yy)
        c.set_source_rgba(*p.line[:3], 0.40)
        c.set_line_width(max(1.1, L * 0.014))
        c.stroke()
    _root_fade(c, -L * 0.10, L * 0.22)
    c.restore()


# ---------------------------------------------------------------- head
MZ = 1.0                                                       # how far the muzzle stands out, in head radii


def _head_paths(R, yaw):
    sy = math.sin(yaw)
    return [lambda cc: ellipse(cc, -0.04 * R * sy, -0.02 * R, R * lerp(1.0, 1.06, sy), R * 0.94, 0),             # skull
            lambda cc: ellipse(cc, 0.56 * R * sy, 0.08 * R, R * 0.68, R * 0.62, 0.30 * sy),                      # bridge of the nose
            lambda cc: ellipse(cc, MZ * R * sy, 0.31 * R, R * lerp(0.62, 0.47, sy), R * 0.48, 0.06 * sy),        # muzzle
            lambda cc: ellipse(cc, 0.66 * R * sy, 0.58 * R, R * lerp(0.46, 0.54, sy), R * 0.36, -0.10 * sy)]     # chin


def _face(c, st, R, yaw, eye, pal, blink=False, look=(0.0, 0.0), mouth=0.0, happy=0.4, mum=False):
    """Everything on the head, in head coords (the head shape itself is part of the body silhouette)."""
    sy = math.sin(yaw)
    mx, my = MZ * R * sy, 0.31 * R
    mrx, mry = R * lerp(0.62, 0.47, sy), R * 0.48

    def on_skull(a, el, k=0.93):
        f = yaw + a
        return math.sin(f) * R * k * math.cos(el) - 0.02 * R * sy, -math.sin(el) * R * 0.94, math.cos(f)

    def on_muzzle(a, dy):
        f = yaw + a
        return mx + math.sin(f) * mrx * math.sqrt(max(0.05, 1 - (dy * 0.9) ** 2)), my + dy * mry, math.cos(f)

    def glow(x, y, rad, col, a, sx=1.0):
        c.save()
        c.translate(x, y)
        c.scale(sx, 1)
        g = cairo.RadialGradient(0, 0, 0, 0, 0, rad)
        g.add_color_stop_rgba(0, *col[:3], a)
        g.add_color_stop_rgba(0.55, *col[:3], a * 0.6)
        g.add_color_stop_rgba(1, *col[:3], 0)
        c.arc(0, 0, rad, 0, TAU)
        c.set_source(g)
        c.fill()
        c.restore()
    c.save()
    for p in _head_paths(R, yaw):
        p(c)
    c.clip()
    for a in (-0.70, 0.70):                                  # a darker mask round the eyes
        ex, ey, z = on_skull(a, 0.10)
        if z > -0.2:
            glow(ex, ey, R * 0.52, pal.dark, 0.75, max(0.45, z))
    for a in (-0.42, 0.42):                                  # the two whisker pads
        px, py, z = on_muzzle(a, 0.12)
        if z > -0.25:
            glow(px, py, mry * 0.80, pal.light, 0.85, max(0.5, 0.4 + 0.6 * max(0, z)))
    glow(0.2 * R * sy, -0.55 * R, 0.62 * R, pal.light, 0.5)   # forehead
    r_ = rng(2212)                                           # short fur, lying back from the nose
    for _ in range(90):
        a, d = r_.uniform(0, TAU), R * math.sqrt(r_.random())
        x_, y_ = math.cos(a) * d - 0.05 * R * sy, math.sin(a) * d * 0.95
        dx, dy = x_ - mx, y_ - my
        q = math.hypot(dx, dy) or 1
        ln = R * r_.uniform(0.07, 0.14)
        c.move_to(x_, y_)
        c.line_to(x_ + dx / q * ln, y_ + dy / q * ln)
        c.set_source_rgba(*(pal.light if r_.random() < 0.6 else pal.dark)[:3], r_.uniform(0.15, 0.35))
        c.set_line_width(R * 0.022)
        c.stroke()
    c.restore()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    # ---- mouth: a curve wrapped round the muzzle, under the pads
    if mouth > 0.04:
        gx, gy, _ = on_muzzle(-0.05 - 0.35 * sy, 0.80)
        op = mouth * R * 0.34
        ellipse(c, gx - 0.10 * R * sy, gy + op * 0.55, mrx * lerp(0.55, 0.62, sy), op, -0.12 * sy)
        c.set_source_rgba(*hexc("#7c2f38"))
        c.fill_preserve()
        c.set_source_rgba(*INK[:3], 0.9)
        c.set_line_width(R * 0.04)
        c.stroke()
        ellipse(c, gx - 0.12 * R * sy, gy + op * 0.95, mrx * 0.36, op * 0.45, -0.1 * sy)
        c.set_source_rgba(*hexc("#e58d92"))
        c.fill()
    pts = []
    for i in range(-12, 13):
        a = i / 12 * 1.30
        dip = -0.16 * math.exp(-(a / 0.16) ** 2) + 0.15 * math.sin(min(abs(a), 1.2) * 1.9)
        x_, y_, z = on_muzzle(a, 0.62 + dip - (0.14 + 0.35 * happy) * max(0.0, abs(a) - 0.72))
        if z > -0.05:
            pts.append((x_, y_))
    if len(pts) > 2:
        c.move_to(*pts[0])
        for q in pts[1:]:
            c.line_to(*q)
        c.set_source_rgba(*INK[:3], 0.85)
        c.set_line_width(R * 0.042)
        c.stroke()
    # ---- nose: broad, blunt and furry, part of the muzzle; two open slits (clipped to the head: never a ball on the end)
    c.save()
    for p in _head_paths(R, yaw):
        p(c)
    c.clip()
    nx, ny, z = on_muzzle(0, -0.42)
    nw = mrx * lerp(0.56, 0.50, sy)
    nxx = nx - nw * 0.55 * sy
    glow(nxx, ny, nw * 1.25, pal.dark, 0.95, 1.0)
    smooth_path(c, [(nxx - nw * 0.9, ny - mry * 0.10), (nxx - nw * 0.4, ny - mry * 0.30), (nxx + nw * 0.4, ny - mry * 0.30), (nxx + nw * 0.95, ny - mry * 0.08),
                    (nxx + nw * 0.62, ny + mry * 0.26), (nxx, ny + mry * 0.36), (nxx - nw * 0.62, ny + mry * 0.24)], closed=True)
    c.set_source_rgba(*mix(pal.dark, INK, 0.35)[:3], 0.80)
    c.fill()
    ellipse(c, nxx - nw * 0.1, ny - mry * 0.19, nw * 0.5, mry * 0.05, 0)
    c.set_source_rgba(1, 1, 1, 0.20)
    c.fill()
    for m in (-1, 1):
        if sy > 0.86 and m > 0:
            continue
        qx = nxx + m * nw * 0.42 if sy < 0.86 else nxx + nw * 0.12
        c.move_to(qx + m * nw * 0.24, ny - mry * 0.08)
        c.curve_to(qx + m * nw * 0.02, ny - mry * 0.06, qx - m * nw * 0.14, ny + mry * 0.04, qx - m * nw * 0.10, ny + mry * 0.18)
        c.set_source_rgba(0.04, 0.02, 0.02, 0.95)
        c.set_line_width(R * 0.070)
        c.stroke()
    c.restore()
    # ---- whiskers: rows of dots on the pads, long soft bristles
    wcol = hexc("#f0e6d4") if sum(pal.base[:3]) < 1.2 else hexc("#4a3c32")
    for a0, side in ((-0.50, -1), (0.50, 1)):
        for j in range(3):
            for k in range(3):
                px, py, z = on_muzzle(a0 + side * 0.14 * k, -0.02 + 0.22 * j)
                if z < -0.1:
                    continue
                c.arc(px, py, R * 0.018, 0, TAU)
                c.set_source_rgba(*INK[:3], 0.7)
                c.fill()
                if (j + k) % 2 == 0 or k == 2:
                    ln = R * (0.66 + 0.12 * k)
                    ex = px + ln * (lerp(-1.0, -0.62, sy) if side < 0 else lerp(1.0, 0.55, sy))
                    ey = py + R * (0.04 + 0.16 * j + 0.22 * sy)
                    c.move_to(px, py)
                    c.curve_to(lerp(px, ex, 0.4), py - R * 0.03, lerp(px, ex, 0.8), lerp(py, ey, 0.5), ex, ey + R * 0.10)
                    c.set_source_rgba(*wcol[:3], 0.75)
                    c.set_line_width(max(1.0, R * 0.018))
                    c.stroke()
    # ---- eyes
    for a in (0.70, -0.70):
        ex, ey, z = on_skull(a, 0.10)
        if z < 0.16:
            continue
        f = clamp(0.30 + 0.75 * z, 0.45, 1.0)
        r = eye * R
        c.save()
        c.translate(ex, ey)
        c.scale(f, 1)
        if blink:
            c.move_to(-r * 1.05, -r * 0.05)
            c.curve_to(-r * 0.4, r * 0.55, r * 0.4, r * 0.55, r * 1.05, -r * 0.05)
            c.set_source_rgba(*hexc("#0c0807"))
            c.set_line_width(max(2.2, r * 0.22))
            c.stroke()
        else:
            ellipse(c, 0, 0, r * 1.16, r * 1.20)              # a wet rim, lighter than the fur, so the eye reads on a black coat
            c.set_source_rgba(*mix(pal.light, pal.base, 0.35)[:3], 0.85)
            c.fill()
            g = cairo.RadialGradient(0, r * 0.45, 0, 0, 0, r * 1.05)
            g.add_color_stop_rgba(0, *hexc("#5a3d33"))
            g.add_color_stop_rgba(0.55, *hexc("#241614"))
            g.add_color_stop_rgba(1, *hexc("#0b0708"))
            ellipse(c, 0, 0, r * 1.04, r * 1.08)
            c.set_source(g)
            c.fill()
            lx, ly = look[0] * r * 0.16, look[1] * r * 0.16
            c.arc(-r * 0.30 + lx, -r * 0.38 + ly, r * 0.30, 0, TAU)
            c.set_source_rgba(1, 1, 1, 0.95)
            c.fill()
            c.arc(r * 0.32 + lx, r * 0.30 + ly, r * 0.13, 0, TAU)
            c.set_source_rgba(1, 1, 1, 0.7)
            c.fill()
            c.arc(0, 0, r * 1.06, math.pi * 1.08, math.pi * 1.92)      # soft upper lid
            c.set_source_rgba(*pal.line[:3], 0.95)
            c.set_line_width(r * 0.20)
            c.stroke()
        c.restore()
        for k in range(3):                                   # the bristles above the eye
            bx, by = ex + (k - 1) * r * 0.42 * f, ey - r * 1.62
            c.move_to(bx, by)
            c.curve_to(bx + (k - 1) * 1.5, by - r * 0.4, bx + (k - 1) * r * 0.3, by - r * 0.6, bx + (k - 0.6) * r * 0.5, by - r * 0.85)
            c.set_source_rgba(*wcol[:3], 0.8)
            c.set_line_width(max(1.0, R * 0.018))
            c.stroke()
    if sy > 0.45:                                            # the ear is a pinhole, no flap
        hx, hy, z = on_skull(-1.72, 0.02)
        ellipse(c, hx, hy, R * 0.035, R * 0.055, 0.3)
        c.set_source_rgba(*INK[:3], 0.75)
        c.fill()


# ---------------------------------------------------------------- coat
def _form(c, body, pal, belly=0.35, wet=0.0):
    """Soft volume: light along the back, shade low on the side, a pale belly. Called inside the body clip."""
    for i in range(7):
        body.path(c, 0.10 + 0.08 * i, 0.94 - 0.03 * i)
        c.set_source_rgba(*pal.light[:3], 0.070)
        c.fill()
    for i in range(8):
        body.path(c, -1.1, -0.34 - 0.07 * i)
        c.set_source_rgba(*pal.dark[:3], 0.085)
        c.fill()
    for i in range(5 if belly > 0 else 0):
        body.path(c, -1.1, -0.50 - 0.08 * i)
        c.set_source_rgba(*pal.light[:3], belly * 0.22)
        c.fill()
    for i in range(3 if wet > 0 else 0):
        body.path(c, 0.56 + 0.07 * i, 0.82 - 0.04 * i)
        c.set_source_rgba(1, 1, 1, 0.10 * wet)
        c.fill()


def _fur(c, body, pal, n, ln, seed, woolly=0.0, a=0.42):
    r = rng(seed)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for _ in range(int(n * 1.5)):
        u, v = r.uniform(0.02, 0.97), r.uniform(-0.96, 0.96)
        x, y = body.at(u, v)
        t = body.tangent(u) + math.pi + r.gauss(0, 0.16 + 0.25 * woolly) - 0.25 * v
        L = ln * r.uniform(0.6, 1.3)
        dx, dy = math.cos(t) * L, math.sin(t) * L
        c.move_to(x, y)
        c.curve_to(x + dx * 0.4, y + dy * 0.4 - L * 0.16 * woolly, x + dx * 0.8, y + dy * 0.7, x + dx, y + dy + L * 0.22 * woolly)
        col = pal.light if r.random() < (0.62 if v > -0.1 else 0.35) else pal.dark
        c.set_source_rgba(*col[:3], a * r.uniform(0.5, 1.0))
        c.set_line_width(r.uniform(1.0, 1.9) * (1 + 0.4 * woolly))
        c.stroke()


def _fade_neck(c, body, u0=0.74, u1=0.93):
    """Paint the group of body shading, melting away towards the head."""
    g = c.pop_group()
    a, b = body.at(u0), body.at(u1)
    m = cairo.LinearGradient(*a, *b)
    m.add_color_stop_rgba(0, 0, 0, 0, 1)
    m.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.set_source(g)
    c.mask(m)


def _folds(c, body, pal, us, depth, a=0.5, v0=-0.75, v1=0.62):
    """Creases of loose skin across the body."""
    for u in us:
        pts = [body.at(u - 0.018 * math.sin(math.pi * k / 8) * depth, lerp(v0, v1, k / 8)) for k in range(9)]
        for off, col, w, al in ((0, pal.line, 3.0, a), (3.4, pal.light, 3.2, a * 0.75)):
            for k in range(8):
                f = math.sin(math.pi * (k + 0.5) / 8)
                c.move_to(pts[k][0] - off, pts[k][1])
                c.line_to(pts[k + 1][0] - off, pts[k + 1][1])
                c.set_source_rgba(*col[:3], al * f)
                c.set_line_width(w * (0.35 + 0.65 * f))
                c.stroke()


def _patches(c, body, coat, seed=2230):
    """The black baby coat that is still on him (0 < coat < 1). It comes off in ragged patches, from the face back."""
    r = rng(seed)
    for _ in range(420):
        u, v = r.uniform(0.0, 0.95), r.uniform(-1.0, 1.0)
        th = clamp(0.10 + 0.88 * (1 - u) ** 0.75 + 0.10 * math.sin(v * 5 + u * 9) + r.gauss(0, 0.045), 0.04, 0.97)
        q = body.half(0.45) * r.uniform(0.12, 0.22)
        jig = [r.uniform(0.7, 1.5) for _ in range(8)]
        tone, tilt = r.random() * 0.5, r.uniform(-0.5, 0.5)
        k = clamp((th - coat) / 0.06)
        if k <= 0:
            continue
        x, y = body.at(u, v)
        q *= 0.35 + 0.65 * k
        smooth_path(c, [(x + math.cos(j * TAU / 8 + tilt) * q * 1.35 * jig[j], y + math.sin(j * TAU / 8 + tilt) * q * 0.8 * jig[j]) for j in range(8)], closed=True)
        c.set_source_rgba(*mix(BLACK.base, BLACK.dark, tone)[:3], 0.97)
        c.fill()
        if k < 1:                                            # loose tufts at the edge
            for j in range(3):
                a = 2.6 + 0.5 * j
                c.move_to(x, y)
                c.line_to(x + math.cos(a) * q * 1.9, y + math.sin(a) * q * 1.2)
                c.set_source_rgba(*BLACK.base[:3], 0.7 * k)
                c.set_line_width(2.2)
                c.stroke()


# ---------------------------------------------------------------- on land
UK = 6 / 8                                                     # u of the old body end once the neck is added


def _neck(line, head):
    """Run the body on into the head, so chest, throat and head are one curve."""
    (x0, y0, h0), (hx, hy, R) = line[-1], head
    return line + [(lerp(x0, hx, 0.55), lerp(y0, hy, 0.62), lerp(h0, R * 0.95, 0.52)), (hx, hy, R * 0.90)]


def _steps(phase):
    n = math.floor(phase)
    p = phase - n
    fc = n + ease(prog(p, 0.0, 0.46))                        # chest: heaved forward, then planted
    ft = n + ease(prog(p, 0.46, 0.96))                       # hind end: planted, then pulled up behind
    return ft, fc


def body_len(grow=0.0, mum=False):
    sp = COW if mum else _mixed(grow)
    return sp["head"][0] - sp["st"][0][0]


def _land(grow, mum, raise_, breathe, crawl, go):
    sp = COW if mum else _mixed(grow)
    L = body_len(grow, mum)
    n = len(sp["st"])
    hx, hy, R = sp["head"]
    ft = fc = lift = arch = 0.0
    if crawl is not None:
        ft, fc = _steps(crawl)
        p = crawl - math.floor(crawl)
        arch = (1 - (fc - ft)) * go
        lift = math.sin(math.pi * prog(p, 0.0, 0.50)) * go
    S = STRIDE * L
    k_up = ease(clamp(raise_))
    line = []
    for i, (x, h) in enumerate(sp["st"]):
        u = i / (n - 1)
        hh = h * (1 + 0.020 * breathe * math.sin(math.pi * clamp(u * 1.1)))
        y = -hh / 2
        y -= lift * 0.105 * L * ease(prog(u, 0.30, 0.95))
        y -= arch * 0.105 * L * math.sin(math.pi * prog(u, 0.04, 0.80)) ** 1.4
        nx = x + S * lerp(ft, fc, ease(prog(u, 0.10, 0.78)))
        nu = ease(prog(u, 0.52, 1.0))                        # the neck lifts
        y -= k_up * nu * h * (0.55 if mum else 0.62)
        nx -= k_up * nu * nu * h * 0.16
        line.append((nx, y, hh / 2 * (1 - 0.05 * lift)))
    tipx, tipy, _ = line[-1]
    gx, gy = hx - sp["st"][-1][0], hy + sp["st"][-1][1] / 2
    dx, dy = rot_pt(gx, gy, -0.62 * k_up)
    head = (tipx + dx, tipy + dy - k_up * R * 0.10, R)
    return sp, L, _Body(_neck(line, head), floor=-1.0), head, arch


def head_world(x, y, s, p=(0, 0), grow=0.0, mum=False, raise_=0.0, crawl=None, go=1.0, tilt=0.0):
    """World point of head-local p (in units of the head radius)."""
    _, _, _, (hx, hy, R), _ = _land(grow, mum, raise_, 0, crawl, go)
    dx, dy = rot_pt(p[0] * R, p[1] * R, tilt)
    return x + (hx + dx) * s, y + (hy + dy) * s


def hind_tip(x, y, s, grow=0.0, mum=False, crawl=None, go=1.0, k=0.6):
    """World point on the near back flipper (k along its length)."""
    sp, _, body, _, _ = _land(grow, mum, 0, 0, crawl, go)
    ax, ay = body.at(0.0, -0.1)
    return x + (ax - sp["hf"] * k) * s, y + ay * s


def draw(c, st, x, y, s=1.0, grow=0.0, coat=0.0, mum=False, raise_=0.0, yaw=0.75, tilt=0.0, blink=False, look=(0.0, 0.0), mouth=0.0,
         happy=0.4, breathe=0.0, crawl=None, go=1.0, wave=0.0, tail=0.0, wet=0.0, alpha=1.0, shadow=True, flip=False):
    """See the module docstring. yaw is 0..1 (1 = full side view)."""
    sp, L, body, (hx, hy, R), arch = _land(grow, mum, raise_, breathe, crawl, go)
    th = yaw * math.pi / 2
    pal = _pal(coat, mum)
    hpal = _pal(min(1.0, coat * 3.0), mum)
    c.save()
    c.translate(x, y)
    c.scale(-s if flip else s, s)
    c.push_group()
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    if shadow:
        st.shadow(c, (body.at(0)[0] + hx) / 2, 3, L * 0.62, L * 0.045, 0.30)
    # ---- back flippers: they only trail
    ax, ay = body.at(0.0, -0.05)
    idle = 0.05 * math.sin(tail * 1.3)
    hf = sp["hf"]
    bend = body.tangent(0.03)
    draw_flipper(c, st, ax + 6, ay - 4, hf * 0.96, math.pi - 0.14 + bend * 0.4 + idle * 1.4, 0.14 + 0.10 * max(0, math.sin(tail * 0.9)), pal,
                 dark=0.24)
    # ---- front flippers
    rx, ry = body.at(0.735 * UK, -0.40)
    ff = sp["ff"]
    walk = None
    if crawl is not None:                                    # planted while the chest is down, pushes back, swings forward
        p = crawl - math.floor(crawl)
        a = lerp(0.62, 2.25, ease(prog(p, 0.0, 0.30)))
        walk = lerp(0.9, lerp(a, 0.62, ease(prog(p, 0.30, 0.50))), clamp(go * 1.3))

    def on_ground(y0, L_, a, low):
        """Foreshortening: the hand splays towards us instead of sinking into the sand."""
        q = math.sin(a) * L_
        return clamp((low - y0) / q, 0.45, 1.0) if q > 1 else 1.0
    fa = lerp(0.50, 0.75, raise_) if walk is None else walk + 0.06
    _front(c, st, rx + ff * 0.34, ry, ff * 0.92, fa, pal, dark=0.30, seed=2211, squeeze=on_ground(ry, ff * 0.92, fa, -2))
    # ---- body + head: one silhouette
    heads = _head_paths(R, th)

    def placed(pf):
        def q(cc):
            cc.save()
            cc.translate(hx, hy)
            cc.rotate(tilt)
            pf(cc)
            cc.restore()
        return q

    def tail_stub(cc):
        tx, ty = body.at(0.0)
        ellipse(cc, tx - 6, ty, sp["st"][0][1] * 0.62, sp["st"][0][1] * 0.48, 0)
    paths = [body.path, tail_stub] + [placed(q) for q in heads]
    for q in paths:
        _solid(c, q, pal.base)
    st.silhouette(c, paths, pal, 0, -sp["st"][3][1] / 2, L * 0.42, seed=2203)
    c.save()
    for q in paths[:2]:
        q(c)
    c.clip()
    c.push_group()
    if 0 < coat < 1 and not mum:
        body.path(c, -1.2, 1.2)
        c.set_source_rgba(*SILVER.base)
        c.fill()
        _form(c, body, SILVER, 0.5)
        _fur(c, body, SILVER, 260, 13, 2205)
        _patches(c, body, coat)
        _form(c, body, pal, 0.1)
    else:
        wool = 0.0 if mum else 1 - coat
        _form(c, body, pal, 0.7 if (coat >= 1 or mum) else 0.12, wet)
        _fur(c, body, pal, 520 if mum else 380, lerp(13, 17, wool) * (1.35 if mum else 1), 2205, wool, 0.40)
    thin = 0.0 if mum else 1 - ease(clamp(grow))
    _folds(c, body, pal, (0.62, 0.68, 0.735) if mum else (0.66, 0.72), 1.0, 0.44)
    if thin > 0.02:
        _folds(c, body, pal, (0.12, 0.18, 0.25, 0.32, 0.41, 0.50), 1.2, 0.34 * thin, -0.7, 0.75)
    if arch > 0.02:
        _folds(c, body, pal, (0.45, 0.50), 1.6, 0.40 * min(1, arch * 1.4), -0.95, 0.2)
    _fade_neck(c, body)
    c.restore()
    # ---- head details
    c.save()
    c.translate(hx, hy)
    c.rotate(tilt)
    if 0 < coat < 1 and not mum:
        c.save()
        for q in heads:
            q(c)
        c.clip()
        g = cairo.RadialGradient(R * 0.3, 0, R * 0.7, R * 0.2, 0, R * 1.35)
        g.add_color_stop_rgba(0, *hpal.base[:3], 1)
        g.add_color_stop_rgba(1, *hpal.base[:3], 0)
        c.set_source(g)
        c.paint()
        c.restore()
    _face(c, st, R, th, sp["eye"], hpal, blink, look, mouth, happy, mum)
    c.restore()
    # ---- near flippers
    draw_flipper(c, st, ax + 4, ay + 2, hf, math.pi - 0.02 + bend * 0.4 + idle, 0.22 + 0.10 * max(0, math.sin(tail * 0.9 + 0.8)), pal, dark=0.06)
    if walk is None:                                         # head down: the hand lies back along the side; head up: he leans on it
        walk = lerp(lerp(2.75, 1.05, raise_), -0.9 + 0.35 * math.sin(tail * 7), ease(wave))
    _front(c, st, rx, ry, ff, walk, pal, dark=0.04, squeeze=on_ground(ry, ff, walk, 12))
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


# ---------------------------------------------------------------- swimming, side view
def _swim_line(beat, k, bend=0.0, R=52):
    """Centre line of the swimming body. In side view the sweep runs towards and away from us, so only a little shows."""
    out = []
    for i, (x, h) in enumerate(SWIM):
        u = i / (len(SWIM) - 1)
        y = 5.0 * k * (1 - u) ** 1.6 * math.sin(beat - 2.2 * (1 - u)) + bend * 60 * (u - 0.45) ** 2 * (1 if u > 0.45 else -0.6)
        out.append((x, y, h))
    return _neck(out, (194, 2 + bend * 14, R))


def swim_hind(x, y, s, ang, k=0.55):
    dx, dy = rot_pt(-264 - 112 * k, 0, ang)
    return x + dx * s, y + dy * s


def draw_swim(c, st, x, y, s=1.0, ang=0.0, beat=0.0, power=1.0, coat=1.0, mum=False, blink=False, look=(0.0, 0.0), happy=0.5, yaw=0.80,
              bend=0.0, mouth=0.0, alpha=1.0, flip=False):
    """Side view, heading right at ang = 0. Back flippers: the one making the stroke opens into a fan, the other folds."""
    pal = _pal(coat, mum)
    c.save()
    c.translate(x, y)
    c.scale(-1 if flip else 1, 1)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    R = 47 if mum else 52
    body = _Body(_swim_line(beat, power, bend, R))
    hx, hy = body.at(1.0)
    sw, vel = math.sin(beat), math.cos(beat)                 # sw: -1 away .. 1 towards us
    ax, ay = body.at(0.0)
    HF = 112
    sq = 1 - 0.30 * abs(sw) * power
    op_n = 0.18 + 0.82 * max(0.0, vel) * power               # near one opens on the stroke towards us, far one on the way back
    op_f = 0.18 + 0.82 * max(0.0, -vel) * power
    draw_flipper(c, st, ax + 8, ay - 3, HF * 0.97, math.pi + 0.10 + 0.05 * sw, op_f, pal, sq, dark=0.26)

    def placed(pf):
        def q(cc):
            cc.save()
            cc.translate(hx, hy)
            cc.rotate(-0.04)
            pf(cc)
            cc.restore()
        return q

    def stub(cc):
        ellipse(cc, ax - 4, ay, 16, 12.5)
    paths = [body.path, stub] + [placed(q) for q in _head_paths(R, yaw * math.pi / 2)]
    for q in paths:
        _solid(c, q, pal.base)
    st.silhouette(c, paths, pal, 0, 0, 220, seed=2204)
    c.save()
    body.path(c)
    stub(c)
    c.clip()
    c.push_group()
    _form(c, body, pal, 0.8, 0.8)
    _fur(c, body, pal, 260, 13, 2206, 0, 0.30)
    _folds(c, body, pal, (0.69, 0.74), 1.0, 0.34)
    _fade_neck(c, body)
    c.restore()
    c.save()
    c.translate(hx, hy)
    c.rotate(-0.04)
    _face(c, st, R, yaw * math.pi / 2, 0.17 if mum else 0.215, pal, blink, look, mouth, happy, mum)
    c.restore()
    draw_flipper(c, st, ax + 8, ay + 3, HF, math.pi - 0.08 + 0.05 * sw, op_n, pal, sq, dark=0.04)
    rx, ry = body.at(0.70 * UK, -0.50)
    _front(c, st, rx, ry, 78, 2.98 + 0.03 * math.sin(beat * 0.5), pal, dark=0.05)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


# ---------------------------------------------------------------- swimming, seen from his back
def _top_line(beat, power, turn=0.0, mum=False):
    out = []
    kx, kh = (1.36, 1.16) if mum else (1.0, 1.0)
    for i, (x, h) in enumerate(TOP):
        u = i / (len(TOP) - 1)
        amp = 46 * (1 - u) ** 2.0 + 20 * max(0.0, u - 0.45) ** 2     # the hind third swings, the head yaws a touch
        y = power * amp * math.sin(beat - 1.5 * (1 - u)) + turn * 70 * (u - 0.5) ** 2 * (1 if u > 0.5 else -1)
        out.append(((x - 150) * kx + 150, y, lerp(h * kh, h, ease(prog(u, 0.6, 1.0)))))
    x, y, h = out[-1]
    return out + [(x + 30, y + 0.5 * (y - out[-2][1]) * 0.4, 56), (x + 58, y + (y - out[-2][1]) * 0.4, 40)]


def _top_fan(body, beat, power):
    return body.tangent(0.02) + math.pi - 0.55 * power * math.cos(beat - 1.5)       # the fan trails the swing


def top_hind(x, y, s, ang, beat=0.0, power=1.0, k=0.5, side=-1, turn=0.0, mum=False):
    """World point on a back flipper in the view from above."""
    body = _Body(_top_line(beat, power, turn, mum))
    ax, ay = body.at(0.0)
    a = _top_fan(body, beat, power)
    dx, dy = rot_pt(ax + math.cos(a) * 118 * k, ay + math.sin(a) * 118 * k + side * 9, ang)
    return x + dx * s, y + dy * s


def draw_top(c, st, x, y, s=1.0, ang=0.0, beat=0.0, power=1.0, coat=1.0, mum=False, blink=False, turn=0.0, alpha=1.0):
    """Seen from his back, heading along +x at ang = 0 (ang = pi/2: diving straight down the frame)."""
    pal = _pal(coat, mum)
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    body = _Body(_top_line(beat, power, turn, mum))
    ax, ay = body.at(0.0)
    a0 = _top_fan(body, beat, power)
    hx, hy = body.at(0.80)
    ha = body.tangent(0.80)

    def skull(cc):
        cc.save()
        cc.translate(hx, hy)
        cc.rotate(ha)
        smooth_path(cc, [(-20, -52), (14, -54), (48, -45), (74, -35), (92, -24), (97, 0), (92, 24), (74, 35), (48, 45), (14, 54), (-20, 52)], closed=True)
        cc.restore()
    for side in (-1, 1):                                     # front flippers: flat against the sides
        fx, fy = body.at(0.74 * UK, -side * 0.86)
        _front(c, st, fx, fy, 76, body.tangent(0.7 * UK) + math.pi - side * 0.22, pal, dark=0.18)
    paths = [body.path, skull, lambda cc: ellipse(cc, ax, ay, 18, 15 * (1.15 if mum else 1))]
    for q in paths:
        _solid(c, q, pal.base)
    st.silhouette(c, paths, pal, 0, 0, 220, seed=2207)
    c.save()
    for q in paths:
        q(c)
    c.clip()
    c.push_group()
    for i in range(7):                                       # a darker saddle along the spine
        body.path(c, -0.62 + 0.08 * i, 0.62 - 0.08 * i)
        c.set_source_rgba(*pal.dark[:3], 0.055)
        c.fill()
    for v in (-1, 1):
        for i in range(5):
            a, b = sorted((v * 1.05, v * (0.70 + 0.07 * i)))
            body.path(c, a, b)
            c.set_source_rgba(*pal.dark[:3], 0.09)
            c.fill()
    _fur(c, body, pal, 300, 13, 2208, 0, 0.34)
    _folds(c, body, pal, (0.67, 0.72), 1.0, 0.34, -0.8, 0.8)
    for i in range(4):
        body.path(c, 0.16 + 0.05 * i, 0.46 - 0.04 * i)
        c.set_source_rgba(*pal.light[:3], 0.09)
        c.fill()
    _fade_neck(c, body, 0.72, 0.90)
    c.restore()
    for side, stroke in sorted(((-1, math.cos(beat - 1.5)), (1, -math.cos(beat - 1.5))), key=lambda q: q[1]):
        draw_flipper(c, st, ax + 16, ay + side * 5, 126, a0 - side * 0.10, 0.16 + 0.55 * max(0.0, stroke) * power, pal, 1.0,
                     dark=0.04 if stroke > 0 else 0.16)
    # ---- face from above: eyes out to the sides, broad muzzle, whiskers
    c.save()
    c.translate(hx, hy)
    c.rotate(ha)
    for m in (-1, 1):
        g = cairo.RadialGradient(36, m * 33, 0, 36, m * 33, 26)
        g.add_color_stop_rgba(0, *pal.dark[:3], 0.8)
        g.add_color_stop_rgba(1, *pal.dark[:3], 0)
        c.arc(36, m * 33, 26, 0, TAU)
        c.set_source(g)
        c.fill()
        if blink:
            c.move_to(25, m * 36)
            c.curve_to(32, m * 42, 42, m * 41, 47, m * 33)
            c.set_source_rgba(*INK)
            c.set_line_width(3)
            c.stroke()
        else:
            ellipse(c, 36, m * 35, 12.5, 9.6, -m * 0.35)
            c.set_source_rgba(*mix(pal.light, pal.base, 0.4)[:3], 0.9)
            c.fill()
            ellipse(c, 36, m * 35.5, 11, 8.4, -m * 0.35)
            c.set_source_rgba(*hexc("#120b0b"))
            c.fill()
            c.arc(39, m * 35.5 - 3, 2.9, 0, TAU)
            c.set_source_rgba(1, 1, 1, 0.95)
            c.fill()
        ellipse(c, 78, m * 15, 14, 11, 0)                    # whisker pads
        c.set_source_rgba(*pal.light[:3], 0.5)
        c.fill()
        c.move_to(88, m * 4)
        c.curve_to(86, m * 7, 82, m * 9, 78, m * 8)
        c.set_source_rgba(0.04, 0.02, 0.02, 0.9)
        c.set_line_width(3.4)
        c.stroke()
        for k in range(4):
            c.move_to(80 - 5 * k, m * (17 + 2 * k))
            c.curve_to(82 - 9 * k, m * (34 + 2 * k), 72 - 12 * k, m * (46 + 2 * k), 58 - 14 * k, m * (56 + 2 * k))
            c.set_source_rgba(*hexc("#f0e6d4")[:3], 0.65)
            c.set_line_width(1.3)
            c.stroke()
    c.restore()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()
