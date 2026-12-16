"""Episode 013 — Biscuit and Nacho: why some dogs' paws smell like corn chips.

Settings:
  K  Biscuit's front paw from below (biscuit.draw_pads) in front of soft out-of-focus light
  M  the meadow (bg.meadow): Biscuit back from his walk; the puddle where Nacho gets on board
  T  between the toes at a bacterium's scale (bg.toe_gap), about 95 px per thousandth of a millimetre
  C  cards: the line-up of suspects, and the molecule shared with corn chips
  R  Biscuit's room (bg.room)
Nacho is a Pseudomonas; the group's name is on the end card only. Which microbe makes the smell is unproven: the line-up says so.
Run:
    .venv/Scripts/python -m engine.ep look e013
    .venv/Scripts/python -m engine.ep render e013
"""
import math
import os

import cairo

from characters import biscuit, nacho, person, pesto
from engine import backgrounds as bg
from engine import style as styles
from engine import text as tx
from engine.core import TAU, Palette, back_out, clamp, ease, ellipse, hexc, lerp, mix, prog, rng, rounded_rect, window
from engine.kit import blinking, brand_plate, card, drift, episode_audio, keyed_cam, lens_on, paint
from engine.scene import Timeline, label, sparkles, tag
from engine.voice import narrate
from episodes.e013_dog_paw_smell.script import SCRIPT, SFX

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = "013-why-dog-paws-smell-like-corn-chips"
INK = hexc("#3a2a1a")
CX = 540
TOP_LABEL_Y = 530
PAW, PAW_S = (540, 1215), 1.62
RELATIVE = Palette("#a9c25a", "#dcec9c", "#6f8a34", "#36470f")      # Nacho's close relative: a greener coat
WATER = hexc("#a9dbe6")


def gap_pt(i, spread=0.5):
    """World point between two toes in the paw close-up."""
    gx, gy = ((-69, -112), (0, -150), (69, -112))[i]         # the bare skin beside the outer toes, not their pads
    return PAW[0] + gx * (1 + 0.16 * spread) * PAW_S, PAW[1] + (gy + 34) * PAW_S


def drop(c, x, y, r, a=1.0, col=WATER):
    """A bead of sweat."""
    if r <= 0 or a <= 0:
        return
    c.arc(x, y, r, 0, TAU)
    c.set_source_rgba(*mix(col, (1, 1, 1, 1), 0.25)[:3], 0.80 * a)
    c.fill_preserve()
    c.set_source_rgba(*hexc("#4f8fa0")[:3], 0.85 * a)
    c.set_line_width(max(1.5, r * 0.16))
    c.stroke()
    ellipse(c, x - r * 0.3, y - r * 0.35, r * 0.28, r * 0.18, -0.5)
    c.set_source_rgba(1, 1, 1, 0.95 * a)
    c.fill()


def molecule(c, x, y, s, ang=0.0, a=1.0):
    """2-aminoacetophenone as a ball-and-stick drawing: a ring of six with two short arms."""
    if a <= 0 or s <= 0:
        return
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    ring = [(40 * math.cos(math.pi / 6 + k * TAU / 6), 40 * math.sin(math.pi / 6 + k * TAU / 6)) for k in range(6)]
    n, c1, o, ch3 = (78, -56), (0, -84), (-36, -110), (36, -112)
    sticks = [(ring[k], ring[(k + 1) % 6]) for k in range(6)] + [(ring[5], n), (ring[4], c1), (c1, o), (c1, ch3)]
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for w, col in ((13, "#5a4632"), (7, "#e9dcc2")):
        for p, q in sticks:
            c.move_to(*p)
            c.line_to(*q)
            c.set_source_rgba(*hexc(col))
            c.set_line_width(w)
            c.stroke()
    for (px, py), r, col in [(p, 13, "#6b5a4c") for p in ring] + [(n, 14, "#5b86d6"), (c1, 13, "#6b5a4c"), (o, 14, "#dd5a4a"),
                                                                 (ch3, 13, "#6b5a4c")]:
        c.arc(px, py, r, 0, TAU)
        c.set_source_rgba(*hexc(col))
        c.fill_preserve()
        c.set_source_rgba(0.16, 0.1, 0.06, 1)
        c.set_line_width(3)
        c.stroke()
        c.arc(px - r * 0.3, py - r * 0.35, r * 0.28, 0, TAU)
        c.set_source_rgba(1, 1, 1, 0.75)
        c.fill()
    c.pop_group_to_source()
    c.paint_with_alpha(a)
    c.restore()


