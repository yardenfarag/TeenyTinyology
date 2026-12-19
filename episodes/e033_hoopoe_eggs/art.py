"""Extra art for episode 033: other birds preening, the oil pouch cut open, smells, germs at the shell, hatchlings, the notebook.

bird(c, st, kind, x, y, s, pre, ...)   kind "robin" | "duck" | "pigeon"; (x, y) = between the feet, facing right; pre 0 looking ahead
                 .. 1 beak at the oil pouch, stroke 0..1 beak moves along the wing. pouch_at(kind, x, y, s) = world point of the pouch
pouch(c, x, y, s, dark, inside)        the oil pouch cut open (about 300 x 330 at s = 1): pink wall, oil inside, a tuft round the opening on top
smell(c, t, x, y, h, a, n, lean)       ribbons of bad smell rising from (x, y); strong, wave > 1 = thick, soft, very wavy ones
grub(c, x, y, s, ang)                  a juicy caterpillar, held at its middle
drop(c, x, y, r, dark)                 a drop of oil
embryo(c, t)                           a curled chick inside the egg (egg units of papaya.draw_egg, `see`)
hatch(c, x, y, s, k, t, seed)          a brown egg that opens: k 0 whole .. 1 a newly hatched chick sitting in the lower half
scissor(c, x, y, s, open_)             a blob of the powder that cuts germ-killers in two (simplified)
notebook(c, x, y, s, t, k)             a page with two sketched eggs; k = how much is drawn
"""
import math

import cairo

from characters import cheddar, papaya
from characters.papaya import INK, _ccw, _fill, _Head, _hull, _neck, _path, _rad, _spline, _stroke, _tube
from engine.core import TAU, clamp, ease, ellipse, hexc, lerp, mix, rng

BIRDS = {
    "robin": dict(back="#8d7a5e", breast="#e5803a", belly="#efe6d4", wing="#7b6a50", head="#8d7a5e", bill="#4a3f38", leg="#8a5f48", k=0.86, bl=26, bw=6.5, skull=34, tail=92, leglen=66, neck=40, head0=(78, -206)),
    "duck": dict(back="#a39c92", breast="#7a5138", belly="#d9d4c8", wing="#8f887e", head="#2f6b52", bill="#d9b23f", leg="#dd8436", k=1.0, bl=62, bw=14, skull=36, tail=86, leglen=44, neck=38, head0=(104, -262)),
    "pigeon": dict(back="#98a3b1", breast="#8d87a0", belly="#b3bac4", wing="#a9b3bf", head="#75839a", bill="#6a6468", leg="#b9606a", k=0.94, bl=30, bw=8, skull=31, tail=128, leglen=50, neck=34, head0=(92, -248)),
}
TRUNK = [(60, -208), (10, -206), (-60, -184), (-118, -146), (-152, -118), (-168, -98), (-150, -76), (-100, -54), (-40, -42), (20, -44), (74, -66), (106, -106), (112, -152), (96, -190)]
PCH = (-132, -134)                       # the pouch, above the tail


def pouch_at(kind, x, y, s):
    k = BIRDS[kind]["k"] * s
    lift = BIRDS[kind]["leglen"] - 44
    return x + PCH[0] * k, y + (PCH[1] - lift) * k


