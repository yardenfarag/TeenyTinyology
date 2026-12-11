"""Episode 009 — Teddy the tardigrade: she dries into a tun, waits, and wakes when it rains; tuns survived space.

Settings, one keyed camera per visit (judge lessons: "one setting, one camera"):
  S  low Earth orbit (bg.space): a plain spacecraft with an open tray of dried tardigrades; a lens shows the tray
  W  an old garden wall at human scale (bg.stone_wall): the lens shows Teddy in the moss on it
  M  down in the moss, magnified ~600 px per mm (bg.moss, wet <-> dry): Teddy's home. True scale: a tardigrade
     is ~0.5 mm, a moss leaf 1-2 mm, a fine drizzle drop ~0.5 mm (judge lessons: props are rulers)
  P  parchment cards: the lab dish (2007), the freezer sample (1983 -> 2014), tough-only-when-dry, the cycle
Composition is centred on x 540 (owner, e008). Scientific names on the end card only.
Run:
    .venv/Scripts/python -m engine.ep look e009
    .venv/Scripts/python -m engine.ep render e009
"""
import math
import os

import cairo

from characters import teddy
from engine import backgrounds as bg
from engine import style as styles
from engine.core import TAU, Palette, back_out, clamp, ease, ellipse, hexc, lerp, prog, rng, rounded_rect, window
from engine.scene import Timeline, label, sparkles, tag
from engine.voice import narrate
from engine.kit import blinking, brand_plate, episode_audio, keyed_cam, lens, paint
from episodes.e009_tardigrade.script import SCRIPT, SFX

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = "009-teddy-the-tardigrade"
INK = hexc("#3a2a1a")
CX = 540                       # the frame's centre line
TOP_LABEL_Y = 560              # scene coords (screen + 170): below the badge, above the action
FL = bg.MOSS_FLOOR             # the leaf Teddy walks on (world)
TSC = 1.25                     # Teddy's scale in the moss (≈ 370 px long: 0.5 mm at ~700 px/mm)
WATER = (0.78, 0.9, 0.96)
METAL = Palette("#d9d4c8", "#f3efe6", "#a8a294", "#5e584c")
PANEL = Palette("#c9a24a", "#e8c870", "#9a7a2a", "#5a4414")
SAND = Palette("#e2c89a", "#f4e2be", "#bd9a66", "#7a5c34")
ALGA = Palette("#7fb85a", "#b6dc8c", "#5a8f3c", "#3a5f24")
ICE = Palette("#e4f1f8", "#ffffff", "#b9d4e2", "#6a8a9e")


def tint(c, rgb):
    """Light changes (dry heat, night): multiply the finished picture (judge lessons: never a grey dim)."""
    if min(rgb) > 0.995:
        return
    c.save()
    c.set_operator(cairo.OPERATOR_MULTIPLY)
    c.set_source_rgb(*rgb)
    c.paint()
    c.restore()


