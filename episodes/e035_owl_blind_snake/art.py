"""Props for episode 035: what lies in the nest, what eats it, and the things Chestnut and Ramen are measured against.

maggot / fly / fish / crayfish / moth / termite / shoelace / pencil / nest_box / paper / smell
Colours with a meaning: maggots are always the same cream; GREEN tint = food going bad.
"""
import math

import cairo

from characters import chestnut as owl
from characters import ramen
from characters.papaya import _fill, _lin, _path, _rad, _spline, _stroke, _tube
from engine.core import TAU, clamp, ease, ellipse, hexc, lerp, mix, rng, rounded_rect

INK = hexc("#2e211b")
MAG = hexc("#f3e6c4")
MAG_D = hexc("#cdb583")


def maggot(c, x, y, L, ang=0.0, phase=0.0, alpha=1.0, mouth=0.0):
    """A fly's young: narrow at the head, blunt behind, soft rings. (x, y) = its middle, L = its length."""
    if alpha <= 0 or L < 2:
        return
    c.save()
    if alpha < 1:
        c.push_group()
    c.translate(x, y)
    c.rotate(ang)
    n = 22
    sq = 1 + 0.10 * math.sin(phase * 5)
    mid = [(L * sq * (0.5 - i / (n - 1)), L * 0.07 * math.sin(phase * 5 - 4.5 * i / (n - 1))) for i in range(n)]
    wid = []
    for i in range(n):
        u = i / (n - 1)
        w = L * 0.145 * (0.28 + 0.95 * u ** 0.6) * (math.sqrt(max(0.0, 1 - ((u - 0.88) / 0.12) ** 2)) if u > 0.88 else 1.0)
        wid.append(w * (1 + 0.10 * math.sin(phase * 5 - 9 * u)) + L * 0.006)
    o = max(1.6, L * 0.028)
    _fill(c, _tube([(mid[0][0] + o, mid[0][1])] + mid[1:-1] + [(mid[-1][0] - o, mid[-1][1])], [w + o for w in wid]), INK, 0.95)
    out = _tube(mid, wid)
    _path(c, out)
    c.set_source(_lin((0, -L * 0.16), (0, L * 0.17), [(0, hexc("#fffbea"), 1), (0.5, MAG, 1), (1, MAG_D, 1)]))
    c.fill()
    for i in range(3, n - 2, 2):                              # rings
        a, b = out[i], out[2 * n - 1 - i]
        m = ((a[0] + b[0]) / 2 - L * 0.018, (a[1] + b[1]) / 2)
        _stroke(c, _spline([a, m, b], 4), max(1.0, L * 0.012), hexc("#a98d5b"), 0.55)
    hx, hy = mid[0]
    g = L * 0.02 * mouth * (0.5 + 0.5 * math.sin(phase * 16))
    for sg in (-1, 1):                                        # two tiny dark mouth hooks
        _stroke(c, [(hx - L * 0.04, hy + sg * L * 0.008), (hx + L * 0.015, hy + sg * (L * 0.012 + g))], max(1.2, L * 0.016), INK, 0.9)
    tx, ty = mid[-2]
    for sg in (-1, 1):                                        # breathing spots on the blunt end
        c.arc(tx + L * 0.015, ty + sg * L * 0.045, max(1.0, L * 0.016), 0, TAU)
        c.set_source_rgba(*hexc("#8a5a35")[:3], 0.9)
        c.fill()
    if alpha < 1:
        c.pop_group_to_source()
        c.paint_with_alpha(alpha)
    c.restore()


