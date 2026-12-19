"""LINGUINI - the dog lungworm, also called French heartworm (*Angiostrongylus vasorum*, "she"; + larva, babies, eggs).
Small and stripy: the red is her blood-filled gut, the white is her egg tubes wound round it, like a barber's pole. Patient,
tidy, makes herself at home.

Must-haves, from the Copenhagen parasite atlas, a micrograph of a female on Wikimedia Commons and published measurements:
  1. a fine round thread, female 18 to 25 mm long and only about a quarter of a millimetre thick;
  2. smooth, no segments, no legs, no suckers; both ends narrow to a blunt tip;
  3. see-through skin; a straight dark red gut runs from end to end;
  4. two white egg tubes twist round the gut side by side, passing in front and behind, so she looks striped red and white;
  5. the stripes stop short of both ends (head and tail tips are clear);
  6. the young stage inside a slug is colourless and glassy, about half a millimetre long and 1/50 mm thick, usually curled
     like a comma; the babies that leave the dog are smaller still, with a kinked, pointed tail;
  7. moves by slow S-shaped waves that travel from head to tail, never by stretching like a slug.
She must not look like Dilly (plain pearly white, ten times longer) or Noodle (flat, segments).

draw(c, st, pts, w, ...)   the grown worm along a polyline, pts[0] = head; w = thickness. red / white 0..1 = highlight that part
                           and fade the other; plain 0..1 = clear, before the stripes come in
wave(x, y, L, t, ...)      a swimming S-shape, head at (x, y), facing `ang`;   settle(poly, ...) lays her along any path
draw_larva(c, st, x, y, s, t, ...)   the young stage from the slug, about 300 units along the curl (has her face)
draw_baby(c, x, y, s, t, ang)        a newborn (no face);   draw_egg(c, x, y, s, t, hatch) an egg with a baby coiled inside
"""
import math

import cairo

from engine.core import TAU, Palette, clamp, ease, ellipse, hexc, lerp, mix, rot_pt

NAME = "Linguini"
SPECIES = "dog lungworm"
SKIN = Palette("#f7d9cf", "#fff4ec", "#d99c92", "#7a3a3c")
GUT = Palette("#c5303a", "#ee6c66", "#8c1c28", "#561018")
TUBE = Palette("#fff6ea", "#ffffff", "#dcc3ad", "#a5806c")
GLASS = Palette("#f3e3c4", "#fffaea", "#cdb187", "#7d6238")
FACE = hexc("#5a1f22")


def resample(pts, n):
    seg = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    total = sum(seg) or 1
    out, i, acc = [], 0, 0.0
    for k in range(n):
        d = total * k / (n - 1)
        while i < len(seg) - 1 and acc + seg[i] < d:
            acc += seg[i]
            i += 1
        f = (d - acc) / seg[i] if seg[i] else 0.0
        out.append((lerp(pts[i][0], pts[i + 1][0], f), lerp(pts[i][1], pts[i + 1][1], f)))
    return out


def wave(x, y, L, t, amp=0.07, waves=1.35, ang=0.0, speed=2.2, n=120):
    """Head at (x, y) facing `ang`; the waves run back along her."""
    ca, sa = math.cos(ang), math.sin(ang)
    pts = []
    for k in range(n):
        u = k / (n - 1)
        o = amp * L * math.sin(TAU * waves * u - t * speed) * (0.22 + 0.78 * min(1, u * 2.2))
        o -= amp * L * math.sin(-t * speed) * 0.22 * (1 - min(1, u * 2.2))
        a = -u * L * (1 - amp * 1.2)
        pts.append((x + ca * a - sa * o, y + sa * a + ca * o))
    return pts


def settle(poly, t, amp=5.0, n=160):
    """Lie along `poly` (first point = head) with a slow ripple."""
    p = resample(poly, n)
    out = []
    for i, (x, y) in enumerate(p):
        q0, q1 = p[max(0, i - 1)], p[min(n - 1, i + 1)]
        d = math.dist(q0, q1) or 1
        o = amp * math.sin(i / n * TAU * 2.2 - t * 1.8) * min(1, i / 14)
        out.append((x - (q1[1] - q0[1]) / d * o, y + (q1[0] - q0[0]) / d * o))
    return out


def _frame(p):
    n = len(p)
    out = []
    for i in range(n):
        q0, q1 = p[max(0, i - 1)], p[min(n - 1, i + 1)]
        d = math.dist(q0, q1) or 1
        out.append((-(q1[1] - q0[1]) / d, (q1[0] - q0[0]) / d))
    return out


