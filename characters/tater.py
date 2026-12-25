"""TATER — a bacterium from a penguin's stomach ("she"). A plump rod with round ends, about 2.5 times as long as wide, the violet of the
stain that microscopists use on bacteria. She loves leftovers.

Must-haves (what a real rod-shaped bacterium has):
  1. a rod with rounded ends, never an egg or a potato   2. a clear thick wall with a thinner skin inside it
  3. no nucleus: her DNA is a loose pale tangle in the middle   4. fine grains (the protein factories) everywhere else
  5. a few short fine hairs on the outside; no eyes on the others: only Tater has a face
Which species live in a king penguin's stored food is not known in detail: call her "a bacterium", nothing more exact.

draw(c, st, x, y, s, ang, ...)  (x, y) = middle; 230 x 96 units.
   blink, look, mood -1..1, munch 0..1 (open mouth), divide 0..1 (longer, then a waist in the middle), sleepy 0..1 (half-closed eyes),
   pale 0..1 (weak: colour drains, 1 = dead: a wrinkled, leaking ghost), face, seed, phase, alpha
draw_spheniscin(c, x, y, s, ang, a)   the tiny protein: one ribbon folded into three strands and pinned by three bridges (its real fold)
"""
import math

import cairo

from characters.papaya import _fill, _path, _rad, _spline, _stroke
from engine.core import TAU, clamp, ease, ellipse, hexc, lerp, mix, rng

NAME = "Tater"
SPECIES = "bacterium"
INK = hexc("#2c1838")
BASE = hexc("#9a6ad0")
LIGHT = hexc("#d9bdf4")
DARK = hexc("#6437a0")
WALL = hexc("#7e4bbd")
GHOST = hexc("#cfc3d2")
GOLD = hexc("#f7b92f")
GOLD_L = hexc("#ffe58e")
GOLD_D = hexc("#a8650f")
HL, R = 68.0, 48.0


def _shape(divide=0.0, pale=0.0, seed=0, phase=0.0, inset=0.0):
    """Outline of the rod; divide stretches it and pinches the middle, pale shrinks and wrinkles it."""
    hl = HL * (1 + 0.75 * ease(clamp(divide * 1.6)))
    r = (R - inset) * (1 - 0.10 * pale)
    waist = 0.93 * ease(clamp((divide - 0.42) / 0.58))
    pts = []
    n = 34
    top = []
    for i in range(n + 1):
        u = i / n
        x = lerp(-hl - r, hl + r, 0.5 - 0.5 * math.cos(math.pi * u))
        d = max(0.0, abs(x) - hl)
        y = math.sqrt(max(0.0, r * r - d * d))
        w = 40.0
        y *= 1 - waist * math.exp(-(x / w) ** 2)
        y += pale * 4.5 * math.sin(x * 0.11 + seed) * (y / r)
        y += 0.9 * math.sin(x * 0.04 + phase * 1.7 + seed)
        top.append((x, y))
    pts = [(x, -y) for x, y in top] + [(x, y * (1 - 0.10 * pale * math.cos(x * 0.05 + seed))) for x, y in top[::-1][1:-1]]
    return pts


def _dna(seed, cx, w, phase):
    r = rng(seed + 40)
    ph = [r.uniform(0, TAU) for _ in range(4)]
    out = []
    for i in range(70):
        a = i / 70 * TAU
        out.append((cx + w * math.cos(3 * a + ph[0]) * (0.62 + 0.38 * math.cos(a + ph[1])), 1 + 19 * math.sin(4 * a + ph[2] + 0.2 * math.sin(phase)) * (0.7 + 0.3 * math.sin(a + ph[3]))))
    return out


