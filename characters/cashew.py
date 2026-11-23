"""CASHEW — *Toxoplasma gondii*, a single-celled parasite ("she"). A pale lilac crescent, like a cashew nut: rounded at
the back, tapering to a pointed front end with a small cap (the real cell's conoid, the tip it pushes into a host
cell with), one round nucleus showing through behind the middle. Tiny face near the front. Curious, quiet, unhurried.

draw(c, st, x, y, s, ang=0.0, ...)   the fast-dividing stage (tachyzoite). ang = direction the pointed front faces
                                     (0 = right: the face reads upright). pose: bend (crescent curve, 0 straight ..
                                     1 strong), phase (gliding wiggle + twirl), blink, happy, look, alpha.
                                     About 120 x 46 local units at s = 1.
draw_cyst(c, st, x, y, r, t, n=28)   a tissue cyst: a round, thin-walled sac packed with many small slow crescents
                                     (bradyzoites), one of them Cashew with her face (face=True). In the brain.
draw_oocyst(c, st, x, y, r, t, sporulated=1.0)
                                     the hard-shelled stage that leaves the cat in its droppings; once ready
                                     (sporulated) it holds two little sacs of four crescents each.
draw_pair(c, st, x, y, s, t, k)      making copies: two daughters grow inside one mother (k 0..1), then part.
Real style: no face; conoid, nucleus, a few organelle dots (rhoptries at the front), plain crescent.
"""
import math

import cairo

from engine.core import TAU, Palette, ellipse, hexc, lerp, rng, rot_pt

NAME = "Cashew"
SPECIES = "Toxoplasma gondii (single-celled parasite)"
CELL = Palette("#dccbee", "#f6effc", "#ad93cc", "#6a4e8c")
NUCLEUS = Palette("#9f84c4", "#c8b4e2", "#7c62a4", "#4e3a70")
CAP = hexc("#8a6cb2")
FACE = hexc("#4e3466")
CYST_WALL = Palette("#efe4f4", "#fffaff", "#c9b4d8", "#8a6e9e")
OOCYST = Palette("#e9e2c4", "#fbf7e6", "#c8bc92", "#7e7250")

L0, W0 = 120.0, 23.0     # length, max half-width (local units)


def _spine(bend, phase, n=30):
    pts = []
    for i in range(n + 1):
        u = i / n
        x = (u - 0.5) * L0
        y = -bend * L0 * 0.30 * (1 - (2 * u - 1) ** 2) + 2.5 * math.sin(phase * 2.2 + u * 5.0) * u
        pts.append((x, y))
    return pts


def _hw(u):
    # rounded back (u=0), widest a little behind the middle, pointed front (u=1)
    return W0 * (math.sin(math.pi * min(1.0, u ** 0.82)) ** 0.62) * (1 - 0.35 * u)


