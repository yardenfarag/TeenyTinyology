"""CHESTNUT — an eastern screech owl (Megascops asio, female). Warm grey-brown like the bark she sleeps against, chestnut
streaks, two ear tufts, big yellow eyes. Busy, serious, slightly cross-looking, a good mother.

Must-haves (checked against nine photos of the species):
  1. Head as wide as the body, no neck, flat between the tufts. Tufts stand at the corners and lean outwards (`tuft` 0 flat .. 1 up).
  2. Two pale face discs, each with a dark rim on the OUTER side only.
  3. Pale brows in a V from the beak up to the tufts: they give the stern look.
  4. Yellow eyes, big black pupils, a dark lid line. Small, pale, hooked beak with bristly feathers round its base.
  5. Breast like tree bark: pale feathers, each with a dark streak and thin cross bars.
  6. A slanting row of white spots on each shoulder; barred flight feathers; short tail.
  7. Feathered legs, thick toes with dark claws.
  8. Broad, round, barred wings; silent flight.

draw(c, st, x, y, s, ...)   seen from the front; (x, y) = the perch or floor between her feet. She is 425 units tall with her tufts:
   1 unit = 0.5 mm (about 20 cm tall). Ramen (20 cm) is 400 units long and 9 thick on the same scale.
   head = (dx, dy) head moved, yaw / pitch / roll of the head (radians, yaw + = to the right of the picture, pitch + = down),
   turn -1..1 body turned, look, blink 0..1, gape 0..1, tuft, fluff 0..1 (settled on the chicks), tail, legs, squash (sx, sy),
   back(c) / hold(c): things held in the beak, drawn behind / in front of it, origin at the beak's tip;
   juv 0..1 = a young bird in its second, finely barred down (Mallow when she leaves the nest)
fly(c, st, x, y, s, beat, ...) in the air, towards us; (x, y) = the middle of her body; beat = wing cycle in turns
beak_world(x, y, s, head=, yaw=, pitch=, roll=) and fly_beak(...)   world points of the beak's tip
"""
import math

import cairo

from characters.papaya import _ccw, _fill, _lin, _path, _rad, _rot, _spline, _stroke, _tube
from engine.core import TAU, clamp, ease, hexc, lerp, mix, rng

NAME = "Chestnut"
SPECIES = "screech owl"

INK = hexc("#2b1c16")
BASE = hexc("#a98263")            # warm grey-brown
BASE_L = hexc("#d3b697")
BASE_D = hexc("#74523c")
RUST = hexc("#a9623a")            # chestnut streaks
CREAM = hexc("#f4e8d6")
DARK = hexc("#40291f")
DISC = hexc("#dcc6ad")
IRIS = hexc("#f6cf3f")
IRIS_D = hexc("#d58f1c")
BILL = hexc("#d9d5a8")
BILL_D = hexc("#8d8b62")
TOE = hexc("#d9b9a3")
CLAW = hexc("#3a2d2a")
JUV = hexc("#b9a897")             # the young bird's grey down
JUV_L = hexc("#ece2d4")
JUV_D = hexc("#7d6a5b")

RX, RY = 99.0, 82.0
HEAD = (0.0, -286.0)
BEAK_EL, BEAK_LEN = -0.10, 35.0


def _pal(juv):
    """Colours for the grown bird (0) or the downy young one (1)."""
    return dict(base=mix(BASE, JUV, juv), light=mix(BASE_L, JUV_L, juv), dark=mix(BASE_D, JUV_D, juv), streak=mix(DARK, JUV_D, juv),
                rust=mix(RUST, JUV_D, juv), disc=mix(DISC, hexc("#cdbfb0"), juv))


# ================================================================ head
class _Face:
    """Points on the round head: az (+ = picture right), el (+ = up)."""

    def __init__(self, yaw, pitch):
        self.yaw, self.pitch = yaw, pitch

    def __call__(self, az, el, out=1.0):
        e = el - self.pitch
        return RX * out * math.sin(az + self.yaw) * math.cos(e * 0.9), -RY * out * math.sin(e)

    def depth(self, az, el=0.0):
        return math.cos(az + self.yaw) * math.cos(el - self.pitch)


