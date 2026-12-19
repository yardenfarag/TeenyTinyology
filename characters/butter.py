"""BUTTER — a golden-brown alga that lives inside a coral's cells (genus Cladocopium, "she"). One single round cell, warm butter-gold.

Must-haves, checked against light-microscope photos of live coral algae and drawings of their life cycle:
  1. inside the coral: ONE round cell with a smooth wall, no threads at all
  2. the colour is golden BROWN (amber), never green
  3. one big golden-brown body along the edge, cut into rounded lobes with pale gaps between them (it catches the light)
  4. a pale middle, with one round grain that wears a pale ring of stored food, and often one small rust-red spot
  5. dividing: a notch, a coffee-bean pair, two round cells side by side
  6. swimming free: two halves, a rounded cone in front and a smaller bowl behind, with a groove round the waist; one wavy thread
     lies IN the groove and one longer thread trails behind; she swims cone first and slowly rolls
  7. about a hundredth of a millimetre wide: a coral cell fits closely round her
  8. stressed: the gold fades to a pale straw colour and the lobes shrink
  9. never a leaf, root or stem: she is not a plant. She doesn't glow either

draw(c, st, x, y, s, ...)   (x, y) = middle, radius about 100 at s = 1
      phase (seconds), light 0..1 in the sun (brighter gold), stress 0..1 (pale, worried), munch 0..1 (mouth open),
      swimmer 0..1 (0 round .. 1 the swimming shape with two threads), swim 0..1 how hard the threads beat, ang (cone points up at 0;
      the face stays upright up to a lean of about 0.5), divide 0..1 (at 1 two touching cells), host 0..1 (the coral cell round her),
      bubble 0..1 (only the thin clear pocket), sugar 0..1 (a pale gold drop forms inside, passes through her wall and drifts out),
      blink, happy, look, face, blush, face_size, alpha, seed
draw_plain(c, x, y, r, ...) one without a face, r = radius in px. Cheap (a small picture cache under r 34): hundreds per frame are fine.
      light, stress, seed, swimmer, ang, phase, alpha
draw_crowd(c, spots, ...)   spots = [(x, y, r)] ; same controls, plus `drift` px of gentle movement
sugar_world(x, y, s, sugar) -> where that drop is; draw_sugar(c, x, y, r) draws one anywhere
split_world(x, y, s, ang) -> ((x, y), (x, y)): middles of the two cells at size s * SPLIT_S after divide = 1
"""
import math

import cairo

from engine.core import TAU, Palette, clamp, ease, ellipse, hexc, lerp, mix, rng, rot_pt

NAME = "Butter"
SPECIES = "golden-brown coral alga"
GOLD = Palette("#dc9a35", "#fae09a", "#9c5a16", "#5c3108")
LIT = Palette("#f0b542", "#fff1b8", "#c07a1e", "#6d3d0c")
PALE = Palette("#e6d9b0", "#f8f2dc", "#c2ab77", "#80704a")
RUST = hexc("#b8472a")
R = 100.0
SPLIT = 79.0
SPLIT_S = 0.80


def _pal(light, stress):
    def m(a, b, k):
        return tuple(mix(p, q, k) for p, q in zip(a, b))
    q = [(p.base, p.light, p.dark, p.line) for p in (GOLD, LIT, PALE)]
    return Palette(*m(m(q[0], q[1], clamp(light)), q[2], clamp(stress)))


# ================================================================ shapes
def _radius(a, m):
    """Outline of the cell: 1 everywhere when round; m = 1 gives the cone, the waist groove and the smaller bowl.
    a = 0 right, growing clockwise on screen (so -pi/2 is the front)."""
    if m <= 0.001:
        return 1.0
    sa, ca = math.sin(a), abs(math.cos(a))
    front = 1.0 + 0.17 * max(0.0, -sa) ** 3                                   # the cone
    back = 1.0 - 0.10 * max(0.0, sa) ** 1.2                                  # the bowl behind
    side = 1.0 - 0.10 * ca ** 2
    d = (a if abs(a) < math.pi / 2 else (math.pi - abs(a)) * (1 if a > 0 else -1)) - 0.07   # angle below the middle
    groove = 0.135 * math.exp(-(d / 0.10) ** 2)
    return lerp(1.0, front * back * side - groove, m)


def _outline(c, r, m, k=1.0):
    if m <= 0.001:
        ellipse(c, 0, 0, r * k, r * k)
        return
    n = 96
    for i in range(n):
        a = -math.pi + TAU * i / n
        q = _radius(a, m) * r * k
        (c.move_to if i == 0 else c.line_to)(math.cos(a) * q, math.sin(a) * q)
    c.close_path()


