"""Shared building blocks for the Shorts: cameras, the lens, the end-card plate, worm paths, the audio mix.

These used to live inside episodes (e002 and e003) and later episodes imported them from there or copied them.
New episodes import from here:

    from engine.kit import Cam, framed, keyed_cam, card_cam, blinking, paint, drift, lens, brand_plate, \
        along, poly_len, safe_x, episode_audio
"""
import math
import os

import cairo
import numpy as np

from .core import TAU, back_out, clamp, ease, ellipse, hexc, lerp, prog, rng, rounded_rect
from .scene import wordmark


# ================================================================ cameras
class Cam:
    """Show world point (wx, wy) at screen point (sx, sy), zoomed by z."""

    def __init__(self, z=1.0, wx=540.0, wy=960.0, sx=540.0, sy=960.0):
        self.z, self.wx, self.wy, self.sx, self.sy = z, wx, wy, sx, sy

    def apply(self, c):
        c.translate(self.sx, self.sy)
        c.scale(self.z, self.z)
        c.translate(-self.wx, -self.wy)

    def screen(self, x, y):
        return (x - self.wx) * self.z + self.sx, (y - self.wy) * self.z + self.sy


def framed(z, fx, fy, sx=540.0, sy=1130.0, bg_h=None):
    """Cam showing world point (fx, fy) at (sx, sy), clamped so the frame never runs off the background.
    Scenes are drawn STAGE_LIFT higher, so the visible world band is y 170..2090 (sy defaults to its middle)."""
    if bg_h is None:
        from . import backgrounds as bg
        bg_h = bg.HH
    z = max(1.0, z)
    wx = clamp(fx, sx / z, 1080 - (1080 - sx) / z)
    wy = clamp(fy, (sy - 170) / z, bg_h - (2090 - sy) / z)
    return Cam(z, wx, wy, sx, sy)


def keyed_cam(keys, bg_h=None):
    """One continuous camera for a whole setting (judge lessons: "one setting, one camera").

    keys = [(t, zoom, focus_x, focus_y), ...] in time order. Returns cam(t): eased between neighbouring keys,
    held before the first and after the last, always clamped onto the background by `framed`.
    """
    def cam(t):
        for (t0, z0, x0, y0), (t1, z1, x1, y1) in zip(keys, keys[1:]):
            if t < t1:
                k = ease(prog(t, t0, t1))
                return framed(lerp(z0, z1, k), lerp(x0, x1, k), lerp(y0, y1, k), bg_h=bg_h)
        _, z0, x0, y0 = keys[-1]
        return framed(z0, x0, y0, bg_h=bg_h)
    return cam


def card_cam(t, t0, t1, z0=0.94, z1=1.30, fx=540, fy=980):
    """A diagram card needs a big push-in (judge lessons: 1.0→1.17 over 11 s was invisible)."""
    z = lerp(z0, z1, ease(prog(t, t0, t1)))
    return Cam(z, fx, fy + 20 * ease(prog(t, t0, t1)), 540, 980)


# ================================================================ small motion helpers
def blinking(t, off=0.0, every=3.1):
    """True for the 0.13 s of a blink, every `every` seconds (offset per character so they don't blink together)."""
    return ((t + off) % every) < 0.13


def drift(t, x, y, ax=10, ay=6, sp=0.7):
    """Gentle idle float around (x, y)."""
    return x + ax * math.sin(t * sp), y + ay * math.sin(t * sp * 1.37 + 1.1)


def paint(c, surf):
    c.set_source_surface(surf, 0, 0)
    c.paint()


def safe_x(x, half_w, lo=60, hi=900):
    """Clamp a label's centre x so the whole label stays inside the safe zone (x 60..900)."""
    return clamp(x, lo + half_w, hi - half_w)


# ================================================================ worms on paths
def along(poly, head_d, length, n=60):
    """Points of a worm lying on a polyline: head at arc-length head_d, body trailing `length` behind it."""
    seg = [math.dist(p, q) for p, q in zip(poly, poly[1:])]

    def at(d):
        d = max(0.0, d)
        for (p, q), L in zip(zip(poly, poly[1:]), seg):
            if d <= L or L == seg[-1] and (p, q) == (poly[-2], poly[-1]):
                f = d / L if L else 0.0
                return lerp(p[0], q[0], min(f, 1.0)), lerp(p[1], q[1], min(f, 1.0))
            d -= L
        return poly[-1]

    return [at(head_d - length * k / (n - 1)) for k in range(n)]


def poly_len(poly):
    return sum(math.dist(p, q) for p, q in zip(poly, poly[1:]))


# ================================================================ parchment cards (diagrams)
def card(c):
    """Start a full-screen parchment card: undoes the stage lift, so the caller draws in SCREEN coordinates.
    The caller restores once when the card is done."""
    from . import backgrounds as bg
    c.save()
    c.translate(0, 170)
    paint(c, bg.parchment())


