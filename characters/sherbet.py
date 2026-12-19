"""SHERBET — a polyp of a branching reef coral (Acropora millepora, "she"): one of the thousands of tiny animals that build one coral.

Must-haves, checked against photos of living and bleached colonies, close-ups of polyps and museum skeletons:
  1. a soft see-through body: short column, flat top, ONE mouth in the middle (her smile IS that mouth, there is no second one)
  2. a ring of TWELVE tentacles round the mouth, longer and shorter ones in turn, each with a pale round tip
  3. she sits in her own little stone cup; only its lower lip sticks out, like a spoon (the scales that give this species its look)
  4. fine ridges line the inside of the white cup
  5. the golden brown is not hers: it is fine grain INSIDE her flesh (`algae`). Her own colour (`pigment`) sits on the lips and tips
  6. without algae and pigment she is clear as jelly and the white stone shows through; she is still alive
  7. neighbours are joined by one thin skin over the stone
  8. a branch is a finger: scale-like cups in spiral rows, open towards the tip, and one round polyp tube at the very tip, paler,
     with only SIX tentacles
  9. a colony is a low, flat-topped bush of such fingers, all pointing up and out
 10. real size: she is 1 to 2 mm wide, a finger 1 to 2 cm thick, a colony up to about half a metre wide

Shared controls: algae 0..1 (golden-brown grain), pigment 0..1 (her own colour), colour = a key of COLOURS
    ("pink", "purple", "blue", "green", "gold") or a hex string. Bleached = algae 0, pigment 0. Up is up on the screen.

draw(c, st, x, y, s, ...)          Sherbet in her cup. (x, y) = middle of the cup's rim; tentacles span about 400 * s
      t (seconds), open_ 0 pulled in .. 1 open, sway 0..1, hungry 0..1 (droopy), elev (how far above her we look from; 0.95),
      catch 0..1 (one tentacle curls in to the mouth) with food=fn(c) drawn at its tip, catcher (which one, 0..11; 1 and 4 come from the front), mouth 0..1,
      blink, look, happy, face, cup=True, wall (cup height), lean, alpha
draw_neighbour(c, x, y, s, ...)    the same animal without a face, drawn simply
to_world(name, x, y, s, **pose)    screen point: "mouth", "column", "rim", "lip", "top", ("tip", i)
draw_patch(c, st, x, y, s, ...)    her and her neighbours joined by the shared skin; PATCH = cup spots ((0, 0) is hers)
draw_branch(c, x, y, s, ...)       one finger of the colony, (x, y) = its foot, about 620 * s long, polyps out with open_
branch_point(u, side, x, y, s)     a spot on that finger (u 0 foot .. 1 tip, side -1 .. 1)
draw_colony(c, x, y, w, ...)       a whole bush, (x, y) = its foot, w px wide; comes from a picture cache
draw_cut(c, st, x, y, s, ...)      Sherbet cut open in front: white cup, thin flesh, cells with algae (cells=fn(c, i, x, y, r))
cut_cells(...) / cut_exit(...)     where those cells are; the way out through her middle and her mouth
draw_tissue(c, st, x, y, s, ...)   very close: thin layers of cells over the stone, one alga in every inner cell
tissue_cells(x, y, s)              [(x, y, r)] the places for the algae, left to right
"""
import math

import cairo

from engine.core import TAU, Palette, clamp, ease, ellipse, hexc, lerp, mix, rng, smooth_path

NAME = "Sherbet"
SPECIES = "branching reef coral"
COLOURS = {"pink": "#f07fa6", "purple": "#a582dc", "blue": "#5b90f2", "green": "#79c48c", "gold": "#f0c766"}
GOLD, GOLD_D, GOLD_L = hexc("#c98f46"), hexc("#8a5423"), hexc("#ecc583")
BONE, BONE_D, BONE_L = hexc("#f4efe4"), hexc("#cfc6b6"), hexc("#fffdf8")
JELLY, JELLY_L = hexc("#e4eef0"), hexc("#fbffff")
INK = hexc("#4d2c16")
INK_PALE = hexc("#8d9296")
GRAIN, GRAIN_D = hexc("#a4651f"), hexc("#74410f")
N = 12
R_DISC, H_DISC, R_CUP = 80.0, 98.0, 98.0
ELEV = 0.95
LIP = 0.34


def _col(colour):
    return hexc(COLOURS.get(colour, colour))


def _ink(algae, pigment, colour):
    k = clamp(max(algae, pigment * 0.75))
    warm = mix(INK, mix(_col(colour), INK, 0.62), 0.45 * pigment * (1 - 0.5 * algae))
    return mix(INK_PALE, warm, k ** 0.6)


def _flesh(algae, pigment, colour, tint=0.25):
    """(colour, alpha) of her see-through body: jelly, then golden, then her own colour on top (tint = how much of it here)."""
    a = clamp(algae) ** 0.75
    col = mix(JELLY, mix(GOLD, GOLD_L, 0.22), a * 0.95)
    col = mix(col, _col(colour), clamp(pigment) * tint)
    return col, clamp(0.50 + 0.36 * a + 0.30 * pigment * tint)


def _skin(algae, pigment, colour, tint=0.0):
    """The colour of stone with her thin skin over it."""
    col = mix(mix(BONE, BONE_D, 0.10), GOLD, clamp(algae) ** 0.8 * 0.90)
    return mix(col, _col(colour), clamp(pigment) * tint)


def _rgba(c, col, a=1.0):
    c.set_source_rgba(col[0], col[1], col[2], a)


# ================================================================ the polyp, a small 3D model
def _frame(open_, hungry, elev):
    e = ease(clamp(open_))
    return dict(o=e, r=lerp(47, R_DISC, e) * (1 - 0.05 * hungry), h=lerp(-26, H_DISC * (1 - 0.14 * hungry), e), se=math.sin(elev), ce=math.cos(elev))


def _pr(f, X, Y, Z):
    return X, Y * f["se"] - Z * f["ce"]


def _tentacle(f, i, t, sway, hungry, catch, seed, n=N):
    """Screen points along tentacle i (a soft curve that leans out, with the sway running from foot to tip)."""
    a = (i + 0.5) / n * TAU
    e = f["o"]
    long_ = i % 2 == 0
    L = (146.0 if long_ else 120.0) * lerp(0.17, 1.0, e) * (1 - 0.10 * hungry)
    p0 = math.radians(lerp(92, 66 if long_ else 50, e) - 34 * hungry)
    p1 = math.radians(lerp(112, -8 if long_ else -16, e) - 40 * hungry)
    if n == N and math.sin(a) > 0:                                            # the front half fans out to the sides, so no arm hangs straight down
        side = 1 if math.cos(a) > 0 else -1
        near = e * clamp((math.sin(a) - 0.80) / 0.16)
        a -= side * e * math.radians(20) * min(1.0, 1.5 * math.sin(a))
        L *= 1 - 0.12 * near
        p0, p1 = p0 - math.radians(34) * near, p1 + math.radians(2) * near
    k = 10
    r = f["r"] - (4 if math.sin(a) < 0 else 0)
    X, Y, Z = r * math.cos(a), r * math.sin(a), f["h"] - 2
    pts = [(X, Y, Z)]
    for j in range(k):
        u = (j + 0.5) / k
        w = sway * e * u
        ph = lerp(p0, p1, u) + 0.26 * w * math.sin(1.25 * t - 2.2 * u + i * 1.9 + seed)
        az = a + 0.30 * w * math.sin(0.95 * t - 1.8 * u + i * 0.8 + seed)
        d = L / k
        X += d * math.cos(ph) * math.cos(az) + 2.6 * w * math.sin(0.6 * t + seed)
        Y += d * math.cos(ph) * math.sin(az)
        Z += d * math.sin(ph)
        pts.append((X, Y, Z))
    if catch > 0:
        q = ease(catch)
        flat = [_pr(f, *p) for p in pts]
        (x0, y0), my = flat[0], _pr(f, 0, 0, f["h"])[1] + 16
        sg = 1 if x0 >= 0 else -1
        p1, p2, p3 = (x0 + 74 * sg, y0 - 6), (x0 + 40 * sg, my + 84), (9 * sg, my + 9)
        out = []
        for j, (px, py) in enumerate(flat):                                   # the arm swings out, round and in to her mouth, below her eyes
            u = j / k
            v = 1 - u
            hx, hy = (v ** 3 * a0 + 3 * v * v * u * b0 + 3 * v * u * u * c0 + u ** 3 * d0 for a0, b0, c0, d0 in zip((x0, y0), p1, p2, p3))
            out.append((lerp(px, hx, q), lerp(py, hy, q)))
        return out
    return [_pr(f, *p) for p in pts]


