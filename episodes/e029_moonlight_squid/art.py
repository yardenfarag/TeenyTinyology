"""Extras and props of episode 029 (nobody here has a name).

lizardfish(c, st, x, y, s, ...)  a Hawaiian lizardfish (genus Synodus) lying propped on its belly fins, facing right; (x, y) = tip of the snout.
                                 About 1150 long at s = 1. ang < 0 lifts the head; look = eye direction (no eyelids: it never blinks)
fish_point(x, y, s, p, ang)      world place of a point of it (FISH_EYE, ...)
shrimp(c, st, x, y, s, ...)      a small glassy shrimp, facing right (dir=-1 left), (x, y) = its middle, about 230 long. curl 0..1 = tail flip
thumb(c, st, x, y, s)            a person's thumb lying flat, pointing right, (x, y) = the tip; about 2 x as long as Dumpling at the same scale
egg(c, st, x, y, s, inside, open_)   one squid egg: a round see-through jelly coat with sand stuck to it
lamp, tank, trace, beam          the light test; crumb = food for the bacteria; embryo = a neighbour in its egg
"""
import math

import cairo

from engine.core import TAU, Palette, clamp, ease, ellipse, hexc, lerp, mix, rng, rot_pt, rounded_rect

INK = hexc("#2a1a10")


