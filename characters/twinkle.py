"""TWINKLE — a glowing bacterium (Vibrio fischeri, "she"). A plump, slightly bent little rod with round ends, dusky sea-blue
when she is dark and bright blue-green when she glows, a tuft of fine tails at one end. Shy on her own, shines in company.

Must-haves:
  1. a short rod, about twice as long as wide, with a gentle bend (a fat comma, never a spiral)
  2. a small TUFT of 3-5 fine tails, all from ONE end (2-7 in the species); no hairs round the sides
  3. the glow comes from inside her, blue-green, the same colour as Dumpling's belly light; dark = no light at all
  4. splits across the middle into two equal rods; they do not stay in chains

draw(c, st, x, y, s, ...) — side view, face end toward +x, (x, y) = middle. Body about 200 x 100 at s = 1.
      ang; phase (seconds: drift wobble and tail spin); swim 0..1 how fast the tails turn; glow 0 dark .. 1 bright; halo (bool) soft light
      round her; blink, happy, look, munch 0..1 mouth open; divide 0..1 she grows longer, pinches and is two touching rods at 1;
      bend 0 straight .. 1 her normal curve; tail 0..1 length of the tails (new halves start at bend 0.1, the front one at tail 0); face, alpha, pal
draw_sister(c, x, y, s, ang, glow, seed, tail, alpha) — a plain one without a face, cheap enough to draw by the hundred
split_world(x, y, s, ang) -> ((x, y, ang) front half = Twinkle, (x, y, ang) back half): where to put two separate rods, at size s, after
      divide = 1 (cut to them in one frame); to_world(x, y, s, p, ang) with p = FACE | NOSE | TAIL
"""
import math

import cairo

from engine.core import TAU, Palette, clamp, ease, ellipse, hexc, lerp, mix, rng, rot_pt, shade

NAME = "Twinkle"
SPECIES = "glowing bacterium"
DARK = Palette("#5f93a6", "#a9cdd6", "#37647a", "#173442")
LIT = Palette("#5cecd6", "#eafff8", "#22b3a6", "#0d5a5c")
GLOW = hexc("#58f0dc")
LEN, R = 100, 48                         # half length (tip to middle), radius
BEND = 0.62                              # how far she is curved (radians at each end)
FACE, NOSE, TAIL = (46, 2), (98, 16), (-98, 16)


def _mix_pal(g):
    return Palette(*(mix(a, b, g) for a, b in ((DARK.base, LIT.base), (DARK.light, LIT.light), (DARK.dark, LIT.dark), (DARK.line, LIT.line))))


def _arc(x, bend, half):
    """A point on her bent middle line, and its direction; x = distance from the middle."""
    k = bend / half                      # curvature: her ends hang down a little, like a fat comma
    a = k * x
    if abs(k) < 1e-6:
        return x, 0.0, 0.0
    return math.sin(a) / k, (1 - math.cos(a)) / k - 0.35 * bend * half * 0.5, a


def _outline(half, r, bend, pinch=0.0, phase=0.0, n=34):
    """Bent rod; pinch 0..1 narrows the middle."""
    core = half - r
    up, lo = [], []
    for i in range(n + 1):
        x = -core + 2 * core * i / n
        cap_ = math.sqrt(max(0.0, 1 - max(0.0, 1 - abs(x) / r) ** 2))       # fully pinched = two round ends that touch
        q = r * lerp(1.0, max(0.03, cap_), pinch) * (1 + 0.012 * math.sin(phase * 2 + i * 0.4 * 34 / n))
        px, py, a = _arc(x, bend, half)
        up.append((px + math.sin(a) * q, py - math.cos(a) * q))
        lo.append((px - math.sin(a) * q, py + math.cos(a) * q))

    def cap(x, sg):
        px, py, a = _arc(x, bend, half)
        return [(px + math.cos(a + t) * r, py + math.sin(a + t) * r) for t in ((-math.pi / 2 + math.pi * i / 14) + (0 if sg > 0 else math.pi) for i in range(1, 14))]
    return up + cap(core, 1) + lo[::-1] + cap(-core, -1)


def _poly(pts):
    def path(cc):
        cc.move_to(*pts[0])
        for p in pts[1:]:
            cc.line_to(*p)
        cc.close_path()
    return path


def _rad(c, x, y, r, stops):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    for o, col, a in stops:
        g.add_color_stop_rgba(o, col[0], col[1], col[2], a)
    c.set_source(g)
    c.paint()


