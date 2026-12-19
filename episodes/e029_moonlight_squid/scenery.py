"""The sea of episode 029, computed in code (numpy) for every frame, so the water really moves.

side(t, mood, scroll)   looking along under water: the surface from below with the moon (or sun) broken up on its waves, shafts of
                        light, open water, a rippled sand floor with a moving net of light on it. World size W x HH.
                        mood = "night" | "day" | "dawn", or ("night", "day", k) to blend; scroll moves the camera sideways (world px at
                        the swimmer's distance: near sand passes faster, far sand slower, the moon stays).
above(t, dim, moon)     looking straight up at the moonlit surface, the way a fish on the bottom sees it. dim 0..1 = a cloud over the moon.
                        water_at(x, y, dim, moon) gives the mean colour of that water round a point (what Dumpling has to look like)
micro(c, t)             open water at the scale of a bacterium: dark blue, out-of-focus specks
lab(k)                  a darkened laboratory, k = how bright the lamp is
Cairo helpers: blades (sea grass, in focus or not), rubble (far coral heads), specks (drifting bits), jet, sand_puff, soft_light,
                down_light (her belly light falling down), soft_pool / soft_dark (light and shadow on the sand)
"""
import math

import cairo
import numpy as np
from PIL import Image, ImageFilter

from engine.backgrounds import HH
from engine.core import TAU, W, clamp, ease, hexc, lerp, rng

SURF_Y = 690                                 # side(): where the surface meets the open water (world)
SAND_Y = 1130                                # side(): where the sand meets the open water
FLOOR = 1430                                 # side(): where things stand on the sand in front of the camera
Q = 4                                        # the light is computed at 1/4 size, then smoothed up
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


def _up(a):
    """Small light buffer (float, 0..1) to full size."""
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    return np.asarray(im.resize((W, HH), Image.BICUBIC), np.float32) / 255


def _surface(rgb):
    """float RGB 0..1 -> cairo surface, with a little fixed noise so dark gradients never band."""
    noise = _cached("noise", lambda: np.random.default_rng(29).uniform(-0.9, 0.9, (HH, W, 1)).astype(np.float32))
    px = np.empty((HH, W, 4), np.uint8)
    px[..., :3] = np.clip(rgb[..., ::-1] * 255 + noise + 0.5, 0, 255)
    px[..., 3] = 255
    return cairo.ImageSurface.create_for_data(bytearray(px.tobytes()), cairo.FORMAT_ARGB32, W, HH, W * 4)


def _waves(seed, n, lo, hi, spread=math.pi):
    """n little waves: direction, length (world px), speed, steepness."""
    r = np.random.default_rng(seed)
    out = []
    for i in range(n):
        lam = lo * (hi / lo) ** ((i + 0.5 * r.random()) / n)
        a = (0.7 + i * 2.39996) if spread == math.pi else r.uniform(-spread, spread)   # golden angle: no favourite direction
        k = TAU / lam
        out.append((k * math.cos(a), k * math.sin(a), math.sqrt(k) * 7.0, (lam / hi) ** 0.12 / n ** 0.5, r.uniform(0, TAU)))
    return out


# ================================================================ straight up
UP_WAVES = _waves(5, 16, 90, 700)
UP_NET = _waves(31, 10, 190, 560)
MOON = (560, 690)
WINDOW = (540, 900)


def _up_phase():
    X, Y = _grid()
    xw, yw = X + 70 * np.sin(Y / 210 + 0.7) + 24 * np.sin(Y / 77 + X / 190), Y + 70 * np.sin(X / 180 + 2.1) + 24 * np.sin(X / 83 - Y / 170)
    return X, Y, [(kx * xw + ky * yw + p) for kx, ky, w, a, p in UP_WAVES], [(kx * xw + ky * yw + p) for kx, ky, w, a, p in UP_NET]


UP_STOPS = ((0.0, "#071a2c"), (0.18, "#0f3350"), (0.40, "#2a6887"), (0.62, "#6fb0c6"), (0.82, "#b9e2ea"), (1.0, "#fbfff8"))