def bowl(c, st, x, y, s, t, lift=0.0):
    """A bowl heaped with corn chips."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    r = rng(17)
    for row, (n, yy, w) in enumerate(((5, -58, 92), (7, -34, 138), (8, -8, 160))):
        for i in range(n):
            cx = lerp(-w, w, i / (n - 1)) + r.uniform(-8, 8)
            up = lift * 46 if (row, i) == (0, 2) else 0
            nacho.draw_chip(c, st, cx, yy + r.uniform(-8, 8) - up, r.uniform(1.0, 1.25), r.uniform(-0.9, 0.9))
    pal = Palette("#4f8f96", "#8cc6c8", "#2f6268", "#173a40")

    def b(cc):
        cc.move_to(-205, 0)
        cc.curve_to(-200, 90, -120, 130, -70, 134)
        cc.line_to(70, 134)
        cc.curve_to(120, 130, 200, 90, 205, 0)
        cc.curve_to(120, 26, -120, 26, -205, 0)
        cc.close_path()
    b(c)
    c.set_source_rgba(*pal.base)
    c.fill()
    st.part(c, b, pal, 0, 60, 180, seed=2260)
    c.restore()


def build(style_name):
    st = styles.get(style_name)
    TEASER = 0.9
    track, Q, caps, end = narrate(SCRIPT, os.path.join(HERE, "voice_cache"), t0=TEASER + 0.15)
    DUR = end + 4.9
    tl = Timeline(DUR, captions=caps)
    ctx = {"style": st, "vignette": bg.vignette(), "watermark": True, "fade_in": 0.0}
    q = Q

    def star(c, x, y, s, t, **kw):
        kw.setdefault("phase", t)
        kw.setdefault("blink", blinking(t, 0.7, 3.0))
        nacho.draw(c, st, x, y, s, **kw)

    def dog(c, x, y, s, t, **kw):
        kw.setdefault("eyes", 0.0 if blinking(t, 0.3, 3.2) else 1.0)
        kw.setdefault("breathe", math.sin(t * 2.2))
        kw.setdefault("tail", t * 7)
        kw.setdefault("ear", 0.25 * math.sin(t * 1.3))
        biscuit.draw(c, st, x, y, s, **kw)

    def others(c, x, y, s, t, i, a=1.0, munch=0.0, face=True, kind=None):
        """The rest of the crowd, each with a small plain face: rods, round ones in pairs and chains, a budding yeast."""
        kind = i % 5 if kind is None else kind               # 3 = the yeast: one cell is longer than Nacho (draw it at about 2.6x her scale)
        col = ("#c58fb4", "#8fb4d0", "#d98a74", "#e8dcc0", "#8fbf9a")[kind]
        c.save()
        c.translate(x, y)
        c.rotate(0.22 * math.sin(t * 1.1 + i * 1.9))
        c.scale(s, s)
        c.push_group()
        pal = Palette(col)
        if kind in (0, 4):
            nacho.draw(c, st, 0, 0, 0.62 if kind == 0 else 0.5, phase=t + i, swim=0.3, pal=pal, face=False, tail=kind == 4, seed=2300 + i)
            fx, fy, k = 14, -3, 0.62
        elif kind in (1, 2):
            for dx, dy in ((58, 8), (29, -28), (0, 0)) if kind == 1 else ((76, 14), (38, 4), (0, 0)):
                pesto.draw_rod(c, st, dx, dy, 1.25, col=col, seed=2310 + i, round_=True)
            fx, fy, k = 0, -2, 0.50
        else:
            for dx, dy, rx, ry in ((46, -34, 24, 21), (0, 0, 50, 42)):
                p = (lambda cc, dx=dx, dy=dy, rx=rx, ry=ry: ellipse(cc, dx, dy, rx, ry, -0.2))
                p(c)
                c.set_source_rgba(*pal.base)
                c.fill()
                st.part(c, p, pal, dx, dy, rx, seed=2320 + i)
            fx, fy, k = -4, -4, 0.8
        if face:
            for m in (-1, 1):
                st.eye(c, fx + m * 15 * k, fy - 4, 8.5 * k + 1, 0.1 if blinking(t, i * 0.61, 2.9) else 1.0)
            if munch > 0.1:
                ellipse(c, fx, fy + 12 * k, 6 * k, (2 + 6 * munch) * k)
                c.set_source_rgba(*hexc("#7a2f2a"))
                c.fill()
            else:
                st.smile(c, fx, fy + 8 * k, 14 * k, k=0.7)
        c.pop_group_to_source()
        c.paint_with_alpha(a)
        c.restore()

    def paw(c, t, spread=0.5, sore=0.0, ang=0.0):
        biscuit.draw_pads(c, st, *PAW, PAW_S, spread=spread, ang=ang, sore=sore)

    def whiffs(c, t, a, col="#f0b84a", n=3, h=300):
        for i in range(3):
            x, y = gap_pt(i)
            nacho.draw_whiff(c, x, y - 60, t + i * 0.8, a * (1 if i < n else 0), h=h + 50 * (i == 1), w=30, col=col, off=i * 2.0, width=17)

    # ================================================================== K. the hook: the paw
    B0 = q["biscuit"].start
    CORN, TINY = q["hook"].word("corn"), q["tiny"].word("tiny")
    L_H = (540, 1322, 168)
    cam_h = keyed_cam([(0.0, 1.0, 540, 1130), (q["hook"].end, 1.10, 540, 1090), (TINY + 0.1, 1.26, 540, 1120), (B0, 1.42, 540, 1105)])

    def s_hook(c, t, ctx):
        cam = cam_h(t)
        sp = 0.45 + 0.35 * math.sin(t * 2.2)
        c.save()
        cam.apply(c)
        paint(c, bg.bokeh())
        paw(c, t, sp, ang=0.03 * math.sin(t * 1.4))
        whiffs(c, t, 0.9)
        for i in range(7):                                   # corn chips, as light as a smell
            k = prog(t, CORN - 0.15 + i * 0.07, CORN + 0.35 + i * 0.07)
            out = 1 - ease(prog(t, TINY - 0.4, TINY + 0.2))
            if k > 0 and out > 0:
                x = (200, 880, 330, 770, 540, 150, 930)[i]
                y = (760, 720, 600, 610, 540, 960, 930)[i] - 26 * (t - CORN) + 10 * math.sin(t * 2 + i)
                nacho.draw_chip(c, st, x, y, 1.25 * back_out(k) * (0.6 + 0.4 * out), 0.5 * math.sin(t * 1.2 + i * 2), alpha=out * 0.95)
        c.restore()
        la = window(t, TINY - 0.15, B0 - 0.02, 0.45, 0.2)

        def inner(cc):
            cc.set_source_rgba(*hexc("#e9b79a"))
            cc.paint()
            LX, LY, LR = L_H
            bg.motes(cc, t, n=24, y0=LY - LR, y1=LY + LR, seed=7, a=0.6)
            others(cc, LX - 96, LY - 74, 0.72, t, 0)
            others(cc, LX + 128, LY + 112, 2.1, t, 3, face=False)
            others(cc, LX + 92, LY - 84, 0.66, t, 2)
            star(cc, LX - 6 + 10 * math.sin(t * 1.7), LY + 10 + 8 * math.sin(t * 2.3), 0.92, t, swim=0.5, ang=0.08 * math.sin(t * 1.9))
        gx, gy = gap_pt(1)
        lens_on(c, t, L_H, cam.screen(gx, gy), inner, la)
        label(c, "This paw smells like corn chips", CX, 515, 1 - ease(prog(t, 1.0, 1.3)), size=50)       # the thumbnail

    tl.add(s_hook, 0.0, B0 + 0.1, trans_dur=0.3)

    # ================================================================== M. back from a walk
    S0 = q["sweat"].start
    PANT, PADS = q["sweat"].word("panting"), q["sweat"].word("pads")
    N0 = q["nacho"].start
    DX, DY, DS = 470, 1392, 1.36
    cam_m = keyed_cam([(B0 - 0.1, 1.0, 540, 1130), (S0, 1.06, 560, 1140), (PANT + 0.3, 1.45, 760, 1120), (PADS - 0.1, 2.1, 800, 1330)])

    def s_meadow(c, t, ctx):
        cam = cam_m(t)
        pant = 0.5 + 0.5 * math.sin(t * 13)
        c.save()
        cam.apply(c)
        paint(c, bg.meadow())
        dog(c, DX, DY + 2 * pant, DS, t, tongue=0.55 + 0.45 * pant, happy=1.0, wag=1.0 if t < S0 else 0.4, breathe=math.sin(t * 13) * 0.8)
        nx, ny = biscuit.nose_world(DX, DY, DS)
        k = (t * 1.6) % 1.0
        if t > S0 + 0.4:                                     # warm breath, panted out
            for j in range(4):
                px, py = nx + 24 + (20 + 22 * j) * k, ny + 44 + 8 * j * k
                g = cairo.RadialGradient(px, py, 0, px, py, 10 + 18 * k)
                g.add_color_stop_rgba(0, 1, 1, 1, 0.5 * math.sin(math.pi * k))
                g.add_color_stop_rgba(1, 1, 1, 1, 0)
                c.set_source(g)
                c.arc(px, py, 10 + 18 * k, 0, TAU)
                c.fill()
        c.restore()
        hx, hy = cam.screen(nx - 90, ny - 160)
        tag(c, "Biscuit", min(hx - 60, 800), hy, window(t, q["biscuit"].word("Biscuit") - 0.2, S0 - 0.1, 0.25, 0.25), sub="a dog")

    tl.add(s_meadow, B0 - 0.1, PADS - 0.05, transition="cut")

    # ------------------------------------------------------------------ K. sweat from the pads
    G0 = q["gap"].start
    COLL, TOES, WARM = q["gap"].word("collects"), q["gap"].word("toes"), q["gap"].word("warm")
    g1 = gap_pt(1)
    cam_s = keyed_cam([(PADS - 0.15, 1.0, 540, 1130), (G0, 1.08, 540, 1120), (TOES, 1.5, 540, 1080), (WARM, 2.1, g1[0], g1[1] + 60),
                       (N0 + 0.1, 3.4, g1[0], g1[1] + 20)])

    def s_sweat(c, t, ctx):
        cam = cam_s(t)
        sp = lerp(0.35, 0.8, ease(prog(t, COLL - 0.2, TOES)))
        c.save()
        cam.apply(c)
        paint(c, bg.bokeh())
        paw(c, t, sp, ang=0.02 * math.sin(t * 1.4))
        r = rng(12)
        spots = [(tx_ * 1.06, ty, 34, 46) for tx_, ty, *_ in biscuit.TOES] + [(0, 20, 84, 52)]
        for i in range(44):                                  # beads come out of the pads ...
            cx, cy, rx, ry = spots[i % 5]
            a, d = r.uniform(0, TAU), math.sqrt(r.random()) * 0.86
            x0, y0 = PAW[0] + (cx + math.cos(a) * rx * d) * PAW_S, PAW[1] + (cy + math.sin(a) * ry * d) * PAW_S
            t0 = PADS + r.uniform(-0.1, 1.2)
            size = r.uniform(5, 10) * back_out(prog(t, t0, t0 + 0.4))
            go = ease(prog(t, COLL - 0.3 + r.uniform(0, 0.7), COLL + 0.6 + r.uniform(0, 0.9)))     # ... and gather in the gaps
            gx, gy = gap_pt(min(range(3), key=lambda j: math.hypot(gap_pt(j)[0] - x0, gap_pt(j)[1] - y0)), sp)
            x, y = lerp(x0, gx + r.uniform(-12, 12), go), lerp(y0, gy + r.uniform(-30, 46), go)
            drop(c, x, y, size, 1 - ease(prog(go, 0.55, 1.0)))
        wet = ease(prog(t, COLL + 0.5, TOES + 0.6))
        for j in range(3):
            gx, gy = gap_pt(j, sp)
            if wet > 0:                                      # the gap fills up, shining
                ellipse(c, gx, gy + 10, 17 * wet, 54 * wet, 0.30 * (j - 1))
                c.set_source_rgba(*WATER[:3], 0.55 * wet)
                c.fill()
                ellipse(c, gx - 5, gy - 8, 4 * wet, 20 * wet, 0.30 * (j - 1))
                c.set_source_rgba(1, 1, 1, 0.75 * wet)
                c.fill()
        c.restore()
        label(c, "dogs have sweat glands like ours in their pads", CX, TOP_LABEL_Y, window(t, PADS + 0.1, COLL + 0.2, 0.3, 0.3), size=36)

    tl.add(s_sweat, PADS - 0.15, N0 + 0.15, transition="cut")

    # ================================================================== T. Nacho at home
    R0 = q["from"].start
    SUITS = q["nacho"].word("suits")
    cam_n = keyed_cam([(N0 - 0.1, 1.0, 540, 1130), (R0 + 0.2, 1.22, 540, 1060)])

    def toe_scene(c, t, cam, actors):
        c.save()
        cam.apply(c)
        paint(c, bg.toe_gap())
        bg.motes(c, t, n=36, y0=420, y1=1700, seed=8, col=(1, 0.95, 0.8), a=0.5)
        actors(c)
        c.restore()

    def nacho_at(t):
        k = ease(prog(t, N0 - 0.2, N0 + 1.0))
        x, y = drift(t, lerp(-160, 520, k), lerp(1180, 1010, k), 16, 12, 1.2)
        loop = prog(t, SUITS - 0.05, SUITS + 1.05)
        a = TAU * ease(loop)
        return x + 120 * math.sin(a), y - 110 * (1 - math.cos(a)) / 2 * 1.6, -a if 0 < loop < 1 else 0.06 * math.sin(t * 1.7), k

    def s_nacho(c, t, ctx):
        cam = cam_n(t)
        x, y, a, k = nacho_at(t)

        def actors(cc):
            for i, (ox, oy, s) in enumerate(((170, 700, 0.5), (900, 1350, 0.55), (930, 760, 0.45))):
                others(cc, *drift(t + i * 2, ox, oy, 20, 14, 0.9), s, t, i + 2, a=0.75, face=False, kind=(2, 0, 4)[i])
            bg.bubbles(cc, t, x - 220, y + 20, n=5, seed=4, spread=20, speed=120)
            star(cc, x, y, 2.0, t, ang=a, swim=1.0 if k < 1 else 0.6, happy=0.9)
        toe_scene(c, t, cam, actors)
        sx, sy = cam.screen(x + 30, y - 110)
        tag(c, "Nacho", sx, sy, window(t, q["nacho"].word("Nacho") - 0.2, SUITS - 0.1, 0.25, 0.25), sub="a bacterium")
        label(c, "about 2 thousandths of a millimetre long", CX, TOP_LABEL_Y, window(t, q["nacho"].word("bacterium") - 0.1, R0 + 0.1, 0.3, 0.2), size=38)

    tl.add(s_nacho, N0 - 0.05, R0 + 0.1, transition="cut")

    # ================================================================== M. how she got there: a puddle
    STEP, PUD, BOARD = q["from"].word("step"), q["from"].word("puddle"), q["from"].word("board")
    C0 = q["crowd"].start
    PU = (540, 1330)
    cam_p = keyed_cam([(R0 - 0.1, 1.30, 540, 1240), (PUD, 1.42, 540, 1220), (C0 + 0.2, 1.55, 540, 1130)])
    L_P = (285, 850, 190)

    def s_puddle(c, t, ctx):
        cam = cam_p(t)
        down = ease(prog(t, STEP - 0.35, PUD))
        up = ease(prog(t, PUD + 0.45, BOARD + 0.1))
        py = lerp(760, PU[1] + 6, down * down) - 190 * up
        c.save()
        cam.apply(c)
        paint(c, bg.meadow())
        for rx, ry, col in ((372, 74, "#8a6a45"), (348, 62, "#6f9fb0"), (330, 54, "#9cc9d4")):       # a muddy puddle on the path
            ellipse(c, PU[0], PU[1], rx, ry)
            c.set_source_rgba(*hexc(col))
            c.fill()
        for i in range(5):
            ellipse(c, PU[0] - 190 + 95 * i, PU[1] - 18 + 13 * (i % 3), 44, 4)
            c.set_source_rgba(1, 1, 1, 0.45)
            c.fill()
        r = rng(5)
        for i in range(60):                                  # bits of soil and tiny gold specks in the water
            a, d = r.uniform(0, TAU), math.sqrt(r.random())
            ellipse(c, PU[0] + math.cos(a) * 315 * d + 4 * math.sin(t + i), PU[1] + math.sin(a) * 48 * d, r.uniform(1.6, 3.4), r.uniform(1.3, 2.4))
            c.set_source_rgba(*hexc("#6a4c2e" if i % 3 else "#e8a83a")[:3], 0.8)
            c.fill()
        if t > STEP - 0.4:                                   # his paw comes down
            lx = 560
            c.save()
            c.rectangle(0, 0, 1080, PU[1] + 6)               # the part under the water line is hidden
            if py + 30 > PU[1] + 6:
                c.clip()
            else:
                c.new_path()
            biscuit.draw_step(c, st, lx, py + 30, 1.0)
            for i in range(9):                               # wet, with specks on board
                if t > PUD + 0.4:
                    dx, dy = -108 + 27 * i, -6 - 24 * ((i * 7) % 4)
                    drop(c, lx + dx, py + dy, 5 + i % 3, 0.95)
                    c.arc(lx + dx + 1, py + dy + 1, 2.2, 0, TAU)
                    c.set_source_rgba(*hexc("#e8a83a"))
                    c.fill()
            c.restore()
        s_ = t - PUD                                         # splash
        if 0 < s_ < 1.1:
            rr = rng(77)
            for i in range(22):
                vx, vy = rr.uniform(-420, 420), -rr.uniform(260, 620)
                px, py2 = 560 + vx * s_, PU[1] + vy * s_ + 950 * s_ * s_
                if py2 < PU[1] + 12:
                    drop(c, px, py2, rr.uniform(4, 10), 1 - s_ / 1.1)
            for j in range(3):
                kk = prog(s_, j * 0.14, 0.8 + j * 0.16)
                if 0 < kk < 1:
                    ellipse(c, 560, PU[1], 90 + 240 * kk, 14 + 40 * kk)
                    c.set_source_rgba(1, 1, 1, 0.85 * (1 - kk))
                    c.set_line_width(4)
                    c.stroke()
        c.restore()
        LX, LY, LR = L_P
        la = window(t, R0 + 0.05, C0 + 0.2, 0.4, 0.05)
        ride = ease(prog(t, PUD + 0.2, BOARD - 0.1))
        aim = cam.screen(lerp(440, 560 - 62, ride), lerp(PU[1] - 4, py - 6, ride))

        def inner(cc):
            cc.set_source_rgba(*mix(hexc("#9fd0d8"), hexc("#f1ddc0"), ride))
            cc.paint()
            rr = rng(31)
            for i in range(16):                              # grains of soil, drifting
                x = LX - LR + ((rr.uniform(0, 2 * LR) + t * 22) % (2 * LR))
                y = LY + rr.uniform(-1, 1) * LR
                ellipse(cc, x, y, rr.uniform(8, 22), rr.uniform(6, 15), rr.uniform(0, 3))
                cc.set_source_rgba(*hexc("#8a6440" if i % 2 else "#b08a5c")[:3], 0.75 * (1 - ride))
                cc.fill()
            if ride > 0:                                     # now: hair as thick as tree trunks, in a film of water
                cc.set_line_cap(cairo.LINE_CAP_ROUND)
                for i, dx in enumerate((-150, 150)):
                    for w_, col in ((96, "#b98a52"), (78, "#e6c391"), (26, "#f8e6c4")):
                        cc.move_to(LX + dx - 30, LY - LR - 60)
                        cc.line_to(LX + dx + 30, LY + LR + 60)
                        cc.set_source_rgba(*hexc(col)[:3], ride)
                        cc.set_line_width(w_)
                        cc.stroke()
                ellipse(cc, LX, LY + 8, 170, 130)
                cc.set_source_rgba(*WATER[:3], 0.45 * ride)
                cc.fill()
            jolt = window(t, PUD, PUD + 0.5, 0.05, 0.4)
            star(cc, LX + 12 * math.sin(t * 1.6), LY + 8 + 10 * math.sin(t * 2.2) - 34 * jolt, 1.22, t, ang=0.10 * math.sin(t * 1.4) + 0.7 * jolt * math.sin(t * 20),
                 swim=0.7, happy=0.9)
        lens_on(c, t, L_P, aim, inner, la)
        sparkles(c, LX, LY, t, BOARD, r=235, r0=0.8)

    tl.add(s_puddle, R0 - 0.1, C0 + 0.1, transition="cut")

    # ================================================================== T. the crowd, and what they eat
    E0, A0 = q["eat"].start, q["armpit"].start
    CROWD = q["crowd"].word("crowd")
    FEED, SWEAT2, OIL = q["eat"].word("feed"), q["eat"].word("sweat"), q["eat"].word("oil")
    BEHIND, SMELL = q["eat"].word("behind"), q["eat"].word("smell")
    cam_c = keyed_cam([(C0 - 0.1, 1.45, 540, 1050), (CROWD + 1.0, 1.0, 540, 1130), (E0, 1.0, 540, 1130), (A0 + 0.1, 1.20, 540, 1080)])
    HOMES = [(180, 800), (880, 760), (300, 1340), (680, 1290), (170, 1190), (905, 1060), (540, 770), (560, 1390), (390, 900), (735, 920),
             (745, 1190), (110, 1290), (985, 1130), (380, 730), (700, 730)]
    KINDS = (0, 1, 2, 4, 4, 0, 1, 2, 4, 0, 1, 4, 0, 2, 1)
    YEAST = ((900, 1270, 3.3, -0.35), (125, 985, 2.9, 0.5))   # a yeast cell is bigger than any of the bacteria

    def s_crowd(c, t, ctx):
        cam = cam_c(t)
        fart = ease(prog(t, BEHIND - 0.2, BEHIND + 0.4))
        bite = window(t, FEED - 0.1, BEHIND, 0.2, 0.3)

        def actors(cc):
            r = rng(21)
            for j, (hx, hy, s, a) in enumerate(YEAST):
                k = back_out(prog(t, q["crowd"].word("company") - 0.2 + 0.4 * j, q["crowd"].word("company") + 0.3 + 0.4 * j))
                if k > 0:
                    x, y = drift(t + j * 3, hx, hy, 12, 10, 0.8)
                    others(cc, x, y, s * k, t, 30 + j, kind=3, munch=bite * (0.5 + 0.5 * math.sin(t * 11 + j)))
                    if fart > 0:
                        nacho.draw_whiff(cc, x, y - 80, t + j, fart * 0.85, h=210, w=20, col="#f0d890", off=j, width=13)
            for i, (hx, hy) in enumerate(HOMES):
                t0 = q["crowd"].word("company") - 0.35 + 0.10 * i
                k = back_out(prog(t, t0, t0 + 0.45))
                s = r.uniform(0.78, 1.15)
                if k <= 0:
                    continue
                x, y = drift(t + i * 1.7, hx, hy, 16, 13, 1.0)
                m = bite * (0.5 + 0.5 * math.sin(t * 15 + i * 2))
                others(cc, x, y, s * k, t, i, munch=m, kind=KINDS[i])
                if fart > 0:
                    nacho.draw_whiff(cc, x, y - 30, t + i, fart * 0.85, h=190, w=18, col=("#f0b84a", "#9ac07a", "#e79a86", "#f0d890", "#8fb9c9")[i % 5],
                                     off=i, width=12)
            food = window(t, FEED - 0.6, BEHIND + 0.3, 0.4, 0.4)
            for i in range(26):                              # beads of sweat and golden oil sink through and get eaten
                u = (t * 0.22 + r.random()) % 1.0
                x, y = r.uniform(80, 1000), 470 + 1080 * u
                oil = i % 2
                if food > 0 and (not oil or t > OIL - 0.5):
                    drop(cc, x + 14 * math.sin(t + i), y, (9 if oil else 12) * (1 - 0.6 * u), food, hexc("#f4c54a") if oil else WATER)
            x, y = drift(t, 540, 1060, 18, 12, 1.2)
            if fart > 0:
                nacho.draw_whiff(cc, x, y - 60, t, fart, h=300, w=30, col="#f0b84a", off=0.5, width=20)
            star(cc, x, y, 1.45, t, munch=bite * (0.5 + 0.5 * math.sin(t * 13)), swim=0.5, happy=0.9, ang=0.07 * math.sin(t * 1.5))
        toe_scene(c, t, cam, actors)
        label(c, "bacteria and yeast", CX, TOP_LABEL_Y, window(t, CROWD + 0.5, E0 + 0.3, 0.3, 0.25), size=40)

    tl.add(s_crowd, C0 - 0.1, A0 + 0.1, transition="cut")

    # ================================================================== our armpits
    V0 = q["proved"].start
    OUR = q["armpit"].word("armpits")
    cam_a = keyed_cam([(A0 - 0.1, 1.0, 540, 1130), (V0 + 0.1, 1.14, 540, 1090)])
    PIT = (655, 1010)
    L_AP = (350, 1245, 185)

    def s_armpit(c, t, ctx):
        cam = cam_a(t)
        skin = Palette("#c98d62", "#eab98c", "#94603c", "#4f2e1a")
        shirt = Palette("#5f9ea0", "#97cccb", "#3b7072", "#1f4446")
        c.save()
        cam.apply(c)
        g = cairo.LinearGradient(0, 170, 0, 2090)
        g.add_color_stop_rgba(0, *hexc("#f6e7cf"))
        g.add_color_stop_rgba(1, *hexc("#e7c9a4"))
        c.set_source(g)
        c.paint()
        wave = 26 * math.sin(t * 3.0)
        c.new_path()                                         # neck, then the head, turned a little to the raised arm
        c.move_to(190, 620)
        c.curve_to(180, 760, 120, 800, 20, 830)
        c.line_to(470, 830)
        c.curve_to(400, 780, 372, 720, 372, 600)
        c.close_path()
        c.set_source_rgba(*skin.dark)
        c.fill()
        person.draw_head(c, st, 335, 595, 1.22, t, ang=0.07 + 0.02 * math.sin(t * 1.3), blink=blinking(t, 0.5, 3.0), mouth="smile",
                         look=(0.7, 0.4), glasses=False, skin=skin)

        def arm(cc):                                         # shoulder, chest side and an arm stretched straight up
            cc.move_to(560 + wave, 100)
            cc.curve_to(560, 420, 520, 640, 400, 760)
            cc.curve_to(250, 800, 60, 800, -60, 790)
            cc.line_to(-60, 2200)
            cc.line_to(610, 2200)
            cc.curve_to(590, 1800, 640, 1400, 650, 1120)
            cc.curve_to(652, 1060, 654, 1030, 660, 1000)
            cc.curve_to(770, 860, 812, 520, 806 + wave, 100)
            cc.close_path()
        c.new_path()
        arm(c)
        c.set_source_rgba(*skin.base)
        c.fill()
        st.part(c, arm, skin, 400, 1000, 520, seed=2290)

        def top(cc):
            cc.move_to(-60, 800)
            cc.line_to(250, 790)
            cc.curve_to(330, 900, 400, 1050, 520, 1180)
            cc.curve_to(570, 1230, 620, 1250, 646, 1250)
            cc.curve_to(630, 1500, 596, 1800, 612, 2200)
            cc.line_to(-60, 2200)
            cc.close_path()
        c.new_path()
        top(c)
        c.set_source_rgba(*shirt.base)
        c.fill()
        st.part(c, top, shirt, 250, 1500, 420, seed=2291)
        r = rng(9)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for i in range(34):                                  # a little hair
            x, y = PIT[0] - 50 + r.uniform(-34, 34), PIT[1] + r.uniform(-50, 60)
            c.move_to(x, y)
            c.curve_to(x + r.uniform(-8, 8), y + 12, x + r.uniform(-14, 14), y + 22, x + r.uniform(-20, 20), y + r.uniform(24, 40))
            c.set_source_rgba(*hexc("#4a2a18")[:3], 0.6)
            c.set_line_width(2.6)
            c.stroke()
        for i in range(3):
            nacho.draw_whiff(c, PIT[0] - 66 + 34 * i, PIT[1] + 20 - 10 * i, t + i, 0.9 * ease(prog(t, OUR - 0.5, OUR + 0.2)), h=230, w=28,
                             col=("#b7c46a", "#e0b860", "#b7c46a")[i], off=i * 1.4, width=16)
        c.restore()
        LX, LY, LR = L_AP
        la = window(t, A0 + 0.1, V0 + 0.2, 0.4, 0.01)

        def inner(cc):
            cc.set_source_rgba(*hexc("#e3ab82"))
            cc.paint()
            bg.motes(cc, t, n=20, y0=LY - LR, y1=LY + LR, seed=6, a=0.5)
            for i, (dx, dy, s, kd) in enumerate(((-70, -60, 1.0, 1), (76, -70, 0.9, 2), (-84, 74, 0.95, 4), (66, 66, 1.05, 1), (0, 2, 0.95, 0))):
                others(cc, LX + dx + 6 * math.sin(t * 1.4 + i), LY + dy + 6 * math.sin(t * 1.9 + i * 2), s, t, kd, munch=0.5 + 0.5 * math.sin(t * 12 + i))
        lens_on(c, t, L_AP, cam.screen(PIT[0] - 50, PIT[1] + 10), inner, la)

    tl.add(s_armpit, A0 - 0.1, V0 + 0.1, transition="cut")

    # ================================================================== C. the line-up
    U0, M0 = q["vets"].start, q["molecule"].start
    SUSP, HER = q["vets"].word("suspects"), q["vets"].word("Nacho")
    cam_u = keyed_cam([(V0 - 0.1, 1.0, 540, 1130), (U0, 1.07, 540, 1130), (SUSP, 1.07, 540, 1130), (HER + 0.2, 1.14, 540, 1110), (M0 + 0.1, 1.18, 540, 1110)])
    FLOOR = 1235

    def s_lineup(c, t, ctx):
        cam = cam_u(t)
        c.save()
        cam.apply(c)
        c.set_source_rgba(*hexc("#e9dcc4"))
        c.paint()
        for i in range(9):                                   # the wall with its height lines
            y = FLOOR - 90 * (i + 1)
            c.move_to(-50, y)
            c.line_to(1130, y)
            c.set_source_rgba(*hexc("#b9a27e")[:3], 0.75 if i % 2 else 0.45)
            c.set_line_width(5 if i % 2 else 3)
            c.stroke()
        g = cairo.LinearGradient(0, FLOOR - 30, 0, 2100)
        g.add_color_stop_rgba(0, *hexc("#c9a878"))
        g.add_color_stop_rgba(1, *hexc("#a78556"))
        c.rectangle(-50, FLOOR - 30, 1200, 1300)
        c.set_source(g)
        c.fill()
        step = ease(prog(t, HER - 0.15, HER + 0.35))
        for i, x in enumerate((160, 305, 800)):              # everyone looks innocent
            bob = 6 * abs(math.sin(t * 2.4 + i * 1.3))
            kd = (0, 1, 3)[i]
            st.shadow(c, x + 12, FLOOR + 4, 70, 12)
            others(c, x, FLOOR - (72 if kd < 3 else 106) - bob, (1.0, 1.05, 2.5)[i], t, kd, a=1 - 0.78 * step)
        nx, ny, ns = 540, lerp(FLOOR - 50, FLOOR + 30, step), lerp(0.98, 1.75, step)
        st.shadow(c, nx, ny + 62 * ns, 110 * ns, 14)
        star(c, nx, ny - 6 * abs(math.sin(t * 2.4 + 0.6)), ns, t, swim=0.15, tail=step > 0.6, ang=-0.05 * step, happy=0.9 if step > 0.5 else 0.4,
             look=(0.8 * math.sin(t * 2.2) * (1 - step), 0))
        c.restore()
        fl = prog(t, SUSP, SUSP + 0.45)                      # the photo flash
        if 0 < fl < 1:
            c.set_source_rgba(1, 1, 1, 0.5 * (1 - fl) ** 2)
            c.paint()
        for i, x in enumerate((160, 320, 800, 540)):         # over every head, hers too: not settled
            sx, sy = cam.screen(x, FLOOR - 190 - 65 * (i == 2))
            a = window(t, q["proved"].word("which") - 0.1 + 0.09 * i, SUSP + 0.1, 0.25, 0.25)
            if a > 0:
                tx.center(c, "?", sx, sy + 8 * math.sin(t * 3 + i), 84, hexc("#b5652e"), alpha=a, bold=True)
        label(c, "no published study found yet", CX, TOP_LABEL_Y, window(t, q["proved"].word("proved") + 0.1, U0 + 0.5, 0.3, 0.25), size=40)
        sx, sy = cam.screen(nx, ny - 60 * ns)
        tag(c, "a suspect, not proved", sx, sy - 8, window(t, HER + 0.1, M0 + 0.1, 0.25, 0.05), size=38)

    tl.add(s_lineup, V0 - 0.1, M0 + 0.05, transition="cut")

    # ------------------------------------------------------------------ C. the molecule
    O0 = q["normal"].start
    MOL, ALSO, CH = q["molecule"].word("molecule"), q["molecule"].word("also"), q["molecule"].word("chips")
    cam_x = keyed_cam([(M0 - 0.1, 1.0, 540, 1130), (O0 + 0.1, 1.16, 540, 1100)])

    def s_molecule(c, t, ctx):
        cam = cam_x(t)
        c.save()
        cam.apply(c)
        g = cairo.RadialGradient(540, 980, 60, 540, 1100, 1150)
        g.add_color_stop_rgba(0, *hexc("#fdf0d2"))
        g.add_color_stop_rgba(1, *hexc("#e5bd84"))
        c.set_source(g)
        c.paint()
        x, y = drift(t, 540, 700, 10, 8, 1.1)
        star(c, x, y, 1.45, t, pal=RELATIVE, swim=0.5, happy=0.9, seed=2270)
        dk = ease(prog(t, ALSO - 0.6, ALSO + 0.1))
        bowl(c, st, 540, 1262 + 950 * (1 - dk), 1.0, t, lift=abs(math.sin(t * 2)) * 0.6 if t > CH else 0)
        r = rng(3)
        for i in range(5):                                   # she lets them go one by one
            t0 = MOL - 0.35 + i * 0.16
            k = ease(prog(t, t0, t0 + 0.9))
            ex, ey = 190 + 175 * i, 905 + 20 * math.sin(i * 2.1)
            if k > 0:
                molecule(c, lerp(x - 60, ex, k) + 8 * math.sin(t * 1.5 + i), lerp(y + 40, ey, k) + 8 * math.sin(t * 1.9 + i * 2), 0.64 * k,
                         ang=0.5 * math.sin(t * 0.8 + i * 1.7))
            t1 = ALSO + 0.15 + i * 0.12                      # and the same ones rise from the chips
            k = ease(prog(t, t1, t1 + 0.8))
            if k > 0:
                ex, ey = 190 + 175 * i, 1070 + 18 * math.sin(i * 1.3)
                molecule(c, lerp(540 + 40 * (i - 2), ex, k) + 8 * math.sin(t * 1.3 + i), lerp(1200, ey, k) + 8 * math.sin(t * 1.7 + i), 0.64 * k,
                         ang=0.5 * math.sin(t * 0.9 + i * 2.3))
        c.restore()
        sx, sy = cam.screen(x, y - 70)
        tag(c, "a relative of Nacho", sx, sy, window(t, M0 + 0.1, O0 + 0.1, 0.25, 0.05), size=38)

    tl.add(s_molecule, M0 - 0.05, O0 + 0.1, transition="cut")

    # ================================================================== R. Biscuit's room
    T0, Z0 = q["vet"].start, q["end"].start
    RX, RY, RS = 435, 1440, 1.28
    cam_r = keyed_cam([(O0 - 0.1, 1.10, 560, 1180), (T0 + 0.1, 1.30, 600, 1230)])

    def s_room(c, t, ctx):
        cam = cam_r(t)
        c.save()
        cam.apply(c)
        paint(c, bg.room())
        for i in range(3):                                   # behind him: the smell never crosses his face
            nacho.draw_whiff(c, RX + (290 + 42 * i) * RS, RY - 40, t + i * 0.7, 0.75, h=190, w=18, col="#f0b84a", off=i * 1.7, width=11)
        dog(c, RX, RY, RS, t, happy=1.0, tongue=0.0, wag=1.0)
        c.restore()

    tl.add(s_room, O0 - 0.1, T0 + 0.05, transition="cut")

    RED = q["vet"].word("red")
    cam_v = keyed_cam([(T0 - 0.1, 1.06, 540, 1130), (RED, 1.30, 540, 1080), (q["vet"].word("time") - 0.3, 1.30, 540, 1080),
                       (q["vet"].word("time") + 0.4, 1.22, 620, 1080), (Z0 + 0.1, 1.28, 620, 1080)])

    def s_vet(c, t, ctx):
        cam = cam_v(t)
        sore = ease(prog(t, q["vet"].word("skin") - 0.2, RED + 0.4))
        strong = ease(prog(t, q["vet"].word("strong") - 0.5, q["vet"].word("strong") + 0.2))
        c.save()
        cam.apply(c)
        paint(c, bg.bokeh())
        here = ease(prog(t, q["vet"].word("time") - 0.15, q["vet"].word("time") + 0.5))
        if here > 0.001:                                       # the vet leans in to have a look
            vy = lerp(2500, 690, here)
            person.draw_body(c, st, 835, vy, 1.0)
            person.draw_head(c, st, 835, vy, 1.0, t, ang=-0.10, blink=blinking(t, 0.6, 2.7), look=(-0.8, 0.5))
        throb = 0.5 + 0.5 * math.sin(t * 5)
        paw(c, t, 0.75, sore=sore * (0.85 + 0.15 * throb), ang=0.02 * math.sin(t * 1.4) + 0.012 * sore * math.sin(t * 17))
        whiffs(c, t * lerp(1, 1.6, strong), 0.5 + 0.5 * strong, col="#8f6a2a" if strong > 0.5 else "#f0b84a", h=lerp(240, 320, strong))
        c.restore()
        label(c, "also: limping, or a lot of licking", CX, TOP_LABEL_Y, window(t, q["vet"].word("skin") - 0.1, q["vet"].word("time") - 0.1, 0.3, 0.2), size=40)

    tl.add(s_vet, T0 - 0.05, Z0 + 0.05, transition="cut")

    Y1 = q["end"].end + 1.0
    COMP = q["end"].word("complaints")
    cam_z = keyed_cam([(Z0 - 0.1, 1.15, 560, 1200), (Y1 + 0.1, 1.34, 650, 1280)])
    ZX = 370

    def s_back(c, t, ctx):
        cam = cam_z(t)
        c.save()
        cam.apply(c)
        paint(c, bg.room())
        low = ease(prog(t, Z0 - 0.1, COMP - 0.2))            # chin down on his paws, a deep sniff
        for i in range(3):                                   # behind him, up from his toes: never across his face
            nacho.draw_whiff(c, ZX + (300 + 40 * i) * RS, RY - 34, t + i * 0.7, 0.7 * (1 - 0.6 * low), h=150, w=16, col="#f0b84a", off=i * 1.7, width=10)
        dog(c, ZX, RY, RS, t, head=lerp(1, 0.28, low), happy=1.0, wag=0.9, eyes=0.0 if t > COMP + 0.1 else (0.0 if blinking(t, 0.3, 3.2) else 1.0))
        c.restore()
        nx, ny = cam.screen(*biscuit.nose_world(ZX, RY, RS, 0.28))
        sparkles(c, nx, ny, t, COMP, r=200, n=9, r0=0.4)

    tl.add(s_back, Z0 - 0.05, Y1 + 0.2, transition="cut")

    # ================================================================== end card
    def s_end(c, t, ctx):
        card(c)
        ta = ease(prog(t, Y1 + 0.1, Y1 + 0.5))
        star(c, 600 + 14 * math.sin(t * 1.1), 560 + 10 * math.sin(t * 1.7), 2.1, t, swim=0.6, happy=0.9)
        nacho.draw_chip(c, st, 240, 690, 1.4, -0.3 + 0.1 * math.sin(t))
        nacho.draw_chip(c, st, 850, 420, 1.4, 0.4 + 0.1 * math.sin(t * 1.2))
        sub = hexc("#8a5a3a")
        tx.center(c, "Pseudomonas", CX, 850, 62, INK, alpha=ta, italic=True)
        tx.center(c, "a large group of bacteria", CX, 908, 38, sub, alpha=ta * 0.9, italic=True)
        tx.center(c, "common in soil and water, also found on dogs", CX, 970, 34, sub, alpha=ta * 0.9, italic=True)
        brand_plate(c, CX, 1160, ease(prog(t, Y1 + 0.2, Y1 + 0.7)))
        c.restore()

    tl.add(s_end, Y1, DUR + 0.1, transition="cut")

    # ================================================================== audio
    moods = [(0.0, "playful"), (q["tiny"].start, "mystery"), (B0, "cozy"), (S0, "curious"), (N0, "playful"), (R0, "curious"), (C0, "playful"),
             (E0, "curious"), (A0, "playful"), (V0, "mystery"), (M0, "wonder"), (O0, "cozy"), (T0, "quiet"), (Z0, "finale")]
    make_audio = episode_audio(DUR, Q, SCRIPT, SFX, track, moods)
    return tl, ctx, make_audio, Q


LOOK = ["teaser", "corn_chips", "tiny", "biscuit", "panting", "pads", "collects", "warm", "nacho", "suits", "puddle", "board", "crowd",
        "eat", "smell", "armpit", "proved", "suspects", "nacho_suspect", "molecule", "chips", "normal", "red", "end", "end_card"]


def look_times(Q):
    q = Q
    return dict(zip(LOOK, [
        0.0, q["hook"].end, q["tiny"].end, q["biscuit"].end, q["sweat"].word("panting") + 0.3, q["sweat"].end, q["gap"].word("toes") + 0.2,
        q["gap"].end, q["nacho"].word("bacterium") + 0.2, q["nacho"].end, q["from"].word("puddle") + 0.12, q["from"].end, q["crowd"].end,
        q["eat"].word("oil"), q["eat"].end, q["armpit"].end + 0.2, q["proved"].end, q["vets"].word("suspects") + 0.3, q["vets"].end,
        q["molecule"].word("molecule") + 0.5, q["molecule"].end + 0.4, q["normal"].end, q["vet"].word("sore") + 0.4, q["end"].end,
        q["end"].end + 3.0]))


def key_times(Q):
    return list(look_times(Q).values())


def main():
    """`python -m episodes.<pkg>.episode stills|look|render|captions|check` — same as `python -m engine.ep <cmd> <ep>`."""
    from engine.ep import episode_main
    episode_main(__file__)


if __name__ == "__main__":
    main()
