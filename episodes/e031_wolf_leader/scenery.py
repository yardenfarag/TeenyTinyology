"""The places of e031: one wide Yellowstone valley (always the same mountains, pines and steam), at different hours and in summer;
a storm; a rocky cougar ledge; the inside of a cell-sized world; light falling on snow.

valley(c, t, time, scroll=0, steam=1) — time: dawn day dusk night storm summer sunset. scroll = how far we have moved along it (world px at the
wolves' feet); it wraps round, so it can be any number. The feet stand at GROUND (scene y).
tracks(c, x, s, walked, ...) — the prints a walking wolf has already left; trail() = a whole line of prints across the snow.
"""
import math

import cairo

from characters import barley
from characters.pancake import _glow
from engine import backgrounds as bg
from engine.core import TAU, W, clamp, ease, ellipse, hexc, lerp, mix, new_surface, prog, rng
from episodes.e031_wolf_leader.cougar import draw_track

HH = bg.HH
GROUND = 1470
NW, MW = 2400, 1700                              # widths of the near and the middle layer (both wrap round)
TIMES = {
    "dawn": dict(sky=("#8fa3cf", "#d9b8cf", "#fbd9bf", "#fff0d6"), sun=(800, 1010, "#fff0cc"), far=("#8d97bd", "#dfcfe0", "#f9e4da"), hill=("#b9bfd8", "#e7dbe4"), pine=("#4b5a78", "#39485f"),
                 snow=("#fdf1ea", "#eee6ef", "#cdd2e8", "#a9b5d6"), shade="#8fa0cc", sparkle=0.9),
    "day": dict(sky=("#5f9fd6", "#92c2e6", "#c8e2f2", "#eef6f8"), sun=(250, 470, "#fffbe6"), far=("#7f9cc2", "#c9dbee", "#ffffff"), hill=("#c3d5e8", "#eef4fa"), pine=("#3d5c52", "#2e4a45"),
                snow=("#ffffff", "#f1f6fb", "#d5e2f0", "#b3c7de"), shade="#8fb0d4", sparkle=1.0),
    "dusk": dict(sky=("#3d4679", "#83639a", "#e08f84", "#fbc98c"), sun=(270, 1060, "#ffd28a"), far=("#4f5484", "#8f7ea6", "#d9a7ae"), hill=("#7f7ba6", "#b59cb6"), pine=("#37395e", "#2a2c4c"),
                 snow=("#e9c9c6", "#bfaecb", "#8d8fbb", "#6b72a5"), shade="#5b639c", sparkle=0.5),
    "night": dict(sky=("#0f1836", "#1c2a54", "#31457a", "#4c639a"), sun=(800, 560, "#e9eefc"), far=("#27365f", "#4b6193", "#8fa6cf"), hill=("#3b4f80", "#5a73a6"), pine=("#16223f", "#101a32"),
                  snow=("#a9bde2", "#8199c8", "#5c74a8", "#425890"), shade="#34487c", sparkle=0.8),
    "storm": dict(sky=("#8c9cb2", "#a7b4c6", "#c1cbd8", "#d6dde6"), sun=None, far=("#a9b5c7", "#bcc7d6", "#d3dbe6"), hill=("#b9c5d4", "#d3dce7"), pine=("#73849a", "#5f7088"),
                  snow=("#eef2f7", "#dde5ee", "#c2cfde", "#a5b6cb"), shade="#8ea2bd", sparkle=0.0),
    "summer": dict(sky=("#6fb0dd", "#a5d0ea", "#d8ebec", "#f9f3dc"), sun=(820, 520, "#fff8dc"), far=("#7f9bb4", "#a9bfc6", "#e9eff0"), hill=("#8fae7c", "#b4c588"), pine=("#3f6248", "#2f4f3a"),
                   snow=("#c9c274", "#a8ad5c", "#7f8f48", "#5f7238"), shade="#5f7a3c", sparkle=0.0),
}
TIMES["sunset"] = dict(TIMES["dusk"], sky=("#56619c", "#b07fa6", "#f2a67f", "#ffe0a0"), snow=("#fbe0cf", "#e2c3cb", "#b1a4c8", "#858ab8"), sun=(540, 1080, "#ffe6a6"))
_cache = {}


