"""Episode 033 — Papaya and Cheddar: the bird that paints her eggs.

Settings:
  O  the orchard in spring (scenery.orchard), and the old tree cut open (scenery.tree_cut)
  N  inside the hollow tree (scenery.nest): Papaya, the eggs and the chicks share one scale there
  S  the egg shell cut through, magnified: "openings" go right through, "dents" stop (two clearly different pictures)
  B  the dark oil, magnified (scenery.oil), bacteria far too big;  P  the oil pouch cut open (art.pouch)
  C  parchment cards
Colours with a meaning: brown = the oil, pink = inside a body, mint beads = germ-killers, violet rods = harmful germs.
The scientific names are on the end card only.
Run:
    .venv/Scripts/python -m engine.ep look e033
"""
import math
import os

import cairo

from characters import cheddar, papaya, person
from engine import backgrounds as bg
from engine import style as styles
from engine import text as tx
from engine.core import TAU, clamp, ease, ellipse, hexc, lerp, mix, prog, rng, window
from engine.kit import brand_plate, card, episode_audio, framed, lens_on, paint
from engine.scene import Timeline, label, tag
from engine.voice import narrate
from episodes.e033_hoopoe_eggs import art, scenery
from episodes.e033_hoopoe_eggs.scenery import BOT, DENTS, DOOR, FLOOR, GROUND, HOLLOW, HOLLOW_K, OPEN_X, TOP
from episodes.e033_hoopoe_eggs.script import SCRIPT, SFX

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = "033-bird-paints-her-eggs"
INK = hexc("#3a2a1a")
CX = 540
TOP_LABEL_Y = 530
CLUTCH = [(-60, -30, -0.15), (2, -33, 0.10), (62, -29, 0.22), (-92, -12, 0.05), (-30, -10, 0.16), (32, -11, -0.08), (94, -13, 0.12)]      # seven eggs: x, y, angle


def eyelid(t, off=0.0, every=3.3):
    """0 open .. 1 shut: a soft blink."""
    k = (t + off) % every
    return math.sin(math.pi * clamp(k / 0.22)) if k < 0.22 else 0.0


def back(k):
    """Open with a little overshoot."""
    return min(1.12, 1 - (1 - k) ** 3 + 0.14 * math.sin(math.pi * k) * k) if k > 0 else 0.0


def keyed(keys, t):
    """Eased value through keys [(t, v), ...]."""
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t < t1:
            return lerp(a, b, ease(prog(t, t0, t1)))
    return keys[-1][1]


def posed(keys, t):
    """Papaya's pose through keys [(t, name or dict), ...]."""
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t < t1:
            return papaya.mix_pose(a, b, ease(prog(t, t0, t1)))
    return papaya.pose(keys[-1][1])


def clutch(c, x, y, s, k=0.0, only=None, patches=None):
    """The eggs, all at the bird's own scale; k = number or f(i) painted 0..1."""
    for i, (dx, dy, a) in enumerate(CLUTCH):
        if only is not None and i not in only:
            continue
        ellipse(c, x + dx * s, y + (dy + 18) * s, 26 * s, 5 * s, 0)
        c.set_source_rgba(0.12, 0.09, 0.09, 0.30)
        c.fill()
        papaya.draw_egg(c, x + dx * s, y + dy * s, s, a, k(i) if callable(k) else k, i + 1, patch=(patches or {}).get(i))


def rub(p, t, amp=1.0, sp=7.0):
    """The beak works to and fro."""
    p = dict(p)
    p["head"] = (p["head"][0] + 13 * amp * math.sin(t * sp), p["head"][1] + 3.5 * amp * math.cos(t * sp * 2))
    p["pitch"] += 0.07 * amp * math.sin(t * sp + 0.6)
    return p


def beak_over(c, t, x, y, s, p, top=-74, hold=None):
    """The beak again, in front of the eggs it touches (with the same idle sway as papaya.draw)."""
    p = dict(p)
    p["head"] = (p["head"][0] + 1.0 * math.sin(t * 0.9), p["head"][1] - 1.6 * math.sin(t * 2.0))
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.rectangle(-400, top, 900, 220)
    c.clip()
    h = papaya.head_of(p)
    papaya._draw_bill(c, h)
    papaya._held(c, h, hold)
    c.restore()


def halves(c):
    """The dotted line between the two halves of a test card."""
    c.set_source_rgba(*hexc("#b79a72")[:3], 0.45)
    c.set_line_width(4)
    c.set_dash([4, 16])
    c.set_line_cap(1)
    c.move_to(540, 420)
    c.line_to(540, 1150)
    c.stroke()
    c.set_dash([])


def push(c, z, fx=540, fy=760):
    c.translate(fx, fy)
    c.scale(z, z)
    c.translate(-fx, -fy)


