"""CALM 1: "Rainy window with Mochi" - a long, wide-screen, wordless video for studying and sleeping (1920x1080).

Mochi sleeps on a windowsill on a rainy evening. Now and then something tiny happens: an ant walks past, a snail
climbs the window frame outside. No narration, no captions.

Every frame is a pure function of time (`frame(c, t)`), so any stretch can be rendered on its own, in parallel, and
nothing has to repeat: drops, falling rain and lights are scheduled from hashes of their slot and cycle number.

    python -m calm.rain_window still out.png 12.0 [more times]
    python -m calm.rain_window audio out.wav 60
    python -m calm.rain_window sample out.mp4 [seconds]
"""
import math
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor

import cairo
import numpy as np
from PIL import Image, ImageFilter

from calm import rain_sound
from characters import button, mochi, peanut
from engine import style
from engine.audio import mix as amix
from engine.audio.common import SR, ffmpeg_exe
from engine.core import FPS, TAU, Palette, clamp, ease, ellipse, hexc, lerp, new_surface, prog, rng, rounded_rect, smooth_path

W, H = 1920, 1080
ST = style.get("illustrated")
GLASS = (250, 56, 1670, 786)          # x0, y0, x1, y1 of the whole window opening
BARS = (592, 1328)                    # centre x of the two upright bars: three panes, the wide one behind Mochi
BAR_W = 26
SILL_Y, SILL_EDGE, SILL_BOT = 800, 958, 1008
MOCHI = (930, 884, 1.42)
LAMP = (1545, 846)                    # foot of the lamp on the sill
LAMP_C = (1545, 596)                  # middle of its shade
MUG = (470, 888)
_c = {}


def cached(key, fn):
    if key not in _c:
        _c[key] = fn()
    return _c[key]


def h01(*k):
    """Stable pseudo-random 0..1 from integers."""
    x = 2166136261
    for v in k:
        x = ((x ^ (int(v) & 0xFFFFFFFF)) * 16777619) & 0xFFFFFFFF
        x ^= x >> 13
        x = (x * 0x5BD1E995) & 0xFFFFFFFF
        x ^= x >> 15
    return x / 4294967296.0


# ---------------------------------------------------------------- surfaces
def pixels(s):
    s.flush()
    return np.ndarray((s.get_height(), s.get_width(), 4), np.uint8, s.get_data(), strides=(s.get_stride(), 4, 1))


def blur(surf, r):
    a = pixels(surf)
    out = cairo.ImageSurface(cairo.FORMAT_ARGB32, surf.get_width(), surf.get_height())
    b = pixels(out)
    for i in range(4):
        b[..., i] = np.asarray(Image.fromarray(a[..., i].copy()).filter(ImageFilter.GaussianBlur(r)))
    out.mark_dirty()
    return out


