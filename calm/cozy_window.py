"""CALM 1, painted version: "Rainy window with Mochi" in three moods (1920x1080, wordless).

    evening   a cottage window at dusk: garden lights, a lamp, warm curtains
    night     a big city window late at night: blurred lights, candles, deep blue and gold
    morning   a pale rainy morning: misty garden, linen curtains, flowers

Nothing is outlined in ink (owner, on the first look: "less like it got drawn now"). The still things are painted once
per mood and kept in .cache/calm/<hash>/; water, light, steam and Mochi move. `frame(c, t, mood)` depends only on t.

    python -m calm.cozy_window still out.png evening 12 [more times]
    python -m calm.cozy_window video out.mp4 night 10800 rain.wav [workers]

Nothing loops: every minute of a long video is drawn for itself. Finished pieces are kept in .cache/calm/<hash>/render_*/,
so a stopped render goes on where it was. Editing paint.py, mochi_fur.py or this file starts it again.
"""
import hashlib
import math
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cairo
import numpy as np

from calm import mochi_fur as M
from calm import paint as P
from calm.rain_window import blit, h01, lin, rad
from engine.audio.common import ffmpeg_exe
from engine.core import FPS, TAU, clamp, ease, ellipse, hexc, lerp, new_surface, prog, rng, rounded_rect, smooth_path

W, H = 1920, 1080
SILL_Y, SILL_EDGE, SILL_BOT = 806, 972, 1022
CAT = (985, 936, 1.0)

MOODS = {
    "evening": dict(
        bars=(566, 1354), transom=None, frame="#d9c7ab", wall="#b98d74", wood=("#b98a5c", "#8a5f3b"),
        curtain="#b4614c", sheer=False, knit="#8ca694", mug="#e9dfce", books=("#41606e", "#b9763f"),
        fog=("#8fa5ab", 0.34), lamp=(1600, 655),
        amb=(.33, .34, .46), sky=(.24, .30, .44), key=(.86, .58, .33), dir=(.8, -.35, .55), rim=(.24, .32, .46),
        room_cool=(.46, .49, .68), room_warm=(1.10, .90, .66), reach=760, rain=0.16),
    "night": dict(
        bars=(), transom=None, frame="#34404f", wall="#3a4252", wood=("#8b6546", "#5a3f2c"),
        curtain="#2f4763", sheer=False, knit="#d9a441", mug="#d8cbb4", books=("#8c3f3a", "#d8c39a"),
        fog=("#42557a", 0.26), lamp=(1560, 750),
        amb=(.23, .25, .40), sky=(.20, .27, .46), key=(.92, .56, .27), dir=(.85, -.05, .6), rim=(.26, .36, .62),
        room_cool=(.40, .45, .72), room_warm=(1.15, .84, .52), reach=640, rain=0.13),
    "morning": dict(
        bars=(566, 1354), transom=262, frame="#f8f3e8", wall="#d9d3c6", wood=("#cfb08a", "#a98560"),
        curtain="#efe7da", sheer=True, knit="#d99a94", mug="#f4efe6", books=("#7d97a0", "#dcb98a"),
        fog=("#dfe6e2", 0.40), lamp=None,
        amb=(.57, .54, .51), sky=(.40, .41, .40), key=(.24, .22, .19), dir=(-.2, -.75, .6), rim=(.40, .42, .41),
        room_cool=(.99, .99, .98), room_warm=(1.06, 1.02, .95), reach=900, rain=0.20),
}
GLASS = {"evening": (236, 50, 1684, 790), "night": (190, 36, 1730, 790), "morning": (236, 50, 1684, 790)}
_mem = {}


def mem(key, fn):
    if key not in _mem:
        _mem[key] = fn()
    return _mem[key]


def _hash():
    q = hashlib.md5()
    for f in ("paint.py", "mochi_fur.py", "cozy_window.py"):
        q.update((Path(__file__).parent / f).read_bytes())
    return q.hexdigest()[:10]


def layer(name, fn):
    """A painted layer, kept in memory and on disk (the render workers share it)."""
    def get():
        d = Path(".cache/calm") / mem("hash", _hash)
        f = d / f"{name}.png"
        if f.exists():
            return cairo.ImageSurface.create_from_png(str(f))
        s = fn()
        d.mkdir(parents=True, exist_ok=True)
        tmp = d / f"{name}.{os.getpid()}.tmp"
        s.write_to_png(str(tmp))
        try:
            os.replace(tmp, f)
        except OSError:
            pass
        return s
    return mem(("layer", name), get)


# ================================================================ outside
def _crown(c, r, cx, cy, rx, ry, cols, n=240, leaf=(7, 22)):
    """A tree or bush as many soft leaf clumps, darker below."""
    for i in range(n):
        a, q = r.uniform(0, TAU), math.sqrt(r.random())
        x, y = cx + math.cos(a) * rx * q, cy + math.sin(a) * ry * q
        k = clamp(0.5 + (y - cy) / (2 * ry) + r.uniform(-0.22, 0.22))
        a_, b_ = hexc(cols[0]), hexc(cols[1])
        c.set_source_rgba(*(lerp(a_[j], b_[j], k) for j in range(3)), 0.85)
        s = r.uniform(*leaf)
        ellipse(c, x, y, s, s * r.uniform(0.6, 1.0), r.uniform(0, 3))
        c.fill()


def _bokeh(c, r, n, x, y, size, cols, a=(0.2, 0.5)):
    """Out-of-focus lights: flat discs with a slightly brighter rim, as a lens makes them."""
    for _ in range(n):
        px, py, q = r.uniform(*x), r.uniform(*y), r.uniform(*size)
        col, al = hexc(r.choice(cols)), r.uniform(*a)
        rad(c, px, py, q, [(0, (*col[:3], al * 0.62)), (0.80, (*col[:3], al * 0.75)), (0.93, (*col[:3], al)), (1, (*col[:3], 0))])
        c.arc(px, py, q, 0, TAU)
        c.fill()


def _garden_evening(c, r):
    lin(c, 0, 0, 0, 800, [(0, "#2c4260"), (0.35, "#54708a"), (0.60, "#93a2a6"), (0.72, "#b8a99a"), (1, "#6f7f7a")])
    c.paint()
    for x, y, rx, ry in ((260, 470, 330, 90), (820, 480, 420, 70), (1500, 470, 420, 100)):
        _crown(c, r, x, y, rx, ry, ("#7b929c", "#6a838c"), 260, (20, 46))
    for x, y, rx, ry in ((330, 440, 170, 190), (700, 520, 150, 110), (1230, 470, 170, 160), (1560, 400, 190, 230), (960, 560, 190, 80)):
        _crown(c, r, x, y, rx, ry, ("#5c7a76", "#2f4a4c"), 420, (9, 26))
    # a cottage with its lights on
    c.move_to(742, 470)
    c.line_to(778, 396)
    c.line_to(936, 396)
    c.line_to(976, 470)
    c.close_path()
    c.set_source_rgba(*hexc("#4a4650"))
    c.fill()
    c.rectangle(904, 366, 24, 44)
    c.fill()
    c.rectangle(762, 468, 194, 108)
    c.set_source_rgba(*hexc("#86807c"))
    c.fill()
    for x in (790, 876):
        c.rectangle(x, 494, 44, 46)
        c.set_source_rgba(*hexc("#ffd98f"))
        c.fill()
    for x, y, rx, ry in ((420, 690, 260, 110), (880, 720, 330, 110), (1390, 690, 300, 120), (1640, 640, 150, 130), (250, 640, 120, 130)):
        _crown(c, r, x, y, rx, ry, ("#4a6a5a", "#1c3030"), 620, (8, 24))
    for _ in range(140):                 # flowers in the beds
        x, y = r.uniform(240, 1680), r.uniform(640, 780)
        c.arc(x, y, r.uniform(3, 8), 0, TAU)
        c.set_source_rgba(*hexc(r.choice(("#b98a9c", "#c8b5c4", "#8f7aa2", "#c99f86")))[:3], 0.55)
        c.fill()


