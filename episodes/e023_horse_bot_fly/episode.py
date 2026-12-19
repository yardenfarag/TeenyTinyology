"""Episode 023 — Caramel and Churro: why a horse swallows fly eggs.

Settings:
  C  the front leg and his head, close (caramel.draw at CZ times its size, soft field behind): hook, the lick, scraping, the end
  P  pasture side on, Caramel facing LEFT (so the x-ray looks into his left side, where the stomach lies)
  M  macro: the edge of the coat with the mother fly; then one hair with Churro's egg
  S  inside the stomach: pale first part above, ridge, red acid part below; she hangs head-up from the upper wall
  E  the ground cut open under his droppings
A horse unit is about 3.2 mm (withers 484 = 1.55 m), a fly is 15 mm, a grown young one up to 20 mm, an egg about 1.2 mm.
The dots on the leg are drawn about 3 times too big, or a phone would not show them. Scientific name on the end card only.
Run:
    .venv/Scripts/python -m engine.ep look e023
    .venv/Scripts/python -m engine.ep stills e023
"""
import math
import os

import cairo

from characters import caramel, churro, person
from engine import backgrounds as bg
from engine import style as styles
from engine import text as tx
from engine.core import TAU, Palette, back_out, clamp, ease, ellipse, hexc, lerp, mix, prog, rng, rounded_rect, smooth_path, window
from engine.kit import blinking, brand_plate, card, episode_audio, keyed_cam, lens_on, paint
from engine.scene import Timeline, label, tag
from engine.voice import narrate
from episodes.e023_horse_bot_fly import art
from episodes.e023_horse_bot_fly import scenery as sc
from episodes.e023_horse_bot_fly.script import SCRIPT, SFX

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = "023-yellow-dots-on-a-horses-leg"
INK = hexc("#3a2a1a")
CX = 540
TOP_LABEL_Y = 530              # scene coords (screen + 170)
HX, GY, HS = 615, sc.GROUND, 1.12      # Caramel in the pasture
CZ, CSX, CSY = 3.0, 768, 1140           # whole head in frame, clear of the badge, the pair centred on x 540: the close-up: the knee of the licking pose sits here, at CZ times his size
UP = -math.pi / 2
FLY_S = 0.026                  # a 15 mm fly in horse units (drawn 190 units long)
CASE_S = 1.17                  # the case is drawn this much bigger, so it is as long as she is
BEAN = Palette("#efe0bd", "#fffbe8", "#c9b183", "#6d5730")


