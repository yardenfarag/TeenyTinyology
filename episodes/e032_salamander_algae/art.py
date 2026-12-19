"""Props of episode 032: the egg mass, one big egg, the wood frog tadpole, oxygen, the old drawing, animals with a backbone.

mass(c, st, t, x, y, s, green, age, ...)   a lump of clear jelly on a drowned twig with about 60 eggs in it. green 0..1 or f(i) per egg, age or f(i), dent = (angle, depth)
            a nibble pushes the jelly in. EGGS[i] = (x, y, r) in mass units; egg 0 (the middle) is Pretzel's. eggs(i) False leaves one out.
big_egg(c, t, x, y, r, green, light, inside, algae, open_, ...)   one egg, close: clear skin, the algae along its inner wall, `inside(c)` in the middle
baby_in(c, st, x, y, s, ang, **kw)   Pretzel as egg / baby with the middle of her curled body on (x, y)
wall_place(i, n)   where alga i of n sits on the inside of the egg, unit circle + depth
"""
import math

import cairo

from characters import matcha, pretzel
from engine.core import TAU, clamp, ease, ellipse, hexc, lerp, mix, prog, rng, rot_pt, rounded_rect, smooth_path

INK = hexc("#3b2a1c")


# ================================================================ eggs in the jelly
def _eggs():
    """62 places packed in a rounded lump, the middle one first."""
    out = [(0.0, 0.0, 47.0)]
    r = rng(8)
    tries = 0
    while len(out) < 62 and tries < 60000:
        tries += 1
        a, d = r.uniform(0, TAU), math.sqrt(r.random())
        x, y = 338 * d * math.cos(a), 268 * d * math.sin(a)
        q = r.uniform(38, 47)
        if all(math.hypot(x - u, y - v) > (q + w) * (0.78 if i else 1.03) for i, (u, v, w) in enumerate(out)):
            out.append((x, y, q))
    head = out[0]
    return [head] + sorted(out[1:], key=lambda e: e[1] * 0.2 + e[2] * 3)      # small (far) ones first, so near ones overlap them


EGGS = _eggs()


def _jelly_path(c, t, dent=None, k=1.0):
    n = 60
    pts = []
    for i in range(n):
        a = TAU * i / n
        lob = 1 + 0.050 * math.sin(5 * a + 0.8) + 0.030 * math.sin(8 * a + 2.1) + 0.010 * math.sin(3 * a + t * 1.1) + 0.006 * math.sin(7 * a - t * 1.6)
        q = lob
        if dent and dent[1]:
            d = (a - dent[0] + math.pi) % TAU - math.pi
            q -= 0.16 * dent[1] * math.exp(-(d / 0.22) ** 2) - 0.035 * dent[1] * math.exp(-((abs(d) - 0.48) / 0.22) ** 2)
        pts.append((392 * k * q * math.cos(a), 322 * k * q * math.sin(a)))
    smooth_path(c, pts, closed=True)


TWIG_DY = 80                                                                  # so it passes under Pretzel's egg, never behind her dark dot


def twig(c, night=0.0):
    """The drowned twig that carries the lump: goes through it from the lower left to the upper right."""
    for w, col in ((26, "#2b2016"), (19, "#6b5136"), (7, "#9a7b54")):
        col = mix(hexc(col), hexc("#1c2c3c"), 0.55 * night)
        for pts, k in (([(-640, 330), (-420, 250), (-160, 120), (110, -60), (330, -190), (560, -400)], 1.0), ([(330, -190), (440, -190), (560, -150)], 0.5), ([(-420, 250), (-520, 170), (-560, 60)], 0.5)):
            smooth_path(c, [(x, y + TWIG_DY - (3 if w == 7 else 0)) for x, y in pts])
            c.set_source_rgba(*col[:3], 1 if w > 7 else 0.6)
            c.set_line_width(w * k)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke()


def branch(c, y=760, x0=-40, x1=1120, k=1.0, night=0.0, wave=14):
    """One long drowned branch across the picture (carries the lumps). k = how thick."""
    pts = [(lerp(x0, x1, i / 8), y + 60 - 110 * i / 8 + wave * math.sin(i * 1.7)) for i in range(9)]
    for w, col in ((25, "#2b2016"), (18, "#6b5136"), (6, "#9a7b54")):
        smooth_path(c, [(x, q - (3 * k if w == 6 else 0)) for x, q in pts])
        c.set_source_rgba(*mix(hexc(col), hexc("#1c2c3c"), 0.45 * night)[:3], 1 if w > 6 else 0.6)
        c.set_line_width(w * k)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()


