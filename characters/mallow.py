"""MALLOW — an eastern screech owl chick ("she"), Chestnut's daughter. A round ball of white down with a big wobbly head, a pale
stubby beak and pink feet; her eyes are still shut. One curl of down stands up on her crown: she keeps it when she grows, so she
can always be told from her brothers and sisters.

draw(c, st, x, y, s, ...)  a few days old; (x, y) = the floor under her; about 112 * s tall on Chestnut's scale (1 unit = 0.5 mm).
   yaw, pitch (- = beak up, begging), gape 0..1, reach 0..1 (neck stretched up), lean, hunch 0..1 (shrinks back), curl=False for a
   brother or sister, hold(c) / throat(c): something in the open beak, origin at the beak's tip; seed varies the down
draw_grown(c, st, x, y, s, ...)  about four weeks old, ready to leave: finely barred grey-brown down, yellow eyes open, short tufts.
   Same keywords as chestnut.draw; about 330 * s tall when s is Chestnut's scale (the 0.8 is already in here).
fly_grown(...)  her first flight; keywords of chestnut.fly
"""
import math

import cairo

from characters import chestnut as owl
from characters.papaya import _ccw, _fill, _lin, _path, _rad, _spline, _stroke, _tube
from engine.core import TAU, clamp, hexc, lerp, mix, rng

NAME = "Mallow"
SPECIES = "screech owl chick"

INK = hexc("#3a2a26")
WHITE = hexc("#fffaf2")
SHADE = hexc("#d9c8bd")
SHADE_D = hexc("#b39c93")
PINK = hexc("#e9b3a2")
PINK_D = hexc("#b97a6c")
BILL = hexc("#dcd0b2")
GROWN = 0.80


