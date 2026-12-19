"""Episode 017 — Lentil and Biscuit: how a tick that can't jump gets onto a dog.

Settings:
  F  the field (scenery.field, ground GY): Biscuit walks, real footfalls, paws planted (art.draw_dog)
  B  one blade of grass at Lentil's scale: the blade is wider than she is, except at the tip
  K  Biscuit's coat / ear skin at Lentil's scale
  L  a lab bench: charged rabbit fur and four young ticks (no names, no faces)
  H  at home on the rug (art.draw_lie)
At Biscuit's scale Lentil is a speck: her face is shown through the magnifying glass.
The pull is drawn happening to Lentil once, on "a small pull may be enough" (hedged: lab result, facts.md rows 9-11).
Feeding and swelling are on paper, because nobody lets that happen in this story ("If nobody finds her").
Run:
    .venv/Scripts/python -m engine.ep look e017
"""
import math
import os

import cairo

from characters import biscuit, lentil, person
from engine import backgrounds as bg
from engine import style as styles
from engine import text as tx
from engine.core import TAU, Palette, back_out, clamp, ease, ellipse, hexc, lerp, prog, rng, smooth_path, window
from engine.kit import Cam, blinking, brand_plate, card, episode_audio, float_in, keyed_cam, lens, lens_on, paint
from engine.scene import Timeline, label, soft_bubble, sparkles, tag
from engine.voice import narrate
from episodes.e017_dog_tick import art, scenery as sc
from episodes.e017_dog_tick.script import SCRIPT, SFX

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = "017-how-a-tick-gets-onto-your-dog"
INK = hexc("#3a2a1a")
CX = 540
TOP_LABEL_Y = 530
GY = 1400                                    # the path in the field; the rug at home
TITLE = "How a tick gets onto your dog"
GLOVE = Palette("#a9cfe0", "#dcf0f7", "#7aa6ba", "#3f6272")


def lerp_col(a, b, k):
    return tuple(lerp(a[i], b[i], k) for i in range(3))


