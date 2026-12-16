"""MAPLE — the reindeer (Eurasian tundra reindeer, Rangifer tarandus tarandus, female). Soft brown coat, a thick cream
mane down the front of the neck, pale rings round the eyes and above the wide hooves, a furry nose, a short white-edged
tail and slim curved antlers (females have them too). Patient, sturdy, a bit of a sneezer.

draw(c, st, x, y, s, ...) — standing, side view facing right, (x, y) = ground under her middle.
pose: winter (0 dark short summer coat .. 1 pale thick winter coat), antler (0 none .. 1 full grown), velvet (0..1: furry,
      growing antlers), graze (0 head up .. 1 nose at the ground), nod (-1 head thrown back .. 1 head flung forward and
      down: the two halves of a sneeze), mouth (0..1), flare (0..1 nostril), ear (-1..1), tail, step (walk phase or
      None), stamp (0..1: near front leg lifted), blink, happy, look, breathe, cut / cut_alpha (see draw_head)
draw_head(c, st, x, y, s, ang, ...) — the head alone; (x, y) = middle of the skull.
      cut = callable(c) drawn in head coords inside a cutaway of the nose and throat; AIRWAY is the way in from the
      nostril, POUCH the pocket at the back of the throat where the young flies sit.
head_world(x, y, s, graze, nod, p) — world point of a head-local point p (NOSTRIL, POUCH, ...).
"""
import math

import cairo

from engine.core import TAU, Palette, ease, ellipse, hexc, lerp, mix, rng, rot_pt, smooth_path

NAME = "Maple"
SPECIES = "reindeer"


def _pal(a, b, k):
    return Palette(mix(a.base, b.base, k), mix(a.light, b.light, k), mix(a.dark, b.dark, k), mix(a.line, b.line, k))


SUMMER = Palette("#7a563c", "#a67c5c", "#503522", "#2e1c10")
WINTER = Palette("#a58c74", "#cdb8a2", "#75604c", "#3c2c20")
MANE_S = Palette("#b99c80", "#d8c2aa", "#8c7058", "#4a3626")
MANE_W = Palette("#efe6d6", "#fffaf0", "#cdbfa8", "#6a5844")
LEG = Palette("#6a4a36", "#8f6c52", "#462e20", "#2a1a10")
LEG_FAR = Palette("#553a2a", "#75563f", "#382418", "#221409")
FACE_S = Palette("#86624a", "#ab866a", "#5c4030", "#33211a")
FACE_W = Palette("#9c8068", "#c2a890", "#6e5846", "#3a2a20")
MUZZLE = Palette("#d9c7b0", "#f3e6d4", "#b09a82", "#5a4636")
HOOF = Palette("#3c3230", "#6a5c56", "#241c1a")
ANTLER = Palette("#c9ab82", "#ead5b2", "#9a7c56", "#4c3822")
VELVET = Palette("#8a6c54", "#b3957a", "#62483a", "#33231a")
FLESH = hexc("#f0b9ac")
IRIS = hexc("#3a2416")

HEAD_LEN = 150
NOSTRIL = (139, -6)
# the way in, head coords: nostril -> along the nasal passage -> down behind the palate -> the pouch at the throat
AIRWAY = [(139, -6), (112, -10), (80, -8), (46, 4), (16, 18), (-8, 30), (-20, 38)]
POUCH = (-20, 38)


def head_pose(graze=0.0, nod=0.0):
    """Skull centre (local) and the muzzle direction."""
    k = ease(graze)
    hx, hy, ha = lerp(262, 286, k), lerp(-438, -150, k), lerp(0.42, 1.05, k)
    if nod < 0:
        return hx + 34 * nod, hy + 26 * nod, ha + 0.62 * nod
    return hx + 34 * nod, hy + 58 * nod, ha + 0.46 * nod


def head_world(x, y, s, graze=0.0, nod=0.0, p=(0.0, 0.0)):
    hx, hy, ha = head_pose(graze, nod)
    px, py = rot_pt(p[0], p[1], ha)
    return x + (hx + px) * s, y + (hy + py) * s


# ---------------------------------------------------------------- body outline
def _trunk(cc, breathe=0.0):
    b = 3 * breathe
    smooth_path(cc, [(-206, -352), (-90, -366), (40, -362), (124, -378), (196, -344), (214, -250), (160, -184 + b),
                     (20, -164 + b), (-110, -170 + b), (-190, -206), (-236, -270), (-234, -326)], closed=True)


