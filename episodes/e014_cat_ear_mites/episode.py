"""Episode 014 — Mochi and Waffle: a cat that can't stop scratching, the mite in her ear, and the vet who tried it himself.

Settings:
  R  the room (bg.room): Mochi sitting (mochi.draw_sit) or lying, the other cat, Biscuit
  E  down the ear canal (bg.ear_canal), ~130 px per mm, so a mite is ~65 px there
  S  the skin inside the ear from above (bg.ear_skin), ~800 px per mm
  V  the vet's clinic and his bedroom (drawn here); the vet is nobody in particular, on purpose
Scientific name on the end card only.
Run:
    .venv/Scripts/python -m engine.ep look e014
    .venv/Scripts/python -m engine.ep render e014
"""
import math
import os
from contextlib import contextmanager

import cairo

from characters import biscuit, mochi, person, waffle
from engine import backgrounds as bg
from engine import style as styles
from engine import text as tx
from engine.core import TAU, Palette, back_out, clamp, ease, ellipse, hexc, lerp, mix, prog, rng, rounded_rect, smooth_path, window
from engine.kit import blinking, brand_plate, card, drift, episode_audio, keyed_cam, lens_on, paint
from engine.scene import Timeline, label, sparkles, tag
from engine.voice import narrate
from episodes.e014_cat_ear_mites.script import SCRIPT, SFX

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = "014-what-is-living-in-this-cats-ear"
INK = hexc("#3a2a1a")
CX = 540
TOP_LABEL_Y = 530
SX, SY, SS = 540, 1500, 1.78          # Mochi sitting in the room
COAT, SCRUB, EAR_V = person.COAT, person.SCRUB, person.EAR
GLOVE = Palette("#8fc6cf", "#c5e6ea", "#5d98a3", "#2c5560")


@contextmanager
def grey_cat():
    """The other cat: Mochi's rig in blue-grey."""
    keep = mochi.FUR, mochi.FUR_FAR, mochi.PATCH, mochi.IRIS
    mochi.FUR = Palette("#b9c0c6", "#dde3e6", "#8b949c", "#4e565e")
    mochi.FUR_FAR = Palette("#a3abb2", "#c4cbd0", "#7b848c", "#464e56")
    mochi.PATCH = Palette("#6f7a85", "#97a2ac", "#515b66")
    mochi.IRIS = hexc("#e2b04a")
    try:
        yield
    finally:
        mochi.FUR, mochi.FUR_FAR, mochi.PATCH, mochi.IRIS = keep


def clinic(c):
    """A plain, bright clinic: pale mint wall, a shelf with bottles, a table."""
    g = cairo.LinearGradient(0, 170, 0, 1500)
    g.add_color_stop_rgba(0, *hexc("#dfeee6"))
    g.add_color_stop_rgba(1, *hexc("#c4ddd2"))
    c.set_source(g)
    c.paint()
    for x in range(0, 1200, 120):
        c.move_to(x, 900)
        c.line_to(x, 1600)
        c.set_source_rgba(1, 1, 1, 0.35)
        c.set_line_width(3)
        c.stroke()
    c.move_to(0, 900)
    c.line_to(1080, 900)
    c.set_source_rgba(1, 1, 1, 0.7)
    c.set_line_width(10)
    c.stroke()
    rounded_rect(c, 640, 700, 380, 20, 8)
    c.set_source_rgba(*hexc("#b98a5a"))
    c.fill()
    for i, (x, w, h, col) in enumerate(((670, 44, 90, "#e7b04a"), (730, 36, 120, "#7fb0a8"), (784, 52, 70, "#d98a7a"), (850, 38, 104, "#9db7d4"),
                                        (906, 60, 62, "#efe3c8"))):
        rounded_rect(c, x, 700 - h, w, h, 8)
        c.set_source_rgba(*hexc(col))
        c.fill()
        rounded_rect(c, x + 6, 700 - h - 12, w - 12, 14, 4)
        c.set_source_rgba(*hexc("#6a5a4a"))
        c.fill()
        rounded_rect(c, x + 5, 700 - h * 0.6, w - 10, h * 0.3, 3)
        c.set_source_rgba(1, 1, 1, 0.7)
        c.fill()


def table(c, y=1440):
    c.rectangle(-20, y, 1130, 700)
    g = cairo.LinearGradient(0, y, 0, y + 600)
    g.add_color_stop_rgba(0, *hexc("#d7dcdc"))
    g.add_color_stop_rgba(0.05, *hexc("#b7c0c2"))
    g.add_color_stop_rgba(1, *hexc("#8e999d"))
    c.set_source(g)
    c.fill()
    c.rectangle(-20, y, 1130, 10)
    c.set_source_rgba(1, 1, 1, 0.8)
    c.fill()


