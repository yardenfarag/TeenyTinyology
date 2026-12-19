"""Backgrounds of episode 032, painted in code.

pond(c, t, mood)          under water in a small forest pond, from the side: clear spring water, light from above, last year's leaves on the bottom.
                          mood "day" | "night" or a number 0 (night) .. 1 (day). FLOOR = where things stand.
micro(c, t)               a drop of pond water at the scale of one alga, sun from the upper right
inside_egg(c, t, light)   the clear fluid inside one egg, seen from inside it
tissue(c, cx, cy, s, t, ...)   the baby's own body cells, one cell = about 200 * s wide; cell 0 is centred on (cx, cy)
shore(c, t), shore_water()   the edge of the pond in autumn, seen a little from above; she walks along GROUND, SHORE(x) = the water's edge
litter_night(c, t, scroll, edge)   the forest floor from straight above on a rainy night; `edge` = y of the pond's rim (water above it)
rain_top(c, t, edge)      raindrops landing, from above
notebook(c)               an old naturalist's page
specks(c, t, ...)         drifting bits in the water
"""
import math

import cairo
import numpy as np
from PIL import Image

from engine.backgrounds import HH
from engine.core import TAU, W, clamp, ease, ellipse, hexc, lerp, mix, prog, rng, smooth_path

FLOOR = 1500
_cache = {}


def _cached(key, fn):
    if key not in _cache:
        _cache[key] = fn()
    return _cache[key]


def _rgb(h):
    return np.array(hexc(h)[:3], np.float32)


