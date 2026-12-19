"""LICORICE — the millipede (Orthoporus dorsovittatus, female), about 10 cm long and 6 mm thick. Glossy black like a licorice
string, with a soft blue shine, warm brown seams between her rings and a fringe of fine brown legs. Slow, polite,
would much rather be left alone.

Must-haves (checked against photos of this species and of other Orthoporus):
  1. One long, round, even tube of about fifty-five hard rings, blunt at both ends; every ring slides a little into the next.
  2. A plain, legless first ring like a collar behind the head; one pair of legs on each of the next three rings, TWO pairs on
     all the others, none on the very last ones.
  3. Legs are short (about half her thickness), fine, close together under the belly line; they move in waves that run
     forward along the body, never in step.
  4. A small round head tucked under the collar, a patch of eye spots on each side, two short antennae that bend down like elbows
     and tap the ground.
  5. Bothered, she winds up into a flat spiral: head in the middle, legs on the inside, hard back outwards.
  6. One tiny gland opening low on each side of most rings: that is where the dark liquid comes out, never from the mouth.
  7. She has no waist, no tail fork and no sting, and she never runs.

draw(c, st, pts, w, ...) — along a path (list of points, HEAD FIRST), w = her thickness in px. side: +1 when she heads right, -1 when she
      heads left (path(mirror=True)), so her belly and legs stay underneath. Use path() for pts.
      phase (leg waves, radians), still (0..1 legs tucked), ooze (0..1 drops along her sides), feel (antenna phase), blink, face
path(x, y, w, curl, ang, wave, t) — curl 0 walking .. 1 flat spiral; (x, y) = her middle, ang = heading of her tail end (it stays
      put while she winds up from the head); LEN = length / w. mirror=True walks to the left instead (legs stay below).
      pin=0..1 holds that point of her body at (x, y): for a hand or a mouth that grips her.
Draw her at true size beside the others (about a quarter of Coconut's head-and-body length) and show her face in close-ups.
"""
import math

import cairo

from engine.core import TAU, Palette, clamp, ease, ellipse, hexc, lerp, mix, rng, shade, smooth_path

NAME = "Licorice"
SPECIES = "millipede"
SHELL = Palette("#2b2730", "#6f7390", "#17141b", "#0d0b10")
SEAM = hexc("#8a5634")
LEG = Palette("#7a4a35", "#a8735a", "#4d2c20", "#2a1812")
OOZE = hexc("#6b3f14")
PALE = Palette("#8d8784", "#c5c0bb", "#6c6663", "#45403e")      # an empty, dried-out shell
RINGS = 55
LEN = 17.0                      # body length / thickness


FRONT = 0.45                    # how soft the bend is that travels down her while she winds up (share of her length)


def path(x, y, w, curl=0.0, ang=0.0, wave=0.0, t=0.0, mirror=False, n=160, length=LEN, anchor=0.5, pin=None):
    """Head-first points. The head winds up first and rolls in along the rest of the body, which keeps its direction: `ang` is
    the heading of her TAIL END, so she never turns round like a clock hand while she curls or uncurls.
    (x, y) = a point `anchor` along a walking body, sliding to the middle of the whole body as she winds up.
    pin = 0 head .. 1 tail: hold that point of the body at (x, y) instead, pointing along `ang` (a hand or lips grip her there)."""
    L = length * w
    ds = L / (n - 1)
    pitch = 1.22 * w                                         # one turn of the spiral lies beside the last
    pts, a, wound, head = [(0.0, 0.0)], 0.0, 0.0, [0.0]
    for i in range(1, n):
        s = i * ds
        r_ = math.sqrt((0.60 * w) ** 2 + s * pitch / math.pi)
        local = clamp((curl * (1 + FRONT) - s / L) / FRONT) if curl < 1 else 1.0      # the head end winds first
        k = ease(local) / r_ + (1 - curl) * wave / w * 0.10 * math.sin(s / L * TAU * 1.15 + t)
        a += k * ds
        wound += ease(local) / r_ * ds                       # how far the winding alone has turned her
        head.append(a)
        pts.append((pts[-1][0] - math.cos(a) * ds, pts[-1][1] + math.sin(a) * ds))     # body trails behind the head (heading +x)
    if pin is not None:
        i0 = int(round(pin * (n - 1)))
        (ox, oy), still = pts[i0], head[i0]
    else:
        i0 = int(anchor * (n - 1))
        k = ease(curl * 3)                                   # the middle of all her weight stays where it is
        ox, oy = lerp(pts[i0][0], sum(p[0] for p in pts) / n, k), lerp(pts[i0][1], sum(p[1] for p in pts) / n, k)
        still = wound + (a - wound) * k
    ca, sa = math.cos(ang + still), math.sin(ang + still)
    out = []
    for px, py in pts:
        px, py = px - ox, py - oy
        qx, qy = px * ca - py * sa, px * sa + py * ca
        out.append((x - qx if mirror else x + qx, y + qy))
    return out


