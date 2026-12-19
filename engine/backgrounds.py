"""Reusable painted backgrounds (cached). All original, drawn in code.

meadow()       sunny grass field, ground line ~ y 1360
pond(night)    pond seen from its bank: sky, far trees, water (y 820-1240), near bank ground ~ y 1400
underwater()   inside a pond: surface at y ~ 430, light rays, plants on the bottom
parchment()    field-guide paper for diagrams
skin_section() a dog's skin cut open: fur, dermis, fat (with a vein), muscle   (e003)
vessel()       inside a blood vessel; blood_cells() streams the cells per frame (e003)
rainforest()   sunny Costa Rican rainforest edge, open middle (e006)
flower_tube()  inside a firebush flower, magnified; nectar pool at FLOWER_FLOOR; age 0..1 wilts it (e006)
bokeh()        soft out-of-focus forest light for big close-ups (e006)
grassland()    daylight down among the grass blades, soil at GRASS_GROUND (e007; tint the frame for dusk/night)
ant_head()     inside an ant's head, magnified: amber light, muscle bands (e007)
brain_tissue() inside a brain, magnified: soft pink-lilac tissue, branching nerve cells, a capillary (e008)
moss(dry)      down among moss leaves, magnified ~600 px per mm: see-through leaves with visible cells, a leaf
               floor at MOSS_FLOOR; dry=True is the same place dried out: browner, leaves curled in (e009)
stone_wall()   an old garden wall with moss cushions in its cracks, human scale; the hero cushion at WALL_MOSS (e009)
space()        low Earth orbit: navy sky with stars, the curve of the Earth below, sunlight from the left (e009)
salt_lake()    a shallow salt lake cut open at the water line: sky, far shore and a far flock above; the water
               (LAKE_WATER .. LAKE_BED) and the pale bed below (e010)
brine()        open salt-lake water magnified ~44 px per mm: a brine shrimp's world, no surface, no bottom (e010)
shallows()     the same water at ~4.5 px per mm, bed at SHALLOW_BED: where a flamingo's head feeds (e010)
water_top()    pond water from straight above; lily_pads() = the same with lily pads at PADS (e011)
pond_bank()    the edge of a pond at a frog's eye level, mossy ledge at BANK_GROUND (e011)
pond_section() a reedy pond at heron scale, cut open at POND_WATER, bed at POND_BED (e011)
tundra(season) open tundra with low fells, ground at TUNDRA_GROUND: summer | winter | spring; snowfall() per frame (e012)
soil_section() grass on top at SOIL_TOP, dark earth cut open below (e012)
toe_gap()      between a dog's toes at a bacterium's scale: amber sweat, hair trunks, skin plates below (dropped dog-paw episode)
ear_canal(wax) down a cat's ear canal, hole at EAR_HOLE; ear_wax() adds dark wax (e021)
ear_skin(wax)  the skin in the ear from above, at a mite's scale; skin_flake() = one flake (e021)
forest_floor() the foot of the rainforest, ground at FLOOR_Y; tree_trunk() draws one trunk per frame (e020)
fur_close(green) sloth hair at a moth's scale; litter_close() = fallen leaves round an open hollow (e020)
rumen()        inside a cow's rumen, magnified: gold-brown soup, fingers of the wall below at RUMEN_FLOOR (e013)
hay_close()    dry hay at a bacterium's scale, out of focus (e013)
Animated details (ripples, shimmer, floating motes) are separate functions drawn per frame.
"""
import math

import cairo

from .core import TAU, H, W, ellipse, hexc, mix, new_surface, rng, smooth_path

_cache = {}
EXTRA = 240          # backgrounds are taller than the frame so scenes can be lifted (see scene.STAGE_LIFT)
HH = H + EXTRA


def _cached(key, fn):
    if key not in _cache:
        _cache[key] = fn()
    return _cache[key]


def _grad(c, y0, y1, stops):
    g = cairo.LinearGradient(0, y0, 0, y1)
    for off, col in stops:
        g.add_color_stop_rgba(off, *(hexc(col) if isinstance(col, str) else col))
    c.set_source(g)


def _blob_trees(c, r, y, cols, n=26, size=(70, 150)):
    for _ in range(n):
        x = r.uniform(-80, W + 80)
        s = r.uniform(*size)
        c.arc(x, y - s * 0.3 + r.uniform(-30, 30), s, 0, TAU)
        c.set_source_rgba(*mix(hexc(cols[0]), hexc(cols[1]), r.random()))
        c.fill()


def _grass_blades(c, r, y0, y1, n, cols, h=(40, 120), w=(4, 9), alpha=1.0):
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for _ in range(n):
        x = r.uniform(-20, W + 20)
        y = r.uniform(y0, y1)
        hh = r.uniform(*h)
        lean = r.uniform(-0.35, 0.35)
        c.move_to(x, y)
        c.curve_to(x + lean * hh * 0.3, y - hh * 0.5, x + lean * hh * 0.7, y - hh * 0.8, x + lean * hh, y - hh)
        col = mix(hexc(cols[0]), hexc(cols[1]), r.random())
        c.set_source_rgba(col[0], col[1], col[2], alpha)
        c.set_line_width(r.uniform(*w))
        c.stroke()


def meadow(seed=1):
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, 900, [(0, "#fdf1d4"), (0.6, "#e9efc8"), (1, "#cfe0a8")])
        c.paint()
        g = cairo.RadialGradient(820, 260, 0, 820, 260, 700)
        g.add_color_stop_rgba(0, 1, 0.97, 0.82, 0.9)
        g.add_color_stop_rgba(1, 1, 0.97, 0.82, 0)
        c.set_source(g)
        c.paint()
        _blob_trees(c, r, 860, ("#b7cf96", "#9fbf82"), 30, (80, 170))
        _blob_trees(c, r, 930, ("#93b56f", "#7ea35e"), 26, (60, 130))
        _grad(c, 880, HH, [(0, "#a9c97a"), (0.35, "#8cb860"), (1, "#5e8a3c")])
        c.rectangle(0, 900, W, HH - 900)
        c.fill()
        _grass_blades(c, r, 920, 1200, 500, ("#9cc46e", "#7aa652"), (20, 60), (2, 4), 0.7)
        # soft dirt path where characters stand
        ellipse(c, 540, 1395, 760, 70)
        c.set_source_rgba(*hexc("#c9a978", 0.55))
        c.fill()
        for _ in range(60):
            ellipse(c, r.uniform(0, W), r.uniform(1350, 1440), r.uniform(4, 12), r.uniform(3, 7), r.uniform(0, 3))
            c.set_source_rgba(*hexc("#a08458", r.uniform(0.3, 0.6)))
            c.fill()
        _grass_blades(c, r, 1450, HH + 40, 420, ("#6f9e48", "#4f7d32"), (60, 180), (4, 9))
        for _ in range(26):  # little flowers
            x, y = r.uniform(0, W), r.uniform(1000, 1300)
            col = r.choice(("#fff6e0", "#ffd36b", "#f4a6b8"))
            for k in range(5):
                a = k * TAU / 5
                c.arc(x + math.cos(a) * 5, y + math.sin(a) * 5, 4, 0, TAU)
                c.set_source_rgba(*hexc(col))
                c.fill()
        return s

    return _cached(("meadow", seed), build)


def pond(night=False, seed=2):
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        if night:
            _grad(c, 0, 900, [(0, "#1b2347"), (0.7, "#2f3b6a"), (1, "#45507e")])
        else:
            _grad(c, 0, 900, [(0, "#fbefd2"), (0.6, "#e5efd2"), (1, "#cde2c6")])
        c.paint()
        if night:
            for _ in range(140):
                c.arc(r.uniform(0, W), r.uniform(0, 700), r.uniform(0.8, 2.2), 0, TAU)
                c.set_source_rgba(1, 1, 0.95, r.uniform(0.3, 0.9))
                c.fill()
            g = cairo.RadialGradient(760, 300, 0, 760, 300, 260)
            g.add_color_stop_rgba(0, 1, 0.98, 0.85, 0.5)
            g.add_color_stop_rgba(1, 1, 0.98, 0.85, 0)
            c.set_source(g)
            c.paint()
            c.arc(760, 300, 70, 0, TAU)
            c.set_source_rgba(*hexc("#fff6d6"))
            c.fill()
        trees = ("#2c3d4a", "#34505a") if night else ("#a9c894", "#8fb57c")
        _blob_trees(c, r, 840, trees, 34, (70, 160))
        # water
        if night:
            _grad(c, 800, 1260, [(0, "#2a3a62"), (1, "#16233f")])
        else:
            _grad(c, 800, 1260, [(0, "#bfe0e4"), (0.5, "#8ec4cc"), (1, "#5f9fac")])
        c.move_to(0, 800)
        c.line_to(W, 800)
        c.line_to(W, 1180)
        c.curve_to(760, 1290, 300, 1210, 0, 1260)
        c.close_path()
        c.fill()
        for _ in range(40):  # tree reflections
            x = r.uniform(0, W)
            ellipse(c, x, r.uniform(830, 900), r.uniform(40, 90), r.uniform(10, 26))
            c.set_source_rgba(*hexc(trees[0])[:3], 0.25)
            c.fill()
        for _ in range(7):  # lily pads
            x, y = r.uniform(80, 1000), r.uniform(900, 1150)
            rr = r.uniform(26, 46)
            ellipse(c, x, y, rr, rr * 0.38)
            c.set_source_rgba(*(hexc("#2f5a3a") if night else hexc("#6fae5a")))
            c.fill()
        # near bank
        bank = ("#2c3a26", "#1c2818") if night else ("#a2c672", "#6f9a48")
        _grad(c, 1180, HH, [(0, bank[0]), (1, bank[1])])
        c.move_to(0, 1270)
        c.curve_to(300, 1220, 760, 1300, W, 1190)
        c.line_to(W, HH)
        c.line_to(0, HH)
        c.close_path()
        c.fill()
        ellipse(c, 560, 1420, 640, 60)
        c.set_source_rgba(*(hexc("#3a3424", 0.6) if night else hexc("#c6a876", 0.5)))
        c.fill()
        reed = ("#22301c", "#2f4024") if night else ("#6f9a48", "#4f7a34")
        for side in (60, 1010):  # reeds
            for k in range(14):
                x = side + r.uniform(-60, 60)
                hh = r.uniform(220, 420)
                c.move_to(x, 1260)
                c.curve_to(x + 6, 1260 - hh * 0.5, x + r.uniform(-20, 20), 1260 - hh * 0.8, x + r.uniform(-30, 30), 1260 - hh)
                c.set_source_rgba(*mix(hexc(reed[0]), hexc(reed[1]), r.random()))
                c.set_line_width(r.uniform(4, 8))
                c.stroke()
        _grass_blades(c, r, 1480, HH + 40, 380, bank, (60, 170), (4, 9))
        return s

    return _cached(("pond", night, seed), build)


def water_shimmer(c, t, night=False, y0=820, y1=1220):
    """Animated glints on the pond surface (moon path at night)."""
    r = rng(7)
    for i in range(60):
        x = r.uniform(0, W)
        y = r.uniform(y0, y1)
        if night:
            x = 760 + (x - 540) * 0.25 + 20 * math.sin(t * 0.8 + i)
        ph = (t * 0.7 + r.random()) % 1
        a = math.sin(ph * math.pi) * (0.8 if night else 0.45)
        ln = r.uniform(14, 40)
        c.move_to(x - ln / 2, y)
        c.line_to(x + ln / 2, y)
        c.set_source_rgba(1, 0.97, 0.85, a)
        c.set_line_width(3)
        c.stroke()


def underwater(seed=3, night=False):
    """Pond seen from below. night=True: deep moonlit blue, a few faint cool moonbeams instead of sun rays."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        if night:
            _grad(c, 0, HH, [(0, "#4a6a86"), (0.22, "#24435e"), (0.6, "#16304a"), (1, "#0d1f33")])
        else:
            _grad(c, 0, HH, [(0, "#d9f0ec"), (0.22, "#8ccbc4"), (0.6, "#4f9a98"), (1, "#2a5f62")])
        c.paint()
        # surface band seen from below
        _grad(c, 0, 440, [(0, "#8aa4bc"), (1, "#4f6f8c")] if night else [(0, "#f6fbf2"), (1, "#bfe6dc")])
        c.rectangle(0, 0, W, 430)
        c.fill()
        c.move_to(0, 430)
        for x in range(0, W + 20, 20):
            c.line_to(x, 430 + 8 * math.sin(x / 50))
        c.line_to(W, 470)
        c.line_to(0, 470)
        c.close_path()
        c.set_source_rgba(1, 1, 1, 0.22 if night else 0.5)
        c.fill()
        for k in range(3 if night else 8):  # light rays (moonbeams at night)
            x0 = r.uniform(-100, W)
            c.move_to(x0, 430)
            c.line_to(x0 + 60, 430)
            c.line_to(x0 + 260, HH)
            c.line_to(x0 + 120, HH)
            c.close_path()
            g = cairo.LinearGradient(0, 430, 0, HH)
            g.add_color_stop_rgba(0, *((0.8, 0.9, 1, 0.12) if night else (1, 1, 0.92, 0.18)))
            g.add_color_stop_rgba(1, *((0.8, 0.9, 1, 0) if night else (1, 1, 0.92, 0)))
            c.set_source(g)
            c.fill()
        # bottom: sand, pebbles, plants
        _grad(c, 1650, HH, [(0, "#3a4a50"), (1, "#26323a")] if night else [(0, "#7f8a62"), (1, "#5a6044")])
        c.move_to(0, 1700)
        c.curve_to(300, 1650, 700, 1720, W, 1660)
        c.line_to(W, HH)
        c.line_to(0, HH)
        c.close_path()
        c.fill()
        for _ in range(40):
            ellipse(c, r.uniform(0, W), r.uniform(1690, HH - 20), r.uniform(8, 22), r.uniform(5, 12), r.uniform(0, 3))
            c.set_source_rgba(*mix(hexc("#8a8a7a"), hexc("#b0a88a"), r.random())[:3], 0.45 if night else 1)
            c.fill()
        for _ in range(18):
            x = r.uniform(0, W)
            hh = r.uniform(250, 600)
            c.move_to(x, 1720)
            c.curve_to(x + 40, 1720 - hh * 0.4, x - 40, 1720 - hh * 0.7, x + r.uniform(-30, 30), 1720 - hh)
            col = mix(hexc("#3f7a4a"), hexc("#5e9a5a"), r.random())
            c.set_source_rgba(*(mix(col, hexc("#16304a"), 0.55) if night else col))
            c.set_line_width(r.uniform(6, 12))
            c.stroke()
        return s

    return _cached(("underwater", seed, night), build)


def motes(c, t, n=40, y0=480, y1=1650, seed=5, col=(1, 1, 0.95), a=0.5):
    """Drifting particles (underwater bits / pollen)."""
    r = rng(seed)
    for _ in range(n):
        x0, yy, sp = r.uniform(0, W), r.uniform(y0, y1), r.uniform(6, 20)
        x = (x0 + sp * t) % W
        y = yy + 12 * math.sin(t * 0.6 + x0)
        c.arc(x, y, r.uniform(1.5, 3.5), 0, TAU)
        c.set_source_rgba(col[0], col[1], col[2], a * r.uniform(0.4, 1))
        c.fill()


def bubbles(c, t, x, y, n=8, seed=1, spread=40, speed=120, life=2.0, t0=0.0):
    r = rng(seed)
    for i in range(n):
        st = t0 + r.uniform(0, life)
        k = (t - st) / life
        if k < 0 or k > 1:
            continue
        bx = x + r.uniform(-spread, spread) + 8 * math.sin(t * 4 + i)
        by = y - k * speed * life
        c.arc(bx, by, r.uniform(4, 10) * (0.6 + 0.4 * k), 0, TAU)
        c.set_source_rgba(1, 1, 1, 0.6 * (1 - k))
        c.set_line_width(2)
        c.stroke()


def parchment(seed=9):
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        g = cairo.RadialGradient(W / 2, HH * 0.45, 100, W / 2, HH * 0.45, HH * 0.75)
        g.add_color_stop_rgba(0, *hexc("#f7ecd2"))
        g.add_color_stop_rgba(0.7, *hexc("#eadbb6"))
        g.add_color_stop_rgba(1, *hexc("#cbb185"))
        c.set_source(g)
        c.paint()
        for _ in range(70):
            ellipse(c, r.uniform(0, W), r.uniform(0, HH), r.uniform(40, 280), r.uniform(30, 200), r.uniform(0, 3))
            c.set_source_rgba(0.54, 0.42, 0.23, r.uniform(0.012, 0.03))
            c.fill()
        return s

    return _cached(("parchment", seed), build)


def vignette():
    def build():
        s, c = new_surface()
        g = cairo.RadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 0.72)
        g.add_color_stop_rgba(0, 0, 0, 0, 0)
        g.add_color_stop_rgba(1, 0, 0, 0, 0.32)
        c.set_source(g)
        c.paint()
        return s

    return _cached("vignette", build)


# ================================================================ the sea (episode 002)
def sea(seed=11, deep=False):
    """Shallow tropical sea, eastern Pacific: sunlit blue, surface at y~380, rippled sand on the bottom.
    Cymothoa exigua lives at 2-60 m, most records 2-20 m, so this is a bright, shallow, sandy place —
    not the green pond of `underwater()`. deep=True drops the light for the quieter beats."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        if deep:
            _grad(c, 0, HH, [(0, "#4e86a6"), (0.28, "#2f6788"), (0.65, "#1d4a68"), (1, "#123349")])
        else:
            _grad(c, 0, HH, [(0, "#bfe8f2"), (0.26, "#6fc0da"), (0.62, "#3b8fb4"), (1, "#1f5c80")])
        c.paint()
        # the surface, seen from below
        _grad(c, 0, 400, [(0, "#9fd6e4"), (1, "#5aa6c4")] if deep else [(0, "#eafaff"), (1, "#a6dcec")])
        c.rectangle(0, 0, W, 380)
        c.fill()
        c.move_to(0, 380)
        for x in range(0, W + 20, 20):
            c.line_to(x, 380 + 10 * math.sin(x / 46) + 4 * math.sin(x / 17))
        c.line_to(W, 430)
        c.line_to(0, 430)
        c.close_path()
        c.set_source_rgba(1, 1, 1, 0.26 if deep else 0.55)
        c.fill()
        for _ in range(4 if deep else 9):   # sun shafts
            x0 = r.uniform(-140, W)
            c.move_to(x0, 380)
            c.line_to(x0 + 70, 380)
            c.line_to(x0 + 300, HH)
            c.line_to(x0 + 130, HH)
            c.close_path()
            g = cairo.LinearGradient(0, 380, 0, HH)
            g.add_color_stop_rgba(0, 1, 1, 0.94, 0.07 if deep else 0.17)
            g.add_color_stop_rgba(1, 1, 1, 0.94, 0)
            c.set_source(g)
            c.fill()
        # sandy bottom with ripples
        _grad(c, 1620, HH, [(0, "#4a6272"), (1, "#36495a")] if deep else [(0, "#e2d2a6"), (1, "#bda87a")])
        c.move_to(0, 1690)
        c.curve_to(280, 1640, 720, 1716, W, 1656)
        c.line_to(W, HH)
        c.line_to(0, HH)
        c.close_path()
        c.fill()
        for k in range(14):     # ripple lines in the sand
            y = 1700 + k * 32
            c.move_to(0, y)
            for x in range(0, W + 30, 30):
                c.line_to(x, y + 7 * math.sin(x / 70 + k))
            c.set_source_rgba(0.42, 0.34, 0.22, (0.08 if deep else 0.16) * (1 - k / 18))
            c.set_line_width(5)
            c.stroke()
        for _ in range(26):     # shells and pebbles
            ellipse(c, r.uniform(0, W), r.uniform(1700, HH - 16), r.uniform(7, 19), r.uniform(4, 10), r.uniform(0, 3))
            c.set_source_rgba(*mix(hexc("#f0e6cc"), hexc("#c9b188"), r.random())[:3], 0.35 if deep else 0.85)
            c.fill()
        return s

    return _cached(("sea", seed, deep), build)


