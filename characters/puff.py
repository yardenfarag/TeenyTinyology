"""PUFF — a king penguin chick, just hatched (Aptenodytes patagonicus). Bagel's chick.

Must-haves: dark grey-brown skin that shows through a thin coat of short silver-brown down (hatchlings are nearly naked; the thick brown
coat comes weeks later), a big head on a thin wobbly neck, a round belly, stubby flippers, a short dark beak with a slight droop and a small
pale egg tooth near its tip. Never yellow, never black-and-white, never with the grown-ups' gold patches.

draw(c, st, x, y, s, ...)  side view facing right, sitting; (x, y) = under the belly. Same unit as Bagel (0.8 mm): about 190 tall.
   gape, blink, look, pitch (head up = negative), reach 0..1 (neck stretched up), full 0..1 (round belly), wobble (radians), phase,
   wet 0..1 (just out of the egg)
   gulp 0..1 (a swallowed bite sliding from the head down the neck)
mouth_world(x, y, s, reach, pitch, wobble)   the beak's tip
"""
import math

import cairo

from characters.papaya import _fill, _lin, _path, _rad, _spline, _stroke, _tube
from engine.core import TAU, ellipse, hexc, lerp, mix, rng

NAME = "Puff"
SPECIES = "king penguin chick"
INK = hexc("#241a18")
SKIN = hexc("#534a4c")
SKIN_D = hexc("#352d30")
SKIN_L = hexc("#7d7072")
DOWN = hexc("#d6ccc2")
DOWN_D = hexc("#8f827c")
BEAK = hexc("#2c2629")


def _pose(reach, pitch, wobble):
    neck = [(0, -62), (4, -84), (lerp(20, 10, reach), lerp(-104, -118, reach)), (lerp(22, 12, reach), lerp(-124, -160, reach))]
    head = (lerp(26, 16, reach), lerp(-140, -182, reach))
    return neck, head


def _downy(c, items, a=1.0):
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for col, sel in ((DOWN_D, 0), (DOWN, 1), (hexc("#e6dcd0"), 2)):
        for i, (x, y, dx, dy) in enumerate(items):
            if i % 3 == sel:
                c.move_to(x, y)
                c.curve_to(x + dx * 0.3, y + dy * 0.6, x + dx * 0.8, y + dy, x + dx, y + dy)
        c.set_source_rgba(*col[:3], (0.55, 0.62, 0.50)[sel] * a)
        c.set_line_width(2.1)
        c.stroke()


_cache = {}


def _tufts(key, n, cx, cy, rx, ry, ln, edge=0.35):
    """Down on an oval; a share sits on the edge and sticks out of it."""
    if key not in _cache:
        r = rng(sum(map(ord, key)))
        out = []
        for i in range(n):
            a = r.uniform(0, TAU)
            d = 0.97 if r.random() < edge else math.sqrt(r.random()) * 0.92
            x, y = cx + rx * d * math.cos(a), cy + ry * d * math.sin(a)
            k = r.uniform(*ln)
            out.append((x, y, k * (0.75 * math.cos(a) * d - 0.35) + r.uniform(-2, 2), k * (0.55 * math.sin(a) * d + 0.45) + r.uniform(-2, 2)))
        _cache[key] = out
    return _cache[key]