def _resample(pts, n):
    d = [0.0]
    for a, b in zip(pts, pts[1:]):
        d.append(d[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    out, j = [], 0
    for i in range(n):
        s = d[-1] * i / (n - 1)
        while j < len(d) - 2 and d[j + 1] < s:
            j += 1
        f = (s - d[j]) / ((d[j + 1] - d[j]) or 1)
        a, b = pts[j], pts[j + 1]
        dx, dy = b[0] - a[0], b[1] - a[1]
        q = math.hypot(dx, dy) or 1
        out.append((lerp(a[0], b[0], f), lerp(a[1], b[1], f), dx / q, dy / q))
    return out


def _half(u):
    """Half-thickness along the body (0 head .. 1 tail), as a share of w."""
    if u < 0.03:
        return 0.5 * lerp(0.86, 0.96, u / 0.03)
    if u > 0.93:
        return 0.5 * lerp(1.0, 0.55, ((u - 0.93) / 0.07) ** 1.6)
    return 0.5 * lerp(0.96, 1.0, clamp((u - 0.03) / 0.1))


def ring_point(pts, i, v=0.0, w=20.0, side=1, rings=RINGS):
    """World point on ring i (0 = collar); v -1 back .. +1 belly."""
    q = _resample(pts, rings * 2 + 1)[min(2 * i + 1, rings * 2)]
    h = _half((i + 0.5) / rings) * w
    return q[0] + q[3] * h * v * side, q[1] - q[2] * h * v * side


def draw(c, st, pts, w, side=1, phase=0.0, still=0.0, ooze=0.0, feel=0.0, blink=False, face=True, alpha=1.0, pal=None, head=True,
         legs=True, glow=0.0, rings=RINGS):
    pal = pal or SHELL
    q = _resample(pts, rings * 2 + 1)
    small = w < 13
    c.save()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    if alpha < 1:
        c.push_group()

    def belly(k):                                            # unit vector to the belly side at half-ring k
        x, y, tx, ty = q[k]
        return ty * side, -tx * side

    def leg_row(far):
        for i in range(1, rings - 2):
            pairs = 1 if i < 4 else 2
            for j in range(pairs):
                k = min(2 * i + (1 if pairs == 1 else j * 1), rings * 2)
                x, y, tx, ty = q[k]
                nx, ny = belly(k)
                h = _half(k / (2 * rings)) * w
                wv = math.sin(phase + (2 * i + j) * 0.50 + (0.9 if far else 0.0))
                lift = max(0.0, math.cos(phase + (2 * i + j) * 0.50 + (0.9 if far else 0.0)))
                g = 1 - still
                ln = w * lerp(0.26, 0.50, g) * (0.8 if i < 4 else 1.0) * (1 - 0.25 * lift * g)
                sw = -0.34 * wv * g * w * 0.5 - (0.22 * w * still)
                x0, y0 = x + nx * h * 0.80, y + ny * h * 0.80
                kx, ky = x0 + nx * (ln * 0.55 + h * 0.2) - tx * (sw * 0.25 + 0.06 * w), y0 + ny * (ln * 0.55 + h * 0.2) - ty * (sw * 0.25 + 0.06 * w)
                ex, ey = x0 + nx * (ln + h * 0.2) - tx * sw, y0 + ny * (ln + h * 0.2) - ty * sw
                if not small:
                    c.move_to(x0, y0)
                    c.line_to(kx, ky)
                    c.line_to(ex, ey)
                    c.set_source_rgba(*LEG.line[:3], 0.9)
                    c.set_line_width(w * 0.066 + 1.0)
                    c.stroke()
                c.move_to(x0, y0)
                c.line_to(kx, ky)
                c.line_to(ex, ey)
                c.set_source_rgba(*(shade(LEG.base, -0.35) if far else LEG.base))
                c.set_line_width(max(0.9, w * 0.066))
                c.stroke()
    if legs:
        leg_row(True)
    # ---- head first (it sits under the collar)
    hx, hy, htx, hty = q[0]
    hn = belly(0)
    fx, fy = -htx, -hty                                      # forward
    R = w * 0.40
    cx, cy = hx + fx * R * 0.45 + hn[0] * R * 0.28, hy + fy * R * 0.45 + hn[1] * R * 0.28

    def antenna(m):
        a = 0.35 * math.sin(feel + m * 1.7)
        bx, by = cx + fx * R * 0.65 - hn[0] * R * 0.1, cy + fy * R * 0.65 - hn[1] * R * 0.1
        ang = math.atan2(fy, fx)
        sgn = 1 if (fx * hn[1] - fy * hn[0]) > 0 else -1     # bends towards the ground
        p = [(bx, by)]
        aa = ang - sgn * (0.75 - 0.35 * m)
        for i, L in enumerate((0.30, 0.32, 0.32, 0.30, 0.26)):
            aa += sgn * ((0.10, 0.75, 0.45, 0.25, 0.15)[i] + 0.22 * a)
            p.append((p[-1][0] + math.cos(aa) * L * w * 0.62, p[-1][1] + math.sin(aa) * L * w * 0.62))
        for wd, col in ((w * 0.12 + (1.8 if not small else 0), LEG.line), (w * 0.12, shade(LEG.base, -0.3 if m else 0.0))):
            c.move_to(*p[0])
            for z in p[1:]:
                c.line_to(*z)
            c.set_source_rgba(*col)
            c.set_line_width(max(1.0, wd))
            c.stroke()
        if not small:
            for z in p[1:]:
                c.arc(z[0], z[1], w * 0.072, 0, TAU)
                c.set_source_rgba(*shade(LEG.base, 0.1 - 0.3 * m))
                c.fill()
    if head:
        antenna(1)
        hp = lambda cc: ellipse(cc, cx, cy, R * 1.06, R * 0.98, math.atan2(fy, fx))
        hp(c)
        g = cairo.RadialGradient(cx - hn[0] * R * 0.5, cy - hn[1] * R * 0.5, R * 0.1, cx, cy, R * 1.1)
        g.add_color_stop_rgba(0, *mix(pal.light, SEAM, 0.25))
        g.add_color_stop_rgba(0.5, *mix(pal.base, SEAM, 0.28))
        g.add_color_stop_rgba(1, *pal.dark)
        c.set_source(g)
        c.fill_preserve()
        c.set_source_rgba(*pal.line)
        c.set_line_width(max(1.0, w * 0.04))
        c.stroke()
    # ---- the rings, tail first so each one overlaps the one behind it
    for i in range(rings - 1, -1, -1):
        a, b, e = q[2 * i], q[2 * i + 1], q[2 * i + 2]
        ha, he = _half(i / rings) * w, _half((i + 1) / rings) * w
        na, nb, ne = belly(2 * i), belly(2 * i + 1), belly(2 * i + 2)
        ov = 0.05 * w
        ax, ay = a[0] - a[2] * ov, a[1] - a[3] * ov
        hb = max(ha, he) * 1.035                             # each ring bulges a little
        if i == rings - 1:                                   # blunt last ring
            he *= 0.72
        c.move_to(ax + na[0] * ha, ay + na[1] * ha)
        c.curve_to(b[0] + nb[0] * hb, b[1] + nb[1] * hb, b[0] + nb[0] * hb, b[1] + nb[1] * hb, e[0] + ne[0] * he, e[1] + ne[1] * he)
        bow = w * 0.10                                       # the seam curves: she is round
        c.curve_to(e[0] + e[2] * bow + ne[0] * he * 0.5, e[1] + e[3] * bow + ne[1] * he * 0.5, e[0] + e[2] * bow - ne[0] * he * 0.5,
                   e[1] + e[3] * bow - ne[1] * he * 0.5, e[0] - ne[0] * he, e[1] - ne[1] * he)
        c.curve_to(b[0] - nb[0] * hb, b[1] - nb[1] * hb, b[0] - nb[0] * hb, b[1] - nb[1] * hb, ax - na[0] * ha, ay - na[1] * ha)
        c.close_path()
        g = cairo.LinearGradient(b[0] - nb[0] * hb, b[1] - nb[1] * hb, b[0] + nb[0] * hb, b[1] + nb[1] * hb)
        g.add_color_stop_rgba(0, *pal.dark)
        g.add_color_stop_rgba(0.16, *pal.base)
        g.add_color_stop_rgba(0.30, *mix(pal.base, pal.light, 0.95))
        g.add_color_stop_rgba(0.44, *pal.base)
        g.add_color_stop_rgba(0.80, *shade(pal.dark, 0.05))
        g.add_color_stop_rgba(1, *mix(pal.dark, SEAM, 0.30))
        c.set_source(g)
        c.fill_preserve()
        if not small:
            c.set_source_rgba(*pal.line[:3], 0.9)
            c.set_line_width(w * 0.022)
            c.stroke()
        else:
            c.new_path()
        # warm seam at the back edge of each ring
        c.move_to(e[0] + ne[0] * he * 0.98, e[1] + ne[1] * he * 0.98)
        c.curve_to(e[0] + e[2] * bow + ne[0] * he * 0.5, e[1] + e[3] * bow + ne[1] * he * 0.5, e[0] + e[2] * bow - ne[0] * he * 0.5,
                   e[1] + e[3] * bow - ne[1] * he * 0.5, e[0] - ne[0] * he * 0.98, e[1] - ne[1] * he * 0.98)
        c.set_source_rgba(*(SEAM if pal is SHELL else pal.light)[:3], 0.75 if not small else 0.5)
        c.set_line_width(max(0.5, w * 0.045))
        c.stroke()
        if not small and 4 < i < rings - 3:                  # the gland opening
            px, py = b[0] + nb[0] * hb * 0.42, b[1] + nb[1] * hb * 0.42
            c.arc(px, py, w * 0.028, 0, TAU)
            c.set_source_rgba(*pal.line)
            c.fill()
    if head and not small:                                   # collar: the plain first ring, a touch wider
        a, e = q[0], q[2]
        n_ = belly(1)
        h = 0.5 * w * 0.94
        c.move_to(q[0][0] + fx * w * 0.07 + n_[0] * h * 0.55, q[0][1] + fy * w * 0.07 + n_[1] * h * 0.55)
        c.curve_to(q[0][0] + fx * w * 0.24, q[0][1] + fy * w * 0.24, q[0][0] + fx * w * 0.20 - n_[0] * h * 0.6, q[0][1] + fy * w * 0.20 - n_[1] * h * 0.6,
                   q[0][0] - n_[0] * h, q[0][1] - n_[1] * h)
        c.line_to(q[2][0] - n_[0] * h * 1.02, q[2][1] - n_[1] * h * 1.02)
        c.line_to(q[2][0] + n_[0] * h * 0.9, q[2][1] + n_[1] * h * 0.9)
        c.close_path()
        g = cairo.LinearGradient(q[1][0] - n_[0] * h, q[1][1] - n_[1] * h, q[1][0] + n_[0] * h, q[1][1] + n_[1] * h)
        for u, k in ((0, pal.dark), (0.3, mix(pal.base, pal.light, 0.95)), (0.5, pal.base), (1, pal.dark)):
            g.add_color_stop_rgba(u, *k)
        c.set_source(g)
        c.fill_preserve()
        c.set_source_rgba(*pal.line[:3], 0.9)
        c.set_line_width(w * 0.03)
        c.stroke()
    if legs:
        leg_row(False)
    if head:
        antenna(0)
        if face and not small:                               # gentle series eye, set in the dark patch where her eye spots are
            ex, ey = cx + fx * R * 0.18 - hn[0] * R * 0.12, cy + fy * R * 0.18 - hn[1] * R * 0.12
            ellipse(c, ex, ey, R * 0.46, R * 0.44)
            c.set_source_rgba(*hexc("#f3e6cf")[:3], 0.92)
            c.fill()
            if blink:
                ellipse(c, ex, ey, R * 0.47, R * 0.45)
                c.set_source_rgba(*mix(pal.base, SEAM, 0.35))
                c.fill()
                c.move_to(ex - R * 0.4, ey)
                c.curve_to(ex - R * 0.2, ey + R * 0.2, ex + R * 0.2, ey + R * 0.2, ex + R * 0.4, ey)
                c.set_source_rgba(*hexc("#f3e6cf"))
                c.set_line_width(w * 0.035)
                c.stroke()
            else:
                st.eye(c, ex + fx * R * 0.06, ey + fy * R * 0.06, R * 0.34, 1.0)
            mx, my = cx + fx * R * 0.55 + hn[0] * R * 0.52, cy + fy * R * 0.55 + hn[1] * R * 0.52
            c.move_to(mx - fx * R * 0.30 - hn[0] * R * 0.06, my - fy * R * 0.30 - hn[1] * R * 0.06)
            c.curve_to(mx - fx * R * 0.1 + hn[0] * R * 0.12, my - fy * R * 0.1 + hn[1] * R * 0.12, mx + hn[0] * R * 0.08, my + hn[1] * R * 0.08,
                       mx + fx * R * 0.16 - hn[0] * R * 0.10, my + fy * R * 0.16 - hn[1] * R * 0.10)
            c.set_source_rgba(*hexc("#f3d9b8")[:3], 0.9)
            c.set_line_width(w * 0.035)
            c.stroke()
    if ooze > 0:                                             # dark drops from the gland openings, ring by ring
        for i in range(5, rings - 3):
            o = clamp(ooze * 1.7 - 0.7 * ((i * 7) % 11) / 11)
            if o <= 0:
                continue
            k = 2 * i + 1
            nx, ny = belly(k)
            h = _half(i / rings) * w * 0.44
            x, y = q[k][0] + nx * h, q[k][1] + ny * h
            rr = w * (0.05 + 0.085 * ((i * 5) % 7) / 6) * o
            if small:
                rr = max(rr, 0.9 * o)
            c.arc(x, y + rr * 0.3, rr, 0, TAU)
            c.set_source_rgba(*OOZE[:3], 0.95)
            c.fill()
            if not small:
                c.arc(x, y + rr * 0.3, rr, 0, TAU)
                c.set_source_rgba(*hexc("#3b2008")[:3], 0.8)
                c.set_line_width(w * 0.014)
                c.stroke()
                c.arc(x - rr * 0.3, y, rr * 0.28, 0, TAU)
                c.set_source_rgba(1, 0.9, 0.65, 0.85)
                c.fill()
    if alpha < 1:
        c.pop_group_to_source()
        c.paint_with_alpha(alpha)
    c.restore()


def head_point(pts, w, side=1):
    q = _resample(pts, RINGS * 2 + 1)[0]
    return q[0] - q[2] * w * 0.2, q[1] - q[3] * w * 0.2
