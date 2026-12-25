"""Episode 038 — Bagel, Tater and Puff: the penguin dad whose packed lunch keeps for weeks.

Settings:
  B  the island beach (scenery.colony / beach); Bagel stands at (BX, GY), scale BS
  S  his stomach: small in the x-ray window, or filling the frame (scenery.stomach)
  M  inside the stomach at a bacterium's scale (scenery.soup): Tater, others and spheniscin share ONE scale (MS); the protein is drawn far too big
  C  parchment cards
Scientific names are on the end card only.
Run:
    .venv/Scripts/python -m engine.ep look e038
"""
import math
import os

from characters import bagel as b
from characters import puff as p
from characters import tater as k
from characters.papaya import _rad, _stroke
from engine import backgrounds as bg
from engine import style as styles
from engine import text as tx
from engine.core import TAU, back_out, clamp, ease, ease_in, ellipse, hexc, lerp, prog, rng, window
from engine.kit import brand_plate, card, episode_audio, framed, keyed_cam, lens_on, paint
from engine.scene import Timeline, label, soft_bubble, sparkles, tag
from engine.voice import narrate
from episodes.e038_penguin_lunch import scenery as sc
from episodes.e038_penguin_lunch.script import SCRIPT, SFX

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = "038-penguin-packed-lunch"
INK = hexc("#3a2a1a")
CX = 540
BX, GY, BS = 455.0, 1500.0, 0.86
MS = 1.35                                    # bacteria in the soup


def eyelid(t, off=0.0, every=3.6):
    """1 while blinking."""
    return 1.0 if ((t + off) % every) < 0.13 else 0.0


