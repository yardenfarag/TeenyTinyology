"""Episode 031 — Barley and Cashew: how a wolf becomes the leader of the pack.

Places (scenery.py): one Yellowstone valley at different hours (sunset, day, dawn, storm, dusk, night, summer), a cell-sized world for Cashew,
a rock ledge for the cougar, and parchment cards for the study. Everybody's feet stand near scenery.GROUND.
Scientific names are on the end card only.
Run:
    .venv/Scripts/python -m engine.ep look e031
"""
import math
import os

import cairo

from characters import barley, cashew, crumb
from characters.pancake import _glow
from engine import backgrounds as bg
from engine import style as styles
from engine import text as tx
from engine.core import Palette, back_out, clamp, ease, ease_out, ellipse, hexc, lerp, prog, rng, rounded_rect, window
from engine.kit import blinking, brand_plate, card, episode_audio, framed, lens_on, paint
from engine.scene import Timeline, label, sparkles, tag
from engine.voice import narrate
from episodes.e031_wolf_leader import cougar, scenery as Z
from episodes.e031_wolf_leader.scenery import GROUND
from episodes.e031_wolf_leader.script import SCRIPT, SFX

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = "031-how-a-wolf-becomes-the-leader"
INK = hexc("#3a2a1a")
LILAC = hexc("#8a6cb2")
PRINT = hexc("#8d6a4c")
CX = 540
TOP = 530                                         # scene y of the labels at the top (screen 360, clear of the badge)
TINT = {"dawn": ("#e6a9b8", 0.12), "dusk": ("#5a3f7c", 0.30), "sunset": ("#c9707a", 0.18), "night": ("#1c2c62", 0.50), "storm": ("#b9c8da", 0.26)}


def go(t, t0, t1, v, ramp=0.0, brake=0.6):
    """Distance covered at speed v between t0 and t1, starting softly over ramp and stopping softly over brake."""
    u = clamp(t, t0, t1)
    d = 0.0
    if ramp:
        a = min(u - t0, ramp)
        d += v * a * a / (2 * ramp)
    d += v * max(0.0, min(u, t1 - brake) - t0 - ramp)
    if brake:
        b = max(0.0, u - (t1 - brake))
        d += v * (b - b * b / (2 * brake))
    return d