# ====================================================================== props
def spacecraft(c, st, x, y, s, t, tray_open=1.0, module=1.0, sep=0.0):
    """A plain uncrewed capsule (not a copy of any real craft): a round return capsule on a cylinder, with an
    experiment tray on its outside whose lid is open. Returns the world point of the tray's middle."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.rotate(0.05 * math.sin(t * 0.3))
    if module > 0:                                           # service module (only the round capsule comes home)
        c.save()
        c.translate(-260 * sep, -200 * sep)
        c.rotate(-0.5 * sep)
        c.push_group()
        st.part(c, lambda cc: rounded_rect(cc, -250, -70, 190, 140, 30), METAL, -155, 0, 110, seed=501)
        for k in range(3):
            st.line(c, [(-230 + k * 60, -66), (-230 + k * 60, 66)], 2.0, METAL.dark, 0.6)
        c.pop_group_to_source()
        c.paint_with_alpha(module)
        c.restore()
    st.part(c, lambda cc: ellipse(cc, 0, 0, 120, 120, 0), METAL, 0, 0, 120, seed=502)                # the capsule
    for a in (-0.6, 0.2, 1.0):
        st.line(c, [(math.cos(a) * 118, math.sin(a) * 118), (math.cos(a + 2.2) * 118, math.sin(a + 2.2) * 118)],
                1.6, METAL.dark, 0.35)
    st.line(c, [(-60, -112), (-90, -180)], 3.0, METAL.line, 0.8)                                        # antenna
    c.arc(-92, -184, 6, 0, TAU)
    c.set_source_rgba(*METAL.line[:3], 0.8)
    c.fill()
    # the tray on the outside, lid swung open
    st.part(c, lambda cc: rounded_rect(cc, 104, -34, 80, 68, 8), PANEL, 144, 0, 40, seed=503)
    ellipse(c, 144, 0, 30, 22, 0)
    c.set_source_rgba(0.35, 0.3, 0.2, 0.55)
    c.fill()
    for i in range(7):                                       # tiny dried specks in the tray
        ellipse(c, 128 + (i % 4) * 10, -8 + (i // 4) * 14, 3.5, 2.6, 0.3)
        c.set_source_rgba(0.85, 0.7, 0.55, 1)
        c.fill()
    lid = -1.9 * ease(tray_open)
    c.save()
    c.translate(184, -34)
    c.rotate(lid)
    st.part(c, lambda cc: rounded_rect(cc, -80, -8, 80, 10, 4), PANEL, -40, -3, 40, seed=504)
    c.restore()
    c.restore()
    return x + 144 * s, y


def tray_inside(c, st, x, y, r, t, n=9, wake=None, eggs=0.0):
    """What a lens sees in the tray (or a dish): a few dried tardigrades (tuns) lying on a pale surface. wake(i)
    -> 0..1 uncurls tun i (it then walks a little). Returns nothing."""
    rr = rng(9)
    spots = [(x + rr.uniform(-r * 0.6, r * 0.6), y + rr.uniform(-r * 0.45, r * 0.5)) for _ in range(n)]
    spots.sort(key=lambda p: p[1])
    for i, (px, py) in enumerate(spots):
        w = wake(i) if wake else 0.0
        walk = ease(prog(w, 0.6, 1.0))
        flip = i % 2 == 1
        px += (-1 if flip else 1) * 40 * walk * (1 + 0.3 * math.sin(t + i))
        c.save()
        c.translate(px, py)
        if flip:
            c.scale(-1, 1)
        teddy.draw(c, st, 0, 0, 0.42, phase=t * 2 + i, walking=walk > 0.05, tun=1 - ease(min(1.0, w * 1.4)),
                   blink=blinking(t, i * 0.4, 3.0))
        c.restore()
    if eggs > 0:
        teddy.draw_eggs(c, st, x + r * 0.05, y + r * 0.62, 0.55, t, n=5, alpha=eggs)


def sand_grain(c, st, x, y, r, ang):
    """A grain of sand: a rounded, faceted pebble of quartz (about the length of a tardigrade)."""
    rr = rng(31)
    pts = []
    for k in range(9):
        a = k / 9 * TAU + ang
        d = r * rr.uniform(0.82, 1.0)
        pts.append((x + math.cos(a) * d, y + math.sin(a) * d * 0.86))

    def path(cc):
        cc.move_to(*pts[0])
        for p in pts[1:]:
            cc.line_to(*p)
        cc.close_path()
    st.part(c, path, SAND, x, y, r, seed=505)
    for k in range(3):                                         # facets catching light
        a = ang + k * 2.1
        st.line(c, [(x + math.cos(a) * r * 0.2, y + math.sin(a) * r * 0.2),
                    (x + math.cos(a + 0.6) * r * 0.7, y + math.sin(a + 0.6) * r * 0.6)], 2.0, SAND.light, 0.8)


def ghost_bear(c, x, y, s, a, t):
    """A dotted outline of a small bear walking (an original, generic teddy-bear shape) for "look like tiny bears"."""
    if a <= 0:
        return
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    bob = 3 * math.sin(t * 4)
    c.new_path()
    ellipse(c, 0, -90 + bob, 120, 70, 0)                       # body
    ellipse(c, 120, -120 + bob, 52, 48, 0)                     # head
    for ex in (100, 136):                                      # ears
        c.new_sub_path()
        c.arc(ex, -164 + bob, 16, 0, TAU)
    for k, lx in enumerate((-80, -30, 40, 85)):                # legs
        sw = 10 * math.sin(t * 4 + k * 1.6)
        c.new_sub_path()
        ellipse(c, lx + sw, -20, 24, 30, 0)
    c.set_source_rgba(1, 1, 1, 0.35 * a)
    c.fill_preserve()
    c.set_dash([10, 9])
    c.set_line_width(4)
    c.set_source_rgba(*INK[:3], 0.55 * a)
    c.stroke()
    c.set_dash([])
    c.arc(146, -126 + bob, 5, 0, TAU)
    c.set_source_rgba(*INK[:3], 0.6 * a)
    c.fill()
    c.restore()


def water_film(c, wet, t, x0=-200, x1=1300):
    """The thin film of water over the leaf floor, and dome drops on the side leaves; wet 0..1 dries it away."""
    if wet <= 0.01:
        return
    h = 70 * wet
    y = FL + 6
    c.move_to(x0, y + 40)
    for i in range(41):
        x = lerp(x0, x1, i / 40)
        c.line_to(x, y - h + 4 * math.sin(x * 0.012 + t * 1.3))
    c.line_to(x1, y + 40)
    c.close_path()
    c.set_source_rgba(*WATER, 0.32 * min(1.0, wet * 1.5))
    c.fill()
    c.move_to(x0, y - h)
    for i in range(41):
        x = lerp(x0, x1, i / 40)
        c.line_to(x, y - h + 4 * math.sin(x * 0.012 + t * 1.3))
    c.set_source_rgba(1, 1, 1, 0.55 * wet)
    c.set_line_width(3)
    c.stroke()
    for (dx, dy, r) in ((150, 760, 120), (930, 640, 100), (880, 1080, 80), (170, 1120, 70)):
        rr = r * wet
        if rr < 4:
            continue
        g = cairo.RadialGradient(dx - rr * 0.3, dy - rr * 0.4, rr * 0.1, dx, dy, rr)
        g.add_color_stop_rgba(0, 1, 1, 1, 0.55)
        g.add_color_stop_rgba(0.7, *WATER, 0.25)
        g.add_color_stop_rgba(1, 0.55, 0.75, 0.85, 0.45)
        ellipse(c, dx, dy, rr, rr * 0.92, 0)
        c.set_source(g)
        c.fill()
        ellipse(c, dx - rr * 0.35, dy - rr * 0.4, rr * 0.22, rr * 0.12, -0.5)
        c.set_source_rgba(1, 1, 1, 0.8)
        c.fill()


def raindrops(c, t, t0, t1):
    """Drizzle at this magnification: drops about as wide as a tardigrade is long, falling onto the side leaves
    and bursting into beads (never onto Teddy)."""
    for i in range(9):
        start = t0 + i * (t1 - t0) / 9
        k = prog(t, start, start + 0.55)
        if k <= 0:
            continue
        x = (120, 960, 260, 840, 60, 1010, 330, 760, 190)[i]
        y_land = (900, 820, 1150, 1000, 700, 1180, 760, 640, 1030)[i]
        r = (110, 90, 80, 100, 70, 85, 60, 75, 65)[i]
        if k < 1:
            y = lerp(-200, y_land, ease(k) ** 1.4)
            g = cairo.RadialGradient(x - r * 0.3, y - r * 0.4, r * 0.1, x, y, r)
            g.add_color_stop_rgba(0, 1, 1, 1, 0.6)
            g.add_color_stop_rgba(1, 0.6, 0.8, 0.9, 0.45)
            ellipse(c, x, y, r * 0.9, r * 1.08, 0)
            c.set_source(g)
            c.fill()
        burst = prog(t, start + 0.55, start + 1.1)
        if 0 < burst < 1:
            for j in range(6):
                a = -math.pi * (0.1 + 0.8 * j / 5)
                d = r * 1.4 * ease(burst)
                ellipse(c, x + math.cos(a) * d, y_land + math.sin(a) * d * 0.6, r * 0.2 * (1 - burst),
                        r * 0.2 * (1 - burst), 0)
                c.set_source_rgba(*WATER, 0.7 * (1 - burst))
                c.fill()


def algae(c, st, x, y, t, a=1.0):
    """A few round green algae cells on the leaf: Teddy's breakfast."""
    for i, (dx, dy, r) in enumerate(((0, 0, 30), (52, 14, 24), (-40, 18, 22), (20, -34, 20))):
        st.part(c, lambda cc, dx=dx, dy=dy, r=r: ellipse(cc, x + dx, y + dy + 2 * math.sin(t + i), r, r, 0), ALGA,
                x + dx, y + dy, r, seed=520 + i, alpha=a)
        ellipse(c, x + dx - r * 0.3, y + dy - r * 0.35, r * 0.3, r * 0.2, -0.4)
        c.set_source_rgba(1, 1, 1, 0.45 * a)
        c.fill()


def rotifer(c, st, x, y, s, t, a=1.0, seed=0):
    """A rotifer standing on the leaf by its foot: a see-through vase-shaped body with a two-lobed crown of beating
    hairs on top (Milnesium's usual prey; e009 judge pass 1). Shown nearby, never eaten on screen."""
    if a <= 0:
        return
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.rotate(0.12 * math.sin(t * 1.3 + seed))
    body = Palette("#dfe9d2", "#f4f8ee", "#b9c9a6", "#6f8060")

    def vase(cc):
        cc.move_to(0, 0)
        cc.curve_to(-10, -30, -34, -60, -32, -100)
        cc.curve_to(-30, -130, -22, -146, -18, -150)
        cc.line_to(18, -150)
        cc.curve_to(22, -146, 30, -130, 32, -100)
        cc.curve_to(34, -60, 10, -30, 0, 0)
        cc.close_path()
    st.part(c, vase, body, 0, -80, 40, seed=610 + seed, alpha=a)
    ellipse(c, 0, -95, 12, 16, 0)                                     # its gut, a darker spot inside
    c.set_source_rgba(0.55, 0.62, 0.4, 0.5 * a)
    c.fill()
    for sx in (-1, 1):                                                # the two-lobed crown
        cx_, cy_ = sx * 17, -160
        ellipse(c, cx_, cy_, 19, 14, 0)
        c.set_source_rgba(0.93, 0.96, 0.9, 0.9 * a)
        c.fill_preserve()
        c.set_source_rgba(0.43, 0.5, 0.38, 0.8 * a)
        c.set_line_width(2.5)
        c.stroke()
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for k in range(9):                                            # beating hairs: a wave runs round the lobe
            ang = math.pi * (1.05 + 0.9 * k / 8)
            wob = 0.25 * math.sin(t * 9 + k * 0.8 + seed)
            r0, r1 = 19, 31
            c.move_to(cx_ + math.cos(ang) * r0, cy_ + math.sin(ang) * r0 * 0.75)
            c.line_to(cx_ + math.cos(ang + wob) * r1, cy_ + math.sin(ang + wob) * r1 * 0.75)
        c.set_source_rgba(0.43, 0.5, 0.38, 0.85 * a)
        c.set_line_width(2)
        c.stroke()
    c.restore()


