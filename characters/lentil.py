"""LENTIL: the castor bean tick (Ixodes ricinus, female), followed as a young tick (a nymph, 1.3 to 1.5 mm long). Small,
flat, lentil-brown, with a dark shield on her front half. Patient, quiet, always holding on to something.

Must-haves, from photographs of Ixodes ricinus:
  1. one flat teardrop body, no separate head and no waist: narrow in front, broad and round behind;
  2. a dark, shiny shield on the front part of the back only; behind it the skin is paler and can stretch;
  3. eight legs (nymph and adult; only the larva has six), all joined to the FRONT half of the body, from below;
  4. every leg bends at a raised knee and ends in a thin foot with two claws and a pad; the legs are dark and glossy;
  5. long mouthparts pointing straight forward: a barbed beak between two club-shaped feelers (palps). No antennae;
  6. waiting: the six back legs hold the stem, the front pair is lifted, spread and slowly waving;
  7. the smell and heat sensor is a tiny pit on the last part of each FRONT leg (`sensor` lights it up, foot_world finds it);
  8. full of blood she becomes a big grey bean, while the shield, mouthparts and legs stay the size they were;
  9. walking: legs 1 and 3 of one side step together with 2 and 4 of the other; feet on the ground stay where they are.
Real ones of this species have no eyes: the face on the shield is ours.

draw(c, st, x, y, s, ...)       from above, head toward -y, (x, y) = middle of the unfed body
    ang (0 = heading up), dist (distance walked, in local units: feet stay planted if she moves dist * s), moving (0..1),
    quest (0..1 front legs lifted and spread), wave (phase of that waving), reach (-1..1: front legs stretched to one side),
    grip (None or half the width of a stem: the six back feet hold its edges; hold 0..1 eases into it), splay (0..1: all legs thrown wide, in the air),
    sensor (0..1 glow), fed (0..1), kind "nymph" | "adult", blink, happy, look, face, alpha
draw_side(c, st, x, y, s, ...)  side view, feeding: (x, y) = where the mouthparts enter the skin; body leans back at `tilt`;
    fed, rise / out (lifted off the skin: the whole beak shows), legs (phase of small kicks), blink, happy
foot_world(x, y, s, ang, m, ...) the sensor on the front leg of side m (-1 left, 1 right); BODY_LEN, STRIDE
"""
import math

import cairo

from engine.core import TAU, Palette, clamp, ease, ellipse, hexc, lerp, mix, rot_pt, shade, smooth_path

NAME = "Lentil"
SPECIES = "tick"
BODY = Palette("#c98a4e", "#eec08a", "#8f5a2c", "#4a2a14")
FULL = Palette("#8b8678", "#c2bdae", "#5c584c", "#2f2b24")      # stretched skin, full of blood
ADULT = Palette("#b5512c", "#dd8258", "#7a3018", "#42170a")
SHIELD = Palette("#53301d", "#8a5a3c", "#331b0f", "#1f0f08")
SHIELD_A = Palette("#3b2620", "#6b4a3e", "#231410", "#140a07")
LEG = Palette("#6e4226", "#a8734c", "#472813", "#25130a")
LEG_A = Palette("#4a2c20", "#7d5443", "#2c1810", "#170b07")
BODY_LEN = 208
DUTY = 0.62
AMP = 24                          # half of a step, in local units
STRIDE = 2 * AMP / DUTY           # distance walked in one full leg cycle

#          hip            knee bulge   resting foot (right side; mirrored for the left)
LEGS = [((36, -62), 30, (84, -150)),
        ((47, -44), 24, (130, -100)),
        ((51, -22), 16, (146, 14)),
        ((47, -2), 24, (106, 92))]
QUEST = (108, -190)               # where a raised front foot is held


def _frame(x, y, s, ang, p):
    dx, dy = rot_pt(p[0] * s, p[1] * s, ang)
    return x + dx, y + dy


def _step(dist, k):
    """Foot offset along the body (forward = positive) and its lift, for a leg with phase k."""
    u = (dist / STRIDE + k) % 1.0
    if u < DUTY:
        return lerp(AMP, -AMP, u / DUTY), 0.0
    v = (u - DUTY) / (1 - DUTY)
    return lerp(-AMP, AMP, ease(v)), math.sin(math.pi * v)