def _tube(c, pts, w0, w1, knob):
    """A soft tapering arm with a round tip as one open path (the foot stays open, so it grows out of the body)."""
    n = len(pts) - 1
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        xa, ya = pts[max(0, i - 1)]
        xb, yb = pts[min(n, i + 1)]
        dx, dy = xb - xa, yb - ya
        ln = math.hypot(dx, dy) or 1.0
        w = lerp(w0, w1, (i / n) ** 0.8) / 2
        left.append((x - dy / ln * w, y + dx / ln * w))
        right.append((x + dy / ln * w, y - dx / ln * w))
    x, y = pts[-1]
    ang = math.atan2(y - pts[-2][1], x - pts[-2][0])
    smooth_path(c, left[:-1])
    c.arc_negative(x, y, knob, ang + 2.1, ang - 2.1)
    r = right[:-1][::-1]
    c.line_to(*r[0])
    for i in range(len(r) - 1):
        p0, p1, p2, p3 = r[max(0, i - 1)], r[i], r[i + 1], r[min(len(r) - 1, i + 2)]
        c.curve_to(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6, p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, *p2)


def _grain(c, spots, algae, k=1.0):
    """Algae seen from far away: fine golden-brown grain. spots = [(x, y, r)] in a fixed order; the first `algae` share is shown."""
    n = int(round(len(spots) * clamp(algae)))
    for col, al, off in ((GRAIN, 0.46, 0), (GRAIN_D, 0.30, 1)):
        c.new_path()
        for x, y, r in spots[off:n:2]:
            c.new_sub_path()
            c.arc(x, y, r * k, 0, TAU)
        _rgba(c, col, al)
        c.fill()


def _draw_tentacle(c, pts, algae, pigment, colour, ink, seed, lite=False, k=1.0, wide=1.0):
    col, al = _flesh(algae, pigment, colour, 0.05)
    tip = mix(mix(col, JELLY_L, 0.55), _col(colour), 0.85 * clamp(pigment))
    w0, w1, kn = 35 * k * wide, 13 * k, 9.0 * k
    _tube(c, pts, w0, w1, kn)
    (x0, y0), (x1, y1) = pts[0], pts[-1]
    if abs(x1 - x0) + abs(y1 - y0) < 8:
        y1 = y0 - 8
    g = cairo.LinearGradient(x0, y0, x1, y1)
    g.add_color_stop_rgba(0, *col[:3], al)
    g.add_color_stop_rgba(0.62, *mix(col, tip, 0.22)[:3], al)
    g.add_color_stop_rgba(1, *tip[:3], min(1, al + 0.15))
    c.set_source(g)
    c.fill_preserve()
    g = cairo.RadialGradient(x0, y0, 0.50 * w0, x0, y0, 1.15 * w0)            # no line where the arm grows out of her
    g.add_color_stop_rgba(0, *ink[:3], 0)
    g.add_color_stop_rgba(1, *ink[:3], 0.88)
    c.set_source(g)
    c.set_line_width(3.6 if lite else 3.2)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.stroke()
    smooth_path(c, pts[1:])                                                   # the hollow middle catches the light
    _rgba(c, JELLY_L, 0.26 if lite else 0.34)
    c.set_line_width(6.5 * k)
    c.stroke()
    if algae > 0.004 and not lite:
        rnd = rng(seed)
        n = len(pts) - 1
        sp = []
        for _ in range(110):
            u = rnd.random() ** 0.9 * 0.90
            j = min(n - 1, int(u * n))
            f = u * n - j
            x, y = lerp(pts[j][0], pts[j + 1][0], f), lerp(pts[j][1], pts[j + 1][1], f)
            w = lerp(w0, w1, u) * 0.40
            sp.append((x + rnd.uniform(-w, w), y + rnd.uniform(-w, w), rnd.uniform(0.8, 1.7)))
        _grain(c, sp, algae)


def _ring(c, f, r, a0=0.0, a1=TAU, lip=0.0, start=True, n=28):
    for i in range(n + 1):
        a = lerp(a0, a1, i / n)
        w = max(0.0, math.sin(a))
        q = r * (1 + lip * w ** 1.4)
        (c.move_to if start and i == 0 else c.line_to)(*_pr(f, q * math.cos(a), q * math.sin(a), -10 * lip * w))


def _cup_back(c, f, skin, rim, ink, lite=False, bare=0.0):
    """The far side of the stone cup and its hollow with the fine white ridges."""
    _ring(c, f, R_CUP, lip=LIP)
    c.close_path()
    _rgba(c, mix(skin, rim, 0.85))
    c.fill_preserve()
    _rgba(c, ink, 0.9)
    c.set_line_width(3.6)
    c.stroke()
    c.save()
    _ring(c, f, 78)
    c.close_path()
    x0, y0 = _pr(f, 0, 0, -30)
    g = cairo.RadialGradient(x0, y0 + 12, 8, x0, y0, 84)
    g.add_color_stop_rgba(0, *mix(mix(BONE_D, INK, 0.42), BONE_D, bare)[:3], 1)
    g.add_color_stop_rgba(0.55, *mix(BONE_D, BONE, 0.8 * bare)[:3], 1)
    g.add_color_stop_rgba(1, *BONE[:3], 1)
    c.set_source(g)
    c.fill_preserve()
    c.clip()
    c.new_path()
    if not lite:
        for i in range(N):                                                   # the ridges inside the cup
            a = (i + 0.5) / N * TAU
            d = 58 if i % 2 else 64
            p, q = _pr(f, 80 * math.cos(a), 80 * math.sin(a), 0), _pr(f, d * math.cos(a), d * math.sin(a), -42)
            c.move_to(*p)
            c.line_to(*q)
            _rgba(c, BONE_L)
            c.set_line_width(8)
            c.stroke()
            c.move_to(p[0] + 4, p[1] + 2)
            c.line_to(q[0] + 3, q[1] + 2)
            _rgba(c, mix(BONE_D, INK, 0.3), 0.55)
            c.set_line_width(2)
            c.stroke()
    c.restore()
    _ring(c, f, 78)                                                          # the whole inner edge, so it never ends in mid-air
    c.close_path()
    _rgba(c, ink, 0.9)
    c.set_line_width(3.4)
    c.stroke()