def _city(c, r):
    lin(c, 0, 0, 0, 800, [(0, "#0d1730"), (0.45, "#1d2c50"), (0.75, "#3a4468"), (1, "#2a3050")])
    c.paint()
    for depth, (base, hh, col) in enumerate(((560, (130, 330), "#283659"), (640, (110, 330), "#1b2746"), (760, (90, 300), "#111a33"))):
        x = 120
        while x < 1800:
            w = r.uniform(70, 170)
            h = r.uniform(*hh)
            c.rectangle(x, base - h, w, 800)
            c.set_source_rgba(*hexc(col))
            c.fill()
            step = 15 + 5 * depth
            lit = r.uniform(0.10, 0.5)
            for yy in range(int(base - h + 14), 800, step + 5):
                for xx in range(int(x + 9), int(x + w - 12), step):
                    if r.random() < lit:
                        c.rectangle(xx, yy, 7 + 2 * depth, 9 + 2 * depth)
                        c.set_source_rgba(*hexc(r.choice(("#ffcf85", "#ffb765", "#ffe2b5", "#a9c8f0", "#ffd9a0")))[:3], r.uniform(0.45, 1))
                        c.fill()
            x += w + r.uniform(0, 12)


def _garden_morning(c, r):
    lin(c, 0, 0, 0, 800, [(0, "#c9d6da"), (0.45, "#dfe6e2"), (0.7, "#cfdacd"), (1, "#8fa58a")])
    c.paint()
    for x, y, rx, ry in ((300, 420, 380, 120), (950, 440, 420, 90), (1560, 410, 380, 130)):
        _crown(c, r, x, y, rx, ry, ("#c3d1cb", "#aec2b8"), 260, (22, 50))
    for x, y, rx, ry in ((390, 420, 170, 190), (760, 520, 150, 100), (1180, 450, 180, 170), (1580, 380, 180, 230)):
        _crown(c, r, x, y, rx, ry, ("#a9c2a2", "#7c9c80"), 460, (9, 26))
    for k in range(27):                  # a white garden fence
        x = 240 + k * 56
        c.rectangle(x, 560, 22, 120)
        c.set_source_rgba(0.93, 0.94, 0.91, 0.85)
        c.fill()
    c.rectangle(230, 586, 1480, 13)
    c.rectangle(230, 640, 1480, 13)
    c.fill()
    for x, y, rx, ry in ((400, 720, 270, 90), (900, 740, 330, 80), (1400, 720, 300, 90), (1640, 650, 150, 130), (250, 660, 110, 120)):
        _crown(c, r, x, y, rx, ry, ("#8db07e", "#456a4e"), 640, (8, 22))
    for _ in range(330):
        x, y = r.uniform(240, 1680), r.uniform(610, 785)
        c.arc(x, y, r.uniform(4, 11), 0, TAU)
        c.set_source_rgba(*hexc(r.choice(("#e9a9b4", "#f3cdd0", "#fff4ea", "#d98aa0", "#e8c46f")))[:3], 0.8)
        c.fill()


def _lights(c, mood, k):
    """Out-of-focus lights outside, the same ones every time (k = how strong)."""
    r = rng(77)
    if mood == "evening":
        for x, y, q in ((812, 516, 150), (898, 516, 150), (470, 560, 100), (1180, 590, 110), (1470, 540, 100)):   # halos in the wet air
            rad(c, x, y, q, [(0, (1, 0.82, 0.50, 0.60 * k)), (0.3, (1, 0.74, 0.4, 0.20 * k)), (1, (1, 0.7, 0.4, 0))])
            c.arc(x, y, q, 0, TAU)
            c.fill()
        _bokeh(c, r, 30, (250, 1670), (470, 740), (8, 26), ("#ffcf86", "#ffb56b", "#ffe3b0"), (0.14 * k, 0.46 * k))
    elif mood == "night":
        _bokeh(c, r, 80, (200, 1720), (300, 760), (9, 34), ("#ffc46e", "#ffa552", "#ffe0ad", "#8fb7ee", "#ffcf85"), (0.14 * k, 0.60 * k))
        _bokeh(c, r, 40, (200, 1720), (560, 780), (18, 46), ("#ff6b57", "#ffb35a", "#ffd28c", "#7fd0c0", "#ffc46e"), (0.16 * k, 0.50 * k))


def views(mood):
    """(sharp view for wiped glass, misted view, tiny view for the drops)"""
    T = MOODS[mood]

    def clear():
        s, c = new_surface(W, H)
        r = rng(4)
        {"evening": _garden_evening, "night": _city, "morning": _garden_morning}[mood](c, r)
        col = P.gauss(P.array(s)[0], {"evening": 5, "night": 5, "morning": 4}[mood])
        s = P.surface(col)
        c = cairo.Context(s)
        _lights(c, mood, 1.0)
        return s

    def misty():
        col, _ = P.array(layer(f"{mood}_clear", clear))
        soft = P.gauss(col, 15)
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        f = T["fog"][1] * (0.62 + 0.5 * np.clip((y - 250) / 520, 0, 1) + 0.22 * P.noise(H, W, 170, 210, 8))
        f = np.clip(f, 0, 0.85)[..., None]
        lum = soft.mean(-1, keepdims=True)
        s = P.surface(soft * (1 - f) + (P.rgb(T["fog"][0]) * (0.55 + 0.75 * lum)) * f)
        _lights(cairo.Context(s), mood, 0.8)
        return s

    def tiny():
        col, _ = P.array(layer(f"{mood}_clear", clear))
        q = P.gauss(col, 18)[20::40, 20::40]
        return P.surface(np.clip(q * 1.22, 0, 1), dither=False)
    return layer(f"{mood}_clear", clear), layer(f"{mood}_misty", misty), layer(f"{mood}_tiny", tiny)


def branch(mood):
    """Leaves hanging just outside the glass, out of focus. Hangs from its top right corner."""
    cols = {"evening": ("#4f7460", "#233c38"), "night": ("#1d3040", "#0f1b2c"), "morning": ("#8fb083", "#587a58")}[mood]

    def build():
        s, c = new_surface(820, 480)
        r = rng(12)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for x0, y0, x1, y1, x2, y2, n in ((820, 10, 520, 40, 200, 200, 26), (640, 30, 470, 170, 420, 350, 18),
                                          (820, 60, 690, 170, 610, 330, 17), (820, 20, 760, 150, 740, 400, 14)):
            c.move_to(x0, y0)
            c.curve_to(x1, y1, x1, y1, x2, y2)
            c.set_source_rgba(*hexc(cols[1]))
            c.set_line_width(6)
            c.stroke()
            for i in range(n):
                u = (i + 1) / n
                x = (1 - u) ** 2 * x0 + 2 * u * (1 - u) * x1 + u * u * x2 + r.uniform(-8, 8)
                y = (1 - u) ** 2 * y0 + 2 * u * (1 - u) * y1 + u * u * y2 + r.uniform(-8, 8)
                q, k = r.uniform(36, 66), r.random()
                a_, b_ = hexc(cols[0]), hexc(cols[1])
                c.save()
                c.translate(x, y)
                c.rotate(r.uniform(0.5, 2.6))
                c.move_to(0, 0)
                c.curve_to(q * 0.3, -q * 0.34, q * 0.8, -q * 0.20, q, 0)
                c.curve_to(q * 0.8, q * 0.20, q * 0.3, q * 0.34, 0, 0)
                lin(c, 0, -q * 0.3, 0, q * 0.3, [(0, tuple(lerp(a_[j], b_[j], k * 0.6) for j in range(3)) + (1,)),
                                                 (1, tuple(lerp(a_[j], b_[j], 0.5 + k * 0.5) for j in range(3)) + (1,))])
                c.fill()
                c.restore()
        col, a = P.array(s)
        pm = P.gauss(np.dstack([col * a[..., None], a]), 4)
        return P.surface(pm[..., :3] / np.maximum(pm[..., 3:], 1e-3), pm[..., 3], dither=False)
    return layer(f"{mood}_branch", build)


