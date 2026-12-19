"""Episode 015 — Olive and Dusty: a green sloth full of moths, and the weekly climb down that nobody can explain.

Settings:
  C  up the tree (bg.rainforest + bg.tree_trunk), Olive about 55 cm long = ~400 units, so a 1 cm moth is ~7 units:
     moths on her are drawn 1.5x that and shown through the glass
  H  her fur up close (bg.fur_close), the moth's own scale
  F  the foot of the tree (bg.forest_floor, ground at bg.FLOOR_Y)
  D  the dung in its dip up close (bg.litter_close), the moth's own scale
  P  the idea drawn on paper (parchment): an idea must look like an idea, never like something we saw happen
Never show a sloth licking or eating its fur: nobody has seen it. Scientific name on the end card only.
Run:
    .venv/Scripts/python -m engine.ep look e015
    .venv/Scripts/python -m engine.ep render e015
"""
import math
import os

import cairo

from characters import dusty, olive
from engine import backgrounds as bg
from engine import style as styles
from engine import text as tx
from engine.core import TAU, back_out, clamp, ease, ellipse, hexc, lerp, mix, prog, rng, smooth_path, window
from engine.kit import blinking, brand_plate, card, drift, episode_audio, keyed_cam, lens_on, paint
from engine.scene import Timeline, label, sparkles, tag
from engine.voice import narrate
from episodes.e015_sloth_moths.script import SCRIPT, SFX

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = "015-why-this-sloth-is-green-and-full-of-moths"
INK = hexc("#3a2a1a")
CX = 540
TOP_LABEL_Y = 530
OX, OY, OS = 606, 1080, 1.85             # Olive up the tree
TW = 190                                 # the trunk there
FX, FS = 600, 1.42                       # Olive on the ground
FY = bg.FLOOR_Y - 196 * FS
MOTH = 0.075                             # a moth on Olive, in her own units
PAPER = hexc("#8a5a3a")


def spots(n, seed=15):
    """n places in Olive's fur (her own coords), spread over back and shoulder, none on the face."""
    r = rng(seed)
    out = []
    while len(out) < n:
        x, y = r.uniform(-62, 112), r.uniform(-130, 168)
        if ((x - 22) / 92) ** 2 + ((y - 14) / 168) ** 2 < 1 and all(math.hypot(x - a, y - b) > 20 for a, b, _ in out[:40]):
            out.append((x, y, r.uniform(-0.5, 0.5) + (math.pi if r.random() < 0.3 else 0)))
    return out


SPOTS = spots(40)


def dashed_arrow(c, x0, y0, x1, y1, k, bend=0.0, col=PAPER, w=9):
    """A hand-drawn dashed arrow growing from (x0, y0) to (x1, y1)."""
    if k <= 0:
        return
    mx, my = (x0 + x1) / 2 + bend, (y0 + y1) / 2

    def at(u):
        v = 1 - u
        return v * v * x0 + 2 * v * u * mx + u * u * x1, v * v * y0 + 2 * v * u * my + u * u * y1
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgba(*col)
    c.set_line_width(w)
    n = 9
    for i in range(n):
        a, b = i / n, (i + 0.55) / n
        if a >= k:
            break
        c.move_to(*at(a))
        c.line_to(*at(min(b, k)))
        c.stroke()
    if k > 0.97:
        (px, py), (qx, qy) = at(0.93), at(1.0)
        a = math.atan2(qy - py, qx - px)
        for m in (-1, 1):
            c.move_to(qx, qy)
            c.line_to(qx - 34 * math.cos(a + m * 0.55), qy - 34 * math.sin(a + m * 0.55))
            c.stroke()


def thick_hair(c, x, y0, y1, w, green, t=0.0, seed=0, lean=0.0, taper=False):
    """One hair very close up: cracks running across it, and green algae growing on it (green 0..1).
    taper: y0 is the pointed tip of the hair."""
    f = (lambda u: max(0.04, min(1.0, u / 0.55)) ** 0.75) if taper else (lambda u: 1.0)
    r = rng(900 + seed)
    c.set_line_cap(cairo.LINE_CAP_BUTT)
    for ww, col in ((w + 8, "#3b3024"), (w, "#a08a6c"), (w * 0.42, "#bfa987")):
        c.set_source_rgba(*hexc(col))
        if taper:
            us = [k / 14 for k in range(15)]
            for m, seq in ((-1, us), (1, us[::-1])):
                for u in seq:
                    c.line_to(x + lean * u + m * ww / 2 * f(u), lerp(y0 - (5 if ww > w else 0), y1, u))
            c.close_path()
            c.fill()
            continue
        c.move_to(x, y0)
        c.line_to(x + lean, y1)
        c.set_line_width(ww)
        c.stroke()
    n = int((y1 - y0) / 30)
    for i in range(n):                                       # the cracks
        u = (i + r.uniform(0.2, 0.8)) / n
        cx_, cy_, w_ = x + lean * u, lerp(y0, y1, u), w * f(u)
        c.move_to(cx_ - w_ * 0.46, cy_ + r.uniform(-5, 5))
        c.curve_to(cx_ - w_ * 0.15, cy_ + r.uniform(-7, 7), cx_ + w_ * 0.15, cy_ + r.uniform(-7, 7), cx_ + w_ * 0.46, cy_ + r.uniform(-5, 5))
        c.set_source_rgba(*hexc("#4a3b2b")[:3], 0.85)
        c.set_line_width(4.5)
        c.stroke()
    for i in range(int(n * 5)):                              # green cells, in patches along the hair
        u, v = r.random(), r.uniform(-0.40, 0.40)
        t0 = r.uniform(0, 0.75)
        k = back_out(clamp((green - t0) / 0.22, 0, 1))
        if k <= 0:
            continue
        q_ = r.uniform(5, 9.5) * k
        px, py = x + lean * u + v * w * f(u), lerp(y0, y1, u) + 1.5 * math.sin(t * 2 + i)
        c.arc(px, py, q_, 0, TAU)
        c.set_source_rgba(*mix(hexc("#7fa83c"), hexc("#b3d162"), r.random()))
        c.fill_preserve()
        c.set_source_rgba(*hexc("#3f5a1c")[:3], 0.7)
        c.set_line_width(1.6)
        c.stroke()


