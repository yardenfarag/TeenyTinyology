"""CHURRO — the common horse bot fly (Gasterophilus intestinalis, "she"). A horse licks her egg open, she grows up in his
stomach, and leaves as a furry fly that could pass for a bee. Patient, snug, in no rush until she has wings.

Must-haves, from photos and old plates:
  1. the grown fly: bee-sized, brownish-yellow fur, a dark bar across the back, big dark eyes set apart, pale hairy face
  2. no working mouth (so no smile on the grown fly), feelers are two tiny stubs
  3. clear brownish wings with a smoky band across the middle and dark spots at the tip
  4. the back end narrows to a long black tube; hovering, she curls it under herself so it points forward (a "C")
  5. long yellow-brown legs that trail in flight
  6. egg: pale yellow, about 1 mm, a ribbed spindle glued along one hair, with a small slanted lid at one end
  7. newborn: slim, pale, see-through, rings of fine spines, two mouth hooks
  8. stomach stage: a barrel, blunt behind and pointed at the front, pink-red with a darker purple belt, a row of short
     stout spines on every ring (they point backwards), two dark hooks
  9. case: the same barrel turned hard and dark red-brown to black

draw(c, st, x, y, s, ...) — the grown fly, side view facing right, (x, y) = middle of the thorax. fly 0 resting .. 1 in
      flight, curl 0 tail end straight back .. 1 tucked under and forward, wings 0 crumpled .. 1 ready, phase, blink, look,
      male (an unnamed male: short round tail end).
      TAIL(curl) -> the tip of the egg-laying tube in local units (tail_world for world coordinates)
draw_egg(c, st, x, y, s, ...) — (x, y) = middle, lid up. see 0..1 the shell turns see-through, inner(c) draws what is in it
      (EGG_IN = scale for a young one inside), lid 0..1 open, push 0..1 the lid strains, hair = length of hair to draw
draw_young(c, st, x, y, s, ...) — head toward +x, (x, y) = middle. grown 0 newborn .. 1 ready to leave; ang, bend, phase,
      hold 0..1 (hooks spread and dug in). YOUNG_LEN = length at s = 1. The face reads upright when she is posed head-up.
draw_case(c, st, x, y, s, ang, open_) — the hard case in the soil, front end toward +x.
"""
import math

import cairo

from engine.core import TAU, Palette, clamp, ease, ellipse, hexc, lerp, mix, rng, smooth_path

NAME = "Churro"
SPECIES = "horse bot fly"
FUR = Palette("#c99642", "#f0cf86", "#8f6122", "#4a2f10")
BAND = Palette("#8a5a2a", "#c08c48", "#5a3716", "#3a220c")
DARK = Palette("#37302b", "#6b6058", "#1f1a16", "#120e0b")
LEG = Palette("#c28a3e", "#e2b56c", "#8a5c22", "#4a2f10")
WING = hexc("#efe3c6")
SMOKE = hexc("#6b5230")
SHELL = Palette("#f6e7a0", "#fffbe0", "#d9bd62", "#8a6c26")
NEWB = Palette("#f4e2cc", "#fff8ec", "#dcbf9c", "#7a5638")
BOT = Palette("#dd7f70", "#f5b3a0", "#b14e50", "#5c2024")
PURPLE = hexc("#9a3f5c")
SPINE = hexc("#5a2c18")
CASE = Palette("#54291c", "#86503a", "#33150d", "#1a0a05")
YOUNG_LEN = 200
EGG_IN = 0.50
EGG_TOP = -58


# ---------------------------------------------------------------- the young one
def _profile(grown, bend, squirm, n=66):
    """Centre line and half widths from the blunt tail (u = 0) to the pointed head (u = 1)."""
    keys = ((0.0, 30), (0.05, 38), (0.16, 43), (0.34, 46), (0.52, 47), (0.66, 43), (0.78, 35), (0.88, 25), (0.95, 17), (1.0, 12))
    pts = []
    for i in range(n + 1):
        u = i / n
        for (u0, w0), (u1, w1) in zip(keys, keys[1:]):
            if u <= u1:
                w = lerp(w0, w1, (u - u0) / (u1 - u0))
                break
        slim = lerp(0.46 + 0.10 * u, 1.0, grown)
        w *= slim * (1 + lerp(0.03, 0.055, grown) * math.cos(u * TAU * 11 + math.pi))
        y = -bend * 40 * (1 - (2 * u - 1) ** 2) + squirm * 6 * math.sin(u * 6.0)
        pts.append(((u - 0.5) * YOUNG_LEN, y, w))
    return pts


