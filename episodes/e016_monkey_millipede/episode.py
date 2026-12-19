"""Episode 016 — Coconut, Licorice and Poppy: a capuchin monkey, the millipede he rubs on, and the mosquitoes.

Settings:
  T  the tree: one branch, sunny / in the rain / at dusk (scenery.forest + scenery.branch). Coconut is 40 cm long
     (head and body), Licorice 10 cm: in these shots she is drawn at her true size beside him (LW).
  B  the broad top of the branch at millipede scale (scenery.branch_top)
  L  a lab bench: two small chambers over warm blood (Weldon et al. 2003); other mosquitoes, never Poppy
  Y  a card: the year
  G  the leaf litter (scenery.litter)
Scientific names are on the end card only.
Run:
    .venv/Scripts/python -m engine.ep look e016
"""
import math
import os

import cairo

from characters import coconut as mk
from characters import licorice as mp
from characters import peanut, poppy
from engine import backgrounds as bg
from engine import style as styles
from engine import text as tx
from engine.core import TAU, Palette, back_out, clamp, ease, ellipse, hexc, lerp, prog, rng, rounded_rect, window
from engine.kit import along, blinking, brand_plate, card, drift, episode_audio, keyed_cam, lens_on, paint
from engine.scene import Timeline, label, sparkles, tag
from engine.voice import narrate
from episodes.e016_monkey_millipede import art
from episodes.e016_monkey_millipede import scenery as sc
from episodes.e016_monkey_millipede.script import SCRIPT, SFX

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = "016-monkey-millipede-bug-spray"
INK = hexc("#3a2a1a")
CX = 540
TOP_Y = 530                                  # top labels (scene y)
LW = 9.0                                     # Licorice's thickness in Coconut's own units: 10 cm beside his 40 cm, drawn a little large to be seen
OTHER = Palette("#4b4650", "#8c8794", "#2e2a33", "#1d1a21")      # other mosquitoes: darker than Poppy
SITTAIL = [(-58, -44), (-120, -20), (-186, -40), (-214, -110), (-180, -170), (-140, -150)]   # tail lying on the ground, not hanging


