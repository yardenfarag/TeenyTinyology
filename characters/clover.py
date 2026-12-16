"""CLOVER — the cow (a Hereford-type: chestnut-red coat, white face, white chest, belly, socks and tail tuft,
pink muzzle, small cream horns, a yellow ear tag). Peaceful, slow, thinks mostly about grass.

draw(c, st, x, y, s, ...) — standing, side view facing right (we see her right side), (x, y) = ground under her middle.
pose: graze (0 head up .. 1 muzzle down at the grass), mouth (0 shut .. 1 open), tongue (0..1 curling out to
      gather grass), chew (phase: the lower jaw drops and slides sideways, as cows grind), grass (0..1: how much
      grass still sticks out of her mouth), gulp (0..1: a swallow travelling down the throat as a bulge of the
      throat line itself; 0 and 1 = none), tail (swish phase), ear (flick -1..1), blink, happy, breathe,
      xray (callable(c) in local coords, clipped to the trunk), xray_alpha, eartag (bool), curl (bool: Muffin grown up)
draw_head(c, st, x, y, s, ang, ...) — the head alone for close-ups; (x, y) = middle of the skull, ang = direction
      the muzzle points (0 = right, pi/2 = straight down)
draw_liver(c, st, t, flukes) — the liver cutaway for the x-ray: liver, bile ducts (DUCTS, where the flukes
      live), gall bladder, a loop of gut. The liver lies on a cow's right side, the side we see.
muzzle_world(x, y, s, graze) — world point of the lips.
Real style: natural eye, coat hair strokes, no smile or blush. Cows have no upper front teeth (a pad instead),
so the open mouth never shows top teeth.
"""
import math

import cairo

from engine.core import TAU, Palette, ease, ellipse, hexc, lerp, rot_pt, smooth_path

NAME = "Clover"
SPECIES = "cow"
COAT = Palette("#b8603c", "#de946a", "#84381e", "#54200e")
FAR = Palette("#96492c", "#b86c48", "#6a2c16", "#44180a")
WHITE = Palette("#fbf4e6", "#ffffff", "#e0d0b4", "#8a7454")
MUZZLE = Palette("#f0aaa4", "#ffd4cc", "#c9787a", "#8a4a50")
HOOF = Palette("#4a3628", "#7a6250", "#2a1c12")
HORN = Palette("#efe2c0", "#fff8e2", "#c2ae82")
UDDER = Palette("#f4b8b0", "#ffdcd4", "#d08a88", "#8a4a50")
TAGC = Palette("#f2c84b", "#ffe9a0", "#b88c20")
IRIS = hexc("#4a2c18")

HEAD_LEN = 172            # skull centre -> lips


def head_pose(graze):
    """Skull centre (local) and muzzle direction for a graze amount."""
    k = ease(graze)
    return lerp(300, 292, k), lerp(-420, -178, k), lerp(0.62, 1.26, k)


def muzzle_world(x, y, s, graze=0.0):
    hx, hy, ha = head_pose(graze)
    px, py = rot_pt(HEAD_LEN, 14, ha)
    return x + (hx + px) * s, y + (hy + py) * s


def _trunk(cc, breathe=0.0):
    b = 3 * breathe
    smooth_path(cc, [(-238, -368), (-100, -372), (40, -370), (128, -384), (218, -330), (222, -226),
                     (156, -166 + b), (0, -146 + b), (-120, -154 + b), (-208, -194), (-266, -262), (-272, -332)],
                closed=True)


def _neck(cc, hx, hy, ha, gulp=0.0):
    top, bot = _neck_ends(hx, hy, ha)
    end = (222.0, -222.0)
    dx, dy = end[0] - bot[0], end[1] - bot[1]
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = dy / ln, -dx / ln                 # outward: the front of the throat
    if nx < 0:
        nx, ny = -nx, -ny
    throat = []
    for u in (0.2, 0.4, 0.6, 0.8):             # the throat line; a swallow is a bulge OF this line (judge pass 2)
        b = 14 * math.sin(math.pi * u)
        if 0.0 < gulp < 1.0:
            b += 24 * math.exp(-((u - gulp) / 0.2) ** 2) * math.sin(math.pi * gulp) ** 0.5
        throat.append((bot[0] + dx * u + nx * b, bot[1] + dy * u + ny * b))
    smooth_path(cc, [(80, -378), ((80 + top[0]) / 2 + 4, (-378 + top[1]) / 2 - 12), top, (hx, hy), bot,
                     *throat, end, (150, -290)], closed=True)


