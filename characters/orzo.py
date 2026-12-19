"""ORZO, the roundworm (male). A tiny free-living sea nematode of the genus *Chromadora*, one of the kinds found on
loggerhead shells. Small, plucky, hangs on tight. Not a parasite: he never goes inside anyone.

Must-haves (after published descriptions of *Chromadora*, about 0.7 to 0.8 mm long):
  1. one long, slim, smooth tube, thickest in the middle, tapering to both ends: NO segments, NO legs
  2. a blunt, rounded head with a few very short hairs round the mouth
  3. a cone-shaped tail that ends in a tiny spout: the glue comes out there
  4. extremely fine rings of dots in the skin, and a faint line of dots along each side (texture, never segments)
  5. two small rusty-red eye spots behind the head (real ones have them): his eyes sit there
  6. see-through enough to show a thin gut, golden-green from the algae film he grazes
  7. he bends only in flat S-curves, up and down his length, and cannot stretch like an earthworm

draw(c, st, pts, w, ...)      along any path: pts from tail to head, w = greatest half-width in px
wave(x, y, L, ang, phase, amp, waves)  -> points for a worm swimming or crawling with its middle at (x, y)
hold(x, y, L, ang, t, wind)            -> points for a worm whose tail tip is glued at (x, y) and whose body sways
helpers: head_of(pts) = (x, y, angle); draw_glue(c, x, y, r, k); WIDTH = half-width as a share of length
"""
import math

import cairo

from engine.core import TAU, Palette, clamp, ellipse, hexc, lerp, shade

NAME = "Orzo"
SPECIES = "roundworm"
WIDTH = 0.034                                  # half-width / length; real ones are a little slimmer still
SKIN = Palette("#f3dca0", "#fff4d2", "#cf9f58", "#6b4522")
GUT = hexc("#a9a548")
EYE_SPOT = hexc("#b4502c")


def wave(x, y, L, ang=0.0, phase=0.0, amp=0.085, waves=1.45, n=180, head_k=0.75):
    """A travelling S-curve, kept at constant length; the wave runs from head to tail, as it does in real ones."""
    pts, px, py = [(0.0, 0.0)], 0.0, 0.0
    ds = L / (n - 1)
    k = waves * TAU / L
    for i in range(1, n):
        s = i * ds
        a = amp * L * k * (1.0 if s < L * 0.8 else lerp(1, head_k, (s / L - 0.8) / 0.2)) * math.cos(k * s + phase)
        px += math.cos(a) * ds
        py += math.sin(a) * ds
        pts.append((px, py))
    mx, my = sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n
    ca, sa = math.cos(ang), math.sin(ang)
    return [(x + (a - mx) * ca - (b - my) * sa, y + (a - mx) * sa + (b - my) * ca) for a, b in pts]


def hold(x, y, L, ang=-0.5, t=0.0, wind=0.0, n=180, curl=0.55, sp=1.0):
    """Tail tip glued at (x, y). wind 0 = looks about, swaying; 1 = a current pulls him out straight along +x."""
    pts, px, py = [(x, y)], x, y
    ds = L / (n - 1)
    for i in range(1, n):
        u = i / (n - 1)
        calm = ang + curl * math.sin(u * 4.2 + t * 1.3 * sp) * (0.35 + 0.65 * u) + 0.16 * math.sin(t * 0.8 * sp + 1)
        blown = -0.16 * (1 - u) ** 2 + 0.16 * math.sin(u * 7.5 - t * 9.0) * (0.25 + 0.75 * u)
        a = lerp(calm, blown, wind)
        px += math.cos(a) * ds
        py += math.sin(a) * ds
        pts.append((px, py))
    return pts


def head_of(pts):
    (x0, y0), (x1, y1) = pts[-14], pts[-1]
    return x1, y1, math.atan2(y1 - y0, x1 - x0)


