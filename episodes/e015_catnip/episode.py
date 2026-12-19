"""Episode 015 — Mochi, Poppy and the catnip: why cats go crazy for it, and what it leaves on their fur.

Settings:
  G  the garden (scenery.garden): Mochi and the catnip, one ground line, x to the right
  F  close to her fur (scenery.flank), where Poppy is big
  C  parchment cards: the two leaves, the test in Japan, the idea about the wild cats
Mochi's moving poses are `art.cat`; resting she is `characters/mochi.py` itself. Scientific names on the end card only.
Run:
    .venv/Scripts/python -m engine.ep look e015
    .venv/Scripts/python for-review/_setup/run_e017_e027/render_queue.py e015
"""
import math
import os

import cairo

from characters import mochi, poppy
from engine import backgrounds as bg
from engine import style as styles
from engine import text as tx
from engine.core import TAU, clamp, ease, ease_out, ellipse, hexc, lerp, prog, rng, window
from engine.kit import blinking, brand_plate, card, episode_audio, float_in, keyed_cam, lens_on, paint
from engine.scene import Timeline, label, tag
from engine.voice import narrate
from episodes.e015_catnip import art, scenery as sc
from episodes.e015_catnip.script import SCRIPT, SFX

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = "015-why-cats-go-crazy-for-catnip"
INK = hexc("#3a2a1a")
SUB = hexc("#8a5a3a")
RED = hexc("#b5523f")
CX = 540
TOP = 530                              # top labels (scene coords)
MX, MS = 378, 1.12                     # Mochi beside the catnip
GY = sc.GROUND
FALLEN = [(676, 1462, 78, 0.4, 0.0), (236, 1474, 66, 2.6, 0.25), (560, 1484, 72, -0.5, 0.45), (742, 1490, 60, 1.9, 0.6), (404, 1492, 58, 0.2, 0.8)]


def arrow(c, pts, k, col=SUB, w=7):
    """A hand-drawn arrow along pts, drawn up to k."""
    if k <= 0:
        return
    m = max(2, int(len(pts) * k))
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(*pts[0])
    for p in pts[1:m]:
        c.line_to(*p)
    c.set_source_rgba(*col[:3], 0.9)
    c.set_line_width(w)
    c.stroke()
    if k >= 1:
        (x0, y0), (x1, y1) = pts[-3], pts[-1]
        a = math.atan2(y1 - y0, x1 - x0)
        for d in (2.6, -2.6):
            c.move_to(x1, y1)
            c.line_to(x1 + 30 * math.cos(a + d), y1 + 30 * math.sin(a + d))
        c.stroke()


def speck(c, x, y, a=1.0):
    """Poppy at her true size beside a cat: about five millimetres, a few pixels."""
    c.save()
    c.translate(x, y)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(-4, 1)
    c.line_to(4, -1)
    c.set_source_rgba(0.16, 0.16, 0.22, a)
    c.set_line_width(3.2)
    c.stroke()
    for s in (-1, 1):
        c.move_to(0, 0)
        c.line_to(-3, s * 5)
        c.set_line_width(1.4)
        c.stroke()
    c.restore()


def mochi_under(c, st, x, y, s, **kw):
    """`mochi.draw` on opaque paper: her wash is see-through, and here she lies on grass or on a card."""
    c.push_group()
    mochi.draw(c, st, x, y, s, **kw)
    cat = c.pop_group()
    c.push_group()
    c.set_source_rgba(*art.UNDER[:3], 1)
    for _ in range(5):                                       # her own shape, made solid
        c.mask(cat)
    solid = c.pop_group()
    c.save()
    c.rectangle(x - 420 * s, y - 420 * s, 840 * s, 420 * s - 1)      # not the soft shadow under her
    c.clip()
    c.set_source(solid)
    c.paint()
    c.restore()
    c.set_source(cat)
    c.paint()


def adj(p, **d):
    return {n: v + d.get(n, 0) for n, v in p.items()}


