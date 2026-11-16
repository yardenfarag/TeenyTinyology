"""BUTTON — the land snail (a white heath snail, the kind lancet flukes grow up in). Chalk-white, button-round shell
with dark cocoa bands that follow the coil, oat-grey body, eyes on the tips of the two long upper tentacles and
two short feelers below. Slow, mild, never in a hurry.

draw(c, st, x, y, s, ...) — side view facing right (we see her right side), (x, y) = middle of the foot on the ground.
pose: phase (crawl ripple + tentacle sway), tent (0 pulled in .. 1 tentacles out), pore (0 shut .. 1 breathing
      hole open), out (callable(c) in local coords: something squeezing out of the hole — draw it at PORE; the
      hole's front lip is drawn over it so it reads as coming OUT of the hole), blink, happy, look, ang
pore_world(x, y, s, ang) — world point of the breathing hole (where the slime balls come out)
The hole is on her side, under the shell's edge and well behind the head: keep anything that comes out of it away
from her face, or it reads as coming from the mouth (owner, e007 cast review).
Anatomy kept in every style: the shell coils clockwise seen from this side (a right-handed shell), the opening
faces down at the front, and the breathing hole sits on the mantle collar at the shell's lip, on the right side.
Real style: small eye dots on the tentacle tips, no smile or blush, skin texture lines.
"""
import math

import cairo

from engine.core import TAU, Palette, ellipse, hexc, lerp, rot_pt, smooth_path

NAME = "Button"
SPECIES = "land snail"
BODY = Palette("#c6b09a", "#eee0ce", "#987f66", "#5e4a3a")
SHELL = Palette("#f7f0e2", "#ffffff", "#d8c8ac", "#8f7a5c")
BAND = hexc("#5e3d2a")
COLLAR = Palette("#e3d3bf", "#f8eee0", "#b6a188", "#6a5644")
FACE = hexc("#5a3a2a")

SC = (-38, -127)        # shell centre
SR = 112                # shell radius at the lip
TH_END = 0.35           # angle of the lip (rad; 0 = front, positive = down)
COIL = 0.095            # per-radian shrink of the spiral (one turn back = 0.55 x)


def _sp(th, k=1.0):
    r = SR * k * math.exp(-COIL * (TH_END - th))
    return SC[0] + r * math.cos(th), SC[1] + r * math.sin(th)


def _shell_path(cc):
    n = 48
    cc.move_to(*_sp(TH_END - TAU))
    for i in range(1, n + 1):
        cc.line_to(*_sp(TH_END - TAU + TAU * i / n))
    cc.close_path()


PORE = (lerp(_sp(TH_END - TAU)[0], _sp(TH_END)[0], 0.40) + 2, lerp(_sp(TH_END - TAU)[1], _sp(TH_END)[1], 0.40) + 10)


def pore_world(x, y, s, ang=0.0):
    px, py = rot_pt(PORE[0] * s, PORE[1] * s, ang)
    return x + px, y + py


def _foot(cc, phase):
    r = [2.5 * math.sin(phase + k * 1.3) for k in range(4)]
    smooth_path(cc, [(-186, -5), (-140, -30 + r[0]), (-80, -52), (0, -66), (60, -84), (96, -110), (124, -118),
                     (150, -104), (160, -78), (152, -50), (134, -30), (124, -9), (60, -1 + r[1] * 0.4),
                     (-40, -1 + r[2] * 0.4), (-140, -1 + r[3] * 0.4)], closed=True)


def _tentacle(c, st, base, ang, length, w, sway, eye_r, blink, look, real):
    if length < 3:
        return
    bx, by = base
    mid = (bx + math.cos(ang + sway * 0.5) * length * 0.55, by + math.sin(ang + sway * 0.5) * length * 0.55)
    tip = (bx + math.cos(ang + sway) * length, by + math.sin(ang + sway) * length)
    st.limb(c, [base, mid, tip], w, BODY)
    if eye_r:
        st.ellipse(c, tip[0], tip[1], eye_r * 1.25, eye_r * 1.25, 0.0, BODY, seed=611)
        if real:
            c.arc(tip[0] + 1, tip[1] - 1, eye_r * 0.42, 0, TAU)
            c.set_source_rgba(0.08, 0.05, 0.04, 1)
            c.fill()
        else:
            st.eye(c, tip[0] + 2, tip[1], eye_r, 0.1 if blink else 1.0, look)
    else:
        c.arc(tip[0], tip[1], w * 0.62, 0, TAU)
        c.set_source_rgba(*BODY.base)
        c.fill()