def gill_chamber(seed=12):
    """Inside Mango's gill cover: a warm dark chamber for the gill-arch scenes. The arches themselves are
    drawn per frame by characters.mango.draw_gill_chamber so they can move with the breathing."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, HH, [(0, "#5d2a2c"), (0.4, "#45201f"), (1, "#2a1314")])
        c.paint()
        g = cairo.RadialGradient(W * 0.5, HH * 0.42, 80, W * 0.5, HH * 0.42, W * 0.95)
        g.add_color_stop_rgba(0, 0.78, 0.40, 0.36, 0.30)      # soft light from the gill slit
        g.add_color_stop_rgba(1, 0.30, 0.12, 0.12, 0.0)
        c.set_source(g)
        c.paint()
        for _ in range(40):    # damp tissue mottling
            ellipse(c, r.uniform(0, W), r.uniform(0, HH), r.uniform(60, 200), r.uniform(30, 110), r.uniform(0, 3))
            c.set_source_rgba(0.62, 0.26, 0.26, 0.05)
            c.fill()
        return s

    return _cached(("gill_chamber", seed), build)


def mouth_inside(seed=13):
    """Inside Mango's mouth, looking out: dark palate above, the tongue floor below, and a pale rim of
    daylight where the jaws open at the far end."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, HH, [(0, "#3a1a18"), (0.34, "#5a2a26"), (0.58, "#7a4038"), (1, "#4a221e")])
        c.paint()
        g = cairo.RadialGradient(W * 0.5, HH * 0.46, 40, W * 0.5, HH * 0.46, W * 0.8)
        g.add_color_stop_rgba(0, 1.0, 0.86, 0.68, 0.34)       # daylight coming in through the gape
        g.add_color_stop_rgba(1, 0.4, 0.14, 0.12, 0.0)
        c.set_source(g)
        c.paint()
        # the palate arching overhead
        c.move_to(0, 0)
        c.line_to(W, 0)
        c.line_to(W, 470)
        c.curve_to(760, 640, 320, 640, 0, 470)
        c.close_path()
        _grad(c, 0, 620, [(0, "#24100e"), (1, "#7e3a30")])
        c.fill()
        c.move_to(0, 470)                                    # lit edge along the palate
        c.curve_to(320, 640, 760, 640, W, 470)
        c.set_source_rgba(1.0, 0.72, 0.58, 0.30)
        c.set_line_width(9)
        c.stroke()
        # the floor of the mouth
        c.move_to(0, HH)
        c.line_to(W, HH)
        c.line_to(W, 1420)
        c.curve_to(740, 1300, 340, 1300, 0, 1420)
        c.close_path()
        _grad(c, 1280, HH, [(0, "#a05c4c"), (1, "#361815")])
        c.fill()
        c.move_to(0, 1420)                                   # lit edge along the floor
        c.curve_to(340, 1300, 740, 1300, W, 1420)
        c.set_source_rgba(1.0, 0.76, 0.62, 0.34)
        c.set_line_width(9)
        c.stroke()
        for _ in range(34):    # wet mottling
            ellipse(c, r.uniform(0, W), r.uniform(0, HH), r.uniform(50, 180), r.uniform(26, 90), r.uniform(0, 3))
            c.set_source_rgba(0.95, 0.60, 0.48, 0.045)
            c.fill()
        return s

    return _cached(("mouth_inside", seed), build)


# ================================================================ inside a dog (episode 003)
SKIN_Y = 560          # skin_section(): the skin surface
FAT_Y = 900           # top of the fat layer
MUSCLE_Y = 1260       # top of the muscle
VEIN_Y = 1110         # centre of the vein that runs through the fat
SKIN_H = HH + 700


def skin_section(seed=14):
    """A dog's skin cut open, seen from the side: warm air and golden fur above the surface (y 560), then the
    thin outer skin, the pink dermis with hair roots and little capillaries, pale fat cells (with a vein running
    through them at y ~1110), and red striped muscle from y 1260 down. Extra tall (SKIN_H) so a shot can pan deep."""
    def build():
        s, c = new_surface(W, SKIN_H)
        r = rng(seed)
        _grad(c, 0, SKIN_Y, [(0, "#fbecd2"), (1, "#f2d6ae")])
        c.rectangle(0, 0, W, SKIN_Y + 20)
        c.fill()
        # muscle
        _grad(c, MUSCLE_Y, SKIN_H, [(0, "#d77a6e"), (1, "#a8463f")])
        c.rectangle(0, MUSCLE_Y, W, SKIN_H - MUSCLE_Y)
        c.fill()
        for k in range(int((SKIN_H - MUSCLE_Y) / 26)):           # long fibres with fine stripes
            y = MUSCLE_Y + 14 + k * 26
            c.move_to(-10, y)
            for x in range(0, W + 40, 40):
                c.line_to(x, y + 5 * math.sin(x / 130 + k * 0.7))
            c.set_source_rgba(0.55, 0.18, 0.16, 0.30)
            c.set_line_width(3)
            c.stroke()
        for _ in range(500):
            x, y = r.uniform(0, W), r.uniform(MUSCLE_Y, SKIN_H)
            c.move_to(x, y - 5)
            c.line_to(x, y + 5)
            c.set_source_rgba(1, 0.85, 0.8, 0.12)
            c.set_line_width(2)
            c.stroke()
        # fat: pale round cells
        _grad(c, FAT_Y, MUSCLE_Y, [(0, "#f8e8b8"), (1, "#f1d898")])
        c.rectangle(0, FAT_Y, W, MUSCLE_Y - FAT_Y)
        c.fill()
        for _ in range(170):
            x, y, rr = r.uniform(-20, W + 20), r.uniform(FAT_Y + 10, MUSCLE_Y - 10), r.uniform(26, 48)
            c.arc(x, y, rr, 0, TAU)
            c.set_source_rgba(1, 0.97, 0.84, 0.55)
            c.fill_preserve()
            c.set_source_rgba(0.80, 0.66, 0.40, 0.35)
            c.set_line_width(2.4)
            c.stroke()
        c.move_to(0, MUSCLE_Y)                                # soft wavy border fat / muscle
        for x in range(0, W + 30, 30):
            c.line_to(x, MUSCLE_Y + 8 * math.sin(x / 90))
        c.set_source_rgba(0.75, 0.40, 0.32, 0.6)
        c.set_line_width(5)
        c.stroke()
        # the vein through the fat
        for w_, col in ((70, "#8a3550"), (54, "#b2506a"), (16, "#d8889c")):
            c.move_to(-20, VEIN_Y)
            c.curve_to(300, VEIN_Y - 40, 700, VEIN_Y + 40, W + 20, VEIN_Y - 10)
            c.set_source_rgba(*hexc(col))
            c.set_line_width(w_)
            c.stroke()
        # dermis
        _grad(c, SKIN_Y, FAT_Y, [(0, "#f3b8ac"), (1, "#eba494")])
        c.rectangle(0, SKIN_Y, W, FAT_Y - SKIN_Y)
        c.fill()
        for _ in range(60):                                   # collagen wisps
            x, y = r.uniform(0, W), r.uniform(SKIN_Y + 60, FAT_Y - 20)
            c.move_to(x, y)
            c.curve_to(x + 30, y - 12, x + 60, y + 12, x + 90, y)
            c.set_source_rgba(1, 0.9, 0.86, 0.35)
            c.set_line_width(2.5)
            c.stroke()
        for _ in range(9):                                    # capillary loops
            x = r.uniform(40, W - 40)
            y = r.uniform(SKIN_Y + 90, FAT_Y - 60)
            c.move_to(x - 30, y + 40)
            c.curve_to(x - 30, y - 30, x + 30, y - 30, x + 30, y + 40)
            c.set_source_rgba(*hexc("#c8505a", 0.55))
            c.set_line_width(5)
            c.stroke()
        c.move_to(0, FAT_Y)
        for x in range(0, W + 30, 30):
            c.line_to(x, FAT_Y + 7 * math.sin(x / 70 + 1))
        c.set_source_rgba(0.85, 0.55, 0.45, 0.6)
        c.set_line_width(4)
        c.stroke()
        # outer skin: a thin pale band with a soft lit edge
        c.rectangle(0, SKIN_Y, W, 36)
        c.set_source_rgba(*hexc("#f8d4c6"))
        c.fill()
        c.move_to(0, SKIN_Y)
        for x in range(0, W + 20, 20):
            c.line_to(x, SKIN_Y + 3 * math.sin(x / 40))
        c.set_source_rgba(0.75, 0.48, 0.40, 0.8)
        c.set_line_width(4)
        c.stroke()
        # hairs: roots in the dermis, shafts rising into the air
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for _ in range(16):
            x = r.uniform(20, W - 20)
            root = r.uniform(SKIN_Y + 120, SKIN_Y + 220)
            lean = r.uniform(-0.5, 0.5)
            c.move_to(x - 6, root)
            c.line_to(x, SKIN_Y)
            c.curve_to(x + lean * 60, SKIN_Y - 200, x + lean * 160, SKIN_Y - 360, x + lean * 260, SKIN_Y - 520)
            c.set_source_rgba(*hexc("#c98a48", 0.9))
            c.set_line_width(r.uniform(10, 15))
            c.stroke()
            ellipse(c, x - 6, root, 11, 15)
            c.set_source_rgba(*hexc("#a8683a", 0.8))
            c.fill()
        return s

    return _cached(("skin_section", seed), build)


CLOSE_Y = 1050        # skin_closeup(): the skin surface


def skin_closeup(seed=17):
    """The bite, very close: warm air above, the skin surface at y 1050 seen cut open, pink dermis below.
    Only a few soft, out-of-focus hairs, all near the edges, so the middle of the frame stays clear for the
    mouthparts, the drop and the larva."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, CLOSE_Y, [(0, "#fcf0da"), (1, "#f4dcb6")])
        c.paint()
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for x, lean, w_ in ((70, 0.25, 34), (190, -0.15, 26), (900, 0.2, 30), (1010, -0.1, 38)):
            c.move_to(x, CLOSE_Y + 4)
            c.curve_to(x + lean * 120, CLOSE_Y - 300, x + lean * 260, CLOSE_Y - 620, x + lean * 380, -40)
            c.set_source_rgba(*hexc("#d29a5a", 0.55))
            c.set_line_width(w_)
            c.stroke()
        _grad(c, CLOSE_Y, HH, [(0, "#f2b6a8"), (0.6, "#eba596"), (1, "#e2967f")])
        c.rectangle(0, CLOSE_Y, W, HH - CLOSE_Y)
        c.fill()
        for _ in range(70):                                   # collagen wisps
            x, y = r.uniform(-40, W), r.uniform(CLOSE_Y + 90, HH - 20)
            c.move_to(x, y)
            c.curve_to(x + 50, y - 18, x + 100, y + 18, x + 150, y)
            c.set_source_rgba(1, 0.9, 0.86, 0.3)
            c.set_line_width(3)
            c.stroke()
        for x in (180, 860):                                  # two capillary loops, away from the bite
            c.move_to(x - 50, CLOSE_Y + 420)
            c.curve_to(x - 50, CLOSE_Y + 280, x + 50, CLOSE_Y + 280, x + 50, CLOSE_Y + 420)
            c.set_source_rgba(*hexc("#c8505a", 0.5))
            c.set_line_width(9)
            c.stroke()
        c.rectangle(0, CLOSE_Y, W, 54)                        # outer skin band
        c.set_source_rgba(*hexc("#f8d6c8"))
        c.fill()
        c.move_to(0, CLOSE_Y)
        for x in range(0, W + 20, 20):
            c.line_to(x, CLOSE_Y + 3 * math.sin(x / 50))
        c.set_source_rgba(0.72, 0.46, 0.38, 0.9)
        c.set_line_width(5)
        c.stroke()
        c.move_to(0, CLOSE_Y + 54)
        for x in range(0, W + 20, 20):
            c.line_to(x, CLOSE_Y + 54 + 4 * math.sin(x / 70 + 1))
        c.set_source_rgba(0.85, 0.55, 0.48, 0.5)
        c.set_line_width(3)
        c.stroke()
        return s

    return _cached(("skin_closeup", seed), build)


def vessel(seed=15, tint="#f2b6a6"):
    """Inside a blood vessel, flowing left to right: soft tissue walls above (to y 520) and below (from y 1500),
    warm plasma in between. The blood cells are drawn per frame by blood_cells()."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, HH, [(0, "#b8505a"), (0.5, tint), (1, "#a8444e")])
        c.paint()
        g = cairo.RadialGradient(W / 2, 1010, 80, W / 2, 1010, 760)
        g.add_color_stop_rgba(0, 1, 0.93, 0.86, 0.55)
        g.add_color_stop_rgba(1, 1, 0.93, 0.86, 0)
        c.set_source(g)
        c.paint()
        for top, y0, y1 in ((True, 0, 520), (False, 1500, HH)):
            edge = y1 if top else y0

            def wall_edge():
                for x in range(0, W + 30, 30):
                    c.line_to(x, edge + 14 * math.sin(x / 110 + (0 if top else 2)))

            c.move_to(0, edge)
            wall_edge()
            c.line_to(W, y0 if top else HH)
            c.line_to(0, y0 if top else HH)
            c.close_path()
            _grad(c, y0, y1, [(0, "#9a3a46"), (1, "#c4646c")] if top else [(0, "#c4646c"), (1, "#8e3440")])
            c.fill()
            c.move_to(0, edge)                                # lit inner edge of the wall
            wall_edge()
            c.set_source_rgba(1, 0.82, 0.78, 0.45)
            c.set_line_width(8)
            c.stroke()
        for _ in range(40):
            y = r.uniform(60, 470) if r.random() < 0.5 else r.uniform(1540, HH - 40)
            ellipse(c, r.uniform(0, W), y, r.uniform(40, 120), r.uniform(14, 40), r.uniform(-0.3, 0.3))
            c.set_source_rgba(0.55, 0.16, 0.2, 0.10)
            c.fill()
        return s

    return _cached(("vessel", seed, tint), build)


def blood_cells(c, t, n=34, y0=560, y1=1460, speed=180.0, seed=16, a=1.0, rad=(26, 40)):
    """Red blood cells drifting left to right through vessel(): soft discs with a pale dimple, slowly tumbling.
    `rad` sets their size for the shot's scale: a red cell is about as wide as a baby worm (5-7 um), and a
    speck next to an adult (1 mm thick) — e003 judge pass 1 caught 40 px cells beside a foot-long worm."""
    r = rng(seed)
    for i in range(n):
        x0, y, sp, rad_ = r.uniform(0, W + 200), r.uniform(y0, y1), r.uniform(0.7, 1.3), r.uniform(*rad)
        x = (x0 + speed * sp * t) % (W + 200) - 100
        yy = y + 18 * math.sin(t * 0.9 + i)
        tumble = 0.35 + 0.65 * abs(math.cos(t * 0.8 * sp + i))
        ellipse(c, x, yy, rad_ * tumble, rad_, 0.2 * math.sin(i))
        c.set_source_rgba(0.80, 0.20, 0.24, 0.92 * a)
        c.fill()
        ellipse(c, x, yy, rad_ * tumble * 0.5, rad_ * 0.5, 0.2 * math.sin(i))
        c.set_source_rgba(0.93, 0.45, 0.45, 0.8 * a)
        c.fill()


def sunrays(c, t, x=820, y=260, n=9, length=900, a=0.10):
    """Slowly turning soft rays from the meadow's sun."""
    for k in range(n):
        ang = k * TAU / n + t * 0.05
        c.move_to(x, y)
        c.arc(x, y, length, ang - 0.07, ang + 0.07)
        c.close_path()
        g = cairo.RadialGradient(x, y, 40, x, y, length)
        g.add_color_stop_rgba(0, 1, 0.96, 0.8, a)
        g.add_color_stop_rgba(1, 1, 0.96, 0.8, 0)
        c.set_source(g)
        c.fill()