def _neck_sides(hx, hy, ha, graze_k=0.0):
    """The two edges of the neck (top, front), from the shoulders to the back of the skull."""
    ex, ey = rot_pt(-22, 4, ha)
    end = (hx + ex, hy + ey)
    ctl = ((118 + end[0]) / 2 + lerp(6, 34, graze_k), (-296 + end[1]) / 2 + lerp(16, -46, graze_k))
    top, front, n = [], [], 16
    for i in range(n + 1):
        u = i / n
        px = (1 - u) ** 2 * 118 + 2 * u * (1 - u) * ctl[0] + u * u * end[0]
        py = (1 - u) ** 2 * -296 + 2 * u * (1 - u) * ctl[1] + u * u * end[1]
        dx = 2 * (1 - u) * (ctl[0] - 118) + 2 * u * (end[0] - ctl[0])
        dy = 2 * (1 - u) * (ctl[1] + 296) + 2 * u * (end[1] - ctl[1])
        d = math.hypot(dx, dy) or 1
        w = lerp(86, 47, u ** 0.8)
        top.append((px + dy / d * w, py - dx / d * w))
        front.append((px - dy / d * w, py + dx / d * w))
    return top, front


def _neck(cc, sides):
    top, front = sides
    cc.move_to(*top[0])
    for q in top[1:] + front[::-1]:
        cc.line_to(*q)
    cc.close_path()


def _leg_pts(hip, foot, bend, w):
    """A leg as a closed outline: hip (x, y), foot x, knee bend, widths."""
    hx, hy = hip
    fx, fy = foot
    kx, ky = lerp(hx, fx, 0.52) + bend, lerp(hy, fy, 0.50)
    ax, ay = lerp(hx, fx, 0.86) + bend * 0.15, lerp(hy, fy, 0.84)
    return [(hx - w[0], hy), (hx + w[0], hy), (kx + w[1], ky), (ax + w[2], ay), (fx + w[2] + 3, fy - 16),
            (fx - w[2] - 3, fy - 16), (ax - w[2], ay), (kx - w[1], ky)]


def _leg_path(hip, foot, bend, w):
    pts = _leg_pts(hip, foot, bend, w)
    return lambda cc: smooth_path(cc, pts, closed=True)


def _leg_finish(c, st, path, foot, seed, dark=None, y0=-230):
    """The dark lower leg, the pale ring above the hoof and the hoof itself."""
    fx, fy = foot
    c.save()
    path(c)
    c.clip()
    if dark:
        g = cairo.LinearGradient(0, y0, 0, y0 + 110)
        g.add_color_stop_rgba(0, *dark.base[:3], 0)
        g.add_color_stop_rgba(1, *dark.base[:3], 0.92)
        c.set_source(g)
        c.paint()
    c.rectangle(fx - 40, fy - 44, 80, 24)
    c.set_source_rgba(*MUZZLE.base[:3], 0.9)
    c.fill()
    c.restore()

    def hoof(cc, dx=0.0):                                   # wide, round, split: a snowshoe
        cc.move_to(fx - 17 + dx, fy - 24)
        cc.line_to(fx + 14 + dx, fy - 24)
        cc.curve_to(fx + 24 + dx, fy - 18, fx + 33 + dx, fy - 6, fx + 32 + dx, fy)
        cc.line_to(fx - 24 + dx, fy)
        cc.curve_to(fx - 26 + dx, fy - 10, fx - 22 + dx, fy - 18, fx - 17 + dx, fy - 24)
        cc.close_path()
    st.ellipse(c, fx - 21, fy - 25, 6, 9, 0.5, HOOF, seed=seed + 2)     # dew claw
    st.part(c, hoof, HOOF, fx, fy - 10, 26, seed=seed + 1)
    st.line(c, [(fx + 10, fy - 20), (fx + 15, fy - 2)], 2.2, HOOF.line, 0.8)


