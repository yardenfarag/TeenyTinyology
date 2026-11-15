"""Episode 006 — Sprout & Sprinkle: hummingbird flower mites ride between flowers in a hummingbird's nose (phoresy).

Three settings, one keyed camera each (judge lessons: "one setting, one camera"):
  A  the rainforest edge: Sprout and a firebush shrub, other flowers on the left (true scale: a mite is a speck,
     so she is only ever seen inside the lens there)
  B  inside a firebush flower, magnified (~150x): Sprinkle's home; the beak comes down the tube
  C  Sprout's beak, close up (~25x): the mite at TRUE scale on the beak, a lens following her
Scale (facts.md): beak ~20 mm, mite ~0.5 mm, a firebush flower about as long as the beak.
Run:
    .venv/Scripts/python -m engine.ep look e006
    .venv/Scripts/python -m engine.ep render e006
"""
import math
import os

import cairo

from characters import sprinkle, sprout
from engine import backgrounds as bg
from engine import style as styles
from engine.core import TAU, Palette, back_out, clamp, ease, ellipse, hexc, lerp, mix, prog, rng, rot_pt, window
from engine.scene import Timeline, label, leader, tag
from engine.voice import narrate
from engine.kit import blinking, brand_plate, episode_audio, keyed_cam, lens, paint
from episodes.e006_hummingbird_mites.script import SCRIPT, SFX

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = "006-sprout-and-sprinkle"
INK = hexc("#3a2a1a")
TOP_LABEL_Y = 560            # scene coords (screen + 170)

# ------------------------------------------------------------------ props: firebush (Hamelia patens)
PETAL = hexc("#e8502e")
PETAL_LIGHT = hexc("#ff9a5c")
PETAL_DARK = hexc("#9c2a1c")
BUD = hexc("#f2a63a")
WILT = hexc("#8a5a3a")
STEM = hexc("#5b6b3a")
LEAF = Palette("#4f8a46", "#86b878", "#2f5a2c")
FLOWER_L = 110               # tube length in flower units


def flower(c, st, x, y, s, ang, age=0.0, bud=False, alpha=1.0, part="all"):
    """One firebush flower: a slim tube widening a little to five tiny lobes. (x, y) = where it joins the stalk,
    ang tilts it from pointing straight up. age 0..1 fades it to brown and lets it droop."""
    if alpha <= 0:
        return
    c.save()
    c.translate(x, y)
    c.rotate(ang + 0.5 * age * (1 if ang >= 0 else -1))
    c.scale(s, s)
    L = FLOWER_L * (0.6 if bud else 1.0)
    base = mix(BUD if bud else PETAL, WILT, age)
    pal = Palette(base, mix(PETAL_LIGHT, WILT, age), mix(PETAL_DARK, WILT, 0.5 * age))
    bend = 6.0 * (1 - 0.3 * age)                     # a slim tube with a gentle curve

    def tube(cc):
        if bud:   # a closed bud: a slim club with a rounded tip
            cc.move_to(-3.5, 0)
            cc.curve_to(-4, -L * 0.5, -7 + bend * 0.5, -L * 0.8, bend * 0.5, -L)
            cc.curve_to(7 + bend * 0.5, -L * 0.8, 4, -L * 0.5, 3.5, 0)
            cc.close_path()
            return
        cc.move_to(-4, 0)
        cc.curve_to(-6, -L * 0.35, -7 + bend, -L * 0.7, -8 + bend, -L * 0.96)
        cc.line_to(8 + bend, -L * 0.96)
        cc.curve_to(7 + bend, -L * 0.7, 6, -L * 0.35, 4, 0)
        cc.close_path()

    if part != "lobes":   # part="body": tube + opening; "lobes": the lip alone, drawn over a bill going in
        st.part(c, tube, pal, 0, -L / 2, L / 2, seed=900 + int(x) % 50, alpha=alpha)
        st.line(c, [(0, -4), (bend * 0.4, -L * 0.5), (bend, -L * 0.9)], 1.4, pal.light, 0.5 * alpha)  # a soft rib
        ellipse(c, 0, -3, 6, 5)                                  # the little green cup at the base
        c.set_source_rgba(*STEM[:3], alpha)
        c.fill()
    if not bud and part == "lobes":
        for k in range(5):
            a = -math.pi / 2 + (k - 2) * 0.62
            ellipse(c, bend + math.cos(a) * 9, -L + math.sin(a) * 6 + 4, 7, 4.2, a)
            c.set_source_rgba(*mix(PETAL_LIGHT, WILT, age)[:3], 0.95 * alpha)
            c.fill()
    if not bud and part == "all":
        for k in range(5):  # five small rounded lobes spreading open at the mouth
            a = -math.pi / 2 + (k - 2) * 0.62
            ellipse(c, bend + math.cos(a) * 9, -L + math.sin(a) * 6 + 4, 7, 4.2, a)
            c.set_source_rgba(*mix(PETAL_LIGHT, WILT, age)[:3], 0.95 * alpha)
            c.fill()
    if not bud and part == "body":
        ellipse(c, bend, -L + 1, 5, 2.4)
        c.set_source_rgba(*PETAL_DARK[:3], 0.75 * alpha)
        c.fill()
    if not bud and part == "all":
        ellipse(c, bend, -L + 1, 5, 2.4)                   # the dark opening
        c.set_source_rgba(*PETAL_DARK[:3], 0.75 * alpha)
        c.fill()
    c.restore()


def flower_mouth(x, y, s, ang, age=0.0):
    a = ang + 0.5 * age * (1 if ang >= 0 else -1)
    px, py = rot_pt(6.0 * (1 - 0.3 * age) * s, -FLOWER_L * s, a)
    return x + px, y + py


def leaf(c, st, x, y, L, w, ang, alpha=1.0):
    c.save()
    c.translate(x, y)
    c.rotate(ang)

    def shape(cc):
        cc.move_to(0, 0)
        cc.curve_to(L * 0.3, -w, L * 0.75, -w * 0.8, L, 0)
        cc.curve_to(L * 0.75, w * 0.8, L * 0.3, w, 0, 0)
        cc.close_path()

    st.part(c, shape, LEAF, L / 2, 0, L / 2, seed=950 + int(x) % 40, alpha=alpha)
    st.line(c, [(4, 0), (L * 0.9, 0)], 2.0, hexc("#a8433a"), 0.6 * alpha)   # firebush leaves: reddish midrib
    c.restore()