def build(style_name):
    st = styles.get(style_name)
    A = art
    TEASER = 0.9
    track, Q, caps, end = narrate(SCRIPT, os.path.join(HERE, "voice_cache"), t0=TEASER + 0.15)
    DUR = end + 4.9
    tl = Timeline(DUR, captions=caps)
    ctx = {"style": st, "vignette": bg.vignette(), "watermark": True, "fade_in": 0.0}
    q = Q

    def W(ln, w, n=0):
        return q[ln].word(w, n)

    def tinted(c, dusk, fn):
        """Draw fn() in evening light: the same multiply as the dusk garden."""
        if dusk <= 0:
            fn()
            return
        c.push_group()
        fn()
        p = c.pop_group()
        c.set_source(p)
        c.paint()
        c.save()
        c.set_operator(cairo.OPERATOR_MULTIPLY)
        c.set_source_rgba(*[lerp(1, v, dusk * 0.66) for v in hexc("#95a4d0")[:3]], 1)
        c.mask(p)
        c.restore()

    def place(c, t, cam, pose, kw, x=MX, push=None, leaves=1.0, between=None, dusk=0.0, over=False, shown=None, after=None):
        """The garden with one cat in it. over: she walks in front of the whole plant."""
        c.save()
        cam.apply(c)
        paint(c, sc.garden(dusk))

        def stage():
            sc.catnip(c, t, "back", push)
            if over:
                sc.catnip(c, t, "front", push)
            sc.loose_leaves(c, t, FALLEN, leaves)
            if between:
                between()
            if shown:
                shown()
            else:
                art.cat(c, st, x, GY, MS, pose, t=t, **kw)
            if after:
                after()
            if not over:
                sc.catnip(c, t, "front", push)
            sc.front_grass(c, t)
        tinted(c, dusk, stage)
        c.restore()

    def lazy(t, off=0.0):
        """Eyes of a blissful cat: mostly shut, now and then a dreamy look."""
        return 1.0 if ((t + off) % 3.4) < 1.0 and not blinking(t + off, 0.6, 3.4) else 0.0

    def crumbs(c, t, x, y, t0, t1, n=9, rate=1.5, big=1.0):
        """Crumbs of leaf falling from her mouth at (x, y), screen coords."""
        if not t0 < t < t1:
            return
        r = rng(3)
        for _ in range(n):
            u = (t * rate + r.random()) % 1.0
            dx, a = r.uniform(-50, 50), r.uniform(0, 3)
            ellipse(c, x + dx * u, y + 170 * u * u, 7 * big, 4 * big, a + 4 * u)
            c.set_source_rgba(*sc.LEAF_B[:3], 1 - u * u)
            c.fill()

    # ================================================================== G. the hook: upside down
    M0 = q["mochi"].start
    UP = W("hook", "upside")
    HX = 470
    cam_h = keyed_cam([(0.0, 1.26, 560, 1270), (UP - 0.5, 1.34, 580, 1290), (M0 + 0.1, 1.40, 590, 1290)])

    def s_hook(c, t, ctx):
        cam = cam_h(t)
        amp = 0.75 + 0.55 * window(t, UP - 0.3, UP + 1.2, 0.3, 0.5)
        p = A.wriggle(t - 0.62, amp)
        open_ = 1.0 if (t < 1.6 or UP + 0.1 < t < UP + 1.5) and not blinking(t, 2.2, 2.9) else 0.0
        hx, hy = A.head_point(HX, GY, MS, p)
        place(c, t, cam, p, dict(eyes=open_, happy=1.0, pads=1.0, breathe=math.sin(t * 2.2)), x=HX,
              push=[(hx + 40, hy, 46 + 10 * math.sin(t * 2.5), 0, 150)])
        label(c, "Why cats go crazy for catnip", CX, 560, 1 - ease(prog(t, 1.7, 2.0)), size=54)          # the thumbnail

    tl.add(s_hook, 0.0, M0 + 0.05)

    # ================================================================== G. sniff, lick, chew, rub, and down: one shot
    R0, D0, F0, T0 = q["rub"].start, q["roll"].start, q["good"].start, q["third"].start
    CATNIP = W("mochi", "catnip")
    SNF, LICK, CHEW = W("sniff", "sniffs"), W("lick", "licks"), W("bite", "chews")
    RUB, CHN, BOTH, CHK = W("rub", "rubs"), W("rub", "chin"), W("rub", "both"), W("rub", "cheeks")
    DOWN = W("roll", "down")
    SET = W("good", "set")
    X_IN, ARR = -190, CATNIP - 0.15                          # she walks in from the left, arrives as the plant is named
    FLOP = DOWN + 0.05
    face = A.Track([(SNF - 0.75, A.STAND), (SNF - 0.1, A.SNIFF), (LICK - 0.25, A.SNIFF), (LICK, adj(A.SNIFF, nx=10, ny=-14, hr=-10)),
                    (CHEW - 0.35, adj(A.SNIFF, nx=10, ny=-10, hr=-8)), (CHEW - 0.05, adj(A.SNIFF, nx=18, ny=-16, hr=4)), (CHEW + 0.3, adj(A.SNIFF, nx=0, ny=-18, hr=-4)),
                    (R0 - 0.05, adj(A.SNIFF, nx=2, ny=-16, hr=0)),
                    (RUB - 0.05, adj(A.CHIN, nx=-12, ny=12)), (CHN - 0.15, adj(A.CHIN, nx=20, ny=-14, sx=6)), (CHN + 0.25, adj(A.CHIN, nx=6, ny=8)),
                    (BOTH - 0.05, adj(A.CHEEK, nx=-10, ny=-16)), (BOTH + 0.35, adj(A.CHEEK, nx=14, ny=10, sx=6)),
                    (CHK + 0.05, adj(A.CHEEK2, nx=-6, ny=8)), (CHK + 0.45, adj(A.CHEEK2, nx=14, ny=-12)),
                    (D0 - 0.05, adj(A.CHEEK, nx=6)), (FLOP + 0.35, A.BOW), (FLOP + 0.85, A.SIDE)])
    over = A.Flow([(FLOP + 0.85, A.SIDE), (FLOP + 1.14, A.TUCK), (FLOP + 1.42, A.TURN), (FLOP + 1.70, A.OPEN), (FLOP + 2.06, A.BACK)])

    def lap(t):
        """Her tongue: three strokes along the leaf. Returns (how far out, 0 below .. 1 above)."""
        u = (t - LICK + 0.02) / 0.36
        if not 0 <= u < 3:
            return 0.0, 0.0
        f = u % 1.0
        return math.sin(math.pi * min(1.0, f * 1.25)) ** 0.7 if f < 0.8 else 0.0, ease(min(1.0, f / 0.8))

    def walked(t):
        k = prog(t, M0 - 0.35, ARR)
        return 1 - (1 - k) ** 1.25 if k < 1 else 1.0

    def mochi_pose(t):
        if t < ARR:
            return A.walk((lerp(X_IN, MX, walked(t)) - MX) / MS)
        if t < ARR + 0.35:
            return A.blend(A.walk(0.0), A.STAND, ease(prog(t, ARR, ARR + 0.35)))
        p = face(t) if t < FLOP + 0.85 else over(t)
        calm = 1 - prog(t, D0 - 0.2, D0 + 0.1)
        p["ny"] += 3.4 * math.sin(t * 21) * window(t, SNF - 0.1, LICK - 0.25, 0.15, 0.1)            # little sniffs
        p["ny"] -= 8 * lap(t)[1] * window(t, LICK - 0.05, CHEW - 0.4, 0.1, 0.1)                       # licking: the head goes with the tongue
        p["hr"] -= 5 * lap(t)[1] * window(t, LICK - 0.05, CHEW - 0.4, 0.1, 0.1)
        chewing = window(t, CHEW + 0.1, R0 - 0.1, 0.1, 0.1)
        p["hr"] += 6 * math.sin(t * 17) * chewing
        p["ny"] += 4 * math.sin(t * 17 + 1) * chewing
        p["t3y"] += 12 * math.sin(t * 2.2) * calm
        p["t4y"] += 26 * math.sin(t * 2.2 - 0.7) * calm
        p["t4x"] += 16 * math.cos(t * 1.7) * calm
        k = ease(prog(t, FLOP + 1.90, FLOP + 2.55))
        return A.blend(p, A.wriggle(t - FLOP - 1.90, 0.95), k) if k > 0 else p

    cam_s = keyed_cam([(M0 + 0.6, 1.0, 540, 1130), (CATNIP, 1.10, 590, 1200), (SNF, 1.46, 650, 1220), (LICK, 1.66, 700, 1205), (R0, 1.66, 700, 1200), (D0 - 0.2, 1.52, 680, 1210),
                       (FLOP + 0.8, 1.22, 505, 1270), (F0 + 0.2, 1.22, 505, 1280), (T0 + 0.1, 1.34, 490, 1290)])

    def s_mochi(c, t, ctx):
        cam = cam_s(t)
        x = lerp(X_IN, MX, walked(t))
        p = mochi_pose(t)
        hx, hy = A.head_point(x, GY, MS, p)
        rubbing = window(t, RUB - 0.1, FLOP + 0.4, 0.25, 0.4)
        down = t > FLOP + 0.5
        near = ease(prog(t, SNF - 0.6, SNF))
        push = [(hx + 60, hy - 10, 66 * near + 22 * rubbing, -10 * rubbing, 135)]
        shut = rubbing > 0.5 or (down and lazy(t, 1.1) < 0.5)
        kw = dict(eyes=0.0 if shut or blinking(t, 0.5, 3.0) else 1 - 0.45 * window(t, LICK - 0.1, R0, 0.2, 0.1), happy=1.0 if shut or down else 0.0,
                  pads=ease(prog(t, FLOP + 1.35, FLOP + 1.9)), ear=0.7 * math.sin(t * 13) * window(t, SNF, SNF + 0.6, 0.1, 0.2),
                  breathe=math.sin(t * 2.2), glow=window(t, SET - 0.1, T0 + 0.1, 0.6, 0.05))

        mouth = A.head_point(x, GY, MS, p, A.MOUTH_AT)

        def mouthful():                                      # the leaf she licks, then bites off and eats
            out, up = lap(t)
            if SNF - 0.8 < t < CHEW + 0.06:
                wob = 0.03 * math.sin(t * 2.3) - 0.16 * out * (up - 0.4)
                k = ease(prog(t, CHEW - 0.22, CHEW + 0.04))  # she closes her mouth on its tip
                sc.leaf(c, lerp(918, mouth[0] + 104, k), lerp(1250, mouth[1] + 8, k) - 12 * out * up, 118, 38, math.pi + 0.06 + wob, 0.15,
                        alpha=ease(prog(t, SNF - 0.8, SNF - 0.4)))
                A.tongue(c, x, GY, MS, p, out, up)
            elif CHEW + 0.06 <= t < RUB:
                sc.mouth_leaf(c, mouth, lerp(104, 0, prog(t, CHEW + 0.06, R0 + 0.05)), 0.34 + 0.16 * math.sin(t * 17), s=1.12)
        touch = window(t, RUB + 0.05, FLOP + 0.15, 0.3, 0.25)
        kw["press"] = touch * (0.75 + 0.25 * math.sin(t * 5))
        drag = clamp((hy - A.head_point(x, GY, MS, mochi_pose(t - 0.14))[1]) / 22, -1, 1)

        def rubbed():                                        # leaves in front of her cheek, dragged along by it
            mouthful()
            sc.cheek_leaves(c, t, hx + 34, hy + 14, drag, touch)
        place(c, t, cam, p, kw, x=x, push=push, leaves=prog(t, FLOP + 0.2, FLOP + 1.6), after=rubbed)
        crumbs(c, t, *cam.screen(*A.head_point(x, GY, MS, p, (60, 40))), CHEW + 0.1, R0 + 0.15)
        sx, sy = cam.screen(hx, hy - 125 * MS)
        tag(c, "Mochi", max(230, sx), sy, window(t, W("mochi", "Mochi"), CATNIP - 0.35, 0.25, 0.2), sub="a cat")
        bx, by = cam.screen(852, 770)
        tag(c, "catnip", bx - 60, max(by, 348), window(t, CATNIP - 0.05, SNF + 0.9, 0.25, 0.2), sub="a plant in the mint family")
        label(c, "a few minutes earlier", CX, TOP, window(t, M0 + 0.05, M0 + 2.1, 0.05, 0.25), size=40)
        label(c, "measured in five cats, with silver vine", CX, TOP, window(t, SET, T0 + 0.05, 0.3, 0.05), size=40)

    tl.add(s_mochi, M0, T0 + 0.05, transition="cut")

    # ================================================================== G. a cat who doesn't care
    O0 = q["oil"].start
    HARD = W("third", "hardly")
    GX = 356
    cam_t = keyed_cam([(T0 - 0.1, 1.06, 520, 1170), (HARD, 1.24, 590, 1230), (HARD + 0.9, 1.24, 600, 1230), (O0 + 0.1, 1.10, 560, 1180)])
    IN_, OUT_ = HARD - 0.55, HARD + 0.75                      # arrives; leaves again

    def s_third(c, t, ctx):
        cam = cam_t(t)
        x = GX
        if t < IN_:
            x = lerp(60, GX, prog(t, T0 - 0.5, IN_))
            p = A.walk((x - GX) / MS)
        elif t < OUT_:
            nose = window(t, IN_ + 0.05, OUT_ - 0.15, 0.4, 0.35)
            p = A.blend(A.blend(A.walk(0.0), A.STAND, ease(prog(t, IN_, IN_ + 0.2))), A.SNIFF, nose)
            p["ny"] += 3 * math.sin(t * 21) * nose
            p = A.blend(p, A.walk(0.0), ease(prog(t, OUT_ - 0.2, OUT_)))
        else:
            x = GX + 300 * (t - OUT_) ** 1.15
            p = A.walk((x - GX) / MS)
        with A.grey():
            place(c, t, cam, p, dict(eyes=0.0 if blinking(t, 1.0, 2.2) else 0.62, breathe=math.sin(t * 2), ear=0.5 * math.sin(t * 2.5)), x=x, over=True)
        label(c, "very young kittens don't roll in it either", CX, TOP, window(t, T0 + 0.9, O0 + 0.05, 0.3, 0.05), size=38)

    tl.add(s_third, T0, O0 + 0.05, transition="cut")

    # ================================================================== G. oil on her fur; then Poppy
    P0, U0 = q["poppy"].start, q["turns"].start
    LEAVES, GETS, FUR_ = W("oil", "leaves"), W("oil", "gets"), W("oil", "fur")
    PNAME, BLOOD, EGGS = W("poppy", "Poppy"), W("poppy", "blood"), W("poppy", "eggs")
    OX = 430
    cam_o = keyed_cam([(O0 - 0.1, 1.30, 560, 1290), (P0 - 0.1, 1.36, 560, 1260), (P0 + 0.9, 1.06, 540, 1170), (U0 + 0.1, 1.16, 540, 1190)])
    L_O = (540, 760, 196)

    def s_oil(c, t, ctx):
        cam = cam_o(t)
        p = A.wriggle(t - 1.0, 1 - 0.45 * ease(prog(t, P0 - 0.2, P0 + 1.0)))
        hx, hy = A.head_point(OX, GY, MS, p)
        place(c, t, cam, p, dict(eyes=lazy(t, 0.4), happy=1.0, pads=1.0, breathe=math.sin(t * 2.2), oil=0.9 * ease(prog(t, GETS, P0))), x=OX,
              push=[(hx + 60, hy, 60 + 14 * math.sin(t * 2.5), 0, 150)])
        la = window(t, LEAVES - 0.5, P0 - 0.02, 0.4, 0.2)
        lens_on(c, t, L_O, cam.screen(*A.head_point(OX, GY, MS, p, (-46, 22))), lambda cc: sc.fur_lens(cc, t, *L_O, ease(prog(t, LEAVES - 0.1, FUR_ + 0.5))), la)
        k = ease(prog(t, P0 - 0.1, U0 + 0.1))                # Poppy comes over the fence, at her true size, with the glass on her
        sx, sy = cam.screen(lerp(70, 300, k) + 26 * math.sin(t * 2.3), lerp(870, 1010, k) + 22 * math.sin(t * 3.1 + 1))
        pa = window(t, P0 - 0.05, U0 + 0.1, 0.35, 0.05)
        if pa <= 0:
            return
        speck(c, sx, sy)
        L = (540 + 12 * math.sin(t * 1.1), 690 + 8 * math.sin(t * 1.6), 212)

        def inner(cc):
            g = cairo.LinearGradient(0, L[1] - 220, 0, L[1] + 220)
            g.add_color_stop_rgba(0, *hexc("#f7e6bf"))
            g.add_color_stop_rgba(1, *hexc("#c9d79a"))
            cc.set_source(g)
            cc.paint()
            poppy.draw(cc, st, L[0] + 22 + 5 * math.sin(t * 5), L[1] - 4 + 7 * math.sin(t * 3.3), 1.06, fly=1.0, phase=t,
                       probe=0.25 + 0.4 * window(t, BLOOD - 0.1, EGGS, 0.2, 0.3), blink=blinking(t, 0.3, 2.4), happy=0.5, ang=0.06 * math.sin(t * 2.6))
        lens_on(c, t, L, (sx, sy), inner, pa)
        tag(c, "Poppy", CX, 458, window(t, PNAME - 0.25, BLOOD - 0.50, 0.2, 0.2), sub="a mosquito", pointer=False)
        label(c, "only female mosquitoes bite", CX, 428, window(t, BLOOD - 0.45, U0 + 0.1, 0.25, 0.05), size=40)

    tl.add(s_oil, O0, U0 + 0.05, transition="cut")

    # ================================================================== F. the scent meets Poppy
    H0 = q["chew"].start
    IRR, TURN = W("turns", "irritating"), W("turns", "turns")
    cam_f = keyed_cam([(U0 - 0.1, 1.0, 540, 1130), (IRR + 0.4, 1.10, 540, 1120), (H0 - 0.2, 1.05, 540, 1130)])

    def s_scent(c, t, ctx):
        cam = cam_f(t)
        c.save()
        cam.apply(c)
        paint(c, sc.flank())
        sc.scent(c, t, 540, 1330, n=17, h=640, spread=400, a=0.85 * ease(prog(t, U0 - 0.3, U0 + 0.9)), seed=6, w=8)
        r = rng(90)
        for i in range(40):                                  # the oil on the hairs
            x, y, rad = r.uniform(20, 1060), r.uniform(1270, 1760), r.uniform(5, 10)
            a = 0.55 + 0.45 * math.sin(t * 3 + i * 1.9)
            g = cairo.RadialGradient(x - 2, y - 3, 0, x, y, rad)
            g.add_color_stop_rgba(0, 1, 1, 0.8, a)
            g.add_color_stop_rgba(1, 0.80, 0.80, 0.25, 0.75 * a)
            c.set_source(g)
            c.arc(x, y, rad, 0, TAU)
            c.fill()
        k1 = ease_out(prog(t, U0 - 0.2, IRR - 0.15))         # in, and down towards the fur
        back = ease(prog(t, IRR - 0.05, IRR + 0.55))         # a jolt backwards
        away = prog(t, TURN - 0.10, H0 + 0.10)
        shiver = window(t, IRR, TURN, 0.1, 0.2)
        e = away ** 1.7
        x = lerp(90, 560, k1) - 70 * back + 9 * math.sin(t * 46) * shiver + 70 * math.sin(math.pi * min(1.0, away * 1.8)) * (1 - away) - 250 * e
        y = lerp(640, 1010, k1) - 130 * back - 1330 * e
        ang = lerp(0.10, 0.34, k1) * (1 - back) - 0.10 * back + (0.05 * math.sin(t * 2.4) + 0.07 * math.sin(t * 39) * shiver) * (1 - away)
        ang -= 1.95 * ease(prog(away, 0.0, 0.50))            # she pulls up, over, and back the way she came
        if away < 1:
            poppy.draw(c, st, x + 8 * math.sin(t * 3), y + 10 * math.sin(t * 2.6), 1.55, fly=1.0, phase=t * 1.2, probe=0.5 * k1 * (1 - back),
                       blink=blinking(t, 0.3, 2.4) and t < IRR - 0.2, happy=lerp(0.4, -2.2, back), ang=ang)
        c.restore()
        label(c, "tested on dengue and malaria mosquitoes", CX, TOP, window(t, IRR - 0.7, TURN + 0.15, 0.3, 0.3), size=38)

    tl.add(s_scent, U0, H0 - 0.25, transition="cut")

    # ================================================================== G + C. chewing: one leaf against another
    J0 = q["japan"].start
    TWEN = W("chew", "twenty")
    CARD = W("chew", "damaged") - 0.35
    cam_c = keyed_cam([(H0 - 0.4, 1.9, 745, 1195), (CARD + 0.1, 2.05, 750, 1190)])

    def s_chew(c, t, ctx):
        cam = cam_c(t)
        p = adj(A.SNIFF, nx=14 + 5 * math.sin(t * 16 + 1), ny=-14 + 4 * math.sin(t * 8), hr=2 + 8 * math.sin(t * 16))
        hx, hy = A.head_point(MX, GY, MS, p)

        def mouthful():
            sc.mouth_leaf(c, A.head_point(MX, GY, MS, p, A.MOUTH_AT), lerp(112, 34, prog(t, H0 - 0.1, CARD)), 0.34 + 0.16 * math.sin(t * 16), s=1.12)
        place(c, t, cam, p, dict(eyes=0.45, happy=1.0, ear=0.4 * math.sin(t * 7)), push=[(hx + 60, hy - 10, 64, 0, 135)], after=mouthful)
        nx, ny = cam.screen(*A.head_point(MX, GY, MS, p, (64, 26)))
        crumbs(c, t, nx + 20, ny, H0 - 1, CARD + 1, n=12, big=1.4)
        sc.scent(c, t, nx + 70, ny - 20, n=7, h=420, spread=120, a=0.9, seed=2, w=7)

    tl.add(s_chew, H0 - 0.30, CARD + 0.05, transition="cut")

    def s_leaves(c, t, ctx):
        card(c)
        sway = 0.075 * math.sin(t * 2.2)
        float_in(c, t, 540, 1170, 0.35, (CARD, J0 + 0.4), (0.92, 1.12))
        for x, bite, n, t0, seed in ((285, 0.0, 1, CARD + 0.35, 5), (755, 1.0, 20, TWEN - 0.35, 4)):
            c.move_to(x, 1150)
            c.curve_to(x, 1180, x + 8, 1200, x + 4, 1226)
            c.set_source_rgba(*sc.LEAF_IN[:3], 0.9)
            c.set_line_width(9)
            c.stroke()
            sc.leaf(c, x, 1150, 300, 122, -math.pi / 2 + sway * (1 if bite else -1), 0.25, bite=bite)
            sc.scent_dots(c, t, x, 900, n, spread=118 if n > 1 else 0, h=440 if n > 1 else 150, seed=seed, t0=t0, first=CARD + 0.35)
        c.restore()
        ka = ease(prog(t, CARD + 0.1, CARD + 0.5))
        label(c, "whole leaf", 285, 1285, ka, size=40)
        label(c, "chewed leaf", 755, 1285, ka, size=40)
        c.restore()

    tl.add(s_leaves, CARD, J0 + 0.05, transition="cut")

    # ================================================================== C. the test in Japan
    E0, Y0 = q["fewer"].start, q["why"].start
    SILV, SAME = W("japan", "silver"), W("japan", "same")
    LX, LY, LS = 372, 1200, 1.16

    def s_japan(c, t, ctx):
        card(c)
        float_in(c, t, 600, 1150, 0.35, (J0, E0 + 0.4), (0.90, 1.07))
        k = prog(t, J0 - 0.1, SILV - 0.1)
        rub = ease(prog(t, SILV - 0.4, SILV + 0.1))
        s = math.sin((t - SILV) * 4.2)
        rp = A.blend(adj(A.CHEEK, nx=-16, ny=-16), adj(A.CHEEK, nx=14, ny=12), 0.5 + 0.5 * s)
        if t > SAME - 0.2:
            rp = A.blend(rp, A.blend(adj(A.CHEEK2, nx=-10, ny=10), adj(A.CHEEK2, nx=14, ny=-14), 0.5 + 0.5 * s), ease(prog(t, SAME - 0.2, SAME + 0.2)))
        x = lerp(90, LX, 1 - (1 - k) ** 1.3)
        p = A.blend(A.walk((x - LX) / LS), rp, rub)
        p["t4y"] += 24 * math.sin(t * 2.2)
        shove = 40 * rub * (0.6 + 0.4 * s)
        sc.silver_vine(c, t, 1000, 625, 1.42, push=(0.62, shove, -12 * rub), seed=3)
        with A.ginger():
            A.cat(c, st, x, LY, LS, p, eyes=0.0 if rub > 0.6 or blinking(t, 0.2, 2.6) else 1.0, happy=rub, breathe=math.sin(t * 2), t=t)
        sc.silver_vine(c, t, 1050, 885, 1.0, push=(0.8, shove, -10 * rub), seed=9)
        c.restore()
        tag(c, "silver vine", 745, 655, window(t, SILV - 0.05, E0 + 0.05, 0.25, 0.05), sub="it climbs trees in Japan", pointer=False)
        c.restore()

    tl.add(s_japan, J0, E0 + 0.05, transition="cut")

    LAND = W("fewer", "landed")
    HITS = [(280, -164), (172, -168), (228, -138), (174, -116), (178, -76), (240, -64)]      # on her head: only heads were tested
    LANDS = (1, 2, 4)                                        # about half as many on the cat who rubbed

    def s_fewer(c, t, ctx):
        card(c)
        float_in(c, t, 540, 900, 0.22, (E0, Y0 + 0.4), (0.97, 1.05))
        rows = ((655, True), (1140, False))
        FS = 1.26
        for gy, rubbed in rows:
            if rubbed:
                sc.scent(c, t, CX + 120, gy - 150, n=13, h=300, spread=330, a=0.85, seed=3, col=(0.60, 0.70, 0.36), w=7)
            with A.ginger():
                mochi_under(c, st, CX - 10, gy, FS, rest=1.0, eyes=0.0, breathe=math.sin(t * 1.6 + gy), tail=0.3 + 0.2 * math.sin(t))
        r = rng(12)                                          # the same six visit each cat; where they end up is the point, not a count
        for row, (gy, rubbed) in enumerate(rows):
            for i, (ox, oy) in enumerate(HITS):
                t0 = E0 - 0.35 + 0.30 * i
                side = 1 if i % 2 == 0 else -1
                sx, sy = CX + side * 660, gy - 235 + r.uniform(-50, 50)
                tx_, ty_ = CX - 10 + FS * ox, gy + FS * oy - 20
                k = ease(prog(t, t0, t0 + 0.9))
                if not rubbed or i in LANDS:                     # lands
                    x, y = lerp(sx, tx_, k), lerp(sy, ty_, k) - 70 * math.sin(math.pi * k)
                    fly, ang = 1 - ease(prog(t, t0 + 0.75, t0 + 0.95)), 0.0
                else:                                        # comes close, then climbs away again
                    nx, ny = lerp(sx, tx_, 0.80), lerp(sy, ty_, 0.62) - 40
                    k2 = ease(prog(t, t0 + 0.8, t0 + 2.0))
                    x, y = lerp(lerp(sx, nx, k), CX + 800 + side * 100, k2), lerp(lerp(sy, ny, k), gy - 520, k2) - 50 * math.sin(math.pi * k)
                    fly, ang = 1.0, -0.8 * ease(prog(t, t0 + 0.7, t0 + 1.1))
                if k > 0:
                    poppy.draw(c, st, x + 4 * math.sin(t * 5 + i) * fly, y + 5 * math.sin(t * 4 + i) * fly, 0.27, fly=fly, phase=t + i, probe=1 - fly,
                               ang=ang, blink=blinking(t + i, 0.3, 2.4))
        c.restore()
        ka = ease(prog(t, E0, E0 + 0.3))
        label(c, "rubbed on silver vine", CX, 728, ka, size=40)
        label(c, "did not rub", CX, 1222, ka, size=40)
        label(c, "given a sleeping drug for the ten-minute test", CX, 1298, ease(prog(t, LAND, LAND + 0.3)), size=34)
        c.restore()

    tl.add(s_fewer, E0, Y0 + 0.05, transition="cut")

    # ================================================================== C. an idea, drawn on paper
    N0 = q["ten"].start
    LONG, PROV = W("why", "long"), W("why", "proved")

    def s_why(c, t, ctx):
        card(c)
        float_in(c, t, 540, 1160, 0.35, (Y0, N0 + 0.4), (0.95, 1.12))
        s = math.sin(t * 3.6)
        rp = A.blend(adj(A.CHEEK, nx=-14, ny=-16), adj(A.CHEEK, nx=12, ny=12), 0.5 + 0.5 * s)
        rp["t4y"] += 24 * math.sin(t * 2.0)
        rp["t3y"] += 10 * math.sin(t * 2.0 + 0.7)
        hx, hy = A.head_point(380, 1200, 1.10, rp)
        push = [(hx + 60, hy - 10, 62 + 10 * s, 0, 135)]
        sc.catnip(c, t, "back", push, at=(845, 1212), s=0.94)
        with A.wild():
            A.cat(c, st, 380, 1200, 1.10, rp, eyes=0.0, happy=1.0, breathe=math.sin(t * 2), stripes=hexc("#5c4327"), t=t)
        sc.catnip(c, t, "front", push, at=(845, 1212), s=0.94)
        arc = [(330 - 60 * math.sin(math.pi * i / 24) - 10 * i / 24, lerp(800, 560, i / 24)) for i in range(25)]
        arrow(c, arc, ease(prog(t, Y0 + 0.5, LONG)))
        a = ease(prog(t, Y0 + 0.9, Y0 + 1.3))
        if a > 0:
            u = prog(t, Y0 + 0.9, N0)
            for i in range(3):
                poppy.draw(c, st, 400 + 120 * i + 190 * u + 8 * math.sin(t * 3 + i), 500 - 46 * i + 40 * (i == 1) - 70 * u + 9 * math.sin(t * 2.6 + i * 2),
                           0.34, fly=1.0, phase=t + i, ang=-0.45, happy=-2.0, alpha=a)
        qa = ease(prog(t, PROV - 0.9, PROV - 0.5))
        if qa > 0:
            tx.center(c, "?", 205, 735 - 10 * (1 - qa), 150, RED, alpha=qa, bold=True)
        c.restore()
        label(c, "seen in zoo leopards, jaguars and lynx too", CX, 1285, window(t, LONG - 0.2, N0 + 0.05, 0.3, 0.05), size=36)
        c.restore()

    tl.add(s_why, Y0, N0 + 0.05, transition="cut")

    # ================================================================== G. enough
    Z0 = q["close"].start
    MIN, ENO = W("ten", "minutes"), W("ten", "enough")
    UPT = A.Track([(N0, A.BLISS), (MIN - 0.35, A.BLISS), (MIN + 0.25, A.SIDE), (MIN + 0.85, A.BOW), (MIN + 1.35, adj(A.SNIFF, ny=-30)),
                   (MIN + 1.75, dict(A.STAND, yaw=0.3))])
    cam_n = keyed_cam([(N0 - 0.1, 1.36, 525, 1300), (MIN + 0.3, 1.26, 515, 1270), (Z0 + 0.1, 1.16, 510, 1210)])

    def s_ten(c, t, ctx):
        cam = cam_n(t)
        p = UPT(t)
        shake = window(t, ENO - 0.25, ENO + 0.45, 0.1, 0.15)
        p["hr"] += 15 * math.sin(t * 34) * shake
        p["yaw"] = clamp(p["yaw"] + 0.5 * math.sin(t * 34 + 0.8) * shake, -1, 1)
        p["t4y"] += 14 * math.sin(t * 1.8)
        up = ease(prog(t, MIN - 0.3, MIN + 0.2))
        hx, hy = A.head_point(MX + 10, GY, MS, p)
        place(c, t, cam, p, dict(eyes=0.0 if blinking(t, 0.7, 2.7) or shake > 0.4 or up < 0.2 else up, happy=1.0, breathe=math.sin(t * 2),
                                 ear=math.sin(t * 34) * shake, oil=0.5), x=MX + 10, push=[(hx + 60, hy, 50, 0, 135)])
        for i in range(8):                                   # bits of leaf fly off as she shakes
            dx = rng(40 + i).uniform(-240, 240)
            u = prog(t, ENO - 0.2 + 0.05 * i, ENO + 0.6 + 0.05 * i)
            if 0 < u < 1:
                sx, sy = cam.screen(hx + dx * u, hy - 40 - 110 * math.sin(math.pi * u) + 160 * u * u)
                ellipse(c, sx, sy, 10, 5, 5 * u + i)
                c.set_source_rgba(*sc.LEAF_B[:3], 1 - u ** 3)
                c.fill()
        label(c, "catnip can't replace flea or heartworm medicine", CX, TOP, window(t, N0 + 0.15, Z0 + 0.05, 0.3, 0.05), size=38)

    tl.add(s_ten, N0, Z0 + 0.05, transition="cut")

    # ================================================================== G. evening
    Y1 = q["close"].end + 1.0
    LOVE, TERR = W("close", "lovely"), W("close", "irritating")
    cam_z = keyed_cam([(Z0 - 0.1, 1.10, 540, 1180), (Y1 + 0.2, 1.24, 520, 1180)])

    def s_close(c, t, ctx):
        cam = cam_z(t)
        turn = ease(prog(t, LOVE - 0.75, LOVE - 0.05))
        lick = window(t, LOVE - 0.2, Y1 + 0.5, 0.3, 0.2) * (0.72 + 0.10 * math.sin(t * 9) * (t < TERR + 0.3))
        shut = t > LOVE - 0.1 or blinking(t, 0.5, 3.0)

        def shown():
            sc.scent(c, t, MX + 30, GY - 190, n=11, h=330, spread=290, a=1.0, seed=3, w=6)
            mochi_under(c, st, MX + 30, GY + 6, 1.16, turn=turn, lick=lick, eyes=0.0 if shut else 1.0, happy=1.0, tail=t * 1.4, breathe=math.sin(t * 1.9))
        place(c, t, cam, None, {}, shown=shown, dusk=0.72)
        k = ease(prog(t, TERR - 1.5, TERR + 0.1))            # Poppy again: in over the fence, then she turns round and goes back the way she came
        e = ease(prog(t, TERR + 0.1, Y1 + 0.5))
        sx, sy = cam.screen(lerp(110, 300, k) + 18 * math.sin(t * 2.4) - 330 * e ** 1.3, lerp(820, 1010, k) + 14 * math.sin(t * 3) - 420 * e ** 1.2)
        pa = window(t, TERR - 1.3, Y1 - 0.05, 0.35, 0.3)
        if pa <= 0:
            return
        speck(c, sx, sy)
        L = (540, 640, 190)
        bad = ease(prog(t, TERR - 0.1, TERR + 0.3))

        def inner(cc):
            g = cairo.LinearGradient(0, L[1] - 200, 0, L[1] + 200)
            g.add_color_stop_rgba(0, *hexc("#8d93b8"))
            g.add_color_stop_rgba(1, *hexc("#a9a0a6"))
            cc.set_source(g)
            cc.paint()
            sh = window(t, TERR - 0.1, TERR + 0.5, 0.1, 0.2)
            f = ease(prog(t, TERR + 0.25, TERR + 0.95))
            poppy.draw(cc, st, L[0] + 20 - 36 * f + 5 * math.sin(t * 44) * sh, L[1] - 2 - 4 * f + 7 * math.sin(t * 3.3), lerp(0.95, 0.82, f), fly=1.0, phase=t,
                       happy=lerp(0.5, -2.2, bad), ang=0.12 - 0.30 * bad - 1.75 * f + 0.05 * math.sin(t * 2.6))
        lens_on(c, t, L, (sx, sy), inner, pa)

    tl.add(s_close, Z0, Y1 + 0.2, transition="cut")

    # ================================================================== end card
    def s_end(c, t, ctx):
        card(c)
        ta = ease(prog(t, Y1 + 0.1, Y1 + 0.5))
        sc.leaf(c, 812, 700, 130, 52, -2.5 + 0.05 * math.sin(t * 2), 0.2)
        sc.leaf(c, 850, 706, 150, 58, -1.1 + 0.05 * math.sin(t * 2 + 1), 0.6)
        A.cat(c, st, CX - 60, 690, 1.0, A.wriggle(t, 0.8), eyes=lazy(t, 2.0), happy=1.0, pads=1.0, t=t)
        tx.center(c, "Nepeta cataria", CX, 850, 62, INK, alpha=ta, italic=True)
        tx.center(c, "catnip", CX, 906, 38, SUB, alpha=ta * 0.9, italic=True)
        tx.center(c, "also tested: silver vine, Actinidia polygama", CX, 962, 34, SUB, alpha=ta * 0.9, italic=True)
        tx.center(c, "and the Asian tiger mosquito, Aedes albopictus", CX, 1010, 34, SUB, alpha=ta * 0.9, italic=True)
        brand_plate(c, CX, 1170, ease(prog(t, Y1 + 0.2, Y1 + 0.7)))
        c.restore()

    tl.add(s_end, Y1, DUR + 0.1, transition="cut")

    # ================================================================== audio
    moods = [(0.0, "playful"), (M0, "cozy"), (SNF, "curious"), (R0, "playful"), (F0, "wonder"), (T0, "cozy"), (O0, "playful"), (P0, "mystery"),
             (H0, "curious"), (Y0, "wonder"), (N0, "cozy"), (Z0, "finale")]
    make_audio = episode_audio(DUR, Q, SCRIPT, SFX, track, moods)
    return tl, ctx, make_audio, Q


