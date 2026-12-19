"""The reef of episode 034, at every size. World size W x HH (screen y = world y - 170).

water(t, warm)          clear shallow sea looking along: the bright surface from below, shafts of light, blue distance (numpy, moving)
Reef().draw(c, t, white, scroll)   a whole reef: far haze, back ridge, middle and front corals. white = 0..1, or f(x, y) -> 0..1 per coral
                        (0 full colour, 1 bleached). Every coral is a cached picture in both states, so a frame stays cheap.
close(c, t, ...)        the soft, out-of-focus water and coral behind a very close view of a few polyps
tissue(c, t, ...)       a cut through Sherbet's skin: sea and light above, her clear outer layer (where her pink sits), the inner layer
                        whose cells hold the algae. CELL(i) gives the middle of inner cell i
orbit(h, pitch, ...)    the Great Barrier Reef from above: h = height in km. Every pixel is worked out, so the move is unbroken
fish, school, bits, shafts, diver, thermometer, thumb, rice, sugar: small things

Colour code of the episode: golden brown = algae, pink and purple = Sherbet's own pigment, white = bare stone. Rock, fish and water
never use those three.
"""
import math

import cairo
import numpy as np
from PIL import Image, ImageFilter

from characters import sherbet
from engine.backgrounds import HH
from engine.core import TAU, W, Palette, clamp, ease, ellipse, hexc, lerp, mix, prog, rng, rounded_rect

Q = 4
GW, GH = W // Q, HH // Q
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


def _grid():
    y, x = np.mgrid[0:GH, 0:GW].astype(np.float32)
    return (x + 0.5) * Q, (y + 0.5) * Q


def _surface(rgb):
    h, w = rgb.shape[:2]
    noise = _cached(("noise", w, h), lambda: np.random.default_rng(34).uniform(-0.9, 0.9, (h, w, 1)).astype(np.float32))
    px = np.empty((h, w, 4), np.uint8)
    px[..., :3] = np.clip(rgb[..., ::-1] * 255 + noise + 0.5, 0, 255)
    px[..., 3] = 255
    return cairo.ImageSurface.create_for_data(bytearray(px.tobytes()), cairo.FORMAT_ARGB32, w, h, w * 4)


def _alpha_surface(a, col):
    """float alpha map (h, w) in one colour -> premultiplied surface."""
    h, w = a.shape
    px = np.empty((h, w, 4), np.uint8)
    a = np.clip(a, 0, 1)
    for k, v in enumerate((col[2], col[1], col[0], 1.0)):
        px[..., k] = np.floor(a * v * 255)
    return cairo.ImageSurface.create_for_data(bytearray(px.tobytes()), cairo.FORMAT_ARGB32, w, h, w * 4)


def _up(a):
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    return np.asarray(im.resize((W, HH), Image.BICUBIC), np.float32) / 255