def _fuzz(pts, amp, seed, step=1):
    """A fluffy outline: little soft tips all round a smooth closed curve."""
    r = rng(seed)
    n = len(pts)
    out = []
    for i in range(0, n, step):
        a, b = pts[i - 1], pts[(i + 1) % n]
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy) or 1.0
        k = amp * (r.uniform(0.35, 0.9) if (i // step) % 2 else -0.15)
        out.append((pts[i][0] + dy / ln * k, pts[i][1] - dx / ln * k))
    return _spline(out, 3, closed=True)


def _down(c, cx, cy, rx, ry, seed, n, tone=0.0):
    """Short soft strokes that make the ball look like down."""
    r = rng(seed)
    for _ in range(n):
        a, d = r.uniform(0, TAU), math.sqrt(r.random()) * 0.95
        x, y = cx + rx * d * math.cos(a), cy + ry * d * math.sin(a)
        u = (x - cx) / rx
        ln = r.uniform(5, 10)
        dark = clamp(0.5 * (y - cy) / ry + 0.35 * abs(u) + r.uniform(-0.2, 0.3))
        _stroke(c, [(x, y), (x + ln * 0.55 * u, y + ln)], r.uniform(1.4, 2.6), mix(WHITE, SHADE_D, 0.75 * dark + tone), 0.55)


def draw(c, st, x, y, s, yaw=0.0, pitch=0.0, gape=0.0, reach=0.0, lean=0.0, hunch=0.0, curl=True, hold=None, phase=0.0, seed=3, shadow=0.25, blink=1.0, alpha=1.0):
    br = math.sin(phase * 2.3)
    c.save()
    if alpha < 1:
        c.push_group()
    c.translate(x, y)
    c.scale(s, s)
    if shadow > 0:
        c.save()
        c.translate(0, 2)
        c.scale(1, 0.16)
        c.set_source(_rad(0, 0, 0, 62, [(0, (0.08, 0.04, 0.03), shadow), (1, (0.08, 0.04, 0.03), 0)]))
        c.arc(0, 0, 62, 0, TAU)
        c.fill()
        c.restore()
    c.rotate(lean)
    for sg in (-1, 1):                                        # pink feet
        for a in (-0.7, 0.0, 0.7):
            _stroke(c, [(sg * 18, -6), (sg * 18 + 11 * math.sin(a + 0.25 * sg), -1 + 3 * math.cos(a))], 7, INK, 0.9)
        for a in (-0.7, 0.0, 0.7):
            _stroke(c, [(sg * 18, -6), (sg * 18 + 11 * math.sin(a + 0.25 * sg), -1 + 3 * math.cos(a))], 4.2, PINK, 1)
    w, h = 44 + 0.7 * br + 3 * hunch, 34 - 0.5 * br - 3 * hunch
    body = _fuzz(_spline([(w * math.cos(a), -6 - h + h * 1.0 * math.sin(a) + (5 if math.sin(a) > 0.5 else 0)) for a in [TAU * i / 14 for i in range(14)]], 5, closed=True), 3.6, seed, 2)
    hx, hy = 14 * yaw + 2 * math.sin(phase * 1.1 + seed), -72 - 17 * reach + 9 * hunch - 1.2 * br
    R = 35.0
    skull = _fuzz(_spline([(hx + R * 1.06 * math.cos(a), hy + R * 0.94 * math.sin(a)) for a in [TAU * i / 14 for i in range(14)]], 5, closed=True), 3.2, seed + 1, 2)
    if curl:
        _curl(c, hx + 2, hy - R * 0.86, 1.0, phase)
    neck = [(hx - 23, hy + 8), (hx + 23, hy + 8), (26, -38), (-26, -38)]
    for q in (body, neck, skull):
        _stroke(c, _ccw(q), 5.2, INK, 0.95, close=True)
    c.save()
    for q in (body, neck, skull):
        _path(c, _ccw(q))
    c.clip()
    c.set_source(_lin((-20, -110), (16, 4), [(0, WHITE, 1), (0.55, mix(WHITE, SHADE, 0.35), 1), (1, SHADE, 1)]))
    c.paint()
    _down(c, 0, -34, 45, 34, seed + 2, 90)
    c.set_source(_rad(hx, hy + 22, 8, 46, [(0, SHADE_D, 0.55), (1, SHADE_D, 0.0)]))      # shade between head and body
    c.paint()
    c.restore()
    for sg in (-1, 1):                                        # stubby wings
        q = _spline([(sg * 30, -52), (sg * 45, -46), (sg * (50 + 3 * br), -24), (sg * 41, -13), (sg * 33, -26)], 5, closed=True)
        _stroke(c, q, 4, INK, 0.6, close=True)
        _fill(c, q, mix(WHITE, SHADE, 0.45))
        for j in range(4):
            _stroke(c, [(sg * (36 + 2 * j), -44 + 6 * j), (sg * (39 + 2 * j), -34 + 6 * j)], 2, SHADE_D, 0.6)
    c.save()
    _path(c, _ccw(skull))
    c.clip()
    c.set_source(_rad(hx - 10, hy - 14, 4, 56, [(0, WHITE, 1), (0.6, mix(WHITE, SHADE, 0.22), 1), (1, mix(WHITE, SHADE, 0.85), 1)]))
    c.paint()
    _down(c, hx, hy, R, R * 0.9, seed + 5, 60, -0.1)
    c.restore()

    def F(az, el):
        e = el - pitch * 0.8
        return hx + R * math.sin(az + yaw) * math.cos(e), hy - R * 0.92 * math.sin(e)

    def seen(az, el):
        return math.cos(az + yaw) * math.cos(el - pitch * 0.8)
    for sg in (-1, 1):                                        # shut eyes: dark bumps under thin skin, a soft line
        if seen(0.55 * sg, 0.05) < 0.1:
            continue
        ex, ey = F(0.55 * sg, 0.08)
        k = lerp(0.5, 1.0, seen(0.55 * sg, 0.05))
        c.save()
        c.translate(ex, ey)
        c.scale(k, 1)
        c.set_source(_rad(0, 0, 1, 11.5, [(0, hexc("#b8a09c"), 0.55), (0.7, hexc("#d2beb6"), 0.40), (1, hexc("#c7b0ac"), 0)]))
        c.arc(0, 0, 11.5, 0, TAU)
        c.fill()
        c.arc(0, -3.5, 8.6, 0.42, math.pi - 0.42)
        c.set_source_rgba(*INK[:3], 0.95)
        c.set_line_width(2.8)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()
        c.restore()
    bx, by = F(0.0, -0.10)
    L = 13.5
    d = (9 * math.sin(yaw), math.sin(-pitch * 0.9 + 0.95) if pitch > -0.2 else lerp(0.6, -0.75, clamp(-pitch / 0.9)))
    tx, ty = bx + d[0], by + L * d[1]
    if gape > 0.03:                                           # a wide pink mouth
        g = 13 * gape
        mouth = _spline([(bx - 9, by), (bx - 7 + d[0] * 0.5, by - g * 0.7 + 4 * d[1]), (bx + d[0] * 0.6, by - g + 4 * d[1]), (bx + 7 + d[0] * 0.5, by - g * 0.7 + 4 * d[1]), (bx + 9, by),
                         (bx + 6, by + g * 0.75 + 4), (bx, by + g + 5), (bx - 6, by + g * 0.75 + 4)], 5, closed=True)
        _stroke(c, mouth, 7.5, INK, 0.95, close=True)
        _stroke(c, mouth, 4.2, BILL, 1, close=True)
        _fill(c, mouth, hexc("#c9665f"))
        _fill(c, _spline([(bx - 4, by + g * 0.5), (bx, by - g * 0.1), (bx + 4, by + g * 0.5), (bx, by + g * 0.85 + 2)], 5, closed=True), hexc("#f0a79b"))
        if hold:
            c.save()
            c.translate(bx, by)
            hold(c)
            c.restore()
    else:
        up = _spline([(bx - 2, by - 6), (bx - 6.5, by), (tx - 4, by + L * 0.55), (tx, max(ty, by + 9)), (tx + 4, by + L * 0.55), (bx + 6.5, by), (bx + 2, by - 6)], 5, closed=True)
        if hold:
            c.save()
            c.translate(tx, max(ty, by + 9) - 2)
            hold(c)
            c.restore()
        _stroke(c, up, 4, INK, 0.95, close=True)
        _fill(c, up, BILL)
        _stroke(c, [(bx - 1.5, by - 2), (bx - 2, by + 5)], 1.8, (1, 1, 1), 0.7)
    c.restore() if alpha >= 1 else None
    if alpha < 1:
        c.pop_group_to_source()
        c.paint_with_alpha(alpha)
        c.restore()


def _curl(c, x, y, k, phase, col=WHITE):
    """Her own mark: one curl of down on the crown."""
    w = 2.0 * math.sin(phase * 2.1)
    for dx, ln, cu in ((-5, 0.62, -0.5), (4, 0.70, 1.1), (0, 1.0, 1.0)):      # three soft wisps, the middle one curls over
        pts = _spline([(x + (dx - 1) * k, y + 7 * k), (x + (dx + 1 * cu) * k, y - 9 * ln * k), (x + (dx + (9 * cu + w) * ln) * k, y - 19 * ln * k), (x + (dx + (19 * cu + w) * ln) * k, y - 17 * ln * k)], 6)
        n = len(pts)
        wd = [lerp(4.4, 0.4, (i / (n - 1)) ** 1.3) * k for i in range(n)]
        _fill(c, _tube(pts, [v + lerp(2.3, 1.2, i / (n - 1)) * k for i, v in enumerate(wd)]), INK, 0.95)
        _fill(c, _tube(pts, wd), col)


def draw_grown(c, st, x, y, s, curl=True, head=(0.0, 0.0), yaw=0.0, roll=0.0, pitch=0.0, phase=0.0, **kw):
    kw.setdefault("tuft", 0.75)
    k = s * GROWN
    if curl:
        c.save()
        c.translate(x, y)
        c.scale(*kw.get("sq", (1.0, 1.0)))                    # it takes the same squash as the bird
        c.translate(k * (owl.HEAD[0] + head[0]), k * (owl.HEAD[1] + head[1] - 2.2 * math.sin(phase * 1.9)))
        c.rotate(roll)
        _curl(c, 20 * yaw * k, -64 * k, 1.9 * k, phase, owl.JUV_L)
        c.restore()
    owl.draw(c, st, x, y, k, head=head, yaw=yaw, roll=roll, pitch=pitch, phase=phase, juv=1.0, **kw)


def fly_grown(c, st, x, y, s, beat=0.0, bank=0.0, phase=0.0, glide=0.0, yaw=0.0, **kw):
    k = s * GROWN
    bob = -14 * math.sin(TAU * beat) * (1 - glide)
    c.save()
    c.translate(x, y + bob * k)
    c.rotate(bank)
    _curl(c, (owl.F_HEAD[0] + 20 * yaw) * k, (owl.F_HEAD[1] - 64) * k, 1.9 * k, phase, owl.JUV_L)
    c.restore()
    owl.fly(c, st, x, y, k, beat, bank, glide=glide, phase=phase, juv=1.0, yaw=yaw, **kw)