def _ring(p, nr, half, off=lambda i: 0.0):
    a, b = [], []
    for i, ((x, y), (nx, ny)) in enumerate(zip(p, nr)):
        h, o = half(i), off(i)
        a.append((x + nx * (o + h), y + ny * (o + h)))
        b.append((x + nx * (o - h), y + ny * (o - h)))
    return a, b


def _poly(c, a, b):
    c.move_to(*a[0])
    for q in a[1:] + b[::-1]:
        c.line_to(*q)
    c.close_path()


def _face(c, st, hx, hy, ang, w, blink, happy, look):
    """Two small eyes and a smile just behind the head tip, always the right way up."""
    c.save()
    c.translate(hx, hy)
    if math.cos(ang) < 0:
        c.scale(-1, 1)
        ang = math.pi - ang
    c.rotate(ang)
    for ex, r in ((-0.50 * w, 0.165 * w), (-1.02 * w, 0.18 * w)):
        st.eye(c, ex, -0.13 * w, r, 0.1 if blink else 1.0, look)
    st.blush(c, -1.22 * w, 0.17 * w, 0.14 * w, 0.75)
    st.blush(c, -0.30 * w, 0.17 * w, 0.11 * w, 0.75)
    st.smile(c, -0.73 * w, 0.13 * w, 0.32 * w, FACE, 0.6 + 0.8 * happy)
    c.restore()