def _neck_ends(hx, hy, ha):
    tx, ty = rot_pt(-50, -40, ha)       # top of the neck meets the back of the skull
    bx, by = rot_pt(4, 60, ha)          # throat
    return (hx + tx, hy + ty), (hx + bx, hy + by)


def _front_leg(cc, dx=0.0, dy=0.0):
    smooth_path(cc, [(124 + dx, -240 + dy), (198 + dx, -240 + dy), (192 + dx, -150 + dy), (184 + dx, -106 + dy),
                     (182 + dx, -40 + dy), (188 + dx, -6 + dy), (136 + dx, -6 + dy), (142 + dx, -40 + dy),
                     (138 + dx, -106 + dy), (130 + dx, -150 + dy)], closed=True)


def _hind_leg(cc, dx=0.0, dy=0.0):
    smooth_path(cc, [(-268 + dx, -290 + dy), (-156 + dx, -290 + dy), (-160 + dx, -196 + dy), (-190 + dx, -126 + dy),
                     (-178 + dx, -40 + dy), (-172 + dx, -6 + dy), (-226 + dx, -6 + dy), (-220 + dx, -40 + dy),
                     (-242 + dx, -122 + dy), (-256 + dx, -196 + dy)], closed=True)


def _hoof(c, st, x0, x1, pal, seed):
    def path(cc):
        cc.move_to(x0 + 2, -26)
        cc.line_to(x1 - 2, -26)
        cc.line_to(x1 + 4, 0)
        cc.line_to(x0 - 4, 0)
        cc.close_path()
    st.part(c, path, pal, (x0 + x1) / 2, -10, 24, seed=seed)


def _white(c, st, path, cx, cy, r, seed):
    """A white marking: an opaque base first, because the watercolor wash on its own is see-through."""
    path(c)
    c.set_source_rgba(*WHITE.base)
    c.fill()
    st.fill_only(c, path, WHITE, cx, cy, r, seed=seed)


def _sock(c, leg, y_top, real):
    c.save()
    leg(c)
    c.clip()
    c.rectangle(-400, y_top, 800, 400)
    c.set_source_rgba(*WHITE.base[:3], 0.96)
    c.fill()
    c.restore()


# ---------------------------------------------------------------- head
def _skull(cc):
    ellipse(cc, 0, 0, 62, 57)


def _snout(cc):
    smooth_path(cc, [(-10, -52), (60, -47), (126, -42), (166, -32), (180, 6), (170, 46), (122, 56), (50, 58),
                     (0, 56), (-30, 20)], closed=True)


