"""Art for e025 only: the neighbours on Coral's shell, and the props.

barnacle(c, st, x, y, r, ...)      turtle barnacle (*Chelonibia*) from the side: a low, wide, thick-walled cone of six plates with no
                                   stalk, and, when it is open, a fan of feathery feeding legs. (x, y) = middle of its base
shrimp(c, st, x, y, s, ...)        skeleton shrimp (*Caprella andreae*): stick-thin body of long joints, two pairs of feelers, one big
                                   pair of claws, NO legs on the two middle joints (only small oval gills), three pairs of hooked legs at the
                                   back. (x, y) = the point its back legs grip. About 420 * s long
copepod(c, st, x, y, s, ang, t)    harpacticoid copepod: teardrop body narrowing to two long tail hairs, short feelers, one red eye
algae(c, x, y, h, t, ...)          a tuft of fine, hair-like algae threads (never stiff branches: those read as a reef)
clam(c, st, x, y, s, gape)         the clam between her jaws; clam_bits() the pieces
"""
import math

import cairo

from characters import orzo
from engine.core import TAU, Palette, ellipse, hexc, lerp, rng, rounded_rect, shade, smooth_path

SHELLY = Palette("#e9dcc2", "#fffaf0", "#b7a182", "#5c4432")
SHRIMP = Palette("#e0a566", "#f8d8a4", "#b06f3c", "#5d3420")
COPE = Palette("#f1d7a0", "#fff3d0", "#c99a5c", "#66421f")
CLAM = Palette("#dcc7a6", "#f8ecd4", "#a98a66", "#5a4028")
RED_ALGAE, GREEN_ALGAE = ("#a66a50", "#6a3a2c"), ("#8c9f4a", "#4f622b")


def _line(c, pts, w, col, a=1.0):
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(*pts[0])
    if len(pts) > 2:
        smooth_path(c, pts)
    else:
        c.line_to(*pts[1])
    c.set_source_rgba(*col[:3], a)
    c.set_line_width(w)
    c.stroke()


# ================================================================ barnacle
def barnacle(c, st, x, y, r, t=0.0, open_=0.0, seed=0, flow=1, h=0.62):
    """r = half the width of the base; h = height / r. open_ 0 shut .. 1 the feeding legs sweep the water."""
    rr = rng(700 + seed)
    H = r * h
    top, tw = y - H, r * 0.46
    if open_ > 0.02:                                                      # the feeding legs: a curled fan of feathers
        beat = 0.5 + 0.5 * math.sin(t * 3.0 + seed * 1.7)
        reach = open_ * (0.72 + 0.28 * beat)
        for i in range(9):
            u = (i - 4) / 4
            a = -math.pi / 2 + u * 0.80 + 0.10 * flow * beat
            L = r * 0.95 * reach * (1 - 0.22 * u * u)
            x0, y0 = x + u * tw * 0.42, top + r * 0.04
            pts = [(x0 + math.cos(a + flow * 0.55 * k * k) * L * k, y0 + math.sin(a + flow * 0.55 * k * k) * L * k) for k in (0, 0.25, 0.5, 0.75, 1.0)]
            _line(c, pts, max(3.0, r * 0.045), hexc("#6b4030"))
            _line(c, pts, max(1.6, r * 0.022), hexc("#d9a98a"))
            for j in range(3, 15):                                        # fine hairs along each leg
                k = j / 15
                px, py = x0 + math.cos(a + flow * 0.55 * k * k) * L * k, y0 + math.sin(a + flow * 0.55 * k * k) * L * k
                for sg in (-1, 1):
                    b = a + flow * 0.55 * k * k + sg * 0.95
                    _line(c, [(px, py), (px + math.cos(b) * r * 0.10 * (1.2 - k), py + math.sin(b) * r * 0.10 * (1.2 - k))], 1.5, hexc("#7a4c38"), 0.75)

    def body(cc):
        cc.move_to(x - r, y + r * 0.03)
        cc.curve_to(x - r * 0.95, y - H * 0.42, x - r * 0.72, y - H * 0.86, x - tw, top)
        cc.curve_to(x - tw * 0.5, top - r * 0.05, x + tw * 0.5, top - r * 0.05, x + tw, top)
        cc.curve_to(x + r * 0.72, y - H * 0.86, x + r * 0.95, y - H * 0.42, x + r, y + r * 0.03)
        cc.curve_to(x + r * 0.5, y + r * 0.10, x - r * 0.5, y + r * 0.10, x - r, y + r * 0.03)
        cc.close_path()
    st.part(c, body, SHELLY, x, y - H * 0.5, r * 1.05, seed=2600 + seed)
    c.save()
    body(c)
    c.clip()
    seams = [(-0.86, -0.62), (-0.36, -0.22), (0.30, 0.20), (0.82, 0.60)]  # four plates face us
    for b, tt in seams:
        _line(c, [(x + b * r, y + r * 0.1), (x + lerp(b, tt, 0.5) * r * 1.03, y - H * 0.5), (x + tt * tw * 1.4, top)], max(3, r * 0.03), hexc("#7a6047"), 0.85)
        _line(c, [(x + b * r + r * 0.03, y + r * 0.1), (x + lerp(b, tt, 0.5) * r * 1.03 + r * 0.03, y - H * 0.5), (x + tt * tw * 1.4 + r * 0.02, top)], max(2, r * 0.02), (1, 1, 1), 0.5)
    for i in range(26):                                                   # ribs and wear
        u = rr.uniform(-1, 1)
        k0, k1 = rr.uniform(0.05, 0.3), rr.uniform(0.5, 0.9)
        fx = lambda k: x + u * lerp(r, tw, k)                             # noqa: E731
        _line(c, [(fx(k0), y - H * k0), (fx(k1), y - H * k1)], max(1.2, r * 0.010), hexc("#9a8264"), 0.45)
    for k in (0.22, 0.45, 0.68):                                          # growth lines
        c.move_to(x - r, y - H * k + r * 0.05)
        c.curve_to(x - r * 0.4, y - H * k + r * 0.10, x + r * 0.4, y - H * k + r * 0.10, x + r, y - H * k + r * 0.05)
        c.set_source_rgba(*hexc("#8e7557")[:3], 0.30)
        c.set_line_width(max(1.5, r * 0.012))
        c.stroke()
    c.restore()
    ellipse(c, x, top + r * 0.01, tw * 0.92, r * 0.085)                   # the opening, seen almost edge on
    c.set_source_rgba(*hexc("#4c352a"))
    c.fill()
    if open_ < 0.5:
        ellipse(c, x, top + r * 0.015, tw * 0.70, r * 0.045)
        c.set_source_rgba(*hexc("#cdb997"))
        c.fill()