def _step(a, b, x):
    u = np.clip((x - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def _from_array(rgb, w=W, h=HH):
    """Small float RGB picture -> full-size cairo surface, with a little fixed noise so gradients never band."""
    im = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    a = np.asarray(im, np.float32)
    a = a + np.random.default_rng(3).uniform(-1.2, 1.2, (h, w, 1))
    px = np.empty((h, w, 4), np.uint8)
    px[..., :3] = np.clip(a[..., ::-1] + 0.5, 0, 255)
    px[..., 3] = 255
    return cairo.ImageSurface.create_for_data(bytearray(px.tobytes()), cairo.FORMAT_ARGB32, w, h, w * 4)


def _blur(surf, r):
    """Blurred copy, worked out in floats so faint edges leave no outlines."""
    w, h = surf.get_width(), surf.get_height()
    a = np.ndarray((h, w, 4), np.uint8, bytes(surf.get_data()), strides=(surf.get_stride(), 4, 1)).astype(np.float32)
    a = a[:h // 4 * 4, :w // 4 * 4].reshape(h // 4, 4, w // 4, 4, 4).mean(axis=(1, 3))
    n = max(1, int(round(r / 4)))
    for _ in range(3):                                                        # three box blurs = a soft round one
        for ax in (0, 1):
            p = np.pad(a, [(n + 1, n) if q == ax else (0, 0) for q in range(3)], mode="edge").cumsum(axis=ax, dtype=np.float64)
            hi, lo = np.take(p, range(2 * n + 1, p.shape[ax]), axis=ax), np.take(p, range(0, p.shape[ax] - 2 * n - 1), axis=ax)
            a = ((hi - lo) / (2 * n + 1)).astype(np.float32)
    big = np.stack([np.asarray(Image.fromarray(a[..., q]).resize((w, h), Image.BILINEAR)) for q in range(4)], axis=-1)
    big = big + np.random.default_rng(5).uniform(0, 1, (h, w, 1)).astype(np.float32)      # fixed grain instead of steps
    big = np.clip(big, 0, 255)
    big[..., :3] = np.minimum(big[..., :3], big[..., 3:])
    return cairo.ImageSurface.create_for_data(bytearray(big.astype(np.uint8).tobytes()), cairo.FORMAT_ARGB32, w, h, w * 4)


def _noise(seed, octs, w=W // 4, h=HH // 4):
    """Soft cloudy noise 0..1 at a quarter of the size."""
    r = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32)
    tot = 0
    for n, a in octs:
        g = r.random((max(2, int(n * h / w)), n)).astype(np.float32)
        out += a * np.asarray(Image.fromarray(g).resize((w, h), Image.BICUBIC), np.float32)
        tot += a
    return np.clip(out / tot, 0, 1)


def paint(c, surf, a=1.0):
    c.set_source_surface(surf, 0, 0)
    c.paint_with_alpha(a)


# ================================================================ leaves
LEAVES = ("#8a5a34", "#a7713f", "#6e4527", "#b98a52", "#7b5a3a", "#935c2c", "#c39a62")


def oak_leaf(c, x, y, L, ang, col, a=1.0, curl=0.0, vein=True):
    """A dead oak leaf with round lobes."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(L / 100, L / 100 * (1 - 0.45 * curl))
    up = []
    for i in range(29):
        u = i / 28
        w = 25 * math.sin(math.pi * u ** 0.8) ** 0.8 * (0.74 + 0.30 * math.cos(u * TAU * 4.2)) + 1.0
        up.append((-50 + 100 * u, -w))
    lo = [(x0, -y0 * (0.94 + 0.08 * math.sin(i))) for i, (x0, y0) in enumerate(up)]
    smooth_path(c, up + lo[::-1], closed=True)
    g = cairo.LinearGradient(0, -26, 0, 26)
    cc = hexc(col)
    g.add_color_stop_rgba(0, *mix(cc, (1, 0.9, 0.7, 1), 0.20)[:3], a)
    g.add_color_stop_rgba(1, *mix(cc, (0.1, 0.05, 0.02, 1), 0.30)[:3], a)
    c.set_source(g)
    c.fill_preserve()
    c.set_source_rgba(*mix(cc, (0.1, 0.05, 0.02, 1), 0.65)[:3], 0.8 * a)
    c.set_line_width(1.8)
    c.stroke()
    if vein:
        c.set_source_rgba(*mix(cc, (0.12, 0.06, 0.02, 1), 0.5)[:3], 0.7 * a)
        c.set_line_width(1.5)
        c.move_to(-62, 0)
        c.curve_to(-20, 3, 20, -3, 46, 0)
        c.stroke()
        for i in range(5):
            u = -32 + 16 * i
            for sg in (-1, 1):
                c.move_to(u, 0)
                c.line_to(u + 11, sg * 15)
        c.set_line_width(1.0)
        c.stroke()
    c.restore()


def maple_leaf(c, x, y, L, ang, col, a=1.0):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(L / 100, L / 100)
    pts = []
    for th, r in ((0, 54), (14, 33), (26, 40), (40, 27), (54, 52), (66, 34), (78, 40), (94, 24), (112, 38), (130, 24), (162, 18)):
        pts.append((math.cos(math.radians(th)) * r, math.sin(math.radians(th)) * r))
    pts = pts + [(px, -py) for px, py in pts[::-1][:-1]]
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.close_path()
    cc = hexc(col)
    g = cairo.LinearGradient(-40, -40, 40, 40)
    g.add_color_stop_rgba(0, *mix(cc, (1, 0.9, 0.7, 1), 0.20)[:3], a)
    g.add_color_stop_rgba(1, *mix(cc, (0.1, 0.05, 0.02, 1), 0.28)[:3], a)
    c.set_source(g)
    c.fill_preserve()
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgba(*mix(cc, (0.1, 0.05, 0.02, 1), 0.65)[:3], 0.8 * a)
    c.set_line_width(1.8)
    c.stroke()
    c.set_source_rgba(*mix(cc, (0.12, 0.06, 0.02, 1), 0.5)[:3], 0.65 * a)
    c.set_line_width(1.3)
    for th, r in ((0, 48), (54, 44), (-54, 44), (112, 30), (-112, 30)):
        c.move_to(-10, 0)
        c.line_to(math.cos(math.radians(th)) * r, math.sin(math.radians(th)) * r)
    c.move_to(-10, 0)
    c.line_to(-46, 4)
    c.stroke()
    c.restore()


def leaf(c, r, x, y, L, ang, cols=LEAVES, a=1.0, flat=0.0):
    if flat:
        c.save()
        c.translate(x, y)
        c.scale(1, 1 - flat)
        c.translate(-x, -y)
    (oak_leaf if r.random() < 0.62 else maple_leaf)(c, x, y, L, ang, r.choice(cols), a)
    if flat:
        c.restore()


# ================================================================ under water in the pond
def _pond_still(day):
    """The painted, unmoving part of the pond."""
    h, w = HH // 8, W // 8
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    y, x = y / h, x / w
    stops = [(0.0, "#e6f5ea"), (0.16, "#bfe0dc"), (0.40, "#84b9bd"), (0.68, "#4d828d"), (1.0, "#274955")] if day else \
            [(0.0, "#7f9fb6"), (0.16, "#4f7290"), (0.40, "#2b4a66"), (0.68, "#1a3247"), (1.0, "#101f2e")]
    out = np.zeros((h, w, 3), np.float32)
    for (y0, a), (y1, b) in zip(stops, stops[1:]):
        k = np.clip((y - y0) / (y1 - y0), 0, 1)[..., None]
        out = np.where(((y >= y0) & (y <= y1 + 1e-6))[..., None], _rgb(a) * (1 - k) + _rgb(b) * k, out)
    glow = np.exp(-(((x - 0.62) / 0.42) ** 2 + ((y - 0.02) / 0.34) ** 2))[..., None]
    out = out + glow * (_rgb("#fffbd8") - out) * (0.55 if day else 0.35)
    surf = _from_array(out)
    c = cairo.Context(surf)
    # far stems and drowned branches, out of focus
    far = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, HH)
    f = cairo.Context(far)
    r = rng(21)
    for i in range(15):
        x0 = r.uniform(-60, W + 60)
        c0 = hexc("#4a7f7c" if day else "#1d384b")
        pts = [(x0 + r.uniform(-26, 26) * j, HH - 420 - 190 * j) for j in range(r.randrange(3, 7))]
        smooth_path(f, pts)
        f.set_source_rgba(*c0[:3], r.uniform(0.35, 0.7))
        f.set_line_width(r.uniform(8, 22))
        f.set_line_cap(cairo.LINE_CAP_ROUND)
        f.stroke()
        for (px, py) in pts[1:]:
            for sg in (-1, 1):
                ellipse(f, px + sg * 34, py - 10, 34, 10, -0.5 * sg)
                f.set_source_rgba(*c0[:3], 0.45)
                f.fill()
    paint(c, _blur(far, 15))
    # the bottom: a bank of old leaves, far ones pale and small, near ones big
    base = hexc("#5d4a2c" if day else "#1c2a33")
    g = cairo.LinearGradient(0, FLOOR - 170, 0, HH)
    g.add_color_stop_rgba(0, *base[:3], 0)
    g.add_color_stop_rgba(0.14, *base[:3], 0.75)
    g.add_color_stop_rgba(1, *mix(base, (0, 0, 0, 1), 0.45)[:3], 1)
    c.set_source(g)
    c.rectangle(0, FLOOR - 170, W, HH)
    c.fill()
    water = hexc("#5f8f92" if day else "#22405a")
    r = rng(22)
    for row in range(9):
        u = row / 8
        yy = lerp(FLOOR - 120, HH - 60, u ** 1.15)
        L = lerp(70, 215, u)
        for i in range(int(lerp(20, 8, u))):
            x0 = r.uniform(-60, W + 60)
            cols = [mix(hexc(q), water, lerp(0.62, 0.16, u) if day else lerp(0.80, 0.62, u)) for q in LEAVES]
            cols = ["#" + "".join(f"{int(clamp(v) * 255):02x}" for v in q[:3]) for q in cols]
            leaf(c, r, x0, yy + r.uniform(-26, 26), L * r.uniform(0.75, 1.2), r.uniform(0, TAU), cols, 1.0, flat=0.42)
    return surf


def _shafts(c, t, a, col):
    """Soft beams of light that sway slowly."""
    r = rng(5)
    c.save()
    c.set_operator(cairo.OPERATOR_SCREEN)
    for i in range(7):
        x0 = 130 + 150 * i + r.uniform(-40, 40) + 26 * math.sin(t * 0.35 + i * 1.7)
        w = r.uniform(40, 110)
        k = a * (0.55 + 0.45 * math.sin(t * (0.5 + 0.13 * i) + i * 2.1))
        dx = -300 + 40 * math.sin(t * 0.22 + i)
        for j in range(4):
            s = 1 - j * 0.24
            g = cairo.LinearGradient(0, 120, 0, 1560)
            g.add_color_stop_rgba(0, *col, 0.10 * k)
            g.add_color_stop_rgba(0.6, *col, 0.05 * k)
            g.add_color_stop_rgba(1, *col, 0)
            c.move_to(x0 - w * s * 0.5, 100)
            c.line_to(x0 + w * s * 0.5, 100)
            c.line_to(x0 + dx + w * s * 1.5, 1600)
            c.line_to(x0 + dx - w * s * 1.5, 1600)
            c.close_path()
            c.set_source(g)
            c.fill()
    c.restore()


def _surface_light(c, t, a, col):
    """The underside of the surface: bright wobbling ovals at the top of the picture."""
    r = rng(9)
    for i in range(34):
        x = (r.uniform(0, W) + 26 * math.sin(t * r.uniform(0.3, 0.8) + i)) % (W + 120) - 60
        y = 120 + r.uniform(0, 1) ** 1.6 * 210
        k = 1 - (y - 120) / 230
        ellipse(c, x, y + 4 * math.sin(t * 1.1 + i), r.uniform(50, 130) * (0.5 + 0.7 * k), r.uniform(4, 11) * (0.5 + k), 0.04 * math.sin(i))
        c.set_source_rgba(*col, a * (0.10 + 0.26 * k) * (0.7 + 0.3 * math.sin(t * 1.7 + i * 2)))
        c.fill()


def mood_k(mood):
    return {"day": 1.0, "night": 0.0}.get(mood, mood)


def pond(c, t, mood="day"):
    k = mood_k(mood)
    if k < 1:
        paint(c, _cached("pond0", lambda: _pond_still(False)))
    if k > 0:
        paint(c, _cached("pond1", lambda: _pond_still(True)), k)
    _surface_light(c, t, lerp(0.55, 1.0, k), tuple(lerp(a, b, k) for a, b in zip((0.75, 0.87, 1.0), (1.0, 1.0, 0.86))))
    _shafts(c, t, lerp(0.7, 1.35, k), tuple(lerp(a, b, k) for a, b in zip((0.62, 0.78, 1.0), (1.0, 0.98, 0.70))))


def specks(c, t, n=46, seed=4, a=0.5, flow=10.0, y0=250, y1=1650, col=(1, 1, 0.9)):
    r = rng(seed)
    for i in range(n):
        x = (r.uniform(0, W) + flow * t * r.uniform(0.5, 1.3) + 9 * math.sin(t * 0.8 + i)) % (W + 40) - 20
        y = y0 + (r.uniform(0, y1 - y0) + 5 * t * r.uniform(-1, 1) + 8 * math.sin(t * 0.6 + 2 * i)) % (y1 - y0)
        c.arc(x, y, r.uniform(1.2, 3.6), 0, TAU)
        c.set_source_rgba(*col, a * r.uniform(0.3, 1.0))
        c.fill()


# ================================================================ a drop of pond water, very close
def _micro_still():
    n = _noise(8, ((4, 1.0), (9, 0.5), (20, 0.2)))
    h, w = n.shape
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    y, x = y / h, x / w
    k = _step(0, 1, np.clip(0.55 * y + 0.35 * (1 - x) + 0.35 * (n - 0.5) + 0.08, 0, 1))[..., None]
    out = _rgb("#e8f2bd") * (1 - k) + _rgb("#3f7f6d") * k
    g = np.exp(-(((x - 0.86) / 0.5) ** 2 + ((y - 0.06) / 0.30) ** 2))[..., None]
    out = out + g * (_rgb("#fffde0") - out) * 0.8
    s = _from_array(out)
    blob = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, HH)
    c = cairo.Context(blob)
    r = rng(17)
    for _ in range(26):
        ellipse(c, r.uniform(0, W), r.uniform(200, HH), r.uniform(20, 90), r.uniform(14, 60), r.uniform(0, 3))
        c.set_source_rgba(*hexc(r.choice(("#8cbf62", "#d6e69a", "#5d9a6f", "#b39a5a")))[:3], r.uniform(0.12, 0.30))
        c.fill()
    paint(cairo.Context(s), _blur(blob, 18))
    return s


def micro(c, t):
    paint(c, _cached("micro", _micro_still))
    c.save()
    c.set_operator(cairo.OPERATOR_SCREEN)
    for i in range(6):
        a = 2.15 + 0.12 * i + 0.02 * math.sin(t * 0.5 + i)
        x0, y0 = 1010, 120
        w = 0.030 + 0.012 * math.sin(i * 2.2)
        g = cairo.RadialGradient(x0, y0, 80, x0, y0, 1650)
        g.add_color_stop_rgba(0, 1, 0.98, 0.72, 0.30 * (0.7 + 0.3 * math.sin(t * 0.8 + i)))
        g.add_color_stop_rgba(1, 1, 0.98, 0.72, 0)
        c.move_to(x0, y0)
        c.line_to(x0 + 1900 * math.cos(a - w), y0 + 1900 * math.sin(a - w))
        c.line_to(x0 + 1900 * math.cos(a + w), y0 + 1900 * math.sin(a + w))
        c.close_path()
        c.set_source(g)
        c.fill()
    c.restore()
    r = rng(12)
    for i in range(34):
        x = (r.uniform(0, W) - 14 * t * r.uniform(0.4, 1.4)) % (W + 60) - 30
        y = (r.uniform(0, HH) + 10 * t * r.uniform(-1, 1)) % HH
        q = r.uniform(3, 11)
        ellipse(c, x, y, q, q * r.uniform(0.6, 1), r.uniform(0, 3) + 0.2 * t)
        c.set_source_rgba(*hexc(r.choice(("#a98c4c", "#5f8f46", "#ffffff")))[:3], r.uniform(0.15, 0.40))
        c.fill()


# ================================================================ jelly, seen close (round one big egg)
def jelly_close(c, t, green=0.0, light=0.5):
    """The thick clear jelly between the eggs: pond light through it, soft folds, the pale round shapes of neighbouring eggs."""
    def still():
        n = _noise(14, ((3, 1.0), (7, 0.5), (15, 0.25)))
        h, w = n.shape
        y, x = np.mgrid[0:h, 0:w].astype(np.float32)
        y, x = y / h, x / w
        k = np.clip(0.80 * y + 0.5 * (n - 0.5) + 0.06, 0, 1)[..., None]
        out = _rgb("#e2f1e6") * (1 - k) + _rgb("#5d939b") * k
        return _from_array(out)
    paint(c, _cached("jelly", still))
    for i, (x, y, r) in enumerate(((60, 420, 250), (1050, 350, 270), (-20, 1180, 290), (1110, 1250, 280), (300, 1780, 300), (860, 1830, 270), (560, 150, 230))):
        x, y = x + 5 * math.sin(t * 0.5 + i), y + 5 * math.sin(t * 0.4 + 2 * i)
        g = cairo.RadialGradient(x, y, r * 0.2, x, y, r)
        gg = mix((1, 1, 0.9, 1), hexc("#8fc24a"), green)
        g.add_color_stop_rgba(0, *gg[:3], 0.05 + 0.10 * green)
        g.add_color_stop_rgba(0.85, *gg[:3], 0.12 + 0.24 * green)
        g.add_color_stop_rgba(0.97, 1, 1, 0.92, 0.34)
        g.add_color_stop_rgba(1, 1, 1, 0.92, 0)
        c.arc(x, y, r, 0, TAU)
        c.set_source(g)
        c.fill()
    r = rng(6)
    for i in range(16):                                                      # soft folds in the jelly
        x, y = r.uniform(0, W), r.uniform(200, 1900)
        a = r.uniform(0, TAU)
        c.arc(x, y, r.uniform(80, 260), a, a + r.uniform(0.5, 1.3))
        c.set_source_rgba(1, 1, 0.93, 0.16)
        c.set_line_width(r.uniform(5, 16))
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()
    _shafts(c, t, 2.0 * light, (1.0, 0.98, 0.72))


# ================================================================ the baby's own cells
def _tissue_cells(n=13, seed=77):
    """Irregular cells: places of a wobbly grid, each cut off halfway to its neighbours. Cell 0 sits on (0, 0)."""
    r = rng(seed)
    pts = []
    for j in range(-n, n + 1):
        for i in range(-n, n + 1):
            x, y = (i + (0.5 if j % 2 else 0)) * 200, j * 174
            if (i, j) != (0, 0):
                x, y = x + r.uniform(-34, 34), y + r.uniform(-34, 34)
            pts.append((x, y))
    pts.sort(key=lambda p: p[0] ** 2 + p[1] ** 2)
    cells = []
    for k, (x, y) in enumerate(pts):
        if math.hypot(x, y) > (n - 1) * 178:
            continue
        pol = [(x + 400 * math.cos(TAU * i / 24), y + 400 * math.sin(TAU * i / 24)) for i in range(24)]
        for m, (a, b) in enumerate(pts):
            if m == k or abs(a - x) > 520 or abs(b - y) > 520:
                continue
            mx, my, nx, ny = (x + a) / 2, (y + b) / 2, a - x, b - y
            new = []
            for (x0, y0), (x1, y1) in zip(pol, pol[1:] + pol[:1]):
                d0, d1 = (x0 - mx) * nx + (y0 - my) * ny, (x1 - mx) * nx + (y1 - my) * ny
                if d0 <= 0:
                    new.append((x0, y0))
                if d0 * d1 < 0:
                    e = d0 / (d0 - d1)
                    new.append((x0 + (x1 - x0) * e, y0 + (y1 - y0) * e))
            pol = new
        # round the corners: walk along the edge and pull it a little towards the middle
        out = []
        for (x0, y0), (x1, y1) in zip(pol, pol[1:] + pol[:1]):
            L = math.hypot(x1 - x0, y1 - y0)
            if L < 14:
                out.append(((x0 + x1) / 2, (y0 + y1) / 2))
                continue
            for e in (0.12, 0.5, 0.88):
                out.append((x0 + (x1 - x0) * e, y0 + (y1 - y0) * e))
        cells.append((x, y, [(x + (px - x) * 0.985, y + (py - y) * 0.985) for px, py in out], r.random()))
    return cells


NUCLEUS = (44, -40)                                                           # in cell 0, cell units


def tissue(c, cx, cy, s, t, algae=(), hero=None, a=1.0, stress=0.0):
    """algae = indices of cells that have a plain alga inside; hero = callable(c, x, y, r) that draws the one in cell 0."""
    from characters import matcha
    cells = _cached("cells", _tissue_cells)
    c.save()
    if a < 1:
        c.push_group()
    c.rectangle(0, 0, W, HH)
    c.set_source_rgba(*hexc("#c98f7c"))
    c.fill()
    for k, (x, y, pol, q) in enumerate(cells):
        X, Y = cx + x * s, cy + y * s
        if X < -190 * s or X > W + 190 * s or Y < -190 * s or Y > HH + 190 * s:
            continue
        wob = [(cx + px * s * (1 + 0.006 * math.sin(t * 1.1 + k + i)), cy + py * s * (1 + 0.006 * math.sin(t * 0.9 + 2 * k + i))) for i, (px, py) in enumerate(pol)]
        smooth_path(c, wob, closed=True)
        g = cairo.RadialGradient(X - 25 * s, Y - 30 * s, 4 * s, X, Y, 125 * s)
        c0 = mix(hexc("#fbe3d2"), hexc("#f3cdb8"), q)
        g.add_color_stop_rgba(0, *mix(c0, (1, 1, 1, 1), 0.35)[:3], 1)
        g.add_color_stop_rgba(0.7, *c0[:3], 1)
        g.add_color_stop_rgba(1, *mix(c0, hexc("#d58f78"), 0.6)[:3], 1)
        c.set_source(g)
        c.fill_preserve()
        c.set_source_rgba(*hexc("#9a5646")[:3], 0.9)
        c.set_line_width(max(1.2, 2.6 * s))
        c.stroke()
        big = clamp((s - 1.1) / 1.0)
        if big > 0:                                                              # grains and little power stations only show from close up
            r = rng(500 + k)
            for i in range(26):
                th, d = r.uniform(0, TAU), 78 * math.sqrt(r.random())
                px, py = X + math.cos(th) * d * s, Y + math.sin(th) * d * s
                if i % 3 == 0:
                    ang = r.uniform(0, 3) + 0.1 * math.sin(t + i)
                    ellipse(c, px, py, 9 * s, 4.4 * s, ang)
                    c.set_source_rgba(*hexc("#e59a6c")[:3], 0.85 * big)
                    c.fill_preserve()
                    c.set_source_rgba(*hexc("#a85a3c")[:3], 0.8 * big)
                    c.set_line_width(0.9 * s)
                    c.stroke()
                else:
                    c.arc(px, py, r.uniform(0.8, 1.8) * s, 0, TAU)
                    c.set_source_rgba(*hexc("#c07a64")[:3], 0.45 * big)
                    c.fill()
        nx, ny = (X + NUCLEUS[0] * s, Y + NUCLEUS[1] * s) if k == 0 else (X + 18 * math.sin(k * 2.2) * s, Y + 16 * math.cos(k * 1.7) * s)
        ellipse(c, nx, ny, 31 * s, 29 * s, 0.3)
        g = cairo.RadialGradient(nx - 8 * s, ny - 10 * s, 1, nx, ny, 33 * s)
        g.add_color_stop_rgba(0, *hexc("#c9a3cf")[:3], 1)
        g.add_color_stop_rgba(1, *hexc("#94699f")[:3], 1)
        c.set_source(g)
        c.fill_preserve()
        c.set_source_rgba(*hexc("#5f3d6b")[:3], 0.9)
        c.set_line_width(max(1.0, 1.8 * s))
        c.stroke()
        ellipse(c, nx + 6 * s, ny + 5 * s, 9 * s, 8 * s)
        c.set_source_rgba(*hexc("#6f467c")[:3], 0.75)
        c.fill()
        if k in algae:
            matcha.draw_sister(c, X - 34 * s + 2 * math.sin(t + k) * s, Y + 38 * s, 27 * s, k, light=0.2 * (1 - stress), stress=round(stress, 1))
        if k == 0 and hero:
            hero(c, X - 30 * s, Y + 24 * s, 43 * s)
    if a < 1:
        c.pop_group_to_source()
        c.paint_with_alpha(a)
    c.restore()


# ================================================================ the edge of the pond in autumn
GROUND = 1262                                                                 # she walks along this line, on the near shore
FAR = 1128                                                                    # the far bank


def SHORE(x):
    """Where the near edge of the pond runs: behind her on the right, curving down past her feet on the left."""
    k = max(0.0, 1 - x / 560)
    return 1216 - 10 * math.sin(x * 0.006) + 268 * k ** 2.1 + 5 * math.sin(x * 0.031) + 3 * math.sin(x * 0.083)


def _shore_still():
    h, w = HH // 8, W // 8
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    y, x = y / h, x / w
    k = _step(0.05, 0.62, y)[..., None]
    out = _rgb("#f5dfa4") * (1 - k) + _rgb("#c98a4a") * k
    g = np.exp(-(((x - 0.25) / 0.45) ** 2 + ((y - 0.30) / 0.22) ** 2))[..., None]
    out = out + g * (_rgb("#fff4cf") - out) * 0.75
    s = _from_array(out)
    c = cairo.Context(s)
    far = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, HH)
    f = cairo.Context(far)
    r = rng(44)
    for i in range(13):                                                      # tree trunks and autumn leaves, far away
        x0, wd = r.uniform(0, W), r.uniform(22, 64)
        f.rectangle(x0, 0, wd, 1260)
        f.set_source_rgba(*hexc(r.choice(("#7a5638", "#8c6a48", "#9c7a55")))[:3], r.uniform(0.35, 0.65))
        f.fill()
    for i in range(130):
        ellipse(f, r.uniform(-40, W + 40), r.uniform(60, 820) ** 1.0, r.uniform(26, 80), r.uniform(20, 54), r.uniform(0, 3))
        f.set_source_rgba(*hexc(r.choice(("#d98a35", "#e8b04a", "#c4622c", "#b98f3e", "#a9a046")))[:3], r.uniform(0.25, 0.55))
        f.fill()
    paint(c, _blur(far, 22))
    bank = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, HH)                     # far bank, out of focus
    f = cairo.Context(bank)
    f.move_to(0, HH)
    for i in range(29):
        f.line_to(i * 40, FAR - 44 + 12 * math.sin(i * 0.9) + 7 * math.sin(i * 2.3))
    f.line_to(W, HH)
    f.close_path()
    f.set_source_rgba(*hexc("#8f6a3a")[:3], 1)
    f.fill()
    for i in range(70):
        ellipse(f, r.uniform(0, W), FAR - r.uniform(0, 44), r.uniform(14, 40), r.uniform(6, 13), 0)
        f.set_source_rgba(*hexc(r.choice(("#b9702f", "#c9a14a", "#8a8a3c", "#a4502a")))[:3], 0.6)
        f.fill()
    paint(c, _blur(bank, 7))
    return s


AUTUMN = ("#b9702f", "#d08a3a", "#8f5228", "#c9a14a", "#a4502a", "#7b5a34")


def _pond_path(c, dy=0.0):
    c.move_to(-60, FAR)
    c.line_to(W + 60, FAR)
    for i in range(61):
        x = W + 60 - i * (W + 120) / 60
        c.line_to(x, SHORE(x) + dy)
    c.close_path()


def _shore_ground():
    """The near shore: leaf litter that comes towards us, then the pond laid on top with a soft wet edge and the trees mirrored in it."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, HH)
    c = cairo.Context(s)
    g = cairo.LinearGradient(0, 1180, 0, HH)
    g.add_color_stop_rgba(0, *hexc("#8d6a38"))
    g.add_color_stop_rgba(0.35, *hexc("#6f4c28"))
    g.add_color_stop_rgba(1, *hexc("#4a3019"))
    c.set_source(g)
    c.rectangle(0, 1170, W, HH)
    c.fill()
    r = rng(46)
    for row in range(15):                                                     # leaves everywhere, small far away, big near us
        u = row / 14
        yy = lerp(1200, HH - 10, u ** 1.5)
        for i in range(int(lerp(40, 9, u ** 0.7))):
            leaf(c, r, r.uniform(-50, W + 50), yy + r.uniform(-14, 14) * (1 + 2 * u), lerp(34, 205, u) * r.uniform(0.8, 1.2), r.uniform(0, TAU),
                 [("#" + "".join(f"{int(clamp(v) * 255):02x}" for v in mix(hexc(q), hexc("#5a3c20"), 0.30 - 0.15 * u)[:3])) for q in AUTUMN], 1.0, flat=0.50)
    wet = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, HH)                      # dark wet earth along the edge
    f = cairo.Context(wet)
    _pond_path(f, 20)
    f.set_source_rgba(0.16, 0.10, 0.05, 0.75)
    f.fill()
    paint(c, _blur(wet, 14))
    water = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, HH)
    f = cairo.Context(water)
    f.save()
    f.translate(0, 2 * FAR)                                                   # the trees upside down
    f.scale(1, -1)
    f.set_source_surface(_blur(_cached("shore", _shore_still), 30), 0, 0)
    f.paint()
    f.restore()
    g = cairo.LinearGradient(0, FAR, 0, 1500)
    g.add_color_stop_rgba(0, *hexc("#5f9a98")[:3], 0.62)
    g.add_color_stop_rgba(0.4, *hexc("#2f7f88")[:3], 0.80)
    g.add_color_stop_rgba(1, *hexc("#1c5a68")[:3], 0.92)
    f.set_source(g)
    f.paint()
    shape = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, HH)
    f2 = cairo.Context(shape)
    _pond_path(f2)
    f2.set_source_rgba(1, 1, 1, 1)
    f2.fill()
    c.set_source_surface(water, 0, 0)
    c.mask_surface(_blur(shape, 5), 0, 0)
    for wd, al in ((11, 0.25), (3.6, 0.85)):                                  # the bright waterline
        for i in range(81):
            x = -20 + i * (W + 40) / 80
            (c.line_to if i else c.move_to)(x, SHORE(x) - 3)
        c.set_source_rgba(0.86, 0.97, 0.95, al)
        c.set_line_width(wd)
        c.stroke()
    for i in range(330):                                                      # moss and short grass along the water's edge
        x = r.uniform(330, W + 20)
        y = SHORE(x) + abs(r.gauss(0, 13)) + 3
        h = r.uniform(9, 24)
        c.move_to(x, y)
        c.curve_to(x - 2, y - h * 0.5, x + r.uniform(-7, 7), y - h * 0.8, x + r.uniform(-8, 8), y - h)
        c.set_source_rgba(*hexc(r.choice(("#7f9a3a", "#98b24a", "#5f7a2c", "#b3a94c")))[:3], 0.95)
        c.set_line_width(r.uniform(2.6, 4.6))
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()
    return s


