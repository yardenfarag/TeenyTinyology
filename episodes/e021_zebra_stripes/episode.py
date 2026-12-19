"""Episode 021 — Ziggy and Mustard: why zebras have stripes.

Settings:
  P  the horse farm (scenery.paddock, PW wide, ground GROUND): Ziggy's field on the left, the neighbour's on the right
  B  the top of an animal's back up close (scenery.backs): Mustard at her own scale, always coming in from the left
  R  the top rail of the fence (scenery.rail)
  C  parchment cards (screen coordinates)
  S  the African plain (scenery.savannah): a wild mother and her own brown foal, not Ziggy (the study was filmed in Britain)
Mustard is drawn at close to her true size in the wide shots, and a magnifying glass shows her face.
The scientific names are on the end card only.
Run:
    .venv/Scripts/python -m engine.ep look e021
    (render only through the run's queue)
"""
import math
import os

import cairo

from characters import mustard, ziggy
from engine import backgrounds as bg
from engine import style as styles
from engine import text as tx
from engine.core import TAU, back_out, clamp, ease, hexc, lerp, prog, window
from engine.kit import Cam, blinking, brand_plate, card, episode_audio, lens_on, paint
from engine.scene import Timeline, label, sparkles, tag
from engine.voice import narrate
from episodes.e021_zebra_stripes import art, scenery
from episodes.e021_zebra_stripes.scenery import BW, GROUND, PW, RAIL_Y, ridge
from episodes.e021_zebra_stripes.script import SCRIPT, SFX

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = "021-why-zebras-have-stripes"
INK = hexc("#3a2a1a")
CX = 540
TOP_LABEL_Y = 530
MS = 0.95                                    # Mustard's scale in the close-ups (about 14 px per mm)
TINY = 0.055                                 # and beside a whole animal


def wide(z, fx, fy, w, sy=1130.0):
    """kit.framed for a background wider than the frame."""
    z = max(1.0, z)
    return Cam(z, clamp(fx, 540 / z, w - 540 / z), clamp(fy, (sy - 170) / z, bg.HH - (2090 - sy) / z), 540, sy)


def wide_cam(keys, w):
    def cam(t):
        for (t0, z0, x0, y0), (t1, z1, x1, y1) in zip(keys, keys[1:]):
            if t < t1:
                k = ease(prog(t, t0, t1))
                return wide(lerp(z0, z1, k), lerp(x0, x1, k), lerp(y0, y1, k), w)
        return wide(*keys[-1][1:], w)
    return cam


def flight(keys):
    """A smooth path through (t, x, y) keys (Catmull-Rom in time). Returns f(t) -> (x, y, vx, vy)."""
    n = len(keys)
    tan = []
    for i in range(n):
        a, b = keys[max(0, i - 1)], keys[min(n - 1, i + 1)]
        tan.append(tuple((b[j] - a[j]) / (b[0] - a[0]) for j in (1, 2)))

    def f(t):
        if t <= keys[0][0]:
            return keys[0][1], keys[0][2], *tan[0]
        for i in range(n - 1):
            (t0, *p), (t1, *q) = keys[i], keys[i + 1]
            if t <= t1:
                h = t1 - t0
                u = (t - t0) / h
                h00, h10, h01, h11 = 2 * u ** 3 - 3 * u * u + 1, u ** 3 - 2 * u * u + u, -2 * u ** 3 + 3 * u * u, u ** 3 - u * u
                d00, d10, d11 = 6 * u * u - 6 * u, 3 * u * u - 4 * u + 1, 3 * u * u - 2 * u
                pos = [h00 * p[j] + h10 * h * tan[i][j] + h01 * q[j] + h11 * h * tan[i + 1][j] for j in (0, 1)]
                vel = [(d00 * p[j] - d00 * q[j]) / h + d10 * tan[i][j] + d11 * tan[i + 1][j] for j in (0, 1)]
                return (*pos, *vel)
        return keys[-1][1], keys[-1][2], *tan[-1]
    return f


