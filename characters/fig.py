"""FIG, the flatworm ("she", really both male and female). *Ribeiroia ondatrae*.
Leaves a pond snail, burrows in beside a tadpole's growing legs (Basil), rests there, and grows up in a heron (Hazel).
Quiet, determined, in no hurry once she has settled.

Must-haves (photos in a UC Berkeley thesis, escholarship.org qt9kg5h1jx, Figs 1.4 and 1.5): a flat, see-through body,
widest near the FRONT and narrowing to the back; a big round sucker at the front and another past the middle; two dark
zigzag rows of little round grains down her sides; as a swimmer one plain tail (not forked), about as long as her body.
Colours are invented: fig pink with plum-coloured grains (the real one is almost colourless).
TRUE SIZES: the swimmer is 0.8 mm long, about 1/60 of a full-grown tadpole. IN_BASIL is her scale in draw_tadpole units.
The size of the resting stage and of the adult were not found in a source we could read: never label them.

draw(c, st, x, y, s, ang, ...)   ang = the way her head points (-pi/2 = head up: her face reads upright).
                                 tail 0..1 (1 = swimmer), grown 0..1 (1 = adult with eggs inside), phase, blink, happy
draw_cyst(c, st, x, y, r, t)     resting, curled up in her thin coat
draw_egg(c, st, x, y, s, ang)    an egg (crack 0..1 opens its lid)
draw_hatchling(c, st, x, y, s)   just hatched, hairy, looking for a snail
draw_snail(c, st, x, y, s, ...)  the ram's horn pond snail she comes from (a prop, no name)
"""
import math

from engine.core import TAU, Palette, ellipse, hexc, lerp, mix, smooth_path
from characters.lychee import _tube

NAME = "Fig"
SPECIES = "flatworm"
SKIN = Palette("#eeb4c6", "#ffe6ec", "#cf7f9c", "#7a3554")
GRAIN = hexc("#7d3560")
SUCKER = hexc("#b65f84")
COAT = Palette("#fbe9dd", "#ffffff", "#d9b3a6", "#8a5a5a")
EGG = Palette("#d9a860", "#f6dca6", "#9a6a2e", "#5e3c16")
SHELL = Palette("#8a5a36", "#c99a62", "#54321c", "#33200f")
FOOT = Palette("#8f8178", "#c9beb2", "#5c5049", "#3a302b")
IN_BASIL = 0.022                 # draw() scale inside basil.draw_tadpole = true size (swimmer with tail ~4.6 units)


def _half(u):
    """Half-width along the body; u = 0 back end .. 1 front."""
    u = min(max(u, 0.0), 1.0)
    if u >= 0.7:                                      # the round front
        return 28.5 * math.sqrt(max(0.0, 1 - ((u - 0.7) / 0.3) ** 2))
    v = u / 0.7                                       # easing down to a blunt back end
    return 28.5 * (0.5 - 0.5 * math.cos(math.pi * v ** 0.72)) ** 0.62


def _body(cc, wob=0.0):
    n = 28
    us = [0.5 - 0.5 * math.cos(math.pi * i / n) for i in range(n + 1)]
    bend = [wob * math.sin(u * 3.0) for u in us]
    up = [((u - 0.5) * 112, -_half(u) + b) for u, b in zip(us, bend)]
    dn = [((u - 0.5) * 112, _half(u) + b) for u, b in zip(us, bend)]
    smooth_path(cc, up + dn[::-1][1:-1], closed=True)


def _line_part(c, st, path, pal, cx, cy, r, seed, w):
    """Fill plus a plain ink line: the wobbly ink turns into beads on something this small and enlarged."""
    st.fill_only(c, path, pal, cx, cy, r, seed=seed)
    c.new_path()
    path(c)
    c.set_source_rgba(*pal.line[:3], 0.95)
    c.set_line_width(w)
    c.set_line_join(1)
    c.stroke()


