"""Episode 024 — Acorn and Cinnamon: a fly that gives up her wings for a deer, and then, it seems, some of her sight.

Settings:
  W  the edge of a wood in the Tuscan hills (scenery.wood_edge), Cinnamon side on. Late summer, later winter, then late summer again
  T  a twig at the ked's scale (scenery.twig): Acorn waits
  F  inside the coat (scenery.fur): one hair is about 12 px, Acorn 400 px
  G  fallen leaves at the same scale (scenery.ground): the dark case, then the new fly
  paper for the size, the gene measurement and the researchers' idea
On the deer Acorn is a speck, shown through the glass (kit.lens) at one magnification. Scientific names on the end card only.
Run:
    .venv/Scripts/python -m engine.ep look e024
"""
import math
import os

import cairo

from characters import acorn
from characters import cinnamon as ci
from engine import backgrounds as bg
from engine import style as styles
from engine import text as tx
from engine.core import TAU, back_out, clamp, ease, ease_in, ellipse, hexc, lerp, prog, rounded_rect, window
from engine.kit import blinking, brand_plate, card, episode_audio, keyed_cam, lens_on, paint
from engine.scene import Timeline, label, tag
from engine.voice import narrate
from episodes.e024_deer_ked import art
from episodes.e024_deer_ked import scenery as sc
from episodes.e024_deer_ked.script import SCRIPT, SFX

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = "024-the-fly-that-gives-up-her-wings"
INK = hexc("#3a2a1a")
SUB = hexc("#8a5a3a")
CX = 540
TOP = 535                      # top labels, scene coords (screen + 170)
GY = sc.EDGE_GROUND
DX, DS = 455, 1.2              # where Cinnamon stands, her size
KED = 2.15                     # Acorn in the fur, on the twig, on the ground
MAG = 0.68                     # every lens: the fur world at this scale
LENS = (540, 1232, 214)


def shiver(t, t0, d=0.6):
    return window(t, t0, t0 + d, 0.08, 0.25)