def draw(c, st, x, y, s=1.0, gape=0.0, blink=0.0, look=(0.0, 0.0), pitch=0.0, reach=0.0, full=0.0, wobble=0.0, phase=0.0, wet=0.0, gulp=None):
    neck, head = _pose(reach, pitch, wobble)
    rx, ry = lerp(52, 63, full), lerp(46, 53, full)
    br = 1 + 0.012 * math.sin(phase * 2.2)
    c.save()
    c.translate(x, y)
    c.rotate(wobble)
    c.scale(s, s * br)
    body = _spline([(-rx, -44), (-rx * 0.72, -44 - ry * 0.75), (-8, -46 - ry), (rx * 0.56, -42 - ry * 0.80), (rx + 1, -44), (rx + 3, -22), (rx * 0.66, -2), (0, 0), (-rx * 0.75, -8)], 7, closed=True)
    nk = _spline(neck + [head], 6)
    tube = _tube(nk, [20.5 + 9 * (1 - i / (len(nk) - 1)) ** 1.6 + (13 * math.exp(-((1 - i / (len(nk) - 1) - gulp) / 0.16) ** 2) if gulp is not None else 0) for i in range(len(nk))])
    hx, hy = head
    ca, sa = math.cos(pitch), math.sin(pitch)
    skull = [(-36, -2), (-31, -25), (-10, -37), (14, -33), (30, -18), (34, 0), (24, 18), (4, 26), (-20, 23), (-33, 13)]
    H = lambda p: (hx + p[0] * ca - p[1] * sa, hy + p[0] * sa + p[1] * ca)
    hd = [H(p) for p in _spline(skull, 6, closed=True)]
    # tail stub and feet
    for dx in (10, 34):
        q = _spline([(dx - 14, -8), (dx + 4, -14), (dx + 26, -5), (dx + 30, 3), (dx, 5), (dx - 14, 2)], 5, closed=True)
        _stroke(c, q, 5, INK, 1, close=True)
        _fill(c, q, hexc("#574a4b"))
    for q in (body, tube, hd):
        _stroke(c, q, 7, INK, 1, close=True)
    # beak (behind the face's edge)
    g = 0.62 * gape
    up = [(20, -10), (38, -8), (55, -2), (64, 7), (57, 6), (38, 3), (22, 4)]
    lo0 = [(20, 3), (38, 3), (57, 7), (42, 11), (24, 12)]
    lo = [(20 + (a - 20) * math.cos(g) - (b - 6) * math.sin(g), 6 + (a - 20) * math.sin(g) + (b - 6) * math.cos(g)) for a, b in lo0]
    if gape > 0.03:
        _fill(c, [H(p) for p in ((22, 0), (38, 3), (50, 5), (lo[2][0] - 8, lo[2][1] - 3), lo[1], (24, 11))], hexc("#c4635f"))
    for q in (lo, up):
        w = [H(p) for p in _spline(q, 5, closed=True)]
        _stroke(c, w, 5.5, INK, 1, close=True)
        _fill(c, w, BEAK)
    _stroke(c, [H((35, -5)), H((52, 0))], 3, hexc("#8c8082"), 0.8)
    g_ = _rad(18, -96, 10, 120, [(0, SKIN_L, 1), (0.55, SKIN, 1), (1, SKIN_D, 1)])      # one light over the whole bird: no seams
    for q in (body, tube, hd):
        _path(c, q)
        c.set_source(g_)
        c.fill()
    a_ = lerp(1.0, 0.45, wet)
    ln = (lerp(6, 4, wet), lerp(12, 7, wet))
    k = "wet" if wet > 0.5 else "dry"
    c.save()
    c.scale(rx / 50, ry / 48)
    _downy(c, _tufts("body" + k, 250, 0, -46, 49, 47, ln, 0.38), a_)
    c.restore()
    r = rng(5)
    if k + "neck" not in _cache:
        _cache[k + "neck"] = [(r.uniform(-24, 22), r.random(), r.uniform(-9, 1), r.uniform(6, 13)) for _ in range(90)]
    _downy(c, [(lerp(nk[0][0], nk[-1][0], u) + dx, lerp(nk[0][1], nk[-1][1], u), ex, ey) for dx, u, ex, ey in _cache[k + "neck"]], a_)
    c.save()
    c.translate(hx, hy)
    c.rotate(pitch)
    _downy(c, [t for t in _tufts("head" + k, 150, -4, -4, 32, 30, (ln[0] * 0.6, ln[1] * 0.6), 0.42) if t[0] < 15 or t[1] < -18], a_)
    c.restore()
    # stubby flipper
    f = _spline([(-16, -66), (2, -62), (4, -44), (-8, -24), (-20, -16), (-25, -34), (-24, -54)], 5, closed=True)
    n = len(f)
    _stroke(c, f[int(n * 0.24):int(n * 0.80)], 4.5, INK, 0.8)
    _path(c, f)
    c.set_source(_lin((0, -66), (0, -40), [(0, SKIN, 0), (1, mix(SKIN, SKIN_D, 0.45), 1)]))
    c.fill()
    _downy(c, [(-20 + (i * 7) % 22, -60 + (i * 11) % 38, -3, 8) for i in range(26)], a_ * 0.8)
    # face
    ex, ey = H((9, -8))
    c.save()
    c.translate(ex, ey)
    c.rotate(pitch)
    c.arc(0, 0, 13.5, 0, TAU)
    c.set_source(_rad(0, 0, 8, 13.5, [(0, SKIN_D, 0.9), (1, SKIN_D, 0)]))
    c.fill()
    if blink > 0.7:
        _stroke(c, [(-9, -1), (-4.5, 3), (0, 4), (4.5, 3), (9, -1)], 3.6, INK, 1)
    else:
        ellipse(c, 0, 0, 10, 10.5 * (1 - 0.8 * blink))
        c.set_source_rgba(0.07, 0.05, 0.06, 1)
        c.fill()
        if blink < 0.5:
            c.arc(-3 + look[0] * 1.5, -3.6 + look[1] * 1.5, 3.4, 0, TAU)
            c.set_source_rgba(1, 1, 1, 0.98)
            c.fill()
            c.arc(3.4 + look[0], 3.6 + look[1], 1.5, 0, TAU)
            c.set_source_rgba(1, 1, 1, 0.7)
            c.fill()
    c.restore()
    c.save()
    c.translate(*H((57, 1)))
    ellipse(c, 0, 0, 3.6, 3)
    c.set_source_rgba(*hexc("#f6efe2"))
    c.fill()
    c.restore()
    c.restore()


def mouth_world(x, y, s=1.0, reach=0.0, pitch=0.0, wobble=0.0):
    _, (hx, hy) = _pose(reach, pitch, wobble)
    a, b = hx + 58 * math.cos(pitch) - 5 * math.sin(pitch), hy + 58 * math.sin(pitch) + 5 * math.cos(pitch)
    return x + s * (a * math.cos(wobble) - b * math.sin(wobble)), y + s * (a * math.sin(wobble) + b * math.cos(wobble))