def _cup_front(c, st, f, wall, algae, pigment, colour, skin, rim, ink, seed, lite=False, foot=True):
    """Front of the stone cup: a rough porous wall that widens into the stone below, and the thick spoon lip on top of it."""
    xr, yr = _pr(f, R_CUP, 0, 0)
    yb = wall * f["ce"] + 62 * f["se"]
    yl = _pr(f, 0, R_CUP * (1 + LIP), -10 * LIP)[1]                           # the lip's lowest point on screen
    wide = 1.16 if foot else 0.86
    drop = 62 if foot else 22

    def left():
        c.curve_to(-xr - 4, yr + 30, -xr * 0.80, yl * 0.62, -xr * 0.80, yl * 0.95)
        c.curve_to(-xr * 0.80, yb * 0.92, -xr * lerp(1, wide, 0.5), yb * 0.92, -xr * wide, yb + 4)

    def right():
        c.curve_to(xr * lerp(1, wide, 0.5), yb * 0.92, xr * 0.80, yb * 0.92, xr * 0.80, yl * 0.95)
        c.curve_to(xr * 0.80, yl * 0.62, xr + 4, yr + 30, xr, yr)

    def under():
        c.curve_to(-xr * wide * 1.06, yb + drop * 0.9, -xr * 0.7, yb + drop * 0.8, -xr * 0.35, yb + drop * 1.15)
        c.curve_to(0, yb + drop * 1.5, xr * 0.4, yb + drop, xr * 0.7, yb + drop * 1.1)
        c.curve_to(xr * 1.1, yb + drop * 1.2, xr * wide * 1.05, yb + drop * 0.7, xr * wide, yb + 4)

    def body(cc):
        cc.move_to(-xr, yr)
        left()
        under()
        right()
        _ring(cc, f, 78, 0, math.pi, start=False, n=20)                       # back along the inner edge
        cc.close_path()
    melt = cairo.LinearGradient(0, yl, 0, yb + drop * 0.9)
    melt.add_color_stop_rgba(0, *mix(skin, INK, 0.01 + 0.15 * algae)[:3], 1)
    melt.add_color_stop_rgba(1, *skin[:3], 0)
    if not foot:
        body(c)
        c.set_source(melt)
        c.fill()
    elif lite:
        body(c)
        _rgba(c, skin)
        c.fill()
    else:
        st.fill_only(c, body, Palette(mix(skin, (1, 1, 1, 1), 0.65 * (1 - clamp(algae))), mix(skin, BONE_L, 0.4), mix(skin, INK, 0.34), ink), 0, yb * 0.55, 100, seed)
        body(c)
        _rgba(c, BONE_L, 0.92 * (1 - clamp(algae)) ** 1.5)
        c.fill()
    c.save()
    body(c)
    c.clip()
    dark = mix(skin, INK, 0.72)
    g = cairo.LinearGradient(0, yl - 8, 0, yl + 40)                           # the lip throws a soft shadow on the wall below it
    g.add_color_stop_rgba(0, *dark[:3], 0.46 * (0.22 + 0.78 * algae))
    g.add_color_stop_rgba(1, *dark[:3], 0)
    c.set_source(g)
    c.paint()
    if not lite:
        rnd = rng(seed + 5)
        if foot:                                                             # a broken-off piece: bare white stone shows below the skin
            c.move_to(-2 * xr, yb + 70)
            for i in range(13):
                c.line_to(-1.5 * xr + 3 * xr * i / 12, yb + 24 + 5 * math.sin(i * 1.9 + seed) + 7 * math.cos(math.pi * (i - 6) / 12))
            c.line_to(2 * xr, yb + 200)
            c.line_to(-2 * xr, yb + 200)
            c.close_path()
            _rgba(c, BONE)
            c.fill_preserve()
            _rgba(c, ink, 0.55)
            c.set_line_width(2.6)
            c.stroke()
            r3 = rng(seed + 8)
            for _ in range(46):
                ellipse(c, r3.uniform(-1.15, 1.15) * xr, yb + r3.uniform(38, 88), r3.uniform(2.5, 5.5), r3.uniform(2, 3.6), r3.uniform(-0.5, 0.5))
            _rgba(c, mix(BONE_D, INK, 0.25), 0.60)
            c.fill()
        for col, al, dy in ((dark, 0.34 * (0.25 + 0.75 * algae), 1.6), (mix(skin, BONE_L, 0.55), 0.60, 0.0)):  # the rough stone under the skin: rows of fine bumps
            r2 = rng(seed + 6)
            for _ in range(170 if foot else 60):
                u, v = r2.uniform(-1, 1), r2.random()
                px, py = u * xr * lerp(0.82, wide, v ** 2.2), lerp(yl * 0.80, yb + min(drop, 22), v) + 20 * (1 - u * u) * (1 - v)
                ellipse(c, px, py + dy, r2.uniform(1.8, 3.6), r2.uniform(1.4, 2.4), r2.uniform(-0.4, 0.4))
            _rgba(c, col, al)
            c.fill()
        _grain(c, [(rnd.uniform(-xr, xr) * wide, rnd.uniform(yl * 0.6, yb + min(drop, 14)), rnd.uniform(0.9, 1.9)) for _ in range(300)], algae)
    c.restore()
    c.move_to(-xr, yr)                                                       # outline of the wall; the inner edge belongs to the lip
    left()
    if foot:
        under()
    else:
        c.move_to(xr * wide, yb + 4)
    right()
    if foot:
        _rgba(c, ink, 0.9)
    else:
        g = cairo.LinearGradient(0, yl * 0.7, 0, yb)
        g.add_color_stop_rgba(0, *ink[:3], 0.9)
        g.add_color_stop_rgba(1, *ink[:3], 0)
        c.set_source(g)
    c.set_line_width(3.8)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.stroke()
    _ring(c, f, 78, math.pi, 0, n=44)                                         # the lip: a thick rounded spoon edge
    _ring(c, f, R_CUP, 0, math.pi, lip=LIP, start=False, n=44)
    c.close_path()
    g = cairo.LinearGradient(0, 0, 0, yl)
    g.add_color_stop_rgba(0, *mix(skin, rim, 0.85)[:3], 1)
    g.add_color_stop_rgba(0.62, *mix(rim, BONE_L, 0.46)[:3], 1)
    g.add_color_stop_rgba(0.80, *mix(rim, BONE_L, 0.30)[:3], 1)
    g.add_color_stop_rgba(1, *mix(rim, INK, 0.06)[:3], 1)
    c.set_source(g)
    c.fill()
    _ring(c, f, 78, math.pi, 0, n=44)
    _ring(c, f, R_CUP, 0, math.pi, lip=LIP, n=44)
    _rgba(c, ink, 0.9)
    c.set_line_width(3.4)
    c.stroke()


def _column(c, f, algae, pigment, colour, ink, t, seed, lite=False):
    (x0, y0), (x1, y1) = _pr(f, 60, 0, -44), _pr(f, f["r"] * 0.97, 0, f["h"])
    mid = (x0 + x1) / 2 * 0.90 * (1 + 0.018 * math.sin(1.5 * t + seed))
    col, al = _flesh(algae, pigment, colour, 0.20)

    def path():
        c.move_to(-x0, y0)
        c.curve_to(-mid, lerp(y0, y1, 0.3), -mid, lerp(y0, y1, 0.75), -x1, y1)
        c.line_to(x1, y1)
        c.curve_to(mid, lerp(y0, y1, 0.75), mid, lerp(y0, y1, 0.3), x0, y0)
        c.curve_to(x0 * 0.6, y0 + 60 * f["se"], -x0 * 0.6, y0 + 60 * f["se"], -x0, y0)
        c.close_path()
    path()
    g = cairo.LinearGradient(-x1, 0, x1, 0)                                   # a hollow bag: denser at the edges, clear in the middle
    edge = mix(col, INK, 0.12)
    for u, q, a in ((0, edge, al + 0.14), (0.28, col, al * 0.9), (0.5, mix(col, JELLY_L, 0.40), al * 0.74), (0.72, col, al * 0.9), (1, edge, al + 0.14)):
        g.add_color_stop_rgba(u, *q[:3], min(1, a))
    c.set_source(g)
    c.fill()
    if not lite:
        c.save()
        path()
        c.clip()
        for i in range(-3, 4):                                               # her inner folds, seen through the wall
            c.move_to(i * x1 * 0.29, y1)
            c.curve_to(i * mid * 0.27, lerp(y1, y0, 0.4), i * mid * 0.27, lerp(y1, y0, 0.7), i * x0 * 0.25, y0 + 30)
            _rgba(c, mix(col, JELLY_L, 0.6), 0.42)
            c.set_line_width(5)
            c.stroke()
        rnd = rng(seed + 9)
        _grain(c, [(rnd.uniform(-x1, x1), lerp(y1, y0 + 50, rnd.random()), rnd.uniform(0.9, 1.8)) for _ in range(260)], algae)
        c.restore()
    c.move_to(-x0, y0)
    c.curve_to(-mid, lerp(y0, y1, 0.3), -mid, lerp(y0, y1, 0.75), -x1, y1)
    c.move_to(x1, y1)
    c.curve_to(mid, lerp(y0, y1, 0.75), mid, lerp(y0, y1, 0.3), x0, y0)
    _rgba(c, ink, 0.42)
    c.set_line_width(3.4)
    c.stroke()


def _disc(c, f, algae, pigment, colour, ink, seed, lite=False):
    x0, y0 = _pr(f, 0, 0, f["h"])
    r, ry = f["r"], f["r"] * f["se"]
    col, al = _flesh(algae, pigment, colour, 0.08)
    edge = mix(mix(col, INK, 0.05), _col(colour), 0.42 * clamp(pigment))
    al = lerp(al + 0.28, al, clamp(algae * 3))
    c.save()
    c.translate(x0, y0)
    c.scale(1, f["se"])
    c.new_path()
    c.arc(0, 0, r, 0, TAU)
    g = cairo.RadialGradient(0, -r * 0.15, 0, 0, 0, r)
    g.add_color_stop_rgba(0, *mix(col, JELLY_L, 0.62)[:3], min(1, al + 0.16))
    g.add_color_stop_rgba(0.62, *mix(col, JELLY_L, 0.30)[:3], min(1, al + 0.14))
    g.add_color_stop_rgba(0.86, *mix(col, edge, 0.25)[:3], min(1, al + 0.14))
    g.add_color_stop_rgba(0.95, *mix(edge, JELLY_L, 0.22)[:3], min(1, al + 0.18))
    g.add_color_stop_rgba(1, *edge[:3], min(1, al + 0.20))
    c.set_source(g)
    c.fill()
    c.restore()
    if not lite:
        for i in range(N):                                                   # faint folds run from the mouth to between the arms
            a = i / N * TAU
            c.move_to(x0 + 0.58 * r * math.cos(a), y0 + 0.58 * ry * math.sin(a))
            c.line_to(x0 + 0.93 * r * math.cos(a), y0 + 0.93 * ry * math.sin(a))
        _rgba(c, mix(col, INK, 0.45), 0.22)
        c.set_line_width(2.6)
        c.stroke()
        rnd = rng(seed + 21)
        sp = []
        for _ in range(380):
            a, d = rnd.uniform(0, TAU), 0.95 - 0.42 * rnd.random() ** 1.6
            sp.append((x0 + d * r * math.cos(a), y0 + d * ry * math.sin(a), rnd.uniform(0.8, 1.6)))
        _grain(c, sp, algae)
    ellipse(c, x0, y0, r, ry)
    _rgba(c, ink, 0.34)
    c.set_line_width(2.4)
    c.stroke()


