"""NUGGET — a big-headed ant (Pheidole megacephala, female), a MAJOR worker: the "soldier" of her colony, with a huge
heart-shaped head. Her kind most likely came from an island in the Indian Ocean and has been carried round the world by
people. Cheerful, sturdy, and completely unaware of the trouble she causes: "New place! Lovely soil. Who's hungry?"

Must-haves (Pheidole megacephala workers, from keys and specimen photos):
  1. Two kinds of worker. Majors (Nugget) have an oversized head, far bigger than the body behind it, heart-shaped
     from above with a dent at the back and a groove down the middle, and big blunt jaws for crushing. Minors are small
     and slim with an ordinary head and long antennae; they do most of the work and most of the fighting.
  2. Light yellow-brown to reddish-brown, the gaster a little darker; smooth and shiny at the back of the head.
  3. A two-segment waist (petiole with a node, then an oval postpetiole); a plain oval gaster joined at its FRONT end
     (she cannot flip it over her back like Chili).
  4. The thorax: a rounded hump in front, a dip, then a low back part with two short spines.
  5. Elbowed antennae ending in a 3-segment club; the major's first antenna segment is short.
  6. About 3.4 mm long for a major, about 2 mm for a minor (`LENGTH_MM`, `MINOR_MM`): smaller than a grain of rice.
  7. Lives in the soil, in small chambers joined by tunnels, never inside the thorns.

draw(c, st, x, y, s, ...)        Nugget, side view facing right, (x, y) = the ground under her middle. Same rig and
      scale as Chili (characters/chili.py: 1 mm = UNITS_PER_MM = 80 units at s = 1), so draw both at one s for true size.
      pose: ang, walk (local distance, feet planted), t (idle), alarm (jaws open, head up), bite, jaw, head_dip, blink,
      happy, look, carry (None | "egg" | "larva" | "pupa" | callable), shadow, alpha, mirror
draw_minor(c, st, x, y, s, ...)  one small minor worker (same pose args).
draw_minors(c, st, pts, density, s, t, area=False)  a crowd of minors: running along a path of world points
      (density per 100 px), or milling over a polygon (area=True, density per 100 x 100 px).
draw_chamber(c, st, x, y, w, h, t, seed)  the underground look: a cut-away of the soil with one nest chamber;
      (x, y) = the middle of its floor (stand her there), w x h its size in px. chamber_floor(x, y, w, u) gives the floor.
mandible_world(x, y, s, ...)     world point between her jaw tips.
"""
import math

from characters import chili
from characters.chili import Spec, ant_point, auto_jaw, draw_ant, draw_swarm, draw_swarm_area, jaw_tip_local
from engine.core import Palette, ellipse, hexc, mix, rng

NAME = "Nugget"
SPECIES = "big-headed ant"
UNITS_PER_MM = chili.UNITS_PER_MM
LENGTH_MM = 3.4             # a major worker
MINOR_MM = 2.0

AMBER = Palette("#c98a3e", "#f4cb88", "#7a4816", "#3a2008")
AMBER_B = Palette("#cf9549", "#f6d394", "#80501c", "#3a2008")
AMBER_G = Palette("#99592a", "#d79a62", "#55290c", "#2a1206")
AMBER_FAR = Palette("#d6a868", "#f0cf9a", "#9a6a30")
LEG = Palette("#b77b37", "#e4b070", "#6a3e12")
MIN_B = Palette("#d7a256", "#f8dc9f", "#8a5a22", "#3a2008")
MIN_G = Palette("#a3632f", "#dca46a", "#5c2e10", "#2a1206")
JAW = hexc("#8c4e1c")