# ================================================================ the shore (episode 004)
def shore(seed=21):
    """A shallow rocky shore, seen underwater at low tide: cool green water (north-east Atlantic, where
    Carcinus maenas lives), surface at y~430, a pebbly sand floor at y~1380 (world), a dark rock with a
    cluster of acorn barnacles on the left, and a taller rock on the right that a crab can climb.
    Rock-top of the right rock: crown y~1060 from x 560 to 900. Barnacle patch on the left rock: around (150, 1200)."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, HH, [(0, "#d4ebe3"), (0.24, "#8fc4bb"), (0.6, "#4f8f8a"), (1, "#2c5b58")])
        c.paint()
        # the surface, seen from below
        _grad(c, 0, 440, [(0, "#f2fbf6"), (1, "#bfe3d8")])
        c.rectangle(0, 0, W, 420)
        c.fill()
        c.move_to(0, 420)
        for x in range(0, W + 20, 20):
            c.line_to(x, 420 + 9 * math.sin(x / 48) + 4 * math.sin(x / 19))
        c.line_to(W, 470)
        c.line_to(0, 470)
        c.close_path()
        c.set_source_rgba(1, 1, 1, 0.5)
        c.fill()
        for _ in range(7):   # light shafts
            x0 = r.uniform(-140, W)
            c.move_to(x0, 420)
            c.line_to(x0 + 70, 420)
            c.line_to(x0 + 280, HH)
            c.line_to(x0 + 120, HH)
            c.close_path()
            g = cairo.LinearGradient(0, 420, 0, HH)
            g.add_color_stop_rgba(0, 1, 1, 0.94, 0.15)
            g.add_color_stop_rgba(1, 1, 1, 0.94, 0)
            c.set_source(g)
            c.fill()
        # the floor: pebbly sand from y 1380 down
        _grad(c, 1340, HH, [(0, "#c6b892"), (0.5, "#a89a74"), (1, "#7d7254")])
        c.move_to(0, 1400)
        c.curve_to(260, 1364, 700, 1412, W, 1372)
        c.line_to(W, HH)
        c.line_to(0, HH)
        c.close_path()
        c.fill()
        for _ in range(140):   # pebbles and shell bits
            ellipse(c, r.uniform(0, W), r.uniform(1390, HH - 10), r.uniform(6, 22), r.uniform(4, 12), r.uniform(0, 3))
            c.set_source_rgba(*mix(hexc("#e8dfc4"), hexc("#7f7a66"), r.random())[:3], 0.8)
            c.fill()

        def rock(pts, base, light):
            c.move_to(*pts[0])
            for p in pts[1:]:
                c.line_to(*p)
            c.close_path()
            g = cairo.LinearGradient(0, min(p[1] for p in pts), 0, max(p[1] for p in pts))
            g.add_color_stop_rgba(0, *hexc(light))
            g.add_color_stop_rgba(1, *hexc(base))
            c.set_source(g)
            c.fill()

        # right rock: tall, climbable, flat top at (820, 1060)
        rock([(500, 1420), (530, 1200), (560, 1075), (740, 1055), (900, 1075), (1000, 1150), (1080, 1300),
              (1080, 1440)], "#454b48", "#7d867f")
        # left rock: lower, with a patch of acorn barnacles
        rock([(0, 1420), (0, 1180), (90, 1110), (230, 1130), (300, 1230), (280, 1420)], "#4a4f4b", "#858c86")
        for _ in range(16):
            bx, by = r.uniform(60, 240), r.uniform(1140, 1260)
            rr = r.uniform(9, 16)
            c.move_to(bx - rr, by + rr * 0.5)
            c.line_to(bx - rr * 0.45, by - rr * 0.7)
            c.line_to(bx + rr * 0.45, by - rr * 0.7)
            c.line_to(bx + rr, by + rr * 0.5)
            c.close_path()
            c.set_source_rgba(*hexc("#e3dcc8")[:3], 1)
            c.fill_preserve()
            c.set_source_rgba(*hexc("#6a6558")[:3], 0.8)
            c.set_line_width(1.6)
            c.stroke()
            ellipse(c, bx, by - rr * 0.55, rr * 0.3, rr * 0.16)
            c.set_source_rgba(*hexc("#5a5648")[:3], 0.9)
            c.fill()
        # seaweed: bladderwrack fronds on the rocks, a little eelgrass on the sand
        for x, y, h, sgn in ((300, 1240, 420, 1), (640, 1250, 360, -1), (1020, 1200, 300, -1), (250, 1300, 300, 1)):
            for k in range(3):
                c.move_to(x, y)
                c.curve_to(x + sgn * 60 * (k + 1), y - h * 0.35, x - sgn * 30 * k, y - h * 0.7, x + sgn * 20 * k, y - h)
                c.set_source_rgba(*mix(hexc("#6b6a2a"), hexc("#8a7a30"), k / 3)[:3], 0.9)
                c.set_line_width(14 - 3 * k)
                c.set_line_cap(cairo.LINE_CAP_ROUND)
                c.stroke()
        for _ in range(14):
            x = r.uniform(330, 600)
            h = r.uniform(120, 260)
            c.move_to(x, 1395)
            c.curve_to(x + 20, 1395 - h * 0.4, x - 20, 1395 - h * 0.7, x + r.uniform(-20, 20), 1395 - h)
            c.set_source_rgba(*mix(hexc("#3f7a4a"), hexc("#6aa05a"), r.random())[:3], 0.9)
            c.set_line_width(r.uniform(4, 8))
            c.stroke()
        return s

    return _cached(("shore", seed), build)


# ================================================================ a cat at home (episode 005)
CUSHION_Y = 1300      # room(): top of Mochi's cushion where she lies (world)
CUSHION_X = 520


def room(seed=31):
    """A warm living-room corner in the afternoon: peach wall with a window (soft light falling in), a skirting
    board, honey floorboards from y~1190, and Mochi's cushion — a sage-green oval pillow with cream piping whose
    top is at y CUSHION_Y (1300), centred at x CUSHION_X (520). She lies on it; nothing covers her."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, 1180, [(0, "#f7e3cf"), (0.6, "#f1d6bd"), (1, "#e8c7aa")])
        c.rectangle(0, 0, W, 1180)
        c.fill()
        # window, upper left: soft sky and a sill
        wx, wy, ww, wh = 70, 300, 380, 470
        c.rectangle(wx - 18, wy - 18, ww + 36, wh + 36)
        c.set_source_rgba(*hexc("#fbf3e8"))
        c.fill()
        _grad(c, wy, wy + wh, [(0, "#cfe6ef"), (1, "#f4ead8")])
        c.rectangle(wx, wy, ww, wh)
        c.fill()
        for k in range(3):   # far hills through the glass
            c.save()
            c.rectangle(wx, wy, ww, wh)
            c.clip()
            ellipse(c, wx + 60 + k * 140, wy + wh - 40, 130, 70)
            c.set_source_rgba(*mix(hexc("#a9c79a"), hexc("#cddcb4"), k / 3)[:3], 0.8)
            c.fill()
            c.restore()
        c.set_source_rgba(*hexc("#fbf3e8"))
        c.rectangle(wx + ww / 2 - 7, wy, 14, wh)
        c.rectangle(wx, wy + wh / 2 - 7, ww, 14)
        c.fill()
        c.rectangle(wx - 40, wy + wh + 14, ww + 80, 26)   # sill
        c.set_source_rgba(*hexc("#f6ecdf"))
        c.fill()
        # light falling from the window across the wall and floor
        c.move_to(wx, wy)
        c.line_to(wx + ww, wy)
        c.line_to(980, 1500)
        c.line_to(260, 1600)
        c.close_path()
        g = cairo.LinearGradient(wx, wy, 700, 1500)
        g.add_color_stop_rgba(0, 1, 0.97, 0.86, 0.30)
        g.add_color_stop_rgba(1, 1, 0.97, 0.86, 0.0)
        c.set_source(g)
        c.fill()
        # a framed picture, right (a little leaf print)
        c.rectangle(720, 380, 220, 280)
        c.set_source_rgba(*hexc("#c99a6a"))
        c.fill()
        c.rectangle(736, 396, 188, 248)
        c.set_source_rgba(*hexc("#fbf3e6"))
        c.fill()
        for k in range(5):
            ellipse(c, 830 + (k % 2 * 2 - 1) * 16, 450 + k * 34, 26, 12, 0.6 if k % 2 else -0.6)
            c.set_source_rgba(*hexc("#8fae84")[:3], 0.9)
            c.fill()
        c.move_to(830, 440)
        c.line_to(830, 620)
        c.set_source_rgba(*hexc("#6f8a62"))
        c.set_line_width(4)
        c.stroke()
        # skirting board and floor
        c.rectangle(0, 1150, W, 40)
        c.set_source_rgba(*hexc("#fbf1e4"))
        c.fill()
        _grad(c, 1190, HH, [(0, "#d6a874"), (0.5, "#c69462"), (1, "#a8764a")])
        c.rectangle(0, 1190, W, HH - 1190)
        c.fill()
        y = 1190
        while y < HH:          # floorboards, wider towards the viewer
            h = 40 + (y - 1190) * 0.12
            c.move_to(0, y)
            c.line_to(W, y)
            c.set_source_rgba(0.45, 0.28, 0.14, 0.25)
            c.set_line_width(2)
            c.stroke()
            for _ in range(2):
                x = r.uniform(0, W)
                c.move_to(x, y)
                c.line_to(x, y + h)
                c.stroke()
            y += h
        for _ in range(60):     # grain
            x, yy = r.uniform(0, W), r.uniform(1200, HH)
            c.move_to(x, yy)
            c.curve_to(x + 40, yy + 3, x + 90, yy - 3, x + 140, yy)
            c.set_source_rgba(0.5, 0.3, 0.15, 0.10)
            c.set_line_width(1.5)
            c.stroke()
        # a soft rug under the cushion
        ellipse(c, CUSHION_X, 1430, 520, 150)
        c.set_source_rgba(*hexc("#e9d6bd"))
        c.fill()
        ellipse(c, CUSHION_X, 1430, 480, 128)
        c.set_source_rgba(*hexc("#d9bf9c")[:3], 0.6)
        c.set_line_width(5)
        c.set_dash([14, 10])
        c.stroke()
        c.set_dash([])
        # the cushion: shadow, body, top, piping
        ellipse(c, CUSHION_X + 10, 1418, 450, 70)
        c.set_source_rgba(0.25, 0.15, 0.05, 0.22)
        c.fill()
        c.move_to(CUSHION_X - 450, CUSHION_Y + 10)        # plump sides, bulging out a little
        c.curve_to(CUSHION_X - 476, CUSHION_Y + 50, CUSHION_X - 462, CUSHION_Y + 96, CUSHION_X - 420, CUSHION_Y + 110)
        c.curve_to(CUSHION_X - 200, CUSHION_Y + 160, CUSHION_X + 200, CUSHION_Y + 160, CUSHION_X + 420, CUSHION_Y + 110)
        c.curve_to(CUSHION_X + 462, CUSHION_Y + 96, CUSHION_X + 476, CUSHION_Y + 50, CUSHION_X + 450, CUSHION_Y + 10)
        c.close_path()
        _grad(c, CUSHION_Y, CUSHION_Y + 150, [(0, "#9dbcaa"), (0.5, "#7e9f8c"), (1, "#5f8473")])
        c.fill()
        ellipse(c, CUSHION_X, CUSHION_Y, 450, 72)
        g = cairo.RadialGradient(CUSHION_X - 60, CUSHION_Y - 30, 20, CUSHION_X, CUSHION_Y, 460)
        g.add_color_stop_rgba(0, *hexc("#d2e2d6"))
        g.add_color_stop_rgba(1, *hexc("#93b4a1"))
        c.set_source(g)
        c.fill()
        ellipse(c, CUSHION_X, CUSHION_Y + 2, 300, 36)   # the dip where she lies
        c.set_source_rgba(0.3, 0.45, 0.38, 0.18)
        c.fill()
        ellipse(c, CUSHION_X, CUSHION_Y, 450, 72)
        c.set_source_rgba(*hexc("#f6ecda"))
        c.set_line_width(11)
        c.stroke()
        for _ in range(140):     # fabric fluff
            a = r.uniform(0, TAU)
            rr = r.uniform(0, 1)
            ellipse(c, CUSHION_X + math.cos(a) * 420 * rr, CUSHION_Y + math.sin(a) * 60 * rr, 3, 1.5, r.uniform(0, 3))
            c.set_source_rgba(1, 1, 1, 0.18)
            c.fill()
        return s

    return _cached(("room", seed), build)


FIBRE_Y = 1240        # bedding(): the fabric floor the larva crawls on (world)


def bedding(seed=32):
    """Down among the cushion's fibres, magnified: big soft woven threads in sage and cream crossing in the
    dim warm light, a fabric floor at y~FIBRE_Y with dark specks (dried flea droppings) and pale crumbs on it.
    Open space above (y 400-1100) for things to drift down into."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, HH, [(0, "#4a5a4c"), (0.35, "#6f8574"), (0.62, "#93a892"), (1, "#5d725f")])
        c.paint()
        g = cairo.RadialGradient(620, 520, 40, 620, 520, 900)    # warm light from above
        g.add_color_stop_rgba(0, 1, 0.93, 0.78, 0.45)
        g.add_color_stop_rgba(1, 1, 0.93, 0.78, 0.0)
        c.set_source(g)
        c.paint()

        def thread(x0, y0, x1, y1, w, col, a):
            c.move_to(x0, y0)
            mx, my = (x0 + x1) / 2 + r.uniform(-80, 80), (y0 + y1) / 2 + r.uniform(-60, 60)
            c.curve_to(mx, my, mx, my, x1, y1)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.set_source_rgba(*col[:3], a)
            c.set_line_width(w)
            c.stroke_preserve()
            c.set_source_rgba(1, 1, 1, 0.12 * a)
            c.set_line_width(w * 0.35)
            c.stroke()

        cols = [hexc("#c9dccd"), hexc("#a9c3b0"), hexc("#efe6d2"), hexc("#88a592")]
        for _ in range(16):      # far threads, soft with depth
            y = r.uniform(250, 1100)
            thread(-100, y, W + 100, y + r.uniform(-300, 300), r.uniform(30, 60), r.choice(cols), 0.22)
        for _ in range(9):       # near threads, crossing
            x = r.uniform(-100, W + 100)
            thread(x, 150, x + r.uniform(-500, 500), 1250, r.uniform(28, 46), r.choice(cols), 0.5)
        # the fabric floor
        c.move_to(0, FIBRE_Y)
        for x in range(0, W + 40, 40):
            c.line_to(x, FIBRE_Y + 10 * math.sin(x / 70) + 6 * math.sin(x / 23))
        c.line_to(W, HH)
        c.line_to(0, HH)
        c.close_path()
        _grad(c, FIBRE_Y - 20, HH, [(0, "#a7bea9"), (0.4, "#7f9a84"), (1, "#4e6553")])
        c.fill()
        for _ in range(26):      # woven texture on the floor
            y = r.uniform(FIBRE_Y + 20, HH)
            thread(-50, y, W + 50, y + r.uniform(-40, 40), r.uniform(18, 34), r.choice(cols), 0.35)
        for _ in range(70):      # specks of dried flea droppings and pale crumbs
            x, y = r.uniform(20, W - 20), r.uniform(FIBRE_Y + 10, FIBRE_Y + 380)
            dark = r.random() < 0.6
            ellipse(c, x, y, r.uniform(5, 11), r.uniform(4, 8), r.uniform(0, 3))
            c.set_source_rgba(*(hexc("#3a2016") if dark else hexc("#efe2c4"))[:3], 0.85)
            c.fill()
        return s

    return _cached(("bedding", seed), build)


GUT_FLOOR = 1330      # gut(): top of the villi along the bottom wall (world)
GUT_ROOF = 520        # gut(): tips of the villi hanging from the top wall


def gut(seed=33):
    """Inside a cat's small intestine, magnified: a warm pink tunnel; soft finger-like villi along the floor
    (tips at y~GUT_FLOOR) and the roof (tips at y~GUT_ROOF); a paler channel between them where food flows."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, HH, [(0, "#7a3240"), (0.25, "#c8707a"), (0.5, "#f0b4a8"), (0.75, "#c8707a"), (1, "#6e2c38")])
        c.paint()
        g = cairo.RadialGradient(540, 930, 60, 540, 930, 760)
        g.add_color_stop_rgba(0, 1, 0.9, 0.82, 0.45)
        g.add_color_stop_rgba(1, 1, 0.9, 0.82, 0.0)
        c.set_source(g)
        c.paint()

        def villi(base, tip_y, sign, col, a, wid=(34, 52)):
            x = -30
            while x < W + 40:
                w = r.uniform(*wid)
                h = abs(tip_y - base) * r.uniform(0.85, 1.05)
                tip = base - sign * h
                c.move_to(x - w / 2, base)
                c.curve_to(x - w / 2, base - sign * h * 0.6, x - w * 0.42, tip, x + r.uniform(-6, 6), tip)
                c.curve_to(x + w * 0.42, tip, x + w / 2, base - sign * h * 0.6, x + w / 2, base)
                c.close_path()
                gg = cairo.LinearGradient(0, base, 0, tip)
                gg.add_color_stop_rgba(0, *col[:3], a)
                gg.add_color_stop_rgba(1, *mix(col, hexc("#ffe2d6"), 0.55)[:3], a)
                c.set_source(gg)
                c.fill()
                x += w * 0.78
        villi(HH, GUT_FLOOR + 60, 1, hexc("#b45a66"), 0.9)            # back row, floor
        villi(HH, GUT_FLOOR, 1, hexc("#d8848a"), 1.0, (40, 60))        # front row, floor
        villi(0, GUT_ROOF - 60, -1, hexc("#a24c5a"), 0.9)
        villi(0, GUT_ROOF, -1, hexc("#c87078"), 1.0, (40, 60))
        for _ in range(40):          # soft wet glints
            ellipse(c, r.uniform(0, W), r.uniform(560, 1300), r.uniform(20, 70), r.uniform(6, 18), r.uniform(-0.3, 0.3))
            c.set_source_rgba(1, 0.95, 0.9, 0.06)
            c.fill()
        return s

    return _cached(("gut", seed), build)


# ================================================================ hummingbird country (episode 006)
def _leaf(c, x, y, L, w, ang):
    """A pointed tropical leaf (lance shape) from its base at (x, y)."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.move_to(0, 0)
    c.curve_to(L * 0.3, -w, L * 0.7, -w * 0.8, L, 0)
    c.curve_to(L * 0.7, w * 0.8, L * 0.3, w, 0, 0)
    c.close_path()
    c.restore()


def rainforest(seed=41):
    """A sunny rainforest edge (Costa Rica): light through the canopy top-left, layers of soft foliage, big
    dark leaves along the bottom. Open middle (scene y ~500-1500) for a hovering hummingbird and a shrub."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, HH, [(0, "#f4f1d4"), (0.3, "#d6e6b4"), (0.65, "#9cc283"), (1, "#3f6a3a")])
        c.paint()
        g = cairo.RadialGradient(230, 230, 0, 230, 230, 900)
        g.add_color_stop_rgba(0, 1, 0.98, 0.86, 0.95)
        g.add_color_stop_rgba(1, 1, 0.98, 0.86, 0)
        c.set_source(g)
        c.paint()
        # far canopy: pale blue-green clouds of leaves along the top and the sides
        for _ in range(70):
            x = r.choice((r.uniform(-100, 300), r.uniform(700, W + 100), r.uniform(-100, W + 100)))
            y = r.uniform(-80, 520) if x > 0 else r.uniform(-80, 900)
            c.arc(x, y, r.uniform(60, 150), 0, TAU)
            c.set_source_rgba(*mix(hexc("#b9d4a8"), hexc("#94bb8e"), r.random())[:3], 0.55)
            c.fill()
        # mid layer: soft trunks and hanging leaves
        for x in (90, 960):
            c.rectangle(x - 26, 0, 52, HH)
            c.set_source_rgba(*hexc("#7d8e64")[:3], 0.35)
            c.fill()
        for _ in range(90):
            x, y = r.uniform(-60, W + 60), r.uniform(200, 1500)
            if 300 < x < 780 and 500 < y < 1300:
                continue                                   # keep the middle open
            _leaf(c, x, y, r.uniform(90, 200), r.uniform(18, 38), r.uniform(0, TAU))
            c.set_source_rgba(*mix(hexc("#7fae6a"), hexc("#5f9258"), r.random())[:3], 0.55)
            c.fill()
        # sun rays
        for k in range(6):
            a = 0.45 + k * 0.13
            c.move_to(230, 230)
            c.line_to(230 + math.cos(a - 0.03) * 2200, 230 + math.sin(a - 0.03) * 2200)
            c.line_to(230 + math.cos(a + 0.03) * 2200, 230 + math.sin(a + 0.03) * 2200)
            c.close_path()
            c.set_source_rgba(1, 0.98, 0.85, 0.06)
            c.fill()
        # near ground: big dark leaves along the bottom
        for _ in range(60):
            x, y = r.uniform(-80, W + 80), r.uniform(1620, HH + 40)
            _leaf(c, x, y, r.uniform(180, 320), r.uniform(40, 70), r.uniform(-2.6, -0.5))
            c.set_source_rgba(*mix(hexc("#3d6a35"), hexc("#2c5229"), r.random()))
            c.fill()
        return s

    return _cached(("rainforest", seed), build)