def mini(c, x, y, s, age, t, seed, dead=0.0):
    """A baby in a small egg, drawn with a few strokes. Size: egg radius 47 = s 1."""
    k1, k2 = ease(prog(age, 0.05, 0.35)), ease(prog(age, 0.35, 0.9))
    r = rng(seed)
    a = r.uniform(0, TAU) + 0.25 * math.sin(t * 0.5 + seed) * k1
    wig = k2 * math.sin(t * (5 + seed % 3) + seed) * (0.5 + 0.5 * math.sin(t * 0.9 + 2.3 * seed))
    dark = mix(mix(hexc("#2d2521"), hexc("#4d4a35"), k2), hexc("#d9d6c8"), dead)
    c.save()
    c.translate(x, y)
    c.rotate(a)
    c.scale(s, s)
    if k1 < 0.15:
        c.arc(0, 0, 12.5, 0, TAU)
        c.set_source_rgba(*dark[:3], 1)
        c.fill()
        ellipse(c, 1.5, 6, 9, 5)
        c.set_source_rgba(*hexc("#a8937c")[:3], 0.8)
        c.fill()
        c.arc(-4, -5, 2.4, 0, TAU)
        c.set_source_rgba(1, 1, 1, 0.6)
        c.fill()
        c.restore()
        return
    L = lerp(17, 72, k2) * lerp(0.8, 1, k1)
    bend = lerp(1.0, 3.7, k2) + 0.5 * wig
    n = 20
    pts, x0, y0 = [], 0.0, 0.0
    for i in range(n + 1):
        u = i / n
        pts.append((x0, y0))
        th = bend * (u - 0.5) + 0.35 * wig * math.sin(u * 5)
        x0, y0 = x0 + math.cos(th) * L / n, y0 + math.sin(th) * L / n
    mx, my = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    pts = [(p[0] - mx, p[1] - my) for p in pts]
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    w0, w1 = lerp(21, 11.5, k2), lerp(17, 2.2, k2)
    if k2 > 0.4:                                                              # clear tail fin
        for i in range(8, n):
            c.move_to(*pts[i])
            c.line_to(*pts[i + 1])
            c.set_source_rgba(*mix(dark, (1, 1, 0.9, 1), 0.5)[:3], 0.35)
            c.set_line_width(11 * math.sin(math.pi * (i - 7) / (n - 6)) + 2)
            c.stroke()
    for i in range(n):
        u = i / n
        c.move_to(*pts[i])
        c.line_to(*pts[i + 1])
        c.set_source_rgba(*dark[:3], 1)
        c.set_line_width(lerp(w0, w1, ease(u) if k2 > 0.5 else u) + 3.5 * k2 * math.sin(math.pi * clamp((u - 0.15) / 0.5)))
        c.stroke()
    if k2 > 0.35:
        hx, hy = pts[0]
        ellipse(c, hx, hy, 8.2, 7.0, -bend / 2)
        c.set_source_rgba(*dark[:3], 1)
        c.fill()
        for j in range(3):                                                    # gills
            q = -bend * 0.4 - 1.3 - 0.35 * j
            c.move_to(*pts[3])
            c.line_to(pts[3][0] + math.cos(q) * 11, pts[3][1] + math.sin(q) * 11)
            c.set_source_rgba(*mix(hexc("#a65c4c"), dark, 0.3 + 0.7 * dead)[:3], k2)
            c.set_line_width(2.2)
            c.stroke()
        c.arc(hx - 1, hy - 1.5, 1.7, 0, TAU)
        c.set_source_rgba(0.04, 0.03, 0.02, 1 - dead)
        c.fill()
    c.restore()


