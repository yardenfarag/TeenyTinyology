"""Episode 011 — Basil, Fig and Hazel: a flatworm gives a frog extra legs, and a heron finds him easier to catch.

Settings, one keyed camera per visit (judge lessons: "one setting, one camera"):
  T  lily pads from straight above (bg.lily_pads / bg.water_top): the view where all the legs can be counted
  U  under water at ~11.5 px per mm (bg.underwater): the tadpole is ~540 px, the snail ~260 px, and Fig is a 9 px
     speck at her true size, shown through the magnifying glass (kit.lens)
  K  the edge of the pond at a frog's eye level (bg.pond_bank)
  P  the pond at heron scale (bg.pond_section, cut open at the water line): Hazel ~800 px tall, 1 px = 1.6 mm, so
     Basil is 19 px long there
Composition is centred on x 540 (owner, e008). Scientific names on the end card only.
Run:
    .venv/Scripts/python -m engine.ep look e011
    .venv/Scripts/python -m engine.ep render e011
"""
import math
import os

import cairo

from characters import basil, fig, hazel
from characters.lychee import _tube
from engine import backgrounds as bg
from engine import style as styles
from engine.core import TAU, Palette, back_out, clamp, ease, ellipse, hexc, lerp, mix, prog, rng, rot_pt, window
from engine.scene import Timeline, label, sparkles, tag
from engine.voice import narrate
from engine.kit import blinking, brand_plate, drift, dropping, episode_audio, framed, keyed_cam, lens_on, paint
from episodes.e011_frog_flatworm.script import SCRIPT, SFX

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = "011-the-frog-with-six-legs"
INK = hexc("#3a2a1a")
CX = 540                       # the frame's centre line
TOP_LABEL_Y = 530              # scene coords (screen + 170): below the badge, above the action
TOPS = 1.9                     # Basil from above on the big lily pad
TOP_AT = (540, 1075)
TOP_ANG = -0.30
TAD = (670, 760)               # the tadpole's place under water (his body; the tail trails to the left)
TS = 2.0                       # his scale there
SNAIL = (880, 1450)            # the pond snail, on a stone, facing left (clear of the glass and its handle)
EXIT = (SNAIL[0] - 4, SNAIL[1] - 18)         # where the worms come out: under the shell's lower rim, never near the face
OVER = (SNAIL[0] - 50, SNAIL[1] - 290)       # their way up over the shell
HS = 1.25                      # Hazel's scale (~800 px tall)
HX = 245                       # where she stands to hunt
STRIKE = 0.75                  # how far the strike goes: her bill tip reaches the water line
FROG = (HX + 425 * HS, bg.POND_WATER - 3)     # Basil at her scale
STONE = Palette("#8f8a78", "#c4bfa8", "#5f5b4c", "#3c392f")
WATER_K = 1262                 # the water line round the heron's legs in front of the bank
PINK = fig.SKIN.base[:3]
PINK_LINE = fig.SKIN.line[:3]


# ====================================================================== small props
def speck(c, x, y, ang, t, a=1.0, k=1.0):
    """A swimming flatworm at true size under water (9 px): a pink comma with a beating tail."""
    if a <= 0:
        return
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(k, k)
    c.move_to(0, 0)
    c.curve_to(-3, 1.4 * math.sin(t * 16 + x), -6, -1.8 * math.sin(t * 16 + x), -9, 2.2 * math.sin(t * 16 + x))
    c.set_source_rgba(*PINK_LINE, 0.85 * a)
    c.set_line_width(1.8)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.stroke()
    ellipse(c, 1, 0, 4.2, 2.7, 0)
    c.set_source_rgba(*mix(fig.SKIN.light, fig.SKIN.base, 0.4)[:3], a)
    c.fill_preserve()
    c.set_source_rgba(*PINK_LINE, 0.8 * a)
    c.set_line_width(1.1)
    c.stroke()
    c.restore()


def arc3(p, q, r, k):
    """Point k (0..1) along the curve that leaves p, bends by q and ends at r."""
    a, b, d = (1 - k) ** 2, 2 * k * (1 - k), k * k
    return a * p[0] + b * q[0] + d * r[0], a * p[1] + b * q[1] + d * r[1]


def stone(c, st, x, y, rx, ry):
    def p(cc):
        cc.move_to(x - rx, y + ry)
        cc.curve_to(x - rx * 1.05, y + ry * 0.2, x - rx * 0.7, y - 4, x - rx * 0.2, y)
        cc.curve_to(x + rx * 0.4, y + 3, x + rx * 0.95, y + ry * 0.15, x + rx, y + ry)
        cc.close_path()
    st.part(c, p, STONE, x, y + ry / 2, rx, seed=1500)
    c.save()
    c.new_path()
    p(c)
    c.clip()
    r = rng(15)
    for _ in range(60):                                      # lichen and algae on the top, pits lower down
        px, py = x + r.uniform(-rx, rx), y + r.uniform(0, ry)
        top = py < y + ry * 0.35
        ellipse(c, px, py, r.uniform(8, 30), r.uniform(5, 13), r.uniform(-0.4, 0.4))
        c.set_source_rgba(*hexc("#7f9a52" if top else "#4e4a3c")[:3], 0.26 if top else 0.14)
        c.fill()
    c.restore()
    yb = y + ry                                              # mud banked up against its foot, fading into the bed
    g = cairo.LinearGradient(0, yb - 40, 0, yb + 60)
    g.add_color_stop_rgba(0, *hexc("#747a52")[:3], 1)
    g.add_color_stop_rgba(0.45, *hexc("#6d734e")[:3], 1)
    g.add_color_stop_rgba(1, *hexc("#6d734e")[:3], 0)
    c.move_to(x - rx * 1.3, yb + 60)
    c.curve_to(x - rx * 1.2, yb - 4, x - rx * 1.0, yb - 34, x - rx * 0.7, yb - 22)
    c.curve_to(x - rx * 0.3, yb - 8, x + rx * 0.1, yb - 40, x + rx * 0.5, yb - 24)
    c.curve_to(x + rx * 0.9, yb - 10, x + rx * 1.1, yb - 20, x + rx * 1.3, yb + 60)
    c.close_path()
    c.set_source(g)
    c.fill()


def flesh(cc, st, x, y, r, t, bumps):
    """What the glass shows at the base of the tadpole's back legs, seen from the side: pond water below, his skin
    and the flesh above it. bumps = [(dx, height)]: leg buds pushing down, each with a pale rod of young bone."""
    cc.set_source_rgba(*hexc("#8fcfc9"))
    cc.paint()

    def edge(px):
        h = 4 * math.sin(px / 34 + t * 0.8)
        return y - 8 + h + sum(hh * math.exp(-((px - x - dx) / 40) ** 4) for dx, hh in bumps)

    def body(up):
        cc.new_path()
        cc.move_to(x - r - 20, y - r - 20)
        cc.line_to(x + r + 20, y - r - 20)
        for i in range(61):
            px = x + r + 20 - (2 * r + 40) * i / 60
            cc.line_to(px, edge(px) - up)
        cc.close_path()
    body(0)
    cc.set_source_rgba(*hexc("#8a6a48"))                     # the skin
    cc.fill()
    body(15)
    cc.set_source_rgba(*hexc("#f3cfae"))
    cc.fill()
    cc.save()
    body(15)
    cc.clip()
    rr = rng(31)
    for _ in range(46):                                      # cells
        px, py, q = x + rr.uniform(-r, r), y + rr.uniform(-r, 60), rr.uniform(7, 15)
        ellipse(cc, px, py, q, q * 0.8, rr.uniform(0, 3))
        cc.set_source_rgba(*hexc("#e0a888")[:3], 0.28)
        cc.fill()
    for dx, hh in bumps:
        if hh < 8:
            continue
        y1 = y - 8 + hh - 34
        for w, col in ((30, "#b98f78"), (24, "#f7f3e6")):
            cc.move_to(x + dx, y - 34)
            cc.line_to(x + dx, max(y - 33, y1))
            cc.set_source_rgba(*hexc(col))
            cc.set_line_width(w)
            cc.set_line_cap(cairo.LINE_CAP_ROUND)
            cc.stroke()
    cc.restore()
    body(0)
    cc.set_source_rgba(*hexc("#4f3a28")[:3], 0.9)
    cc.set_line_width(3.5)
    cc.stroke()


