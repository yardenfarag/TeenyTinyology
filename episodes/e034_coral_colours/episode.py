"""Episode 034 — Sherbet and Butter: why coral reefs are so colourful.

Settings (scenery.py unless noted):
  R  the whole reef from the side, every coral in two states (colour / bleached)
  H  Sherbet on the crest of her branch, close up (mound + sherbet.draw, or sherbet.draw_cut for the stone under her skin)
  M  a cut through her skin (tissue): sea, her clear outer layer with her pink, the inner layer with one alga in each cell
  S  the Great Barrier Reef from above (orbit); C  parchment cards
One colour, one meaning: golden brown = algae, pink and purple = Sherbet's own pigment, white = bare stone.
The scientific names are on the end card only.
Run:
    .venv/Scripts/python -m engine.ep look e034
"""
import math
import os

import cairo

from characters import butter, sherbet
from engine import backgrounds as bg
from engine import style as styles
from engine import text as tx
from engine.core import TAU, back_out, clamp, ease, hexc, lerp, prog, rng, rounded_rect, window
from engine.kit import brand_plate, card, episode_audio, framed, lens, paint
from engine.scene import Timeline, label, sparkles, tag
from engine.voice import narrate
from episodes.e034_coral_colours import scenery
from episodes.e034_coral_colours.script import SCRIPT, SFX

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = "034-why-coral-reefs-are-colourful"
INK = hexc("#3a2a1a")
SUB = hexc("#8a5a3a")
CX = 540
TOP = 530                                    # labels near the top (screen y 360)
HX, HY, HS = 540, 1085, 1.42                 # Sherbet in her close view


def lid(t, off=0.0, every=3.3):
    return (t + off) % every < 0.13


