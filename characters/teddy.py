"""TEDDY — a tardigrade (*Milnesium tardigradum*, female), also called a water bear. Drawn like the real animal
(owner, e009: "still not looking like the water bear", with a reference of the classic look): a chunky, fleshy,
peach-pink body made of thick rounded rolls with deep creases between them; a big rounded dome of a head; a short
round tube of a mouth pointing forward, its opening ringed by a lip with six little plates inside (Milnesium's six
peribuccal lamellae); two tiny dark eye-spots; eight chunky stub legs (three pairs under the body, the fourth pair at
the back end pointing backwards), each foot with long, thin, curved claws. She walks slowly with a rolling,
bear-like gait. Calm, patient, unhurried: she waits things out.

draw(c, st, x, y, s, ...) — side view facing right, (x, y) = ground under her belly. About 300 x 150 local units.
pose: phase (walk / idle cycle; walking=True swings the legs, rolls the body and ripples the rolls), tun (0 = awake
      .. 1 = fully dried: head and legs pulled in, a short wrinkled barrel resting on the ground; values in between
      are the curling / uncurling), blink, look (pupil offset), breathe (idle swell, -1..1), alpha.
draw_eggs(c, st, x, y, s, t, n=6, hatch=0.0) — Milnesium lays smooth round eggs inside the skin she has just shed:
      a see-through empty skin holding the eggs; hatch (0..1) wiggles a baby in the last egg.
to_world(x, y, s, lx, ly) — world point of a body-local point (MOUTH, EYE, BACK) with tun = 0.
Real style: eye-spots without a catchlight.
"""
import math

import cairo

from engine.core import TAU, Palette, ellipse, hexc, lerp, mix

NAME = "Teddy"
SPECIES = "tardigrade (water bear)"
BODY = Palette("#ecb9a0", "#f9ddcd", "#c98a72", "#7a4434")
BODY_FAR = Palette("#c99079", "#dfb6a2", "#a86e58", "#6c3c2e")
DRY = Palette("#c49a7c", "#dcc0a6", "#9e7558", "#5e3e2c")        # the tun: drier, browner
CLAW = hexc("#5a3426")
CLAW_BASE = hexc("#e8c8b4")
LIP = Palette("#f3c8b4", "#fde6da", "#d09a86", "#7a4434")
MOUTH_IN = hexc("#a35a62")
LAMELLA = hexc("#e7a3ae")

# the rolls, rear -> front: (cx, cy, rx, ry); the last one is the head
SEGS = ((-110, -70, 40, 40), (-68, -77, 46, 50), (-22, -80, 48, 54), (24, -80, 48, 54), (68, -78, 46, 51),
        (110, -84, 44, 47))
TUN = ((-62, -44, 26, 36), (-38, -45, 30, 42), (-12, -46, 32, 44), (14, -46, 32, 44), (38, -45, 30, 42),
       (58, -44, 24, 34))
MOUTH = (160, -78)
EYE = (115, -107)
BACK = (-20, -134)

# legs hang from these rolls (index into SEGS): legs I-III, then IV at the rear
LEG_SEGS = (4, 3, 2)


def to_world(x, y, s, lx, ly):
    return x + lx * s, y + ly * s


def _pal_mix(a, b, t):
    return Palette(mix(a.base, b.base, t), mix(a.light, b.light, t), mix(a.dark, b.dark, t), mix(a.line, b.line, t))


def _segs(tun, breathe, roll, phase, walking):
    out = []
    for i, (a, b) in enumerate(zip(SEGS, TUN)):
        cx, cy, rx, ry = (lerp(p, q, tun) for p, q in zip(a, b))
        rip = (1.6 * math.sin(phase * 2.0 - i * 0.9) if walking else 0.0) * (1 - tun)
        sw = 1 + 0.02 * breathe * (1 if i < len(SEGS) - 1 else 0.4)
        out.append((cx, cy + roll + rip, rx * sw, ry * sw))
    return out