def _tube(pts):
    """Closed path round a centre line that runs along +x, with a blunt tail and a small rounded head."""
    def body(cc):
        x0, y0, w0 = pts[0]
        x1, y1, w1 = pts[-1]
        cc.move_to(x0, y0 - w0)
        for px, py, w in pts[1:]:
            cc.line_to(px, py - w)
        cc.curve_to(x1 + w1 * 0.9, y1 - w1 * 0.8, x1 + w1 * 0.9, y1 + w1 * 0.8, x1, y1 + w1)
        for px, py, w in reversed(pts[:-1]):
            cc.line_to(px, py + w)
        cc.curve_to(x0 - w0 * 0.42, y0 + w0 * 0.75, x0 - w0 * 0.42, y0 - w0 * 0.75, x0, y0 - w0)
        cc.close_path()
    return body


def _hooks(c, hx, hy, hw, grown, hold):
    """Two dark mouth hooks: together when she rests, spread and curling down into the wall when she holds on."""
    for sg in (-1, 1):
        L = lerp(11, 15, grown)
        bx, by = hx + hw * 0.55, hw * lerp(0.30, 0.42, hold)
        tx, ty = bx + L * lerp(1.0, 0.72, hold), lerp(1.5, hw * 0.55 + 8, hold)
        wd = lerp(2.2, 4.2, grown)
        c.save()
        c.translate(0, hy)
        c.scale(1, sg)
        c.move_to(bx - 3, by - wd)                           # a small sickle, thick at the root, sharp at the tip
        c.curve_to(bx + L * 0.8, by - wd, bx + L * 0.95, lerp(by, ty, 0.5) - wd * 0.4, tx, ty)
        c.curve_to(bx + L * 0.45, lerp(by, ty, 0.4) + wd * 0.5, bx + L * 0.4, by + wd, bx - 3, by + wd)
        c.close_path()
        c.set_source_rgba(*hexc("#26130a"))
        c.fill()
        c.restore()