def _ridge(r, n, y0, amp, rough=0.55):
    pts = [0.0, 0.0]
    a = 1.0
    while len(pts) < n:
        out = []
        for p, q in zip(pts, pts[1:]):
            out += [p, (p + q) / 2 + r.uniform(-a, a)]
        pts, a = out + [pts[-1]], a * rough
    return [y0 + amp * p for p in pts]


def pine(c, r, x, y, h, cols, snow=None, lean=0.0):
    """A narrow mountain conifer: drooping tiers of branches, snow lying on them."""
    c.save()
    c.translate(x, y)
    c.rotate(lean)
    n = max(5, int(h / 17))
    col = mix(cols[0], cols[1], r.random())
    ellipse(c, 0, 0, h * 0.05, h * 0.02)
    c.set_source_rgba(*col[:3], 1)
    c.fill()
    for side in (1, 0):                                     # the dark tree, then the lit half
        c.move_to(0, -h)
        w = [h * 0.21 * ((i + 1) / n) ** 0.85 * r.uniform(0.82, 1.12) for i in range(n)]
        for i in range(n):
            yb = -h + h * 0.95 * (i + 1) / n
            c.line_to(w[i], yb + h * 0.015)
            c.line_to(w[i] * 0.52, yb - h * 0.018)
        for i in reversed(range(n)):
            yb = -h + h * 0.95 * (i + 1) / n
            k = -1 if side else -0.05
            c.line_to(w[i] * 0.52 * k, yb - h * 0.018)
            c.line_to(w[i] * k, yb + h * 0.015)
        c.close_path()
        c.set_source_rgba(*(col if side else mix(col, (0, 0, 0), 0.16))[:3], 1)
        c.fill()
    if snow:
        for i in range(n):
            yb = -h + h * 0.95 * (i + 1) / n
            ww = h * 0.21 * ((i + 1) / n) ** 0.85
            for _ in range(2):
                u = r.uniform(-0.85, 0.6)
                ellipse(c, u * ww, yb - h * 0.02 - h * 0.03 * (1 - abs(u)), ww * r.uniform(0.16, 0.34), h * 0.011 + 0.8, 0.35 if u > 0 else -0.35)
                c.set_source_rgba(*snow[:3], r.uniform(0.55, 0.95))
                c.fill()
    c.restore()


