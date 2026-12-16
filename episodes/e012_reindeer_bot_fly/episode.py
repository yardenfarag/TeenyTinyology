"""Episode 012 — Maple and Truffle: a reindeer that can't stop sneezing, and the fly that grew up in her nose.

Settings, one keyed camera per visit:
  V  open tundra (bg.tundra), Maple side on. Her head is 150 units = 35 cm, so at her scale (1.15) a fly (about 1.5 cm)
     is 7 px and a grown larva (a few cm) 14 px: small things are shown at true size and through the glass (kit.lens)
  G  the ground cut open (bg.soil_section): Truffle digs in, rests in her case, climbs out with wings
The story runs summer (antlers growing, in velvet, dark coat) -> winter (bare antlers, pale coat) -> spring (hook, sneeze)
-> summer. Scientific name on the end card only.
Run:
    .venv/Scripts/python -m engine.ep look e012
    .venv/Scripts/python -m engine.ep render e012
"""
import math
import os

import cairo

from characters import maple, truffle
from engine import backgrounds as bg
from engine import style as styles
from engine import text as tx
from engine.core import TAU, back_out, clamp, ease, ellipse, hexc, lerp, mix, prog, rng, smooth_path, window
from engine.kit import blinking, brand_plate, card, episode_audio, keyed_cam, lens_on, paint
from engine.scene import Timeline, label, sparkles, tag
from engine.voice import narrate
from episodes.e012_reindeer_bot_fly.script import SCRIPT, SFX

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = "012-the-reindeer-that-cant-stop-sneezing"
INK = hexc("#3a2a1a")
CX = 540
TOP_LABEL_Y = 530              # scene coords (screen + 170)
MX, GY, MS = 455, bg.TUNDRA_GROUND, 1.15
LIP = (146, 17)                # head coords: the furry upper lip, under the nostril
MOUTH_WAY = [(146, 19), (120, 20), (80, 20), (40, 24), (14, 33), (-8, 38), (-20, 38)]      # lips -> over the tongue -> throat
FLY_W = 0.060                  # the fly at true size in Maple's world
LARVA_W = 0.050                # a grown larva at true size in head units
SNEEZE_LEAD = 0.48             # the burst in sfx.sneeze


def path_at(pts, k):
    seg = [math.dist(p, q) for p, q in zip(pts, pts[1:])]
    d = clamp(k, 0, 1) * sum(seg)
    for (p, q), L in zip(zip(pts, pts[1:]), seg):
        if d <= L:
            f = d / L
            return lerp(p[0], q[0], f), lerp(p[1], q[1], f)
        d -= L
    return pts[-1]


def sneeze_nod(t, T):
    """Head thrown back, held, flung down at T, then back to rest."""
    if t < T - 0.07:
        a = ease(prog(t, T - 1.0, T - 0.25))
        return -a - 0.05 * a * math.sin(t * 26)
    if t < T + 0.07:
        return lerp(-1, 1, ease(prog(t, T - 0.07, T + 0.07)))
    return 1 - ease(prog(t, T + 0.22, T + 1.0))


def spray(c, t, T, x, y, ang, k=1.0, n=46, seed=3):
    """The sneeze itself: a fan of fine drops and a puff, from the nose along `ang`."""
    s = t - T
    if not 0 <= s < 1.0:
        return
    r = rng(seed)
    for _ in range(n):
        a = ang + r.gauss(0, 0.20)
        v = r.uniform(120, 620) * k
        d = v * (1 - math.exp(-3.2 * s)) / 3.2 * 1.6
        px, py = x + math.cos(a) * d, y + math.sin(a) * d + 120 * k * s * s
        q = r.uniform(1.2, 4.2) * k * (1 - 0.6 * s)
        c.arc(px, py, q, 0, TAU)
        c.set_source_rgba(0.93, 0.98, 1.0, 0.95 * (1 - s))
        c.fill()
    for j in range(7):
        d = (60 + 34 * j) * k * (1 - math.exp(-4 * s))
        a = ang + 0.12 * math.sin(j * 2.1)
        px, py, q = x + math.cos(a) * d, y + math.sin(a) * d, (12 + 7 * j) * k * (0.5 + s)
        g = cairo.RadialGradient(px, py, 0, px, py, q)
        g.add_color_stop_rgba(0, 1, 1, 1, 0.42 * (1 - s))
        g.add_color_stop_rgba(1, 1, 1, 1, 0)
        c.set_source(g)
        c.arc(px, py, q, 0, TAU)
        c.fill()


def poppy(c, x, y, h, t, s=1.0, sway=1.0):
    """An arctic poppy: a thin hairy stem and four pale yellow petals."""
    b = 10 * sway * math.sin(t * 1.3)
    hx, hy = x + b, y - h
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x, y)
    c.curve_to(x - 8, y - h * 0.4, x + 6, y - h * 0.7, hx, hy)
    c.set_source_rgba(*hexc("#6f8a45"))
    c.set_line_width(6 * s)
    c.stroke()
    for a in (-2.5, -0.65, -1.95, -1.2):
        px, py = hx + math.cos(a) * 26 * s, hy + math.sin(a) * 24 * s
        ellipse(c, px, py, 32 * s, 26 * s, a)
        c.set_source_rgba(*hexc("#f7dc66" if a in (-1.95, -1.2) else "#eec848"))
        c.fill_preserve()
        c.set_source_rgba(*hexc("#8a6a1c")[:3], 0.75)
        c.set_line_width(2.4 * s)
        c.stroke()
    ellipse(c, hx, hy - 8 * s, 12 * s, 9 * s)
    c.set_source_rgba(*hexc("#b8b04a"))
    c.fill()


def throat(cc, L, t):
    """What the glass shows at the back of the throat: soft, wet, red-pink folds."""
    LX, LY, LR = L
    cc.set_source_rgba(*hexc("#c9656a"))
    cc.paint()
    r = rng(23)
    for i in range(9):
        y = LY - LR + i * LR * 0.27
        smooth_path(cc, [(LX - LR - 20, y + 18 * math.sin(i * 1.7)), (LX - LR * 0.4, y - 16 + 4 * math.sin(t + i)),
                         (LX + LR * 0.3, y + 16 + 4 * math.sin(t * 0.8 + i)), (LX + LR + 20, y - 6)])
        cc.set_source_rgba(*hexc("#e59a98" if i % 2 else "#a94a52")[:3], 0.55)
        cc.set_line_width(r.uniform(14, 26))
        cc.stroke()
    for _ in range(26):
        a, d = r.uniform(0, TAU), LR * r.uniform(0, 1)
        ellipse(cc, LX + math.cos(a) * d, LY + math.sin(a) * d, r.uniform(3, 8), r.uniform(2, 4), r.uniform(0, 3))
        cc.set_source_rgba(1, 0.92, 0.9, 0.35)
        cc.fill()