def number(c, n, x, y, a):
    """A small cream disc with a number: one for each leg."""
    from engine import text as tx
    if a <= 0:
        return
    k = back_out(min(1.0, a))
    c.save()
    c.translate(x, y)
    c.scale(k, k)
    c.arc(0, 5, 31, 0, TAU)
    c.set_source_rgba(0.05, 0.15, 0.12, 0.16 * a)
    c.fill()
    c.arc(0, 0, 29, 0, TAU)
    c.set_source_rgba(0.99, 0.96, 0.89, 0.97 * min(1.0, a))
    c.fill()
    tx.center(c, str(n), 0, 13, 38, INK, alpha=min(1.0, a), bold=True)
    c.restore()


def splash(c, t, t0, x, y, k=1.0):
    """Drops thrown up and rings on the surface."""
    s = t - t0
    if not 0 < s < 1.1:
        return
    r = rng(77)
    for i in range(16):
        vx, vy = r.uniform(-230, 230) * k, -r.uniform(260, 560) * k
        px, py = x + vx * s, y + vy * s + 900 * k * s * s
        if py < y + 6:
            ellipse(c, px, py, r.uniform(3, 7) * k, r.uniform(4, 9) * k, 0)
            c.set_source_rgba(0.95, 1, 1, 0.9 * (1 - s / 1.1))
            c.fill()
    for j in range(3):
        q = prog(s, j * 0.14, 0.75 + j * 0.16)
        if 0 < q < 1:
            ellipse(c, x, y, (16 + 110 * q) * k, (4 + 14 * q) * k, 0)
            c.set_source_rgba(1, 1, 1, 0.85 * (1 - q))
            c.set_line_width(3.5)
            c.stroke()


def heron_leg(c, st, x, foot_y, lean, spread):
    """A heron's leg at a frog's scale (~14 px per mm, so ~100 px thick): scaly, a knobbly ankle and three long toes.
    In the air the toes hang together, pointing down; `spread` 0..1 opens them as the foot goes into the water
    (solid above WATER_K, dim and greenish below it)."""
    P = Palette("#a3a08f", "#cfccb9", "#6f6d60", "#403e37")

    def shin(cc):
        cc.move_to(-46, -1900)
        cc.line_to(46, -1900)
        cc.curve_to(48, -1200, 40, -500, 42, -210)
        cc.curve_to(46, -170, 64, -140, 62, -96)
        cc.curve_to(60, -50, 62, -20, 58, 6)
        cc.curve_to(40, 26, -36, 26, -54, 6)
        cc.curve_to(-60, -30, -56, -54, -58, -96)
        cc.curve_to(-60, -140, -42, -170, -42, -210)
        cc.curve_to(-40, -500, -48, -1200, -46, -1900)
        cc.close_path()

    def toes():
        for i, (hang, flat) in enumerate((((-58, 200), (-215, 44)), ((64, 225), (330, 40)), ((6, 285), (200, 66)))):
            dx, dy = lerp(hang[0], flat[0], spread), lerp(hang[1], flat[1], spread)
            pts = [(0, -22), (dx * 0.36, dy * 0.30), (dx * 0.72, dy * 0.66), (dx, dy)]
            a = math.atan2(pts[3][1] - pts[2][1], pts[3][0] - pts[2][0])
            c.move_to(dx - math.sin(a) * 9, dy + math.cos(a) * 9)                   # the claw
            c.line_to(dx + math.cos(a) * 34, dy + math.sin(a) * 34)
            c.line_to(dx + math.sin(a) * 9, dy - math.cos(a) * 9)
            c.close_path()
            c.set_source_rgba(*P.line)
            c.fill()
            toe = _tube(pts, [44, 27, 21, 11], n=26)

            def path(cc, toe=toe):
                cc.move_to(*toe[0])
                for q_ in toe[1:]:
                    cc.line_to(*q_)
                cc.close_path()
            st.part(c, path, P, dx * 0.5, dy * 0.5, 80, seed=1520 + i)
            for u in (0.42, 0.56, 0.70, 0.84):               # joint creases
                jx, jy = dx * u, dy * (u - 0.04)
                st.line(c, [(jx - math.sin(a) * 15, jy + math.cos(a) * 15), (jx + math.sin(a) * 15, jy - math.cos(a) * 15)],
                        2.4, P.line, 0.4)

    def leg():
        c.save()
        c.translate(x, foot_y)
        c.rotate(lean)
        toes()                                               # first, so the rounded end of the shin covers their tops
        st.part(c, shin, P, 0, -500, 100, seed=1510)
        c.save()
        c.new_path()
        shin(c)
        c.clip()
        g = cairo.LinearGradient(-60, 0, 60, 0)              # round, not flat
        for u, al in ((0.0, 0.55), (0.34, 0.0), (0.58, 0.0), (1.0, 0.65)):
            g.add_color_stop_rgba(u, *P.dark[:3], al)
        c.set_source(g)
        c.paint()
        for i in range(40):                                  # broad plates down the front, small scales at the edges
            y = -24 - i * 46
            st.line(c, [(-24, y - 8), (-8, y + 5), (14, y + 5), (28, y - 8)], 2.6, P.line, 0.42)
            for sx in (-38, 40):
                st.line(c, [(sx - 9, y - 20), (sx, y - 13), (sx + 9, y - 20)], 2.2, P.line, 0.32)
        c.restore()
        c.restore()
    c.save()
    c.rectangle(-600, -2200, 2400, WATER_K + 2200)
    c.clip()
    leg()
    c.restore()
    c.save()                                                 # the part under water, stopping at the bank in front
    c.rectangle(-600, WATER_K, 2400, bg.BANK_GROUND - 30 - WATER_K)
    c.clip()
    c.push_group()
    leg()
    c.pop_group_to_source()
    c.paint_with_alpha(0.45)
    c.restore()