def _small_egg(c, x, y, r, g, depth, night):
    """One egg in the lump: a clear ball; green ones are a clear green ball with a darker rim, the way the real ones look."""
    grn, rim = mix(hexc("#b5d95a"), hexc("#3f7f6a"), 0.55 * night), mix(hexc("#5f9a2c"), hexc("#235a50"), 0.5 * night)
    clear = mix((0.97, 1, 0.94, 1), hexc("#8fb4cc"), night)
    gr = cairo.RadialGradient(x - r * 0.2, y - r * 0.25, r * 0.1, x, y, r)
    c0, c1 = mix(clear, grn, g), mix(clear, rim, g)
    gr.add_color_stop_rgba(0, *c0[:3], lerp(0.10, 0.50, g))
    gr.add_color_stop_rgba(0.70, *c0[:3], lerp(0.17, 0.74, g))
    gr.add_color_stop_rgba(0.93, *c1[:3], lerp(0.34, 0.90, g))
    gr.add_color_stop_rgba(1, *c1[:3], lerp(0.50, 0.92, g))
    c.arc(x, y, r, 0, TAU)
    c.set_source(gr)
    c.fill()
    c.arc(x, y, r - 1, 0, TAU)
    c.set_source_rgba(*mix(mix((1, 1, 1, 1), hexc("#b7d2e6"), night), hexc("#3f6f1e"), 0.8 * g)[:3], 0.55 - 0.2 * depth)
    c.set_line_width(2.2)
    c.stroke()


def _cloudy(c, x, y, r):
    """An egg that stopped growing: milky, with a small still cream dot."""
    g = cairo.RadialGradient(x, y, r * 0.1, x, y, r * 0.95)
    g.add_color_stop_rgba(0, *hexc("#f6efda")[:3], 0.80)
    g.add_color_stop_rgba(1, *hexc("#f0ead8")[:3], 0.30)
    c.arc(x, y, r * 0.95, 0, TAU)
    c.set_source(g)
    c.fill()
    c.arc(x, y, r * 0.31, 0, TAU)
    c.set_source_rgba(*hexc("#e9dcb8")[:3], 1)
    c.fill_preserve()
    c.set_source_rgba(*hexc("#a8946a")[:3], 0.85)
    c.set_line_width(r * 0.05)
    c.stroke()


def _glints(c, x, y, r, a=1.0):
    ellipse(c, x - r * 0.40, y - r * 0.48, r * 0.24, r * 0.11, -0.75)
    c.set_source_rgba(1, 1, 1, 0.85 * a)
    c.fill()
    c.arc(x + r * 0.10, y + r * 0.06, r * 0.80, 0.35, 1.15)
    c.set_source_rgba(1, 1, 1, 0.32 * a)
    c.set_line_width(r * 0.07)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.stroke()


