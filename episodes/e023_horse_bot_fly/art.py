"""Small shared drawings for episode 023: droppings, the wide wet tongue seen very close, the egg knife, the vet by the horse."""
import math

import cairo

from characters import person
from engine.core import TAU, Palette, ellipse, hexc, lerp, mix, rng, rounded_rect, smooth_path

DUNG = Palette("#7a6438", "#a38b56", "#54421f", "#2f2410")
PINK = Palette("#e88e92", "#f9bcba", "#c4656c", "#7a343c")
SHIRT = Palette("#5f86a8", "#93b4cf", "#3f617f", "#22384c")
BOOT = Palette("#5b4636", "#83694f", "#3a2b20", "#1f160f")


def dropping(c, st, x, y, s=1.0, ang=0.0, seed=1):
    """One rounded ball of horse dropping, full of chopped grass; s = 1 is 100 px across."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)

    def ball(cc):
        smooth_path(cc, [(-48, 4), (-38, -26), (-6, -38), (30, -32), (50, -4), (40, 26), (6, 38), (-32, 30)], closed=True)
    ball(c)
    c.set_source_rgba(*DUNG.base)
    c.fill()
    st.part(c, ball, DUNG, -6, -10, 46, seed=2460 + seed)
    c.save()
    ball(c)
    c.clip()
    r = rng(400 + seed)
    for _ in range(42):
        px, py, a = r.uniform(-48, 48), r.uniform(-36, 36), r.uniform(0, 3.1)
        L = r.uniform(5, 13)
        c.move_to(px, py)
        c.line_to(px + math.cos(a) * L, py + math.sin(a) * L)
        c.set_source_rgba(*hexc(r.choice(("#c3ab6c", "#96864a", "#4a3a1c")))[:3], 0.75)
        c.set_line_width(r.uniform(1.6, 3))
        c.stroke()
    c.restore()
    c.restore()


PILE = [(-150, -44, 1.25, 0.1), (150, -40, 1.2, -0.2), (0, -46, 1.35, 0.3), (-78, -120, 1.25, -0.3), (82, -118, 1.2, 0.2), (4, -182, 1.15, -0.1)]


def pile(c, st, x, y, s=1.0):
    for i, (dx, dy, k, a) in enumerate(PILE):
        dropping(c, st, x + dx * s, y + dy * s, k * s * 1.12, a, i)


def big_tongue(c, st, x, y, t, ang=0.0, size=1.0):
    """The tip of the horse's tongue, so close that it fills half the picture: (x, y) = the middle of its front edge, `ang` = the way
    it points. A broad, flattish tip with a groove down the middle, rough with fine bumps and wet."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(size, size)

    def path(cc):
        smooth_path(cc, [(-2400, -520), (-900, -560), (-420, -520), (-150, -390), (-28, -190), (4, 10), (-30, 220), (-170, 420), (-450, 540),
                         (-950, 570), (-2400, 540)], closed=True)
    path(c)
    g = cairo.LinearGradient(0, -560, 0, 580)
    for u, col in ((0, "#f5b3b1"), (0.25, "#f0a2a3"), (0.5, "#dd7f85"), (0.62, "#e48d91"), (1, "#b95a63")):
        g.add_color_stop_rgba(u, *hexc(col))
    c.set_source(g)
    c.fill_preserve()
    c.set_source_rgba(*PINK.line[:3], 0.85)
    c.set_line_width(8)
    c.stroke()
    c.save()
    path(c)
    c.clip()
    r = rng(31)
    for _ in range(900):                                     # the fine soft bumps that make it rough
        px, py, k = r.uniform(-1300, 10), r.uniform(-560, 570), r.uniform(7, 15)
        ellipse(c, px + 3, py + 4, k, k * 0.8)
        c.set_source_rgba(*PINK.dark[:3], 0.30)
        c.fill()
        ellipse(c, px, py, k, k * 0.8)
        c.set_source_rgba(*PINK.light[:3], 0.38)
        c.fill()
    for dy, w, col, a in ((0, 46, PINK.dark, 0.35), (0, 20, PINK.line, 0.30), (-22, 10, PINK.light, 0.6)):      # the groove down the middle
        smooth_path(c, [(-2000, 40 + dy), (-900, 10 + dy), (-420, 24 + dy), (-150, 8 + dy)])
        c.set_source_rgba(*col[:3], a)
        c.set_line_width(w)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()
    for pts, w, a in (([(-900, -470), (-430, -430), (-180, -310), (-76, -150)], 20, 0.50), ([(-46, -60), (-40, 10)], 14, 0.45),
                      ([(-700, 300), (-420, 330), (-250, 290)], 12, 0.25)):
        smooth_path(c, pts)                                  # wet shine
        c.set_source_rgba(1, 1, 1, a)
        c.set_line_width(w)
        c.stroke()
    c.restore()
    c.restore()


