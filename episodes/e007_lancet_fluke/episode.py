"""Episode 007 — Peanut & Willow: a lancet liver fluke steers an ant up a grass blade (snail -> ant -> cow).

Settings, one keyed camera each visit (judge lessons: "one setting, one camera"):
  A  down in the grass at an ant's eye level (bg.grassland), one hero blade. Day, evening and the cold night are
     the SAME painting tinted with a multiply (`tint`), so the light can change inside a shot
  B  inside Peanut's head, magnified (bg.ant_head): her brain, the nerve knot under it, Willow beside the knot
  E  the meadow, wide (bg.meadow): Clover. At this scale an ant is a speck, so Peanut, the flukes and the eggs
     are only ever seen inside a lens there
Scale (facts.md): ant < 1 cm, snail ~1.5 cm, slime ball ~ a quarter of the ant, young fluke ~ a third of the brain.
Run:
    .venv/Scripts/python -m engine.ep look e007
    .venv/Scripts/python -m engine.ep render e007
"""
import math
import os

import cairo

from characters import button, clover, peanut, willow
from engine import backgrounds as bg
from engine import style as styles
from engine.core import TAU, Palette, clamp, ease, ellipse, hexc, lerp, prog, rng, rot_pt, smooth_path, window
from engine.scene import Timeline, label, leader, sparkles, tag
from engine.voice import narrate
from engine.kit import blinking, brand_plate, episode_audio, keyed_cam, lens, paint
from episodes.e007_lancet_fluke.script import SCRIPT, SFX

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = "007-peanut-and-willow"
INK = hexc("#3a2a1a")
TOP_LABEL_Y = 560            # scene coords (screen + 170)

GY = bg.GRASS_GROUND         # the soil line in A
BX = 600                     # hero blade: base x
BH = 900                     # hero blade: height
UC = 0.74                    # where Peanut's feet are on the blade when she clamps (0 base .. 1 tip)
PS = 1.25                    # Peanut's scale in A
TINTS = {"day": (1.0, 1.0, 1.0), "dusk": (0.95, 0.80, 0.88), "night": (0.64, 0.78, 1.0)}
BLADE = (hexc("#3f6a2c"), hexc("#6fa04a"), hexc("#a6cc78"))
MOON = (200, 560)            # A: the evening / night moon (world)
BRAIN = peanut.BRAIN_PAL
PIPE = Palette("#e9b98f", "#fbe0c4", "#b98458", "#7a5030")
LEAF = Palette("#6aa24a", "#a2cc7c", "#3f6a2c")
PAT = Palette("#7a5a36", "#a8845a", "#4a341c")


def tint(c, rgb):
    """Evening / night light: multiply the finished picture (judge lessons: never a grey dim)."""
    if min(rgb) > 0.995:
        return
    c.save()
    c.set_operator(cairo.OPERATOR_MULTIPLY)
    c.set_source_rgb(*rgb)
    c.paint()
    c.restore()


def light_fn(keys):
    """keys = [(t, 'day'|'dusk'|'night'), ...]: that light from t on, eased in over 1 s. Returns
    f(t) -> (rgb, night 0..1, day 0..1)."""
    def f(t):
        name = keys[0][1]
        rgb, night, day = list(TINTS[name]), float(name == "night"), float(name == "day")
        for t0, name in keys[1:]:
            k = ease(prog(t, t0, t0 + 1.0))
            rgb = [lerp(a, b, k) for a, b in zip(rgb, TINTS[name])]
            night, day = lerp(night, float(name == "night"), k), lerp(day, float(name == "day"), k)
        return tuple(rgb), night, day
    return f


def flat(c, pts):
    """Dense points along the smooth curve through pts."""
    c.save()
    c.new_path()
    smooth_path(c, pts)
    c.set_tolerance(0.3)
    out = [p for kind, p in c.copy_path_flat() if kind in (cairo.PATH_MOVE_TO, cairo.PATH_LINE_TO)]
    c.new_path()
    c.restore()
    return out


def taper(c, pts, w0, w1, cols=BLADE, alpha=1.0):
    """A grass blade: a tapering ribbon with a dark edge and a light midrib, drawn through every point."""
    f = flat(c, pts)
    d = [f[0]]
    for p0, p1 in zip(f, f[1:]):                      # short, even steps: long steps showed as bamboo joints
        k = max(1, int(math.dist(p0, p1) / 7))
        d += [(lerp(p0[0], p1[0], i / k), lerp(p0[1], p1[1], i / k)) for i in range(1, k + 1)]
    n = max(1, len(d) - 1)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for col, dw, k in ((cols[0], 6, 1.0), (cols[1], 0, 1.0), (cols[2], 0, 0.22)):
        for i in range(n):
            w = lerp(w0, w1, i / n)
            c.move_to(*d[i])
            c.line_to(*d[i + 1])
            c.set_source_rgba(col[0], col[1], col[2], alpha)
            c.set_line_width(max(1.0, w * k + dw))
            c.stroke()