# ================================================================ skeleton shrimp
def shrimp(c, st, x, y, s=1.0, t=0.0, lean=0.0, flip=1, grip=1.0, blink=False):
    """Body joints from the back (which holds on) to the head, bending in a slow bow."""
    c.save()
    c.translate(x, y)
    c.scale(flip * s, s)
    bow = math.sin(t * 1.5)
    lens_ = [46, 56, 78, 86, 78, 52]                                      # joints 7+6, 5, 4, 3, 2, head+1
    wid = [15, 14, 17, 19, 20, 21]
    a = -0.42 + 0.08 * bow + lean * 0.12
    bend = [-0.34, -0.30, -0.12, 0.10, 0.26, 0.30]
    P, A = [(0.0, -16.0)], []
    for i, L in enumerate(lens_):
        a += bend[i] + (0.04 * bow + 0.035 * lean) * (1 if i < 4 else -0.4)
        P.append((P[-1][0] + math.cos(a) * L, P[-1][1] + math.sin(a) * L))
        A.append(a)
    pal = SHRIMP

    def leg(pts, w):
        st.limb(c, pts, w, pal)
    # back legs: three pairs, hooked, gripping the stem at (0, 0)
    for j, (bx, by) in enumerate((P[0], P[0], P[1])):
        for far in (1, 0):
            k = 0.7 if far else 1.0
            fx = -30 + 30 * j + (9 if far else 0)
            knee = (bx + (-34 + 24 * j) * k, by + 8 - 22 * k)
            _line(c, [(bx, by), knee, (fx, 12)], 11 if not far else 9, pal.line, 1)
            _line(c, [(bx, by), knee, (fx, 12)], 7 if not far else 5.5, pal.dark if far else pal.base, 1)
            _line(c, [(fx, 12), (fx + 9 * grip, 22), (fx + 20 * grip, 14)], 5.5, pal.line)          # the hook
    # gills under the two legless joints
    for j in (2, 3):
        gx, gy = lerp(P[j][0], P[j + 1][0], 0.62), lerp(P[j][1], P[j + 1][1], 0.62)
        nx, ny = -math.sin(A[j]), math.cos(A[j])
        ellipse(c, gx + nx * 24, gy + ny * 24, 9, 19, A[j])
        c.set_source_rgba(*hexc("#f6dcc0")[:3], 0.95)
        c.fill_preserve()
        c.set_source_rgba(*pal.line[:3], 0.9)
        c.set_line_width(2.4)
        c.stroke()
    hx, hy, ha = P[-1][0], P[-1][1], A[-1]
    ch, sh = math.cos(ha), math.sin(ha)
    W = lambda u, v: (hx + u * ch - v * sh, hy + u * sh + v * ch)         # noqa: E731  head frame
    # far claw
    wave = 0.22 * math.sin(t * 2.3)

    def claw(k, dx):
        bx, by = lerp(P[4][0], P[5][0], 0.55 + dx), lerp(P[4][1], P[5][1], 0.55 + dx)
        an = A[4] + 1.05 + wave * k
        ex, ey = bx + math.cos(an) * 40, by + math.sin(an) * 40
        _line(c, [(bx, by), (ex, ey)], 12, pal.line)
        _line(c, [(bx, by), (ex, ey)], 7.5, pal.base)
        a2 = an - 1.15
        mx, my = ex + math.cos(a2) * 34, ey + math.sin(a2) * 34
        st.part(c, lambda cc: ellipse(cc, mx, my, 40, 19, a2), pal, mx, my, 38, seed=2650)
        tx_, ty_ = ex + math.cos(a2) * 72, ey + math.sin(a2) * 72
        f = [(tx_, ty_), (mx + math.cos(a2 + 1.5) * 27 + math.cos(a2) * 10, my + math.sin(a2 + 1.5) * 27 + math.sin(a2) * 10), (ex + math.cos(a2 + 0.75) * 26, ey + math.sin(a2 + 0.75) * 26)]
        _line(c, f, 7.5, pal.line)
        _line(c, f, 3.6, pal.light)
    claw(-1, -0.16)
    # body: joints as one silhouette, so it bends like one animal
    paths = []
    for i in range(6):
        (x0, y0), (x1, y1) = P[i], P[i + 1]
        mx, my, L = (x0 + x1) / 2, (y0 + y1) / 2, lens_[i]
        paths.append(lambda cc, mx=mx, my=my, L=L, w=wid[i], a=A[i]: ellipse(cc, mx, my, L * 0.58, w * 0.60, a))
        if i < 5:
            paths.append(lambda cc, x1=x1, y1=y1, w=min(wid[i], wid[i + 1]): ellipse(cc, x1, y1, w * 0.56, w * 0.56, 0))
    paths.append(lambda cc: ellipse(cc, *W(6, -2), 25, 18, ha + 0.1))
    st.silhouette(c, paths, pal, P[3][0], P[3][1], 170, seed=2660)
    for i in range(1, 6):                                                 # joint lines
        nx, ny = -math.sin((A[i - 1] + A[i]) / 2), math.cos((A[i - 1] + A[i]) / 2)
        w = min(wid[i - 1], wid[i]) * 0.5
        _line(c, [(P[i][0] - nx * w, P[i][1] - ny * w), (P[i][0] + nx * w, P[i][1] + ny * w)], 2.4, pal.line, 0.6)
    rr = rng(88)
    for i in range(40):                                                   # freckles
        j = rr.randrange(6)
        u, v = rr.uniform(0.1, 0.9), rr.uniform(-0.4, 0.4) * wid[j]
        c.arc(lerp(P[j][0], P[j + 1][0], u) - math.sin(A[j]) * v, lerp(P[j][1], P[j + 1][1], u) + math.cos(A[j]) * v, rr.uniform(1.2, 2.4), 0, TAU)
        c.set_source_rgba(*pal.line[:3], 0.35)
        c.fill()
    # feelers: the upper pair long, the lower pair shorter and hairy
    for k, (ln, w, a0, v0) in enumerate(((128, 6.4, -0.46, -8), (84, 6.0, 0.18, 4))):
        for far in (1, 0):
            aa = ha + a0 + 0.14 * far + 0.10 * math.sin(t * (2.1 + 0.4 * k) + far)
            bx, by = W(26, v0)
            pts = [(bx + math.cos(aa + (0.35 if k == 0 else -0.25) * u * u) * ln * u, by + math.sin(aa + (0.35 if k == 0 else -0.25) * u * u) * ln * u) for u in (0, 0.33, 0.66, 1)]
            _line(c, pts, w, pal.line)
            _line(c, pts, w * 0.5, pal.base if not far else pal.dark)
            if k == 1:
                for j in range(2, 11):
                    u = j / 11
                    q = (lerp(pts[0][0], pts[3][0], u), lerp(pts[0][1], pts[3][1], u))
                    _line(c, [q, (q[0] + math.cos(aa + 1.35) * 11, q[1] + math.sin(aa + 1.35) * 11)], 1.5, pal.line, 0.8)
    claw(1, 0.0)
    for v in (9, 14):                                                     # small front pair, under the mouth
        _line(c, [W(8, v), W(20, v + 13), W(32, v + 7)], 6, pal.line)
        _line(c, [W(8, v), W(20, v + 13), W(32, v + 7)], 3, pal.base)
    ex, ey = W(14, -5)                                                    # a small round eye
    if blink:
        _line(c, [W(8, -5), W(20, -5)], 3, pal.line)
    else:
        c.arc(ex, ey, 7.4, 0, TAU)
        c.set_source_rgba(0.14, 0.05, 0.05, 1)
        c.fill()
        c.arc(ex + 2 * flip, ey - 2.6, 2.4, 0, TAU)
        c.set_source_rgba(1, 1, 1, 0.95)
        c.fill()
    c.restore()