def draw_head(c, st, x, y, s=1.0, ang=0.55, mouth=0.0, tongue=0.0, chew=0.0, ear=0.0, blink=False, happy=0.0,
              look=(0.0, 0.0), alpha=1.0, grass=0.0, eartag=True, curl=False):
    real = st.realistic
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    # a big chew only while there is grass in her mouth; chewing the cud is a sideways grind, lips nearly shut
    jaw = 0.42 * mouth + (0.34 if grass > 0 else 0.11) * max(0.0, math.sin(chew)) ** 2
    slide = 15.0 * math.sin(chew * 0.5) if chew else 0.0     # cows grind sideways
    # far ear and far horn
    c.save()
    c.translate(-44, -30)
    c.rotate(2.86 + 0.30 * ear)
    c.scale(0.86, 0.86)
    st.part(c, _ear, FAR, 40, 0, 46, seed=708)
    c.restore()
    st.part(c, lambda cc: _horn(cc, -4, -50), HORN, 4, -70, 26, seed=709)
    # lower jaw (swings open from the cheek), mouth inside, tongue
    c.save()
    c.translate(24 + slide, 40)
    c.rotate(jaw)
    if jaw > 0.03:
        c.move_to(0, -2)
        c.line_to(120, -6)
        c.line_to(118, 14)
        c.close_path()
        c.set_source_rgba(*hexc("#8a3a44"))
        c.fill()
    if tongue > 0:
        tl = 20 + 34 * tongue
        pts = [(84, 2), (116, 2), (130 + tl * 0.5, 0 - 6 * tongue), (130 + tl * 0.8, -12 - 16 * tongue),
               (130 + tl * 0.66, -24 - 24 * tongue)]
        for col, w in ((MUZZLE.line, 19), (hexc("#ee8a94"), 15)):
            smooth_path(c, pts)
            c.set_source_rgba(*col[:3], 1)
            c.set_line_width(w)
            c.stroke()
    st.part(c, lambda cc: smooth_path(cc, [(-8, -6), (60, -4), (124, -2), (140, 10), (122, 26), (50, 28), (0, 20)],
                                      closed=True), WHITE, 60, 10, 66, seed=701)
    if grass > 0:                              # the ends of a mouthful hang from the front of her mouth and get
        for k, (gx0, ln, w_, lean) in enumerate(((96, 78, 8, 0.25), (110, 96, 9, 0.05), (122, 70, 7, -0.2))):   # shorter
            wob = 7 * math.sin(chew * 0.5 + k * 1.4)
            L_ = ln * grass
            pts_ = [(gx0, 0), (gx0 + lean * L_ * 0.5 + wob * 0.4, L_ * 0.55), (gx0 + lean * L_ + wob, L_)]
            st.line(c, pts_, w_, hexc("#3f6a2c"))
            st.line(c, pts_, w_ - 3.5, hexc("#86b262"))
    c.restore()
    # skull + snout as one shape
    for path in (_skull, _snout):               # opaque base: the jaw and far ear must not show through
        path(c)
        c.set_source_rgba(*WHITE.base)
        c.fill()
    st.silhouette(c, [_skull, _snout], WHITE, 50, 0, 120, seed=702)
    c.save()                                   # chestnut comes round the back of the head from the neck
    _skull(c)
    c.clip()
    ellipse(c, -62, 16, 40, 70, 0.1)
    c.set_source_rgba(*COAT.base[:3], 0.95)
    c.fill()
    c.restore()
    if real:
        c.save()
        _snout(c)
        c.clip()
        for i in range(50):
            px, py = -20 + (i * 37) % 170, -44 + (i * 23) % 90
            st.line(c, [(px, py), (px + 8, py + 2)], 1.2, WHITE.line, 0.18)
        c.restore()
    # muzzle pad, nostril, lip line
    st.part(c, lambda cc: smooth_path(cc, [(134, -38), (166, -32), (181, 6), (171, 46), (140, 54), (122, 10)],
                                      closed=True), MUZZLE, 152, 8, 44, seed=703)
    ellipse(c, 160, -10, 8.5, 5.2, -0.5)
    c.set_source_rgba(*hexc("#5a2c30"))
    c.fill()
    mcol = hexc("#8a4a50")
    if st.faces and mouth < 0.2:
        c.move_to(166, 48)
        c.curve_to(146, 58 + 4 * happy, 114, 58 + 5 * happy, 96, 46 - 4 * happy)
        c.set_source_rgba(*mcol)
        c.set_line_width(3.2)
        c.stroke()
    else:
        st.line(c, [(168, 48), (134, 55), (96, 54)], 2.6, mcol, 0.8)
    st.blush(c, 84, 18, 15, 0.38)
    # eye, lashes
    st.eye(c, 22, -12, 13, 0.1 if blink else 1.0, look, iris=IRIS if real else None)
    if st.faces and not blink:
        for k in range(3):
            a = -2.5 + k * 0.38
            st.line(c, [(22 + math.cos(a) * 15, -12 + math.sin(a) * 17),
                        (22 + math.cos(a) * 23, -12 + math.sin(a) * 25)], 2.4, hexc("#2a1a10"), 0.9)
    # near horn, near ear with its tag
    st.part(c, lambda cc: _horn(cc, -24, -48), HORN, -16, -68, 26, seed=704)
    c.save()
    c.translate(-46, -22)
    c.rotate(2.55 + 0.45 * ear)
    st.part(c, _ear, COAT, 40, 0, 46, seed=705)
    ellipse(c, 44, 1, 28, 11, 0.0)
    c.set_source_rgba(*hexc("#f2b8ac")[:3], 0.75)
    c.fill()
    if eartag:
        st.part(c, lambda cc: _tag(cc), TAGC, 48, 2, 12, seed=706)
    c.restore()
    if curl:                                                 # Muffin grown up keeps the curl between her ears
        for dx, h_ in ((-14, 20), (0, 26), (14, 18)):
            c.move_to(dx - 10, -50)
            c.curve_to(dx - 13, -50 - h_, dx + 9, -56 - h_, dx + 15, -47 - h_ * 0.4)
            for col, w in ((COAT.line, 12), (COAT.light, 7)):
                c.set_source_rgba(*col)
                c.set_line_width(w)
                c.stroke_preserve()
            c.new_path()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def _ear(cc):
    cc.move_to(0, -10)
    cc.curve_to(26, -32, 70, -26, 86, 0)
    cc.curve_to(66, 26, 26, 26, 0, 12)
    cc.close_path()