def _outline(bend, phase, scale=1.0):
    sp = _spine(bend, phase)
    n = len(sp) - 1
    up, dn = [], []
    for i, (x, y) in enumerate(sp):
        a, b = sp[max(0, i - 1)], sp[min(n, i + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(tx, ty) or 1
        nx, ny = -ty / ln, tx / ln
        h = _hw(i / n) * scale
        up.append((x + nx * h, y + ny * h))
        dn.append((x - nx * h, y - ny * h))
    return sp, up + dn[::-1]


def _poly(cc, pts):
    cc.move_to(*pts[0])
    for p in pts[1:]:
        cc.line_to(*p)
    cc.close_path()


def _at(sp, u):
    f = u * (len(sp) - 1)
    i = min(int(f), len(sp) - 2)
    k = f - i
    return lerp(sp[i][0], sp[i + 1][0], k), lerp(sp[i][1], sp[i + 1][1], k)


def draw(c, st, x, y, s, ang=0.0, bend=0.55, phase=0.0, blink=False, happy=0.0, look=(0.0, 0.0), alpha=1.0,
         face=True, scale=1.0):
    if s * scale <= 1e-3 or alpha <= 0:
        return
    real = st.realistic
    c.save()
    c.translate(x, y)
    c.rotate(ang + 0.05 * math.sin(phase * 0.9))
    c.scale(s * scale, s * scale)
    c.push_group()
    sp, poly = _outline(bend, phase)
    st.part(c, lambda cc: _poly(cc, poly), CELL, 0, -10, L0 * 0.45, seed=810)
    c.save()
    _poly(c, poly)
    c.clip()
    nx, ny = _at(sp, 0.36)
    st.ellipse(c, nx, ny + 2, 13, 11, 0.2, NUCLEUS, seed=811)
    if real:
        rnd = rng(812)
        for _ in range(14):
            u = rnd.uniform(0.15, 0.85)
            px, py = _at(sp, u)
            c.arc(px + rnd.uniform(-8, 8), py + rnd.uniform(-8, 8), rnd.uniform(1.2, 2.4), 0, TAU)
            c.set_source_rgba(*NUCLEUS.dark[:3], 0.35)
            c.fill()
        for k in range(3):                                # rhoptries: club shapes toward the tip
            a0, a1 = _at(sp, 0.62 + k * 0.02), _at(sp, 0.9)
            st.line(c, [(a0[0], a0[1] - 4 + k * 4), (a1[0], a1[1])], 2.2, CAP, 0.45)
    else:
        sx_, sy_ = _at(sp, 0.42)
        ellipse(c, sx_ - 6, sy_ - 12, 26, 5, -0.15)       # soft shine along the back
        c.set_source_rgba(1, 1, 1, 0.35)
        c.fill()
    c.restore()
    tx, ty = _at(sp, 1.0)                                # the cap at the pointed front
    a0 = _at(sp, 0.96)
    cap_a = math.atan2(ty - a0[1], tx - a0[0])
    ellipse(c, tx - math.cos(cap_a) * 3, ty - math.sin(cap_a) * 3, 6, 4, cap_a)
    c.set_source_rgba(*CAP[:3], 0.9)
    c.fill()
    if face and st.faces:
        fx, fy = _at(sp, 0.70)
        st.eye(c, fx - 6, fy - 3, 5.2, 0.1 if blink else 1.0, look)
        st.eye(c, fx + 9, fy - 4, 4.6, 0.1 if blink else 1.0, look)
        st.blush(c, fx - 12, fy + 7, 4.5, 0.45)
        st.smile(c, fx + 2, fy + 6, 7, FACE, 1 + happy)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def draw_cyst(c, st, x, y, r, t=0.0, n=28, face=True, alpha=1.0, blink=False, seed=3):
    """A tissue cyst: a round sac packed with slow crescents; Cashew (bigger, with a face) near the middle."""
    if r <= 0.5 or alpha <= 0:
        return
    c.save()
    c.translate(x, y)
    c.push_group()
    wob = 1 + 0.015 * math.sin(t * 1.2)
    st.part(c, lambda cc: ellipse(cc, 0, 0, r * wob, r * 0.96 / wob, 0.2), CYST_WALL, 0, 0, r, seed=820 + seed)
    c.save()
    ellipse(c, 0, 0, r * 0.9, r * 0.86, 0.2)
    c.clip()
    rnd = rng(seed)
    k = 0
    tries = 0
    pts = []
    while k < n and tries < 600:                         # scatter crescents without much overlap
        tries += 1
        px, py = rnd.uniform(-r, r) * 0.78, rnd.uniform(-r, r) * 0.74
        if px * px + py * py > (r * 0.76) ** 2 or (face and px * px + py * py < (r * 0.34) ** 2):
            continue
        if any((px - qx) ** 2 + (py - qy) ** 2 < (r * 0.2) ** 2 for qx, qy in pts):
            continue
        pts.append((px, py))
        k += 1
        a = rnd.uniform(0, TAU) + 0.1 * math.sin(t * 0.8 + k)
        draw(c, st, px, py, r / 640, ang=a, bend=0.6, phase=t + k, face=False, alpha=0.95)
    c.restore()
    if face:
        draw(c, st, 0, r * 0.04, r / 260, ang=0.0, bend=0.5, phase=t, blink=blink, happy=0.4)
    ellipse(c, -r * 0.4, -r * 0.55, r * 0.28, r * 0.1, -0.5)
    c.set_source_rgba(1, 1, 1, 0.55)
    c.fill()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def draw_oocyst(c, st, x, y, r, t=0.0, sporulated=1.0, ang=0.2, alpha=1.0):
    """The hard-shelled stage from cat droppings. sporulated 0 = one round blob .. 1 = two sacs of four crescents."""
    if r <= 0.5 or alpha <= 0:
        return
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.push_group()
    st.part(c, lambda cc: ellipse(cc, 0, 0, r, r * 0.82), OOCYST, 0, 0, r, seed=830)
    ellipse(c, 0, 0, r * 0.84, r * 0.68)                 # the double wall
    c.set_source_rgba(*OOCYST.line[:3], 0.35)
    c.set_line_width(max(1.2, r * 0.04))
    c.stroke()
    if sporulated < 1.0:
        st.ellipse(c, 0, 0, r * 0.5, r * 0.46, 0.0, CELL, seed=831, alpha=1 - sporulated)
    if sporulated > 0:
        for j, sx in enumerate((-r * 0.36, r * 0.36)):
            st.ellipse(c, sx, 0, r * 0.38, r * 0.52, 0.3 * (1 if j else -1), CYST_WALL, seed=832 + j,
                       alpha=sporulated)
            for k in range(4):
                a = 0.5 * math.pi + (k - 1.5) * 0.4 + 0.05 * math.sin(t + k)
                draw(c, st, sx + (k - 1.5) * r * 0.1, (k % 2 - 0.5) * r * 0.16, r / 330, ang=a, bend=0.6,
                     phase=t + k, face=False, alpha=sporulated)
    ellipse(c, -r * 0.35, -r * 0.45, r * 0.3, r * 0.1, -0.4)
    c.set_source_rgba(1, 1, 1, 0.6)
    c.fill()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def draw_pair(c, st, x, y, s, t=0.0, k=0.0, ang=0.0, alpha=1.0):
    """Making copies (endodyogeny): two daughters form inside the mother (k 0..0.6), then part as two Cashews (..1)."""
    if k < 0.6:
        g = k / 0.6
        draw(c, st, x, y, s, ang=ang, phase=t, alpha=alpha, face=False, scale=1.0 + 0.15 * g)
        for side in (-1, 1):
            dx, dy = rot_pt(0, side * 9 * s, ang)
            draw(c, st, x + dx, y + dy, s, ang=ang, phase=t, alpha=alpha * g, face=False, scale=0.55 + 0.25 * g)
    else:
        g = (k - 0.6) / 0.4
        for side in (-1, 1):
            dx, dy = rot_pt(side * 10 * s * g, side * (9 + 46 * g) * s, ang)
            draw(c, st, x + dx, y + dy, s, ang=ang + side * 0.25 * g, phase=t + side, alpha=alpha,
                 scale=0.8 + 0.2 * g, happy=0.5)