def build(style_name):
    st = styles.get(style_name)
    TEASER = 0.9
    track, Q, caps, end = narrate(SCRIPT, os.path.join(HERE, "voice_cache"), t0=TEASER + 0.15)
    Y1 = Q["end"].end + 1.0
    DUR = Y1 + 4.9
    tl = Timeline(DUR, captions=caps)
    ctx = {"style": st, "vignette": bg.vignette(), "watermark": True, "fade_in": 0.0}
    q = Q

    def bird(c, t, x, y, s, p, **kw):
        kw.setdefault("phase", t)
        kw.setdefault("blink", eyelid(t, 0.7))
        kw.setdefault("look", (0.2 + 0.25 * math.sin(t * 0.8), 0.1 * math.sin(t * 1.1)))
        papaya.draw(c, st, x, y, s, p, **kw)

    def chedd(c, t, x, y, s, **kw):
        kw.setdefault("phase", t)
        kw.setdefault("blink", eyelid(t, 1.1, 2.9) > 0.5)
        kw.setdefault("look", (0.3 * math.sin(t * 0.9), 0.15 * math.sin(t * 1.2)))
        cheddar.draw(c, st, x, y, s, **kw)

    def oil_tip(r=6.5):
        return lambda c: art.drop(c, 0, 3, r, 1.0)

    # ================================================================== N. hook
    F0 = q["papaya"].start - 0.50
    PAINTS, STINK = q["hook"].word("paints"), q["hook"].word("stinking")
    HS = 1.52
    hook_eggs = papaya.pose("eggs", crest=1.0)
    HX, HY = 368, FLOOR + 6

    def s_hook(c, t, ctx):
        p = rub(hook_eggs, t, 0.35 + 0.65 * ease(prog(t, PAINTS - 0.2, PAINTS + 0.1)), 6.5)
        tipx = papaya.tip_world(HX, HY, HS, hook_eggs)[0]
        ex = tipx - 26 * HS
        c.save()
        framed(lerp(1.0, 1.10, ease(prog(t, 0.4, F0))), 540, 1150).apply(c)
        paint(c, scenery.nest())
        scenery.nest_light(c, t)
        reek = ease(prog(t, STINK - 0.15, STINK + 0.25))
        for x0, lean in ((tipx - 165, -70), (tipx + 235, 70)):      # left and right of the crest, dark enough to see on the straw wall
            art.smell(c, t, x0, HY - 110, 600, reek, n=2, lean=lean, gap=92, w=32, col="#7d8c1e", strong=1.25, wave=1.9)
        bird(c, t, HX, HY, HS, p)
        g = ease(prog(t, 0.2, F0))
        pt = {5: [(-4, -9, 13 + 5 * g, 1.0), (9, -4, 10 + 6 * g, 0.9), (-15, -3, 7 + 7 * g, 0.8)]}      # frame 0 is the thumbnail: half painted already
        clutch(c, ex, HY + 34, HS, lambda i: (1.0, 0.9, 1.0, 0.95, 1.0, 0.10, 0.0)[i], patches=pt)
        beak_over(c, t, HX, HY, HS, p, hold=oil_tip(5))
        scenery.crumbs_front(c, ex, HY + 46, 270)
        scenery.nest_light(c, t, 0.30)
        c.restore()
        label(c, "The bird that paints her eggs", CX, 800, 1 - ease(prog(t, 1.3, 1.6)), size=52)       # the thumbnail: between the hole and the crest

    tl.add(s_hook, 0.0, F0 + 0.05)

    # ================================================================== O. this is Papaya
    E0 = q["eggs"].start - 0.40
    NAME, OPENS, CREST = q["papaya"].word("Papaya"), q["papaya"].word("opens"), q["papaya"].word("crest")
    LAND = F0 + 1.30
    W0, W1 = LAND + 0.42, LAND + 1.42                        # one stride and a half
    PS = 1.24
    X0 = 425
    X1 = X0 + 1.5 * papaya.STRIDE * PS * 0.82
    tall = dict(papaya.POSES["alert"], crest=0.0)

    def s_meet(c, t, ctx):
        shut, open_ = ease(prog(t, LAND + 0.1, LAND + 0.5)), back(prog(t, OPENS - 0.08, OPENS + 0.34))
        c.save()
        framed(lerp(1.0, 1.30, ease(prog(t, CREST - 0.5, OPENS + 0.5))), 600, lerp(1130, 1195, ease(prog(t, CREST - 0.5, OPENS + 0.5)))).apply(c)
        paint(c, scenery.orchard())
        if t < LAND:                                         # floppy flight, then feet first; she touches down with shut wings
            u = prog(t, F0 - 0.34, LAND)
            x, y = lerp(-260, X0, 1 - (1 - u) ** 1.75), lerp(850, GROUND, ease(u) ** 1.9)
            br = ease(prog(t, LAND - 0.42, LAND - 0.14)) * lerp(1.0, 0.48, ease(prog(t, LAND - 0.16, LAND - 0.03)))
            beat, fold = (t - LAND) * 2.9 + 4.335, ease(prog(t, LAND - 0.25, LAND - 0.02))
            wings = tuple(lerp(a, b, fold) for a, b in zip(papaya.wing_cycle(beat), (0.20, 0.05, 1.35, -0.3)))      # the wings shut as she touches down
            papaya.fly(c, st, x - 20 * PS, y - (125 + papaya.dip(beat) * fold) * PS, PS, beat, wings=wings, settle=ease(prog(t, LAND - 0.24, LAND - 0.03)), tuck=fold, tilt=0.10 * (1 - br), crest=0.75 * ease(prog(t, LAND - 0.35, LAND)), brake=br, legs=ease(prog(t, LAND - 0.62, LAND - 0.30)), phase=t)
        else:
            feet = ((14.0, 0.0), (-14.0, 0.0))
            if t < W1:
                wk = window(t, W0, W1, 0.12, 0.16)
                p, f = papaya.walk(1.5 * prog(t, W0, W1), wk)
                p = papaya.mix_pose("stand", p, wk)
                feet = tuple((lerp(a[0], b[0], wk), b[1] * wk) for a, b in zip(feet, f))
                x = lerp(X0, X1, prog(t, W0, W1))
                p["dy"] += 7 * ease(prog(t, LAND, LAND + 0.16)) * (1 - ease(prog(t, LAND + 0.16, LAND + 0.4)))
            else:
                x, P0 = X1, W1 + 0.10
                p = posed([(W1, "stand"), (P0 + 0.35, "probe"), (P0 + 0.85, "probe"), (P0 + 1.30, "stand"), (OPENS - 0.1, "stand"), (OPENS + 0.35, tall)], t)
                p["head"] = (p["head"][0], p["head"][1] + 11 * window(t, P0 + 0.30, P0 + 0.95, 0.1, 0.15) * math.sin((t - P0) * 17))
            p["crest"] = 0.75 * (1 - shut) if t < OPENS - 0.1 else open_
            bird(c, t, x, GROUND, PS, p, feet=feet, shadow=0.30)
        scenery.front_grass(c, t)
        c.restore()
        tag(c, "Papaya", CX, 800, window(t, NAME + 0.02, CREST - 0.1, 0.25, 0.2), sub="Eurasian hoopoe")

    tl.add(s_meet, F0, E0 + 0.05, transition="cut")

    # ================================================================== N -> O. the eggs, and the tree round them
    R0 = q["problem"].start - 0.35
    LAYS, HOLEW = q["eggs"].word("lays"), q["eggs"].word("hole")
    NS = 1.42
    EX, EY = 590, FLOOR

    def s_eggs(c, t, ctx):
        k = ease(prog(t, HOLEW - 0.75, HOLEW + 0.55))
        z = 1.16 * (HOLLOW_K / 1.16) ** k * lerp(1.0, 1.06, prog(t, HOLEW + 0.5, R0))
        sx, sy = lerp(540, HOLLOW[0], k), lerp(1010, HOLLOW[1], k)
        c.save()
        scenery.tree_cam(c, z, sx, sy)
        paint(c, scenery.nest())
        scenery.nest_light(c, t)
        lay = prog(t, LAYS - 0.02, LAYS + 0.26)
        press = window(t, E0, LAYS + 0.1, 0.1, 0.3)
        p = papaya.mix_pose("stand", papaya.pose("reach", tail=0.16, droop=0.1, gape=0, head=(-8, -262), pitch=0.5), ease(prog(t, LAYS + 0.30, LAYS + 0.85)))
        p["dy"] += 5 * press
        p["tilt"] -= 0.10 * press
        vx, vy = papaya.trunk_world(EX, EY, NS, p, (-96, -44))
        cx, cy = EX - 178 * NS, EY + 36
        clutch(c, cx, cy, NS, 0.0, only=(0, 1, 2))
        if 0.01 < lay and t < LAYS + 0.40:                   # the newest egg slides out and drops in beside the others
            papaya.draw_egg(c, lerp(vx, cx + CLUTCH[6][0] * NS, ease(lay)), lerp(vy, cy + CLUTCH[6][1] * NS, lay ** 2) - 7 * math.sin(math.pi * prog(t, LAYS + 0.26, LAYS + 0.40)), NS, lerp(1.2, CLUTCH[6][2], ease(lay)), 0.0, 7)
        bird(c, t, EX, EY, NS, p, shadow=0.25)
        clutch(c, cx, cy, NS, 0.0, only=(3, 4, 5) if t < LAYS + 0.40 else (3, 4, 5, 6))
        scenery.crumbs_front(c, cx, cy + 10, 230)
        scenery.nest_light(c, t, 0.30)
        c.restore()
        c.save()                                             # the tree round the hollow
        m = z / HOLLOW_K
        c.translate(sx, sy)
        c.scale(m, m)
        c.translate(-HOLLOW[0], -HOLLOW[1])
        paint(c, scenery.tree_cut())
        c.restore()

    tl.add(s_eggs, E0, R0 + 0.05, transition="cut")

    # ================================================================== S. openings
    G0 = q["pouch"].start - 0.35
    S0 = q["problem"].word("tiny") - 0.20
    OPENW, GERMS = q["problem"].word("openings"), q["problem"].word("germs")

    EGGY = FLOOR + 15 - 19.5 * 11.5

    def s_egg(c, t, ctx):
        k = prog(t, R0, S0)
        c.save()
        framed(1.0 + 0.6 * ease(k) ** 1.5, 540, FLOOR + 15, sy=1470).apply(c)      # zooms round the spot where the egg stands
        paint(c, scenery.nest())
        scenery.nest_light(c, t)
        ellipse(c, 540, FLOOR + 12, 290, 26, 0)
        c.set_source_rgba(0.1, 0.08, 0.09, 0.4)
        c.fill()
        papaya.draw_egg(c, 540, EGGY, 11.5, -0.10 + 0.02 * math.sin(t * 2), 0.0, 5, ink=0.4)
        r = rng(19)
        for _ in range(90):                                  # the openings, as dark pin-pricks
            a, d = r.uniform(0, TAU), math.sqrt(r.random()) * 0.88
            c.arc(540 + 300 * d * math.cos(a), EGGY + 200 * d * math.sin(a), r.uniform(1.6, 3.0), 0, TAU)
            c.set_source_rgba(*hexc("#4f6067")[:3], 0.75 * ease(k * 2))
            c.fill()
        scenery.crumbs_front(c, 540, FLOOR + 18, 330, n=50)
        scenery.nest_light(c, t, 0.21)
        c.restore()

    tl.add(s_egg, R0, S0 + 0.05, transition="cut")
    r = rng(44)
    raid = []
    for i in range(13):                                      # which opening, when, and where it starts
        ox, ok = OPEN_X[(1, 0, 2)[i % 3]]
        raid.append((ox, ok, GERMS - 1.15 + 0.17 * i, ox + r.uniform(-230, 230), r.uniform(600, 685), r.uniform(0, TAU), i, 1.15 + r.uniform(0, 0.3), ((i * 0.618) % 1) * 2 - 1))

    def s_openings(c, t, ctx):
        c.save()
        framed(lerp(1.0, 1.10, ease(prog(t, S0, G0))), 540, 1000).apply(c)
        paint(c, scenery.shell("openings"))
        for ox, ok, t0, sx, sy, a0, i, dur, spread in raid:
            u = prog(t, t0, t0 + dur)
            x, y, a = sx + 18 * math.sin(t * 1.3 + i), sy + 14 * math.sin(t * 1.7 + i), a0 + 0.3 * math.sin(t + i)
            if u > 0:
                m1, m2 = ease(prog(u, 0, 0.42)), prog(u, 0.36, 1)
                x = lerp(x, ox, m1) + 4 * math.sin(t * 9 + i) * (1 - abs(2 * m2 - 1)) + spread * 120 * ease(prog(u, 0.86, 1))
                y = lerp(y, TOP - 30, m1) + (BOT + 105 - TOP) * ease(m2)
                a = lerp(a0 % math.pi, math.pi / 2, m1) + (0.5 + 0.3 * i) * ease(prog(u, 0.88, 1))
            cheddar.draw_germ(c, x, y, 0.40 * math.sqrt(ok), a, t, seed=i)
        for i, (ox, ok) in enumerate(OPEN_X):
            art.ring(c, ox, TOP + 8, 62 * ok, window(t, OPENW - 0.15 + 0.10 * i, OPENW + 0.95, 0.2, 0.25), t)
        c.restore()
        label(c, "the shell, cut through", CX, TOP_LABEL_Y, window(t, S0 + 0.1, GERMS + 0.5, 0.2, 0.2), size=46)

    tl.add(s_openings, S0, G0 + 0.05, transition="cut")

    # ================================================================== C. most birds
    D0 = q["dark"].start - 0.34
    OILW, FEATH, POUCH = q["pouch"].word("oil"), q["pouch"].word("feathers"), q["pouch"].word("pouch")
    flock = [("robin", 300, 660, 1.12, 0.0), ("pigeon", 800, 735, 1.08, 0.22), ("duck", 570, 1190, 1.48, 0.10)]

    def s_birds(c, t, ctx):
        card(c)
        c.save()
        push(c, lerp(0.97, 1.05, prog(t, G0, D0)))
        for kind, x, y, s, dt in flock:
            ellipse(c, x - 10 * s, y + 4, 150 * s, 13 * s, 0)
            c.set_source_rgba(*hexc("#8a6a48")[:3], 0.22)
            c.fill()
            pre = ease(prog(t, OILW - 0.75 + dt, OILW - 0.15 + dt)) * (1 - ease(prog(t, POUCH + 0.15 + dt, POUCH + 0.70 + dt)))
            stroke = ease(prog(t, FEATH - 0.25 + dt, FEATH + 0.05 + dt)) * (0.75 + 0.25 * math.sin(t * 9)) * (1 - ease(prog(t, POUCH - 0.05 + dt, POUCH + 0.3 + dt)))
            art.bird(c, st, kind, x, y, s, pre, stroke, t + dt * 9, blink=eyelid(t, dt * 9) > 0.5)
            px, py = art.pouch_at(kind, x, y, s)
            a = window(t, OILW - 0.1 + dt, FEATH - 0.15 + dt, 0.15, 0.15)
            if a > 0:
                art.drop(c, px + 3, py - 10, 9 * s, 0.0, a)
            a = ease(prog(t, POUCH - 0.05 + dt * 0.5, POUCH + 0.2 + dt * 0.5))
            if a > 0:
                art.drop(c, px, py + 2, 11 * s * a, 0.0, a)
                art.ring(c, px, py, 30 * s, a, t, "#d98a2b")
        c.restore()
        label(c, "the oil gland", CX, 300, ease(prog(t, OILW - 0.1, OILW + 0.15)), size=46)
        c.restore()

    tl.add(s_birds, G0, D0 + 0.05, transition="cut")

    # ================================================================== N. hers turns dark
    B0 = q["cheddar"].start - 0.40
    DARK, ROT = q["dark"].word("dark"), q["dark"].word("rotten")
    DX, DY = 560, FLOOR

    def s_dark(c, t, ctx):
        p = papaya.pose("sit")
        p["head"] = (p["head"][0] - 4 * math.sin(t * 0.8), p["head"][1] + 3 * math.sin(t * 1.1))
        c.save()
        framed(lerp(1.0, 1.10, ease(prog(t, D0, DARK))), 540, 1150).apply(c)
        paint(c, scenery.nest())
        scenery.nest_light(c, t)
        gx, gy = papaya.gland_world(DX, DY, NS, p)
        clutch(c, DX - 4, DY + 30, NS, 0.0, only=(0, 1, 2))
        # the male looks in with a caterpillar; the smell opens his crest
        arrive, shock = ease(prog(t, DARK + 0.35, DARK + 0.80)), back(prog(t, ROT + 0.02, ROT + 0.30))
        if arrive > 0:
            my = DOOR[1] + 40 + 4 * math.sin(t * 2)
            mx = DOOR[0] + 14 + 150 * (1 - arrive) + 20 * ease(prog(t, ROT, ROT + 0.35))
            c.save()
            c.new_path()
            ellipse(c, DOOR[0], DOOR[1], DOOR[2], DOOR[3], 0.06)
            c.clip()
            papaya.draw_head(c, st, mx, my, 1.24, yaw=180, pitch=0.12 - 0.22 * shock, crest=0.62 * shock, phase=t, root=(54.0, 118.0))
            c.restore()
            c.save()                                         # what pokes into the room: the beak and the caterpillar, nothing else
            c.rectangle(0, my - 22, DOOR[0] - 45, 240)
            c.clip()
            papaya.draw_head(c, st, mx, my, 1.24, yaw=180, pitch=0.12 - 0.22 * shock, crest=0.62 * shock, blink=0.9 * window(t, ROT + 0.5, ROT + 1.0, 0.1, 0.1), phase=t,
                             hold=lambda cc: art.grub(cc, 0, 4, 0.75, 0.4 + 0.2 * math.sin(t * 9), t), root=(54.0, 118.0))
            c.restore()
        art.smell(c, t, gx + 30, gy + 14, 520, ease(prog(t, ROT - 0.45, ROT + 0.1)), n=4, lean=190, gap=62, w=30, col="#7d8c1e", strong=1.3, wave=1.8)
        bird(c, t, DX, DY, NS, p, shadow=0.2)
        clutch(c, DX - 4, DY + 34, NS, 0.0, only=(3, 4, 5, 6))
        scenery.crumbs_front(c, DX, DY + 44, 250)
        scenery.nest_light(c, t, 0.24)
        d = ease(prog(t, DARK - 0.35, DARK + 0.45))

        def glass(cc):
            cc.set_source_rgba(*hexc("#f0dcc0"))
            cc.paint()
            r2 = rng(8)
            for _ in range(90):
                x, y = r2.uniform(100, 560), r2.uniform(440, 960)
                papaya._stroke(cc, [(x, y), (x - 24, y + 14)], 5, hexc("#d9b48c"), 0.5)
            art.pouch(cc, 300, 758, 0.93, d, t=t)
        lens_on(c, t, (300, 735, 190), (gx, gy), glass, window(t, q["dark"].word("hers") - 0.55, ROT - 0.10, 0.25, 0.25))
        c.restore()

    tl.add(s_dark, D0, B0 + 0.05, transition="cut")

    # ================================================================== B. Cheddar, and all the others in the oil
    A0 = q["paint"].start - 0.36
    CNAME, MANY = q["cheddar"].word("Cheddar"), q["cheddar"].word("many")
    SMELL, SOME, KILL = q["make"].word("smell"), q["make"].word("some"), q["make"].word("germ-killers")
    r = rng(331)
    crowd = []
    tries = 0
    while len(crowd) < 62 and tries < 6000:
        tries += 1
        x, y = r.uniform(-900, 900), r.uniform(-1150, 1150)
        if (abs(x + 55) < 235 and abs(y) < 135) or any(math.hypot(x - o[0], y - o[1]) < 175 for o in crowd):
            continue
        n = len(crowd)
        crowd.append((x, y, r.uniform(0, TAU), "sister" if n % 6 == 1 else "other", n))

    def s_oil(c, t, ctx):
        out, inn = ease(prog(t, MANY - 0.50, MANY + 0.75)), ease(prog(t, SOME - 0.45, SOME + 0.55))
        z = lerp(lerp(lerp(1.55, 1.70, prog(t, B0, MANY - 0.4)), 0.62, out), 1.22, inn)
        scenery.oil(c, t)
        only = ease(prog(t, SOME - 0.1, SOME + 0.5))         # the rest step back a little
        reek = ease(prog(t, SMELL - 0.55, SMELL + 0.1)) * (1 - only)
        c.save()
        c.translate(540, 930)
        c.scale(z, z)
        for x, y, a, kind, n in crowd:
            x, y = x + 16 * math.sin(t * 0.5 + n), y + 14 * math.sin(t * 0.43 + 2 * n)
            if abs(x * z) > 700 or abs(y * z) > 1050:
                continue
            if reek > 0 and n % 2 == 0:
                art.smell(c, t + n, x, y - 24, 190, 0.9 * reek, n=2, gap=44, w=15, col="#c6cf6a")
            if kind == "sister":
                cheddar.draw_sister(c, x, y, 0.94, a, n, phase=t)
                if n % 12 == 1:
                    art.killers(c, t, x, y, KILL - 0.15, n=9, reach=190, r=9, seed=n, span=1.1)
            else:
                cheddar.draw_other(c, x, y, 0.95, a, n % 5, n, phase=t, alpha=1 - 0.45 * only)
        if reek > 0:
            art.smell(c, t, -10, -60, 210, reek, n=2, gap=52, w=16, col="#c6cf6a")
        # a harmful germ comes by, and is stopped
        come, weak = ease(prog(t, SOME + 0.1, KILL - 0.1)), ease(prog(t, KILL + 0.25, KILL + 0.75))
        if come > 0:
            cheddar.draw_germ(c, lerp(760, 300, come) + 16 * weak, lerp(-560, -215, come) + 60 * weak, 1.0, 2.5 + 0.12 * math.sin(t * 2), t, weak=weak, seed=2)
        chedd(c, t, 0, 6 * math.sin(t * 1.2), 1.0, look=(0.75, -0.6) if come > 0.4 and t < KILL + 0.6 else (0.3 * math.sin(t), 0.1), happy=0.8 + 0.2 * out, glow=lerp(0.45, 1.0, out * (1 - 0.5 * inn)))
        art.killers(c, t, 30, -20, KILL - 0.30, n=16, reach=350, r=11, seed=5, span=1.15, spread=1.5, aim=-0.65)
        c.restore()
        tag(c, "Cheddar", CX, 800, window(t, CNAME + 0.02, MANY - 0.45, 0.25, 0.2), sub="bacterium")
        label(c, "simplified: the bacteria are drawn far too big", CX, TOP_LABEL_Y, window(t, MANY + 0.35, SMELL - 0.2, 0.3, 0.2), size=36)
        label(c, "mint beads: germ-killers", CX, TOP_LABEL_Y, window(t, SOME + 0.55, A0 + 0.2, 0.2, 0.1), size=46)

    tl.add(s_oil, B0, A0 + 0.05, transition="cut")

    # ================================================================== N. she paints
    H0 = q["dents"].start - 0.34
    BEAK, SPREAD, BELLY, EGGS = q["paint"].word("beak"), q["paint"].word("spreads"), q["paint"].word("belly"), q["paint"].word("eggs")
    PX, PY, PPS = 452, FLOOR, 1.50

    def daubs(g, a=lambda i: 1.0):
        """The wet oil she puts on three eggs; the next nest scene starts with the same daubs."""
        return {4: [(6, -10, 5 + 17 * g, g * a(4)), (20, -6, 12 * g + 1, g * a(4))], 5: [(-8, -10, 5 + 18 * g, g * a(5))], 6: [(-14, -8, 4 + 12 * g, 0.8 * g * a(6))]}

    def s_paint(c, t, ctx):
        k1, k2, k3 = BEAK + 0.55, SPREAD + 0.30, EGGS - 0.27
        p = posed([(A0 - 1, "reach"), (BEAK + 0.10, "reach"), (k1, "stand"), (k2, "belly"), (BELLY + 0.30, "belly"), (k3, "eggs")], t)
        rb, re = window(t, k2 - 0.1, BELLY + 0.35, 0.15, 0.15), window(t, k3 - 0.05, H0 + 0.4, 0.1, 0.1)
        p = rub(p, t, 0.35 * window(t, A0 - 0.2, BEAK + 0.1, 0.1, 0.1) + rb + 1.1 * re, 10)
        has = t > BEAK - 0.15
        tipx = papaya.tip_world(PX, PY, PPS, papaya.POSES["eggs"])[0]
        z = keyed([(A0, 1.0), (BEAK + 0.2, 1.02), (BELLY, 1.06), (EGGS + 0.4, 1.14)], t)
        fx = keyed([(A0, 490), (k1, 510), (BELLY, 530), (EGGS + 0.4, 590)], t)
        fy = keyed([(A0, 1060), (BELLY, 1110), (EGGS + 0.4, 1170)], t)
        c.save()
        framed(z, fx, fy).apply(c)
        paint(c, scenery.nest())
        scenery.nest_light(c, t)
        ex, ey = tipx - 8, PY + 36
        clutch(c, ex, ey, PPS, 0.0, only=(0, 1, 2))
        smear = ease(prog(t, k2, BELLY + 0.35))
        bird(c, t, PX, PY, PPS, p, shadow=0.25, hold=oil_tip(7) if has else None, oil=(1.0, 0.0 if has else 1.0, 1 - ease(prog(t, BEAK + 0.05, BEAK + 0.35))) if t < BEAK + 0.36 else None)
        if smear > 0:                                        # the stain on the belly
            F = papaya._frame(p)
            bx, by = F((92, -98))
            c.save()
            papaya._path(c, [(PX + q[0] * PPS, PY + q[1] * PPS) for q in map(F, papaya._spline(papaya.TRUNK, 7, closed=True))])
            c.clip()                                         # never past her outline
            c.translate(PX + bx * PPS, PY + by * PPS)
            c.rotate(1.15)
            c.scale(PPS * (0.4 + 0.6 * smear), PPS * 0.62)
            c.set_source(papaya._rad(0, 0, 3, 34, [(0, papaya.OIL, 0.62 * smear), (0.6, papaya.OIL, 0.40 * smear), (1, papaya.OIL, 0)]))
            c.arc(0, 0, 34, 0, TAU)
            c.fill()
            c.restore()
        clutch(c, ex, ey, PPS, 0.0, only=(3, 4, 5, 6), patches=daubs(ease(prog(t, EGGS - 0.25, EGGS + 0.35))))
        scenery.crumbs_front(c, ex, ey + 12, 260)
        if re > 0:
            beak_over(c, t, PX, PY, PPS, p, -70, oil_tip(6))
        scenery.nest_light(c, t, 0.27)
        c.restore()

    tl.add(s_paint, A0, H0 + 0.05, transition="cut")

    # ================================================================== S. dents
    C0 = q["colour"].start - 0.34
    DENT, HOLD, CHIN = q["dents"].word("dents"), q["dents"].word("hold"), q["dents"].word("Cheddar")

    FILM = 46                                                # thick enough to carry her

    def s_dents(c, t, ctx):
        k = ease(prog(t, HOLD - 0.2, CHIN + 0.2))
        c.save()
        framed(lerp(1.0, 1.72, k), lerp(540, 560, k), lerp(1000, TOP + 105, k), sy=lerp(1130, 1010, k)).apply(c)
        paint(c, scenery.shell("dents"))
        front = lerp(-260, 1500, prog(t, DENT + 0.15, HOLD + 0.55))      # the oil flows over the shell from the left
        col = papaya.OIL
        if front > 0:                                        # film and filled dents are one smooth body of oil
            c.push_group()
            c.set_source_rgba(0, 0, 0, 1)
            for i, (x, w, d) in enumerate(DENTS):
                f, f2 = ease(prog(front, x - w - 30, x)), ease(prog(front, x - 0.5 * w, x + w))      # it runs down the near side first
                if f <= 0.001:
                    continue
                c.save()
                scenery.dent_path(c, x, w - 2, d - 2, TOP - 2)
                c.clip()
                top, top2 = lerp(TOP + d, TOP - 6, f), lerp(TOP + d, TOP - 6, f2)
                c.move_to(x - w - 5, top)
                c.curve_to(x - w * 0.2, top, x + w * 0.1, top2, x + w + 5, top2)
                c.line_to(x + w + 5, TOP + d + 10)
                c.line_to(x - w - 5, TOP + d + 10)
                c.close_path()
                c.fill()
                c.restore()
            e, n = min(front, 1120), 60
            c.move_to(-20, TOP + 3)
            for j in range(n + 1):
                u = j / n
                c.line_to(lerp(-20, e, u), TOP + 3 - (FILM + 4 * math.sin(u * 14 + t * 2)) * math.sqrt(min(1.0, (1 - u) * e / 130)))
            c.close_path()
            c.fill()
            body = c.pop_group()
            g = cairo.LinearGradient(0, TOP - FILM, 0, TOP + 230)
            g.add_color_stop_rgba(0, *mix(col, (1, 0.82, 0.55, 1), 0.26)[:3], 1)
            g.add_color_stop_rgba(0.35, *mix(col, (1, 0.82, 0.55, 1), 0.10)[:3], 1)
            g.add_color_stop_rgba(1, *mix(col, papaya.INK, 0.35)[:3], 1)
            c.set_source(g)
            c.mask(body)
        for i, (x, w, d) in enumerate(DENTS):                # the living oil: other kinds in every dent
            f = ease(prog(front, x + 10, x + 300))
            if f <= 0.01:
                continue
            spots = [(-0.42, 0.28, 0.3), (0.40, 0.34, 1.3), (-0.12, 0.62, 2.2)] if i != 2 else [(-0.62, 0.22, 0.5), (0.62, 0.24, 2.0), (0.10, 0.80, 0.1)]
            for j, (u, v, a) in enumerate(spots):
                yy = lerp(TOP - 60, TOP + v * d, f) + 3 * math.sin(t * 2 + j)
                if (i + j) % 4 == 1:
                    cheddar.draw_sister(c, x + u * w, yy, 0.21, a, i * 5 + j, phase=t, alpha=f)
                else:
                    cheddar.draw_other(c, x + u * w, yy, 0.24, a, i + j, i * 5 + j, phase=t, alpha=f)
        x, w, d = DENTS[2]
        u = prog(t, CHIN - 0.95, CHIN + 0.25)
        if u > 0:                                            # Cheddar travels inside the film and sinks into the middle dent
            sink = ease(prog(u, 0.62, 1))
            chedd(c, t, lerp(x - 400, x + 22, ease(prog(u, 0, 0.88))), lerp(TOP - FILM / 2 + 4, TOP + 70, sink) + 2 * math.sin(t * 2), 0.42, ang=0.08 * math.sin(t * 1.5) - 0.06, happy=1.0, glow=0.7)
        c.restore()
        label(c, "dents stop part of the way in", CX, TOP_LABEL_Y, window(t, H0 + 0.12, CHIN - 0.15, 0.2, 0.2), size=46)

    tl.add(s_dents, H0, C0 + 0.05, transition="cut")

    # ================================================================== N. blue to brown
    T0 = q["test"].start - 0.40
    BLUEW, GREEN = q["colour"].word("blue"), q["colour"].word("greenish")
    KS = 1.62

    def s_colour(c, t, ctx):
        c.save()
        framed(lerp(1.0, 1.10, ease(prog(t, C0, T0))), 540, 1170).apply(c)
        paint(c, scenery.nest())
        scenery.nest_light(c, t)
        x0 = 335
        p = rub(papaya.pose("eggs", head=(172, -196)), t, 1.0, 8)
        bird(c, t, x0, FLOOR + 10, KS, p)

        def ks(i):
            dt = 0.09 * ((i * 3) % 7)
            return ease(prog(t, BLUEW + 0.05 + dt, GREEN + 0.25 + dt))
        clutch(c, x0 + 169 * KS, FLOOR + 10 + 22 * KS, KS, ks, patches=daubs(1.0, lambda i: 1 - ks(i)))
        scenery.crumbs_front(c, x0 + 169 * KS, FLOOR + 10 + 32 * KS, 250, n=54, k=1.1)
        beak_over(c, t, x0, FLOOR + 10, KS, p)
        scenery.nest_light(c, t, 0.24)
        c.restore()

    tl.add(s_colour, C0, T0 + 0.05, transition="cut")

    # ================================================================== C. test 1: the oil kept off
    V0 = q["hatch"].start - 0.36
    KEPT, STAY, MORE = q["test"].word("kept"), q["test"].word("blue"), q["test"].word("more")
    LX, RX, EGY, EGS = 296, 784, 880, 7.2
    slots = [(-13, 4), (2, -8), (14, 3), (-3, 7), (-15, -5), (8, 9), (12, -7), (-7, -1), (4, 1)]

    def s_test(c, t, ctx):
        card(c)
        c.save()
        push(c, lerp(0.93, 1.07, prog(t, T0, V0)), 540, 840)
        halves(c)
        see = ease(prog(t, MORE - 0.25, MORE + 0.25))
        falls = [KEPT - 0.35 + 0.42 * i for i in range(7)]
        kr = ease(prog(t, falls[0] + 0.25, falls[0] + 1.35))      # the colours part early
        for side, (x, k, n) in enumerate(((LX, 0.0, 9), (RX, kr, 2))):
            ellipse(c, x, EGY + 19.5 * EGS + 4, 25 * EGS, 14, 0)
            c.set_source_rgba(*hexc("#8a6a48")[:3], 0.28)
            c.fill()

            def inner(cc):
                if see <= 0.01:
                    return
                papaya.egg_path(cc, 24.5, 16.2)
                cc.set_source(papaya._rad(0, 0, 2, 27, [(0, hexc("#ffe9bd"), 0.96 * see), (0.8, hexc("#f7cf8d"), 0.92 * see), (1, hexc("#e0ab62"), 0.8 * see)]))
                cc.fill()
            pulse = 1 + 0.03 * math.sin(math.pi * prog(t, STAY - 0.1, STAY + 0.35)) * (1 - side)
            papaya.draw_egg(c, x, EGY, EGS * pulse, (-0.06 if side else 0.06) + 0.035 * math.sin(t * 1.7 + side), k, 3 + side, see=inner, ink=0.6)
            for i in range(11):                              # germs swim in from below, circle the egg, and (nearly all on the left) go through the shell
                g0 = KEPT + 0.25 + 0.13 * i
                e = ease(prog(t, g0, g0 + 1.1))
                if e <= 0.01:
                    continue
                an = TAU * (i / 11) + (0.42 if side else -0.42) * (t - KEPT) + 0.16 * math.sin(t * 1.9 + i)
                d = 1.24 + 0.09 * math.sin(t * 3.1 + 2 * i)
                ox, oy = x + 25 * EGS * d * math.cos(an), EGY + 20.5 * EGS * d * math.sin(an)
                px, py = lerp(x + (i - 5) * 34 + (40 if side else -40), ox, e), lerp(1330 + 40 * (i % 3), oy, e) + 18 * math.sin(t * 6 + i) * (1 - e)
                turn = lerp(math.pi / 2, an + math.pi / 2, e)
                if i < n:                                    # this one gets inside
                    m0 = MORE - 0.30 + 0.12 * i
                    m = ease(prog(t, m0, m0 + 0.75))
                    gx, gy = slots[i if side == 0 else (1, 3)[i]]
                    px, py = lerp(px, x + EGS * (gx + 0.8 * math.sin(t * 2 + i)), m), lerp(py, EGY + EGS * (gy + 0.7 * math.sin(t * 1.6 + i)), m)
                    turn = lerp(turn, i * 1.1 + 0.25 * math.sin(t * 1.4 + i), m)
                cheddar.draw_germ(c, px, py, 0.34, turn + 0.25 * math.sin(t * 5 + i), t, seed=i, alpha=min(1, e * 3))
            for f0 in falls:                                 # drops of her oil: led away on the left, on the egg on the right
                y0, y1 = 450, 560 if side == 0 else EGY - 18.5 * EGS
                u = prog(t, f0, f0 + (0.24 if side == 0 else 0.42))
                if 0 < u < 1:
                    art.drop(c, x, lerp(y0, y1, u * u), 15, 1.0)
        a = 1 - ease(prog(t, MORE - 0.5, MORE - 0.2))
        if a > 0.01:
            c.push_group()
            art.tube(c, LX, 600, 1.5, clamp(sum(prog(t, f0 + 0.2, f0 + 0.35) for f0 in falls) / 7) * 0.82 + 0.06)
            c.pop_group_to_source()
            c.paint_with_alpha(a)
        c.restore()
        on = ease(prog(t, T0 + 0.1, T0 + 0.35))
        label(c, "her oil led away", LX, 385, on, size=46)
        label(c, "her oil left on", RX, 385, on, size=46)
        label(c, "simplified", CX, 1200, on, size=36)
        c.restore()

    tl.add(s_test, T0, V0 + 0.05, transition="cut")

    # ================================================================== C. test 2: the germ-killers broken down
    K0 = q["think"].start - 0.40
    BROKE, KW, FAILED = q["hatch"].word("broke"), q["hatch"].word("germ-killers"), q["hatch"].word("failed")
    OTHER = q["hatch"].word("other")
    grid = [(dx, y) for y in (560, 780, 1000) for dx in (-102, 102)]
    hatches = ((1, 1, 1, 1, 0, 1), (1, 0, 0, 1, 0, 1))
    r = rng(61)
    beads = [[(r.uniform(-195, 195), r.uniform(450, 1090), r.uniform(0, TAU), r.random()) for _ in range(20)] for _ in range(2)]

    def s_hatch(c, t, ctx):
        card(c)
        c.save()
        push(c, lerp(0.93, 1.07, prog(t, V0, K0)), 540, 800)
        halves(c)
        for side, x in enumerate((LX, RX)):
            for i, (dx, y) in enumerate(grid):
                ellipse(c, x + dx, y + 64, 74, 9, 0)
                c.set_source_rgba(*hexc("#8a6a48")[:3], 0.25)
                c.fill()
                k = prog(t, FAILED - 0.75 + 0.10 * i, FAILED + 0.25 + 0.10 * i) if hatches[side][i] else 0.0
                art.hatch(c, x + dx, y, 3.05, k, t + i, i + 1 + 7 * side, -0.05 + 0.03 * ((i * 7) % 5) + 0.06 * math.sin(t * 2.1 + i * 1.7))
            for bx, by, ph, w in beads[side]:
                px, py = x + bx + 9 * math.sin(t * 0.9 + ph), by + 9 * math.sin(t * 1.1 + 2 * ph)
                cut = prog(t, BROKE - 0.10 + 0.75 * w, BROKE + 0.35 + 0.75 * w) if side else 0.0
                if cut <= 0:
                    cheddar.draw_killer(c, px, py, 11, 1.0)
                elif cut < 1:                                # snapped in two, and gone
                    for sg in (-1, 1):
                        c.save()
                        c.translate(px + sg * 16 * cut, py + 26 * cut * cut)
                        c.rotate(0.5 + sg * 0.7 * cut)
                        c.new_path()
                        c.arc(0, 0, 11, math.pi / 2 if sg < 0 else -math.pi / 2, math.pi * 1.5 if sg < 0 else math.pi / 2)
                        c.close_path()
                        c.set_source_rgba(*cheddar.KILLER[:3], 1 - cut)
                        c.fill_preserve()
                        c.set_source_rgba(*hexc("#2f7d5c")[:3], 1 - cut)
                        c.set_line_width(2.4)
                        c.stroke()
                        c.restore()
        for i in range(4):                                   # the powder at work
            a = window(t, OTHER - 0.15 + 0.10 * i, KW + 0.75, 0.25, 0.3)
            if a > 0:
                an = i * 1.6 + prog(t, OTHER - 0.15, KW + 0.9) * 6.0
                art.scissor(c, RX + 150 * math.cos(an), 770 + (230 - 40 * i) * math.sin(an * 0.9 + i), 1.05, 0.5 + 0.5 * math.sin(t * 16 + i), an + 1.7, a)
        for i in range(9):                                   # now germs move in on the right
            e = ease(prog(t, KW + 0.45 + 0.07 * i, KW + 1.05 + 0.07 * i))
            if e > 0.01:
                gx = beads[1][i][0] * 0.92
                cheddar.draw_germ(c, RX + gx + 260 * (1 - e) * (1 if gx > 0 else -0.6) + 5 * math.sin(t * 2 + i), 470 + i * 70, 0.33, i * 0.9, t, seed=i, alpha=e)
        c.restore()
        on = ease(prog(t, V0 + 0.1, V0 + 0.35))
        label(c, "usual nest", LX, 372, on, size=46)
        label(c, "treated nest", RX, 372, on, size=46)
        label(c, "simplified", CX, 1200, ease(prog(t, V0 + 0.2, V0 + 0.5)), size=36)
        c.restore()

    tl.add(s_hatch, V0, K0 + 0.05, transition="cut")

    # ================================================================== N. what they think
    N0 = q["think"].word("How") - 0.22
    PAINTW, PROT = q["think"].word("paint"), q["think"].word("protect")
    BS = 10.2
    EEX, EEY = 540, FLOOR + 15 - 19.5 * BS

    def shell_at(a, k=1.0):
        rx, ry = papaya.EGG
        return EEX + BS * k * rx * math.cos(a), EEY + BS * k * ry * math.sin(a) * (1 - 0.13 * math.cos(a))

    def s_think(c, t, ctx):
        c.save()
        framed(lerp(1.0, 1.12, ease(prog(t, K0, N0))), 540, FLOOR + 15, sy=1460).apply(c)
        paint(c, scenery.nest())
        scenery.nest_light(c, t)
        ellipse(c, EEX, FLOOR + 12, 25 * BS, 24, 0)
        c.set_source_rgba(0.1, 0.08, 0.09, 0.45)
        c.fill()
        gl = ease(prog(t, K0 - 0.1, K0 + 0.45))
        papaya.draw_egg(c, EEX, EEY, BS, 0.0, 1.0, 4, ink=0.45, see=lambda cc: art.embryo(cc, t, 1.0, gl))
        scenery.crumbs_front(c, EEX, FLOOR + 18, 300, n=40, k=1.2)
        for i, a in enumerate((-2.75, -2.05, -1.05, -0.35, 0.45, 2.55)):      # harmful germs come close, and are stopped at the paint
            t0 = PAINTW - 0.55 + 0.22 * ((i * 4) % 6)
            u = ease(prog(t, t0, t0 + 0.75))
            w0 = max(t0 + 0.75, PROT - 0.1)
            weak = ease(prog(t, w0, w0 + 0.4)) if i < 4 else 0.0
            slip = ease(prog(t, w0 - 0.25, w0 + 0.65)) if i >= 4 else 0.0      # two get through: the paint helps, it does not keep all of them out
            x, y = shell_at(a, lerp(2.0, 1.27, u) + 0.10 * weak - 0.52 * slip)
            cheddar.draw_germ(c, x, y, 0.50, a + math.pi / 2 + 0.5 + 0.4 * weak, t, weak=weak, seed=i, alpha=min(1, u * 4))
        for i in range(7):                                   # the living paint on the shell
            a = -2.95 + i * 0.47
            x, y = shell_at(a, 0.985)
            art.killers(c, t, x, y, PAINTW + 0.1 + 0.08 * i, n=5, reach=100, r=7, seed=i, span=1.4, spread=1.6, aim=a)
            if i == 3:
                chedd(c, t, x + 18, y, 0.56, happy=1.0, glow=0.9)
            else:
                cheddar.draw_sister(c, x, y, 0.38, a + math.pi / 2, i, phase=t)
        scenery.nest_light(c, t, 0.18)
        c.restore()
        label(c, "simplified", CX, TOP_LABEL_Y, window(t, K0 + 0.2, N0 + 0.2, 0.25, 0.1), size=36)

    tl.add(s_think, K0, N0 + 0.05, transition="cut")

    # ================================================================== O. still learning
    M0 = q["trade"].start - 0.34

    def s_learn(c, t, ctx):
        c.save()
        framed(lerp(1.0, 1.06, prog(t, N0, M0)), 540, 1000).apply(c)
        paint(c, scenery.orchard())
        person.draw_body(c, st, 540, 650, 1.0)
        person.draw_head(c, st, 540, 650, 1.0, t, ang=0.05 + 0.02 * math.sin(t * 1.5), blink=eyelid(t, 0.2, 2.6) > 0.5, look=(0.25 + 0.3 * math.sin(t * 2.2), 0.9), mouth="smile")
        k = prog(t, N0 - 0.2, M0)
        art.notebook(c, 540, 1115, 1.62, t, k)
        wx = 540 + 1.62 * (40 + 110 * ((k * 4.6) % 1))
        wy = 1115 + 1.62 * (22 + 26 * min(3, int(max(0, k * 4.6 - 0.5)))) + 5 * math.sin(t * 24)
        papaya._stroke(c, [(wx, wy), (wx + 70, wy - 92)], 17, INK)
        papaya._stroke(c, [(wx + 10, wy - 13), (wx + 70, wy - 92)], 11, hexc("#f0b94a"))
        person.draw_hand(c, st, wx + 34, wy - 44, (830, 2300), 0.95)
        c.restore()
        label(c, "in one test, as many hatched without the oil", CX, 516, window(t, N0 + 0.02, M0 + 0.2, 0.2, 0.1), size=36)

    tl.add(s_learn, N0, M0 + 0.05, transition="cut")

    # ================================================================== P. food and a home
    J0 = q["chicks"].start - 0.36
    FOOD, WARM = q["trade"].word("food"), q["trade"].word("warm")
    r = rng(9)
    feed = [(r.uniform(0, TAU), r.uniform(0, 1.3), r.uniform(9, 16)) for _ in range(26)]
    fam = [(-250, -70, 0.5), (235, -120, 2.3), (-205, 150, 1.1), (270, 130, 0.9), (70, 205, 0.05), (-300, 60, 2.8), (40, -230, 0.1), (250, -10, 1.4)]

    def s_trade(c, t, ctx):
        scenery.flesh(c, t)
        s = lerp(2.40, 2.66, ease(prog(t, M0, J0)))
        warm, hug = ease(prog(t, WARM - 0.15, WARM + 0.35)), ease(prog(t, WARM - 0.1, J0))

        def inside(cc):
            cc.set_source(papaya._rad(0, 10, 5, 150, [(0, (1, 0.72, 0.38), 0.10 + 0.34 * warm), (1, (1, 0.72, 0.38), 0)]))
            cc.paint()
            cc.save()
            cc.translate(6, 14)
            cc.scale(1 / s, 1 / s)
            for i, (x, y, a) in enumerate(fam):
                m = lerp(1.0, 0.86, hug)
                x, y = x * m + 5 * math.sin(t + i), y * m + 5 * math.sin(t * 1.2 + i)
                if i % 3:
                    cheddar.draw_sister(cc, x, y, 0.80, a, i, phase=t)
                else:
                    cheddar.draw_other(cc, x, y, 0.85, a, i, i, phase=t)
            munch = (0.5 - 0.5 * math.cos((t - FOOD) * 13)) * window(t, FOOD - 0.1, WARM + 0.1, 0.1, 0.2)
            chedd(cc, t, 30, 8, 1.55, munch=munch, happy=1.0, look=(0.0, 0.3), blink=t > WARM + 0.35 or eyelid(t, 1.1, 2.9) > 0.5)
            for i, (a, dt, sz) in enumerate(feed):           # food seeps out of the wall
                e = prog(t, M0 - 0.3 + dt, M0 + 0.75 + dt)
                if not 0 < e < 1:
                    continue
                x0, y0 = 400 * math.cos(a), 300 * math.sin(a)
                if i % 3 == 0:                               # hers come from below, never across her eyes
                    x0, y0 = 300 * math.cos(a), 290
                tgx, tgy = (30, 40) if i % 3 == 0 else (x0 * 0.45, y0 * 0.45)
                x, y = lerp(x0, tgx, ease(e)), lerp(y0, tgy, ease(e))
                al = min(1, e * 5) * (1 - ease(prog(e, 0.86, 1)))
                cc.arc(x, y, sz, 0, TAU)
                cc.set_source(papaya._rad(x - sz * 0.3, y - sz * 0.3, 1, sz * 1.2, [(0, hexc("#fff3c4"), al), (1, hexc("#f2c14e"), al)]))
                cc.fill()
            cc.restore()
        art.pouch(c, 540, 1025, s, 1.0, inside=inside, t=t)
        label(c, "inside the oil gland", CX, 412, window(t, M0 + 0.1, J0 + 0.2, 0.2, 0.1), size=46)

    tl.add(s_trade, M0, J0 + 0.05, transition="cut")

    # ================================================================== N. the chicks
    Z0 = q["end"].start - 0.40
    SMELLY, BACT, MOTHER = q["chicks"].word("smelly"), q["chicks"].word("bacteria"), q["chicks"].word("mother")
    brood = [(545, 26, 0.2), (648, 4, 1.4), (747, 30, 2.3), (838, 6, 3.1)]
    MX, MS = 322, 1.25

    def chick(c, t, i, beg):
        x, dy, ph = brood[i]
        g = beg * (0.7 + 0.3 * math.sin(t * 13 + ph)) if t < SMELLY else 0.0
        yaw = lerp((168, 150, 160, 172)[i], (150, 40, 20, 14)[i], ease(prog(t, SMELLY, SMELLY + 0.5)))
        papaya.draw_chick(c, st, x, FLOOR + dy, MS * (0.92 + 0.04 * (i % 3)), gape=max(0.0, g), yaw=yaw, pitch=-0.55 * beg - 0.05, reach=beg, phase=t + ph, blink=eyelid(t, ph, 2.7), crest=0.2 + 0.3 * beg)

    def s_chicks(c, t, ctx):
        c.save()
        framed(lerp(1.0, 1.06, ease(prog(t, J0, SMELLY + 0.6))), 520, 1120).apply(c)
        paint(c, scenery.nest())
        scenery.nest_light(c, t)
        give = ease(prog(t, J0 - 0.2, J0 + 0.45)) * (1 - ease(prog(t, SMELLY - 0.15, SMELLY + 0.30)))
        p = papaya.mix_pose("stand", papaya.pose("eggs", head=(176, -216), pitch=1.05), give)
        p = papaya.mix_pose(p, papaya.pose("sit", head=(78, -266), pitch=0.20), ease(prog(t, SMELLY + 0.3, SMELLY + 0.9)))
        art.smell(c, t, 692, 1270, 420, ease(prog(t, SMELLY - 0.2, SMELLY + 0.25)) * (1 - 0.6 * ease(prog(t, BACT - 0.3, BACT))), n=5, lean=-30, gap=78, w=20)
        for i in (1, 3):
            chick(c, t, i, give)
        bird(c, t, MX, FLOOR, MS, p, shadow=0.25, hold=(lambda cc: art.grub(cc, 0, 2, 0.62, 0.3, t)) if t < J0 + 0.62 else None)
        for i in (0, 2):
            chick(c, t, i, give)
        scenery.crumbs_front(c, 660, FLOOR + 46, 300)
        scenery.nest_light(c, t, 0.27)

        def glass(cc):
            cc.set_source(papaya._rad(540, 560, 10, 320, [(0, hexc("#f3d2b4"), 1), (1, hexc("#d9a27c"), 1)]))
            cc.paint()
            r2 = rng(21)
            for side in (-1, 1):                             # her belly feathers on the left, the chick's down on the right
                for i in range(46):
                    y, x, L = 430 + i * 12 + r2.uniform(-6, 6), 540 + side * r2.uniform(20, 60), r2.uniform(150, 260)
                    pts = [(x + side * L * j / 8, y + side * 14 * math.sin(j * 0.6 + i) - 3 * j) for j in range(9)]
                    col = mix(hexc("#c98350"), hexc("#f3cfa4"), r2.random()) if side < 0 else mix(hexc("#fffaf0"), hexc("#e3c3ac"), r2.random())
                    papaya._stroke(cc, pts, r2.uniform(5, 9) if side < 0 else 4.5, col, 0.9)
            for x, y, q_ in ((455, 690, 96), (540, 705, 110), (630, 690, 92)):      # the oil that joins them
                cc.set_source(papaya._rad(x, y, 8, q_, [(0, papaya.OIL, 0.96), (0.72, papaya.OIL, 0.90), (1, papaya.OIL, 0)]))
                cc.arc(x, y, q_, 0, TAU)
                cc.fill()
            g = ease(prog(t, BACT + 0.05, MOTHER + 0.35))
            for i, (dx, dy) in enumerate(((-96, -34), (-70, 44), (-130, 14))):
                u = ease(prog(t, BACT - 0.1 + 0.12 * i, MOTHER + 0.15 + 0.12 * i))
                cheddar.draw_sister(cc, 540 + dx + 190 * u, 696 + dy + 5 * math.sin(t * 2 + i), 0.36, 0.5 * i, i, phase=t)
            for i, (x0, y0, x1, y1, an, kind) in enumerate(((450, 735, 668, 742, 0.4, 2), (480, 655, 560, 648, 1.2, 0))):      # other kinds cross too
                u = ease(prog(t, BACT - 0.05 + 0.15 * i, MOTHER + 0.30))
                cheddar.draw_other(cc, lerp(x0, x1, u), lerp(y0, y1, u) + 4 * math.sin(t * 2 + i), 0.36, an + 0.5 * u, kind, 4 + 3 * i, t)
            chedd(cc, t, lerp(475, 612, g), 694 - 22 * math.sin(math.pi * g) + 4 * math.sin(t * 2), 0.66, happy=1.0)

        def moved(cc):                                       # right of her crest, so the handle does not cross it
            cc.translate(655 - 540, 0)
            glass(cc)

        lens_on(c, t, (655, 690, 200), (480, 1336), moved, ease(prog(t, BACT - 0.45, BACT - 0.1)))
        c.restore()

    tl.add(s_chicks, J0, Z0 + 0.05, transition="cut")

    # ================================================================== N -> B. it's paint, and it's alive
    DIRT, PW, ALIVE = q["end"].word("dirt"), q["end"].word("paint"), q["end"].word("alive")
    LS = 1.62
    r = rng(55)
    life = []
    tries = 0
    while len(life) < 64 and tries < 9000:
        tries += 1
        x, y = r.uniform(-950, 950), r.uniform(-1150, 1700)
        if (abs(x + 60) < 260 and abs(y) < 160) or any(math.hypot(x - o[0], y - o[1]) < 190 for o in life):
            continue
        life.append((x, y, r.uniform(0, TAU), len(life)))

    def s_end(c, t, ctx):
        k = ease(prog(t, PW + 0.15, ALIVE + 0.02)) ** 1.3
        z = lerp(1.0, 1.07, ease(prog(t, Z0, PW))) * (9.0 ** k)
        x0 = 335
        EGX, EGY2 = x0 + 167 * LS, FLOOR + 10 + 24 * LS
        ex, ey = EGX, EGY2 - 33 * LS
        kk = min(1, 3 * k)
        a = ease(prog(t, ALIVE - 0.30, ALIVE + 0.02))
        if a < 1:
            c.save()
            framed(z, lerp(540, ex, kk), lerp(1190, ey, kk), sy=lerp(1130, 1100, k)).apply(c)
            paint(c, scenery.nest())
            scenery.nest_light(c, t)                        # the beam falls behind her, so her orange stays strong
            touch = ease(prog(t, DIRT + 0.15, PW - 0.02))
            p = papaya.mix_pose(papaya.pose("stand", head=(120, -250), pitch=0.55), papaya.pose("eggs", head=(172, -196)), touch)
            p["crest"] = 0.85 * window(t, DIRT - 0.1, PW + 0.4, 0.2, 0.3)
            p = rub(p, t, touch, 8)
            bird(c, t, x0, FLOOR + 10, LS, p)
            clutch(c, EGX, EGY2, LS, 1.0)
            scenery.crumbs_front(c, EGX, EGY2 + 10 * LS, 250, n=54, k=1.1)
            if touch > 0.5:
                beak_over(c, t, x0, FLOOR + 10, LS, p, -76)
            scenery.nest_light(c, t, 0.24)
            c.restore()
        if a > 0:
            c.save()
            c.push_group()
            scenery.oil(c, t)
            c.translate(540, 930)
            zz = lerp(0.55, 0.88, 1 - (1 - prog(t, ALIVE - 0.3, Y1)) ** 2.5)
            c.scale(zz, zz)
            for x, y, an, n in life:
                x, y = x + 16 * math.sin(t * 0.8 + n), y + 14 * math.sin(t * 0.7 + 2 * n)
                if n % 4 == 0:
                    cheddar.draw_sister(c, x, y, 1.0, an, n, phase=t * 1.4)
                else:
                    cheddar.draw_other(c, x, y, 1.0, an, n % 5, n, phase=t * 1.4)
            chedd(c, t, 0, -abs(math.sin((t - ALIVE) * 4.2)) * 16 * window(t, ALIVE, Y1, 0.1, 0.4), 1.35, happy=1.0, glow=1.0)
            c.pop_group_to_source()
            c.paint_with_alpha(a)
            c.restore()

    tl.add(s_end, Z0, Y1 + 0.05, transition="cut")

    # ================================================================== end card
    def s_card(c, t, ctx):
        card(c)
        ta = ease(prog(t, Y1 + 0.1, Y1 + 0.5))
        p = papaya.mix_pose("stand", tall, ease(prog(t, Y1 + 0.6, Y1 + 1.1)))
        p["crest"] = back(prog(t, Y1 + 0.7, Y1 + 1.1)) * (1 - ease(prog(t, Y1 + 3.6, Y1 + 4.1)))
        bird(c, t, 540, 800, 0.92, p, shadow=0.25)
        chedd(c, t, 838, 742 + 6 * math.sin(t * 1.5), 0.56, happy=1.0)
        sub = hexc("#8a5a3a")
        tx.center(c, "Upupa epops", CX, 900, 58, INK, alpha=ta, italic=True)
        tx.center(c, "Eurasian hoopoe", CX, 948, 36, sub, alpha=ta * 0.9, italic=True)
        tx.center(c, "Enterococcus faecalis", CX, 1022, 58, INK, alpha=ta, italic=True)
        tx.center(c, "a bacterium in her oil", CX, 1070, 36, sub, alpha=ta * 0.9, italic=True)
        brand_plate(c, CX, 1200, ease(prog(t, Y1 + 0.2, Y1 + 0.7)))
        c.restore()

    tl.add(s_card, Y1, DUR + 0.1, transition="cut")

    # ================================================================== audio
    moods = [(0.0, "mystery"), (F0, "cozy"), (R0, "mystery"), (G0, "curious"), (D0, "playful"), (B0, "cozy"), (A0, "wonder"), (H0, "curious"), (C0, "wonder"),
             (T0, "curious"), (V0, "mystery"), (K0, "quiet"), (M0, "cozy"), (J0, "playful"), (Z0, "finale")]
    make_audio = episode_audio(DUR, Q, SCRIPT, SFX, track, moods)
    return tl, ctx, make_audio, Q