def draw(c, st, x, y, s=1.0, ang=0.0, blink=0.0, look=(0.0, 0.0), mood=0.8, munch=0.0, divide=0.0, sleepy=0.0, pale=0.0, face=True, seed=0, phase=0.0, alpha=1.0, squash=(1.0, 1.0)):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s * squash[0], s * squash[1])
    if alpha < 1:
        c.push_group()
    body = _shape(divide, pale, seed, phase)
    inner = _shape(divide, pale, seed, phase, 9)
    r = rng(seed + 9)
    hl = max(p[0] for p in body)
    base, light, dark, wall = (mix(a, b, pale * 0.88) for a, b in ((BASE, GHOST), (LIGHT, hexc("#efe8ee")), (DARK, hexc("#8f8394")), (WALL, hexc("#a79bab"))))
    c.set_line_cap(cairo.LINE_CAP_ROUND)                      # short fine hairs
    for i in range(0, len(body), 2):
        if r.random() < 0.62 * (1 - 0.8 * pale):
            px, py = body[i]
            q = body[(i + 1) % len(body)]
            nx, ny = q[1] - py, px - q[0]
            ln = math.hypot(nx, ny) or 1
            L = r.uniform(11, 21)
            w = 4 * math.sin(phase * 2.4 + i)
            c.move_to(px, py)
            c.curve_to(px + nx / ln * L * 0.5, py + ny / ln * L * 0.5, px + nx / ln * L + w * 0.4, py + ny / ln * L, px + nx / ln * L + w, py + ny / ln * L + 2)
    c.set_source_rgba(*dark[:3], 0.75)
    c.set_line_width(2.6)
    c.stroke()
    _stroke(c, body, 7.5, mix(INK, hexc("#6d6272"), pale), lerp(1, 0.75, pale), close=True)
    _path(c, body)
    c.set_source_rgba(*light[:3], 1)
    c.fill()
    _path(c, inner)
    c.set_source_rgba(*wall[:3], 1)
    c.fill()
    core = _shape(divide, pale, seed, phase, 13)
    _path(c, core)
    c.set_source(_rad(-18, -26, 6, hl * 1.15, [(0, mix(light, base, 0.35), 1), (0.45, base, 1), (1, dark, 1)]))
    c.fill()
    c.save()
    _path(c, core)
    c.clip()
    halves = [(-hl * 0.46, 34)] if divide < 0.45 else [(-hl * 0.52, 30), (hl * 0.52, 30)]
    for cx, w in halves:                                      # the DNA: a loose tangle, no nucleus round it
        q = _spline(_dna(seed, cx, w * (1 + 0.4 * divide), phase), 3, closed=True)
        _stroke(c, q, 7, light, 0.28, close=True)
        _stroke(c, q, 2.6, mix(light, hexc("#ffffff"), 0.4), 0.60, close=True)
    for i in range(int(70 * (1 - 0.6 * pale))):               # grains
        c.arc(r.uniform(-hl, hl) + 2 * math.sin(phase + i), r.uniform(-R, R), r.uniform(1.8, 3.4), 0, TAU)
        c.set_source_rgba(*(dark if i % 2 else light)[:3], 0.45)
        c.fill()
    for (gx, gy, rx, ry, al) in ((-hl * 0.42, -27, 34, 6.5, 0.55), (hl * 0.30, -29, 18, 4.5, 0.40)):
        ellipse(c, gx, gy, rx, ry, 0)
        c.set_source_rgba(1, 1, 1, al * (1 - 0.6 * pale))
        c.fill()
    c.restore()
    if pale > 0.6:                                            # torn wall: a few grains leak out
        k = (pale - 0.6) / 0.4
        for i in range(9):
            a = 0.5 + 0.28 * i + seed
            c.arc(hl * 0.55 + (14 + 34 * r.random()) * k * math.cos(a), 44 + (8 + 30 * r.random()) * k, r.uniform(2, 4.2), 0, TAU)
            c.set_source_rgba(*mix(GHOST, DARK, 0.35)[:3], 0.7 * k)
            c.fill()
        _stroke(c, [(hl * 0.42, 39), (hl * 0.48, 26), (hl * 0.56, 34), (hl * 0.62, 22)], 4, hexc("#6d6272"), 0.8 * k)
    if face:
        fx = hl * 0.30 if divide < 0.45 else hl * 0.52
        lid = max(blink, 0.55 * sleepy)
        for m in (-1, 1):
            ex, ey, er = fx + m * 25, -6, 13.0
            if lid > 0.8:
                _stroke(c, [(ex - er, ey), (ex - er * 0.5, ey + 5), (ex, ey + 6.5), (ex + er * 0.5, ey + 5), (ex + er, ey)], 4.2, INK, 1)
            else:
                ellipse(c, ex + look[0] * 2.5, ey + look[1] * 2.5, er, er * 1.12)
                c.save()
                c.clip()
                c.set_source_rgba(*INK[:3], 1)
                c.paint()
                c.arc(ex + look[0] * 5 - 4, ey + look[1] * 5 - 5, 4.6, 0, TAU)
                c.set_source_rgba(1, 1, 1, 0.98)
                c.fill()
                c.arc(ex + look[0] * 4 + 4, ey + look[1] * 4 + 5, 2.1, 0, TAU)
                c.set_source_rgba(1, 1, 1, 0.75)
                c.fill()
                if lid > 0.05:
                    c.rectangle(ex - 20, ey - 26, 40, 26 - er + 2.1 * er * lid + 2)
                    c.set_source_rgba(*mix(base, dark, 0.15)[:3], 1)
                    c.fill()
                c.restore()
                if lid > 0.05:
                    yy = ey - er + 2.1 * er * lid
                    _stroke(c, _spline([(ex - er - 1, yy + 4), (ex, yy - 1.5), (ex + er + 1, yy + 4)], 6), 3.6, INK, 1)
            c.arc(fx + m * 45, 13, 12, 0, TAU)
            c.set_source(_rad(fx + m * 45, 13, 1, 12, [(0, hexc("#ff8fb0"), 0.6 * (1 - pale)), (1, hexc("#ff8fb0"), 0)]))
            c.fill()
        if munch > 0.05:
            q = _spline([(fx - 13, 13), (fx, 11), (fx + 13, 13), (fx + 9, 18 + 13 * munch), (fx, 20 + 17 * munch), (fx - 9, 18 + 13 * munch)], 5, closed=True)
            _stroke(c, q, 3.4, INK, 1, close=True)
            _fill(c, q, hexc("#5a1f45"))
            ellipse(c, fx, 17 + 13 * munch, 6, 1 + 4 * munch)
            c.set_source_rgba(*hexc("#f08aa4"))
            c.fill()
        else:
            _stroke(c, _spline([(fx - 12, 15 - 2 * min(0, mood)), (fx, 15 + 8 * mood), (fx + 12, 15 - 2 * min(0, mood))], 6), 4, INK, 1)
    if alpha < 1:
        c.pop_group_to_source()
        c.paint_with_alpha(alpha)
    c.restore()


def draw_spheniscin(c, x, y, s=1.0, ang=0.0, a=1.0):
    """About 90 x 70 units."""
    if a <= 0:
        return
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    if a < 1:
        c.push_group()
    q = _spline([(-44, -26), (-20, -28), (14, -27), (36, -18), (32, -4), (8, 0), (-20, -1), (-37, 8), (-30, 23), (-4, 26), (26, 25), (44, 30)], 7)
    _stroke(c, q, 19, GOLD_D, 1)
    _stroke(c, q, 13.5, GOLD, 1)
    _stroke(c, [(px, py - 3) for px, py in q], 4, GOLD_L, 0.95)
    for bx, y0, y1 in ((-16, -26, -2), (10, -1, 25), (-2, -27, 0)):
        _stroke(c, [(bx, y0), (bx, y1)], 4.5, hexc("#fff4c4"), 1)
        for yy in (y0, y1):
            c.arc(bx, yy, 4.4, 0, TAU)
            c.set_source_rgba(*GOLD_D[:3], 1)
            c.fill()
    if a < 1:
        c.pop_group_to_source()
        c.paint_with_alpha(a)
    c.restore()