def _tails(c, root, pal, phase, swim, glow, n=4, L=118, w=1.0):
    """The tuft: the tails turn together as one loose bundle, fanning out at the ends."""
    x0, y0, a = root
    for i in range(n):
        f = i - (n - 1) / 2
        pts = []
        for j in range(31):
            u = j / 30
            amp = (5 + 8 * swim) * min(1, u * 2.4)
            y = f * (3.5 + 15 * u ** 1.3) + amp * math.sin(u * 8.5 - phase * (3 + 9 * swim) + i * 0.75)
            px, py = rot_pt(-L * u * (1 - 0.06 * abs(f)), y, a)
            pts.append((x0 + px, y0 + py))
        for col, wd, al in ((pal.line, 5.2, 0.85), (mix(pal.light, pal.base, 0.35), 2.6, 1.0)):
            for j in range(30):
                c.move_to(*pts[j])
                c.line_to(*pts[j + 1])
                c.set_source_rgba(*col[:3], al)
                c.set_line_width(w * wd * lerp(1.0, 0.45, j / 29))
                c.stroke()


def halo_light(c, x, y, r, a):
    """Soft blue-green light round a point."""
    if a <= 0:
        return
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    for o, k in ((0, 0.62), (0.35, 0.34), (0.7, 0.09), (1, 0)):
        g.add_color_stop_rgba(o, *GLOW[:3], k * a)
    c.arc(x, y, r, 0, TAU)
    c.set_source(g)
    c.fill()


def to_world(x, y, s, p=FACE, ang=0.0):
    px, py = rot_pt(p[0], p[1], ang)
    return x + px * s, y + py * s


SPLIT = 100                              # at divide = 1 each half's middle is this far from the old middle


def split_world(x, y, s, ang=0.0):
    f, b = rot_pt(SPLIT, 0, ang), rot_pt(-SPLIT, 0, ang)
    return (x + f[0] * s, y + f[1] * s, ang), (x + b[0] * s, y + b[1] * s, ang)


def draw(c, st, x, y, s=1.0, ang=0.0, phase=0.0, swim=0.4, glow=0.0, halo=True, blink=False, happy=0.7, look=(0.0, 0.0), munch=0.0,
         divide=0.0, bend=1.0, tail=1.0, face=True, alpha=1.0, pal=None, seed=3200):
    g_ = clamp(glow)
    pal = pal or _mix_pal(g_)
    grow, pin = ease(clamp(divide / 0.55)), ease(clamp((divide - 0.35) / 0.65))
    half = LEN + SPLIT * grow
    bend = BEND * bend * (1 - 0.9 * grow)
    c.save()
    c.translate(x, y)
    c.rotate(ang + 0.05 * math.sin(phase * 1.3) + 0.03 * swim * math.sin(phase * 7))
    c.scale(s, s)
    if halo and g_ > 0:
        c.save()
        c.scale(1 + 0.8 * grow, 1)
        halo_light(c, 0, 0, 250 * (0.96 + 0.04 * math.sin(phase * 2.3)), g_ * alpha)
        c.restore()
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    if tail:
        px, py, a = _arc(-half + 10, bend, half)
        _tails(c, (px, py, a), pal, phase, swim, g_, L=118 * tail)
    pts = _outline(half, R, bend, pin, phase, n=34 if pin < 0.01 else 80)
    body = _poly(pts)
    body(c)
    c.set_source_rgba(*pal.base)
    c.fill()
    st.silhouette(c, [body], pal, 0, 0, 78, seed=seed)
    c.save()
    body(c)
    c.clip()
    g = cairo.LinearGradient(0, -R - 10, 0, R + 26)
    g.add_color_stop_rgba(0, *mix(pal.light, pal.base, 0.25)[:3], 0.95)
    g.add_color_stop_rgba(0.45, *pal.base[:3], 0.92)
    g.add_color_stop_rgba(1, *pal.dark[:3], 0.95)
    c.set_source(g)
    c.paint()
    lobes = [(-half * 0.5, pin), (half * 0.5, pin)] if pin > 0.02 else []
    for cx, k in [(0, 1 - pin)] + lobes:                     # light from inside: brightest in the middle of each cell
        px, py, _ = _arc(cx, bend, half)
        _rad(c, px, py + 4, lerp(150, 92, pin) if cx == 0 else 92, [(0, (0.97, 1, 0.99), 0.92 * g_ * k), (0.45, LIT.light, 0.45 * g_ * k), (1, LIT.base, 0)])
    r = rng(seed + 5)
    for i in range(34):                                      # tiny grains inside; they light up first
        u, v = r.uniform(-0.9, 0.9) * (half - 14), r.uniform(-0.72, 0.72) * R
        px, py, a = _arc(u + 3 * math.sin(phase * 1.1 + i), bend, half)
        tw = 0.6 + 0.4 * math.sin(phase * 3 + i * 1.7)
        c.arc(px - math.sin(a) * v, py + math.cos(a) * v, r.uniform(1.8, 4.2), 0, TAU)
        c.set_source_rgba(*mix(pal.dark, (1, 1, 1, 1), g_)[:3], lerp(0.45, 0.75 * tw, g_))
        c.fill()
    for cx in ((-half * 0.5, half * 0.5) if pin > 0.5 else (0,)):      # a wet shine along the top
        w = (half - R) * (0.50 if pin > 0.5 else 0.92)
        up = []
        for i in range(19):
            u = cx + w * (2 * i / 18 - 1) * 0.9 - 6
            px, py, a = _arc(u, bend, half)
            up.append((px + math.sin(a) * R * 0.66, py - math.cos(a) * R * 0.66))
        wd = [5.0 * math.sin(math.pi * clamp(i / 18, 0.03, 0.97)) ** 0.6 for i in range(19)]
        _poly([(p[0], p[1] - w_) for p, w_ in zip(up, wd)] + [(p[0], p[1] + w_) for p, w_ in zip(up, wd)][::-1])(c)
        c.set_source_rgba(1, 1, 1, lerp(0.45, 0.78, g_))
        c.fill()
    c.restore()
    if face:
        fx, fy, fa = _arc(lerp(44, half * 0.5 + 44, grow), bend, half)
        c.save()
        c.translate(fx, fy)
        c.rotate(fa * 0.8)
        for dx in (-20, 20):
            st.eye(c, dx, -5, 12.5, 0.1 if blink else 1.0, look)
        for dx in (-37, 35):
            c.save()
            c.arc(dx, 13, 13, 0, TAU)
            c.clip()
            _rad(c, dx, 13, 12, [(0, (1.0, 0.50, 0.56), 0.62), (0.5, (1, 0.50, 0.56), 0.36), (1, (1, 0.5, 0.56), 0)])
            c.restore()
        if munch > 0.05:
            ellipse(c, 0, 17, 9, 3 + 9 * munch)
            c.set_source_rgba(*hexc("#1f4a55"))
            c.fill()
            ellipse(c, 0, 19 + 5 * munch, 5.5, 1 + 3.5 * munch)
            c.set_source_rgba(*hexc("#f08f94"))
            c.fill()
        else:
            st.smile(c, 0, 12, 21, col=hexc("#14333f"), k=happy)
        c.restore()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


