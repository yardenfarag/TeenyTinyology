"""Episode 019 — Walnut and Popcorn: the squirrel that hibernates all winter and stays strong.

Settings:
  B  the burrow, cut open (scenery.burrow): Walnut rolled up on her nest at FLOOR
  P  the prairie (scenery.prairie), ground GROUND, the burrow's mouth at HOLE
  M  muscle fibres up close (scenery.muscle), with gaps that need mending (GAPS)
  G  inside the large pouch of her gut (scenery.gut_wall): lining cells and a blood vessel below
  C  a parchment card: two of the scientists' squirrels
Colour code: blue balls are nitrogen, everywhere. A urea is one grey middle with two blue balls. A gold ring = marked by the
scientists, only on their card. Popcorn has no tail: she drifts. The scientific names are on the end card only.
Run:
    .venv/Scripts/python -m engine.ep look e019
    .venv/Scripts/python for-review/_setup/run_e017_e027/render_queue.py e019
"""
import math
import os

import cairo

from characters import popcorn, walnut
from engine import backgrounds as bg
from engine import style as styles
from engine import text as tx
from engine.core import TAU, back_out, ease, ease_in, ellipse, hexc, lerp, prog, rng, rounded_rect, window
from engine.kit import blinking, brand_plate, card, drift, episode_audio, keyed_cam, lens_on, paint
from engine.scene import Timeline, label, soft_bubble, sparkles, tag
from engine.voice import narrate
from episodes.e019_squirrel_winter import art, scenery as sc
from episodes.e019_squirrel_winter.script import SCRIPT, SFX

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = "019-how-a-hibernating-squirrel-stays-strong"
INK = hexc("#3a2a1a")
CX = 540
TOP_LABEL_Y = 530
GY = sc.GROUND + 24                          # where her feet are on the prairie
NX, NY, NS = 540, sc.FLOOR - 14, 1.5         # rolled up in the nest
P = walnut.POSES


