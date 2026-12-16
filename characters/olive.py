"""OLIVE — the brown-throated three-toed sloth (Bradypus variegatus, female). Round shaggy body with long coarse
grey-brown hair washed with green, a small round head with a pale cream face, a dark stripe out from each eye, a dark
nose, a mouth whose corners always look like a smile, very long arms, and three long curved claws on every hand and
foot. Unhurried, gentle, permanently pleased.

draw(c, st, x, y, s, ...) — clinging to a trunk: the trunk stands at local x = TRUNK_X, to her left, (x, y) = middle of
      her body, head up. ang = pi/2 turns the same pose into hanging under a branch (the branch is then above her, at
      y + TRUNK_X rotated), head to the right; the face stays upright.
      part "far" (limbs that go behind the trunk), "near" (everything else) or "all". Draw far, then the trunk, then near.
pose: climb (phase of the hand-over-hand climb), reach (0..1 size of the strides), turn (-1 looks at the trunk .. 1 looks
      out at us, right), tilt (head tilt), green (0..1 algae), eyes (0 shut .. 1 open; half shut is normal), happy,
      look, breathe, sway (fur), sit (0..1 legs tucked low: on the ground, hugging the trunk), alpha
head_world / to_world — world points. FUR_SPOT = a good patch of fur (local) for a lens.
"""
import math

import cairo

from engine.core import TAU, Palette, ellipse, hexc, lerp, mix, rng, rot_pt, smooth_path

NAME = "Olive"
SPECIES = "three-toed sloth"
FUR = Palette("#9a8a72", "#c2b397", "#6d5f4a", "#3b3226")
FUR_FAR = Palette("#7f725d", "#a09178", "#574c3a", "#2f281d")
FACE = Palette("#ecdcc0", "#fdf4e0", "#cdb692", "#6a5840")
MASK = hexc("#4b3829")
NOSE = hexc("#33261e")
CLAW = Palette("#e8dcc0", "#fffaea", "#bba982", "#5e5038")
ALGAE = [hexc("#7f9a4a"), hexc("#97ad58"), hexc("#67853c")]
TRUNK_X = -150
HEAD = (26, -232)
FUR_SPOT = (66, -10)


def to_world(x, y, s, p, ang=0.0):
    dx, dy = rot_pt(p[0] * s, p[1] * s, ang)
    return x + dx, y + dy


def head_world(x, y, s, ang=0.0, p=(0.0, 0.0)):
    hx, hy = rot_pt(HEAD[0], HEAD[1], ang)
    return x + (hx + p[0]) * s, y + (hy + p[1]) * s


def _body(cc, br=0.0):
    b = 4 * br
    smooth_path(cc, [(-18, -206), (56, -196), (104, -130), (126 + b, -30), (122 + b, 80), (84, 168), (10, 198), (-56, 176),
                     (-84, 100), (-88, 0), (-74, -110), (-54, -180)], closed=True)


def _hair(c, pts, down, pal, seed, n, ln, green, sway, a=0.85, w=(2.0, 4.4)):
    """Shaggy hair over a list of root points, hanging along `down` (a unit vector in local coords)."""
    r = rng(seed)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        px, py = pts(r)
        L = ln * r.uniform(0.6, 1.15)
        side = r.uniform(-0.28, 0.28) + 0.05 * math.sin(sway + px * 0.02)
        dx, dy = down[0] - down[1] * side, down[1] + down[0] * side
        col = mix(pal.dark, pal.light, r.random() ** 1.1)
        g = green * r.random()
        if r.random() < 0.65 + 0.2 * max(0.0, green - 0.6):
            col = mix(col, r.choice(ALGAE), min(0.92, 0.95 * g + 0.75 * max(0.0, green - 0.6)))
        c.move_to(px, py)
        c.curve_to(px + dx * L * 0.4, py + dy * L * 0.4, px + dx * L * 0.8 + side * 5, py + dy * L * 0.8, px + dx * L, py + dy * L)
        c.set_source_rgba(*col[:3], a)
        c.set_line_width(r.uniform(*w))
        c.stroke()