def _smooth(pts, closed=False, n=8):
    m, out = len(pts), []
    for i in range(m if closed else m - 1):
        p0 = pts[i - 1] if (i > 0 or closed) else pts[i]
        p1, p2 = pts[i], pts[(i + 1) % m]
        p3 = pts[(i + 2) % m] if (i + 2 < m or closed) else p2
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * p1[j] + (p2[j] - p0[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    if not closed:
        out.append(tuple(pts[-1]))
    return out


def _poly(pts):
    def path(cc):
        cc.move_to(*pts[0])
        for p in pts[1:]:
            cc.line_to(*p)
        cc.close_path()
    return path


def _line(c, pts, w, col, a=1.0):
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.set_source_rgba(*col[:3], a)
    c.set_line_width(w)
    c.stroke()


def _blot(c, x, y, rx, ry, col, a, rot=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(rx, ry)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
    g.add_color_stop_rgba(0, *col[:3], a)
    g.add_color_stop_rgba(0.62, *col[:3], a * 0.8)
    g.add_color_stop_rgba(1, *col[:3], 0)
    c.set_source(g)
    c.arc(0, 0, 1, 0, TAU)
    c.fill()
    c.restore()


# ================================================================ the lizardfish
FISH_EYE = (-128, -52)
FISH = Palette("#cbb391", "#f3e6cc", "#8f6f4e", "#3a2616")
TOP = [(0, -4), (-34, -24), (-84, -46), (-150, -66), (-240, -84), (-360, -94), (-520, -92), (-700, -74), (-880, -50), (-1010, -32), (-1060, -28)]
LOW = [(-1060, 12), (-1000, 22), (-860, 42), (-690, 66), (-520, 80), (-360, 84), (-240, 76), (-150, 60), (-84, 42), (-36, 24), (-4, 10)]


def fish_point(x, y, s, p=FISH_EYE, ang=0.0):
    px, py = rot_pt(p[0], p[1], ang)
    return x + px * s, y + py * s


def _fin(c, root, tip_pts, col, rays, a=0.72):
    """A see-through fin: a fan of rays from a root line to a rim."""
    rim = _smooth(tip_pts, n=6)
    _poly([root[0]] + rim + [root[1]])(c)
    c.set_source_rgba(*col[:3], a * 0.75)
    c.fill()
    n = len(rim)
    for i in range(rays):
        u = i / (rays - 1)
        p = rim[min(n - 1, int(u * (n - 1)))]
        q = (lerp(root[0][0], root[1][0], u), lerp(root[0][1], root[1][1], u))
        _line(c, [q, p], 3.0, mix(col, FISH.line, 0.45), 0.8)
        for k in (0.35, 0.62, 0.86):                         # dark dashes on the rays, as in life
            _line(c, [(lerp(q[0], p[0], k), lerp(q[1], p[1], k)), (lerp(q[0], p[0], k + 0.08), lerp(q[1], p[1], k + 0.08))], 5.0, hexc("#7b4a30"), 0.7)
    _line(c, rim, 2.6, FISH.line, 0.65)


def lizardfish(c, st, x, y, s=1.0, ang=0.0, look=(0.5, -0.8), phase=0.0, night=0.0, alpha=1.0):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    br = math.sin(phase * 1.6)
    finc = hexc("#e3cfae")
    # fins behind the body
    _fin(c, ((-470, -86), (-600, -84)), [(-470, -86), (-500, -190), (-560, -214 + 4 * br), (-640, -160), (-640, -92)], finc, 9)
    _fin(c, ((-880, -50), (-910, -46)), [(-880, -50), (-900, -86), (-928, -84), (-926, -48)], finc, 4)
    _fin(c, ((-1040, -24), (-1040, 10)), [(-1040, -26), (-1120, -100), (-1186, -128), (-1140, -40), (-1126, -8), (-1142, 30), (-1180, 108), (-1110, 84), (-1040, 12)], finc, 12)
    low = [(px, py + 2.5 * br * math.exp(-((px + 330) / 130) ** 2)) for px, py in _smooth(LOW, n=7)]
    top = _smooth(TOP, n=7)
    body = top + low
    path = _poly(body)
    path(c)
    c.set_source_rgba(*FISH.base)
    c.fill()
    st.silhouette(c, [path], FISH, -400, 0, 110, seed=2990)
    c.save()
    path(c)
    c.clip()
    g = cairo.LinearGradient(0, -96, 0, 86)
    for o, col in ((0, "#8a6a49"), (0.30, "#b8966c"), (0.55, "#dcc6a0"), (0.78, "#f1e6d2"), (1, "#e2d4c0")):
        g.add_color_stop_rgba(o, *hexc(col)[:3], 1)
    c.set_source(g)
    c.paint()
    r = rng(2991)
    for i in range(9):                                       # dark saddles over the back, each with a paired blotch on the side
        bx = -235 - 92 * i
        hh = 92 - max(0, i - 4) * 11
        _blot(c, bx, -hh + 16, 44, 46, hexc("#5f3d28"), 0.75)
        _blot(c, bx + 4, -6, 30, 24, hexc("#8c4f33"), 0.62)
        _blot(c, bx + 46, 6, 13, 9, hexc("#a9d0cf"), 0.35)
        _blot(c, bx - 2, 40 - max(0, i - 4) * 5, 20, 13, hexc("#b98e66"), 0.5)
    for i in range(430):                                     # fine scales
        px, py = r.uniform(-1050, -190), r.uniform(-92, 70)
        c.arc(px, py, 5.2, 0.4, 2.2)
        c.set_source_rgba(*hexc("#5b4029" if i % 3 else "#fff2d8")[:3], 0.22)
        c.set_line_width(1.5)
        c.stroke()
    for i in range(60):                                      # freckles on the head
        px = r.uniform(-230, -8)
        py = r.uniform(-60, 50) * min(1, 0.3 - px / 160)
        _blot(c, px, py, r.uniform(3, 8), r.uniform(3, 6), hexc("#7a4b31"), 0.55)
    _blot(c, -205, -8, 66, 60, hexc("#6d4830"), 0.16)
    c.restore()
    # gill cover
    gc = _smooth([(-236, -62), (-262, -30), (-268, 6), (-250, 44), (-222, 62)], n=6)
    _line(c, [(p[0] - 2 - 2 * br, p[1]) for p in gc], 5, FISH.line, 0.6)
    _line(c, [(p[0] + 7, p[1]) for p in gc], 5, hexc("#fff4df"), 0.35)
    # the long mouth, with rows of needle teeth
    lip = _smooth([(-2, 2), (-50, 2), (-110, 6), (-160, 13), (-196, 24)], n=6)
    _line(c, lip, 5.5, FISH.line, 0.95)
    for i in range(17):
        u = 0.04 + 0.86 * i / 16
        px, py = lip[int(u * (len(lip) - 1))]
        h = 10 + 3 * (i % 2)
        for sg in ((1,) if i % 2 else (-1,)):
            c.move_to(px - 3.4, py - sg * 1)
            c.line_to(px + 3.4, py - sg * 1)
            c.line_to(px + 0.6, py + sg * h * 0.9)
            c.close_path()
            c.set_source_rgba(1, 0.98, 0.92, 0.95)
            c.fill()
    _line(c, [(-28, -24), (-22, -27)], 5, FISH.line, 0.8)    # nostril
    # the eye, high on the head
    ex, ey = FISH_EYE
    ellipse(c, ex, ey, 37, 33)
    c.set_source_rgba(*mix(FISH.base, FISH.dark, 0.35))
    c.fill()
    ellipse(c, ex, ey, 30, 28)
    g = cairo.RadialGradient(ex, ey, 8, ex, ey, 30)
    g.add_color_stop_rgba(0, *hexc("#6a4a22"))
    g.add_color_stop_rgba(0.65, *hexc("#c79a4e"))
    g.add_color_stop_rgba(1, *hexc("#f0d493"))
    c.set_source(g)
    c.fill_preserve()
    c.save()
    c.clip()
    for i in range(10):                                      # dark bars crossing the iris
        a = i / 10 * TAU + 0.2
        _line(c, [(ex + 17 * math.cos(a), ey + 17 * math.sin(a)), (ex + 30 * math.cos(a), ey + 30 * math.sin(a))], 4, hexc("#7b4a30"), 0.6)
    px, py = ex + 10 * look[0], ey + 9 * look[1]
    c.arc(px, py, 14.5, 0, TAU)
    c.set_source_rgba(*hexc("#0c0d16"))
    c.fill()
    c.arc(px - 5, py - 5.5, 4.6, 0, TAU)
    c.set_source_rgba(1, 1, 1, 0.95)
    c.fill()
    c.restore()
    ellipse(c, ex, ey, 30, 28)
    c.set_source_rgba(*FISH.line)
    c.set_line_width(3.6)
    c.stroke()
    # belly fins: the legs it props itself up on; side fin
    _fin(c, ((-330, 74), (-392, 78)), [(-330, 74), (-300, 128), (-292, 176), (-340, 182), (-398, 150), (-408, 82)], finc, 8, 0.95)
    w = 5 * math.sin(phase * 2.0)
    _fin(c, ((-292, 10), (-296, 40)), [(-292, 10), (-350, -8 + w), (-408, 8 + w), (-398, 40 + w), (-346, 52), (-296, 40)], finc, 7, 0.9)
    if night > 0:
        c.set_operator(cairo.OPERATOR_ATOP)
        g = cairo.LinearGradient(0, -120, 0, 120)
        g.add_color_stop_rgba(0, *hexc("#2f6d8f")[:3], 0.26 * night)
        g.add_color_stop_rgba(1, *hexc("#071c30")[:3], 0.62 * night)
        c.set_source(g)
        c.paint()
        c.set_operator(cairo.OPERATOR_OVER)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


# ================================================================ the shrimp
def shrimp(c, st, x, y, s=1.0, ang=0.0, dir=1, phase=0.0, curl=0.0, alpha=1.0):
    glass, rose, line = hexc("#f3d9cd"), hexc("#d9694f"), hexc("#7a3526")
    c.save()
    c.translate(x, y)
    c.scale(dir, 1)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    # the tail: six rings and a fan, bending down from the back of the shell
    seg, a, px, py = [], math.pi + 0.08, -18.0, -2.0
    for i in range(6):
        L, w = 22 - 1.6 * i, 21 - 2.2 * i
        seg.append((px, py, a, L, w))
        px, py = px + math.cos(a) * L, py + math.sin(a) * L
        a -= (0.10 + 0.07 * i) + (0.50 + 0.04 * math.sin(phase * 30)) * curl
    for k in (-0.42, -0.14, 0.16, 0.44):                     # tail fan
        fx, fy = px + math.cos(a + k) * 22, py + math.sin(a + k) * 22
        ellipse(c, fx, fy, 22, 6.5, a + k)
        c.set_source_rgba(*glass[:3], 0.75)
        c.fill_preserve()
        c.set_source_rgba(*line[:3], 0.8)
        c.set_line_width(1.8)
        c.stroke()
        c.arc(fx + math.cos(a + k) * 12, fy + math.sin(a + k) * 12, 3, 0, TAU)
        c.set_source_rgba(*rose[:3], 0.8)
        c.fill()
    for i, (qx, qy, b, L, w) in enumerate(seg[:5]):          # swimming legs under the tail, beating one after another
        mx, my = qx + math.cos(b) * L * 0.5 + math.sin(b) * w * -0.85, qy + math.sin(b) * L * 0.5 + math.cos(b) * w * 0.85
        k = b - math.pi / 2 + 0.5 * math.sin(phase * 13 - i * 0.9)
        _line(c, [(mx, my), (mx + math.cos(k) * 12, my + math.sin(k) * 12), (mx + math.cos(k + 0.3) * 22, my + math.sin(k + 0.3) * 22)], 3.2, mix(glass, rose, 0.35), 0.95)
    for i in range(5):                                       # walking legs
        lx = 34 - 15 * i
        k = 1.35 + 0.14 * i + 0.16 * math.sin(phase * 5 + i * 1.3)
        kx, ky = lx + math.cos(k - 0.5) * 22, 17 + math.sin(k - 0.5) * 22
        _line(c, [(lx, 16), (kx, ky), (kx + math.cos(k + 0.4) * 24, ky + math.sin(k + 0.4) * 24)], 2.6, mix(line, rose, 0.4), 0.95)
    for qx, qy, b, L, w in seg[::-1]:
        c.save()
        c.translate(qx + math.cos(b) * L * 0.5, qy + math.sin(b) * L * 0.5)
        c.rotate(b)
        ellipse(c, 0, 0, L * 0.82, w)
        c.set_source_rgba(*glass[:3], 0.92)
        c.fill_preserve()
        c.set_source_rgba(*line[:3], 0.85)
        c.set_line_width(2.2)
        c.stroke()
        _line(c, [(L * 0.35, -w * 0.7), (L * 0.45, 0), (L * 0.35, w * 0.7)], 3.4, rose, 0.5)
        c.restore()
    shell = _smooth([(96, -15), (58, -19), (26, -25), (-8, -25), (-32, -17), (-36, 4), (-24, 19), (10, 22), (42, 17), (62, 4), (66, -9)], closed=True)
    _poly(shell)(c)
    g = cairo.LinearGradient(0, -26, 0, 24)
    g.add_color_stop_rgba(0, *mix(glass, rose, 0.30)[:3], 0.96)
    g.add_color_stop_rgba(0.5, *glass[:3], 0.90)
    g.add_color_stop_rgba(1, *hexc("#fff3ea")[:3], 0.92)
    c.set_source(g)
    c.fill_preserve()
    c.set_source_rgba(*line[:3], 0.95)
    c.set_line_width(2.6)
    c.stroke()
    _blot(c, 14, -6, 20, 12, hexc("#b5533e"), 0.45)          # the stomach shows through
    r = rng(8)
    for _ in range(26):
        c.arc(r.uniform(-28, 46), r.uniform(-18, 14), r.uniform(1.2, 2.4), 0, TAU)
        c.set_source_rgba(*rose[:3], 0.75)
        c.fill()
    for i, (L, b) in enumerate(((150, -0.30), (138, -0.05), (46, -0.5), (44, 0.12))):      # feelers
        q = [(62, -9)]
        for j in range(1, 17):
            u = j / 16
            k = b + 0.5 * u * u * (1 if i % 2 else -1) * (1.6 if i < 2 else 0.4) + 0.14 * math.sin(phase * 2.2 + i * 2 + 3 * u) * u - math.pi * 0.35 * u * (1 if i < 2 else 0)
            q.append((q[-1][0] + math.cos(k) * L / 16, q[-1][1] + math.sin(k) * L / 16))
        _line(c, q, 2.2 if i < 2 else 2.8, mix(line, rose, 0.5), 0.9)
    _line(c, [(54, -12), (64, -22)], 4, line, 0.9)           # eye on its stalk
    c.arc(66, -24, 7.5, 0, TAU)
    c.set_source_rgba(*hexc("#14121c"))
    c.fill()
    c.arc(64, -26.5, 2.4, 0, TAU)
    c.set_source_rgba(1, 1, 1, 0.95)
    c.fill()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


# ================================================================ the thumb
def thumb(c, st, x, y, s=1.0):
    """Lying flat, seen from the nail side, pointing right; the rest of the hand is off the picture."""
    pal = Palette("#d9a47c", "#f6d3b4", "#a66f4b", "#4a2a18")
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    top = [(0, 0), (-12, -62), (-52, -108), (-120, -132), (-220, -134), (-330, -128), (-420, -136), (-520, -138), (-640, -138), (-780, -170), (-960, -260)]
    low = [(-960, 330), (-860, 250), (-760, 190), (-640, 150), (-520, 140), (-420, 140), (-330, 130), (-220, 132), (-120, 128), (-52, 104), (-12, 60)]
    pts = _smooth(top, n=8) + _smooth(low + [(0, 0)], n=8)
    path = _poly(pts)
    path(c)
    c.set_source_rgba(*pal.base)
    c.fill()
    st.part(c, path, pal, -420, 0, 190, seed=2995)
    c.save()
    path(c)
    c.clip()
    g = cairo.LinearGradient(0, -140, 0, 140)
    for o, col, a in ((0, "#fbdcc0", 0.75), (0.45, "#e8b48c", 0.35), (1, "#8a5233", 0.55)):
        g.add_color_stop_rgba(o, *hexc(col)[:3], a)
    c.set_source(g)
    c.paint()
    for i, kx in enumerate((-436, -458, -478, -500)):        # folds over the joint
        _line(c, _smooth([(kx + 8, -84 + 14 * (i % 2)), (kx - 5, -30), (kx - 6, 24), (kx + 6, 78 - 12 * (i % 2))], n=6), 3.6, hexc("#7d472c"), 0.42)
    _blot(c, -468, -8, 80, 92, hexc("#c9855f"), 0.30)
    c.restore()
    nail = _smooth([(-26, 0), (-38, -50), (-78, -82), (-150, -92), (-222, -84), (-252, -46), (-260, 0), (-252, 46), (-222, 84), (-150, 92), (-78, 82), (-38, 50)], closed=True, n=6)
    _poly(nail)(c)
    g = cairo.LinearGradient(0, -90, 0, 90)
    g.add_color_stop_rgba(0, *hexc("#fff0e6"))
    g.add_color_stop_rgba(0.5, *hexc("#f3c4b0"))
    g.add_color_stop_rgba(1, *hexc("#dd9f88"))
    c.set_source(g)
    c.fill()
    c.save()
    _poly(nail)(c)
    c.clip()
    _blot(c, -262, 0, 56, 62, hexc("#fff2ea"), 0.85)         # the pale half moon
    _line(c, _smooth([(-44, -60), (-30, 0), (-44, 60)]), 20, hexc("#fff6ee"), 0.85)
    _line(c, _smooth([(-215, -58), (-140, -66), (-80, -58)]), 12, (1, 1, 1), 0.55)
    c.restore()
    _line(c, nail + nail[:1], 3.6, hexc("#6d3c28"), 0.75)
    c.restore()


# ================================================================ the egg
def egg(c, st, x, y, s=1.0, inside=None, open_=0.0, seed=1, phase=0.0, alpha=1.0):
    """Round jelly coat, sand stuck to it, see-through where we look in. open_ 0..1 = a split on the upper right that gapes."""
    r = rng(400 + seed)
    R = 100
    pts = []
    a0 = -0.75                                               # where it splits
    gap = 0.62 * open_
    for i in range(61):
        a = a0 + gap + (TAU - 2 * gap) * i / 60
        k = 1 + 0.018 * math.sin(3 * a + seed) + 0.012 * math.sin(phase * 2 + 2 * a)
        pts.append((math.cos(a) * R * k * 1.02, math.sin(a) * R * k))
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.push_group()
    c.arc(0, 0, R, 0, TAU)
    g = cairo.RadialGradient(-20, -26, 10, 0, 0, 104)
    g.add_color_stop_rgba(0, *hexc("#f2e8c8")[:3], 0.50)
    g.add_color_stop_rgba(0.7, *hexc("#d8c79a")[:3], 0.62)
    g.add_color_stop_rgba(1, *hexc("#a98f62")[:3], 0.95)
    c.set_source(g)
    c.fill()
    if open_ > 0.02:                                         # a real hole where she came out: the sea shows through
        hx, hy, hr = math.cos(a0) * R * 0.96, math.sin(a0) * R * 0.96, 60 * open_
        c.set_operator(cairo.OPERATOR_DEST_OUT)
        c.arc(hx, hy, hr, 0, TAU)
        c.set_source_rgba(0, 0, 0, 1)
        c.fill()
        c.set_operator(cairo.OPERATOR_ATOP)
        for wd, al in ((9, 0.55), (3, 0.75)):                # the torn edge
            c.arc(hx, hy, hr + 2, 0, TAU)
            c.set_source_rgba(*hexc("#cbb68a" if wd == 9 else "#5a4326")[:3], al)
            c.set_line_width(wd)
            c.stroke()
        c.set_operator(cairo.OPERATOR_OVER)
    if inside:
        c.save()
        if open_ < 0.02:
            c.arc(0, 0, R * 0.93, 0, TAU)
            c.clip()
        inside(c)
        c.restore()
    _line(c, pts + (pts[:1] if open_ < 0.02 else []), 13, hexc("#cbb68a"), 0.85)
    _line(c, pts + (pts[:1] if open_ < 0.02 else []), 3, hexc("#5a4326"), 0.75)
    for i in range(96):                                      # sand grains stuck on, thick round the rim
        a = r.uniform(0, TAU)
        if abs(math.remainder(a - a0, TAU)) < gap + 0.05:
            continue
        d = R * (1.0 - 0.22 * r.random() ** 2.2)
        ellipse(c, math.cos(a) * d, math.sin(a) * d, r.uniform(2.6, 6), r.uniform(2.2, 4.4), r.uniform(0, 3))
        c.set_source_rgba(*hexc(r.choice(("#e8d6ac", "#b99a66", "#8d7248", "#f6ebcb")))[:3], 0.95)
        c.fill()
    c.save()
    c.rotate(-0.5)
    _blot(c, 0, -62, 36, 11, (1, 1, 1), 0.5)
    c.restore()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


# ================================================================ the light test (card coordinates)
MOONC, GLOWC = hexc("#e9a93a"), hexc("#1fa79d")


def beam(c, x, y, w0, w1, h, col, a):
    """A soft cone of light, straight down."""
    if a <= 0:
        return
    for k in range(7):
        f = 1 - k / 7
        c.move_to(x - w0 * f, y)
        c.line_to(x + w0 * f, y)
        c.line_to(x + w1 * f, y + h)
        c.line_to(x - w1 * f, y + h)
        c.close_path()
        g = cairo.LinearGradient(0, y, 0, y + h)
        g.add_color_stop_rgba(0, *col[:3], 0.16 * a)
        g.add_color_stop_rgba(1, *col[:3], 0.02 * a)
        c.set_source(g)
        c.fill()


def lamp(c, st, x, y, s, k):
    """A hanging laboratory lamp, k 0..1 = how bright; (x, y) = the middle of its opening."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    _line(c, [(0, -400), (0, -112)], 9, hexc("#39434c"))
    shade_ = [(-40, -112), (40, -112), (64, -74), (138, 0), (-138, 0), (-64, -74)]
    pal = Palette("#51697a", "#8fa9b8", "#33454f", "#1a242b")
    path = _poly(shade_)
    path(c)
    c.set_source_rgba(*pal.base)
    c.fill()
    st.part(c, path, pal, 0, -50, 90, seed=2996)
    ellipse(c, 0, 0, 138, 17)
    c.set_source_rgba(*mix(hexc("#6b6a5c"), hexc("#fffbe8"), k))
    c.fill_preserve()
    c.set_source_rgba(*pal.line)
    c.set_line_width(4)
    c.stroke()
    c.set_operator(cairo.OPERATOR_ADD)
    g = cairo.RadialGradient(0, 4, 0, 0, 4, 250)
    g.add_color_stop_rgba(0, 1, 0.93, 0.70, 0.50 * k)
    g.add_color_stop_rgba(1, 1, 0.9, 0.6, 0)
    c.save()                                                  # no wider than the shade, or its flat top shows as a line
    c.scale(0.58, 1)
    c.set_source(g)
    c.arc(0, 4, 250, 0, math.pi)
    c.fill()
    c.restore()
    c.set_operator(cairo.OPERATOR_OVER)
    c.restore()


def tank(c, x0, y0, x1, y1, t, k, draw_inside):
    """A glass tank from the front; k = how much light falls in from above."""
    c.save()
    rounded_rect(c, x0, y0, x1 - x0, y1 - y0, 20)
    c.clip()
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgba(0, *mix(hexc("#1d4a63"), hexc("#8fd0dc"), k)[:3], 1)
    g.add_color_stop_rgba(1, *mix(hexc("#0f2c40"), hexc("#2f7f97"), k)[:3], 1)
    c.set_source(g)
    c.paint()
    draw_inside(c)
    c.move_to(x0, y1)                                        # a thin bed of sand
    for i in range(41):
        c.line_to(lerp(x0, x1, i / 40), y1 - 30 + 5 * math.sin(i * 0.8) + 3 * math.sin(i * 1.9))
    c.line_to(x1, y1)
    c.close_path()
    c.set_source_rgba(*mix(hexc("#5f6f72"), hexc("#dcc69a"), 0.25 + 0.75 * k))
    c.fill()
    c.restore()
    wy = [(lerp(x0 + 4, x1 - 4, i / 40), y0 + 34 + 3 * math.sin(i * 0.7 + t * 2.4)) for i in range(41)]
    _line(c, wy, 5, hexc("#e9fbff"), 0.75)
    rounded_rect(c, x0, y0, x1 - x0, y1 - y0, 20)
    c.set_source_rgba(*hexc("#dff3f7")[:3], 0.85)
    c.set_line_width(9)
    c.stroke()
    rounded_rect(c, x0 - 5, y0 - 5, x1 - x0 + 10, y1 - y0 + 10, 24)
    c.set_source_rgba(*hexc("#16303f")[:3], 0.7)
    c.set_line_width(3)
    c.stroke()
    for dx, w, a in ((34, 12, 0.30), (60, 5, 0.22)):
        _line(c, [(x0 + dx, y0 + 74), (x0 + dx, y1 - 70)], w, (1, 1, 1), a)


def trace(c, x0, y0, x1, y1, f, g, u):
    """Two lines drawn from left to right: f(v) the light above, g(v) her glow, 0..1 each; u = how far they have got."""
    rounded_rect(c, x0 - 34, y0 - 34, x1 - x0 + 68, y1 - y0 + 62, 30)
    c.set_source_rgba(0.06, 0.10, 0.14, 0.18)
    c.fill()
    rounded_rect(c, x0 - 34, y0 - 40, x1 - x0 + 68, y1 - y0 + 62, 30)
    c.set_source_rgba(*hexc("#fbf3e2"))
    c.fill()
    for i in range(5):
        y = lerp(y1, y0, i / 4)
        _line(c, [(x0, y), (x1, y)], 2, hexc("#c9b894"), 0.5 if i else 1.0)
    for fn, col in ((f, MOONC), (g, GLOWC)):
        pts = [(lerp(x0, x1, u * i / 80), lerp(y1, y0, fn(u * i / 80))) for i in range(81)]
        if u > 0.01:
            _line(c, pts, 10, col)
            c.arc(*pts[-1], 13, 0, TAU)
            c.set_source_rgba(*col)
            c.fill_preserve()
            c.set_source_rgba(1, 1, 1, 0.95)
            c.set_line_width(4)
            c.stroke()


def crumb(c, x, y, r, seed, t, a=1.0):
    """A bit of food for the bacteria: a short chain of warm little beads."""
    q = rng(700 + seed)
    k = q.uniform(0, TAU) + t * q.uniform(-1, 1)
    for j in range(3):
        px, py = x + math.cos(k) * r * 1.35 * (j - 1), y + math.sin(k) * r * 1.35 * (j - 1) + 0.4 * r * (j % 2)
        c.arc(px, py, r * (0.85 + 0.2 * (j % 2)), 0, TAU)
        c.set_source_rgba(*hexc(("#f2b84b", "#f7d58a", "#e8923f")[(seed + j) % 3])[:3], a)
        c.fill_preserve()
        c.set_source_rgba(*hexc("#7d4a17")[:3], 0.8 * a)
        c.set_line_width(r * 0.22)
        c.stroke()


def embryo(c, t):
    """A neighbour in its egg: a pale body with two dark eyes, seen dimly."""
    c.save()
    c.rotate(0.3 * math.sin(t * 0.9))
    _blot(c, -10, 6, 46, 34, hexc("#e3b48a"), 0.85)
    _blot(c, 30, 10, 30, 26, hexc("#e9c19b"), 0.8)
    for dx, dy in ((26, -6), (40, 14)):
        c.arc(dx, dy, 8.5, 0, TAU)
        c.set_source_rgba(*hexc("#2a1c18")[:3], 0.85)
        c.fill()
    for i in range(7):
        c.arc(-36 + 9 * i, 2 + 11 * math.sin(i * 2.2), 2.6, 0, TAU)
        c.set_source_rgba(*hexc("#a34a22")[:3], 0.6)
        c.fill()
    c.restore()