def fly(c, x, y, s, ang=0.0, phase=0.0, buzz=0.0, alpha=1.0):
    """A blue-green fly from above, 40 * s long, head along ang (0 = up)."""
    c.save()
    if alpha < 1:
        c.push_group()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    for sg in (-1, 1):                                        # six legs
        for k, (a, ln) in enumerate(((-0.9, 17), (0.05, 18), (0.85, 20))):
            w = 2 * math.sin(phase * 9 + k * 2 + sg) * (1 - buzz)
            _stroke(c, _spline([(sg * 6, -4 + 6 * k), (sg * (6 + ln * 0.6), -6 + 6 * k + ln * 0.4 * math.sin(a) + w), (sg * (4 + ln), 2 + 6 * k + ln * math.sin(a) + w)], 4), 1.9, INK, 1)
    ellipse(c, 0, 10, 9.5, 14, 0)
    c.set_source(_rad(-3, 5, 1, 17, [(0, hexc("#8fd0c0"), 1), (0.5, hexc("#3f8f86"), 1), (1, hexc("#1d4f52"), 1)]))
    c.fill_preserve()
    c.set_source_rgba(*INK[:3], 1)
    c.set_line_width(2.4)
    c.stroke()
    ellipse(c, 0, -6, 8.5, 9, 0)
    c.set_source(_rad(-3, -10, 1, 12, [(0, hexc("#7dbfb0"), 1), (1, hexc("#24585a"), 1)]))
    c.fill_preserve()
    c.set_source_rgba(*INK[:3], 1)
    c.stroke()
    for sg in (-1, 1):
        ellipse(c, sg * 4.6, -18, 5.4, 6.0, 0.2 * sg)
        c.set_source_rgba(*hexc("#9c3b2e"))
        c.fill_preserve()
        c.set_source_rgba(*INK[:3], 1)
        c.set_line_width(2)
        c.stroke()
        c.arc(sg * 4.6 - 1.5, -20, 1.3, 0, TAU)
        c.set_source_rgba(1, 1, 1, 0.9)
        c.fill()
    for sg in (-1, 1):
        spread = 0.30 + buzz * (0.75 + 0.35 * math.sin(phase * 60))
        c.save()
        c.translate(sg * 5, -7)
        c.rotate(-sg * spread)
        ellipse(c, sg * 1, 18, 7.5, 19, 0)
        c.set_source_rgba(0.92, 0.96, 1.0, 0.55 - 0.2 * buzz)
        c.fill_preserve()
        c.set_source_rgba(*INK[:3], 0.65)
        c.set_line_width(1.5)
        c.stroke()
        c.restore()
    if alpha < 1:
        c.pop_group_to_source()
        c.paint_with_alpha(alpha)
    c.restore()