def build(style_name):
    st = styles.get(style_name)
    TEASER = 0.9
    track, Q, caps, end = narrate(SCRIPT, os.path.join(HERE, "voice_cache"), t0=TEASER + 0.15)
    DUR = end + 4.9
    tl = Timeline(DUR, captions=caps)
    ctx = {"style": st, "vignette": bg.vignette(), "watermark": True, "fade_in": 0.0}
    q = Q

    def sloth(c, t, x=OX, y=OY, s=OS, trunk=True, tw=TW, scroll=0.0, foot=None, moths=0, fly=0.0, **kw):
        """Olive on her tree, with moths sitting in her fur. Returns nothing; the trunk goes between her far and near limbs."""
        kw.setdefault("eyes", 0.08 if blinking(t, 0.7, 3.6) else 0.78)
        kw.setdefault("breathe", math.sin(t * 1.5))
        kw.setdefault("sway", t * 1.1)
        kw.setdefault("green", 0.75)
        olive.draw(c, st, x, y, s, part="far", **kw)
        if trunk:
            bg.tree_trunk(c, x + olive.TRUNK_X * s, tw, -400, 2300 if foot is None else foot + 60, foot=foot, scroll=scroll)
        olive.draw(c, st, x, y, s, part="near", **kw)
        for i, (px, py, a) in enumerate(SPOTS[:int(moths)]):
            jig = math.sin(t * 5 + i * 2.1) * (1 if math.sin(t * 0.9 + i) > 0.4 else 0)
            mx, my = olive.to_world(x, y, s, (px + 2.5 * jig, py - 3 * abs(jig)))
            dusty.draw(c, st, mx, my, MOTH * s, ang=a + 0.15 * jig, phase=t + i, walk=0.5, legs=False)

    def moth(c, x, y, s, t, i=0, **kw):
        kw.setdefault("phase", t + i)
        kw.setdefault("blink", blinking(t, 0.9 * i + 0.4, 3.0))
        dusty.draw(c, st, x, y, s, **kw)

    # ================================================================== C. the hook
    GREEN, M0, O0 = q["hook"].word("green"), q["moths"].start, q["olive"].start
    MOTHS = q["moths"].word("moths")
    cam_h = keyed_cam([(0.0, 1.16, 560, 900), (M0, 1.24, 560, 910), (MOTHS + 0.1, 1.12, 560, 1010), (O0, 1.16, 560, 1030)])
    L_H = (300, 1235, 196)

    def s_hook(c, t, ctx):
        cam = cam_h(t)
        c.save()
        cam.apply(c)
        paint(c, bg.rainforest())
        for i in range(12):                                  # a few take off and land again, behind her: never over her face
            t0 = MOTHS - 0.25 + 0.07 * i
            k = prog(t, t0, t0 + 1.5)
            if 0 < k < 1:
                px, py, _ = SPOTS[(i * 3) % 40]
                bx, by = olive.to_world(OX, OY, OS, (px, py))
                a = -math.pi * (0.1 + 0.8 * i / 11)
                d = math.sin(math.pi * k) * (260 + 60 * (i % 3))
                x, y = bx + math.cos(a) * d + 20 * math.sin(t * 9 + i), by + math.sin(a) * d * 0.9
                moth(c, x, y, 0.20, t, i, open_=1.0, beat=t * 34 + i, ang=a + math.pi / 2, legs=False)
        sloth(c, t, green=lerp(1.0, 1.25, ease(prog(t, GREEN - 0.6, GREEN + 0.4))), moths=40 if t > M0 else 14, turn=1.0, look=(0.2 * math.sin(t), 0.1),
              eyes=0.08 if blinking(t, 0.7, 3.6) else 0.9, tilt=0.05 * math.sin(t * 1.2))
        c.restore()
        la = window(t, MOTHS - 0.1, O0 - 0.02, 0.4, 0.2)

        def inner(cc):
            cc.save()
            cc.translate(L_H[0] - 540 * 0.6, L_H[1] - 1000 * 0.6)
            cc.scale(0.6, 0.6)
            paint(cc, bg.fur_close(0.7))
            cc.restore()
            for i, (dx, dy, a) in enumerate(((-84, -40, 0.3), (78, 34, -0.35), (-34, 108, 0.1))):
                moth(cc, L_H[0] + dx + 4 * math.sin(t * 2 + i), L_H[1] + dy, 0.82, t, i, ang=a + 0.08 * math.sin(t * 3 + i), walk=0.7)
        lens_on(c, t, L_H, cam.screen(*olive.to_world(OX, OY, OS, olive.FUR_SPOT)), inner, la)
        label(c, "Her fur is alive", CX, 535, 1 - ease(prog(t, 1.0, 1.3)), size=60)       # the thumbnail

    tl.add(s_hook, 0.0, O0 + 0.1, trans_dur=0.3)

    # ================================================================== C. Olive, and the green
    THREE, A0 = q["olive"].word("three"), q["algae"].start
    ALG, GROW, D0 = q["algae"].word("algae"), q["algae"].word("growing"), q["dusty"].start
    cam_o = keyed_cam([(O0 - 0.1, 1.0, 540, 1130), (THREE, 1.06, 530, 1120), (A0, 1.12, 530, 1060), (D0 + 0.1, 1.42, 600, 890)])
    L_A = (330, 1235, 205)

    def s_olive(c, t, ctx):
        cam = cam_o(t)
        c.save()
        cam.apply(c)
        paint(c, bg.rainforest())
        sloth(c, t, climb=t * 0.9, reach=0.75 * (1 - ease(prog(t, A0 - 0.6, A0 + 0.4))), turn=0.85 + 0.15 * math.sin(t * 0.8), moths=14,
              look=(0.25, 0.2), green=1.1)
        c.restore()
        hx, hy = cam.screen(*olive.head_world(OX, OY, OS))
        tag(c, "Olive", min(hx, 780), hy - 165, window(t, q["olive"].word("Olive") - 0.2, A0 - 0.1, 0.25, 0.25),
            sub="from the rainforest of Costa Rica")
        la = window(t, ALG - 0.3, D0 + 0.1, 0.45, 0.02)

        def inner(cc):
            LX, LY, LR = L_A
            cc.set_source_rgba(*hexc("#57493a"))
            cc.paint()
            g = lerp(0.18, 1.0, ease(prog(t, ALG, D0 - 0.1)))
            for i, (dx, w, lean) in enumerate(((-150, 70, 18), (132, 84, -22), (-6, 108, 10))):
                thick_hair(cc, LX + dx, LY - LR - 20, LY + LR + 20, w, g, t, i, lean)
            for i in range(5):                               # rain drops held on the hairs
                dx, dy = (-60, 62, -128, 120, 18)[i], (-96, -18, 60, 108, 92)[i]
                cc.arc(LX + dx, LY + dy + 3 * math.sin(t * 2 + i), 13, 0, TAU)
                cc.set_source_rgba(0.80, 0.94, 0.98, 0.55)
                cc.fill_preserve()
                cc.set_source_rgba(0.35, 0.55, 0.62, 0.8)
                cc.set_line_width(2.5)
                cc.stroke()
                cc.arc(LX + dx - 4, LY + dy - 5, 3.4, 0, TAU)
                cc.set_source_rgba(1, 1, 1, 0.95)
                cc.fill()
        lens_on(c, t, L_A, cam.screen(*olive.to_world(OX, OY, OS, olive.FUR_SPOT)), inner, la)
        label(c, "cracks in each hair soak up rain like a sponge", CX, TOP_LABEL_Y, window(t, GROW - 0.3, D0 + 0.1, 0.3, 0.05), size=36)

    tl.add(s_olive, O0 - 0.05, D0 + 0.1, transition="cut")

    # ================================================================== H. Dusty
    R0 = q["ride"].start
    SLM, HOME = q["dusty"].word("moth"), q["dusty"].word("home")
    cam_d = keyed_cam([(D0 - 0.1, 1.0, 540, 1130), (R0 + 0.1, 1.2, 540, 1080)])

    def s_dusty(c, t, ctx):
        cam = cam_d(t)
        k = ease(prog(t, D0 - 0.4, D0 + 1.0))
        op = ease(prog(t, SLM - 0.35, SLM + 0.15)) * (1 - ease(prog(t, HOME - 0.7, HOME)))
        x, y = lerp(250, 540, k), lerp(1640, 1040, k) + 3 * math.sin(t * 1.7)
        c.save()
        cam.apply(c)
        paint(c, bg.fur_close(0.7))
        moth(c, x, y, 2.0, t, ang=lerp(0.5, 0.0, k) + 0.05 * math.sin(t * 1.2), walk=1.0 if k < 1 else 0.15, open_=op, beat=t * 5 * op, happy=0.8,
             look=(0.5 * math.sin(t * 1.1), 0.2))
        c.restore()
        sx, sy = cam.screen(x, y - 330)
        tag(c, "Dusty", sx, sy, window(t, q["dusty"].word("Dusty") - 0.2, SLM + 0.1, 0.25, 0.25), pointer=False)
        label(c, "about 2 centimetres across, wings open", CX, TOP_LABEL_Y, window(t, SLM - 0.1, R0 + 0.1, 0.3, 0.05), size=38)

    tl.add(s_dusty, D0 - 0.05, R0 + 0.1, transition="cut")

    # ================================================================== C. how many
    B0 = q["but"].start
    FIFT, MORE, HARM = q["ride"].word("fifteen"), q["ride"].word("more"), q["ride"].word("harm")
    cam_r = keyed_cam([(R0 - 0.1, 1.08, 560, 1010), (MORE + 0.3, 1.26, 590, 930), (B0 + 0.1, 1.42, 610, 890)])

    def s_ride(c, t, ctx):
        cam = cam_r(t)
        n = 15 * ease(prog(t, R0 + 0.1, FIFT + 0.3)) + 25 * ease(prog(t, MORE - 0.3, MORE + 0.8))
        c.save()
        cam.apply(c)
        paint(c, bg.rainforest())
        smile = ease(prog(t, HARM - 1.0, HARM - 0.4))
        sloth(c, t, moths=int(n + 0.5), green=1.1, happy=lerp(0.6, 1.0, smile), eyes=0.06 if blinking(t, 0.7, 3.6) else lerp(0.8, 0.45, smile),
              turn=1.0, tilt=0.06 * math.sin(t * 1.1))
        for i in range(int(n + 0.5)):                        # a ring pops round each one as it is counted
            t0 = (R0 + 0.1 + (FIFT + 0.2 - R0) * ((i + 1) / 15) ** 0.8) if i < 15 else MORE - 0.3 + 1.1 * ((i - 14) / 25)
            a = window(t, t0 - 0.2, t0 + 0.7, 0.1, 0.4)
            if a > 0:
                px, py, _ = SPOTS[i]
                c.arc(*olive.to_world(OX, OY, OS, (px, py + 1)), 25, 0, TAU)
                c.set_source_rgba(1, 0.98, 0.9, 0.95 * a)
                c.set_line_width(4.5)
                c.stroke()
        hx, hy = olive.head_world(OX, OY, OS)
        k = ease(prog(t, HARM - 1.1, HARM - 0.3))            # one walks over her forehead: she doesn't mind
        if k > 0:
            moth(c, lerp(hx + 120, hx + 26, k), lerp(hy - 10, hy - 78, k), MOTH * OS * 1.7, t, 1, ang=lerp(-0.6, -1.2, k), walk=1.0 - k, legs=False)
        c.restore()
        label(c, "some sloths carry more than 120", CX, TOP_LABEL_Y, window(t, MORE - 0.2, HARM + 0.6, 0.3, 0.3), size=38)

    tl.add(s_ride, R0 - 0.05, B0 + 0.1, transition="cut")

    # ================================================================== H. but her young can't grow up here
    W0 = q["week"].start
    YOUNG, CANT = q["but"].word("young"), q["but"].word("can't")

    cam_b = keyed_cam([(B0 - 0.1, 1.12, 540, 1120), (W0 + 0.1, 1.28, 540, 1100)])

    def s_but(c, t, ctx):
        cam = cam_b(t)
        sad = ease(prog(t, CANT - 0.2, CANT + 0.3))
        c.save()
        cam.apply(c)
        paint(c, bg.fur_close(0.7))
        moth(c, 540, 1200, 1.4, t, ang=0.12 * math.sin(t * 2.2) * sad, walk=0.3, happy=lerp(0.7, -0.7, sad), look=(0.7 * math.sin(t * 2.2), -0.7 * (1 - sad)))
        a = back_out(prog(t, YOUNG - 0.35, YOUNG + 0.1))
        if a > 0:                                            # what she is thinking of: her young, on its food
            bx, by = 540, 820
            for x, y, r_ in ((588, 1062, 12), (580, 1028, 20)):
                c.arc(x, y, r_ * a, 0, TAU)
                c.set_source_rgba(0.99, 0.965, 0.90, 0.96)
                c.fill()
            for x, y, rx, ry in ((bx - 130, by + 14, 130, 100), (bx + 130, by + 10, 135, 105), (bx, by - 50, 170, 110), (bx, by + 60, 190, 100)):
                ellipse(c, x, y, rx * a, ry * a)
                c.set_source_rgba(0.99, 0.965, 0.90, 0.96)
                c.fill()
            if a > 0.6:
                dusty.draw_pellet(c, st, bx + 96, by + 46, 2.3, 0.2, seed=3)
                dusty.draw_pellet(c, st, bx - 84, by + 66, 2.1, -0.3, seed=5)
                dusty.draw_caterpillar(c, st, bx - 24, by - 14, 1.35, ang=0.14, phase=t * 4, bend=0.35, blink=blinking(t, 0.3, 2.6))
        c.restore()
        label(c, "they need one kind of food: fresh dung", CX, TOP_LABEL_Y, window(t, CANT - 0.1, W0 + 0.1, 0.3, 0.05), size=38)

    tl.add(s_but, B0 - 0.05, W0 + 0.1, transition="cut")

    # ================================================================== C. all the way down
    CLIMBS, DOWN, GROUND = q["week"].word("climbs"), q["week"].word("down"), q["week"].word("ground")
    P0 = q["poop"].start
    cam_dn = keyed_cam([(W0 - 0.1, 1.0, 540, 1130), (DOWN + 0.6, 1.06, 540, 1130)])

    def s_down(c, t, ctx):
        cam = cam_dn(t)
        go = t - W0 + 0.1
        sc = 150 * go + 34 * math.sin(go * 2.6)              # hand under hand: she moves in strokes
        c.save()
        cam.apply(c)
        c.save()                                             # the forest slides up behind her
        c.translate(0, -0.22 * sc)
        paint(c, bg.rainforest())
        c.restore()
        c.save()
        c.rectangle(-100, bg.HH - 0.22 * sc - 2, 1400, 900)
        c.set_source_rgba(*hexc("#2c5229"))
        c.fill()
        c.restore()
        sloth(c, t, climb=-go * 2.6, reach=1.0, scroll=-sc, moths=22, turn=0.3, look=(0.0, 0.9), green=1.1, tilt=0.06 * math.sin(go * 2.6))
        r = rng(51)
        for i in range(9):                                   # leaves passing close by
            y = 2300 - ((r.uniform(0, 2600) + sc * 1.9) % 2600)
            x = r.choice((r.uniform(-30, 190), r.uniform(900, 1110)))
            bg._leaf(c, x, y, r.uniform(150, 260), r.uniform(34, 60), r.uniform(0, TAU))
            c.set_source_rgba(*mix(hexc("#4b7d40"), hexc("#2f5a2c"), r.random()))
            c.fill()
        c.restore()

    tl.add(s_down, W0 - 0.05, GROUND - 0.55, transition="cut")

    # ------------------------------------------------------------------ F. on the ground
    S0, CH0, E0 = q["slow"].start, q["chance"].start, q["eggs"].start
    POOP, CATCH = q["poop"].word("poop"), q["slow"].word("catch")
    DIP = (FX + 92, bg.FLOOR_Y + 26)
    cam_f = keyed_cam([(GROUND - 0.6, 1.0, 540, 1130), (P0 - 0.1, 1.18, 560, 1125), (S0, 1.28, 570, 1105), (S0 + 0.9, 1.0, 540, 1130), (CH0 + 0.1, 1.06, 560, 1130)])

    def ground(c, t, pellets=0, cover=0.0, dug=1.0):
        paint(c, bg.forest_floor())
        dip(c, pellets, cover, dug)

    def dip(c, pellets, cover=0.0, dug=1.0):
        if dug > 0.02:
            ellipse(c, DIP[0], DIP[1], 108 * dug, 24 * dug)
            c.set_source_rgba(*hexc("#33230f"))
            c.fill()
        r = rng(71)
        for i in range(pellets):
            dusty.draw_pellet(c, st, DIP[0] + r.uniform(-58, 62), DIP[1] - r.uniform(-8, 14), 0.36, r.uniform(-0.6, 0.6), seed=i)
        for i in range(16):
            k = clamp(cover * 16 - i, 0, 1)
            if k > 0:
                bg._leaf(c, DIP[0] + r.uniform(-110, 60), DIP[1] + r.uniform(-18, 16) - 60 * (1 - k), r.uniform(50, 86), r.uniform(12, 20), r.uniform(-0.5, 0.5))
                c.set_source_rgba(*hexc(r.choice(("#8a5f38", "#a9794a", "#c19a5e", "#7c7a3e")))[:3], k)
                c.fill()

    def s_ground(c, t, ctx):
        cam = cam_f(t)
        land = ease(prog(t, GROUND - 0.3, P0 - 0.25))
        down = lerp(prog(t, GROUND - 0.6, P0 - 0.2), ease(prog(t, GROUND - 0.6, P0 - 0.2)), 0.5)
        dug = ease(prog(t, P0 - 0.2, POOP + 0.28))           # she digs the dip first, and only then uses it
        wig = window(t, P0 - 0.1, POOP + 0.9, 0.15, 0.3)
        n = int(clamp((t - POOP - 0.3) / 0.08, 0, 11))
        c.save()
        cam.apply(c)
        ground(c, t, 0 if t < POOP + 0.3 else n, dug=dug)
        # two eyes in the bushes behind: on the ground she is easy to catch
        ea = window(t, CATCH - 1.0, CH0 + 0.1, 0.4, 0.3)
        if ea > 0:
            ex, ey = 884 + 6 * math.sin(t * 0.9), 1208
            ellipse(c, ex, ey + 6, 92, 62)
            c.set_source_rgba(0.08, 0.12, 0.07, 0.72 * ea)
            c.fill()
            op = 0.1 if blinking(t, 1.4, 1.7) else 1.0
            for m in (-1, 1):
                ellipse(c, ex + m * 27, ey, 15, 12 * op, 0.16 * m)
                c.set_source_rgba(*hexc("#f2c84b")[:3], ea)
                c.fill()
                ellipse(c, ex + m * 27 - 4, ey, 4.5, 10 * op)
                c.set_source_rgba(0.06, 0.05, 0.04, ea)
                c.fill()
            for i in range(7):                               # leaves in front of whoever it is
                bg._leaf(c, ex - 100 + 30 * i, ey + 92, 120, 22, -math.pi / 2 + 0.34 * (i - 3))
                c.set_source_rgba(*mix(hexc("#4f8048"), hexc("#3d6a35"), (i * 0.37) % 1)[:3], ea)
                c.fill()
        if 0.02 < dug < 0.98:                                # earth kicked out as she wiggles
            for i in range(12):
                u = (t * 2.2 + i / 12) % 1.0
                aa = -0.25 - 2.6 * ((i * 0.37) % 1)
                c.arc(DIP[0] + math.cos(aa) * 150 * u, DIP[1] + math.sin(aa) * 70 * u + 60 * u * u, 8 * (1 - 0.6 * u), 0, TAU)
                c.set_source_rgba(*hexc("#5a3f22")[:3], 1 - u)
                c.fill()
        if t > POOP + 0.3:                                   # they drop from under her tail, behind her
            for i in range(n):
                t0 = POOP + 0.3 + 0.08 * i
                k = prog(t, t0, t0 + 0.3)
                if 0 < k < 1:
                    dusty.draw_pellet(c, st, lerp(FX + 58, DIP[0] + 10, k), DIP[1] - 25 * (1 - k) - 26 * math.sin(math.pi * k), 0.36, 4 * k, seed=i)
        y = lerp(FY - 420, FY, down)
        sloth(c, t, FX + 11 * wig * math.sin(t * 15), y, FS, tw=142, foot=bg.FLOOR_Y, climb=-t * 3.0, reach=1 - land, sit=land, moths=22, green=1.1,
              turn=lerp(0.3, 0.9, land), happy=1.0 if wig > 0.3 else 0.5, look=(-0.5 * window(t, CATCH - 0.8, CH0, 0.3, 0.3), 0.1))
        c.restore()
        label(c, "in a shallow dip she makes with her stubby tail", CX, TOP_LABEL_Y, window(t, P0 - 0.2, S0 + 0.35, 0.3, 0.3), size=36)

    tl.add(s_ground, GROUND - 0.6, CH0 + 0.1, transition="cut")

    # ================================================================== F -> D. the moment
    Y0, EGG, LEAVES, FUR = q["young"].start, q["eggs"].word("eggs"), q["eggs"].word("leaves"), q["eggs"].word("fur")
    XF = FUR + 0.45                                          # the cut to the dung: after we have seen her leave
    cam_c = keyed_cam([(CH0 - 0.1, 1.30, 590, 1090), (E0 - 0.1, 1.42, 600, 1080), (FUR, 1.38, 620, 1210), (XF + 0.1, 1.42, 625, 1225)])
    L_C = (300, 1040, 200)

    def s_chance(c, t, ctx):
        cam = cam_c(t)
        c.save()
        cam.apply(c)
        ground(c, t, 11)
        sloth(c, t, FX, FY, FS, tw=142, foot=bg.FLOOR_Y, sit=1.0, moths=22, green=1.1, turn=0.9)
        src = olive.to_world(FX, FY, FS, (70, 120))
        k = ease(prog(t, LEAVES - 0.15, XF + 0.05))
        out = ease(prog(t, LEAVES - 0.45, LEAVES - 0.1))     # out of the fur, then down to the dung
        if out > 0:
            fx = lerp(src[0], DIP[0] + 30, k) + 120 * math.sin(math.pi * k)
            fy = lerp(src[1], DIP[1] - 34, k) - 60 * math.sin(math.pi * k)
            moth(c, fx, fy, 0.30 * out, t, ang=lerp(0.9, 3.4, k), open_=1.0 if k > 0.01 else 0.3 * out, beat=t * 34, legs=False)
        c.restore()
        la = window(t, CH0 + 0.05, LEAVES - 0.15, 0.4, 0.3)

        def inner(cc):
            LX, LY, LR = L_C
            cc.save()
            cc.translate(LX - 540 * 0.6, LY - 1000 * 0.6)
            cc.scale(0.6, 0.6)
            paint(cc, bg.fur_close(0.7))
            cc.restore()
            ready = ease(prog(t, q["chance"].word("moment") - 0.3, E0))
            moth(cc, LX, LY + 6, 1.05, t, ang=math.pi - 0.2 + 0.10 * math.sin(t * 2.6), walk=0.6, open_=0.35 * ready * (0.6 + 0.4 * math.sin(t * 16)), beat=t * 9, happy=0.8)
        lens_on(c, t, L_C, cam.screen(*src), inner, la)

    tl.add(s_chance, CH0 - 0.05, XF + 0.1, transition="cut")

    PELLETS = [(350, 1180, 3.0, 0.3), (560, 1230, 3.3, -0.2), (760, 1170, 3.0, 0.5), (455, 1070, 3.0, -0.4), (660, 1060, 3.2, 0.1), (555, 930, 2.8, 0.4)]
    EGGS = [(452, 1092, 0.0), (488, 1066, 0.35), (524, 1040, 0.7)]

    def dung(c, glow=0.0):
        paint(c, bg.litter_close())
        for i, (x, y, s, a) in enumerate(PELLETS):
            ellipse(c, x + 6, y + 20 * s * 0.8, 38 * s, 18 * s)
            c.set_source_rgba(0.08, 0.05, 0.02, 0.45)
            c.fill()
            dusty.draw_pellet(c, st, x, y, s, a, seed=i + 1)

    cam_e = keyed_cam([(XF - 0.1, 1.06, 540, 1115), (EGG, 1.18, 540, 1090), (Y0 + 0.1, 1.42, 530, 1060)])

    def s_eggs(c, t, ctx):
        cam = cam_e(t)
        c.save()
        cam.apply(c)
        dung(c)
        fly = lerp(0.45, 1.0, ease(prog(t, XF - 0.1, EGG - 0.2)))
        x = lerp(920, 612, fly) + 60 * math.sin(fly * 7) * (1 - fly)
        y = lerp(330, 968, fly) - 90 * math.sin(math.pi * fly)
        air = 1 - ease(prog(fly, 0.86, 1.0))
        if air > 0.05:                                       # her shadow on the ground keeps the flight readable
            ellipse(c, x + 60 * air, y + 170 * air + 20, 80, 34)
            c.set_source_rgba(0.05, 0.03, 0.01, 0.25)
            c.fill()
        for i, (ex, ey, d) in enumerate(EGGS):
            k = back_out(prog(t, EGG - 0.1 + d, EGG + 0.15 + d))
            if k > 0:
                dusty.draw_egg(c, ex, ey, 2.6 * k)
        step = ease(prog(t, EGG, EGG + 1.0))
        moth(c, x + 78 * step, y - 56 * step + 6 * math.sin(step * 9) * (1 - step), 1.2, t, ang=lerp(-2.4, 0.93, fly), open_=air, beat=t * 34, walk=0.6 * (air < 0.1), happy=0.9)
        c.restore()

    tl.add(s_eggs, XF, Y0 + 0.1, transition="cut")

    # ================================================================== D. the caterpillars
    F0 = q["fly"].start
    EATIT = q["young"].word("eat")
    WEEKS, ARE, FLYUP, SL = q["fly"].word("weeks"), q["fly"].word("moths"), q["fly"].word("fly"), q["fly"].word("sloth")
    cam_y = keyed_cam([(Y0 - 0.1, 1.42, 530, 1060), (Y0 + 1.2, 1.36, 545, 1080), (F0, 1.30, 545, 1080), (FLYUP, 1.0, 540, 1130)])

    TUBES = ((480, 1118, 2.92), (672, 1092, 0.28), (520, 1010, -0.92))

    def s_young(c, t, ctx):
        cam = cam_y(t)
        c.save()
        cam.apply(c)
        dung(c)
        spin = ease(prog(t, Y0 - 0.2, Y0 + 1.0))
        sleep = ease(prog(t, F0 - 0.1, WEEKS + 0.2))
        out = ease(prog(t, ARE - 0.5, ARE + 0.25))
        for i, (x, y, a) in enumerate(TUBES):                # the bite each one has taken out of its pellet, growing
            hx, hy = x + math.cos(a) * 150, y + math.sin(a) * 150
            bite = ease(prog(t, EATIT - 0.5, F0 + 0.2))
            if bite > 0.05:
                c.arc(hx, hy, 16 * bite, 0, TAU)
                for j in range(5):                           # a ragged little hollow
                    c.new_sub_path()
                    c.arc(hx + 13 * math.cos(a + 1.25 * j), hy + 13 * math.sin(a + 1.25 * j), 15 * bite, 0, TAU)
                c.set_source_rgba(*hexc("#4a2d16")[:3], 0.95)
                c.fill()
        for i, (x, y, a) in enumerate(TUBES):
            # a pale silk tunnel slung between the pellets, the caterpillar looking out of it
            c.save()
            c.translate(x, y)
            c.rotate(a)
            if math.cos(a) < 0:                              # keep the one facing left the right way up
                c.scale(1, -1)

            def tube(cc):
                smooth_path(cc, [(-150, -20), (-70, -36), (30, -36), (72, -30), (80, 0), (72, 30), (30, 38), (-70, 36), (-150, 22)], closed=True)
            peek = 18 * math.sin(t * 2.2 + i * 2) + 22
            if sleep < 1:
                dusty.draw_caterpillar(c, st, 26 + peek - 120 * sleep, 0, 0.98, phase=t * 5 + i, bend=0.25, blink=blinking(t, i * 0.8, 2.7), alpha=1 - sleep)
            tube(c)
            c.set_source_rgba(0.97, 0.95, 0.88, lerp(0.42, 0.86, sleep) * spin * (1 - 0.55 * out))
            c.fill()
            r = rng(81 + i)
            c.save()
            tube(c)
            c.clip()
            for _ in range(46):                              # silk threads
                xx = r.uniform(-160, 60)
                c.move_to(xx, -42)
                c.curve_to(xx + r.uniform(-30, 60), -14, xx + r.uniform(-50, 50), 14, xx + r.uniform(-30, 50), 42)
                c.set_source_rgba(1, 1, 0.97, 0.75 * spin * (1 - 0.6 * out))
                c.set_line_width(1.8)
                c.stroke()
            c.restore()
            c.restore()
            eat = t > EATIT - 0.2 and t < F0
            if eat:                                          # crumbs where they are eating
                for j in range(7):
                    u = (t * 1.5 + j / 7) % 1.0
                    aa = a + (j - 3) * 0.35
                    hx, hy = x + math.cos(a) * 130, y + math.sin(a) * 130
                    c.arc(hx + math.cos(aa) * 60 * u, hy + math.sin(aa) * 60 * u + 30 * u * u, 6 * (1 - u), 0, TAU)
                    c.set_source_rgba(*hexc("#b08a5c")[:3], 1 - u)
                    c.fill()
        for i, (x, y, a) in enumerate(TUBES):
            k = ease(prog(t, ARE - 0.45 + 0.12 * i, ARE + 0.15 + 0.12 * i))
            if k > 0:                                        # grown moths climb out, dry their wings, and go
                up = ease(prog(t, FLYUP - 0.35 + 0.15 * i, FLYUP + 0.9 + 0.15 * i))
                dirx, diry = math.cos(a), math.sin(a)
                mx = x + dirx * 150 * k + 50 * math.sin(up * 8 + i)
                my = y + diry * 150 * k - 1150 * up
                face = (a + math.pi / 2 + math.pi) % TAU - math.pi
                open_ = max(ease(prog(t, ARE + 0.1, ARE + 0.5)) * 0.6, 1.0 * (up > 0))
                moth(c, mx, my, lerp(0.5, 0.95, k), t, i, ang=lerp(face, 0.15 * math.sin(t * 3 + i), ease(prog(k, 0.6, 1.0))), open_=open_ * k, beat=t * (30 if up > 0 else 4) + i,
                     walk=0.6 * (up <= 0), happy=0.9)
        c.restore()
        label(c, "each one hides in a tunnel of its own silk", CX, TOP_LABEL_Y, window(t, Y0 + 0.2, F0 + 0.35, 0.3, 0.3), size=38)

    UP0 = FLYUP + 0.55
    tl.add(s_young, Y0 - 0.05, UP0 + 0.05, transition="cut")

    # ------------------------------------------------------------------ C. up to find a sloth
    MO0 = q["more"].start
    cam_u = keyed_cam([(UP0 - 0.1, 1.06, 540, 1130), (MO0 + 0.1, 1.2, 560, 980)])

    def s_up(c, t, ctx):
        cam = cam_u(t)
        c.save()
        cam.apply(c)
        paint(c, bg.rainforest())
        sloth(c, t, 600, 940, 1.15, tw=120, moths=5, green=0.9, turn=0.9, look=(0.2, 0.6))
        for i in range(4):
            k = ease(prog(t, UP0 - 0.2 + 0.16 * i, SL + 0.5 + 0.16 * i))
            tx_, ty_ = olive.to_world(600, 940, 1.15, SPOTS[20 + i * 3][:2])
            x0 = (360, 560, 760, 900)[i]
            for j in range(0, 7):
                kj = k - 0.045 * j
                if 0 < kj < 1:
                    x = lerp(x0, tx_, kj) + 80 * math.sin(kj * 9 + i * 1.7) * (1 - kj)
                    y = lerp(1800, ty_, kj)
                    if j == 0:
                        moth(c, x, y, lerp(0.5, MOTH * 2.4, kj), t, i, ang=0.4 * math.cos(kj * 9 + i * 1.7) * (1 - kj), open_=1.0 - 0.9 * ease(prog(kj, 0.93, 1)), beat=t * 32 + i, legs=False)
                    else:
                        c.arc(x, y + 14, 4.5 - 0.5 * j, 0, TAU)
                        c.set_source_rgba(1, 0.99, 0.92, 0.9 - 0.12 * j)
                        c.fill()
            if k >= 1:
                moth(c, tx_, ty_, MOTH * 2.4, t, i, legs=False)
        c.restore()
        label(c, "nobody knows if it's ever the same one", CX, TOP_LABEL_Y, window(t, SL - 0.7, MO0 + 0.1, 0.3, 0.05), size=38)

    tl.add(s_up, UP0, MO0 + 0.1, transition="cut")

    # ================================================================== C. more moths, more algae
    T0 = q["think"].start
    ALSO = q["more"].word("also")
    cam_m = keyed_cam([(MO0 - 0.1, 1.0, 540, 1130), (T0 + 0.1, 1.12, 540, 1110)])

    def s_more(c, t, ctx):
        cam = cam_m(t)
        g = ease(prog(t, ALSO - 0.4, ALSO + 0.9))
        c.save()
        cam.apply(c)
        paint(c, bg.rainforest())
        for side, (x, n, green) in enumerate(((330, 5, 0.1), (800, 24, lerp(0.35, 1.25, g)))):
            sloth(c, t + side * 1.3, x, 1110, 1.08, tw=106, moths=0, green=green, turn=0.9, look=(0.4 if side == 0 else -0.5, 0.1))
            for i, (px, py, a) in enumerate(SPOTS[:n]):      # drawn a little bigger here, so they can be counted
                k = back_out(prog(t, MO0 + 0.04 * i, MO0 + 0.3 + 0.04 * i))
                if k > 0:
                    mx, my = olive.to_world(x, 1110, 1.08, (px, py))
                    c.arc(mx, my + 2, 19 * k, 0, TAU)
                    c.set_source_rgba(1, 0.97, 0.86, 0.62)
                    c.fill()
                    moth(c, mx + 2 * math.sin(t * 4 + i), my, 0.15 * k, t, i, ang=a, legs=False)
        c.restore()
        label(c, "seen in one study of 33 sloths", CX, TOP_LABEL_Y, window(t, MO0 + 0.5, T0 + 0.1, 0.3, 0.05), size=40)

    tl.add(s_more, MO0 - 0.05, T0 + 0.1, transition="cut")

    # ================================================================== P. the idea, on paper
    N0, X0 = q["seen"].start, q["mystery"].start
    HELP, EAT = q["think"].word("help"), q["think"].word("eat")
    SEEN = q["seen"].word("seen")
    cam_p = keyed_cam([(T0 - 0.1, 0.98, 540, 1130), (N0, 1.04, 540, 1110), (X0 + 0.1, 1.10, 540, 1090)])
    PM, PA, PS = (290, 810), (780, 930), (400, 1270)

    def s_idea(c, t, ctx):
        cam = cam_p(t)
        c.save()
        cam.apply(c)
        paint(c, bg.parchment())
        k1 = back_out(prog(t, T0 - 0.35, T0 + 0.1))
        if k1 > 0:
            moth(c, PM[0] + 10 * math.sin(t * 1.4), PM[1] + 6 * math.sin(t * 2.1), 1.05 * k1, t, ang=0.5 + 0.1 * math.sin(t * 1.3), open_=0.55 + 0.45 * math.sin(t * 5), beat=t * 5)
        grow = ease(prog(t, HELP - 0.2, HELP + 1.1))
        k2 = back_out(prog(t, HELP - 0.7, HELP - 0.2))
        if k2 > 0:                                           # a tuft of hair with algae on it
            c.save()
            c.translate(*PA)
            c.scale(k2, k2)
            c.rotate(0.12)
            for i, (dx, w, y0, y1, lean) in enumerate(((-150, 26, -112, 168, 128), (142, 26, -100, 168, -122), (-84, 34, -150, 172, 66), (80, 34, -140, 172, -62), (-4, 42, -170, 178, 4))):
                thick_hair(c, dx, y0, y1, w, 0.15 + 0.85 * grow, t, 5 + i, lean, taper=True)
            ellipse(c, 0, 184, 74, 26)                       # the skin they grow from
            c.set_source_rgba(*hexc("#c9a184"))
            c.fill_preserve()
            c.set_source_rgba(*hexc("#5a4226"))
            c.set_line_width(4)
            c.stroke()
            c.restore()
        fade = ease(prog(t, N0, SEEN + 0.1))                 # this arrow is the part nobody has seen
        dashed_arrow(c, 415, 800, 596, 880, ease(prog(t, HELP - 0.15, HELP + 0.6)), bend=20)
        a2 = ease(prog(t, EAT - 0.45, EAT + 0.4))
        col = mix(PAPER, hexc("#c9ad84"), 0.75 * fade)
        dashed_arrow(c, 730, 1160, 560, 1250, a2, bend=40, col=col)
        k3 = back_out(prog(t, EAT - 0.9, EAT - 0.4))
        if k3 > 0:
            olive.draw_head(c, st, PS[0], PS[1], 1.75 * k3, turn=0.8, tilt=-0.05 + 0.05 * math.sin(t * 1.1), green=0.6, happy=0.8, sway=t,
                            eyes=0.06 if blinking(t, 0.4, 3.0) else 0.8, look=(0.6, -0.5))
        for x, y, a in ((505, 770, window(t, HELP + 0.6, X0 + 0.2, 0.3, 0.01)), (770, 1290, window(t, EAT + 0.4, X0 + 0.2, 0.3, 0.01))):
            if a > 0:
                tx.center(c, "?", x, y + 6 * math.sin(t * 2.6 + x), lerp(86, 120, fade if x > 600 else 0), hexc("#b5652e"), alpha=a, bold=True)
        c.restore()
        tag(c, "algae on her hair", *cam.screen(PA[0], PA[1] - 186), window(t, HELP - 0.1, X0 + 0.1, 0.25, 0.05), size=36)
        label(c, "an idea, not proved", CX, TOP_LABEL_Y, window(t, T0 + 0.3, N0 - 0.05, 0.3, 0.2), size=42)
        label(c, "not even in thousands of hours of watching", CX, TOP_LABEL_Y, window(t, N0 + 0.25, X0 + 0.1, 0.3, 0.05), size=38)

    tl.add(s_idea, T0 - 0.05, X0 + 0.1, transition="cut")

    # ================================================================== F. still a mystery
    Z0 = q["end"].start
    MYS = q["mystery"].word("mystery")
    cam_x = keyed_cam([(X0 - 0.1, 1.08, 560, 1130), (Z0 + 0.1, 1.36, 585, 1085)])

    def s_mystery(c, t, ctx):
        cam = cam_x(t)
        c.save()
        cam.apply(c)
        ground(c, t, 11, cover=ease(prog(t, X0 - 0.2, MYS)))     # she covers it with leaves before she goes
        sloth(c, t, FX + 5 * math.sin(t * 3) * (t < MYS), FY, FS, tw=142, foot=bg.FLOOR_Y, sit=1.0, moths=20, green=1.1, turn=1.0, happy=1.0,
              tilt=0.13 * ease(prog(t, MYS - 0.4, MYS + 0.3)), eyes=0.06 if blinking(t, 0.2, 2.4) else 0.85)
        c.restore()
        label(c, "one guess: a smell message to other sloths", CX, TOP_LABEL_Y, window(t, X0 + 0.3, Z0 + 0.1, 0.3, 0.05), size=38)

    tl.add(s_mystery, X0 - 0.05, Z0 + 0.1, transition="cut")

    # ================================================================== F. back up, very slowly
    Y1 = q["slowly"].end + 1.15
    SLOW = q["slowly"].start
    cam_z = keyed_cam([(Z0 - 0.1, 1.0, 540, 1130), (Y1 + 0.2, 1.08, 560, 1060)])

    def s_end_climb(c, t, ctx):
        cam = cam_z(t)
        u = t - Z0
        rise = 55 * u + 20 * math.sin(u * 2.2 - 0.6) if t < SLOW else 55 * (SLOW - Z0) + 20 * math.sin((SLOW - Z0) * 2.2 - 0.6) + 26 * (t - SLOW)
        c.save()
        cam.apply(c)
        ground(c, t, 11, cover=1.0)
        sl = 1.0 if t < SLOW else 0.45
        sloth(c, t, FX, FY - 190 - rise, FS, tw=142, foot=bg.FLOOR_Y, climb=u * 2.2 * sl + (0 if t < SLOW else (SLOW - Z0) * 2.2 * 0.55), reach=0.95, moths=16, green=1.1,
              turn=0.35 + 0.6 * ease(prog(t, SLOW, SLOW + 0.5)), happy=1.0, look=(0.2, -0.3))
        for i in range(5):                                   # a few moths keep her company
            a = t * (1.1 + 0.15 * i) + i * 1.3
            moth(c, FX + 40 + (190 + 16 * i) * math.cos(a), FY - 260 - rise + 150 * math.sin(a * 1.2), 0.17, t, i, open_=1.0, beat=t * 32 + i, ang=a + math.pi * (0.5 if math.sin(a) < 0 else 1.0), legs=False)
        c.restore()
        tag(c, "covered with leaves", *cam.screen(DIP[0] - 20, DIP[1] - 34), window(t, Z0 + 0.15, Y1 + 0.1, 0.3, 0.3), size=36)

    tl.add(s_end_climb, Z0 - 0.05, Y1 + 0.2, transition="cut")

    # ================================================================== end card
    def s_end(c, t, ctx):
        card(c)
        ta = ease(prog(t, Y1 + 0.1, Y1 + 0.5))
        olive.draw_head(c, st, 360, 560, 1.75, turn=0.8, tilt=0.05 * math.sin(t * 1.1), green=1.1, happy=1.0, sway=t, eyes=0.06 if blinking(t, 0.4, 3.0) else 0.8, look=(0.7, 0.1))
        moth(c, 740 + 10 * math.sin(t * 1.3), 570 + 14 * math.sin(t * 2.1), 1.05, t, ang=-0.3 + 0.12 * math.sin(t * 1.2), open_=0.6 + 0.4 * math.sin(t * 4.5), beat=t * 5, happy=0.9)
        sub = hexc("#8a5a3a")
        tx.center(c, "Cryptoses choloepi", CX, 850, 62, INK, alpha=ta, italic=True)
        tx.center(c, "the sloth moth", CX, 908, 38, sub, alpha=ta * 0.9, italic=True)
        tx.center(c, "lives in the fur of sloths in Central America", CX, 970, 34, sub, alpha=ta * 0.9, italic=True)
        brand_plate(c, CX, 1160, ease(prog(t, Y1 + 0.2, Y1 + 0.7)))
        c.restore()

    tl.add(s_end, Y1, DUR + 0.1, transition="cut")

    # ================================================================== audio
    moods = [(0.0, "playful"), (M0, "mystery"), (O0, "cozy"), (D0, "playful"), (R0, "cozy"), (B0, "quiet"), (W0, "curious"), (P0, "playful"),
             (S0, "mystery"), (CH0, "wonder"), (Y0, "curious"), (F0, "wonder"), (MO0, "curious"), (N0, "mystery"), (Z0, "finale")]
    make_audio = episode_audio(DUR, Q, SCRIPT, SFX, track, moods)
    return tl, ctx, make_audio, Q