def swab(c, x, y, ang, s=1.0, mites=True, t=0.0):
    """A cotton swab, its tip at (x, y), pointing along `ang`."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for w, col in ((13, "#8a7a64"), (8, "#f7f2e6")):
        c.move_to(-6, 0)
        c.line_to(-210, 0)
        c.set_source_rgba(*hexc(col))
        c.set_line_width(w)
        c.stroke()
    ellipse(c, -10, 0, 30, 15)
    c.set_source_rgba(*hexc("#fffdf8"))
    c.fill_preserve()
    c.set_source_rgba(*hexc("#8a7a64"))
    c.set_line_width(3.5)
    c.stroke()
    if mites:
        r = rng(4)
        for i in range(9):                                   # crumbs of dark wax and a few white specks
            c.arc(-10 + r.uniform(-20, 22), r.uniform(-9, 9), r.uniform(1.6, 3), 0, TAU)
            c.set_source_rgba(*hexc("#4a2c1a" if i % 2 else "#ffffff"))
            c.fill()
    c.restore()


def build(style_name):
    st = styles.get(style_name)
    TEASER = 0.9
    track, Q, caps, end = narrate(SCRIPT, os.path.join(HERE, "voice_cache"), t0=TEASER + 0.15)
    DUR = end + 4.9
    tl = Timeline(DUR, captions=caps)
    ctx = {"style": st, "vignette": bg.vignette(), "watermark": True, "fade_in": 0.0}
    q = Q

    def sit(c, t, scr=0.0, x=SX, y=SY, s=SS, **kw):
        kw.setdefault("eyes", lerp(1.0, 0.35, ease(scr)) * (0.1 if blinking(t, 0.4, 3.1) else 1.0))
        kw.setdefault("breathe", math.sin(t * 2))
        kw.setdefault("tail", t * 1.6)
        mochi.draw_sit(c, st, x, y, s, scratch=scr, rake=math.sin(t * 27), **kw)

    def lie(c, x, y, s, t, flip=False, grey=False, **kw):
        kw.setdefault("eyes", 0.1 if blinking(t, 1.3 if grey else 0.4, 3.3) else 1.0)
        kw.setdefault("breathe", math.sin(t * 1.8 + grey))
        kw.setdefault("tail", t * 1.3 + grey)
        c.save()
        c.translate(x, y)
        c.scale(-1 if flip else 1, 1)
        if grey:
            with grey_cat():
                mochi.draw(c, st, 0, 0, s, **kw)
        else:
            mochi.draw(c, st, 0, 0, s, **kw)
        c.restore()

    def mite(c, x, y, s, t, i=0, **kw):
        kw.setdefault("phase", t * 9 + i)
        kw.setdefault("blink", blinking(t, 0.8 * i + 0.6, 2.9))
        waffle.draw(c, st, x, y, s, **kw)

    def wander(cc, t, n, s=0.33, seed=5, a=1.0):
        """Mites at true size going about their business in the ear canal, never over the dark hole."""
        r = rng(seed)
        for i in range(n):
            ox, oy = r.uniform(230, 850), r.uniform(1010, 1500)
            ph, sp = r.uniform(0, 6), r.uniform(0.25, 0.45)
            x, y = ox + 90 * math.cos(t * sp + ph), oy + 55 * math.sin(t * sp * 1.3 + ph)
            dx, dy = -90 * sp * math.sin(t * sp + ph), 55 * sp * 1.3 * math.cos(t * sp * 1.3 + ph)
            mite(cc, x, y, s * r.uniform(0.85, 1.1), t, i, ang=math.atan2(dy, dx) + math.pi / 2, walk=1.0, alpha=a)

    # ================================================================== R. the hook
    SCR = q["hook"].word("scratching")
    W0, F0 = q["what"].start, q["waffle"].start
    WALK = q["what"].word("walking")
    L_H = (540, 1358, 160)
    cam_h = keyed_cam([(0.0, 1.0, 540, 1130), (W0, 1.08, 560, 1080), (WALK, 1.16, 560, 1060), (F0, 1.22, 565, 1050)])

    def s_hook(c, t, ctx):
        cam = cam_h(t)
        scr = max(1 - ease(prog(t, W0 - 0.1, W0 + 0.5)), window(t, WALK + 0.25, F0 + 0.3, 0.4, 0.1))
        twitch = math.sin(t * 22) * window(t, W0 + 0.6, WALK + 0.3, 0.1, 0.1)
        tilt = 0.26 * scr + 0.10 * window(t, W0 + 0.4, WALK + 0.4, 0.2, 0.2)
        c.save()
        cam.apply(c)
        paint(c, bg.room())
        sit(c, t, scr, ear=twitch, tilt=tilt, happy=0.0)
        c.restore()
        ex, ey = mochi.sit_head(SX, SY, SS, mochi.EAR_IN, tilt)
        la = window(t, WALK - 0.35, F0 - 0.02, 0.45, 0.15)
        LX, LY, LR = L_H

        def inner(cc):
            cc.save()
            cc.translate(LX, LY + 20)
            cc.scale(0.46, 0.46)
            cc.translate(-540, -1010)
            paint(cc, bg.ear_canal())
            wander(cc, t * 2.4, 6, 0.62, seed=8)
            cc.restore()
        lens_on(c, t, L_H, cam.screen(ex, ey), inner, la)
        mx, my = cam.screen(*mochi.sit_head(SX, SY, SS, (0, -66), tilt))
        tag(c, "Mochi", mx - 10, my, window(t, W0, WALK + 0.7, 0.25, 0.2), sub="a cat")
        label(c, "Something is living in her ear", CX, 545, 1 - ease(prog(t, 1.0, 1.3)), size=50)        # the thumbnail

    tl.add(s_hook, 0.0, F0 + 0.45, trans_dur=0.3)

    # ================================================================== S. Waffle
    C0 = q["came"].start
    HALF = q["waffle"].word("half")
    cam_w = keyed_cam([(F0 - 0.1, 1.0, 540, 1130), (C0 + 0.1, 1.22, 540, 1090)])

    def s_waffle(c, t, ctx):
        cam = cam_w(t)
        k = ease(prog(t, F0 - 0.3, F0 + 1.1))
        x, y = lerp(250, 540, k), lerp(1750, 1080, k)
        walking = 1.0 if k < 1 else 0.35 + 0.35 * math.sin(t * 2)
        ang = lerp(0.45, 0.0, k) + 0.10 * math.sin(t * 1.4) * k
        c.save()
        cam.apply(c)
        paint(c, bg.ear_skin())
        mite(c, x, y, 1.95, t, ang=ang, walk=walking, egg=1.0, happy=0.8)
        c.restore()
        tx_, ty_ = cam.screen(x, y - 250)
        tag(c, "Waffle", tx_, ty_, window(t, q["waffle"].word("Waffle") - 0.15, C0 + 0.1, 0.25, 0.05), sub="an ear mite")
        label(c, "just big enough to see, as a tiny white speck", CX, TOP_LABEL_Y, window(t, HALF - 0.5, C0 + 0.1, 0.3, 0.05), size=36)

    tl.add(s_waffle, F0 - 0.05, C0 + 0.1, transition="iris", iris_center=lambda t: (715, 885))

    # ================================================================== R. from another cat
    V0 = q["live"].start
    CLOSE, ACROSS = q["came"].word("close"), q["came"].word("across")
    JUST = q["came"].word("just")
    cam_c = keyed_cam([(C0 - 0.1, 1.0, 540, 1130), (CLOSE, 1.2, 540, 1150), (V0 + 0.1, 1.7, 540, 1170)])
    L_C = (540, 830, 205)
    GX, GS = (164, 916), 1.22

    def s_two(c, t, ctx):
        cam = cam_c(t)
        near = ease(prog(t, C0 + 0.2, CLOSE))
        xl, xr = lerp(120, GX[0], near), lerp(960, GX[1], near)
        c.save()
        cam.apply(c)
        paint(c, bg.room())
        low = ease(prog(t, CLOSE - 0.6, CLOSE + 0.5))
        lie(c, xr, 1490, GS, t, flip=True, grey=True, rest=0.35 * low, eyes=lerp(1, 0.0, low), happy=1.0, ear=0.6 * math.sin(t * 3))
        lie(c, xl, 1490, GS, t, rest=0.35 * low, eyes=lerp(1, 0.0, low) if not blinking(t, 0.4, 3.1) else 0.0, happy=1.0)
        c.restore()
        go = ease(prog(t, JUST - 0.3, ACROSS + 0.45))
        drop_ = 26 * low                                     # from the grey cat's ear, down across the touching fur, up into Mochi's
        sx, sy = cam.screen(lerp(xr - 272 * GS, xl + 272 * GS, go), 1490 - 298 * GS + drop_ + 46 * math.sin(math.pi * go))
        LX, LY, LR = L_C
        la = window(t, CLOSE - 0.1, V0 + 0.1, 0.45, 0.05)

        def inner(cc):                                       # fur from both sides, and the place where it touches
            cc.set_source_rgba(*hexc("#f0dcc6"))
            cc.paint()
            rr = rng(33)
            cc.set_line_cap(cairo.LINE_CAP_ROUND)
            for side, cols in ((1, ("#dde3e6", "#8b949c")), (-1, ("#fff7ea", "#d9a56a"))):
                for i in range(64):
                    y = LY + rr.uniform(-1.1, 1.1) * LR
                    x = LX + side * (LR * 1.1)
                    L_ = LR * rr.uniform(0.9, 1.35)
                    cc.move_to(x, y)
                    cc.curve_to(x - side * L_ * 0.4, y - 12, x - side * L_ * 0.8, y + rr.uniform(-24, 24), x - side * L_, y + rr.uniform(-34, 34))
                    cc.set_source_rgba(*mix(hexc(cols[0]), hexc(cols[1]), rr.random())[:3], 0.9)
                    cc.set_line_width(rr.uniform(7, 13))
                    cc.stroke()
            gx = lerp(LX + LR * 1.25, LX - LR * 0.10, go)
            mite(cc, gx, LY + 8 + 5 * math.sin(t * 6), 0.98, t, ang=-math.pi / 2 + 0.10 * math.sin(t * 5), walk=1.0 if go < 1 else 0.2, happy=0.8)
        lens_on(c, t, L_C, (sx, sy), inner, la)

    tl.add(s_two, C0 - 0.05, V0 + 0.1, transition="cut")

    # ================================================================== S. on the skin: food, eggs, young
    G0, K0 = q["eggs"].start, q["weeks"].start
    DIG, TOP_, FEEDS = q["live"].word("dig"), q["live"].word("top"), q["live"].word("feeds")
    FLAKE = (552, 800)
    cam_l = keyed_cam([(V0 - 0.1, 1.15, 540, 1060), (FEEDS - 0.2, 1.22, 540, 1040), (G0 + 0.1, 1.5, 545, 960)])

    def s_live(c, t, ctx):
        cam = cam_l(t)
        k = ease(prog(t, TOP_ + 0.1, FEEDS + 0.1))
        x, y = lerp(420, 548, k), lerp(1165, 1015, k)
        eat = prog(t, FEEDS + 0.15, G0 + 0.1)
        bite = abs(math.sin(t * 7)) * (eat > 0)
        shake = 0.22 * math.sin(t * 9) * window(t, DIG - 0.2, DIG + 0.6, 0.1, 0.2)
        c.save()
        cam.apply(c)
        paint(c, bg.ear_skin())
        bg.skin_flake(c, FLAKE[0], FLAKE[1] + 6 * bite, 2.5 * (1 - 0.75 * ease(eat)), 0.3)
        for fx, fy, fa in ((330, 880, 1.0), (760, 930, 2.2), (740, 1290, 0.4)):
            bg.skin_flake(c, fx, fy, 1.6, fa)
        r = rng(6)
        for i in range(12):                                  # crumbs
            u = (t * 1.2 + r.random()) % 1.0
            a = r.uniform(-2.8, -0.3)
            if 0 < eat < 1:
                c.arc(FLAKE[0] + math.cos(a) * 70 * u, FLAKE[1] + 20 + math.sin(a) * 60 * u, 5 * (1 - u), 0, TAU)
                c.set_source_rgba(*hexc("#fff2e6")[:3], 1 - u)
                c.fill()
        mite(c, x, y - 7 * bite, 1.75, t, ang=lerp(0.45, 0.02, k) + shake, walk=1.0 if 0 < k < 1 else 0.15, egg=1.0, happy=0.8,
             look=(0, -0.6) if k > 0.6 else (0, 0))
        c.restore()
        label(c, "other mites do dig in, but not this one", CX, TOP_LABEL_Y, window(t, DIG + 0.1, FEEDS + 0.4, 0.3, 0.25), size=38)

    tl.add(s_live, V0 - 0.05, G0 + 0.1, transition="cut")

    X0 = q["wax"].start
    GLUE, ONE = q["eggs"].word("glues"), q["eggs"].word("one")
    GROWN, MORE = q["weeks"].word("grown"), q["weeks"].word("eggs")
    EGGS = [(250, 1310), (420, 1180), (600, 1060), (770, 930)]
    HOMES = [(285, 1215), (395, 850), (690, 1185), (775, 800)]
    TIMES = [GLUE + 0.05, GLUE + 0.75, ONE + 0.0, ONE + 0.5]
    cam_g = keyed_cam([(G0 - 0.1, 1.28, 420, 1160), (K0, 1.02, 540, 1130), (X0 + 0.1, 1.0, 540, 1130)])

    def s_eggs(c, t, ctx):
        cam = cam_g(t)
        c.save()
        cam.apply(c)
        paint(c, bg.ear_skin())
        days = ease(prog(t, K0 + 0.1, GROWN))
        for i, (ex, ey) in enumerate(EGGS):
            lay = back_out(prog(t, TIMES[i], TIMES[i] + 0.3))
            if lay <= 0:
                continue
            hatch = prog(days, 0.10 + 0.05 * i, 0.34 + 0.05 * i)
            if hatch < 1:                                    # glued down: a little shine of glue under it
                ellipse(c, ex, ey + 8, 58 * lay, 34 * lay, 0.5)
                c.set_source_rgba(1, 0.97, 0.85, 0.55 * (1 - hatch))
                c.fill()
                waffle.draw_egg(c, st, ex, ey, 1.15 * lay, ang=0.6, crack=hatch, alpha=1 - prog(hatch, 0.75, 1.0))
            if hatch > 0.45:
                g = ease(prog(days, 0.34 + 0.05 * i, 0.95))
                s = lerp(0.42, 1.10, g)
                hx, hy = HOMES[i]
                wx = lerp(ex, hx, g) + 30 * math.sin(t * 0.9 + i * 2) * (0.3 + g)
                wy = lerp(ey, hy, g) + 26 * math.sin(t * 1.15 + i) * (0.3 + g)
                kind = "young" if g < 0.45 else ("male" if i == 1 else "female")
                mite(c, wx, wy, s, t, i, ang=0.5 * math.sin(t * 0.8 + i * 1.7), walk=0.8, kind=kind, alpha=prog(hatch, 0.45, 0.8), happy=0.8)
                if i != 1:
                    for j in range(2):
                        e2 = back_out(prog(t, MORE - 0.25 + 0.14 * (i + j * 2), MORE + 0.05 + 0.14 * (i + j * 2)))
                        if e2 > 0:
                            waffle.draw_egg(c, st, hx - 70 + 130 * j, hy + 195 - 16 * j, 1.0 * e2, ang=0.4 + j)
        go = prog(t, G0 - 0.2, ONE + 0.9)                    # Waffle herself, walking on, an egg behind her each time
        away = ease(prog(t, K0 - 0.1, K0 + 0.9))
        wx, wy = lerp(330, 880, go) + 420 * away, lerp(1230, 825, go) - 330 * away
        if away < 1:
            mite(c, wx, wy, 1.22, t, ang=0.93, walk=1.0, egg=1.0, happy=0.8)
        c.restore()
        label(c, "each egg is almost half as long as she is", CX, TOP_LABEL_Y, window(t, GLUE + 0.2, K0 + 0.2, 0.3, 0.25), size=38)
        label(c, "they hatch with six legs, and get two more later", CX, TOP_LABEL_Y, window(t, K0 + 0.5, GROWN + 1.6, 0.3, 0.25), size=36)

    tl.add(s_eggs, G0 - 0.05, X0 + 0.1, transition="cut")

    # ================================================================== E. the wax
    O0, S0 = q["coffee"].start, q["some"].start
    EXTRA, CRUM = q["wax"].word("extra"), q["coffee"].word("crumbly")
    cam_x = keyed_cam([(X0 - 0.1, 1.0, 540, 1130), (O0, 1.12, 540, 1100), (S0 + 0.1, 1.45, 540, 1120)])

    def s_wax(c, t, ctx):
        cam = cam_x(t)
        k = ease(prog(t, EXTRA - 0.9, CRUM + 0.6))
        pulse = 0.5 + 0.5 * math.sin(t * 4)
        c.save()
        cam.apply(c)
        paint(c, bg.ear_canal())
        g = cairo.RadialGradient(540, 900, 200, 540, 1000, 900)      # sore and reddish
        g.add_color_stop_rgba(0, 0.85, 0.15, 0.12, 0.0)
        g.add_color_stop_rgba(0.4, 0.85, 0.15, 0.12, 0.20 * k * (0.7 + 0.3 * pulse))
        g.add_color_stop_rgba(1, 0.85, 0.15, 0.12, 0.0)
        c.set_source(g)
        c.paint()
        r = rng(19)
        for i in range(34):                                  # fresh wax oozes out, amber first, then it darkens
            a = r.uniform(0.05, math.pi - 0.05)
            d = r.uniform(300, 640)
            x, y = bg.EAR_HOLE[0] + math.cos(a) * d, bg.EAR_HOLE[1] + 80 + math.sin(a) * d
            u = ease(prog(t, X0 + 0.5 + r.uniform(0, 1.6), EXTRA + 0.9 + r.uniform(0, 1.6)))
            if u > 0:
                q_ = r.uniform(16, 34) * u
                ellipse(c, x, y + 14 * u, q_, q_ * 0.8)
                c.set_source_rgba(*mix(hexc("#e0a03c"), hexc("#5a3218"), ease(prog(t, O0 - 0.3, CRUM)))[:3], 0.85)
                c.fill()
                ellipse(c, x - q_ * 0.3, y + 14 * u - q_ * 0.3, q_ * 0.3, q_ * 0.16, -0.5)
                c.set_source_rgba(1, 0.95, 0.8, 0.5)
                c.fill()
        bg.ear_wax(c, ease(prog(t, EXTRA + 0.1, CRUM + 0.7)))
        wander(c, t * 1.6, 7)
        c.restore()
        label(c, "mostly ear wax and bits of skin", CX, TOP_LABEL_Y, window(t, O0 + 0.3, S0 + 0.1, 0.3, 0.05), size=40)

    tl.add(s_wax, X0 - 0.05, S0 + 0.1, transition="cut")

    # ================================================================== R. some cats hardly notice
    E0, G0 = q["vet"].start, q["girl"].start
    OTH = q["some"].word("Others")
    cam_s = keyed_cam([(S0 - 0.1, 1.04, 530, 1140), (OTH - 0.35, 1.12, 530, 1150), (OTH + 0.35, 1.28, 664, 1160), (G0 + 0.1, 1.31, 664, 1140)])

    def s_some(c, t, ctx):
        cam = cam_s(t)
        c.save()
        cam.apply(c)
        paint(c, bg.room())
        lie(c, 285, 1500, 1.0, t, grey=True, happy=1.0, eyes=0.35 if not blinking(t, 1.3, 3.0) else 0.0, ear=0.5 * math.sin(t * 2.5))
        sit(c, t, ease(prog(t, OTH - 0.3, OTH + 0.2)), x=722, y=1500, s=1.08)
        c.restore()
        label(c, "even with hundreds of mites in their ears", CX, TOP_LABEL_Y, window(t, S0, OTH + 0.35, 0.3, 0.25), size=38)

    tl.add(s_some, S0 - 0.05, G0 + 0.1, transition="cut")

    # ================================================================== a little girl, and her cats
    ITCHY, HUGG = q["girl"].word("itchy"), q["girl"].word("hugging")
    cam_g = keyed_cam([(G0 - 0.1, 1.0, 540, 1130), (ITCHY, 1.06, 540, 1110), (E0 + 0.1, 1.14, 540, 1090)])

    def s_girl(c, t, ctx):
        cam = cam_g(t)
        itch = ease(prog(t, ITCHY - 0.15, ITCHY + 0.3))
        hug = (1 - itch) * ease(prog(t, G0 - 0.3, G0 + 0.4))
        c.save()
        cam.apply(c)
        paint(c, bg.room())
        def cats(cc):                                        # her two cats, sitting close on each side
            with grey_cat():
                for k, (gx, ph) in enumerate(((300, 0.0), (780, 1.3))):
                    shut = hug > 0.5 or blinking(t + ph, 1.1, 3.1)
                    mochi.draw_sit(cc, st, gx, 1490, 0.86, eyes=0.1 if shut else 1.0, happy=hug, breathe=math.sin(t * 2 + ph),
                                   tail=t + ph, tilt=(0.16 if k == 0 else -0.16) * hug)
        person.draw_child(c, st, 540, 990, 0.74, t, hug=hug, scratch=itch, blink=blinking(t, 0.6, 2.8) or hug > 0.6, wide=0.5 * itch,
                          mouth="flat" if itch > 0.5 else "smile", look=(0.4 * itch, 0.6 * itch), front=cats)
        c.restore()
        if hug > 0.3:                                        # a cuddle
            for i in range(3):
                u = (t * 0.7 + i / 3) % 1.0
                hx, hy = cam.screen(540 + (i - 1) * 190, 790 - 120 * u)
                c.save()
                c.translate(hx, hy)
                c.scale(1.1 + 0.3 * u, 1.1 + 0.3 * u)
                c.move_to(0, 14)
                c.curve_to(-30, -6, -16, -30, 0, -14)
                c.curve_to(16, -30, 30, -6, 0, 14)
                c.close_path()
                c.set_source_rgba(*hexc("#e8707a")[:3], hug * (1 - u) * 0.9)
                c.fill()
                c.restore()
        if itch > 0.05:                                      # itchy little marks on her arm
            ax, ay = cam.screen(540 - 120 * 0.74 - 20, 990 + 430 * 0.74)
            for j in range(4):
                k = (t * 2.4 + j / 4) % 1.0
                aa = -2.4 + 0.5 * j
                st.line(c, [(ax + math.cos(aa) * (50 + 40 * k), ay + math.sin(aa) * (50 + 40 * k)), (ax + math.cos(aa) * (70 + 40 * k), ay + math.sin(aa) * (70 + 40 * k))],
                        6, hexc("#d0504a"), itch * (1 - k))
        label(c, "the itch stopped once her cats were treated", CX, TOP_LABEL_Y, window(t, HUGG - 0.3, E0 + 0.1, 0.3, 0.05), size=38)

    tl.add(s_girl, G0 - 0.05, E0 + 0.1, transition="cut")

    # ================================================================== V. the vet
    OWN0, HEAR0, N0, T0, Y0 = q["own"].start, q["heard"].start, q["night"].start, q["three"].start, q["easy"].start
    TOOK, HIS = q["own"].word("took"), q["own"].word("own")
    HX, HY, HS = 655, 905, 1.18
    cam_v = keyed_cam([(E0 - 0.1, 1.0, 540, 1130), (OWN0, 1.08, 540, 1110), (HIS - 0.3, 1.16, 540, 1050), (HEAR0, 1.28, 570, 1010), (N0 + 0.1, 1.45, 600, 990)])
    EARP = (HX + EAR_V[0] * HS, HY + EAR_V[1] * HS)
    CATEAR = (292, 1060)

    def held_swab(c, x, y, ang, mites):
        """The swab with his hand on it; the forearm goes down behind the table."""
        swab(c, x, y, ang, 1.0, mites=mites)
        person.draw_hand(c, st, x - math.cos(ang) * 172, y - math.sin(ang) * 172, (HX - 80, 1640), 0.86)

    def s_vet(c, t, ctx):
        cam = cam_v(t)
        c.save()
        cam.apply(c)
        clinic(c)
        person.draw_body(c, st, HX, HY, HS)
        heard = ease(prog(t, HEAR0 + 0.2, HEAR0 + 0.6))
        done = ease(prog(t, HIS + 0.6, HIS + 1.0))
        hop = 10 * window(t, HEAR0 + 0.25, HEAR0 + 0.6, 0.1, 0.2)
        look = (-0.5, 0.6) if t < TOOK + 0.6 else ((-0.9, 0.1) if t < HEAR0 + 0.2 else (-0.9 + 0.5 * math.sin(t * 5), -0.2))
        person.draw_head(c, st, HX, HY - hop, HS, t, ang=0.05 * math.sin(t * 1.1) - 0.06 * window(t, HIS - 0.3, HIS + 0.8, 0.3, 0.3), blink=blinking(t, 0.9, 3.0),
                 wide=heard, mouth="o" if heard > 0.5 else "smile", look=look)
        with grey_cat():                                     # the patient on the table
            mochi.draw_sit(c, st, 250, 1470, 1.06, eyes=0.1 if blinking(t, 1.6, 3.2) else 1.0, breathe=math.sin(t * 2), tail=t, tilt=0.10)
        a1 = ease(prog(t, TOOK - 0.7, TOOK))                 # the swab: to the cat's ear, then to his own
        a2 = ease(prog(t, TOOK + 0.55, HIS - 0.05))
        if t > TOOK - 0.7 and done < 1:
            x = lerp(lerp(470, CATEAR[0] + 34, a1), EARP[0] - 4, a2)
            y = lerp(lerp(1330, CATEAR[1] - 6, a1), EARP[1], a2) - 60 * math.sin(math.pi * a2)
            ang = lerp(-2.64, -0.85, a2)
            wig = 5 * math.sin(t * 18) * (window(t, TOOK, TOOK + 0.5, 0.05, 0.05) + window(t, HIS, HIS + 0.6, 0.05, 0.05))
            held_swab(c, x + wig + 40 * done, y + 520 * done, ang, t > TOOK + 0.2 and t < HIS + 0.3)
        table(c, 1462)
        c.restore()
        ex, ey = cam.screen(*EARP)
        for j in range(3):                                   # little sounds round his ear
            u = (t * 1.4 + j / 3) % 1.0
            al = window(t, HEAR0 + 0.1, N0 + 0.1, 0.2, 0.05) * (1 - u)
            if al > 0:
                c.arc(ex, ey, 54 + 70 * u, math.pi * 0.72, math.pi * 1.28)
                c.set_source_rgba(*hexc("#b5652e")[:3], 0.9 * al)
                c.set_line_width(8)
                c.set_line_cap(cairo.LINE_CAP_ROUND)
                c.stroke()
        L_V = (400, 1300, 178)
        la = window(t, HIS + 0.35, N0 + 0.1, 0.4, 0.02)
        lens_on(c, t, L_V, (ex, ey), lambda cc: ear_inner(cc, L_V, t, 2.2), la)
        hx_, hy_ = cam.screen(HX, HY - 210 * HS)
        tag(c, "Robert Lopez", hx_, hy_, window(t, q["vet"].word("Robert") - 0.2, TOOK + 0.2, 0.25, 0.25), sub="a vet in New York State")

    def ear_inner(cc, L, t, speed, n=6):
        """Mites in a person's ear: the same little tunnel, paler."""
        cc.save()
        cc.translate(L[0], L[1] + 16)
        cc.scale(0.46, 0.46)
        cc.translate(-540, -1010)
        paint(cc, bg.ear_canal())
        cc.set_source_rgba(0.96, 0.82, 0.66, 0.28)
        cc.paint()
        wander(cc, t * speed, n, 0.60, seed=9)
        cc.restore()

    tl.add(s_vet, E0 - 0.05, N0 + 0.05, transition="cut")

    BUSY = q["night"].word("busiest")
    cam_n = keyed_cam([(N0 - 0.1, 1.0, 540, 1130), (T0 + 0.1, 1.32, 540, 1080)])

    def s_night(c, t, ctx):
        cam = cam_n(t)
        c.save()
        cam.apply(c)
        paint(c, bg.room())
        c.save()                                             # night in the window, a moon going by
        c.rectangle(70, 300, 380, 470)
        c.clip()
        g = cairo.LinearGradient(0, 300, 0, 770)
        g.add_color_stop_rgba(0, *hexc("#0f1a3a"))
        g.add_color_stop_rgba(1, *hexc("#2c3f6e"))
        c.set_source(g)
        c.paint()
        r = rng(12)
        for i in range(34):
            c.arc(r.uniform(75, 445), r.uniform(305, 690), r.uniform(1.4, 3.2), 0, TAU)
            c.set_source_rgba(1, 0.98, 0.85, 0.55 + 0.4 * math.sin(t * 2.4 + i))
            c.fill()
        mx, my = 330 + 22 * (t - N0), 440 - 9 * (t - N0)
        g = cairo.RadialGradient(mx, my, 30, mx, my, 130)
        g.add_color_stop_rgba(0, 1, 0.97, 0.8, 0.5)
        g.add_color_stop_rgba(1, 1, 0.97, 0.8, 0)
        c.set_source(g)
        c.paint()
        c.arc(mx, my, 40, 0, TAU)
        c.set_source_rgba(*hexc("#fff6d8"))
        c.fill()
        for k in range(3):
            ellipse(c, 130 + k * 140, 750, 140, 64)
            c.set_source_rgba(*hexc("#16233f"))
            c.fill()
        c.set_source_rgba(*hexc("#fbf3e8"))
        c.rectangle(253, 300, 14, 470)
        c.rectangle(70, 528, 380, 14)
        c.fill()
        c.restore()
        c.save()                                             # the bed: headboard and pillow on the right, the quilt over him from the left
        c.translate(1080, 0)
        c.scale(-1, 1)
        c.rectangle(-60, 1040, 1300, 1300)
        c.set_source_rgba(*hexc("#e7ddcd"))
        c.fill()
        rounded_rect(c, -40, 860, 130, 900, 30)
        c.set_source_rgba(*hexc("#9a6c44"))
        c.fill()

        def pillow(cc):
            cc.move_to(70, 1190)
            cc.curve_to(60, 1060, 180, 1030, 330, 1050)
            cc.curve_to(480, 1030, 610, 1060, 610, 1190)
            cc.curve_to(620, 1320, 480, 1350, 330, 1330)
            cc.curve_to(180, 1350, 70, 1320, 70, 1190)
            cc.close_path()
        c.new_path()
        pillow(c)
        c.set_source_rgba(*hexc("#fffdf6"))
        c.fill()
        st.part(c, pillow, COAT, 330, 1190, 260, seed=2420)
        c.restore()
        HB = (690, 1090)                                     # his head: crown to the headboard, chin to the quilt
        for p_, pal, sd in ((lambda cc: ellipse(cc, 440, 1150, 170, 112, 0.1), SCRUB, 2422), (lambda cc: rounded_rect(cc, 500, 1052, 110, 96, 34), person.SKIN, 2423)):
            c.new_path()
            p_(c)
            c.set_source_rgba(*pal.base)
            c.fill()
            st.part(c, p_, pal, 500, 1120, 120, seed=sd)
        jolt = math.sin(t * 24) * window(t, BUSY - 0.1, BUSY + 0.6, 0.1, 0.2)
        person.draw_head(c, st, *HB, 1.05, t, ang=math.pi / 2 + 0.06 + 0.02 * jolt + 0.10 * math.sin((t - N0) * 2.1), blink=blinking(t, 0.5, 2.6) or t < N0 + 0.35,
                         wide=0.4 * ease(prog(t, BUSY - 0.1, BUSY + 0.2)), mouth="flat", look=(math.sin(t * 2.3), 0.2), glasses=False)

        def quilt(cc):
            cc.move_to(540, 1260)
            cc.curve_to(560, 1140, 500, 1010, 380, 965)
            cc.curve_to(230, 935, 20, 960, -120, 980)
            cc.line_to(-120, 2300)
            cc.line_to(840, 2300)
            cc.curve_to(850, 1560, 690, 1390, 540, 1260)
            cc.close_path()
        breath = 1 + 0.008 * math.sin(t * 1.7)
        c.save()
        c.translate(0, 2300 * (1 - breath))
        c.scale(1, breath)
        c.new_path()
        quilt(c)
        c.set_source_rgba(*SCRUB.base)
        c.fill()
        st.part(c, quilt, SCRUB, 340, 1500, 600, seed=2421)
        c.new_path()
        quilt(c)
        c.clip()
        for i in range(-3, 9):                               # quilting
            for d in (-1, 1):
                c.move_to(i * 150, 900)
                c.line_to(i * 150 + d * 900, 2300)
                c.set_source_rgba(1, 1, 1, 0.16)
                c.set_line_width(5)
                c.stroke()
        c.restore()
        c.rectangle(-200, -100, 1700, 2600)                  # night
        c.set_source_rgba(0.64, 0.70, 0.97, 1)
        c.save()
        c.set_operator(cairo.OPERATOR_MULTIPLY)
        c.fill()
        c.restore()
        c.restore()
        ear = (690 - 14, 1090 + EAR_V[0] * 1.05)
        ex, ey = cam.screen(*ear)
        for j in range(3):
            u = (t * 1.6 + j / 3) % 1.0
            c.arc(ex, ey, 46 + 70 * u, -math.pi * 0.78, -math.pi * 0.22)
            c.set_source_rgba(*hexc("#f2b84b")[:3], 0.95 * (1 - u) * window(t, N0 + 0.3, T0 + 0.1, 0.2, 0.05))
            c.set_line_width(8)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke()
        L_N = (400, 790, 165)
        la = window(t, N0 + 0.3, T0 + 0.1, 0.4, 0.05)
        lens_on(c, t, L_N, (ex, ey), lambda cc: ear_inner(cc, L_N, t, 3.6, 9), la)
        label(c, "in his ear: busiest from midnight to 3 a.m.", CX, TOP_LABEL_Y, window(t, BUSY - 0.2, T0 + 0.1, 0.3, 0.05), size=38)

    tl.add(s_night, N0 - 0.05, T0 + 0.05, transition="cut")

    AG, TW = q["three"].word("twice"), q["three"].word("sure")
    cam_t = keyed_cam([(T0 - 0.1, 1.12, 640, 950), (Y0 + 0.1, 1.22, 650, 930)])

    def s_again(c, t, ctx):
        cam = cam_t(t)
        c.save()
        cam.apply(c)
        clinic(c)
        person.draw_body(c, st, HX, HY, HS)
        p1, p2 = window(t, AG - 0.55, AG + 0.45, 0.3, 0.25), window(t, TW - 0.45, TW + 0.75, 0.25, 0.3)
        p = max(p1, p2)
        ooh = window(t, AG + 0.1, AG + 0.7, 0.1, 0.1) + window(t, TW + 0.1, TW + 0.65, 0.1, 0.1)
        person.draw_head(c, st, HX, HY - 8 * ooh, HS, t, ang=-0.07 * p + 0.03 * math.sin(t * 1.3), blink=0.02 < ooh < 0.5, wide=0.7 * ooh, mouth="o" if ooh > 0.5 else "smile",
                 look=(-0.9, 0.1))
        held_swab(c, EARP[0] - 4 - 50 * (1 - p), EARP[1] + 230 * (1 - p), -0.85, True)
        table(c, 1462)
        c.restore()
        for i, t0 in enumerate((T0 - 0.2, AG, TW)):          # three goes
            k = back_out(prog(t, t0, t0 + 0.3))
            if k > 0.05:
                x, y = 420 + 120 * i, 650
                c.arc(x, y + 5, 46 * k, 0, TAU)
                c.set_source_rgba(0.1, 0.2, 0.2, 0.16)
                c.fill()
                c.arc(x, y, 44 * k, 0, TAU)
                c.set_source_rgba(0.99, 0.96, 0.89, 1)
                c.fill()
                tx.center(c, str(i + 1), x, y + 19 * k, 56 * k, INK, bold=True)
        label(c, "each time was milder than the last", CX, TOP_LABEL_Y, window(t, AG + 0.2, Y0 + 0.1, 0.3, 0.05), size=38)

    tl.add(s_again, T0 - 0.05, Y0 + 0.05, transition="cut")

    # ================================================================== R. the way out
    Z0 = q["end"].start
    TREAT, PET = q["easy"].word("treat"), q["easy"].word("pet")
    cam_y = keyed_cam([(Y0 - 0.1, 1.0, 540, 1130), (TREAT, 1.1, 540, 1150), (Z0 + 0.1, 1.2, 540, 1180)])

    def s_treat(c, t, ctx):
        cam = cam_y(t)
        c.save()
        cam.apply(c)
        paint(c, bg.room())
        biscuit.draw(c, st, 60, 1330, 0.98, eyes=0.0 if blinking(t, 0.2, 3.0) else 1.0, happy=1.0, tail=t * 7, wag=0.8, breathe=math.sin(t * 2))
        lie(c, 1035, 1385, 0.9, t, flip=True, grey=True, happy=1.0)
        lie(c, 400, 1570, 1.22, t, happy=1.0, ear=0.7 * math.sin(t * 16) * (1 - ease(prog(t, TREAT - 0.5, TREAT))))
        # one drop on the skin at the back of the neck, for each of them, from a gloved hand with a small tube
        hits = ((400 + 57 * 1.22, 1570 - 178 * 1.22, TREAT + 0.15), (1035 - 75 * 0.9, 1385 - 180 * 0.9, PET - 0.2), (60 + 118 * 0.98, 1330 - 205 * 0.98, PET + 0.6))
        for x, y, t0 in hits:
            k = window(t, t0 - 0.45, t0 + 0.30, 0.2, 0.2)
            if k > 0:
                px, py = x, y - 74 - 420 * (1 - k)
                c.move_to(px, py)                            # the tube, tip down
                c.line_to(px - 9, py - 26)
                c.line_to(px - 17, py - 34)
                c.line_to(px - 17, py - 120)
                c.line_to(px + 17, py - 120)
                c.line_to(px + 17, py - 34)
                c.line_to(px + 9, py - 26)
                c.close_path()
                c.set_source_rgba(*hexc("#eef6f8"))
                c.fill_preserve()
                c.set_source_rgba(*hexc("#4a6f7c"))
                c.set_line_width(4)
                c.stroke()
                c.rectangle(px - 12, py - 84, 24, 48)
                c.set_source_rgba(*hexc("#8fd0e6"))
                c.fill()
                person.draw_hand(c, st, px + 4, py - 96, (px + 210, py - 1300), 0.9, glove=GLOVE)
            k = prog(t, t0 - 0.2, t0)
            if 0 < k < 1:
                yy = lerp(y - 70, y, k * k)
                c.arc(x, yy, 11, 0, math.pi)
                c.curve_to(x - 11, yy - 8, x - 4, yy - 16, x, yy - 26)
                c.curve_to(x + 4, yy - 16, x + 11, yy - 8, x + 11, yy)
                c.close_path()
                c.set_source_rgba(*hexc("#8fd0e6"))
                c.fill_preserve()
                c.set_source_rgba(*hexc("#3f7f98"))
                c.set_line_width(3)
                c.stroke()
        c.restore()
        for x, y, t0 in hits:
            sx, sy = cam.screen(x, y)
            sparkles(c, sx, sy, t, t0, r=130, n=9, r0=0.2)
        label(c, "often just drops on the skin of the neck", CX, TOP_LABEL_Y, window(t, TREAT + 0.1, Z0 + 0.1, 0.3, 0.05), size=38)

    tl.add(s_treat, Y0 - 0.05, Z0 + 0.05, transition="cut")

    Y1 = q["end"].end + 1.0
    QUIET = q["end"].word("quiet")
    cam_z = keyed_cam([(Z0 - 0.1, 1.15, 540, 1180), (Y1 + 0.1, 1.5, 690, 1230)])
    L_Z = (520, 800, 190)

    def s_sleep(c, t, ctx):
        cam = cam_z(t)
        c.save()
        cam.apply(c)
        paint(c, bg.room())
        rest = ease(prog(t, Z0, QUIET - 0.1))
        lie(c, 500, 1500, 1.42, t, rest=rest, eyes=1 - rest, happy=1.0, ear=0.0)
        c.restore()
        ex, ey = cam.screen(500 + 1.42 * (mochi.REST_HEAD[0] + 40), 1500 + 1.42 * (mochi.REST_HEAD[1] - 78))
        la = window(t, q["end"].word("ear") - 0.5, Y1 + 0.1, 0.4, 0.05)

        def inner(cc):
            cc.save()
            cc.translate(L_Z[0], L_Z[1] + 20)
            cc.scale(0.46, 0.46)
            cc.translate(-540, -1010)
            paint(cc, bg.ear_canal())
            cc.restore()
        lens_on(c, t, L_Z, (ex, ey), inner, la)
        sparkles(c, L_Z[0], L_Z[1], t, QUIET, r=235, n=9, r0=0.8)

    tl.add(s_sleep, Z0 - 0.05, Y1 + 0.2, transition="cut")

    # ================================================================== end card
    def s_end(c, t, ctx):
        card(c)
        ta = ease(prog(t, Y1 + 0.1, Y1 + 0.5))
        mite(c, 540 + 30 * math.sin(t * 0.9), 480, 1.1, t, ang=0.16 * math.sin(t * 1.1), walk=0.8, egg=1.0, happy=0.9)
        sub = hexc("#8a5a3a")
        tx.center(c, "Otodectes cynotis", CX, 850, 62, INK, alpha=ta, italic=True)
        tx.center(c, "the ear mite", CX, 908, 38, sub, alpha=ta * 0.9, italic=True)
        tx.center(c, "lives in the ears of cats, dogs, ferrets and foxes", CX, 970, 34, sub, alpha=ta * 0.9, italic=True)
        brand_plate(c, CX, 1160, ease(prog(t, Y1 + 0.2, Y1 + 0.7)))
        c.restore()

    tl.add(s_end, Y1, DUR + 0.1, transition="cut")

    # ================================================================== audio
    moods = [(0.0, "playful"), (W0, "mystery"), (F0, "playful"), (C0, "cozy"), (V0, "curious"), (K0, "playful"), (X0, "mystery"),
             (S0, "cozy"), (G0, "curious"), (HEAR0, "playful"), (N0, "sleepy"), (T0, "playful"), (Y0, "cozy"), (Z0, "finale")]
    make_audio = episode_audio(DUR, Q, SCRIPT, SFX, track, moods)
    return tl, ctx, make_audio, Q


