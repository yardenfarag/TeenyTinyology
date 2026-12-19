"""Episode 032 — Pretzel and Matcha: the salamander whose eggs turn green.

Settings (scenery.py): the pond from the side · thick jelly round one big egg · a drop of pond water at the scale of one alga · an old notebook ·
the baby's own body cells · the pond's edge in autumn · the forest floor from above on a rainy night.
Eggs, baby, algae and oxygen are never at one scale: the algae are drawn far too big so they can be seen.
The scientific names are on the end card only.
Run:
    .venv/Scripts/python -m engine.ep look e032
"""
import math
import os

import cairo

from characters import mango, matcha, mochi, plum, pretzel
from engine import backgrounds as bg
from engine import style as styles
from engine import text as tx
from engine.core import TAU, back_out, clamp, ease, hexc, lerp, mix, prog, rng, smooth_path, window
from engine.kit import Cam, brand_plate, card, episode_audio, framed
from engine.scene import Timeline, label, tag
from engine.voice import narrate
from episodes.e032_salamander_algae import art, scenery
from episodes.e032_salamander_algae.script import SCRIPT, SFX

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = "032-green-salamander-eggs"
INK = hexc("#3a2a1a")
CX = 540
TITLE_Y = 528                                # the title on the first picture, clear of the badge
TOP_Y = 452                                  # labels at the top (scene units)
EX, EY, ER = 540, 900, 392                   # the one big egg


def eyelid(t, off=0.0, every=3.3):
    """0 open .. 1 shut."""
    k = (t + off) % every
    return math.sin(math.pi * clamp(k / 0.22)) if k < 0.22 else 0.0


def curl_at(age):
    """How far she is curled up inside the egg at each age."""
    keys = [(0, 0.0), (0.30, 0.9), (0.65, 2.9), (1.0, 4.3)]
    for (a, u), (b, v) in zip(keys, keys[1:]):
        if age <= b:
            return lerp(u, v, (age - a) / (b - a))
    return keys[-1][1]


def path(keys):
    """Smooth way through keys (t, x, y)."""
    def at(t):
        if t <= keys[0][0]:
            return keys[0][1:]
        for i, ((t0, *a), (t1, *b)) in enumerate(zip(keys, keys[1:])):
            if t < t1:
                p, n = keys[max(i - 1, 0)][1:], keys[min(i + 2, len(keys) - 1)][1:]
                e = prog(t, t0, t1)
                return tuple(0.5 * (2 * a[q] + (b[q] - p[q]) * e + (2 * p[q] - 5 * a[q] + 4 * b[q] - n[q]) * e * e + (3 * a[q] - p[q] - 3 * b[q] + n[q]) * e ** 3) for q in (0, 1))
        return keys[-1][1:]
    return at