# ---------------------------------------------------------------- antlers
def _tine(c, st, pts, w0, w1, pal, seed):
    """A smooth tapering branch."""
    c.save()
    smooth_path(c, pts)
    flat = [p for kind, p in c.copy_path_flat() if p]
    c.new_path()
    c.restore()
    n = len(flat)
    left, right = [], []
    for i, (px, py) in enumerate(flat):
        a, b = flat[max(0, i - 1)], flat[min(n - 1, i + 1)]
        d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        nx, ny = -(b[1] - a[1]) / d, (b[0] - a[0]) / d
        w = lerp(w0, w1, i / (n - 1)) / 2
        left.append((px + nx * w, py + ny * w))
        right.append((px - nx * w, py - ny * w))

    def path(cc):
        cc.move_to(*left[0])
        for q in left[1:]:
            cc.line_to(*q)
        (ax, ay), (bx, by), (ex, ey) = left[-1], right[-1], flat[-1]         # a round tip
        dx, dy = ex - flat[-2][0], ey - flat[-2][1]
        d = math.hypot(dx, dy) or 1
        k = 0.7 * w1 / d
        cc.curve_to(ax + dx * k, ay + dy * k, bx + dx * k, by + dy * k, bx, by)
        for q in reversed(right):
            cc.line_to(*q)
        cc.close_path()
    return path


BEAM = [(0, 0), (-34, -62), (-84, -138), (-104, -222), (-74, -300), (-8, -344)]


def _antler(c, st, k, pal, seed, flip=1.0):
    """One antler in upright coords, base at (0, 0). k = how far it has grown."""
    if k <= 0.02:
        return

    def part_of(pts, u):
        """First share u of a polyline."""
        u = max(0.0, min(1.0, u)) * (len(pts) - 1)
        i = min(int(u), len(pts) - 2)
        f = u - i
        return pts[:i + 1] + [(lerp(pts[i][0], pts[i + 1][0], f), lerp(pts[i][1], pts[i + 1][1], f))]
    tip = 10 if k < 0.97 else 3
    paths = [_tine(c, st, part_of(BEAM, max(0.12, k)), 20, tip + 1, pal, seed)]
    for start, pts, w in ((0.14, [(-8, -18), (28, -44), (62, -50), (92, -40)], 14),        # brow tine, over the face
                          (0.36, [(-52, -90), (-14, -124), (26, -136), (58, -126)], 13),   # second tine, forked
                          (0.50, [(-18, -120), (8, -152), (26, -178)], 10),
                          (0.80, [(-92, -258), (-122, -292), (-134, -330)], 10),           # tines off the top
                          (0.90, [(-62, -310), (-62, -344), (-50, -376)], 10)):
        g = (k - start) / max(0.05, 1 - start)
        if g > 0.04:
            paths.append(_tine(c, st, part_of(pts, g), w, tip, pal, seed))
    for p in paths:
        p(c)
        c.set_source_rgba(*pal.base)
        c.fill()
    st.silhouette(c, paths, pal, -40, -170, 30, seed=seed)


# ---------------------------------------------------------------- head
def _skull(cc):
    ellipse(cc, -4, 0, 58, 52, 0.1)


def _snout(cc):
    smooth_path(cc, [(-16, -48), (42, -42), (92, -33), (128, -32), (152, -16), (155, 12), (138, 32), (96, 38),
                     (44, 50), (0, 52), (-30, 22)], closed=True)


def _jaw(cc):
    smooth_path(cc, [(-6, -8), (50, -6), (98, -8), (116, 2), (100, 14), (44, 20), (2, 14)], closed=True)


def _ear(cc):
    cc.move_to(0, -11)
    cc.curve_to(24, -30, 62, -24, 80, 2)
    cc.curve_to(58, 22, 24, 22, 0, 12)
    cc.close_path()