# ================================================================ water
SIZES = (3, 4, 5, 6, 8, 10, 13, 16, 20)


def _drop_shape(size, v):
    def build():
        n = int(size * 2 + 10)
        r = rng(100 * size + v)
        pts = []
        for k in range(10):
            a = k / 10 * TAU
            q = size * 0.9 * (1 + r.uniform(-0.09, 0.09)) * (1.10 if math.sin(a) > 0.3 else 0.95)
            pts.append((n / 2 + math.cos(a) * q * 0.90, n / 2 + math.sin(a) * q))
        ms = cairo.ImageSurface(cairo.FORMAT_A8, n, n)
        c = cairo.Context(ms)
        smooth_path(c, pts, closed=True)
        c.set_source_rgba(1, 1, 1, 1)
        c.fill()
        s, c = new_surface(n, n)                 # shading that goes over what is seen through the drop
        smooth_path(c, pts, closed=True)
        c.clip()
        rad(c, n / 2, n / 2 + size * 0.12, size * 1.08, [(0, (0, 0, 0, 0)), (0.62, (0, 0, 0, 0.03)), (1, (0.02, 0.04, 0.08, 0.62))])
        c.paint()
        lin(c, 0, n / 2 - size, 0, n / 2 + size, [(0, (0.02, 0.04, 0.08, 0.42)), (0.45, (0, 0, 0, 0)), (0.72, (1, 1, 1, 0)),
                                                (1, (1, 1, 1, 0.42))])
        c.paint()
        if size >= 4:
            ellipse(c, n / 2 - size * 0.30, n / 2 - size * 0.40, size * 0.20, size * 0.13, -0.6)
            c.set_source_rgba(1, 1, 1, 0.92)
            c.fill()
        return ms, s
    return mem(("drop", size, v), build)


def drop(c, tiny, x, y, r, a, v):
    """One bead. Like a small lens, it shows the garden upside down: the sky at its bottom edge."""
    size = min(SIZES, key=lambda q: abs(q - r))
    ms, sh = _drop_shape(size, v)
    n = ms.get_width()
    k = r / size
    c.save()
    c.translate(x, y)
    c.scale(k, k)
    pat = cairo.SurfacePattern(tiny)
    pat.set_extend(cairo.EXTEND_PAD)
    pat.set_filter(cairo.FILTER_BILINEAR)
    z = 7.5 / size                                # 300 px of garden on each side of the bead
    pat.set_matrix(cairo.Matrix(-z, 0, 0, -z * 1.1, x / 40, 9.5 + (y - 400) / 90))
    if a < 0.995:
        c.push_group()
    c.set_source(pat)
    c.mask_surface(ms, -n / 2, -n / 2)
    c.set_source_surface(sh, -n / 2, -n / 2)
    c.paint()
    if a < 0.995:
        c.pop_group_to_source()
        c.paint_with_alpha(a)
    c.restore()


def beads(c, tiny, t, g, n=780):
    """Beads resting on the glass. One that only sits there swells far too slowly to see, so those are drawn once a second."""
    x0, y0, x1, y1 = g
    sec = math.floor(t)

    def each(still):
        for i in range(n):
            per = 40 + 90 * h01(i, 11)
            ph = h01(i, 12)
            k = math.floor(sec / per + ph)
            a0 = (sec / per + ph - k) * per                  # its age when this second began
            rests = a0 > 0.4 and a0 + 1 < per - 3.0
            if rests != still:
                continue
            if rests:
                age, a = a0 + 0.5, 1.0
            else:
                u = t / per + ph
                k = math.floor(u)
                age = (u - k) * per
                a = clamp(age / 0.25) * clamp((per - age) / 3.0)
            r = (1.7 + 12 * h01(i, 13, k) ** 4.2) * (0.74 + 0.26 * age / per)
            if age < 0.3:
                r *= 0.5 + 0.5 * ease(age / 0.3)
            yield x0 + h01(i, 14, k) * (x1 - x0), y0 + h01(i, 15, k) * (y1 - y0), r, a, i % 4
    if _mem.get("beads_at") != (sec, g):
        s, q = new_surface(W, H)
        for b in each(True):
            drop(q, tiny, *b)
        _mem["beads"], _mem["beads_at"] = s, (sec, g)
    blit(c, _mem["beads"], 0, 0)
    for b in each(False):
        drop(c, tiny, *b)


class Runner:
    """A drop that swells, lets go and slides down in stops and starts, wiping a clear track in the mist."""

    def __init__(self, i, k, age, g):
        self.x0, self.y0, self.x1, self.y1 = g
        self.i, self.k, self.age = i, k, age
        self.slide = 7 + 10 * h01(i, 23, k)
        self.r = 5.0 + 6.0 * h01(i, 24, k)
        self.ph = [h01(i, 25 + j, k) * TAU for j in range(4)]
        self.sx = self.x0 + 20 + (self.x1 - self.x0 - 40) * h01(i, 30, k)
        self.ys, self.ye = self.y0 - 20 + (self.y1 - self.y0) * 0.5 * h01(i, 31, k) ** 1.6, self.y1 + 30
        self.wait = 2.5
        self.y = lerp(self.ys, self.ye, self._go(clamp((age - self.wait) / self.slide, 0, 1.3))) if age > self.wait else self.ys

    def x(self, y):
        p = self.ph
        return self.sx + 10 * math.sin(y * 0.010 + p[0]) + 4.5 * math.sin(y * 0.029 + p[1]) + 1.2 * math.sin(y * 0.085 + p[2])

    def _go(self, q):
        return q + 0.062 * (math.sin(TAU * 2.4 * q + self.ph[3]) - math.sin(self.ph[3]))

    def since(self, y):
        """Seconds since the drop passed this height."""
        g, lo, hi = (y - self.ys) / (self.ye - self.ys), -0.1, 1.3
        for _ in range(11):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if self._go(m) < g else (lo, m)
        return self.age - self.wait - lo * self.slide

    def track(self, c, dry=24.0):
        bot, n = min(self.y, self.y1), 18
        if bot - self.ys < 6:
            return
        ys = [lerp(self.ys, bot, j / n) for j in range(n + 1)]
        sc = [self.since(y) for y in ys]
        for j in range(n):
            a = clamp(1 - sc[j] / dry) * clamp((j + 0.5) / 3)
            if a <= 0.02:
                continue
            c.move_to(self.x(ys[j]), ys[j])
            for q in (0.25, 0.5, 0.75, 1.0):
                yy = lerp(ys[j], ys[j + 1], q)
                c.line_to(self.x(yy), yy)
            c.set_source_rgba(1, 1, 1, a * 0.9)
            c.set_line_width(self.r * (1.15 + 0.25 * math.sin(j * 1.7 + self.ph[1])))
            c.stroke()

    def water(self, c, tiny):
        for j in range(28):
            by = self.ys + 16 + j * 27 + 18 * h01(self.i, 40, self.k, j)
            if by > min(self.y - 14, self.y1):
                break
            s, life = self.since(by), 8 + 16 * h01(self.i, 41, self.k, j)
            if 0 < s < life:
                drop(c, tiny, self.x(by) + 2 * (h01(self.i, 43, j) - 0.5), by, 1.6 + 2.8 * h01(self.i, 42, self.k, j) ** 2,
                     clamp(s / 0.3) * clamp((life - s) / 2), j % 4)
        if self.y < self.ye:
            drop(c, tiny, self.x(self.y), self.y, self.r * (0.35 + 0.65 * ease(self.age / self.wait)), clamp(self.age / 0.5), self.i % 4)


def runners(t, g, n=24):
    out = []
    for i in range(n):
        per = 30 + 34 * h01(i, 21)
        u = t / per + h01(i, 22)
        k = math.floor(u)
        out.append(Runner(i, k - 1, (u - k + 1) * per, g))
        out.append(Runner(i, k, (u - k) * per, g))
    return out


