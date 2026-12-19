"""Cast picture for e029: Dumpling and Twinkle in every pose the script needs.

python -m episodes.e029_moonlight_squid.cast_sheet OUT.png [strip.png]   (strip = a bigger swimming strip, to check the motion)
"""
import math
import sys

import cairo

from characters import dumpling as D
from characters import twinkle as T
from engine import style, text
from engine.core import TAU, hexc, rng, rounded_rect

W, H = 3000, 4560
CREAM = hexc("#f3ead8")
BEAT = TAU / 5.2                                             # one fin beat, seconds
st = style.get("illustrated")


def label(c, txt, x, y, size=36, col=CREAM):
    text.center(c, txt, x, y, size, col)


def panel(c, x, y, w, h, top, bottom):
    rounded_rect(c, x, y, w, h, 44)
    g = cairo.LinearGradient(0, y, 0, y + h)
    g.add_color_stop_rgba(0, *hexc(top))
    g.add_color_stop_rgba(1, *hexc(bottom))
    c.set_source(g)
    c.fill()


def clip_panel(c, x, y, w, h):
    """Light stays inside its own panel."""
    c.save()
    rounded_rect(c, x, y, w, h, 44)
    c.clip()


def crowd(glow, seed=1, n=70, s=0.15):
    """Sisters packed into the light pocket (pocket units)."""
    def inside(c):
        r = rng(seed)
        for i in range(n):
            a, d = i * 2.4, math.sqrt((i + 0.5) / n)
            T.draw_sister(c, 80 * d * math.cos(a), -8 + 62 * d * math.sin(a), s, r.uniform(0, TAU), glow, i % 12, tail=False)
    return inside


def paper(c, w, h):
    c.save()
    c.set_operator(cairo.OPERATOR_MULTIPLY)
    p = cairo.SurfacePattern(style._paper())
    p.set_extend(cairo.EXTEND_REFLECT)
    c.set_source(p)
    c.paint_with_alpha(0.6)
    c.restore()


