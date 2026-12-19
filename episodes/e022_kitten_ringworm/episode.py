"""Episode 022 — Peaches and Lime: ringworm isn't a worm, and some of the hairs glow green under the vet's lamp.

Settings (all in scenery.py):
  R  the kitten's room · S  down in her coat, the skin cut open (a hair is 120 px wide there: about 20 thousandths of a mm)
  V  the vet's clinic (the vet is person.py, nobody in particular) · A  two arms, close · P  an old page
Peaches always faces the viewer's right: her patch is on that side of her head.
Run:
    .venv/Scripts/python -m engine.ep look e022
"""
import math
import os

import cairo

from characters import biscuit, lime, mochi, peaches, person
from engine import backgrounds as bg
from engine import style as styles
from engine import text as tx
from engine.core import TAU, Palette, ease, ellipse, hexc, lerp, prog, rng, window
from engine.kit import blinking, brand_plate, card, episode_audio, keyed_cam, lens, lens_on, paint
from engine.scene import Timeline, badge, label, sparkles, tag
from engine.voice import narrate
from episodes.e022_kitten_ringworm import art, scenery
from episodes.e022_kitten_ringworm.script import SCRIPT, SFX

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = "022-ringworm-isnt-a-worm"
INK = hexc("#3a2a1a")
CX = 540
TOP_LABEL_Y = 530
SKIN_Y = scenery.SKIN_Y
ROOT_Y = SKIN_Y + 310                  # where a hair starts, deep in the skin
DARK_SKIN = Palette("#7a4a30", "#a06e4e", "#55301e", "#2c170d")