def build(style_name):
    st = styles.get(style_name)
    TEASER = 0.9
    track, Q, caps, end = narrate(SCRIPT, os.path.join(HERE, "voice_cache"), t0=TEASER + 0.15)
    DUR = end + 3.9
    tl = Timeline(DUR, captions=caps)
    ctx = {"style": st, "vignette": bg.vignette(), "watermark": True, "fade_in": 0.0}
    q = Q

    # ------------------------------------------------------------------ the actors
    def wal(c, t, x, y, s, pose, **kw):
        kw.setdefault("blink", blinking(t, 0.7, 3.3))
        kw.setdefault("breathe", math.sin(t * 2.6))
        kw.setdefault("ear", 0.8 * max(0, math.sin(t * 2.1)) * max(0, math.sin(t * 13)))
        kw.setdefault("t", t)
        walnut.draw(c, st, x, y, s, pose, **kw)

    def asleep(c, t, fat=0.85, inside=None, xray=0.0, **kw):
        """Rolled up in her nest, breathing very slowly."""
        wal(c, t, NX, NY, NS, P["ball"], fat=fat, blink=True, breathe=2.6 * math.sin(t * 0.95), ear=0, inside=inside, xray=xray, shadow=False, **kw)
        paint(c, sc.nest_front())

    def pop(c, t, x, y, s, **kw):
        kw.setdefault("blink", blinking(t, 0.4, 2.9))
        kw.setdefault("phase", t)
        popcorn.draw(c, st, x, y, s, **kw)

    def to(a, b, k, s):
        """Blend two poses while the near hind foot stays where it is: the pose, and how far to shift x."""
        pa, pb = (P[a] if isinstance(a, str) else a), P[b]
        return walnut.blend(pa, pb, k), -(pb["hn"][0] - pa["hn"][0]) * k * s

    def cool(c, k):
        """The cold: a blue wash over the burrow."""
        if k <= 0:
            return
        c.save()
        c.set_operator(cairo.OPERATOR_MULTIPLY)
        c.set_source_rgba(0.74, 0.83, 0.97, k)
        c.paint()
        c.restore()

    def glide(keys, k):
        """A pose on a smooth path through several (time, pose) keys; every number moves without a stop at the keys."""
        ts = [a for a, _ in keys]
        i = max(0, min(len(ts) - 2, sum(k >= x for x in ts) - 1))
        h = ts[i + 1] - ts[i]
        u = max(0.0, min(1.0, (k - ts[i]) / h))

        def num(f):
            v = [f(p) for _, p in keys]
            m = [0.0] + [(v[j + 1] - v[j - 1]) / (ts[j + 1] - ts[j - 1]) for j in range(1, len(v) - 1)] + [0.0]
            return (2 * u ** 3 - 3 * u * u + 1) * v[i] + (u ** 3 - 2 * u * u + u) * h * m[i] + (3 * u * u - 2 * u ** 3) * v[i + 1] + (u ** 3 - u * u) * h * m[i + 1]
        return {key: num(lambda p: p[key]) if isinstance(v0, (int, float)) else [num(lambda p: p[key][j]) for j in range(len(v0))] for key, v0 in keys[0][1].items()}

    def organs(fat):
        b = walnut.Body(P["ball"], fat)
        return dict(heart=b.at(0.76, -0.32), liver=b.at(0.60, -0.42), gut=b.at(0.36, -0.46))

    def middles(pose, fat):
        return [((p[0] + r_[0]) / 2, (p[1] + r_[1]) / 2) for p, r_, _, _ in art.muscle_spots(pose, fat)]

    # ================================================================== B. the hook: rolled up under the snow
    Y0, F0 = q["yet"].start, q["walnut"].start
    MUS = q["yet"].word("muscle")
    cam_h = keyed_cam([(0.0, 1.62, 545, 1085), (0.9, 1.62, 545, 1085), (q["hook"].word("without") + 0.2, 1.16, 540, 1030), (Y0 - 0.1, 1.16, 540, 1030),
                       (MUS + 0.2, 1.42, 540, 1090), (F0 + 0.1, 1.50, 540, 1090)])

    def s_hook(c, t, ctx):
        cam = cam_h(t)
        xa = ease(prog(t, Y0 - 0.1, Y0 + 0.5))

        def inner(cc, A):
            art.muscles(cc, P["ball"], 0.85, glow=0.5 + 0.5 * math.sin(t * 3), size=0.94, was=ease(prog(t, MUS - 0.5, MUS)))
        c.save()
        cam.apply(c)
        paint(c, sc.burrow("winter"))
        c.save()
        c.rectangle(-100, 0, 1300, sc.TOP - 34)
        c.clip()
        bg.snowfall(c, t, n=80, y1=sc.TOP + 60, speed=80)
        c.restore()
        asleep(c, t, inside=inner, xray=0.95 * xa)
        c.restore()
        ha = 1 - ease(prog(t, 1.0, 1.3))                     # the thumbnail: it says what she is
        if ha > 0:
            soft_bubble(c, CX - 372, 492, 744, 196, ha, r=56)
            tx.center(c, "A squirrel,", CX, 574, 66, INK, alpha=ha, semibold=True)
            tx.center(c, "six months without food", CX, 654, 60, INK, alpha=ha, semibold=True)

    tl.add(s_hook, 0.0, F0 + 0.1, trans_dur=0.3)

    # ================================================================== P. Walnut comes out of her burrow
    A0 = q["fat"].start
    WAL, THIR, BUR, TREE = q["walnut"].word("Walnut"), q["walnut"].word("thirteen-lined"), q["walnut"].word("burrow"), q["walnut"].word("tree")
    S1 = 1.5
    HX = 540
    cam_w = keyed_cam([(F0 - 0.1, 1.36, 560, 1190), (WAL + 0.3, 1.24, 560, 1150), (THIR + 0.4, 1.06, 545, 1120), (A0 + 0.1, 1.12, 560, 1110)])
    L_W = (268, 905, 186)

    def up_at(t):
        """How far she is out of the hole: 0 hidden .. 1 waist-high. She ducks on "burrow" and is back for "tree"."""
        return back_out(prog(t, F0 - 0.35, F0 + 0.45), 1.1) - 0.74 * window(t, BUR - 0.12, TREE + 0.02, 0.22, 0.30)

    def s_meet(c, t, ctx):
        cam = cam_w(t)
        pose = walnut.blend(P["lookout"], P["stand"], 0.05 + 0.03 * math.sin(t * 1.9))
        pose["head"] = -0.10 + 0.14 * math.sin(t * 1.7) * prog(t, F0 + 0.5, F0 + 1.0) - 0.14 * ease(prog(t, TREE - 0.1, TREE + 0.3))
        c.save()
        cam.apply(c)
        paint(c, sc.prairie("summer"))
        sc.burrow_mouth(c)
        wx, wy = HX - 22, sc.HOLE[1] + lerp(590, 232, up_at(t))
        c.save()
        sc.hole_clip(c)
        wal(c, t, wx, wy, S1, pose, fat=0.3, look=(0.5 * math.sin(t * 1.3), 0), shadow=False)
        c.restore()
        sc.burrow_lip(c)
        c.restore()
        hx, hy, _ = walnut.head_at(pose, 0.3)
        sx, sy = cam.screen(wx + hx * S1, wy + hy * S1)
        tag(c, "Walnut", sx + 20, sy - 68 * cam.z, window(t, WAL - 0.25, THIR + 0.75, 0.25, 0.25))
        sparkles(c, sx, sy, t, WAL, r=190, n=8, r0=0.55)

        def back(cc):
            LX, LY, LR = L_W
            cc.set_source_rgba(*hexc("#e9e2c0"))
            cc.paint()
            walnut.draw_back(cc, st, LX, LY, 1.55 + 0.05 * math.sin(t * 1.2), k=ease(prog(t, THIR - 0.1, THIR + 0.8)))
        bx, by = cam.screen(wx - 22 * S1, wy - 262 * S1)
        lens_on(c, t, L_W, (bx, by), back, window(t, THIR - 0.15, BUR - 0.05, 0.35, 0.25))
        label(c, "7 dark stripes, 6 pale ones", CX, TOP_LABEL_Y, window(t, THIR + 0.1, BUR + 0.4, 0.3, 0.2), size=42)

    tl.add(s_meet, F0 - 0.05, A0 + 0.1, transition="cut")

    # ================================================================== P. autumn: round with fat
    U0 = q["ball"].start
    ROUND, FUEL = q["fat"].word("round"), q["fat"].word("fuel")
    cam_a = keyed_cam([(A0 - 0.1, 1.0, 540, 1130), (ROUND, 1.06, 540, 1120), (U0 + 0.1, 1.16, 540, 1110)])
    S2 = 1.5

    def s_autumn(c, t, ctx):
        cam = cam_a(t)
        T1, PACE = A0 + 0.75, 2.1                            # she walks in, nose down, and sits up to eat
        u = min(t, T1) - T1
        x = 520 + walnut.STRIDE_WALK * S2 * PACE * u
        sit = ease(prog(t, T1, T1 + 0.5))
        pose, dx = to(walnut.walk(TAU * PACE * u, 0.75), "eat", sit, S2)
        fat = lerp(0.85, 1.5, ease(prog(t, T1, ROUND + 0.35)))   # already plump, then truly round
        pose["head"] += 0.035 * math.sin(t * 17) * (sit > 0.95)
        mx, my = walnut.anchors(pose, fat)["mouth"]
        c.save()
        cam.apply(c)
        paint(c, sc.prairie("autumn"))
        if sit > 0.6:
            art.seed_head(c, x + dx + (mx + 4) * S2, GY + (my + 2) * S2 + 2 * math.sin(t * 17), 0.95 * ease(prog(sit, 0.6, 1)), 0.25 + 0.05 * math.sin(t * 9), n=max(3, int(9 - 5 * prog(t, T1, U0))))
        wal(c, t, x + dx, GY, S2, pose, fat=fat, chew=t * 17 * (sit > 0.95), cheek=0.85 * ease(prog(t, T1 + 0.4, ROUND + 0.5)), tail=0.25 * math.sin(t * 2.2), look=(0.3, 0.4 * (1 - sit)))
        for i in range(5):                                   # husks fall
            k = (t * 1.1 + i / 5) % 1.0
            px, py = x + dx + (mx - 10 + 9 * i) * S2 + 14 * math.sin(k * 7 + i), GY + my * S2 + 300 * k
            if sit > 0.95 and py < GY:
                ellipse(c, px, py, 6, 2.6, k * 9 + i)
                c.set_source_rgba(*hexc("#c79a4b")[:3], 1 - k)
                c.fill()
        c.restore()
        label(c, "up to 4 grams of fat a day", CX, TOP_LABEL_Y, window(t, ROUND - 0.1, U0 + 0.1, 0.3, 0.05), size=42)

    tl.add(s_autumn, A0 - 0.05, U0 + 0.1, transition="cut")

    # ================================================================== B. she curls up and goes cold
    H0, D0 = q["heart"].start, q["need"].start
    CURL, COLD = q["ball"].word("curls"), q["ball"].word("cold")
    SLOW, TEN = q["heart"].word("slows"), q["heart"].word("fewer")
    cam_b = keyed_cam([(U0 - 0.1, 1.0, 540, 1060), (CURL, 1.16, 540, 1085), (H0 - 0.1, 1.30, 540, 1090), (H0 + 0.9, 1.62, 548, 1105), (D0 + 0.1, 1.72, 548, 1105)])
    beats, bt = [], H0 - 6.0                                 # the real pace: about 250 a minute, then hardly any
    while bt < D0 + 1:
        beats.append(bt)
        bt += 1 / lerp(4.2, 0.14, ease(prog(bt, SLOW - 0.1, TEN - 0.4)))

    def beat(t):
        s = min((t - b for b in beats if b <= t), default=9)
        return math.exp(-s * 9) if s < 1 else 0.0

    START = walnut.blend(P["forage"], P["tuck"], 0.45)        # she fits her chamber: back arched, tail up along the wall
    TUCK = dict(P["tuck"], tail=[3.0, 3.6, 4.0, 4.2])
    START["tail"] = [3.0, 3.6, 4.05, 4.3]

    def s_curl(c, t, ctx):
        cam = cam_b(t)
        k1 = ease(prog(t, U0 - 0.1, CURL + 0.05))            # turns her nose under ...
        k2 = ease(prog(t, CURL - 0.05, CURL + 0.95))         # ... and rolls up
        pose = walnut.blend(START, TUCK, k1) if k2 <= 0 else walnut.blend(TUCK, P["ball"], k2)
        cold = ease(prog(t, COLD - 0.5, COLD + 0.6))
        I = organs(0.95)

        def inner(cc, A):
            art.gut(cc, *I["gut"], 0.9, 0.3, t=t, a=0.45)
            art.liver(cc, *I["liver"], 0.7, a=0.45)
            art.heart(cc, *I["heart"], 1.0, beat(t))
        c.save()
        cam.apply(c)
        paint(c, sc.burrow("autumn"))
        snow = ease(prog(t, CURL + 0.2, COLD - 0.15))        # winter comes over the land above her
        if snow > 0:
            c.set_source_surface(sc.burrow("winter"), 0, 0)
            c.paint_with_alpha(snow)
        c.save()
        sc._chamber(c, -4)                                   # her tail stays inside the walls
        c.clip()
        c.save()                                             # straw heaped up behind her legs; it sinks as she settles into it
        c.translate(0, -84 * (1 - ease(prog(k2, 0.15, 1.0))))
        paint(c, sc.nest_front())
        c.restore()
        walnut.draw(c, st, NX, NY, NS, pose, far=False, fat=0.95, blink=t > CURL - 0.15 or blinking(t, 0.2, 2.0), sleepy=0.35 * k1, breathe=2.4 * math.sin(t * lerp(2.6, 0.95, cold)), t=t,
                    inside=inner, xray=0.92 * ease(prog(t, H0 - 0.35, H0 + 0.25)), shadow=False)
        c.restore()
        paint(c, sc.nest_front())
        cool(c, 0.55 * cold)
        c.restore()
        label(c, "her body: about 5 degrees Celsius", CX, TOP_LABEL_Y, window(t, COLD - 0.55, H0 + 0.75, 0.3, 0.25), size=42)
        sa = window(t, H0 + 0.7, D0 + 0.1, 0.35, 0.05)
        if sa > 0:                                           # her heartbeats on a strip, at their real pace
            w, h, y0 = 640, 104, TOP_LABEL_Y - 52
            c.push_group()
            soft_bubble(c, CX - w / 2, y0, w, h, 1.0, r=40)
            c.save()
            rounded_rect(c, CX - w / 2 + 22, y0 + 6, w - 44, h - 12, 30)
            c.clip()
            X1, sp = CX + w / 2 - 78, 150.0
            c.move_to(CX - w / 2, y0 + 62)
            for b in beats:
                x = X1 - (t - b) * sp
                if b <= t and x > CX - w / 2 - 40:
                    for px, py in ((x - 9, 62), (x - 3, 24), (x + 4, 82), (x + 9, 62)):
                        c.line_to(min(px, X1), y0 + py)
            c.line_to(X1, y0 + 62)
            c.set_source_rgba(*art.HEART.base)
            c.set_line_width(5.5)
            c.set_line_join(cairo.LINE_JOIN_ROUND)
            c.stroke()
            art.heart(c, X1 + 18, y0 + 56, 0.95, beat(t))
            c.restore()
            c.pop_group_to_source()
            c.paint_with_alpha(sa)

    tl.add(s_curl, U0 - 0.05, D0 + 0.1, transition="cut")

    # ================================================================== M. what muscle needs
    W0 = q["urea"].start
    NEED, NIT, FOOD = q["need"].word("needs"), q["need"].word("nitrogen"), q["need"].word("food")
    G2 = sc.GAPS[1]
    cam_n = keyed_cam([(D0 - 0.1, 1.0, 540, 1130), (NEED, 1.12, 540, 1020), (NIT + 0.4, 1.16, 540, 1010), (W0 + 0.1, 1.06, 540, 1040)])

    def s_need(c, t, ctx):
        cam = cam_n(t)
        c.save()
        cam.apply(c)
        paint(c, sc.muscle())
        for i, (gx, gy) in enumerate(sc.GAPS):
            art.gap(c, gx, gy, 0.0, i, glow=window(t, NEED, FOOD + 0.2, 0.4, 0.5) * (0.6 + 0.3 * math.sin(t * 4 - i)), col=(0.30, 0.05, 0.07))      # a dark ache; gold is kept for "mended"
        for i, (gx, gy) in enumerate(sc.GAPS):               # drops of fat fall in, and bounce off again
            t0 = D0 - 0.35 + 0.33 * i
            k, b = prog(t, t0, t0 + 0.55), prog(t, t0 + 0.55, t0 + 1.75)
            if b >= 1:
                continue
            x, y = gx - 20, lerp(340, gy - 46, ease_in(k))
            if b > 0:                                        # one good hop, then it rolls out of the picture
                x += (60, 130, 200)[i] * b
                y = gy - 46 - 900 * b + 1150 * b * b
            sq = math.sin(math.pi * prog(t, t0 + 0.47, t0 + 0.75))
            c.push_group()
            art.fat_drop(c, x, y + 10 * sq, 52, 1.2 * sq)
            c.pop_group_to_source()
            c.paint_with_alpha(min(1, k * 4) * (1 - ease(prog(b, 0.65, 1))))
        up = ease(prog(t, FOOD - 0.65, FOOD - 0.2))         # it hovers over the gap, but it belongs to the food
        nx, ny = lerp(G2[0] - 20, 540, up), lerp(752, 742, up) + 9 * math.sin(t * 3.2)
        if NIT - 0.55 < t and up < 1:
            popcorn.draw_n(c, nx, ny, 2.6 * back_out(prog(t, NIT - 0.55, NIT - 0.2)) * (1 - 0.6 * up), a=1 - ease(prog(up, 0.6, 1)))
        c.restore()
        sx, sy = cam.screen(nx, ny)
        tag(c, "nitrogen", sx, sy - 52, window(t, NIT - 0.45, FOOD - 0.45, 0.2, 0.2), size=56, sub="part of all protein")
        fa = window(t, FOOD - 0.65, W0 + 0.1, 0.4, 0.05)
        if fa > 0:                                           # food carries it: but there is no food in winter
            gone = ease(prog(t, FOOD + 0.1, FOOD + 0.75))
            LX, LY, LR = 540, 742, 150

            def inner(cc):
                cc.set_source_rgba(*(lerp(a, b, gone) for a, b in zip((0.97, 0.93, 0.78), (0.86, 0.90, 0.95))))
                cc.paint()
                for i in range(3):
                    art.seed_head(cc, LX - 76 + 76 * i, LY - 6 + 5 * math.sin(t * 1.5 + i), 1.05, -0.16 + 0.16 * i + 0.04 * math.sin(t * 1.3 + i), grey=gone, a=1 - 0.72 * gone)
                for i in range(6):
                    popcorn.draw_n(cc, LX - 84 + 34 * i + 3 * math.sin(t * 2 + i), LY - 24 + (24 if i % 2 else -26), 0.95, a=1 - gone)
            lens_on(c, t, (LX, LY, LR), (LX, LY), inner, fa)
            label(c, "no food until spring", CX, TOP_LABEL_Y - 10, window(t, FOOD - 0.45, W0 + 0.1, 0.25, 0.05), size=42)

    tl.add(s_need, D0 - 0.05, W0 + 0.1, transition="cut")

    # ================================================================== P. the waste called urea
    C0 = q["cant"].start
    FULL, URE, LEAV, URI = (q["urea"].word(w) for w in ("full", "urea", "leaves", "urine"))
    UX, S3 = 500, 1.27
    cam_u = keyed_cam([(W0 - 0.1, 1.0, 540, 1130), (URE, 1.12, 520, 1130), (C0 + 0.1, 1.22, 500, 1140)])
    L_U = (330, 745, 160)
    way = [(0.60, -0.36), (0.46, -0.10), (0.30, -0.12), (0.10, -0.50)]          # liver, along the back, down to the bladder

    def s_urea(c, t, ctx):
        cam = cam_u(t)
        sq = ease(prog(t, LEAV - 0.5, LEAV + 0.1))           # she sinks on her haunches, tail up
        pose = walnut.blend(P["stand"], P["eat"], 0.10 * sq)
        for key in ("fn", "ff", "hn", "hf", "hang", "fpn", "fpf"):
            pose[key] = P["stand"][key]
        pose["base"] = (pose["base"][0], pose["base"][1] + 12 * sq)
        pose["head"] = -0.04 + 0.06 * math.sin(t * 1.5)
        pose["tail"] = [a + 0.42 * sq * (0.5 + 0.2 * i) for i, a in enumerate(pose["tail"])]
        b = walnut.Body(pose, 0.3)
        bl, out = b.at(*way[3]), b.at(0.02, -0.9)
        full = prog(t, W0, LEAV) * (1 - 0.6 * prog(t, LEAV, URI + 0.5))

        def inner(cc, A):
            art.liver(cc, *b.at(*way[0]), 0.85, glow=0.6 + 0.4 * math.sin(t * 4))
            ellipse(cc, bl[0], bl[1], 13 + 10 * full, 11 + 8 * full)
            cc.set_source_rgba(*hexc("#f2d27a")[:3], 0.95)
            cc.fill_preserve()
            cc.set_source_rgba(*hexc("#8a6a2c"))
            cc.set_line_width(2.6)
            cc.stroke()
            for i in range(7):
                u = (t * 0.62 + i / 7) % 1.0
                k = u * 3
                j = min(2, int(k))
                p0, p1 = b.at(*way[j]), b.at(*way[j + 1])
                popcorn.draw_urea(cc, lerp(p0[0], p1[0], k - j), lerp(p0[1], p1[1], k - j), 0.30, t * 1.2 + i, a=min(1, u * 8, (1 - u) * 8))
        wox, woy = UX + out[0] * S3, GY + out[1] * S3
        c.save()
        cam.apply(c)
        paint(c, sc.prairie("summer"))
        art.puddle(c, wox + 4, GY + 12, ease(prog(t, LEAV + 0.15, URI + 0.5)))
        wal(c, t, UX, GY, S3, pose, fat=0.3, inside=inner, xray=0.95 * ease(prog(t, W0 + 0.1, W0 + 0.6)), look=(0.2, -0.2))
        if LEAV < t < URI + 0.7:
            for i in range(6):
                k = (t * 2.6 + i / 6) % 1.0
                ellipse(c, wox + 4 + 3 * math.sin(i * 2), lerp(woy, GY + 8, k * k), 3.4, 6.5)
                c.set_source_rgba(*hexc("#f4d56f")[:3], 0.95)
                c.fill()
        c.restore()
        p = b.at(*way[2])

        def big(cc):
            cc.set_source_rgba(*hexc("#fdeadb"))
            cc.paint()
            popcorn.draw_urea(cc, L_U[0], L_U[1] + 6 + 4 * math.sin(t * 1.7), 2.5, 0.16 * math.sin(t * 1.3))
        lens_on(c, t, L_U, cam.screen(UX + p[0] * S3, GY + p[1] * S3), big, window(t, FULL - 0.3, C0 + 0.1, 0.4, 0.05))
        tag(c, "urea", 690, 775, window(t, URE - 0.15, C0 + 0.1, 0.25, 0.05), sub="two parts nitrogen", pointer=False, size=56)

    tl.add(s_urea, W0 - 0.05, C0 + 0.1, transition="cut")

    # ================================================================== B. she can't break it, someone inside her can
    N0 = q["popcorn"].start
    BRK, SOME, INSD = q["cant"].word("break"), q["cant"].word("Someone"), q["cant"].word("inside")
    Ig = organs(0.8)
    gp = NX + Ig["gut"][0] * NS, NY + Ig["gut"][1] * NS
    cam_c = keyed_cam([(C0 - 0.1, 1.12, 540, 1060), (SOME - 0.1, 1.2, 540, 1060), (INSD + 0.2, 1.7, gp[0], gp[1] + 20), (N0 - 0.05, 2.7, gp[0], gp[1] + 10), (N0 + 0.5, 3.1, gp[0], gp[1] + 10)])
    L_C = (540, 700, 168)

    def s_cant(c, t, ctx):
        cam = cam_c(t)
        tug = max(0.0, math.sin((t - BRK + 0.25) * 7.0)) * window(t, BRK - 0.3, SOME - 0.25, 0.1, 0.1)
        g_ = ease(prog(t, SOME - 0.1, INSD + 0.1))

        def inner(cc, A):
            art.muscles(cc, P["ball"], 0.8, a=0.35)
            art.liver(cc, *Ig["liver"], 0.8, a=0.75 * (1 - 0.5 * g_))
            art.gut(cc, *Ig["gut"], 1.15, 0.3, t=t * 1.6, glow=g_)
            for i in range(5):
                u = (t * 0.35 + i / 5) % 1.0
                popcorn.draw_urea(cc, lerp(Ig["liver"][0], Ig["heart"][0], u) + 10 * math.sin(i * 3 + t), lerp(Ig["liver"][1], Ig["heart"][1], u) + 12 * math.cos(i * 2 + t), 0.26, t + i,
                                  a=min(1, u * 6, (1 - u) * 6) * (1 - g_))
        c.save()
        cam.apply(c)
        paint(c, sc.burrow("winter"))
        asleep(c, t, fat=0.8, inside=inner, xray=0.95)
        cool(c, 0.4 * (1 - 0.6 * g_))
        c.restore()

        def big(cc):
            LX, LY, LR = L_C
            cc.set_source_rgba(*hexc("#fdeadb"))
            cc.paint()
            popcorn.draw_urea(cc, LX + 5 * tug * math.sin(t * 60), LY + 8, 2.6 * (1 + 0.05 * tug), 0.0, split=0.20 * tug)
            for m in (-1, 1):                                # pulled both ways: it holds
                for k in range(3):
                    x0 = LX + m * (112 + 10 * k + 8 * tug)
                    cc.move_to(x0, LY - 42 + 20 * k)
                    cc.line_to(x0 + m * 20 * tug, LY - 42 + 20 * k)
                    cc.set_source_rgba(*INK[:3], 0.55 * min(1, tug * 1.5))
                    cc.set_line_width(5)
                    cc.set_line_cap(cairo.LINE_CAP_ROUND)
                    cc.stroke()
        hx, hy = cam.screen(NX + Ig["liver"][0] * NS, NY + Ig["liver"][1] * NS)
        lens_on(c, t, L_C, (hx, hy), big, window(t, C0 - 0.1, SOME + 0.1, 0.35, 0.3))

    tl.add(s_cant, C0 - 0.05, N0 + 0.45, transition="cut")

    # ================================================================== G. Popcorn at work (one place, one camera)
    L0 = q["less"].start
    PC, BAC = q["popcorn"].word("Popcorn"), q["popcorn"].word("bacterium")
    S0, SEEP, SPL = q["split"].start, q["split"].word("seeps"), q["split"].word("splits")
    K0, SOMN, ENDS = q["back"].start, q["back"].word("nitrogen"), q["back"].word("ends")
    KM = ENDS - 0.12                                         # cut to the muscle
    cam_g = keyed_cam([(N0 - 0.1, 1.30, 540, 880), (PC, 1.22, 540, 900), (BAC + 0.6, 1.02, 540, 1130), (S0 - 0.2, 1.05, 540, 1140), (SEEP + 0.4, 1.10, 540, 1150), (SPL + 0.5, 1.14, 540, 1150),
                       (K0 + 0.2, 1.12, 540, 1160), (KM + 0.1, 1.16, 560, 1170)])
    PX, PY, FLOW = 540, 905, 120.0

    def vessel(c, t):
        """Blood runs to the right and carries urea."""
        y0, y1 = sc.VESSEL
        r = rng(1990)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for i in range(16):                                  # the flow: soft streaks (a red cell would be wider than the picture's vessel)
            x, y, ln = (r.uniform(0, 1400) + FLOW * 1.3 * t) % 1400 - 160, lerp(y0 + 14, y1 - 14, r.random()), r.uniform(40, 120)
            c.move_to(x, y)
            c.line_to(x + ln, y + 2)
            c.set_source_rgba(*hexc("#f0a394")[:3], 0.45)
            c.set_line_width(r.uniform(4, 8))
            c.stroke()
        for i in range(6):
            popcorn.draw_urea(c, (206.7 * i + FLOW * t) % 1240 - 80, (y0 + y1) / 2 + 16 * math.sin(i * 2.3 + t), 0.82, 0.5 * math.sin(t + i * 2))

    def crowd(c, t):
        r = rng(1991)
        cols = ("#c58f86", "#a8a271", "#b79cb4", "#cf9f6a")
        for i, (x0, y0) in enumerate(((150, 640), (985, 690), (245, 1085), (900, 1060), (270, 735), (1010, 850), (60, 900), (800, 740))):
            x, y = drift(t + i * 1.9, x0, y0, 20, 14, 0.7)
            popcorn.draw_rod(c, st, x, y, r.uniform(0.62, 0.86), r.uniform(-1.2, 1.2) + 0.14 * math.sin(t * 0.8 + i), cols[i % 4], seed=1992 + i, alpha=0.62, round_=i % 3 == 1, long_=r.uniform(0.7, 1.3))

    def gate(x):
        """The nearest gap between two lining cells."""
        return round((x - sc.CELL / 2) / sc.CELL) * sc.CELL + sc.CELL / 2

    X_IN = [(S0 - 0.15, 400), (S0 + 0.35, 680)]              # (when it leaves the blood, roughly where)
    HIT = [SPL - 0.05, SPL + 0.10]                           # when each one comes apart, one at either end of her

    def s_gut(c, t, ctx):
        cam = cam_g(t)
        enter = ease(prog(t, N0 - 0.2, PC + 0.2))
        px, py = drift(t, lerp(330, PX, enter), lerp(720, PY, enter), 12, 10, 1.1)
        eat = window(t, SEEP - 0.05, SPL - 0.05, 0.2, 0.15)
        sq = math.sin(math.pi * prog(t, SPL - 0.1, SPL + 0.35))
        c.save()
        cam.apply(c)
        paint(c, sc.gut_wall())
        crowd(c, t)
        vessel(c, t)
        bg.motes(c, t, n=24, y0=420, y1=1180, seed=9, col=(1, 0.95, 0.8), a=0.5)
        pop(c, t, px, py, 1.5, ang=0.06 * math.sin(t * 0.9) - 0.5 * (1 - enter), munch=eat * (0.65 + 0.35 * math.sin(t * 16)), glow=window(t, SPL - 0.35, SPL + 0.8, 0.3, 0.6), squash=1.3 * sq,
            happy=0.7 + 0.3 * ease(prog(t, SPL, SPL + 0.3)), look=(0.3 * math.sin(t * 1.1), 0.9 * window(t, S0 - 0.2, SPL, 0.3, 0.2)))
        for j, ((t0, x0), h) in enumerate(zip(X_IN, HIT)):   # out of the blood, between two cells, into one end of her (never over her face)
            m = -1 if j == 0 else 1
            ex, ey, gx = px + m * 134, py + 2, gate(x0)
            if t0 < t < h + 0.25:
                k1, k2 = ease(prog(t, t0, t0 + 0.5)), ease(prog(t, t0 + 0.5, h - 0.2))
                pull = ease(prog(t, h - 0.1, h + 0.25))      # ... and pulled apart there
                x = lerp(lerp(x0 - 60, gx, k1), ex, k2)
                y = lerp(lerp((sc.VESSEL[0] + sc.VESSEL[1]) / 2, sc.LINING[0] - 30, k1), ey, k2)
                popcorn.draw_urea(c, x, y, lerp(lerp(0.95, 1.2, k1), 0.80, k2), 0.5 * math.sin(t * 2 + x0) * (1 - k2), split=0.55 * pull)
            k = ease(prog(t, h + 0.2, h + 0.8))
            if t < h + 0.2:
                continue
            for i in (0, 1):
                tx_, ty_ = PX + m * (268 - 34 * i), PY - 46 + 118 * i
                d = (-1 if i == 0 else 1) * m                # the outer ball goes up, the inner one down
                x, y = lerp(ex - d * 34, tx_, k) + 6 * math.sin(t * 2 + i + j), lerp(ey - 7, ty_, k) + 7 * math.sin(t * 1.7 + 2 * i + j) * k
                z = lerp(0.80, 1.5, k)
                t1 = SOMN - 0.45 + 0.16 * (2 * j + i)
                if j == 1 and i == 0:                        # she keeps one herself: only "some of" it goes back
                    kk = ease(prog(t, SOMN - 0.2, SOMN + 0.4))
                    if kk < 1:
                        popcorn.draw_n(c, lerp(x, ex, kk), lerp(y, ey, kk), z * (1 - 0.6 * kk), a=1 - ease(prog(kk, 0.6, 1)))
                else:
                    go = prog(t, t1, t1 + 0.9)
                    x = lerp(x, gate((135, 405, 0, 945)[2 * j + i]), ease(min(1, go * 1.5)))
                    y = lerp(y, 1436, ease_in(go) if go < 1 else 1)
                    popcorn.draw_n(c, x + max(0.0, t - t1 - 0.9) * FLOW * 1.6, y, z)
            up = prog(t, h + 0.2, h + 2.2)                   # the grey part drifts off as gas
            if up < 1:
                popcorn._ball(c, ex + 18 * math.sin(up * 7 + j), ey + 3 - 270 * up, 15, popcorn.MIDDLE, 1 - ease(prog(up, 0.5, 1)))
        c.restore()
        sx, sy = cam.screen(px, py - 88)
        tag(c, "Popcorn", sx, sy, window(t, PC - 0.25, BAC + 0.70, 0.2, 0.25))
        sparkles(c, sx, sy + 110, t, PC, r=260, n=9, r0=0.62)
        sparkles(c, *cam.screen(px, py), t, SPL + 0.02, r=240, n=10, r0=0.5)
        label(c, "one of many kinds, drawn far too big", CX, TOP_LABEL_Y, window(t, BAC + 0.6, S0 + 0.45, 0.3, 0.2), size=40)
        label(c, "only some gut bacteria can do this", CX, TOP_LABEL_Y, window(t, SPL - 0.1, KM + 0.1, 0.3, 0.05), size=40)

    tl.add(s_gut, N0, KM + 0.05, transition="iris", trans_dur=0.45, iris_center=lambda t: cam_c(t).screen(*gp), iris_r0=90)

    # ------------------------------------------------------------------ and into the muscle
    MUSC = q["back"].word("muscles")
    cam_k = keyed_cam([(KM - 0.1, 1.04, 560, 1080), (MUSC + 0.4, 1.20, 540, 1030), (L0 + 0.1, 1.26, 540, 1020)])

    def s_mend(c, t, ctx):
        cam = cam_k(t)
        c.save()
        cam.apply(c)
        paint(c, sc.muscle())
        for i, (gx, gy) in enumerate(sc.GAPS):
            h = KM + 0.62 + 0.24 * i
            art.gap(c, gx, gy, ease(prog(t, h, h + 0.5)), i, glow=window(t, h, h + 1.6, 0.25, 1.0))
        for i, (gx, gy) in enumerate(sc.GAPS):
            h = KM + 0.62 + 0.24 * i
            k = ease(prog(t, h - 0.8, h))
            popcorn.draw_n(c, lerp(gx - 520, gx, k), lerp(1180 - 60 * i, gy, k) - 70 * math.sin(math.pi * k), 2.4 * (1 + 0.16 * math.sin(math.pi * prog(t, h, h + 0.3))))
        c.restore()
        sx, sy = cam.screen(540, 880)
        sparkles(c, sx, sy, t, MUSC, r=360, n=12, r0=0.5)
        label(c, "a new building block in each gap", CX, TOP_LABEL_Y, window(t, KM + 0.6, L0 + 0.1, 0.3, 0.05), size=42)

    tl.add(s_mend, KM, L0 + 0.1, transition="cut")

    # ================================================================== C. how we know
    T0 = q["late"].start
    REM, FAR, REA = q["less"].word("removed"), q["less"].word("far"), q["less"].word("reached")
    S4 = 1.3
    ROWS = (930, 1410)
    cam_t = keyed_cam([(L0 - 0.1, 0.94, 540, 1130), (REM + 0.4, 1.0, 540, 1130), (T0 + 0.1, 1.08, 545, 1130)])

    def s_test(c, t, ctx):
        c.save()
        c.translate(0, 170)
        paint(c, bg.parchment())
        c.restore()
        cam = cam_t(t)
        fat = 0.3
        lost = ease(prog(t, REM - 0.1, REM + 0.8))
        c.save()
        cam.apply(c)
        for row, y in enumerate(ROWS):
            pose = walnut.blend(P["stand"], P["forage"], 0.16 + 0.16 * math.sin(t * 1.5 + 2.4 * row))      # they look about, nose up and down
            b = walnut.Body(pose, fat)
            gu, spots = b.at(0.40, -0.42), middles(pose, fat)
            got = prog(t, FAR - 0.9, REA + 1.0) * (1.0 if row == 0 else 0.22)

            def inner(cc, A):
                art.muscles(cc, pose, fat, dots=got, mark=1.0, seed=3 + row)
                art.gut(cc, *gu, 0.92, 0.0, crowd=1.0 if row == 0 else 1 - 0.86 * lost, t=t)
                for i in range(14 if row == 0 else 3):       # the marked nitrogen on its way out of the gut
                    t1 = FAR - 1.0 + (0.16 if row == 0 else 0.75) * i
                    k = prog(t, t1, t1 + 0.8)
                    if 0 < k < 1:
                        g = spots[i % len(spots)]
                        popcorn.draw_n(cc, lerp(gu[0], g[0], ease(k)), lerp(gu[1], g[1], ease(k)) - 16 * math.sin(math.pi * k), 0.50, 1.0)
            c.push_group()
            wal(c, t + 1.3 * row, 560, y, S4, pose, fat=fat, inside=inner, xray=0.97, tail=0.2 * math.sin(t * 1.7 + row), happy=0.3)
            c.pop_group_to_source()
            c.paint_with_alpha(ease(prog(t, L0 - 0.1 + 0.2 * row, L0 + 0.35 + 0.2 * row)))
        c.restore()
        ly = [cam.screen(540, y - 312)[1] for y in ROWS]
        label(c, "all its gut bacteria", CX, ly[0], window(t, L0 + 0.15, T0 + 0.1, 0.3, 0.05), size=40)
        label(c, "most of them gone", CX, ly[1], window(t, REM, T0 + 0.1, 0.3, 0.05), size=40)
        ma = window(t, L0 + 0.7, T0 + 0.1, 0.3, 0.05)
        label(c, "marked, so it can be followed", CX + 46, 488, ma, size=40)
        popcorn.draw_n(c, 238, 488, 1.9 * back_out(ma), 1.0, ma)

    tl.add(s_test, L0 - 0.05, T0 + 0.1, transition="cut")

    # ================================================================== B. late winter
    O0, E0 = q["only"].start, q["spring"].start
    STR = q["late"].word("strongest")
    HELP = q["only"].word("helps")
    Il = organs(0.45)
    cam_l = keyed_cam([(T0 - 0.1, 1.0, 540, 1000), (STR + 0.1, 1.34, 540, 1070), (O0, 1.50, 540, 1085), (E0 + 0.1, 1.70, 540, 1095)])

    def s_late(c, t, ctx):
        cam = cam_l(t)
        own = window(t, O0 + 0.1, HELP - 0.1, 0.3, 0.3)
        hp = ease(prog(t, HELP - 0.35, HELP + 0.1))
        spots = middles(P["ball"], 0.45)

        def inner(cc, A):
            art.muscles(cc, P["ball"], 0.45, glow=0.45 + 0.35 * math.sin(t * 3), dots=lerp(0.25, 1.0, ease(prog(t, T0, O0))), seed=5, size=lerp(0.86, 1.06, ease(prog(t, T0, E0))))
            art.liver(cc, *Il["liver"], 0.85, a=0.95, glow=own)
            art.gut(cc, *Il["gut"], 1.05, 0.3, t=t * 1.5, glow=0.7 * (1 - own) + 0.3 * hp)
            for i in range(12):
                u = (t * 0.75 + i / 12) % 1.0
                g = spots[i % len(spots)]
                popcorn.draw_n(cc, lerp(Il["gut"][0], g[0], ease(u)), lerp(Il["gut"][1], g[1], ease(u)), 0.36, a=min(1, u * 6, (1 - u) * 6) * (1 - 0.75 * own))
                if own > 0 and i % 2:                        # her own loop, round the liver
                    popcorn.draw_n(cc, Il["liver"][0] + 46 * math.cos(TAU * u), Il["liver"][1] + 34 * math.sin(TAU * u), 0.34, a=own)
        c.save()
        cam.apply(c)
        paint(c, sc.burrow("late"))
        for i in range(7):                                   # the snow is melting: drops run off the dry grass
            k = (t * 0.8 + i * 0.37) % 1.0
            c.arc(320 + 105 * i, sc.TOP - 110 + 95 * k * k, 4.5, 0, TAU)
            c.set_source_rgba(*hexc("#dcecfb")[:3], 0.95)
            c.fill()
        asleep(c, t, fat=0.45, inside=inner, xray=0.95)
        cool(c, 0.22)
        c.restore()
        label(c, "2 to 3 times more than in summer", CX, TOP_LABEL_Y, window(t, STR - 0.1, O0 + 0.15, 0.3, 0.2), size=42)
        label(c, "her own body recycles some too", CX, TOP_LABEL_Y, window(t, O0 + 0.2, HELP + 0.1, 0.3, 0.25), size=42)
        sx, sy = cam.screen(NX + Il["gut"][0] * NS, NY + Il["gut"][1] * NS)
        sparkles(c, sx, sy, t, HELP, r=230, n=9, r0=0.5)

    tl.add(s_late, T0 - 0.05, E0 + 0.1, transition="cut")

    # ================================================================== P. spring
    Z0 = q["end"].start
    CLI, THIN, HUN, RUNW = (q["spring"].word(w) for w in ("climbs", "thin", "hungry", "run"))
    HS = 268                                                 # the hole, off to the left: she stands on firm ground beside it
    cam_s = keyed_cam([(E0 - 0.1, 1.24, 436, 1180), (CLI + 0.1, 1.20, 450, 1170), (THIN + 0.1, 1.05, 540, 1130), (Z0 + 0.1, 1.0, 540, 1130)])
    S5 = 1.3
    GO = RUNW - 0.06
    XS = 530                                                 # where she stands, once she is out
    C0_, C1_ = CLI - 0.42, THIN + 0.26                       # the climb

    def moved(pose, dx, dy, **kw):
        q_ = dict(pose, **kw)
        for key in ("base", "fn", "ff", "hn", "hf"):
            q_[key] = (pose[key][0] + dx, pose[key][1] + dy)
        return q_
    _down = [2.2, 1.9, 1.75, 1.7]
    UPR = moved(walnut.blend(P["lookout"], P["stand"], 0.06), (HS - 22 - XS) / S5, (sc.HOLE[1] + 250 - GY) / S5, head=-0.16, under=1.0, tail=_down)
    CLIMB = [(0.0, UPR),                                     # all in one place (XS, GY), so hands and feet stay where they land
             (0.36, dict(UPR, base=(-236, 92), ang=[-1.15, -1.10, -1.0, -.88, -.76, -.66, -.60, -.56], head=-0.14, fn=(-80, -10), ff=(-58, -12), hn=(-210, 150), hf=(-190, 150), hang=0.2, fpn=0.15, fpf=0.15)),
             (0.68, dict(UPR, base=(-182, -42), ang=[-.66, -.54, -.38, -.22, -.12, -.16, -.42, -.64], head=-0.10, fn=(4, -8), ff=(38, -9), hn=(-128, -9), hf=(-176, 40), hang=0.0, fpn=0.1, fpf=0.1, under=0.6,
                        tail=[2.45, 2.25, 2.1, 2.0])),
             (1.0, P["stand"])]

    def s_spring(c, t, ctx):
        cam = cam_s(t)
        c.save()
        cam.apply(c)
        paint(c, sc.prairie("spring"))
        sc.burrow_mouth(c, HS)
        sc.burrow_lip(c, HS)
        if t < GO:                                           # nose, head, shoulders; hands on the rim, up and out; a shake, a sniff
            u = back_out(prog(t, E0 - 0.3, CLI - 0.4), 0.9)
            k = prog(t, C0_, C1_)
            sniff = window(t, HUN - 0.25, GO - 0.05, 0.25, 0.2)
            pose = glide(CLIMB, k) if k < 1 else walnut.blend(P["stand"], P["forage"], 0.85 * sniff)
            if k < 1:                                        # the hands step, they don't slide
                for key, pa, pb in (("fn", 0.36, 0.60), ("fn", 0.68, 0.94), ("ff", 0.24, 0.48), ("ff", 0.56, 0.82)):
                    pose[key] = (pose[key][0], pose[key][1] - 16 * math.sin(math.pi * prog(k, pa, pb)))
                for key, (gx, gy_), ka, kb in (("hn", (-122, -7), 0.56, 0.74), ("hf", (-94, -9), 0.72, 0.92)):      # one hind foot after the other over the rim
                    up, over = ease(prog(k, ka, lerp(ka, kb, 0.5))), ease(prog(k, lerp(ka, kb, 0.35), kb))
                    pose[key] = (lerp(-192, gx, over), lerp(max(40.0, pose["base"][1] + 70), gy_ - 8, up) + 8 * over)
                pose["head"] += 0.10 * math.sin(t * 3.1) * (1 - ease(k))
            else:
                pose["hn"], pose["hf"] = P["stand"]["hn"], P["stand"]["hf"]
            crouch = ease(prog(t, GO - 0.22, GO))
            pose["base"] = (pose["base"][0] - 10 * crouch, pose["base"][1] + 12 * crouch)
            shake = math.sin((t - C1_) * 46) * window(t, C1_ - 0.05, HUN - 0.2, 0.1, 0.15)
            pose["head"] += 0.06 * shake
            drop = 130 * ease_in(prog(k, 0.62, 1.0))
            st.shadow(c, XS - 27.6 * S5, GY + 2, 170 * S5, 15 * S5, 0.26 * ease(prog(k, 0.45, 1.0)))
            c.save()
            if k < 1:
                sc.climb_clip(c, HS, sc.HOLE[1], drop)
            wal(c, t, XS + 4 * shake, GY + lerp(340, 0, u), S5, pose, fat=0.0, shadow=False, tail=0.3 * math.sin(t * 3) * ease(k), look=(0.4, lerp(-0.4, 0.5 * sniff, ease(k))))
            c.restore()
            sc.rim_line(c, HS, sc.HOLE[1], 1 - ease(prog(k, 0.40, 0.62)))
        else:                                                # off she goes, low and straight
            cyc = 2.4
            ramp = lambda k: k - 0.12 * (1 - math.exp(-k / 0.12))
            wal(c, t, XS + walnut.STRIDE_RUN * S5 * cyc * ramp(t - GO), GY, S5, walnut.run(TAU * cyc * ramp(t - GO)), fat=0.0, blink=False)
            for i in range(8):                               # a little dust from her hind feet
                u = prog(t, GO + 0.09 * i, GO + 0.09 * i + 0.7)
                if 0 < u < 1:
                    dx = XS + walnut.STRIDE_RUN * S5 * cyc * ramp(0.09 * i) - 90
                    c.arc(dx - 30 * u, GY - 6 - 40 * u, 10 + 22 * u, 0, TAU)
                    c.set_source_rgba(*hexc("#d8bb8e")[:3], 0.5 * (1 - u))
                    c.fill()
        c.restore()
        label(c, "up to a third lighter than in autumn", CX, TOP_LABEL_Y, window(t, THIN - 0.15, RUNW + 0.35, 0.3, 0.25), size=42)

    tl.add(s_spring, E0 - 0.05, Z0 + 0.1, transition="cut")

    # ================================================================== P. the end
    WAS, KEPT, STRG = q["end"].word("waste"), q["end"].word("helped"), q["end"].word("strong")
    Y1 = q["end"].end + 1.0
    ZX, S6 = 470, 1.62
    cam_z = keyed_cam([(Z0 - 0.1, 1.0, 540, 1130), (KEPT, 1.08, 540, 1110), (Y1 + 0.2, 1.16, 540, 1095)])
    L_Z = (776, 1040, 148)

    def s_final(c, t, ctx):
        cam = cam_z(t)
        rise = lerp(0.5, 1.0, ease(prog(t, Z0 - 0.1, Z0 + 0.7)))      # already half up, her face clear of the app's buttons
        pose, dx = to("forage", "lookout", rise, S6)
        pose["head"] += (0.10 * math.sin(t * 1.4) - 0.06) * rise
        gu = walnut.Body(pose, 0.15).at(0.36, -0.40)

        def inner(cc, A):
            art.muscles(cc, pose, 0.15, glow=ease(prog(t, KEPT, STRG)) * (0.6 + 0.4 * math.sin(t * 3)), dots=ease(prog(t, WAS, STRG)), seed=7)
            art.gut(cc, *gu, 0.85, -1.4, t=t, glow=0.6)
        x0 = ZX + 108
        c.save()
        cam.apply(c)
        paint(c, sc.prairie("spring"))
        wal(c, t, x0 + dx, GY, S6, pose, fat=0.15, inside=inner, xray=0.9 * window(t, WAS - 0.3, Y1 + 0.5, 0.5, 0.1), look=(0.4 * math.sin(t * 0.9), 0), tail=0.2 * math.sin(t * 1.5), happy=0.8)
        c.restore()

        def big(cc):
            LX, LY, LR = L_Z
            g = cairo.RadialGradient(LX, LY, 20, LX, LY, LR)
            g.add_color_stop_rgba(0, *hexc("#f8dcb6"))
            g.add_color_stop_rgba(1, *hexc("#e2a883"))
            cc.set_source(g)
            cc.paint()
            pop(cc, t, LX + 6 * math.sin(t * 1.2), LY + 22 + 6 * math.sin(t * 1.8), 0.92, happy=1.0, ang=0.06 * math.sin(t * 1.1))
            for i in range(4):
                popcorn.draw_n(cc, LX - 96 + 64 * i + 5 * math.sin(t * 1.5 + i), LY - 84 + 14 * math.sin(t * 2 + i * 1.7), 1.15)
        lens_on(c, t, L_Z, cam.screen(x0 + dx + gu[0] * S6, GY + gu[1] * S6), big, window(t, WAS - 0.35, Y1 + 0.5, 0.4, 0.1))
        hx, hy, _ = walnut.head_at(pose, 0.15)
        sx, sy = cam.screen(x0 + dx + hx * S6, GY + hy * S6)
        sparkles(c, sx, sy + 30, t, STRG, r=250, n=12, r0=0.5)

    tl.add(s_final, Z0 - 0.05, Y1 + 0.2, transition="cut")

    # ================================================================== end card
    def s_end(c, t, ctx):
        card(c)
        ta = ease(prog(t, Y1 + 0.1, Y1 + 0.5))
        pose = walnut.blend(P["lookout"], P["stand"], 0.03 + 0.03 * math.sin(t * 1.3))
        pose["head"] += 0.08 * math.sin(t * 1.1)
        wal(c, t, 330, 690, 1.12, pose, fat=0.3, happy=0.8, tail=0.2 * math.sin(t * 1.4))
        pop(c, t, 745 + 8 * math.sin(t * 1.2), 560 + 10 * math.sin(t * 1.9), 1.2, happy=1.0, ang=-0.08 + 0.05 * math.sin(t))
        sub = hexc("#8a5a3a")
        tx.center(c, "Ictidomys tridecemlineatus", CX, 800, 60, INK, alpha=ta, italic=True)
        tx.center(c, "the thirteen-lined ground squirrel", CX, 854, 38, sub, alpha=ta * 0.9, italic=True)
        tx.center(c, "Alistipes", CX, 946, 60, INK, alpha=ta, italic=True)
        tx.center(c, "a group of gut bacteria, some can split urea", CX, 1000, 38, sub, alpha=ta * 0.9, italic=True)
        brand_plate(c, CX, 1180, ease(prog(t, Y1 + 0.2, Y1 + 0.7)))
        c.restore()

    tl.add(s_end, Y1, DUR + 0.1, transition="cut")

    # ================================================================== audio
    moods = [(0.0, "sleepy"), (Y0, "curious"), (F0, "playful"), (A0, "cozy"), (U0, "sleepy"), (H0, "quiet"), (D0, "curious"), (W0, "playful"), (C0, "mystery"),
             (N0, "playful"), (S0, "curious"), (K0, "wonder"), (L0, "curious"), (T0, "sleepy"), (O0, "cozy"), (E0, "playful"), (Z0, "finale")]
    make_audio = episode_audio(DUR, Q, SCRIPT, SFX, track, moods)
    return tl, ctx, make_audio, Q


