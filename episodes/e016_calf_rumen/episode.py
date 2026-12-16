"""Episode 016 — Muffin, Clover and Pesto: a calf learns to live on grass, with billions of helpers.

Settings:
  M  the meadow (bg.meadow, ground GY): Clover and Muffin. They face the viewer's LEFT whenever the rumen is shown,
     because the rumen fills the left side of a cow (facts.md row 8). Only the milk scene shows Muffin's right side.
  H  a stalk of hay up close (bg.hay_close)
  R  inside the rumen (bg.rumen), Pesto's scale
  S  a spoonful (bg.bokeh)
Pesto has no tail and cannot swim: she drifts, sticks and divides. The calf gets the ACIDS, never the sugar.
"Four chambers", never "four stomachs". The scientific name is on the end card only.
Run:
    .venv/Scripts/python -m engine.ep look e016
    .venv/Scripts/python -m engine.ep render e016
"""
import math
import os

import cairo

from characters import clover, muffin, pesto
from engine import backgrounds as bg
from engine import style as styles
from engine import text as tx
from engine.core import TAU, Palette, back_out, clamp, ease, ellipse, hexc, lerp, prog, rng, smooth_path, window
from engine.kit import blinking, brand_plate, card, drift, episode_audio, keyed_cam, lens_on, paint
from engine.scene import Timeline, label, sparkles, tag
from engine.voice import narrate
from episodes.e016_calf_rumen.script import SCRIPT, SFX

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = "016-how-a-cow-turns-grass-into-energy"
INK = hexc("#3a2a1a")
CX = 540
TOP_LABEL_Y = 530
GY = 1400                                    # the ground in the meadow
CS, MS = 0.98, 0.86                          # Clover and Muffin at the same true scale
HAY = Palette("#e0bd6c", "#f8e6ae", "#b08a3e", "#6a4e1e")
ACID = hexc("#f2a03c")