_SHAPE = {}


def draw_sister(c, x, y, s=1.0, ang=0.0, glow=0.0, seed=0, phase=0.0, tail=True, halo=False, alpha=1.0):
    """One of the crowd: same body, no face. Every seed has its own length and bend."""
    if seed not in _SHAPE:
        r = rng(9000 + seed)
        half, bend = r.uniform(88, 108), r.uniform(0.15, 0.42) * r.choice((1, 1, -1))
        _SHAPE[seed] = (half, bend, _poly(_outline(half, R * 0.96, bend, n=14)), _arc(-half + 10, bend, half), r.uniform(0, TAU),
                        [(r.uniform(-64, 64), r.uniform(-26, 26), r.uniform(2.5, 4.5)) for _ in range(9)])
    half, bend, body, root, ph, grains = _SHAPE[seed]
    g_ = clamp(glow)
    pal = _mix_pal(g_)
    c.save()
    c.translate(x, y)
    c.rotate(ang + 0.07 * math.sin(phase * 1.2 + ph))
    c.scale(s, s)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    if halo and g_ > 0:
        halo_light(c, 0, 0, 200, 0.7 * g_ * alpha)
    if alpha < 1:
        c.push_group()
    if tail:
        for i in range(3):
            x0, y0, a = root
            for j in range(13):
                u = j / 12
                px, py = rot_pt(-96 * u, (i - 1) * (3 + 15 * u) + 8 * min(1, 2 * u) * math.sin(u * 8 - phase * 5 + i * 0.7 + ph), a)
                (c.line_to if j else c.move_to)(x0 + px, y0 + py)
            c.set_source_rgba(*mix(pal.dark, pal.light, 0.25 + 0.4 * g_)[:3], 0.9)
            c.set_line_width(3.6)
            c.stroke()
    body(c)
    g = cairo.RadialGradient(-12, -16, 6, 0, 2, 108)
    g.add_color_stop_rgba(0, *mix(mix(pal.light, pal.base, 0.35), (0.97, 1, 0.99, 1), g_ * 0.9))
    g.add_color_stop_rgba(0.55, *pal.base)
    g.add_color_stop_rgba(1, *pal.dark)
    c.set_source(g)
    c.fill_preserve()
    c.set_source_rgba(*pal.line[:3], 0.9)
    c.set_line_width(4.2)
    c.stroke()
    for gx, gy, gr in grains:
        c.arc(gx, gy, gr, 0, TAU)
        c.set_source_rgba(*mix(pal.dark, (1, 1, 1, 1), g_)[:3], 0.55)
        c.fill()
    if alpha < 1:
        c.pop_group_to_source()
        c.paint_with_alpha(alpha)
    c.restore()