def build(style_name):
    st = styles.get(style_name)
    TEASER = 0.9
    track, Q, caps, end = narrate(SCRIPT, os.path.join(HERE, "voice_cache"), t0=TEASER + 0.15)
    q = Q
    Y1 = q["end"].end + 1.1                   # the end card
    DUR = Y1 + 4.4
    tl = Timeline(DUR, captions=caps)
    ctx = {"style": st, "vignette": bg.vignette(), "watermark": True, "fade_in": 0.0}

    # ------------------------------------------------------------------ the actors
    def tick(c, t, x, y, s, **kw):
        kw.setdefault("blink", blinking(t, 0.7, 2.9))
        kw.setdefault("wave", t * 2.6)
        kw.setdefault("breathe", math.sin(t * 2.2))
        lentil.draw(c, st, x, y, s, **kw)

    def dog(c, t, x, y=GY, s=1.0, left=False, **kw):
        kw.setdefault("eyes", 0.0 if blinking(t, 0.4, 3.3) else 1.0)
        kw.setdefault("breathe", math.sin(t * 2.4))
        kw.setdefault("tail", t * 7)
        kw.setdefault("ear", 0.5 * math.sin(t * 2.9) * max(0, math.sin(t * 0.8)))
        kw["t"] = t
        c.save()
        c.translate(x, y)
        c.scale(-1 if left else 1, 1)
        art.draw_dog(c, st, 0, 0, s, **kw)
        c.restore()

    def lie(c, t, x, y, s, **kw):
        kw.setdefault("eyes", 0.0 if blinking(t, 0.4, 3.3) else 1.0)
        kw.setdefault("breathe", math.sin(t * 2.0))
        kw.setdefault("tail", t * 5)
        kw.setdefault("ear", 0.35 * math.sin(t * 2.9) * max(0, math.sin(t * 0.8)))
        art.draw_lie(c, st, x, y, s, **kw)

    def sway(t, a=1.0):
        return a * (0.010 * math.sin(t * 1.25) + 0.005 * math.sin(t * 2.7 + 1))

    def on_blade(c, t, tip, s, fn, a=1.0, length=1800):
        """The blade and whoever sits on it swing together, round a point far below."""
        c.save()
        px, py = tip[0], tip[1] + 2200
        c.translate(px, py)
        c.rotate(sway(t, a))
        c.translate(-px, -py)
        sc.blade(c, tip, length, s)
        fn(c)
        c.restore()

    # ================================================================== F. the hook: the tick, the dog, the gap
    L0, M0 = q["lentil"].start, q["meal"].start
    S0 = q["static"].start
    JUMP, FLY = q["hook"].word("jump"), q["hook"].word("fly")
    STAT, REACHW = q["static"].word("static"), q["static"].word("reach")
    HT, HS = (330, 800), 1.42                               # the blade's tip, Lentil's size
    HX, DS, HY = 772, 0.55, 1345                            # he is far off behind her: small, low and out of focus
    cam_h = keyed_cam([(0.0, 1.0, 540, 1130), (S0 - 0.35, 1.05, 540, 1120), (STAT + 0.3, 1.14, 520, 1085), (L0 + 0.1, 1.20, 516, 1070)])

    def s_hook(c, t, ctx):
        cam = cam_h(t)
        c.save()
        cam.apply(c)
        far, fk = sc.blurred("field", lambda cc: paint(cc, sc.field()))
        sc.soft(c, far, fk)
        ch = ease(prog(t, STAT - 0.25, STAT + 0.4))

        def behind(cc):
            dog(cc, t, HX, HY, DS, left=True, low=window(t, 0.5, FLY + 0.1, 0.8, 0.6) * (0.72 + 0.10 * math.sin(t * 6)), static=1.5 * ch, happy=0.8, tongue=0.6 * (1 - ch) * (0.6 + 0.4 * math.sin(t * 9)), wag=1.0)
            sc.tall(cc, t, -40, 1120, HY + 110, (70, 150), 80, seed=2)
        sc.live_blur(c, behind, (-60, 900, 1200, 600), 5)
        art.sparks(c, t, [(HX - 80 + 46 * i, HY - DS * (388 + 26 * (i % 2))) for i in range(6)] + [(HT[0] + 232 + 22 * (i % 2), HT[1] + 40 + 70 * i) for i in range(4)], ch, 21)
        # the jump that goes nowhere: she crouches, strains upward, and sinks back, feet on the blade all the while
        j = prog(t, JUMP - 0.12, JUMP + 0.62)
        sq = -0.17 * math.sin(math.pi * clamp(j / 0.38)) + 0.13 * math.sin(math.pi * clamp((j - 0.38) / 0.45))
        up = window(t, FLY - 0.35, FLY + 0.9, 0.25, 0.4)

        def she(cc):
            x, y = HT[0], HT[1] + 150 * HS
            cc.save()
            cc.translate(x, y + 128 * HS)
            cc.scale(1 - 0.5 * sq, 1 + sq)
            cc.translate(-x, -(y + 128 * HS))
            r_ = ease(prog(t, REACHW - 0.3, REACHW + 0.3))
            tick(cc, t, x, y, HS, quest=1, grip=20, reach=r_, happy=lerp(0.7, -0.25, window(t, JUMP + 0.3, STAT, 0.25, 0.4)), look=(lerp(0.2, 1, r_), -0.9 * up))
            cc.restore()
        on_blade(c, t, HT, HS, she, a=1.3)
        b = prog(t, FLY - 0.75, FLY + 1.15)                  # somebody who can
        if 0 < b < 1:
            art.butterfly(c, lerp(1160, -80, b), 660 + 46 * math.sin(b * 11) - 60 * math.sin(math.pi * b), 1.6, t, math.pi + 0.25 * math.cos(b * 11))
        c.restore()
        label(c, TITLE, CX, 530, 1 - ease(prog(t, JUMP + 0.1, JUMP + 0.4)), size=48)         # the thumbnail

    tl.add(s_hook, 0.0, L0 + 0.1, trans_dur=0.3)

    # ================================================================== B. Lentil
    SIZE, SEED = q["lentil"].word("size"), q["lentil"].word("poppy")
    LEN, YOU = q["lentil"].word("Lentil"), q["lentil"].word("young")
    BS = 1.75
    cam_l = keyed_cam([(L0 - 0.1, 1.0, 540, 1130), (SIZE, 1.12, 540, 1080)])

    def walk(t, t0, t1, d):
        """(distance still to go, distance walked, moving 0..1) for a walk of d px that eases in and out."""
        k = ease(prog(t, t0, t1))
        return d * (1 - k), d * k, window(t, t0, t1, 0.12, 0.25)

    def s_lentil(c, t, ctx):
        cam = cam_l(t)
        left, gone, mv = walk(t, L0 - 0.3, YOU - 0.2, 300)
        c.save()
        cam.apply(c)
        paint(c, bg.bokeh())
        on_blade(c, t, (540, -260), BS, lambda cc: tick(cc, t, 540, 1040 + left, BS, dist=gone / BS, moving=mv, happy=1.0, look=(0.3 * math.sin(t * 1.3), 0.2)), length=2600)
        c.restore()
        sx, sy = cam.screen(540, 1040 + left - 165 * BS)
        tag(c, "Lentil", sx, max(sy, 560), window(t, LEN - 0.2, SIZE + 0.1, 0.25, 0.05))
        sparkles(c, sx, sy + 200, t, LEN, r=300, n=9, r0=0.6)
        label(c, "a little over 1 millimetre", CX, TOP_LABEL_Y, window(t, YOU, SIZE + 9, 0.3, 0.05), size=42)

    tl.add(s_lentil, L0 - 0.05, SIZE, transition="cut")

    # ------------------------------------------------------------------ true size, on a fingertip
    FS = 0.36                                                # 208 units of Lentil = 1.4 mm, so 1 mm = 149 units
    MM = 149 * FS

    def s_size(c, t, ctx):
        k = prog(t, SIZE - 0.1, M0 + 0.1)
        z = lerp(1.0, 1.22, ease(k))
        c.save()
        c.translate(540, 1000)
        c.scale(z, z)
        c.translate(-540, -1000)
        paint(c, bg.bokeh())
        art.fingertip(c, st, 540, 700, 15.0 * MM)
        art.poppy_seed(c, 640, 1000, 1.0 * MM)
        left, gone, mv = walk(t, SIZE - 0.3, SEED + 0.5, 70)
        ellipse(c, 450 - left, 1010, 40, 34)
        c.set_source_rgba(0.35, 0.18, 0.1, 0.16)
        c.fill()
        tick(c, t, 450 - left, 1000, FS, ang=math.pi / 2, dist=gone / FS, moving=mv, happy=1.0)
        c.restore()
        label(c, "a little over 1 millimetre", CX, TOP_LABEL_Y, window(t, SIZE - 9, M0 + 0.1, 0.3, 0.05), size=42)
        tag(c, "poppy seed", 540 + 100 * z, 1000 - 30 * z, window(t, SIZE - 0.05, M0 + 0.1, 0.15, 0.05), size=36)

    tl.add(s_size, SIZE - 0.05, M0 + 0.1, transition="cut")

    # ------------------------------------------------------------------ what she needs
    C0 = q["climb"].start
    BIG, BLOOD = q["meal"].word("big"), q["meal"].word("blood")
    cam_u = keyed_cam([(M0 - 0.1, 1.0, 540, 1130), (C0 + 0.1, 1.13, 540, 1060)])

    def s_meal(c, t, ctx):
        c.save()
        cam_u(t).apply(c)
        paint(c, bg.bokeh())
        on_blade(c, t, (540, -260), 1.35, lambda cc: tick(cc, t, 540, 1225, 1.35, happy=0.9, look=(0.0, -0.9)), length=2600)
        k = back_out(prog(t, M0 - 0.1, M0 + 0.4))
        for x, y, r, d in ((540, 985, 13, 0.0), (552, 935, 20, 0.08)):
            c.arc(x, y, r * max(0, back_out(prog(t, M0 - 0.1 + d, M0 + 0.25 + d))), 0, TAU)
            c.set_source_rgba(1, 0.982, 0.95, 0.95)
            c.fill()
        if k > 0.02:
            c.save()
            c.translate(540, 760)
            c.scale(k, k)
            soft_bubble(c, -345, -150, 690, 285, 1.0, r=140)
            lentil.draw(c, st, -218, 10, 0.46, happy=0.8, blink=blinking(t, 0.7, 2.9))
            for draw_ in (lambda: art.drop(c, 0, 4, 46), lambda: lentil.draw(c, st, 212, 12, 0.66, kind="adult", face=False)):     # what is coming, faintly
                c.push_group()
                draw_()
                c.pop_group_to_source()
                c.paint_with_alpha(0.13)
            dk = back_out(prog(t, BIG - 0.15, BIG + 0.3))
            art.drop(c, 0, 4 + 5 * math.sin(t * 3), 46 * dk)
            gk = back_out(prog(t, BLOOD - 0.1, BLOOD + 0.35))
            if gk > 0.02:
                lentil.draw(c, st, 212, 12, 0.66 * gk, kind="adult", happy=0.9, blink=blinking(t, 1.3, 2.7))
            for x0, kk in ((-116, dk), (70, gk)):            # arrows
                if kk > 0.2:
                    c.move_to(x0, 0)
                    c.line_to(x0 + 24, 0)
                    c.move_to(x0 + 14, -10)
                    c.line_to(x0 + 26, 0)
                    c.line_to(x0 + 14, 10)
                    c.set_source_rgba(*INK[:3], 0.7 * min(1, kk))
                    c.set_line_width(5)
                    c.set_line_cap(cairo.LINE_CAP_ROUND)
                    c.set_line_join(cairo.LINE_JOIN_ROUND)
                    c.stroke()
            c.restore()
        c.restore()
        label(c, "one meal at each stage of her life", CX, TOP_LABEL_Y, window(t, M0 + 0.2, C0 + 0.1, 0.3, 0.05), size=38)

    tl.add(s_meal, M0 - 0.05, C0 + 0.1, transition="cut")

    # ================================================================== B. the climb, and the wait
    N0 = q["sense"].start
    HOLD, GRAB = q["climb"].word("holds"), q["climb"].word("grab")
    CS, CT = 1.0, (540, 700)
    TOPY = CT[1] + 150 * CS
    cam_c = keyed_cam([(C0 - 0.1, 1.0, 540, 1180), (HOLD + 0.2, 1.10, 540, 1010), (N0 + 0.1, 1.16, 540, 1000)])

    def s_climb(c, t, ctx):
        cam = cam_c(t)
        far, fk = sc.blurred("field", lambda cc: paint(cc, sc.field()))
        c.save()
        cam.apply(c)
        sc.soft(c, far, fk)
        d = 400 * (t - (C0 + 1.3))                           # an animal goes by, out of focus and out of reach
        if d > 0:
            sc.live_blur(c, lambda cc: art.draw_dog(cc, st, -260 + d * 0.62, 1250, 0.62, dist=d, walking=1.0, t=t, tail=t * 6), (-160, 820, 1300, 480), 7)
        left, gone, mv = walk(t, C0 - 0.5, HOLD - 0.15, 560)
        hold = ease(prog(t, HOLD - 0.4, HOLD - 0.1))
        qst = back_out(prog(t, HOLD - 0.05, HOLD + 0.5))
        snap = math.sin(math.pi * prog(t, GRAB - 0.05, GRAB + 0.5))
        on_blade(c, t, CT, CS, lambda cc: tick(cc, t, 540, TOPY + left, CS, dist=gone / CS, moving=mv * (1 - hold), grip=20, hold=hold, quest=clamp(qst - 0.45 * snap, 0, 1.06),
                                               happy=0.8, look=(0.8 * math.sin(t * 1.5) * clamp(qst), -0.5)), a=1.6)
        c.restore()
        label(c, "usual way: it brushes past, she holds on", CX, TOP_LABEL_Y, window(t, q["climb"].word("waits") - 0.35, N0 + 0.1, 0.3, 0.05), size=38)

    tl.add(s_climb, C0 - 0.05, N0 + 0.1, transition="cut")

    # ------------------------------------------------------------------ what her front legs pick up
    B0 = q["biscuit"].start
    SENS, BRE, WAR, SME = q["sense"].word("Sensors"), q["sense"].word("breath"), q["sense"].word("warmth"), q["sense"].word("smell")
    NS, NT = 1.95, (540, 830)
    NY = NT[1] + 150 * NS
    cam_n = keyed_cam([(N0 - 0.1, 1.0, 540, 1130), (B0 + 0.1, 1.12, 540, 1060)])

    def curl(c, x, y, r, a, col, w=7):
        """A soft puff of breath: a little spiral."""
        c.new_path()
        for i in range(26):
            k = i / 25
            an = k * 4.4 + 0.6
            (c.line_to if i else c.move_to)(x + math.cos(an) * r * (1 - 0.75 * k), y + math.sin(an) * r * 0.75 * (1 - 0.75 * k))
        c.set_source_rgba(*col[:3], a)
        c.set_line_width(w)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()

    def s_sense(c, t, ctx):
        cam = cam_n(t)
        c.save()
        cam.apply(c)
        paint(c, bg.bokeh())
        glow = ease(prog(t, SENS - 0.1, SENS + 0.5)) * (0.75 + 0.25 * math.sin(t * 6))

        def stream(t0, kind):
            for i in range(9):
                u = (t - t0 + 0.45) / 1.25 - i * 0.13
                if not 0 < u < 1:
                    continue
                m = -1 if i % 2 else 1
                f = (540 + m * 108 * NS, NY - 192 * NS)
                x = lerp(1010 if m > 0 else 70, f[0], ease(min(1, u * 1.15))) + 26 * math.sin(u * 9 + i)
                y = lerp(560 + 60 * (i % 3), f[1], ease(u)) + 34 * math.sin(u * 7 + i * 2)
                a = math.sin(math.pi * min(1, u * 1.08)) * 0.95
                if kind == 0:
                    curl(c, x, y, 40, a, (0.97, 0.99, 1.0), 9)
                elif kind == 1:
                    g = cairo.RadialGradient(x, y, 0, x, y, 62)
                    g.add_color_stop_rgba(0, 1, 0.62, 0.30, 0.75 * a)
                    g.add_color_stop_rgba(1, 1, 0.62, 0.30, 0)
                    c.set_source(g)
                    c.arc(x, y, 62, 0, TAU)
                    c.fill()
                else:
                    for j in range(7):
                        c.arc(x + 46 * math.cos(j * 2.4) * (0.4 + j / 9), y + 34 * math.sin(j * 2.4) * (0.4 + j / 9), 10.5 - 0.8 * j, 0, TAU)
                        c.set_source_rgba(*hexc("#8a5fa8")[:3], 0.8 * a)
                        c.fill()
        for k, t0 in enumerate((BRE, WAR, SME)):
            stream(t0, k)
        on_blade(c, t, NT, NS, lambda cc: tick(cc, t, 540, NY, NS, quest=1, grip=20, sensor=glow, happy=0.8, look=(0.5 * math.sin(t * 2.2), -1.0), wave=t * 3.2), a=0.7)
        c.restore()
        label(c, "a tiny pit on each front leg", CX, TOP_LABEL_Y, window(t, SENS + 0.1, B0 + 0.1, 0.3, 0.05), size=40)

    tl.add(s_sense, N0 - 0.05, B0 + 0.1, transition="cut")

    # ================================================================== F. Biscuit
    R0, BAL = q["charge"].start, q["charge"].word("like")
    NAME, LOVES = q["biscuit"].word("Biscuit"), q["biscuit"].word("loves")
    V = 300.0                                                # walking speed, px/s (about 40 cm/s: an easy, sniffing walk)
    X1 = 600
    TS = B0 + 2.45                                           # he stops to sniff

    def track_x(t):
        """Biscuit's place and how much he is walking: in, a stop at X1, and on again."""
        a = X1 - V * max(0.0, TS - t)
        g = max(0.0, t - (R0 - 0.2))
        b = V * 0.8 * (g - 0.35 * (1 - math.exp(-g / 0.35)))
        return a + b, 1 - ease(prog(t, TS - 0.15, TS + 0.5)) * (1 - ease(prog(t, R0 - 0.5, R0 + 0.1)))

    def wide(z, wx, wy=1130):
        return Cam(z, clamp(wx, 540 / z, 2160 - 540 / z), clamp(wy, 960 / z, 2160 - 960 / z), 540, 1130)

    def cam_w(t):
        x, _ = track_x(t)
        k1, k2 = ease(prog(t, LOVES - 0.3, LOVES + 0.7)), ease(prog(t, R0 - 0.2, R0 + 0.8))
        z = lerp(lerp(1.0, 1.14, k1), 1.30, k2)
        return wide(z, lerp(lerp(540, 650, k1), x + 50, k2), lerp(lerp(1130, 1150, k1), 1170, k2))

    def s_walk(c, t, ctx):
        cam = cam_w(t)
        x, wk = track_x(t)
        low = window(t, TS - 0.1, R0 + 0.15, 0.75, 0.6)
        ch = ease(prog(t, R0 + 0.5, q["charge"].word("static") + 0.2))
        c.save()
        cam.apply(c)
        sc.field_wide(c)
        dog(c, t, x, GY, 1.0, dist=x, walking=wk, low=low * (0.80 + 0.06 * math.sin(t * 7)), static=ch, happy=0.9, wag=0.55 + 0.45 * low)
        art.sparks(c, t, [(x - 180 + 58 * i, GY - 384 - 22 * (i % 2)) for i in range(6)] + [(x - 70 + 74 * i, GY - 168) for i in range(3)], ch, 22)
        sc.tall(c, t, -60, 2200, 1590, (90, 190), 170, seed=2, push=(x + 30, 300, 26 * wk))
        sc.tall(c, t, 1060, 2200, 1600, (270, 420), 60, seed=12, push=(x + 40, 330, 90))        # taller grass brushes along his side
        c.restore()
        hx, hy, _ = art.head_at(0, x, wk)
        sx, sy = cam.screen(x + hx, GY + hy - 118)
        tag(c, "Biscuit", min(sx, 800), sy, window(t, NAME - 0.15, TS + 0.5, 0.2, 0.2))
        sparkles(c, min(sx, 800), sy + 110, t, NAME, r=210, n=8, r0=0.6)

    tl.add(s_walk, B0 - 0.05, BAL - 0.05, transition="cut")

    # ------------------------------------------------------------------ the balloon
    A0 = q["lab"].start
    RUB, HAIRW = q["charge"].word("rubbed"), q["charge"].word("hair")

    def s_balloon(c, t, ctx):
        z = lerp(1.0, 1.10, ease(prog(t, BAL - 0.1, A0 + 0.1)))
        rub = window(t, BAL - 0.2, HAIRW - 0.05, 0.1, 0.25)
        lift = ease(prog(t, RUB - 0.3, HAIRW + 0.15))
        bx = 600 + 58 * math.sin(t * 13) * rub
        by = 706 - 100 * ease(prog(t, HAIRW - 0.2, HAIRW + 0.3)) + 16 * math.cos(t * 13) * rub
        c.save()
        c.translate(540, 1000)
        c.scale(z, z)
        c.translate(-540, -1000)
        paint(c, sc.home())
        art.draw_girl(c, st, 540, 1130, 1.5, t, blink=blinking(t, 0.2, 2.6), look=(0.3, -0.8), wide=0.3 * lift)
        art.rising_hair(c, 540, 1130, 204, (bx, by), t, lift)
        art.balloon(c, st, bx, by, 140, t)
        art.hand(c, st, bx + 4, by + 161, (1330, by + 360), 1.15)                            # somebody holds it by the knot
        c.restore()

    tl.add(s_balloon, BAL - 0.1, A0 + 0.1, transition="cut")

    # ================================================================== L. the lab
    W0 = q["wild"].start
    PULL = q["lab"].word("pulled")
    cam_a = keyed_cam([(A0 - 0.1, 1.0, 540, 1130), (PULL - 0.1, 1.55, 540, 1150)])

    def s_lab(c, t, ctx):
        cam = cam_a(t)
        c.save()
        cam.apply(c)
        paint(c, sc.lab())
        y = lerp(760, 1010, ease(prog(t, A0 - 0.2, PULL - 0.3)))
        for rx, ry, col, a in ((190, 34, "#8fa9b3", 0.35), (182, 30, "#e8f3f5", 0.95), (160, 24, "#d3e6ea", 0.9)):       # a glass dish
            ellipse(c, 540, 1360 - (0 if rx == 190 else 6), rx, ry)
            c.set_source_rgba(*hexc(col)[:3], a)
            c.fill()
        ellipse(c, 540, 1354, 182, 30)
        c.set_source_rgba(*hexc("#7fa0ab"))
        c.set_line_width(3)
        c.stroke()
        for dx, dy in ((-70, 3), (-20, -8), (36, 5), (84, -3)):
            lentil.draw_far(c, 540 + dx, 1354 + dy, 4.2)
        art.sparks(c, t, [(540 - 150 + 60 * i, y + 190) for i in range(6)], ease(prog(t, A0 + 0.3, A0 + 0.8)), 17)
        art.rabbit_fur(c, st, 540, y, 400, t, charge=1.0)
        person.draw_hand(c, st, 560, y + 4, (1300, y - 560), 1.35, glove=GLOVE)
        c.restore()

    tl.add(s_lab, A0 - 0.05, PULL - 0.1, transition="cut")

    PS = 0.62
    SPOT = [(250, 0.00, True), (452, 0.22, True), (640, 0.10, False), (862, 0.34, True)]

    def s_pull(c, t, ctx):
        z = lerp(1.0, 1.10, ease(prog(t, PULL - 0.2, W0)))
        c.save()
        c.translate(540, 1050)
        c.scale(z, z)
        c.translate(-540, -1050)
        paint(c, sc.lab_close())
        ellipse(c, 540, 1392, 468, 112)                      # the dish
        c.set_source_rgba(*hexc("#7f9aa4")[:3], 0.4)
        c.fill()
        ellipse(c, 540, 1378, 468, 110)
        c.set_source_rgba(*hexc("#e6f2f4"))
        c.fill_preserve()
        c.set_source_rgba(*hexc("#7fa0ab"))
        c.set_line_width(5)
        c.stroke()
        ellipse(c, 540, 1376, 430, 94)
        c.set_source_rgba(*hexc("#d5e8ec"))
        c.fill()
        r = rng(8)
        for i in range(620):                                 # the fur, hanging in from above
            x = r.uniform(-60, 1140)
            ln = r.uniform(330, 560)
            sc._hair(c, x, 170 + r.uniform(-60, 60), math.pi / 2 + r.uniform(-0.14, 0.14) + 0.012 * math.sin(t * 3 + i), ln, r.uniform(5, 9),
                     (*lerp_col(art.RABBIT.base, art.RABBIT.light if i % 3 else art.RABBIT.dark, r.random()), 1), r.uniform(-40, 40), (*art.RABBIT.line[:3], 0.28))
        for i, (x, dl, goes) in enumerate(SPOT):
            t0 = PULL - 0.02 + dl
            k = prog(t, t0, t0 + 0.55) if goes else 0.0
            y = lerp((1362, 1386, 1330, 1376)[i], 745 - 24 * (i % 2), k * k)
            air = math.sin(math.pi * clamp(k))
            sq = 0.10 * math.sin(math.pi * prog(t, t0 - 0.35, t0 + 0.02)) if goes else 0.0
            if k < 1:
                ellipse(c, x, (1362, 1386, 1330, 1376)[i] + 10, 62 * (1 - 0.6 * k), 20 * (1 - 0.6 * k))
                c.set_source_rgba(0.25, 0.3, 0.32, 0.22 * (1 - k))
                c.fill()
            c.save()
            c.translate(x, y)
            c.scale(1 + sq, lerp(0.62, 1.0, ease(clamp(k * 3))) - sq)
            lentil.draw(c, st, 0, 0, PS, ang=(0.5, -0.35, 0.2, -0.6)[i] * (1 - ease(k)), splay=clamp(air * 1.6), wave=t * 3 + i, face=False,
                        moving=0.0 if goes and k < 1 else 0.35, dist=34 * t + 20 * i)
            c.restore()
        c.restore()
        label(c, "gaps several times their own length", CX, TOP_LABEL_Y, window(t, PULL + 0.35, W0 + 0.1, 0.3, 0.05), size=38)

    tl.add(s_pull, PULL - 0.15, W0 + 0.1, transition="cut")

    # ================================================================== F. out here
    H0 = q["reach"].start
    WT = (290, 1105)                                         # the tip of her stem
    cam_o = keyed_cam([(W0 - 0.1, 1.0, 540, 1130), (H0 + 0.1, 1.14, 480, 1150)])

    def stem(c, t, x, y0, tip):
        bend = 7 * math.sin(t * 1.4)
        for w, col in ((9, hexc("#3f6a2a")), (5.5, hexc("#7fae4c"))):
            c.move_to(x, y0)
            c.curve_to(x, y0 - 160, tip[0] - 14 + bend * 0.5, tip[1] + 150, tip[0] + bend, tip[1])
            c.set_source_rgba(*col)
            c.set_line_width(w)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke()
        return tip[0] + bend, tip[1]

    def s_wild(c, t, ctx):
        cam = cam_o(t)
        x = lerp(1230, 750, prog(t, W0 - 0.1, H0 + 0.1))
        c.save()
        cam.apply(c)
        paint(c, sc.field())
        dog(c, t, x, 1385, 0.80, left=True, dist=-x / 0.80, walking=1.0, happy=0.8)
        sc.tall(c, t, -40, 1120, 1590, (90, 190), 80, seed=2, push=(x + 30, 240, 24))
        tipx, tipy = stem(c, t, 270, 1650, WT)
        lentil.draw_far(c, tipx, tipy + 4, 4.6)
        sc.tall(c, t, -40, 420, 1660, (200, 330), 24, seed=6)
        c.restore()
        L = (330, 720, 150)

        def inner(cc):
            LX, LY, LR = L
            cc.save()
            cc.translate(0, -300)
            paint(cc, bg.bokeh())
            cc.restore()
            on_blade(cc, t, (LX, LY - 60), 0.66, lambda q_: tick(q_, t, LX, LY - 60 + 150 * 0.66, 0.66, quest=1, grip=20, look=(1, 0.2), reach=0.5), length=600)
        lens_on(c, t, L, cam.screen(tipx, tipy), inner, window(t, W0 + 0.1, H0 + 0.1, 0.4, 0.05))

    tl.add(s_wild, W0 - 0.05, H0 + 0.1, transition="cut")

    # ================================================================== K. the gap
    E0 = q["ear"].start
    CANT, SMALL, ENO = q["reach"].word("quite"), q["reach"].word("small"), q["reach"].word("enough")
    GO, LAND = ENO + 1.0, ENO + 1.45                         # the sounds are anchored to the same moments
    RT, RS = (300, 830), 0.80
    P0 = (RT[0], RT[1] + 150 * RS)
    P1 = (706, 905)
    cam_r = keyed_cam([(H0 - 0.1, 1.0, 540, 1130), (CANT + 0.2, 1.06, 500, 1090), (GO - 0.1, 1.26, 470, 990), (LAND + 0.1, 1.30, 590, 990), (E0 + 0.1, 1.42, 660, 980)])

    def s_reach(c, t, ctx):
        cam = cam_r(t)
        edge = lerp(1180, 628, ease(prog(t, H0 - 0.3, CANT - 0.1)))           # his side comes past
        want = ease(prog(t, CANT - 0.3, CANT + 0.3))
        ch = ease(prog(t, SMALL - 0.3, ENO + 0.2))
        tug = ease(prog(t, ENO, GO))
        k = prog(t, GO, LAND)
        c.save()
        cam.apply(c)
        paint(c, bg.bokeh())
        sc.coat_edge(c, t, edge, lift=0.15 + 0.85 * ch)
        off = 1 - ease(prog(t, LAND, LAND + 0.4))
        art.sparks(c, t, [(edge - 110 + 46 * (i % 3), 640 + 84 * i) for i in range(6)], ch * off, 24)
        art.pull_lines(c, t, edge + 20, 800, P0[0] + 130, P0[1] - 130, ch * (1 - ease(prog(t, GO + 0.1, LAND))), n=4, spread=60)
        strain = 0.02 * math.sin(t * 34) * tug

        def she(cc):
            px, py = P0[0], P0[1] + 120 * RS                 # she leans out from her back feet
            cc.save()
            cc.translate(px, py)
            cc.rotate(0.10 * want + 0.26 * tug + strain)
            cc.scale(1 - 0.05 * tug, 1 + 0.07 * tug)
            cc.translate(-px, -py)
            tick(cc, t, P0[0], P0[1], RS, quest=1, grip=20, reach=want * (0.75 + 0.25 * math.sin(t * 5)), happy=lerp(0.6, 0.0, want), look=(1, -0.1))
            cc.restore()
        on_blade(c, t, RT, RS, she if t < GO else (lambda cc: None), a=1.0 if t < GO else 1.0 + 2.2 * math.exp(-(t - GO) * 2.5) * math.cos((t - GO) * 11))
        if t >= GO:
            kk = k ** 1.5
            s0 = (P0[0] + 34, P0[1] - 2)
            x, y = lerp(s0[0], P1[0], kk), lerp(s0[1], P1[1], kk) - 70 * math.sin(math.pi * kk)
            sq = 0.16 * math.sin(math.pi * prog(t, LAND, LAND + 0.28))
            an = lerp(0.36, 0.62, kk) - 0.42 * ease(prog(t, LAND + 0.25, LAND + 0.7))
            c.save()
            c.translate(x, y)
            c.rotate(an)
            c.scale(1 + sq, 1 - sq)
            tick(c, t, 0, 0, RS, splay=clamp(math.sin(math.pi * clamp(k * 0.94)) * 2.2) if k < 1 else 0.0, happy=lerp(0.0, 1.0, prog(t, LAND, LAND + 0.2)), look=(0.6, 0),
                 blink=LAND - 0.02 < t < LAND + 0.16)
            c.restore()
        c.restore()
        sx, sy = cam.screen(*P1)
        sparkles(c, sx, sy, t, LAND, r=220, n=10, r0=0.5)

    tl.add(s_reach, H0 - 0.05, E0 + 0.1, transition="cut")

    # ================================================================== K. up to the ear
    D0 = q["days"].start
    EARW, AND = q["ear"].word("ear"), q["ear"].word("starts")
    CUT = AND - 0.15
    EX, ES = 330, 1.62
    EY = 1560
    cam_e = keyed_cam([(E0 - 0.1, 1.0, 540, 1130), (CUT, 1.08, 560, 1050)])
    UPW = [(150, -300), (176, -356), (206, -404), (222, -438)]         # neck, over the collar, the ear (local to the dog)

    def s_crawl(c, t, ctx):
        cam = cam_e(t)
        u = prog(t, E0 - 0.1, EARW + 0.25)
        k = u * (len(UPW) - 1)
        j = min(len(UPW) - 2, int(k))
        lx, ly = lerp(UPW[j][0], UPW[j + 1][0], k - j), lerp(UPW[j][1], UPW[j + 1][1], k - j)
        c.save()
        cam.apply(c)
        paint(c, sc.field())
        dog(c, t, EX, EY, ES, happy=0.8, ear=0.8 * math.sin(math.pi * prog(t, EARW - 0.05, EARW + 0.4)), wag=0.4)
        x, y = EX + lx * ES, EY + ly * ES
        ellipse(c, x, y, 5.5, 7)
        c.set_source_rgba(*lentil.SHIELD.line)
        c.fill()
        c.restore()
        L = (250, 790, 178)
        S = 0.80
        gone = 560 * u

        def inner(cc):
            LX, LY, LR = L
            sc.coat(cc, gone, 0, 0)
            ky = LY - 420 + gone * 0.62                      # the chocolate hair of his ear slides in from above
            if ky > LY - LR - 80:
                cc.save()
                cc.move_to(0, -50)
                for i in range(40):
                    xx = i * 28
                    cc.line_to(xx, ky + (34 if i % 2 else -26) + 14 * math.sin(i * 1.9))
                cc.line_to(1120, -50)
                cc.close_path()
                cc.clip()
                sc.coat(cc, gone, 0, 0, dark=True)
                cc.restore()
            tick(cc, t, LX, LY + 22, S, dist=gone / S, moving=1.0, happy=0.9, look=(0, -0.6))
        lens_on(c, t, L, cam.screen(x, y), inner, window(t, E0 - 0.05, CUT + 0.1, 0.3, 0.05))

    tl.add(s_crawl, E0 - 0.05, CUT + 0.05, transition="cut")

    FX, FZ = 420, 1.75

    def s_feed(c, t, ctx):
        k = ease(prog(t, CUT - 0.1, AND + 0.55))
        z = lerp(1.0, 1.10, ease(prog(t, CUT, D0 + 0.1)))
        c.save()
        c.translate(540, 1080)
        c.scale(z, z)
        c.translate(-540, -1080)
        paint(c, sc.ear_skin())
        sc.ear_hairs(c, t, (96, 236, 968, 1040), seed=5)
        up = 62 * (1 - k)                                    # she comes down on it, and the beak goes in
        lentil.draw_side(c, st, FX, sc.SKIN_Y + 4 - up, FZ, tilt=lerp(0.50, lentil.TILT, k), rise=up / FZ, kick=0.5 * (1 - k), legs=t * 9, blink=blinking(t, 0.4, 2.4) or t > AND + 0.9, happy=0.9)
        c.restore()

    tl.add(s_feed, CUT - 0.05, D0 + 0.1, transition="cut")

    # ================================================================== paper: if nobody finds her
    K0 = q["check"].start
    DRI, DAYS, DROP, ADU = q["days"].word("drink"), q["days"].word("days"), q["days"].word("drop"), q["days"].word("adult")

    def s_days(c, t, ctx):
        card(c)                                              # screen coordinates from here
        fed = prog(t, D0 + 0.5, DROP - 0.1) ** 1.6
        float_in(c, t, 540, 1080, amp=0.8, span=(D0 - 0.1, K0 + 0.1), push=(0.94, 1.14))
        skin_y, gy = 770, 1185

        def ledge(cc):                                       # his skin: a ledge she falls from
            cc.move_to(-140, skin_y)
            cc.line_to(560, skin_y)
            cc.curve_to(640, skin_y, 660, skin_y + 40, 640, skin_y + 84)
            cc.curve_to(560, skin_y + 130, 200, skin_y + 120, -140, skin_y + 120)
            cc.close_path()
        pal = Palette("#f3b9aa", "#fbd9cf", "#dd9484", "#9a5a4a")
        ledge(c)
        c.set_source_rgba(*pal.base)
        c.fill()
        st.part(c, ledge, pal, 280, skin_y + 60, 300, seed=1860)
        r = rng(4)
        for x in (40, 96, 500, 566):
            sc._hair(c, x, skin_y + 4, -math.pi / 2 + r.uniform(-0.1, 0.4), r.uniform(190, 260), 9, hexc("#c38a50"), 30, (*hexc("#8a5a30")[:3], 0.7))

        def ground(cc):
            smooth_path(cc, [(380, gy + 10), (470, gy - 8), (640, gy + 4), (800, gy - 8), (960, gy + 6), (1130, gy - 4), (1130, gy + 60), (700, gy + 66), (430, gy + 56)], closed=True)
        dirt = Palette("#b08a5c", "#d2b084", "#8a673e", "#5a4022")
        ground(c)
        c.set_source_rgba(*dirt.base)
        c.fill()
        st.part(c, ground, dirt, 760, gy + 20, 300, seed=1861)
        for x, a, col in ((520, 0.2, "#c07a3c"), (960, -0.3, "#a8823a"), (900, 0.5, "#8f9a4a"), (600, -0.2, "#b5652f")):     # fallen leaves
            c.save()
            c.translate(x, gy - 6)
            c.rotate(a)
            smooth_path(c, [(-46, 2), (-10, -17), (46, 0), (-8, 13)], closed=True)
            c.set_source_rgba(*hexc(col))
            c.fill_preserve()
            c.set_source_rgba(0.3, 0.18, 0.08, 0.7)
            c.set_line_width(2.5)
            c.stroke()
            c.move_to(-46, 2)
            c.line_to(40, 0)
            c.stroke()
            c.restore()
        S = 1.12
        TD, TE, TL_ = DROP - 0.12, DROP + 0.16, DROP + 0.62  # she pulls out and walks off the edge, falls, lands
        bx0 = lentil.side_point(190, skin_y + 4, S, (165, -10))               # the middle of the full body
        LX, LY = 610, gy - 150                               # where she lands
        swap = ADU - 0.35
        if t < TL_:                                          # one picture all the way down: the same side view, turning over
            k1, k2 = ease(prog(t, TD, TE)), prog(t, TE - 0.04, TL_)
            mx = lerp(lerp(bx0[0], 560, k1), LX, k2)
            my = lerp(bx0[1] - 46 * k1, LY, k2 * k2)
            c.save()
            c.translate(mx, my)
            c.rotate(0.25 * k1 + 1.15 * k2)
            c.translate(-bx0[0], -bx0[1])
            lentil.draw_side(c, st, 190, skin_y + 4, S * (1 - 0.14 * k2), fed=fed, blink=blinking(t, 0.3, 2.2) or k2 > 0, legs=t * (3 + 22 * k1), kick=0.2 + 0.9 * k1, out=0.5 * k1)
            c.restore()
        else:
            sq = 0.22 * math.exp(-(t - TL_) * 7) * math.cos((t - TL_) * 16)
            g = ease(prog(t, swap, swap + 0.55))             # the new tick steps out; the old skin stays behind, empty
            c.save()
            f1 = lerp(1.0, 0.15, g)
            c.translate(lerp(LX, 560, g), gy + 8)              # both stand on the ground
            c.scale((1 + sq) * lerp(1, 0.86, g), (1 - sq) * lerp(1, 0.80, g))
            c.push_group()
            lentil.draw(c, st, 0, -lerp(106, 262, ease(f1)) * S * 0.74, S * 0.74, fed=f1, blink=t < TL_ + 0.15, happy=0.8, face=g < 0.35)
            c.set_operator(cairo.OPERATOR_ATOP)
            c.set_source_rgba(*hexc("#efe0c4")[:3], 0.74 * g)
            c.paint()
            c.set_operator(cairo.OPERATOR_OVER)
            c.pop_group_to_source()
            c.paint_with_alpha(lerp(1, 0.85, g))
            c.restore()
            if g > 0.02:
                lentil.draw(c, st, lerp(580, 796, back_out(g)), gy - 118, lerp(0.70, 1.06, g), kind="adult", happy=1.0, blink=blinking(t, 0.9, 2.5), breathe=math.sin(t * 2),
                            dist=110 * g, moving=1 - ease(prog(t, swap + 0.45, swap + 0.7)), alpha=min(1, g * 4))
            sparkles(c, 780, gy - 140, t, swap + 0.2, r=230, n=12, r0=0.55)
        c.restore()
        label(c, "usually around a week", CX, 385, window(t, D0 + 0.2, DROP + 0.1, 0.3, 0.2), size=36)
        label(c, "weeks or months later, out of her old skin", CX, 385, window(t, DROP + 0.25, K0 + 0.1, 0.3, 0.05), size=36)
        c.restore()

    tl.add(s_days, D0 - 0.05, K0 + 0.1, transition="cut")

    # ================================================================== H. after the walk
    I0 = q["disease"].start
    EARS, UND, COL, TOES = (q["check"].word(w) for w in ("ears", "under", "collar", "toes"))
    AX, AS = 470, 1.16
    pe, pc = art.lie_point(AX, GY, AS, (-34, 22)), art.lie_collar(AX, GY, AS, u=0.66)
    pp = art.to_world(AX, GY, AS, (art.LIE_PAW[0] + 10, art.LIE_PAW[1] - 78))
    cam_k = keyed_cam([(K0 - 0.1, 1.0, 540, 1130), (EARS - 0.2, 1.26, 620, 1120), (COL + 0.1, 1.32, 630, 1150), (TOES - 0.1, 1.22, 580, 1190), (I0 + 0.1, 1.26, 580, 1200)])

    def s_check(c, t, ctx):
        cam = cam_k(t)
        up = ease(prog(t, TOES - 0.75, TOES - 0.25))
        c.save()
        cam.apply(c)
        paint(c, sc.home())
        br = math.sin(t * 2.0)
        lie(c, t, AX, GY, AS, paw_up=up, happy=0.9, ear=0.0, breathe=br)
        fold = ease(prog(t, EARS - 0.55, EARS - 0.05)) * (1 - ease(prog(t, UND - 0.15, UND + 0.2)))      # the ear is turned up, looked under, let go
        tip = art.lie_point(AX, GY, AS, (-30, 44))
        if fold > 0.01:
            tip = art.lift_ear(c, st, AX, GY, AS, fold, breathe=br)
        k0, k1, k2 = ease(prog(t, K0 + 0.1, EARS - 0.5)), ease(prog(t, UND - 0.1, COL - 0.1)), ease(prog(t, COL + 0.5, TOES - 0.35))
        hx = lerp(lerp(tip[0] - 120, tip[0] - 8, k0), pc[0] + 8, k1)
        hy = lerp(lerp(200, tip[1] - 4, k0), pc[1] + 4, k1)
        hx, hy = lerp(hx, hx - 260, k2), lerp(hy, 160, k2)   # up and away
        under = window(t, COL - 0.12, COL + 0.55, 0.15, 0.12)
        if k2 < 1:
            art.pet_hand(c, st, hx, hy, lerp(-1.92, -1.75, k1), 0.80, curl=lerp(0.75, 0.15, k1), arm=1300, flip=True, bend=520)
        if under > 0.3:                                      # two fingers go under the collar: the band lies over them, held a little away
            art.collar_over(c, st, AX, GY, AS, lift=13 * under + 3 * math.sin(t * 7) * under, breathe=br)
        if up > 0:                                           # the other hand holds the paw from in front
            art.pet_hand(c, st, lerp(1200, pp[0] + 66, up), pp[1] + 46, 0.30, 0.80, curl=0.35 + 0.1 * math.sin(t * 5), arm=900, flip=True, bend=-260)
        c.restore()
        L = (300, 800, 178)

        def inner(cc):
            cc.set_source_rgba(*hexc("#f3dcc4"))
            cc.paint()
            biscuit.draw_pads(cc, st, L[0], L[1] + 52, 0.92, spread=0.2 + 0.8 * ease(prog(t, TOES - 0.15, TOES + 0.45)), ang=0.05 * math.sin(t * 1.6))
        lens_on(c, t, L, cam.screen(pp[0], pp[1] - 8), inner, window(t, TOES - 0.45, I0 + 0.1, 0.35, 0.05))

    tl.add(s_check, K0 - 0.05, I0 + 0.1, transition="cut")

    # ------------------------------------------------------------------ there she is
    U0 = q["remove"].start
    DIS, REM = q["disease"].word("diseases"), q["disease"].word("remove")
    cam_i = keyed_cam([(I0 - 0.1, 1.22, 620, 1110), (REM, 1.44, 650, 1050), (U0 + 0.1, 1.62, 660, 1020)])
    lentil_at = art.lie_point(AX, GY, AS, (-22, -18))

    def s_found(c, t, ctx):
        cam = cam_i(t)
        c.save()
        cam.apply(c)
        paint(c, sc.home())
        lie(c, t, AX, GY, AS, happy=0.7, ear=0.2 + 0.5 * math.sin(t * 2.1), lean=0.05 * math.sin(t * 1.3))
        ellipse(c, *lentil_at, 4, 5)
        c.set_source_rgba(*hexc("#1f0f08"))
        c.fill()
        art.pet_hand(c, st, lentil_at[0] + 4 + 6 * math.sin(t * 2.1), lentil_at[1] - 70 + 5 * math.cos(t * 2.1), -1.95 + 0.04 * math.sin(t * 2.1), 0.84, curl=0.35 + 0.25 * math.sin(t * 2.1), arm=1300, flip=True, bend=520)
        c.restore()
        L = (270, 800, 182)

        def inner(cc):
            LX, LY, LR = L
            cc.save()
            cc.translate(LX, LY + 86)
            cc.scale(0.62, 0.62)
            cc.translate(-540, -sc.SKIN_Y)
            paint(cc, sc.ear_skin())
            sc.ear_hairs(cc, t, (330, 800), seed=5)
            lentil.draw_side(cc, st, 400, sc.SKIN_Y + 4, 1.45, blink=blinking(t, 0.3, 2.6), legs=t * 2, kick=0.25)
            cc.restore()
        lens_on(c, t, L, cam.screen(*lentil_at), inner, window(t, I0, U0 + 0.1, 0.4, 0.05))
        label(c, "Lyme disease is one of them", CX, TOP_LABEL_Y, window(t, DIS - 0.1, U0 + 0.1, 0.3, 0.05), size=42)

    tl.add(s_found, I0 - 0.05, U0 + 0.1, transition="cut")

    # ------------------------------------------------------------------ out she comes
    Z0 = q["end"].start
    TWE, TOOL, CLO, SQU = q["remove"].word("tweezers"), q["remove"].word("tool"), q["remove"].word("close"), q["remove"].word("squeeze")
    GX, GS = 470, 1.65
    OUTT = SQU + 0.25                                        # the pop is anchored here
    grab = lentil.side_point(GX, sc.SKIN_Y + 4, GS, (12, 0))

    def s_remove(c, t, ctx):
        z = lerp(1.0, 1.16, ease(prog(t, TOOL, CLO + 0.3)))
        near = ease(prog(t, U0 - 0.1, TWE + 0.1))
        grip = ease(prog(t, CLO - 0.1, CLO + 0.35))
        pull = ease(prog(t, CLO + 0.7, OUTT))
        free = ease(prog(t, OUTT, Z0 + 0.1))
        rise = -16 * pull - 300 * free
        c.save()
        c.translate(520, 1120)
        c.scale(z, z)
        c.translate(-520, -1120)
        paint(c, sc.ear_skin())
        tent = 15 * pull * (1 - ease(prog(t, OUTT, OUTT + 0.12)))             # the skin lifts a little, then lets go
        if tent > 0.3:
            c.move_to(GX - 130, sc.SKIN_Y + 3)
            c.curve_to(GX - 50, sc.SKIN_Y + 2, GX - 26, sc.SKIN_Y - tent, GX, sc.SKIN_Y - tent)
            c.curve_to(GX + 26, sc.SKIN_Y - tent, GX + 50, sc.SKIN_Y + 2, GX + 130, sc.SKIN_Y + 3)
            c.close_path()
            c.set_source_rgba(*hexc("#f8d6c8"))
            c.fill_preserve()
            g = cairo.LinearGradient(GX - 130, 0, GX + 130, 0)
            for o, al in ((0, 0), (0.28, 0.85), (0.72, 0.85), (1, 0)):
                g.add_color_stop_rgba(o, *hexc("#b8755f")[:3], al)
            c.set_source(g)
            c.set_line_width(5)
            c.stroke()
        sc.ear_hairs(c, t, (96, 220, 968, 1040), seed=5)
        lentil.draw_side(c, st, GX, sc.SKIN_Y + 4 + rise, GS, out=clamp(free * 2), rise=min(-rise / GS, 30), legs=t * 8, kick=0.25 + 0.9 * (pull > 0.1), blink=blinking(t, 0.3, 2.6), happy=0.8)
        gx, gy = grab[0], grab[1] + rise - lerp(620, 60, near) * (1 - grip)
        art.tweezers(c, gx, gy + 6, 2.4, gap=lerp(20, 5, grip), ang=0.10, length=560)
        c.restore()
        tk = back_out(prog(t, TOOL - 0.40, TOOL + 0.0)) * (1 - ease(prog(t, SQU - 0.75, SQU - 0.45)))
        if tk > 0.02:                                        # the other way, on its own card, with its own words
            c.save()
            c.translate(822, 748)
            c.scale(tk, tk)
            soft_bubble(c, -186, -146, 372, 268, 1.0, r=40)
            tx.center(c, "or a tick tool:", 0, -100, 36, INK, 1.0, bold=True)
            c.save()                                         # the V goes under her, flat on the skin
            c.translate(-44, 22)
            c.move_to(-110, 12)
            c.line_to(196, 12)
            c.set_source_rgba(*hexc("#d98c7a"))
            c.set_line_width(7)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke()
            sl = ease(prog(t, TOOL + 0.1, TOOL + 0.6))
            lentil.draw_side(c, st, 0, 10, 0.44, fed=0.0, blink=blinking(t, 0.3, 2.6))
            art.tick_tool(c, st, lerp(70, 10, sl), 2, 0.62, 0.50)
            c.restore()
            tx.center(c, "slide it under, turn", 0, 82, 34, INK, 1.0)
            c.restore()
        label(c, "tweezers: pull straight up, slowly", CX, TOP_LABEL_Y, window(t, U0 + 0.1, SQU - 0.62, 0.3, 0.12), size=40)
        label(c, "never squeeze her body", CX, TOP_LABEL_Y, window(t, SQU - 0.60, Z0 + 0.1, 0.15, 0.05), size=42)

    tl.add(s_remove, U0 - 0.05, Z0 + 0.1, transition="cut")

    # ================================================================== H. the massage
    MIN, MAS = q["end"].word("minutes"), q["end"].word("massage")
    AZ, ZS = 530, 1.08
    cam_z = keyed_cam([(Z0 - 0.1, 1.04, 540, 1130), (MIN + 0.4, 1.07, 555, 1130), (Y1 + 0.1, 1.17, 590, 1120)])

    def s_end_scene(c, t, ctx):
        cam = cam_z(t)
        k = ease(prog(t, Z0 - 0.2, MIN + 0.2))
        rub = t * 5.2
        lean = 0.75 * k + 0.22 * k * math.sin(rub)
        low = 0.62 * k + 0.05 * math.sin(rub + 1) * k
        c.save()
        cam.apply(c)
        paint(c, sc.home())
        art.jar(c, 240, 1268, 0.95)
        lentil.draw_far(c, 244, 1258, 3.8)
        lie(c, t, AZ, GY, ZS, low=low, lean=lean, eyes=1 - ease(prog(t, MIN - 0.5, MIN + 0.1)), happy=1.0, tail=t * 6, wag=0.9, ear=0.5 * math.sin(rub) * k)
        px, py = art.lie_point(AZ, GY, ZS, (-40, 4), low, lean)
        art.pet_hand(c, st, px + 12 * math.cos(rub), py - 14 + 9 * math.sin(rub), -1.9 + 0.06 * math.sin(rub), 0.90, curl=0.5 + 0.4 * math.sin(rub), arm=1300, flip=True, bend=520)
        c.restore()
        jx, jy = cam.screen(240, 1268 - 110)
        tag(c, "Lentil, in a jar", max(jx, 208), jy, window(t, Z0 - 0.05, MIN + 1.6, 0.2, 0.3), size=34)
        hx, hy = cam.screen(px + 60, py - 40)
        sparkles(c, hx, hy, t, MAS, r=260, n=10, r0=0.6)

    tl.add(s_end_scene, Z0 - 0.05, Y1 + 0.2, transition="cut")

    # ================================================================== end card
    def s_end(c, t, ctx):
        card(c)
        ta = ease(prog(t, Y1 + 0.1, Y1 + 0.5))
        lie(c, t, 400, 770, 0.85, happy=1.0, tail=t * 6, wag=0.8)

        def inner(cc):                                       # she is a speck beside him: through the glass, like everywhere else
            cc.save()
            cc.translate(0, -300)
            paint(cc, bg.bokeh())
            cc.restore()
            tick(cc, t, 884, 576, 0.50, quest=1, ang=0.05 * math.sin(t * 1.2), happy=1.0)
        lens(c, 884, 560, 122, inner, ta, t)
        sub = hexc("#8a5a3a")
        tx.center(c, "Ixodes ricinus", CX, 880, 66, INK, alpha=ta, italic=True)
        tx.center(c, "the castor bean tick", CX, 940, 38, sub, alpha=ta * 0.9, italic=True)
        tx.center(c, "found on dogs across much of Europe", CX, 1000, 34, sub, alpha=ta * 0.9, italic=True)
        brand_plate(c, CX, 1170, ease(prog(t, Y1 + 0.2, Y1 + 0.7)))
        c.restore()

    tl.add(s_end, Y1, DUR + 0.1, transition="cut")

    # ================================================================== audio
    moods = [(0.0, "playful"), (S0, "mystery"), (L0, "cozy"), (C0, "curious"), (N0, "wonder"), (B0, "playful"), (R0, "curious"), (A0, "mystery"),
             (W0, "quiet"), (H0, "curious"), (LAND, "playful"), (D0, "mystery"), (K0, "cozy"), (U0, "curious"), (Z0, "finale")]
    make_audio = episode_audio(DUR, Q, SCRIPT, SFX, track, moods)
    return tl, ctx, make_audio, Q