def draw_young(c, st, x, y, s=1.0, ang=0.0, grown=0.0, bend=0.0, phase=0.0, hold=0.0, blink=False, happy=0.6,
               look=(0.0, 0.0), alpha=1.0, face=True):
    k = ease(clamp(grown * 1.25))
    pal = Palette(*(mix(a, b, k) for a, b in zip((NEWB.base, NEWB.light, NEWB.dark, NEWB.line),
                                                (BOT.base, BOT.light, BOT.dark, BOT.line))))
    pts = _profile(grown, bend, math.sin(phase * 3.0))
    body = _tube(pts)
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    hx, hy, hw = pts[-1]
    _hooks(c, hx, hy, hw, grown, hold)
    body(c)
    c.set_source_rgba(*pal.base)
    c.fill()
    st.part(c, body, pal, -10, -8, 60, seed=2410)
    c.save()
    body(c)
    c.clip()
    g = cairo.LinearGradient(-100, 0, 112, 0)                # orange-pink tail, a purple belt, paler towards the head
    for u, col, a in ((0.0, "#e79a70", 0.75), (0.14, "#c8586a", 0.55), (0.34, "#8f3a5a", 0.62), (0.50, "#b04a58", 0.45),
                      (0.68, "#e98f7c", 0.40), (0.90, "#f7c9ae", 0.75), (1.0, "#fbe0c6", 0.9)):
        g.add_color_stop_rgba(u, *hexc(col)[:3], a * k)
    c.set_source(g)
    c.paint()
    if grown < 0.5:                                          # see-through: the dark line of the gut
        smooth_path(c, [(p[0], p[1]) for p in pts[8:-14:6]])
        c.set_source_rgba(*hexc("#b98a5c")[:3], 0.55 * (1 - 2 * grown))
        c.set_line_width(7)
        c.stroke()
    g = cairo.LinearGradient(0, -46, 0, 48)                  # light from above, round underside
    g.add_color_stop_rgba(0, 1, 0.96, 0.90, 0.0)
    g.add_color_stop_rgba(0.22, 1, 0.96, 0.90, 0.34)
    g.add_color_stop_rgba(0.45, 1, 0.96, 0.90, 0.0)
    g.add_color_stop_rgba(0.65, *pal.line[:3], 0.0)
    g.add_color_stop_rgba(1, *pal.line[:3], 0.38)
    c.set_source(g)
    c.paint()
    c.restore()
    n = len(pts) - 1
    for j in range(1, 11):                                   # the rings, each with its row of spines pointing back
        i = int(round(j / 11 * n))
        px, py, w = pts[i]
        c.move_to(px, py - w)
        c.curve_to(px + 7, py - w * 0.4, px + 7, py + w * 0.4, px, py + w)
        c.set_source_rgba(*pal.line[:3], lerp(0.30, 0.50, grown))
        c.set_line_width(2.0)
        c.stroke()
        if 2 <= j <= 9 and not (face and j in (8, 9)):      # keep the face clear
            m = int(lerp(6, 10, grown))
            for q in range(m):
                v = (q + 0.5) / m * 2 - 1
                bx, by = px + 8 + 6 * (1 - v * v), py + v * w * 1.02
                ln = lerp(5, 10, grown)
                wd = lerp(1.2, 2.3, grown)
                c.move_to(bx, by - wd)
                c.line_to(bx - ln, by + v * lerp(2.5, 6, grown))
                c.line_to(bx, by + wd)
                c.close_path()
                c.set_source_rgba(*SPINE[:3], lerp(0.60, 0.92, grown))
                c.fill()
    if face:
        i = int(n * 0.815)
        ex, ey, ew = pts[i]
        r = lerp(6.0, 8.2, grown)
        sp = lerp(0.44, 0.40, grown) * ew
        c.save()
        c.translate(ex, ey)
        c.rotate(math.pi / 2)
        for sg in (-1, 1):
            st.eye(c, sg * sp, 0, r, 0.1 if blink else 1.0, look)
            if st.faces:
                st.blush(c, sg * sp * 1.42, r * 1.55, r * 0.72, 0.45)
        if st.faces:
            st.smile(c, 0, r * 1.45, r * 1.4, k=happy)
        c.restore()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


# ---------------------------------------------------------------- the egg
def _egg_path(cc):
    """A spindle: cut off at a slant at the top, a narrow foot that clasps the hair at the bottom."""
    cc.move_to(-13, -50)
    cc.curve_to(-25, -30, -29, 2, -20, 34)
    cc.curve_to(-16, 50, -12, 62, -9, 78)
    cc.line_to(-2, 78)
    cc.curve_to(6, 62, 22, 46, 26, 14)
    cc.curve_to(29, -14, 25, -44, 15, -64)
    cc.curve_to(4, -64, -8, -58, -13, -50)
    cc.close_path()


def _lid_path(cc):
    cc.move_to(-14, -49)
    cc.curve_to(-14, -62, 6, -74, 16, -65)
    cc.curve_to(18, -60, 2, -50, -8, -46)
    cc.curve_to(-11, -45, -14, -46, -14, -49)
    cc.close_path()


def draw_hair(c, x, y0, y1, lean=0.0, w=9, col=None):
    """The single hair an egg is glued to, from y0 (root) to y1 (tip), in the caller's units."""
    col = col or hexc("#7d4c22")
    n = 14
    for dw, cc_, a in ((0, mix(col, hexc("#2a1608"), 0.5), 1.0), (-0.34, col, 1.0), (-0.72, mix(col, hexc("#ffdca8"), 0.5), 0.7)):
        left, right = [], []
        for i in range(n + 1):
            u = i / n
            px, py = x + lean * u * u, lerp(y0, y1, u)
            ww = w * (1 + dw) * (1 - u ** 3 * 0.85) / 2
            left.append((px - ww, py))
            right.append((px + ww, py))
        c.move_to(*left[0])
        for p in left[1:] + right[::-1]:
            c.line_to(*p)
        c.close_path()
        c.set_source_rgba(*cc_[:3], a)
        c.fill()


