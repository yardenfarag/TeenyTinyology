"""Episode 010 — Pepper, Tilly and Lychee: a tapeworm turns a brine shrimp red and waits for a flamingo.

Settings, one keyed camera per visit (judge lessons: "one setting, one camera"):
  B  open water of the salt lake, magnified ~54 px per mm (bg.brine): Pepper's world. True sizes: Pepper is 1 cm
     (~540 px), the young worm inside her half a millimetre (~26 px), a worm egg a speck: both are shown through
     the magnifying glass (kit.lens)
  L  the lake at flamingo scale (bg.salt_lake, cut open at the water line): Lychee is ~800 px tall, so Pepper
     is a 6 px dot there (drawn as one, with a tag)
  H  the shallows at ~4.5 px per mm (bg.shallows): Lychee's head upside down at work, Pepper ~45 px
  P  one parchment card: where the pink comes from
Composition is centred on x 540 (owner, e008). Scientific names on the end card only.
Run:
    .venv/Scripts/python -m engine.ep look e010
    .venv/Scripts/python -m engine.ep render e010
"""
import math
import os

import cairo

from characters import lychee, pepper, tilly
from engine import backgrounds as bg
from engine import style as styles
from engine.core import TAU, Palette, back_out, clamp, ease, ellipse, hexc, lerp, mix, prog, rng, window
from engine.scene import Timeline, label, sparkles, tag
from engine.voice import narrate
from engine.kit import blinking, brand_plate, card, drift, episode_audio, float_in, keyed_cam, lens, paint
from episodes.e010_flamingo_tapeworm.script import SCRIPT, SFX

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = "010-the-shrimp-that-turned-red"
INK = hexc("#3a2a1a")
NAVY = (0.12, 0.16, 0.23)
CX = 540                       # the frame's centre line
TOP_LABEL_Y = 560              # scene coords (screen + 170): below the badge, above the action
BED = bg.LAKE_BED              # where the flamingos stand (world)
LS = 1.25                      # Lychee's scale in the lake (~800 px tall: 0.6 px per mm)
PS = 1.6                       # Pepper's scale in the brine close-ups (~540 px long: 54 px per mm)
PW = (540, 1130)               # Pepper's place in the brine close-ups (world)
HK = 9.0                       # head close-up: px per body unit (4.5 px per mm)
HANG = 2.42                    # the head's angle while he feeds: upside down, the bill's bent end level with the bed
ALGA = Palette("#7fb85a", "#b6dc8c", "#5a8f3c", "#3a5f24")
GREEN = (0.36, 0.6, 0.28)
AMBER = (0.79, 0.56, 0.29)
ORANGE = pepper.DROP[:3]
GUT_PINK = hexc("#f6c3b8")


# Other brine shrimp further off in Pepper's water: (x, y, scale, alpha, faces left), world coords
MATES = [(880, 640, 0.6, 0.5, True), (130, 900, 0.7, 0.55, False), (190, 1770, 0.8, 0.6, False),
         (900, 1710, 0.55, 0.45, True)]


# ====================================================================== small props
def thread(c, x0, y0, x1, y1, a):
    """The dashed thread from a tiny thing to the magnifying glass that shows it."""
    if a <= 0:
        return
    c.save()
    c.move_to(x0, y0)
    c.line_to(x1, y1)
    c.set_source_rgba(*NAVY, 0.55 * a)
    c.set_line_width(3)
    c.set_dash([8, 8])
    c.stroke()
    c.set_dash([])
    c.arc(x0, y0, 11, 0, TAU)
    c.set_source_rgba(*NAVY, 0.7 * a)
    c.set_line_width(3)
    c.stroke()
    c.restore()


def lens_on(c, t, L, target, inner, a):
    """The magnifying glass at L = (x, y, r) in scene coords, tied by a thread to the thing it shows."""
    if a <= 0:
        return
    LX, LY, LR = L
    dx, dy = target[0] - LX, target[1] - LY
    d = math.hypot(dx, dy)
    if d > LR + 16:
        thread(c, target[0], target[1], LX + dx / d * LR, LY + dy / d * LR, a)
    lens(c, LX, LY, LR, inner, a, t)


def inside_bg(cc, x, y, r, red, t):
    """What the glass shows around the worm inside Pepper: her clear body, or (red) orange drops of fat."""
    cc.set_source_rgba(*mix(hexc("#d9eee6"), hexc("#f39a80"), red)[:3], 1)
    cc.paint()
    rr = rng(77)
    for i in range(22):
        a, d, rad = rr.uniform(0, TAU), rr.uniform(0.3, 1.0), rr.uniform(9, 20)
        if i / 22 >= red:
            continue
        px = x + math.cos(a) * d * r + 5 * math.sin(t * 0.8 + i)
        py = y + math.sin(a) * d * r * 0.95 + 4 * math.sin(t * 0.7 + i * 2)
        ellipse(cc, px, py, rad, rad, 0)
        cc.set_source_rgba(*ORANGE, 0.82)
        cc.fill()
        ellipse(cc, px - rad * 0.3, py - rad * 0.35, rad * 0.3, rad * 0.22, -0.4)
        cc.set_source_rgba(1, 1, 1, 0.6)
        cc.fill()


def feeding(c, t, px, py, s, a=1.0, n=22):
    """Tiny green algae carried along by the current Pepper's legs make: down between the legs, then forward
    along her belly to the mouth (she filters them out of the water)."""
    k0 = s / 1.3
    mx, my = pepper.to_world(px, py, s, 0.0, *pepper.MOUTH)
    for i in range(n):
        r = rng(40 + i)
        k = (t * 0.33 + i / n) % 1.0
        sx, sy = px + r.uniform(-280, 400) * k0, py - r.uniform(170, 360) * k0
        bx, by = px + r.uniform(-50, 80) * k0, py - r.uniform(55, 85) * k0
        if k < 0.6:
            u = ease(k / 0.6)
            x, y = lerp(sx, bx, u), lerp(sy, by, u)
        else:
            u = ease((k - 0.6) / 0.4)
            x, y = lerp(bx, mx, u), lerp(by, my, u)
        c.arc(x, y, r.uniform(2.4, 4.0), 0, TAU)
        c.set_source_rgba(*GREEN, 0.85 * a * math.sin(k * math.pi) ** 0.6)
        c.fill()


def egg_speck(c, x, y, a=1.0, r=4.5):
    """A worm egg at this magnification: an amber speck (the glass shows what it really looks like)."""
    if a <= 0:
        return
    c.arc(x, y, r, 0, TAU)
    c.set_source_rgba(*AMBER, a)
    c.fill()
    c.arc(x - r * 0.3, y - r * 0.3, r * 0.35, 0, TAU)
    c.set_source_rgba(1, 0.95, 0.8, 0.8 * a)
    c.fill()


