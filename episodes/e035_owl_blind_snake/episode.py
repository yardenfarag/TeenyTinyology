"""Episode 035 — Chestnut, Mallow and Ramen: the owl with live snakes in her nest.

Settings:
  N  inside the hollow oak at night (scenery.nest): owls, chicks, food and Ramen share ONE scale here (NS), only the camera moves
  O  the oak from outside at dusk (scenery.oak);  G  the ground cut open (scenery.ground);  M  the litter cut open (scenery.mess)
  C  parchment cards
Cream maggots and the GREEN tint of bad food mean the same thing everywhere. The scientific names are on the end card only.
Run:
    .venv/Scripts/python -m engine.ep look e035
"""
import math
import os

from characters import chestnut, mallow, ramen
from characters.papaya import _spline
from engine import backgrounds as bg
from engine import style as styles
from engine import text as tx
from engine.core import TAU, back_out, clamp, ease, ellipse, hexc, lerp, prog, rng, rounded_rect, squash, window
from engine.kit import brand_plate, card, episode_audio, framed, keyed_cam, paint
from engine.scene import Timeline, label, sparkles, tag
from engine.voice import narrate
from episodes.e035_owl_blind_snake import art, scenery
from episodes.e035_owl_blind_snake.scenery import BRANCH, FLOOR, HOLE, SURF, TOPL, TUNNEL
from episodes.e035_owl_blind_snake.script import SCRIPT, SFX

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = "035-owl-with-live-snakes"
INK = hexc("#3a2a1a")
CX = 540
NS = 1.42                                               # pixels per unit inside the nest (1 unit = 0.5 mm)
CHICKS = [(392, 18, False, 11), (540, 30, True, 3), (692, 16, False, 23)]      # x, y below FLOOR, is it Mallow, seed
OTHER_A, OTHER_B = (0.55, 0.40, 0.42), (0.74, 0.50, 0.36)      # two other blind snakes


def eyelid(t, off=0.0, every=3.3):
    k = (t + off) % every
    return math.sin(math.pi * clamp(k / 0.22)) if k < 0.22 else 0.0


