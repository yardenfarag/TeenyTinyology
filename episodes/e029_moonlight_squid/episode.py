"""Episode 029 — Dumpling and Twinkle: the squid that wears moonlight.

Settings (all water is computed for every frame in scenery.py):
  U  looking straight up at the moonlit surface, from the place of the hungry fish on the bottom (scenery.above)
  N  the shallow night sea from the side (scenery.side); the same place by day and at dawn
  P  the light pocket in Dumpling's belly (dumpling.draw_pocket, or her see-through belly), simplified, bacteria far too big
  M  open water at a bacterium's scale (scenery.micro)
  L  the laboratory test; C  parchment cards
Side view and front view of Dumpling have no turn between them: always a cut. A lizardfish and shrimps are unnamed extras.
The scientific names are on the end card only.
Run:
    .venv/Scripts/python -m engine.ep look e029
"""
import math
import os

import cairo

from characters import dumpling, twinkle
from engine import backgrounds as bg
from engine import style as styles
from engine import text as tx
from engine.core import TAU, Palette, clamp, ease, hexc, lerp, mix, prog, rng, window
from engine.kit import Cam, brand_plate, card, episode_audio, framed, lens_on, paint
from engine.scene import Timeline, label, tag
from engine.voice import narrate
from episodes.e029_moonlight_squid import art, scenery
from episodes.e029_moonlight_squid.scenery import FLOOR
from episodes.e029_moonlight_squid.script import SCRIPT, SFX

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = "029-squid-wears-moonlight"
INK = hexc("#3a2a1a")
CX = 540
TOP_LABEL_Y = 530
SIS = 0.135                                  # a bacterium in pocket units


# ================================================================ how she moves
def bump(t, h, up=0.13, down=0.55):
    """One squeeze of the body: quick in, slow out."""
    return ease(prog(t, h - up, h)) * (1 - ease(prog(t, h, h + down)))


def surge(t, h, tau=0.42):
    """How far one squeeze has pushed her, 0..1: fast at first, then gliding."""
    return 1 - math.exp(-(t - h) / tau) if t > h else 0.0


def swimmer(keys, hits=(), push=70, bob=1.0):
    """A path through keys (t, x, y) with the life of a swimming bobtail squid on top: she rises and sinks with every beat of her fins,
    each squeeze of the body (hits) throws her forward, and her nose follows. Returns f(t) -> x, y, ang, pulse."""
    def base(t):
        for (t0, x0, y0), (t1, x1, y1) in zip(keys, keys[1:]):
            if t < t1:
                k = ease(prog(t, t0, t1))
                return lerp(x0, x1, k), lerp(y0, y1, k)
        return keys[-1][1:]

    def pos(t):
        x, y = base(t)
        s = sum(surge(t, h) - ease(prog(t, h + 0.3, h + 2.2)) for h in hits)            # thrown forward, then falling back to her path
        return (x + push * s + 9 * bob * math.sin(t * 0.9), y - 0.22 * push * s + bob * (17 * math.sin(t * 1.15 + 0.6) + 6.5 * math.sin(t * 5.2 + 1.2)))

    def f(t):
        x, y = pos(t)
        (xa, ya), (xb, yb) = pos(t - 0.10), pos(t + 0.10)
        vx, vy = (xb - xa) / 0.2, (yb - ya) / 0.2
        ang = clamp(math.atan2(vy, 330 + abs(vx)), -0.45, 0.45) * 0.75 + 0.045 * bob * math.sin(t * 5.2 + 2.6) - 0.03
        return x, y, ang, min(1.0, sum(bump(t, h) for h in hits))
    return f


def eyelid(t, off=0.0, every=3.4):
    """1 open .. 0 shut: a soft blink."""
    k = (t + off) % every
    return 1 - math.sin(math.pi * clamp(k / 0.22)) if k < 0.22 else 1.0


def to_hex(col):
    return "#" + "".join(f"{int(round(clamp(v) * 255)):02x}" for v in col[:3])


def sand_hex(night):
    """The colours of loose sand, by day (0) and at night (1)."""
    return [to_hex(mix(hexc(a), hexc(b), night)) for a, b in (("#dfc99d", "#77898f"), ("#f6e8c8", "#a3b3b4"), ("#b79a68", "#56666d"))]


def sand_palette(night):
    return Palette(*sand_hex(night), to_hex(mix(hexc("#5f4c30"), hexc("#25323a"), night)))


# ================================================================ the crowd in the pocket (pocket units)
def slots(n, rx=80.0, ry=59.0, cy=-7.0):
    return [(rx * math.sqrt((i + 0.5) / n) * math.cos(i * 2.39996), cy + ry * math.sqrt((i + 0.5) / n) * math.sin(i * 2.39996)) for i in range(n)]


_r = rng(291)
CROWD = [(x, y, _r.uniform(0, TAU), i) for i, (x, y) in enumerate(slots(104)) if not (abs(x) < 21 and abs(y + 5) < 13)]


def lit(g):
    """Twinkle's glow without washing her out to white: the full glowing colours, a softer light in the middle."""
    return dict(glow=0.50 * g, pal=twinkle._mix_pal(g))


def crowd(st, t, glow, hero=True, keep=1.0, **kw):
    """inside(c) for the light pocket: sisters shoulder to shoulder, Twinkle in the middle. glow = number or f(distance); keep = share still there."""
    def inside(c):
        for x, y, a, i in CROWD:
            if (i * 0.618) % 1 >= keep:
                continue
            g = glow(math.hypot(x, y)) if callable(glow) else glow
            twinkle.draw_sister(c, x + 0.7 * math.sin(t * 1.3 + i), y + 0.6 * math.sin(t * 1.1 + 2 * i), SIS, a, g, i % 12, phase=t + i, tail=False)
        if hero:
            g = glow(0.0) if callable(glow) else glow
            twinkle.draw(c, st, 0.5 * math.sin(t * 0.9), -5 + 0.6 * math.sin(t * 1.2), 0.15, phase=t, **lit(g), halo=True, blink=eyelid(t, 1.0) < 0.5, tail=0.55, **kw)
    return inside


