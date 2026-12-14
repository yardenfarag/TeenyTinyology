"""Soft painting tools for the calm videos: no ink outlines. Shapes are lit like real, rounded things (a height is
guessed from each shape, then light falls on it), and fur is thousands of fine hairs that take the colour under them.

Images here are float32 arrays, colours 0..1. `surface()` turns one into a cairo surface."""
import math

import cairo
import numpy as np
from PIL import Image

from engine.core import hexc

TAU = 2 * math.pi


def rgb(col):
    return np.array(hexc(col)[:3] if isinstance(col, str) else col[:3], np.float32)


# ---------------------------------------------------------------- arrays
def gauss(a, r):
    """Gaussian-like blur of a float array (three box passes), radius r ~ sigma."""
    if r < 0.4:
        return a
    out = a.astype(np.float32)
    k = max(1, int(round(r * 1.0)))
    for _ in range(3):
        for ax in (0, 1):
            pad = [(0, 0)] * out.ndim
            pad[ax] = (k + 1, k)
            c = np.cumsum(np.pad(out, pad, mode="edge"), axis=ax, dtype=np.float64)
            n = out.shape[ax]
            hi = np.take(c, np.arange(2 * k + 1, n + 2 * k + 1), axis=ax)
            lo = np.take(c, np.arange(0, n), axis=ax)
            out = ((hi - lo) / (2 * k + 1)).astype(np.float32)
    return out


def noise(h, w, sy, sx, seed=0, octaves=3):
    """Smooth random field, mean 0, about -1..1. sy, sx = size of the blobs in px (make one long for wood or cloth)."""
    rg = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32)
    amp = 1.0
    for _ in range(octaves):
        g = rg.standard_normal((max(2, int(h / sy) + 3), max(2, int(w / sx) + 3))).astype(np.float32)
        out += amp * np.asarray(Image.fromarray(g).resize((w, h), Image.BICUBIC))
        amp *= 0.5
        sy, sx = max(1.0, sy / 2), max(1.0, sx / 2)
    return out / 1.6


def mask(h, w, *paths):
    """0..1 coverage of some cairo paths (their union)."""
    s = cairo.ImageSurface(cairo.FORMAT_A8, w, h)
    c = cairo.Context(s)
    for p in paths:
        p(c)
        c.set_source_rgba(1, 1, 1, 1)
        c.fill()
    s.flush()
    return np.ndarray((h, w), np.uint8, s.get_data(), strides=(s.get_stride(), 1)).astype(np.float32) / 255


def surface(col, alpha=None, dither=True):
    """HxWx3 colour + HxW alpha -> cairo surface. A little noise hides the steps in dark, slow gradients."""
    h, w = col.shape[:2]
    a = np.ones((h, w), np.float32) if alpha is None else np.clip(alpha, 0, 1)
    v = np.clip(col, 0, 1) * a[..., None] * 255
    if dither:
        v = v + (np.random.default_rng(1).random((h, w, 1), np.float32) - 0.5) * 1.6 * (a[..., None] > 0.98)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    p = np.ndarray((h, w, 4), np.uint8, s.get_data(), strides=(s.get_stride(), 4, 1))
    al = np.round(a * 255)
    p[..., :3] = np.clip(np.minimum(np.round(v), al[..., None]), 0, 255)[..., ::-1]
    p[..., 3] = al
    s.mark_dirty()
    return s


def array(s):
    """cairo ARGB surface -> (colour, alpha) with the colour un-premultiplied."""
    s.flush()
    h, w = s.get_height(), s.get_width()
    p = np.ndarray((h, w, 4), np.uint8, s.get_data(), strides=(s.get_stride(), 4, 1)).astype(np.float32) / 255
    a = p[..., 3]
    return p[..., 2::-1] / np.maximum(a, 1e-4)[..., None], a


# ---------------------------------------------------------------- light
def normals(m, radii, k=1.0, bump=None):
    """Guess how a flat shape bulges towards us: blurs of its mask at several sizes, summed, are its height."""
    h = np.zeros_like(m)
    for r in radii:
        h += r * 0.9 * gauss(m, r)
    if bump is not None:
        h = h + bump
    gy, gx = np.gradient(h)
    nx, ny = -gx * k, -gy * k
    nz = 1 / np.sqrt(1 + nx * nx + ny * ny)
    return nx * nz, ny * nz, nz


def light(albedo, n, L):
    """L: dict(amb, sky, key, dir, rim, wrap). All colours; dir points from the thing to the lamp."""
    nx, ny, nz = n
    up = 0.5 - 0.5 * ny
    d = np.array(L["dir"], np.float32)
    d /= np.linalg.norm(d)
    w = L.get("wrap", 0.35)
    lam = np.clip((nx * d[0] + ny * d[1] + nz * d[2] + w) / (1 + w), 0, 1) ** 1.25
    rim = np.clip(1 - nz, 0, 1) ** 1.6 * np.clip(-ny + 0.15, 0, 1)
    e = (rgb(L["amb"]) + rgb(L["sky"]) * up[..., None] + rgb(L["key"]) * lam[..., None])
    return albedo * e + rgb(L["rim"]) * rim[..., None] * (0.35 + 0.65 * albedo)


def over(dst, da, src, sa):
    """Composite (src, sa) over (dst, da), both un-premultiplied."""
    a = sa + da * (1 - sa)
    c = (src * sa[..., None] + dst * (da * (1 - sa))[..., None]) / np.maximum(a, 1e-4)[..., None]
    return c, a


def hairs(col, m, field, n, length, width, seed, jitter=0.12, spread=0.22, alpha=0.75, edge=True):
    """Cover a lit shape in fine hairs. field(x, y) -> angle they lie in. Returns (colour, alpha) with a furry edge."""
    h, w = m.shape
    rg = np.random.default_rng(seed)
    s = surface(col, m, dither=False)
    c = cairo.Context(s)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    ys, xs = np.nonzero(m > 0.6)
    k = rg.integers(len(xs), size=n)
    px, py = xs[k] + rg.random(n), ys[k] + rg.random(n)
    ang = field(px, py) + rg.normal(0, spread, n)
    ln = rg.uniform(length[0], length[1], n)
    tone = 1 + rg.normal(0, jitter, n)
    base = np.clip(col[ys[k], xs[k]] * tone[:, None], 0, 1)
    bend = rg.normal(0, 0.25, n)
    wd = rg.uniform(width[0], width[1], n)
    al = alpha * rg.uniform(0.5, 1.0, n)
    for i in range(n):
        x, y, a, q = px[i], py[i], ang[i], ln[i]
        a2 = a + bend[i]
        mx, my = x + math.cos(a) * q * 0.5, y + math.sin(a) * q * 0.5
        c.move_to(x, y)
        c.curve_to(mx, my, mx, my, mx + math.cos(a2) * q * 0.5, my + math.sin(a2) * q * 0.5)
        b = base[i]
        c.set_source_rgba(b[0], b[1], b[2], al[i])
        c.set_line_width(wd[i])
        c.stroke()
    return array(s)


def sprite(col, a):
    return surface(col, a, dither=False)
