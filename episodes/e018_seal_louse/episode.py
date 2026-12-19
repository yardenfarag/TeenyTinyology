"""Episode 018 — Potato and Bubbles: the louse that dives with elephant seals.

Settings (own backgrounds in scenery.py):
  B  the beach at Península Valdés. Mother and pup share one scale (400 units = 1 m), so a 3 mm louse is about a pixel:
     she is shown through the glass (kit.lens) or in a full close-up of the flipper's skin
  K  the skin of a back flipper from above, about 100 px per mm: mother (fawn), newborn (black), youngster (silver)
  S  the open sea: from sunlit to 2,000 m. The 2 km dive is a GROWN seal (facts 12, 13), Potato's own depth is marked
  L  the lab: four small pressure chambers (only some lice were at the top pressure, fact 15), then all 75 lice on a card
Scientific name on the end card only.
Run:
    .venv/Scripts/python -m engine.ep look e018
"""
import math
import os

import cairo

from characters import bubbles, potato
from engine import backgrounds as bg
from engine import style as styles
from engine import text as tx
from engine.core import TAU, W, back_out, clamp, ease, ellipse, hexc, lerp, new_surface, prog, rng, rounded_rect, smooth_path, window
from engine.kit import blinking, brand_plate, card, episode_audio, keyed_cam, lens, lens_on, paint
from engine.scene import UI_INK, Timeline, label, soft_bubble, sparkles, tag
from engine.voice import narrate
from episodes.e018_seal_louse import scenery as sc
from episodes.e018_seal_louse.script import SCRIPT, SFX

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = "018-the-louse-that-dives-with-elephant-seals"
INK = hexc("#3a2a1a")
CX = 540
TOP_LABEL_Y = 530              # scene coords (screen + 170)
UP = -math.pi / 2


def tinted(c, col, a, fn):
    """Draw fn() as a group with a colour cast (deep water takes the warm colours away)."""
    if a <= 0.01:
        fn()
        return
    c.push_group()
    fn()
    c.set_operator(cairo.OPERATOR_ATOP)
    c.set_source_rgba(*hexc(col)[:3], a)
    c.paint()
    c.pop_group_to_source()
    c.paint()


def streams(c, t, speed=500, n=26, seed=3, a=0.5, up=True):
    """Water and small bubbles rushing past, in a close-up."""
    r = rng(seed)
    for _ in range(n):
        x, y, q, L = r.uniform(-40, 1120), r.uniform(0, 2100), r.uniform(3, 12), r.uniform(60, 200)
        y = (y - speed * t * (0.7 + 0.06 * q)) % 2200 if up else (y + speed * t * (0.7 + 0.06 * q)) % 2200
        c.move_to(x, y)
        c.curve_to(x + 8 * math.sin(t * 3 + y / 90), y + L * 0.3, x - 8, y + L * 0.7, x, y + L)
        c.set_source_rgba(1, 1, 1, 0.16 * a)
        c.set_line_width(q * 0.6)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()
        c.arc(x, y, q * 0.8, 0, TAU)
        c.set_source_rgba(1, 1, 1, 0.45 * a)
        c.set_line_width(2)
        c.stroke()


def flakes(c, t, t0, x, y, n=16, seed=4, spread=230, col="#8d837d", dur=1.1):
    """Dry crumbs of dead skin thrown up by her claws."""
    r = rng(seed)
    for i in range(n):
        s = t - t0 - 0.06 * i
        a, v, q = r.uniform(0, TAU), r.uniform(0.5, 1.0), r.uniform(7, 17)
        if 0 < s < dur:
            k = 1 - math.exp(-3 * s)
            px, py = x + math.cos(a) * spread * v * k, y + math.sin(a) * spread * v * k + 70 * s * s
            c.save()
            c.translate(px, py)
            c.rotate(a + 4 * s)
            c.rectangle(-q / 2, -q / 3, q, q * 0.66)
            c.set_source_rgba(*hexc(col)[:3], 1 - s / dur)
            c.fill()
            c.restore()


def hollow(c, a, x=540, y=1060, rx=250, ry=300):
    """The shallow dent in the skin where she sits, soft at the rim."""
    c.save()
    c.translate(x, y)
    c.scale(rx, ry)
    g = cairo.RadialGradient(0, 0, 0.3, 0, 0, 1)
    g.add_color_stop_rgba(0, 0.10, 0.08, 0.07, a)
    g.add_color_stop_rgba(0.72, 0.10, 0.08, 0.07, a * 0.8)
    g.add_color_stop_rgba(1, 0.10, 0.08, 0.07, 0)
    c.arc(0, 0, 1, 0, TAU)
    c.set_source(g)
    c.fill()
    c.restore()


def held_hair(kind, sway=0.0):
    """A hair in each big claw (drawn by bubbles.draw between leg and claw tip, in her own units)."""
    return lambda c, m: sc.hair(c, 74, 150, 345, UP - 0.03, kind, 9.5, sway * m, 1.0, 0.62)


def arrow(c, x, y, ang, L, a, col="#eef6f6"):
    """A soft fat arrow pointing along ang, its tip at (x, y)."""
    if a <= 0:
        return
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.move_to(0, 0)
    for p in ((-52, -42), (-46, -17), (-L, -13), (-L, 13), (-46, 17), (-52, 42)):
        c.line_to(*p)
    c.close_path()
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgba(*hexc(col)[:3], 0.88 * a)
    c.fill_preserve()
    c.set_line_width(9)
    c.stroke()
    c.restore()