def _half(u, w):
    """Half-width along the body: u 0 tail tip .. 1 head."""
    if u < 0.22:
        return w * lerp(0.10, 0.80, math.sin(u / 0.22 * math.pi / 2) ** 0.9)
    if u < 0.5:
        return w * lerp(0.80, 1.0, math.sin((u - 0.22) / 0.28 * math.pi / 2))
    if u < 0.958:
        return w * lerp(1.0, 0.84, ((u - 0.5) / 0.458) ** 1.6)
    return w * 0.84 * math.sqrt(max(0.0, 1 - ((u - 0.958) / 0.042) ** 2.2))


def draw_glue(c, x, y, r, k=1.0):
    """The drop of glue under his tail tip."""
    if k <= 0:
        return
    ellipse(c, x, y + r * 0.15, r * 1.5 * k, r * 0.62 * k)
    g = cairo.RadialGradient(x - r * 0.5, y - r * 0.2, 0, x, y, r * 1.6)
    g.add_color_stop_rgba(0, 1, 1, 0.96, 0.98)
    g.add_color_stop_rgba(1, *hexc("#e9c98a")[:3], 0.92)
    c.set_source(g)
    c.fill_preserve()
    c.set_source_rgba(*SKIN.line[:3], 0.8)
    c.set_line_width(max(1.2, r * 0.12))
    c.stroke()