def _far(time):
    S = TIMES[time]

    def build():
        s, c = new_surface(W, HH)
        r = rng(3101)
        bg._grad(c, 120, 1200, [(i / 3, q) for i, q in enumerate(S["sky"])])
        c.paint()
        if S["sun"]:
            x, y, col = S["sun"]
            _glow(c, x, y, 760, hexc(col), 0.75)
            _glow(c, x, y, 230, hexc(col), 0.8)
            if time == "night":
                for _ in range(170):
                    c.arc(r.uniform(0, W), r.uniform(120, 1000), r.uniform(0.7, 2.1), 0, TAU)
                    c.set_source_rgba(1, 1, 1, r.uniform(0.3, 0.95))
                    c.fill()
                c.arc(x, y, 62, 0, TAU)
                c.set_source_rgba(*hexc("#fbf8ea")[:3], 1)
                c.fill()
                for dx, dy, q in ((-18, -14, 15), (14, 8, 20), (-10, 24, 10), (26, -22, 8)):
                    c.arc(x + dx, y + dy, q, 0, TAU)
                    c.set_source_rgba(*hexc("#d9d8d4")[:3], 0.55)
                    c.fill()
            elif time in ("day", "summer"):
                c.arc(x, y, 46, 0, TAU)
                c.set_source_rgba(1, 1, 0.95, 0.95)
                c.fill()
        for _ in range(15 if time != "night" else 6):       # long thin clouds
            x, y = r.uniform(-100, W + 100), r.uniform(380, 900)
            for k in range(5):
                ellipse(c, x + r.uniform(-120, 120), y + r.uniform(-9, 9), r.uniform(60, 170), r.uniform(5, 15))
                c.set_source_rgba(1, 1, 1, r.uniform(0.04, 0.13))
                c.fill()
        f = [hexc(q) for q in S["far"]]
        for layer, (y0, amp, seed, k) in enumerate(((1010, 150, 3110, 0.35), (1075, 135, 3131, 0.0))):      # two ranges
            rr = rng(seed)
            ys = _ridge(rr, 120, y0, amp)
            n = len(ys) - 1
            pts = [(-20 + (W + 40) * i / n, min(y0 + 40, q - 60 * math.sin(math.pi * i / n))) for i, q in enumerate(ys)]
            base = mix(f[0], hexc(S["sky"][2]), k)
            c.move_to(-20, 1300)
            for p in pts:
                c.line_to(*p)
            c.line_to(W + 20, 1300)
            c.close_path()
            g = cairo.LinearGradient(0, y0 - 190, 0, 1230)
            g.add_color_stop_rgba(0, *mix(f[1], base, 0.25)[:3], 1)
            g.add_color_stop_rgba(0.55, *base[:3], 1)
            g.add_color_stop_rgba(1, *mix(base, hexc(S["sky"][3]), 0.45)[:3], 1)
            c.set_source(g)
            c.fill_preserve()
            c.save()
            c.clip()
            top = min(q for _, q in pts)
            for i in range(0, n, 1):                        # snow lying down the sunny side of every spur
                x, y = pts[i]
                if y > y0 + 25:
                    continue
                ln = (1 - (y - top) / (y0 + 30 - top)) * rr.uniform(40, 130) + 12
                if time == "summer":
                    ln *= 0.45
                c.move_to(x - 5, y - 3)
                c.line_to(x + 6, y - 2)
                c.line_to(x + rr.uniform(14, 34) + ln * 0.25, y + ln)
                c.line_to(x + rr.uniform(2, 12), y + ln * 0.6)
                c.line_to(x - rr.uniform(4, 16) - ln * 0.12, y + ln * 0.85)
                c.close_path()
                c.set_source_rgba(*mix(f[2], base, k)[:3], 0.62)
                c.fill()
            for _ in range(900):                            # forest on the lower slopes
                x, y = rr.uniform(0, W), rr.uniform(y0 + 5, 1230)
                h = rr.uniform(7, 15)
                c.move_to(x, y - h)
                c.line_to(x + 2.6, y)
                c.line_to(x - 2.6, y)
                c.close_path()
                c.set_source_rgba(*mix(hexc(S["pine"][0]), base, 0.45 + k)[:3], 0.5)
                c.fill()
            c.restore()
        return s
    return bg._cached(("e031far", time), build)


def _mid(time):
    S = TIMES[time]

    def build():
        s, c = new_surface(MW + 4, 520)                          # world y 900 .. 1420
        c.translate(0, -900)
        r = rng(3140)
        h0, h1 = hexc(S["hill"][0]), hexc(S["hill"][1])

        def wave(x, y0, a, p):
            return y0 + a * math.sin(TAU * x / MW * 2 + p) + a * 0.5 * math.sin(TAU * x / MW * 5 + p * 2)
        for y0, a, p, k, hs, n in ((1185, 22, 0.4, 0.5, (40, 80), 110), (1222, 15, 2.0, 0.0, (80, 190), 46)):
            c.move_to(0, 1420)
            for i in range(0, MW + 21, 20):
                c.line_to(i, wave(i, y0, a, p))
            c.line_to(MW + 20, 1420)
            c.close_path()
            g = cairo.LinearGradient(0, y0 - 40, 0, y0 + 90)
            g.add_color_stop_rgba(0, *mix(h1, h0, k)[:3], 1)
            g.add_color_stop_rgba(1, *mix(h0, hexc(S["snow"][0]), 0.5)[:3], 1)
            c.set_source(g)
            c.fill()
            trees = []
            clumps = [r.uniform(0, MW) for _ in range(9 if k else 6)]
            for _ in range(n):
                x = (r.choice(clumps) + r.gauss(0, 70)) % MW
                trees.append((x, wave(x, y0, a, p) + r.uniform(2, 26), r.uniform(*hs)))
            cols = [mix(hexc(q), hexc(S["sky"][2]), 0.42 * k * 2) for q in S["pine"]]
            sn = None if time == "summer" else hexc(S["snow"][0])
            for x, y, h in sorted(trees, key=lambda q: q[1]):
                sd = r.randrange(10 ** 6)
                for dx in (-MW, 0, MW):
                    if -60 < x + dx < MW + 60:
                        pine(c, rng(sd), x + dx, y, h, cols, sn)
        return s
    return bg._cached(("e031mid", time), build)


