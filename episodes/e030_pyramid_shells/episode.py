"""Episode 030 — Pancake and Penny: what the pyramids are made of.

Places:
  Z  the unbroken zoom (giza.Zoom): the whole pyramid -> one block -> the stone -> Penny's shell, and back at the end
  G  Giza, always with the same horizon: today (Pancake), empty under the sea, the rock ledge, the building site, the traveller, the Sphinx
  S  the sea floor near Penny (sea.close, true size: 1 cm = sea.CM), and soft deep water for the close-up of her growing
  P  the pile that becomes stone: the SAME shells as in the zoom (stone.field), Penny's always in the middle
  C  parchment cards (the body and Penny; lunch)
Scientific names are on the end card only.
Run:
    .venv/Scripts/python -m engine.ep look e030
"""
import math
import os

import cairo

from characters import pancake, penny
from engine import backgrounds as bg
from engine import style as styles
from engine import text as tx
from engine.core import TAU, W, back_out, clamp, ease, ease_in, hexc, lerp, mix, prog, rng, window
from engine.kit import blinking, brand_plate, card, episode_audio, framed, keyed_cam, lens, lens_on, paint
from engine.scene import UI_CREAM, Timeline, label, soft_bubble, sparkles, tag
from engine.voice import narrate
from episodes.e030_pyramid_shells import giza, people, props, sea, stone
from episodes.e030_pyramid_shells.giza import GROUND, HZ
from episodes.e030_pyramid_shells.script import SCRIPT, SFX

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = "030-what-the-pyramids-are-made-of"
INK = hexc("#3a2a1a")
CX = 540
TOP_LABEL_Y = 530                                 # scene y of the labels at the top (screen 360, clear of the badge)