def far_leg(c, st, x, a):
    """A flamingo's leg at this magnification, a little way behind her: a pink column more than half as wide as she
    is long."""
    if a <= 0:
        return
    c.push_group()
    c.save()
    c.translate(x, 1100)
    c.rotate(0.05)
    st.part(c, lambda cc: cc.rectangle(-165, -1500, 330, 3000), lychee.LEG, 0, 0, 330, seed=640)
    g = cairo.LinearGradient(-165, 0, 165, 0)                # round, not flat: darker toward both edges
    for u, al in ((0.0, 0.34), (0.3, 0.0), (0.62, 0.0), (1.0, 0.42)):
        g.add_color_stop_rgba(u, *lychee.LEG.dark[:3], al)
    c.rectangle(-165, -1500, 330, 3000)
    c.set_source(g)
    c.fill()
    for i in range(17):                                      # the scales on a bird's leg
        y = -1440 + i * 175
        st.line(c, [(-160, y), (-60, y + 26), (60, y + 26), (160, y)], 3.0, lychee.LEG.line, 0.3)
    c.restore()
    c.pop_group_to_source()
    c.paint_with_alpha(a)


def lake_shrimp(c, t, red_xy=None, n=18, x0=420, x1=1040):
    """Brine shrimp at flamingo scale: pale 6 px flecks in the water, and (red_xy) one red one."""
    r = rng(21)
    for i in range(n):
        x = r.uniform(x0, x1) + 10 * math.sin(t * 0.6 + i)
        y = r.uniform(bg.LAKE_WATER + 40, BED - 20) + 5 * math.sin(t * 0.8 + i * 2)
        ellipse(c, x, y, 3.4, 1.6, 0.2 * math.sin(t + i))
        c.set_source_rgba(0.96, 1.0, 0.98, 0.6)
        c.fill()
    if red_xy:
        ellipse(c, red_xy[0], red_xy[1], 4.2, 2.0, 0.2 * math.sin(t))
        c.set_source_rgba(0.88, 0.28, 0.2, 1)
        c.fill()


def dropping(c, t, hit, x, y0):
    """A flamingo dropping falls from (x, y0) and lands in the lake at time `hit`; the worm eggs it carries spread
    out under water as a faint amber haze (far too small to see one by one at this scale)."""
    k = prog(t, hit - 0.42, hit)
    if 0 < k < 1:                                            # a loose, runny splat: never one neat oval (reads as an egg)
        y = lerp(y0, bg.LAKE_WATER, k * k)
        for dx, dy, rx, ry, col in ((0, 0, 7, 10, "#f2eee0"), (5, -17, 4, 11, "#e9e4d2"), (-5, 13, 4, 6, "#8d8452"),
                                    (3, -36, 2.6, 8, "#f2eee0"), (-3, -7, 3, 5, "#7c7446"), (-7, -27, 2.2, 4, "#8d8452")):
            ellipse(c, x + dx, y + dy * (0.6 + k), rx, ry, 0.12 * dx / 5)
            c.set_source_rgba(*hexc(col)[:3], 0.95)
            c.fill()
    if t < hit:
        return
    s = t - hit
    for j in range(2):                                       # rings on the surface
        kk = prog(s, j * 0.15, 0.7 + j * 0.15)
        if 0 < kk < 1:
            ellipse(c, x, bg.LAKE_WATER, 14 + 70 * kk, 3 + 9 * kk, 0)
            c.set_source_rgba(1, 1, 1, 0.9 * (1 - kk))
            c.set_line_width(3)
            c.stroke()
    kk = prog(s, 0, 0.45)
    if 0 < kk < 1:                                           # a few drops jump up
        for j in range(5):
            a = -math.pi * (0.2 + 0.6 * j / 4)
            c.arc(x + math.cos(a) * 60 * kk, bg.LAKE_WATER + math.sin(a) * 60 * kk + 90 * kk * kk, 4.5 * (1 - kk), 0, TAU)
            c.set_source_rgba(1, 1, 1, 0.9)
            c.fill()
    cl = 1 - prog(s, 0.0, 1.6)
    if cl > 0:                                               # the dropping itself, dissolving
        ellipse(c, x, bg.LAKE_WATER + 20 + 22 * s, 20 + 30 * s, 11 + 14 * s, 0)
        c.set_source_rgba(0.98, 0.97, 0.9, 0.5 * cl)
        c.fill()
    r = rng(5)
    grow = ease(prog(s, 0.0, 2.4))
    for i in range(50):                                      # the eggs: an amber haze, sinking and spreading
        a, d = r.uniform(0, TAU), r.uniform(0.12, 1.0)
        px = x + math.cos(a) * d * 170 * grow + 6 * math.sin(t * 0.9 + i)
        py = min(BED - 8, bg.LAKE_WATER + 18 + abs(math.sin(a)) * d * 130 * grow + 14 * s)
        c.arc(px, py, 2.1, 0, TAU)
        c.set_source_rgba(*AMBER, 0.8 * min(1.0, s * 3))
        c.fill()


def algae_clump(c, st, x, y, t, k=1.0, a=1.0):
    """A few round green algae cells (far larger than life: a picture of "his food" for the card)."""
    for i, (dx, dy, r) in enumerate(((0, 0, 26), (44, 14, 20), (-36, 18, 19), (16, -32, 17), (-22, -26, 14))):
        st.part(c, lambda cc, dx=dx, dy=dy, r=r: ellipse(cc, x + dx * k, y + dy * k + 2 * math.sin(t + i), r * k, r * k, 0),
                ALGA, x + dx * k, y + dy * k, r * k, seed=620 + i, alpha=a)


def pigment_dot(c, x, y, r, a):
    if a <= 0:
        return
    c.arc(x, y, r, 0, TAU)
    c.set_source_rgba(*ORANGE, a)
    c.fill_preserve()
    c.set_source_rgba(0.6, 0.3, 0.05, 0.6 * a)
    c.set_line_width(1.5)
    c.stroke()
    c.arc(x - r * 0.3, y - r * 0.35, r * 0.3, 0, TAU)
    c.set_source_rgba(1, 1, 1, 0.7 * a)
    c.fill()


def at_len(poly, d):
    """Point at arc length d along a polyline."""
    for p, q in zip(poly, poly[1:]):
        seg = math.dist(p, q)
        if d <= seg or q is poly[-1]:
            u = clamp(d / seg) if seg else 0.0
            return lerp(p[0], q[0], u), lerp(p[1], q[1], u)
        d -= seg
    return poly[-1]