def build(style_name):
    st = styles.get(style_name)
    TEASER = 0.9
    track, Q, caps, end = narrate(SCRIPT, os.path.join(HERE, "voice_cache"), t0=TEASER + 0.15)
    q = Q
    Y1 = q["loop"].end + 1.0
    DUR = Y1 + 4.9
    tl = Timeline(DUR, captions=caps)
    ctx = {"style": st, "vignette": bg.vignette(), "watermark": True, "fade_in": 0.0}

    P0, J0, O0 = q["pretzel"].start - 0.30, q["jelly"].start - 0.25, q["problem"].start - 0.30
    M0, S0, W0 = q["matcha"].start - 0.35, q["swim"].start - 0.20, q["without"].start - 0.30
    N0, I0, R0 = q["outside"].start - 0.30, q["inside"].start - 0.30, q["rare"].start - 0.30
    Z0, T0, A0 = q["mystery"].start - 0.30, q["hatch"].start - 0.30, q["adult"].start - 0.30
    E0, L0 = q["end"].start - 0.30, q["end"].word("lay") - 0.18

    def pond_shot(c, t, mood="day"):
        scenery.pond(c, t, mood)
        scenery.specks(c, t, a=0.40)

    def baby(c, t, x, y, s, ang, age, **kw):
        """Pretzel in her egg, alive: she sways a little, and now and then she wriggles."""
        w = ease(prog(age, 0.35, 0.8))
        twitch = max(0.0, math.sin(t * 0.95)) ** 6 * w
        kw.setdefault("blink", eyelid(t, 1.2))
        kw.setdefault("look", (0.3 * math.sin(t * 0.7), 0.2 * math.sin(t * 0.9)))
        kw.setdefault("wag", 0.04 * w + 0.16 * twitch)
        kw.setdefault("swim", t * 5.0)
        kw.setdefault("gill", t * 2.2)
        art.baby_in(c, st, x + 3 * math.sin(t * 0.8), y + 4 * math.sin(t * 0.6), s, ang + 0.05 * math.sin(t * 0.5), age=age, curl=curl_at(age), **kw)

    # ================================================================== the green eggs
    GREEN = q["hook"].word("green")

    def s_hook(c, t, ctx):
        c.save()
        framed(lerp(1.08, 1.0, ease(prog(t, 0, P0))), 540, 990, 540, 990).apply(c)
        pond_shot(c, t)

        def g(i):                                            # already green; a wave from the left makes them deeper still
            x = art.EGGS[i][0]
            return lerp(0.62, 1.0, ease(prog(t, GREEN - 0.35 + (x + 340) / 680 * 0.45, GREEN + 0.30 + (x + 340) / 680 * 0.45)))
        art.mass(c, st, t, 540, 990, 1.12, green=g, age=0.85)
        c.restore()
        label(c, "Why salamander eggs turn green", CX, TITLE_Y, 1 - ease(prog(t, 1.75, 2.0)), size=52)       # the thumbnail
        label(c, "salamander eggs", CX, TITLE_Y, window(t, 2.05, P0 - 0.05, 0.25, 0.2), size=52)

    tl.add(s_hook, 0, P0 + 0.05, transition="cut")

    # ================================================================== Pretzel, a dot
    IN = q["pretzel"].word("spotted")
    DOT = q["pretzel"].word("dot")
    ZE = ER * 0.80 / (47 * 1.12)

    def s_dot(c, t, ctx):
        k = ease(prog(t, P0 + 0.55, IN + 0.75))
        z = math.exp(math.log(ZE) * k) * (1 + 0.34 * ease(prog(t, IN + 0.2, J0 + 0.6)))
        wob = max(0.0, t - DOT)
        wob = 0.16 * math.exp(-wob / 0.55) * math.sin(wob * 13) if wob else 0.0
        roll = 0.95 * math.sin((t - IN) * 1.25) + 2.2 * wob        # salamander eggs do turn inside their jelly
        near = ease(prog(z, 2.6, 4.6))
        if near < 1:
            c.save()
            framed(z, 540, 930, 540, 930).apply(c)
            pond_shot(c, t)
            art.mass(c, st, t, 540, 930, 1.12, green=0, age=0.0, sway=0)
            c.restore()
        if near > 0:
            c.push_group()
            scenery.jelly_close(c, t)
            r = 47 * 1.12 * z
            scenery.specks(c, t * 5, n=60, seed=8, a=0.75, flow=15)
            art.big_egg(c, t, 540, 930, r, inside=lambda cc: baby(cc, t, 540 + 0.05 * r * math.sin(t * 1.6), 930 + 0.05 * r * math.sin(t * 2.1 + 1), 2.35 * r / ER * (1 + 0.6 * wob), roll, 0.0), squash=wob)
            c.pop_group_to_source()
            c.paint_with_alpha(near)
        label(c, "a few weeks earlier", CX, TOP_Y, window(t, P0 - 1, P0 + 2.45, 0.2, 0.25), size=52)
        tag(c, "Pretzel", 540, 930 - 47 * 1.12 * max(z, ZE * 0.8) * 0.36, window(t, IN + 0.35, J0 + 0.2, 0.25, 0.1), sub="a dot, for now")

    tl.add(s_dot, P0, J0 + 0.05, transition="cut")

    # ================================================================== the jelly keeps tadpoles out
    HITS = [q["jelly"].word("jelly") + 0.10, q["jelly"].word("tadpoles") + 0.15]
    MX, MY, MS = 690, 930, 0.80
    TS0 = 0.94                                                # the tadpole, wholly in the picture
    OUT = q["jelly"].word("out") + 0.05
    EDGE_X = MX - 392 * MS + 12

    def s_jelly(c, t, ctx):
        dent = 0.0
        for h in HITS:
            if t > h - 0.12:
                dent += ease(prog(t, h - 0.12, h + 0.03)) if t < h + 0.03 else math.exp(-(t - h) / 0.22) * math.cos((t - h) * 13)
        back = sum(math.sin(math.pi * prog(t, h + 0.03, h + 1.0)) ** 0.8 * (1 if t > h + 0.03 else 0) for h in HITS[:1])
        turn = ease(prog(t, OUT, OUT + 0.34))                # he gives up, turns round and swims off
        x = lerp(-60, EDGE_X - 62 * TS0 + 30 * max(0, dent), ease(prog(t, J0 - 1.1, HITS[0]))) - 46 * back - 10 * ease(prog(t, HITS[1] + 0.05, OUT)) - 80 * turn - 260 * max(0, t - OUT - 0.2) ** 1.3
        y = 945 - 10 * back + 8 * math.sin(t * 2.1) * (1 - clamp(dent))
        c.save()
        framed(lerp(1.0, 1.05, ease(prog(t, J0, O0))), 540, 940, 540, 940).apply(c)
        pond_shot(c, t)
        art.mass(c, st, t, MX, MY, MS, green=0, age=0.06, dent=(math.pi, dent))
        c.save()
        c.translate(x, y)
        fl = 1 - 2 * turn
        c.scale(fl if abs(fl) > 0.12 else 0.12 * (1 if fl >= 0 else -1), 1)
        art.tadpole(c, 0, 0, TS0, 0.03 * math.sin(t * 2), t * (1.25 + 0.6 * turn), munch=(0.5 + 0.5 * math.sin(t * 9)) * (1 - turn))
        c.restore()
        art.tadpole(c, 900 - 118 * (t - J0), 1345 + 26 * math.sin(t * 1.5), 0.74, -0.10 + 0.10 * math.cos(t * 1.5), t * 1.5 + 2, munch=0.5 + 0.5 * math.sin(t * 8 + 1), flip=True)
        c.restore()
        tag(c, "wood frog tadpole", 285, 945 - 50, window(t, HITS[0] - 0.35, OUT + 0.15, 0.25, 0.2), size=38)

    tl.add(s_jelly, J0, O0 + 0.05, transition="cut")

    # ================================================================== oxygen does not get far
    r1 = rng(321)
    beads = [(TAU * ((i * 0.618) % 1), r1.uniform(0.50, 0.82), r1.uniform(0, 1), r1.uniform(2.6, 3.6)) for i in range(84)]
    PW = q["problem"].word("Pretzel")

    def s_problem(c, t, ctx):
        c.save()
        framed(lerp(1.0, 1.16, ease(prog(t, O0, M0))), 540, 930, 540, 930).apply(c)
        pond_shot(c, t)
        f = ease(prog(t, PW - 0.2, PW + 0.4))
        art.mass(c, st, t, 540, 930, 1.12, green=0, age=0.08, focus=f, sway=0)
        for i, (a, deep, ph, per) in enumerate(beads):       # from the water through the outer eggs, used up before the middle
            k = (t / per + ph) % 1
            d = lerp(1.22, deep, 1 - (1 - k) ** 1.7)
            aa = a + 0.10 * math.sin(t * 0.7 + i) + 0.25 * k * math.sin(i * 3.3)
            art.oxygen(c, 540 + 392 * 1.12 * d * math.cos(aa), 930 + 322 * 1.12 * d * math.sin(aa), 14.5 - 4 * k, min(1, k * 8) * (1 - ease(prog(k, 0.62, 1))))
        if f > 0:
            pul = 1 + 0.03 * math.sin(t * 4)
            c.arc(540, 930, 47 * 1.12 * 1.14 * pul, 0, TAU)
            c.set_source_rgba(*hexc("#ffe07a")[:3], 0.95 * f)
            c.set_line_width(7)
            c.stroke()
        c.restore()
        a = window(t, O0 + 0.1, M0 + 0.2, 0.25, 0.1)
        label(c, "oxygen in the water", CX, TOP_Y, a, size=52)
        w = tx.width("oxygen in the water", 52, semibold=True)
        art.oxygen(c, CX - w / 2 - 52, TOP_Y, 15, a)
        art.oxygen(c, CX + w / 2 + 52, TOP_Y, 15, a)
        tag(c, "Pretzel", 540, 930 - 72, window(t, PW - 0.1, M0 + 0.2, 0.25, 0.1))

    tl.add(s_problem, O0, M0 + 0.05, transition="cut")

    # ================================================================== Matcha
    SUN = q["matcha"].word("sunlight")
    m_path = path([(M0 - 0.2, 1010, 560), (M0 + 0.9, 690, 800), (M0 + 1.9, 560, 985), (M0 + 3.2, 535, 1010), (S0 + 1, 545, 1000)])

    def s_matcha(c, t, ctx):
        c.save()
        framed(lerp(1.0, 1.08, ease(prog(t, M0, S0))), 540, 940, 540, 940).apply(c)
        scenery.micro(c, t)
        for i, (x, y, r, sd) in enumerate(((190, 620, 30, 3), (880, 1290, 38, 5), (230, 1370, 24, 8), (930, 900, 20, 9))):
            matcha.draw_sister(c, x + 26 * math.sin(t * 0.6 + i), y + 20 * math.sin(t * 0.8 + 2 * i), r, sd, threads=1.0, ang=0.5 * math.sin(t * 0.7 + i), phase=t * 2 + i)
        (xa, ya), (x, y), (xb, yb) = m_path(t - 0.15), m_path(t), m_path(t + 0.15)
        v = math.hypot(xb - xa, yb - ya) / 0.3
        k = ease(clamp(v / 330))
        ang = 0.55 * k * clamp((xb - xa) / 60, -1, 1) + 0.06 * math.sin(t * 1.3)
        matcha.draw(c, st, x + 8 * math.sin(t * 1.1), y + 12 * math.sin(t * 1.7), 2.05, ang, phase=t * 1.5, swim=lerp(0.45, 1.0, k), light=0.15 + 0.75 * ease(prog(t, SUN - 0.25, SUN + 0.35)),
                    blink=eyelid(t, 0.6) > 0.5, look=(-0.2 + 0.3 * math.sin(t * 0.8), -0.1), happy=1.0)
        c.restore()
        tag(c, "Matcha", 540, 1352, window(t, q["matcha"].word("Matcha") - 0.1, S0 + 0.2, 0.25, 0.1), sub="two threads to swim with", pointer=False)

    tl.add(s_matcha, M0, S0 + 0.05, transition="cut")

    # ================================================================== one egg: she moves in, the egg turns green, oxygen, waste
    HX, HY = EX + art.HOME[0] * ER * 0.93, EY + art.HOME[1] * ER * 0.93
    DIV, FULL = q["swim"].word("divides"), q["swim"].word("green") + 0.15
    SUNW, FILL, WASTE, GROW = q["light"].word("sun"), q["light"].word("algae"), q["waste"].word("waste"), q["waste"].word("grow")
    swim_in = path([(S0 - 0.35, -30, 1452), (S0 + 0.45, 96, 1330), (S0 + 1.10, 200, 1180), (DIV - 0.02, HX, HY), (DIV + 1, HX, HY)])
    r2 = rng(77)
    bubbles = [(r2.choice(art.EDGE), FILL - 0.15 + 2.3 * i / 92 + r2.uniform(-0.1, 0.1), r2.uniform(1.3, 1.9), r2.uniform(0.26, 0.50), r2.uniform(-0.4, 0.4)) for i in range(92)]
    crumbs = [(r2.uniform(0, TAU), q["waste"].word("Pretzel's") - 0.05 + 1.55 * i / 40, r2.uniform(0.9, 1.3)) for i in range(40)]

    def s_egg(c, t, ctx):
        kc = clamp((t - DIV - 0.35) / (FULL - DIV - 0.35))
        count = 0 if t < DIV + 0.35 else art.WALL_N ** (kc ** 0.80) * (1 if kc > 0 else 0)
        green = 0.10 * ease(prog(t, DIV, DIV + 0.6)) + 0.90 * (count / art.WALL_N) ** 0.55
        age = 0.02 + 0.52 * prog(t, S0 + 0.3, FULL + 0.2) ** 1.2 + 0.20 * ease(prog(t, FULL, q["light"].end)) + 0.10 * ease(prog(t, q["light"].end, W0))
        sun = ease(prog(t, SUNW - 0.25, SUNW + 0.45))
        dusk = ease(prog(t, FULL - 0.1, q["light"].start - 0.05)) * (1 - ease(prog(t, SUNW - 0.15, SUNW + 0.55)))
        c.save()
        framed(lerp(1.0, 1.09, ease(prog(t, S0, W0))), EX, EY, EX, EY).apply(c)
        scenery.jelly_close(c, t, green=0.85 * ease(clamp(green * 1.1)), light=lerp(0.35, 1.15, sun) * (1 - 0.8 * dusk))

        def inside(cc):
            for j, t0, life, stop, turn in bubbles:          # from the algae on the wall towards her
                e = prog(t, t0, t0 + life)
                if not 0 < e < 1:
                    continue
                u, v, zz = art.WALL[j]
                a0 = math.atan2(v, u)
                d = lerp(math.hypot(u, v) * 0.92, stop, ease(e))
                aa = a0 + turn * ease(e)
                art.oxygen(cc, EX + ER * d * math.cos(aa), EY + ER * d * math.sin(aa), 14.5, min(1, e * 7) * (1 - ease(prog(e, 0.78, 1))))
            for a, t0, life in crumbs:                       # from her to the algae
                e = prog(t, t0, t0 + life)
                if not 0 < e < 1:
                    continue
                d = lerp(0.30, 0.90, ease(e))
                cc.arc(EX + ER * d * math.cos(a + 0.3 * e), EY + ER * d * math.sin(a + 0.3 * e), 14.0, 0, TAU)
                al = min(1, e * 6) * (1 - ease(prog(e, 0.80, 1)))
                cc.set_source_rgba(*hexc("#e2a53a")[:3], 0.95 * al)
                cc.fill_preserve()
                cc.set_source_rgba(*hexc("#8a5a16")[:3], 0.85 * al)
                cc.set_line_width(1.8)
                cc.stroke()
            baby(cc, t, EX, EY, 2.55, lerp(0.0, -0.75, ease(prog(age, 0.1, 0.65))), age, happy=0.6 + 0.4 * sun)
        grow = 1 + 0.30 * ease(prog(t, GROW - 0.6, GROW + 0.4))
        art.big_egg(c, t, EX, EY, ER, green=green, light=0.85 * sun, inside=inside, count=count, size=0.036 * grow, gloss=lerp(1.0, 0.12, ease(prog(age, 0.50, 0.62))))
        (xa, ya), (x, y), (xb, yb) = swim_in(t - 0.08), swim_in(t), swim_in(t + 0.08)
        v = ease(clamp(math.hypot(xb - xa, yb - ya) / 0.16 / 260))
        ang = math.atan2(xb - xa, -(yb - ya)) * v * 0.62
        pop = sum(math.sin(math.pi * prog(t, h, h + 0.5)) for h in (DIV, DIV + 0.75, DIV + 1.5))          # she swells and splits, again and again
        if t < DIV + 0.5:                                    # the first time is shown in full
            e = ease(prog(t, DIV - 0.02, DIV + 0.42))
            matcha.draw(c, st, x, y, 0.52, ang + 0.05 * math.sin(t * 2), phase=t * 1.6, swim=lerp(0.4, 1.0, v), divide=e if e > 0.01 else 0.0, light=0.2, happy=1.0, blink=False)
        else:
            k = ease(prog(t, DIV + 0.5, DIV + 0.9))
            x0 = HX - matcha.SPLIT * 0.52
            s = lerp(0.52 * matcha.SPLIT_S, 0.40, k) * (1 + 0.05 * pop)
            matcha.draw_sister(c, lerp(HX + matcha.SPLIT * 0.52, HX + 46, k), lerp(HY, HY + 40, k), lerp(52 * matcha.SPLIT_S, 24, k), 5, light=0.3 * sun, alpha=1 - 0.0 * k)
            matcha.draw(c, st, lerp(x0, HX, k), HY + 2 * math.sin(t * 1.3), s, 0.05 * math.sin(t * 1.4), phase=t, threads=0.0, light=0.75 * sun, blink=eyelid(t, 0.6) > 0.5, happy=1.0, look=(0.5, -0.3),
                        munch=(0.5 - 0.5 * math.cos((t - WASTE) * 13)) * window(t, WASTE + 0.2, W0, 0.2, 0.3))
        c.restore()
        if dusk > 0:                                         # a dull moment, so the sun really comes out
            c.set_source_rgba(0.05, 0.14, 0.22, 0.46 * dusk)
            c.paint()
        scenery.sunbeams(c, t, sun * lerp(1.0, 0.72, ease(prog(t, SUNW + 1.0, W0))))
        label(c, "the weeks go by", CX, TOP_Y - 28, window(t, S0 + 2.6, SUNW - 0.1, 0.3, 0.2), size=52)

    tl.add(s_egg, S0, W0 + 0.05, transition="cut")

    # ================================================================== with and without
    FEW, SMALL = q["without"].word("fewer"), q["without"].word("smaller")
    spots_l = [(-118, 1080), (112, 1066), (-92, 1172), (122, 1164), (-124, 1268), (104, 1262), (-6, 1358)]
    spots_r = [(-70, 1084), (78, 1178), (-84, 1272), (60, 1356)]
    LUMP = 0.60
    still_l, still_r = (9, 30), (3, 7, 12, 16, 19, 23, 27, 31, 36, 40, 44)      # eggs whose baby did not make it

    def leavers(places, still):
        """One egg low in the lump for each baby that swims out, close to where she is going."""
        out = []
        for dx, y in places:
            out.append(min((i for i in range(1, len(art.EGGS)) if i not in still and i not in out), key=lambda i: abs(art.EGGS[i][0] * LUMP - 0.8 * dx) + 0.35 * (300 - art.EGGS[i][1])))
        return out
    sides = ((282, 312, spots_l, 0.54, 1.0, 0.9, still_l, leavers(spots_l, still_l)), (798, 750, spots_r, 0.42, 0.0, 0.86, still_r, leavers(spots_r, still_r)))

    def s_without(c, t, ctx):
        c.save()
        framed(lerp(1.0, 1.07, ease(prog(t, W0, N0))), 540, 840, 540, 840).apply(c)
        pond_shot(c, t)
        art.branch(c, 770)
        for lx, x0, places, s, green, age, still, eggs in sides:
            go = {e: FEW - 0.75 + (0.17 if green else 0.26) * i for i, e in enumerate(eggs)}
            art.mass(c, st, t, lx, 770, LUMP, green=green, age=age, with_twig=False, sway=0, dead=still, empty=lambda i, go=go: ease(prog(t, go[i], go[i] + 0.35)) if i in go else 0.0)
        for lx, x0, places, s, green, age, still, eggs in sides:
            for i, (dx, y) in enumerate(places):
                h = FEW - 0.75 + (0.17 if green else 0.26) * i
                e = prog(t, h, h + 1.15)
                if e <= 0:
                    continue
                k = ease(e)
                ex, ey = art.egg_world(lx, 770, LUMP, eggs[i])
                x, yy = lerp(ex, x0 + dx, k) + 7 * k * math.sin(t * 1.1 + i), lerp(ey, y, k) + 7 * k * math.sin(t * 1.4 + 2 * i)
                q_ = s * lerp(0.24, 1, ease(prog(e, 0.0, 0.8)))
                pretzel.draw_baby(c, st, x + 70 * q_, yy, q_, lerp(0.9, 0.10 * math.sin(i * 2.3), k), age=1.0, curl=lerp(2.6, 0.12 * math.sin(t + i), ease(prog(e, 0, 0.5))), wag=0.42, swim=t * 6.5 + i * 1.3, gill=t * 2 + i, blink=eyelid(t, i * 0.7), alpha=min(1, e * 8))
        c.restore()
        a = window(t, W0 - 1, N0 + 1, 0.2, 0.1)
        label(c, "with algae", 288, 528, a, size=50)
        label(c, "without algae", 792, 528, a, size=50)

    tl.add(s_without, W0, N0 + 0.05, transition="cut")

    # ================================================================== the old drawing
    def s_old(c, t, ctx):
        c.save()
        framed(lerp(1.0, 1.15, ease(prog(t, N0, I0))), 540, 940, 540, 940).apply(c)
        scenery.notebook(c)
        art.old_sketch(c, t, 540, 930, 372, prog(t, N0 - 0.8, N0 + 1.5), prog(t, q["outside"].word("algae") - 0.9, q["outside"].word("outside") + 0.35))
        c.restore()
        label(c, "1888", CX, TOP_Y, window(t, N0 - 1, I0, 0.2, 0.08), size=60)

    tl.add(s_old, N0, I0 + 0.05, transition="cut")

    # ================================================================== closer, closer: into one of her own cells
    AGE = 0.82
    SB, AB = 2.55, -0.75
    LAND = q["inside"].word("cells") - 0.02
    T_END = 4.30                                             # final size of the cells
    SPAN = 62.0
    with_algae = (4, 12, 21, 33, 47, 70, 96, 130, 171, 215, 290, 350)

    def flank():
        mx, my = art.baby_mid(AGE, curl_at(AGE))
        p = pretzel.baby_point(0.60, 0.10, AGE, curl_at(AGE))
        a, b = p[0] - mx, p[1] - my
        ca, sa = math.cos(AB), math.sin(AB)
        return EX + SB * (a * ca - b * sa), EY + SB * (a * sa + b * ca)
    FX, FY = flank()
    CY = 905

    def in_cell(t, stress=0.30, light=0.0):                  # not Matcha: paler, no blush, a small plain face
        def hero(cc, x, y, r):
            matcha.draw(cc, st, x + 0.03 * r * math.sin(t * 1.1), y + 0.04 * r * math.sin(t * 1.5), r / 100, 0.05 * math.sin(t * 0.9), phase=t, threads=0.0, light=light * (1 - stress), stress=stress,
                        blink=eyelid(t, 0.3, 2.9) > 0.5, happy=0.12, look=(0.25 * math.sin(t * 0.9), 0.15 * math.sin(t * 0.7)), seed=3207, blush=0.0, face_size=0.74)
        return hero

    def s_inside(c, t, ctx):
        k = prog(t, I0 + 0.35, LAND)
        k = 0.35 * ease(k) + 0.65 * k ** 1.15 if k < 1 else 1.0
        z = math.exp(math.log(SPAN) * k)
        deep = ease(prog(z, 5.5, 10.5))
        if deep < 1:
            e = 1 - 1 / z
            c.save()
            Cam(z, FX, FY, lerp(FX, CX, e), lerp(FY, CY, e)).apply(c)
            scenery.jelly_close(c, t, green=0.85, light=0.5)
            art.big_egg(c, t, EX, EY, ER, green=1.0, light=0.15, count=art.WALL_N, size=0.036, gloss=0.12 * (1 - ease(prog(z, 1.15, 2.2))),
                        inside=lambda cc: art.baby_in(cc, st, EX, EY, SB, AB, age=AGE, curl=curl_at(AGE), gill=t * 2.2, blink=eyelid(t, 1.2)))
            c.restore()
        if deep > 0:
            s = T_END * z / SPAN * (1 + 0.035 * prog(t, LAND, R0))
            scenery.tissue(c, CX, CY, s, t, algae=with_algae, hero=in_cell(t), a=deep, stress=0.30)
        label(c, "2011", CX, TOP_Y, window(t, I0 - 1, q["inside"].word("found"), 0.2, 0.2), size=60)
        label(c, "a salamander cell", CX, TOP_Y, window(t, q["inside"].word("living"), R0 + 1, 0.25, 0.1), size=52)

    tl.add(s_inside, I0, R0 + 0.05, transition="cut")

    # ================================================================== no other animal with a backbone
    BB, LIKE = q["rare"].word("backbone"), q["rare"].word("live")
    CAST = [("mango", 306, 478, 0.94), ("plum", 812, 606, 1.14), ("mochi", 540, 1312, 0.86)]

    def s_rare(c, t, ctx):
        card(c)
        c.translate(540, 806)
        c.scale(*[lerp(0.96, 1.04, prog(t, R0, Z0))] * 2)
        c.translate(-540, -806)
        dim = 1 - 0.62 * ease(prog(t, LIKE - 0.25, LIKE + 0.35))
        for i, (who, x, y, s) in enumerate(CAST):
            e = prog(t, R0 - 0.34 + 0.09 * i, R0 + 0.02 + 0.09 * i)
            if e <= 0:
                continue
            y += 9 * math.sin(t * 2.0 + 1.6 * i) if who == "mango" else 0
            b = back_out(e)
            c.push_group()
            c.translate(x, y)
            c.scale(b, b)
            c.translate(-x, -y)
            if who == "mango":
                mango.draw(c, st, x, y, s, phase=t * 4, blink=eyelid(t, 0.3) > 0.5)
            elif who == "plum":
                plum.draw(c, st, x, y, s, ang=0.03 * math.sin(t * 2.2), blink=eyelid(t, 1.5) > 0.5, happy=1.0, tail_up=0.15 * math.sin(t * 2.6), fluff=0.3 + 0.3 * math.sin(t * 2.0))
            else:
                mochi.draw(c, st, x, y, s, eyes=1 - eyelid(t, 2.4), turn=0.25 + 0.12 * math.sin(t * 0.9), tail=t * 1.6, ear=max(0, math.sin(t * 3)) ** 8, breathe=math.sin(t * 2), happy=0.7)
            art.backbone(c, who, x, y, s, prog(t, BB - 0.40 + 0.06 * i, BB + 0.42 + 0.06 * i))
            c.pop_group_to_source()
            c.paint_with_alpha(dim * min(1, e * 2))
        e = prog(t, LIKE - 0.30, LIKE + 0.12)
        if e > 0:
            b = back_out(e)
            c.arc(540, 792, 174 * b, 0, TAU)
            c.set_source_rgba(*hexc("#dff0c4")[:3], 0.95)
            c.fill_preserve()
            c.set_source_rgba(*hexc("#7ea64a"))
            c.set_line_width(6)
            c.stroke()

            def some(cc, T):
                rr = rng(19)
                for i in range(15):
                    px, py = T.at(rr.uniform(0.22, 0.86), rr.uniform(-0.65, 0.65))
                    matcha.draw_sister(cc, px, py, 5.6, i, light=0.4)
            art.baby_in(c, st, 540, 792, 1.23 * b, AB + 0.05 * math.sin(t), age=0.95, curl=3.7 + 0.06 * math.sin(t * 1.2), gill=t * 2.2, blink=eyelid(t, 2.2), inside=some, see=0.35)
        c.restore()

    tl.add(s_rare, R0, Z0 + 0.05, transition="cut")

    # ================================================================== stressed
    STR, MYS = q["mystery"].word("stressed"), q["mystery"].word("mystery")

    def s_mystery(c, t, ctx):
        stress = 0.30 + 0.70 * ease(prog(t, STR - 0.35, STR + 0.45))
        s = lerp(T_END * 1.035, 2.35, ease(prog(t, STR + 0.9, T0 + 0.2)))
        scenery.tissue(c, CX, CY, s, t, algae=with_algae, hero=in_cell(t, stress), stress=stress)

    tl.add(s_mystery, Z0, T0 + 0.05, transition="cut")

    # ================================================================== out of the egg
    HATCH, DRIFT = q["hatch"].word("hatches"), q["hatch"].word("drift")
    HEX, HEY, HER = 360, 1180, 220                           # small, with room for the pond; the camera starts close
    OPEN_A = -0.95
    BS = 1.335                                               # Pretzel's size here
    TEAR = (HEX + HER * math.cos(OPEN_A), HEY + HER * math.sin(OPEN_A))
    out_path = path([(HATCH - 0.15, HEX, HEY), (HATCH + 0.45, 490, 985), (HATCH + 1.00, 545, 800), (HATCH + 1.8, 520, 640), (A0 + 1.2, 500, 560)])
    GO = HATCH + 0.75                                        # Matcha leaves after her, and leads the rest away into the pond
    lead = path([(GO - 0.5, HEX + art.HOME[0] * HER * 0.98, HEY + art.HOME[1] * HER * 0.98), (GO, HEX + 60, HEY - 70), (GO + 0.45, TEAR[0] + 30, TEAR[1] - 20), (GO + 1.1, 720, 905), (A0 - 0.2, 830, 760), (A0 + 1.0, 890, 690)])
    r3 = rng(64)
    drift = []
    for i in range(150):
        j = i * 2 % art.WALL_N
        drift.append((j, GO + 0.12 + 0.0105 * i, r3.uniform(0.35, 1.15), r3.uniform(-1, 1), r3.uniform(0, TAU)))

    def jelly_edge(c, t):
        pts = [(-40, 830), (120, 838), (330, 868), (520, 935), (680, 1045), (800, 1190), (880, 1390), (930, 1650), (960, 1950), (985, 2260)]
        return [(x + 4 * math.sin(t * 0.8 + i), y + 5 * math.sin(t * 0.7 + 2 * i)) for i, (x, y) in enumerate(pts)]

    def s_hatch(c, t, ctx):
        o = ease(prog(t, HATCH - 0.10, HATCH + 0.45))
        k0 = ease(prog(t, T0 + 0.3, HATCH + 1.3))
        c.save()
        framed(1.5 - 0.5 * k0, HEX, HEY, lerp(540, HEX, k0), lerp(960, HEY, k0)).apply(c)
        scenery.pond(c, t)
        edge = jelly_edge(c, t)
        c.save()                                             # the lump of jelly fills the lower left, its wet edge runs across the picture
        smooth_path(c, edge)
        c.line_to(-200, 2260)
        c.line_to(-200, 500)
        c.close_path()
        c.clip()
        scenery.jelly_close(c, t, green=0.75, light=0.5)
        c.restore()
        smooth_path(c, edge)
        c.set_source_rgba(1, 1, 0.97, 0.75)
        c.set_line_width(7)
        c.stroke()
        left = 1 - 0.85 * ease(prog(t, GO - 0.1, A0))
        inner = t < HATCH - 0.02
        ang0 = AB

        def inside(cc):
            if inner:
                wr = math.sin(t * 8) * window(t, T0 + 0.2, HATCH, 0.5, 0.05)
                art.baby_in(cc, st, HEX + 4 * wr, HEY, BS, ang0 + 0.16 * wr, age=1.0, curl=4.3 - 0.25 * wr, gill=t * 2.5, blink=eyelid(t, 1.0))
        art.big_egg(c, t, HEX, HEY, HER, green=lerp(1.0, 0.35, 1 - left), light=0.3, inside=inside, count=art.WALL_N * left, size=0.038, open_=o if o > 0.01 else 0.0, open_ang=OPEN_A, gloss=0.12)
        if not inner:
            (xa, ya), (x, y), (xb, yb) = out_path(t - 0.12), out_path(t), out_path(t + 0.12)
            un = ease(prog(t, HATCH - 0.02, HATCH + 0.75))
            head = math.atan2(yb - ya, xb - xa)
            sp = clamp(math.hypot(xb - xa, yb - ya) / 0.24 / 200)
            ang = lerp(ang0, lerp(-0.80, clamp(head, -1.15, 0.3), ease(sp)), ease(prog(t, HATCH - 0.02, HATCH + 0.4)))
            curl = lerp(4.3, 0.10 + 0.12 * math.sin(t * 1.1), un)
            mx, my = art.baby_mid(1.0, curl)
            ca, sa = math.cos(ang), math.sin(ang)
            w = 1 - 0.75 * ease(prog(t, HATCH, HATCH + 1.0))      # first her middle follows the way out, later her shoulder does
            pretzel.draw_baby(c, st, x - w * BS * (mx * ca - my * sa), y - w * BS * (mx * sa + my * ca) + 6 * math.sin(t * 1.3), BS, ang, age=1.0, curl=curl, wag=0.10 + 0.38 * un * (0.45 + 0.55 * sp), swim=t * 8.0, gill=t * 2.5, blink=eyelid(t, 1.0))
        for j, t0, far, tw, ph in drift:                     # the cloud follows Matcha out through the tear and thins as it spreads, away from Pretzel
            e = t - t0
            if e <= 0:
                continue
            u, v, zz = art.WALL[j]
            x0, y0 = HEX + u * HER * 0.9, HEY + v * HER * 0.9
            ox, oy = TEAR[0] + 26 * tw, TEAR[1] + 34 * tw
            k = ease(clamp(e / 0.55))
            d = 620 * far * (1 - math.exp(-max(0, e - 0.45) / 1.0))
            a = -0.34 + 0.46 * tw
            x = lerp(x0, ox, k) + d * math.cos(a) + 10 * math.sin(t * 1.2 + ph) * k
            y = lerp(y0, oy, k) + d * math.sin(a) + 10 * math.sin(t * 1.0 + 2 * ph) * k
            matcha.draw_sister(c, x, y, 9.5, j, light=0.4, threads=k, ang=a + math.pi / 2, phase=t * 2 + ph, alpha=lerp(1, 0.72, clamp(d / 600)))
        (xa, ya), (x, y), (xb, yb) = lead(t - 0.10), lead(t), lead(t + 0.10)
        out = ease(prog(t, GO - 0.35, GO + 0.15))
        sp = ease(clamp(math.hypot(xb - xa, yb - ya) / 0.2 / 260))
        ma = clamp(math.atan2(xb - xa, -(yb - ya)), -0.9, 0.9) * sp * 0.75
        matcha.draw(c, st, x, y + 5 * math.sin(t * 1.6) * out, lerp(0.24, 0.66, ease(prog(t, GO - 0.2, GO + 1.0))), ma + 0.05 * math.sin(t * 1.5), phase=t * 1.5, swim=lerp(0.45, 1.0, sp), threads=out, light=0.5, happy=1.0,
                    blink=eyelid(t, 0.7) > 0.5, look=(-0.5 * (1 - sp), 0.1))
        scenery.specks(c, t, a=0.35)
        c.restore()

    tl.add(s_hatch, T0, A0 + 0.05, transition="cut")

    # ================================================================== autumn: out on land, and her spots
    LEAVE, SPOT = q["adult"].word("leaves"), q["adult"].word("yellow")
    AS = 1.16
    GAIT = 0.46                                              # strides a second

    def s_adult(c, t, ctx):
        walk = GAIT * (t - A0) + 0.1
        x = 590 + pretzel.STRIDE * AS * GAIT * (t - (E0 + 0.1))
        y = scenery.GROUND

        def her(cc):
            pretzel.draw(cc, st, x, y, AS, walk=walk, lift=0.15 + 0.10 * math.sin(t * 1.2), tail=t * 1.2, spots=clamp(0.02 + 0.98 * prog(t, SPOT - 0.45, SPOT + 0.85)) if t > SPOT - 0.45 else 0.0,
                         young=1 - ease(prog(t, SPOT - 0.6, SPOT + 0.8)), blink=eyelid(t, 0.9), breathe=t * 2, look=(0.2, 0.0))
        c.save()
        framed(lerp(1.0, 1.12, ease(prog(t, A0 + 0.3, E0))), 560, 1120, 540, 1120).apply(c)
        scenery.shore(c, t)
        scenery.falling_leaves(c, t)
        for k in range(5):                                   # her shadow on the leaves
            c.save()
            c.translate(x + 10, y + 12)
            c.scale((300 - 26 * k) * AS, (24 - 3 * k) * AS)
            c.arc(0, 0, 1, 0, TAU)
            c.restore()
            c.set_source_rgba(0.12, 0.06, 0.02, 0.085)
            c.fill()
        her(c)
        scenery.shore_water(c, t, her, x - 350 * AS, x + 130 * AS)
        c.restore()

    tl.add(s_adult, A0, E0 + 0.05, transition="cut")

    # ================================================================== a rainy night, a few years later
    TS = 1.22
    G2 = 0.98
    RIM = 800

    def s_walk(c, t, ctx):
        walk = G2 * (t - E0)
        go = pretzel.STRIDE * TS * G2 * (t - E0)
        total = pretzel.STRIDE * TS * G2 * (L0 - E0)
        c.save()
        framed(1.02, 540, 960, 540, 960).apply(c)
        edge = RIM - (total - go)
        scenery.litter_night(c, t, go, edge)
        pretzel.draw_top(c, st, 540 + 10 * math.sin(t * 0.7), 1060, TS, -math.pi / 2 + 0.05 * math.sin(t * 1.1), walk=walk, rim=1.0, blink=eyelid(t, 0.4))
        scenery.rain_top(c, t, edge)
        c.restore()
        label(c, "a few years later", CX, TOP_Y, window(t, E0 - 1, E0 + 2.9, 0.2, 0.3), size=52)

    tl.add(s_walk, E0, L0 + 0.05, transition="cut")

    # ================================================================== and they turn green too
    LG = q["loop"].word("green")
    DAY0, DAY1 = q["end"].end - 0.15, q["loop"].word("Soon") + 0.25

    HS, HX0 = 1.20, 585                                      # she is about 780 px long, the lump ends at half of that, as in life
    BY = 975
    LX, LS = 470, 0.50
    SLOPE = -110 / 1160

    def on_branch(x):
        return BY + 60 + SLOPE * (x + 40)

    LY = on_branch(LX) + 128

    def s_loop(c, t, ctx):
        k = ease(prog(t, DAY0, DAY1))
        gr = ease(prog(t, LG - 0.75, LG + 0.35))
        c.save()
        framed(lerp(1.0, 1.10, ease(prog(t, L0, Y1))), 540, 930, 540, 930).apply(c)
        scenery.pond(c, t, k)
        scenery.specks(c, t, a=0.3)
        c.restore()
        c.save()                                             # the camera goes in on the lump while the night turns into day
        z = math.exp(math.log(1.95) * ease(prog(t, DAY0 - 0.15, LG + 0.1))) * lerp(1.0, 1.05, prog(t, L0, Y1))
        kz = clamp((z - 1) / 0.95)
        framed(z, lerp(540, LX, kz), lerp(960, LY, kz), 540, lerp(960, 900, kz)).apply(c)
        art.branch(c, BY, x0=-40, x1=1120, k=1.25, night=1 - k, wave=0)

        def g(i):
            x = art.EGGS[i][0]
            return clamp(gr * 1.6 - (x + 340) / 680 * 0.6)
        swell = 0.16 + 0.84 * ease(prog(t, L0 + 0.10, q["end"].end - 0.25))      # small as it is laid, then the jelly swells in the water
        art.mass(c, st, t, LX, on_branch(LX) + 128 * swell, LS * swell, green=g, age=0.5 * ease(prog(t, DAY0, LG)) + 0.3 * gr, night=1 - k, with_twig=False, sway=0.4)
        if k < 1:
            c.push_group()
            c.translate(HX0, on_branch(HX0) - 4)
            c.rotate(math.atan(SLOPE))
            push = 3 * math.sin(t * 5) * window(t, L0, q["end"].end, 0.3, 0.3)
            pretzel.draw(c, st, 0, 0, HS, walk=None, tail=t * 1.8, breathe=t * 3 + push * 0.2, rim=1 - k, blink=eyelid(t, 2.0), lift=0.15 + 0.14 * math.sin(t * 1.1), look=(-0.4, 0.3), happy=1.0)
            c.pop_group_to_source()
            c.paint_with_alpha(1 - ease(prog(k, 0.15, 0.75)))
        c.restore()

    tl.add(s_loop, L0, Y1 + 0.05, transition="cut")

    # ================================================================== end card
    def s_end(c, t, ctx):
        card(c)
        ta = ease(prog(t, Y1 + 0.1, Y1 + 0.5))
        pretzel.draw(c, st, 520, 640, 1.18, walk=None, tail=t * 1.3, breathe=t * 2, lift=0.15 + 0.12 * math.sin(t * 0.9), blink=eyelid(t, 0.5), happy=1.0)
        matcha.draw(c, st, 770 + 10 * math.sin(t * 0.9), 372 + 10 * math.sin(t * 1.4), 0.78, 0.06 * math.sin(t), phase=t * 1.4, swim=0.5, light=0.35, happy=1.0, blink=eyelid(t, 1.9) > 0.5)
        for i, (x, y, r) in enumerate(((300, 400, 26), (395, 330, 19), (505, 405, 22))):
            matcha.draw_sister(c, x + 8 * math.sin(t * 0.8 + i), y + 8 * math.sin(t * 1.1 + 2 * i), r, i + 3, threads=1.0, phase=t * 2 + i, ang=0.3 * math.sin(t * 0.6 + i))
        sub = hexc("#8a5a3a")
        tx.center(c, "Ambystoma maculatum", CX, 850, 58, INK, alpha=ta, italic=True)
        tx.center(c, "spotted salamander", CX, 898, 36, sub, alpha=ta * 0.9, italic=True)
        tx.center(c, "Oophila amblystomatis", CX, 984, 58, INK, alpha=ta, italic=True)
        tx.center(c, "green alga", CX, 1032, 36, sub, alpha=ta * 0.9, italic=True)
        brand_plate(c, CX, 1180, ease(prog(t, Y1 + 0.2, Y1 + 0.7)))
        c.restore()

    tl.add(s_end, Y1, DUR + 0.1, transition="cut")

    # ================================================================== audio
    moods = [(0.0, "mystery"), (P0, "cozy"), (J0, "playful"), (O0, "mystery"), (M0, "curious"), (S0, "playful"), (q["light"].start - 0.2, "wonder"), (W0, "quiet"), (N0, "curious"),
             (I0, "mystery"), (LAND, "wonder"), (R0, "curious"), (Z0, "quiet"), (T0, "wonder"), (A0, "cozy"), (E0, "sleepy"), (L0, "finale")]
    make_audio = episode_audio(DUR, Q, SCRIPT, SFX, track, moods)
    return tl, ctx, make_audio, Q