def build(style_name):
    st = styles.get(style_name)
    TEASER = 0.9
    track, Q, caps, end = narrate(SCRIPT, os.path.join(HERE, "voice_cache"), t0=TEASER + 0.15)
    q = Q
    Y1 = q["end"].end + 1.0
    DUR = Y1 + 4.2
    tl = Timeline(DUR, captions=caps)
    ctx = {"style": st, "vignette": bg.vignette(), "watermark": True, "fade_in": 0.0}
    REEF = scenery.Reef()

    # ------------------------------------------------------------------ R. the reef
    def reef(c, t, white=0.0, warm=0.0, fish=1.0, scroll=0.0, grow=None, front=None):
        paint(c, scenery.water(t, warm))
        if fish > 0.01:
            scenery.school(c, t % 60, 60, 720, 20, 0.44, "chromis", (230, 90), 30, 3, 0.30, a=fish)
        REEF.draw(c, t, white, scroll, grow=grow)
        if fish > 0.01:
            scenery.school(c, t % 60, 830, 1050, 9, 0.62, "lemon", (150, 62), 16, 5, 0.10, a=fish, flip=True)
            scenery.school(c, t % 60, 180, 1150, 4, 0.80, "stripe", (90, 50), 12, 8, 0.05, a=fish)
        if front:
            front(c)
        scenery.shafts(c, t)
        scenery.bits(c, t, 34, a=0.35)

    def wave(t, t0, spread=1.3, dur=1.5, back=False):
        """White spreading over the reef from the middle (or colour coming back): f(x, y) -> 0..1."""
        def f(x, y):
            d = min(1.0, math.hypot(x - 540, (y - 1400) * 0.8) / 820)
            k = ease(prog(t, t0 + d * spread, t0 + d * spread + dur))
            return 1 - k if back else k
        return f

    # ------------------------------------------------------------------ H. Sherbet close up
    ROUND = [(560, 1015, 0.56, 1), (300, 1035, 0.62, 2), (800, 1045, 0.60, 3), (95, 1130, 0.80, 4), (985, 1140, 0.82, 5), (215, 1330, 1.10, 6), (880, 1335, 1.12, 7),
             (30, 1600, 1.4, 8), (545, 1640, 1.45, 9), (1060, 1620, 1.4, 10)]

    def crest(c, t, algae=1.0, pigment=1.0, hungry=0.0, warm=0.0, sun=1.0, open_=1.0, cut=0.0, front=None, bgwhite=None, **kw):
        """Sherbet among her neighbours; algae and pigment may be f(distance from her, 0..1). cut 0..1 = the front of her and of her cup taken away; front(c) is drawn between her and the front row."""
        fa = algae if callable(algae) else (lambda d, v=algae: v)
        fp = pigment if callable(pigment) else (lambda d, v=pigment: v)
        algae, pigment = fa(0.0), fp(0.0)

        def share(x, y):
            d = min(1.0, math.hypot(x - HX, y - HY) / 780)
            return dict(algae=fa(d), pigment=fp(d))
        scenery.close(c, t, white=(1 - max(fa(1.0), 0)) if bgwhite is None else bgwhite, warm=warm, sun=sun)
        for x, y, s, i in ROUND[:3]:
            sherbet.draw_neighbour(c, x, y, s, t=t * 0.9 + i, hungry=hungry, seed=i, open_=0.9, cup=True, **share(x, y))
        scenery.mound(c, t, fa(0.5), fp(0.5))
        for x, y, s, i in ROUND[3:7]:
            if cut < 0.5 or i < 6:
                sherbet.draw_neighbour(c, x, y, s, t=t * 0.9 + i * 1.3, hungry=hungry, seed=i, open_=0.92, **share(x, y))
        pose = dict(t=t, open_=open_, hungry=hungry, blink=lid(t, 1.1), look=(0.2 * math.sin(t * 0.7), 0.12 * math.sin(t * 0.9)))
        cells = kw.pop("cells", None)
        pose.update(kw)
        if cut < 0.999:
            sherbet.draw(c, st, HX, HY, HS, algae=algae, pigment=pigment, foot=False, **pose)
        if cut > 0.001:
            c.push_group()
            sherbet.draw_cut(c, st, HX, HY, HS, algae=algae, pigment=pigment, cells=cells, **pose)
            c.pop_group_to_source()
            c.paint_with_alpha(clamp(cut))
        if front:
            front(c)
        for x, y, s, i in ROUND[7:]:
            if cut < 0.5:
                sherbet.draw_neighbour(c, x, y, s, t=t * 0.9 + i * 1.3, hungry=hungry, seed=i, **share(x, y))
        scenery.bits(c, t, 30, a=0.45, seed=15)

    def where(name, t, **kw):
        return sherbet.to_world(name, HX, HY, HS, t=t, **kw)

    CELLS = sherbet.cut_cells(HX, HY, HS)

    # ------------------------------------------------------------------ M. inside her skin
    def alga(c, i, x, y, t, light=0.0, stress=0.0, r=118, **kw):
        if i == 0:
            kw.setdefault("blink", lid(t, 1.6))
            butter.draw(c, st, x + 5 * math.sin(t * 1.1), y + 9 * math.sin(t * 1.9), r / 100, 0.05 * math.sin(t * 1.3), phase=t, light=light, stress=stress, bubble=1.0, **kw)
        else:
            butter.draw_plain(c, x + 6 * math.sin(t * 1.2 + 2 * i), y + 10 * math.sin(t * 1.8 + i), r * 0.94, seed=i + 5, ang=0.35 * math.sin(t * 0.7 + i), light=light * 0.9, stress=stress, phase=t + i)

    # ================================================================== R. hook: the whole reef loses its colour
    F0 = q["sherbet"].start - 0.36
    GO = q["hook"].word("missing") - 0.15

    def s_hook(c, t, ctx):
        c.save()
        framed(1.0 + 0.10 * ease(prog(t, 0, F0)), 540, 1250, 540, 1180).apply(c)
        reef(c, t, wave(t, GO, 1.35, 1.75))
        c.restore()
        label(c, "Why coral reefs are so colourful", CX, TOP, 1 - ease(prog(t, 1.9, 2.2)), size=52)       # the thumbnail

    tl.add(s_hook, 0.0, F0 + 0.05)

    # ================================================================== R > branch > H. down to one animal
    NAME = q["sherbet"].word("Sherbet")
    C0 = q["sherbet"].word("about") - 0.22
    Z1, Z2 = F0 + 0.62, NAME - 0.12              # reef to branch, branch to Sherbet

    def zoom_reef(c, t, k, z1=5.2, white=0.0, z0=1.0, sy0=1050.0):
        z = math.exp(lerp(math.log(z0), math.log(z1), k))
        c.save()
        framed(z, lerp(540, 590, min(1, k * 1.5)), lerp(1250, 1175, min(1, k * 1.5)), 540, lerp(sy0, 1050, min(1, k * 1.5))).apply(c)
        reef(c, t, white)
        c.restore()

    def branch(c, t, z, a=1.0):
        """Looking along a few fingers of her coral, blue water behind."""
        c.push_group()
        scenery.close(c, t)
        c.translate(540, 1000)
        c.scale(z, z)
        c.translate(-540, -1000)
        for x, y, s, sd, an, pk in ((270, 2190, 1.40, 3, -0.10, 0.9), (840, 2200, 1.42, 4, 0.10, 0.9), (70, 2230, 1.40, 5, -0.16, 1), (1030, 2240, 1.40, 6, 0.16, 1), (540, 2200, 2.0, 1, 0.0, 1)):
            sherbet.draw_branch(c, x, y, s, t=t, ang=an, pigment=pk, seed=sd, open_=0.8)
        c.pop_group_to_source()
        c.paint_with_alpha(a)

    def s_meet(c, t, ctx):
        if t < Z1 + 0.3:
            zoom_reef(c, t, ease(prog(t, F0, Z1 + 0.3)), white=1 - ease(prog(t, F0, F0 + 0.45)), z0=1.10, sy0=1180.0)
        if Z1 < t < Z2 + 0.3:
            k = prog(t, Z1, Z2 + 0.3)
            branch(c, t, lerp(0.95, 2.6, k * k), ease(prog(t, Z1, Z1 + 0.26)))
        if t > Z2:
            c.push_group()
            c.save()
            z = lerp(1.0, 1.08, 1 - (1 - prog(t, Z2, Z2 + 0.7)) ** 3) + 0.05 * prog(t, Z2 + 0.3, C0)      # never under 1: its edges would show
            c.translate(HX, HY)
            c.scale(z, z)
            c.translate(-HX, -HY)
            crest(c, t, happy=1.0)
            c.restore()
            c.pop_group_to_source()
            c.paint_with_alpha(ease(prog(t, Z2, Z2 + 0.26)))
        tag(c, "Sherbet", CX, 712, window(t, NAME + 0.12, C0 + 0.2, 0.25, 0.1), size=56, sub="one polyp of a branching coral")

    tl.add(s_meet, F0, C0 + 0.05, transition="cut")

    # ================================================================== C. beside a grain of rice
    P0 = q["cup"].start - 0.12
    WIDE, RICE = q["sherbet"].word("wide"), q["sherbet"].word("rice")
    RW = 320                                      # width of the grain = width of her open ring of tentacles

    def s_rice(c, t, ctx):
        card(c)
        z = lerp(0.95, 1.04, ease(prog(t, C0, P0)))
        c.save()
        c.translate(540, 760)
        c.scale(z, z)
        c.translate(-540, -760)
        s = RW / 392
        XA, XB = lerp(540, 315, ease(prog(t, WIDE - 0.1, WIDE + 0.55))), 765
        sherbet.draw(c, st, XA - 6, 800 + 6 * math.sin(t * 2.4), s, t=t * 1.8, sway=1.2, happy=0.9, blink=lid(t, 0.9), look=(0.9 * ease(prog(t, RICE - 0.7, RICE - 0.3)), 0.0))
        k = prog(t, RICE - 0.75, RICE - 0.10)
        if k > 0:
            e = back_out(k, 1.1)
            scenery.rice(c, XB, lerp(-520, 722, e), RW, 0.10 * (1 - e), ratio=2.65)
        a = ease(prog(t, C0 + 0.10, C0 + 0.35))
        m = ease(prog(t, RICE - 0.25, RICE + 0.20))

        def bracket(x, al):
            if al <= 0:
                return
            c.set_source_rgba(*hexc("#8a5a3a")[:3], 0.9 * al)
            c.set_line_width(6)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            for sx in (-1, 1):
                c.move_to(x + sx * RW / 2, 1150)
                c.line_to(x + sx * RW / 2, 1190)
            c.move_to(x - RW / 2, 1170)
            c.line_to(x + RW / 2, 1170)
            c.stroke()
        bracket(XA, a)
        if m > 0.01:                               # the same measure, slid across to the rice
            bracket(lerp(XA, XB, m), 1.0)
        c.restore()
        c.restore()
        label(c, "about 2 mm across", CX, 170 + 1268, ease(prog(t, C0 + 0.15, C0 + 0.35)), size=46)

    tl.add(s_rice, C0, P0 + 0.05, transition="cut")

    # ================================================================== H. mouth, tentacles, cup
    J0 = q["joined"].start - 0.28
    MOUTH, RING, CUP, SHE = q["cup"].word("mouth"), q["cup"].word("ring"), q["cup"].word("cup"), q["cup"].word("makes")

    def s_cup(c, t, ctx):
        op = lerp(0.34, 1.0, back_out(prog(t, RING - 0.05, RING + 0.75), 1.2))
        m = window(t, MOUTH - 0.08, MOUTH + 0.62, 0.16, 0.2)
        cut = ease(prog(t, CUP - 0.30, CUP + 0.10))
        z = lerp(1.22, 1.0, ease(prog(t, RING - 0.2, RING + 0.8))) + 0.26 * ease(prog(t, CUP - 0.95, CUP - 0.10))
        fy = lerp(985, 1085, ease(prog(t, CUP - 0.95, CUP - 0.10)))
        r = rng(12)

        def stone(cc):                             # new white stone settling out of her skin onto the cup
            if t < SHE - 0.1:
                return
            for i in range(46):
                t0 = SHE - 0.1 + 0.9 * r.random()
                px, py, _ = CELLS[int(r.random() * len(CELLS))]
                dx = r.uniform(-9, 9)
                k = prog(t, t0, t0 + 0.7)
                if 0 < k < 1:
                    out = 1 if px > HX else -1
                    scenery.rad(cc, px + dx + 18 * out * k, py + 26 * k, 10, [(0, "#ffffff", 1 - k * k), (0.5, "#ffffff", 0.8 * (1 - k)), (1, "#ffffff", 0)])
        c.save()
        framed(z, 540, fy, 540, 1065).apply(c)
        crest(c, t, open_=op, mouth=m, cut=cut, front=stone, happy=0.9, cells=lambda *a: None)
        c.restore()
        label(c, "made of the same stuff as seashells", CX, TOP - 15, window(t, CUP + 0.30, J0 + 0.2, 0.25, 0.1), size=46)

    tl.add(s_cup, P0, J0 + 0.05, transition="cut")

    # ================================================================== H > branch > R. thousands, one coral
    E0 = q["clear"].start - 0.22
    ONE = q["joined"].word("one")
    JW = q["joined"].word("joined")
    G1, G2 = JW + 0.15, q["joined"].word("make") - 0.25

    def s_joined(c, t, ctx):
        if t > G2:
            zoom_reef(c, t, lerp(1.0, 0.36, ease(prog(t, G2, ONE + 0.25))) - 0.03 * prog(t, ONE, E0))
            tag(c, "one coral", CX, 995, window(t, ONE - 0.22, E0 + 0.2, 0.25, 0.1), size=50)
        if G1 < t < G2 + 0.35:
            branch(c, t, lerp(1.9, 0.95, ease(prog(t, G1, G2 + 0.35))), 1 - ease(prog(t, G2, G2 + 0.35)))
        if t < G1 + 0.35:
            k = ease(prog(t, J0 - 0.15, G1 + 0.35))
            s = math.exp(lerp(math.log(1.42), math.log(0.46), k))
            c.push_group()
            sherbet.draw_patch(c, st, 540, lerp(1085, 1020, k), s, t=t, w=2600, h=5600, her=dict(happy=1.0, blink=lid(t, 0.4)), share=ease(prog(t, JW - 0.4, JW)))
            c.pop_group_to_source()
            c.paint_with_alpha(1 - ease(prog(t, G1, G1 + 0.35)))

    tl.add(s_joined, J0, E0 + 0.05, transition="cut")

    # ================================================================== H. almost see-through
    B0 = q["butter"].start - 0.20
    SEE = q["clear"].word("almost")

    def s_clear(c, t, ctx):
        k = ease(prog(t, SEE - 0.35, SEE + 0.65))
        c.save()
        framed(1.0 + 0.16 * ease(prog(t, E0, B0)), 540, 1040, 540, 1040).apply(c)
        crest(c, t, algae=1 - k, pigment=1 - k, bgwhite=0.0, happy=0.7, sun=1.0 + 0.5 * k)
        c.restore()
        label(c, "with all her colour taken away", CX, TOP, window(t, E0 + 0.35, B0 + 0.2, 0.25, 0.1), size=46)

    tl.add(s_clear, E0, B0 + 0.05, transition="cut")

    # ================================================================== M. Butter, then out again to see where she is
    M0 = q["million"].start - 0.22
    BN = q["butter"].word("Butter")
    OUT0, OUT1 = q["butter"].word("algae") - 0.05, q["butter"].word("inside") + 0.02
    hx, hy, hr = min(CELLS, key=lambda p: math.hypot(p[0] - (HX + 250), p[1] - (HY + 190)))

    def s_butter(c, t, ctx):
        k = ease(prog(t, OUT0, OUT1))
        if k > 0:                                 # the whole of Sherbet, from very close to far
            u = prog(k, 0.30, 1.0)
            z = math.exp(lerp(math.log(9.0), 0.0, u))
            f = u ** 0.35
            z *= 1.22
            hx2, hy2 = 540 + (hx - 540) * 1.22, 1050 + (hy - 1085) * 1.22
            c.save()
            c.translate(lerp(540, hx2, f), lerp(1090, hy2, f))
            c.scale(z, z)
            c.translate(-hx, -hy)
            crest(c, t, cut=1.0, happy=1.0)
            c.restore()
        if k < 0.46:
            z = math.exp(lerp(math.log(1.18), math.log(0.16), prog(k, 0, 0.62))) * lerp(1.0, 1.06, prog(t, B0, OUT0))
            c.push_group()
            c.save()
            bx, by = scenery.CELL(0)
            c.translate(540, 1090)
            c.rotate(0.50 * ease(prog(k, 0.10, 0.40)))          # turned to the slope of her skin
            c.scale(z, z)
            c.translate(-bx, -by)
            scenery.tissue(c, t, pink=1.0, sun=0.8, shade=0.4, algae=lambda cc, i, x, y: alga(cc, i, x, y, t, light=0.35, look=(0.15 * math.sin(t), 0.1), happy=1.0))
            c.restore()
            c.pop_group_to_source()
            if z < 1:                              # its edge melts into the body as it shrinks
                g = cairo.RadialGradient(540, 1090, 0, 540, 1090, 640 * z)
                g.add_color_stop_rgba(0.45, 0, 0, 0, 1 - prog(k, 0.30, 0.46))
                g.add_color_stop_rgba(1, 0, 0, 0, 0)
                c.mask(g)
            else:
                c.paint()
        tag(c, "Butter", CX, 948, window(t, BN + 0.02, OUT0 + 0.1, 0.25, 0.2), size=58, sub="a coral alga, 0.01 mm wide")
        label(c, "algae drawn larger than life", CX, TOP - 20, ease(prog(k, 0.84, 0.97)), size=46)
        if k > 0.93:
            f = prog(k, 0.30, 1.0) ** 0.35
            hx2, hy2 = lerp(540, 540 + (hx - 540) * 1.22, f), lerp(1090, 1050 + (hy - 1085) * 1.22, f)
            p = ease(prog(k, 0.93, 1.0))
            c.new_path()
            c.arc(hx2, hy2, 27 + 5 * math.sin(t * 5), 0, TAU)
            c.set_source_rgba(*hexc("#fff6d8")[:3], 0.95 * p)
            c.set_line_width(6)
            c.stroke()
            tag(c, "Butter", hx2, hy2 - 34, p, size=38)

    tl.add(s_butter, B0, M0 + 0.05, transition="cut")

    # ================================================================== C. over a million
    S0 = q["sugar"].start - 0.20
    MIL, NAIL, SIZE = q["million"].word("million"), q["million"].word("thumbnail"), q["million"].word("size")
    PATCH = q["million"].word("patch")
    COLS, ROWS = 70, 20

    def s_million(c, t, ctx):
        card(c)
        z = lerp(0.955, 1.015, prog(t, M0, S0))
        c.translate(540, 700)
        c.scale(z, z)
        c.translate(-540, -700)
        ts = 1.28
        XA, XB, Y = 334, 800, 270
        nw, nh = 160 * ts, 206 * ts
        kk = ease(prog(t, SIZE - 0.35, SIZE + 0.15))
        c.save()                                   # a patch of coral cut to the size of the nail
        c.translate(lerp(540, XB, kk), Y + 24 * ts + nh / 2 + 4 * math.sin(t * 1.1))
        pop = back_out(prog(t, M0 - 0.1, M0 + 0.35), 1.3) * lerp(1.25, 1, kk)
        c.scale(pop, pop)
        c.rotate(0.05 * math.sin(t * 1.7) * (1 - ease(prog(t, SIZE - 0.3, SIZE + 0.2))))
        for gr, al in ((16, 0.10), (9, 0.14)):
            rounded_rect(c, -nw / 2 - gr / 2, -nh / 2 - gr / 2 + 9, nw + gr, nh + gr, 74)
            c.set_source_rgba(0.25, 0.15, 0.05, al)
            c.fill()
        rounded_rect(c, -nw / 2, -nh / 2, nw, nh, 70)
        c.save()
        c.clip()
        sherbet.draw_patch(c, None, 0, 0, 0.165, t=t * 1.8, sway=1.6, w=1300, h=1700, face=False)
        c.restore()
        rounded_rect(c, -nw / 2, -nh / 2, nw, nh, 70)
        c.set_source_rgba(*hexc("#6d3c28")[:3], 0.7)
        c.set_line_width(4)
        c.stroke()
        c.restore()
        if kk > 0:
            c.save()
            c.rectangle(0, 0, 1080, 870)
            c.clip()
            scenery.thumb(c, st, XA, lerp(1000, Y, back_out(kk, 0.8)), ts)
            c.restore()
        a = ease(prog(t, NAIL - 0.2, NAIL + 0.1))     # the same height, shown with two dashed lines
        if a > 0:
            c.set_source_rgba(*hexc("#8a5a3a")[:3], 0.8 * a)
            c.set_line_width(5)
            c.set_dash([14, 12])
            for yy in (Y + 24 * ts, Y + 24 * ts + nh):
                c.move_to(XA + nw / 2 + 12, yy)
                c.line_to(XA + nw / 2 + 12 + (XB - XA - nw - 24) * a, yy)
            c.stroke()
            c.set_dash([])
        n = int(COLS * ROWS * ease(prog(t, MIL - 0.35, PATCH + 0.2)))
        rounded_rect(c, 540 - 462, 862, 924, 290, 30)
        c.set_source_rgba(*hexc("#fffaf0")[:3], 0.92 * ease(prog(t, M0, M0 + 0.3)))
        c.fill()
        for j in range(n):
            x, y = 540 + (j % COLS - (COLS - 1) / 2) * 12.9, 876 + (j // COLS + 0.5) * 13.1
            glow = math.exp(-((x + 0.8 * y - 1000 - 900 * ((t - MIL) % 1.7 - 0.5)) / 90) ** 2)       # a band of light runs over them
            butter.draw_plain(c, x, y - 3 * glow, 5.8 + 1.0 * glow, seed=j, light=0.2 + 0.8 * glow)
        c.restore()
        label(c, "about 1,400,000 algae (1 dot = 1,000)", CX, 170 + 1218, ease(prog(t, MIL + 0.1, MIL + 0.35)), size=40)

    tl.add(s_million, M0, S0 + 0.05, transition="cut")

    # ================================================================== M. sunlight into sugar
    D0 = q["sugar"].word("and") - 0.14
    SUN, SUG = q["sugar"].word("sunlight"), q["sugar"].word("sugar")

    def drops(c, t, t0, n=26, seed=3):
        """Sugar leaving the algae and sinking out of the cells into Sherbet's middle."""
        r = rng(seed)
        for i in range(n):
            cell = (-2, -1, 1, 2, -1, 1, 0)[int(r.random() * 7)]
            b = t0 + r.uniform(0.0, 1.5)
            k = prog(t, b, b + 1.25)
            an = r.uniform(0.15, 0.85) * math.pi
            x, y = scenery.CELL(cell)
            if 0 < k < 1:
                d = 104 + 60 * ease(min(1, k * 3)) + 250 * k * k
                butter.draw_sugar(c, x + math.cos(an) * min(d, 190) * 0.9 + 6 * math.sin(t * 3 + i), y + 60 + max(0, math.sin(an)) * d, 13 * back_out(min(1, k * 5), 1.2), 1 - prog(k, 0.85, 1.0))

    def s_sugar(c, t, ctx):
        g = ease(prog(t, SUN - 0.25, SUN + 0.35))
        c.save()
        framed(1.04 + 0.20 * ease(prog(t, S0, D0)), 540, lerp(940, 1060, ease(prog(t, SUN, SUG + 0.3))), 540, 1085).apply(c)
        scenery.tissue(c, t, pink=1.0, sun=lerp(0.35, 1.35, g), shade=0.25,
                       algae=lambda cc, i, x, y: alga(cc, i, x, y, t, light=g, happy=1.0, look=(0.0, -0.8 * g * (1 - prog(t, SUG, SUG + 0.3))), **(dict(sugar=prog(t, SUG - 0.1, SUG + 0.8)) if i == 0 else {})))
        drops(c, t, SUG - 0.2)
        c.restore()

    tl.add(s_sugar, S0, D0 + 0.05, transition="cut")

    # ================================================================== H. most of her food
    T0 = q["trade"].start - 0.22
    FOOD = q["sugar"].word("food")

    def s_food(c, t, ctx):
        r = rng(31)
        tgt = where("column", t)

        def flow(cc):                              # sugar from every cell into her middle
            for i in range(70):
                px, py, _ = CELLS[int(r.random() * len(CELLS))]
                b = D0 - 0.5 + r.random() * 2.4
                k = prog(t, b, b + 0.85)
                jx = r.uniform(-34, 34)
                if 0 < k < 1:
                    e = ease(k)
                    butter.draw_sugar(cc, lerp(px, tgt[0] + jx, e), lerp(py, tgt[1] + 40, e) - 24 * math.sin(math.pi * k), 8.5 * min(1, k * 6), 1 - prog(k, 0.82, 1))
        def speck(cc):                             # one drifting animal of the plankton sticks to a tentacle and goes down to her mouth
            a0, a1, a2 = D0 + 0.85, D0 + 1.25, D0 + 1.95
            tip, mo, foot = where(("tip", 11), t), where("mouth", t), (HX + 118 * HS, HY - 92 * HS)
            if t < a0:
                k = prog(t, D0 - 0.5, a0)
                x, y = lerp(tip[0] + 250, tip[0], ease(k)) + 10 * math.sin(t * 5) * (1 - k), lerp(tip[1] - 330, tip[1], k)
            elif t < a1:
                x, y = tip
            else:
                k = ease(prog(t, a1, a2))
                x, y = (lerp(tip[0], foot[0], k * 2), lerp(tip[1], foot[1], k * 2)) if k < 0.5 else (lerp(foot[0], mo[0], k * 2 - 1), lerp(foot[1], mo[1] + 8, k * 2 - 1) + 26 * math.sin(math.pi * (k * 2 - 1)))
            if t < a2:
                an = 0.6 * math.sin(t * 9) if t < a0 else 0.3
                cc.save()
                cc.translate(x, y)
                cc.rotate(an)
                for sg in (-1, 1):
                    cc.move_to(8, 0)
                    cc.curve_to(14, sg * 10, 6, sg * 22, -8, sg * 24)
                    cc.move_to(-13, 0)
                    cc.line_to(-26, sg * 6)
                cc.set_source_rgba(*hexc("#4f6f86"))
                cc.set_line_width(3)
                cc.stroke()
                cc.scale(16, 9)
                cc.arc(0, 0, 1, 0, TAU)
                cc.restore()
                cc.set_source_rgba(*hexc("#bfe0ea"))
                cc.fill_preserve()
                cc.set_source_rgba(*hexc("#4f6f86"))
                cc.set_line_width(3)
                cc.stroke()

        def both(cc):
            flow(cc)
            speck(cc)
        c.save()
        framed(1.22 + 0.06 * ease(prog(t, D0, T0)), 540, 1085, 540, 1065).apply(c)
        crest(c, t, cut=1.0, front=both, happy=1.0, mouth=0.75 * window(t, D0 + 1.55, D0 + 2.05, 0.15, 0.12), look=(0.7 * window(t, D0 + 0.2, D0 + 1.9, 0.3, 0.3), -0.2))
        c.restore()
        label(c, "she catches a little food too", CX, TOP, window(t, D0 + 0.05, T0 + 0.2, 0.2, 0.1), size=46)

    tl.add(s_food, D0, T0 + 0.05, transition="cut")

    # ================================================================== M. a safe home
    K0 = q["pinks"].start - 0.26
    SAFE = q["trade"].word("safe")

    def s_home(c, t, ctx):
        fed = ease(prog(t, SAFE - 0.5, SAFE + 0.5))
        bite = max(window(t, b, b + 0.24, 0.08, 0.10) for b in (T0 + 0.30, T0 + 0.85))
        calm = dict(munch=0.5 * bite, blink=SAFE + 0.20 < t < SAFE + 0.62)
        r = rng(61)

        def waste(cc):                             # what Sherbet's body has no use for, on its way to the algae
            for i in range(110):
                cell, b = int(r.random() * 5) - 2, T0 - 1.6 + 4.6 * r.random()
                an, wd = r.uniform(-0.9, 0.9), r.uniform(8, 13)
                k = prog(t, b, b + 1.6)
                if 0 < k < 1:
                    x, y = scenery.CELL(cell)
                    d = lerp(390, 96, ease(k))
                    px, py = x + d * math.sin(an) * lerp(0.5, 1, 1 - k) + 7 * math.sin(t * 2.2 + i), y + d * math.cos(an)
                    a = min(1, k * 5) * (1 - prog(k, 0.86, 1))
                    scenery.rad(cc, px, py, wd * 1.8, [(0, "#8fb6a8", 0.45 * a), (1, "#8fb6a8", 0)])
                    cc.arc(px, py, wd, 0, TAU)
                    cc.set_source_rgba(*hexc("#7fa596")[:3], 0.9 * a)
                    cc.fill()
        c.save()
        framed(1.02 + 0.22 * ease(prog(t, T0, K0)), 540, 900, 540, 1035).apply(c)
        scenery.tissue(c, t, pink=1.0, sun=0.8, shade=0.35,
                       algae=lambda cc, i, x, y: (waste(cc) if i == -2 else None, alga(cc, i, x, y, t, light=0.35 + 0.35 * fed, happy=1.0, look=(0.2 * math.sin(t * 1.3), 0.6 * (1 - fed)), **(calm if i == 0 else {}))))
        c.restore()
        label(c, "and her waste helps to feed them", CX, TOP, window(t, T0 + 0.25, K0 + 0.2, 0.2, 0.1), size=46)

    tl.add(s_home, T0, K0 + 0.05, transition="cut")

    # ================================================================== H. gold is theirs, pink is hers
    L0 = q["shade"].start - 0.24
    PINK = q["pinks"].word("pinks")

    def s_pinks(c, t, ctx):
        k = ease(prog(t, PINK - 0.15, PINK + 1.35))
        c.save()
        framed(1.0 + 0.10 * ease(prog(t, K0, L0)), 540, 1060, 540, 1040).apply(c)
        crest(c, t, pigment=k, happy=lerp(0.7, 1.0, k))
        c.restore()
        label(c, "golden brown: from the algae", CX, TOP, window(t, K0 + 0.15, PINK - 0.2, 0.3, 0.25), size=50)
        label(c, "pink and purple: her own", CX, TOP, window(t, PINK, L0 + 0.2, 0.3, 0.1), size=50)

    tl.add(s_pinks, K0, L0 + 0.05, transition="cut")

    # ================================================================== M. shade for the algae
    N0 = q["reef"].start - 0.26
    THOSE, SCREEN = q["shade"].word("colours"), q["shade"].word("sunscreen")

    def s_shade(c, t, ctx):
        k = ease(prog(t, THOSE - 0.35, SCREEN + 0.25))
        hot = 1 - ease(prog(t, SCREEN - 0.35, SCREEN + 0.35))
        squint = dict(blink=True) if hot > 0.5 and (t * 1.6) % 1 < 0.45 else {}
        c.save()
        framed(1.02 + 0.20 * ease(prog(t, L0, N0)), 540, 900, 540, 1035).apply(c)
        scenery.tissue(c, t, pink=k, sun=1.45, shade=0.85 * k,
                       algae=lambda cc, i, x, y: alga(cc, i, x, y, t, light=lerp(0.35, 1.0, hot), stress=0.22 * hot, happy=lerp(1.0, 0.0, hot), look=(0.0, -0.5 * hot), **(squint if i == 0 else {})))
        c.restore()
        label(c, "too much sun harms the algae", CX, TOP, window(t, L0, THOSE + 0.70, 0.1, 0.2), size=46)
        label(c, "her pink takes out some of the light", CX, TOP, window(t, THOSE + 0.85, N0 + 0.2, 0.2, 0.1), size=46)

    tl.add(s_shade, L0, N0 + 0.05, transition="cut")

    # ================================================================== H > R > S. sugar, stone, reef
    A0 = q["reef"].word("Great") - 0.16
    W0 = q["warm"].start - 0.30
    BUILD0 = q["reef"].word("corals") - 0.10

    def s_stone(c, t, ctx):
        u = prog(t, N0 - 0.1, BUILD0 + 0.2)
        r = rng(77)

        def fall(cc):
            for i in range(80):
                px, py, _ = CELLS[int(r.random() * len(CELLS))]
                b = N0 - 0.6 + r.random() * 1.7
                k = prog(t, b, b + 0.6)
                dx = r.uniform(-12, 12)
                if 0 < k < 1:
                    butter.draw_sugar(cc, px + dx * k, py + 60 * k * k, 9 * (1 - 0.6 * k), 1 - k ** 4)
                    if k > 0.55:
                        scenery.rad(cc, px + dx * k, py + 46, 16, [(0, "#ffffff", 0.9 * (1 - k) / 0.45), (1, "#ffffff", 0)])
        c.save()
        framed(1.30 - 0.06 * u, 540, 1160, 540, 1165).apply(c)
        crest(c, t, cut=1.0, front=fall, happy=1.0)
        c.restore()
        label(c, "over thousands of years", CX, TOP, window(t, N0 + 0.1, A0 + 0.2, 0.2, 0.1), size=50)

    tl.add(s_stone, N0, BUILD0 + 0.05, transition="cut")

    def s_build(c, t, ctx):
        r = rng(5)

        def grow(L, x, y):
            t0 = BUILD0 - 0.25 + (0.05 + 0.30 * r.random() + (3 - L) * 0.10)
            return back_out(prog(t, t0, t0 + 0.75), 0.9)
        c.save()
        framed(lerp(1.22, 1.0, ease(prog(t, BUILD0, A0))), 540, 1300, 540, 1200).apply(c)
        reef(c, t, grow=grow, fish=ease(prog(t, BUILD0 + 0.5, BUILD0 + 1.0)))
        c.restore()
        label(c, "over thousands of years", CX, TOP, window(t, N0 + 0.1, A0 + 0.2, 0.2, 0.1), size=50)

    tl.add(s_build, BUILD0, A0 + 0.05, transition="cut")

    def s_air(c, t, ctx):
        k = prog(t, A0, W0)
        paint(c, scenery.orbit(lerp(70, 120, ease(k)), lerp(1.38, 1.05, ease(k)), t, along=30 * k, clouds=0.4))
        label(c, "more than 2,000 km long", CX, TOP, window(t, A0, W0 + 0.2, 0.08, 0.1), size=50)

    tl.add(s_air, A0, W0 + 0.05, transition="cut")

    # ================================================================== R. too warm
    X0 = q["warm"].word("Sherbet") - 0.22
    WARM = q["warm"].word("warm")

    def s_warm(c, t, ctx):
        k = ease(prog(t, q["warm"].word("sea") - 0.2, WARM + 0.35))
        c.save()
        framed(1.0 + 0.10 * ease(prog(t, W0, X0)), 540, 1230, 540, 1180).apply(c)
        reef(c, t, warm=k)
        c.restore()
        scenery.thermometer(c, CX, 700, lerp(0.15, 1.0, k), 1.05, ease(prog(t, W0, W0 + 0.2)))

    tl.add(s_warm, W0, X0 + 0.05, transition="cut")

    # ================================================================== H. the algae go, the stone shows
    V0 = q["cool"].start - 0.28
    LOSE, STONE, ALIVE, HUNG = q["warm"].word("loses"), q["white"].word("shows"), q["white"].word("alive"), q["white"].word("hungry")
    PALE = STONE - 0.15                           # when her own pink starts to go
    r4 = rng(41)
    leavers = [(LOSE - 0.35 + 2.1 * r4.random() ** 1.1, r4.uniform(-0.75, 0.75), r4.uniform(0.6, 1.2), r4.uniform(5.0, 9.0), i) for i in range(230)]
    others = [(LOSE - 0.1 + 2.4 * r4.random(), r4.choice(ROUND[1:7]), r4.uniform(-1, 1), r4.uniform(0.6, 1.2), r4.uniform(4.0, 7.5), i) for i in range(420)]

    def faded(t):
        """(algae, pigment) during the bleaching."""
        return lerp(1.0, 0.05, ease(prog(t, LOSE - 0.1, LOSE + 1.7))), 1 - ease(prog(t, PALE, PALE + 1.5))

    def s_lost(c, t, ctx):
        al, pg = faded(t)
        hu = ease(prog(t, HUNG - 0.45, HUNG + 0.25))
        mx, my = where("mouth", t, hungry=hu)

        def out(cc):                               # they leave the way everything leaves her: through her mouth
            for t0, a, v, rr, i in leavers:
                e = t - t0
                if not 0 < e < 2.6:
                    continue
                side = 1 if a > 0 else -1              # out to the side first, then up beside her face
                o = ease(prog(e, 0.06, 0.75))             # it starts just under her lip
                x = mx + 16 * a * (1 - o) + side * (165 + 170 * abs(a)) * o * v ** 0.5 + 12 * math.sin(t * 1.6 + i) * min(1, e) + 16 * e
                y = my + 12 + (20 + 40 * abs(a)) * math.sin(math.pi * min(1, e / 1.0)) - 330 * v * max(0, e - 0.45) ** 1.1
                butter.draw_plain(cc, x, y, rr * min(1, 0.35 + e * 2), seed=i, stress=0.15, alpha=1 - prog(e, 1.7, 2.6))
            ox, oy = (mx - HX) / HS, (my - HY) / HS
            for t0, (nx, ny, ns, _), a, v, rr, i in others:      # and the same from every polyp around her
                e = t - t0
                if not 0 < e < 2.4:
                    continue
                x = nx + ox * ns + a * 120 * ns * (1 - math.exp(-e / 0.8)) + 10 * math.sin(t * 1.6 + i) * min(1, e) + 16 * e
                y = ny + oy * ns - 190 * v * e
                if abs(x - HX) < 190 and abs(y - 900) < 190:      # never across her face
                    continue
                butter.draw_plain(cc, x, y, rr * (0.6 + 0.4 * ns) * min(1, e * 5), seed=i, stress=0.15, alpha=1 - prog(e, 1.4, 2.4))
        lo = 0.35 * math.sin(t * 1.0) if t < HUNG - 0.3 else lerp(0.0, 0.5, hu)
        c.save()
        framed(1.02 + 0.16 * ease(prog(t, X0, V0)), 540, 1030, 540, 1030).apply(c)
        crest(c, t, algae=al, pigment=pg, warm=1.0, hungry=hu, front=out, happy=lerp(0.35, 0.0, hu), mouth=0.8 * window(t, LOSE - 0.4, LOSE + 2.25, 0.2, 0.35),
              look=(lo, -0.6 * window(t, LOSE, LOSE + 2.0, 0.3, 0.4) + 0.3 * hu), blink=lid(t, 0.4) or abs(t - ALIVE - 0.05) < 0.08)
        c.restore()
        label(c, "too much heat can fade her pink too", CX, TOP - 10, window(t, PALE - 0.1, PALE + 2.6, 0.25, 0.25), size=46)

    tl.add(s_lost, X0, V0 + 0.05, transition="cut")

    # ================================================================== H > M. cooler water; the few that stayed
    COOL, FILL = q["cool"].word("cools"), q["cool"].word("fill")
    U0 = q["cool"].word("few") - 0.30
    KB = q["back"].start - 0.30
    GOLD = q["cool"].word("her", 1) - 0.10         # "... can fill HER up again"

    def s_cool(c, t, ctx):
        k = 1 - ease(prog(t, COOL - 0.45, COOL + 0.75))
        c.save()
        framed(1.16 - 0.06 * ease(prog(t, V0, U0)), 540, 1030, 540, 1030).apply(c)
        crest(c, t, algae=0.05, pigment=0.0, warm=k, hungry=lerp(0.35, 1.0, k), happy=lerp(0.7, 0.1, k), bgwhite=1.0, sun=lerp(1.2, 0.9, k))
        c.restore()
        scenery.thermometer(c, CX, 520, lerp(0.15, 1.0, k), 0.80, ease(prog(t, V0, V0 + 0.2)))

    tl.add(s_cool, V0, U0 + 0.05, transition="cut")

    def s_few(c, t, ctx):
        dv = ease(prog(t, FILL - 1.15, FILL - 0.45))       # Butter divides; then each empty cell gets a small alga of its own, which divides once
        z = lerp(1.14, 1.20, ease(prog(t, U0, FILL - 1.0))) - 0.20 * ease(prog(t, FILL - 1.0, FILL + 0.1))
        when = {1: FILL - 0.75, -1: FILL - 0.58, 2: FILL - 0.45, -2: FILL - 0.35}

        def who(cc, i, x, y):
            if i == 0:
                butter.draw(cc, st, x, y + 4 * math.sin(t * 1.5), lerp(1.18, 0.84, dv), phase=t, light=0.25 + 0.4 * dv, divide=dv, stress=0.25 * (1 - prog(t, U0, FILL)), bubble=1 - dv, happy=1.0, blink=lid(t, 0.7))
            else:
                k = prog(t, when[i], when[i] + 0.32)
                if k > 0:                                         # inside its own cell from the first frame
                    butter.draw(cc, st, x, y + 4 * math.sin(t * 1.4 + i), 0.84 * max(0.02, back_out(k, 1.1)), phase=t + i, light=0.4, divide=ease(prog(t, when[i] + 0.35, when[i] + 0.95)), face=False, seed=i + 40)
        c.save()
        framed(z, 540, 1060, 540, 1090).apply(c)
        scenery.tissue(c, t, pink=0.0, sun=0.75, shade=0.0, algae=who)
        c.restore()
        tag(c, "Butter", lerp(540, 540 - 66, dv), 930, window(t, U0, FILL + 0.12, 0.12, 0.15), size=56, sub="one of the few still here")

    tl.add(s_few, U0, GOLD + 0.05, transition="cut")

    # ================================================================== H. and Sherbet has her colour back
    def s_gold(c, t, ctx):
        def al(d):                                 # the golden brown spreads out from her to everyone around
            return lerp(0.05, 1.0, ease(prog(t, GOLD + 0.05 + 0.45 * d, GOLD + 0.80 + 0.45 * d)))

        def pk(d):                                 # ... and her own pink follows
            return 0.85 * ease(prog(t, GOLD + 0.55 + 0.40 * d, GOLD + 1.45 + 0.40 * d))
        up = ease(prog(t, GOLD, GOLD + 0.9))
        c.save()
        framed(1.32 + 0.24 * ease(prog(t, GOLD, KB - 0.1)), 540, 1040, 540, 1060).apply(c)
        crest(c, t, algae=al, pigment=pk, hungry=0.35 * (1 - up), happy=lerp(0.5, 1.0, up), sun=1.2 + 0.5 * up, blink=GOLD + 0.30 < t < GOLD + 0.52, look=(0.0, -0.25 * up),
              front=lambda cc: sparkles(cc, HX, HY - 90 * HS, t, GOLD + 0.60, n=16, r=440, col=(1.0, 0.93, 0.62), r0=0.55))
        c.restore()

    tl.add(s_gold, GOLD, KB + 0.05, transition="cut")

    # ================================================================== R. the Keppel Islands, 2020
    SIX = q["back"].word("Six") - 0.22
    TURN, COLR = q["back"].word("watched"), q["back"].word("nearly")
    SP = q["end"].start - 0.34

    def luck(x, y):
        return (math.sin(x * 12.9898 + y * 78.233) * 43758.5453) % 1.0

    PALER = {(1037, 1324), (710, 1811), (220, 1967)}      # a few only partly back; none of them beside the hero

    def w2020(t):                                  # about three corals in four turned white; the rest only paled
        f = wave(t, TURN + 0.35, 0.55, 1.00)       # it is already under way when the scientists get there
        return lambda x, y: lerp(0.42, 1.0, f(x, y)) * (0.12 if luck(x, y) < 0.25 and abs(x - 560) > 60 and x not in (800, 900) else 1.0)

    def wback(t):                                  # nearly all of them came back
        f, g = wave(t, SIX - 0.5, 1.15, 1.15, back=True), w2020(SIX + 2)
        return lambda x, y: g(x, y) * max(f(x, y), 0.33 if (x, y) in PALER else 0.0)

    def s_2020(c, t, ctx):
        c.save()
        framed(1.0 + 0.07 * ease(prog(t, KB, SIX)), 540, 1250, 540, 1180).apply(c)
        reef(c, t, w2020(t), warm=0.75, fish=lerp(0.6, 0.2, ease(prog(t, TURN, SIX))),
             front=lambda cc: scenery.diver(cc, t, 470 + 10 * (t - KB), 790, 1.08, haze=0.12))
        c.restore()
        label(c, "Keppel Islands, April 2020", CX, TOP - 10, window(t, KB + 0.05, SIX + 0.2, 0.2, 0.1), size=50)

    tl.add(s_2020, KB, SIX + 0.05, transition="cut")

    def s_back(c, t, ctx):
        k = ease(prog(t, SIX, SIX + 1.9))
        c.save()
        framed(lerp(1.22, 1.0, ease(prog(t, SIX, SP - 0.2))), 540, 1330, 540, 1180).apply(c)
        reef(c, t, wback(t), warm=0.0, fish=k)
        c.restore()
        label(c, "October 2020", CX, TOP - 10, window(t, SIX, SP + 0.2, 0.05, 0.1), size=52)

    tl.add(s_back, SIX, SP + 0.05, transition="cut")

    # ================================================================== S. from space, and back to Butter
    SPACE, ALG = q["end"].word("space"), q["end"].word("algae")

    def s_space(c, t, ctx):
        k = ease(prog(t, SP - 0.2, SPACE + 0.5))
        h = math.exp(lerp(math.log(95), math.log(430), k)) + 6 * (t - SP)
        paint(c, scenery.orbit(h, lerp(1.30, 0.50, k), t, along=10 * (t - SP), clouds=lerp(0.4, 1.0, k)))
        a = prog(t, ALG - 0.25, ALG + 0.15)

        def inside(cc):
            g = cairo.RadialGradient(540, 1010, 20, 540, 1010, 260)
            g.add_color_stop_rgba(0, *hexc("#fff8ea"))
            g.add_color_stop_rgba(1, *hexc("#f3d9b4"))
            cc.set_source(g)
            cc.paint()
            for i in range(13):                        # her sisters round her
                an = i / 13 * TAU + 0.1
                rr = 208 if i % 2 else 226
                butter.draw_plain(cc, 540 + rr * math.cos(an) + 3 * math.sin(t * 1.5 + i), 1010 + rr * math.sin(an) + 3 * math.cos(t * 1.3 + i), 52, seed=i, light=0.4, phase=t + i)
            butter.draw(cc, st, 540, 1010 + 4 * math.sin(t * 1.6), 1.28, phase=t, light=0.55, happy=1.0, blink=lid(t, 2.2), look=(0.15 * math.sin(t), 0.0))
        if a > 0:
            lens(c, 540, 1010, 250, inside, a, t)
        tag(c, "Butter", CX, 752, window(t, ALG + 0.25, Y1 + 0.2, 0.25, 0.1))

    tl.add(s_space, SP, Y1 + 0.05, transition="cut")

    # ================================================================== end card
    def s_end(c, t, ctx):
        card(c)
        ta = ease(prog(t, Y1 + 0.1, Y1 + 0.5))
        sherbet.draw(c, st, 430, 560, 1.12, t=t, happy=1.0, blink=lid(t, 0.3), look=(0.5, 0.0))
        butter.draw(c, st, 800 + 8 * math.sin(t * 1.1), 520 + 10 * math.sin(t * 1.5), 0.95, phase=t, light=0.35, happy=1.0, blink=lid(t, 1.9), look=(-0.4, 0.0))
        for y, big, small in ((868, "Acropora millepora", "branching reef coral"), (990, "Cladocopium", "golden-brown coral alga")):
            tx.center(c, big, CX, y, 58, INK, alpha=ta, italic=True)
            tx.center(c, small, CX, y + 48, 36, SUB, alpha=ta * 0.9, italic=True)
        brand_plate(c, CX, 1180, ease(prog(t, Y1 + 0.2, Y1 + 0.7)))
        c.restore()

    tl.add(s_end, Y1, DUR + 0.1, transition="cut")

    # ================================================================== audio
    moods = [(0.0, "wonder"), (GO, "mystery"), (F0, "cozy"), (P0, "playful"), (J0, "wonder"), (E0, "curious"), (B0, "cozy"), (M0, "playful"), (S0, "curious"), (T0, "cozy"),
             (K0, "curious"), (N0, "wonder"), (W0, "mystery"), (X0, "quiet"), (V0, "quiet"), (U0, "curious"), (KB, "quiet"), (SIX, "wonder"), (SP, "finale")]
    make_audio = episode_audio(DUR, Q, SCRIPT, SFX, track, moods)
    return tl, ctx, make_audio, Q


MOMENTS = ["title", "fading", "white_reef", "zoom", "sherbet", "rice", "mouth", "cup", "thousands", "one_coral", "see_through", "butter", "where", "million", "sunlight", "food", "home", "gold", "pinks",
           "too_much_sun", "shade", "stone", "building", "from_above", "warm", "losing", "hungry", "cooling", "the_few", "filling", "keppel", "turned_white", "six_months", "colour_back", "space", "too_small", "end"]


def look_times(Q):
    q = Q
    return dict(zip(MOMENTS, [
        0.0, q["hook"].word("turn"), q["hook"].end + 0.3, q["sherbet"].word("is") - 0.05, q["sherbet"].word("coral"), q["sherbet"].end + 0.3, q["cup"].word("mouth") + 0.2, q["cup"].word("makes") + 0.4,
        q["joined"].word("like"), q["joined"].end + 0.3, q["clear"].end, q["butter"].word("Butter") + 0.5, q["butter"].end, q["million"].end + 0.1, q["sugar"].word("sugar") + 0.6, q["sugar"].word("comes") + 0.2,
        q["trade"].word("home"), q["pinks"].word("theirs"), q["pinks"].word("makes") + 0.2, q["shade"].word("think"), q["shade"].end, q["reef"].word("sugar") + 0.2, q["reef"].word("build") - 0.2, q["reef"].end + 0.2,
        q["warm"].word("warm") + 0.2, q["warm"].end, q["white"].word("hungry") + 0.35, q["cool"].word("cools") + 0.2, q["cool"].word("left"), q["cool"].end + 0.1, q["back"].word("scientists"), q["back"].word("white") + 0.4,
        q["back"].word("later"), q["back"].end + 0.5, q["end"].word("space") + 0.5, q["end"].end + 0.3, q["end"].end + 3.6]))


def key_times(Q):
    return list(look_times(Q).values())


def main():
    """`python -m episodes.<pkg>.episode stills|look|render|captions|check` — same as `python -m engine.ep <cmd> <ep>`."""
    from engine.ep import episode_main
    episode_main(__file__)


if __name__ == "__main__":
    main()