def _head_outline(yaw, pitch, tuft, juv):
    """Skull and tufts in one line."""
    sh, up = 10 * yaw, -8 * pitch
    skull = [(0, -70), (34, -71), (66, -62), (89, -36), (99, 2), (92, 40), (66, 68), (30, 81), (0, 84)]
    pts = [(x, y) for x, y in skull] + [(-x, y) for x, y in skull[-2:0:-1]]
    out = [_spline(pts, 6, closed=True)]
    for sg in (-1, 1):
        k = lerp(0.12, 1.0, tuft) * lerp(1.0, 0.45, juv)
        bx = sg * 62 + sh * 1.6
        side = 1 - 0.18 * sg * yaw
        tip = (bx + sg * lerp(44, 37, k) * side, -52 - 60 * k + up)
        out.append([(bx - sg * 34, -56), (bx - sg * 14, -66 - 8 * k), (bx - sg * 1, -67 - 24 * k + up), (bx + sg * 4, -62 - 22 * k + up),
                    (bx + sg * 17 * side, -60 - 44 * k + up), (bx + sg * 20 * side, -55 - 38 * k + up), tip,
                    (bx + sg * 40 * side, -44 - 34 * k + up), (bx + sg * 45 * side, -38 - 26 * k + up), (bx + sg * 35 * side, -26 - 10 * k), (bx + sg * 33, -6), (bx, -18)])
    return [_ccw(p) for p in out]


def _union(c, parts):
    for p in parts:
        _path(c, _ccw(p))


def _eye(c, f, sg, look, blink, r=22.0):
    az, el = 0.43 * sg, 0.12
    x, y = f(az, el)
    d = clamp((f.depth(az) + 0.05) / 0.85)
    if d <= 0.08:
        return
    c.save()
    c.translate(x, y)
    c.scale(lerp(0.45, 1.0, d), 1)
    c.arc(0, 0, r * 1.22, 0, TAU)                             # dark lid ring
    c.set_source_rgba(*DARK[:3], 0.95)
    c.fill()
    if blink > 0.75:
        c.arc(0, 0, r * 1.12, 0, TAU)
        c.set_source_rgba(*mix(DISC, BASE, 0.45)[:3], 1)
        c.fill()
        c.arc(0, -r * 0.45, r * 1.05, 0.35, math.pi - 0.35)
        c.set_source_rgba(*DARK[:3], 1)
        c.set_line_width(4)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()
        c.restore()
        return
    c.save()
    c.arc(0, 0, r, 0, TAU)
    c.clip()
    c.set_source(_rad(-3, -4, 2, r * 1.1, [(0, hexc("#ffe58a"), 1), (0.6, IRIS, 1), (1, IRIS_D, 1)]))
    c.paint()
    px, py = look[0] * 4.5, look[1] * 4.5
    c.arc(px, py, r * 0.60, 0, TAU)
    c.set_source_rgba(0.07, 0.04, 0.03, 1)
    c.fill()
    c.arc(px - 5.5, py - 6.5, r * 0.23, 0, TAU)
    c.set_source_rgba(1, 1, 1, 0.97)
    c.fill()
    c.arc(px + 5.5, py + 6, r * 0.10, 0, TAU)
    c.set_source_rgba(1, 1, 1, 0.75)
    c.fill()
    lid = -r + 2 * r * blink                                  # upper lid: a little lowered, owls look stern
    c.rectangle(-r, -r - 4, 2 * r, lid + r + 4)
    c.set_source_rgba(*mix(DISC, BASE, 0.55)[:3], 1)
    c.fill()
    c.move_to(-r, lid)
    c.line_to(r, lid)
    c.set_source_rgba(*DARK[:3], 1)
    c.set_line_width(3)
    c.stroke()
    c.restore()
    c.restore()


def _bill(c, f, gape, part="all"):
    """Short hooked beak; returns its tip."""
    x, y = f(0.0, BEAK_EL)
    lean = 13 * math.sin(f.yaw)
    tip = (x + lean, y + BEAK_LEN - 6 * f.pitch)
    if part == "none":
        return tip
    if gape > 0.02:
        g = 17 * gape
        low = _spline([(x - 10, y + 10), (x - 8 + lean * 0.6, y + 22 + g), (x + lean * 0.8, y + 29 + g), (x + 8 + lean * 0.6, y + 22 + g), (x + 10, y + 10)], 5, closed=True)
        _stroke(c, low, 5, INK, 0.95, close=True)
        _fill(c, low, hexc("#d98f86"))
    up = _spline([(x - 3, y - 17), (x - 13, y - 2), (x - 11 + lean * 0.5, y + 16), (tip[0] - 2, tip[1] - 3), tip, (x + 10 + lean * 0.75, y + 17), (x + 13, y - 2), (x + 3, y - 17)], 6, closed=True)
    _stroke(c, up, 5, INK, 0.95, close=True)
    _path(c, up)
    c.set_source(_lin((x - 13, y), (x + 13, y + 6), [(0, hexc("#f2efcd"), 1), (0.5, BILL, 1), (1, BILL_D, 1)]))
    c.fill()
    return tip