def draw(c, st, x, y, s, ang=-math.pi / 2, tail=1.0, grown=0.0, phase=0.0, blink=False, happy=0.4, look=(0.0, 0.0),
         face=True, alpha=1.0):
    wob = 2.2 * math.sin(phase * 2)
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    if tail > 0.02:                                   # one plain tail, whipping
        L = 100 * tail
        sp = [(-40 - L * i / 8, (i / 8) ** 1.3 * 17 * math.sin(phase * 7 - i * 0.62)) for i in range(9)]
        tp = _tube(sp, [5, 8.0, 8, 7.4, 6.6, 5.6, 4.4, 3.0, 1.2], n=40)

        def tailp(cc):
            smooth_path(cc, tp, closed=True)
        _line_part(c, st, tailp, SKIN, -100, 0, 50, 1301, 1.9)

    def body(cc):
        _body(cc, wob)
    _line_part(c, st, body, SKIN, 8, 0, 56, 1300, 2.1)
    c.save()
    c.new_path()
    body(c)
    c.clip()
    for sd in (-1, 1):                                # the two zigzag rows of grains
        for i in range(19):
            u = i / 18
            px = lerp(17, -30, u)
            base = _half(px / 112 + 0.5)
            py = sd * (base * 0.70 - 5.2 * abs(((i / 3.0) % 2) - 1)) + wob * 0.8
            ellipse(c, px, py, 2.3, 2.3)
            c.set_source_rgba(*GRAIN[:3], 0.85)
            c.fill()
    ellipse(c, -13, wob * 0.8, 9.5, 9.5)              # the second sucker, past the middle
    c.set_source_rgba(*SKIN.light[:3], 0.75)
    c.fill_preserve()
    c.set_source_rgba(*SUCKER[:3], 0.75)
    c.set_line_width(2)
    c.stroke()
    if grown > 0:                                     # grown up: a cluster of her own eggs shows through
        for i in range(9):
            ellipse(c, -33 + 7.5 * math.cos(i * 2.4) * (i / 9) ** 0.5, 8 * math.sin(i * 2.4) * (i / 9) ** 0.5 + wob * 0.5,
                    2.7 * grown, 2.0 * grown, 0.9 * i)
            c.set_source_rgba(*EGG.base[:3], 0.95 * grown)
            c.fill_preserve()
            c.set_source_rgba(*EGG.line[:3], 0.7 * grown)
            c.set_line_width(0.8)
            c.stroke()
    c.restore()
    c.translate(29, wob * 0.3)                        # the face, upright when she is posed head-up
    c.rotate(math.pi / 2)
    if face and st.faces:
        ellipse(c, 0, 0, 19, 17)
        c.set_source_rgba(*SKIN.light[:3], 0.55)
        c.fill()
        for sd in (-1, 1):
            st.eye(c, sd * 8.6, -1, 5.6, 0.1 if blink else 1.0, look)
            st.blush(c, sd * 13.5, 7.5, 4.4, 0.6)
        st.smile(c, 0, 6.5, 8.5, SKIN.line, 0.9 + 0.4 * happy)
        ellipse(c, 0, -18.5, 5.4, 3.4)                # the front sucker, worn like a tiny cap
        c.set_source_rgba(*SUCKER[:3], 0.8)
        c.set_line_width(2)
        c.stroke()
    else:
        ellipse(c, 0, -8, 11, 11)
        c.set_source_rgba(*SUCKER[:3], 0.7)
        c.set_line_width(2)
        c.stroke()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def draw_cyst(c, st, x, y, r, t=0.0, blink=True, face=True, alpha=1.0):
    """Tail gone, curled up in a thin round coat."""
    c.save()
    c.translate(x, y)
    c.push_group()
    k = r / 60

    def coat(cc):
        ellipse(cc, 0, 0, r, r * 0.93, 0.15)
    _line_part(c, st, coat, COAT, 0, 0, r, 1320, max(0.5, 3.0 * k))
    ellipse(c, 0, 0, r * 0.89, r * 0.82, 0.15)
    c.set_source_rgba(*COAT.line[:3], 0.45)
    c.set_line_width(max(0.3, 1.6 * k))
    c.stroke()
    br = 1 + 0.02 * math.sin(t * 1.6)

    def curl(cc):                                     # folded over: a plump bean inside
        smooth_path(cc, [(0, -42 * k * br), (28 * k, -33 * k), (42 * k, -6 * k), (36 * k, 22 * k), (10 * k, 42 * k * br),
                         (-18 * k, 39 * k), (-38 * k, 18 * k), (-41 * k, -10 * k), (-26 * k, -34 * k)], closed=True)
    _line_part(c, st, curl, SKIN, 0, 0, 42 * k, 1321, max(0.4, 2.4 * k))
    for sd in (-1, 1):
        for i in range(11):
            ellipse(c, sd * (31 - 3.6 * (i % 3) - 0.10 * (i - 4) ** 2) * k, (-16 + 4.4 * i) * k, 2.2 * k, 2.2 * k)
            c.set_source_rgba(*GRAIN[:3], 0.8)
            c.fill()
    if face and st.faces and r >= 16:
        for sd in (-1, 1):
            st.eye(c, sd * 11 * k, -6 * k, 7 * k, 0.1 if blink else 1.0)
            st.blush(c, sd * 18 * k, 5 * k, 5 * k, 0.6)
        st.smile(c, 0, 4 * k, 10 * k, SKIN.line, 0.9)
    ellipse(c, -r * 0.42, -r * 0.58, r * 0.24, r * 0.09, -0.6)
    c.set_source_rgba(1, 1, 1, 0.75)
    c.fill()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def draw_coat_halves(c, x, y, r, k):
    """Her coat opening: two thin shells drift apart and fade, k 0 .. 1."""
    if not 0 <= k < 1:
        return
    for sd in (-1, 1):
        c.save()
        c.translate(x + sd * r * 0.9 * k, y + r * 0.25 * k * k)
        c.rotate(sd * 0.5 * k)
        a0, a1 = (math.pi / 2, math.pi * 1.5) if sd < 0 else (-math.pi / 2, math.pi / 2)
        for w, col in ((r * 0.15 + 3, COAT.line), (r * 0.15, COAT.base)):
            c.arc(0, 0, r * 0.94, a0 + 0.06, a1 - 0.06)
            c.set_source_rgba(*col[:3], 0.95 * (1 - k))
            c.set_line_width(w)
            c.set_line_cap(1)
            c.stroke()
        c.restore()


