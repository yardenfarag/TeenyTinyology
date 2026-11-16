"""PEANUT — the ant. Glossy black-brown with warm highlights, big curious eyes; busy and brave.

draw(c, st, x, y, s, ...) — side view facing right, (x, y) = feet line centre.
pose: ang, phase (walk cycle), walking, head_dip (radians), carry (None | 'seed' | 'crumb'),
      gcol (0 black .. 1 berry-red gaster), blink, happy, wiggle (antenna phase), look (eye offset),
      jaw (0 shut .. 1 jaws wide open, e.g. before she clamps onto a grass tip; mandible_local = grip point),
      xray_head / xray_belly (callables(c) in local coords, seen through the head / the gaster), xray_alpha,
      shadow (False when she is on a grass blade: a ground shadow needs ground)
draw_brain(c, st, t, guest) — for xray_head: brain, the smaller nerve knot under it and the food pipe between
      them; `guest` is drawn last at WILLOW_SPOT's neighbourhood (a fluke sits right beside that lower knot).
BELLY_SPOTS — places for cysts inside the gaster (for xray_belly).
Real style: correct worker-ant anatomy (elbowed antennae, three body parts, petiole node), no face.
In e007 she is a wood ant (genus Formica); dark Formica species such as F. fusca look like her.
"""
import math

from engine.core import TAU, Palette, ellipse, hexc, lerp, mix, rot_pt

NAME = "Peanut"
SPECIES = "ant"
SHELL = Palette("#2a1d16", "#7a5a48", "#0a0604", "#000000")
AMBER = Palette("#d98a1f", "#ffd889", "#7a3c04")
RED = Palette("#d3122c", "#ff9e9e", "#5a000f")
LEG = Palette("#1a110c", "#5a4436", "#050302")

GASTER = (-95, -58, 68, 48, -0.12)
PETIOLE = (-30, -54, 11, 13, 0.0)
THORAX = (18, -62, 44, 21, -0.22)
HEAD = (86, -80, 31, 27, 0.15)
NECK = (62, -70)
MANDIBLE = (128, -62)
LEGS = [((40, -54), 98, 30, 0), ((20, -50), 30, 34, 1), ((0, -52), -58, 36, 0)]
BRAIN = (79, -93)          # brain (above the food pipe), in head coords before head_dip
SOG = (83, -76)            # the lower nerve knot (suboesophageal ganglion)
WILLOW_SPOT = (95, -73)    # just in front of it: where the fluke sits
BELLY_SPOTS = [(-122, -64), (-98, -44), (-74, -66), (-104, -82), (-64, -44), (-136, -42), (-84, -24), (-52, -70)]
BRAIN_PAL = Palette("#e9b7c6", "#fbe0e8", "#b97a90", "#7a4a5c")


def gaster_pal(g):
    if g <= 0.5:
        a, b, t = SHELL, AMBER, g * 2
    else:
        a, b, t = AMBER, RED, (g - 0.5) * 2
    return Palette(mix(a.base, b.base, t), mix(a.light, b.light, t), mix(a.dark, b.dark, t))


def to_world(x, y, s, ang, lx, ly):
    px, py = rot_pt(lx * s, ly * s, ang)
    return x + px, y + py


def mandible_local(dip):
    mx, my = rot_pt(MANDIBLE[0] - NECK[0], MANDIBLE[1] - NECK[1], dip)
    return NECK[0] + mx, NECK[1] + my


def _legs(c, st, phase, far, walking):
    pal = Palette("#4a3a30", "#7a6050", "#2a1d16") if far else LEG
    for hip, fb, ku, grp in LEGS:
        g = grp if not far else 1 - grp
        ph = phase + g * math.pi
        fx, fy = (fb + 15 * math.sin(ph), -11 * max(0.0, math.cos(ph))) if walking else (fb, 0.0)
        if far:
            hip = (hip[0] + 6, hip[1] - 4)
            fx += 12
            fy -= 3
        hx, hy = hip
        kx, ky = hx + (fx - hx) * 0.45, min(hy, fy) - ku * (0.45 if far else 1.0)   # far knees stay under the back
        st.limb(c, [(hx, hy), (kx, ky), (fx, fy), (fx + (14 if fx >= hx else -14), fy + 1)], 7 if not far else 6, pal)