def icon_heat(c, x, y, r, a):
    """A thermometer, red to the top."""
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x, y + r * 0.45)
    c.line_to(x, y - r * 0.85)
    c.set_source_rgba(0.45, 0.35, 0.3, a)
    c.set_line_width(r * 0.42)
    c.stroke()
    c.move_to(x, y + r * 0.45)
    c.line_to(x, y - r * 0.85)
    c.set_source_rgba(1, 0.97, 0.92, a)
    c.set_line_width(r * 0.26)
    c.stroke()
    c.move_to(x, y + r * 0.45)
    c.line_to(x, y - r * 0.6)
    c.set_source_rgba(0.88, 0.3, 0.22, a)
    c.set_line_width(r * 0.16)
    c.stroke()
    c.arc(x, y + r * 0.6, r * 0.32, 0, TAU)
    c.set_source_rgba(0.88, 0.3, 0.22, a)
    c.fill()


def icon_nowater(c, x, y, r, a):
    """A water drop, crossed out."""
    c.move_to(x, y - r * 0.9)
    c.curve_to(x + r * 0.15, y - r * 0.5, x + r * 0.6, y - r * 0.1, x + r * 0.6, y + r * 0.3)
    c.curve_to(x + r * 0.6, y + r * 0.7, x + r * 0.25, y + r * 0.9, x, y + r * 0.9)
    c.curve_to(x - r * 0.25, y + r * 0.9, x - r * 0.6, y + r * 0.7, x - r * 0.6, y + r * 0.3)
    c.curve_to(x - r * 0.6, y - r * 0.1, x - r * 0.15, y - r * 0.5, x, y - r * 0.9)
    c.set_source_rgba(0.4, 0.65, 0.88, a)
    c.fill()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x - r * 0.8, y + r * 0.8)
    c.line_to(x + r * 0.8, y - r * 0.8)
    c.set_source_rgba(0.75, 0.3, 0.25, a)
    c.set_line_width(7)
    c.stroke()


def icon_satellite(c, x, y, r, a):
    """A small spacecraft: a round body with two solar panels."""
    for sx in (-1, 1):
        c.rectangle(x + sx * r * 0.42 - (r * 0.5 if sx < 0 else 0), y - r * 0.22, r * 0.5, r * 0.44)
    c.set_source_rgba(0.35, 0.45, 0.7, a)
    c.fill()
    c.arc(x, y, r * 0.36, 0, TAU)
    c.set_source_rgba(0.72, 0.68, 0.6, a)
    c.fill_preserve()
    c.set_source_rgba(0.35, 0.3, 0.26, a)
    c.set_line_width(4)
    c.stroke()


def icon_moon(c, x, y, r, a):
    c.push_group()
    c.arc(x, y, r * 0.55, 0, TAU)
    c.set_source_rgba(0.95, 0.93, 0.8, 1)
    c.fill()
    c.set_operator(cairo.OPERATOR_DEST_OUT)
    c.arc(x + r * 0.28, y - r * 0.15, r * 0.48, 0, TAU)
    c.fill()
    c.pop_group_to_source()
    c.paint_with_alpha(a)


def icon_snow(c, x, y, r, a):
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(3):
        ang = k * math.pi / 3
        c.move_to(x - math.cos(ang) * r, y - math.sin(ang) * r)
        c.line_to(x + math.cos(ang) * r, y + math.sin(ang) * r)
    c.set_source_rgba(0.35, 0.6, 0.8, a)
    c.set_line_width(7)
    c.stroke()


def icon_sun(c, x, y, r, a, col=(0.95, 0.66, 0.2)):
    c.arc(x, y, r * 0.5, 0, TAU)
    c.set_source_rgba(*col, a)
    c.fill()
    for k in range(8):
        ang = k * TAU / 8
        c.move_to(x + math.cos(ang) * r * 0.68, y + math.sin(ang) * r * 0.68)
        c.line_to(x + math.cos(ang) * r, y + math.sin(ang) * r)
    c.set_line_width(6)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.stroke()


def icon_planet(c, x, y, r, a):
    c.arc(x, y, r * 0.55, 0, TAU)
    c.set_source_rgba(0.35, 0.45, 0.75, a)
    c.fill()
    c.save()
    c.translate(x, y)
    c.scale(1, 0.32)
    c.arc(0, 0, r, 0, TAU)
    c.restore()
    c.set_source_rgba(0.35, 0.45, 0.75, a)
    c.set_line_width(5)
    c.stroke()


def icon_cloud(c, x, y, r, a, rain=0.0, t=0.0):
    for dx, dy, rr in ((-0.5, 0.1, 0.45), (0.0, -0.15, 0.6), (0.5, 0.1, 0.45)):
        c.new_sub_path()
        c.arc(x + dx * r, y + dy * r, rr * r, 0, TAU)
    c.set_source_rgba(0.6, 0.7, 0.8, a)
    c.fill()
    if rain > 0:
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for k in range(4):
            px = x - r * 0.45 + k * r * 0.3
            off = ((t * 1.6 + k * 0.3) % 1.0) * r * 0.5
            c.move_to(px, y + r * 0.5 + off)
            c.line_to(px - 6, y + r * 0.5 + off + 18)
        c.set_source_rgba(0.4, 0.6, 0.85, a * rain)
        c.set_line_width(5)
        c.stroke()


def dish(c, x, y, r, a=1.0, water=0.0):
    """A glass lab dish seen from above, with water filling it (0..1)."""
    if a <= 0:
        return
    c.save()
    for k, (w, al) in enumerate(((14, 0.10), (8, 0.12))):
        ellipse(c, x, y + 10 + k * 4, r + w, (r + w) * 0.95, 0)
        c.set_source_rgba(0.3, 0.2, 0.1, al * a)
        c.fill()
    ellipse(c, x, y, r, r * 0.95, 0)
    c.set_source_rgba(0.96, 0.97, 0.98, 0.9 * a)
    c.fill()
    if water > 0:
        ellipse(c, x, y, r * (0.4 + 0.58 * ease(water)), r * 0.95 * (0.4 + 0.58 * ease(water)), 0)
        c.set_source_rgba(*WATER, 0.6 * a * min(1.0, water * 2))
        c.fill()
    ellipse(c, x, y, r, r * 0.95, 0)
    c.set_source_rgba(0.6, 0.68, 0.72, a)
    c.set_line_width(6)
    c.stroke()
    ellipse(c, x - r * 0.45, y - r * 0.5, r * 0.3, r * 0.08, -0.6)
    c.set_source_rgba(1, 1, 1, 0.7 * a)
    c.fill()
    c.restore()


def dropper(c, x, y, a, squeeze=0.0):
    """A glass dropper with a rubber bulb, tip at (x, y)."""
    if a <= 0:
        return
    c.save()
    rounded_rect(c, x - 14, y - 240, 28, 230, 12)
    c.set_source_rgba(0.9, 0.95, 0.98, 0.85 * a)
    c.fill_preserve()
    c.set_source_rgba(0.55, 0.65, 0.7, a)
    c.set_line_width(4)
    c.stroke()
    ellipse(c, x, y - 290, 34 * (1 - 0.2 * squeeze), 60 * (1 + 0.1 * squeeze), 0)
    c.set_source_rgba(0.85, 0.45, 0.4, a)
    c.fill()
    c.restore()