def blur(surf, f=5, sig=2.0):
    """A surface out of focus."""
    w, h = surf.get_width(), surf.get_height()
    sm = cairo.ImageSurface(cairo.FORMAT_ARGB32, w // f, h // f)
    cc = cairo.Context(sm)
    cc.scale(1 / f, 1 / f)
    cc.set_source_surface(surf, 0, 0)
    cc.get_source().set_filter(cairo.FILTER_BEST)
    cc.paint()
    sm.flush()
    sd = sm.get_stride()
    im = Image.frombuffer("RGBA", (w // f, h // f), bytes(sm.get_data()), "raw", "RGBA", sd, 1).filter(ImageFilter.GaussianBlur(sig))
    big = im.resize((w, h), Image.BILINEAR)
    return cairo.ImageSurface.create_for_data(bytearray(big.tobytes()), cairo.FORMAT_ARGB32, w, h, w * 4)


def rad(c, x, y, r, stops):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    for o, col, a in stops:
        g.add_color_stop_rgba(o, *(hexc(col) if isinstance(col, str) else col)[:3], a)
    c.arc(x, y, r, 0, TAU)
    c.set_source(g)
    c.fill()


# ================================================================ water
def _waves(seed, n, lo, hi):
    r = np.random.default_rng(seed)
    out = []
    for i in range(n):
        lam = lo * (hi / lo) ** ((i + 0.5 * r.random()) / n)
        a = 0.7 + i * 2.39996
        k = TAU / lam
        out.append((k * math.cos(a), k * math.sin(a), math.sqrt(k) * 7.0, (lam / hi) ** 0.12 / n ** 0.5, r.uniform(0, TAU)))
    return out


SURF_Y = 560
SIDE = _waves(8, 12, 130, 1500)
NET = _waves(21, 8, 120, 300)
SUN = (600, 150)


def _geo():
    X, Y = _grid()
    z = 560.0 / np.maximum(SURF_Y - Y, 5.0)
    px, pz = (X - 540) * z, z * 900
    fade = [np.clip(TAU / math.hypot(kx, ky) / (Q * 3.2 * z * np.maximum(z * 0.55, 1)), 0, 1) ** 1.5 for kx, ky, *_ in SIDE]
    sp = [(kx * px + ky * pz + p) for kx, ky, w, a, p in SIDE]
    e2 = np.maximum(Y - 640, 8.0)                              # the net of light on the reef below
    z2 = 620.0 / e2
    qx, qz = (X - 540) * np.clip(z2, 0.62, 3) * 1.25, np.minimum(z2, 6) * 700 - Y * 0.75
    nf = [np.clip(TAU / math.hypot(kx, ky) / (Q * 3.0 * z2), 0, 1) for kx, ky, *_ in NET]
    np_ = [(kx * qx + ky * qz + p) for kx, ky, w, a, p in NET]
    return dict(X=X, Y=Y, fade=fade, sp=sp, nf=nf, np_=np_, ang=np.arctan2(X - SUN[0], Y + 620))


CLEAR = dict(surf=((0, "#2e9ec0"), (0.30, "#5fc1d2"), (0.55, "#a2e2e4"), (0.78, "#e5faf4"), (1, "#fffff6")), water=("#7fd3de", "#2f9cc0", "#176a98"))
WARM = dict(surf=((0, "#4fa3ac"), (0.30, "#86c3ba"), (0.55, "#c4e0c4"), (0.78, "#f5f3d6"), (1, "#fffbe8")), water=("#a6d6c6", "#5da9ae", "#357f90"))


def water(t, warm=0.0, sun=1.0):
    G = _cached("geo", _geo)
    X, Y = G["X"], G["Y"]
    sx, sz = np.zeros_like(X), np.zeros_like(X)
    for (kx, ky, w, a, p), g, f in zip(SIDE, G["sp"], G["fade"]):
        s = a * f * np.cos(g - w * t)
        d = math.hypot(kx, ky)
        sx += s * kx / d
        sz += s * ky / d
    mx, my = (X - SUN[0]) / 1000, (Y - SUN[1]) / 1000
    d2 = (mx + 0.155 * sx) ** 2 + (1.15 * (my + 0.085 * sz)) ** 2
    near = np.exp(-(mx / 0.45) ** 2 - (my / 0.36) ** 2)
    glint = (np.exp(-d2 / (2 * 0.075 ** 2)) + 0.35 * np.exp(-d2 / (2 * 0.195 ** 2))) * near
    steep = _step(SURF_Y - 40, 60, Y + 60 * sz)
    v = 0.14 + 0.62 * steep * np.exp(-(mx / 0.85) ** 2) + 0.16 * (sz + 0.5 * sx) * (0.35 + steep) + 0.62 * glint * sun
    xs = [s[0] for s in CLEAR["surf"]]
    cols = np.array([lerp(_rgb(p[1]), _rgb(q[1]), warm) for p, q in zip(CLEAR["surf"], WARM["surf"])])
    lut = np.stack([np.interp(np.linspace(0, 1, 512), xs, cols[:, j]) for j in range(3)], 1).astype(np.float32)
    surf = lut[(np.clip(v, 0, 1) * 511).astype(np.int32)]
    a, b, d_ = [lerp(_rgb(p), _rgb(q), warm) for p, q in zip(CLEAR["water"], WARM["water"])]
    k = np.clip((Y - SURF_Y + 110) / 1100, 0, 1)[..., None]
    wat = np.where(k < 0.42, a + (b - a) * (k / 0.42), b + (d_ - b) * ((k - 0.42) / 0.58))
    wat = wat * (1 - 0.20 * _step(0.30, 0.80, np.abs(mx))[..., None])
    out = surf + (wat - surf) * _step(SURF_Y - 190, SURF_Y - 8, Y)[..., None]
    sh = _shaft(G, t)
    out = out + (_rgb("#f4ffe9") - out) * (sh * 0.28 * sun)[..., None]
    return _surface(_up(out))


def _shaft(G, t):
    an, Y = G["ang"], G["Y"]
    sh = sum(np.sin(an * f + t * s + p) for f, s, p in ((23, 0.21, 0.4), (37, -0.27, 1.9), (61, 0.33, 4.0), (97, -0.40, 2.2)))
    return np.clip(np.clip(sh / 4 + 0.22, 0, 1) ** 1.2 * 2.2, 0, 1) * np.exp(-(an / 0.40) ** 2) * _step(260, 600, Y) * (1 - _step(850, 1650, Y))


def shafts(c, t, a=0.16):
    """The same shafts of light once more in front of the reef, so it stands in the water and not on it."""
    s = _alpha_surface(_shaft(_cached("geo", _geo), t) * a, (0.96, 1.0, 0.92))
    c.save()
    c.scale(Q, Q)
    c.set_source_surface(s, 0, 0)
    c.paint()
    c.restore()


def light_net(t, a=0.34):
    """Moving net of sunlight, as a quarter-size surface to lay over a coral layer."""
    G = _cached("geo", _geo)
    cu, cv = np.zeros_like(G["X"]), np.zeros_like(G["X"])
    for i, ((kx, ky, w, am, p), g, f) in enumerate(zip(NET, G["np_"], G["nf"])):
        s = f * np.cos(g - w * t * 0.75)
        if i % 2:
            cu += s
        else:
            cv += s
    n = np.exp(-(cu / 0.52) ** 2) + np.exp(-(cv / 0.52) ** 2)
    return _alpha_surface(np.clip(n - 0.30, 0, 1.4) * a * _step(640, 860, G["Y"]) * (1 - 0.8 * _step(1560, 1900, G["Y"])), (1.0, 1.0, 0.90))


# ================================================================ corals (cached pictures)
HAZE = hexc("#3fa5c4")
GOLDS = ("#cf8d22", "#bf7716", "#dfa234", "#b27c26")
PINKS = ("#f76aa6", "#b46be8", "#ee4f98", "#8f68ea", "#fb8ab4")


def _cols(white, gold, pink, pk, d, haze):
    """Colours of one finger: foot, body, tip, shade. white 0/1; pk = share of her own pink; d = 0 back .. 1 front."""
    if white:
        foot, body, tip, dark = hexc("#8fa6b8"), hexc("#dfe7ea"), hexc("#fffef8"), hexc("#6f8ba0")
    else:
        g = hexc(gold)
        p = hexc(pink)
        body = mix(g, p, 0.60 * pk)
        foot = mix(mix(g, hexc("#4a2c10"), 0.55), p, 0.12 * pk)
        tip = mix(mix(g, hexc("#fff0c0"), 0.55), mix(p, hexc("#fff0f6"), 0.35), 0.35 + 0.65 * pk if pk > 0.05 else 0)
        dark = mix(mix(g, hexc("#3a2010"), 0.62), mix(p, hexc("#40204a"), 0.6), 0.35 * pk)
    k = 0.72 + 0.28 * d
    out = []
    for col in (foot, body, tip, dark):
        col = (col[0] * k, col[1] * k, col[2] * (k * 0.6 + 0.4), 1)
        out.append(mix(col, HAZE, haze))
    return out


def finger(c, x0, y0, x1, y1, w, cols, r, knobs=True):
    """One finger of a branching coral, from its foot to its round tip, with the rows of little cups on it."""
    foot, body, tip, dark = cols
    L = math.hypot(x1 - x0, y1 - y0) or 1
    a = math.atan2(y1 - y0, x1 - x0)
    c.save()
    c.translate(x0, y0)
    c.rotate(a)
    b = r.uniform(-0.10, 0.10) * L
    tw = w * 0.60
    c.move_to(0, -w)
    c.curve_to(L * 0.4, -w * 0.98 + b, L * 0.75, -tw * 1.12 + b * 0.4, L - tw, -tw)
    c.curve_to(L + tw * 0.34, -tw, L + tw * 0.34, tw, L - tw, tw)
    c.curve_to(L * 0.75, tw * 1.12 + b * 0.4, L * 0.4, w * 0.98 + b, 0, w)
    c.close_path()
    g = cairo.LinearGradient(0, 0, L, 0)
    g.add_color_stop_rgba(0, *foot)
    g.add_color_stop_rgba(0.45, *body)
    g.add_color_stop_rgba(0.80, *mix(body, tip, 0.35))
    g.add_color_stop_rgba(1, *tip)
    c.set_source(g)
    c.fill_preserve()
    c.save()
    c.clip()
    up = 1 if math.cos(a) >= 0 else -1                            # which flank faces the light
    g = cairo.LinearGradient(0, -w * up, 0, w * up)
    g.add_color_stop_rgba(0, *mix(tip, (1, 1, 1, 1), 0.4)[:3], 0.50)
    g.add_color_stop_rgba(0.42, *tip[:3], 0.0)
    g.add_color_stop_rgba(1, *dark[:3], 0.80)
    c.set_source(g)
    c.paint()
    if knobs and w > 3.2:
        n, m = max(3, int(L / (w * 0.72))), 3
        for i in range(n):
            for j in range(m):
                u, v = (i + 0.5 * (j % 2) + 0.3) / n, (j - (m - 1) / 2) / (m - 1) * 1.45
                ww = lerp(w, tw, u)
                px, py, rr = u * L, v * ww * 0.9 + b * 0.6 * math.sin(u * 3), ww * 0.30
                c.arc(px, py, rr, 0, TAU)
                c.set_source_rgba(*mix(tip, (1, 1, 1, 1), 0.25)[:3], 0.34)
                c.fill()
                c.arc(px - rr * 0.35, py, rr * 0.55, 0, TAU)
                c.set_source_rgba(*dark[:3], 0.42)
                c.fill()
    c.restore()
    c.set_source_rgba(*mix(dark, (0.1, 0.08, 0.2, 1), 0.25)[:3], 0.55)
    c.set_line_width(max(0.8, w * 0.13))
    c.stroke()
    if w > 3:
        c.arc(L - tw * 0.35, -tw * 0.1 * up, tw * 0.34, 0, TAU)      # the bigger cup at the very tip
        c.set_source_rgba(*mix(tip, (1, 1, 1, 1), 0.45)[:3], 0.8)
        c.fill()
    c.restore()


def _bush(c, r, R, white, spec, haze):
    """A dense cushion of upright fingers, seen from the side and a little from above."""
    gold, pink, pk = spec
    ellipse(c, 0, -R * 0.06, R * 0.50, R * 0.20)
    c.set_source_rgba(*mix(hexc("#3a2a30") if not white else hexc("#66798c"), HAZE, haze)[:3], 1)
    c.fill()
    fs = []
    n = 92
    for i in range(n):
        q = math.sqrt((i + 0.5) / n)
        th = i * 2.39996
        u, v = q * math.cos(th), q * math.sin(th)                # place on the round cushion; v: -1 far .. 1 near
        fs.append((v, u, r.uniform(0.86, 1.12), r.uniform(-0.06, 0.06)))
    for v, u, k, e in sorted(fs):
        d = (v + 1) / 2
        x0, y0 = u * R * 0.50, v * R * 0.18 - R * 0.10
        a = -math.pi / 2 + u * 0.98 + e + 0.10 * v * u
        L = R * (0.62 - 0.12 * abs(u)) * k * (1 - 0.18 * d)
        x1, y1 = x0 + math.cos(a) * L, y0 + math.sin(a) * L * (0.92 - 0.10 * d) + v * R * 0.12
        finger(c, x0, y0, x1, y1, R * 0.052, _cols(white, gold, pink, pk * r.uniform(0.8, 1.1), d, haze), r)


def _table(c, r, R, white, spec, haze):
    """A flat table: short upright fingers on a wide plate, on one thick stalk."""
    gold, pink, pk = spec
    cs = _cols(white, gold, pink, pk * 0.3, 0.2, haze)
    c.move_to(-R * 0.16, R * 0.34)
    c.curve_to(-R * 0.10, R * 0.10, -R * 0.30, 0, -R * 0.72, -R * 0.06)
    c.line_to(R * 0.72, -R * 0.06)
    c.curve_to(R * 0.30, 0, R * 0.12, R * 0.10, R * 0.18, R * 0.34)
    c.close_path()
    g = cairo.LinearGradient(0, -R * 0.1, 0, R * 0.34)
    low = mix(hexc("#20304a"), HAZE, haze)
    g.add_color_stop_rgba(0, *mix(cs[3], low, 0.35))
    g.add_color_stop_rgba(0.5, *mix(cs[3], low, 0.75))
    g.add_color_stop_rgba(1, *low[:3], 0)
    c.set_source(g)
    c.fill()
    fs = []
    n = 190
    for i in range(n):
        q, th = math.sqrt((i + 0.5) / n), i * 2.39996
        fs.append((q * math.sin(th), q * math.cos(th), r.uniform(0.8, 1.2)))
    for v, u, k in sorted(fs):
        d = (v + 1) / 2
        x0, y0 = u * R * 0.94, v * R * 0.15 - R * 0.08
        L = R * 0.145 * k
        a = -math.pi / 2 + u * 0.75 + r.uniform(-0.12, 0.12)
        finger(c, x0, y0, x0 + math.cos(a) * L, y0 + math.sin(a) * L, R * 0.030, _cols(white, gold, pink, pk * r.uniform(0.7, 1.1), d, haze), r, knobs=R > 190)


def _stag(c, r, R, white, spec, haze):
    """An open thicket of forking antlers."""
    gold, pink, pk = spec
    segs = []

    def grow(x, y, a, L, w, d, depth):
        x1, y1 = x + math.cos(a) * L, y + math.sin(a) * L
        segs.append((depth, x, y, x1, y1, w, d))
        if depth >= 3:
            return
        for s in (-1, 1):
            if r.random() < 0.94:
                grow(lerp(x, x1, 0.88), lerp(y, y1, 0.88), clamp(a + s * r.uniform(0.28, 0.62), -math.pi * 0.96, -0.04 * math.pi), L * r.uniform(0.66, 0.90), w * 0.82, d, depth + 1)
    for i in range(15):
        u = (i * 0.618) % 1 * 2 - 1
        grow(u * R * 0.42, R * 0.06 * r.random(), -math.pi / 2 + u * 0.75, R * 0.30 * r.uniform(0.85, 1.15), R * 0.036, (i % 5) / 4, 0)
    for depth, x, y, x1, y1, w, d in sorted(segs, key=lambda s: (s[6], s[0])):
        f, b, tp, dk = _cols(white, gold, pink, pk, d, haze)
        k0, k1 = depth / 4, (depth + 1) / 4
        cs = (mix(f, b, min(1, k0 * 2)), mix(b, tp, k0 * 0.3), tp if depth == 3 else mix(b, tp, k1 * 0.4), dk)
        finger(c, x, y, x1, y1, w, cs, r, knobs=R > 200)


def _boulder(c, r, R, white, spec, haze):
    """A big rounded coral with a fine grain of cups."""
    gold, pink, pk = spec
    f, b, tp, dk = _cols(white, gold, pink, pk * 0.8, 0.9, haze)
    ph = [r.uniform(0, TAU) for _ in range(3)]
    pts = []
    for i in range(49):
        u = math.pi * i / 48
        q = 1 + 0.05 * math.sin(3 * u + ph[0]) + 0.04 * math.sin(5 * u + ph[1]) + 0.02 * math.sin(11 * u + ph[2])
        pts.append((-math.cos(u) * R * 0.72 * q, -max(0.0, math.sin(u)) ** 0.85 * R * 0.66 * q + R * 0.10))
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.curve_to(R * 0.6, R * 0.26, -R * 0.6, R * 0.26, *pts[0])
    c.close_path()
    g = cairo.RadialGradient(-R * 0.18, -R * 0.52, R * 0.05, 0, -R * 0.1, R * 0.95)
    g.add_color_stop_rgba(0, *mix(b, tp, 0.75))
    g.add_color_stop_rgba(0.5, *b)
    g.add_color_stop_rgba(1, *dk)
    c.set_source(g)
    c.fill_preserve()
    c.save()
    c.clip()
    n = 900
    for i in range(n):                                            # cups, flatter towards the edge like on a ball
        q, th = math.sqrt((i + 0.5) / n), i * 2.39996
        u, v = q * math.cos(th), q * math.sin(th)
        x, y = math.sin(u * 1.35) * R * 0.76, -math.sin((1 - v) * 0.72) * R * 0.74 + R * 0.16
        rr = R * 0.020 * math.sqrt(max(0.1, 1 - q * q * 0.8))
        ellipse(c, x, y, rr, rr * 0.8)
        c.set_source_rgba(*dk[:3], 0.40)
        c.fill()
        ellipse(c, x, y - rr * 0.9, rr * 0.9, rr * 0.4)
        c.set_source_rgba(*tp[:3], 0.40)
        c.fill()
    c.restore()
    c.set_source_rgba(*mix(dk, (0.1, 0.08, 0.2, 1), 0.25)[:3], 0.5)
    c.set_line_width(max(1, R * 0.008))
    c.stroke()


KINDS = {"bush": (_bush, 0.95, 0.95, 0.42), "table": (_table, 1.12, 0.36, 0.42), "stag": (_stag, 1.5, 1.15, 0.22), "boulder": (_boulder, 0.82, 0.74, 0.34)}


def coral(kind, R, seed, spec, white, haze=0.0):
    """Cached picture of one coral: (surface, ox, oy); the foot is at (ox, oy)."""
    def make():
        if kind == "colony":                                     # Sherbet's own kind of coral, drawn by her module
            w = 1.9 * R
            s = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(w * 1.16) + 8, int(w * 0.80) + 8)
            c = cairo.Context(s)
            ox, oy = s.get_width() / 2, w * 0.70 + 4
            k = 0.0 if white else 1.0
            sherbet.draw_colony(c, ox, oy, w, algae=k, pigment=k * spec[2], colour=spec[1], seed=seed)
            if not white:
                s = _vivid(s, 1.5)
                c = cairo.Context(s)
            c.set_operator(cairo.OPERATOR_ATOP)
            g = cairo.LinearGradient(0, oy - w * 0.62, 0, oy)         # light from above, shade at the foot
            g.add_color_stop_rgba(0, 1, 1, 0.92, 0.16)
            g.add_color_stop_rgba(0.45, 1, 1, 0.92, 0.0)
            g.add_color_stop_rgba(1, 0.06, 0.08, 0.20, 0.42)
            c.set_source(g)
            c.paint()
            c.set_source_rgba(*HAZE[:3], haze)
            c.paint()
            return s, ox, oy
        fn, w, up, dn = KINDS[kind]
        sw, sh = int(2 * w * R) + 8, int((up + dn) * R) + 8
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, sw, sh)
        c = cairo.Context(s)
        ox, oy = sw / 2, up * R + 4
        c.translate(ox, oy)
        fn(c, rng(seed), R, white, spec, haze)
        return s, ox, oy
    return _cached((kind, round(R), seed, spec, white, round(haze, 2)), make)


def _vivid(surf, k):
    """A picture with stronger colours (the same light and dark)."""
    surf.flush()
    w, h, sd = surf.get_width(), surf.get_height(), surf.get_stride()
    a = np.frombuffer(bytes(surf.get_data()), np.uint8).reshape(h, sd // 4, 4).astype(np.float32)
    g = a[..., 2:3] * 0.35 + a[..., 1:2] * 0.50 + a[..., 0:1] * 0.15
    a[..., :3] = np.clip(g + (a[..., :3] - g) * k, 0, a[..., 3:4])
    return cairo.ImageSurface.create_for_data(bytearray(a.astype(np.uint8).tobytes()), cairo.FORMAT_ARGB32, w, h, sd)


def put(c, pic, x, y, k=1.0, a=1.0, flip=False):
    s, ox, oy = pic
    c.save()
    c.translate(x, y)
    c.scale(-k if flip else k, k)
    c.set_source_surface(s, -ox, -oy)
    c.paint_with_alpha(a)
    c.restore()


def rock(c, pts, haze, seed, top="#6d7f8c", low="#22364c"):
    """A ridge of old reef rock under the corals; pts = its top edge."""
    r = rng(seed)
    c.move_to(pts[0][0], HH + 10)
    c.line_to(*pts[0])
    for p, q in zip(pts, pts[1:]):
        c.curve_to(p[0], p[1], *p, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    c.line_to(*pts[-1])
    c.line_to(pts[-1][0], HH + 10)
    c.close_path()
    y0 = min(p[1] for p in pts)
    g = cairo.LinearGradient(0, y0, 0, y0 + 620)
    g.add_color_stop_rgba(0, *mix(hexc(top), HAZE, haze))
    g.add_color_stop_rgba(1, *mix(hexc(low), HAZE, haze * 0.8))
    c.set_source(g)
    c.fill_preserve()
    c.save()
    c.clip()
    for _ in range(420):
        x, y, q = r.uniform(pts[0][0], pts[-1][0]), y0 + r.random() ** 1.3 * 760, r.uniform(7, 46)
        lit = r.random() < 0.45
        rad(c, x, y, q, [(0, "#a9c4c9" if lit else "#0e2236", (0.20 if lit else 0.34) * (1 - haze)), (1, "#a9c4c9" if lit else "#0e2236", 0)])
    c.restore()


class Reef:
    """The whole reef. Corals: (layer, kind, x, y, R, seed, (gold, pink, share)), layer 0 far .. 3 near."""
    HAZES = (0.74, 0.46, 0.16, 0.0)

    def __init__(self, extra=None):
        G, P = GOLDS, PINKS
        r = rng(77)
        items = []
        for i in range(26):                                      # the far ridge, lost in the blue
            items.append((0, r.choice(("table", "bush", "boulder", "table", "stag")), -60 + i * 48 + r.uniform(-14, 14), 884 + 26 * math.sin(i * 0.9) + r.uniform(-8, 14), r.uniform(50, 92), i,
                          (G[i % 4], P[i % 5], (0.0, 0.9, 0.5, 0.0, 1.0)[i % 5])))
        back = [("table", 120, 1010, 190, 0, 2, 0.2), ("stag", 330, 985, 165, 1, 1, 1.0), ("boulder", 480, 1010, 130, 2, 0, 0.0), ("bush", 640, 1005, 150, 3, 2, 0.9), ("table", 860, 985, 210, 2, 3, 0.0),
                ("bush", 1030, 1030, 160, 0, 4, 1.0), ("stag", -10, 1040, 170, 3, 0, 0.3), ("boulder", 750, 1060, 110, 1, 3, 1.0), ("bush", 230, 1070, 120, 2, 3, 0.4)]
        mid = [("stag", 130, 1240, 250, 0, 4, 0.55), ("boulder", 400, 1225, 185, 1, 3, 0.95), ("table", 900, 1190, 320, 2, 1, 0.12), ("bush", 640, 1230, 170, 3, 0, 1.0), ("bush", -20, 1330, 220, 1, 1, 1.0),
               ("stag", 1060, 1370, 260, 3, 2, 0.9), ("bush", 330, 1350, 150, 0, 2, 0.1)]
        near = [("bush", 560, 1500, 330, 2, 0, 0.80), ("table", 130, 1560, 350, 0, 3, 0.10), ("boulder", 900, 1580, 250, 1, 3, 0.9), ("stag", 330, 1690, 260, 3, 1, 1.0), ("bush", 800, 1760, 260, 0, 2, 0.15),
                ("bush", 60, 1840, 260, 1, 4, 1.0), ("table", 1040, 1850, 320, 2, 1, 0.3), ("boulder", 500, 1880, 230, 3, 2, 0.2)]
        for L, rows in ((1, back), (2, mid), (3, near)):
            for i, (k, x, y, R, g, p, s) in enumerate(rows):
                items.append((L, k, x, y, R, 100 * L + i, (G[g], P[p], s)))
        items = [(L, "colony" if k == "bush" and L >= 2 else k, x, y, R, sd, sp) for L, k, x, y, R, sd, sp in items]
        for L, n, y0, y1, r0, r1 in ((1, 16, 985, 1120, 46, 84), (2, 22, 1225, 1480, 60, 112), (3, 30, 1560, 2080, 80, 140)):      # small ones fill the gaps
            for i in range(n):
                x, y = -20 + (i * 0.618 % 1) * (W + 40), lerp(y0, y1, (i + 0.5) / n)
                items.append((L, ("colony" if L >= 2 else "bush", "stag", "boulder", "table")[(i * 7 + L) % 4], x, y, r.uniform(r0, r1), 900 + 40 * L + i, (G[i % 4], P[(i * 3) % 5], (0.1, 1.0, 0.6, 0.0, 1.0)[(i * 2) % 5])))
        self.extra = extra                                        # extra(c, t, white): the hero colony, drawn among the near corals
        self.items = [it for it in items if not (extra and it[0] == 3 and it[2] == 560)]

    def _rock(self, L):
        def make():
            s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W + 240, HH)
            c = cairo.Context(s)
            c.translate(120, 0)
            base, amp = ((880, 26), (1000, 34), (1230, 46), (1500, 60))[L]
            pts = [(x, base + amp * (math.sin(x / 190 + L * 2.1) + 0.5 * math.sin(x / 71 + L)) * 0.7) for x in range(-120, W + 130, 40)]
            rock(c, pts, self.HAZES[L], 5 + L)
            return s
        return _cached(("rock", L), make)

    def draw(self, c, t, white=0.0, scroll=0.0, net=True, layers=(0, 1, 2, 3), grow=None):
        wf = white if callable(white) else (lambda x, y: white)
        cover = light_net(t) if net else None
        for L in layers:
            par = (0.12, 0.35, 0.65, 1.0)[L] * scroll
            c.push_group()
            c.save()
            c.translate(par, 0)
            c.set_source_surface(self._rock(L), -120, 0)
            c.paint()
            done = False
            for it in sorted((i for i in self.items if i[0] == L), key=lambda i: i[3]):
                _, kind, x, y, R, seed, spec = it
                if L == 3 and self.extra and not done and y > 1530:
                    self.extra(c, t, wf(560, 1500))
                    done = True
                k = clamp(wf(x, y))
                g = 1.0 if grow is None else grow(L, x, y)
                if g <= 0.01:
                    continue
                flip = seed % 2 == 1
                if k < 0.999:
                    put(c, coral(kind, R, seed, spec, 0, self.HAZES[L]), x, y + 12, g, 1, flip)
                if k > 0.001:
                    put(c, coral(kind, R, seed, spec, 1, self.HAZES[L]), x, y + 12, g, k, flip)
            c.restore()
            if cover is not None:
                c.set_operator(cairo.OPERATOR_ATOP)
                c.save()
                c.scale(Q, Q)
                c.set_source_surface(cover, 0, 0)
                c.paint_with_alpha((0.25, 0.5, 0.85, 1.0)[L])
                c.restore()
                c.set_operator(cairo.OPERATOR_OVER)
            c.pop_group_to_source()
            c.paint()


# ================================================================ fish and small things
FISH = {"chromis": ("#57c7c0", "#c9f5ea", "#1f7f8e", 0.46), "damsel": ("#2f6fd8", "#8fc0ff", "#173c8e", 0.50), "lemon": ("#f4e04a", "#fffbc4", "#b8a020", 0.50), "stripe": ("#f6f3e4", "#ffffff", "#1d2a3a", 0.62)}


def fish(c, x, y, s, kind="chromis", ang=0.0, phase=0.0, flip=False, haze=0.0, a=1.0):
    """A small reef fish, nose to the right, length about 100 at s = 1."""
    base, light, dark, deep = FISH[kind]
    base, light, dark = [mix(hexc(q), HAZE, haze) for q in (base, light, dark)]
    c.save()
    c.translate(x, y)
    c.scale(-s if flip else s, s)
    c.rotate(ang)
    if a < 1:
        c.push_group()
    h = 50 * deep
    wag = math.sin(phase * 9)
    sq = 1 - 0.10 * abs(wag)
    c.move_to(-30, -5)                                           # tail fin, forked
    c.curve_to(-42 * sq, -12 + 3 * wag, -54 * sq, -h * 0.85 + 5 * wag, -62 * sq, -h * 0.86 + 6 * wag)
    c.curve_to(-54 * sq, -4 + 4 * wag, -54 * sq, 4 + 4 * wag, -62 * sq, h * 0.86 + 6 * wag)
    c.curve_to(-54 * sq, h * 0.85 + 5 * wag, -42 * sq, 12 + 3 * wag, -30, 5)
    c.close_path()
    c.set_source_rgba(*mix(base, dark, 0.15)[:3], 0.92)
    c.fill()
    c.move_to(18, -h * 0.80)                                     # back fin and belly fin
    c.curve_to(4, -h * 1.42, -18, -h * 1.40, -29, -h * 0.72 + wag)
    c.line_to(-24, -h * 0.40)
    c.close_path()
    c.move_to(-2, h * 0.86)
    c.curve_to(-10, h * 1.38, -22, h * 1.30, -29, h * 0.68 + wag)
    c.line_to(-22, h * 0.4)
    c.close_path()
    c.set_source_rgba(*mix(base, dark, 0.30)[:3], 0.95)
    c.fill()
    c.move_to(41, 1)
    c.curve_to(30, -h * 0.72, 12, -h, -6, -h * 0.92)
    c.curve_to(-22, -h * 0.78, -28, -7, -37, -5)
    c.line_to(-37, 5)
    c.curve_to(-28, 7, -22, h * 0.80, -6, h * 0.94)
    c.curve_to(12, h, 30, h * 0.70, 41, 1)
    c.close_path()
    g = cairo.LinearGradient(0, -h, 0, h)
    g.add_color_stop_rgba(0, *mix(base, dark, 0.45))
    g.add_color_stop_rgba(0.45, *base)
    g.add_color_stop_rgba(1, *light)
    c.set_source(g)
    c.fill_preserve()
    c.save()
    c.clip()
    if kind == "stripe":
        for bx in (14, -8, -28):
            c.rectangle(bx - 5, -40, 9, 80)
        c.set_source_rgba(*dark[:3], 0.92)
        c.fill()
    for i in range(3):
        c.move_to(16 - i * 13, -h * 0.45)
        c.curve_to(10 - i * 13, -4, 10 - i * 13, 4, 16 - i * 13, h * 0.5)
        c.set_source_rgba(*light[:3], 0.28)
        c.set_line_width(2)
        c.stroke()
    c.restore()
    c.set_source_rgba(*mix(dark, (0.05, 0.1, 0.2, 1), 0.4)[:3], 0.6)
    c.set_line_width(1.6)
    c.move_to(41, 1)
    c.curve_to(30, -h * 0.72, 12, -h, -6, -h * 0.92)
    c.curve_to(-22, -h * 0.78, -28, -7, -37, -5)
    c.move_to(-37, 5)
    c.curve_to(-28, 7, -22, h * 0.80, -6, h * 0.94)
    c.curve_to(12, h, 30, h * 0.70, 41, 1)
    c.stroke()
    c.move_to(10, 4)                                             # the side fin rows
    f = 0.5 + 0.5 * math.sin(phase * 11)
    c.curve_to(4, 2, -8, 2 + 8 * f, -10, 8 + 8 * f)
    c.curve_to(-2, 13 + 4 * f, 6, 11, 10, 4)
    c.set_source_rgba(*mix(light, base, 0.3)[:3], 0.85)
    c.fill()
    c.arc(28, -h * 0.20, 4.8, 0, TAU)
    c.set_source_rgba(1, 1, 0.96, 1)
    c.fill()
    c.arc(28.8, -h * 0.20, 3.2, 0, TAU)
    c.set_source_rgba(0.05, 0.07, 0.12, 1)
    c.fill()
    c.arc(29.8, -h * 0.20 - 1.2, 1.0, 0, TAU)
    c.set_source_rgba(1, 1, 1, 0.95)
    c.fill()
    if a < 1:
        c.pop_group_to_source()
        c.paint_with_alpha(a)
    c.restore()


def school(c, t, x, y, n=18, s=0.42, kind="chromis", spread=(210, 90), vx=26, seed=3, haze=0.25, a=1.0, flip=False):
    """A loose school, every fish with its own small wander."""
    r = rng(seed)
    d = -1 if flip else 1
    for i in range(n):
        q, th = math.sqrt((i + 0.5) / n), i * 2.39996
        ox, oy = q * math.cos(th) * spread[0] + r.uniform(-16, 16), q * math.sin(th) * spread[1] + r.uniform(-12, 12)
        w, p = r.uniform(0.5, 0.9), r.uniform(0, TAU)
        fx = x + ox + d * abs(vx) * t + 22 * math.sin(t * w + p)
        fy = y + oy + 12 * math.sin(t * w * 1.4 + p * 2)
        fish(c, fx, fy, s * r.uniform(0.8, 1.15), kind, 0.16 * math.cos(t * w * 1.4 + p * 2), t * r.uniform(0.8, 1.15) + p, flip, haze, a)


def bits(c, t, n=40, y0=300, y1=1900, seed=5, a=0.40, rise=0.0, col=(0.95, 1.0, 0.96)):
    r = rng(seed)
    for i in range(n):
        d = r.choice((0.4, 0.7, 1.2))
        x = (r.uniform(0, W + 80) + 10 * d * t) % (W + 80) - 40 + 8 * math.sin(t * 0.6 + i)
        y = y0 + (r.uniform(0, y1 - y0) + 14 * math.sin(t * 0.5 + i * 1.7) * d - rise * d * t) % (y1 - y0)
        c.arc(x, y, 1.0 + 2.2 * d * r.uniform(0.6, 1.1), 0, TAU)
        c.set_source_rgba(*col, a * r.uniform(0.35, 1) * min(1, 0.4 + d * 0.6))
        c.fill()


def _close_bg(warm):
    X, Y = _grid()
    k = np.clip(Y / 1900, 0, 1)[..., None]
    a, b, d = [lerp(_rgb(p), _rgb(q), warm) for p, q in (("#a6e6e6", "#d8ead0"), ("#4ab4cc", "#86bfb4"), ("#1d6f9a", "#437f8c"))]
    o = np.where(k < 0.45, a + (b - a) * k / 0.45, b + (d - b) * (k - 0.45) / 0.55)
    g = np.exp(-((X - 600) / 520) ** 2 - ((Y - 260) / 520) ** 2)[..., None]
    return o + (_rgb("#fbfff2") - o) * 0.55 * g


def close(c, t, white=0.0, warm=0.0, sun=1.0):
    """Behind a close view of a few polyps: bright water and the next branches, far out of focus."""
    def corals(white_):
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, HH)
        cc = cairo.Context(s)
        r = rng(19)
        for i, (x, y, L, w, pk, gi, pi) in enumerate(((60, 1950, 1150, 120, 1.0, 0, 0), (1010, 1980, 1080, 130, 0.9, 2, 1), (300, 2050, 820, 105, 0.2, 1, 2), (820, 2080, 760, 110, 0.9, 3, 2), (-60, 1500, 600, 90, 0.1, 2, 3), (1130, 1500, 560, 90, 0.2, 1, 3))):
            a = -math.pi / 2 + (540 - x) * -0.00042
            finger(cc, x, y, x + math.cos(a) * L, y + math.sin(a) * L, w, _cols(white_, GOLDS[gi], PINKS[pi], pk, 0.8, 0.38), r, knobs=False)
        return blur(s, 8, 3.2)
    c.set_source_surface(_cached(("closebg", 0), lambda: _surface(_up(_close_bg(0.0)))), 0, 0)
    c.paint()
    if warm > 0.01:
        c.set_source_surface(_cached(("closebg", 1), lambda: _surface(_up(_close_bg(1.0)))), 0, 0)
        c.paint_with_alpha(clamp(warm))
    c.save()
    c.translate(10 * math.sin(t * 0.5), 4 * math.sin(t * 0.37))
    if white < 0.999:
        c.set_source_surface(_cached(("closecoral", 0), lambda: corals(0)), 0, 0)
        c.paint()
    if white > 0.001:
        c.set_source_surface(_cached(("closecoral", 1), lambda: corals(1)), 0, 0)
        c.paint_with_alpha(clamp(white))
    c.restore()
    shafts(c, t, 0.30 * sun)
    r = rng(8)
    for i in range(16):                                           # big soft specks of light
        x = (r.uniform(0, W) + 16 * t * r.uniform(0.4, 1)) % (W + 160) - 80
        y = r.uniform(200, 1800) + 24 * math.sin(t * 0.4 + i)
        rad(c, x, y, r.uniform(18, 52), [(0, "#f4fff4", 0.16), (0.75, "#f4fff4", 0.11), (1, "#f4fff4", 0)])


def mound(c, t, algae=1.0, pigment=1.0, top=1090, seed=6):
    """The crest of a branch, close up: bare stone under one thin living skin. Cached in four states (algae, pigment)."""
    def make(g, p):
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W + 80, HH)
        cc = cairo.Context(s)
        cc.translate(40, 0)
        r = rng(seed)
        base, lit, low = [hexc(q) for q in (("#c08a42", "#e8bd7c", "#6f4419") if g else ("#e9e4d8", "#fffdf6", "#9aa3ab"))]
        if p:
            base, lit, low = mix(base, hexc("#ee6ea0"), 0.22), mix(lit, hexc("#ffc2d6"), 0.35), mix(low, hexc("#7a3050"), 0.25)
        cc.move_to(-40, HH)
        for x in range(-40, W + 60, 12):
            cc.line_to(x, top + 190 * ((x - 540) / 620) ** 2 + 7 * math.sin(x / 37.0) + 5 * math.sin(x / 17.0 + 1))
        cc.line_to(W + 40, HH)
        cc.close_path()
        gr = cairo.RadialGradient(560, top + 60, 60, 540, top + 300, 1000)
        for o, q in ((0, lit), (0.35, base), (1, low)):
            gr.add_color_stop_rgba(o, *q)
        cc.set_source(gr)
        cc.fill_preserve()
        cc.save()
        cc.clip()
        for i in range(1500):                                     # the spiny little bumps of the stone between the cups
            x, y = r.uniform(-40, W + 40), top + r.random() ** 0.8 * (HH - top)
            q = 3.5 + 6 * (y - top) / 900
            ellipse(cc, x, y + q * 0.6, q * 1.25, q * 0.8)
            cc.set_source_rgba(*low[:3], 0.30)
            cc.fill()
            ellipse(cc, x, y, q, q * 0.62)
            cc.set_source_rgba(*lit[:3], 0.55)
            cc.fill()
        cc.restore()
        cc.set_source_rgba(*mix(low, (0.2, 0.1, 0.1, 1), 0.3)[:3], 0.8)
        cc.set_line_width(4)
        cc.stroke()
        return s
    # bare stone first, then gold over it, then pink over that
    for g, p, a in ((0, 0, 1.0), (1, 0, algae), (1, 1, algae * pigment)):
        if a > 0.004:
            c.set_source_surface(_cached(("mound", g, p, top, seed), lambda: make(g, p)), -40, 0)
            c.paint_with_alpha(clamp(a))