def _feet(dist, moving, quest, wave, reach, grip, splay, hold=1.0, fed=0.0):
    """The eight feet, {(side, pair): (x, y, lift)}."""
    out = {}
    for m in (-1, 1):
        for i, (_, _, (fx, fy)) in enumerate(LEGS):
            k = 0.5 * ((i + (m > 0)) % 2)                    # alternating tetrapods
            d, up = _step(dist, k)
            if fed > 0:                                      # the swollen body pushes the legs out and forward: all eight stay in view
                gx, gy_ = [(100, -166), (152, -134), (190, -74), (206, 4)][i]
                fx, fy = lerp(fx, gx, ease(fed)), lerp(fy, gy_, ease(fed))
            x, y = m * (fx - 8 * up * moving), fy - d * moving
            if grip is not None and i > 0:                   # feet on the two edges of a stem
                gy = (0, -58, 34, 126)[i]
                x, y = lerp(x, m * (grip - 3), hold), lerp(y, gy - d * moving, hold)
            if i == 0 and grip is not None:
                x, y = lerp(x, m * (grip + 2), hold * (1 - quest)), lerp(y, -146 - d * moving, hold * (1 - quest))
            if i == 0 and quest > 0:
                w = 13 * math.sin(wave + (0.9 if m > 0 else 0))
                qx = m * QUEST[0] + w * 0.7 + 34 * reach
                qy = QUEST[1] + 11 * math.sin(wave * 0.8 + m) - 10 * abs(reach)
                x, y = lerp(x, qx, quest), lerp(y, qy, quest)
                up = max(up * moving, quest)
            if splay > 0:
                sx, sy = [(112, -176), (164, -92), (166, 22), (126, 112)][i]
                q = 7 * math.sin(wave * 3 + i * 1.7 + m)
                x, y = lerp(x, m * sx + q, splay), lerp(y, sy + q, splay)
            out[(m, i)] = (x, y, up)
    return out


def _leg(c, hip, foot, bulge, m, pal, w=15.0, lift=0.0, alpha=1.0, claws=True, knee=None, hold=1.0):
    """One jointed leg: thigh, raised knee, shin, thin foot with claws. Bends away from the body's middle line."""
    hx, hy = hip
    fx, fy = foot
    dx, dy = fx - hx, fy - hy
    d = math.hypot(dx, dy) or 1
    nx, ny = -dy / d, dx / d
    if nx * m < 0 or (abs(nx) < 0.25 and ny > 0):            # knee to the outside, or (for sideways legs) forward
        nx, ny = -nx, -ny
    b = bulge * clamp(1.45 - d / 210, 0.25, 1.0) + 6 * lift
    free = (hx + dx * 0.40 + nx * b, hy + dy * 0.40 + ny * b)
    shin = (hx + dx * 0.76 + nx * b * 0.62, hy + dy * 0.76 + ny * b * 0.62)
    if knee is not None:                                     # holding a stem: the knee sticks out, the foot comes back in
        s2 = (lerp(knee[0], fx, 0.62) + m * 5, lerp(knee[1], fy, 0.56))
        shin = (lerp(shin[0], s2[0], hold), lerp(shin[1], s2[1], hold))
        knee = (lerp(free[0], knee[0], hold), lerp(free[1], knee[1], hold))
        nx, ny = lerp(nx, m * 0.8, hold), lerp(ny, -0.6, hold)
    else:
        knee = free
    pts = [(hx, hy), knee, shin, (fx, fy)]
    ws = [w * 1.05, w, w * 0.74, w * 0.42]
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for grow, col in ((5.0, pal.line), (0.0, pal.base)):
        for i in range(3):
            _taper(c, pts[i], pts[i + 1], ws[i] + grow, ws[i + 1] + grow)
            c.set_source_rgba(*col[:3], alpha)
            c.fill()
    for i in range(3):                                       # a line of light along each part
        a, q = pts[i], pts[i + 1]
        ln = math.hypot(q[0] - a[0], q[1] - a[1]) or 1
        ox, oy = nx * ws[i] * 0.16 - 1, ny * ws[i] * 0.16 - 1.5
        c.move_to(lerp(a[0], q[0], 0.18) + ox, lerp(a[1], q[1], 0.18) + oy)
        c.line_to(lerp(a[0], q[0], 0.78) + ox, lerp(a[1], q[1], 0.78) + oy)
        c.set_source_rgba(*pal.light[:3], 0.75 * alpha)
        c.set_line_width(max(1.6, ws[i] * 0.22))
        c.stroke()
    for i in (1, 2):                                         # pale joints
        c.arc(*pts[i], ws[i] * 0.30, 0, TAU)
        c.set_source_rgba(*pal.light[:3], 0.55 * alpha)
        c.fill()
    for q in (0.35, 0.7):                                    # short stiff hairs
        for j in (1, 2):
            px, py = lerp(pts[j][0], pts[j + 1][0], q), lerp(pts[j][1], pts[j + 1][1], q)
            c.move_to(px, py)
            c.line_to(px + nx * 11 + dx / d * 5, py + ny * 11 + dy / d * 5)
            c.set_source_rgba(*pal.line[:3], 0.7 * alpha)
            c.set_line_width(1.6)
            c.stroke()
    if claws:
        a = math.atan2(fy - shin[1], fx - shin[0])
        for q in (-0.55, 0.55):
            c.move_to(fx, fy)
            c.curve_to(fx + 5 * math.cos(a), fy + 5 * math.sin(a), fx + 9 * math.cos(a + q * 0.8), fy + 9 * math.sin(a + q * 0.8),
                       fx + 10 * math.cos(a + q * 1.9), fy + 10 * math.sin(a + q * 1.9))
            c.set_source_rgba(*pal.line[:3], alpha)
            c.set_line_width(2.2)
            c.stroke()
    return pts