# ================================================================ copepod
def copepod(c, st, x, y, s=1.0, ang=0.0, t=0.0, k=1.0):
    """From above, about 120 * s long with the tail hairs; the head points along +x. Crawls and darts, never glides."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    pal = COPE
    wag = 0.10 * math.sin(t * 9)
    for sg in (-1, 1):                                                    # tail hairs, feelers, legs
        _line(c, [(-40, sg * 2), (-72, sg * 5 + 60 * wag * 0.2), (-104, sg * 9 + 60 * wag)], 2.2, pal.line)
        _line(c, [(30, sg * 8), (44, sg * 20), (40, sg * 31)], 4.4, pal.line)
        for j in range(4):
            fx = 16 - j * 11
            sw = 5 * math.sin(t * 14 - j * 0.9) * k
            _line(c, [(fx, sg * 11), (fx - 4 + sw, sg * 23)], 3.4, pal.line, 0.9)
    segs = [(20, 24, 15.5), (-2, 12, 13.6), (-13, 9, 11.6), (-23, 8, 9.2), (-31, 7, 7.2), (-39, 6, 5.4)]
    for i in range(len(segs) - 1, -1, -1):
        cx, rx, ry = segs[i]
        yy = wag * 40 * (i / 5) ** 2
        st.part(c, lambda cc, cx=cx, rx=rx, ry=ry, yy=yy: ellipse(cc, cx, yy, rx, ry, 0), pal, cx, yy, rx * 1.2, seed=2700 + i)
    c.arc(34, 0, 4.4, 0, TAU)                                             # the single red eye
    c.set_source_rgba(0.62, 0.10, 0.08, 1)
    c.fill()
    c.arc(35.4, -1.5, 1.3, 0, TAU)
    c.set_source_rgba(1, 1, 1, 0.9)
    c.fill()
    c.restore()


def worm(c, st, x, y, L, t, ang=0.0, seed=0, sp=9.0, alpha=1.0, face=False, **kw):
    """A small roundworm of Orzo's kind, thrashing in S-curves."""
    orzo.draw(c, st, orzo.wave(x, y, L, ang, t * sp + seed * 1.9), L * orzo.WIDTH, face=face, alpha=alpha, flip=math.cos(ang) < 0, **kw)


