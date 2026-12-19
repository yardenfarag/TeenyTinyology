"""Episode 027: Biscuit, Jelly and Linguini. Why dogs shouldn't eat slugs.

Settings:
  G  the back garden (scenery.garden, ground GY), by day, at dusk and by night
  L  the lawn at Jelly's height (scenery.lawn, ground LY)
  F  inside Jelly's foot (scenery.slug_flesh)
  I  inside Biscuit: the gut, his x-ray (art.insides), the heart map, the air sacs
  R  the living room · V the vet's room · M the map
True size: 1 cm is about 7.5 of Biscuit's units, so Jelly is drawn 11 to 13 cm long beside him and Linguini (2 cm) is a thread
in the heart map; her face is shown through the magnifying glass. Jelly faces right, so its breathing hole (right side) shows.
Linguini is not the heartworm of e003 (Dilly): the two are set side by side on the ruler card. Latin names: end card only.
Run:
    .venv/Scripts/python -m engine.ep look e027
"""
import math
import os

import cairo

from characters import dilly, jelly, linguini, person, poppy
from engine import backgrounds as bg
from engine import style as styles
from engine import text as tx
from engine.core import TAU, Palette, back_out, clamp, ease, ellipse, hexc, lerp, mix, prog, rng, rounded_rect, smooth_path, window
from engine.kit import Cam, blinking, brand_plate, card, drift, episode_audio, keyed_cam, lens, lens_on, paint
from engine.scene import Timeline, label, sparkles, tag
from engine.voice import narrate
from episodes.e027_dog_lungworm import art
from episodes.e027_dog_lungworm import scenery as sc
from episodes.e027_dog_lungworm.script import SCRIPT, SFX

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = "027-why-dogs-shouldnt-eat-slugs"
INK = hexc("#3a2a1a")
CX = 540
TOP_LABEL_Y = 530
GY, LY = sc.GY, sc.LY
JS = 0.235                                   # Jelly beside Biscuit (an 11 to 14 cm slug)


