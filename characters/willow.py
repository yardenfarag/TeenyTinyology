"""WILLOW — the lancet liver fluke, *Dicrocoelium dendriticum* ("she": flukes are both male and female, like Roly).
A flat, see-through, blush-peach flatworm shaped like a willow leaf: pointed at both ends, widest behind the
middle, a small sucker at the front tip and a second one a little way behind it. Calm, patient, quietly in charge.

draw(c, st, x, y, s, ang, grown, ...)   seen flat; ang = direction the head points (-pi/2 = head up, the pose in
                                        which her face reads upright). grown 0 = the young fluke that sits in the
                                        ant's head (short, plump) .. 1 = adult in the liver (long lancet, coiled
                                        egg tube showing through the back half, like the veins of a leaf)
draw_cyst(c, st, x, y, r, t)            a sister curled up asleep in her cyst (in the ant's belly)
draw_cercaria(c, st, x, y, s, t, ang)   the tailed swimming stage that leaves the snail
draw_slime_ball(c, st, x, y, r, t, n)   a glistening ball of snail slime with young flukes inside
draw_egg(c, st, x, y, s, ang)           a dark brown egg with its little lid
head_tip(x, y, s, ang, grown)           world point of the front tip
Real style: no face; oral + ventral sucker, forked gut, two testes, ovary, yolk glands and the dark uterus.
"""
import math

import cairo

from engine.core import TAU, Palette, ellipse, hexc, lerp, rng, rot_pt, smooth_path

NAME = "Willow"
SPECIES = "lancet liver fluke"
SKIN = Palette("#f7d2c2", "#fff2ea", "#de9f8c", "#9a5a4c")
INNER = hexc("#b0605a")      # egg tube / gut showing through
UTERUS = hexc("#6a3a22")     # the adult's egg-filled tube: dark brown
SUCKER = hexc("#c9806e")
SLIME = Palette("#dfeecd", "#f8fff0", "#a9c890", "#6f9460")
EGG = Palette("#7a4a26", "#b98a52", "#4a2a12", "#2e1808")
FACE = hexc("#7a3e36")


def size(grown):
    """(length, half-width) in local units."""
    return lerp(74, 168, grown), lerp(19, 23, grown)


def _spine(L, phase, sway, n=36):
    pts = []
    for k in range(n + 1):
        u = k / n                       # 0 = tail .. 1 = head
        y = sway * L * 0.05 * math.sin(u * TAU * 0.85 - phase) * (0.35 + 0.65 * (1 - u))
        pts.append(((u - 0.5) * L, y))
    return pts


def _half(u, hw, grown):
    """Half-width along the body: lancet, widest behind the middle; the young one is a plump teardrop."""
    peak = lerp(0.46, 0.40, grown)
    a = math.log(0.5) / math.log(peak)
    return hw * max(0.0, math.sin(math.pi * u ** a)) ** lerp(0.62, 0.8, grown)


def _frame(sp, u):
    """Point and tangent angle on the spine at u."""
    n = len(sp) - 1
    f = u * n
    i = min(int(f), n - 1)
    (x0, y0), (x1, y1) = sp[i], sp[i + 1]
    return lerp(x0, x1, f - i), lerp(y0, y1, f - i), math.atan2(y1 - y0, x1 - x0)


def _outline(sp, hw, grown):
    n = len(sp) - 1
    up, dn = [], []
    for k in range(n + 1):
        u = k / n
        x, y, a = _frame(sp, min(u, 0.999))
        w = _half(u, hw, grown)
        up.append((x - math.sin(a) * w, y + math.cos(a) * w))
        dn.append((x + math.sin(a) * w, y - math.cos(a) * w))
    return up + dn[::-1][1:-1]


def head_tip(x, y, s, ang=-math.pi / 2, grown=0.0):
    L, _ = size(grown)
    px, py = rot_pt(L / 2 * s, 0, ang)
    return x + px, y + py