def falling_rain(c, t, g, strength):
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(150):
        near = i % 4 == 0
        sp = (1500 if near else 1000) * (0.85 + 0.3 * h01(i, 1))
        q = (100 if near else 50) * (0.8 + 0.5 * h01(i, 2))
        per = (H + 2 * q) / sp
        u = t / per + h01(i, 3)
        k = math.floor(u)
        y = (u - k) * (H + 2 * q) - q
        x = g[0] + h01(i, 4, k) * (g[2] - g[0] + 120) - y * 0.06
        lin(c, x, y, x - q * 0.06, y + q, [(0, (0.9, 0.95, 1, 0)), (0.7, (0.9, 0.95, 1, strength * (1 if near else 0.6))), (1, (0.9, 0.95, 1, 0))])
        c.move_to(x, y)
        c.line_to(x - q * 0.06, y + q)
        c.set_line_width(2.6 if near else 1.5)
        c.stroke()


# ================================================================ the room
def room_light(mood):
    """HxWx3: how bright and how warm things are at each place in the room."""
    T = MOODS[mood]
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    cool, warm = np.array(T["room_cool"], np.float32), np.array(T["room_warm"], np.float32)
    if T["lamp"]:
        d = np.hypot((x - T["lamp"][0]) / 1.2, y - T["lamp"][1])
        k = np.exp(-(d / T["reach"]) ** 1.5)
        if mood == "night":
            k = k + 0.16 * np.exp(-(np.hypot((x - 420) / 1.2, y - 850) / 330) ** 1.6)
    else:
        k = np.exp(-((x - W / 2) / 900) ** 2) * np.clip((y - 500) / 500, 0, 1)
    k = np.clip(k, 0, 1)[..., None]
    return cool * (1 - k) + warm * k


def wood(h, w, cols, seed, scale=1.0):
    g = P.noise(h, w, 7 * scale, 420 * scale, seed, 4) * 0.5 + P.noise(h, w, 46 * scale, 900 * scale, seed + 1, 2) * 0.6
    k = np.clip(0.5 + g * 0.42, 0, 1)[..., None]
    return P.rgb(cols[0]) * (1 - k) + P.rgb(cols[1]) * k


def _shadow(col, paths, blur, a, dx=0, dy=0):
    m = P.mask(H, W, *[lambda c, p=p: (c.save(), c.translate(dx, dy), p(c), c.restore()) for p in paths])
    col *= (1 - a * P.gauss(m, blur))[..., None]


def _frame_arr(mood):
    """The wall and the window frame; alpha 0 where the glass is."""
    T, (x0, y0, x1, y1) = MOODS[mood], GLASS[mood]
    m, bw = 44, 24
    panes, xs = [], [x0]
    for b in T["bars"]:
        xs += [b - bw / 2, b + bw / 2]
    xs.append(x1)
    rows = [(y0, y1)] if not T["transom"] else [(y0, T["transom"] - bw / 2), (T["transom"] + bw / 2, y1)]
    for i in range(0, len(xs), 2):
        for a, b in rows:
            panes.append((xs[i], a, xs[i + 1] - xs[i], b - a))
    hole = P.mask(H, W, *[lambda c, p=p: rounded_rect(c, *p, 5) for p in panes])
    outer = P.mask(H, W, lambda c: rounded_rect(c, x0 - m, y0 - m, x1 - x0 + 2 * m, y1 - y0 + 2 * m, 6))
    wall = P.rgb(T["wall"]) * (1 + 0.035 * P.noise(H, W, 5, 5, 3, 2) + 0.05 * P.noise(H, W, 240, 300, 4))[..., None]
    wall *= (1 - 0.35 * P.gauss(outer, 26) * (1 - outer))[..., None]
    fr = P.rgb(T["frame"]) * (1 + 0.030 * P.noise(H, W, 6, 300, 5) + 0.015 * P.noise(H, W, 3, 3, 6, 1))[..., None]
    n = P.normals(outer * (1 - hole), (3, 8), 1.0)
    lit = np.clip(0.80 + 0.42 * (-n[1]) + (0.30 if mood != "morning" else 0.05) * n[0] * 1.0 + 0.20 * (n[2] - 0.8), 0.35, 1.3)
    fr = fr * lit[..., None]
    col = wall * (1 - outer[..., None]) + fr * outer[..., None]
    return col, 1 - hole, hole


def _sill_arr(mood, col):
    T = MOODS[mood]
    y = np.mgrid[0:H, 0:W][0].astype(np.float32)
    top = wood(H, W, T["wood"], 21)
    glow = {"evening": 0.10, "night": 0.10, "morning": 0.30}[mood]          # the wet light of the window on the wood
    top = top * (0.80 + 0.28 * np.clip((y - SILL_Y) / (SILL_EDGE - SILL_Y), 0, 1))[..., None]
    top += P.rgb(T["sky"]) * (glow * np.exp(-((y - SILL_Y) / 60) ** 2))[..., None]
    edge = wood(H, W, T["wood"], 25) * 0.74
    under = P.rgb(T["wall"]) * 0.62
    a = np.clip((y - SILL_Y + 14) / 1.5, 0, 1)[..., None]
    e = np.clip((y - SILL_EDGE) / 5, 0, 1)[..., None]
    b = np.clip((y - SILL_BOT) / 3, 0, 1)[..., None]
    s = top * (1 - e) + edge * e
    s += (0.20 * np.exp(-((y - SILL_EDGE) / 4) ** 2))[..., None] * P.rgb(T["wood"][0])       # worn, rounded front edge
    s = s * (1 - b) + under * (1 - 0.6 * np.exp(-np.clip(y - SILL_BOT, 0, None) / 26))[..., None] * b
    s *= (1 - 0.40 * np.exp(-np.clip(y - SILL_Y + 14, 0, None) / 10))[..., None]
    return col * (1 - a) + s * a


def _bulge(path, color, L, radii=(6, 18), k=1.2, tex=None, gloss=0.0, box_=None):
    """A lit, rounded thing over the whole canvas: returns (colour, alpha)."""
    m = P.mask(H, W, path)
    al = np.broadcast_to(P.rgb(color), (H, W, 3)) * (1 + (tex if tex is not None else 0))[..., None] if tex is not None \
        else np.broadcast_to(P.rgb(color), (H, W, 3)) * 1.0
    n = P.normals(m, radii, k)
    col = P.light(al, n, L)
    if gloss:
        d = np.array(L["dir"], np.float32)
        d = d / np.linalg.norm(d) + np.array([0, 0, 1])
        d /= np.linalg.norm(d)
        col += (np.clip(n[0] * d[0] + n[1] * d[1] + n[2] * d[2], 0, 1) ** 60 * gloss)[..., None] * (P.rgb(L["key"]) + P.rgb(L["sky"]))
    return col, m


def _obj_light(mood):
    T = MOODS[mood]
    return dict(T, rim=tuple(0.35 * v for v in T["rim"]))


def _books(col, a, mood):
    T, L = MOODS[mood], _obj_light(mood)
    x = 250
    _shadow(col, [lambda c: ellipse(c, x + 80, 918, 170, 16)], 9, 0.6)
    cloth = 0.05 * P.noise(H, W, 2, 2, 12, 1)
    for k, (bx, by, bw, bh) in enumerate(((x - 46, 876, 232, 38), (x - 22, 842, 196, 34))):
        q, m = _bulge(lambda c: rounded_rect(c, bx, by, bw, bh, 5), T["books"][k], L, (3, 8), 1.0, cloth)
        col, a = P.over(col, a, q, m)
        gold = P.mask(H, W, lambda c: [c.rectangle(bx + q, by + e, w, bh - 2 * e) for q, w, e in ((52, 3, 1), (59, 1.5, 1), (76, 44, 14), (137, 1.5, 1), (142, 3, 1))])
        col, a = P.over(col, a, P.light(np.broadcast_to(P.rgb("#e8bf6a"), (H, W, 3)) * 1.0, P.normals(m, (3, 8), 1.0), L), gold * 0.7)
        col = col * (1 - 0.35 * P.gauss(P.mask(H, W, lambda c: c.rectangle(bx, by + bh - 4, bw, 5)), 2) * m)[..., None]
    return col, a