FLOWER_FLOOR = 1520   # flower_tube(): top of the nectar pool (world)


def flower_tube(seed=42, age=0.0):
    """Inside a firebush flower, magnified ~150x: we look along the slim tube. Warm orange-red walls with fine
    veins and tiny hairs, the bright mouth of the flower at the top (petal lobes against the sky), a pool of
    nectar at the bottom (top at FLOWER_FLOOR). age 0..1 browns and dims it (a flower lasts about a day)."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        top, mid, low = mix(hexc("#ffd9a8"), hexc("#d9b08a"), age), mix(hexc("#f07a3e"), hexc("#a8643e"), age), \
            mix(hexc("#a8261e"), hexc("#5e3020"), age)
        _grad(c, 0, HH, [(0, top), (0.25, mid), (0.75, low), (1, mix(low, hexc("#000000"), 0.3))])
        c.paint()
        # the mouth: sky-light and five petal lobes at the top
        g = cairo.RadialGradient(540, 120, 0, 540, 120, 520)
        g.add_color_stop_rgba(0, 1, 0.98, 0.9, 0.95 * (1 - 0.5 * age))
        g.add_color_stop_rgba(1, 1, 0.98, 0.9, 0)
        c.set_source(g)
        c.paint()
        for k in range(5):
            x = 60 + k * 240
            droop = 60 * age
            ellipse(c, x, 40 + droop, 170, 120 + droop * 0.5, 0.25 * (k - 2))
            c.set_source_rgba(*mix(hexc("#f4683a"), hexc("#9a5a36"), age)[:3], 0.95)
            c.fill()
        # the side walls curve away (darker) so the middle reads as a tube
        for side in (-1, 1):
            x0 = 0 if side < 0 else W
            g = cairo.LinearGradient(x0, 0, x0 - side * 330, 0)
            g.add_color_stop_rgba(0, *mix(low, hexc("#000000"), 0.35)[:3], 0.85)
            g.add_color_stop_rgba(1, *low[:3], 0.0)
            c.set_source(g)
            c.rectangle(0, 0, W, HH)
            c.fill()
        # veins running down the tube
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for k in range(16):
            x = 40 + k * 66 + r.uniform(-14, 14)
            c.move_to(x, 260)
            for j in range(1, 12):
                c.line_to(x + 18 * math.sin(j * 0.7 + k) + (x - 540) * 0.04 * j, 260 + j * 120)
            c.set_source_rgba(*mix(hexc("#ffcf9a"), hexc("#c08a62"), age)[:3], 0.18)
            c.set_line_width(r.uniform(4, 9))
            c.stroke()
        # fine hairs on the wall
        for _ in range(260):
            x, y = r.uniform(0, W), r.uniform(300, FLOWER_FLOOR - 40)
            a = r.uniform(1.2, 1.9)
            L = r.uniform(10, 22)
            c.move_to(x, y)
            c.line_to(x + math.cos(a) * L, y + math.sin(a) * L)
            c.set_source_rgba(1, 0.9, 0.75, 0.22)
            c.set_line_width(2)
            c.stroke()
        # the nectar pool
        c.move_to(0, FLOWER_FLOOR + 30)
        c.curve_to(300, FLOWER_FLOOR - 20, 780, FLOWER_FLOOR - 20, W, FLOWER_FLOOR + 30)
        c.line_to(W, HH)
        c.line_to(0, HH)
        c.close_path()
        g = cairo.LinearGradient(0, FLOWER_FLOOR - 20, 0, HH)
        g.add_color_stop_rgba(0, *mix(hexc("#ffe7a6"), hexc("#c9a978"), age)[:3], 0.95)
        g.add_color_stop_rgba(0.3, *mix(hexc("#f6b84e"), hexc("#a8803e"), age)[:3], 0.95)
        g.add_color_stop_rgba(1, *mix(hexc("#c97a2a"), hexc("#6e4a22"), age)[:3], 1.0)
        c.set_source(g)
        c.fill()
        ellipse(c, 420, FLOWER_FLOOR + 30, 260, 16)
        c.set_source_rgba(1, 1, 0.95, 0.45 * (1 - 0.6 * age))
        c.fill()
        return s

    return _cached(("flower_tube", seed, round(age, 2)), build)


def bokeh(seed=43):
    """Soft, out-of-focus rainforest light for big close-ups (the hummingbird's head)."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, HH, [(0, "#e8f0cc"), (0.45, "#a9cc8e"), (1, "#4c7a44")])
        c.paint()
        for _ in range(55):
            x, y, rad = r.uniform(-60, W + 60), r.uniform(-60, HH + 60), r.uniform(30, 120)
            col = r.choice(("#fff6d6", "#d9eebb", "#9cc58a", "#f6c08a"))
            c.arc(x, y, rad, 0, TAU)
            c.set_source_rgba(*hexc(col)[:3], r.uniform(0.12, 0.3))
            c.fill()
        return s

    return _cached(("bokeh", seed), build)


# ================================================================ down in the grass (episode 007)
GRASS_GROUND = 1400   # grassland(): the soil line the ants walk on (world)


def _blade(c, x, base, hh, lean, w):
    """Path of one grass blade as a filled, pointed shape (a round-capped stroke reads as a finger)."""
    tx, ty = x + lean * hh, base - hh
    c.move_to(x - w / 2, base)
    c.curve_to(x - w / 2 + lean * hh * 0.25, base - hh * 0.5, tx - w * 0.22 - lean * hh * 0.1, ty + hh * 0.25, tx, ty)
    c.curve_to(tx + w * 0.22 - lean * hh * 0.1, ty + hh * 0.25, x + w / 2 + lean * hh * 0.25, base - hh * 0.5,
               x + w / 2, base)
    c.close_path()


def grassland(seed=51, part="all"):
    """Daylight, down among the grass blades at an ant's eye level: pale sky, soft far blades, soil at
    GRASS_GROUND. The middle-right is kept open for a hero blade drawn per frame. Evening and night are made
    by tinting the finished frame (e007 `tint`), not by other bitmaps.
    part: "sky" (the sky alone) and "front" (blades and soil on a clear ground) let a moon sit between them."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        if part != "front":
            _grad(c, 0, GRASS_GROUND, [(0, "#fdf0d0"), (0.55, "#eaf0c8"), (1, "#cfe2a6")])
            c.paint()
            g = cairo.RadialGradient(250, 330, 0, 250, 330, 760)
            g.add_color_stop_rgba(0, 1, 0.97, 0.84, 0.85)
            g.add_color_stop_rgba(1, 1, 0.97, 0.84, 0)
            c.set_source(g)
            c.paint()
        if part == "sky":
            return s
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for _ in range(38):                       # far blades, out of focus: wide, pale, soft
            x = r.uniform(-60, W + 60)
            hh = r.uniform(450, 980)          # the top of the picture stays open sky
            lean = r.uniform(-0.25, 0.25)
            col = mix(hexc("#bcd596"), hexc("#a2c47e"), r.random())
            for k, a in ((1.0, 0.13), (0.55, 0.17)):
                _blade(c, x, GRASS_GROUND + 30, hh, lean, r.uniform(50, 96) * k)
                c.set_source_rgba(col[0], col[1], col[2], a)
                c.fill()
        for _ in range(64):                       # middle blades, sharper; few tall ones around the hero blade
            x = r.uniform(-30, W + 30)
            hh = r.uniform(220, 780)
            if 520 < x < 900 and hh > 330:
                hh = r.uniform(160, 330)
            lean = r.uniform(-0.3, 0.3)
            col = mix(hexc("#8fb964"), hexc("#6f9e4c"), r.random())
            _blade(c, x, GRASS_GROUND + 20, hh, lean, r.uniform(14, 28))
            c.set_source_rgba(col[0], col[1], col[2], 0.55)
            c.fill()
        _grad(c, GRASS_GROUND - 6, HH, [(0, "#9a7a50"), (0.2, "#84653f"), (1, "#5a422a")])   # soil
        c.rectangle(0, GRASS_GROUND - 6, W, HH - GRASS_GROUND + 6)
        c.fill()
        ellipse(c, 540, GRASS_GROUND + 6, 700, 26)                                         # light on the soil top
        c.set_source_rgba(*hexc("#c9a978", 0.5))
        c.fill()
        for _ in range(150):                      # crumbs and pebbles
            x, y = r.uniform(0, W), r.uniform(GRASS_GROUND + 8, HH)
            ellipse(c, x, y, r.uniform(4, 16), r.uniform(3, 9), r.uniform(0, 3))
            c.set_source_rgba(*hexc(r.choice(("#6e5334", "#b08f62", "#4f3a24")), r.uniform(0.3, 0.7)))
            c.fill()
        _grass_blades(c, r, GRASS_GROUND + 4, GRASS_GROUND + 30, 70, ("#7fae52", "#5f9440"), (40, 150), (7, 13), 0.9)
        _grass_blades(c, r, GRASS_GROUND + 150, HH + 60, 240, ("#6f9e48", "#4f7d32"), (80, 240), (8, 16))
        return s

    return _cached(("grassland", seed, part), build)


def ant_head(seed=52):
    """Inside an ant's head, magnified: warm amber light through the shell, jaw-muscle bands down both sides,
    soft light patches. The brain and what sits beside it are drawn per frame (e007)."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        g = cairo.RadialGradient(540, 1000, 80, 540, 1000, 1250)
        g.add_color_stop_rgba(0, *hexc("#e2a66c"))
        g.add_color_stop_rgba(0.55, *hexc("#bd7c4a"))
        g.add_color_stop_rgba(1, *hexc("#6e4226"))
        c.set_source(g)
        c.paint()
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for side in (-1, 1):                      # jaw muscles: long bands fanning down each side
            for k in range(9):
                x0 = 540 + side * (430 + k * 46)
                c.move_to(x0, 150)
                c.curve_to(x0 + side * 60, 700, x0 - side * 40, 1400, x0 - side * 170, HH)
                c.set_source_rgba(*hexc("#f0b98a" if k % 2 else "#8a5230", 0.16))
                c.set_line_width(34)
                c.stroke()
        for _ in range(60):
            ellipse(c, r.uniform(0, W), r.uniform(0, HH), r.uniform(30, 160), r.uniform(20, 110), r.uniform(0, 3))
            c.set_source_rgba(1, 0.85, 0.6, r.uniform(0.02, 0.05))
            c.fill()
        return s

    return _cached(("ant_head", seed), build)


def _dendrite(c, r, x, y, ang, length, w, depth, col):
    """One branching nerve-cell process: a tapering, slightly wavy line that forks."""
    n = 6
    px, py = x, y
    for i in range(1, n + 1):
        a = ang + 0.25 * math.sin(i * 1.7 + depth)
        nx, ny = px + math.cos(a) * length / n, py + math.sin(a) * length / n
        c.move_to(px, py)
        c.line_to(nx, ny)
        c.set_source_rgba(*col)
        c.set_line_width(max(1.2, w * (1 - i / (n + 2))))
        c.stroke()
        px, py = nx, ny
    if depth > 0:
        for s in (-1, 1):
            _dendrite(c, r, px, py, ang + s * r.uniform(0.35, 0.7), length * r.uniform(0.5, 0.7), w * 0.55,
                      depth - 1, col)


BRAIN_CELLS = [(170, 520, 46), (820, 430, 40), (930, 1180, 50), (250, 1540, 44), (640, 1780, 38), (90, 1050, 34)]


def brain_tissue(seed=61):
    """Inside a brain, magnified (e008): soft pink-lilac tissue, a few nerve cells with branching processes, a
    winding capillary with red cells, out-of-focus depth. The middle (x 300-780, y 700-1500) is kept calm for the
    actors. Nerve cell bodies at BRAIN_CELLS (x, y, r) so a scene can point a tag at one."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        g = cairo.RadialGradient(540, 1100, 80, 540, 1100, 1300)
        g.add_color_stop_rgba(0, *hexc("#f8e3e6"))
        g.add_color_stop_rgba(0.6, *hexc("#eecbd6"))
        g.add_color_stop_rgba(1, *hexc("#c99bb4"))
        c.set_source(g)
        c.paint()
        for _ in range(26):                       # far, out-of-focus cells
            x, y = r.uniform(0, W), r.uniform(0, HH)
            g2 = cairo.RadialGradient(x, y, 0, x, y, r.uniform(60, 140))
            g2.add_color_stop_rgba(0, 0.93, 0.74, 0.82, 0.35)
            g2.add_color_stop_rgba(1, 0.93, 0.74, 0.82, 0)
            c.set_source(g2)
            c.paint()
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        cap = [(-60, 260), (220, 330), (420, 250), (700, 330), (1140, 230)]       # a capillary along the top
        for w, col in ((70, "#c97a86"), (58, "#e6a4ab"), (14, "#f6cfd2")):
            c.move_to(*cap[0])
            for (x0, y0), (x1, y1) in zip(cap, cap[1:]):
                c.curve_to(x0 + (x1 - x0) * 0.5, y0, x0 + (x1 - x0) * 0.5, y1, x1, y1)
            c.set_source_rgba(*hexc(col))
            c.set_line_width(w)
            c.stroke()
        for x in (60, 300, 560, 830, 1010):       # red cells in it
            y = 290 + 30 * math.sin(x * 0.01)
            ellipse(c, x, y, 22, 14, 0.2)
            c.set_source_rgba(*hexc("#c9505e"))
            c.fill()
            ellipse(c, x, y, 9, 5, 0.2)
            c.set_source_rgba(*hexc("#a83a4a"))
            c.fill()
        for x, y, rr in BRAIN_CELLS:              # nerve cells and their branches
            for k in range(6):
                a = k / 6 * TAU + r.uniform(-0.3, 0.3)
                _dendrite(c, r, x + math.cos(a) * rr * 0.8, y + math.sin(a) * rr * 0.8, a, r.uniform(160, 260),
                          rr * 0.34, 2, (0.86, 0.6, 0.7, 0.55))
            g3 = cairo.RadialGradient(x - rr * 0.3, y - rr * 0.3, 0, x, y, rr)
            g3.add_color_stop_rgba(0, *hexc("#fff1f3"))
            g3.add_color_stop_rgba(1, *hexc("#e6b2c3"))
            ellipse(c, x, y, rr, rr * 0.86, 0.3)
            c.set_source(g3)
            c.fill()
            ellipse(c, x + 3, y + 2, rr * 0.36, rr * 0.32)
            c.set_source_rgba(*hexc("#b4789a"))
            c.fill()
        for _ in range(140):                      # small specks (support cells)
            ellipse(c, r.uniform(0, W), r.uniform(0, HH), r.uniform(3, 8), r.uniform(2, 6), r.uniform(0, 3))
            c.set_source_rgba(0.72, 0.45, 0.58, r.uniform(0.15, 0.35))
            c.fill()
        return s

    return _cached(("brain_tissue", seed), build)


# ================================================================ e009: moss, wall, space
MOSS_FLOOR = 1330     # moss(): the top of the leaf the tardigrade walks on (world)
WALL_MOSS = (540, 1010)   # stone_wall(): centre of the hero moss cushion (world)


def _moss_leaf(c, x, y, L, w, ang, col, a, cells=True, curl=0.0):
    """One moss leaf: a narrow pointed blade with a midrib and a faint grid of cells (moss leaves are one cell
    thick, so the cells show). curl 0..1 folds it narrower, as moss leaves do when they dry."""
    w = w * (1 - 0.55 * curl)
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.move_to(0, 0)
    c.curve_to(L * 0.25, -w, L * 0.7, -w * 0.8, L, -w * 0.05 * (1 + 3 * curl))
    c.curve_to(L * 0.7, w * 0.8, L * 0.25, w, 0, 0)
    c.close_path()
    c.set_source_rgba(col[0], col[1], col[2], a)
    c.fill_preserve()
    c.save()
    c.clip()
    if cells:
        c.set_line_width(1.2)
        c.set_source_rgba(1, 1, 1, 0.16 * a)
        step = max(10.0, w * 0.22)
        yy = -w
        while yy < w:
            c.move_to(0, yy)
            c.line_to(L, yy)
            yy += step
        xx = step * 0.5
        k = 0
        while xx < L:
            off = step * 0.5 if k % 2 else 0.0
            c.move_to(xx, -w + off)
            c.line_to(xx, w)
            xx += step * 1.8
            k += 1
        c.stroke()
    c.restore()
    c.set_source_rgba(col[0] * 0.7, col[1] * 0.75, col[2] * 0.6, 0.55 * a)
    c.set_line_width(2.5)
    c.stroke()
    c.move_to(0, 0)                                   # midrib
    c.curve_to(L * 0.3, -w * 0.06, L * 0.6, -w * 0.06, L * 0.95, -w * 0.05 * (1 + 3 * curl))
    c.set_source_rgba(col[0] * 0.75, col[1] * 0.8, col[2] * 0.6, 0.6 * a)
    c.set_line_width(max(2.0, w * 0.08))
    c.stroke()
    c.restore()


def moss(seed=71, dry=False):
    """Down among moss leaves, magnified about 600 px per mm (a moss leaf here is ~1-2 mm long). Soft light from
    the upper left, out-of-focus leaves behind, crisper leaves at the sides, a broad leaf floor whose top is at
    MOSS_FLOOR across the middle. The water (film, drops) is drawn per frame so it can dry and come back.
    dry=True: the same place dried out: olive-brown, leaves curled in, light harsher."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        if dry:
            _grad(c, 0, HH, [(0, "#f4e6bf"), (0.5, "#dcc996"), (1, "#a8955e")])
        else:
            _grad(c, 0, HH, [(0, "#eef3cf"), (0.5, "#cfe3a8"), (1, "#86ad62")])
        c.paint()
        g = cairo.RadialGradient(240, 300, 0, 240, 300, 900)
        g.add_color_stop_rgba(0, 1, 0.98, 0.85, 0.9 if dry else 0.75)
        g.add_color_stop_rgba(1, 1, 0.98, 0.85, 0)
        c.set_source(g)
        c.paint()
        green = [hexc(h) for h in (("#a99c5e", "#94874c", "#b6a868") if dry else ("#8fc06a", "#79ad58", "#a6cf7c"))]
        for _ in range(30):                               # far leaves, soft and pale
            col = r.choice(green)
            _moss_leaf(c, r.uniform(-200, W), r.uniform(150, 1250), r.uniform(500, 900), r.uniform(90, 150),
                       r.uniform(-1.2, 0.2), col, 0.18, cells=False, curl=0.7 if dry else 0.0)
        for _ in range(16):                               # middle leaves on stems at the sides (centre kept open)
            side = r.choice((-1, 1))
            x = 540 + side * r.uniform(330, 620)
            col = r.choice(green)
            ang = (-1.9 if side < 0 else -1.25) + r.uniform(-0.35, 0.35) + (0.0 if side < 0 else 0.0)
            _moss_leaf(c, x, r.uniform(600, 1500), r.uniform(380, 620), r.uniform(70, 110), ang, col, 0.5,
                       curl=0.7 if dry else 0.0)
        # the leaf floor: two broad leaves meeting under the middle
        floor = hexc("#b5a565") if dry else hexc("#86b85c")
        _moss_leaf(c, -260, MOSS_FLOOR + 200, 1500, 260, -0.12, floor, 0.95, curl=0.25 if dry else 0.0)
        _moss_leaf(c, 1300, MOSS_FLOOR + 260, 1400, 240, math.pi + 0.1, mix(floor, hexc("#5f8f42"), 0.25), 0.9,
                   curl=0.25 if dry else 0.0)
        _grad(c, MOSS_FLOOR + 120, HH, [(0, (0, 0, 0, 0)), (1, (0.15, 0.2, 0.08, 0.45))])
        c.rectangle(0, MOSS_FLOOR + 120, W, HH - MOSS_FLOOR - 120)
        c.fill()
        for _ in range(12):                               # near leaves in the bottom corners, blurred dark
            side = r.choice((-1, 1))
            x = 540 + side * r.uniform(420, 700)
            _moss_leaf(c, x, r.uniform(1500, HH), r.uniform(500, 800), r.uniform(110, 170),
                       (-1.4 if side < 0 else -1.75) + r.uniform(-0.3, 0.3),
                       mix(r.choice(green), hexc("#3e5a28"), 0.45), 0.8, cells=False, curl=0.6 if dry else 0.0)
        for _ in range(60):                               # specks of dust / algae cells floating in the light
            ellipse(c, r.uniform(0, W), r.uniform(0, HH), r.uniform(3, 7), r.uniform(3, 7), 0)
            c.set_source_rgba(1, 1, 0.9, r.uniform(0.15, 0.4))
            c.fill()
        return s

    return _cached(("moss", seed, dry), build)


def stone_wall(seed=72):
    """An old garden wall at human scale: soft sky, a hedge behind, a wall of rounded weathered stones with moss
    cushions in its cracks and along the top; the hero cushion at WALL_MOSS (centre of the frame)."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, 700, [(0, "#fbf0d6"), (1, "#e4ecc6")])
        c.paint()
        _blob_trees(c, r, 640, ("#a9c88a", "#93b878"), 28, (90, 170))
        _grad(c, 560, HH, [(0, "#c9bca4"), (1, "#a89a82")])                  # mortar behind the stones
        c.rectangle(0, 560, W, HH - 560)
        c.fill()
        y = 580
        row = 0
        while y < HH:
            h = r.uniform(120, 170)
            x = -r.uniform(0, 120) - (60 if row % 2 else 0)
            while x < W + 40:
                w = r.uniform(160, 260)
                tone = mix(hexc("#d8cdb8"), hexc("#b9ab94"), r.random())
                c.save()
                c.translate(x + w / 2, y + h / 2)
                c.scale(w / 2 - 6, h / 2 - 6)
                c.arc(0, 0, 1, 0, TAU)
                c.restore()
                c.set_source_rgba(*tone)
                c.fill_preserve()
                c.set_source_rgba(0.45, 0.38, 0.3, 0.35)
                c.set_line_width(3)
                c.stroke()
                ellipse(c, x + w * 0.4, y + h * 0.32, w * 0.28, h * 0.14, -0.1)   # light on top
                c.set_source_rgba(1, 1, 0.95, 0.18)
                c.fill()
                for _ in range(4):                                               # lichen dots
                    ellipse(c, x + r.uniform(20, w - 20), y + r.uniform(20, h - 20), r.uniform(4, 12),
                            r.uniform(3, 9), 0)
                    c.set_source_rgba(*hexc(r.choice(("#c9c08a", "#a9b58a", "#e0d39a")), 0.5))
                    c.fill()
                x += w
            y += h
            row += 1

        def cushion(cx, cy, rw, rh, n):
            for _ in range(n):
                a = r.uniform(math.pi, TAU)
                d = r.random() ** 0.5
                px, py = cx + math.cos(a) * rw * d, cy + math.sin(a) * rh * d * 0.9
                col = mix(hexc("#6f9e48"), hexc("#a6cf72"), r.random())
                c.arc(px, py, r.uniform(8, 18), 0, TAU)
                c.set_source_rgba(*col)
                c.fill()
            ellipse(c, cx, cy + 4, rw, rh * 0.22)
            c.set_source_rgba(0.3, 0.38, 0.18, 0.35)
            c.fill()
        for k in range(9):                                                       # moss along the top of the wall
            cushion(60 + k * 125 + r.uniform(-30, 30), 600, r.uniform(60, 90), r.uniform(40, 60), 90)
        for _ in range(6):                                                       # small cushions in the cracks
            cushion(r.choice((r.uniform(60, 300), r.uniform(780, 1020))), r.uniform(900, 1900), r.uniform(40, 70),
                    r.uniform(26, 40), 60)
        cushion(WALL_MOSS[0], WALL_MOSS[1] + 40, 200, 150, 520)                    # the hero cushion
        for _ in range(140):                                                     # its tips catch the light
            a = r.uniform(math.pi * 1.05, math.pi * 1.95)
            d = r.random() ** 0.5
            ellipse(c, WALL_MOSS[0] + math.cos(a) * 190 * d, WALL_MOSS[1] + 40 + math.sin(a) * 140 * d, 5, 3, 0)
            c.set_source_rgba(0.85, 0.95, 0.6, 0.7)
            c.fill()
        return s

    return _cached(("stone_wall", seed), build)


EARTH_TOP = 1500      # space(): the top of the Earth's curve at x 540 (world)


def space(seed=73):
    """Low Earth orbit: deep navy sky with stars, the sun's glow at the upper left, the curved blue Earth below
    (top of the curve at EARTH_TOP) with clouds and a thin bright rim of air."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, HH, [(0, "#0d1426"), (0.6, "#16213b"), (1, "#22345a")])
        c.paint()
        g = cairo.RadialGradient(120, 260, 0, 120, 260, 700)
        g.add_color_stop_rgba(0, 1, 0.95, 0.8, 0.55)
        g.add_color_stop_rgba(1, 1, 0.95, 0.8, 0)
        c.set_source(g)
        c.paint()
        for _ in range(260):
            x, y = r.uniform(0, W), r.uniform(0, EARTH_TOP)
            c.arc(x, y, r.choice((1.0, 1.4, 2.0, 2.6)), 0, TAU)
            c.set_source_rgba(1, 1, 0.95, r.uniform(0.35, 0.95))
            c.fill()
        R = 2600
        ex, ey = 540, EARTH_TOP + R
        for w, a in ((60, 0.10), (34, 0.18), (14, 0.5)):                       # the air's glow
            c.arc(ex, ey, R + w * 0.5, 0, TAU)
            c.set_source_rgba(0.55, 0.8, 1.0, a)
            c.set_line_width(w)
            c.stroke()
        g = cairo.RadialGradient(ex - 600, ey - R, 100, ex, ey, R)
        g.add_color_stop_rgba(0, *hexc("#6fb4e6"))
        g.add_color_stop_rgba(0.9, *hexc("#2f6fae"))
        g.add_color_stop_rgba(1, *hexc("#1e4f88"))
        c.arc(ex, ey, R, 0, TAU)
        c.set_source(g)
        c.fill()
        c.save()
        c.arc(ex, ey, R, 0, TAU)
        c.clip()
        for _ in range(26):                                                      # land and cloud swirls
            x, y = r.uniform(-100, W + 100), r.uniform(EARTH_TOP + 20, HH)
            ellipse(c, x, y, r.uniform(80, 220), r.uniform(18, 50), r.uniform(-0.2, 0.2))
            c.set_source_rgba(*hexc(r.choice(("#7fae6a", "#c9b27a")), 0.45))
            c.fill()
        for _ in range(40):
            x, y = r.uniform(-100, W + 100), r.uniform(EARTH_TOP + 10, HH)
            ellipse(c, x, y, r.uniform(60, 200), r.uniform(10, 30), r.uniform(-0.15, 0.15))
            c.set_source_rgba(1, 1, 1, r.uniform(0.35, 0.7))
            c.fill()
        c.restore()
        return s

    return _cached(("space", seed), build)


# ================================================================ the salt lake (episode 010)
LAKE_WATER = 1240     # salt_lake(): the water line (world)
LAKE_BED = 1470       # salt_lake(): the lake bed the flamingos stand on
SHALLOW_BED = 1600    # shallows(): the bed


def _far_flamingo(c, x, y, h, col, flip):
    """A far-away flamingo: a blob on two legs with an S of a neck, and its reflection."""
    d = -1 if flip else 1
    for refl in (0, 1):
        c.save()
        c.translate(x, y)
        if refl:
            c.scale(1, -0.55)
        a = 0.28 if refl else 0.9
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for lx in (-0.04, 0.05):
            c.move_to(lx * h, -h * 0.5)
            c.line_to(lx * h, 0)
        c.set_source_rgba(*col[:3], a * 0.8)
        c.set_line_width(max(1.2, h * 0.035))
        c.stroke()
        ellipse(c, 0, -h * 0.58, h * 0.2, h * 0.115, -0.15 * d)
        c.set_source_rgba(*col[:3], a)
        c.fill()
        c.move_to(d * h * 0.15, -h * 0.6)
        c.curve_to(d * h * 0.34, -h * 0.62, d * h * 0.1, -h * 0.82, d * h * 0.24, -h * 0.96)
        c.set_line_width(max(1.5, h * 0.05))
        c.stroke()
        c.arc(d * h * 0.26, -h * 0.97, h * 0.045, 0, TAU)
        c.fill()
        c.restore()


def salt_lake(seed=81):
    """A shallow salt lake on a hazy warm day, cut open at the water line like an aquarium: sky, low hills, a white
    salt shore and a far flock; the far water runs back to the shore; below LAKE_WATER we look into the water
    from the side, down to the pale bed at LAKE_BED. Leave the middle free for the birds."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, 900, [(0, "#bfdfee"), (0.6, "#e3eef0"), (1, "#f8e8da")])
        c.rectangle(0, 0, W, 900)
        c.fill()
        for _ in range(7):                                   # thin high cloud
            ellipse(c, r.uniform(0, W), r.uniform(120, 620), r.uniform(160, 380), r.uniform(14, 34), r.uniform(-0.05, 0.05))
            c.set_source_rgba(1, 1, 1, r.uniform(0.25, 0.5))
            c.fill()
        c.move_to(0, 878)                                    # low hills in the haze
        for x in range(0, W + 40, 40):
            c.line_to(x, 866 - 22 * math.sin(x / 190 + 1) - 12 * math.sin(x / 71))
        c.line_to(W, 900)
        c.line_to(0, 900)
        c.close_path()
        c.set_source_rgba(*hexc("#c3b7c9"))
        c.fill()
        c.rectangle(0, 884, W, 22)                           # the white salt shore
        c.set_source_rgba(*hexc("#fbf6ee"))
        c.fill()
        _grad(c, 900, LAKE_WATER, [(0, "#f3d3cd"), (0.35, "#d6dcd6"), (1, "#a8d6d0")])
        c.rectangle(0, 900, W, LAKE_WATER - 900)             # the far water: rosy with haze, aqua close by
        c.fill()
        for _ in range(60):                                  # soft streaks on the surface
            y = r.uniform(906, LAKE_WATER - 6)
            w = r.uniform(30, 160) * (0.4 + (y - 900) / 340)
            x = r.uniform(-50, W)
            c.move_to(x, y)
            c.line_to(x + w, y)
            c.set_source_rgba(1, 1, 1, r.uniform(0.12, 0.3))
            c.set_line_width(r.uniform(1.5, 3.5))
            c.stroke()
        for i in range(17):                                  # the far flock, mostly at the sides
            x = r.choice((r.uniform(20, 330), r.uniform(760, 1060), r.uniform(20, 1060)))
            y = r.uniform(908, 960)
            h = 26 + (y - 905) * 0.5
            _far_flamingo(c, x, y, h, mix(hexc("#f3a7ad"), hexc("#f7c9c6"), r.random()), r.random() < 0.5)
        _grad(c, LAKE_WATER, LAKE_BED, [(0, "#c6e8df"), (1, "#93ccc1")])
        c.rectangle(0, LAKE_WATER, W, LAKE_BED - LAKE_WATER + 20)  # into the water, from the side
        c.fill()
        _grad(c, LAKE_BED - 10, HH, [(0, "#efe3cd"), (0.25, "#dccaa9"), (1, "#bfa67f")])
        c.move_to(0, LAKE_BED)                               # the bed: pale salty mud
        for x in range(0, W + 30, 30):
            c.line_to(x, LAKE_BED + 5 * math.sin(x / 90) + 3 * math.sin(x / 37))
        c.line_to(W, HH)
        c.line_to(0, HH)
        c.close_path()
        c.fill()
        for _ in range(90):
            ellipse(c, r.uniform(0, W), r.uniform(LAKE_BED + 14, HH), r.uniform(6, 30), r.uniform(3, 9), r.uniform(-0.2, 0.2))
            c.set_source_rgba(*mix(hexc("#fbf3e2"), hexc("#b79a70"), r.random())[:3], 0.35)
            c.fill()
        return s

    return _cached(("salt_lake", seed), build)


def lake_water(c, t, a=1.0):
    """Drawn over the birds in salt_lake(): the water in front of their legs and the bright water line."""
    c.rectangle(-400, LAKE_WATER, W + 800, LAKE_BED - LAKE_WATER + 4)
    c.set_source_rgba(0.62, 0.84, 0.8, 0.36 * a)
    c.fill()
    c.move_to(-400, LAKE_WATER)
    for x in range(-400, W + 420, 20):
        c.line_to(x, LAKE_WATER + 2.5 * math.sin(x / 46 + t * 1.6) + 1.5 * math.sin(x / 19 - t * 2.3))
    c.set_source_rgba(1, 1, 1, 0.85 * a)
    c.set_line_width(4)
    c.stroke()


def lake_glints(c, t, a=1.0):
    """Glints on the far water of salt_lake(): drawn BEHIND the birds (their bodies are above the water)."""
    r = rng(4)
    for i in range(26):
        x, y = r.uniform(0, W), r.uniform(915, LAKE_WATER - 12)
        k = 0.5 + 0.5 * math.sin(t * 1.7 + i * 2.1)
        w = (12 + 30 * (y - 900) / 340) * k
        c.move_to(x - w, y)
        c.line_to(x + w, y)
        c.set_source_rgba(1, 1, 1, 0.5 * k * a)
        c.set_line_width(2.5)
        c.stroke()


def _open_water(c, r, stops, rays=7, specks=900):
    _grad(c, 0, HH, stops)
    c.paint()
    for _ in range(rays):                                    # soft light from above
        x0, w = r.uniform(-200, W), r.uniform(90, 260)
        c.move_to(x0, 0)
        c.line_to(x0 + w, 0)
        c.line_to(x0 + w + 420, HH)
        c.line_to(x0 + 300, HH)
        c.close_path()
        g = cairo.LinearGradient(0, 0, 0, HH)
        g.add_color_stop_rgba(0, 1, 1, 0.95, 0.16)
        g.add_color_stop_rgba(1, 1, 1, 0.95, 0)
        c.set_source(g)
        c.fill()
    for _ in range(22):                                      # out-of-focus blobs
        x, y, rad = r.uniform(0, W), r.uniform(0, HH), r.uniform(40, 150)
        g = cairo.RadialGradient(x, y, 0, x, y, rad)
        g.add_color_stop_rgba(0, 1, 1, 1, 0.10)
        g.add_color_stop_rgba(1, 1, 1, 1, 0)
        c.arc(x, y, rad, 0, TAU)
        c.set_source(g)
        c.fill()
    for _ in range(specks):                                  # the green haze: algae far too small to draw one by one
        c.arc(r.uniform(0, W), r.uniform(0, HH), r.uniform(0.8, 2.2), 0, TAU)
        c.set_source_rgba(0.36, 0.6, 0.28, r.uniform(0.1, 0.32))
        c.fill()


def brine(seed=82):
    """Open water of the salt lake, magnified about 44 px per mm: a brine shrimp (1 cm) is ~440 px long. Pale
    aqua, light from above, a green haze of algae. At this size there is no surface and no bottom in view."""
    def build():
        s, c = new_surface(W, HH)
        _open_water(c, rng(seed), [(0, "#e4f5ee"), (0.35, "#b9e0d6"), (0.75, "#90ccc1"), (1, "#78b9b0")])
        return s

    return _cached(("brine", seed), build)


def shallows(seed=83):
    """The same water at about 4.5 px per mm (a flamingo's head is ~450 px, a brine shrimp ~50 px), near the bed
    (SHALLOW_BED): where the flamingo's bill works."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _open_water(c, r, [(0, "#d4eee6"), (0.4, "#a9d8ce"), (1, "#86c4ba")], rays=6, specks=500)
        _grad(c, SHALLOW_BED - 10, HH, [(0, "#efe3cd"), (0.3, "#dccaa9"), (1, "#bfa67f")])
        c.move_to(0, SHALLOW_BED)
        for x in range(0, W + 30, 30):
            c.line_to(x, SHALLOW_BED + 10 * math.sin(x / 130) + 5 * math.sin(x / 47))
        c.line_to(W, HH)
        c.line_to(0, HH)
        c.close_path()
        c.fill()
        for _ in range(60):
            ellipse(c, r.uniform(0, W), r.uniform(SHALLOW_BED + 20, HH), r.uniform(10, 60), r.uniform(4, 12), r.uniform(-0.15, 0.15))
            c.set_source_rgba(*mix(hexc("#fbf3e2"), hexc("#b79a70"), r.random())[:3], 0.35)
            c.fill()
        return s

    return _cached(("shallows", seed), build)


# ================================================================ the frog pond (episode 011)
PADS = [(540, 1190, 420, 2.2), (292, 560, 215, 0.4), (905, 560, 150, 4.0), (70, 1780, 190, 5.3), (1010, 1800, 230, 3.4)]
BANK_GROUND = 1370    # pond_bank(): where a frog sits
POND_WATER = 1270     # pond_section(): the water line
POND_BED = 1450       # pond_section(): the bed a heron stands on


def _water_top(c, r):
    """Dark, clear pond water seen from straight above."""
    g = cairo.RadialGradient(540, 1000, 100, 540, 1000, 1300)
    g.add_color_stop_rgba(0, *hexc("#8cc4bd"))
    g.add_color_stop_rgba(0.55, *hexc("#5f9f9f"))
    g.add_color_stop_rgba(1, *hexc("#3c7478"))
    c.set_source(g)
    c.paint()
    for _ in range(70):                                      # weeds and stones showing through, very soft
        ellipse(c, r.uniform(0, W), r.uniform(0, HH), r.uniform(30, 130), r.uniform(16, 60), r.uniform(0, 3))
        c.set_source_rgba(*mix(hexc("#2c6468"), hexc("#a9d6c6"), r.random())[:3], 0.10)
        c.fill()
    for _ in range(46):                                      # sky caught on small ripples
        x, y, w = r.uniform(-40, W), r.uniform(0, HH), r.uniform(40, 150)
        c.move_to(x, y)
        c.curve_to(x + w * 0.3, y - 9, x + w * 0.7, y + 9, x + w, y)
        c.set_source_rgba(1, 1, 1, r.uniform(0.08, 0.22))
        c.set_line_width(r.uniform(2, 5))
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()


def _pad(c, r, x, y, rad, notch):
    """A lily pad from above: a disc with one narrow cut, veins running out from the middle."""
    def shape(dx=0.0, dy=0.0, k=1.0):
        c.new_path()
        n = 60
        for i in range(n + 1):
            a = notch + 0.13 + (TAU - 0.26) * i / n
            rr = rad * k * (1 + 0.012 * math.sin(a * 7 + notch) + 0.008 * math.sin(a * 13))
            c.line_to(x + dx + math.cos(a) * rr, y + dy + math.sin(a) * rr)
        c.line_to(x + dx + math.cos(notch) * rad * 0.10, y + dy + math.sin(notch) * rad * 0.10)
        c.close_path()
    for d, a in ((26, 0.10), (16, 0.12), (8, 0.14)):         # shadow on the water
        shape(d * 0.5, d)
        c.set_source_rgba(0.05, 0.18, 0.2, a)
        c.fill()
    shape()
    g = cairo.RadialGradient(x - rad * 0.3, y - rad * 0.35, rad * 0.1, x, y, rad * 1.05)
    g.add_color_stop_rgba(0, *hexc("#5d9c74"))
    g.add_color_stop_rgba(0.7, *hexc("#3f7f62"))
    g.add_color_stop_rgba(1, *hexc("#316a55"))
    c.set_source(g)
    c.fill()
    c.save()
    shape()
    c.clip()
    for i in range(17):
        a = notch + TAU * (i + 0.5) / 17
        ex, ey = x + math.cos(a) * rad * 0.94, y + math.sin(a) * rad * 0.94
        c.move_to(x, y)
        c.curve_to(x + math.cos(a + 0.06) * rad * 0.4, y + math.sin(a + 0.06) * rad * 0.4,
                   x + math.cos(a) * rad * 0.7, y + math.sin(a) * rad * 0.7, ex, ey)
        c.set_source_rgba(*hexc("#a6d3a4")[:3], 0.34)
        c.set_line_width(max(2.0, rad * 0.011))
        c.stroke()
        for sd in (-1, 1):                                   # each vein forks near the rim
            mx, my = x + math.cos(a) * rad * 0.66, y + math.sin(a) * rad * 0.66
            c.move_to(mx, my)
            c.line_to(x + math.cos(a + sd * 0.1) * rad * 0.93, y + math.sin(a + sd * 0.1) * rad * 0.93)
            c.set_source_rgba(*hexc("#a6d3a4")[:3], 0.24)
            c.set_line_width(max(1.5, rad * 0.007))
            c.stroke()
    for _ in range(int(rad / 8)):                            # blotches
        a, d = r.uniform(0, TAU), rad * math.sqrt(r.random())
        ellipse(c, x + math.cos(a) * d, y + math.sin(a) * d, r.uniform(8, 34), r.uniform(6, 22), r.uniform(0, 3))
        c.set_source_rgba(*mix(hexc("#2d6350"), hexc("#7fb583"), r.random())[:3], 0.14)
        c.fill()
    c.restore()
    shape(k=0.985)
    c.set_source_rgba(*hexc("#b5d9a2")[:3], 0.5)             # the thin pale rim
    c.set_line_width(max(3.0, rad * 0.016))
    c.stroke()


def water_top(seed=91):
    """Pond water from straight above, nothing floating on it (a frog swimming, seen from above)."""
    def build():
        s, c = new_surface(W, HH)
        _water_top(c, rng(seed))
        return s

    return _cached(("water_top", seed), build)


def lily_pads(seed=91):
    """The same water with lily pads (PADS = (x, y, radius, notch angle)); the hero pad is PADS[0], in the middle."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _water_top(c, r)
        for x, y, rad, notch in PADS[::-1]:
            _pad(c, r, x, y, rad, notch)
        return s

    return _cached(("lily_pads", seed), build)


def pond_bank(seed=92):
    """The edge of a pond at a frog's eye level: soft far bank, bright water, and a mossy ledge (BANK_GROUND)
    running right across for a frog to sit on and jump along."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, 900, [(0, "#f9eed3"), (0.6, "#e4efd3"), (1, "#cbe1c4")])
        c.paint()
        _blob_trees(c, r, 800, ("#bcd6a6", "#a3c590"), 30, (90, 190))
        for _ in range(26):                                  # out-of-focus reeds on the far bank
            x, hh = r.uniform(-20, W + 20), r.uniform(180, 430)
            c.move_to(x, 900)
            c.curve_to(x + 8, 900 - hh * 0.5, x + r.uniform(-25, 25), 900 - hh * 0.8, x + r.uniform(-40, 40), 900 - hh)
            c.set_source_rgba(*mix(hexc("#9dbf83"), hexc("#7fa968"), r.random())[:3], 0.5)
            c.set_line_width(r.uniform(9, 20))
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke()
        _grad(c, 880, 1400, [(0, "#cfe6dc"), (0.35, "#9fd0cf"), (1, "#68a7ae")])
        c.rectangle(0, 884, W, 560)
        c.fill()
        for _ in range(70):
            y = r.uniform(895, 1330)
            w = r.uniform(40, 200) * (0.35 + (y - 890) / 440)
            x = r.uniform(-80, W)
            c.move_to(x, y)
            c.line_to(x + w, y)
            c.set_source_rgba(1, 1, 1, r.uniform(0.12, 0.34))
            c.set_line_width(r.uniform(2, 5))
            c.stroke()
        for x, y, rx in ((160, 1010, 90), (830, 980, 70), (950, 1120, 120), (380, 1090, 110)):   # pads on the water
            ellipse(c, x, y, rx, rx * 0.2)
            c.set_source_rgba(*hexc("#5b9a6c")[:3], 0.85)
            c.fill()
            ellipse(c, x - rx * 0.1, y - rx * 0.03, rx * 0.8, rx * 0.13)
            c.set_source_rgba(*hexc("#8cc08a")[:3], 0.6)
            c.fill()

        def ledge(dy=0.0):
            c.move_to(-20, BANK_GROUND - 18 + dy)
            for x in range(0, W + 40, 30):
                c.line_to(x, BANK_GROUND - 26 + dy + 6 * math.sin(x / 120) + 4 * math.sin(x / 43))
            c.line_to(W + 20, HH)
            c.line_to(-20, HH)
            c.close_path()
        ledge(-8)
        c.set_source_rgba(1, 1, 1, 0.35)                     # wet edge
        c.fill()
        ledge()
        _grad(c, BANK_GROUND - 30, HH, [(0, "#a9b86a"), (0.12, "#8a8a52"), (0.4, "#7d6647"), (1, "#584632")])
        c.fill()
        for _ in range(420):                                 # moss
            x, y = r.uniform(-10, W + 10), BANK_GROUND + r.uniform(-30, 40)
            ellipse(c, x, y, r.uniform(8, 24), r.uniform(5, 12), r.uniform(-0.3, 0.3))
            c.set_source_rgba(*mix(hexc("#7f9f4c"), hexc("#b7c976"), r.random())[:3], 0.55)
            c.fill()
        for _ in range(90):                                  # pebbles and roots in the mud below
            ellipse(c, r.uniform(0, W), r.uniform(BANK_GROUND + 80, HH), r.uniform(8, 34), r.uniform(5, 18), r.uniform(0, 3))
            c.set_source_rgba(*mix(hexc("#4c3b29"), hexc("#b09a72"), r.random())[:3], 0.4)
            c.fill()
        return s

    return _cached(("pond_bank", seed), build)


def pond_section(seed=93):
    """A reedy pond at heron scale, cut open at the water line (POND_WATER) like salt_lake(): soft trees, the far
    bank, reeds at both sides; below we look into green water down to the muddy bed (POND_BED)."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, 960, [(0, "#cfe5ea"), (0.5, "#eef1de"), (1, "#f7ead0")])
        c.paint()
        _blob_trees(c, r, 800, ("#c3d8b4", "#aecb9e"), 34, (90, 180))
        _blob_trees(c, r, 900, ("#a2c38a", "#8bb174"), 34, (60, 120))
        _grad(c, 950, POND_WATER, [(0, "#d7e7cf"), (0.4, "#b0d5cb"), (1, "#7fb9b4")])
        c.rectangle(0, 955, W, POND_WATER - 955)
        c.fill()
        c.rectangle(0, 948, W, 14)
        c.set_source_rgba(*hexc("#7f9c5c")[:3], 0.8)
        c.fill()
        for _ in range(60):                                  # tree reflections and streaks
            y = r.uniform(965, POND_WATER - 8)
            w = r.uniform(30, 170) * (0.4 + (y - 955) / 320)
            x = r.uniform(-50, W)
            c.move_to(x, y)
            c.line_to(x + w, y)
            c.set_source_rgba(*r.choice(((1, 1, 1), hexc("#6f9d78")[:3])), r.uniform(0.12, 0.3))
            c.set_line_width(r.uniform(1.5, 4))
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke()
        for _ in range(9):                                   # far lily pads
            x, y = r.uniform(40, 1040), r.uniform(1000, 1170)
            rr = 12 + (y - 980) * 0.11
            ellipse(c, x, y, rr, rr * 0.28)
            c.set_source_rgba(*mix(hexc("#5f9a62"), hexc("#86b673"), r.random())[:3], 0.9)
            c.fill()
        _grad(c, POND_WATER, POND_BED, [(0, "#a9d3bf"), (1, "#6ea592")])
        c.rectangle(0, POND_WATER, W, POND_BED - POND_WATER + 20)
        c.fill()
        _grad(c, POND_BED - 10, HH, [(0, "#a08e62"), (0.25, "#836f4c"), (1, "#574835")])
        c.move_to(0, POND_BED)
        for x in range(0, W + 30, 30):
            c.line_to(x, POND_BED + 6 * math.sin(x / 100) + 4 * math.sin(x / 41))
        c.line_to(W, HH)
        c.line_to(0, HH)
        c.close_path()
        c.fill()
        for _ in range(90):
            ellipse(c, r.uniform(0, W), r.uniform(POND_BED + 14, HH), r.uniform(6, 26), r.uniform(4, 12), r.uniform(-0.3, 0.3))
            c.set_source_rgba(*mix(hexc("#5b4a34"), hexc("#c2b084"), r.random())[:3], 0.38)
            c.fill()
        for x0, n in ((14, 13), (1062, 15)):                 # reeds at the sides, rooted in the bed
            for _ in range(n):
                x, hh = x0 + r.uniform(-60, 60), r.uniform(430, 800)
                lean = r.uniform(-34, 34)
                c.move_to(x, POND_BED + 8)
                c.curve_to(x + 4, POND_BED - hh * 0.4, x + lean * 0.5, POND_BED - hh * 0.75, x + lean, POND_BED - hh)
                c.set_source_rgba(*mix(hexc("#86a85a"), hexc("#557f3d"), r.random()))
                c.set_line_width(r.uniform(5, 10))
                c.stroke()
                if r.random() < 0.35:                        # a brown cattail head
                    c.move_to(x + lean, POND_BED - hh)
                    c.line_to(x + lean * 1.04, POND_BED - hh - 62)
                    c.set_source_rgba(*hexc("#7a5233"))
                    c.set_line_width(17)
                    c.stroke()
        return s

    return _cached(("pond_section", seed), build)


def pond_water(c, t, a=1.0):
    """Drawn over the animals in pond_section(): green water in front of their legs and the bright water line."""
    c.rectangle(-400, POND_WATER, W + 800, POND_BED - POND_WATER + 6)
    c.set_source_rgba(0.50, 0.74, 0.62, 0.36 * a)
    c.fill()
    c.move_to(-400, POND_WATER)
    for x in range(-400, W + 420, 20):
        c.line_to(x, POND_WATER + 2.5 * math.sin(x / 46 + t * 1.6) + 1.5 * math.sin(x / 19 - t * 2.3))
    c.set_source_rgba(1, 1, 1, 0.8 * a)
    c.set_line_width(4)
    c.stroke()


def pond_glints(c, t, a=1.0):
    """Glints on the far water of pond_section(), drawn behind the animals."""
    r = rng(4)
    for i in range(24):
        x, y = r.uniform(0, W), r.uniform(970, POND_WATER - 12)
        k = 0.5 + 0.5 * math.sin(t * 1.7 + i * 2.1)
        w = (10 + 30 * (y - 955) / 315) * k
        c.move_to(x - w, y)
        c.line_to(x + w, y)
        c.set_source_rgba(1, 1, 1, 0.5 * k * a)
        c.set_line_width(2.5)
        c.stroke()


def ripples_top(c, t, n=16, seed=6, a=0.35):
    """Slow glints sliding over the water in water_top() / lily_pads()."""
    r = rng(seed)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        x, y, w = r.uniform(0, W), r.uniform(150, HH - 100), r.uniform(50, 130)
        x += 26 * math.sin(t * 0.5 + i)
        k = 0.5 + 0.5 * math.sin(t * 1.1 + i * 1.9)
        c.move_to(x - w / 2, y)
        c.curve_to(x - w * 0.2, y - 8, x + w * 0.2, y + 8, x + w / 2, y)
        c.set_source_rgba(1, 1, 1, a * k)
        c.set_line_width(4)
        c.stroke()


# ---------------------------------------------------------------- the tundra (e012)
TUNDRA_GROUND = 1400  # tundra(): where a reindeer stands (world)
SOIL_TOP = 620        # soil_section(): the surface of the ground, cut open (world)


def _fell(c, pts, stops):
    """A far hill: smooth ridge line through pts, down past the bottom."""
    c.move_to(-40, HH)
    c.line_to(-40, pts[0][1])
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        c.curve_to((x0 + x1) / 2, y0, (x0 + x1) / 2, y1, x1, y1)
    c.line_to(W + 40, HH)
    c.close_path()
    _grad(c, min(p[1] for p in pts), max(p[1] for p in pts) + 260, stops)
    c.fill()


def _birch(c, r, x, y, hh, leaf, snow):
    """A low, crooked mountain birch."""
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(4):
        a = -math.pi / 2 + r.uniform(-0.55, 0.55)
        px, py = x + r.uniform(-8, 8), y
        w = hh * 0.055
        for _ in range(5):
            a += r.uniform(-0.28, 0.28)
            qx, qy = px + math.cos(a) * hh * 0.22, py + math.sin(a) * hh * 0.22
            c.move_to(px, py)
            c.line_to(qx, qy)
            c.set_source_rgba(*hexc("#8a7f74" if snow else "#7d6f60")[:3], 0.85)
            c.set_line_width(max(1.6, w))
            c.stroke()
            for _ in range(0 if leaf is None else 5):
                ellipse(c, qx + r.uniform(-24, 24), qy + r.uniform(-22, 18), r.uniform(9, 19), r.uniform(7, 14), r.uniform(0, 3))
                c.set_source_rgba(*mix(hexc(leaf[0]), hexc(leaf[1]), r.random())[:3], 0.62)
                c.fill()
            if snow:
                ellipse(c, (px + qx) / 2, (py + qy) / 2 - w, hh * 0.075, w * 0.9, a)
                c.set_source_rgba(1, 1, 1, 0.85)
                c.fill()
            px, py, w = qx, qy, w * 0.74


def tundra(season="summer", seed=101):
    """Open tundra with low fells behind and level ground at TUNDRA_GROUND. season: summer (green, warm light),
    winter (deep snow, a low pink and blue sky), spring (melting snow over brown grass)."""
    S = {
        "summer": dict(sky=("#fbeecb", "#e3eed6", "#c9dfd2"), far=("#a9bfae", "#c2d2b6"), mid=("#8fae86", "#a9c08a"),
                       near=("#b3bd6c", "#8aa052", "#5f6f3c", "#4a4a2e"), leaf=("#7fa050", "#a9bc62")),
        "winter": dict(sky=("#b9c8e2", "#e9d6de", "#fbe9d8"), far=("#c3cfe4", "#e3e8f2"), mid=("#d3dcec", "#eef2f8"),
                       near=("#ffffff", "#eaf0f8", "#cddaeb", "#b3c4dc"), leaf=None),
        "spring": dict(sky=("#dfe9f0", "#f3ecd9", "#f8efdc"), far=("#bccbd6", "#dfe6e8"), mid=("#b3b99f", "#cfcdb0"),
                       near=("#b9a876", "#988658", "#6d5e3e", "#51432e"), leaf=None),
    }[season]

    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 100, 1060, [(0, S["sky"][0]), (0.55, S["sky"][1]), (1, S["sky"][2])])
        c.paint()
        sx, sy = (820, 930) if season == "winter" else (270, 420)
        g = cairo.RadialGradient(sx, sy, 0, sx, sy, 620)
        g.add_color_stop_rgba(0, 1, 0.95, 0.82, 0.85)
        g.add_color_stop_rgba(1, 1, 0.95, 0.82, 0)
        c.set_source(g)
        c.paint()
        for _ in range(16):                                  # thin high clouds
            x, y = r.uniform(-100, W + 100), r.uniform(330, 860)
            ellipse(c, x, y, r.uniform(90, 260), r.uniform(6, 20))
            c.set_source_rgba(1, 1, 1, r.uniform(0.12, 0.34))
            c.fill()
        _fell(c, [(-40, 1010), (170, 890), (390, 985), (640, 850), (860, 965), (1120, 900)], [(0, S["far"][0]), (1, S["far"][1])])
        if season != "winter":                               # old snow lying in the gullies
            for x, y, w, a in ((178, 936, 40, 0.5), (632, 912, 48, -0.4), (690, 948, 42, 0.5), (1066, 950, 42, -0.3)):
                ellipse(c, x, y, w, 10, a)
                c.set_source_rgba(1, 1, 1, 0.7)
                c.fill()
        else:
            for x0, y0, x1, y1 in ((632, 886, 570, 965), (652, 890, 735, 962), (162, 922, 108, 982), (182, 922, 240, 972)):
                c.move_to(x0, y0)
                c.line_to(x1, y1)
                c.set_source_rgba(*hexc("#a9b9d6")[:3], 0.35)
                c.set_line_width(12)
                c.stroke()
        _fell(c, [(-40, 1120), (260, 1050), (560, 1110), (880, 1035), (1120, 1090)], [(0, S["mid"][0]), (1, S["mid"][1])])
        for _ in range(15):
            x = r.choice((r.uniform(-10, 330), r.uniform(760, W + 10)))
            _birch(c, r, x, r.uniform(1120, 1190), r.uniform(60, 120), S["leaf"], season == "winter")
        _fell(c, [(-40, 1215), (300, 1190), (620, 1212), (900, 1186), (1120, 1204)], [(0, S["near"][0]), (0.35, S["near"][1])])
        _grad(c, TUNDRA_GROUND - 170, HH, [(0, S["near"][0]), (0.16, S["near"][1]), (0.5, S["near"][2]), (1, S["near"][3])])
        c.rectangle(0, 1240, W, HH - 1240)
        g = c.get_source()
        c.new_path()
        c.push_group()
        c.set_source(g)
        c.paint()
        grp = c.pop_group()
        m = cairo.LinearGradient(0, 1205, 0, 1290)
        m.add_color_stop_rgba(0, 0, 0, 0, 0)
        m.add_color_stop_rgba(1, 0, 0, 0, 1)
        c.set_source(grp)
        c.mask(m)
        if season == "summer":
            for _ in range(330):                             # cushions of moss, lichen and low leaves
                x, y = r.uniform(-20, W + 20), r.uniform(1235, HH)
                k = 0.4 + (y - 1235) / 500
                ellipse(c, x, y, r.uniform(16, 50) * k, r.uniform(5, 12) * k, r.uniform(-0.15, 0.15))
                c.set_source_rgba(*hexc(r.choice(("#8ea356", "#6f8a44", "#d9d6b4", "#b7a35c", "#c8834e")))[:3], 0.34)
                c.fill()
            _grass_blades(c, r, 1250, 1380, 130, ("#8aa052", "#b4b968"), (18, 46), (3, 5), 0.7)
            _grass_blades(c, r, 1480, HH + 40, 190, ("#6f8a44", "#4f6634"), (46, 120), (5, 10), 0.8)
            for _ in range(46):                              # cotton grass
                x, y = r.uniform(0, W), r.uniform(1480, HH)
                hh = r.uniform(60, 120)
                c.move_to(x, y)
                c.line_to(x + 8, y - hh)
                c.set_source_rgba(*hexc("#8a8f54")[:3], 0.9)
                c.set_line_width(3)
                c.stroke()
                ellipse(c, x + 8, y - hh - 4, 11, 13)
                c.set_source_rgba(1, 1, 0.97, 0.92)
                c.fill()
        elif season == "winter":
            for _ in range(60):                              # blue hollows and bright crests
                x, y = r.uniform(-60, W + 60), r.uniform(1250, HH)
                k = 0.4 + (y - 1235) / 500
                ellipse(c, x, y, r.uniform(70, 210) * k, r.uniform(6, 18) * k, r.uniform(-0.06, 0.06))
                c.set_source_rgba(*(hexc("#b9cae4")[:3] if r.random() < 0.6 else (1, 1, 1)), 0.34)
                c.fill()
            for _ in range(26):                              # dry grass poking through
                x, y = r.uniform(0, W), r.uniform(1440, HH)
                for q in range(3):
                    c.move_to(x + q * 5, y)
                    c.curve_to(x + q * 5, y - 20, x + q * 9 + 4, y - 36, x + q * 12 + 10, y - 44)
                    c.set_source_rgba(*hexc("#b39a6c")[:3], 0.8)
                    c.set_line_width(3)
                    c.stroke()
            for _ in range(220):
                c.arc(r.uniform(0, W), r.uniform(1260, HH), r.uniform(1, 2.6), 0, TAU)
                c.set_source_rgba(1, 1, 1, 0.9)
                c.fill()
        else:
            _grass_blades(c, r, 1250, 1390, 150, ("#a8935e", "#c9b98a"), (16, 42), (3, 5), 0.7)
            for x, y, w, h_ in ((120, 1268, 190, 15), (700, 1262, 230, 14), (1010, 1330, 150, 18), (60, 1500, 250, 44),
                                (900, 1560, 290, 54), (380, 1720, 300, 60), (1000, 1850, 260, 60), (100, 1950, 300, 60)):
                c.save()
                c.translate(x, y)
                c.scale(w, h_)
                pts = [(math.cos(a * TAU / 14) * r.uniform(0.82, 1.08), math.sin(a * TAU / 14) * r.uniform(0.8, 1.1))
                       for a in range(14)]
                for dy, col, a in ((0.16, "#7f93ad", 0.5), (0, "#f6f9fc", 1)):
                    c.save()
                    c.translate(0, dy)
                    smooth_path(c, pts, closed=True)
                    c.set_source_rgba(*hexc(col)[:3], a)
                    c.fill()
                    c.restore()
                c.restore()
            _grass_blades(c, r, 1500, HH + 40, 170, ("#8f7a4a", "#b5a268"), (40, 100), (5, 9), 0.8)
            _grass_blades(c, r, 1500, HH + 40, 60, ("#86984e", "#6f8a44"), (26, 60), (5, 9), 0.8)
        return s

    return _cached(("tundra", season, seed), build)


def snowfall(c, t, n=70, seed=21, a=0.9, speed=95, y1=1700):
    """Soft flakes drifting down."""
    r = rng(seed)
    for i in range(n):
        x0, v, sz = r.uniform(-60, W + 60), r.uniform(0.6, 1.4) * speed, r.uniform(2.5, 7)
        y = 200 + (r.uniform(0, 1700) + v * t) % (y1 - 200)
        x = x0 + 26 * math.sin(t * 0.8 + i) + 12 * t % 60
        c.arc(x, y, sz, 0, TAU)
        c.set_source_rgba(1, 1, 1, a * 0.75 * min(1, (y1 - y) / 200))
        c.fill()


def soil_section(seed=103):
    """The ground cut open, close up: grass and moss on top at SOIL_TOP, dark soft earth with roots and stones
    below."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 100, SOIL_TOP, [(0, "#f6ecd0"), (1, "#d7e3c2")])
        c.paint()
        for _ in range(26):
            x, hh = r.uniform(-40, W + 40), r.uniform(160, 420)
            _blade(c, x, SOIL_TOP + 20, hh, r.uniform(-0.3, 0.3), r.uniform(26, 60))
            c.set_source_rgba(*hexc("#b4c88c")[:3], 0.35)
            c.fill()
        c.move_to(-20, SOIL_TOP)
        for x in range(-20, W + 40, 30):
            c.line_to(x, SOIL_TOP + 8 * math.sin(x / 130) + 5 * math.sin(x / 47))
        c.line_to(W + 20, HH)
        c.line_to(-20, HH)
        c.close_path()
        _grad(c, SOIL_TOP, HH, [(0, "#7d6142"), (0.25, "#6b5036"), (1, "#46331f")])
        c.fill()
        for _ in range(320):
            x, y = r.uniform(0, W), r.uniform(SOIL_TOP + 40, HH)
            ellipse(c, x, y, r.uniform(4, 20), r.uniform(3, 11), r.uniform(0, 3))
            c.set_source_rgba(*hexc(r.choice(("#8f7350", "#54402a", "#a98e68", "#3d2c1a")))[:3], r.uniform(0.2, 0.5))
            c.fill()
        for _ in range(20):                                  # fine roots
            x, y = r.uniform(0, W), SOIL_TOP + 10
            c.move_to(x, y)
            for _ in range(5):
                nx, ny = x + r.uniform(-50, 50), y + r.uniform(40, 110)
                c.curve_to(x, y + 30, nx, ny - 30, nx, ny)
                x, y = nx, ny
            c.set_source_rgba(*hexc("#c7ad84")[:3], 0.42)
            c.set_line_width(r.uniform(2, 4.5))
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke()
        for _ in range(260):                                 # moss on the top
            x = r.uniform(-10, W + 10)
            ellipse(c, x, SOIL_TOP + r.uniform(-12, 24), r.uniform(10, 30), r.uniform(6, 14), r.uniform(-0.3, 0.3))
            c.set_source_rgba(*mix(hexc("#7c9a4a"), hexc("#b3bf70"), r.random())[:3], 0.7)
            c.fill()
        _grass_blades(c, r, SOIL_TOP - 2, SOIL_TOP + 20, 90, ("#8aa855", "#68883f"), (40, 130), (5, 10), 0.9)
        return s

    return _cached(("soil_section", seed), build)


# ==================================================================== inside a cat's ear (e021)
EAR_HOLE = (540, 620)      # the dark end of the canal


def ear_canal(wax=0.0, seed=111):
    """Looking down into a cat's ear canal: soft pink folds round a dark hole at EAR_HOLE, fine hairs at the edges.
    wax 0..1 adds dark crumbly wax. About 130 px per mm near the camera, so a mite (half a millimetre) is ~65 px."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        c.set_source_rgba(*hexc("#f6c9bb"))
        c.paint()
        hx, hy = EAR_HOLE
        cols = ["#f6cbbc", "#f2bbad", "#eba99c", "#e0948a", "#cf7d77", "#b5645f", "#8f4a48", "#5f3032", "#351b20"]
        for k, col in enumerate(cols):                        # folds, each a wobbly ring closer to the hole
            u = k / (len(cols) - 1)
            rad = 1420 * (1 - u) ** 1.35 + 120
            cx, cy = hx + (540 - hx) * (1 - u), hy + (1330 - hy) * (1 - u) * 0.62
            pts = []
            ph = r.uniform(0, 6)
            for i in range(90):
                a = i * TAU / 90
                w_ = 1 + 0.035 * math.sin(a * 3 + ph) + 0.022 * math.sin(a * 7 + ph * 2)
                pts.append((cx + math.cos(a) * rad * w_ * 0.94, cy + math.sin(a) * rad * w_))
            smooth_path(c, pts)
            c.close_path()
            g = cairo.RadialGradient(cx, cy - rad * 0.2, rad * 0.45, cx, cy, rad * 1.05)
            nxt = cols[min(k + 1, len(cols) - 1)]
            g.add_color_stop_rgba(0, *hexc(nxt))
            g.add_color_stop_rgba(0.8, *hexc(col))
            g.add_color_stop_rgba(1, *mix(hexc(col), (1, 0.93, 0.88, 1), 0.35))
            c.set_source(g)
            c.fill_preserve()
            c.set_source_rgba(*hexc("#9a5650")[:3], 0.20)
            c.set_line_width(4)
            c.stroke()
        for _ in range(260):                                  # pores and tiny freckles on the skin
            a, d = r.uniform(0, TAU), r.uniform(330, 1300)
            x, y = hx + math.cos(a) * d, hy + 180 + math.sin(a) * d
            q = 1.2 + d / 420
            c.arc(x, y, q, 0, TAU)
            c.set_source_rgba(*hexc("#b8675f")[:3], 0.16)
            c.fill()
        for _ in range(16):                                   # a few thin vessels under the skin
            a, d = r.uniform(0, TAU), r.uniform(420, 900)
            x, y = hx + math.cos(a) * d, hy + 200 + math.sin(a) * d
            b = a + r.uniform(-0.5, 0.5)
            c.move_to(x, y)
            c.curve_to(x + 60 * math.cos(b), y + 60 * math.sin(b), x + 120 * math.cos(b + 0.6), y + 120 * math.sin(b + 0.6),
                       x + 190 * math.cos(b), y + 190 * math.sin(b))
            c.set_source_rgba(*hexc("#d0605e")[:3], 0.22)
            c.set_line_width(r.uniform(3, 6))
            c.stroke()
        if wax > 0:
            ear_wax(c, wax, seed + 1)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for side in (-1, 1):                                  # fur at the rim of the ear
            for _ in range(60):
                y = r.uniform(-40, HH)
                x = 540 + side * r.uniform(500, 640)
                L = r.uniform(110, 260)
                c.move_to(x, y)
                c.curve_to(x - side * L * 0.3, y - 20, x - side * L * 0.7, y - 10 + r.uniform(-30, 40),
                           x - side * L, y + r.uniform(-20, 90))
                c.set_source_rgba(*mix(hexc("#fff6e8"), hexc("#d8a878"), r.random())[:3], r.uniform(0.45, 0.85))
                c.set_line_width(r.uniform(3, 7))
                c.stroke()
        return s

    return _cached(("ear_canal", round(wax, 2), seed), build)


def ear_wax(c, k, seed=112):
    """Dark crumbly wax, like coffee grounds, lying in the folds; k 0..1 how much."""
    r = rng(seed)
    hx, hy = EAR_HOLE
    spots = []
    for _ in range(26):
        a = r.uniform(-0.15, math.pi + 0.15)
        d = r.uniform(230, 700)
        spots.append((hx + math.cos(a) * d * 0.95, hy + 60 + math.sin(a) * d * 1.05, 0.5 + d / 700))
    for i, (x, y, q) in enumerate(spots):
        grow = max(0.0, min(1.0, k * 1.6 - i / len(spots) * 0.6))
        if grow <= 0.02:
            for _ in range(60):
                r.random()
            continue
        for _ in range(30):
            a, d = r.uniform(0, TAU), abs(r.gauss(0, 1)) * 44 * q * grow
            px, py = x + math.cos(a) * d * 1.5, y + math.sin(a) * d * 0.8
            s_ = r.uniform(4, 15) * q * (0.5 + 0.5 * grow)
            ellipse(c, px, py + s_ * 0.3, s_ * 1.05, s_ * 0.8, a)
            c.set_source_rgba(0.15, 0.06, 0.04, 0.18)
            c.fill()
            ellipse(c, px, py, s_, s_ * 0.72, a)
            c.set_source_rgba(*mix(hexc("#2e1a12"), hexc("#7a4a26"), r.random())[:3], 0.96)
            c.fill()
            ellipse(c, px - s_ * 0.25, py - s_ * 0.25, s_ * 0.35, s_ * 0.18, a)
            c.set_source_rgba(1, 0.85, 0.65, 0.20)
            c.fill()


def ear_skin(seed=113, wax=0.0):
    """The skin inside the ear from straight above, ~800 px per mm: pale pink flat skin cells with lifting flakes,
    a few hairs as thick as ropes. The middle stays clear."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        g = cairo.RadialGradient(540, 1000, 100, 540, 1080, 1250)
        g.add_color_stop_rgba(0, *hexc("#fbd9cb"))
        g.add_color_stop_rgba(0.6, *hexc("#f3bfb0"))
        g.add_color_stop_rgba(1, *hexc("#dd9488"))
        c.set_source(g)
        c.paint()
        for row in range(26):                                 # flat, scale-like cells
            for col in range(15):
                x = col * 86 + (43 if row % 2 else 0) + r.uniform(-10, 10) - 40
                y = row * 88 + r.uniform(-10, 10) - 20
                pts = []
                for i in range(6):
                    a = i * TAU / 6 + r.uniform(-0.18, 0.18)
                    pts.append((x + math.cos(a) * 50, y + math.sin(a) * 50))
                c.move_to(*pts[0])
                for p in pts[1:]:
                    c.line_to(*p)
                c.close_path()
                t_ = r.random()
                c.set_source_rgba(*mix(hexc("#fde6da"), hexc("#eea999"), t_)[:3], 0.42)
                c.fill_preserve()
                c.set_source_rgba(*hexc("#c27d70")[:3], 0.22)
                c.set_line_width(2.4)
                c.stroke()
        for _ in range(34):                                   # flakes coming loose
            x, y = r.uniform(0, W), r.uniform(140, HH - 40)
            if 300 < x < 780 and 760 < y < 1350:
                continue
            skin_flake(c, x, y, r.uniform(0.7, 1.25), r.uniform(0, 6))
        if wax > 0:
            for _ in range(int(260 * wax)):
                x, y = r.uniform(-20, W + 20), r.uniform(120, HH)
                if 250 < x < 830 and 700 < y < 1400 and r.random() < 0.9:
                    continue
                q = r.uniform(8, 42)
                ellipse(c, x, y + 5, q * 1.05, q * 0.8, r.uniform(0, 3))
                c.set_source_rgba(0.15, 0.06, 0.04, 0.16)
                c.fill()
                ellipse(c, x, y, q, q * 0.75, r.uniform(0, 3))
                c.set_source_rgba(*mix(hexc("#3a2015"), hexc("#8a5429"), r.random())[:3], 0.95)
                c.fill()
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for x0, y0, x1, y1, w_ in ((-40, 420, 250, 640, 30), (1120, 640, 840, 520, 26), (-30, 1560, 190, 1660, 28),
                                   (1110, 1640, 900, 1780, 32), (330, 140, 420, 330, 22)):
            c.move_to(x0 + 8, y0 + 18)                        # a soft shadow, then the hair
            c.curve_to(x0 + (x1 - x0) * 0.4, y0 + 30, x1 - 30, y1 - 10, x1 + 8, y1 + 18)
            c.set_source_rgba(0.45, 0.2, 0.15, 0.14)
            c.set_line_width(w_)
            c.stroke()
            for k, (col, ww) in enumerate((("#a8774a", w_), ("#e3bd8c", w_ * 0.72), ("#fbe6c6", w_ * 0.25))):
                c.move_to(x0, y0 - k * 2)
                c.curve_to(x0 + (x1 - x0) * 0.4, y0 + 10 - k * 2, x1 - 30, y1 - 30 - k * 2, x1, y1 - k * 2)
                c.set_source_rgba(*hexc(col))
                c.set_line_width(ww)
                c.stroke()
        return s

    return _cached(("ear_skin", seed, round(wax, 2)), build)


def skin_flake(c, x, y, s=1.0, ang=0.0, alpha=1.0):
    """One tiny dry flake of skin with a curled edge."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    for dx, dy, col, a in ((5, 9, (0.5, 0.25, 0.2), 0.16), (0, 0, (1.0, 0.95, 0.90), 0.95)):
        c.move_to(-30 + dx, -6 + dy)
        c.curve_to(-18 + dx, -26 + dy, 16 + dx, -22 + dy, 30 + dx, -8 + dy)
        c.curve_to(36 + dx, 6 + dy, 14 + dx, 22 + dy, -6 + dx, 20 + dy)
        c.curve_to(-26 + dx, 20 + dy, -38 + dx, 8 + dy, -30 + dx, -6 + dy)
        c.close_path()
        c.set_source_rgba(*col, a * alpha)
        c.fill()
    c.move_to(-28, -4)
    c.curve_to(-10, -14, 14, -14, 29, -5)
    c.set_source_rgba(*hexc("#cf9a88")[:3], 0.7 * alpha)
    c.set_line_width(2.6)
    c.stroke()
    c.restore()


# ==================================================================== between a dog's toes (dropped dog-paw episode)
def toe_gap(seed=121):
    """Between a dog's toes at a bacterium's scale (~95 px per thousandth of a millimetre): a warm amber film of sweat,
    light from above, two hairs like giant trunks at the sides, and big lifting plates of skin below."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, HH, [(0, "#f7dba4"), (0.35, "#eab887"), (0.7, "#cf8b6c"), (1, "#8f5149")])
        c.paint()
        for i in range(6):                                    # soft light coming down
            x = 130 + i * 170
            c.move_to(x - 30, -20)
            c.line_to(x + 50, -20)
            c.line_to(x + 190, 1500)
            c.line_to(x - 60, 1500)
            c.close_path()
            g = cairo.LinearGradient(0, 0, 0, 1500)
            g.add_color_stop_rgba(0, 1, 0.97, 0.85, 0.20)
            g.add_color_stop_rgba(1, 1, 0.97, 0.85, 0)
            c.set_source(g)
            c.fill()
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for x0, x1, w_ in ((-10, -70, 190), (1096, 1150, 170)):      # hairs, as thick as tree trunks
            for k, (col, ww) in enumerate((("#8a5c34", w_), ("#c08a52", w_ * 0.86), ("#e2b67c", w_ * 0.45), ("#f5dcae", w_ * 0.14))):
                c.move_to(x0 + k * 6, -80)
                c.curve_to(x0 + 40 + k * 6, 600, x1 + 60 + k * 6, 1300, x1 + k * 6, HH + 60)
                c.set_source_rgba(*hexc(col)[:3], 0.95)
                c.set_line_width(ww)
                c.stroke()
            for j in range(16):                               # the overlapping scales of the hair
                y = j * 140 + 40
                c.move_to(x0 - w_ / 2, y)
                c.curve_to(x0 - 20, y + 46, x0 + 30, y + 46, x0 + w_ / 2 + 30, y - 10)
                c.set_source_rgba(*hexc("#6a4020")[:3], 0.35)
                c.set_line_width(5)
                c.stroke()
        for row, (y, col, hi) in enumerate(((1560, "#b9705c", "#dc9a80"), (1690, "#a55f50", "#c9826c"), (1850, "#8c4c43", "#b36c5c"),
                                            (2010, "#743c38", "#97584c"))):
            x = -180 + row * 90
            while x < W + 120:                                # plates of old skin, each wider than a hundred bacteria
                w_ = r.uniform(330, 470)
                c.move_to(x, y + 46)
                c.curve_to(x + 20, y - 6, x + w_ * 0.3, y - 26, x + w_ * 0.6, y - 8)
                c.curve_to(x + w_ * 0.85, y + 6, x + w_ * 0.98, y - 14, x + w_, y - 40)
                c.curve_to(x + w_ * 1.02, y + 20, x + w_ * 0.95, y + 60, x + w_ * 0.9, y + 130)
                c.line_to(x, y + 200)
                c.close_path()
                g = cairo.LinearGradient(0, y - 40, 0, y + 150)
                g.add_color_stop_rgba(0, *hexc(hi))
                g.add_color_stop_rgba(1, *hexc(col))
                c.set_source(g)
                c.fill_preserve()
                c.set_source_rgba(*hexc("#5a2c2a")[:3], 0.4)
                c.set_line_width(4)
                c.stroke()
                x += w_ * 0.82
        for _ in range(40):                                   # specks in the film
            c.arc(r.uniform(0, W), r.uniform(100, 1600), r.uniform(2, 7), 0, TAU)
            c.set_source_rgba(1, 0.95, 0.82, r.uniform(0.1, 0.3))
            c.fill()
        return s

    return _cached(("toe_gap", seed), build)


# ---------------------------------------------------------------- the sloth's forest (e020)
FLOOR_Y = 1400        # forest_floor(): the foot of the tree, where a sloth sits (world)


def _litter(c, r, x, y, k, cols=("#8a5f38", "#a9794a", "#6f4a2b", "#c19a5e", "#7c7a3e")):
    """One fallen leaf with its middle vein."""
    a, L, w = r.uniform(0, TAU), r.uniform(46, 100) * k, r.uniform(13, 26) * k
    _leaf(c, x, y, L, w, a)
    c.set_source_rgba(*hexc(r.choice(cols))[:3], 0.92)
    c.fill_preserve()
    c.set_source_rgba(0.2, 0.12, 0.06, 0.35)
    c.set_line_width(1.6)
    c.stroke()
    c.move_to(x, y)
    c.line_to(x + math.cos(a) * L * 0.9, y + math.sin(a) * L * 0.9)
    c.set_source_rgba(1, 0.92, 0.72, 0.28)
    c.set_line_width(1.8)
    c.stroke()


def forest_floor(seed=131):
    """The shady floor of a rainforest: soft trunks behind, ferns at the sides, fallen leaves on level ground at FLOOR_Y."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, FLOOR_Y, [(0, "#e6efc4"), (0.45, "#bcd39a"), (1, "#86a76a")])
        c.paint()
        g = cairo.RadialGradient(760, 330, 0, 760, 330, 800)
        g.add_color_stop_rgba(0, 1, 0.98, 0.84, 0.9)
        g.add_color_stop_rgba(1, 1, 0.98, 0.84, 0)
        c.set_source(g)
        c.paint()
        for _ in range(60):
            c.arc(r.uniform(-80, W + 80), r.uniform(-80, 560), r.uniform(50, 130), 0, TAU)
            c.set_source_rgba(*mix(hexc("#a9c894"), hexc("#83ab78"), r.random())[:3], 0.4)
            c.fill()
        for x, w, a in ((60, 60, 0.45), (210, 34, 0.3), (850, 40, 0.3), (990, 78, 0.5), (720, 24, 0.22)):      # trunks far behind
            c.move_to(x - w / 2, 0)
            c.curve_to(x - w / 2, 800, x - w / 2 - 4, 1150, x - w, FLOOR_Y - 120)
            c.line_to(x + w, FLOOR_Y - 120)
            c.curve_to(x + w / 2 + 4, 1150, x + w / 2, 800, x + w / 2, 0)
            c.close_path()
            c.set_source_rgba(*hexc("#6f7f58")[:3], a)
            c.fill()
        for _ in range(50):                                  # low bushes behind
            x, y = r.uniform(-60, W + 60), r.uniform(FLOOR_Y - 260, FLOOR_Y - 110)
            if 300 < x < 800:
                y += 70
            _leaf(c, x, y, r.uniform(90, 190), r.uniform(18, 36), r.uniform(-2.7, -0.4))
            c.set_source_rgba(*mix(hexc("#6d9a58"), hexc("#4f8048"), r.random())[:3], 0.7)
            c.fill()
        c.rectangle(0, FLOOR_Y - 120, W, HH)
        _grad(c, FLOOR_Y - 120, HH, [(0, "#7d7a48"), (0.14, "#80653f"), (0.6, "#5b4329"), (1, "#3d2c1a")])
        c.fill()
        for _ in range(420):
            y = FLOOR_Y - 116 + (HH - FLOOR_Y + 116) * r.random() ** 1.3
            _litter(c, r, r.uniform(-40, W + 40), y, 0.38 + (y - FLOOR_Y + 116) / 900)
        for side in (-1, 1):                                 # ferns left and right
            for k in range(5):
                bx, by = (-30 if side < 0 else W + 30) - side * 40 * k, FLOOR_Y + 60 + 60 * k
                a = -math.pi / 2 - side * (0.2 + 0.22 * k)
                a = -math.pi - a if side < 0 else a
                L = 330 - 30 * k
                for j in range(13):
                    u = j / 13
                    px, py = bx + math.cos(a) * L * u, by + math.sin(a) * L * u + 70 * u * u
                    for m in (-1, 1):
                        _leaf(c, px, py, 74 * (1 - 0.7 * u), 13, a + m * 1.15)
                        c.set_source_rgba(*mix(hexc("#5b8d44"), hexc("#3d6a35"), r.random())[:3], 0.95)
                        c.fill()
        return s

    return _cached(("forest_floor", seed), build)


def tree_trunk(c, x, w, y0, y1, foot=None, scroll=0.0, seed=132):
    """A rainforest trunk standing at x, w wide, from y0 to y1. foot = ground line: the roots spread there.
    scroll moves the bark marks (a camera travelling up or down the tree)."""
    def path(cc):
        if foot is None:
            cc.rectangle(x - w / 2, y0, w, y1 - y0)
            return
        cc.move_to(x - w / 2, y0)
        cc.line_to(x - w / 2, foot - 260)
        cc.curve_to(x - w / 2 - 6, foot - 110, x - w * 1.0, foot - 30, x - w * 1.5, foot + 14)
        cc.curve_to(x - w * 0.8, foot + 2, x - w * 0.5, foot + 24, x - w * 0.15, foot + 30)
        cc.curve_to(x + w * 0.3, foot + 22, x + w * 0.7, foot + 2, x + w * 1.3, foot + 10)
        cc.curve_to(x + w * 0.9, foot - 40, x + w / 2 + 6, foot - 110, x + w / 2, foot - 260)
        cc.line_to(x + w / 2, y0)
        cc.close_path()
    c.save()
    path(c)
    c.clip()
    g = cairo.LinearGradient(x - w * 0.6, 0, x + w * 0.6, 0)
    for u, col in ((0, "#5f5140"), (0.22, "#8f7c62"), (0.5, "#a8967a"), (0.8, "#7d6b54"), (1, "#54473a")):
        g.add_color_stop_rgba(u, *hexc(col))
    c.set_source(g)
    c.paint()
    r = rng(seed)
    span = 1600.0
    for i in range(150):                                     # bark: long cracks, lichen, moss
        px = x + r.uniform(-0.55, 0.55) * w
        py = (r.uniform(0, span) + scroll) % span
        ln, kind = r.uniform(40, 130), r.random()
        lean, rad = r.uniform(-7, 7), r.uniform(8, 26)
        base = math.floor((y0 - py) / span)
        for k in range(base, base + 4):
            yy = py + k * span
            if yy + ln < y0 or yy > y1 + 60:
                continue
            if kind < 0.7:
                c.move_to(px, yy)
                c.curve_to(px + lean, yy + ln * 0.3, px - lean, yy + ln * 0.7, px + lean * 0.5, yy + ln)
                c.set_source_rgba(*hexc("#3f3326")[:3], 0.40)
                c.set_line_width(3.2)
                c.stroke()
            else:
                ellipse(c, px, yy, rad, rad * 0.7, lean)
                c.set_source_rgba(*hexc("#c9d2b0" if kind < 0.86 else "#7f9a52")[:3], 0.45)
                c.fill()
    c.restore()
    path(c)
    c.set_source_rgba(*hexc("#33281c")[:3], 0.9)
    c.set_line_width(5)
    c.stroke()


def fur_close(green=0.5, seed=133):
    """A sloth's fur as a moth sees it: long coarse hairs hanging down, with green algae growing on them."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        c.set_source_rgba(*hexc("#5a4b38"))
        c.paint()
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for layer, (n, w0, w1, cols) in enumerate(((240, 9, 15, ("#6b5a44", "#7a674e", "#5f4f3b")),
                                                   (230, 10, 17, ("#8f7d63", "#9d8a6e", "#80705a")),
                                                   (110, 11, 18, ("#b5a183", "#c7b495", "#a69274")))):
            for _ in range(n):
                x, y = r.uniform(-120, W + 120), r.uniform(-260, HH - 60)
                L, dx = r.uniform(420, 900), r.uniform(-90, 90)
                pts = (x, y, x + dx * 0.2, y + L * 0.35, x + dx * 1.1, y + L * 0.7, x + dx, y + L)
                w = r.uniform(w0, w1)
                col = hexc(r.choice(cols))
                for ww, cc in ((w + 4, mix(col, hexc("#2e2418"), 0.65)), (w, col), (w * 0.3, mix(col, hexc("#fff4dc"), 0.45))):
                    c.move_to(*pts[:2])
                    c.curve_to(*pts[2:])
                    c.set_source_rgba(*cc[:3], 1)
                    c.set_line_width(ww)
                    c.stroke()
                if r.random() < 0.25 + 0.6 * green:          # green bands across and along the hair
                    for _ in range(r.randint(3, 9)):
                        u = r.random()
                        v = 1 - u
                        qx = v ** 3 * pts[0] + 3 * v * v * u * pts[2] + 3 * v * u * u * pts[4] + u ** 3 * pts[6]
                        qy = v ** 3 * pts[1] + 3 * v * v * u * pts[3] + 3 * v * u * u * pts[5] + u ** 3 * pts[7]
                        ellipse(c, qx, qy, w * 0.55, r.uniform(10, 34), 0)
                        c.set_source_rgba(*hexc(r.choice(("#8fae52", "#a7c264", "#6f9140")))[:3], 0.35 + 0.5 * green)
                        c.fill()
        g = cairo.RadialGradient(540, 1000, 250, 540, 1000, 1250)
        g.add_color_stop_rgba(0, 0.1, 0.07, 0.04, 0)
        g.add_color_stop_rgba(1, 0.1, 0.07, 0.04, 0.5)
        c.set_source(g)
        c.paint()
        return s

    return _cached(("fur_close", round(green, 2), seed), build)


def litter_close(seed=134):
    """The forest floor seen from just above by something tiny: big damp leaves and soft earth, an open hollow in the middle."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, HH, [(0, "#7a5d3c"), (1, "#4a3521")])
        c.paint()
        for _ in range(150):
            x, y = r.uniform(-100, W + 100), r.uniform(-60, HH + 60)
            if ((x - 540) / 430) ** 2 + ((y - 1060) / 470) ** 2 < 1:
                continue
            _litter(c, r, x, y, r.uniform(2.2, 3.8))
        g = cairo.RadialGradient(540, 1060, 60, 540, 1060, 560)
        g.add_color_stop_rgba(0, *hexc("#3a2819")[:3], 0.9)
        g.add_color_stop_rgba(0.75, *hexc("#4a3421")[:3], 0.75)
        g.add_color_stop_rgba(1, *hexc("#4a3421")[:3], 0)
        c.set_source(g)
        c.paint()
        for _ in range(260):                                 # crumbs of earth
            a, d = r.uniform(0, TAU), math.sqrt(r.random())
            ellipse(c, 540 + math.cos(a) * 500 * d, 1060 + math.sin(a) * 540 * d, r.uniform(4, 15), r.uniform(3, 10), r.uniform(0, 3))
            c.set_source_rgba(*hexc(r.choice(("#6d5034", "#2c1d11", "#8a6a48")))[:3], 0.6)
            c.fill()
        return s

    return _cached(("litter_close", seed), build)


# ================================================================ inside a cow (episode 013)
RUMEN_FLOOR = 1500   # rumen(): the tips of the fingers on the rumen's floor (world)


def rumen(seed=141):
    """Inside the rumen, hugely magnified: warm brown-gold soup with bits of grass, soft flat fingers of the wall along the
    floor (tips at y~RUMEN_FLOOR) and, farther off, along the roof. Dim at the edges: there is no daylight in there."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, HH, [(0, "#4a3319"), (0.3, "#84662c"), (0.55, "#a88a42"), (0.8, "#74562a"), (1, "#38240f")])
        c.paint()
        g = cairo.RadialGradient(540, 1020, 60, 540, 1020, 820)
        g.add_color_stop_rgba(0, 1, 0.9, 0.58, 0.55)
        g.add_color_stop_rgba(1, 1, 0.9, 0.58, 0.0)
        c.set_source(g)
        c.paint()
        for _ in range(46):                                  # soft clouds in the soup
            x, y = r.uniform(-60, W + 60), r.uniform(200, 1600)
            ellipse(c, x, y, r.uniform(60, 190), r.uniform(20, 60), r.uniform(-0.5, 0.5))
            c.set_source_rgba(*hexc(r.choice(("#e7cf86", "#6f5523", "#93a04c")))[:3], r.uniform(0.04, 0.09))
            c.fill()
        def fingers(base, tip_y, sign, cols, a, wid):
            x = -40
            while x < W + 60:
                w = r.uniform(*wid)
                h = abs(tip_y - base) * r.uniform(0.86, 1.06)
                lean = r.uniform(-26, 26)
                tip = base - sign * h
                c.move_to(x - w * 0.34, base)
                c.curve_to(x - w * 0.5, base - sign * h * 0.5, x - w * 0.56 + lean, tip, x + lean, tip)
                c.curve_to(x + w * 0.56 + lean, tip, x + w * 0.5, base - sign * h * 0.5, x + w * 0.34, base)
                c.close_path()
                gg = cairo.LinearGradient(0, base, 0, tip)
                gg.add_color_stop_rgba(0, *hexc(cols[0])[:3], a)
                gg.add_color_stop_rgba(1, *hexc(cols[1])[:3], a)
                c.set_source(gg)
                c.fill_preserve()
                c.set_source_rgba(*hexc("#3a2211")[:3], 0.55 * a)
                c.set_line_width(4)
                c.stroke()
                x += w * 0.86
        fingers(0, 470, -1, ("#3a2614", "#6a4c26"), 0.85, (70, 120))
        fingers(HH, RUMEN_FLOOR - 70, 1, ("#4a2f1a", "#8c6238"), 0.9, (80, 130))
        fingers(HH, RUMEN_FLOOR + 30, 1, ("#5a3820", "#b07c4c"), 1.0, (96, 150))
        small = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 14, HH // 14)      # the wall is thousands of times bigger than a
        sc = cairo.Context(small)                                              # bacterium: only a soft shape, out of focus
        sc.scale((W // 14) / W, (HH // 14) / HH)
        sc.set_source_surface(s, 0, 0)
        sc.get_source().set_filter(cairo.FILTER_BEST)
        sc.paint()
        c.save()
        c.scale(W / (W // 14), HH / (HH // 14))
        c.set_source_surface(small, 0, 0)
        c.get_source().set_filter(cairo.FILTER_BILINEAR)
        c.get_source().set_extend(cairo.EXTEND_PAD)
        c.paint()
        c.restore()
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for _ in range(70):                                  # chopped bits of grass, far off
            x, y, a, L = r.uniform(0, W), r.uniform(380, 1480), r.uniform(0, TAU), r.uniform(14, 60)
            c.move_to(x, y)
            c.line_to(x + math.cos(a) * L, y + math.sin(a) * L)
            c.set_source_rgba(*hexc(r.choice(("#8f9a48", "#c8b468", "#5e6a2c")))[:3], r.uniform(0.18, 0.4))
            c.set_line_width(r.uniform(3, 9))
            c.stroke()
        return s

    return _cached(("rumen", seed), build)


def hay_close(seed=142):
    """Dry hay seen from so close that each stalk is a tree trunk: golden light, stalks crossing out of focus."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 0, HH, [(0, "#fbeec4"), (0.5, "#efd391"), (1, "#b98a45")])
        c.paint()
        g = cairo.RadialGradient(540, 900, 40, 540, 900, 900)
        g.add_color_stop_rgba(0, 1, 0.98, 0.86, 0.7)
        g.add_color_stop_rgba(1, 1, 0.98, 0.86, 0)
        c.set_source(g)
        c.paint()
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for i in range(17):
            y = r.uniform(100, HH)
            if 700 < y < 1250 and i % 3:
                y += 700
            dy, w = r.uniform(-900, 900), r.uniform(46, 130)
            col = hexc(r.choice(("#d8b465", "#c79a4c", "#e9cf8c", "#b9c07a")))
            for k, a in ((1.35, 0.10), (1.0, 0.16), (0.6, 0.18)):      # soft edges: out of focus
                c.move_to(-80, y - dy / 2)
                c.line_to(W + 80, y + dy / 2)
                c.set_source_rgba(*col[:3], a)
                c.set_line_width(w * k)
                c.stroke()
        for _ in range(40):
            c.arc(r.uniform(0, W), r.uniform(0, HH), r.uniform(8, 40), 0, TAU)
            c.set_source_rgba(1, 0.97, 0.82, r.uniform(0.08, 0.22))
            c.fill()
        return s

    return _cached(("hay_close", seed), build)