def build(style_name):
    st = styles.get(style_name)
    TEASER = 0.9
    track, Q, caps, end = narrate(SCRIPT, os.path.join(HERE, "voice_cache"), t0=TEASER + 0.15)
    q = Q
    DUR = end + 4.9
    tl = Timeline(DUR, captions=caps)
    ctx = {"style": st, "vignette": bg.vignette(), "watermark": True, "fade_in": 0.0}

    def ked(c, x, y, s, t, seed=0.0, **kw):
        kw.setdefault("blink", blinking(t, 0.9 + seed, 3.3))
        acorn.draw(c, st, x, y, s, **kw)

    def deer(c, t, x=DX, y=GY, s=DS, **kw):
        kw.setdefault("blink", blinking(t, 0.2, 3.1))
        kw.setdefault("ear", 0.7 * math.sin(t * 1.7) * max(0.0, math.sin(t * 0.9)))
        kw.setdefault("ear2", 0.8 * max(0.0, math.sin(t * 1.25 + 2)))
        kw.setdefault("tail", math.sin(t * 5) * max(0.0, math.sin(t * 0.8 + 1)))
        ci.draw(c, st, x, y, s, t=t, breathe=math.sin(t * 2.1), **kw)

    def in_lens(c, L=LENS, close=0.0, at=(0, 0)):
        """The lens view: from here on draw in fur coords, with Acorn at (540, 1000). close 0..1 moves in on the point `at`."""
        c.translate(L[0], L[1])
        z = MAG * lerp(1, 1.95, close)
        c.scale(z, z)
        c.translate(-lerp(540, at[0], close), -lerp(1000, at[1], close))

    def lens_fur(c, season="late"):
        c.set_source_surface(sc.fur(season), 0, -300)
        c.paint()

    def speck(c, x, y, fly=0.0, t=0.0, s=1.0):
        """Acorn at (nearly) her real size on the deer."""
        if fly > 0:
            for m in (-1, 1):
                ellipse(c, x + m * 7 * s, y - 3 * s, 8 * s, (2 + 3 * abs(math.sin(t * 60))) * s, m * 0.5)
                c.set_source_rgba(1, 1, 1, 0.75)
                c.fill()
        ellipse(c, x, y, 5.5 * s, 8 * s, 0.2)
        c.set_source_rgba(*hexc("#2e180c"))
        c.fill()

    # ================================================================== 1. the hook: her head, the glass, and two wings coming off
    A0 = q["acorn"].start - 0.35
    G1, G2 = q["hook"].word("gives"), q["hook"].word("wings") + 0.12
    cam_h = keyed_cam([(0, 1.40, 700, 862), (A0, 1.62, 722, 846)])
    HKED = (DX + 205 * DS, GY - 556 * DS)                     # on her neck, above the glass
    LFRONT = [(395, 560, 620, 26), (700, 620, 640, -30)]

    def s_hook(c, t, ctx):
        cam = cam_h(t)
        c.save()
        cam.apply(c)
        paint(c, sc.wood_edge("late"))
        deer(c, t, twitch=shiver(t, G2 + 0.5), look=(0.5 * math.sin(t * 0.9), 0.1))
        c.restore()
        kx, ky = cam.screen(*HKED)
        speck(c, kx, ky)

        def inner(c):
            in_lens(c)
            lens_fur(c)
            s = 1.95
            jolt = sum(10 * math.sin((t - g) * 40) * window(t, g, g + 0.3, 0.02, 0.2) for g in (G1, G2))
            ked(c, 540 + jolt, 1000, s, t, wings=(float(t < G1), float(t < G2)), spread=0.28 * window(t, -1, G2, 0.5, 0.2) * (0.6 + 0.4 * math.sin(t * 9)),
                shadow=1, walk=t * 1.1, step=0.25 + 0.5 * prog(t, G2 + 0.8, G2 + 1.4), look=(0.5 * math.sin(t * 1.3), -0.2), happy=0.7)
            art.shed(c, st, 540, 1000, s, -1, (t - G1) / 1.5)
            art.shed(c, st, 540, 1000, s, 1, (t - G2) / 1.5)
            sc.fur_front(c, t, LFRONT)
        lens_on(c, t, LENS, (kx, ky), inner, 1.0)
        label(c, "a one-way flight", CX, TOP, window(t, -1, 2.6, 0.01, 0.3), size=44)
        label(c, "only two stubs are left", CX, TOP, window(t, 2.7, A0 + 0.1, 0.3, 0.01), size=38)
    tl.add(s_hook, 0, A0, transition="cut")

    # ================================================================== 2. Acorn on a twig, and how small she is
    RICE0 = q["acorn"].word("fly") - 0.22
    W0, P0 = q["wait"].start - 0.25, q["people"].start - 0.3
    cam_t = keyed_cam([(A0, 1.0, 540, 1130), (RICE0 + 0.2, 1.12, 540, 1060)])
    BIG = q["wait"].word("big")
    cam_w = keyed_cam([(W0, 1.08, 540, 1080), (P0, 1.16, 540, 1060)])

    def twig_world(c, t, dark=None):
        paint(c, sc.twig_back())
        if dark is not None:
            art.big_dark(c, dark, 1130, 1.0, 0.9)
        sw = sc.twig(c, t, shade=0.0 if dark is None else prog(dark, 1500, 600))
        sc.bud(c, 828 + sw(330), 425, 0.72, 0.62)
        sc.lichen(c, 400 + sw(400), 1790)
        return sw

    def s_acorn(c, t, ctx):
        c.save()
        cam_t(t).apply(c)
        sw = twig_world(c, t)
        up = ease(prog(t, A0, A0 + 1.5))
        y = lerp(1170, 1030, up)
        ked(c, 540 + sw(y), y, 2.0, t, shadow=0.7, wings=(1, 1), walk=t * 1.5, step=0.8 * (1 - up) + 0.04, look=(0.6 * math.sin(t * 1.1), 0), happy=0.9,
            spread=0.1 + 0.1 * math.sin(t * 5) * window(t, A0 + 1.4, RICE0, 0.2, 0.2))
        c.restore()
        tag(c, "Acorn", CX, 760, window(t, q["acorn"].word("Acorn") - 0.1, RICE0 + 0.05, 0.25, 0.01), size=52, sub="a deer ked")
    tl.add(s_acorn, A0 - 0.1, RICE0 + 0.1, transition="cut")

    def push(c, t, t0, t1, dz, fy):
        """A slow push-in on a paper card, so the sheet is never dead still."""
        z = 1 + dz * prog(t, t0, t1)
        c.translate(540, fy)
        c.scale(z, z)
        c.translate(-540, -fy)

    def ruler(c, x, y0, y1, k):
        """A measuring line that grows."""
        if k <= 0:
            return
        m, h = (y0 + y1) / 2, (y1 - y0) / 2 * k
        c.set_source_rgba(*SUB[:3], 0.9)
        c.set_line_width(5)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(x, m - h)
        c.line_to(x, m + h)
        for yy in (m - h, m + h):
            c.move_to(x - 16, yy)
            c.line_to(x + 16, yy)
        c.stroke()

    def s_rice(c, t, ctx):
        """To scale, 82 px to the mm: a 7 mm grain of rice beside a 3.5 mm ked."""
        card(c)
        push(c, t, RICE0, W0, 0.07, 800)
        MM, MID = 82, 800
        half, r_ = q["acorn"].word("half"), q["acorn"].word("rice")
        s = 3.5 * MM / 200
        bottom = MID + 3.5 * MM
        ked(c, 722, bottom - 100 * s, s, t, wings=(1, 1), walk=t * 1.2, step=0.15, look=(-0.7, -0.2), happy=0.9, spread=0.1 + 0.08 * math.sin(t * 6))
        kk = back_out(prog(t, r_ - 0.95, r_ - 0.4))
        if kk > 0:
            art.rice(c, st, 290, MID, 7 * MM * kk, 1.3 * (1 - kk))
        ruler(c, 415, MID - 3.5 * MM, bottom, ease(prog(t, r_ - 0.25, r_ + 0.25)))
        ruler(c, 503, MID, bottom, ease(prog(t, half - 0.1, half + 0.35)))
        tx.center(c, "7 mm", 290, 1215, 44, INK, alpha=ease(prog(t, r_ - 0.1, r_ + 0.3)), bold=True)
        tx.center(c, "3.5 mm", 722, 1215, 44, INK, alpha=ease(prog(t, half, half + 0.3)), bold=True)
        c.restore()
    tl.add(s_rice, RICE0, W0 + 0.1, transition="cut")

    def s_wait(c, t, ctx):
        c.save()
        cam_w(t).apply(c)
        k = prog(t, BIG - 0.35, P0 + 0.3)
        sw = twig_world(c, t, dark=lerp(1500, 600, ease(k)) if k > 0 else None)
        turn = ease(prog(t, BIG + 0.05, BIG + 0.7))
        ked(c, 540 + sw(1030), 1030, 2.0, t, shadow=0.7, ang=0.30 * turn, wings=(1, 1), walk=t * 1.4, step=0.05 + 0.5 * window(t, BIG + 0.05, BIG + 0.7, 0.1, 0.1),
            look=(lerp(0.4 * math.sin(t * 0.9), 0.95, turn), -0.1), happy=0.6, spread=0.06 + 0.5 * ease(prog(t, P0 - 0.5, P0 + 0.1)))
        c.restore()
        label(c, "sitting still at the edge of a wood", CX, TOP, window(t, q["wait"].start + 0.1, BIG + 0.5, 0.3, 0.3), size=38)
    tl.add(s_wait, W0, P0 + 0.1, transition="cut")

    # ================================================================== 3. a person, by mistake
    C0 = q["cinnamon"].start - 0.35
    HIT, MIS = P0 + 0.95, q["people"].word("mistake")
    PX, PY, PS = 540, 838, 1.08
    PLENS = (375, 1265, 185)

    def s_person(c, t, ctx):
        c.save()
        z = 1 + 0.07 * prog(t, P0, C0)
        c.translate(540, 1000)
        c.scale(z, z)
        c.translate(-540, -1000)
        c.save()                                             # still walking toward us until the sting of the landing
        c.translate(540, 1130)
        zz = 1.18 + 0.10 * ease(prog(t, P0 - 0.6, MIS))
        c.scale(zz, zz)
        c.translate(-540, -1130)
        paint(c, sc.wood_edge("late"))
        c.restore()
        c.set_source_rgba(1, 0.97, 0.88, 0.22)               # the wood lies far behind her
        c.paint()
        notice = ease(prog(t, MIS - 0.1, MIS + 0.3))
        bob = 7 * math.sin(t * 6.2) * (1 - 0.8 * prog(t, HIT, HIT + 0.6))
        art.walker(c, st, PX, PY + bob, PS, t, blink=blinking(t, 0.3, 2.9), look=(0.95 * notice, 0.7 * notice), wide=0.9 * notice,
                   mouth="o" if notice > 0.5 else "smile", ang=0.05 * notice)
        c.restore()
        Z = lambda x, y: (540 + (x - 540) * z, 1000 + (y - 1000) * z)
        tx_, ty_ = Z(PX + art.KED_AT[0] * PS, PY + bob + art.KED_AT[1] * PS)
        k = ease(prog(t, P0, HIT))
        px, py = lerp(1120, tx_, k), lerp(620, ty_, k) - 120 * math.sin(math.pi * k) + 16 * math.sin(t * 17) * (1 - k)
        speck(c, px, py, fly=1 - k, t=t, s=1.3)

        def inner(c):
            in_lens(c, PLENS)
            c.save()
            c.translate(0, 480)
            art.weave(c)
            c.restore()
            ked(c, 540, 1000, 1.95, t, ang=0.35 * math.sin((t - HIT) * 2.6), wings=(1, 1), walk=t * 2.0, step=0.7, look=(0.9 * math.sin(t * 5), 0),
                happy=0.1, shadow=0.8)
        lens_on(c, t, PLENS, (tx_, ty_), inner, ease(prog(t, HIT + 0.05, HIT + 0.4)))
        label(c, "her bite can leave a mark for weeks", CX, TOP - 5, window(t, HIT + 0.1, C0 + 0.1, 0.3, 0.01), size=38)
    tl.add(s_person, P0, C0 + 0.1, transition="cut")

    # ================================================================== 4. Cinnamon, and the landing
    L0, SLIP = q["land"].start, q["land"].word("slips") - 0.15
    ARR = C0 + 2.1
    LAND = q["land"].word("lands") + 0.15
    cam_c = keyed_cam([(C0, 1.0, 540, 1130), (L0 - 0.5, 1.0, 540, 1130), (LAND, 1.36, 640, 985), (SLIP, 1.46, 640, 990)])
    bp = ci.back_point(DX, GY, DS, 0.94)

    def s_cinnamon(c, t, ctx):
        cam = cam_c(t)
        c.save()
        cam.apply(c)
        paint(c, sc.wood_edge("late"))
        x, feet, nod = ci.walk(t, C0 - 0.6, ARR, -190, DX, DS)
        alert = window(t, LAND, SLIP + 0.5, 0.15, 0.3)
        deer(c, t, x=x, feet=feet, nod=nod, twitch=shiver(t, LAND, 0.8), ear=-0.8 * alert + 0.7 * window(t, ARR + 0.2, ARR + 0.8, 0.15, 0.2) * math.sin(t * 14),
             look=(-0.8 * alert, -0.2 * alert))
        c.restore()
        tag(c, "Cinnamon", clamp(x - 10, 250, 445), 795, window(t, q["cinnamon"].word("Cinnamon") - 0.05, q["cinnamon"].end + 0.05, 0.25, 0.25), size=52,
            sub="a red deer")
        k = prog(t, LAND - 1.15, LAND)
        if k > 0:
            gx, gy = cam.screen(*bp)

            def path(u):
                return lerp(90, gx, u) + 46 * math.sin(u * 9) * (1 - u), lerp(720, gy, ease(u)) - 150 * math.sin(math.pi * u)
            for i in range(1, 9):
                u = k - i * 0.035
                if 0 < u and k < 1:
                    c.arc(*path(u), 3.4 * (1 - i / 10), 0, TAU)
                    c.set_source_rgba(0.25, 0.13, 0.06, 0.5 * (1 - i / 9))
                    c.fill()
            speck(c, *path(k), fly=1 - k, t=t, s=1.3)

            def inner(c):
                in_lens(c)
                lens_fur(c)
                ked(c, 540, 1000, 1.95, t, wings=(1, 1), spread=0.5 * (1 - prog(t, LAND + 0.1, LAND + 0.6)), walk=t * 1.2, step=0.5, shadow=1, happy=0.9)
                sc.fur_front(c, t, LFRONT)
            lens_on(c, t, LENS, (gx, gy), inner, ease(prog(t, LAND, LAND + 0.3)))
    tl.add(s_cinnamon, C0, SLIP + 0.1, transition="cut")

    # ================================================================== 5. in the coat: slipping in, the wings break, climbing
    H0 = q["hold"].start - 0.2
    BR1, BR2 = q["wings"].word("break"), q["wings"].word("base") - 0.1
    E0 = q["easy"].start - 0.2
    MV = q["easy"].word("easier")
    LEND = q["land"].end
    FRONT = [(150, 420, 700, 30), (292, 560, 660, -26), (420, 640, 560, 34), (655, 600, 620, -30), (760, 480, 700, 24), (905, 560, 640, -34), (345, 1120, 560, 30),
             (735, 1080, 600, -24), (1010, 800, 640, 20), (60, 900, 640, -18)]

    def climb(t):
        """How far up the coat she has gone, in px."""
        return 210 * ease(prog(t, SLIP - 0.3, LEND + 0.2)) + 900 * ease(prog(t, MV - 0.5, H0 + 0.5))

    def fur_world(c, t, season, off):
        c.set_source_surface(sc.fur(season), 0, -880 + off)
        c.paint()
        sc.fur_shade(c, 540, 1010)

    def s_coat(c, t, ctx):
        z = lerp(1.06, 1.0, ease(prog(t, SLIP, BR1))) + 0.12 * window(t, BR1 - 0.5, E0 + 0.2, 0.6, 0.6)
        c.save()
        c.translate(540, 1020)
        c.scale(z, z)
        c.translate(-540, -1020)
        off = climb(t)
        fur_world(c, t, "late", off * 0.8)
        slip = ease(prog(t, SLIP, LEND + 0.1))
        fast = window(t, MV - 0.3, H0 + 0.2, 0.3, 0.3)
        tug = window(t, BR1 - 0.8, BR1, 0.3, 0.02) + window(t, BR1 + 0.25, BR2, 0.2, 0.02)
        jolt = sum(13 * math.sin((t - b) * 42) * window(t, b, b + 0.3, 0.02, 0.22) for b in (BR1, BR2))
        x = 540 + jolt + 26 * math.sin(off * 0.011) * fast
        y = lerp(1165, 1000, slip)
        move = max(fast, 1 - prog(t, LEND, LEND + 0.3))
        ked(c, x, y, KED, t, ang=0.10 * math.sin(off * 0.013) * (fast + 1 - slip) + 0.05 * math.sin(t * 13) * tug,
            wings=(float(t < BR1), float(t < BR2)), spread=0.05 + 0.5 * tug * (0.6 + 0.4 * math.sin(t * 15)), walk=off / 82 + t * 0.15, step=lerp(0.06, 1.0, move),
            shadow=1, look=(0.5 * math.sin(t * 1.4) * (1 - tug), -0.2 - 0.3 * fast), happy=0.8)
        art.shed(c, st, 540, 1000, KED, -1, (t - BR1) / 1.5)
        art.shed(c, st, 540, 1000, KED, 1, (t - BR2) / 1.5)
        hairs = []
        for hx, hy, L, dx in FRONT:                          # the near hairs stream past faster than the far ones
            yy = (hy + off * 1.15 + 900) % 2300 - 900
            away = 60 * math.exp(-((yy + L / 2 - 1000) / 520) ** 2) * (1 if hx > 540 else -1)
            keep = slip if 380 < hx < 700 else 1.0           # the middle ones close over her as she slips in
            hairs.append((hx + away * (0.25 + 0.75 * fast), yy - 900 * (1 - keep), L, dx))
        sc.fur_front(c, t, hairs)
        c.restore()
        label(c, "a flat body fits between the hairs", CX, TOP, window(t, E0 + 0.35, H0 + 0.1, 0.3, 0.01), size=38)
    tl.add(s_coat, SLIP, H0 + 0.1, transition="cut")

    # ================================================================== 6. grooming
    B0 = q["blood"].start - 0.25
    CLAW = q["hold"].word("claws")
    cam_g = keyed_cam([(H0, 1.20, 450, 985), (B0, 1.34, 440, 985)])

    def s_groom(c, t, ctx):
        cam = cam_g(t)
        c.save()
        cam.apply(c)
        paint(c, sc.wood_edge("late"))
        sc.foliage(c, 590, 800, 190, 105)                      # leaves, not bright sky, behind the curve of her neck
        nib = math.sin(t * 15)
        deer(c, t, groom=True, nod=0.35 * nib * (0.6 + 0.4 * math.sin(t * 2.3)), mouth=0.35 + 0.3 * nib, twitch=0.3, look=(-0.3, 0.5))
        c.restore()
        gx, gy = cam.screen(*ci.back_point(DX, GY, DS, 0.72))
        gy += 26
        speck(c, gx, gy, s=1.2)
        pull = math.sin(t * 15) * 0.5 + 0.5 * math.sin(t * 8.3)

        def inner(c):
            near = ease(prog(t, CLAW - 0.55, CLAW + 0.05))        # the glass moves in on two of her feet
            in_lens(c, close=near, at=(688, 892))
            lens_fur(c)
            g = ease(prog(t, H0 + 0.4, CLAW - 0.3))
            c.set_source_rgba(0.16, 0.07, 0.03, 0.45 * near)     # the other hairs step back
            c.paint()
            for i, side in ((0, 1), (1, 1), (0, -1), (1, -1)):     # each foot has closed its two hooks round one hair
                (fx, fy), (vx, vy) = acorn.foot(i, side, g)
                hx, hy = 540 + 1.95 * (fx + vx * 11), 1000 + 1.95 * (fy + vy * 11)
                b = 26 * pull * (1 if i else -1)
                sc.one_hair(c, (hx + b + 22, hy - 330, hx + b * 0.7 + 8, hy - 110, hx - b * 0.1, hy - 40, hx, hy), 13)
                sc.one_hair(c, (hx, hy, hx + b * 0.1, hy + 40, hx - b * 0.7 - 8, hy + 120, hx - b - 18, hy + 340), 13)
            ked(c, 540, 1000, 1.95, t, grip=g, shadow=0.6, look=(0.7, -0.5), happy=0.2)
        lens_on(c, t, LENS, (gx, gy), inner, ease(prog(t, H0 + 0.2, H0 + 0.55)))
        label(c, "two big hooks on every foot", CX, TOP - 32, window(t, CLAW - 0.1, B0 + 0.1, 0.3, 0.01), size=40)
    tl.add(s_groom, H0, B0 + 0.1, transition="cut")

    # ================================================================== 7. blood, and the turn
    T0, S0 = q["turn"].start - 0.3, q["study"].start - 0.06
    BLD = q["blood"].word("blood")
    SIDES = [(160, 380, 700, 30), (930, 500, 700, -30), (110, 1050, 600, 20), (960, 1100, 600, -20)]

    def red(c):
        """The meal, seen through the skin of her belly."""
        g = cairo.RadialGradient(0, 78, 4, 0, 78, 52)
        g.add_color_stop_rgba(0, 0.80, 0.16, 0.13, 0.95)
        g.add_color_stop_rgba(0.7, 0.66, 0.10, 0.09, 0.8)
        g.add_color_stop_rgba(1, 0.66, 0.10, 0.09, 0)
        c.set_source(g)
        ellipse(c, 0, 78, 52, 50)
        c.fill()

    def s_blood(c, t, ctx):
        push = ease(prog(t, T0 - 0.2, S0 - 0.3))
        z = lerp(lerp(1.0, 1.14, prog(t, B0, T0)), 2.5, push)
        c.save()
        c.translate(540, lerp(1020, 1030, push))
        c.scale(z, z)
        c.translate(-540, -lerp(1020, 808, push))
        fur_world(c, t, "late", 300)
        fill = ease(prog(t, BLD, T0 + 0.2))
        sip = window(t, BLD - 0.25, T0 + 0.2, 0.25, 0.3)
        ked(c, 540, 1000 + 4 * math.sin(t * 9) * sip, KED, t, grip=0.35, fed=fill, belly=red, belly_a=0.85 * fill * (1 - 0.5 * push), mouth=0.6 * sip, shadow=1,
            dim=1.2 * ease(prog(t, q["turn"].word("gives") - 0.1, q["turn"].end + 0.1)), look=(0.35 * math.sin(t * 1.2) * push, lerp(-0.6, 0, push)), happy=0.7,
            blink=blinking(t, 0.1, 2.3) if t > T0 else False)
        sc.fur_front(c, t, SIDES + [(330, 620, 700, -20), (752, 560, 720, 18)])
        c.restore()
        label(c, "males drink blood too", CX, TOP, window(t, BLD + 0.05, T0 + 0.05, 0.3, 0.3), size=38)
    tl.add(s_blood, B0, S0 + 0.1, transition="cut")

    # ================================================================== 8. the 2026 study, on paper
    V0 = q["blind"].start - 0.3
    LIVE, HALF = q["study"].word("deer"), q["study"].word("half")
    GEN, SCI = q["study"].word("eyesight"), q["study"].word("scientists")

    def s_study(c, t, ctx):
        card(c)
        push(c, t, S0, V0, 0.08, 820)
        a1, a2 = 1.0, float(t > LIVE - 1.0)
        tx.center(c, "how active the eyesight genes are", CX, 400, 44, INK, alpha=ease(prog(t, GEN - 0.1, GEN + 0.3)), bold=True)
        top, bh, bw = 915, 285, 190
        for x, a, wing, name in ((300, a1, 1, "before landing"), (780, a2, 0, "living on a deer")):
            if a <= 0:
                continue
            # the first is there from the cut; the second walks in from the right and loses her wings where she stops
            go = ease(prog(t, S0 - 0.5, S0 + 0.9)) if wing else ease(prog(t, LIVE - 1.0, LIVE))
            kx = lerp(400, 540, go) - 240 * ease(prog(t, LIVE - 1.25, LIVE - 0.45)) if wing else lerp(1260, x, go)
            turn = (1.2 if wing else -1.35) * window(go, 0.02, 0.98, 0.2, 0.2)
            LOSE = LIVE + 0.08
            w_ = 1.0 if wing or t < LOSE else 0.0
            c.push_group()
            ked(c, kx, 640, 1.18, t, seed=wing, ang=turn, wings=(w_, w_), walk=t * 1.2 + go * 5, step=max(0.15, window(go, 0.02, 0.98, 0.1, 0.1)),
                look=((0.5 if wing else -0.5) + 0.2 * math.sin(t), 0.4), happy=0.8, dim=0 if wing else 1.2 * ease(prog(t, HALF - 0.6, HALF + 0.3)),
                spread=0.10 + 0.10 * math.sin(t * 5))
            if not wing:
                k = prog(t, LOSE, LOSE + 0.65)
                if 0 < k < 1:                                # they drop a little way and are gone before they reach the name
                    for m in (-1, 1):
                        acorn.draw_wing(c, st, kx + m * (40 + 46 * ease(k)), 623 + 46 * k * k, 1.0, m, -m * (0.35 + 0.7 * k), clamp((1 - k) * 2.2))
            tx.center(c, name, kx if wing else x, 868, 42, INK, bold=True, alpha=ease(prog(t, SCI, SCI + 0.3)) if wing else ease(prog(t, LIVE - 0.1, LIVE + 0.25)))
            c.pop_group_to_source()
            c.paint_with_alpha(a)
            b = ease(prog(t, GEN - 0.2 + (0 if wing else 0.15), GEN + 0.45))
            if b > 0:
                rounded_rect(c, x - bw / 2, top, bw, bh, 26)
                c.set_source_rgba(*hexc("#e2cda4")[:3], 0.75 * b)
                c.fill_preserve()
                c.set_source_rgba(*hexc("#8a6a44")[:3], b)
                c.set_line_width(4)
                c.stroke()
                lev = (1.0 if wing else lerp(1.0, 0.5, ease(prog(t, HALF - 0.75, HALF + 0.15)))) * b
                c.save()
                rounded_rect(c, x - bw / 2 + 8, top + 8, bw - 16, bh - 16, 20)
                c.clip()
                h = (bh - 16) * clamp(lev)
                g = cairo.LinearGradient(0, top, 0, top + bh)
                g.add_color_stop_rgb(0, *hexc("#f7cf6a")[:3])
                g.add_color_stop_rgb(1, *hexc("#dd8f35")[:3])
                c.set_source(g)
                c.rectangle(x - bw / 2, top + bh - 8 - h, bw, h + 10)
                c.fill()
                for i in range(9 if wing or t < HALF - 0.4 else 4):                # busy sparks, fewer when the genes are less active
                    u = (t * (0.55 if wing else lerp(0.55, 0.3, prog(t, HALF - 0.75, HALF))) + i * 0.37) % 1.0
                    c.arc(x - 70 + (i * 53) % 141 + 5 * math.sin(t * 3 + i), top + bh - 12 - u * h, 6.5, 0, TAU)
                    c.set_source_rgba(1, 0.97, 0.80, 0.9 * math.sin(math.pi * u) * b)
                    c.fill()
                c.restore()
        k = window(t, HALF - 0.2, V0 + 0.3, 0.3, 0.01)
        if k > 0:
            c.set_source_rgba(*SUB[:3], 0.9 * k)
            c.set_line_width(4)
            c.set_dash([12, 10])
            yy = top + bh / 2
            c.move_to(415, yy)
            c.line_to(665, yy)
            c.stroke()
            c.set_dash([])
            tx.center(c, "half", CX, yy - 18, 44, INK, alpha=k, bold=True)
        c.restore()
    tl.add(s_study, S0, V0 + 0.1, transition="cut")

    # ================================================================== 9. she still sees, a little less
    N0 = q["energy"].start - 0.3
    LESS = q["blind"].word("less")

    def s_blind(c, t, ctx):
        z = 1.0 + 0.05 * prog(t, V0, N0)
        c.save()
        c.translate(540, 1200)
        c.scale(z, z)
        c.translate(-540, -1200)
        fur_world(c, t, "late", 360)
        a = (t - V0) * 1.7
        lx, ly = 540 + 250 * math.cos(a), 1120 + 60 * math.sin(a * 1.3)
        g = cairo.RadialGradient(lx, ly, 0, lx, ly, 260)      # sunlight moving over the hairs: her eyes follow it
        g.add_color_stop_rgba(0, 1, 0.88, 0.55, 0.42)
        g.add_color_stop_rgba(1, 1, 0.88, 0.55, 0)
        c.set_source(g)
        c.paint()
        ked(c, 540, 1275, KED, t, ang=0.12 * math.cos(a), grip=0.1, fed=0.5, shadow=1, look=(math.cos(a), -0.5), walk=t * 0.8, step=0.2, happy=0.8, dim=1.2)
        sc.fur_front(c, t, [(160, 380, 700, 30), (320, 900, 700, -20), (765, 860, 720, 18), (930, 500, 700, -30)])
        c.restore()
        k = max(0.01, ease(prog(t, V0 + 0.15, V0 + 0.55)))
        c.save()
        c.translate(540, 795)
        c.scale(k, k)
        c.translate(-540, -795)
        art.ked_view(c, 540, 795, 190, st, t, ease(prog(t, LESS - 0.75, LESS + 0.15)))
        c.restore()
        label(c, "how she may see a deer", CX, TOP, window(t, V0 + 0.4, N0 + 0.1, 0.3, 0.01), size=40)
    tl.add(s_blind, V0, N0 + 0.1, transition="cut")

    # ================================================================== 10. the researchers' idea, on paper
    K0 = q["baby"].start - 0.3
    D1, D2, SV = q["energy"].word("digesting"), q["energy"].word("young"), q["energy"].word("saves")

    def s_energy(c, t, ctx):
        card(c)
        push(c, t, N0, K0, 0.08, 800)
        tx.center(c, "the scientists' idea", CX, 400, 46, INK, alpha=ease(prog(t, N0, N0 + 0.35)), bold=True)
        ked(c, CX, 655 + 6 * math.sin(t * 2.2), 1.65, t, fed=0.4, dim=1.2, walk=t * 1.6, step=0.3, ang=0.06 * math.sin(t * 1.5), look=(0.6 * math.sin(t * 1.6), 0.3), happy=0.8)
        for m in (-1, 1):                                    # energy kept back from the eyes, sent down on each side
            for i in range(5):
                u = (t * 0.75 + i / 5 + (m > 0) * 0.1) % 1.0
                go = ease(prog(t, (D1 if m < 0 else D2) - 0.45, (D1 if m < 0 else D2) + 0.05))
                a = ease(prog(t, SV - 0.2, SV + 0.3) if m < 0 else prog(t, D2 - 0.7, D2 - 0.3)) * math.sin(math.pi * u) ** 0.6
                x0, y0, x2, y2 = CX + m * 50, 560, CX + m * 235, 985
                px = lerp(x0 + m * 70 * u, (1 - u) ** 2 * x0 + 2 * u * (1 - u) * (CX + m * 330) + u * u * x2, go)
                py = lerp(y0 - 30 * u, (1 - u) ** 2 * y0 + 2 * u * (1 - u) * 690 + u * u * y2, go)
                g = cairo.RadialGradient(px, py, 0, px, py, 22)
                g.add_color_stop_rgba(0, 1, 0.86, 0.35, a)
                g.add_color_stop_rgba(0.5, 0.97, 0.72, 0.25, 0.8 * a)
                g.add_color_stop_rgba(1, 0.97, 0.72, 0.25, 0)
                c.set_source(g)
                c.arc(px, py, 22, 0, TAU)
                c.fill()
        for m, T, name in ((-1, D1, "digesting blood"), (1, D2, "having young")):
            art.arrow(c, [(CX + m * 235, 640), (CX + m * 330, 760), (CX + m * 245, 930)], ease(prog(t, T - 0.5, T + 0.05)))
            k = back_out(prog(t, T - 0.15, T + 0.3))
            if k > 0:
                x = CX + m * 225
                tx.center(c, "?", CX + m * 350, 790, 62, SUB, alpha=clamp(k), bold=True)
                if m < 0:
                    art.drop(c, x, 1030 + 5 * math.sin(t * 2.4), 1.05 * k)
                else:
                    acorn.draw_young(c, st, x, 1030 + 5 * math.sin(t * 2.4 + 1), 1.4 * k)
                tx.center(c, name, x, 1170, 40, INK, alpha=clamp(k), bold=True)
        c.restore()
    tl.add(s_energy, N0, K0 + 0.1, transition="cut")

    # ================================================================== 11. one young one at a time
    J0 = q["case"].word("drops") - 0.42

    def s_baby(c, t, ctx):
        z = lerp(1.0, 1.14, ease(prog(t, K0, J0)))
        c.save()
        c.translate(540, 1060)
        c.scale(z, z)
        c.translate(-540, -1060)
        fur_world(c, t, "winter", 420)
        k = ease(prog(t, K0 + 0.15, q["case"].start + 1.1))

        def young(c):
            g = cairo.RadialGradient(0, 76, 5, 0, 76, 60)
            g.add_color_stop_rgba(0, 1, 0.88, 0.66, 0.9)
            g.add_color_stop_rgba(1, 1, 0.80, 0.55, 0)
            c.set_source(g)
            c.arc(0, 76, 60, 0, TAU)
            c.fill()
            acorn.draw_young(c, st, 0, 78 + 1.5 * math.sin(t * 3), lerp(0.34, 0.92, k), 0.06 * math.sin(t * 2.2))
        ked(c, 540, 990, 2.4, t, fed=0.45 + 0.55 * k, belly=young, belly_a=0.96, grip=0.15, shadow=1, dim=1.2, walk=t * 0.7, step=0.12,
            look=(0.4 * math.sin(t * 1.5), 0.3), happy=1.0)
        sc.fur_front(c, t, SIDES, "winter")
        c.restore()
        sc.snow(c, t, 26, 0.55)
        label(c, "fed inside her, on a kind of milk", CX, TOP, window(t, K0 + 0.2, J0 + 0.1, 0.3, 0.01), size=38)
    tl.add(s_baby, K0, J0 + 0.1, transition="cut")

    # ================================================================== 12. winter: it drops, and darkens
    GR = q["case"].word("ground") + 0.28
    HD = q["case"].word("hardens")
    X0 = q["new"].start - 0.35
    DROP = q["case"].word("drops")
    cam_d = keyed_cam([(J0, 1.0, 540, 1130), (GR + 0.1, 1.07, 530, 1085)])

    def s_drop(c, t, ctx):
        c.save()
        cam_d(t).apply(c)
        paint(c, sc.wood_edge("winter"))

        def at(u):
            return ci.walk(u, J0 - 1.4, GR + 1.4, -40, 720, DS)
        x, feet, nod = at(t)
        sc.snow(c, t, 34, 0.45)                               # only behind her: nothing pale in front to hide the drop
        deer(c, t, x=x, feet=feet, nod=nod, winter=1.0, spots=0.0)
        xd = at(DROP)[0] + 10
        k = prog(t, DROP, GR + 0.1)

        def yy(u):
            return lerp(GY - 455, GY + 10, ease_in(u))
        if k > 0:
            for i in range(1, 10):
                yt = yy(k) - 22 - i * 21
                if yt > yy(0):
                    c.arc(xd, yt, 5.5 * (1 - i / 14), 0, TAU)
                    c.set_source_rgba(0.22, 0.13, 0.07, 0.75 * (1 - i / 11))
                    c.fill()
            q = back_out(prog(t, DROP, DROP + 0.18))
            ellipse(c, xd, yy(k), 14 * q, 18 * q)
            c.set_source_rgba(*hexc("#fffaf0"))
            c.fill_preserve()
            c.set_source_rgba(*hexc("#3a2818"))
            c.set_line_width(4)
            c.stroke()
        c.restore()
    tl.add(s_drop, J0, GR + 0.1, transition="cut")

    LX, LY = sc.LAND

    def litter(c, t, warm, grow, z=1.0):
        """Leaves the camera transform on: the caller restores."""
        c.save()
        c.translate(LX, LY)
        c.scale(z, z)
        c.translate(-LX, -LY)
        paint(c, sc.ground("winter"))
        if warm > 0:
            c.set_source_surface(sc.ground("late"), 0, 0)
            c.paint_with_alpha(warm)
        for i, (x, w, lean, u) in enumerate(((150, 50, -330, 0.0), (900, 54, 300, 0.12), (232, 34, 210, 0.25), (1000, 42, -260, 0.05), (40, 40, 160, 0.18))):
            sc.grass(c, x, 1420 - 40 * (i % 2), w, lean, ease(clamp(grow * 1.3 - u)), t + i)
        sc.sunshine(c, warm)

    def s_case(c, t, ctx):
        litter(c, t, 0, 0, lerp(1.0, 1.12, prog(t, GR, X0)))
        f = prog(t, GR, GR + 0.22)
        b = abs(math.sin(math.pi * prog(t, GR + 0.22, GR + 0.6))) * (1 - prog(t, GR + 0.22, GR + 0.6)) * 70
        ellipse(c, LX + 7, LY + 101, 91, 24)
        c.set_source_rgba(0.08, 0.04, 0.02, 0.45 * f)
        c.fill()
        acorn.draw_young(c, st, LX, lerp(LY - 900, LY, ease_in(f)) - b, 2.4, 0.10 + 0.25 * (1 - prog(t, GR, GR + 0.6)),
                         dark=ease(prog(t, HD - 0.15, q["case"].end)))
        c.restore()
        sc.daylight(c, 0, 0.75)
        label(c, "it stays in here all winter", CX, TOP, window(t, HD - 0.2, X0 + 0.1, 0.3, 0.01), size=40)
    tl.add(s_case, GR, X0 + 0.1, transition="cut")

    # ================================================================== 13. a new fly
    F0 = q["end"].start - 0.3
    CL, WG = q["new"].word("climbs"), q["new"].word("wings")

    def s_new(c, t, ctx):
        SUM = q["new"].word("summer")
        warm = ease(prog(t, X0, SUM))
        litter(c, t, warm, prog(t, X0 - 0.1, SUM - 0.1), lerp(1.12, 1.5, ease(prog(t, SUM - 0.3, F0))))
        op = ease(prog(t, CL - 0.35, CL + 0.1))
        out = ease(prog(t, CL - 0.05, CL + 1.05))
        s = lerp(0.74, 1.55, ease(prog(t, CL, CL + 1.2)))
        wake = 0.05 * math.sin(t * 30) * window(t, CL - 0.9, CL, 0.2, 0.1)
        ellipse(c, LX + 7, LY + 101, 91, 24)
        c.set_source_rgba(0.08, 0.04, 0.02, 0.45)
        c.fill()
        op_w = ease(prog(t, WG - 0.75, WG + 0.1))
        beat = window(t, WG + 0.05, F0 + 0.3, 0.1, 0.1)
        acorn.draw_young(c, st, LX, LY, 2.4, 0.10 + wake, dark=1.0, open_=op)
        if out > 0:
            c.save()                                         # she comes up out of the opening: below its edge she is still hidden
            if out < 0.93:
                c.save()                                     # the front curve of the rim, in the case's own frame
                c.translate(LX, LY)
                c.rotate(0.10 + wake)
                c.scale(2.4, 2.4)
                c.move_to(-400, -20)
                c.line_to(-35, -20)
                c.curve_to(-30, -9, 30, -9, 35, -20)
                c.line_to(400, -20)
                c.line_to(400, -600)
                c.line_to(-400, -600)
                c.close_path()
                c.restore()
                c.clip()
            ked(c, LX, lerp(LY + 12, LY - 240, out), s, t, seed=0.7, wings=(1, 1), spread=0.85 * op_w * (1 - 0.35 * beat * (0.5 + 0.5 * math.sin(t * 24))),
                walk=t * 2.4, step=0.8 * (1 - out) + 0.22, ang=0.07 * math.sin(t * 1.9) * out, shadow=out, look=(0.4 * math.sin(t * 2), -0.4), happy=1.0)
            c.restore()
        c.restore()
        sc.daylight(c, 0.4 * warm, 0.75 * (1 - warm))
    tl.add(s_new, X0, F0 + 0.1, transition="cut")

    # ================================================================== 14. off to find a deer
    Y1 = q["end"].end + 1.0
    cam_e = keyed_cam([(F0, 1.0, 540, 1130), (Y1, 1.22, 600, 1070)])
    OX, OY, OS = 610, GY - 60, 0.66
    FIND = q["end"].word("finds")
    SIT = q["end"].word("deer") + 0.45                         # the landing

    def gather(t):
        """From the grazing stance to standing square, one hoof after the other."""
        out = []
        for i, (dx, lift, flex) in zip((1, 3, 0, 2), ci.GRAZE_FEET):
            k = prog(t, FIND - 0.35 + 0.24 * i, FIND - 0.05 + 0.24 * i)
            up = math.sin(math.pi * k)
            out.append((dx * (1 - ease(k)), lift + 24 * up, flex + 0.45 * up))
        return out

    def s_off(c, t, ctx):
        c.save()
        cam_e(t).apply(c)
        paint(c, sc.wood_edge("late"))
        up = ease(prog(t, FIND - 0.4, FIND + 0.4))
        deer(c, t, x=OX, y=OY, s=OS, spots=0.0, twitch=shiver(t, SIT, 0.8), ear=-0.9 * window(t, SIT + 0.05, Y1 + 0.5, 0.12, 0.3), graze=1 - up, feet=gather(t), mouth=0.2 * abs(math.sin(t * 5)) * (1 - up))
        hx, hy = ci.back_point(OX, OY, OS, 0.6)

        def path(p):                                         # she starts right beside the camera and is soon far away
            far = 1 - (1 - p) ** 4
            wob = math.sin(math.pi * p)
            return lerp(90, hx, far) + 60 * math.sin(p * 11) * wob, lerp(1560, hy + 2, far) - 150 * wob + 34 * math.sin(p * 17) * wob
        u = prog(t, F0 - 0.12, SIT)
        if u < 0.985:
            (x, y), (x2, y2) = path(u), path(u + 0.015)
            a = (math.atan2(y2 - y, x2 - x) + math.pi / 2 + math.pi) % TAU - math.pi
            ked(c, x, y, 0.055 + 4.8 * (1 - u) ** 10.5, t, seed=0.7, ang=clamp(a, -1.1, 1.1), wings=(1, 1), spread=0.9, fly=1.0, phase=t * 9, happy=1.0, look=(0.3, -0.6))
        else:
            speck(c, hx, hy + 2, s=0.8)
        c.restore()
    tl.add(s_off, F0, Y1 + 0.1, transition="cut")

    # ================================================================== end card
    def s_end(c, t, ctx):
        card(c)
        a = ease(prog(t, Y1 + 0.1, Y1 + 0.5))
        for x, w, ph in ((320, 1, 0), (760, 0, 1.4)):
            ked(c, x, 590 + 4 * math.sin(t * 2 + ph), 1.45, t, seed=ph, wings=(w, w), spread=0.12 + 0.1 * math.sin(t * 4), fed=0.0 if w else 0.35, walk=t * 1.1,
                step=0.12, look=((0.6 if w else -0.6), 0.1), happy=1.0, dim=0 if w else 1.2)
        tx.center(c, "Lipoptena andaluciensis", CX, 880, 58, INK, alpha=a, italic=True)
        tx.center(c, "a deer ked: before and after", CX, 938, 38, SUB, alpha=a * 0.95, italic=True)
        tx.center(c, "lives on red deer, Cervus elaphus", CX, 996, 36, SUB, alpha=a * 0.95, italic=True)
        brand_plate(c, CX, 1170, ease(prog(t, Y1 + 0.2, Y1 + 0.7)))
        c.restore()
    tl.add(s_end, Y1, DUR + 0.1, transition="cut")

    moods = [(0.0, "playful"), (A0, "curious"), (W0, "mystery"), (P0, "playful"), (C0, "cozy"), (L0, "curious"), (q["wings"].start, "wonder"),
             (E0, "playful"), (B0, "quiet"), (T0, "mystery"), (S0, "curious"), (V0, "quiet"), (N0, "curious"), (K0, "cozy"), (J0, "quiet"),
             (X0, "wonder"), (F0, "finale")]
    make_audio = episode_audio(DUR, Q, SCRIPT, SFX, track, moods)
    return tl, ctx, make_audio, Q