def other_flower(c, st, x, y, s, kind, t):
    """'All kinds of flowers': a purple spike and a yellow trumpet (generic, not firebush)."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    st.line(c, [(0, 260), (4 * math.sin(t * 0.8), 0)], 8, STEM)
    if kind == "purple":
        for k in range(6):
            yy = -k * 30
            for d in (-1, 1):
                c.save()
                c.translate(d * 6, yy)
                c.rotate(d * 0.9)

                def tube(cc):
                    ellipse(cc, 0, -26, 9, 28)

                st.part(c, tube, Palette("#8a4fc4", "#c7a2ee", "#4f2680"), 0, -26, 28, seed=970 + k * 2 + (d > 0))
                c.restore()
    else:
        for d in (-1, 1):
            leaf(c, st, 0, 120, 120, 26, -math.pi / 2 + d * 0.9)
        c.save()
        c.rotate(-0.3)

        def trumpet(cc):
            cc.move_to(-10, 0)
            cc.curve_to(-12, -60, -40, -90, -50, -110)
            cc.curve_to(-20, -120, 20, -120, 50, -110)
            cc.curve_to(40, -90, 12, -60, 10, 0)
            cc.close_path()

        st.part(c, trumpet, Palette("#f2c23a", "#ffe58a", "#b8861a"), 0, -60, 60, seed=990)
        c.restore()
    c.restore()


def build(style_name):
    st = styles.get(style_name)
    TEASER = 1.35
    track, Q, caps, end = narrate(SCRIPT, os.path.join(HERE, "voice_cache"), t0=TEASER + 0.15)
    DUR = end + 4.9                      # end card fully readable >= 4 s
    tl = Timeline(DUR, captions=caps)
    ctx = {"style": st, "vignette": bg.vignette(), "watermark": True, "fade_in": 0.0}
    q = Q

    # ================================================================== A. the rainforest edge
    SS = 1.8                                    # Sprout's scale in A
    # the firebush shrub: (stalk tip x, y, [(flower angle, bud?), ...])
    CLUSTERS = [
        (720, 1150, [(-0.35, False), (-0.75, True), (0.05, False), (0.4, True), (0.75, False)]),
        (840, 820, [(-0.45, False), (-0.85, True), (0.0, False), (0.45, False)]),
        (700, 1440, [(-0.9, True), (-0.45, False), (0.0, False), (0.4, True)]),
    ]
    FS = 1.6                                   # flower scale in A: a flower ~ as long as the beak
    HERO = (0, 0)                               # cluster 0, flower 0: Sprinkle's first flower
    NEW = (1, 0)                                # cluster 1, flower 0: the flower she moves into

    def fl_pos(ci, fi):
        cx, cy, fls = CLUSTERS[ci]
        return cx, cy, fls[fi][0]

    PURPLE = (560, 560)
    YELLOW = (540, 1330)

    WILT0 = q["problem"].word("firebush")

    def flower_age(ci, fi, t):
        """Judge pass 1 (#4): mites walk flower to flower on a cluster and ride when the cluster runs out. So from
        the problem line on, Sprinkle's whole cluster browns one flower after another and grows no new buds; the
        fresh flower she moves into is on another cluster. The new flower fades in the closing line."""
        if ci == 0:
            i = [0, 2, 4, 1, 3][fi]
            return 0.85 * ease(prog(t, WILT0 + 0.45 * i, WILT0 + 0.45 * i + 1.3))
        if (ci, fi) == NEW:
            return 0.8 * ease(prog(t, q["cycle"].word("fade") - 0.3, q["cycle"].word("fade") + 1.4))
        return 0.0

    def cluster_flower(c, t, ci, fi):
        cx, cy, fls = CLUSTERS[ci]
        a, bud = fls[fi]
        if bud and ci == 0 and t > q["problem"].start:
            return                                          # no new buds on a spent cluster
        sway = 4 * math.sin(t * 0.9 + ci)
        flower(c, st, cx + sway, cy, FS, a + 0.04 * math.sin(t * 1.3 + fi), age=flower_age(ci, fi, t), bud=bud)

    def shrub(c, t):
        rnd = rng(7)
        # stems from the ground up to each cluster
        for ci, (cx, cy, _) in enumerate(CLUSTERS):
            sway = 4 * math.sin(t * 0.9 + ci)
            st.line(c, [(760 + 40 * ci, 2160), (cx + 40 + sway * 0.5, (cy + 2160) / 2), (cx + sway, cy)], 11, STEM)
        for k in range(16):  # leaves in pairs along the stems
            ci = k % 3
            cx, cy, _ = CLUSTERS[ci]
            yy = lerp(cy + 80, 2000, rnd.random())
            xx = lerp(cx, 760 + 40 * ci, (yy - cy) / (2160 - cy)) + 20
            for d in (-1, 1):
                leaf(c, st, xx, yy, rnd.uniform(130, 190), rnd.uniform(30, 42),
                     -math.pi / 2 + d * rnd.uniform(0.7, 1.2) + 0.05 * math.sin(t + k))
        for ci, (cx, cy, fls) in enumerate(CLUSTERS):
            for fi in range(len(fls)):
                cluster_flower(c, t, ci, fi)

    def mouth_of(ci, fi, t):
        cx, cy, a = fl_pos(ci, fi)
        sway = 4 * math.sin(t * 0.9 + ci)
        return flower_mouth(cx + sway, cy, FS, a + 0.04 * math.sin(t * 1.3 + fi), flower_age(ci, fi, t))

    def sprout_at_tip(tip, ang, s=SS, hover=1.0):
        """Sprout's body position so that his beak tip sits at `tip`."""
        bx, by = sprout.bill_tip(0, 0, s, ang, hover)
        return tip[0] - bx, tip[1] - by

    # Sprout's flight in A: keyframes of (t, x, y, ang, dip) where dip 1 = beak in the flower `at`
    def hero_tip(t):
        return mouth_of(*HERO, t)

    def new_tip(t):
        return mouth_of(*NEW, t)

    BACK_OFF = 70

    def sprout_pose_A(t):
        """Where Sprout is in A, and whether his beak is in a flower. Returns (x, y, ang, phase)."""
        ang = 0.45
        hx, hy = sprout_at_tip(hero_tip(t), ang)
        nx, ny = sprout_at_tip(new_tip(t), 0.40)
        px_, py_ = sprout_at_tip((PURPLE[0] - 14, PURPLE[1] - 60), 0.35)
        yx_, yy_ = sprout_at_tip((YELLOW[0] - 40, YELLOW[1] - 120), 0.45)
        far = (-260, 520)
        keys = [
            (0.0, hx - BACK_OFF, hy - 30, ang),
            (q["flower"].word("drinks") - 0.2, hx - BACK_OFF, hy - 30, ang),
            (q["flower"].word("nectar"), hx, hy, ang),                         # beak in
            (q["sprinkle"].start + 1.0, hx, hy, ang),
            (q["phoresy"].start, hx, hy, ang),                                 # (B/C on screen meanwhile)
            (q["phoresy"].start + 1.2, hx - 60, hy - 160, 0.2),                # off he goes
            (q["harmless"].start + 0.4, 330, 860, 0.1),
            (q["stops"].word("flowers") - 0.4, px_, py_, 0.35),                # purple spike
            (q["stops"].word("flowers") + 0.8, px_, py_, 0.35),
            (q["stops"].word("But") + 0.2, yx_, yy_, 0.45),                    # yellow trumpet
            (q["stops"].word("waits") + 0.4, yx_, yy_, 0.45),
            (q["stops"].word("firebush") + 0.2, nx - BACK_OFF, ny - 30, 0.40),
            (q["know"].start + 0.3, nx, ny, 0.40),                             # beak into the new flower
            (q["eggs"].end, nx, ny, 0.40),
            (q["eggs"].end + 1.5, far[0] + 1500, far[1], 0.0),                 # off, out of frame right
        ]
        for (t0, x0, y0, a0), (t1, x1, y1, a1) in zip(keys, keys[1:]):
            if t < t1:
                k = ease(prog(t, t0, t1))
                return lerp(x0, x1, k), lerp(y0, y1, k), lerp(a0, a1, k)
        _, x, y, a = keys[-1]
        return x, y, a

    def sprout_A(c, t):
        x, y, a = sprout_pose_A(t)
        sprout.draw(c, st, x, y, SS, hover=1.0, phase=t, ang=a, blink=blinking(t, 0.2, 2.9))
        return x, y, a

    def forest(c, t, bird=True, other=None):
        paint(c, bg.rainforest())
        bg.motes(c, t, n=26, y0=300, y1=1500, seed=6, col=(1, 0.98, 0.85), a=0.4)
        other_flower(c, st, PURPLE[0], PURPLE[1], 1.0, "purple", t)
        other_flower(c, st, YELLOW[0], YELLOW[1], 1.0, "yellow", t)
        shrub(c, t)
        if other:
            other(c)
        pose = sprout_A(c, t) if bird else None
        for ci, fi in (HERO, NEW):              # judge #8: a beak goes INTO a flower: the flower is drawn over it
            cluster_flower(c, t, ci, fi)
        return pose

    def nostril_A(t):
        x, y, a = sprout_pose_A(t)
        return sprout.nostril(x, y, SS, a)

    AKEYS = [
        (0.0, 1.1, 520, 1000),
        (q["sprout"].start, 1.0, 540, 1080),
        (q["flower"].word("nectar"), 1.2, 560, 1020),
        (q["sprinkle"].start, 1.6, 640, 980),           # in on the flower (iris into B)
    ]
    cam_A1 = keyed_cam(AKEYS)
    PKEYS = [                                           # the wilting flower (problem line)
        (q["problem"].start - 0.5, 1.9, 680, 1050),
        (q["problem"].end, 2.1, 680, 1040),
    ]
    cam_P = keyed_cam(PKEYS)
    FKEYS = [                                           # the ride
        (q["phoresy"].start, 1.1, 560, 1000),
        (q["harmless"].start, 1.0, 540, 1000),
        (q["stops"].word("firebush"), 1.0, 540, 1000),
        (q["know"].start + 0.4, 1.2, 640, 900),
    ]
    cam_F = keyed_cam(FKEYS)
    EKEYS = [                                           # the ending: the new flower, another bird coming
        (q["cycle"].start - 0.3, 1.5, 840, 860),
        (q["cycle"].end + 0.5, 1.15, 700, 960),
    ]
    cam_E = keyed_cam(EKEYS)

    # ------------------------------------------------------------------ the lens on Sprout's nostril (A)
    LR = 160

    def nostril_lens(c, t, cam, a, peek=0.0, feel=0.0, empty=False, mk=1.0):
        """Lens beside Sprout (above and right of his head, never on him): his face drawn big, Sprinkle tucked in
        the nostril. It rides along with him, clamped into the safe zone."""
        if a <= 0:
            return
        x, y, ang = sprout_pose_A(t)
        nx, ny = sprout.nostril(x, y, SS, ang, phase=t)
        sx, sy = cam.screen(nx, ny)
        LX = clamp(sx + 230, 60 + LR, 900 - LR)          # always up and to the right of his face: it glides with
        LY = clamp(sy - 260, 400 + LR, 1460 - LR)         # him, never swaps sides (judge lessons: no jumps)
        Z = 5.0                                    # lens zoom on top of the camera
        fx_, fy_ = sprout._world(x, y, SS, ang, 1.0, (sprout.NOSTRIL[0] - 10, sprout.NOSTRIL[1] + 3), t)

        def inner(cc):
            paint_bokeh(cc)
            cc.save()
            cc.translate(LX, LY)
            cc.scale(Z * cam.z, Z * cam.z)
            cc.translate(-fx_, -fy_)
            sprout.draw(cc, st, x, y, SS, hover=1.0, phase=t, ang=ang, blink=blinking(t, 0.2, 2.9))
            cc.restore()
            k = Z * cam.z
            ox, oy = LX + (nx - fx_) * k, LY + (ny - fy_) * k
            ra = ang - 0.32
            ellipse(cc, ox, oy, 15, 6, ra)                  # the nostril: a dark slit at the base of the bill
            cc.set_source_rgba(*sprout.BILL_DARK[:3], 0.95)
            cc.fill()
            if not empty:
                # two passengers (the hook says "passengers"): one half in with legs out, Sprinkle peeking
                # (scale ~1.5x true at this zoom — judge #11)
                cc.save()
                ellipse(cc, ox, oy, 15 + 16 * peek, 6 + 18 * peek, ra)
                cc.clip()
                sprinkle.draw_top(cc, st, ox - 9, oy + 3, 0.26 * mk, ang=ra + math.pi * 0.9, feel=t * 2, face=False,
                                  tuck=0.4, phase=t * 0.6)
                sprinkle.draw_top(cc, st, ox + 3, oy - 2 - 6 * peek, 0.28 * mk, ang=ra - math.pi / 2, feel=feel,
                                  face=True, tuck=1 - peek, blink=blinking(t, 1.3, 3.4))
                cc.restore()
            cc.save()                                         # the feather flap over the nostril
            cc.translate(ox, oy)
            cc.rotate(ra)
            cc.move_to(-17, -2)
            cc.curve_to(-8, -11, 8, -11, 17, -3)
            cc.set_source_rgba(*sprout.GREEN.light[:3], 0.9)
            cc.set_line_width(4)
            cc.stroke()
            cc.restore()

        leader(c, LX - LR * 0.6, LY + LR * 0.6, sx, sy, 0.8 * a)
        lens(c, LX, LY, LR, inner, a)
        return LX, LY

    def paint_bokeh(cc):
        cc.set_source_surface(bg.bokeh(), 0, 0)
        cc.paint()

    # ================================================================== 0. teaser + hook (frame 0 = thumbnail)
    def s_hook(c, t, ctx):
        cam = cam_A1(t)
        c.save()
        cam.apply(c)
        forest(c, t)
        c.restore()
        nostril_lens(c, t, cam, 1.0, peek=0.6 + 0.4 * math.sin(t * 2), feel=t, mk=1.3)
        fade = 1 - ease(prog(t, q["hook"].start - 0.2, q["hook"].start + 0.3))
        label(c, "Passengers... in his nose?", 540, TOP_LABEL_Y - 120, fade, size=50)

    tl.add(s_hook, 0.0, q["sprout"].start + 0.3, trans_dur=0.3)

    # ================================================================== 1. Sprout and the firebush
    def s_sprout(c, t, ctx):
        cam = cam_A1(t)
        c.save()
        cam.apply(c)
        x, y, a = forest(c, t)
        c.restore()
        hx, hy = cam.screen(x + 40 * SS, y - 90 * SS)
        tag(c, "Sprout", clamp(hx, 230, 720), hy, window(t, q["sprout"].word("Sprout") + 0.1, q["flower"].start + 0.3, 0.3, 0.3),
            sub="weighs about 5 grams")
        fx, fy = cam.screen(*CLUSTERS[1][:2])
        tag(c, "firebush", clamp(fx - 40, 260, 660), fy - 150, window(t, q["flower"].word("firebush") - 0.3, q["sprinkle"].start + 0.4, 0.3, 0.3),
            sub="tube flowers, nectar at the bottom", pointer=False)

    tl.add(s_sprout, q["sprout"].start, q["sprinkle"].start + 0.6, transition="cut")

    # ================================================================== B. inside the flower
    BKEYS = [
        (q["sprinkle"].start, 1.0, 540, 1000),
        (q["sprinkle"].word("Sprinkle") + 0.3, 1.5, 520, 900),    # in on her as she walks in
        (q["size"].start, 1.5, 500, 1050),
        (q["home"].start + 0.3, 1.6, 470, 1250),                 # down to the nectar
        (q["home"].word("pollen"), 1.7, 440, 1320),              # the pollen grain
        (q["home"].word("eggs"), 1.6, 540, 1290),                # her eggs
        (q["home"].end + 1.0, 1.35, 520, 1250),
    ]
    cam_B1 = keyed_cam(BKEYS)
    B2KEYS = [
        (q["fly"].start, 1.5, 330, 680),                         # close on her reach
        (q["ride"].start, 1.3, 360, 720),
        (q["arrive"].start, 1.0, 540, 900),                      # wide: the beak comes down
        (q["dip"].start + 0.5, 1.0, 560, 1000),
        (q["dip"].end, 1.25, 580, 1150),
    ]
    cam_B2 = keyed_cam(B2KEYS)
    B3KEYS = [
        (q["eggs"].start - 0.3, 1.2, 540, 1000),
        (q["eggs"].word("eggs"), 1.6, 530, 1260),
        (q["eggs"].end + 0.6, 1.75, 540, 1250),
    ]
    cam_B3 = keyed_cam(B3KEYS)
    MS_B = 1.6
    POLLEN = [(300, 980), (760, 1100), (420, 1300), (690, 1380), (220, 1240), (840, 760), (560, 860)]

    def pollen(c, t, eaten=()):
        for i, (x, y) in enumerate(POLLEN):
            if i in eaten:
                continue
            r = 13 + 3 * (i % 3)
            c.arc(x, y + 2 * math.sin(t + i), r, 0, TAU)
            c.set_source_rgba(*hexc("#f6d24a"))
            c.fill_preserve()
            c.set_source_rgba(*hexc("#b8901a")[:3], 0.8)
            c.set_line_width(2)
            c.stroke()
            c.arc(x - r * 0.3, y - r * 0.3 + 2 * math.sin(t + i), r * 0.3, 0, TAU)
            c.set_source_rgba(1, 1, 0.9, 0.6)
            c.fill()

    def mite_walk(t, pts, t0, t1):
        """Position + heading along a polyline from t0 to t1 (eased)."""
        k = ease(prog(t, t0, t1))
        L = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
        d = k * sum(L)
        for (a, b), l in zip(zip(pts, pts[1:]), L):
            if d <= l or l == L[-1]:
                f = min(1.0, d / l if l else 0)
                return lerp(a[0], b[0], f), lerp(a[1], b[1], f), math.atan2(b[1] - a[1], b[0] - a[0]), 0 < k < 1
            d -= l
        return pts[-1][0], pts[-1][1], 0.0, False

    EGGS_T = q["home"].word("eggs")

    def lay(c, t, T0, P, n=3):
        """Eggs come out from UNDER the middle of her body (mites lay from an opening on the underside between
        the leg bases), slide out behind her, then she steps forward, clear of them. Draw before the mite."""
        for i in range(n):
            k = ease(prog(t, T0 + 0.35 * i, T0 + 0.35 * i + 0.45))
            if k <= 0:
                continue
            ex = P[0] + lerp(0, (i - 1) * 36, k)
            ey = P[1] + lerp(10, 112 + 8 * (i % 2), k)
            sprinkle.draw_egg(c, st, ex, ey, 1.4 * min(1.0, 0.5 + k), ang=0.4 * i)

    def laying_pose(t, T0, P, n=3):
        step = ease(prog(t, T0 + 0.35 * n + 0.3, T0 + 0.35 * n + 1.0))
        return P[0], P[1] - 80 * step, -math.pi / 2, 0 < step < 1

    def s_tube(c, t, ctx):
        cam = cam_B1(t)
        c.save()
        cam.apply(c)
        paint(c, bg.flower_tube())
        bg.motes(c, t, n=20, y0=300, y1=1450, seed=12, col=(1, 0.95, 0.8), a=0.35)
        eaten = (2,) if t > q["home"].word("pollen") + 0.4 else ()
        pollen(c, t, eaten)
        EP = (560, 1230)                                  # where she lays
        lay(c, t, EGGS_T, EP)
        # walk: in from the top on "lives Sprinkle", to the nectar edge (sip), to a pollen grain, to her laying spot
        path = [(540, 760), (500, 1000), (470, 1200), (430, 1370)]
        x, y, h, moving = mite_walk(t, path, q["sprinkle"].start - 0.3, q["home"].word("nectar") - 0.1)
        face = math.pi / 2
        if t > q["home"].word("nectar") + 0.6:
            x, y, h, moving = mite_walk(t, [(430, 1370), (422, 1345)], q["home"].word("nectar") + 0.6, q["home"].word("pollen"))
            face = -math.pi / 2
        if t > q["home"].word("pollen") + 0.5:
            x, y, h, moving = mite_walk(t, [(422, 1345), (480, 1290), EP], q["home"].word("pollen") + 0.5, EGGS_T - 0.25)
            face = -math.pi / 2
        if t > EGGS_T - 0.25:
            x, y, h, moving = laying_pose(t, EGGS_T, EP)
        sip = window(t, q["home"].word("nectar") - 0.1, q["home"].word("nectar") + 0.7, 0.1, 0.2)
        sprinkle.draw_top(c, st, x, y + 6 * sip, MS_B, phase=t * 1.4, run=0.3 if moving else 0.0,
                          feel=t * 1.5, ang=h if moving else face, face=True, blink=blinking(t, 0.6, 3.1))
        c.restore()
        mx, my = cam.screen(x, y - 70)
        tag(c, "Sprinkle", clamp(mx, 200, 760), my - 30,
            window(t, q["sprinkle"].word("Sprinkle") + 0.1, q["size"].start + 0.2, 0.3, 0.3),
            sub="a mite: a tiny cousin of spiders")
        size_card(c, t, window(t, q["size"].start - 0.1, q["home"].start + 0.4, 0.3, 0.3))

    def size_card(c, t, a):
        """A 1 mm scale bar with Sprinkle on it, on a card of its own (a size comparison never goes inside a
        magnified setting — judge lessons)."""
        if a <= 0:
            return
        from engine import text as tx_
        from engine.core import rounded_rect
        from engine.scene import soft_bubble
        k = back_out(min(1.0, a * 1.3))
        c.save()
        c.translate(480, 760)
        c.scale(0.9 + 0.1 * k, 0.9 + 0.1 * k)
        c.translate(-480, -760)
        c.push_group()
        rounded_rect(c, 110, 560, 740, 380, 36)
        c.set_source_rgba(1.0, 0.982, 0.95, 1.0)
        c.fill()
        soft_bubble(c, 110, 560, 740, 380, 1.0, r=36)
        x0, x1, yb = 180, 780, 860
        c.move_to(x0, yb)
        c.line_to(x1, yb)
        c.set_source_rgba(*INK[:3], 0.8)
        c.set_line_width(4)
        c.stroke()
        for i in range(11):
            tx = lerp(x0, x1, i / 10)
            c.move_to(tx, yb)
            c.line_to(tx, yb - (26 if i in (0, 5, 10) else 14))
            c.stroke()
        tx_.center(c, "0", x0, yb + 44, 30, INK)
        tx_.center(c, "1 mm", x1, yb + 44, 30, INK)
        # Sprinkle, 0.5 mm long including her mouthparts (body ~92 units long at scale 1)
        ms = (x1 - x0) * 0.5 / 100
        sprinkle.draw_top(c, st, x0 + 150, yb - 150, ms, feel=t * 1.5, face=True, phase=0.0)
        c.pop_group_to_source()
        c.paint_with_alpha(min(1.0, a))
        c.restore()

    tl.add(s_tube, q["sprinkle"].start, q["problem"].start, transition="iris", trans_dur=0.6,
           iris_center=lambda t: (540, 1000), iris_r0=60)

    # ================================================================== the problem: the flower wilts (A, close)
    def s_wilt(c, t, ctx):
        cam = cam_P(t)
        c.save()
        cam.apply(c)
        forest(c, t, bird=False)
        # time passing: the light moves (a sun-glow sliding across)
        sx_ = lerp(200, 1000, prog(t, q["problem"].word("firebush"), q["problem"].end + 0.3))
        g = cairo.RadialGradient(sx_, 500, 0, sx_, 500, 500)
        g.add_color_stop_rgba(0, 1, 0.9, 0.7, 0.25)
        g.add_color_stop_rgba(1, 1, 0.9, 0.7, 0)
        c.set_source(g)
        c.paint()
        c.restore()

    tl.add(s_wilt, q["problem"].start, q["fly"].start, transition="cut")

    # ================================================================== B2. can't fly; the beak arrives
    BEAK_IN = q["arrive"].start + 0.3

    def beak_B(c, t):
        """The beak coming down the flower's tube from the top: huge at this zoom, black at the tip."""
        k = ease(prog(t, BEAK_IN, BEAK_IN + 0.9))
        out = ease(prog(t, q["run"].end + 0.4, q["run"].end + 1.0))
        tip_y = lerp(-200, 1420, k) - 1700 * out      # judge #10: down to the nectar
        if tip_y < -150:
            return None
        bx = 540 + 6 * math.sin(t * 9)                       # hovering: tiny tremor
        c.move_to(bx - 170, -300)
        c.curve_to(bx - 140, tip_y - 500, bx - 50, tip_y - 120, bx, tip_y)
        c.curve_to(bx + 50, tip_y - 120, bx + 140, tip_y - 500, bx + 170, -300)
        c.close_path()
        g = cairo.LinearGradient(0, tip_y - 900, 0, tip_y)
        g.add_color_stop_rgba(0, *sprout.BILL)
        g.add_color_stop_rgba(0.55, *sprout.BILL_DARK)
        g.add_color_stop_rgba(1, *sprout.BILL_DARK)
        c.set_source(g)
        c.fill()
        ellipse(c, bx - 60, tip_y - 300, 18, 160, 0.06)
        c.set_source_rgba(1, 1, 1, 0.18)
        c.fill()
        return bx, tip_y

    def s_tube2(c, t, ctx):
        cam = cam_B2(t)
        c.save()
        cam.apply(c)
        paint(c, bg.flower_tube())
        pollen(c, t, (2,))
        # the shadow of the bird first, then the beak
        sh = window(t, q["arrive"].start - 0.2, q["dip"].end, 0.4, 0.4)
        if sh > 0:
            g = cairo.RadialGradient(540, 200, 0, 540, 200, 700)
            g.add_color_stop_rgba(0, 0.1, 0.15, 0.05, 0.25 * sh)
            g.add_color_stop_rgba(1, 0.1, 0.15, 0.05, 0)
            c.set_source(g)
            c.paint()
        tip = beak_B(c, t)
        # Sprinkle near the mouth of the flower: a little hop on "fly" (and lands), waits, then runs to the beak
        # "can't fly": she reaches up, front legs waving, and settles back (pass 2 #7: a hop showed a mite that
        # jumps — these mites can't). She waits on the wall BESIDE the beak and steps on only after "seconds".
        reach = window(t, q["fly"].word("fly") - 0.1, q["fly"].word("fly") + 0.9, 0.2, 0.4)
        W0 = (310, 700)
        x, y, h, moving = W0[0], W0[1], -math.pi / 2 + 0.3, False
        GO = q["dip"].word("seconds") - 0.1
        if t > GO:
            tx, ty = (tip[0] + 10, min(tip[1] - 220, 1150)) if tip else (550, 1150)
            x, y, h, moving = mite_walk(t, [W0, (380, 950), (tx, ty)], GO, q["dip"].end + 0.35)
            if t > q["dip"].end + 0.35:
                h, moving = -math.pi / 2, False
        sprinkle.draw_top(c, st, x, y, MS_B * (1 + 0.07 * reach), phase=t * 2, run=1.0 if moving else 0.0,
                          feel=t * (9 if reach > 0.2 else (3 if t > q["ride"].start else 1.5)), ang=h, face=True,
                          blink=blinking(t, 0.6, 3.1))
        c.restore()

    tl.add(s_tube2, q["fly"].start, q["run"].start, transition="cut")

    # ================================================================== C. the beak close-up (true scale)
    SC = 5.0                                         # Sprout's scale in C
    NOSE_C = (450, 780)                              # where his nostril sits (scene coords): head clear of the badge
    ANG_C = 1.05                                     # the beak on a steep diagonal down into the flower

    def sprout_C(t):
        """Sprout's origin for C, so the nostril is at NOSE_C (a small hover tremor)."""
        nx, ny = sprout.nostril(0, 0, SC, ANG_C)            # (bob left out: the head bobs, the anchor doesn't)
        return NOSE_C[0] - nx + 3 * math.sin(t * 9), NOSE_C[1] - ny + 2 * math.sin(t * 7)

    def beak_point(t, u):
        """Point on the top of the beak, u=0 at the tip .. 1 at the nostril, and the beak's direction."""
        x, y = sprout_C(t)
        a = (sprout.BILL_END[0] - 6, sprout.BILL_END[1] - 2)
        b = (sprout.BILL_BASE[0] + 10, sprout.BILL_BASE[1] - 6.5)
        p = (lerp(a[0], b[0], u), lerp(a[1] + 1.0, b[1] + 1.0, u))      # on the top edge of the beak
        if u > 0.92:
            p = (lerp(p[0], sprout.NOSTRIL[0], (u - 0.92) / 0.08), lerp(p[1], sprout.NOSTRIL[1], (u - 0.92) / 0.08))
        wx, wy = sprout._world(x, y, SC, ANG_C, 1.0, p, t)
        tx, ty = sprout._world(x, y, SC, ANG_C, 1.0, a, t)
        bx_, by_ = sprout._world(x, y, SC, ANG_C, 1.0, b, t)
        return wx, wy, math.atan2(ty - by_, tx - bx_)

    MITE_C = 0.5 / 20 * 102 * SC / 92              # true scale: 0.5 mm mite vs a 20 mm beak (102 units long)

    def flower_C(c, t, part, W, Z, age=0.0):
        x, y = sprout_C(t)
        tx, ty = sprout._world(x, y, SC, ANG_C, 1.0, sprout.BILL_END, t)
        fs = SC * FS / SS
        # the flower's mouth around the beak tip, its tube running away down-right
        bx_, by_ = sprout._world(x, y, SC, ANG_C, 1.0, sprout.BILL_BASE, t)
        th = math.atan2(ty - by_, tx - bx_)
        a = th - math.pi / 2                           # the tube lines up with the beak, its mouth facing the bird
        px, py = rot_pt(6.0 * fs, -FLOWER_L * fs * 0.9, a)
        base = (tx - px, ty - py)
        if part == "body":                             # a short stalk anchors it (judge pass 2 #12)
            d = (math.cos(th), math.sin(th))
            st.line(c, [W(base), W((base[0] + d[0] * 160, base[1] + d[1] * 160 + 60))], 22 * Z, STEM)
        X, Y = W(base)
        flower(c, st, X, Y, fs * Z, a, age=age, part=part)

    def world_C(c, t, mite=None, age=0.0, Z=1.0, focus=(0.0, 0.0), at=(0.0, 0.0)):
        """The beak close-up. With Z > 1 (inside the lens) the bird and the flower are drawn AT that scale instead of
        through a zoomed context, so their ink outlines stay thin (judge pass 2 #2: a 6x-zoomed outline turned the
        red bill black). Layers: the flower's tube and opening, the bird, the flower's lip over the bill, the mites."""
        def W(p):
            return (at[0] + (p[0] - focus[0]) * Z, at[1] + (p[1] - focus[1]) * Z) if Z != 1.0 else p
        paint(c, bg.bokeh())
        flower_C(c, t, "body", W, Z, age)
        x, y = sprout_C(t)
        X, Y = W((x, y))
        sprout.draw(c, st, X, Y, SC * Z, hover=1.0, phase=t, ang=ANG_C, blink=blinking(t, 0.2, 2.9))
        flower_C(c, t, "lobes", W, Z, age)
        if mite:
            c.save()
            if Z != 1.0:
                c.translate(*at)
                c.scale(Z, Z)
                c.translate(-focus[0], -focus[1])
            mite(c)
            c.restore()

    def mite_on_beak(c, t, u, toward_head=True, run=1.0, tuck=0.0, alpha=1.0, s_mult=1.0):
        px, py, th = beak_point(t, u)
        c.save()
        c.translate(px, py)
        c.rotate(th)
        if toward_head:
            c.scale(-1, 1)
        ms = MITE_C * s_mult
        sprinkle.draw(c, st, 0, -sprinkle.FEET_Y * ms, ms, phase=t * 2.5, run=run, feel=t * 3, tuck=tuck,
                      face=True, blink=blinking(t, 0.6, 3.1), alpha=alpha)
        c.restore()
        return px, py

    LC = (700, 560, 175)                              # lens in C (upper right, inside the safe zone)

    def lens_C(c, t, focus, a, mite):
        """Lens following the mite on the beak: the same world, 4x closer."""
        if a <= 0:
            return
        lx, ly, lr = LC
        Z = 6.0

        def inner(cc):
            world_C(cc, t, mite=mite, Z=Z, focus=focus, at=(lx, ly))

        leader(c, lx - lr * 0.6, ly + lr * 0.6, focus[0], focus[1], 0.8 * a)
        lens(c, lx, ly, lr, inner, a)

    RUN0, RUN1 = q["run"].start + 0.1, q["run"].word("nostril") - 0.1

    def s_beak(c, t, ctx):
        u = ease(prog(t, RUN0, RUN1))
        tuck = ease(prog(t, RUN1, RUN1 + 0.5))
        gone = ease(prog(t, RUN1 + 0.3, RUN1 + 0.8))

        def m(cc):
            if gone < 1:
                mite_on_beak(cc, t, min(1.0, u), run=1.0 if 0 < u < 1 else 0.0, tuck=tuck, alpha=1 - gone)

        # the leap (static line): ANOTHER mite (the line says "mites") waits on the flower's upper lip, front legs
        # raised; sparks on "electricity"; on "leap" she shoots across the gap onto the beak (judge #1)
        L0 = q["static"].word("electricity")
        LEAP = q["static"].word("leap")
        lk = ease(prog(t, LEAP - 0.05, LEAP + 0.17))
        land = window(t, LEAP + 0.17, LEAP + 0.45, 0.02, 0.2)

        def leap_points(t):
            sx0, sy0, th = beak_point(t, 0.05)
            up = (math.sin(th), -math.cos(th))
            S = (sx0 + up[0] * 22, sy0 + up[1] * 22)          # on the petal, beside the beak
            ex, ey, _ = beak_point(t, 0.13)                   # where she lands on the beak
            return S, (ex, ey), th

        def m2(cc):
            if t < q["static"].start - 0.2:
                return
            S, E, th = leap_points(t)
            walk = ease(prog(t, LEAP + 0.5, q["phoresy"].start + 0.3))
            if lk >= 1:
                px, py, _ = beak_point(t, lerp(0.13, 0.3, walk))
            else:
                px = lerp(S[0], E[0], lk)
                py = lerp(S[1], E[1], lk)                     # straight: pulled across, not a jump (pass 2 #7)
            spark = window(t, L0 - 0.1, LEAP + 0.1, 0.2, 0.15)
            if spark > 0:                                     # flickering zigzags from her front legs to the beak
                fr = int(t * 15)
                rz = rng(fr)
                dx, dy = E[0] - px, E[1] - py
                Ln = math.hypot(dx, dy) or 1.0
                nx_, ny_ = -dy / Ln, dx / Ln
                for i in range(3):
                    if (fr + i) % 3 == 0:
                        continue                              # flicker
                    p0 = (px + nx_ * (i - 1) * 1.5, py - 2 + ny_ * (i - 1) * 1.5)
                    p1 = (E[0] + dx / Ln * (i - 1) * 2.5, E[1] + dy / Ln * (i - 1) * 2.5)
                    pts = [p0]
                    for kk in range(1, 5):
                        f = kk / 5
                        o = rz.uniform(-2.6, 2.6)
                        pts.append((lerp(p0[0], p1[0], f) + nx_ * o, lerp(p0[1], p1[1], f) + ny_ * o))
                    pts.append(p1)
                    for wdt, col, al in ((1.8, (0.55, 0.9, 1.0), 0.35), (0.55, (1.0, 0.97, 0.88), 0.95)):
                        cc.move_to(*pts[0])
                        for pp in pts[1:]:
                            cc.line_to(*pp)
                        cc.set_source_rgba(col[0], col[1], col[2], al * spark)
                        cc.set_line_width(wdt)
                        cc.stroke()
            if 0 < lk < 1:                                   # motion streak
                for j in range(3):
                    f = max(0.0, lk - 0.15 * (j + 1))
                    qx, qy = lerp(S[0], E[0], f), lerp(S[1], E[1], f)
                    cc.arc(qx, qy - 2, 2.2 - 0.5 * j, 0, TAU)
                    cc.set_source_rgba(1, 0.95, 0.8, 0.5 - 0.12 * j)
                    cc.fill()
            cc.save()
            cc.translate(px, py)
            cc.rotate(th)
            cc.scale(-1, 1 - 0.25 * land)                     # squash on landing
            ms = MITE_C
            sprinkle.draw(cc, st, 0, -sprinkle.FEET_Y * ms, ms, phase=t * 2, run=1.0 if walk > 0 and walk < 1 else 0.0,
                          feel=t * (6 if lk < 1 else 3), face=True, alpha=clamp((t - q["static"].start + 0.2) / 0.4),
                          tuck=0.0)
            cc.restore()

        def mites(cc):
            m(cc)
            m2(cc)

        c.save()
        world_C(c, t, mite=mites)
        c.restore()
        # the lens follows Sprinkle, then the leaping mite
        if t < q["static"].start - 0.3:
            fx, fy, _ = beak_point(t, min(1.0, u))
        else:                                               # between her petal and her landing spot
            S, E, _ = leap_points(t)
            fx, fy = (S[0] + E[0]) / 2, (S[1] + E[1]) / 2
        a = window(t, q["run"].start - 0.1, q["phoresy"].start + 0.2, 0.3, 0.3)
        lens_C(c, t, (fx, fy), a, mites)
        label(c, "seen in a 2025 lab study", 480, 1220,
              window(t, q["static"].word("Scientists"), q["phoresy"].start + 0.2, 0.3, 0.3), size=36)

    tl.add(s_beak, q["run"].start, q["phoresy"].start + 0.3, transition="cut")

    # ================================================================== the ride (A): phoresy, all kinds of flowers
    def s_ride(c, t, ctx):
        cam = cam_F(t)
        c.save()
        cam.apply(c)
        forest(c, t)
        c.restore()
        peek = window(t, q["know"].start - 0.2, q["off"].start + 0.4, 0.4, 0.2)
        la = max(window(t, q["phoresy"].start - 0.3, q["stops"].word("visits"), 0.4, 0.4),
                 window(t, q["stops"].word("But") - 0.1, q["off"].start + 0.4, 0.4, 0.3))
        nostril_lens(c, t, cam, la, peek=peek, feel=t * (4 if peek > 0.3 else 1))
        label(c, "say it: FOR-uh-see", 480, 1300,
              window(t, q["phoresy"].word("phoresy"), q["harmless"].start + 0.3, 0.3, 0.3), size=36)

    tl.add(s_ride, q["phoresy"].start, q["off"].start + 0.3, transition="cut")

    # ================================================================== C2. down the beak into the new flower
    OFF0, OFF1 = q["off"].start + 0.3, q["off"].word("flower") - 0.1

    def s_off(c, t, ctx):
        u = 1 - ease(prog(t, OFF0, OFF1))
        out = ease(prog(t, OFF0 - 0.3, OFF0 + 0.2))

        def m(cc):
            if u > 0.02:
                mite_on_beak(cc, t, u, toward_head=False, run=1.0 if 0.02 < u < 1 else 0.0, tuck=1 - out,
                             alpha=clamp((u - 0.02) / 0.06))

        world_C(c, t, mite=m)
        fx, fy, _ = beak_point(t, max(0.05, u))
        lens_C(c, t, (fx, fy), window(t, q["off"].start, OFF1 + 0.5, 0.3, 0.3), m)

    tl.add(s_off, q["off"].start, q["eggs"].start + 0.3, transition="cut")

    # ================================================================== B3. a new flower, new eggs
    def s_eggs(c, t, ctx):
        cam = cam_B3(t)
        c.save()
        cam.apply(c)
        paint(c, bg.flower_tube(seed=44))
        pollen(c, t, eaten=(2, 6))                     # no grains under her path (judge #2: legs never pierce)
        E = q["eggs"].word("eggs")
        EP = (520, 1230)
        lay(c, t, E, EP)
        x, y, h, moving = mite_walk(t, [(540, 900), EP], q["eggs"].start - 0.3, E - 0.3)
        if t > E - 0.3:
            x, y, h, moving = laying_pose(t, E, EP)
        sprinkle.draw_top(c, st, x, y, MS_B, phase=t * 1.4, run=0.3 if moving else 0.0, feel=t * 1.5,
                          ang=h if moving else -math.pi / 2, face=True, blink=blinking(t, 0.6, 3.1), happy=0.6)
        c.restore()

    tl.add(s_eggs, q["eggs"].start, q["cycle"].start + 0.3, transition="iris", trans_dur=0.3,
           iris_center=lambda t: beak_point(t, 0.0)[:2], iris_r0=60)        # opens on the flower mouth

    # ================================================================== the ending (A): the flower fades, another bird
    OTHER = Palette("#3f8f9a", "#9fd2da", "#1f5560")         # a bluer green: plainly another bird

    def s_end_A(c, t, ctx):
        cam = cam_E(t)
        c.save()
        cam.apply(c)

        def bird2(cc):
            # judge pass 2 #1: a path high above the yellow flower, to a fresh firebush on the top cluster; the bill
            # is in the mouth by "by" and holds there until the end card
            k = ease(prog(t, q["cycle"].word("another") - 0.9, q["cycle"].word("by") - 0.1))
            tip = mouth_of(1, 2, t)
            x, y = sprout_at_tip(tip, 0.35)
            px = lerp(-320, x, k)
            py = lerp(380, y, k) - 60 * math.sin(math.pi * k)
            sprout.draw(cc, st, px, py, SS, hover=1.0, phase=t, ang=0.35, plumage=OTHER, blink=blinking(t, 0.9, 3.3))
            cluster_flower(cc, t, 1, 2)                        # the flower over the arriving bill

        forest(c, t, bird=False, other=bird2)
        c.restore()

    tl.add(s_end_A, q["cycle"].start, q["cycle"].end + 1.2, transition="cut")

    # ================================================================== end card
    def s_end(c, t, ctx):
        from engine import text as tx
        t0 = q["cycle"].end + 0.5
        c.save()
        c.translate(0, ctx.get("lift", 170))
        paint(c, bg.parchment())
        ta = ease(prog(t, t0, t0 + 0.4))
        c.push_group()
        sprout.draw(c, st, 380, 470, 1.15, hover=1.0, phase=t, ang=0.15, blink=blinking(t, 0.2, 2.9))
        for d in (-1, 1):
            leaf(c, st, 720, 650, 110, 26, -math.pi / 2 + d * 1.1)
        for a_ in (-0.6, -0.15, 0.3):
            flower(c, st, 720, 640, 1.25, a_)
        sprinkle.draw_top(c, st, 760, 380, 0.9, feel=t * 1.5, face=True, ang=-0.4, blink=blinking(t, 0.6, 3.1))
        c.pop_group_to_source()
        c.paint_with_alpha(ta)
        tx.center(c, "Proctolaelaps kirmsei", 480, 790, 64, INK, alpha=ta, italic=True)
        tx.center(c, "a hummingbird flower mite", 480, 850, 38, hexc("#8a5a3a"), alpha=ta * 0.9, italic=True)
        tx.center(c, "rides a rufous-tailed hummingbird,", 480, 912, 34, hexc("#8a5a3a"), alpha=ta * 0.9, italic=True)
        tx.center(c, "Amazilia tzacatl, between firebush", 480, 956, 34, hexc("#8a5a3a"), alpha=ta * 0.9, italic=True)
        tx.center(c, "flowers, Hamelia patens", 480, 1000, 34, hexc("#8a5a3a"), alpha=ta * 0.9, italic=True)
        brand_plate(c, 540, 1150, ease(prog(t, t0 + 0.2, t0 + 0.7)))
        c.restore()

    tl.add(s_end, q["cycle"].end + 0.5, DUR + 0.1, trans_dur=0.7)

    # ================================================================== audio
    moods = [(0.0, "curious"), (q["sprout"].start, "cozy"), (q["sprinkle"].start, "wonder"),
             (q["problem"].start, "mystery"), (q["arrive"].start, "playful"), (q["static"].start, "wonder"),
             (q["phoresy"].start, "cozy"), (q["stops"].start, "playful"), (q["eggs"].start, "cozy"),
             (q["cycle"].start, "finale")]
    make_audio = episode_audio(DUR, Q, SCRIPT, SFX, track, moods)

    return tl, ctx, make_audio, Q


LOOK = ["teaser", "sprout", "firebush", "sprinkle", "size", "home", "wilt", "fly", "beak", "run", "nostril",
        "static", "phoresy", "stops", "know", "off", "eggs", "fade", "another", "end"]


def look_times(Q):
    q = Q
    return dict(zip(LOOK, [
        0.0, q["sprout"].word("hummingbird"), q["flower"].word("firebush") + 0.4, q["sprinkle"].word("mite"),
        q["size"].word("millimetre"), q["home"].word("eggs") + 0.6, q["problem"].end, q["fly"].word("fly") + 0.1,
        q["dip"].word("seconds"), q["run"].word("up") + 0.2, q["run"].word("nostril") + 0.3, q["static"].word("leap"),
        q["phoresy"].word("phoresy") + 0.3, q["stops"].word("But"), q["know"].word("arrived"),
        q["off"].word("beak") + 0.2, q["eggs"].word("eggs") + 0.6, q["cycle"].word("fade") + 1.0,
        q["cycle"].word("come") + 0.2, q["cycle"].end + 2.5]))


def key_times(Q):
    return list(look_times(Q).values())


def main():
    """`python -m episodes.<pkg>.episode stills|look|render|captions|check` — same as `python -m engine.ep <cmd> <ep>`."""
    from engine.ep import episode_main
    episode_main(__file__)


if __name__ == "__main__":
    main()