def _near(time):
    S = TIMES[time]

    def build():
        s, c = new_surface(NW + 4, HH - 1200)
        c.translate(0, -1200)
        r = rng(3150)
        sn = [hexc(q) for q in S["snow"]]
        c.move_to(0, HH)
        for i in range(0, NW + 21, 20):
            c.line_to(i, 1262 + 9 * math.sin(TAU * i / NW * 3) + 5 * math.sin(TAU * i / NW * 7 + 1))
        c.line_to(NW + 20, HH)
        c.close_path()
        g = cairo.LinearGradient(0, 1250, 0, HH)
        for u, q in ((0, sn[0]), (0.18, sn[1]), (0.55, sn[2]), (1, sn[3])):
            g.add_color_stop_rgba(u, *q[:3], 1)
        c.set_source(g)
        c.fill_preserve()
        c.clip()

        def wrap(x, w, fn):
            for dx in (-NW, 0, NW):
                if -w < x + dx < NW + w:
                    fn(x + dx)
        summer = time == "summer"
        for _ in range(90):                                 # wind-blown hollows and crests
            x, y = r.uniform(0, NW), r.uniform(1285, HH)
            k = 0.35 + (y - 1260) / 520
            w, h, a = r.uniform(80, 240) * k, r.uniform(6, 17) * k, r.uniform(-0.05, 0.05)
            col, al = (hexc(S["shade"]), 0.22) if r.random() < 0.6 else (sn[0], 0.45)

            def blob(xx):
                ellipse(c, xx, y, w, h, a)
                c.set_source_rgba(*col[:3], al)
                c.fill()
            wrap(x, 260, blob)
        for _ in range(1500 if summer else 120):            # grass: all over in summer, a few dry tufts through the snow
            x, y = r.uniform(0, NW), 1275 + (HH - 1275) * r.random() ** (1.1 if summer else 0.8)
            if not summer and 1425 < y < 1530:
                y += 120
            k = 0.4 + (y - 1275) / 420
            blades = [(r.uniform(-9, 9) * k, r.uniform(-16, 16) * k, r.uniform(16, 38) * k) for _ in range(5 if summer else 7)]
            col = hexc(r.choice(("#8f9c4c", "#b5b062", "#6f8640", "#cdbd72", "#7d8f46") if summer else ("#b39a6c", "#94805c", "#c9b489")))
            col = mix(col, hexc(S["shade"]), {"night": 0.65, "dusk": 0.45, "sunset": 0.3, "storm": 0.4, "dawn": 0.2}.get(time, 0))

            def tuft(xx):
                for dx, lean, h in blades:
                    c.move_to(xx + dx - 1.4 * k, y)
                    c.curve_to(xx + dx, y - h * 0.5, xx + dx + lean * 0.5, y - h * 0.9, xx + dx + lean, y - h)
                    c.curve_to(xx + dx + lean * 0.5 + 2 * k, y - h * 0.8, xx + dx + 2 * k, y - h * 0.4, xx + dx + 1.4 * k, y)
                    c.set_source_rgba(*col[:3], 0.85)
                    c.fill()
            wrap(x, 60, tuft)
        if summer:
            for _ in range(130):
                x, y = r.uniform(0, NW), r.uniform(1300, HH)
                k = 0.4 + (y - 1275) / 420
                col = hexc(r.choice(("#f4e28a", "#ffffff", "#b79ad6", "#f0c65a")))

                def fl(xx):
                    for a in range(5):
                        c.arc(xx + 3.2 * k * math.cos(a * TAU / 5), y - 24 * k + 3.2 * k * math.sin(a * TAU / 5), 2.4 * k, 0, TAU)
                        c.set_source_rgba(*col[:3], 0.95)
                        c.fill()
                wrap(x, 20, fl)
        else:
            for _ in range(int(700 * S["sparkle"])):
                x, y = r.uniform(0, NW), r.uniform(1275, HH)
                c.arc(x, y, r.uniform(0.7, 2.2), 0, TAU)
                c.set_source_rgba(1, 1, 1, r.uniform(0.4, 1.0))
                c.fill()
        return s
    return bg._cached(("e031near", time), build)