def _ramp(v, stops):
    xs = [s[0] for s in stops]
    cols = np.array([hexc(s[1])[:3] for s in stops], np.float32)
    lut = np.stack([np.interp(np.linspace(0, 1, 1024), xs, cols[:, k]) for k in range(3)], 1).astype(np.float32)
    return lut[(np.clip(v, 0, 1) * 1023).astype(np.int32)]


def _up_light(t, dim, moon):
    X, Y, ph, nph = _cached("up", _up_phase)
    sx, sy = np.zeros_like(X), np.zeros_like(X)
    for (kx, ky, w, a, p), g in zip(UP_WAVES, ph):
        s = a * np.cos(g - w * t)
        d = math.hypot(kx, ky)
        sx += s * kx / d
        sy += s * ky / d
    cu, cv = np.zeros_like(X), np.zeros_like(X)
    for i, ((kx, ky, w, a, p), g) in enumerate(zip(UP_NET, nph)):
        if i % 2:
            cu += np.cos(g - w * t * 0.8)
        else:
            cv += np.cos(g - w * t * 0.8)
    net = np.exp(-(cu / 0.33) ** 2) + np.exp(-(cv / 0.33) ** 2)          # the fine net of bright creases on a rippled surface
    px, py = (X - moon[0]) / 1000, (Y - moon[1]) / 1000
    r0 = np.sqrt(((X - WINDOW[0]) / 1000) ** 2 + ((Y - WINDOW[1]) / 1000) ** 2 * 0.55)
    qx, qy = px + 0.195 * sx, py + 0.195 * sy                 # where each bit of surface points: the moon, broken up by the waves
    d2 = qx * qx + qy * qy
    rm2 = px * px + py * py
    glint = np.exp(-d2 / (2 * 0.056 ** 2)) + 0.26 * np.exp(-d2 / (2 * 0.12 ** 2))
    sky = 1 - _step(0.34, 0.80, r0 + 0.07 * sx + 0.07 * sy)    # the bright round window straight overhead, dark water round it
    v = 0.08 + 0.49 * sky + 0.050 * (sx + 0.6 * sy) * (0.25 + sky) + 0.17 * np.exp(-rm2 / 0.10) + 0.60 * glint * np.exp(-rm2 / 0.15)
    v = v + 0.085 * (net - 0.40) * sky
    return v * (1 - 0.40 * dim)


def above(t, dim=0.0, moon=MOON):
    return _surface(_up(_ramp(_up_light(t, dim, moon), UP_STOPS)))


def water_at(x, y, dim=0.0, moon=MOON, r=190):
    """The steady colour of the water behind a swimmer: the mean over a patch and over the waves' movement."""
    def make():
        v = np.mean([_up_light(q * 0.7, dim, moon)[max(0, int((y - r) / Q)):int((y + r) / Q), max(0, int((x - r) / Q)):int((x + r) / Q)].mean() for q in range(4)])
        return (*[float(q) for q in _ramp(np.array([v]), UP_STOPS)[0]], 1.0)
    return _cached(("at", round(x / 60), round(y / 60), round(dim, 1), moon), make)


# ================================================================ along
SIDE_WAVES = _waves(8, 13, 130, 1500)
NET_WAVES = _waves(21, 9, 170, 420)
MOODS = {
    "night": dict(surf=((0, "#0a2740"), (0.30, "#174a69"), (0.55, "#3f8199"), (0.78, "#a3d3de"), (1, "#fafff6")), water=("#22597a", "#123c5a", "#0a273f"), far="#14405d",
                  ray=("#a9dbe8", 0.20), sand=("#5f7f91", 0.62), net=("#b7e3ea", 0.17), moon=(0.050, 0.62), sky=0.42),
    "day": dict(surf=((0, "#3aa0b4"), (0.30, "#68c3cc"), (0.55, "#a5e2e0"), (0.78, "#e3f9ee"), (1, "#fffff4")), water=("#8ed8d8", "#56b4bf", "#3a98aa"), far="#62bcc6",
                ray=("#fffbe0", 0.22), sand=("#e8d3a8", 1.0), net=("#fffbe2", 0.34), moon=(0.075, 0.70), sky=0.70),
    "dawn": dict(surf=((0, "#3c6f8a"), (0.30, "#6d97a8"), (0.55, "#b7b9b8"), (0.78, "#f3d3b8"), (1, "#fff6df")), water=("#83a9b3", "#4e8297", "#2d607a"), far="#5b8b9d",
                 ray=("#ffe6c4", 0.20), sand=("#b9b09c", 0.86), net=("#ffeccb", 0.18), moon=(0.085, 0.42), sky=0.60),
}


