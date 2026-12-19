"""Episode 025 — Coral and Orzo: the city of tiny animals on a loggerhead sea turtle's shell.

Settings:
  O  open blue water (scenery.open_sea), no bottom          B  a plain sandy bottom (scenery.seabed)
  S  the shell at Orzo's scale, about 1 mm wide (street)    T  the shell at barnacle scale, about 5 cm wide (town)
  N  a Florida nesting beach at night (beach, beach_top)    D  deep water from above, for the count (dark_water)
  W  the sea's surface (surface)                            card = two shores on paper
Coral is only the turtle's name: no reef and no coral animal appears anywhere. Coral's shell is never "cleaned" by name: the turtle on
the beach is one of the 23 the scientists met, and she goes back to the sea. Orzo is drawn at his true size in the town (about 16 px), so
his face shows through the glass. The dots in the count are real numbers: one dot = ten animals. Scientific names: end card only.
Run:
    .venv/Scripts/python -m engine.ep look e025
"""
import math
import os

import cairo

from characters import coral, orzo
from engine import backgrounds as bg
from engine import style as styles
from engine import text as tx
from engine.core import TAU, clamp, ease, ellipse, hexc, lerp, prog, rng, rounded_rect, window
from engine.kit import blinking, brand_plate, card, drift, episode_audio, keyed_cam, lens, lens_on, paint
from engine.scene import Timeline, label, sparkles, tag
from engine.voice import narrate
from episodes.e025_turtle_city import art
from episodes.e025_turtle_city import scenery as sc
from episodes.e025_turtle_city.script import SCRIPT, SFX

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = "025-what-lives-on-a-sea-turtles-shell"
INK = hexc("#3a2a1a")
CX = 540
TOP = 535                                    # top label line (world)
NIGHT = (0.10, 0.16, 0.34, 0.36)             # moonlight over the colours
AVERAGE, RECORD = 33781, 146190