def draw(c, st, x, y, s, ang=-math.pi / 2, grown=0.0, phase=0.0, sway=1.0, blink=False, happy=0.0,
         look=(0.0, 0.0), face=True, alpha=1.0):
    L, hw = size(grown)
    sp = _spine(L, phase, sway)
    pts = _outline(sp, hw, grown)
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()

    def body(cc):
        smooth_path(cc, pts, closed=True)

    if st.name == "illustrated":          # she is tiny and drawn enlarged: keep the ink line fine
        st.fill_only(c, body, SKIN, 0, 0, L / 2, seed=310)
        body(c)                               # a plain line: the wobbly ink reads as beads when enlarged
        c.set_source_rgba(*st.ink[:3], 0.85)
        c.set_line_width(1.5)
        c.stroke()
    else:
        st.part(c, body, SKIN, 0, 0, L / 2, seed=310)
    c.save()
    body(c)
    c.clip()
    real = st.realistic
    if real:
        _organs(c, st, sp, hw, grown)
    else:
        # the gut (young) / coiled egg tube (adult) shows through the back half, like the midrib and veins of a leaf
        mid = [_frame(sp, u)[:2] for u in (0.10, 0.2, 0.3, 0.4, 0.5, 0.56)]
        inner = tuple(lerp(a_, b_, grown) for a_, b_ in zip(INNER, UTERUS))   # eggs darken the adult's tube
        st.line(c, mid, 2.2, inner, 0.30 + 0.25 * grown)
        if grown > 0.3:
            k = (grown - 0.3) / 0.7
            for i in range(9):
                u = 0.12 + i * 0.05
                px, py, a = _frame(sp, u)
                w = _half(u, hw, grown) * 0.62
                for sd in (1, -1):
                    st.line(c, [(px, py), (px + math.cos(a) * 5 - math.sin(a) * w * sd,
                                           py + math.sin(a) * 5 + math.cos(a) * w * sd)], 1.8, inner, 0.5 * k)
        gx, gy, ga = _frame(sp, 0.6)       # soft sheen down the front half
        ellipse(c, gx + 14, gy - hw * 0.25, L * 0.16, hw * 0.22, ga)
        c.set_source_rgba(1, 1, 1, 0.35)
        c.fill()
    c.restore()
    # face frame: "up" = toward the head tip, so the face is upright when she is posed head-up
    fu = lerp(0.70, 0.80, grown)
    fx, fy, fa = _frame(sp, fu)
    c.save()
    c.translate(fx, fy)
    c.rotate(fa + math.pi / 2)
    fw = _half(fu, hw, grown)
    tip = (1 - fu) * L
    # oral sucker at the very front
    c.arc(0, -tip + 7, 4.2 if not real else 5.0, 0, TAU)
    c.set_source_rgba(*SUCKER[:3], 0.75)
    c.set_line_width(2.0)
    c.stroke()
    if real:
        c.arc(0, lerp(10, 16, grown), 6.0, 0, TAU)      # ventral sucker, close behind
        c.stroke()
    elif face and st.faces:
        e = fw * 0.46
        r = lerp(5.4, 6.2, grown)
        st.eye(c, -e, -2, r, 0.1 if blink else 1.0, look)
        st.eye(c, e, -2, r, 0.1 if blink else 1.0, look)
        st.blush(c, -e - 2, 8, 4.4, 0.5)
        st.blush(c, e + 2, 8, 4.4, 0.5)
        st.smile(c, 0, 8, 9, FACE, 1 + happy)
    elif face:
        st.eye(c, -fw * 0.4, -2, 4.0, 0.1 if blink else 1.0)
        st.eye(c, fw * 0.4, -2, 4.0, 0.1 if blink else 1.0)
    c.restore()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def _organs(c, st, sp, hw, grown):
    """Anatomy for the real style (clipped to the body)."""
    line = SKIN.line
    # forked gut: two simple blind tubes down the sides
    for sd in (1, -1):
        gut = []
        for u in (0.84, 0.76, 0.6, 0.45, 0.3, 0.2):
            px, py, a = _frame(sp, u)
            w = _half(u, hw, grown) * (0.15 if u > 0.8 else 0.5)
            gut.append((px - math.sin(a) * w * sd, py + math.cos(a) * w * sd))
        st.line(c, gut, 1.6, line, 0.45)
    if grown < 0.5:
        return
    for u, r in ((0.66, 0.36), (0.58, 0.36)):            # two lobed testes, one behind the other
        px, py, a = _frame(sp, u)
        ellipse(c, px, py, hw * r, hw * r * 0.8, a)
        c.set_source_rgba(*hexc("#e9d2c2")[:3], 0.9)
        c.fill_preserve()
        c.set_source_rgba(*line[:3], 0.5)
        c.set_line_width(1.0)
        c.stroke()
    px, py, a = _frame(sp, 0.52)                          # ovary
    c.arc(px, py, hw * 0.2, 0, TAU)
    c.set_source_rgba(*hexc("#c98a7a")[:3], 0.9)
    c.fill()
    rr = rng(31)
    for sd in (1, -1):                                    # yolk glands: clusters at mid-body, near the edges
        for _ in range(16):
            u = rr.uniform(0.40, 0.56)
            px, py, a = _frame(sp, u)
            w = _half(u, hw, grown) * rr.uniform(0.62, 0.86)
            c.arc(px - math.sin(a) * w * sd, py + math.cos(a) * w * sd, 1.5, 0, TAU)
            c.set_source_rgba(*hexc("#a8742e")[:3], 0.8)
            c.fill()
    coil = []                                             # uterus: dark coils filling the back
    for k in range(60):
        u = 0.46 - k * 0.0068
        px, py, a = _frame(sp, max(u, 0.02))
        w = _half(u, hw, grown) * 0.66 * math.sin(k * 1.25)
        coil.append((px - math.sin(a) * w, py + math.cos(a) * w))
    st.line(c, coil, 1.9, hexc("#4a2a1a"), 0.75)