LOOK = ["teaser", "moths", "olive", "algae", "dusty", "fur_home", "fifteen", "no_harm", "but", "down", "poop", "catch", "moment", "eggs",
        "young", "weeks", "fly_up", "a_sloth", "more", "help", "eat", "seen", "mystery", "slowly", "end"]


def look_times(Q):
    q = Q
    return dict(zip(LOOK, [
        0.0, q["moths"].end + 0.2, q["olive"].word("three"), q["algae"].end, q["dusty"].word("moth") + 0.2, q["dusty"].end, q["ride"].word("more") + 0.4,
        q["ride"].end, q["but"].end, q["week"].word("way"), q["poop"].end, q["slow"].end, q["chance"].end, q["eggs"].end, q["young"].end,
        q["fly"].word("moths") + 0.4, q["fly"].word("fly") + 0.4, q["fly"].end + 0.2, q["more"].end, q["think"].word("grow") + 0.2, q["think"].end, q["seen"].end,
        q["mystery"].end, q["slowly"].end, q["slowly"].end + 3.2]))


def key_times(Q):
    return list(look_times(Q).values())


def main():
    """`python -m episodes.<pkg>.episode stills|look|render|captions|check` — same as `python -m engine.ep <cmd> <ep>`."""
    from engine.ep import episode_main
    episode_main(__file__)


if __name__ == "__main__":
    main()
