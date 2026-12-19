"""Props for episode 014: the film camera on its tripod and the three little sketches of ideas (lion, sun, fly)."""
import math

import cairo

from characters import mustard
from engine.core import TAU, Palette, ellipse, hexc, rounded_rect, smooth_path

INK = hexc("#3a2a1a")


def camera(c, st, x, y, s, t, rec=0.0):
    """A video camera seen from behind, filming away from us; (x, y) = the top of the tripod."""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for dx in (-104, 8, 112):                                # tripod
        for w, col in ((17, "#26262b"), (9, "#55555f")):
            c.move_to(dx * 0.10, 20)
            c.line_to(dx, 330 + (24 if dx == 8 else 0))
            c.set_source_rgba(*hexc(col))
            c.set_line_width(w)
            c.stroke()
    rounded_rect(c, -26, -6, 52, 36, 8)
    c.set_source_rgba(*hexc("#2d2d33"))
    c.fill()
    body = Palette("#3f3f48", "#6f6f7c", "#25252b", "#17171b")

    def box(cc):
        rounded_rect(cc, -78, -116, 130, 112, 22)
    box(c)
    c.set_source_rgba(*body.base)
    c.fill()
    st.part(c, box, body, -20, -64, 80, seed=2501)
    rounded_rect(c, -52, -136, 80, 24, 10)                   # handle
    c.set_source_rgba(*hexc("#2d2d33"))
    c.fill()
    rounded_rect(c, 56, -112, 148, 98, 10)                   # the little screen, folded out
    c.set_source_rgba(*hexc("#202025"))
    c.fill()
    rounded_rect(c, 64, -104, 132, 82, 6)
    c.set_source_rgba(*hexc("#b9d58e"))
    c.fill()
    c.save()
    rounded_rect(c, 64, -104, 132, 82, 6)
    c.clip()
    ellipse(c, 128, -44, 46, 30, 0)                          # a striped flank on it, and a fly
    c.set_source_rgba(*hexc("#f3ead8"))
    c.fill_preserve()
    c.clip()
    for k in range(6):
        c.rectangle(84 + k * 17, -90, 8, 90)
        c.set_source_rgba(*hexc("#2c2422"))
        c.fill()
    c.restore()
    a = t * 2.6
    c.arc(130 + 34 * math.cos(a), -84 + 9 * math.sin(a * 1.7), 4, 0, TAU)
    c.set_source_rgba(*INK)
    c.fill()
    c.arc(-52, -90, 8.5, 0, TAU)                             # recording
    c.set_source_rgba(0.90, 0.22, 0.18, 1 if rec and (t * 1.3) % 1 < 0.62 else 0.25)
    c.fill()
    c.restore()


def _disc(c, x, y, r, k):
    for dy, g, a in ((8, 8, 0.07), (4, 4, 0.09)):
        c.arc(x, y + dy, r + g, 0, TAU)
        c.set_source_rgba(0.3, 0.2, 0.1, a)
        c.fill()
    c.arc(x, y, r, 0, TAU)
    c.set_source_rgba(*hexc("#fffaf0"))
    c.fill_preserve()
    c.set_source_rgba(*(hexc("#f2b84b") if k else hexc("#d8c39c")))
    c.set_line_width(5 + 7 * k)
    c.stroke()