def draw_cut(c, st, inner=None, t=0.0):
    """The cutaway, clipped to the head: pink tissue, the nasal passage with its folds, the palate, tongue, and the
    pouch at the back of the throat."""
    c.set_source_rgba(*FLESH)
    c.paint()
    r = rng(44)
    for _ in range(60):
        ellipse(c, r.uniform(-70, 150), r.uniform(-55, 60), r.uniform(5, 12), r.uniform(4, 8), r.uniform(0, 3))
        c.set_source_rgba(0.82, 0.45, 0.42, 0.10)
        c.fill()
    # brain case behind the eye
    ellipse(c, -32, -24, 22, 16, 0.2)
    c.set_source_rgba(*hexc("#e8cfc6"))
    c.fill_preserve()
    c.set_source_rgba(*hexc("#a8685c"))
    c.set_line_width(2)
    c.stroke()
    # nasal passage, one open space from the nostril to the pouch
    def cavity(cc):
        smooth_path(cc, [(152, -12), (126, -24), (84, -24), (44, -14), (12, 4), (-16, 16), (-36, 34), (-32, 50), (-12, 50),
                         (6, 38), (24, 26), (44, 18), (90, 12), (130, 8), (152, 2)], closed=True)
    cavity(c)
    c.set_source_rgba(*hexc("#8f3f44"))
    c.fill_preserve()
    c.set_source_rgba(*hexc("#6a2a30"))
    c.set_line_width(2.4)
    c.stroke()
    for yy, x0, x1 in ((-15, 62, 118), (-6, 50, 122), (3, 56, 116)):      # the scrolled folds that warm the air
        for w, col, up in ((6.4, "#c9747a", 0), (2.0, "#eeb0ac", 1.5)):
            smooth_path(c, [(x0, yy + 5 - up), ((x0 + x1) / 2, yy + 0.5 - up), (x1, yy - up)])
            c.set_source_rgba(*hexc(col))
            c.set_line_width(w)
            c.stroke()
    # palate and tongue below
    st.line(c, [(134, 15), (90, 17), (40, 21), (22, 30)], 5, hexc("#f6e2cf"))
    smooth_path(c, [(120, 26), (70, 24), (30, 32), (8, 50), (40, 56), (100, 38)], closed=True)
    c.set_source_rgba(*hexc("#e58890"))
    c.fill()
    if inner:
        inner(c)