LOOK = ["teaser", "upside", "walk", "catnip", "sniff", "lick", "chew", "chin", "cheek", "cheek2", "bow", "side", "back", "good", "grey_sniff", "grey_off",
        "oil", "poppy", "eggs", "scent", "irritating", "away", "chewing", "leaves", "silver_vine", "fewer", "fewer_end", "why", "proved", "ten", "enough",
        "lovely", "terrible", "end"]


def look_times(Q):
    q = Q

    def w(ln, x):
        return q[ln].word(x)
    d = w("roll", "down")
    return dict(zip(LOOK, [
        0.0, w("hook", "upside") + 0.5, w("mochi", "Mochi") + 0.5, w("mochi", "catnip") + 0.3, w("sniff", "leaves"), w("lick", "licks") + 0.12, w("bite", "chews") + 0.3,
        w("rub", "chin") + 0.1, w("rub", "both") + 0.3, w("rub", "cheeks") + 0.4, d + 0.4, d + 0.85, d + 1.9, q["good"].end, w("third", "hardly") + 0.3, q["third"].end + 0.4,
        q["oil"].end, w("poppy", "mosquito") + 0.2, q["poppy"].end, w("turns", "loves") + 0.3, w("turns", "irritating") + 0.5, w("turns", "turns") + 0.35,
        w("chew", "helps") + 0.2, q["chew"].end, q["japan"].end, w("fewer", "landed") + 0.2, q["fewer"].end + 0.5, w("why", "long") + 0.5, q["why"].end,
        w("ten", "ten"), w("ten", "enough") + 0.1, w("close", "lovely") + 0.4, w("close", "irritating") + 0.6, q["close"].end + 3.2]))


def key_times(Q):
    return list(look_times(Q).values())


def main():
    """`python -m episodes.<pkg>.episode stills|look|render|captions|check` — same as `python -m engine.ep <cmd> <ep>`."""
    from engine.ep import episode_main
    episode_main(__file__)


if __name__ == "__main__":
    main()
