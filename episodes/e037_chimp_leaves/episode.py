"""Episode 037 — Clementine and Ziti: the chimp who swallows leaves without chewing.

Settings:
  F  the forest floor (scenery.forest: day / rain / dawn / late) with the rough-leaved bush; Clementine sits at (SX, GY), scale CS
  G  inside her large intestine (scenery.colon, smooth wall): Ziti, other worms and folded leaves share ONE scale (GL)
  T  the scientists' tray (scenery.tray), same worm : leaf scale as G
  C  parchment cards
The leaves leave her as clean folded leaves (no dung). Scientific names are on the end card only.
Run:
    .venv/Scripts/python -m engine.ep look e037
"""
import math
import os

from characters import clementine as k
from characters import ziti as z
from engine import backgrounds as bg
from engine import style as styles
from engine import text as tx
from engine.core import TAU, back_out, clamp, ease, ease_in, ellipse, hexc, lerp, prog, rng, rounded_rect, squash, window
from engine.kit import brand_plate, card, episode_audio, framed, keyed_cam, lens_on, paint
from engine.scene import Timeline, label, sparkles, tag
from engine.voice import narrate
from episodes.e037_chimp_leaves import scenery as sc
from episodes.e037_chimp_leaves.script import SCRIPT, SFX

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = "037-chimp-swallows-leaves"
INK = hexc("#3a2a1a")
CX = 540
GY, CS = 1420.0, 0.98                       # the ground line and Clementine's scale
BX = 330.0                                  # where she sits beside the bush
TO_BUSH = (125.0, 60.0)                     # her hand's way from her lips to the bush, in head units
GL = 2.5                                    # folded-leaf scale beside a 48 px thick worm


def eyelid(t, off=0.0, every=3.4):
    return 0.0 if ((t + off) % every) < 0.13 else 1.0


def head_world(x, p, s=CS):
    """A point in head units (sitting, head up) -> scene."""
    return x + s * (k.SIT_HEAD[0] + p[0]), GY + s * (k.SIT_HEAD[1] + p[1])


def eat(t, t0, T, plain=False, last=False):
    """One leaf from the bush to her stomach in T seconds: bring, fold, feed in, lips close, gulp, hand back. -> draw() arguments."""
    u = (t - t0) / T
    if u < 0:
        u = 0.0
    out = dict(feed=True, plain=plain)
    b = 1 - ease(prog(u, 0.0, 0.24))
    back = ease(prog(u, 0.66, 0.98)) * (0.55 if last else 1.0)
    fold = 0.0 if plain else ease(prog(u, 0.26, 0.50))
    lo = lerp(1.0, 0.42, ease(prog(u, 0.32, 0.60))) if u < 0.60 else lerp(0.42, 0.0, ease(prog(u, 0.60, 0.70)))
    out["mouth"] = 0.72 * ease(prog(u, 0.06, 0.22)) * (1 - ease(prog(u, 0.62, 0.74)))
    if u < 0.66:
        out.update(leaf_out=lo, fold=fold, off=(TO_BUSH[0] * b, TO_BUSH[1] * b))
    else:
        a, d = k.leaf_tip(0.0 if plain else 1.0, 0.42), k.leaf_tip(0.0, 1.0)
        out.update(leaf_out=lo, fold=fold, grip=(lerp(a[0], d[0], back) + TO_BUSH[0] * back, lerp(a[1], d[1], back) + TO_BUSH[1] * back))
    gulp = ease(prog(u, 0.74, 0.80)) * (1 - ease(prog(u, 0.84, 0.92)))
    out["head_dip"] = 0.16 * gulp
    out["eyes"] = 1 - gulp
    out["look"] = (0.4, 0.6)
    return out


CAUGHT = [(3, -58), (5, -30), (14, 2), (46, 20), (92, 16)]          # a worm sitting in the fold, in leaf units


def look_in(c, t, L, target, inner, a, ta=1.0):
    """The magnifying glass with a cream thread, so the thread shows on her dark fur. ta = how visible the thread is."""
    lens_on(c, t, L, (L[0], L[1]), inner, a)
    d = math.hypot(target[0] - L[0], target[1] - L[1])
    if a * ta <= 0 or d < L[2] + 10:
        return
    ux, uy = (target[0] - L[0]) / d, (target[1] - L[1]) / d
    for col, w in (("#3a2a1a", 7), ("#f7ecd2", 4)):
        c.set_source_rgba(*hexc(col)[:3], 0.9 * a * ta)
        c.set_line_width(w)
        c.move_to(target[0] - ux * 12, target[1] - uy * 12)
        c.line_to(L[0] + ux * (L[2] + 6), L[1] + uy * (L[2] + 6))
        c.stroke()
        c.arc(target[0], target[1], 12, 0, TAU)
        c.stroke()