def build(style_name):
    st = styles.get(style_name)
    track, Q, caps, end = narrate(SCRIPT, os.path.join(HERE, "voice_cache"), t0=1.30)
    DUR = end + 4.7
    tl = Timeline(DUR, captions=caps)
    ctx = {"style": st, "vignette": bg.vignette(), "watermark": True, "fade_in": 0.0}
    q = Q
    zoom = giza.Zoom(st)
    TX, TY = zoom.T

    # ------------------------------------------------------------------ the actors
    def camel(c, t, x, y, s, **kw):
        kw.setdefault("blink", blinking(t, 0.5, 3.4))
        kw.setdefault("breathe", math.sin(t * 1.5))
        kw.setdefault("tail", t * 1.7)
        kw.setdefault("swish", 0.25 + 0.2 * math.sin(t * 0.7))
        kw.setdefault("ear", 0.5 * math.sin(t * 2.1) * max(0, math.sin(t * 0.8)))
        kw.setdefault("ear2", 0.5 * math.sin(t * 1.7 + 1) * max(0, math.sin(t * 0.6 + 2)))
        kw.setdefault("sway", t)
        kw.setdefault("chew", t * 1.15)
        pancake.draw(c, st, x, y, s, **kw)

    def pen(c, t, x, y, s, **kw):
        kw.setdefault("blink", blinking(t, 1.1, 2.9))
        kw.setdefault("look", (0.35 * math.sin(t * 0.9), 0.25 * math.sin(t * 0.7 + 1)))
        penny.draw(c, st, x, y, s, t=t, **kw)

    def layer(c, surf, a=1.0):
        if a > 0:
            c.set_source_surface(surf, 0, 0)
            c.paint_with_alpha(a)

    # ================================================================== Z. the hook: from the whole pyramid into the stone
    P0 = q["pancake"].start - 0.42
    ZA, ZB = 0.80, P0 - 0.30
    Z_END = math.log(zoom.z_for(1.30))

    def s_hook(c, t, ctx):
        k = ease(prog(t, ZA, ZB))
        z = math.exp(Z_END * k + 0.10 * prog(t, 0, P0))
        zoom.draw(c, z, lerp(TX, CX, k), lerp(TY, 1080, k))
        a = 1 - ease(prog(t, 0.50, 0.95))
        if a > 0:
            def inner(cc):
                stone.patch(cc, st, CX, 985, 0.66 + 0.10 * t, 420, 420, 1.2)
            lens_on(c, t, (CX, 985, 168), (TX, TY), inner, a)
        label(c, "What the pyramids are made of", CX, TOP_LABEL_Y + 8, 1 - ease(prog(t, 0.85, 1.15)), size=52)       # the thumbnail

    tl.add(s_hook, 0.0, P0 + 0.05)

    # ================================================================== G. Pancake, and the sea that was here
    N0 = q["penny"].start - 0.84
    PS = 0.72
    STOP = q["pancake"].word("standing") + 0.10
    PX, DIST = CX - 160 * PS, 830.0
    SEA_IN = q["pancake"].word("old") - 0.12            # first she looks at us, then the sea comes back
    BACK = q["sea"].word("fifty")                       # time runs back: camel and pyramid fade out of the picture
    FULL = q["sea"].word("desert")
    cam_g = keyed_cam([(P0, 1.0, CX, 1130), (q["sea"].word("under") - 0.05, 1.0, CX, 1130), (N0 + 0.25, 2.5, CX, 1330)])
    GHOSTS = [(-60, 740, 118, 0.95, 0), (1180, 660, -96, 0.80, 1), (-340, 860, 104, 0.72, 2), (1420, 780, -84, 0.62, 0)]

    def s_desert(c, t, ctx):
        c.save()
        cam_g(t).apply(c)
        paint(c, giza.empty(st))
        here = 1 - ease(prog(t, BACK, BACK + 1.05))
        layer(c, giza.pyramid_layer(st), here)
        idea = ease(prog(t, SEA_IN, SEA_IN + 1.1))
        real = ease(prog(t, BACK + 0.3, FULL + 0.5))
        rise = ease(prog(t, SEA_IN, SEA_IN + 1.25))
        wy = lerp(1560, 545, rise)
        if here > 0:
            u = prog(t, P0 - 0.1, STOP)
            d = DIST * (u + 0.16 * u * (1 - u))
            at_us = window(t, STOP + 0.15, SEA_IN + 0.55, 0.45, 0.45)
            up = ease(prog(t, SEA_IN + 0.45, SEA_IN + 1.1))
            camel(c, t, PX - DIST + d, GROUND, PS, phase=(d - DIST) / (pancake.STRIDE * PS), settle=prog(t, STOP - 0.25, STOP + 0.5), turn=0.92 * at_us, nod=-0.30 * up,
                  look=(0.5 * up, -0.7 * up), happy=0.6 + 0.4 * up, alpha=here)
        if real > 0:
            for i, (x, y, h) in enumerate(((150, 1270, 74), (330, 1240, 46), (905, 1262, 80), (720, 1236, 42), (985, 1400, 130), (70, 1440, 150), (560, 1228, 34))):
                sea.grass(c, t, x, y, 7, h * real, 60 + i, w=max(4, h * 0.07), a=real)
        a = lerp(0.40 * idea, 0.80, real)
        sea.over(c, t, wy, a)
        for i, (x0, y, v, s, p) in enumerate(GHOSTS):
            tt = t - SEA_IN - 0.35
            if tt < 0:
                continue
            x = (x0 + v * tt * 1.25 + 400) % 1900 - 400
            al = ease(prog(t, SEA_IN + 0.5, SEA_IN + 1.1))
            yy = y + 14 * math.sin(t * 1.1 + i * 2)
            sea.fish(c, st, x, yy, s, t + i, p, left=v < 0, ghost=True, alpha=al * (1 - real))
            sea.fish(c, st, x, yy, s, t + i, p, left=v < 0, alpha=al * real * (1 - ease(prog(t, q["sea"].word("under") - 0.05, q["sea"].word("under") + 0.32))))     # gone before we dive
        for bx, sd in ((140, 3761), (950, 3767)):           # at the sides, never past her face
            sea.bubbles(c, t, bx, 1180, q["pancake"].word("sea.") + 0.1, n=6, spread=70, up=480, seed=sd)
        c.restore()
        k = prog(t, P0 - 0.1, STOP)
        hx, hy = pancake.head_world(PX - DIST + DIST * (k + 0.16 * k * (1 - k)), GROUND, PS, pancake.CROWN, phase=None)
        tag(c, "Pancake", max(hx, 175), hy - 34, window(t, q["pancake"].word("Pancake") + 0.1, STOP + 0.1, 0.3, 0.25), sub="camel")
        label(c, "long before any people", CX, TOP_LABEL_Y - 68, window(t, BACK + 0.35, N0 + 0.02, 0.3, 0.2), size=46)

    tl.add(s_desert, P0, N0 + 0.30, transition="cut")

    # ================================================================== S. Penny on the sea floor
    E0 = q["cell"].start - 0.30
    S_, R_ = 0.80, 0.80 * penny.radius()
    PY = sea.FLOOR - penny.floor_y(1.0, 0.0) * S_ + 2
    COIN = q["penny"].word("coin")
    LIVES = q["penny"].word("lives")
    DXC = 2.35 * R_                                     # how far the coin stands from her
    cam_s = keyed_cam([(N0, 2.45, CX, 1300), (COIN - 0.75, 2.6, CX, 1300), (COIN - 0.05, 2.35, CX + DXC / 2, 1300), (LIVES - 0.15, 2.35, CX + DXC / 2, 1300), (E0 - 0.2, 1.0, CX, 1130)])
    OTHERS = [(205, 1330, 0.66, 0.66, 1), (905, 1385, 0.74, 0.62, 2), (330, 1520, 0.92, 0.60, 3), (770, 1600, 0.86, 0.64, 4), (718, 1262, 0.42, 0.70, 5)]

    def floor_scene(c, t, coin=0.0):
        c.save()
        c.scale(1 / sea.CLOSE_RES, 1 / sea.CLOSE_RES)
        paint(c, sea.close(st))
        c.restore()
        sea.rays(c, t)
        sea.coral(c, st, 905, 1262, 250)
        sea.grass(c, t, 110, 1262, 9, 560, 71, w=21)
        sea.grass(c, t, 1010, 1300, 6, 700, 72, w=23)
        sea.fish(c, st, (t * 62 - 820) % 1500 - 200, 840 + 16 * math.sin(t * 1.2), 1.5, t, 0)
        sea.fish(c, st, 1300 - (t * 48 + 120) % 1600, 690 + 14 * math.sin(t * 1.0 + 1), 1.25, t + 1, 1, left=True)
        sea.urchin(c, st, 300, 1392, 72, t)
        for x, y, s, tilt, i in OTHERS:                 # others of her kind (no faces: only Penny has one)
            penny.draw(c, st, x, y - penny.floor_y(1.0, tilt) * s, s, tilt=tilt, threads=0.45, t=t + i, spin=i, face=False, shadow=True)
        sea.caustics(c, t, 1235, 1750, 0.30)

    def s_penny(c, t, ctx):
        cam = cam_s(t)
        c.save()
        cam.apply(c)
        floor_scene(c, t)
        gone = ease(prog(t, LIVES - 0.35, LIVES + 0.05))
        on = back_out(prog(t, COIN - 0.22, COIN + 0.28)) * (1 - gone)
        if on > 0.01:
            c.save()
            c.set_dash([7, 7])
            c.set_source_rgba(1, 1, 1, 0.9 * clamp(on))
            c.set_line_width(2.2)
            for dy in (-R_ - 5, R_ + 5):
                c.move_to(CX - R_ * 0.4, PY + dy)
                c.line_to(CX + DXC + R_ * 0.4, PY + dy)
                c.stroke()
            c.restore()
            st.shadow(c, CX + DXC, sea.FLOOR + 1, R_ * 1.05, 9, 0.25)
            props.coin(c, st, CX + DXC, PY - 26 * (1 - clamp(on)), R_, turn=3 * (1 - prog(t, COIN - 0.22, COIN + 0.35)), alpha=clamp(on * 1.5))
        pen(c, t, CX, PY, S_, threads=1.0 - 0.45 * clamp(on), shadow=True, happy=0.6 + 0.4 * clamp(on))
        sea.bubbles(c, t, CX, 1250, q["penny"].word("floor") - 0.1, n=8, spread=240, up=420)
        sea.motes(c, t)
        c.restore()
        px, py = cam.screen(CX, PY - R_)
        tag(c, "Penny", px, py - 14, window(t, q["penny"].word("Penny") - 0.15, COIN + 0.32, 0.25, 0.2), sub="nummulite")
        label(c, "“nummulite” means “little coin”", CX, TOP_LABEL_Y, window(t, COIN + 0.38, E0 + 0.02, 0.2, 0.12), size=46)

    tl.add(s_penny, N0, E0 + 0.05, transition="fade", trans_dur=0.28)

    # ================================================================== C. trillions, and one
    R0 = q["rooms"].start - 0.38
    TRI, PEN2, ONE = q["cell"].word("trillions"), q["cell"].word("Penny"), q["cell"].word("one")

    def s_cell(c, t, ctx):
        card(c)
        c.translate(0, -170)
        z = lerp(1.0, 1.07, ease(prog(t, E0, R0)))
        c.translate(CX, 950)
        c.scale(z, z)
        c.translate(-CX, -950)
        m = ease(prog(t, PEN2 - 0.55, PEN2 + 0.10))
        bx = lerp(CX, 312, m)
        st.shadow(c, bx, 1262, 190, 17, 0.28)
        props.body(c, st, bx, 1262, lerp(760, 700, m), t, ease(prog(t, TRI - 0.75, TRI + 0.55)))
        if m > 0.2:
            k = back_out(prog(t, PEN2 - 0.35, PEN2 + 0.2))
            s = 1.75 * max(0.05, k) * (1 + 0.05 * math.sin(math.pi * prog(t, ONE - 0.1, ONE + 0.35)))
            y = 1262 - 92 * s
            for rr, al in ((1.50, 0.10), (1.30, 0.16)):
                c.arc(782, y, 92 * s * (rr + 0.04 * math.sin(t * 2.4)), 0, TAU)
                c.set_source_rgba(*penny.BODY[:3], al * 1.6)
                c.fill()
            pen(c, t, 782, y, s, shadow=True, happy=1.0, alpha=clamp(k * 1.4))
        c.restore()
        sparkles(c, 782, 1100, t, ONE - 0.02, r=270, n=12, col=(0.95, 0.62, 0.30), r0=0.72)
        label(c, "about 30,000,000,000,000", max(318, CX + (lerp(CX, 312, m) - CX) * z), 1356, window(t, TRI - 0.1, R0 + 0.03, 0.3, 0.12), size=36)
        label(c, "1", CX + (782 - CX) * z, 1356, window(t, PEN2 + 0.1, R0 + 0.03, 0.25, 0.12), size=40)

    tl.add(s_cell, E0, R0 + 0.05, transition="cut")

    # ================================================================== S. room after room
    G0 = q["pile"].start - 0.30
    GROW0, GROW1 = q["rooms"].word("grows"), q["rooms"].word("round", 1) + 0.55
    S1 = 3.0
    ROOMS = q["rooms"].word("rooms") - 0.05

    def s_rooms(c, t, ctx):
        c.save()
        z = lerp(1.0, 1.05, prog(t, R0, G0))
        c.translate(CX, sea.SAND)
        c.scale(z, z)
        c.translate(-CX, -sea.SAND)
        paint(c, sea.water(st))
        sea.rays(c, t, 0.8)
        sea.fish(c, st, 1180 - 70 * (t - R0), 700 + 10 * math.sin(t), 0.9, t, 2, left=True, alpha=0.55)
        u = prog(t, GROW0, GROW1)
        grown = 0.95 * u ** 1.25 + 0.05 * ease(prog(t, GROW1 - 0.2, GROW1 + 0.1))
        s = lerp(4.9, S1, ease(u))
        y = sea.SAND - penny.floor_y(grown) * s
        pen(c, t, CX, y, s, grown=grown, cut=1.0, threads=0.85, shadow=True, happy=0.9, glow=0.35 * (0.5 + 0.5 * math.sin(t * 4)) * ease(prog(t, GROW1, GROW1 + 0.3)))
        sea.motes(c, t, a=0.4)
        c.restore()
        label(c, "a very young Penny", CX, TOP_LABEL_Y, window(t, R0 + 0.05, ROOMS - 0.02, 0.2, 0.15), size=46)
        label(c, "hundreds of rooms, still one cell", CX, TOP_LABEL_Y, window(t, ROOMS, G0 + 0.15, 0.2, 0.12), size=46)

    tl.add(s_rooms, R0, G0 + 0.02, transition="cut")

    # ================================================================== P. the pile, and then stone
    D0 = q["dry"].start - 0.38
    DIES, STAYS, SO = q["pile"].word("dies"), q["pile"].word("stays"), q["pile"].word("So")
    PRESS0, PRESS1 = q["stone"].word("Slowly") + 0.25, q["stone"].word("turn") + 0.15
    SET0, SET1 = q["stone"].word("turn") - 0.10, q["stone"].word("stone") + 0.25
    heap_list = stone.loose()
    FLOOR_U = 92.0                                      # her sea floor, in shell units below her middle

    def s_pile(c, t, ctx):
        out = ease(prog(t, SO - 0.45, SO + 1.75))
        k = math.exp(lerp(math.log(S1 * 1.05), 0.0, out)) * (1 - 0.05 * prog(t, SO + 1.0, PRESS0 + 0.6)) * (1 + 0.21 * ease(prog(t, PRESS0, D0))) * (1 + 0.04 * ease(prog(t, G0, SO - 0.3)))
        oy = lerp(sea.SAND - 92 * S1 * 1.05, 960, out)
        c.save()
        w = lerp(1.05, 0.90 + 0.10, out)
        dy = oy + FLOOR_U * k - sea.SAND
        c.save()                                        # the water, its sand edge kept under her
        c.translate(CX, sea.SAND + dy)
        c.scale(w, w)
        c.translate(-CX, -sea.SAND)
        c.set_source_surface(sea.water(st), 0, 0)
        c.get_source().set_extend(cairo.EXTEND_REFLECT)      # below its foot the sand simply goes on
        c.paint()
        c.restore()
        sea.rays(c, t, 0.8 * (1 - out))
        c.translate(CX, oy)
        c.scale(k, k)
        p = ease(prog(t, PRESS0, PRESS1))
        cutk = ease(prog(t, PRESS1 - 0.45, SET1 - 0.1))
        T1, T2 = SO + 0.10, q["pile"].word("others") + 1.35
        under = ease(prog(t, SO + 0.55, SO + 2.0))      # the sand between the shells slowly darkens, once shells lie on it
        edge = lambda x: FLOOR_U + (8 * math.sin(0.005 * (CX + x * k / w) + 2) - 34) * w / k + 5          # the wavy edge of the sand (sea.water)

        def top_y(tt):                                  # the top of the pile at time tt (units)
            return lerp(FLOOR_U, -1500, prog(tt, T1, T2) ** 1.35)
        ty = top_y(t - 0.30)
        gap = mix(hexc("#c9b98a"), hexc("#8d7246"), ease(prog(t, SO + 0.4, SO + 2.2)))
        gap = mix(gap, stone.BASE, p)
        if t > SO:                                      # shade between the shells, so no water shows through the pile
            xs = range(-700, 701, 20)
            crest = [(x, min(edge(x), ty + 70 + 26 * math.sin(x * 0.011) + 14 * math.sin(x * 0.031 + 1))) for x in xs]
            for pts, low, al in ((crest, [(x, edge(x) + 1) for x in xs], 1.0), ([(x, edge(x)) for x in xs], [(700, 1400), (-700, 1400)][::-1], under)):      # above the old sand, and the sand itself
                c.move_to(*pts[0])
                for q_ in pts[1:] + low[::-1]:
                    c.line_to(*q_)
                c.close_path()
                c.set_source_rgba(*gap[:3], al)
                c.fill()
            e0, soft = edge(0), clamp((FLOOR_U - 40 - ty) / 90)      # no line where the old sand began
            g = cairo.LinearGradient(0, e0 - 12, 0, e0 + 130)
            g.add_color_stop_rgba(0, *gap[:3], soft)
            g.add_color_stop_rgba(0.35, *gap[:3], soft)
            g.add_color_stop_rgba(1, *gap[:3], 0)
            c.move_to(-700, e0 + 130)
            for x in xs:
                c.line_to(x, edge(x) - 1)
            c.line_to(700, e0 + 130)
            c.close_path()
            c.set_source(g)
            c.fill()
        half_w, up_, dn = 600 / k, (oy - 170) / k + 60, (2090 - oy) / k + 60
        if cutk < 1 and p < 1:                          # more shells, deeper in the pile
            for (x, y, s, kind, v, rot, tone), lx, ly, lr, lk in heap_list:
                bx, by = -lx + 37, lerp(ly, y, p) + 61
                a = (clamp((by - ty - 90) / 60) if by < FLOOR_U + 40 else 1.0) * ease(prog(t, SO + 1.3, SO + 2.2))
                a *= 1 - cutk
                if a <= 0 or s < 0.10 or abs(bx) > half_w + 100 * s or not -up_ - 100 * s < by < dn + 100 * s:
                    continue
                penny.stamp(c, st, bx, by, s * 0.92, lk, v, -lr, -0.75, a * 0.75)
        if t < SET1 + 0.1:
            for (x, y, s, kind, v, rot, tone), lx, ly, lr, lk in heap_list:
                h_ = math.sin(x * 12.9898 + y * 78.233) * 43758.5453
                h_ -= math.floor(h_)
                if ly < FLOOR_U - 10:                   # the pile climbs
                    f = (FLOOR_U + 40 - ly) / (FLOOR_U + 40 + 1500)
                    ta = T1 + (T2 - T1) * max(0.0, f) ** (1 / 1.35) + 0.24 * h_ - 0.12
                else:                                   # and first of all they come down on the sand in front, a few, then more and more
                    ta = SO - 0.05 + 1.75 * h_ ** 0.62
                a = clamp((t - ta) / 0.12 + 1)
                fall = 1 - ease_in(prog(t, ta - 0.05, ta + 0.32))
                if a <= 0:
                    continue
                px, py = lerp(lx, x, p), lerp(ly, y, p) - 190 * fall
                if abs(px) > half_w + 100 * s or not -up_ - 100 * s < py < dn + 100 * s:
                    continue
                r_ = lerp(lr + 0.5 * fall * math.sin(x), 0.0 if kind != "lens" else rot, p)
                deep = -0.28 * (1 - p)
                if cutk < 1:
                    penny.stamp(c, st, px, py, s, lk, v, r_, deep + tone * 0.5, a)
                if cutk > 0:
                    penny.stamp(c, st, px, py, s, kind, v, rot, tone, cutk)
        if cutk > 0 and t > SET0:                       # the finished stone: the very same shells, now bound together
            c.save()
            c.scale(1 / k, 1 / k)
            stone.patch(c, st, 0, 0, k, 640, 1160, 1.15, ease(prog(t, SET0, SET1)))
            c.restore()
        # Penny: she closes her eyes, her threads go in, and only the shell stays
        dead = ease(prog(t, DIES + 0.45, STAYS + 0.05))
        al = 1 - ease(prog(t, SET1 - 0.2, SET1 + 0.15))
        if al > 0:
            shut = 1 - ease(prog(t, G0, G0 + 0.55))
            if dead < 1:
                pen(c, t, 0, 0, 1.0, cut=shut, threads=0.85 * (1 - ease(prog(t, DIES - 0.35, DIES + 0.55))), shadow=out < 0.2, blink=float(t > DIES - 0.02), look=(0, 0.4), happy=0.5)
            if dead > 0:
                penny.draw(c, st, 0, 0, 1.0, alive=False, spin=0.0, alpha=dead * al, shadow=out < 0.2)
        c.restore()
        if PRESS0 < t < SET1:                           # the last water is squeezed out
            for i in range(5):
                sea.bubbles(c, t, 140 + 200 * i, 900 + 130 * (i % 2), PRESS0 + 0.22 * i, n=5, spread=70, up=520, seed=90 + i, life=1.3)

    tl.add(s_pile, G0, D0 + 0.05, transition="cut")

    # ================================================================== G. the sea goes, the stone stays
    C0 = q["cut"].start - 0.40
    GOES = q["dry"].word("goes")
    cam_d = keyed_cam([(D0, 1.0, CX, 1130), (q["dry"].word("stone") - 0.4, 1.0, CX, 1130), (C0 + 0.05, 1.22, CX, 1180)])

    def blown(c, t, a, y0=1150, y1=1560, seed=11):
        """Sand blowing low over the ground."""
        if a <= 0:
            return
        r = rng(seed)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for i in range(26):
            y, v, ln = r.uniform(y0, y1), r.uniform(210, 420), r.uniform(60, 190)
            x = (r.uniform(0, 1500) + t * v) % 1500 - 200
            g = cairo.LinearGradient(x - ln, y, x, y)
            g.add_color_stop_rgba(0, 1, 0.94, 0.78, 0)
            g.add_color_stop_rgba(1, 1, 0.94, 0.78, 0.55 * a)
            c.set_source(g)
            c.set_line_width(r.uniform(2, 5))
            c.move_to(x - ln, y)
            c.curve_to(x - ln * 0.6, y - 7, x - ln * 0.3, y + 5, x, y + 2 * math.sin(t * 2 + i))
            c.stroke()

    def s_dry(c, t, ctx):
        c.save()
        cam_d(t).apply(c)
        paint(c, giza.empty(st))
        layer(c, props.cliff(st, False))
        k = prog(t, GOES - 0.35, q["dry"].word("stone") + 0.25)
        wy = lerp(560, 1500, ease(k)) + 900 * ease_in(prog(t, q["dry"].word("stone") - 0.25, q["dry"].word("stone") + 0.45))
        wet = 1 - ease(prog(t, q["dry"].word("stone"), C0))
        c.save()                                        # still wet below the old water line
        c.rectangle(0, 1004, W, 1200)
        c.clip()
        c.set_operator(cairo.OPERATOR_MULTIPLY)
        c.set_source_rgba(*hexc("#b9c4bd")[:3], wet)
        c.paint()
        c.restore()
        fade = 1 - ease(prog(t, GOES + 0.1, GOES + 0.75))
        for i, (x, y, h) in enumerate(((130, 1030, 120), (330, 1022, 80), (880, 1030, 130), (700, 1020, 70))):
            sea.grass(c, t, x, y, 7, h * (0.35 + 0.65 * fade), 80 + i, w=9, a=fade)
        sea.over(c, t, wy, 0.96)
        for i, (x0, y, v, s, p) in enumerate(((330, 760, -170, 0.9, 0), (720, 850, 190, 0.8, 1), (520, 700, 210, 0.7, 2))):
            sea.fish(c, st, x0 + v * (t - D0) + math.copysign(1150, v) * prog(t, GOES - 0.55 + 0.08 * i, GOES + 0.75 + 0.08 * i) ** 1.6, max(y + 10 * math.sin(t * 1.3 + i), wy + 95 * s), s, t * 1.6 + i, p, left=v < 0)
        blown(c, t, ease(prog(t, q["dry"].word("stays") - 0.2, q["dry"].word("stays") + 0.5)), 960, 1640)
        c.restore()
        label(c, "limestone, under the desert", CX, TOP_LABEL_Y, ease(prog(t, q["dry"].word("stone") - 0.85, q["dry"].word("stone") - 0.6)), size=46)

    tl.add(s_dry, D0, C0 + 0.03, transition="cut")

    # ================================================================== G. cutting it into blocks
    B0 = q["blocks"].start - 0.32
    CUT, BLK = q["cut"].word("cutting"), q["cut"].word("blocks")
    BEAT = (BLK - CUT) / 2                              # the mallets fall on "cutting" and on "blocks"
    X0, X1, Y0 = props.SLOT
    HITS0 = CUT - 6 * BEAT                              # the first blow
    WS = 0.84
    cam_c = keyed_cam([(C0, 1.22, CX, 1180), (C0 + 0.3, 1.22, CX, 1180), (CUT - 0.4, 1.30, 558, 1245), (B0 + 0.05, 1.22, 558, 1225)])

    def mason(c, t, x, left, skin, t_in, off, band):
        """He walks up, then cuts: one hand holds the chisel in the groove, the other swings the mallet."""
        start = HITS0 + off
        if t < t_in:
            d = (t_in - t) * 250 * WS * 0.95
            xx = x + (d if left else -d)
            bob = 3 * math.sin(2 * TAU * d / (people.STEP * WS))
            people.figure(c, st, xx, 1474, WS, walk=-d / (people.STEP * WS), hand=(40, -190 + bob), hand2=(60, -190 - bob), skin=skin, band=band, left=left, t=t, blink=blinking(t, off, 3.0),
                          held=lambda cc: people.chisel(cc, st, 60, -190 - bob, 0.1))
            c.save()
            c.translate(xx, 1474)
            c.scale(-WS if left else WS, WS)
            people.mallet(c, st, 40, -190 + bob, 0.15)
            c.restore()
            return
        ph = ((t - start) / BEAT) % 1.0                 # 0 = the blow
        ready = ease(prog(t, t_in, t_in + 0.35))
        stop = ease(prog(t, BLK + 0.30, BLK + 0.6))
        up = 0.0 if t < start - BEAT * 0.6 else (ease(ph / 0.62) if ph < 0.62 else 1 - ease_in((ph - 0.62) / 0.38))
        up *= 1 - stop
        hx, hy = lerp(40, lerp(66, 32, up), ready), lerp(-190, lerp(-235, -256, up), ready)
        cx_, cy_ = lerp(60, 126, ready), lerp(-190, -244, ready)
        people.figure(c, st, x, 1474, WS, lean=0.14 * ready + 0.05 * (1 - up) * ready, hand=(hx, hy), hand2=(cx_, cy_), skin=skin, band=band, left=left, t=t, blink=blinking(t, off, 3.0),
                      look=(0.5, 0.3), nod=0.08, stance=64,
                      held=lambda cc: people.chisel(cc, st, cx_, cy_, lerp(0.1, 0.75, ready)),
                      front=None)
        c.save()
        c.translate(x, 1474)
        c.scale(-WS if left else WS, WS)
        people.mallet(c, st, hx, hy, lerp(0.15, lerp(-0.82, -1.75, up), ready))
        c.restore()

    def dust(c, t, x, y, t0, dirn, seed):
        s = t - t0
        if not 0 < s < 0.5:
            return
        r = rng(seed)
        for _ in range(9):
            v, a = r.uniform(90, 260), r.uniform(-1.3, 0.1)
            px, py = x + dirn * math.cos(a) * v * s, y + math.sin(a) * v * s + 420 * s * s
            c.rectangle(px, py, r.uniform(3, 8), r.uniform(3, 6))
            c.set_source_rgba(*hexc("#f4e3bb")[:3], 1 - s / 0.5)
            c.fill_preserve()
            c.set_source_rgba(0.35, 0.22, 0.1, 0.5 * (1 - s / 0.5))
            c.set_line_width(1)
            c.stroke()

    def s_cut(c, t, ctx):
        cam = cam_c(t)
        c.save()
        cam.apply(c)
        paint(c, giza.empty(st))
        layer(c, props.cliff(st, False))
        e = 26
        g = clamp((math.floor((t - HITS0) / BEAT) + 1) / 7) if t >= HITS0 else 0.0      # every blow takes the grooves deeper
        g_prev = clamp(math.floor((t - HITS0) / BEAT) / 7) if t >= HITS0 else 0.0
        g = lerp(g_prev, g, ease(prog((t - HITS0) % BEAT, 0, 0.12)))
        g1, g2 = clamp(g * 1.75), clamp((g - 0.5) / 0.5)
        free = ease(prog(t, BLK + 0.02, BLK + 0.65))
        if g > 0:
            c.save()
            for x in (X0 - e, X1):                      # the side grooves grow up and down from the chisels, then the top one from both sides
                c.rectangle(x, lerp(1298, Y0 - e, g1), e, lerp(0, props.CLIFF_FOOT - Y0 + e, g1))
            c.rectangle(X0 - e, Y0 - e, (X1 - X0 + 2 * e) * 0.5 * g2, e)
            c.rectangle(X1 + e - (X1 - X0 + 2 * e) * 0.5 * g2, Y0 - e, (X1 - X0 + 2 * e) * 0.5 * g2, e)
            if g >= 1:
                c.new_path()
                c.rectangle(X0 - e - 3, Y0 - e - 3, X1 - X0 + 2 * e + 6, props.CLIFF_FOOT - Y0 + e + 3)
            c.clip()
            layer(c, props.cliff(st, True))
            c.restore()
        if g >= 1:
            s = 1 + 0.09 * free
            st.shadow(c, (X0 + X1) / 2, props.CLIFF_FOOT + 30 * free, 190 * s, 12, 0.35 * free)
            c.save()
            c.translate((X0 + X1) / 2, props.CLIFF_FOOT + 30 * free)
            c.scale(s, s)
            props.cut_block(c, st, free)
            c.restore()
        mason(c, t, X0 - 148, False, 0, C0 + 1.35, 0.0, False)
        mason(c, t, X1 + 150, True, 1, C0 + 1.55, BEAT * 0.5, True)
        n = int((t - HITS0) / BEAT) if t >= HITS0 else -1
        for j in (n, n - 1):
            if 0 <= j <= 8:
                dust(c, t, X0 - 18, 1290, HITS0 + j * BEAT, -1, 50 + j)
                dust(c, t, X1 + 18, 1290, HITS0 + (j + 0.5) * BEAT, 1, 80 + j)
        c.restore()
        label(c, "millions of years later", CX, TOP_LABEL_Y, window(t, C0 - 0.05, C0 + 2.0, 0.15, 0.2), size=52)
        label(c, "copper chisels, wooden mallets", CX, TOP_LABEL_Y, window(t, C0 + 2.1, B0 + 0.05, 0.3, 0.12), size=46)

    tl.add(s_cut, C0, B0 + 0.03, transition="cut")

    # ================================================================== G. more than two million of them
    L0 = q["lunch"].start - 0.38
    DONE = q["blocks"].word("million") + 0.10           # the last block is up; then comes the white outer stone
    WHITE = DONE + 0.75
    ROWS = 10

    def courses():
        """The pyramid in big pieces, [(x0, x1, top, foot, when it starts to come down)]: each one lands once, on the row below, and stays."""
        r = rng(3301)
        out = []
        ys = [giza.course_y(giza.TODAY_M * (0.10 + 0.90 * (i / ROWS) ** 1.1)) for i in range(ROWS + 1)]
        step = (DONE - 0.26 - B0) / ROWS
        for i in range(ROWS):
            hw = (giza.half(giza.TODAY_M * (0.10 + 0.90 * (i / ROWS) ** 1.1)) * 1.25 + 4) * giza.FOC / giza.DIST
            n = max(1, round(hw / 62))
            xs = [giza.CX - hw + 2 * hw * (j + (r.uniform(-0.2, 0.2) if 0 < j < n else 0)) / n for j in range(n + 1)]
            order = list(range(n))
            r.shuffle(order)
            for j in range(n):
                out.append((xs[j], xs[j + 1], ys[i + 1], ys[i], B0 + step * (i + 0.95 * order[j] / n)))
        return out
    pieces = courses()

    def s_blocks(c, t, ctx):
        c.save()
        framed(lerp(1.0, 1.05, ease(prog(t, B0, L0))), CX, 1130).apply(c)
        paint(c, giza.empty(st))
        c.save()
        w = ease(prog(t, DONE + 0.04, WHITE))           # then the fine white outer stone, finished from the top down
        wl = lerp(giza.course_y(giza.NEW_M) - 6, HZ + 70, w)
        c.rectangle(-60, wl if w > 0 else -60 if t >= DONE + 0.03 else giza.course_y(giza.TODAY_M * 0.10), W + 120, 1400)
        c.clip()
        layer(c, giza.pyramid_layer(st, False))
        c.restore()
        if t < DONE + 0.03:                             # it goes up piece by piece
            for x0, x1, y0, y1, ta in pieces:
                a = clamp((t - ta) / 0.06)
                if a <= 0:
                    continue
                f = prog(t, ta, ta + 0.24)
                c.save()
                c.translate(0, -34 * (1 - f * f))
                c.rectangle(x0 - 0.5, y0 - (30 if y0 < 760 else 0), x1 - x0 + 1, y1 - y0 + 1 + (30 if y0 < 760 else 0))
                c.clip()
                layer(c, giza.pyramid_layer(st, False), a)
                c.restore()
        if w > 0:
            c.save()
            c.rectangle(-60, 0, W + 120, wl)
            c.clip()
            layer(c, giza.cased_layer(st))
            c.restore()
        fs = 0.40                                       # four people and a sledge, nearer to us
        d = 66 * (t - B0)
        sx = 372 + d
        props.sledge(c, st, sx, 1462, 0.46)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(sx + 2, 1440)
        c.curve_to(sx + 60, 1408, sx + 130, 1392, sx + 450, 1385)
        c.set_source_rgba(*hexc("#6d4f2b"))
        c.set_line_width(5.5)
        c.stroke_preserve()
        c.set_source_rgba(*hexc("#d3b27c"))
        c.set_line_width(3)
        c.stroke()
        for i in range(4):
            x = sx + 92 + 102 * i
            people.figure(c, st, x, 1464, fs, walk=d / (people.STEP * fs) + 0.23 * i, lean=0.42, crouch=0.25, hand=(84, -196), hand2=(120, -192), skin=(0, 1, 2, 0)[i], band=i % 2 == 0, t=t + i,
                          blink=blinking(t, i * 0.7, 3.0))
        c.restore()
        label(c, "an estimated 2,300,000 blocks", CX, TOP_LABEL_Y - 40, window(t, B0 - 0.05, DONE + 0.85, 0.15, 0.15), size=46)
        label(c, "covered in smooth white stone", CX, TOP_LABEL_Y - 40, ease(prog(t, DONE + 0.87, DONE + 1.03)), size=46)

    tl.add(s_blocks, B0, L0 + 0.03, transition="cut")

    # ================================================================== G. the traveller
    O0 = q["older"].start - 0.32
    IN = q["lunch"].word("traveller") + 0.30
    ROUND = q["lunch"].word("round")
    TOLD, LUNCH, TURNED = q["lentils"].word("told"), q["lentils"].word("lunch"), q["lentils"].word("turned")
    SX, SS = 236, 1.0
    GX, GS = 852, 0.97
    HEAP = (544, 1462, 372, 138)
    L_CH = (572, 812, 150)
    BUB = LUNCH - 0.50

    def s_strabo(c, t, ctx):
        c.save()
        cam = framed(lerp(1.0, 1.06, ease(prog(t, L0, O0))), CX, 1150)
        cam.apply(c)
        paint(c, giza.empty(st))
        layer(c, giza.cased_layer(st))
        props.heap(c, st, *HEAP)
        # the local man comes up from the right
        gi0, gi1 = ROUND + 0.1, q["lentils"].start - 0.05
        point = ease(prog(t, TOLD - 0.1, TOLD + 0.3))
        gd = (1 - prog(t, gi0, gi1)) * 330
        talk = math.sin(t * 5.2) * window(t, TOLD, q["lentils"].end, 0.2, 0.2)
        if t > gi0 - 0.1:
            kw = dict(walk=-gd / (people.STEP * GS)) if gd > 0.5 else {}
            hand = (lerp(34, 108, point), lerp(-170, -196 + 9 * talk, point)) if gd <= 0.5 else None
            people.figure(c, st, GX + gd, 1474, GS, dress="tunic", skin=1, left=True, t=t, hand=hand, nod=0.05 * talk, blink=blinking(t, 1.9, 3.1), look=(0.4, 0.1), **kw)
        # Strabo
        u = prog(t, L0 - 0.4, IN)
        sd = (1 - u) ** 1.25 * 420
        bend = window(t, q["lunch"].word("sees") - 0.05, q["lentils"].start + 0.35, 0.5, 0.5)
        turn_up = ease(prog(t, TOLD - 0.2, TOLD + 0.3))
        kw = dict(walk=-sd / (people.STEP * SS)) if sd > 0.5 else {}
        stx = 84 if sd <= 0.5 else 84 + 10 * math.sin(TAU * sd / (people.STEP * SS))
        people.figure(c, st, SX - sd, 1476, SS, dress="cloak", skin=3, hair="brown", beard=True, t=t, lean=0.17 * bend, nod=0.24 * bend - 0.05 * turn_up, look=(0.5, lerp(0.5 * bend, 0.0, turn_up)),
                      blink=blinking(t, 0.3, 3.3), hand=(62 + 6 * math.sin(t * 1.4), -196), hand2=(stx, -232),
                      held=lambda cc: people.stick(cc, st, stx - 4, -304, stx + 6, -2, 5.5, 4.5), **kw)
        c.restore()
        a = window(t, q["lunch"].word("little") - 0.05, BUB + 0.05, 0.35, 0.25)

        def inner(cc):
            stone.patch(cc, st, L_CH[0], L_CH[1], lerp(0.62, 0.80, prog(t, ROUND - 0.5, TOLD)), 420, 420, 1.2)
        lens_on(c, t, L_CH, cam.screen(HEAP[0] + 8, HEAP[1] - 78), inner, a)
        # what he is told: a picture in the other man's words
        b = back_out(prog(t, BUB, BUB + 0.38)) * (1 - ease(prog(t, O0 - 0.02, O0 + 0.02)))
        if b > 0.02:
            c.save()
            c.translate(762, 1010)                      # it grows out of his side
            c.scale(b, b)
            c.translate(-762, -1010)
            soft_bubble(c, 268, 596, 560, 376, 1.0, r=70)
            c.move_to(650, 964)
            c.curve_to(700, 990, 730, 1010, 772, 1034)
            c.curve_to(760, 1004, 752, 984, 748, 955)
            c.close_path()
            c.set_source_rgba(*UI_CREAM, 0.97)
            c.fill()
            ls = back_out(prog(t, BUB + 0.02, BUB + 0.40))
            hard = ease(prog(t, TURNED - 0.05, TURNED + 0.65))
            if ls > 0.02:
                c.save()
                side = ease(prog(t, TURNED - 0.40, TURNED))      # room for one lentil, much bigger, next to one of the little round shapes
                c.translate(lerp(CX + 8, 412, side), lerp(930, 900, side))
                c.scale(1 - 0.36 * side, 1 - 0.36 * side)
                c.scale(ls * (1 + 0.02 * math.sin(math.pi * prog(t, TURNED + 0.3, TURNED + 0.7))), ls)
                props.bowl(c, st, 0, 0, 372, t, stone_k=hard, steam=1 - hard)
                c.restore()
                for i, x in enumerate((606, 740)):
                    g = back_out(prog(t, TURNED - 0.28 + 0.16 * i, TURNED + 0.10 + 0.16 * i))
                    if g > 0.02:
                        c.save()
                        c.translate(x, 800)
                        if i == 0:
                            c.scale(g, g / 0.66)
                            props.lentil(c, 0, 0, 52, 0.0, "#8a4a26", hard)
                        else:
                            c.scale(g, g)
                            penny.stamp(c, st, 0, 0, 56 / penny.radius(), "face", 1)
                        c.restore()
            c.restore()
        hx, hy = cam.screen(SX + 24, 1476 - 428)
        tag(c, "Strabo", max(hx - sd, 190), hy - 12, window(t, L0 + 0.75, BUB, 0.3, 0.2), sub="a Greek writer")
        label(c, "covered in smooth white stone", CX, TOP_LABEL_Y - 40, 1 - ease(prog(t, IN - 0.17, IN + 0.03)), size=46)      # carried over from the shot before
        label(c, "about 2,000 years ago", CX, TOP_LABEL_Y - 40, window(t, IN + 0.05, BUB + 0.05, 0.25, 0.2), size=46)
        label(c, "only a story", CX + 8, 540, window(t, LUNCH + 0.1, O0 + 0.03, 0.3, 0.1), size=44)

    tl.add(s_strabo, L0, O0 + 0.03, transition="cut")

    # ================================================================== P. it was Penny
    K0 = q["older"].word("and") - 0.12
    WAS = q["older"].word("Penny")

    def s_was(c, t, ctx):
        s = lerp(1.55, 2.45, ease(prog(t, O0 - 0.1, WAS + 0.35)))
        stone.patch(c, st, CX, 1060, s, 360, 640, 2.2)
        a = ease(prog(t, WAS - 0.12, WAS + 0.22))
        if a > 0:
            stone.glow(c, CX, 1060, 230 * s / 1.5, (1, 0.96, 0.82), 0.55 * a, 1.0)
            pen(c, t, CX, 1060, s, happy=1.0, spin=0.0, blink=float(t < WAS + 0.02), look=(0, 0), alpha=a)
        sparkles(c, CX, 1060, t, WAS, r=400, n=14, r0=0.66)

    tl.add(s_was, O0, K0 + 0.03, transition="cut")

    # ================================================================== C. much older than lunch
    H0 = q["sphinx"].start - 0.34

    def s_older(c, t, ctx):
        card(c)
        c.translate(0, -170)
        z = lerp(1.0, 1.06, ease(prog(t, K0, H0)))
        c.translate(CX, 1150)
        c.scale(z, z)
        c.translate(-CX, -1150)
        m = 34                                          # a reed mat under them
        for i in range(m):
            y = lerp(1196, 1330, i / m)
            hw = lerp(400, 452, i / m)
            c.rectangle(CX - hw, y, 2 * hw, 134 / m + 0.6)
            c.set_source_rgba(*hexc("#cfae72" if i % 2 else "#bb9658"))
            c.fill()
        c.move_to(CX - 400, 1196)
        c.line_to(CX + 400, 1196)
        c.line_to(CX + 452, 1330)
        c.line_to(CX - 452, 1330)
        c.close_path()
        c.set_source_rgba(*st.ink[:3], 0.7)
        c.set_line_width(3)
        c.stroke()
        props.bowl(c, st, CX, 1262, 720, t)             # the bowl is about 20 cm wide, Penny about 4: true to size
        ps = 72 * 1.04 / penny.radius()
        up = window(t, K0 + 0.1, q["older"].word("older") + 0.1, 0.2, 0.35)
        pen(c, t, CX, 1318 - 92 * ps, ps, shadow=True, look=(0.1, lerp(0.1, -0.9, up)), happy=0.9, blink=float(q["older"].word("lunch") + 0.10 < t < q["older"].word("lunch") + 0.42))
        c.restore()
        tag(c, "the builders’ lunch", CX, 918 - 4 * math.sin(t * 2), ease(prog(t, K0 + 0.02, K0 + 0.3)), size=55, sub="about 4,500 years ago")
        label(c, "about 50 million years old", CX, 1390, ease(prog(t, K0 + 0.2, K0 + 0.5)), size=44)

    tl.add(s_older, K0, H0 + 0.03, transition="cut")

    # ================================================================== G. the Great Sphinx
    F0 = q["end"].start - 0.22                          # only after "sea floor" has gone: the Sphinx is not made of her shells

    def s_sphinx(c, t, ctx):
        c.save()
        framed(lerp(1.0, 1.06, ease(prog(t, H0, F0))), CX, 1130).apply(c)
        paint(c, giza.empty(st))
        c.save()                                        # the Great Pyramid, further back
        c.translate(250, HZ + 2)
        c.scale(0.62, 0.62)
        c.translate(-CX, -(HZ + 44))
        layer(c, giza.pyramid_layer(st, False), 0.80)
        c.restore()
        c.save()                                        # sand in front of the far pyramid's foot
        c.rectangle(0, HZ + 3, W, 60)
        c.clip()
        paint(c, giza.empty(st))
        c.restore()
        c.save()
        c.translate(CX, 1304)
        c.scale(0.95, 0.95)
        c.translate(-525, -1304)
        c.set_source_surface(props.ditch(st), -120, 0)
        c.paint()                                       # the rock it was cut out of, with the same layers running through
        st.shadow(c, 530, 1304, 520, 20, 0.34)
        layer(c, props.sphinx(st))
        c.restore()
        ws = 0.15                                       # the real one is about 20 m high
        x = 640 + 46 * (t - H0)
        camel(c, t, x, 1418, ws, phase=x / (pancake.STRIDE * ws))
        blown(c, t, 0.6, 1310, 1500, 13)
        c.restore()
        label(c, "today", CX, TOP_LABEL_Y - 84, window(t, H0 - 0.05, F0 + 0.03, 0.2, 0.12), size=46)
        label(c, "cut straight out of the ground", CX, TOP_LABEL_Y, window(t, q["sphinx"].word("Great"), F0 + 0.03, 0.3, 0.12), size=46)

    tl.add(s_sphinx, H0, F0 + 0.03, transition="cut")

    # ================================================================== Z. and all the way back out
    Y1 = q["end"].end + 0.95
    O1, O2 = F0 + 0.10, q["end"].word("built") + 0.25
    CRE, COIN2 = q["end"].word("creature"), q["end"].word("coin")
    L_END = (CX, 962, 166)
    Z_IN = math.log(zoom.z_for(2.0))

    def s_end_zoom(c, t, ctx):
        k = 1 - ease(prog(t, O1, O2))
        z = math.exp(Z_IN * k)
        ax, ay = lerp(TX, CX, k), lerp(TY, 1080, k)
        zoom.draw(c, z, ax, ay)
        s = z * zoom.u
        fa = clamp((s - 0.45) / 0.5)
        if fa > 0:
            pen(c, t, ax, ay, s, happy=1.0, spin=0.0, look=(0, 0), alpha=fa, blink=float(F0 + 0.18 < t < F0 + 0.30))
        if z < 7:
            c.save()
            c.translate(ax, ay)
            c.scale(z, z)
            c.translate(-TX, -TY)
            look_us = ease(prog(t, COIN2 + 0.15, COIN2 + 0.75))
            camel(c, t, 152, 1456, 0.41, nod=-0.14 * ease(prog(t, CRE - 0.2, CRE + 0.3)) * (1 - look_us), turn=0.9 * look_us, happy=1.0)
            c.restore()
        a = ease(prog(t, CRE - 0.28, CRE + 0.12))
        if a > 0:
            def inner(cc):
                LX, LY, LR = L_END
                g = cairo.LinearGradient(0, LY - LR, 0, LY + LR)
                g.add_color_stop_rgba(0, *hexc("#5fb0b9"))
                g.add_color_stop_rgba(1, *hexc("#2f7488"))
                cc.set_source(g)
                cc.paint()
                m = ease(prog(t, COIN2 - 0.72, COIN2 - 0.25))      # she makes room, and the coin lands beside her: the same size
                ps = lerp(1.0, 0.70, m)
                R, dx = penny.radius() * 0.70, 76 * m
                on = back_out(prog(t, COIN2 - 0.40, COIN2))
                if on > 0.01:
                    cc.save()
                    cc.set_dash([7, 7])
                    cc.set_source_rgba(1, 1, 1, 0.9 * clamp(on))
                    cc.set_line_width(2.4)
                    for dy in (-R - 5, R + 5):
                        cc.move_to(LX - dx, LY + dy)
                        cc.line_to(LX + dx, LY + dy)
                        cc.stroke()
                    cc.restore()
                    props.coin(cc, st, LX + dx, LY - 40 * (1 - clamp(on)), R, turn=3 * (1 - prog(t, COIN2 - 0.40, COIN2 - 0.02)), alpha=clamp(on * 1.5))
                pen(cc, t, LX - dx, LY + 3 * (1 - m) * math.sin(t * 1.6), ps, threads=1.0 - 0.55 * m, happy=1.0)
            lens_on(c, t, L_END, (TX, TY), inner, a)
            sparkles(c, L_END[0], L_END[1], t, COIN2, r=300, n=14, r0=0.68)

    tl.add(s_end_zoom, F0, Y1 + 0.05, transition="cut")

    # ================================================================== end card
    def s_end(c, t, ctx):
        card(c)
        c.translate(0, -170)
        ta = ease(prog(t, Y1 + 0.1, Y1 + 0.5))
        camel(c, t, 350, 985, 0.66, happy=1.0, turn=0.0, look=(0.5, 0.2), nod=0.06 * math.sin(t * 1.3))
        ps = 0.86
        pen(c, t, 842, 985 - 92 * ps, ps, happy=1.0, look=(-0.7, -0.2), shadow=True)
        sub = hexc("#8a5a3a")
        for i, (a, b) in enumerate((("Nummulites gizehensis", "nummulite, one single cell (extinct)"), ("Camelus dromedarius", "dromedary camel"))):
            tx.center(c, a, CX, 1096 + 122 * i, 58, INK, alpha=ta, italic=True)
            tx.center(c, b, CX, 1144 + 122 * i, 36, sub, alpha=ta * 0.9, italic=True)
        brand_plate(c, CX, 1385, ease(prog(t, Y1 + 0.2, Y1 + 0.7)))
        c.restore()

    tl.add(s_end, Y1, DUR + 0.1, transition="cut")

    # ================================================================== audio
    moods = [(0.0, "wonder"), (P0, "playful"), (BACK, "mystery"), (N0, "cozy"), (E0, "curious"), (R0, "playful"), (G0, "quiet"), (PRESS0, "mystery"), (D0, "quiet"), (C0, "curious"),
             (B0, "wonder"), (L0, "curious"), (TOLD, "playful"), (O0, "cozy"), (H0, "wonder"), (F0, "finale")]
    make_audio = episode_audio(DUR, Q, SCRIPT, SFX, track, moods)
    return tl, ctx, make_audio, Q