# ====================================================================== the episode
def build(style_name):
    st = styles.get(style_name)
    TEASER = 0.9
    track, Q, caps, end = narrate(SCRIPT, os.path.join(HERE, "voice_cache"), t0=TEASER + 0.15)
    DUR = end + 4.9                      # end card fully readable >= 4 s
    tl = Timeline(DUR, captions=caps)
    ctx = {"style": st, "vignette": bg.vignette(), "watermark": True, "fade_in": 0.0}
    q = Q

    def pep(c, x, y, s, t, flip=False, **kw):
        """A brine shrimp; flip=True faces her left (set for a whole shot, never animated)."""
        kw.setdefault("blink", blinking(t, 0.3, 3.2))
        kw.setdefault("phase", t * 1.4)
        if flip:
            c.save()
            c.translate(x, y)
            c.scale(-1, 1)
            pepper.draw(c, st, 0, 0, s, **kw)
            c.restore()
        else:
            pepper.draw(c, st, x, y, s, **kw)

    def lych(c, x, t, flip=False, s=LS, y=BED, **kw):
        kw.setdefault("blink", blinking(t, 0.9, 3.4))
        kw.setdefault("phase", t)
        if flip:
            c.save()
            c.translate(x, y)
            c.scale(-1, 1)
            lychee.draw(c, st, 0, 0, s, **kw)
            c.restore()
        else:
            lychee.draw(c, st, x, y, s, **kw)

    # ================================================================== B. the brine: Pepper's world
    def mates(c, t, a=1.0, away=0.0):
        """Other brine shrimp further off: always clear, each with eggs in her pouch."""
        for i, (x, y, s, al, flip) in enumerate(MATES):
            out = 1 if x > 540 else -1
            xx = x + 34 * math.sin(t * 0.35 + i * 2) + out * 760 * away
            yy = y + 22 * math.sin(t * 0.42 + i)
            if a * al > 0.02 and -300 < xx < 1380:
                pep(c, xx, yy, s, t, flip=flip, phase=t * 1.4 + i * 1.7, eggs=0.7, alpha=a * al,
                    blink=blinking(t, i * 0.7, 3.6))

    def brine_scene(c, t, cam, actors):
        c.save()
        cam.apply(c)
        paint(c, bg.brine())
        bg.motes(c, t, n=36, y0=150, y1=2050, seed=3, col=GREEN, a=0.6)
        actors(c)
        c.restore()

    L_B = (540, 800, 185)                 # the lens in the brine shots (scene coords): above Pepper, under the label

    def ppos(t):
        return drift(t, PW[0], PW[1], 12, 9, 0.6)

    # ------------------------------------------------------------------ hook: the red shrimp, and why
    H1 = q["wait"].word("waiting") - 0.05          # "And the worm is" stays on the worm; the cut lands on "waiting"
    BEC = q["hook"].word("because") - 0.1
    cam_h = keyed_cam([(0.0, 1.25, 540, 1222), (BEC - 0.5, 1.25, 540, 1222), (BEC + 0.15, 1.0, 540, 1030),
                       (H1, 1.04, 540, 1034)])

    def s_hook(c, t, ctx):
        cam = cam_h(t)
        px, py = ppos(t)

        def actors(cc):
            mates(cc, t)
            pep(cc, px, py, PS, t, red=1.0, happy=0.5,
                inside=lambda ic: tilly.draw_young(ic, st, *pepper.INSIDE, tilly.IN_PEPPER, phase=t))
        brine_scene(c, t, cam, actors)
        LX, LY, LR = L_B
        la = ease(prog(t, BEC, BEC + 0.45))

        def inner(cc):
            inside_bg(cc, LX, LY, LR, 1.0, t)
            tilly.draw_young(cc, st, LX, LY + 22, 2.7, phase=t, blink=blinking(t, 1.2, 2.9), happy=0.7)
        lens_on(c, t, L_B, cam.screen(*pepper.to_world(px, py, PS, 0.0, *pepper.INSIDE)), inner, la)
        label(c, "A worm turned this shrimp red", CX, 520, 1 - ease(prog(t, 1.0, 1.3)), size=50)   # the thumbnail
        label(c, "brine shrimp are normally see-through", CX, 520, window(t, 1.45, H1 + 0.3, 0.3, 0.01), size=36)

    tl.add(s_hook, 0.0, H1, trans_dur=0.3)

    # ================================================================== L. the lake at flamingo scale
    def lake_scene(c, t, cam, birds, front=None):
        c.save()
        cam.apply(c)
        paint(c, bg.salt_lake())
        bg.lake_glints(c, t)
        birds(c)
        bg.lake_water(c, t)
        if front:
            front(c)
        c.restore()

    # ------------------------------------------------------------------ wait: a flamingo wades in
    W1 = q["pepper"].start
    cam_w = keyed_cam([(H1, 1.0, 540, 1130), (W1 + 0.3, 1.1, 560, 1150)])
    DOT_W = (718, 1402)

    def s_wait(c, t, ctx):
        cam = cam_w(t)
        k = prog(t, H1 - 0.6, W1 - 0.4)
        x = lerp(230, 500, k)

        def birds(cc):
            lych(cc, x, t, step=t * 3.0 if k < 1 else None, look=(0.6, 0.7))
        lake_scene(c, t, cam, birds, front=lambda cc: lake_shrimp(cc, t, DOT_W))
        tx_, ty_ = cam.screen(*DOT_W)
        tag(c, "the shrimp, to scale", tx_, ty_ - 12, window(t, H1 + 0.25, W1 + 0.3, 0.25, 0.2), size=36)

    tl.add(s_wait, H1, W1 + 0.3, transition="cut")

    # ------------------------------------------------------------------ meet Pepper (B)
    M0, M1 = q["pepper"].start, q["lake"].start
    cam_m = keyed_cam([(M0 - 0.2, 1.32, 560, 1190), (M1 + 0.3, 1.12, 545, 1185)])

    def s_meet(c, t, ctx):
        cam = cam_m(t)
        px, py = ppos(t)

        def actors(cc):
            mates(cc, t, a=0.8)
            pep(cc, px, py, PS, t, eggs=0.8, happy=0.6)
        brine_scene(c, t, cam, actors)
        tx_, ty_ = cam.screen(*pepper.to_world(px, py, PS, 0.0, 128, -66))
        tag(c, "Pepper", tx_, ty_, window(t, q["pepper"].word("Pepper") - 0.2, M1 + 0.3, 0.25, 0.2),
            sub="a brine shrimp")
        label(c, "about 1 cm long, swimming belly-up", CX, TOP_LABEL_Y,
              window(t, q["pepper"].word("She's") - 0.3, M1 + 0.3, 0.3, 0.2), size=36)

    tl.add(s_meet, M0 - 0.2, M1 + 0.3, transition="cut")

    # ------------------------------------------------------------------ the salty lake, with the lens on her (L)
    K0, K1 = q["lake"].start, q["eats"].start
    L_K = (540, 1065, 240)
    cam_k = keyed_cam([(K0 - 0.2, 1.0, 540, 1130), (K1 + 0.3, 1.18, 540, 1090)])

    def s_lake(c, t, ctx):
        cam = cam_k(t)
        lake_scene(c, t, cam, lambda cc: None, front=lambda cc: lake_shrimp(cc, t, n=26, x0=60))
        LX, LY, LR = L_K
        la = ease(prog(t, K0, K0 + 0.5))

        def inner(cc):
            cc.save()
            cc.translate(LX, LY)
            cc.scale(0.72, 0.72)
            cc.translate(-540, -1130)
            paint(cc, bg.brine())
            for i in range(9):                               # green algae drifting past: seen right through her
                gx = 540 + ((i * 97 + t * 34) % 620) - 310
                gy = 1130 + 40 * math.sin(i * 2.1) + 8 * math.sin(t + i)
                cc.arc(gx, gy, 9 + 3 * (i % 3), 0, TAU)
                cc.set_source_rgba(*GREEN, 0.75)
                cc.fill()
            px, py = drift(t, 540 + 70 * (prog(t, K0, K1) - 0.5), 1130, 14, 12, 0.9)
            pep(cc, px, py, 1.5, t, eggs=0.8, happy=0.6)
            cc.restore()
        lens_on(c, t, L_K, cam.screen(540, 1400), inner, la)
        label(c, "a lake saltier than the sea", CX, TOP_LABEL_Y, window(t, K0 + 0.2, K1 + 0.3, 0.3, 0.2), size=36)

    tl.add(s_lake, K0 - 0.2, K1 + 0.3, transition="cut")

    # ------------------------------------------------------------------ lunch, and the egg (B)
    E0, E1 = q["eats"].start, q["egg"].start
    SWAL = q["eats"].word("swallows") + 0.1
    cam_e = keyed_cam([(E0 - 0.2, 1.0, 540, 1030), (E1 + 0.3, 1.06, 548, 1040)])
    GUT_SPOT = (62, 5)                    # where a swallowed egg sits in her gut (Pepper's body coords)

    def s_eat(c, t, ctx):
        cam = cam_e(t)
        px, py = ppos(t)
        mx, my = pepper.to_world(px, py, PS, 0.0, *pepper.MOUTH)
        gx, gy = pepper.to_world(px, py, PS, 0.0, *GUT_SPOT)
        k = prog(t, E0 - 0.2, SWAL)
        if k < 1:                                            # the egg drifts in with the algae
            u = ease(k)
            ex = lerp(px + 470, mx, u) + 26 * math.sin(k * 7) * (1 - u)
            ey = lerp(py - 400, my, u ** 1.3)
        else:                                                # swallowed: a short way down her gut
            u = ease(prog(t, SWAL, SWAL + 0.7))
            ex, ey = lerp(mx, gx, u), lerp(my, gy, u)

        def actors(cc):
            mates(cc, t, a=0.8)
            gulp = math.sin(math.pi * prog(t, SWAL - 0.1, SWAL + 0.35))
            pep(cc, px, py, PS * (1 + 0.04 * gulp), t, eggs=0.8, happy=0.6 + 0.4 * gulp, look=(0.6, -0.5),
                phase=t * 2.0)
            feeding(cc, t, px, py, PS)
            egg_speck(cc, ex, ey, 0.6 if k >= 1 else 1.0)
        brine_scene(c, t, cam, actors)
        LX, LY, LR = L_B
        la = ease(prog(t, q["eats"].word("lunch") - 0.5, q["eats"].word("lunch")))

        def inner(cc):
            cc.set_source_rgba(*hexc("#cfe9e0"))
            cc.paint()
            tilly.draw_egg(cc, st, LX, LY, 4.4, ang=0.12 * math.sin(t * 0.9))
        lens_on(c, t, L_B, cam.screen(ex, ey), inner, la)
        label(c, "her legs sweep tiny algae to her mouth", CX, 520,
              window(t, E0 + 0.1, SWAL + 0.2, 0.3, 0.3), size=36)

    tl.add(s_eat, E0 - 0.2, E1 + 0.3, transition="cut")

    # ------------------------------------------------------------------ where the egg came from (L)
    F0, F1 = q["egg"].start, q["tilly"].start
    FDROP = q["egg"].word("droppings")
    FX = 560
    cam_f = keyed_cam([(F0 - 0.2, 1.0, 540, 1130), (FDROP + 0.3, 1.1, 470, 1180), (F1 + 0.3, 1.14, 460, 1190)])

    def s_from(c, t, ctx):
        cam = cam_f(t)
        rear = (FX - 142 * LS, BED - 316 * LS)

        def birds(cc):
            lift = math.sin(math.pi * prog(t, FDROP - 0.7, FDROP - 0.1))     # a little tail lift first
            cc.save()
            cc.translate(FX, BED - 330 * LS)
            cc.rotate(0.03 * lift)
            cc.translate(-FX, -(BED - 330 * LS))
            lych(cc, FX, t, tuck=1.0)
            cc.restore()
        lake_scene(c, t, cam, birds, front=lambda cc: (lake_shrimp(cc, t, n=22, x0=60, x1=1040),
                                                       dropping(cc, t, FDROP, rear[0], rear[1])))
        label(c, "a grown worm lives in the flamingo's gut", CX, 500,
              window(t, F0 + 0.2, F1 + 0.3, 0.3, 0.2), size=36)

    tl.add(s_from, F0 - 0.2, F1 + 0.3, transition="cut")

    # ------------------------------------------------------------------ Tilly moves in; Pepper turns red (B)
    I0, I1 = q["tilly"].start, q["grow"].start
    HATCH, SETT = q["settle"].word("hatches"), q["settle"].word("settles")
    AND_, CHG = q["settle"].word("and"), q["settle"].word("change")
    DROPS, RED = q["red"].word("drops"), q["red"].word("red")
    STOP, BUT = q["stops"].word("stops"), q["stops"].word("but")
    A0, NOW = q["alive"].start, q["alive"].word("now")
    cam_i = keyed_cam([(I0 - 0.2, 1.0, 540, 1030), (AND_, 1.0, 540, 1030), (q["red"].start + 0.5, 1.3, 528, 1205),
                       (STOP + 0.2, 1.3, 520, 1205), (BUT + 0.5, 1.12, 540, 1200), (A0 - 0.3, 1.12, 540, 1200),
                       (A0 + 0.4, 1.0, 540, 1030), (I1 + 0.3, 1.03, 540, 1034)])

    def red_at(t):
        return 0.3 * ease(prog(t, CHG - 0.3, q["red"].start + 0.3)) + 0.7 * ease(prog(t, DROPS - 0.6, RED + 0.3))

    def s_inside(c, t, ctx):
        cam = cam_i(t)
        px, py = ppos(t)
        red = red_at(t)
        eggs = 0.8 * (1 - ease(prog(t, STOP - 0.2, STOP + 0.9)))
        mv = ease(prog(t, HATCH + 0.3, SETT + 0.9))                     # the hatchling leaves the gut for the body
        wx_, wy_ = lerp(GUT_SPOT[0], pepper.INSIDE[0], mv), lerp(GUT_SPOT[1], pepper.INSIDE[1], mv)
        young = ease(prog(t, SETT + 0.2, SETT + 0.9))

        def tiny(ic):
            if young < 1:
                ic.arc(wx_, wy_, 2.6, 0, TAU)
                ic.set_source_rgba(*(AMBER if t < HATCH else hexc("#ffe06a")[:3]), 1 - young)
                ic.fill()
            if young > 0:
                tilly.draw_young(ic, st, wx_, wy_, tilly.IN_PEPPER, phase=t, alpha=young)

        def actors(cc):
            step = ease(prog(t, NOW - 0.35, NOW + 0.45))                # a leg steps into the water behind her
            far_leg(cc, st, lerp(-260, 205, step) + 5 * math.sin(t * 1.1), 0.62 * min(1.0, step * 3))
            for side in (30, 385):                                       # air dragged down with the foot
                bg.bubbles(cc, t, side, 1500, n=14, seed=side, spread=60, speed=420, life=1.5, t0=NOW - 0.2)
            mates(cc, t, a=0.8, away=ease(prog(t, BUT - 0.3, A0 + 0.3)))
            glow = math.sin(math.pi * prog(t, RED - 0.2, RED + 0.7))
            pep(cc, px, py, PS * (1 + 0.03 * glow), t, red=red, eggs=eggs, happy=0.5, inside=tiny,
                look=(0.0, -0.9) if t > NOW - 0.1 else (0.0, 0.0))
        brine_scene(c, t, cam, actors)
        target = cam.screen(*pepper.to_world(px, py, PS, 0.0, wx_, wy_))
        LX, LY, LR = L_B
        la1 = window(t, I0 + 0.05, AND_ + 0.1, 0.4, 0.4)
        la2 = window(t, A0, I1 + 0.3, 0.45, 0.01)

        def inner1(cc):
            inside_bg(cc, LX, LY, LR, 0.0, t)
            crack = ease(prog(t, HATCH - 0.1, HATCH + 0.35))
            ea = 1 - ease(prog(t, HATCH + 0.35, HATCH + 0.9))
            if ea > 0:
                tilly.draw_egg(cc, st, LX, LY, 4.4, ang=0.1 * math.sin(t), crack=crack, alpha=ea, baby=t < HATCH)
            la_ = ease(prog(t, HATCH - 0.05, HATCH + 0.1)) * (young < 0.3)     # one face at a time: swapped at equal size
            if la_ > 0:
                hop = -26 * math.sin(math.pi * prog(t, HATCH, HATCH + 0.5))
                tilly.draw_larva(cc, st, LX, LY + hop, 2.4, phase=t, alpha=la_, blink=blinking(t, 0.4, 2.7))
            grown_in = prog(young, 0.3, 1.0)
            if young >= 0.3:
                tilly.draw_young(cc, st, LX, LY + 22, 2.7 * lerp(0.5, 1.0, back_out(grown_in)), phase=t,
                                 blink=blinking(t, 1.2, 2.9), happy=0.8)

        def inner2(cc):
            inside_bg(cc, LX, LY, LR, 1.0, t)
            tilly.draw_young(cc, st, LX, LY + 22, 2.7, phase=t, blink=blinking(t, 1.2, 2.9), happy=0.7,
                             look=(0.0, -0.9) if t > NOW - 0.1 else (0.0, 0.0))
        lens_on(c, t, L_B, target, inner1, la1)
        lens_on(c, t, L_B, target, inner2, la2)
        tag(c, "Tilly", LX, LY - LR + 26, window(t, q["tilly"].word("Tilly") - 0.2, HATCH - 0.25, 0.25, 0.25),
            sub="a tapeworm")
        sparkles(c, LX, LY, t, HATCH, r=150)
        label(c, "the orange comes from the algae she eats", CX, TOP_LABEL_Y - 20,
              window(t, DROPS - 0.4, q["stops"].start + 0.25, 0.3, 0.3), size=36)
        ex_, ey_ = cam.screen(*pepper.to_world(px, py, PS, 0.0, -66, -24))
        rk = prog(t, STOP - 0.1, STOP + 1.3)                             # a soft ring on the pouch as it empties
        if 0 < rk < 1:
            c.arc(ex_, ey_, 44 + 26 * rk, 0, TAU)
            c.set_source_rgba(1, 1, 1, 0.8 * math.sin(rk * math.pi))
            c.set_line_width(5)
            c.stroke()
        label(c, "in a lab study, infected shrimp lived longer", CX, 520,
              window(t, BUT - 0.15, A0 + 0.95, 0.3, 0.25), size=34)
        label(c, "a young tapeworm: half a millimetre long", CX, 520, window(t, A0 + 1.25, I1 + 0.3, 0.3, 0.01), size=36)

    tl.add(s_inside, I0 - 0.2, I1 + 0.3, transition="cut")

    # ------------------------------------------------------------------ Lychee (L): walks in, name, head down
    G0, G1 = q["grow"].start, q["feeds"].word("pumping") - 0.15
    LX0 = 500                              # where Lychee stands
    FD0, UPS = q["feeds"].word("head") - 0.35, q["feeds"].word("upside")
    cam_g = keyed_cam([(G0 - 0.2, 1.0, 540, 1130), (q["lychee"].start, 1.06, 560, 1100), (FD0, 1.06, 560, 1100),
                       (UPS + 0.35, 1.3, 610, 1250), (G1 + 0.3, 1.36, 615, 1270)])

    def dot_g(t):
        return lerp(725, 600, ease(prog(t, q["lychee"].end, UPS))), 1400 + 4 * math.sin(t * 1.3)

    def s_lagoon(c, t, ctx):
        cam = cam_g(t)
        k = prog(t, G0 - 0.2, q["lychee"].start - 0.25)
        x = lerp(-170, LX0, k)
        up = math.sin(math.pi * prog(t, FD0 - 0.35, FD0))                 # a small stretch up before the dive
        feed = ease(prog(t, FD0, UPS + 0.3))

        def birds(cc):
            cc.save()
            cc.translate(0, -8 * up)
            lych(cc, x, t, step=t * 3.0 if k < 1 else None, feed=feed, look=(0.5, 0.5) if t > FD0 - 0.6 else (0.0, 0.0),
                 happy=0.6)
            cc.restore()
        lake_scene(c, t, cam, birds, front=lambda cc: lake_shrimp(cc, t, dot_g(t)))
        dx_, dy_ = cam.screen(*dot_g(t))
        tag(c, "Pepper, to scale", dx_, dy_ - 12, window(t, G0 + 0.5, q["lychee"].start - 0.15, 0.25, 0.2), size=36)
        hx_, hy_ = cam.screen(*lychee.head_world(x, BED, LS, 0.0, t, (2, -28)))
        tag(c, "Lychee", hx_, hy_, window(t, q["lychee"].word("Lychee") - 0.2, FD0 - 0.3, 0.25, 0.2), sub="a flamingo")

    tl.add(s_lagoon, G0 - 0.2, G1 + 0.3, transition="cut")

    # ------------------------------------------------------------------ the bill at work (H)
    B0, B1 = G1, q["scoop"].word("and") - 0.1
    SC = q["scoop"].word("scoops")
    cam_b = keyed_cam([(B0 - 0.2, 1.0, 540, 1130), (q["stands"].start, 1.0, 540, 1130),
                       (q["stands"].word("Scientists"), 1.08, 520, 1130), (q["stands"].end, 1.08, 520, 1130),
                       (SC - 0.2, 1.1, 540, 1150), (B1 + 0.3, 1.14, 530, 1150)])
    SCHOOL = []
    _r = rng(33)
    for _i in range(14):                   # clear shrimp in the open water under his bill
        SCHOOL.append((_r.uniform(70, 1000), _r.uniform(1090, 1500), _r.random() < 0.5, _r.uniform(0, 6)))
    SCHOOL[2] = (185, 1215, False, 1.0)
    SCHOOL[7] = (200, 1290, True, 4.0)

    def head_pose(t):
        sweep = math.sin(t * 1.05)
        dip = ease(prog(t, SC - 0.85, SC - 0.2))                   # he lowers the open bill beside her ...
        push = ease(prog(t, SC - 0.2, SC + 0.4))                   # ... and sweeps it over her
        hx = 800 + (34 + 26 * sweep) * (1 - dip) + 105 * dip - 130 * push
        hy = 780 + 10 * math.sin(t * 2.1) + 265 * dip
        return hx, hy, HANG + 0.03 * sweep * (1 - dip)

    def s_bill(c, t, ctx):
        cam = cam_b(t)
        hx, hy, ang = head_pose(t)
        gx, gy = lychee.head_point(hx, hy, HK, ang, lychee.GAPE)
        pump = 0.20 + 0.14 * math.sin(t * 20)
        gulp = window(t, SC - 0.7, SC + 0.65, 0.3, 0.2)
        mouth = lerp(pump, 0.95, gulp)
        mouth = max(mouth, 0.8 * window(t, B0 + 0.45, q["stands"].start + 0.1, 0.35, 0.35))   # open: the combs show
        suck = ease(prog(t, SC - 0.02, SC + 0.42))
        rx = lerp(440, 232, ease(prog(t, q["stands"].start, SC - 0.5))) + 8 * math.sin(t * 0.9)
        ry = lerp(1285, 1250, ease(prog(t, q["stands"].start, SC - 0.5))) + 8 * math.sin(t * 0.7)
        rx, ry = lerp(rx, gx, suck), lerp(ry, gy, suck)

        def shrimp(cc, taken):
            for i, (sx, sy, flip, ph) in enumerate(SCHOOL):
                go = i in (2, 7)                               # two clear ones go in with her
                if go != taken:
                    continue
                x_ = sx + 22 * math.sin(t * 0.5 + ph)
                y_ = sy + 14 * math.sin(t * 0.63 + ph * 2)
                a_ = 0.62
                if go:
                    x_, y_ = lerp(x_, gx, suck), lerp(y_, gy, suck)
                    a_ *= 1 - prog(t, SC + 0.62, SC + 0.68)
                if a_ > 0.02:
                    pep(cc, x_, y_, 0.15, t, flip=flip, phase=t * 1.4 + ph, alpha=a_, blink=False)

        def caught(cc):                                        # between the two halves of the bill, upper one in front
            shrimp(cc, True)
            pep(cc, rx, ry, 0.15 * (1 - 0.2 * suck), t, red=1.0, alpha=1 - prog(t, SC + 0.62, SC + 0.68), blink=False)

        c.save()
        cam.apply(c)
        paint(c, bg.shallows())
        bg.motes(c, t, n=26, y0=300, y1=1560, seed=9, col=GREEN, a=0.5)
        shrimp(c, False)
        c.set_line_cap(cairo.LINE_CAP_ROUND)                    # the pump, drawn behind the bill: water in at the tip ...
        ix, iy = lychee.head_point(hx, hy, HK, ang, (62, 22))
        for i in range(12):
            k = (t * 1.5 + i / 12) % 1.0
            a0 = rng(60 + i).uniform(-0.8, 0.8)
            d0, d1 = lerp(190, 0, k), lerp(190, 0, k) + 34
            c.move_to(ix - math.cos(a0) * d0, iy + math.sin(a0) * d0 * 0.7)
            c.line_to(ix - math.cos(a0) * d1, iy + math.sin(a0) * d1 * 0.7)
            c.set_source_rgba(1, 1, 1, 0.7 * math.sin(k * math.pi))
            c.set_line_width(4)
            c.stroke()
        for i in range(10):                                    # ... and out again along the edge near its base
            k = (t * 1.9 + i / 10) % 1.0
            u = 20 + 16 * ((i * 0.618) % 1.0)
            p0 = lychee.head_point(hx, hy, HK, ang, (u - 4 * k, -9 - 17 * k))
            p1 = lychee.head_point(hx, hy, HK, ang, (u - 4 * k - 1, -9 - 17 * k - 4.5))
            c.move_to(*p0)
            c.line_to(*p1)
            c.set_source_rgba(1, 1, 1, 0.75 * (1 - k))
            c.set_line_width(5)
            c.stroke()
        lychee.draw_head(c, st, hx, hy, HK, ang=ang, phase=t, mouth=mouth, blink=blinking(t, 0.9, 3.4),
                         look=(0.9, -0.3), between=caught)
        c.restore()
        label(c, "tiny combs in his beak strain out the food", CX, TOP_LABEL_Y - 40,
              window(t, B0 + 0.2, q["stands"].start + 0.5, 0.3, 0.3), size=36)
        if suck <= 0:
            px_, py_ = cam.screen(rx, ry - 18)
            tag(c, "Pepper", px_, py_, window(t, q["stands"].start + 0.6, q["stands"].word("think") + 0.4, 0.25, 0.25),
                size=38)
        label(c, "in a test, shorebirds chose red", CX, TOP_LABEL_Y - 40,
              window(t, q["stands"].word("Scientists") + 0.2, q["scoop"].start + 0.2, 0.3, 0.3), size=36)

    tl.add(s_bill, B0 - 0.2, B1 + 0.3, transition="cut")

    # ------------------------------------------------------------------ Tilly has made it (L)
    D0, D1 = B1, q["pink"].start
    MADE = q["scoop"].word("made")
    L_G = (255, 815, 168)                  # the lens beside Lychee's body (scene coords)
    cam_d = keyed_cam([(D0 - 0.2, 1.3, 610, 1250), (D0 + 0.9, 1.1, 520, 1080), (D1 + 0.3, 1.14, 520, 1072)])

    def s_made(c, t, ctx):
        cam = cam_d(t)
        feed = 1 - ease(prog(t, D0 - 0.15, D0 + 0.85))
        ba = ease(prog(t, D0 + 0.45, D0 + 1.0))
        gk = prog(t, D0 + 0.3, D1 + 0.3)
        spot = at_len(lychee.GUT, 6 + 50 * gk)

        def belly(cc):
            cc.arc(spot[0], spot[1], 3.0, 0, TAU)
            cc.set_source_rgba(*hexc("#ffe06a"))
            cc.fill_preserve()
            cc.set_source_rgba(*hexc("#85602a"))
            cc.set_line_width(1.2)
            cc.stroke()
        lake_scene(c, t, cam, lambda cc: lych(cc, LX0, t, feed=feed, belly=belly, belly_alpha=ba, happy=0.8),
                   front=lambda cc: lake_shrimp(cc, t))
        LX, LY, LR = L_G
        la = ease(prog(t, D0 + 0.7, D0 + 1.15))

        def inner(cc):
            cc.set_source_rgba(*GUT_PINK)
            cc.paint()
            tilly.draw_young(cc, st, LX, LY + 20 - 14 * abs(math.sin((t - MADE) * 5)) * window(t, MADE, MADE + 0.9, 0.1, 0.3),
                             2.45, phase=t, blink=blinking(t, 1.2, 2.9), happy=1.0)
        lens_on(c, t, L_G, cam.screen(*lychee.to_world(LX0, BED, LS, *spot)), inner, la)
        sparkles(c, LX, LY, t, MADE, r=190)

    tl.add(s_made, D0 - 0.2, D1 + 0.3, transition="cut")

    # ================================================================== P. the card: where the pink comes from
    C0, C1 = q["pink"].start, q["eggs"].start
    SAME0 = q["same"].start
    CS, CXL, CYL = 1.2, 680, 1290         # Lychee on the card (faces left), feet at (CXL, CYL), screen coords
    FOOD = (205, 650)

    def cpt(p):
        return CXL - p[0] * CS, CYL + p[1] * CS

    NECK_C = [cpt(p) for p in lychee.NECK_UP[::-1]]
    ROUTE = [FOOD, cpt((244, -572)), cpt((180, -604))] + NECK_C + [cpt((10, -340))]
    ROUTE_LEN = sum(math.dist(a, b) for a, b in zip(ROUTE, ROUTE[1:]))

    def s_colour(c, t, ctx):
        card(c)
        float_in(c, t, CX, 900, amp=1.0, span=(C0 - 0.2, C1 + 0.35), push=(0.97, 1.06))
        pk = ease(prog(t, C0 + 0.3, q["pink"].end + 0.4))
        algae_clump(c, st, FOOD[0] - 30, FOOD[1] - 50, t, 1.35)
        pep(c, FOOD[0] + 30, FOOD[1] + 52, 0.4, t, phase=t * 1.4)
        pep(c, FOOD[0] - 40, FOOD[1] + 112, 0.33, t, phase=t * 1.4 + 2)
        c.save()
        c.translate(CXL, CYL)
        c.scale(-1, 1)
        lychee.draw(c, st, 0, 0, CS, phase=t, pink=lerp(0.05, 1.0, pk), blink=blinking(t, 0.9, 3.4), happy=0.7)
        c.restore()
        fa = window(t, C0, SAME0 + 0.4, 0.3, 0.5)
        for i in range(9):                                     # the pigment travels: food -> beak -> down the neck
            k = (t * 0.42 + i / 9) % 1.0
            x_, y_ = at_len(ROUTE, k * ROUTE_LEN)
            pigment_dot(c, x_, y_, 10, fa * math.sin(k * math.pi) ** 0.5)
        sm = ease(prog(t, SAME0, SAME0 + 0.5))
        if sm > 0:                                             # the same pigment, in both of them
            ppx, ppy = 262, 1120
            pep(c, ppx, ppy, 0.85 * back_out(sm), t, red=1.0, happy=0.7, alpha=sm)
            pulse = 0.75 + 0.25 * math.sin(t * 4)
            rr = rng(14)
            for i in range(10):
                bx_, by_ = cpt((rr.uniform(-80, 70), -338 + rr.uniform(-36, 36)))
                pigment_dot(c, bx_, by_, 10 * pulse, sm * 0.9)
            for i in range(5):
                lx_, ly_ = pepper.to_world(ppx, ppy, 0.85, 0.0, rr.uniform(-110, 80), rr.uniform(-10, 12))
                pigment_dot(c, lx_, ly_, 9 * pulse, sm * 0.9)
            c.save()
            c.move_to(ppx + 150, ppy - 46)
            c.curve_to(ppx + 230, ppy - 130, 500, 1010, 590, 925)
            c.set_source_rgba(*INK[:3], 0.45 * sm)
            c.set_line_width(4)
            c.set_dash([10, 9])
            c.stroke()
            c.restore()
        c.restore()
        label(c, "algae and brine shrimp", 270, 474, window(t, C0 + 0.2, SAME0 + 0.2, 0.3, 0.3), size=34)
        label(c, "carotenoids: the pigments that colour carrots", CX, 372, window(t, C0 + 0.3, C1 + 0.35, 0.3, 0.2),
              size=34)
        c.restore()

    tl.add(s_colour, C0 - 0.2, C1 + 0.35, transition="cut")      # a fade showed two Lychees

    # ------------------------------------------------------------------ Tilly grows up; the eggs go back (L)
    N0, N1 = q["eggs"].start, q["end"].start
    UP, EGGS = q["eggs"].word("up"), q["eggs"].word("eggs")
    DRP = q["drop"].word("back")
    XG = 520
    cam_n = keyed_cam([(N0 - 0.2, 1.12, 520, 1072), (q["drop"].start, 1.12, 520, 1072), (DRP, 1.24, 440, 1220),
                       (N1 + 0.3, 1.3, 430, 1250)])
    GUT_WORM = [(16, -372), (14, -362), (11, -352), (8, -343), (6, -336)]
    RIBBON = tilly.smooth([(-20, -122), (-14, -72), (-42, -22), (-84, 30), (-44, 92), (26, 72), (68, 12), (112, 40),
                           (122, 104), (64, 146)])

    def s_grown(c, t, ctx):
        cam = cam_n(t)
        gk = ease(prog(t, N0 + 0.2, UP + 0.4))
        ba = 1 - ease(prog(t, q["drop"].start - 0.1, q["drop"].start + 0.5))
        rear = (XG - 142 * LS, BED - 316 * LS)

        def belly(cc):
            n = 2 + int(round(3 * gk))
            tilly.draw(cc, st, GUT_WORM[:n], lychee.TILLY_SIZE)
        lift = math.sin(math.pi * prog(t, DRP - 1.0, DRP - 0.35))

        def birds(cc):
            cc.save()
            cc.translate(XG, BED - 330 * LS)
            cc.rotate(0.03 * lift)
            cc.translate(-XG, -(BED - 330 * LS))
            lych(cc, XG, t, tuck=ease(prog(t, N0, N0 + 1.2)) * (1 - ease(prog(t, DRP - 1.6, DRP - 1.0))),
                 belly=belly, belly_alpha=ba, happy=0.7)
            cc.restore()
        lake_scene(c, t, cam, birds, front=lambda cc: (lake_shrimp(cc, t, n=14, x0=60, x1=1040),
                                                       dropping(cc, t, DRP, rear[0], rear[1])))
        LX, LY, LR = L_G
        la = window(t, N0 + 0.1, q["drop"].start + 0.2, 0.4, 0.4)

        def inner(cc):
            cc.set_source_rgba(*GUT_PINK)
            cc.paint()
            if gk < 0.2:                                       # the young one first, then the ribbon: one face at a time
                tilly.draw_young(cc, st, LX - 12, LY - 60, 2.0 * (1 - gk), phase=t, alpha=1 - gk / 0.2)
            if gk > 0.2:
                n = max(8, int(len(RIBBON) * lerp(0.15, 1.0, prog(gk, 0.2, 1.0))))
                pts = [(LX + px_ + 4 * math.sin(t * 1.3 + i * 0.12) * i / len(RIBBON), LY + py_)
                       for i, (px_, py_) in enumerate(RIBBON[:n])]
                tilly.draw(cc, st, pts, 0.92, alpha=ease(prog(gk, 0.2, 0.3)), blink=blinking(t, 1.2, 2.9), happy=0.7)
            for i in range(9):                                 # her eggs, near her tail end
                k = back_out(prog(t, EGGS - 0.15 + i * 0.06, EGGS + 0.25 + i * 0.06))
                if k > 0:
                    r = rng(90 + i)
                    tilly.draw_egg(cc, st, LX + 4 + r.uniform(-58, 34), LY + 138 + r.uniform(-16, 14), 0.26 * k,
                                   baby=False)
        lens_on(c, t, L_G, cam.screen(*lychee.to_world(XG, BED, LS, 12, -356)), inner, la)
        label(c, "grown up: about 5 cm long, 2 mm wide", CX, TOP_LABEL_Y - 40,
              window(t, q["eggs"].word("grows") - 0.2, q["drop"].start + 0.2, 0.3, 0.3), size=36)

    tl.add(s_grown, N0 - 0.2, N1 + 0.3, transition="cut")        # same: two Lychees

    # ------------------------------------------------------------------ and again: a clear little shrimp (B)
    Z0, Z1 = q["end"].start, q["end"].end + 0.5
    cam_z = keyed_cam([(Z0 - 0.2, 1.0, 540, 1130), (Z1 + 0.3, 1.28, 590, 1100)])

    def s_again(c, t, ctx):
        cam = cam_z(t)
        k = prog(t, Z0 - 0.2, Z1 + 0.3)
        x, y = lerp(300, 540, k) + 8 * math.sin(t), 1040 + 12 * math.sin(t * 0.8)
        s = 1.25
        mx, my = pepper.to_world(x, y, s, 0.0, *pepper.MOUTH)
        ex, ey = lerp(mx + 470, mx + 112, ease(k)), lerp(my - 330, my + 8, ease(k) ** 1.2)

        def actors(cc):
            mates(cc, t, a=0.7)
            pep(cc, x, y, s, t, eggs=0.7, happy=0.7, phase=t * 2.0, look=(0.6, -0.5))
            feeding(cc, t, x, y, s)
            egg_speck(cc, ex, ey, 1.0, r=5)
            cc.arc(ex, ey, 16 + 4 * math.sin(t * 5), 0, TAU)
            cc.set_source_rgba(*AMBER, 0.55)
            cc.set_line_width(2.5)
            cc.stroke()
        brine_scene(c, t, cam, actors)

    tl.add(s_again, Z0 - 0.2, Z1 + 0.3, transition="cut")

    # ================================================================== end card
    END_PATH = tilly.smooth([(420, 462), (426, 524), (400, 586), (432, 648), (514, 664), (586, 634), (650, 664),
                             (690, 716), (644, 758), (560, 748)])

    def s_end(c, t, ctx):
        from engine import text as tx
        t0 = q["end"].end + 0.5
        c.save()
        c.translate(0, ctx.get("lift", 170))
        paint(c, bg.parchment())
        ta = ease(prog(t, t0, t0 + 0.4))
        pts = [(x + 9 * math.sin(t * 1.6 + i * 0.1) * i / len(END_PATH), y - 42 + 5 * math.sin(t * 1.1))
               for i, (x, y) in enumerate(END_PATH)]
        tilly.draw(c, st, pts, 1.0, blink=blinking(t, 1.2, 2.9), happy=0.7)
        sub = hexc("#8a5a3a")
        tx.center(c, "Flamingolepis liguloides", CX, 830, 62, INK, alpha=ta, italic=True)
        tx.center(c, "a flamingo tapeworm", CX, 888, 38, sub, alpha=ta * 0.9, italic=True)
        tx.center(c, "young in brine shrimp, grown up in flamingos", CX, 950, 34, sub, alpha=ta * 0.9, italic=True)
        brand_plate(c, CX, 1150, ease(prog(t, t0 + 0.2, t0 + 0.7)))
        c.restore()

    tl.add(s_end, q["end"].end + 0.5, DUR + 0.1, transition="cut")

    # ================================================================== audio
    moods = [(0.0, "curious"), (q["pepper"].start, "cozy"), (q["eats"].start, "playful"), (q["tilly"].start, "mystery"),
             (q["red"].start, "curious"), (q["alive"].start, "quiet"), (q["grow"].start, "wonder"),
             (q["feeds"].start, "playful"), (q["stands"].start, "mystery"), (q["scoop"].word("and"), "wonder"),
             (q["pink"].start, "curious"), (q["eggs"].start, "cozy"), (q["end"].start, "finale")]
    make_audio = episode_audio(DUR, Q, SCRIPT, SFX, track, moods)

    return tl, ctx, make_audio, Q