def mass(c, st, t, x, y, s=1.0, green=0.0, age=0.8, dent=None, night=0.0, with_twig=True, eggs=None, hide=(), dead=(), empty=None, focus=0.0, sway=1.0):
    """dead = eggs whose baby did not make it: still, cloudy cream dots. empty(i) 0..1 = its baby has left (the caller draws her)."""
    gf = green if callable(green) else (lambda i: green)
    af = age if callable(age) else (lambda i: age)
    c.save()
    c.translate(x, y)
    c.rotate(0.010 * math.sin(t * 0.8) * sway)
    c.scale(s, s)
    if with_twig:
        twig(c, night)
    gm = sum(gf(i) for i in range(len(EGGS))) / len(EGGS)
    tint = mix(mix((0.95, 1, 0.93, 1), hexc("#c9e37a"), 0.75 * gm), hexc("#6f97b4"), 0.75 * night)
    _jelly_path(c, t, dent)                                                   # the lump: clear, a little milky towards the edge
    g = cairo.RadialGradient(-60, -90, 30, 0, 0, 400)
    g.add_color_stop_rgba(0, *tint[:3], 0.16)
    g.add_color_stop_rgba(0.72, *tint[:3], 0.24)
    g.add_color_stop_rgba(1, *tint[:3], 0.46)
    c.set_source(g)
    c.fill()
    c.save()
    _jelly_path(c, t, dent)
    c.clip()
    r = rng(4)
    for i in range(22):                                                       # folds in the jelly
        a = r.uniform(0, TAU)
        c.arc(r.uniform(-300, 300), r.uniform(-240, 240), r.uniform(50, 150), a, a + r.uniform(0.6, 1.6))
        c.set_source_rgba(1, 1, 0.95, 0.12 * (1 - 0.5 * night))
        c.set_line_width(r.uniform(4, 11))
        c.stroke()
    c.restore()
    for i in list(range(1, len(EGGS))) + [0]:
        if i in hide or (eggs and not eggs(i)):
            continue
        ex, ey, er = EGGS[i]
        if dent and dent[1]:                                                  # the push goes into the lump
            d = math.hypot(ex - 392 * math.cos(dent[0]), ey - 322 * math.sin(dent[0]))
            q = 26 * dent[1] * math.exp(-(d / 130) ** 2)
            ex, ey = ex - q * math.cos(dent[0]), ey - q * math.sin(dent[0])
        ex, ey = ex + 1.8 * math.sin(t * 0.9 + i), ey + 1.8 * math.sin(t * 0.7 + 2 * i)
        depth = clamp((47 - er) / 9)
        em = empty(i) if empty else 0.0
        _small_egg(c, ex, ey, er, clamp(gf(i)) * (1 - 0.55 * em), depth, night)
        if i in dead:
            _cloudy(c, ex, ey, er)
        elif em <= 0:
            mini(c, ex, ey, er / 47, af(i), t, 300 + i)
        else:                                                                 # an empty one: you see through it, its skin has a gap
            c.arc(ex, ey, er * 0.80, 0, TAU)
            c.set_source_rgba(0.90, 0.98, 0.95, 0.42 * em)
            c.fill()
        if focus and i:                                                       # a little dimmer, the colour of the water: never green here
            c.arc(ex, ey, er, 0, TAU)
            c.set_source_rgba(*hexc("#5d7f8c")[:3], 0.24 * focus)
            c.fill()
        _glints(c, ex, ey, er, (1 - 0.45 * depth) * (1 - 0.35 * night))
    _jelly_path(c, t, dent)                                                   # wet outer edge
    c.set_source_rgba(1, 1, 0.97, lerp(0.62, 0.40, night))
    c.set_line_width(5)
    c.stroke()
    c.save()
    _jelly_path(c, t, dent)
    c.clip()
    _jelly_path(c, t, dent, 0.965)
    c.set_source_rgba(1, 1, 0.97, 0.16)
    c.set_line_width(13)
    c.stroke()
    c.restore()
    for a, L, w in ((3.75, 0.50, 15), (4.45, 0.22, 11), (5.35, 0.16, 8), (0.75, 0.30, 7)):          # shine on the lump
        pts = [(360 * math.cos(a + L * (j / 8 - 0.5)), 292 * math.sin(a + L * (j / 8 - 0.5))) for j in range(9)]
        smooth_path(c, pts)
        c.set_source_rgba(1, 1, 1, 0.62 * (1 - 0.4 * night))
        c.set_line_width(w)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()
    c.restore()


def egg_world(x, y, s, i):
    return x + EGGS[i][0] * s, y + EGGS[i][1] * s


# ================================================================ one egg, close
def wall_place(i, n):
    """Even spread over the inside of a ball: (x, y, z), z > 0 = the side near us."""
    z = 1 - 2 * (i + 0.5) / n
    rad = math.sqrt(1 - z * z)
    a = i * 2.39996
    return rad * math.cos(a), rad * math.sin(a), z


WALL_N = 420
HOME = (-0.63, 0.40)                                                          # Matcha's place on the wall (unit circle): the crowd spreads from here


def _order(n):
    r = rng(123)
    return sorted(range(n), key=lambda i: math.dist(wall_place(i, n), HOME + (0.55,)) + r.uniform(0, 0.55))


ORDER = _order(WALL_N)
WALL = [wall_place(ORDER[j], WALL_N) for j in range(WALL_N)]
EDGE = [j for j, (x, y, z) in enumerate(WALL) if abs(z) < 0.62]                # the ones near the edge of the round, they hide nothing


def wall_algae(c, t, x, y, r, count, light=0.0, size=0.034, front=True, born=None, skip=()):
    """The algae on the inner wall. count of WALL_N are there; near ones in front of the baby are fewer and paler, so she stays in view."""
    for j in range(min(math.ceil(count), WALL_N)):
        u, v, z = WALL[j]
        if (z > 0) != front or j in skip:
            continue
        if front and math.hypot(u, v) < 0.78:
            continue                                                          # keep the window to the baby free
        q = size * r * (1.08 if z > 0 else 0.86) * (0.85 + 0.3 * ((j * 0.618) % 1)) * clamp((count - j) / max(1.0, 0.10 * count))
        if q < 1:
            continue
        px, py = x + u * r * 0.945 + 1.5 * math.sin(t * 0.8 + j), y + v * r * 0.945 + 1.5 * math.sin(t * 0.7 + 2 * j)
        matcha.draw_sister(c, px, py, q, j, light=light, alpha=(0.95 if z > 0 else 0.62) * (born(j) if born else 1.0))