LOOK = ["teaser", "wings_off", "stubs", "acorn", "rice", "waits", "big_dark", "person", "cinnamon_walks", "cinnamon", "lands", "slips_in", "first_wing",
        "second_wing", "climbs", "grooms", "blood", "turn", "study", "study_half", "sees", "sees_less", "idea", "baby", "drops", "case", "spring", "climbs_out",
        "new_wings", "flies", "deer", "end"]


def look_times(Q):
    q = Q
    return dict(zip(LOOK, [
        0.0, q["hook"].word("wings") + 0.5, q["back"].end, q["acorn"].word("Acorn") + 0.6, q["acorn"].end + 0.1, q["wait"].word("waits"), q["wait"].end,
        q["people"].end, q["cinnamon"].start + 0.5, q["cinnamon"].end - 0.2, q["land"].word("lands") + 0.6, q["land"].end, q["wings"].word("break") + 0.4,
        q["wings"].end + 0.3, q["easy"].end - 0.2, q["hold"].end - 0.2, q["blood"].end, q["turn"].end, q["study"].word("deer") + 0.3, q["study"].end,
        q["blind"].word("blind") + 0.5, q["blind"].end, q["energy"].end, q["baby"].end, q["case"].word("drops") + 0.25, q["case"].end, q["new"].word("new"),
        q["new"].word("climbs") + 0.5, q["new"].end, q["end"].word("keep") + 0.2, q["end"].end + 0.4, q["end"].end + 3.0]))


def key_times(Q):
    return list(look_times(Q).values())


def main():
    """Same as `python -m engine.ep <cmd> e024`."""
    from engine.ep import episode_main
    episode_main(__file__)


if __name__ == "__main__":
    main()