def build(style_name):
    st = styles.get(style_name)
    TEASER = 0.9
    track, Q, caps, end = narrate(SCRIPT, os.path.join(HERE, "voice_cache"), t0=TEASER + 0.15)
    DUR = end + 4.9
    tl = Timeline(DUR, captions=caps)
    ctx = {"style": st, "vignette": bg.vignette(), "watermark": True, "fade_in": 0.0}
    q = Q

    # ---------------------------------------------------------------- helpers
    def horse(c, t, x=HX, **kw):
        kw.setdefault("blink", blinking(t, 0.4, 3.3))
        kw.setdefault("breathe", math.sin(t * 1.9))
        kw.setdefault("wind", t)
        kw.setdefault("tail", t * 2.6)
        kw.setdefault("swish", 0.35 + 0.5 * max(0, math.sin(t * 0.9)))
        kw.setdefault("ear", 0.35 + 0.25 * math.sin(t * 1.3))
        c.save()
        c.translate(x, GY)
        c.scale(-HS, HS)
        caramel.draw(c, st, 0, 0, 1, **kw)
        c.restore()

    def at(p, x=HX, graze=0.0, lick=0.0, nod=0.0):
        """A point of his head in pasture coordinates."""
        hx, hy = caramel.head_world(0, 0, 1, p, graze, lick, nod)
        return x - hx * HS, GY + hy * HS

    def body(p, x=HX):
        return x - p[0] * HS, GY + p[1] * HS

    KX, KY = caramel.knee_world(0, 0, 1, 1.0)

    def close(c, t, zoom=1.0, dx=0.0, dy=0.0, **kw):
        """The close-up of his front leg and his head. Returns to_scene(local point)."""
        paint(c, sc.soft_field())
        z = CZ * zoom
        kw.setdefault("blink", blinking(t, 0.4, 3.3))
        kw.setdefault("breathe", math.sin(t * 1.9))
        kw.setdefault("wind", t)
        kw.setdefault("eggs", 1.0)
        kw.setdefault("ear", 0.2)
        c.save()
        c.translate(CSX + dx, CSY + dy)
        c.scale(-z, z)
        c.translate(-KX, -KY)
        caramel.draw(c, st, 0, 0, 1, ink=0.42, hairy=True, egg_size=2.1 * 3.75 / CZ if z < 3.75 else 2.1, shadow=False, **kw)
        c.restore()
        return lambda p: (CSX + dx - (p[0] - KX) * z, CSY + dy + (p[1] - KY) * z)

    def young(c, x, y, s, t, i=0, **kw):
        kw.setdefault("blink", blinking(t, 0.9 * i + 0.5, 2.8))
        kw.setdefault("phase", t * 0.7 + i * 1.3)
        kw.setdefault("ang", UP)
        churro.draw_young(c, st, x, y, s, **kw)

    def fly(c, x, y, s, t, right=True, **kw):
        kw.setdefault("phase", t * 9)
        kw.setdefault("blink", blinking(t, 1.2, 2.9))
        c.save()
        c.translate(x, y)
        c.scale(1 if right else -1, 1)
        churro.draw(c, st, 0, 0, s, **kw)
        c.restore()

    def fly_lens(c, t, L, target, a, curl, look=(0.5, 0.4), mate=None, gone=0.0, left=False):
        LX, LY, LR = L

        def inner(cc):
            paint(cc, sc.soft_field())
            r = rng(9)
            for _ in range(9):                               # the field rushing past: she is flying to the right
                x = LX + LR * 1.4 - ((r.uniform(0, 3) * LR + t * 300) % (LR * 2.8))
                ellipse(cc, x, LY + r.uniform(-0.8, 0.9) * LR, r.uniform(20, 40), 4)
                cc.set_source_rgba(1, 1, 0.95, 0.35)
                cc.fill()
            if mate is not None:                             # a male flies just ahead of her for a while, then away
                k = ease(prog(t, mate, mate + 0.45))
                w = ease(prog(t, gone - 0.5, gone))
                fly(cc, LX + lerp(260, 62, k) + 250 * w + 7 * math.sin(t * 4), LY - 62 - 60 * w + 8 * math.sin(t * 5.2), LR / 235, t + 0.4, male=True, look=(-0.6, 0.6))
                fly(cc, LX - lerp(52, -16, w) + 6 * math.sin(t * 3.3), LY + lerp(62, 22, w) + 7 * math.sin(t * 4.6), LR / lerp(205, 160, w), t, curl=curl,
                    ang=0.05 * math.sin(t * 2.2), look=look)
            else:
                fly(cc, LX + 14 + 6 * math.sin(t * 3.3), LY + 18 + 7 * math.sin(t * 4.6), LR / 152, t, curl=curl, ang=0.05 * math.sin(t * 2.2), look=look)

        def mirrored(cc):
            cc.translate(2 * LX, 0)
            cc.scale(-1, 1)
            inner(cc)
        lens_on(c, t, L, target, mirrored if left else inner, a)

    SPOTS1 = caramel.egg_spots(caramel._fore_pose(1.0, 0.0, None, 0.0))      # the dots, leg forward
    SPOTS0 = caramel.egg_spots(caramel._fore_pose(0.0, 0.0, None, 0.0))      # the dots, leg straight

    # ================================================================== C. the hook
    K0, G0, B0 = q["caramel"].start, q["glue"].start, q["churro"].start

    def s_hook(c, t, ctx):
        near = ease(prog(t, 0.2, q["hook"].word("licked") + 0.2))
        tg = 0.22 + 0.16 * math.sin(t * 3.4) + 0.55 * ease(prog(t, q["hook"].word("waiting"), q["hook"].word("licked") + 0.1))
        to = close(c, t, zoom=lerp(1.0, 1.10, near), dx=4 * near, dy=14 * near, lick=lerp(0.90, 0.97, near) + 0.004 * math.sin(t * 2.1), mouth=0.22 + 0.1 * near,
                   tongue=tg, look=(0.3, 0.5), tongue_curl=0.10 * math.sin(t * 2.4))
        for i in (2, 9, 17, 25, 33, 40):                     # the dots catch the light
            k = window(t, 0.5 + 0.37 * (i % 7), 1.1 + 0.37 * (i % 7), 0.25, 0.3)
            if k > 0:
                x, y = to(SPOTS1[i][:2])
                for a in range(4):
                    ca, sa = math.cos(a * TAU / 4), math.sin(a * TAU / 4)
                    st.line(c, [(x + ca * 9, y - 5 + sa * 9), (x + ca * (9 + 17 * k), y - 5 + sa * (9 + 17 * k))], 3.5, (1, 1, 0.9, 1), 0.9 * k)
        label(c, "These dots are alive", CX, 1570, 1 - ease(prog(t, 0.85, 1.0)), size=62)      # the thumbnail, in the caption's place

    tl.add(s_hook, 0.0, K0 + 0.02)

    # ================================================================== P. who he is, and the fly
    HORSE, FLY, FRONT = q["caramel"].word("horse"), q["caramel"].word("fly"), q["caramel"].word("front")
    STOP = HORSE + 0.15
    WALK = 1.55                                              # seconds per stride
    cam_a = keyed_cam([(K0, 1.0, 540, 1130), (FLY - 0.2, 1.04, 540, 1120), (FRONT + 0.3, 1.56, 345, 1110), (G0, 1.62, 340, 1110)])

    def mother(t):
        k = ease(prog(t, FLY - 0.7, FRONT + 0.1))
        kx, ky = body((208, -175))
        a = (t - FLY) * 3.1
        return (lerp(-60, kx + 6, k) + 70 * (1 - k) * math.sin(a) + 5 * math.sin(t * 6.3),
                lerp(700, ky + 8, k) + 46 * (1 - k) * math.cos(a * 1.2) + 6 * math.sin(t * 8.1))

    def s_caramel(c, t, ctx):
        cam = cam_a(t)
        left = STOP - t                                      # he walks in and comes to rest with square feet
        full = caramel.STRIDE * HS
        dist = max(0.0, left) / WALK * full
        if left < 0.55:                                      # slows down over the last half second
            dist = 0.55 / WALK * full * (max(0.0, left) / 0.55) ** 1.6
        bother = window(t, FLY + 0.3, G0 + 0.1, 0.4, 0.1)
        x = HX + dist
        c.save()
        cam.apply(c)
        paint(c, sc.pasture("summer"))
        fx, fy = mother(t)
        horse(c, t, x, walk=-dist / full if left > 0 else None, gait=ease(prog(left, 0.0, 0.55)),
              lick=0.46 * ease(prog(t, FLY, FRONT + 0.2)), nod=0.03 * math.sin(t * 2),
              swish=0.4 + 0.6 * bother, tail=t * 5, stamp=0.7 * bother * max(0, math.sin((t - FRONT) * 4.2)) if t > FRONT + 0.2 else 0,
              ear=0.35 - 0.8 * bother * (0.5 + 0.5 * math.sin(t * 7)), look=(0.8, 0.7) if t > FLY else (0.1, 0.0))
        if t > FLY - 0.75:
            fly(c, fx, fy, FLY_S * HS * 1.5, t, curl=ease(prog(t, FRONT - 0.2, FRONT + 0.5)))
        paint(c, sc.front_grass("summer"))
        c.restore()
        fly_lens(c, t, (730, 790, 175), cam.screen(fx, fy), window(t, FLY - 0.05, G0 + 0.3, 0.35, 0.01), ease(prog(t, FRONT - 0.2, FRONT + 0.5)))
        tx_, ty_ = cam.screen(*at((20, -60), x))
        tag(c, "Caramel", clamp(tx_, 220, 800), ty_ - 34, window(t, q["caramel"].word("Caramel") - 0.1, FLY - 0.05, 0.25, 0.25), sub="a horse")

    tl.add(s_caramel, K0, G0 + 0.02, transition="cut")

    # ================================================================== M. the mother glues her eggs
    GLUE, TIP, HAIR = q["glue"].word("glues"), q["glue"].word("tip"), q["glue"].word("hair")
    HAIRS = [((905, 560), (720, 800), (455, 905)), ((925, 760), (760, 1010), (500, 1135)), ((900, 1010), (740, 1230), (470, 1345))]      # root, bend, tip
    LAY = [GLUE + 0.15, TIP + 0.05, HAIR + 0.40]
    FS = 1.95

    def on_hair(h, u, sway=0.0):
        (x0, y0), (x1, y1), (x2, y2) = h
        x2, y2 = x2 + sway, y2 + 0.5 * sway
        x = (1 - u) ** 2 * x0 + 2 * u * (1 - u) * x1 + u * u * x2
        y = (1 - u) ** 2 * y0 + 2 * u * (1 - u) * y1 + u * u * y2
        dx, dy = 2 * (1 - u) * (x1 - x0) + 2 * u * (x2 - x1), 2 * (1 - u) * (y1 - y0) + 2 * u * (y2 - y1)
        return x, y, math.atan2(dy, dx)

    def s_glue(c, t, ctx):
        z = lerp(1.0, 1.12, ease(prog(t, G0, B0)))
        c.save()
        c.translate(540, 1080)
        c.scale(z, z)
        c.translate(-540, -1080)
        paint(c, sc.coat_edge())
        spots = [on_hair(h, 0.90)[:2] for h in HAIRS]
        stops = [(spots[0][0] - 260, spots[0][1] - 190)] + spots + [(spots[2][0] - 420, spots[2][1] - 260)]
        n = sum(t > L + 0.22 for L in LAY)                   # eggs finished: she is on her way to the next hair
        t0 = LAY[n - 1] + 0.22 if n else G0 - 0.5
        t1 = LAY[n] - 0.12 if n < 3 else t0 + 1.4
        k = ease(prog(t, t0, t1))
        dip = sum(window(t, L - 0.16, L + 0.16, 0.12, 0.12) for L in LAY)
        curl = clamp(0.80 + 0.20 * dip - (0.55 * ease(prog(t, t0, t0 + 0.6)) if n == 3 else 0))
        ex, ey = churro.tail(curl)
        fx = lerp(stops[n][0], stops[n + 1][0], k) - ex * FS + 4 * math.sin(t * 5.1) * (1 - dip)
        fy = lerp(stops[n][1], stops[n + 1][1], k) - ey * FS - 16 + 14 * dip + 5 * math.sin(t * 6.3) * (1 - dip)
        for i, h in enumerate(HAIRS):
            pts = [on_hair(h, j / 16, 5 * math.sin(t * 1.6 + i)) for j in range(17)]
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            for w_, col in ((8, "#3c220e"), (4.4, "#a4703a")):
                for j, (p0, p1) in enumerate(zip(pts, pts[1:])):
                    c.move_to(p0[0], p0[1])
                    c.line_to(p1[0], p1[1])
                    c.set_source_rgba(*hexc(col))
                    c.set_line_width(w_ * (1 - 0.75 * (j / 16) ** 2))
                    c.stroke()
        def eggs(new):                                       # the one being laid is in front of her, the finished ones hang behind her
            for i, h in enumerate(HAIRS):
                if t > LAY[i] and (t < LAY[i] + 0.30) == new:
                    x, y, a = on_hair(h, 0.90, 5 * math.sin(t * 1.6 + i))
                    churro.draw_egg(c, st, x, y, 0.46 * back_out(prog(t, LAY[i], LAY[i] + 0.22)), ang=a - math.pi / 2)
        eggs(False)
        fly(c, fx, fy, FS, t, curl=curl, look=(0.2, 0.8), ang=-0.04 + 0.03 * math.sin(t * 2))
        eggs(True)
        c.restore()
        label(c, "one fly can lay hundreds", CX, TOP_LABEL_Y, window(t, TIP - 0.15, B0 + 0.05, 0.3, 0.1), size=40)

    tl.add(s_glue, G0, B0 + 0.02, transition="cut")

    # ================================================================== M. Churro in her egg
    CH, R0, RDY, BUT, SHUT = q["churro"].word("Churro"), q["ready"].start, q["ready"].word("ready"), q["ready"].word("stays"), q["ready"].word("shut")
    N0, WARM, MOIST, RUB, I0 = q["need"].start, q["need"].word("warmth"), q["need"].word("moisture"), q["need"].word("rub"), q["itch"].start

    def egg_world(c, t):
        """Behind the hero hair: other hairs and eggs, out of focus."""
        paint(c, sc.soft_field())
        r = rng(51)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for i in range(40):
            x, tilt = r.uniform(-120, 1200), r.uniform(60, 330)
            w_, sw = r.uniform(9, 20), 26 * math.sin(t * 1.3 + i)
            if 380 < x + 0.1 * tilt < 720:
                continue
            for dw, a in ((2.2, 0.07), (1.5, 0.10), (0.9, 0.16)):
                c.move_to(x + tilt, -40)
                c.curve_to(x + tilt * 0.8, 700, x + tilt * 0.4, 1300, x - tilt * 0.5 + sw, 2260)
                c.set_source_rgba(*hexc("#8a5a2c" if i % 2 else "#6b401c")[:3], a)
                c.set_line_width(w_ * dw)
                c.stroke()
            if i % 3 == 0:
                yy = r.uniform(500, 1600)
                for k, a in ((1.15, 0.12), (1.0, 0.2), (0.8, 0.26)):
                    ellipse(c, x + tilt * (0.75 - 0.5 * (yy - 500) / 1100), yy, 46 * k, 112 * k, 0.12)
                    c.set_source_rgba(*hexc("#f2df96")[:3], a)
                    c.fill()

    def chip(c, x, y, k, kind, t):
        """A round cream picture: 0 warm breath, 1 a drop, 2 a tongue rubbing."""
        if k <= 0:
            return
        s = back_out(min(1, k))
        c.save()
        c.translate(x, y)
        c.scale(s, s)
        c.arc(0, 7, 104, 0, TAU)
        c.set_source_rgba(0.2, 0.1, 0.05, 0.14)
        c.fill()
        c.arc(0, 0, 100, 0, TAU)
        c.set_source_rgba(*hexc("#fdf4e0"))
        c.fill()
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        if kind == 0:
            g = cairo.RadialGradient(0, 0, 6, 0, 0, 92)
            g.add_color_stop_rgba(0, 1, 0.62, 0.30, 0.75)
            g.add_color_stop_rgba(1, 1, 0.75, 0.45, 0)
            c.set_source(g)
            c.arc(0, 0, 92, 0, TAU)
            c.fill()
            for j in (-1, 0, 1):
                o = 6 * math.sin(t * 4 + j)
                smooth_path(c, [(j * 34 + o, 46), (j * 34 - 12 + o, 18), (j * 34 + 12 - o, -14), (j * 34 - o, -46)])
                c.set_source_rgba(*hexc("#d9582a"))
                c.set_line_width(11)
                c.stroke()
        elif kind == 1:
            by = 4 * math.sin(t * 3)
            c.translate(0, by)
            c.move_to(0, -60)
            c.curve_to(14, -24, 42, 0, 42, 24)
            c.curve_to(42, 50, 22, 64, 0, 64)
            c.curve_to(-22, 64, -42, 50, -42, 24)
            c.curve_to(-42, 0, -14, -24, 0, -60)
            c.set_source_rgba(*hexc("#7dbbd6"))
            c.fill_preserve()
            c.set_source_rgba(*hexc("#2f6684"))
            c.set_line_width(5)
            c.stroke()
            ellipse(c, -15, 24, 8, 16, 0.3)
            c.set_source_rgba(1, 1, 1, 0.8)
            c.fill()
        else:
            o = 14 * math.sin(t * 6)
            c.arc(0, 0, 97, 0, TAU)
            c.clip()
            caramel.draw_tongue(c, caramel._fine(st, 1.0), -150 + o, 26, -0.10, 200, 36, -0.22)
            for j in (0, 1):
                st.line(c, [(-20 + 34 * j + o, -48), (10 + 34 * j + o, -56)], 6, hexc("#b9737a"), 0.8)
        c.restore()

    def s_egg(c, t, ctx):
        k_in = ease(prog(t, B0, B0 + 0.9))
        out = ease(prog(t, N0 - 0.35, N0 + 0.5))
        s = lerp(lerp(1.4, 3.35, k_in) + 0.5 * prog(t, B0 + 0.9, N0 - 0.3), 2.75, out)
        ex, ey = CX, lerp(1010, 860, out)
        see = ease(prog(t, B0 + 0.25, CH + 0.1))
        tries = [RDY + 0.35, BUT + 0.05, SHUT - 0.02]
        push = sum(window(t, T, T + 0.34, 0.12, 0.16) for T in tries)
        shift = 1.5 * math.sin(t * 40) * push
        c.save()
        egg_world(c, t)
        nt = prog(t, R0 - 0.05, RDY + 0.35)                  # one slow night passes, the moon going over
        night = math.sin(math.pi * nt) ** 0.8 if 0 < nt < 1 else 0.0
        if night > 0:
            c.save()
            c.set_operator(cairo.OPERATOR_MULTIPLY)
            c.set_source_rgba(*mix(hexc("#ffffff"), hexc("#8d97cc"), night)[:3], 1)
            c.paint()
            c.restore()
            mx, my = lerp(250, 1010, nt), 560 - 130 * math.sin(math.pi * nt)
            g = cairo.RadialGradient(mx, my, 30, mx, my, 190)
            g.add_color_stop_rgba(0, 1, 1, 0.92, 0.75 * night)
            g.add_color_stop_rgba(1, 1, 1, 0.92, 0)
            c.set_source(g)
            c.arc(mx, my, 190, 0, TAU)
            c.fill()
            c.arc(mx, my, 52, 0, TAU)
            c.set_source_rgba(1, 1, 0.97, night)
            c.fill()
        c.push_group()
        c.save()
        c.translate(ex, ey)
        c.rotate(0.045 * math.sin(t * 1.5))
        churro.draw_hair(c, -13 * s / 3, -1400, 118 * s, w=8.5 * s)

        def inner(cc):
            grow = ease(prog(t, R0, RDY))                    # a week or so: she fills the egg
            young(cc, 1 + 2.5 * math.sin(t * 1.9), lerp(14, 8, grow) - 7 * push, churro.EGG_IN * lerp(0.80, 1.0, grow), t, 0, grown=0.0,
                  bend=lerp(0.5, 0.28, grow) * math.sin(t * 2.3) * (1 - push), look=(0.0, -0.9) if push > 0.2 or R0 + 1.2 < t < SHUT + 0.3 else (0.0, 0.1),
                  happy=0.6 if t < SHUT or t > WARM else -0.45, ang=UP + 0.05 * math.sin(t * 1.1) + 0.02 * shift)
        churro.draw_egg(c, st, shift, 0, s, see=see, inner=inner, push=push)
        c.restore()
        c.set_operator(cairo.OPERATOR_ATOP)
        c.set_source_rgba(0.20, 0.25, 0.48, 0.42 * night)
        c.paint()
        c.pop_group_to_source()
        c.paint()
        c.restore()
        tag(c, "Churro", ex, ey - 66 * s - 24, window(t, CH - 0.1, R0 - 0.1, 0.25, 0.25), sub="a horse bot fly, not hatched yet")
        for j, T in enumerate((WARM, MOIST, RUB)):
            chip(c, 270 + 270 * j, 1300, prog(t, T - 0.05, T + 0.3), j, t)

    tl.add(s_egg, B0, I0 + 0.02, transition="cut")

    # ================================================================== P. the itch
    ITCHY, K1, IN0 = q["itch"].word("itchy"), q["lick"].start, q["inside"].start
    cam_i = keyed_cam([(I0, 1.12, 500, 1060), (ITCHY, 1.25, 470, 1080), (K1 + 0.1, 1.80, 370, 1130)])

    def s_itch(c, t, ctx):
        lk = ease(prog(t, ITCHY - 0.1, K1 + 0.15))
        it = window(t, I0 + 0.1, ITCHY + 0.5, 0.15, 0.3)
        c.save()
        cam_i(t).apply(c)
        paint(c, sc.pasture("summer"))
        horse(c, t, lick=0.96 * lk, stamp=0.8 * it * max(0, math.sin((t - I0) * 7)) * (1 - lk), ear=0.35 - 1.0 * it, eggs=1.0, egg_size=2.0,
              nod=0.10 * it * math.sin(t * 22) * (1 - lk), look=(0.7, 0.8), happy=-0.2, swish=1.0, tail=t * 5, mouth=0.2 * ease(prog(t, K1 - 0.3, K1)))
        paint(c, sc.front_grass("summer"))
        c.restore()

    tl.add(s_itch, I0, K1 + 0.02, transition="cut")

    # ================================================================== C. the lick
    def s_lick(c, t, ctx):
        sw = prog(t, K1, IN0) * 2.35                         # two long strokes down the leg and a third begun
        ph = sw % 1.0
        down = ease(ph / 0.72) if ph < 0.72 else 1 - ease((ph - 0.72) / 0.28)
        out = 0.40 + (0.62 * math.sin(math.pi * ph / 0.8) ** 0.7 if ph < 0.8 else 0.0)
        reach = lerp(-270, -120, ease(prog(sw, 0.12, 0.72)))

        def keep(i):                                         # licked dots are opened: only empty shells stay on the hairs
            return -1 if SPOTS1[i][1] < reach else 1.0
        close(c, t, zoom=1.06, dx=2, dy=12, lick=0.985, nod=lerp(-0.55, 0.50, down), mouth=0.38, tongue=out, tongue_curl=lerp(0.55, -0.35, down),
              tongue_ang=lerp(0.15, 0.5, down), blink=0.8 < sw < 1.9, look=(0.4, 0.6), egg_keep=keep, ear=0.0)

    tl.add(s_lick, K1, IN0 + 0.02, transition="cut")

    # ================================================================== M. the lid opens
    OPENS, CARRY, M0 = q["inside"].word("opens"), q["inside"].word("carries"), q["month"].start

    def s_open(c, t, ctx):
        s, ex, ey = 2.75, 620, 1010
        touch = ease(prog(t, IN0 - 0.1, OPENS - 0.25))
        STEP = CARRY + 0.30
        go = ease(prog(t, STEP, M0 + 0.45))
        rub = window(t, OPENS - 0.45, OPENS + 0.15, 0.2, 0.25)
        tx_ = lerp(-500, ex - 34, touch) + 16 * math.sin(t * 13) * rub - 1000 * go       # the front edge of the tongue, low on the egg
        ty_ = lerp(1180, ey + 300, touch) + 34 * math.sin(t * 6.5) * rub - 160 * go
        ta = 0.10 + 0.04 * math.sin(t * 2)
        lid = back_out(prog(t, OPENS - 0.02, OPENS + 0.25))
        up = ease(prog(t, OPENS + 0.12, CARRY + 0.02))       # out of the top, head first
        over = ease(prog(t, CARRY - 0.05, STEP))             # over the rim and down on to the wet tongue
        z = lerp(1.0, 1.10, ease(prog(t, IN0, CARRY)))
        c.save()
        c.translate(540, 1080)
        c.scale(z, z)
        c.translate(-540, -1080)
        egg_world(c, t)
        EY = lerp(8, -92, up)
        c.save()
        c.translate(ex, ey)
        c.rotate(0.07 * rub * math.sin(t * 13))
        churro.draw_hair(c, -12, -1400, 118 * s, w=8.5 * s)

        def inner(cc):
            if over <= 0:
                young(cc, 1 + 2 * math.sin(t * 9) * up, EY - 5 * rub * (1 - up), churro.EGG_IN, t, 0, grown=0.0, look=(-0.4, -0.7), happy=0.8,
                      bend=0.25 * math.sin(t * 8) * up)
        churro.draw_egg(c, st, 0, 0, s, see=1.0, inner=inner, lid=lid, push=0.6 * window(t, OPENS - 0.4, OPENS, 0.15, 0.05))
        c.restore()
        art.big_tongue(c, st, tx_, ty_, t, ang=ta)
        if over > 0:
            p0, p1, p2 = (ex + 3, ey - 92 * s), (ex - 120, ey - 400), (tx_ - 190, ty_ - 250)
            x = (1 - over) ** 2 * p0[0] + 2 * over * (1 - over) * p1[0] + over * over * p2[0]
            y = (1 - over) ** 2 * p0[1] + 2 * over * (1 - over) * p1[1] + over * over * p2[1]
            young(c, x, y, churro.EGG_IN * s, t, 0, grown=0.0, ang=UP - 0.75 * over + 0.10 * math.sin(t * 9) * (over < 1),
                  bend=0.45 * math.sin(t * 8), happy=0.9, look=(-0.5, 0))
        c.restore()

    tl.add(s_open, IN0, M0 + 0.02, transition="cut")

    # ================================================================== P. his mouth, cut open
    BUR, GUMS, SWAL, A0 = q["month"].word("burrows"), q["month"].word("gums"), q["month"].word("swallows"), q["acid"].start
    cam_m = keyed_cam([(M0, 2.7, 235, 800), (GUMS, 2.95, 240, 790), (SWAL, 2.8, 250, 810), (A0, 2.8, 265, 830)])
    ROUTE = [(168, 30), (140, 30), (112, 32), (96, 24), (84, 18), (84, 20), (70, 30), (44, 38), (30, 56)]

    def teeth(cc):
        for k in range(6):                                   # the long grinding teeth, set in the gums above and below
            x, yu, yl = 72 + 13 * k, 17.5 - 1.1 * k, 53 - 2.6 * k
            for y0, y1 in ((yu - 2, yu + 8.5), (yl - 8, yl + 3)):
                cc.move_to(x, y0)
                cc.line_to(x + 11.5, y0 - 1.2)
                cc.line_to(x + 11.5, y1 - 1.2)
                cc.line_to(x, y1)
                cc.close_path()
                cc.set_source_rgba(*hexc("#fbf0d8"))
                cc.fill_preserve()
                cc.set_source_rgba(*hexc("#a0805c"))
                cc.set_line_width(0.9)
                cc.stroke()

    def spot_m(t):
        if t < SWAL:
            return caramel.path_at(ROUTE, 0.10 * ease(prog(t, M0, BUR)) + 0.52 * ease(prog(t, BUR, GUMS + 0.15)))
        return caramel.path_at(ROUTE, lerp(0.62, 1.0, ease(prog(t, SWAL - 0.02, SWAL + 0.5))))

    def s_mouth(c, t, ctx):
        cam = cam_m(t)
        p = spot_m(t)
        nod = 0.05 * math.sin(t * 1.7) - 0.22 * window(t, SWAL, SWAL + 0.6, 0.2, 0.3)

        def cut(cc):
            teeth(cc)
            cc.arc(p[0], p[1], 1.6, 0, TAU)                  # Churro at her true size: a speck
            cc.set_source_rgba(*churro.NEWB.light)
            cc.fill_preserve()
            cc.set_source_rgba(*churro.NEWB.line)
            cc.set_line_width(0.6)
            cc.stroke()
        c.save()
        cam.apply(c)
        paint(c, sc.pasture("summer"))
        horse(c, t, nod=nod, cut=cut, cut_alpha=ease(prog(t, M0 + 0.05, M0 + 0.5)), happy=0.4, ink=0.6, look=(0.2, 0.3),
              blink=blinking(t, 0.9, 2.2) or SWAL < t < SWAL + 0.35)
        c.restore()
        L = LX, LY, LR = (728, 1272, 186)
        gum = ease(prog(t, GUMS - 0.25, GUMS + 0.2))
        sw = ease(prog(t, SWAL - 0.1, SWAL + 0.15))

        def inner(cc):
            cc.set_source_rgba(*mix(hexc("#e58f90"), hexc("#d9777f"), gum))
            cc.paint()
            r = rng(23)
            for i in range(26):                              # the strands of the tongue slide by as she tunnels
                y = LY - LR - 20 + (i * LR * 0.085 + t * 105) % (2.21 * LR)        # she is tunnelling upwards: they stream down past her
                x0 = LX - LR - 60 + r.uniform(0, 200)
                smooth_path(cc, [(x0 - 200, y), (x0, y + 7), (x0 + 180, y - 5), (x0 + 420, y + 5), (x0 + 600, y)])
                cc.set_source_rgba(*hexc("#f4b4b2" if i % 2 else "#c4656c")[:3], 0.38)
                cc.set_line_width(r.uniform(6, 13))
                cc.stroke()
            if gum > 0:                                      # a tooth standing in the gum
                yy = LY - LR * 1.1 - 220 * (1 - gum)
                cc.move_to(LX + 70, yy)
                cc.curve_to(LX + 66, yy + 130, LX + 90, yy + 190, LX + 112, yy + 196)
                cc.line_to(LX + LR + 40, yy + 196)
                cc.line_to(LX + LR + 40, yy)
                cc.close_path()
                cc.set_source_rgba(*hexc("#fbf0d8"))
                cc.fill_preserve()
                cc.set_source_rgba(*hexc("#a0805c"))
                cc.set_line_width(5)
                cc.stroke()
            wob = math.sin(t * 5)
            cc.set_line_cap(cairo.LINE_CAP_ROUND)
            for w_, col in ((96, "#a8444f"), (78, "#7c2c38")):       # her burrow, open behind her
                cc.move_to(LX - 4, LY - 24)
                cc.curve_to(LX - 8, LY + 60, LX - 30, LY + 110, LX - 60, LY + LR + 60)
                cc.set_source_rgba(*hexc(col))
                cc.set_line_width(w_)
                cc.stroke()
            if sw > 0:                                       # spit carries her off, down the throat
                cc.rectangle(LX - LR, LY - LR, 2 * LR, 2 * LR)
                cc.set_source_rgba(*hexc("#b9505a")[:3], sw)
                cc.fill()
                for i in range(12):
                    y = LY - LR + ((r.uniform(0, 400) + t * 620) % 420)
                    ellipse(cc, LX + r.uniform(-150, 150), y, 9, 13)
                    cc.set_source_rgba(1, 0.95, 0.95, 0.5)
                    cc.fill()
            young(cc, LX + 4 * wob, LY + 4 - 8 * abs(wob) * (1 - sw) + 330 * ease(prog(t, SWAL + 0.15, SWAL + 0.8)), 0.94, t, 0,
                  grown=0.10 * ease(prog(t, M0, SWAL)), bend=0.4 * math.sin(t * 5), ang=UP + 0.12 * wob, happy=0.7,
                  look=(0.0, -0.8) if t < SWAL else (0.0, 0.9))
        lens_on(c, t, L, cam.screen(*at(p, HX, 0, 0, nod)), inner, window(t, M0 + 0.35, SWAL + 0.95, 0.4, 0.2))

    tl.add(s_mouth, M0, A0 + 0.02, transition="cut")

    # ================================================================== P. down to the stomach
    FIRST, NOACID, G1 = q["acid"].word("first"), q["acid"].word("makes"), q["grip"].start
    SX, SY = body(caramel.STOMACH)
    cam_s = keyed_cam([(A0, 2.1, SX - 30, SY + 30), (G1, 2.75, SX - 14, SY + 40)])

    def s_xray(c, t, ctx):
        cam = cam_s(t)
        glow = window(t, FIRST - 0.1, G1 + 0.3, 0.3, 0.1) * (0.65 + 0.35 * math.sin((t - FIRST) * 7))
        x, y = caramel.STOMACH

        def belly(cc):
            smooth_path(cc, [(x + 30, y - 34), (x + 2, y - 43), (x - 29, y - 29), (x - 38, y + 0), (x - 12, y - 1), (x + 20, y + 1), (x + 46, y - 4),
                             (x + 38, y - 14)], closed=True)
            cc.set_source_rgba(1, 1, 0.9, 0.75 * glow)
            cc.set_line_width(5)
            cc.stroke()
            for i in range(9):                               # acid, only from the red part
                u = (t * 0.7 + i * 0.37) % 1.0
                cc.arc(x - 22 + 9.5 * i, y + 34 - 20 * u, 2.4 * (1 - 0.5 * u), 0, TAU)
                cc.set_source_rgba(*hexc("#ffd9a8")[:3], 0.9 * math.sin(math.pi * u))
                cc.fill()
            if t > A0 + 1.05:                                # she lands among others in the pale part
                for i, (dx, dy) in enumerate(((4, -9), (-11, -8), (20, -10))):
                    cc.arc(x + dx, y + dy + 0.8 * math.sin(t * 3 + i), 2.3, 0, TAU)
                    cc.set_source_rgba(*hexc("#c4586a"))
                    cc.fill()
        c.save()
        cam.apply(c)
        paint(c, sc.pasture("summer"))
        horse(c, t, belly_alpha=ease(prog(t, A0 - 0.2, A0 + 0.25)), belly=belly, gulp=prog(t, A0 + 0.05, A0 + 1.1), swish=0.5, ink=0.85)
        paint(c, sc.front_grass("summer"))
        c.restore()
        k = window(t, G1 - 2.5, G1 + 0.02, 0.3, 0.01)
        px, py = cam.screen(*body((x + 24, y + 28)))
        st.line(c, [(px, py + 10), (px, 1405)], 4, hexc("#7a343c"), 0.9 * k)
        label(c, "only this part makes acid", CX, 1440, k, size=38)

    tl.add(s_xray, A0, G1 + 0.02, transition="cut")

    # ================================================================== S. inside the stomach
    HOOKS, SPINES, W0 = q["grip"].word("hooks"), q["grip"].word("spines"), q["winter"].start
    GROWS, BEANW, S0 = q["winter"].word("grows"), q["winter"].word("bean"), q["sign"].start
    THOUGH, LARGE, V0 = q["sign"].word("though"), q["sign"].word("large"), q["spring"].start
    CROWD = [(84, 0.98), (206, 1.16), (336, 1.04), (1006, 1.04)]
    SMALL = 0.15                                             # what she and the others measure when they arrive, next to full grown
    WIDE = [(540 + (x - 540) * 1.10, s * 1.02) for x, s in CROWD]
    BIG = 2.05                                               # Churro, full grown, in the stomach scenes

    def acid(c, t):
        for i in range(16):                                  # slow bubbles in the red part only
            r = rng(900 + i)
            u = (t * r.uniform(0.10, 0.22) + r.random()) % 1.0
            x, y, rad = r.uniform(20, 1060), lerp(1960, sc.RIDGE + 70, u), r.uniform(7, 20)
            c.arc(x + 10 * math.sin(t + i), y, rad, 0, TAU)
            c.set_source_rgba(1, 0.86, 0.72, 0.30 * math.sin(math.pi * u))
            c.fill_preserve()
            c.set_source_rgba(1, 0.95, 0.9, 0.55 * math.sin(math.pi * u))
            c.set_line_width(2.5)
            c.stroke()

    def hang(c, t, x, s, i, grown=1.0, hold=1.0, dy=0.0, **kw):
        """One of them, hooks in the upper wall, body hanging down."""
        sw = 0.05 * math.sin(t * 1.5 + i * 1.7) * hold
        y0 = sc.ceil_y(x) - 5 * s
        young(c, x + math.sin(-sw) * 104 * s, y0 + 104 * s + dy, s, t, i, grown=grown, hold=hold, ang=UP + sw, bend=0.12 * math.sin(t * 1.2 + i), **kw)

    def dimple(c, x, s, k=1.0):
        ellipse(c, x, sc.ceil_y(x) + 2, 34 * s * k, 11 * s * k)
        c.set_source_rgba(*hexc("#b9776a")[:3], 0.55 * k)
        c.fill()

    def stomach_at(c, t, z, fy, sore=0):
        c.save()
        c.translate(540, fy)
        c.scale(z, z)
        c.translate(-540, -fy)
        paint(c, sc.stomach(sore))
        acid(c, t)

    Z0 = 1.10
    GL = (540, 1010, 262)

    def s_grip(c, t, ctx):
        """The wall at true size, all of them still tiny; the glass shows how she holds on."""
        up = ease(prog(t, G1 - 0.2, HOOKS - 0.15))
        hold = clamp(prog(t, HOOKS - 0.08, HOOKS + 0.16))
        wag = math.sin(t * 9) * (1 - up)
        stomach_at(c, t, lerp(1.0, Z0, ease(prog(t, G1, W0))), 900)
        for i, (x, s) in enumerate(WIDE):
            dimple(c, x, s * SMALL)
            hang(c, t, x, s * 1.05 * SMALL, i + 1, grown=0.28, face=False)
        hang(c, t, 540, BIG * SMALL, 0, grown=0.28, hold=hold, dy=90 * (1 - up), face=False)
        c.restore()
        LX, LY, LR = GL
        wall = LY - 150
        s = 1.62
        tug = 5 * window(t, HOOKS + 0.1, HOOKS + 0.7, 0.15, 0.3) * math.sin(t * 9)

        def inner(cc):
            g = cairo.LinearGradient(0, LY - LR, 0, LY + LR)
            for u, col in ((0, "#d98f78"), (0.16, "#eec6ab"), (0.22, "#f1d6bd"), (1, "#eccbb0")):
                g.add_color_stop_rgba(u, *hexc(col))
            cc.set_source(g)
            cc.paint()
            r = rng(37)
            for _ in range(9):
                x, y, L = r.uniform(LX - LR, LX + LR), r.uniform(LY - 90, LY + LR), r.uniform(80, 170)
                smooth_path(cc, [(x - L, y), (x - L / 3, y - 9), (x + L / 3, y + 7), (x + L, y - 4)])
                cc.set_source_rgba(*hexc("#d9ab8f")[:3], 0.45)
                cc.set_line_width(12)
                cc.stroke()
            smooth_path(cc, [(LX - LR - 20, wall - 4), (LX - 120, wall + 5), (LX, wall), (LX + 130, wall + 6), (LX + LR + 20, wall - 3)])
            cc.set_source_rgba(*hexc("#a8685c")[:3], 0.8)
            cc.set_line_width(7)
            cc.stroke()
            ellipse(cc, LX, wall + 2, 34 * s * hold, 11 * s * hold + 0.1)
            cc.set_source_rgba(*hexc("#b9776a")[:3], 0.6 * hold)
            cc.fill()
            y_top = wall - 8 + 104 * s
            young(cc, LX + 14 * wag, lerp(y_top + 260, y_top, up) + tug, s, t, 0, grown=0.28, hold=hold,
                  ang=UP + 0.10 * wag + 0.04 * math.sin(t * 1.6), bend=0.35 * wag, happy=0.8)
            for j in range(5):                               # the light runs down the rows of spines
                k = window(t, SPINES - 0.35 + 0.12 * j, SPINES + 0.25 + 0.12 * j, 0.12, 0.25)
                for sg in (-1, 1):
                    if k > 0:
                        st.line(cc, [(LX + sg * 66, y_top - 10 + 32 * j), (LX + sg * (72 + 32 * k), y_top - 10 + 32 * j + 10 * k)], 5, (1, 1, 0.92, 1), 0.95 * k)
        lens_on(c, t, GL, (540, sc.ceil_y(540) + 34), inner, window(t, G1 - 0.3, W0 + 1, 0.3, 0.1))

    tl.add(s_grip, G1, W0 + 0.02, transition="cut")

    def snow(c, t, n=90):
        r = rng(71)
        for i in range(n):
            v = r.uniform(60, 130)
            x = (r.uniform(0, 1080) + 26 * math.sin(t * 0.8 + i)) % 1080
            y = 170 + (r.uniform(0, 1920) + t * v) % 1920
            c.arc(x, y, r.uniform(2.5, 6), 0, TAU)
            c.set_source_rgba(1, 1, 1, 0.85)
            c.fill()

    def breath(c, t, x, y):
        for j in range(5):
            u = (t * 0.55 + j * 0.2) % 1.0
            ellipse(c, x - 70 * u - 8, y + 26 * u - 14 * u * u, 8 + 30 * u, 6 + 17 * u)
            c.set_source_rgba(1, 1, 1, 0.38 * (1 - u) * min(1, u * 6))
            c.fill()

    cam_w = keyed_cam([(W0, 1.10, 520, 1060), (GROWS, 1.28, 470, 1030)])

    def s_winter(c, t, ctx):
        nod = 0.25 + 0.05 * math.sin(t * 1.5)
        c.save()
        cam_w(t).apply(c)
        paint(c, sc.pasture("winter"))
        horse(c, t, winter=1.0, nod=nod, swish=0.15, happy=0.4, ear=0.2 + 0.2 * math.sin(t * 2.2))
        paint(c, sc.front_grass("winter"))
        breath(c, t, *at(caramel.NOSTRIL, HX, 0, 0, nod))
        c.restore()
        snow(c, t)

    tl.add(s_winter, W0, GROWS - 0.16, transition="cut")

    def bean(c, x, y, s):
        """A pale bean, for size."""
        def path(cc):
            smooth_path(cc, [(-34, -92), (6, -100), (40, -66), (50, 0), (40, 66), (6, 100), (-34, 92), (-40, 56), (-20, 20), (-16, 0), (-20, -22), (-42, -58)],
                        closed=True)
        c.save()
        c.translate(x, y)
        c.scale(s, s)
        path(c)
        c.set_source_rgba(*BEAN.base)
        c.fill()
        st.part(c, path, BEAN, 6, -20, 70, seed=2480)
        ellipse(c, -19, 0, 6, 18, 0)
        c.set_source_rgba(*hexc("#8a6a3c")[:3], 0.8)
        c.fill()
        c.restore()

    SIZEW, SPECK = q["winter"].word("size"), q["winter"].word("speck")

    def s_grow(c, t, ctx):
        z = lerp(Z0, 1.12, ease(prog(t, GROWS - 0.2, BEANW)))
        g = ease(prog(t, SPECK - 0.15, BEANW + 0.05))        # from the size she had on arrival
        k = lerp(SMALL, 1.0, g)
        stomach_at(c, t, z, 900)
        for i, (x, s) in enumerate(WIDE):
            dimple(c, x, s * k)
            hang(c, t, x, s * 1.05 * k, i + 1, grown=lerp(0.28, 1.0, g), happy=0.7, face=g > 0.25)
        dimple(c, 540, 1.8 * k)
        hang(c, t, 540, BIG * k * (1 + 0.02 * math.sin(t * 9) * (1 - g)), 0, grown=lerp(0.28, 1.0, g), happy=0.9)
        c.restore()
        kb = back_out(prog(t, BEANW - 0.15, BEANW + 0.20))
        if kb > 0:                                           # a bean on a card beside her, the same length
            by = 900 + (sc.ceil_y(540) + 104 * BIG - 900) * z
            c.save()
            c.translate(812, by)
            c.scale(kb, kb)
            for off, a in ((16, 0.06), (10, 0.08), (5, 0.10)):
                rounded_rect(c, -116 - off / 2, -262 + off / 2, 232 + off, 524 + off, 44)
                c.set_source_rgba(0.25, 0.12, 0.06, a)
                c.fill()
            rounded_rect(c, -116, -262, 232, 524, 44)
            c.set_source_rgba(*hexc("#fdf4e0"))
            c.fill()
            bean(c, 0, 0, BIG * z)
            c.restore()
        ring = (1 - ease(prog(t, SPECK + 0.1, SPECK + 0.45))) * ease(prog(t, GROWS - 0.16, GROWS))
        if ring > 0:                                         # still a speck, ringed so it can be found
            c.arc(540, 900 + (sc.ceil_y(540) + 28 - 900) * z, 66, 0, TAU)
            c.set_source_rgba(1, 0.99, 0.9, 0.95 * ring)
            c.set_line_width(6)
            c.stroke()
        label(c, "up to 2 cm long", CX, 1290, window(t, SIZEW - 0.05, S0 + 0.1, 0.25, 0.05), size=40)

    tl.add(s_grow, GROWS - 0.16, S0 + 0.02, transition="cut")

    cam_n = keyed_cam([(S0, 1.06, 540, 1110), (THOUGH, 1.2, 520, 1060)])

    def s_sign(c, t, ctx):
        """He is fine: snow on the ground, hay to eat, tail going."""
        gr, nod = 0.94, 0.05 * math.sin(t * 3.5)
        c.save()
        cam_n(t).apply(c)
        paint(c, sc.pasture("winter"))
        horse(c, t, graze=gr, winter=1.0, chew=t * 7, swish=0.5, happy=0.9, ear=0.3 + 0.4 * math.sin(t * 2.4), blink=blinking(t, 0.2, 2.3), nod=nod)
        r = rng(15)
        mx = at((190, 24), HX, gr)[0]
        for _ in range(240):                                 # a heap of hay under his nose
            dx = r.gauss(0, 62)
            x, y, a, L = mx + dx, GY + 22 - r.random() * 64 * math.exp(-(dx / 74) ** 2), r.uniform(-0.5, 0.5), r.uniform(24, 60)
            st.line(c, [(x - math.cos(a) * L / 2, y - math.sin(a) * L / 2), (x + math.cos(a) * L / 2, y + math.sin(a) * L / 2)], r.uniform(2, 4),
                    hexc(r.choice(("#c9b25e", "#a8954a", "#dcc97c", "#8f8a48"))), 0.95)
        paint(c, sc.front_grass("winter"))
        c.restore()
        snow(c, t, 40)

    tl.add(s_sign, S0, THOUGH, transition="cut")

    MANY = []
    r_ = rng(88)
    for row, (y0, n) in enumerate(((0, 13), (205, 11), (390, 9))):
        for i in range(n):
            MANY.append((row, (i + 0.5 + 0.5 * (row % 2)) * 1140 / n - 30 + r_.uniform(-14, 14), y0 + r_.uniform(-18, 18), r_.uniform(0.62, 0.84), r_.random()))

    def s_many(c, t, ctx):
        z = lerp(1.28, 1.0, ease(prog(t, THOUGH - 0.1, V0)))
        stomach_at(c, t, z, 900)
        raw = ease(prog(t, LARGE + 0.15, LARGE + 1.1))       # the raw places come after them
        if raw > 0:
            c.set_source_surface(sc.stomach(1), 0, 0)
            c.paint_with_alpha(raw)
            acid(c, t)
        more = prog(t, THOUGH, LARGE + 0.45)
        for row, x, dy, s, u in MANY:
            k = 1.0 if u < 0.3 and row == 0 else back_out(prog(more, 0.75 * u, 0.75 * u + 0.2))
            if k <= 0:
                continue
            if row == 0:
                dimple(c, x, s * k)
                hang(c, t, x, s * k, int(x), happy=0.0)
            else:
                sw = 0.15 * math.sin(t * 2.6 + x)
                ellipse(c, x, sc.CEIL + dy, 34 * s * k, 15 * s * k)
                c.set_source_rgba(*hexc("#9c3f3e")[:3], 0.75 * min(1, k))
                c.fill()
                young(c, x - math.sin(sw) * 104 * s, sc.CEIL + dy + 100 * s * k, s * k, t, int(x), grown=1.0, hold=1.0, ang=UP + sw, happy=0.0)
        c.restore()
        label(c, "in another horse", CX, 424, window(t, THOUGH + 0.05, V0 + 0.05, 0.25, 0.05), size=40)

    tl.add(s_many, THOUGH, V0 + 0.02, transition="cut")

    # ================================================================== S / P. spring: out
    LETS, LEAVES, DROP, E0 = q["spring"].word("lets"), q["spring"].word("leaves"), q["spring"].word("droppings"), q["soil"].start

    def s_letgo(c, t, ctx):
        stomach_at(c, t, lerp(1.10, 1.2, ease(prog(t, V0, LEAVES))), 960)
        for i, (x, s) in enumerate(WIDE):
            dimple(c, x, s)
            hang(c, t, x, s * 1.05, i + 1, happy=0.7)
        dimple(c, 540, 1.8)
        T = LETS + 0.12
        k = max(0.0, t - T)
        hang(c, t, 540 + 6 * window(t, T - 0.5, T, 0.15, 0.05) * math.sin(t * 26), BIG, 0, hold=1 - ease(prog(t, T - 0.1, T + 0.1)),
             dy=260 * k * k + 150 * k, happy=0.9, look=(0, 0.8) if t > T else (0, 0))
        c.restore()

    tl.add(s_letgo, V0, LEAVES - 0.10, transition="cut")

    cam_d = keyed_cam([(LEAVES - 0.1, 1.35, 700, 1120), (DROP + 0.2, 1.9, 800, 1240), (E0, 2.3, 830, 1290)])
    TX = HX + 268 * HS
    FALLS = [DROP - 0.42 + 0.12 * i for i in range(10)]
    LAND = [(0, 0), (27, 2), (-25, 1), (50, 3), (12, -18), (-13, -17), (36, -16), (1, -34), (24, -34), (12, -50)]

    def s_out(c, t, ctx):
        c.save()
        cam_d(t).apply(c)
        paint(c, sc.pasture("spring"))
        for i, T in enumerate(FALLS):                        # they land behind his hind feet, one on the other
            if t >= T:
                u = clamp((t - T) / 0.40)
                x, y = lerp(TX - 8, TX + 34 + LAND[i][0], u), lerp(GY - 398 * HS, GY + 4 + LAND[i][1], u * u)
                art.dropping(c, st, x, y, 0.30, 0.6 * i + 2 * (1 - u), i)
                if i == 9:                                   # she is in the last one
                    young(c, x - 5, y - 6, 0.07, t, 0, grown=1.0, ang=-2.4 + 0.2 * math.sin(t * 6), face=False)
        horse(c, t, raise_tail=window(t, LEAVES - 0.2, E0 + 0.5, 0.35, 0.01), swish=0.1, happy=0.4, ear=0.1 + 0.4 * math.sin(t * 2), graze=0.15)
        paint(c, sc.front_grass("spring"))
        c.restore()

    tl.add(s_out, LEAVES - 0.10, E0 + 0.02, transition="cut")

    # ================================================================== E. the ground under the droppings
    TURNS, BECOME, LOOKS, OW = q["soil"].word("turns"), q["soil"].word("fly"), q["soil"].word("looking"), q["owners"].start
    GB, PK, YS = 1120, 1.75, 0.80                            # where the pile stands; its size; her size beside it
    HOLE = (655, GB + 4)
    UL = (540, 1338, 178)
    FLIES = BECOME + 0.02

    def s_soil(c, t, ctx):
        """The pile from above ground; what happens in the soil under it is seen through the glass."""
        dig = prog(t, E0 - 0.15, E0 + 0.65)
        swap = TURNS - 0.30
        c.save()
        z = lerp(1.0, 1.06, ease(prog(t, E0, LOOKS)))
        c.translate(540, 1100)
        c.scale(z, z)
        c.translate(-540, -1100)
        paint(c, sc.lawn(GB))
        for i, (dx, dy, k, a) in enumerate(art.PILE):
            art.dropping(c, st, 540 + dx * PK * 0.92, GB + 22 + dy * PK * 0.92, k * PK * 1.04, a, i)
        c.save()                                             # below this line she is in the ground
        c.rectangle(0, 0, 1080, GB + 14)
        c.clip()
        if dig < 1:
            young(c, HOLE[0] + 5 * math.sin(t * 13), lerp(GB - 62, GB + 110, ease(dig)), YS, t, 0, grown=1.0, ang=math.pi / 2 - 0.12, happy=0.7,
                  bend=0.3 * math.sin(t * 10))
        out = prog(t, FLIES, FLIES + 0.75)
        if out > 0:                                          # up through the grass, and up the side of the pile
            e = ease(out)
            p0, p1, p2 = (HOLE[0], GB + 110), (HOLE[0] + 70, GB - 190), (560, GB - 408)
            x = (1 - e) ** 2 * p0[0] + 2 * e * (1 - e) * p1[0] + e * e * p2[0]
            y = (1 - e) ** 2 * p0[1] + 2 * e * (1 - e) * p1[1] + e * e * p2[1]
            spread = ease(prog(t, FLIES + 0.40, FLIES + 0.85))
            lift = ease(prog(t, FLIES + 0.85, LOOKS + 0.35))
            fly(c, x + 60 * lift, y - 120 * lift, 1.0, t, fly=spread if spread > 0.25 else 0.0, wings=max(0.15, spread),
                ang=lerp(UP, -0.08, ease(prog(e, 0.45, 1.0))), curl=0.15)
        c.restore()
        paint(c, sc.lawn_front(GB))
        c.restore()
        LX, LY, LR = UL
        op = ease(prog(t, BECOME - 0.30, BECOME - 0.02))

        def inner(cc):
            g = cairo.LinearGradient(0, LY - LR, 0, LY + LR)
            g.add_color_stop_rgba(0, *hexc("#7a5638"))
            g.add_color_stop_rgba(1, *hexc("#553822"))
            cc.set_source(g)
            cc.paint()
            r = rng(41)
            for _ in range(70):
                ellipse(cc, r.uniform(LX - LR, LX + LR), r.uniform(LY - LR, LY + LR), r.uniform(4, 13), r.uniform(3, 8), r.uniform(0, 3))
                cc.set_source_rgba(*hexc(r.choice(("#8d6746", "#4b3220", "#a37c57")))[:3], 0.6)
                cc.fill()
            for k, col in ((1.0, "#3a2516"), (0.88, "#24160c")):       # the hollow she has made, wider than she is
                ellipse(cc, LX, LY, 112 * k, 158 * k)
                cc.set_source_rgba(*hexc(col))
                cc.fill()
            if t < swap:
                young(cc, LX + 3 * math.sin(t * 6), LY + 4, 1.12, t, 0, grown=1.0, ang=UP + 0.05 * math.sin(t * 5), bend=0.22 * math.sin(t * 6), happy=0.8)
            else:
                pop = 1 + 0.10 * window(t, swap, swap + 0.3, 0.06, 0.22)
                churro.draw_case(cc, st, LX, LY + 2, CASE_S * 1.12 * pop, ang=UP, open_=op)
                fl = window(t, swap - 0.01, swap + 0.3, 0.02, 0.26)
                if fl > 0:
                    cc.set_source_rgba(1, 0.98, 0.86, 0.5 * fl)
                    cc.paint()
        lens_on(c, t, UL, (HOLE[0], GB + 10), inner, window(t, E0 + 0.35, BECOME + 0.32, 0.25, 0.22))
        label(c, "3 to 5 weeks later", CX, 424, window(t, swap, LOOKS + 0.1, 0.25, 0.05), size=40)

    tl.add(s_soil, E0, LOOKS + 0.02, transition="cut")

    cam_l = keyed_cam([(LOOKS, 1.0, 540, 1130), (OW, 1.5, 400, 1180)])

    def s_seek(c, t, ctx):
        cam = cam_l(t)
        k = ease(prog(t, LOOKS + 0.1, q["soil"].word("leg") + 0.25))        # in under his belly, clear of his head
        kx, ky = body((196, -170))
        fx = lerp(kx + 190, kx + 10, k) + 20 * math.sin(t * 2.6) * (1 - 0.8 * k)
        fy = lerp(ky + 40, ky, k) + 18 * math.cos(t * 3.3) * (1 - 0.7 * k)
        gr = 0.9
        c.save()
        cam.apply(c)
        paint(c, sc.pasture("summer"))
        horse(c, t, graze=gr, chew=t * 6, grass=0.8, swish=0.7, tail=t * 3.2, ear=0.2 + 0.4 * math.sin(t * 3))
        fly(c, fx, fy, FLY_S * HS * 1.5, t, right=False)
        paint(c, sc.front_grass("summer"))
        c.restore()
        fly_lens(c, t, (700, 800, 170), cam.screen(fx, fy), window(t, LOOKS - 0.4, OW + 0.3, 0.2, 0.01), 0.2, (0.8, 0.2), mate=LOOKS - 0.3, gone=LOOKS + 1.95, left=True)
        label(c, "first she finds a mate", CX, TOP_LABEL_Y, window(t, LOOKS - 0.1, LOOKS + 2.05, 0.1, 0.2), size=40)

    tl.add(s_seek, LOOKS, OW + 0.02, transition="cut")

    # ================================================================== C. what people do
    SCR, VET, N1 = q["owners"].word("scrape"), q["owners"].word("vet"), q["end"].start
    MISSED = min(range(len(SPOTS0)), key=lambda i: abs(SPOTS0[i][1] + 160) + abs(SPOTS0[i][0] - 172) * 2)
    STROKES = [(SCR - 0.35, SCR + 0.30, -262.0, -165.0), (SCR + 0.55, SCR + 1.15, -262.0, -70.0)]

    def s_scrape(c, t, ctx):
        y_loc, done = -262.0, -400.0
        for j, (a, b, ya, yb) in enumerate(STROKES):
            if t >= a:
                y_loc = lerp(ya, yb, ease(prog(t, a, b)))
                done = max(done, y_loc)
        a2 = STROKES[1][0]
        if STROKES[0][1] < t < a2:                           # back up for the second stroke
            y_loc = lerp(-165, -262, ease(prog(t, STROKES[0][1], a2)))
        to = close(c, t, zoom=1.375, dx=-136, lick=0.0, ear=0.3, egg_far=False, egg_keep=lambda i: 0.0 if SPOTS0[i][1] < done and i != MISSED else 1.0)
        r = rng(5)
        for j, (x0, y0, _) in enumerate(SPOTS0):             # the scraped eggs drop away
            v = r.uniform(0.2, 1.6)
            T = next((a + (b - a) * prog(y0, ya, yb) for a, b, ya, yb in STROKES if y0 <= yb), None)
            if j == MISSED or T is None or not 0 < t - T < 0.9:
                continue
            u = t - T
            x, y = to((x0, y0))
            ellipse(c, x - 60 * u * v, y + 60 + 900 * u * u, 6, 12, 6 * u + j)
            c.set_source_rgba(*caramel.EGG[:3], 1 - u)
            c.fill()
        kx, ky = to((178, y_loc))
        kx += 8 * math.sin(t * 2)
        art.fist(c, st, kx - 180, ky - 18, 1.0)              # the arm leaves by the left edge
        art.knife(c, st, kx + 6, ky, 1.05, 0.10)
        art.fist(c, st, kx - 180, ky - 18, 1.0, front=True)

    tl.add(s_scrape, OW, VET - 0.12, transition="cut")

    VX = 905
    cam_v = keyed_cam([(VET - 0.1, 1.45, 500, 1000), (N1, 1.62, 485, 975)])

    def s_vet(c, t, ctx):
        nod = 0.05 * math.sin(t * 1.8) + 0.12
        give = ease(prog(t, VET - 0.1, VET + 0.5))
        c.save()
        cam_v(t).apply(c)
        paint(c, sc.pasture("summer"))
        horse(c, t, VX, nod=nod, mouth=0.30 * give, happy=0.4, ear=0.4 + 0.2 * math.sin(t * 2), look=(0.6, 0.6))
        lx, ly = at((150, 34), VX, 0, 0, nod)
        art.vet(c, st, 300, GY + 6, 0.25, t, blinking(t, 1.3, 2.7), (lerp(lx - 60, lx + 2, give), lerp(ly + 50, ly + 4, give)))
        paint(c, sc.front_grass("summer"))
        c.restore()

    tl.add(s_vet, VET - 0.12, N1 + 0.02, transition="cut")

    # ================================================================== C. the one they missed
    DOT, ITCH = q["end"].word("dot"), q["end"].word("itch")
    Y1 = q["end"].end + 1.0

    def s_missed(c, t, ctx):
        lk = lerp(0.80, 0.95, ease(prog(t, DOT + 0.3, ITCH + 0.35)))
        to = close(c, t, zoom=lerp(1.0, 1.08, ease(prog(t, N1, Y1))), dx=lerp(72, 2, (lk - 0.80) / 0.15), dy=lerp(72, 8, (lk - 0.80) / 0.15), lick=lk, egg_far=False, egg_keep=lambda i: 1.15 if i == MISSED else 0.0,
                   mouth=0.25 * ease(prog(t, ITCH - 0.2, ITCH + 0.4)), tongue=0.5 * ease(prog(t, ITCH + 0.1, ITCH + 0.7)), look=(0.4, 0.7),
                   nod=-0.25 * (1 - ease(prog(t, DOT, ITCH))))
        x, y = to(caramel.egg_spots(caramel._fore_pose(lk, 0.0, None, 0.0))[MISSED][:2])
        k, on = 0.55 + 0.45 * math.sin((t - DOT) * 5), ease(prog(t, N1 + 0.05, DOT + 0.1))
        for a in range(8):                                   # the dot that was missed glints
            ca, sa = math.cos(a * TAU / 8), math.sin(a * TAU / 8)
            L = (40 if a % 2 == 0 else 22) * k
            st.line(c, [(x + ca * 16, y + sa * 20), (x + ca * (16 + L), y + sa * (20 + L))], 5, (1, 1, 0.88, 1), 0.95 * on)

    tl.add(s_missed, N1, Y1 + 0.02, transition="cut")

    # ================================================================== end card
    def s_end(c, t, ctx):
        card(c)
        ta = ease(prog(t, Y1 + 0.1, Y1 + 0.5))
        young(c, 300, 560 + 4 * math.sin(t * 2.2), 1.75, t, 1, grown=1.0, bend=0.2 * math.sin(t * 1.7), happy=0.9)
        fly(c, 720, 560 + 12 * math.sin(t * 3), 1.75, t, right=False, curl=0.35)
        sub = hexc("#8a5a3a")
        tx.center(c, "Gasterophilus intestinalis", CX, 850, 60, INK, alpha=ta, italic=True)
        tx.center(c, "a horse bot fly", CX, 908, 38, sub, alpha=ta * 0.9, italic=True)
        tx.center(c, "its young grow up in the stomach of a horse", CX, 970, 34, sub, alpha=ta * 0.9, italic=True)
        brand_plate(c, CX, 1160, ease(prog(t, Y1 + 0.2, Y1 + 0.7)))
        c.restore()

    tl.add(s_end, Y1, DUR + 0.1, transition="cut")

    # ================================================================== audio
    moods = [(0.0, "playful"), (K0, "cozy"), (G0, "curious"), (B0, "playful"), (R0, "curious"), (I0, "playful"), (M0, "curious"),
             (A0, "mystery"), (G1, "playful"), (W0, "wonder"), (S0, "cozy"), (THOUGH, "quiet"), (V0, "wonder"), (E0, "curious"),
             (OW, "cozy"), (N1, "playful"), (Y1, "finale")]
    return tl, ctx, episode_audio(DUR, Q, SCRIPT, SFX, track, moods), Q