def build(style_name):
    st = styles.get(style_name)
    track, Q, caps, end = narrate(SCRIPT, os.path.join(HERE, "voice_cache"), t0=1.05)
    DUR = end + 4.9
    tl = Timeline(DUR, captions=caps)
    ctx = {"style": st, "vignette": bg.vignette(), "watermark": True, "fade_in": 0.0}
    q = Q

    def seal(c, t, x, y, s, **kw):
        kw.setdefault("blink", blinking(t, 0.4, 3.3))
        kw.setdefault("breathe", math.sin(t * 1.7))
        kw.setdefault("tail", t)
        potato.draw(c, st, x, y, s, **kw)

    def mother(c, t, x, y, s, **kw):
        kw.setdefault("blink", blinking(t, 1.9, 4.1))
        kw.setdefault("breathe", math.sin(t * 1.2 + 1))
        kw.setdefault("tail", t * 0.7 + 2)
        kw.setdefault("happy", 0.3)
        potato.draw(c, st, x, y, s, mum=True, **kw)

    def louse(c, t, x, y, s, **kw):
        kw.setdefault("blink", blinking(t, 0.9, 3.0))
        kw.setdefault("phase", t * 1.4)
        bubbles.draw(c, st, x, y, s, **kw)

    def skin_in_lens(cc, L, kind, z=0.62, dx=0.0, dy=0.0):
        cc.save()
        cc.translate(L[0], L[1])
        cc.scale(z, z)
        cc.translate(-540 + dx, -1050 + dy)
        paint(cc, sc.skin(kind))
        cc.restore()

    def glued(c, x, y, s, kind, t, i=0, pop=1.0, **kw):
        """An egg glued to a hair, popping in."""
        if pop <= 0:
            return
        sc.hair(c, x + 2, y + 34 * s, 205 * s, UP + 0.22, kind, 8 * s, 0.03 * math.sin(t * 1.6 + i), 1.0, 0.62)
        bubbles.draw_egg(c, st, x, y, s * back_out(pop), 0.16 + 0.02 * math.sin(t * 1.6 + i), **kw)

    # ================================================================== S. the hook
    B0 = q["beach"].start
    L_H = (560, 845, 232)
    SX, SY, SS, SA = 560, 1300, 1.26, 0.20

    def bg_streaks(c, t, seed, ang=0.20, a=1.0, n=20):
        """Trails of bubbles and bits of plankton streaming back past a swimming seal."""
        r = rng(40 + seed)
        for _ in range(n):
            y0, v, q_, L_ = r.uniform(200, 2100), r.uniform(420, 760), r.uniform(2.5, 7), r.uniform(30, 120)
            x = 1250 - (r.uniform(0, 1500) + v * t) % 1500
            y = y0 - math.tan(ang) * (1080 - x) * 0.6
            c.move_to(x, y)
            c.line_to(x + L_ * math.cos(ang), y + L_ * math.sin(ang))
            c.set_source_rgba(1, 1, 1, 0.16 * a)
            c.set_line_width(q_ * 0.8)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke()
            c.arc(x, y, q_, 0, TAU)
            c.set_source_rgba(1, 1, 1, 0.40 * a)
            c.fill()

    def swimmer_at(t, amp=1.0):
        return SX + 34 * math.sin(t * 1.0), SY + 26 * amp * math.sin(t * 1.5)

    def s_hook(c, t, ctx):
        sc.open_sea(c, t, lerp(0.14, 0.40, prog(t, 0, B0)), t * 260, drift=t * 420)
        c.save()                                             # a slow push-in while they swim down
        z = lerp(1.0, 1.10, ease(prog(t, 1.0, B0)))
        c.translate(540, 1090)
        c.scale(z, z)
        c.translate(-540, -1090)
        bg_streaks(c, t, 0)
        beat = t * TAU * 0.62 + 0.3
        x, y = swimmer_at(t)
        tinted(c, "#1d5f7a", 0.30, lambda: potato.draw_swim(c, st, x, y, SS, SA, beat, coat=1, blink=blinking(t, 0.5, 3.2)))
        tip = potato.swim_hind(x, y, SS, SA, 0.5)

        def inner(cc):
            jolt = 5 * math.sin(beat)
            skin_in_lens(cc, L_H, "silver", 0.80, jolt, 0)
            cc.set_source_rgba(*hexc("#1f6d8a")[:3], 0.40)
            cc.paint()
            for dx, L, a in ((-128, 250, 0.10), (122, 240, -0.08)):
                sc.hair(cc, L_H[0] + dx, L_H[1] + 150, L, UP + a, "silver", 13, 0.10 * math.sin(t * 5 + dx))
            louse(cc, t, L_H[0] + jolt * 0.5, L_H[1] + 14, 1.42, grip=0.85, look=(0.5 * math.sin(t * 0.9), 0.2), happy=0.9)
            cc.save()
            cc.translate(L_H[0] - 540, L_H[1] - 1050)
            streams(cc, t, 520, 30)
            cc.restore()
        lens_on(c, t, L_H, tip, inner, 1.0)
        c.restore()
        label(c, "This insect dives with elephant seals", CX, 536, 1 - ease(prog(t, 1.0, 1.3)), size=46)            # the thumbnail

    tl.add(s_hook, 0.0, B0 + 0.1, trans_dur=0.3)

    # ================================================================== B. the beach, the pup, the louse
    P0, U0, E0 = q["potato"].start, q["bubbles"].start, q["eggs"].start
    POT, PUP, BORN = q["potato"].word("Potato"), q["potato"].word("pup"), q["potato"].word("born")
    BUB = q["bubbles"].word("Bubbles")
    LIVES = q["bubbles"].word("lives")
    MX, MY, MS = 565, 1245, 0.80
    PX, PY, PS = 365, 1400, 1.0
    cam_b = keyed_cam([(B0 - 0.1, 1.0, 540, 1130), (B0 + 0.9, 1.03, 540, 1140), (P0 + 1.0, 1.42, 395, 1275), (U0 - 0.1, 1.46, 395, 1272),
                       (U0 + 0.9, 1.07, 540, 1190), (LIVES, 1.07, 540, 1190), (E0 + 0.1, 1.14, 510, 1200)])

    def s_beach(c, t, ctx):
        cam = cam_b(t)
        c.save()
        cam.apply(c)
        paint(c, sc.beach())
        sc.surf(c, t)
        nose = window(t, B0 + 0.4, P0 + 1.6, 0.8, 0.8)                                     # she bends down to him
        mother(c, t, MX, MY, MS, raise_=lerp(0.42, 0.10, nose), yaw=lerp(0.86, 0.72, nose), tilt=0.10 * nose, look=(0.3, 0.8))
        up = ease(prog(t, POT - 0.35, POT + 0.4)) * (0.80 + 0.06 * math.sin(t * 2.1))
        call = window(t, PUP - 0.05, PUP + 0.75, 0.12, 0.25) * (0.75 + 0.25 * math.sin(t * 18))
        look_us = ease(prog(t, POT - 0.1, POT + 0.5))
        wob = window(t, BORN - 0.2, U0 + 0.4, 0.2, 0.4)      # a few hours old: his head wobbles, then a big yawn
        yawn = window(t, BORN + 0.35, U0 + 0.5, 0.35, 0.4)
        up *= 1 - wob * (0.10 + 0.07 * math.sin(t * 7))
        call = max(call, yawn)
        seal(c, t, PX, PY, PS, raise_=lerp(0.08, 0.86, up), yaw=lerp(0.80, 0.36, look_us) + 0.10 * math.sin(t * 0.9), mouth=call,
             tilt=-0.10 * call + 0.03 * math.sin(t * 1.3) + wob * 0.07 * math.sin(t * 9), blink=t < POT - 0.2 or yawn > 0.35 or blinking(t, 0.4, 3.1))
        c.restore()
        hx, hy = cam.screen(*potato.head_world(PX, PY, PS, (0, -1.25), raise_=lerp(0.08, 0.86, up)))
        tag(c, "Potato", min(hx, 735), hy - 8, window(t, POT - 0.05, U0 - 0.1, 0.25, 0.2), sub="a newborn elephant seal")
        label(c, "Península Valdés, Argentina", CX, TOP_LABEL_Y, window(t, B0 + 0.1, P0 + 0.15, 0.3, 0.2), size=40)
        # ---- the louse on the mother's flipper
        la = window(t, U0 + 0.30, E0 + 0.3, 0.5, 0.01)
        L = (540, 800, 232)
        tip = cam.screen(*potato.hind_tip(MX, MY, MS, mum=True, k=0.5))
        wk = 1 - ease(prog(t, LIVES + 0.1, LIVES + 0.9))

        def inner(cc):
            skin_in_lens(cc, L, "mum", 0.80, 0, -70 * (t - U0))
            louse(cc, t, L[0] + 5 * math.sin(t * 2), L[1] + 26, 1.42, walk=1, phase=t * 4.2, happy=lerp(0.7, 1.0, 1 - wk), look=(0.4 * math.sin(t * 1.3), 0))
        lens_on(c, t, L, tip, inner, la)
        tag(c, "Bubbles", L[0], L[1] - L[2] + 4, window(t, BUB + 0.05, E0 - 0.15, 0.25, 0.2), sub="about 3 millimetres long")

    tl.add(s_beach, B0, E0 + 0.1, transition="cut")

    # ================================================================== K. eggs and water
    WAT, SO, LAY, LAND = q["eggs"].word("water"), q["eggs"].word("so"), q["eggs"].word("lay"), q["eggs"].word("land")
    T0 = q["stay"].start
    cam_e = keyed_cam([(E0 - 0.1, 1.12, 540, 1070), (SO, 1.14, 540, 1070), (T0 + 0.1, 1.36, 560, 1035)])

    def s_eggs(c, t, ctx):
        cam = cam_e(t)
        k_in, k_out = ease(prog(t, E0 + 0.05, E0 + 0.65)), ease(prog(t, SO - 0.15, SO + 0.55))
        under = k_in * (1 - k_out)
        c.save()
        cam.apply(c)
        paint(c, sc.skin("mum"))
        hatch = ease(prog(t, LAND - 0.05, LAND + 0.35))
        glued(c, 385, 1040, 2.0, "mum", t, 0, 1.0, lid=hatch, dull=under)
        if hatch > 0:                                        # a young one climbs out of the open egg
            kk = ease(prog(t, LAND + 0.1, LAND + 0.8))
            c.save()
            c.rectangle(0, 0, 1080, 1040 - 2.0 * 54)
            c.clip()
            bubbles.draw(c, st, 385 + 18, 1040 - 2.0 * 66 + 70 - 78 * kk, 0.385, ang=0.16, young=True, phase=t * 5, walk=0.8, happy=1)
            c.restore()
        fwd = ease(prog(t, LAY - 0.1, LAY + 0.55))
        glued(c, 725, 1235, 2.0, "mum", t, 1, prog(t, LAY + 0.05, LAY + 0.4))
        louse(c, t, 725, 1060 - 150 * fwd, 1.85, grip=under, walk=window(t, LAY - 0.15, LAY + 0.65, 0.1, 0.15), phase=t * 4.5,
              sleepy=0.6 * under, look=(-0.6, 0.3), shadow=0.35)
        # the sea runs over the flipper and drains away again
        if under > 0.01:
            edge = lerp(-200, 2300, k_in) if k_out <= 0 else lerp(2300, -200, k_out)
            pts = [(x, edge + 26 * math.sin(x / 120 + t * 3) + 14 * math.sin(x / 47 - t * 4)) for x in range(-60, 1200, 60)]
            smooth_path(c, pts)
            c.line_to(1200, -300)
            c.line_to(-60, -300)
            c.close_path()
            c.set_source_rgba(*hexc("#2f8ba0")[:3], 0.56)
            c.fill_preserve()
            c.save()
            c.clip()
            streams(c, t, 150, 22, a=0.9)
            for i in range(9):
                yy = 160 + 230 * i + 30 * math.sin(t * 1.4 + i)
                smooth_path(c, [(x, yy + 18 * math.sin(x / 150 + i + t * 1.8)) for x in range(-40, 1200, 80)])
                c.set_source_rgba(1, 1, 1, 0.20)
                c.set_line_width(10)
                c.stroke()
            c.restore()
            smooth_path(c, pts)
            c.set_source_rgba(1, 1, 1, 0.9)
            c.set_line_width(16)
            c.stroke()
        c.restore()
        label(c, "one egg, glued to a hair", CX, TOP_LABEL_Y, window(t, E0 + 0.15, LAY - 0.05, 0.3, 0.25), size=40)

    tl.add(s_eggs, E0, T0 + 0.1, transition="cut")

    # ================================================================== B. who stays longer
    C0 = q["cross"].start
    LEAVES, WEEKS, MONTHS = q["stay"].word("leaves"), q["stay"].word("weeks"), q["stay"].word("months")
    BUT = q["stay"].word("but")

    GOES = 1.55                                              # her hunches per second on the way out
    HIT = LEAVES + 0.55                                      # her chest reaches the water (the splash sound is on the same beat)
    ALONE = BUT - 0.02

    def stay_chart(c, t):
        """Days from the birth until each of them goes to sea, on one scale."""
        a = window(t, T0 + 0.1, C0 + 0.1, 0.3, 0.1)
        if a <= 0:
            return
        c.push_group()
        soft_bubble(c, 90, 500, 900, 290, 1.0, r=44)
        for yy, k1, days, txt, col, mum in ((575, ease(prog(t, T0 + 0.3, WEEKS + 0.1)), 24, "leaves after about 24 days", "#b98d62", True),
                                            (710, ease(prog(t, T0 + 0.3, MONTHS + 0.1)), 60, "leaves after about 60 days", "#57504c", False)):
            x0, full = 285, 610
            for d in range(0, 61, 10):
                c.rectangle(x0 + full * d / 60 - 1.5, yy - 40, 3, 66)
                c.set_source_rgba(0.4, 0.3, 0.2, 0.16)
                c.fill()
            w = min(days, 60 * k1) / 60 * full
            if w > 4:
                rounded_rect(c, x0, yy - 34, max(w, 24), 30, 13)
                c.set_source_rgba(*hexc(col))
                c.fill()
            if mum:
                potato.draw(c, st, 185, yy + 4, 0.125, mum=True, raise_=0.3, yaw=0.9, shadow=False)
            else:
                potato.draw(c, st, 190, yy + 4, 0.230, raise_=0.4, yaw=0.8, shadow=False)
            tx.draw(c, txt, x0 + 4, yy + 38, 36, UI_INK, alpha=ease(prog(t, T0 + 0.3, T0 + 0.7)), semibold=True)
            if w >= days / 60 * full - 1:                    # ... and then the sea
                ex = x0 + w + 12
                for j in range(2):
                    smooth_path(c, [(ex + i * 9, yy - 24 + 14 * j + 5 * math.sin(i * 1.9 + t * 5)) for i in range(5)])
                    c.set_source_rgba(*hexc("#3d8794"))
                    c.set_line_width(5)
                    c.set_line_cap(cairo.LINE_CAP_ROUND)
                    c.stroke()
        c.pop_group_to_source()
        c.paint_with_alpha(a)

    def s_leaves(c, t, ctx):
        """She hunches into the sea; Potato watches from the beach."""
        paint(c, sc.beach())
        sc.surf(c, t)
        X0, S1 = 165, MS
        ph = (t - T0 + 0.1) * GOES
        nose0 = X0 + potato.head_world(0, 0, S1, (1.2, 0), mum=True, raise_=0.42, crawl=(HIT - T0 + 0.1) * GOES)[0]
        edge = nose0 - 95 + 0.2475 * (1250 - 1104) + 16 * math.sin(t * 1.6)
        sc.wash(c, t, edge)
        wl = lerp(1290, 1180, ease(prog(t, HIT, ALONE + 0.4)))
        mother(c, t, X0, 1250 + 20 * ease(prog(t, HIT, ALONE)), S1, crawl=ph, raise_=0.42, yaw=0.9, look=(0.8, 0), tail=t * 2)
        sc.wash(c, t, edge, over=wl)
        nose = X0 + potato.head_world(0, 0, S1, (1.2, 0), mum=True, raise_=0.42, crawl=ph)[0]
        xa = edge - 0.2475 * (wl - 1104) + 14
        if t > HIT and nose > xa + 40:
            n_ = max(3, int((min(nose, 1200) - xa) / 24))
            for dy, w, al in ((0, 9, 0.9), (13, 5, 0.5)):
                smooth_path(c, [(lerp(xa, min(nose, 1200), i / n_), wl + 10 + dy + 6 * math.sin(i * 1.7 + t * 6)) for i in range(n_ + 1)])
                c.set_source_rgba(1, 1, 1, al)
                c.set_line_width(w)
                c.set_line_cap(cairo.LINE_CAP_ROUND)
                c.stroke()
        for j in range(2):
            T = HIT + 0.6 * j
            x1 = min(1010, nose0 - 75 + 170 * j)
            for i in range(16):
                s = t - T - 0.012 * i
                if 0 < s < 0.7:
                    a = -math.pi * (0.10 + 0.80 * i / 15)
                    v = 230 + 70 * math.sin(i * 2.3)
                    if x1 + math.cos(a) * v * s * 1.2 < xa:      # drops stay on the water side
                        continue
                    c.arc(x1 + math.cos(a) * v * s * 1.2, wl + math.sin(a) * v * s * 1.5 + 420 * s * s, (8 + 5 * (i % 3)) * (1 - s), 0, TAU)
                    c.set_source_rgba(1, 1, 1, 0.9)
                    c.fill()
        seal(c, t, 345, 1430, 0.95, raise_=0.72 + 0.05 * math.sin(t * 3), yaw=0.80, mouth=window(t, LEAVES, LEAVES + 0.8, 0.15, 0.25) * 0.8, look=(0.8, -0.4))
        stay_chart(c, t)

    tl.add(s_leaves, T0, ALONE + 0.03, transition="cut")

    def s_stay(c, t, ctx):
        """Potato, alone on the beach."""
        c.save()
        keyed_cam([(ALONE - 0.1, 1.06, 540, 1180), (C0 + 0.2, 1.24, 510, 1250)])(t).apply(c)
        paint(c, sc.beach())
        sc.surf(c, t)
        rest = ease(prog(t, BUT + 0.9, C0 - 0.3))            # he looks round, then settles down to wait
        seal(c, t, 505, PY, PS, raise_=lerp(0.75, 0.25, rest), yaw=lerp(0.85, 0.35, ease(prog(t, BUT, BUT + 0.6))), tilt=0.05 * math.sin(t * 1.4))
        c.restore()
        stay_chart(c, t)

    tl.add(s_stay, ALONE, C0 + 0.1, transition="cut")

    # ================================================================== K. across
    D0 = q["dig"].start

    def border(y):
        return 590 + 46 * math.sin(y / 330) + 12 * math.sin(y / 90)

    cam_c = keyed_cam([(C0 - 0.1, 1.10, 470, 1090), (D0 + 0.1, 1.10, 610, 1090)])

    def s_cross(c, t, ctx):
        c.save()
        cam_c(t).apply(c)
        paint(c, sc.skin("mum"))
        edge = [(border(y), y) for y in range(-60, 2260, 60)]
        c.save()
        smooth_path(c, edge)
        c.line_to(1300, 2260)
        c.line_to(1300, -60)
        c.close_path()
        c.clip()
        paint(c, sc.skin("pup"))
        c.restore()
        for off, w, a in ((0, 44, 0.16), (0, 28, 0.25), (0, 13, 0.85)):                     # the dark fold where they touch
            smooth_path(c, [(x + off, y) for x, y in edge])
            c.set_source_rgba(0.10, 0.06, 0.04, a)
            c.set_line_width(w)
            c.stroke()
        for x0, y, s, d, i in ((-60, 700, 1.05, 0.35, 1), (-130, 1390, 1.15, 0.5, 2), (190, 1035, 1.75, 0.0, 0)):
            k = clamp((t - C0 - d + 0.1) / (D0 - C0 + 0.1), 0, 1.2)
            x = x0 + (640 if i == 0 else 470) * k
            hop = 10 * math.exp(-((x - border(y)) / 60) ** 2)
            louse(c, t + i * 1.7, x, y - hop, s, ang=math.pi / 2 + 0.06 * math.sin(t * 2 + i), walk=1, phase=x / (17 * s) + i, look=(0, -0.4), shadow=0.35)
        c.restore()
        label(c, "within days of his birth", CX, TOP_LABEL_Y, window(t, C0 + 0.05, D0 + 0.0, 0.25, 0.2), size=40)

    tl.add(s_cross, C0, D0 + 0.1, transition="cut")

    # ================================================================== K. the burrow
    I0 = q["milk"].start
    DIG, LAYER, DRINK, BLOOD, LAYS, EGGS = (q["dig"].word(w) for w in ("digs", "layer", "drinks", "blood", "lays", "eggs"))
    cam_d = keyed_cam([(D0 - 0.1, 1.0, 540, 1130), (DRINK, 1.18, 540, 1042), (LAYS, 1.18, 540, 1042), (EGGS + 0.5, 1.0, 540, 1080)])
    EGG_AT = [(540, 1322), (860, 1330), (880, 925), (640, 725), (330, 745), (205, 960), (215, 1345)]

    def s_dig(c, t, ctx):
        c.save()
        cam_d(t).apply(c)
        paint(c, sc.skin("pup"))
        k = ease(prog(t, DIG - 0.1, DRINK - 0.2))
        work = window(t, DIG - 0.2, DRINK - 0.1, 0.15, 0.2)
        bx, by = 540 + 9 * work * math.sin(t * 17), 1030 + 5 * work * math.sin(t * 23)
        if k > 0:                                            # the hollow, and a paler worn edge round it
            for grow, col, a in ((34, "#8a7f79", 0.55), (14, "#1a1412", 0.75)):
                ellipse(c, 540, 1050, (225 + grow) * (0.55 + 0.45 * k), (268 + grow) * (0.50 + 0.50 * k), 0)
                c.set_source_rgba(*hexc(col)[:3], a * min(1, k * 2))
                c.fill()
        fed = ease(prog(t, DRINK + 0.1, BLOOD + 0.5))
        lay = ease(prog(t, LAYS - 0.15, LAYS + 0.4))
        glued(c, *EGG_AT[0], 1.9, "pup", t, 0, prog(t, LAYS, LAYS + 0.3))                  # the first one comes out of her tail end
        sip = window(t, DRINK, LAYS - 0.2, 0.2, 0.2)
        louse(c, t, bx, by - 52 * lay + 6 * sip * math.sin(t * 7), 2.05 + 0.04 * sip * math.sin(t * 7), walk=work, phase=t * 9, grip=ease(prog(t, DRINK - 0.2, DRINK + 0.2)),
              fed=0.9 * fed, happy=lerp(0.7, 1.0, fed), blink=sip > 0.5 and math.sin(t * 3.1) > 0.2 or blinking(t, 0.9, 3.0), shadow=0.3 * (1 - k))
        if k > 0.05:                                         # the roof: the thin dead top layer, see-through, its torn edge at her shoulders
            top = lerp(1420, 1010, k)
            r = rng(8)
            ra, rb = 252 * (0.55 + 0.45 * k), 296 * (0.50 + 0.50 * k)
            tear = []
            for i in range(11):
                xx = 540 + ra * (i - 5) / 5
                low = 1050 + rb * math.sqrt(max(0.0, 1 - ((i - 5) / 5) ** 2))
                tear.append((xx, min(low, top + (20 if i % 2 else -13) + r.uniform(-9, 9) + 60 * abs(i - 5) / 5)))
            side_y = min(tear[0][1], 1050 + rb * 0.25)
            a0 = math.asin(clamp((side_y - 1050) / rb, -0.9, 0.9))
            c.new_path()
            c.save()
            c.translate(540, 1050)
            c.scale(ra, rb)
            c.arc(0, 0, 1, a0, math.pi - a0)
            c.restore()
            for p in tear[1:-1]:
                c.line_to(*p)
            c.close_path()
            c.set_source_rgba(*hexc("#8f8580")[:3], 0.42)
            c.fill_preserve()
            c.set_source_rgba(*hexc("#d8cdc5")[:3], 0.75)
            c.set_line_width(5)
            c.set_line_join(cairo.LINE_JOIN_ROUND)
            c.stroke()
            for i in range(7):
                c.move_to(390 + 50 * i, 1180 + 20 * math.sin(i))
                c.line_to(392 + 50 * i, 1262)
                c.set_source_rgba(1, 1, 1, 0.10 * k)
                c.set_line_width(7)
                c.stroke()
        for j in range(4):
            flakes(c, t, DIG + 0.35 * j, 540, 960, 12, 4 + j, 330)
        for i, (x, y) in enumerate(EGG_AT[1:]):
            glued(c, x, y, 1.9, "pup", t, i + 1, prog(t, LAYS + 0.5 + 0.17 * i, LAYS + 0.8 + 0.17 * i))
        c.restore()
        label(c, "only the dead outer layer", CX, TOP_LABEL_Y, window(t, LAYER - 0.3, LAYS - 0.35, 0.25, 0.25), size=40)
        label(c, "six to nine a day", CX, TOP_LABEL_Y, window(t, LAYS - 0.1, I0 + 0.1, 0.25, 0.01), size=40)

    tl.add(s_dig, D0, I0 + 0.1, transition="cut")

    # ================================================================== B. milk, coat, first swim
    TRI, LOSES, COAT, LEARN = (q["milk"].word(w) for w in ("triples", "loses", "coat", "learns"))
    S0 = q["sea"].start
    LX0 = LOSES - 0.12
    LE0 = LEARN - 0.30
    cam_m = keyed_cam([(I0 - 0.1, 1.08, 490, 1190), (LX0 + 0.2, 1.20, 465, 1220)])

    def s_milk(c, t, ctx):
        cam = cam_m(t)
        c.save()
        cam.apply(c)
        paint(c, sc.beach())
        sc.surf(c, t)
        mother(c, t, 560, 1262, 0.86, flip=True, raise_=0.12, yaw=0.80, blink=True)
        g = ease(prog(t, TRI - 0.1, LX0 - 0.05))
        puff = 1 + 0.025 * math.sin(math.pi * prog(t, TRI, LX0)) * math.sin(t * 14)
        suck = 0.5 + 0.5 * math.sin(t * 8)
        hx, hy = potato.head_world(0, 0, PS, (1.0, 0.42), grow=g, raise_=0.46, tilt=-0.16)
        tx_, ty = 716, 1222                                  # her teat, low on the flank she has rolled towards us
        gr = cairo.RadialGradient(tx_, ty, 4, tx_, ty, 92)
        gr.add_color_stop_rgba(0, *hexc("#e9cfae")[:3], 0.95)
        gr.add_color_stop_rgba(0.55, *hexc("#dcbd98")[:3], 0.65)
        gr.add_color_stop_rgba(1, *hexc("#dcbd98")[:3], 0)
        c.save()
        c.translate(tx_, ty)
        c.scale(1.25, 0.46)
        c.translate(-tx_, -ty)
        c.arc(tx_, ty, 92, 0, TAU)
        c.set_source(gr)
        c.fill()
        c.restore()
        tip_x = tx_ - 14 + 3 * suck                          # it widens into her belly: no outline on that side
        c.move_to(tx_ + 46, ty - 20)
        c.curve_to(tx_ + 26, ty - 8, tx_ + 8, ty - 6, tip_x, ty - 3)
        c.line_to(tip_x, ty + 9)
        c.curve_to(tx_ + 8, ty + 12, tx_ + 26, ty + 14, tx_ + 46, ty + 24)
        gt = cairo.LinearGradient(tip_x, 0, tx_ + 46, 0)
        gt.add_color_stop_rgba(0, *hexc("#b98f6f")[:3], 1)
        gt.add_color_stop_rgba(0.5, *hexc("#d9ba95")[:3], 0.9)
        gt.add_color_stop_rgba(1, *hexc("#e9cfae")[:3], 0)
        c.set_source(gt)
        c.fill()
        for dy0, dy1, dy2 in ((-16, -8, -3), (19, 14, 9)):
            c.move_to(tx_ + 36, ty + dy0)
            c.curve_to(tx_ + 24, ty + dy1, tx_ + 8, ty + (dy1 + dy2) / 2, tip_x, ty + dy2)
            c.set_source_rgba(*hexc("#7a5238")[:3], 0.75)
            c.set_line_width(2.6)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke()
        seal(c, t, tx_ - 20 - hx + 4 * suck, ty - hy + 4, PS * puff, grow=g, coat=0.0, raise_=0.46, yaw=0.97, tilt=-0.16, mouth=0.0, blink=True, happy=0.3)
        c.restore()
        label(c, "while his mother is still here", CX, TOP_LABEL_Y, window(t, I0 + 0.05, LX0 + 0.1, 0.25, 0.01), size=40)

    tl.add(s_milk, I0, LX0 + 0.05, transition="cut")

    def s_moult(c, t, ctx):
        c.save()
        keyed_cam([(LX0 - 0.1, 1.24, 560, 1230), (LE0 + 0.2, 1.34, 560, 1240)])(t).apply(c)
        paint(c, sc.beach())
        sc.surf(c, t)
        k = clamp(0.06 + 0.94 * prog(t, LX0 - 0.1, COAT + 0.35), 0.06, 1.0)
        shake = 0.05 * math.sin(t * 26) * window(t, LX0, COAT + 0.4, 0.1, 0.2)
        seal(c, t, 545, 1365, 1.10, grow=1.0, coat=k if k < 0.995 else 1.0, raise_=0.45 + 0.2 * math.sin(t * 2.2), yaw=0.42, tilt=shake, wave=0.0, happy=0.8)
        r = rng(21)
        for i in range(44):                                  # flocks of black wool drop off and blow away
            t0 = LX0 - 0.1 + r.uniform(0, COAT + 0.3 - LX0)
            x, v, q_ = 330 + 420 * (1 - prog(t0, LX0, COAT + 0.3)) + r.uniform(-90, 90), r.uniform(0.6, 1.2), r.uniform(8, 17)
            y0, s = r.uniform(1180, 1300), t - t0
            if s > 0:
                y = min(1392 + r.uniform(-12, 50), y0 + 260 * s * s * v)
                xx = x - 130 * v * s - 60 * s * s
                th = r.uniform(-0.4, 0.4) + (0.6 * math.sin(3 * s + i) if y < 1380 else 0)
                for j in range(4):                           # a soft flock of shed wool, no hard hairs (they read as insects)
                    u = r.uniform(-1, 1)
                    ellipse(c, xx + u * q_ * 1.3, y + r.uniform(-0.25, 0.25) * q_, q_ * r.uniform(0.7, 1.15), q_ * r.uniform(0.28, 0.45), th + r.uniform(-0.3, 0.3))
                    c.set_source_rgba(*hexc(("#4c423c", "#5d524b", "#403631")[j % 3])[:3], 0.62)
                    c.fill()
        c.restore()

    tl.add(s_moult, LX0, LE0 + 0.05, transition="cut")

    def s_learn(c, t, ctx):
        paint(c, sc.shallow())
        k = prog(t, LE0, S0 + 0.1)
        u = t - LE0
        x, y = lerp(250, 760, k), 1010 + 90 * math.sin(u * 3.1 - 0.6)
        ang = 0.42 * math.cos(u * 3.1 - 0.6)
        bg.bubbles(c, t, x + 300, y - 40, 9, 2, 40, 160, 1.5)
        tinted(c, "#4fa3a6", 0.16, lambda: potato.draw_swim(c, st, x, y, 1.18, ang, t * TAU * 1.15, coat=1, power=1.0, happy=1.0, blink=blinking(t, 1.2, 2.9), yaw=0.62))
        for i in range(7):                                   # sunlight rippling over him
            yy = 700 + 90 * i
            smooth_path(c, [(xx, yy + 16 * math.sin(xx / 95 + i * 2 + t * 2.4)) for xx in range(-40, 1200, 70)])
            c.set_source_rgba(1, 1, 0.94, 0.10)
            c.set_line_width(9)
            c.stroke()

    tl.add(s_learn, LE0, S0 + 0.1, transition="cut")

    # ================================================================== B. into the sea
    K0 = q["cling"].start
    GOES_IN = q["sea"].word("leaves")
    GO = 2.7 / (K0 - S0 + 0.1)                               # hunches per second

    def s_sea(c, t, ctx):
        c.save()
        keyed_cam([(S0 - 0.1, 1.04, 530, 1170), (K0 + 0.2, 1.12, 560, 1210)])(t).apply(c)
        paint(c, sc.beach())
        sc.surf(c, t)
        edge = 730 + 24 * math.sin(t * 1.5)
        sc.wash(c, t, edge)
        ph = (t - S0 + 0.1) * GO
        x0 = 320
        wl = lerp(1440, 1318, ease(prog(t, GOES_IN + 0.1, K0)))                              # he wades in deeper with every hunch
        seal(c, t, x0, 1385 + 26 * ease(prog(t, GOES_IN + 0.6, K0 + 0.1)), 1.04, grow=1.0, coat=1.0, crawl=ph, raise_=0.42, yaw=0.88, happy=0.7, tail=t * 2)
        sc.wash(c, t, edge, over=wl)
        nose = potato.head_world(x0, 1385, 1.04, grow=1, raise_=0.42, crawl=ph)[0]
        fa = ease(prog(1385 - wl, 0, 35))                    # only once the water is up to his belly
        xa = edge - 0.2475 * (wl - 1104) + 14
        if fa > 0 and nose > xa + 40:                        # foam where his chest pushes through
            for dy, w, al in ((0, 9, 0.9), (13, 5, 0.5)):
                n_ = max(3, int((nose - xa) / 24))
                smooth_path(c, [(lerp(xa, nose + 26, i / n_), wl + 10 + dy + 6 * math.sin(i * 1.7 + t * 6)) for i in range(n_ + 1)])
                c.set_source_rgba(1, 1, 1, al * fa)
                c.set_line_width(w)
                c.set_line_cap(cairo.LINE_CAP_ROUND)
                c.stroke()
        hit = GOES_IN + 1.42                                 # = the splash sound in script.SFX
        for j in range(3):
            T = hit + 0.62 * j
            x1 = potato.head_world(x0, 1385, 1.04, grow=1, raise_=0.42, crawl=(T - S0 + 0.1) * GO)[0] - 30
            if x1 < xa + 30:                                 # never on dry pebbles
                continue
            for i in range(14):
                s = t - T - 0.012 * i
                if 0 < s < 0.7:
                    a = -math.pi * (0.12 + 0.76 * i / 13)
                    v = 190 + 60 * math.sin(i * 2.3)
                    px = x1 + math.cos(a) * v * s * 1.2
                    c.arc(px, wl + math.sin(a) * v * s * 1.5 + 420 * s * s, (7 + 5 * (i % 3)) * (1 - s), 0, TAU)
                    c.set_source_rgba(1, 1, 1, 0.9)
                    c.fill()
        c.restore()

    tl.add(s_sea, S0, K0 + 0.1, transition="cut")

    # ================================================================== S. away, and holding on
    W0, HOLD = q["slow"].start, q["cling"].word("holding")
    HO = HOLD - 0.25

    def s_away(c, t, ctx):
        sc.open_sea(c, t, 0.05, t * 60, drift=t * 420)
        bg_streaks(c, t, 1, 0.08)
        k = prog(t, K0, HO + 0.1)
        x, y = lerp(520, 580, k), 1090 + 20 * math.sin(t * 1.5)
        beat = t * TAU * 0.95
        tinted(c, "#2d7f96", 0.22, lambda: potato.draw_swim(c, st, x, y, 1.32, 0.08, beat, coat=1, happy=0.7, blink=blinking(t, 2.2, 3.4)))
        tip = potato.swim_hind(x, y, 1.32, 0.08, 0.5)
        a = window(t, K0 + 0.15, HO + 0.2, 0.2, 0.01)
        c.arc(*tip, 62 - 6 * math.sin(t * 7), 0, TAU)
        c.set_source_rgba(1, 0.86, 0.45, 0.95 * a)
        c.set_line_width(7)
        c.stroke()

    tl.add(s_away, K0, HO + 0.05, transition="cut")
    ICY, SLOWS, BREATH, SKIN = (q["slow"].word(w) for w in ("cold", "slows", "breathe", "skin"))
    G0 = q["deep"].start
    cam_k = keyed_cam([(HO - 0.1, 1.30, 540, 1010), (HOLD + 0.7, 1.12, 540, 1075), (W0, 1.12, 540, 1080), (G0, 1.34, 540, 1075)])

    def cling(c, t, calm, cold, dots=None, wash_=1.0, body=None):
        """Bubbles on the silver flipper under water: hairs on both sides in her claws."""
        rock = 1 - calm
        beat = t * TAU * 0.95
        jx = 26 * rock * math.sin(beat)
        c.save()
        c.translate(jx, 0)
        c.translate(540, 1050)
        c.rotate(0.05 * rock * math.sin(beat + 0.6))
        c.scale(1.08, 1.08)
        c.translate(-540, -1050)
        paint(c, sc.skin("silver"))
        tug = -26 * rock * max(0.0, math.sin(beat + 0.5)) ** 2
        hollow(c, 0.46)
        for dx, a, L in ((-275, 0.16, 500), (275, -0.14, 520)):
            sc.hair(c, 540 + dx, 1290, L, UP + a, "silver", 20, rock * 0.10 * math.sin(beat * 1.5 + dx) + 0.02 * math.sin(t + dx), 1.0, 0.62)
        (body or (lambda: None))()
        louse(c, t, 540 - jx * 0.35, 1060 + tug, 2.05, **cling_kw(t, calm, cold))
        c.restore()
        c.set_source_rgba(*hexc(lerp_hex("#2b86a0", "#0f4468", cold))[:3], lerp(0.34, 0.46, cold))
        c.paint()
        streams(c, t, lerp(760, 120, calm), 34, a=lerp(1.0, 0.55, calm))

    def lerp_hex(a, b, k):
        A, B = hexc(a), hexc(b)
        return "#%02x%02x%02x" % tuple(int(round(255 * lerp(u, v, k))) for u, v in zip(A[:3], B[:3]))

    def cling_kw(t, calm, cold):
        return dict(grip=1.0, phase=0.0 if calm > 0.99 else t * 1.4 * (1 - calm), sleepy=0.85 * calm, happy=lerp(0.2, 0.6, calm), tone=0.8 * cold,
                    blink=False if calm > 0.2 else blinking(t, 0.9, 3.0), held=held_hair("silver", 0.05 * (1 - calm) * math.sin(t * TAU * 0.95 * 1.5)))

    def s_cling(c, t, ctx):
        calm = ease(prog(t, SLOWS - 0.5, SLOWS + 1.3))
        cold = ease(prog(t, W0 - 0.2, ICY + 0.7))
        c.save()
        cam_k(t).apply(c)
        cling(c, t, calm, cold)
        r = rng(31)                                          # oxygen: pale dots drift down and sink into her back
        for i in range(46):
            t0 = BREATH - 0.5 + 0.058 * i
            kk = prog(t, t0, t0 + 1.25)
            if 0 < kk < 1:
                a, d = r.uniform(-0.3, math.pi + 0.3), r.uniform(330, 520)
                ex, ey = 540 + r.uniform(-95, 95), 1120 + r.uniform(-60, 110)
                x, y = lerp(540 + math.cos(a) * d, ex, ease(kk)), lerp(1060 + math.sin(a) * d, ey, ease(kk))
                q_ = 11 * (1 - 0.45 * kk)
                al = min(1, kk * 5) * (1 - ease(prog(kk, 0.82, 1.0)))
                g = cairo.RadialGradient(x, y, 0, x, y, q_ * 2.2)
                g.add_color_stop_rgba(0, 0.85, 1, 1, 0.75 * al)
                g.add_color_stop_rgba(1, 0.85, 1, 1, 0)
                c.arc(x, y, q_ * 2.2, 0, TAU)
                c.set_source(g)
                c.fill()
                c.arc(x, y, q_ * 0.6, 0, TAU)
                c.set_source_rgba(1, 1, 1, al)
                c.fill()
        c.restore()
        label(c, "probably oxygen from the water", CX, TOP_LABEL_Y, window(t, BREATH - 0.35, G0 + 0.1, 0.3, 0.01), size=40)

    tl.add(s_cling, HO, G0 + 0.1, transition="cut")

    # ================================================================== S. the deep dive of a grown seal
    R0 = q["press"].start
    GY0, GY1, GX = 560, 1400, 132

    def depth_m(t):
        k = prog(t, G0 - 0.1, q["deep"].word("down") + 0.1)
        return 2388 * k                                      # ends on the record

    def s_deep(c, t, ctx):
        m = depth_m(t)
        sc.open_sea(c, t, 0.03 + 0.97 * (m / 2388) ** 0.7, (t - G0) * 900, snow=90)
        pw = lerp(1.0, 0.35, ease(prog(t, G0 + 1.5, R0)))    # they stroke on the way down, then glide
        beat = (t - G0) * TAU * 0.62
        x, y = 650 + 10 * math.sin(t * 1.1), 985 + 18 * math.sin(t * 0.9)
        tinted(c, "#12415c", lerp(0.25, 0.55, m / 2388), lambda: potato.draw_top(c, st, x, y, 1.08, math.pi / 2 + 0.05 * math.sin(beat + 0.5), beat, pw, mum=True,
                                                                                 blink=blinking(t, 1.0, 3.0)))
        # ---- the depth line
        rounded_rect(c, GX - 5, GY0, 10, GY1 - GY0, 5)
        c.set_source_rgba(1, 1, 1, 0.45)
        c.fill()
        for d in range(0, 2401, 200):
            yy = lerp(GY0, GY1, d / 2400)
            w = 26 if d % 1000 == 0 else 14
            rounded_rect(c, GX - w, yy - 2.5, 2 * w, 5, 2)
            c.set_source_rgba(1, 1, 1, 0.75)
            c.fill()
        yy = lerp(GY0, GY1, 100 / 2400)
        label(c, "young Potato: 100 m", 355, yy, window(t, G0 + 0.15, R0 + 0.1, 0.3, 0.01), size=34)
        yy = lerp(GY0, GY1, m / 2400)
        c.arc(GX, yy, 17, 0, TAU)
        c.set_source_rgba(*hexc("#f2b84b"))
        c.fill()
        if m > 260:
            tx.draw(c, f"{int(round(m / 10) * 10) if m < 2387 else 2388:,} m", GX + 44, yy + 18, 54, hexc("#fdf3dc"), alpha=ease(prog(m, 260, 420)), bold=True)

    tl.add(s_deep, G0, R0 + 0.1, transition="cut")

    # ================================================================== K. the squeeze
    A0 = q["lab"].start
    SQ, TWO = q["press"].word("squeezes"), q["press"].word("two")
    cam_p = keyed_cam([(R0 - 0.1, 1.16, 540, 1130), (SQ + 0.4, 1.05, 540, 1150), (A0 + 0.1, 1.09, 540, 1150)])

    def s_press(c, t, ctx):
        c.save()
        cam_p(t).apply(c)
        k = ease(prog(t, SQ - 0.15, SQ + 0.35))
        c.save()
        paint(c, sc.skin("mum"))
        hollow(c, 0.5)
        for dx, a, L in ((-275, 0.16, 500), (275, -0.14, 520)):
            sc.hair(c, 540 + dx, 1290, L, UP + a, "mum", 20, 0.02 * math.sin(t + dx), 1.0, 0.62)
        louse(c, t, 540, 1060, 2.05, grip=1.0, phase=0.0, sleepy=0.6, held=held_hair("mum"), happy=0.25, squeeze=k * (0.75 + 0.25 * math.sin(t * 5)), blink=False)
        c.set_source_rgba(*hexc("#0a2c46")[:3], 0.50)
        c.paint()
        g = cairo.RadialGradient(540, 1050, 160, 540, 1050, 900)
        g.add_color_stop_rgba(0, 0.3, 0.6, 0.75, 0.20)
        g.add_color_stop_rgba(1, 0, 0.02, 0.06, 0.55)
        c.set_source(g)
        c.paint()
        c.restore()
        streams(c, t, 40, 16, a=0.4)
        push = 62 * max(0.0, math.sin(t * 5)) - 20
        for i in range(8):                                   # the same push from every side
            a = i * TAU / 8 + TAU / 16
            d = lerp(520, 282, k) - push * 0.5 * k
            arrow(c, 540 + math.cos(a) * d, 1055 + math.sin(a) * d * 1.04, a + math.pi, 118, k * 0.95)
        c.restore()
        label(c, "a louse on a grown seal", CX, TOP_LABEL_Y, window(t, R0, TWO - 0.05, 0.2, 0.15), size=40)
        label(c, "about 200 kg on every square centimetre", CX, TOP_LABEL_Y, window(t, TWO + 0.05, A0 + 0.1, 0.2, 0.01), size=38)

    tl.add(s_press, R0, A0 + 0.1, transition="cut")

    # ================================================================== L. the lab
    V0, H0 = q["lived"].start, q["how"].start
    PRESS, SAME = q["lab"].word("pressure"), q["lab"].word("same")
    SEV = q["lab"].word("seventy-five")
    DEPTHS = ((246, 300), (442, 800), (638, 1500), (834, 2000))

    def chamber(c, t, x, d, i):
        k = ease(prog(t, PRESS - 0.2 + 0.08 * i, PRESS + 0.8 + 0.08 * i)) * d / 2000
        top, bot, hw = 1010, 1352, 80
        st.shadow(c, x, bot + 34, 130, 18, 0.35)

        def steel(x0, y0, w, h, r):
            rounded_rect(c, x0, y0, w, h, r)
            g_ = cairo.LinearGradient(x0, 0, x0 + w, 0)
            for u, col in ((0, "#6d7a82"), (0.25, "#c9d3d6"), (0.45, "#eef3f3"), (0.75, "#95a2a8"), (1, "#5c686f")):
                g_.add_color_stop_rgba(u, *hexc(col))
            c.set_source(g_)
            c.fill_preserve()
            c.set_source_rgba(*hexc("#3b454b"))
            c.set_line_width(4)
            c.stroke()
        steel(x - 15, 900, 30, 120, 5)                       # the pipe to the gauge
        rounded_rect(c, x - hw + 8, top, 2 * hw - 16, bot - top, 18)      # glass with sea water
        g = cairo.LinearGradient(0, top, 0, bot)
        g.add_color_stop_rgba(0, *hexc(lerp_hex("#bfe3ea", "#2a5f80", k)))
        g.add_color_stop_rgba(1, *hexc(lerp_hex("#7fbccb", "#123c5a", k)))
        c.set_source(g)
        c.fill()
        c.save()
        rounded_rect(c, x - hw + 8, top, 2 * hw - 16, bot - top, 18)
        c.clip()
        for j, (dx, dy) in enumerate(((-18, 100), (19, 196), (-16, 288))):
            still = ease(prog(t, PRESS + 0.1, PRESS + 1.0))
            w_ = (1 - still)
            bubbles.draw(c, st, x + dx + 7 * w_ * math.sin(t * 2.9 + j + i), top + dy - 24 + 17 * w_ * math.sin(t * 1.7 + 2 * j + i), 0.36, ang=0.5 * math.sin(j * 2.3 + i) + 0.2 * w_ * math.sin(t * 3 + j),
                         walk=w_, phase=t * 5 + j, grip=still, sleepy=0.8 * still, squeeze=k)
        for j in range(5):
            yb = bot - ((t * 60 + j * 70 + i * 31) % (bot - top))
            c.arc(x - 40 + 20 * j, yb, 3.5 * (1 - 0.6 * k), 0, TAU)
            c.set_source_rgba(1, 1, 1, 0.5)
            c.set_line_width(1.6)
            c.stroke()
        c.restore()
        c.rectangle(x - hw + 24, top + 18, 13, bot - top - 36)
        c.set_source_rgba(1, 1, 1, 0.35)
        c.fill()
        steel(x - hw, top - 18, 2 * hw, 40, 9)
        steel(x - hw, bot - 22, 2 * hw, 48, 9)
        for dx in (-hw + 18, hw - 18):                       # bolts
            c.arc(x + dx, top + 2, 8, 0, TAU)
            c.set_source_rgba(*hexc("#4b565d"))
            c.fill()
        c.arc(x, 850, 80, 0, TAU)                            # the gauge
        c.set_source_rgba(*hexc("#6d5a34"))
        c.fill()
        c.arc(x, 850, 70, 0, TAU)
        c.set_source_rgba(*hexc("#fbf6e9"))
        c.fill()
        for j in range(11):
            a = math.pi * 0.80 + j / 10 * math.pi * 1.40
            c.move_to(x + math.cos(a) * 62, 850 + math.sin(a) * 62)
            c.line_to(x + math.cos(a) * (46 if j % 5 == 0 else 53), 850 + math.sin(a) * (46 if j % 5 == 0 else 53))
            c.set_source_rgba(*UI_INK, 0.8)
            c.set_line_width(3.4)
            c.stroke()
        a = math.pi * 0.80 + min(1.0, k + 0.012 * math.sin(t * 19 + i) * (k > 0.03)) * math.pi * 1.40
        c.move_to(x - math.cos(a) * 14, 850 - math.sin(a) * 14)
        c.line_to(x + math.cos(a) * 52, 850 + math.sin(a) * 52)
        c.set_source_rgba(*hexc("#b8402f"))
        c.set_line_width(7)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()
        c.arc(x, 850, 9, 0, TAU)
        c.fill()

    cam_l = keyed_cam([(A0 - 0.1, 1.40, 540, 1120), (SEV + 0.3, 1.34, 540, 1120), (PRESS + 0.1, 1.0, 540, 1130)])

    def s_lab(c, t, ctx):
        c.save()
        cam_l(t).apply(c)
        paint(c, sc.lab())
        c.move_to(-20, 960)                                  # the air line from the diving tank
        c.curve_to(60, 1000, 130, 960, 246, 962)
        c.line_to(834, 962)
        c.set_source_rgba(*hexc("#2f3a40"))
        c.set_line_width(13)
        c.stroke()
        hot = ease(prog(t, SAME - 0.1, SAME + 0.3))
        if hot > 0:
            g = cairo.RadialGradient(834, 1180, 60, 834, 1180, 290)
            g.add_color_stop_rgba(0, 1, 0.82, 0.4, 0.75 * hot)
            g.add_color_stop_rgba(1, 1, 0.82, 0.4, 0)
            c.set_source(g)
            c.arc(834, 1180, 290, 0, TAU)
            c.fill()
        for i, (x, d) in enumerate(DEPTHS):
            chamber(c, t, x, d, i)
        c.restore()
        for i, (x, d) in enumerate(DEPTHS):
            label(c, f"{d:,} m", x, 1432, window(t, PRESS - 0.3 + 0.08 * i, V0 + 0.1, 0.25, 0.01), size=36)
        label(c, "nobody has watched a louse that deep", CX, 500, window(t, A0, PRESS - 0.15, 0.2, 0.15), size=40)
        label(c, "ten minutes each, in sea water", CX, 500, window(t, PRESS - 0.05, V0 + 0.1, 0.2, 0.01), size=40)

    tl.add(s_lab, A0, V0 + 0.05, transition="cut")

    # ---------- all 75
    ICON = {}

    def icon(dead, f):
        """One small louse, painted once per pose (75 on screen)."""
        if (dead, f) not in ICON:
            s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 200, 200)
            cc = cairo.Context(s)
            cc.scale(2, 2)
            bubbles.draw(cc, st, 50, 49, 0.36, walk=0 if dead else 1, phase=f * math.pi / 4, grip=1 if dead else 0, blink=dead, happy=0 if dead else 1)
            if dead:
                cc.set_operator(cairo.OPERATOR_ATOP)
                cc.set_source_rgba(*hexc("#b9b3a6")[:3], 0.80)
                cc.paint()
            ICON[(dead, f)] = s
        return ICON[(dead, f)]
    DEAD = {6, 19, 33, 47, 58, 70}
    LIVED = q["lived"].word("survived")

    def s_lived(c, t, ctx):
        card(c)
        for i in range(75):
            row, col = divmod(i, 10)
            n = 10 if row < 7 else 5
            x, y = 540 + (col - (n - 1) / 2) * 82, 468 + row * 96
            dead = i in DEAD
            kd = ease(prog(t, LIVED - 0.45, LIVED + 0.1)) if dead else 0.0
            b = 0 if dead and kd > 0.3 else 1
            c.save()
            c.translate(x, y - 5 * b * abs(math.sin(t * 6 + i * 1.7)))
            c.rotate((0.5 if kd > 0.5 else 0.10 * math.sin(t * 5 + i)) if b or kd > 0.5 else 0)
            c.scale(0.5, 0.5)
            c.set_source_surface(icon(False, int(t * 9 + i) % 4), -100, -100)
            c.paint_with_alpha(1 - kd)
            if kd > 0:
                c.set_source_surface(icon(True, 0), -100, -100)
                c.paint_with_alpha(kd)
            c.restore()
        c.restore()
        label(c, "6 of the 75 did not", CX, 480, window(t, LIVED - 0.1, H0 + 0.1, 0.2, 0.01), size=40)

    tl.add(s_lived, V0, H0 + 0.05, transition="cut")

    # ---------- how: an idea, on paper
    N0 = q["end"].start
    HOW, KNOWN = q["how"].word("Exactly"), q["how"].word("known")

    def s_how(c, t, ctx):
        card(c)
        k = ease(prog(t, H0 - 0.05, H0 + 0.35))
        zz = lerp(2.35, 2.75, prog(t, H0, N0))
        bubbles.draw(c, st, 540, 830, zz * lerp(0.75, 1.0, back_out(k)), phase=t * 1.3, shine=1.0, blink=blinking(t, 0.3, 2.9), look=(0.5 * math.sin(t * 1.7), -0.3),
                     happy=0.7, ang=0.04 * math.sin(t * 1.5))
        for i, (x, y, s, a0) in enumerate(((190, 560, 150, -0.2), (890, 600, 170, 0.18), (170, 1060, 130, 0.1), (905, 1075, 140, -0.12))):
            p = back_out(prog(t, H0 + 0.15 + 0.18 * i, H0 + 0.5 + 0.18 * i))
            if p > 0.05:                                     # (a near-zero scale makes cairo fail)
                c.save()
                c.translate(x, y + 10 * math.sin(t * 2 + i))
                c.rotate(a0 + 0.05 * math.sin(t * 1.6 + i))
                c.scale(p, p)
                tx.center(c, "?", 0, s * 0.35, s, hexc("#b98a4e"), bold=True, alpha=0.75)
                c.restore()
        c.restore()
        label(c, "one idea: her scales work like armour", CX, 505, window(t, H0 + 0.1, N0 + 0.1, 0.3, 0.01), size=40)

    tl.add(s_how, H0, N0 + 0.05, transition="cut")

    # ================================================================== B. back on land
    LND, LICE, FLIP, LEGG = (q["end"].word(w) for w in ("land", "lice", "flippers", "eggs"))
    Y1 = q["end"].end + 1.0
    EX, EY, ES = 335, 1395, 1.0
    cam_z = keyed_cam([(N0 - 0.1, 1.05, 540, 1180), (LND, 1.06, 540, 1180), (LICE + 0.5, 1.12, 540, 1200), (Y1 + 0.1, 1.16, 540, 1205)])

    def s_home(c, t, ctx):
        cam = cam_z(t)
        c.save()
        cam.apply(c)
        paint(c, sc.beach())
        sc.surf(c, t)
        stop = LND + 0.15
        n_end = 2.0
        rate = n_end / (stop - N0 + 0.1)
        ph = min(n_end, (t - N0 + 0.1) * rate)
        go = 1 - ease(prog(t, stop - 0.35, stop + 0.1))
        edge = lerp(330, 110, ease(prog(t, N0, LICE + 0.4))) + 26 * math.sin(t * 1.4)
        sc.wash(c, t, edge, side=-1)
        rest = ease(prog(t, stop - 0.2, stop + 0.4))
        crawl = ph if rest < 1 else None
        x = EX if crawl is not None else EX + potato.STRIDE * potato.body_len(1.0) * n_end * ES
        kw = dict(crawl=crawl, go=max(0.001, go)) if crawl is not None else {}
        seal(c, t, x, EY, ES, grow=1.0, coat=1.0, raise_=lerp(0.45, 0.62, rest), yaw=lerp(0.88, 0.45, ease(prog(t, LND - 0.1, LICE))), wet=0.8, happy=0.9, **kw)
        wl = lerp(1385, 1450, ease(prog(t, N0, LND - 0.2)))
        if t < LND:
            sc.wash(c, t, edge, side=-1, over=wl)
        tip = cam.screen(*potato.hind_tip(x, EY, ES, grow=1.0, k=0.5, **kw))
        c.restore()
        la = window(t, LICE - 0.25, Y1 + 0.2, 0.45, 0.01)
        L = (540, 800, 232)

        def inner(cc):
            skin_in_lens(cc, L, "silver", 0.80)
            lay = ease(prog(t, LEGG - 0.2, LEGG + 0.4))
            for i, (dx, dy) in enumerate(((-18, 196), (104, 146), (164, 34))):
                glued(cc, L[0] + dx, L[1] + dy, 1.35, "silver", t, i, prog(t, LEGG - 0.1 + 0.3 * i, LEGG + 0.25 + 0.3 * i))
            louse(cc, t, L[0] - 34, L[1] + 14 - 52 * lay + 5 * math.sin(t * 1.9), 1.42, walk=0.5, phase=t * 3, ang=0.05, happy=1)
        lens_on(c, t, L, tip, inner, la)

    tl.add(s_home, N0, Y1 + 0.1, transition="cut")

    # ================================================================== end card
    def s_end(c, t, ctx):
        card(c)
        ta = ease(prog(t, Y1 + 0.1, Y1 + 0.5))
        potato.draw(c, st, 690, 690, 0.92, grow=1.0, coat=1.0, raise_=0.5, yaw=0.42, breathe=math.sin(t * 1.7), tail=t, blink=blinking(t, 0.4, 3.3), happy=0.9)
        bubbles.draw(c, st, 235, 565 + 4 * math.sin(t * 2), 1.1, phase=t * 1.4, blink=blinking(t, 0.9, 3.0), happy=0.9)
        sub = hexc("#8a5a3a")
        tx.center(c, "Lepidophthirus macrorhini", CX, 850, 62, INK, alpha=ta, italic=True)
        tx.center(c, "the louse of the southern elephant seal", CX, 910, 38, sub, alpha=ta * 0.9, italic=True)
        brand_plate(c, CX, 1130, ease(prog(t, Y1 + 0.2, Y1 + 0.7)))
        c.restore()

    tl.add(s_end, Y1, DUR + 0.1, transition="cut")

    # ================================================================== audio
    moods = [(0.0, "wonder"), (B0, "cozy"), (U0, "playful"), (E0, "curious"), (T0, "cozy"), (C0, "playful"), (D0, "curious"), (I0, "cozy"),
             (S0, "wonder"), (K0, "playful"), (W0, "quiet"), (G0, "mystery"), (A0, "curious"), (V0, "playful"), (H0, "mystery"), (N0, "finale")]
    make_audio = episode_audio(DUR, Q, SCRIPT, SFX, track, moods)
    return tl, ctx, make_audio, Q