def _limb(c, st, pts, w0, w1, pal, seed, down, green, sway, claws, claw_dir, alpha=1.0):
    """A long shaggy arm or leg and its three hooked claws."""
    n = 18
    flat = []
    for i in range(n + 1):
        u = i / n
        a, b, d = pts
        flat.append(((1 - u) ** 2 * a[0] + 2 * u * (1 - u) * b[0] + u * u * d[0],
                     (1 - u) ** 2 * a[1] + 2 * u * (1 - u) * b[1] + u * u * d[1]))
    ex, ey = flat[-1]
    for k in (-1, 0, 1):                                     # claws first, so the fur covers their roots
        c.save()
        c.translate(ex, ey + k * w1 * 0.40)
        c.scale(claw_dir, 1)

        def claw(cc):
            cc.move_to(-4, -7)
            cc.curve_to(24, -13, 52, -6, 64, 24)
            cc.curve_to(46, 8, 24, 5, -4, 8)
            cc.close_path()
        claw(c)
        c.set_source_rgba(*CLAW.base)
        c.fill()
        st.part(c, claw, CLAW, 28, 0, 26, seed=seed + 5 + k)
        c.restore()
    for grow, col in ((6, pal.line), (0, pal.base)):
        c.push_group()
        for i in range(n):
            c.move_to(*flat[i])
            c.line_to(*flat[i + 1])
            c.set_source_rgba(*col)
            c.set_line_width(lerp(w0, w1, i / n) + grow)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke()
        grp = c.pop_group()                                  # the root melts into the body: no sausage end
        g = cairo.RadialGradient(*flat[0], w0 * 0.55, *flat[0], w0 * (1.5 if grow else 1.0))
        g.add_color_stop_rgba(0, 0, 0, 0, 0)
        g.add_color_stop_rgba(1, 0, 0, 0, 1)
        c.set_source(grp)
        c.mask(g)

    def roots(r):
        i = r.randrange(0, n)
        w = lerp(w0, w1, i / n) * 0.46
        return flat[i][0] + r.uniform(-w, w), flat[i][1] + r.uniform(-w, w)
    _hair(c, roots, down, pal, seed, 150, 24, green, sway, w=(1.8, 3.6))