def draw_egg(c, st, x, y, s=1.0, ang=0.0, see=0.0, inner=None, lid=0.0, push=0.0, alpha=1.0):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    _egg_path(c)
    c.set_source_rgba(*mix(SHELL.base, hexc("#fff3c4"), see))
    c.fill()
    if see > 0:                                              # moist and glowing inside
        c.save()
        _egg_path(c)
        c.clip()
        g = cairo.RadialGradient(0, 0, 4, 0, 4, 70)
        g.add_color_stop_rgba(0, 1, 0.98, 0.86, 0.9 * see)
        g.add_color_stop_rgba(1, *hexc("#e5c873")[:3], 0.9 * see)
        c.set_source(g)
        c.paint()
        if inner and lid < 0.35:
            inner(c)
        c.restore()
        if inner and lid >= 0.35:                            # the lid is up: she may stick out of the top
            inner(c)
    c.push_group()                                           # the shell in front
    _egg_path(c)
    c.set_source_rgba(*SHELL.base)
    c.fill()
    st.part(c, _egg_path, SHELL, -4, -10, 46, seed=2420)
    c.save()
    _egg_path(c)
    c.clip()
    for k in range(17):                                      # fine ribs round the shell
        yy = -54 + 7.6 * k
        c.move_to(-32, yy + 8)
        c.curve_to(-12, yy + 3, 12, yy - 1, 32, yy - 6)
        c.set_source_rgba(*SHELL.line[:3], 0.34)
        c.set_line_width(1.5)
        c.stroke()
    ellipse(c, -12, -8, 5, 34, 0.08)
    c.set_source_rgba(1, 1, 0.94, 0.65)
    c.fill()
    c.restore()
    c.pop_group_to_source()
    c.paint_with_alpha(1 - 0.80 * see)
    if see > 0:                                              # keep the rim crisp when the shell is see-through
        _egg_path(c)
        c.set_source_rgba(*SHELL.line[:3], 0.9)
        c.set_line_width(2.6)
        c.stroke()
    c.save()                                                 # the lid, hinged on the low side
    c.translate(-13, -48)
    c.rotate(-1.75 * lid - 0.10 * push)
    c.translate(13, 48 - 2.5 * push)
    st.part(c, _lid_path, Palette("#ecd07c", "#fff0b8", "#c9a24a", "#7a5c1e"), 2, -58, 18, seed=2422)
    c.restore()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


# ---------------------------------------------------------------- the case
def draw_case(c, st, x, y, s=1.0, ang=0.0, open_=0.0, alpha=1.0):
    pts = _profile(1.0, 0.0, 0.0)
    pts = [(p[0] * 0.80, p[1], max(p[2], 15) * 0.98) for p in pts]
    body = _tube(pts)
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    cut = 34                                                 # the front end comes off as a cap
    if open_ > 0.01:
        ellipse(c, cut, 0, 9, 41)
        c.set_source_rgba(*hexc("#120704"))
        c.fill()

    def shell(cc):
        st.part(cc, body, CASE, -6, -10, 70, seed=2430)
        cc.save()
        body(cc)
        cc.clip()
        g = cairo.LinearGradient(0, -46, 0, 48)
        g.add_color_stop_rgba(0.1, 1, 0.8, 0.65, 0.0)
        g.add_color_stop_rgba(0.28, 1, 0.8, 0.65, 0.30)
        g.add_color_stop_rgba(0.48, 1, 0.8, 0.65, 0.0)
        g.add_color_stop_rgba(1, 0, 0, 0, 0.42)
        cc.set_source(g)
        cc.paint()
        cc.restore()
        for j in range(1, 11):
            px, py, w = pts[int(round(j / 11 * (len(pts) - 1)))]
            cc.move_to(px, -w)
            cc.curve_to(px + 6, -w * 0.4, px + 6, w * 0.4, px, w)
            cc.set_source_rgba(*CASE.line[:3], 0.8)
            cc.set_line_width(2.4)
            cc.stroke()
            for q in range(9):
                v = (q + 0.5) / 4.5 - 1
                st.line(cc, [(px + 6, v * w), (px - 2, v * w * 1.06)], 2.6, CASE.line, 0.9)
    c.save()
    if open_ > 0.01:
        c.rectangle(-200, -100, 200 + cut, 200)
        c.clip()
    shell(c)
    c.restore()
    if open_ > 0.01:
        c.save()
        c.translate(cut, 40)
        c.rotate(1.9 * open_)
        c.translate(-cut, -40)
        c.rectangle(cut, -100, 200, 200)
        c.clip()
        shell(c)
        c.restore()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