MOMENTS = ["teaser", "stinking", "flying_in", "walking", "probing", "crest", "laying", "tree", "egg", "openings", "germs_in", "birds_oil", "pouch", "nesting", "turning_dark", "rotten", "cheddar", "many", "smell", "killers",
           "reaching", "belly", "painting", "dents", "cheddar_in", "blue", "brown", "kept_off", "stayed_blue", "germs_inside", "broken_down", "failed", "think", "learning", "food", "warm", "chicks", "from_mother", "not_dirt", "alive", "end"]
LOOK = [n for n in MOMENTS if n not in ("stinking", "egg", "many", "warm")]


def look_times(Q):
    q = Q
    every = dict(zip(MOMENTS, [
        0.0, q["hook"].word("stinking") + 0.5, q["papaya"].start + 0.25, q["papaya"].start + 1.65, q["papaya"].start + 2.75, q["papaya"].end - 0.1, q["eggs"].word("lays") + 0.16, q["eggs"].end + 0.2, q["problem"].start + 0.3,
        q["problem"].word("openings") + 0.3, q["problem"].end + 0.3, q["pouch"].word("oil") + 0.15, q["pouch"].word("tail") + 0.2, q["dark"].word("nesting"), q["dark"].word("dark") + 0.2, q["dark"].word("rotten") + 0.4,
        q["cheddar"].word("Cheddar") + 0.6, q["cheddar"].end + 0.2, q["make"].word("smell") + 0.4, q["make"].word("germ-killers") + 0.5, q["paint"].start + 0.1, q["paint"].word("belly"), q["paint"].end + 0.3,
        q["dents"].word("dents") + 0.15, q["dents"].end, q["colour"].word("blue"), q["colour"].end + 0.4, q["test"].word("kept") + 0.7, q["test"].word("blue") + 0.2, q["test"].end + 0.3, q["hatch"].word("broke") + 0.5,
        q["hatch"].end + 0.3, q["think"].word("protect") + 0.5, q["think"].word("learning"), q["trade"].word("food") + 0.1, q["trade"].end + 0.2, q["chicks"].word("smelly") + 0.4, q["chicks"].word("mother") + 0.1,
        q["end"].word("dirt") + 0.1, q["end"].end + 0.3, q["end"].end + 3.0]))
    return {n: every[n] for n in LOOK}


def key_times(Q):
    return list(look_times(Q).values())


def main():
    """`python -m episodes.<pkg>.episode stills|look|render|captions|check` — same as `python -m engine.ep <cmd> <ep>`."""
    from engine.ep import episode_main
    episode_main(__file__)


if __name__ == "__main__":
    main()