# ================================================================ algae
def algae(c, x, y, h, t, kind="red", seed=0, w=2.6, bend=0.6, n=26):
    """A tuft of fine, soft algae threads streaming like hair; bend = how far the current pushes it over (+ to the right)."""
    light, dark = (hexc(v) for v in (RED_ALGAE if kind == "red" else GREEN_ALGAE))
    r = rng(800 + seed)
    for i in range(n):
        u = (i - (n - 1) / 2) / max(1, (n - 1) / 2)
        L, a, curl, ph = h * r.uniform(0.55, 1.0), -math.pi / 2 + u * 0.45, r.uniform(-0.07, 0.07), r.uniform(0, 1.6) + u
        pts = [(x + u * h * 0.17, y + 4)]
        for k in range(1, 11):
            f = k / 10
            a += curl + (0.13 * math.sin(t * 2.2 + ph - k * 0.75) + bend * 0.16) * (0.3 + f)
            pts.append((pts[-1][0] + math.cos(a) * L / 10, pts[-1][1] + math.sin(a) * L / 10))
        _line(c, pts, w + 1.8, dark, 0.9)
        _line(c, pts, w, light if i % 3 else shade(light, 0.25))


def strand(c, x, y, t, kind="green", seed=0, w=54, top=-60, lean=0.0, alpha=1.0, blur=False):
    """One algae thread at Orzo's scale: a see-through tube of cells, so tall that it leaves the frame."""
    light, dark = (hexc(v) for v in (RED_ALGAE if kind == "red" else GREEN_ALGAE))
    n = 26
    P = []
    for i in range(n + 1):
        f = i / n
        yy = y + (top - y) * f
        P.append((x + lean * 260 * f * f + (14 + 34 * f) * math.sin(t * 1.0 + seed - f * 5.0), yy))
    W_ = [w * (1.10 - 0.25 * i / n) / 2 for i in range(n + 1)]
    c.save()
    c.push_group()

    def tube(cc, k=1.0):
        cc.move_to(P[0][0] - W_[0] * k, P[0][1])
        for p, q in zip(P, W_):
            cc.line_to(p[0] - q * k, p[1])
        for p, q in zip(P[::-1], W_[::-1]):
            cc.line_to(p[0] + q * k, p[1])
        cc.close_path()
    if blur:
        for k in (1.5, 1.3, 1.1, 0.9):
            tube(c, k)
            c.set_source_rgba(*light[:3], 0.30)
            c.fill()
    else:
        tube(c)                                                           # a clear sheath ...
        c.set_source_rgba(*hexc("#d5e2a6")[:3], 0.55)
        c.fill_preserve()
        c.set_source_rgba(*dark[:3], 0.85)
        c.set_line_width(3)
        c.stroke()
        r = rng(960 + seed)
        for i in range(n):                                                # ... and in every cell a soft green lump
            (x0, y0), (x1, y1), q = P[i], P[i + 1], W_[i]
            mx, my, hh = (x0 + x1) / 2, (y0 + y1) / 2, abs(y1 - y0) / 2
            a = math.atan2(x1 - x0, y0 - y1)
            c.save()
            c.translate(mx, my)
            c.rotate(a)
            rounded_rect(c, -q * 0.72, -hh * 0.80, q * 1.44, hh * 1.6, q * 0.5)
            c.set_source_rgba(*light[:3], 0.85)
            c.fill()
            for _ in range(5):
                ellipse(c, r.uniform(-0.45, 0.45) * q, r.uniform(-0.5, 0.5) * hh, q * 0.16, q * 0.13)
                c.set_source_rgba(*dark[:3], 0.40)
                c.fill()
            c.move_to(-q, -hh)
            c.line_to(q, -hh)
            c.set_source_rgba(*dark[:3], 0.45)
            c.set_line_width(2.4)
            c.stroke()
            c.restore()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def wiping_hand(c, st, x, y, ang, s=1.0, elbow=(540, 2200)):
    """A gloved hand from above, four fingers over the sponge at (x, y), the thumb beside it; the sleeve runs to `elbow`."""
    glove, sleeve = Palette("#9cc3d2", "#d3e8ee", "#5f8da1", "#2c4653"), Palette("#4a5f7d", "#7288a6", "#324560", "#1b2738")
    sponge = Palette("#e9c463", "#f9e6a4", "#b98f34", "#5f4415")
    # the arm first: it passes under the hand's heel
    wx, wy = x - math.sin(ang) * 150 * s, y + math.cos(ang) * 150 * s
    an = math.atan2(elbow[1] - wy, elbow[0] - wx)
    L = math.hypot(elbow[0] - wx, elbow[1] - wy)
    c.save()
    c.translate(wx, wy)
    c.rotate(an - math.pi / 2)

    def arm(cc):
        cc.move_to(-46 * s, -22)
        cc.curve_to(-60 * s, 90, -74 * s, 260, -84 * s, L)
        cc.line_to(84 * s, L)
        cc.curve_to(74 * s, 260, 60 * s, 90, 46 * s, -22)
        cc.close_path()
    arm(c)                                                                # solid underneath: the wash alone would let the turtle show through
    c.set_source_rgb(*sleeve.base[:3])
    c.fill()
    st.part(c, arm, sleeve, 0, 120, 190, seed=2801)
    for i in range(4):                                                    # folds
        yy = 60 + i * 66
        _line(c, [(-58 * s - i * 4, yy), (-14 * s, yy + 16), (22 * s, yy + 8)], 3, sleeve.line, 0.45)
    c.restore()
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    st.part(c, lambda cc: rounded_rect(cc, -88, -44, 176, 88, 24), sponge, 0, 0, 92, seed=2790)
    for i in range(16):
        r = rng(i)
        ellipse(c, r.uniform(-74, 74), r.uniform(-34, 34), r.uniform(3, 6), r.uniform(2.5, 4.5))
        c.set_source_rgba(*sponge.line[:3], 0.35)
        c.fill()
    fing = [(-42, -14, 0.10), (-14, -30, 0.03), (15, -28, -0.03), (43, -12, -0.10)]
    paths = [lambda cc: rounded_rect(cc, -56, 44, 112, 98, 38), lambda cc: rounded_rect(cc, -44, 110, 88, 60, 20)]
    for fx, fy, a in fing:
        def f(cc, fx=fx, fy=fy, a=a):
            cc.save()
            cc.translate(fx, 62)
            cc.rotate(-a)
            cc.new_sub_path()
            rounded_rect(cc, -14.5, fy - 62, 29, 62 - fy + 20, 14)
            cc.restore()
        paths.append(f)

    def thumb(cc):
        cc.save()
        cc.translate(-48, 104)
        cc.rotate(-0.75)
        cc.new_sub_path()
        rounded_rect(cc, -15, -78, 30, 92, 15)
        cc.restore()
    paths.append(thumb)
    st.silhouette(c, paths, glove, 0, 60, 110, seed=2810)
    for fx in (-28, 0.5, 29):                                             # gaps between the fingers, knuckle creases
        _line(c, [(fx, 2), (fx * 1.0, 60)], 3.4, glove.line, 0.75)
    for fx, fy, a in fing:
        _line(c, [(fx - 8, 34), (fx + 8, 34)], 2.4, glove.line, 0.4)
    _line(c, [(-44, 132), (44, 132)], 5, glove.dark, 0.8)                 # the cuff
    c.restore()