def build(style_name):
    st = styles.get(style_name)
    TEASER = 0.9
    track, Q, caps, end = narrate(SCRIPT, os.path.join(HERE, "voice_cache"), t0=TEASER + 0.15)
    DUR = end + 4.9
    tl = Timeline(DUR, captions=caps)
    ctx = {"style": st, "vignette": bg.vignette(), "watermark": True, "fade_in": 0.0}
    q = Q
    SUMMER = dict(winter=0.0, antler=0.62, velvet=1.0)
    WINTER = dict(winter=1.0, antler=1.0, velvet=0.0)
    SPRING = dict(winter=0.82, antler=1.0, velvet=0.0)

    def deer(c, t, **kw):
        kw.setdefault("blink", blinking(t, 0.4, 3.1))
        kw.setdefault("breathe", math.sin(t * 2.0))
        kw.setdefault("tail", t)
        kw.setdefault("sway", t)
        maple.draw(c, st, MX, GY, MS, **kw)

    def head_at(p, graze=0.0, nod=0.0):
        return maple.head_world(MX, GY, MS, graze, nod, p)

    def larva(cc, x, y, s, t, i=0, **kw):
        kw.setdefault("blink", blinking(t, 0.9 * i + 0.5, 2.8))
        kw.setdefault("phase", t + i * 1.3)
        kw.setdefault("ang", -math.pi / 2)
        truffle.draw_larva(cc, st, x, y, s, **kw)

    def fly(cc, x, y, s, t, flip=False, **kw):
        kw.setdefault("phase", t * 9)
        kw.setdefault("blink", blinking(t, 1.2, 2.9))
        cc.save()
        cc.translate(x, y)
        cc.scale(-1 if flip else 1, 1)
        truffle.draw(cc, st, 0, 0, s, **kw)
        cc.restore()

    def in_throat(cc, t, n=3, squirm=1.0, size=1.0):
        """The young ones at their true size inside Maple's head (head coords)."""
        spots = [(-25, 34, -1.45), (-11, 39, -0.9), (-20, 45, -1.9), (2, 33, -0.5), (12, 29, -0.3), (24, 22, -0.2), (-29, 43, -1.6),
                 (36, 16, 0.1), (48, 12, 0.2), (14, 36, -0.6), (-5, 46, -1.2)]
        for i, (x, y, a) in enumerate(spots[:n]):
            truffle.draw_larva(cc, st, x + 0.6 * math.sin(t * 5 * squirm + i), y, LARVA_W * size,
                               ang=a + 0.2 * squirm * math.sin(t * 4 + i), grown=1.0, phase=t * squirm + i)

    # ================================================================== V. the hook: spring
    SNZ = q["hook"].word("sneezing") + 0.15 + SNEEZE_LEAD
    M0 = q["maple"].start
    WHO = q["who"].start
    L_T = (540, 1292, 182)                                   # the glass under her head
    cam_h = keyed_cam([(0.0, 1.50, 690, 900), (SNZ - 0.4, 1.60, 720, 900), (SNZ + 0.5, 1.60, 720, 930),
                       (WHO + 0.9, 2.3, 768, 1000), (M0, 2.42, 768, 1000)])

    def s_hook(c, t, ctx):
        cam = cam_h(t)
        nod = sneeze_nod(t, SNZ)
        if t < SNZ - 1.0:                                    # frame 0: the sneeze is already coming
            nod = -0.45 - 0.10 * math.sin(t * 9)
        elif t < SNZ - 0.07:
            nod = min(nod, -0.45)
        ca = ease(prog(t, WHO + 0.5, WHO + 1.1))
        c.save()
        cam.apply(c)
        paint(c, bg.tundra("spring"))
        shut = SNZ - 0.35 < t < SNZ + 0.35
        deer(c, t, nod=nod, mouth=max(0.22 if t < SNZ - 0.4 else 0, 0.7 * window(t, SNZ - 0.5, SNZ + 0.25, 0.3, 0.2)), flare=1.0 if t < SNZ + 0.2 else 0.3,
             blink=shut or blinking(t, 0.4, 3.1), happy=-0.4 if t < SNZ + 0.5 else 0.1, ear=-0.8 if shut else 0.2 * math.sin(t * 2),
             cut=lambda cc: in_throat(cc, t), cut_alpha=ca, **SPRING)
        nx, ny = head_at(maple.NOSTRIL, 0, nod)
        spray(c, t, SNZ, nx, ny, 0.95, 1.5)
        c.restore()
        la = window(t, WHO + 1.0, M0 - 0.05, 0.45, 0.2)

        def inner(cc):
            throat(cc, L_T, t)
            for i, (dx, s) in enumerate(((-112, 0.82), (112, 0.82), (0, 1.05))):
                larva(cc, L_T[0] + dx, L_T[1] + 22 + 6 * math.sin(t * 2 + i), s, t, i, grown=1.0,
                      bend=0.3 * math.sin(t * 2.4 + i * 2), ang=-math.pi / 2 + 0.12 * math.sin(t * 2.2 + i))
        lens_on(c, t, L_T, cam.screen(*head_at(maple.POUCH, 0, nod)), inner, la)
        label(c, "Something is living in her nose", CX, 545, 1 - ease(prog(t, 1.0, 1.3)), size=50)      # the thumbnail

    tl.add(s_hook, 0.0, M0 + 0.1, trans_dur=0.3)

    # ================================================================== V. last summer: the fly
    FLY, BEE = q["maple"].word("fly"), q["bee"].word("bumblebee")
    FLOW = q["bee"].word("flowers")
    P0, SPR, RIGHT = q["spray"].start, q["spray"].word("sprays"), q["spray"].word("right")
    LIPS = q["spray"].word("lips")
    BURSTS = [SPR + 0.05 + (LIPS - SPR - 0.1) * j / 3 for j in range(4)]
    T0, H0 = q["truffle"].start, q["hurry"].start
    DRY, CRAWL, INS = q["hurry"].word("dry"), q["hurry"].word("crawls"), q["hurry"].word("inside")
    SET, W0 = q["settle"].word("settles"), q["winter"].start
    L_A, L_B = (285, 800, 182), (540, 1296, 186)
    cam_s = keyed_cam([(M0 - 0.1, 1.0, 540, 1130), (P0 - 0.5, 1.06, 560, 1120), (P0 + 0.9, 2.2, 800, 1005),
                       (H0 + 0.6, 2.62, 815, 1022), (INS + 0.2, 2.3, 775, 1000), (W0, 2.42, 768, 1000)])

    def fly_at(t):
        """Her real path round Maple's head, then hovering just below and in front of her lips."""
        hx, hy = head_at((70, 0))
        a = (t - FLY) * 2.6
        loop = hx - 205 + 62 * math.cos(a), hy - 150 + 48 * math.sin(a * 1.3)      # over her neck: the glass's line stays off her face
        far = 1180, 560
        k = ease(prog(t, FLY - 0.9, FLY + 0.3))
        p = lerp(far[0], loop[0], k), lerp(far[1], loop[1], k)
        lx, ly = head_at(LIP)
        k = ease(prog(t, P0 - 0.6, P0 + 0.9))
        x, y = lerp(p[0], lx + 34, k), lerp(p[1], ly + 22, k)
        k = ease(prog(t, T0 - 0.4, T0 + 0.5))                # and away again
        return lerp(x, 1250, k) + 3 * math.sin(t * 7), lerp(y, 700, k) + 3 * math.sin(t * 9.3)

    def s_summer(c, t, ctx):
        cam = cam_s(t)
        fx, fy = fly_at(t)
        bother = window(t, FLY + 0.2, P0 + 0.4, 0.3, 0.3)
        graze = 0.75 * (1 - ease(prog(t, q["maple"].word("reindeer") - 0.2, FLY + 0.1)))
        nod = 0.16 * bother * math.sin(t * 7)
        hit = window(t, RIGHT + 0.1, RIGHT + 0.5, 0.06, 0.3) + window(t, LIPS, LIPS + 0.5, 0.06, 0.3)
        nod -= 0.12 * hit
        ca = window(t, INS - 0.25, W0 + 0.3, 0.45, 0.01)
        c.save()
        cam.apply(c)
        paint(c, bg.tundra("summer"))
        crawl = prog(t, INS + 0.05, SET + 0.15)

        def cut(cc):
            for i in range(7):                               # at true size the young would be a pixel: specks, ringed below
                k = ease(clamp(crawl * 1.25 - 0.04 * i, 0, 1))
                x, y = path_at(MOUTH_WAY, k)
                cc.arc(x + 1.8 * math.sin(i * 2.4), y + 1.2 * math.cos(i * 3.1), 0.8, 0, TAU)
                cc.set_source_rgba(*truffle.YOUNG.light)
                cc.fill()
        deer(c, t, graze=graze, nod=nod, stamp=0.6 * bother * max(0, math.sin(t * 3.4)), ear=max(bother, 0.6 * window(t, T0 + 1.2, T0 + 2.4, 0.2, 0.2), 0.6 * window(t, T0 + 3.3, T0 + 4.4, 0.2, 0.2)) * math.sin(t * 11),
             flare=0.6 * bother, mouth=0.12 * window(t, 0, M0 + 2.2, 0.1, 0.2) * abs(math.sin(t * 5)),
             happy=0.4 if t < FLY else -0.4, blink=hit > 0.3 or blinking(t, 0.4, 3.1),
             look=(-0.8, -0.6) if FLY < t < P0 else (0.6, 0.3) if P0 <= t < T0 else (0.0, 0.0), cut=cut, cut_alpha=ca, **SUMMER)
        if FLY - 0.9 < t < T0 + 0.5:
            fly(c, fx, fy, FLY_W * MS, t, flip=True, squirt=window(t, SPR - 0.3, LIPS + 0.3, 0.25, 0.3))
        lx, ly = head_at(LIP, graze, nod)
        for i in range(28):                                  # the drops, from her tail to the lip, and they stick there
            t0 = BURSTS[i // 7] + (i % 7) * 0.035
            k = prog(t, t0, t0 + 0.28)
            sx_, sy_ = lx - 4 + 15 * math.sin(i * 2.2), ly - 1 + 6 * math.cos(i * 3.7)
            al = 1 - prog(t, H0 + 0.5, H0 + 1.5)
            if k > 0 and al > 0:
                px, py = lerp(fx - 2, sx_, k) if k < 1 else sx_, (lerp(fy + 5, sy_, k) if k < 1 else sy_) - 9 * math.sin(math.pi * k)
                c.arc(px, py, 2.9 if k < 1 else 2.2, 0, TAU)
                c.set_source_rgba(0.95, 1, 1, 0.95 * al)
                c.fill_preserve()
                c.set_source_rgba(0.35, 0.5, 0.56, 0.7 * al)
                c.set_line_width(0.7)
                c.stroke()
        c.restore()

        # ---- the fly in the glass
        lk = ease(prog(t, P0 - 0.5, P0 + 0.9))
        L = tuple(lerp(a, b, lk) for a, b in zip(L_A, L_B))
        LX, LY, LR = L
        la = window(t, FLY - 0.15, T0 - 0.1, 0.45, 0.25)

        def inner_fly(cc):
            g = cairo.LinearGradient(0, LY - LR, 0, LY + LR)
            g.add_color_stop_rgba(0, *hexc("#cfe6ee"))
            g.add_color_stop_rgba(0.62, *hexc("#e6eccb"))
            g.add_color_stop_rgba(1, *hexc("#9fb66a"))
            cc.set_source(g)
            cc.paint()
            r = rng(9)
            for i in range(14):                              # soft blurs rushing past: she is moving
                y = LY + r.uniform(-0.2, 0.9) * LR
                x = LX - LR * 1.4 + ((r.uniform(0, 3) * LR + t * 260) % (LR * 2.8))
                ellipse(cc, x, y, r.uniform(20, 44), 5)
                cc.set_source_rgba(1, 1, 0.9, 0.22)
                cc.fill()
            fk = prog(t, BEE - 0.1, FLOW + 0.85)
            if 0 < fk < 1:                                   # a flower goes by: she doesn't stop
                poppy(cc, LX - LR * 1.35 + fk * LR * 2.7, LY + LR + 95, LR * 0.66, t, 1.0, 0.6)
            sq = window(t, SPR - 0.3, LIPS + 0.3, 0.25, 0.3)
            bx, by = LX + 2 + 8 * math.sin(t * 3.1), LY + 18 + 9 * math.sin(t * 4.3)
            fly(cc, bx, by, 1.12, t, flip=True, squirt=sq, look=(0.9, 0.4) if BEE + 0.1 < t < FLOW + 0.3 else (0, 0), happy=0.6)
            for i in range(28):                              # drops, each with a few young in it
                t0 = BURSTS[i // 7] - 0.05 + (i % 7) * 0.055
                k = prog(t, t0, t0 + 0.42)
                if 0 < k < 1:
                    a = math.pi * 0.93 + 0.20 * math.sin(i * 2.3)
                    px, py = bx - 2 + math.cos(a) * 280 * k, by + 80 + math.sin(a) * 120 * k - 34 * math.sin(math.pi * k)
                    ellipse(cc, px, py, 15, 11, 0.2)
                    cc.set_source_rgba(0.93, 0.98, 1, 0.9)
                    cc.fill_preserve()
                    cc.set_source_rgba(*hexc("#6f93a0"))
                    cc.set_line_width(2)
                    cc.stroke()
                    for j in range(3):
                        ellipse(cc, px - 6 + 6 * j, py + (-2, 3, -1)[j], 4.6, 1.8, 0.7 * j)
                        cc.set_source_rgba(*hexc("#c9a46a"))
                        cc.fill()
        lens_on(c, t, L, cam.screen(fx, fy), inner_fly, la)

        # ---- Truffle on the lip
        lb = window(t, T0 + 0.02, INS + 0.42, 0.4, 0.3)
        LX2, LY2, LR2 = L_B
        up = ease(prog(t, CRAWL - 0.1, INS + 0.35))
        dry = ease(prog(t, DRY - 0.5, DRY + 0.5))

        def inner_lip(cc):
            cc.set_source_rgba(*hexc("#ead9c2"))
            cc.paint()
            r = rng(41)
            cc.set_line_cap(cairo.LINE_CAP_ROUND)
            for _ in range(210):                             # short soft fur
                x, y = LX2 + r.uniform(-1.1, 1.1) * LR2, LY2 + r.uniform(-0.5, 1.15) * LR2
                cc.move_to(x, y)
                cc.curve_to(x + 2, y + 12, x + 5, y + 22, x + r.uniform(0, 12), y + r.uniform(26, 44))
                cc.set_source_rgba(*mix(hexc("#fffaf0"), hexc("#a98c6c"), r.random())[:3], 0.65)
                cc.set_line_width(r.uniform(2.5, 5))
                cc.stroke()
            yy = LY2 - LR2 * 0.60                            # the edge of the lip, and the dark mouth behind it
            for dy, col in ((0, "#d9827e"), (-34, "#5a1f28")):
                cc.move_to(LX2 - LR2 - 10, LY2 - LR2 - 10)
                cc.line_to(LX2 + LR2 + 10, LY2 - LR2 - 10)
                cc.line_to(LX2 + LR2 + 10, yy + dy + 22)
                cc.curve_to(LX2 + LR2 * 0.4, yy + dy - 8, LX2 - LR2 * 0.4, yy + dy - 8, LX2 - LR2 - 10, yy + dy + 22)
                cc.close_path()
                cc.set_source_rgba(*hexc(col))
                cc.fill()
            y0 = LY2 + 44
            rad = lerp(124, 40, dry)                         # the drop she came in, drying up
            if rad > 44:
                ellipse(cc, LX2, y0, rad * 1.12, rad, 0)
                cc.set_source_rgba(0.86, 0.96, 1, 0.50)
                cc.fill_preserve()
                cc.set_source_rgba(*hexc("#7fa6b4")[:3], 0.9)
                cc.set_line_width(4)
                cc.stroke()
                ellipse(cc, LX2 - rad * 0.5, y0 - rad * 0.6, rad * 0.24, rad * 0.10, -0.6)
                cc.set_source_rgba(1, 1, 1, 0.85)
                cc.fill()
            for i, (dx, s, d) in enumerate(((-98, 0.46, 0.10), (100, 0.46, 0.18), (0, 0.80, 0.0))):
                k = ease(clamp(up * 1.25 - d, 0, 1))
                wig = 0.16 * math.sin(t * (8 if up > 0 else 3.4) + i) * (1 if up > 0 else 0.9)
                larva(cc, LX2 + dx + 16 * wig, y0 + 10 - k * 330, s, t, i, grown=0.0, ang=-math.pi / 2 + wig,
                      bend=0.55 * math.sin(t * (7 if up > 0 else 3.2) + i), happy=0.6 if dry < 0.5 or up > 0.3 else -0.6)
        lens_on(c, t, L_B, cam.screen(lx, ly), inner_lip, lb)
        tag(c, "Truffle", LX2, LY2 - LR2 + 26, window(t, q["truffle"].word("Truffle") - 0.15, H0 - 0.1, 0.25, 0.25),
            sub="a bot fly, just born")

        # ---- settled at the back of the throat
        lc = window(t, SET - 0.1, W0 + 0.3, 0.45, 0.01)
        px, py = head_at(path_at(MOUTH_WAY, ease(clamp(crawl * 1.25, 0, 1))))
        if ca > 0.5 and lc <= 0.05:                          # a ring round the specks on their way in
            sx, sy = cam.screen(px, py)
            c.arc(sx, sy, 19, 0, TAU)
            c.set_source_rgba(1, 0.97, 0.9, 0.95)
            c.set_line_width(4)
            c.stroke()

        def inner_home(cc):
            throat(cc, L_B, t)
            for i, (dx, dy, s) in enumerate(((-92, 18, 0.34), (92, 10, 0.34), (0, 26, 0.42))):
                k = back_out(prog(t, SET + 0.1 * i, SET + 0.5 + 0.1 * i))
                larva(cc, LX2 + dx, LY2 + dy + (1 - k) * 120, s, t, i, grown=0.0, ang=-math.pi / 2 + 0.07 * math.sin(t * 1.6 + i),
                      bend=0.2 * math.sin(t * 1.8 + i), happy=0.9)
        lens_on(c, t, L_B, cam.screen(*head_at(maple.POUCH)), inner_home, lc)
        hx_, hy_ = cam.screen(*head_at((-30, -60), graze, nod))
        tag(c, "Maple", hx_ - 120, hy_ - 10, window(t, q["maple"].word("Maple") - 0.2, FLY - 0.3, 0.25, 0.25), sub="a reindeer")
        label(c, "a bot fly: she can't bite or sting", CX, TOP_LABEL_Y, window(t, BEE + 0.35, P0 - 0.05, 0.3, 0.25), size=38)

    tl.add(s_summer, M0 - 0.1, W0 + 0.2, transition="cut")

    # ================================================================== V. winter
    A0, G0 = q["warm"].start, q["spring"].start
    TINY = q["warm"].word("tiny")
    cam_w = keyed_cam([(W0 - 0.1, 1.0, 540, 1130), (A0 - 0.2, 1.07, 560, 1120), (A0 + 1.3, 2.3, 768, 1000), (G0, 2.42, 768, 1000)])

    def breath(t):
        """0..1 breathing in, then 0..1 breathing out."""
        u = ((t - A0) % 2.5) / 2.5
        return (u / 0.55, 0.0) if u < 0.55 else (1.0, (u - 0.55) / 0.45)

    def s_winter(c, t, ctx):
        cam = cam_w(t)
        graze = 0.95 * (1 - ease(prog(t, W0 + 0.9, A0 + 0.4)))
        ca = window(t, A0 + 0.8, G0 + 0.3, 0.5, 0.01)
        bin_, bout = breath(t)
        c.save()
        cam.apply(c)
        paint(c, bg.tundra("winter"))

        def cut(cc):
            r = rng(4)
            for i in range(26):                              # cold blue air going in, warming up on the way
                u = (bin_ * 1.5 - i * 0.022) if bout == 0 else 2
                dx, dy = r.uniform(-4, 4), r.uniform(-8, 8)
                if 0 < u < 1:
                    x, y = path_at(maple.AIRWAY, u)
                    cc.arc(x + dx, y + dy, 2.0, 0, TAU)
                    cc.set_source_rgba(*mix(hexc("#8fd0ff"), hexc("#ffb060"), ease(min(1, u * 1.5)))[:3], 0.95)
                    cc.fill()
            for i in range(3):
                cc.arc(-22 + 5 * i, 38 + 3 * (i % 2), 0.8, 0, TAU)
                cc.set_source_rgba(*truffle.YOUNG.light)
                cc.fill()
        deer(c, t, graze=graze, flare=0.5 + 0.5 * (bout == 0), ear=0.15 * math.sin(t * 1.7), happy=0.4, cut=cut, cut_alpha=ca,
             mouth=0.15 * abs(math.sin(t * 5)) * (graze > 0.5), **WINTER)
        nx, ny = head_at(maple.NOSTRIL, graze)
        if t > A0 and bout > 0:                              # her breath, a small cloud in the cold
            for j in range(7):
                k = bout
                px, py = nx + (14 + 13 * j) * k + 4, ny + 8 + 2 * j - 12 * k * j / 3
                g = cairo.RadialGradient(px, py, 0, px, py, 9 + 15 * k + j)
                g.add_color_stop_rgba(0, 1, 1, 1, 0.55 * math.sin(math.pi * min(1, k * 1.02)))
                g.add_color_stop_rgba(1, 1, 1, 1, 0)
                c.set_source(g)
                c.arc(px, py, 9 + 15 * k + j, 0, TAU)
                c.fill()
        bg.snowfall(c, t)
        c.restore()
        LX, LY, LR = L_T
        la = window(t, q["warm"].word("Truffle") - 0.35, G0 + 0.3, 0.45, 0.01)

        def inner(cc):
            throat(cc, L_T, t)
            for i, (dx, dy) in enumerate(((-92, 22), (96, -12), (0, 8))):
                larva(cc, LX + dx, LY + dy, 0.42 if i == 2 else 0.34, t, i, grown=0.0, bend=0.2 * math.sin(t * 1.5 + i),
                      ang=-math.pi / 2 + 0.08 * math.sin(t * 1.2 + i), happy=0.8)
        lens_on(c, t, L_T, cam.screen(*head_at(maple.POUCH)), inner, la)
        label(c, "the inside of her nose is full of blood vessels", CX, TOP_LABEL_Y, window(t, A0 + 1.5, TINY - 0.1, 0.3, 0.25), size=36)

    tl.add(s_winter, W0 - 0.1, G0 + 0.2, transition="cut")

    # ================================================================== V. spring: she grows, and the sneeze
    K0, Z0 = q["tickle"].start, q["sneeze"].start
    FEW, MANY, WEAK = q["cope"].word("few"), q["cope"].word("many"), q["cope"].word("weak")
    O0, D0 = q["out"].start, q["dig"].start
    BURST = Z0 + SNEEZE_LEAD
    LAUNCH, LAND = BURST + 0.05, BURST + 1.0
    SPOT = (930, 1405)
    L_O = (330, 1235, 178)
    cam_g = keyed_cam([(G0 - 0.1, 2.42, 768, 1000), (K0, 2.42, 768, 1000), (Z0 + 0.15, 1.5, 735, 1070), (LAND + 0.1, 1.5, 735, 1075),
                       (LAND + 1.0, 1.62, 745, 1110), (D0, 1.72, 750, 1120)])

    def s_spring(c, t, ctx):
        cam = cam_g(t)
        g = ease(prog(t, G0 + 0.2, G0 + 1.7))
        crowd = window(t, MANY - 0.1, K0 + 0.1, 0.5, 0.35)
        tick = window(t, K0 + 0.2, BURST, 0.4, 0.05)
        nod = sneeze_nod(t, BURST) if t > BURST - 1.0 else 0.0
        nod -= 0.10 * tick * abs(math.sin(t * 12)) * (t < BURST - 1.0)
        ca = 1 - ease(prog(t, BURST - 0.45, BURST - 0.1))
        droop = ease(prog(t, WEAK - 0.7, WEAK + 0.1)) * (1 - ease(prog(t, K0 - 0.1, K0 + 0.5)))
        nod += 0.42 * droop
        shut = BURST - 0.4 < t < BURST + 0.3
        sad = window(t, MANY, K0, 0.4, 0.3)
        c.save()
        cam.apply(c)
        paint(c, bg.tundra("spring"))
        deer(c, t, nod=nod, mouth=0.75 * window(t, BURST - 0.5, BURST + 0.25, 0.3, 0.2), flare=max(0.2, tick),
             blink=shut or blinking(t, 0.4, 3.1) or WEAK - 0.1 < t < K0 - 0.1, happy=lerp(0.4, -0.7, max(sad, tick)),
             look=(0.8, 0.5) if tick > 0.3 else (0, 0), ear=-0.9 if shut else 0.2 * math.sin(t * 2) - 0.9 * droop,
             cut=lambda cc: in_throat(cc, t, 3 + int(8 * crowd + 0.5), 1 + 2 * tick, lerp(0.12, 1.0, g)), cut_alpha=ca, **SPRING)
        nx, ny = head_at(maple.NOSTRIL, 0, 1.0)
        spray(c, t, BURST, nx, ny, 0.95, 1.5)
        if t >= LAUNCH:                                      # out she goes with the cloud, head over heels
            def way(k):
                return lerp(nx, SPOT[0], k), lerp(ny, SPOT[1] - 8, 0.62 * k + 0.38 * k * k)
            k = prog(t, LAUNCH, LAND)
            for j in range(1, 11):                           # her path, so the eye can follow something this small
                kj = k - j * 0.045
                if 0 < kj and k < 1:
                    c.arc(*way(kj), 8.0 - 0.6 * j, 0, TAU)
                    c.set_source_rgba(1, 0.98, 0.92, 0.95 - 0.08 * j)
                    c.fill()
            x, y = way(k)
            bounce = 22 * math.sin(math.pi * prog(t, LAND, LAND + 0.24))
            truffle.draw_larva(c, st, x, y - bounce, LARVA_W * MS * 2.2, ang=(1 - k) * 17, grown=1.0, phase=t * 3)
        c.restore()
        LX, LY, LR = L_T
        la = window(t, G0 - 0.5, BURST - 0.40, 0.01, 0.25)

        def inner(cc):
            throat(cc, L_T, t)
            shake = tick * 9 * math.sin(t * 31)
            for j in range(11):                              # a crowd pushing in from all sides
                if crowd > 0:
                    a = j * TAU / 11 + 0.2
                    d = LR * lerp(1.7, 0.86 + 0.12 * (j % 2), crowd)
                    larva(cc, LX + math.cos(a) * d, LY + math.sin(a) * d + 18, 0.62, t, j, grown=1.0, bend=0.4 * math.sin(t * 3 + j),
                          ang=-math.pi / 2 + 0.18 * math.sin(t * 3 + j))
            for i, (dx, dy) in enumerate(((-108, 24), (108, 18), (0, 22))):
                s = lerp(0.42 if i == 2 else 0.34, 1.0 if i == 2 else 0.82, g)
                larva(cc, LX + dx + shake, LY + dy, s, t * (1 + tick), i, grown=g,
                      bend=(0.25 + 0.5 * tick) * math.sin(t * (2.4 + 6 * tick) + i * 2),
                      ang=-math.pi / 2 + (0.10 + 0.14 * tick) * math.sin(t * (2 + 7 * tick) + i), happy=0.8)
        lens_on(c, t, L_T, cam.screen(*head_at(maple.POUCH, 0, nod)), inner, la)

        lo = window(t, LAND + 0.15, D0 + 0.3, 0.4, 0.01)
        LX2, LY2, LR2 = L_O

        def inner_out(cc):
            g_ = cairo.LinearGradient(0, LY2 - LR2, 0, LY2 + LR2)
            g_.add_color_stop_rgba(0, *hexc("#dfe9ea"))
            g_.add_color_stop_rgba(0.55, *hexc("#cdbd92"))
            g_.add_color_stop_rgba(1, *hexc("#8d7a4c"))
            cc.set_source(g_)
            cc.paint()
            r = rng(52)
            cc.set_line_cap(cairo.LINE_CAP_ROUND)
            for pass_ in (0, 1):
                if pass_:
                    dz = window(t, LAND, LAND + 1.9, 0.1, 0.7)
                    larva(cc, LX2 + 5 * math.sin(t * 5) * dz, LY2 + 12, 1.08, t, 2, grown=1.0, ang=-math.pi / 2 + 0.34 * dz * math.sin(t * 6),
                          look=(math.cos(t * 9) * dz, math.sin(t * 9) * dz), happy=0.9, bend=0.2 * math.sin(t * 2) + 0.4 * window(t, LAND + 1.9, D0 + 1, 0.4, 0.1) * math.sin(t * 6))
                for _ in range(34):                          # dry grass and moss behind and in front of her
                    x = LX2 + r.uniform(-1, 1) * LR2
                    y = LY2 + LR2 * (0.55 if not pass_ else 1.02)
                    h = r.uniform(60, 130) if not pass_ else r.uniform(40, 84)
                    cc.move_to(x, y)
                    cc.curve_to(x + 4, y - h * 0.5, x + r.uniform(-10, 14), y - h * 0.8, x + r.uniform(-26, 30), y - h)
                    cc.set_source_rgba(*mix(hexc("#b69a5a"), hexc("#7d8a44"), r.random()))
                    cc.set_line_width(r.uniform(5, 9))
                    cc.stroke()
        lens_on(c, t, L_O, cam.screen(SPOT[0], SPOT[1] - 4), inner_out, lo)
        label(c, "in one study, about 2 in 3 reindeer had them", CX, TOP_LABEL_Y, window(t, q["cope"].start + 0.1, MANY - 0.05, 0.3, 0.25), size=38)

    tl.add(s_spring, G0 - 0.1, D0 + 0.2, transition="cut")

    # ================================================================== G. under the ground
    TOP = bg.SOIL_TOP
    HARD, CASE = q["dig"].word("hard"), q["dig"].word("case")
    DIGS, SKIN = q["dig"].word("digs"), q["dig"].word("skin")
    N0, CLIMB, WINGS = q["wings"].start, q["wings"].word("climbs"), q["wings"].word("wings")
    X0, NEVER, F0 = q["mouth"].start, q["mouth"].word("never"), q["left"].start
    BED = (540, 1150)
    cam_d = keyed_cam([(D0 - 0.2, 1.25, 540, 720), (D0 + 2.4, 1.25, 540, 1050), (CASE + 0.2, 1.6, 540, 1120), (N0 + 0.3, 1.6, 540, 1120),
                       (CLIMB, 1.2, 540, 1000), (WINGS + 0.1, 1.5, 540, 560), (X0 + 0.8, 1.95, 575, 560), (F0 + 0.3, 2.02, 575, 560)])

    def s_soil(c, t, ctx):
        cam = cam_d(t)
        down = ease(prog(t, DIGS - 0.1, SKIN + 0.1))
        dug = lerp(TOP - 10, BED[1] + 40, down)
        up = prog(t, CLIMB - 0.1, WINGS - 0.15)
        c.save()
        cam.apply(c)
        paint(c, bg.soil_section())
        # the tunnel she leaves, loosely filled, and the small room at its end
        if down > 0.03:
            c.save()
            c.rectangle(0, TOP + 2, 1080, 2000)
            c.clip()
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            for w_, col in ((104, "#3c281b"), (86, "#2a1b12")):
                c.move_to(540, TOP - 80)
                c.curve_to(520, TOP + 120, 560, TOP + 300, 540, max(TOP, dug - 30))
                c.set_source_rgba(*hexc(col))
                c.set_line_width(w_)
                c.stroke()
            r = rng(61)
            gap = ease(prog(t, N0, CLIMB)) if t > N0 else 0
            for _ in range(150):                             # crumbs fallen back in behind her
                x, y, rx, ry, a, m, keep = (540 + r.uniform(-38, 38), r.uniform(TOP, BED[1] - 130), r.uniform(7, 17), r.uniform(6, 12),
                                            r.uniform(0, 3), r.random(), r.random())
                if y < dug - 130 and keep > 0.8 * gap:
                    ellipse(c, x, y, rx, ry, a)
                    c.set_source_rgba(*mix(hexc("#5b3f2b"), hexc("#7c5a3d"), m))
                    c.fill()
            c.restore()
            if down > 0.75:
                k = prog(down, 0.75, 1)
                ellipse(c, BED[0], BED[1], 96 * k, 150 * k)
                c.set_source_rgba(*hexc("#24170f"))
                c.fill()
        if down > 0.03:                                      # the earth she threw out, heaped round the opening
            m = min(1.0, down * 1.6)
            r = rng(62)
            for _ in range(70):
                dx, hh = r.gauss(0, 62), r.random()
                y = TOP + 8 - hh * 46 * m * math.exp(-(dx / 74) ** 2)
                ellipse(c, 540 + dx, y, r.uniform(8, 17), r.uniform(6, 11), r.uniform(0, 3))
                c.set_source_rgba(*mix(hexc("#4d3524"), hexc("#7c5a3d"), r.random())[:3], m)
                c.fill()
        turn = ease(prog(t, SKIN - 0.25, SKIN + 0.45))
        dark = ease(prog(t, q["dig"].word("turns") - 0.1, CASE))
        if t < CASE + 0.25:
            lie = ease(prog(t, D0 - 0.1, DIGS))
            if down <= 0:
                x, y, a = lerp(470, 540, lie), TOP - 36, lerp(0.0, 0.5, lie)
            else:
                x, y = 540 + 8 * math.sin(t * 9) * (1 - turn), lerp(TOP - 36, BED[1], down)
                a = lerp(lerp(0.5, math.pi / 2, min(1, down * 3)), -math.pi / 2, turn) + 0.14 * math.sin(t * 10) * (1 - turn)
            truffle.draw_larva(c, st, x, y, lerp(0.80, 0.68, dark), ang=a, grown=1.0, phase=t * (2.2 if turn < 1 else 0.5), blink=turn >= 1 and t > HARD - 0.4,
                               happy=0.7)
        if dark > 0.35:
            op = ease(prog(t, CLIMB - 0.75, CLIMB - 0.25))
            truffle.draw_pupa(c, st, BED[0], BED[1], 1.12, ang=-math.pi / 2, open_=op, alpha=prog(dark, 0.35, 0.95))
        if 0 < down < 1 and dug < TOP + 260:                 # earth thrown up as she goes in
            r = rng(8)
            for i in range(18):
                u = (t * 1.9 + r.random()) % 1.0
                a = -math.pi / 2 + r.uniform(-0.9, 0.9)
                d = 150 * u
                ellipse(c, 540 + math.cos(a) * d, TOP + math.sin(a) * d + 150 * u * u, 7, 5, i)
                c.set_source_rgba(*hexc("#5b3f2b")[:3], 1 - u)
                c.fill()
        bloom = ease(prog(t, N0 - 0.6, CLIMB + 0.3))
        if bloom > 0:
            poppy(c, 742, TOP + 6, 150 * bloom, t, bloom, 0.8)
        if t > CLIMB - 0.3:                                  # she pushes out and up, wings still crumpled
            e = ease(up)
            y = lerp(BED[1] + 50, TOP - 120, e)
            rot = lerp(-math.pi / 2, 0.0, ease(prog(up, 0.80, 1.0)))
            lean = window(t, X0 + 0.25, NEVER + 0.35, 0.9, 0.5)       # over to the flower, a good look, and back
            x = 540 + 10 * math.sin(t * 8) * (1 - e) + 44 * lean
            rot += 0.10 * lean - 0.05 * math.sin(t * 1.9) * e
            shake = 0.05 * math.sin(t * 16) * window(t, NEVER, NEVER + 0.8, 0.1, 0.3)
            hum = window(t, WINGS - 0.1, WINGS + 0.7, 0.2, 0.3)
            look = (0, 0)
            if X0 + 0.2 < t < NEVER - 0.1:
                look = (0.9, -0.2)
            elif t >= NEVER - 0.1:
                look = (-0.7, 0.3)
            c.save()
            if y > BED[1] - 190:                             # her lower half is still inside the case
                c.rectangle(0, 0, 1080, BED[1] - 74)
                c.clip()
            truffle.draw(c, st, x, y, lerp(0.62, 1.0, e), mouth=False, fly=0.55 * hum, wings=ease(prog(t, WINGS - 0.35, WINGS + 0.45)), ang=rot + shake,
                         phase=t * (9 if hum > 0.1 else 1.0), blink=blinking(t, 1.2, 2.9), look=look, happy=0.7 if t < X0 + 0.5 else 0.15,
                         )
            c.restore()
        straw = 1 - bloom                                    # still brown after the snow; green by the time she climbs out
        if straw > 0:
            c.rectangle(-200, TOP - 190, 1500, 215)
            g = cairo.LinearGradient(0, TOP - 190, 0, TOP + 25)
            g.add_color_stop_rgba(0, 0.72, 0.58, 0.32, 0)
            g.add_color_stop_rgba(0.5, 0.72, 0.58, 0.32, 0.75 * straw)
            g.add_color_stop_rgba(0.9, 0.72, 0.58, 0.32, 0.75 * straw)
            g.add_color_stop_rgba(1, 0.72, 0.58, 0.32, 0)
            c.save()
            c.set_operator(cairo.OPERATOR_HSL_COLOR)
            c.set_source(g)
            c.fill()
            c.restore()
        c.restore()
        label(c, "she lives on what she ate when she was young", CX, TOP_LABEL_Y, window(t, q["mouth"].word("mouth") + 0.1, F0 + 0.3, 0.3, 0.01), size=36)

    tl.add(s_soil, D0 - 0.2, F0 + 0.2, transition="cut")

    # ================================================================== V. a mate, and then a reindeer
    MATE, DEER2, E0 = q["left"].word("mate"), q["left"].word("reindeer"), q["end"].start
    cam_m = keyed_cam([(F0 - 0.2, 1.0, 540, 1130), (E0 + 0.2, 1.14, 600, 1150)])

    def hill(c):
        """A stony hilltop in the foreground, where the males wait."""
        def path(cc):
            smooth_path(cc, [(-160, 1560), (60, 1330), (250, 1185), (430, 1140), (600, 1200), (740, 1400), (920, 1490), (1300, 1560)])
            cc.line_to(1300, 2300)
            cc.line_to(-160, 2300)
            cc.close_path()
        path(c)
        g = cairo.LinearGradient(0, 1130, 0, 1900)
        for u, col in ((0, "#b9c078"), (0.2, "#8fa056"), (0.6, "#66783f"), (1, "#4a4a2e")):
            g.add_color_stop_rgba(u, *hexc(col))
        c.set_source(g)
        c.fill()
        c.save()
        path(c)
        c.clip()
        r = rng(77)
        for _ in range(120):
            x, y = r.uniform(-60, 900), r.uniform(1150, 1900)
            ellipse(c, x, y, r.uniform(14, 44), r.uniform(5, 12), r.uniform(-0.3, 0.3))
            c.set_source_rgba(*hexc(r.choice(("#8ea356", "#d9d6b4", "#b7a35c", "#c8834e", "#5f7340")))[:3], 0.35)
            c.fill()
        c.restore()
        for x, y, w, h in ((430, 1140, 74, 34), (352, 1166, 40, 22), (510, 1168, 46, 24), (250, 1290, 60, 30), (610, 1330, 52, 26)):
            for dy, col in ((6, "#4d4a42"), (0, "#a7a397")):
                ellipse(c, x, y + dy, w, h, -0.06)
                c.set_source_rgba(*hexc(col))
                c.fill()
            ellipse(c, x - w * 0.2, y - h * 0.4, w * 0.5, h * 0.25, -0.1)
            c.set_source_rgba(1, 1, 0.95, 0.35)
            c.fill()

    def s_mate(c, t, ctx):
        cam = cam_m(t)
        c.save()
        cam.apply(c)
        paint(c, bg.tundra("summer"))
        maple.draw(c, st, 800, GY - 18, 0.36, graze=0.9, blink=blinking(t, 0.4, 3.1), breathe=math.sin(t * 2), tail=t, sway=t,
                   mouth=0.1 * abs(math.sin(t * 5)), **SUMMER)
        meet = ease(prog(t, F0 + 0.2, MATE + 0.1))
        hill(c)
        R = lerp(270, 175, meet)
        go = ease(prog(t, DEER2 - 0.55, E0 + 0.5))
        x1, y1 = 500 - R, 900 + 34 * math.sin(t * 3.1)
        x2, y2 = 500 + R, 880 - 34 * math.sin(t * 3.1 + 0.6)
        tx1, ty1 = maple.head_world(800, GY - 18, 0.36, 0.9, 0, (60, -70))
        x1, y1, s1 = lerp(x1, tx1, go), lerp(y1, ty1 - 30, go), lerp(1.12, 0.20, go)
        x2, y2 = lerp(x2, 430, go), lerp(y2, 1085, go)                                            # he settles on the hilltop again
        right1, right2 = True, False
        for x, y, s, right, i in ((x2, y2, 1.0, right2, 1), (x1, y1, s1, right1, 0)):
            fly(c, x + 5 * math.sin(t * 5 + i), y + 6 * math.sin(t * 6.1 + i * 2), s, t + i * 0.37, flip=not right, ang=-0.10, happy=0.9, mouth=False)
        c.restore()
        sx, sy = cam.screen(500, 890)
        sparkles(c, sx, sy, t, MATE, r=250, n=9, r0=0.5)
        tx_, ty_ = cam.screen(x1 + 20, y1 - 215)
        tag(c, "Truffle", clamp(tx_, 300, 860), max(ty_, 640), window(t, F0 + 0.1, MATE + 0.35, 0.25, 0.25), pointer=False)
        label(c, "males wait on hilltops", CX, TOP_LABEL_Y, window(t, MATE - 0.35, DEER2 + 0.35, 0.3, 0.3), size=38)

    tl.add(s_mate, F0 - 0.1, E0 + 0.1, transition="cut")

    SUM = q["end"].word("summer")
    Y1 = q["end"].end + 1.0
    cam_e = keyed_cam([(E0 - 0.1, 1.18, 600, 1150), (Y1 + 0.2, 1.42, 700, 1010)])

    def s_back(c, t, ctx):
        cam = cam_e(t)
        c.save()
        cam.apply(c)
        paint(c, bg.tundra("summer"))
        rise = ease(prog(t, SUM - 0.45, SUM + 0.25))
        hx, hy = head_at((70, 0))
        a = (t - SUM) * 3.0
        k = ease(prog(t, E0, SUM + 0.1))
        fx, fy = lerp(1150, hx + 112 + 42 * math.cos(a), k), lerp(690, hy - 150 + 36 * math.sin(a * 1.3), k)
        late = window(t, SUM + 0.5, Y1, 0.1, 0.2)
        deer(c, t, graze=0.9 * (1 - rise), nod=-0.14 * rise + 0.12 * late * math.sin(t * 8),
             ear=math.sin(t * 13) * window(t, E0 + 0.1, Y1, 0.2, 0.2),
             look=(clamp((fx - hx) / 110, -1, 1), clamp((fy - hy) / 90, -1, 1)) if rise > 0.3 else (0, 0),
             mouth=0.15 * abs(math.sin(t * 5)) * (1 - rise), happy=lerp(0.5, -0.5, rise), stamp=0.6 * late * max(0, math.sin(t * 5)),
             **SUMMER)
        fly(c, fx, fy, FLY_W * MS * 1.7, t, flip=math.sin(a) > 0)
        c.restore()

    tl.add(s_back, E0 - 0.1, Y1 + 0.2, transition="cut")

    # ================================================================== end card
    def s_end(c, t, ctx):
        card(c)
        ta = ease(prog(t, Y1 + 0.1, Y1 + 0.5))
        larva(c, 300, 560 + 4 * math.sin(t * 2.2), 1.18, t, 1, grown=1.0, bend=0.2 * math.sin(t * 1.7), happy=0.9)
        fly(c, 690, 560 + 12 * math.sin(t * 3), 1.9, t, flip=True, happy=0.9, mouth=False)
        sub = hexc("#8a5a3a")
        tx.center(c, "Cephenemyia trompe", CX, 850, 62, INK, alpha=ta, italic=True)
        tx.center(c, "a bot fly", CX, 908, 38, sub, alpha=ta * 0.9, italic=True)
        tx.center(c, "its young grow up in the nose and throat of a reindeer", CX, 970, 34, sub, alpha=ta * 0.9, italic=True)
        brand_plate(c, CX, 1160, ease(prog(t, Y1 + 0.2, Y1 + 0.7)))
        c.restore()

    tl.add(s_end, Y1, DUR + 0.1, transition="cut")

    # ================================================================== audio
    moods = [(0.0, "playful"), (q["who"].start, "mystery"), (M0, "cozy"), (q["bee"].start, "mystery"), (T0, "playful"), (H0, "curious"),
             (q["settle"].start, "quiet"), (W0, "wonder"), (G0, "playful"), (q["cope"].start, "quiet"), (K0, "curious"),
             (O0, "playful"), (D0, "quiet"), (N0, "wonder"), (X0, "curious"), (F0, "cozy"), (E0, "finale")]
    make_audio = episode_audio(DUR, Q, SCRIPT, SFX, track, moods)
    return tl, ctx, make_audio, Q


LOOK = ["teaser", "sneeze", "living", "maple", "fly", "bumblebee", "spray", "truffle", "dry_out", "inside", "settled", "winter",
        "warm", "tiny", "grows", "too_many", "tickle", "burst", "flight", "out", "digs", "case", "climbs", "wings", "no_mouth",
        "mate", "to_reindeer", "summer", "end"]


def look_times(Q):
    q = Q
    return dict(zip(LOOK, [
        0.0, q["hook"].word("sneezing") + 0.75, q["who"].end, q["maple"].word("reindeer"), q["maple"].end, q["bee"].word("flowers") - 0.1,
        q["spray"].word("sprays") + 0.4, q["truffle"].end, q["hurry"].word("dry") + 0.3, q["hurry"].word("keeps") + 0.2, q["settle"].end,
        q["winter"].end, q["warm"].word("warmed"), q["warm"].end, q["spring"].word("grows") + 0.1, q["cope"].word("weak"),
        q["tickle"].end, q["sneeze"].start + 0.56, q["out"].start + 0.1, q["out"].end, q["dig"].word("ground"), q["dig"].end,
        q["wings"].word("climbs") + 0.35, q["wings"].end, q["mouth"].end, q["left"].word("mate") + 0.2, q["left"].end + 0.1,
        q["end"].end, q["end"].end + 3.0]))


def key_times(Q):
    return list(look_times(Q).values())


def main():
    """`python -m episodes.<pkg>.episode stills|look|render|captions|check` — same as `python -m engine.ep <cmd> <ep>`."""
    from engine.ep import episode_main
    episode_main(__file__)


if __name__ == "__main__":
    main()