def _mug(col, a, mood):
    T, L = MOODS[mood], _obj_light(mood)
    mx, my = MUG
    _shadow(col, [lambda c: ellipse(c, mx - 8, my + 36, 74, 12)], 8, 0.65)

    def handle(c):
        c.save()
        c.arc(mx - 47, my - 12, 30, math.pi - 1.35, math.pi + 1.35)
        c.arc_negative(mx - 45, my - 12, 16, math.pi + 1.35, math.pi - 1.35)
        c.close_path()
        c.restore()

    def cup(c):
        c.move_to(mx - 53, my - 58)
        c.curve_to(mx - 54, my + 4, mx - 46, my + 36, mx - 24, my + 39)
        c.line_to(mx + 24, my + 39)
        c.curve_to(mx + 46, my + 36, mx + 54, my + 4, mx + 53, my - 58)
        c.close_path()
    speck = (P.noise(H, W, 2, 2, 14, 1) > 1.25) * -0.22
    col, a = P.over(col, a, *_bulge(handle, T["mug"], L, (3, 6), 1.5, speck, 0.5))
    col, a = P.over(col, a, *_bulge(cup, T["mug"], L, (7, 24, 40), 1.1, speck, 0.7))
    rim = P.mask(H, W, lambda c: ellipse(c, mx, my - 58, 53, 11.5))
    inn = P.mask(H, W, lambda c: ellipse(c, mx, my - 57, 48, 9))
    flat = (np.zeros((H, W)), -0.4 * np.ones((H, W)), 0.9 * np.ones((H, W)))
    col, a = P.over(col, a, P.light(np.broadcast_to(P.rgb(T["mug"]) * 1.12, (H, W, 3)), flat, L), rim)
    x = np.mgrid[0:H, 0:W][1]
    tea = P.light(np.broadcast_to(P.rgb("#8f5a30"), (H, W, 3)) * (0.55 + 0.6 * np.clip((x - mx + 50) / 100, 0, 1))[..., None], flat, L)
    return P.over(col, a, tea, inn)


def _knit(col, a, mood):
    """A chunky hand-knitted blanket: a soft pad on the sill, one corner hanging over the edge."""
    T, L = MOODS[mood], _obj_light(mood)
    cx, cy = CAT[0] - 10, CAT[1]
    pts = [(-500, -18), (-420, -46), (-200, -58), (60, -60), (300, -54), (440, -38), (492, -6), (486, 40), (480, 104), (440, 118), (330, 108), (200, 120), (60, 109), (-80, 121), (-220, 109),
           (-350, 120), (-452, 112), (-482, 96), (-486, 36), (-498, 8)]
    path = lambda c: smooth_path(c, [(cx + x, cy + y) for x, y in pts], closed=True)
    _shadow(col, [path], 13, 0.62, -5, 9)
    m = P.mask(H, W, path)
    s, c = new_surface(W, H)                      # height of the stitches: light = high
    c.set_source_rgb(0.30, 0.30, 0.30)
    c.paint()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    sw, sh = 17.0, 13.0
    for row in range(-8, 16):
        for k in range(-32, 33):
            drape = 1 if row * sh + 0 > 36 else 0
            x = cx + k * sw
            y = cy + row * sh + 5 * math.sin(k * 0.21 + 1) * (1 - drape)
            for sd in (-1, 1):
                for w_, v in ((9.6, 0.52), (6.6, 0.78), (3.2, 1.0)):
                    c.move_to(x + sd * 6.0, y - 7.0)
                    c.line_to(x + sd * 1.6, y + 4.5)
                    c.set_source_rgb(v, v, v)
                    c.set_line_width(w_)
                    c.stroke()
    ht = P.gauss(P.array(s)[0][..., 0], 1.2)
    y = np.mgrid[0:H, 0:W][0].astype(np.float32)
    x = np.mgrid[0:H, 0:W][1].astype(np.float32)
    fold = np.where(y > cy + 36, 1.0, 0.0)
    hang = np.clip((y - cy - 34) / 60, 0, 1)
    waves = np.sin((x - cx) / 23 + 1.2 * np.sin((x - cx) / 90)) * hang
    al = P.rgb(T["knit"]) * (0.50 + 0.62 * ht + 0.05 * P.noise(H, W, 3, 3, 17, 1))[..., None]
    n = P.normals(m, (8, 22), 1.0, ht * 6.5 + P.noise(H, W, 60, 110, 18) * 4 + waves * 3)
    q = P.light(al, n, L)
    q *= (1 + 0.07 * waves)[..., None]
    q *= (1 - 0.30 * P.gauss(fold, 5) * np.clip((y - cy - 30) / 100, 0.3, 1))[..., None]
    q *= (1 + 0.25 * np.exp(-((y - SILL_EDGE - 2) / 9) ** 2))[..., None]                     # light catches the bend over the edge
    body = P.gauss(P.mask(H, W, lambda c: ellipse(c, CAT[0] - 10, CAT[1] - 8, 385, 24)), 11)     # Mochi's shadow on it
    q *= (1 - 0.66 * body)[..., None]
    # a fluffy edge instead of a cut one
    fl, fa = P.hairs(np.clip(q, 0, 1), m, lambda px, py: np.arctan2(py - cy - 30, px - cx) + 0.0, 5000, (4, 10), (0.7, 1.3), 19, 0.06, 1.2, 0.5)
    return P.over(col, a, fl, fa)


def _curtains(mood):
    """Two curtains gathered by a tie, as one layer. Folds are a wave across the cloth, lit from the side."""
    T, L = MOODS[mood], _obj_light(mood)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    out, oa = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32)
    tie = 610.0
    for side in (-1, 1):
        u_x = x if side < 0 else W - 1 - x
        up = np.clip((tie - y) / tie, 0, 1)
        dn = np.clip((y - tie) / (H - tie), 0, 1)
        wd = np.where(y < tie, 150 + 196 * up ** 0.62 * (0.35 + 0.65 * up ** 0.5), 150 + 92 * (1 - (1 - dn) ** 2.2))
        u = u_x / wd
        a = np.clip((1 - u) * wd / 1.6, 0, 1)
        warp = u + 0.030 * P.noise(H, W, 400, 120, 50 + side) + 0.012 * np.sin(y / 95)
        ph = warp * TAU * 6.2
        hgt = np.sin(ph) + 0.42 * np.sin(ph * 2.13 + 1.1) + 0.2 * np.sin(ph * 3.7 + y / 260)
        slope = np.cos(ph) + 0.9 * np.cos(ph * 2.13 + 1.1) * 0.42 + 0.2 * np.cos(ph * 3.7 + y / 260)
        pinch = np.exp(-((y - tie) / 70) ** 2)
        hgt = hgt * (1 + 0.6 * pinch)
        s = slope * (1 if side < 0 else -1)                       # which side of the fold faces +x
        key = np.array(L["dir"], np.float32)
        lam = np.clip(0.46 - 0.30 * s * key[0] + 0.20 * hgt, 0.04, 1.15)
        weave = 1 + 0.03 * P.noise(H, W, 1.5, 1.5, 52, 1) + 0.03 * P.noise(H, W, 300, 2.2, 53, 1)
        base = P.rgb(T["curtain"])
        if T["sheer"]:
            e = 0.84 + 0.26 * lam[..., None]
            col = base * e * (0.90 + 0.14 * np.clip(u, 0, 1))[..., None]
            a = a * np.clip(0.80 + 0.14 * (1 - hgt * 0.5) + 0.5 * pinch, 0, 0.97)
        else:
            col = base * (P.rgb(L["amb"]) * 0.9 + P.rgb(L["sky"]) * 0.35 + P.rgb(L["key"]) * 1.15 * lam[..., None])
            col = col * (0.62 + 0.40 * np.clip(hgt * 0.4 + 0.6, 0, 1))[..., None]
        col = col * weave[..., None]
        col *= (1 - 0.35 * np.exp(-np.abs(y - tie) / 26))[..., None] if not T["sheer"] else (1 - 0.12 * np.exp(-np.abs(y - tie) / 26))[..., None]
        out, oa = P.over(out, oa, col, a)
        # the tie: a soft rope band
        ox = (lambda v: v) if side < 0 else (lambda v: W - v)
        pts = [(ox(-20), tie - 34), (ox(70), tie - 20), (ox(140), tie - 22), (ox(164), tie - 2), (ox(150), tie + 18), (ox(70), tie + 24), (ox(-20), tie + 8)]
        tcol = {"evening": "#d8b070", "night": "#c99b46", "morning": "#d9c3a0"}[mood]
        q, m = _bulge(lambda c: smooth_path(c, pts, closed=True), tcol, L, (5, 12), 1.3, 0.16 * np.sin((x * (1 if side < 0 else -1) + y * 1.2) / 3.2))
        out, oa = P.over(out, oa, q, m)
    return out, oa