# ---------------------------------------------------------------- the grown fly
def _belly_line(curl, n=26):
    """Centre line and half widths of the abdomen: fat and furry at the waist, then the long black egg-laying tube."""
    keys = ((0.0, 27), (0.14, 33), (0.32, 33), (0.50, 26), (0.62, 17), (0.72, 10.5), (0.86, 8.5), (0.97, 7.5), (1.0, 5))
    x, y, L = -24.0, 4.0, 158.0
    out = []
    for i in range(n + 1):
        u = i / n
        for (u0, w0), (u1, w1) in zip(keys, keys[1:]):
            if u <= u1:
                w = lerp(w0, w1, (u - u0) / (u1 - u0))
                break
        a = math.pi - 0.16 - 0.10 * u - curl * 3.35 * ease(clamp(u * 1.05)) * 0.98
        out.append((x, y, w, a))
        x += math.cos(a) * L / n
        y += math.sin(a) * L / n
    return out


def tail(curl):
    p = _belly_line(curl)[-1]
    return p[0], p[1]


def tail_world(x, y, s, curl, ang=0.0, flip=False):
    tx, ty = tail(curl)
    ca, sa = math.cos(ang), math.sin(ang)
    tx, ty = tx * ca - ty * sa, tx * sa + ty * ca
    return x + tx * s * (-1 if flip else 1), y + ty * s


def _fur(c, cx, cy, rx, ry, cols, n, ln, seed, sway=0.0, comb=math.pi, inner=0.0, a=0.95):
    """Short dense hair over an oval, combed towards `comb`, standing off a little at the edge."""
    r = rng(seed)
    hairs = []
    for i in range(n):
        q, d = r.uniform(0, TAU), math.sqrt(r.uniform(inner * inner, 1.0))
        hairs.append((math.cos(q) * rx * d, math.sin(q) * ry * d, d, q, r.random(), cols[int(r.random() * len(cols)) % len(cols)], i))
    hairs.sort(key=lambda h: -(h[0] * -math.cos(comb) + h[1] * -math.sin(comb)))
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for lx, ly, d, q, u, col, i in hairs:
        L = ln * (0.6 + 0.6 * u)
        ax = math.cos(comb) * (1 - 0.6 * d * d) + math.cos(q) * 0.85 * d * d
        ay = math.sin(comb) * (1 - 0.6 * d * d) + math.sin(q) * 0.85 * d * d + 0.08 * math.sin(sway + i)
        c.move_to(cx + lx, cy + ly)
        c.line_to(cx + lx + ax * L, cy + ly + ay * L)
        c.set_source_rgba(*col[:3], a)
        c.set_line_width(1.2 + 1.2 * u)
        c.stroke()


def _wing(c, st, fly, phase, far, wings):
    beat = math.sin(phase * 40 + far * 0.6)
    ghosts = 3 if fly > 0.5 else 1
    for g in range(ghosts):
        a = lerp(0.10 - 0.10 * far, 0.80 + 0.12 * far + 0.42 * beat + (g - 1) * 0.26, fly)
        al = 1.0 if ghosts == 1 else (0.30, 0.85, 0.30)[g]
        c.save()
        c.translate(-6 + 8 * far, -30 - 4 * far)
        c.rotate(a)
        c.scale(lerp(0.30, 1, wings), lerp(0.55, 1, wings))

        def path(cc):
            cc.move_to(4, 2)
            cc.curve_to(-30, -20, -90, -38, -140, -26)
            cc.curve_to(-160, -18, -156, 4, -134, 14)
            cc.curve_to(-104, 28, -60, 34, -34, 24)
            cc.curve_to(-18, 18, -4, 12, 4, 2)
            cc.close_path()
        path(c)
        c.set_source_rgba(*WING[:3], 0.58 * al)
        c.fill()
        c.save()
        path(c)
        c.clip()
        for pts, aa in (([(-66, -36), (-84, -34), (-92, -8), (-82, 14), (-90, 34), (-62, 36), (-58, 10), (-70, -10)], 0.55),
                        ([(-132, -30), (-150, -26), (-158, -10), (-146, -8), (-134, -16)], 0.60),
                        ([(-128, 6), (-146, 2), (-146, 14), (-126, 20)], 0.45)):
            smooth_path(c, pts, closed=True)                 # the smoky band, and the spots at the tip
            c.set_source_rgba(*SMOKE[:3], aa * al)
            c.fill()
        c.restore()
        path(c)
        c.set_source_rgba(*BAND.line[:3], 0.75 * al)
        c.set_line_width(2.2)
        c.stroke()
        for pts in ([(0, 0), (-70, -24), (-146, -22)], [(0, 2), (-70, -8), (-152, -6)], [(-10, 8), (-64, 8), (-128, 12)],
                    [(-18, 14), (-50, 22), (-72, 28)], [(-84, -20), (-88, 2)], [(-112, -24), (-118, -8)]):
            st.line(c, pts, 1.6, BAND.line, 0.45 * al)
        c.restore()