def build(style_name):
    st = styles.get(style_name)
    TEASER = 0.9
    track, Q, caps, end = narrate(SCRIPT, os.path.join(HERE, "voice_cache"), t0=TEASER + 0.15)
    Y1 = Q["end"].end + 1.75
    DUR = Y1 + 4.6
    tl = Timeline(DUR, captions=caps)
    ctx = {"style": st, "vignette": bg.vignette(), "watermark": True, "fade_in": 0.0}
    q = Q

    # ---------------------------------------------------------------- small shared pieces
    def kit(c, t, x, y, s, off=0.4, **kw):
        kw.setdefault("eyes", 0.0 if blinking(t, off, 2.9) else 1.0)
        kw.setdefault("breathe", math.sin(t * 2.4 + off))
        kw.setdefault("sway", t * 1.7 + off)
        kw.setdefault("ear", 0.5 * math.sin(t * 1.9 + off) * (math.sin(t * 0.8 + off) > 0.3))
        peaches.draw(c, st, x, y, s, **kw)

    def other(c, t, x, y, s, flip=False, off=1.5, **kw):
        c.save()
        c.translate(x, y)
        c.scale(-1 if flip else 1, 1)
        with art.black_kitten():
            kit(c, t, 0, 0, s, off=off, **kw)
        c.restore()

    def big_cat(c, t, x, y, s, flip=False, **kw):
        kw.setdefault("eyes", 0.1 if blinking(t, 1.3, 3.3) else 1.0)
        kw.setdefault("breathe", math.sin(t * 1.8))
        kw.setdefault("tail", t * 1.3)
        c.save()
        c.translate(x, y)
        c.scale(-1 if flip else 1, 1)
        mochi.draw(c, st, 0, 0, s, **kw)
        c.restore()

    def bulb(c, x, w):
        """The living root, over the bottom end of the hair."""
        ellipse(c, x, ROOT_Y, w * 0.60, 56)
        g = cairo.RadialGradient(x - w * 0.15, ROOT_Y - 18, 4, x, ROOT_Y, w * 0.62)
        g.add_color_stop_rgba(0, *hexc("#fff0e2"))
        g.add_color_stop_rgba(1, *hexc("#e3bfa6"))
        c.set_source(g)
        c.fill_preserve()
        c.set_source_rgba(*hexc("#8d6250")[:3], 0.85)
        c.set_line_width(4.5)
        c.stroke()

    def hair(x, lean=100.0, w=120.0, seed=1, col="#f3e6d6"):
        return lime.Hair([(x, ROOT_Y), (x, SKIN_Y), (x + lean * 0.35, 800), (x + lean, -60)], w=w, w1=w * 0.66, col=col, seed=seed, low=0.06)

    def inner_world(L, q_, fx, fy, fn):
        """A picture from down in her coat, drawn inside a lens: world point (fx, fy) in the middle, scaled by q_."""
        def inner(cc):
            cc.save()
            cc.translate(L[0], L[1])
            cc.scale(q_, q_)
            cc.translate(-fx, -fy)
            fn(cc)
            cc.restore()
        return inner

    SPORED = lime.Hair([(120, 1120), (380, 980), (720, 960), (980, 800)], w=120, w1=96, seed=31, col="#c9ced8")

    def spored_hair(L, t, q_=0.42, backdrop="#f3dfcf", weave=False):
        """In a lens: one loose hair with its coat of spores."""
        def fn(cc):
            cc.set_source_rgba(*hexc(backdrop))
            cc.paint()
            if weave:                                        # threads of the blanket
                for j in range(-2, 9):
                    for i, (col, dk) in enumerate((("#e7ada2", "#b9736a"), ("#f7ddcf", "#cf9a8c"))):
                        yy = 420 + j * 170 + i * 85
                        for ww, cl in ((78, dk), (62, col)):
                            cc.move_to(-200, yy + 30)
                            cc.curve_to(200, yy - 50, 420, yy + 90, 620, yy)
                            cc.curve_to(820, yy - 70, 1000, yy + 60, 1300, yy)
                            cc.set_source_rgba(*hexc(cl))
                            cc.set_line_width(ww)
                            cc.stroke()
            cc.save()
            cc.translate(550, 960)
            cc.rotate(0.05 * math.sin(t * 1.2))
            cc.translate(-550, -960)
            SPORED.draw(cc, inside=0.9, coat=1.0, jag0=True)
            cc.restore()
        return inner_world(L, q_, 550, 955, fn)

    # ================================================================== R. the hook
    P0, L0 = q["peaches"].start, q["lime"].start
    ISNT, FUNG, HAIRW = q["hook"].word("isn't"), q["fungus"].word("fungus"), q["fungus"].word("hair")
    HKX, HKY, HKS = 395, 1490, 2.05
    cam_h = keyed_cam([(0.0, 1.0, 540, 1130), (ISNT, 1.03, 500, 1110), (P0 + 0.1, 1.14, 430, 1060)])
    HOOK_HAIRS = [hair(150, 60, seed=3), hair(930, 90, seed=4)]

    def s_hook(c, t, ctx):
        cam = cam_h(t)
        scr = max(1 - ease(prog(t, 1.9, 2.4)), window(t, HAIRW + 0.15, P0 + 0.3, 0.3, 0.1))
        tilt = -0.35 * scr
        pose = dict(sit=1, scratch=scr, rake=math.sin(t * 24) * scr)
        c.save()
        cam.apply(c)
        paint(c, scenery.kitten_room())
        scenery.basket(c, 130, 1290, 0.72)
        kit(c, t, HKX, HKY, HKS, tilt=tilt, eyes=lerp(0.0 if blinking(t, 0.4, 2.9) else 1.0, 0.30, scr), happy=0.4 + 0.5 * scr, **pose)
        c.restore()
        gone = prog(t, ISNT + 0.38, ISNT + 0.72)
        grow = ease(prog(t, FUNG - 0.5, HAIRW + 0.3))
        big = ease(prog(t, ISNT + 0.5, FUNG + 0.2))
        L_H = (lerp(778, 765, big), lerp(1345, 1350, big), lerp(142, 158, big))

        def skin(cc):
            paint(cc, scenery.fur_skin())
            for h in HOOK_HAIRS:
                h.draw(cc, inside=grow)
            if grow > 0:
                lime.draw(cc, st, 540, SKIN_Y - 46, 1.15, t, grow, face=False, skin=True)
            if gone < 1:
                k = 1 + 0.25 * math.sin(math.pi * min(1, gone * 2)) - ease(prog(gone, 0.4, 1))
                art.worm(cc, 540, 1090, 2.35 * k, t)
        lens(c, *L_H, inner_world(L_H, 0.45, 540, 1150, skin), 1 - prog(t, P0 - 0.2, P0), t)      # no thread: it would cross her face
        if gone < 1:                                         # crossed out from the first frame, and hit again on "isn't"
            hit = 1 + 0.35 * window(t, ISNT - 0.05, ISNT + 0.35, 0.1, 0.2)
            badge(c, L_H[0] + 96, L_H[1] - 104, False, 1 - gone, r=50 * hit)
        label(c, "What ringworm really is", CX, 545, 1 - ease(prog(t, 1.15, 1.45)), size=50)            # the thumbnail

    tl.add(s_hook, 0.0, P0 + 0.05, trans_dur=0.3)

    # ================================================================== R. Peaches
    OLD, ROUND, PATCH = q["peaches"].word("old"), q["peaches"].word("round"), q["peaches"].word("patch")
    W1 = P0 + 1.75
    PS = 1.9
    X1 = 470.0
    BAT0, BAT1 = OLD - 0.45, ROUND - 0.15
    cam_p = keyed_cam([(P0 - 0.05, 1.0, 540, 1130), (OLD, 1.04, 540, 1120), (ROUND, 1.16, 520, 1040), (PATCH + 0.1, 1.75, 500, 940), (L0 + 0.2, 1.9, 500, 925)])

    def pk_pose(t):
        walk_k = prog(t, P0 - 0.35, W1)                      # a steady trot, then she stops and sits
        x = lerp(-120, X1, walk_k)
        sit = ease(prog(t, W1, W1 + 0.55))
        bat = window(t, BAT0, BAT1, 0.2, 0.25)
        kw = dict(sit=sit, bat=bat, swing=math.sin((t - BAT0) * 11) * bat)
        if walk_k < 1:
            kw["walk"] = ((x - X1) / (peaches.WALK_STEP * PS)) % 1.0
        return x, kw, lerp(0.95, 0.40, sit) + 0.3 * bat, 0.28 * bat

    def s_peaches(c, t, ctx):
        cam = cam_p(t)
        x, kw, yaw, nod = pk_pose(t)
        c.save()
        cam.apply(c)
        paint(c, scenery.kitten_room())
        scenery.basket(c, 130, 1290, 0.72)
        roll = ease(prog(t, P0 - 0.6, W1 - 0.2))
        knock = ease(prog(t, BAT0 + 0.25, BAT1 + 0.5))
        bx = lerp(330, 745, roll) + 85 * knock
        scenery.wool(c, bx, 1440, 58, roll=bx / 58)
        kit(c, t, x, 1490, PS, yaw=yaw, nod=nod, happy=0.8, look=(0.4 * kw["bat"], 0.5 * kw["bat"]), tail=lerp(0.95, 0.0, kw["sit"]), **kw)
        c.restore()
        hx, hy = cam.screen(*peaches.head_world(x, 1490, PS, (0, -112), **kw))
        tag(c, "Peaches", hx, hy, window(t, q["peaches"].word("Peaches") - 0.1, ROUND - 0.1, 0.25, 0.2), sub="a kitten")

    tl.add(s_peaches, P0 - 0.05, L0 + 0.35, transition="cut")

    # ================================================================== S. Lime
    E0, S0 = q["eat"].start, q["spores"].start
    THR = q["lime"].word("threads")
    LX, LY = 540, SKIN_Y - 48
    cam_l = keyed_cam([(L0 - 0.1, 1.0, 540, 1130), (L0 + 1.2, 1.16, 540, 1230), (E0 + 0.1, 1.04, 540, 1150)])
    HL = [hair(165, 40, seed=11), hair(915, 60, seed=12)]

    def s_lime(c, t, ctx):
        cam = cam_l(t)
        g = lerp(0.42, 1.0, ease(prog(t, q["lime"].word("body") - 0.5, THR + 0.6)))
        c.save()
        cam.apply(c)
        paint(c, scenery.fur_skin())
        for h, x in zip(HL, (165, 915)):
            scenery.follicle(c, x, 120)
            h.draw(c)
            bulb(c, x, 120)
        lime.draw(c, st, LX, LY, 1.22, t, g, skin=True, eyes=0.0 if blinking(t, 0.9, 3.0) else 1.0, look=(0.5 * math.sin(t * 0.9), -0.2), happy=0.9)
        c.restore()
        a, b = cam.screen(LX, LY - 66)
        tag(c, "Lime", a, b, window(t, q["lime"].word("Lime") - 0.1, q["lime"].word("body") + 0.1, 0.25, 0.25), sub="the ringworm fungus")
        label(c, "greatly magnified: it is really see-through", CX, TOP_LABEL_Y, window(t, q["lime"].word("body") + 0.25, E0 + 0.1, 0.3, 0.05), size=38)

    tl.add(s_lime, L0 - 0.25, E0 + 0.1, transition="iris", iris_center=lambda t: (500, 800))

    # ================================================================== S. in a hair
    GROW, FEED, SNAP = q["eat"].word("grow"), q["eat"].word("feed"), q["eat"].word("snap")
    cam_e = keyed_cam([(E0 - 0.1, 1.06, 540, 1200), (FEED, 1.14, 560, 1120), (SNAP - 0.1, 1.22, 560, 1060), (S0 + 0.1, 1.0, 540, 1110)])
    HM = hair(545, 60, w=150, seed=21)
    HB = [hair(150, 30, w=108, seed=22), hair(935, 50, w=108, seed=23)]
    UB = 0.345

    def s_eat(c, t, ctx):
        cam = cam_e(t)
        ins = ease(prog(t, GROW - 0.35, FEED + 0.9))
        sick = ease(prog(t, FEED, SNAP - 0.1))
        c.save()
        cam.apply(c)
        paint(c, scenery.fur_skin())
        for h, x in zip(HB, (150, 935)):
            scenery.follicle(c, x, 108)
            h.draw(c, inside=0.8 * ins, sick=0.7 * sick)
            bulb(c, x, 108)
        scenery.follicle(c, 545, 150)
        # Lime sits on the skin beside the hair; its threads reach in
        lime.draw(c, st, 330, SKIN_Y - 36, 0.86, t, 1.0, w=15, eyes=0.0 if blinking(t, 1.7, 2.8) else 1.0, look=(0.7, -0.3), happy=0.8, skin=True)
        bend = 0.012 * math.sin(t * 22) * window(t, SNAP - 0.5, SNAP + 0.02, 0.3, 0.02)
        fall = max(0.0, t - SNAP)
        px, py = HM.at(UB)
        if fall <= 0:
            c.save()
            c.translate(px, py)
            c.rotate(bend)
            c.translate(-px, -py)
            HM.draw(c, inside=ins, sick=sick)
            c.restore()
            for j in range(6):                               # fine cracks where it will give way
                u = UB + 0.010 * (j - 2.5)
                k = ease(prog(t, SNAP - 0.9 + 0.08 * j, SNAP - 0.3 + 0.08 * j))
                if k > 0:
                    a, b = HM.at(u, (-1) ** j * 0.98), HM.at(u + 0.006, (-1) ** j * (0.98 - 0.9 * k))
                    st.line(c, [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 8), b], 4.5, hexc("#4a3226"), 0.9)
        else:
            HM.draw(c, inside=1.0, sick=1.0, u1=UB - 0.012, jag1=True)
            c.save()
            c.translate(px + 150 * fall + 900 * fall * fall, py + 40 * fall + 330 * fall * fall)      # it topples out of the picture to the right
            c.rotate(min(1.9, 0.5 * fall + 1.15 * fall * fall))
            c.translate(-px, -py)
            HM.draw(c, inside=1.0, sick=1.0, u0=UB + 0.014, jag0=True)
            c.restore()
            r = rng(9)
            for j in range(12):                              # splinters
                vx, vy = r.uniform(-260, 260), r.uniform(-420, -60)
                ellipse(c, px + vx * fall, py + vy * fall + 900 * fall * fall, r.uniform(6, 13), r.uniform(2.5, 4.5), r.uniform(0, 3) + 5 * fall)
                c.set_source_rgba(*hexc("#e8d9bd")[:3], max(0, 1 - fall))
                c.fill()
        bulb(c, 545, 150)
        r = rng(14)
        for j in range(16):                                  # crumbs of hair as it is eaten from inside
            t1 = FEED + r.uniform(0, SNAP - FEED)
            k = prog(t, t1, t1 + 0.9)
            x0, y0 = HM.at(r.uniform(0.22, 0.60), r.choice((-1, 1)))
            dx, rad = r.uniform(-60, 60), r.uniform(4, 7)
            if 0 < k < 1:
                c.arc(x0 + dx * k, y0 + 190 * k * k, rad * (1 - 0.5 * k), 0, TAU)
                c.set_source_rgba(*hexc("#cbb48c")[:3], 1 - k)
                c.fill()
        c.restore()
        label(c, "it only eats the dead part, not the living root", CX, TOP_LABEL_Y, window(t, FEED - 0.1, S0 + 0.1, 0.3, 0.05), size=38)

    tl.add(s_eat, E0 - 0.05, S0 + 0.1, transition="cut")

    # ================================================================== S. the spores
    T0 = q["last"].start
    COAT, SPO, EACH1, NEW = q["spores"].word("builds"), q["spores"].word("spores"), q["spores"].word("one"), q["spores"].word("fungus")
    cam_s = keyed_cam([(S0 - 0.1, 1.0, 540, 1130), (SPO, 1.22, 520, 1010), (EACH1 - 0.1, 1.22, 560, 1080), (NEW, 1.9, 720, 1220), (T0 + 0.1, 2.05, 740, 1230)])
    HS = hair(400, 70, w=165, seed=41)
    HS2 = hair(90, 30, w=110, seed=42)
    DROP = (720, 1312)

    def s_spores(c, t, ctx):
        cam = cam_s(t)
        coat = ease(prog(t, COAT - 0.5, SPO + 0.35))
        c.save()
        cam.apply(c)
        paint(c, scenery.fur_skin())
        scenery.follicle(c, 90, 110)
        HS2.draw(c, inside=0.9, coat=coat, sick=0.4)
        bulb(c, 90, 110)
        scenery.follicle(c, 400, 165)
        HS.draw(c, inside=1.0, coat=coat, sick=0.35, spore=9.5)
        bulb(c, 400, 165)
        k = prog(t, EACH1 - 0.35, EACH1 + 0.75)              # one of them comes away and settles on the skin
        if k > 0:
            x0, y0 = HS.at(0.44, 1.1)
            sx = lerp(x0, DROP[0], ease(k)) + 18 * math.sin(k * 9) * (1 - k)
            sy = lerp(y0, DROP[1], k * k * (3 - 2 * k))
            lime.sprout(c, sx, sy, lerp(0.75, 1.05, ease(prog(t, EACH1, NEW))), prog(t, EACH1 + 0.7, NEW + 0.55), ang=-0.55)
        r = rng(15)
        for j in range(10):                                  # a few more drift off
            t1 = SPO + 0.2 + 0.28 * j
            kk = prog(t, t1, t1 + 2.6)
            x0, y0 = HS.at(r.uniform(0.35, 0.62), r.choice((-1.1, 1.1)))
            dx, dy = r.uniform(-160, 260), r.uniform(-80, 260)
            if 0 < kk < 1:
                lime.draw_spore(c, x0 + dx * kk + 14 * math.sin(t * 2 + j), y0 + dy * kk, 9.5, min(1, 6 * kk) * (1 - prog(kk, 0.75, 1)))
        c.restore()
        label(c, "each is about 3 thousandths of a millimetre", CX, TOP_LABEL_Y, window(t, SPO - 0.4, NEW + 0.1, 0.3, 0.25), size=38)

    tl.add(s_spores, S0 - 0.05, T0 + 0.1, transition="cut")

    # ================================================================== R. loose hairs
    F0 = q["from"].start
    CARRY, DRY, YEAR = q["last"].word("carry"), q["last"].word("dry"), q["last"].word("year")
    cam_o = keyed_cam([(T0 - 0.1, 1.12, 470, 1150), (DRY - 0.2, 1.0, 540, 1130), (F0 + 0.1, 1.07, 540, 1100)])
    L_L = (700, 1120, 172)
    r0 = rng(51)
    HAIRS = [(r0.uniform(-0.9, 0.2), r0.uniform(430, 1010), r0.uniform(1300, 1530), r0.uniform(0, 3), r0.uniform(60, 90), r0.uniform(1.5, 2.6),
              r0.choice(("#8f97a6", "#b3bac6", "#e9b48e", "#fffaf2"))) for _ in range(15)]
    HAIRS[0] = (-0.5, 690, 1430, 0.25, 84, 1.3, "#8f97a6")

    AND = q["last"].word("and")

    def s_dry(c, t, ctx):
        """The same corner, only the blanket and the hairs, while the months go by."""
        cam = cam_o2(t)
        c.save()
        cam.apply(c)
        paint(c, scenery.kitten_room())
        art.calendar(c, 290, 850, 1.10, 11.99 * ease(prog(t, DRY - 0.1, YEAR + 0.55)))
        scenery.blanket(c, 560, 1500, 1.10)
        r = rng(52)
        for j in range(13):
            x1, y1, a, L = r.uniform(190, 960), r.uniform(1462, 1506), r.uniform(0, 3), r.uniform(60, 92)
            art.loose_hair(c, x1, y1, L, a, curl=0.22, col=r.choice(("#8f97a6", "#b3bac6", "#e9b48e", "#fffaf2")), w=3.8)
        art.loose_hair(c, 640, 1476, 96, 0.2, curl=0.2, col="#8f97a6", w=4.6)
        for j in range(26):                                  # dust turning in the light
            x1, y1 = r.uniform(240, 960), r.uniform(820, 1460)
            ph = r.uniform(0, 6)
            c.arc(x1 + 26 * math.sin(t * 0.8 + ph), y1 + 20 * math.sin(t * 0.6 + ph * 2) + 12 * t % 30, r.uniform(1.6, 3.4), 0, TAU)
            c.set_source_rgba(1, 0.98, 0.86, 0.35 + 0.3 * math.sin(t * 1.6 + ph))
            c.fill()
        c.restore()
        lens_on(c, t, L_L2, cam.screen(640, 1476), spored_hair(L_L2, t, q_=0.46), window(t, AND + 0.05, F0 + 0.1, 0.4, 0.05))
        label(c, "in damp places, they die much sooner", CX, TOP_LABEL_Y, window(t, q["last"].word("home") - 0.1, F0 + 0.1, 0.3, 0.05), size=38)

    cam_o2 = keyed_cam([(AND - 0.1, 1.0, 540, 1130), (F0 + 0.1, 1.16, 560, 1160)])
    L_L2 = (690, 1130, 190)

    def s_last(c, t, ctx):
        cam = cam_o(t)
        scr = 1 - ease(prog(t, CARRY + 0.5, CARRY + 1.0))
        c.save()
        cam.apply(c)
        paint(c, scenery.kitten_room())
        scenery.blanket(c, 730, 1480, 0.82)
        pose = dict(sit=1, scratch=scr, rake=math.sin(t * 24) * scr)
        kit(c, t, 285, 1440, 1.45, tilt=-0.33 * scr, happy=0.6, eyes=lerp(0.0 if blinking(t, 0.2, 2.8) else 1.0, 0.3, scr), look=(0.5, 0.4), yaw=0.45, **pose)
        hx, hy = peaches.patch_world(285, 1440, 1.45, yaw=0.45, tilt=-0.33 * scr, **pose)
        for dt, x1, y1, a, L, dur, col in HAIRS:             # they float off, turn over in the air and land
            k = prog(t, T0 + 0.35 + dt, T0 + 0.35 + dt + dur + 0.6)
            if k <= 0:
                continue
            e = 1 - (1 - k) ** 2
            x = lerp(hx, x1, e) + 16 * math.sin(t * 2.2 + a * 5) * (1 - k)
            y = lerp(hy, y1, k * k) - 150 * math.sin(math.pi * k) * (1 - k)
            art.loose_hair(c, x, y, L, a + 2.6 * (1 - k) ** 2, curl=0.22, col=col, w=3.6)
        c.restore()
        lens_on(c, t, L_L, cam.screen(690, 1430), spored_hair(L_L, t), window(t, CARRY + 0.55, AND + 0.1, 0.35, 0.05))

    tl.add(s_last, T0 - 0.05, AND - 0.05, transition="cut")
    tl.add(s_dry, AND - 0.1, F0 + 0.1, transition="cut")

    # ================================================================== R. from another cat
    R0 = q["ring"].start
    GROWN, ANOT, EVEN, BLAN = q["from"].word("grown"), q["from"].word("another"), q["from"].word("even"), q["from"].word("blanket")
    KS = 1.5
    cam_f = keyed_cam([(F0 - 0.1, 1.0, 540, 1130), (ANOT, 1.06, 540, 1150), (EVEN + 0.1, 1.28, 540, 1190)])

    def s_from(c, t, ctx):
        cam = cam_f(t)
        c.save()
        cam.apply(c)
        paint(c, scenery.kitten_room())
        big_cat(c, t, 182, 1272, 1.30, happy=0.7, eyes=0.9 if not blinking(t, 1.3, 3.2) else 0.0)
        near = ease(prog(t, ANOT - 0.35, ANOT + 0.35))
        w = (t - F0) * 8.5
        b1, b2 = (1 - near) * max(0.0, math.sin(w)) ** 0.6, (1 - near) * max(0.0, -math.sin(w)) ** 0.6
        kit(c, t, 255 + 42 * near, 1500, KS, sit=1, bat=b1, swing=math.sin(w * 2), yaw=0.75 + 0.25 * near, nod=-0.05 + 0.1 * near, happy=0.9, look=(0.6, 0),
            patch=ease(prog(t, ANOT + 0.55, EVEN - 0.15)))         # how it began: she has no patch until the hairs reach her
        other(c, t, 825 - 42 * near, 1500, KS, flip=True, sit=1, bat=b2, swing=math.sin(w * 2), yaw=0.75 + 0.25 * near, happy=0.9, look=(0.6, 0))
        if near > 0.3:                                       # nose to nose: a few hairs go across
            for j in range(5):
                k = prog(t, ANOT + 0.02 + 0.12 * j, ANOT + 0.95 + 0.12 * j)
                if 0 < k < 1:
                    art.loose_hair(c, lerp(650, 440, k), 1345 + 12 * j - 50 * math.sin(math.pi * k), 56, 0.6 + 3 * k + j, col="#55525e", w=4.4)
        c.restore()
        label(c, "a kitten's defences may still be growing", CX, TOP_LABEL_Y, window(t, GROWN - 0.1, EVEN, 0.3, 0.1), size=38)

    tl.add(s_from, F0 - 0.05, EVEN - 0.02, transition="cut")

    cam_b = keyed_cam([(EVEN - 0.1, 1.12, 500, 1180), (R0 + 0.1, 1.24, 520, 1200)])
    L_B = (745, 790, 165)

    def s_blanket(c, t, ctx):
        cam = cam_b(t)
        c.save()
        cam.apply(c)
        paint(c, scenery.kitten_room())
        scenery.blanket(c, 540, 1500, 1.06)
        art.loose_hair(c, 800, 1478, 84, 0.3, col="#55525e", w=4.6)
        art.loose_hair(c, 900, 1492, 66, -0.5, col="#55525e", w=4.2)
        knead = math.sin((t - EVEN) * 7)
        k = ease(prog(t, EVEN - 0.1, EVEN + 0.5))
        with art.ginger_kitten():                            # another kitten, still without a patch
            kit(c, t, 400, 1482, 1.75, patch=0.9 * ease(prog(t, BLAN + 0.15, R0)), crouch=0.45 + 0.35 * k, yaw=0.85, nod=0.15 + 0.22 * k + 0.05 * knead, happy=0.9,
                eyes=0.0 if blinking(t, 0.9, 2.2) else 0.75, tail=0.75)
        c.restore()
        lens_on(c, t, L_B, cam.screen(800, 1478), spored_hair(L_B, t, weave=True), window(t, BLAN - 0.45, R0 + 0.1, 0.35, 0.05))

    tl.add(s_blanket, EVEN - 0.05, R0 + 0.1, transition="cut")

    # ================================================================== people
    N0 = q["name"].start
    ON, SPREADS, MID, RING = q["ring"].word("On"), q["ring"].word("spreads"), q["ring"].word("middle"), q["ring"].word("leaves")
    cam_g = keyed_cam([(R0 - 0.1, 1.0, 540, 1130), (ON + 0.1, 1.14, 540, 1100)])

    def s_girl(c, t, ctx):
        cam = cam_g(t)
        c.save()
        cam.apply(c)
        paint(c, scenery.kitten_room())
        pet = 0.5 - 0.5 * math.cos(t * 2.6)                  # one hand strokes down her back, the other holds her chest
        art.girl(c, st, 540, 800, 0.95, t, (396 - 14 * pet, 1268 + 92 * pet, 0.95 + 0.2 * pet), (640, 1330, math.pi - 0.15), blink=blinking(t, 0.6, 2.8),
                 look=(-0.1, 0.7), front=lambda cc: kit(cc, t, 520, 1480, 1.38, sit=1, yaw=0.2, nod=-0.06, happy=1.0, shadow=False, tilt=0.05 * math.sin(t * 1.3),
                                                        tail=0.25, eyes=0.35 if not blinking(t, 0.3, 2.2) else 0.0))
        c.restore()

    tl.add(s_girl, R0 - 0.05, ON, transition="cut")

    cam_a = keyed_cam([(ON - 0.1, 1.0, 540, 1130), (MID, 1.03, 540, 1060), (N0 + 0.1, 1.07, 560, 1010)])

    def s_arms(c, t, ctx):
        cam = cam_a(t)
        k = prog(t, SPREADS - 0.55, RING + 0.25)
        c.save()
        cam.apply(c)
        g = cairo.LinearGradient(0, 170, 0, 2090)
        g.add_color_stop_rgba(0, *hexc("#dfe9e0"))
        g.add_color_stop_rgba(1, *hexc("#b9cdbd"))
        c.set_source(g)
        c.paint()
        br = 4 * math.sin(t * 1.6)
        slide = -620 * (1 - ease(prog(t, ON - 0.25, ON + 0.6)))
        art.forearm(c, st, 830 + br, person.SKIN, hexc("#cf4f42"), k, 3, lean=0.012 * math.sin(t * 1.3), dx=slide)
        art.forearm(c, st, 1170 - br, DARK_SKIN, hexc("#47302f"), k, 4, flip=True, lean=0.012 * math.sin(t * 1.3 + 1), dx=slide)
        c.restore()
        label(c, "red on light skin, brown or grey on darker skin", CX, TOP_LABEL_Y, window(t, MID - 0.3, N0 + 0.1, 0.3, 0.05), size=38)

    tl.add(s_arms, ON - 0.05, N0 + 0.1, transition="cut")

    # ================================================================== P. the name
    V0 = q["lamp"].start
    WORM, MIS = q["name"].word("worm"), q["name"].word("mistake")

    def s_name(c, t, ctx):
        card(c)
        k = ease(prog(t, N0 - 0.1, V0))
        c.save()
        z = lerp(1.0, 1.10, k)
        c.translate(540, 780)
        c.rotate(lerp(-0.025, 0.0, k))
        c.scale(z, z)
        c.translate(-540, -780)
        st.shadow(c, 540, 1290, 380, 26, 0.16)
        c.rectangle(170, 446, 740, 824)                      # an old page
        g = cairo.LinearGradient(170, 400, 910, 1270)
        g.add_color_stop_rgba(0, *hexc("#f1dfb6"))
        g.add_color_stop_rgba(1, *hexc("#d9bd86"))
        c.set_source(g)
        c.fill_preserve()
        c.set_source_rgba(*hexc("#7d5b34")[:3], 0.75)
        c.set_line_width(4)
        c.stroke()
        c.rectangle(196, 472, 688, 772)
        c.set_source_rgba(*hexc("#7d5b34")[:3], 0.45)
        c.set_line_width(2.5)
        c.stroke()
        r = rng(61)
        for j in range(30):                                  # old stains
            c.arc(r.uniform(210, 870), r.uniform(486, 1230), r.uniform(4, 34), 0, TAU)
            c.set_source_rgba(*hexc("#a97c45")[:3], 0.06)
            c.fill()
        for j in range(5):                                   # lines of old handwriting
            y = 1085 + j * 34
            c.move_to(250, y)
            for i in range(1, 100):
                x = 250 + i * (5.9 if j < 4 else 3.6)
                c.line_to(x, y + 6 * math.sin(i * 1.35 + j) * (0.4 + 0.6 * abs(math.sin(i * 0.37 + j * 2))))
            c.set_source_rgba(*hexc("#6b4a2a")[:3], 0.42)
            c.set_line_width(2.6)
            c.stroke()
        out = ease(prog(t, MIS - 0.15, MIS + 0.45))
        wake = window(t, WORM - 0.15, MIS, 0.2, 0.4)
        c.push_group()
        art.worm(c, 540, 715, 1.68 + 0.06 * wake * math.sin(t * 9), t * 0.6, ink=True)
        c.pop_group_to_source()
        c.paint_with_alpha(1 - 0.62 * out)
        tx.center(c, "ring", 415, 1000, 112, hexc("#5b3d26"), 1, bold=True)
        tx.center(c, "worm", 668, 1000, 112, hexc("#5b3d26"), 1 - 0.45 * out, bold=True)
        if out > 0:                                          # struck out
            for (x0, y0, x1, y1), a in (((525, 968, 815, 958), 0), ((385, 590, 695, 850), 0.25)):
                e = ease(prog(out, a, a + 0.75))
                if e > 0:
                    art.stroke(c, [(lerp(x0, x1, u / 20 * e), lerp(y0, y1, u / 20 * e) + 5 * math.sin(u * 0.35)) for u in range(21)], 13, hexc("#c2493c"), 0.9)
        c.restore()
        c.restore()
        label(c, "the word is about 600 years old", CX, TOP_LABEL_Y, window(t, N0 + 0.25, V0 + 0.1, 0.3, 0.05), size=40)

    tl.add(s_name, N0 - 0.05, V0 + 0.1, transition="cut")

    # ================================================================== V. the lamp
    G0, Y0, X0 = q["glow"].start, q["why"].start, q["test"].start
    OFF, LAMP, ONW = q["lamp"].word("off"), q["lamp"].word("lamp"), q["lamp"].word("on")
    SHINE = q["glow"].word("shine")
    KVX, KVY, KVS = 425, 1462, 1.8
    cam_v = keyed_cam([(V0 - 0.1, 1.0, 540, 1130), (LAMP, 1.06, 540, 1090), (G0 + 0.2, 1.32, 500, 1010), (Y0 + 0.1, 1.95, 475, 985)])
    LP = (462, 728, 0.30)                                    # lamp: place and angle of the handle
    VX, VY, VS = 838, 760, 0.95                              # the vet

    def exam(c, t, dark, on, arrive, glow, who="peaches", tilt=0.0):
        """The examining table: the kitten on a towel, the vet behind with the lamp."""
        paint(c, scenery.clinic())
        person.draw_body(c, st, VX, VY, VS)
        person.draw_head(c, st, VX, VY, VS, t, ang=-0.06 + 0.02 * math.sin(t * 1.2), blink=blinking(t, 0.9, 3.0), mouth="smile", look=(-0.9, 0.5))
        lx, ly, la = LP[0] + 215 * (1 - arrive), LP[1] + 530 * (1 - arrive), LP[2] + 0.5 * (1 - arrive)
        gx, gy = art.lamp_grip(lx, ly, la, 0.78)             # he raises it from behind the table
        sh = (VX + 158 * VS, VY + 300 * VS)
        a_, b_ = 285.0, 335.0                                # upper arm, forearm: one elbow, low on his side
        d_ = min(math.dist(sh, (gx, gy)), a_ + b_ - 3)
        th = math.acos(max(-1.0, min(1.0, (a_ * a_ + d_ * d_ - b_ * b_) / (2 * a_ * d_))))
        aa = math.atan2(gy - sh[1], gx - sh[0]) - th
        el = (sh[0] + a_ * math.cos(aa), sh[1] + a_ * math.sin(aa))
        art.vet_arm(c, st, sh, el, (gx, gy))
        art.fist(c, st, gx, gy, la, el, 1.0, "back")
        art.lamp(c, lx, ly, la, 0.78)
        art.fist(c, st, gx, gy, la, el, 1.0, "front")
        scenery.table(c)
        scenery.towel(c, 430, 1450, 0.92)
        kw = dict(sit=1, yaw=0.42, nod=-0.05, tilt=tilt, look=(0.0, -0.4 * arrive), happy=0.5)
        (kit if who == "peaches" else other)(c, t, KVX, KVY, KVS, **kw)
        art.darken(c, dark)
        if on > 0:                                           # the violet light falls on her
            c.save()
            c.set_operator(cairo.OPERATOR_ADD)
            g = cairo.RadialGradient(lx, ly + 90, 30, lx + 20, ly + 210, 430)
            g.add_color_stop_rgba(0, 0.36, 0.20, 0.85, 0.42 * on)
            g.add_color_stop_rgba(0.5, 0.26, 0.14, 0.70, 0.20 * on)
            g.add_color_stop_rgba(1, 0.2, 0.1, 0.6, 0)
            c.set_source(g)
            c.paint()
            c.restore()
            art.light_cone(c, lx, ly, KVX + 60, KVY - 440, 250, on)
            art.lamp(c, lx, ly, la, 0.78, on, light=True)
        if glow > 0:
            peaches.draw_glow(c, KVX, KVY, KVS, glow, t, yaw=0.42, nod=-0.05, tilt=tilt, sit=1, breathe=math.sin(t * 2.4 + 0.4), sway=t * 1.7 + 0.4)

    def s_lamp(c, t, ctx):
        cam = cam_v(t)
        dark = 0.25 * prog(t, OFF, OFF + 0.06) + 0.75 * ease(prog(t, OFF + 0.06, OFF + 0.35))
        on = 0.0 if t < ONW - 0.1 else ease(prog(t, ONW - 0.1, ONW + 0.25))
        c.save()
        cam.apply(c)
        exam(c, t, dark, on, ease(prog(t, OFF + 0.2, ONW - 0.25)), ease(prog(t, SHINE - 0.35, SHINE + 0.5)), tilt=0.05 * math.sin(t * 0.9))
        c.restore()
        if t > SHINE:
            px, py = cam.screen(*peaches.patch_world(KVX, KVY, KVS, yaw=0.42, nod=-0.05, sit=1))
            sparkles(c, px, py, t, SHINE + 0.15, n=8, r=165, col=(0.78, 1.0, 0.5), r0=0.6)

    tl.add(s_lamp, V0 - 0.05, Y0 + 0.1, transition="cut")

    # ================================================================== S. in the dark
    INSI = q["why"].word("inside")
    cam_w = keyed_cam([(Y0 - 0.1, 1.0, 540, 1130), (INSI, 1.2, 540, 1120), (X0 + 0.1, 1.42, 540, 1110)])
    HG = [hair(160, 40, w=108, seed=71), hair(540, 60, w=165, seed=72), hair(915, 50, w=108, seed=73)]

    def s_why(c, t, ctx):
        cam = cam_w(t)
        pulse = 0.88 + 0.12 * math.sin(t * 2.6)
        c.save()
        cam.apply(c)
        paint(c, scenery.fur_skin())
        for x, w in ((160, 108), (540, 165), (915, 108)):
            scenery.follicle(c, x, w)
        lime.draw(c, st, 325, SKIN_Y - 32, 0.72, t, 1.0, w=15, skin=True, look=(0.6, -0.4), eyes=0.0 if blinking(t, 0.2, 2.6) else 1.0)
        lime.draw(c, st, 735, SKIN_Y - 28, 0.60, t + 2, 1.0, w=15, skin=True, face=False)
        art.darken(c, 1.0, (0.24, 0.20, 0.50))
        for h, gl in zip(HG, (0.0, 1.0, 0.85)):              # some of the hairs: the left one stays dark
            h.draw(c, inside=0.9 if gl else 0.0, coat=1.0 if gl else 0.0, glow=gl * pulse, dim=1.0, sick=0.3, spore=9.0)
        for x, w in ((160, 108), (540, 165), (915, 108)):    # the living roots, in the dark
            ellipse(c, x, ROOT_Y, w * 0.60, 56)
            c.set_source_rgba(*hexc("#4a3a72"))
            c.fill_preserve()
            c.set_source_rgba(*hexc("#1b1440"))
            c.set_line_width(4.5)
            c.stroke()
        c.restore()
        label(c, "the spores themselves don't glow", CX, TOP_LABEL_Y, window(t, q["why"].word("Lime") - 0.1, X0 + 0.1, 0.3, 0.05), size=40)

    tl.add(s_why, Y0 - 0.05, X0 + 0.1, transition="cut")

    # ================================================================== V. not every case
    A0 = q["treat"].start
    SO, CHK, UPC = q["test"].word("so"), q["test"].word("checks"), q["test"].word("close")
    cam_n = keyed_cam([(X0 - 0.1, 1.10, 540, 1080), (SO, 1.26, 520, 1030)])

    def s_dark(c, t, ctx):
        cam = cam_n(t)
        c.save()
        cam.apply(c)
        k = ease(prog(t, SO - 0.36, SO - 0.06))
        exam(c, t, 1 - 0.92 * k, 1 - k, 1.0, 0.0, who="other", tilt=0.04 * math.sin(t * 1.3))
        c.restore()

    tl.add(s_dark, X0 - 0.05, SO, transition="cut")

    cam_t = keyed_cam([(SO - 0.1, 1.0, 540, 1130), (A0 + 0.1, 1.16, 540, 1180)])
    L_T, L_D = (320, 900, 184), (722, 900, 172)
    HT = lime.Hair([(60, 1260), (300, 1060), (640, 960), (1040, 690)], w=165, w1=140, seed=81, col="#c9ced8")

    def s_test(c, t, ctx):
        cam = cam_t(t)
        come = ease(prog(t, SO - 0.2, CHK - 0.05))
        c.save()
        cam.apply(c)
        paint(c, scenery.clinic())
        scenery.table(c, 1330)
        art.petri(c, 770, 1460, 0.86, ease(prog(t, SO, UPC + 0.3)))
        c.move_to(170, 1500)                                 # a glass slide
        c.line_to(215, 1430)
        c.line_to(505, 1430)
        c.line_to(480, 1500)
        c.close_path()
        c.set_source_rgba(*hexc("#eaf5f8")[:3], 0.9)
        c.fill_preserve()
        c.set_source_rgba(*hexc("#6f8f9c"))
        c.set_line_width(4)
        c.stroke()
        tipx, tipy = lerp(620, 350, come), lerp(1130, 1452, come) - 30 * math.sin(math.pi * come) + 2.5 * math.sin(t * 9) * (1 - come)
        hairs_at = (tipx - 25, tipy + 10)
        for j in range(4):                                   # a few of the hairs
            art.loose_hair(c, tipx - 34 + 5 * j, tipy + 4 + 5 * j, 92, 0.15 * j - 0.2, curl=0.14, col="#8f97a6", w=4.2)
        ang = -0.72
        away = ease(prog(t, CHK + 0.75, CHK + 1.5))          # the hairs stay on the glass, the tweezers leave
        tipx, tipy = tipx + 330 * away, tipy - 190 * away
        hx, hy = tipx + 158 * math.cos(ang), tipy + 158 * math.sin(ang)
        el, sh = (hx + 330, hy - 60), (hx + 800, hy - 420)
        art.vet_arm(c, st, sh, el, (hx, hy), 1.0)
        art.fist(c, st, hx, hy, ang, el, 1.08, "back", pal=art._glove())
        art.tweezers(c, tipx, tipy, ang, 0.95, open_=0.6 * prog(t, CHK + 0.5, CHK + 0.75))
        art.fist(c, st, hx, hy, ang, el, 1.08, "front", pal=art._glove())
        c.restore()

        def micro(cc):
            paint(cc, scenery.dish_bg())
            HT.draw(cc, inside=1.0, coat=1.0, sick=0.5, spore=10)
        lens_on(c, t, L_T, cam.screen(*hairs_at), inner_world(L_T, 0.46, 540, 985, micro), window(t, CHK - 0.15, A0 + 0.1, 0.35, 0.05))

        def dish(cc):
            paint(cc, scenery.dish_bg())
            for x, y, s, a in ((420, 900, 1.35, 0.55), (760, 1090, 1.15, -0.5), (720, 760, 0.95, 1.9)):
                lime.draw_spindle(cc, x, y, s, a + 0.06 * math.sin(t * 0.9 + x))
        lens_on(c, t, L_D, cam.screen(770, 1455), inner_world(L_D, 0.44, 560, 930, dish), window(t, UPC - 0.55, A0 + 0.1, 0.35, 0.05))
        label(c, "in a lab dish, it also grows big rough spores", CX, TOP_LABEL_Y, window(t, UPC - 0.85, A0 + 0.1, 0.3, 0.05), size=38)

    tl.add(s_test, SO - 0.03, A0 + 0.1, transition="cut")

    # ================================================================== R. getting over it
    Z0 = q["end"].start
    ENDW, TRT, HELPS = q["treat"].word("end"), q["treat"].word("treatment"), q["treat"].word("helps")
    B0, C0 = TRT - 0.28, HELPS - 0.22
    cam_h1 = keyed_cam([(A0 - 0.1, 1.04, 540, 1120), (B0 + 0.1, 1.26, 560, 1050)])

    def s_self(c, t, ctx):
        cam = cam_h1(t)
        k = prog(t, A0 + 0.35, ENDW + 0.3)
        c.save()
        cam.apply(c)
        paint(c, scenery.kitten_room())
        art.calendar(c, 285, 730, 1.12, 6 * ease(k))
        other(c, t, 560, 1490, lerp(1.62, 2.02, ease(k)), sit=1, yaw=0.35, happy=0.8, patch=1 - ease(prog(k, 0.15, 1.0)))
        c.restore()

    tl.add(s_self, A0 - 0.05, B0, transition="cut")

    cam_b2 = keyed_cam([(B0 - 0.1, 1.08, 540, 1140), (C0 + 0.1, 1.24, 540, 1120)])

    def s_bath(c, t, ctx):
        cam = cam_b2(t)
        c.save()
        cam.apply(c)
        paint(c, scenery.clinic())
        scenery.table(c, 1440)
        art.tub_back(c, 540, 1530, 1.16)
        rub = math.sin(t * 6.5)
        c.save()
        c.rectangle(190, 0, 800, 1400)                       # her tail stays in the tub
        c.clip()
        kit(c, t, 515, 1512, 1.72, happy=0.7, eyes=0.45 if not blinking(t, 0.1, 2.4) else 0.0, ear=-0.4, shadow=False, sway=0, tail=0.35, sit=1, yaw=0.40, nod=0.04,
            tilt=0.05 * rub)
        c.restore()
        fx, fy = 452, 1250                                   # foam on her back and neck
        art.foam(c, [(fx - 66 + 10 * rub, fy + 44, 40), (fx - 40, fy - 4, 44), (fx + 8 * rub, fy - 44, 38), (fx - 92, fy + 96, 42), (fx - 10, fy + 50, 46), (fx - 50, fy + 104, 40)], t)
        art.tub_front(c, 540, 1530, 1.16, t)
        art.open_glove(c, st, (-260, 760), (60, 1080), fx - 120 + 16 * rub, fy + 4 - 10 * rub, 0.75, 1, 1.45)
        art.open_glove(c, st, (1340, 800), (960, 1130), 668 - 12 * rub, 1262 + 8 * rub, 2.75, -1, 1.45)
        art.medicine(c, 905, 1556, 1.0)
        r = rng(91)
        for j in range(9):                                   # bubbles
            u = (t * 0.45 + r.random()) % 1.0
            x, y, R = 540 + r.uniform(-330, 330) + 14 * math.sin(t * 2 + j), 1330 - 460 * u, r.uniform(9, 20)
            c.arc(x, y, R, 0, TAU)
            c.set_source_rgba(1, 1, 1, 0.35 * (1 - u))
            c.fill_preserve()
            c.set_source_rgba(*hexc("#7fa9b8")[:3], 0.8 * (1 - u))
            c.set_line_width(2.5)
            c.stroke()
        c.restore()
        label(c, "medicine, plus special washes", CX, TOP_LABEL_Y, window(t, B0 - 0.1, C0 + 0.1, 0.15, 0.05), size=40)

    tl.add(s_bath, B0 - 0.03, C0, transition="cut")

    cam_c = keyed_cam([(C0 - 0.1, 1.0, 540, 1130), (Z0 + 0.1, 1.1, 540, 1120)])

    def s_home(c, t, ctx):
        cam = cam_c(t)
        c.save()
        cam.apply(c)
        paint(c, scenery.kitten_room())
        art.girl(c, st, 715, 800, 0.80, t, (640, 1262, 1.25), (800, 1262, math.pi - 1.25), blink=blinking(t, 0.6, 2.8), look=(-0.9, 0.5))
        art.pen_back(c, 268, 1500, 400)
        kit(c, t, 285, 1482, 1.20, sit=1, yaw=0.55, happy=1.0, patch=0.55, shadow=False, tail=0.5, look=(0.4, -0.2))
        art.pen_front(c, 268, 1524, 400)
        c.save()
        c.translate(1010, 1545)
        c.scale(-1, 1)
        biscuit.draw(c, st, 0, 0, 0.92, eyes=0.0 if blinking(t, 0.2, 3.0) else 1.0, happy=1.0, tail=t * 7, wag=0.8, breathe=math.sin(t * 2))
        c.restore()
        mochi.draw_sit(c, st, 590, 1530, 0.86, eyes=0.1 if blinking(t, 1.2, 3.1) else 1.0, happy=0.8, breathe=math.sin(t * 2), tail=t * 1.2, tilt=-0.05)
        c.restore()
        label(c, "dogs can catch it too, so every pet gets a check", CX, TOP_LABEL_Y, window(t, HELPS - 0.1, Z0 + 0.1, 0.3, 0.05), size=38)

    tl.add(s_home, C0 - 0.03, Z0 + 0.1, transition="cut")

    # ================================================================== R. three months later
    SOFT, AGAIN = q["end"].word("soft"), q["end"].word("again")
    ES = 2.12                                                # she has grown
    GO = AGAIN + 0.35                                        # she spots the wool
    cam_z = keyed_cam([(Z0 - 0.1, 1.62, 530, 900), (SOFT, 1.5, 530, 930), (GO, 1.06, 540, 1120), (Y1 + 0.1, 1.0, 540, 1130)])

    def s_after(c, t, ctx):
        cam = cam_z(t)
        patch = 0.8 * (1 - ease(prog(t, Z0 - 0.1, SOFT + 0.2)))
        wig = window(t, GO + 0.25, GO + 0.85, 0.2, 0.05)
        leap = prog(t, GO + 0.85, GO + 1.40)
        up = math.sin(math.pi * leap)
        down = ease(prog(t, GO - 0.05, GO + 0.35))           # sitting, then low on the ground with her rump up
        x = lerp(400, 600, leap)
        land = ease(prog(t, GO + 1.34, GO + 1.6))
        kw = dict(sit=1 - down, crouch=down * (1 - up) * lerp(1.0, 0.7, land), stretch=ease(min(1.0, up * 1.3)))
        c.save()
        cam.apply(c)
        paint(c, scenery.kitten_room())
        scenery.basket(c, 130, 1290, 0.72)
        art.calendar(c, 412, 612, 0.78, 2.999 * ease(prog(t, Z0 - 0.05, q["end"].word("later") + 0.45)) + 3)
        bx = lerp(1180, 800, ease(prog(t, GO - 0.7, GO + 0.1))) + 60 * land
        scenery.wool(c, bx, 1440, 58, roll=bx / 58)
        kit(c, t, x + 5 * math.sin(t * 26) * wig, 1490, ES * lerp(1, 0.90, down), yaw=lerp(0.35, 0.95, ease(prog(t, GO - 0.5, GO + 0.1))), patch=patch, happy=0.9,
            lift=58 * up, pitch=lerp(-0.22, 0.18, leap) * min(1, up * 2), look=(0.5 * down, 0.4 * down), tail=lerp(0.0, 0.45, down), nod=0.12 * down, **kw)
        c.restore()
        px, py = cam.screen(*peaches.patch_world(400, 1490, ES, sit=1))
        sparkles(c, px, py, t, SOFT, n=9, r=170, r0=0.55)

    tl.add(s_after, Z0 - 0.05, Y1 + 0.1, transition="cut")

    # ================================================================== end card
    def s_end(c, t, ctx):
        card(c)
        ta = ease(prog(t, Y1 + 0.1, Y1 + 0.5))
        lime.draw(c, st, 540 + 8 * math.sin(t * 0.8), 520 + 8 * math.sin(t * 1.1), 0.92, t, lerp(0.7, 1.0, ease(prog(t, Y1, Y1 + 1.6))), w=16,
                  eyes=0.0 if blinking(t, 0.7, 2.6) else 1.0, look=(0.4 * math.sin(t), 0), happy=1.0)
        sub = hexc("#8a5a3a")
        tx.center(c, "Microsporum canis", CX, 900, 62, INK, alpha=ta, italic=True)
        tx.center(c, "the fungus behind most ringworm in cats", CX, 960, 38, sub, alpha=ta * 0.9, italic=True)
        tx.center(c, "a vet can test for it and treat it", CX, 1018, 34, sub, alpha=ta * 0.9, italic=True)
        brand_plate(c, CX, 1190, ease(prog(t, Y1 + 0.2, Y1 + 0.7)))
        c.restore()

    tl.add(s_end, Y1, DUR + 0.1, transition="cut")

    # ================================================================== audio
    moods = [(0.0, "playful"), (P0, "cozy"), (L0, "curious"), (E0, "mystery"), (S0, "wonder"), (T0, "curious"), (F0, "playful"), (R0, "cozy"),
             (N0, "playful"), (V0, "mystery"), (G0, "wonder"), (X0, "curious"), (A0, "cozy"), (Z0, "finale")]
    make_audio = episode_audio(DUR, Q, SCRIPT, SFX, track, moods)
    return tl, ctx, make_audio, Q