def _lamp(col, a, mood):
    """Evening: a ceramic table lamp with a linen shade."""
    L = _obj_light(mood)
    lx, base = 1600, 886
    _shadow(col, [lambda c: ellipse(c, lx - 4, base + 12, 100, 15)], 9, 0.55)
    foot = lambda c: ellipse(c, lx, base, 60, 15)

    def stem(c):
        c.move_to(lx - 34, base - 2)
        c.curve_to(lx - 86, base - 46, lx - 70, base - 118, lx - 16, base - 142)
        c.line_to(lx - 10, base - 184)
        c.line_to(lx + 10, base - 184)
        c.line_to(lx + 16, base - 142)
        c.curve_to(lx + 70, base - 118, lx + 86, base - 46, lx + 34, base - 2)
        c.close_path()
    glaze = 0.10 * P.noise(H, W, 40, 60, 70) + (P.noise(H, W, 2, 2, 71, 1) > 1.3) * -0.15
    L2 = dict(L, dir=(-0.1, -0.85, 0.5), key=(.52, .35, .20))
    col, a = P.over(col, a, *_bulge(foot, "#7c5a3c", L2, (4, 8), 1.2))
    col, a = P.over(col, a, *_bulge(stem, "#6f9a8e", L2, (8, 26, 46), 1.1, glaze, 0.55))
    cx, cy = MOODS[mood]["lamp"]

    def shade(c):
        c.move_to(cx - 88, cy - 104)
        c.curve_to(cx - 40, cy - 112, cx + 40, cy - 112, cx + 88, cy - 104)
        c.curve_to(cx + 106, cy - 20, cx + 128, cy + 30, cx + 146, cy + 84)
        c.curve_to(cx + 66, cy + 104, cx - 66, cy + 104, cx - 146, cy + 84)
        c.curve_to(cx - 128, cy + 30, cx - 106, cy - 20, cx - 88, cy - 104)
        c.close_path()
    m = P.mask(H, W, shade)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.hypot((x - cx) / 1.05, (y - cy - 26) / 0.9)
    b = np.clip(1.06 - d / 235, 0, 1)
    lin_ = 1 + 0.035 * P.noise(H, W, 1.4, 60, 72, 1) + 0.035 * P.noise(H, W, 60, 1.4, 73, 1)
    q = (P.rgb("#c9763a") * (1 - b[..., None]) + P.rgb("#ffe9bd") * b[..., None]) * lin_[..., None]
    q *= (1 - 0.30 * np.exp(-np.abs(y - (cy + 88)) / 5) - 0.25 * np.exp(-np.abs(y - (cy - 104)) / 5))[..., None]
    return P.over(col, a, q, m)


CANDLES = ((1512, 880, 27, 150), (1612, 900, 30, 92))      # x, foot, half width, height


def _candles(col, a, mood):
    """Night: two pillar candles with melted wax, each on a small brass plate."""
    L = _obj_light(mood)
    y = np.mgrid[0:H, 0:W][0].astype(np.float32)
    for n, (cx, cy, r, h) in enumerate(CANDLES):
        _shadow(col, [lambda c: ellipse(c, cx, cy + 12, r + 34, 12)], 8, 0.65)
        brass = dict(L, key=(1.0, .66, .34))
        col, a = P.over(col, a, *_bulge(lambda c: ellipse(c, cx, cy + 6, r + 27, 13), "#b98a3e", brass, (2, 5), 1.6, None, 0.5))
        col, a = P.over(col, a, *_bulge(lambda c: ellipse(c, cx, cy + 3, r + 20, 8.5), "#7d5a28", brass, (3, 6), -0.8))
        g = rng(90 + n)

        def body(c):
            c.move_to(cx - r, cy - h)
            c.line_to(cx - r, cy - 3)
            c.curve_to(cx - r, cy + 8, cx + r, cy + 8, cx + r, cy - 3)
            c.line_to(cx + r, cy - h)
            c.curve_to(cx + r * 0.5, cy - h + 8, cx - r * 0.5, cy - h + 8, cx - r, cy - h)
            c.close_path()
        drips = [(cx + r * q, g.uniform(0.18, 0.52) * h, g.uniform(4.0, 6.0)) for q in (-0.86, -0.42, 0.30, 0.80)]
        runs = [lambda c, d=d: rounded_rect(c, d[0] - d[2], cy - h - 3, 2 * d[2], d[1], d[2]) for d in drips]
        rim = lambda c: ellipse(c, cx, cy - h, r + 2.5, 8.5)
        wax = dict(L, key=(.36, .25, .14))
        glow = np.clip(1 - (y - cy + h) / (h * 0.80), 0, 1)[..., None] ** 1.5
        for path, k in ((body, 1.1), (lambda c: [(f(c), c.fill()) for f in runs] and rim(c), 1.5)):
            q, m = _bulge(path, "#efe0c4", wax, (3, 9), k)
            col, a = P.over(col, a, q * 0.80 + np.array([1.0, 0.60, 0.26]) * glow * 0.70, m)
        pool = P.mask(H, W, lambda c: ellipse(c, cx, cy - h, r - 4, 5.2))
        col, a = P.over(col, a, np.broadcast_to(np.array([1.0, 0.84, 0.55], np.float32), (H, W, 3)), pool)
    return col, a