LOOK = ["teaser", "mochi", "walking", "waffle", "two_cats", "across", "dig", "feeds", "eggs", "hatching", "grown", "wax", "coffee", "hardly",
        "itch", "girl", "vet", "took", "own_ear", "heard", "night", "twice", "treat", "every_pet", "quiet", "end"]


def look_times(Q):
    q = Q
    return dict(zip(LOOK, [
        0.0, q["what"].word("Mochi") + 0.3, q["what"].end, q["waffle"].end, q["came"].word("close"), q["came"].end + 0.2, q["live"].word("dig") + 0.3,
        q["live"].end, q["eggs"].end, q["weeks"].word("young"), q["weeks"].end, q["wax"].end, q["coffee"].end + 0.2, q["some"].word("hardly") + 0.3,
        q["some"].end, q["girl"].word("hugging"), q["vet"].end, q["own"].word("took") + 0.3, q["own"].end, q["heard"].end, q["night"].word("busiest") + 0.6, q["three"].end + 0.2,
        q["easy"].word("treat") + 0.2, q["easy"].end, q["end"].end, q["end"].end + 3.0]))


def key_times(Q):
    return list(look_times(Q).values())


def main():
    """`python -m episodes.<pkg>.episode stills|look|render|captions|check` — same as `python -m engine.ep <cmd> <ep>`."""
    from engine.ep import episode_main
    episode_main(__file__)


if __name__ == "__main__":
    main()