def _face(c, st, f, blink, look, happy, mouth, hungry):
    x0, y0 = _pr(f, 0, 0, f["h"])
    k = f["r"] / R_DISC
    c.save()
    c.translate(x0, y0)
    c.scale(k, k * lerp(1.0, f["se"], 0.5))
    dark = hexc("#4a2413")
    asleep = blink or f["o"] < 0.30
    for sg in (-1, 1):
        ex, ey = 26 * sg, -12
        st.eye(c, ex, ey, 11.5, 0.0 if asleep else 1.0 - 0.18 * hungry, look)
        if not asleep:
            c.new_path()
            c.arc(ex + 3.6 + look[0] * 3, ey + 5 + look[1] * 3, 1.7, 0, TAU)
            c.set_source_rgba(1, 1, 1, 0.8)
            c.fill()
            if hungry > 0.25 and st.faces:
                st.line(c, [(ex + 9 * sg, ey - 15), (ex - 8 * sg, ey - 19)], 3.0, dark, 0.65 * hungry)
        st.blush(c, 43 * sg, 7, 9.5, 0.44 * (1 - 0.75 * hungry))
    ellipse(c, 0, 17, 19 + 3 * mouth, 11 + 5 * mouth)                         # the soft raised ring round the one mouth
    c.set_source_rgba(1, 0.97, 0.93, 0.50)
    c.fill()
    if mouth > 0.05:
        ellipse(c, 0, 17, 8 + 4 * mouth, 2.5 + 9 * mouth)
        _rgba(c, hexc("#7a2f31"))
        c.fill_preserve()
        _rgba(c, hexc("#c9737a"))
        c.set_line_width(3)
        c.stroke()
    else:
        st.smile(c, 0, 14.5, 21, dark, happy * (1 - 0.95 * hungry))
    c.restore()


def _order(n=N):
    q = sorted(((math.sin((i + 0.5) / n * TAU), i) for i in range(n)))
    return [i for s, i in q if s < 0], [i for s, i in q if s >= 0]


_BACK, _FRONT = _order()


def draw(c, st, x, y, s=1.0, t=0.0, open_=1.0, sway=1.0, algae=1.0, pigment=1.0, colour="pink", hungry=0.0, elev=ELEV, catch=0.0, catcher=1,
         food=None, mouth=0.0, blink=False, look=(0.0, 0.0), happy=0.8, face=True, cup=True, wall=120, foot=True, lean=0.0, alpha=1.0,
         seed=3402, lite=False):
    f = _frame(open_, hungry, elev)
    ink = _ink(algae, pigment, colour)
    skin = _skin(algae, pigment, colour)
    rim = mix(mix(skin, BONE_L, 0.36 - 0.16 * algae), _col(colour), 0.84 * clamp(pigment) ** 0.6)
    look_ = (algae, pigment, colour, ink)
    late = catch > 0.02
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.rotate(lean)
    if alpha < 1:
        c.push_group()
    arms = [_tentacle(f, i, t, sway, hungry, catch if i == catcher else 0.0, seed) for i in range(N)]

    def ring(which):
        for i in which:
            if not (late and i == catcher):
                _draw_tentacle(c, arms[i], *look_, seed + i, lite)
    if cup:
        _cup_back(c, f, skin, rim, ink, lite and algae > 0.3, 1 - clamp(algae))
    if f["h"] > -10:
        ring(_BACK)
    _column(c, f, *look_, t, seed, lite)
    _disc(c, f, *look_, seed, lite)
    if f["h"] <= -10:
        ring(_BACK)
    if face:
        _face(c, st, f, blink, look, happy, mouth, hungry)
    elif lite or not face:
        k = f["r"] / R_DISC
        x0, y0 = _pr(f, 0, 6, f["h"])                                         # her mouth: a soft slit
        ellipse(c, x0, y0, 17 * k, 9 * k)
        c.set_source_rgba(1, 0.97, 0.93, 0.45)
        c.fill()
        ellipse(c, x0, y0, 9 * k, 2.6 + 6 * mouth)
        _rgba(c, mix(hexc("#7a2f31"), ink, 0.3), 0.85)
        c.fill()
    if f["o"] < 0.5:                                                          # pulled in: the front arms stay behind the lip
        ring(_FRONT)
    if cup:
        _cup_front(c, st, f, wall, algae, pigment, colour, skin, rim, ink, seed, lite, foot)
    if f["o"] >= 0.5:
        ring(_FRONT)
    if late:
        if food:
            c.save()
            c.translate(*arms[catcher][-1])
            food(c)
            c.restore()
        _draw_tentacle(c, arms[catcher], *look_, seed + catcher, lite)
    if alpha < 1:
        c.pop_group_to_source()
        c.paint_with_alpha(alpha)
    c.restore()


def draw_neighbour(c, x, y, s=1.0, **kw):
    """The same animal without a face, drawn simply. Same controls as draw()."""
    draw(c, None, x, y, s, **{"foot": False, "seed": 1, **kw, "face": False, "lite": True})


def to_world(name, x, y, s=1.0, t=0.0, open_=1.0, sway=1.0, hungry=0.0, elev=ELEV, catch=0.0, catcher=1, lean=0.0, seed=3402, **_):
    f = _frame(open_, hungry, elev)
    if isinstance(name, tuple):
        p = _tentacle(f, name[1], t, sway, hungry, catch if name[1] == catcher else 0.0, seed)[-1]
    elif name == "mouth":
        q = _pr(f, 0, 0, f["h"])
        p = (q[0], q[1] + 16 * f["r"] / R_DISC)
    elif name == "column":
        p = _pr(f, 0, f["r"] * 0.8, f["h"] * 0.45)
    elif name == "rim":
        p = _pr(f, R_CUP, 0, 0)
    elif name == "lip":
        p = _pr(f, 0, R_CUP * (1 + LIP), -10 * LIP)
    else:                                                                    # "top"
        p = _pr(f, 0, -f["r"], f["h"])
    ca, sa = math.cos(lean), math.sin(lean)
    return x + s * (p[0] * ca - p[1] * sa), y + s * (p[0] * sa + p[1] * ca)


# ================================================================ her and her neighbours, joined by one skin
DX, DY = 372.0, 262.0


def _patch_spots(w, h):
    rnd = rng(77)
    out = []
    for j in range(-int(h / 2 / DY) - 1, int(h / 2 / DY) + 2):
        for i in range(-int(w / 2 / DX) - 1, int(w / 2 / DX) + 2):
            x, y = (i + 0.5 * (j % 2)) * DX, j * DY
            if i or j:
                x, y = x + rnd.uniform(-22, 22), y + rnd.uniform(-16, 16)
            out.append((x, y, i, j))
    return sorted(out, key=lambda q: q[1])


PATCH = [(q[0], q[1]) for q in _patch_spots(1300, 1500)]
_paths = {}


def _bumps(c, key, n, w, h, a=(2.6, 4.8), b=(1.8, 3.0), seed=0):
    """A field of fine bumps. Filling it is cheap, building it is not, so the ready path is kept."""
    if key not in _paths:
        rnd = rng(seed)
        c.save()
        c.identity_matrix()
        c.new_path()
        for _ in range(n):
            ellipse(c, rnd.uniform(-w / 2, w / 2), rnd.uniform(-h / 2, h / 2), rnd.uniform(*a), rnd.uniform(*b), rnd.uniform(-0.6, 0.6))
        _paths[key] = c.copy_path()
        c.restore()
    c.new_path()
    c.append_path(_paths[key])