def _vase(col, a, mood):
    """Morning: garden flowers in a small jug."""
    L = _obj_light(mood)
    vx, vy = 1584, 896
    _shadow(col, [lambda c: ellipse(c, vx - 4, vy + 4, 88, 14)], 9, 0.45)
    s, c = new_surface(W, H)
    r = rng(44)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    heads = []
    for k in range(15):
        u = k / 14
        ang = lerp(-2.45, -0.70, u) + r.uniform(-0.06, 0.06)
        q = r.uniform(120, 235) * (0.72 + 0.42 * math.sin(math.pi * u))
        x1, y1 = vx + math.cos(ang) * q * 0.95, vy - 138 + math.sin(ang) * q
        c.move_to(vx + lerp(-18, 18, u), vy - 120)
        c.curve_to(vx + lerp(-18, 18, u), vy - 190, lerp(vx, x1, 0.7), lerp(vy - 138, y1, 0.6), x1, y1)
        c.set_source_rgba(*hexc(r.choice(("#6d8d62", "#5b7c57", "#83a074"))))
        c.set_line_width(3.2)
        c.stroke()
        for _ in range(3):                         # leaves
            f = r.uniform(0.25, 0.8)
            lx, ly = lerp(vx, x1, f), lerp(vy - 138, y1, f)
            c.save()
            c.translate(lx, ly)
            c.rotate(ang + r.choice((-1, 1)) * r.uniform(0.5, 1.0))
            w = r.uniform(26, 46)
            c.move_to(0, 0)
            c.curve_to(w * 0.3, -w * 0.26, w * 0.8, -w * 0.18, w, 0)
            c.curve_to(w * 0.8, w * 0.18, w * 0.3, w * 0.26, 0, 0)
            lin(c, 0, -w * 0.25, 0, w * 0.25, [(0, "#a5bf90"), (1, "#5d7f58")])
            c.fill()
            c.restore()
        heads.append((x1, y1, r.uniform(22, 36), k))
    r.shuffle(heads)
    for x1, y1, q, k in heads:
        pal = r.choice((("#f7dcd8", "#dd8f97"), ("#fff6ee", "#e6cfc0"), ("#f6c9bf", "#cf7a78"), ("#fbeec9", "#e2bc72")))
        for ring, (n, rr) in enumerate(((9, 1.0), (8, 0.74), (6, 0.46))):       # petals, outside in
            for j in range(n):
                an = j / n * TAU + ring * 0.4 + k
                px, py = x1 + math.cos(an) * q * rr * 0.55, y1 + math.sin(an) * q * rr * 0.48
                pr = q * 0.50 * (0.7 + 0.3 * rr)
                rad(c, x1 + (px - x1) * 1.5, y1 + (py - y1) * 1.5, pr * 1.5, [(0, pal[0]), (1, pal[1])])
                ellipse(c, px, py, pr, pr * 0.74, an)
                c.fill()
        c.arc(x1, y1, q * 0.17, 0, TAU)
        c.set_source_rgba(*hexc("#d8a24a"))
        c.fill()
    q, m = P.array(s)
    pm = P.gauss(np.dstack([q * m[..., None], m]), 1)                # a touch of softness: no cut-out edges
    q, m = pm[..., :3] / np.maximum(pm[..., 3:], 1e-3), pm[..., 3]
    n = P.normals(m, (3, 7), 0.5)
    col, a = P.over(col, a, q * (0.74 + 0.30 * np.clip(-n[1] + 0.4, 0, 1))[..., None], m)

    def jug(c):
        c.move_to(vx - 36, vy - 142)
        c.curve_to(vx - 30, vy - 112, vx - 74, vy - 88, vx - 70, vy - 44)
        c.curve_to(vx - 68, vy - 6, vx - 38, vy + 6, vx, vy + 6)
        c.curve_to(vx + 38, vy + 6, vx + 68, vy - 6, vx + 70, vy - 44)
        c.curve_to(vx + 74, vy - 88, vx + 30, vy - 112, vx + 36, vy - 142)
        c.curve_to(vx + 12, vy - 134, vx - 12, vy - 134, vx - 36, vy - 142)
        c.close_path()
    glaze = 0.05 * P.noise(H, W, 40, 60, 70) + (P.noise(H, W, 2, 2, 71, 1) > 1.3) * -0.14
    return P.over(col, a, *_bulge(jug, "#aebfc4", L, (8, 24, 44), 1.1, glaze, 0.6))


MUG = (452, 884)


def inside(mood):
    def build():
        light = room_light(mood)
        col, a, hole = _frame_arr(mood)
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        col = _sill_arr(mood, col)
        a = np.maximum(a, np.clip((y - SILL_Y + 14) / 1.5, 0, 1))
        # curtains throw a soft shadow on the frame and the sill
        _, ca = curtains_arr(mood)
        if not MOODS[mood]["sheer"]:
            col *= (1 - 0.45 * P.gauss(ca, 26))[..., None]
        col = col * light
        for f in (_books, _knit):
            col, a = f(col, a, mood)
        col, a = _mug(col, a, mood)
        f = {"evening": _lamp, "night": _candles, "morning": _vase}[mood]
        col, a = f(col, a, mood)
        return P.surface(col, a)
    return layer(f"{mood}_inside", build)


def curtains_arr(mood):
    return mem(("curt", mood), lambda: _curtains(mood))


def curtains(mood):
    return layer(f"{mood}_curtains", lambda: P.surface(*curtains_arr(mood), dither=False))


# ================================================================ things that glow
def glow(c, x, y, r, col, a):
    c.save()
    c.set_operator(cairo.OPERATOR_ADD)
    rad(c, x, y, r, [(0, (*col, a)), (0.12, (*col, a * 0.62)), (0.35, (*col, a * 0.22)), (0.65, (*col, a * 0.06)), (1, (*col, 0))])
    c.rectangle(x - r, y - r, 2 * r, 2 * r)
    c.fill()
    c.restore()


def fairy(c, t, mood):
    """A string of small lights along the top of the window (evening), each with its own slow breath."""
    x0, x1 = 250, 1670
    n = 34
    pts = []
    for i in range(n + 1):
        u = i / n
        sag = 26 + 46 * abs(math.sin(u * math.pi * 3))
        pts.append((lerp(x0, x1, u), 30 + sag))
    smooth_path(c, pts)
    c.set_source_rgba(0.14, 0.13, 0.12, 0.75)
    c.set_line_width(1.8)
    c.stroke()
    for i, (x, y) in enumerate(pts):
        a = 0.74 + 0.16 * math.sin(t * 0.43 + i * 2.1) + 0.10 * math.sin(t * 0.71 + i * 4.7)
        glow(c, x, y + 8, 46, (1.0, 0.70, 0.34), 0.42 * a)
        rad(c, x, y + 8, 5.5, [(0, (1, 0.97, 0.86, 1)), (0.6, (1, 0.86, 0.56, 1)), (1, (1, 0.76, 0.40, 0))])
        c.arc(x, y + 8, 5.5, 0, TAU)
        c.fill()


def flames(c, t):
    for k, (cx, cy, r, h) in enumerate(CANDLES):
        fl = 0.5 * math.sin(t * 2.3 + k * 2) + 0.3 * math.sin(t * 3.9 + k) + 0.2 * math.sin(t * 6.1 + k * 5)
        hh, sway = 34 + 2.2 * fl, 1.6 * math.sin(t * 1.3 + k * 3) + 0.8 * fl
        y = cy - h
        c.move_to(cx, y + 2)
        c.line_to(cx, y - 8)
        c.set_source_rgba(0.16, 0.10, 0.07, 1)
        c.set_line_width(2.4)
        c.stroke()
        glow(c, cx, y - 20, 210, (1.0, 0.58, 0.24), 0.34 + 0.02 * fl)
        c.move_to(cx, y - 3)
        c.curve_to(cx - 10, y - 10, cx - 7 + sway * 0.4, y - hh * 0.66, cx + sway, y - 4 - hh)
        c.curve_to(cx + 7 + sway * 0.4, y - hh * 0.66, cx + 10, y - 10, cx, y - 3)
        lin(c, 0, y - 4 - hh, 0, y - 3, [(0, (1, 0.72, 0.30, 0.75)), (0.45, (1, 0.90, 0.60, 1)), (0.8, (1, 0.95, 0.80, 1)), (1, (0.55, 0.62, 1, 0.55))])
        c.fill()


def steam(c, t, x0, y0, a0):
    """Two thin ribbons that curl and thin out as they rise."""
    for k in range(2):
        n = 26
        for i in range(n):
            u = i / n
            y = y0 - 8 - 190 * u
            x = x0 + (k * 22 - 11) + (5 + 26 * u) * math.sin(u * 4.6 - t * 0.55 + k * 2.4) + 9 * u * math.sin(u * 9 - t * 0.9 + k)
            r = 9 + 25 * u
            a = a0 * math.sin(math.pi * min(1, u * 1.02 + 0.03)) ** 1.2 * (0.8 + 0.2 * math.sin(t * 0.4 + k * 2 + u * 3))
            rad(c, x, y, r, [(0, (1, 0.98, 0.95, a)), (1, (1, 0.98, 0.95, 0))])
            c.arc(x, y, r, 0, TAU)
            c.fill()


def finish(mood):
    """Vignette."""
    k = {"evening": 0.46, "night": 0.55, "morning": 0.16}[mood]

    def build():
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.hypot((x - W / 2) / (W * 0.60), (y - H * 0.50) / (H * 0.70))
        a = np.clip((d - 0.55) / 0.75, 0, 1) ** 1.7 * k
        return P.surface(np.zeros((H, W, 3), np.float32) + np.array([0.04, 0.03, 0.06]), a, dither=False)
    return layer(f"{mood}_vig", build)


def cat_parts(mood):
    L = MOODS[mood]
    return {k: layer(f"{mood}_cat_{k}", lambda k=k: mem(("cat", mood), lambda: M.parts(L))[k])
            for k in ("body", "head", "ear0", "ear1", "paws", "tail0")}


