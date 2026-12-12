"""TILLY, the flamingo tapeworm ("she", really both male and female). *Flamingolepis liguloides*.
Hatches inside a brine shrimp (Pepper), grows up inside a flamingo (Lychee). Patient, cosy, a good planner.

Must-haves (Schuster 2019, quoting the original descriptions): a small round head with four suckers and a crown of
EIGHT slim hooks; a long flat ribbon of very short, very wide segments; 4-7.5 cm long, 2 mm wide. The face always sits
under the crown (owner, e010: hooks at the side made the face look like it was on the back of her head).
TRUE SIZES: resting young ~0.5 mm, about 1/20 of Pepper's length -> IN_PEPPER; grown up she is a thread inside Lychee.
Show her tiny in place and use the magnifying glass (kit.lens) for her face.

draw(c, st, pts, size, ...)       the grown-up worm along a polyline (pts[0] = head)
draw_head(c, st, x, y, ang, s)    the head; the crown points along -x after rotation by ang
draw_young(c, st, x, y, s, ...)   the resting young worm inside the shrimp: a plump oval with a little tail
draw_larva(c, st, x, y, s, ...)   just hatched: a tiny ball with six small hooks
draw_egg(c, st, x, y, s, ...)     the egg (crack 0..1 opens it)
smooth(pts)                       a smooth, evenly spaced path through a few points, for draw()
"""
import math

from engine.core import Palette, clamp, ease, ellipse, hexc, lerp, smooth_path
from characters.noodle import _at, _cum

NAME = "Tilly"
SPECIES = "tapeworm"
BODY = Palette("#ffe06a", "#fff6c4", "#f0b840", "#85602a")
HOOK = hexc("#8a5a2c")
EGG = hexc("#c98f4a")
IN_PEPPER = 0.2          # draw_young scale in Pepper's body coordinates = true size


def _even(pts, n):
    """The same path as n + 1 evenly spaced points."""
    cum = _cum(pts)
    return [_at(pts, cum, cum[-1] * k / n)[:2] for k in range(n + 1)]


def smooth(pts, step=6.0):
    """A smooth curve through a few points, as evenly spaced points (a path for draw())."""
    import cairo
    cc = cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32, 4, 4))
    smooth_path(cc, pts)
    flat = [q for _, q in cc.copy_path_flat() if q]
    cum = _cum(flat)
    n = max(2, int(cum[-1] / step))
    return [_at(flat, cum, cum[-1] * k / n)[:2] for k in range(n + 1)]


def _face(c, st, x, y, r, blink, happy, look=(0.0, 0.0)):
    if not st.faces:
        return
    for d in (-1, 1):
        st.eye(c, x + d * r * 0.42, y - r * 0.08, r * 0.2, 0.1 if blink else 1.0, look)
        st.blush(c, x + d * r * 0.68, y + r * 0.28, r * 0.17, 0.5)
    st.smile(c, x, y + r * 0.2, r * 0.36, BODY.line, k=0.9 + 0.5 * happy)


def _hook(c, w, ln=12.0, curl=1.0):
    """One slim hook: straight out along -x, its point curling back outward (toward -y)."""
    c.move_to(0, 0)
    c.curve_to(-ln * 0.5, 1, -ln, 0, -ln, -ln * 0.42 * curl)
    c.curve_to(-ln, -ln * 0.62 * curl, -ln * 0.8, -ln * 0.7 * curl, -ln * 0.62, -ln * 0.62 * curl)
    c.set_source_rgba(*HOOK)
    c.set_line_width(w)
    c.set_line_cap(1)
    c.stroke()


def _crown(c, x, r, w, ln):
    """Eight hooks in a little crown around the tip at (x, 0), pointing along -x."""
    for k in range(8):
        u = (k - 3.5) / 3.5
        c.save()
        c.translate(x, u * r)
        c.rotate(-u * 0.75)
        if u > 0:
            c.scale(1, -1)
        _hook(c, w, ln, 0.45 + 0.55 * abs(u))      # the middle ones curl less, so the crown has no parting
        c.restore()