def draw_head(c, st, x, y, s=1.0, ang=0.42, winter=1.0, antler=1.0, velvet=0.0, mouth=0.0, flare=0.0, ear=0.0,
              blink=False, happy=0.4, look=(0.0, 0.0), alpha=1.0, cut=None, cut_alpha=0.0, chew=0.0):
    coat = _pal(FACE_S, FACE_W, winter)
    apal = _pal(ANTLER, VELVET, velvet)
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    # far antler and far ear
    c.save()
    c.translate(14, -40)
    c.rotate(-0.42)
    c.scale(0.64, 0.64)
    _antler(c, st, antler, _pal(apal, Palette(apal.dark, apal.base, apal.line, apal.line), 0.5), 1710)
    c.restore()
    c.save()
    c.translate(-40, -28)
    c.rotate(3.5 + 0.25 * ear)
    c.scale(0.85, 0.85)
    st.part(c, _ear, coat, 36, 0, 44, seed=1711)
    c.restore()
    # lower jaw
    jaw = 0.40 * mouth + 0.10 * max(0.0, math.sin(chew)) ** 2
    c.save()
    c.translate(22, 34)
    c.rotate(jaw)
    if jaw > 0.03:
        c.move_to(0, -4)
        c.line_to(100, -14)
        c.line_to(104, 6)
        c.close_path()
        c.set_source_rgba(*hexc("#8a3a44"))
        c.fill()
        smooth_path(c, [(20, 0), (60, -8), (94, -6), (98, 4), (40, 8)], closed=True)
        c.set_source_rgba(*hexc("#e58890"))
        c.fill()
    st.part(c, _jaw, MUZZLE, 54, 4, 60, seed=1712)
    c.restore()
    for p in (_skull, _snout):
        p(c)
        c.set_source_rgba(*coat.base)
        c.fill()
    st.silhouette(c, [_skull, _snout], coat, 50, 0, 112, seed=1713)
    # markings: pale muzzle tip, a pale ring round the eye, pale cheek
    c.save()
    for p in (_skull, _snout):
        p(c)
    c.clip()
    g = cairo.LinearGradient(84, 0, 128, 0)
    g.add_color_stop_rgba(0, *MUZZLE.base[:3], 0)
    g.add_color_stop_rgba(1, *MUZZLE.light[:3], 0.95)
    c.set_source(g)
    c.paint()
    ellipse(c, 18, -18, 25, 22, 0)
    c.set_source_rgba(*MUZZLE.light[:3], 0.55 if winter > 0.5 else 0.42)
    c.fill()
    ellipse(c, 0, 48, 60, 18, 0.0)
    c.set_source_rgba(*MUZZLE.light[:3], 0.5)
    c.fill()
    r = rng(9)                                              # short fur strokes
    for _ in range(70):
        px, py = r.uniform(-56, 150), r.uniform(-44, 48)
        st.line(c, [(px, py), (px - 8, py + r.uniform(-1, 3))], 1.3, coat.line, 0.16)
    c.restore()
    if cut and cut_alpha > 0:
        c.save()
        for p in (_skull, _snout):
            p(c)
        c.clip()
        c.push_group()
        draw_cut(c, st, cut)
        c.pop_group_to_source()
        c.paint_with_alpha(cut_alpha)
        c.restore()
    # nose: fully furry, only the nostril is bare
    n = 1 + 0.45 * flare
    c.save()
    c.translate(*NOSTRIL)
    c.rotate(-0.5)
    c.scale(n, n)
    c.move_to(-9, 4)
    c.curve_to(-8, -8, 6, -10, 9, -2)
    c.curve_to(8, 3, 0, 1, -3, 6)
    c.close_path()
    c.set_source_rgba(*hexc("#3a2220"))
    c.fill()
    c.restore()
    mcol = hexc("#4a3024")
    if mouth < 0.15 and st.faces and cut_alpha < 0.5:
        c.move_to(142, 27)
        c.curve_to(126, 33 + 3 * happy, 104, 34 + 5 * happy, 86, 25 - 7 * happy)
        c.set_source_rgba(*mcol[:3], 0.9)
        c.set_line_width(3)
        c.stroke()
    # eye
    if st.faces:
        st.blush(c, 46, 16, 14, 0.30 if cut_alpha < 0.5 else 0.0)
    st.eye(c, 18, -18, 13.5, 0.1 if blink else 1.0, look, iris=IRIS if st.realistic else None)
    if st.faces and not blink:
        for k in range(3):
            a = -2.5 + k * 0.38
            st.line(c, [(18 + math.cos(a) * 15, -18 + math.sin(a) * 17), (18 + math.cos(a) * 22, -18 + math.sin(a) * 24)],
                    2.3, hexc("#2a1a10"), 0.9)
    # near antler, then the tuft and the near ear
    c.save()
    c.translate(-10, -38)
    c.rotate(-0.42)
    c.scale(0.70, 0.70)
    _antler(c, st, antler, apal, 1714)
    c.restore()
    ellipse(c, -11, -39, 12, 6, 0.35)                       # fur round the foot of the antler
    c.set_source_rgba(*coat.base)
    c.fill()
    for k in range(5):
        st.line(c, [(-20 + k * 4.4, -41 + k * 1.2), (-22 + k * 4.8, -48 + k * 1.6)], 3.0, coat.base)
    c.save()
    c.translate(-44, -20)
    c.rotate(2.86 + 0.42 * ear)
    _ear(c)
    c.set_source_rgba(*coat.base)
    c.fill()
    st.part(c, _ear, coat, 36, 0, 44, seed=1715)
    ellipse(c, 38, 0, 25, 9, 0.02)
    c.set_source_rgba(*MUZZLE.light[:3], 0.8)
    c.fill()
    c.restore()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def _mane(front, winter, sway):
    """The long fringe along the front of the neck, from the chest (u = 0) to the throat."""
    out = []
    ln = lerp(20, 44, winter)
    for i, (x, y) in enumerate(front[3:]):
        u = 1 - i / (len(front) - 4)
        out.append((x, y, ln * (0.5 + 0.6 * math.sin(math.pi * min(1, u * 0.9 + 0.1))) + 4 * math.sin(i * 2.1 + sway)))
    return out[::-1]