def _taper(c, a, b, w0, w1):
    """A closed tapering capsule from a to b."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    an = math.atan2(dy, dx)
    c.new_sub_path()
    c.arc(a[0], a[1], w0 / 2, an + math.pi / 2, an + 1.5 * math.pi)
    c.arc(b[0], b[1], w1 / 2, an - math.pi / 2, an + math.pi / 2)
    c.close_path()


def _body_pts(fed, adult=False):
    """Teardrop, seen from above. The front (shield end) keeps its size; the back swells into a bean."""
    f = ease(fed)
    y0, y1 = -101.0, lerp(106, 262, f)
    wide, ka, kb = lerp(72, 146, f), lerp(0.66, 0.60, f), lerp(0.44, 0.46, f)
    top = (ka / (ka + kb)) ** ka * (kb / (ka + kb)) ** kb
    half = []
    for i in range(15):
        v = 0.5 - 0.5 * math.cos(math.pi * lerp(lerp(0.13, 0.03, f), 1.0, i / 14))
        w = wide * (v ** ka) * max(0.0, 1 - v) ** kb / top
        half.append((max(w, 0.0), lerp(y0, y1, v)))
    return half + [(-px, py) for px, py in half[-2::-1]]


def _shield(cc):
    half = [(17, -97), (36, -74), (49, -42), (44, -8), (26, 16), (8, 24)]
    smooth_path(cc, half + [(-px, py) for px, py in half[::-1]], closed=True)


def _mouth(c, st, pal):
    """Barbed beak between two club-shaped feelers, on a small dark base."""
    for m in (-1, 1):                                        # palps
        st.part(c, lambda cc, m=m: smooth_path(cc, [(m * 5, -112), (m * 15, -112), (m * 18, -134), (m * 14, -154), (m * 7, -154), (m * 5, -134)],
                                               closed=True), pal, m * 11, -134, 20, seed=1710 + m)
    c.move_to(-4.5, -110)
    c.line_to(-4.5, -148)
    c.curve_to(-4, -158, 4, -158, 4.5, -148)
    c.line_to(4.5, -110)
    c.close_path()
    c.set_source_rgba(*hexc("#c98d5a"))
    c.fill_preserve()
    c.set_source_rgba(*pal.line)
    c.set_line_width(1.8)
    c.stroke()
    st.part(c, lambda cc: smooth_path(cc, [(-19, -92), (-21, -108), (-12, -118), (12, -118), (21, -108), (19, -92)], closed=True), pal, 0, -104, 20, seed=1713)


def _eyes(c, st, blink, look, happy, dy=0.0):
    for m in (-1, 1):
        ex, ey = m * 18.5, -56 + dy
        if not blink:                                        # a cream ring, so dark eyes read on the dark shield
            ellipse(c, ex, ey, 15.5, 17)
            c.set_source_rgba(*hexc("#fff3de"))
            c.fill_preserve()
            c.set_source_rgba(*hexc("#1f0f08"))
            c.set_line_width(1.6)
            c.stroke()
            st.eye(c, ex + 3.2 * look[0], ey + 3.2 * look[1], 11, 1.0, (0, 0))
        else:
            c.move_to(ex - 12, ey)
            c.curve_to(ex - 5, ey + 8, ex + 5, ey + 8, ex + 12, ey)
            c.set_source_rgba(*hexc("#fff3de"))
            c.set_line_width(3.2)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke()
        ellipse(c, m * 33, -38 + dy, 8, 4.6)
        c.set_source_rgba(*hexc("#f08a6c")[:3], 0.55)
        c.fill()
    st.smile(c, 0, -37 + dy, 17, col=hexc("#fff3de"), k=happy)


def draw(c, st, x, y, s=1.0, ang=0.0, dist=0.0, moving=0.0, quest=0.0, wave=0.0, reach=0.0, grip=None, hold=1.0, splay=0.0, sensor=0.0, fed=0.0,
         kind="nymph", blink=False, happy=0.7, look=(0.0, 0.0), face=True, breathe=0.0, alpha=1.0):
    adult = kind == "adult"
    leg, shield = (LEG_A, SHIELD_A) if adult else (LEG, SHIELD)
    skin = ADULT if adult else BODY
    if fed > 0:
        k = ease(fed)
        skin = Palette(mix(skin.base, FULL.base, k), mix(skin.light, FULL.light, k), mix(skin.dark, FULL.dark, k), mix(skin.line, FULL.line, k))
    feet = _feet(dist, moving, quest, wave, reach, grip, splay, hold, fed)
    c.save()
    c.translate(x, y)
    c.rotate(ang + 0.02 * moving * math.sin(TAU * dist / STRIDE))
    c.scale(s, s)
    c.push_group()
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    for i in (3, 2, 1, 0):
        for m in (-1, 1):
            (hx, hy), bulge, _ = LEGS[i]
            fx, fy, up = feet[(m, i)]
            kn = None
            if grip is not None and (i > 0 or quest < 0.5):
                kn = [(76, -124), (112, -84), (119, -2), (98, 80)][i]
                kn = (m * kn[0], lerp(kn[1], fy, 0.25))
            pts = _leg(c, (m * hx, hy), (fx, fy), bulge, m, leg, 16 if i in (0, 3) else 15, up, knee=kn, hold=hold * (1 - splay))
            if i == 0 and sensor > 0:
                px, py = lerp(pts[2][0], pts[3][0], 0.55), lerp(pts[2][1], pts[3][1], 0.55)
                g = cairo.RadialGradient(px, py, 0, px, py, 40)
                g.add_color_stop_rgba(0, 1, 0.86, 0.42, 0.95 * sensor)
                g.add_color_stop_rgba(0.35, 1, 0.80, 0.36, 0.45 * sensor)
                g.add_color_stop_rgba(1, 1, 0.80, 0.36, 0)
                c.set_source(g)
                c.arc(px, py, 40, 0, TAU)
                c.fill()
                c.arc(px, py, 3.4, 0, TAU)                   # the pit itself
                c.set_source_rgba(*leg.line[:3], sensor)
                c.fill()
    _mouth(c, st, leg)
    pts = _body_pts(fed, adult)
    if breathe:
        pts = [(px * (1 + 0.012 * breathe), py) for px, py in pts]

    def body(cc):
        smooth_path(cc, pts, closed=True)
    body(c)
    c.set_source_rgba(*skin.base)
    c.fill()
    cy = lerp(0, 90, ease(fed))
    R = lerp(96, 175, ease(fed))
    st.part(c, body, skin, 0, cy, R, seed=1715)
    c.save()
    body(c)
    c.clip()
    back = max(py for _, py in pts)
    if fed < 0.5:                                            # faint gut shapes through the thin skin, and grooves
        a = 0.30 * (1 - 2 * fed)
        for m in (-1, 1):
            for q in (0, 1):
                smooth_path(c, [(m * 10, 22), (m * (26 + 16 * q), 34 + 8 * q), (m * (34 + 14 * q), 62 - 6 * q), (m * (22 + 18 * q), 84 - 20 * q)])
                c.set_source_rgba(*skin.dark[:3], a * 1.5)
                c.set_line_width(9)
                c.set_line_cap(cairo.LINE_CAP_ROUND)
                c.stroke()
    else:                                                    # stretched skin: soft folds
        for m in (-1, 1):
            smooth_path(c, [(m * 24, 40), (m * 40, 92), (m * 34, 160)])
            c.set_source_rgba(*skin.dark[:3], 0.35)
            c.set_line_width(8)
            c.stroke()
    n = 26                                                   # fine short hairs all over the back
    for i in range(n * 3):
        a = i * 2.39996
        r = math.sqrt((i + 0.5) / (n * 3))
        px, py = math.cos(a) * r * (66 + 64 * ease(fed)), lerp(6, 96, ease(fed)) + math.sin(a) * r * (88 + 70 * ease(fed))
        c.move_to(px, py)
        c.line_to(px + px * 0.04, py + 9)
        c.set_source_rgba(*skin.light[:3], 0.65)
        c.set_line_width(1.5)
        c.stroke()
    g = cairo.RadialGradient(-22, cy - R * 0.1, 2, -22, cy - R * 0.1, R * 0.62)     # a soft shine
    g.add_color_stop_rgba(0, 1, 0.95, 0.86, 0.34)
    g.add_color_stop_rgba(1, 1, 0.95, 0.86, 0)
    c.set_source(g)
    c.paint()
    c.restore()
    c.save()                                                 # the rim: a thin pale fold round the back
    c.rectangle(-300, 24, 600, 400)
    c.clip()
    inner = [(px * 0.91, lerp(py, 12, 0.07)) for px, py in pts]
    smooth_path(c, inner, closed=True)
    c.set_source_rgba(*skin.light[:3], 0.55 * (1 - 0.7 * fed))
    c.set_line_width(2.6)
    c.stroke()
    c.restore()
    _shield(c)
    c.set_source_rgba(*shield.base)
    c.fill()
    st.part(c, _shield, shield, 0, -36, 56, seed=1718)
    c.save()
    _shield(c)
    c.clip()
    for i in range(34):                                      # tiny pits in the shield
        a = i * 2.39996
        r = math.sqrt((i + 0.5) / 34)
        c.arc(math.cos(a) * r * 44, -34 + math.sin(a) * r * 56, 1.5, 0, TAU)
        c.set_source_rgba(*shield.line[:3], 0.55)
        c.fill()
    ellipse(c, -20, -20, 15, 24, 0.5)
    c.set_source_rgba(1, 0.92, 0.82, 0.14)
    c.fill()
    c.restore()
    if face and st.faces:
        _eyes(c, st, blink, look, happy)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def foot_world(x, y, s, ang=0.0, m=1, dist=0.0, moving=0.0, quest=1.0, wave=0.0, reach=0.0, grip=None):
    fx, fy, _ = _feet(dist, moving, quest, wave, reach, grip, 0.0)[(m, 0)]
    return _frame(x, y, s, ang, (fx, fy))


# ---------------------------------------------------------------- side view, feeding
TILT = 0.72
#              hip on the body   knee (level ground)   foot (level ground)
SIDE_LEGS = [((44, 3), (-20, -62), (-78, 0)), ((66, 5), (56, -22), (44, 9)), ((90, 5), (100, -50), (102, 5)), ((112, 4), (138, -76), (160, 0))]


def draw_side(c, st, x, y, s=1.0, tilt=TILT, fed=0.0, out=0.0, legs=0.0, kick=0.0, blink=False, happy=0.8, look=(0.0, 0.0), face=True, alpha=1.0, rise=0.0):
    """Head down to the left; (x, y) = where the barbed beak goes INTO the skin: 56 units of it are below that point, so draw her over
    a skin that is seen cut open. The two feelers lie folded out on the surface. `tilt` = angle of the body above the skin.
    rise = how far (x, y) is above the skin, in her own units: the feet reach down for it. out 0..1: off the skin, legs dangling."""
    k = ease(fed)
    skin = Palette(mix(BODY.base, FULL.base, k), mix(BODY.light, FULL.light, k), mix(BODY.dark, FULL.dark, k), mix(BODY.line, FULL.line, k))
    c.save()
    c.translate(x, y)
    c.rotate(-tilt)
    c.scale(s, s)
    c.push_group()
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    # local frame: (0, 0) on the skin, the beak runs to (-56, 0), the body along +x, back up (-y), belly down (+y)

    def leg_set(near):
        c.save()
        c.rotate(tilt)                                       # back to level ground: the feet stand on the skin
        dark = Palette(mix(LEG.base, LEG.dark, 0.6), LEG.base, LEG.line, LEG.line)
        for i, (hp, kn, ft) in enumerate(SIDE_LEGS):
            q = 8 * kick * math.sin(legs + i * 1.5 + (0 if near else 2.0))
            hip = rot_pt(hp[0] + (0 if near else 8), hp[1] - (0 if near else 8), -tilt)
            ox, oy = (0, 0) if near else (16 if i < 2 else 20, -8)
            wide = (1 + 0.16 * k) if i > 1 else 1.0
            o = ease(out)
            foot = (ft[0] * wide + ox + q - 10 * o * (1 if i > 1 else -1), ft[1] + oy + rise + 26 * o - abs(q) * 0.6)
            knee = (kn[0] * wide + ox + 0.4 * q, kn[1] + oy + 0.35 * rise + 8 * o)
            _leg(c, hip, foot, 20, -1 if i < 1 else 1, LEG if near else dark, 13.0 if near else 11.5, knee=knee)
        c.restore()
    leg_set(False)
    # the beak: long, straight, barbed all the way
    c.move_to(-56, 0)
    c.curve_to(-54, -5, -42, -6.5, 22, -8)
    c.line_to(22, 8)
    c.curve_to(-42, 6.5, -54, 5, -56, 0)
    c.close_path()
    c.set_source_rgba(*hexc("#c98d5a"))
    c.fill_preserve()
    c.set_source_rgba(*LEG.line)
    c.set_line_width(2)
    c.stroke()
    for i in range(8):                                       # barbs, pointing back toward her
        bx = -48 + i * 6.5
        for m in (-1, 1):
            c.move_to(bx, m * 5.5)
            c.line_to(bx + 5.5, m * 9.5)
            c.line_to(bx + 5.5, m * 5.8)
            c.set_source_rgba(*LEG.line)
            c.fill()
    x0, x1 = 24.0, lerp(218, 311, k)                         # flat as a seed before the meal, a bean after it
    ka, kb = lerp(0.62, 0.58, k), lerp(0.60, 0.45, k)
    top = (ka / (ka + kb)) ** ka * (kb / (ka + kb)) ** kb

    def body(cc):
        up, down = [], []
        for i in range(15):
            v = 0.5 - 0.5 * math.cos(math.pi * lerp(0.12, 1.0, i / 14))
            w = (v ** ka) * max(0.0, 1 - v) ** kb / top
            up.append((lerp(x0, x1, v), -w * lerp(30, 122, k) - 4))
            down.append((lerp(x0, x1, v), w * lerp(22, 92, k)))
        smooth_path(cc, up[:-1] + [(x1, -3)] + down[-2::-1], closed=True)
    body(c)
    c.set_source_rgba(*skin.base)
    c.fill()
    R = lerp(60, 130, k)
    st.part(c, body, skin, lerp(106, 166, k), 0, R, seed=1730)
    c.save()
    body(c)
    c.clip()

    def plate(cc):                                           # the shield from the side: over the front of the back only
        smooth_path(cc, [(22, -2), (30, -24), (64, -42 - 10 * k), (116, -44 - 22 * k), (124, -20 - 34 * k), (106, -4 - 14 * k), (66, 1), (38, 5)], closed=True)
    plate(c)
    c.set_source_rgba(*SHIELD.base)
    c.fill()
    st.part(c, plate, SHIELD, 74, -20, 44, seed=1731)
    for i in range(int(16 + 20 * k)):
        a = i * 2.39996
        r = math.sqrt((i + 0.5) / (16 + 20 * k))
        px, py = lerp(150, 190, k) + math.cos(a) * r * 56, math.sin(a) * r * lerp(18, 80, k)
        c.move_to(px, py)
        c.line_to(px + 9, py - 2)
        c.set_source_rgba(*skin.light[:3], 0.6)
        c.set_line_width(1.5)
        c.stroke()
    if k > 0.02:
        g = cairo.RadialGradient(156, -50 * k, 2, 156, -50 * k, 90)
        g.add_color_stop_rgba(0, 1, 0.97, 0.9, 0.45 * k)
        g.add_color_stop_rgba(1, 1, 0.97, 0.9, 0)
        c.set_source(g)
        c.paint()
    c.restore()

    def head(cc):
        smooth_path(cc, [(12, -9), (26, -13), (42, -9), (44, 7), (28, 12), (12, 8)], closed=True)
    head(c)
    c.set_source_rgba(*LEG.base)
    c.fill()
    st.part(c, head, LEG, 27, 0, 18, seed=1732)
    c.save()                                                 # feelers: folded out on the skin while she feeds, back beside the beak when she is off it
    c.translate(16, 3)
    for ang, ln in ((lerp(tilt - 2.95, math.pi, ease(out)), 46), (lerp(tilt + 0.55, math.pi - 0.16, ease(out)), 38)):
        c.save()
        c.rotate(ang)
        palp = lambda cc, ln=ln: smooth_path(cc, [(0, -5), (ln * 0.5, -8), (ln - 4, -8), (ln + 2, 0), (ln - 4, 7), (ln * 0.5, 7), (0, 5)], closed=True)
        palp(c)
        c.set_source_rgba(*LEG.base)
        c.fill()
        st.part(c, palp, LEG, ln * 0.5, 0, 18, seed=1733)
        c.restore()
    c.restore()
    leg_set(True)

    def hips(cc):                                            # the dark plates under the shield that all the legs grow from
        smooth_path(cc, [(26, 1), (44, -5), (82, -4), (116, -1), (126, 6), (112, 14 + 5 * k), (78, 14 + 5 * k), (44, 11), (28, 8)], closed=True)
    hips(c)
    c.set_source_rgba(*LEG.base)
    c.fill()
    st.fill_only(c, hips, LEG, 76, 2, 60, seed=1734)
    smooth_path(c, [(30, 8), (78, 14 + 5 * k), (124, 7)])
    c.set_source_rgba(*LEG.line[:3], 0.6)
    c.set_line_width(2)
    c.stroke()

    if face and st.faces:                                    # half of her face on the shield: an eye, a cheek, the corner of a smile
        ex, ey = 70, -17 - 4 * k
        if blink:
            c.move_to(ex - 9, ey - 2)
            c.curve_to(ex - 4, ey + 6, ex + 5, ey + 6, ex + 10, ey - 2)
            c.set_source_rgba(*hexc("#fff3de"))
            c.set_line_width(3)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke()
        else:
            ellipse(c, ex, ey, 12.5, 13.5)
            c.set_source_rgba(*hexc("#fff3de"))
            c.fill()
            st.eye(c, ex - 2 + 2 * look[0], ey + 1 + 2 * look[1], 8.8, 1.0)
        ellipse(c, ex + 17, ey + 11, 7, 4.2, tilt)
        c.set_source_rgba(*hexc("#f08a6c")[:3], 0.6)
        c.fill()
        c.move_to(ex - 20, ey + 6)
        c.curve_to(ex - 19, ey + 12 + 2 * happy, ex - 12, ey + 14 + 3 * happy, ex - 5, ey + 15)
        c.set_source_rgba(*hexc("#fff3de"))
        c.set_line_width(2.6)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def side_point(x, y, s, p, tilt=TILT):
    dx, dy = rot_pt(p[0] * s, p[1] * s, -tilt)
    return x + dx, y + dy


def draw_far(c, x, y, r=4.0, alpha=1.0):
    """At dog scale she is a speck."""
    ellipse(c, x, y, r * 0.75, r)
    c.set_source_rgba(*SHIELD.base[:3], alpha)
    c.fill()