def draw_cyst(c, st, x, y, r, t=0.0, alpha=1.0, blink=True):
    """A young fluke curled up inside her clear, thick-walled cyst."""
    c.save()
    c.translate(x, y)
    c.push_group()
    ellipse(c, 0, 0, r, r * 0.92, 0.2)
    c.set_source_rgba(*hexc("#fff6ea")[:3], 0.85)
    c.fill_preserve()
    c.set_source_rgba(*SKIN.line[:3], 0.55)
    c.set_line_width(max(1.6, r * 0.10))
    c.stroke()
    wob = 0.08 * math.sin(t * 1.4)
    pts = []
    for k in range(18):                                   # a C-curl
        a = -2.3 + wob + k / 17 * 4.2
        pts.append((math.cos(a) * r * 0.42, math.sin(a) * r * 0.40))
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    for col, w, a in ((SKIN.line, 0.50, 0.5), (SKIN.base, 0.40, 1.0)):
        c.move_to(*pts[0])
        for p in pts[1:]:
            c.line_to(*p)
        c.set_source_rgba(col[0], col[1], col[2], a)
        c.set_line_width(r * w)
        c.stroke()
    if st.faces and r >= 14:
        hx, hy = pts[0]
        st.eye(c, hx + r * 0.04, hy + r * 0.10, r * 0.11, 0.1 if blink else 1.0)
    ellipse(c, -r * 0.35, -r * 0.5, r * 0.3, r * 0.12, -0.5)
    c.set_source_rgba(1, 1, 1, 0.6)
    c.fill()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def draw_cercaria(c, st, x, y, s, t=0.0, ang=0.0, alpha=1.0, face=False):
    """The tailed stage: a small oval body and a long whipping tail (head toward +x before rotation)."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    tail = [(-8 - k * 2.0, 3.2 * math.sin(k * 0.55 - t * 9) * (k / 16)) for k in range(17)]
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(len(tail) - 1):
        c.move_to(*tail[i])
        c.line_to(*tail[i + 1])
        c.set_source_rgba(*SKIN.dark[:3], 0.9)
        c.set_line_width(max(0.7, 2.6 * (1 - i / 17)))
        c.stroke()
    ellipse(c, 0, 0, 9, 5.4)
    c.set_source_rgba(*SKIN.base)
    c.fill_preserve()
    c.set_source_rgba(*SKIN.line[:3], 0.7)
    c.set_line_width(1.0)
    c.stroke()
    if face and st.faces:
        st.eye(c, 3.5, -1.2, 1.5, 1.0)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def draw_slime_ball(c, st, x, y, r, t=0.0, n=14, alpha=1.0, seed=0):
    """A glistening, wobbly ball of snail slime packed with young flukes."""
    c.save()
    c.translate(x, y)
    c.push_group()
    wob = [(1 + 0.05 * math.sin(t * 2.2 + k * 1.7 + seed)) for k in range(10)]

    def blob(cc):
        smooth_path(cc, [(math.cos(k / 10 * TAU) * r * wob[k], math.sin(k / 10 * TAU) * r * 0.94 * wob[k])
                         for k in range(10)], closed=True)

    blob(c)
    g = cairo.RadialGradient(-r * 0.3, -r * 0.35, 0, 0, 0, r * 1.1)
    g.add_color_stop_rgba(0, *SLIME.light[:3], 0.92)
    g.add_color_stop_rgba(0.7, *SLIME.base[:3], 0.82)
    g.add_color_stop_rgba(1, *SLIME.dark[:3], 0.85)
    c.set_source(g)
    c.fill()
    c.save()
    blob(c)
    c.clip()
    rr = rng(seed + 5)
    for k in range(n):
        a = rr.uniform(0, TAU)
        d = r * 0.72 * math.sqrt(rr.random())
        draw_cercaria(c, st, math.cos(a) * d, math.sin(a) * d, max(0.35, r / 62), t + k, rr.uniform(0, TAU), 0.9)
    c.restore()
    if st.name == "illustrated":
        st.ink_path(c, blob, seed + 9, 0.75, w=max(1.8, r * 0.05), amt=max(1.0, r * 0.03))
    else:
        blob(c)
        c.set_source_rgba(*SLIME.line[:3], 0.45)
        c.set_line_width(max(1.2, r * 0.04))
        c.stroke()
    ellipse(c, -r * 0.34, -r * 0.42, r * 0.30, r * 0.13, -0.5)
    c.set_source_rgba(1, 1, 1, 0.8)
    c.fill()
    c.arc(r * 0.38, r * 0.34, r * 0.07, 0, TAU)
    c.set_source_rgba(1, 1, 1, 0.55)
    c.fill()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def draw_egg(c, st, x, y, s, ang=0.0, alpha=1.0):
    """A small, thick-shelled, dark brown egg with a lid at one end."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    st.ellipse(c, 0, 0, 11, 7.2, 0.0, EGG, seed=320, alpha=alpha)
    c.move_to(7.2, -5.2)
    c.curve_to(5.6, -2, 5.6, 2, 7.2, 5.2)
    c.set_source_rgba(*EGG.line[:3], 0.7 * alpha)
    c.set_line_width(1.0)
    c.stroke()
    ellipse(c, -3, -3, 4, 1.6, -0.2)
    c.set_source_rgba(1, 1, 1, 0.35 * alpha)
    c.fill()
    c.restore()