def lin(c, x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for o, col in stops:
        g.add_color_stop_rgba(o, *(hexc(col) if isinstance(col, str) else col))
    c.set_source(g)


def rad(c, x, y, r, stops):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    for o, col in stops:
        g.add_color_stop_rgba(o, *(hexc(col) if isinstance(col, str) else col))
    c.set_source(g)


def glow_sprite(col, r):
    def build():
        s, c = new_surface(2 * r, 2 * r)
        rad(c, r, r, r, [(0, (*col[:3], 1.0)), (0.12, (*col[:3], 0.62)), (0.4, (*col[:3], 0.18)), (1, (*col[:3], 0))])
        c.paint()
        return s
    return cached(("glow", col, r), build)


def blit(c, s, x, y, a=1.0):
    c.set_source_surface(s, x, y)
    c.paint_with_alpha(a)


# ---------------------------------------------------------------- outside: a garden at dusk, out of focus
def garden():
    def build():
        s, c = new_surface(W, H)
        r = rng(4)
        lin(c, 0, 0, 0, 800, [(0, "#3d5570"), (0.45, "#6d8794"), (0.72, "#8d9d98"), (1, "#53685f")])
        c.paint()
        for y, col, n, size in ((470, "#5d7a80", 26, (70, 130)), (560, "#456468", 24, (80, 160)),
                                (690, "#2f4c4b", 30, (70, 150))):
            for _ in range(n):
                q = r.uniform(*size)
                ellipse(c, r.uniform(150, 1770), y + r.uniform(-50, 60) + q * 0.4, q, q * r.uniform(0.7, 1.15))
                k = r.uniform(-0.04, 0.05)
                b = hexc(col)
                c.set_source_rgba(b[0] + k, b[1] + k, b[2] + k, 0.85)
                c.fill()
            c.rectangle(0, y + 70, W, 700)
            c.set_source_rgba(*hexc(col))
            c.fill()
            if y == 560:                 # a little house far away with its lights on
                for k, p in enumerate(((690, 452), (722, 390), (862, 390), (862, 356), (886, 356), (886, 390), (900, 390),
                                           (934, 452), (934, 570), (690, 570))):
                    (c.line_to if k else c.move_to)(*p)
                c.close_path()
                c.set_source_rgba(*hexc("#3b4b5a"))
                c.fill()
                c.rectangle(836, 470, 58, 44)
                c.set_source_rgba(*hexc("#ffd48a"))
                c.fill()
        s = blur(s, 9)
        c = cairo.Context(s)
        for _ in range(26):              # out-of-focus lights, mostly low
            x, y, q = r.uniform(270, 1650), r.uniform(330, 720), r.uniform(9, 26)
            col = r.choice(("#ffcf86", "#ffb56b", "#ffe3b0", "#bfe0d8"))
            c.arc(x, y, q, 0, TAU)
            c.set_source_rgba(*hexc(col)[:3], r.uniform(0.10, 0.28))
            c.fill_preserve()
            c.set_source_rgba(*hexc(col)[:3], 0.16)
            c.set_line_width(2)
            c.stroke()
        return blur(s, 2.2)
    return cached("garden", build)


def branch():
    """A leafy branch just outside the window, soft. It hangs from its top right corner."""
    def build():
        s, c = new_surface(760, 460)
        r = rng(12)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for x0, y0, x1, y1, x2, y2, n in ((760, 10, 480, 60, 190, 210, 15), (600, 30, 440, 180, 400, 350, 10),
                                          (760, 60, 640, 170, 560, 300, 9)):
            c.move_to(x0, y0)
            c.curve_to(x1, y1, x1, y1, x2, y2)
            c.set_source_rgba(*hexc("#2b3a33"))
            c.set_line_width(7)
            c.stroke()
            for i in range(n):
                u = (i + 1) / n
                x = (1 - u) ** 2 * x0 + 2 * u * (1 - u) * x1 + u * u * x2
                y = (1 - u) ** 2 * y0 + 2 * u * (1 - u) * y1 + u * u * y2
                L = r.uniform(46, 74)
                c.save()
                c.translate(x, y)
                c.rotate(r.uniform(0.5, 2.6))
                c.move_to(0, 0)
                c.curve_to(L * 0.3, -L * 0.34, L * 0.8, -L * 0.22, L, 0)
                c.curve_to(L * 0.8, L * 0.22, L * 0.3, L * 0.34, 0, 0)
                c.set_source_rgba(*hexc(r.choice(("#35524a", "#3f6152", "#2d4742", "#4b6e58"))))
                c.fill()
                c.restore()
        return blur(s, 3.2)
    return cached("branch", build)


def falling_rain(c, t):
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(130):
        near = i % 3 == 0
        sp = (1500 if near else 1050) * (0.85 + 0.3 * h01(i, 1))
        L = (95 if near else 55) * (0.8 + 0.5 * h01(i, 2))
        per = (H + 2 * L) / sp
        u = t / per + h01(i, 3)
        k = math.floor(u)
        y = (u - k) * (H + 2 * L) - L
        x = GLASS[0] + h01(i, 4, k) * (GLASS[2] - GLASS[0] + 120) - y * 0.07
        c.move_to(x, y)
        c.line_to(x - L * 0.07, y + L)
        c.set_source_rgba(0.86, 0.93, 0.98, 0.17 if near else 0.10)
        c.set_line_width(2.4 if near else 1.5)
        c.stroke()


# ---------------------------------------------------------------- water on the glass
SIZES = (3, 4, 5, 6, 8, 10, 12, 15)


def drop_sprite(size, v):
    """One bead of water. It works like a tiny lens: the bright sky shows at its bottom, the dark ground at its top."""
    def build():
        R = size
        n = int(R * 2 + 8)
        s, c = new_surface(n, n)
        r = rng(100 * size + v)
        pts = []
        for k in range(9):
            a = k / 9 * TAU
            q = R * 0.88 * (1 + r.uniform(-0.10, 0.10)) * (1.08 if math.sin(a) > 0 else 0.96)
            pts.append((n / 2 + math.cos(a) * q * 0.92, n / 2 + math.sin(a) * q))
        smooth_path(c, pts, closed=True)
        lin(c, 0, n / 2 - R, 0, n / 2 + R, [(0, (0.10, 0.18, 0.22, 0.62)), (0.5, (0.45, 0.58, 0.62, 0.30)),
                                          (1, (0.93, 0.98, 1.0, 0.85))])
        c.fill_preserve()
        c.set_source_rgba(0.08, 0.14, 0.18, 0.42)
        c.set_line_width(max(0.7, R * 0.11))
        c.stroke()
        if R >= 4:
            ellipse(c, n / 2 - R * 0.28, n / 2 - R * 0.36, R * 0.20, R * 0.14, -0.6)
            c.set_source_rgba(1, 1, 1, 0.9)
            c.fill()
        return s
    return cached(("drop", size, v), build)


def put_drop(c, x, y, r, a, v):
    size = min(SIZES, key=lambda q: abs(q - r))
    s = drop_sprite(size, v)
    n = s.get_width()
    k = r / size
    c.save()
    c.translate(x, y)
    c.scale(k, k)
    blit(c, s, -n / 2, -n / 2, a)
    c.restore()


def beads(c, t, n=950):
    x0, y0, x1, y1 = GLASS
    for i in range(n):
        per = 26 + 60 * h01(i, 11)
        u = t / per + h01(i, 12)
        k = math.floor(u)
        age = (u - k) * per
        r = (1.8 + 8.5 * h01(i, 13, k) ** 3.2) * (0.72 + 0.28 * age / per)
        if age < 0.25:
            r *= 0.4 + 0.6 * ease(age / 0.25)
        a = 0.85 * clamp(age / 0.2) * clamp((per - age) / 2.5)
        put_drop(c, x0 + h01(i, 14, k) * (x1 - x0), y0 + h01(i, 15, k) * (y1 - y0), r, a, i % 4)


def runner(c, i, k, age, newest):
    """One sliding drop: it swells, slides down in stops and starts, and its wet trail breaks into beads."""
    x0, y0, x1, y1 = GLASS
    slide = 5.5 + 8.0 * h01(i, 23, k)
    rr = 5.0 + 5.5 * h01(i, 24, k)
    ph = [h01(i, 25 + j, k) * TAU for j in range(4)]
    sx = x0 + 20 + (x1 - x0 - 40) * h01(i, 30, k)
    ys, ye = y0 - 20 + (y1 - y0) * 0.45 * h01(i, 31, k) ** 2, y1 + 30
    wait = 2.0

    def path_x(y):
        return sx + 9 * math.sin(y * 0.011 + ph[0]) + 4 * math.sin(y * 0.031 + ph[1]) + 1.5 * math.sin(y * 0.083 + ph[2])

    def travel(q):                        # 0..1 -> 0..1, always forward, with pauses
        return q + 0.060 * (math.sin(TAU * 2.4 * q + ph[3]) - math.sin(ph[3]))

    def when(y):                          # when the drop passed this height (bisection)
        g, lo, hi = (y - ys) / (ye - ys), -0.1, 1.3
        for _ in range(12):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if travel(m) < g else (lo, m)
        return lo * slide

    y = lerp(ys, ye, travel(clamp((age - wait) / slide, 0, 1.3))) if age > wait else ys
    L = min(190, y - ys)
    if newest and L > 4 and y < ye + 190:
        pts = [(path_x(y - L * q / 14), y - L * q / 14) for q in range(15)]
        for q in range(14):
            f = 1 - q / 14
            c.move_to(*pts[q])
            c.line_to(*pts[q + 1])
            c.set_source_rgba(0.80, 0.90, 0.95, 0.26 * f)
            c.set_line_width(rr * (0.5 + 0.9 * f))
            c.stroke()
    for j in range(26):
        by = ys + 18 + j * 29 + 16 * h01(i, 40, k, j)
        if by > min(y - 14, y1):
            break
        since = age - wait - when(by)
        life = 5 + 9 * h01(i, 41, k, j)
        if 0 < since < life:
            put_drop(c, path_x(by), by, 1.8 + 2.6 * h01(i, 42, k, j),
                     0.8 * clamp(since / 0.25) * clamp((life - since) / 1.5), j % 4)
    if newest and y < ye:
        put_drop(c, path_x(y), y, rr * (0.35 + 0.65 * ease(age / wait)), 0.95 * clamp(age / 0.4), i % 4)


def runners(c, t, n=30):
    c.set_line_cap(cairo.LINE_CAP_BUTT)
    for i in range(n):
        per = 17 + 22 * h01(i, 21)
        u = t / per + h01(i, 22)
        k = math.floor(u)
        runner(c, i, k - 1, (u - k + 1) * per, False)      # the last one's beads may still be drying
        runner(c, i, k, (u - k) * per, True)


# ---------------------------------------------------------------- inside (painted once)
WOOD = Palette("#e2d2b8", "#f7ecd8", "#a98f6c")
CURTAIN = ("#b9705a", "#d18d72", "#8f4f40")


def light_map():
    """How the evening light falls on things indoors: cool blue-violet dusk, warm near the lamp."""
    def build():
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.hypot((x - LAMP_C[0]) / 1.25, y - LAMP_C[1] - 60)
        k = np.exp(-(d / 620.0) ** 1.6) + np.exp(-((y - 60) / 260.0) ** 2) * 0.30     # lamp + string of lights
        k = np.clip(k, 0, 1)[..., None]
        m = np.array([0.56, 0.58, 0.74]) * (1 - k) + np.array([1.0, 0.91, 0.74]) * k
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        p = pixels(s)
        p[..., :3] = m[..., ::-1] * 255
        p[..., 3] = 255
        s.mark_dirty()
        return s
    return cached("light", build)


def lit(c, fn, light=None):
    """Draw fn(c) and tint only what it drew with the room's light."""
    c.push_group()
    fn(c)
    g = c.pop_group()
    c.set_source(g)
    c.paint()
    c.save()
    c.set_operator(cairo.OPERATOR_MULTIPLY)
    if light is None:
        c.set_source_surface(light_map(), 0, 0)
    else:
        c.set_source_rgb(*light)
    c.mask(g)
    c.restore()


def solid(c, fn):
    """Draw fn(c) twice over itself: the watercolour fills are slightly see-through, and here a hard line runs behind."""
    c.push_group()
    fn(c)
    c.pop_group_to_source()
    c.paint()
    c.paint()


def ink(c, pts, w=2.6, a=0.75, seed=1):
    ST.line(c, pts, w, ST.ink, a, seed)


def box(c, x, y, w, h, pal, seed, r=8):
    ST.part(c, lambda cc: rounded_rect(cc, x, y, w, h, r), pal, x + w / 2, y + h / 2, max(w, h) / 2, seed=seed)


def _frame(c):
    x0, y0, x1, y1 = GLASS
    m = 40
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    c.rectangle(0, 0, W, H)                                   # wall, with the opening cut out
    c.rectangle(x0, y0, x1 - x0, y1 - y0)
    lin(c, 0, 0, 0, H, [(0, "#dcb99c"), (1, "#c79f84")])
    c.fill()
    c.rectangle(x0 - m, y0 - m, x1 - x0 + 2 * m, y1 - y0 + 2 * m)
    c.rectangle(x0, y0, x1 - x0, y1 - y0)
    c.set_source_rgba(*WOOD.base)
    c.fill()
    c.set_fill_rule(cairo.FILL_RULE_WINDING)
    for bx in BARS:
        for dx, w, col in ((0, BAR_W, WOOD.base), (0, 7, WOOD.light), (BAR_W - 6, 6, (*WOOD.dark[:3], 0.5))):
            c.rectangle(bx - BAR_W / 2 + dx, y0, w, y1 - y0)
            c.set_source_rgba(*col)
            c.fill()
    edges = [x0] + [v for b in BARS for v in (b - BAR_W / 2, b + BAR_W / 2)] + [x1]
    for i in range(0, 6, 2):                                  # ink and a little shadow in each pane
        a, b = edges[i], edges[i + 1]
        ST.ink_path(c, lambda cc: rounded_rect(cc, a, y0, b - a, y1 - y0, 5), i + 3, 0.75, w=2.8, amt=1.2)
        lin(c, 0, y0, 0, y0 + 26, [(0, (0.1, 0.1, 0.15, 0.35)), (1, (0.1, 0.1, 0.15, 0))])
        c.rectangle(a, y0, b - a, 26)
        c.fill()
    ST.ink_path(c, lambda cc: rounded_rect(cc, x0 - m, y0 - m, x1 - x0 + 2 * m, y1 - y0 + 2 * m, 5), 9, 0.6, w=2.8, amt=1.5)
    r = rng(8)
    for _ in range(60):                                       # wood grain along the top
        x, y = r.uniform(x0, x1 - 130), y0 - r.uniform(8, 32)
        c.move_to(x, y)
        c.curve_to(x + 40, y + 2, x + 80, y - 2, x + 120, y)
        c.set_source_rgba(*WOOD.dark[:3], 0.22)
        c.set_line_width(1.4)
        c.stroke()


def _sill(c):
    lin(c, 0, SILL_BOT, 0, H, [(0, "#8a6450"), (1, "#b48a70")])          # the wall under it
    c.rectangle(0, SILL_BOT, W, H - SILL_BOT)
    c.fill()
    lin(c, 0, SILL_Y, 0, SILL_EDGE, [(0, "#c9a377"), (0.5, "#dcb88a"), (1, "#e9c99c")])
    c.rectangle(0, SILL_Y - 14, W, SILL_EDGE - SILL_Y + 14)
    c.fill()
    r = rng(21)
    for _ in range(150):
        x, y, L = r.uniform(-60, W), r.uniform(SILL_Y, SILL_EDGE - 4), r.uniform(90, 320)
        c.move_to(x, y)
        c.curve_to(x + L * 0.3, y + r.uniform(-3, 3), x + L * 0.7, y + r.uniform(-3, 3), x + L, y)
        c.set_source_rgba(0.45, 0.28, 0.14, r.uniform(0.08, 0.2))
        c.set_line_width(r.uniform(1, 2.4))
        c.stroke()
    lin(c, 0, SILL_EDGE, 0, SILL_BOT, [(0, "#c89c6c"), (1, "#a67a50")])  # front edge and the shadow under it
    c.rectangle(0, SILL_EDGE, W, SILL_BOT - SILL_EDGE)
    c.fill()
    lin(c, 0, SILL_BOT, 0, SILL_BOT + 40, [(0, (0.15, 0.08, 0.05, 0.45)), (1, (0.15, 0.08, 0.05, 0))])
    c.rectangle(0, SILL_BOT, W, 40)
    c.fill()
    for y, a in ((SILL_Y - 14, 0.6), (SILL_EDGE, 0.7), (SILL_BOT, 0.75)):
        ink(c, [(x, y + 1.3 * math.sin(x * 0.013 + y)) for x in range(-10, W + 40, 40)], 2.8, a, y)


def _bez(a, b, d, e, n=16):
    out = []
    for i in range(n + 1):
        u = i / n
        v = 1 - u
        out.append(tuple(v ** 3 * a[j] + 3 * v * v * u * b[j] + 3 * v * u * u * d[j] + u ** 3 * e[j] for j in (0, 1)))
    return out


def _curtain(c, side):
    """A heavy curtain gathered by a tie. side -1 left, 1 right."""
    c.save()
    if side > 0:
        c.translate(W, 0)
        c.scale(-1, 1)
    top = ((360, -20), (350, 220), (290, 430), (176, 560))
    low = ((176, 560), (220, 680), (250, 800), (262, 1120))

    def shape(cc):
        cc.move_to(-40, -20)
        cc.line_to(*top[0])
        for b in (top, low):
            cc.curve_to(*b[1], *b[2], *b[3])
        cc.line_to(-40, 1120)
        cc.close_path()
    shape(c)
    lin(c, 0, 0, 340, 0, [(0, CURTAIN[2]), (0.5, CURTAIN[0]), (1, CURTAIN[1])])
    c.fill()
    c.save()
    shape(c)
    c.clip()
    for k in range(9):                   # folds run into the tie and out again
        u = k / 8
        tx, mid, bot = lerp(-20, 356, u), lerp(-10, 172, u), lerp(-30, 258, u)
        for dx, col, w in ((0, (0.24, 0.09, 0.07, 0.28), 13), (13, (1, 0.83, 0.70, 0.17), 11)):
            c.move_to(tx + dx, -20)
            c.curve_to(tx - 8 + dx, 230, mid + 50 * u + dx, 430, mid + dx, 560)
            c.curve_to(mid + 30 * u + dx, 680, bot + dx, 820, bot + dx, 1120)
            c.set_source_rgba(*col)
            c.set_line_width(w)
            c.stroke()
    c.restore()
    ink(c, _bez(*top) + _bez(*low)[1:], 3.2, 0.8, 4)
    ST.part(c, lambda cc: rounded_rect(cc, -30, 538, 214, 44, 18), Palette("#e8c27c", "#f9e3b4", "#a87c38"), 80, 560, 110, seed=31)
    c.restore()


def _books(c):
    """Two books, and on them the channel's magnifying glass."""
    x = 262
    ST.shadow(c, x + 80, 912, 160, 16, 0.35)
    box(c, x - 40, 874, 206, 34, Palette("#4f7a86", "#86aeb6", "#2d4c57"), 41, 6)
    box(c, x - 26, 842, 184, 33, Palette("#c98a4b", "#eab982", "#85542a"), 42, 6)
    for bx, by in ((x + 128, 876), (x + 122, 844)):
        c.rectangle(bx, by, 9, 29)
        c.set_source_rgba(1, 0.95, 0.8, 0.5)
        c.fill()
    c.save()
    c.translate(x + 34, 828)
    c.scale(1, 0.42)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for w, col in ((24, ST.ink), (17, hexc("#7a5230"))):
        c.move_to(46, 0)
        c.line_to(108, 6)
        c.set_source_rgba(*col)
        c.set_line_width(w)
        c.stroke()
    c.arc(0, 0, 44, 0, TAU)
    c.set_source_rgba(0.80, 0.92, 0.95, 0.55)
    c.fill()
    for w, col in ((17, ST.ink), (11, hexc("#f2b84b"))):
        c.arc(0, 0, 44, 0, TAU)
        c.set_source_rgba(*col)
        c.set_line_width(w)
        c.stroke()
    c.restore()
    ellipse(c, x + 22, 820, 13, 4, -0.2)
    c.set_source_rgba(1, 1, 1, 0.7)
    c.fill()


def _mug(c):
    mx, my = MUG
    pal = Palette("#f1e8d8", "#ffffff", "#b5a589")
    ST.shadow(c, mx + 4, my + 30, 84, 13, 0.4)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for w, col in ((20, ST.ink), (13, hexc("#e9dfcd"))):      # handle on the left, away from Mochi's tail
        c.arc(mx - 46, my - 18, 23, math.pi - 1.5, math.pi + 1.5)
        c.set_source_rgba(*col)
        c.set_line_width(w)
        c.stroke()

    def cup(cc):
        cc.move_to(mx - 48, my - 58)
        cc.curve_to(mx - 48, my + 10, mx - 42, my + 30, mx - 24, my + 32)
        cc.line_to(mx + 24, my + 32)
        cc.curve_to(mx + 42, my + 30, mx + 48, my + 10, mx + 48, my - 58)
        cc.close_path()
    ST.part(c, cup, pal, mx, my - 12, 52, seed=44)
    ST.ellipse(c, mx, my - 58, 48, 11, 0, pal, seed=45)
    ellipse(c, mx, my - 56, 40, 7.5)
    c.set_source_rgba(*hexc("#8a5430"))
    c.fill()


def _lamp(c):
    lx, ly = LAMP
    pal = Palette("#6f968d", "#a9ccc1", "#3f605a")
    ST.shadow(c, lx, ly + 22, 130, 18, 0.35)
    ST.part(c, lambda cc: ellipse(cc, lx, ly + 10, 62, 15), pal, lx, ly + 10, 62, seed=51)

    def stem(cc):
        cc.move_to(lx - 30, ly + 6)
        cc.curve_to(lx - 70, ly - 50, lx - 52, ly - 110, lx - 12, ly - 132)
        cc.line_to(lx - 10, ly - 180)
        cc.line_to(lx + 10, ly - 180)
        cc.line_to(lx + 12, ly - 132)
        cc.curve_to(lx + 52, ly - 110, lx + 70, ly - 50, lx + 30, ly + 6)
        cc.close_path()
    ST.part(c, stem, pal, lx, ly - 70, 80, seed=52)


def _shade(c):
    """The lampshade glows by itself, so it is painted without the room's light on it."""
    lx, ly = LAMP_C

    def shape(cc):
        cc.move_to(lx - 74, ly - 82)
        cc.line_to(lx + 74, ly - 82)
        cc.curve_to(lx + 100, ly - 10, lx + 124, ly + 50, lx + 134, ly + 84)
        cc.curve_to(lx + 60, ly + 102, lx - 60, ly + 102, lx - 134, ly + 84)
        cc.curve_to(lx - 124, ly + 50, lx - 100, ly - 10, lx - 74, ly - 82)
        cc.close_path()
    shape(c)
    rad(c, lx, ly + 34, 170, [(0, "#ffe6bd"), (0.45, "#f7bf80"), (1, "#d98a4c")])
    c.fill()
    c.save()
    shape(c)
    c.clip()
    for k in range(-5, 6):
        c.move_to(lx + k * 14, ly - 84)
        c.curve_to(lx + k * 18, ly, lx + k * 24, ly + 50, lx + k * 26, ly + 104)
        c.set_source_rgba(0.75, 0.42, 0.16, 0.16)
        c.set_line_width(3)
        c.stroke()
    c.restore()
    ST.ink_path(c, shape, 53, 0.8, w=3.2, amt=2)


def _cushion(c):
    x, y = MOCHI[0] + 18, MOCHI[1] + 2
    ST.shadow(c, x, y + 36, 440, 18, 0.45)

    def body(cc):
        cc.move_to(x - 396, y)
        cc.curve_to(x - 432, y + 10, x - 424, y + 38, x - 380, y + 40)
        cc.curve_to(x - 200, y + 46, x + 200, y + 46, x + 380, y + 40)
        cc.curve_to(x + 424, y + 38, x + 432, y + 10, x + 396, y)
        cc.curve_to(x + 250, y - 26, x - 250, y - 26, x - 396, y)
        cc.close_path()
    ST.part(c, body, Palette("#8fb09c", "#d2e2d6", "#557766"), x, y + 12, 110, seed=81)
    c.save()
    body(c)
    c.clip()
    for k in range(-44, 45):             # a knitted look
        for row in range(6):
            kx, ky = x + k * 10.4 + (row % 2) * 5, y - 16 + row * 13
            c.move_to(kx - 4, ky - 4)
            c.line_to(kx, ky + 3)
            c.line_to(kx + 4, ky - 4)
    c.set_source_rgba(0.93, 0.98, 0.93, 0.34)
    c.set_line_width(1.7)
    c.stroke()
    c.restore()


def inside():
    def build():
        def all_(g):
            for f in (_frame, _sill, _cushion, _books, _mug, _lamp):
                f(g)
        s, c = new_surface(W, H)
        lit(c, all_)
        _shade(c)
        return s
    return cached("inside", build)


def curtains():
    """On their own layer: the string of lights runs behind them."""
    def build():
        s, c = new_surface(W, H)
        for side in (-1, 1):
            lit(c, lambda g: _curtain(g, side))
        return s
    return cached("curtains", build)


# ---------------------------------------------------------------- lights, steam, finish
def bulbs():
    """Positions of the bulbs on the string that hangs across the top of the window."""
    pts = []
    for xa, xb, sag in ((272, 770, 74), (770, 1150, 58), (1150, 1648, 74)):
        for i in range(1 if pts else 0, 8):
            u = i / 7
            pts.append((lerp(xa, xb, u), 40 + sag * 4 * u * (1 - u)))
    return pts


def lights(c, t):
    pts = bulbs()
    smooth_path(c, pts)
    c.set_source_rgba(*hexc("#33413a"))
    c.set_line_width(3)
    c.stroke()
    g = glow_sprite((1.0, 0.76, 0.40), 62)
    for i, (x, y) in enumerate(pts):
        a = 0.72 + 0.14 * math.sin(t * 0.43 + i * 2.1) + 0.10 * math.sin(t * 0.71 + i * 4.7)
        c.save()
        c.set_operator(cairo.OPERATOR_ADD)
        blit(c, g, x - 62, y + 10 - 62, 0.55 * a)
        c.restore()
        ellipse(c, x, y + 11, 6.5, 9)
        c.set_source_rgba(1.0, 0.90, 0.66, 0.6 + 0.4 * a)
        c.fill_preserve()
        c.set_source_rgba(*ST.ink[:3], 0.45)
        c.set_line_width(1.4)
        c.stroke()


def lamp_glow(c, t):
    def build():
        s, g = new_surface(1500, 1500)
        rad(g, 750, 750, 750, [(0, (1, 0.72, 0.36, 0.34)), (0.25, (1, 0.66, 0.32, 0.17)), (0.6, (1, 0.6, 0.3, 0.05)),
                               (1, (1, 0.6, 0.3, 0))])
        g.paint()
        return s
    c.save()
    c.set_operator(cairo.OPERATOR_ADD)
    blit(c, cached("lampglow", build), LAMP_C[0] - 750, LAMP_C[1] + 20 - 750,
         0.94 + 0.025 * math.sin(t * 0.5) + 0.015 * math.sin(t * 1.27 + 1))
    c.restore()


def steam(c, t):
    for i in range(5):
        v = t / 7.0 + i / 5
        k = math.floor(v)
        u = v - k
        x = MUG[0] + 14 * math.sin(u * 5 + i + k) + 10 * (h01(i, 70, k) - 0.5)
        y, r, a = MUG[1] - 70 - 170 * u, 14 + 34 * u, 0.17 * math.sin(math.pi * u) ** 1.3
        rad(c, x, y, r, [(0, (1, 0.98, 0.95, a)), (1, (1, 0.98, 0.95, 0))])
        c.arc(x, y, r, 0, TAU)
        c.fill()


def paper():
    def build():
        s, c = new_surface(W, H)
        c.translate(W, 0)
        c.rotate(math.pi / 2)
        c.set_source_surface(style._paper(), 0, 0)
        c.paint()
        return s
    return cached("paper", build)


def vignette():
    def build():
        s, c = new_surface(W, H)
        c.scale(1, H / W)
        g = cairo.RadialGradient(W / 2, W / 2, W * 0.34, W / 2, W / 2, W * 0.66)
        g.add_color_stop_rgba(0, 0.08, 0.05, 0.10, 0)
        g.add_color_stop_rgba(1, 0.08, 0.05, 0.10, 0.50)
        c.set_source(g)
        c.paint()
        return s
    return cached("vig", build)


# ---------------------------------------------------------------- the small things that happen (sample timing)
ANT_IN, ANT_STOP, ANT_GO, ANT_OUT = 9.0, 29.0, 35.5, 60.0
ANT_Y, ANT_S = 953, 0.30


def ant_at(t):
    """(x, walking) of Peanut: in from the left, a pause by Mochi's paws, and on to the right."""
    a, b, d = 150, 1290, 1960
    if t < ANT_STOP:
        u = prog(t, ANT_IN, ANT_STOP)
        return lerp(a, b, u + 0.05 * math.sin(math.pi * u)), True
    if t < ANT_GO:
        return b, False
    u = prog(t, ANT_GO, ANT_OUT)
    return lerp(b, d, 0.25 * u * u + 0.75 * u), True


def mochi_pose(t):
    # she wakes for a moment when the ant stops at her paws, looks, and goes back to sleep
    up = ease(prog(t, 30.6, 32.4)) * (1 - ease(prog(t, 38.5, 42.0)))
    eyes = ease(prog(t, 30.9, 31.4)) * (1 - ease(prog(t, 37.8, 38.6)))
    for b in (33.4, 36.2):                       # slow blinks
        eyes *= 1 - math.sin(math.pi * prog(t, b, b + 0.42))
    ear = 0.0
    for t0, k in ((5.5, 1), (19.0, 1), (29.6, 1.3), (30.1, 1), (47.0, 0.9), (54.5, 1)):
        u = prog(t, t0, t0 + 0.5)
        ear += k * math.sin(u * TAU * 1.5) * (1 - u) if 0 < u < 1 else 0.0
    return dict(breathe=math.sin(TAU * t / 4.8), rest=1 - 0.34 * up, turn=0.30 - 0.20 * up, eyes=0.82 * eyes, ear=ear,
                tail=1.1 * math.sin(t * 0.45) + 0.5 * math.sin(t * 0.83 + 1), happy=1.0)


def frame(c, t):
    x0, y0, x1, y1 = GLASS
    c.save()
    c.rectangle(x0, y0, x1 - x0, y1 - y0)
    c.clip()
    blit(c, garden(), 0, 0)
    c.save()                                       # the branch moves in the wind
    c.translate(1700, 30)
    c.rotate(0.014 * math.sin(t * 0.62) + 0.010 * math.sin(t * 1.13 + 2))
    blit(c, branch(), -760, -20)
    c.restore()
    falling_rain(c, t)
    # Button climbs the outside of the right-hand bar, very slowly
    up = t * 2.7 + 2.2 * math.sin(t * 0.9)
    c.save()
    c.rectangle(BARS[1] - 170, 486 - up - 130, 180, 260)
    c.clip()
    lit(c, lambda g: button.draw(g, ST, BARS[1] - BAR_W / 2 - 2, 486 - up, 0.50, ang=-math.pi / 2, phase=t * 0.9,
                                 blink=(t % 5.3) < 0.18), light=(0.70, 0.78, 0.86))
    c.restore()
    beads(c, t)
    runners(c, t)
    c.set_operator(cairo.OPERATOR_ADD)             # the lamp, reflected in the dark glass
    blit(c, glow_sprite((1.0, 0.75, 0.42), 150), 270, 180, 0.16)
    c.restore()

    blit(c, inside(), 0, 0)
    lights(c, t)
    steam(c, t)
    c.save()
    c.rectangle(MOCHI[0] - 480, MOCHI[1] - 480, 1060, 540)
    c.clip()
    lit(c, lambda g: solid(g, lambda q: mochi.draw(q, ST, *MOCHI, **mochi_pose(t))))
    c.restore()
    if ANT_IN <= t <= ANT_OUT:
        x, walking = ant_at(t)
        c.save()
        c.rectangle(x - 80, ANT_Y - 80, 160, 110)
        c.clip()
        lit(c, lambda g: peanut.draw(g, ST, x, ANT_Y, ANT_S, phase=x * 0.17, walking=walking, carry="crumb",
                                     wiggle=t * (4 if walking else 7), blink=(t % 3.7) < 0.15, happy=0.4,
                                     head_dip=0.0 if walking else -0.12))
        c.restore()
    blit(c, curtains(), 0, 0)                      # the ant comes and goes behind them
    lamp_glow(c, t)
    blit(c, vignette(), 0, 0)
    c.save()
    c.set_operator(cairo.OPERATOR_MULTIPLY)
    blit(c, paper(), 0, 0)
    c.restore()


# ---------------------------------------------------------------- sound
def audio(dur, path, target=-20.0, kind="window"):
    """Only rain: no music, no purr (owner, on sample v1)."""
    x = rain_sound.rain(dur, kind)
    k = int(2.0 * SR)
    x[:k] *= np.linspace(0.25, 1, k)[:, None]
    x[-k:] *= (np.linspace(1, 0, k) ** 1.3)[:, None]
    return amix.normalize_linear(amix.soft_lowpass(x), path, target=target, ceiling_db=-8.0)


# ---------------------------------------------------------------- output
def _chunk(job):
    i0, i1, out, total = job
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    p = subprocess.Popen([ffmpeg_exe(), "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-threads", "2",
                          "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(i0, i1):
        c = cairo.Context(s)
        frame(c, i / FPS)
        f = ease(prog(i, total - 1.5 * FPS, total - 1))      # the sample fades out
        if f > 0:
            c.set_source_rgba(0.05, 0.05, 0.08, f)
            c.paint()
        s.flush()
        p.stdin.write(bytes(s.get_data()))
    p.stdin.close()
    if p.wait():
        raise RuntimeError(f"ffmpeg failed on {out}")
    return out


def sample(out, dur=60.0, workers=10):
    """Render `dur` seconds in parallel 4 s pieces, join them and add the sound."""
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        total, step = int(dur * FPS), 4 * FPS
        jobs = [(a, min(total, a + step), os.path.join(d, f"{a:07d}.mp4"), total) for a in range(0, total, step)]
        parts = []
        with ProcessPoolExecutor(workers) as ex:
            for f in ex.map(_chunk, jobs):
                parts.append(f)
                print(f"  {len(parts)}/{len(jobs)}", flush=True)
        lst, wav = os.path.join(d, "list.txt"), os.path.join(d, "a.wav")
        with open(lst, "w") as fh:
            fh.writelines("file '" + p.replace("\\", "/") + "'\n" for p in parts)
        audio(dur, wav)
        subprocess.run([ffmpeg_exe(), "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    return out


if __name__ == "__main__":
    if sys.argv[1] == "still":
        for tt in sys.argv[3:]:
            s_, c_ = new_surface(W, H)
            frame(c_, float(tt))
            s_.write_to_png(sys.argv[2].replace(".png", f"_{float(tt):05.1f}.png"))
    elif sys.argv[1] == "audio":
        audio(float(sys.argv[3]), sys.argv[2])
    else:
        print(sample(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 60.0))