def shore(c, t):
    """Trees, pond and ground. Draw her after it, then shore_water() so the water lies over her feet."""
    paint(c, _cached("shore", _shore_still))
    paint(c, _cached("ground", _shore_ground))
    c.save()
    _pond_path(c)
    c.clip()
    r = rng(61)
    for i in range(30):                                                       # light lying on the water
        x, u = r.uniform(-20, W), r.random()
        y = lerp(FAR + 8, 1440, u ** 1.4)
        ellipse(c, x + 12 * math.sin(t * 0.8 + i), y, r.uniform(26, 80) * (0.6 + u), 1.6 + 1.6 * u, 0)
        c.set_source_rgba(1, 0.95, 0.78, 0.34 * (0.55 + 0.45 * math.sin(t * 1.5 + i * 2)))
        c.fill()
    for i, (x, y, L) in enumerate(((520, 1158, 34), (820, 1172, 40), (190, 1196, 48), (60, 1330, 78), (980, 1150, 30), (330, 1150, 30))):   # fallen leaves afloat
        c.save()
        c.translate(x + 9 * math.sin(t * 0.4 + i), y + 2 * math.sin(t * 1.1 + i))
        c.scale(1, 0.42)
        maple_leaf(c, 0, 0, L, i * 1.3 + 0.1 * math.sin(t * 0.5 + i), AUTUMN[i % 5])
        c.restore()
    c.restore()