def _lobe(c, r, a0, a1, d0, d1, wob):
    """One lobe of the golden body: a fat rounded bean along the edge between the angles a0 and a1."""
    n = 10
    pts = [(lerp(a0, a1, i / n), d1) for i in range(n + 1)]
    for i in range(n + 1):
        u = i / n
        bulge = (1 - abs(2 * u - 1) ** 5) ** 0.5
        pts.append((lerp(a1, a0, u), lerp(d1 - 0.10, d0 + 0.022 * math.sin(wob + 9 * u), bulge)))
    xy = [(math.cos(a) * d * r, math.sin(a) * d * r) for a, d in pts]
    k = len(xy)
    c.move_to((xy[-1][0] + xy[0][0]) / 2, (xy[-1][1] + xy[0][1]) / 2)
    for i in range(k):                                                       # rounded corners: quadratic through the midpoints
        (x0, y0), (x1, y1) = xy[i], xy[(i + 1) % k]
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        px, py = c.get_current_point()
        c.curve_to(px + (x0 - px) * 2 / 3, py + (y0 - py) * 2 / 3, mx + (x0 - mx) * 2 / 3, my + (y0 - my) * 2 / 3, mx, my)
    c.close_path()


def _cell(c, r, pal, seed, stress=0.0, light=0.0, m=0.0, phase=0.0, detail=True):
    """The whole round body at the origin: clear wall, pale middle, golden lobes, the grain, the rust spot."""
    rnd = rng(seed)
    _outline(c, r, m)
    g = cairo.RadialGradient(-r * 0.18, -r * 0.30, r * 0.05, 0, 0, r * 1.1)
    g.add_color_stop_rgba(0, *pal.light[:3], 1)
    g.add_color_stop_rgba(0.62, *mix(pal.light, pal.base, 0.50)[:3], 1)
    g.add_color_stop_rgba(1, *mix(pal.light, pal.base, 0.85)[:3], 1)
    c.set_source(g)
    c.fill()
    c.save()
    _outline(c, r, m)
    c.clip()
    sizes = [rnd.uniform(0.62, 1.45) for _ in range(6)]                       # uneven lobes: one ragged body, not a star
    tot, at = sum(sizes), rnd.uniform(0, TAU)
    thick = lerp(1.0, 0.60, stress)
    for q in sizes:
        w = TAU * q / tot
        a0, a1 = at + 0.055, at + w - 0.055
        at += w
        d0 = 1 - (0.30 + 0.10 * rnd.random()) * thick
        wob = rnd.uniform(0, TAU)
        _lobe(c, r, a0, a1, d0, 1.10 if m > 0.02 else 0.965, wob)
        col = mix(pal.base, pal.dark, 0.50 + 0.22 * rnd.random())
        c.set_source_rgba(*col[:3], 0.92)
        if detail:
            c.fill_preserve()
            c.set_source_rgba(*pal.dark[:3], 0.55)
            c.set_line_width(r * 0.022)
            c.stroke()
            am, dm = (a0 + a1) / 2, (d0 + 0.97) / 2 + 0.01                    # a soft lighter back on every lobe
            ellipse(c, math.cos(am) * dm * r, math.sin(am) * dm * r, r * 0.060 * thick, r * 0.34 * (a1 - a0), am)
            c.set_source_rgba(*pal.light[:3], 0.30 + 0.12 * light)
            c.fill()
        else:
            c.fill()
    if detail:
        for i in range(34):                                                  # fine grains
            a, d = rnd.uniform(0, TAU), rnd.uniform(0.50, 0.95)
            c.arc(math.cos(a) * d * r, math.sin(a) * d * r, r * rnd.uniform(0.012, 0.030), 0, TAU)
            c.set_source_rgba(*(pal.line if i % 2 else pal.light)[:3], 0.30)
            c.fill()
    gx, gy = r * 0.36, r * 0.46                                               # the grain with its ring of stored food
    c.arc(gx, gy, r * 0.155, 0, TAU)
    c.set_source_rgba(*mix(pal.light, (1, 1, 1, 1), 0.55)[:3], 0.95)
    c.fill()
    c.arc(gx, gy, r * 0.095, 0, TAU)
    c.set_source_rgba(*mix(pal.base, pal.dark, 0.15)[:3], 1)
    c.fill()
    c.arc(-r * 0.04, r * 0.60, r * 0.135, 0, TAU)                             # the round nucleus
    c.set_source_rgba(*mix(hexc("#c9a7a0"), pal.light, 0.35)[:3], 0.90)
    c.fill_preserve()
    c.set_source_rgba(*pal.dark[:3], 0.55)
    c.set_line_width(r * 0.020)
    c.stroke()
    c.new_path()
    c.arc(-r * 0.44, r * 0.44, r * 0.088, 0, TAU)                             # the rust spot
    c.set_source_rgba(*mix(RUST, pal.dark, 0.25 + 0.5 * stress)[:3], 0.80)
    c.fill()
    g = cairo.LinearGradient(0, r * 0.2, 0, r * 1.1)                          # shade below
    g.add_color_stop_rgba(0, *pal.line[:3], 0)
    g.add_color_stop_rgba(1, *pal.line[:3], 0.26)
    c.set_source(g)
    c.paint()
    if m > 0.02:                                                             # the waist groove, a soft dark dip
        c.move_to(-r, r * 0.06)
        c.curve_to(-r * 0.4, r * 0.24, r * 0.4, r * 0.24, r, r * 0.06)
        c.set_source_rgba(*pal.line[:3], 0.30 * m)
        c.set_line_width(r * 0.17)
        c.stroke()
    c.restore()
    _outline(c, r, m)
    c.set_source_rgba(*pal.line[:3], 0.95)
    c.set_line_width(max(0.9, r * 0.042))
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.stroke()
    ellipse(c, -r * 0.46, -r * 0.62, r * 0.20, r * 0.075, -0.62)               # wet glint
    c.set_source_rgba(1, 1, 1, 0.50 + 0.28 * light)
    c.fill()