def build(style_name):
    st = styles.get(style_name)
    TEASER = 0.9
    track, Q, caps, end = narrate(SCRIPT, os.path.join(HERE, "voice_cache"), t0=TEASER + 0.15)
    Y1 = Q["end"].end + 1.0
    DUR = Y1 + 4.9
    tl = Timeline(DUR, captions=caps)
    ctx = {"style": st, "vignette": bg.vignette(), "watermark": True, "fade_in": 0.0}
    q = Q

    def squid(c, t, x, y, s, ang=0.0, **kw):
        kw.setdefault("phase", t)
        kw.setdefault("eye", eyelid(t, 0.7))
        kw.setdefault("look", (0.15 + 0.25 * math.sin(t * 0.8), 0.1 * math.sin(t * 1.1)))
        kw.setdefault("spots", 0.25 * math.sin(t * 0.9))
        dumpling.draw(c, st, x, y, s, ang, **kw)

    def sea(c, t, mood="night", scroll=0.0):
        paint(c, scenery.side(t, mood, scroll))

    # ------------------------------------------------------------------ U. from the fish's place
    def up_view(c, t, pose, s, glow, ghost=0.16, z=1.0, flap=0.8):
        """She crosses the bright round window of the surface. glow 0 = dark shape .. 1 = gone into the light."""
        x, y, a = pose
        c.save()
        framed(z, x, y, 540, y).apply(c)
        paint(c, scenery.above(t))
        k = ease(glow)
        dumpling.draw_below(c, st, x, y, s, a, phase=t, flap=flap, glow=glow, hint=0.10, light=scenery.water_at(x, y), alpha=lerp(1.0, ghost, ease(prog(k, 0.45, 1.0))))
        scenery.grass_up(c, t)
        scenery.specks(c, t, n=34, y0=300, y1=1700, a=0.30)
        c.restore()

    # ================================================================== U. hook
    F0 = q["dumpling"].start - 0.35
    TURN = q["hook"].word("turning")

    def s_hook(c, t, ctx):
        k = prog(t, TURN, F0)
        g = 0.05 + 0.76 * ease(k)                            # a plain dark shape until she turns her light on
        up_view(c, t, (512 + 14 * t, 905 + 12 * math.sin(t * 1.1) - 4 * t, -0.26 + 0.035 * math.sin(t * 1.3)), 1.46, g, ghost=0.5, z=1.0 + 0.05 * ease(prog(t, 0, F0)))
        label(c, "The squid that wears moonlight", CX, TOP_LABEL_Y, 1 - ease(prog(t, 1.3, 1.6)), size=52)       # the thumbnail

    tl.add(s_hook, 0.0, F0 + 0.05)

    # ================================================================== N. this is Dumpling
    C0 = q["dumpling"].word("shorter") - 0.36
    NAME = q["dumpling"].word("Dumpling")
    in_ = swimmer([(F0 - 0.4, 130, 1010), (NAME + 0.5, 520, 900), (C0 + 1, 560, 880)], hits=[F0 + 0.12, NAME + 0.95], push=90)

    def s_meet(c, t, ctx):
        x, y, a, p = in_(t)
        c.save()
        framed(lerp(1.12, 1.22, ease(prog(t, F0, C0))), 540, 960).apply(c)
        sea(c, t, scroll=60 * (t - F0))
        scenery.specks(c, t, flow=60, a=0.4)
        scenery.jet(c, t, [F0 + 0.12, NAME + 0.95], lambda h: dumpling.to_world(*in_(h)[:2], 1.12, dumpling.FUNNEL, in_(h)[2]), 1.1, ang=2.4)
        squid(c, t, x, y, 1.12, a, pulse=p, flap=0.85)
        c.restore()
        tag(c, "Dumpling", CX, 690, window(t, NAME + 0.02, C0 + 0.2, 0.25, 0.1), sub="Hawaiian bobtail squid")

    tl.add(s_meet, F0, C0 + 0.05, transition="cut")

    # ================================================================== C. beside a thumb
    D0 = q["day"].start - 0.12

    def s_thumb(c, t, ctx):
        card(c)
        z = lerp(1.0, 1.09, prog(t, C0, D0))                 # a slow push-in
        c.translate(540, 700)
        c.scale(z, z)
        c.translate(-540, -700)
        k = 1 - (1 - prog(t, C0 - 0.1, C0 + 0.5)) ** 3
        s = 1.04
        tip = 806
        art.thumb(c, st, tip - 420 * (1 - k), 930, 1.12)
        sx = tip - 290 * s + 3 * math.sin(t * 1.4)
        sy = 560 + 11 * math.sin(t * 2.6) + 4 * math.sin(t * 5.2)
        squid(c, t, sx, sy, s, 0.045 * math.sin(t * 2.2), flap=1.0)
        a = ease(prog(t, C0 + 0.05, C0 + 0.35))
        x0, x1 = tip - 290 * s - 204 * s, tip
        c.set_source_rgba(*hexc("#8a5a3a")[:3], 0.85 * a)
        c.set_line_width(5)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for x in (x0, x1):
            c.move_to(x, 385)
            c.line_to(x, 417)
        c.move_to(x0, 401)
        c.line_to(x1, 401)
        c.stroke()
        c.restore()
        label(c, "about 3 cm long", (x0 + x1) / 2, 170 + 338 - 30 * prog(t, C0, D0), ease(prog(t, C0, C0 + 0.16)), size=46)

    tl.add(s_thumb, C0, D0 + 0.05, transition="cut")

    # ================================================================== N. into the sand, and the night comes
    BURY, COME = q["day"].word("buried"), q["night"].word("comes")
    H0 = q["night"].word("to") - 0.12
    SX, SY, SS = 540, 1385, 1.72

    def s_sand(c, t, ctx):
        night = ease(prog(t, q["day"].end - 0.1, q["night"].word("night") + 0.45))
        down = ease(prog(t, D0 + 0.15, BURY + 0.55))
        rise = ease(prog(t, COME - 0.28, COME + 0.30))
        cover = lerp(0.10, 1.0, down) if t < COME - 0.3 else lerp(1.0, 0.22, rise)
        dig = t - D0 + 0.5 if t < BURY + 0.60 else None
        c.save()
        framed(lerp(1.0, 1.20, ease(prog(t, D0, BURY + 1.2))), 540, 1180).apply(c)
        sea(c, t, ("day", "night", night))
        scenery.specks(c, t, a=0.35)
        if t < COME - 0.75:
            eye = lerp(1.0, 0.45, ease(prog(t, BURY + 0.2, BURY + 0.9)))
        else:
            eye = lerp(0.45, 1.0, ease(prog(t, COME - 0.75, COME - 0.45)))
        away = ease(prog(t, BURY + 0.12, BURY + 0.58))       # at the end the two digging arms slip under the sand
        wig = 0 if dig is None else 5 * math.sin(t * 17) * (1 - away)
        dumpling.draw_front(c, st, SX + wig, SY, SS, cover=cover, dig=dig, dig_out=away, lift=66 * rise ** 1.6, phase=t, eye=eye * eyelid(t, 1.3),
                            look=(0.45 * math.sin(t * 1.2), -0.35 * rise - 0.1), sand=sand_palette(night))
        for i, (t0, dx) in enumerate(((D0 + 0.05, -190), (D0 + 0.45, 200), (D0 + 0.85, -170), (D0 + 1.2, 180))):
            scenery.sand_puff(c, t, t0, SX + dx, SY + 10, 0.75, dur=1.1, n=60, seed=i + 2)
        scenery.sand_puff(c, t, BURY + 0.18, SX, SY + 8, 1.25, dur=1.2, n=170, seed=8, wide=1.5)      # the last heave; her arms slip under behind it
        scenery.sand_puff(c, t, COME - 0.2, SX, SY + 14, 1.35, dur=1.5, n=170, seed=9, cols=tuple(sand_hex(night)))
        c.restore()

    tl.add(s_sand, D0, H0 + 0.05, transition="cut")

    # ================================================================== N. the hunt
    P0 = q["problem"].start - 0.40
    STRIKE = q["night"].word("shrimp") + 0.06
    HS = 1.08
    AIM = 0.40
    hunt = swimmer([(H0 - 0.5, 190, 1000), (STRIKE, 335, 1120), (STRIKE + 0.35, 350, 1125), (P0 + 0.3, 490, 1040)], hits=[H0 + 0.02], push=40, bob=0.45)
    hx0, hy0, ha0, _ = hunt(STRIKE + 0.12)
    prey = dumpling.tip_world(hx0, hy0, HS, 1.0, AIM, ha0)

    def s_hunt(c, t, ctx):
        x, y, a, p = hunt(t)
        out = ease(prog(t, STRIKE, STRIKE + 0.11))
        back = ease(prog(t, STRIKE + 0.24, STRIKE + 0.62))
        reach = out * (1 - back)
        got = t >= STRIKE + 0.11
        c.save()
        framed(lerp(1.0, 1.16, ease(prog(t, STRIKE + 0.1, P0))), 560, 1110).apply(c)
        sea(c, t, scroll=420 + 20 * (t - H0))
        for i, (gx, gy, gs) in enumerate(((940, 1330, 0.8), (90, 1300, 0.7))):
            scenery.tuft(c, t, gx, gy, gs, 5 + i, cols=("#1c4a58", "#2b6468"))
        scenery.specks(c, t, a=0.4)

        def catch(cc):
            art.shrimp(cc, st, 12, 2, 0.80, 0.35 + 0.25 * math.sin(t * 24) * (1 - back), phase=t, curl=0.5 + 0.5 * math.sin(t * 22), dir=-1)
        if not got:
            art.shrimp(c, st, prey[0] + 26 - 14 * prog(t, H0, STRIKE), prey[1] + 3 * math.sin(t * 7), 0.80, 0.06 * math.sin(t * 6), phase=t * 1.2, dir=-1)
        arms = ("swim", "hunt", ease(prog(t, H0, STRIKE - 0.05))) if t < STRIKE + 0.45 else ("hunt", "curl", ease(prog(t, STRIKE + 0.45, STRIKE + 0.75)))
        if got and reach <= 0.03:                            # the meal is held between her arms
            mx, my = dumpling.to_world(x, y, HS, (222, 12 + 3 * (0.5 + 0.5 * math.sin(t * 9))), a)
            art.shrimp(c, st, mx, my, 0.80, 0.5 + a, phase=t, curl=0.8, dir=-1)
        squid(c, t, x, y, HS, a, arms=arms, reach=max(reach, 0.0), aim=AIM, hold=catch if got and reach > 0.03 else None, pulse=min(1.0, p + 0.5 * bump(t, STRIKE + 0.05)),
              look=(0.9, 0.55) if t < STRIKE + 0.6 else (0.7, 0.3), spots=0.5 * ease(prog(t, H0, STRIKE)) - 0.4 * back, eye=1.0 if t < STRIKE + 0.6 else eyelid(t, 0.2, 1.1), happy=0.6 + 0.4 * back)
        scenery.sand_puff(c, t, STRIKE + 0.08, prey[0], prey[1] + 46, 0.45, dur=0.9, n=40, seed=4, cols=("#77898f", "#a3b3b4", "#56666d"))
        c.restore()

    tl.add(s_hunt, H0, P0 + 0.05, transition="cut")

    # ================================================================== N. someone on the sand
    B0 = q["problem"].word("Against") - 0.10
    FX, FY, FS, FA = 840, 1262, 0.86, -0.15
    over = swimmer([(P0 - 0.3, 250, 660), (B0 + 0.2, 600, 620)], hits=[P0 + 0.55], push=34, bob=0.4)

    def fish(c, t, look, dy=0.0):
        scenery.soft_dark(c, FX - 420, FLOOR - 6, 480, 46, 0.45)
        art.lizardfish(c, st, FX, FY + dy, FS, FA, look=look, phase=t, night=0.85)

    def front_grass(c, t):
        for i, (gx, gy, gs) in enumerate(((980, 1480, 1.1), (60, 1500, 1.2))):
            scenery.tuft(c, t, gx, gy, gs, 15 + i, cols=("#12323f", "#1b4550"))

    def s_fish(c, t, ctx):
        c.save()
        framed(lerp(1.0, 1.15, ease(prog(t, P0, B0))), 560, 1130).apply(c)
        sea(c, t, scroll=420)
        scenery.specks(c, t, a=0.4)
        x, y, a, p = over(t)
        squid(c, t, x, y, 0.27, a, pulse=p, spots=0.8)
        k = ease(prog(t, P0 + 0.45, P0 + 0.95))
        fish(c, t, (lerp(0.8, -0.35, k), lerp(0.25, -0.95, k)), dy=-5 * k)
        front_grass(c, t)
        c.restore()
        tag(c, "lizardfish", 705, 1160, window(t, P0 + 0.02, B0 + 0.2, 0.15, 0.1), sub="lies in wait on the sand")

    tl.add(s_fish, P0, B0 + 0.05, transition="cut")

    # ================================================================== U. a dark shape
    T0 = q["twinkle"].start - 0.35
    SHAPE = q["problem"].word("dark")
    END_POSE = (550, 900, -0.22)

    def s_problem(c, t, ctx):
        k = ease(prog(t, B0 - 0.6, SHAPE + 0.5))
        m = t - SHAPE
        pose = (lerp(170, END_POSE[0], k) + 10 * math.sin(m * 0.9), lerp(1120, END_POSE[1], k) + 9 * math.sin(m * 1.2), END_POSE[2] - 0.20 * (1 - k) + 0.04 * math.sin(t * 1.4))
        up_view(c, t, pose, 1.36, 0.0, z=lerp(1.0, 1.13, ease(prog(t, SHAPE, T0))))
        label(c, "what the lizardfish sees", CX, TOP_LABEL_Y, window(t, B0 + 0.15, T0 + 0.2, 0.25, 0.1), size=52)

    tl.add(s_problem, B0, T0 + 0.05, transition="cut")

    # ================================================================== P. Twinkle, then out of the belly: one long pull-back
    A0 = q["crowd"].start - 0.30
    GLOW = q["twinkle"].word("glow")
    TW = q["twinkle"].word("Twinkle")
    OUT0, OUT1 = q["pocket"].start - 0.25, q["pocket"].word("pocket") + 0.25
    DS = 1.12
    Z0, Z1 = 31.0, 1.20
    hover = swimmer([(T0, 560, 930), (A0 + 1, 560, 930)], bob=0.8)

    def s_pocket(c, t, ctx):
        k = ease(prog(t, OUT0, OUT1))
        z = Z0 * (Z1 / Z0) ** k * (1 + 0.10 * ease(prog(t, T0, OUT0)) * (1 - k))
        far = 1 - math.log(z / Z1) / math.log(Z0 * 1.1 / Z1)               # 0 inside the pocket .. 1 the whole squid
        x, y, a, p = hover(t)
        x, y = lerp(560, x, ease(far)), lerp(930, y, ease(far))
        a *= ease(far)
        px, py = dumpling.pocket_world(x, y, DS, (0, -5), a)
        g0 = 0.52 + 0.05 * math.sin(t * 2)                    # they are packed together, so they glow already

        def glow(d):
            return lerp(g0, 1.0, ease(prog(t, GLOW + 0.0045 * d, GLOW + 0.35 + 0.0045 * d)))
        c.save()
        framed(1.0 + 0.10 * (1 - far), 540, 1000).apply(c)
        sea(c, t, scroll=200)
        scenery.specks(c, t, a=0.4)
        c.restore()
        c.save()
        f = ease(prog(far, 0.55, 1))
        Cam(z, lerp(px, x, f), lerp(py, y, f), 540, lerp(900, 935, far)).apply(c)
        shine_ = glow(20.0)
        squid(c, t, x, y, DS, a, glow=shine_, xray=1.0, inside=crowd(st, t, glow, look=(0.2 * math.sin(t), 0.1), happy=0.7 + 0.3 * shine_), flap=0.75, rays=far > 0.5)
        c.restore()
        tag(c, "Twinkle", 560, 750, window(t, TW + 0.02, OUT0 + 0.05, 0.25, 0.2), sub="glowing bacterium")
        label(c, "simplified: the bacteria are drawn far too big", CX, TOP_LABEL_Y, window(t, OUT0 + 0.75, A0 + 0.2, 0.3, 0.1), size=36)

    tl.add(s_pocket, T0, A0 + 0.05, transition="cut")

    # ================================================================== M. alone, and packed together
    S0 = q["down"].start - 0.35
    PACK, LIT = q["crowd"].word("Packed"), q["crowd"].word("light")
    r = rng(77)
    pack = []
    N = 76
    PKS = 6.9                                                # the pocket's size around them
    for i in range(N):
        rr, an = math.sqrt((i + 1.6) / N), i * 2.39996
        x, y = 545 * rr * math.cos(an), 405 * rr * math.sin(an)
        if abs(x) < 120 and abs(y) < 66:
            continue
        pack.append((x, y, r.uniform(0, TAU), i, r.uniform(0, 0.35), an + r.uniform(-0.5, 0.5)))

    def s_crowd(c, t, ctx):
        scenery.micro(c, t)
        kz = ease(prog(t, PACK - 0.15, PACK + 1.35))
        z = lerp(lerp(1.45, 1.62, prog(t, A0, PACK)), 0.66, kz)
        c.save()
        Cam(z, 0, 0, 540, 880).apply(c)

        def glow(d):
            return ease(prog(t, LIT + 0.00055 * d, LIT + 0.30 + 0.00055 * d))
        alone = 1 - ease(prog(t, PACK, PACK + 0.7))
        near = ease(prog(t, PACK + 0.45, PACK + 1.15))       # the walls of the pocket close round them
        if near > 0:
            dumpling.draw_pocket(c, st, 0, 6.5 * PKS, PKS * lerp(1.45, 1.0, near), glow=glow(200), rays=False, phase=t, alpha=near)
        else:
            twinkle.halo_light(c, 0, 0, 1250, 0.9 * glow(200))
        for x, y, a, i, dt, an in pack:
            k = prog(t, PACK - 0.2 + dt, PACK + 0.95 + dt)
            if k <= 0:
                continue
            e = 1 - (1 - k) ** 2.6
            far = 1500 * (1 - e)
            wig = 40 * math.sin(t * 5 + i) * (1 - e)
            px = x + math.cos(an) * far - math.sin(an) * wig + 5 * math.sin(t * 1.4 + i) * e
            py = y + math.sin(an) * far + math.cos(an) * wig + 5 * math.sin(t * 1.2 + 2 * i) * e
            inward = math.atan2(-math.sin(an), -math.cos(an))
            d = math.remainder(a - inward, TAU)
            twinkle.draw_sister(c, px, py, 1.0, inward + d * ease(prog(k, 0.55, 1)), glow(math.hypot(x, y)), i % 12, phase=t * (2.4 - 1.4 * e) + i, tail=k < 0.97)
        g = glow(0)
        twinkle.draw(c, st, 34 * math.sin(t * 0.9) * alone, 26 * math.sin(t * 1.2 + 1) * alone, 1.06, ang=0.16 * math.sin(t * 0.8) * alone, phase=t, swim=0.55 * alone + 0.1, **lit(g), halo=g > 0,
                     blink=eyelid(t, 0.3, 2.9) < 0.5, happy=lerp(0.1, 1.0, max(1 - alone, g)), look=(0.8 * math.sin(t * 1.3) * alone, 0.2 * alone), tail=lerp(0.5, 1.0, alone))
        c.restore()
        label(c, "in the open sea", CX, TOP_LABEL_Y, window(t, A0 + 0.1, PACK + 0.15, 0.2, 0.2), size=50)

    tl.add(s_crowd, A0, S0 + 0.05, transition="cut")

    # ================================================================== N. the light shines down
    V0 = q["down"].word("And") - 0.14
    DOWN = q["down"].word("shines")
    shine = swimmer([(S0 - 0.5, 440, 850), (V0 + 0.5, 600, 810)], hits=[DOWN + 1.5], push=50)

    def s_shine(c, t, ctx):
        x, y, a, p = shine(t)
        g = 0.55 + 0.45 * ease(prog(t, DOWN - 0.1, DOWN + 0.45))
        k = ease(prog(t, S0 + 0.2, DOWN + 1.0))
        c.save()
        framed(lerp(1.26, 1.0, k), x, lerp(930, 1010, k), 540, 1000).apply(c)
        sea(c, t, scroll=200 + 40 * (t - S0))
        scenery.specks(c, t, flow=40, a=0.4)
        bx, by = dumpling.to_world(x, y, 1.06, dumpling.BELLY, a)
        scenery.soft_pool(c, bx - 20, FLOOR - 30, 330, 60, "#58f0dc", 0.34 * g * ease(prog(t, DOWN, DOWN + 0.6)))
        long_ = ease(prog(t, DOWN - 0.1, DOWN + 0.7))
        scenery.down_light(c, bx, by - 14, lerp(120, 300, long_), lerp(230, 560, long_), 0.9 * g)
        squid(c, t, x, y, 1.06, a, pulse=p, glow=g, rays=False, xray=1 - ease(prog(t, S0 + 0.3, DOWN + 0.2)), inside=crowd(st, t, 1.0), flap=0.8)
        c.restore()

    tl.add(s_shine, S0, V0 + 0.05, transition="cut")

    # ================================================================== U. and the dark shape fades away
    K0 = q["ink"].start - 0.30
    ON, FADE = q["down"].word("shape"), q["down"].word("fades")

    def up_pose(t):
        return (END_POSE[0] + 10 * math.sin(t * 0.8), END_POSE[1] + 9 * math.sin(t * 1.2), END_POSE[2] + 0.035 * math.sin(t * 1.4))

    def s_fade(c, t, ctx):
        g = 0.42 * ease(prog(t, ON - 0.25, ON + 0.35)) + 0.58 * ease(prog(t, FADE - 0.05, FADE + 1.05))
        up_view(c, t, up_pose(t), 1.36, g, z=lerp(1.06, 1.13, ease(prog(t, V0, K0))))
        label(c, "the same view, with her light on", CX, TOP_LABEL_Y, window(t, ON - 0.25, K0 + 0.2, 0.25, 0.1), size=46)

    tl.add(s_fade, V0, K0 + 0.05, transition="cut")

    # ================================================================== U. too bright
    I0 = q["ink"].word("Dumpling") - 0.10

    def s_bright(c, t, ctx):
        dim = ease(prog(t, K0 - 0.1, K0 + 0.85))             # a cloud over the moon: now her light is too strong
        x, y, a = up_pose(t)
        lt = mix(scenery.water_at(x, y), hexc("#2f6f7c"), dim)
        c.save()
        framed(1.13, x, y, 540, y).apply(c)
        paint(c, scenery.above(t, dim))
        bx, by = dumpling.below_world(x, y, 1.36, (-40, 0), a)
        scenery.soft_light(c, bx, by, 430, "#58f0dc", 0.75 * dim)
        dumpling.draw_below(c, st, x, y, 1.36, a, phase=t, flap=0.8, glow=lerp(1.0, 0.45, dim), hint=0.16, light=lt, alpha=lerp(0.16, 0.96, ease(prog(dim, 0.1, 0.9))))
        c.save()                                             # the light in her belly, far stronger than the sky now
        c.set_operator(cairo.OPERATOR_ADD)
        beat = 1 + 0.05 * math.sin(t * 5)
        for sg in (-1, 1):
            sx, sy = dumpling.below_world(x, y, 1.36, (-40, 25 * sg), a)
            scenery.soft_light(c, sx, sy, 175 * beat, "#58f0dc", 0.72 * dim)
            scenery.soft_light(c, sx, sy, 46 * beat, "#e2fff6", 1.15 * dim)
        c.restore()
        scenery.grass_up(c, t)
        scenery.specks(c, t, n=34, y0=300, y1=1700, a=0.25)
        c.restore()

    tl.add(s_bright, K0, I0 + 0.05, transition="cut")

    # ================================================================== P. the ink curtain
    X0 = q["test"].start - 0.30
    INK_, CURT = q["ink"].word("ink"), q["ink"].word("curtain")
    PX, PY = 540, 900

    def s_ink(c, t, ctx):
        scenery.micro(c, t)
        s = lerp(2.62, 3.12, ease(prog(t, I0, X0)))
        k = 0.80 * ease(prog(t, INK_ - 0.1, CURT + 0.45))
        sh = 1 - 0.94 * ease(k)
        scenery.down_light(c, PX, PY + 84 * s, 150 * s, 220 * s, 0.95 * sh)
        dumpling.draw_pocket(c, st, PX, PY + 3 * math.sin(t * 1.5), s, glow=1.0, ink=k, inside=crowd(st, t, 1.0, happy=0.8), rays=False, phase=t)
        tag(c, "ink", PX - 126 * s, PY - 33 * s, window(t, I0 + 0.1, X0 + 0.2, 0.2, 0.1))
        tag(c, "mirror", PX + 24 * s, PY - 90 * s, window(t, I0 + 0.1, X0 + 0.2, 0.2, 0.1))

    tl.add(s_ink, I0, X0 + 0.05, transition="cut")

    # ================================================================== L. the test
    G0 = q["think"].start - 0.30
    BR, DK, UP, DN = q["test"].word("brighter"), q["test"].word("darker"), q["test"].word("up"), q["test"].word("down")
    marks = [(X0, 0.52), (BR - 0.05, 0.52), (BR + 0.42, 1.0), (DK + 0.05, 1.0), (DK + 0.60, 0.14), (UP - 0.45, 0.14), (UP + 0.08, 1.0), (DN + 0.05, 1.0), (DN + 0.62, 0.14), (G0 + 1, 0.14)]

    def lamp_at(t):
        for (t0, a), (t1, b) in zip(marks, marks[1:]):
            if t < t1:
                return lerp(a, b, ease(prog(t, t0, t1)))
        return marks[-1][1]

    def hers_at(v):
        return 0.42 * (1 - math.exp(-2.6 * v))               # as bright as a dim light above, left behind by a strong one (facts.md row 5)

    def hers(t):
        return hers_at(lamp_at(t - 0.14))
    U0, U1 = X0 + 0.10, G0 + 0.02

    def s_test(c, t, ctx):
        k, g = lamp_at(t), hers(t) / hers_at(1.0)
        paint(c, scenery.lab(k))
        art.beam(c, 540, 520, 120, 330, 560, hexc("#fff0c2"), 1.1 * k)
        x0, y0, x1, y1 = 170, 600, 910, 1030
        x, y = 548 + 16 * math.sin(t * 0.8), 790 + 12 * math.sin(t * 1.15) + 4 * math.sin(t * 5.2)

        def water(cc):
            art.beam(cc, 540, y0 + 34, 250, 380, 420, hexc("#fff6d8"), 0.9 * k)
            bx, by = dumpling.to_world(x, y, 0.72, dumpling.BELLY)
            scenery.down_light(cc, bx, by - 10, 130, 190, 1.1 * g)
            squid(cc, t, x, y, 0.72, 0.03 * math.sin(t * 1.2), glow=0.95 * g, rays=False, flap=0.7)
        art.tank(c, x0, y0, x1, y1, t, 0.16 + 0.84 * k, water)
        art.lamp(c, st, 540, 520, 0.86, k)
        art.trace(c, 230, 1180, 850, 1404, lambda u: 0.08 + 0.84 * lamp_at(lerp(U0, U1, u)), lambda u: 0.08 + 0.84 * hers(lerp(U0, U1, u)), prog(t, U0, U1))
        for txt, lx, col, a in (("lamp", 374, art.MOONC, window(t, X0 + 0.15, G0 + 0.2, 0.2, 0.1)),
                                ("squid's light", 630, art.GLOWC, window(t, q["test"].word("The") - 0.25, G0 + 0.2, 0.25, 0.1))):
            if a > 0:
                label(c, txt, lx, 1085, a, size=46)
                w = tx.width(txt, 46, semibold=True)
                c.set_source_rgba(*col[:3], a)               # a line of the same colour under the words
                c.rectangle(lx - w / 2, 1085 + 24, w, 6)
                c.fill()

    tl.add(s_test, X0, G0 + 0.05, transition="cut")

    # ================================================================== N. the fish sees nothing
    R0 = q["trade"].start - 0.30
    HIDE = q["think"].word("hides")

    def s_think(c, t, ctx):
        tt = t - G0
        x, y = lerp(470, 600, ease(prog(t, G0 - 0.6, R0 + 0.6))), 800 + 9 * math.sin(t * 1.2)
        a = -0.16 + 0.035 * math.sin(t * 1.4)
        g = 0.34 + 0.66 * ease(prog(t, HIDE - 0.25, HIDE + 0.60))      # her light comes up and she is gone for the fish below
        c.save()
        framed(lerp(1.10, 1.0, ease(prog(t, G0, R0))), 560, 1130).apply(c)
        paint(c, scenery.above(t))
        dumpling.draw_below(c, st, x, y, 1.12, a, phase=t, flap=0.8, glow=g, hint=0.10, light=scenery.water_at(x, y), alpha=lerp(1.0, 0.16, ease(prog(ease(g), 0.45, 1.0))))
        lx = -0.9 * ease(prog(tt, 0.2, 0.6)) + 1.5 * ease(prog(tt, 1.25, 1.65)) - 1.5 * ease(prog(tt, 1.95, 2.3)) + 1.6 * ease(prog(tt, 2.6, 2.95))
        ly = -0.9 + 1.2 * ease(prog(tt, 2.6, 2.95))          # its eye hunts about over the water, finds nothing, and comes back to the sand
        art.lizardfish(c, st, 850, 1350 + 14 * ease(prog(tt, 2.55, 3.0)), 0.95, -0.24, look=(lx, ly), phase=t, night=1.45)
        scenery.grass_up(c, t)
        scenery.specks(c, t, n=34, y0=300, y1=1700, a=0.30)
        c.restore()

    tl.add(s_think, G0, R0 + 0.05, transition="cut")

    # ================================================================== P. food and a home
    E0 = q["born"].start - 0.40
    FOOD, HOME = q["trade"].word("food"), q["trade"].word("safe")
    r2 = rng(58)
    crumbs = [(r2.uniform(0, TAU), r2.uniform(0, 0.9), r2.uniform(1.4, 2.6), r2.random()) for _ in range(34)]

    def s_trade(c, t, ctx):
        k = ease(prog(t, HOME - 0.35, HOME + 0.55))
        s = 13.0 * (2.75 / 13.0) ** k * (1 + 0.05 * ease(prog(t, R0, HOME - 0.35)) * (1 - k))
        scenery.micro(c, t)
        munch = (0.5 - 0.5 * math.cos((t - FOOD) * 13)) * window(t, FOOD - 0.05, FOOD + 1.1, 0.1, 0.3)

        def inside(cc):
            crowd(st, t, 1.0, munch=munch, look=(0.5, 0.4) if t < FOOD else (0.1, 0.1), happy=1.0)(cc)
            for i, (a, dt, sz, kk) in enumerate(crumbs):     # crumbs of food from the wall
                t0 = R0 - 0.5 + (dt if i % 6 else i / 33) * 1.8     # hers arrive one after another
                e = prog(t, t0, t0 + 1.15)
                if not 0 < e < 1:
                    continue
                if i % 6 == 0:
                    a = 0.05 + 0.24 * a                      # hers come from below and from the right, never across her face
                x0, y0 = 78 * math.cos(a), -6 + 56 * math.sin(a)
                x1, y1 = (x0 * 0.45 + 8 * kk, y0 * 0.45) if i % 6 else (14.0, -3.5)      # every sixth one is for her mouth, the rest for the others
                f = ease(e) if i % 6 else e
                x, y = lerp(x0, x1, f) + 3 * math.sin(t * 3 + i), lerp(y0, y1, f) + 2 * math.sin(t * 2.4 + 2 * i)
                art.crumb(cc, x, y, sz * 0.82, i, t, min(1, e * 6) * (1 - ease(prog(e, 0.86, 1))))
        down = 1 - k
        dumpling.draw_pocket(c, st, 540 - 3 * s * down, 900 + 5 * s * down, s, glow=1.0, inside=inside, rays=k > 0.4, phase=t)
        label(c, "food: building blocks of protein", CX, TOP_LABEL_Y, window(t, R0, HOME + 0.22, 0.12, 0.2), size=52)

    tl.add(s_trade, R0, E0 + 0.05, transition="cut")

    # ================================================================== N. the egg
    J0 = q["born"].word("and") - 0.10
    HATCH, DARKW = q["born"].word("hatched"), q["born"].word("dark")
    EX, EY, ES = 540, 985, 1.95
    bs = 0.72
    free = swimmer([(HATCH - 0.35, EX, EY + 16), (HATCH - 0.02, EX + 6, EY + 8), (HATCH + 0.75, 580, 720), (J0 + 1, 590, 700)], hits=[HATCH + 0.05, HATCH + 0.62], push=36, bob=0.7)

    def s_egg(c, t, ctx):
        o = ease(prog(t, HATCH - 0.16, HATCH + 0.08))
        out = t >= HATCH - 0.05
        c.save()
        framed(lerp(1.0, 1.18, ease(prog(t, E0, HATCH - 0.3))), 545, lerp(1040, 985, ease(prog(t, HATCH, HATCH + 0.6)))).apply(c)
        sea(c, t, scroll=-300)
        scenery.specks(c, t, a=0.4)
        scenery.rubble(c, 545, 1400, 1.75, 12, "#3d6474")
        for i, (x, y, s, sd) in enumerate(((275, 1105, 1.30, 3), (800, 1110, 1.38, 4), (400, 1205, 1.22, 5), (665, 1212, 1.26, 6))):
            art.egg(c, st, x, y, s, seed=sd, phase=t + i, inside=lambda cc, i=i: art.embryo(cc, t + i * 1.7))
        wr = math.sin(t * 7) * window(t, E0 + 0.5, HATCH, 0.4, 0.1)

        def baby(cc):
            if not out:
                squid(cc, t, -4 + 5 * wr, 8 + 3 * math.sin(t * 3), bs / ES, -0.35 + 0.22 * wr, baby=True, arms="curl", flap=0.5 + 0.4 * abs(wr), eye=eyelid(t, 0.5, 1.9), pulse=max(0.0, wr) * 0.5)
        art.egg(c, st, EX, EY, ES * (1 + 0.02 * wr), seed=2, phase=t, open_=o, inside=baby)
        if out:
            x, y, a, p = free(t)
            k = ease(prog(t, HATCH - 0.05, HATCH + 0.3))
            scenery.jet(c, t, [HATCH + 0.05, HATCH + 0.62], lambda h: dumpling.to_world(*free(h + 0.1)[:2], bs, dumpling.FUNNEL, free(h + 0.1)[2], baby=True), 0.8, ang=2.2)
            squid(c, t, x, y, bs * lerp(1, 1.12, k), lerp(-0.75, a, ease(prog(t, HATCH + 0.1, HATCH + 0.9))), baby=True, arms=("curl", "swim", k), pulse=p, flap=0.95,
                  xray=ease(prog(t, DARKW - 0.10, DARKW + 0.25)), glow=0.0, eye=1.0)
        c.restore()
        tag(c, "Dumpling", 540, 690, window(t, E0 + 0.12, HATCH - 0.15, 0.25, 0.2), sub="still in her egg")

    tl.add(s_egg, E0, J0 + 0.05, transition="cut")

    # ================================================================== N. the first few
    W0 = q["dawn"].start - 0.30
    CAME = q["born"].word("came")
    BS = 1.62
    still = swimmer([(J0, 500, 940), (W0 + 1, 520, 930)], bob=0.55)
    starts = ((1130, 1240), (1000, 1420), (1060, 1400), (700, 1460), (880, 1480))
    seats = ((-34, -20), (26, -30), (2, 14), (-40, 20), (42, 12))

    def s_first(c, t, ctx):
        x, y, a, p = still(t)
        z = lerp(1.0, 1.42, ease(prog(t, J0 + 0.1, CAME + 0.3)))
        px, py = dumpling.pocket_world(x, y, BS, (0, 0), a, baby=True)

        def glide(i):
            """World place of one arriving bacterium, and how far it has come (1 = in the pocket)."""
            e = prog(t, J0 - 0.1 + 0.27 * i, CAME + 0.50 + 0.17 * i)
            rim = dumpling.to_world(x, y, BS, (20, 74), a, baby=True)
            tgt = dumpling.pocket_world(x, y, BS, seats[i], a, baby=True)
            f = 1 - (1 - e) ** 1.5
            if f < 0.72:
                u = f / 0.72
                X, Y = lerp(starts[i][0], rim[0], u), lerp(starts[i][1], rim[1], u) + 60 * math.sin(math.pi * u) * (1 if i % 2 else -1)
            else:
                u = ease((f - 0.72) / 0.28)
                X, Y = lerp(rim[0], tgt[0], u), lerp(rim[1], tgt[1], u)
            return X + 4 * math.sin(t * 3 + i), Y + 5 * math.sin(t * 2.6 + 2 * i), f
        c.save()
        framed(z, px + 60 / z, py, lerp(440, 470, prog(z, 1, 1.55)), 1010).apply(c)
        sea(c, t, scroll=-300)
        scenery.specks(c, t, a=0.4)

        def comers(inside):
            for i in range(5):
                X, Y, f = glide(i)
                if (f >= 0.70) != inside:
                    continue
                ang = lerp(math.pi + (0.25 if i % 2 else -0.2), math.pi * (0.9 + 0.35 * i), ease(prog(f, 0.75, 1)))
                twinkle.draw_sister(c, X, Y, BS * dumpling.POCKET_K * 0.34, ang, 0.0, i + 3, phase=t * (3 - 2 * ease(f)) + i)
        comers(False)
        squid(c, t, x, y, BS, a, baby=True, xray=1.0, glow=0.0, flap=0.6, pulse=0.35 * max(0.0, math.sin(t * 2.6)), look=(0.5, 0.5))
        comers(True)
        c.restore()
        label(c, "within hours of hatching", CX, TOP_LABEL_Y, window(t, J0 + 0.25, W0 + 0.2, 0.25, 0.1), size=46)

    tl.add(s_first, J0, W0 + 0.05, transition="cut")

    # ================================================================== N. dawn: out they go
    O0 = q["grow"].start - 0.25
    PUSH, OUTW = q["dawn"].word("pushes"), q["dawn"].word("back")
    NS = 1.16
    jets = [PUSH + 0.05, PUSH + 0.50, OUTW + 0.05]
    dawn = swimmer([(W0, 480, 900), (O0 + 1, 600, 870)], bob=0.6)
    r3 = rng(90)
    leavers = [(jets[i % 3] - 0.10 + 0.34 * r3.random(), r3.gauss(0.62, 0.20), r3.uniform(0.35, 1.0), i, r3.uniform(0, TAU)) for i in range(84)]

    def s_dawn(c, t, ctx):
        x, y, a, _ = dawn(t)
        kick = sum(surge(t, h, 0.3) * 24 for h in jets)      # every push moves her back a little
        x, y = x - kick, y - 0.35 * kick
        p = min(1.0, sum(bump(t, h, 0.12, 0.34) for h in jets))
        gone = sum(1 for lv in leavers if t > lv[0]) / len(leavers)
        g = lerp(0.9, 0.0, ease(gone * 1.1))
        c.save()
        framed(lerp(1.0, 1.14, ease(prog(t, W0 + 0.2, PUSH + 0.2))), 560, 985).apply(c)
        sea(c, t, "dawn", scroll=90)
        scenery.specks(c, t, a=0.35)
        squid(c, t, x, y, NS, a - 0.05 * p, pulse=p, xray=1.0, glow=g, rays=False, inside=crowd(st, t, g, hero=False, keep=1 - 0.93 * gone), flap=0.7, spots=-0.2)
        fx, fy = dumpling.to_world(x, y, NS, dumpling.FUNNEL, a)
        for t0, an, v, i, rot in leavers:
            e = t - t0
            if e <= 0:
                continue
            d = 430 * v * (1 - math.exp(-e / 0.55)) + 22 * e
            X, Y = fx + math.cos(an) * d + 10 * math.sin(t * 2 + i), fy + math.sin(an) * d * 0.95 + 9 * math.sin(t * 1.7 + 2 * i)
            twinkle.draw_sister(c, X, Y, 0.105 + 0.05 * min(1, e * 2), an + rot * min(1, e) * 0.5, 0.8 * math.exp(-e * 2.6), i % 12, phase=t * 2 + i, alpha=min(1, e * 12))
        c.restore()

    tl.add(s_dawn, W0, O0 + 0.05, transition="cut")

    # ================================================================== N. all day
    Z9 = q["end"].start - 0.25
    cells = slots(44, 74, 53)
    order = [0, 5, 9, 14] + [i for i in range(44) if i not in (0, 5, 9, 14)]
    steps = [O0 + 0.45, O0 + 0.85, O0 + 1.25, O0 + 1.62]              # 4, 8, 16, 32, 44
    L_G = (540, 690, 262)

    def s_grow(c, t, ctx):
        night = ease(prog(t, Z9 - 0.75, Z9 + 0.25)) * 0.75
        c.save()
        framed(1.08, 540, 1180).apply(c)
        sea(c, t, ("day", "night", night))
        scenery.specks(c, t, a=0.3)
        dumpling.draw_front(c, st, 540, 1400, 1.45, cover=1.0, phase=t, eye=lerp(0.7, 0.0, ease(prog(t, O0, O0 + 0.35))), sand=sand_palette(night))
        c.restore()
        n = 4
        for i, h in enumerate(steps):
            if t > h:
                n = min(44, 4 * 2 ** (i + 1))
        crowded = ease(prog(t, Z9 - 0.72, Z9 - 0.08))         # full, and lit, as the day ends

        def inside(cc):
            for j in range(n - 1, -1, -1):
                x, y = cells[order[j]]
                if j >= 4:                                   # split off from its mother and make room
                    gen = int(math.log2(j / 4))
                    mx, my = cells[order[j - 4 * 2 ** gen]]
                    e = ease(prog(t, steps[min(gen, 3)], steps[min(gen, 3)] + 0.38))
                    x, y = lerp(mx, x, e), lerp(my, y, e)
                tw = 0.9 * math.sin(t * 1.6 + j)
                if j == 0:
                    dv = sum(math.sin(math.pi * prog(t, h - 0.30, h + 0.02)) * 0.45 for h in steps)
                    twinkle.draw(cc, st, x + tw * 0.4, y, 0.21, phase=t, **lit(crowded), divide=dv, blink=eyelid(t, 0.9) < 0.5, tail=0.5, happy=1.0)
                else:
                    twinkle.draw_sister(cc, x + tw, y + 0.8 * math.sin(t * 1.3 + 2 * j), 0.20, (j * 1.9) % TAU, crowded, j % 12, phase=t + j, tail=False)

        def glass(cc):
            scenery.micro(cc, t)
            dumpling.draw_pocket(cc, st, L_G[0], L_G[1] + 14, 2.55, glow=crowded, inside=inside, rays=False, phase=t)
        lens_on(c, t, L_G, (540, 1290), glass, ease(prog(t, O0 - 0.05, O0 + 0.2)))

    tl.add(s_grow, O0, Z9 + 0.05, transition="cut")

    # ================================================================== N. her own bit of moonlight
    WEAR, MOONW = q["end"].word("wearing"), q["end"].word("moonlight")
    last_hits = [Z9 + 0.35, Z9 + 1.35, MOONW + 0.7]
    last = swimmer([(Z9 - 0.2, 260, 1180), (WEAR, 500, 930), (Y1, 600, 820)], hits=last_hits, push=74)

    def s_night(c, t, ctx):
        x, y, a, p = last(t)
        g = ease(prog(t, WEAR - 0.1, MOONW + 0.35))
        c.save()
        framed(lerp(1.20, 1.0, ease(prog(t, Z9 + 0.2, MOONW))), 560, 1010).apply(c)
        sea(c, t, scroll=70 * (t - Z9))
        for i, (gx, gy, gs) in enumerate(((930, 1360, 0.9), (150, 1330, 0.75))):
            scenery.tuft(c, t, gx, gy, gs, 25 + i, cols=("#1c4a58", "#2b6468"))
        scenery.specks(c, t, flow=70, a=0.45)
        bx, by = dumpling.to_world(x, y, 1.10, dumpling.BELLY, a)
        scenery.soft_pool(c, bx - 20, FLOOR - 30, 340, 62, "#58f0dc", 0.36 * g)
        scenery.down_light(c, bx, by - 14, 290, 600, 0.95 * g)
        scenery.jet(c, t, last_hits, lambda h: dumpling.to_world(*last(h)[:2], 1.10, dumpling.FUNNEL, last(h)[2]), 1.0, ang=2.4)
        squid(c, t, x, y, 1.10, a, pulse=p, glow=g, rays=False, flap=0.9, happy=0.6 + 0.4 * g)
        c.restore()

    tl.add(s_night, Z9, Y1 + 0.05, transition="cut")

    # ================================================================== end card
    def s_end(c, t, ctx):
        card(c)
        ta = ease(prog(t, Y1 + 0.1, Y1 + 0.5))
        squid(c, t, 470 + 8 * math.sin(t * 0.9), 590 + 10 * math.sin(t * 1.3), 1.02, 0.03 * math.sin(t * 1.1), flap=0.7, happy=1.0)
        twinkle.draw(c, st, 845 + 10 * math.sin(t * 1.1), 420 + 10 * math.sin(t * 1.5), 0.62, phase=t, glow=0.85, halo=False, happy=1.0, blink=eyelid(t, 1.9) < 0.5)
        sub = hexc("#8a5a3a")
        tx.center(c, "Euprymna scolopes", CX, 868, 58, INK, alpha=ta, italic=True)
        tx.center(c, "Hawaiian bobtail squid", CX, 916, 36, sub, alpha=ta * 0.9, italic=True)
        tx.center(c, "Vibrio fischeri", CX, 990, 58, INK, alpha=ta, italic=True)
        tx.center(c, "glowing bacterium", CX, 1038, 36, sub, alpha=ta * 0.9, italic=True)
        brand_plate(c, CX, 1180, ease(prog(t, Y1 + 0.2, Y1 + 0.7)))
        c.restore()

    tl.add(s_end, Y1, DUR + 0.1, transition="cut")

    # ================================================================== audio
    moods = [(0.0, "mystery"), (F0, "cozy"), (D0, "playful"), (P0, "mystery"), (T0, "curious"), (A0, "quiet"), (S0, "wonder"), (K0, "curious"),
             (G0, "mystery"), (R0, "cozy"), (E0, "quiet"), (W0, "cozy"), (O0, "sleepy"), (Z9, "finale")]
    make_audio = episode_audio(DUR, Q, SCRIPT, SFX, track, moods)
    return tl, ctx, make_audio, Q