def kf(t, *keys):
    """Eased value through (time, value) keys."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, a), (t1, z) in zip(keys, keys[1:]):
        if t < t1:
            return lerp(a, z, ease(prog(t, t0, t1)))
    return keys[-1][1]


def build(style_name):
    st = styles.get(style_name)
    track, Q, caps, end = narrate(SCRIPT, os.path.join(HERE, "voice_cache"), t0=0.8)
    DUR = end + 5.0
    tl = Timeline(DUR, captions=caps)
    ctx = {"style": st, "vignette": bg.vignette(), "watermark": True, "fade_in": 0.0}
    q = Q

    def starts(i):
        return q[i].start - 0.05

    def bag(c, t, x=BX, y=GY, s=BS, **kw):
        kw.setdefault("breathe", math.sin(t * 1.9))
        kw["blink"] = max(kw.get("blink", 0.0), eyelid(t, 0.7))
        b.draw(c, st, x, y, s, **kw)

    def full(t, churn=0.25, acid=0.25, **kw):
        return lambda c: sc.stomach(c, t, churn, acid, **kw)

    def rods(c, t, items, pale=0.0, **kw):
        for i, (x, y, a, s) in enumerate(items):
            k.draw(c, st, x + 14 * math.sin(t * 0.8 + i * 2), y + 11 * math.sin(t * 1.05 + i * 1.3), s * MS, a + 0.10 * math.sin(t * 0.7 + i), face=False, seed=i + 2, phase=t, pale=pale(i) if callable(pale) else pale, **kw)

    # ================================================================== 1. hook
    B0 = starts("bagel")
    NOT = q["hook"].word("not")
    hook = keyed_cam([(0.0, 1.06, 520, 1040), (NOT - 0.2, 1.20, 520, 1020), (B0, 1.12, 520, 1020)])

    def s_hook(c, t, ctx):
        c.save()
        hook(t).apply(c)
        paint(c, sc.beach())
        sc.surf(c, t)
        paint(c, sc.birds())
        bel = q["hook"].word("belly")
        n = kf(t, (0, 0.55), (bel - 0.5, 0.55), (bel, 1.15), (NOT - 0.1, 1.15), (NOT + 0.4, 0.40))
        be = kf(t, (0, 0.10), (bel - 0.5, 0.10), (bel, 0.45), (NOT - 0.1, 0.45), (NOT + 0.4, 0.0))
        bag(c, t, bend=be, nod=n + 0.03 * math.sin(t * 1.3), flip=0.42, belly=full(t, 0.35, 0.0), look=(0.3, 0.5))
        c.restore()
        label(c, "How a penguin dad packs lunch", CX, 468, 1 - ease(prog(t, B0 - 0.35, B0 - 0.05)), size=44)

    tl.add(s_hook, 0.0, B0 + 0.02)

    # ================================================================== 2. Bagel; a dad-to-be: the egg is on mum's feet
    S0 = starts("sea")
    DAD = q["bagel"].word("and") - 0.05

    def s_bagel(c, t, ctx):
        c.save()
        framed(lerp(1.0, 1.10, ease(prog(t, B0, DAD))), 520, 1060, sy=1080).apply(c)
        paint(c, sc.beach())
        sc.surf(c, t)
        paint(c, sc.birds())
        kk = q["bagel"].word("king")
        bag(c, t, x=430, nod=kf(t, (B0, 0.45), (kk - 0.2, 0.45), (kk + 0.3, 0.12), (DAD, 0.18)), flip=0.10 + 0.16 * window(t, kk - 0.1, kk + 0.9, 0.25, 0.4) * (1 + 0.5 * math.sin(t * 9)))
        c.restore()
        tag(c, "Bagel", 800, 800, window(t, q["bagel"].word("Bagel") - 0.05, DAD + 0.02, 0.25, 0.1), sub="about 90 cm tall", pointer=False, size=48)

    tl.add(s_bagel, B0, DAD + 0.05, transition="cut")

    def s_dad(c, t, ctx):
        c.save()
        framed(lerp(2.05, 2.3, ease(prog(t, DAD, S0))), 560, 1375, sy=1030).apply(c)
        paint(c, sc.beach())
        u = ease(prog(t, DAD + 0.1, DAD + 0.75))
        bag(c, t, x=640, mirror=True, egg=1, fold=lerp(1.0, 0.05, u), bend=0.2, nod=0.9)
        c.restore()
        tag(c, "one egg", 545, 985, ease(prog(t, DAD + 0.35, DAD + 0.55)), sub="mum is keeping it warm", size=44)

    tl.add(s_dad, DAD, S0 + 0.05, transition="cut")

    # ================================================================== 3. back from the sea
    E0 = starts("egg")
    FULL = q["sea"].word("belly")

    def s_sea(c, t, ctx):
        c.save()
        framed(1.0, 540, 1080).apply(c)
        paint(c, sc.beach())
        sc.surf(c, t)
        rate = 0.95
        x = lerp(150, 150 + b.STRIDE * BS * rate * (E0 - S0), prog(t, S0, E0)) - 130
        bag(c, t, x=x + 60, walk=(t - S0) * rate, nod=0.35 + 0.05 * math.sin(t * 6), flip=0.30 + 0.12 * math.sin(t * 5.97), belly=full(t, 0.5, 0.2), xray=ease(prog(t, FULL - 0.35, FULL + 0.05)))
        r = rng(4)
        for i in range(12):                                  # sea water drips off him
            u = (t * 1.5 + r.random()) % 1.0
            dx, y0 = r.uniform(-190, 130), r.uniform(-700, -200)
            ellipse(c, x + 60 + dx * BS, GY + (y0 + 420 * u * u) * BS, 4, 7)
            c.set_source_rgba(0.85, 0.95, 1.0, 0.8 * (1 - u) * (1 - prog(t, S0 + 1.6, E0)))
            c.fill()
        c.restore()

    tl.add(s_sea, S0, E0 + 0.05, transition="cut")

    # ================================================================== 4. the egg changes feet
    F0 = starts("fast")
    KEEP = q["egg"].word("keep")
    TOP = q["egg"].word("top") - 0.12
    HS, DXB, DXM = 0.70, 318.0, 742.0

    def s_swap(c, t, ctx):
        c.save()
        framed(lerp(1.0, 1.12, ease(prog(t, E0, TOP))), 540, 1160, sy=1100).apply(c)
        paint(c, sc.beach())
        sc.surf(c, t)
        u = ease(prog(t, E0 + 0.45, KEEP + 0.02))                # 1. his beak rolls the egg to his toes
        v = ease(prog(t, KEEP - 0.02, KEEP + 0.42))              # 2. it lies still and he shuffles his feet in under it
        x_dad = DXB - 40 + 85 * v
        X_STOP = DXB + 45 + 108 * HS
        ex = lerp(DXM - 108 * HS, X_STOP, u)
        el = (ex - x_dad) / HS                                   # the egg, in Bagel's own units
        eh = lerp(-76, -34, ease(prog(u, 0.0, 0.35))) if v <= 0 else lerp(-34, -76, ease(prog(v, 0.25, 0.8)))
        got = v >= 0.999
        # his beak reaches over the egg, hooks behind it and draws it in, as in the photos
        pose = b.reach((max(262, el + 38), eh - 24 + 6 * math.sin(t * 9) * math.sin(math.pi * u)), lerp(2.05, 2.15, u))
        dn, upk = ease(prog(t, E0 - 0.25, E0 + 0.45)), ease(prog(t, KEEP + 0.3, KEEP + 1.0))
        rest0, rest1 = (0.9, 0.85, 0.0), (0.7, 0.95, 0.0)
        pose = [lerp(lerp(r0, p_, dn), r1, 0.32 * upk) for r0, p_, r1 in zip(rest0, pose, rest1)]
        ey = GY + eh * HS
        back = ease(prog(t, E0 + 0.5, E0 + 1.0))
        b.draw(c, st, DXM + 26 * back, GY, HS, mirror=True, nod=kf(t, (E0, 0.95), (KEEP + 0.2, 1.05), (KEEP + 0.9, 0.5)), bend=kf(t, (E0, 0.25), (KEEP + 0.2, 0.1), (KEEP + 0.9, 0.0)), breathe=math.sin(t * 2 + 1), blink=eyelid(t, 2.0), seed=2, flip=0.05, fold=0.03 + 0.5 * upk, egg=0, on_feet=lambda cc: None,
               walk=2.0 * back if 0 < back < 1 else None)
        bag(c, t, x=x_dad, s=HS, bend=pose[0], nod=pose[1], tuck=pose[2], lean=0.15 * dn * (1 - upk) + 0.03 * math.sin(v * TAU * 1.5), egg=1 if got else 0, fold=0.03, on_feet=lambda cc: None)
        if not got:
            b.draw_egg(c, ex, ey, HS, 0.10 - u * TAU)
        c.restore()

    tl.add(s_swap, E0, TOP + 0.05, transition="cut")

    def s_feet(c, t, ctx):
        c.save()
        framed(lerp(2.2, 2.45, ease(prog(t, TOP, F0))), 560, 1385, sy=1050).apply(c)
        paint(c, sc.beach())
        bag(c, t, x=470, egg=1, fold=lerp(0.03, 1.0, ease(prog(t, TOP + 0.35, F0 - 0.15))), bend=0.3)
        c.restore()
        label(c, "a warm fold of skin covers it", CX, 640, 1.0, size=44)

    tl.add(s_feet, TOP, F0 + 0.05, transition="cut")

    # ================================================================== 5. weeks without food: one slow night
    C0 = starts("chick")

    def night(c, k_, t, u):
        if k_ <= 0:
            return
        import cairo
        c.save()
        c.set_operator(cairo.OPERATOR_MULTIPLY)
        c.set_source_rgba(*[lerp(1, v, k_) for v in (0.42, 0.50, 0.78)], 1)
        c.paint()
        c.restore()
        r = rng(3)
        for i in range(46):
            c.arc(r.uniform(0, 1080), r.uniform(200, 640), r.uniform(1.5, 3.4), 0, TAU)
            c.set_source_rgba(1, 1, 0.92, 0.8 * k_ * (0.6 + 0.4 * math.sin(t * 2 + i)))
            c.fill()
        mx, my = lerp(850, 930, u), lerp(690, 600, u)
        c.set_source(_rad(mx, my, 30, 130, [(0, hexc("#fff6d8"), 0.5 * k_), (1, hexc("#fff6d8"), 0)]))
        c.paint()
        c.arc(mx, my, 44, 0, TAU)
        c.set_source_rgba(*hexc("#fff8e2")[:3], k_)
        c.fill()

    def s_fast(c, t, ctx):
        c.save()
        framed(lerp(1.0, 1.07, prog(t, F0, C0)), 520, 1090, sy=1080).apply(c)
        paint(c, sc.beach("grey"))
        sc.surf(c, t)
        paint(c, sc.birds("grey"))
        night(c, ease(prog(t, F0 + 0.35, F0 + 1.5)), t, prog(t, F0, C0))
        bag(c, t, egg=1, bend=0.42, nod=0.62, blink=ease(prog(t, F0 + 0.7, F0 + 1.2)), lean=0.012 * math.sin(t * 1.7))
        sc.wind_snow(c, t)
        c.restore()
        label(c, "2 to 3 weeks at a time", CX, 470, window(t, F0 + 0.1, C0 + 0.04, 0.2, 0.05), size=40)

    tl.add(s_fast, F0, C0 + 0.05, transition="cut")

    # ================================================================== 6. the food is for the chick
    P0 = starts("problem")
    ITS = q["chick"].word("It's") - 0.08
    cam6 = keyed_cam([(C0, 1.35, 520, 1110), (ITS, 1.55, 530, 1130), (ITS + 0.75, 2.6, 555, 1430), (P0, 2.75, 555, 1430)])

    def chick_in_egg(c):
        t = chick_in_egg.t
        a = 0.10 * math.sin(t * 3.1)
        c.save()
        c.rotate(a)
        dark = hexc("#8a3f22")[:3]
        c.push_group()
        ellipse(c, -16, 2, 34, 29)                            # curled up: round back, head tucked down on the belly, a leg bud
        c.set_source_rgba(*dark, 1)
        c.fill()
        ellipse(c, 21, 5, 21, 20)
        c.fill()
        c.set_line_cap(1)
        c.set_line_width(13)
        c.move_to(-4, -20)
        c.curve_to(10, -24, 24, -18, 30, -6)
        c.stroke()
        c.move_to(18, 20)
        c.curve_to(12, 26, 4, 27, -3, 24)
        c.line_to(12, 14)
        c.close_path()
        c.fill()
        c.set_line_width(7)
        c.move_to(-26, 24)
        c.curve_to(-14, 32, -6, 34, 2, 33)
        c.stroke()
        c.pop_group_to_source()
        c.paint_with_alpha(0.62)
        ellipse(c, 25, 1, 5.5, 5.5)
        c.set_source_rgba(0.22, 0.08, 0.05, 0.85)
        c.fill()
        c.restore()
    chick_in_egg.t = 0.0

    def s_chick(c, t, ctx):
        chick_in_egg.t = t
        c.save()
        cam6(t).apply(c)
        paint(c, sc.colony())
        gl = ease(prog(t, ITS + 0.35, ITS + 0.8))
        bag(c, t, egg=1, fold=1 - 0.95 * ease(prog(t, ITS, ITS + 0.5)), egg_glow=gl, egg_inside=chick_in_egg, flip=0.42, belly=full(t, 0.4, 0.2), xray=1 - ease(prog(t, ITS + 0.1, ITS + 0.6)), bend=kf(t, (C0, 0.0), (ITS, 0.0), (ITS + 0.8, 0.8)), nod=0.6)
        c.restore()

    tl.add(s_chick, C0, P0 + 0.05, transition="cut")

    # ================================================================== 7. just one problem: into the belly
    T0 = starts("tater")
    scx, scy = BX + b.STOMACH[0] * BS, GY + b.STOMACH[1] * BS
    cam7 = keyed_cam([(P0, 1.5, 520, 1100), (T0 + 0.55, 3.6, scx, scy)])

    def s_problem(c, t, ctx):
        c.save()
        cam7(t).apply(c)
        paint(c, sc.colony())
        bag(c, t, egg=1, flip=0.42, belly=full(t, 0.4, 0.2), nod=0.75, bend=0.25)
        c.restore()

    tl.add(s_problem, P0, T0 + 0.60, transition="cut")

    # ================================================================== 8. Tater
    H0 = starts("heat")
    LOVE = q["tater"].word("loves")
    TX, TY = 520.0, 1130.0
    OTHERS = [(235, 770, 0.5, 0.62), (880, 650, -0.4, 0.60), (250, 950, -0.2, 0.55), (930, 890, 0.7, 0.52), (560, 560, 0.1, 0.55)]

    def soup(c, t, bugs=True, pale=0.0, items=None):
        paint(c, sc.soup())
        sc.motes(c, t)
        if bugs:
            rods(c, t, items or OTHERS, pale)

    def s_tater(c, t, ctx):
        c.save()
        framed(kf(t, (T0, 1.35), (LOVE - 0.2, 1.22), (H0, 1.35)), 560, 1120, sy=1040).apply(c)
        soup(c, t)
        e = t > LOVE + 0.05
        go = ease(prog(t, LOVE - 0.35, LOVE + 0.05))
        bites = clamp((t - LOVE) / (H0 - LOVE)) * 0.72
        fx = 905 + 80 * bites
        sc.flake(c, fx, 1150, 1.35, 0.06 * math.sin(t * 1.3), bites)
        m = abs(math.sin((t - LOVE) * 8.5)) if e else 0.0
        fl = 135 * (bites - 0.02) if e else 0
        k.draw(c, st, TX - 40 + 85 * go + fl, TY + 8 * math.sin(t * 2.1), 1.9, 0.04 * math.sin(t * 1.4), blink=eyelid(t, 0.4), look=(0.9 * go, 0.1), mood=1.0, munch=m, phase=t, squash=(1 + 0.03 * m, 1 - 0.03 * m))
        r = rng(7)
        if e:
            for i in range(7):                               # crumbs
                u = ((t - LOVE) * 1.3 + r.random()) % 1.0
                ellipse(c, TX + 265 + fl + r.uniform(-10, 40), 1170 + 120 * u, 5, 4)
                c.set_source_rgba(*hexc("#fbdccb")[:3], 0.9 * (1 - u))
                c.fill()
        c.restore()
        tag(c, "Tater", 500, 905, window(t, q["tater"].word("Tater") - 0.05, LOVE - 0.05, 0.25, 0.2), sub="lives in Bagel's belly", size=48)

    tl.add(s_tater, T0, H0 + 0.05, transition="iris", trans_dur=0.55, iris_center=lambda t: (540, 1040), iris_r0=30)

    # ================================================================== 9. warm as a hot bath; fish would go bad
    W0 = starts("slow")
    IN = q["heat"].word("In") - 0.08

    def s_warm(c, t, ctx):
        c.save()
        framed(lerp(1.25, 1.38, ease(prog(t, H0, IN))), 545, 1090, sy=1060).apply(c)
        paint(c, sc.beach())
        sc.surf(c, t)
        paint(c, sc.birds())
        bag(c, t, x=400, egg=1, flip=0.42, belly=full(t, 0.4, 0.2, glow=0.6 + 0.2 * math.sin(t * 3)), nod=0.5)
        sc.thermometer(c, 800, 1210, 330, kf(t, (H0 + 0.2, 0.12), (q["heat"].word("bath"), 0.80)))
        c.restore()
        label(c, "38 °C", 850, 690, ease(prog(t, H0 + 0.6, H0 + 0.85)), size=52)

    tl.add(s_warm, H0, IN + 0.05, transition="cut")

    SPOTS = []
    r_ = rng(31)
    while len(SPOTS) < 46:
        x, y = r_.uniform(-255, 265), r_.uniform(-118, 122)
        if (x / 275) ** 2 + (y / 130) ** 2 < 1 and all(abs(x - a) > 52 or abs(y - z) > 27 for a, z, _ in SPOTS):
            SPOTS.append((x, y, r_.uniform(-0.4, 0.4)))
        elif r_.random() < 0.002:
            break

    def s_bad(c, t, ctx):
        card(c)
        u = prog(t, IN + 0.15, q["heat"].word("bad") + 0.2)
        c.save()
        zz = lerp(0.92, 1.08, ease(prog(t, IN, W0)))
        c.translate(CX, 760)
        c.scale(zz, zz)
        sc.flake(c, 0, 0, 3.1, 0.02 * math.sin(t * 2), 0.0, bad=ease(prog(u, 0.25, 1.0)))
        n = 1.5 * (len(SPOTS) / 1.5) ** u
        for i, (x, y, a) in enumerate(SPOTS):
            g = back_out(clamp(n - i))
            if n - i > 0.01:
                k.draw(c, st, x, y, 0.23 * g, a + 0.12 * math.sin(t * 3 + i), face=False, seed=i % 6, phase=t)
        for i in range(4):                                   # a smell rises
            aa = ease(prog(u, 0.45, 0.9))
            pts = [(-190 + 125 * i + 15 * math.sin(v * 7 - t * 4 + i), -190 - 120 * v * aa) for v in [j / 12 for j in range(13)]]
            _stroke(c, pts, 9, hexc("#8c9440"), 0.55 * aa)
        c.restore()
        label(c, "ordinary fish, kept this warm", CX, 1130, ease(prog(t, IN + 0.1, IN + 0.35)), size=46)
        c.restore()

    tl.add(s_bad, IN, W0 + 0.05, transition="cut")

    # ================================================================== 10. the stomach slows down
    O0 = starts("own")
    SLO, LES = q["slow"].word("slows"), q["slow"].word("less")

    def big_stomach(c, t, z, churn, acid, dx=0.0, over=None, **kw):
        c.save()
        c.translate(CX, 1030)
        c.scale(z, z)
        c.translate(-b.STOMACH[0], -b.STOMACH[1])
        sc.stomach(c, big_stomach.ph, churn, acid, **kw)
        c.restore()
    big_stomach.ph = 0.0

    def s_slow(c, t, ctx):
        STR = q["slow"].word("does")
        if t < STR:
            c.save()
            framed(lerp(1.5, 2.1, ease(prog(t, W0, STR))), scx, scy, sy=1050).apply(c)
            paint(c, sc.colony())
            bag(c, t, egg=1, flip=0.42, belly=full(t, 1.0, 1.0))
            c.restore()
            return
        ch = kf(t, (SLO - 0.1, 1.0), (SLO + 0.9, 0.16))
        big_stomach.ph = STR + (min(t, SLO) - STR) + 0.45 * max(0.0, t - SLO)
        big_stomach(c, t, lerp(3.05, 3.25, prog(t, STR, O0)), ch, kf(t, (LES - 0.15, 1.0), (LES + 0.7, 0.22)))
        label(c, "can be milder than tomato juice", CX, 505, window(t, SLO + 0.25, O0 + 0.05, 0.2, 0.05), size=42)

    tl.add(s_slow, W0, O0 + 0.05, transition="cut")

    # ================================================================== 11. his body does it on its own
    U0 = starts("suit")
    BODY = q["own"].word("His")

    def s_own(c, t, ctx):
        c.save()
        keyed_cam([(O0, 1.75, 560, 800), (BODY - 0.1, 1.75, 560, 810), (BODY + 0.8, 1.22, 520, 1040), (U0, 1.26, 520, 1040)])(t).apply(c)
        paint(c, sc.beach())
        sc.surf(c, t)
        paint(c, sc.birds())
        doze = kf(t, (BODY - 0.5, 0.0), (BODY + 0.4, 1.0))
        bag(c, t, egg=1, flip=0.42, bend=0.30 * doze, nod=0.42 + 0.35 * doze + (0.10 * math.sin(t * 2.3)) * (1 - doze), look=(math.sin(t * 2.2), 0), blink=doze, breathe=1.6 * math.sin(t * 1.7),
            belly=full(t * 0.5, 0.18, 0.15, glow=0.35 + 0.25 * math.sin(t * 2.5)), xray=ease(prog(t, BODY - 0.1, BODY + 0.4)))
        c.restore()

    tl.add(s_own, O0, U0 + 0.05, transition="cut")

    # ================================================================== 12. it should suit Tater perfectly
    Y0 = starts("barely")
    BUT, PERF = q["suit"].word("but"), q["suit"].word("perfectly")

    def cloud(c, t, a, n):
        if a <= 0:
            return
        kk = back_out(clamp(a))
        c.save()
        c.translate(560, 720)
        c.scale(kk, kk)
        for dx, dy, rr in ((-150, 235, 17), (-115, 200, 27)):
            c.arc(dx, dy, rr, 0, TAU)
            c.set_source_rgba(*hexc("#fff8ea")[:3], 0.95)
            c.fill()
        for dx, dy, rr in ((-210, 20, 115), (-90, -70, 130), (70, -80, 135), (215, -5, 120), (100, 70, 125), (-80, 75, 120)):
            c.arc(dx, dy, rr, 0, TAU)
            c.fill()
        for i in range(12):
            x, y = -235 + (i % 4) * 157, -105 + (i // 4) * 100
            g = back_out(clamp(n * 12 - i))
            if n * 12 - i > 0.01:
                k.draw(c, st, x * 0.88, y * 0.92 + 5 * math.sin(t * 3 + i), 0.43 * g, 0.1 * math.sin(i * 2 + t), mood=1.0, seed=0, phase=t, blink=eyelid(t, i * 0.4))
        c.restore()

    def s_suit(c, t, ctx):
        c.save()
        framed(lerp(1.0, 1.06, prog(t, U0, Y0)), 540, 1080).apply(c)
        soup(c, t, bugs=False)
        for i, (x, y, a) in enumerate(((190, 1090, 0.3), (905, 1130, -0.2))):
            sc.flake(c, x, y + 8 * math.sin(t + i), 1.05, a)
        sparkles(c, 190, 1090, t, q["suit"].word("saves"), r=150)
        sparkles(c, 905, 1130, t, q["suit"].word("saves") + 0.1, r=150)
        k.draw(c, st, 500, TY + 40 - 16 * abs(math.sin(t * 5)) * ease(prog(t, BUT, BUT + 0.3)), 1.7, 0.03 * math.sin(t * 2), blink=eyelid(t, 1.4), look=(0.1, -0.9 * ease(prog(t, BUT, BUT + 0.3))), mood=1.0, phase=t)
        cloud(c, t, prog(t, BUT + 0.05, BUT + 0.4), prog(t, BUT + 0.35, PERF + 0.35))
        c.restore()

    tl.add(s_suit, U0, Y0 + 0.05, transition="cut")

    # ================================================================== 13. yet she barely grows
    L0 = starts("looked")

    def s_barely(c, t, ctx):
        c.save()
        framed(lerp(1.25, 1.45, ease(prog(t, Y0, L0))), 520, 1130, sy=1040).apply(c)
        soup(c, t, bugs=False)
        BW = q["barely"].word("barely")
        push = max(math.sin(math.pi * prog(t, Y0 + 0.05, BW + 0.25)), 0.8 * math.sin(math.pi * prog(t, BW + 0.35, BW + 1.0)))
        after = ease(prog(t, BW + 0.85, BW + 1.15))
        k.draw(c, st, 510 + 4 * push * math.sin(t * 38), TY + 30, 1.9, 0.02 * math.sin(t * 2), divide=0.42 * push, blink=1.0 if push > 0.45 else eyelid(t, 0.2), mood=lerp(-0.2, -0.7, after), look=(0.0, 0.5 * after), phase=t, squash=(1, 1 - 0.05 * push))
        c.restore()

    tl.add(s_barely, Y0, L0 + 0.05, transition="cut")

    # ================================================================== 14. what the scientists found
    R0 = starts("protein")
    DEAD, THAN = q["looked"].word("found"), q["looked"].word("than")
    SCOPE = [(-130, -96, 0.3), (20, -118, -0.3), (142, -66, 0.5), (-60, -30, -0.15), (92, 8, 0.2), (-148, 26, 0.9), (-10, 52, 0.45), (150, 82, -0.5), (-92, 110, -0.2), (52, 124, 0.1)]
    LOST = {0: {0, 1, 3, 4, 6, 7, 8}, 1: {2, 8}}

    def s_looked(c, t, ctx):
        card(c)
        c.save()
        framed(lerp(0.96, 1.03, prog(t, L0, R0)), 540, 840, sy=840).apply(c)      # a slow push-in; the live ones wriggle
        for row, (cy, name, on) in enumerate(((490, "saving food", L0), (985, "digesting", q["looked"].word("many") - 0.1))):
            a = ease(prog(t, on, on + 0.35))
            c.push_group()
            b.draw(c, st, 250, cy + 205, 0.345, breathe=math.sin(t * 2 + row), nod=0.42 + 0.06 * math.sin(t * 1.4 + row * 2), blink=eyelid(t, row * 1.3), flip=0.42, seed=row * 3,
                   belly=(lambda c_, r0=row: sc.stomach(c_, t, 0.15 if r0 == 0 else 1.0, 0.15 if r0 == 0 else 1.0, level=1.0 if r0 == 0 else 0.38, fresh=1.0 if r0 == 0 else 0.35)), egg=1 if row == 0 else 0)
            c.pop_group_to_source()
            c.paint_with_alpha(a)

            def inside(cc, row=row, cy=cy):
                cc.set_source(_rad(650, cy, 20, 240, [(0, hexc("#fff3da"), 1), (1, hexc("#f0cfa2"), 1)]))
                cc.paint()
                for i, (dx, dy, an) in enumerate(SCOPE):
                    dead = i in LOST[row]
                    t0 = (DEAD + 0.25 + 0.13 * i) if row == 0 else (THAN + 0.2 + 0.08 * i)
                    pale = ease(prog(t, t0, t0 + 0.35)) if dead else 0.0
                    live = 0.0 if dead else 1.0
                    k.draw(cc, st, 650 + dx + 16 * live * math.sin(t * 3.4 + i), cy + dy + 8 * live * math.cos(t * 2 + i), 0.46, an + 0.22 * live * math.sin(t * 2 + i), face=False, seed=i, phase=t * 1.5 * live, pale=pale)
            sc_x = 650
            from engine.kit import lens
            lens(c, sc_x, cy, 212, inside, prog(t, on + 0.1, on + 0.5), t)
            label(c, name, 250 if row == 0 else 250, cy + 262, a, size=42)
        label(c, "pale ones: dead or damaged", 655, 1266, ease(prog(t, DEAD + 0.5, DEAD + 0.8)), size=35)
        c.restore()
        c.restore()

    tl.add(s_looked, L0, R0 + 0.05, transition="cut")

    # ================================================================== 15. the tiny protein
    N0 = starts("longer")
    FIGHT, CALL = q["protein"].word("fights"), q["protein"].word("called")
    VX, VY = 540.0, 1180.0                                    # the bacterium it fights
    LAND = [(-78, -46), (-26, -49), (28, -49), (80, -45), (-48, 47), (52, 47)]

    def s_protein(c, t, ctx):
        c.save()
        keyed_cam([(R0, 1.0, 540, 1000), (FIGHT, 1.05, 540, 1020), (N0, 1.10, 540, 1010)])(t).apply(c)
        soup(c, t, items=OTHERS[:2])
        hit = FIGHT + 0.15
        weak = ease(prog(t, hit + 0.1, hit + 1.2))
        k.draw(c, st, VX + 6 * math.sin(t * 25) * window(t, hit, hit + 0.6, 0.05, 0.3), VY, 1.65, 0.05 * math.sin(t), face=False, seed=4, phase=t * (1 - weak), pale=weak)
        for i, (dx, dy) in enumerate(LAND):
            a0 = TAU * i / 6 + 0.4
            u = ease_in(prog(t, FIGHT - 0.35 + 0.05 * i, hit + 0.05 * i))
            sx, sy = 540 + 430 * math.cos(a0), 860 + 330 * math.sin(a0) - (260 if math.sin(a0) > 0 else 0)
            x, y = lerp(sx, VX + dx * 1.55, u), lerp(sy, VY + dy * 1.65, u)
            k.draw_spheniscin(c, x + (1 - u) * 14 * math.sin(t + i), y + (1 - u) * 12 * math.cos(t * 1.2 + i), 0.66, a0 + (1 - u) * 0.5 * math.sin(t * 0.8 + i), ease(prog(t, R0 + 0.7, R0 + 1.3)))
        z = back_out(prog(t, R0 + 0.15, R0 + 0.7))
        if z > 0.01:                                         # the hero protein, far too big on purpose
            c.set_source(_rad(540, 800, 20, 270, [(0, hexc("#fff4c4"), 0.75), (1, hexc("#fff4c4"), 0)]))
            c.paint()
            k.draw_spheniscin(c, 540, 800 + 10 * math.sin(t * 1.8), 3.0 * z, 0.10 * math.sin(t * 1.1))
        c.restore()
        label(c, "a chain of just 38 building blocks", CX, 520, window(t, FIGHT + 0.35, N0 + 0.04, 0.2, 0.05), size=42)

    tl.add(s_protein, R0, N0 + 0.05, transition="cut")

    # ================================================================== 16. more and more of it
    V0 = starts("fresh")
    r2 = rng(77)
    CROWD = []
    for _ in range(4000):
        x, y = r2.uniform(70, 1010), r2.uniform(470, 1270)
        if (abs(x - 520) < 300 and 990 < y) or (x < 230 and y < 560) or any(math.hypot(x - a, y - z) < 98 for a, z, _ in CROWD):
            continue
        CROWD.append((x, y, r2.uniform(0, TAU)))
    CROWD.sort(key=lambda v: (v[0] * 7 + v[1] * 13) % 101)

    def s_longer(c, t, ctx):
        c.save()
        framed(lerp(1.0, 1.08, prog(t, N0, V0)), 540, 1080).apply(c)
        u = prog(t, N0 + 0.1, V0 - 0.2)
        soup(c, t, items=OTHERS, pale=lambda i: 0.0 if i > 2 else ease(prog(u, 0.12 + 0.14 * i, 0.42 + 0.14 * i)))
        n = lerp(3, len(CROWD), u ** 1.3)
        for i, (x, y, a) in enumerate(CROWD):
            if n - i > 0.01:
                k.draw_spheniscin(c, x + 9 * math.sin(t * 1.1 + i), y + 8 * math.cos(t * 0.9 + i), 0.62 * back_out(clamp(n - i)), a + 0.3 * math.sin(t * 0.7 + i))
        k.draw(c, st, 520, TY + 40 + 6 * math.sin(t * 1.4), 1.75, 0.03 * math.sin(t), sleepy=ease(prog(u, 0.1, 0.5)), mood=-0.15, blink=eyelid(t, 0.3), look=(0.4 * math.sin(t * 1.4), -0.4), phase=t * 0.7)
        c.restore()

    tl.add(s_longer, N0, V0 + 0.05, transition="cut")

    # ================================================================== 17. the meal stays fresh
    K0 = starts("weeks")

    def s_fresh(c, t, ctx):
        big_stomach.ph = t * 0.5
        big_stomach(c, t, lerp(3.30, 3.05, ease(prog(t, V0, K0))), 0.14, 0.15, glow=0.30)
        r = rng(9)
        for i in range(24):
            a, d = r.uniform(0, TAU), math.sqrt(r.random())
            k.draw_spheniscin(c, CX + 250 * d * math.cos(a) + 8 * math.sin(t + i), 1000 + 430 * d * math.sin(a) + 8 * math.cos(t * 1.2 + i), 0.36, a + t * 0.2)
        FR = q["fresh"].word("fresh")
        for x, y, dt in ((440, 760, 0), (660, 960, 0.12), (430, 1180, 0.24)):
            sparkles(c, x, y, t, FR + dt, r=110)

    tl.add(s_fresh, V0, K0 + 0.05, transition="cut")

    # ================================================================== 18. two weeks, then three
    J0 = starts("puff")
    THEN = q["weeks"].word("Then") - 0.08

    def dots(c, n):
        soft_bubble(c, 305, 384, 470, 136, 0.96, r=40)      # one row = one week
        for i in range(21):
            x, y = 360 + (i % 7) * 60, 414 + (i // 7) * 38
            c.arc(x, y, 13, 0, TAU)
            c.set_source_rgba(*hexc("#d9c9ae"))
            c.fill()
            g = clamp(n - i)
            if g > 0:
                c.arc(x, y, 13 * back_out(g), 0, TAU)
                c.set_source_rgba(*hexc("#f2b84b"))
                c.fill()

    def s_two(c, t, ctx):
        c.save()
        framed(1.0, 520, 1090, sy=1080).apply(c)
        paint(c, sc.beach("grey"))
        sc.surf(c, t)
        paint(c, sc.birds("grey"))
        bag(c, t, s=0.78, egg=1, bend=0.35, nod=0.70 + 0.05 * math.sin(t * 2), lean=0.014 * math.sin(t * 2.1), blink=0.45)
        sc.wind_snow(c, t, n=130)
        c.restore()
        dots(c, 14 * prog(t, K0 + 0.05, THEN - 0.15))
        label(c, "one dot = one day", CX, 562, 1.0, size=36)

    tl.add(s_two, K0, THEN + 0.03, transition="cut")

    def s_three(c, t, ctx):
        c.save()
        framed(1.0, 520, 1090, sy=1080).apply(c)
        paint(c, sc.beach("dusk"))
        sc.surf(c, t)
        paint(c, sc.birds("dusk"))
        look = ease(prog(t, THEN + 0.7, THEN + 1.2))
        bag(c, t, s=0.78, egg=1, fold=1 - 0.4 * look, bend=0.10 + 0.95 * look, nod=0.45 + 0.5 * look)
        c.restore()
        dots(c, 14 + 7 * prog(t, THEN + 0.05, THEN + 0.75))
        label(c, "one dot = one day", CX, 562, 1.0, size=36)

    tl.add(s_three, THEN, J0 + 0.05, transition="cut")

    # ================================================================== 19. the egg hatches: Puff
    G0 = starts("hungry")
    HAT, PUF = q["puff"].word("hatches"), q["puff"].word("Puff")
    SEAT = (128.0, -44.0)                                     # where Puff sits on his feet, in body units

    def shell(cc, half, k_, a=1.0):
        """A piece of broken shell: from the egg on his feet (k_ 0) to lying on the pebbles (1), where it stays."""
        if half == "cap":
            x, y, r_ = 108 + 144 * k_, -72 - 190 * math.sin(math.pi * k_) * (1 - 0.35 * k_) + 50 * k_, 1.30 + 2.7 * k_
        else:
            x, y, r_ = 108 + 88 * k_, -72 - 26 * math.sin(math.pi * k_) + 62 * k_, 1.30 - 1.05 * k_
        b.draw_egg(cc, x, y, 1.0, r_, half=half)

    def s_hatch(c, t, ctx):
        c.save()
        framed(lerp(3.0, 2.75, ease(prog(t, HAT + 0.3, PUF))), 552, 1395, sy=1040).apply(c)
        paint(c, sc.beach())
        br = HAT + 0.22                                      # the cap comes off
        cr = kf(t, (J0 - 0.3, 0.15), (br - 0.05, 1.0))
        shake = 0.05 * math.sin(t * 34) * window(t, J0, br, 0.1, 0.05)

        def feet(cc):
            if t < br:
                b.draw_egg(cc, 108, -72, 1.0, 1.30 + shake, crack=cr)
                return
            up = ease(prog(t, br + 0.12, br + 0.75))
            out = ease(prog(t, PUF - 0.05, PUF + 0.40))
            b_ = prog(t, br, br + 0.60)
            cc.save()
            if out < 0.02:                                   # still in the shell: nothing shows below it, or beside the cap
                cc.rectangle(-60, -420, 340, 342 if b_ > 0.22 else 1)
                cc.new_sub_path()
                ca_, sa_ = math.cos(1.30), math.sin(1.30)
                for i_, (ax, ay) in enumerate(b.egg_path()):
                    (cc.move_to if i_ == 0 else cc.line_to)(108 + ax * ca_ - ay * sa_, -72 + ax * sa_ + ay * ca_)
                cc.close_path()
                cc.clip()
            p.draw(cc, st, lerp(104, SEAT[0], out), lerp(48, SEAT[1], up), 0.95, blink=max(1 - prog(t, PUF + 0.20, PUF + 0.40), eyelid(t, 0.9)), wet=1.0, pitch=-0.25 * up + 0.10 * math.sin(t * 5) * up, reach=0.25 * up, wobble=0.05 * math.sin(t * 6), phase=t, gape=0.5 * window(t, br + 0.45, br + 0.85, 0.1, 0.15))
            cc.restore()
            shell(cc, "cup", ease(prog(t, PUF - 0.05, PUF + 0.45)))
            shell(cc, "cap", b_ ** 0.9)
        bag(c, t, on_feet=feet, fold=0.02, bend=0.5)
        c.restore()
        tag(c, "Puff", 745, 700, ease(prog(t, PUF - 0.1, PUF + 0.12)), sub="just hatched", size=48, pointer=False)

    tl.add(s_hatch, J0, G0 + 0.05, transition="cut")

    # ================================================================== 20. hungry; mum is still at sea
    D0 = starts("covered")
    MUM = q["hungry"].word("and") - 0.05

    def seat(c_draw):
        return lambda cc: c_draw(cc)

    def s_hungry(c, t, ctx):
        c.save()
        framed(lerp(2.35, 2.6, ease(prog(t, G0, MUM))), 560, 1350, sy=1040).apply(c)
        paint(c, sc.beach())
        beg = abs(math.sin((t - G0) * 6.2))
        def hungry(cc):
            p.draw(cc, st, SEAT[0], SEAT[1], 0.95, wet=0.55, gape=0.35 + 0.65 * beg, reach=0.5 + 0.4 * beg, pitch=-0.65, wobble=0.05 * math.sin(t * 8), phase=t, look=(0.5, -0.6))
            shell(cc, "cap", 1.0)
            shell(cc, "cup", 1.0)
        bag(c, t, on_feet=hungry, fold=0.03, bend=0.35, nod=0.6)
        c.restore()
        tag(c, "Puff", 745, 700, 1 - ease(prog(t, MUM - 0.32, MUM - 0.12)), sub="just hatched", size=48, pointer=False)

    tl.add(s_hungry, G0, MUM + 0.05, transition="cut")

    def s_mum(c, t, ctx):
        c.save()
        framed(1.0, 540, 1060).apply(c)
        paint(c, sc.open_sea())
        u = t - MUM
        r = rng(12)
        for i in range(15):                                  # she chases a shoal; none crosses her body
            row = -1 if i % 2 else 1
            x = 700 + r.uniform(0, 420) - 35 * u + 20 * math.sin(t * 1.6 + i)
            y = 1010 + row * r.uniform(270, 400) + 18 * math.sin(t * 1.1 + i * 0.8)
            if i > 11:
                dart = 420 * max(0.0, u - 0.15) ** 1.6                # they see her and dart away
                x, y = 1030 + 26 * (i - 12) + dart, 930 + 75 * (i - 12) + (i - 13) * 0.55 * dart + 10 * math.sin(t * 5 + i)
            sc.lanternfish(c, x, y, r.uniform(0.36, 0.46), 0.12 * math.sin(t + i), t + i, swim=1.0)
        c.save()
        c.translate(lerp(485, 535, prog(t, MUM, D0)), 1010 + 14 * math.sin(t * 6.5 + 1.3))
        c.rotate(1.30 + 0.05 * math.sin(t * 2.4 + 0.7))
        b.draw(c, st, -30, 370, 0.66, swim=True, bend=0.0, nod=-0.62, flip=0.05 + 0.42 * math.sin(t * 6.5), seed=2, blink=eyelid(t, 1.0), breathe=0)
        c.restore()
        for i in range(26):                                  # a trail of bubbles
            v = (t * 0.8 + r.random()) % 1.0
            c.arc(640 - 420 * v + r.uniform(-60, 60), 800 + r.uniform(-30, 40) - 260 * v, r.uniform(4, 11) * (1 - 0.4 * v), 0, TAU)
            c.set_source_rgba(0.9, 0.98, 1, 0.55 * (1 - v))
            c.fill()
        c.restore()
        label(c, "dad's food can last Puff about a week", CX, 520, ease(prog(t, MUM + 0.15, MUM + 0.35)), size=44)

    tl.add(s_mum, MUM, D0 + 0.05, transition="cut")

    # ================================================================== 21. dad has it covered
    Z0 = starts("end")
    MX, MY = p.mouth_world(SEAT[0] + 15, SEAT[1], 0.95, 0.8, -0.75)      # her beak, in his units

    def s_feed(c, t, ctx):
        """His beak opens over hers; a soft piece of fish slides down into it; she swallows; he lifts his head."""
        COV = q["covered"].word("covered")
        c.save()
        keyed_cam([(D0, 1.10, 560, 1130), (D0 + 0.75, 1.55, 640, 1260), (Z0, 1.72, 645, 1290)])(t).apply(c)
        paint(c, sc.beach())
        sc.surf(c, t)
        GIVE = COV + 0.05                                    # the piece leaves his throat
        GOT = GIVE + 0.62
        dn = ease(prog(t, D0 + 0.02, COV - 0.05))
        lift = ease(prog(t, GOT + 0.15, Z0 + 0.1))
        push = window(t, GIVE - 0.05, GOT, 0.15, 0.2)
        tgt = b.reach((MX + 20, MY + 74), 2.6)
        off = b.reach((MX + 60, MY - 60), 2.35)
        ps = [lerp(lerp(r0, v, dn), w_, lift) for r0, v, w_ in zip((0.35, 0.6, 0.0), tgt, off)]
        ps[1] += 0.035 * math.sin(t * 16) * push
        g_ = lerp(0.95 * ease(prog(t, D0 + 0.35, COV - 0.1)), 0.10, lift)
        sw = (t - GOT) / 0.45
        fed = ease(prog(t, GOT + 0.05, GOT + 0.6))

        def food(cc):
            u = prog(t, GIVE, GOT)
            if 0 < u < 1:                                    # soft fish, warm and grey-pink
                sp_ = b._Spine(ps[0], ps[1], tuck=ps[2])
                x0, y0 = sp_(b.JAW)
                x1, y1 = MX - 14, MY + 10
                v = lerp(0.30, 1.0, u)
                sc.flake(cc, lerp(x0, x1, v), lerp(y0, y1, v), 0.27, 2.1)

        def chick(cc):
            p.draw(cc, st, SEAT[0] + 15 * dn, SEAT[1], 0.95, full=1.0 * fed, phase=t, gape=lerp(0.35 + 0.5 * dn, 0.0, ease(prog(t, GOT, GOT + 0.12))), reach=lerp(0.35, 0.8, dn) - 0.10 * lift + 0.05 * math.sin(t * 16) * push, pitch=lerp(-0.6, -0.75, dn) + 0.35 * lift,
                   gulp=(sw % 1.0) if 0 < sw < 2 else None, blink=1.0 if 0.1 < sw < 0.8 else 0.0, look=(0.4, -0.6))
        bag(c, t, bend=ps[0], nod=ps[1], tuck=ps[2], gape=g_, fold=0.03, look=(0.3, 0.6), on_feet=chick, food=food)
        c.restore()

    tl.add(s_feed, D0, Z0 + 0.05, transition="cut")

    # ================================================================== 22. three weeks old, and still good
    AND = q["end"].word("And") - 0.05
    Y1 = q["end"].end + 1.55

    def s_old(c, t, ctx):
        c.save()
        framed(lerp(1.14, 1.20, prog(t, Z0, AND)), 545, 1130, sy=1080).apply(c)
        paint(c, sc.beach("dusk"))
        sc.surf(c, t)
        paint(c, sc.birds("dusk"))
        bag(c, t, x=330, flip=0.42, belly=full(t * 0.5, 0.15, 0.1, level=0.7), bend=0.45, nod=0.85, fold=0.03,
            on_feet=lambda cc: p.draw(cc, st, SEAT[0], SEAT[1], 0.95, full=0.85, blink=eyelid(t, 0.5), phase=t, pitch=-0.2, look=(0, -0.4)))
        LX, LY, LR = 705, 1130, 152
        g = (330 + b.STOMACH[0] * BS, GY + (b.STOMACH[1] - 40) * BS)

        def inside(cc):
            cc.save()
            cc.translate(LX - 540, LY - 1150)
            paint(cc, sc.soup())
            for i, (x, y, a) in enumerate(((420, 1030, 0.4), (640, 1020, 1.5), (690, 1130, 2.6), (395, 1140, 4.0))):
                k.draw_spheniscin(cc, x, y + 5 * math.sin(t + i), 0.45, a)
            k.draw(cc, st, 545, 1165 + 3 * math.sin(t * 1.8), 1.05, 0.05, blink=1.0, mood=0.35, phase=t * 0.5, squash=(1, 1 + 0.02 * math.sin(t * 1.8)))
            cc.restore()
        lens_on(c, t, (LX, LY, LR), g, inside, prog(t, Z0 + 0.1, Z0 + 0.45))
        c.restore()

    tl.add(s_old, Z0, AND + 0.05, transition="cut")

    def s_good(c, t, ctx):
        c.save()
        framed(lerp(2.05, 2.3, ease(prog(t, AND, Y1))), 565, 1330, sy=1030).apply(c)
        paint(c, sc.beach("dusk"))
        GD = q["end"].word("good")
        cosy = ease(prog(t, GD + 0.35, GD + 1.2))
        wig = 0.07 * math.sin(t * 13) * window(t, GD - 0.1, GD + 0.6, 0.1, 0.25)
        bag(c, t, bend=0.9, nod=0.9, fold=0.03 + 0.30 * cosy,
            on_feet=lambda cc: p.draw(cc, st, SEAT[0], SEAT[1], 0.95, full=1.0, blink=max(cosy, eyelid(t, 0.2)), phase=t, wobble=wig, pitch=lerp(-0.30, 0.15, cosy), reach=0.15 * (1 - cosy), look=(0.3, -0.5)))
        sparkles(c, BX + 130 * BS, GY - 150 * BS, t, GD, r=130, r0=0.7)
        c.restore()

    tl.add(s_good, AND, Y1 + 0.05, transition="cut")

    # ================================================================== end card
    def s_card(c, t, ctx):
        card(c)
        ta = ease(prog(t, Y1 + 0.1, Y1 + 0.5))
        b.draw(c, st, 330, 850, 0.50, breathe=math.sin(t * 2), blink=eyelid(t, 0.4), bend=0.25, nod=0.7, fold=0.03,
               on_feet=lambda cc: p.draw(cc, st, SEAT[0], SEAT[1], 0.95, full=1.0, blink=eyelid(t, 1.7), phase=t, pitch=-0.4, reach=0.3))
        k.draw(c, st, 745, 740 + 6 * math.sin(t * 1.6), 1.15, 0.04 * math.sin(t), blink=eyelid(t, 1.1), sleepy=0.6, mood=0.7, phase=t)
        for i, (x, y) in enumerate(((610, 590), (770, 560), (880, 630))):
            k.draw_spheniscin(c, x, y + 6 * math.sin(t * 1.3 + i), 0.55, 0.5 * i + 0.2 * math.sin(t + i))
        sub = hexc("#8a5a3a")
        tx.center(c, "Aptenodytes patagonicus", CX, 968, 56, INK, alpha=ta, italic=True)
        tx.center(c, "king penguin", CX, 1016, 36, sub, alpha=ta * 0.9, italic=True)
        tx.center(c, "spheniscin", CX, 1086, 50, INK, alpha=ta, bold=True)
        tx.center(c, "the germ-fighting protein in his belly", CX, 1132, 36, sub, alpha=ta * 0.9, italic=True)
        brand_plate(c, CX, 1245, ease(prog(t, Y1 + 0.2, Y1 + 0.7)))
        c.restore()

    tl.add(s_card, Y1, DUR + 0.1, transition="cut")

    # ================================================================== audio
    moods = [(0.0, "curious"), (B0, "cozy"), (S0, "playful"), (E0, "cozy"), (F0, "quiet"), (C0, "wonder"), (P0, "mystery"), (T0, "playful"), (H0, "curious"), (IN, "mystery"),
             (W0, "curious"), (O0, "sleepy"), (U0, "playful"), (Y0, "quiet"), (L0, "curious"), (R0, "wonder"), (N0, "wonder"), (V0, "cozy"), (K0, "quiet"), (J0, "wonder"), (G0, "playful"), (D0, "cozy"), (Z0, "finale")]
    make_audio = episode_audio(DUR, Q, SCRIPT, SFX, track, moods)
    return tl, ctx, make_audio, Q


def look_times(Q):
    q = Q
    w = lambda i, x, d=0.0: q[i].word(x) + d
    return {
        "teaser": 0.0, "belly": w("hook", "belly", 0.2), "not_eat": w("hook", "eat"), "bagel": w("bagel", "king"), "dad": w("bagel", "dad"), "sea": w("sea", "sea"), "full": w("sea", "food"),
        "swap": w("egg", "turn"), "nudge": w("egg", "keep", -0.1), "got": w("egg", "warm"), "feet": w("egg", "feet", 0.2), "fast": q["fast"].end, "inside": w("chick", "inside", 0.2), "for_chick": q["chick"].end + 0.4,
        "problem": w("problem", "problem"), "tater": w("tater", "bacterium"), "leftovers": w("tater", "leftovers", 0.4), "warm": w("heat", "bath"), "bad_start": w("heat", "fish"), "bad": q["heat"].end + 0.3,
        "strange": w("slow", "strange"), "slows": w("slow", "slows", 0.3), "less": q["slow"].end + 0.2, "decide": w("own", "decide"), "own": w("own", "own"), "saves": w("suit", "food"), "perfectly": q["suit"].end + 0.3,
        "barely": w("barely", "barely", 0.1), "barely2": q["barely"].end + 0.5, "looked": w("looked", "saving"), "dead": w("looked", "bacteria", 0.3), "digesting": q["looked"].end + 0.2,
        "protein": w("protein", "protein"), "fights": w("protein", "germs", 0.3), "called": q["protein"].end + 0.3, "longer": w("longer", "stored"), "more": q["longer"].end + 0.2, "fresh": w("fresh", "fresh", 0.3),
        "two": w("weeks", "by"), "three": q["weeks"].end + 0.2, "crack": w("puff", "egg", 0.1), "hatches": w("puff", "hatches", 0.75), "puff": q["puff"].end + 0.4, "hungry": w("hungry", "hungry"), "mum": w("hungry", "still"),
        "bend": w("covered", "has"), "feed": q["covered"].end + 0.4, "old": w("end", "old"), "good": w("end", "good", 0.2), "cosy": q["end"].end + 1.3, "end_card": q["end"].end + 3.2}


def key_times(Q):
    return list(look_times(Q).values())


def main():
    """`python -m episodes.<pkg>.episode stills|look|render|captions|check` — same as `python -m engine.ep <cmd> <ep>`."""
    from engine.ep import episode_main
    episode_main(__file__)


if __name__ == "__main__":
    main()