def _horn(cc, x, y):
    cc.move_to(x - 11, y + 2)
    cc.curve_to(x - 16, y - 22, x - 2, y - 42, x + 26, y - 42)
    cc.curve_to(x + 12, y - 32, x + 8, y - 14, x + 11, y + 2)
    cc.close_path()


def _tag(cc):
    cc.move_to(40, -6)
    cc.line_to(58, -6)
    cc.line_to(60, 12)
    cc.line_to(38, 12)
    cc.close_path()


# ---------------------------------------------------------------- liver cutaway (trunk-local coords)
LIVER = [(150, -350), (96, -366), (36, -352), (4, -316), (8, -272), (40, -240), (92, -226), (140, -238),
         (166, -272), (172, -316)]
LIVER_C = (90, -298)
# bile ducts: a little tree that gathers toward the lower back edge of the liver, where it leaves for the gut
DUCTS = [[(44, -252), (70, -272), (96, -292), (118, -318), (132, -340)],
         [(96, -292), (70, -312), (48, -330)],
         [(70, -272), (48, -288), (26, -296)],
         [(118, -318), (146, -306), (160, -290)],
         [(96, -292), (124, -274), (140, -256)]]
GALL = (30, -236)
GUT = [(44, -252), (20, -232), (-20, -214), (-70, -216), (-110, -236), (-120, -272), (-90, -296), (-50, -290)]
LIVER_PAL = Palette("#a8483c", "#d07a66", "#742a24", "#4a1814")
DUCT_COL = hexc("#d8c060")
GALL_PAL = Palette("#8aa052", "#c0d488", "#5a7030", "#3a4a1c")
GUT_PAL = Palette("#eab4a4", "#ffdcd0", "#c48a7c", "#8a5448")


def draw_liver(c, st, t=0.0, flukes=None):
    """Liver (dark red, lobed) with its bile ducts, the gall bladder tucked under it and a loop of gut.
    flukes: callable(c) drawn last, over the ducts (the adults live inside the bile ducts)."""
    st.line(c, GUT, 34, GUT_PAL.line, 0.9)
    st.line(c, GUT, 28, GUT_PAL.base)
    st.line(c, [(px, py - 6) for px, py in GUT], 8, GUT_PAL.light, 0.6)
    st.ellipse(c, GALL[0], GALL[1], 20, 13, 0.5, GALL_PAL, seed=731)
    st.part(c, lambda cc: smooth_path(cc, LIVER, closed=True), LIVER_PAL, *LIVER_C, 96, seed=730)
    c.save()
    smooth_path(c, LIVER, closed=True)
    c.clip()
    st.line(c, [(84, -366), (76, -320), (88, -280)], 2.6, LIVER_PAL.line, 0.45)      # the cleft between lobes
    ellipse(c, 60, -334, 40, 12, -0.4)
    c.set_source_rgba(1, 1, 1, 0.18)
    c.fill()
    c.restore()
    for d in DUCTS[1:] + DUCTS[:1]:
        st.line(c, d, 11, hexc("#9a8a3a"), 0.9)
    for d in DUCTS[1:] + DUCTS[:1]:
        st.line(c, d, 7, DUCT_COL)
    if flukes:
        flukes(c)