def _side_geo():
    X, Y = _grid()
    e = np.maximum(SURF_Y - Y, 5.0)                           # surface plane: further away = closer to SURF_Y
    z = 560.0 / e
    px, pz = (X - 540) * z * 1.0, z * 900
    fade = [np.clip(TAU / math.hypot(kx, ky) / (Q * 3.2 * z * np.maximum(z * 0.55, 1)), 0, 1) ** 1.5 for kx, ky, *_ in SIDE_WAVES]   # waves too small to see are left out
    sp = [(kx * px + ky * pz + p) for kx, ky, w, a, p in SIDE_WAVES]
    e2 = np.maximum(Y - SAND_Y, 5.0)
    z2 = 330.0 / e2
    qx, qz = (X - 540) * z2 * 1.1, z2 * 760
    nf = [np.clip(TAU / math.hypot(kx, ky) / (Q * 3.0 * z2 * np.maximum(z2 * 0.7, 1)), 0, 1) for kx, ky, *_ in NET_WAVES]
    np_ = [(kx * qx + ky * qz + p) for kx, ky, w, a, p in NET_WAVES]
    ang = np.arctan2(X - 560, Y + 520)
    return dict(X=X, Y=Y, z=z, fade=fade, sp=sp, nf=nf, np_=np_, ang=ang, z2=z2)


SAND_W = 4200