def big_egg(c, t, x, y, r, green=0.0, light=0.0, inside=None, count=0, open_=0.0, born=None, skip=(), open_ang=-0.55, squash=0.0, size=0.034, alpha=1.0, gloss=1.0):
    """open_ 0..1 tears the skin open at open_ang."""
    if alpha < 1:
        c.push_group()
    c.save()
    c.translate(x, y)
    c.scale(1 + squash, 1 - squash)
    c.translate(-x, -y)
    half = 0.62 * open_

    def round_(k=1.0):
        if open_ > 0.01:
            c.arc(x, y, r * k, open_ang + half, open_ang - half + TAU)
            for m in range(1, 14):                                            # back along the tear: hollow and a little ragged
                e = m / 14
                a = open_ang - half + 2 * half * e
                d = 1 - 0.36 * open_ * math.sin(math.pi * e) ** 0.8 + 0.030 * open_ * math.sin(m * 2.6) * math.sin(math.pi * e)
                c.line_to(x + r * k * d * math.cos(a), y + r * k * d * math.sin(a))
            c.close_path()
        else:
            c.arc(x, y, r * k, 0, TAU)
    for k, a in ((1.15, 0.10), (1.09, 0.12)):                                 # the jelly layers round it
        c.arc(x, y, r * k, 0, TAU)
        c.set_source_rgba(1, 1, 0.94, a)
        c.fill()
    grn, rim = mix(hexc("#cbe77a"), hexc("#e2f78a"), light), mix(hexc("#78ab36"), hexc("#93c83a"), light)
    clear = (0.93, 0.98, 0.90, 1)
    round_()
    g = cairo.RadialGradient(x - r * 0.2, y - r * 0.28, r * 0.1, x, y, r)
    g.add_color_stop_rgba(0, *mix(clear, grn, green)[:3], lerp(0.30, 0.62, green))
    g.add_color_stop_rgba(0.72, *mix(clear, grn, green)[:3], lerp(0.36, 0.74, green))
    g.add_color_stop_rgba(1, *mix(clear, rim, green)[:3], lerp(0.50, 0.92, green))
    c.set_source(g)
    c.fill()
    wall_algae(c, t, x, y, r, count, light, size, front=False, born=born, skip=skip)
    if inside:
        inside(c)
    wall_algae(c, t, x, y, r, count, light, size, front=True, born=born, skip=skip)
    c.new_path()
    c.arc(x, y, r, open_ang + half, open_ang - half + TAU)                    # the skin
    c.set_source_rgba(*mix((1, 1, 0.96, 1), hexc("#4f8224"), 0.65 * green)[:3], 0.95)
    c.set_line_width(r * 0.020)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.stroke()
    c.new_path()
    c.arc(x, y, r * 0.972, open_ang + half, open_ang - half + TAU)
    c.set_source_rgba(1, 1, 0.96, 0.45)
    c.set_line_width(r * 0.012)
    c.stroke()
    if open_ > 0.05:                                                          # the torn edges fold outwards
        for sg in (-1, 1):
            a = open_ang + sg * half
            px, py = x + r * math.cos(a), y + r * math.sin(a)
            tx, ty = x + r * (1 + 0.20 * open_) * math.cos(a - sg * 0.20), y + r * (1 + 0.20 * open_) * math.sin(a - sg * 0.20)
            c.new_path()
            c.move_to(px, py)
            c.curve_to(lerp(px, tx, 0.4) + 8, lerp(py, ty, 0.4), tx, ty, tx + 10 * sg, ty + 12)
            c.set_source_rgba(*mix((1, 1, 0.96, 1), hexc("#7fb04a"), 0.5 * green)[:3], 0.9)
            c.set_line_width(r * 0.026)
            c.stroke()
    c.new_path()
    ellipse(c, x - r * 0.46, y - r * 0.60, r * 0.22, r * 0.085, -0.72)
    c.set_source_rgba(1, 1, 1, 0.80 * gloss)
    c.fill()
    ellipse(c, x - r * 0.68, y - r * 0.34, r * 0.055, r * 0.035, -1.1)
    c.set_source_rgba(1, 1, 1, 0.75 * gloss)
    c.fill()
    c.arc(x, y, r * 0.86, 0.30, 1.10)
    c.set_source_rgba(1, 1, 1, 0.30)
    c.set_line_width(r * 0.045)
    c.stroke()
    c.restore()
    if alpha < 1:
        c.pop_group_to_source()
        c.paint_with_alpha(alpha)