def build(style_name):
    st = styles.get(style_name)
    TEASER = 0.7
    track, Q, caps, end = narrate(SCRIPT, os.path.join(HERE, "voice_cache"), t0=TEASER + 0.1)
    DUR = end + 4.5
    tl = Timeline(DUR, captions=caps)
    ctx = {"style": st, "vignette": bg.vignette(), "watermark": True, "fade_in": 0.0}
    q = Q

    # ================================================================== helpers
    def monkey(c, t, x, y, s, pose, flip=False, off=0.0, **kw):
        kw.setdefault("blink", blinking(t, 0.4 + off, 3.3))
        kw.setdefault("breathe", math.sin(t * 2.1 + off))
        kw.setdefault("sway", t * 1.3 + off)
        kw.setdefault("t", t)
        c.save()
        c.translate(x, y)
        c.scale(-1 if flip else 1, 1)
        mk.draw(c, st, 0, 0, s, pose, **kw)
        c.restore()

    def tail_sway(p, t, amp=7.0):
        """The hanging tail keeps moving a little, more towards the tip."""
        p = dict(p)
        p["tail"] = [(a + amp * (i / 5) ** 1.4 * math.sin(t * 1.5 - i * 0.55), b) for i, (a, b) in enumerate(p["tail"])]
        return p

    def laid(tube, hx, hy, ang, lim):
        """Licorice lying on the fur under the palm at (hx, hy), along the trunk (or the tail), following its curve.
        Returns her points (head first, the head towards `ang`) and how firmly she lies there (0 = the hand is off the fur, or turning)."""
        j = min(range(tube.n), key=lambda i: (tube.c[i][0] - hx) ** 2 + (tube.c[i][1] - hy) ** 2)
        (cx, cy), (tx, ty), w = tube.c[j], tube.t[j], tube.w[j]
        v = ((hx - cx) * ty - (hy - cy) * tx) / w
        whole = sum(math.hypot(q[0] - r_[0], q[1] - r_[1]) for q, r_ in zip(tube.c, tube.c[1:]))
        u, along = clamp(j / (tube.n - 1) + ((hx - cx) * tx + (hy - cy) * ty) / whole), tx * math.cos(ang) + ty * math.sin(ang)
        on, v = ease(clamp((1.75 - abs(v)) / 0.6)) * ease(clamp((abs(along) - 0.2) / 0.5)), clamp(v, -lim, lim)
        half, step = mp.LEN * LW / 2, 3.0

        def side(sg):
            out, uu, p, d = [], u, tube.at(u, v), 0.0
            while d < half:
                q = tube.at(uu + sg * 0.008, v)
                if not 0 < uu + sg * 0.008 < 1:              # past the end of the trunk: straight on
                    q = (p[0] + sg * p[2] * step, p[1] + sg * p[3] * step, p[2], p[3])
                d += math.hypot(q[0] - p[0], q[1] - p[1])
                uu, p = uu + sg * 0.008, q
                out.append(p[:2])
            return out
        pts = side(1)[::-1] + [tube.at(u, v)[:2]] + side(-1)
        return (pts if along >= 0 else pts[::-1]), on

    def in_hand(p, t, tail=0.0):
        """A carry callback: Licorice flat on the fur under his palm; between two places she is simply held along the hand.
        tail 0..1: she lies on the tail instead of the trunk."""
        hx, hy = mk.hand_tip(p, True, 30)
        a, L = p["ha_n"], mp.LEN * LW
        pts = [(hx + math.cos(a) * L * q + math.sin(a) * 5 * math.sin(q * 7 + t * 3), hy + math.sin(a) * L * q - math.cos(a) * 5 * math.sin(q * 7 + t * 3))
               for q in (0.5 - i / 79 for i in range(80))]
        for tube, lim, share in ((mk.Tube(p["spine"], p["w"], 60), 0.95, 1.0), (mk.tail_tube(p), 0.55, tail)):
            if share > 0:
                flat, on = laid(tube, hx, hy, a, lim)
                flat = [q[:2] for q in mp._resample(flat, 80)]
                pts = [(lerp(x0, x1, on * share), lerp(y0, y1, on * share)) for (x0, y0), (x1, y1) in zip(pts, flat)]
        return lambda cc: mp.draw(cc, st, pts, LW, phase=t * 9, still=0.4, ooze=0.8)

    def rub(t, keys, rate=8.5):
        """Rubbing as a chain of places: keys = [(t0, pose function[, seconds[, way]]), ...]. The hand needs `seconds` to get to the next place
        (way -1: in front of the chest and past the cheek, see mk.swing); the strokes pause while it travels."""
        hush = 1.0
        for (t0, f, *more) in keys[1:]:
            hush = min(hush, 1 - math.sin(math.pi * prog(t, t0, t0 + (more[0] if more else 0.5))) ** 0.6)
        k = math.sin(t * rate) * hush
        cur = keys[0][1](k)
        for (t0, f, *more) in keys[1:]:
            b = ease(prog(t, t0, t0 + (more[0] if more else 0.5)))
            if b > 0:
                cur = mk.swing(cur, f(k), b, more[1] if len(more) > 1 else 0)
        lean = 5 * math.sin(t * rate * 0.5)
        cur = dict(cur)
        cur["head"] = (cur["head"][0] + lean, cur["head"][1] + 2 * math.cos(t * rate))
        return tail_sway(cur, t, 12)

    def skeeter(c, t, x, y, s, off=0.0, body=None, flip=False, ang=0.0, **kw):
        kw.setdefault("phase", t * 3 + off)
        c.save()
        c.translate(x, y)
        c.scale(-1 if flip else 1, 1)
        poppy.draw(c, st, 0, 0, s, ang=ang, body=body, blink=blinking(t, off, 2.9), **kw)
        c.restore()

    def specks(c, t, x, y, n, a=1.0, near=90, far=230, s=0.085, seed=0):
        """Mosquitoes at (nearly) true size round (x, y): tiny bodies with beating wings, on looping paths."""
        r = rng(90 + seed)
        for i in range(n):
            o, w1, w2, R = r.uniform(0, TAU), r.uniform(1.2, 2.2), r.uniform(1.7, 2.9), r.uniform(near, far)
            px = x + R * math.cos(t * w1 + o) + 24 * math.sin(t * 5.1 + o * 3)
            py = y + R * 0.62 * math.sin(t * w2 + o * 2) + 18 * math.cos(t * 6.3 + o)
            d = -math.sin(t * w1 + o)
            c.save()
            c.translate(px, py)
            c.scale((1 if d > 0 else -1) * s * 10, s * 10)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            for k in (-1, 1):                                # wings as a blur
                ellipse(c, -2, -5, 9, 3.2, -0.9 * k + 0.5 * math.sin(t * 60 + i))
                c.set_source_rgba(0.95, 0.97, 1.0, 0.5 * a)
                c.fill()
            c.move_to(-13, 5)
            c.line_to(0, 0)
            c.set_source_rgba(0.14, 0.14, 0.19, a)
            c.set_line_width(4)
            c.stroke()
            c.arc(2, -1, 3.4, 0, TAU)
            c.fill()
            c.move_to(3, 0)
            c.line_to(11, 6)
            c.set_line_width(1.5)
            c.stroke()
            for k in (-6, -1, 4):
                c.move_to(0, 2)
                c.line_to(k - 4, 12)
            c.set_line_width(1.0)
            c.stroke()
            c.restore()

    # ================================================================== T. the hook: he rubs a millipede all over himself
    BY = 1400
    X0, MS = 470, 1.70
    C0 = q["coconut"].start - 0.05
    ALL, SPRAY = q["hook"].word("all"), q["spray"].start
    CUT1 = ALL - 0.04                                        # a cut to a wider picture: now he is busy with his lower back
    hook_a = [(0, mk.rub_chest), (0.80, mk.rub_shoulder, 0.66, -1)]
    hook_b = [(0, mk.rub_low), (SPRAY - 0.22, mk.rub_chest, 0.55)]
    cam_h1 = keyed_cam([(0.0, 1.58, 590, 915), (0.8, 1.58, 590, 915), (CUT1, 1.46, 560, 930)])
    cam_h2 = keyed_cam([(CUT1, 1.22, 500, 1030), (SPRAY, 1.10, 530, 1070), (C0, 1.02, 540, 1100)])

    def s_hook(c, t, ctx):
        first = t < CUT1
        cam = (cam_h1 if first else cam_h2)(t)
        p = rub(t, hook_a if first else hook_b, 8.5 if first else 7.5)
        wet = dict(chest=0.8 + 0.2 * prog(t, 0, 1), back=ease(prog(t, 1.3, 2.2)), low=ease(prog(t, CUT1 - 0.2, SPRAY - 0.4)))
        c.save()
        cam.apply(c)
        paint(c, sc.forest("clear"))
        monkey(c, t, X0, BY, MS, p, part="tail")
        sc.branch(c, BY)
        sc.sprig(c, 930, BY + 6, t, seed=3)
        specks(c, t, 560, 850, 5, window(t, SPRAY - 0.4, C0 + 0.4, 0.5, 0.2), 330, 440, seed=1)
        monkey(c, t, X0, BY, MS, p, part="body", yaw=0.45 + 0.35 * math.sin(t * 0.9), pitch=0.10 + 0.06 * math.sin(t * 2.1), roll=0.06 * math.sin(t * 4.2),
               eyes=0.94, carry=in_hand(p, t), look=(0.2 * math.sin(t), 0.2), wet=wet)
        c.restore()
        label(c, "This is not a snack", CX, 452, 1 - ease(prog(t, 1.9, 2.15)), size=60)

    tl.add(s_hook, 0.0, C0, trans_dur=0.3)

    # ================================================================== T. This is Coconut
    R0 = q["rain"].start - 0.05
    NAME = q["coconut"].word("Coconut")
    CAP = q["coconut"].word("capuchin")
    WS, BY2 = 1.32, 1330
    GO = C0 - 0.2
    STOP = NAME + 0.75
    RATE = 1.15                                              # steps per second
    XEND = 470

    def s_meet(c, t, ctx):
        ph = RATE * (min(t, STOP) - GO)                      # phase and x move together, so no foot ever slides
        x = XEND - mk.STRIDE * WS * RATE * (STOP - min(t, STOP))
        p = mk.walk(ph, 1 - ease(prog(t, STOP - 0.02, STOP + 0.35)))
        turn = ease(prog(t, STOP - 0.1, STOP + 0.45))
        sitk = ease(prog(t, CAP + 0.35, CAP + 1.0))
        if sitk > 0:
            p = mk.blend(p, mk.sit(), sitk)
        p = tail_sway(p, t, 6)
        x -= 40 * sitk
        cam = keyed_cam([(C0, 1.0, 540, 1130), (NAME, 1.0, 540, 1130), (R0, 1.16, 560, 1060)])(t)
        c.save()
        cam.apply(c)
        paint(c, sc.forest("clear"))
        hang = sitk > 0.5
        if hang:
            monkey(c, t, x, BY2, WS, p, part="tail")
        sc.branch(c, BY2)
        sc.sprig(c, 120, BY2 + 4, t, flip=-1, seed=5)
        kw = dict(yaw=lerp(0.95 + 0.06 * math.sin(t * 3), 0.22, turn), pitch=0.06 * math.sin(t * 2.6) * (1 - turn), roll=0.10 * turn * math.sin(t * 1.7), smile=0.5)
        monkey(c, t, x, BY2, WS, p, part="body" if hang else "all", **kw)
        hx, hy = cam.screen(*mk.head_world(x, BY2, WS, p))
        c.restore()
        tag(c, "Coconut", clamp(hx, 220, 860), hy - 128, window(t, NAME - 0.1, R0, 0.25, 0.1))
        label(c, "wedge-capped capuchin, Venezuela", CX, TOP_Y - 60, window(t, NAME + 0.55, R0, 0.3, 0.05), size=36)

    tl.add(s_meet, C0, R0, transition="cut")

    # ================================================================== T. the rainy season, the flood, the mosquitoes, and Poppy
    P0, L0 = q["poppy"].start - 0.05, q["licorice"].start - 0.05
    FLOOD, MOSQ = q["rain"].word("floods"), q["rain"].word("mosquitoes")
    BITE = q["rain"].word("bite")
    BY3, RS, XR = 1250, 1.30, 585
    cam_r = keyed_cam([(R0, 1.0, 540, 1130), (FLOOD, 1.0, 540, 1130), (MOSQ + 0.2, 1.08, 580, 1080), (P0, 1.10, 560, 1060), (L0, 1.14, 560, 1040)])

    def rain_pose(t):
        p = mk.sit()
        scr = window(t, BITE - 0.15, P0 + 0.5, 0.25, 0.4)    # he scratches at the bites
        if scr > 0:
            p = mk.blend(p, mk.rub_chest(math.sin(t * 17)), scr)
        duck = window(t, R0, FLOOD, 0.4, 0.5)
        p = dict(p)
        p["head"] = (p["head"][0] - 4 * duck, p["head"][1] + 14 * duck)
        return tail_sway(p, t, 9)

    def s_rain(c, t, ctx):
        cam = cam_r(t)
        wet = ease(prog(t, R0 - 0.3, R0 + 0.8))
        p = rain_pose(t)
        c.save()
        cam.apply(c)
        paint(c, sc.forest("rain"))
        sc.flood(c, t, lerp(1990, 1500, ease(prog(t, FLOOD - 0.9, FLOOD + 0.7))), 1.0)
        monkey(c, t, XR, BY3, RS, p, part="tail")
        sc.branch(c, BY3)
        sc.sprig(c, 900, BY3 + 4, t, seed=3)
        twitch = window(t, BITE, P0 + 2.2, 0.2, 0.3)
        hd = mk.head_world(XR, BY3, RS, p)
        monkey(c, t, XR, BY3, RS, p, part="body", yaw=0.62 + 0.45 * twitch * math.sin(t * 3.1), pitch=0.16 * (1 - twitch), roll=0.10 * twitch * math.sin(t * 5.3),
               eyes=lerp(0.88, 1.0, twitch), look=(0.8 * math.sin(t * 3.1) * twitch, -0.5 * twitch), ear=twitch * math.sin(t * 19), smile=0.4 - 0.5 * twitch)
        specks(c, t, hd[0] - 40, hd[1] + 70, 11, ease(prog(t, MOSQ - 0.5, MOSQ + 0.4)), 90, 300, seed=4)
        sc.rain(c, t, 0.85 * wet)
        c.restore()
        label(c, "May to October", CX, TOP_Y - 60, window(t, R0 + 0.1, MOSQ + 0.3, 0.3, 0.25), size=40)
        # ---- the glass: Poppy, one of them, up close
        la = window(t, P0 + 0.02, L0 + 0.2, 0.35, 0.05)
        if la > 0:
            LX, LY, LR = 290, 770, 205
            px, py = drift(t * 2.2, LX + 20, LY - 8, 12, 10, 1.3)
            tip = cam.screen(hd[0] - 150, hd[1] + 60 + 8 * math.sin(t * 5))

            def inner(cc):
                cc.set_source_rgba(*hexc("#dfe9e4"))
                cc.paint()
                skeeter(cc, t, px, py, 0.96, 0.5, fly=1.0, ang=0.10 * math.sin(t * 2.4) - 0.05, happy=0.5)
            lens_on(c, t, (LX, LY, LR), tip, inner, la)
            tag(c, "Poppy", LX, LY - LR + 34, window(t, q["poppy"].word("Poppy") - 0.1, L0 + 0.2, 0.25, 0.05), pointer=False)
            label(c, "only females bite", LX, LY + LR + 12, window(t, q["poppy"].word("Poppy") + 0.1, L0 + 0.2, 0.25, 0.05), size=36)

    tl.add(s_rain, R0, L0, transition="cut")

    # ================================================================== B. This is Licorice
    O0, T0, K0 = q["ooze"].start - 0.05, q["taste"].start - 0.05, q["pick"].start - 0.05
    LIC, MIL = q["licorice"].word("Licorice"), q["licorice"].word("millipede")
    GRAB, CURL, LIQ = q["ooze"].word("grabs"), q["ooze"].word("curls"), q["ooze"].word("liquid")
    OOZ = q["ooze"].word("oozes")
    BW = 56
    GYB = 1290                                               # where she lies on the branch top

    def lic_path(t):
        k = ease(prog(t, CURL - 0.32, CURL + 1.00))          # slow enough to see the head roll in along the still body
        x = lerp(250, 400, prog(t, L0 - 0.2, GRAB)) + 125 * ease(clamp((k - 0.35) / 0.65))
        tug = 6 * math.sin(t * 40) * window(t, GRAB, CURL + 0.1, 0.05, 0.2)
        flat = lerp(1.0, 0.66, k)                            # lying on her side, seen from low down
        y = lerp(GYB - BW * 0.95, GYB - 62, k)
        return [(x + a + tug, y + b * flat) for a, b in mp.path(0, 0, BW, k, 0.0, 0.5 * (1 - k), t * 1.2)], k

    def ant(c, t, x, y, s, flip=True, walking=True, off=0.0, **kw):
        """Her steps follow the ground she covers (x), forwards or backwards, so she never slides or walks on the spot."""
        c.save()
        c.translate(x, y)
        c.scale(-1 if flip else 1, 1)
        peanut.draw(c, st, 0, 0, s, phase=(-x if flip else x) * math.pi / (30 * s) * 0.6 + off, walking=walking, wiggle=math.sin(t * 9 + off), blink=blinking(t, off, 2.7), **kw)
        c.restore()

    SO = q["taste"].word("so") - 0.04
    cam_b = keyed_cam([(L0, 1.0, 540, 1130), (O0, 1.06, 560, 1130), (GRAB, 1.12, 580, 1150), (LIQ, 1.42, 560, 1190), (SO, 1.46, 580, 1190)])
    cam_b2 = keyed_cam([(SO, 1.0, 540, 1130), (K0, 1.10, 570, 1140)])      # the cut on "so most animals keep away": by now the ants have turned round

    def s_licorice(c, t, ctx):
        left = t >= SO
        cam = (cam_b2 if left else cam_b)(t)
        pts, k = lic_path(t)
        c.save()
        cam.apply(c)
        paint(c, sc.branch_top())
        cx = sum(p[0] for p in pts) / len(pts)
        sc.sprig(c, 70, sc.TOP_Y + 30, t * 1.4, flip=1, seed=4, s=1.2)
        sc.sprig(c, 1010, sc.TOP_Y + 24, t * 1.4, flip=-1, seed=6, s=1.3)
        st.shadow(c, cx, GYB + 8, lerp(470, 190, k), lerp(34, 60, k), 0.34)
        wet = ease(prog(t, OOZ - 0.1, T0 + 1.2))             # the liquid spreads under her
        if wet > 0:
            ellipse(c, cx + 10, GYB + 22, 60 + 130 * wet, 14 + 24 * wet)
            c.set_source_rgba(*mp.OOZE[:3], 0.42 * wet)
            c.fill()
            ellipse(c, cx - 20, GYB + 18, 30 + 70 * wet, 4 + 6 * wet)
            c.set_source_rgba(1, 0.85, 0.55, 0.22 * wet)
            c.fill()
        came = ease(prog(t, O0 - 0.5, GRAB))                 # ants come along the branch; the first takes hold of her
        back1 = ease(prog(t, T0 + 0.62, T0 + 0.92))          # one quick step back from the taste
        shake = window(t, T0 + 0.6, SO + 0.2, 0.1, 0.2)
        a1x = lerp(1240, 815, came) + 150 * ease(prog(t, CURL - 0.22, CURL + 0.10)) - 190 * ease(prog(t, CURL + 0.7, CURL + 2.3))      # she lets go when the head comes round
        a1x += 62 * back1 + 3 * math.sin(t * 34) * shake
        a2x = lerp(1400, 1010, came)
        if left:                                             # both walk off, forwards
            a1x, a2x = 850 + 150 * (t - SO), 985 + 135 * (t - SO)
        ant(c, t, a2x, GYB - 62, 0.40, flip=not left, walking=t < GRAB or left, off=2.0, head_dip=0.2 if not left else 0.0)
        mp.draw(c, st, pts, BW, phase=-t * 8, still=k, ooze=ease(prog(t, LIQ - 0.2, OOZ + 0.7)), feel=t * 4, blink=blinking(t, 0.8, 2.9) or GRAB < t < T0)
        grip = window(t, GRAB - 0.1, CURL - 0.12, 0.1, 0.1)
        sniff = window(t, T0 - 0.2, T0 + 0.75, 0.3, 0.15)
        ant(c, t, a1x, GYB + 8, 0.46, flip=not left, walking=(t < GRAB or CURL - 0.22 < t < CURL + 0.10 or CURL + 0.7 < t < CURL + 2.3 or 0 < back1 < 1 or left), off=0.5, jaw=0.8 * grip,
            head_dip=0.4 * grip + 0.75 * sniff - 0.35 * back1 * (not left))
        c.restore()
        hx, hy = cam.screen(*pts[0])
        tag(c, "Licorice", min(hx - 30, 830), hy - 66 * cam.z, window(t, LIC - 0.15, O0, 0.25, 0.1))
        label(c, "about 10 cm long", CX, TOP_Y - 20, window(t, LIC + 0.2, O0 + 0.6, 0.3, 0.2), size=40)
        label(c, "from small openings along her body", CX, TOP_Y - 20, window(t, LIQ - 0.1, T0 + 1.0, 0.3, 0.3), size=36)

    tl.add(s_licorice, L0, K0, transition="cut")

    # ================================================================== T. But Coconut picks her up, and into the mouth
    M0, U0 = q["mouth"].start - 0.05, q["rub"].start - 0.05
    PICK = q["pick"].word("picks")
    MOU, MORE = q["mouth"].word("mouth"), q["mouth"].word("more")
    XP, PS = 440, 1.62
    LOOK_POSE = mk.sit(head=(112, -392), spine=[(-24, -56), (-54, -130), (-46, -211), (2, -288), (64, -336)])
    HOLD = mk.sit(hand_n=(150, -300), ha_n=-0.7, curl_n=0.9, head=(94, -400), hand_f=(170, -190))
    INTO = mk.to_mouth(hand_n=(150, -324), ha_n=-1.35)
    OUT = mk.to_mouth(hand_n=(176, -330), ha_n=-1.2, head=(94, -402))

    def held(p, t, curl):
        """Licorice in his fingers (his local units): he holds her near the tail end and keeps hold; the rest of her rolls open, away from his face."""
        hx, hy = mk.hand_tip(p, True, lerp(30, 56, curl))
        pts = mp.path(0, 0, LW, curl, 0.30 * (1 - curl), 0.6, t * 2)
        k = ease(clamp(curl * 1.6 - 0.6))                    # wound up he holds the middle of the coil
        out, (px, py), step = [], pts[118], mp.LEN * LW / 159      # beyond his fingers she hangs down under her own weight
        for i in range(117, -1, -1):
            sag = 0.0145 * (1 - curl) * (118 - i) * step
            dx, dy = pts[i][0] - pts[i + 1][0], pts[i][1] - pts[i + 1][1]
            px, py = px + dx * math.cos(sag) - dy * math.sin(sag), py + dx * math.sin(sag) + dy * math.cos(sag)
            out.append((px, py))
        pts = out[::-1] + pts[118:]
        gx, gy = lerp(pts[118][0], 0, k), lerp(pts[118][1], 0, k)
        return [(hx + a - gx, hy + b - gy) for a, b in pts]

    UNCURLED = 0.14

    def pick_pose(t):
        p = mk.blend(mk.sit(), LOOK_POSE, ease(prog(t, K0 - 0.3, K0 + 0.3)))
        p = mk.blend(p, mk.reach(), ease(prog(t, K0 + 0.22, PICK + 0.18)))
        p = mk.blend(p, HOLD, ease(prog(t, PICK + 0.32, PICK + 1.02)))
        p = mk.blend(p, INTO, ease(prog(t, MOU - 0.75, MOU - 0.1)))
        pull = clamp(ease(prog(t, MOU + 0.75, MOU + 1.35)) - 0.7 * ease(prog(t, MORE - 0.35, MORE + 0.05)) + 0.7 * ease(prog(t, MORE + 0.35, MORE + 0.95)))
        return tail_sway(mk.blend(p, OUT, pull), t, 7), pull

    cam_p = keyed_cam([(K0, 1.0, 560, 1130), (PICK, 1.06, 620, 1150), (M0 - 0.25, 1.30, 590, 960), (MOU + 0.2, 1.95, 600, 800), (U0, 2.02, 605, 800)])

    def s_pick(c, t, ctx):
        cam = cam_p(t)
        p, pull = pick_pose(t)
        taken = t > PICK + 0.22
        mouthy = ease(prog(t, MOU - 0.35, MOU))
        c.save()
        cam.apply(c)
        paint(c, sc.forest("clear"))
        monkey(c, t, XP, BY, PS, p, part="tail")
        sc.branch(c, BY)
        sc.sprig(c, 930, BY + 6, t, seed=3)
        specks(c, t, 520, 700, 4, 0.9 * (1 - prog(t, M0, M0 + 0.5)), 250, 400, seed=2)
        if not taken:
            mp.draw(c, st, mp.path(XP + 262 * PS, BY - 34, LW * PS, 1.0, 0.0), LW * PS, still=1, ooze=0.8)
        carry = bite = None
        if taken and mouthy <= 0:
            uncurl = lerp(1, UNCURLED, ease(prog(t, PICK + 0.55, M0 + 0.3)))

            def carry(cc):
                mp.draw(cc, st, held(p, t, uncurl), LW, phase=t * 8, still=uncurl, ooze=0.8)
        elif taken:
            def bite(cc):                                    # between his lips and his fingers: one end goes in, then slides out again
                hx, hy = mk.hand_tip(p, True, 30)
                ex, ey = (hx - p["head"][0] - 27) / 0.95, hy - p["head"][1] - 43
                d = math.hypot(ex, ey) or 1
                L = mp.LEN * LW
                a = math.atan2(ey, ex)
                ins = lerp(34, 8, pull)                      # how much of her is inside
                pts = []
                for i in range(160):
                    u = i / 159 * L - ins
                    if u > d:
                        a2 = a + 0.016 * (u - d)
                        pts.append((ex + math.cos(a2) * (u - d), ey + math.sin(a2) * (u - d)))
                    else:
                        b = 10 * math.sin(clamp(u / max(d, 30)) * math.pi)
                        pts.append((math.cos(a) * u - math.sin(a) * b, math.sin(a) * u + math.cos(a) * b))
                pts.reverse()                                # her head is the free end
                g_ = held(p, t, UNCURLED)                    # as he held her a moment before
                pts = [(lerp((u_ - p["head"][0] - 27) / 0.95, x_, mouthy), lerp(v_ - p["head"][1] - 43, y_, mouthy)) for (u_, v_), (x_, y_) in zip(g_, pts)]
                cc.save()
                cc.rectangle(lerp(-300, -9, ease(prog(mouthy, 0.4, 1))), -300, 900, 900)      # the end inside his mouth is out of sight
                cc.clip()
                mp.draw(cc, st, pts, LW, side=1, phase=t * 8, ooze=1.0)
                cc.restore()
        near = ease(prog(t, K0, K0 + 0.4))
        gz = ease(prog(t, MOU, MOU + 0.5))
        yaw = lerp(lerp(0.95, 0.62, ease(prog(t, PICK + 0.5, PICK + 1.1))), 0.55, mouthy)
        pit = 0.46 * near * (1 - ease(prog(t, PICK + 0.4, PICK + 1.0))) + 0.10 * gz
        monkey(c, t, XP, BY, PS, p, part="body", yaw=yaw, pitch=pit, roll=0.05 * gz * math.sin(t * 2.6),
               eyes=lerp(1.0, 0.66, gz), look=(0.5, 0.6 * (1 - gz)), mouth=0.62 * mouthy * (1 - 0.35 * pull) + 0.05 * mouthy * math.sin(t * 9), carry=carry, bite=bite,
               drool=ease(prog(t, MOU + 0.5, MOU + 1.5)), smile=0.3, blink=blinking(t, 0.4, 3.3) if gz < 0.2 else False)
        if bite:                                             # drops of her liquid fall
            hx, hy = mk.to_world(XP, BY, PS, (p["head"][0] + 44, p["head"][1] + 62))
            k = ease(prog(t, MORE - 0.5, MORE))
            for i in range(4):
                u = (t * 0.95 + i / 4) % 1.0
                ellipse(c, hx + (i - 1.2) * 11, hy + 150 * u * u, 2.6 * k + 0.01, 4.2 * k + 0.01)
                c.set_source_rgba(*mp.OOZE[:3], (1 - u) * k)
                c.fill()
        c.restore()
        label(c, "he drools a lot", CX, TOP_Y - 60, window(t, MOU + 0.55, U0, 0.3, 0.05), size=40)

    tl.add(s_pick, K0, U0, transition="cut")

    # ================================================================== T. the rubbing
    H0, B0 = q["share"].start - 0.05, q["lab"].start - 0.05
    BACK, FUR, THR = q["rub"].word("back"), q["rub"].word("fur"), q["rub"].word("through")
    CUT2 = THR - 0.06                                        # a cut on "through": the tail has come round beside him, and stays there
    TAIL_UP = mk.rub_tail()["tail"]
    long_back = lambda k: mk.rub_shoulder(0.35 + 1.25 * k)   # long strokes, from the shoulder to the middle of the back
    rub_b = [(0, lambda k: mk.rub_chest(k, tail=TAIL_UP)), (CUT2 + 0.46, mk.rub_tail, 0.62)]
    cam_u1 = keyed_cam([(U0, 1.38, 530, 965), (CUT2, 1.28, 520, 985)])
    cam_u2 = keyed_cam([(CUT2, 1.10, 480, 1080), (H0, 1.06, 500, 1100)])

    def s_rub(c, t, ctx):
        first = t < CUT2
        cam = (cam_u1 if first else cam_u2)(t)
        p = rub(t, [(0, long_back)] if first else rub_b, 6.6 if first else 8.5)
        on_tail = 0.0 if first else ease(prog(t, CUT2 + 0.75, CUT2 + 1.08))
        wet = dict(back=ease(prog(t, U0 + 0.1, BACK + 0.2)), chest=0.0 if first else ease(prog(t, CUT2 - 0.1, CUT2 + 0.6)),
                   low=0.0 if first else ease(prog(t, CUT2 + 0.6, CUT2 + 1.0)), tail=0.0 if first else ease(prog(t, CUT2 + 1.0, CUT2 + 1.7)))
        x = X0 + 50
        c.save()
        cam.apply(c)
        paint(c, sc.forest("clear"))
        tail_up = not first
        if not tail_up:
            monkey(c, t, x, BY, MS, p, part="tail")
        sc.branch(c, BY)
        sc.sprig(c, 950, BY + 6, t, seed=3)
        if tail_up:
            monkey(c, t, x, BY, MS, p, part="tail", wet=wet)
        back = 1.0 if first else 0.0
        tl_ = on_tail
        monkey(c, t, x, BY, MS, p, part="body", yaw=lerp(0.35, 0.75, back) - 0.2 * tl_, pitch=0.12, roll=0.07 * math.sin(t * 4.5), eyes=0.90,
               carry=in_hand(p, t, on_tail), look=(-0.4 * back, 0.3), wet=wet)
        c.restore()

    tl.add(s_rub, U0, H0, transition="cut")

    # ------------------------------------------------------------------ up to four share her
    OTH, FOUR, ONE = q["share"].word("others"), q["share"].word("four"), q["share"].word("one")
    BY4 = 1350
    SS = 0.86
    XC, XA, XM, XB = 426, 226, 750, 912                      # Coconut, the one back to back with him, the one who holds the other end of her, the last one
    WIDE = FOUR - 0.38                                       # a cut to all four on "Up to four monkeys"
    TOGETHER = [(-58, -44), (-52, 30), (-30, 120), (-44, 214), (-26, 310), (-60, 376)]      # a tail hanging straight down, clear of the neighbour's

    def offer(u, **kw):
        """Holding her out in front of the chest; u -1 at his own chest fur .. 1 at the neighbour's."""
        return mk.sit(**dict(dict(hand_n=(70 + 32 * u, -232 + 5 * u), ha_n=-0.35, curl_n=1.0, bend_n=0.95, head=(100 + 4 * u, -400)), **kw))

    def mate(c, t, x, t_stop, pal, off, pose, yaw, rate=1.5, **kw):
        """Walks in from the right and sits down where his hands are; then takes the pose."""
        tt = min(t, t_stop)
        xx = x + mk.STRIDE * SS * rate * (t_stop - tt) + 112 * (1 - ease(prog(t, t_stop + 0.05, t_stop + 0.6)))
        p = mk.walk(rate * (tt - H0 + 1), 1 - ease(prog(t, t_stop, t_stop + 0.25)))
        k = ease(prog(t, t_stop + 0.05, t_stop + 0.6))
        if k > 0:
            p = mk.blend(p, pose, k)
        monkey(c, t, xx, BY4, SS, tail_sway(p, t + off, 6), flip=True, off=off, pal=pal, yaw=lerp(0.9, yaw, k), eyes=lerp(1, 0.92, k), pitch=0.16 * k,
               roll=0.05 * k * math.sin(t * 4 + off), look=(0.4, 0.4), part="all", **kw)

    MC = OTH - 0.02                                          # when the first neighbour has arrived
    TAKE = MC + 0.95                                         # ... and when his hand has reached her
    cam_s1 = keyed_cam([(H0, 2.06, 430, 1182), (OTH - 0.1, 1.96, 440, 1176), (MC + 0.6, 1.46, 575, 1110), (WIDE, 1.40, 585, 1105)])
    cam_s2 = keyed_cam([(WIDE, 1.0, 540, 1130), (B0, 1.05, 540, 1110)])

    def s_share(c, t, ctx):
        wide = t >= WIDE
        cam = (cam_s2 if wide else cam_s1)(t)
        u = math.sin((t - TAKE) * 4.6) * ease(prog(t, TAKE, TAKE + 0.4))      # the two of them draw her to and fro: his chest, the other's chest
        c.save()
        cam.apply(c)
        paint(c, sc.forest("clear"))
        pc = rub(t, [(0, mk.rub_chest), (TAKE - 0.60, lambda k: offer(u), 0.5)], 8.6)
        slide = math.sin(t * 4.2)
        if wide:                                             # back to back: he slides his wet fur up and down against Coconut's
            pa = rub(t, [(0, lambda k: mk.sit(hand_n=(120, -168), tail=TOGETHER))], 4.2)
            pa["spine"] = [(x + 5 * slide * i / 4, y - 15 * slide * i / 4) for i, (x, y) in enumerate(pa["spine"])]
            for key in ("head", "sh_n", "sh_f"):
                pa[key] = (pa[key][0] + 5 * slide, pa[key][1] - 15 * slide)
            pc["spine"] = [(x - 3 * slide * i / 4, y + 5 * slide * i / 4) for i, (x, y) in enumerate(pc["spine"])]
            monkey(c, t, XA, BY4, SS, pa, flip=True, off=1.0, pal=mk.MATE_A, yaw=0.45 + 0.1 * slide, eyes=0.80, pitch=0.05, roll=-0.07, part="all",
                   wet=dict(back=ease(prog(t, WIDE - 0.5, WIDE + 1.6)), low=0.7))
            push = math.sin(t * 5.2)                         # the last one wipes his hand and arm on the third one's back
            mate(c, t, XB, FOUR + 0.20, mk.MATE_B, 2.0, mk.sit(hand_n=(62, -262 + 26 * push), ha_n=-0.25 + 0.2 * push, curl_n=0.4, bend_n=0.9, tail=TOGETHER), 0.6, rate=1.7)
        monkey(c, t, XC, BY4, SS, pc, part="tail")
        sc.branch(c, BY4)
        reach = ease(prog(t, MC + 0.45, TAKE))               # he puts out a hand and takes the other end of her
        pm = mk.blend(mk.sit(), mk.sit(hand_n=(100 - 32 * u, -232 + 5 * u), ha_n=-0.35, curl_n=1.0, bend_n=0.95, head=(98 - 3 * u, -398)), reach)

        def both(cc):                                        # Licorice: flat on Coconut's chest, then stretched between the two hands
            k = ease(prog(t, TAKE - 0.60, TAKE - 0.10))
            ha, hb = mk.hand_tip(pc, True, 30), mk.hand_tip(pm, True, 30)
            hb = ((XM - XC) / SS - hb[0], hb[1])
            hb = (max(hb[0], ha[0] + 60), hb[1]) if reach < 1 else hb
            d = math.hypot(hb[0] - ha[0], hb[1] - ha[1])
            a, L = math.atan2(hb[1] - ha[1], hb[0] - ha[0]) * ease(prog(t, TAKE - 0.3, TAKE)), mp.LEN * LW
            e = (L - min(d, L * 0.8)) / 2                    # what sticks out beyond each hand
            pts = []
            for i in range(80):
                q = L * (1 - i / 79) - e
                pts.append((ha[0] + math.cos(a) * q, ha[1] + math.sin(a) * q + 7 * math.sin(clamp(q / max(d, 1)) * math.pi) + 2 * math.sin(q * 0.06 + t * 4)))
            mp.draw(cc, st, pts, LW, phase=t * 9, still=0.3, ooze=0.8)
        chest = t < TAKE - 0.60
        monkey(c, t, XC, BY4, SS, pc, part="body", yaw=0.62 + 0.10 * math.sin(t * 1.7), pitch=0.14, eyes=0.92, roll=0.05 * math.sin(t * 4.2), carry=in_hand(pc, t) if chest else both,
               look=(0.6, 0.4), wet=dict(back=1, low=1, chest=1))
        mate(c, t, XM, MC, mk.MATE_C, 3.1, pm, 0.65, wet=dict(chest=ease(prog(t, TAKE + 0.2, TAKE + 2.0))))
        sc.sprig(c, 1010, BY4 + 6, t, seed=3)
        c.restore()
        label(c, "they also wipe against each other's fur", CX, TOP_Y - 60, window(t, FOUR + 0.15, B0, 0.3, 0.05), size=36)

    tl.add(s_share, H0, B0, transition="cut")

    # ================================================================== L. the lab
    N0 = q["only"].start - 0.05
    TEST, CHEM, HUN = q["lab"].word("tested"), q["lab"].word("chemicals"), q["lab"].word("hungry")
    LAND, FED = q["fewer"].word("landed"), q["fewer"].word("fed")
    BOX = (284, 752)
    FLOOR, BWD, BHT = 1190, 208, 400                         # height of the skin, half-width and height of a chamber
    F0 = q["fewer"].start - 0.05
    cam_l = keyed_cam([(B0, 1.0, 540, 1130), (TEST - 0.25, 1.0, 540, 1130), (CHEM + 0.1, 1.42, 730, 1060), (HUN + 0.25, 1.46, 730, 1060), (F0 + 0.25, 1.0, 532, 1120), (N0, 1.05, 524, 1110)])
    BROWN = hexc("#8a5a1c")

    def s_lab(c, t, ctx):
        cam = cam_l(t)
        c.save()
        cam.apply(c)
        g = cairo.LinearGradient(0, 0, 0, bg.HH)
        for u, k in ((0, "#e9efe9"), (0.6, "#d5e0dc"), (0.6001, "#c9b79c"), (1, "#a98f70")):
            g.add_color_stop_rgba(u, *hexc(k))
        c.set_source(g)
        c.paint()
        for i, x in enumerate((60, 330, 700, 930)):          # a soft shelf behind
            rounded_rect(c, x, 420 + 8 * (i % 2), 90, 150, 14)
            c.set_source_rgba(*hexc(("#bcd0cc", "#d9c9b0", "#c3cfda", "#cfd8c0")[i])[:3], 0.55)
            c.fill()
        c.rectangle(-100, 572, 1280, 16)
        c.set_source_rgba(*hexc("#b9c8c2")[:3], 0.8)
        c.fill()
        for j, bx in enumerate(BOX):
            st.shadow(c, bx, FLOOR + 172, 270, 30, 0.28)
            rounded_rect(c, bx - BWD - 18, FLOOR, 2 * BWD + 36, 160, 18)      # the warm block with its well of blood
            c.set_source_rgba(*hexc("#8fa1a6"))
            c.fill_preserve()
            c.set_source_rgba(*INK[:3], 0.7)
            c.set_line_width(4)
            c.stroke()
            ellipse(c, bx, FLOOR + 8, BWD * 0.78, 26)
            c.set_source_rgba(*hexc("#a92f38"))
            c.fill_preserve()
            c.set_source_rgba(*hexc("#5c161c")[:3], 0.9)
            c.set_line_width(4)
            c.stroke()
            ellipse(c, bx - 30, FLOOR + 2, BWD * 0.4, 7)
            c.set_source_rgba(1, 1, 1, 0.22 + 0.05 * math.sin(t * 2))
            c.fill()
            w = ease(prog(t, CHEM - 0.05, CHEM + 0.8))
            if j == 1 and w > 0:                             # the chemicals spread over the skin
                ellipse(c, bx, FLOOR + 6, BWD * 0.78 * w, 24 * w)
                c.set_source_rgba(*BROWN[:3], 0.62)
                c.fill()
        # five mosquitoes in each chamber, as in the experiment; four settle on the left, one on the right
        r = rng(77)
        go = 1.0
        for j, bx in enumerate(BOX):
            for i in range(5):
                o = r.uniform(0, TAU)
                w1 = 1.8 + 0.25 * i
                fx = bx + 132 * math.sin(t * w1 + o)
                fy = FLOOR - 210 + 110 * math.sin(t * (1.9 + 0.2 * i) + o * 2)
                sits = i < 4 if j == 0 else i == 0
                lk = ease(prog(t, LAND - 0.55 + 0.16 * i, LAND + 0.1 + 0.16 * i)) if sits else 0.0
                lx = bx + ((-126, -42, 42, 126)[i % 4] if j == 0 else -20)
                x, y = lerp(fx, lx, lk), lerp(fy, FLOOR - 36 + 4 * (i % 2), lk)
                fed = ease(prog(t, FED - 0.35 + 0.1 * i, FED + 0.7 + 0.1 * i)) if sits else 0.0
                if j == 1 and not sits:                      # they come down, then veer away
                    y = lerp(y, FLOOR - 105, window(t, LAND - 0.4 + 0.3 * i, LAND + 0.5 + 0.3 * i, 0.35, 0.3))
                if go > 0:
                    c.push_group()
                    skeeter(c, t, x, y, 0.37, i * 1.3 + j, OTHER, flip=math.cos(t * w1 + o) < 0 and lk < 0.2, fly=1 - lk, fed=fed, probe=lk)
                    c.pop_group_to_source()
                    c.paint_with_alpha(go)
        for bx in BOX:                                       # the clear chambers
            rounded_rect(c, bx - BWD, FLOOR - BHT, 2 * BWD, BHT + 4, 16)
            c.set_source_rgba(1, 1, 1, 0.16)
            c.fill_preserve()
            c.set_source_rgba(*hexc("#6d8086")[:3], 0.85)
            c.set_line_width(6)
            c.stroke()
            c.move_to(bx - BWD + 26, FLOOR - BHT + 30)
            c.line_to(bx - BWD + 26, FLOOR - 70)
            c.set_source_rgba(1, 1, 1, 0.6)
            c.set_line_width(9)
            c.stroke()
        pk = window(t, TEST - 0.5, HUN + 0.1, 0.35, 0.35)    # the pipette over the right-hand one
        if pk > 0:
            bx, py = BOX[1], lerp(260, FLOOR - 250, pk)
            rounded_rect(c, bx - 13, py - 260, 26, 200, 10)
            c.set_source_rgba(0.96, 0.98, 1.0, 0.9)
            c.fill_preserve()
            c.set_source_rgba(*INK[:3], 0.6)
            c.set_line_width(3)
            c.stroke()
            rounded_rect(c, bx - 8, py - 170, 16, 108, 6)
            c.set_source_rgba(*BROWN)
            c.fill()
            c.move_to(bx - 10, py - 60)
            c.line_to(bx - 3, py)
            c.line_to(bx + 3, py)
            c.line_to(bx + 10, py - 60)
            c.close_path()
            c.set_source_rgba(0.96, 0.98, 1.0, 0.95)
            c.fill_preserve()
            c.set_source_rgba(*INK[:3], 0.6)
            c.stroke()
            for i in range(3):
                u = prog(t, CHEM - 0.35 + 0.28 * i, CHEM + 0.05 + 0.28 * i)
                if 0 < u < 1:
                    ellipse(c, bx, lerp(py + 8, FLOOR, u * u), 6, 9)
                    c.set_source_rgba(*BROWN)
                    c.fill()
        c.restore()
        label(c, "plain", *cam.screen(BOX[0], FLOOR + 88), window(t, F0 - 0.05, N0, 0.3, 0.05), size=38)
        label(c, "with chemicals", *cam.screen(BOX[1], FLOOR + 88), window(t, CHEM + 0.1, N0, 0.3, 0.05), size=36)
        label(c, "warm blood under a thin skin, no monkeys", CX, TOP_Y + 50, window(t, B0 + 0.5, N0, 0.3, 0.05), size=36)

    tl.add(s_lab, B0, N0, transition="cut")

    # ================================================================== Y. the year
    Y0, HM0 = q["proof"].start - 0.05, q["harm"].start - 0.05
    ONLY, THIS, RAINY = q["only"].word("only"), q["only"].word("this"), q["only"].word("rainy")

    def s_year(c, t, ctx):
        card(c)
        z = lerp(0.95, 1.08, ease(prog(t, N0, Y0)))
        ox, oy, R = 540, 800, 340
        c.save()
        c.translate(ox, oy)
        c.scale(z, z)
        c.translate(-ox, -oy)
        for a0, a1, k in ((-math.pi, 0.0, "#ecc57e"), (0.0, math.pi, "#8fb8c4")):      # the year as a ring: the dry half and the wet half
            c.move_to(ox, oy)
            c.arc(ox, oy, R, a0, a1)
            c.close_path()
            c.set_source_rgba(*hexc(k))
            c.fill()
        c.save()
        c.arc(ox, oy, R, 0, math.pi)
        c.clip()
        sc.rain(c, t * 0.6, 1.0, n=420)
        c.restore()
        sx, sy = ox + 190, oy - 190                          # a small sun over the dry half
        c.arc(sx, sy, 30, 0, TAU)
        c.set_source_rgba(*hexc("#fff3b8"))
        c.fill()
        for i in range(10):
            a = i / 10 * TAU + t * 0.4
            c.move_to(sx + math.cos(a) * 40, sy + math.sin(a) * 40)
            c.line_to(sx + math.cos(a) * 54, sy + math.sin(a) * 54)
            c.set_source_rgba(*hexc("#fff3b8"))
            c.set_line_width(5)
            c.stroke()
        c.arc(ox, oy, R, 0, TAU)
        c.set_source_rgba(*INK[:3], 0.8)
        c.set_line_width(7)
        c.stroke()
        c.move_to(ox - R, oy)
        c.line_to(ox + R, oy)
        c.set_line_width(5)
        c.stroke()
        for i in range(12):
            a = i / 12 * TAU
            c.move_to(ox + math.cos(a) * (R - 16), oy + math.sin(a) * (R - 16))
            c.line_to(ox + math.cos(a) * (R + 2), oy + math.sin(a) * (R + 2))
            c.set_line_width(5)
            c.stroke()
        # a marker goes round the rim of the year; he rubs only while it is in the wet half
        a = math.pi + math.pi * ease(prog(t, N0 + 0.1, ONLY + 0.1)) + 0.75 * math.pi * ease(prog(t, THIS - 0.2, Y0 - 0.2))
        c.arc(ox + math.cos(a) * R, oy + math.sin(a) * R, 22, 0, TAU)
        c.set_source_rgba(*hexc("#b0503a"))
        c.fill_preserve()
        c.set_source_rgba(1, 1, 1, 0.9)
        c.set_line_width(5)
        c.stroke()
        pd = tail_sway(mk.sit(tail=SITTAIL), t)
        for yb, wa in ((oy, 1.0), (oy + 284, ease(prog(t, THIS - 0.2, THIS + 0.2)))):      # a branch for each of them
            rounded_rect(c, ox - 150 * wa, yb - 8, 290 * wa + 0.1, 17, 8)
            c.set_source_rgba(*hexc("#6b5138"))
            c.fill()
        monkey(c, t, ox - 20, oy - 8, 0.50, pd, yaw=0.5 + 0.2 * math.sin(t * 1.1), off=1.0)
        wa = back_out(prog(t, THIS, THIS + 0.5))
        if wa > 0:
            pw = rub(t, [(0, mk.rub_chest), (RAINY, mk.rub_shoulder)], 9)
            pw["tail"] = pd["tail"]
            monkey(c, t, ox - 20, oy + 276, 0.50 * wa, pw, yaw=0.4, eyes=0.92, carry=in_hand(pw, t), off=0.2, roll=0.06 * math.sin(t * 4))
        c.restore()
        label(c, "dry season", CX, oy - R * z - 62, ease(prog(t, N0 + 0.1, N0 + 0.4)), size=42)
        label(c, "rain: May to October", CX, oy + R * z + 54, ease(prog(t, N0 + 0.1, N0 + 0.4)), size=42)
        label(c, "watched on and off, 1978 to 1998", CX, oy + R * z + 138, ease(prog(t, N0 + 0.5, N0 + 0.9)), size=38)
        c.restore()

    tl.add(s_year, N0, Y0, transition="cut")

    # ================================================================== G. rain brings out the millipedes too
    MAYB = q["proof"].word("Rain")
    cam_g = keyed_cam([(Y0, 1.0, 540, 1130), (MAYB, 1.04, 540, 1130), (HM0, 1.22, 520, 1180)])
    LOGX, LOGY = 560, 1330
    HOLE = (LOGX + 4, LOGY - 94, 29, 74)                     # the dark opening of the log, as sc.log draws it

    def s_proof(c, t, ctx):
        cam = cam_g(t)
        c.save()
        cam.apply(c)
        paint(c, sc.litter(rainy=True))
        sc.log(c, LOGX, LOGY, 620, 100)
        crawl = (t - (Y0 - 0.1)) * 130
        w = 25
        L = 17 * w
        for i, (hx0, y0, dly) in enumerate(((LOGX + 40, LOGY - 52, 0), (LOGX + 70, LOGY + 110, 110), (LOGX + 640, LOGY - 206, 0))):
            hx, yy = hx0 - max(0, crawl - dly) * (1.0 + 0.1 * i - 0.25 * (i == 2)), y0
            pts = mp.path(hx, yy, w, 0.0, -0.04 * i, 0.6, t * 1.4 + i, mirror=True, anchor=0.0)
            if i == 0:                                       # over the lip of the log, down its edge and on over the leaves: all of her follows the same way
                way = [(LOGX + 520, LOGY - 84), (LOGX + 60, LOGY - 76), (LOGX - 4, LOGY - 70), (LOGX - 44, LOGY - 52), (LOGX - 96, LOGY - 14), (LOGX - 160, LOGY + 8),
                       (LOGX - 300, LOGY + 2), (LOGX - 460, LOGY + 14), (LOGX - 900, LOGY + 4)]
                pts = along(mk._spline(way, 90), 480 + crawl * 1.05, L, 120)
            c.save()
            if i == 0:                                       # still inside the log: she shows only through its dark round opening
                c.rectangle(-200, 0, LOGX + 4 + 200, bg.HH)
                ellipse(c, *HOLE)
                c.clip()
            elif i == 1:                                     # still under the pile of leaves drawn over her below
                c.rectangle(-200, 0, hx0 + 70 + 200, bg.HH)
                c.clip()
            if i < 2:
                st.shadow(c, hx + L * 0.4, yy + w, L * 0.5, 14, 0.35)
            mp.draw(c, st, pts, w, side=-1, phase=t * 9 + i, feel=t * 4 + i, blink=blinking(t, i * 0.7, 2.6))
            c.restore()
            if i == 0:                                       # the dark of the hollow swallows the rest of her
                c.save()
                ellipse(c, *HOLE)
                c.clip()
                g = cairo.LinearGradient(LOGX - 14, 0, LOGX + 24, 0)
                g.add_color_stop_rgba(0, *hexc("#1d140d")[:3], 0.0)
                g.add_color_stop_rgba(1, *hexc("#1d140d")[:3], 1.0)
                c.set_source(g)
                c.paint()
                c.restore()
            if i == 1:                                       # the leaves it crawls out from: a real pile, thick enough to hide all of her behind its edge
                r = rng(60 + i)
                for k in range(34):
                    u = r.random()
                    L_ = r.uniform(120, 200)
                    lx, ly = hx0 + lerp(-14, 150, u), y0 + r.uniform(-44, 40) * (0.5 + 0.5 * math.sin(math.pi * min(1, u + 0.25)))
                    an = r.uniform(-0.55, 0.55) + (math.pi if u > 0.6 else 0)      # tips to the left only from the middle on, so the edge is made of leaf ends
                    sc._litter_leaf(c, r, lx, ly, L_ * (0.62 if u > 0.6 else 1), r.uniform(20, 30), an, r.choice(("#8a5f38", "#a9794a", "#93683d", "#75703c", "#6f4a2b")))
        sc.rain(c, t, 0.95)
        r = rng(31)
        for i in range(26):                                  # drops break on the leaves
            u = (t * 1.9 + r.random()) % 1.0
            x, y = r.uniform(0, 1080), r.uniform(1080, 1900)
            for m in (-1, 1):
                c.move_to(x, y)
                c.line_to(x + m * (6 + 14 * u), y - 18 * math.sin(math.pi * min(1, u * 1.3)))
                c.set_source_rgba(0.92, 0.97, 1, 0.75 * (1 - u))
                c.set_line_width(2.6)
                c.stroke()
        c.restore()
        label(c, "in dry months they may stay hidden", CX, TOP_Y - 60, window(t, MAYB - 0.6, HM0, 0.3, 0.05), size=36)

    tl.add(s_proof, Y0, HM0, transition="cut")

    # ================================================================== B. not for people
    D0 = q["done"].start - 0.05
    BURN, SKIN = q["harm"].word("burn"), q["harm"].word("skin")
    cam_x = keyed_cam([(HM0, 1.0, 540, 1130), (SKIN, 1.10, 560, 1110), (D0, 1.22, 580, 1090)])

    TIP = (484, 1206)                                        # the finger tip rests on her outer ring

    def s_harm(c, t, ctx):
        cam = cam_x(t)
        c.save()
        cam.apply(c)
        paint(c, sc.branch_top())
        x, y = 380, GYB - 62
        sc.sprig(c, 70, sc.TOP_Y + 30, t * 1.4, flip=1, seed=4, s=1.2)
        sc.sprig(c, 1010, sc.TOP_Y + 24, t * 1.4, flip=-1, seed=6, s=1.3)
        st.shadow(c, x, GYB + 8, 190, 60, 0.34)
        ellipse(c, x + 10, GYB + 22, 190, 38)
        c.set_source_rgba(*mp.OOZE[:3], 0.42)
        c.fill()
        pts = [(x + a, y + b * 0.66) for a, b in mp.path(0, 0, BW, 1.0, 0.0)]
        mp.draw(c, st, pts, BW, still=1, ooze=0.92 + 0.08 * math.sin(t * 1.6), feel=t * 4, blink=blinking(t, 0.2, 2.2))
        touch = ease(prog(t, HM0 - 0.1, BURN - 0.12))
        away = ease(prog(t, BURN + 0.12, BURN + 0.67))
        sh = 6 * math.sin(t * 38) * window(t, BURN + 0.1, BURN + 1.0, 0.05, 0.4) + 5 * math.sin(t * 2.2) * away
        hx = lerp(lerp(880, TIP[0], touch), 720, away) + sh
        hy = lerp(lerp(820, TIP[1], touch), 940, away)
        stain = ease(prog(t, BURN + 0.1, BURN + 0.9))
        art.hand(c, st, hx, hy, 1.35, -0.50 + 0.10 * away, stain, 0.75 + 0.25 * math.sin(t * 7))
        c.restore()
        label(c, "touched one: wash with soap and water", CX, TOP_Y - 60, window(t, SKIN - 0.1, D0, 0.3, 0.05), size=36)

    tl.add(s_harm, HM0, D0, transition="cut")

    # ================================================================== G. many don't survive; Licorice does
    W0, E0 = q["walk"].start - 0.05, q["end"].start - 0.05
    DOES, UNC = q["walk"].word("does"), q["walk"].word("uncurls")
    GW, GYL = 40, 1300
    cam_d = keyed_cam([(D0, 1.0, 540, 1130), (W0, 1.06, 540, 1140), (UNC, 1.30, 540, 1200), (E0, 1.18, 560, 1180)])
    STILL = ((150, 1140, 23, 0.86, 0.3), (905, 1095, 21, 0.95, 2.2), (850, 1435, 30, 0.84, 1.2), (175, 1400, 29, 0.9, 4.0))

    def s_litter(c, t, ctx):
        cam = cam_d(t)
        c.save()
        cam.apply(c)
        paint(c, sc.litter())
        for i, (x, y, w, k, a) in enumerate(STILL):          # still, pale, half covered: quiet, nothing gory
            st.shadow(c, x, y + w, w * 4, w * 0.9, 0.35)
            pts = [(px, y + (py - y) * 0.6) for px, py in mp.path(x, y, w, k, a)]
            mp.draw(c, st, pts, w, still=1, pal=mp.PALE, face=False, blink=True)
            r = rng(40 + i)
            for _ in range(2):
                sc._litter_leaf(c, r, x + r.uniform(-70, 0), y + r.uniform(10, 40), w * 5, w * 0.7, r.uniform(-0.5, 0.4), r.choice(("#8a5f38", "#a9794a", "#93683d")))
        fall = prog(t, D0 + 0.05, D0 + 0.55)                 # Licorice: dropped from above, curled; then she opens and goes
        k = 1 - ease(prog(t, UNC - 0.35, UNC + 0.75))
        x = 540 - 90 * (1 - k) + max(0.0, t - (UNC + 0.55)) * 115 * ease(prog(t, UNC + 0.5, UNC + 1.1))
        yy = lerp(250, GYL - 44, fall * fall) - 26 * math.sin(math.pi * prog(t, D0 + 0.55, D0 + 0.85))
        flat = lerp(1.0, 0.66, k * ease(prog(t, D0 + 0.50, D0 + 0.60)))
        if fall >= 1:
            st.shadow(c, x, GYL + 6, lerp(330, 140, k), 34, 0.4)
        ang = lerp(-2.2, 0.0, fall)
        pts = [(x + a, yy + lerp(12, 0, k) + b * flat) for a, b in mp.path(0, 0, GW, k, ang, 0.8 * (1 - k), t * 1.6)]
        mp.draw(c, st, pts, GW, phase=-t * 9, still=k, ooze=0.5 * k, feel=t * 5, blink=(t < DOES) or blinking(t, 0.1, 2.4))
        sp = cam.screen(540, GYL - 60)
        c.restore()
        sparkles(c, sp[0], sp[1], t, DOES + 0.05, r=240, n=10, r0=0.55)
        label(c, "in the study, 11 of 15 died", CX, TOP_Y - 40, window(t, D0 + 0.62, W0 + 0.25, 0.3, 0.2), size=40)

    tl.add(s_litter, D0, E0, transition="cut")

    # ================================================================== T. evening
    Y1 = q["end"].end + 0.75
    LUCK = q["end"].word("luck")
    cam_e = keyed_cam([(E0, 1.06, 540, 1100), (LUCK + 0.6, 1.20, 450, 1020), (Y1, 1.22, 452, 1015)])
    NEAR, BACKS = LUCK + 0.75, LUCK + 1.15                   # Poppy is at his shoulder; she backs off
    WETFUR = (318, 900)                                      # the wet fur on Coconut's upper back, in the sleeping pose

    def vapour(c, t, a):
        """What Poppy meets: thin curls rising from the wet fur."""
        for i in range(5):
            u = (t * 0.30 + i * 0.2) % 1.0
            x0, y0 = WETFUR[0] + (i - 2) * 24, WETFUR[1] - (i - 2) * 26
            al = a * 0.62 * math.sin(math.pi * u)
            pts = [(x0 - 30 * u - 12 * q + 11 * math.sin(q * 6 + i * 2 + t * 2.2), y0 - 8 - 120 * u - 62 * q) for q in (j / 12 for j in range(13))]
            for j, (p0, p1) in enumerate(zip(pts, pts[1:])):
                c.move_to(*p0)
                c.line_to(*p1)
                c.set_line_cap(cairo.LINE_CAP_ROUND)
                c.set_source_rgba(1.0, 0.80, 0.46, al * math.sin(math.pi * (j + 0.6) / 12.6))
                c.set_line_width(5.5)
                c.stroke()

    def poppy_end(t):
        """Her flight: down to the wet fur, a start, nose up and round, and away the way she came. -> x, y, ang, flip"""
        k = ease(prog(t, E0 - 0.35, NEAR))
        x, y = lerp(20, 248, k), lerp(560, 834, k) - 60 * math.sin(math.pi * k)
        ang = 0.10 + 0.16 * math.sin(math.pi * k)
        turn = prog(t, BACKS - 0.12, BACKS + 0.50)           # she rears until her nose points straight up; there the left and the right view meet
        x -= 46 * ease(min(1, turn * 1.6))
        y -= 34 * math.sin(math.pi * turn)
        ang = lerp(ang, -1.50, ease(turn * 2)) if turn < 0.5 else lerp(-1.50, -0.30, ease(turn * 2 - 1))
        go = max(0.0, t - BACKS - 0.26)
        return x - 92 * go ** 1.5, y - 150 * go ** 1.2, ang, turn >= 0.5

    def s_end_scene(c, t, ctx):
        cam = cam_e(t)
        c.save()
        cam.apply(c)
        paint(c, sc.forest("dusk"))
        r = rng(3)
        for i in range(26):                                  # first stars
            x, y = r.uniform(60, 1020), r.uniform(200, 620)
            c.arc(x, y, r.uniform(1.6, 3.2), 0, TAU)
            c.set_source_rgba(1, 0.97, 0.85, 0.55 + 0.35 * math.sin(t * 2 + i))
            c.fill()
        nap = ease(prog(t, E0 + 0.1, LUCK + 0.9))
        pc = tail_sway(mk.blend(mk.sit(), mk.sleep(), nap), t, 4)
        c.push_group()
        monkey(c, t, 800, BY4, 1.22, tail_sway(mk.sleep(), t + 2, 4), flip=True, off=1.5, pal=mk.MATE_C, yaw=0.6, pitch=0.55, eyes=0.0, blink=False, roll=0.05, wet=dict(back=0.8, low=0.8))
        monkey(c, t, 430, BY4, 1.45, pc, part="tail")
        sc.branch(c, BY4)
        sc.sprig(c, 960, BY4 + 6, t, seed=3, dark=True)
        monkey(c, t, 430, BY4, 1.45, pc, part="body", yaw=lerp(0.45, 0.62, nap), pitch=0.5 * nap, eyes=1 - nap, blink=False, roll=0.05 * nap, wet=dict(back=1, low=1, chest=1))
        c.set_operator(cairo.OPERATOR_ATOP)                  # evening light on everything that stands in the forest
        g = cairo.LinearGradient(0, 560, 0, 1500)
        g.add_color_stop_rgba(0, 0.20, 0.20, 0.42, 0.36)
        g.add_color_stop_rgba(1, 0.55, 0.28, 0.26, 0.26)
        c.set_source(g)
        c.paint()
        c.set_operator(cairo.OPERATOR_OVER)
        c.pop_group_to_source()
        c.paint()
        c.save()                                             # the last light catches the wet fur
        c.translate(430, BY4)
        c.scale(1.45, 1.45)
        mk._wet(c, mk.Tube(pc["spine"], pc["w"], 34), mk.WET["back"], 0.60, 5400, -1, t)
        c.restore()
        vapour(c, t, window(t, E0 + 0.1, Y1 + 0.3, 0.5, 0.2))
        x, y, ang, flip = poppy_end(t)                       # Poppy comes for his back, meets the liquid, and turns away
        start = 5 * math.sin(t * 46) * window(t, NEAR, BACKS + 0.2, 0.08, 0.15)
        skeeter(c, t, x + 6 * math.sin(t * 5) + start, y + 7 * math.cos(t * 6), 0.62, 0.5, flip=flip, ang=ang, fly=1.0, happy=0.2)
        c.restore()

    tl.add(s_end_scene, E0, Y1, transition="cut")

    # ================================================================== end card
    def s_end(c, t, ctx):
        card(c)
        ta = ease(prog(t, Y1 + 0.1, Y1 + 0.5))
        p = tail_sway(mk.sit(tail=SITTAIL), t, 3)
        monkey(c, t, 500, 800, 1.06, p, yaw=0.35 + 0.15 * math.sin(t * 0.9), smile=0.5, roll=0.04 * math.sin(t * 1.4))
        sub = hexc("#8a5a3a")
        tx.center(c, "Cebus olivaceus", CX, 886, 54, INK, alpha=ta, italic=True)
        tx.center(c, "wedge-capped capuchin", CX, 934, 36, sub, alpha=ta * 0.9, italic=True)
        mp.draw(c, st, mp.path(CX, 1000, 22, 0.0, 0.0, 0.5, t * 1.4), 22, phase=-t * 8, feel=t * 4, blink=blinking(t, 0.3, 2.6))
        tx.center(c, "Orthoporus dorsovittatus", CX, 1084, 54, INK, alpha=ta, italic=True)
        tx.center(c, "the millipede", CX, 1132, 36, sub, alpha=ta * 0.9, italic=True)
        brand_plate(c, CX, 1262, ease(prog(t, Y1 + 0.2, Y1 + 0.7)))
        c.restore()

    tl.add(s_end, Y1, DUR + 0.1, transition="cut")

    # ================================================================== audio
    moods = [(0.0, "playful"), (SPRAY, "curious"), (C0, "cozy"), (R0, "mystery"), (P0, "playful"), (L0, "curious"), (T0, "quiet"), (K0, "playful"), (M0, "curious"),
             (U0, "playful"), (H0, "cozy"), (B0, "curious"), (N0, "mystery"), (Y0, "curious"), (HM0, "quiet"), (D0, "mystery"), (W0, "wonder"), (E0, "finale")]
    make_audio = episode_audio(DUR, Q, SCRIPT, SFX, track, moods)
    return tl, ctx, make_audio, Q