def build(style_name):
    st = styles.get(style_name)
    TEASER = 0.9
    track, Q, caps, end = narrate(SCRIPT, os.path.join(HERE, "voice_cache"), t0=TEASER + 0.15)
    DUR = end + 4.6
    tl = Timeline(DUR, captions=caps)
    ctx = {"style": st, "vignette": bg.vignette(), "watermark": True, "fade_in": 0.0}
    q = Q

    # ------------------------------------------------------------------ the actors
    def cow(c, t, x, y=GY, s=CS, left=True, **kw):
        kw.setdefault("blink", blinking(t, 1.1, 3.7))
        kw.setdefault("breathe", math.sin(t * 1.4))
        kw.setdefault("tail", t * 0.9)
        kw.setdefault("ear", 0.5 * math.sin(t * 2.3) * max(0, math.sin(t * 0.7)))
        kw.setdefault("happy", 0.5)
        c.save()
        c.translate(x, y)
        c.scale(-1 if left else 1, 1)
        clover.draw(c, st, 0, 0, s, **kw)
        c.restore()

    def calf(c, t, x, y=GY, s=MS, left=True, ang=0.0, **kw):
        kw.setdefault("blink", blinking(t, 0.3, 3.1))
        kw.setdefault("breathe", math.sin(t * 2.0))
        kw.setdefault("tail", t * 1.6)
        kw.setdefault("ear", 0.6 * math.sin(t * 3.1) * max(0, math.sin(t * 1.1)))
        c.save()
        c.translate(x, y)
        c.scale(-1 if left else 1, 1)
        c.rotate(ang)
        muffin.draw(c, st, 0, 0, s, **kw)
        c.restore()

    def at(x, y, s, p, left=True):
        """World point of a local point p of Clover or Muffin standing at (x, y)."""
        return x + (-1 if left else 1) * p[0] * s, y + p[1] * s

    def muzzle(who, x, y, s, graze=0.0, left=True):
        return at(x, y, 1.0, who.muzzle_world(0, 0, s, graze), left)

    def star(c, x, y, s, t, **kw):
        kw.setdefault("blink", blinking(t, 0.5, 2.9))
        kw.setdefault("phase", t)
        pesto.draw(c, st, x, y, s, **kw)

    def grass_tuft(c, x, y, h, t, n=9, seed=3, col=("#86b24e", "#5f8f36")):
        r = rng(seed)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for i in range(n):
            dx, hh, ln = r.uniform(-46, 46), h * r.uniform(0.6, 1.0), r.uniform(-0.4, 0.4)
            tip = x + dx + ln * hh + 5 * math.sin(t * 1.7 + i), y - hh
            for w, cc in ((11, hexc("#3f5f22")), (7, hexc(col[i % 2]))):
                c.move_to(x + dx, y)
                c.curve_to(x + dx, y - hh * 0.5, x + dx + ln * hh * 0.4, y - hh * 0.8, *tip)
                c.set_source_rgba(*cc)
                c.set_line_width(w)
                c.stroke()

    def hay_heap(c, x, y, s, t):
        r = rng(16)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        ellipse(c, x, y - 26 * s, 128 * s, 44 * s)
        c.set_source_rgba(*HAY.dark)
        c.fill()
        for i in range(120):
            u = r.uniform(-1, 1)
            top = 112 * s * (1 - u * u) ** 0.7
            px, py, a, ln = x + 138 * s * u, y - r.uniform(0, 1) * top, r.uniform(-0.8, 0.8), r.uniform(34, 74) * s
            for w, cc in ((8 * s, HAY.line), (4.6 * s, (HAY.base, HAY.light, hexc("#cfc069"))[i % 3])):
                c.move_to(px - math.cos(a) * ln / 2, py - math.sin(a) * ln / 2)
                c.line_to(px + math.cos(a) * ln / 2, py + math.sin(a) * ln / 2)
                c.set_source_rgba(*cc[:3], 1 if cc is not HAY.line else 0.6)
                c.set_line_width(w)
                c.stroke()

    def helpers(c, t, LX, LY, LR, n=3, big=1.0, seed=0):
        """What the glass shows: Pesto's kind in short chains, with a few other bacteria."""
        r = rng(160 + seed)
        for i in range(5):
            x, y = drift(t + i * 1.3, LX + r.uniform(-0.75, 0.75) * LR, LY + r.uniform(-0.7, 0.7) * LR, 8, 6, 1.1)
            pesto.draw_rod(c, st, x, y, 0.95 * big, r.uniform(0, 3), ("#b98fb0", "#8fb4d0", "#c98a74")[i % 3], seed=i, round_=i % 2 == 0)
        for i in range(n):
            a = i * TAU / n + 0.5 + seed
            x, y = drift(t + i * 2.1, LX + math.cos(a) * LR * 0.42 - 20, LY + math.sin(a) * LR * 0.42, 7, 6, 1.2)
            star(c, x, y, 0.62 * big, t + i, friends=1, ang=0.4 * math.sin(a), blink=blinking(t, i * 0.9, 2.8))

    # ================================================================== M. the hook: a cow and her grass
    GRASS, HELP0, F0 = q["hook"].word("grass"), q["help"].start, q["muffin"].start
    INSIDE = q["help"].word("inside")
    HX = 640
    hm = muzzle(clover, HX, GY, CS, 0.0)
    cam_h = keyed_cam([(0.0, 2.15, 300, 1010), (1.0, 2.15, 300, 1010), (q["hook"].word("toughest") - 0.2, 1.62, 360, 1030), (HELP0, 1.56, 380, 1040), (INSIDE + 0.2, 1.18, 560, 1100),
                       (F0 + 0.1, 1.23, 560, 1110)])
    L_H = (722, 1240, 186)

    def s_hook(c, t, ctx):
        cam = cam_h(t)
        xa = ease(prog(t, INSIDE - 0.35, INSIDE + 0.35))
        c.save()
        cam.apply(c)
        paint(c, bg.meadow())
        cow(c, t, HX, graze=0.06 * math.sin(t * 0.9), chew=t * 6.5, grass=lerp(1.0, 0.35, prog(t, 0, HELP0)), happy=0.6, look=(0.2, 0.1),
            xray=lambda cc: clover.draw_rumen(cc, st, t, glow=0.35 + 0.65 * ease(prog(t, INSIDE, q["help"].end))), xray_alpha=xa)
        c.restore()
        la = window(t, q["hook"].word("toughest") - 0.35, HELP0 + 0.2, 0.4, 0.3)

        def inner(cc):
            LX, LY, LR = L_H
            cc.set_source_rgba(*hexc("#e4edc4"))
            cc.paint()
            z = 1 + 0.10 * math.sin(t * 1.3)
            for i, (dx, w, lean) in enumerate(((-112, 96, 30), (100, 104, -26), (-4, 118, 6))):     # tough bundled threads
                pesto.draw_fibre(cc, st, [(LX + dx - lean, LY - LR - 30), (LX + dx + 8 * math.sin(t * 1.4 + i), LY), (LX + dx + lean, LY + LR + 30)], w * z, seed=i)
        mx, my = hm
        lens_on(c, t, L_H, cam.screen(mx + 62, my + 36), inner, la)
        label(c, "She can't do this alone", CX, 535, 1 - ease(prog(t, 1.0, 1.3)), size=58)       # the thumbnail

    tl.add(s_hook, 0.0, F0 + 0.1, trans_dur=0.3)

    # ================================================================== M. Muffin, one day old, and her mother
    M0, G0, P0 = q["milk"].start, q["grass"].start, q["pesto"].start
    COWX, CALFX = 846, 200
    MUF, CLO, DAY = q["muffin"].word("Muffin"), q["muffin"].word("Clover's"), q["muffin"].word("old")
    cam_m = keyed_cam([(F0 - 0.1, 1.55, 350, 1190), (CLO - 0.25, 1.5, 360, 1180), (CLO + 0.5, 1.12, 500, 1120), (M0 + 0.1, 1.26, 450, 1130)])

    def s_meet(c, t, ctx):
        cam = cam_m(t)
        wob = window(t, F0 - 0.1, F0 + 1.9, 0.1, 0.8)        # new legs
        low = ease(prog(t, CLO - 0.2, CLO + 0.8))
        nuz = window(t, DAY - 0.9, M0 + 0.2, 0.5, 0.1)
        c.save()
        cam.apply(c)
        paint(c, bg.meadow())
        cow(c, t, COWX, graze=0.10 + 0.26 * low + 0.05 * nuz * math.sin(t * 4), happy=0.8, look=(0.4, 0.6))
        calf(c, t, lerp(70, CALFX, prog(t, F0 - 0.1, F0 + 1.7)), left=False, ang=0.045 * wob * math.sin(t * 7), step=t * 6 if t < F0 + 1.7 else None, graze=0.05 - 0.04 * nuz, happy=1.0,
             look=(0.5, -0.3), ear=0.7 * math.sin(t * 5) * (wob + nuz))
        c.restore()
        hx, hy = cam.screen(*at(lerp(70, CALFX, prog(t, F0 - 0.1, F0 + 1.7)), GY, MS, muffin.head_pose(0.05)[:2], False))
        tag(c, "Muffin", hx, hy - 175 * cam.z * 0.62, window(t, MUF - 0.2, M0 + 0.1, 0.25, 0.05))
        kx, ky = cam.screen(*at(COWX, GY, CS, clover.head_pose(0.36)[:2]))
        tag(c, "Clover", min(kx, 780), ky - 175, window(t, CLO + 0.1, M0 + 0.1, 0.3, 0.05))
        sparkles(c, hx + 60, hy - 60, t, MUF, r=130, n=7, r0=0.5)

    tl.add(s_meet, F0 - 0.05, M0 + 0.1, transition="cut")

    # ------------------------------------------------------------------ the milk goes straight past
    RE = 1.0                                                 # head low, nose tipped up under the udder
    UX = 560
    teat = at(UX, GY, CS, (-132, -122))
    mzl = muffin.muzzle_world(0, 0, MS, 0.0, RE)
    SX, SY = teat[0] - mzl[0] + 2, teat[1] - mzl[1] - 12
    EASY = q["milk"].word("easy")
    DRINK = q["milk"].word("drinks")
    cam_k = keyed_cam([(M0 - 0.1, 1.10, 540, 1150), (DRINK + 0.3, 1.12, 520, 1160), (G0 + 0.1, 1.17, 520, 1165)])

    def s_milk(c, t, ctx):
        cam = cam_k(t)
        xa = ease(prog(t, DRINK, DRINK + 0.6))
        pull = 4 * math.sin(t * 7)
        c.save()
        cam.apply(c)
        paint(c, bg.meadow())
        cow(c, t, UX, chew=t * 5, happy=0.8)

        def belly(cc):
            muffin.draw_stomach(cc, st, t, size=0.0, hot="last", milk=0.15 + 0.8 * prog(t, DRINK + 0.2, G0))
            for i in range(5):                               # sips of milk on the way
                u = (t * 0.9 + i / 5) % 1.0
                way = [(150, -226), (104, -214), (58, -172), (40, -150)]
                k = u * 3
                a, b = way[min(2, int(k))], way[min(2, int(k)) + 1]
                cc.arc(lerp(a[0], b[0], k % 1 if k < 3 else 1), lerp(a[1], b[1], k % 1 if k < 3 else 1), 5, 0, TAU)
                cc.set_source_rgba(1, 1, 0.98, 1)
                cc.fill()
        calf(c, t, SX + pull * 0.5, SY, left=False, reach=RE, mouth=0.32 + 0.09 * math.sin(t * 7), happy=1.0, tail=t * 5, belly=belly, belly_alpha=xa,
             blink=True if math.sin(t * 1.3) > 0.2 else False, ear=0.4 * math.sin(t * 6))
        tx0, ty0 = SX + pull * 0.5 + mzl[0] - 12, SY + mzl[1] + 13
        st.line(c, [(teat[0] + 4, teat[1] - 14), (tx0 + 2, ty0)], 13, clover.UDDER.line)         # the teat, between her lips
        st.line(c, [(teat[0] + 4, teat[1] - 16), (tx0 + 2, ty0)], 8.5, clover.UDDER.base)
        c.restore()
        label(c, "milk goes straight to the last part of her stomach", CX, TOP_LABEL_Y, window(t, DRINK + 0.1, G0 + 0.1, 0.3, 0.05), size=34)

    tl.add(s_milk, M0 - 0.05, G0 + 0.1, transition="cut")

    # ------------------------------------------------------------------ grass is another matter
    TOUGH, NEEDS = q["grass"].word("tough"), q["grass"].word("needs")
    BX, BS = 600, 1.12
    cam_g = keyed_cam([(G0 - 0.1, 1.0, 540, 1130), (TOUGH, 1.04, 540, 1080), (P0 + 0.1, 1.10, 520, 1050)])
    L_G = (262, 790, 168)

    def s_grass(c, t, ctx):
        cam = cam_g(t)
        down = ease(prog(t, G0 - 0.2, G0 + 0.5)) * (1 - ease(prog(t, TOUGH + 0.1, TOUGH + 0.8)))
        g_ = lerp(0.12, 0.92, down)
        puz = ease(prog(t, TOUGH + 0.2, NEEDS))
        c.save()
        cam.apply(c)
        paint(c, bg.meadow())
        tx0, ty0 = muzzle(muffin, BX, GY, BS, 0.92)
        grass_tuft(c, tx0 - 6, GY + 14, 104, t, seed=4)
        calf(c, t, BX, s=BS, graze=g_, chew=t * 9 if t > G0 + 0.5 and puz < 0.9 else 0.0, happy=lerp(0.6, -0.8, puz), ang=0.02 * puz * math.sin(t * 2),
             look=(0.1, 0.8 - 1.2 * puz), tongue=0.55 * puz * max(0, math.sin(t * 2.4)))
        mx, my = muzzle(muffin, BX, GY, BS, g_)
        if t > G0 + 0.5:                                     # a stalk sticks out of her mouth: it won't go away
            for k, (dx, dy) in enumerate(((-58, 34), (-44, 62), (-20, 70))):
                pts = [(mx + 22, my + 12), (mx + dx * 0.5, my + 12 + dy * 0.4), (mx + dx, my + dy + 5 * math.sin(t * 9 + k))]
                st.line(c, pts, 9, hexc("#3f5f22"))
                st.line(c, pts, 5.5, hexc("#86b24e"))
        c.restore()

        def inner(cc):
            LX, LY, LR = L_G
            cc.set_source_rgba(*hexc("#e4edc4"))
            cc.paint()
            for i, (dx, w, lean) in enumerate(((-112, 96, 30), (100, 104, -26), (-4, 118, 6))):
                pesto.draw_fibre(cc, st, [(LX + dx - lean, LY - LR - 30), (LX + dx + 8 * math.sin(t * 1.4 + i), LY), (LX + dx + lean, LY + LR + 30)], w, seed=i)
        lens_on(c, t, L_G, cam.screen(mx - 24, my + 40), inner, window(t, TOUGH - 0.4, P0 + 0.1, 0.4, 0.05))
        label(c, "her stomach isn't ready for it yet", CX, TOP_LABEL_Y, window(t, TOUGH + 0.4, P0 + 0.1, 0.3, 0.05), size=40)

    tl.add(s_grass, G0 - 0.05, P0 + 0.1, transition="cut")

    # ================================================================== H. Pesto
    R0 = q["from"].start
    PES, BAC, FAV = q["pesto"].word("Pesto"), q["pesto"].word("bacterium"), q["pesto"].word("favourite")
    cam_p = keyed_cam([(P0 - 0.1, 1.0, 540, 1130), (BAC, 1.14, 520, 1090), (R0 + 0.1, 1.34, 510, 1090)])
    STALK = [(-120, 1380), (200, 1290), (560, 1240), (900, 1170), (1220, 1080)]

    def s_pesto(c, t, ctx):
        cam = cam_p(t)
        land = ease(prog(t, P0 - 0.5, PES + 0.25))
        sq = math.sin(math.pi * prog(t, PES + 0.1, PES + 0.5))
        eat = window(t, FAV - 0.5, R0 + 0.2, 0.3, 0.1)
        x = lerp(250, 420, land) + 12 * math.sin(t * 1.8) * (1 - land)
        y = lerp(560, 1124, land)
        c.save()
        cam.apply(c)
        paint(c, bg.hay_close())
        bites = [(0.30 + 0.075 * i, -1, 0.55 * back_out(prog(t, FAV - 0.3 + 0.28 * i, FAV + 0.1 + 0.28 * i))) for i in range(4)]
        pesto.draw_fibre(c, st, STALK, 190, seed=8, pal=HAY, bites=bites)
        for i in range(3):                                   # a few neighbours, quietly along for the ride
            bx, by = ((820, 1092), (915, 1066), (120, 1228))[i]
            pesto.draw_rod(c, st, bx, by + 3 * math.sin(t * 1.6 + i), 1.2, -0.2 + 0.05 * math.sin(t + i), ("#b98fb0", "#c98a74", "#8fb4d0")[i], seed=i, round_=i == 1)
        fr = back_out(prog(t, BAC + 0.1, BAC + 0.7))
        star(c, x, y + 4 * math.sin(t * 2.1), 1.45, t, ang=-0.10 * land, squash=1.2 * sq, happy=0.95, divide=fr, munch=eat * (0.5 + 0.5 * math.sin(t * 12)),
             look=(0.5 * math.sin(t * 0.9), 0.6 * eat))
        c.restore()
        sx, sy = cam.screen(x, y - 150)
        tag(c, "Pesto", sx, sy, window(t, PES - 0.2, BAC + 0.3, 0.25, 0.25))
        label(c, "a thousand in a row would make one millimetre", CX, TOP_LABEL_Y, window(t, BAC + 0.1, R0 + 0.1, 0.3, 0.05), size=36)

    tl.add(s_pesto, P0 - 0.05, R0 + 0.1, transition="cut")

    # ================================================================== M. where her kind comes from
    D0, U0 = q["days"].start, q["rumen"].start
    HAYT, GRND, TONG = q["from"].word("hay"), q["from"].word("ground"), q["from"].word("tongue")
    SWAL = q["days"].word("swallowed")
    CX2, MX2 = 815, 432
    HEAP = (70, 1432)
    cam_f = keyed_cam([(R0 - 0.1, 1.0, 540, 1130), (D0 - 0.1, 1.10, 480, 1130), (D0 + 0.8, 1.62, 340, 1220), (U0 + 0.1, 1.78, 330, 1240)])
    L_F = (246, 820, 168)
    GULP = lambda t: prog(t, SWAL + 0.05, SWAL + 0.75)

    def s_from(c, t, ctx):
        cam = cam_f(t)
        lick = ease(prog(t, TONG - 0.9, TONG - 0.2)) * (1 - ease(prog(t, D0 + 0.2, D0 + 0.9)))
        eat = ease(prog(t, R0 - 0.2, R0 + 0.5))
        sniff = window(t, GRND - 0.4, TONG - 0.4, 0.3, 0.3)
        mg = 0.62 * eat + 0.20 * sniff + 0.02 * math.sin(t * 5) - 0.30 * window(t, SWAL - 0.15, SWAL + 0.95, 0.25, 0.3)
        stroke = math.sin(t * 5.5)
        cg = 0.12 + 0.25 * lick + 0.02 * stroke * lick
        c.save()
        cam.apply(c)
        paint(c, bg.meadow())
        hay_heap(c, *HEAP, 0.96, t)
        mx, my = muzzle(muffin, MX2, GY, MS, mg)
        for i in range(16):                                  # each little dot is thousands of them: into her mouth they go
            t0 = D0 - 0.1 + 0.13 * i
            k = ease(prog(t, t0, t0 + 0.75))
            if 0 < k < 1:
                x0, y0 = HEAP[0] + 90 * math.sin(i * 2.3), HEAP[1] - 60 - 34 * math.cos(i * 1.7)
                x, y = lerp(x0, mx + 14, k), lerp(y0, my + 6, k) - 46 * math.sin(math.pi * k)
                c.arc(x, y, 6.5 * (1 - 0.4 * k), 0, TAU)
                c.set_source_rgba(*pesto.SKIN.base)
                c.fill_preserve()
                c.set_source_rgba(*pesto.SKIN.line)
                c.set_line_width(1.8)
                c.stroke()
        calf(c, t, MX2, graze=mg, chew=t * 8 if D0 < t < SWAL - 0.1 else 0.0, happy=1.0, tail=t * 3, ang=0.012 * stroke * lick, gulp=GULP(t),
             blink=True if SWAL - 0.05 < t < SWAL + 0.65 else blinking(t, 0.3, 3.1),
             tongue=0.5 * window(t, D0 - 0.2, D0 + 0.9, 0.2, 0.2))
        cow(c, t, CX2, graze=cg, tongue=lick * (0.65 + 0.35 * stroke), mouth=0.28 * lick, happy=0.9, look=(0.3, 0.7))
        c.restore()
        la = window(t, HAYT - 0.55, D0 + 0.15, 0.4, 0.3)
        tt = muzzle(clover, CX2, GY, CS, cg)
        tg = [(HEAP[0] + 30, HEAP[1] - 120), (256, GY + 26), (tt[0] + 4, tt[1] + 26)]
        k1, k2 = ease(prog(t, GRND - 0.5, GRND - 0.1)), ease(prog(t, TONG - 0.6, TONG - 0.2))
        aim = [lerp(lerp(tg[0][j], tg[1][j], k1), tg[2][j], k2) for j in (0, 1)]

        def inner(cc):
            LX, LY, LR = L_F
            for a, f in ((1.0, 0), (k1, 1), (k2, 2)):
                if a <= 0:
                    continue
                cc.push_group()
                if f == 0:
                    cc.set_source_rgba(*hexc("#f6e2ac"))
                    cc.paint()
                    pesto.draw_fibre(cc, st, [(LX - 220, LY + 60), (LX, LY + 10), (LX + 220, LY - 50)], 150, seed=8, pal=HAY)
                elif f == 1:
                    cc.set_source_rgba(*hexc("#7a5a38"))
                    cc.paint()
                    r = rng(5)
                    for _ in range(60):
                        ellipse(cc, LX + r.uniform(-1, 1) * LR, LY + r.uniform(-1, 1) * LR, r.uniform(10, 34), r.uniform(8, 24), r.uniform(0, 3))
                        cc.set_source_rgba(*hexc(r.choice(("#8f6c46", "#5d4227", "#a5835a")))[:3], 0.7)
                        cc.fill()
                else:
                    cc.set_source_rgba(*hexc("#ee97a0"))
                    cc.paint()
                    for i in range(80):                      # a cow's rough tongue
                        x, y = LX - LR + (i % 9) * 44 + 20 * ((i // 9) % 2), LY - LR + (i // 9) * 42
                        ellipse(cc, x, y, 17, 13)
                        cc.set_source_rgba(*hexc("#f8bcc0")[:3], 0.8)
                        cc.fill_preserve()
                        cc.set_source_rgba(*hexc("#c96a78")[:3], 0.6)
                        cc.set_line_width(2)
                        cc.stroke()
                helpers(cc, t, LX, LY, LR, n=2 + (f == 1), seed=f)
                cc.pop_group_to_source()
                cc.paint_with_alpha(a)
        lens_on(c, t, L_F, cam.screen(*aim), inner, la)
        label(c, "calves pick them up in several ways", CX, TOP_LABEL_Y, window(t, GRND - 0.1, D0 + 0.1, 0.3, 0.3), size=38)
        label(c, "found in calves only one day old", CX, TOP_LABEL_Y, window(t, D0 + 0.5, U0 + 0.1, 0.3, 0.05), size=40)

    tl.add(s_from, R0 - 0.05, U0 + 0.1, transition="cut")

    # ------------------------------------------------------------------ into the rumen
    W0 = q["perfect"].start
    SET, RUM = q["rumen"].word("settle"), q["rumen"].word("rumen")
    VX, VS = 620, 1.4
    rum = at(VX, GY, VS, (-34, -196))
    cam_v = keyed_cam([(U0 - 0.1, 1.0, 540, 1130), (RUM - 0.1, 1.15, 560, 1140), (q["rumen"].end, 1.22, 570, 1140), (W0 + 0.1, 2.6, rum[0], rum[1] + 20)])

    def s_rumen(c, t, ctx):
        cam = cam_v(t)
        c.save()
        cam.apply(c)
        paint(c, bg.meadow())

        def belly(cc):
            muffin.draw_stomach(cc, st, t, size=0.0, glow=ease(prog(t, SET, RUM)))
            for i in range(12):
                t0 = U0 - 0.2 + 0.11 * i
                k = ease(prog(t, t0, t0 + 0.9))
                if 0 < k < 1:
                    way = [(150, -226), (104, -214), (32, -196), (-30 - 16 * math.sin(i * 2), -196 + 10 * math.cos(i * 3))]
                    u = k * 3
                    j = min(2, int(u))
                    cc.arc(lerp(way[j][0], way[j + 1][0], u - j), lerp(way[j][1], way[j + 1][1], u - j), 3.6, 0, TAU)
                    cc.set_source_rgba(*pesto.SKIN.base)
                    cc.fill_preserve()
                    cc.set_source_rgba(*pesto.SKIN.line)
                    cc.set_line_width(1)
                    cc.stroke()
        calf(c, t, VX, s=VS, graze=0.1, happy=1.0, belly=belly, belly_alpha=ease(prog(t, U0 - 0.2, U0 + 0.3)), look=(-0.2, 0.5))
        c.restore()
        label(c, "one stomach, four chambers", CX, TOP_LABEL_Y, window(t, U0 + 0.2, W0 + 0.1, 0.3, 0.05), size=42)

    tl.add(s_rumen, U0 - 0.05, W0 + 0.1, transition="cut")

    # ================================================================== R. Pesto's new home
    I0 = q["first"].start
    WARM, DARK, AIR = q["perfect"].word("warm"), q["perfect"].word("dark"), q["perfect"].word("air")
    PERF = q["perfect"].word("perfect")
    cam_w = keyed_cam([(W0 - 0.1, 1.0, 540, 1130), (AIR, 1.12, 540, 1120), (I0 + 0.1, 1.42, 500, 1070)])

    def crowd(c, t, n=10, seed=2, a=1.0, yr=(640, 1440)):
        r = rng(170 + seed)
        for i in range(n):
            x0, y0 = r.uniform(60, 1020), r.uniform(*yr)
            x, y = drift(t + i * 1.7, x0, y0, 22, 16, 0.6)
            if abs(x - 470) < 200 and abs(y - 1030) < 150:
                continue
            col = ("#b98fb0", "#8fb4d0", "#c98a74", "#9fbf8a")[i % 4]
            pesto.draw_rod(c, st, x, y, r.uniform(1.2, 1.7), r.uniform(0, 3) + 0.1 * math.sin(t + i), col, seed=i, alpha=a, round_=i % 3 == 0)

    def s_home(c, t, ctx):
        cam = cam_w(t)
        dim = 0.50 * ease(prog(t, DARK - 0.2, DARK + 0.3)) * (1 - 0.75 * ease(prog(t, PERF - 0.3, PERF + 0.2)))
        c.save()
        cam.apply(c)
        paint(c, bg.rumen())
        bg.motes(c, t, n=30, y0=420, y1=1500, seed=9, col=(1, 0.92, 0.65), a=0.5)
        crowd(c, t, 9, 2, 0.9)
        x, y = drift(t, lerp(420, 400, prog(t, W0, I0)), lerp(820, 1030, ease(prog(t, W0 - 0.3, AIR))), 16, 12, 1.1)
        if dim > 0:
            g = cairo.RadialGradient(x + 40, y, 120, x + 40, y, 900)
            g.add_color_stop_rgba(0, 0.08, 0.05, 0.02, 0.25 * dim)
            g.add_color_stop_rgba(1, 0.08, 0.05, 0.02, 1.5 * dim)
            c.set_source(g)
            c.paint()
        happy = ease(prog(t, PERF - 0.2, PERF + 0.2))
        star(c, x, y, 1.45 + 0.08 * happy, t, friends=1, divide=0.0, ang=0.10 * math.sin(t * 0.9), happy=lerp(0.6, 1.0, happy),
             squash=0.9 * math.sin(math.pi * prog(t, PERF - 0.05, PERF + 0.4)), look=(0.8 * math.sin(t * 1.5) * (1 - happy), -0.4 * (1 - happy)))
        c.restore()
        sx, sy = cam.screen(x + 60, y)
        sparkles(c, sx, sy, t, PERF, r=240, n=10, r0=0.5)
        label(c, "about 39 degrees Celsius", CX, TOP_LABEL_Y, window(t, WARM - 0.1, AIR + 0.3, 0.3, 0.3), size=42)

    tl.add(s_home, W0 - 0.05, I0 + 0.1, transition="cut")

    # ================================================================== M. a few weeks later
    C0 = q["cling"].start
    EATG = q["first"].word("eating")
    NX, NS = 620, 1.3
    cam_i = keyed_cam([(I0 - 0.1, 1.0, 540, 1130), (C0 + 0.1, 1.10, 540, 1150)])

    def s_first(c, t, ctx):
        cam = cam_i(t)
        down = ease(prog(t, I0 + 0.1, EATG - 0.2))
        tug = window(t, EATG - 0.1, C0 + 0.1, 0.2, 0.1)
        g_ = lerp(0.15, 0.86 - 0.07 * max(0, math.sin(t * 4.2)) * tug, down)
        c.save()
        cam.apply(c)
        paint(c, bg.meadow())
        cow(c, t, 820, 1000, 0.34, graze=0.9, chew=t * 5)    # her mother, farther off
        tx0, ty0 = muzzle(muffin, NX, GY, NS, 0.88)
        calf(c, t, NX, s=NS, graze=g_, chew=t * 9 * (down > 0.8), happy=1.0, grown=0.6, look=(0.1, 0.8))
        grass_tuft(c, tx0 - 4, GY + 26, 84, t, n=12, seed=6)
        mx, my = muzzle(muffin, NX, GY, NS, g_)
        for i in range(8):                                   # bits fly as she pulls
            k = prog((t * 1.5 + i / 8) % 1.0, 0, 1)
            if tug > 0.3:
                a = -2.6 + 0.28 * i
                c.arc(mx + math.cos(a) * 90 * k, my + math.sin(a) * 60 * k + 70 * k * k, 5 * (1 - k), 0, TAU)
                c.set_source_rgba(*hexc("#86b24e")[:3], 1 - k)
                c.fill()
        c.restore()
        label(c, "she still drinks milk too", CX, TOP_LABEL_Y, window(t, I0 + 0.5, C0 + 0.1, 0.3, 0.05), size=42)

    tl.add(s_first, I0 - 0.05, C0 + 0.1, transition="cut")

    # ================================================================== R. at work
    E0, A0, N0 = q["eats"].start, q["acid"].start, q["energy"].start
    CLING, CUTS, SUG = q["cling"].word("clings"), q["cling"].word("cuts"), q["cling"].word("sugar")
    EATS = q["eats"].word("eats")
    BLADE = [(-140, 1330), (180, 1250), (520, 1215), (880, 1150), (1230, 1020)]
    cam_c = keyed_cam([(C0 - 0.1, 1.0, 540, 1130), (CLING, 1.1, 520, 1120), (E0, 1.36, 480, 1090), (A0 + 0.1, 1.42, 470, 1080)])

    def chain_spot(t):
        k = ease(prog(t, C0 - 0.5, CLING + 0.1))
        return lerp(330, 392, k) + 8 * math.sin(t * 1.6) * (1 - k), lerp(690, 1088, k)

    def s_work(c, t, ctx):
        cam = cam_c(t)
        fall = ease(prog(t, C0 - 0.6, C0 + 0.5))             # the mouthful arrives
        cut = ease(prog(t, CUTS - 0.1, SUG + 0.3))
        c.save()
        cam.apply(c)
        paint(c, bg.rumen())
        bg.motes(c, t, n=30, y0=420, y1=1500, seed=9, col=(1, 0.92, 0.65), a=0.5)
        crowd(c, t, 8, 3, 0.8, (600, 860))
        dy = -260 * (1 - fall)
        for i, (x0, y0, a, w) in enumerate(((170, 760, 0.5, 60), (900, 700, -0.4, 70))):     # more of the mouthful behind
            x, y = drift(t + i * 2, x0, y0 + dy, 14, 18, 0.7)
            pesto.draw_fibre(c, st, [(x - 130, y - 130 * a), (x, y), (x + 130, y + 130 * a)], w, seed=20 + i, alpha=0.6)
        bites = [(0.27 + 0.052 * i, -1, 0.62 * back_out(prog(t, CUTS - 0.1 + 0.2 * i, CUTS + 0.2 + 0.2 * i))) for i in range(7)]
        pesto.draw_fibre(c, st, [(x, y + dy) for x, y in BLADE], 200, seed=12, bites=bites)
        x, y = chain_spot(t)
        for i, (bx, by, col, rd) in enumerate(((770, 1060, "#b98fb0", False), (880, 1030, "#c98a74", True), (940, 1010, "#c98a74", True))):
            pesto.draw_rod(c, st, bx, by + dy + 3 * math.sin(t * 3 + i), 1.6, -0.25, col, seed=i, round_=rd)
        sq = math.sin(math.pi * prog(t, CLING - 0.1, CLING + 0.3))
        chew = window(t, CUTS - 0.1, SUG, 0.15, 0.2) + window(t, EATS - 0.5, A0 + 0.1, 0.2, 0.1)
        star(c, x, y, 1.45, t, friends=2, ang=-0.16, squash=1.3 * sq, happy=1.0, munch=clamp(chew, 0, 1) * (0.5 + 0.5 * math.sin(t * 13)),
             look=(0.3, 0.8 if t < SUG else -0.6))
        for i in range(8):                                   # sugar comes loose, and goes straight into her and her chain
            t0 = CUTS + 0.14 * i
            k = back_out(prog(t, t0, t0 + 0.4))
            go = ease(prog(t, E0 + 0.14 * i, E0 + 0.55 + 0.14 * i))
            if k > 0 and go < 1:
                hx, hy = 290 + 74 * i, 905 - 56 * (i % 2) + 8 * math.sin(t * 2 + i)
                sx, sy = lerp(330 + 60 * i, hx, k), lerp(1150, hy, k)
                ex, ey = x + (0, 150, 290)[i % 3], y - (0, 26, 50)[i % 3] + 20
                sg, an = 1.5 * min(1, k) * (1 - 0.5 * go), 0.8 * math.sin(t * 0.8 + i)
                for m in (-1, 1):                            # two joined rings: the double sugar these bacteria take up
                    pesto.draw_sugar(c, lerp(sx, ex, go) + m * 12.2 * sg * math.cos(an), lerp(sy, ey, go) + m * 12.2 * sg * math.sin(an), sg, an)
        c.restore()
        label(c, "other bacteria and fungi help too", CX, TOP_LABEL_Y, window(t, CUTS - 0.2, A0 + 0.1, 0.3, 0.05), size=40)

    tl.add(s_work, C0 - 0.05, A0 + 0.1, transition="cut")

    # ------------------------------------------------------------------ what she leaves behind
    ACI, FEED = q["acid"].word("acids"), q["acid"].word("feed")
    cam_a = keyed_cam([(A0 - 0.1, 1.30, 470, 1000), (FEED, 1.0, 540, 1130), (N0 + 0.1, 1.08, 540, 1160)])

    def s_acid(c, t, ctx):
        cam = cam_a(t)
        c.save()
        cam.apply(c)
        paint(c, bg.rumen())
        soak = ease(prog(t, FEED - 0.6, N0))
        if soak > 0:                                         # the wall takes it in and glows
            g = cairo.LinearGradient(0, 1380, 0, 1900)
            g.add_color_stop_rgba(0, *ACID[:3], 0)
            g.add_color_stop_rgba(0.35, *ACID[:3], 0.55 * soak)
            g.add_color_stop_rgba(1, 1, 0.8, 0.4, 0.7 * soak)
            c.set_source(g)
            c.paint()
        bg.motes(c, t, n=30, y0=420, y1=1500, seed=9, col=(1, 0.92, 0.65), a=0.5)
        chains = ((400, 900, 1.35, 2, True), (800, 790, 0.8, 1, False), (170, 800, 0.7, 2, False))
        pesto.draw_fibre(c, st, [(x, y - 190) for x, y in BLADE], 150, seed=12, bites=[(0.27 + 0.052 * i, -1, 0.62) for i in range(7)])
        for x0, y0, s, fr, face in chains:
            x, y = drift(t + x0, x0, y0, 10, 8, 1.1)
            star(c, x, y, s, t, friends=fr, face=face, ang=-0.12, happy=0.9, look=(0.2, 0.9))
        r = rng(61)
        for i in range(34):
            sx, sy, ss, fr, _ = chains[(0, 0, 1, 0, 2)[i % 5]]
            t0 = A0 + 0.2 + 0.085 * i
            k = prog(t, t0, t0 + 1.7)
            if 0 < k < 1:
                x = sx + r.uniform(-30, 210 * ss) + 26 * math.sin(t * 2.2 + i)
                y = lerp(sy + 60 * ss, 1580, k ** 1.2)
                pesto.draw_acid(c, x, y, 1.75 * min(1, k * 6), alpha=1 - prog(k, 0.86, 1.0))
            else:
                r.uniform(0, 1)
        c.restore()
        label(c, "they soak in through the rumen's wall", CX, TOP_LABEL_Y, window(t, ACI + 0.1, N0 + 0.1, 0.3, 0.05), size=40)

    tl.add(s_acid, A0 - 0.05, N0 + 0.1, transition="cut")

    # ================================================================== M. energy
    K0 = q["grow"].start
    GIVE, ENER = q["energy"].word("give"), q["energy"].word("energy")
    cam_n = keyed_cam([(N0 - 0.1, 1.06, 540, 1130), (K0 + 0.1, 1.16, 540, 1150)])

    def s_energy(c, t, ctx):
        cam = cam_n(t)
        k = prog(t, N0 - 0.1, K0 + 0.1)
        x = lerp(820, 470, ease(k))
        hop = abs(math.sin((t - N0) * 5.2))
        y = GY - 66 * hop
        glow = ease(prog(t, N0 - 0.1, GIVE + 0.2))
        c.save()
        cam.apply(c)
        paint(c, bg.meadow())
        st.shadow(c, x, GY + 4, 170 * (1 - 0.3 * hop), 16, 0.2)
        a = 0.07 * math.cos((t - N0) * 5.2)
        calf(c, t, x, y, 1.2, ang=a, step=t * 9, graze=0.0, happy=1.0, tail=t * 6, shadow=False, grown=0.6, ear=math.sin(t * 9),
             belly=lambda cc: muffin.draw_stomach(cc, st, t, size=0.5, glow=1.0), belly_alpha=0.95 * glow)
        for i in range(14):                                  # warmth streams out of the rumen into the rest of her
            u = (t * 0.9 + i / 14) % 1.0
            aa = i * 2.4
            px, py = at(x, y, 1.2, (-20 + math.cos(aa) * 190 * u, -180 + math.sin(aa) * 120 * u))
            c.arc(px, py, 13 * (1 - u) + 4, 0, TAU)
            c.set_source_rgba(*hexc("#ffc45a")[:3], 0.9 * glow * (1 - u))
            c.fill()
        c.restore()
        sx, sy = cam.screen(x - 120, y - 330)
        sparkles(c, sx, sy, t, ENER - 0.1, r=200, n=9, r0=0.5)

    tl.add(s_energy, N0 - 0.05, K0 + 0.1, transition="cut")

    # ------------------------------------------------------------------ the rumen grows with her
    B0 = q["billions"].start
    ONE, HUND, LIT = q["grow"].word("One"), q["grow"].word("hundred"), q["grow"].word("litres")
    GX = 610
    SWAP = ONE + 0.12
    cam_o = keyed_cam([(K0 - 0.1, 1.42, 620, 1190), (ONE - 0.55, 1.34, 606, 1175), (ONE + 0.25, 1.06, 540, 1135), (ONE + 0.9, 1.0, 540, 1130), (B0 + 0.1, 1.06, 540, 1150)])

    def bucket(c, x, y, k):
        """A 10-litre pail, 28 cm tall at Clover's scale."""
        if k <= 0:
            return
        c.save()
        c.translate(x, y)
        c.scale(k, k)
        pal = Palette("#7fa6b8", "#c4dde6", "#527686", "#2c4651")

        def pail(cc):
            cc.move_to(-34, -74)
            cc.line_to(34, -74)
            cc.line_to(26, 0)
            cc.line_to(-26, 0)
            cc.close_path()
        c.arc(0, -74, 34, math.pi, TAU)
        c.set_source_rgba(*pal.line)
        c.set_line_width(3.5)
        c.stroke()
        pail(c)
        c.set_source_rgba(*pal.base)
        c.fill()
        st.part(c, pail, pal, 0, -38, 40, seed=163)
        ellipse(c, 0, -74, 34, 8)
        c.set_source_rgba(*hexc("#8a7234"))
        c.fill_preserve()
        c.set_source_rgba(*pal.line)
        c.set_line_width(3)
        c.stroke()
        c.restore()

    def s_grow(c, t, ctx):
        cam = cam_o(t)
        k = ease(prog(t, q["grow"].word("grow") - 0.6, ONE - 0.1))
        g = lerp(0.5, 1.0, k)
        c.save()
        cam.apply(c)
        paint(c, bg.meadow())
        if t < SWAP:                                         # she crouches, and one frame later she is a grown cow
            calf(c, t, GX + 20, s=lerp(1.0, 1.12, k) * (1 - 0.10 * ease(prog(t, SWAP - 0.25, SWAP))), grown=lerp(0.6, 1.0, k), happy=1.0, graze=0.05, belly=lambda cc: muffin.draw_stomach(cc, st, t, size=g, glow=1.0),
                 belly_alpha=1.0, chew=t * 6)
        else:
            cow(c, t, GX, s=lerp(0.80, 1.06, back_out(prog(t, SWAP, SWAP + 0.5))), eartag=False, curl=True, chew=t * 5, happy=0.8, xray=lambda cc: clover.draw_rumen(cc, st, t, glow=0.8), xray_alpha=1.0)
        for i in range(10):
            t0 = HUND - 0.75 + 0.11 * i
            bucket(c, 135 + 90 * i, 1500 + 6 * (i % 2), back_out(prog(t, t0, t0 + 0.3)))
        c.restore()
        hx, hy = cam.screen(*at(GX, GY, 1.06, clover.head_pose(0.0)[:2]))
        sparkles(c, hx + 160, hy + 120, t, SWAP, r=330, n=14, r0=0.5)
        tag(c, "Muffin, all grown up", max(hx, 330), hy - 170, window(t, SWAP + 0.1, B0 + 0.1, 0.25, 0.05))
        label(c, "ten of these buckets, and then some", CX, TOP_LABEL_Y, window(t, HUND - 0.7, B0 + 0.1, 0.3, 0.05), size=40)

    tl.add(s_grow, K0 - 0.05, B0 + 0.1, transition="cut")

    # ================================================================== S. a spoonful
    Z0 = q["end"].start
    BIL = q["billions"].word("billions")
    cam_s = keyed_cam([(B0 - 0.1, 1.0, 540, 1130), (Z0 + 0.1, 1.24, 520, 1180)])
    SP = (500, 1330)

    def s_spoon(c, t, ctx):
        cam = cam_s(t)
        L = (540, 900 + 8 * math.sin(t * 1.1), lerp(236, 300, ease(prog(t, B0 - 0.2, Z0 - 0.3))))
        bob = 5 * math.sin(t * 1.4)
        steel = Palette("#c3ccd2", "#f4f8fa", "#8a969e", "#4a555c")
        c.save()
        cam.apply(c)
        paint(c, bg.bokeh())

        def handle(cc):
            smooth_path(cc, [(SP[0] + 120, SP[1] - 10 + bob), (SP[0] + 230, SP[1] - 40 + bob), (1150, 1130 + bob), (1160, 1180 + bob), (SP[0] + 250, SP[1] + 8 + bob),
                             (SP[0] + 130, SP[1] + 30 + bob)], closed=True)
        handle(c)
        c.set_source_rgba(*steel.base)
        c.fill()
        st.part(c, handle, steel, 800, 1250, 260, seed=164)
        bowl = lambda cc: ellipse(cc, SP[0], SP[1] + 22 + bob, 190, 74)
        bowl(c)
        c.set_source_rgba(*steel.base)
        c.fill()
        st.part(c, bowl, steel, SP[0], SP[1] + 20, 180, seed=165)
        ellipse(c, SP[0], SP[1] + bob, 172, 46)
        c.set_source_rgba(*hexc("#8f7a38"))
        c.fill_preserve()
        c.set_source_rgba(*steel.line)
        c.set_line_width(3)
        c.stroke()
        r = rng(8)
        for i in range(22):                                  # bits of grass in the soup
            a, d = r.uniform(0, TAU), math.sqrt(r.random()) * 0.85
            x, y, aa = SP[0] + 165 * d * math.cos(a), SP[1] + bob + 42 * d * math.sin(a) + 2 * math.sin(t * 2 + i), r.uniform(-0.5, 0.5)
            st.line(c, [(x - 12, y - 6 * aa), (x + 12, y + 6 * aa)], 5, hexc(("#b9c46c", "#6d7f30", "#d8c880")[i % 3]))
        c.restore()

        def inner(cc):
            LX, LY, LR = L
            g = cairo.RadialGradient(LX, LY, 20, LX, LY, LR)
            g.add_color_stop_rgba(0, *hexc("#d9bd6c"))
            g.add_color_stop_rgba(1, *hexc("#8d7030"))
            cc.set_source(g)
            cc.paint()
            rr = rng(44)
            n = int(8 + 32 * ease(prog(t, B0 - 0.2, BIL + 0.6)))
            for i in range(40):
                x0, y0 = LX + rr.uniform(-1, 1) * LR, LY + rr.uniform(-1, 1) * LR
                s, a, kd = rr.uniform(0.42, 0.62), rr.uniform(0, 3), rr.randrange(5)
                if i >= n or (kd == 0 and -150 < x0 - LX < 290 and abs(y0 - LY) < 125):      # room around Pesto and her chain
                    continue
                x, y = drift(t + i * 1.3, x0, y0, 12, 10, 1.3)
                if kd == 0:
                    pesto.draw(cc, st, x, y, 0.72 + 0.2 * (s - 0.42), ang=a, face=False, friends=1, phase=t + i)
                else:
                    pesto.draw_rod(cc, st, x, y, s * 1.9, a + 0.2 * math.sin(t + i), ("#b98fb0", "#8fb4d0", "#c98a74", "#9fbf8a")[kd - 1], seed=i, round_=i % 2 == 0)
            star(cc, LX - 30 + 8 * math.sin(t * 1.3), LY + 10 + 6 * math.sin(t * 1.9), 0.86, t, friends=2, happy=1.0, ang=-0.1)
        lens_on(c, t, L, cam.screen(SP[0] + 10, SP[1] + bob), inner, ease(prog(t, B0 - 0.25, B0 + 0.2)))
        label(c, "more of them than people on Earth", CX, TOP_LABEL_Y, window(t, BIL + 0.1, Z0 + 0.1, 0.3, 0.05), size=40)

    tl.add(s_spoon, B0 - 0.05, Z0 + 0.1, transition="cut")

    # ================================================================== M. they feed her back
    K1 = q["back"].start
    EATC, ELSE = q["end"].word("eats"), q["end"].word("else")
    BACK = q["back"].word("back")
    Y1 = q["back"].end + 1.2
    QX = 570
    ru = at(QX, GY - 20, 1.04, clover.RUMEN)
    cam_z = keyed_cam([(Z0 - 0.1, 1.0, 540, 1130), (K1 - 0.1, 1.06, 545, 1130), (Y1 + 0.2, 1.04, 540, 1130)])

    def s_back(c, t, ctx):
        cam = cam_z(t)
        up = ease(prog(t, ELSE - 0.9, K1 + 0.1))
        g_ = lerp(0.96 - 0.05 * max(0, math.sin(t * 4)), 0.10, up)
        fed = ease(prog(t, ELSE - 0.3, ELSE + 0.5))
        back = ease(prog(t, K1 - 0.05, BACK + 0.4))
        c.save()
        cam.apply(c)
        paint(c, bg.meadow())
        swallow = prog(t, EATC + 0.2, ELSE)
        gx, gy_ = muzzle(clover, QX, GY - 20, 1.04, 0.96)
        grass_tuft(c, gx - 4, GY + 6, 96, t, n=11, seed=7)

        def xr(cc):
            clover.draw_rumen(cc, st, t, glow=0.25 + 0.75 * fed)
            for i in range(9):                               # mouthfuls on their way down to them
                k = prog(swallow * 1.8 - 0.1 * i, 0, 0.8)
                if 0 < k < 1:
                    way = [(250, -360), (196, -338), (130, -322), (40 - 14 * i, -300)]
                    u = k * 3
                    j = min(2, int(u))
                    x, y = lerp(way[j][0], way[j + 1][0], u - j), lerp(way[j][1], way[j + 1][1], u - j)
                    st.line(cc, [(x - 11, y - 3), (x + 11, y + 3)], 8, hexc("#5f8f36"))
        cow(c, t, QX, GY - 20, 1.04, graze=g_, chew=t * 6, grass=0.8 * (1 - up), happy=lerp(0.6, 1.0, back), xray=xr, xray_alpha=ease(prog(t, EATC - 0.3, EATC + 0.3)))
        for i in range(30):                                  # the warmth goes out to every part of her
            u = (t * 0.75 + i / 30) % 1.0
            aa = i * 2.4
            px, py = ru[0] + math.cos(aa) * 330 * u, ru[1] + math.sin(aa) * 190 * u
            c.arc(px, py, 9 * (1 - u) + 2, 0, TAU)
            c.set_source_rgba(*hexc("#ffc45a")[:3], 0.95 * back * (1 - u))
            c.fill()
        calf(c, t, 812, GY + 5, 0.82, graze=lerp(0.58, 0.0, ease(prog(t, K1 - 0.5, K1 + 0.3))), chew=t * 8 * (t < K1 + 0.4), happy=1.0, grown=0.8, look=(-0.2, -0.4 * up))
        c.restore()
        hx, hy = cam.screen(*at(QX, GY - 20, 1.04, clover.head_pose(0.1)[:2]))
        sparkles(c, hx - 20, hy - 40, t, BACK + 0.1, r=230, n=10, r0=0.5)

    tl.add(s_back, Z0 - 0.05, Y1 + 0.2, transition="cut")

    # ================================================================== end card
    def s_end(c, t, ctx):
        card(c)
        ta = ease(prog(t, Y1 + 0.1, Y1 + 0.5))
        calf(c, t, 290, 750, 1.12, left=False, graze=0.06 + 0.03 * math.sin(t * 1.1), happy=1.0, tongue=0.7 * max(0, math.sin(t * 2.2)))
        star(c, 700 + 8 * math.sin(t * 1.2), 600 + 10 * math.sin(t * 1.9), 1.0, t, friends=2, happy=1.0, ang=-0.08 + 0.05 * math.sin(t))
        sub = hexc("#8a5a3a")
        tx.center(c, "Ruminococcus flavefaciens", CX, 850, 62, INK, alpha=ta, italic=True)
        tx.center(c, "a bacterium that breaks down grass", CX, 908, 38, sub, alpha=ta * 0.9, italic=True)
        tx.center(c, "lives in the rumen of cattle", CX, 970, 34, sub, alpha=ta * 0.9, italic=True)
        brand_plate(c, CX, 1160, ease(prog(t, Y1 + 0.2, Y1 + 0.7)))
        c.restore()

    tl.add(s_end, Y1, DUR + 0.1, transition="cut")

    # ================================================================== audio
    moods = [(0.0, "playful"), (HELP0, "mystery"), (F0, "cozy"), (G0, "playful"), (P0, "curious"), (R0, "cozy"), (U0, "wonder"), (W0, "quiet"),
             (I0, "playful"), (C0, "curious"), (A0, "wonder"), (N0, "playful"), (K0, "curious"), (B0, "wonder"), (Z0, "finale")]
    make_audio = episode_audio(DUR, Q, SCRIPT, SFX, track, moods)
    return tl, ctx, make_audio, Q


LOOK = ["teaser", "toughest", "inside", "muffin", "clover", "milk", "grass", "tough", "pesto", "favourite", "hay", "ground", "tongue", "swallowed",
        "rumen", "dark", "perfect", "first", "cling", "sugar", "eats", "acid", "energy", "grow", "litres", "billions", "else", "back", "end"]


def look_times(Q):
    q = Q
    return dict(zip(LOOK, [
        0.0, q["hook"].end, q["help"].end, q["muffin"].word("Muffin") + 0.2, q["muffin"].end, q["milk"].end, q["grass"].word("grass") + 0.3, q["grass"].end,
        q["pesto"].word("bacterium"), q["pesto"].end, q["from"].word("hay") + 0.2, q["from"].word("ground") + 0.2, q["from"].end, q["days"].word("swallowed"),
        q["rumen"].end - 0.2, q["perfect"].word("dark") + 0.4, q["perfect"].end, q["first"].end, q["cling"].word("clings") + 0.2, q["cling"].end, q["eats"].end,
        q["acid"].end, q["energy"].end, q["grow"].word("grow") + 0.5, q["grow"].end, q["billions"].end, q["end"].end, q["back"].end + 0.4, q["back"].end + 3.4]))


def key_times(Q):
    return list(look_times(Q).values())


def main():
    """`python -m episodes.<pkg>.episode stills|look|render|captions|check` — same as `python -m engine.ep <cmd> <ep>`."""
    from engine.ep import episode_main
    episode_main(__file__)


if __name__ == "__main__":
    main()