def _stroke_thread(c, pts, w, pal, taper=0.5):
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    n = len(pts) - 1
    for wd, col in ((w, pal.line), (w * 0.52, mix(pal.light, pal.base, 0.2))):
        for i in range(n):
            c.move_to(*pts[i])
            c.line_to(*pts[i + 1])
            c.set_source_rgba(*col[:3], 1)
            c.set_line_width(wd * lerp(1, taper, i / n))
            c.stroke()


def _trail(c, r, m, phase, swim, pal):
    """The long thread: leaves the back just below the groove and waves behind her."""
    if m <= 0.05:
        return
    L, n = r * 2.15 * m, 30
    pts = []
    for i in range(n + 1):
        u = i / n
        amp = r * (0.05 + 0.20 * u) * (0.45 + 0.55 * swim)
        pts.append((r * 0.06 + amp * math.sin(phase * (4 + 7 * swim) - 7.5 * u) - amp * 0.2, r * 0.72 + L * u))
    _stroke_thread(c, pts, r * 0.075, pal)


def _belt(c, r, m, phase, swim, pal):
    """The thread that lies in the groove: a small running wave round the waist, its end just free on the left."""
    if m <= 0.05:
        return
    n = 46
    pts = []
    for i in range(n + 1):
        u = i / n
        q = -1 + 2 * u
        yb = r * (0.06 + 0.145 * (1 - q * q))
        amp = r * 0.034 * m
        pts.append((r * 0.865 * q, yb + amp * math.sin(phase * (5 + 8 * swim) + 30 * u)))
    c.save()
    if m < 1:
        c.push_group()
    _stroke_thread(c, pts, r * 0.062, pal, 1.0)
    if m < 1:
        c.pop_group_to_source()
        c.paint_with_alpha(m)
    c.restore()


# ================================================================ face
def _face(c, st, r, blink, happy, look, munch, stress, blush=1.0, dy=0.0):
    k = r / 100.0
    c.save()
    c.translate(0, -5 * k + dy * k)
    c.scale(k, k)
    dark = hexc("#3b1f0a")
    for sg in (-1, 1):
        ex, ey = 27 * sg, -9
        if blink:
            st.eye(c, ex, ey, 12.5, 0.0)
        else:
            st.eye(c, ex, ey, 12.5, 1.0 - 0.12 * stress, look)
            c.arc(ex + 4 + look[0] * 3.4, ey + 5.5 + look[1] * 3, 1.9, 0, TAU)
            c.set_source_rgba(1, 1, 1, 0.8)
            c.fill()
        if stress > 0.3 and st.faces:
            st.line(c, [(ex - 11 * sg, ey - 23), (ex + 10 * sg, ey - 18)][::sg], 3.6, dark, 0.8 * min(1, stress * 1.3))
        st.blush(c, 46 * sg, 12, 11, 0.46 * (1 - 0.8 * stress) * blush)
    if munch > 0.05:
        ellipse(c, 0, 19, 8, 3 + 8 * munch)
        c.set_source_rgba(*hexc("#6b2a1a")[:3], 1)
        c.fill()
    else:
        st.smile(c, 0, 15, 24, dark, happy)
    c.restore()