def build(style_name):
    st = styles.get(style_name)
    TEASER = 1.35
    track, Q, caps, end = narrate(SCRIPT, os.path.join(HERE, "voice_cache"), t0=TEASER + 0.15)
    DUR = end + 4.9                      # end card fully readable >= 4 s
    tl = Timeline(DUR, captions=caps)
    ctx = {"style": st, "vignette": bg.vignette(), "watermark": True, "fade_in": 0.0}
    q = Q

    # ================================================================== A. down in the grass
    def blade_xy(t, u):
        cu = max(0.0, (u - 0.70) / 0.30)
        sway = 15 * math.sin(t * 2.3) * u * u            # it never stands still, and she rides it
        return BX - 20 * u - 150 * cu ** 1.6 + sway, GY - BH * (u - 0.10 * cu ** 2)

    def blade_w(u):
        return lerp(30, 8, u)

    def draw_blade(c, t, tip=None):
        pts = [blade_xy(t, u) for u in (0.0, 0.15, 0.3, 0.45, 0.6, 0.72, 0.82, 0.9)]
        pts.append(tip or blade_xy(t, 1.0))
        taper(c, pts, 30, 7)

    SWAY = [(70, 560, -0.10), (215, 700, 0.08), (372, 470, -0.05), (812, 610, 0.12), (960, 760, -0.08), (1040, 520, 0.05)]
    SWAY_COLS = (hexc("#5a8a40"), hexc("#86b262"), hexc("#b4d48c"))

    def sway_blades(c, t):
        """A few nearer blades that move in the air, so the setting is alive behind her."""
        for i, (x, hgt, lean) in enumerate(SWAY):
            d = 16 * math.sin(t * 1.7 + i * 1.3)
            taper(c, [(x, GY + 16), (x + lean * hgt * 0.4 + d * 0.25, GY - hgt * 0.5),
                      (x + lean * hgt + d, GY - hgt)], 20, 4, cols=SWAY_COLS, alpha=0.8)

    def blade_c(t, u):
        """Blade centre point at u and the tangent angle there."""
        x, y = blade_xy(t, u)
        x2, y2 = blade_xy(t, u + 0.01)
        return x, y, math.atan2(y2 - y, x2 - x)

    def side_pose(t, u, h):
        """Feet-line centre for an ant on the blade at u, heading h: her feet always point at the blade."""
        x, y, _ = blade_c(t, u)
        w = blade_w(u) / 2 + 2
        return x + math.sin(h) * w, y - math.cos(h) * w

    def blade_pose(t, u):
        """Feet-line centre and heading for an ant climbing up the left side of the blade at u."""
        a = blade_c(t, u)[2]
        return (*side_pose(t, u, a), a)

    G0 = (BX - 95, GY)                    # where she steps off the ground onto the blade
    G1 = (BX + 80, GY)                    # where she steps back onto the ground, on the other side

    def climb_pose(t, k):
        """k 0 = standing on the ground at the foot of the blade .. 1 = at the clamping spot."""
        if k <= 0:
            return G0[0], G0[1], 0.0
        e = ease(min(1.0, k / 0.3))
        bx, by, a = blade_pose(t, lerp(0.22, UC, ease(clamp((k - 0.25) / 0.75))))
        return lerp(G0[0], bx, e), lerp(G0[1], by, e), lerp(0.0, a, e)

    def pivot_pose(t, k):
        """She turns round at the clamping spot by walking round the blade: k 0 = head up on the left side ..
        1 = head down on the right side. A real rotation, no mirror (judge pass 1: the flip read as a glitch)."""
        h = blade_c(t, UC)[2] + math.pi * ease(k)
        return (*side_pose(t, UC, h), h)

    def descend_pose(t, k):
        """Head-first down the right side: k 0 = at the clamping spot .. 1 = on the ground at G1, heading right."""
        if k >= 1:
            return G1[0], G1[1], 0.0
        u = lerp(UC, 0.22, ease(clamp(k / 0.74)))
        h = blade_c(t, u)[2] + math.pi
        bx, by = side_pose(t, u, h)
        e = ease(clamp((k - 0.70) / 0.30))               # the step-off, eased over the last third
        return lerp(bx, G1[0], e), lerp(by, G1[1], e), lerp(h, 0.0, e)

    def jaw_pt(x, y, a, s, dip):
        lx, ly = peanut.mandible_local(dip)
        px, py = rot_pt(lx * s, ly * s, a)
        return x + px, y + py

    def ant(c, x, y, s=PS, ang=0.0, **kw):
        """Peanut (or another worker). She only ever turns by rotating."""
        peanut.draw(c, st, x, y, s, ang=ang, **kw)

    def others(c, t, xs, carry=("seed", "crumb")):
        for i, x in enumerate(xs):
            ant(c, x, GY, 1.0, phase=t * 7 + i * 2.1, carry=carry[i % 2] if carry else None, gcol=0.10,
                wiggle=t * 3 + i, blink=blinking(t, 0.7 + i, 3.3))

    def moon(c, day):
        """The evening / night moon: behind the grass, in front of the sky."""
        a = 1 - day
        if a > 0.01:
            for r_, al in ((170, 0.14), (116, 0.22)):
                c.arc(MOON[0], MOON[1], r_, 0, TAU)
                c.set_source_rgba(1, 0.99, 0.94, al * a)
                c.fill()
            c.arc(MOON[0], MOON[1], 76, 0, TAU)
            c.set_source_rgba(1, 0.99, 0.94, a)
            c.fill()
            for mx, my, mr in ((MOON[0] - 22, MOON[1] - 20, 13), (MOON[0] + 22, MOON[1] + 16, 9), (MOON[0] - 4, MOON[1] + 34, 6)):
                c.arc(mx, my, mr, 0, TAU)
                c.set_source_rgba(0.86, 0.86, 0.80, 0.5 * a)
                c.fill()

    def grass(c, t, cam, lit, tip=None, back=None, front=None, blade=True):
        """Setting A: the painting, the hero blade, the actors (back = behind the blade, front = on it), the light."""
        rgb, night, day = lit(t)
        c.save()
        cam.apply(c)
        paint(c, bg.grassland(part="sky"))
        tint(c, rgb)
        moon(c, day)                       # the moon keeps its own colour: the grass in front of it is tinted
        c.push_group()                     # as a layer of its own
        paint(c, bg.grassland(part="front"))
        sway_blades(c, t)
        if back:
            back(c)
        if blade:
            draw_blade(c, t, tip)
        if front:
            front(c)
        layer = c.pop_group()
        if min(rgb) > 0.995:
            c.set_source(layer)
            c.paint()
        else:
            c.push_group()
            c.set_source(layer)
            c.paint()
            tint(c, rgb)
            tinted = c.pop_group()
            c.set_source(tinted)
            c.mask(layer)
        bg.motes(c, t * 2.2, n=18, y0=420, y1=1360, seed=8, col=(1.0, 0.97, 0.78), a=0.55 * (1 - night))   # pollen
        if night > 0.01:                   # cold glints in the night air
            bg.motes(c, t, n=34, y0=360, y1=1380, seed=7, col=(0.92, 0.97, 1.0), a=0.75 * night)
        c.restore()

    # ------------------------------------------------------------------ 0. teaser + hook: she climbs and bites
    BITE = q["bite"].word("bites")
    lit0 = light_fn([(0.0, "dusk")])
    FOC = (BX - 150, 790)                 # close on her at the clamping spot
    cam_0 = keyed_cam([(0.0, 1.0, 540, 1130), (q["hook"].start + 0.8, 1.0, 540, 1130),
                       (q["hook"].end + 0.1, 1.5, *FOC), (q["wait"].start + 0.2, 1.5, *FOC),
                       (q["wait"].end - 0.3, 1.9, FOC[0] - 10, FOC[1] - 40),      # a push you can see, onto her face
                       (q["day"].start, 1.9, FOC[0] - 10, FOC[1] - 40)])

    def clamp_state(t, k, t_bite, t_free=None):
        """Pose on the blade plus the jaw action around one bite: returns (x, y, a, dip, jaw, tip)."""
        x, y, a = climb_pose(t, k)
        dip = 0.5 * ease(prog(t, t_bite - 0.5, t_bite))
        jaw = 0.8 * window(t, t_bite - 0.45, t_bite + 0.06, 0.3, 0.08)
        hold = ease(prog(t, t_bite - 0.25, t_bite + 0.08))
        if t_free is not None:
            rel = ease(prog(t, t_free, t_free + 0.3))
            hold *= 1 - rel
            dip *= 1 - rel
            jaw = max(jaw, 0.6 * window(t, t_free, t_free + 0.9, 0.2, 0.4))
        a += 0.05 * math.sin(t * 2.3 + 0.9) * hold        # hanging by her jaws, her body swings with the blade
        nx, ny = blade_xy(t, 1.0)
        jx, jy = jaw_pt(x, y, a, PS, dip)
        return x, y, a, dip, jaw, (lerp(nx, jx + 4, hold), lerp(ny, jy + 2, hold))

    def s_hook(c, t, ctx):
        cam = cam_0(t)
        k = lerp(0.50, 1.0, ease(prog(t, 0.2, q["hook"].end - 0.1)))
        x, y, a, dip, jaw, tip = clamp_state(t, k, BITE)
        moving = t < q["hook"].end - 0.1
        still = t > BITE + 0.3

        def front(cc):
            ant(cc, x, y, PS, a, phase=t * 9, walking=moving, head_dip=dip, jaw=jaw, shadow=False,
                blink=still or blinking(t, 0.4, 3.0), wiggle=t * (2.2 if still else 4))

        grass(c, t, cam, lit0, tip=tip, front=front)
        label(c, "Why is this ant climbing?", 540, TOP_LABEL_Y - 120,
              1 - ease(prog(t, 2.8, 3.3)), size=50)
        hx, hy = cam.screen(x - 330, y + 150)
        tag(c, "Peanut", clamp(hx, 200, 700), hy,
            window(t, q["peanut"].word("Peanut") - 0.25, q["day"].start, 0.25, 0.15), sub="under 1 cm long", pointer=False)

    tl.add(s_hook, 0.0, q["day"].start, trans_dur=0.3)

    # ------------------------------------------------------------------ 1. by day: a busy worker · "isn't alone"
    DAY0, TURN0 = q["day"].start, q["turn"].start
    litD = light_fn([(0.0, "day")])
    DAYX = 400                            # where she stops, short of the blade
    HEAD1 = (DAYX + 90 * PS, GY - 84 * PS)
    cam_1 = keyed_cam([(DAY0, 1.4, 400, 1290), (TURN0 + 0.2, 1.4, 400, 1290), (TURN0 + 1.3, 2.3, *HEAD1),
                       (q["sesame"].start + 0.5, 2.5, *HEAD1)])

    def head_guest(cc, t):
        wx, wy = peanut.WILLOW_SPOT
        peanut.draw_brain(cc, st, t, lambda c2: willow.draw(c2, st, wx, wy, 0.22, ang=-2.2, grown=0.0, phase=t))

    def s_day(c, t, ctx):
        cam = cam_1(t)
        px = lerp(110, DAYX, prog(t, DAY0, TURN0 + 0.2))
        walking = t < TURN0 + 0.2
        xa = ease(prog(t, TURN0 + 0.8, TURN0 + 1.4))

        def back(cc):
            others(cc, t, (px - 330 - 20 * math.sin(t), px - 620))

        def front(cc):
            ant(cc, px, GY, PS, phase=t * 8, walking=walking, carry="crumb", wiggle=t * 4,
                blink=blinking(t, 0.4, 3.0), happy=0.6, xray_head=lambda c2: head_guest(c2, t), xray_alpha=xa)

        grass(c, t, cam, litD, back=back, front=front)

    tl.add(s_day, DAY0, q["sesame"].start + 0.35, transition="cut")

    # ================================================================== B. inside Peanut's head
    WIL = (668, 1196)                     # Willow, pressed against the front of the lower nerve knot
    WS = 3.0
    KNOT = (440, 1215)

    def inside(c, t, cam, lean=0.0, pulse=0.0, happy=0.4):
        c.save()
        cam.apply(c)
        paint(c, bg.ant_head())
        g = cairo.RadialGradient(540, 1000, 60, 540, 1000, 900)      # the light through her shell flickers a little
        g.add_color_stop_rgba(0, 1, 0.92, 0.7, 0.13 + 0.09 * math.sin(t * 1.9))
        g.add_color_stop_rgba(1, 1, 0.92, 0.7, 0)
        c.set_source(g)
        c.paint()
        bg.motes(c, t * 2.5, n=30, y0=260, y1=1800, seed=11, col=(1.0, 0.92, 0.74), a=0.5)
        c.set_line_cap(cairo.LINE_CAP_ROUND)

        def tube(pts, w, col, a=1.0):
            smooth_path(c, pts)
            c.set_source_rgba(col[0], col[1], col[2], a)
            c.set_line_width(w)
            c.stroke()

        for sd in (-1, 1):                # the two cords that join brain and knot around the food pipe
            cord = [(460 + sd * 150, 930), (455 + sd * 172, 1040), (440 + sd * 120, 1130)]
            tube(cord, 44, BRAIN.line, 0.8)
            tube(cord, 34, BRAIN.base)
        pipe = [(1160, 950), (900, 1012), (620, 1046), (300, 1040), (-80, 996)]
        tube(pipe, 68, PIPE.line, 0.85)
        tube(pipe, 58, PIPE.base)
        tube([(px_, py_ - 13) for px_, py_ in pipe], 12, PIPE.light, 0.6)
        b = 1 + 0.02 * math.sin(t * 2.4) + 0.03 * pulse
        st.silhouette(c, [lambda cc: ellipse(cc, 330, 790, 196 * b, 172 * b, -0.2),
                          lambda cc: ellipse(cc, 590, 790, 196 * b, 172 * b, 0.2),
                          lambda cc: ellipse(cc, 460, 850, 180 * b, 122 * b, 0.0)], BRAIN, 460, 800, 340, seed=41)
        for sd in (-1, 1):                # folds
            st.line(c, [(460 + sd * 60, 680), (460 + sd * 150, 740), (460 + sd * 170, 850)], 5, BRAIN.line, 0.35)
            st.line(c, [(460 + sd * 230, 700), (460 + sd * 280, 790), (460 + sd * 240, 880)], 5, BRAIN.line, 0.3)
        st.line(c, [(460, 650), (454, 760), (462, 880)], 5, BRAIN.line, 0.4)
        st.ellipse(c, KNOT[0], KNOT[1], 186 * (1 + 0.04 * pulse), 112 * (1 + 0.04 * pulse), 0.06, BRAIN, seed=42)
        if pulse > 0:                      # her nudges ripple through the knot and up into the brain
            for sd in (-1, 1):
                for k in range(3):
                    u = (t * 1.1 + k / 3 + (0.17 if sd > 0 else 0.0)) % 1.0
                    gx_ = lerp(440 + sd * 120, 460 + sd * 150, u) + sd * 22 * math.sin(math.pi * u)
                    gy_ = lerp(1130, 930, u)
                    c.arc(gx_, gy_, 11, 0, TAU)
                    c.set_source_rgba(1, 0.97, 0.78, 0.9 * pulse * math.sin(math.pi * u))
                    c.fill()
            glow = 0.5 + 0.5 * math.sin(t * 6.9)
            for ex_, ey_ in ((330, 790), (590, 790)):
                g = cairo.RadialGradient(ex_, ey_, 0, ex_, ey_, 190)
                g.add_color_stop_rgba(0, 1, 0.97, 0.8, 0.30 * pulse * glow)
                g.add_color_stop_rgba(1, 1, 0.97, 0.8, 0)
                c.set_source(g)
                c.arc(ex_, ey_, 190, 0, TAU)
                c.fill()
            for k in range(3):
                r_ = 60 + 90 * ((t * 0.9 + k / 3) % 1.0)
                c.arc(KNOT[0] + 150, KNOT[1] - 10, r_, math.pi * 0.75, math.pi * 1.35)
                c.set_source_rgba(1, 0.96, 0.8, 0.5 * pulse * (1 - (r_ - 60) / 90))
                c.set_line_width(7)
                c.stroke()
        wx = WIL[0] - 26 * lean
        willow.draw(c, st, wx, WIL[1] + 5 * math.sin(t * 2.1), WS,
                    ang=-math.pi / 2 - 0.22 - 0.14 * lean + 0.05 * math.sin(t * 1.5), grown=0.0, phase=t * 2.6,
                    blink=blinking(t, 1.1, 3.4), happy=happy)
        c.restore()
        return wx

    cam_B1 = keyed_cam([(q["sesame"].start, 2.0, WIL[0], 1170), (q["sesame"].word("Willow.") + 0.5, 1.5, 650, 1130),
                        (q["sesame"].word("fluke,") + 0.3, 1.5, 650, 1130),
                        (q["sesame"].end, 1.75, WIL[0] - 20, 1170),            # in on her: "a tiny flatworm"
                        (q["where"].start + 0.2, 1.75, WIL[0] - 20, 1170),
                        (q["where"].word("beside"), 1.0, 540, 1050), (q["snail"].start, 1.0, 540, 1050)], bg_h=bg.HH)

    def s_willow(c, t, ctx):
        cam = cam_B1(t)
        wx = inside(c, t, cam)
        tx, ty = cam.screen(wx - 20, WIL[1] - 125)
        tag(c, "Willow", clamp(tx, 240, 720), ty,
            window(t, q["sesame"].word("Willow.") + 0.1, q["where"].start + 0.3, 0.3, 0.3), sub="still a youngster")
        bw = window(t, q["where"].word("beside") - 0.1, q["snail"].start, 0.25, 0.15)
        bx, by = cam.screen(460, 640)
        tag(c, "her brain", clamp(bx, 200, 700), by, bw)
        kx, ky = cam.screen(KNOT[0] - 110, KNOT[1] - 96)                 # the lower knot is brain too: the pointer
        tag(c, "her brain, lower part", clamp(kx, 250, 700), ky, bw, size=36)   # pointer on its top, bubble above

    tl.add(s_willow, q["sesame"].start, q["snail"].start, transition="iris", trans_dur=0.35,
           iris_center=lambda t: cam_1(t).screen(*HEAD1), iris_r0=70)

    # ================================================================== A (earlier, by day): the snail, the slime ball
    SN0, ATE = q["snail"].start, q["ate"].word("ate")
    BUT = (660, 1040, 1.5, -0.25)         # Button on a broad leaf: x, y, scale, tilt
    DROP = q["snail"].word("packed")
    BALL_G = (700, GY - 30)               # where the ball comes to rest
    BALL_R = 30
    PEX = BALL_G[0] - 128 * PS - 18       # Peanut's x when her jaws reach it (she comes from the left)
    SPLIT, HEADL = q["split"].start, q["head"].start
    cam_C = keyed_cam([(SN0, 1.0, 540, 1130), (SPLIT - 0.5, 1.0, 540, 1130), (SPLIT + 0.8, 2.0, PEX - 60, GY - 70),
                       (q["head"].word("Willow"), 2.0, PEX - 60, GY - 70),               # on the belly, the sisters
                       (q["head"].word("head.") - 0.1, 2.4, PEX + 80, GY - 90),            # ...and along with Willow
                       (q["steer"].start, 2.4, PEX + 80, GY - 90)])
    LXC, LYC, LRC = 290, 780, 160

    def pore_w():
        px, py = rot_pt(button.PORE[0] * BUT[2], button.PORE[1] * BUT[2], BUT[3])
        return BUT[0] + px, BUT[1] + py

    def ball_at(t):
        """(x, y, r, on_snail): grows at the breathing hole, lets go on 'packed', drops and settles."""
        px, py = pore_w()
        if t < DROP:
            return px + 6, py + 16, lerp(8, BALL_R, ease(prog(t, SN0 - 0.3, SN0 + 1.5))), True
        k = prog(t, DROP, DROP + 0.75)
        x = lerp(px + 6, BALL_G[0], ease(k))
        y = lerp(py + 16, BALL_G[1], k * k)
        return x, y, BALL_R, False

    def big_leaf(c):
        st.line(c, [(296, GY + 30), (306, 1290), (334, 1182)], 20, LEAF.dark)

        def shape(cc):
            cc.save()
            cc.translate(650, 1092)
            cc.rotate(-0.25)
            cc.move_to(-330, 10)
            cc.curve_to(-180, -70, 160, -76, 340, -4)
            cc.curve_to(180, 84, -180, 96, -330, 10)
            cc.close_path()
            cc.restore()

        st.part(c, shape, LEAF, 650, 1092, 330, seed=71)
        st.line(c, [(350, 1168), (650, 1096), (960, 1012)], 4, LEAF.light, 0.7)

    def ball_lens(c, t, cam, a):
        if a <= 0:
            return
        bx, by, _, _ = ball_at(t)
        sx_, sy_ = cam.screen(bx, by)

        def inner(cc):
            g = cairo.RadialGradient(LXC - 50, LYC - 60, 0, LXC, LYC, LRC * 1.2)
            g.add_color_stop_rgba(0, *willow.SLIME.light)
            g.add_color_stop_rgba(1, *willow.SLIME.base)
            cc.set_source(g)
            cc.paint()
            rr = rng(12)
            for k in range(9):               # the young flukes swimming in the slime; they all look alike
                a0, d, sp = rr.uniform(0, TAU), rr.uniform(20, 120), rr.uniform(0.5, 1.0)
                ang = a0 + t * sp * (1 if k % 2 else -1)
                willow.draw_cercaria(cc, st, LXC + math.cos(ang) * d, LYC + math.sin(ang) * d * 0.9, 4.2, t + k,
                                     ang=ang + (math.pi / 2 if k % 2 else -math.pi / 2), face=True)

        leader(c, LXC + LRC * 0.7, LYC + LRC * 0.7, sx_ - 10, sy_, 0.8 * a)
        lens(c, LXC, LYC, LRC, inner, a)

    def trip(c, t):
        """Willow's way from the belly to the head, in Peanut's own coordinates: (progress, x, y, heading)."""
        tr = prog(t, q["head"].word("Willow") + 0.2, q["head"].word("head.") - 0.15)
        d = flat(c, [(-95, -58), (-40, -56), (18, -64), (62, -72), peanut.WILLOW_SPOT])
        i = min(len(d) - 2, int(ease(tr) * (len(d) - 1)))
        (lx, ly), (lx2, ly2) = d[i], d[i + 1]
        return tr, lx, ly, math.atan2(ly2 - ly, lx2 - lx)

    def s_snail(c, t, ctx):
        cam = cam_C(t)
        bx, by, br, on = ball_at(t)
        sq = 1 + 0.25 * window(t, DROP + 0.7, DROP + 1.0, 0.08, 0.2)          # a soft squash on landing
        eat = ease(prog(t, ATE - 0.05, ATE + 0.3))
        px = lerp(-260, PEX, ease(prog(t, q["ate"].start - 0.4, q["ate"].word("one...") + 0.3)))
        walking = t < q["ate"].word("one...") + 0.3
        dip = 0.45 * window(t, ATE - 0.4, ATE + 0.5, 0.3, 0.3)
        xa = ease(prog(t, SPLIT - 0.1, SPLIT + 0.7))

        def belly(cc):
            for k, (sx_, sy_) in enumerate(peanut.BELLY_SPOTS):
                pop = ease(prog(t, SPLIT + 0.9 + 0.17 * k, SPLIT + 1.2 + 0.17 * k))
                if pop > 0:
                    willow.draw_cyst(cc, st, sx_, sy_, 10.5 * pop, t + k, blink=not blinking(t, k * 0.7, 4.0))

        def head(cc):
            arrived = t > q["head"].word("head.") - 0.15
            peanut.draw_brain(cc, st, t, (lambda c2: willow.draw(c2, st, *peanut.WILLOW_SPOT, 0.22, ang=-2.2,
                                                                 grown=0.0, phase=t)) if arrived else None)

        def back(cc):
            cc.save()                                             # the leaf stirs under her weight
            cc.translate(334, 1182)
            cc.rotate(0.012 * math.sin(t * 1.6))
            cc.translate(-334, -1182)
            big_leaf(cc)
            cc.restore()
            button.draw(cc, st, BUT[0] + 16 * prog(t, SN0, SPLIT), BUT[1] - 4 * prog(t, SN0, SPLIT)
                        + 5 * math.sin(t * 1.6), BUT[2], ang=BUT[3],
                        phase=t * 1.5, pore=window(t, SN0 - 0.5, DROP + 0.5, 0.3, 0.5), tent=0.9,
                        blink=blinking(t, 0.3, 3.6), happy=0.4,
                        out=(lambda c2: willow.draw_slime_ball(c2, st, button.PORE[0] + 4, button.PORE[1] + 11,
                                                               br / BUT[2], t, n=5, seed=1)) if on else None)

        def front(cc):
            if not on and eat < 1:
                jx, jy = jaw_pt(px, GY, 0.0, PS, dip)
                willow.draw_slime_ball(cc, st, lerp(bx, jx, eat), lerp(by, jy, eat) + (sq - 1) * 10,
                                       br * (1 - 0.85 * eat), t, n=6, seed=1)
            ant(cc, px, GY, PS, phase=t * 8, walking=walking, head_dip=dip, wiggle=t * 4,
                jaw=0.6 * window(t, ATE - 0.3, ATE + 0.25, 0.2, 0.1), blink=blinking(t, 0.4, 3.0),
                happy=0.8 * ease(prog(t, ATE + 0.3, ATE + 0.6)), xray_belly=belly, xray_head=head, xray_alpha=xa)
            # Willow's trip from the belly up to the head, seen through the shell
            tr, lx, ly, la = trip(cc, t)
            if 0 < tr < 1:
                strip = window(t, q["head"].word("Willow") + 0.1, q["head"].word("head.") + 0.1, 0.2, 0.3)
                cc.save()                                          # a pale window along her body: she is INSIDE
                cc.translate(px, GY)
                cc.scale(PS, PS)
                cc.set_line_cap(cairo.LINE_CAP_ROUND)
                smooth_path(cc, [(-52, -57), (-30, -55), (18, -64), (58, -71)])
                cc.set_source_rgba(*hexc("#fbe6cf")[:3], 0.8 * strip)
                cc.set_line_width(15)
                cc.stroke()
                cc.restore()
                cc.save()
                cc.translate(px, GY)
                cc.scale(PS, PS)
                willow.draw(cc, st, lx, ly, 0.30, ang=la, grown=0.0, phase=t * 6)
                cc.restore()

        grass(c, t, cam, litD, back=back, front=front, blade=False)   # earlier, elsewhere: no hero blade
        ball_lens(c, t, cam, window(t, SN0 + 0.4, q["ate"].start + 0.2, 0.4, 0.4))
        label(c, "earlier", 290, TOP_LABEL_Y - 40, window(t, SN0 + 0.1, SN0 + 2.6, 0.3, 0.4), size=40)
        sx_, sy_ = cam.screen(BUT[0] - 60, BUT[1] - 239 * BUT[2] + 30)
        tag(c, "Button", clamp(sx_, 420, 740), sy_,
            window(t, q["snail"].word("snail,") - 0.2, q["ate"].start + 0.3, 0.3, 0.3), sub="a land snail")
        label(c, "each sister curls up in a cyst", 480, TOP_LABEL_Y - 60,
              window(t, SPLIT + 0.9, HEADL + 0.6, 0.25, 0.25), size=38)
        hx_, hy_ = cam.screen(PEX + 96 * PS, GY - 84 * PS)
        sparkles(c, hx_, hy_, t, q["head"].word("head.") - 0.15, r=80)

    tl.add(s_snail, SN0 - 0.45, q["steer"].start + 0.35, trans_dur=0.45)

    # ================================================================== B again: who does the steering
    cam_B2 = keyed_cam([(q["steer"].start, 1.45, 640, 1180), (q["steer"].word("think"), 1.45, 640, 1180),
                        (q["steer"].word("Willow") + 0.25, 1.0, 540, 1050), (q["climb"].start + 1, 1.0, 540, 1050)])

    def s_steer(c, t, ctx):
        cam = cam_B2(t)
        W = q["steer"].word("Willow")
        lean = ease(prog(t, W - 0.3, W + 0.2)) * (0.75 + 0.25 * math.sin((t - W) * 5))
        inside(c, t, cam, lean=lean, pulse=ease(prog(t, W, W + 0.4)), happy=0.8)
        label(c, "how? still a puzzle", 480, TOP_LABEL_Y - 40, window(t, W - 0.3, q["climb"].start + 0.2, 0.3, 0.3), size=40)

    tl.add(s_steer, q["steer"].start, q["climb"].start + 0.4, transition="iris", trans_dur=0.35,
           iris_center=lambda t: cam_C(t).screen(PEX + 96 * PS, GY - 84 * PS), iris_r0=70)

    # ================================================================== A: the cool evening, the cold night, the morning
    CL0 = q["climb"].start
    WALK = q["climb"].word("Peanut")                      # she leaves the others
    UP0 = WALK + 1.0
    SNAP = q["clamp"].word("clamps") + 0.05
    LOCK = q["lock"].word("lock")
    CANT = q["lock"].word("can't")
    RELAX = q["warm"].word("relax.")
    PIV0 = RELAX + 0.5                                    # she lets go; once the camera is wide she walks round
    PIV1 = PIV0 + 0.6                                     # the blade...
    DOWN1 = PIV1 + 1.35                                   # ...and down it head-first
    PICK = DOWN1 + 0.1                                    # a crumb: back to work
    GO = PICK + 0.5
    EVE2 = q["again"].start - 0.1                         # time passes: the next evening (a dissolve of the light)
    UP2 = EVE2 + 1.9
    SNAP2 = q["why"].end - 0.1
    COW0 = q["cow"].start
    STARTX = 330                                          # where she stands with the others
    CRUMB = (G1[0] + 128 * PS + 6, GY - 10)
    litN = light_fn([(0.0, "day"), (CL0 + 0.1, "dusk"), (q["lock"].start - 0.3, "night"), (q["warm"].start - 0.1, "day")])
    JAWC = (BX - 150, 690)                                # close on her head and jaws
    cam_N = keyed_cam([(CL0, 1.0, 540, 1130), (UP0, 1.0, 540, 1130), (SNAP, 1.5, *FOC),
                       (q["lock"].start + 0.4, 1.5, *FOC), (LOCK - 0.1, 3.0, *JAWC), (RELAX + 0.05, 3.0, *JAWC),
                       (RELAX + 0.45, 1.0, 540, 1130), (EVE2 + 1, 1.0, 540, 1130)])        # wide BEFORE she turns

    def night_hero(t):
        """Peanut through the evening, the night and the morning:
        (x, y, ang, walking, dip, jaw, tip, carry)."""
        if t < PIV0:                                      # up the blade, clamp, hold, tug, release
            k = ease(prog(t, UP0, SNAP - 0.25))
            tug = window(t, CANT - 0.05, q["lock"].end + 0.5, 0.1, 0.2) * max(0.0, math.sin((t - CANT) * 8.5)) ** 2
            x, y, a, dip, jaw, tip = clamp_state(t, k - 0.11 * tug, SNAP, RELAX)
            a += 0.10 * tug
            if k <= 0:
                x = lerp(STARTX, G0[0], ease(prog(t, WALK, UP0)))
            return x, y, a, (WALK < t < SNAP - 0.25) or tug > 0.02, dip, jaw, tip, None
        if t < PIV1:                                      # she walks round the blade to face down
            return (*pivot_pose(t, prog(t, PIV0, PIV1)), True, 0.0, 0.0, None, None)
        if t < PICK:                                      # down the other side, head-first
            return (*descend_pose(t, prog(t, PIV1, DOWN1)), t < DOWN1, 0.0, 0.0, None, None)
        dip = 0.5 * window(t, PICK, GO + 0.1, 0.2, 0.25)    # she picks up a crumb and walks off with the others
        x = G1[0] + 260 * max(0.0, t - GO)
        return x, GY, 0.0, t > GO, dip, 0.5 * window(t, PICK, PICK + 0.4, 0.15, 0.1), None, ("crumb" if t > PICK + 0.3 else None)

    def workers(c, t):
        """The other two: standing about in the evening, marching off to work once the morning warms up."""
        go = 180 * max(0.0, t - (RELAX + 1.9))
        others(c, t, (-10 + 14 * math.sin(t * 0.8) * (go == 0) + go, -300 + go))

    def s_night(c, t, ctx):
        cam = cam_N(t)
        x, y, a, walking, dip, jaw, tip, carry = night_hero(t)
        _, night, _ = litN(t)
        held = SNAP + 0.3 < t < CANT - 0.1 or q["lock"].end + 0.5 < t < RELAX

        def back(cc):
            workers(cc, t)
            if t < PICK + 0.3:                               # the crumb she will pick up in the morning
                cc.arc(CRUMB[0], CRUMB[1], 12 * PS * 0.9, 0, TAU)
                cc.set_source_rgba(*hexc("#e8c48a"))
                cc.fill()

        def front(cc):
            on_ground = t < UP0 + 0.1 or t > DOWN1 - 0.1
            ant(cc, x, y, PS, a, phase=t * 9, walking=walking, head_dip=dip, jaw=jaw, carry=carry, shadow=on_ground,
                blink=held or blinking(t, 0.4, 3.0), wiggle=t * (2.0 if held else 4))

        grass(c, t, cam, litN, tip=tip, back=back, front=front)
        jx, jy = cam.screen(*jaw_pt(x, y, a, PS, dip))
        sparkles(c, jx, jy, t, LOCK, n=8, r=90, col=(0.85, 0.94, 1.0))
        label(c, "below about 15 °C", 480, TOP_LABEL_Y - 60, window(t, LOCK - 0.4, RELAX - 0.6, 0.3, 0.3) * night, size=38)

    tl.add(s_night, CL0, EVE2 + 0.45, transition="iris", trans_dur=0.35, iris_center=lambda t: (540, 1130), iris_r0=90)

    # ------------------------------------------------------------------ "until the evening cools again": the next evening
    cam_2 = keyed_cam([(EVE2, 1.0, 540, 1130), (UP2 + 0.4, 1.0, 540, 1130), (SNAP2, 1.35, BX - 130, 850),
                       (COW0 + 1, 1.35, BX - 130, 850)])

    def s_eve2(c, t, ctx):
        cam = cam_2(t)
        k = ease(prog(t, UP2, SNAP2 - 0.25))
        x, y, a, dip, jaw, tip = clamp_state(t, k, SNAP2)
        if k <= 0:
            x = lerp(-260, G0[0], prog(t, EVE2 + 0.5, UP2))       # she comes in once the dissolve is over
        held = t > SNAP2 + 0.2

        def front(cc):
            ant(cc, x, y, PS, a, phase=t * 12, walking=t < SNAP2 - 0.25, head_dip=dip, jaw=jaw, shadow=k <= 0.05,
                blink=held or blinking(t, 0.4, 3.0), wiggle=t * (2.0 if held else 4))

        grass(c, t, cam, lit0, tip=tip, front=front)

    tl.add(s_eve2, EVE2, COW0, trans_dur=0.45)

    # ================================================================== E. the meadow: Clover
    CX, CS = 360, 0.85
    MUNCH = q["munch"].start
    FATE, SIS, CYC = q["fate"].start, q["sisters"].start, q["cycle"].start
    TUFT = (648, 1404)
    litE = light_fn([(0.0, "dusk")])
    cam_E = keyed_cam([(COW0, 1.0, 540, 1130), (MUNCH - 0.6, 1.0, 540, 1130), (MUNCH + 0.2, 1.25, 600, 1250),
                       (FATE - 0.5, 1.25, 600, 1250), (FATE + 0.5, 1.45, 505, 1190), (SIS + 0.2, 1.45, 505, 1190),
                       (SIS + 1.1, 1.6, 560, 1150),                 # along with the lens: from her gut to her liver
                       (CYC - 0.2, 1.6, 560, 1150), (CYC + 0.9, 1.0, 540, 1130),
                       (q["cycle"].word("snail") - 0.5, 1.0, 540, 1130),
                       (q["cycle"].word("snail") + 0.4, 1.15, 430, 1130),         # in on the pat and its lens
                       (DUR, 1.15, 430, 1130)])                                   # (her muzzle stays left of the app rail)
    L1 = (745, 640, 150)                  # lens: Peanut on her grass tip
    PATX = CX - 272 * CS - 22

    def tuft(c, t, cut):
        rr = rng(5)
        for k in range(11):
            dx = (k - 5) * 9 + rr.uniform(-4, 4)
            hgt = rr.uniform(70, 120) if k != 5 else 150
            if cut:
                hgt = min(hgt, rr.uniform(34, 52))
            lean = (k - 5) * 0.06 + 0.02 * math.sin(t * 1.1 + k)
            taper(c, [(TUFT[0] + dx, TUFT[1]), (TUFT[0] + dx + lean * hgt * 0.5, TUFT[1] - hgt * 0.55),
                      (TUFT[0] + dx + lean * hgt, TUFT[1] - hgt)], 10, 6 if cut else 3)
        if not cut:                        # at this scale she is a speck on the tallest tip
            c.arc(TUFT[0] - 2, TUFT[1] - 146, 3.2, 0, TAU)
            c.set_source_rgba(*peanut.SHELL.base)
            c.fill()

    FARG = [(x_, 1150 + (x_ * 7) % 60, 70 + (x_ * 3) % 40) for x_ in range(40, 1080, 74)]
    NEARG = [(-4, 200), (812, 230), (884, 170), (968, 250), (1040, 200)]      # none over the cow pat (x ~ 107)
    MEADOW_COLS = (hexc("#4f7d32"), hexc("#7fae52"), hexc("#a9cc7c"))

    def meadow_life(c, t, near):
        """Grass that moves in the evening air: a far row behind the cow, taller clumps beside her in front."""
        if near:
            for i, (x_, hgt) in enumerate(NEARG):
                for k in (-1, 0, 1):
                    d = 20 * math.sin(t * 1.6 + i * 1.1 + k * 0.5)
                    taper(c, [(x_ + k * 16, 1446), (x_ + k * 22 + d * 0.3, 1446 - hgt * 0.55),
                              (x_ + k * 34 + d, 1446 - hgt + abs(k) * 30)], 14, 3, cols=MEADOW_COLS)
        else:
            for i, (x_, y_, hgt) in enumerate(FARG):
                d = 9 * math.sin(t * 1.9 + i * 0.9)
                taper(c, [(x_, y_), (x_ + d * 0.4, y_ - hgt * 0.5), (x_ + d, y_ - hgt)], 7, 2, cols=MEADOW_COLS, alpha=0.7)

    def cow_pose(t):
        """graze, mouth, tongue, chew for the whole meadow sequence."""
        down = ease(prog(t, MUNCH - 1.0, MUNCH - 0.3))
        up = ease(prog(t, MUNCH + 0.35, MUNCH + 1.3))
        graze = 0.86 * down * (1 - 0.72 * up) * (1 - ease(prog(t, FATE - 0.6, FATE + 0.2)))
        mouth = 0.7 * window(t, MUNCH - 0.5, MUNCH + 0.05, 0.25, 0.06)
        tongue = window(t, MUNCH - 0.42, MUNCH + 0.02, 0.2, 0.06)
        GULP = q["eaten"].word("ant")
        if t < MUNCH + 0.05:
            chew = 0.0
        elif t < GULP:
            chew = (t - MUNCH) * 9                      # a good chew you can see...
        elif t < GULP + 0.9:
            chew = 0.0                                  # ...the swallow...
        else:
            chew = (t - GULP) * 5.5                     # ...and then she chews the cud, as cows do
        gulp = prog(t, GULP, GULP + 0.7)
        COWS = q["cow"].word("cows")
        graze += 0.07 * math.sin(math.pi * prog(t, GULP - 0.1, GULP + 0.5)) + 0.03 * math.sin(t * 0.9)
        graze += 0.07 * math.sin(math.pi * prog(t, COWS, COWS + 0.45))         # a nod on "cows" (with the boing)
        grass_ = (1 - prog(t, MUNCH + 0.3, GULP - 0.1)) if MUNCH <= t < GULP else 0.0
        return graze, mouth, tongue, chew, gulp, grass_

    def meadow(c, t, cam, xray=None, xa=0.0, pat=0.0):
        rgb, night, day = litE(t)
        graze, mouth, tongue, chew, gulp, grass_ = cow_pose(t)
        COWS = q["cow"].word("cows")
        c.save()
        cam.apply(c)
        paint(c, bg.meadow())
        if pat > 0:
            for k, (dx, dy, rx) in enumerate(((0, 0, 48), (5, -9, 33), (-2, -17, 18))):   # a flat cow pat
                kk = ease(prog(pat, k * 0.25, k * 0.25 + 0.5))
                if kk > 0:
                    st.ellipse(c, PATX + dx, lerp(1400 - 300 * CS, 1396 + dy, kk * kk), rx, rx * 0.34, 0.0, PAT, seed=75 + k)
        meadow_life(c, t, near=False)
        tuft(c, t, t >= MUNCH)
        clover.draw(c, st, CX, 1400, CS, graze=graze, mouth=mouth, tongue=tongue, chew=chew, gulp=gulp, grass=grass_,
                    tail=t * 1.5, ear=max(max(0.0, math.sin(t * 2.2)) ** 6, window(t, COWS, COWS + 0.5, 0.1, 0.25)), blink=blinking(t, 0.9, 3.7) or 0 < gulp < 1, happy=0.5,
                    breathe=math.sin(t * 1.8), xray=xray, xray_alpha=xa)
        meadow_life(c, t, near=True)
        tint(c, rgb)
        bg.motes(c, t, n=22, y0=820, y1=1380, seed=9, col=(1.0, 0.95, 0.62), a=0.7)     # evening midges in the light
        c.restore()

    def peanut_lens(c, t, cam, a):
        """Peanut on her grass tip (true-size in the scene: a speck), then the bite, then the empty stub."""
        if a <= 0:
            return
        LX, LY, LR = L1
        sx_, sy_ = cam.screen(TUFT[0] + 66, TUFT[1] - 40)          # the tuft's far side: never across her face
        sweep = window(t, MUNCH - 0.28, MUNCH + 0.5, 0.26, 0.3)

        def inner(cc):
            cc.set_source_rgba(*hexc("#eadfcf"))
            cc.paint()
            bx_, top = LX + 44, LY - 10
            if t < MUNCH:
                x, y, a_ = bx_ - 10, LY + 62, -math.pi / 2
                jx, jy = jaw_pt(x, y, a_, 0.92, 0.5)
                taper(cc, [(bx_ + 14, LY + LR + 20), (bx_ + 6, LY + 60), (bx_, top + 10), (bx_ - 22, top - 50), (jx + 4, jy + 2)], 26, 9)
                ant(cc, x, y, 0.92, a_, walking=False, head_dip=0.5, jaw=0.05, blink=True, wiggle=t, shadow=False)
            else:
                taper(cc, [(bx_ + 14, LY + LR + 20), (bx_ + 8, LY + 110), (bx_ + 5, LY + 70)], 26, 22)
            if sweep > 0:                  # the muzzle arrives: for a moment it fills the glass
                ellipse(cc, LX - 30, LY - (1 - sweep) * 2.4 * LR, LR * 1.5, LR * 1.25)
                cc.set_source_rgba(*clover.MUZZLE.base)
                cc.fill()
            tint(cc, TINTS["dusk"])

        leader(c, LX + LR * 0.45, LY + LR * 0.88, sx_, sy_, 0.8 * a)
        lens(c, LX, LY, LR, inner, a)

    def s_cow(c, t, ctx):
        cam = cam_E(t)
        meadow(c, t, cam)
        peanut_lens(c, t, cam, window(t, COW0 + 0.15, q["eaten"].end + 0.2, 0.35, 0.4))
        bx_, by_ = cam.screen(CX - 40, 1400 - 392 * CS)
        tag(c, "Clover", clamp(bx_, 200, 520), by_, window(t, q["cow"].word("cows"), q["eaten"].start + 1.2, 0.3, 0.3),
            sub="a cow")

    tl.add(s_cow, COW0, FATE, transition="cut")

    # ------------------------------------------------------------------ inside Clover: Willow's end, her sisters' start
    LR2 = 170

    def liver_pt():
        return CX + clover.LIVER_C[0] * CS, 1400 + clover.LIVER_C[1] * CS

    def gut_pt():
        gx, gy = clover.GUT[4]
        return CX + gx * CS, 1400 + gy * CS

    def s_fate(c, t, ctx):
        cam = cam_E(t)
        xa = ease(prog(t, FATE - 0.3, FATE + 0.5))
        meadow(c, t, cam, xray=lambda cc: clover.draw_liver(cc, st, t), xa=xa)
        g = ease(prog(t, SIS + 0.2, SIS + 1.1))                   # the lens glides from the gut to the liver
        LX, LY = lerp(330, 560, g), 640
        tx_, ty_ = cam.screen(*gut_pt())
        lx_, ly_ = cam.screen(*liver_pt())
        fade = 1 - ease(prog(t, FATE + 0.4, FATE + 1.5))          # Willow, the one from the head, fades away

        def inner(cc):
            if g < 1:                                             # in the gut: soft pink folds
                cc.set_source_rgba(*clover.GUT_PAL.base)
                cc.paint()
                for k in range(5):
                    cc.arc(LX - 200 + k * 100 + 20 * math.sin(t + k), LY + 210, 120, 0, TAU)
                    cc.arc(LX - 200 + k * 100 + 20 * math.sin(t + k), LY - 210, 120, 0, TAU)
                    cc.set_source_rgba(*clover.GUT_PAL.dark[:3], 0.5)
                    cc.fill()
                dr = 40 * prog(t, FATE - 0.4, SIS + 1)
                for k, (dx, dy) in enumerate(((-90, 46), (30, 70), (96, -6))):   # her sisters, still in their cysts
                    willow.draw_cyst(cc, st, LX + dx + dr, LY + dy + 6 * math.sin(t * 2 + k), 34, t + k)
                willow.draw(cc, st, LX - 34 + dr * 0.4, LY - 44, 1.5, ang=-math.pi / 2 + 0.2, grown=0.0, phase=t,
                            blink=t > FATE + 0.5, happy=0.2, alpha=fade)
            if g > 0:                                             # in a bile duct: her sisters grow up
                cc.push_group()
                cc.set_source_rgba(*clover.LIVER_PAL.base)
                cc.paint()
                duct = [(LX - 260, LY + 150), (LX - 60, LY + 30), (LX + 110, LY - 40), (LX + 260, LY - 150)]
                st.line(cc, duct, 250, hexc("#9a8a3a"))
                st.line(cc, duct, 232, clover.DUCT_COL)
                gr = ease(prog(t, q["sisters"].word("grow") - 0.2, CYC - 0.2))
                willow.draw(cc, st, LX + 70, LY - 30, 1.45, ang=-math.pi / 2 + 0.75, grown=gr, phase=t + 2,
                            blink=blinking(t, 1.4, 3.6), happy=0.6)
                willow.draw(cc, st, LX - 40, LY + 26, 1.6, ang=-math.pi / 2 + 0.62, grown=gr, phase=t,
                            blink=blinking(t, 0.2, 3.1), happy=0.9)
                cc.pop_group_to_source()
                cc.paint_with_alpha(g)

        leader(c, LX - LR2 * 0.4, LY + LR2 * 0.8, lerp(tx_, lx_, g), lerp(ty_, ly_, g),
               0.8 * xa * (1 - ease(prog(t, CYC - 0.3, CYC - 0.03))))
        lens(c, LX, LY, LR2, inner, xa * (1 - ease(prog(t, CYC - 0.3, CYC - 0.03))))
        # beside the lens it explains, never beside Clover's head: next to a chewing mouth a label is a speech bubble
        label(c, "she has no cyst", 720, 640, window(t, FATE - 0.05, SIS + 0.3, 0.2, 0.2), size=38)
        label(c, "in the bile ducts", 250, 890, window(t, SIS + 1.1, CYC - 0.03, 0.3, 0.25), size=38)  # clear of her ear

    tl.add(s_fate, FATE, CYC + 0.4, transition="cut")

    # ------------------------------------------------------------------ the cycle: droppings, eggs, a snail
    DROPS = q["cycle"].word("droppings...")
    SNAIL2, EATS = q["cycle"].word("snail"), q["cycle"].word("eats")
    BEG = q["cycle"].word("begins") - 0.3
    L3 = (300, 790, 160)

    def s_cycle(c, t, ctx):
        cam = cam_E(t)
        meadow(c, t, cam, xray=lambda cc: clover.draw_liver(cc, st, t), xa=1 - ease(prog(t, CYC, CYC + 0.6)),
               pat=prog(t, DROPS - 0.9, DROPS + 0.1))
        LX, LY, LR = L3
        sx_, sy_ = cam.screen(PATX, 1380)
        a = window(t, DROPS - 0.2, BEG + 0.3, 0.35, 0.3)

        def inner(cc):
            cc.set_source_rgba(*hexc("#d9d6b4"))                    # soft meadow light behind
            cc.paint()
            gy_ = LY + 78                                          # the top of the cow pat, seen close
            ellipse(cc, LX, gy_ + 190, LR * 1.9, 200)
            cc.set_source_rgba(*PAT.base)
            cc.fill()
            rr = rng(3)
            for _ in range(18):
                ellipse(cc, LX + rr.uniform(-LR, LR), gy_ + rr.uniform(20, 110), rr.uniform(20, 50), rr.uniform(8, 18), rr.uniform(-0.3, 0.3))
                cc.set_source_rgba(*(PAT.light if rr.random() < 0.5 else PAT.dark)[:3], 0.35)
                cc.fill()
            sn = ease(prog(t, SNAIL2 - 0.4, EATS - 0.1))
            hx = lerp(LX - 400, LX - 70, sn)                       # a snail comes along the pat
            if sn > 0:
                button.draw(cc, st, hx, gy_ + 2, 0.85, phase=t * 2, tent=0.9, blink=blinking(t, 0.3, 3.6), happy=0.6)
            for k in range(20):                                    # the eggs: dark specks, as small as dust
                ex, ey = LX + 30 + rr.uniform(0, 100), gy_ - 4 + rr.uniform(0, 26)
                gone = ease(prog(t, EATS + 0.03 * k, EATS + 0.2 + 0.03 * k)) if ex < LX + 95 else 0.0
                cc.arc(ex, ey, 3.2, 0, TAU)
                cc.set_source_rgba(*willow.EGG.dark[:3], 1 - gone)
                cc.fill()
                cc.arc(ex - 1, ey - 1, 1.1, 0, TAU)
                cc.set_source_rgba(1, 0.9, 0.7, 0.8 * (1 - gone))
                cc.fill()
            tint(cc, TINTS["dusk"])

        leader(c, LX - LR * 0.5, LY + LR * 0.75, sx_, sy_, 0.8 * a)
        lens(c, LX, LY, LR, inner, a)
        label(c, "eggs, as small as dust", 640, 600, window(t, DROPS + 0.1, SNAIL2 + 0.9, 0.3, 0.3), size=38)

    tl.add(s_cycle, CYC, BEG + 0.45, transition="cut")

    # ------------------------------------------------------------------ and it all begins again: another ant
    cam_Z = keyed_cam([(BEG, 1.0, 540, 1130), (DUR, 1.0, 540, 1130)])

    def s_again(c, t, ctx):
        cam = cam_Z(t)
        k = ease(prog(t, BEG + 0.5, q["cycle"].end + 1.2)) * 0.8
        gx = lerp(300, G0[0], ease(prog(t, BEG - 0.2, BEG + 0.6)))
        x, y, a = climb_pose(t, k)
        if k <= 0:
            x = gx

        def front(cc):
            ant(cc, x, y, PS, a, phase=t * 9, walking=True, wiggle=t * 4, gcol=0.10, blink=blinking(t, 0.9, 3.1),
                shadow=k <= 0.05)

        grass(c, t, cam, lit0, back=lambda cc: others(cc, t, (-30 + 14 * math.sin(t),), carry=None), front=front)

    tl.add(s_again, BEG, q["cycle"].end + 1.2, trans_dur=0.45)

    # ================================================================== end card
    def s_end(c, t, ctx):
        from engine import text as tx
        t0 = q["cycle"].end + 0.5
        c.save()
        c.translate(0, ctx.get("lift", 170))
        paint(c, bg.parchment())
        ta = ease(prog(t, t0, t0 + 0.4))
        c.push_group()
        # the three animals she grows up in, and Willow herself
        button.draw(c, st, 170, 690, 0.56, phase=t * 1.5, blink=blinking(t, 0.3, 3.6), happy=0.5)
        taper(c, [(420, 700), (412, 560), (406, 440), (386, 340), (340, 300)], 26, 8)
        ant(c, 406 - 14, 470, 1.0, -math.pi / 2, walking=False, head_dip=0.5, jaw=0.05, blink=blinking(t, 0.4, 3.0),
            wiggle=t * 1.5, shadow=False)
        willow.draw(c, st, 560, 450, 1.7, ang=-math.pi / 2 + 0.12, grown=1.0, phase=t * 1.5,
                    blink=blinking(t, 1.1, 3.4), happy=0.7)
        clover.draw(c, st, 722, 700, 0.36, tail=t * 1.5, blink=blinking(t, 0.9, 3.7), happy=0.5)
        c.pop_group_to_source()
        c.paint_with_alpha(ta)
        sub = hexc("#8a5a3a")
        tx.center(c, "Dicrocoelium dendriticum", 480, 810, 62, INK, alpha=ta, italic=True)
        tx.center(c, "the lancet liver fluke", 480, 868, 38, sub, alpha=ta * 0.9, italic=True)
        tx.center(c, "grows up in three animals: a land snail,", 480, 930, 34, sub, alpha=ta * 0.9, italic=True)
        tx.center(c, "an ant (Formica) and a grazing animal", 480, 974, 34, sub, alpha=ta * 0.9, italic=True)
        brand_plate(c, 480, 1150, ease(prog(t, t0 + 0.2, t0 + 0.7)))
        c.restore()

    tl.add(s_end, q["cycle"].end + 0.5, DUR + 0.1, trans_dur=0.7)

    # ================================================================== audio
    moods = [(0.0, "mystery"), (q["peanut"].start, "cozy"), (q["day"].start, "playful"), (q["turn"].start, "mystery"),
             (q["sesame"].start, "curious"), (q["snail"].start, "playful"), (q["split"].start, "curious"),
             (q["steer"].start, "mystery"), (q["lock"].start, "quiet"), (q["warm"].start, "cozy"),
             (q["again"].start, "mystery"), (q["cow"].start, "playful"), (q["fate"].start, "quiet"),
             (q["sisters"].start, "wonder"), (q["cycle"].start, "finale")]
    make_audio = episode_audio(DUR, Q, SCRIPT, SFX, track, moods)

    return tl, ctx, make_audio, Q