def knife(c, st, x, y, s=1.0, ang=0.0):
    """A bot egg knife: a short blunt blade with a toothed edge, in a wooden handle. (x, y) = middle of the blade, handle to the left."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)

    def blade(cc):
        cc.move_to(-92, -16)
        cc.line_to(70, -20)
        cc.curve_to(98, -16, 100, 8, 82, 14)
        cc.line_to(-92, 16)
        cc.close_path()
    blade(c)
    c.set_source_rgba(*hexc("#b9c2c6"))
    c.fill()
    st.part(c, blade, Palette("#b9c2c6", "#eef3f4", "#7f8b91", "#38424a"), 0, -6, 60, seed=2470)
    for k in range(15):                                      # blunt teeth along the lower edge
        st.line(c, [(-80 + 11 * k, 14), (-80 + 11 * k, 6)], 3, hexc("#59656c"), 0.8)

    def handle(cc):
        rounded_rect(cc, -260, -22, 172, 44, 20)
    handle(c)
    c.set_source_rgba(*hexc("#a8693a"))
    c.fill()
    st.part(c, handle, Palette("#a8693a", "#d69a62", "#754420", "#3d2210"), -170, -8, 70, seed=2471)
    c.restore()


def fist(c, st, x, y, s=1.0, front=False):
    """A fist round a level handle whose middle is at (x, y). front=False: sleeve and hand, behind the handle; True: the fingers over it."""
    sk = person.SKIN
    c.save()
    c.translate(x, y)
    c.scale(s, s)

    def part(path, pal, cx, cy, r, seed):
        path(c)
        c.set_source_rgba(*pal.base)
        c.fill()
        st.part(c, path, pal, cx, cy, r, seed=seed)
    if not front:
        def wrist(cc):
            cc.move_to(-250, 96)
            cc.line_to(-70, -8)
            cc.line_to(-20, 84)
            cc.line_to(-206, 186)
            cc.close_path()

        def sleeve(cc):
            cc.move_to(-700, 330)
            cc.line_to(-196, 40)
            cc.line_to(-130, 160)
            cc.line_to(-700, 500)
            cc.close_path()

        def palm(cc):
            smooth_path(cc, [(-88, -20), (-40, -44), (40, -44), (84, -22), (90, 30), (62, 74), (0, 88), (-62, 74), (-92, 30)], closed=True)
        part(wrist, sk, -130, 80, 90, 2492)
        part(sleeve, SHIRT, -420, 230, 180, 2493)
        part(palm, sk, -10, 10, 80, 2494)
    else:
        for i, (dx, ry) in enumerate(((-58, 40), (-20, 45), (18, 45), (55, 40))):
            def finger(cc, dx=dx, ry=ry):
                rounded_rect(cc, dx - 19, -32, 38, ry * 2 + 2, 19)
            part(finger, sk, dx - 4, -10, 30, 2495 + i)

        def thumb(cc):
            smooth_path(cc, [(58, -46), (104, -44), (126, -30), (118, -14), (84, -16), (54, -22)], closed=True)
        part(thumb, sk, 90, -34, 30, 2499)
    c.restore()


def vet(c, st, x, y, s, t, blink, target):
    """The vet standing at (x, y = feet), one arm out to `target` (world), holding a paste syringe there. s = world px per head unit."""
    hy = y - 2140 * s
    for m in (-1, 1):                                        # trousers and boots
        rounded_rect(c, x + (m * 70 - 62) * s, hy + 1380 * s, 124 * s, 640 * s, 30 * s)
        c.set_source_rgba(*person.SCRUB.dark)
        c.fill()
        ellipse(c, x + (m * 70 + 24) * s, hy + 2080 * s, 120 * s, 62 * s)
        c.set_source_rgba(*BOOT.base)
        c.fill_preserve()
        c.set_source_rgba(*BOOT.line)
        c.set_line_width(10 * s)
        c.stroke()
    person.draw_body(c, st, x, hy, s)
    sh, el = (x + 190 * s, hy + 300 * s), (x + 380 * s, hy + 520 * s)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for w, col in ((136, person.COAT.line), (122, person.COAT.base)):
        c.move_to(*sh)
        c.line_to(*el)
        c.set_source_rgba(*col)
        c.set_line_width(w * s)
        c.stroke()
    tx, ty = target
    a = math.atan2(ty - el[1], tx - el[0])
    c.save()                                                 # the paste syringe, tip in the corner of his mouth
    c.translate(tx, ty)
    c.rotate(a)
    for x0, x1, w, col in ((-330, -60, 60, "#f4f6f4"), (-60, 0, 26, "#e6ebe9"), (-520, -330, 22, "#dfe5e4"), (-540, -520, 74, "#cfd8d6")):
        rounded_rect(c, x0 * s, -w / 2 * s, (x1 - x0) * s, w * s, 8 * s)
        c.set_source_rgba(*hexc(col))
        c.fill_preserve()
        c.set_source_rgba(*hexc("#4d5c60"))
        c.set_line_width(7 * s)
        c.stroke()
    rounded_rect(c, -300 * s, -20 * s, 190 * s, 40 * s, 8 * s)
    c.set_source_rgba(*hexc("#8fc7bd"))
    c.fill()
    c.restore()
    gx, gy = tx - 250 * s * math.cos(a), ty - 250 * s * math.sin(a)
    person.draw_hand(c, st, gx, gy - 10 * s, el, s * 1.25)
    d = math.hypot(gx - el[0], gy - el[1])
    wr = (gx + (el[0] - gx) * 130 * s / d, gy + (el[1] - gy) * 130 * s / d)
    sh0 = (sh[0] - 34 * s, sh[1] - 14 * s)
    for w, col in ((136, person.COAT.line), (124, mix(person.COAT.base, person.COAT.dark, 0.18))):       # one sleeve, bent at the elbow
        c.move_to(*sh0)
        c.line_to(*el)
        c.line_to(*wr)
        c.set_source_rgba(*col)
        c.set_line_width(w * s)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.set_line_cap(cairo.LINE_CAP_BUTT)
        c.stroke()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    person.draw_head(c, st, x, hy, s, t, ang=0.05 * math.sin(t * 1.1) + 0.05, blink=blink, look=(0.9, -0.5))