def build(style_name):
    st = styles.get(style_name)
    TEASER = 0.9
    track, Q, caps, end = narrate(SCRIPT, os.path.join(HERE, "voice_cache"), t0=TEASER + 0.15)
    DUR = end + 4.7
    tl = Timeline(DUR, captions=caps)
    ctx = {"style": st, "vignette": bg.vignette(), "watermark": True, "fade_in": 0.0}
    q = Q

    # ------------------------------------------------------------------ the actors
    def equine(fn, c, t, x, y, s, left=False, off=0.0, **kw):
        kw.setdefault("blink", blinking(t, 0.4 + off, 3.3))
        kw.setdefault("breathe", math.sin(t * 1.7 + off))
        kw.setdefault("tail", t * 2.1 + off)
        kw.setdefault("swish", 0.35 + 0.25 * math.sin(t * 0.8 + off))
        kw.setdefault("ear", 0.5 * math.sin(t * 2.3 + off) * max(0, math.sin(t * 0.9 + off)))
        kw.setdefault("ear2", 0.5 * math.sin(t * 1.9 + 1 + off) * max(0, math.sin(t * 0.7 + 2 + off)))
        kw.setdefault("sway", t * 1.1 + off)
        c.save()
        c.translate(x, y)
        c.scale(-1 if left else 1, 1)
        fn(c, st, 0, 0, s, **kw)
        c.restore()

    def foal(c, t, x, y, s, **kw):
        equine(ziggy.draw, c, t, x, y, s, **kw)

    def mare(c, t, x, y, s, **kw):
        equine(ziggy.draw_mother, c, t, x, y, s, off=1.7, **kw)

    def horse(c, t, x, y, s, **kw):
        equine(ziggy.draw_horse, c, t, x, y, s, off=3.1, **kw)

    def fly(c, t, x, y, s, left=False, **kw):
        """Mustard (or another of her kind), clipped so her drawing group stays small."""
        kw.setdefault("phase", t)
        c.save()
        c.translate(x, y)
        c.rectangle(-240 * s, -240 * s, 480 * s, 400 * s)
        c.clip()
        c.scale(-1 if left else 1, 1)
        mustard.draw(c, st, 0, 0, s, **kw)
        c.restore()

    def speck(c, t, pos, s=TINY, trail=None, size=1.0, dark=0.55):
        """Mustard beside a whole animal: close to her true size, with a short dotted trail so the eye can follow her."""
        x, y, vx, vy = pos(t)
        if trail:
            for i in range(1, 15):
                px, py, *_ = pos(t - i * trail / 14)
                c.arc(px, py, 3.0 * size * (1 - i / 18), 0, TAU)
                c.set_source_rgba(*INK[:3], dark * (1 - i / 15))
                c.fill()
        moving = math.hypot(vx, vy) > 30
        fly(c, t, x, y, s, left=vx < -20, fly=1.0 if moving else 0.0)
        return x, y

    def glass(c, t, cam, at, L, a, **kw):
        """The magnifying glass with her in it."""
        def inner(cc):
            LX, LY, LR = L
            cc.set_source_rgba(*hexc("#dcebc6"))
            cc.paint()
            fly(cc, t, LX + 14 * LR / 140, LY + 4 + 5 * math.sin(t * 5), 0.98 * LR / 140, **kw)
        lens_on(c, t, L, cam.screen(*at), inner, a)

    def close(c, kind, cam):
        c.save()
        cam.apply(c)
        paint(c, scenery.backs(kind))

    def stand(x, s=MS):
        return ridge(x) - mustard.FEET_Y * s + 3

    def lean(x):
        return math.atan2(ridge(x + 60) - ridge(x - 60), 120)

    def streaks(c, x, y, vx, vy, a, s=1.0, ln_k=1.0):
        """Soft lines behind a fast flier."""
        d = math.hypot(vx, vy) or 1
        ux, uy = vx / d, vy / d
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for k, ln in ((-46, 150 * ln_k), (-8, 210 * ln_k), (34, 130 * ln_k)):
            x0, y0 = x - ux * 150 * s - uy * k * s, y - uy * 150 * s + ux * k * s
            g = cairo.LinearGradient(x0, y0, x0 - ux * ln * s, y0 - uy * ln * s)
            g.add_color_stop_rgba(0, 1, 1, 1, 0.75 * a)
            g.add_color_stop_rgba(1, 1, 1, 1, 0)
            c.set_source(g)
            c.set_line_width(8 * s)
            c.move_to(x0, y0)
            c.line_to(x0 - ux * ln * s, y0 - uy * ln * s)
            c.stroke()

    def bumpmark(c, x, y, t, t0, s=1.0):
        """Three little arcs and a few loose hairs where she hits."""
        k = prog(t, t0, t0 + 0.45)
        if not 0 < k < 1:
            return
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for i in range(5):
            a = -math.pi * (0.05 + 0.10 * i)
            r0, r1 = (104 + 60 * k) * s, (104 + 60 * k + 40 * (1 - k)) * s
            c.move_to(x + math.cos(a) * r0, y + math.sin(a) * r0)
            c.line_to(x + math.cos(a) * r1, y + math.sin(a) * r1)
            c.set_source_rgba(1, 0.98, 0.90, 0.95 * (1 - k))
            c.set_line_width(8 * max(s, 0.6))
            c.stroke()

    # ================================================================== P. the hook: a fly that can't settle
    F0 = q["ziggy"].start - 0.45
    LAND = q["hook"].word("land")
    HZ, HX, HY, HS = 1.42, 478, GROUND, 1.0
    cam_h = wide_cam([(0.0, HZ, HX + 62, 1168), (0.5, HZ, HX + 62, 1168), (F0 + 0.1, 1.56, HX + 62, 1178)], PW)
    b1, b2 = ziggy.back_world(HX, HY, HS, 0.55), ziggy.back_world(HX, HY, HS, 0.32)
    hook_fly = flight([(-0.6, 560, 820), (0.0, 505, 925), (0.75, b1[0], b1[1] - 5), (1.10, b1[0] + 70, b1[1] - 150), (1.7, b1[0] + 125, b1[1] - 185), (2.25, b1[0] + 70, b1[1] - 110),
                       (LAND, b2[0], b2[1] - 5), (LAND + 0.40, b2[0] + 20, b2[1] - 170), (F0 + 0.2, b2[0] + 30, b2[1] - 260)])
    L_HOOK = (250, 752, 138)

    def s_hook(c, t, ctx):
        cam = cam_h(t)
        c.save()
        cam.apply(c)
        paint(c, scenery.paddock())
        tw = max(window(t, 0.75, 1.3, 0.08, 0.3), window(t, LAND, LAND + 0.6, 0.08, 0.3))
        foal(c, t, HX, HY, HS, ear=-0.5 * tw + 0.3 * math.sin(t * 2), look=(-0.5 * tw, -0.2), tail=t * 2.1 + 1.6, swish=0.8, nod=-0.35 * tw, stamp=0.7 * math.sin(math.pi * prog(t, 1.35, 1.95)) + 0.8 * math.sin(math.pi * prog(t, LAND + 0.1, F0 + 0.05)))
        for b, th in ((b1, 0.75), (b2, LAND)):
            bumpmark(c, b[0], b[1] + 14, t, th, 0.42)
        x, y = speck(c, t, hook_fly, s=0.075, trail=0.55, size=1.5, dark=0.85)
        c.restore()
        hit = max(window(t, 0.72, 1.0, 0.05, 0.2), window(t, LAND - 0.03, LAND + 0.25, 0.05, 0.2))
        glass(c, t, cam, (x, y), L_HOOK, 1.0, fly=1.0, squash=1.0 * hit, happy=0.6 - 1.4 * hit, ang=-0.45 * hit)
        label(c, "What stripes do to a fly", CX, TOP_LABEL_Y, 1 - ease(prog(t, 1.3, 1.6)), size=60)       # the thumbnail

    tl.add(s_hook, 0.0, F0 + 0.1)

    # ================================================================== P. Ziggy and his mother
    M0 = q["mustard"].start - 0.5
    NAME_Z, BROWN = q["ziggy"].word("Ziggy"), q["ziggy"].word("brown")
    ZX, ZS = 300, 0.76
    MX_, M_S = 700, ZS * ziggy.MOTHER_K
    STOP = NAME_Z + 0.25
    T_IN = STOP - F0
    cam_z = wide_cam([(F0, 1.75, 330, 1210), (q["ziggy"].word("foal") + 0.3, 1.75, 345, 1210), (q["ziggy"].word("stripes") + 0.3, 1.04, 520, 1130), (M0 + 0.1, 1.06, 520, 1130)], PW)

    def s_ziggy(c, t, ctx):
        cam = cam_z(t)
        c.save()
        cam.apply(c)
        paint(c, scenery.paddock())
        k = prog(t, F0 - 0.3, STOP)
        dist = 330 * (1 - (1 - k) ** 1.6)                    # he walks in and comes to a stop
        near = ease(prog(t, BROWN + 0.2, BROWN + 1.0))
        mare(c, t, MX_, GROUND - 30, M_S, left=True, nod=0.5 * near, look=(0.3, 0.3))
        foal(c, t, ZX - 330 + dist, GROUND, ZS, walk=(dist - 330) / ZS, settle=prog(t, STOP - 0.1, STOP + 0.5), nod=-0.55 * near, look=(0.3 * near, -0.4 * near), happy=1.0)
        c.restore()
        hx, hy = cam.screen(*ziggy.back_world(ZX - 330 + 330 * (1 - (1 - prog(t, F0 - 0.3, STOP)) ** 1.6), GROUND, ZS, 0.55))
        tag(c, "Ziggy", hx, hy - 34, window(t, NAME_Z + 0.05, q["ziggy"].word("stripes") + 0.1, 0.3, 0.25), sub="zebra foal")
        label(c, "they darken as he grows", CX, TOP_LABEL_Y, window(t, q["ziggy"].word("stripes") + 0.1, M0 + 0.1, 0.3, 0.2), size=44)

    tl.add(s_ziggy, F0, M0 + 0.1, transition="cut")

    # ================================================================== R. Mustard on the fence
    H0 = q["hide"].start - 0.45
    NAME_M = q["mustard"].word("Mustard")
    RS = 2.05
    rail_fly = flight([(M0 - 0.2, -260, 700), (M0 + 0.25, 180, 900), (NAME_M - 0.12, 480, RAIL_Y - 74 * RS - 30), (NAME_M + 0.1, 520, RAIL_Y - 74 * RS + 4)])
    OFF = H0 - 0.38
    BLOOD, EGGS = q["mustard"].word("blood"), q["mustard"].word("eggs")

    def s_mustard(c, t, ctx):
        z = lerp(1.0, 1.30, ease(prog(t, NAME_M + 0.4, OFF)))
        cam = wide(z, 545, 1140, 1080)
        c.save()
        cam.apply(c)
        paint(c, scenery.rail())
        if t < NAME_M + 0.1:
            x, y, vx, vy = rail_fly(t)
            fly(c, t, x, y, RS, fly=1.0, reach=ease(prog(t, NAME_M - 0.45, NAME_M)), ang=-0.22 * ease(prog(t, NAME_M - 0.4, NAME_M)))
        elif t < OFF:
            dip = math.sin(math.pi * prog(t, NAME_M + 0.1, NAME_M + 0.4))
            stepping = window(t, NAME_M + 0.9, NAME_M + 1.9, 0.01, 0.01) > 0
            walked = 46 * ease(prog(t, NAME_M + 0.9, NAME_M + 1.9))
            taste = window(t, q["mustard"].word("blood") - 0.3, q["mustard"].word("blood") + 0.9, 0.3, 0.3)
            fly(c, t, 520 + walked, RAIL_Y - 74 * RS + 4 + 12 * dip + 1.6 * math.sin(t * 2.6), RS, walk=t * 15 if stepping else None, probe=taste,
                look=(0.7 * math.sin(t * 1.1), 0.5 * math.sin(t * 0.8 + 1)), happy=0.8)
        else:
            k = prog(t, OFF, H0 + 0.1)
            fly(c, t, 566 + 620 * k ** 1.7, RAIL_Y - 74 * RS + 4 - 360 * k ** 1.2, RS, fly=1.0, ang=-0.30)
        c.restore()
        tag(c, "Mustard", 620, 905, window(t, NAME_M + 0.1, q["mustard"].word("needs") - 0.3, 0.3, 0.2), sub="horsefly")
        gone = 1 - ease(prog(t, OFF - 0.02, OFF + 0.16))
        ab, ae = (back_out(prog(t, w - 0.08, w + 0.24)) for w in (BLOOD, EGGS))
        art.arrow(c, 540, 745, 34, ease(prog(t, EGGS - 0.15, EGGS + 0.1)) * gone)
        art.idea(c, st, "blood", 400, 745 + 4 * math.sin(t * 2.2), 92 * max(0.05, ab), t, alpha=clamp(ab) * gone)
        art.idea(c, st, "eggs", 680, 745 + 4 * math.sin(t * 2.2 + 1), 92 * max(0.05, ae), t, alpha=clamp(ae) * gone)
        label(c, "only the females bite", CX, 575, window(t, q["mustard"].word("needs") - 0.3, OFF + 0.3, 0.3, 0.2), size=46)

    tl.add(s_mustard, M0, H0 + 0.05, transition="cut")

    # ================================================================== P. straight in
    S0 = q["slow"].start - 0.40
    DX, DS = 600, 1.0
    cam_d = wide_cam([(H0, 1.0, 540, 1130), (q["hide"].word("flies") - 0.5, 1.12, 560, 1130), (S0 + 0.1, 1.40, 640, 1165)], PW)
    tgt = ziggy.back_world(DX, GROUND, DS, 0.50)
    in_fly = flight([(H0 - 0.6, -40, 640), (H0 + 0.5, 150, 760), (H0 + 1.5, 220, 800), (q["hide"].word("flies") - 0.2, 270, 820), (S0 + 0.15, tgt[0] - 26, tgt[1] - 34)])

    def s_hide(c, t, ctx):
        cam = cam_d(t)
        c.save()
        cam.apply(c)
        paint(c, scenery.paddock())
        g = 1 - ease(prog(t, q["hide"].word("flies") + 0.2, S0 - 0.1))
        foal(c, t, DX, GROUND, DS, graze=0.92 * g + 0.04 * math.sin(t * 2.6) * g, ear=0.3 - 0.8 * (1 - g))
        x, y = speck(c, t, in_fly, trail=0.7)
        c.restore()
        glass(c, t, cam, (x, y), (600, 560, 138), ease(prog(t, H0 + 0.25, H0 + 0.6)), fly=1.0, happy=1.0, look=(0.6, 0.3))

    tl.add(s_hide, H0, S0 + 0.05, transition="cut")

    # ================================================================== B. too fast
    R0 = q["horse"].start - 0.40
    HIT = q["bump"].word("bumps") + 0.05
    AWAY = q["bump"].word("flies")
    XB = 1290
    yb = stand(XB)

    def z_fly(t):
        """She keeps her speed, and even gains a little, right up to the hit (facts row 5)."""
        T = HIT - S0
        u = (t - S0) / T
        v = max(u, 0.0)
        return (330 + (XB - 330) * (0.74 * u + 0.26 * u * abs(u)), 800 + (yb + 8 - 800) * (0.22 * u + 0.78 * v ** 4),
                (XB - 330) * (0.74 + 0.52 * v) / T, (yb + 8 - 800) * (0.22 + 3.12 * v ** 3) / T)
    z_off = flight([(HIT, XB, yb + 8), (HIT + 0.22, XB - 120, yb - 150), (HIT + 0.60, XB - 170, yb - 240), (AWAY + 0.1, XB - 100, yb - 290), (AWAY + 0.75, XB + 250, yb - 470), (AWAY + 1.5, XB + 1100, yb - 900)])

    def s_slow(c, t, ctx):
        bf = z_fly if t < HIT else z_off
        x, y, vx, vy = bf(t)
        cam = wide(1.0, 540 + (x + 40 - 540) * 1.0 if t < HIT else lerp(XB + 40, XB + 70, ease(prog(t, HIT, AWAY + 0.6))), 1130, BW)
        close(c, "ziggy", cam)
        if t < HIT:
            streaks(c, x, y, vx, vy, ease(prog(t, S0, S0 + 0.8)), ln_k=1 + 0.9 * prog(t, S0 + 0.8, HIT))
            fly(c, t, x, y, MS, fly=1.0, reach=0.7 * ease(prog(t, HIT - 0.22, HIT)), ang=0.22, happy=0.5 - 0.6 * prog(t, HIT - 0.6, HIT), look=(0.6, 0.5))
        else:
            sq = math.exp(-(t - HIT) * 7)
            tumble = window(t, HIT, AWAY + 0.1, 0.15, 0.4)
            fly(c, t, x, y, MS, fly=1.0, squash=1.0 * sq, ang=0.30 - 1.15 * tumble + 0.25 * math.sin((t - HIT) * 11) * tumble, happy=-0.8 + 1.2 * ease(prog(t, AWAY, AWAY + 0.6)), reach=0.5 * tumble)
        bumpmark(c, XB + 50, yb + 50, t, HIT)
        c.restore()
        label(c, "the last half second, in slow motion", CX, TOP_LABEL_Y, window(t, S0 + 0.35, HIT - 0.05, 0.3, 0.2), size=40)

    tl.add(s_slow, S0, R0 + 0.05, transition="cut")

    # ================================================================== P. over the fence
    NS = q["horse"].word("She") - 0.50
    cam_n = wide_cam([(R0, 1.0, 560, 1130), (R0 + 0.25, 1.0, 560, 1130), (q["horse"].word("door") + 0.2, 1.04, 1470, 1130)], PW)
    HOX, HOS = 1400, 0.94
    hb = ziggy.back_world(HOX, GROUND, HOS, 0.45, "horse")
    over = flight([(R0 - 0.5, 480, 900), (R0 + 0.2, 640, 820), (R0 + 1.1, 1180, 760), (NS, 1330, 860), (NS + 0.4, hb[0], hb[1])])

    def s_next(c, t, ctx):
        cam = cam_n(t)
        c.save()
        cam.apply(c)
        paint(c, scenery.paddock())
        foal(c, t, 430, GROUND, 0.76, look=(0.4, -0.3), nod=-0.2)
        horse(c, t, HOX, GROUND, HOS, graze=0.0)
        speck(c, t, over, trail=0.6)
        c.restore()

    tl.add(s_next, R0, NS + 0.05, transition="cut")

    # ================================================================== B. an easy landing
    W0 = q["farm"].start - 0.25
    DOWN = q["horse"].word("lands") + 0.20
    XH = 1180
    h_fly = flight([(NS - 0.6, 420, 760), (NS, 720, 880), (NS + 0.5, 960, 1000), (DOWN - 0.35, 1120, stand(XH) - 60), (DOWN, XH, stand(XH) + 2)])

    def s_land(c, t, ctx):
        x, y, vx, vy = h_fly(t)
        close(c, "horse", wide(lerp(1.0, 1.18, ease(prog(t, DOWN, W0))), lerp(1080, XH + 10, ease(prog(t, NS, DOWN))), 1130, BW))
        r = ease(prog(t, DOWN - 0.75, DOWN - 0.15))
        if t < DOWN:
            fly(c, t, x, y, MS, fly=1.0, reach=r, ang=0.12 - 0.40 * r, happy=0.8)
        else:
            dip = math.sin(math.pi * prog(t, DOWN, DOWN + 0.3))
            step = 34 * ease(prog(t, DOWN + 0.5, DOWN + 1.3))
            fly(c, t, XH + step, stand(XH + step) + 7 * dip + 1.2 * math.sin(t * 3), MS, walk=t * 15 if 0 < step < 33.5 else None, happy=1.0, ang=lean(XH), look=(0.5 * math.sin(t * 2), 0.3),
                probe=ease(prog(t, DOWN + 1.2, DOWN + 1.6)))
        c.restore()
        label(c, "here she slows down first", CX, TOP_LABEL_Y, window(t, NS + 0.02, W0 + 0.05, 0.2, 0.1), size=44)

    tl.add(s_land, NS, W0 + 0.05, transition="cut")

    # ================================================================== P. the film camera
    T0 = q["ten"].start - 0.40
    FILM = q["farm"].word("filmed")
    cam_f = wide_cam([(W0, 1.42, 1035, 1200), (W0 + 0.35, 1.42, 1035, 1200), (W0 + 1.9, 1.0, 1035, 1130), (T0 + 0.1, 1.02, 1035, 1130)], PW)
    f1 = flight([(W0 - 1, 560, 800), (W0 + 0.8, 640, 930), (W0 + 1.5, 560, 900), (W0 + 2.3, 700, 880), (W0 + 3.2, 620, 800), (T0 + 1, 560, 900)])
    f2 = flight([(W0 - 1, 1500, 780), (W0 + 0.7, 1400, 900), (W0 + 1.6, 1330, 860), (W0 + 2.5, 1420, 930), (W0 + 3.3, 1460, 850), (T0 + 1, 1400, 800)])

    def s_farm(c, t, ctx):
        cam = cam_f(t)
        c.save()
        cam.apply(c)
        paint(c, scenery.paddock())
        mare(c, t, 722, GROUND - 60, 0.53, graze=0.05 + 0.05 * math.sin(t))
        horse(c, t, 1372, GROUND - 60, 0.62, left=True)
        speck(c, t, f1, s=0.05, trail=0.5)
        speck(c, t, f2, s=0.05, trail=0.5)
        k = back_out(prog(t, W0 + 0.1, W0 + 0.6))
        art.camera(c, st, 1035, 1385 + 260 * (1 - k), 0.95, t, rec=t > FILM - 0.1)
        c.restore()
        label(c, "3 zebras and 7 horses", CX, TOP_LABEL_Y, window(t, FILM - 0.1, T0 + 0.05, 0.3, 0.2), size=46)

    tl.add(s_farm, W0, T0 + 0.05, transition="cut")

    # ================================================================== C. out of ten
    D0 = q["differ"].start - 0.22
    THREE, ZEB, ONE = q["ten"].word("three"), q["ten"].word("zebra"), q["ten"].word("just")
    TEN = q["ten"].word("ten")

    def ten_flies(c, t, who, x, y, s, rowy, t_in, t_land, land):
        """Ten flies in two rows over one animal: `land` of them come down on its back, the rest turn away."""
        FS = 0.30
        for i in range(10):
            a = ease(prog(t, t_in + 0.05 * i, t_in + 0.05 * i + 0.3))
            if a <= 0:
                continue
            col, row = i % 5, i // 5
            hx = 540 + (col - 2) * 124 + (30 if row else -30) + 6 * math.sin(t * 2.2 + i * 1.9)
            hy = rowy + 70 * row + 7 * math.sin(t * 2.9 + i)
            sit = i in land
            j = land.index(i) if sit else 0
            k = ease(prog(t, t_land + 0.10 * j, t_land + 0.10 * j + 0.5)) if sit else ease(prog(t, t_land + 0.45 + 0.03 * i, t_land + 1.2 + 0.03 * i))
            if sit:
                u = (0.45,) if len(land) == 1 else (0.98, 0.58, 0.18)
                bx, by = ziggy.back_world(x, y, s, u[j], who)
                fly(c, t + i, lerp(hx, bx, k), lerp(hy, by - 74 * FS + 4, k), FS, fly=1.0 if k < 0.98 else 0.0, happy=1.0, alpha=a)
            else:
                fly(c, t + i, hx + 230 * k, hy - 34 * k, FS, fly=1.0, happy=0.2, alpha=a * (1 - k))

    def s_ten(c, t, ctx):
        card(c)
        z2 = ease(prog(t, ZEB - 0.22, ZEB + 0.12))
        near = 1 - ease(prog(t, ZEB - 0.75, ZEB + 0.05))     # close on the horse first, then back to see both
        z = lerp(1.0, lerp(1.10, 1.24, ease(prog(t, T0, THREE + 0.8))), near)
        ox, oy = 505, 250

        def scr(x, y):
            return (x - ox) * z + lerp(ox, 570, near), (y - oy) * z + oy
        c.translate(lerp(ox, 570, near), oy)
        c.scale(z, z)
        c.translate(-ox, -oy)
        horse(c, t, 455, 806, 0.60, nod=0.12 * math.sin(t * 1.6))
        ten_flies(c, t, "horse", 455, 806, 0.60, 236, max(T0, TEN - 0.5), THREE, [1, 7, 3])
        if z2 > 0:
            c.save()
            c.translate(0, 50 * (1 - z2))
            c.rectangle(0, 800, 1080, 560)
            c.clip()
            c.push_group()
            mare(c, t, 436, 1300, 0.52, nod=0.12 * math.sin(t * 1.9))
            c.pop_group_to_source()
            c.paint_with_alpha(z2)
            c.restore()
            ten_flies(c, t, "mother", 436, 1300, 0.52, 834, ZEB - 0.15, ONE, [7])
        c.restore()
        lx, ly = scr(790, 640)
        label(c, "28 in 100", min(lx + 36, 800), 170 + ly, window(t, THREE + 0.35, D0 + 0.12, 0.3, 0.12), size=48)
        label(c, "10 in 100", 790, 170 + 1170, window(t, ONE - 0.15, D0 + 0.12, 0.25, 0.12), size=48)

    tl.add(s_ten, T0, D0 + 0.05, transition="cut")

    # ================================================================== C. more than stripes
    C0 = q["coats"].start - 0.35

    def s_differ(c, t, ctx):
        card(c)
        z = lerp(0.94, 1.06, ease(prog(t, D0, C0)))
        c.translate(540, 820)
        c.scale(z, z)
        c.translate(-540, -820)
        sm = window(t, q["differ"].word("horses") - 0.1, C0 + 0.1, 0.5, 0.1)
        art.wisps(c, 270, 660, t, "#b9833f", sm)
        art.wisps(c, 830, 690, t + 0.4, "#7f8a78", sm)
        horse(c, t, 250, 1030, 0.62, swish=0.12, nod=0.15 * math.sin(t * 1.5))
        mare(c, t, 862, 1030, 0.55, left=True, tail=t * 7.5, swish=0.95, nod=0.45 * math.sin(t * 3.2), stamp=max(0.0, math.sin(t * 4.2)) ** 2)
        c.restore()
        label(c, "their smell", CX, 170 + 450, window(t, q["differ"].word("horses") - 0.1, C0 + 0.1, 0.3, 0.15), size=46)
        label(c, "how they move", CX, 170 + 1130, window(t, q["differ"].word("differ") - 0.55, C0 + 0.1, 0.3, 0.15), size=46)

    tl.add(s_differ, D0, C0 + 0.05, transition="cut")

    # ================================================================== P. the coats
    E0 = q["result"].start - 0.30
    BLK, WHT, STR = q["coats"].word("black"), q["coats"].word("white"), q["coats"].word("striped")
    OX, OS = 1400, 0.98
    cam_c = wide_cam([(C0, 1.05, OX + 118, 1130), (E0 + 0.1, 1.10, OX + 118, 1120)], PW)

    def s_coats(c, t, ctx):
        cam = cam_c(t)
        coat = None if t < BLK - 0.05 else "black" if t < WHT - 0.05 else "white" if t < STR - 0.05 else "striped"
        pop = sum(math.sin(math.pi * prog(t, w - 0.12, w + 0.22)) for w in (BLK, WHT, STR))
        c.save()
        cam.apply(c)
        paint(c, scenery.paddock())
        c.translate(OX, GROUND)
        c.scale(1 + 0.025 * pop, 1 - 0.03 * pop)
        horse(c, t, 0, 0, OS, coat=coat, nod=-0.25 * pop + 0.06 * math.sin(t * 1.3), look=(-0.3 * pop, 0.2))
        c.restore()
        bx, by = cam.screen(OX - 10, GROUND - 350 * OS)
        for w in (BLK, WHT, STR):
            sparkles(c, bx, by, t, w - 0.05, r=330, n=12, r0=0.6)
        label(c, "seven horses took turns", CX, TOP_LABEL_Y, window(t, q["coats"].word("team"), E0 + 0.05, 0.3, 0.2), size=44)

    tl.add(s_coats, C0, E0 + 0.05, transition="cut")

    # ================================================================== B. flies on cloth
    PLAIN, HARD = q["result"].word("plain"), q["result"].word("Hardly")
    G0 = E0 + (HARD - 0.25 - E0) * 0.5
    X0 = HARD - 0.25
    N0 = q["result"].end - 0.55
    A0 = q["africa"].start - 0.40

    def settle_flies(c, t, t0, spots, seed):
        """Several flies drop in one after another and stay."""
        for i, (x, dt, sc) in enumerate(spots):
            td = t0 + dt
            fx = flight([(td - 0.9, x - 520, 620 + 40 * ((i + seed) % 3)), (td - 0.35, x - 120, stand(x, sc) - 90), (td, x, stand(x, sc))])
            px, py, *_ = fx(t)
            if t < td:
                fly(c, t + i, px, py, sc, fly=1.0, reach=ease(prog(t, td - 0.5, td - 0.1)), ang=-0.15 * ease(prog(t, td - 0.5, td)), happy=0.8)
            else:
                fly(c, t + i, x, stand(x, sc) + 6 * math.sin(math.pi * prog(t, td, td + 0.25)) + math.sin(t * 3 + i), sc, ang=lean(x), happy=1.0, look=(0.5 * math.sin(t * 2 + i), 0.2),
                    probe=ease(prog(t, td + 0.4, td + 0.8)))

    def s_white(c, t, ctx):
        close(c, "white", wide(1.0, 1150, 1130, BW))
        settle_flies(c, t, E0, [(880, 0.08, 0.92), (1440, 0.35, 0.92), (1160, 0.62, 0.95)], 0)
        c.restore()

    def s_black(c, t, ctx):
        close(c, "black", wide(1.0, 1150, 1130, BW))
        settle_flies(c, t, G0, [(1010, 0.08, 0.94), (1545, 0.32, 0.92), (745, 0.52, 0.92), (1278, 0.75, 0.94)], 1)
        c.restore()

    tl.add(s_white, E0, G0 + 0.05, transition="cut")
    tl.add(s_black, G0, X0 + 0.05, transition="cut")

    miss = [(flight([(X0 - 0.7, 380, 640), (X0 - 0.1, 640, 900), (X0 + 0.45, 900, stand(900) + 8), (X0 + 0.7, 830, 960), (X0 + 1.5, 380, 560)]), X0 + 0.45),
            (flight([(X0 - 0.4, 620, 560), (X0 + 0.4, 1060, 760), (X0 + 0.9, 1400, 800), (X0 + 1.4, 1720, 680), (X0 + 2.2, 2250, 420)]), None),
            (flight([(X0 + 0.3, 420, 560), (X0 + 0.9, 880, 760), (X0 + 1.45, 1300, stand(1300) + 8), (X0 + 1.7, 1230, 955), (X0 + 2.5, 1560, 500)]), X0 + 1.45)]

    def s_striped(c, t, ctx):
        close(c, "striped", wide(1.0, 1150, 1130, BW))
        for i, (p, hit) in enumerate(miss):
            x, y, vx, vy = p(t)
            sq = math.exp(-(t - hit) * 7) if hit and t >= hit else 0
            after = hit is not None and t >= hit
            fly(c, t + i, x, y, 0.93, left=vx < -60 and t > (hit or 0) + 0.35, fly=1.0, squash=sq, ang=(-0.7 * math.exp(-(t - hit) * 2.2) if after else 0.22 if vy > 0 else -0.15), happy=-0.6 if after else 0.5)
            if hit:
                bumpmark(c, p(hit)[0] + 60, ridge(p(hit)[0]) - 50, t, hit)
        c.restore()

    tl.add(s_striped, X0, N0 + 0.05, transition="cut")

    HNX, HNS = 1330, 1.12
    cam_b = wide_cam([(N0, 1.25, HNX + 240, 1000), (A0 + 0.1, 1.36, HNX + 290, 960)], PW)
    hd = ziggy.head_world(HNX, GROUND, HNS, p=(92, -36), who="horse")
    jaw = ziggy.head_world(HNX, GROUND, HNS, p=(44, 36), who="horse")
    L_B = (790, 1245, 124)

    def on_head(cc):
        """In the glass: one of them, sitting on the short brown hair of the horse's nose."""
        LX, LY, LR = L_B
        cc.set_source_rgba(*hexc("#dcebc6"))
        cc.paint()
        cc.save()
        cc.translate(LX, LY)
        cc.scale(0.62, 0.62)
        cc.translate(-1150, -ridge(1150) - 62)
        cc.rectangle(900, 900, 500, 600)
        cc.clip()
        paint(cc, scenery.backs("horse"))
        cc.restore()

    def s_bare(c, t, ctx):
        cam = cam_b(t)
        c.save()
        cam.apply(c)
        paint(c, scenery.paddock())
        horse(c, t, HNX, GROUND, HNS, coat="striped", ear=-0.6 * window(t, N0 + 0.5, N0 + 1.1, 0.1, 0.3))
        for i in range(4):                                   # tiny flies round its head, two of them down on the cheek and brow
            speck(c, t, lambda tt, i=i: (hd[0] + 108 + (62 + 8 * i) * math.cos(tt * (2.3 + 0.3 * i) + i * 1.7), hd[1] - 92 + (26 + 5 * i) * math.sin((tt * (2.3 + 0.3 * i) + i * 1.7) * 1.2),
                                         -math.sin(tt * (2.3 + 0.3 * i) + i * 1.7) * 200, 60), s=0.06, trail=0.3)
        fly(c, t, *jaw, 0.06, ang=0.85)
        c.restore()
        tt = t - N0

        def inner(cc):
            on_head(cc)
            fly(cc, t, L_B[0] - 8, L_B[1] - 8 + 1.2 * math.sin(tt * 3), 0.82, happy=1.0, look=(0.5 * math.sin(tt * 2), 0.3), probe=ease(prog(tt, 1.0, 1.4)))
        hx, hy = cam.screen(*jaw)
        lens_on(c, t, L_B, (hx, hy), inner, ease(prog(t, N0 + 0.15, N0 + 0.5)))
        label(c, "bare heads: about as many flies", CX, TOP_LABEL_Y, window(t, N0 + 0.05, A0 + 0.1, 0.2, 0.12), size=46)

    tl.add(s_bare, N0, A0 + 0.05, transition="cut")

    # ================================================================== S. Africa
    B0 = q["best"].start - 0.35

    def s_africa(c, t, ctx):
        d = 190 * (t - A0)
        x1 = 560 + d
        cam = wide(1.0, x1 - 112, 1130, PW)
        c.save()
        cam.apply(c)
        paint(c, scenery.savannah())
        x2 = x1 - 490
        foal(c, t + 1.3, x2, GROUND - 20, 0.76 / ziggy.MOTHER_K, walk=(x2 + 400) / (0.76 / ziggy.MOTHER_K), nod=0.1, happy=0.6)
        mare(c, t, x1, GROUND - 20, 0.76, walk=x1 / 0.76, nod=0.2, swish=0.45, tail=t * 5)
        for i in range(5):
            f = 1.7 + 0.25 * i
            speck(c, t, lambda tt, i=i, f=f: (560 + 190 * (tt - A0) - 90 + 50 * i + 110 * math.cos(tt * f + i * 2.1), GROUND - 520 + 14 * i + 40 * math.sin(tt * f * 1.3 + i),
                                              -math.sin(tt * f + i * 2.1) * 200, 60), s=0.05, trail=0.35)
        c.restore()
        label(c, "one is a kind of sleeping sickness", CX, TOP_LABEL_Y, window(t, q["africa"].word("diseases"), B0 + 0.1, 0.3, 0.2), size=42)

    tl.add(s_africa, A0, B0 + 0.05, transition="cut")

    # ================================================================== C. the best explanation so far
    Y0 = q["how"].start - 0.40
    BEST = q["best"].word("far")

    def s_best(c, t, ctx):
        card(c)
        k = ease(prog(t, BEST - 0.15, BEST + 0.45))
        z = lerp(lerp(0.96, 1.0, ease(prog(t, B0, B0 + 1.0))), 1.10, ease(prog(t, BEST - 0.1, Y0)))
        ox, oy = 540, 1150
        c.translate(ox, oy)
        c.scale(z, z)
        c.translate(-ox, -oy)
        mare(c, t, 480, 800, 0.80, look=(0.2, 0.3), swish=0.8, nod=0.35 * math.sin(t * 1.7), stamp=max(0.0, math.sin(t * 2.1 + 0.6)) ** 3)
        for i, (kind, x) in enumerate((("lion", 268), ("fly", 540), ("sun", 812))):
            a = back_out(prog(t, B0 + 0.10 + 0.12 * i, B0 + 0.45 + 0.12 * i))
            if a <= 0:
                continue
            mine = kind == "fly"
            r = 122 * max(0.05, a) * (1 + 0.20 * k if mine else 1 - 0.14 * k)
            art.idea(c, st, kind, x, 1010 + 5 * math.sin(t * 2.0 + i), r, t, k=k if mine else 0.0, alpha=min(1, a) * (1 if mine else 1 - 0.55 * k))
        c.restore()
        side = window(t, B0 + 0.25, BEST + 0.35, 0.25, 0.3)
        label(c, "hiding", 268, 170 + 1190, side, size=40)
        label(c, "cooling", 812, 170 + 1190, side, size=40)
        label(c, "fewer flies", 540, 170 + 1222, window(t, B0 + 0.25, Y0 + 0.1, 0.25, 0.15), size=40)

    tl.add(s_best, B0, Y0 + 0.05, transition="cut")

    # ================================================================== B. still a mystery
    V0 = q["tail"].start - 0.40
    HOVX = 1130
    hov = flight([(Y0 - 0.5, 700, 700), (Y0 + 0.4, 960, 900), (Y0 + 1.1, HOVX, 985), (Y0 + 1.7, HOVX - 70, 940), (Y0 + 2.4, HOVX + 30, 985), (V0 - 0.4, HOVX - 40, 935), (V0 + 0.4, HOVX + 10, 930)])

    def s_how(c, t, ctx):
        z = lerp(1.0, 1.3, ease(prog(t, Y0, V0)))
        close(c, "ziggy", wide(z, HOVX + 10, 1060, BW))
        x, y, vx, vy = hov(t)
        fly(c, t, x, y, 1.25, fly=1.0, reach=0.3 + 0.3 * math.sin(t * 2.2), ang=0.10 + 0.10 * math.sin(t * 2.1), happy=0.2, look=(0.8 * math.sin(t * 3.0), 0.7))
        c.restore()
        label(c, "one idea: no big dark shape to aim at", CX, TOP_LABEL_Y, window(t, q["how"].word("stripes") - 0.2, V0 + 0.05, 0.3, 0.2), size=42)

    tl.add(s_how, Y0, V0 + 0.05, transition="cut")

    # ================================================================== P. and the tail
    Y1 = q["tail"].end + 0.95
    TAIL = q["tail"].word("tail")
    TX, TS = 478, 1.0
    cam_t = wide_cam([(V0, 1.40, TX + 62, 1168), (TAIL - 0.4, 1.50, TX + 62, 1175), (Y1, 1.54, TX + 62, 1178)], PW)
    spot = (TX - 80 * TS, GROUND - 292 * TS)
    SW = TAIL + 0.02
    t_fly = flight([(V0 - 0.5, 560, 780), (V0 + 0.3, 500, 900), (V0 + 1.0, spot[0] + 30, spot[1] - 80), (V0 + 1.5, *spot), (V0 + 1.7, *spot), (SW, *spot), (SW + 0.25, spot[0] + 60, spot[1] - 190),
                    (SW + 0.9, spot[0] + 250, spot[1] - 560), (SW + 1.5, spot[0] + 760, spot[1] - 900)])
    L_T = (250, 752, 138)

    def s_tail(c, t, ctx):
        cam = cam_t(t)
        c.save()
        cam.apply(c)
        paint(c, scenery.paddock())
        wind = window(t, SW - 0.40, SW - 0.05, 0.25, 0.12)
        hit = window(t, SW - 0.14, SW + 0.85, 0.14, 0.45)
        gone = ease(prog(t, SW + 0.3, SW + 0.8))
        down = V0 + 1.5 <= t < SW
        if down:
            foal(c, t, TX, GROUND, TS, ear=-0.6, ear2=0.2, flick=0.9 * wind - 1.15 * hit, swish=0.15, look=(-0.5, 0.1), happy=0.6)
            fly(c, t, *spot, TINY * 1.05, fly=0.0)
            x, y = spot
        else:
            foal(c, t, TX, GROUND, TS, ear=-0.5 * (1 - gone) + 0.4 * gone * math.sin(t * 4), flick=0.9 * wind - 1.15 * hit, swish=0.15 + 0.5 * gone, look=(-0.4 * (1 - gone), 0.0),
                 happy=lerp(0.5, 1.0, gone), nod=-0.6 * math.sin(math.pi * prog(t, SW + 0.4, SW + 1.2)), stamp=0.8 * math.sin(math.pi * prog(t, SW + 0.5, SW + 1.1)))
            x, y = speck(c, t, t_fly, trail=0.4)
        c.restore()
        al = ease(prog(t, V0 + 0.15, V0 + 0.45)) * (1 - ease(prog(t, SW + 0.15, SW + 0.4)))
        glass(c, t, cam, (x, y), L_T, al, fly=0.0 if down else 1.0, happy=1.0 if t < SW else -0.8, ang=0.0 if t < SW else -0.8 * prog(t, SW, SW + 0.2), probe=ease(prog(t, V0 + 1.7, V0 + 2.1)) if down else 0.0)
        hx, hy = cam.screen(*ziggy.head_world(TX, GROUND, TS))
        sparkles(c, hx, hy, t, SW + 0.45, r=170, n=9, r0=0.7)

    tl.add(s_tail, V0, Y1 + 0.1, transition="cut")

    # ================================================================== end card
    def s_end(c, t, ctx):
        card(c)
        ta = ease(prog(t, Y1 + 0.1, Y1 + 0.5))
        foal(c, t, 385, 775, 0.86, happy=1.0, nod=0.18 * math.sin(t * 1.5), look=(0.5, 0.1), swish=0.8)
        fly(c, t, 800 + 34 * math.sin(t * 1.5), 550 + 30 * math.sin(t * 2.3), 0.95, left=True, fly=1.0, happy=1.0)
        sub = hexc("#8a5a3a")
        tx.center(c, "Equus quagga", CX, 868, 58, INK, alpha=ta, italic=True)
        tx.center(c, "plains zebra", CX, 916, 36, sub, alpha=ta * 0.9, italic=True)
        tx.center(c, "Tabanus bromius", CX, 990, 58, INK, alpha=ta, italic=True)
        tx.center(c, "band-eyed brown horsefly", CX, 1038, 36, sub, alpha=ta * 0.9, italic=True)
        brand_plate(c, CX, 1180, ease(prog(t, Y1 + 0.2, Y1 + 0.7)))
        c.restore()

    tl.add(s_end, Y1, DUR + 0.1, transition="cut")

    # ================================================================== audio
    moods = [(0.0, "playful"), (F0, "cozy"), (M0, "curious"), (S0, "playful"), (R0, "cozy"), (W0, "curious"), (D0, "mystery"), (C0, "playful"),
             (A0, "quiet"), (B0, "wonder"), (Y0, "mystery"), (V0, "finale")]
    make_audio = episode_audio(DUR, Q, SCRIPT, SFX, track, moods)
    return tl, ctx, make_audio, Q