def split_world(x, y, s, ang=0.0):
    a, b = rot_pt(-SPLIT, 0, ang), rot_pt(SPLIT, 0, ang)
    return (x + a[0] * s, y + a[1] * s), (x + b[0] * s, y + b[1] * s)


def _host(c, a, phase, wide=0.0):
    """The coral cell round her: soft, clear, peach; its own small nucleus is pushed to the side."""
    q = 1 + 0.010 * math.sin(phase * 1.3)
    w, h = (148 + wide) * q, 142 / q
    r = 66
    c.push_group()
    c.new_sub_path()
    c.arc(w - r, -h + r, r, -math.pi / 2, 0)
    c.arc(w - r, h - r, r, 0, math.pi / 2)
    c.arc(-w + r, h - r, r, math.pi / 2, math.pi)
    c.arc(-w + r, -h + r, r, math.pi, 1.5 * math.pi)
    c.close_path()
    g = cairo.RadialGradient(0, 0, 60, 0, 0, 190)
    g.add_color_stop_rgba(0, *hexc("#fff3ea")[:3], 0.90)
    g.add_color_stop_rgba(1, *hexc("#f7cfc0")[:3], 0.95)
    c.set_source(g)
    c.fill_preserve()
    c.set_source_rgba(*hexc("#b0705f")[:3], 0.85)
    c.set_line_width(5)
    c.stroke()
    ellipse(c, w - 33, h - 36, 21, 16, -0.7)
    c.set_source_rgba(*hexc("#d99aa0")[:3], 0.85)
    c.fill()
    ellipse(c, 0, 0, 109 + wide * 0.9, 109)                                   # the thin pocket she sits in
    c.set_source_rgba(1, 1, 1, 0.55)
    c.fill_preserve()
    c.set_source_rgba(*hexc("#b0705f")[:3], 0.40)
    c.set_line_width(2.5)
    c.stroke()
    c.pop_group_to_source()
    c.paint_with_alpha(clamp(a))


def draw_sugar(c, x, y, r, alpha=1.0):
    """A drop of sugar food: pale gold, shiny, round."""
    if r <= 0.2 or alpha <= 0:
        return
    c.new_path()
    c.arc(x, y, r, 0, TAU)
    g = cairo.RadialGradient(x - r * 0.3, y - r * 0.4, 0, x, y, r)
    g.add_color_stop_rgba(0, 1, 1, 0.94, alpha)
    g.add_color_stop_rgba(0.6, *hexc("#ffe9a6")[:3], alpha)
    g.add_color_stop_rgba(1, *hexc("#f3c65c")[:3], alpha)
    c.set_source(g)
    c.fill_preserve()
    c.set_source_rgba(*hexc("#a8742a")[:3], 0.8 * alpha)
    c.set_line_width(max(0.8, r * 0.13))
    c.stroke()
    ellipse(c, x - r * 0.32, y - r * 0.40, r * 0.24, r * 0.15, -0.6)
    c.set_source_rgba(1, 1, 1, 0.9 * alpha)
    c.fill()


def sugar_world(x, y, s=1.0, sugar=1.0):
    d = lerp(62, 172, ease(sugar))
    return x + s * d * 0.80, y - s * d * 0.60