def draw(c, st, x, y, s=1.0, fly=1.0, curl=0.0, phase=0.0, blink=False, ang=0.0, look=(0.0, 0.0), alpha=1.0, wings=1.0,
         step=None, legs=True, male=False):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    _wing(c, st, fly, phase, 1, wings)
    if legs:
        for far in (1, 0):
            for k, (bx, kx, ky, fx, fy) in enumerate(((18, 40, 50, 56, 92), (0, 8, 58, -4, 100), (-14, -34, 54, -60, 96))):
                if fly > 0.5:                                # in the air: knees up, feet hanging and trailing
                    kx, ky, fx, fy = ((34, 46, 22, 78), (2, 56, -16, 92), (-26, 52, -58, 92))[k]
                    fx += 3 * math.sin(phase * 2.1 + k)
                elif step is not None:
                    q = math.sin(step * TAU + (k % 2) * math.pi + far * math.pi)
                    fx += 9 * q
                    fy -= 8 * max(0, math.cos(step * TAU + (k % 2) * math.pi + far * math.pi))
                o = 12 * far
                pal = LEG.dark if far else LEG.base
                for grow, col in ((1.3, LEG.line), (0.0, pal)):
                    for (ax, ay, aw), (cx_, cy_, cw) in (((bx + o, 22, 6.2), (kx + o, ky, 3.6)), ((kx + o, ky, 4.0), (fx + o, fy - 9, 2.2)),
                                                         ((fx + o, fy - 9, 2.4), (fx + o + 14, fy, 1.5))):
                        d = math.hypot(cx_ - ax, cy_ - ay) or 1
                        nx, ny = -(cy_ - ay) / d, (cx_ - ax) / d
                        aw, cw = aw + grow, cw + grow
                        c.move_to(ax + nx * aw, ay + ny * aw)
                        c.line_to(cx_ + nx * cw, cy_ + ny * cw)
                        c.line_to(cx_ - nx * cw, cy_ - ny * cw)
                        c.line_to(ax - nx * aw, ay - ny * aw)
                        c.close_path()
                        c.set_source_rgba(*col)
                        c.fill()
                        for qx, qy, qw in ((ax, ay, aw), (cx_, cy_, cw)):
                            c.arc(qx, qy, qw, 0, TAU)
                            c.fill()
                if not far:                                  # bristles on the thigh and shin
                    for j in range(7):
                        f = (j + 0.5) / 7
                        for (ax, ay), (cx_, cy_), ln in (((bx, 22), (kx, ky), 7), ((kx, ky), (fx, fy - 9), 5)):
                            st.line(c, [(lerp(ax, cx_, f), lerp(ay, cy_, f)), (lerp(ax, cx_, f) - ln, lerp(ay, cy_, f) + ln * 0.5)], 1.2,
                                    FUR.light if j % 2 else BAND.dark, 0.8)
    # ---- abdomen and tube
    line = _belly_line(curl)
    if male:                                                 # he has a short round tail end, no egg-laying tube
        line = line[:16] + [(p[0], p[1], p[2] * k, p[3]) for p, k in zip(line[16:18], (0.75, 0.35))]

    def belly(cc):
        up, dn = [], []
        for px, py, w, a in line:
            nx, ny = -math.sin(a), math.cos(a)
            up.append((px + nx * w, py + ny * w))
            dn.append((px - nx * w, py - ny * w))
        smooth_path(cc, up + dn[::-1], closed=True)
    belly(c)
    c.set_source_rgba(*BAND.base)
    c.fill()
    st.part(c, belly, BAND, line[6][0], line[6][1] - 6, 46, seed=2440)
    c.save()
    belly(c)
    c.clip()
    for i in range(len(line) - 1):                           # yellow-brown rings, then the shiny black tube
        px, py, w, a = line[i]
        u = i / (len(line) - 1)
        tube = 0.0 if male else ease(clamp((u - 0.52) / 0.12))
        ring = 0.5 + 0.5 * math.cos(u * TAU * 7)
        col = mix(mix(BAND.base, FUR.base, 0.85 * ring), DARK.base, tube)
        nx, ny = -math.sin(a), math.cos(a)
        c.move_to(px + nx * (w + 4), py + ny * (w + 4))
        c.line_to(px - nx * (w + 4), py - ny * (w + 4))
        c.set_source_rgba(*col[:3], lerp(0.55, 0.96, tube))
        c.set_line_width(158 / (len(line) - 1) + 1.5)
        c.set_line_cap(cairo.LINE_CAP_BUTT)
        c.stroke()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(int(len(line) * 0.62), 0 if male else len(line) - 1, 3):      # rings and shine on the tube
        px, py, w, a = line[i]
        nx, ny = -math.sin(a), math.cos(a)
        st.line(c, [(px + nx * w, py + ny * w), (px - nx * w, py - ny * w)], 1.8, hexc("#000000"), 0.6)
    q = line[int(len(line) * (0.2 if male else 0.60)):-1]
    smooth_path(c, [(p[0] + math.sin(p[3]) * p[2] * 0.45, p[1] - math.cos(p[3]) * p[2] * 0.45) for p in q])
    c.set_source_rgba(0.85, 0.80, 0.74, 0.0 if male else 0.55)
    c.set_line_width(3.2)
    c.stroke()
    c.restore()
    r = rng(2444)
    for i in range(150):                                     # hair along the abdomen, thinning towards the tube
        u = r.random() ** 1.3 * 0.62
        px, py, w, a = line[int(u * (len(line) - 1))]
        v = r.uniform(-1, 1)
        nx, ny = -math.sin(a), math.cos(a)
        L = r.uniform(8, 15) * (1 - 0.6 * u)
        ux, uy = math.cos(a) * 0.8 + nx * v * 0.7, math.sin(a) * 0.8 + ny * v * 0.7
        c.move_to(px + nx * w * v, py + ny * w * v)
        c.line_to(px + nx * w * v + ux * L, py + ny * w * v + uy * L)
        col = (FUR.light, FUR.base, BAND.dark)[i % 3]
        c.set_source_rgba(*col[:3], 0.8)
        c.set_line_width(1.5)
        c.stroke()
    # ---- thorax: golden fur, a dark bar between the wings
    st.ellipse(c, 0, 0, 40, 36, 0.0, FUR, seed=2441)
    _fur(c, 0, 0, 38, 34, [FUR.base, FUR.light, FUR.dark, FUR.base], 420, 12, 2442, phase)
    _fur(c, -4, -17, 15, 17, [DARK.base, DARK.light, BAND.dark], 110, 8, 2443, phase)
    # ---- head: short and wide, pale hairy face, big dark eye, two stub feelers, no working mouth
    st.ellipse(c, 46, 3, 22, 27, 0.0, FUR, seed=2445)
    _fur(c, 33, 2, 8, 22, [FUR.light, FUR.base, hexc("#f7e2a8")], 90, 11, 2449, phase, comb=2.9)
    _fur(c, 50, 14, 17, 15, [FUR.light, hexc("#fff0c4"), hexc("#e6c57a")], 130, 8, 2446, phase, comb=1.2)
    _fur(c, 40, -18, 13, 8, [BAND.dark, BAND.base], 40, 7, 2447, phase, comb=-1.9)
    st.ellipse(c, 49, -6, 15.5, 18.5, 0.10, Palette("#5b3224", "#93604a", "#381b12", "#1e0d08"), seed=2448)
    if st.faces:
        st.eye(c, 51.5, -6, 11.5, 0.1 if blink else 1.0, look)
        st.blush(c, 50, 18, 6.5, 0.50)
    for dy in (-1, 5):
        st.line(c, [(64, dy), (70, dy + 2)], 5.5, hexc("#b0641e"))
        st.line(c, [(70, dy + 1), (78, dy - 6)], 1.5, BAND.line)
    _wing(c, st, fly, phase, 0, wings)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()