def draw_patch(c, st, x, y, s=1.0, t=0.0, w=1300, h=1500, open_=1.0, sway=1.0, algae=1.0, pigment=1.0, colour="pink", hungry=0.0, face=True, her=None,
               share=0.0):
    """Looking down on a branch from close by. her = extra draw() arguments for Sherbet only; share 0..1 = food passed along through the skin."""
    skin, ink = _skin(algae, pigment, colour, 0.06), _ink(algae, pigment, colour)
    deep = 0.10 + 0.90 * algae
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.rectangle(-w / 2, -h / 2, w, h)
    c.clip()
    g = cairo.LinearGradient(0, -h / 2, 0, h / 2)
    g.add_color_stop_rgba(0, *mix(skin, INK, 0.34 * deep)[:3], 1)
    g.add_color_stop_rgba(0.6, *mix(skin, INK, 0.12 * deep)[:3], 1)
    g.add_color_stop_rgba(1, *skin[:3], 1)
    c.set_source(g)
    c.paint()
    spots = _patch_spots(w, h)
    for al, wd in ((0.10, 34), (0.16, 13)):                                   # the fine canals that join them, under the skin
        for x0, y0, i, j in spots:
            for x1, y1, i1, j1 in spots:
                if (i1 == i + 1 and j1 == j) or (j1 == j + 1 and (i1 == i or i1 == i + (1 if j % 2 else -1))):
                    c.move_to(x0, y0 + 60)
                    c.curve_to(lerp(x0, x1, 0.3) + 14, lerp(y0, y1, 0.3) + 74, lerp(x0, x1, 0.7) - 14, lerp(y0, y1, 0.7) + 46, x1, y1 + 60)
        _rgba(c, mix(skin, JELLY_L, 0.55), al)
        c.set_line_width(wd)
        c.stroke()
    for col, al, dy in ((mix(skin, INK, 0.5), 0.40 * (0.35 + 0.65 * algae), 2.0), (mix(skin, BONE_L, 0.7), 0.70, 0.0)):
        c.save()
        c.translate(0, dy)
        _bumps(c, ("patch", w, h), int(w * h / 1500), w, h)
        c.restore()
        _rgba(c, col, al)
        c.fill()
    if algae > 0.003:
        n = max(1, round(algae * 12))
        for q, col in ((0, GRAIN), (1, GRAIN_D)):
            _bumps(c, ("grain", w, h, n, q), int(w * h / 900 * n / 12), w, h, (1.0, 1.9), (1.0, 1.9), 5 + q)
            _rgba(c, col, 0.5)
            c.fill()
    if share > 0.01:
        for k, (x0, y0, i, j) in enumerate(spots):
            for dx, dy in ((DX, 0), (DX / 2, DY), (-DX / 2, DY)):
                u = (t * 0.32 + k * 0.37 + dx * 0.001) % 1
                c.new_path()
                c.arc(x0 + dx * u, y0 + dy * u + 60 + 10 * math.sin(math.pi * u), 8, 0, TAU)
                _rgba(c, hexc("#ffe9a6"), share * math.sin(math.pi * u))
                c.fill()
    kw = dict(t=t, open_=open_, sway=sway, algae=algae, pigment=pigment, colour=colour, hungry=hungry, foot=False)
    for k, (px, py, i, j) in enumerate(spots):
        if i == 0 and j == 0:
            draw(c, st, 0, 0, 1.0, **{**kw, "face": face, **(her or {})})
        else:
            draw_neighbour(c, px, py, 0.84, **{**kw, "open_": clamp(open_ * (0.86 + 0.14 * math.sin(k * 2.3 + 0.35 * t))), "seed": k})
    c.restore()


# ================================================================ one finger of the colony
def _finger(c, L, r0, r1, w, algae, pigment, colour, beta=0.0, t=0.0, open_=0.0, sway=1.0, seed=0, fine=True):
    """One branch growing up the screen from (0, 0). beta = how far its tip leans towards us. w = half width of one scale-like cup."""
    cb, sb = math.cos(beta), math.sin(beta)
    sh = 0.16 + 0.84 * algae
    ink = _ink(algae, pigment, colour)
    skin = _skin(algae, pigment, colour, 0.10)
    tipc = mix(mix(skin, BONE_L, 0.46 - 0.20 * algae), _col(colour), 0.66 * clamp(pigment) ** 0.6)
    Lp, lw = L * cb, max(0.9, w * 0.13)

    def rad(v):
        return lerp(r0, r1, clamp(v / L)) * (1 - 0.34 * ease(clamp((v - (L - 1.5 * r1)) / (1.5 * r1))))

    e = rad(L)
    c.move_to(-r0, 0)
    c.curve_to(-r0, -Lp * 0.4, -r1 * 1.03, -Lp * 0.55, -e, -Lp)
    c.arc(0, -Lp, e, math.pi, TAU)
    c.curve_to(r1 * 1.03, -Lp * 0.55, r0, -Lp * 0.4, r0, 0)
    c.curve_to(r0 * 0.9, r0 * 0.62, -r0 * 0.9, r0 * 0.62, -r0, 0)
    c.close_path()
    shape = c.copy_path()
    g = cairo.LinearGradient(-r0, 0, r0, 0)
    for u, k in ((0, 0.42), (0.3, 0.14), (0.55, 0.08), (1, 0.50)):
        g.add_color_stop_rgba(u, *mix(skin, INK, k * sh)[:3], 1)
    c.set_source(g)
    c.fill_preserve()
    _rgba(c, ink, 0.9)
    c.set_line_width(lw * 1.5)
    c.stroke()
    per = TAU * (r0 + r1) / 2 / (2.0 * w)                                     # cups round the branch
    dv = 1.50 * w / per
    n = int((L + 0.02 * r1 - 0.6 * w) / dv)
    low = -int(0.35 * r0 / dv) if fine else 0                                                # a few rows below the foot, so it never looks cut off
    wall, hollow = mix(skin, INK, 0.20 * sh), mix(mix(skin, BONE_D, 0.3), INK, 0.54 * sh + 0.06)
    flesh = mix(_flesh(algae, pigment, colour, 0.12)[0], JELLY_L, 0.12)
    tips = mix(mix(flesh, JELLY_L, 0.5), _col(colour), 0.85 * clamp(pigment))
    # the one polyp at the very tip: a short round tube, paler, its mouth looking up along the branch. The cups crowd round its foot
    ta = 0.62 * r1
    top, base = -Lp - 0.46 * r1 * cb, -Lp + 0.35 * r1
    ry = ta * max(0.34, sb)
    c.move_to(-ta * 1.16, base)
    c.curve_to(-ta * 1.16, lerp(base, top, 0.5), -ta * 1.10, top - ry * 0.25, -ta * 0.72, top - ry * 0.72)
    c.curve_to(-ta * 0.4, top - ry * 1.10, ta * 0.4, top - ry * 1.10, ta * 0.72, top - ry * 0.72)
    c.curve_to(ta * 1.10, top - ry * 0.25, ta * 1.16, lerp(base, top, 0.5), ta * 1.16, base)
    tube = c.copy_path()
    c.curve_to(ta * 0.9, base + r1 * 0.75, -ta * 0.9, base + r1 * 0.75, -ta * 1.16, base)
    c.close_path()
    g = cairo.LinearGradient(-ta * 1.1, 0, ta * 1.1, 0)
    for u, q in ((0, mix(tipc, INK, 0.24 * sh)), (0.4, mix(tipc, BONE_L, 0.25)), (1, mix(tipc, INK, 0.30 * sh))):
        g.add_color_stop_rgba(u, *q[:3], 1)
    c.set_source(g)
    c.fill()
    c.append_path(tube)
    _rgba(c, ink, 0.85)
    c.set_line_width(lw * 1.3)
    c.stroke()
    ellipse(c, 0, top - 0.05 * ry, ta * 0.76, ry * 0.80)
    _rgba(c, mix(tipc, BONE_L, 0.50))
    c.fill()
    ellipse(c, 0, top, ta * 0.40, ry * 0.42)
    _rgba(c, mix(hollow, tipc, 0.40 if fine else 0.66))
    c.fill()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(n, low, -1):                                                # from the tip down: every lip stands in front of the cup above it
        th = k * 2.39996 + seed
        ct, sn = math.cos(th), math.sin(th)
        if ct < -0.04:
            continue
        v = w * 0.6 + k * dv
        r = rad(v)
        q = w * lerp(1.0, 0.74, clamp((v - (L - 2.0 * r1)) / (2.0 * r1)))
        fs = lerp(0.42, 1.0, max(0.0, ct) ** 0.8)
        px, py = (r + 0.30 * q) * sn, -v * cb + r * ct * sb
        rim = mix(mix(skin, BONE_L, 0.50 - 0.24 * algae), _col(colour), clamp(pigment) ** 0.6 * lerp(0.22 if fine else 0.06, 0.88, clamp(v / L) ** (1.4 if fine else 2.0)))
        if not fine:
            rim = mix(rim, mix(skin, INK, 0.62 * sh), 0.75 * (1 - clamp(v / L * 1.7)))
        c.save()
        c.translate(px, py)
        c.rotate(0.50 * sn)
        c.scale(fs, 1.0)
        c.new_path()
        if fine:
            c.arc(0, q * 0.30, q, 0, TAU)
            _rgba(c, wall)
            c.fill()
        c.arc(0, -0.03 * q, 0.76 * q, 0, TAU)
        _rgba(c, hollow)
        c.fill()
        c.arc(0, 0, 0.84 * q, -0.22, math.pi + 0.22)
        c.restore()
        if fine:
            _rgba(c, ink, 0.85)
            c.set_line_width(q * 0.42 + 2 * lw)
            c.stroke_preserve()
            _rgba(c, rim)
            c.set_line_width(q * 0.42)
            c.stroke_preserve()
            _rgba(c, mix(rim, BONE_L, 0.6), 0.6)
            c.set_line_width(q * 0.13)
            c.stroke()
        else:
            _rgba(c, rim)
            c.set_line_width(q * 0.50)
            c.stroke()
        if open_ > 0.03:
            ln = 1.20 * q * open_
            ends = []
            c.new_path()
            for i in range(N):
                a = (i + 0.5) / N * TAU + 0.16 * sway * math.sin(1.1 * t + i + k)
                m = ln * (1.0 if i % 2 else 0.82)
                ex = px + 0.45 * ln * sn + m * math.cos(a) * lerp(0.55, 1, fs) + 0.10 * ln * sway * math.sin(0.8 * t + k * 0.2)
                ey = py - 0.22 * ln + m * math.sin(a) * 0.80
                bx, by = px + 0.22 * q * math.cos(a) * fs, py - 0.10 * q + 0.18 * q * math.sin(a)
                c.move_to(bx, by)
                c.curve_to(lerp(bx, ex, 0.4) + 0.18 * ln * sn, lerp(by, ey, 0.4) - 0.16 * ln, lerp(bx, ex, 0.75), lerp(by, ey, 0.75) - 0.14 * ln, ex, ey)
                ends.append((ex, ey))
            _rgba(c, ink, 0.80)
            c.set_line_width(q * 0.17 + 1.5 * lw)
            c.stroke_preserve()
            _rgba(c, flesh)
            c.set_line_width(q * 0.17)
            c.stroke()
            for ex, ey in ends:
                c.new_sub_path()
                c.arc(ex, ey, q * 0.105, 0, TAU)
            _rgba(c, tips)
            c.fill()
    if not fine:                                                             # in a bush: dark between the fingers, light on the tips
        c.append_path(shape)
        g = cairo.LinearGradient(0, r0 * 0.5, 0, -Lp)
        dark = mix(skin, INK, 0.80)
        g.add_color_stop_rgba(0, *dark[:3], 0.62 * sh)
        g.add_color_stop_rgba(0.45, *dark[:3], 0.26 * sh)
        g.add_color_stop_rgba(0.85, *dark[:3], 0.0)
        c.set_source(g)
        c.fill()
        c.append_path(shape)
        g = cairo.LinearGradient(-r0 * 1.15, 0, r0 * 1.15, 0)
        for u, k in ((0, 0.50), (0.28, 0.0), (0.62, 0.0), (1, 0.60)):
            g.add_color_stop_rgba(u, *dark[:3], k * (0.5 + 0.5 * sh))
        c.set_source(g)
        c.fill()
    if open_ > 0.03:
        ln = ta * 1.5 * open_
        ends = []
        c.new_path()
        for i in range(6):
            b = (i + 0.5) / 6 * TAU + 0.12 * sway * math.sin(1.0 * t + i)
            ex, ey = ln * 0.85 * math.cos(b), top - ln * 0.62 + ln * 0.42 * math.sin(b)
            c.move_to(0.32 * ta * math.cos(b), top + 0.3 * ry * math.sin(b))
            c.curve_to(0.5 * ln * math.cos(b), top - ln * 0.35, 0.8 * ln * math.cos(b), ey - ln * 0.05, ex, ey)
            ends.append((ex, ey))
        _rgba(c, ink, 0.8)
        c.set_line_width(w * 0.22 + 1.5 * lw)
        c.stroke_preserve()
        _rgba(c, mix(flesh, JELLY_L, 0.35))
        c.set_line_width(w * 0.22)
        c.stroke()
        for ex, ey in ends:
            c.new_sub_path()
            c.arc(ex, ey, w * 0.14, 0, TAU)
        _rgba(c, tips)
        c.fill()