def _leg(c, st, pal, top, ang, ln, w, claws_a=1.0, back=False):
    """A chunky stub leg from `top` at angle ang (0 = straight down) with a padded foot and long curved claws."""
    if ln < 2:
        return
    dx, dy = math.sin(ang), math.cos(ang)
    px, py = -dy, dx
    tip = (top[0] + dx * ln, top[1] + dy * ln)
    w0, w1 = w, w * 0.74

    def path(cc):
        cc.move_to(top[0] + px * w0, top[1] + py * w0)
        cc.curve_to(top[0] + px * w0 * 1.08 + dx * ln * 0.45, top[1] + py * w0 * 1.08 + dy * ln * 0.45,
                    tip[0] + px * w1 * 1.05, tip[1] + py * w1 * 1.05 - dy * 4, tip[0] + px * w1, tip[1] + py * w1)
        cc.curve_to(tip[0] + px * w1 + dx * w1 * 1.2, tip[1] + py * w1 + dy * w1 * 1.2,
                    tip[0] - px * w1 + dx * w1 * 1.2, tip[1] - py * w1 + dy * w1 * 1.2,
                    tip[0] - px * w1, tip[1] - py * w1)
        cc.curve_to(tip[0] - px * w1 * 1.05, tip[1] - py * w1 * 1.05 - dy * 4,
                    top[0] - px * w0 * 1.08 + dx * ln * 0.45, top[1] - py * w0 * 1.08 + dy * ln * 0.45,
                    top[0] - px * w0, top[1] - py * w0)
        cc.close_path()
    st.part(c, path, pal, top[0], top[1] + ln / 2, max(w, ln / 2), seed=901)
    # a soft crease around the ankle
    ax, ay = top[0] + dx * ln * 0.72, top[1] + dy * ln * 0.72
    c.move_to(ax + px * w1 * 0.9, ay + py * w1 * 0.9)
    c.curve_to(ax + px * w1 * 0.3 + dx * 4, ay + py * w1 * 0.3 + dy * 4, ax - px * w1 * 0.3 + dx * 4,
               ay - py * w1 * 0.3 + dy * 4, ax - px * w1 * 0.9, ay - py * w1 * 0.9)
    c.set_source_rgba(*pal.dark[:3], 0.45)
    c.set_line_width(2.0)
    c.stroke()
    if claws_a <= 0.02:
        return
    # long thin claws fanning out from the foot, curling down at the tips
    fx, fy = tip[0] + dx * w1 * 0.9, tip[1] + dy * w1 * 0.9
    fwd = -1 if back else 1
    for k, (sx, L) in enumerate(((-0.9, 12.0), (-0.2, 16.0), (0.45, 17.0), (1.0, 14.0))):
        pts = []
        for i in range(7):
            q = i / 6
            ax_ = fx + fwd * (sx * 7 * q + 0.95 * L * q) * 0.75 + fwd * sx * 3
            ay_ = fy - 2 + L * 0.55 * math.sin(q * 1.9) * 0.55 + 2.5 * q
            pts.append((ax_, ay_))
        st.line(c, pts[:3], 3.0, CLAW_BASE, 0.9 * claws_a)
        st.line(c, pts, 2.1, CLAW, 0.92 * claws_a)