def _head(c, yaw=0.0, pitch=0.0, look=(0, 0), blink=0.0, gape=0.0, tuft=1.0, juv=0.0, hold=None, back=None, phase=0.0, outline=True):
    """Draws the head round (0, 0)."""
    f = _Face(yaw, pitch)
    p = _pal(juv)
    parts = _head_outline(yaw, pitch, tuft, juv)
    if outline:
        for q in parts:
            _stroke(c, q, 8.5, INK, 1, close=True)
    c.save()
    _union(c, parts)
    c.clip()
    c.set_source(_lin((0, -120), (0, 86), [(0, mix(p["base"], p["dark"], 0.15), 1), (0.5, p["base"], 1), (1, mix(p["base"], p["light"], 0.35), 1)]))
    c.paint()
    r = rng(9)
    for i in range(80):                                       # crown: short dark dashes fanning up from the brow
        az, el = r.uniform(-1.2, 1.2), r.uniform(0.35, 1.45)
        if f.depth(az) < 0.1:
            continue
        x, y = f(az, el)
        ln = r.uniform(8, 18)
        a = -math.pi / 2 + 0.75 * math.sin(az)
        col = p["streak"] if i % 3 == 0 else (p["light"] if i % 3 == 1 else p["rust"])
        _stroke(c, [(x, y), (x + ln * math.cos(a), y + ln * math.sin(a))], r.uniform(2, 4.5), col, 0.55)
    for i in range(110):                                      # the side of her head, seen when she turns away
        az, el = r.choice((-1, 1)) * r.uniform(0.95, 2.6), r.uniform(-1.1, 0.5)
        if f.depth(az) < 0.0:
            continue
        x, y = f(az, el)
        _stroke(c, [(x, y), (x - 9 * math.copysign(1, math.sin(az + yaw)) * 0.4, y + r.uniform(8, 15))], r.uniform(2, 4.5), (p["streak"], p["light"], p["rust"])[i % 3], 0.40)
    for sg in (-1, 1):                                        # tufts: dark outer edge, rusty middle
        bx = sg * 62 + 16 * yaw
        k = lerp(0.12, 1.0, tuft) * lerp(1.0, 0.45, juv)
        for j in range(6):
            u = j / 5
            _stroke(c, [(bx + sg * (-16 + 40 * u), -44), (bx + sg * (6 + 32 * u), -56 - 46 * k * (1 - 0.30 * abs(u - 0.6)))], 5.5, (p["light"], p["rust"], p["base"], p["rust"], p["streak"], p["streak"])[j], 0.75)
    for sg in (-1, 1):                                        # the face discs
        az = 0.47 * sg
        d = f.depth(az)
        if d < 0.1:
            continue
        x, y = f(az, 0.02)
        w = lerp(0.35, 1.0, clamp(d / 0.9))
        c.save()
        c.translate(x, y)
        c.scale(w, 1)
        rim = [(sg * 49 * math.cos(a) - sg * 2, 4 + 55 * math.sin(a)) for a in [lerp(-1.05, 1.25, j / 16) for j in range(17)]]
        _stroke(c, rim, 15, p["streak"], 0.92)
        c.set_source(_rad(0, 0, 5, 53, [(0, mix(p["disc"], CREAM, 0.45), 1), (0.75, p["disc"], 1), (1, mix(p["disc"], p["base"], 0.45), 1)]))
        c.save()
        c.scale(1, 1.1)
        c.arc(0, 2, 48, 0, TAU)
        c.restore()
        c.fill()
        for j in range(30):                                   # fine feather rays
            a = TAU * j / 30
            _stroke(c, [(29 * math.cos(a), 2 + 29 * math.sin(a)), (45 * math.cos(a + 0.10), 2 + 49 * math.sin(a + 0.10))], 2.0, p["dark"] if j % 2 else CREAM, 0.32)
        c.restore()
    for sg in (-1, 1):                                        # pale brows: a V from the beak to the tufts
        pts = [f(0.07 * sg, -0.02), f(0.17 * sg, 0.25), f(0.36 * sg, 0.50), f(0.66 * sg, 0.73)]
        q = _spline(pts, 6)
        n = len(q)
        _fill(c, _tube(q, [lerp(8, 15, math.sin(math.pi * min(1, 1.15 * i / n))) * (1 - 0.75 * max(0, i / n - 0.75) / 0.25) for i in range(n)]), mix(CREAM, p["light"], 0.35 * juv), 0.96)
        for j in range(3, n - 2, 2):
            _stroke(c, [(q[j][0], q[j][1] + 5), (q[j][0] + sg * 5, q[j][1] - 8)], 1.8, p["dark"], 0.30)
    x0, y0 = f(0, 0.62)
    for j in range(-2, 3):                                    # rusty dashes between the brows
        _stroke(c, [(x0 * 0.8 + 6 * j, y0 + 12), (x0 * 0.8 + 11 * j, y0 - 16)], 4.5, p["rust"] if j % 2 else p["streak"], 0.65)
    x0, y0 = f(0, -0.62)
    for j in range(-6, 7):                                    # chin: soft pale bristles under the beak
        _stroke(c, [(x0 + 5 * j, y0 - 14 + abs(j)), (x0 + 8 * j, y0 + 12 - abs(j))], 4, CREAM if j % 2 else p["disc"], 0.7)
    c.set_source(_lin((0, 20), (0, 90), [(0, DARK, 0.0), (1, DARK, 0.28)]))
    c.paint()
    c.restore()
    for sg in (-1, 1):
        _eye(c, f, sg, look, max(0.05, blink))
    tip = _bill(c, f, gape, "none")
    if back:
        c.save()
        c.translate(*tip)
        back(c)
        c.restore()
    x, y = f(0, BEAK_EL)
    for sg in (-1, 1):                                        # bristles round the beak's base, under its outline
        for j in range(5):
            _stroke(c, [(x + sg * 3, y - 14 + 2 * j), (x + sg * (13 + 1.5 * j), y + 1 + 5 * j)], 2.6, CREAM if j % 2 else p["disc"], 0.95)
    _bill(c, f, gape)
    if hold:
        c.save()
        c.translate(*tip)
        hold(c)
        c.restore()