B_LEN, B_R0, B_R1 = 560.0, 96.0, 80.0


def draw_branch(c, x, y, s=1.0, t=0.0, ang=0.0, open_=0.8, sway=1.0, algae=1.0, pigment=1.0, colour="pink", seed=0, lean=0.25, cup=24.0):
    """One finger with its polyps. lean = how far its tip leans towards us (radians), cup = half width of one cup at s = 1."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    _finger(c, B_LEN, B_R0, B_R1, cup, algae, pigment, colour, lean, t, open_, sway, seed)
    c.restore()


def branch_point(u, side, x, y, s=1.0, ang=0.0, lean=0.25):
    px, py = side * lerp(B_R0, B_R1, u), -B_LEN * u * math.cos(lean)
    return x + s * (px * math.cos(ang) - py * math.sin(ang)), y + s * (px * math.sin(ang) + py * math.cos(ang))


# ================================================================ the whole colony, from a picture cache
_colony = {}
C_ELEV = 0.46


def _build_colony(w, algae, pigment, colour, seed):
    """Draw one bush, w px wide, into its own picture: about 100 fingers, the far ones first."""
    W_, H_ = int(w * 1.06) + 8, int(w * 0.74) + 8
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W_, H_)
    c = cairo.Context(surf)
    c.translate(W_ / 2, H_ - w * 0.065)
    rnd = rng(seed * 31 + 7)
    a, r, top, lift = w * 0.455, w * 0.038, w * 0.30, w * 0.13
    se, ce = math.sin(C_ELEV), math.cos(C_ELEV)
    skin, ink = _skin(algae, pigment, colour), _ink(algae, pigment, colour)
    deep = 0.18 + 0.82 * algae
    c.move_to(-w * 0.15, -w * 0.01)                                          # the short foot it stands on
    c.curve_to(-w * 0.12, -lift * 0.7, -w * 0.17, -lift, -w * 0.20, -lift * 1.6)
    c.line_to(w * 0.20, -lift * 1.6)
    c.curve_to(w * 0.17, -lift, w * 0.12, -lift * 0.7, w * 0.16, -w * 0.01)
    c.curve_to(w * 0.05, w * 0.02, -w * 0.06, w * 0.02, -w * 0.15, -w * 0.01)
    c.close_path()
    _rgba(c, mix(skin, INK, 0.40 * deep))
    c.fill_preserve()
    _rgba(c, ink, 0.9)
    c.set_line_width(max(1, w * 0.004))
    c.stroke()
    ellipse(c, 0, -lift - w * 0.115, a * 0.78, w * 0.125)                     # the dark heart of the bush, between the fingers
    _rgba(c, mix(skin, INK, 0.62 * deep))
    c.fill()
    n = 88
    fingers = []
    for i in range(n):
        rho, ph = math.sqrt((i + 0.5) / n), i * 2.39996 + seed
        q = a * rho * rnd.uniform(0.94, 1.04)
        tip = (q * math.cos(ph), q * math.sin(ph), top * (1 - 0.42 * rho ** 2.6) * rnd.uniform(0.93, 1.05))
        fingers.append((tip, (tip[0] * 0.62, tip[1] * 0.62, top * 0.16 * (1 - rho)), i))
    for tip, foot, i in sorted(fingers, key=lambda q: q[0][1]):
        d = [p - q for p, q in zip(tip, foot)]
        L = math.sqrt(sum(v * v for v in d))
        lean = math.asin(clamp((d[1] * ce + d[2] * se) / L, -1, 1))           # towards the viewer
        c.save()
        c.translate(foot[0], foot[1] * se - foot[2] * ce - lift)
        c.rotate(math.atan2(d[0], -(d[1] * se - d[2] * ce)))
        _finger(c, L, r, r * 0.90, r * 0.25, algae, pigment, colour, lean, seed=i * 1.7, fine=False)
        c.restore()
    surf.flush()
    return surf


def _layer(px, algae, pigment, colour, seed):
    key = (px, algae, pigment, colour if pigment else "", seed)
    if key not in _colony:
        while len(_colony) > 40:
            _colony.pop(next(iter(_colony)))
        _colony[key] = _build_colony(px, algae, pigment, colour, seed)
    return _colony[key]


def draw_colony(c, x, y, w, algae=1.0, pigment=1.0, colour="pink", seed=0, alpha=1.0, flip=False, seeds=4):
    """A whole bush. Four ready pictures (bare, golden, coloured, both) are mixed, so fading and coming back costs almost nothing.
    Only `seeds` different shapes are kept (seed % seeds)."""
    if alpha <= 0 or w < 2:
        return
    scale = math.hypot(*c.user_to_device_distance(1, 0))
    px = min(1700, max(60, int(60 * 1.28 ** math.ceil(math.log(max(1.0, w * scale / 60)) / math.log(1.28) - 1e-6))))
    seed %= seeds
    p = clamp(pigment) ** 0.55                                                # her own colour holds on longer than the brown, so a fading
    a = clamp(algae) ** (0.8 + 0.8 * p)                                       # colony goes through a pale version of it and never through grey
    c.save()
    c.translate(x, y)
    c.scale(w / px * (-1 if flip else 1), w / px)

    def put(al, pi, k):
        surf = _layer(px, al, pi, colour, seed)
        c.set_source_surface(surf, -surf.get_width() / 2, -surf.get_height() + px * 0.065)
        c.paint_with_alpha(k)

    def mixed(al, k):                                                        # the same shape in two colours, mixed by p
        plain = p <= 0.001 or p >= 0.999
        if k < 0.999 and not plain:
            c.push_group()
        put(al, 1 if p >= 0.999 else 0, k if plain else 1)
        if not plain:
            put(al, 1, p)
            if k < 0.999:
                c.pop_group_to_source()
                c.paint_with_alpha(k)
    if alpha < 1:
        c.push_group()
    if a < 0.999:
        mixed(0, 1)
    if a > 0.001:
        mixed(1, a)
    if alpha < 1:
        c.pop_group_to_source()
        c.paint_with_alpha(alpha)
    c.restore()


# ================================================================ cut open
def _outer(side, f):
    """The line her flesh follows on one side: along the stone, up the cup, over the rim and up her body to the top."""
    xd, yd = _pr(f, f["r"] * 0.97, 0, f["h"])
    return [(side * a, b) for a, b in ((330, 152), (262, 146), (205, 142), (158, 122), (128, 78), (112, 26), (96, 2), (xd * 0.92, lerp(0, yd, 0.45)), (xd, yd + 2))]


_INNER = [(-84, 8), (-80, 60), (-72, 112), (-50, 150), (0, 164), (50, 150), (72, 112), (80, 60), (84, 8)]


def _walk(pts, step, start=0.0):
    """Evenly spaced points with their directions along a smooth line: [(x, y, dx, dy)]."""
    poly, n = [], len(pts)
    for i in range(n - 1):
        four = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(n - 1, i + 2)]
        for k in range(12):
            u = k / 12
            poly.append(tuple(0.5 * (2 * b + (d - a) * u + (2 * a - 5 * b + 4 * d - e) * u * u + (3 * b - a - 3 * d + e) * u ** 3) for a, b, d, e in zip(*four)))
    poly.append(pts[-1])
    out, want, gone = [], start, 0.0
    for (x0, y0), (x1, y1) in zip(poly, poly[1:]):
        d = math.hypot(x1 - x0, y1 - y0) or 1e-6
        while want <= gone + d:
            u = (want - gone) / d
            out.append((lerp(x0, x1, u), lerp(y0, y1, u), (x1 - x0) / d, (y1 - y0) / d))
            want += step
        gone += d
    return out


CUT_R = 5.0


def cut_cells(x=0.0, y=0.0, s=1.0, open_=1.0, hungry=0.0, elev=ELEV):
    """Every place in the cut flesh where an alga can sit (the inner of its two layers)."""
    f = _frame(open_, hungry, elev)
    out = []
    for sd in (-1, 1):
        out += [(px + sd * dy * 5.5, py - sd * dx * 5.5) for px, py, dx, dy in _walk(_outer(sd, f), 11.5, 6)]
    out += [(px + dy * 2, py - dx * 2) for px, py, dx, dy in _walk(_INNER, 13, 8)]
    return [(x + s * a, y + s * b, CUT_R * s) for a, b in out]


def cut_exit(x=0.0, y=0.0, s=1.0, open_=1.0, hungry=0.0, elev=ELEV):
    """The way out: from the bottom of her belly, up through the middle and out of her mouth."""
    f = _frame(open_, hungry, elev)
    my = _pr(f, 0, 0, f["h"])[1] + 16
    return [(x + s * a, y + s * b) for a, b in ((-40, 120), (-18, 92), (0, 60), (0, 20), (0, my), (6, my - 60), (30, my - 190))]


def _stone(c, path, box, seed=3):
    """White porous coral stone inside a path."""
    bx, by, bw, bh = box
    path()
    g = cairo.LinearGradient(0, by, 0, by + bh)
    g.add_color_stop_rgba(0, *BONE_L[:3], 1)
    g.add_color_stop_rgba(1, *mix(BONE, BONE_D, 0.12)[:3], 1)
    c.set_source(g)
    c.fill()
    c.save()
    path()
    c.clip()
    c.translate(bx + bw / 2, by + bh / 2)
    _bumps(c, ("stone", seed, bw, bh), int(bw * bh / 620), bw, bh, (3.0, 8.5), (2.4, 5.0), seed)
    _rgba(c, mix(BONE_D, INK, 0.30), 0.50)
    c.fill_preserve()
    _rgba(c, mix(BONE_D, INK, 0.55), 0.35)
    c.set_line_width(1.2)
    c.stroke()
    c.restore()
    path()
    _rgba(c, mix(BONE_D, INK, 0.62), 0.9)
    c.set_line_width(3.2)
    c.stroke()


def draw_cut(c, st, x, y, s=1.0, t=0.0, algae=1.0, pigment=1.0, colour="pink", cells=None, open_=1.0, sway=1.0, hungry=0.0, blink=False,
             look=(0.0, 0.0), happy=0.8, mouth=0.0, face=True, elev=ELEV, alpha=1.0, seed=3402):
    """Sherbet with the front of her cup and body cut away. The algae are drawn larger than life here, or they could not be seen."""
    f = _frame(open_, hungry, elev)
    ink = _ink(algae, pigment, colour)
    look_ = (algae, pigment, colour, ink)
    xd, yd = _pr(f, f["r"] * 0.97, 0, f["h"])
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    if alpha < 1:
        c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    arms = [_tentacle(f, i, t, sway, hungry, 0.0, seed) for i in range(N)]
    for i in _BACK:
        _draw_tentacle(c, arms[i], *look_, seed + i)
    col, _ = _flesh(algae, pigment, colour, 0.14)
    c.move_to(-xd, yd)                                                       # her hollow middle
    c.curve_to(-xd * 0.95, yd * 0.5, -90, yd * 0.2, -90, 4)
    c.curve_to(-88, 90, -84, 170, 0, 172)
    c.curve_to(84, 170, 88, 90, 90, 4)
    c.curve_to(90, yd * 0.2, xd * 0.95, yd * 0.5, xd, yd)
    c.close_path()
    g = cairo.LinearGradient(0, yd, 0, 170)
    g.add_color_stop_rgba(0, *mix(col, INK, 0.05 + 0.25 * algae)[:3], 1)
    g.add_color_stop_rgba(1, *mix(mix(col, JELLY_L, 0.45), hexc("#f0b8a4"), 0.30)[:3], 1)
    c.set_source(g)
    c.fill()
    for q in (-52, -27, 27, 52):                                             # inner folds hang from the top
        c.move_to(q * 0.9, yd + 30)
        c.curve_to(q * 1.15, 40, q * 1.1, 90, q * 0.8, 150)
        _rgba(c, mix(col, JELLY_L, 0.55), 0.55)
        c.set_line_width(11)
        c.stroke()

    def stone():
        c.move_to(-330, 160)
        for q in ((-262, 154), (-205, 150), (-160, 130), (-132, 84), (-116, 32), (-104, 12), (-90, 12)):
            c.line_to(*q)
        c.curve_to(-84, 90, -80, 162, 0, 164)
        c.curve_to(80, 162, 84, 90, 90, 12)
        for q in ((104, 12), (116, 32), (132, 84), (160, 130), (205, 150), (262, 154), (330, 160)):
            c.line_to(*q)
        c.curve_to(340, 220, 318, 262, 250, 280)
        c.curve_to(120, 306, 60, 286, -40, 300)
        c.curve_to(-160, 312, -320, 290, -334, 230)
        c.close_path()
    _stone(c, stone, (-340, 0, 680, 330))
    solid = mix(mix(JELLY, JELLY_L, 0.4), col, 0.35 + 0.4 * clamp(algae))

    def skin_line(pts, wd):
        for col_, w_ in ((ink, wd + 6), (solid, wd)):
            smooth_path(c, pts)
            _rgba(c, col_, 1)
            c.set_line_width(w_)
            c.stroke()
    c.save()
    c.rectangle(-331, -600, 662, 1200)
    c.clip()
    skin_line(_INNER, 15)
    for sd in (-1, 1):
        line = _outer(sd, f)
        skin_line(line, 25)
        for k, (px, py, dx, dy) in enumerate(_walk(line, 9, 2)):              # the outer of the two layers is clearer and carries her own colour
            (c.move_to if k == 0 else c.line_to)(px - sd * dy * 7.5, py + sd * dx * 7.5)
        _rgba(c, mix(JELLY_L, _col(colour), 0.70 * clamp(pigment)), 0.95)
        c.set_line_width(8.5)
        c.stroke()
    c.restore()
    ty = yd + f["r"] * f["se"] - 12                                          # the short throat below her mouth: a soft sleeve, open at the end
    c.move_to(-30, ty)
    c.curve_to(-20, ty + 18, -18, 18, -22, 46)
    c.curve_to(-10, 53, 10, 53, 22, 46)
    c.curve_to(18, 18, 20, ty + 18, 30, ty)
    c.close_path()
    g = cairo.LinearGradient(-24, 0, 24, 0)
    for u, k in ((0, 0.0), (0.5, 0.55), (1, 0.0)):
        g.add_color_stop_rgba(u, *mix(mix(solid, JELLY_L, 0.25), hexc("#9c5048"), k)[:3], 1)
    c.set_source(g)
    c.fill_preserve()
    _rgba(c, ink, 0.55)
    c.set_line_width(3)
    c.stroke()
    spots = cut_cells(0, 0, 1.0, open_, hungry, elev)
    if cells:
        for i, q in enumerate(spots):
            cells(c, i, *q)
    else:
        order = list(range(len(spots)))
        rng(41).shuffle(order)
        order = order[:int(round(len(order) * clamp(algae)))]
        for col_, k, off in ((INK, 1.0, 0.0), (hexc("#d08f32"), 0.76, 0.0), (hexc("#f6d58a"), 0.30, -0.22)):
            c.new_path()
            for i in order:
                px, py, r = spots[i]
                c.new_sub_path()
                c.arc(px + off * r, py + off * r, r * k, 0, TAU)
            _rgba(c, col_, 0.95)
            c.fill()
    _disc(c, f, *look_, seed)
    if face:
        _face(c, st, f, blink, look, happy, mouth, hungry)
    for i in _FRONT:                                                         # the arms in front went with the cut
        if abs(math.cos((i + 0.5) / N * TAU)) > 0.60:
            _draw_tentacle(c, arms[i], *look_, seed + i)
    if alpha < 1:
        c.pop_group_to_source()
        c.paint_with_alpha(alpha)
    c.restore()


# ================================================================ very close: the layers of her flesh
TW, TN = 1080.0, 7


def _wave(px, t):
    return 7 * math.sin(px / 190 + 0.7 * t) + 4 * math.sin(px / 83 - 0.5 * t)


def tissue_cells(x=540.0, y=0.0, s=1.0, t=0.0):
    out = []
    for i in range(TN):
        px = (i - (TN - 1) / 2) * TW / TN
        out.append((x + s * px, y + s * _wave(px, t), 50 * s))
    return out


def draw_tissue(c, st, x, y, s=1.0, t=0.0, algae=1.0, pigment=1.0, colour="pink", cells=None, seed=9, depth=700):
    """From the top: sea, clear outer cells with her own colour, a thin jelly layer, inner cells each with its alga, a narrow gap, white stone."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    x0, x1 = -TW / 2 - 60, TW / 2 + 60
    line = mix(hexc("#b0705f"), INK_PALE, 0.35 * (1 - clamp(algae)))
    nucleus, tint = hexc("#d99aa0"), _col(colour)
    xs = [x0 + (x1 - x0) * i / 28 for i in range(29)]

    def edge(dy, rev=False, first=False, amp=1.0):
        for k, px in enumerate(reversed(xs) if rev else xs):
            (c.move_to if first and k == 0 else c.line_to)(px, dy + amp * _wave(px, t))

    def band(a, b, col0, col1, al=1.0, amp1=1.0):
        edge(a, first=True)
        edge(b, rev=True, amp=amp1)
        c.close_path()
        g = cairo.LinearGradient(0, a, 0, b)
        g.add_color_stop_rgba(0, *col0[:3], al)
        g.add_color_stop_rgba(1, *col1[:3], al)
        c.set_source(g)
        c.fill()
    band(-100, 70, hexc("#e8f0f2"), hexc("#e9b7a6"))
    band(64, 215, hexc("#e9b7a6"), hexc("#f6dccf"), amp1=0.0)                 # the gap where her food and water move
    box = (x0, 196, x1 - x0, depth - 196)
    _stone(c, lambda: c.rectangle(*box), box, 13)
    c.rectangle(x0, 168, x1 - x0, 34)                                        # the flat lining that lays down the stone
    _rgba(c, hexc("#f3cdbd"))
    c.fill_preserve()
    for i in range(10):
        c.move_to((i - 4) * 122, 168)
        c.line_to((i - 4) * 122, 202)
    _rgba(c, line, 0.9)
    c.set_line_width(3.2)
    c.stroke()
    for i in range(10):
        ellipse(c, (i - 4.5) * 122, 185, 19, 7)
    _rgba(c, nucleus, 0.75)
    c.fill()
    n = 15                                                                   # the outer layer: tall clear cells
    q = TW / n
    band(-196, -104, mix(JELLY_L, tint, 0.34 * clamp(pigment)), mix(JELLY_L, hexc("#f7cfc0"), 0.35), 0.95)
    rnd = rng(seed)
    for i in range(-1, n + 1):
        px = (i - (n - 1) / 2) * q
        yy = _wave(px, t)
        c.move_to(px + q / 2, -192 + _wave(px + q / 2, t))
        c.line_to(px + q / 2, -106 + _wave(px + q / 2, t))
        _rgba(c, line, 0.65)
        c.set_line_width(2.8)
        c.stroke()
        ellipse(c, px, -126 + yy, 13, 9)
        _rgba(c, nucleus, 0.80)
        c.fill()
        for k in range(9):                                                   # her own colour, packed near the sunny side
            ellipse(c, px + rnd.uniform(-0.38, 0.38) * q, -178 + 36 * rnd.random() ** 1.4 + yy, rnd.uniform(4, 7.5), rnd.uniform(4, 6.5))
            if k < 9 * clamp(pigment):
                _rgba(c, mix(tint, INK, 0.12 * (k % 3)), 0.85)
                c.fill()
            c.new_path()
    for dy in (-196, -104):
        edge(dy, first=True)
    _rgba(c, line, 0.95)
    c.set_line_width(4)
    c.stroke()
    for i in range(56):                                                      # fine hairs on the sea side
        px = x0 + (x1 - x0) * i / 55
        yy = -198 + _wave(px, t)
        c.move_to(px, yy)
        c.curve_to(px, yy - 8, px + 3 * math.sin(3 * t + i * 0.6), yy - 14, px + 7 * math.sin(3 * t + i * 0.6), yy - 21)
    _rgba(c, line, 0.45)
    c.set_line_width(2)
    c.stroke()
    band(-102, -82, hexc("#e2eef2"), hexc("#f2f8fa"))                         # the thin jelly layer between
    cell_w = TW / TN                                                         # the inner layer: one big clear cell round every alga
    for i in range(-1, TN + 1):
        px = (i - (TN - 1) / 2) * cell_w
        yy = _wave(px, t)
        h, a, b = 80, px - cell_w / 2 + 2, px + cell_w / 2 - 2
        c.move_to(a, -h + yy)
        c.line_to(b, -h + yy)
        c.line_to(b, h - 40 + yy)
        c.curve_to(b, h - 8 + yy, b - 16, h + 6 + yy, px, h + 10 + yy)
        c.curve_to(a + 16, h + 6 + yy, a, h - 8 + yy, a, h - 40 + yy)
        c.close_path()
        g = cairo.RadialGradient(px, yy, 30, px, yy, 110)
        g.add_color_stop_rgba(0, *hexc("#fff6ee")[:3], 0.97)
        g.add_color_stop_rgba(1, *hexc("#f6cbb9")[:3], 0.97)
        c.set_source(g)
        c.fill_preserve()
        _rgba(c, line, 0.95)
        c.set_line_width(3.8)
        c.stroke()
        ellipse(c, b - 19, h - 22 + yy, 13, 9.5, -0.7)
        _rgba(c, nucleus, 0.85)
        c.fill()
    order = [3, 0, 5, 2, 6, 1, 4]                                             # the one in the middle is the last to go
    left = int(math.ceil(TN * clamp(algae) - 1e-6))
    for i, (px, py, r) in enumerate(tissue_cells(0, 0, 1.0, t)):
        if cells:
            cells(c, i, px, py, r)
        elif order.index(i) < left:
            from characters import butter
            c.new_path()
            c.arc(px, py, r * 1.14, 0, TAU)
            c.set_source_rgba(1, 1, 1, 0.55)
            c.fill_preserve()
            _rgba(c, line, 0.40)
            c.set_line_width(2)
            c.stroke()
            butter.draw_plain(c, px, py, r, seed=i, phase=t)
    c.restore()