# ====================================================================== the episode
def build(style_name):
    st = styles.get(style_name)
    TEASER = 0.9
    track, Q, caps, end = narrate(SCRIPT, os.path.join(HERE, "voice_cache"), t0=TEASER + 0.15)
    DUR = end + 4.9                      # end card fully readable >= 4 s
    tl = Timeline(DUR, captions=caps)
    ctx = {"style": st, "vignette": bg.vignette(), "watermark": True, "fade_in": 0.0}
    q = Q

    def frog_top(c, x, y, s, t, **kw):
        kw.setdefault("blink", blinking(t, 0.4, 3.1))
        kw.setdefault("phase", t * 1.5)
        basil.draw_top(c, st, x, y, s, **kw)

    def frog(c, x, y, s, t, **kw):
        kw.setdefault("blink", blinking(t, 0.4, 3.1))
        kw.setdefault("phase", t)
        basil.draw(c, st, x, y, s, **kw)

    def tadpole(c, x, y, s, t, **kw):
        kw.setdefault("blink", blinking(t, 0.4, 3.1))
        kw.setdefault("phase", t)
        basil.draw_tadpole(c, st, x, y, s, **kw)

    def snail(c, t):
        c.save()
        c.translate(*SNAIL)
        c.scale(-1, 1)
        fig.draw_snail(c, st, 0, 0, 1.3, phase=t, blink=blinking(t, 1.7, 3.6))
        c.restore()

    def top_pt(px, py, x=TOP_AT[0], y=TOP_AT[1], s=TOPS, ang=TOP_ANG):
        dx, dy = rot_pt(px * s, py * s, ang)
        return x + dx, y + dy

    # ================================================================== T. hook: the frog with six legs, from above
    H1 = q["basil"].start - 0.2
    WORMS = q["did"].word("worms")
    cam_h = keyed_cam([(0.0, 1.0, 540, 1130), (q["did"].start, 1.07, 540, 1150), (H1 + 0.2, 1.12, 560, 1160)])
    FEET = [(-96, -86), (96, -86), (-136, 126), (136, 126), (-44, 212), (44, 212)]
    L_H = (795, 600, 172)

    def s_hook(c, t, ctx):
        cam = cam_h(t)
        c.save()
        cam.apply(c)
        paint(c, bg.lily_pads())
        bg.ripples_top(c, t, a=0.3)
        hop = math.sin(math.pi * prog(t, q["hook"].word("six") - 0.1, q["hook"].word("six") + 0.35))
        frog_top(c, TOP_AT[0], TOP_AT[1], TOPS * (1 + 0.05 * hop), t, ang=TOP_ANG + 0.02 * math.sin(t), kick=0.12 * hop)
        c.restore()
        SIX = q["hook"].word("six")
        for i, f in enumerate(FEET):                         # the legs, counted
            x, y = cam.screen(*top_pt(*f))
            number(c, i + 1, x, y, window(t, SIX - 0.15 + i * 0.11, q["did"].start + 0.35, 0.22, 0.25))
        LX, LY, LR = L_H
        la = ease(prog(t, WORMS - 0.25, WORMS + 0.2))

        def inner(cc):                                       # several of them, resting under the skin by his hip
            cc.set_source_rgba(*hexc("#f3cfae"))
            cc.paint()
            rr = rng(12)
            for _ in range(40):
                a, d, z = rr.uniform(0, TAU), rr.uniform(0, LR), rr.uniform(8, 17)
                ellipse(cc, LX + math.cos(a) * d, LY + math.sin(a) * d, z, z * 0.8, a)
                cc.set_source_rgba(*hexc("#e0a888")[:3], 0.26)
                cc.fill()
            for i, (dx, dy, r_) in enumerate(((-2, 8, 62), (-104, -58, 44), (96, -74, 48), (-92, 84, 48), (98, 84, 44))):
                k = back_out(prog(t, WORMS - 0.05 + i * 0.09, WORMS + 0.3 + i * 0.09))
                if k > 0.02:
                    fig.draw_cyst(cc, st, LX + dx, LY + dy + 3 * math.sin(t * 1.6 + i), r_ * k, t,
                                  blink=blinking(t, i * 0.7, 2.6))
        lens_on(c, t, L_H, cam.screen(*top_pt(16, 74)), inner, la)
        label(c, "Worms gave this frog extra legs", CX, 560, 1 - ease(prog(t, 1.0, 1.3)), size=50)     # the thumbnail

    tl.add(s_hook, 0.0, H1 + 0.2, trans_dur=0.3)

    # ================================================================== U. under water: meet Basil
    B0, B1 = q["basil"].start, q["fig"].start
    LEGS = q["basil"].word("legs")
    cam_b = keyed_cam([(B0 - 0.2, 1.0, 540, 1130), (LEGS - 0.5, 1.06, 540, 1080), (LEGS + 0.5, 1.34, 590, 1060),
                       (B1 + 0.3, 1.42, 590, 1070)])

    def under_scene(c, t, cam, actors):
        c.save()
        cam.apply(c)
        paint(c, bg.underwater())
        bg.motes(c, t, n=30, y0=470, y1=1650, seed=3, a=0.45)
        actors(c)
        c.restore()

    def s_basil(c, t, ctx):
        cam = cam_b(t)
        k = ease(prog(t, B0 - 0.6, B0 + 1.1))
        bx, by = drift(t, lerp(430, 660, k), 970, 8, 9, 0.8)
        grow = ease(prog(t, q["basil"].word("starting") - 0.2, q["basil"].end + 0.2))
        s = 2.2

        def actors(cc):
            bg.bubbles(cc, t, 830, 1000, n=5, seed=4, spread=16, speed=170)
            tadpole(cc, bx, by, s, t, legs=lerp(0.10, 0.34, grow), happy=0.8, ang=0.03 * math.sin(t * 0.9))
        under_scene(c, t, cam, actors)
        tx_, ty_ = cam.screen(bx + 10 * s, by - 52 * s)
        tag(c, "Basil", tx_, ty_, window(t, q["basil"].word("Basil") - 0.2, LEGS - 0.35, 0.25, 0.25), sub="a chorus frog")
        label(c, "a tadpole can be almost 5 cm long", CX, TOP_LABEL_Y, window(t, B0 + 1.25, B1 + 0.3, 0.3, 0.2), size=36)

    tl.add(s_basil, B0 - 0.2, B1 + 0.3, transition="cut")

    # ------------------------------------------------------------------ Fig, the snail, and the way in
    F0, F1 = q["fig"].start, q["extra"].start
    LEFT, NEEDS = q["snail"].word("left"), q["snail"].word("needs")
    FINDS, IN_ = q["burrow"].word("finds"), q["burrow"].word("burrows")
    MANY = q["others"].word("many")
    WRAP, COAT, RESTS = q["rest"].word("wraps"), q["rest"].word("coat"), q["rest"].word("rests")
    W0, WRONG = q["wrong"].start, q["wrong"].word("wrong")
    M0 = q["mystery"].start
    L_F = (540, 870, 215)                                    # Fig's glass while there is no Basil yet
    L_S = (540, 1235, 215)                                   # the glass under Basil's growing legs
    START = (440, 1270)                                      # Fig's place in open water
    cam_f = keyed_cam([(F0 - 0.2, 1.0, 540, 1130), (q["snail"].start, 1.12, 540, 1150),
                       (LEFT + 0.2, 1.34, 640, 1280), (q["snail"].word("now") - 0.1, 1.40, 640, 1280),
                       (NEEDS + 0.6, 1.0, 540, 1130), (W0, 1.0, 540, 1130), (W0 + 0.9, 1.48, 540, 885),
                       (M0 - 0.25, 1.55, 535, 890), (M0 + 0.4, 1.0, 540, 1130), (F1 + 0.3, 1.04, 540, 1120)])

    def tad_at(t):
        k = ease(prog(t, NEEDS - 0.45, FINDS + 0.25))
        up = 34 * ease(prog(t, M0 - 0.25, M0 + 0.4))            # clear of the glass, so all four feet show
        return drift(t, lerp(-330, TAD[0], k), TAD[1] + 60 * (1 - k) - up, 5, 6, 0.8)

    def bud_at(t):
        return basil.to_world(*tad_at(t), TS, 0.0, *basil.BUD)

    def s_fig(c, t, ctx):
        cam = cam_f(t)
        bx, by = tad_at(t)
        ux, uy = bud_at(t)
        go = ease(prog(t, FINDS - 0.35, IN_ - 0.1))
        fx, fy = drift(t, START[0], START[1], 12, 9, 1.2)
        fx, fy = lerp(fx, ux, go), lerp(fy, uy + 6, go)
        fang = lerp(-math.pi / 2 + 0.4 * math.sin(t * 1.3), math.atan2(uy - START[1], ux - START[0]), min(1.0, go * 4))
        legs = lerp(0.34, 0.95, ease(prog(t, W0 + 0.5, M0 + 0.6)))
        extra = 0.95 * back_out(prog(t, q["wrong"].word("grow") - 0.25, WRONG + 0.55)) if t > W0 else 0.0

        def actors(cc):
            stone(cc, st, SNAIL[0] + 10, SNAIL[1] - 4, 270, 330)
            swarm(cc, True)                                  # out from behind the shell ...
            snail(cc, t)
            swarm(cc, False)                                 # ... and into open water
            if bx > -320:
                tadpole(cc, bx, by, TS, t, legs=legs, extra=extra, happy=0.6 if t < WRONG - 0.2 else -2.1,
                        look=(0.0, 0.0) if t < W0 + 0.8 else (-0.9, 0.7))
            speck(cc, fx, fy, fang, t, 1 - prog(t, IN_ + 0.2, IN_ + 0.6))

        def swarm(cc, hidden):
            r = rng(8)
            for i in range(26):                              # others leave the snail too, and find him
                t0 = LEFT - 1.05 + i * 0.085
                if t < t0:
                    continue
                kx = ease(prog(t, t0, t0 + 1.7))
                gx, gy = START[0] + r.uniform(-330, 330), START[1] + r.uniform(-170, 120)
                out = (EXIT[0] + r.uniform(-24, 24), EXIT[1])
                off = r.uniform(-34, 34), r.uniform(-8, 10)
                if (kx < 0.46) != hidden:
                    continue
                px, py = arc3(out, OVER, (gx, gy), kx)
                qx, qy = arc3(out, OVER, (gx, gy), min(1.0, kx + 0.03))
                head = math.atan2(qy - py, qx - px) if kx < 0.97 else math.atan2(gy - OVER[1], gx - OVER[0])
                px, py = px + 10 * kx * math.sin(t * 1.1 + i), py + 8 * kx * math.sin(t * 1.4 + i * 2)
                ka = ease(prog(t, MANY - 0.75 + 0.05 * (i % 9), MANY + 0.55 + 0.06 * (i % 9)))
                px, py = lerp(px, ux + off[0], ka), lerp(py, uy + off[1], ka)
                ang = head + 0.4 * kx * math.sin(t * 1.5 + i)
                if ka > 0:
                    ang = math.atan2(uy - gy, ux - gx)
                speck(cc, px, py, ang, t + i, (1 - prog(ka, 0.93, 1.0)) * prog(t, t0, t0 + 0.2))
        under_scene(c, t, cam, actors)

        # -------- Fig by herself
        LX, LY, LR = L_F
        la1 = window(t, F0 - 0.05, LEFT - 0.15, 0.4, 0.35)

        def inner1(cc):
            cc.set_source_rgba(*hexc("#8fcfc9"))
            cc.paint()
            bg.motes(cc, t, n=26, y0=LY - LR, y1=LY + LR, seed=7, a=0.7)
            fig.draw(cc, st, LX + 26 * math.sin(t * 1.5), LY - 38 + 16 * math.sin(t * 2.1), 1.62,
                     ang=-math.pi / 2 + 0.22 * math.sin(t * 1.5 + 1.2), phase=t, blink=blinking(t, 1.2, 2.9), happy=0.8)
        lens_on(c, t, L_F, cam.screen(fx, fy), inner1, la1)
        tag(c, "Fig", LX, LY - LR + 24, window(t, q["fig"].word("Fig") - 0.2, LEFT - 0.2, 0.25, 0.25), sub="a flatworm")
        label(c, "circled: Fig next to the snail, to scale", CX, 512, window(t, q["fig"].word("less") - 0.25, LEFT - 0.2, 0.3, 0.2),
              size=36)

        # -------- beside his growing legs
        LX2, LY2, LR2 = L_S
        la2 = window(t, FINDS + 0.2, W0 + 0.3, 0.4, 0.35)
        la3 = window(t, M0 + 0.1, F1 + 0.3, 0.45, 0.01)
        target = cam.screen(ux, uy)
        push = ease(prog(t, IN_ - 0.1, IN_ + 1.05))
        near = ease(prog(t, FINDS + 0.2, IN_ - 0.1))
        fy2 = lerp(lerp(LY2 + 175, LY2 + 78, near), LY2 - 92, push)
        wriggle = 0.16 * math.sin(t * 13) * math.sin(math.pi * push)
        wrap = ease(prog(t, WRAP - 0.05, COAT + 0.1))
        SPOT = (LX2 - 18, LY2 - 92)

        def inner2(cc):
            flesh(cc, st, LX2, LY2, LR2, t, [(118, 62 + 4 * math.sin(t))])
            for i, (dx, dy, d) in enumerate(((-128, -70, 0.0), (72, -138, 0.22), (-92, -148, 0.40), (82, -56, 0.75))):
                k = ease(prog(t, MANY - 0.55 + d, MANY + 0.6 + d))
                wr = ease(prog(t, WRAP + 0.1 + d, COAT + 0.3 + d))
                if k > 0:
                    sx = LX2 + dx + (1 - k) * (20 - 30 * (i % 2))
                    if wr < 0.5:
                        fig.draw(cc, st, sx, lerp(LY2 + 260, LY2 + dy, k), 0.72 * (1 - 0.35 * wr), phase=t + i,
                                 tail=1 - prog(k, 0.75, 1.0), ang=-math.pi / 2 + 0.2 * math.sin(t * 9 + i) * (1 - k),
                                 blink=blinking(t, i * 0.8, 2.7))
                    else:
                        fig.draw_cyst(cc, st, sx, LY2 + dy, (30 if i == 3 else 36) * lerp(0.7, 1.0, prog(wr, 0.5, 1.0)), t,
                                      blink=t > RESTS)
            if wrap < 0.5:                                   # one face at a time: swapped at equal size
                fig.draw(cc, st, SPOT[0], fy2, 1.12 * (1 - 0.28 * wrap), ang=-math.pi / 2 + wriggle, phase=t,
                         tail=1 - prog(push, 0.7, 1.0), blink=blinking(t, 1.2, 2.9), happy=0.6)
            else:
                fig.draw_cyst(cc, st, SPOT[0], SPOT[1], 62 * lerp(0.8, 1.0, back_out(prog(wrap, 0.5, 1.0))), t,
                              blink=t > RESTS or blinking(t, 1.2, 2.9))
            if 0 < wrap < 1:                                 # the coat closing round her
                cc.arc(SPOT[0], SPOT[1], 74, -math.pi / 2, -math.pi / 2 + TAU * wrap)
                cc.set_source_rgba(*fig.COAT.light[:3], 0.95 * math.sin(math.pi * min(1, wrap * 1.1 + 0.1)) ** 0.5)
                cc.set_line_width(8)
                cc.set_line_cap(cairo.LINE_CAP_ROUND)
                cc.stroke()

        def inner3(cc):
            g = ease(prog(t, M0 - 0.2, F1))
            flesh(cc, st, LX2, LY2, LR2, t, [(118, 70 + 26 * g), (30, 60 * g + 14), (-88, 52 * g)])
            for i, (dx, dy, r_) in enumerate(((-18, -92, 62), (-128, -70, 36), (72, -138, 36), (-92, -148, 36),
                                                  (82, -56, 30))):
                pul = (t * 0.7 + i * 0.25) % 1.0             # something reaches the growing legs: nobody knows what
                cc.arc(LX2 + dx, LY2 + dy, r_ + 46 * pul, 0, TAU)
                cc.set_source_rgba(*fig.GRAIN[:3], 0.42 * (1 - pul))
                cc.set_line_width(3)
                cc.set_dash([7, 8])
                cc.stroke()
                cc.set_dash([])
                fig.draw_cyst(cc, st, LX2 + dx, LY2 + dy, r_, t, blink=True)
        lens_on(c, t, L_S, target, inner2, la2)
        lens_on(c, t, L_S, target, inner3, la3)
        label(c, "resting just under his skin", CX, TOP_LABEL_Y, window(t, COAT - 0.3, W0 + 0.35, 0.3, 0.3), size=36)
        label(c, "two ideas so far: injury, or a chemical", CX, TOP_LABEL_Y, window(t, M0 + 0.15, F1 + 0.3, 0.3, 0.01),
              size=36)

    tl.add(s_fig, F0 - 0.2, F1 + 0.3, transition="cut")

    # ================================================================== T. one leg missing, or two extra
    E0, E1 = q["extra"].start, q["jump"].start
    BAS, TWO = q["extra"].word("Basil"), q["extra"].word("two")
    P2 = bg.PADS[1]
    cam_e = keyed_cam([(E0 - 0.2, 2.3, P2[0], P2[1] - 10), (BAS - 0.25, 2.45, P2[0], P2[1] - 10),
                       (BAS + 0.45, 1.24, 540, 1318), (E1 + 0.3, 1.28, 540, 1312)])

    def s_extra(c, t, ctx):
        cam = cam_e(t)
        c.save()
        cam.apply(c)
        paint(c, bg.lily_pads())
        bg.ripples_top(c, t, a=0.3)
        frog_top(c, P2[0] - 8, P2[1] - 34, 0.98, t, ang=0.16 + 0.02 * math.sin(t), extra=0.0, missing=1,
                 blink=blinking(t, 1.9, 2.8), kick=0.10 * math.sin(math.pi * prog(t, q["extra"].word("missing"), E0 + 2.2)))
        wig = math.sin(math.pi * prog(t, TWO - 0.1, TWO + 0.7))
        frog_top(c, TOP_AT[0], TOP_AT[1], TOPS, t, ang=TOP_ANG + 0.03 * math.sin(t * 1.2), kick=0.16 * wig,
                 phase=t * 1.5 + 3 * wig)
        c.restore()
        MISS = q["extra"].word("missing")
        x, y = cam.screen(P2[0] + 78, P2[1] + 30)            # where the other leg should be
        rk = window(t, MISS - 0.1, BAS - 0.1, 0.25, 0.25)
        if rk > 0:
            c.arc(x, y, 66 + 4 * math.sin(t * 5), 0, TAU)
            c.set_source_rgba(1, 0.95, 0.7, 0.98 * rk)
            c.set_line_width(8)
            c.set_dash([18, 14])
            c.stroke()
            c.set_dash([])
        for i, f in enumerate(((-42, 200), (42, 200))):
            x, y = cam.screen(*top_pt(*f))
            ra = window(t, TWO - 0.05 + i * 0.14, E1 + 0.3, 0.25, 0.01)
            if ra > 0:
                c.arc(x, y, (58 + 4 * math.sin(t * 5 + i)) * back_out(ra), 0, TAU)
                c.set_source_rgba(1, 0.95, 0.7, 0.95 * ra)
                c.set_line_width(6)
                c.stroke()
        label(c, "later, as young frogs", CX, TOP_LABEL_Y, window(t, E0 + 0.1, BAS - 0.1, 0.3, 0.25), size=36)
        label(c, "up to six extra legs have been found", CX, 500, window(t, BAS + 0.15, E1 + 0.3, 0.3, 0.01), size=36)

    tl.add(s_extra, E0 - 0.2, E1 + 0.3, transition="cut")

    # ================================================================== K. the bank: a short jump ...
    J0, SWIM = q["jump"].start, q["jump"].word("and") + 0.05
    J1 = q["good"].start
    GO, LAND = q["jump"].word("jump") - 0.12, q["jump"].word("far") + 0.18
    X0, FULL = 240, 580                                      # take-off, and how far a frog with four legs gets
    cam_j = keyed_cam([(J0 - 0.2, 1.0, 540, 1130), (SWIM + 0.3, 1.05, 540, 1150)])
    TEST = "in tests: jumps 41% shorter, swimming 37% slower"

    def leap_at(t, dist, h, ghost):
        k = prog(t, J0 - 0.5, J0 + 0.22) if ghost else prog(t, GO, LAND)     # the normal frog goes first
        return X0 + dist * k, bg.BANK_GROUND - 14 - h * 4 * k * (1 - k), k

    def s_jump(c, t, ctx):
        cam = cam_j(t)
        c.save()
        cam.apply(c)
        paint(c, bg.pond_bank())
        bg.water_shimmer(c, t, y0=900, y1=1320)
        crouch = math.sin(math.pi * prog(t, GO - 0.45, GO + 0.02))
        for dist, h, ghost in ((FULL, 330, True), (FULL * 0.59, 190, False)):    # ghost = the frog with normal legs
            x, y, k = leap_at(t, dist, h, ghost)
            air = math.sin(math.pi * clamp(k)) ** 0.6 if 0 < k < 1 else 0.0
            land = J0 + 0.22 if ghost else LAND
            sq = (0 if ghost else 0.10 * crouch) + 0.12 * math.sin(math.pi * prog(t, land, land + 0.28))
            if k > 0:                                        # the arc of each jump
                n = max(2, int(40 * k))
                for i in range(n + 1):
                    u = k * i / n
                    if i % 2:
                        continue
                    c.arc(X0 + dist * u, bg.BANK_GROUND - 84 - h * 4 * u * (1 - u), 5, 0, TAU)
                    c.set_source_rgba(*((1, 1, 1) if ghost else hexc("#f2b84b")[:3]), 0.9)
                    c.fill()
            if k <= 0 or k >= 1:
                st.shadow(c, x, y + 8, 105, 12)
            c.save()
            c.translate(x, y)
            c.scale(1 + sq, 1 - sq)
            kw = dict(leap=air, ang=lerp(-0.28, 0.34, k) * air)
            if ghost:
                frog(c, 0, 0, 0.85, t + 1.3, extra=0.0, **kw)
                top = cam.screen(min(x + 40, 775), y - 128 - 20 * air)
            else:
                frog(c, 0, 0, 0.85, t, happy=0.2, **kw)
                own = cam.screen(x - 42, y - 118 - 20 * air)
            c.restore()
        c.restore()
        tag(c, "Basil", *own, window(t, J0 - 0.1, SWIM + 0.3, 0.2, 0.01), size=38)
        tag(c, "normal legs", *top, window(t, J0 - 0.1, SWIM + 0.3, 0.2, 0.01), size=38)
        label(c, TEST, CX, TOP_LABEL_Y, window(t, J0 + 0.1, J1 + 0.3, 0.3, 0.2), size=34)

    tl.add(s_jump, J0 - 0.2, SWIM + 0.1, transition="cut")

    # ------------------------------------------------------------------ ... and a slow swim (from above)
    cam_s = keyed_cam([(SWIM - 0.1, 1.0, 540, 1130), (J1 + 0.3, 1.06, 540, 1130)])

    SV = 200                                                 # px per second with normal legs; Basil 37% slower

    def stroke(t, per):
        u = (t / per) % 1.0                                  # kick out fast, glide, fold up slowly
        return ease(u / 0.28) if u < 0.28 else (1.0 if u < 0.5 else 1 - ease((u - 0.5) / 0.5))

    def s_swim(c, t, ctx):
        cam = cam_s(t)
        c.save()
        cam.apply(c)
        paint(c, bg.water_top())
        bg.ripples_top(c, t)
        s0 = t - (SWIM - 0.2)
        for x, v, per, ex, off in ((750, SV, 0.62, 0.0, 0.25), (330, SV * 0.63, 0.95, 1.0, 0.0)):
            y = 1265 - v * s0
            for j in range(3):                               # a widening wake behind each frog
                yy, w = y + 250 + j * 70, 50 + j * 34
                c.move_to(x - w, yy + 26)
                c.curve_to(x - w * 0.4, yy - 12, x + w * 0.4, yy - 12, x + w, yy + 26)
                c.set_source_rgba(1, 1, 1, 0.42 - 0.12 * j)
                c.set_line_width(5)
                c.stroke()
            frog_top(c, x, y, 1.28, t, extra=ex, kick=stroke(t + off, per), ang=0.05 * math.sin(t * 5) * (ex + 0.3),
                     blink=blinking(t, 0.9 + ex, 3.0))
        c.restore()
        yb = 1265 - SV * 0.63 * s0 - 92 * 1.28
        x, y = cam.screen(330, yb)
        x2, y2 = cam.screen(750, 1265 - SV * s0 - 92 * 1.28)
        tag(c, "normal legs", x2, y2 - 6, window(t, SWIM - 0.1, J1 + 0.3, 0.2, 0.01), size=38)
        tag(c, "Basil", x, y - 6, window(t, SWIM - 0.1, J1 + 0.3, 0.2, 0.01), size=38)
        label(c, TEST, CX, TOP_LABEL_Y, window(t, J0 + 0.1, J1 + 0.3, 0.3, 0.2), size=34)

    tl.add(s_swim, SWIM - 0.1, J1 + 0.1, transition="cut")

    # ================================================================== K. bad for Basil, good for Fig; big feet
    G0, G1 = J1, q["hazel"].start
    GOOD, N0 = q["good"].word("good"), q["needs"].start
    INSIDE, EATS = q["needs"].word("inside"), q["needs"].word("eats")
    KX, KS = 535, 1.95
    L_G = (540, 775, 195)
    cam_g = keyed_cam([(G0 - 0.2, 1.22, 540, 1220), (q["good"].word("But") - 0.2, 1.2, 540, 1220),
                       (q["good"].word("But") + 0.5, 1.0, 540, 1130), (INSIDE, 1.0, 540, 1130), (G1 + 0.3, 1.07, 540, 1110)])

    def step_in(t, t0):
        return prog(t, t0 - 0.60, t0 + 0.15)

    def s_good(c, t, ctx):
        cam = cam_g(t)
        shake = 5 * math.sin(t * 60) * window(t, INSIDE + 0.1, INSIDE + 0.45, 0.05, 0.25)
        BAD = q["good"].word("bad")
        up_k = prog(t, BAD - 0.12, BAD + 0.42)                             # a real hop, and a clumsy landing
        tryit = math.sin(math.pi * up_k)
        thud = math.sin(math.pi * prog(t, BAD + 0.38, BAD + 0.85))
        duck = max(math.sin(math.pi * prog(t, INSIDE + 0.12, INSIDE + 0.85)), math.sin(math.pi * prog(t, EATS + 0.08, EATS + 0.85)),
                   math.sin(math.pi * prog(t, BAD - 0.42, BAD - 0.08)))     # crouching: before the hop, at each footfall
        c.save()
        cam.apply(c)
        c.translate(0, shake)
        paint(c, bg.pond_bank())
        bg.water_shimmer(c, t, y0=900, y1=1320)
        for x, t0 in ((215, INSIDE + 0.1), (880, EATS + 0.05)):            # a heron wades up behind him
            k = step_in(t, t0)
            if k > 0:
                e = ease(k)                                                # swung in from the left, down into the water
                heron_leg(c, st, x - 230 * (1 - e), lerp(-190, 1250, e ** 1.15), lerp(0.30, 0.07 if x < 540 else -0.04, e),
                          ease(prog(k, 0.72, 1.0)))
                splash(c, t, t0 + 0.08, x, 1258, 1.7)
                for j in range(2):
                    qk = ((t - t0) * 0.6 + j * 0.5) % 1.0
                    if t > t0 + 0.15:
                        ellipse(c, x, 1262, 70 + 90 * qk, 9 + 11 * qk)
                        c.set_source_rgba(1, 1, 1, 0.6 * (1 - qk))
                        c.set_line_width(4)
                        c.stroke()
        st.shadow(c, KX - 20, bg.BANK_GROUND - 4, 230, 20)
        up = t > INSIDE + 0.15
        c.save()
        c.translate(KX, bg.BANK_GROUND - 12 - 92 * tryit)
        c.rotate(0.16 * tryit * (1 if up_k > 0.5 else -1) + 0.09 * thud)
        c.scale(1 + 0.10 * duck + 0.08 * thud, 1 - 0.13 * duck - 0.12 * thud)
        frog(c, 0, 0, KS, t, leap=0.42 * tryit, happy=-1.0, phase=t + 2.2 * thud,
             look=(-0.6, -0.9) if up and t < EATS else ((0.5, -0.9) if up else (0.2, 0.7)))
        c.restore()
        c.restore()
        LX, LY, LR = L_G
        la = window(t, q["good"].word("But") + 0.1, N0 + 1.1, 0.4, 0.4)

        def inner(cc):
            cc.set_source_rgba(*hexc("#f3cfae"))
            cc.paint()
            rr = rng(12)
            for _ in range(40):
                a, d, z = rr.uniform(0, TAU), rr.uniform(0, LR), rr.uniform(8, 17)
                ellipse(cc, LX + math.cos(a) * d, LY + math.sin(a) * d, z, z * 0.8, a)
                cc.set_source_rgba(*hexc("#e0a888")[:3], 0.26)
                cc.fill()
            hop = 12 * abs(math.sin((t - GOOD) * 6)) * window(t, GOOD, GOOD + 1.0, 0.1, 0.3)
            fig.draw_cyst(cc, st, LX, LY - hop, 118, t, blink=t < GOOD - 0.2 or blinking(t, 1.2, 2.9))
        hip = cam.screen(KX - 66 * KS, bg.BANK_GROUND - 12 - 44 * KS)
        lens_on(c, t, L_G, hip, inner, la)
        sparkles(c, LX, LY, t, GOOD, r=235, r0=0.8)
        label(c, "these worms also grow up in hawks, ducks and badgers", CX, TOP_LABEL_Y,
              window(t, INSIDE + 0.35, G1 + 0.3, 0.3, 0.2), size=34)

    tl.add(s_good, G0 - 0.1, G1 + 0.3, transition="cut")

    # ================================================================== P. Hazel
    Z0, Z1 = q["hazel"].start, q["drop"].start
    A0 = q["easier"].start
    HIT = q["strike"].word("strikes") + 0.06
    SWAL = q["strike"].word("and") + 0.30
    HOME = q["strike"].word("home")
    GROW, EGGS = q["eggs"].word("grows"), q["eggs"].word("eggs")
    L_E = (752, 850, 168)                                    # Basil's glass, above him
    L_B = (725, 1030, 190)                                   # Fig's glass, beside Hazel's belly
    cam_z = keyed_cam([(Z0 - 0.2, 1.0, 540, 1130), (A0, 1.0, 540, 1130), (q["strike"].start, 1.05, 540, 1120),
                       (HIT - 0.1, 1.22, 600, 1130), (HIT + 0.3, 1.24, 600, 1120), (SWAL + 0.75, 1.04, 520, 1060),
                       (Z1 + 0.3, 1.14, 500, 1060)])

    def pond_scene(c, t, cam, birds, front=None):
        c.save()
        cam.apply(c)
        paint(c, bg.pond_section())
        bg.pond_glints(c, t)
        birds(c)
        bg.pond_water(c, t)
        if front:
            front(c)
        c.restore()

    def pad(c, t, k=1.0):
        x, y = FROG[0], bg.POND_WATER
        ellipse(c, x, y + 1, 46, 7)
        c.set_source_rgba(*hexc("#3f7f52"))
        c.fill()
        ellipse(c, x - 4, y - 1, 38, 4)
        c.set_source_rgba(*hexc("#7fb873"))
        c.fill()

    def s_hazel(c, t, ctx):
        cam = cam_z(t)
        walk = prog(t, Z0 - 0.5, q["hazel"].word("heron") - 0.1)
        x = lerp(-60, HX, walk)
        coil = 0.9 * ease(prog(t, A0 + 0.2, A0 + 2.4)) + 0.1 * ease(prog(t, HIT - 0.45, HIT - 0.12))
        back = ease(prog(t, HIT + 0.40, SWAL - 0.1))
        strike = STRIKE * ease(prog(t, HIT - 0.14, HIT + 0.04)) * (1 - back)
        coil *= 1 - 0.9 * back
        near = window(t, HIT + 0.15, SWAL + 0.95, 0.65, 0.6)               # close on her head while she lifts him
        if near > 0:
            hx, hy = hazel.head_world(x, bg.POND_BED, HS, coil, strike, t)
            cam = framed(lerp(cam.z, 1.65, near), lerp(cam.wx, hx + 48, near), lerp(cam.wy, hy + 95, near))
        got = HIT + 0.04 < t < SWAL + 0.05
        mouth = max(0.55 * window(t, HIT - 0.12, HIT + 0.12, 0.1, 0.08), 0.50 if got else 0.0,
                    0.7 * window(t, SWAL - 0.12, SWAL + 0.18, 0.1, 0.1))
        gulp = prog(t, SWAL + 0.05, SWAL + 0.70) if SWAL + 0.05 < t < SWAL + 0.70 else None
        ba = ease(prog(t, SWAL + 0.58, SWAL + 0.9))

        def hold(cc):
            frog(cc, -22, 3, basil.IN_HAZEL * 1.7, t, ang=1.05 + 0.12 * math.sin(t * 14), leap=0.45)     # held across his middle

        def belly(cc):
            cc.arc(hazel.STOMACH[0], hazel.STOMACH[1], 3.2, 0, TAU)
            cc.set_source_rgba(*fig.SKIN.light[:3], 1)
            cc.fill_preserve()
            cc.set_source_rgba(*PINK_LINE, 1)
            cc.set_line_width(1.2)
            cc.stroke()

        def birds(cc):
            hazel.draw(cc, st, x, bg.POND_BED, HS, coil=coil, strike=strike, step=t * 3.2 if walk < 1 else None,
                       mouth=mouth, gulp=gulp, hold=hold if got else None, phase=t, blink=blinking(t, 0.9, 3.4) and not got,
                       look=(0.5, 0.6) if t > A0 - 0.3 and t < SWAL else (0.0, 0.0), belly=belly, belly_alpha=ba)

        def front(cc):
            pad(cc, t)
            if t <= HIT + 0.04:
                hop = 5 * abs(math.sin(t * 3.1)) * window(t, A0, HIT - 0.4, 0.3, 0.2)
                frog(cc, FROG[0], FROG[1] - hop, basil.IN_HAZEL * HS, t, leap=0.15 * math.sin(t * 3.1) ** 2)
            splash(cc, t, HIT, FROG[0], bg.POND_WATER, 0.85)
        pond_scene(c, t, cam, birds, front)
        hx_, hy_ = cam.screen(*hazel.head_world(x, bg.POND_BED, HS, coil, strike, t, (0, -26)))
        tag(c, "Hazel", hx_, hy_, window(t, q["hazel"].word("Hazel") - 0.2, A0 + 0.1, 0.25, 0.25), sub="a heron")
        fx_, fy_ = cam.screen(*FROG)
        tag(c, "Basil, to scale", fx_, fy_ - 20, window(t, q["hazel"].word("Hazel") + 0.25, A0 + 0.7, 0.25, 0.2), size=36)
        LX, LY, LR = L_E
        la = window(t, A0 + 0.85, q["strike"].start + 0.05, 0.4, 0.3)

        def inner(cc):                                       # his back legs get in each other's way
            cc.save()
            cc.translate(LX, LY + 70)
            cc.scale(0.8, 0.8)
            cc.translate(-540, -bg.BANK_GROUND)
            paint(cc, bg.pond_bank())
            cc.restore()
            ellipse(cc, LX, LY + 96, 190, 34)
            cc.set_source_rgba(*hexc("#3f7f62"))
            cc.fill()
            ellipse(cc, LX - 6, LY + 90, 176, 27)
            cc.set_source_rgba(*hexc("#6aa97a"))
            cc.fill()
            tr = abs(math.sin(t * 3.1))
            frog(cc, LX + 24 + 4 * math.sin(t * 3.1), LY + 84 - 18 * tr, 0.84, t, leap=0.24 * tr, ang=0.10 * math.sin(t * 3.1),
                 happy=-0.7, look=(-0.8, -0.5), phase=t * 4)
        lens_on(c, t, L_E, (fx_, fy_ - 14), inner, la)
        label(c, "in wild ponds, fewer of these frogs survived", CX, TOP_LABEL_Y,
              window(t, q["easier"].word("extra"), q["strike"].start + 0.1, 0.3, 0.3), size=36)

        LX2, LY2, LR2 = L_B
        lb = window(t, HOME - 0.05, Z1 + 0.3, 0.35, 0.01)
        hatch = prog(t, q["eggs"].word("There") + 0.05, GROW - 0.05)
        OPEN = (q["eggs"].word("There") + GROW) / 2                        # hatch = 0.5: the coat opens
        gk = ease(prog(t, GROW - 0.1, q["eggs"].word("up") + 0.55))

        def inner2(cc):
            cc.set_source_rgba(*hexc("#f3b3ac"))
            cc.paint()
            rr = rng(19)
            for _ in range(26):                              # soft folds of the gut wall
                a, d = rr.uniform(0, TAU), rr.uniform(0.3, 1) * LR2
                ellipse(cc, LX2 + math.cos(a) * d, LY2 + math.sin(a) * d, rr.uniform(22, 50), rr.uniform(8, 16), a + 1.5)
                cc.set_source_rgba(*hexc("#d98a8c")[:3], 0.22)
                cc.fill()
            if hatch < 0.5:
                hop = 12 * abs(math.sin((t - HOME) * 6)) * window(t, HOME + 0.2, HOME + 1.1, 0.1, 0.3)
                fig.draw_cyst(cc, st, LX2, LY2 - hop, 100 * (1 - 0.25 * hatch), t, blink=blinking(t, 1.2, 2.9))
            else:
                fig.draw(cc, st, LX2 + 4 * math.sin(t * 1.3), LY2 - 14 + 4 * math.sin(t), lerp(1.55, 2.45, gk),
                         ang=-math.pi / 2 + 0.06 * math.sin(t * 1.5), tail=0.0, grown=ease(prog(t, EGGS - 0.9, EGGS)),
                         phase=t, blink=blinking(t, 1.2, 2.9), happy=0.9)
            fig.draw_coat_halves(cc, LX2, LY2, 87, prog(t, OPEN, OPEN + 0.7) if t >= OPEN else 1)
            for i in range(9):                               # her eggs, coming from her lower end
                k = back_out(prog(t, EGGS - 0.12 + i * 0.07, EGGS + 0.28 + i * 0.07))
                if k > 0:
                    r = rng(70 + i)
                    dx = (-1 if i % 2 else 1) * r.uniform(62, 122)
                    gone = ease(prog(t, EGGS - 0.12 + i * 0.05, EGGS + 0.40 + i * 0.05))
                    fig.draw_egg(cc, st, LX2 + dx * gone, lerp(LY2 + 62, LY2 + 34 + r.uniform(-30, 78), gone), 1.05 * min(1.0, k),
                                 ang=r.uniform(-0.8, 0.8))
        lens_on(c, t, L_B, cam.screen(*hazel.to_world(x, bg.POND_BED, HS, *hazel.STOMACH)), inner2, lb)
        sparkles(c, LX2, LY2, t, HOME + 0.2, r=225, r0=0.8)

    tl.add(s_hazel, Z0 - 0.2, Z1 + 0.2, transition="cut")

    # ------------------------------------------------------------------ the eggs go back
    D0, D1 = q["drop"].start, q["hatch"].start
    DRP = q["drop"].word("back")
    DX = 500
    REAR = (DX - 104 * HS, bg.POND_BED - 292 * HS)           # under the base of her tail
    cam_d = keyed_cam([(D0 - 0.2, 1.42, 462, 1100), (DRP, 1.50, 478, 1170), (D1 + 0.3, 1.50, 478, 1200)])

    def s_drop(c, t, ctx):
        cam = cam_d(t)
        lift = math.sin(math.pi * prog(t, DRP - 1.0, DRP - 0.3))

        def drop(cc):
            dropping(cc, t, DRP, REAR[0], REAR[1], bg.POND_WATER, bg.POND_BED)

        def birds(cc):
            if t < DRP:                                      # behind her tail feathers while it falls
                drop(cc)
            cc.save()
            cc.translate(DX, bg.POND_BED - 290 * HS)
            cc.rotate(0.035 * lift)
            cc.translate(-DX, -(bg.POND_BED - 290 * HS))
            hazel.draw(cc, st, DX, bg.POND_BED, HS, coil=0.35, phase=t, blink=blinking(t, 0.9, 3.4))
            cc.restore()
        pond_scene(c, t, cam, birds, lambda cc: drop(cc) if t >= DRP else None)

    tl.add(s_drop, D0 - 0.2, D1 + 0.3, transition="cut")

    # ================================================================== U. they hatch; a new tadpole
    Y0, Y1 = D1, q["end"].end + 0.5
    HAT, LOOKS, N_ = q["hatch"].word("hatch"), q["hatch"].word("look"), q["end"].start
    FOOT = (SNAIL[0] + 84, SNAIL[1] - 12)                    # they go for the back of its foot, not its face
    L_Y = (540, 850, 222)
    cam_y = keyed_cam([(Y0 - 0.2, 1.0, 540, 1130), (N_ + 0.2, 1.0, 540, 1130), (q["end"].word("tadpole"), 1.42, 540, 935),
                       (Y1 + 0.3, 1.55, 530, 925)])

    def s_hatch(c, t, ctx):
        cam = cam_y(t)
        seek = ease(prog(t, LOOKS - 0.1, N_ + 0.5))
        px, py = drift(t, 365, 1300, 8, 8, 0.9)
        px, py = arc3((px, py), OVER, FOOT, seek)
        k = ease(prog(t, N_ - 0.2, q["end"].word("tadpole") + 0.1))
        bx, by = drift(t, lerp(-330, 640, k), 900, 7, 8, 0.8)
        grow = ease(prog(t, q["end"].word("starting") - 0.1, q["end"].end + 0.35))

        def actors(cc):
            stone(cc, st, SNAIL[0] + 10, SNAIL[1] - 4, 270, 330)
            young(cc, True)                                  # they slip in behind the shell
            snail(cc, t)
            young(cc, False)
            if bx > -300:
                tadpole(cc, bx, by, 1.8, t, legs=lerp(0.0, 0.32, grow), happy=0.9, ang=0.03 * math.sin(t))

        def young(cc, hidden):
            r = rng(44)
            for i in range(16):                              # the other eggs and young: amber specks, then pale ones
                gx, gy = 365 + r.uniform(-220, 190), 1300 + r.uniform(-80, 150)
                kk = ease(prog(t, LOOKS + 0.1 * (i % 8), N_ + 1.1 + 0.1 * (i % 8)))
                gx, gy = arc3((gx, gy), OVER, FOOT, kk)
                if (kk > 0.54) != hidden:
                    continue
                pale = prog(t, HAT - 0.2 + 0.07 * i, HAT + 0.2 + 0.07 * i)
                cc.arc(gx + 5 * math.sin(t * 1.5 + i), gy + 4 * math.sin(t * 1.8 + i), 2.6, 0, TAU)
                cc.set_source_rgba(*mix(fig.EGG.base, fig.SKIN.light, pale)[:3], 0.95 * (1 - prog(kk, 0.92, 1.0)))
                cc.fill()
        under_scene(c, t, cam, actors)
        LX, LY, LR = L_Y
        la = window(t, Y0, N_ + 0.1, 0.4, 0.4)
        crack = back_out(prog(t, HAT - 0.12, HAT + 0.25))
        out = ease(prog(t, HAT + 0.02, HAT + 0.75))

        def inner(cc):
            cc.set_source_rgba(*hexc("#8fcfc9"))
            cc.paint()
            bg.motes(cc, t, n=26, y0=LY - LR, y1=LY + LR, seed=7, a=0.7)
            shiver = 0.05 * math.sin(t * 22) * window(t, HAT - 0.6, HAT, 0.3, 0.05)
            egg = dict(ang=shiver - 0.12 * out, crack=max(0.0, crack))
            opened = egg["crack"] > 0.02
            fig.draw_egg(cc, st, LX - 62 * out - 10, LY + 30 * out, 6.4, part="back" if opened else "all", **egg)
            if out > 0:
                turn = 0.35 * math.sin((t - LOOKS) * 4.5) * window(t, LOOKS - 0.1, N_, 0.3, 0.3)    # looking about
                fig.draw_hatchling(cc, st, LX - 10 + 98 * out, LY - 36 * out ** 2 + 8 * out * (1 - out) + 5 * out * math.sin(t * 2.4), 2.3 * lerp(0.62, 1.0, out),
                                   ang=turn, phase=t, blink=blinking(t, 0.5, 2.6))
            if opened:
                fig.draw_egg(cc, st, LX - 62 * out - 10, LY + 30 * out, 6.4, part="front", **egg)
        lens_on(c, t, L_Y, cam.screen(px, py), inner, la)
        sparkles(c, LX, LY, t, HAT, r=255, r0=0.8)
        label(c, "after two to three weeks in the water", CX, TOP_LABEL_Y, window(t, Y0 + 0.1, LOOKS + 0.5, 0.3, 0.3), size=36)

    tl.add(s_hatch, Y0 - 0.2, Y1 + 0.3, transition="cut")

    # ================================================================== end card
    def s_end(c, t, ctx):
        from engine import text as tx
        t0 = Y1
        c.save()
        c.translate(0, ctx.get("lift", 170))
        paint(c, bg.parchment())
        ta = ease(prog(t, t0, t0 + 0.4))
        fig.draw(c, st, CX + 8 * math.sin(t * 1.2), 495 + 8 * math.sin(t * 1.7), 2.15, ang=-math.pi / 2 + 0.07 * math.sin(t * 1.4),
                 tail=0.85, phase=t, blink=blinking(t, 1.2, 2.9), happy=0.9)
        sub = hexc("#8a5a3a")
        tx.center(c, "Ribeiroia ondatrae", CX, 850, 62, INK, alpha=ta, italic=True)
        tx.center(c, "a parasitic flatworm", CX, 908, 38, sub, alpha=ta * 0.9, italic=True)
        tx.center(c, "young in snails and tadpoles, grown up in herons", CX, 970, 34, sub, alpha=ta * 0.9, italic=True)
        brand_plate(c, CX, 1160, ease(prog(t, t0 + 0.2, t0 + 0.7)))
        c.restore()

    tl.add(s_end, Y1, DUR + 0.1, transition="cut")

    # ================================================================== audio
    moods = [(0.0, "curious"), (q["basil"].start, "cozy"), (q["fig"].start, "playful"), (q["burrow"].start, "mystery"),
             (q["rest"].start, "quiet"), (q["wrong"].start, "mystery"), (q["extra"].start, "curious"),
             (q["jump"].start, "playful"), (q["good"].start, "quiet"), (q["needs"].start, "mystery"),
             (q["hazel"].start, "wonder"), (q["easier"].start, "mystery"), (q["strike"].word("and"), "wonder"),
             (q["eggs"].start, "cozy"), (q["hatch"].start, "curious"), (q["end"].start, "finale")]
    make_audio = episode_audio(DUR, Q, SCRIPT, SFX, track, moods)

    return tl, ctx, make_audio, Q