def _tip(yaw, pitch):
    f = _Face(yaw, pitch)
    x, y = f(0.0, BEAK_EL)
    return x + 13 * math.sin(yaw), y + BEAK_LEN - 6 * pitch


def beak_world(x, y, s, head=(0, 0), yaw=0.0, pitch=0.0, roll=0.0):
    tx, ty = _rot(_tip(yaw, pitch), roll)
    return x + s * (HEAD[0] + head[0] + tx), y + s * (HEAD[1] + head[1] + ty)


# ================================================================ feathers
def _breast(c, p, cx, x_w, y0, y1, seed, juv, phase=0.0):
    """Rows of soft pale feathers, each with a dark streak and thin cross bars; the young bird has plain cross bars."""
    r = rng(seed)
    rows = int((y1 - y0) / 21)
    for row in range(rows, -1, -1):                           # the upper ones lie over the lower ones
        y = y0 + (y1 - y0) * row / rows
        n = 7
        for i in range(-n, n + 1):
            x = cx + (i + 0.5 * (row % 2)) * 21 + r.uniform(-4, 4)
            yy = y + r.uniform(-3, 3)
            tone = r.random()
            if abs(x - cx) > x_w(yy) + 14:
                continue
            w, ln = 14.5, r.uniform(33, 41)
            a = 0.16 * clamp((x - cx) / 80, -1, 1)
            col = mix(mix(CREAM, p["light"], 0.25 + 0.5 * tone), p["base"], 0.30 * abs(x - cx) / 90)
            c.save()
            c.translate(x, yy)
            c.rotate(-a)
            c.move_to(-w, 0)
            c.curve_to(-w, ln * 0.6, -w * 0.4, ln, 0, ln * 1.04)
            c.curve_to(w * 0.4, ln, w, ln * 0.6, w, 0)
            c.close_path()
            c.set_source_rgba(*col[:3], 0.97)
            c.fill_preserve()
            c.set_source_rgba(*p["dark"][:3], 0.26)
            c.set_line_width(1.5)
            c.stroke()
            if juv < 0.5:
                q = [(0, 2), (r.uniform(-1, 1), ln * 0.5), (0, ln * 0.96)]
                _fill(c, _tube(_spline(q, 4), [lerp(0.8, 4.2 if tone > 0.5 else 2.6, math.sin(math.pi * min(1, 0.15 + 0.75 * j / 8))) for j in range(9)]), DARK if tone > 0.22 else RUST, 0.80)
                for k in ((0.42, 0.70) if tone > 0.3 else (0.6,)):
                    _stroke(c, [(-w * 0.70, ln * k - 1), (-w * 0.3, ln * k + 1), (0, ln * k), (w * 0.3, ln * k + 1.5), (w * 0.70, ln * k - 1)], 1.7, mix(DARK, RUST, 0.4), 0.50)
            else:
                for k in (0.40, 0.72):
                    _stroke(c, [(-w * 0.8, ln * k - 1), (0, ln * k + 2), (w * 0.8, ln * k - 1)], 2.8, JUV_D, 0.50)
            c.restore()