_mid = {}


def baby_mid(age, curl):
    """Middle of her curled body in local units."""
    key = (round(age, 3), round(curl, 2))
    if key not in _mid:
        if len(_mid) > 4000:
            _mid.clear()
        T = pretzel._baby_tube(age, curl, 0, 0)[0]
        xs, ys = [p[0] for p in T.p], [p[1] for p in T.p]
        _mid[key] = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)
    return _mid[key]


def baby_in(c, st, x, y, s, ang=0.0, age=0.8, curl=3.6, **kw):
    mx, my = rot_pt(*baby_mid(age, curl), ang)
    pretzel.draw_baby(c, st, x - mx * s, y - my * s, s, ang, age=age, curl=curl, **kw)
    return x - mx * s, y - my * s


def oxygen(c, x, y, r, a=1.0):
    """Oxygen: a small pale-blue bead with a bright rim."""
    if a <= 0:
        return
    c.new_path()
    c.arc(x, y, r, 0, TAU)
    c.set_source_rgba(*hexc("#55bdeb")[:3], 0.88 * a)
    c.fill_preserve()
    c.set_source_rgba(1, 1, 1, 0.95 * a)
    c.set_line_width(max(1.2, r * 0.24))
    c.stroke()
    c.arc(x - r * 0.3, y - r * 0.35, r * 0.28, 0, TAU)
    c.set_source_rgba(1, 1, 1, 0.95 * a)
    c.fill()


