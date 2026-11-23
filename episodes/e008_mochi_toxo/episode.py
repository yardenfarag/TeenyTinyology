"""Episode 008 — Crumb, Cashew & Mochi: Toxoplasma takes a mouse's fear away (cat -> mouse -> cat).

Settings, one keyed camera per visit (judge lessons: "one setting, one camera"):
  R  Mochi's room (bg.room): Mochi on her cushion, Crumb walking right up to her (the hook, paid off on the end card)
  B  inside Crumb's brain, magnified (bg.brain_tissue). True scale there: Cashew is about as big as a red blood cell,
     so she is a speck in the tissue and her cute close-up lives inside a lens (judge lessons: props are rulers)
  G  the garden at mouse height (bg.grassland): where she picked Cashew up, and where she strolls about, unafraid
  P  parchment cards for the ideas: copies vs babies, the scent test, chimps + hyenas, people, the closing line
Composition is centred on x 540 (owner, e008: "make sure it's centered").
Run:
    .venv/Scripts/python -m engine.ep look e008
    .venv/Scripts/python -m engine.ep render e008
"""
import math
import os

import cairo

from characters import biscuit, cashew, clover, crumb, mochi, plum
from engine import backgrounds as bg
from engine import style as styles
from engine.core import TAU, Palette, clamp, ease, ellipse, hexc, lerp, prog, rng, smooth_path, window
from engine.scene import Timeline, label, leader, sparkles, tag
from engine.voice import narrate
from engine.kit import blinking, brand_plate, episode_audio, keyed_cam, lens, paint
from episodes.e008_mochi_toxo.script import SCRIPT, SFX

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = "008-crumb-and-cashew"
INK = hexc("#3a2a1a")
TOP_LABEL_Y = 560            # scene coords (screen + 170)
CX = 540                     # the frame's centre line

# room (R)
MX, MY, MSC = 430, bg.CUSHION_Y + 6, 0.95          # Mochi on her cushion
RX, RY, RSC = 800, bg.CUSHION_Y + 18, 0.55         # where Crumb stops, by Mochi's paws (she faces left)
# garden (G)
GY = bg.GRASS_GROUND
GSC = 1.05
SOIL = Palette("#8a6446", "#b08a66", "#5e4230")
PAW = hexc("#6a4a32")
SCENT = (0.96, 0.78, 0.62)
# cards (P)
DARK = Palette("#4a3a32", "#6e5a4e", "#2e241e", "#1e1814")
FACEP = Palette("#e3c3a6", "#f4dcc4", "#c09a7c", "#6a4e3a")
HYENA = Palette("#5a4a40", "#7e6a5c", "#3a2e28", "#221a16")
MANE = Palette("#c98a3e", "#e8b46a", "#9a6224", "#5a3a14")
LIONF = Palette("#e2b06a", "#f4d49a", "#c08a46", "#6a4a24")
SKIN = [hexc(h) for h in ("#f1cfae", "#d9a77c", "#a8714c", "#7a4e34", "#e8bf98")]
SHIRT = [Palette(h) for h in ("#8fb8c8", "#e3a2a0", "#a8c290", "#e8c27a", "#b4a2d0", "#f0b98a")]


def scent(c, x0, y0, x1, y1, t, a, n=3, col=SCENT):
    """Soft wavy smell trails drifting from (x0, y0) to (x1, y1)."""
    if a <= 0:
        return
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(n):
        off = (k - (n - 1) / 2) * 26
        pts = []
        for i in range(24):
            u = i / 23
            ph = t * 2.4 - u * 7 + k
            x = lerp(x0, x1, u) + off * 0.2
            y = lerp(y0, y1, u) + off + 14 * math.sin(ph)
            pts.append((x, y))
        for i in range(len(pts) - 1):
            fade = math.sin(math.pi * (i / (len(pts) - 1)))
            c.move_to(*pts[i])
            c.line_to(*pts[i + 1])
            c.set_source_rgba(col[0], col[1], col[2], 0.85 * a * fade)
            c.set_line_width(7)
            c.stroke()


def paw_print(c, x, y, s=1.0, a=1.0, ang=0.0, col=PAW):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    ellipse(c, 0, 8, 16, 13)
    for dx, dy in ((-17, -10), (-6, -20), (6, -20), (17, -10)):
        ellipse(c, dx, dy, 6, 7.5)
    c.set_source_rgba(col[0], col[1], col[2], 0.55 * a)
    c.fill()
    c.restore()


def dish(c, st, x, y, a, seed=0):
    if a <= 0:
        return
    st.part(c, lambda cc: ellipse(cc, x, y, 84, 27), Palette("#f4ecdf", "#ffffff", "#d8ccb8", "#8a7a64"), x, y, 60,
            seed=900 + seed, alpha=a)
    ellipse(c, x, y - 5, 60, 15)
    c.set_source_rgba(*hexc("#c9a27a")[:3], 0.8 * a)
    c.fill()