def shore_water(c, t, who, x0, x1):
    """The pond over whatever stands in it: who(c) draws her again as a mirror picture; x0..x1 = how far her body reaches."""
    c.save()
    _pond_path(c)
    c.clip()
    c.rectangle(-60, GROUND - 14, W + 120, 400)
    c.clip()
    c.push_group()
    paint(c, _cached("ground", _shore_ground))
    c.pop_group_to_source()
    c.paint_with_alpha(0.80)
    c.save()                                                                  # her mirror picture, faint and trembling
    c.translate(3 * math.sin(t * 2.2), GROUND - 12)
    c.scale(1, -0.7)
    c.translate(0, -(GROUND - 12))
    c.push_group()
    who(c)
    c.pop_group_to_source()
    c.paint_with_alpha(0.26)
    c.restore()
    edge = min(x1, next((x for x in range(0, W) if SHORE(x) < GROUND - 8), W))
    if edge > x0:
        for i in range(4):                                                    # rings where she comes out of the water
            k = (t * 0.60 + i / 4) % 1
            ellipse(c, (max(x0, -40) + edge) / 2, GROUND - 4, (edge - max(x0, -40)) / 2 + 90 * k, 9 + 32 * k, 0)
            c.set_source_rgba(0.92, 1, 0.98, 0.85 * (1 - k))
            c.set_line_width(3.6)
            c.stroke()
    c.restore()