def fish(c, x, y, s, ang=0.0, rot=0.0, eaten=0.0, seed=3):
    """A small river fish, 150 * s long, lying on its side. rot 0..1 going bad, eaten 0..1 holes."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    top, low = mix(hexc("#6f8794"), hexc("#7c8450"), rot), mix(hexc("#e9eef0"), hexc("#cfd09a"), rot)
    tail = _spline([(-56, 0), (-84, -25), (-76, 0), (-84, 25)], 5, closed=True)
    fin = _spline([(-4, -22), (14, -38), (28, -20)], 5, closed=True)
    fin2 = _spline([(-10, 21), (-18, 35), (10, 22)], 5, closed=True)
    body = _spline([(74, 2), (58, -13), (26, -24), (-16, -20), (-58, -6), (-58, 7), (-16, 22), (26, 24), (58, 15)], 6, closed=True)
    for q in (tail, fin, fin2, body):
        _stroke(c, q, 6, INK, 1, close=True)
    for q in (tail, fin, fin2):
        _fill(c, q, mix(top, low, 0.35))
        for j in range(4):
            _stroke(c, [(q[0][0], q[0][1]), q[(j + 1) * len(q) // 5]], 1.3, INK, 0.3)
    _path(c, body)
    c.set_source(_lin((0, -24), (0, 24), [(0, top, 1), (0.45, mix(top, low, 0.7), 1), (1, low, 1)]))
    c.fill()
    c.save()
    _path(c, body)
    c.clip()
    for i in range(12):
        for j in range(5):
            c.arc(-50 + 8.5 * i + 4 * (j % 2), -16 + 8 * j, 5, -1.1, 1.1)
            c.set_source_rgba(*INK[:3], 0.18)
            c.set_line_width(1.3)
            c.stroke()
    _stroke(c, _spline([(-56, 0), (0, -2), (44, 0)], 5), 2.2, mix(hexc("#c9788c"), hexc("#8c8a52"), rot), 0.6)
    r = rng(seed)
    for _ in range(int(16 * rot)):
        ellipse(c, r.uniform(-56, 60), r.uniform(-20, 20), r.uniform(3, 9), r.uniform(2, 6), r.uniform(0, 3))
        c.set_source_rgba(*hexc("#5d6a34")[:3], 0.35)
        c.fill()
    c.restore()
    c.arc(44, 0, 15, 2.1, 4.2)
    c.set_source_rgba(*INK[:3], 0.6)
    c.set_line_width(2.2)
    c.stroke()
    c.arc(56, -4, 6, 0, TAU)                                  # the dull eye of a dead fish
    c.set_source_rgba(*mix(hexc("#f5efda"), hexc("#d3d2b0"), rot)[:3], 1)
    c.fill_preserve()
    c.set_source_rgba(*INK[:3], 1)
    c.set_line_width(1.8)
    c.stroke()
    c.arc(56, -4, 2.8, 0, TAU)
    c.set_source_rgba(*hexc("#57616a")[:3], 1)
    c.fill()
    if eaten > 0.01:
        c.set_operator(cairo.OPERATOR_DEST_OUT)
        for i, (hx, hy, hr) in enumerate(((-30, 12, 13), (4, 22, 15), (-8, -16, 12), (26, 8, 11), (-48, 0, 9))):
            k = ease(clamp(eaten * 5 - i * 0.8))
            if k > 0:
                for j in range(5):
                    c.arc(hx + hr * 0.5 * math.cos(j * 1.3 + i), hy + hr * 0.5 * math.sin(j * 1.3 + i), hr * 0.62 * k, 0, TAU)
                    c.fill()
        c.set_operator(cairo.OPERATOR_OVER)
    c.pop_group_to_source()
    c.paint()
    c.restore()


def crayfish(c, x, y, s, ang=0.0, rot=0.0):
    """A small dead crayfish seen from above, about 130 * s long."""
    col, dk = mix(hexc("#b4593c"), hexc("#7d6f3a"), rot), mix(hexc("#7a3524"), hexc("#525024"), rot)
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    for sg in (-1, 1):
        for k in range(4):
            leg = _spline([(6 - 9 * k, sg * 10), (2 - 10 * k, sg * 25), (-8 - 11 * k, sg * 36)], 4)
            _stroke(c, leg, 5, INK, 1)
            _stroke(c, leg, 2.6, col, 1)
        arm = _spline([(16, sg * 10), (32, sg * 27), (50, sg * 24)], 5)
        _stroke(c, arm, 12, INK, 1)
        _stroke(c, arm, 7.5, col, 1)
        claw = _spline([(46, sg * 17), (62, sg * 10), (90, sg * 16), (70, sg * 20), (92, sg * 27), (64, sg * 36), (47, sg * 30)], 4, closed=True)
        _stroke(c, claw, 5, INK, 1, close=True)
        _fill(c, claw, col)
        _stroke(c, _spline([(30, sg * 5), (60, sg * 2), (94, sg * -2 + 4)], 5), 1.8, dk, 1)
    for k in range(5):                                        # tail rings
        w = 13 - 1.0 * k
        ellipse(c, -22 - 11 * k, 0, 9.5, w, 0)
        c.set_source_rgba(*INK[:3], 1)
        c.fill()
        ellipse(c, -22 - 11 * k, 0, 7, w - 2.6, 0)
        c.set_source_rgba(*mix(col, dk, 0.10 + 0.25 * (k % 2))[:3], 1)
        c.fill()
    for a in (-0.7, 0, 0.7):
        ellipse(c, -76 - 7 * math.cos(a), 14 * math.sin(a), 10, 6, a)
        c.set_source_rgba(*INK[:3], 1)
        c.fill()
        ellipse(c, -76 - 7 * math.cos(a), 14 * math.sin(a), 7.5, 3.8, a)
        c.set_source_rgba(*col[:3], 1)
        c.fill()
    back = _spline([(38, 0), (24, -13), (-2, -17), (-18, -12), (-18, 12), (-2, 17), (24, 13)], 6, closed=True)
    _stroke(c, back, 6, INK, 1, close=True)
    _path(c, back)
    c.set_source(_rad(0, -5, 3, 34, [(0, mix(col, (1, 0.9, 0.8, 1), 0.35), 1), (0.6, col, 1), (1, dk, 1)]))
    c.fill()
    _stroke(c, [(-12, -11), (-4, 0), (-12, 11)], 2, dk, 0.8)
    for sg in (-1, 1):
        c.arc(30, sg * 8, 3.4, 0, TAU)
        c.set_source_rgba(*INK[:3], 1)
        c.fill()
    c.restore()


def moth(c, x, y, s, ang=0.0, fold=0.0, rot=0.0):
    """A brown moth, limp; about 110 * s across. fold 0 spread .. 1 hanging shut."""
    a, b = mix(hexc("#b18f63"), hexc("#7f7c48"), rot * 0.6), hexc("#6d4c30")
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    for sg in (-1, 1):
        c.save()
        c.rotate(sg * lerp(0.0, 0.75, fold))
        for q, col in ((_spline([(sg * 3, 2), (sg * 36, 12), (sg * 38, 34), (sg * 16, 38), (sg * 3, 18)], 5, closed=True), mix(a, (1, 0.93, 0.8, 1), 0.35)),
                       (_spline([(sg * 3, -10), (sg * 34, -30), (sg * 58, -22), (sg * 50, 2), (sg * 26, 13), (sg * 3, 8)], 5, closed=True), a)):
            _stroke(c, q, 5, INK, 1, close=True)
            _fill(c, q, col)
        _stroke(c, _spline([(sg * 22, -18), (sg * 26, -4), (sg * 22, 9)], 4), 2.6, b, 0.7)
        _stroke(c, _spline([(sg * 41, -24), (sg * 43, -10), (sg * 38, 4)], 4), 2.6, b, 0.7)
        c.arc(sg * 33, -11, 4.6, 0, TAU)
        c.set_source_rgba(*b[:3], 0.9)
        c.fill()
        c.restore()
        _stroke(c, _spline([(sg * 2, -20), (sg * 12, -34), (sg * 20, -36)], 4), 2, INK, 1)
    ellipse(c, 0, 4, 7.5, 24, 0)
    c.set_source_rgba(*INK[:3], 1)
    c.fill()
    ellipse(c, 0, 4, 5, 21.5, 0)
    c.set_source_rgba(*mix(a, b, 0.4)[:3], 1)
    c.fill()
    for k in range(5):
        _stroke(c, [(-4, 2 + 5 * k), (4, 2 + 5 * k)], 1.4, b, 0.7)
    c.restore()


def termite(c, x, y, s, ang=0.0, phase=0.0, alpha=1.0):
    """A young termite (creamy white, see-through belly), 34 * s long, head along ang (0 = right)."""
    c.save()
    if alpha < 1:
        c.push_group()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    col = hexc("#fbf1da")
    for sg in (-1, 1):
        for k in range(3):
            w = 1.6 * math.sin(phase * 10 + 2.1 * k + (0 if sg > 0 else math.pi))
            _stroke(c, [(6 - 4 * k, sg * 2), (8 - 5 * k + w, sg * 8), (6 - 7 * k + w, sg * 11)], 1.6, INK, 0.85)
        _stroke(c, _spline([(14, sg * 2), (20, sg * 6), (24, sg * 8 + math.sin(phase * 4))], 4), 1.6, INK, 0.8)
    body = _spline([(13, 0), (9, -5.4), (3, -5.2), (-2, -6.2), (-10, -7.2), (-17, -5), (-19, 0), (-17, 5), (-10, 7.2), (-2, 6.2), (3, 5.2), (9, 5.4)], 5, closed=True)      # no narrow waist: not an ant
    for q, r1, r2 in (((-19, 0), 0, 0), ((12, 0), 6.4, 5.8)):
        if r1:
            ellipse(c, *q, r1 + 1.6, r2 + 1.6, 0)
            c.set_source_rgba(*INK[:3], 0.9)
            c.fill()
        else:
            _stroke(c, body, 3.2, INK, 0.9, close=True)
    for q, r1, r2 in ((None, 0, 0), ((12, 0), 6.4, 5.8)):
        if q:
            ellipse(c, *q, r1, r2, 0)
        else:
            _path(c, body)
        c.set_source(_rad(-4, -3, 1, 17, [(0, (1, 1, 0.97), 1), (1, col, 1)]))
        c.fill()
    for k in range(4):
        _stroke(c, [(-15 + 4 * k, -5.5), (-15 + 4 * k, 5.5)], 1.0, hexc("#b8935c"), 0.5)
    if alpha < 1:
        c.pop_group_to_source()
        c.paint_with_alpha(alpha)
    c.restore()


def grub(c, x, y, s, ang=0.0, phase=0.0, alpha=1.0):
    """A young ant: a fat, curved, legless grub, 30 * s long, narrow at the head."""
    if alpha <= 0 or s < 0.05:
        return
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    bend = 1 + 0.12 * math.sin(phase * 4)
    mid = [(15 * math.cos(a) * 0.95, 11 * bend * math.sin(a) - 5) for a in [lerp(0.15, math.pi - 0.10, i / 14) for i in range(15)]]
    wid = [lerp(3.6, 7.4, min(1.0, i / 9)) * (math.sqrt(max(0.0, 1 - ((i - 11.5) / 3.0) ** 2)) if i > 11.5 else 1.0) + 0.3 for i in range(15)]
    _fill(c, _tube(mid, [w + 1.7 for w in wid]), INK, 0.9 * alpha)
    c.arc(mid[0][0], mid[0][1], wid[0] + 1.7, 0, TAU)
    c.set_source_rgba(*INK[:3], 0.9 * alpha)
    c.fill()
    for pas in (0, 1):
        if pas:
            _path(c, _tube(mid, wid))
        else:
            c.arc(mid[0][0], mid[0][1], wid[0], 0, TAU)
        c.set_source(_rad(-5, -2, 2, 22, [(0, (1, 1, 0.98), alpha), (1, hexc("#f3e6cb"), alpha)]))
        c.fill()
    out = _tube(mid, wid)
    for i in range(2, 13, 2):
        _stroke(c, [out[i], out[29 - i]], 1.0, hexc("#b8935c"), 0.45 * alpha)
    c.restore()


def shoelace(c, pts, w, alpha=1.0):
    """A woven lace with two plastic tips; w = half-width (the same as Ramen's on the same picture)."""
    if alpha <= 0:
        return
    c.save()
    c.push_group()
    q = _spline(pts, 10)
    _stroke(c, q, 2 * w + 7, INK, 1)
    _stroke(c, q, 2 * w, hexc("#4f8f93"), 1)
    for a, b in zip(q, q[1:]):                                # weave
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy) or 1
        nx, ny = -dy / d * w * 0.85, dx / d * w * 0.85
        for sg in (-1, 1):
            _stroke(c, [(a[0], a[1]), (a[0] + sg * nx - dx / d * w * 0.5, a[1] + sg * ny - dy / d * w * 0.5)], 2.6, hexc("#cfe6e0"), 0.60)
    for (p0, p1) in ((q[0], q[3]), (q[-1], q[-4])):
        dx, dy = p0[0] - p1[0], p0[1] - p1[1]
        d = math.hypot(dx, dy) or 1
        e = (p0[0] + dx / d * 70, p0[1] + dy / d * 70)
        _stroke(c, [p0, e], 2 * w + 6, INK, 1)
        _stroke(c, [p0, e], 2 * w - 2, hexc("#e9e3d3"), 1)
        _stroke(c, [(p0[0], p0[1] - w * 0.35), (e[0], e[1] - w * 0.35)], 3, (1, 1, 1), 0.8)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def pencil(c, x, y, s, k=1.0, ang=0.0):
    """A new pencil standing on its flat end, 380 * s tall (19 cm on Chestnut's scale)."""
    if k <= 0.01:
        return
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s * k)
    w, h = 9.5, 380
    bits = (([(-w, 0), (w, 0), (w, -20), (-w, -20)], "#e08a86"), ([(-w, -20), (w, -20), (w, -38), (-w, -38)], "#b9bcc0"),
            ([(-w, -38), (w, -38), (w, -h + 44), (-w, -h + 44)], "#f1b63d"), ([(-w, -h + 44), (w, -h + 44), (0, -h)], "#f0d3a5"))
    for q, _ in bits:
        _stroke(c, q, 7, INK, 1, close=True)
    for q, col in bits:
        _fill(c, q, hexc(col))
    _fill(c, [(-w, -38), (-w * 0.35, -38), (-w * 0.35, -h + 44), (-w, -h + 44)], hexc("#f9d477"))
    _fill(c, [(w * 0.4, -38), (w, -38), (w, -h + 44), (w * 0.4, -h + 44)], hexc("#cf8f22"))
    _fill(c, [(-3, -h + 14), (3, -h + 14), (0, -h)], hexc("#4a4650"))
    _stroke(c, [(-w, -26), (w, -26)], 1.5, INK, 0.5)
    _stroke(c, [(-w, -32), (w, -32)], 1.5, INK, 0.5)
    c.restore()