def _tile(c, surf, w, off, y):
    x = -(off % w)
    while x < W + 1:
        c.set_source_surface(surf, x, y)
        c.paint()
        x += w


def mound(c, time, pts):
    """A smooth snowy rise behind the actors: pts = its crest, left to right."""
    S = TIMES[time]
    from characters.ziggy import _smooth
    crest = _smooth(pts, n=10)
    c.move_to(crest[0][0], 1480)
    for p in crest:
        c.line_to(*p)
    c.line_to(crest[-1][0], 1480)
    c.close_path()
    top = min(p[1] for p in pts)
    g = cairo.LinearGradient(0, top, 0, 1480)
    k = (1300 - top) / (1480 - top)
    for u, q, al in ((0, 0, 1), (0.35 * k, 1, 1), (0.85 * k, 2, 1), (k, 1, 1), (1, 1, 0)):      # melts into the near snow: no hard line
        g.add_color_stop_rgba(u, *hexc(S["snow"][q])[:3], al)
    c.set_source(g)
    c.fill()
    r = rng(77)
    for _ in range(16):
        x = r.uniform(pts[0][0], pts[-1][0])
        yy = [p for p in crest if p[0] <= x][-1][1]
        ellipse(c, x, r.uniform(yy + 40, 1330), r.uniform(50, 130), r.uniform(4, 10), 0.10)
        c.set_source_rgba(*hexc(S["shade"])[:3], 0.20)
        c.fill()


def steam(c, t, x, y, s=1.0, a=1.0, n=26, seed=5, col=(1, 1, 1)):
    """A hot spring's steam: puffs that rise, swell, lean with the wind and thin out."""
    for i in range(n):
        u = ((i + 0.5 * math.sin(i * 7.3 + seed)) / n + t * 0.075) % 1.0
        px = x + s * (70 * u ** 1.5 + 16 * math.sin(i * 2.4 + seed + t * 0.5) * (0.3 + u))
        py = y - s * 300 * u
        _glow(c, px, py, s * (18 + 74 * u), col, min(1.0, a * 0.42) * math.sin(math.pi * min(1, u * 1.05)) ** 0.7 * (1 - 0.5 * u))


def valley(c, t, time="day", scroll=0.0, steam_a=1.0):
    bg_s = _far(time)
    c.set_source_surface(bg_s, 0, 0)
    c.paint()
    warm = {"dusk": "#f3c3b4", "sunset": "#ffd9bb", "dawn": "#fff0ea", "night": "#9fb3dc"}.get(time, "#ffffff")
    off = scroll * 0.18
    for i, (x, y, s) in enumerate(((300, 1196, 0.85), (1090, 1190, 0.6))):
        steam(c, t, (x - off) % MW - 60, y, s, 0.95 * steam_a, seed=5 + i * 4, col=hexc(warm))
    _tile(c, _mid(time), MW, off, 900)
    _tile(c, _near(time), NW, scroll, 1200)