def falling_leaves(c, t, n=9, seed=3):
    r = rng(seed)
    for i in range(n):
        sp = r.uniform(80, 130)
        y = (r.uniform(0, 1400) + sp * t) % 1500 - 60
        x = r.uniform(0, W) + 70 * math.sin(t * r.uniform(0.7, 1.2) + i)
        if y > FAR - 10:
            continue
        maple_leaf(c, x, y, r.uniform(46, 70), 1.2 * math.sin(t * 1.1 + i) + i, r.choice(("#e0912f", "#d2602a", "#e9b64c")), 0.95)


# ================================================================ the forest floor from above, on a rainy night
TILE = 2400


def _litter_tile():
    """A tall strip of wet leaves that repeats every TILE px."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, TILE)
    c = cairo.Context(s)
    c.set_source_rgba(*hexc("#241c16"))
    c.paint()
    r = rng(91)
    cols = []
    for q in LEAVES:
        m = mix(hexc(q), hexc("#4a5568"), 0.30)
        cols.append("#" + "".join(f"{int(clamp(v * 0.98) * 255):02x}" for v in m[:3]))
    for layer in range(3):
        for i in range((150, 120, 70)[layer]):
            x, y, L, a = r.uniform(-60, W + 60), r.uniform(0, TILE), r.uniform(110, 190) * (0.85 + 0.12 * layer), r.uniform(0, TAU)
            dim = [mix(hexc(q), (0.10, 0.075, 0.06, 1), (0.60, 0.38, 0.14)[layer]) for q in cols]
            dim = ["#" + "".join(f"{int(clamp(v) * 255):02x}" for v in q[:3]) for q in dim]
            st = r.getstate()
            for dy in (-TILE, 0, TILE):                                      # so the top and bottom edges match
                if -200 < y + dy < TILE + 200:
                    r.setstate(st)
                    c.save()
                    c.translate(5, 8)
                    ellipse(c, x, y + dy, L * 0.42, L * 0.26, a)
                    c.set_source_rgba(0.02, 0.03, 0.06, 0.30)
                    c.fill()
                    c.restore()
                    leaf(c, r, x, y + dy, L, a, dim)
    for i in range(26):                                                      # wet shine and twigs
        x, y, a = r.uniform(0, W), r.uniform(60, TILE - 60), r.uniform(0, TAU)
        c.move_to(x, y)
        c.curve_to(x + 40 * math.cos(a), y + 40 * math.sin(a), x + 80 * math.cos(a + 0.2), y + 80 * math.sin(a + 0.2), x + 130 * math.cos(a), y + 130 * math.sin(a))
        c.set_source_rgba(*hexc("#17110c")[:3], 0.9)
        c.set_line_width(r.uniform(4, 9))
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()
    for i in range(240):
        ellipse(c, r.uniform(0, W), r.uniform(0, TILE), r.uniform(3, 13), r.uniform(1.5, 4), r.uniform(0, 3))
        c.set_source_rgba(0.78, 0.89, 1.0, r.uniform(0.10, 0.38))
        c.fill()
    return s


def litter_night(c, t, scroll=0.0, edge=None):
    """scroll = how far the ground has moved down the picture (px); edge = y of the pond's rim, water above it."""
    s = _cached("litter", _litter_tile)
    y0 = scroll % TILE - TILE
    while y0 < HH:
        c.set_source_surface(s, 0, y0)
        c.paint()
        y0 += TILE
    if edge is not None and edge > -60:
        pts = [(x, edge + 26 * math.sin(x * 0.008 + 0.6) + 9 * math.sin(x * 0.027)) for x in range(-20, W + 41, 20)]
        for off, a in ((26, 0.30), (12, 0.35)):                              # wet mud at the rim
            c.move_to(-20, -10)
            for x, y in pts:
                c.line_to(x, y + off)
            c.line_to(W + 40, -10)
            c.close_path()
            c.set_source_rgba(0.07, 0.05, 0.035, a)
            c.fill()
        c.save()
        c.move_to(-20, -10)
        for p in pts:
            c.line_to(*p)
        c.line_to(W + 40, -10)
        c.close_path()
        g = cairo.LinearGradient(0, edge, 0, edge - 900)
        g.add_color_stop_rgba(0, *hexc("#3d7590")[:3], 0.80)
        g.add_color_stop_rgba(0.25, *hexc("#275a78")[:3], 0.95)
        g.add_color_stop_rgba(1, *hexc("#183f5c")[:3], 1)
        c.set_source(g)
        c.fill()
        c.restore()
        for j, (wd, al) in enumerate(((7, 0.35), (2.5, 0.8))):
            c.move_to(*pts[0])
            for p in pts[1:]:
                c.line_to(*p)
            c.set_source_rgba(0.74, 0.88, 1.0, al)
            c.set_line_width(wd)
            c.stroke()