def nest_box(c, st, x, y, s, t=0.0, seed=0, k=1.0):
    """A wooden nest box with an owl looking out and one snake hanging out of the hole. (x, y) = its middle."""
    if k <= 0.01:
        return
    r = rng(seed * 7 + 1)
    c.save()
    c.translate(x, y)
    c.scale(s * k, s * k)
    c.rotate(0.02 * math.sin(t * 1.3 + seed))
    front = [(-58, -64), (58, -64), (58, 84), (-58, 84)]
    roof = [(-74, -62), (-66, -90), (66, -90), (74, -62)]
    for q in (front, roof):
        _stroke(c, q, 7, INK, 1, close=True)
    _path(c, front)
    c.set_source(_lin((-58, 0), (58, 0), [(0, hexc("#c99c69"), 1), (1, hexc("#a87a4c"), 1)]))
    c.fill()
    for i in range(7):
        xx = r.uniform(-52, 52)
        _stroke(c, _spline([(xx, -60), (xx + r.uniform(-5, 5), 10), (xx + r.uniform(-4, 4), 82)], 5), r.uniform(1.2, 2.6), hexc("#7d5733"), 0.40)
    _fill(c, roof, hexc("#8a5f3c"))
    c.save()
    c.arc(0, -8, 37, 0, TAU)
    c.set_source_rgba(*INK[:3], 1)
    c.fill()
    c.arc(0, -8, 33, 0, TAU)
    c.set_source_rgba(*hexc("#3a2a24"))
    c.fill_preserve()
    c.clip()
    c.translate(0, 2)
    c.scale(0.40, 0.40)
    owl._head(c, yaw=0.22 * math.sin(t * 0.8 + seed * 1.7), look=(0.6 * math.sin(t * 0.9 + seed), 0.2), blink=1.0 if ((t + seed * 0.77) % 3.1) < 0.14 else 0.0, tuft=0.5, juv=0.0)
    c.restore()
    sg = 1 if seed % 2 else -1
    pts = [(sg * 14 + sg * 6 * u + 7 * u * math.sin(t * 3 + seed - 5 * u), 22 + 78 * u) for u in [i / 24 for i in range(25)]]      # head down, tail in the hole
    ramen.draw(c, st, pts[::-1], 4.2, scales=False, other=((0.62, 0.45, 0.42), (0.75, 0.5, 0.4), (0.5, 0.36, 0.36))[seed % 3])
    c.restore()