def build(out):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    c.set_source_rgba(*hexc("#14304a"))
    c.paint()
    label(c, "e029: Dumpling (Hawaiian bobtail squid) and Twinkle (glowing bacterium)", W / 2, 84, 50)

    # 1 ---- the portrait and the hunt
    panel(c, 40, 150, 2920, 800, "#2f6a88", "#1b4560")
    D.draw(c, st, 640, 500, 2.05, phase=0.92)
    label(c, "Dumpling swimming", 640, 890)
    D.draw(c, st, 1860, 500, 1.75, phase=1.28, arms="hunt", reach=1.0, look=(0.7, 0.1))
    label(c, "hunting: arms open, two long tentacles shoot out", 2070, 890)

    # 2 ---- motion
    panel(c, 40, 980, 2920, 430, "#245874", "#1b4560")
    for i in range(8):
        D.draw(c, st, 226 + 360 * i, 1170, 0.70, phase=BEAT * i / 8)
    label(c, "one beat of her fins, 8 frames", W / 2, 1362)

    # 3 ---- in the sand
    panel(c, 40, 1440, 2920, 660, "#4f93a8", "#3a7a92")
    c.save()
    rounded_rect(c, 40, 1440, 2920, 660, 44)
    c.clip()
    base = 1830
    c.rectangle(40, base + 48, 2920, 400)
    c.set_source_rgba(*D.SAND.base)
    c.fill()
    r = rng(4)
    for _ in range(5200):
        x, y = r.uniform(40, 2960), r.uniform(base + 50, 2100)
        c.arc(x, y, r.uniform(1.5, 4.5), 0, TAU)
        c.set_source_rgba(*r.choice((D.SAND.light, D.SAND.dark))[:3], 0.5)
        c.fill()
    for x in range(40, 2961, 120):
        D._heap(_shift(c, x, base, 1.2), D._crest(36, 100), D.SAND, 900 + x)
        c.restore()
    for x, kw, txt in ((410, dict(), "resting on the sand"), (1130, dict(cover=0.35, dig=0.42), "digging in: arms rake sand over her"),
                       (1860, dict(cover=0.55), "half covered"), (2580, dict(cover=1.0, look=(0.3, -0.2)), "only her eyes out")):
        D.draw_front(c, st, x, base, 1.28, phase=0.6, **kw)
        label(c, txt, x, 2050, col=hexc("#4a3520"))
    c.restore()

    # 4 ---- from below
    panel(c, 40, 2130, 2920, 520, "#9fd8ea", "#9fd8ea")
    for i, g in enumerate((0, 0.4, 0.65, 1.0)):
        D.draw_below(c, st, 390 + 730 * i, 2350, 1.06, phase=0.3 + 0.5 * i, glow=g)
    ink = hexc("#173b50")
    label(c, "seen from below: a dark shape", 390, 2600, col=ink)
    label(c, "her light comes on", 1120, 2600, col=ink)
    label(c, "brighter", 1850, 2600, col=ink)
    label(c, "she fades into the light above", 2580, 2600, col=ink)

    # 5 ---- the light
    panel(c, 40, 2680, 2920, 720, "#123049", "#0c2136")
    clip_panel(c, 40, 2680, 2920, 720)
    D.draw(c, st, 420, 2900, 1.18, phase=0.35, glow=1.0)
    label(c, "belly light, shining down", 420, 3350)
    D.draw(c, st, 1120, 2900, 1.18, phase=0.35, glow=1.0, xray=1.0, inside=crowd(1.0, n=60), rays=True)
    label(c, "see-through belly: the light pocket", 1120, 3350)
    for x, k, g, txt in ((1740, 0.0, 0.0, "pocket, dark"), (2160, 0.0, 1.0, "full of light"), (2620, 0.9, 1.0, "ink curtain closed")):
        D.draw_pocket(c, st, x, 2960, 1.28, glow=g, ink=k, inside=crowd(g), phase=1.0)
        label(c, txt, x, 3350)
    c.restore()

    # 6 ---- small things about her
    panel(c, 40, 3430, 2920, 460, "#2a6280", "#1b4560")
    D.draw(c, st, 300, 3610, 0.82, phase=0.8, eye=0.0)
    label(c, "blinking", 300, 3838)
    D.draw(c, st, 830, 3610, 0.82, phase=0.8, spots=-1.0)
    label(c, "spots small: pale", 830, 3838)
    D.draw(c, st, 1360, 3610, 0.82, phase=0.8, spots=1.0)
    label(c, "spots swollen: dark", 1360, 3838)
    D.draw(c, st, 1960, 3610, 1.15, phase=0.5, baby=True)
    label(c, "just hatched (drawn big)", 1960, 3838)
    D.draw(c, st, 2560, 3610, 0.95, phase=0.2, arms="rest")
    D.draw(c, st, 2870, 3560, 0.095, phase=0.2, baby=True, dir=-1)
    label(c, "hatchling beside her, to scale", 2600, 3838)

    # 7 ---- Twinkle
    panel(c, 40, 3920, 2920, 600, "#102a42", "#0a1c30")
    clip_panel(c, 40, 3920, 2920, 600)
    T.draw(c, st, 330, 4110, 1.45, phase=0.3)
    label(c, "Twinkle, dark", 330, 4460)
    T.draw(c, st, 850, 4110, 1.45, phase=0.5, glow=1.0)
    label(c, "Twinkle, glowing", 850, 4460)
    for i, d in enumerate((0.3, 0.68, 1.0)):
        T.draw(c, st, 1430, 4010 + 120 * i, 0.80, phase=0.4 + i, glow=0.35, divide=d, halo=False)
    label(c, "splitting in two", 1430, 4460)
    for i, (x, y, a) in enumerate(((1860, 4040, 0.3), (2060, 4090, -0.9), (1900, 4230, 2.2), (2110, 4270, 0.1))):
        T.draw_sister(c, x, y, 0.72, a, 0.0, i, phase=i)
    label(c, "sisters, a few: dark", 1990, 4460)
    r = rng(12)
    T.halo_light(c, 2590, 4150, 420, 1.0)
    for i in range(64):
        a, q = i * 2.39996, math.sqrt((i + 0.5) / 64)
        T.draw_sister(c, 2590 + 290 * q * math.cos(a), 4150 + 185 * q * math.sin(a), 0.36, r.uniform(0, TAU), 1.0, i % 12, phase=i)
    T.draw(c, st, 2590, 4150, 0.62, phase=0.9, glow=1.0, halo=False)
    label(c, "packed together: all light up", 2590, 4460)
    c.restore()
    paper(c, W, H)
    surf.write_to_png(out)


def _shift(c, x, y, s):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    return c


def strip(out):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 2000, 1800)
    c = cairo.Context(surf)
    c.set_source_rgba(*hexc("#1b4560"))
    c.paint()
    for i in range(10):
        D.draw(c, st, 500 + 1000 * (i % 2), 190 + 350 * (i // 2), 1.25, phase=2 * BEAT * i / 10, pulse=max(0, math.sin(TAU * i / 10)) ** 2)
    surf.write_to_png(out)


if __name__ == "__main__":
    if len(sys.argv) > 2:
        strip(sys.argv[2])
    build(sys.argv[1])