LOOK = ["teaser", "flipper", "beach", "potato", "pup", "bubbles", "lives", "water", "lay", "hatch", "weeks", "months", "cross", "dig", "blood",
        "eggs", "milk", "fat", "coat", "swim", "leaves", "wading", "away", "holding", "slow", "breathes", "deep", "two_km", "squeeze", "lab", "same",
        "survived", "how", "land", "lice", "end"]


def look_times(Q):
    q = Q
    return dict(zip(LOOK, [
        0.0, q["ride"].word("flipper"), q["beach"].word("far"), q["potato"].word("Potato") + 0.6, q["potato"].word("pup") + 0.25, q["bubbles"].word("Bubbles") + 0.6,
        q["bubbles"].end, q["eggs"].word("water"), q["eggs"].word("lay") + 0.35, q["eggs"].end + 0.5, q["stay"].word("weeks") + 0.3, q["stay"].end,
        q["cross"].word("crawls") + 0.4, q["dig"].word("layer"), q["dig"].word("blood") + 0.3, q["dig"].end + 0.4, q["milk"].word("triples") - 0.1,
        q["milk"].word("milk") + 0.2, q["milk"].word("black") + 0.2, q["milk"].end + 0.2, q["sea"].word("leaves"), q["sea"].end, q["cling"].word("too"),
        q["cling"].word("holding") + 0.7, q["slow"].word("slows") + 0.9, q["slow"].end, q["deep"].word("elephant"), q["deep"].end + 0.2,
        q["press"].word("harder"), q["lab"].word("seventy-five") + 0.5, q["lab"].end, q["lived"].end + 0.3, q["how"].end, q["end"].word("land") - 0.1,
        q["end"].end, q["end"].end + 3.0]))


def key_times(Q):
    return list(look_times(Q).values())


def main():
    """`python -m episodes.<pkg>.episode stills|look|render|captions|check` — same as `python -m engine.ep <cmd> <ep>`."""
    from engine.ep import episode_main
    episode_main(__file__)


if __name__ == "__main__":
    main()