def draw(c, st, x, y, s, ang=0.0, phase=0.0, tent=1.0, pore=0.0, blink=False, happy=0.0, look=(0.0, 0.0),
         alpha=1.0, out=None):
    real = st.realistic
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    st.shadow(c, -20, 4, 200, 16, 0.2)
    sway = 0.10 * math.sin(phase * 1.3)
    # far tentacles
    _tentacle(c, st, (118, -112), -1.25, 62 * tent, 8, sway + 0.05, 9.5, blink, look, real)
    _tentacle(c, st, (150, -64), 0.75, 13 * tent, 6, -sway, 0, blink, look, real)
    # body: foot + the neck rising into the shell, as one shape
    st.silhouette(c, [lambda cc: _foot(cc, phase), lambda cc: ellipse(cc, 10, -84, 62, 40, -0.25)],
                  BODY, 0, -50, 170, seed=600)
    if real:                                      # skin: fine net of grooves
        c.save()
        _foot(c, phase)
        c.clip()
        for k in range(26):
            px = -170 + k * 13
            st.line(c, [(px, -6), (px + 10, -40), (px + 26, -70)], 1.0, BODY.line, 0.22)
        c.restore()
    else:
        ellipse(c, -40, -22, 96, 9, 0.02)         # soft light along the foot
        c.set_source_rgba(1, 1, 1, 0.20)
        c.fill()
    # shell
    st.part(c, _shell_path, SHELL, SC[0] - 10, SC[1] - 10, SR, seed=601)
    c.save()
    _shell_path(c)
    c.clip()
    for k, w, a, turns in ((0.80, 10.0, 0.92, 1.9), (0.64, 3.2, 0.7, 1.0)):   # bands follow the coil, fading inward
        n = 120
        for i in range(n):
            u0, u1 = i / n, (i + 1) / n
            th0, th1 = TH_END - turns * TAU * (1 - u0), TH_END - turns * TAU * (1 - u1) + (0.05 if i < n - 1 else 0.0)
            c.move_to(*_sp(th0, k))
            c.line_to(*_sp(th1, k))
            c.set_source_rgba(*BAND[:3], a * min(1.0, 0.15 + u0 * 1.6))
            c.set_line_width(w * math.exp(-COIL * turns * TAU * (1 - u0)))
            c.set_line_cap(cairo.LINE_CAP_BUTT)
            c.stroke()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    sut = [_sp(TH_END - 3.2 * TAU + 2.2 * TAU * i / 140) for i in range(141)]   # the suture between the turns
    if st.name == "illustrated":
        st.line(c, sut, 2.6, st.ink, 0.8)
    else:
        st.line(c, sut, 2.2, SHELL.line, 0.7)
    ellipse(c, SC[0] - 34, SC[1] - 52, 40, 16, -0.5)
    c.set_source_rgba(1, 1, 1, 0.45)
    c.fill()
    if real:                                      # growth lines across the last turn
        for i in range(22):
            th = TH_END - i * 0.26
            st.line(c, [_sp(th, 0.60), _sp(th - 0.05, 1.0)], 1.0, SHELL.line, 0.25)
    c.restore()
    # mantle collar at the lip, with the breathing hole
    a0, a1 = _sp(TH_END - TAU), _sp(TH_END)
    cx_, cy_ = (a0[0] + a1[0]) / 2 + 2, (a0[1] + a1[1]) / 2 + 9
    st.ellipse(c, cx_, cy_, math.dist(a0, a1) / 2 + 5, 14, math.atan2(a1[1] - a0[1], a1[0] - a0[0]),
               COLLAR, seed=602)
    pr = lerp(1.6, 9.5, pore)
    ellipse(c, PORE[0], PORE[1], pr, pr * lerp(0.5, 0.92, pore), 0.3)
    c.set_source_rgba(*hexc("#4a3428")[:3], 0.9)
    c.fill()
    if out:
        out(c)
    if pore > 0.2:                                # the hole's rim, over whatever is squeezing out of it
        for col, w, a in ((COLLAR.line, 5.5, 0.55), (COLLAR.light, 3.2, 1.0)):
            c.new_sub_path()
            c.arc(PORE[0], PORE[1], pr + 1.5, math.pi * 0.95, math.pi * 2.05)
            c.set_source_rgba(col[0], col[1], col[2], a)
            c.set_line_width(w)
            c.stroke()
    # near tentacles and face
    _tentacle(c, st, (154, -70), 0.55, 15 * tent, 7, sway, 0, blink, look, real)
    _tentacle(c, st, (132, -114), -1.0, 68 * tent, 9, sway, 11, blink, look, real)
    st.blush(c, 126, -70, 8, 0.5)
    st.smile(c, 141, -62, 13, FACE, 1 + happy)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()