def draw_egg(c, st, x, y, s, ang=0.0, crack=0.0, alpha=1.0, part="all"):
    """crack 0 closed .. 1 the lid at the +x end has popped off and the egg is an empty shell.
    part "back" (inside wall + lid), then whoever hatches, then part "front": she slides out of the open end."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    if crack > 0.02:
        def bowl(cc):
            cc.move_to(8, -6.4)
            cc.curve_to(2, -9.4, -13, -9, -13, 0)
            cc.curve_to(-13, 9, 2, 9.4, 8, 6.4)
            cc.curve_to(5.8, 2.4, 5.8, -2.4, 8, -6.4)
            cc.close_path()
        if part != "front":
            ellipse(c, 7.4, 0, 2.8, 6.3)              # looking into the open end
            c.set_source_rgba(*mix(EGG.line, EGG.dark, 0.3)[:3], 1)
            c.fill()
        if part != "back":
            _line_part(c, st, bowl, EGG, 0, 0, 13, 1330, 1.5)
        c.save()                                      # the lid pops off and drifts away
        c.translate(9 - 8 * crack, -18 * crack)
        c.rotate(-0.9 * crack)
        c.move_to(-1, -6.4)
        c.curve_to(6, -4.6, 6, 4.6, -1, 6.4)
        c.curve_to(1.4, 2.4, 1.4, -2.4, -1, -6.4)
        if part != "front":
            c.set_source_rgba(*EGG.base)
            c.fill_preserve()
            c.set_source_rgba(*EGG.line)
            c.set_line_width(1.3)
            c.stroke()
        c.new_path()
        c.restore()
        c.pop_group_to_source()
        c.paint_with_alpha(alpha)
        c.restore()
        return
    _line_part(c, st, lambda cc: ellipse(cc, 0, 0, 13, 8.5), EGG, 0, 0, 13, 1330, 1.5)
    c.move_to(8, -6.4)                                # the little lid
    c.curve_to(6.2, -2.4, 6.2, 2.4, 8, 6.4)
    c.set_source_rgba(*EGG.line[:3], 0.7)
    c.set_line_width(1.1)
    c.stroke()
    ellipse(c, -4, -3.4, 4.6, 1.7, -0.2)
    c.set_source_rgba(1, 1, 1, 0.55)
    c.fill()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def draw_hatchling(c, st, x, y, s, ang=0.0, phase=0.0, blink=False, face=True, alpha=1.0):
    """Just out of the egg: a tiny pear covered in beating hairs, looking for a snail (head towards +x at ang 0;
    the face stays upright). About 60 * s long."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()

    def body(cc):
        cc.move_to(30, 0)
        cc.curve_to(27, -16, 4, -19, -12, -14)
        cc.curve_to(-26, -9, -30, -4, -30, 0)
        cc.curve_to(-30, 4, -26, 9, -12, 14)
        cc.curve_to(4, 19, 27, 16, 30, 0)
        cc.close_path()
    for i in range(30):                               # the hairs, beating in waves
        a = TAU * i / 30
        bx, by = math.cos(a) * 28, math.sin(a) * 15
        w = 0.5 * math.sin(phase * 14 - i * 0.9) - 0.35 * math.copysign(1, math.sin(a) or 1) * -1
        d = math.atan2(math.sin(a) * 1.6, math.cos(a)) + w
        st.line(c, [(bx, by), (bx + math.cos(d) * 9, by + math.sin(d) * 9)], 1.3, SKIN.line, 0.6)
    _line_part(c, st, body, SKIN, 2, 0, 28, 1350, 1.8)
    c.translate(9, 0)
    c.rotate(-ang)
    if face and st.faces:
        for sd in (-1, 1):
            st.eye(c, sd * 6, -2, 4.2, 0.1 if blink else 1.0)
            st.blush(c, sd * 9.5, 4, 3, 0.6)
        st.smile(c, 0, 3.4, 6.5, SKIN.line, 1.1)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def draw_snail(c, st, x, y, s, phase=0.0, blink=False, alpha=1.0):
    """A ram's horn pond snail facing right, (x, y) = under its foot: a flat coiled shell, two thin feelers, and the
    eyes at the BASE of the feelers (pond snails do not carry them on the tips)."""
    q = 4 * math.sin(phase * 1.3)
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.push_group()
    for k, dx in enumerate((84, 98)):
        st.line(c, [(dx + q, -34), (dx + 16 + q, -56 - 3 * math.sin(phase * 2 + k)), (dx + 34 + q, -70)], 4.5, FOOT.dark)

    def foot(cc):
        cc.move_to(-84, -2)
        cc.curve_to(-40, -26, 30, -30, 62, -40)
        cc.curve_to(92 + q, -54, 116 + q, -38, 112 + q, -16)
        cc.curve_to(108 + q, 0, 60, 2, -84, -2)
        cc.close_path()
    st.part(c, foot, FOOT, 30, -20, 70, seed=1340)
    st.part(c, lambda cc: ellipse(cc, 0, -72, 70, 66), SHELL, 0, -72, 70, seed=1341)
    sp = []                                           # the coil
    for i in range(90):
        a = i / 89 * TAU * 2.6 + 0.5
        r = 64 * (1 - i / 89) ** 0.9 + 3
        sp.append((math.cos(a) * r, -72 + math.sin(a) * r * 0.94))
    st.line(c, sp, 4.5, SHELL.line, 0.85)
    for i in range(16):                               # growth lines across the last turn
        a = i / 16 * TAU
        st.line(c, [(math.cos(a) * 50, -72 + math.sin(a) * 47), (math.cos(a + 0.08) * 65, -72 + math.sin(a + 0.08) * 61)],
                2, SHELL.dark, 0.5)
    st.shine(c, -22, -108, 20, 8, -0.5, 0.35)
    st.eye(c, 91 + q, -30, 5.5, 0.1 if blink else 1.0)
    if st.faces:
        st.smile(c, 101 + q, -19, 9, FOOT.line)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()