# ================================================================ public drawing
def draw(c, st, x, y, s=1.0, ang=0.0, phase=0.0, light=0.0, stress=0.0, munch=0.0, swimmer=0.0, swim=0.5, divide=0.0, host=0.0, bubble=0.0, sugar=0.0,
         blink=False, happy=0.8, look=(0.0, 0.0), face=True, blush=1.0, face_size=1.0, alpha=1.0, seed=3401):
    pal = _pal(light, stress)
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    if alpha < 1:
        c.push_group()
    e = ease(divide)
    if host > 0.01:
        _host(c, host, phase, wide=66 * e)
    if bubble > 0.01:
        ellipse(c, 0, 0, 113 + 62 * e, 113)
        c.set_source_rgba(1, 1, 1, 0.22 * bubble)
        c.fill_preserve()
        c.set_source_rgba(1, 1, 1, 0.75 * bubble)
        c.set_line_width(3.5)
        c.stroke()
    c.save()
    c.rotate(ang)
    q = 0.012 * math.sin(phase * 2.2)
    c.scale(1 + q, 1 - q)
    m = ease(swimmer) * (1 - min(1.0, divide * 3))
    if divide > 0.001:
        d, r = SPLIT * e, R * lerp(1.0, SPLIT_S, e)
        for sg in (1, -1):                                                   # each half keeps to its own side, so she pinches in the middle
            c.save()
            c.rectangle(0 if sg > 0 else -400, -400, 400, 800)
            c.clip()
            c.translate(sg * d, 0)
            _cell(c, r, pal, seed + (sg > 0), stress, light, 0.0, phase)
            c.restore()
        if divide < 0.5:                                                     # the seam fades in
            w = 1 - divide / 0.5
            g = cairo.RadialGradient(0, 0, 0, 0, 0, r * 0.62)
            mid = mix(pal.light, pal.base, 0.35)
            g.add_color_stop_rgba(0, *mid[:3], 0.95 * w)
            g.add_color_stop_rgba(0.6, *mid[:3], 0.80 * w)
            g.add_color_stop_rgba(1, *mid[:3], 0)
            ellipse(c, 0, 0, r * 0.62, r * 0.62)
            c.set_source(g)
            c.fill()
        h = math.sqrt(max(0.0, r * r - d * d))                                # the new wall between the two, drawn from the notches inward
        k = clamp((divide - 0.12) / 0.4)
        if h > 1 and k > 0:
            for sg in (-1, 1):
                c.move_to(0, sg * h)
                c.line_to(0, sg * h * (1 - k))
            c.set_source_rgba(*pal.line[:3], 0.85)
            c.set_line_width(r * 0.036)
            c.stroke()
        fx = -d
    else:
        r, fx = R, 0.0
        _trail(c, r, m, phase, swim, pal)
        _cell(c, r, pal, seed, stress, light, m, phase)
        _belt(c, r, m, phase, swim, pal)
    if face:
        c.save()
        c.translate(fx, 0)
        c.rotate(-clamp(ang, -3.2, 3.2) * (0.35 if m > 0.5 else 1.0))
        _face(c, st, r * face_size * lerp(1, 0.86, m), blink, happy * (1 - 1.25 * stress), look, munch, stress, blush, dy=-24 * m)
        c.restore()
    c.restore()
    if sugar > 0.01:
        draw_sugar(c, *sugar_world(0, 0, 1.0, sugar), 17 * min(1.0, sugar * 4))
    if alpha < 1:
        c.pop_group_to_source()
        c.paint_with_alpha(alpha)
    c.restore()


_sprites = {}


def draw_plain(c, x, y, r, seed=0, light=0.0, stress=0.0, swimmer=0.0, swim=0.8, ang=0.0, phase=0.0, alpha=1.0):
    """One of the many without a face. Under r = 34 px the body comes from a small picture cache."""
    if r <= 0.2 or alpha <= 0:
        return
    m = ease(swimmer)
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    if r > 34:
        pal = _pal(light, stress)
        if alpha < 1:
            c.push_group()
        _trail(c, r, m, phase + seed, swim, pal)
        _cell(c, r, pal, 100 + seed, stress, light, m, phase)
        _belt(c, r, m, phase + seed, swim, pal)
        if alpha < 1:
            c.pop_group_to_source()
            c.paint_with_alpha(alpha)
    else:
        if m > 0.05 and r > 3:
            _trail(c, r, m, phase + seed, swim, _pal(light, stress))
        key = (round(clamp(light) * 4), round(clamp(stress) * 5), seed % 6, round(m * 4))
        if key not in _sprites:
            surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 112, 112)
            cc = cairo.Context(surf)
            cc.translate(56, 56)
            p = _pal(key[0] / 4, key[1] / 5)
            _cell(cc, 42, p, 100 + key[2], key[1] / 5, key[0] / 4, key[3] / 4, 0.0)
            _belt(cc, 42, key[3] / 4, 0.0, 0.5, p)
            _sprites[key] = surf
        c.scale(r / 42, r / 42)
        c.set_source_surface(_sprites[key], -56, -56)
        c.paint_with_alpha(alpha)
    c.restore()


def draw_crowd(c, spots, light=0.0, stress=0.0, swimmer=0.0, phase=0.0, drift=0.0, alpha=1.0, seed=0):
    for i, (x, y, r) in enumerate(spots):
        dx = drift * math.sin(phase * 0.9 + i * 2.4)
        dy = drift * math.cos(phase * 0.7 + i * 1.7)
        draw_plain(c, x + dx, y + dy, r, seed=seed + i, light=light, stress=stress, swimmer=swimmer, ang=0.25 * math.sin(phase * 0.6 + i),
                   phase=phase, alpha=alpha)