# ---------------------------------------------------------------- whole cow
def draw(c, st, x, y, s, graze=0.0, mouth=0.0, tongue=0.0, chew=0.0, tail=0.0, ear=0.0, blink=False, happy=0.0,
         breathe=0.0, look=(0.0, 0.0), xray=None, xray_alpha=0.0, alpha=1.0, gulp=0.0, grass=0.0, eartag=True, curl=False):
    real = st.realistic
    hx, hy, ha = head_pose(graze)
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.push_group()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    st.shadow(c, -20, 6, 330, 26, 0.2)
    # far legs
    c.save()                                   # only where they show below the belly (the coat is see-through
    c.rectangle(-600, -700, 1200, 800)         # in the watercolor look)
    _trunk(c, breathe)
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    c.clip()
    c.set_fill_rule(cairo.FILL_RULE_WINDING)
    st.part(c, lambda cc: _front_leg(cc, -58, -4), FAR, 104, -120, 130, seed=711)
    st.part(c, lambda cc: _hind_leg(cc, 60, -4), FAR, -150, -120, 130, seed=712)
    _sock(c, lambda cc: _front_leg(cc, -58, -4), -96, real)
    _sock(c, lambda cc: _hind_leg(cc, 60, -4), -90, real)
    st.ellipse(c, -124, -156, 50, 30, 0.0, UDDER, seed=716)       # udder, in front of the hind legs
    for tx in (-146, -118):
        st.ellipse(c, tx, -126, 6, 11, 0.0, UDDER, seed=717)
    c.restore()
    _hoof(c, st, 80, 128, HOOF, 713)
    _hoof(c, st, -164, -114, HOOF, 714)
    # tail: hangs from the tail head, swishes
    sw = math.sin(tail * 2.0)
    tpts = [(-266, -340), (-292, -316), (-300 - 18 * sw, -240), (-302 - 46 * sw, -160)]
    for col, w in ((COAT.line, 15), (COAT.base, 10)):
        smooth_path(c, tpts)
        c.set_source_rgba(*col[:3], 1)
        c.set_line_width(w)
        c.stroke()
    c.save()
    c.translate(tpts[-1][0], tpts[-1][1])
    c.rotate(0.12 * sw)
    st.part(c, lambda cc: smooth_path(cc, [(-9, -14), (9, -14), (14, 30), (0, 62), (-14, 30)], closed=True),
            WHITE, 0, 20, 40, seed=715)
    c.restore()
    # body: trunk, neck and the near legs as one shape
    paths = [lambda cc: _trunk(cc, breathe), lambda cc: _neck(cc, hx, hy, ha, gulp), _front_leg, _hind_leg]
    st.silhouette(c, paths, COAT, -20, -280, 300, seed=718)
    # white markings, clipped to the body: chest and underline, the crest along the top of the neck
    c.save()
    for p in paths[:2]:
        p(c)
    c.clip()
    _white(c, st, lambda cc: smooth_path(cc, [(250, -300), (200, -282), (180, -222), (126, -176), (0, -160),
                                              (-110, -166), (-150, -130), (60, -110), (260, -160)], closed=True),
           80, -200, 180, 719)
    _, bot = _neck_ends(hx, hy, ha)            # white throat, from the chin down to the chest
    thr = [(232, -262), (190, -262), ((190 + bot[0]) / 2 - 4, (-262 + bot[1]) / 2), (bot[0] - 26, bot[1] - 4),
           (bot[0] + 30, bot[1] + 30), ((232 + bot[0]) / 2 + 64, (-262 + bot[1]) / 2 + 24)]
    _white(c, st, lambda cc: smooth_path(cc, thr, closed=True), 220, -300, 120, 720)

    if real:
        for i in range(200):
            px, py = -260 + (i * 53) % 480, -390 + (i * 31) % 210
            st.line(c, [(px, py), (px - 12, py + 4)], 1.4, COAT.line, 0.16)
    c.restore()
    if xray and xray_alpha > 0:
        c.save()
        _trunk(c, breathe)
        c.clip()
        c.push_group()
        c.set_source_rgba(*hexc("#f6dcd2"))
        c.paint()
        xray(c)
        c.pop_group_to_source()
        c.paint_with_alpha(xray_alpha)
        c.restore()
    _sock(c, _front_leg, -92, real)
    _sock(c, _hind_leg, -86, real)
    _hoof(c, st, 136, 188, HOOF, 721)
    _hoof(c, st, -226, -172, HOOF, 722)
    draw_head(c, st, hx, hy, 1.0, ha, mouth, tongue, chew, ear, blink, happy, look, grass=grass, eartag=eartag, curl=curl)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