LOOK = ["teaser", "land", "ziggy", "brown", "mustard", "eggs", "hide", "in", "slow", "bump", "away", "next", "lands", "farm", "ten", "three", "one", "differ", "black", "white",
        "striped", "cloth1", "cloth2", "hardly", "bare", "africa", "disease", "ideas", "best", "how", "fly", "tail", "after", "end"]


def look_times(Q):
    q = Q
    return dict(zip(LOOK, [
        0.0, q["hook"].word("land") + 0.1, q["ziggy"].word("zebra") + 0.2, q["ziggy"].end + 0.1, q["mustard"].word("Mustard") + 0.5, q["mustard"].end - 0.2, q["hide"].word("hide") + 0.3,
        q["hide"].end, q["slow"].end - 0.6, q["bump"].word("bumps") + 0.1, q["bump"].word("flies") + 0.4, q["horse"].word("stripes"), q["horse"].end, q["farm"].end, q["ten"].word("ten") + 0.7,
        q["ten"].word("landed") + 0.4, q["ten"].end + 0.3, q["differ"].end, q["coats"].word("black") + 0.3, q["coats"].word("white") + 0.2, q["coats"].end, q["result"].word("flies") + 0.4,
        q["result"].word("ones"), q["result"].word("Hardly") + 0.9, q["result"].end + 0.8, q["africa"].word("biting"), q["africa"].end, q["best"].word("off") + 0.2, q["best"].end,
        q["how"].end - 0.2, q["tail"].word("make") + 0.3, q["tail"].word("tail") + 0.08, q["tail"].end + 0.5, q["tail"].end + 3.6]))


def key_times(Q):
    return list(look_times(Q).values())


def main():
    """`python -m episodes.<pkg>.episode stills|look|render|captions|check` — same as `python -m engine.ep <cmd> <ep>`."""
    from engine.ep import episode_main
    episode_main(__file__)


if __name__ == "__main__":
    main()