def _feather(c, x, y, a, ln, w, col, bars=0, bar=CREAM, ink=0.75):
    """One long flight feather from (x, y) along angle a."""
    c.save()
    c.translate(x, y)
    c.rotate(a)
    c.move_to(0, -w * 0.45)
    c.curve_to(ln * 0.4, -w, ln * 0.9, -w, ln, 0)
    c.curve_to(ln * 0.9, w, ln * 0.4, w, 0, w * 0.45)
    c.close_path()
    c.set_source_rgba(*INK[:3], ink)
    c.set_line_width(4.5)
    c.stroke_preserve()
    c.set_source_rgba(*col[:3], 1)
    c.fill_preserve()
    if bars:
        c.save()
        c.clip()
        for i in range(bars):
            u = ln * (0.30 + 0.66 * i / bars)
            _stroke(c, [(u - 4, -w), (u + 3, 0), (u - 4, w)], ln * 0.055, bar, 0.80)
        c.restore()
    c.new_path()
    _stroke(c, [(0, 0), (ln * 0.92, 0)], 1.6, INK, 0.4)
    c.restore()


def _folded_wing(c, p, sg, turn, juv, lift=0.0):
    """A wing at rest along the side of the body."""
    k = 1 - 0.30 * turn * sg
    ox = sg * 98 + 6 * turn

    def P(x, y):
        return ox + sg * (x - 98) * k + sg * lift * 26 * clamp((y + 240) / 200), y - lift * 10
    out = _spline([P(64, -240), P(90, -252), P(114, -212), P(121, -150), P(110, -84), P(88, -20), P(75, 4), P(70, -26), P(73, -84), P(68, -150)], 6, closed=True)
    m = len(out)
    _stroke(c, out[:int(m * 0.62)], 8.5, INK, 1)              # the outer edge; the inner one melts into the breast
    _stroke(c, out[int(m * 0.58):], 4, INK, 0.55)
    c.save()
    _path(c, out)
    c.clip()
    c.set_source(_lin(P(64, 0), P(122, 0), [(0, p["base"], 1), (1, p["dark"], 1)]))
    c.paint()
    for i in range(5):                                        # long flight feathers, barred
        x, y = P(106 - 8 * i, -112 + 8 * i)
        a = math.pi / 2 + sg * (0.22 - 0.02 * i)
        _feather(c, x, y, a, 126 - 10 * i, 10, mix(p["dark"], p["base"], 0.2 + 0.1 * (i % 2)), bars=5, bar=p["light"], ink=0.6)
    r = rng(31)
    for row in range(6):                                      # shorter feathers above them, with dark hearts
        for i in range(5):
            x, y = P(66 + 12 * i + 6 * (row % 2), -116 - 21 * row)
            c.save()
            c.translate(x + r.uniform(-2, 2), y)
            c.rotate(sg * -0.12)
            c.move_to(-9, -6)
            c.curve_to(-9, 14, -4, 22, 0, 23)
            c.curve_to(4, 22, 9, 14, 9, -6)
            c.close_path()
            c.set_source_rgba(*mix(p["base"], p["light"], r.uniform(0.0, 0.45))[:3], 1)
            c.fill_preserve()
            c.set_source_rgba(*p["dark"][:3], 0.5)
            c.set_line_width(1.8)
            c.stroke()
            _stroke(c, [(0, -2), (0, 16)], 4, p["streak"] if (i + row) % 2 else p["rust"], 0.65)
            c.restore()
    if juv < 0.6:
        for i in range(6):                                    # the slanting row of white shoulder spots
            x, y = P(74 + 5.0 * i, -206 + 23 * i)
            c.save()
            c.translate(x, y)
            c.rotate(sg * -0.35)
            c.scale(1, 1.7)
            c.arc(0, 0, 7.6, 0, TAU)
            c.set_source_rgba(*DARK[:3], 0.6)
            c.fill()
            c.arc(0, -0.8, 6.0, 0, TAU)
            c.set_source_rgba(*CREAM[:3], 1)
            c.fill()
            c.restore()
    c.restore()