LOOK = ["teaser", "rubbing", "spray", "coconut", "capuchin", "rain", "floods", "bite", "poppy", "licorice", "grabs", "curls", "oozes", "taste", "picks", "held", "mouth", "flow",
        "back", "fur", "others", "four", "one", "tested", "landed", "fed", "only", "rainy", "proof", "out", "burn", "copy", "survive", "uncurls", "walks", "luck", "tonight", "end"]


def look_times(Q):
    q = Q
    return dict(zip(LOOK, [
        0.0, q["hook"].word("all"), q["spray"].end, q["coconut"].word("Coconut") + 0.2, q["coconut"].end + 0.3, q["rain"].word("rainy") + 0.5, q["rain"].word("floods") + 0.5,
        q["rain"].word("bite") + 0.5, q["poppy"].end, q["licorice"].end, q["ooze"].word("grabs") + 0.15, q["ooze"].word("curls") + 0.6, q["ooze"].end, q["taste"].word("so") + 0.1,
        q["pick"].word("picks") + 0.15, q["pick"].end + 0.5, q["mouth"].word("mouth") + 0.4, q["mouth"].end, q["rub"].word("back") - 0.2, q["rub"].end + 0.2,
        q["share"].word("others") + 0.5, q["share"].word("four") + 0.6, q["share"].end + 0.4, q["lab"].word("chemicals") + 0.3, q["fewer"].word("landed") + 0.6, q["fewer"].end + 0.5,
        q["only"].word("only"), q["only"].end, q["proof"].word("Rain"), q["proof"].end + 0.3, q["harm"].word("burn"), q["harm"].end, q["done"].end, q["walk"].word("uncurls") + 0.3,
        q["walk"].end + 0.3, q["end"].word("luck"), q["end"].end + 0.3, q["end"].end + 3.4]))


def key_times(Q):
    return list(look_times(Q).values())


def main():
    """`python -m episodes.<pkg>.episode stills|look|render|captions|check` — same as `python -m engine.ep <cmd> <ep>`."""
    from engine.ep import episode_main
    episode_main(__file__)


if __name__ == "__main__":
    main()