# ================================================================ clam
def clam(c, st, x, y, s=1.0, crack=0.0, ang=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    for sg in (1, -1):                                                    # two valves, edge on
        c.save()
        c.scale(1, sg)
        c.rotate(-0.10 * crack)

        def valve(cc):
            cc.move_to(-62, 2)
            cc.curve_to(-58, -34, -22, -52, 10, -44)
            cc.curve_to(42, -36, 62, -18, 66, 2)
            cc.close_path()
        st.part(c, valve, CLAM, 0, -20, 62, seed=2750)
        c.save()
        valve(c)
        c.clip()
        for i in range(5):
            c.arc(-34, 4, 22 + i * 18, -math.pi, 0)
            c.set_source_rgba(*CLAM.line[:3], 0.30)
            c.set_line_width(2.6)
            c.stroke()
        c.restore()
        if crack > 0.05:
            _line(c, [(6, -44), (-4, -30), (10, -20), (0, -4)], 4 * crack, CLAM.line)
        c.restore()
    c.restore()


def clam_bits(c, x, y, k, s=1.0):
    """Pieces of shell drifting down; k 0..1."""
    if not 0 < k < 1:
        return
    r = rng(77)
    for i in range(16):
        a, d = r.uniform(-0.3, 2.6), r.uniform(60, 210) * s
        px, py = x + math.cos(a) * d * (1 - (1 - k) ** 2), y + math.sin(a) * d * 0.5 * (1 - (1 - k) ** 2) + 190 * s * k * k
        z = r.uniform(7, 17) * s
        c.save()
        c.translate(px, py)
        c.rotate(a * 3 + k * r.uniform(-4, 4))
        c.move_to(-z, z * 0.3)
        c.line_to(-z * 0.1, -z * 0.7)
        c.line_to(z, z * 0.2)
        c.line_to(z * 0.2, z * 0.6)
        c.close_path()
        c.set_source_rgba(*CLAM.light[:3], 1 - k ** 3)
        c.fill_preserve()
        c.set_source_rgba(*CLAM.line[:3], 1 - k ** 3)
        c.set_line_width(2.6)
        c.stroke()
        c.restore()