def freezer(c, st, x, y, a, t):
    """A lab freezer, door open, frost inside, holding a labelled bag of moss."""
    if a <= 0:
        return
    c.push_group()
    st.part(c, lambda cc: rounded_rect(cc, x - 220, y - 260, 440, 520, 30), ICE, x, y, 260, seed=530)
    rounded_rect(c, x - 180, y - 220, 360, 440, 18)
    c.set_source_rgba(*hexc("#cfe5f0"))
    c.fill()
    rr = rng(4)
    for _ in range(40):                                   # frost
        ellipse(c, x + rr.uniform(-175, 175), y + rr.uniform(-215, 215), rr.uniform(4, 14), rr.uniform(3, 8),
                rr.uniform(0, 3))
        c.set_source_rgba(1, 1, 1, rr.uniform(0.4, 0.9))
        c.fill()
    for sy in (-60, 80):                                   # shelves
        st.line(c, [(x - 175, y + sy), (x + 175, y + sy)], 4, ICE.line, 0.6)
    # the moss sample in a bag, with a tag
    st.part(c, lambda cc: rounded_rect(cc, x - 110, y - 190, 220, 120, 20), Palette("#eef6fa", "#ffffff",
                                                                                   "#c6dbe6", "#7a96a6"),
            x, y - 130, 110, seed=531, alpha=0.9)
    for k in range(18):
        a_ = k * 0.7
        c.arc(x - 70 + (k * 37) % 140, y - 140 + 18 * math.sin(a_), 12, 0, TAU)
        c.set_source_rgba(*hexc("#7f9e5a"))
        c.fill()
    c.pop_group_to_source()
    c.paint_with_alpha(a)