LOOK = ["teaser", "jump", "fly", "static", "reach_you", "lentil", "poppy", "meal", "climb", "legs", "passing", "sense", "biscuit", "grass", "static_fur", "balloon",
        "lab", "pulled", "outdoors", "cant_reach", "pull", "leap", "landed", "crawl", "feed", "days", "drop", "adult", "ears", "collar", "toes", "disease", "tool", "squeeze", "out",
        "minutes", "massage", "end"]


def look_times(Q):
    q = Q
    e = q["reach"].word("enough")
    return dict(zip(LOOK, [
        0.0, q["hook"].word("jump") + 0.1, q["hook"].word("fly") + 0.1, q["static"].word("static") + 0.5, q["static"].end, q["lentil"].word("young"), q["lentil"].end, q["meal"].end,
        q["climb"].word("climbs"), q["climb"].word("front"), q["climb"].end, q["sense"].word("warmth") + 0.3, q["biscuit"].word("Biscuit") + 0.4, q["biscuit"].end,
        q["charge"].word("static") + 0.4, q["charge"].end - 0.1, q["lab"].word("rabbit"), q["lab"].word("pulled") + 0.45, q["wild"].end, q["reach"].word("reach") + 0.3, e + 0.8,
        e + 1.25, e + 1.8, q["ear"].word("ear"), q["ear"].end, q["days"].word("days") + 0.3, q["days"].word("drop") + 0.45, q["days"].end, q["check"].word("ears") + 0.2,
        q["check"].word("collar") + 0.2, q["check"].end, q["disease"].word("diseases") + 0.3, q["remove"].word("tool") + 0.2, q["remove"].word("squeeze"), q["remove"].end + 0.3,
        q["end"].word("minutes"), q["end"].end, q["end"].end + 3.0]))


def key_times(Q):
    return list(look_times(Q).values())


def main():
    """`python -m episodes.<pkg>.episode stills|look|render|captions|check` — same as `python -m engine.ep <cmd> <ep>`."""
    from engine.ep import episode_main
    episode_main(__file__)


if __name__ == "__main__":
    main()