def _foot(c, x, y, sg, curl=0.0, k=1.0):
    """Thick toes with dark claws: two in front, one turned out."""
    for a, ln in ((sg * 0.95, 23), (-sg * 0.34, 27), (sg * 0.26, 29)):
        dx, dy = math.sin(a) * ln * k, (math.cos(a) * 9 + 5 + 9 * curl) * k
        pts = [(x, y - 10), (x + dx * 0.55, y - 4 + dy * 0.2), (x + dx, y + dy - 4)]
        q = _spline(pts, 5)
        cx, cy = q[-1]
        _stroke(c, [(cx, cy - 1), (cx + math.sin(a) * 6, cy + 6), (cx + math.sin(a) * 5, cy + 12)], 6.0, CLAW, 1)
        _stroke(c, q, 17 * k, INK, 1)
        _stroke(c, q, 11 * k, TOE, 1)
        for j in (4, 7):
            _stroke(c, [(q[j][0] - 4, q[j][1] + 1), (q[j][0] + 4, q[j][1] + 1)], 1.6, hexc("#a88371"), 0.7)


# ================================================================ the whole bird
def draw(c, st, x, y, s, head=(0.0, 0.0), yaw=0.0, pitch=0.0, roll=0.0, turn=0.0, look=(0.0, 0.0), blink=0.0, gape=0.0, tuft=1.0, fluff=0.0,
         tail=0.0, legs=1.0, lift=0.0, sq=(1.0, 1.0), back=None, hold=None, phase=0.0, juv=0.0, shadow=0.25, alpha=1.0):
    p = _pal(juv)
    br = math.sin(phase * 1.9)
    wide = 1 + 0.17 * fluff + 0.008 * br + 0.06 * juv
    c.save()
    if alpha < 1:
        c.push_group()
    c.translate(x, y)
    c.scale(s * sq[0], s * sq[1])
    if shadow > 0:
        c.save()
        c.translate(0, 8)
        c.scale(1, 0.13)
        c.set_source(_rad(0, 0, 0, 165 * wide, [(0, (0.08, 0.04, 0.03), shadow), (1, (0.08, 0.04, 0.03), 0)]))
        c.arc(0, 0, 165 * wide, 0, TAU)
        c.fill()
        c.restore()
    if tail > 0:                                              # short square tail, below the perch
        for i in range(-2, 3):
            _feather(c, i * 12, -46, math.pi / 2 - 0.05 * i, 118 * tail, 13, mix(p["dark"], p["base"], 0.3), bars=5, bar=p["light"])
    low = 30 * fluff
    body = _spline([(wide * a, b + (low if b > -120 else 0)) for a, b in ((0, -262), (66, -262), (102, -226), (110, -164), (98, -98), (70, -44), (32, -19), (0, -14),
                   (-32, -19), (-70, -44), (-98, -98), (-110, -164), (-102, -226), (-66, -262))], 6, closed=True)
    if legs > 0:
        for sg in (-1, 1):                                    # feathered legs
            lx = sg * 33 + 6 * turn
            q = _spline([(lx - 25, -54), (lx - 20, -24), (lx - 12, -9), (lx + 12, -9), (lx + 20, -24), (lx + 25, -54)], 5, closed=True)
            _foot(c, lx, 0, sg)
            _stroke(c, q, 7, INK, 1, close=True)
            _fill(c, q, mix(CREAM, p["light"], 0.35))
            for j in range(-3, 4):
                _stroke(c, [(lx + 5.5 * j, -34), (lx + 4 * j, -13)], 2, p["dark"], 0.35)
    _stroke(c, body, 8.5, INK, 1, close=True)
    c.save()
    _path(c, body)
    c.clip()
    c.set_source_rgba(*p["light"][:3], 1)
    c.paint()

    def x_w(yy):
        return 100 * wide
    _breast(c, p, 9 * turn, x_w, -236, -26 + low, 77, juv)
    c.set_source(_lin((0, -120), (0, 10), [(0, DARK, 0.0), (1, DARK, 0.30)]))
    c.paint()
    c.set_source(_rad(0, -282 + head[1] * 0.7, 40, 135, [(0, DARK, 0.5), (0.65, DARK, 0.25), (1, DARK, 0.0)]))      # shade under the head
    c.paint()
    c.restore()
    c.save()
    c.scale(wide, 1)
    for sg in (-1, 1):
        _folded_wing(c, p, sg, turn, juv, lift)
    for sg in (-1, 1):                                        # loose breast feathers lying over the wing's edge
        r = rng(40 + sg)
        for j in range(11, -1, -1):
            yy, w, ln = -226 + 17.5 * j + r.uniform(-4, 4), 13, r.uniform(28, 38)
            c.save()
            c.translate(sg * (66 + 7 * math.sin(math.pi * j / 11) + r.uniform(-7, 5)) + 5 * turn, yy)
            c.rotate(-sg * r.uniform(0.05, 0.40))
            c.move_to(-w, 0)
            c.curve_to(-w, ln * 0.6, -w * 0.4, ln, 0, ln * 1.04)
            c.curve_to(w * 0.4, ln, w, ln * 0.6, w, 0)
            c.close_path()
            c.set_source_rgba(*mix(mix(CREAM, p["light"], r.uniform(0.3, 0.9)), p["base"], 0.22)[:3], 1)
            c.fill_preserve()
            c.set_source_rgba(*p["dark"][:3], 0.42)
            c.set_line_width(1.8)
            c.stroke()
            if juv < 0.5:
                _fill(c, _tube([(0, 2), (0, ln * 0.5), (0, ln * 0.95)], [0.8, r.uniform(2.4, 4.2), 0.8]), DARK if j % 3 else RUST, 0.78)
            for k in (0.42, 0.70):
                _stroke(c, [(-w * 0.7, ln * k), (w * 0.7, ln * k)], 1.8 + juv, p["dark"], 0.42)
            c.restore()
    r = rng(8)
    for j in range(26):                                       # the soft ruff under her chin: no neck
        u = (j + 0.5) / 26 * 2 - 1
        x0, y0 = 92 * u + head[0] * 0.7, -232 + 30 * (1 - u * u) + head[1] * 0.8
        ln = r.uniform(18, 30)
        _feather(c, x0, y0 - 14, math.pi / 2 - 0.5 * u, ln + 14, 9, mix(p["light"], p["base"], r.uniform(0.0, 0.7)), ink=0.22)
        _stroke(c, [(x0, y0 - 6), (x0 + 4 * u, y0 + ln * 0.8)], 2.8, p["streak"], 0.55)
    c.restore()
    c.save()
    c.translate(HEAD[0] + head[0], HEAD[1] + head[1] - 2.2 * br)
    c.rotate(roll)
    _head(c, yaw, pitch, look, blink, gape, tuft, juv, hold, back, phase)
    c.restore()
    if alpha < 1:
        c.pop_group_to_source()
        c.paint_with_alpha(alpha)
    c.restore()