def _sand_tex():
    """The floor, wider than the frame: brightness only. Every row has one distance, so a sideways move is a shift of that row."""
    h = HH - SAND_Y
    r = np.random.default_rng(77)
    yy = np.arange(h, dtype=np.float32)[:, None]
    z = 330.0 / np.maximum(yy, 4)
    x = (np.arange(SAND_W, dtype=np.float32)[None, :] - SAND_W / 2) * z * 1.1
    d = z * 760
    bend = 60 * np.sin(x / 310 + 0.6) + 34 * np.sin(x / 127 + d / 260) + 18 * np.sin(x / 61 + 1.9)
    u = (d + bend) / 88.0                                     # ripples left by the waves
    f = u - np.floor(u)
    crest = np.where(f < 0.68, f / 0.68, (1 - f) / 0.32)
    see = np.clip(88.0 / (z * z * 760 / 330 * 3.0), 0, 1)
    v = 0.80 + 0.20 * (crest - 0.45) * see + 0.05 * np.sin(x / 520 + d / 300)
    g = r.normal(0, 1, (h, SAND_W)).astype(np.float32)        # grains: fine far away, coarse in front
    near = np.clip(yy / 700, 0, 1)
    big = np.asarray(Image.fromarray(r.normal(0, 1, (h // 3 + 1, SAND_W // 3 + 1)).astype(np.float32)).resize((SAND_W, h), Image.BILINEAR))
    v += 0.030 * g * (0.4 + near) + 0.050 * big * near
    for _ in range(2231):                                     # bits of shell and dark grains, sized by distance
        yy_ = r.uniform(0.02, 1) ** 1.1 * h
        rr = 0.6 + 4.2 * (yy_ / h) * r.uniform(0.4, 1.2)
        xx = r.uniform(8, SAND_W - 8)
        y0, y1, x0, x1 = int(max(0, yy_ - rr)), int(min(h, yy_ + rr + 1)), int(max(0, xx - rr * 1.5)), int(min(SAND_W, xx + rr * 1.5 + 1))
        gy, gx = np.mgrid[y0:y1, x0:x1]
        m = np.clip(1.4 - np.hypot((gx - xx) / 1.5, gy - yy_) / rr, 0, 1)
        v[y0:y1, x0:x1] += m * (0.24 if r.random() < 0.6 else -0.30)
    return np.clip(v, 0.2, 1.25).astype(np.float32)


def _blend(mood):
    if isinstance(mood, str):
        a = b = MOODS[mood]
        k = 0.0
    else:
        a, b, k = MOODS[mood[0]], MOODS[mood[1]], mood[2]

    def m(p, q):
        return lerp(_rgb(p), _rgb(q), k)
    xs = [s[0] for s in a["surf"]]
    cols = np.array([m(p[1], q[1]) for p, q in zip(a["surf"], b["surf"])])
    lut = np.stack([np.interp(np.linspace(0, 1, 512), xs, cols[:, j]) for j in range(3)], 1).astype(np.float32)
    return dict(lut=lut, water=[m(p, q) for p, q in zip(a["water"], b["water"])], far=m(a["far"], b["far"]), ray=m(a["ray"][0], b["ray"][0]), rk=lerp(a["ray"][1], b["ray"][1], k),
                sand=m(a["sand"][0], b["sand"][0]), sk=lerp(a["sand"][1], b["sand"][1], k), net=m(a["net"][0], b["net"][0]), nk=lerp(a["net"][1], b["net"][1], k),
                moon=lerp(a["moon"][0], b["moon"][0], k), mk=lerp(a["moon"][1], b["moon"][1], k), sky=lerp(a["sky"], b["sky"], k))


def side(t, mood="night", scroll=0.0):
    P, G = _blend(mood), _cached("side", _side_geo)
    X, Y = G["X"], G["Y"]
    # ---- the surface
    sx, sz = np.zeros_like(X), np.zeros_like(X)
    for (kx, ky, w, a, p), g, f in zip(SIDE_WAVES, G["sp"], G["fade"]):
        s = a * f * np.cos(g + kx * scroll * 0.9 - w * t)
        d = math.hypot(kx, ky)
        sx += s * kx / d
        sz += s * ky / d
    mx, my = (X - 560) / 1000, (Y - 330) / 1000
    d2 = (mx + 0.155 * sx) ** 2 + (1.15 * (my + 0.085 * sz)) ** 2
    near = np.exp(-(mx / 0.40) ** 2 - (my / 0.34) ** 2)
    glint = (np.exp(-d2 / (2 * P["moon"] ** 2)) + 0.35 * np.exp(-d2 / (2 * (P["moon"] * 2.6) ** 2))) * near
    steep = _step(SURF_Y - 40, 60, Y + 60 * sz)
    v = 0.10 + P["sky"] * steep * np.exp(-(mx / 0.75) ** 2) + 0.16 * (sz + 0.5 * sx) * (0.35 + steep) + P["mk"] * glint
    surf = P["lut"][(np.clip(v, 0, 1) * 511).astype(np.int32)]
    # ---- the water
    k = np.clip((Y - SURF_Y + 120) / (SAND_Y - SURF_Y + 160), 0, 1)[..., None]
    a, b, c_ = P["water"]
    water = np.where(k < 0.5, a + (b - a) * k * 2, b + (c_ - b) * (k * 2 - 1))
    water = water * (1 - 0.30 * _step(0.30, 0.95, np.abs(mx))[..., None])
    out = surf + (water - surf) * _step(SURF_Y - 190, SURF_Y - 8, Y)[..., None]
    # ---- shafts of light
    an = G["ang"] + scroll * 0.00010
    sh = sum(np.sin(an * f + t * s + p) for f, s, p in ((23, 0.21, 0.4), (37, -0.27, 1.9), (61, 0.33, 4.0), (97, -0.40, 2.2)))
    sh = np.clip(sh / 4 + 0.22, 0, 1) ** 1.2 * (0.75 + 0.25 * np.sin(Y / 210 + an * 40 - t * 0.5)) * np.exp(-(G["ang"] / 0.34) ** 2) * _step(330, 640, Y) * (1 - _step(900, 1560, Y))
    out = out + (P["ray"] - out) * (np.clip(sh * 2.3, 0, 1) * P["rk"])[..., None]
    full = _up(out)
    # ---- the sand
    tex = _cached("sand", _sand_tex)
    h = HH - SAND_Y
    row = np.arange(h)
    zf = np.clip((row + 4) / 300.0, 0, 3.2)                   # near rows slide by faster
    off = (SAND_W - W) / 2 + (scroll * zf) % 1 + np.floor(scroll * zf)
    off = np.mod(off, SAND_W - W - 2)
    i0 = off.astype(np.int32)
    fr = (off - i0)[:, None].astype(np.float32)
    idx = i0[:, None] + np.arange(W)[None, :]
    sand = np.take_along_axis(tex, idx, 1) * (1 - fr) + np.take_along_axis(tex, idx + 1, 1) * fr
    cu = np.zeros_like(X)                                     # the net of light the waves throw on the floor
    cv = np.zeros_like(X)
    for i, ((kx, ky, w, a, p), g, f) in enumerate(zip(NET_WAVES, G["np_"], G["nf"])):
        s = f * np.cos(g + kx * scroll * 1.1 - w * t * 0.8)
        if i % 2:
            cu += s
        else:
            cv += s
    net = np.exp(-(cu / 0.42) ** 2) + np.exp(-(cv / 0.42) ** 2)
    net = np.clip(net - 0.35, 0, 1.5) * np.exp(-((X - 560) / 640) ** 2)
    net = np.asarray(Image.fromarray(net).resize((W, HH), Image.BICUBIC))[SAND_Y:]
    lit = (np.exp(-((np.arange(W) - 560) / 800.0) ** 2) * 0.30 + 0.78)[None, :, None]
    ground = (P["sand"] * sand[..., None]) * (P["sk"] * lit) + P["net"] * (net * P["nk"])[..., None] * sand[..., None]
    haze = np.exp(-row / 120.0)[:, None, None].astype(np.float32)
    ground = ground + (full[SAND_Y:] * 0.35 + P["far"] * 0.65 - ground) * np.clip(haze * 1.15, 0, 1)
    soft = _step(-2, 46, row)[:, None, None]
    full = full.copy()
    full[SAND_Y:] += (ground - full[SAND_Y:]) * soft
    return _surface(full)


# ================================================================ things in the water (cairo)
def _rad(c, x, y, r, stops):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    for o, col, a in stops:
        g.add_color_stop_rgba(o, *col[:3], a)
    c.arc(x, y, r, 0, TAU)
    c.set_source(g)
    c.fill()


def soft_light(c, x, y, r, col, a):
    _rad(c, x, y, r, [(0, hexc(col), 0.6 * a), (0.4, hexc(col), 0.25 * a), (1, hexc(col), 0)])


def specks(c, t, n=46, y0=420, y1=1500, seed=5, col=(0.85, 0.95, 1.0), a=0.45, flow=0.0, push=None):
    """Bits drifting in the water at three distances; flow = world px per second to the left, push(x, y) -> (dx, dy) lets a jet move them."""
    r = rng(seed)
    for i in range(n):
        d = r.choice((0.4, 0.7, 1.2))
        x = (r.uniform(0, W + 80) + (8 * d) * t - flow * d) % (W + 80) - 40
        y = r.uniform(y0, y1) + 14 * math.sin(t * 0.5 + i * 1.7) * d
        if push:
            px, py = push(x, y)
            x, y = x + px * d, y + py * d
        c.arc(x, y, 1.0 + 2.2 * d * r.uniform(0.6, 1.1), 0, TAU)
        c.set_source_rgba(*col, a * r.uniform(0.35, 1) * min(1, 0.4 + d * 0.6))
        c.fill()


def blade(c, pts, w, col, a=1.0):
    """One flat ribbon of sea grass along a centre line."""
    n = len(pts)
    L, R = [], []
    for i, (x, y) in enumerate(pts):
        (x0, y0), (x1, y1) = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        d = math.hypot(x1 - x0, y1 - y0) or 1
        ww = w * (0.55 + 0.45 * math.sin(math.pi * min(1, 0.25 + i / (n - 1) * 0.6))) * (1 - max(0, (i / (n - 1) - 0.82) / 0.18) ** 2 * 0.9)
        L.append((x - (y1 - y0) / d * ww, y + (x1 - x0) / d * ww))
        R.append((x + (y1 - y0) / d * ww, y - (x1 - x0) / d * ww))
    c.move_to(*L[0])
    for p in L[1:] + R[::-1]:
        c.line_to(*p)
    c.close_path()
    c.set_source_rgba(*col[:3], a)
    c.fill()


def grass_up(c, t, seed=4, col="#04121f", a=0.97):
    """Looking up: sea grass round the fish reaches towards the surface from the edges of the picture. It is close to the eye, so it is
    out of focus: painted very small and smoothed up."""
    f = 5
    sm = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // f + 8, HH // f + 8)
    cc = cairo.Context(sm)
    cc.scale(1 / f, 1 / f)
    cc.translate(2 * f, 2 * f)
    r = rng(seed)
    n = 21
    for i in range(n):
        u = i / (n - 1)
        ang = math.pi * (0.10 + 0.80 * u) + r.uniform(-0.05, 0.05)      # only along the lower half
        side_ = abs(math.cos(ang))
        ex, ey = 540 + 720 * math.cos(ang), 1560 + 680 * math.sin(ang)
        L = r.uniform(420, 620) * (0.50 + 1.25 * side_ ** 1.5)
        dirx, diry = (540 - ex) * 0.55 + r.uniform(-160, 160), 500 - ey
        d = math.hypot(dirx, diry)
        dirx, diry = dirx / d, diry / d
        bend = r.uniform(-0.38, 0.38)
        pts = []
        for j in range(17):
            q = j / 16
            b = (bend * q * q + 0.10 * math.sin(t * 0.8 + i * 0.9) * q ** 1.5) * L + 10 * math.sin(t * 1.3 + i + q * 4) * q
            pts.append((ex + dirx * L * q - diry * b, ey + diry * L * q + dirx * b))
        blade(cc, pts, r.uniform(15, 27), hexc(col), a)
    sm.flush()
    w_, h_, sd = sm.get_width(), sm.get_height(), sm.get_stride()
    im = Image.frombuffer("RGBA", (w_, h_), bytes(sm.get_data()), "raw", "RGBA", sd, 1).filter(ImageFilter.GaussianBlur(1.9))
    buf = np.zeros((h_, sd), np.uint8)
    buf[:, :w_ * 4] = np.asarray(im).reshape(h_, w_ * 4)
    sm = cairo.ImageSurface.create_for_data(memoryview(buf), cairo.FORMAT_ARGB32, w_, h_, sd)
    c.save()
    c.translate(-2 * f, -2 * f)
    c.scale(f, f)
    c.set_source_surface(sm, 0, 0)
    c.get_source().set_filter(cairo.FILTER_BILINEAR)
    c.paint()
    c.restore()


def tuft(c, t, x, y, s=1.0, seed=1, cols=("#1d4a52", "#2d6660"), n=13, a=1.0, foot="#2a3438"):
    """A clump of sea grass on the sand, swaying with the swell."""
    r = rng(seed)
    for i in range(n):
        x0 = x + r.uniform(-70, 70) * s
        L, lean = r.uniform(120, 270) * s, r.uniform(-0.28, 0.28)
        pts = []
        for j in range(13):
            q = j / 12
            b = lean * q * L + (26 * math.sin(t * 0.9 + x0 * 0.006) + 8 * math.sin(t * 1.7 + i)) * q * q * s
            pts.append((x0 + b, y - L * q))
        col = hexc(cols[i % 2])
        blade(c, pts, r.uniform(5, 9) * s, col, a)
    for i in range(9):                                         # its foot is lost in the sand
        soft_pool(c, x + (i - 4) * 20 * s, y + 2 * s + r.uniform(-3, 3) * s, 44 * s, 17 * s, foot, 0.75 * a)


def rubble(c, x, y, s, seed, col, a=1.0):
    """A low shelf of old rock on the sand: one lumpy outline, lit from above, pitted, its foot lost in shadow."""
    r = rng(seed)
    soft_dark(c, x, y, 330 * s, 34 * s, 0.6 * a)
    q = hexc(col)
    n, pts = 44, []
    ph = [r.uniform(0, TAU) for _ in range(4)]
    for i in range(n + 1):
        u = -1 + 2 * i / n
        h = (1 - abs(u) ** 2.6) * (1 + 0.10 * math.sin(u * 7 + ph[0]) + 0.07 * math.sin(u * 15 + ph[1]) + 0.04 * math.sin(u * 31 + ph[2]))
        pts.append((x + u * 235 * s, y - 138 * s * h))
    c.push_group()
    c.move_to(x - 235 * s, y + 4 * s)
    for p0, p1 in zip(pts, pts[1:]):
        c.curve_to(*p0, *p0, (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
    c.line_to(x + 235 * s, y + 4 * s)
    c.curve_to(x + 90 * s, y + 22 * s, x - 90 * s, y + 22 * s, x - 235 * s, y + 4 * s)
    c.close_path()
    c.save()
    c.clip()
    g = cairo.LinearGradient(0, y - 145 * s, 0, y + 12 * s)
    for o, k in ((0, 0.22), (0.35, 0.0), (1, -0.62)):
        g.add_color_stop_rgba(o, *[lerp(w, 0.8, k) if k > 0 else w * (1 + k) for w in q[:3]], 1)
    c.set_source(g)
    c.paint()
    for i in range(150):                                       # lit bumps and dark pits
        px, py, rr = x + r.uniform(-235, 235) * s, y - r.uniform(-5, 140) * s, r.uniform(5, 26) * s
        lit = r.random() < 0.5
        _rad(c, px, py, rr, [(0, hexc("#8fb4bd" if lit else "#0b1f2a"), 0.16 if lit else 0.30), (1, hexc("#8fb4bd" if lit else "#0b1f2a"), 0)])
    c.restore()
    c.pop_group_to_source()
    m = cairo.LinearGradient(0, y - 36 * s, 0, y + 12 * s)       # the foot sinks into the sand, no hard edge
    m.add_color_stop_rgba(0, 0, 0, 0, a)
    m.add_color_stop_rgba(0.5, 0, 0, 0, 0.8 * a)
    m.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.mask(m)


def jet(c, t, hits, at, s=1.0, ang=2.6, col=(0.85, 0.97, 1.0)):
    """Water pushed out of the funnel: a short soft puff of tiny bits after every squeeze. hits = times, at(t) = the funnel's place."""
    for j, h in enumerate(hits):
        k = (t - h) / 0.9
        if not 0 < k < 1:
            continue
        x0, y0 = at(h)
        r = rng(700 + j)
        for i in range(26):
            a = ang + r.gauss(0, 0.16)
            d = (30 + 210 * r.random()) * s * (1 - (1 - k) ** 2.4)
            px, py = x0 + math.cos(a) * d, y0 + math.sin(a) * d + 5 * math.sin(i + k * 5)
            c.arc(px, py, (1.5 + 3.2 * r.random()) * s * (0.6 + k), 0, TAU)
            c.set_source_rgba(*col, 0.42 * (1 - k) ** 1.2)
            c.fill()


def sand_puff(c, t, t0, x, y, s=1.0, dur=1.5, n=110, seed=1, cols=("#d9c095", "#f2e2c0", "#b0925f"), a=0.95, up=1.0, wide=1.0):
    """Sand thrown up and settling again: a soft cloud with grains in it."""
    k = (t - t0) / dur
    if not 0 < k < 1:
        return
    r = rng(seed)
    out = 1 - (1 - k) ** 3
    for i in range(12):
        q = r.uniform(-1, 1)
        _rad(c, x + q * 210 * s * wide * (0.45 + 0.75 * out), y - (20 + 78 * r.random() * up * out) * s, (44 + 66 * out) * s,
             [(0, hexc(cols[0]), 0.26 * a * (1 - k) ** 1.3 * min(1, k * 8)), (1, hexc(cols[0]), 0)])
    for i in range(n):
        q = r.uniform(-1, 1)
        v = r.uniform(0.3, 1.0)
        px = x + (q * 120 + q * 230 * out * v * wide) * s
        py = y - (260 * v * up * k * (1 - k * 0.92) * (1.25 - abs(q) * 0.5)) * s + 8 * s * r.random()
        c.arc(px, py, r.uniform(1.4, 4.0) * s, 0, TAU)
        c.set_source_rgba(*hexc(r.choice(cols))[:3], a * min(1, k * 10) * (1 - ease((k - 0.7) / 0.3)))
        c.fill()


def micro(c, t, flow=0.0):
    def make():
        y, x = np.mgrid[0:HH, 0:W].astype(np.float32)
        d = np.clip(np.sqrt(((x - 540) / 900) ** 2 + ((y - 860) / 1150) ** 2), 0, 1)[..., None]
        return _surface(_rgb("#1f5772") * (1 - d) ** 1.3 + _rgb("#061626") * (1 - (1 - d) ** 1.3))
    c.set_source_surface(_cached("micro", make), 0, 0)
    c.paint()
    r = rng(61)
    for i in range(44):
        d = r.uniform(0.3, 1.0)
        x = (r.uniform(0, 1240) + (10 + flow) * d * t) % 1240 - 80
        y = (r.uniform(0, HH) - 12 * d * t) % HH
        _rad(c, x + 10 * math.sin(t * 0.6 + i), y, 10 + 46 * d * d, [(0, hexc("#8fd0de"), 0.16 * (1.2 - d)), (0.7, hexc("#8fd0de"), 0.09 * (1.2 - d)), (1, hexc("#8fd0de"), 0)])


_BEAM = []


def down_light(c, x, y, w1, h, a, col="#58f0dc"):
    """Blue-green light falling from her belly: soft at every edge (made once, with a little noise so it never bands)."""
    if a <= 0:
        return
    if not _BEAM:
        n = 420
        v = (np.arange(n) + 0.5)[:, None] / n
        u = np.abs((np.arange(n) + 0.5)[None, :] / n - 0.5) * 2
        e = np.clip(u / (0.16 + 0.84 * v), 0, 1)
        al = 0.60 * (1 - e * e * (3 - 2 * e)) * (1 - v) ** 1.45 * np.clip(v / 0.03, 0, 1)
        al = np.clip(al * 255 + np.random.default_rng(29).uniform(-0.5, 0.5, al.shape), 0, 255)
        buf = np.zeros((n, n, 4), np.uint8)
        q = hexc(col)
        for k, f in enumerate((q[2], q[1], q[0], 1.0)):
            buf[..., k] = np.round(al * f)
        _BEAM.append((cairo.ImageSurface.create_for_data(bytearray(buf.tobytes()), cairo.FORMAT_ARGB32, n, n, n * 4), n))
    surf, n = _BEAM[0]
    c.save()
    c.translate(x - w1, y)
    c.scale(2 * w1 / n, h / n)
    c.set_source_surface(surf, 0, 0)
    c.paint_with_alpha(clamp(a))
    c.restore()


def soft_pool(c, x, y, rx, ry, col, a):
    """A patch of light lying on the sand."""
    c.save()
    c.translate(x, y)
    c.scale(1, ry / rx)
    _rad(c, 0, 0, rx, [(0, hexc(col), a), (0.5, hexc(col), 0.45 * a), (1, hexc(col), 0)])
    c.restore()


def soft_dark(c, x, y, rx, ry, a):
    """A contact shadow on the sand."""
    soft_pool(c, x, y, rx, ry, "#04121d", a)


def lab(k):
    """A darkened laboratory wall and bench; k = how bright the lamp is."""
    def make(q):
        y, x = np.mgrid[0:HH, 0:W].astype(np.float32)
        d = np.clip(np.hypot((x - 540) / 900, (y - 620) / 1100), 0, 1)[..., None]
        wall = _rgb("#35525f") * (1 - d) ** 1.1 * (0.75 + 0.75 * q) + _rgb("#12242f") * (1 - (1 - d) ** 1.1)
        wall = wall + _rgb("#5a4a22") * q * np.clip(1 - d * 2.0, 0, 1) ** 2
        bench = _step(1046, 1050, y)[..., None]
        top = _rgb("#7a6049") * (0.45 + 0.35 * q) * (1 - 0.35 * np.clip((y - 1050) / 1000, 0, 1))[..., None] * (1 - 0.45 * d)
        edge = np.exp(-((y - 1054) / 6) ** 2)[..., None] * 0.16
        return _surface(wall * (1 - bench) + (top + edge) * bench)
    lo, hi = _cached("lab0", lambda: make(0.0)), _cached("lab1", lambda: make(1.0))
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, HH)
    c = cairo.Context(s)
    c.set_source_surface(lo, 0, 0)
    c.paint()
    c.set_source_surface(hi, 0, 0)
    c.paint_with_alpha(clamp(k))
    return s