def ahead(c, t, time, scroll, seed=7, every=900):
    """Out-of-focus grass and snowy twigs close to the camera, at the very bottom of the picture (they pass a little faster)."""
    off = scroll * 1.35
    cols = ("#7d9048", "#a9aa5c") if time == "summer" else ("#a48c62", "#7f6d50")
    sh = hexc(TIMES[time]["shade"])
    i0 = int(off // every) - 1
    for i in range(i0, i0 + 4):
        r = rng(seed * 1000 + i)
        x0 = i * every + r.uniform(0, 300) - off
        for k in range(16):
            x, h = x0 + r.uniform(-120, 120), r.uniform(110, 250)
            sw = 9 * math.sin(t * 1.3 + k)
            c.move_to(x - 4, HH)
            c.curve_to(x, HH - h * 0.5, x + r.uniform(-20, 30), HH - h * 0.9, x + r.uniform(-30, 60) + sw, HH - h)
            c.line_to(x + 5, HH)
            c.close_path()
            c.set_source_rgba(*mix(hexc(r.choice(cols)), sh, 0.25)[:3], 0.8)
            c.fill()


def tracks(c, x, s, walked, time="day", gait=0, y=GROUND, flip=False, back=5, pup=False, alpha=1.0, lo=-1e9):
    """Prints the wolf standing at x (scale s) has left behind after `walked` local units; none from before it set off (lo, local units)."""
    sh = hexc(TIMES[time]["shade"])[:3]
    for dx, key in barley.prints(walked, gait, pup, back):
        if dx > 60 or dx < lo or dx < -1900 or key[1] == "f":    # the hind paw lands in the front paw's print: one clear print, not two
            continue
        far = key[0] == "f"
        px = x + (-(dx - 34) if flip else dx - 34) * s       # the middle of the paw, not the toe tip
        k, py = s * (0.7 if pup else 1), y + (-15 if far else 3) * s
        draw_track(c, px, py + 2 * k, 1.35 * k, math.pi / 2 * (-1 if flip else 1), 0.52, cat=False, alpha=alpha * 0.95, shade=mix(sh, (0.1, 0.12, 0.3), 0.30))


def path_tracks(c, x, s, walked, D, lift, time="day", y=GROUND, back=5):
    """Like tracks(), for a wolf whose path bends: lift(world x) = how far the ground line has moved there."""
    sh = hexc(TIMES[time]["shade"])[:3]
    for dx, key in barley.prints(walked, 0, False, back):
        if dx > 60 or dx < -1900 or key[1] == "f":
            continue
        px = x + (dx - 34) * s
        draw_track(c, px, y + lift(px + D) + (-13 if key[0] == "f" else 5) * s, 1.35 * s, math.pi / 2, 0.52, cat=False, alpha=0.95, shade=mix(sh, (0.1, 0.12, 0.3), 0.30))


def old_line(c, D, y, time="day", s=0.60, gap=118, alpha=0.55):
    """An older, straight line of wolf prints along y, right across the frame, fixed to the ground (D = distance scrolled)."""
    sh = hexc(TIMES[time]["shade"])[:3]
    for n in range(int((D - 100) // gap), int((D + 1200) // gap) + 1):
        draw_track(c, n * gap - D, y + (-8 if n % 2 else 5), 1.35 * s, math.pi / 2, 0.52, cat=False, alpha=alpha, shade=sh)


_soil = {}


def droppings_close(c):
    """Inside the lens over the droppings: brown, grainy, with bits of hair and plant (pink is only for inside a body)."""
    if "s" not in _soil:
        sf = cairo.ImageSurface(cairo.FORMAT_RGB24, 1080, HH)
        k = cairo.Context(sf)
        k.set_source_rgba(*hexc("#8d6c50")[:3], 1)
        k.paint()
        r = rng(3131)
        for _ in range(900):
            x, y, R = r.uniform(0, 1080), r.uniform(450, 1150), r.uniform(6, 26)
            _glow(k, x, y, R * 1.5, hexc(r.choice(("#6d4f39", "#a98a68", "#7a5a42", "#b99b78"))), r.uniform(0.35, 0.75))
        for _ in range(2600):
            k.arc(r.uniform(0, 1080), r.uniform(450, 1150), r.uniform(1.0, 3.6), 0, 2 * math.pi)
            k.set_source_rgba(*hexc(r.choice(("#4d3626", "#c7ab86", "#5d4330", "#d8c19d")))[:3], r.uniform(0.35, 0.8))
            k.fill()
        k.set_line_cap(cairo.LINE_CAP_ROUND)
        for _ in range(260):
            x, y, a, n = r.uniform(0, 1080), r.uniform(450, 1150), r.uniform(0, 6.3), r.uniform(20, 60)
            k.move_to(x, y)
            k.curve_to(x + n * 0.4 * math.cos(a + 0.5), y + n * 0.4 * math.sin(a + 0.5), x + n * 0.7 * math.cos(a), y + n * 0.7 * math.sin(a), x + n * math.cos(a), y + n * math.sin(a))
            k.set_line_width(r.uniform(1.2, 2.6))
            k.set_source_rgba(*hexc(r.choice(("#3f2c20", "#d9c6a3", "#6b4d36")))[:3], 0.5)
            k.stroke()
        _soil["s"] = sf
    c.set_source_surface(_soil["s"], 0, 0)
    c.paint()


def trail(c, pts, time="day", s=0.3, cat=False, k=1.0, gap=46, alpha=1.0):
    """A line of prints along a path that runs into the distance: pts = [(x, y, size)], k = how much of it is there."""
    sh = hexc(TIMES[time]["shade"])[:3]
    d, n = 0.0, 0
    tot = sum(math.dist(p[:2], q[:2]) for p, q in zip(pts, pts[1:]))
    for p, q in zip(pts, pts[1:]):
        seg = math.dist(p[:2], q[:2])
        u = 0.0
        while u < seg:
            f = u / seg
            z = lerp(p[2], q[2], f)
            if (d + u) / tot > k:
                return
            a = math.atan2(q[1] - p[1], q[0] - p[0])
            side = 7 * z * (1 if n % 2 else -1)
            draw_track(c, lerp(p[0], q[0], f) - math.sin(a) * side, lerp(p[1], q[1], f) + math.cos(a) * side * 0.5, s * z, a + math.pi / 2, 0.45, cat=cat, alpha=alpha, shade=sh)
            u += gap * z
            n += 1
        d += seg


def breath(c, t, x, y, s=1.0, a=1.0, flip=False, every=3.2, off=0.0):
    """A small cloud of breath in the cold, once every few seconds."""
    u = ((t + off) % every) / 1.5
    if u >= 1 or a <= 0:
        return
    f = -1 if flip else 1
    for i in range(4):
        _glow(c, x + f * s * (12 + 52 * u + 9 * i), y + s * (4 - 20 * u - 5 * i), s * (9 + 26 * u + 3 * i), (1, 1, 1), 0.34 * a * math.sin(math.pi * u))


def blizzard(c, t, a=1.0, n=130, seed=3):
    r = rng(seed)
    for i in range(n):
        v, z = r.uniform(520, 900), r.uniform(0.5, 1.5)
        x = W + 80 - (r.uniform(0, W + 200) + v * z * t) % (W + 200)
        y = 180 + (r.uniform(0, 1900) + 190 * z * t) % 1900
        c.move_to(x, y)
        c.line_to(x + 17 * z, y - 5 * z)
        c.set_source_rgba(1, 1, 1, 0.75 * a)
        c.set_line_width(3.2 * z)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()
    for i in range(5):
        x = W + 500 - (t * 330 + i * 420) % (W + 1000)
        _glow(c, x, 1250 + 90 * math.sin(i * 2.2), 420, (1, 1, 1), 0.30 * a, 0.32)


def rock(c, x, y, w, h, time="day", seed=1, st=None, cap=None):
    """A weathered boulder with snow lying on top; (x, y) = the middle of its foot. The top is nearly level at y - h."""
    r = rng(seed)
    summer = time == "summer"
    base = mix(hexc("#8b857f"), hexc(TIMES[time]["shade"]), 0.18 if summer else 0.30)
    pts = [(-0.52, 0.06), (-0.50, -0.45), (-0.43, -0.86), (-0.30, -0.985), (-0.05, -1.0), (0.22, -0.99), (0.40, -0.93), (0.47, -0.55), (0.53, 0.06)]
    pts = [(x + a * w + r.uniform(-0.01, 0.01) * w, y + b * h) for a, b in pts]
    c.save()
    _glow(c, x, y + 6, w * 0.62, hexc(TIMES[time]["shade"]), 0.55, 0.16)
    from engine.core import smooth_path
    smooth_path(c, pts, closed=True)
    g = cairo.LinearGradient(x - w / 2, y - h, x + w * 0.3, y)
    g.add_color_stop_rgba(0, *mix(base, (1, 1, 1), 0.28)[:3], 1)
    g.add_color_stop_rgba(1, *mix(base, (0.1, 0.1, 0.16), 0.42)[:3], 1)
    c.set_source(g)
    c.fill_preserve()
    c.set_source_rgba(*hexc("#3b3536")[:3], 0.9)
    c.set_line_width(4)
    c.stroke_preserve()
    c.clip()
    for _ in range(26):                                     # cracks and flat faces
        px, py = x + r.uniform(-0.5, 0.5) * w, y - r.uniform(0, 0.95) * h
        q = [(px, py)]
        for _k in range(3):
            q.append((q[-1][0] + r.uniform(-34, 34), q[-1][1] + r.uniform(12, 46)))
        c.move_to(*q[0])
        for p in q[1:]:
            c.line_to(*p)
        c.set_source_rgba(*hexc("#3b3536")[:3], r.uniform(0.15, 0.5))
        c.set_line_width(r.uniform(1.5, 4))
        c.stroke()
    for _ in range(60):
        ellipse(c, x + r.uniform(-0.5, 0.5) * w, y - r.uniform(0, 1) * h, r.uniform(6, 30), r.uniform(3, 12), r.uniform(-0.5, 0.5))
        c.set_source_rgba(*(hexc(r.choice(("#c9b98a", "#a8a39c", "#6b6562", "#9aa07c")))[:3]), 0.25)
        c.fill()
    c.restore()
    if not summer:
        sn = hexc(TIMES[time]["snow"][0])
        top = [(-0.50, -0.80), (-0.40, -0.98), (-0.25, -1.06), (0.0, -1.07), (0.25, -1.06), (0.42, -0.99), (0.48, -0.80), (0.38, -0.84), (0.28, -0.74), (0.16, -0.87), (0.02, -0.80), (-0.12, -0.90), (-0.26, -0.78),
               (-0.38, -0.86)]
        smooth_path(c, [(x + a * w, y + b * h) for a, b in top], closed=True)
        c.set_source_rgba(*sn[:3], 1)
        c.fill_preserve()
        c.set_source_rgba(*hexc(TIMES[time]["shade"])[:3], 0.6)
        c.set_line_width(3)
        c.stroke()


def inside_cell(c, t, seed=9):
    """The soft world at Cashew's own size: pale fluid with big round cells drifting far behind."""
    g = cairo.LinearGradient(0, 170, 0, 2090)
    for u, q in ((0, "#f7d9d3"), (0.5, "#efc0bd"), (1, "#d99a9f")):
        g.add_color_stop_rgba(u, *hexc(q)[:3], 1)
    c.set_source(g)
    c.paint()
    r = rng(seed)
    for i in range(15):
        z = r.uniform(0.5, 1.25)
        x = (r.uniform(0, 1500) + t * 13 * z) % 1500 - 210
        y = 260 + r.uniform(0, 1750) + 16 * math.sin(t * 0.5 + i)
        R = 125 * z
        _glow(c, x, y, R * 1.25, hexc("#fff3ee"), 0.35)
        c.arc(x, y, R, 0, TAU)
        c.set_source_rgba(*hexc("#e7a3a4")[:3], 0.30 + 0.12 * z)
        c.fill_preserve()
        c.set_source_rgba(*hexc("#c67f86")[:3], 0.35)
        c.set_line_width(3)
        c.stroke()
        _glow(c, x + R * 0.1, y + R * 0.1, R * 0.45, hexc("#b86f80"), 0.55)
    bg.motes(c, t, n=34, seed=seed, a=0.45)