def draw(c, st, pts, w, t=0.0, face=True, blink=False, happy=0.5, look=(0.0, 0.0), red=0.0, white=0.0, plain=0.0, alpha=1.0, twist=None, shadow=0.0):
    L = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
    n = max(60, min(420, int(L / max(1.6, w * 0.10))))
    p = resample(pts, n)
    nr = _frame(p)
    hw = w * 0.5

    def half(i):
        u = i * L / (n - 1) / w                              # distance from the head in widths
        v = (n - 1 - i) * L / (n - 1) / w
        hd = 0.80 + 0.20 * clamp(u / 2.2) if u > 0.42 else 0.80 * math.sqrt(max(0.0, 1 - (1 - u / 0.42) ** 2))
        return hw * hd * (clamp(v / 5.5) ** 0.62)
    c.save()
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    a, b = _ring(p, nr, half)
    if shadow:
        c.save()
        c.translate(w * 0.10, w * 0.28)
        _poly(c, a, b)
        c.set_source_rgba(0.25, 0.05, 0.05, shadow)
        c.fill()
        c.restore()
    _poly(c, a, b)
    c.set_source_rgba(*SKIN.base)
    c.fill()
    c.save()
    _poly(c, a, b)
    c.clip()
    seen = 1 - plain
    inner0, inner1 = int(min(n * 0.14, 2.3 * w / L * n)), n - 1 - int(min(n * 0.12, 2.6 * w / L * n))
    if seen > 0:
        rng_ = range(inner0, inner1)
        q, qn = [p[i] for i in rng_], [nr[i] for i in rng_]
        m = len(q)
        ends = lambda i: clamp(min(i, m - 1 - i) * L / n / (w * 1.6)) ** 0.6
        per = twist or 2.35                                  # one full turn every `per` widths
        fade_w, fade_r = 1 - 0.72 * red, 1 - 0.72 * white

        def tube(front):
            for k0 in (0.0, 0.95):                           # the two tubes run side by side
                run = []
                for i in range(m):
                    ph = TAU * i * L / (n - 1) / (w * per) + k0
                    if (math.cos(ph) >= -0.02) == front:
                        run.append((q[i][0] + qn[i][0] * math.sin(ph) * hw * 0.72, q[i][1] + qn[i][1] * math.sin(ph) * hw * 0.72, ends(i)))
                        if i < m - 1:
                            continue
                    if len(run) > 1:
                        for col, k in (((TUBE.line, 0.40), (TUBE.base if not front else TUBE.base, 0.30)) if front else ((TUBE.dark, 0.30),)):
                            c.move_to(run[0][0], run[0][1])
                            for r_ in run[1:]:
                                c.line_to(r_[0], r_[1])
                            c.set_source_rgba(*col[:3], (1.0 if front else 0.75) * seen * fade_w * (1 if k < 0.35 else 0.75))
                            c.set_line_width(w * k * run[len(run) // 2][2] * (1 + 0.16 * white))
                            c.set_line_cap(cairo.LINE_CAP_BUTT)
                            c.stroke()
                        if front:                            # light on the tube, and the eggs inside it
                            c.move_to(run[0][0], run[0][1])
                            for r_ in run[1:]:
                                c.line_to(r_[0], r_[1])
                            c.set_source_rgba(1, 1, 1, 0.8 * seen * fade_w)
                            c.set_line_width(w * 0.09)
                            c.stroke()
                    run = []
        tube(False)
        ga, gb = _ring(q, qn, lambda i: hw * 0.46 * ends(i) * (1 + 0.14 * red * (0.5 + 0.5 * math.sin(t * 5 - i * 0.12)) + 0.05 * math.sin(i * 0.21)))
        _poly(c, ga, gb)
        c.set_source_rgba(*GUT.base[:3], seen * fade_r)
        c.fill_preserve()
        c.set_source_rgba(*GUT.line[:3], 0.8 * seen * fade_r)
        c.set_line_width(max(0.8, w * 0.05))
        c.stroke()
        la, lb = _ring(q, qn, lambda i: hw * 0.09 * ends(i), lambda i: -hw * 0.18)
        _poly(c, la, lb)
        c.set_source_rgba(*GUT.light[:3], 0.8 * seen * fade_r)
        c.fill()
        tube(True)
    # round, glassy skin: shade along both edges, a wet line along the top
    for off, al, col, k in ((0.86, 0.42, SKIN.dark, 0.34), (-0.90, 0.22, SKIN.dark, 0.26)):
        for i in range(n - 1):
            x0, y0 = p[i]
            h = half(i) * off
            sg = 1 if nr[i][1] >= 0 else -1                  # "down" on the page
            c.move_to(x0 + nr[i][0] * h * sg, y0 + nr[i][1] * h * sg)
            x1, y1 = p[i + 1]
            c.line_to(x1 + nr[i + 1][0] * h * sg, y1 + nr[i + 1][1] * h * sg)
        c.set_source_rgba(*col[:3], al)
        c.set_line_width(w * k)
        c.stroke()
    for i in range(int(n * 0.03), int(n * 0.97)):
        if math.sin(i * w * 0.0 + i * L / n / w * 1.1) < -0.45:
            continue
        sg = 1 if nr[i][1] >= 0 else -1
        h = -half(i) * 0.58 * sg
        c.move_to(p[i][0] + nr[i][0] * h, p[i][1] + nr[i][1] * h)
        c.line_to(p[i + 1][0] + nr[i + 1][0] * h, p[i + 1][1] + nr[i + 1][1] * h)
    c.set_source_rgba(1, 1, 1, 0.62)
    c.set_line_width(w * 0.085)
    c.stroke()
    c.restore()
    _poly(c, a, b)
    c.set_source_rgba(*SKIN.line[:3], 0.95)
    c.set_line_width(max(1.2, min(5.0, w * 0.085)))
    c.stroke()
    if face and st.faces and w >= 8:
        k = min(n - 1, max(2, int(0.9 * w / L * n)))
        ang = math.atan2(p[0][1] - p[k][1], p[0][0] - p[k][0])
        _face(c, st, p[0][0], p[0][1], ang, w, blink, happy, look)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


# ---------------------------------------------------------------- the young stage, as it waits in the slug
def larva_points(t, uncurl=0.0, L=300.0, n=90):
    """Head at the start; a loose comma that opens and closes a little. The middle of the body sits near (0, 0)."""
    k = lerp(1.0, 0.16, uncurl)
    pts, a, x, y = [], -0.5 - 1.05 * k, 0.0, 0.0
    for i in range(n):
        u = i / (n - 1)
        pts.append((x, y))
        bend = (3.5 * k * (0.75 + 0.55 * u)) + (1.2 + 2.0 * uncurl) * math.sin(TAU * 1.1 * u - t * 2.6) * 0.8
        a += bend / n
        x -= math.cos(a) * L / n
        y -= math.sin(a) * L / n
    mx, my = sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n
    return [(p[0] - mx, p[1] - my) for p in pts]


def draw_larva(c, st, x, y, s, t=0.0, uncurl=0.0, ang=0.0, face=True, blink=False, happy=0.5, look=(0.0, 0.0), w=30.0, alpha=1.0, flip=False):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(-s if flip else s, s)
    c.push_group()
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    p = larva_points(t, uncurl)
    n = len(p)
    nr = _frame(p)

    def half(i):
        u = i / (n - 1)
        return w / 2 * (0.86 * math.sqrt(max(0.0, 1 - (1 - min(1, u / 0.045)) ** 2)) + 0.14 * clamp((u - 0.045) / 0.15)) * (clamp((1 - u) / 0.30) ** 0.75)
    a, b = _ring(p, nr, half)
    _poly(c, a, b)
    c.set_source_rgba(*GLASS.base)
    c.fill_preserve()
    c.save()
    c.clip()
    i0 = int(n * 0.22)
    for i in range(i0, n - 12, 1):                           # a grainy, pale gut shows through
        c.arc(p[i][0] + nr[i][0] * 2.5 * math.sin(i * 1.7), p[i][1] + nr[i][1] * 2.5 * math.sin(i * 1.7), half(i) * 0.40, 0, TAU)
        c.set_source_rgba(*mix(GLASS.dark, GLASS.line, 0.2 + 0.2 * math.sin(i * 2.3))[:3], 0.42)
        c.fill()
    for off, col, al, k in ((0.85, GLASS.dark, 0.5, 0.30), (-0.55, GLASS.light, 0.95, 0.15)):
        for i in range(2, n - 6):
            sg = 1 if nr[i][1] >= 0 else -1
            h = half(i) * off * sg
            c.move_to(p[i][0] + nr[i][0] * h, p[i][1] + nr[i][1] * h)
            c.line_to(p[i + 1][0] + nr[i + 1][0] * h, p[i + 1][1] + nr[i + 1][1] * h)
        c.set_source_rgba(*col[:3], al)
        c.set_line_width(w * k)
        c.stroke()
    c.restore()
    _poly(c, a, b)
    c.set_source_rgba(*GLASS.line)
    c.set_line_width(2.8)
    c.stroke()
    if face and st.faces:
        ang_ = math.atan2(p[0][1] - p[8][1], p[0][0] - p[8][0])
        _face(c, st, p[0][0], p[0][1], ang_, w * 1.02, blink, happy, look)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def larva_head(x, y, s, t, uncurl=0.0, ang=0.0):
    p = larva_points(t, uncurl)[4]
    q = rot_pt(p[0] * s, p[1] * s, ang)
    return x + q[0], y + q[1]


# ---------------------------------------------------------------- babies and eggs
def draw_baby(c, x, y, s, t=0.0, ang=0.0, alpha=1.0, pal=GLASS):
    """A newborn: a short clear thread, blunt head, the tail tip kinked and pointed. About 100 units long at s = 1."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    n = 64
    pts = []
    for k in range(n):
        u = k / (n - 1)
        pts.append((50 - 100 * u, 13 * math.sin(TAU * 1.05 * u - t * 6.5) * (0.35 + 0.65 * u) + (2.6 * math.sin((u - 0.86) / 0.14 * TAU) if u > 0.86 else 0)))
    for col, k in ((pal.line, 1.55), (pal.base, 1.0), (pal.light, 0.34)):
        for i in range(n - 1):
            u = i / (n - 1)
            c.move_to(*pts[i])
            c.line_to(*pts[i + 1])
            c.set_source_rgba(*col[:3], alpha)
            c.set_line_width(max(0.5, 9.5 * k * min(1.0, 0.8 + u * 3, (1.06 - u) / 0.42)))
            c.stroke()
    c.restore()


def draw_egg(c, x, y, s, t=0.0, hatch=0.0, ang=0.0, alpha=1.0):
    """An egg, about 100 units long: thin clear shell, a baby turning inside. hatch 0..1 = the shell splits and fades."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    a = alpha * (1 - ease(clamp((hatch - 0.35) / 0.65)))
    if a > 0:
        gap = 26 * ease(hatch)
        for m in (-1, 1):
            c.save()
            c.rectangle(-70 if m < 0 else 0, -60, 70, 120)
            if hatch > 0:
                c.restore()
                c.save()
                c.translate(m * gap, 0)
                c.rotate(m * 0.35 * hatch)
                c.rectangle(-70 if m < 0 else 0, -60, 70, 120)
            c.clip()
            ellipse(c, 0, 0, 50, 34)
            c.set_source_rgba(*hexc("#fdf3dc")[:3], 0.80 * a)
            c.fill_preserve()
            c.set_source_rgba(*GLASS.line[:3], a)
            c.set_line_width(4.0)
            c.stroke()
            ellipse(c, -14, -14, 18, 6, -0.4)
            c.set_source_rgba(1, 1, 1, 0.9 * a)
            c.fill()
            c.restore()
    if hatch < 0.3:
        for k in range(46):                                  # coiled up inside
            u = k / 45
            th = u * TAU * 1.55 + t * 1.4
            r = lerp(1.0, 0.35, u)
            c.line_to(math.cos(th) * 31 * r, math.sin(th) * 18 * r)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_source_rgba(*GLASS.line[:3], alpha)
        c.set_line_width(8.5)
        c.stroke_preserve()
        c.set_source_rgba(*GLASS.base[:3], alpha)
        c.set_line_width(5.0)
        c.stroke()
    c.restore()