# ====================================================================== the episode
def build(style_name):
    st = styles.get(style_name)
    TEASER = 1.35
    track, Q, caps, end = narrate(SCRIPT, os.path.join(HERE, "voice_cache"), t0=TEASER + 0.15)
    DUR = end + 4.9                      # end card fully readable >= 4 s
    tl = Timeline(DUR, captions=caps)
    ctx = {"style": st, "vignette": bg.vignette(), "watermark": True, "fade_in": 0.0}
    q = Q

    def ted(c, x, y, s, t, flip=False, **kw):
        """Teddy; flip=True faces her left (set for a whole shot, never animated)."""
        kw.setdefault("blink", blinking(t, 0.3, 3.2))
        if flip:
            c.save()
            c.translate(x, y)
            c.scale(-1, 1)
            teddy.draw(c, st, 0, 0, s, **kw)
            c.restore()
        else:
            teddy.draw(c, st, x, y, s, **kw)

    def card(c):
        """Parchment card in screen coords (undoes the stage lift). Caller restores."""
        c.save()
        c.translate(0, 170)
        paint(c, bg.parchment())

    def float_in(c, t, ox=CX, oy=900, amp=2.2, span=None, push=(0.95, 1.3)):
        """Card actors drift, breathe and push in over the scene `span` (judge lessons: a flat card needs a big
        push-in, not a polite one; labels stay still, drawn after the caller's restore)."""
        c.save()
        c.translate(ox + 14 * amp * math.sin(t * 0.7), oy + 10 * amp * math.sin(t * 0.9 + 1.0))
        c.rotate(0.025 * amp * math.sin(t * 0.5))
        k = 1 + 0.03 * amp * math.sin(t * 0.8)
        if span:
            k *= lerp(push[0], push[1], ease(prog(t, span[0], span[1])))
        c.scale(k, k)
        c.translate(-ox, -oy)

    # ================================================================== S. space: the hook
    CAP = (540, 820)
    L_S = (540, 1290, 205)                 # the lens on the tray (scene coords), clear of the craft and captions
    ALIVE = q["alive"].word("alive")
    cam_s = keyed_cam([(0.0, 1.25, 560, 900), (q["hook"].end, 1.0, 540, 1000), (q["teddy"].start, 1.08, 540, 980)])

    def space_scene(c, t, cam, tray_open, lens_fn, la, home=0.0):
        """home 0..1: the capsule drops toward the Earth under a parachute (the animals were revived back on the
        ground, never in orbit: e009 judge pass 2)."""
        c.save()
        cam.apply(c)
        paint(c, bg.space())
        bg.motes(c, t * 0.4, n=10, y0=200, y1=1300, seed=8, col=(1, 1, 1), a=0.35)
        hx = CAP[0] + 12 * math.sin(t * 0.25) + 60 * home
        hy = CAP[1] + 8 * math.sin(t * 0.33) + 560 * home ** 1.3
        hs = lerp(1.25, 0.6, home)
        sep = ease(prog(home, 0.0, 0.35))                            # the service module drifts off and burns away
        air = ease(prog(home, 0.25, 0.5))                            # down into the air: the sky turns blue
        if air > 0:
            g = cairo.LinearGradient(0, -200, 0, 2200)
            g.add_color_stop_rgba(0, 0.42, 0.6, 0.85, 0.95 * air)
            g.add_color_stop_rgba(1, 0.78, 0.88, 0.95, 0.95 * air)
            c.set_source(g)
            c.paint()
            for i in range(5):                                       # a few soft clouds rising past
                cy_ = ((i * 430 - t * 260) % 2200) - 200
                for dx_, rr in ((-60, 50), (0, 70), (60, 50)):
                    c.arc(150 + (i * 397) % 800 + dx_, cy_, rr, 0, TAU)
                    c.set_source_rgba(1, 1, 1, 0.5 * air)
                    c.fill()
        glow = window(home, 0.08, 0.38, 0.08, 0.12)                  # a short re-entry glow under the capsule
        if glow > 0:
            g = cairo.RadialGradient(hx, hy + 80 * hs, 10, hx, hy + 80 * hs, 220 * hs)
            g.add_color_stop_rgba(0, 1.0, 0.75, 0.35, 0.85 * glow)
            g.add_color_stop_rgba(1, 1.0, 0.45, 0.15, 0.0)
            c.set_source(g)
            c.paint()
        chute = back_out(prog(home, 0.5, 0.68)) if home > 0.5 else 0.0
        if chute > 0:                                                # the parachute pops open from a bundle, in the air
            py = hy - 330 * hs * min(1.0, 0.3 + 0.7 * chute)
            pw = 260 * hs * (0.2 + 0.8 * chute)
            for k in range(2):
                c.move_to(hx - pw if k == 0 else hx + pw, py)
                c.line_to(hx, hy - 40 * hs)
            c.set_source_rgba(0.95, 0.92, 0.85, 0.9)
            c.set_line_width(3)
            c.stroke()
            c.save()
            c.translate(hx, py)
            c.scale(1, 0.62)
            c.arc(0, 0, pw, math.pi, TAU)
            c.close_path()
            c.restore()
            c.set_source_rgba(0.95, 0.55, 0.3, 1.0)
            c.fill_preserve()
            c.set_source_rgba(0.3, 0.2, 0.15, 1.0)
            c.set_line_width(4)
            c.stroke()
        tx, ty = spacecraft(c, st, hx, hy, hs, t, tray_open, module=1 - ease(prog(home, 0.1, 0.35)), sep=sep)
        c.restore()
        sx, sy = cam.screen(tx, ty)
        if la > 0:
            LX, LY, LR = L_S
            c.move_to(sx, sy)                                        # a soft thread from the tray to the lens
            c.line_to(LX + 20, LY - LR)
            c.set_source_rgba(1, 1, 1, 0.45 * la)
            c.set_line_width(3)
            c.set_dash([8, 8])
            c.stroke()
            c.set_dash([])
            lens(c, LX, LY, LR * (0.5 + 0.5 * la), lens_fn, la, t)

    def s_hook(c, t, ctx):
        cam = cam_s(t)
        LX, LY, LR = L_S
        home = ease(prog(t, q["alive"].start + 0.1, q["teddy"].start))
        la = 1 - ease(prog(t, q["alive"].start - 0.2, q["alive"].start + 0.3))

        def inner(cc):
            g = cairo.RadialGradient(LX, LY, 20, LX, LY, LR)
            g.add_color_stop_rgba(0, *hexc("#ece4d2"))
            g.add_color_stop_rgba(1, *hexc("#c9bfa8"))
            cc.set_source(g)
            cc.paint()
            tray_inside(cc, st, LX, LY - 20, LR, t, n=7)
        space_scene(c, t, cam, 1.0 - home, inner, la, home=home)
        label(c, "They survived open space", CX, TOP_LABEL_Y - 40, 1 - ease(prog(t, 2.4, 2.9)), size=50)
        label(c, "dried tardigrades, magnified", CX, TOP_LABEL_Y - 40,
              window(t, 3.0, q["alive"].start + 0.2, 0.3, 0.3), size=36)
        label(c, "home to Earth, then given water", CX, TOP_LABEL_Y - 40,
              window(t, q["alive"].start + 0.2, q["teddy"].start + 0.35, 0.3, 0.2), size=36)

    tl.add(s_hook, 0.0, q["teddy"].start + 0.35, trans_dur=0.3)

    # ================================================================== M. the moss world (one camera per visit)
    def moss_scene(c, t, cam, dry, wet, actors, sun=0.0):
        c.save()
        cam.apply(c)
        paint(c, bg.moss())
        if dry > 0:
            c.set_source_surface(bg.moss(dry=True), 0, 0)
            c.paint_with_alpha(ease(dry))
        if sun > 0:
            bg.sunrays(c, t, x=200, y=200, n=9, length=1500, a=0.12 * sun)
        bg.motes(c, t, n=18, y0=300, y1=1500, seed=3, col=(1.0, 0.98, 0.85), a=0.4)
        actors(c, wet)
        c.restore()

    # ------------------------------------------------------------------ M1: meet Teddy (teddy, bear, size)
    M1_0, M1_1 = q["teddy"].start, q["drops"].start
    BEAR, SIZE = q["bear"].word("bears"), q["size"].word("sand")
    cam_m1 = keyed_cam([(M1_0, 1.55, 560, FL - 110), (q["teddy"].end, 1.3, 560, FL - 140),
                        (q["bear"].start + 0.3, 1.05, 540, FL - 260), (q["size"].start, 1.15, 500, FL - 200),
                        (M1_1, 1.2, 500, FL - 200)])

    def tx_m1(t):
        return lerp(520, 640, prog(t, M1_0, M1_1))

    def s_meet(c, t, ctx):
        cam = cam_m1(t)
        x = tx_m1(t)
        ba = window(t, q["bear"].start + 0.7, q["size"].start + 0.2, 0.4, 0.4)      # after the name tag has gone
        ga = ease(prog(t, q["size"].start - 0.2, SIZE))

        def actors(cc, wet):
            ghost_bear(cc, x - 20, FL - 250, 1.25, ba, t)
            if ga > 0:
                gx = lerp(-150, x - 370, ease(ga))
                sand_grain(cc, st, gx, FL - 130, 132, -ga * 4.0)
            ted(cc, x, FL, TSC, t, phase=t * 1.6, walking=True)
            water_film(cc, wet, t)
        moss_scene(c, t, cam, 0.0, 1.0, actors)
        tx_, ty_ = cam.screen(x + 60, FL - 190 * TSC)
        tag(c, "Teddy", clamp(tx_, 220, 860), ty_, window(t, q["teddy"].word("Teddy") - 0.2, q["bear"].start + 0.45,
                                                         0.25, 0.25), sub="a tardigrade")
        label(c, "both about half a millimetre", CX, TOP_LABEL_Y + 40,
              window(t, q["size"].start + 0.3, M1_1 + 0.45, 0.3, 0.2), size=36)

    tl.add(s_meet, M1_0 - 0.2, M1_1 + 0.35, transition="cut")     # a fade ghosted a tun over the capsule

    # ------------------------------------------------------------------ W: the wall, the lens into the moss (drops)
    W0, W1 = q["drops"].start, q["legs"].start
    L_W = (540, 1130, 230)
    cam_w = keyed_cam([(W0 - 0.3, 1.0, 540, 1050), (W1, 1.12, 540, 1010)])

    def s_wall(c, t, ctx):
        cam = cam_w(t)
        c.save()
        cam.apply(c)
        paint(c, bg.stone_wall())
        bg.motes(c, t, n=12, y0=300, y1=1200, seed=6, col=(1, 1, 0.9), a=0.35)
        c.restore()
        mx, my = cam.screen(*bg.WALL_MOSS)
        LX, LY, LR = L_W
        la = ease(prog(t, W0 + 0.4, W0 + 1.1))

        def inner(cc):
            cc.save()
            cc.translate(LX, LY)
            cc.scale(0.42, 0.42)
            cc.translate(-540, -(FL - 120))
            paint(cc, bg.moss())
            ted(cc, 540 + 60 * prog(t, W0, W1), FL, TSC, t, phase=t * 1.6, walking=True)
            water_film(cc, 1.0, t)
            cc.restore()
        if la > 0:
            c.move_to(mx, my - 40)
            c.line_to(LX, LY - LR)
            c.set_source_rgba(1, 1, 1, 0.6 * la)
            c.set_line_width(3)
            c.set_dash([8, 8])
            c.stroke()
            c.set_dash([])
        lens(c, LX, LY - 0 * la, LR, inner, la, t)
        label(c, "moss on an old garden wall", CX, TOP_LABEL_Y + 20, window(t, W0 + 0.6, W1 + 0.3, 0.3, 0.3),
              size=36)

    tl.add(s_wall, W0 - 0.2, W1 + 0.35, transition="cut")      # a fade stood a giant Teddy on the wall

    # ------------------------------------------------------------------ M2: legs, name, problem, drying, tun, years
    M2_0, M2_1 = q["legs"].start, q["flight"].start
    SUN0 = q["sun"].start
    DRY0, DRY1 = q["sun"].word("dries") - 0.3, q["curl"].start + 0.8
    CURL0, CURL1 = q["curl"].word("pulls") - 0.1, q["curl"].word("ball") + 0.2
    STILL = q["dry"].word("leaves")
    YRS0, YRS1 = q["years"].start, q["years"].end + 0.6
    TX_STOP = 600                          # where she stops when the moss dries

    def tx_m2(t):
        return lerp(430, TX_STOP, ease(prog(t, M2_0, q["sun"].end)))

    cam_m2 = keyed_cam([(M2_0, 1.85, 470, FL - 60), (q["legs"].end, 1.75, 505, FL - 70),
                        (q["name"].start + 0.2, 1.25, 540, FL - 220), (q["problem"].start, 1.1, 540, FL - 300),
                        (SUN0 + 0.5, 1.0, 540, FL - 400), (CURL0, 1.45, TX_STOP + 20, FL - 120),
                        (q["tun"].end, 1.7, TX_STOP + 10, FL - 90), (q["dry"].start, 1.7, TX_STOP + 10, FL - 90),
                        (YRS0, 1.55, TX_STOP, FL - 110), (YRS1, 1.45, TX_STOP, FL - 130)])

    NIGHT0, NIGHT1 = YRS0 - 0.4, YRS1

    def years_light(t):
        """One slow blue night over the whole "years" line (e009 passes 1-2: quick dips read as a strobe / grey dim)."""
        k = prog(t, NIGHT0, NIGHT1)
        if k <= 0 or k >= 1:
            return 0.0
        return ease(prog(k, 0.0, 0.3)) * (1 - ease(prog(k, 0.75, 1.0)))

    def s_dry(c, t, ctx):
        cam = cam_m2(t)
        x = tx_m2(t)
        dry = ease(prog(t, DRY0, DRY1))
        wet = 1 - dry
        tun = ease(prog(t, CURL0, CURL1))
        walking = t < q["sun"].end - 0.2
        vap = window(t, q["dry"].start, STILL + 1.4, 0.2, 0.4)

        def actors(cc, w):
            water_film(cc, w, t)
            shrink = lerp(1.0, 0.82, ease(prog(t, STILL - 0.3, STILL + 0.7)))   # the water leaves: she gets smaller
            ted(cc, x, FL, TSC * shrink, t, phase=t * 1.6, walking=walking, tun=tun,
                look=(0.6, -0.6) if q["sun"].start < t < CURL0 else (0.0, 0.0))
            if vap > 0:                                            # water leaving her body as she dries
                for i in range(5):
                    k = ((t - STILL) * 0.55 + i / 5) % 1.0
                    dx_, dy_ = x - 80 + i * 40 + 18 * math.sin(k * 5 + i), FL - 100 - k * 240
                    rr = 15 * (1 - 0.5 * k)
                    ellipse(cc, dx_, dy_, rr, rr * 1.15, 0)
                    cc.set_source_rgba(0.55, 0.78, 0.92, 0.9 * vap * (1 - k))
                    cc.fill_preserve()
                    cc.set_source_rgba(0.3, 0.5, 0.65, 0.7 * vap * (1 - k))
                    cc.set_line_width(2.5)
                    cc.stroke()
                    ellipse(cc, dx_ - rr * 0.35, dy_ - rr * 0.4, rr * 0.3, rr * 0.2, -0.4)
                    cc.set_source_rgba(1, 1, 1, 0.8 * vap * (1 - k))
                    cc.fill()
        moss_scene(c, t, cam, dry, wet, actors, sun=window(t, SUN0 - 0.2, q["years"].start, 0.6, 0.8))
        tint(c, (lerp(1, 1.0, dry), lerp(1, 0.97, dry), lerp(1, 0.9, dry)))
        n = years_light(t)
        if n > 0:
            tint(c, (lerp(1, 0.42, n), lerp(1, 0.52, n), lerp(1, 0.9, n)))
            c.save()
            c.set_source_rgba(0.12, 0.18, 0.42, 0.28 * n)               # a true blue night, not a grey dim
            c.paint()
            c.restore()
            for i in range(22):                                         # stars
                sx_ = (i * 211.7) % 960 + 60
                sy_ = 640 + (i * 97.3) % 380
                tw = 0.6 + 0.4 * math.sin(t * 3 + i)
                c.arc(sx_, sy_, 2.5 + (i % 3), 0, TAU)
                c.set_source_rgba(1, 0.97, 0.85, 0.8 * n * tw)
                c.fill()
            mk = prog(t, NIGHT0, NIGHT1)
            icon_moon(c, lerp(220, 860, mk), 840 - 120 * math.sin(mk * math.pi), 80, n)
        label(c, "claws to grip the moss", CX, TOP_LABEL_Y + 20,
              window(t, q["legs"].start + 0.2, q["name"].start + 0.2, 0.3, 0.3), size=36)
        label(c, "tardus = slow  ·  gradi = to step", CX, TOP_LABEL_Y + 20,
              window(t, q["name"].word("Latin") - 0.1, q["problem"].start + 0.4, 0.3, 0.3), size=36)
        label(c, "dry moss curls its leaves in", CX, TOP_LABEL_Y + 20,
              window(t, q["sun"].word("dries"), q["curl"].start + 0.3, 0.3, 0.3), size=36)
        tx_, ty_ = cam.screen(x, FL - 110)
        label(c, "she shrinks to a small, dry barrel", CX, TOP_LABEL_Y + 20,
              window(t, q["tun"].word("tun") + 0.1, q["dry"].end, 0.3, 0.3), size=36)
        label(c, "no food, no water, no hurry", CX, TOP_LABEL_Y + 20, window(t, YRS0 - 0.5, M2_1 + 0.3, 0.3, 0.3), size=36)
        sparkles(c, tx_, ty_, t, q["tun"].word("tun"), r=110)

    tl.add(s_dry, M2_0 - 0.2, M2_1 + 0.35, transition="cut")      # a fade put a giant Teddy across the wall

    # ================================================================== S2. space again: the 2007 flight
    F0, F1 = q["flight"].start, q["earth"].start
    cam_s2 = keyed_cam([(F0 - 0.2, 1.0, 540, 980), (q["flight"].word("outside"), 1.15, 600, 900),
                        (F1, 1.2, 600, 900)])

    def s_flight(c, t, ctx):
        cam = cam_s2(t)
        LX, LY, LR = L_S
        op = ease(prog(t, q["flight"].word("outside") - 0.3, q["flight"].word("spaceship") + 0.2))

        def inner(cc):
            g = cairo.RadialGradient(LX, LY, 20, LX, LY, LR)
            g.add_color_stop_rgba(0, *hexc("#ece4d2"))
            g.add_color_stop_rgba(1, *hexc("#c9bfa8"))
            cc.set_source(g)
            cc.paint()
            tray_inside(cc, st, LX, LY - 20, LR, t, n=9)
        space_scene(c, t, cam, op, inner, ease(prog(t, q["flight"].word("thousands"), q["flight"].word("thousands") + 0.6)))
        label(c, "2007: a test in orbit", CX, TOP_LABEL_Y - 20,
              window(t, q["flight"].word("Scientists") - 0.1, q["flight"].word("outside"), 0.3, 0.3), size=36)
        label(c, "no air, no water, cosmic rays", CX, TOP_LABEL_Y - 20,
              window(t, q["days"].start - 0.1, F1 + 0.3, 0.3, 0.3), size=36)

    tl.add(s_flight, F0 - 0.2, F1 + 0.35, transition="cut")    # a fade left a dark tun over the Earth

    # ================================================================== P1. the lab dish: water, waking, eggs
    E0, E1 = q["earth"].start, q["frozen"].start
    WAT = q["earth"].word("water")
    WOKE, EGGS = q["woke"].word("woke"), q["woke"].word("eggs")
    D = (540, 900, 330)

    def s_lab(c, t, ctx):
        card(c)
        DX, DY, DR = D
        float_in(c, t, DX, DY, span=(E0 - 0.2, E1 + 0.35))
        water = ease(prog(t, WAT, WAT + 1.0))
        dish(c, DX, DY, DR, 1.0, water)

        def wake(i):
            if i in (2, 6):                                   # not every one woke (judge lessons: "many", not all)
                return 0.0
            return ease(prog(t, WOKE - 0.3 + 0.25 * (i % 5), WOKE + 0.9 + 0.25 * (i % 5)))
        c.save()
        ellipse(c, DX, DY, DR - 8, (DR - 8) * 0.95, 0)
        c.clip()
        tray_inside(c, st, DX, DY - 30, DR * 1.05, t, n=8, wake=wake,
                    eggs=ease(prog(t, EGGS - 0.2, EGGS + 0.4)))
        c.restore()
        da = window(t, WAT - 1.0, WAT + 1.2, 0.3, 0.4)
        sq = window(t, WAT - 0.2, WAT + 0.3, 0.1, 0.2)
        dropper(c, DX + 190, DY - 100 - 60 * (1 - da), da, sq)
        if 0 < prog(t, WAT - 0.1, WAT + 0.4) < 1:
            k = prog(t, WAT - 0.1, WAT + 0.4)
            ellipse(c, DX + 120, lerp(DY - 150, DY - 40, k), 12, 16, 0)
            c.set_source_rgba(*WATER, 0.9)
            c.fill()
        c.restore()
        label(c, "back on the ground, in a dish", CX, TOP_LABEL_Y - 250,
              window(t, E0 + 0.3, WOKE - 0.2, 0.3, 0.3), size=36)
        label(c, "their eggs hatched normally", CX, DY + DR + 90, window(t, EGGS - 0.5, E1 + 0.35, 0.3, 0.2),
              size=36)
        c.restore()

    tl.add(s_lab, E0 - 0.2, E1 + 0.35, trans_dur=0.45)

    # ================================================================== P2. the freezer: 30 years, then babies
    Z0, Z1 = q["frozen"].start, q["trick"].start
    THAW, BAB = q["babies"].word("woke"), q["babies"].word("babies")

    def s_freezer(c, t, ctx):
        card(c)
        float_in(c, t, CX, 880, span=(Z0 - 0.2, Z1 + 0.35))
        fa = 1 - ease(prog(t, THAW - 0.6, THAW))
        freezer(c, st, CX, 860 + 10 * math.sin(t * 0.8), fa, t)
        if fa > 0.2:
            for k in range(14):                              # slow frost sparkle
                kk = ((t * 0.35 + k / 14) % 1.0)
                ellipse(c, CX - 200 + (k * 73) % 400, 640 + kk * 460, 4, 4, 0)
                c.set_source_rgba(1, 1, 1, 0.8 * fa * math.sin(kk * math.pi))
                c.fill()
        da = ease(prog(t, THAW - 0.6, THAW))
        if da > 0:
            DX, DY, DR = 540, 880, 300
            dish(c, DX, DY, DR, da, 1.0)
            w = ease(prog(t, THAW, THAW + 1.0))
            ted(c, DX - 40, DY - 30, 0.75, t, phase=t * 2, tun=1 - w, walking=w > 0.9, alpha=da)
            b = ease(prog(t, BAB - 0.4, BAB + 0.5))
            if b > 0:
                teddy.draw_eggs(c, st, DX + 30, DY + 170, 0.75, t, n=5, hatch=b, alpha=b)
                for i in range(3):                           # babies wandering off
                    bk = ease(prog(t, BAB + 0.2 + i * 0.25, BAB + 1.6 + i * 0.25))
                    if bk > 0:
                        ted(c, DX + 120 + i * 40 + 70 * bk, DY + 120 + i * 34, 0.22, t, phase=t * 3 + i,
                            walking=True, alpha=bk)
        c.restore()
        label(c, "frozen in 1983", CX, TOP_LABEL_Y - 100,
              window(t, Z0 + 0.2, THAW - 0.1, 0.3, 0.3), size=36)
        label(c, "thawed in 2014", CX, TOP_LABEL_Y - 100, window(t, THAW - 0.1, Z1 + 0.35, 0.3, 0.2), size=36)
        tag(c, "another kind of tardigrade", 520, 880 - 150, window(t, THAW - 0.2, Z1 + 0.35, 0.25, 0.2), size=36)
        c.restore()

    tl.add(s_freezer, Z0 - 0.2, Z1 + 0.35, trans_dur=0.45)

    # ================================================================== P3. tough only when dried up
    K0, K1 = q["trick"].start, q["rain"].start
    AWK = q["soft"].word("Awake")
    HURT = q["soft"].word("hurt")
    ICONS = [(icon_heat, "heat", 230), (icon_nowater, "no water", 540), (icon_satellite, "space", 850)]

    def s_tough(c, t, ctx):
        card(c)
        float_in(c, t, CX, 900, span=(K0 - 0.2, K1 + 0.35), push=(0.95, 1.22))
        op = ease(prog(t, AWK - 0.2, AWK + 0.8))
        shield = ease(prog(t, K0 + 0.1, K0 + 0.8)) * (1 - op)
        y0 = 980
        fl = math.sin(math.pi * prog(t, HURT - 0.05, HURT + 0.6))  # she flinches as the heat reaches her
        lean = ease(prog(t, HURT - 0.05, HURT + 0.5))               # and edges away from the thermometer
        shiver = 3 * math.sin(t * 60) * window(t, HURT, HURT + 0.5, 0.05, 0.15)
        tsc = lerp(1.15, 1.4, op)
        c.save()
        c.translate(CX - 30 + 40 * lean + shiver, y0)
        c.scale(1 + 0.06 * fl, 1 - 0.1 * fl)
        ted(c, 0, 0, tsc, t, phase=t * 1.4, tun=1 - op, happy=0.0,
            breathe=math.sin(t * 2.6) * 1.6 * op, blink=0.0 if fl > 0.05 else blinking(t, 0.3, 3.2))
        flush = window(t, HURT - 0.1, K1 + 0.35, 0.3, 0.3)
        if flush > 0:                                               # a warm flush on her back end, where the heat hits
            g = cairo.RadialGradient(-110 * tsc, -75 * tsc, 5, -110 * tsc, -75 * tsc, 55 * tsc)
            g.add_color_stop_rgba(0, 0.9, 0.3, 0.25, 0.35 * flush)
            g.add_color_stop_rgba(1, 0.9, 0.3, 0.25, 0.0)
            c.set_source(g)
            c.paint()
        c.restore()
        if shield > 0:
            ellipse(c, CX, y0 - 50, 230, 150, 0)
            c.set_source_rgba(0.95, 0.8, 0.4, 0.18 * shield)
            c.fill_preserve()
            c.set_source_rgba(0.85, 0.62, 0.2, 0.8 * shield)
            c.set_line_width(5)
            c.stroke()
        sparkles(c, CX, y0 - 60, t, AWK, r=150)
        c.restore()
        for i, (fn, name, ix) in enumerate(ICONS):                  # icons + names stay put: they bob, no push
            a = ease(prog(t, K0 + 0.3 + i * 0.3, K0 + 0.7 + i * 0.3)) * (1 - op)
            if i == 0:                                              # awake, the heat comes back and pulses at her
                a = max(a, ease(prog(t, AWK + 0.4, AWK + 1.0)))
            if a <= 0:
                continue
            bob = 10 * math.sin(t * 1.6 + i)
            if i == 0 and t > AWK + 0.4:
                bob += 14 * abs(math.sin(t * 4.0))
            fn(c, ix, 620 + bob, 52, a)
            label(c, name, ix, 715, a, size=34)
        if t > HURT - 0.6:                                          # warm waves roll from the thermometer to her
            hk = window(t, HURT - 0.6, K1 + 0.35, 0.4, 0.3)
            for j in range(3):
                k = ((t - HURT + 0.6) * 0.55 + j / 3) % 1.0
                rr = lerp(60, 260, k)
                c.arc(230, 640, rr, 0.15 * math.pi, 0.42 * math.pi)
                c.set_source_rgba(0.92, 0.42, 0.22, 0.75 * hk * math.sin(k * math.pi))
                c.set_line_width(10)
                c.set_line_cap(cairo.LINE_CAP_ROUND)
                c.stroke()
        label(c, "dried, she survives what harms her awake", CX, 1240, window(t, K0 + 0.6, AWK - 0.1, 0.3, 0.3),
              size=34)
        label(c, "awake: much less heat can harm her", CX, 1240, window(t, AWK + 0.4, K1 + 0.35, 0.3, 0.2), size=34)
        c.restore()

    tl.add(s_tough, K0 - 0.2, K1 + 0.35, trans_dur=0.45)

    # ================================================================== M3. rain: the moss soaks up, Teddy uncurls
    R0, R1 = q["rain"].start, q["end"].start
    RAIN = q["rain"].word("rains")
    UNC = q["rain"].word("uncurls")
    BRK = q["rain"].word("breakfast")
    cam_m3 = keyed_cam([(R0 - 0.2, 1.0, 540, FL - 420), (UNC - 0.6, 1.5, 560, FL - 120), (BRK, 1.3, 700, FL - 170),
                        (R1 + 0.3, 1.25, 700, FL - 170)])

    def s_rain(c, t, ctx):
        cam = cam_m3(t)
        wet = ease(prog(t, RAIN + 0.3, RAIN + 1.8))
        tun = 1 - ease(prog(t, UNC - 0.3, UNC + 1.2))
        walk = ease(prog(t, BRK - 0.8, R1 + 0.5))
        x = lerp(540, 590, walk)

        def actors(cc, w):
            ra_ = ease(prog(t, UNC, UNC + 0.8))
            rotifer(cc, st, 860, FL - 8, 0.95, t, a=ra_, seed=0)
            rotifer(cc, st, 930, FL - 4, 0.8, t, a=ra_, seed=2)
            ted(cc, x, FL, TSC, t, phase=t * 1.6, walking=walk > 0.02 and walk < 0.98, tun=tun)
            water_film(cc, w, t)
            raindrops(cc, t, RAIN - 0.6, UNC)
            ra = window(t, RAIN - 0.5, UNC + 0.4, 0.3, 0.6)         # the rain itself: streaks across the whole view
            if ra > 0:
                cc.set_line_cap(cairo.LINE_CAP_ROUND)
                surf_y = FL + 6 - 70 * w                         # the water's surface: rain stops there
                cc.save()
                cc.rectangle(-400, -600, 2000, surf_y + 600)
                cc.clip()
                for i in range(90):
                    rx_ = (i * 137.5) % 1300 - 100
                    ry_ = ((t * 1500 + i * 211) % 2100) - 300
                    cc.move_to(rx_, ry_)
                    cc.line_to(rx_ - 14, ry_ + 90)
                cc.set_source_rgba(0.32, 0.5, 0.65, 0.45 * ra)
                cc.set_line_width(7)
                cc.stroke_preserve()
                cc.set_source_rgba(0.92, 0.97, 1.0, 0.85 * ra)
                cc.set_line_width(3.5)
                cc.stroke()
                cc.restore()
                for i in range(10):                              # rings where drops hit the water
                    k = (t * 1.8 + i * 0.37) % 1.0
                    rx_ = (i * 263.1) % 1200 - 40
                    ellipse(cc, rx_, surf_y + 6, 10 + 50 * k, 4 + 12 * k, 0)
                    cc.set_source_rgba(0.95, 0.98, 1.0, 0.7 * ra * (1 - k) * ease(prog(w, 0.2, 0.6)))
                    cc.set_line_width(3)
                    cc.stroke()
        moss_scene(c, t, cam, 1 - wet, wet, actors)
        label(c, "moss soaks up rain like a sponge", CX, TOP_LABEL_Y + 20,
              window(t, R0 + 0.1, UNC - 0.1, 0.3, 0.3), size=36)
        label(c, "rotifers: tiny animals she eats", CX, TOP_LABEL_Y + 20, window(t, BRK - 0.6, R1 + 0.35, 0.3, 0.2), size=36)

    tl.add(s_rain, R0 - 0.2, R1 + 0.35, transition="cut")      # a fade put awake Teddy over the tun

    # ================================================================== P4. the cycle: dry, she waits; rain, she wakes
    C0 = q["end"].start
    WAITS, WAKES = q["end"].word("waits"), q["end"].word("wakes")

    def s_cycle(c, t, ctx):
        card(c)
        float_in(c, t, CX, 900, span=(C0 - 0.2, q["end"].end + 1.25), push=(0.95, 1.22))
        k_dry = window(t, C0 - 0.1, WAKES - 0.3, 0.3, 0.3)
        k_wet = ease(prog(t, WAKES - 0.5, WAKES + 0.3))
        tun = ease(prog(t, C0 + 0.1, WAITS + 0.3)) * (1 - ease(prog(t, WAKES - 0.2, WAKES + 1.0)))
        icon_sun(c, 270, 650, 70, 0.4 + 0.6 * k_dry)
        icon_cloud(c, 810, 650, 80, 0.4 + 0.6 * k_wet, rain=k_wet, t=t)
        for sgn in (-1, 1):                                    # arrows going round
            c.save()
            c.translate(CX, 900)
            c.scale(1, 0.62)
            a0 = (math.pi * 1.15, math.pi * 1.85) if sgn < 0 else (math.pi * 0.15, math.pi * 0.85)
            c.arc(0, 0, 330, *a0)
            c.restore()
            c.set_source_rgba(*INK[:3], 0.35)
            c.set_line_width(5)
            c.stroke()
        ted(c, CX, 1000, 1.0, t, phase=t * 1.6, tun=tun, walking=k_wet > 0.9)
        c.restore()
        c.restore()

    tl.add(s_cycle, C0 - 0.2, q["end"].end + 1.25, transition="cut")  # a fade sat a small Teddy on the big one

    # ================================================================== end card
    def s_end(c, t, ctx):
        from engine import text as tx
        t0 = q["end"].end + 0.5
        c.save()
        c.translate(0, ctx.get("lift", 170))
        paint(c, bg.parchment())
        ta = ease(prog(t, t0, t0 + 0.4))
        c.push_group()
        ted(c, CX - 30 + 30 * math.sin(t * 0.4), 720, 0.95, t, phase=t * 1.6, walking=True)
        c.pop_group_to_source()
        c.paint_with_alpha(ta)
        sub = hexc("#8a5a3a")
        tx.center(c, "Milnesium tardigradum", CX, 830, 62, INK, alpha=ta, italic=True)
        tx.center(c, "a tardigrade, or water bear", CX, 888, 38, sub, alpha=ta * 0.9, italic=True)
        tx.center(c, "lives in moss and lichen", CX, 950, 34, sub, alpha=ta * 0.9, italic=True)
        brand_plate(c, CX, 1150, ease(prog(t, t0 + 0.2, t0 + 0.7)))
        c.restore()

    tl.add(s_end, q["end"].end + 0.5, DUR + 0.1, transition="cut")  # a fade put two Teddys under the title

    # ================================================================== audio
    moods = [(0.0, "wonder"), (q["teddy"].start, "cozy"), (q["legs"].start, "playful"), (q["problem"].start, "mystery"),
             (q["curl"].start, "curious"), (q["waiting"].start, "quiet"), (q["flight"].start, "wonder"),
             (q["woke"].start, "playful"), (q["frozen"].start, "mystery"), (q["babies"].start, "playful"),
             (q["trick"].start, "curious"), (q["rain"].start, "cozy"), (q["end"].start, "finale")]
    make_audio = episode_audio(DUR, Q, SCRIPT, SFX, track, moods)

    return tl, ctx, make_audio, Q