def rain_top(c, t, edge=None, scroll=0.0, n=130):
    """Drops land all over: small splashes on the leaves, rings on the water."""
    r = rng(71)
    for i in range(n):
        per = r.uniform(0.7, 1.3)
        k = (t / per + r.random()) % 1.0
        j = int(t / per + r.random())
        q = rng(1000 * i + j)
        x, y = q.uniform(0, W), q.uniform(150, 1800)
        wet = edge is not None and y < edge - 10
        if wet:
            for m in range(2):
                e = k - 0.14 * m
                if 0 < e < 1:
                    c.arc(x, y, 8 + 74 * e, 0, TAU)
                    c.set_source_rgba(0.80, 0.92, 1.0, 0.6 * (1 - e))
                    c.set_line_width(2.6)
                    c.stroke()
        elif k < 0.50:
            e = k / 0.50
            c.arc(x, y, 5 + 24 * e, 0, TAU)                                   # a small splash ring on the leaf
            c.set_source_rgba(0.82, 0.92, 1.0, 0.75 * (1 - e))
            c.set_line_width(2.4)
            c.stroke()
            for m in range(4):                                                # a few droplets, thrown unevenly
                a, far = q.uniform(0, TAU), q.uniform(14, 62)
                c.arc(x + math.cos(a) * far * e, y + math.sin(a) * far * e, q.uniform(1.6, 3.4) * (1 - 0.7 * e), 0, TAU)
                c.set_source_rgba(0.88, 0.96, 1.0, 0.95 * (1 - e))
                c.fill()
    for i in range(95):                                                      # streaks falling past the camera
        sp = r.uniform(1500, 2200)
        y = (r.uniform(0, 2300) + sp * t) % 2300 - 100
        x = r.uniform(0, W) + (y - 1000) * 0.03
        ln = r.uniform(90, 190)
        g = cairo.LinearGradient(x, y, x - 6, y - ln)
        g.add_color_stop_rgba(0, 0.86, 0.95, 1.0, r.uniform(0.40, 0.70))
        g.add_color_stop_rgba(1, 0.86, 0.95, 1.0, 0)
        c.move_to(x, y)
        c.line_to(x - 6, y - ln)
        c.set_source(g)
        c.set_line_width(3.4)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()