LOOK = ["teaser", "six_legs", "worms", "basil", "fig", "snail", "needs", "burrow", "others", "rest", "wrong", "mystery",
        "missing", "two_extra", "jump", "swim", "good_for_fig", "big_feet", "hazel", "easier", "strike", "caught",
        "new_home", "grown_eggs", "droppings", "hatch", "new_tadpole", "end"]


def look_times(Q):
    q = Q
    return dict(zip(LOOK, [
        0.0, q["hook"].end + 0.15, q["did"].end + 0.4, q["basil"].word("tadpole") + 0.5, q["fig"].end,
        q["snail"].word("left") + 0.7, q["snail"].word("tadpole") + 0.45, q["burrow"].word("beside"),
        q["others"].word("others") + 0.15, q["rest"].end + 0.1, q["wrong"].end + 0.2, q["mystery"].end,
        q["extra"].word("leg"), q["extra"].end + 0.4, q["jump"].word("jump") + 0.28, q["jump"].word("slowly"),
        q["good"].word("good") + 0.5, q["needs"].end, q["hazel"].end + 0.2, q["easier"].word("easier") + 0.3,
        q["strike"].word("strikes") + 0.1, q["strike"].word("and") - 0.05, q["strike"].end + 0.2,
        q["eggs"].end + 0.1, q["drop"].word("back") + 0.5, q["hatch"].word("look") + 0.1, q["end"].end,
        q["end"].end + 3.0]))


def key_times(Q):
    return list(look_times(Q).values())


def main():
    """`python -m episodes.<pkg>.episode stills|look|render|captions|check` — same as `python -m engine.ep <cmd> <ep>`."""
    from engine.ep import episode_main
    episode_main(__file__)


if __name__ == "__main__":
    main()