LOOK = ["teaser", "alive", "teddy", "bear", "sand", "wall", "legs", "name", "sun", "curl", "tun", "years",
        "flight", "days", "water", "woke", "eggs", "freezer", "babies", "tough", "soft", "rain", "uncurl",
        "breakfast", "cycle", "end"]


def look_times(Q):
    q = Q
    return dict(zip(LOOK, [
        0.0, q["alive"].end + 0.2, q["teddy"].end, q["bear"].end, q["size"].end + 0.2, q["drops"].end,
        q["legs"].word("claws") + 0.3, q["name"].end, q["sun"].end, q["curl"].word("ball"), q["tun"].end,
        q["years"].end, q["flight"].end, q["days"].end, q["earth"].end + 0.3, q["woke"].word("eggs") - 0.3,
        q["woke"].end - 0.1, q["frozen"].end, q["babies"].end - 0.1, q["trick"].end, q["soft"].end,
        q["rain"].word("uncurls") - 0.4, q["rain"].word("uncurls") + 0.9, q["rain"].end, q["end"].end,
        q["end"].end + 3.0]))


def key_times(Q):
    return list(look_times(Q).values())


def main():
    """`python -m episodes.<pkg>.episode stills|look|render|captions|check` — same as `python -m engine.ep <cmd> <ep>`."""
    from engine.ep import episode_main
    episode_main(__file__)


if __name__ == "__main__":
    main()