def draw_brain(c, st, t=0.0, guest=None):
    """Inside the head (for xray_head): the food pipe running back from the mouth, the brain above it and the
    smaller nerve knot below it. guest: callable(c) drawn last (Willow, beside the lower knot)."""
    pipe = [(112, -68), (98, -80), (84, -84), (66, -78)]
    st.line(c, pipe, 5.0, hexc("#d9a27a"), 0.9)
    st.line(c, pipe, 2.4, hexc("#f4d2b0"), 0.9)
    pulse = 1 + 0.03 * math.sin(t * 3)

    def knot(cx, cy, rx, ry, rot, seed):       # drawn tiny and shown enlarged: keep the ink line fine
        path = lambda cc: ellipse(cc, cx, cy, rx, ry, rot)
        if st.name == "illustrated":
            st.fill_only(c, path, BRAIN_PAL, cx, cy, rx, seed=seed)
            st.ink_path(c, path, seed, 0.8, w=0.9, amt=0.4)
        else:
            st.part(c, path, BRAIN_PAL, cx, cy, rx, seed=seed)

    knot(BRAIN[0], BRAIN[1], 13.5 * pulse, 9.5 * pulse, -0.15, 111)
    c.move_to(BRAIN[0], BRAIN[1] - 8)                     # the groove between the two halves
    c.curve_to(BRAIN[0] - 2, BRAIN[1] - 3, BRAIN[0] + 2, BRAIN[1] + 2, BRAIN[0], BRAIN[1] + 8)
    c.set_source_rgba(*BRAIN_PAL.line[:3], 0.5)
    c.set_line_width(1.0)
    c.stroke()
    knot(SOG[0], SOG[1], 8.5, 5.5, 0.1, 112)
    if guest:
        guest(c)


def _solid(c, cx, cy, rx, ry, rot, col):
    """Opaque underpaint for a body part: the watercolor wash on its own is see-through (e007 judge pass 1)."""
    ellipse(c, cx, cy, rx, ry, rot)
    c.set_source_rgba(col[0], col[1], col[2], 1.0)
    c.fill()


def _see_through(c, cx, cy, rx, ry, rot, fn, alpha):
    c.save()
    ellipse(c, cx, cy, rx, ry, rot)
    c.clip()
    c.push_group()
    c.set_source_rgba(*hexc("#fbe6cf"))
    c.paint()
    fn(c)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()
    ellipse(c, cx, cy, rx, ry, rot)
    c.set_source_rgba(*SHELL.light[:3], 0.55 * alpha)
    c.set_line_width(1.6)
    c.stroke()