def draw(c, st, x, y, s, phase=0.0, walking=False, tun=0.0, blink=False, happy=0.0, look=(0.0, 0.0),
         breathe=None, alpha=1.0):
    real = st.realistic
    tun = max(0.0, min(1.0, tun))
    awake = 1.0 - tun
    if breathe is None:
        breathe = math.sin(phase * 1.3) * awake
    roll = -(2.0 * abs(math.sin(phase * 2.0)) if walking else 0.0) * awake
    pal = _pal_mix(BODY, DRY, tun)
    far = _pal_mix(BODY_FAR, DRY, tun)
    sg = _segs(tun, breathe, roll, phase, walking)
    head = sg[-1]

    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    st.shadow(c, lerp(6, 0, tun), 2, lerp(150, 84, tun), 13, 0.24)

    # mouth tube (shrinks into the head in the tun)
    mt = awake ** 3
    hx, hy, hrx, hry = head
    my = hy + 6

    def tube(cc):
        ellipse(cc, hx + hrx * 0.7 + 10 * mt, my, 14 + 8 * mt, 15 * max(0.3, mt), 0.0)

    def body_shape(cc):
        for (cx, cy, rx, ry) in sg:
            ellipse(cc, cx, cy, rx, ry, 0.0)
        if mt > 0.05:
            tube(cc)

    # ---- legs in their own layer; the part inside the body is erased
    ln = 30 * (awake ** 1.3)
    claws_a = max(0.0, 1 - tun * 1.8)
    swing = (lambda k: 0.34 * math.sin(phase * 2.0 + k * 2.1)) if walking else (lambda k: 0.05 * math.sin(phase + k))
    c.push_group()
    for k, i in enumerate(LEG_SEGS):                               # far side, set well back so all eight legs can be counted (e009 judge pass 1)
        cx, cy, rx, ry = sg[i]
        _leg(c, st, far, (cx - 22, cy + ry * 0.55), -swing(k + 1.5) + 0.06, ln + 12 * awake, 17, claws_a)
    cx, cy, rx, ry = sg[0]
    _leg(c, st, far, (cx + 22, cy + ry * 0.35), -0.6 - swing(4.5) * 0.3, ln + 8 * awake, 15, claws_a, back=True)
    for k, i in enumerate(LEG_SEGS):                               # near side
        cx, cy, rx, ry = sg[i]
        _leg(c, st, pal, (cx + 2, cy + ry * 0.68), swing(k), ln + 10 * awake, 19, claws_a)
    cx, cy, rx, ry = sg[0]
    _leg(c, st, pal, (cx - 2, cy + ry * 0.6), -0.95 + swing(3) * 0.3, ln + 10 * awake, 17, claws_a, back=True)
    c.save()
    c.new_path()
    body_shape(c)
    c.set_fill_rule(cairo.FILL_RULE_WINDING)
    c.set_operator(cairo.OPERATOR_DEST_OUT)
    c.set_source_rgba(0, 0, 0, 1)
    c.fill()
    c.restore()
    legs = c.pop_group()

    # ---- the body: one silhouette around all the rolls, then the creases and the shading inside
    paths = [lambda cc, g=g: ellipse(cc, g[0], g[1], g[2], g[3], 0.0) for g in sg]
    if mt > 0.05:
        paths.append(tube)
    st.silhouette(c, paths, pal, 0, -60, 130, seed=900)
    c.set_source(legs)
    c.paint()

    ink = st.ink if st.name == "illustrated" else pal.line
    c.save()
    c.new_path()
    body_shape(c)
    c.set_fill_rule(cairo.FILL_RULE_WINDING)
    c.clip()
    c.new_path()
    for (cx, cy, rx, ry) in sg:                                     # each roll: light on top, shade below
        g = cairo.RadialGradient(cx + rx * 0.1, cy - ry * 0.5, 2, cx + rx * 0.1, cy - ry * 0.5, rx * 0.7)
        g.add_color_stop_rgba(0, 1, 1, 1, 0.22 * (1 - 0.5 * tun))
        g.add_color_stop_rgba(1, 1, 1, 1, 0)
        ellipse(c, cx + rx * 0.1, cy - ry * 0.5, rx * 0.7, ry * 0.4, 0.0)
        c.set_source(g)
        c.fill()
        ellipse(c, cx, cy + ry * 0.7, rx * 0.9, ry * 0.35, 0.0)
        c.set_source_rgba(*pal.dark[:3], 0.2)
        c.fill()
    for i in range(1, len(sg)):                                      # creases: the front roll overlaps the one behind
        cx, cy, rx, ry = sg[i]
        for t0, t1 in ((0.58, 0.8), (1.2, 1.42)):
            arc = [(cx + rx * math.cos(t), cy + ry * math.sin(t))
                   for t in [math.pi * (t0 + (t1 - t0) * q / 6) for q in range(7)]]
            st.line(c, [(px - 5, py) for px, py in arc], 9.0, pal.dark, 0.2)       # soft shadow behind the roll
            st.line(c, arc, 2.2, ink, lerp(0.6, 0.7, tun))
        arc = [(cx + rx * math.cos(t), cy + ry * math.sin(t))
               for t in [math.pi * (0.8 + 0.4 * q / 6) for q in range(7)]]
        st.line(c, arc, 1.6, ink, lerp(0.18, 0.5, tun))
    if tun > 0.25:                                                   # dry crinkles
        for k in range(10):
            u = (k * 0.618) % 1.0
            v = ((k * 0.414 + 0.2) % 1.0) * 1.4 - 0.7
            px_, py_ = lerp(-80, 60, u), -44 + v * 36
            st.line(c, [(px_ - 7, py_ - 1), (px_ - 2, py_ + 1.5), (px_ + 3, py_ + 1.5), (px_ + 7, py_ - 1)], 1.4,
                    ink, 0.35 * (tun - 0.25) / 0.75)
    c.restore()

    # ---- face: mouth opening (lip, dark ring, six little plates) and eye-spots; fade as the head pulls in
    face_a = max(0.0, 1 - tun * 1.6)
    if face_a > 0:
        c.push_group()
        ox, oy = hx + hrx * 0.7 + 10 * mt + (14 + 8 * mt) * 0.92, my
        st.part(c, lambda cc: ellipse(cc, ox, oy, 8.5, 14.0, 0.0), LIP, ox, oy, 14, seed=907)
        ellipse(c, ox + 1, oy, 5.8, 10.0, 0.0)
        c.set_source_rgba(*MOUTH_IN[:3], 1)
        c.fill()
        for k in range(6):                                           # the six peribuccal plates
            a = k * TAU / 6 + 0.3
            ellipse(c, ox + 1 + 2.6 * math.cos(a), oy + 5.0 * math.sin(a), 1.6, 3.0, a)
            c.set_source_rgba(*LAMELLA[:3], 0.95)
            c.fill()
        c.arc(ox + 1, oy, 1.6, 0, TAU)
        c.set_source_rgba(0.35, 0.12, 0.14, 1)
        c.fill()
        ex, ey = hx + hrx * 0.12, hy - hry * 0.5
        if real:
            c.arc(ex, ey, 3.2, 0, TAU)
            c.set_source_rgba(0.15, 0.08, 0.05, 1)
            c.fill()
        else:
            st.eye(c, ex, ey, 4.6, 0.1 if (blink or tun > 0.45) else 1.0, look)
        c.pop_group_to_source()
        c.paint_with_alpha(face_a)

    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def draw_eggs(c, st, x, y, s, t, n=6, hatch=0.0, alpha=1.0):
    """Smooth round eggs inside a shed, see-through skin (an empty Teddy-shaped sleeve with empty leg stubs)."""
    real = st.realistic
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.push_group()
    skin = Palette("#f6ebdc", "#fffaf2", "#ddc6aa", "#a8886a")
    st.shadow(c, 0, 2, 104, 10, 0.16)
    for k, lx in enumerate((62, 18, -26)):                                    # empty leg stubs
        st.line(c, [(lx, -14), (lx + 3, 2)], 11, skin.dark, 0.5)
    st.line(c, [(-92, -30), (-108, -14)], 10, skin.dark, 0.5)
    rolls = [(-78, -36, 30, 30), (-42, -42, 34, 36), (-6, -44, 36, 38), (32, -44, 36, 38), (68, -42, 34, 35),
             (100, -44, 30, 32)]
    st.silhouette(c, [lambda cc, r=r: ellipse(cc, *r, 0.0) for r in rolls], skin, 0, -40, 100, seed=910, alpha=0.8)
    for (rx_, ry_, a_, b_) in rolls[1:]:                                       # faint creases of the empty skin
        st.line(c, [(rx_ + a_ * math.cos(t), ry_ + b_ * math.sin(t)) for t in
                    [math.pi * (0.62 + 0.76 * q / 8) for q in range(9)]], 1.4, skin.line, 0.35)
    eggs = []
    for k in range(n):
        u = (k + 0.5) / n
        eggs.append((-70 + u * 164, -42 + 9 * math.sin(k * 2.3)))
    for k, (ex, ey) in enumerate(eggs):
        wob = (0.06 * math.sin(t * 9 + k)) if (k == n - 1 and hatch > 0) else 0.0
        st.part(c, lambda cc, ex=ex, ey=ey, wob=wob: ellipse(cc, ex, ey, 14, 13, wob),
                Palette("#f8efdc", "#fffdf4", "#dccaa6", "#9c8460"), ex, ey, 14, seed=911 + k)
        if real:
            c.arc(ex - 2, ey + 1, 6, 0, TAU)                                   # the embryo inside
            c.set_source_rgba(0.85, 0.7, 0.55, 0.5)
            c.fill()
        else:
            st.shine(c, ex - 5, ey - 5, 4.5, 3, 0, 0.6)
        if k == n - 1 and hatch > 0:
            draw(c, st, ex + 2, ey + 9, 0.1, phase=t * 3, walking=hatch > 0.6, alpha=min(1.0, hatch * 1.5))
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()