def build(style_name):
    st = styles.get(style_name)
    TEASER = 0.9
    track, Q, caps, end = narrate(SCRIPT, os.path.join(HERE, "voice_cache"), t0=TEASER + 0.15)
    DUR = end + 4.4
    tl = Timeline(DUR, captions=caps)
    ctx = {"style": st, "vignette": bg.vignette(), "watermark": True, "fade_in": 0.0}
    q = Q

    # ------------------------------------------------------------------ the actors
    def dog(c, t, x, y=GY, s=1.0, **kw):
        kw.setdefault("eyes", 0.0 if blinking(t, 0.3, 3.3) else 1.0)
        kw.setdefault("breathe", math.sin(t * 1.9))
        kw.setdefault("tail", t * 8)
        kw.setdefault("ear", 0.25 * math.sin(t * 1.7))
        art.draw_dog(c, st, x, y, s, t=t, **kw)

    def lying(c, t, x, y, s, **kw):
        kw.setdefault("eyes", 0.0 if blinking(t, 0.8, 3.0) else 1.0)
        kw.setdefault("breathe", math.sin(t * 1.5))
        kw.setdefault("tail", t * 5)
        art.draw_lie(c, st, x, y, s, **kw)

    def muzzle(x, y, s, low=0.0, p=(128, 46)):
        return art.ear_world(x, y, s, low, p=p)

    def slug(c, t, x, y, s, **kw):
        kw.setdefault("blink", False)
        kw.setdefault("phase", t * 2.2)
        kw.setdefault("stretch", 0.28 * math.sin(t * 1.5))
        jelly.draw(c, st, x, y, s, **kw)

    def larva(c, t, x, y, s, **kw):
        kw.setdefault("blink", blinking(t, 1.0, 2.9))
        kw.setdefault("uncurl", 0.42 + 0.14 * math.sin(t * 1.3))
        kw.setdefault("ang", 0.85)
        linguini.draw_larva(c, st, x, y, s, t=t, **kw)

    def flesh_view(c, t, x, y, r, s=1.0, look=(0.0, 0.0), happy=0.6):
        """What the glass shows inside Jelly."""
        c.save()
        c.translate(x - 540 * 0.62, y - 1060 * 0.62)
        c.scale(0.62, 0.62)
        paint(c, sc.slug_flesh())
        c.restore()
        larva(c, t, x + 4 * math.sin(t * 1.1), y + 4 * math.sin(t * 1.7), s, look=look, happy=happy)

    def tuft(c, t, x, y, h, n=13, seed=4, spread=52, pull=0.0):
        r = rng(seed)
        for i in range(n):
            dx, hh, ln = r.uniform(-spread, spread), h * r.uniform(0.6, 1.0), r.uniform(-0.45, 0.45)
            sc.blade(c, x + dx, y + r.uniform(-6, 14), hh, ln, r.uniform(11, 17), mix(hexc("#5d8f38"), hexc("#93c463"), r.random()), bend=5 * math.sin(t * 1.6 + i) - 40 * pull)

    def worm(cx, cy, L, t, ang=0.0, **kw):
        """linguini.wave measured from the middle of the body instead of the head."""
        return linguini.wave(cx + L * 0.47 * math.cos(ang), cy + L * 0.47 * math.sin(ang), L, t, ang=ang, **kw)

    def drop_shadow_dot(c, x, y, r, a):
        g = cairo.RadialGradient(x, y, 0, x, y, r)
        g.add_color_stop_rgba(0, 1, 0.93, 0.62, 0.95 * a)
        g.add_color_stop_rgba(0.35, 1, 0.83, 0.45, 0.55 * a)
        g.add_color_stop_rgba(1, 1, 0.8, 0.4, 0)
        c.set_source(g)
        c.arc(x, y, r, 0, TAU)
        c.fill()

    # ================================================================== A. nose to nose
    JE0 = q["jelly"].start - 0.15
    WORM, ENDUP, HEART = q["why"].word("worm"), q["why"].word("end"), q["why"].word("heart")
    DX, DS = 392, 1.05
    nose = muzzle(DX, GY, DS, 1.0, p=(150, 30))
    JX = nose[0] + 4                                        # right under his nose: the two faces make one pair on the centre line
    cam_a = keyed_cam([(0.0, 2.45, nose[0] - 80, GY - 108), (WORM - 0.55, 2.62, nose[0] - 74, GY - 110), (ENDUP - 0.1, 1.0, 540, 1130)])

    def s_open(c, t, ctx):
        cam = cam_a(t)
        up = ease(prog(t, WORM - 0.35, ENDUP + 0.1))
        sniff = 0.05 * math.sin(t * 9) * (1 - up)
        c.save()
        cam.apply(c)
        paint(c, sc.garden())
        slug(c, t, JX + 3 * min(t, 4), GY + 14, JS * 1.15, lift=0.35 * (1 - up) + 0.1 * math.sin(t * 2), tent=1 - 0.30 * max(0, math.sin(t * 2.6)) * (1 - up), look=(-0.6, -0.4))
        xa = ease(prog(t, ENDUP - 0.1, ENDUP + 0.5))

        def over(cc):
            hx, hy = art.HEART_C
            drop_shadow_dot(cc, hx, hy - 4, 92 + 10 * math.sin(t * 7), 0.75 * ease(prog(t, HEART - 0.15, HEART + 0.2)))
        dog(c, t, DX, s=DS, low=clamp(1 - up + sniff), happy=0.8, xray=(lambda cc: art.insides(cc, st, t, over=over)) if xa > 0 else None, xa=xa, look=(0.3, 0.5 * (1 - up)))
        sc.front_grass(c, t, y=GY + 48, h=(22, 44), n=76)
        c.restore()
        jw = cam.screen(JX, GY - 8)
        L = (850, 600, 150)
        lens_on(c, t, L, jw, lambda cc: flesh_view(cc, t, L[0], L[1], L[2], 0.62, look=(-0.5, 0.3)), ease(prog(t, WORM - 0.1, WORM + 0.3)))
        label(c, "The worm inside some slugs", CX, TOP_LABEL_Y, window(t, -1, q["why"].start - 0.12, 0.1, 0.2), size=54)

    tl.add(s_open, 0.0, JE0 + 0.05, transition="cut")

    # ================================================================== B. Jelly, by day
    FX0 = q["jelly"].word("slug") + 0.42
    JT = q["jelly"].word("Jelly")

    def glide(t, t0, x0, v=46, s=1.0):
        """A slug glides: the body stretches and gathers, the foot never jumps."""
        return x0 + (t - t0) * v

    cam_b = keyed_cam([(JE0, 1.0, 540, 1130), (FX0, 1.14, 560, 1150)])

    def s_jelly(c, t, ctx):
        cam = cam_b(t)
        c.save()
        cam.apply(c)
        paint(c, sc.lawn())
        x = glide(t, JE0, 420, 58)
        jelly.trail(c, [(-60, LY + 8), (100, LY + 10), (x - 260, LY + 8), (x - 60, LY + 6)], 0.9, 24, t)
        slug(c, t, x, LY + 4, 1.42, lift=0.30 + 0.12 * math.sin(t * 1.8), happy=0.8, blink=False, look=(0.3 * math.sin(t), 0.1))
        sc.front_grass(c, t, y=LY + 250, h=(120, 230), n=20, seed=8, col=("#4f7d2f", "#6b9c43"))
        c.restore()
        hx, hy = cam.screen(*jelly.head_world(x, LY + 4, 1.42, lift=0.3))
        tag(c, "Jelly", 470, 1000, window(t, JE0 + 0.02, FX0 + 0.1, 0.2, 0.05), size=58, sub="can grow to 15 centimetres")
        sparkles(c, hx, hy - 60, t, JT, r=190, n=9, r0=0.5)

    tl.add(s_jelly, JE0, FX0 + 0.05, transition="cut")

    # ================================================================== C. a few weeks ago: the fox
    EA0 = q["jelly"].word("ate") - 0.30

    def s_fox(c, t, ctx):
        c.save()
        cam = keyed_cam([(FX0, 1.16, 500, 1180), (EA0, 1.26, 560, 1190)])(t)
        cam.apply(c)
        paint(c, sc.garden(True))
        d = (t - FX0) * 430
        fs = 0.88
        x = 395 + d
        art.droppings(c, 345, GY + 16, 0.50, pal=("#4a3a34", "#6c5a52", "#241b22"))
        art.draw_fox(c, st, x, GY - 8, fs, d / fs + 40, t=t)
        slug(c, t, 190 + 12 * (t - FX0), GY + 22, 0.22)
        sc.front_grass(c, t, y=GY + 66, h=(26, 54), n=70, night=True)
        c.restore()

    tl.add(s_fox, FX0, EA0 + 0.05, transition="cut")

    # ================================================================== D. what Jelly ate
    LI0 = q["linguini"].start - 0.15
    BW = q["fox"].word("baby")
    cam_d = keyed_cam([(EA0, 1.0, 540, 1130), (BW - 0.2, 1.20, 570, 1150), (LI0, 1.36, 590, 1130)])

    def s_eat(c, t, ctx):
        cam = cam_d(t)
        c.save()
        cam.apply(c)
        paint(c, sc.lawn(True))
        x = 330 + 16 * ease(prog(t, EA0, EA0 + 0.8))
        art.droppings(c, 806, LY + 22, 2.9, pal=("#4a3a34", "#74615a", "#241b22"))
        slug(c, t, x, LY + 6, 1.30, down=0.62 + 0.05 * math.sin(t * 5), munch=0.5 + 0.5 * math.sin(t * 8.5), stretch=0.1 * math.sin(t * 1.4), happy=0.7, look=(0.4, 0.5))
        c.restore()
        L = (600, 740, 205)

        def inner(cc):
            g = cairo.RadialGradient(L[0], L[1], 20, L[0], L[1], L[2])
            g.add_color_stop_rgba(0, *hexc("#a98560"))
            g.add_color_stop_rgba(1, *hexc("#6a4c34"))
            cc.set_source(g)
            cc.paint()
            r = rng(71)
            for _ in range(90):
                ellipse(cc, L[0] + r.uniform(-210, 210), L[1] + r.uniform(-210, 210), r.uniform(8, 34), r.uniform(6, 18), r.uniform(0, 3))
                cc.set_source_rgba(*hexc(r.choice(("#8a6746", "#5c4230", "#b89470", "#7a5a3e")))[:3], 0.5)
                cc.fill()
            for i, (dx, dy, a, s) in enumerate(((-84, -78, 0.4, 1.0), (52, -96, -0.5, 0.95), (-20, 4, 0.1, 1.15), (98, 24, 1.1, 0.95), (-104, 72, -0.7, 1.0), (28, 108, 0.3, 1.0))):
                linguini.draw_baby(cc, *drift(t + i * 1.7, L[0] + dx, L[1] + dy, 9, 7, 1.5), s * 1.05, t + i * 0.7, a + 0.25 * math.sin(t * 1.4 + i))
        lens_on(c, t, L, cam.screen(790, LY - 30), inner, ease(prog(t, BW - 0.5, BW - 0.1)))
        label(c, "each a third of a millimetre long", CX, 1060, window(t, q["fox"].start - 0.18, LI0 + 0.1, 0.2, 0.05), size=39)

    tl.add(s_eat, EA0, LI0 + 0.05, transition="cut")

    # ================================================================== E. Linguini
    WA0 = q["wait"].word("she") - 0.10
    LT, HA = q["linguini"].word("Linguini"), q["linguini"].word("thinner")

    def s_ling(c, t, ctx):
        cam = keyed_cam([(LI0, 1.25, 540, 1030), (HA - 0.3, 1.18, 540, 1030), (HA + 0.4, 1.0, 540, 1030)])(t)
        c.save()
        cam.apply(c)
        c.save()
        c.translate(540, 1060)
        c.rotate(0.03 * math.sin(t * 0.8))
        c.scale(1.07, 1.07)
        c.translate(-540 + 8 * math.sin(t * 0.9), -1060)
        paint(c, sc.slug_flesh())
        c.restore()
        hair = ease(prog(t, HA - 0.15, HA + 0.5))
        if hair > 0:                                         # a human hair, 3.6 times as thick as she is
            c.save()
            c.translate(540, 1290 + 560 * (1 - hair))
            c.rotate(-0.10)
            w = 228
            g = cairo.LinearGradient(0, -w / 2, 0, w / 2)
            for o, col in ((0, "#4a3020"), (0.18, "#7a5436"), (0.40, "#a87a52"), (0.62, "#74502f"), (1, "#3a2416")):
                g.add_color_stop_rgba(o, *hexc(col))
            c.rectangle(-800, -w / 2 + 14, 1600, w)
            c.set_source_rgba(0.35, 0.18, 0.08, 0.25)
            c.fill()
            c.rectangle(-800, -w / 2, 1600, w)
            c.set_source(g)
            c.fill()
            c.rectangle(-800, -w / 2, 1600, w)
            c.clip()
            r = rng(9)
            for i in range(46):                              # the scales of a hair, like roof tiles
                x = -800 + i * 36
                c.move_to(x, -w / 2)
                c.curve_to(x + 26 + r.uniform(-8, 8), -w / 4, x + 8 + r.uniform(-10, 10), w / 4, x + 30, w / 2)
                c.set_source_rgba(*hexc("#2c1a10")[:3], 0.45)
                c.set_line_width(3)
                c.stroke()
            c.restore()
        k = back_out(prog(t, LI0 - 0.1, LI0 + 0.4))
        larva(c, t, 540 + 10 * math.sin(t * 1.2), 960 + 8 * math.sin(t * 1.7), (1.75 + 0.35 * k), happy=0.85, look=(0.1 * math.sin(t * 2), 0.5 * hair))
        c.restore()
        tag(c, "Linguini", 540, 720, window(t, LI0 + 0.05, HA + 0.02, 0.2, 0.12), size=58, sub="half a millimetre long, for now")
        label(c, "a human hair, to scale", CX, 1290, window(t, HA + 0.2, WA0 + 0.2, 0.25, 0.05), size=39)
        sparkles(c, 540, 930, t, LT, r=300, n=9, r0=0.55)

    tl.add(s_ling, LI0, WA0 + 0.05, transition="cut")

    # ================================================================== F. Biscuit tastes everything
    DI0 = q["digest"].start - 0.12
    FOXW, DOGW = q["wait"].word("fox"), q["wait"].word("dog")
    BT, TASTE = q["biscuit"].word("Biscuit"), q["biscuit"].word("tastes")
    GR, DOWN, WITH = q["grass"].word("grass"), q["grass"].word("goes"), q["grass"].word("with")
    X1, X2 = 345, 455
    TX = muzzle(X2, GY, 1.0, 1.0, p=(150, 46))[0] + 24       # the tuft he tears, with Jelly on the near blades
    JF = (TX + 50, GY + 8)
    BALL = (muzzle(X1, GY, 1.0, 1.0, p=(150, 30))[0] + 40, GY - 34)
    cam_f = keyed_cam([(WA0, 1.28, 760, 1220), (FOXW - 0.6, 1.35, 760, 1220), (FOXW + 0.1, 1.0, 540, 1130), (TASTE - 0.5, 1.0, 540, 1130), (TASTE + 0.1, 1.20, 600, 1190),
                       (GR - 0.55, 1.16, 600, 1190), (GR + 0.1, 2.40, TX - 78, 1285), (WITH + 0.1, 2.40, TX - 78, 1275), (WITH + 0.75, 1.30, TX - 180, 1130)])
    W0, W1 = DOGW - 0.75, BT - 0.15                           # he trots in ...
    W2, W3 = TASTE + 0.85, GR - 0.12                          # ... and walks on to the grass

    def dog_x(t):
        a = prog(t, W0, W1)
        a = a * (2 - a) * 0.5 + a * 0.5                      # slows down at the end
        return lerp(lerp(-420, X1, a), X2, ease(prog(t, W2, W3)))

    def s_yard(c, t, ctx):
        cam = cam_f(t)
        c.save()
        cam.apply(c)
        paint(c, sc.garden())
        k = prog(t, FOXW - 0.45, FOXW + 2.1)                 # the fox trots along the fence, far off
        if 0 < k < 1:
            art.draw_fox(c, st, 120 + 1150 * k, 1196, 0.44, 1150 * k / 0.44, night=0.0, t=t)
        x = dog_x(t)
        walking = window(t, W0 - 0.1, W1, 0.01, 0.25) + window(t, W2, W3, 0.2, 0.2)
        roll = ease(prog(t, TASTE + 0.45, TASTE + 1.9))
        bx = BALL[0] + 700 * roll
        if t < DOGW + 8:
            c.save()
            st.shadow(c, bx, GY + 2, 44, 8, 0.25)
            c.restore()
            art.ball(c, st, bx, BALL[1], 36, 700 * roll / 36)
        low_ball = ease(prog(t, TASTE - 0.55, TASTE - 0.05)) * (1 - ease(prog(t, TASTE + 0.7, TASTE + 1.1)))
        low_grass = ease(prog(t, GR - 0.5, GR + 0.02)) * (1 - ease(prog(t, WITH - 0.05, WITH + 0.5)))
        low = max(low_ball, low_grass)
        bite = ease(prog(t, GR - 0.1, GR + 0.12)) * (1 - 0.75 * ease(prog(t, GR + 0.2, GR + 0.45)))
        tug = math.sin((t - GR) * 13) * window(t, GR + 0.35, DOWN + 0.1, 0.1, 0.1)
        take = ease(prog(t, DOWN - 0.15, WITH))              # Jelly goes in with the blades it sits on
        mz = muzzle(x, GY, 1.0, low, p=(122, 62))
        eaten = t > WITH
        if not eaten:
            jx, jy = lerp(JF[0], mz[0] - 6, take), lerp(JF[1], mz[1] + 12, take)
            tuft(c, t, TX, GY + 14, 112 * (1 - 0.45 * ease(prog(t, DOWN - 0.15, WITH - 0.1))), pull=0.4 * tug + 0.6 * prog(t, GR + 0.2, DOWN))
            slug(c, t, jx, jy, JS * (1 - 0.35 * take), tent=1 - 0.8 * prog(t, GR + 0.2, GR + 0.5), hump=0.75 * ease(prog(t, GR + 0.25, GR + 0.7)), alpha=1 - prog(t, WITH - 0.1, WITH), shadow=take < 0.1, look=(-0.5, -0.3))
        else:
            tuft(c, t, TX, GY + 14, 48)

        def blades(cc):                                      # torn grass hanging from his mouth
            a = window(t, GR + 0.1, WITH + 0.75, 0.15, 0.25)
            if a <= 0:
                return
            r = rng(12)
            ln = 1 - 0.75 * ease(prog(t, WITH - 0.05, WITH + 0.6))
            for i in range(8):
                px = 62 + i * 9
                L_ = r.uniform(46, 88) * ln
                cc.move_to(px, 48)
                cc.curve_to(px + 8, 60, px + 10 + 6 * math.sin(t * 9 + i), 50 + L_ * 0.7, px + r.uniform(-12, 22), 52 + L_)
                cc.set_source_rgba(*mix(hexc("#5d8f38"), hexc("#93c463"), r.random())[:3], a)
                cc.set_line_width(9)
                cc.set_line_cap(cairo.LINE_CAP_ROUND)
                cc.stroke()
        chewing = window(t, WITH, WITH + 0.9, 0.05, 0.2)
        d = x + 420
        dog(c, t, x, low=low, dist=d, walking=clamp(walking), happy=0.9, tongue=0.95 * window(t, TASTE - 0.05, TASTE + 0.6, 0.15, 0.2) * (0.6 + 0.4 * math.sin(t * 12)) + 0.8 * window(t, WITH + 0.85, DI0 + 0.1, 0.2, 0.05),
            gape=max(0.8 * bite, 0.55 * window(t, DOWN - 0.1, WITH + 0.05, 0.12, 0.1)), chew=chewing * math.sin(t * 17), jerk=0.30 * tug, gulp=prog(t, WITH + 0.35, WITH + 0.95),
            look=(0.4, 0.5 * low), front=blades, wag=0.9, eyes=0.0 if blinking(t, 0.3, 3.3) or window(t, WITH + 0.3, WITH + 0.7, 0.05, 0.05) > 0.5 else 1.0)
        sc.front_grass(c, t, y=GY + 30, h=(26, 46), n=30, seed=41, x0=TX - 96, x1=TX + 6, col=("#7dac52", "#93c463"))     # the foot of the tuft stands in the lawn
        sc.front_grass(c, t, y=GY + 44, h=(22, 44), n=76)
        c.restore()
        L = (CX, 690, 172)
        lens_on(c, t, L, cam.screen(JF[0] - 8, JF[1] - 14), lambda cc: flesh_view(cc, t, L[0], L[1], L[2], 0.70, look=(0.5 * math.sin(t * 1.6), -0.2), happy=0.4),
                window(t, WA0 - 0.1, FOXW - 0.05, 0.1, 0.25))
        hx, hy = cam.screen(*art.ear_world(x, GY, 1.0, 0.0, p=(0, -80)))
        tag(c, "Biscuit", hx, hy - 6, window(t, BT - 0.42, TASTE - 0.28, 0.2, 0.15), size=58, sub="always the first to try")
        sparkles(c, hx, hy + 70, t, BT, r=260, n=9, r0=0.6)

    tl.add(s_yard, WA0, DI0 + 0.05, transition="cut")

    # ================================================================== G. in the gut
    RO0 = q["route"].start - 0.12
    DIG, LIN2 = q["digest"].word("digested"), q["digest"].word("Linguini")

    def s_gut(c, t, ctx):
        cam = keyed_cam([(DI0, 1.06, 540, 1180), (DIG + 0.2, 1.22, 530, 1200), (RO0, 1.42, 560, 1060)])(t)
        c.save()
        cam.apply(c)
        c.save()                                             # the gut squeezes and lets go
        sq = math.sin((t - DI0) * 2.6)
        c.translate(540, 1060)
        c.scale(1.08 + 0.02 * sq, 1.10 - 0.035 * sq)
        c.translate(-540 + 14 * math.sin(t * 1.7), -1060)
        paint(c, bg.gut())
        c.restore()
        gone = ease(prog(t, DIG - 0.1, LIN2 + 0.5))
        r = rng(33)
        for i in range(14):                                  # torn grass tumbles along
            x, y = drift(t * 1.8 + i, r.uniform(100, 980), r.uniform(560, 1400), 52, 34, 1.0)
            c.save()
            c.translate(x, y)
            c.rotate(r.uniform(0, 3) + 0.3 * math.sin(t + i))
            st.line(c, [(-38, 0), (0, -7), (38, 2)], 13, hexc(r.choice(("#6f9a44", "#8fb864", "#557d34"))))
            c.restore()
        jx, jy = 500 + 14 * math.sin(t * 1.3), 1230 + 12 * math.sin(t * 1.8)
        if gone < 1:
            slug(c, t * 0.4, jx, jy + 40, 1.0 - 0.12 * gone, hump=0.7, face=False, tent=0.1, shadow=False, ang=-0.16, alpha=0.96 * (1 - gone) ** 0.8)
        for i in range(60):                                  # it comes apart, softly: crumbs and bubbles
            b0 = DIG - 0.25 + r.uniform(0, 1.1)
            k = prog(t, b0, b0 + 1.9)
            x0, y0 = r.uniform(-190, 190), r.uniform(-60, 46)
            if 0 < k < 1:
                px, py, rad = jx + x0 * (1 + 0.6 * k) + 10 * math.sin(t * 2 + i), jy + y0 - 190 * k * r.uniform(0.3, 1), r.uniform(6, 19) * (1 - 0.4 * k)
                c.arc(px, py, rad, 0, TAU)
                if i % 2:
                    c.set_source_rgba(*mix(jelly.BODY.base, jelly.BODY.light, r.random())[:3], 0.9 * (1 - k) * min(1, k * 6))
                    c.fill()
                else:
                    c.set_source_rgba(1, 0.96, 0.82, 0.85 * (1 - k) * min(1, k * 6))
                    c.set_line_width(3.5)
                    c.stroke()
        c.restore()
        L = (590, 830, 60 + 165 * back_out(prog(t, DIG + 0.1, LIN2 + 0.1)))

        def inner(cc):
            c_ = cairo.RadialGradient(L[0], L[1], 10, L[0], L[1], 240)
            c_.add_color_stop_rgba(0, *hexc("#f4c69a"))
            c_.add_color_stop_rgba(1, *hexc("#c9845a"))
            cc.set_source(c_)
            cc.paint()
            rr = rng(14)
            for i in range(26):
                cc.arc(*drift(t * 1.4 + i, L[0] + rr.uniform(-220, 220), L[1] + rr.uniform(-220, 220), 14, 12, 1.2), rr.uniform(5, 16), 0, TAU)
                cc.set_source_rgba(*mix(jelly.BODY.light, (1, 1, 0.9, 1), rr.random())[:3], 0.5)
                cc.fill()
            larva(cc, t * 1.3, L[0] + 8 * math.sin(t * 2), L[1] + 6 * math.sin(t * 2.6), 0.96, uncurl=0.50 + 0.28 * math.sin(t * 3.2), happy=1.0, look=(0.5, 0.1))
        lens_on(c, t, L, cam.screen(jx + 20, jy + 6), inner, ease(prog(t, DIG + 0.1, DIG + 0.4)))
        label(c, "snails and frogs can carry her too", CX, TOP_LABEL_Y, window(t, DI0 + 0.25, RO0 + 0.1, 0.25, 0.05), size=39)

    tl.add(s_gut, DI0, RO0 + 0.05, transition="cut")

    # ================================================================== H. the way to the heart
    HM0 = q["route"].word("settles") - 0.12
    OT0 = q["other"].start - 0.12
    way = art.GUT[3:1:-1] + art.BLOOD[1:] + [art.HEART_C]

    def s_route(c, t, ctx):
        x, s = 360, 1.1
        cx_, cy_ = art.to_world(x, GY, s, (50, -262))
        cam = keyed_cam([(RO0, 1.35, 520, 1130), (RO0 + 0.8, 1.55, cx_ + 110, cy_ + 60), (HM0, 1.72, cx_ + 90, cy_ + 40)])(t)
        c.save()
        cam.apply(c)
        paint(c, sc.garden())
        u = ease(prog(t, q["route"].word("leaves") - 0.25, HM0 - 0.05))

        def over(cc):
            for i in range(16):                              # where she has been
                v = u - i * 0.022
                if v > 0:
                    drop_shadow_dot(cc, *art.walk_path(way, v), 13 - 0.5 * i, 0.7 * (1 - i / 16))
            px, py = art.walk_path(way, u)
            drop_shadow_dot(cc, px, py, 26 + 3 * math.sin(t * 9), 1.0)
            cc.arc(px, py, 4.5, 0, TAU)
            cc.set_source_rgba(1, 1, 0.96, 1)
            cc.fill()
        dog(c, t, x, s=s, happy=0.9, tongue=0.5, xray=lambda cc: art.insides(cc, st, t, over=over), xa=ease(prog(t, RO0 - 0.2, RO0 + 0.25)))
        sc.front_grass(c, t, y=GY + 36, h=(22, 44), n=72)
        c.restore()

    tl.add(s_route, RO0, HM0 + 0.05, transition="cut")

    # ================================================================== J. where she lives: the heart and the lungs, then Linguini grown
    PUMP, LUNGS = q["route"].word("pumps"), q["route"].word("lungs")
    GROWN, LONG = q["grown"].word("Grown"), q["grown"].word("long")
    S0, RED, WHITE = q["stripes"].start, q["stripes"].word("red"), q["stripes"].word("white")
    home = [(556, 884), (548, 912), (560, 942), (550, 974)]                                     # 2 cm of her at the size of this heart
    cam_j = keyed_cam([(HM0, 1.0, 540, 1000), (PUMP, 1.10, 540, 980), (GROWN - 0.1, 1.22, 540, 980), (S0 + 0.6, 1.5, 548, 950), (OT0, 1.6, 548, 950)])

    def s_heart(c, t, ctx):
        cam = cam_j(t)
        c.save()
        cam.apply(c)
        g = cairo.RadialGradient(540, 960, 80, 540, 1000, 1150)
        g.add_color_stop_rgba(0, *hexc("#fbe6da"))
        g.add_color_stop_rgba(1, *hexc("#dc9a8c"))
        c.set_source(g)
        c.paint()
        sc.heart_map(c, st, t)
        sc.flow(c, t, 0.6 + 0.4 * ease(prog(t, PUMP - 0.1, PUMP + 0.3)), n=90)
        glow = window(t, PUMP, GROWN + 0.4, 0.2, 0.5)
        if glow > 0:                                         # the blood goes out to both lungs
            rq = rng(52)
            for i in range(34):
                off = rq.random()
                oy, size = rq.uniform(-15, 15), rq.uniform(3.5, 8)
                u = (t * 0.62 + off) % 1.0
                for m in (-1, 1):
                    way2 = [(556, 930), (556, 808), (540 + m * 110, 812), (540 + m * 190, 878), (540 + m * 262, 930), (540 + m * 300, 1010)]
                    px, py = art.walk_path(way2, u)
                    c.arc(px + oy * 0.6, py + oy, size, 0, TAU)
                    c.set_source_rgba(*hexc("#ffd0c0")[:3], glow * min(1, u * 6, (1 - u) * 5))
                    c.fill()
        inn = ease(prog(t, HM0 - 0.05, PUMP + 0.1))          # she comes in with the blood and stays where it leaves the heart
        px, py = art.walk_path([(430, 760), (432, 900), (452, 1010), (478, 1110), (522, 1120), (552, 1010), (554, 930)], inn)
        grown = ease(prog(t, GROWN - 0.3, GROWN + 0.5))
        if grown < 1:
            drop_shadow_dot(c, px, py, 46 + 5 * math.sin(t * 8), 1 - grown)
            c.arc(px, py, 5, 0, TAU)
            c.set_source_rgba(1, 1, 0.95, 1 - grown)
            c.fill()
        if grown > 0:
            linguini.draw(c, st, linguini.settle(home, t, 3.0), 7.5 * grown, t, face=False, plain=0.0)
        c.restore()
        big = ease(prog(t, S0 - 0.35, S0 + 0.45))
        L = (lerp(CX, CX, big), lerp(700, 905, big), lerp(196, 372, big))

        def inner(cc):
            g2 = cairo.RadialGradient(L[0], L[1], 20, L[0], L[1], L[2])
            g2.add_color_stop_rgba(0, *hexc("#b8404c"))
            g2.add_color_stop_rgba(1, *hexc("#741a28"))
            cc.set_source(g2)
            cc.paint()
            rr = rng(15)
            for i in range(60):                              # the blood streams past her
                yy = L[1] + rr.uniform(-1, 1) * 380
                xx = L[0] - 420 + ((rr.uniform(0, 840) + t * rr.uniform(150, 230)) % 840)
                ellipse(cc, xx, yy, rr.uniform(10, 18), rr.uniform(7, 10), 0.2 * math.sin(t + i))
                cc.set_source_rgba(*hexc("#e26a70")[:3], 0.45)
                cc.fill()
            pts = worm(L[0], L[1] + 6 * math.sin(t * 1.5), lerp(330, 700, big), t, amp=0.115, waves=1.6, ang=-0.12)
            linguini.draw(cc, st, pts, lerp(27, 54, big), t, blink=blinking(t, 0.2, 3.2), happy=0.75, red=window(t, RED - 0.05, WHITE - 0.2, 0.2, 0.3), white=window(t, WHITE - 0.05, OT0 + 0.2, 0.2, 0.1), shadow=0.3)
        a = ease(prog(t, GROWN, GROWN + 0.4))
        if a > 0:
            lens_on(c, t, L, cam.screen(554, 925), inner, a)
        label(c, "she sheds her skin twice on the way", CX, 1420, window(t, HM0 + 0.2, GROWN - 0.35, 0.25, 0.25), size=39)
        label(c, "it takes her six to eight weeks", CX, 1420, window(t, GROWN + 0.15, S0 - 0.1, 0.25, 0.25), size=39)
        label(c, "only the females have the white", CX, 1420, window(t, WHITE + 0.35, OT0 + 0.1, 0.25, 0.05), size=39)

    tl.add(s_heart, HM0, OT0 + 0.05, transition="cut")

    # ================================================================== K. not the heartworm
    EG0 = q["eggs"].start - 0.12
    MOS, TEN = q["other"].word("mosquitoes"), q["other"].word("ten")
    HWT = q["other"].word("heartworm")

    def s_other(c, t, ctx):
        card(c)
        c.save()
        k = lerp(1.6, 1.0, ease(prog(t, HWT - 0.75, MOS - 0.1)))     # from her, out to the other worm
        c.translate(540, lerp(700, 720, (1.6 - k) / 0.6))
        c.scale(k, k)
        c.translate(-lerp(540, 330, (k - 1) / 0.6), -lerp(780, 860, (k - 1) / 0.6))
        x0, y0, cm = 112, 1120, 856 / 30                     # a 30 cm ruler
        rounded_rect(c, x0 - 22, y0, 900, 116, 12)
        c.set_source_rgba(*hexc("#e7bf72"))
        c.fill_preserve()
        c.set_source_rgba(*hexc("#8a6230"))
        c.set_line_width(4)
        c.stroke()
        for i in range(31):
            h = 46 if i % 10 == 0 else (34 if i % 5 == 0 else 20)
            c.move_to(x0 + i * cm, y0 + 3)
            c.line_to(x0 + i * cm, y0 + h)
            c.set_source_rgba(*hexc("#5a3c1a"))
            c.set_line_width(3.4 if i % 5 == 0 else 2.2)
            c.stroke()
            if i % 10 == 0:
                tx.center(c, f"{i}" + (" cm" if i == 30 else ""), x0 + i * cm - (44 if i == 30 else 0) + (6 if i == 0 else 0), y0 + 92, 38, INK)
        n = 120                                              # Dilly, about 27 cm of her
        grow = ease(prog(t, HWT - 0.25, MOS + 0.1))
        pts = []
        for i in range(n):
            u = i / (n - 1)
            pts.append((x0 + 27 * cm * (1 - u * grow * 0.999), 890 + 34 * math.sin(u * 11 - t * 2.6) * (0.4 + 0.6 * u)))
        if grow > 0.02:
            dilly.draw_along(c, st, pts, w=15, blink=blinking(t, 0.9, 3.3), happy=0.5, t=t)
        m = int(10 * prog(t, TEN - 0.15, TEN + 0.75) + 0.999)
        w1 = 2.5 * cm
        for i in range(10):                                  # ten of her, head to tail
            a = 1.0 if i == 0 else (1.0 if i < m else 0.0)
            if a <= 0:
                continue
            p_ = 1.0 if i == 0 else back_out(prog(t, TEN - 0.15 + 0.09 * i, TEN + 0.1 + 0.09 * i))
            cx_ = x0 + w1 * (i + 0.5) + 4
            pp = worm(cx_, 1060 + 2 * math.sin(t * 2 + i), w1 * 0.98, t + i * 0.7, amp=0.06, waves=1.2)
            linguini.draw(c, st, pp, 10.5 * p_, t, face=False, alpha=0.999 if i == 0 else 0.75 * min(1, p_))
        fly = ease(prog(t, MOS - 0.35, MOS + 0.2))           # Poppy, who spreads the other one
        if fly > 0:
            poppy.draw(c, st, 820 + 260 * (1 - fly) + 46 * math.sin(t * 2.1), 596 - 60 * (1 - fly) + 22 * math.sin(t * 4.2), 1.0, fly=1.0, phase=t, blink=blinking(t, 0.4))
        slug(c, t, 250 + 16 * (t - OT0), 630, 0.80, stretch=0.2 * math.sin(t * 1.5), lift=0.2)
        L = (310, 850, 128)

        def inner(cc):
            cc.set_source_rgba(*hexc("#f9ddd0"))
            cc.paint()
            linguini.draw(cc, st, worm(L[0], L[1] + 4, 225, t, amp=0.12, waves=1.25, ang=-0.1), 20, t, blink=blinking(t, 0.2, 3.2), happy=0.7)
        small = 1 - 0.999 * ease(prog(t, HWT - 0.6, HWT - 0.2))
        if small > 0.01:
            lens_on(c, t, L, (x0 + w1 * 0.5, 1052), inner, small)
        c.restore()
        tag(c, "Heartworm", 560, 792, window(t, HWT, EG0 + 0.1, 0.25, 0.05), size=48, sub="a different worm, up to 30 centimetres")
        tag(c, "Linguini", 170, 988, window(t, MOS - 0.1, EG0 + 0.1, 0.25, 0.05), size=40)
        c.restore()

    tl.add(s_other, OT0, EG0 + 0.05, transition="cut")

    # ================================================================== L. eggs in the lungs
    CO0 = q["cough"].start - 0.12
    HATCH = q["eggs"].word("hatch")

    def s_eggs(c, t, ctx):
        cam = keyed_cam([(EG0, 1.0, 540, 1050), (CO0, 1.22, 520, 900)])(t)
        c.save()
        cam.apply(c)
        c.save()
        b = 1.02 + 0.012 * math.sin(t * 1.9)
        c.translate(540, 1000)
        c.scale(b, b)
        c.translate(-540, -1000)
        paint(c, sc.air_sacs())
        sc.vein(c)
        rr = rng(5)
        for i in range(40):                                  # red cells file past
            u = (rr.random() + t * 0.16) % 1.0
            px, py = art.walk_path(sc.VEIN, u)
            ellipse(c, px + rr.uniform(-22, 22), py + rr.uniform(-22, 22), 9, 6.5, 0.6 * math.sin(i + t))
            c.set_source_rgba(*hexc("#e8787c")[:3], 0.75)
            c.fill()
        outs = ((470, 560, 0.5), (640, 620, -0.4), (330, 640, 0.9), (250, 560, 0.1), (760, 560, -0.7))
        for i in range(5):
            u = clamp(0.55 + 0.11 * i + 0.16 * (t - EG0) / 2.4, 0, 0.60 + 0.092 * i)
            px, py = art.walk_path(sc.VEIN, u)
            h = prog(t, HATCH - 0.15 + 0.10 * i, HATCH + 0.45 + 0.10 * i)
            linguini.draw_egg(c, px, py, 0.80, t + i, hatch=h, ang=0.4 * math.sin(i * 2 + t * 0.6))
            if h > 0.35:                                     # the babies work their way through into the air
                k = ease(prog(t, HATCH + 0.15 + 0.10 * i, HATCH + 1.35 + 0.10 * i))
                ox, oy, oa = outs[i]
                linguini.draw_baby(c, lerp(px, ox, k), lerp(py, oy, k) + 8 * math.sin(t * 3 + i), 0.95, t + i * 0.6, math.atan2(oy - py, ox - px) * (1 - k) + oa * k, alpha=clamp((h - 0.35) * 4))
        c.restore()
        c.restore()

    tl.add(s_eggs, EG0, CO0 + 0.05, transition="cut")

    # ================================================================== M. up, down and out
    DR0 = q["cough"].word("leave") - 0.22
    COUGH, SWAL = q["cough"].word("coughed"), q["cough"].word("swallowed")

    def jerks(t, hits):
        v = 0.0
        for h in hits:
            d = t - h
            if -0.16 < d < 0:
                v -= 0.45 * math.sin((d + 0.16) / 0.16 * math.pi)
            elif 0 <= d < 0.42:
                v += math.sin(min(1, d / 0.10) * math.pi / 2) * (1 - ease(prog(d, 0.10, 0.42)))
        return v

    def s_cough(c, t, ctx):
        x, s = 350, 1.08
        fx, fy = art.to_world(x, GY, s, (120, -330))
        cam = keyed_cam([(CO0, 1.35, fx + 60, fy + 90), (SWAL, 1.55, fx + 70, fy + 60), (DR0, 1.4, fx - 20, fy + 90)])(t)
        hits = (COUGH - 0.02, COUGH + 0.36)
        j = jerks(t, hits)
        c.save()
        cam.apply(c)
        paint(c, sc.garden())
        up = [(40, -300), (60, -290), (86, -290)] + art.AIR
        down = art.FOOD + art.GUT[:]

        def over(cc):
            for i in range(6):
                k = prog(t, COUGH - 0.55 + 0.07 * i, SWAL - 0.10 + 0.05 * i)
                if 0 < k < 1:
                    px, py = art.walk_path(up, k)
                    drop_shadow_dot(cc, px, py, 17, 0.8)
                    linguini.draw_baby(cc, px, py, 0.32, t + i, -0.8)
                k = prog(t, SWAL + 0.12 + 0.06 * i, DR0 + 0.55 + 0.06 * i)
                if 0 < k < 1:
                    px, py = art.walk_path(down, k)
                    drop_shadow_dot(cc, px, py, 17, 0.8)
                    linguini.draw_baby(cc, px, py, 0.32, t + i, 2.2)
        dog(c, t, x, s=s, jerk=j, gape=clamp(1.1 * max(0, j)), happy=0.35, sad=0.25 * max(0, j), eyes=0.1 if j > 0.25 or blinking(t, 0.3, 3.3) else 1.0, wag=0.2, xray=lambda cc: art.insides(cc, st, t, over=over), xa=1.0)
        sc.front_grass(c, t, y=GY + 36, h=(22, 44), n=72)
        c.restore()

    tl.add(s_cough, CO0, DR0 + 0.05, transition="cut")

    # ================================================================== N. the next slug
    SI0 = q["signs"].start - 0.12
    NEXT = q["cough"].word("next")

    def s_next(c, t, ctx):
        cam = keyed_cam([(DR0, 1.10, 540, 1150), (SI0, 1.22, 520, 1160)])(t)
        c.save()
        cam.apply(c)
        paint(c, sc.lawn())
        art.droppings(c, 700, LY + 24, 3.3, seed=5)
        x = lerp(-330, 262, 1 - (1 - prog(t, DR0 - 0.2, SI0 + 0.2)) ** 1.6)
        jelly.trail(c, [(-200, LY + 8), (x - 200, LY + 10), (x - 40, LY + 6)], 0.9, 20, t)
        slug(c, t * 1.4, x, LY + 4, 1.02, pal=jelly.JUV, lift=0.35 * (1 - prog(t, SI0 - 1.0, SI0)), stretch=0.6 * math.sin(t * 3.2), happy=0.7, look=(0.5, 0.2), seed=3)
        sc.front_grass(c, t, y=LY + 260, h=(120, 220), n=18, seed=18, col=("#4f7d2f", "#6b9c43"))
        c.restore()
        L = (700, 800, 150)

        def inner(cc):
            cc.set_source_rgba(*hexc("#9a7550"))
            cc.paint()
            for i, (dx, dy, a) in enumerate(((-50, -46, 0.4), (46, -20, -0.5), (-24, 48, 0.1), (60, 66, 0.9))):
                linguini.draw_baby(cc, *drift(t + i * 1.7, L[0] + dx, L[1] + dy, 8, 6, 1.5), 0.95, t + i * 0.7, a)
        lens_on(c, t, L, cam.screen(700, LY - 46), inner, ease(prog(t, DR0 + 0.15, DR0 + 0.5)))

    tl.add(s_next, DR0, SI0 + 0.05, transition="cut")

    # ================================================================== O. the signs
    HO0 = q["signs"].word("Others") - 0.14
    VE0 = q["vet"].start - 0.12
    C2, TIRED, BLEED = q["signs"].word("cough"), q["signs"].word("tired"), q["signs"].word("bleed")
    KILL = q["deadly"].word("kill")

    def s_fine(c, t, ctx):
        cam = keyed_cam([(SI0, 1.0, 540, 1130), (HO0, 1.12, 540, 1100)])(t)
        c.save()
        cam.apply(c)
        paint(c, sc.garden())
        x = 385
        bx = muzzle(x, GY, 1.02, 0.0, p=(150, 30))[0] + 70
        hop = abs(math.sin((t - SI0) * 4.2))
        art.ball(c, st, bx, GY - 40 - 150 * hop, 40, t * 5)
        dog(c, t, x, s=1.02, happy=1.0, tongue=0.7, wag=1.0, tail=t * 13, low=0.12 * (1 - hop), look=(0.6, 0.3 - 0.6 * hop))
        sc.front_grass(c, t, y=GY + 36, h=(22, 44), n=72)
        c.restore()

    tl.add(s_fine, SI0, HO0 + 0.05, transition="cut")

    RX, RY, RS = 440, 1420, 1.16

    def s_ill(c, t, ctx):
        cam = keyed_cam([(HO0, 1.0, 540, 1130), (BLEED - 0.2, 1.12, 560, 1160), (VE0, 1.24, 580, 1170)])(t)
        c.save()
        cam.apply(c)
        paint(c, bg.room())
        c.save()                                             # his blanket
        rounded_rect(c, 40, RY - 22, 1000, 60, 30)
        c.set_source_rgba(*hexc("#7f9bb5"))
        c.fill_preserve()
        c.set_source_rgba(*hexc("#4f6a84"))
        c.set_line_width(4)
        c.stroke()
        c.restore()
        j = jerks(t, (C2, C2 + 0.36))
        tired = ease(prog(t, TIRED - 0.45, TIRED + 0.45))
        e_ = lerp(0.85, 0.42, tired)
        hand_ = ease(prog(t, TIRED + 0.15, TIRED + 0.95))
        e_ = lerp(e_, 0.55 + 0.10 * math.sin(t * 1.3), hand_)
        lying(c, t, RX, RY, RS, jerk=j, gape=clamp(1.1 * max(0, j)), happy=0.1, sad=0.60 - 0.10 * hand_, low=0.15 + 0.5 * tired, deep=tired, eyes=0.1 if j > 0.25 or blinking(t, 0.8, 3.0) else e_, wag=0.06 + 0.30 * hand_, tail=t * 5)
        if hand_ > 0:                                        # somebody is with him
            hx, hy = art.to_world(RX, RY, RS, (214, -226))
            rub = 12 * math.sin(t * 2.2)
            art.pet_hand(c, st, lerp(1100, hx, hand_) + rub, lerp(620, hy, hand_) - 0.25 * rub, ang=-0.62, s=0.92, curl=0.3 + 0.2 * math.sin(t * 2.2))
        c.restore()
        ic = window(t, BLEED - 0.25, q["deadly"].start + 0.05, 0.25, 0.2)          # bleeding as a plain sign, never on him
        if ic > 0:
            ix, iy, k = CX, 700, back_out(ic)
            c.save()
            c.translate(ix, iy)
            c.scale(k, k)
            for rr_, col in ((92, "#f2b84b"), (82, "#fffaf0")):
                c.arc(0, 0, rr_, 0, TAU)
                c.set_source_rgba(*hexc(col)[:3], min(1, ic * 1.4))
                c.fill()
            b_ = 1 + 0.05 * math.sin(t * 4)
            c.scale(b_, b_)
            c.move_to(0, -52)
            c.curve_to(10, -24, 36, -4, 36, 20)
            c.curve_to(36, 41, 20, 54, 0, 54)
            c.curve_to(-20, 54, -36, 41, -36, 20)
            c.curve_to(-36, -4, -10, -24, 0, -52)
            c.close_path()
            c.set_source_rgba(*hexc("#c8434d")[:3], min(1, ic * 1.4))
            c.fill()
            ellipse(c, -14, 20, 7, 13, 0.3)
            c.set_source_rgba(1, 1, 1, 0.5 * ic)
            c.fill()
            c.restore()
        label(c, "the worm can stop blood clotting as it should", CX, TOP_LABEL_Y, window(t, TIRED + 0.45, q["deadly"].start + 0.05, 0.2, 0.2), size=39)

    tl.add(s_ill, HO0, VE0 + 0.05, transition="cut")

    # ================================================================== P. the vet
    MP0 = q["where"].start - 0.12
    TEST, TREAT, PREV = q["vet"].word("test"), q["vet"].word("treat"), q["vet"].word("prevent")

    def s_vet(c, t, ctx):
        cam = keyed_cam([(VE0, 1.0, 540, 1080), (MP0, 1.14, 540, 1060)])(t)
        c.save()
        cam.apply(c)
        paint(c, sc.clinic())
        vx, vy = 452, 790 + 4 * math.sin(t * 1.6)
        c.save()                                             # he stands behind the table
        c.rectangle(0, 0, 1080, sc.TABLE - 18)
        c.clip()
        person.draw_body(c, st, vx, vy, 1.0)
        c.restore()
        person.draw_head(c, st, vx, vy, 1.0, t, ang=0.05 + 0.03 * math.sin(t * 1.1), blink=blinking(t, 0.6, 2.7), look=(0.1, 0.8))
        better = ease(prog(t, TREAT - 0.1, TREAT + 0.5))
        DXV, DYV, DSV = 430, sc.TABLE - 14, 1.0
        give = window(t, TREAT - 0.22, PREV - 0.05, 0.3, 0.3)
        if give > 0:                                         # a small tablet from his other hand, reaching round the dog
            mx, my = art.lie_point(DXV, DYV, DSV, (140, 62), 0.1)
            gx, gy = mx + 26, my + 14 + 150 * (1 - give)
            c.save()
            c.rectangle(0, 0, 1080, sc.TABLE - 18)
            c.clip()
            person.draw_hand(c, st, gx, gy, (gx - 300, gy + 235), 0.8)
            c.restore()
            ellipse(c, gx - 2, gy - 6, 11, 9)
            c.set_source_rgba(*hexc("#fdf8ee"))
            c.fill_preserve()
            c.set_source_rgba(*hexc("#9a8f80"))
            c.set_line_width(2.5)
            c.stroke()
        lying(c, t, DXV, DYV, DSV, happy=lerp(0.3, 1.0, better), sad=0.3 * (1 - better), low=0.25 * (1 - better), wag=0.15 + 0.75 * better, tail=t * 10, look=(0.2, -0.5 * better), tongue=0.6 * better)
        chest = art.to_world(DXV, DYV, DSV, (118, -120))     # the stethoscope on his chest
        k = window(t, VE0 - 0.2, TREAT - 0.14, 0.2, 0.26)
        hx, hy = chest[0] + 26 - 70 * (1 - k), chest[1] - 40 * (1 - k)
        if k > 0:
            c.push_group()
            for col, w in (("#22323c", 13), ("#4d6674", 7)):
                smooth_path(c, [(vx - 62, vy + 160), (vx - 50, vy + 250), (vx + 10, vy + 270), (hx - 70, hy - 110), (hx - 46, hy - 34), (hx, hy)])
                c.set_source_rgba(*hexc(col)[:3], k)
                c.set_line_width(w)
                c.set_line_cap(cairo.LINE_CAP_ROUND)
                c.stroke()
            c.arc(hx, hy, 24, 0, TAU)
            c.set_source_rgba(*hexc("#c9d4da")[:3], k)
            c.fill_preserve()
            c.set_source_rgba(*hexc("#5c6d77")[:3], k)
            c.set_line_width(5)
            c.stroke()
            person.draw_hand(c, st, hx - 14, hy - 12, (hx - 150, hy - 60), 0.9)
            def sleeve(cc):
                smooth_path(cc, [(vx - 118, vy + 204), (vx - 176, vy + 236), (vx - 210, vy + 306), (vx - 186, vy + 356), (vx - 110, vy + 362), (hx - 128, hy - 12), (hx - 106, hy - 92), (vx - 70, vy + 276)], closed=True)
            sleeve(c)
            c.set_source_rgba(*person.COAT.base)
            c.fill()
            st.part(c, sleeve, person.COAT, vx - 120, vy + 290, 90, seed=2790)
            c.pop_group_to_source()
            c.paint_with_alpha(k)
        for i in range(12):                                  # a year of prevention: the boxes of the calendar get their ticks
            kk = prog(t, PREV - 0.15 + 0.06 * i, PREV + 0.15 + 0.06 * i)
            if kk > 0:
                bx, by = 76 + (i % 4) * 50, 712 + (i // 4) * 44
                smooth_path(c, [(bx - 9 * kk, by), (bx - 2, by + 9 * kk), (bx + 12 * kk, by - 11 * kk)])
                c.set_source_rgba(*hexc("#3f8f6a"))
                c.set_line_width(6)
                c.set_line_cap(cairo.LINE_CAP_ROUND)
                c.stroke()
        c.restore()
        label(c, "a blood test, or a look at his droppings", CX, TOP_LABEL_Y, window(t, TEST - 0.5, TREAT + 0.80, 0.2, 0.12), size=39)
        label(c, "caught early, many dogs recover fully", CX, TOP_LABEL_Y, window(t, TREAT + 0.84, MP0 + 0.2, 0.15, 0.05), size=39)
        sparkles(c, 620, 1000, t, TREAT + 0.1, r=280, n=9, r0=0.6)

    tl.add(s_vet, VE0, MP0 + 0.05, transition="cut")

    # ================================================================== Q. where it lives
    SL0 = q["slime"].start - 0.12
    EUR, CAN, SPR = q["where"].word("Europe"), q["where"].word("eastern"), q["where"].word("spreading")

    def s_map(c, t, ctx):
        go, out = ease(prog(t, CAN - 0.75, CAN + 0.35)), ease(prog(t, SPR - 0.75, SPR + 0.45))
        dx = 1080 * go - 490 * out
        z = lerp(lerp(1.18, 1.28, prog(t, MP0, CAN - 0.6)), 0.66, out)
        c.save()
        c.translate(540, lerp(1010, 960, out))               # the sea has no edge, so this one may zoom out past 1
        c.scale(z, z)
        c.translate(-540, -900)
        show = ease(prog(t, EUR - 0.65, EUR + 0.1))
        sc.world(c, t, dx=dx, show=show, can=ease(prog(t, CAN - 0.1, CAN + 0.5)))
        for lon, lat, t0 in ((2, 47, EUR), (10, 51, EUR + 0.1), (-2, 53, EUR + 0.2), (12, 43, EUR + 0.15), (15, 60, EUR + 0.25), (-56, 48.6, CAN), (-63, 45.2, CAN + 0.1)):
            for j in range(3):                               # quiet rings: where it is found
                k = ((t - t0) * 0.55 + j / 3) % 1.0
                if t > t0 and k > 0:
                    px, py = sc.geo(lon, lat)
                    c.new_sub_path()
                    c.arc(px + dx, py, 10 + 60 * k, 0, TAU)
                    c.set_source_rgba(*hexc("#b8432f")[:3], 0.7 * (1 - k))
                    c.set_line_width(5)
                    c.stroke()
        c.restore()
        label(c, "in Newfoundland and Nova Scotia", CX, TOP_LABEL_Y, window(t, CAN + 0.05, SL0 + 0.1, 0.25, 0.05), size=39)

    tl.add(s_map, MP0, SL0 + 0.05, transition="cut")

    # ================================================================== R. bowls and toys
    EN0 = q["end"].start - 0.12
    BOWLS, TOYS, NIGHT = q["slime"].word("bowls"), q["slime"].word("toys"), q["slime"].word("night")

    def s_slime(c, t, ctx):
        cam = keyed_cam([(SL0, 1.45, 470, 1260), (BOWLS - 0.7, 1.5, 500, 1260), (BOWLS + 0.1, 1.15, 540, 1180)])(t)
        dark = 0.30 + 0.45 * ease(prog(t, SL0, NIGHT + 0.3))
        c.save()
        cam.apply(c)
        paint(c, sc.garden())
        c.set_operator(cairo.OPERATOR_OVER)
        c.set_source_surface(sc.garden(True), 0, 0)
        c.paint_with_alpha(dark)
        up1 = ease(prog(t, BOWLS + 0.05, BOWLS + 0.95))
        up2 = ease(prog(t, TOYS + 0.05, TOYS + 0.95))
        B, K_ = (400, GY + 10), (760, GY - 36)
        bx, by = B[0] + 60 * up1, B[1] - 1250 * up1
        sx = 560 + 30 * (t - SL0)
        jelly.trail(c, [(290, GY + 16), (420, GY + 22), (540, GY + 24), (sx - 20, GY + 22)], 1.0, 13, t)
        art.bowl(c, st, bx, by, 1.2, ang=0.10 * up1)
        c.save()
        c.translate(bx, by)
        c.rotate(0.10 * up1)
        jelly.trail(c, [(-104, -4), (-92, -40), (-60, -74), (0, -82), (60, -76), (96, -44), (112, -2)], 1.0, 14, t)         # over the rim and down
        c.restore()
        r_x, r_y = K_[0], K_[1] - 1250 * up2
        art.ball(c, st, r_x, r_y, 44, 0.3)
        for t0, hx0, hy0 in ((BOWLS, bx + 112, by - 62), (TOYS, r_x + 6, r_y - 44)):                # the owner's hand fetches them
            if t > t0 - 0.45:
                hy1 = hy0 - 900 * (1 - ease(prog(t, t0 - 0.45, t0 + 0.02)))
                art.hand(c, st, hx0, hy1, (hx0 + 330, hy1 - 1100), 1.0)
        slug(c, t, sx, GY + 26, 0.30, lift=0.25, look=(0.2, -0.3))
        sc.front_grass(c, t, y=GY + 58, h=(20, 42), n=72, night=dark)
        c.restore()
        L = (CX, 700, 165)                                   # a young worm left behind in the slime (seen in the laboratory)

        def inner(cc):
            g = cairo.RadialGradient(L[0] - 40, L[1] - 50, 10, L[0], L[1], 190)
            g.add_color_stop_rgba(0, *hexc("#eef4e2"))
            g.add_color_stop_rgba(1, *hexc("#9fb98a"))
            cc.set_source(g)
            cc.paint()
            rr = rng(61)
            for i in range(16):                              # threads and bubbles in the slime
                y0 = L[1] + rr.uniform(-160, 160)
                smooth_path(cc, [(L[0] - 190, y0), (L[0] - 60, y0 + rr.uniform(-30, 30)), (L[0] + 60, y0 + rr.uniform(-30, 30)), (L[0] + 190, y0 + rr.uniform(-20, 20))])
                cc.set_source_rgba(1, 1, 1, 0.35)
                cc.set_line_width(rr.uniform(2, 9))
                cc.stroke()
                cc.arc(*drift(t + i, L[0] + rr.uniform(-150, 150), L[1] + rr.uniform(-150, 150), 5, 4), rr.uniform(4, 11), 0, TAU)
                cc.set_source_rgba(1, 1, 1, 0.6)
                cc.set_line_width(2.5)
                cc.stroke()
            larva(cc, t, L[0], L[1], 0.62, face=False)
        lens_on(c, t, L, cam.screen(470, GY + 22), inner, window(t, q["slime"].word("Slime") + 0.1, BOWLS - 0.45, 0.3, 0.25))

    tl.add(s_slime, SL0, EN0 + 0.05, transition="cut")

    # ================================================================== S. better now
    Y1 = q["end"].end + 1.0
    TST, JUST, SLUGS = q["end"].word("tastes"), q["end"].word("Just"), q["end"].word("slugs")
    XE, SE = 392, 1.06
    tn = muzzle(XE, GY, SE, 0.18, p=(118, 62))

    def s_better(c, t, ctx):
        cam = keyed_cam([(EN0, 1.0, 540, 1130), (TST, 1.14, 560, 1110), (JUST, 1.30, 620, 1180), (Y1, 1.36, 600, 1170)])(t)
        c.save()
        cam.apply(c)
        paint(c, sc.garden())
        give = ease(prog(t, TST - 0.75, TST - 0.1))
        back = ease(prog(t, TST + 0.35, TST + 0.9))
        munch = window(t, TST, JUST - 0.1, 0.1, 0.2)
        sniff = window(t, JUST - 0.45, SLUGS + 0.35, 0.4, 0.45)  # he looks at the slug, and leaves it
        jx = 850 + 9 * (t - EN0)
        slug(c, t, jx, GY + 14, JS, lift=0.3, look=(-0.5, -0.5), tent=1 - 0.4 * sniff)
        gape = 0.6 * window(t, TST - 0.3, TST + 0.1, 0.15, 0.1)
        mz = muzzle(XE, GY, SE, 0.18, p=(118, 62))
        if t < TST + 0.12:
            art.treat(c, st, lerp(1100, mz[0] + 22, give), lerp(900, mz[1], give), 1.0, -0.3)
        low = lerp(0.18 * window(t, TST - 0.7, JUST - 0.2, 0.4, 0.3), 0.86 + 0.05 * math.sin(t * 9), sniff)
        dog(c, t, XE, s=SE, low=low, gape=gape, chew=munch * math.sin(t * 16), happy=1.0, wag=1.0, tail=t * 12, tongue=0.8 * window(t, SLUGS + 0.55, Y1 + 0.1, 0.2, 0.05), look=(0.5, 0.6 * sniff), ear=0.3 * math.sin(t * 2) + 0.5 * sniff)
        if give > 0 and t < TST + 1.0:
            art.hand(c, st, lerp(1130, mz[0] + 62, give) + 480 * back, lerp(890, mz[1] - 4, give) - 260 * back, (lerp(1700, mz[0] + 760, give) + 480 * back, mz[1] - 420 - 260 * back), 1.0)
        sc.front_grass(c, t, y=GY + 36, h=(22, 44), n=72)
        c.restore()

    tl.add(s_better, EN0, Y1 + 0.05, transition="cut")

    # ================================================================== end card
    def s_end(c, t, ctx):
        card(c)
        ta = ease(prog(t, Y1 + 0.1, Y1 + 0.5))
        linguini.draw(c, st, worm(540, 480, 640, t, amp=0.085, waves=1.5, ang=-0.06), 44, t, blink=blinking(t, 0.2, 3.0), happy=1.0)
        slug(c, t, 540, 800, 0.80, stretch=0.2 * math.sin(t * 1.4), lift=0.25)
        sub = hexc("#8a5a3a")
        tx.center(c, "Angiostrongylus vasorum", CX, 900, 60, INK, alpha=ta, italic=True)
        tx.center(c, "the dog lungworm, also called French heartworm", CX, 954, 36, sub, alpha=ta * 0.9, italic=True)
        tx.center(c, "Jelly is a Spanish slug, Arion vulgaris", CX, 1006, 36, sub, alpha=ta * 0.9, italic=True)
        brand_plate(c, CX, 1180, ease(prog(t, Y1 + 0.2, Y1 + 0.7)))
        c.restore()

    tl.add(s_end, Y1, DUR + 0.1, transition="cut")

    # ================================================================== audio
    moods = [(0.0, "playful"), (WORM, "mystery"), (JE0, "cozy"), (FX0, "mystery"), (LI0, "curious"), (WA0, "playful"), (DI0, "curious"), (HM0, "wonder"), (OT0, "playful"),
             (EG0, "curious"), (SI0, "cozy"), (HO0, "quiet"), (VE0, "cozy"), (MP0, "curious"), (SL0, "quiet"), (EN0, "finale")]
    make_audio = episode_audio(DUR, Q, SCRIPT, SFX, track, moods)
    return tl, ctx, make_audio, Q


LOOK = ["teaser", "why", "jelly", "fox", "ate", "babies", "linguini", "hair", "needs", "fox2", "biscuit", "tastes", "grass", "down", "gulp", "digest", "doesnt", "route",
        "pumps", "grown", "red", "white", "heartworm", "ten", "eggs", "hatch", "coughed", "swallowed", "next", "fine", "cough", "bleed", "kill", "test", "treat", "europe",
        "canada", "slime", "toys", "better", "everything", "slugs", "end"]


def look_times(Q):
    q = Q
    w = lambda i, x, d=0.0: q[i].word(x) + d
    return dict(zip(LOOK, [
        0.0, q["why"].end, w("jelly", "Jelly", 0.6), w("jelly", "few"), w("jelly", "fox"), q["fox"].end, w("linguini", "lungworm"), q["linguini"].end + 0.2, w("wait", "needs"), w("wait", "fox", 0.5),
        w("biscuit", "dog"), w("biscuit", "tastes", 0.2), w("grass", "grass", 0.5), w("grass", "down"), q["grass"].end + 0.5, w("digest", "digested", 0.4), q["digest"].end, w("route", "gut", 0.3),
        w("route", "blood", 0.2), w("grown", "long"), w("stripes", "full"), w("stripes", "make"), w("other", "mosquitoes", 0.5), q["other"].end + 0.3, w("eggs", "eggs"), q["eggs"].end,
        w("cough", "coughed", 0.1), w("cough", "swallowed", 0.35), q["cough"].end + 0.2, w("signs", "first"), w("signs", "cough", 0.08), w("signs", "reason"), q["deadly"].end + 0.3, w("vet", "test", 0.4),
        q["vet"].end, w("where", "Europe", 0.4), q["where"].end, w("slime", "too"), w("slime", "toys", 0.5), w("end", "better"), w("end", "everything"), w("end", "slugs"), q["end"].end + 3.4]))


def key_times(Q):
    return list(look_times(Q).values())


def main():
    """`python -m episodes.<pkg>.episode stills|look|render|captions|check`: same as `python -m engine.ep <cmd> <ep>`."""
    from engine.ep import episode_main
    episode_main(__file__)


if __name__ == "__main__":
    main()