def float_in(c, t, ox=540, oy=900, amp=2.2, span=None, push=(0.95, 1.3)):
    """Card actors drift, breathe and push in over the scene `span` (judge lessons: a flat card needs a big
    push-in, not a polite one). Labels stay still: draw them after the caller's restore."""
    c.save()
    c.translate(ox + 14 * amp * math.sin(t * 0.7), oy + 10 * amp * math.sin(t * 0.9 + 1.0))
    c.rotate(0.025 * amp * math.sin(t * 0.5))
    k = 1 + 0.03 * amp * math.sin(t * 0.8)
    if span:
        k *= lerp(push[0], push[1], ease(prog(t, span[0], span[1])))
    c.scale(k, k)
    c.translate(-ox, -oy)


# ================================================================ series props
def lens(c, x, y, r, inner, a=1.0, t=0.0):
    """The channel's magnifying glass: a round window onto something tiny. inner(c) draws in world coords,
    clipped to the glass. The handle points down-left, away from the app's right rail."""
    if a <= 0:
        return
    from branding.banner import GOLD, NAVY
    k = back_out(min(1.0, a * 1.25))
    c.save()
    c.translate(x, y)
    c.scale(k, k)
    c.translate(-x, -y)
    c.push_group()
    hx, hy = x - r * 0.72, y + r * 0.72                        # handle
    c.move_to(hx, hy)
    c.line_to(hx - r * 0.42, hy + r * 0.42)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgba(*NAVY[:3], 1)
    c.set_line_width(r * 0.16)
    c.stroke()
    for dy, grow, al in ((10, 10, 0.08), (5, 5, 0.10)):           # soft shadow
        c.arc(x, y + dy, r + grow, 0, TAU)
        c.set_source_rgba(0.2, 0.1, 0.05, al)
        c.fill()
    c.save()
    c.arc(x, y, r, 0, TAU)
    c.clip()
    c.set_source_rgba(*hexc("#fbefe2"))
    c.paint()
    inner(c)
    g = cairo.RadialGradient(x - r * 0.4, y - r * 0.5, 0, x - r * 0.4, y - r * 0.5, r * 0.9)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.22)                    # glass glint
    g.add_color_stop_rgba(1, 1, 1, 1, 0)
    c.set_source(g)
    c.paint()
    c.restore()
    c.arc(x, y, r, 0, TAU)
    c.set_source_rgba(*GOLD[:3], 1)
    c.set_line_width(r * 0.09)
    c.stroke()
    c.arc(x, y, r * 0.955, 0, TAU)
    c.set_source_rgba(1, 0.97, 0.9, 0.7)
    c.set_line_width(3)
    c.stroke()
    c.pop_group_to_source()
    c.paint_with_alpha(min(1.0, a * 1.5))
    c.restore()
    from . import scene
    scene._record("lens", "", c, x - r, y - r, 2 * r, 2 * r, a)


LENS_INK = (0.12, 0.16, 0.23)


def thread(c, x0, y0, x1, y1, a):
    """The dashed thread from a tiny thing to the magnifying glass that shows it."""
    if a <= 0:
        return
    c.save()
    c.move_to(x0, y0)
    c.line_to(x1, y1)
    c.set_source_rgba(*LENS_INK, 0.55 * a)
    c.set_line_width(3)
    c.set_dash([8, 8])
    c.stroke()
    c.set_dash([])
    c.arc(x0, y0, 11, 0, TAU)
    c.set_source_rgba(*LENS_INK, 0.7 * a)
    c.set_line_width(3)
    c.stroke()
    c.restore()


def lens_on(c, t, L, target, inner, a):
    """The magnifying glass at L = (x, y, r) in scene coords, tied by a thread to the thing it shows."""
    if a <= 0:
        return
    LX, LY, LR = L
    dx, dy = target[0] - LX, target[1] - LY
    d = math.hypot(dx, dy)
    if d > LR + 16:
        thread(c, target[0], target[1], LX + dx / d * LR, LY + dy / d * LR, a)
    lens(c, LX, LY, LR, inner, a, t)