def draw(c, st, x, y, s, ang=0.0, phase=0.0, walking=True, head_dip=0.0, carry=None, gcol=0.0,
         blink=False, happy=0.0, wiggle=0.0, look=(0.0, 0.0), alpha=1.0, jaw=0.0,
         xray_head=None, xray_belly=None, xray_alpha=0.0, shadow=True):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    real = st.realistic
    if shadow:                        # only when she stands on the ground (on a grass blade there is no ground)
        st.shadow(c, -10, 4, 170, 14, 0.2)
    _legs(c, st, phase, True, walking)
    wig = math.sin(wiggle) * 6
    gx, gy, grx, gry, grot = GASTER
    _solid(c, gx, gy, grx, gry, grot, gaster_pal(gcol).base)
    st.ellipse(c, gx, gy, grx, gry, grot, gaster_pal(gcol), seed=101)
    if real:
        c.save()
        c.translate(gx, gy)
        c.rotate(grot)
        c.scale(grx, gry)
        for u in (-0.35, 0.05, 0.42):
            v = math.sqrt(1 - u * u)
            c.move_to(u, -v)
            c.curve_to(u - 0.2, -0.45, u - 0.2, 0.45, u, v)
        c.restore()
        c.set_source_rgba(0, 0, 0, 0.35)
        c.set_line_width(1.6)
        c.stroke()
        for k in range(10):  # fine hairs
            hx = gx - 60 + k * 12
            st.line(c, [(hx, gy - gry + 4), (hx - 5, gy - gry - 4)], 1.2, hexc("#c8a888"), 0.6)
    if xray_belly and xray_alpha > 0:
        _see_through(c, gx, gy, grx * 0.86, gry * 0.82, grot, xray_belly, xray_alpha)
    st.shine(c, gx - 18, gy - 26, 24, 9, -0.35, (0.3 + 0.3 * gcol) * (1 - 0.6 * xray_alpha * bool(xray_belly)))
    _solid(c, *PETIOLE, SHELL.base)
    st.ellipse(c, *PETIOLE, SHELL, seed=102)
    if real:
        st.ellipse(c, PETIOLE[0], PETIOLE[1] - 12, 7, 9, 0.0, SHELL, seed=103)  # petiole node
    _solid(c, *THORAX, SHELL.base)
    st.ellipse(c, *THORAX, SHELL, seed=104)
    _legs(c, st, phase, False, walking)
    c.save()
    c.translate(*NECK)
    c.rotate(head_dip)
    c.translate(-NECK[0], -NECK[1])
    if real:
        st.line(c, [(94, -100), (100, -150), (146, -140 + wig)], 3.0, hexc("#3b3b3b"))
    else:
        st.line(c, [(94, -100), (100, -150), (140, -150 + wig)], 3.4, hexc("#3b2a20"))
        c.arc(142, -150 + wig, 5, 0, TAU)
        c.set_source_rgba(*SHELL.base)
        c.fill()
    hs = 1.0 if real else 1.18
    _solid(c, HEAD[0] + (0 if real else 4), HEAD[1] - (0 if real else 4), HEAD[2] * hs, HEAD[3] * hs, HEAD[4], SHELL.base)
    st.ellipse(c, HEAD[0] + (0 if real else 4), HEAD[1] - (0 if real else 4), HEAD[2] * hs, HEAD[3] * hs, HEAD[4], SHELL, seed=105)
    seeing = bool(xray_head) and xray_alpha > 0
    if seeing:
        _see_through(c, HEAD[0] + (0 if real else 4), HEAD[1] - (0 if real else 4), HEAD[2] * hs * 0.86,
                     HEAD[3] * hs * 0.84, HEAD[4], xray_head, xray_alpha)
    st.shine(c, HEAD[0] - 6, HEAD[1] - 16, 12, 5, -0.1, 0.25 * (1 - 0.7 * xray_alpha * seeing))
    if seeing:   # the eye slides forward out of the window as it opens, so the brain is not hidden behind it
        st.eye(c, 98 + 13 * xray_alpha, -88 - 1 * xray_alpha, (7.5 if not real else 9) * (1 - 0.25 * xray_alpha),
               0.1 if blink else 1.0, look)
    else:
        st.eye(c, 98, -88, 7.5 if not real else 9, 0.1 if blink else 1.0, look)
        st.blush(c, 104, -66, 6, 0.55)
    if not real and jaw < 0.3 and not seeing:
        st.smile(c, 116, -70, 9, hexc("#f2d0c0"), 1 + happy)
    for rot, col in ((-0.30 * jaw, "#3a2c24"), (0.45 * jaw, "#1c1c1c")):   # far jaw lifts, near jaw drops
        if rot == 0 and col != "#1c1c1c":
            continue
        c.save()
        c.translate(110, -66)
        c.rotate(rot)
        c.translate(-110, 66)
        c.move_to(110, -70)
        c.curve_to(120, -72, 128, -66, 130, -58)
        c.curve_to(122, -60, 116, -60, 109, -62)
        c.close_path()
        c.set_source_rgba(*hexc(col))
        c.fill()
        c.restore()
    if real:
        st.line(c, [(100, -98), (112, -152), (162, -128 - wig)], 3.6, hexc("#111111"))
    else:
        st.line(c, [(100, -98), (114, -150), (158, -140 - wig)], 4.0, hexc("#1a110c"))
        c.arc(160, -140 - wig, 6, 0, TAU)
        c.set_source_rgba(*SHELL.base)
        c.fill()
    if carry:
        col = hexc("#6b4423") if carry == "seed" else hexc("#e8c48a")
        c.arc(MANDIBLE[0] + 4, MANDIBLE[1] + 4, 12, 0, TAU)
        c.set_source_rgba(*col)
        c.fill()
        st.shine(c, MANDIBLE[0], MANDIBLE[1], 4, 3, 0, 0.5)
    c.restore()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()