NUGGET = Spec(
    name="nugget", length=LENGTH_MM * UNITS_PER_MM,
    head=(88, -98, 50, 45, 0.10), head_sq=2.25, head_k=1.06, notch=0.3,
    neck=(46, -78), eye=(116, -96, 7.6, 4.2), brow=False,
    smile=(124, -82, 9), blush=(110, -80, 6.5),
    jaw=(130, -72, 32, "big"),
    antenna=((120, -112), 38, -1.05, 54, 3),
    meso=[(44, -64), (43, -82), (32, -97), (15, -98), (3, -89), (-5, -80), (-14, -80), (-20, -72), (-17, -60), (4, -56), (30, -56)],
    spines=[((-12, -79), (-23, -93), 5.0)],
    petiole=(-30, -68, 10, 8.5, -0.35), postpet=(-46, -71, 9.5, 9.5, 0.0),
    joint=(-53, -72), gaster=("oval", 90, 34, math.pi - 0.06, 0.35),
    legs=[((30, -60), 100, 24, 10, 18), ((12, -58), 34, 34, -9, 16), ((-6, -60), -92, 30, -6, 20)],
    pal_head=AMBER, pal_body=AMBER_B, pal_far=AMBER_FAR, pal_gaster=AMBER_G, pal_leg=LEG, jaw_col=JAW,
    cyc=84, segs=True, ride=-12, kx=(0.5, 0.3, 0.4), leg_w=7.5, ant_w=4.4,
)

# the minor worker, on the same scale (about 2 mm)
MINOR = Spec(
    name="minor", length=MINOR_MM * UNITS_PER_MM,
    head=(56, -62, 19, 16.5, 0.18), head_sq=2.2, head_k=1.12, notch=0.0,
    neck=(38, -54), eye=(63, -66, 5.4, 2.8), brow=False,
    smile=(71, -54, 6), blush=(64, -54, 3.4),
    jaw=(69, -52, 15, "small"),
    antenna=((65, -73), 40, -1.2, 50, 3),
    meso=[(39, -47), (37, -58), (28, -66), (16, -65), (8, -58), (2, -54), (-4, -52), (-8, -46), (-5, -40), (12, -38), (30, -39)],
    spines=[((-2, -53), (-9, -61), 3.2)],
    petiole=(-14, -46, 6.5, 5.0, -0.3), postpet=(-24, -48, 5.5, 5.5, 0.0),
    joint=(-28, -48), gaster=("oval", 50, 22, math.pi - 0.06, 0.3),
    legs=[((28, -41), 78, 16, 8, 13), ((15, -40), 25, 22, -6, 11), ((3, -41), -58, 20, -5, 14)],
    pal_head=MIN_B, pal_body=MIN_B, pal_far=AMBER_FAR, pal_gaster=MIN_G, pal_leg=LEG, jaw_col=JAW,
    cyc=62, segs=True, ride=-6, kx=(0.5, 0.3, 0.4), leg_w=5.0, ant_w=3.2,
)


def draw(c, st, x, y, s=1.0, **kw):
    draw_ant(c, st, NUGGET, x, y, s, **kw)


def draw_minor(c, st, x, y, s=1.0, **kw):
    draw_ant(c, st, MINOR, x, y, s, **kw)


def mandible_world(x, y, s, **kw):
    """World point between her jaw tips; takes the same pose keywords as draw()."""
    jaw = kw.pop("jaw", None)
    carry = kw.pop("carry", None)
    for k in ("blink", "happy", "look", "shadow", "alpha"):
        kw.pop(k, None)
    if jaw is None:
        jaw = auto_jaw(kw.get("alarm", 0.0), kw.get("bite", 0.0), carry, kw.get("t", 0.0))
    return ant_point(NUGGET, x, y, s, jaw_tip_local(NUGGET, jaw), **kw)


def draw_minors(c, st, pts, density, s=0.25, t=0.0, seed=5, area=False, alarm=0.3, **kw):
    """A crowd of unnamed minor workers: along a path (density per 100 px) or over an area (area=True)."""
    if area:
        draw_swarm_area(c, st, pts, density, s=s, t=t, seed=seed, alarm=alarm, sp=MINOR, **kw)
    else:
        draw_swarm(c, st, pts, density, s=s, t=t, seed=seed, alarm=alarm, sp=MINOR, **kw)