def paper(c, x, y, s, k=1.0, ghost=False, ang=0.0, grey=False):
    """One printed study, or the dotted place where another would be. grey = its owl is the greyer scops owl with short tufts."""
    if k <= 0.01:
        return
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s * k, s * k)
    if ghost:
        rounded_rect(c, -110, -145, 220, 290, 12)
        c.set_source_rgba(*hexc("#a5845c")[:3], 0.65)
        c.set_line_width(5)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_dash([3, 15])
        c.stroke()
        c.set_dash([])
        c.restore()
        return
    for d, a in ((12, 0.10), (6, 0.14)):
        rounded_rect(c, -110 + d * 0.3, -145 + d, 220, 290, 8)
        c.set_source_rgba(0.2, 0.12, 0.05, a)
        c.fill()
    rounded_rect(c, -110, -145, 220, 290, 8)
    c.set_source_rgba(*hexc("#fffdf5"))
    c.fill_preserve()
    c.set_source_rgba(*INK[:3], 1)
    c.set_line_width(4.5)
    c.stroke()
    for i, w in enumerate((150, 110)):
        _stroke(c, [(-w / 2, -112 + 20 * i), (w / 2, -112 + 20 * i)], 8, INK, 0.75)
    for col in (-1, 1):
        for i in range(6):
            _stroke(c, [(col * 52 - 38, 36 + 16 * i), (col * 52 + (38 if i < 5 else 8), 36 + 16 * i)], 4, hexc("#8d7a66"), 0.6)
    c.save()                                                  # its picture: an owl's face
    c.translate(0, -26)
    c.scale(0.36, 0.36)
    if grey:
        c.push_group()
        owl._head(c, tuft=0.35)
        face = c.pop_group()
        c.push_group()
        c.set_source(face)
        c.paint()
        c.set_operator(cairo.OPERATOR_HSL_SATURATION)
        c.set_source_rgba(0.55, 0.56, 0.58, 0.85)
        c.paint()
        c.set_operator(cairo.OPERATOR_DEST_IN)                # only the face itself turns grey
        c.set_source(face)
        c.paint()
        c.pop_group_to_source()
        c.paint()
        for sg in (-1, 1):
            owl._eye(c, owl._Face(0, 0), sg, (0, 0), 0.05)
    else:
        owl._head(c, tuft=0.8)
    c.restore()
    c.restore()


def smell(c, t, x, y, h, a, n=3, gap=60, col="#8a9440"):
    """Soft wisps of a bad smell, rising side by side."""
    if a <= 0.01:
        return
    for i in range(n):
        x0 = x + (i - (n - 1) / 2) * gap
        pts = []
        for j in range(15):
            u = j / 14
            pts.append((x0 + 16 * math.sin(u * 6 - t * 2.2 + i * 1.3) * (0.3 + u), y - h * u))
        q = _tube(pts, [lerp(3, 12, math.sin(math.pi * j / 14)) for j in range(15)])
        _path(c, q)
        c.set_source(_lin((0, y), (0, y - h), [(0, hexc(col), 0.0), (0.3, hexc(col), 0.38 * a), (1, hexc(col), 0.0)]))
        c.fill()