# ================================================================ in the air, coming towards us
F_HEAD = (0.0, -62.0)


def fly_beak(x, y, s, bank=0.0, yaw=0.0, pitch=0.0):
    tx, ty = _tip(yaw, pitch)
    tx, ty = _rot((F_HEAD[0] + tx, F_HEAD[1] + ty), bank)
    return x + s * tx, y + s * ty


def _open_wing(c, p, sg, phi, hand):
    """phi = angle of the arm above the horizon, hand = extra angle of the outer half."""
    S = (sg * 58, -18)
    E_ = (S[0] + sg * 100 * math.cos(phi), S[1] - 100 * math.sin(phi))
    W_ = (E_[0] + sg * 86 * math.cos(phi + hand), E_[1] - 86 * math.sin(phi + hand))
    feats = []
    for i in range(9):                                        # inner wing: feathers hang back from the arm
        u = i / 8
        bx, by = (lerp(S[0], E_[0], u * 2), lerp(S[1], E_[1], u * 2)) if u < 0.5 else (lerp(E_[0], W_[0], u * 2 - 1), lerp(E_[1], W_[1], u * 2 - 1))
        a = math.pi / 2 - sg * lerp(0.0, 0.30, u) - sg * phi * 0.45 * u
        feats.append((bx, by, a, lerp(112, 150, u), 17))
    tip = phi + hand
    for i in range(8):                                        # the hand: a round fan of long feathers
        u = i / 7
        a0 = math.pi / 2 - 0.30 - phi * 0.45
        a = lerp(a0, -tip * 1.02 - 0.02, u)                   # measured for the right-hand side
        a = a if sg > 0 else math.pi - a
        feats.append((W_[0], W_[1], a, lerp(156, 176, math.sin(math.pi * (0.25 + 0.5 * u))), 18))
    for i, (bx, by, a, ln, w) in enumerate(feats):
        _feather(c, bx, by, a, ln, w, mix(p["base"], p["light"], 0.25 + 0.15 * (i % 2)), bars=6, bar=p["dark"], ink=0.9)
    for layer, (reach, w) in enumerate(((0.56, 15), (0.34, 13))):      # two rows of soft coverts over the feather roots
        for i, (bx, by, a, ln, _) in enumerate(feats):
            _feather(c, bx, by, a + 0.04 * (-1) ** i, ln * reach, w, mix(p["light"], CREAM, 0.15 + 0.35 * layer), ink=0.35)
            _stroke(c, [(bx + ln * reach * 0.45 * math.cos(a), by + ln * reach * 0.45 * math.sin(a)), (bx + ln * reach * 0.9 * math.cos(a), by + ln * reach * 0.9 * math.sin(a))], 4, p["rust"] if i % 3 else p["streak"], 0.6)
    mid = _spline([S, E_, W_, (W_[0] + sg * 46 * math.cos(tip), W_[1] - 46 * math.sin(tip))], 8)
    n = len(mid)
    arm = _tube(mid, [lerp(30, 5, (j / (n - 1)) ** 1.2) for j in range(n)])
    _stroke(c, arm[:n] if sg < 0 else arm[n:], 7, INK, 1)
    c.save()
    _path(c, arm)
    c.clip()
    c.set_source_rgba(*mix(p["light"], CREAM, 0.45)[:3], 1)
    c.paint()
    r = rng(5)
    for i in range(70):                                       # soft lining
        q = mid[int(r.random() * (n - 1))]
        v = r.uniform(-1, 1)
        q = (q[0] + 8 * v, q[1] + 26 * v)
        _stroke(c, [q, (q[0] + sg * 5, q[1] + 12)], 3.4, p["rust"] if i % 3 else p["streak"], 0.5)
    c.restore()