def chimp(c, st, x, y, s, t, lean=0.0, blink=False, alpha=1.0):
    """A young chimpanzee sitting, facing right, leaning forward by `lean` (an unnamed extra, e008)."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.push_group()
    st.shadow(c, 0, 2, 120, 12, 0.2)
    c.rotate(0.25 * lean)
    st.limb(c, [(-40, -120), (-20, -60), (-10, -6)], 26, DARK)                       # far arm
    st.silhouette(c, [lambda cc: ellipse(cc, -10, -80, 72, 84, 0.1),
                      lambda cc: ellipse(cc, 20, -4, 70, 22, 0.0)], DARK, 0, -80, 90, seed=910)
    hx, hy = 36 + 30 * lean, -178 + 10 * lean
    st.ellipse(c, hx - 46, hy - 4, 22, 26, 0.0, FACEP, seed=911)                     # ear
    st.ellipse(c, hx, hy, 56, 54, 0.0, DARK, seed=912)                              # head
    st.ellipse(c, hx + 16, hy + 8, 38, 40, 0.0, FACEP, seed=913)                    # face
    st.ellipse(c, hx + 30, hy + 26, 26, 18, 0.0, FACEP, seed=914)                   # muzzle
    st.eye(c, hx + 10, hy - 4, 6, 0.1 if blink else 1.0)
    st.eye(c, hx + 34, hy - 4, 5.5, 0.1 if blink else 1.0)
    st.smile(c, hx + 32, hy + 30, 14, hexc("#4a2a1a"), 1.0)
    st.limb(c, [(40, -110), (70, -60), (88, -12)], 26, DARK)                         # near arm
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def hyena_cub(c, st, x, y, s, t, walk=True, blink=False, alpha=1.0):
    """A spotted hyena cub walking right (dark fluffy coat, the spots just coming in; an unnamed extra, e008)."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.push_group()
    st.shadow(c, 0, 2, 120, 12, 0.2)
    ph = t * 6 if walk else 0.0
    for k, (hx_, fx) in enumerate(((-50, -60), (40, 50))):                          # far legs
        st.limb(c, [(hx_, -50), (fx + 10 * math.sin(ph + k * 2 + 1), -2)], 18, HYENA)
    st.silhouette(c, [lambda cc: ellipse(cc, -6, -70, 84, 44, -0.12),
                      lambda cc: ellipse(cc, 84, -104, 42, 36, 0.2)], HYENA, 0, -80, 90, seed=920)
    rr = rng(4)
    for _ in range(9):
        ellipse(c, rr.uniform(-70, 50), rr.uniform(-96, -50), 6, 5)
        c.set_source_rgba(*HYENA.dark[:3], 0.6)
        c.fill()
    st.ellipse(c, 64, -140, 15, 17, 0.0, HYENA, seed=921)                           # round ears
    st.ellipse(c, 94, -142, 14, 16, 0.0, HYENA, seed=922)
    st.ellipse(c, 118, -94, 22, 16, 0.2, Palette("#3a2e28"), seed=923)              # dark muzzle
    st.eye(c, 98, -112, 6, 0.1 if blink else 1.0)
    for k, (hx_, fx) in enumerate(((-30, -36), (60, 70))):                          # near legs
        st.limb(c, [(hx_, -46), (fx + 10 * math.sin(ph + k * 2), -2)], 20, HYENA)
    st.limb(c, [(-86, -80), (-110, -60)], 10, HYENA)                               # tail
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def lion_head(c, st, x, y, s, blink=False, alpha=1.0):
    """A lion's head, facing left (an unnamed extra, e008)."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.push_group()
    st.ellipse(c, 0, 0, 120, 124, 0.0, MANE, seed=930)
    for k in range(14):
        a = k / 14 * TAU
        st.ellipse(c, math.cos(a) * 104, math.sin(a) * 108, 34, 26, a, MANE, seed=931 + k)
    st.ellipse(c, -56, -66, 20, 20, 0.0, LIONF, seed=950)                          # ears
    st.ellipse(c, 50, -70, 20, 20, 0.0, LIONF, seed=951)
    st.ellipse(c, -6, 4, 78, 84, 0.0, LIONF, seed=952)
    st.ellipse(c, -20, 40, 40, 30, 0.0, Palette("#f4dcb0"), seed=953)
    ellipse(c, -24, 22, 14, 10)
    c.set_source_rgba(*hexc("#7a4a3a"))
    c.fill()
    st.eye(c, -40, -14, 8, 0.1 if blink else 1.0)
    st.eye(c, 10, -14, 8, 0.1 if blink else 1.0)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def person(c, st, x, y, s, k, a=1.0, glow=0.0, t=0.0):
    """A simple, generic person (head and shoulders): k picks skin + shirt; glow = a tiny lilac crescent inside."""
    if a <= 0:
        return
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.push_group()
    shirt, skin = SHIRT[k % len(SHIRT)], SKIN[(k * 3) % len(SKIN)]
    st.part(c, lambda cc: ellipse(cc, 0, 30, 58, 50), shirt, 0, 30, 58, seed=960 + k)
    st.ellipse(c, 0, -46, 38, 42, 0.0, Palette(skin), seed=970 + k)
    hair = (hexc("#4a3226"), hexc("#2a1e18"), hexc("#a8743a"), hexc("#6a4a2a"))[k % 4]
    c.save()
    ellipse(c, 0, -46, 38, 42)
    c.clip()
    ellipse(c, 0, -96 + 3 * (k % 3), 50, 30)            # a hair cap: its lower edge stays well above the eyes
    c.set_source_rgba(*hair)
    c.fill()
    c.restore()
    st.eye(c, -13, -42, 4.5, 0.1 if blinking(t, k * 0.37, 3.3) else 1.0)
    st.eye(c, 13, -42, 4.5, 0.1 if blinking(t, k * 0.37, 3.3) else 1.0)
    st.smile(c, 0, -26, 12, hexc("#5a2a1a"), 1.0)
    if glow > 0:                                         # judge 1: big enough to read on a phone (~50 px)
        g = cairo.RadialGradient(0, -50, 0, 0, -50, 56)
        g.add_color_stop_rgba(0, 0.86, 0.79, 0.95, 0.95 * glow)
        g.add_color_stop_rgba(1, 0.86, 0.79, 0.95, 0)
        c.set_source(g)
        c.arc(0, -50, 56, 0, TAU)
        c.fill()
        cashew.draw(c, st, 0, -50, 0.48, ang=-0.25, phase=t + k, face=False, alpha=glow)
    c.pop_group_to_source()
    c.paint_with_alpha(a)
    c.restore()


def car(c, st, x, y, s, a, t):
    if a <= 0:
        return
    c.save()
    c.translate(x + 6 * math.sin(t * 3), y)
    c.scale(s, s)
    c.push_group()
    st.part(c, lambda cc: smooth_path(cc, [(-110, -20), (-100, -60), (-50, -66), (-20, -104), (50, -104), (80, -62),
                                            (112, -54), (116, -20)], closed=True),
            Palette("#e38a7a", "#f6b8a8", "#b85a4c", "#6a2e26"), 0, -60, 110, seed=980)
    for wx in (-24, 34):
        ellipse(c, wx, -82, 24, 16)
        c.set_source_rgba(*hexc("#d8eef4"))
        c.fill()
    for wx in (-62, 66):
        st.ellipse(c, wx, -18, 22, 22, 0.0, Palette("#4a4448", "#6a6468", "#2a2428"), seed=981)
    for k in range(3):                                   # speed lines
        st.line(c, [(-150 - k * 10, -70 + k * 22), (-190 - k * 16, -70 + k * 22)], 4, INK, 0.4)
    c.pop_group_to_source()
    c.paint_with_alpha(a)
    c.restore()


def shop(c, st, x, y, s, a):
    if a <= 0:
        return
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.push_group()
    st.part(c, lambda cc: cc.rectangle(-90, -150, 180, 150), Palette("#f4e4c8", "#fff6e6", "#d8c4a0", "#7a6a50"),
            0, -75, 100, seed=985)
    for k in range(6):                                   # striped awning
        st.part(c, lambda cc, k=k: smooth_path(cc, [(-100 + k * 33.3, -150), (-66.7 + k * 33.3, -150),
                                                    (-70 + k * 33.3, -118), (-96 + k * 33.3, -118)], closed=True),
                Palette("#e38a7a" if k % 2 else "#fbf3e8"), -83 + k * 33.3, -134, 20, seed=986 + k)
    st.part(c, lambda cc: cc.rectangle(-26, -86, 52, 86), Palette("#a8c290", "#cfe0b8", "#7a9a62"), 0, -43, 40, seed=992)
    c.pop_group_to_source()
    c.paint_with_alpha(a)
    c.restore()


def scales(c, st, x, y, s, a, tilt=0.0):
    """A balance scale, level: 'no difference'."""
    if a <= 0:
        return
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.push_group()
    metal = Palette("#c9a24a", "#ecd08a", "#9a7a2a", "#5a4414")
    st.line(c, [(0, 0), (0, -150)], 10, metal.dark)
    st.part(c, lambda cc: ellipse(cc, 0, 0, 60, 14), metal, 0, 0, 60, seed=995)
    bx = math.cos(tilt) * 120
    by = math.sin(tilt) * 120
    st.line(c, [(-bx, -150 - by), (bx, -150 + by)], 8, metal.dark)
    for sd in (-1, 1):
        px, py = sd * bx, -150 + sd * by
        st.line(c, [(px, py), (px - 34, py + 70)], 2.5, metal.dark)
        st.line(c, [(px, py), (px + 34, py + 70)], 2.5, metal.dark)
        st.part(c, lambda cc, px=px, py=py: ellipse(cc, px, py + 74, 50, 12), metal, px, py + 74, 50, seed=996)
    c.pop_group_to_source()
    c.paint_with_alpha(a)
    c.restore()


def build(style_name):
    st = styles.get(style_name)
    TEASER = 1.35
    track, Q, caps, end = narrate(SCRIPT, os.path.join(HERE, "voice_cache"), t0=TEASER + 0.15)
    DUR = end + 4.9                      # end card fully readable >= 4 s
    tl = Timeline(DUR, captions=caps)
    ctx = {"style": st, "vignette": bg.vignette(), "watermark": True, "fade_in": 0.0}
    q = Q

    def mouse(c, x, y, s, flip=False, **kw):
        """Crumb; flip=True faces her left (set for a whole shot, never animated: judge lessons)."""
        if flip:
            c.save()
            c.translate(x, y)
            c.scale(-1, 1)
            crumb.draw(c, st, 0, 0, s, **kw)
            c.restore()
        else:
            crumb.draw(c, st, x, y, s, **kw)

    def head_pt(x, y, s, flip=False, lift=0.0, pt=crumb.BRAIN):
        bx, by = crumb.to_world(0, 0, s, pt[0], pt[1], lift)
        return (x - bx, y + by) if flip else (x + bx, y + by)

    # ================================================================== R. Mochi's room
    def room(c, t, cam, mochi_pose, actors):
        c.save()
        cam.apply(c)
        paint(c, bg.room())
        bg.motes(c, t, n=16, y0=300, y1=1100, seed=4, col=(1.0, 0.95, 0.82), a=0.45)     # dust in the window light
        mochi.draw(c, st, MX, MY, MSC, **mochi_pose)
        actors(c)
        c.restore()

    # ------------------------------------------------------------------ 0. hook: a mouse walks right up to a cat
    STOP = q["scared"].word("scared")
    GONE = q["normal"].word("gone")
    CHG = q["changed"].word("changed")
    HEADW = head_pt(RX, RY, RSC, True)
    PUSH_Z = 2.1                           # judge 1: on Crumb's head, with Mochi's face out of the badge corner
    PUSH_F = (HEADW[0] - 10, HEADW[1] - 30)
    cam_0 = keyed_cam([(0.0, 1.6, 800, 1230), (q["hook"].end, 1.25, 650, 1210),        # judge 1: tight frame 0, then out
                       (q["scared"].end, 1.4, 650, 1220),
                       (q["crumb"].start + 0.1, 1.9, 700, 1210), (q["normal"].end, 1.9, 700, 1210),
                       (CHG + 0.1, PUSH_Z, *PUSH_F), (q["cashew"].start + 0.5, PUSH_Z, *PUSH_F)])

    def s_hook(c, t, ctx):
        cam = cam_0(t)
        k = ease(prog(t, 0.0, STOP))
        step = ease(prog(t, q["normal"].start - 0.2, q["normal"].start + 0.9))
        x = lerp(850, RX, k) - 34 * step
        walking = t < STOP - 0.1 or q["normal"].start - 0.2 < t < q["normal"].start + 0.9
        xa = ease(prog(t, CHG - 0.2, CHG + 0.5))
        sniffs = 0.4 + 0.6 * window(t, STOP, q["crumb"].start, 0.2, 0.3)

        def brain(cc):
            if t > CHG:
                bx, by = crumb.BRAIN
                for i, (dx, dy, r) in enumerate(((-12, 2, 9.0), (10, -6, 7.0))):
                    cashew.draw_cyst(cc, st, bx + dx, by + dy, r * ease(prog(t, CHG + 0.2 * i, CHG + 0.5 + 0.2 * i)),
                                     t + i, n=4, face=False, seed=i + 1)

        def actors(cc):
            g = window(t, GONE - 0.35, GONE + 0.45, 0.1, 0.3)       # what a normal mouse would do: dash away
            if g > 0:
                gx = RX + 520 * ease(prog(t, GONE - 0.3, GONE + 0.3))
                for i in range(3):
                    st.line(cc, [(gx + 60 + i * 30, RY - 30 - i * 16), (gx + 140 + i * 50, RY - 30 - i * 16)], 4,
                            INK, 0.35 * g)
                mouse(cc, gx, RY, RSC, flip=False, phase=t * 6, walking=True, tail=t * 2, alpha=0.45 * g)
            mouse(cc, x, RY, RSC, flip=True, phase=t * 3, walking=walking, sniff=sniffs, tail=t, happy=0.6,
                  blink=blinking(t, 0.5, 3.1),
                  lift=0.18 * window(t, STOP, q["crumb"].start + 1, 0.2, 0.3) + 0.22 * math.sin(t * 1.3)
                  * window(t, q["crumb"].start + 0.8, CHG - 0.3, 0.4, 0.3),
                  ear=math.sin(t * 5) * window(t, q["crumb"].start, q["normal"].start, 0.2, 0.2),
                  brain=brain if xa > 0 else None, xray=xa)

        room(c, t, cam, dict(eyes=0.0, tail=t * 0.9, breathe=math.sin(t * 1.8),
                             ear=max(0.0, math.sin(t * 2.6)) ** 6), actors)
        label(c, "A mouse with no fear", CX, TOP_LABEL_Y - 120, 1 - ease(prog(t, 2.6, 3.1)), size=50)
        tx_, ty_ = cam.screen(RX - 20, RY - 150 * RSC)
        tag(c, "Crumb", clamp(tx_, 200, 880), ty_, window(t, q["crumb"].word("Crumb") - 0.2, q["normal"].start + 1.4,
                                                          0.25, 0.25), sub="about 8 cm, plus her tail")
        hx_, hy_ = cam.screen(*HEADW)
        sparkles(c, hx_, hy_, t, CHG, r=70)

    tl.add(s_hook, 0.0, q["cashew"].start + 0.35, trans_dur=0.3)

    # ================================================================== B. inside Crumb's brain
    NEU = (600, 1140, 96)                  # judge 1: the nerve cell Cashew lives in (x, y, body radius), in the safe zone
    CA = NEU[:2]                           # Cashew in it (true scale: about a red cell; a neuron body ~ 2-3x her length)
    L_B = (540, 760, 220)

    def neuron(c, t):
        x, y, r = NEU
        rr = rng(77)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for k in range(7):
            a = k / 7 * TAU + 0.4 + rr.uniform(-0.25, 0.25)
            bg._dendrite(c, rr, x + math.cos(a) * r * 0.85, y + math.sin(a) * r * 0.85, a, rr.uniform(190, 300),
                         r * 0.30, 2, (0.86, 0.6, 0.7, 0.65))
        g = cairo.RadialGradient(x - r * 0.3, y - r * 0.3, 0, x, y, r)
        g.add_color_stop_rgba(0, *hexc("#fff3f5"))
        g.add_color_stop_rgba(1, *hexc("#eab8c8"))
        ellipse(c, x, y, r * (1 + 0.015 * math.sin(t * 1.3)), r * 0.88, 0.25)
        c.set_source(g)
        c.fill_preserve()
        c.set_source_rgba(*hexc("#c98aa2")[:3], 0.7)
        c.set_line_width(3)
        c.stroke()
        ellipse(c, x - r * 0.48, y + r * 0.34, r * 0.24, r * 0.2)        # its nucleus, off to one side
        c.set_source_rgba(*hexc("#b4789a"))
        c.fill()

    def tissue(c, t, cam, extra=None):
        c.save()
        cam.apply(c)
        paint(c, bg.brain_tissue())
        bg.motes(c, t * 1.5, n=26, y0=300, y1=1900, seed=12, col=(1.0, 0.92, 0.95), a=0.5)
        neuron(c, t)
        if extra:
            extra(c)
        c.restore()

    def cashew_glide(t):
        return CA[0] + 26 * math.sin(t * 0.5), CA[1] + 14 * math.sin(t * 0.8), 0.12 * math.sin(t * 0.6)

    def cashew_lens(c, t, cam, a, k_pair=None, cyst=0.0):
        if a <= 0:
            return
        LX, LY, LR = L_B
        cx_, cy_, ang = cashew_glide(t) if k_pair is None and cyst <= 0 else (*CA, 0.0)
        sx_, sy_ = cam.screen(cx_, cy_)

        def inner(cc):
            g = cairo.RadialGradient(LX, LY, 20, LX, LY, LR * 1.2)
            g.add_color_stop_rgba(0, *hexc("#fbeef0"))
            g.add_color_stop_rgba(1, *hexc("#eecbd6"))
            cc.set_source(g)
            cc.paint()
            if cyst > 0:                                     # the wall closes round the copies, right where they are
                cashew.draw_cyst(cc, st, LX, LY + 10, LR * lerp(0.45, 0.78, ease(cyst)), t, n=22,
                                 blink=blinking(t, 0.4, 3.2), alpha=ease(min(1.0, cyst * 2)))
            if k_pair is not None and cyst < 1:
                cashew.draw_pair(cc, st, LX, LY + 6, lerp(2.0, 1.2, ease(cyst)), t, k_pair, ang=0.0,
                                 alpha=1 - ease(cyst))
            elif cyst <= 0:
                cashew.draw(cc, st, LX + 10 * math.sin(t * 0.7), LY + 8, 2.5, ang=ang, phase=t * 2, happy=0.6,
                            blink=blinking(t, 0.4, 3.2), look=(0.4, 0.2))

        leader(c, LX + LR * 0.2, LY + LR * 0.98, sx_, sy_ - 8, 0.8 * a)
        lens(c, LX, LY, LR, inner, a)

    cam_B1 = keyed_cam([(q["cashew"].start, 1.6, 540, 1080), (q["brain"].start, 1.6, 540, 1080),
                        (q["brain"].end + 0.2, 1.0, 540, 1130), (q["soil"].start, 1.0, 540, 1130)])

    def s_brain(c, t, ctx):
        cam = cam_B1(t)
        cx_, cy_, ang = cashew_glide(t)
        tissue(c, t, cam, lambda cc: cashew.draw(cc, st, cx_, cy_, 0.42, ang=ang, phase=t * 2, face=False))
        ex_, ey_ = cam.screen(NEU[0] + NEU[2] * 0.55, NEU[1] - NEU[2] * 0.62)
        a = window(t, q["cashew"].start + 0.2, q["soil"].start + 0.3, 0.4, 0.3)
        cashew_lens(c, t, cam, a)
        tag(c, "Cashew", CX, 520, window(t, q["cashew"].word("Cashew") - 0.1, q["brain"].start + 0.4, 0.25, 0.25),
            sub="about 0.006 mm long", pointer=False)
        tag(c, "inside a nerve cell", clamp(ex_ + 60, 260, 725), ey_,
            window(t, q["brain"].start - 0.2, q["soil"].start + 0.4, 0.25, 0.25))

    tl.add(s_brain, q["cashew"].start, q["soil"].start + 0.35, transition="iris", trans_dur=0.35,
           iris_center=lambda t: cam_0(t).screen(*HEADW), iris_r0=60)

    # ================================================================== G. the garden
    PRINTS = [(150, GY + 46, -0.2), (300, GY + 30, 0.1), (790, GY + 52, -0.1), (930, GY + 36, 0.2)]
    SEED = (CX + 150, GY - 6)

    def garden(c, t, cam, actors, prints=1.0, light=1.0):
        c.save()
        cam.apply(c)
        paint(c, bg.grassland(part="sky"))
        paint(c, bg.grassland(part="front"))
        for k, (px, py, a_) in enumerate(PRINTS):           # a cat walked through here
            paw_print(c, px, py, 1.0, prints, a_)
        actors(c)
        bg.motes(c, t * 2.0, n=16, y0=420, y1=1360, seed=8, col=(1.0, 0.97, 0.78), a=0.5 * light)
        c.restore()

    # ------------------------------------------------------------------ 2. how she got there: nibbling in the garden
    SO0, NIB = q["soil"].start, q["soil"].word("nibbling")
    cam_G1 = keyed_cam([(SO0 - 0.4, 1.0, 540, 1130), (q["soil"].end + 0.3, 1.25, 540, 1180)])
    L_G = (540, 720, 200)

    def s_soil(c, t, ctx):
        cam = cam_G1(t)
        nib = 0.5 * (0.5 + 0.5 * math.sin(t * 9)) * window(t, NIB - 0.3, q["soil"].end + 0.2, 0.2, 0.3)

        def actors(cc):
            mouse(cc, CX - 60, GY, GSC, phase=t * 2, sniff=0.8, lift=-0.32 - 0.1 * nib, tail=t, happy=0.6,
                  blink=blinking(t, 0.6, 3.0))
            ellipse(cc, SEED[0], SEED[1], 12, 8, 0.3)
            cc.set_source_rgba(*hexc("#e8c48a"))
            cc.fill()

        garden(c, t, cam, actors)
        a = window(t, NIB - 0.2, q["cysts"].start + 0.2, 0.35, 0.3)
        sx_, sy_ = cam.screen(*SEED)

        def inner(cc):
            LX, LY, LR = L_G
            cc.set_source_rgba(*SOIL.base)
            cc.paint()
            rr = rng(21)
            for _ in range(30):                              # soil crumbs
                ellipse(cc, LX + rr.uniform(-LR, LR), LY + rr.uniform(-LR, LR), rr.uniform(14, 40), rr.uniform(10, 26),
                        rr.uniform(0, 3))
                cc.set_source_rgba(*(SOIL.light if rr.random() < 0.5 else SOIL.dark)[:3], 0.55)
                cc.fill()
            for k, (dx, dy, r) in enumerate(((-70, -40, 40), (60, -70, 34), (20, 60, 44), (-90, 80, 30))):
                cashew.draw_oocyst(cc, st, LX + dx + 4 * math.sin(t + k), LY + dy, r, t + k, sporulated=1.0,
                                   ang=0.4 * k)

        leader(c, L_G[0] + L_G[2] * 0.3, L_G[1] + L_G[2] * 0.95, sx_, sy_ - 6, 0.8 * a)
        lens(c, *L_G, inner, a)
        label(c, "earlier, in the garden", CX, TOP_LABEL_Y - 120, window(t, SO0 - 0.2, q["cysts"].start + 0.3, 0.3, 0.3),
              size=40)
        label(c, "tough shells, from cat droppings", CX, 980, window(t, NIB + 0.3, q["cysts"].start + 0.2, 0.3, 0.3),
              size=36)
        px_, py_ = cam.screen(PRINTS[1][0], PRINTS[1][1] - 24)
        tag(c, "a cat's paw prints", clamp(px_, 240, 700), py_, window(t, SO0 + 0.3, q["cysts"].start + 0.3,
                                                                       0.25, 0.25), size=36)

    tl.add(s_soil, SO0 - 0.45, q["cysts"].start + 0.35, trans_dur=0.45)

    # ------------------------------------------------------------------ 3. copies, then cysts (back in the brain)
    CY0, COP, CYS = q["cysts"].start, q["cysts"].word("copies"), q["cysts"].word("cysts")
    cam_B2 = keyed_cam([(CY0, 1.0, 540, 1130), (q["brave"].start + 0.4, 1.0, 540, 1130)])

    def s_cysts(c, t, ctx):
        cam = cam_B2(t)
        grow = ease(prog(t, CYS - 0.3, CYS + 0.8))

        def extra(cc):
            if grow > 0:
                cashew.draw_cyst(cc, st, CA[0], CA[1], lerp(26, 70, grow), t, n=10, face=False, seed=5,
                                 alpha=ease(min(1.0, grow * 2)))
            if grow < 1:
                cashew.draw_pair(cc, st, CA[0], CA[1], 0.42, t, clamp((t - COP + 0.2) / 1.6), alpha=1 - grow)

        tissue(c, t, cam, extra)
        kp = clamp((t - COP + 0.2) / 1.6)
        cashew_lens(c, t, cam, window(t, CY0 + 0.1, q["brave"].start + 0.3, 0.35, 0.3),
                    k_pair=kp, cyst=grow)
        label(c, "a cyst can last for life", CX, 1300, window(t, CYS - 0.7, q["brave"].start + 0.3, 0.3, 0.3), size=38)
        # (judge 1: the cyst grows round the copies at the leader's end, inside the nerve cell)

    tl.add(s_cysts, CY0, q["brave"].start + 0.35, transition="iris", trans_dur=0.35,
           iris_center=lambda t: cam_G1(t).screen(*head_pt(CX - 60, GY, GSC, False, -0.32)), iris_r0=60)

    # ------------------------------------------------------------------ 4. bold: out in the open, cat smell and all
    BR0, BOLD = q["brave"].start, q["brave"].word("bold")
    SM0, SMELL = q["smell"].start, q["smell"].word("smell")
    cam_G2 = keyed_cam([(BR0, 1.0, 540, 1130), (SM0, 1.0, 540, 1130), (SMELL + 0.4, 1.35, 600, 1170),
                        (q["thing"].start + 0.4, 1.35, 600, 1170)])

    def s_bold(c, t, ctx):
        cam = cam_G2(t)
        x = lerp(80, CX - 40, ease(prog(t, BR0 - 0.3, BOLD + 0.2)))
        hop = window(t, BOLD - 0.05, BOLD + 0.4, 0.15, 0.2)
        sa = window(t, SMELL - 0.4, q["thing"].start + 0.3, 0.4, 0.3)

        def actors(cc):
            scent(cc, 1000, GY - 180, x + 210, GY - 90, t, sa)
            mouse(cc, x, GY - 40 * math.sin(math.pi * hop), GSC, phase=t * 3, walking=t < BOLD + 0.2,
                  sniff=0.5 + 0.5 * sa, lift=0.2 * sa, tail=t, happy=0.5 + 0.5 * sa, blink=blinking(t, 0.6, 3.0))

        garden(c, t, cam, actors)
        sx_, sy_ = cam.screen(880, GY - 230)
        tag(c, "cat smell", clamp(sx_, 200, 720), sy_, sa, pointer=False)

    tl.add(s_bold, BR0 - 0.4, q["thing"].start + 0.35, trans_dur=0.45)

    # ================================================================== P. cards
    def card(c, t, z=1.0, fy=980):
        """Parchment card in screen coords (undoes the stage lift). No zoom: labels must not scale (judge lessons)
        and a slow push on a flat card ticks (owner, E004); the actors on it carry the motion. Caller restores."""
        c.save()
        c.translate(0, 170)
        paint(c, bg.parchment())

    # ------------------------------------------------------------------ 5. copies in many animals, babies only in a cat
    TH0, FIN, BAB = q["thing"].start, q["finish"].start, q["babies"].start
    HOSTS = [("mouse", 150), ("bird", 350), ("dog", 575), ("cow", 828)]

    def s_hosts(c, t, ctx):
        card(c, t, lerp(1.0, 1.06, prog(t, TH0, q["mochi"].start)))
        cashew.draw(c, st, CX, 420 + 10 * math.sin(t * 1.6), 2.4, phase=t * 2, happy=0.6, blink=blinking(t, 0.4, 3.2))
        for i, (name, hx) in enumerate(HOSTS):
            a = ease(prog(t, FIN + 0.2 + 0.25 * i, FIN + 0.6 + 0.25 * i))
            if a <= 0:
                continue
            c.push_group()
            hy = 760
            if name == "mouse":
                crumb.draw(c, st, hx, hy, 0.55, phase=t * 2, sniff=0.6, tail=t, blink=blinking(t, 0.2, 3.1))
            elif name == "bird":
                plum.draw(c, st, hx, hy - 50, 0.7, blink=blinking(t, 0.7, 3.4))
            elif name == "dog":
                biscuit.draw(c, st, hx + 10, hy, 0.34, tail=t, breathe=math.sin(t * 2), happy=0.6)
            else:
                clover.draw(c, st, hx, hy, 0.25, tail=t, blink=blinking(t, 0.9, 3.7), happy=0.5)
            for k in range(3):                                # little copies beside each animal
                cashew.draw(c, st, hx - 44 + k * 44, hy + 56, 0.36, ang=0.3 * k, phase=t + k, face=False)
            c.pop_group_to_source()
            c.paint_with_alpha(a)
        label(c, "copies: in birds and mammals", CX, 900, window(t, FIN + 0.3, q["mochi"].start + 0.3, 0.3, 0.3), size=38)
        ba = ease(prog(t, BAB - 0.1, BAB + 0.5))
        if ba > 0:
            c.push_group()
            mochi.draw(c, st, CX - 80, 1200, 0.72, eyes=0.6, tail=t, breathe=math.sin(t * 1.8), happy=0.6)
            for k in range(4):                           # judge 1: out of the back end, never by the face
                d = ease(prog(t, BAB + 0.3 + 0.25 * k, BAB + 1.3 + 0.25 * k))
                if d > 0:
                    cashew.draw_oocyst(c, st, 270 - 70 * d - 26 * k, 1150 + 40 * d + 14 * (k % 2), 20, t + k,
                                       sporulated=0.0, alpha=d)
            c.pop_group_to_source()
            c.paint_with_alpha(ba)
        label(c, "any cat: lions and tigers too", CX, 1285, window(t, BAB + 0.4, q["mochi"].start + 0.3, 0.3, 0.3),
              size=38)
        c.restore()

    tl.add(s_hosts, TH0 - 0.2, q["mochi"].start + 0.35, trans_dur=0.45)

    # ------------------------------------------------------------------ 6. this is Mochi: a brave mouse is easy to catch
    MO0, CAT = q["mochi"].start, q["catch"].word("catch")
    cam_R2 = keyed_cam([(MO0, 1.35, 620, 1180), (q["catch"].start, 1.35, 620, 1180), (CAT + 0.2, 1.7, 700, 1160),
                        (q["thought"].start + 0.4, 1.7, 700, 1160)])

    def s_mochi(c, t, ctx):
        cam = cam_R2(t)
        eyes = ease(prog(t, MO0 + 0.2, MO0 + 0.8))
        alert = ease(prog(t, CAT - 0.25, CAT + 0.1))      # judge 1: on "catch" she turns to Crumb, ears up, tail flicks
        flick = window(t, CAT - 0.1, CAT + 0.4, 0.08, 0.25) + 0.6 * alert

        def actors(cc):
            mouse(cc, RX, RY, RSC, flip=True, phase=t * 2, sniff=0.8, tail=t, happy=0.7, lift=0.15,
                  blink=blinking(t, 0.5, 3.1))

        room(c, t, cam, dict(eyes=eyes, turn=0.12 * eyes * (1 - alert), tail=t * (1.0 + 2.0 * eyes + 3.0 * alert),
                             ear=min(1.0, flick), breathe=math.sin(t * 1.8), happy=0.3 * (1 - alert)), actors)
        label(c, "if a cat eats her, Cashew gets inside", CX, TOP_LABEL_Y - 60,
              window(t, CAT - 0.75, q["thought"].start + 0.3, 0.3, 0.3), size=38)
        tx_, ty_ = cam.screen(MX + 60, MY - 300 * MSC)
        tag(c, "Mochi", clamp(tx_, 220, 860), ty_, window(t, q["mochi"].word("Mochi") - 0.2, q["catch"].start + 0.6,
                                                          0.25, 0.25), sub="loves a nap")

    tl.add(s_mochi, MO0 - 0.1, q["thought"].start + 0.35, transition="cut")

    # ------------------------------------------------------------------ 7. the old idea, the newer studies: a scent test
    TO0, NEW = q["thought"].start, q["newer"].start
    DISHES = [("cat", 260, 800, 0.0), ("fox", 540, 720, NEW + 1.4), ("guinea pig", 820, 800, NEW + 1.9)]

    def s_scent(c, t, ctx):
        card(c, t)
        mx = lerp(150, 200, ease(prog(t, TO0 - 0.1, TO0 + 1.6))) + 260 * ease(prog(t, NEW + 0.6, NEW + 3.6))
        for i, (name, dx, dy, t0) in enumerate(DISHES):
            a = 1.0 if i == 0 else ease(prog(t, t0, t0 + 0.4))
            if a <= 0:
                continue
            dish(c, st, dx, dy, a, seed=i)
            scent(c, dx, dy - 20, mx + 220, 1060, t + i, 0.8 * a, n=2)
            label(c, name, dx, dy - 90, a, size=36)
        mouse(c, mx, 1220, 1.1, phase=t * 3, walking=(NEW + 0.6 < t < NEW + 3.6) or t < TO0 + 1.6, sniff=1.0,
              lift=0.45 + 0.12 * math.sin(t * 2.2), tail=t,
              happy=0.8, blink=blinking(t, 0.6, 3.0))
        label(c, "the old idea: only cat smell", CX, 400, window(t, TO0 + 0.1, NEW + 0.2, 0.3, 0.3), size=40)
        label(c, "newer studies (2020): almost any smell", CX, 400, window(t, NEW + 0.4, q["mystery"].start + 0.3, 0.3, 0.3),
              size=38)
        c.restore()

    tl.add(s_scent, TO0 - 0.1, q["mystery"].start + 0.35, transition="cut")

    # ------------------------------------------------------------------ 8. on purpose, or a side effect: still a mystery
    MY0 = q["mystery"].start
    cam_B3 = keyed_cam([(MY0, 1.0, 540, 1130), (q["chimps"].start + 0.4, 1.15, 540, 1100)])

    def s_mystery(c, t, ctx):
        cam = cam_B3(t)
        tissue(c, t, cam, lambda cc: cashew.draw_cyst(cc, st, CA[0], CA[1], 70, t, n=10, face=False, seed=5))
        cashew_lens(c, t, cam, window(t, MY0 + 0.1, q["chimps"].start + 0.3, 0.35, 0.3), cyst=1.0)
        label(c, "the more cysts, the less fear (2020)", CX, 1300, window(t, q["mystery"].word("mystery") - 0.6,
                                                        q["chimps"].start + 0.3, 0.3, 0.3), size=38)

    tl.add(s_mystery, MY0 - 0.1, q["chimps"].start + 0.35, transition="cut")

    # ------------------------------------------------------------------ 9. chimpanzees and hyena cubs
    CH0, HY0 = q["chimps"].start, q["hyenas"].start

    def s_wild(c, t, ctx):
        card(c, t, lerp(1.0, 1.05, prog(t, CH0, q["people"].start)))
        a1 = ease(prog(t, CH0 - 0.1, CH0 + 0.4))
        drawn = ease(prog(t, q["chimps"].word("drawn") - 0.2, q["chimps"].word("drawn") + 0.9))
        lean = 0.35 + 0.5 * drawn + 0.08 * math.sin(t * 1.4)
        chimp(c, st, 300 + 110 * drawn, 720, 1.1, t, lean=lean * a1, blink=blinking(t, 0.3, 3.2), alpha=a1)
        scent(c, 860, 560, 520, 560, t, a1)
        paw_print(c, 820, 650, 1.2, a1, 0.2)
        label(c, "leopard smell", 760, 470, a1 * window(t, CH0 + 0.4, q["people"].start + 0.3, 0.3, 0.3), size=36)
        label(c, "captive chimps, Gabon (2016)", CX, 880, window(t, q["chimps"].word("drawn") - 0.2, HY0 + 0.4, 0.3, 0.3),
              size=36)
        a2 = ease(prog(t, HY0 - 0.1, HY0 + 0.4))
        if a2 > 0:
            hx = lerp(200, 430, ease(prog(t, HY0, q["people"].start + 0.2)))
            hyena_cub(c, st, hx, 1200, 1.0, t, blink=blinking(t, 0.7, 3.0), alpha=a2)
            lion_head(c, st, 760, 1080, 0.95, blink=blinking(t, 1.1, 3.6), alpha=a2)
            label(c, "Kenya: 30 years of watching", CX, 1290, window(t, q["hyenas"].word("closer") - 0.2,
                                                                     q["people"].start + 0.3, 0.3, 0.3), size=36)
        c.restore()

    tl.add(s_wild, CH0 - 0.2, q["people"].start + 0.35, trans_dur=0.45)

    # ------------------------------------------------------------------ 10. people: carriers, the studies, nobody knows
    PE0, STU, DRV, NOD, UNK = (q["people"].start, q["studies"].start, q["driving"].start, q["nodiff"].start,
                               q["unknown"].start)
    CROWD = [(240 + 150 * i + (75 if r % 2 else 0), 560 + 170 * r, (i * 7 + r * 3) % 6) for r in range(3)
             for i in range(5 if r % 2 == 0 else 4)]

    CARRIERS = {1, 3, 6, 10, 12}           # x 390, 690, 465, 390, 690: centred on x 525

    def s_people(c, t, ctx):
        card(c, t, lerp(1.0, 1.04, prog(t, PE0, q["end"].start)))
        fade = ease(prog(t, STU - 0.2, STU + 0.4))
        CARRY = q["people"].word("carry")
        for j, (px, py, k) in enumerate(CROWD):
            carrier = j in CARRIERS                       # a centred set (judge 2: the crowd leaned left)
            a = ease(prog(t, PE0 - 0.1 + 0.05 * j, PE0 + 0.3 + 0.05 * j)) * (1 - (0.4 if carrier else 1.0) * fade)
            glow = ease(prog(t, CARRY - 0.1 + 0.08 * j, CARRY + 0.3 + 0.08 * j)) if carrier else 0.0
            person(c, st, px + 5 * math.sin(t * 1.3 + j), py + 7 * math.sin(t * 2.1 + j * 0.8), 0.9, k, a,
                   glow * (0.75 + 0.25 * math.sin(t * 3 + j)), t)
        ca = window(t, DRV - 0.1, NOD + 0.2, 0.3, 0.3)
        car(c, st, lerp(220, 380, ease(prog(t, DRV - 0.1, DRV + 1.2))), 1150, 1.0, ca, t)
        shop(c, st, 740, 1170, 0.95, window(t, q["driving"].word("business") - 0.3, NOD + 0.2, 0.3, 0.3))
        label(c, "a link, not proof", CX, 1285, window(t, STU + 0.3, NOD + 0.2, 0.3, 0.3), size=38)
        sa = window(t, NOD - 0.1, UNK + 0.1, 0.3, 0.3)
        scales(c, st, CX, 1210, 1.2, sa, tilt=0.06 * math.sin(t * 1.5) * (1 - ease(prog(t, NOD, NOD + 1.0))))
        label(c, "837 New Zealanders, followed from birth", CX, 1290, window(t, NOD + 0.2, UNK + 0.1, 0.3, 0.3),
              size=34)
        ua = ease(prog(t, UNK - 0.1, UNK + 0.4))
        if ua > 0:
            cashew.draw(c, st, CX + 40 * math.sin(t * 1.1), 1120 + 14 * math.sin(t * 1.6), 1.4 * ua, ang=0.1 * math.sin(t * 2), phase=t * 2,
                        blink=blinking(t, 0.4, 3.2), happy=0.3, alpha=ua)
        c.restore()

    tl.add(s_people, PE0 - 0.2, q["end"].start + 0.35, trans_dur=0.45)

    # ------------------------------------------------------------------ 11. too small to see... and maybe even you
    EN0 = q["end"].start
    ICONS = [("mouse", q["end"].word("mice"), 220, 820), ("chimp", q["end"].word("chimpanzees"), 540, 640),
             ("hyena", q["end"].word("hyenas"), 860, 820), ("you", q["end"].word("you"), 540, 1240)]

    def s_close(c, t, ctx):
        card(c, t, lerp(1.0, 1.06, prog(t, EN0, q["end"].end + 0.5)))
        cashew.draw(c, st, CX + 20 * math.sin(t * 0.9), 920 + 14 * math.sin(t * 1.4),
                    lerp(0.25, 1.2, ease(prog(t, EN0, EN0 + 1.6))), ang=0.15 * math.sin(t * 0.8), phase=t * 2,
                    happy=0.6, blink=blinking(t, 0.4, 3.2))
        ring = ease(prog(t, EN0 + 0.3, EN0 + 1.2))
        for k in range(10):
            a_ = k / 10 * TAU + t * 0.6
            cashew.draw(c, st, CX + math.cos(a_) * 170, 920 + math.sin(a_) * 120, 0.28, ang=a_ + math.pi / 2,
                        phase=t + k, face=False, alpha=0.7 * ring)
        for j, (name, t0, ix, iy) in enumerate(ICONS):
            iy += 10 * math.sin(t * 1.7 + j * 1.3)
            a = ease(prog(t, t0 - 0.15, t0 + 0.3))
            if a <= 0:
                continue
            st.line(c, [(CX, 920), (lerp(CX, ix, 0.75), lerp(920, iy, 0.75))], 3, INK, 0.25 * a)
            if name == "mouse":
                crumb.draw(c, st, ix + 30, iy + 60, 0.5, phase=t * 2, sniff=0.6, tail=t, happy=0.6, alpha=a,
                           blink=blinking(t, 0.2, 3.1))
            elif name == "chimp":
                chimp(c, st, ix, iy + 80, 0.6, t, lean=0.3, blink=blinking(t, 0.3, 3.2), alpha=a)
            elif name == "hyena":
                hyena_cub(c, st, ix - 20, iy + 60, 0.6, t, walk=False, blink=blinking(t, 0.7, 3.0), alpha=a)
            else:
                person(c, st, ix, iy, 1.5, 2, a, glow=a, t=t)
            sparkles(c, ix + (70 if name == "you" else 0), iy - (60 if name == "you" else 0), t, t0, r=70)
        c.restore()

    tl.add(s_close, EN0 - 0.2, q["end"].end + 1.25, trans_dur=0.45)

    # ================================================================== end card: Mochi napping, Crumb beside her
    def s_end(c, t, ctx):
        from engine import text as tx
        t0 = q["end"].end + 0.5
        c.save()
        c.translate(0, ctx.get("lift", 170))
        paint(c, bg.parchment())
        ta = ease(prog(t, t0, t0 + 0.4))
        c.push_group()
        mochi.draw(c, st, CX - 90, 700, 0.7, eyes=0.0, tail=t * 0.6, breathe=math.sin(t * 1.6), happy=0.4)
        mouse(c, CX + 240, 700, 0.42, flip=True, phase=t, sniff=0.2, tail=t * 0.6, blink=True, happy=0.6)
        c.pop_group_to_source()
        c.paint_with_alpha(ta)
        sub = hexc("#8a5a3a")
        tx.center(c, "Toxoplasma gondii", CX, 830, 62, INK, alpha=ta, italic=True)
        tx.center(c, "a single-celled parasite", CX, 888, 38, sub, alpha=ta * 0.9, italic=True)
        tx.center(c, "makes copies in birds and mammals,", CX, 950, 34, sub, alpha=ta * 0.9, italic=True)
        tx.center(c, "has babies only in cats", CX, 994, 34, sub, alpha=ta * 0.9, italic=True)
        brand_plate(c, CX, 1150, ease(prog(t, t0 + 0.2, t0 + 0.7)))
        c.restore()

    tl.add(s_end, q["end"].end + 0.5, DUR + 0.1, trans_dur=0.7)

    # ================================================================== audio
    moods = [(0.0, "mystery"), (q["crumb"].start, "cozy"), (q["changed"].start, "mystery"),
             (q["cashew"].start, "curious"), (q["soil"].start, "playful"), (q["cysts"].start, "curious"),
             (q["brave"].start, "playful"), (q["thing"].start, "curious"), (q["mochi"].start, "sleepy"),
             (q["thought"].start, "curious"), (q["mystery"].start, "mystery"), (q["chimps"].start, "wonder"),
             (q["people"].start, "curious"), (q["unknown"].start, "quiet"), (q["end"].start, "finale")]
    make_audio = episode_audio(DUR, Q, SCRIPT, SFX, track, moods)

    return tl, ctx, make_audio, Q


LOOK = ["teaser", "walks_up", "crumb", "would_run", "xray", "cashew", "nerve_cell", "garden", "copies", "cyst",
        "bold", "cat_smell", "hosts", "babies", "mochi", "old_idea", "newer", "mystery", "chimps", "hyenas", "people",
        "risk", "no_link", "unknown", "close", "you", "end"]


def look_times(Q):
    q = Q
    return dict(zip(LOOK, [
        0.0, q["scared"].word("scared") + 0.2, q["crumb"].word("mouse") + 0.1, q["normal"].word("gone") + 0.05,
        q["changed"].end + 0.3, q["cashew"].word("Toxoplasma"), q["brain"].end + 0.2, q["soil"].word("cat") + 0.3,
        q["cysts"].word("copies") + 1.0, q["cysts"].end + 0.4, q["brave"].word("bold") + 0.1,
        q["smell"].end + 0.2, q["finish"].end, q["babies"].end + 0.2, q["mochi"].end + 0.2, q["thought"].end,
        q["newer"].end, q["mystery"].end, q["chimps"].end, q["hyenas"].end, q["people"].end, q["driving"].end,
        q["nodiff"].end, q["unknown"].end, q["end"].word("hyenas") + 0.3, q["end"].end + 0.3, q["end"].end + 3.0]))


def key_times(Q):
    return list(look_times(Q).values())


def main():
    """`python -m episodes.<pkg>.episode stills|look|render|captions|check` — same as `python -m engine.ep <cmd> <ep>`."""
    from engine.ep import episode_main
    episode_main(__file__)


if __name__ == "__main__":
    main()