def idea(c, st, kind, x, y, r, t, k=0.0, alpha=1.0):
    """One idea, as a small drawing in a circle; k = how strongly it is picked out (gold ring)."""
    c.save()
    c.push_group()
    _disc(c, x, y, r, k)
    c.save()
    c.translate(x, y)
    c.scale(r / 120, r / 120)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    if kind == "lion":
        for i in range(18):                                  # mane
            a = i * TAU / 18 + 0.05 * math.sin(t * 1.4 + i)
            ellipse(c, math.cos(a) * 50, math.sin(a) * 50 + 2, 24, 14, a)
            c.set_source_rgba(*hexc("#a9682f" if i % 2 else "#8f5526"))
            c.fill()
        for sx in (-1, 1):
            c.arc(sx * 37, -38, 14, 0, TAU)
            c.set_source_rgba(*hexc("#d99a4e"))
            c.fill()

        def face(cc):
            smooth_path(cc, [(-46, -12), (-34, -42), (0, -50), (34, -42), (46, -12), (34, 30), (0, 46), (-34, 30)], closed=True)
        face(c)
        c.set_source_rgba(*hexc("#e3aa5e"))
        c.fill()
        st.part(c, face, Palette("#e3aa5e", "#f6cf8e", "#b97d38", "#5a3718"), 0, 0, 50, seed=2510)
        ellipse(c, 0, 24, 25, 17, 0)
        c.set_source_rgba(*hexc("#fbeccb"))
        c.fill()
        for sx in (-1, 1):
            st.eye(c, sx * 18, -8, 7.5, 1.0, (0, 0))
        smooth_path(c, [(-9, 10), (9, 10), (0, 20)], closed=True)
        c.set_source_rgba(*hexc("#5a3326"))
        c.fill()
        for sx in (-1, 1):
            c.move_to(0, 20)
            c.curve_to(2 * sx, 30, 12 * sx, 32, 16 * sx, 25)
            c.set_source_rgba(*hexc("#5a3326"))
            c.set_line_width(3)
            c.stroke()
    elif kind == "sun":
        for i in range(12):
            a = i * TAU / 12 + t * 0.25
            c.move_to(math.cos(a) * 56, math.sin(a) * 56)
            c.line_to(math.cos(a) * (76 + 5 * math.sin(t * 2 + i)), math.sin(a) * (76 + 5 * math.sin(t * 2 + i)))
            c.set_source_rgba(*hexc("#f0a93a"))
            c.set_line_width(10)
            c.stroke()
        g = cairo.RadialGradient(-12, -14, 4, 0, 0, 46)
        g.add_color_stop_rgba(0, *hexc("#ffe89a"))
        g.add_color_stop_rgba(1, *hexc("#f7b945"))
        c.arc(0, 0, 45, 0, TAU)
        c.set_source(g)
        c.fill()
    elif kind == "blood":
        def drop(cc):
            smooth_path(cc, [(0, -62), (20, -24), (40, 12), (34, 42), (0, 58), (-34, 42), (-40, 12), (-20, -24)], closed=True)
        drop(c)
        c.set_source_rgba(*hexc("#c9403a"))
        c.fill()
        st.part(c, drop, Palette("#c9403a", "#e8776a", "#962a28", "#6e1f1e"), 0, 0, 50, seed=2520)
        ellipse(c, -15, 12, 7, 15, 0.3)
        c.set_source_rgba(1, 0.92, 0.88, 0.75)
        c.fill()
    elif kind == "eggs":                                     # a neat heap of slim cream eggs on a leaf blade
        def leaf(cc):
            smooth_path(cc, [(-88, 34), (-40, 14), (20, 10), (88, 26), (34, 50), (-30, 54)], closed=True)
        leaf(c)
        c.set_source_rgba(*hexc("#7fa650"))
        c.fill()
        st.part(c, leaf, Palette("#7fa650", "#a5c672", "#587a35", "#3d5524"), 0, 34, 60, seed=2521)
        for row, n in enumerate((6, 5, 4, 2)):
            for i in range(n):
                ellipse(c, (i - (n - 1) / 2) * 17, 14 - 17 * row, 8, 14, 0.18)
                c.set_source_rgba(*hexc("#f3e6c4"))
                c.fill_preserve()
                c.set_source_rgba(*hexc("#8a6a44"))
                c.set_line_width(2.4)
                c.stroke()
    else:
        mustard.draw(c, st, 12, 10, 0.76, fly=1, phase=t, happy=0.5)
    c.restore()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def arrow(c, x, y, r, a):
    """A short soft arrow: this makes that."""
    if a <= 0:
        return
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgba(*hexc("#5a3a22")[:3], 0.8 * a)
    c.set_line_width(9)
    c.move_to(x - r, y)
    c.line_to(x - r + 2 * r * a, y)
    c.stroke()
    tip = x - r + 2 * r * a
    c.move_to(tip - 18, y - 17)
    c.line_to(tip, y)
    c.line_to(tip - 18, y + 17)
    c.stroke()


def wisps(c, x, y, t, col, a, n=4):
    """Smell: soft curling ribbons that rise off a back and fade."""
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        u = (t * 0.28 + i / n) % 1.0
        px, py = x + (i - (n - 1) / 2) * 46, y - 70 * u
        smooth_path(c, [(px + 13 * math.sin(k * 0.75 + t * 1.6 + i * 1.3) * (0.4 + k / 9), py - 9 * k) for k in range(10)])
        c.set_source_rgba(*hexc(col)[:3], a * math.sin(math.pi * u) * 0.9)
        c.set_line_width(8)
        c.stroke()