def dropping(c, t, hit, x, y0, water, bed):
    """A bird's dropping falls from (x, y0) and lands in the water (line `water`, bed `bed`) at time `hit`; the worm eggs it carries spread
    out under water as a faint amber haze (far too small to see one by one at this scale)."""
    k = prog(t, hit - 0.42, hit)
    if 0 < k < 1:                                            # a loose, runny splat: never one neat oval (reads as an egg)
        y = lerp(y0, water, k * k)
        for dx, dy, rx, ry, col in ((0, 0, 7, 10, "#f2eee0"), (5, -17, 4, 11, "#e9e4d2"), (-5, 13, 4, 6, "#8d8452"),
                                    (3, -36, 2.6, 8, "#f2eee0"), (-3, -7, 3, 5, "#7c7446"), (-7, -27, 2.2, 4, "#8d8452")):
            ellipse(c, x + dx, y + dy * (0.6 + k), rx, ry, 0.12 * dx / 5)
            c.set_source_rgba(*hexc(col)[:3], 0.95)
            c.fill()
    if t < hit:
        return
    s = t - hit
    for j in range(2):                                       # rings on the surface
        kk = prog(s, j * 0.15, 0.7 + j * 0.15)
        if 0 < kk < 1:
            ellipse(c, x, water, 14 + 70 * kk, 3 + 9 * kk, 0)
            c.set_source_rgba(1, 1, 1, 0.9 * (1 - kk))
            c.set_line_width(3)
            c.stroke()
    kk = prog(s, 0, 0.45)
    if 0 < kk < 1:                                           # a few drops jump up
        for j in range(5):
            a = -math.pi * (0.2 + 0.6 * j / 4)
            c.arc(x + math.cos(a) * 60 * kk, water + math.sin(a) * 60 * kk + 90 * kk * kk, 4.5 * (1 - kk), 0, TAU)
            c.set_source_rgba(1, 1, 1, 0.9)
            c.fill()
    cl = 1 - prog(s, 0.0, 1.6)
    if cl > 0:                                               # the dropping itself, dissolving
        ellipse(c, x, water + 20 + 22 * s, 20 + 30 * s, 11 + 14 * s, 0)
        c.set_source_rgba(0.98, 0.97, 0.9, 0.5 * cl)
        c.fill()
    r = rng(5)
    grow = ease(prog(s, 0.0, 2.4))
    for i in range(50):                                      # the eggs: an amber haze, sinking and spreading
        a, d = r.uniform(0, TAU), r.uniform(0.12, 1.0)
        px = x + math.cos(a) * d * 170 * grow + 6 * math.sin(t * 0.9 + i)
        py = min(bed - 8, water + 18 + abs(math.sin(a)) * d * 130 * grow + 14 * s)
        c.arc(px, py, 2.1, 0, TAU)
        c.set_source_rgba(0.79, 0.56, 0.29, 0.8 * min(1.0, s * 3))
        c.fill()


def brand_plate(c, x, y, a, max_w=640):
    """Series logo plate for the end card (navy pill + the wordmark with the lens 'o'), centred at (x, y)."""
    if a <= 0:
        return
    from branding.banner import NAVY
    k = back_out(min(1.0, a * 1.3))
    size = 100
    c.save()
    c.translate(x, y)
    c.scale(0.9 + 0.1 * k, 0.9 + 0.1 * k)
    c.push_group()
    # measure through the shared wordmark helper by drawing it once into a scratch group
    c.push_group()
    tot = wordmark(c, 0, 0, size, alpha=0.0)
    c.pop_group()
    size *= min(1.0, max_w / tot)
    c.push_group()
    tot = wordmark(c, 0, 0, size, alpha=0.0)
    c.pop_group()
    pw, ph = tot + size * 0.9, size * 1.55
    rounded_rect(c, -pw / 2, -ph / 2 + 6, pw, ph, ph / 2)
    c.set_source_rgba(0.1, 0.08, 0.05, 0.18)
    c.fill()
    rounded_rect(c, -pw / 2, -ph / 2, pw, ph, ph / 2)
    c.set_source_rgba(*NAVY[:3], 1)
    c.fill()
    wordmark(c, 0, size * 0.3, size, alpha=1.0)
    c.pop_group_to_source()
    c.paint_with_alpha(a)
    from . import scene
    scene._record("plate", "brand plate", c, -pw / 2, -ph / 2, pw, ph, a)
    c.restore()


# ================================================================ audio
def episode_audio(dur, cues, script, sfx_list, voice, moods, music_gain=0.5, head=0.4, tail=0.8):
    """Returns make_audio(path) -> path: the series mix for one episode.

    Theme shaped by `moods` [(t, mood), ...], every word-anchored effect in `sfx_list`, every silent beat's
    `Line.sfx` (exactly as in the approved narration preview), music ducked under the voice, a faded tail,
    normalised to -14 LUFS with one linear gain (`mix.normalize_linear`). The theme is sliced from a longer score so there is music on frame 0
    and no digital silence under the end card (e002 judge pass 2).
    """
    from .audio import mix, music, sfx
    from .audio.common import SR, Bus
    from .voice import sfx_events

    def make_audio(path):
        full = music.score(dur + head + 8.0, moods)
        i0 = int(head * SR)
        bed = full[i0:i0 + int(dur * SR)]
        fx = Bus(dur, 5)
        for t0, name, gain in sfx_events(sfx_list, cues):
            fx.add(t0, sfx.LIB[name](), 0.0, gain)
        for ln in script:
            if ln.sfx:
                fx.add(cues[ln.id].start, sfx.LIB[ln.sfx](), 0.0, 0.5)
        n = int(dur * SR)
        out = mix.mixdown(n, music=bed, sfx=fx.buf, voice=voice, music_gain=music_gain)
        k = int(tail * SR)                   # ride the theme out under the end card instead of cutting
        out[-k:] *= np.linspace(1.0, 0.0, k)[:, None] ** 1.5
        # One gain + a soft limiter on the few peaks (e008: ffmpeg loudnorm went non-linear on one transient and the
        # AAC file came out at +1.2 to +2.3 dBTP; the Lessons have used normalize_linear since l001).
        mix.normalize_linear(mix.soft_lowpass(out), path)   # e008: roll off >15 kHz so AAC doesn't overshoot
        return path

    return make_audio