def draw_head(c, st, x, y, ang, s, alpha=1.0, blink=False, happy=0.4):
    """Head radius 17 * s. The crown sits on TOP of the face (the tip end) and turns with it, so pose her head-up."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    _crown(c, -20, 5.0, 1.9, 8.5)
    st.ellipse(c, -16, 0, 7, 7.5, 0.0, BODY, seed=801)              # the short knob that carries the hooks
    st.ellipse(c, 0, 0, 17, 17.5, 0.0, BODY, seed=802)
    for d in (-1, 1):                                               # two of her four suckers, up at the temples
        ellipse(c, -7, d * 12.5, 4.6, 3.2, d * 0.5)
        c.set_source_rgba(*BODY.light[:3], 1)
        c.fill_preserve()
        c.set_source_rgba(*BODY.dark[:3], 0.9)
        c.set_line_width(1.1)
        c.stroke()
    ellipse(c, 3, 0, 11.5, 12.5)                                    # a lighter face, bright in the watercolor look
    c.set_source_rgba(*BODY.light[:3], 0.6)
    c.fill()
    c.translate(3, 0)
    c.rotate(-math.pi / 2)                                          # forehead toward the hooks
    _face(c, st, 0, 0, 15, blink, happy)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def draw(c, st, pts, size=1.0, alpha=1.0, blink=False, happy=0.4, width=23.0):
    """The grown-up worm: one long flat ribbon, thread-thin at the neck, of very short, wide segments.
    Real ones are 4-7.5 cm long and 2 mm wide, with a head about a quarter of that width; the head here is drawn
    larger so the face can be read, but it stays narrower than the body."""
    pts = _even(pts, 420)
    cum = _cum(pts)
    total = cum[-1]
    n = max(6, int(total / (8.5 * size)))
    left, right, joints = [], [], []
    for k in range(n):
        for e, wide in ((0.02, 0.93), (0.96, 1.05)):      # each segment flares a little toward its back edge
            u = (k + e) / n
            x, y, a = _at(pts, cum, u * total)
            w = width * size * lerp(0.2, 1.0, ease(clamp(u * 1.6))) * wide * (1 - 0.45 * clamp((u - 0.95) / 0.05) ** 2)
            nx, ny = -math.sin(a), math.cos(a)
            left.append((x + nx * w, y + ny * w))
            right.append((x - nx * w, y - ny * w))
            if e > 0.5 and k < n - 1:
                joints.append((left[-1], (x + math.cos(a) * 1.5 * size, y + math.sin(a) * 1.5 * size), right[-1]))

    def ribbon(cc):
        cc.move_to(*left[0])
        for p in left[1:] + right[::-1]:
            cc.line_to(*p)
        cc.close_path()

    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    c.push_group()
    st.fill_only(c, ribbon, BODY, cx, cy, max(max(xs) - min(xs), max(ys) - min(ys)) / 2 + 20, seed=810)
    c.save()
    ribbon(c)
    c.clip()
    smooth_path(c, pts[60:])                    # a soft band of light down the middle
    c.set_source_rgba(*BODY.light[:3], 0.5)
    c.set_line_width(15 * size)
    c.stroke()
    c.restore()
    for q in joints:
        st.line(c, q, 1.2 * size, BODY.line, 0.42)
    ribbon(c)
    c.set_source_rgba(*(getattr(st, "ink", BODY.line)[:3]), 0.85)
    c.set_line_width(2.0 * size)
    c.set_line_join(1)
    c.stroke()
    x0, y0 = pts[0]
    x1, y1 = pts[10]
    draw_head(c, st, x0, y0, math.atan2(y1 - y0, x1 - x0), size, blink=blink, happy=happy)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)


def draw_young(c, st, x, y, s, phase=0.0, ang=0.0, alpha=1.0, blink=False, happy=0.4, look=(0.0, 0.0)):
    """The resting young worm (body radius ~40 at s = 1), head tucked inside, short tail behind."""
    br = 1 + 0.025 * math.sin(phase * 2)
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    w = 5 * math.sin(phase * 1.6)

    def tail(cc):
        cc.move_to(-39, -12)
        cc.curve_to(-52, -9, -62, -8 + w, -82, -2 + w)
        cc.curve_to(-64, 10 + w, -52, 13, -39, 14)
        cc.close_path()
    st.part(c, tail, BODY, -54, 3, 34, seed=821)
    st.ellipse(c, 0, 0, 43 * br, 35 / br, 0.0, BODY, seed=820)
    ellipse(c, 2, 0, 31 * br, 25 / br)          # the folded-in pocket around her head
    c.set_source_rgba(*BODY.light[:3], 0.75)
    c.fill_preserve()
    c.set_source_rgba(*BODY.dark[:3], 0.55)
    c.set_line_width(1.6)
    c.stroke()
    c.save()                                    # her crown of eight hooks, folded up above the face, waiting
    c.translate(2, 4)
    c.rotate(math.pi / 2 - ang)
    _crown(c, -13, 7.5, 1.8, 8)
    c.restore()
    c.save()
    c.translate(2, 3)
    c.rotate(-ang)
    _face(c, st, 0, 0, 24, blink, happy, look)
    c.restore()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def draw_larva(c, st, x, y, s, phase=0.0, ang=0.0, alpha=1.0, blink=False):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    c.rotate(-ang)
    for k in range(6):                          # three pairs of tiny hooks, on top like a tuft
        u = (k - 2.5) / 2.5
        c.save()
        c.translate(u * 9, -17 + abs(u) * 3)
        c.rotate(math.pi / 2 + u * 0.6 + 0.1 * math.sin(phase * 5 + k))
        if u > 0:
            c.scale(1, -1)
        _hook(c, 2.2, 9)
        c.restore()
    k = 0.05 * math.sin(phase * 4)
    st.ellipse(c, 0, 0, 23 * (1 + k), 20 * (1 - k), 0.0, BODY, seed=830)
    _face(c, st, 0, 1, 18, blink, 0.5)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def draw_egg(c, st, x, y, s, ang=0.0, alpha=1.0, crack=0.0, baby=True):
    """A round egg (radius ~24 at s = 1): clear outer shell, amber inner ball holding the larva."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    ellipse(c, 0, 0, 26, 24)
    c.set_source_rgba(*hexc("#fff4d8")[:3], 0.6)
    c.fill_preserve()
    c.set_source_rgba(*HOOK[:3], 0.85)
    c.set_line_width(2)
    c.stroke()
    for d in ((-1, 1) if crack > 0 else (0,)):  # the inner shell parts into two halves
        c.save()
        c.translate(d * crack * 14, 0)
        c.rotate(d * crack * 0.5)
        if d:
            c.rectangle(0 if d > 0 else -40, -40, 40, 80)
            c.clip()
        ellipse(c, 0, 0, 17, 16)
        c.set_source_rgba(*EGG[:3], 0.85)
        c.fill_preserve()
        c.set_source_rgba(*HOOK[:3], 0.9)
        c.set_line_width(2)
        c.stroke()
        c.restore()
    if baby:
        draw_larva(c, st, 0, 0, 0.5, alpha=0.95)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()