def fly(c, st, x, y, s, beat=0.0, bank=0.0, yaw=0.0, pitch=0.0, look=(0, 0), blink=0.0, feet=0.0, glide=0.0, tuft=0.35, gape=0.0,
        back=None, hold=None, grip=None, spread=1.0, phase=0.0, juv=0.0, alpha=1.0):
    """grip(c) draws what her feet hold (local units): in front of tail and belly, under the toes. spread 0.3..1 opens the wings.
    Wings up at beat 0, down at 0.5. glide 0..1 holds them out level; feet 0 tucked .. 1 stretched forward to grab."""
    p = _pal(juv)
    w = math.cos(TAU * beat)
    phi = lerp(lerp(-0.55, 0.85, 0.5 + 0.5 * w), 0.22, glide)
    hand = lerp(-0.55 * math.sin(TAU * beat) - 0.10, -0.12, glide)
    bob = -14 * math.sin(TAU * beat) * (1 - glide)
    c.save()
    if alpha < 1:
        c.push_group()
    c.translate(x, y + bob * s)
    c.rotate(bank)
    c.scale(s, s)
    for i in range(-3, 4):                                    # tail fanned behind
        _feather(c, i * 8, 50, math.pi / 2 - 0.20 * i, 92, 14, mix(p["dark"], p["base"], 0.35), bars=4, bar=p["light"])
    c.save()
    c.scale(spread, 1)
    for sg in (-1, 1):
        _open_wing(c, p, sg, phi, hand)
    c.restore()
    body = _spline([(0, -86), (58, -78), (84, -30), (76, 30), (44, 76), (0, 92), (-44, 76), (-76, 30), (-84, -30), (-58, -78)], 6, closed=True)
    _stroke(c, body, 8.5, INK, 1, close=True)
    c.save()
    _path(c, body)
    c.clip()
    c.set_source_rgba(*p["light"][:3], 1)
    c.paint()
    _breast(c, p, 0, lambda yy: 84, -70, 80, 78, juv)
    c.set_source(_rad(0, -50, 40, 130, [(0, DARK, 0.5), (0.7, DARK, 0.25), (1, DARK, 0)]))
    c.paint()
    c.restore()
    if grip:
        c.save()
        grip(c)
        c.restore()
    for sg in (-1, 1):                                        # legs swing forward before she lands or grabs
        lx, ly = sg * 30, lerp(62, 96, feet)
        q = _spline([(lx - 19, ly - 46), (lx - 21, ly - 22), (lx - 12, ly - 4), (lx + 12, ly - 4), (lx + 21, ly - 22), (lx + 19, ly - 46)], 5, closed=True)
        _foot(c, lx, ly + 4, sg, curl=1 - feet, k=lerp(0.8, 1.15, feet))
        _stroke(c, q, 6, INK, 0.9, close=True)
        _fill(c, q, mix(CREAM, p["light"], 0.45))
        for j in range(-2, 3):
            _stroke(c, [(lx + 7 * j, ly - 34), (lx + 5 * j, ly - 10)], 2.2, p["dark"], 0.4)
    c.save()
    c.translate(*F_HEAD)
    _head(c, yaw, pitch, look, blink, gape, tuft, juv, hold, back, phase)
    c.restore()
    if alpha < 1:
        c.pop_group_to_source()
        c.paint_with_alpha(alpha)
    c.restore()