# ---------------------------------------------------------------- rumen cutaway (trunk-local coords, e016)
# The rumen fills nearly the whole LEFT side of the belly: draw Clover mirrored (facing the viewer's left) with this x-ray.
RUMEN_WALL = [(-196, -316), (-110, -352), (10, -350), (104, -338), (136, -286), (112, -214), (30, -178), (-90, -172), (-186, -206),
              (-222, -262)]
RUMEN = (-40, -262)
RUMEN_PAL = Palette("#c98a6a", "#eab898", "#94583c", "#5a2f1c")


def draw_rumen(c, st, t=0.0, glow=0.0, full=1.0):
    """The rumen with its gas on top, the floating mat of grass and the soup below; the small honeycomb chamber in front of it.
    glow 0..1: the warm light of the microbes at work; full 0..1: how much grass is in there."""
    st.line(c, [(250, -360), (196, -338), (130, -322)], 22, RUMEN_PAL.line, 0.9)         # the gullet
    st.line(c, [(250, -360), (196, -338), (130, -322)], 16, RUMEN_PAL.base)
    st.part(c, lambda cc: ellipse(cc, 150, -218, 46, 40, 0.2), RUMEN_PAL, 150, -218, 46, seed=741)
    wall = lambda cc: smooth_path(cc, RUMEN_WALL, closed=True)
    wall(c)
    c.set_source_rgba(*RUMEN_PAL.base)
    c.fill()
    c.save()
    wall(c)
    c.clip()
    c.set_source_rgba(*hexc("#f3dcae"))
    c.paint()
    top = -322 + 40 * (1 - full)
    for dy, col in ((0, "#8fa24a"), (52, "#a88f46"), (96, "#846a30")):
        c.move_to(-300, -100)
        for i in range(31):
            x = -240 + i * 14
            c.line_to(x, top + dy + 5 * math.sin(x * 0.045 + t * 1.6 + dy))
        c.line_to(300, -100)
        c.close_path()
        c.set_source_rgba(*hexc(col))
        c.fill()
    for i in range(34):                                      # stalks in the mat
        x, y = -220 + (i * 61) % 350, top + 8 + (i * 29) % 70
        st.line(c, [(x, y + 2 * math.sin(t * 1.4 + i)), (x + 24, y - 8 + (i * 7) % 18)], 4.5, hexc(("#cfdc92", "#5f7a2e", "#b7c66c")[i % 3]), 0.9)
    if glow > 0:
        g = cairo.RadialGradient(RUMEN[0], RUMEN[1], 10, RUMEN[0], RUMEN[1], 190)
        g.add_color_stop_rgba(0, 1, 0.86, 0.36, 0.55 * glow)
        g.add_color_stop_rgba(1, 1, 0.8, 0.3, 0)
        c.set_source(g)
        c.paint()
        for i in range(46):                                  # the crowd, far too small to see one by one
            x, y = -205 + (i * 83) % 320, -318 + (i * 47) % 140
            a = glow * (0.45 + 0.55 * math.sin(t * 2.6 + i * 1.9) ** 2)
            c.arc(x + 4 * math.sin(t + i), y + 4 * math.cos(t * 1.2 + i), 3.6, 0, TAU)
            c.set_source_rgba(1, 0.93, 0.5, a)
            c.fill()
    c.restore()
    for w, col in ((11, RUMEN_PAL.line), (6.5, RUMEN_PAL.light)):
        wall(c)
        c.set_source_rgba(*col)
        c.set_line_width(w)
        c.stroke()