# ================================================================ wood frog tadpole
def tadpole(c, x, y, s, ang, phase, munch=0.0, flip=False):
    """Round dark-brown body with gold flecks, eyes high on the sides, small beaky mouth low at the front, deep clear tail fin. Faces right."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(-s if flip else s, s)
    n = 26
    pts = []
    for i in range(n + 1):
        u = i / n
        pts.append((-48 - 190 * u, 4 + 26 * u * math.sin(phase * 9 - 5.0 * u)))
    up = [(px, py - (7 + 30 * math.sin(math.pi * min(1, 0.10 + 0.92 * i / n)) ** 0.8)) for i, (px, py) in enumerate(pts)]
    lo = [(px, py + (5 + 23 * math.sin(math.pi * min(1, 0.06 + 0.95 * i / n)) ** 0.8)) for i, (px, py) in enumerate(pts)]
    smooth_path(c, up + lo[::-1], closed=True)
    c.set_source_rgba(*hexc("#c9b58a")[:3], 0.55)
    c.fill_preserve()
    c.set_source_rgba(*hexc("#4a3822")[:3], 0.6)
    c.set_line_width(2.6)
    c.stroke()
    r = rng(3)
    for _ in range(30):
        i = r.randrange(2, n - 2)
        e = r.random()
        c.arc(pts[i][0], lerp(up[i][1], lo[i][1], e), r.uniform(1.2, 3), 0, TAU)
        c.set_source_rgba(*hexc("#4a3822")[:3], 0.5)
        c.fill()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        c.move_to(*pts[i])
        c.line_to(*pts[i + 1])
        c.set_source_rgba(*hexc("#54412a")[:3], 1)
        c.set_line_width(lerp(24, 2, (i / n) ** 0.8))
        c.stroke()
    body = [(62, 6), (52, -22), (20, -42), (-22, -42), (-58, -22), (-68, 4), (-54, 28), (-16, 42), (24, 38), (52, 25)]
    smooth_path(c, body, closed=True)
    g = cairo.LinearGradient(0, -44, 0, 44)
    g.add_color_stop_rgba(0, *hexc("#6b5536"))
    g.add_color_stop_rgba(0.55, *hexc("#4c3a24"))
    g.add_color_stop_rgba(1, *hexc("#a08a62"))
    c.set_source(g)
    c.fill_preserve()
    c.set_source_rgba(*hexc("#241a10")[:3], 1)
    c.set_line_width(3.6)
    c.stroke()
    for _ in range(46):
        a, d = r.uniform(0, TAU), math.sqrt(r.random())
        c.arc(-4 + 56 * d * math.cos(a), -4 + 32 * d * math.sin(a), r.uniform(0.9, 2.2), 0, TAU)
        c.set_source_rgba(*hexc("#d8b55a")[:3], 0.65)
        c.fill()
    c.arc(26, -17, 12.5, 0, TAU)
    c.set_source_rgba(*hexc("#d2a53e"))
    c.fill()
    c.arc(27.5, -17, 9.6, 0, TAU)
    c.set_source_rgba(0.06, 0.04, 0.03, 1)
    c.fill()
    c.arc(24, -21, 3.4, 0, TAU)
    c.set_source_rgba(1, 1, 1, 0.95)
    c.fill()
    m = 2 + 6 * munch
    ellipse(c, 59, 13, 5.5, m, 0.3)
    c.set_source_rgba(*hexc("#2a1712"))
    c.fill()
    c.restore()


# ================================================================ the old drawing
def old_sketch(c, t, x, y, r, k, dots):
    """Pen-and-wash drawing of an egg with a baby in it; k 0..1 the pen has drawn it, dots 0..1 the algae dots round the baby."""
    ink = hexc("#4a331f")
    c.save()
    c.set_line_cap(cairo.LINE_CAP_ROUND)

    def pen(pts, w, e, a=0.9):
        m = int(len(pts) * clamp(e))
        for i in range(m - 1):
            c.move_to(*pts[i])
            c.line_to(*pts[i + 1])
            c.set_source_rgba(*ink[:3], a)
            c.set_line_width(w * (0.75 + 0.35 * math.sin(i * 0.21)))
            c.stroke()
    c.arc(x, y, r * 0.95, 0, TAU)
    c.set_source_rgba(*hexc("#b9c08a")[:3], 0.22 * k)
    c.fill()
    for j, (q, w) in enumerate(((1.0, 5.0), (0.93, 2.6))):
        pen([(x + r * q * math.cos(a) * (1 + 0.006 * math.sin(3 * a + j)), y + r * q * math.sin(a) * (1 + 0.008 * math.sin(2 * a + 1 + j))) for a in (-1.9 + TAU * i / 120 for i in range(121))], w, k * 1.7 - 0.2 * j)
    s = r / 190
    mx, my = baby_mid(0.9, 3.9)
    T = pretzel._baby_tube(0.9, 3.9, 0, 0)[0]

    def w2(p):
        return x + (p[0] - mx) * s, y + (p[1] - my) * s
    out = [w2(p) for p in T.outline(m=80)]
    c.move_to(*out[0])
    for p in out[1:]:
        c.line_to(*p)
    c.close_path()
    c.set_source_rgba(*hexc("#e9d6ab")[:3], clamp(k * 3 - 1))
    c.fill_preserve()
    c.set_source_rgba(*hexc("#8a6a44")[:3], 0.30 * clamp(k * 3 - 1.4))
    c.fill()
    pen(out + out[:1], 4.4, k * 2 - 0.5)
    for i in range(26):                                                       # shading strokes along the back
        u = 0.10 + 0.80 * i / 26
        if k * 2 - 0.9 > i / 26:
            a, b = w2(T.at(u, -0.92)), w2(T.at(u + 0.012, -0.25))
            c.move_to(*a)
            c.line_to(*b)
            c.set_source_rgba(*ink[:3], 0.55)
            c.set_line_width(2.2)
            c.stroke()
    if k > 0.75:
        e = w2(T.at(0.90, -0.2))
        c.arc(*e, 7.5 * s, 0, TAU)
        c.set_source_rgba(*ink[:3], 1)
        c.fill()
        c.arc(e[0] - 2.4 * s, e[1] - 2.4 * s, 2.2 * s, 0, TAU)
        c.set_source_rgba(*hexc("#f1e2bd"))
        c.fill()
        p0, p1, q0 = w2(T.at(0.80, 0)), w2(T.at(0.70, 0)), w2(T.at(0.80, -1))
        back, side = math.atan2(p1[1] - p0[1], p1[0] - p0[0]), math.atan2(q0[1] - p0[1], q0[0] - p0[0])
        turn = (side - back + math.pi) % TAU - math.pi
        for j in range(3):                                                    # three short feathery gills behind the eye, pointing back
            gx, gy = w2(T.at(0.815 - 0.035 * j, -0.45 + 0.10 * j))
            a0 = back + turn * (0.62 - 0.22 * j)
            L = (38 - 3 * j) * s
            stalk = [(gx + math.cos(a0 - 0.10 * turn * e) * L * e, gy + math.sin(a0 - 0.10 * turn * e) * L * e) for e in (i / 8 for i in range(9))]
            for i in range(2, 9):
                for sg in (-1, 1):
                    f = (11 - 0.8 * i) * s
                    c.move_to(*stalk[i])
                    c.line_to(stalk[i][0] + math.cos(a0 + sg * 0.85) * f, stalk[i][1] + math.sin(a0 + sg * 0.85) * f)
                    c.set_source_rgba(*hexc("#8a4a34")[:3], 0.80)
                    c.set_line_width(2.2)
                    c.stroke()
            pen(stalk, 3.6, 1)
    rr = rng(31)
    n = 92
    for i in range(n):                                                        # the algae: green dots, all outside the baby
        a = i * 2.39996
        d = lerp(0.70, 0.89, rr.random())
        kk = clamp(dots * n * 1.05 - i)
        if kk <= 0:
            continue
        px, py = x + math.cos(a) * d * r, y + math.sin(a) * d * r
        c.arc(px, py, (9 + 4 * rr.random()) * kk, 0, TAU)
        c.set_source_rgba(*hexc("#7f9a3f")[:3], 0.85)
        c.fill_preserve()
        c.set_source_rgba(*hexc("#46571f")[:3], 0.9)
        c.set_line_width(2)
        c.stroke()
    c.restore()


# ================================================================ a backbone that lights up
SPINES = {                                                                    # along the back, in each animal's own units: head first
    "mango": [(140, -44), (90, -54), (10, -56), (-80, -42), (-178, -8)],
    "plum": [(-20, -176), (14, -164), (52, -146), (80, -118), (88, -86), (100, -56)],
    "mochi": [(168, -206), (128, -176), (60, -152), (-30, -154), (-130, -160), (-200, -128), (-232, -82)],
}


def _smooth_line(pts, n=10):
    out = []
    m = len(pts)
    for i in range(m - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, m - 1)]
        for j in range(n):
            e = j / n
            out.append(tuple(0.5 * (2 * p1[q] + (p2[q] - p0[q]) * e + (2 * p0[q] - 5 * p1[q] + 4 * p2[q] - p3[q]) * e * e + (3 * p1[q] - p0[q] - 3 * p2[q] + p3[q]) * e ** 3) for q in (0, 1)))
    return out + [pts[-1]]


def backbone(c, name, x, y, s, k, w=16.0):
    """The backbone of a cast member drawn at (x, y, s): a soft pale line with small round-edged bones, lit from head to tail with k 0..1."""
    pts = [(x + px * s, y + py * s) for px, py in _smooth_line(SPINES[name])]
    d = [0.0]
    for p, q in zip(pts, pts[1:]):
        d.append(d[-1] + math.dist(p, q))

    def at(e):
        j = next((m for m in range(len(d) - 1) if e <= d[m + 1]), len(d) - 2)
        u = (e - d[j]) / max(1e-6, d[j + 1] - d[j])
        return lerp(pts[j][0], pts[j + 1][0], u), lerp(pts[j][1], pts[j + 1][1], u), math.atan2(pts[j + 1][1] - pts[j][1], pts[j + 1][0] - pts[j][0])
    if k <= 0.01:
        return
    end = d[-1] * clamp(k)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    for m in range(7):                                                        # the glow round it
        c.move_to(*pts[0])
        for i in range(1, 41):
            c.line_to(*at(end * i / 40)[:2])
        c.set_source_rgba(1, 0.97, 0.82, 0.10)
        c.set_line_width(w * (3.6 - 0.40 * m))
        c.stroke()
    n = int(d[-1] / (w * 1.12))
    for i in range(n + 1):
        e = d[-1] * i / n
        on = clamp(k * (n + 4) - i)
        if on < 0.02:
            continue
        px, py, a = at(e)
        ww = w * lerp(1.0, 0.55, i / n)
        c.save()
        c.translate(px, py)
        c.rotate(a)
        c.scale(on, on)
        c.move_to(0, -ww * 0.45)                                              # the small spine on top of each bone
        c.line_to(-ww * 0.25, -ww * 0.95)
        c.set_source_rgba(1, 0.98, 0.90, 0.95)
        c.set_line_width(ww * 0.26)
        c.stroke()
        rounded_rect(c, -w * 0.40, -ww * 0.48, w * 0.80, ww * 0.96, w * 0.22)
        c.set_source_rgba(1, 0.98, 0.90, 1)
        c.fill_preserve()
        c.set_source_rgba(*hexc("#8a6a4a")[:3], 0.55)
        c.set_line_width(1.4)
        c.stroke()
        c.restore()