MOMENTS = ["teaser", "hook_light", "dumpling", "thumb", "digging", "buried", "comes_out", "strike", "caught", "lizardfish", "dark_shape", "twinkle", "glow", "pull_back", "pocket", "alone", "packing", "light_up",
        "shines_down", "light_on", "fading", "gone", "too_bright", "ink", "test_bright", "test_dark", "think", "food", "home", "egg", "hatched", "first_few", "pushed_out", "grow", "moonlight", "end"]
LOOK = [n for n in MOMENTS if n not in ("hook_light", "comes_out", "caught", "glow", "alone", "home")]      # the owner sees 30


def look_times(Q):
    q = Q
    every = dict(zip(MOMENTS, [
        0.0, q["hook"].word("light") + 0.45, q["dumpling"].word("bobtail"), q["dumpling"].word("thumb"), q["day"].word("day") + 0.5, q["day"].end, q["night"].word("comes") + 0.22, q["night"].word("shrimp") + 0.20,
        q["night"].end + 0.15, q["problem"].word("problem") + 0.2, q["problem"].word("easy"), q["twinkle"].word("Twinkle") + 0.6, q["twinkle"].end + 0.1, q["pocket"].word("millions") + 0.1, q["pocket"].end,
        q["crowd"].word("stays"), q["crowd"].word("together") + 0.2, q["crowd"].end + 0.2, q["down"].word("just") + 0.2, q["down"].word("shape") + 0.25, q["down"].word("fades") + 0.35, q["down"].end + 0.4,
        q["ink"].word("bright") + 0.45, q["ink"].word("curtain") + 0.25, q["test"].word("brighter") + 0.45, q["test"].word("down") + 0.55, q["think"].word("hungry"), q["trade"].word("food") + 0.15, q["trade"].end + 0.2,
        q["born"].word("born"), q["born"].word("dark") + 0.35, q["born"].word("sea"), q["dawn"].word("back") + 0.2, q["grow"].word("all"), q["end"].end + 0.2, q["end"].end + 3.6]))
    return {n: every[n] for n in LOOK}


def key_times(Q):
    return list(look_times(Q).values())


def main():
    """`python -m episodes.<pkg>.episode stills|look|render|captions|check` — same as `python -m engine.ep <cmd> <ep>`."""
    from engine.ep import episode_main
    episode_main(__file__)


if __name__ == "__main__":
    main()