def bird(c, st, kind, x, y, s, pre=0.0, stroke=0.0, t=0.0, blink=False, glow=0.0):
    B = BIRDS[kind]
    col = {n: hexc(B[n]) for n in ("back", "breast", "belly", "wing", "head", "bill", "leg")}
    lift = B["leglen"] - 44
    c.save()
    c.translate(x, y)
    c.scale(s * B["k"], s * B["k"])
    c.save()                                                 # legs and feet
    for dx, far in ((18, True), (-14, False)):
        lc = mix(col["leg"], INK, 0.3 if far else 0.0)
        for w, cc in ((11, INK), (7, lc)):
            _stroke(c, [(dx - 4, -62 - lift), (dx - 8, -30), (dx, -4)], w, cc)
        if kind == "duck":                                   # webbed
            p = [(dx - 8, -6), (dx + 42, 1), (dx + 30, 6), (dx - 2, 5)]
            _stroke(c, p, 5, INK, close=True)
            _fill(c, p, lc)
        else:
            for ex, ey in ((32, 1), (26, 6), (-18, 3)):
                for w, cc in ((7.5, INK), (4.6, lc)):
                    _stroke(c, [(dx, -4), (dx + ex, ey)], w, cc)
    c.restore()
    c.translate(0, -lift + 1.5 * math.sin(t * 2.1))
    L = B["tail"]
    for w, cc in ((4, None), (0, mix(col["wing"], INK, 0.35))):      # tail
        p = [(-140, -116), (-150 - L, -92 if kind != "duck" else -126), (-146 - L, -68 if kind != "duck" else -104), (-136, -80)]
        if cc is None:
            _stroke(c, p, 7, INK, close=True)
        else:
            _fill(c, p, cc)
    if kind == "duck":
        _stroke(c, _spline([(-150, -118), (-186, -138), (-196, -166), (-176, -170)], 6), 9, INK)
        _stroke(c, _spline([(-150, -118), (-186, -138), (-196, -166), (-176, -170)], 6), 4, hexc("#3d4a44"))
    hx, hy = B["head0"]
    e = ease(pre)
    # the head swings round over the back; `stroke` slides the beak forward along the wing
    reach = 40 * B["skull"] / 37 + B["bl"]
    tx, ty = PCH[0] + 4 + reach * 0.45 + 74 * stroke, PCH[1] - 8 - reach * 0.89 - 10 * stroke
    ox, oy = 52.0, -176.0
    ra, rb = math.hypot(hx - ox, hy - oy), math.hypot(tx - ox, ty - oy)
    ta, tb = math.atan2(hy - oy, hx - ox), math.atan2(ty - oy, tx - ox)
    if tb > ta:
        tb -= TAU
    rr, th = lerp(ra, rb, e), lerp(ta, tb, e)
    h = _Head(ox + rr * math.cos(th), oy + rr * math.sin(th) - 26 * math.sin(math.pi * e), lerp(0.05, 1.10 + 0.12 * math.sin(t * 9) * e, e), 180 * e)
    k = B["skull"] / 37
    mid, wid = _neck((58, -172), (0.35, -0.94), h, k=k, base_w=B["neck"] + 8)

    def skull():
        pts = []
        for px, py, r in ((0, 0, 37), (18, 5, 27)):
            cx, cy = h(px * k, py * k)
            pts += [(cx + r * k * math.cos(TAU * i / 28), cy + r * k * math.sin(TAU * i / 28)) for i in range(28)]
        return _ccw(_hull(pts))

    def bill():
        root = 40 * k
        for side in (1, -1):
            m, w = [], []
            for j in range(9):
                u = j / 8
                m.append(h(root + B["bl"] * u, 8 * k + side * B["bw"] * 0.28 * (1 - u * 0.6) + (4 * math.sin(u * 3) if kind == "duck" else 2 * u)))
                w.append(B["bw"] * ((0.60 + 0.12 * math.sin(u * 3)) if kind == "duck" else lerp(0.62, 0.12, u)) * (1 if u < 0.9 else 0.72))
            p = _tube(m, w)
            _stroke(c, p, 4.5, INK, close=True)
            _fill(c, p, mix(col["bill"], (1, 1, 1, 1), 0.12 if side < 0 else 0.0))
    trunk = _ccw(_spline(TRUNK, 6, closed=True))
    tube, sk = _ccw(_tube(mid, wid)), skull()
    front, facing = h.cy > -0.2, h.sy > 0.55
    if front and not facing:
        bill()
    for p in (trunk, tube, sk):
        _stroke(c, p, 7, INK, close=True)
    c.save()
    for p in (trunk, tube, sk):
        _path(c, p)
    c.clip()
    g = cairo.LinearGradient(-40, -210, 10, -40)
    g.add_color_stop_rgba(0, *col["back"][:3], 1)
    g.add_color_stop_rgba(0.55, *mix(col["back"], col["belly"], 0.6)[:3], 1)
    g.add_color_stop_rgba(1, *col["belly"][:3], 1)
    c.set_source(g)
    c.paint()
    c.set_source(_rad(98, -128, 8, 96, [(0, col["breast"], 1), (0.62, col["breast"], 0.92), (1, col["breast"], 0)]))
    c.paint()
    c.restore()
    c.save()                                                 # neck and head in their own colour
    n = 0 if kind == "pigeon" else 9 if kind == "duck" else 12
    hood = _ccw(_tube(mid[n:], wid[n:]))
    _path(c, hood)
    _path(c, sk)
    c.clip()
    c.set_source(_rad(h.x, h.y, 10, 110, [(0, col["head"], 1), (0.7, col["head"], 1), (1, mix(col["head"], col["breast"], 0.5), 1)]))
    c.paint()
    if kind == "robin":                                      # orange face and throat
        fx, fy = h(26, 16, 0)
        c.set_source(_rad(fx, fy, 14, 52, [(0, col["breast"], 1), (0.75, col["breast"], 1), (1, col["breast"], 0)]))
        c.paint()
    if kind == "pigeon":                                     # the shimmering neck
        nx, ny = mid[9]
        c.set_source(_rad(nx, ny, 4, 46, [(0, hexc("#5f9a86"), 0.9), (0.6, hexc("#8a6aa0"), 0.6), (1, hexc("#8a6aa0"), 0)]))
        c.paint()
    c.restore()
    if kind == "duck":                                       # white ring
        _stroke(c, [(mid[9][0] + (tube[9][0] - mid[9][0]) * q, mid[9][1] + (tube[9][1] - mid[9][1]) * q) for q in (-0.9, 0, 0.9)] if e < 0.02 else [tube[9], tube[2 * len(mid) - 10]], 8, hexc("#f4f0e6"))
    wing = _ccw(_spline([(64, -176), (30, -190), (-40, -170), (-120, -124), (-190, -92), (-150, -86), (-70, -76), (10, -86), (58, -122)], 6, closed=True))
    _stroke(c, wing, 6, INK, 0.95, close=True)
    _fill(c, wing, col["wing"])
    c.save()
    _path(c, wing)
    c.clip()
    for j in range(3):                                       # rows of feathers
        for i in range(9 - j):
            px, py = 46 - i * 21 - j * 12, -160 + j * 24 + i * 7
            _stroke(c, [(px, py), (px - 8, py + 9), (px - 20, py + 8)], 2.4, mix(col["wing"], INK, 0.55), 0.6)
    if kind == "duck":
        _fill(c, [(-84, -112), (-34, -124), (-40, -100), (-92, -90)], hexc("#4668a8"))
    if kind == "pigeon":
        for dx in (0, 34):
            _stroke(c, [(-92 - dx, -140), (-78 - dx, -70)], 13, hexc("#55606e"), 0.9)
    c.restore()
    if not front:                                            # the turned neck and head lie over the near side of the back
        near = _ccw(_tube(mid, wid))
        low = max((_tube(mid, wid)[:len(mid)], _tube(mid, wid)[len(mid):][::-1]), key=lambda q: q[len(q) // 2][1])
        bill()
        _stroke(c, low[7:], 8, INK)
        _stroke(c, sk, 7, INK, close=True)
        c.save()
        _path(c, near)
        _path(c, sk)
        c.clip()
        c.set_source_rgba(*mix(col["back"], col["breast"], 0.35 if kind == "duck" else 0.0)[:3], 1)
        c.paint()
        x1, y1 = mid[0]
        c.set_source(_rad(x1 + 30, y1 + 30, 10, 74, [(0, col["breast"], 1), (0.5, col["breast"], 0.9), (1, col["breast"], 0)]))
        c.paint()
        c.restore()
        c.save()
        _path(c, _ccw(_tube(mid[n:], wid[n:])))
        _path(c, sk)
        c.clip()
        c.set_source_rgba(*col["head"][:3], 1)
        c.paint()
        if kind == "robin":
            fx, fy = h(26, 16, 0)
            c.set_source(_rad(fx, fy, 14, 46, [(0, col["breast"], 1), (0.75, col["breast"], 1), (1, col["breast"], 0)]))
            c.paint()
        if kind == "pigeon":
            c.set_source(_rad(*mid[9], 4, 46, [(0, hexc("#5f9a86"), 0.9), (0.6, hexc("#8a6aa0"), 0.6), (1, hexc("#8a6aa0"), 0)]))
            c.paint()
        c.restore()
        if kind == "duck":
            _stroke(c, [tube[9], tube[2 * len(mid) - 10]], 8, hexc("#f4f0e6"))
    if facing and front:
        bill()
    for sg in (1, -1):
        papaya._draw_eye(c, h, sg, 1.0 if blink else 0.0, (0, 0), 0.92)
    c.restore()


def ring(c, x, y, r, a, t, col="#f2b84b"):
    """A soft golden ring that marks a spot."""
    if a <= 0:
        return
    for k, w, al in ((1.0 + 0.05 * math.sin(t * 5), 7, 0.95), (1.28 + 0.08 * math.sin(t * 5), 3, 0.5)):
        c.arc(x, y, r * k * (1.5 - 0.5 * ease(a)), 0, TAU)
        c.set_source_rgba(*hexc(col)[:3], al * a)
        c.set_line_width(w)
        c.stroke()


# ================================================================ oil
def drop(c, x, y, r, dark=1.0, a=1.0, ang=0.0):
    col = papaya.oil_colour(dark)
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(r, r)
    c.move_to(0, -1.55)
    c.curve_to(0.35, -0.8, 1.0, -0.35, 1.0, 0.25)
    c.curve_to(1.0, 0.85, 0.55, 1.1, 0, 1.1)
    c.curve_to(-0.55, 1.1, -1.0, 0.85, -1.0, 0.25)
    c.curve_to(-1.0, -0.35, -0.35, -0.8, 0, -1.55)
    c.close_path()
    c.set_source(_rad(-0.3, -0.1, 0.1, 1.6, [(0, mix(col, (1, 1, 1, 1), 0.35), a), (0.5, col, a), (1, mix(col, INK, 0.35), a)]))
    c.fill_preserve()
    c.set_source_rgba(*INK[:3], 0.9 * a)
    c.set_line_width(0.16)
    c.stroke()
    ellipse(c, -0.36, 0.0, 0.17, 0.28, 0.3)
    c.set_source_rgba(1, 1, 1, 0.7 * a)
    c.fill()
    c.restore()


def _flask(c, g=0.0):
    """The pouch: two round halves and a short neck on top."""
    c.move_to(-26 - g, -168)
    c.curve_to(-30 - g, -120, -60 - g, -104, -108 - g, -70)
    c.curve_to(-164 - g, -24, -160 - g, 86 + g, -92 - g * 0.6, 118 + g)
    c.curve_to(-50, 136 + g, -18, 122 + g, 0, 104 + g)
    c.curve_to(18, 122 + g, 50, 136 + g, 92 + g * 0.6, 118 + g)
    c.curve_to(160 + g, 86 + g, 164 + g, -24, 108 + g, -70)
    c.curve_to(60 + g, -104, 30 + g, -120, 26 + g, -168)
    c.close_path()


def pouch(c, x, y, s, dark=1.0, inside=None, t=0.0, a=1.0):
    """The pouch cut open; inside(c) draws in pouch units, clipped to the oil."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    if a < 1:
        c.push_group()
    col = papaya.oil_colour(dark)
    for i in range(11):                                      # the tuft of tiny feathers round the opening, stained by the oil
        an = -math.pi / 2 + (i - 5) * 0.17
        bx = (i - 5) * 8
        _stroke(c, [(bx, -160), (bx + 46 * math.cos(an), -160 + 46 * math.sin(an))], 11, INK)
        _stroke(c, [(bx, -160), (bx + 46 * math.cos(an), -160 + 46 * math.sin(an))], 7, mix(hexc("#fbf4e6"), col, 0.25 + 0.45 * dark))
    _flask(c, 28)
    c.set_source_rgba(*hexc("#6b2f33"), )
    c.set_line_width(8)
    c.stroke_preserve()
    c.set_source(_rad(-30, -50, 20, 250, [(0, hexc("#f6bdb2"), 1), (0.7, hexc("#e8938d"), 1), (1, hexc("#c9696b"), 1)]))
    c.fill()
    r = rng(3)
    for i in range(44):                                      # folds of the lining
        an = TAU * i / 44
        x0, y0 = 138 * math.cos(an), 18 + 106 * math.sin(an)
        _stroke(c, [(x0, y0), (x0 * 1.13, y0 + 12 * math.sin(an))], 5, hexc("#f9d0c6"), 0.55)
    _flask(c)
    c.set_source_rgba(*hexc("#8f4044"))
    c.set_line_width(5)
    c.stroke_preserve()
    c.save()
    c.clip()
    c.set_source(_rad(-40, -20, 10, 220, [(0, mix(col, (1, 0.9, 0.7, 1), 0.28), 1), (0.5, col, 1), (1, mix(col, INK, 0.35), 1)]))
    c.paint()
    for i in range(16):
        u = (r.random() + t * r.uniform(0.02, 0.06)) % 1
        px, py, q = r.uniform(-130, 130), lerp(120, -80, u), r.uniform(4, 11)
        c.arc(px + 6 * math.sin(t + i), py, q, 0, TAU)
        c.set_source_rgba(*mix(col, (1, 0.92, 0.75, 1), 0.35)[:3], 0.5 * math.sin(math.pi * u))
        c.fill()
    if inside:
        inside(c)
    c.restore()
    if a < 1:
        c.pop_group_to_source()
        c.paint_with_alpha(a)
    c.restore()


def smell(c, t, x, y, h=260, a=1.0, n=3, lean=0.0, w=15, gap=46, col="#a3b04a", strong=1.0, wave=1.0):
    """Wavy ribbons of smell that rise, widen and fade."""
    if a <= 0:
        return
    for i in range(n):
        ph = i * (2.1 if wave == 1.0 else 0.55)               # strong wisps wave side by side: the sign everyone knows for a bad smell
        x0 = x + (i - (n - 1) / 2) * gap
        hh = h * (1 - 0.16 * abs(i - (n - 1) / 2))
        pts = []
        for j in range(25):
            u = j / 24
            pts.append((x0 + lean * u * u + (7 + 20 * u) * wave * math.sin(u * (7.5 + 2.5 * (wave - 1)) - t * 3.2 + ph), y - hh * u))
        for k, al in ((1.9, 0.18), (1.0, 0.55)) if wave == 1.0 else ((2.6, 0.12), (1.8, 0.16), (1.0, 0.36)):
            p = _tube(pts, [0.5 * w * k * (0.35 + 0.85 * j / 24) * math.sin(math.pi * min(1, 0.06 + j / 24)) ** 0.5 for j in range(25)])
            _path(c, p)
            g = cairo.LinearGradient(0, y, 0, y - hh)
            for o, q in ((0, 0.0), (0.12, 1.0), (0.55, 0.85), (1, 0.0)):
                g.add_color_stop_rgba(o, *hexc(col)[:3], min(1.0, a * al * q * strong))
            c.set_source(g)
            c.fill()


def grub(c, x, y, s=1.0, ang=0.0, t=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    n = 9
    pts = [((i - 4) * 11, 10 * ((i - 4) / 4) ** 2 + 2.0 * math.sin(t * 8 + i)) for i in range(n)]
    for px, py in pts:
        c.arc(px, py, 12.5, 0, TAU)
        c.set_source_rgba(*INK[:3], 1)
        c.fill()
    for i, (px, py) in enumerate(pts):
        c.arc(px, py, 9.8, 0, TAU)
        c.set_source(_rad(px - 3, py - 4, 1, 12, [(0, hexc("#e6efad"), 1), (1, hexc("#9db55a"), 1)]))
        c.fill()
    px, py = pts[-1]
    c.arc(px + 2, py, 8.6, 0, TAU)
    c.set_source_rgba(*hexc("#b4703a"))
    c.fill()
    c.restore()


# ================================================================ eggs and chicks
def embryo(c, t, k=1.0, glow=1.0):
    """In egg units (half axes 28 x 19.5): a big-headed chick curled on its side, in a warm light."""
    c.save()
    papaya.egg_path(c, 25, 16.6)
    c.clip()
    c.set_source(_rad(0, 0, 2, 28, [(0, hexc("#ffe6b4"), 0.97 * glow), (0.75, hexc("#f5c27c"), 0.95 * glow), (1, hexc("#c98c48"), 0.75 * glow)]))
    c.paint()
    r = rng(12)
    for i in range(9):                                       # fine blood vessels
        a = TAU * i / 9 + 0.3
        pts = _spline([(6 * math.cos(a), 5 * math.sin(a)), (13 * math.cos(a + 0.18), 9 * math.sin(a + 0.18)), (21 * math.cos(a), 14 * math.sin(a)), (26 * math.cos(a + 0.2), 17 * math.sin(a + 0.2))], 5)
        _stroke(c, pts, 0.55, hexc("#d4624f"), 0.55 * glow)
    b = 1 + 0.02 * math.sin(t * 5)
    c.scale(k * b, k * b)
    c.rotate(0.06 * math.sin(t * 1.3))
    skin, line = hexc("#eba893"), hexc("#8d4638")
    body = _ccw(_spline([(-15, -2), (-12, -9), (-3, -11), (6, -9), (10, -3), (7, 5), (0, 9), (-8, 9), (-14, 5)], 6, closed=True))
    head = [(8 + 7.2 * math.cos(TAU * i / 30), 3.0 + 6.8 * math.sin(TAU * i / 30)) for i in range(30)]
    bill_ = _ccw(_spline([(4.5, 5.6), (0.0, 7.8), (-4.4, 11.0), (0.2, 11.0), (5.5, 9.6)], 5, closed=True))
    for p in (body, head, bill_):
        _stroke(c, p, 1.3, line, close=True)
    _fill(c, body, skin)
    _fill(c, bill_, hexc("#b79a8c"))
    _fill(c, head, mix(skin, (1, 1, 1, 1), 0.12))
    for i in range(16):                                      # wet down
        px, py = r.uniform(-12, 6), r.uniform(-8, 5)
        _stroke(c, [(px, py), (px - 2.4, py + 1.6)], 0.5, (1, 0.97, 0.9), 0.8)
    wing = _ccw(_spline([(-6, -5), (2, -5), (3, 0), (-4, 4), (-10, 2)], 5, closed=True))
    _stroke(c, wing, 0.9, line, close=True)
    _fill(c, wing, mix(skin, line, 0.12))
    _stroke(c, _spline([(5.6, 3.4), (8, 5.0), (10.4, 3.4)], 5), 0.9, line)      # an eye, shut
    c.restore()


def hatch(c, x, y, s, k=0.0, t=0.0, seed=1, ang=0.0, paint=1.0):
    """k 0 = whole egg, 0.4 = cracked, then the top lifts off and a tiny chick looks out."""
    if k < 0.45:
        papaya.draw_egg(c, x, y, s, ang + (0.05 * math.sin(t * 22) if k > 0.02 else 0), paint, seed, crack=clamp(k / 0.4))
        return
    e = ease((k - 0.45) / 0.55)
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    col, inner = papaya.egg_colour(paint), hexc("#f6efe0")
    zig = [(-26, -1), (-19, -6), (-12, 0), (-5, -5), (3, 1), (10, -5), (18, 0), (26, -3)]
    rim = [(-26 + 52 * i / 12, -2 - 4.5 * math.sin(math.pi * i / 12)) for i in range(13)]
    _fill(c, rim + [(26, 2), (-26, 2)], mix(inner, INK, 0.25))
    up = 13 * e                                              # the chick: pink, blind, a few tufts of white down
    hx, hy = 1 + 1.2 * math.sin(t * 2 + seed), 2 - up
    skin, line = hexc("#eaa795"), hexc("#7d4034")
    c.save()
    c.rectangle(-60, -60, 120, 70)
    c.clip()
    c.arc(hx - 2, hy + 12, 11, 0, TAU)
    c.set_source_rgba(*line)
    c.fill()
    c.arc(hx - 2, hy + 12, 10, 0, TAU)
    c.set_source_rgba(*skin)
    c.fill()
    g = 0.5 + 0.5 * math.sin(t * 5 + seed * 2)
    for a in (-0.16 - 0.16 * g, 0.16 + 0.16 * g):
        b = [(hx + 6, hy - 1), (hx + 6 + 11 * math.cos(a), hy + 1 + 11 * math.sin(a)), (hx + 6, hy + 4)]
        _stroke(c, b, 1.6, line, close=True)
        _fill(c, b, hexc("#f3dfa8"))
    c.arc(hx, hy, 9.4, 0, TAU)
    c.set_source_rgba(*line)
    c.fill()
    c.arc(hx, hy, 8.5, 0, TAU)
    c.set_source(_rad(hx - 2, hy - 3, 1, 12, [(0, mix(skin, (1, 1, 1, 1), 0.3), 1), (1, skin, 1)]))
    c.fill()
    _stroke(c, _spline([(hx + 0.6, hy - 0.6), (hx + 3, hy + 0.8), (hx + 5.2, hy - 0.8)], 4), 1.1, line)
    for i in range(7):
        a = -2.6 + i * 0.36
        _stroke(c, [(hx + 8 * math.cos(a), hy + 8 * math.sin(a)), (hx + 13 * math.cos(a - 0.2), hy + 13 * math.sin(a - 0.2))], 1.3, hexc("#fffdf6"), 0.95)
    c.restore()
    c.restore()
    c.save()                                                 # the lower half, in front
    c.translate(x, y)
    c.scale(s, s)
    c.move_to(*zig[0])
    for p in zig[1:]:
        c.line_to(*p)
    for i in range(1, 24):
        a = math.pi * i / 24
        c.line_to(27.5 * math.cos(a), -2 + 21.5 * math.sin(a))
    c.close_path()
    c.set_source(_rad(-8, 4, 2, 36, [(0, mix(col, (1, 1, 1, 1), 0.25), 1), (0.5, col, 1), (1, mix(col, INK, 0.4), 1)]))
    c.fill_preserve()
    c.set_source_rgba(*INK[:3], 0.95)
    c.set_line_width(1.7)
    c.stroke()
    c.restore()


# ================================================================ the cards
def scissor(c, x, y, s=1.0, open_=0.5, ang=0.0, a=1.0):
    """The powder at work: a grey blob with a mouth that snaps germ-killers in two."""
    if a <= 0:
        return
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    m = 0.12 + 0.50 * open_
    c.move_to(4, 0)
    c.arc(0, 0, 30, m, TAU - m)
    c.close_path()
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgba(*INK[:3], a)
    c.set_line_width(7)
    c.stroke_preserve()
    c.set_source(_rad(-8, -10, 2, 40, [(0, hexc("#f0ece4"), a), (1, hexc("#b7b0a4"), a)]))
    c.fill()
    c.restore()


def notebook(c, x, y, s=1.0, t=0.0, k=1.0):
    """An open notebook: a blue egg and a brown egg in pencil and colour, and a few lines of notes."""
    c.save()
    c.translate(x, y)
    c.rotate(-0.05)
    c.scale(s, s)
    from engine.core import rounded_rect
    for grow, col, al in ((14, INK, 0.10), (6, INK, 0.12)):
        rounded_rect(c, -190 - grow, -130 - grow + 8, 380 + 2 * grow, 260 + 2 * grow, 24)
        c.set_source_rgba(*col[:3], al)
        c.fill()
    rounded_rect(c, -196, -136, 392, 272, 20)
    c.set_source_rgba(*hexc("#4f6a78"))
    c.fill()
    for sx in (-1, 1):
        rounded_rect(c, -184 if sx < 0 else 4, -124, 180, 248, 10)
        c.set_source_rgba(*hexc("#fbf6e8"))
        c.fill()
    for i in range(5):
        c.move_to(0, -104 + i * 50)
        c.arc(0, -104 + i * 50, 9, 0, TAU)
        c.set_source_rgba(*hexc("#8a949a"))
        c.set_line_width(4)
        c.stroke()
    papaya.draw_egg(c, -94, -52, 2.1, -0.1, 0.0, 3)
    papaya.draw_egg(c, 94, -52, 2.1, 0.1, 1.0, 4)
    for side in (-1, 1):                                     # handwriting
        for i in range(4):
            u = clamp(k * 4.6 - i - (0.5 if side > 0 else 0))
            if u <= 0:
                continue
            x0, y0, w = (-164 if side < 0 else 24), 22 + i * 26, (136, 120, 140, 84)[i]
            pts = [(x0 + w * u * j / 40, y0 + 4.5 * math.sin(j * 1.25 + i * 2) * (0.5 + 0.5 * math.sin(j * 0.41 + i))) for j in range(41)]
            _stroke(c, pts, 3, hexc("#51606b"), 0.85)
    c.restore()


def tube(c, x, y, s=1.0, fill=0.5, dark=1.0):
    """The small clear tube that led the oil away."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    from engine.core import rounded_rect
    rounded_rect(c, -20, -46, 40, 92, 18)
    c.set_source_rgba(0.93, 0.97, 0.98, 0.85)
    c.fill()
    c.save()
    rounded_rect(c, -15, -40, 30, 81, 14)
    c.clip()
    c.rectangle(-20, 41 - 81 * fill, 40, 90)
    c.set_source_rgba(*papaya.oil_colour(dark)[:3], 1)
    c.fill()
    c.restore()
    rounded_rect(c, -20, -46, 40, 92, 18)
    c.set_source_rgba(*hexc("#5f7480"))
    c.set_line_width(5)
    c.stroke()
    _stroke(c, [(-9, -24), (-9, 22)], 4, (1, 1, 1), 0.8)
    c.restore()


def killers(c, t, x, y, t0, n=12, reach=240, r=9, seed=1, span=1.3, a=1.0, spread=TAU, aim=0.0):
    """Beads of germ-killer leaving (x, y) from time t0."""
    q = rng(seed)
    for i in range(n):
        st_ = t0 + span * 0.55 * i / n
        u = (t - st_) / span
        an, d1 = aim + spread * (q.random() - 0.5), q.uniform(0.55, 1.0)
        if u <= 0:
            continue
        e = 1 - math.exp(-2.6 * u)
        d = reach * d1 * e
        cheddar.draw_killer(c, x + d * math.cos(an) + 5 * math.sin(t * 2 + i), y + d * math.sin(an) + 5 * math.sin(t * 1.7 + 2 * i), r * min(1, u * 5), a)
