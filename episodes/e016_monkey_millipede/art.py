"""Extra drawings for e016: a person's hand, one finger out."""
import math

import cairo

from engine.core import Palette, ellipse, hexc, rounded_rect

SKIN = Palette("#c98e66", "#e6b58f", "#9d6844", "#4f2f1c")
SHIRT = Palette("#7f9bb5", "#a9c0d4", "#587490", "#2b3f52")
EDGE = hexc("#4f2f1c")


def hand(c, st, x, y, s=1.0, ang=0.0, stain=0.0, throb=1.0):
    """A hand reaching in from the right with the first finger out; (x, y) = the finger tip, ang = turn of the forearm.
    stain 0..1: the millipede's liquid turns the tip brown and the skin round it red."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    c.set_line_join(cairo.LINE_JOIN_ROUND)

    def cap(x0, y0, x1, y1, r0, r1):
        """A finger part: a rounded bar from (x0, y0) to (x1, y1)."""
        def f(cc):
            a = math.atan2(y1 - y0, x1 - x0)
            cc.arc(x0, y0, r0, a + math.pi / 2, a - math.pi / 2)
            cc.arc(x1, y1, r1, a - math.pi / 2, a + math.pi / 2)
            cc.close_path()
        return f
    # the three bent fingers behind, farthest first
    for x0, y0, x1, y1 in ((112, 64, 150, 66), (98, 48, 150, 50), (88, 30, 145, 34)):
        f = cap(x0, y0, x1, y1, 15, 17)
        c.new_path()
        f(c)
        st.part(c, f, SKIN, x0 + 10, y0, 30, seed=2660 + int(x0))
        c.new_path()
        c.arc(x0 + 3, y0, 9, 2.0, 4.0)
        c.set_source_rgba(*EDGE[:3], 0.35)
        c.set_line_width(2)
        c.stroke()
    paths = [cap(15, 0, 82, 2, 13.5, 16), cap(82, 2, 160, 14, 16.5, 22), lambda cc: ellipse(cc, 178, 30, 52, 44, 0.1), cap(200, 22, 420, 22, 34, 46)]
    st.silhouette(c, paths, SKIN, 150, 20, 120, seed=2661)
    for kx in (50, 88):                                      # creases over the finger joints
        for d in (-3, 3):
            c.new_path()
            c.arc(kx + d, 2, 13, -2.0, -1.1)
            c.set_source_rgba(*EDGE[:3], 0.38)
            c.set_line_width(2)
            c.stroke()
    ellipse(c, 15, -6, 10, 6, 0.0)                           # nail
    c.set_source_rgba(*hexc("#f0cdb4"))
    c.fill_preserve()
    c.set_source_rgba(*EDGE[:3], 0.45)
    c.set_line_width(2)
    c.stroke()
    th = cap(106, 58, 168, 42, 14, 19)                       # the thumb lies across the bent fingers
    st.part(c, th, SKIN, 130, 48, 40, seed=2662)
    ellipse(c, 103, 55, 7, 5.5, -0.3)
    c.set_source_rgba(*hexc("#f0cdb4")[:3], 0.9)
    c.fill()
    if stain > 0:
        c.save()
        for f in (cap(15, 0, 82, 2, 12.5, 15),):
            c.new_path()
            f(c)
            c.clip()
        g = cairo.RadialGradient(14, 4, 8, 22, 2, 58)
        g.add_color_stop_rgba(0, *hexc("#d8402f")[:3], 0.75 * stain * throb)
        g.add_color_stop_rgba(1, *hexc("#d8402f")[:3], 0)
        c.set_source(g)
        c.paint()
        for x0, y0, rx, ry in ((10, 6, 17, 9), (27, 8, 9, 6), (42, 9, 5, 3.4), (5, -3, 7, 8)):
            ellipse(c, x0, y0, rx, ry, 0.1)
            c.set_source_rgba(*hexc("#4e2a10")[:3], 0.85 * stain)
            c.fill()
        c.restore()
    sl = lambda cc: rounded_rect(cc, 300, -38, 900, 122, 16)
    st.part(c, sl, SHIRT, 400, 10, 160, seed=2663)
    c.move_to(330, -34)
    c.line_to(330, 80)
    c.set_source_rgba(*EDGE[:3], 0.5)
    c.set_line_width(3)
    c.stroke()
    c.restore()