LOOK = ["teaser", "worm", "wait", "pepper", "lake", "lunch", "droppings", "tilly", "hatch", "red", "pouch",
        "for_now", "real_size", "lychee", "head_down", "combs", "stands_out", "scoop", "made_it", "pink",
        "same", "grown", "eggs", "back", "again", "end"]


def look_times(Q):
    q = Q
    return dict(zip(LOOK, [
        0.0, q["hook"].end + 0.3, q["wait"].end + 0.3, q["pepper"].end, q["lake"].end, q["eats"].word("swallows") - 0.35,
        q["egg"].end + 0.4, q["tilly"].end, q["settle"].word("settles") + 0.75, q["red"].end + 0.2,
        q["stops"].word("but") + 0.3, q["alive"].end + 0.5, q["grow"].end, q["lychee"].end,
        q["feeds"].word("upside") + 0.55, q["feeds"].end + 0.3, q["stands"].word("think"),
        q["scoop"].word("scoops") - 0.12, q["scoop"].end + 0.5, q["pink"].end, q["same"].end + 0.4,
        q["eggs"].word("up") + 0.5, q["eggs"].end + 0.2, q["drop"].end + 0.1, q["end"].end, q["end"].end + 3.0]))


def key_times(Q):
    return list(look_times(Q).values())


def main():
    """`python -m episodes.<pkg>.episode stills|look|render|captions|check` — same as `python -m engine.ep <cmd> <ep>`."""
    from engine.ep import episode_main
    episode_main(__file__)


if __name__ == "__main__":
    main()