def draw_head(c, st, x, y, s=1.0, turn=0.6, tilt=0.0, eyes=0.75, happy=0.6, look=(0.0, 0.0), green=0.5, down=(0.0, 1.0), sway=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(tilt)
    c.scale(s, s)
    f = 17 * turn                                            # the face slides across the round head

    def skull(cc):
        ellipse(cc, 0, 0, 79, 72)
    _hair(c, lambda r: (lambda a: (math.cos(a) * 74, math.sin(a) * 66))(r.uniform(0, TAU)), down, FUR, 1901, 130, 24, green, sway,
          w=(2.4, 4.6))
    skull(c)
    c.set_source_rgba(*FUR.base)
    c.fill()
    st.part(c, skull, FUR, 0, -6, 78, seed=1902)
    c.save()
    skull(c)
    c.clip()
    _hair(c, lambda r: (r.uniform(-80, 80), r.uniform(-78, 10)), down, FUR, 1903, 170, 22, green, sway, w=(1.8, 3.4))
    c.restore()

    def face(cc):
        smooth_path(cc, [(f, -46), (f + 34, -40), (f + 56, -14), (f + 54, 22), (f + 30, 50), (f, 57), (f - 30, 50), (f - 54, 22),
                         (f - 56, -14), (f - 34, -40)], closed=True)
    c.save()
    skull(c)
    c.clip()
    face(c)
    c.set_source_rgba(*FACE.base)
    c.fill()
    st.fill_only(c, face, FACE, f, 0, 60, seed=1904)
    r = rng(1905)
    for _ in range(64):                                      # short pale hairs framing the face
        a = r.uniform(0, TAU)
        px, py = f + math.cos(a) * 52, 4 + math.sin(a) * 50
        st.line(c, [(px, py), (px + math.cos(a) * 13, py + math.sin(a) * 11 + 3)], 2.4, FACE.base)
    for m in (-1, 1):                                        # the dark stripe running out from each eye
        c.move_to(f + m * 11, -10)
        c.curve_to(f + m * 22, -25, f + m * 44, -18, f + m * 70, 14)
        c.curve_to(f + m * 60, 22, f + m * 44, 14, f + m * 30, 10)
        c.curve_to(f + m * 18, 8, f + m * 10, 2, f + m * 11, -10)
        c.close_path()
        c.set_source_rgba(*MASK[:3], 0.92)
        c.fill()
    c.restore()
    for m in (-1, 1):
        ex = f + m * 27
        if eyes > 0.15:
            ellipse(c, ex, -5, 12.5, 12.5)
            c.set_source_rgba(*hexc("#5b3d25"))
            c.fill()
            st.eye(c, ex, -5, 11, 1.0, look)
            if eyes < 0.97:                                  # heavy lids
                c.save()
                ellipse(c, ex, -5, 13.5, 14.5)
                c.clip()
                c.rectangle(ex - 20, -22, 40, 29 * (1 - eyes))
                c.set_source_rgba(*MASK)
                c.fill()
                c.restore()
        else:
            c.save()
            c.move_to(ex - 11, -5)
            c.curve_to(ex - 5, 2, ex + 5, 2, ex + 11, -5)
            c.set_source_rgba(*hexc("#f0dfc2"))
            c.set_line_width(3.2)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke()
            c.restore()
    c.move_to(f - 13, 13)                                    # nose
    c.curve_to(f - 10, 6, f + 10, 6, f + 13, 13)
    c.curve_to(f + 10, 24, f - 10, 24, f - 13, 13)
    c.close_path()
    c.set_source_rgba(*NOSE)
    c.fill()
    ellipse(c, f - 4, 12, 4, 1.8)
    c.set_source_rgba(1, 1, 1, 0.45)
    c.fill()
    c.move_to(f - 25, 28 - 3 * happy)                        # the built-in smile
    c.curve_to(f - 14, 39 + 3 * happy, f + 14, 39 + 3 * happy, f + 25, 28 - 3 * happy)
    c.set_source_rgba(*MASK)
    c.set_line_width(3.4)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.stroke()
    for m in (-1, 1):
        st.blush(c, f + m * 38, 26, 10, 0.4)
    c.restore()


def draw(c, st, x, y, s=1.0, ang=0.0, part="all", climb=0.0, reach=0.0, turn=0.7, tilt=0.0, green=0.6, eyes=0.75, happy=0.6,
         look=(0.0, 0.0), breathe=0.0, sway=0.0, sit=0.0, alpha=1.0, head=True):
    down = rot_pt(0.0, 1.0, -ang)                            # gravity, seen from her own frame
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    c.set_line_join(cairo.LINE_JOIN_ROUND)

    def slide(k, amp):
        return amp * reach * math.sin(climb + k)
    if part in ("all", "far"):
        dy = slide(math.pi, 62)
        _limb(c, st, [(-30, -150), (-96, -258 + 0.4 * dy), (TRUNK_X - 34, -262 + dy)], 62, 40, FUR_FAR, 1910, down, green, sway, 0, 1)
        dy = slide(math.pi * 0.0, 52)
        _limb(c, st, [(-40, 120), (-96, 96 + 0.4 * dy), (TRUNK_X - 34, 146 + dy + 30 * sit)], 62, 40, FUR_FAR, 1911, down, green, sway, 0, 1)
    if part in ("all", "near"):
        _hair(c, lambda r: (lambda a: (18 + math.cos(a) * 102, math.sin(a) * 190))(r.uniform(0, TAU)), down, FUR, 1912, 330, 40, green,
              sway, w=(2.6, 5.4))                            # the ragged edge, behind the body
        _body(c, breathe)
        c.set_source_rgba(*FUR.base)
        c.fill()
        st.fill_only(c, lambda cc: _body(cc, breathe), FUR, 18, 0, 190, seed=1913)
        c.save()
        _body(c, breathe)
        c.clip()
        g = cairo.LinearGradient(-90, 0, 130, 0)
        g.add_color_stop_rgba(0, *FUR.dark[:3], 0.55)
        g.add_color_stop_rgba(0.5, *FUR.dark[:3], 0.0)
        c.set_source(g)
        c.paint()
        c.restore()
        st.outline(c, lambda cc: _body(cc, breathe), FUR, 18, 0, 60, seed=1913)

        def inside(r):
            while True:
                px, py = r.uniform(-86, 124), r.uniform(-200, 180)
                if ((px - 18) / 105) ** 2 + (py / 196) ** 4 < 1:
                    return px, py
        _hair(c, inside, down, FUR, 1914, 900, 38, green, sway, w=(2.0, 4.4))
        dy = slide(math.pi, 52)
        _limb(c, st, [(34, 128), (-22, 74 + 0.4 * dy), (TRUNK_X + 34, 168 + dy + 26 * sit)], 78, 46, FUR, 1915, down, green, sway, 3, -1)
        dy = slide(0.0, 62)
        _limb(c, st, [(14, -128), (-34, -96 + 0.4 * dy), (TRUNK_X + 34, -186 + dy)], 70, 42, FUR, 1916, down, green, sway, 3, -1)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()
    if head and part in ("all", "near"):
        hx, hy = head_world(x, y, s, ang)
        draw_head(c, st, hx, hy, s, turn, tilt, eyes, happy, look, green, (0.0, 1.0), sway)