# ---------------------------------------------------------------- whole animal
def draw(c, st, x, y, s, winter=1.0, antler=1.0, velvet=0.0, graze=0.0, nod=0.0, mouth=0.0, flare=0.0, ear=0.0,
         tail=0.0, step=None, stamp=0.0, blink=False, happy=0.4, look=(0.0, 0.0), breathe=0.0, alpha=1.0, cut=None,
         cut_alpha=0.0, chew=0.0, shadow=True, sway=0.0):
    coat, mane = _pal(SUMMER, WINTER, winter), _pal(MANE_S, MANE_W, winter)
    hx, hy, ha = head_pose(graze, nod)
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    if shadow:
        st.shadow(c, 0, 4, 290, 24, 0.22)

    def foot(x0, ph, amp=40):
        if step is None:
            return (x0, 0.0), 0.0
        a = step + ph
        return (x0 + amp * math.cos(a), -26 * max(0.0, math.sin(a))), 8 * math.cos(a)
    f1, b1 = foot(112, math.pi)
    f2, b2 = foot(-112, 0.5 * math.pi)
    for hip, f, b, w, sd in (((118, -230), f1, b1, (30, 17, 12), 1720), ((-118, -240), f2, -14 + b2, (40, 20, 12), 1724)):
        path = _leg_path(hip, f, b, w)
        path(c)
        c.set_source_rgba(*LEG_FAR.base)
        c.fill()
        st.part(c, path, LEG_FAR, hip[0], -110, 100, seed=sd)
        _leg_finish(c, st, path, f, sd)
    # tail: short, white below
    c.save()
    c.translate(-228, -318)
    c.rotate(0.35 + 0.25 * math.sin(tail))
    st.part(c, lambda cc: smooth_path(cc, [(8, -12), (-14, -6), (-26, 22), (-20, 46), (-4, 34), (12, 10)], closed=True),
            mane, -8, 16, 30, seed=1728)
    c.restore()
    f3, b3 = foot(160, 0.0)
    if stamp > 0:
        f3, b3 = (172 + 26 * stamp, -64 * stamp), 34 * stamp
    f4, b4 = foot(-170, 1.5 * math.pi)
    sides = _neck_sides(hx, hy, ha, ease(graze))
    near = [(_leg_path((158, -240), f3, b3, (42, 19, 13)), f3, 1732),
            (_leg_path((-168, -262), f4, -16 + b4, (56, 23, 13)), f4, 1736)]
    paths = [lambda cc: _trunk(cc, breathe), lambda cc: _neck(cc, sides), near[0][0], near[1][0]]
    for p in paths:
        p(c)
        c.set_source_rgba(*coat.base)
        c.fill()
    st.silhouette(c, paths, coat, -10, -280, 280, seed=1730)
    c.save()
    c.push_group()
    # the pale neck, blending into the body; a pale belly line and rump
    g = cairo.LinearGradient(64, -300, 176, -330)
    g.add_color_stop_rgba(0, *mane.base[:3], 0)
    g.add_color_stop_rgba(1, *mane.base[:3], 0.95)
    c.set_source(g)
    c.paint()
    for cx_, cy_, rx, ry, a in ((-244, -262, 46, 60, 0.75), (-20, -150, 200, 26, 0.6)):
        g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
        g.add_color_stop_rgba(0, *mane.light[:3], a)
        g.add_color_stop_rgba(1, *mane.light[:3], 0)
        c.save()
        c.translate(cx_, cy_)
        c.scale(rx, ry)
        c.set_source(g)
        c.paint()
        c.restore()
    r = rng(17)
    for _ in range(190):                                    # fur, lying back and down
        px, py = r.uniform(-236, 320), r.uniform(-470, -170)
        ln = r.uniform(9, 17) * lerp(0.7, 1.15, winter)
        st.line(c, [(px, py), (px - ln, py + ln * 0.55)], 1.7, coat.line if px < 110 else mane.line, 0.17)
    marks = c.pop_group()
    c.push_group()                                          # the union of trunk and neck, as one mask
    for p in paths[:2]:
        p(c)
        c.set_source_rgba(1, 1, 1, 1)
        c.fill()
    both = c.pop_group()
    c.set_source(marks)
    c.mask(both)
    c.restore()
    # mane fringe on the front of the neck
    fr = _mane(sides[1], winter, sway)

    def fringe(cc):
        cc.move_to(fr[0][0] - 12, fr[0][1] - 8)
        for i, (px, py, ln) in enumerate(fr):
            q = fr[min(i + 1, len(fr) - 1)]
            cc.line_to(px + 4, py)
            cc.curve_to(px + 10, py + ln * 0.5, px + 2, py + ln * 0.9, px - 4, py + ln)
            cc.curve_to(px - 2, py + ln * 0.6, (px + q[0]) / 2, (py + q[1]) / 2 + 6, q[0], q[1])
        cc.line_to(fr[-1][0] - 12, fr[-1][1] - 10)
        cc.close_path()
    fringe(c)
    c.set_source_rgba(*mane.base)
    c.fill()
    for px, py, ln in fr[:-1]:
        st.line(c, [(px + 6, py + 6), (px + 5, py + ln * 0.6), (px - 4, py + ln)], 2.2, mane.line, 0.55)
    for path, f, sd in near:
        _leg_finish(c, st, path, f, sd, LEG, -215)
    draw_head(c, st, hx, hy, 1.0, ha, winter, antler, velvet, mouth, flare, ear, blink, happy, look, cut=cut,
              cut_alpha=cut_alpha, chew=chew)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()