def cat_tail(mood, i):
    return layer(f"{mood}_tail_{i:02d}", lambda: M.tail(MOODS[mood], i))


# ================================================================ one frame
def moments(t, every, seed, before=8.0, first=None):
    """Start times near t of something that happens about once in `every` seconds, never evenly spaced."""
    k = math.floor(t / every)
    out = [(j + 0.12 + 0.76 * h01(seed, 60, j)) * every for j in range(max(0, k - 1), k + 1)]
    if first is not None and t < first + 60:
        out = [first] + [q for q in out if q > first + 30]
    return [q for q in out if -1 < t - q < before]


def city_life(c, t):
    """Night: far windows that go on and off over minutes, and now and then a car passing down the street."""
    for i in range(14):
        per = 240 + 420 * h01(i, 70)
        a = ease(0.5 + 2.2 * math.sin(TAU * (t / per + h01(i, 71)))) * (0.22 + 0.26 * h01(i, 72))
        x, y, r = 230 + 1460 * h01(i, 73), 320 + 260 * h01(i, 74), 11 + 18 * h01(i, 75)
        col = hexc(("#ffc46e", "#ffe0ad", "#8fb7ee", "#ffb35a")[i % 4])[:3]
        if a > 0.01:
            rad(c, x, y, r, [(0, (*col, a * 0.62)), (0.80, (*col, a * 0.75)), (0.92, (*col, a)), (1, (*col, 0))])
            c.arc(x, y, r, 0, TAU)
            c.fill()
    for t0 in moments(t, 95, 5, 26, first=20):
        u = (t - t0) / 22
        if not 0 < u < 1:
            continue
        away = h01(int(t0), 76) < 0.5                      # red lights going one way, white ones coming the other
        x = lerp(130, 1790, u) if away else lerp(1790, 130, u)
        col = (1.0, 0.36, 0.28) if away else (1.0, 0.92, 0.74)
        for dx in (-17, 17):
            rad(c, x + dx, 742, 21, [(0, (*col, 0.34)), (0.8, (*col, 0.42)), (0.92, (*col, 0.54)), (1, (*col, 0))])
            c.arc(x + dx, 742, 21, 0, TAU)
            c.fill()


def frame(c, t, mood):
    T, g = MOODS[mood], GLASS[mood]
    clear, misty, tiny = views(mood)
    c.save()
    c.rectangle(g[0], g[1], g[2] - g[0], g[3] - g[1])
    c.clip()
    blit(c, misty, 0, 0)
    if mood != "night":                            # the branch stirs in the wind
        c.save()
        c.translate(g[2] + 20, 10)
        c.rotate(0.013 * math.sin(t * 0.62) + 0.009 * math.sin(t * 1.13 + 2))
        blit(c, branch(mood), -820, -10, 0.80)
        c.restore()
    else:
        city_life(c, t)
    falling_rain(c, t, g, T["rain"])
    rs = runners(t, g)
    c.push_group()                                 # clear tracks wiped in the mist
    c.set_line_cap(cairo.LINE_CAP_BUTT)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    for r in rs:
        r.track(c)
    tr = c.pop_group()
    c.set_source_surface(clear, 0, 0)
    c.mask(tr)
    beads(c, tiny, t, g)
    for r in rs:
        r.water(c, tiny)
    if mood == "evening":                          # the lamp mirrored in the dark glass
        glow(c, 420, 330, 230, (1.0, 0.72, 0.40), 0.16)
    elif mood == "night":
        for x, a in ((1512, 0.20), (1612, 0.16)):
            glow(c, x, 640, 130, (1.0, 0.62, 0.30), a)
    c.restore()

    blit(c, inside(mood), 0, 0)
    if mood == "evening":
        fairy(c, t, mood)
    steam(c, t, MUG[0], MUG[1] - 62, {"evening": 0.055, "night": 0.045, "morning": 0.075}[mood])
    br = math.sin(TAU * t / 5.0)
    br = br - 0.18 * math.cos(2 * TAU * t / 5.0)      # in a little quicker than out
    ears = [0.0, 0.0]                                 # an ear twitches, often twice
    for t0 in moments(t, 48, 1, first=6):
        i = int(h01(int(t0), 61) < 0.4)
        ears[i] += 0.9 * M.twitch(t, t0) + (0.7 * M.twitch(t, t0 + 0.6) if h01(int(t0), 62) < 0.6 else 0)
    k = max([0.0] + [M.flick(t, t0) * (0.6 + 0.4 * h01(int(t0), 63)) for t0 in moments(t, 110, 2, first=12)])
    sigh = max([0.0] + [ease((t - t0) / 2.2) * (1 - ease((t - t0 - 2.8) / 3.4)) for t0 in moments(t, 400, 3, 10, first=90)])
    img = cat_tail(mood, round(k * (M.TAIL_N - 1))) if k > 0.02 else None
    M.draw(c, cat_parts(mood), T, *CAT, t=t, breathe=br * (1 - 0.6 * sigh) + 1.5 * sigh, ears=ears, tail_img=img, nudge=0.55 * sigh)
    if mood == "night":
        flames(c, t)
    blit(c, curtains(mood), 0, 0)
    if mood == "evening":
        f = 1 + 0.02 * math.sin(t * 0.5) + 0.012 * math.sin(t * 1.27 + 1)
        glow(c, T["lamp"][0], T["lamp"][1] + 20, 760, (1.0, 0.62, 0.30), 0.30 * f)
    blit(c, finish(mood), 0, 0)


# ================================================================ output
def warm_up(mood):
    """Paint and store every layer once, before the workers start."""
    s, c = new_surface(W, H)
    for i in range(M.TAIL_N):
        cat_tail(mood, i)
    frame(c, 11.0, mood)


STEP = 20 * FPS
FADE = 6.0                                            # seconds to dark at the very end


def _chunk(job):
    i0, i1, out, total, mood = job
    if os.path.exists(out):
        return out
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    tmp = out + ".part"
    p = subprocess.Popen([ffmpeg_exe(), "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-threads", "2", "-pix_fmt", "yuv420p",
                          "-f", "mp4", tmp], stdin=subprocess.PIPE)
    for i in range(i0, i1):
        c = cairo.Context(s)
        frame(c, i / FPS, mood)
        f = ease(prog(i, total - FADE * FPS, total - 1))
        if f > 0:
            c.set_source_rgba(0.04, 0.04, 0.06, f)
            c.paint()
        s.flush()
        p.stdin.write(bytes(s.get_data()))
    p.stdin.close()
    if p.wait():
        raise RuntimeError(f"ffmpeg failed on {out}")
    os.replace(tmp, out)
    return out


def video(out, mood, dur, wav, workers=12):
    warm_up(mood)
    total = int(dur * FPS)
    d = (Path(".cache/calm") / mem("hash", _hash) / f"render_{mood}_{total}").resolve()
    d.mkdir(parents=True, exist_ok=True)
    jobs = [(a, min(total, a + STEP), str(d / f"{a:07d}.mp4"), total, mood) for a in range(0, total, STEP)]
    t0, parts = time.time(), []
    with ProcessPoolExecutor(workers) as ex:
        for n, p in enumerate(ex.map(_chunk, jobs), 1):
            parts.append(p)
            if n % 15 == 0 or n == len(jobs):
                print(f"{n}/{len(jobs)} pieces, {(time.time() - t0) / 60:.0f} min", flush=True)
    lst = d / "list.txt"
    lst.write_text("".join("file '" + p.replace("\\", "/") + "'\n" for p in parts))
    subprocess.run([ffmpeg_exe(), "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-t", str(dur), "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out], check=True)
    return out


if __name__ == "__main__":
    if sys.argv[1] == "still":
        for tt in sys.argv[4:]:
            s_, c_ = new_surface(W, H)
            frame(c_, float(tt), sys.argv[3])
            s_.write_to_png(sys.argv[2].replace(".png", f"_{sys.argv[3]}_{float(tt):07.1f}.png"))
    else:
        print(video(sys.argv[2], sys.argv[3], float(sys.argv[4]), sys.argv[5], *map(int, sys.argv[6:7])))