def draw(c, st, pts, w, blink=False, look=(0.0, 0.0), happy=0.8, face=True, alpha=1.0, eyes=1.0, munch=0.0, flip=False):
    """pts from tail tip to head. flip=True puts the face on the other side of the body (when he heads left)."""
    m = len(pts) - 1                                                      # finer steps at the two ends, so they come out round
    us = [0.12 * k / 8 for k in range(8)] + [lerp(0.12, 0.90, k / 46) for k in range(46)] + [0.90 + 0.10 * math.sin(k / 18 * math.pi / 2) for k in range(19)]
    pts = [tuple(lerp(pts[min(m - 1, int(u * m))][j], pts[min(m - 1, int(u * m)) + 1][j], u * m - min(m - 1, int(u * m))) for j in (0, 1)) for u in us]
    n = len(pts)
    nr = []
    for i in range(n):
        a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        nr.append((-(b[1] - a[1]) / d, (b[0] - a[0]) / d))
    hw = [_half(u, w) for u in us]
    if alpha < 1:
        c.push_group()
    c.save()
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    L = [(p[0] + q[0] * h, p[1] + q[1] * h) for p, q, h in zip(pts, nr, hw)]
    R = [(p[0] - q[0] * h, p[1] - q[1] * h) for p, q, h in zip(pts, nr, hw)]

    def body(cc):
        cc.move_to(*L[0])
        for p in L[1:]:
            cc.line_to(*p)
        for p in R[::-1]:
            cc.line_to(*p)
        cc.close_path()
    ink = clamp(w * 0.13, 1.0, 4.2)
    body(c)
    c.set_source_rgba(*SKIN.line)
    c.set_line_width(ink * 2)
    c.stroke()
    body(c)
    c.set_source_rgba(*SKIN.base)
    c.fill()
    c.save()
    body(c)
    c.clip()
    flat = [(p[0], p[1]) for p in pts]

    def along(off, width, col, a, i0=0, i1=n):
        c.move_to(flat[i0][0] + nr[i0][0] * hw[i0] * off, flat[i0][1] + nr[i0][1] * hw[i0] * off)
        for i in range(i0 + 1, i1):
            c.line_to(flat[i][0] + nr[i][0] * hw[i] * off, flat[i][1] + nr[i][1] * hw[i] * off)
        c.set_source_rgba(*col[:3], a)
        c.set_line_width(width)
        c.stroke()
    sgn = -1 if flip else 1                                               # shade the underside: 'down' follows the body
    along(0.86 * sgn, w * 0.62, SKIN.dark, 0.34)
    along(0.98 * sgn, w * 0.30, SKIN.dark, 0.30)
    along(-0.62 * sgn, w * 0.40, SKIN.light, 0.75)
    g0, g1 = 9, 52                                 # the gut shows through
    along(0.10 * sgn, w * 0.52, GUT, 0.40, g0, g1)
    along(0.10 * sgn, w * 0.24, shade(GUT, -0.25), 0.45, g0, g1)
    if w > 7:                                                             # rings of dots: a texture, far too fine to be segments
        step = max(3.4, w * 0.17)
        d, acc = 0.0, 0.0
        dots = []
        for i in range(1, n):
            seg = math.dist(pts[i], pts[i - 1])
            while acc + step < d + seg:
                acc += step
                f = (acc - d) / seg
                x, y = lerp(pts[i - 1][0], pts[i][0], f), lerp(pts[i - 1][1], pts[i][1], f)
                h = lerp(hw[i - 1], hw[i], f)
                for q in (-0.78, -0.5, -0.2, 0.2, 0.5, 0.78):
                    dots.append((x + nr[i][0] * h * q, y + nr[i][1] * h * q))
            d += seg
        for x, y in dots:
            c.rectangle(x, y, 1.5, 1.5)
        c.set_source_rgba(*SKIN.line[:3], 0.20)
        c.fill()
    c.restore()
    # ---- head: hairs, eyes, mouth
    hx, hy, a = head_of(pts)
    c.translate(hx, hy)
    c.rotate(a)
    if flip:
        c.scale(1, -1)
    r = w * 0.82
    if w > 6:
        for q, ln in ((-0.62, 0.34), (-0.3, 0.30), (0.3, 0.30), (0.62, 0.34)):
            c.move_to(-r * 0.22 * abs(q) * 2, q * r)
            c.line_to(-r * 0.22 * abs(q) * 2 + r * ln, q * r * 1.45)
        c.set_source_rgba(*SKIN.line[:3], 0.9)
        c.set_line_width(max(1.1, w * 0.055))
        c.stroke()
    if face:
        ex, ey, er = -r * 1.12, -r * 0.16, r * 0.46 * eyes
        ellipse(c, ex - r * 0.05, ey + r * 0.05, er * 1.45, er * 1.45)    # the rusty eye spot he really has
        c.set_source_rgba(*EYE_SPOT[:3], 0.55)
        c.fill()
        if blink:
            c.move_to(ex - er, ey)
            c.curve_to(ex - er * 0.4, ey + er * 0.6, ex + er * 0.4, ey + er * 0.6, ex + er, ey)
            c.set_source_rgba(*SKIN.line)
            c.set_line_width(max(1.5, er * 0.28))
            c.stroke()
        else:
            c.arc(ex + look[0] * er * 0.2, ey + look[1] * er * 0.2, er, 0, TAU)
            c.set_source_rgba(0.10, 0.05, 0.03, 1)
            c.fill()
            for dx, dy, q in ((0.28, -0.34, 0.34), (-0.28, 0.30, 0.15)):
                c.arc(ex + look[0] * er * 0.2 + dx * er, ey + look[1] * er * 0.2 + dy * er, er * q, 0, TAU)
                c.set_source_rgba(1, 1, 1, 0.95)
                c.fill()
        mx, my = -r * 0.50, r * 0.40                                      # mouth: right at the front end
        if munch > 0.05:
            ellipse(c, mx + r * 0.12, my - r * 0.02, r * 0.17, r * 0.20 * munch)
            c.set_source_rgba(0.35, 0.14, 0.08, 1)
            c.fill()
        else:
            c.move_to(mx - r * 0.26, my)
            c.curve_to(mx - r * 0.10, my + r * 0.26 * happy, mx + r * 0.16, my + r * 0.22 * happy, mx + r * 0.28, my - r * 0.10 * happy)
            c.set_source_rgba(*SKIN.line)
            c.set_line_width(max(1.4, w * 0.075))
            c.stroke()
        ellipse(c, ex - er * 0.2, ey + er * 1.9, er * 0.6, er * 0.34)
        c.set_source_rgba(1.0, 0.50, 0.42, 0.40)
        c.fill()
    c.restore()
    if alpha < 1:
        c.pop_group_to_source()
        c.paint_with_alpha(alpha)