LOOK = ["teaser", "worm_x", "threads", "walk", "bat", "patch", "lime", "lime_grown", "grow", "feed", "snapped", "coat", "sprout", "hairs", "year",
        "grown_cats", "another", "blanket", "girl", "arm_spot", "arm_ring", "name", "struck", "vet", "lamp_on", "shine", "green", "inside", "no_glow",
        "checks", "dish", "self", "bath", "home", "months", "soft", "pounce", "end"]


def look_times(Q):
    q = Q
    e = q["end"].end
    return dict(zip(LOOK, [
        0.0, q["hook"].word("isn't") + 0.3, q["fungus"].end, q["peaches"].word("Peaches") + 0.2, q["peaches"].word("old") + 0.2, q["peaches"].end + 0.2,
        q["lime"].word("fungus"), q["lime"].end + 0.3, q["eat"].word("into") + 0.4, q["eat"].word("until"), q["eat"].word("snap") + 0.38, q["spores"].word("spores") + 0.4,
        q["spores"].end + 0.3, q["last"].word("carry") + 0.5, q["last"].end + 0.2, q["from"].word("grown") + 0.2, q["from"].word("another") + 0.6, q["from"].end + 0.3,
        q["ring"].word("too"), q["ring"].word("outwards"), q["ring"].end + 0.2, q["name"].word("worm") + 0.5, q["name"].end + 0.3, q["lamp"].word("vet") + 0.3,
        q["lamp"].end + 0.35, q["glow"].word("shine") + 0.2, q["glow"].end + 0.3, q["why"].end + 0.2, q["test"].word("lights") + 0.2, q["test"].word("checks") + 0.35,
        q["test"].end + 0.3, q["treat"].word("over"), q["treat"].word("quicker"), q["treat"].end + 0.2, q["end"].word("later"), q["end"].word("again"),
        q["end"].word("again") + 1.45, e + 4.0]))


def key_times(Q):
    return list(look_times(Q).values())


def main():
    """`python -m episodes.<pkg>.episode stills|look|render|captions|check` — same as `python -m engine.ep <cmd> <ep>`."""
    from engine.ep import episode_main
    episode_main(__file__)


if __name__ == "__main__":
    main()