LOOK = ["teaser", "bite", "peanut", "by_day", "not_alone", "willow", "brain", "snail", "slime_ball", "ate",
        "sisters", "to_the_head", "steering", "leaves", "climbs", "locked", "morning", "work", "cow", "bite_cow",
        "gone", "fate", "liver", "eggs", "snail_eats", "again", "end"]


def look_times(Q):
    q = Q
    return dict(zip(LOOK, [
        0.0, q["wait"].word("waiting.") + 0.3, q["peanut"].word("wood") + 0.2, q["day"].word("busy") + 0.4,
        q["turn"].end + 0.3, q["sesame"].word("lancet"), q["where"].end + 0.3, q["snail"].word("snail,") + 0.3,
        q["snail"].end + 0.2, q["ate"].word("ate") - 0.1, q["split"].end + 0.2, q["head"].word("up"),
        q["steer"].word("steering.") + 0.2, q["climb"].word("leaves") + 0.4, q["clamp"].start - 0.5,
        q["lock"].word("tight.") + 0.3, q["warm"].word("relax.") + 0.4, q["back"].word("work.") + 0.3,
        q["cow"].word("grass.") + 0.2, q["munch"].start - 0.12, q["eaten"].word("ant") + 0.3,
        q["fate"].word("probably") + 0.4, q["sisters"].word("liver.") + 0.4, q["cycle"].word("droppings...") + 0.6,
        q["cycle"].word("eats") + 0.25, q["cycle"].end + 0.3, q["cycle"].end + 2.5]))


def key_times(Q):
    return list(look_times(Q).values())


def main():
    """`python -m episodes.<pkg>.episode stills|look|render|captions|check` — same as `python -m engine.ep <cmd> <ep>`."""
    from engine.ep import episode_main
    episode_main(__file__)


if __name__ == "__main__":
    main()