def build(style_name):
    st = styles.get(style_name)
    TEASER = 0.9
    track, Q, caps, end = narrate(SCRIPT, os.path.join(HERE, "voice_cache"), t0=TEASER + 0.15)
    DUR = end + 4.6
    tl = Timeline(DUR, captions=caps)
    ctx = {"style": st, "vignette": bg.vignette(), "watermark": True, "fade_in": 0.0}
    q = Q
    caps[0].start -= 0.35                                                 # the first caption anyone reads: give it a moment longer

    # ================================================================== helpers
    def lid(t, off=0.0, every=4.2):
        """How far a turtle's eyelid is down: a slow blink, a third of a second long."""
        u = (t + off) % every
        return math.sin(math.pi * u / 0.34) if u < 0.34 else 0.0

    def swim_bob(ph, s, k=9.0):
        """Her body lifts as the flippers press down."""
        return -k * s * math.sin(ph - 0.5)

    def turtle(c, t, x, y, s, **kw):
        kw.setdefault("blink", lid(t))
        kw.setdefault("t", t)
        kw.setdefault("hind", t * 1.4)
        coral.draw(c, st, x, y, s, **kw)

    def ozo(c, pts, L, t, **kw):
        kw.setdefault("blink", blinking(t, 0.4, 2.9))
        orzo.draw(c, st, pts, L * orzo.WIDTH, **kw)

    def ground_in(cc, LX, LY, LR, y, seed=1, green=0.5, night=False):
        """Inside the glass: the shell's surface at a slant, under blue water (or, on the beach, wet and in the night air)."""
        g = cairo.LinearGradient(0, LY - LR, 0, y)
        g.add_color_stop_rgba(0, *hexc("#24385a" if night else "#bfe6e8"))
        g.add_color_stop_rgba(1, *hexc("#48607f" if night else "#74b7c6"))
        cc.set_source(g)
        cc.paint()
        cc.move_to(LX - LR - 10, LY + LR + 10)
        for i in range(21):
            xx = LX - LR - 10 + (2 * LR + 20) * i / 20
            cc.line_to(xx, y + 6 * math.sin(i * 0.5 + seed))
        cc.line_to(LX + LR + 10, LY + LR + 10)
        cc.close_path()
        g = cairo.LinearGradient(0, y, 0, LY + LR)
        g.add_color_stop_rgba(0, *hexc("#6f5050" if night else "#a8694a"))
        g.add_color_stop_rgba(0.25, *hexc("#7c4c3f" if night else "#b8754c"))
        g.add_color_stop_rgba(1, *hexc("#583430" if night else "#9a5738"))
        cc.set_source(g)
        cc.fill_preserve()
        cc.set_source_rgba(*hexc("#3b1f14")[:3], 0.35)
        cc.set_line_width(3)
        cc.stroke()
        r = rng(40 + seed)
        for _ in range(int(16 * green)):
            xx, yy = LX + r.uniform(-1, 1) * LR, y + r.uniform(12, max(20, LY + LR - y))
            ellipse(cc, xx, yy, 11, 4, r.uniform(-0.5, 0.5))
            cc.set_source_rgba(*hexc("#c9ac45")[:3], 0.9)
            cc.fill()
        for i in range(15):                                               # grain of the plate, running away from the viewer: it lies flat
            xx, yy = LX + r.uniform(-1, 1) * LR, y + 14 + r.random() ** 1.3 * (LY + LR - y)
            w = r.uniform(26, 80)
            cc.move_to(xx - w, yy)
            cc.curve_to(xx - w * 0.3, yy - 5, xx + w * 0.3, yy + 5, xx + w, yy)
            cc.set_source_rgba(*((0.80, 0.90, 1.0, 0.30) if night else (0.24, 0.11, 0.06, 0.28)))
            cc.set_line_width(4 if night else 3)
            cc.stroke()

    # ================================================================== O. hook: closer and closer to her shell
    C0, SMALL = q["coral"].start, q["hook"].word("small")
    MOST = q["hook"].word("Most")
    PH = 2.15                                                             # radians of wing beat per second (a beat every 2.9 s)

    def hook_pose(t):
        ph = 0.45 + t * PH
        return dict(yaw=0.56 + 0.02 * math.sin(t * 0.5), elev=0.46, roll=0.05 * math.sin(t * 0.8), pitch=0.03 + 0.02 * math.sin(ph), stroke=ph,
                    head_yaw=0.16 + 0.10 * math.sin(t * 0.7), head_pitch=0.04)

    def hook_at(t):
        ph = 0.45 + t * PH
        return 484 + 8 * math.sin(t * 0.6), 1020 + swim_bob(ph, 1.14), 1.14
    L_H = (540, 880, 238)
    x_, y_, s_ = hook_at(SMALL)
    spot0 = coral.shell_pt(*coral.CITY_SPOT, x_, y_, s_, **hook_pose(SMALL))
    cam_h = keyed_cam([(0.0, 1.0, 540, 1130), (q["hook"].word("city") - 0.5, 1.03, 535, 1110), (MOST + 0.25, 1.55, spot0[0] + 10, spot0[1] - 60),
                       (SMALL + 0.3, 2.15, spot0[0], spot0[1] - 116), (C0 + 0.1, 2.28, spot0[0], spot0[1] - 112)])

    def s_hook(c, t, ctx):
        cam = cam_h(t)
        c.save()
        cam.apply(c)
        paint(c, sc.open_sea())
        sc.rays(c, t)
        sc.specks(c, t, -90, 4, n=60, seed=5)
        x, y, s = hook_at(t)
        turtle(c, t, x, y, s, light=t, look=(0.2, 0.0), **hook_pose(t))
        sc.specks(c, t, -170, 6, n=14, seed=6, a=0.55, r0=(3, 6))
        c.restore()
        tgt = cam.screen(*coral.shell_pt(*coral.CITY_SPOT, x, y, s, **hook_pose(t)))

        def inner(cc):
            LX, LY, LR = L_H
            gy = LY + 70
            ground_in(cc, LX, LY, LR, gy, 1)
            art.algae(cc, LX + 150, gy + 8, 190, t, "red", seed=2, bend=0.2)
            art.algae(cc, LX - 178, gy + 8, 150, t, "green", seed=4, bend=0.2)
            for i, (dx, dy, L, an) in enumerate(((-92, 34, 180, 0.10), (70, 106, 170, 3.0), (46, -118, 180, -0.4))):
                xx, yy = drift(t + i * 1.7, LX + dx, LY + dy, 10, 6, 1.0)
                art.worm(cc, st, xx, yy, L, t, an, seed=i, sp=7)
            for i, (dx, dy, an) in enumerate(((62, 22, -0.2), (-110, -72, 0.5), (-84, 130, 0.1))):
                hop = 16 * max(0, math.sin(t * 2.3 + i * 2)) ** 3
                art.copepod(cc, st, LX + dx + math.cos(an) * hop, LY + dy + math.sin(an) * hop, 0.95, an, t + i)
        lens_on(c, t, L_H, tgt, inner, ease(prog(t, SMALL - 0.45, SMALL)))
        label(c, "look closely at this shell", CX, TOP, window(t, -1, MOST - 0.1, 0.1, 0.25), size=45)

    tl.add(s_hook, 0.0, C0 - 0.05, transition="cut")

    # ================================================================== B. Coral over the sand, then her jaws
    JAW, CRUSH = q["coral"].word("jaws"), q["coral"].word("crush")
    LOG, D0 = q["coral"].word("loggerhead"), q["dig"].start

    def s_coral(c, t, ctx):
        k = prog(t, C0 - 0.1, JAW)
        z = lerp(1.0, 1.06, ease(k))
        c.save()
        c.translate(540, 1000)
        c.scale(z, z)
        c.translate(-540, -1000)
        paint(c, sc.seabed())
        sc.rays(c, t, 0.12)
        ph = 5.6 + t * PH
        x, y = lerp(400, 480, k), 930 + swim_bob(ph, 1.0)
        c.save()                                                          # her soft shadow slides over the sand
        ellipse(c, x + 70, 1450, 330 + 20 * math.sin(ph), 24)
        c.set_source_rgba(0.30, 0.24, 0.14, 0.20)
        c.fill()
        c.restore()
        sc.specks(c, t, -100, 2, n=50, seed=8, y1=1380)
        turtle(c, t, x, y, 1.0, yaw=0.20, elev=0.16, roll=0.04 * math.sin(ph), pitch=0.02 * math.sin(ph), stroke=ph, light=t, head_yaw=0.30 * ease(prog(t, LOG, LOG + 0.7)), look=(0.1, 0.1), happy=0.8)
        c.restore()
        hx, hy = coral.head_pt(x, y, 1.0, (10, 0, 11), yaw=0.20, elev=0.16)
        ta = window(t, q["coral"].word("Coral") - 0.05, JAW - 0.1, 0.25, 0.1)
        tag(c, "Coral", clamp(hx - 60, 300, 800), hy - 60, ta, size=56, sub="loggerhead sea turtle")

    tl.add(s_coral, C0 - 0.05, JAW - 0.05, transition="cut")

    def s_jaws(c, t, ctx):
        k = ease(prog(t, JAW - 0.1, D0))
        c.save()
        z = lerp(1.0, 1.10, k)
        c.translate(540, 1060)
        c.scale(z, z)
        c.translate(-540, -1060)
        paint(c, sc.seabed())
        sc.rays(c, t, 0.10)
        sc.specks(c, t, -20, 4, n=40, seed=9, y1=1380)
        reach = ease(prog(t, JAW - 0.1, CRUSH - 0.12))
        chew = 0.16 * max(0, math.sin((t - CRUSH) * 9)) * prog(t, CRUSH + 0.35, CRUSH + 0.5)
        mouth = 0.86 * ease(prog(t, JAW - 0.30, JAW + 0.02)) * (1 - 0.42 * ease(prog(t, CRUSH - 0.10, CRUSH)) - 0.58 * ease(prog(t, CRUSH + 0.10, CRUSH + 0.20))) + 0.12 * window(t, CRUSH + 0.16, CRUSH + 0.5, 0.1, 0.3) + chew
        s = 2.35
        pose = dict(yaw=0.16, elev=0.10, amp=0.25, stroke=t * 1.2, head_pitch=-0.16, head_yaw=0.06, neck=0.35 + 0.35 * reach)
        x, y = -330 + 60 * reach, 1080 + 8 * math.sin(t * 1.2)
        bx, by = coral.head_pt(x, y, s, (24.2, 0, -7.4 + 1.2 * (1 - mouth)), **pose)

        def clam(cc):                                                     # the clam lies between her jaws, cracks, then breaks
            k_ = ease(prog(t, CRUSH - 0.06, CRUSH + 0.02))
            cc.scale(0.37, 0.37 * (1 - 0.18 * k_))
            art.clam(cc, st, 0, 0, 1.0, crack=k_ * 1.5, ang=0.10)
        turtle(c, t, x, y, s, light=t, mouth=mouth, look=(0.35, 0.5), happy=0.5, city=0.0, blink=max(lid(t), 0.85 * window(t, CRUSH - 0.02, CRUSH + 0.32, 0.06, 0.2)), bite=clam if t < CRUSH + 0.16 else None, **pose)
        art.clam_bits(c, bx - 6, by + 26, prog(t, CRUSH + 0.12, CRUSH + 1.8), 1.25)
        c.restore()
        label(c, "she eats crabs and sea snails too", CX, TOP, window(t, CRUSH + 0.25, D0 + 1.0, 0.25, 0.1), size=39)      # runs on into the next shot

    tl.add(s_jaws, JAW - 0.05, D0 - 0.05, transition="cut")

    # ================================================================== B. she digs; the tiny animals swirl up and land
    L0, O0 = q["land"].start, q["orzo"].start
    DIGS, SWIRL, SHELLW, STAY = q["dig"].word("digs"), q["dig"].word("swirl"), q["land"].word("shell"), q["land"].word("stay")
    TINY = q["dig"].word("tiny")
    DX, DY, DS = 425, 1288, 1.0
    L_D = (540, 800, 218)

    def dig_pose(t):
        k = 1 - 0.75 * ease(prog(t, L0 + 0.2, L0 + 1.2))
        return dict(yaw=0.10, elev=0.20, pitch=-0.05, amp=0.10, dig=1.0, dig_phase=t * 4.4 * 1.0 if k > 0.9 else 4.4 * t, sweep=0.15, splay=0.1, neck=0.6,
                    head_pitch=-0.42 + 0.10 * math.sin(t * 2.2) * k, head_yaw=0.12 + 0.12 * math.sin(t * 0.9), hind=t * 0.8)
    spot1 = coral.shell_pt(-14, 8, DX, DY, DS, **dig_pose(L0))
    cam_d = keyed_cam([(D0 - 0.1, 1.0, 540, 1130), (TINY, 1.05, 520, 1130), (L0 + 0.1, 1.08, 500, 1130), (SHELLW + 0.2, 1.50, spot1[0] + 20, spot1[1] + 10), (O0, 1.58, spot1[0] + 10, spot1[1] + 6)])

    def s_dig(c, t, ctx):
        cam = cam_d(t)
        c.save()
        cam.apply(c)
        paint(c, sc.seabed())
        sc.rays(c, t, 0.11)
        up = ease(prog(t, DIGS - 0.2, SWIRL + 0.9))
        pose = dig_pose(t)
        sc.cloud(c, t, DX + 40, 1360, up, 430, 420, 0.55)
        ellipse(c, DX + 20, 1404, 380, 30)
        c.set_source_rgba(0.28, 0.20, 0.10, 0.30)
        c.fill()
        breath = 2.5 * math.sin(t * 1.3)
        turtle(c, t, DX, DY + breath, DS, light=t, look=(0.3, 0.6), happy=0.6, **pose)
        c.save()                                                          # the sand closes over the flipper: it works below the surface
        c.move_to(330, 1440)
        c.curve_to(400, 1432, 440, 1404, 520, 1410)
        c.curve_to(600, 1398, 680, 1404, 730, 1418)
        c.curve_to(790, 1430, 830, 1436, 880, 1442)
        c.line_to(880, 1760)
        c.line_to(330, 1760)
        c.close_path()
        c.clip()
        paint(c, sc.seabed())
        c.restore()
        c.move_to(350, 1440)
        c.curve_to(410, 1430, 440, 1404, 520, 1410)
        c.curve_to(600, 1398, 680, 1404, 730, 1418)
        c.curve_to(790, 1430, 830, 1436, 870, 1441)
        c.curve_to(760, 1462, 480, 1466, 350, 1440)
        c.set_source_rgba(*hexc("#ecdcae"))
        c.fill()
        for j in range(22):                                               # every scoop throws a fan of grains back
            r = rng(500 + j)
            u = (t * 0.70 + j / 22 * 3) % 1.0
            px, py = 590 - 330 * u * r.uniform(0.5, 1.2), 1420 - (260 * r.uniform(0.5, 1.1)) * 4 * u * (1 - u) * 0.8
            ellipse(c, px, py, r.uniform(3, 7), r.uniform(3, 6))
            c.set_source_rgba(*hexc(("#f3e3b6", "#b4935d")[j % 2])[:3], (1 - u) * up * (1 - 0.7 * prog(t, L0 + 0.4, L0 + 1.4)))
            c.fill()
        sc.grains(c, t, 560, 1410, up, n=120, spread=(470, 560), back=2.4, a=0.95 * (1 - 0.5 * prog(t, SHELLW, O0)))
        for j in range(46):                                               # and the small lives among them come down on her back
            r = rng(900 + j)
            px, py = r.uniform(-42, 30), r.uniform(-18, 30)
            ex, ey = coral.shell_pt(px, py, DX, DY + breath, DS, **pose)
            t1 = L0 + 0.25 + r.uniform(0, 1.0) * (STAY - L0 - 0.1)
            k = prog(t, t1 - 1.5, t1)
            if k <= 0:
                continue
            xx, yy = ex + (1 - k) * r.uniform(-60, 160) + 16 * (1 - k) * math.sin(t * 3 + j), ey - (1 - k) * r.uniform(170, 330)
            for q_, al in ((7.5, 0.25), (3.2, 1.0)):
                c.arc(xx, yy, q_, 0, TAU)
                c.set_source_rgba(*hexc(("#fff6d4", "#ffe9b0", "#ffe0c4")[j % 3])[:3], min(1, k * 3) * al)
                c.fill()
        c.restore()

        def inner(cc):
            LX, LY, LR = L_D
            g = cairo.RadialGradient(LX, LY, 20, LX, LY, LR)
            g.add_color_stop_rgba(0, *hexc("#cfe6da"))
            g.add_color_stop_rgba(1, *hexc("#8fc0c0"))
            cc.set_source(g)
            cc.paint()
            for i in range(24):                                           # sand grains, as big as they really are beside a worm
                r = rng(60 + i)
                a, d = r.uniform(0, TAU) + t * 0.8, math.sqrt(r.random()) * LR * 1.05
                xx, yy = LX + math.cos(a) * d, LY + math.sin(a) * d * 0.9
                z = r.uniform(17, 33)
                cc.save()
                cc.translate(xx, yy)
                cc.rotate(t * r.uniform(-1.4, 1.4) + i)
                cc.move_to(-z, -z * 0.2)
                cc.curve_to(-z * 0.8, -z * 0.8, -z * 0.1, -z, z * 0.5, -z * 0.7)
                cc.curve_to(z * 1.1, -z * 0.4, z, z * 0.5, z * 0.4, z * 0.8)
                cc.curve_to(-z * 0.3, z, -z, z * 0.6, -z, -z * 0.2)
                cc.set_source_rgba(*hexc(("#f2e2b4", "#dcc08a", "#fbf3da", "#cfa66e")[i % 4])[:3], 0.96)
                cc.fill_preserve()
                cc.set_source_rgba(0.42, 0.30, 0.16, 0.8)
                cc.set_line_width(2.6)
                cc.stroke()
                cc.restore()
            for i in range(3):
                a = t * 0.8 + i * TAU / 3 + 0.4
                art.worm(cc, st, LX + math.cos(a) * 96, LY + math.sin(a) * 88, 170, t, a + 1.5, seed=i, sp=9)
            for i in range(2):
                a = t * 0.8 + i * math.pi + 1.5
                art.copepod(cc, st, LX + math.cos(a) * 140, LY + math.sin(a) * 120, 0.95, a + 1.2, t + i)
        tgt = cam.screen(520, 1085)
        lens_on(c, t, L_D, tgt, inner, window(t, TINY - 0.25, L0 + 0.25, 0.35, 0.2))
        label(c, "she eats crabs and sea snails too", CX, TOP, window(t, D0 - 1.0, TINY - 0.2, 0.25, 0.1), size=39)
        label(c, "they normally live between grains of sand", CX, TOP, window(t, L0 + 0.5, O0 - 0.1, 0.3, 0.1), size=39)

    tl.add(s_dig, D0 - 0.05, O0 - 0.05, transition="cut")

    # ================================================================== S. Orzo at home
    G0, RW = q["glue"].start, q["orzo"].word("roundworm") + 0.1
    SY = sc.STREET
    OL = 600

    def s_orzo(c, t, ctx):
        z = lerp(1.0, 1.03, ease(prog(t, O0, G0)))
        c.save()
        c.translate(540, 1200)
        c.scale(z, z)
        c.translate(-540, -1200)
        paint(c, sc.street())
        art.strand(c, 985, SY + 10, t, "green", seed=3, w=66, lean=0.10)
        art.strand(c, 26, SY + 14, t, "green", seed=8, w=50, lean=0.06)
        walk = ease(prog(t, O0 - 0.5, O0 + 1.6))
        x = lerp(190, 452, walk)
        ph = x / OL * 1.45 * TAU * 1.0 + 1.6 * math.sin(t * 1.1) * walk * 0.35 + t * 0.9
        pts = orzo.wave(x, SY - 62, OL, 0.0, ph, amp=0.062)
        ellipse(c, x, SY + 8, OL * 0.46, 13)
        c.set_source_rgba(0.16, 0.07, 0.04, 0.35)
        c.fill()
        ozo(c, pts, OL, t, look=(0.2, 0.15), happy=1.0)
        hx, hy, _ = orzo.head_of(pts)
        c.restore()
        sc.specks(c, t, 26, 3, n=34, seed=11, a=0.6, y1=1300)
        X = lambda v: 540 + (v - 540) * z                                  # noqa: E731
        Y = lambda v: 1200 + (v - 1200) * z                                # noqa: E731
        tag(c, "Orzo", clamp(X(hx) - 40, 300, 780), Y(hy) - 60, window(t, q["orzo"].word("Orzo") - 0.05, G0 - 0.05, 0.25, 0.1), size=56, sub="sea roundworm")
        a = window(t, RW, G0 - 0.05, 0.25, 0.1)
        if a > 0:                                                         # a true ruler: he is 0.75 mm
            x0, x1, yy = X(x - OL * 0.48), X(x - OL * 0.48) + OL * z / 0.75 * ease(prog(t, RW, RW + 0.5)), 890
            for w, col in ((13, (0.20, 0.13, 0.08, 0.45 * a)), (7, (1, 0.98, 0.93, a))):
                for p in (((x0, yy), (x1, yy)), ((x0, yy - 20), (x0, yy + 20)), ((x1, yy - 20), (x1, yy + 20))):
                    c.move_to(*p[0])
                    c.line_to(*p[1])
                    c.set_source_rgba(*col)
                    c.set_line_width(w)
                    c.set_line_cap(cairo.LINE_CAP_ROUND)
                    c.stroke()
            label(c, "1 mm", (x0 + X(x - OL * 0.48) + OL * z / 0.75) / 2, yy - 62, a, size=46)

    tl.add(s_orzo, O0 - 0.05, G0 - 0.05, transition="cut")

    # ================================================================== S. the glue holds when the water pulls
    B0, HOLD, TIP = q["barn"].start, q["glue"].word("hold"), q["glue"].word("tail")
    TX, TY = 220, SY + 2
    cam_g = keyed_cam([(G0 - 0.1, 2.0, 330, 1240), (TIP + 0.1, 1.9, 340, 1240), (HOLD - 0.1, 1.0, 540, 1130), (B0, 1.04, 540, 1130)])

    def s_glue(c, t, ctx):
        cam = cam_g(t)
        wind = ease(prog(t, HOLD - 0.45, HOLD + 0.1)) * (1 - 0.35 * ease(prog(t, HOLD + 0.8, B0)))
        c.save()
        cam.apply(c)
        paint(c, sc.street())
        art.strand(c, 985, SY + 10, t, "green", seed=3, w=66, lean=0.10 + 0.7 * wind)
        art.strand(c, 26, SY + 14, t, "green", seed=8, w=50, lean=0.06 + 0.7 * wind)
        pts = orzo.hold(TX, TY, 660, -0.62, t, wind)
        orzo.draw_glue(c, TX - 4, TY + 4, 22, ease(prog(t, G0 - 0.02, G0 + 0.35)))
        ozo(c, pts, 660, t, look=(0.2, -0.1), happy=lerp(0.9, 0.3, wind), blink=blinking(t, 0.4, 2.9) or HOLD - 0.05 < t < HOLD + 0.35)
        sc.stream(c, t, 620, SY - 20, n=26, seed=3, speed=1300, a=0.65 * wind)
        c.restore()
        label(c, "many sea roundworms can do this", CX, TOP, window(t, G0 + 0.15, B0 - 0.1, 0.25, 0.1), size=39)

    tl.add(s_glue, G0 - 0.05, B0 - 0.05, transition="cut")

    # ================================================================== T. barnacle town
    GAP, RUSH, SLOW = q["barn"].word("gaps"), q["barn"].word("rushing"), q["barn"].word("slows")
    S0 = q["shrimp"].start
    TY_ = sc.TOWN + 6
    cam_t = keyed_cam([(B0 - 0.1, 1.55, 250, 1200), (q["barn"].word("buildings") + 0.2, 1.45, 330, 1190), (GAP + 0.3, 1.0, 540, 1130), (S0, 1.05, 540, 1150)])
    L_T = (540, 845, 190)

    def s_barn(c, t, ctx):
        cam = cam_t(t)
        c.save()
        cam.apply(c)
        paint(c, sc.town())
        for i, (x, r_) in enumerate(((430, 92), (690, 110), (850, 80))):  # more buildings further back
            c.save()
            c.push_group()
            art.barnacle(c, st, x, TY_ - 62 + 4 * i, r_, t, 0.8, seed=10 + i, flow=1)
            c.pop_group_to_source()
            c.paint_with_alpha(0.45)
            c.restore()
        feed = ease(prog(t, B0 - 0.1, B0 + 0.5))
        fast = ease(prog(t, GAP + 0.4, RUSH + 0.2))
        sc.stream(c, t, 760, 1215, n=34, seed=5, speed=1250, a=0.75 * fast)
        art.algae(c, 455, TY_, 105, t, "green", seed=7, w=2.2, bend=0.5)
        art.algae(c, 655, TY_, 90, t, "red", seed=8, w=2.2, bend=0.5)
        art.barnacle(c, st, 172, TY_ + 4, 268, t, feed, seed=1, flow=1)
        art.barnacle(c, st, 930, TY_ + 4, 252, t + 0.8, feed, seed=2, flow=1)
        sc.swirl(c, t, 548, TY_ - 60, 78, 34, a=ease(prog(t, SLOW - 0.5, SLOW + 0.1)), sp=-1.3)
        sc.specks(c, t, 150, 2, n=30, seed=13, a=0.5, y1=1300)
        pts = orzo.hold(545, TY_ - 2, 16, -0.8, t, 0)                     # Orzo at his true size beside a barnacle
        orzo.draw(c, st, pts, 1.1, face=False)
        c.restore()

        def inner(cc):
            LX, LY, LR = L_T
            gy = LY + 108
            ground_in(cc, LX, LY, LR, gy, 2)
            p = orzo.hold(LX - 128, gy + 2, 262, -0.75, t, 0, sp=0.8)
            orzo.draw_glue(cc, LX - 130, gy + 4, 9)
            ozo(cc, p, 262, t, look=(0.2, 0), happy=1.0)
        lens_on(c, t, L_T, cam.screen(549, TY_ - 8), inner, ease(prog(t, SLOW - 0.55, SLOW - 0.15)))
        label(c, "a barnacle is a cousin of crabs", CX, TOP, window(t, B0 + 0.25, GAP + 0.1, 0.25, 0.15), size=39)

    tl.add(s_barn, B0 - 0.05, S0 - 0.05, transition="cut")

    # ================================================================== T. skeleton shrimp
    N0, HOOK = q["count"].start, q["shrimp"].word("hooked")
    cam_s = keyed_cam([(S0 - 0.1, 1.0, 540, 1130), (HOOK - 0.3, 1.06, 520, 1150), (HOOK + 0.35, 1.26, 470, 1185), (N0, 1.31, 470, 1190)])

    def s_shrimp(c, t, ctx):
        cam = cam_s(t)
        c.save()
        cam.apply(c)
        paint(c, sc.town())
        art.barnacle(c, st, 1090, TY_ + 8, 300, t, 1.0, seed=3)
        gust = 0.5 + 0.5 * math.sin(t * 1.3)
        sc.stream(c, t, 760, 1300, n=14, seed=9, speed=900, a=0.45)
        art.algae(c, 772, TY_ - 6, 110, t, "red", seed=14, w=2.4, bend=0.4)
        c.save()
        c.push_group()
        art.shrimp(c, st, 766, TY_ - 52, 0.50, t * 0.9 + 2, lean=0.5 * gust)
        c.pop_group_to_source()
        c.paint_with_alpha(0.85)
        c.restore()
        art.algae(c, 285, TY_ + 8, 190, t, "red", seed=12, w=3.4, bend=0.4 + 0.2 * gust, n=34)
        art.shrimp(c, st, 270, TY_ - 76, 1.22, t, lean=gust, blink=blinking(t, 0.2, 2.7))
        art.algae(c, 275, TY_ + 14, 66, t, "green", seed=13, w=3.2, bend=0.35, n=20)
        c.restore()
        label(c, "seen on 47 of 52 turtles in one count", CX, TOP, window(t, S0 + 0.1, N0 - 0.1, 0.25, 0.1), size=39)

    tl.add(s_shrimp, S0 - 0.05, N0 - 0.05, transition="cut")

    # ================================================================== N. the scientists' night beach
    CLEAN, ANI = q["count"].word("cleaned"), q["count"].word("animals")
    A0 = q["avg"].start

    def crawl(c, t, x, y, s, go=1.0, **kw):
        """Hauling over the sand: the front flippers pull in turn, the body rocks and comes down again."""
        ph = t * 2.4
        kw.setdefault("look", (0.2, 0.3))
        turtle(c, t, x, y - 6 * s * abs(math.sin(ph)) * go, s, amp=0.30, stroke=ph, stroke2=ph + math.pi, flip=-0.12, sweep=0.42, roll=0.05 * go * math.sin(ph),
               pitch=0.03 * go * math.cos(ph * 2), hind=ph, neck=0.45, head_pitch=0.05 + 0.05 * math.sin(ph), tint=NIGHT, **kw)

    def s_beach(c, t, ctx):
        z = lerp(1.0, 1.08, ease(prog(t, N0, CLEAN)))
        c.save()
        c.translate(540, 1250)
        c.scale(z, z)
        c.translate(-540, -1250)
        paint(c, sc.beach())
        x, y = 440, 1250
        ellipse(c, x + 40, y + 98, 400, 32)
        c.set_source_rgba(0.06, 0.08, 0.16, 0.42)
        c.fill()
        turtle(c, t, x, y + 2 * math.sin(t * 1.5), 0.98, yaw=0.30, elev=0.26, amp=0.0, flip=-0.16, sweep=0.38, neck=0.4, head_pitch=0.04 * math.sin(t * 1.5), head_yaw=0.2 + 0.15 * math.sin(t * 0.8), tint=NIGHT, look=(0.3, 0.0))
        g = cairo.RadialGradient(470, 1230, 40, 470, 1230, 430)           # the scientists' red lamp: red light bothers turtles least
        g.add_color_stop_rgba(0, 0.95, 0.25, 0.15, 0.26)
        g.add_color_stop_rgba(0.6, 0.95, 0.25, 0.15, 0.12)
        g.add_color_stop_rgba(1, 0.95, 0.22, 0.14, 0.0)
        c.set_source(g)
        c.paint()
        c.restore()

    tl.add(s_beach, N0 - 0.05, CLEAN - 0.12, transition="cut")

    T_POSE = dict(yaw=-math.pi / 2 + 0.10, elev=1.42, amp=0.0, flip=-0.1, sweep=0.1, splay=0.3, neck=0.35)

    def s_clean(c, t, ctx):
        k = ease(prog(t, CLEAN - 0.05, ANI + 0.35))
        z = lerp(1.0, 1.06, prog(t, CLEAN, A0))
        c.save()
        c.translate(540, 1050)
        c.scale(z, z)
        c.translate(-540, -1050)
        paint(c, sc.beach_top())
        x, y, s = 540, 1140, 0.92
        ellipse(c, x + 10, y + 14, 232, 300)
        c.set_source_rgba(0.06, 0.08, 0.16, 0.35)
        c.fill()
        turtle(c, t, x, y, s, wiped=k, head_yaw=0.12 * math.sin(t * 0.9), tint=(0.10, 0.16, 0.34, 0.20), **T_POSE)
        # the sponge goes side to side, working from the tail to the neck
        px = -52 + 104 * k
        sw = math.sin(t * 7.5)
        wide = 27 * math.sqrt(max(0.05, 1 - ((px + 4) / 56) ** 2))
        hx, hy = coral.shell_pt(clamp(px + 2, -44, 42), wide * sw, x, y, s, **T_POSE)
        g = cairo.RadialGradient(x, y, 60, x, y, 620)
        g.add_color_stop_rgba(0, 0.95, 0.25, 0.15, 0.24)
        g.add_color_stop_rgba(1, 0.95, 0.25, 0.15, 0.0)
        c.set_source(g)
        c.paint()
        r = rng(31)
        for i in range(16):                                               # wet crumbs come away ahead of the sponge
            u = (t * 1.6 + i / 16) % 1
            a = r.uniform(0, TAU)
            c.arc(hx + math.cos(a) * 80 * u, hy - 20 + math.sin(a) * 50 * u, 6 * (1 - u) + 1.5, 0, TAU)
            c.set_source_rgba(*hexc(("#e6dac4", "#8f9a55", "#a0695a")[i % 3])[:3], 1 - u)
            c.fill()
        art.wiping_hand(c, st, hx, hy, 0.16 * sw, 0.86, (hx * 0.35 + 470, 2250))
        c.restore()
        label(c, "after this, each turtle went back to the sea", CX, TOP, window(t, CLEAN + 0.25, A0 - 0.1, 0.3, 0.1), size=39)

    tl.add(s_clean, CLEAN - 0.12, A0 - 0.05, transition="cut")

    # ================================================================== D. the number, as dots: one dot = ten animals
    AV, R0, THOU = q["avg"].word("thirty-four"), q["record"].start, q["record"].word("thousand")
    K0 = q["back"].start
    D_POSE = dict(yaw=-math.pi / 2, elev=1.5, amp=0.0, flip=0.0, neck=0.4)
    DXY = (540, 1172, 0.96)

    def _dots():
        """Every tenth animal gets one dot, spread evenly over the shell. Fixed order, so the crowd only ever grows."""
        r = rng(146190)
        pts, grid, d = [], {}, 4.45
        tries = 0
        while len(pts) < RECORD // 10 and tries < 900000:
            tries += 1
            px, py = r.uniform(-50, 48), r.uniform(-39, 39)
            if coral._rho(px, py) > 0.965:
                continue
            x, y = px * 6, py * 6
            key = (int(x // d), int(y // d))
            if any(math.hypot(x - a, y - b) < d * max(0.35, 1 - tries / 120000) for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b in grid.get((key[0] + i, key[1] + j), ())):
                continue
            grid.setdefault(key, []).append((x, y))
            pts.append((px, py))
        return pts

    DOTS = {}

    def dots_on(c, n):
        if "p" not in DOTS:
            import numpy as np
            raw = _dots()
            order = rng(5).sample(range(len(raw)), len(raw))
            a = np.array([raw[i] for i in order])
            P, _ = coral._lift(a[:, 0], a[:, 1], 0.6)
            X, Y, _d = coral.Pose(*DXY, **D_POSE).view(P)
            DOTS["p"] = list(zip(X.tolist(), Y.tolist()))
        for i, (x, y) in enumerate(DOTS["p"][:n]):
            c.new_sub_path()
            c.arc(x, y, 1.9 if i % 3 else 2.3, 0, TAU)
        c.set_source_rgba(1.0, 0.93, 0.66, 0.97)
        c.fill()

    def s_count(c, t, ctx):
        n_av = ease(prog(t, A0 - 0.1, AV + 0.75)) * AVERAGE
        n = n_av + (RECORD - AVERAGE) * ease(prog(t, R0 + 0.25, THOU + 0.15))
        c.save()
        z = lerp(1.0, 1.05, ease(prog(t, A0, K0)))
        c.translate(540, 1175)
        c.scale(z, z)
        c.translate(-540, -1175)
        paint(c, sc.dark_water())
        sc.specks(c, t, 0, 60, n=50, seed=21, a=0.35)
        bob = 5 * math.sin(t * 0.9)
        c.translate(0, bob)
        turtle(c, t, *DXY, sweep=0.10 * math.sin(t * 1.1), head_yaw=0.14 * math.sin(t * 0.8), city=0.0, algae=0.0, tint=(0.06, 0.12, 0.25, 0.42), **D_POSE)
        dots_on(c, int(n // 10))
        c.restore()
        label(c, "1 dot = 10 animals", CX, 468, window(t, A0 + 0.05, K0 - 0.1, 0.25, 0.1), size=39)
        a = window(t, A0 + 0.05, K0 - 0.1, 0.2, 0.1)
        big = ease(prog(t, THOU - 0.1, THOU + 0.3))
        txt = f"{int(round(n)):,}"
        for dx, dy, al in ((0, 5, 0.5), (0, 2, 0.5)):
            tx.center(c, txt, CX + dx, 610 + dy, 92 + 20 * big, (0.03, 0.08, 0.16), a * al, bold=True)
        tx.center(c, txt, CX, 610, 92 + 20 * big, (1.0, 0.93, 0.70), a, bold=True)
        sparkles(c, CX, 580, t, THOU, r=300, n=12, r0=0.6)

    tl.add(s_count, A0 - 0.05, K0 - 0.05, transition="cut")

    # ================================================================== O / N. a night at sea with a clean shell, then the beach again
    M0, MOVE, M1 = q["moved"].start, q["moved"].word("Hundreds"), q["harm"].start
    ONE = q["back"].word("one")
    BACKP = dict(yaw=1.02, elev=0.34)
    L_B = (540, 806, 200)

    def s_day(c, t, ctx):
        """Back in the sea after the cleaning: a few small lives come down on the bare shell."""
        c.save()
        z = lerp(1.0, 1.06, prog(t, K0 - 0.1, ONE))
        c.translate(540, 1050)
        c.scale(z, z)
        c.translate(-540, -1050)
        paint(c, sc.open_sea())
        c.set_source_rgba(0.03, 0.07, 0.20, 0.52)
        c.paint()
        sc.rays(c, t, 0.06)
        sc.specks(c, t, -110, 4, n=50, seed=41, a=0.5)
        ph = 4.6 + t * PH
        pose = dict(yaw=0.34, elev=0.40, roll=0.03 * math.sin(ph), pitch=0.03 * math.sin(ph), stroke=ph, head_yaw=0.15)
        x, y, s = lerp(430, 470, prog(t, K0 - 0.1, ONE)), 1050 + swim_bob(ph, 1.0, 7), 1.0
        turtle(c, t, x, y, s, city=0.0, algae=0.0, tint=NIGHT, look=(0.2, 0.0), **pose)
        for j in range(26):
            r = rng(1300 + j)
            ex, ey = coral.shell_pt(r.uniform(-40, 32), r.uniform(-14, 30), x, y, s, **pose)
            t1 = K0 - 0.5 + 1.75 * (j + 0.5) / 26
            k = prog(t, t1 - 1.3, t1)
            if k <= 0:
                continue
            xx, yy = ex + (1 - k) * r.uniform(60, 260), ey - (1 - k) * r.uniform(120, 260)
            for q_, al in ((8, 0.22), (3.6, 1.0)):
                c.arc(xx, yy, q_, 0, TAU)
                c.set_source_rgba(*hexc(("#fff6d4", "#ffe9b0", "#ffe0c4")[j % 3])[:3], min(1, k * 3) * al)
                c.fill()
        c.restore()
        label(c, "her shell was cleaned the night before", CX, TOP, window(t, K0 + 0.1, MOVE, 0.25, 0.1), size=39)     # runs on into the next shot

    tl.add(s_day, K0 - 0.05, ONE - 0.06, transition="cut")

    def back_at(t):
        """She has come out of the foam and hauls herself up the sand, towards us."""
        k = prog(t, ONE - 0.1, M1)
        return lerp(436, 505, k), lerp(1140, 1216, k), lerp(0.94, 1.02, k)

    def s_back(c, t, ctx):
        z = lerp(1.0, 1.08, ease(prog(t, M0 - 0.3, M1)))
        c.save()
        c.translate(540, 1250)
        c.scale(z, z)
        c.translate(-540, -1250)
        paint(c, sc.beach())
        x, y, s = back_at(t)
        bx, by = x - 70 * s, y + 78 * s                                   # where the track leaves her
        r = rng(8)
        c.move_to(218, sc.BEACH + 12)                                     # wet, flattened sand from the water's edge up to her
        c.curve_to(250, 1080, bx - 130, by - 70, bx - 110, by + 10)
        c.line_to(bx + 120, by + 10)
        c.curve_to(bx + 60, by - 90, 400, 1070, 352, sc.BEACH + 12)
        c.close_path()
        c.set_source_rgba(0.20, 0.24, 0.36, 0.15)
        c.fill()
        for i in range(12):                                               # a comma on each side for every pull of the flippers
            u = i / 11
            cx_, cy_ = lerp(285, bx, u ** 1.2), lerp(sc.BEACH + 26, by, u)
            w = lerp(70, 128, u)
            for sg in (-1, 1):
                ellipse(c, cx_ + sg * w, cy_ + (6 if sg > 0 else 0) + r.uniform(-3, 3), lerp(11, 22, u), lerp(4, 8, u), 0.45 * sg)
                c.set_source_rgba(0.17, 0.20, 0.31, 0.50)
                c.fill()
        ellipse(c, x + 20, y + 100 * s, 290 * s, 32)
        c.set_source_rgba(0.06, 0.08, 0.16, 0.42)
        c.fill()
        crawl(c, t, x, y, s, city=0.0, algae=0.0, **BACKP)
        c.restore()
        hx, hy = coral.shell_pt(-4, 6, x, y, s, **BACKP)
        tgt = 540 + (hx - 540) * z, 1250 + (hy - 1250) * z

        def inner(cc):                                                    # they are already there, in the film of water on her shell
            LX, LY, LR = L_B
            gy = LY - 78
            ground_in(cc, LX, LY, LR, gy, 3, green=0.0, night=True)
            for i, (dx, dy, L, an) in enumerate(((-72, -14, 150, 0.10), (84, 34, 150, 3.0), (-60, 96, 160, -0.08), (62, 128, 130, 0.12), (50, -44, 120, 0.06))):
                ellipse(cc, LX + dx, LY + dy + 8, L * 0.56, 13)
                cc.set_source_rgba(0.75, 0.87, 1.0, 0.20)
                cc.fill()
                art.worm(cc, st, LX + dx, LY + dy, L, t, an, seed=i, sp=6)
            for i, (dx, dy, an) in enumerate(((-140, 40, 0.2), (2, 62, -0.2), (140, 88, 2.9), (-20, 148, 0.1))):
                hop = 9 * max(0, math.sin(t * 2.3 + i * 2)) ** 3
                art.copepod(cc, st, LX + dx + math.cos(an) * hop, LY + dy, 0.82, an, t + i)
            cc.set_source_rgba(0.10, 0.16, 0.34, 0.22)
            cc.paint()
        lens_on(c, t, L_B, tgt, inner, ease(prog(t, MOVE - 0.30, MOVE)))
        label(c, "her shell was cleaned the night before", CX, TOP, window(t, K0 + 0.1, MOVE - 0.05, 0.25, 0.1), size=39)
        label(c, "353 of them", CX, TOP, window(t, MOVE + 0.25, M1 - 0.1, 0.25, 0.1), size=48)

    tl.add(s_back, ONE - 0.06, M1 - 0.05, transition="cut")

    # ================================================================== W. harm
    TOO, E0 = q["harm"].word("Too"), q["sea"].start

    L_Q = (540, 1245, 205)

    def s_breathe(c, t, ctx):
        k = prog(t, M1 - 0.1, TOO)
        z = lerp(1.0, 1.08, ease(k))
        c.save()
        c.translate(600, 900)
        c.scale(z, z)
        c.translate(-600, -900)
        paint(c, sc.surface())
        ph = t * 1.5
        rise = ease(prog(t, M1 - 0.5, M1 + 0.6))
        pose = dict(yaw=0.24, elev=0.06, pitch=0.20 + 0.03 * math.sin(ph), amp=0.55, stroke=ph, head_pitch=0.24 * rise, neck=0.75, head_yaw=0.15)
        x, y = lerp(395, 430, k), lerp(985, 884, rise) + 8 * math.sin(t * 1.6)
        sc.specks(c, t, -30, 0, n=40, seed=23, y0=sc.SURF + 60)
        turtle(c, t, x, y, 1.0, light=t, look=(0.2, -0.2), happy=0.9, mouth=0.22 * window(t, M1 + 0.5, M1 + 1.2, 0.2, 0.3), **pose)
        sc.surface_front(c, t)
        nx, _ = coral.beak_pt(x, y, 1.0, **pose)
        for j in range(3):                                                # rings where she breaks the surface
            u = (t * 0.5 + j / 3) % 1
            ellipse(c, nx - 90, sc.wave_y(nx - 90, t) + 4, 90 + 210 * u, 8 + 16 * u)
            c.set_source_rgba(1, 1, 1, 0.7 * (1 - u))
            c.set_line_width(4)
            c.stroke()
        c.restore()
        hx, hy = coral.shell_pt(-12, 22, x, y, 1.0, **pose)

        def inner(cc):                                                    # the tiny ones, at home while she breathes
            LX, LY, LR = L_Q
            gy = LY - 20
            ground_in(cc, LX, LY, LR, gy, 2)
            art.copepod(cc, st, LX + 82 + 10 * max(0, math.sin(t * 2.6)) ** 3, gy + 92, 0.9, 0.1, t)
            art.worm(cc, st, LX + 62, gy + 32, 130, t, 3.0, seed=2, sp=7)
            p = orzo.hold(LX - 122, gy + 88, 270, -0.75, t, 0, sp=1.0)
            orzo.draw_glue(cc, LX - 124, gy + 90, 9)
            ozo(cc, p, 270, t, look=(0.2, -0.1), happy=1.0)
        lens_on(c, t, L_Q, (600 + (hx - 600) * z, 900 + (hy - 900) * z), inner, ease(prog(t, M1 - 0.02, M1 + 0.35)))
        label(c, "most would fit on the head of a pin", CX, TOP, window(t, M1 + 0.2, TOO - 0.1, 0.3, 0.1), size=39)

    tl.add(s_breathe, M1 - 0.05, TOO - 0.08, transition="cut")

    def s_heavy(c, t, ctx):
        k = prog(t, TOO - 0.1, E0)
        c.save()
        z = lerp(1.0, 1.05, ease(k))
        c.translate(540, 1000)
        c.scale(z, z)
        c.translate(-540, -1000)
        paint(c, sc.open_sea())
        c.set_source_rgba(0.06, 0.20, 0.32, 0.22)
        c.paint()
        sc.rays(c, t, 0.07)
        sc.specks(c, t, -35, 5, n=50, seed=25)
        ph = 0.9 + t * 1.25
        turtle(c, t, 384, 1010 + swim_bob(ph, 1.0, 6) + 10 * k, 1.06, city=2, yaw=0.36, elev=0.44, pitch=-0.05, amp=0.55, stroke=ph, head_pitch=-0.22 + 0.04 * math.sin(ph),
               happy=0.0, look=(0.1, 0.3), blink=max(lid(t), 0.34), tint=(0.35, 0.48, 0.50, 0.14))
        c.restore()
        label(c, "they can damage a shell and slow a swimmer", CX, TOP, window(t, TOO + 0.05, E0 - 0.05, 0.25, 0.1), size=39)

    tl.add(s_heavy, TOO - 0.08, E0 - 0.05, transition="cut")

    # ================================================================== O. the long way
    BUT, Y0 = q["sea"].word("But"), q["why"].start

    def s_alone(c, t, ctx):
        c.save()
        z = lerp(1.30, 1.0, ease(prog(t, E0 - 0.1, BUT)))                 # pulling away: so much water
        c.translate(540, 1000)
        c.scale(z, z)
        c.translate(-540, -1000)
        paint(c, sc.open_sea())
        sc.rays(c, t, 0.10)
        sc.specks(c, t, 20, 12, n=60, seed=27, a=0.6)
        x, y = drift(t, 540, 1010, 14, 10, 1.2)
        ozo(c, orzo.wave(x, y, 520, -0.10 + 0.10 * math.sin(t * 1.1), t * 10.5, amp=0.095, waves=1.3), 520, t, look=(0.3, -0.1), happy=0.2)
        c.restore()

    tl.add(s_alone, E0 - 0.05, BUT - 0.06, transition="cut")

    def tour(t):
        """She comes round from the left and swims past the viewer, leaning into the turn."""
        k = ease(prog(t, BUT - 0.4, Y0 + 0.3))
        ph = 7.1 + t * PH
        return dict(yaw=lerp(1.18, 0.16, k), elev=lerp(0.16, 0.30, k), roll=0.20 * math.sin(math.pi * k), pitch=0.03 * math.sin(ph), stroke=ph,
                    head_yaw=lerp(-0.30, 0.10, k)), lerp(470, 440, k), lerp(900, 1010, k) + swim_bob(ph, 1), lerp(0.66, 1.10, k)

    def s_tour(c, t, ctx):
        paint(c, sc.open_sea())
        sc.rays(c, t, 0.13)
        sc.specks(c, t, -120, 4, n=60, seed=29)
        pose, x, y, s = tour(t)
        turtle(c, t, x, y, s, light=t, look=(0.15, 0.0), happy=0.9, **pose)
        sc.specks(c, t, -260, 6, n=16, seed=30, a=0.55, r0=(3, 6))
        label(c, "between feeding grounds and nesting beaches", CX, TOP, window(t, BUT + 0.5, Y0 - 0.1, 0.3, 0.1), size=39)

    tl.add(s_tour, BUT - 0.06, Y0 - 0.05, transition="cut")

    # ================================================================== card: the same animals on far shores
    SAME, FAR, F0 = q["why"].word("same"), q["why"].word("far"), q["end"].start

    def shore(c, flip):
        """One coast on the paper map: water, wet line, sand, a few palms' worth of green."""
        c.save()
        if flip:
            c.translate(1080, 0)
            c.scale(-1, 1)
        for d, col, a in ((46, "#8cc7d0", 0.55), (22, "#d8ecdf", 0.9), (0, "#ecd9a6", 1.0), (-62, "#a9bd74", 1.0)):
            c.move_to(-20, 560)
            c.curve_to(150 + d, 580, 250 + d, 700, 218 + d, 840)
            c.curve_to(196 + d, 940, 300 + d, 1010, 236 + d, 1120)
            c.curve_to(190 + d, 1210, 120 + d, 1250, -20, 1270)
            c.close_path()
            c.set_source_rgba(*hexc(col)[:3], a)
            c.fill()
        c.restore()

    def s_card(c, t, ctx):
        card(c)
        c.save()
        z = lerp(0.95, 1.07, ease(prog(t, Y0 - 0.4, F0 + 0.3)))
        c.translate(540, 800)
        c.scale(z, z)
        c.translate(-540, -800)
        rounded_rect(c, 70, 470, 940, 820, 60)
        c.clip()
        g = cairo.LinearGradient(0, 470, 0, 1290)
        g.add_color_stop_rgba(0, *hexc("#9fd3da"))
        g.add_color_stop_rgba(1, *hexc("#5fa9bf"))
        c.set_source(g)
        c.paint()
        for i in range(26):                                               # little waves
            r = rng(70 + i)
            x, y = r.uniform(120, 960), r.uniform(500, 1260) + 4 * math.sin(t * 1.4 + i)
            c.move_to(x - 26, y)
            c.curve_to(x - 14, y - 10, x - 8, y - 10, x, y)
            c.curve_to(x + 8, y - 10, x + 14, y - 10, x + 26, y)
            c.set_source_rgba(1, 1, 1, 0.45)
            c.set_line_width(4)
            c.stroke()
        shore(c, False)
        shore(c, True)
        k = ease(prog(t, Y0 - 0.5, F0 + 0.2))

        def way(u):
            return lerp(235, 845, u), 1080 - 130 * math.sin(math.pi * u) + 26 * math.sin(u * 9)
        for i in range(34):
            u = i / 33
            c.arc(*way(u), 5.5, 0, TAU)
            c.set_source_rgba(1, 0.98, 0.9, 0.9 if u < k else 0.30)
            c.fill()
        u = lerp(0.15, 0.80, k)
        (x0, y0), (x1, y1) = way(u - 0.02), way(u + 0.02)
        turtle(c, t, *way(u), 0.36, yaw=math.atan2(y1 - y0, x1 - x0), elev=1.35, stroke=t * 4.5, roll=0.0)
        c.restore()
        for i, (x, t0) in enumerate(((310, SAME - 0.3), (770, FAR - 0.35))):
            a = ease(prog(t, t0, t0 + 0.35))

            def inner(cc, x=x, i=i):
                cc.set_source_rgba(*hexc("#e9d8a8"))
                cc.paint()
                for j in range(15):                                       # sand grains
                    r = rng(300 + j + i * 40)
                    ellipse(cc, x + r.uniform(-150, 150), 655 + r.uniform(-150, 150), r.uniform(18, 30), r.uniform(14, 22), r.uniform(0, 3))
                    cc.set_source_rgba(*hexc(("#f7ecca", "#d3b67e", "#c79d66")[j % 3])[:3], 1)
                    cc.fill_preserve()
                    cc.set_source_rgba(0.42, 0.30, 0.16, 0.6)
                    cc.set_line_width(2.4)
                    cc.stroke()
                xx, yy = drift(t + i * 2, x, 655, 6, 5, 1.2)
                ozo(cc, orzo.wave(xx, yy, 215, 0.05 if i == 0 else math.pi - 0.05, t * 6 + i * 2), 215, t + i * 1.3, flip=i == 1, happy=1.0)
            lens(c, x, 655, 138, inner, a, t)
        label(c, "drifting algae and currents may carry them too", CX, 365, window(t, Y0 + 0.2, F0 - 0.05, 0.3, 0.1), size=36)
        c.restore()

    tl.add(s_card, Y0 - 0.05, F0 - 0.05, transition="cut")

    # ================================================================== O. the city goes too
    CITY = q["end"].word("city")
    Y1 = q["end"].end + 1.5
    L_E = (540, 850, 205)

    def s_end(c, t, ctx):
        k = prog(t, F0 - 0.1, Y1)
        ph = 5.9 + t * PH
        paint(c, sc.open_sea())
        sc.rays(c, t, 0.14)
        sc.specks(c, t, -120, 4, n=60, seed=33)
        pose = dict(yaw=0.30, elev=0.34, roll=0.05 * math.sin(ph * 0.5), pitch=0.04 + 0.02 * math.sin(ph), stroke=ph, head_yaw=0.18, head_pitch=0.05)
        x, y, s = lerp(400, 470, k), 1225 - 10 * k + swim_bob(ph, 1.0, 7), 0.98
        turtle(c, t, x, y, s, light=t, look=(0.2, -0.1), happy=1.0, **pose)

        def inner(cc):
            LX, LY, LR = L_E
            gy = LY + 108
            ground_in(cc, LX, LY, LR, gy, 2)
            art.algae(cc, LX + 150, gy + 8, 200, t, "red", seed=2, bend=-0.3)
            art.copepod(cc, st, LX - 92 + 10 * max(0, math.sin(t * 2.6)) ** 3, gy + 52, 0.85, 0.1, t)
            p = orzo.hold(LX - 118, gy + 2, 262, -0.85, t, 0, sp=1.1)
            orzo.draw_glue(cc, LX - 120, gy + 4, 9)
            ozo(cc, p, 262, t, look=(0.2, -0.1), happy=1.0)
        lens_on(c, t, L_E, coral.shell_pt(*coral.CITY_SPOT, x, y, s, **pose), inner, ease(prog(t, CITY - 0.4, CITY + 0.05)))
        sc.specks(c, t, -260, 6, n=16, seed=34, a=0.5, r0=(3, 6))

    tl.add(s_end, F0 - 0.05, Y1 + 0.02, transition="cut")

    # ================================================================== end card
    def s_plate(c, t, ctx):
        card(c)
        ta = ease(prog(t, Y1 + 0.1, Y1 + 0.5))
        ph = t * PH
        turtle(c, t, 490, 446 + swim_bob(ph, 0.8), 0.80, amp=0.62, yaw=0.34, elev=0.30, stroke=ph, head_yaw=0.2, happy=1.0)
        sub = hexc("#8a5a3a")
        tx.center(c, "Caretta caretta", CX, 775, 58, INK, alpha=ta, italic=True)
        tx.center(c, "loggerhead sea turtle", CX, 825, 36, sub, alpha=ta * 0.9, italic=True)
        xx, yy = drift(t, CX, 905, 8, 4, 1.1)
        ozo(c, orzo.wave(xx, yy, 330, 0, t * 5), 330, t, happy=1.0)
        tx.center(c, "Chromadora", CX, 1010, 58, INK, alpha=ta, italic=True)
        tx.center(c, "tiny sea roundworms found on their shells", CX, 1060, 36, sub, alpha=ta * 0.9, italic=True)
        brand_plate(c, CX, 1200, ease(prog(t, Y1 + 0.2, Y1 + 0.7)))
        c.restore()

    tl.add(s_plate, Y1, DUR + 0.1, transition="cut")

    # ================================================================== audio
    moods = [(0.0, "wonder"), (C0, "playful"), (D0, "curious"), (O0, "cozy"), (G0, "playful"), (B0, "wonder"), (S0, "playful"), (N0, "quiet"),
             (A0, "curious"), (R0, "wonder"), (K0, "mystery"), (M1, "quiet"), (E0, "cozy"), (BUT, "wonder"), (Y0, "curious"), (F0, "finale")]
    make_audio = episode_audio(DUR, Q, SCRIPT, SFX, track, moods)
    return tl, ctx, make_audio, Q


LOOK = ["teaser", "most", "hook", "Coral", "sea", "reach", "crush", "digs", "swirl", "land", "stay", "Orzo", "mm", "glue", "hold", "barn", "gap", "slow", "shrimp",
        "hooked", "florida", "clean", "cleaned", "avg", "record", "back", "moved", "harm", "too", "alone", "but", "thousands", "why", "shores", "end", "endcard"]


def look_times(Q):
    q = Q
    return dict(zip(LOOK, [
        0.0, q["hook"].word("Most") + 0.2, q["hook"].end, q["coral"].word("Coral") + 0.4, q["coral"].word("turtle"), q["coral"].word("crush") - 0.15, q["coral"].word("crush") + 0.3,
        q["dig"].word("digs") + 0.5, q["dig"].end, q["land"].word("shell"), q["land"].end + 0.4, q["orzo"].word("Orzo") + 0.6, q["orzo"].end, q["glue"].word("Glue") + 0.4, q["glue"].end,
        q["barn"].word("buildings"), q["barn"].word("rushing"), q["barn"].end, q["shrimp"].word("Skeleton") + 0.3, q["shrimp"].end, q["count"].word("Florida"),
        q["count"].word("cleaned") + 0.6, q["count"].end, q["avg"].end, q["record"].end + 0.2, q["back"].end, q["moved"].end, q["harm"].word("unlikely"), q["harm"].end,
        q["sea"].word("swim") + 0.3, q["sea"].word("But") + 0.3, q["sea"].end, q["why"].word("same"), q["why"].end, q["end"].end, q["end"].end + 4.5]))


def key_times(Q):
    return list(look_times(Q).values())


def main():
    """`python -m episodes.<pkg>.episode stills|look|render|captions|check` — same as `python -m engine.ep <cmd> <ep>`."""
    from engine.ep import episode_main
    episode_main(__file__)


if __name__ == "__main__":
    main()