def build(style_name):
    st = styles.get(style_name)
    track, Q, caps, end = narrate(SCRIPT, os.path.join(HERE, "voice_cache"), t0=1.30)
    DUR = end + 4.7
    tl = Timeline(DUR, captions=caps)
    ctx = {"style": st, "vignette": bg.vignette(), "watermark": True, "fade_in": 0.0}
    q = Q

    # ------------------------------------------------------------------ the actors
    def wolf(c, t, x, y, s, time="day", flip=False, off=0.0, **kw):
        """One wolf with its small living movements, in the light of the hour."""
        kw.setdefault("blink", blinking(t, off, 3.3 + 0.2 * (off % 2)))
        kw.setdefault("breathe", math.sin(t * 1.9 + off))
        kw.setdefault("wag", t * 2.1 + off)
        kw.setdefault("swish", 0.16)
        kw.setdefault("wind", t * 1.6 + off)
        kw.setdefault("ear", 0.25 + 0.35 * math.sin(t * 1.1 + off) * max(0.0, math.sin(t * 0.7 + 2 * off)))
        kw.setdefault("ear2", 0.2 + 0.35 * math.sin(t * 1.3 + off + 1) * max(0.0, math.sin(t * 0.6 + off)))
        kw.setdefault("look", (0.3 * math.sin(t * 0.8 + off), 0.0))
        kw.setdefault("detail", clamp(0.25 + 0.7 * s, 0.35, 1.0))
        tint = TINT.get(time)
        c.save()
        c.translate(x, y)
        if flip:
            c.scale(-1, 1)
        if tint:
            c.push_group()
        barley.draw(c, st, 0, 0, s, **kw)
        if tint:
            c.set_operator(cairo.OPERATOR_ATOP)
            c.set_source_rgba(*hexc(tint[0])[:3], tint[1])
            c.paint()
            c.set_operator(cairo.OPERATOR_OVER)
            c.pop_group_to_source()
            c.paint()
        c.restore()

    def head_at(x, y, s, p=barley.CROWN, flip=False, **kw):
        hx, hy = barley.head_world(0, 0, s, p, **kw)
        return x + (-hx if flip else hx), y + hy

    def cash(c, t, x, y, s, **kw):
        kw.setdefault("blink", blinking(t, 0.9, 2.9))
        kw.setdefault("phase", t * 2.0)
        kw.setdefault("happy", 0.4)
        cashew.draw(c, st, x, y, s, **kw)

    def oocysts(cc, t, pts, r):
        for i, (x, y, z) in enumerate(pts):
            cashew.draw_oocyst(cc, st, x + 4 * math.sin(t * 1.1 + i), y + 5 * math.sin(t * 1.4 + i * 2), r * z, t + i, ang=0.2 + 0.2 * math.sin(t * 0.6 + i))

    def brain(c, H, a=1.0):
        """A wolf's brain seen through the skull, in head space."""
        x0, y0 = H(*barley.BRAIN)
        c.save()
        c.translate(x0, y0)
        c.rotate(H.roll - 0.12)
        _glow(c, 0, 0, 62, hexc("#fff2ee"), 0.75 * a, 0.75)
        P = Palette("#efb1b0", "#fbd9d4", "#d1848c", "#8c4a56")
        st.ellipse(c, -31, 14, 14, 10, 0.3, P, seed=90)
        st.ellipse(c, 0, 0, 36, 23, 0, P, seed=91)
        c.set_source_rgba(*P.line[:3], 0.55)
        c.set_line_width(2)
        for ax, ay in ((-22, -8), (-8, -13), (7, -12), (20, -6), (-14, 7), (3, 5), (17, 8)):
            c.move_to(ax - 8, ay + 4)
            c.curve_to(ax - 5, ay - 7, ax + 3, ay + 8, ax + 8, ay - 3)
            c.stroke()
        c.restore()

    def dim(c, fn, col, a):
        """Draw fn in a coloured light (for things that are not wolves)."""
        c.push_group()
        fn()
        c.set_operator(cairo.OPERATOR_ATOP)
        c.set_source_rgba(*hexc(col)[:3], a)
        c.paint()
        c.set_operator(cairo.OPERATOR_OVER)
        c.pop_group_to_source()
        c.paint()

    # ================================================================== 1. the hook: Barley and his pack at sunset
    B0 = q["barley"].start - 0.42
    LEAD = q["hook"].word("leader")

    def s_hook(c, t, ctx):
        c.save()
        framed(1.0 + 0.07 * prog(t, 0.0, B0), CX, 1110).apply(c)
        Z.valley(c, t, "sunset", scroll=420)
        howl = window(t, 0.25, 2.1, 0.5, 0.5)
        Z.mound(c, "sunset", [(-60, 1010), (70, 958), (200, 932), (330, 938), (470, 985), (640, 1080), (820, 1190), (1000, 1260), (1140, 1290)])
        wolf(c, t, 215, 938, 0.25, "sunset", off=1.0, coat="black", neck=-howl, mouth=0.3 * howl, ear=lerp(0.3, -0.7, howl), ear2=lerp(0.3, -0.7, howl))
        wolf(c, t, 395, 958, 0.25, "sunset", off=2.1, coat="pale", turn=0.5)
        tn = lerp(0.86, 0.0, ease(prog(t, LEAD - 0.15, LEAD + 0.5)))
        x, y, s = 468, 1455, 0.92
        wolf(c, t, x, y, s, "sunset", off=0.3, turn=tn, nod=-0.10 * (1 - tn), tail=0.25 * ease(prog(t, LEAD, LEAD + 0.6)), blink=0.0 if t < 0.6 else blinking(t, 0.2, 2.7))
        hx, hy = head_at(x, y, s, (-6, -34, 0), turn=tn)
        Z.breath(c, t, *head_at(x, y, s, barley.NOSE, turn=tn), 1.0, every=2.6, off=0.6)

        def inner(cc):
            Z.inside_cell(cc, t, 4)
            cash(cc, t, 730, 690 + 6 * math.sin(t * 1.5), 1.6, ang=0.05)
        lens_on(c, t, (730, 690, 158), (hx, hy), inner, window(t, q["hook"].word("small") - 0.25, B0 + 0.3, 0.4, 0.2))
        c.restore()
        a = 1 - ease(prog(t, 1.25, 1.6))
        label(c, "How a wolf becomes", CX, TOP - 40, a, size=62)
        label(c, "the leader of the pack", CX, TOP + 66, a, size=62)

    tl.add(s_hook, 0.0, B0 + 0.05)

    # ================================================================== 2. this is Barley
    F0 = q["family"].start - 0.40
    BS, BT1, BV = 0.96, B0 + 2.0, 1500.0
    NOT = q["barley"].word("wasn't")

    def s_barley(c, t, ctx):
        D = go(t, B0 - 0.1, BT1, BV, brake=0.7)
        Z.valley(c, t, "day", scroll=3000 + D)
        x = lerp(330, 472, ease(prog(t, B0, BT1)))
        walked = (D + (x - 330)) / BS + 1000
        Z.tracks(c, x, BS, walked, "day", gait=1, y=GROUND + 10, back=3)
        low = ease(prog(t, NOT - 0.05, NOT + 0.55))
        fx = lerp(-420, 1130, prog(t, NOT - 0.35, F0 + 0.9))             # his father walks by behind him
        wolf(c, t, fx, GROUND - 78, 0.98, off=2.4, coat="grey", walk=fx / 0.98, tail=0.30)
        at_us = window(t, B0 + 1.55, NOT + 0.2, 0.45, 0.5)
        ear = lerp(0.3, -0.75, low)
        wolf(c, t, x, GROUND + 10, BS, walk=walked, gait=1, settle=prog(t, BT1 - 0.30, BT1 + 0.35), turn=0.86 * at_us, neck=0.30 * low, tail=lerp(lerp(0.35, 0.05, ease(prog(t, BT1 - 0.2, BT1 + 0.5))), -0.10, low), ear=ear, ear2=ear,
             look=(0.3 - 0.6 * low * (1 - at_us), -0.5 * low))
        Z.breath(c, t, *head_at(x, GROUND + 10, BS, barley.NOSE, turn=0.8 * at_us), 0.9, off=1.2)
        hx, hy = head_at(x, GROUND + 10, BS, (-18, -110, 0), turn=0.86 * at_us)
        tag(c, "Barley", clamp(hx, 250, 820), hy - 14, window(t, q["barley"].word("Barley") + 0.05, NOT + 0.25, 0.3, 0.3), sub="grey wolf", size=46)
        label(c, "about 50 kg", CX, TOP, window(t, q["barley"].word("grey"), F0 + 0.1, 0.3, 0.25), size=44)

    tl.add(s_barley, B0, F0 + 0.05, transition="cut")

    # ================================================================== 3. the family walks in a line, the parents in front
    L0 = q["leave"].start - 0.32
    FV = 250.0
    FILE = ((790, 1476, 0.475, "pale", 0.30, 0.0), (560, 1412, 0.465, "grey", 0.26, 0.30), (310, 1480, 0.455, "barley", 0.02, 0.62), (75, 1415, 0.445, "black", 0.05, 0.15))

    def s_family(c, t, ctx):
        D = FV * (t - F0)
        Z.valley(c, t, "dawn", scroll=900 + D)
        Z.tracks(c, 75, 0.445, D / 0.445 + 4000 + 0.15 * barley.STRIDE, "dawn", y=1418, back=3)
        for x, y, s, coat, tl_, ph in sorted(FILE, key=lambda g: g[1]):
            wolf(c, t, x, y, s, "dawn", off=ph * 9, coat=coat, walk=D / s + 4000 + ph * barley.STRIDE, tail=tl_, neck=0.12, nod=0.02)
            Z.breath(c, t, *head_at(x, y, s, barley.NOSE, neck=0.12), 0.5, off=ph * 5)
        a = window(t, q["family"].word("parents") - 1.25, L0 + 0.02, 0.3, 0.2)
        if a > 0:
            h1, h2 = (head_at(x, y, s, (-18, -112, 0), neck=0.12) for x, y, s, *_ in FILE[:2])
            mx, my = 640, 930
            c.set_source_rgba(1, 1, 1, 0.9 * a)
            c.set_line_width(5)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            for hx, hy in (h1, h2):
                c.move_to(mx + (60 if hx > mx else -40), my + 44)
                c.line_to(hx, hy - 6)
                c.stroke()
            label(c, "mother and father", mx, my, a, size=44)

    tl.add(s_family, F0, L0 + 0.05, transition="cut")

    # ================================================================== 4. a young male leaves; Barley watches
    R0 = q["risk"].start - 0.24
    PATH = [(712, 1352, 0.66), (770, 1336, 0.62), (828, 1320, 0.58), (882, 1305, 0.54)]

    def s_leave(c, t, ctx):
        c.save()
        framed(1.06 + 0.05 * prog(t, L0, R0), CX, 1130).apply(c)
        Z.valley(c, t, "dawn", scroll=2100)
        u = 3 * prog(t, L0 - 0.5, R0 + 0.3)
        i = min(2, int(u))
        px, py, z = (lerp(a, b, u - i) for a, b in zip(PATH[i], PATH[i + 1]))
        Z.trail(c, PATH[:i + 1] + [(px, py, z)], "dawn", s=0.62, gap=110)
        wolf(c, t, px, py, 0.50 * z, "dawn", off=1.7, coat="black", walk=(px - 712) / 0.305, tail=0.1, neck=0.10)
        wolf(c, t, 440, 1468, 0.72, "dawn", off=0.4, nod=-0.06 + 0.10 * window(t, q["leave"].word("usually") - 0.1, R0 + 1, 0.5, 0.2), ear=0.7, ear2=0.5)
        c.restore()
        label(c, "usually at about 2 years old", CX, TOP, window(t, q["leave"].word("young") - 0.1, R0 + 0.02, 0.3, 0.2), size=44)

    tl.add(s_leave, L0, R0 + 0.05, transition="cut")

    # ================================================================== 5. alone in a storm
    C0 = q["cashew"].start - 0.40

    def s_risk(c, t, ctx):
        cam = framed(lerp(1.35, 1.05, ease(prog(t, R0, C0))), CX, 1330)
        c.save()
        cam.apply(c)
        D = 135.0 * (t - R0)
        Z.valley(c, t, "storm", scroll=400 + D, steam_a=0.2)
        s = 0.60
        walked = D / s + 2000
        Z.tracks(c, 470, s, walked, "storm", back=4)
        wolf(c, t, 470, GROUND, s, "storm", off=1.7, coat="black", walk=walked, neck=0.22, nod=0.04, ear=-0.8, ear2=-0.8, tail=0.08, wind=t * 7, swish=0.2, blink=max(0.35, blinking(t, 0.4, 1.9)))
        c.restore()
        Z.blizzard(c, t, ease(prog(t, R0 - 0.3, R0 + 0.3)))
        hx, hy = cam.screen(*head_at(470, GROUND, s, (-18, -118, 0), neck=0.22))
        tag(c, "his brother", min(hx, 768), hy - 6, window(t, R0 + 0.25, q["risk"].word("less") + 0.1, 0.3, 0.25), size=46)

    tl.add(s_risk, R0, C0 + 0.05, transition="cut")

    # ================================================================== 6. this is Cashew
    K0 = q["cats"].start - 0.32

    def s_cashew(c, t, ctx):
        Z.inside_cell(c, t)
        x, y = lerp(-260, CX, ease_out(prog(t, C0 - 0.1, C0 + 1.0))), 1060 + 26 * math.sin(t * 1.5)
        for dx, dy, s, ph in ((-330, -360, 1.1, 1.0), (330, -440, 1.25, 2.6)):      # others like her, behind
            cashew.draw(c, st, CX + dx + 40 * math.sin(t * 0.5 + ph), 1060 + dy + 20 * math.sin(t * 0.7 + ph), s, ang=0.5 * math.sin(t * 0.4 + ph), phase=t * 1.6 + ph, face=False, alpha=0.45)
        cash(c, t, x, y, 4.3, ang=0.02 + 0.05 * math.sin(t * 0.9), happy=0.8, look=(0.3 * math.sin(t * 0.8), 0.2))
        tag(c, "Cashew", x, 866, window(t, q["cashew"].word("Cashew") + 0.05, K0 + 0.02, 0.3, 0.2), size=50, sub="one living cell")
        label(c, "about 0.006 mm long", CX, 1335, window(t, q["cashew"].word("parasite") + 0.1, K0 + 0.02, 0.3, 0.2), size=44)

    tl.add(s_cashew, C0, K0 + 0.30, transition="cut")                       # never an iris out of the brother: he does not carry her

    # ================================================================== 7. the cougar
    T0 = q["share"].start - 0.32
    YEL = q["cats"].word("Yellowstone")
    BAB = q["cats"].word("babies")

    def s_cats(c, t, ctx):
        c.save()
        framed(lerp(1.0, 1.12, ease(prog(t, YEL - 0.3, YEL + 0.8))), 620, 1080).apply(c)
        Z.valley(c, t, "day", scroll=1500)
        Z.rock(c, 900, GROUND + 120, 820, 350, "day", seed=11)
        Z.rock(c, 420, GROUND + 130, 860, 330, "day", seed=5)
        Z.rock(c, 80, GROUND + 150, 420, 190, "day", seed=8)
        ky = GROUND - 205
        cougar.draw(c, st, 580, ky, 1.00, wag=t * 2.0, breathe=math.sin(t * 1.7), blink=blinking(t, 0.6, 2.8), look=(0.4 * math.sin(t * 0.9), 0.1), nod=0.04 * math.sin(t * 0.8), turn=0.4 * math.sin(t * 0.5))

        def inner(cc):
            Z.inside_cell(cc, t, 4)
            cash(cc, t, 610, 660, 1.5, ang=0.04, happy=0.8)
            for i, (x, y) in enumerate(((775, 575), (802, 688), (722, 782), (602, 768))):
                k = back_out(prog(t, BAB - 0.1 + 0.16 * i, BAB + 0.25 + 0.16 * i))
                if k > 0.02:
                    cashew.draw_oocyst(cc, st, x, y + 4 * math.sin(t * 1.4 + i), 45 * k, t + i, sporulated=0.0, ang=0.2 + i)     # still plain inside the cat: they ripen outside
        lens_on(c, t, (690, 665, 200), (640, ky - 250), inner, window(t, K0 + 0.5, YEL + 0.25, 0.4, 0.35))
        c.restore()
        tag(c, "cougar", CX, 660, window(t, YEL + 0.38, T0 + 0.02, 0.3, 0.2), size=48, sub="the main wild cat here", pointer=False)

    tl.add(s_cats, K0, T0 + 0.05, transition="fade", trans_dur=0.30)

    # ================================================================== 8. how he probably caught her
    I0 = q["inside"].start - 0.36
    DX, DY = 745, GROUND + 22
    ARR = T0 + 1.5

    def s_share(c, t, ctx):
        c.save()
        framed(1.0 + 0.03 * ease(prog(t, T0, I0)), 600, 1230).apply(c)
        Z.valley(c, t, "dusk", scroll=700)
        Z.rock(c, 865, 1318, 230, 100, "dusk", seed=21)          # the cougar stands far away
        dim(c, lambda: cougar.draw(c, st, 860, 1226, 0.22, wag=t * 1.6, breathe=math.sin(t * 1.7), blink=blinking(t, 0.2, 2.9)), "#4a3a72", 0.38)
        Z.trail(c, [(1100, 1560, 1.15), (860, 1508, 1.0), (720, 1400, 0.72), (760, 1345, 0.5)], "dusk", s=0.80, cat=True, gap=135)
        cougar.draw_droppings(c, st, DX, DY, 0.80)
        s = 0.78
        x = 395 - go(ARR, T0 - 0.6, ARR, 250, brake=0.5) + go(t, T0 - 0.6, ARR, 250, brake=0.5)
        sn = window(t, ARR + 0.1, I0 + 1, 0.3, 0.1)
        Z.tracks(c, x, s, x / s + 2000, "dusk", back=3)
        wolf(c, t, x, GROUND, s, "dusk", off=0.3, walk=x / s + 2000, settle=prog(t, ARR - 0.25, ARR + 0.35), neck=lerp(0.55, 1.0, ease(prog(t, ARR - 0.7, ARR + 0.1))),
             nod=0.05 + 0.05 * sn * math.sin(t * 9), ear=0.6, ear2=0.5, tail=0.15, calm=0.1)

        def inner(cc):
            Z.droppings_close(cc)
            oocysts(cc, t, ((760, 825, 1.35), (662, 751, 0.8), (856, 755, 0.85), (670, 911, 0.8), (848, 907, 0.75)), 58)
        lens_on(c, t, (760, 825, 166), (DX + 14, DY - 12), inner, window(t, ARR - 0.1, I0 + 0.3, 0.4, 0.2))
        c.restore()
        label(c, "he probably caught her like this", CX, TOP - 20, window(t, ARR - 0.2, I0 + 0.02, 0.3, 0.2), size=44)

    tl.add(s_share, T0, I0 + 0.05, transition="cut")

    # ================================================================== 9. in his brain, for life
    M0 = q["mice"].start - 0.42
    LIFE = q["inside"].word("can")

    def s_inside(c, t, ctx):
        c.save()
        framed(1.0 + 0.07 * ease(prog(t, I0, M0)), CX, 1100).apply(c)
        Z.valley(c, t, "dusk", scroll=700)
        k = ease(prog(t, LIFE - 0.25, M0 - 0.15))                          # one slow change: a winter evening turns into summer
        if k > 0:
            c.push_group()
            Z.valley(c, t, "summer", scroll=700)
            c.pop_group_to_source()
            c.paint_with_alpha(k)
        bx, by, s = 440, 1130, 2.5
        barley.draw_head(c, st, bx, by, s, turn=0.10, nod=0.06 + 0.02 * math.sin(t * 1.1), blink=blinking(t, 0.4, 2.6), look=(0.2, 0), ear=0.4 + 0.2 * math.sin(t * 2.3) * max(0, math.sin(t)), wind=t * 1.5,
                         xray=brain, xa=ease(prog(t, I0 + 0.1, I0 + 0.7)))

        def inner(cc):
            cc.save()
            cc.translate(314, 395)
            cc.scale(0.7, 0.7)
            paint(cc, bg.brain_tissue())
            cc.restore()
            cashew.draw_cyst(cc, st, 704, 775, 135 + 3 * math.sin(t * 1.6), t, n=26, blink=blinking(t, 0.9, 2.7))
        lens_on(c, t, (704, 775, 186), (bx + (barley.BRAIN[0] + 6) * s, by + (barley.BRAIN[1] - 2) * s), inner, window(t, q["inside"].word("brain") - 0.45, M0 + 0.3, 0.4, 0.2))
        c.restore()
        label(c, "a tiny sac in his brain", CX, TOP - 30, window(t, q["inside"].word("brain") + 0.1, M0 + 0.02, 0.3, 0.2), size=44)

    tl.add(s_inside, I0, M0 + 0.05, transition="cut")

    # ================================================================== 10. mice
    G0 = q["gone"].start - 0.42

    def s_mice(c, t, ctx):
        Z.valley(c, t, "summer", scroll=300)
        # a cougar lies behind the rock and watches; the mouse, near the camera, strolls on
        c.save()
        c.rectangle(0, 0, 1080, GROUND - 40)                # the rock hides its lower half
        c.clip()
        cougar.draw(c, st, 1010, 1640 - 16 * ease(prog(t, M0, M0 + 2.2)), 1.45, wag=t * 1.6, breathe=math.sin(t * 1.7), blink=blinking(t, 0.3, 2.3), look=(-0.9, 0.75), turn=-0.5, nod=0.03 * math.sin(t * 1.1))
        c.restore()
        Z.rock(c, 880, GROUND + 38, 760, 190, "summer", seed=17)
        x, y, s = 250 + 55 * (t - M0), GROUND + 56, 0.95

        def cysts(cc):
            bx, by = crumb.BRAIN
            for dx, dy, r in ((-9, -3, 5.5), (8, 4, 6.5)):
                cashew.draw_cyst(cc, st, bx + dx, by + dy, r, t, n=8, face=False)
        crumb.draw(c, st, x, y, s, phase=(t - M0) * 8.0, walking=True, sniff=0.7, lift=0.06, tail=t * 2, happy=0.8, look=(0.6, -0.1), blink=blinking(t, 1.6, 2.4), brain=cysts,
                   xray=ease(prog(t, M0 + 0.1, M0 + 0.5)))

        def inner(cc):
            Z.inside_cell(cc, t, 4)
            cash(cc, t, 290, 885, 1.55, ang=0.04, happy=1.0)
        lens_on(c, t, (290, 885, 160), crumb.to_world(x, y, s, *crumb.BRAIN, 0.06), inner, window(t, M0 + 0.45, G0 + 0.3, 0.4, 0.2))
        label(c, "a mouse with Cashew", CX, TOP + 30, window(t, M0 + 0.3, G0 + 0.02, 0.3, 0.2), size=44)

    tl.add(s_mice, M0, G0 + 0.05, transition="cut")

    # ================================================================== 11. one evening he walked away
    S0 = q["study"].start - 0.42

    def s_gone(c, t, ctx):
        c.save()
        framed(1.08, CX, 1180).apply(c)
        D = 230.0 * (t - G0)
        Z.valley(c, t, "dusk", scroll=1300 + D)
        for dx, y, s, coat, flip, o in ((300, 1318, 0.25, "pale", False, 1.2), (130, 1326, 0.26, "grey", False, 2.0), (425, 1306, 0.24, "black", False, 0.5)):
            if dx - 0.42 * D > -260:
                wolf(c, t, dx - 0.42 * D, y, s, "dusk", flip=flip, off=o, coat=coat, tail=0.05)
        x, y, s = 520, GROUND + 8, 0.74
        walked = D / s + 790
        Z.tracks(c, x, s, walked, "dusk", back=5, y=y, lo=-(D + 260) / s)
        back = window(t, q["gone"].word("family") - 0.35, S0 + 1, 0.6, 0.2)
        ear = lerp(0.4, -0.35, back)
        wolf(c, t, x, y, s, "dusk", off=0.3, walk=walked, neck=0.10, tail=0.12, ear=ear, ear2=ear, look=(-0.6 * back, 0.1))
        Z.breath(c, t, *head_at(x, y, s, barley.NOSE, neck=0.1), 0.8, off=0.3)
        c.restore()

    tl.add(s_gone, G0, S0 + 0.05, transition="cut")

    # ================================================================== 12. the study (a parchment card, in screen coordinates)
    W0 = q["bolder"].start - 0.40
    RES0 = q["result"].start - 0.30
    BEC = q["result"].word("become") - 0.5
    COLS = ["barley", "grey", "black", "pale", "grey", "black", "barley", "black", "silver", "barley"]
    sprites = {}

    def mini(c, x, y, s, coat, walk=None, a=1.0):
        """A small wolf for the cards; each step is drawn once and reused."""
        step = None if walk is None else int(walk * 24) % 24
        key = (coat, step)
        if key not in sprites:
            sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 640, 420)
            barley.draw(cairo.Context(sf), st, 250, 400, 0.62, coat=coat, walk=None if step is None else step / 24 * barley.STRIDE, tail=0.1, detail=0.5, shadow=False)
            sprites[key] = sf
        c.save()
        c.translate(x, y)
        c.scale(s, s)
        c.set_source_surface(sprites[key], -250, -400)
        c.get_source().set_filter(cairo.FILTER_GOOD)
        c.paint_with_alpha(a)
        c.restore()

    def mark(c, t, x, y, s, a):
        """Cashew beside the head of a wolf who carries her."""
        if a <= 0:
            return
        big = s > 0.6                                        # small wolves get a mark that is still clear on a phone
        mx, my = x + (190 if big else 120) * s, y - (432 if big else 455) * s
        _glow(c, mx, my, 92 * s if big else 62, (1, 1, 1), 0.9 * a)
        cashew.draw(c, st, mx, my, 1.15 * s if big else 0.86, ang=0.05 + 0.08 * math.sin(t * 2 + x), face=True, blink=blinking(t, 0.5, 2.9), alpha=a)

    def push(c, t, t0, t1, z0, z1, cy=700):
        """A slow push-in on one card picture (the parchment stays)."""
        z = lerp(z0, z1, prog(t, t0, t1))
        c.translate(CX, cy)
        c.scale(z, z)
        c.translate(-CX, -cy)

    def blood_tube(c, x, y, s, k):
        c.save()
        c.translate(x, y)
        c.rotate(0.22)
        c.scale(s, s)
        rounded_rect(c, -26, -120, 52, 210, 26)
        c.set_source_rgba(1, 1, 1, 0.85)
        c.fill_preserve()
        c.save()
        c.clip()
        c.rectangle(-30, lerp(90, -62, k), 60, 220)
        c.set_source_rgba(*hexc("#b8343c")[:3], 1)
        c.fill()
        c.rectangle(-16, -110, 9, 180)
        c.set_source_rgba(1, 1, 1, 0.35)
        c.fill()
        c.restore()
        rounded_rect(c, -26, -120, 52, 210, 26)
        c.set_source_rgba(*INK[:3], 0.85)
        c.set_line_width(4)
        c.stroke()
        rounded_rect(c, -32, -146, 64, 42, 10)
        c.set_source_rgba(*hexc("#7d6bb0")[:3], 1)
        c.fill_preserve()
        c.set_source_rgba(*INK[:3], 0.85)
        c.stroke()
        c.restore()

    def paws(c, x, y, n, per, gap, k, size):
        """One paw print = one wolf."""
        for i in range(n):
            u = back_out(prog(k, 0.8 * i / n, 0.8 * i / n + 0.2))
            if u > 0.02:
                cougar.draw_track(c, x + (i % per - (per - 1) / 2) * gap, y + (i // per) * gap * 0.98, size * u, 0.0, 1.0, cat=False, alpha=0.95, shade=PRINT)

    def s_study(c, t, ctx):
        card(c)
        a1 = 1 - ease(prog(t, RES0 - 0.05, RES0 + 0.3))
        if a1 > 0:
            c.push_group()
            push(c, t, S0, RES0, 0.90, 1.03, 900)
            paws(c, CX, 640, 229, 16, 47, prog(t, q["study"].word("tested"), q["study"].word("wolves") + 0.5), 0.40)
            blood_tube(c, CX, 482 + 6 * math.sin(t * 1.6), 1.05, ease(prog(t, q["study"].word("blood") - 0.5, q["study"].word("blood") + 0.5)))
            c.pop_group_to_source()
            c.paint_with_alpha(a1)
            label(c, "229 wolves, 2000 to 2020", CX, 240, window(t, q["study"].word("tested") - 0.1, RES0 + 0.15, 0.3, 0.2), size=46)
        a2 = ease(prog(t, RES0 - 0.08, RES0 + 0.2)) * (1 - ease(prog(t, BEC - 0.45, BEC - 0.1)))
        if a2 > 0:                                          # 36% against 18%: about 4 and 2 in 10
            for row, (y, txt, who, at) in enumerate(((355, "left home: about 4 in 10 carried her", (1, 3, 5, 9), RES0 - 0.05), (838, "stayed home: about 2 in 10", (2, 6), RES0 + 1.0))):
                al = a2 * ease(prog(t, at, at + 0.35))
                label(c, txt, CX, y, al * ease(prog(t, at + 0.15, at + 0.45)), size=47)
                c.save()
                push(c, t, RES0, BEC, 0.95, 1.02, y + 200)
                for i in range(10):
                    x, yy = 138 + (i % 5) * 186, y + 236 + (i // 5) * 176
                    k = back_out(prog(t, at + 0.04 * i, at + 0.3 + 0.04 * i))
                    if k > 0.02:
                        mini(c, x, yy, 0.345 * k, COLS[(i + 3 * row) % 10], walk=(t * 0.9 + i * 0.13) if row == 0 else None, a=al * (1 if i in who else lerp(1, 0.62, prog(t, at + 0.5, at + 0.8))))
                        if i in who:
                            mark(c, t, x, yy, 0.345, al * ease(prog(t, at + 0.5, at + 0.8)))
                c.restore()
        a3 = ease(prog(t, BEC - 0.42, BEC - 0.08))
        if a3 > 0:                                          # the one in front
            D = (t - RES0) * 0.75
            c.push_group()
            push(c, t, BEC - 0.3, W0, 0.92, 1.04, 900)
            c.move_to(40, 1010)
            c.curve_to(330, 990, 700, 1030, 1040, 1005)
            c.set_source_rgba(*INK[:3], 0.35)
            c.set_line_width(4)
            c.stroke()
            mini(c, 175, 1006, 0.47, "black", walk=D + 0.2)
            mini(c, 425, 1006, 0.51, "grey", walk=D + 0.55)
            mini(c, 720, 1010, 0.68, "barley", walk=D)
            mark(c, t, 720, 1010, 0.68, 1.0)
            c.pop_group_to_source()
            c.paint_with_alpha(a3)
            sparkles(c, 842, 700, t, q["result"].word("leaders"), r=150, n=9)
            label(c, "this part is less certain", CX, 330, a3 * ease(prog(t, BEC - 0.18, BEC + 0.08)) * (1 - ease(prog(t, W0 - 0.1, W0 + 0.05))), size=46)
        c.restore()

    tl.add(s_study, S0, W0 + 0.05, transition="cut")

    # ================================================================== 13. bolder: a geyser goes off and he trots on
    O0 = q["honest"].start - 0.34
    ER = q["bolder"].start + 0.25

    def s_bolder(c, t, ctx):
        D = 560.0 * (t - W0)
        Z.valley(c, t, "day", scroll=200 + D)
        gx, gy = 1150 - 0.55 * D, 1352
        k = ease(prog(t, ER, ER + 0.45))
        _glow(c, gx, gy, 120, hexc("#d9b98a"), 0.8, 0.25)
        ellipse(c, gx, gy, 46, 11)
        c.set_source_rgba(*hexc("#7a6a5c")[:3], 1)
        c.fill()
        if k > 0:
            Z.steam(c, t * 2.6, gx + 34, gy - 230 * k, 2.2 * k, 1.1, n=34, seed=3, col=hexc("#8fa9c8"))
            Z.steam(c, t * 2.6, gx + 10, gy - 260 * k, 2.1 * k, 2.2, n=34, seed=3)
            r = rng(44)
            for _ in range(150):                            # the column of hot water
                u = (r.random() + t * r.uniform(1.0, 1.6)) % 1.0
                h, w = k * r.uniform(330, 560), r.uniform(-1, 1)
                _glow(c, gx + w * (12 + 66 * u * u) + 22 * u, gy - h * (1 - (1 - u) ** 2), 12 + 26 * u, (1, 1, 1) if w < 0.35 else hexc("#a9c3dc"), 0.62 * k * (1 - 0.7 * u))
        s = 0.90
        walked = (D + 400) / s
        x = 430
        Z.tracks(c, x, s, walked, "day", gait=1, back=3)
        wolf(c, t, x, GROUND, s, "day", off=0.3, walk=walked, gait=1, tail=0.45, ear=0.8, ear2=0.8, neck=-0.06, calm=0.5, look=(0.4, 0))
        label(c, "maybe braver", CX, TOP - 20, window(t, W0 + 0.35, O0 + 0.02, 0.3, 0.2), size=46)

    tl.add(s_bolder, W0, O0 + 0.05, transition="cut")

    # ================================================================== 14. one study; a link, not proof
    H0 = q["howl"].start - 0.12
    LN = q["link"].start - 0.22
    MOST = q["honest"].word("most") - 0.25
    ONE = q["honest"].word("one")
    DIDNT = q["honest"].word("didn't")

    def sheet(c, x, y, k, t, stamp=1.0):
        """One single paper; the paw print is stamped on it."""
        c.save()
        c.translate(x, y)
        c.rotate(-0.05 + 0.015 * math.sin(t * 1.3))
        c.scale(k, k)
        for d, col, al in ((14, (0.2, 0.1, 0.05), 0.14), (0, (1, 0.995, 0.97), 1)):
            rounded_rect(c, -120, -155 + d, 240, 310, 12)
            c.set_source_rgba(*col, al)
            c.fill()
        rounded_rect(c, -120, -155, 240, 310, 12)
        c.set_source_rgba(*INK[:3], 0.6)
        c.set_line_width(4)
        c.stroke()
        for i, w in enumerate((150, 176, 176, 120)):
            rounded_rect(c, -90, 42 + i * 25, w, 8, 4)
            c.set_source_rgba(*INK[:3], 0.30)
            c.fill()
        cougar.draw_track(c, 0, -36, lerp(2.5, 1.4, stamp), 0.0, 1.0, cat=False, alpha=clamp(stamp * 1.6), shade=PRINT)
        c.restore()

    def s_honest(c, t, ctx):
        card(c)
        out = 1 - ease(prog(t, H0 - 0.05, H0 + 0.1))
        a0 = 1 - ease(prog(t, LN - 0.1, LN + 0.25))
        if a0 > 0:
            m = ease(prog(t, MOST - 0.1, MOST + 0.5))
            c.save()
            push(c, t, O0, LN, 0.90, 1.04, 660)
            c.push_group()
            sheet(c, CX, lerp(700, 400, m), lerp(1.5, 0.72, m) * max(0.01, back_out(prog(t, O0 - 0.1, O0 + 0.3))), t, prog(t, ONE - 0.12, ONE + 0.10) ** 2)
            c.pop_group_to_source()
            c.paint_with_alpha(a0)
            for i in range(10):
                x, yy = 138 + (i % 5) * 186, 915 + (i // 5) * 190
                k = back_out(prog(t, MOST + 0.2 + 0.05 * i, MOST + 0.5 + 0.05 * i))
                if k > 0.02:
                    mini(c, x, yy, 0.345 * k, COLS[(i + 5) % 10], a=a0 * (1 if i in (1, 8) else lerp(1, 0.62, prog(t, DIDNT - 0.3, DIDNT + 0.1))))
                    if i in (1, 8):
                        mark(c, t, x, yy, 0.345, a0 * ease(prog(t, DIDNT - 0.3, DIDNT + 0.1)))
            c.restore()
            label(c, "leaders: about 2 in 10 carried her", CX, 640, a0 * ease(prog(t, MOST + 0.2, MOST + 0.6)), size=47)
        a1 = ease(prog(t, LN + 0.1, LN + 0.5))
        if a1 > 0:
            c.push_group()
            push(c, t, LN, H0, 0.92, 1.05, 760)
            barley.draw_head(c, st, 730, 720, 1.45, nod=0.05, turn=0.25, blink=blinking(t, 0.2, 2.2), wind=t)
            cash(c, t, 250, 690, 2.0, ang=0.06)
            k = ease(prog(t, LN + 0.35, q["link"].word("link") + 0.2))
            c.set_source_rgba(*LILAC[:3], 0.95)
            c.set_line_width(9)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.set_dash([4, 24])
            c.move_to(390, 690)
            c.line_to(lerp(390, 568, k), 690)
            c.stroke()
            c.set_dash([])
            c.pop_group_to_source()
            c.paint_with_alpha(a1)
            label(c, "seen together", CX, 400, a1 * out, size=46)
            label(c, "cause not shown yet", CX, 1185, ease(prog(t, LN + 0.45, LN + 0.75)) * out, size=46)
        c.restore()

    tl.add(s_honest, O0, H0 + 0.05, transition="cut")

    # ================================================================== 15. the howl
    N0 = q["mate"].start - 0.10
    HS = q["howl"].start

    def s_howl(c, t, ctx):
        c.save()
        framed(1.0 + 0.05 * prog(t, H0, N0), CX, 1000).apply(c)
        Z.valley(c, t, "night", scroll=900, steam_a=0.8)
        a2 = window(t, HS + 1.45, HS + 3.12, 0.45, 0.40)
        wolf(c, t, 842, 1312, 0.26, "night", flip=True, off=1.4, coat="silver", neck=-a2, mouth=0.3 * a2, ear=-0.6 * a2, ear2=-0.6 * a2)
        Z.rock(c, 415, GROUND + 130, 820, 200, "night", seed=31)
        dip = window(t, HS - 0.12, HS + 0.42, 0.28, 0.26)         # a small dip first, then up, a long call, and down again
        k = window(t, HS + 0.12, HS + 2.85, 0.68, 0.60) - 0.10 * dip
        x, y, s = 407, GROUND - 60, 0.90
        ear = lerp(0.4, -0.8, k)
        wolf(c, t, x, y, s, "night", off=0.6, neck=-k, nod=-0.04 * k + 0.08 * dip, mouth=0.34 * clamp(k * 1.6 - 0.6), ear=ear, ear2=ear, blink=ease(clamp(k * 1.25)), tail=0.1, breathe=1.0 - 2 * prog(t, HS + 0.3, HS + 2.4))
        for i in range(4):                                  # his breath in the moonlight
            u = prog(t, HS + 0.65 + 0.30 * i, HS + 2.0 + 0.30 * i)
            if 0 < u < 1:
                hx, hy = head_at(x, y, s, (150, 10, 0), neck=-k)
                _glow(c, hx + 30 + 110 * u, hy - 40 - 130 * u, 24 + 60 * u, hexc("#dfe8ff"), 0.45 * math.sin(math.pi * u))
        c.restore()

    tl.add(s_howl, H0, N0 + 0.05, transition="cut")

    # ================================================================== 16. he meets a female
    U0 = q["mate"].word("Now") - 0.22
    MEET = q["mate"].word("met") + 0.15

    def s_meet(c, t, ctx):
        c.save()
        framed(1.0 + 0.14 * ease(prog(t, N0, U0)), CX, 1190).apply(c)
        Z.valley(c, t, "dawn", scroll=3300)
        s = 0.64
        dn = go(t, N0 - 0.5, MEET, 235, brake=0.6)
        left = go(MEET, N0 - 0.5, MEET, 235, brake=0.6) - dn
        xb, xf = 196 - left, 866 + left
        se = prog(t, MEET - 0.25, MEET + 0.35)
        k = ease(prog(t, MEET, MEET + 0.5))
        Z.tracks(c, xb, s, dn / s + 900, "dawn", back=3)
        Z.tracks(c, xf, s * 0.95, dn / s + 900, "dawn", flip=True, back=3)
        wolf(c, t, xf, GROUND - 4, s * 0.95, "dawn", flip=True, off=1.6, coat="silver", walk=dn / (s * 0.95) + 900, settle=se, tail=0.25 + 0.15 * k, swish=0.9 * k, wag=t * 8, nod=0.06 * math.sin(t * 2.2) * k,
             ear=0.1 - 0.4 * k)
        wolf(c, t, xb, GROUND, s, "dawn", off=0.3, walk=dn / s + 900, settle=se, tail=0.25 + 0.15 * k, swish=0.9 * k, wag=t * 9, nod=0.06 * math.sin(t * 2.0 + 1) * k, ear=0.1 - 0.3 * k)
        c.restore()

    tl.add(s_meet, N0, U0 + 0.05, transition="cut")

    # ================================================================== 17. a family of his own, in summer; a cougar lives here too
    P0 = q["loop"].start - 0.36
    E0 = q["end"].start - 0.42
    STOP = P0 + 1.5

    def s_family2(c, t, ctx):
        D = go(t, U0 - 0.2, STOP, 300, brake=0.7)
        left = go(STOP, U0 - 0.2, STOP, 300, brake=0.7) - D
        se = prog(t, STOP - 0.3, STOP + 0.35)
        c.save()
        framed(1.0 + 0.06 * ease(prog(t, STOP, E0)), 560, 1150).apply(c)
        Z.valley(c, t, "summer", scroll=5200 + D)
        kx = 690 + left * 0.55
        if kx < 1500:
            Z.rock(c, kx, 1345, 400, 250, "summer", seed=23)
            cougar.draw(c, st, kx - 4, 1097, 0.34, wag=t * 1.8, breathe=math.sin(t * 1.7), blink=blinking(t, 0.2, 2.6))
        ps = 0.56
        dx = head_at(345, 1488, ps, barley.NOSE, neck=0.95, pup=True)[0] + 34 + left

        def inner(cc):
            Z.droppings_close(cc)
            oocysts(cc, t, ((350, 800, 1.2), (265, 730, 0.75), (440, 748, 0.8), (285, 878, 0.7), (425, 884, 0.8)), 62)
        lens_on(c, t, (350, 800, 166), (dx, 1480), inner, window(t, q["loop"].word("they") - 0.3, E0 + 0.3, 0.4, 0.2))          # behind the wolves, so the thread never crosses Barley
        wolf(c, t, 235, 1408, 0.47, "summer", off=1.6, coat="silver", walk=(D + 300) / 0.47, settle=se, tail=0.2, ear=lerp(0.2, 0.7, se))
        wolf(c, t, 650, 1425, 0.50, "summer", off=0.3, walk=D / 0.50, settle=se, tail=0.35, ear=lerp(0.2, 0.8, se))
        if dx < 1300:
            cougar.draw_droppings(c, st, dx, 1490, 0.55)
        for i, (x, coat) in enumerate(((345, "barley"), (80, "black"))):
            sniff = ease(prog(t, STOP - 0.1, STOP + 0.5)) if i == 0 else 0.0
            wolf(c, t, x, 1488 + 10 * i, ps, "summer", off=2.2 + i, coat=coat, pup=True, walk=(D + 300 + 130 * i) / ps, gait=1, settle=se, tail=0.35, swish=0.8, wag=t * 9, neck=0.95 * sniff,
                 nod=0.04 * sniff * math.sin(t * 9), calm=0.7)
        c.restore()
        label(c, "not certain, only possible", CX, TOP - 30, window(t, q["loop"].word("cougars") - 0.1, E0 + 0.02, 0.3, 0.2), size=44)

    tl.add(s_family2, U0, E0 + 0.05, transition="cut")

    # ================================================================== 18. one cell, a whole pack
    Y1 = q["end"].end + 0.95
    W1 = 660 + 190.0 * (q["end"].word("may") - 0.1 - E0)    # where (along the ground) the path starts to bend

    def s_path(c, t, ctx):
        c.save()
        framed(1.0 + 0.05 * prog(t, E0, Y1), 600, 1150).apply(c)
        D = 190.0 * (t - E0)
        Z.valley(c, t, "sunset", scroll=1800 + D)
        bend = lambda X: -105 * ease(prog(X, W1, W1 + 380))        # the pack leaves the old straight line of prints
        Z.old_line(c, D, 1462, "sunset")
        for x, y, s, coat, pup, ph in ((190, 1366, 0.46, "silver", False, 0.2), (90, 1478, 0.46, "barley", True, 0.35), (640, 1440, 0.60, "barley", False, 0.0), (375, 1490, 0.48, "black", True, 0.7)):
            walked = D / s + 4000 + ph * 600
            if not pup:
                Z.path_tracks(c, x, s, walked, D, bend, "sunset", y=y, back=5)
            wolf(c, t, x, y + bend(x + D), s, "sunset", off=ph * 8, coat=coat, pup=pup, walk=walked, tail=0.35 if x == 640 else 0.15, neck=0.0 if x == 640 else 0.08)

        def inner(cc):
            Z.inside_cell(cc, t, 4)
            cash(cc, t, 500, 730 + 5 * math.sin(t * 1.5), 2.1, ang=0.05, happy=0.9)
        lens_on(c, t, (500, 730, 200), head_at(640, 1440 + bend(640 + D), 0.60, (-6, -30, 0)), inner, window(t, E0 + 0.5, Y1 + 0.5, 0.4, 0.2))
        c.restore()

    tl.add(s_path, E0, Y1 + 0.05, transition="cut")

    # ================================================================== end card
    def s_end(c, t, ctx):
        card(c)
        c.translate(0, -170)
        ta = ease(prog(t, Y1 + 0.1, Y1 + 0.5))
        wolf(c, t, 452, 972, 0.755, "day", off=0.3, turn=0.55, tail=0.25, swish=0.6, wag=t * 4)
        cash(c, t, 880, 905 + 8 * math.sin(t * 1.4), 1.25, ang=0.05, happy=1.0, look=(-0.5, 0))
        sub = hexc("#6e4226")
        for i, (a, b) in enumerate((("Canis lupus", "grey wolf"), ("Toxoplasma gondii", "single-celled parasite"), ("Puma concolor", "cougar"))):
            tx.center(c, a, CX, 1062 + 100 * i, 50, INK, alpha=ta, italic=True)
            tx.center(c, b, CX, 1101 + 100 * i, 36, sub, alpha=ta, italic=True)
        brand_plate(c, CX, 1400, ease(prog(t, Y1 + 0.2, Y1 + 0.7)))
        c.restore()

    tl.add(s_end, Y1, DUR + 0.1, transition="cut")

    # ================================================================== audio
    moods = [(0.0, "wonder"), (B0, "playful"), (F0, "cozy"), (L0, "quiet"), (C0, "curious"), (K0, "mystery"), (T0, "curious"), (I0, "mystery"), (M0, "playful"), (G0, "quiet"), (S0, "curious"),
             (W0, "playful"), (O0, "curious"), (H0, "quiet"), (N0, "cozy"), (P0, "curious"), (E0, "finale")]
    make_audio = episode_audio(DUR, Q, SCRIPT, SFX, track, moods)
    return tl, ctx, make_audio, Q


def look_times(Q):
    q = Q
    return {
        "teaser": 0.0, "howl_far": 1.1, "cell": q["hook"].word("may"), "leader": q["hook"].end + 0.3, "barley": q["barley"].word("grey"), "father": q["barley"].end + 0.1,
        "family": q["family"].word("parents") + 0.5, "leaves": q["leave"].end, "storm": q["risk"].word("less"), "cashew": q["cashew"].end, "babies": q["cats"].word("cat") + 0.4,
        "cougar": q["cats"].end + 0.1, "sniff": q["share"].word("twice") + 0.5, "brain": q["inside"].word("brain") + 0.5, "life": q["inside"].end + 0.3, "mouse": q["mice"].end,
        "gone": q["gone"].word("walked") + 0.3, "gone2": q["gone"].end + 0.3, "study": q["study"].end, "left_home": q["result"].word("leave") + 0.2, "in_front": q["result"].end + 0.2,
        "bolder": q["bolder"].end, "one_study": q["honest"].word("study") + 0.2, "leaders": q["honest"].end, "link": q["link"].end + 0.2, "howl": q["howl"].start + 0.9, "answer": q["howl"].start + 2.0,
        "meet": q["mate"].word("female") + 0.5, "own": q["mate"].end, "near": q["loop"].word("near") + 0.4, "catch": q["loop"].end + 0.1, "path": q["end"].word("change") + 0.2, "end": q["end"].end + 3.6}


LOOK = ["teaser", "howl_far", "cell", "leader", "barley", "father", "family", "leaves", "storm", "cashew", "babies", "cougar", "sniff", "brain", "life", "mouse", "gone", "gone2", "study", "left_home", "in_front",
        "bolder", "one_study", "leaders", "link", "howl", "answer", "meet", "own", "near", "catch", "path", "end"]


def key_times(Q):
    return list(look_times(Q).values())


def main():
    """`python -m episodes.<pkg>.episode stills|look|render|captions|check`, the same as `python -m engine.ep <cmd> <ep>`."""
    from engine.ep import episode_main
    episode_main(__file__)


if __name__ == "__main__":
    main()