LOOK = ["teaser", "without", "muscle", "walnut", "thirteen", "burrow", "tree", "autumn", "fuel", "deep", "curls", "cold", "beats", "ten", "fat", "nitrogen", "food",
        "urea", "urine", "apart", "inside", "popcorn", "gut", "seeps", "splits", "back", "muscles", "removed", "less", "strongest", "only", "climbs", "thin", "run", "waste", "strong", "end"]


def look_times(Q):
    q = Q
    return dict(zip(LOOK, [
        0.0, q["hook"].end, q["yet"].end, q["walnut"].word("Walnut") + 0.3, q["walnut"].word("thirteen-lined") + 1.1, q["walnut"].word("burrow") + 0.12, q["walnut"].end,
        q["fat"].word("autumn") + 0.1, q["fat"].end, q["ball"].word("Deep") + 0.3, q["ball"].word("curls") + 0.4, q["ball"].end, q["heart"].word("over"), q["heart"].end + 0.2,
        q["need"].word("can't") + 0.2, q["need"].word("nitrogen") + 0.45, q["need"].end, q["urea"].word("urea") + 0.3, q["urea"].end, q["cant"].word("break") + 0.1,
        q["cant"].word("inside") + 0.3, q["popcorn"].word("Popcorn") + 0.2, q["popcorn"].end, q["split"].word("seeps") + 0.2, q["split"].word("splits") + 0.5, q["back"].word("nitrogen") + 0.3,
        q["back"].end, q["less"].word("removed") + 0.5, q["less"].end, q["late"].end, q["only"].word("only") + 0.3, q["spring"].word("climbs") + 0.2, q["spring"].word("thin") + 0.3,
        q["spring"].word("run") + 0.15, q["end"].word("waste") + 0.2, q["end"].end + 0.3, q["end"].end + 3.0]))


def key_times(Q):
    return list(look_times(Q).values())


def main():
    """`python -m episodes.<pkg>.episode stills|look|render|captions|check` — same as `python -m engine.ep <cmd> <ep>`."""
    from engine.ep import episode_main
    episode_main(__file__)


if __name__ == "__main__":
    main()