def keyed(keys, t):
    """Eased value through keys [(t, v), ...]."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t < t1:
            return lerp(a, b, ease(prog(t, t0, t1)))
    return keys[-1][1]


def path_len(p):
    return sum(math.dist(a, b) for a, b in zip(p, p[1:]))


def crawl(path, d, length, n=100, d0=0.0, d1=1e9):
    """Ramen on a path, head at distance d; only the part between d0 and d1 is out in the open.
    Returns (points, head shown, tail shown)."""
    seg = [0.0]
    for p, q in zip(path, path[1:]):
        seg.append(seg[-1] + math.dist(p, q))
    out = []
    for i in range(n):
        u = d - length * i / (n - 1)
        if u < d0 or u > min(d1, seg[-1]):
            continue
        for j in range(len(seg) - 1):
            if u <= seg[j + 1]:
                f = (u - seg[j]) / ((seg[j + 1] - seg[j]) or 1.0)
                out.append((lerp(path[j][0], path[j + 1][0], f), lerp(path[j][1], path[j + 1][1], f)))
                break
    return out, d <= min(d1, seg[-1]), d - length >= d0


def wiggle(pts, t, amp, waves, sp, full=None):
    """Side-to-side bends that run back along him. full = how many points the whole of him has, when only a part is in `pts`."""
    n = len(pts)
    waves *= n / (full or n)
    out = []
    for i in range(n):
        a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1.0
        k = amp * math.sin(TAU * waves * i / n - t * sp) * min(1.0, 0.25 + i / (0.15 * n))
        out.append((pts[i][0] - dy / L * k, pts[i][1] + dx / L * k))
    return out


def build(style_name):
    st = styles.get(style_name)
    TEASER = 0.9
    track, Q, caps, end = narrate(SCRIPT, os.path.join(HERE, "voice_cache"), t0=TEASER + 0.15)
    Y1 = Q["end"].end + 1.1
    DUR = Y1 + 4.9
    tl = Timeline(DUR, captions=caps)
    ctx = {"style": st, "vignette": bg.vignette(), "watermark": True, "fade_in": 0.0}
    q = Q

    # ------------------------------------------------------------------ the actors
    def owl(c, t, x=540, y=FLOOR, s=NS, **kw):
        kw.setdefault("phase", t)
        kw.setdefault("blink", eyelid(t, 0.7, 3.7))
        kw.setdefault("look", (0.35 * math.sin(t * 0.8), 0.15 * math.sin(t * 1.1)))
        chestnut.draw(c, st, x, y, s, **kw)

    def coil(t, swing=1.0, happy=0.3, gape=0.0):
        """Ramen wrapped round her beak: the two callbacks for chestnut.draw / fly."""
        _, head, tail, back, front = ramen.coil_on(0, -15, 17, ramen.HALF, t, swing=swing)

        def behind(cc):
            for p in back:
                ramen.draw(cc, st, p, ramen.HALF, head=False, tail=False, eyes=False)

        def before(cc):
            ramen.draw(cc, st, tail, ramen.HALF, head=False, eyes=False)
            for p in front:
                ramen.draw(cc, st, p, ramen.HALF, head=False, tail=False, eyes=False)
            ramen.draw(cc, st, head, ramen.HALF, tail=False, happy=happy, gape=gape, blink=eyelid(t, 0.3, 2.3) > 0.5)
        return dict(back=behind, hold=before)

    def chick(c, t, i, **kw):
        x, dy, hers, seed = CHICKS[i]
        kw.setdefault("phase", t + seed)
        kw.setdefault("yaw", 0.30 * math.sin(t * 0.6 + seed))
        mallow.draw(c, st, x + kw.pop("dx", 0), FLOOR + dy, NS * (1.0 if hers else (0.94 if i == 0 else 1.03)), curl=hers, seed=seed, **kw)

    def nest_back(c, t):
        paint(c, scenery.nest())
        scenery.moonlight(c, t)

    def larder(c, t, k=(1, 1, 1), rot=0.0, eaten=0.0):
        """The spare food on the left: a fish, a crayfish, a moth. k = how far each has dropped in."""
        for j, (f, x, y, hh) in enumerate(((0, 216, FLOOR + 6, 18), (1, 262, FLOOR + 80, 14), (2, 112, FLOOR + 66, 12))):
            if k[j] <= 0.01:
                continue
            fall = 1 - min(1.0, k[j] * 1.6)
            yy = y - 260 * fall * fall - 12 * math.sin(math.pi * clamp((k[j] - 0.625) / 0.375)) * (1 if k[j] < 1 else 0)
            c.save()
            ellipse(c, x, y + hh, 80, 9, 0)
            c.set_source_rgba(0.08, 0.04, 0.06, 0.30 * min(1.0, k[j]))
            c.fill()
            c.restore()
            if f == 0:
                art.fish(c, x, yy, 1.32, 0.07, rot, eaten)
            elif f == 1:
                art.crayfish(c, x, yy, 1.05, -0.35, rot)
            else:
                art.moth(c, x, yy, 1.0, 0.5, 0.2, rot)

    # ================================================================== N. hook: a snake among the chicks
    H1 = q["hook"].word("and") - 0.12
    F0 = q["chestnut"].start - 0.45
    SNAKE = q["hook"].word("snake")

    def s_hook(c, t, ctx):
        c.save()
        framed(lerp(1.56, 1.72, ease(prog(t, 0.2, H1))), 540, 1180, sy=1020).apply(c)
        nest_back(c, t)
        see = ease(prog(t, SNAKE - 0.1, SNAKE + 0.35))
        owl(c, t, head=(10 * see, 14 + 26 * see), pitch=0.15 + 0.30 * see, yaw=0.25 * see, roll=0.10 * see, look=(0.5 * see, 0.2 + 0.6 * see))
        for i in (0, 2, 1):
            chick(c, t, i, yaw=0.5 * math.sin(t * 1.1 + i * 2), reach=0.2 + 0.15 * math.sin(t * 2 + i))
        lift = 12 * math.sin(t * 2.2)
        pts = [(770 + lift, 1352 - 0.5 * lift), (800 + 0.5 * lift, 1376), (806, 1412), (780, 1442), (720, 1452)]
        for j in range(1, 11):
            pts.append((720 - 43 * j, 1453 + 15 * math.sin(j * 1.35 - t * 4.2)))
        scenery.nest_front(c, y=FLOOR + 34, n=60, seed=8)
        ramen.draw(c, st, pts, 9.0, happy=0.9, shadow=0.25, blink=eyelid(t, 2.0, 2.4) > 0.5)
        c.restore()
        label(c, "Up to 15 live snakes in one nest", CX, 434, 1 - ease(prog(t, 1.5, 1.8)), size=45)

    tl.add(s_hook, 0.0, H1 + 0.05)

    # ================================================================== O. ... and she brought it home
    def s_bring(c, t, ctx):
        u = prog(t, H1 - 0.1, F0)
        c.save()
        framed(lerp(1.0, 1.10, u), 540, 1000).apply(c)
        paint(c, scenery.oak())
        x, y, s = lerp(150, 540, ease(u) * 0.6 + 0.4 * u), lerp(700, 1090, ease(u)), lerp(0.75, 2.55, u ** 1.8)
        chestnut.fly(c, st, x, y, s, beat=t * 2.3, bank=lerp(0.20, -0.04, u), glide=0.35 * ease(prog(u, 0.7, 1)), phase=t, look=(0.2, 0.1), **coil(t, 1.3))
        c.restore()

    tl.add(s_bring, H1, F0 + 0.05, transition="cut")

    # ================================================================== O. this is Chestnut
    M0 = q["mallow"].start - 0.40
    NAME, PENCIL = q["chestnut"].word("Chestnut"), q["chestnut"].word("pencil")
    LAND = F0 - 0.04
    OS, OX = 1.5, 400

    def s_meet(c, t, ctx):
        c.save()
        framed(lerp(1.30, 1.10, ease(prog(t, LAND + 0.3, PENCIL))), lerp(450, 500, ease(prog(t, LAND + 0.3, PENCIL))), 1030).apply(c)
        paint(c, scenery.oak())
        if t < LAND:
            u = prog(t, F0 - 0.25, LAND)
            x, y = lerp(60, OX, 1 - (1 - u) ** 1.6), lerp(520, BRANCH - (286 - 62) * OS, ease(u))
            chestnut.fly(c, st, x, y, OS, beat=(t - LAND) * 2.6, bank=0.22 * (1 - ease(u)), feet=ease(prog(u, 0.35, 0.85)), phase=t)
        else:
            settle = 1 - ease(prog(t, LAND, LAND + 0.35))
            yaw = keyed([(LAND, 0.0), (NAME + 0.2, 0.0), (NAME + 0.9, -0.62), (PENCIL - 0.9, -0.62), (PENCIL - 0.2, 0.0), (PENCIL + 0.15, 0.0), (PENCIL + 0.5, 0.55)], t)
            owl(c, t, OX, BRANCH, OS, tail=1.0, shadow=0.0, lift=settle, sq=squash(t, LAND, 0.4, 0.22), yaw=yaw, roll=0.10 * yaw, turn=0.3 * yaw,
                look=(0.7 * yaw / 0.6, 0.0), tuft=lerp(0.35, 1.0, ease(prog(t, LAND, LAND + 0.5))))
        k = prog(t, PENCIL - 0.10, PENCIL + 0.35)
        art.pencil(c, OX + 196, BRANCH - 2, OS, back_out(k) if k > 0.01 else 0.0)
        scenery.leaves(c, t)
        c.restore()
        tag(c, "Chestnut", OX + 8, 604, window(t, NAME + 0.02, PENCIL - 0.35, 0.25, 0.2), sub="screech owl")

    tl.add(s_meet, F0, M0 + 0.05, transition="cut")

    # ================================================================== N. this is Mallow
    S0 = q["store"].start - 0.36
    MN, ONEOF, YOUNG = q["mallow"].word("Mallow"), q["mallow"].word("one"), q["mallow"].word("few")

    def s_mallow(c, t, ctx):
        cam = framed(lerp(2.35, 2.0, ease(prog(t, ONEOF - 0.3, ONEOF + 0.5))), 540, 1318, sy=1090)
        c.save()
        cam.apply(c)
        nest_back(c, t)
        owl(c, t, head=(0, 62), pitch=0.62, look=(0.0, 0.8))
        hop = [math.sin(math.pi * prog(t, ONEOF + 0.15 + 0.22 * j, ONEOF + 0.45 + 0.22 * j)) for j in range(2)]
        chick(c, t, 0, reach=0.9 * hop[0], yaw=0.5 * hop[0], gape=0.7 * hop[0], pitch=-0.35 * hop[0])
        chick(c, t, 2, reach=0.9 * hop[1], yaw=-0.5 * hop[1], gape=0.7 * hop[1], pitch=-0.35 * hop[1])
        yawn = window(t, YOUNG - 0.1, YOUNG + 1.2, 0.35, 0.4)
        chick(c, t, 1, yaw=0.35 * math.sin(t * 1.3) * (1 - yawn), gape=yawn, pitch=-0.35 * yawn, reach=0.25 * yawn + 0.3 * window(t, MN, MN + 0.7, 0.2, 0.3), lean=0.05 * math.sin(t * 1.7))
        scenery.nest_front(c)
        c.restore()
        tx_, ty_ = cam.screen(540, FLOOR + 30 - 128 * NS)
        tag(c, "Mallow", tx_, ty_, window(t, MN + 0.02, MN + 2.75, 0.25, 0.2), sub="owl chick")

    tl.add(s_mallow, M0, S0 + 0.05, transition="cut")

    # ================================================================== N. the pantry, the maggots, the harm (one camera)
    R0 = q["ramen"].start - 0.42
    G0, HM0 = q["maggots"].start - 0.30, q["harm"].start
    PAN, BAD, MAGS, FLIES = q["store"].word("pantry"), q["maggots"].word("bad"), q["maggots"].word("maggots"), q["maggots"].word("flies")
    EAT, HARM = q["harm"].word("eat"), q["harm"].word("harm")
    cam_n = keyed_cam([(S0, 1.05, 480, 1150), (G0 - 0.1, 1.18, 430, 1200), (G0 + 0.9, 2.55, 222, 1392), (HARM - 0.75, 2.9, 226, 1404), (HARM - 0.05, 2.25, 540, 1350), (R0, 2.4, 540, 1350)])
    r = rng(6)
    crowd = [(r.uniform(112, 318), FLOOR + r.uniform(8, 84), r.uniform(-0.5, 0.5) + (math.pi if j % 2 else 0), r.uniform(0, 5)) for j in range(13)]
    strays = [(-250, 446, FLOOR + 52, 0.05), (-250, 506, FLOOR + 46, -0.10), (260, 634, FLOOR + 52, math.pi), (210, 600, FLOOR + 68, math.pi + 0.1), (-160, 470, FLOOR + 80, 0.0)]

    def s_food(c, t, ctx):
        c.save()
        cam_n(t).apply(c)
        nest_back(c, t)
        hurt = ease(prog(t, HARM - 0.15, HARM + 0.35))
        see = ease(prog(t, S0, PAN)) * (1 - ease(prog(t, HARM - 0.9, HARM - 0.2)))
        owl(c, t, head=(-18 * see, 22 + 40 * hurt), yaw=-0.45 * see, pitch=0.30 + 0.30 * hurt, look=(-0.5 * see - 0.1 * hurt, 0.6 + 0.4 * hurt))
        drops = tuple(prog(t, PAN - 0.45 + 0.20 * j, PAN + 0.10 + 0.20 * j) for j in range(3))
        rot = ease(prog(t, BAD - 0.5, BAD + 0.9))
        larder(c, t, drops, rot, 0.95 * prog(t, EAT - 0.3, HARM))
        art.smell(c, t, 222, FLOOR - 24, 150, ease(prog(t, BAD - 0.1, BAD + 0.4)), n=4, gap=44)
        for j, (x, y, a, ph) in enumerate(crowd):
            k = ease(prog(t, MAGS - 0.35 + 0.07 * j, MAGS + 0.10 + 0.07 * j))
            if k > 0.01:
                art.maggot(c, x + 7 * math.sin(t * 1.3 + ph), y + 14 * (1 - k), 31 * k, a + 0.25 * math.sin(t * 1.7 + ph), t + ph, mouth=1.0)
        # a fly: she walks over the fish, and lifts off on "flies"
        came = ease(prog(t, BAD - 0.65, BAD - 0.1))
        gone = ease(prog(t, FLIES + 0.45, FLIES + 1.2))
        if came > 0:
            fx = lerp(60, 214, came) + 26 * math.sin((t - BAD) * 0.9) * came + 190 * gone
            fy = lerp(FLOOR - 190, FLOOR - 22, came) - 260 * gone
            air = max(1 - came, gone, 0.75 * window(t, FLIES - 0.05, FLIES + 0.5, 0.1, 0.2))
            art.fly(c, fx, fy + 3 * math.sin(t * 30) * air, 0.78, 1.2 + 0.5 * math.sin(t * 1.1) - 0.8 * gone, t, buzz=air, alpha=1 - gone)
        shiver = hurt * 2.2 * math.sin(t * 46) * window(t, HARM - 0.1, R0, 0.1, 0.4)
        for i in (0, 2):
            chick(c, t, i, hunch=0.6 * hurt, dx=0.5 * shiver + (-10 if i == 0 else 10) * hurt)
        chick(c, t, 1, hunch=hurt, dx=shiver + 8 * hurt, yaw=lerp(0.2 * math.sin(t), -0.45, hurt), pitch=0.30 * hurt, lean=0.10 * hurt)
        scenery.nest_front(c, 650, FLOOR + 18, 330, n=34)
        for j, (dx, x, y, a) in enumerate(strays):            # some creep up to Mallow
            u = ease(prog(t, HARM - 1.0 + 0.10 * j, HARM + 0.55 + 0.12 * j))
            if u > 0.01:
                art.maggot(c, x + dx * (1 - u), y, 31, a, t * 1.3 + j, mouth=1.0)
        c.restore()

    tl.add(s_food, S0, R0 + 0.05, transition="cut")

    # ================================================================== C. this is Ramen
    U0 = q["under"].start - 0.36
    RN, LACE = q["ramen"].word("Ramen"), q["ramen"].word("shoelace")
    RW = 22.0
    bend = lambda x, y, rr, a0, a1: [(x + rr * math.cos(a0 + (a1 - a0) * k / 8), y + rr * math.sin(a0 + (a1 - a0) * k / 8)) for k in range(9)]
    r_path = _spline([(-2300, 1040), (-900, 1030), (-200, 1050), (200, 1030), (480, 1046)] + bend(740, 945, 90, math.pi / 2, -math.pi / 2) + [(540, 846)] + bend(330, 770, 80, math.pi / 2, 1.5 * math.pi) + [(520, 702), (650, 676), (780, 684)], 8)
    r_tot = path_len(r_path)

    def s_ramen(c, t, ctx):
        card(c)
        c.save()
        z = lerp(1.0, 1.06, prog(t, R0, U0))
        c.translate(540, 900)
        c.scale(z, z)
        c.translate(-540, -900)
        d = lerp(r_tot * 0.44, r_tot, 1 - (1 - prog(t, R0 - 0.25, RN + 0.95)) ** 2.4)
        pts, _, _ = crawl(r_path, d, 89 * RW, 150)
        pts = wiggle(pts, t, 7, 5, 3.0)
        ramen.draw(c, st, pts, RW, shadow=0.14, look=(0.4 * math.sin(t * 1.3), 0.0), happy=0.9, blink=eyelid(t, 1.4, 2.6) > 0.5)
        k = ease(prog(t, LACE - 0.75, LACE - 0.05))
        if k > 0:
            art.shoelace(c, [(x + 1100 * (1 - k), y) for x, y in ((250, 1180), (400, 1205), (560, 1172), (720, 1204), (840, 1184))], RW)
        c.restore()
        tag(c, "Ramen", 660, 628, window(t, RN + 0.02, RN + 2.45, 0.25, 0.2), sub="Texas blind snake")
        label(c, "4 to 5 millimeters thick", CX, 420, ease(prog(t, RN + 1.5, RN + 1.75)), size=45)
        c.restore()

    tl.add(s_ramen, R0, U0 + 0.05, transition="cut")

    # ================================================================== G. under the ground, and up
    B0 = q["grab"].start - 0.36
    A0 = q["alive"].start - 0.40
    GS = 1.7
    GW, GL = ramen.HALF * GS, ramen.LEN * GS
    down = _spline(TUNNEL[::-1] + [(680, 1338), (760, 1350), (838, 1330)], 10)
    meal = lambda d: crawl(down, d, 1, 2)[0][0]
    d_room = path_len(_spline(TUNNEL[::-1] + [(680, 1338)], 10))
    EATS, YNG, TERM = q["under"].word("eats"), q["under"].word("young"), q["under"].word("termites")
    r = rng(3)
    brood = [(ROOM_x, ROOM_y, r.uniform(0, TAU), r.uniform(0, 4)) for ROOM_x, ROOM_y in
             ((700, 1326), (790, 1356), (628, 1400), (668, 1392), (716, 1400), (760, 1392), (806, 1384), (846, 1362), (742, 1290), (796, 1300), (690, 1278), (848, 1318))]

    def bites(t):
        """0..1 mouth, and when each of the first two is swallowed."""
        return max(window(t, EATS - 0.05, EATS + 0.32, 0.14, 0.12), window(t, TERM - 0.05, TERM + 0.32, 0.14, 0.12))

    def s_under(c, t, ctx):
        c.save()
        framed(lerp(2.1, 2.45, ease(prog(t, U0, TERM))), lerp(540, 690, ease(prog(t, U0 + 0.2, EATS))), 1325, sy=1080).apply(c)
        paint(c, scenery.ground())
        d = keyed([(U0 - 0.2, d_room - 330), (EATS - 0.1, d_room + 2), (EATS + 0.15, d_room + 12), (YNG + 0.3, d_room + 18), (TERM + 0.05, d_room + 98), (B0, d_room + 104)], t)
        for j, (x, y, a, ph) in enumerate(brood):
            if j < 2:                                         # the two he eats lie right in front of his mouth
                tm = (EATS + 0.12, TERM + 0.12)[j]
                if t >= tm:
                    continue
                x, y = meal((d_room + 34, d_room + 126)[j])
                (art.grub if j == 0 else art.termite)(c, x, y, GS * 0.62 * (1 - 0.6 * ease(prog(t, tm - 0.14, tm))), (0.3, 2.9)[j], t + ph)
            elif j in (4, 7, 10):
                art.termite(c, x + 10 * math.sin(t * 2.0 + ph), y, GS * 0.62, a + 0.4 * math.sin(t * 1.5 + ph), t + ph)
            else:
                art.grub(c, x, y, GS * 0.62, a + 0.12 * math.sin(t * 1.5 + ph), t + ph)
        pts, _, _ = crawl(down, d, GL, 120)
        ramen.draw(c, st, wiggle(pts, t, 5, 4, 5.0, 120), GW, gape=bites(t), happy=0.9)
        c.restore()

    tl.add(s_under, U0, B0 + 0.05, transition="cut")

    UPW, GRAB = q["grab"].word("up"), q["grab"].word("grabs")
    up = _spline([(700, 1350), (640, 1352)] + TUNNEL + [(505, 908), (560, 914), (640, 918), (720, 915), (800, 918), (900, 916)], 10)
    d_top = path_len(_spline([(700, 1350), (640, 1352)] + TUNNEL, 10))
    CXG, CS = 500, 1.7
    in_hole = _spline([(700, 1350), (640, 1352)] + TUNNEL + [(500, 914)], 10)
    d_hole_top = path_len(in_hole)
    FOOT = 116 * CS                                           # how far below the middle of her body her stretched feet are

    def s_grab(c, t, ctx):
        c.save()
        framed(keyed([(B0, 1.75), (UPW - 0.2, 1.55), (GRAB - 0.4, 1.14), (A0, 1.08)], t), keyed([(B0, 500), (GRAB - 0.4, 560)], t), keyed([(B0, 1010), (GRAB - 0.4, 800), (A0, 740)], t), sy=1060).apply(c)
        paint(c, scenery.ground())
        d = keyed([(B0 - 0.1, d_top - 190), (UPW + 0.1, d_top + 30), (GRAB, d_top + 205)], t)
        ps, _, _ = crawl(up, d, GL, 110)
        come = GRAB - 1.05
        if t < GRAB:
            u = prog(t, come, GRAB)
            x, y, s = lerp(1150, CXG, 1 - (1 - u) ** 1.5), lerp(190, SURF - FOOT, ease(u) ** 1.15), lerp(0.95, CS, ease(u))
            bank = -0.26 * (1 - ease(u))
        else:
            u = prog(t, GRAB + 0.10, A0 + 0.1)
            x, y, s = lerp(CXG, 470, ease(u)), SURF - FOOT - 700 * u ** 1.35, CS * lerp(1, 0.92, u)
            bank = -0.14 * math.sin(math.pi * u)
        if t >= GRAB:                                         # pulled out of the ground and up, held in one foot
            beat = (t - GRAB) * 2.7 + 0.05
            bob = -14 * math.sin(TAU * beat)
            hx, hy = x + 32 * s * math.cos(bank) - 112 * s * math.sin(bank), y + bob * s + 112 * s * math.cos(bank) + 32 * s * math.sin(bank)
            k = ease(prog(t, GRAB, GRAB + 0.3))
            rope = in_hole + [(hx, hy)]                       # what is behind her foot still runs down to the hole and along the tunnel
            held = d_hole_top + math.dist(in_hole[-1], (hx, hy))
            loose = ease(clamp((held - d_hole_top - 0.35 * GL) / (0.6 * GL)))
            out = []
            for i, p in enumerate(ps):
                v = i / (len(ps) - 1) - 0.23                  # before 0 the head end, after 0 the tail end
                L = abs(v) * GL
                if v < 0:
                    g = (hx + 0.74 * L + 10 * math.sin(t * 9 + L * 0.02), hy + 0.50 * L - 0.0030 * L * L + 22 * (L / 200) * math.sin(t * 8 + 2))
                else:
                    g = crawl(rope, held - L, 1, 2)[0][0]
                    sway = 26 * loose * min(1, L / 160) * math.sin(L * 0.018 - t * 9)
                    g = (lerp(g[0], hx - 0.06 * L, loose) + sway, lerp(g[1], hy + 0.92 * L, loose))
                out.append((lerp(p[0], g[0], k), lerp(p[1], g[1], k)))
            ps = out
        mine = lambda: ramen.draw(c, st, ps if t >= GRAB else wiggle(ps, t, 5 if t < UPW else 7, 4, 6.0), GW, happy=0.6 if t < GRAB - 0.3 else -0.6, gape=0.8 * window(t, GRAB - 0.3, GRAB + 0.7, 0.2, 0.2))
        if t < come + 0.02:
            mine()
        else:
            page = c.get_matrix()

            def grip(cc):                                     # in front of her tail, under her toes
                cc.set_matrix(page)
                mine()
            chestnut.fly(c, st, x, y, s, beat=(t - GRAB) * (2.2 if t < GRAB else 2.7) + 0.05, glide=0.6 * (1 - ease(prog(t, come + 0.3, GRAB - 0.3))) if t < GRAB else 0.0, bank=bank, grip=grip,
                         feet=ease(prog(t, come + 0.35, GRAB - 0.15)), phase=t, look=(0.2, 0.9 if t < GRAB + 0.3 else 0.2), pitch=0.3 * ease(prog(t, come, GRAB)) * (1 - ease(prog(t, GRAB + 0.2, GRAB + 0.6))))
        scenery.ground_grass(c, t)
        c.restore()

    tl.add(s_grab, B0, A0 + 0.05, transition="cut")

    # ================================================================== N. dead, usually; Ramen arrives alive
    W0 = q["some"].start - 0.38
    DEAD, RAM, ALIVE = q["alive"].word("dead"), q["alive"].word("Ramen"), q["alive"].word("alive")
    RC = RAM - 0.10

    def s_dead(c, t, ctx):
        c.save()
        framed(lerp(1.5, 1.62, prog(t, A0, RC)), 474, 1230, sy=1060).apply(c)
        nest_back(c, t)
        larder(c, t, (1, 0, 0), 0.0)
        go = DEAD - 0.42
        lean = ease(prog(t, A0 + 0.5, go)) * (1 - 0.6 * ease(prog(t, DEAD + 0.1, DEAD + 0.5)))
        hd, yaw, pitch = (-62 * lean, 92 * lean), -0.42 * lean, 0.45 * lean
        bx, by = chestnut.beak_world(540, FLOOR, NS, hd, yaw, pitch)
        held = t < go

        def limp(cc):
            cc.save()
            cc.rotate(0.10 * math.sin(t * 2.4))
            art.moth(cc, 0, 18, 0.95, 0.0, 0.85)
            cc.restore()
        owl(c, t, head=hd, yaw=yaw, pitch=pitch, look=(-0.4 * lean, 0.6 * lean), gape=0.5 * window(t, go - 0.05, go + 0.35, 0.08, 0.2), hold=None)
        chick(c, t, 0, reach=0.7 * lean, gape=0.8 * lean, pitch=-0.4 * lean, dx=24)
        chick(c, t, 2)
        chick(c, t, 1, reach=0.4 * lean, gape=0.6 * lean, pitch=-0.3 * lean)
        if held:
            c.save()
            c.translate(bx, by)
            c.scale(NS, NS)
            limp(c)
            c.restore()
        else:
            u = prog(t, go, go + 0.36)
            y = lerp(by + 18 * NS, FLOOR + 50, u * u) - 12 * math.sin(math.pi * prog(t, go + 0.36, go + 0.56))
            art.moth(c, lerp(bx, 268, u), y, 0.95 * NS, lerp(0.1, 0.55, u), lerp(0.85, 0.25, u))
        scenery.nest_front(c, 650, FLOOR + 18, 330, n=34)
        c.restore()

    tl.add(s_dead, A0, RC + 0.05, transition="cut")

    def s_alive(c, t, ctx):
        c.save()
        framed(lerp(2.05, 2.3, ease(prog(t, RC, W0))), 556, 1060, sy=1010).apply(c)
        nest_back(c, t)
        k = ease(prog(t, ALIVE - 0.15, ALIVE + 0.2))
        owl(c, t, look=(0.55 + 0.2 * math.sin(t * 7), 0.75), roll=0.06 * math.sin(t * 5.0) * (0.5 + k), blink=0.35 * k + 0.6 * eyelid(t, 0.2, 2.1), tuft=lerp(0.9, 0.55, k), **coil(t * 1.15, 1.35, 0.5))
        c.restore()

    tl.add(s_alive, RC, W0 + 0.05, transition="cut")

    # ================================================================== N. some get eaten; Ramen digs in
    N0 = q["finds"].start - 0.38
    EATEN, BUT, FREE, DIGS = q["some"].word("eaten"), q["some"].word("But"), q["some"].word("free"), q["some"].word("digs")
    K1 = BUT - 0.16

    def s_eaten(c, t, ctx):
        c.save()
        framed(lerp(2.3, 2.55, prog(t, W0, K1)), 404, 1335, sy=1040).apply(c)
        nest_back(c, t)
        owl(c, t, head=(-24, 48), yaw=-0.35, pitch=0.5, look=(-0.4, 0.8))
        left = 1 - ease(prog(t, W0 + 0.35, min(EATEN + 0.45, K1 - 0.12)))
        bob = window(t, EATEN, EATEN + 0.45, 0.1, 0.25)

        def noodle(cc):
            ln = 250 * left
            if ln < 10:
                return
            lie = _spline([(0, -4), (-1, 14), (-5, 36), (-13, 58), (-30, 72), (-56, 72), (-84, 76), (-112, 70), (-142, 76), (-200, 72)], 8)
            ps, _, _ = crawl(lie, ln, ln, 70)
            ps = [(x + 4 * math.sin(t * 13 - 0.09 * y) * clamp(abs(y) / 20), y + 3 * math.sin(t * 10 + x * 0.10)) for x, y in ps[::-1]]
            ramen.draw(cc, st, ps, ramen.HALF, head=False, eyes=False, other=OTHER_A)
        chick(c, t, 2)
        chick(c, t, 1, yaw=-0.5, reach=0.2)
        chick(c, t, 0, yaw=0.10, gape=0.50 * (left > 0.08), pitch=-0.10 - 0.30 * bob, reach=0.35 + 0.4 * bob, hold=noodle if left > 0.08 else None, lean=0.04 * math.sin(t * 9) * left)
        scenery.nest_front(c, n=50)
        c.restore()

    tl.add(s_eaten, W0, K1 + 0.05, transition="cut")

    hd_f = (26.0, 78.0)
    BXF, BYF = chestnut.beak_world(540, FLOOR, NS, hd_f, 0.12, 0.4)
    HOLEX, HOLEY = 560, FLOOR + 106
    esc = _spline([(BXF, BYF), (BXF + 8, BYF + 50), (606, FLOOR - 90), (614, FLOOR - 10), (636, FLOOR + 46), (700, FLOOR + 62), (770, FLOOR + 58), (806, FLOOR + 80), (776, FLOOR + 104), (706, FLOOR + 100), (636, FLOOR + 112), (HOLEX + 22, FLOOR + 92), (HOLEX, HOLEY), (HOLEX, HOLEY + 900)], 12)
    d_hole = path_len(_spline([(BXF, BYF), (BXF + 8, BYF + 50), (606, FLOOR - 90), (614, FLOOR - 10), (636, FLOOR + 46), (700, FLOOR + 62), (770, FLOOR + 58), (806, FLOOR + 80), (776, FLOOR + 104), (706, FLOOR + 100), (636, FLOOR + 112), (HOLEX + 22, FLOOR + 92), (HOLEX, HOLEY)], 12))
    NL = ramen.LEN * NS

    def s_free(c, t, ctx):
        slip = FREE - 0.12
        c.save()
        framed(keyed([(K1, 1.66), (slip, 1.72), (DIGS, 1.72), (N0, 1.95)], t), keyed([(K1, 570), (DIGS, 580)], t), keyed([(K1, 1080), (slip, 1100), (DIGS, 1180), (N0, 1235)], t), sy=875).apply(c)
        nest_back(c, t)
        on = t < slip
        kw = coil(t * 1.35, 1.7, 0.4) if on else {}
        spot = []
        if on:                                                # his loose ends hang in front of the chicks: drawn again after them, at the same place
            again = kw["hold"]
            kw["hold"] = lambda cc: (spot.append(cc.get_matrix()), again(cc))
        down_ = ease(prog(t, K1 - 0.1, slip - 0.1))
        owl(c, t, head=(hd_f[0] * down_, hd_f[1] * down_), yaw=0.12 * down_, pitch=0.4 * down_, roll=0.07 * math.sin(t * 9) * on, look=(0.3, 0.9),
            gape=0.55 * window(t, slip - 0.05, slip + 0.7, 0.08, 0.3), blink=0.9 * window(t, slip - 0.30, slip - 0.08, 0.06, 0.06), **kw)
        chick(c, t, 0)
        chick(c, t, 2, yaw=-0.3, hunch=0.4 * window(t, slip + 0.2, slip + 1.0, 0.2, 0.3))
        chick(c, t, 1, yaw=0.3, reach=0.3 * window(t, slip + 0.3, DIGS + 0.8, 0.2, 0.3))
        if spot:
            c.save()
            c.set_matrix(spot[0])
            again(c)
            c.restore()
        scenery.nest_front(c, n=50)
        ellipse(c, HOLEX, HOLEY - 2, 21, 8, 0)
        c.set_source_rgba(0.10, 0.06, 0.08, 0.85 * ease(prog(t, DIGS - 0.35, DIGS)))
        c.fill()
        if not on:
            d = keyed([(slip, 60), (slip + 0.50, 400), (DIGS + 0.05, d_hole), (N0 + 0.15, d_hole + NL * 0.86)], t)
            ps, head, tail = crawl(esc, d, NL, 120, 0.0, d_hole)
            k = ease(prog(t, slip, slip + 0.34))
            if k < 1:                                         # the loops slide off her beak and he straightens out
                whole = ramen.coil_on(0, -15, 17, ramen.HALF, t * 1.35, swing=1.7)[0]
                line = ramen.on_path(esc, d, NL, 120)
                ps = []
                for i in range(120):
                    q = whole[int(i * (len(whole) - 1) / 119)]
                    kk = clamp(k * 1.5 - 0.5 * i / 119)
                    ps.append((lerp(BXF + NS * q[0], line[i][0], kk), lerp(BYF + NS * q[1], line[i][1], kk)))
                head, tail = True, True
            if len(ps) > 4:
                ramen.draw(c, st, wiggle(ps, t, 4, 4, 9.0, 120), ramen.HALF * NS, head=head, tail=tail, eyes=head, happy=0.8, shadow=0.2)
        for j in range(9):                                    # crumbs thrown out as he digs
            t0 = DIGS + 0.05 + 0.11 * j
            u = prog(t, t0, t0 + 0.45)
            if 0 < u < 1:
                a = -math.pi * (0.2 + 0.6 * ((j * 0.618) % 1))
                scenery.chip(c, HOLEX + 62 * math.cos(a) * u, HOLEY + 70 * math.sin(a) * u + 85 * u * u, 8, 4, 5 * u + j, hexc(scenery.CHIPS[j % 5]))
        scenery.nest_front(c, HOLEX, HOLEY + 12, 34, n=9, seed=2)
        c.restore()

    tl.add(s_free, K1, N0 + 0.05, transition="cut")

    # ================================================================== M. down in the mess: maggots
    T0 = q["study"].start - 0.40
    FM, USUAL = q["finds"].word("maggots"), q["finds"].word("usual")
    MW = 14.5
    ML = 89 * MW

    def above(c, t, hunch=0.0):
        paint(c, scenery.mess())
        for i, x in ((0, 250), (2, 830), (1, 540)):
            mallow.draw(c, st, x, TOPL + 12, 3.1 * (1.0 if i == 1 else 0.95), curl=i == 1, seed=CHICKS[i][3], phase=t + i * 2, yaw=0.35 * math.sin(t * 0.7 + i * 2), pitch=0.15 + 0.1 * math.sin(t + i), shadow=0.2)
        scenery.mess_top(c)

    def grub_meal(c, t, path, meals, others, d_keys, seed=0, other=None, w=MW, ml=ML):
        """One snake on its path eating the maggots in `meals` = [(time, distance along the path)]."""
        for j, (tm, dm) in enumerate(meals):
            if t < tm:
                (x, y) = crawl(path, dm + 26, 1, 2)[0][0]
                pull = ease(prog(t, tm - 0.16, tm))
                art.maggot(c, x + 4 * math.sin(t * 3 + j), y, 72 * (1 - 0.55 * pull), 0.5 * math.sin(t * 1.5 + j) + j, t + j, mouth=1.0)
        for j, (x, y, a) in enumerate(others):
            art.maggot(c, x + 8 * math.sin(t * 1.1 + j), y + 4 * math.sin(t * 1.7 + j), 72, a + 0.3 * math.sin(t * 1.3 + j), t + 0.7 * j, mouth=1.0)
        d = keyed(d_keys, t)
        ps, _, _ = crawl(path, d, ml, 150, 0.0)
        if len(ps) > 5:
            g = max([window(t, tm - 0.24, tm + 0.14, 0.14, 0.10) for tm, _ in meals] + [0.0])
            ramen.draw(c, st, wiggle(ps, t, 7, 5, 5.0, 150), w, gape=g, happy=1.0, blink=eyelid(t, seed, 2.7) > 0.5, other=other)

    f_path = _spline([(150, TOPL + 34), (210, 1060), (330, 1120), (300, 1215), (200, 1290), (290, 1372), (450, 1340), (520, 1240), (600, 1180), (720, 1190), (800, 1262), (760, 1350), (660, 1372)], 12)
    f_tot = path_len(f_path)
    f_at = [path_len(_spline([(150, TOPL + 34), (210, 1060), (330, 1120), (300, 1215), (200, 1290), (290, 1372), (450, 1340), (520, 1240), (600, 1180)][:n], 12)) for n in (9,)][0]

    def s_finds(c, t, ctx):
        c.save()
        framed(lerp(1.0, 1.28, ease(prog(t, N0 + 0.1, USUAL))), 540, 1130, sy=1160).apply(c)
        above(c, t)
        m1, m2 = FM + 0.28, USUAL + 0.18
        grub_meal(c, t, f_path, [(m1, f_at), (m2, f_tot - 40)], [(390, 1180, 0.4), (170, 1180, 2.6), (880, 1150, 1.0), (560, 1350, 3.3), (900, 1340, 0.2)],
                  [(N0 - 0.35, 80), (m1, f_at), (m1 + 0.25, f_at + 10), (m2, f_tot - 40), (T0, f_tot - 10)])
        c.restore()

    tl.add(s_finds, N0, T0 + 0.05, transition="cut")

    # ================================================================== C. fourteen nests in Texas
    V0 = q["result"].start - 0.34
    FOUND, FOURT = q["study"].word("found"), q["study"].word("fourteen")
    boxes = []
    for row, n in enumerate((3, 4, 4, 3)):
        for i in range(n):
            boxes.append((540 + (i - (n - 1) / 2) * 212, 542 + 212 * row))

    def s_study(c, t, ctx):
        card(c)
        c.save()
        z = lerp(0.98, 1.05, prog(t, T0, V0))
        c.translate(540, 800)
        c.scale(z, z)
        c.translate(-540, -800)
        for i, (x, y) in enumerate(boxes):
            t0 = lerp(T0 + 0.05, FOURT - 0.10, i / 13)
            k = prog(t, t0, t0 + 0.32)
            hop = 8 * math.sin(math.pi * prog(t, FOURT + 0.1 + 0.03 * i, FOURT + 0.45 + 0.03 * i))
            art.nest_box(c, st, x, y - hop, 1.10, t, i, back_out(k) if k > 0.01 else 0.0)
        c.restore()
        label(c, "more than 70 nest boxes checked near Waco", CX, 364, ease(prog(t, T0 + 0.15, T0 + 0.4)), size=36)
        c.restore()

    tl.add(s_study, T0, V0 + 0.05, transition="cut")

    # ================================================================== C. grew faster, more survived
    P0 = q["think"].start - 0.40
    FAST, SURV = q["result"].word("faster"), q["result"].word("survived")
    seats = [(-118, 0), (0, 0), (118, 0), (-118, 1), (0, 1), (118, 1)]
    lost = ((1, 5), (3,))

    def s_result(c, t, ctx):
        card(c)
        c.save()
        z = lerp(0.97, 1.0, prog(t, V0, P0))
        c.translate(540, 800)
        c.scale(z, z)
        c.translate(-540, -800)
        for side, x0 in enumerate((292, 788)):
            c.save()                                          # each nest: a round hollow with litter
            rounded_rect(c, x0 - 234, 478, 468, 660, 96)
            c.set_source_rgba(*hexc("#2e211b"))
            c.fill()
            rounded_rect(c, x0 - 226, 486, 452, 644, 88)
            c.clip()
            c.set_source_rgba(*hexc("#75697f"))
            c.paint()
            for yy in (800, 1040):
                c.rectangle(x0 - 240, yy, 480, 60 if yy == 800 else 260)
                c.set_source_rgba(*hexc("#8a6b58"))
                c.fill()
                scenery.nest_front(c, x0, yy + 8, 225, n=34, seed=side + yy)
            if side:
                for j, (sx, yy, oth) in enumerate(((-150, 838, None), (-60, 1094, OTHER_B))):
                    ramen.draw(c, st, ramen.wave(x0 + sx + 250 + 12 * math.sin(t * 1.2 + j), yy, 0.0, 330, 9, 3.2, t * 5 + j), 5.4, scales=False, other=oth, happy=0.9)
            for j, (dx, row) in enumerate(seats):
                x, y = x0 + dx, (812, 1056)[row]
                grow = ease(prog(t, FAST - 0.55 + 0.05 * j, FAST + 0.45 + 0.05 * j))
                s = lerp(1.10, 1.22 if side == 0 else 1.62, grow)
                gone = ease(prog(t, SURV - 0.35 + 0.25 * lost[side].index(j), SURV + 0.15 + 0.25 * lost[side].index(j))) if j in lost[side] else 0.0
                if gone > 0:                                  # an empty place, dotted
                    ellipse(c, x, y - 52, 40, 54, 0)
                    c.set_source_rgba(1, 0.96, 0.88, 0.75 * gone)
                    c.set_line_width(4)
                    c.set_line_cap(1)
                    c.set_dash([2, 13])
                    c.stroke()
                    c.set_dash([])
                if gone < 1:
                    hop = math.sin(math.pi * prog(t, SURV + 0.2 + 0.06 * j, SURV + 0.55 + 0.06 * j)) if side and j not in lost[1] else 0.0
                    mallow.draw(c, st, x, y - 12 * hop, s, curl=(side == 1 and j == 1), seed=3 + 5 * j + side, phase=t + j, yaw=0.35 * math.sin(t * 0.9 + j * 1.9 + side), reach=0.25 * grow * side + 0.4 * hop, alpha=1 - gone, shadow=0.15)
            c.restore()
        c.restore()
        on = ease(prog(t, V0 + 0.1, V0 + 0.35))
        label(c, "without snakes", 292, 400, on, size=45)
        label(c, "with snakes", 788, 400, on, size=45)
        label(c, "simplified", CX, 1210, on, size=36)
        c.restore()

    tl.add(s_result, V0, P0 + 0.05, transition="cut")

    # ================================================================== M. what they think; C. just one study
    E0 = q["mystery"].start - 0.40
    HELP, EATG, STUDY = q["think"].word("helped"), q["think"].word("eating"), q["think"].word("study")
    BC = q["think"].word("It") - 0.08
    tp = [[(60, TOPL + 34), (150, 1050), (270, 1085), (390, 1060), (500, 1120), (600, 1085), (740, 1105)],
          [(1180, 1170), (1020, 1190), (900, 1250), (760, 1225), (620, 1260), (480, 1225), (330, 1262)],
          [(-160, 1330), (40, 1370), (200, 1400), (330, 1370), (480, 1400), (640, 1365), (800, 1395)]]
    tp = [_spline(p, 12) for p in tp]
    tl_ = [path_len(p) for p in tp]

    def s_think(c, t, ctx):
        c.save()
        framed(lerp(1.02, 1.16, ease(prog(t, P0, BC))), 540, 1120, sy=1110).apply(c)
        above(c, t)
        for i, p in enumerate(tp):
            m = [(HELP + 0.15 + 0.3 * i, tl_[i] * 0.62), (EATG + 0.25 + 0.28 * i, tl_[i] - 40)]
            grub_meal(c, t, p, m, [], [(P0 - 0.3, tl_[i] * 0.30), (m[0][0], m[0][1]), (m[0][0] + 0.2, m[0][1] + 8), (m[1][0], m[1][1]), (BC + 0.3, tl_[i] - 20)], seed=i, other=(None, OTHER_A, OTHER_B)[i], w=MW if i == 0 else 13.5, ml=ML)
        c.restore()

    tl.add(s_think, P0, BC + 0.05, transition="cut")

    def s_one(c, t, ctx):
        card(c)
        c.save()
        z = lerp(0.98, 1.03, prog(t, BC, E0))
        c.translate(540, 800)
        c.scale(z, z)
        c.translate(-540, -800)
        x1 = lerp(540, 318, ease(prog(t, STUDY - 0.75, STUDY - 0.30)))      # it makes room for the second one
        for x, t0, sw in ((x1, BC - 0.05, 0.0), (762, STUDY - 0.45, 1.4)):
            k = prog(t, t0, t0 + 0.4)
            art.paper(c, x, 760 + 7 * math.sin(t * 1.6 + sw), 1.62, back_out(k) if k > 0.01 else 0, ang=0.035 * math.sin(t * 1.2 + sw) + (0.03 if sw else -0.03), grey=bool(sw))
        c.restore()
        label(c, "Texas, 1987", x1, 1080, ease(prog(t, BC + 0.25, BC + 0.5)), size=39)
        label(c, "Turkey, 2025", 762, 1080, ease(prog(t, STUDY - 0.15, STUDY + 0.1)), size=39)
        c.restore()

    tl.add(s_one, BC, E0 + 0.05, transition="cut")

    # ================================================================== N. on purpose, or just hard to kill
    L0 = q["leave"].start - 0.42
    PURP, HARD, MYST = q["mystery"].word("purpose"), q["mystery"].word("hard"), q["mystery"].word("mystery")

    def s_mystery(c, t, ctx):
        c.save()
        framed(keyed([(E0, 1.66), (PURP, 1.80), (MYST - 0.3, 1.80), (L0, 1.68)], t), 550, 1080, sy=870).apply(c)
        nest_back(c, t)
        roll = keyed([(E0, 0.0), (PURP - 0.55, 0.0), (PURP, -0.34), (HARD - 0.5, -0.34), (HARD + 0.05, 0.34), (MYST - 0.35, 0.34), (MYST + 0.15, 0.0)], t)
        tug = window(t, HARD - 0.15, HARD + 1.0, 0.15, 0.3)
        owl(c, t, roll=roll, yaw=-0.25 * roll, look=(0.55, 0.75 - 0.5 * ease(prog(t, MYST, MYST + 0.4))), blink=max(eyelid(t, 0.5, 2.9), 0.9 * window(t, MYST + 0.35, MYST + 0.62, 0.08, 0.08)),
            tuft=0.9, **coil(t * (1.0) + 0.35 * math.sin(t * 2) * tug, 1.0 + 0.7 * tug, 0.9))
        for i in (0, 2, 1):
            chick(c, t, i)
        scenery.nest_front(c, n=50)
        c.restore()

    tl.add(s_mystery, E0, L0 + 0.05, transition="cut")

    # ================================================================== O. Mallow leaves; G. Ramen goes home
    Z0 = q["end"].start - 0.42
    WEEKS, LEAVES, RAM2, SOIL = q["leave"].word("weeks"), q["leave"].word("leaves"), q["leave"].word("Ramen"), q["leave"].word("soil")
    OFF, XC = LEAVES - 0.18, RAM2 - 0.26

    MS = 1.5
    KG = mallow.GROWN * MS
    PX = 556                                                  # where she lands, beside her mother
    DOWN = OFF + 0.86

    def s_leave(c, t, ctx):
        c.save()
        framed(lerp(1.14, 1.04, ease(prog(t, L0, OFF + 0.3))), 560, 1000, sy=1080).apply(c)
        paint(c, scenery.oak())
        seen = ease(prog(t, OFF + 0.1, DOWN))
        owl(c, t, 270, BRANCH, 1.4, tail=1.0, shadow=0.0, yaw=lerp(0.55, 0.45, seen), roll=0.08 * math.sin(t * 1.3), turn=0.3, look=(0.7, lerp(-0.5, 0.1, seen)), tuft=0.8)
        if t < OFF:
            lean = ease(prog(t, OFF - 0.55, OFF - 0.05))
            c.save()                                          # she looks out of the hole
            ellipse(c, HOLE[0], HOLE[1], HOLE[2], HOLE[3], 0.04)
            c.clip()
            mallow.draw_grown(c, st, HOLE[0] - 12 * lean, HOLE[1] + 286 * KG + 44 - 22 * lean, MS, shadow=0.0, yaw=lerp(0.35 * math.sin(t * 1.7), -0.4, lean) * (1 - ease(prog(t, OFF - 0.22, OFF - 0.02))), roll=0.10 * math.sin(t * 1.3) * (1 - lean), phase=t, blink=eyelid(t, 1.2, 2.5), look=(-0.5, 0.6))
            c.restore()
        elif t < DOWN:
            u = prog(t, OFF, DOWN)
            x = lerp(HOLE[0] - 12, PX, ease(u) * 0.5 + 0.5 * u) + 16 * math.sin(u * 9) * (1 - u)
            y = lerp(HOLE[1] + 62 * KG + 22, BRANCH - 224 * KG, u ** 1.5) - 60 * math.sin(math.pi * u) + 14 * math.sin(u * 14) * (1 - u)
            mallow.fly_grown(c, st, x, y, MS, beat=(t - OFF) * 3.4 + 0.45, bank=-0.20 * math.sin(u * 8) * (1 - 0.6 * u), spread=lerp(0.3, 1.0, ease(prog(t, OFF, OFF + 0.2))) * lerp(1.0, 0.45, ease(prog(t, DOWN - 0.12, DOWN))),
                             feet=ease(prog(u, 0.4, 0.9)), phase=t, look=(-0.4, 0.5))
        else:
            sway = math.exp(-3.2 * (t - DOWN))                # a little wobbly on her feet
            mallow.draw_grown(c, st, PX, BRANCH, MS, tail=0.7, shadow=0.0, yaw=-0.45 * ease(prog(t, DOWN + 0.1, DOWN + 0.5)), roll=0.22 * math.sin((t - DOWN) * 13) * sway, sq=squash(t, DOWN, 0.4, 0.2), lift=ease(1 - prog(t, DOWN, DOWN + 0.3)),
                              phase=t, blink=eyelid(t, 1.2, 2.5), look=(-0.4, 0.0))
        scenery.leaves(c, t)
        c.restore()
        tag(c, "Mallow", 800, 486, window(t, L0 + 0.15, OFF - 0.05, 0.25, 0.2), sub="first night out")

    tl.add(s_leave, L0, XC + 0.05, transition="cut")

    home = _spline([(152, -500), (156, 100), (157, 300), (151, 620), (177, 800), (258, 912), (330, 920), (400, 912), (448, 914), (476, 934)] + TUNNEL[::-1][1:], 12)
    d_in = path_len(_spline([(152, -500), (156, 100), (157, 300), (151, 620), (177, 800), (258, 912), (330, 920), (400, 912), (448, 914), (476, 934)], 12))

    def s_home(c, t, ctx):
        c.save()
        framed(lerp(1.35, 1.75, ease(prog(t, XC, SOIL + 0.4))), lerp(400, 440, prog(t, XC, SOIL)), keyed([(XC, 820), (SOIL + 0.7, 1080)], t), sy=1060).apply(c)
        paint(c, scenery.ground())
        d = keyed([(XC - 0.3, d_in - 270), (SOIL - 0.35, d_in + 10), (Z0 + 0.2, d_in + 560)], t)
        ps, _, _ = crawl(home, d, GL, 120)
        ramen.draw(c, st, wiggle(ps, t, 6, 4, 6.5, 120), GW, happy=0.9, blink=eyelid(t, 0.9, 2.2) > 0.5)
        scenery.ground_grass(c, t)
        c.restore()

    tl.add(s_home, XC, Z0 + 0.05, transition="cut")

    # ================================================================== the end: arrived like dinner, stayed for dinner
    STAY = q["end"].word("stayed")
    J0 = q["end"].word("and") - 0.14

    def s_arrived(c, t, ctx):
        c.save()
        framed(lerp(1.72, 1.85, prog(t, Z0, J0)), 550, 1130, sy=905).apply(c)
        nest_back(c, t)
        owl(c, t, look=(0.5, 0.7), head=(0, 14), pitch=0.15, **coil(t, 0.8, 0.7))
        for i in (0, 2, 1):
            b = 0.65 + 0.35 * math.sin(t * 9 + i * 2)
            chick(c, t, i, gape=0.9 * b, reach=0.9, pitch=-0.45, yaw=0.1 * (1 - i))
        scenery.nest_front(c, n=50)
        c.restore()

    tl.add(s_arrived, Z0, J0 + 0.05, transition="cut")
    z_path = _spline([(120, TOPL + 34), (200, 1090), (340, 1120), (430, 1210), (330, 1290), (220, 1340), (330, 1396), (470, 1370), (560, 1290), (650, 1250)], 12)
    z_tot = path_len(z_path)

    def s_end(c, t, ctx):
        bite = q["end"].end - 0.20
        c.save()
        framed(lerp(1.12, 1.30, ease(prog(t, J0, Y1))), 540, 1130, sy=1160).apply(c)
        above(c, t)
        grub_meal(c, t, z_path, [(bite, z_tot - 46)], [(860, 1190, 2.8), (840, 1370, 0.5), (470, 1120, 1.2)], [(J0 - 0.2, z_tot - 330), (bite, z_tot - 46), (Y1, z_tot - 30)], seed=1.2)
        c.restore()

    tl.add(s_end, J0, Y1 + 0.05, transition="cut")

    # ================================================================== end card
    def s_card(c, t, ctx):
        card(c)
        ta = ease(prog(t, Y1 + 0.1, Y1 + 0.5))
        owl(c, t, 442, 800, 1.24, roll=0.14 * math.sin(t * 1.1), shadow=0.2)
        mallow.draw(c, st, 716, 806, 1.45, phase=t, yaw=0.3 * math.sin(t * 0.8))
        ramen.draw(c, st, ramen.wave(790, 850 + 2 * math.sin(t * 2), -0.03, 500, 10, 3.2, t * 3.0), 6.2, scales=False, happy=1.0)
        sub = hexc("#8a5a3a")
        tx.center(c, "Megascops asio", CX, 946, 58, INK, alpha=ta, italic=True)
        tx.center(c, "eastern screech owl", CX, 994, 36, sub, alpha=ta * 0.9, italic=True)
        tx.center(c, "Rena dulcis", CX, 1068, 58, INK, alpha=ta, italic=True)
        tx.center(c, "Texas blind snake", CX, 1116, 36, sub, alpha=ta * 0.9, italic=True)
        brand_plate(c, CX, 1235, ease(prog(t, Y1 + 0.2, Y1 + 0.7)))
        c.restore()

    tl.add(s_card, Y1, DUR + 0.1, transition="cut")

    # ================================================================== audio
    moods = [(0.0, "mystery"), (F0, "cozy"), (S0, "playful"), (G0, "mystery"), (R0, "playful"), (U0, "curious"), (B0, "mystery"), (A0, "curious"), (W0, "playful"), (N0, "wonder"),
             (T0, "curious"), (V0, "wonder"), (P0, "cozy"), (BC, "quiet"), (E0, "mystery"), (L0, "wonder"), (Z0, "finale")]
    make_audio = episode_audio(DUR, Q, SCRIPT, SFX, track, moods)
    return tl, ctx, make_audio, Q


def look_times(Q):
    q = Q
    return {
        "teaser": 0.0, "snake": q["hook"].word("snake") + 0.5, "brought": q["hook"].word("home"), "landing": q["chestnut"].start + 0.05, "chestnut": q["chestnut"].word("Chestnut") + 0.5, "pencil": q["chestnut"].end + 0.1,
        "mallow": q["mallow"].word("Mallow") + 0.5, "few_days": q["mallow"].word("few") + 0.4, "pantry": q["store"].end + 0.1, "gone_bad": q["maggots"].word("bad") + 0.5, "maggots": q["maggots"].end - 0.1,
        "eat_food": q["harm"].word("food"), "harm": q["harm"].end + 0.2, "ramen": q["ramen"].word("Ramen") + 1.0, "shoelace": q["ramen"].end + 0.1, "under": q["under"].word("underground"), "termites": q["under"].word("termites") + 0.1,
        "comes_up": q["grab"].word("up") + 0.1, "swoop": q["grab"].word("grabs") - 0.65, "grabs": q["grab"].word("grabs") + 0.02, "carries": q["grab"].end + 0.55, "dead": q["alive"].word("prey"), "dropped": q["alive"].word("dead") + 0.1,
        "alive": q["alive"].end, "eaten": q["some"].word("get"), "free": q["some"].word("free") + 0.2, "digs": q["some"].word("mess"), "finds": q["finds"].word("maggots") + 0.1, "usual": q["finds"].end,
        "study": q["study"].end + 0.1, "faster": q["result"].word("faster") + 0.6, "survived": q["result"].end + 0.4, "think": q["think"].word("eating"), "one_study": q["think"].end, "purpose": q["mystery"].word("purpose") + 0.2,
        "hard": q["mystery"].word("hard") + 0.5, "weeks": q["leave"].word("weeks"), "leaves": q["leave"].word("leaves") + 0.5, "to_soil": q["leave"].word("soil") + 0.1, "arrived": q["end"].word("looking"), "stayed": q["end"].end + 0.2,
        "end_card": q["end"].end + 3.2}


def key_times(Q):
    return list(look_times(Q).values())


def main():
    """`python -m episodes.<pkg>.episode stills|look|render|captions|check` — same as `python -m engine.ep <cmd> <ep>`."""
    from engine.ep import episode_main
    episode_main(__file__)


if __name__ == "__main__":
    main()