def caught(c, st, t, x, y, s=GL, seed=0, mood=-0.5, wig=1.0, ang=0.0, w=19.0, pts=None, face=True, look=(0.0, 0.0)):
    """A folded leaf with a worm trapped in its fold; (x, y) = the middle of the leaf."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    p = pts or [(a + wig * (1.6 + 0.05 * abs(a)) * math.sin(t * 4 + i * 1.1 + seed), b + wig * 1.8 * math.cos(t * 3.4 + i + seed)) for i, (a, b) in enumerate(CAUGHT)]
    z.draw(c, st, p, w, seed=seed, mood=mood, blink=1 - eyelid(t, seed * 0.7), look=look, face=face)
    k.leaf(c, st, -64, 0, 1.0, 0.0, 1.0)
    c.restore()


def build(style_name):
    st = styles.get(style_name)
    track, Q, caps, end = narrate(SCRIPT, os.path.join(HERE, "voice_cache"), t0=0.8)
    DUR = end + 5.0
    tl = Timeline(DUR, captions=caps)
    ctx = {"style": st, "vignette": bg.vignette(), "watermark": True, "fade_in": 0.0}
    q = Q

    def starts(i):
        return q[i].start - 0.05

    def clem(c, t, x=BX, s=CS, pose="sit", **kw):
        kw.setdefault("breathe", math.sin(t * 2.0))
        kw["eyes"] = kw.get("eyes", 1.0) * eyelid(t, 0.9)
        k.draw(c, st, x, GY, s, pose, **kw)

    def forest(c, kind="day", bush=True):
        paint(c, sc.forest(kind))
        if bush:
            paint(c, sc.bush())

    def worm(c, t, x, y, L, w, ang=-1.5, amp=24, seed=0, hold=1.0, mood=0.5, sp=1.0, look=(0, 0)):
        z.draw(c, st, z.wave(x, y, L, t * sp + seed * 1.7, ang + 0.05 * math.sin(t * 1.3 + seed), amp), w, seed=seed, hold=hold, mood=mood,
               blink=1 - eyelid(t, seed * 0.8 + 0.3, 2.9), look=look)

    # ================================================================== 1. hook: a hairy leaf goes in whole
    C0 = starts("clementine")
    hook = keyed_cam([(0.0, 1.72, 640, 830), (q["hook"].word("whole"), 1.95, 640, 830), (C0, 1.80, 620, 840)])

    def s_hook(c, t, ctx):
        c.save()
        hook(t).apply(c)
        forest(c)
        gone = q["hook"].word("whole") + 0.22                # the leaf disappears on "whole"
        T1 = gone + 0.62
        if t < T1:
            u = lerp(0.24, 0.70, (t / gone) ** 1.9) if t < gone else lerp(0.70, 0.98, (t - gone) / 0.62)
            clem(c, t, **eat(u, 0.0, 1.0))
        else:
            clem(c, t, **eat(t, T1, 2.7))
        c.restore()
        label(c, "How a chimp gets rid of worms", CX, 516, 1 - ease(prog(t, C0 - 0.35, C0 - 0.05)), size=48)

    tl.add(s_hook, 0.0, C0 + 0.02)

    # ================================================================== 2. Clementine feels unwell
    Z0 = starts("ziti")
    UN = q["clementine"].word("feels")

    def s_clem(c, t, ctx):
        c.save()
        framed(lerp(1.0, 1.16, ease(prog(t, C0, Z0))), 560, 1080, sy=1080).apply(c)
        forest(c, bush=False)
        sick = ease(prog(t, UN - 0.25, UN + 0.55))
        clem(c, t, x=425, unwell=sick, look=(0.2 * (1 - sick), 0.7 * sick), breathe=math.sin(t * 2.0) * (1 + 0.7 * sick))
        c.restore()
        tag(c, "Clementine", 600, 590, window(t, q["clementine"].word("Clementine") - 0.05, UN - 0.35, 0.25, 0.25), sub="lives in Tanzania")

    tl.add(s_clem, C0, Z0 + 0.65, transition="cut")

    # ================================================================== 3. Ziti: into the gut, then beside a paperclip
    G0 = starts("gut")
    P0 = q["ziti"].word("shorter") - 0.10
    HOLD = q["gut"].word("holding") - 0.06
    OTHERS = [(130, 330, 44, -1.35, 1), (330, 350, 46, -1.72, 2), (770, 340, 45, -1.40, 3), (965, 330, 44, -1.75, 4)]

    def gut_back(c, t, speed=0.05, a=0.35):
        paint(c, sc.colon())
        sc.flow(c, t * (40 + 900 * speed), speed, a)

    def s_ziti(c, t, ctx):
        c.save()
        framed(lerp(1.55, 1.72, prog(t, Z0, P0)), 560, 1130, sy=1010).apply(c)
        gut_back(c, t)
        worm(c, t, 540, sc.wall_y(540) + 6, 410, 60, mood=1.0, look=(0.3 * math.sin(t), -0.2))
        c.restore()
        tag(c, "Ziti", 322, 1190, window(t, q["ziti"].word("Ziti") - 0.25, P0 - 0.02, 0.25, 0.12), sub="a gut worm", size=48, pointer=False)

    tl.add(s_ziti, Z0, P0 + 0.05, transition="iris", trans_dur=0.55, iris_center=lambda t: (560, 1180), iris_r0=30)

    def s_clip(c, t, ctx):
        card(c)
        c.save()
        zz = lerp(0.97, 1.06, ease(prog(t, P0, G0)))
        c.translate(CX, 740)
        c.scale(zz, zz)
        c.translate(-CX, -740)
        MM = 21.0                                            # pixels per millimetre: clip 32 mm, worm 20 mm
        on = back_out(prog(t, P0 + 0.05, P0 + 0.45))
        z.draw(c, st, z.wave(CX - 16 * MM, 560, 20 * MM, t * 1.4, 0.0, 9, 1.3), 34, mood=0.8, blink=1 - eyelid(t, 0.4))
        c.save()
        c.translate(0, 60 * (1 - on))
        sc.paperclip(c, CX - 16 * MM, 885, 32 * MM)
        c.restore()
        for x0, L, y in ((CX - 16 * MM, 20 * MM, 640), (CX - 16 * MM, 32 * MM, 1005)):
            c.set_source_rgba(*INK[:3], 0.7)
            c.set_line_width(4)
            for a, b, d, e in ((x0, y, x0 + L, y), (x0, y - 13, x0, y + 13), (x0 + L, y - 13, x0 + L, y + 13)):
                c.move_to(a, b)
                c.line_to(d, e)
                c.stroke()
        c.restore()
        label(c, "about 2 cm", 430, 706, 1.0, size=42)
        label(c, "a bit over 3 cm", CX, 1079, 1.0, size=42)
        c.restore()

    tl.add(s_clip, P0, G0 + 0.05, transition="cut")

    # ================================================================== 4. he lives in her gut, and he's not alone
    R0 = starts("rain")
    ALONE = q["gut"].word("and")

    def mini_gut(c, t, cx, cy, s, extra=None):
        c.save()
        c.translate(cx, cy)
        c.scale(s, s)
        c.translate(-540, -1090)
        paint(c, sc.colon())
        if extra:
            extra(c)
        c.restore()

    def s_lives(c, t, ctx):
        c.save()
        framed(lerp(1.10, 1.30, ease(prog(t, G0, HOLD))), 540, 1130, sy=1080).apply(c)
        forest(c, bush=False)
        clem(c, t, x=425, unwell=1.0, look=(0, 0.7))
        g = k.to_world(425, GY, CS, k.GUT)

        def inside(cc):
            mini_gut(cc, t, g[0] + 40, g[1] + 8, 0.50, lambda c3: worm(c3, t, 540, sc.wall_y(540) + 6, 410, 60, mood=1.0))
        lens_on(c, t, (g[0] + 40, g[1] + 8, 180), g, inside, prog(t, G0 + 0.05, G0 + 0.40))
        c.restore()

    tl.add(s_lives, G0, HOLD + 0.05, transition="cut")
    hold = keyed_cam([(HOLD, 2.0, 545, 1190), (ALONE - 0.05, 2.0, 545, 1180), (ALONE + 0.75, 1.0, 540, 1100)])

    def s_hold(c, t, ctx):
        c.save()
        hold(t).apply(c)
        gut_back(c, t)
        tugk = window(t, HOLD + 0.1, ALONE, 0.2, 0.2)       # the flow pulls, he keeps his grip
        for (x, L, w, a, sd) in OTHERS:
            worm(c, t, x, sc.wall_y(x) + 6, L, w, a, seed=sd)
        worm(c, t, 540, sc.wall_y(540) + 6, 400, 54, -1.5 + 0.35 * tugk * (0.6 + 0.4 * math.sin(t * 7)), amp=24 - 8 * tugk, mood=0.9)
        c.restore()

    tl.add(s_hold, HOLD, R0 + 0.05, transition="cut")

    # ================================================================== 5. rain: young worms on wet plants
    B0 = starts("pain")
    SW = q["rain"].word("swallow")

    def s_rain(c, t, ctx):
        c.save()
        framed(lerp(1.0, 1.10, ease(prog(t, R0, B0))), 560, 1080, sy=1080).apply(c)
        forest(c, "rain", bush=False)
        t1 = SW - 0.70 * 2.0                                 # the first leaf goes down on "swallow"
        e = eat(t, t1, 2.0, True) if t < t1 + 1.75 else eat(t, t1 + 1.75, 2.3, True)
        u = (t - t1) / 2.0 if t < t1 + 1.75 else (t - t1 - 1.75) / 2.3
        if 0.26 < u < 0.74:                                  # food is chewed
            e["mouth"] = 0.30 + 0.26 * math.sin(t * 17)
        clem(c, t, x=300, **e)
        sc.rain(c, t)
        LX, LY, LR = 708, 1184, 170

        def inside(cc):
            cc.set_source_rgba(*hexc("#cfe3b0"))
            cc.paint()
            k.leaf(cc, st, LX - 300, LY + 20, 3.6, -0.10, 0.0, plain=True)
            r = rng(4)
            for i in range(7):                               # drops of rain on the leaf
                x, y, rr = LX + r.uniform(-140, 140), LY + r.uniform(-80, 90), r.uniform(9, 20)
                ellipse(cc, x, y, rr, rr * 0.85)
                cc.set_source_rgba(1, 1, 1, 0.45)
                cc.fill()
            for i, (dx, dy, a) in enumerate(((-96, -10, 0.2), (-10, 46, -0.5), (60, -44, 0.6), (-30, -66, -0.2), (86, 40, 0.1))):
                z.draw_young(cc, st, LX + dx + 5 * math.sin(t * 1.2 + i), LY + dy, 0.95, t * 2 + i, a)
        lo, of = e.get("leaf_out", 0.0), e.get("off", (0.0, 0.0))
        tx_, ty_ = head_world(300, (84 + of[0] + 105 * lo, 78 + of[1]))
        look_in(c, t, (LX, LY, LR), (tx_, ty_), inside, prog(t, SW - 0.30, SW + 0.05), clamp((lo - 0.25) / 0.2))
        c.restore()
        label(c, "less than 1 mm long", 600, 1462, window(t, SW + 0.15, B0, 0.2, 0.05), size=40)

    tl.add(s_rain, R0, B0 + 0.05, transition="cut")

    # ================================================================== 6. belly pain
    M0 = starts("morning")

    def s_pain(c, t, ctx):
        c.save()
        framed(lerp(1.0, 1.08, ease(prog(t, B0, M0))), 540, 1100, sy=1080).apply(c)
        forest(c, bush=False)
        PN = q["pain"].word("belly")
        ache = window(t, PN - 0.1, PN + 1.0, 0.2, 0.3)
        c.save()
        c.translate(250, GY)
        c.rotate(0.022 * math.sin(t * 2.4))                  # rocking a little
        c.translate(-250, -GY)
        clem(c, t, x=250, unwell=1.0, look=(0, 0.8), eyes=1 - 0.45 * ache, breathe=1.6 * math.sin(t * 2.6))
        c.restore()
        LX, LY, LR = 722, 1124, 168
        g = k.to_world(250, GY, CS, k.GUT)

        def inside(cc):
            def lumps(c3):
                for i, (x, r) in enumerate(((400, 58), (565, 72), (720, 52))):
                    y = sc.wall_y(x) + 26
                    pu = 1 + 0.05 * math.sin(t * 5 + i)
                    st.part(c3, lambda q3: ellipse(q3, x, y, r * 1.15 * pu, r * pu), st_lump, x, y, r, 5 + i)
                    pts = [(x + (r * 0.52 - 3.2 * j) * math.cos(j * 0.9 + t * 0.8 + i), y + (r * 0.46 - 2.8 * j) * math.sin(j * 0.9 + t * 0.8 + i)) for j in range(9)]
                    z._line(c3, pts, 13, z.BODY.line, 0.8)
                    z._line(c3, pts, 8, z.BODY.base)
            cc.save()
            cc.translate(0, -60)
            mini_gut(cc, t, LX, LY - 30, 0.78, lumps)
            cc.restore()
        look_in(c, t, (LX, LY, LR), (g[0] + 20, g[1] - 60), inside, prog(t, B0 + 0.02, B0 + 0.35))
        c.restore()
        label(c, "sore lumps in the gut wall", CX, 1462, window(t, B0 + 0.25, M0, 0.2, 0.05), size=42)

    from engine.core import Palette
    st_lump = Palette("#e0605c", "#f29a8e", "#a83a40", "#6e2228")
    tl.add(s_pain, B0, M0 + 0.05, transition="cut")

    # ================================================================== 7. early morning: she picks a rough leaf
    F0 = starts("fold")
    PK = q["morning"].word("picks")
    K0 = q["morning"].word("Clementine") - 0.10
    leaf_at = head_world(BX, (84 + TO_BUSH[0], 68 + TO_BUSH[1]))

    def s_walk(c, t, ctx):
        c.save()
        framed(1.0, 540, 1080).apply(c)
        forest(c, "dawn")
        ph = (t - M0) * 0.72
        clem(c, t, x=lerp(-390, -390 + k.STRIDE * CS * 0.72 * (K0 - M0), prog(t, M0, K0)), pose="walk", walk=ph)
        c.restore()

    tl.add(s_walk, M0, K0 + 0.05, transition="cut")
    pick = keyed_cam([(K0, 1.42, 668, 890), (F0, 1.58, 672, 860)])

    def s_pick(c, t, ctx):
        c.save()
        pick(t).apply(c)
        forest(c, "dawn")
        go = ease(prog(t, K0 - 0.1, PK - 0.10))
        tip = k.leaf_tip(0, 1.0)
        if t < PK:
            k.leaf(c, st, *leaf_at, CS, 0.03 + 0.03 * math.sin(t * 2), 0.0)
            clem(c, t, feed=True, grip=(tip[0] + lerp(-40, TO_BUSH[0], go), tip[1] + lerp(220, TO_BUSH[1], go)), look=(0.6, 0.3))
        else:
            b = 1 - 0.45 * ease(prog(t, PK, PK + 0.7))
            jerk = 14 * math.sin(math.pi * prog(t, PK, PK + 0.22))
            clem(c, t, feed=True, leaf_out=1.0, fold=0.0, off=(TO_BUSH[0] * b - jerk, TO_BUSH[1] * b), look=(0.6, 0.5))
        bb = 1 - 0.45 * ease(prog(t, PK, PK + 0.7))
        hw = head_world(BX, (84 + TO_BUSH[0] * bb + 92, 68 + TO_BUSH[1] * bb - 42))
        tag(c, "tiny stiff hairs", hw[0], hw[1], ease(prog(t, K0 + 0.08, K0 + 0.28)), size=28)
        c.restore()

    tl.add(s_pick, K0, F0 + 0.05, transition="cut")

    # ================================================================== 8. she folds it, swallows it
    O0 = starts("more")
    FD, SL = q["fold"].word("folds"), q["fold"].word("swallows")

    def s_fold(c, t, ctx):
        c.save()
        framed(lerp(1.95, 2.10, ease(prog(t, F0, O0))), 655, 830, sy=990).apply(c)
        forest(c, "dawn")
        T = (SL + 0.35 - (FD - 0.05)) / (0.78 - 0.26)        # folding begins on "folds", the gulp comes just after "swallows"
        clem(c, t, **eat(max(t, F0), FD - 0.05 - 0.26 * T, T, last=True))
        c.restore()

    tl.add(s_fold, F0, O0 + 0.05, transition="cut")

    # ================================================================== 9. another, and another
    V0 = starts("fifty")
    A1, A2 = q["more"].word("Then"), q["more"].word("And")

    def s_more(c, t, ctx):
        c.save()
        framed(lerp(1.22, 1.34, ease(prog(t, O0, V0))), 590, 960, sy=1020).apply(c)
        forest(c, "dawn")
        T = A2 - A1
        if t < A2 - 0.05:
            e = eat(t, A1 - 0.05, T)
        else:
            e = eat(t, A2 - 0.05, T + 0.25)
        clem(c, t, **e)
        c.restore()

    tl.add(s_more, O0, V0 + 0.05, transition="cut")

    # ================================================================== 10. more than fifty
    H0 = starts("rush")

    def s_fifty(c, t, ctx):
        card(c)
        c.save()
        zz = lerp(0.94, 1.05, ease(prog(t, V0, H0)))
        c.translate(CX, 780)
        c.scale(zz, zz)
        c.translate(-CX, -780)
        r = rng(8)
        for i in range(56):
            col, row = i % 8, i // 8
            t0 = V0 + 0.05 + i * (q["fifty"].word("fifty") + 0.15 - V0) / 56
            a, sz = r.uniform(-0.5, 0.5), r.uniform(0.44, 0.52)
            u = prog(t, t0, t0 + 0.22)
            if u > 0.01:
                x, y = 540 + (col - 3.5) * 112, 452 + row * 108
                s_ = sz * back_out(u)
                a += -0.6 + 0.16 * math.sin(t * 3.2 + (i % 8) * 0.7 + (i // 8) * 0.5)
                k.leaf(c, st, x - 95 * s_ * math.cos(a), y - 95 * s_ * math.sin(a), s_, a, 0.0, plain=False)
        c.restore()
        label(c, "the most counted in one go: 56", CX, 1220, ease(prog(t, V0 + 0.5, V0 + 0.8)), size=44)
        c.restore()

    tl.add(s_fifty, V0, H0 + 0.05, transition="cut")

    # ================================================================== 11. a day, or six hours
    W0 = starts("sweep")
    X0, X1 = 170.0, 910.0

    def s_hours(c, t, ctx):
        card(c)
        hx = lambda h: lerp(X0, X1, h / 24)
        t_leaf = q["rush"].word("These")
        rate = 24 / (q["rush"].word("day") + 0.15 - (q["rush"].start + 0.1))
        meal = clamp((t - q["rush"].start - 0.1) * rate, 0, 24)
        six = q["rush"].word("six") + 0.15
        lv = 6 * ease(prog(t, t_leaf + 0.15, six))
        Y1_, Y2_ = 650, 960
        c.save()
        zz = lerp(0.97, 1.03, prog(t, H0, W0))
        c.translate(CX, 800)
        c.scale(zz, zz)
        c.translate(-CX, -800)
        for h in range(0, 25, 6):                            # one ruler for both rows
            c.move_to(hx(h), 520)
            c.line_to(hx(h), 1095)
            c.set_source_rgba(*INK[:3], 0.20)
            c.set_line_width(3)
            c.stroke()
            tx.center(c, str(h), hx(h), 1150, 44, INK, bold=True)
        tx.center(c, "hours", CX, 1204, 38, hexc("#8a5a3a"), semibold=True)

        def tube(y, x_end, pos, col, a, on):                 # a length of gut that squeezes its load along
            def edge(x, sg):
                return y + sg * (40 + 5 * math.sin(x * 0.030 - t * 7) + 26 * math.exp(-((x - pos) / 62) ** 2))
            xs = [X0 - 40 + (x_end - X0 + 40) * i / 70 for i in range(71)]
            c.move_to(xs[0], edge(xs[0], -1))
            for x in xs[1:]:
                c.line_to(x, edge(x, -1))
            for x in reversed(xs):
                c.line_to(x, edge(x, 1))
            c.close_path()
            c.set_source_rgba(*hexc(col)[:3], a * on)
            if a < 0.6:
                c.fill_preserve()
                c.set_source_rgba(*hexc("#8f3c44")[:3], 0.8 * on)
                c.set_line_width(5)
                c.stroke()
            else:
                c.fill()
        on2 = ease(prog(t, t_leaf - 0.2, t_leaf + 0.1))
        for y, v, col, on, xe in ((Y1_, meal, "#c8643c", 1.0, hx(24) + 14), (Y2_, lv, "#7f9f4e", on2, hx(6) + 14)):
            if on <= 0:
                continue
            tube(y, xe, hx(v), "#e9a597", 0.55, on)
            tube(y, hx(v), hx(v), col, 0.62, on)
        bob = 5 * math.sin(t * 6)
        t24, o6 = q["rush"].word("day") + 0.15, ease_in(prog(t, six, six + 0.32))      # each load drops out of its own open end
        o24 = ease_in(prog(t, t24, t24 + 0.32))
        sc.fig(c, hx(meal) + 26 * o24, Y1_ + bob * (1 - o24) + 100 * o24, 54 * (1 + 0.10 * math.sin(math.pi * prog(t, q["rush"].word("day"), q["rush"].word("day") + 0.4))))
        if t > t_leaf - 0.1:
            u = back_out(prog(t, t_leaf - 0.1, t_leaf + 0.2))
            j = 1 + 0.22 * math.sin(math.pi * prog(t, six, six + 0.35))
            k.leaf(c, st, hx(lv) - 66 * u * j + 100 * o6, Y2_ + bob * (1 - o6) + 78 * o6, 1.0 * u * j, 0.0, 1.0)
        c.restore()
        label(c, "a fruit meal", CX, 540, 1.0, size=44)
        label(c, "whole rough leaves", CX, 850, ease(prog(t, t_leaf - 0.1, t_leaf + 0.15)), size=44)
        c.restore()

    tl.add(s_hours, H0, W0 + 0.05, transition="cut")

    # ================================================================== 12. the leaves sweep through
    L0 = starts("grip")
    RUSH, RUB = q["sweep"].word("rush"), q["sweep"].word("rub")

    def leaf_x(t, i):
        return 0 - 330 * i + 330 * (t - RUB) + 900 * max(0.0, t - RUSH) ** 2

    def s_sweep(c, t, ctx):
        c.save()
        framed(lerp(1.0, 1.08, ease(prog(t, W0, L0))), 540, 1060, sy=1080).apply(c)
        sp = 0.15 + 1.3 * ease(prog(t, RUSH - 0.2, RUSH + 0.5))
        paint(c, sc.colon())
        sc.flow(c, 160 * (t - W0) + 1500 * max(0, t - RUSH) ** 1.6, sp, 0.55)

        def lx(i):
            return leaf_x(t, i)

        def lf(i):
            x = lx(i)
            if -300 < x < 1400:
                hop = (0, 300, 60, 170)[i] + (150 * math.exp(-((x - 620) / 190) ** 2) if i == 0 else 0)
                k.leaf(c, st, x - 64 * GL, sc.wall_y(clamp(x, 0, 1080)) - 84 - hop + 10 * math.sin(t * 3 + i), GL, 0.10 * math.sin(t * 2.4 + i * 2), 1.0)
        lf(1)
        for n, (x, L, w, a, sd) in enumerate([(108, 330, 44, -1.50, 1), (345, 350, 46, -1.72, 2), (850, 340, 45, -1.40, 3)]):
            tc = RUB + (x - 108) / 330                  # when the first leaf reaches this worm
            if n == 2:
                tc = min(tc, RUSH + 0.18)
            y = sc.wall_y(x) + 6
            if t < tc:
                bend = (0.15, 0.35, 0.55)[n] * ease(prog(t, tc - 0.5, tc))
                worm(c, t, x, y, L, w, a + bend, seed=sd, mood=lerp(0.5, -1, prog(t, tc - 0.6, tc - 0.2)))
            else:                                            # rubbed loose: up it goes, carried along
                kk = ease(prog(t, tc, tc + 0.55))
                xx = x + (210, 30, 60)[n] * ease(prog(t, tc + 0.22, tc + 0.9)) + 220 * max(0.0, t - tc - 0.22) + 900 * max(0.0, t - max(RUSH, tc)) ** 2
                worm(c, t, xx, y - (560, 430, 330)[n] * kk - 40 * math.sin(t * 2 + n), L, w, a + (0.15, 0.35, 0.55)[n] + (1.5, 1.25, 0.95)[n] * kk + 0.15 * math.sin(t * 3 + n), seed=sd, hold=0.0, mood=-1, sp=2.2)
        lf(0)                                                # the leaves pass behind Ziti: his face stays clear
        lf(2)
        lf(3)
        zx = 600                                             # Ziti holds on
        press = window(t, RUSH - 0.35, L0 + 1, 0.4, 0.1)
        worm(c, t, zx, sc.wall_y(zx) + 6, 400, 54, -1.5 + 0.75 * press + 0.10 * press * math.sin(t * 11), amp=26 - 12 * press, mood=lerp(0.6, -0.8, press), sp=1 + press)
        c.restore()

    tl.add(s_sweep, W0, L0 + 0.05, transition="cut")

    # ================================================================== 13. Ziti loses his grip
    U0 = starts("out")
    LOSE = q["grip"].word("loses") + 0.05
    CATCH = LOSE + 0.75

    def s_grip(c, t, ctx):
        c.save()
        framed(1.45, 545, 1040, sy=1010).apply(c)
        paint(c, sc.colon())
        sc.flow(c, 1300 * (t - L0), 1.3, 0.6)
        hx_, hy_ = 430.0, sc.wall_y(430) + 6
        slip = 10 * ease(prog(t, LOSE - 0.45, LOSE)) * abs(math.sin(t * 16))
        held = z.wave(hx_ + slip, hy_ - slip * 0.4, 390, t * 3.4, -0.50, 15)
        lx_, ly_ = lerp(-260, 540, ease(prog(t, LOSE - 0.05, CATCH))), 960 + 14 * math.sin(t * 2.6)
        seat = [(lx_ + GL * (a + 2 * math.sin(t * 4 + i)), ly_ + GL * b) for i, (a, b) in enumerate(z._resample(CAUGHT, len(held)))]
        if t < LOSE:
            p = held
        else:
            u = prog(t, LOSE, CATCH)
            fly = z.wave(hx_ + 150 * ease(u), hy_ - 330 * ease(u) + 40 * math.sin(u * 5), 390, t * 3.4, -0.5 + 1.5 * u, 24)
            m = ease(prog(u, 0.45, 1.0))
            up = 150 * math.sin(math.pi * prog(u, 0.35, 1.0))
            p = [(lerp(a[0], b[0], m), lerp(a[1], b[1], m) - up * (1 - j / len(fly)) ** 2) for j, (a, b) in enumerate(zip(fly, seat))]
        z.draw(c, st, p, 19 * GL + 6 * (1 - prog(t, LOSE, CATCH)), hold=1.0 if t < LOSE else 0.0, mood=-1, blink=1 - eyelid(t, 0.2), look=(0.4, 0))
        k.leaf(c, st, lx_ - 64 * GL, ly_, GL, 0.05 * math.sin(t * 2.2), 1.0)
        c.restore()

    tl.add(s_grip, L0, U0 + 0.05, transition="cut")

    # ================================================================== 14. that afternoon the leaves come out
    N0 = starts("found")
    OUT, STILL = q["out"].word("out"), q["out"].word("still")
    OS, RATE = 0.80, 0.62                                    # she walks on slowly while they drop behind her
    VX = k.STRIDE * OS * RATE
    DROPS = [(OUT - 0.75, 1408, 0.25), (OUT - 0.25, 1420, -0.3), (OUT + 0.25, 1432, 0.10)]

    def rump(t):
        return 465 + VX * (t - OUT)

    def s_out(c, t, ctx):
        c.save()
        keyed([(U0, 1.05, 540, 1090), (OUT - 1.05, 1.08, 520, 1100), (OUT + 0.05, 1.75, 440, 1300), (STILL + 0.5, 2.45, 372, 1400), (N0, 2.65, 372, 1400)])(t).apply(c)
        forest(c, "late", bush=False)
        clem(c, t, x=rump(t) + 210, s=OS, pose="walk", walk=0.02 + RATE * (t - U0), look=(0.2, 0))
        for i, (t0, gy, a) in enumerate(DROPS):
            x0 = rump(t0 - 0.38)
            gx = x0 - 22
            if t < t0 - 0.38:
                continue
            u = ease_in(prog(t, t0 - 0.38, t0))
            y = lerp(1196, gy, u)
            xx = lerp(x0, gx, u)
            sq = squash(t, t0, 0.3, 0.2)
            if t >= t0:
                st.shadow(c, xx, gy + 16, 60, 9, 0.35)
            c.save()
            c.translate(xx, y)
            c.scale(sq[0], sq[1]) if isinstance(sq, tuple) else None
            if i == 2:
                caught(c, st, t, 0, 0, 0.72, mood=-0.3, ang=a * (0.3 + 0.7 * (1 - u)))
            else:
                k.leaf(c, st, -64 * 0.72, 0, 0.72, a, 1.0)
            c.restore()
        c.restore()

    def keyed(keys):
        return keyed_cam(keys)

    tl.add(s_out, U0, N0 + 0.05, transition="cut")

    # ================================================================== 15. on the tray: live worms in the folds
    T0 = starts("tugs")
    TRAP = q["found"].word("trapped")
    TRAY = [(290, 745, 1, -0.10), (590, 965, 0, 0.06), (735, 1235, 2, 0.05)]

    def s_found(c, t, ctx):
        c.save()
        keyed([(N0, 1.0, 540, 1010), (TRAP, 1.07, 540, 1010)])(t).apply(c)
        paint(c, sc.tray())
        for i, (x, y, sd, a) in enumerate(TRAY):
            u = back_out(prog(t, N0 + 0.15 * i, N0 + 0.15 * i + 0.35))
            if u > 0.01:
                st.shadow(c, x + 10, y + 96, 190, 26, 0.18)
                caught(c, st, t, x, y, 2.1 * u, seed=sd, ang=a, mood=0.1, wig=1.5)
        worm(c, t, 170, 1190, 270, 40, -0.12, 24, seed=3, hold=0.0, mood=0.2, sp=2)
        c.restore()

    tl.add(s_found, N0, TRAP - 0.03, transition="cut")

    def s_trapped(c, t, ctx):
        c.save()
        framed(lerp(1.75, 2.0, ease(prog(t, TRAP - 0.08, T0))), 560, 1010, sy=1060).apply(c)
        paint(c, sc.tray())
        st.shadow(c, 560, 1106, 200, 26, 0.18)
        caught(c, st, t, 545, 1010, 2.1, seed=0, ang=0.04, mood=-0.4, wig=2.2, look=(0.5 * math.sin(t * 2.6), -0.2))
        c.restore()

    tl.add(s_trapped, TRAP - 0.08, T0 + 0.05, transition="cut")

    # ================================================================== 16. three tugs
    X_ = starts("poison")
    TH, TG, OFF = q["tugs"].word("three"), q["tugs"].word("tugs"), q["tugs"].word("off")
    TUGS = [TH - 0.04, TG + 0.02, q["tugs"].word("pull") - 0.03]

    def s_tugs(c, t, ctx):
        c.save()
        framed(lerp(1.42, 1.50, ease(prog(t, T0, OFF))), 590, 1000, sy=1010).apply(c)
        paint(c, sc.tray())
        pull = 0.0
        for a in TUGS:
            pull = max(pull, math.sin(math.pi * prog(t, a, a + 0.30)))
        come = ease(prog(t, T0 - 0.3, T0 + 0.9))
        grab = t > T0 + 0.9
        free = ease(prog(t, OFF - 0.04, OFF + 0.30))
        ux, uy = 0.78, -0.62                                 # the way the tweezers pull
        lx_, ly_, a_ = 450 + 46 * pull * ux * (1 - free), 1100 + 46 * pull * uy * (1 - free), 0.05 + 0.05 * pull * (1 - free)
        s_ = 3.1
        st.shadow(c, lx_ + 10, 1100 + 150, 270, 34, 0.18)
        k.leaf(c, st, lx_ - 64 * s_, ly_, s_, a_, 1.0)
        out_ = []
        for (dx, dy, L0_, sd) in ((-52, -64, 352, 2), (62, -26, 275, 1)):      # both tails are in the tweezers, both mouths on the leaf
            mx, my = lx_ + dx, ly_ + dy
            qx, qy = lx_ + 62 + ux * (275 + 95 * pull * (1 - free)) + 90 * free, ly_ - 26 + uy * (275 + 95 * pull * (1 - free)) - 70 * free
            off_ = 150 if sd == 1 else 205
            mx, my = mx + off_ * free * ux, my + off_ * free * uy + (70 if sd == 1 else -30) * free
            slack = ((26 * (1 - pull) if grab else 22) * (1 - free) + 34 * free) * (1 if sd == 1 else -0.8)
            pts = []
            for i in range(14):
                u = i / 13
                wv = slack * math.sin(u * math.pi) * (0.5 * math.sin(u * 7 - t * 5 + sd) + 0.6)
                pts.append((lerp(mx, qx, u) - uy * wv * 0.8, lerp(my, qy, u) + ux * wv))
            z.draw(c, st, pts, 46 - 7 * pull * (1 - free), seed=sd, hold=1 - free, mood=-0.7 * pull - 0.1, blink=1 - eyelid(t, 0.5 * sd))
        tw = (lerp(qx + 420, qx - 16 * ux, come), lerp(qy - 330, qy - 16 * uy, come))
        sc.tweezers(c, tw[0], tw[1], math.atan2(uy, ux), 0.0 if grab else 1 - 0.6 * prog(t, T0 + 0.7, T0 + 0.9))
        sparkles(c, lx_ + 10, ly_ - 45, t, OFF, r=100, col=(1, 0.86, 0.45))
        c.restore()

    tl.add(s_tugs, T0, X_ + 0.05, transition="cut")

    # ================================================================== 17. not poisoned: swept out
    Y0 = starts("test")
    THEY = q["poison"].word("They") - 0.06

    def s_alive(c, t, ctx):
        c.save()
        framed(lerp(1.0, 1.04, ease(prog(t, X_, THEY))), 540, 1040, sy=1050).apply(c)
        paint(c, sc.tray())
        for x, y, a, sd in ((210, 720, 0.18, 1), (590, 800, 0.05, 2), (230, 1220, -0.12, 3), (620, 1330, -0.25, 4)):
            st.shadow(c, x + 130, y + 40, 170, 22, 0.14)
            worm(c, t, x + 10 * math.sin(t * 1.6 + sd), y, 300, 42, a, 30, seed=sd, hold=0.0, mood=0.7, sp=2.4)
        st.shadow(c, 540, 1100, 210, 26, 0.18)
        caught(c, st, t, 520, 1010, 2.2, mood=0.8, wig=2.0, look=(0.5 * math.sin(t * 2), 0))
        c.restore()
        label(c, "they kept moving for days", CX, 560, window(t, q["poison"].word("still") - 0.1, THEY + 0.02, 0.2, 0.05), size=44)

    tl.add(s_alive, X_, THEY + 0.05, transition="cut")

    def s_broom(c, t, ctx):
        c.save()
        framed(1.0, 540, 1060).apply(c)
        paint(c, sc.colon())
        u = t - THEY
        sc.flow(c, 700 * u, 1.0, 0.55)
        front = -60 + 560 * u + 260 * u * u
        worm(c, t, 170, sc.wall_y(170) + 6, 320, 44, -1.45, seed=4, mood=0.3)       # one stays behind
        for i, (dx, dy, a) in enumerate(((70, -470, -0.05), (170, -325, 0.0), (250, -185, -0.05), (330, -50, -0.15))):
            x = max(420 + 130 * i, front + 120 + dx)
            y = sc.wall_y(clamp(x, 0, 1080)) - 70 + dy
            worm(c, t, x, y, 310, 44, a + 0.3 * math.sin(t * 3 + i), 26, seed=(i % 3) + 1, hold=0.0, mood=-0.8, sp=2.4)
        for j, (dy, dx) in enumerate(((-95, 0), (-330, -120), (-560, 10))):
            x = front + dx
            k.leaf(c, st, x - 64 * GL, sc.wall_y(clamp(x, 0, 1080)) + dy + 10 * math.sin(t * 4 + j), GL, 0.12 * math.sin(t * 3 + j * 2), 1.0)
        c.restore()

    tl.add(s_broom, THEY, Y0 + 0.05, transition="cut")

    # ================================================================== 18. the test: two on the first try, four after watching
    E0 = starts("lunch")
    GIVEN, TWO, FOUR, WATCH = q["test"].word("given"), q["test"].word("two"), q["watch"].word("Four"), q["watch"].word("watching")
    HS = 0.60
    GROUP = [(x, y) for y, n in ((500, 4), (745, 3), (990, 4)) for x in ([205, 428, 652, 875] if n == 4 else [205, 540, 875])]
    FIRST, AFTER = (5, 9), (1, 4, 6, 8)

    def s_test(c, t, ctx):
        card(c)
        for i, (x, y) in enumerate(GROUP):
            y += 7 * math.sin(t * 2.4 + i)
            hop = math.sin(math.pi * prog(t, GIVEN + 0.02 * i, GIVEN + 0.35 + 0.02 * i))
            y -= 14 * hop
            first, after = i in FIRST, i in AFTER
            t_eat = TWO - 0.15 + 0.12 * (i == 9) if first else WATCH + 0.34 + 0.05 * AFTER.index(i) if after else 1e9
            u = prog(t, t_eat, t_eat + (1.7 if first else 0.90))
            won = ease(prog(u, 0.80, 1.0))
            if i == 5 and t > FOUR - 0.15:                       # the one they all watch
                c.arc(x, y - 2, 104 + 3 * math.sin(t * 6), 0, TAU)
                c.set_source_rgba(*hexc("#8a5a3a")[:3], 0.9 * ease(prog(t, FOUR - 0.15, FOUR + 0.15)))
                c.set_line_width(6)
                c.stroke()
            if won > 0:
                c.arc(x, y - 2, 96, 0, TAU)
                c.set_source_rgba(*hexc("#f2b84b")[:3], 0.75 * won)
                c.fill()
            given = back_out(prog(t, GIVEN - 0.1 + 0.02 * i, GIVEN + 0.25 + 0.02 * i))
            watching = after and t > FOUR - 0.15
            flip = (after and x > 540) if watching else False
            if u > 0 or watching:
                kw = {}
                again = prog(t, FOUR - 0.1, FOUR + 1.5) if i == 5 else 0.0       # the one they watch does it once more
                if 0 < again < 1:
                    u = again
                if 0 < u < 1:
                    kw = dict(leaf_out=lerp(1.0, 0.0, ease(prog(u, 0.25, 0.75))), fold=ease(prog(u, 0.05, 0.4)), mouth=0.6 * window(u, -0.1, 0.80, 0.1, 0.12))
                k.draw_profile(c, st, x - (10 if not flip else -10), y, HS, flip=flip, eyes=eyelid(t, i * 0.7) * (1 - window(u, 0.80, 0.98, 0.06, 0.06)), look=(0.5, 0.2), pitch={1: 0.62, 8: -0.62}.get(i, 0.0) * (ease(prog(t, FOUR - 0.15, FOUR + 0.25)) if watching else 0.0), **kw)
                if u <= 0 and given > 0.01:
                    k.leaf(c, st, x - 50, y + 104, 0.52 * given, 0.05, 0.0)
            else:
                lx_ = 0.6 * math.sin(t * 0.9 + i * 2)
                k.draw_front(c, st, x, y, HS, eyes=eyelid(t, i * 0.7), look=(lx_, 0.8 * given), roll=0.04 * math.sin(t * 1.1 + i))
                if given > 0.01 and not (first and u > 0):
                    k.leaf(c, st, x - 50, y + 104, 0.52 * given, 0.05, 0.0)
        label(c, "11 healthy adults", CX, 345, 1.0, size=46)
        c.restore()

    tl.add(s_test, Y0, E0 + 0.05, transition="cut")

    # ================================================================== 19. lunch, and this time she chews
    D0 = starts("end")
    Y1 = q["end"].end + 1.65
    CHEW = q["end"].word("chews")
    PILE = [(806, 1440, 34), (872, 1448, 36), (838, 1396, 33), (930, 1442, 32), (760, 1450, 31), (900, 1398, 30)]
    LIPS = (146.0, 74.0)                                     # pinch point with a fig at her lips

    def lunch_scene(c, t, hand, bite, **kw):
        forest(c, bush=False)
        for x, y, r_ in PILE:
            sc.fig(c, x, y, r_)
        clem(c, t, x=400, feed=True, grip=hand, item=lambda cc: sc.fig(cc, -18, 2, 33, bite), **kw)

    def s_lunch(c, t, ctx):
        c.save()
        framed(lerp(1.02, 1.15, ease(prog(t, E0, D0))), 560, 1090, sy=1080).apply(c)
        u = ease(prog(t, E0 + 0.1, D0 - 0.1))
        lunch_scene(c, t, (lerp(262, 205, u), lerp(330, 130, u)), 0.0, look=(0.5, lerp(1, 0.4, u)))
        c.restore()

    tl.add(s_lunch, E0, D0 + 0.05, transition="cut")

    def s_chew(c, t, ctx):
        c.save()
        framed(lerp(1.75, 1.95, ease(prog(t, D0, Y1))), 690, 850, sy=990).apply(c)
        BITE = CHEW - 0.04
        near = ease(prog(t, D0, BITE - 0.1)) * (1 - 0.75 * ease(prog(t, BITE + 0.12, BITE + 0.6)))
        hand = (lerp(205, LIPS[0], near), lerp(130, LIPS[1], near))
        op = 0.85 * ease(prog(t, BITE - 0.5, BITE - 0.15)) * (1 - ease(prog(t, BITE, BITE + 0.12)))
        ch = (t - BITE) * 13 if t > BITE + 0.14 else None      # lips closed, the jaw grinds
        lunch_scene(c, t, hand, 0.45 if t > BITE else 0.0, mouth=op if ch is None else 0.0, chew=ch, look=(0.4, 0.4))
        if t > BITE:
            r = rng(3)
            for i in range(4):                               # a few juicy crumbs fall
                s_ = t - BITE - 0.05 * i
                if 0 < s_ < 0.42:
                    x, y = head_world(400, (124 + r.uniform(0, 26), 84))
                    c.arc(x + 30 * s_ * r.uniform(-1, 1), y + 520 * s_ * s_, 3.2, 0, TAU)
                    c.set_source_rgba(*hexc("#c8643c"))
                    c.fill()
        c.restore()

    tl.add(s_chew, D0, Y1 + 0.05, transition="cut")

    # ================================================================== end card
    def s_card(c, t, ctx):
        card(c)
        ta = ease(prog(t, Y1 + 0.1, Y1 + 0.5))
        k.draw(c, st, 295, 860, 0.62, breathe=math.sin(t * 2), eyes=eyelid(t, 0.4), look=(0.5 + 0.3 * math.sin(t), 0.4))
        st.shadow(c, 765, 862, 150, 12, 0.22)
        z.draw(c, st, z.wave(622, 818, 290, t * 1.8, 0.10, 20), 44, mood=0.9, blink=1 - eyelid(t, 1.3))
        sub = hexc("#8a5a3a")
        tx.center(c, "Pan troglodytes", CX, 966, 58, INK, alpha=ta, italic=True)
        tx.center(c, "chimpanzee", CX, 1014, 36, sub, alpha=ta * 0.9, italic=True)
        tx.center(c, "Oesophagostomum stephanostomum", CX, 1084, 48, INK, alpha=ta, italic=True)
        tx.center(c, "nodule worm", CX, 1130, 36, sub, alpha=ta * 0.9, italic=True)
        brand_plate(c, CX, 1245, ease(prog(t, Y1 + 0.2, Y1 + 0.7)))
        c.restore()

    tl.add(s_card, Y1, DUR + 0.1, transition="cut")

    # ================================================================== audio
    moods = [(0.0, "curious"), (C0, "cozy"), (Z0, "playful"), (G0, "curious"), (R0, "mystery"), (B0, "quiet"), (M0, "wonder"), (F0, "curious"), (O0, "playful"),
             (H0, "curious"), (W0, "playful"), (U0, "cozy"), (N0, "wonder"), (X_, "wonder"), (Y0, "curious"), (E0, "cozy"), (D0, "finale")]
    make_audio = episode_audio(DUR, Q, SCRIPT, SFX, track, moods)
    return tl, ctx, make_audio, Q


def look_times(Q):
    q = Q
    w = lambda i, x, d=0.0: q[i].word(x) + d
    return {
        "teaser": 0.0, "folding": w("hook", "hairy"), "whole": w("hook", "whole", 0.2), "not_food": w("hook", "food", 0.3), "clementine": w("clementine", "chimpanzee"), "unwell": w("clementine", "unwell", 0.4),
        "iris": q["ziti"].start + 0.15, "ziti": w("ziti", "worm"), "paperclip": w("ziti", "paperclip", 0.4), "in_her_gut": w("gut", "gut", 0.1), "holding": w("gut", "wall"), "not_alone": q["gut"].end + 0.4,
        "rain": w("rain", "season"), "swallow": w("rain", "worms", 0.2), "plants": q["rain"].end + 0.2, "pain": w("pain", "belly", 0.3), "dawn_walk": w("morning", "before"), "reach": w("morning", "Clementine", 0.35),
        "picks": w("morning", "rough", 0.2), "folds": w("fold", "folds", 0.3), "tongue": w("fold", "tongue", 0.1), "swallows": w("fold", "it", 1.9), "another": w("more", "Then", 0.5), "and_another": q["more"].end, "fifty": q["fifty"].end + 0.3,
        "day": w("rush", "through"), "six_hours": q["rush"].end + 0.1, "sweep": w("sweep", "rough"), "loose": w("sweep", "loose"), "rush": w("sweep", "carries"), "ziti_holds": q["grip"].start + 0.4, "loses": w("grip", "grip"),
        "caught": q["grip"].end + 0.5, "afternoon": w("out", "leaves"), "come_out": w("out", "out", 0.2), "still_folded": q["out"].end + 0.2, "tray": w("found", "these"), "trapped": w("found", "folds", 0.3),
        "stuck": w("tugs", "tightly"), "tug": w("tugs", "tugs", 0.12), "off": w("tugs", "off", 0.3), "alive": w("poison", "alive", 0.3), "swept": w("poison", "swept", 0.2), "given": w("test", "leaves", 0.1),
        "first_try": w("test", "first", 0.2), "watching": w("watch", "watching"), "four_more": q["watch"].end + 0.6, "lunch": w("lunch", "lunch"), "chews": w("end", "chews", 0.5), "end_card": q["end"].end + 3.2}


def key_times(Q):
    return list(look_times(Q).values())


def main():
    """`python -m episodes.<pkg>.episode stills|look|render|captions|check` — same as `python -m engine.ep <cmd> <ep>`."""
    from engine.ep import episode_main
    episode_main(__file__)


if __name__ == "__main__":
    main()