def look_times(Q):
    q = Q
    return {
        "teaser": 0.0, "dive": 1.75, "block": 2.45, "shells": q["hook"].end + 0.2, "pancake": q["pancake"].word("camel") + 0.1, "looks": q["pancake"].word("standing") + 0.85,
        "old_sea": q["pancake"].end + 0.45, "under": q["sea"].word("under") - 0.1, "penny": q["penny"].word("Penny") + 0.5, "coin": q["penny"].word("coin") + 0.6, "floor": q["penny"].end + 0.1,
        "one": q["cell"].end + 0.2, "young": q["rooms"].word("grows") + 0.2, "rooms": q["rooms"].end + 0.2, "stays": q["pile"].word("behind"), "millions": q["pile"].word("others"),
        "stone": q["stone"].end + 0.1, "sea_goes": q["dry"].word("away") + 0.1, "cutting": q["cut"].word("cutting") - 0.1, "blocks": q["cut"].end + 0.25, "stacking": q["blocks"].word("more"),
        "round": q["lunch"].end - 0.25, "to_stone": q["lentils"].end + 0.2, "was_penny": q["older"].word("Penny") + 0.4, "older": q["older"].word("older") + 0.2, "sphinx": q["sphinx"].word("carved") + 0.4,
        "pyramid": q["end"].word("built") + 0.4, "coin_size": q["end"].end - 0.1, "end": q["end"].end + 3.6}


LOOK = ["teaser", "dive", "block", "shells", "pancake", "looks", "old_sea", "under", "penny", "coin", "floor", "one", "young", "rooms", "stays", "millions", "stone", "sea_goes", "cutting", "blocks",
        "stacking", "round", "to_stone", "was_penny", "older", "sphinx", "pyramid", "coin_size", "end"]


def key_times(Q):
    return list(look_times(Q).values())


def main():
    """`python -m episodes.<pkg>.episode stills|look|render|captions|check`, the same as `python -m engine.ep <cmd> <ep>`."""
    from engine.ep import episode_main
    episode_main(__file__)


if __name__ == "__main__":
    main()