def grazer(c, x, y, s, t, ang=0.0):
    """A hungry single-celled hunter from the plankton: pale blue-green, no face."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    for k in (0, 1):                                              # two beating threads
        c.move_to(-60, 8 * k)
        for i in range(1, 25):
            u = i / 24
            c.line_to(-60 - 130 * u, 8 * k + (14 + 26 * k) * u * math.sin(t * 13 - u * 9 + k * 2))
        c.set_source_rgba(*hexc("#4d7f86")[:3], 0.8)
        c.set_line_width(5)
        c.stroke()
    q = 4 * math.sin(t * 3)
    c.move_to(78 + q, 0)
    c.curve_to(70, -44, 10, -62 - q, -40, -46)
    c.curve_to(-84, -30, -84, 30, -40, 46)
    c.curve_to(10, 62 + q, 70, 44, 78 + q, 0)
    c.close_path()
    g = cairo.RadialGradient(-10, -24, 4, 0, 0, 92)
    g.add_color_stop_rgba(0, *hexc("#eefaf6")[:3], 0.95)
    g.add_color_stop_rgba(0.6, *hexc("#a9d3cf")[:3], 0.95)
    g.add_color_stop_rgba(1, *hexc("#6ea8aa")[:3], 0.95)
    c.set_source(g)
    c.fill_preserve()
    c.set_source_rgba(*hexc("#3b6a72"))
    c.set_line_width(5)
    c.stroke()
    ellipse(c, -22, 6, 21, 17)
    c.set_source_rgba(*hexc("#7fb0b4")[:3], 0.9)
    c.fill()
    m = 0.5 + 0.5 * math.sin(t * 5)                               # its mouth groove, opening and closing
    c.move_to(72, -6 - 10 * m)
    c.curve_to(44, -10, 38, 8, 74, 8 + 10 * m)
    c.set_source_rgba(*hexc("#3b6a72")[:3], 0.8)
    c.set_line_width(5)
    c.stroke()
    c.restore()


# ================================================================ a cut through her skin
OUT_Y, JELLY_Y, IN_Y, GUT_Y = 660, 872, 900, 1230                  # top of the outer layer, the thin jelly, the inner layer, her stomach
CELLW = 308


def CELL(i):
    """Middle of inner cell i (0 = Butter's, in the centre)."""
    return 540 + i * CELLW, (IN_Y + GUT_Y) / 2 + 8 * math.sin(i * 1.9)


def _roundcell(c, x, y, w, h, r, light, base, line, a):
    rounded_rect(c, x, y, w, h, min(r, w / 2 - 1, h / 2 - 1))
    g = cairo.RadialGradient(x + w * 0.4, y + h * 0.35, 4, x + w / 2, y + h / 2, max(w, h) * 0.75)
    g.add_color_stop_rgba(0, *hexc(light)[:3], a)
    g.add_color_stop_rgba(1, *hexc(base)[:3], a)
    c.set_source(g)
    c.fill_preserve()
    c.set_source_rgba(*hexc(line)[:3], 0.55)
    c.set_line_width(3.5)
    c.stroke()


LINE_Y, STONE_Y = 1436, 1528                                      # the lower lining of her hollow middle, and the stone she sits on


def _low():
    """Below the algae: her hollow middle full of water, its thin lower lining, then white stone."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, HH)
    c = cairo.Context(s)
    g = cairo.LinearGradient(0, GUT_Y - 6, 0, LINE_Y)
    for o, col, a in ((0, "#e9c8a6", 0.0), (0.12, "#e3bd99", 1), (0.6, "#d8ac86", 1), (1, "#d9b08c", 1)):
        g.add_color_stop_rgba(o, *hexc(col)[:3], a)
    c.set_source(g)
    c.rectangle(0, GUT_Y - 6, W, LINE_Y - GUT_Y + 10)
    c.fill()
    g = cairo.LinearGradient(0, STONE_Y, 0, HH)
    for o, col in ((0, "#fffdf5"), (0.35, "#f3ecdd"), (1, "#cfc3ad")):
        g.add_color_stop_rgba(o, *hexc(col))
    c.set_source(g)
    c.rectangle(0, STONE_Y - 8, W, HH - STONE_Y + 8)
    c.fill()
    r = rng(58)
    for i in range(150):                                          # little hollows in the stone, denser further down
        x, y = r.uniform(-20, W + 20), STONE_Y + 34 + (HH - STONE_Y) * r.random() ** 0.8
        c.save()
        c.translate(x, y)
        c.rotate(r.uniform(-0.5, 0.5))
        ellipse(c, 0, 0, r.uniform(9, 24), r.uniform(6, 13))
        c.restore()
        c.set_source_rgba(*hexc("#a99a80")[:3], r.uniform(0.28, 0.5))
        c.fill()
    n = 9
    for i in range(n + 1):                                        # the flat cells that lay the stone down
        w = W / (n - 1)
        x = (i - 0.5) * w
        _roundcell(c, x - w / 2 + 3, LINE_Y, w - 6, STONE_Y - LINE_Y - 4, 24, "#fff8ea", "#f2dcc0", "#a98058", 1.0)
        ellipse(c, x, (LINE_Y + STONE_Y) / 2, 22, 11)
        c.set_source_rgba(*hexc("#dcb992")[:3], 0.9)
        c.fill()
    return s


def tissue(c, t, pink=0.0, sun=1.0, warm=0.0, shade=0.0, algae=None):
    """pink 0..1 her pigment grains in the outer layer; sun = strength of the light from above; shade 0..1 how much the pink takes out of
    it before it reaches the inner layer; algae(c, i, x, y) draws what sits in inner cell i."""
    def sea_():
        X, Y = _grid()
        k = np.clip(Y / 800, 0, 1)[..., None]
        return _surface(_up(_rgb("#d4f4f0") * (1 - k) + _rgb("#62bfd2") * k))

    def edge(x):
        return OUT_Y + 9 * math.sin(x / 120 + t * 0.9) + 5 * math.sin(x / 47 - t * 0.6)
    c.set_source_surface(_cached("tsea", sea_), 0, 0)
    c.paint()
    if warm > 0.01:
        c.set_source_rgba(*hexc("#e8d9a0")[:3], 0.45 * warm)
        c.rectangle(0, 0, W, 900)
        c.fill()
    bits(c, t, 26, 180, OUT_Y, seed=12, a=0.6)
    c.move_to(-60, HH)                                            # clear flesh: pale cream, never pink
    for x in range(-60, W + 80, 20):
        c.line_to(x, edge(x))
    c.line_to(W + 60, HH)
    c.close_path()
    g = cairo.LinearGradient(0, OUT_Y, 0, HH)
    for o, col in ((0, "#eef6ee"), (0.16, "#f8f3e4"), (0.40, "#f6e6cf"), (0.56, "#e7c9a8"), (1, "#b98a68")):
        g.add_color_stop_rgba(o, *hexc(col))
    c.set_source(g)
    c.fill()
    n = 13                                                        # the outer layer: tall clear cells with her own pink grains in them
    cw = (W + 120) / n
    r = rng(44)
    for i in range(n):
        x0 = -60 + i * cw
        y0 = edge(x0 + cw / 2)
        _roundcell(c, x0 + 3, y0 + 4, cw - 6, JELLY_Y - y0 - 8, 26, "#fbfaf0", "#dfeee6", "#8fa79e", 0.85)
        ellipse(c, x0 + cw * 0.5, JELLY_Y - 46, 15, 20)
        c.set_source_rgba(*hexc("#c9d6c4")[:3], 0.9)
        c.fill()
        for j in range(15):
            gx, gy, gr, o = x0 + r.uniform(16, cw - 16), y0 + r.uniform(18, 118), r.uniform(6, 12), r.random()
            k = ease(prog(pink, o * 0.55, o * 0.55 + 0.45))
            if k > 0.01:
                gx += 2.5 * math.sin(t * 1.1 + j + i)
                q = hexc(PINKS[(i * 3 + j) % 4])
                rad(c, gx, gy, gr * k * 1.9, [(0, q, 0.38), (1, q, 0)])
                c.arc(gx, gy, gr * k, 0, TAU)
                c.set_source_rgba(*q[:3], 0.92)
                c.fill()
                c.arc(gx - gr * 0.3 * k, gy - gr * 0.35 * k, gr * 0.3 * k, 0, TAU)
                c.set_source_rgba(1, 1, 1, 0.6)
                c.fill()
    for i in range(34):                                           # tiny beating hairs on the outside
        x = (i + 0.5) * W / 34
        y, b = edge(x), 10 * math.sin(t * 6 - i * 0.55)
        c.move_to(x, y + 3)
        c.curve_to(x, y - 14, x + b * 0.5, y - 24, x + b, y - 34)
        c.set_source_rgba(*hexc("#7f9c98")[:3], 0.65)
        c.set_line_width(3)
        c.stroke()
    c.rectangle(-10, JELLY_Y, W + 20, IN_Y - JELLY_Y)
    c.set_source_rgba(*hexc("#fffdf2")[:3], 0.85)
    c.fill()
    for i in sorted(range(-2, 3), key=lambda q: -abs(q)):           # the inner layer: one alga in each cell
        x, y = CELL(i)
        _roundcell(c, x - CELLW / 2 + 5, IN_Y + 4 + 3 * math.sin(t * 1.2 + i), CELLW - 10, GUT_Y - IN_Y - 8, 62, "#fff8ea", "#f5dfc2", "#a98058", 0.95)
        ellipse(c, x + CELLW * 0.36, GUT_Y - 52, 20, 26, 0.3)
        c.set_source_rgba(*hexc("#dcb992")[:3], 0.9)
        c.fill()
    X, Y = _grid()                                                # light from above: soft shafts that lose strength in the pink
    sh = sum(np.exp(-((X - (60 + i * 160 + 22 * math.sin(t * 0.5 + i) + 0.05 * (Y - 600))) / 42) ** 2) for i in range(7))
    down = 0.55 + (0.45 * (1 - shade) - 0.55) * _step(OUT_Y + 20, OUT_Y + 170, Y)
    c.save()
    c.scale(Q, Q)
    c.set_source_surface(_alpha_surface((0.30 + 0.70 * sh) * down * (1 - _step(GUT_Y - 60, GUT_Y + 320, Y)) * 0.62 * sun, (1.0, 0.97, 0.70)), 0, 0)
    c.paint()
    c.restore()
    c.set_source_surface(_cached("tlow", _low), 0, 0)
    c.paint()
    r = rng(91)
    for i in range(46):                                           # specks turning over in the water of her hollow middle
        v, p, yy, rr, a = r.uniform(26, 70), r.uniform(0, 1300), r.uniform(GUT_Y + 44, LINE_Y - 22), r.uniform(2.5, 6), r.uniform(0.35, 0.8)
        x = (p + v * t) % 1300 - 110
        y = yy + 12 * math.sin(t * 1.3 + i * 1.7)
        c.arc(x, y, rr, 0, TAU)
        c.set_source_rgba(1.0, 0.97, 0.88, a)
        c.fill()
    for i in range(44):                                           # hairs of the lower lining, beating the other way
        x, b = (i + 0.5) * W / 44, 10 * math.sin(t * 5 - i * 0.5)
        c.move_to(x, LINE_Y + 4)
        c.curve_to(x, LINE_Y - 10, x + b * 0.5, LINE_Y - 16, x + b, LINE_Y - 25)
        c.set_source_rgba(*hexc("#b88c66")[:3], 0.55)
        c.set_line_width(3)
        c.stroke()
    if algae:
        for i in sorted(range(-2, 3), key=lambda q: -abs(q)):
            algae(c, i, *CELL(i))
    for i in range(44):                                           # hairs of the stomach lining
        x = (i + 0.5) * W / 44
        b = 12 * math.sin(t * 5 + i * 0.5)
        c.move_to(x, GUT_Y - 4)
        c.curve_to(x, GUT_Y + 12, x + b * 0.5, GUT_Y + 20, x + b, GUT_Y + 30)
        c.set_source_rgba(*hexc("#b88c66")[:3], 0.6)
        c.set_line_width(3)
        c.stroke()


# ================================================================ from high above
RE = 6371.0
COAST, EDGE = -78.0, 92.0                                        # km from the middle of the reef belt: the shore, and where the sea floor drops away


def _tile(seed, n=512, beta=1.9):
    """Wrap-around cloud noise, 0..1."""
    r = np.random.default_rng(seed)
    f = np.fft.fftfreq(n) * n
    k = np.sqrt(f[:, None] ** 2 + f[None, :] ** 2)
    k[0, 0] = 1
    z = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) / k ** beta).real
    z = (z - z.mean()) / z.std()
    return np.clip(0.5 + z * 0.2, 0, 1).astype(np.float32)


def _cells(seed, n=1024, m=15):
    """Wrap-around field of reef patches: high in the middle of a patch, 0 at its edge, negative between."""
    r = np.random.default_rng(seed)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n * m
    best = np.full((n, n), -9.0, np.float32)
    for j in range(m):
        for i in range(m):
            cx, cy, rr, an, q = i + r.uniform(0.2, 0.8), j + r.uniform(0.2, 0.8), r.uniform(0.16, 0.46), r.uniform(0, math.pi), r.uniform(0.5, 1.0)
            dx, dy = (x - cx + m / 2) % m - m / 2, (y - cy + m / 2) % m - m / 2
            u, v = dx * math.cos(an) + dy * math.sin(an), -dx * math.sin(an) + dy * math.cos(an)
            best = np.maximum(best, rr - np.hypot(u, v / q))
    return best


def _samp(tex, u, v):
    """Bilinear, wrapping; u, v in tiles."""
    n = tex.shape[0]
    x, y = (u % 1.0) * n, (v % 1.0) * n
    x0, y0 = x.astype(np.int32), y.astype(np.int32)
    fx, fy = x - x0, y - y0
    x0 %= n
    y0 %= n
    x1, y1 = (x0 + 1) % n, (y0 + 1) % n
    return (tex[y0, x0] * (1 - fx) + tex[y0, x1] * fx) * (1 - fy) + (tex[y1, x0] * (1 - fx) + tex[y1, x1] * fx) * fy


def orbit(h, pitch, t=0.0, along=0.0, clouds=1.0, fov=0.62):
    """The reef from h km up. pitch = how far down we look (pi/2 straight down). The belt runs away from us, up the picture."""
    q = 2 if h < 150 else 3
    gw, gh = W // q, HH // q
    y, x = np.mgrid[0:gh, 0:gw].astype(np.float32)
    px, py = (x + 0.5) * q - 540, (y + 0.5) * q - 900
    f = 540 / fov
    cp, sp = math.cos(pitch), math.sin(pitch)
    n = np.sqrt(px * px + py * py + f * f)
    dx = px / n
    dy = (f * cp - py * sp) / n                                  # ahead (along the belt)
    dz = (-f * sp - py * cp) / n                                 # up
    b = (RE + h) * dz
    disc = b * b - ((RE + h) ** 2 - RE * RE)
    hit = (disc > 0) & (b < 0)
    d = np.where(hit, -b - np.sqrt(np.maximum(disc, 0)), 0)
    X, Y = dx * d, dy * d
    gx, gy = X, RE * np.arctan2(Y, RE + h + dz * d) + along      # km across, km along
    N1, N2, CE = _cached("n1", lambda: _tile(1)), _cached("n2", lambda: _tile(2, beta=1.5)), _cached("cells", lambda: _cells(3))
    foot = np.maximum(d, h) / f * q                              # km per pixel: fine things fade out with distance
    wob = (_samp(N1, gx / 900, gy / 900) - 0.5) * 120
    u = gx + wob * 0.55 + 30 * np.sin(gy / 420)
    fine = np.clip(1.6 / np.maximum(foot, 1e-3), 0, 1)
    e = (_samp(N2, gx / 34, gy / 34) - 0.5) * fine
    e2 = (_samp(N2, gx / 7.3 + 0.3, gy / 7.3) - 0.5) * np.clip(0.35 / np.maximum(foot, 1e-3), 0, 1)
    v = _samp(CE, (gx + 26 * (_samp(N1, gx / 160, gy / 160) - 0.5)) / 210, (gy + 30 * (_samp(N1, gx / 160 + 0.5, gy / 160) - 0.5)) / 300)
    belt = _step(-46, -14, u) * (1 - _step(EDGE - 34, EDGE - 6, u))
    reef = v + 0.22 * e + 0.05 * e2 - 0.42 * (1 - belt)
    rib = 0.16 - np.abs(u - EDGE + 14) / 26 + 1.3 * (_samp(N1, gx / 60, gy / 46) - 0.56)        # the long thin reefs along the edge
    reef = np.maximum(reef, np.minimum(rib, 0.14))
    soft = np.clip(0.012 * foot + 0.030, 0.030, 0.12)
    on = _step(0, 1, (reef + soft) / (2 * soft))
    deep = _step(EDGE - 8, EDGE + 60, u)[..., None]
    sea_ = _rgb("#1f7fa6") * (1 - deep) + _rgb("#0d3a6e") * deep
    sea_ = sea_ * (0.90 + 0.22 * (_samp(N1, gx / 260, gy / 260) - 0.5))[..., None]
    glow = np.exp(-np.clip(-reef, 0, 1) / 0.075)[..., None] * 0.55 * (1 - on[..., None])
    sea_ = sea_ + (_rgb("#3fc0c4") - sea_) * glow
    rim = np.exp(-((reef - 0.045) / 0.040) ** 2)[..., None]
    lag = _rgb("#4fb9b4") * (1 - 0.35 * _step(0.05, 0.30, reef)[..., None]) + _rgb("#bfe6c8") * 0.16
    lag = lag + (e2 * 0.6 + e * 0.30)[..., None] * 0.40
    rc = lag + (_rgb("#f3f2d2") - lag) * rim * 0.85
    out = sea_ + (rc - sea_) * on[..., None]
    land = _step(-1.5, 1.5, (COAST - u) + 10 * e)[..., None]
    veg = _rgb("#4f7a46") + (_rgb("#a59663") - _rgb("#4f7a46")) * np.clip((_samp(N1, gx / 190, gy / 190) - 0.32) * 2.4, 0, 1)[..., None]
    veg = veg * (0.86 + 0.5 * e[..., None])
    beach = np.exp(-((COAST - u) / (3 + foot * 1.5)) ** 2)[..., None] * 0.5
    out = out + (veg - out) * land
    out = out + (_rgb("#f0e6c4") - out) * beach
    cl = _samp(N1, gx / 620 + t * 0.0016, gy / 620) * 0.7 + _samp(N2, gx / 170 + t * 0.003, gy / 170) * 0.3
    clk = _step(0.60, 0.80, cl) * (0.35 + 0.65 * _step(40, 130, np.abs(gx)))       # kept thin over the reef itself
    out = out + (1.0 - out) * (clk * 0.85 * clouds)[..., None]
    air = (1 - np.exp(-np.clip(d - h, 0, None) / 1500.0))[..., None] * 0.85
    out = out + (_rgb("#9fd0f0") - out) * air
    lim = np.sqrt(np.maximum((RE + h) ** 2 - b * b, 0)) - RE     # how high over the ground the ray passes
    sky = _rgb("#0b1530") + (_rgb("#101f42") - _rgb("#0b1530")) * (y / gh)[..., None]
    sky = sky + (_rgb("#8fd0ff") - sky) * np.exp(-np.clip(lim, 0, None) / 26.0)[..., None]
    sky = sky + (1 - sky) * (np.exp(-np.clip(lim, 0, None) / 6.0)[..., None] * 0.6)
    out = np.where(hit[..., None], out, sky)
    im = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).resize((W, HH), Image.BICUBIC)
    ss = _surface(np.asarray(im, np.float32) / 255)
    if h > 150:
        c = cairo.Context(ss)
        r = rng(9)
        hz = int(np.argmax(hit[:, gw // 2])) * q
        for _ in range(130):
            sx, sy = r.uniform(0, W), r.uniform(0, 900)
            rr, aa = r.choice((1.0, 1.5, 2.2)), r.uniform(0.35, 0.9)
            if sy < hz - 70:
                c.arc(sx, sy, rr, 0, TAU)
                c.set_source_rgba(1, 1, 0.95, aa * clamp((h - 150) / 150))
                c.fill()
    return ss


# ================================================================ cards and props
def rice(c, x, y, w, ang=0.0, ratio=3.2):
    """One uncooked grain of white rice standing up; w = its width, ratio = length / width."""
    L = w * ratio
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    a, b = w / 2, L / 2
    c.move_to(0, -b)
    c.curve_to(a * 0.95, -b * 0.96, a * 1.04, -b * 0.45, a, 0)
    c.curve_to(a * 1.0, b * 0.55, a * 0.80, b * 0.96, 0, b)
    c.curve_to(-a * 0.92, b * 0.96, -a * 1.0, b * 0.50, -a, 0)
    c.curve_to(-a * 1.02, -b * 0.40, -a * 0.96, -b * 0.80, 0, -b)
    c.close_path()
    g = cairo.LinearGradient(-w / 2, 0, w / 2, 0)
    for o, col in ((0, "#fffdf4"), (0.35, "#f9f3e0"), (0.75, "#e6dabd"), (1, "#c9b98f")):
        g.add_color_stop_rgba(o, *hexc(col))
    c.set_source(g)
    c.fill_preserve()
    c.set_source_rgba(*hexc("#9a8450")[:3], 0.8)
    c.set_line_width(max(2, w * 0.022))
    c.stroke()
    for dx, al in ((-0.18, 0.5), (0.10, 0.35), (0.28, 0.28)):
        c.move_to(dx * w, -L * 0.40)
        c.curve_to(dx * w * 1.5, -L * 0.1, dx * w * 1.5, L * 0.15, dx * w, L * 0.40)
        c.set_source_rgba(*hexc("#b8a574")[:3], al)
        c.set_line_width(w * 0.018)
        c.stroke()
    ellipse(c, -w * 0.22, -L * 0.18, w * 0.07, L * 0.15)
    c.set_source_rgba(1, 1, 1, 0.75)
    c.fill()
    c.restore()


def thumb(c, st, x, y, s=1.0):
    """A thumb pointing up, nail towards us; (x, y) = its tip, nail about 160 wide and 210 high at s = 1."""
    pal = Palette("#d9a47c", "#f6d3b4", "#a66f4b", "#4a2a18")
    c.save()
    c.translate(x, y)
    c.scale(s, s)

    def path(cc):
        cc.move_to(0, 0)
        cc.curve_to(70, 2, 112, 52, 118, 130)
        cc.curve_to(124, 230, 112, 320, 118, 400)
        cc.curve_to(126, 520, 140, 640, 190, 900)
        cc.line_to(-190, 900)
        cc.curve_to(-140, 640, -126, 520, -118, 400)
        cc.curve_to(-112, 320, -124, 230, -118, 130)
        cc.curve_to(-112, 52, -70, 2, 0, 0)
        cc.close_path()
    path(c)
    c.set_source_rgba(*pal.base)
    c.fill_preserve()
    c.set_source_rgba(*hexc("#5a3018"))
    c.set_line_width(9)
    c.stroke()
    c.save()
    path(c)
    c.clip()
    g = cairo.LinearGradient(-125, 0, 125, 0)
    for o, col, a in ((0, "#fbdcc0", 0.7), (0.45, "#e8b48c", 0.2), (1, "#8a5233", 0.5)):
        g.add_color_stop_rgba(o, *hexc(col)[:3], a)
    c.set_source(g)
    c.paint()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i, ky in enumerate((398, 420, 441, 462)):
        c.move_to(-76 + 10 * (i % 2), ky + 7)
        c.curve_to(-30, ky - 5, 30, ky - 5, 72 - 10 * (i % 2), ky + 6)
        c.set_source_rgba(*hexc("#7d472c")[:3], 0.45)
        c.set_line_width(3.6)
        c.stroke()
    c.restore()

    def nail():
        c.move_to(0, 24)
        c.curve_to(48, 24, 76, 52, 80, 110)
        c.curve_to(84, 170, 76, 216, 46, 228)
        c.curve_to(20, 236, -20, 236, -46, 228)
        c.curve_to(-76, 216, -84, 170, -80, 110)
        c.curve_to(-76, 52, -48, 24, 0, 24)
        c.close_path()
    nail()
    g = cairo.LinearGradient(-80, 0, 80, 0)
    for o, col in ((0, "#fff0e6"), (0.5, "#f3c8b4"), (1, "#dfa690")):
        g.add_color_stop_rgba(o, *hexc(col))
    c.set_source(g)
    c.fill_preserve()
    c.save()
    c.clip()
    ellipse(c, 0, 236, 56, 46)
    c.set_source_rgba(*hexc("#fff2ea")[:3], 0.8)
    c.fill()
    ellipse(c, 0, 18, 86, 26)
    c.set_source_rgba(*hexc("#fff6ee")[:3], 0.85)
    c.fill()
    c.move_to(-48, 70)
    c.curve_to(-56, 110, -54, 150, -46, 186)
    c.set_source_rgba(1, 1, 1, 0.55)
    c.set_line_width(11)
    c.stroke()
    c.restore()
    nail()
    c.set_source_rgba(*hexc("#6d3c28")[:3], 0.7)
    c.set_line_width(3.4)
    c.stroke()
    c.restore()


def sugar(c, x, y, s=1.0, a=1.0, spin=0.0):
    """A grain of sugar: a small clear, pale-gold crystal."""
    if a <= 0:
        return
    rad(c, x, y, 24 * s, [(0, "#fffbe0", 0.55 * a), (1, "#fffbe0", 0)])
    c.save()
    c.translate(x, y)
    c.rotate(spin)
    c.scale(s, s)
    for pts, col in (([(0, -11), (11, -5), (0, 1), (-11, -5)], "#ffffff"), ([(-11, -5), (0, 1), (0, 13), (-11, 7)], "#fdf0c4"), ([(11, -5), (0, 1), (0, 13), (11, 7)], "#f0d68e")):
        c.move_to(*pts[0])
        for p in pts[1:]:
            c.line_to(*p)
        c.close_path()
        c.set_source_rgba(*hexc(col)[:3], 0.96 * a)
        c.fill_preserve()
        c.set_source_rgba(*hexc("#c09a44")[:3], 0.55 * a)
        c.set_line_width(1.2)
        c.stroke()
    c.restore()


def thermometer(c, x, y, k, s=1.0, a=1.0):
    """A plain glass thermometer, k = 0..1 how far the red has climbed."""
    if a <= 0:
        return
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.push_group()
    for grow, al in ((14, 0.07), (8, 0.10)):
        rounded_rect(c, -34 - grow / 2, -230 - grow / 2 + 6, 68 + grow, 400 + grow, 34 + grow / 2)
        c.set_source_rgba(0.1, 0.1, 0.2, al)
        c.fill()
    rounded_rect(c, -34, -230, 68, 400, 34)
    c.set_source_rgba(*hexc("#fffaf0")[:3], 0.97)
    c.fill()
    rounded_rect(c, -11, -205, 22, 330, 11)
    c.set_source_rgba(*hexc("#dfe6e6"))
    c.fill()
    top = lerp(40, -180, clamp(k))
    c.set_source_rgba(*mix(hexc("#e08a4a"), hexc("#d8432f"), clamp(k)))
    rounded_rect(c, -8, top, 16, 130 - top, 8)
    c.fill()
    c.arc(0, 130, 25, 0, TAU)
    c.fill()
    c.arc(-8, 122, 7, 0, TAU)
    c.set_source_rgba(1, 1, 1, 0.6)
    c.fill()
    for i in range(8):
        yy = -180 + i * 32
        c.move_to(14, yy)
        c.line_to(27 if i % 2 == 0 else 21, yy)
        c.set_source_rgba(*hexc("#6a7680")[:3], 0.9)
        c.set_line_width(3)
        c.stroke()
    c.pop_group_to_source()
    c.paint_with_alpha(a)
    c.restore()


def diver(c, t, x, y, s=1.0, haze=0.2, flip=False, a=1.0):
    """A diver hanging level in the water, writing on a slate. Head to the right, about 400 long at s = 1."""
    def q(h):
        return mix(hexc(h), HAZE, haze)

    def ink(w=3.0):
        c.set_source_rgba(*q("#0f2233"))
        c.set_line_width(w)
        c.stroke()
    c.save()
    c.translate(x, y + 8 * math.sin(t * 0.9) * s)
    c.scale(-s if flip else s, s)
    c.rotate(0.06 + 0.02 * math.sin(t * 0.7))
    if a < 1:
        c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)

    def limb(pts, w, col):
        c.move_to(*pts[0])
        for p in pts[1:]:
            c.line_to(*p)
        c.set_source_rgba(*q("#0f2233"))
        c.set_line_width(w + 5)
        c.stroke_preserve()
        c.set_source_rgba(*q(col))
        c.set_line_width(w)
        c.stroke()
    for side, ph in ((0, 0.0), (1, math.pi)):                     # legs and fins, kicking slowly
        k = math.sin(t * 2.1 + ph) * 15
        foot = (-186, k)
        limb([(-66, 4), (-128, 8 + k * 0.4), foot], 27 - 2 * side, "#2c4a63" if side else "#27415a")
        c.move_to(foot[0] + 6, foot[1] - 11)
        c.curve_to(foot[0] - 36, foot[1] - 18 + k * 0.2, foot[0] - 70, foot[1] - 20 + k * 0.6, foot[0] - 92, foot[1] - 12 + k * 0.9)
        c.line_to(foot[0] - 90, foot[1] + 16 + k * 0.9)
        c.curve_to(foot[0] - 60, foot[1] + 14 + k * 0.5, foot[0] - 30, foot[1] + 12, foot[0] + 4, foot[1] + 11)
        c.close_path()
        c.set_source_rgba(*q("#3e6f86"))
        c.fill_preserve()
        ink(2.5)
    rounded_rect(c, -68, -59, 104, 34, 15)                         # air tank on the back
    c.set_source_rgba(*q("#c7d2d8"))
    c.fill_preserve()
    ink()
    c.move_to(-76, -16)                                           # trunk
    c.curve_to(-30, -32, 30, -32, 62, -18)
    c.curve_to(72, -4, 68, 14, 56, 22)
    c.curve_to(20, 34, -40, 30, -78, 22)
    c.close_path()
    c.set_source_rgba(*q("#2f5069"))
    c.fill_preserve()
    ink()
    c.move_to(-50, -24)
    c.line_to(-46, 28)
    c.set_source_rgba(*q("#8fb0bd"))
    c.set_line_width(7)
    c.stroke()
    w_ = 4 * math.sin(t * 7)
    limb([(44, 6), (66, 48), (112, 46)], 19, "#27415a")           # the arm that holds the slate
    c.save()
    c.translate(134, 40)
    c.rotate(-0.20)
    rounded_rect(c, -34, -26, 68, 52, 6)
    c.set_source_rgba(*q("#f6f6ee"))
    c.fill_preserve()
    ink(2.5)
    for i in range(4):
        c.move_to(-24, -15 + i * 10)
        c.line_to(10 + 12 * ((i * 7) % 3) / 2, -15 + i * 10)
    c.set_source_rgba(*q("#6a7f8c"))
    c.set_line_width(2.5)
    c.stroke()
    c.restore()
    limb([(50, 2), (88, 24), (128 + w_, 26 + w_ * 0.4)], 19, "#345872")
    for hx, hy in ((114, 46), (130 + w_, 26 + w_ * 0.4)):
        c.arc(hx, hy, 10, 0, TAU)
        c.set_source_rgba(*q("#d9a47c"))
        c.fill()
    c.move_to(133 + w_, 28 + w_ * 0.4)
    c.line_to(146 + w_, 12 + w_ * 0.4)
    c.set_source_rgba(*q("#d8c94a"))
    c.set_line_width(4)
    c.stroke()
    ellipse(c, 90, -24, 29, 26)                                   # head with hood, mask and mouthpiece
    c.set_source_rgba(*q("#27415a"))
    c.fill_preserve()
    ink()
    ellipse(c, 102, -18, 18, 18)
    c.set_source_rgba(*q("#e0b08a"))
    c.fill()
    rounded_rect(c, 94, -36, 30, 20, 8)
    c.set_source_rgba(*q("#bfeaf0"))
    c.fill_preserve()
    ink(4)
    c.arc(113, -25, 3, 0, TAU)
    c.set_source_rgba(*q("#14202c"))
    c.fill()
    rounded_rect(c, 110, -13, 20, 15, 5)
    c.set_source_rgba(*q("#22384a"))
    c.fill()
    c.move_to(112, -4)
    c.curve_to(104, 26, 60, -4, 36, -40)
    c.set_source_rgba(*q("#22384a"))
    c.set_line_width(6)
    c.stroke()
    for i in range(8):                                            # breath: a burst every three seconds
        k = ((t + i * 0.07) % 3.0) / 2.2
        if k < 1:
            c.arc(118 + 14 * math.sin(i * 2.3 + t * 2), -30 - (190 + 12 * i) * k, (3 + 2.5 * (i % 3)) * (0.6 + k), 0, TAU)
            c.set_source_rgba(1, 1, 1, 0.6 * (1 - k))
            c.set_line_width(2)
            c.stroke()
    if a < 1:
        c.pop_group_to_source()
        c.paint_with_alpha(a)
    c.restore()