# ---------------------------------------------------------------- underground
SOIL = hexc("#8a6040")
SOIL_D = hexc("#5e3e26")
SOIL_L = hexc("#b48a60")
ROOM = hexc("#4a2f1c")


def chamber_pts(x, y, w, h, n=60):
    """A flat-floored nest chamber: (x, y) is the middle of the floor."""
    out = []
    for i in range(n):
        a = math.pi + math.pi * i / (n - 1)               # the roof, left to right
        out.append((x + w / 2 * math.cos(a), y - h * 0.15 + h * 0.85 * math.sin(a)))
    for i in range(1, 12):                                # the floor, right to left, gently dished
        u = i / 12
        out.append((x + w / 2 - w * u, y - h * 0.15 + h * 0.15 * math.sin(math.pi * u) + h * 0.15 * (1 - math.sin(math.pi * u))))
    return out


def chamber_floor(x, y, w, u):
    """Floor height at u (0 left wall .. 1 right wall) of a chamber drawn at (x, y, w)."""
    return y


def draw_chamber(c, st, x, y, w=520, h=260, t=0.0, seed=7, tunnels=True, frame=None):
    """Soil cut open with one nest chamber. frame = (x0, y0, x1, y1) area of soil to paint (default: round the room)."""
    r = rng(seed)
    x0, y0, x1, y1 = frame or (x - w, y - h * 1.6, x + w, y + h * 0.9)
    c.save()
    c.rectangle(x0, y0, x1 - x0, y1 - y0)
    c.clip()
    c.set_source_rgba(*SOIL)
    c.paint()
    for _ in range(int((x1 - x0) * (y1 - y0) / 2500)):          # soil grains and small stones
        gx, gy = r.uniform(x0, x1), r.uniform(y0, y1)
        rr = r.uniform(1.5, 5) if r.random() < 0.9 else r.uniform(8, 16)
        ellipse(c, gx, gy, rr, rr * r.uniform(0.6, 0.9), r.uniform(0, 3))
        col = mix(SOIL_D, SOIL_L, r.random())
        c.set_source_rgba(*col[:3], r.uniform(0.35, 0.8))
        c.fill()
    for k in range(3):                                           # thin roots
        rx = r.uniform(x0, x1)
        pts = [(rx, y0)]
        for j in range(6):
            pts.append((pts[-1][0] + r.uniform(-30, 30), pts[-1][1] + (y1 - y0) / 7))
        chili_pts = chili._smooth(pts, n=6)
        st.line(c, chili_pts, 3.0, hexc("#c9a77a"), 0.55)
    if tunnels:                                                  # tunnels leading off the room
        for side in (-1, 1):
            tp = [(x + side * w * 0.42, y - h * 0.35), (x + side * w * 0.62, y - h * 0.6), (x + side * w * 0.75, y - h * 1.2),
                  (x + side * w * 0.95, y - h * 1.5)]
            path = chili._smooth(tp, n=8)
            c.move_to(*path[0])
            for p in path[1:]:
                c.line_to(*p)
            c.set_source_rgba(*ROOM[:3], 1)
            c.set_line_width(h * 0.2)
            c.set_line_cap(1)
            c.stroke()
    room = chamber_pts(x, y, w, h)
    chili._fill(c, chili._poly(room), ROOM)
    c.save()                                                     # soft light on the floor, dark under the roof
    chili._poly(room)(c)
    c.clip()
    import cairo
    g = cairo.LinearGradient(0, y - h, 0, y)
    g.add_color_stop_rgba(0, 0.12, 0.07, 0.04, 0.5)
    g.add_color_stop_rgba(1, 0.55, 0.38, 0.24, 0.45)
    c.set_source(g)
    c.paint()
    for _ in range(18):
        ellipse(c, r.uniform(x - w / 2, x + w / 2), y - r.uniform(0, 8), r.uniform(3, 8), r.uniform(2, 4), 0)
        c.set_source_rgba(*SOIL_L[:3], 0.5)
        c.fill()
    c.restore()
    st.line(c, room + [room[0]], 3.0, hexc("#3a2414"), 0.6)
    c.restore()