LOOK = ["teaser", "licked", "walk_in", "horse", "front_legs", "glue", "hundreds", "churro", "egg", "week", "shut", "needs", "itchy", "lick",
        "opens", "carries", "burrow", "gums", "swallow", "xray", "no_acid", "holds", "spines", "winter", "speck", "bean", "no_sign", "many",
        "lets_go", "droppings", "case", "fly", "looking", "scrape", "vet", "missed", "end"]


def look_times(Q):
    q = Q
    return dict(zip(LOOK, [
        0.0, q["hook"].word("licked") + 0.3, q["caramel"].start + 0.3, q["caramel"].word("horse") + 0.4, q["glue"].start - 0.2,
        q["glue"].word("glues") + 0.2, q["glue"].end + 0.5, q["churro"].word("Churro") + 0.4, q["churro"].end, q["ready"].start + 0.8,
        q["ready"].word("shut") + 0.1, q["need"].end + 0.2, q["itch"].end + 0.2, q["lick"].start + 0.45, q["inside"].word("opens") + 0.3,
        q["inside"].word("carries") + 0.3, q["month"].word("burrows") + 0.4, q["month"].word("gums") + 0.3, q["month"].word("swallows") + 0.3,
        q["acid"].start + 0.5, q["acid"].end, q["grip"].word("hooks") + 0.5, q["grip"].word("spines") + 0.2, q["winter"].word("winter"),
        q["winter"].word("grows") + 0.2, q["winter"].end + 0.3, q["sign"].word("sign"), q["sign"].end, q["spring"].word("lets") + 0.5,
        q["spring"].end + 0.2, q["soil"].word("turns"), q["soil"].word("fly") + 0.5, q["soil"].end + 0.3, q["owners"].word("scrape") + 0.2,
        q["owners"].end, q["end"].end, q["end"].end + 3.0]))


def key_times(Q):
    return list(look_times(Q).values())


def main():
    """`python -m episodes.<pkg>.episode stills|look|render|captions|check` — same as `python -m engine.ep <cmd> <ep>`."""
    from engine.ep import episode_main
    episode_main(__file__)


if __name__ == "__main__":
    main()