MOMENTS = ["teaser", "hook_green", "dot_far", "dot", "jelly", "problem", "middle", "matcha", "sunlight", "swims_in", "divides", "spreads", "green", "oxygen", "waste", "without", "smaller", "old", "outside", "closer", "tissue",
           "inside", "inside_hold", "backbone", "rare", "stressed", "mystery", "hatches", "drift", "leaves_water", "spots", "rainy_night", "to_pond", "eggs", "green_too", "end"]
LOOK = MOMENTS


def look_times(Q):
    q = Q
    every = dict(zip(MOMENTS, [
        0.0, q["hook"].word("green") + 0.9, q["pretzel"].word("Pretzel"), q["pretzel"].word("dot"), q["jelly"].word("tadpoles") + 0.15, q["problem"].word("slow"), q["problem"].word("middle") + 0.2, q["matcha"].word("Matcha") + 0.5,
        q["matcha"].end, q["swim"].word("through"), q["swim"].word("divides") + 0.2, q["swim"].word("until"), q["swim"].end + 0.2, q["light"].word("oxygen"), q["waste"].word("helps"), q["without"].word("fewer") - 0.2, q["without"].end,
        q["outside"].word("hundred"), q["outside"].end, q["inside"].word("looked") + 0.2, q["inside"].word("found") + 0.25, q["inside"].end - 0.2, q["inside"].end + 0.7, q["rare"].word("backbone") + 0.4, q["rare"].end + 0.1,
        q["mystery"].word("stressed") + 0.5, q["mystery"].end, q["hatch"].word("hatches") + 0.3, q["hatch"].word("drift") + 0.5, q["adult"].word("leaves"), q["adult"].end, q["end"].word("rainy"), q["end"].word("pond") + 0.2,
        q["end"].word("eggs") + 0.3, q["loop"].end, q["loop"].end + 3.6]))
    return {n: every[n] for n in LOOK}


def key_times(Q):
    return list(look_times(Q).values())


def main():
    """`python -m episodes.<pkg>.episode stills|look|render|captions|check` — same as `python -m engine.ep <cmd> <ep>`."""
    from engine.ep import episode_main
    episode_main(__file__)


if __name__ == "__main__":
    main()