def sunbeams(c, t, k):
    """The sun comes out: a warm glow from the upper right and clear broad beams over everything."""
    if k <= 0:
        return
    c.save()
    c.set_operator(cairo.OPERATOR_SCREEN)
    x0, y0 = 900, 150
    g = cairo.RadialGradient(x0, y0, 20, x0, y0, 1250)
    g.add_color_stop_rgba(0, 1, 0.96, 0.66, 0.80 * k)
    g.add_color_stop_rgba(0.30, 1, 0.94, 0.60, 0.30 * k)
    g.add_color_stop_rgba(1, 1, 0.94, 0.60, 0)
    c.set_source(g)
    c.paint()
    for i in range(6):
        a = 1.72 + 0.21 * i + 0.025 * math.sin(t * 0.6 + i)
        al = k * (0.42 + 0.12 * math.sin(t * 0.9 + 2 * i))
        for j in range(4):
            w = (0.062 + 0.016 * math.sin(i * 2.2)) * (1 - 0.22 * j)
            g = cairo.RadialGradient(x0, y0, 60, x0, y0, 1750)
            g.add_color_stop_rgba(0, 1, 0.97, 0.72, al * 0.42)
            g.add_color_stop_rgba(1, 1, 0.97, 0.72, 0)
            c.move_to(x0, y0)
            c.line_to(x0 + 1900 * math.cos(a - w), y0 + 1900 * math.sin(a - w))
            c.line_to(x0 + 1900 * math.cos(a + w), y0 + 1900 * math.sin(a + w))
            c.close_path()
            c.set_source(g)
            c.fill()
    c.restore()


# ================================================================ an old notebook
def _notebook_still():
    n = _noise(55, ((5, 1.0), (14, 0.6), (50, 0.35)))
    k = n[..., None]
    h, w = n.shape
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    ed = np.minimum(np.minimum(x / w, 1 - x / w), np.minimum(y / h, 1 - y / h))
    d = (1 - _step(0.0, 0.14, ed))[..., None]
    out = _rgb("#f1e2bd") * (1 - 0.35 * k) + _rgb("#d9bf8a") * 0.35 * k
    out = out * (1 - 0.38 * d) + _rgb("#a27c47") * 0.38 * d
    s = _from_array(out)
    c = cairo.Context(s)
    for i in range(30):
        c.move_to(0, 300 + 62 * i)
        c.line_to(W, 302 + 62 * i)
        c.set_source_rgba(*hexc("#8a6a44")[:3], 0.14)
        c.set_line_width(2)
        c.stroke()
    return s


def notebook(c):
    paint(c, _cached("notebook", _notebook_still))
