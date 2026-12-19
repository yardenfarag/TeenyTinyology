"""Backgrounds for episode 018. World coords: 1080 x HH, the visible band is y 170..2090 (scenes are drawn 170 px higher).

beach()        the gravel beach of Península Valdés, Argentina: pale cliffs, grey-green sea, shingle; seals lie at BEACH_GROUND
surf(c, t)     the small waves behind the beach (per frame)
wash(c, t, x)  a sheet of shallow sea in front, its foam edge at x (per frame): drawn over a seal that is wading in
open_sea(c, t, depth, flow)  open water by depth 0 (sunlit) .. 1 (2,000 m: black-blue), specks streaming by `flow` px
shallow()      a sunny shallow pool seen from the side: where a pup learns to swim
skin(kind)     the skin of a back flipper from above at a louse's scale (~62 px per mm at s = 1): "mum" | "pup" | "silver"
hair(...)      one stiff flat hair, drawn per frame (Bubbles holds on to them)
lab()          a quiet bench for the pressure test
"""
import math

import cairo

from engine.backgrounds import HH, _cached, _grad
from engine.core import TAU, W, clamp, ellipse, hexc, lerp, mix, new_surface, rng, smooth_path

BEACH_GROUND = 1330
SEA_Y = 1010


def beach(seed=181):
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 170, SEA_Y, [(0, "#b9cfd8"), (0.55, "#dbe6e4"), (1, "#f2ecdd")])
        c.paint()
        for _ in range(26):                                  # thin high cloud
            x, y = r.uniform(-60, W), r.uniform(230, 760)
            ellipse(c, x, y, r.uniform(90, 260), r.uniform(9, 26), r.uniform(-0.05, 0.05))
            c.set_source_rgba(1, 1, 1, r.uniform(0.10, 0.26))
            c.fill()

        def cliff(pts, top, low, seams):
            smooth_path(c, pts)
            c.line_to(pts[-1][0], SEA_Y + 60)
            c.line_to(pts[0][0], SEA_Y + 60)
            c.close_path()
            g = cairo.LinearGradient(0, min(p[1] for p in pts), 0, SEA_Y + 40)
            g.add_color_stop_rgba(0, *hexc(top))
            g.add_color_stop_rgba(1, *hexc(low))
            c.set_source(g)
            c.fill_preserve()
            c.save()
            c.clip()
            y0 = min(p[1] for p in pts)
            for i in range(seams):                           # flat beds of pale rock
                y = y0 + 18 + i * 21
                c.move_to(pts[0][0], y)
                for x in range(int(pts[0][0]), int(pts[-1][0]) + 30, 30):
                    c.line_to(x, y + 3 * math.sin(x / 47 + i * 1.7) + 2 * math.sin(x / 17 + i))
                c.set_source_rgba(*hexc("#8d7350" if i % 2 else "#fff2d2")[:3], 0.22)
                c.set_line_width(r.uniform(3, 9))
                c.stroke()
            for _ in range(9):                               # gullies
                x = r.uniform(pts[0][0], pts[-1][0])
                c.move_to(x, y0 + r.uniform(0, 40))
                c.curve_to(x + 8, y0 + 70, x - 10, y0 + 120, x + r.uniform(-16, 16), SEA_Y + 20)
                c.set_source_rgba(*hexc("#7d6543")[:3], 0.13)
                c.set_line_width(r.uniform(6, 16))
                c.stroke()
            c.restore()
        cliff([(-40, 900), (120, 886), (330, 892), (520, 905), (700, 935), (820, 975), (900, 1012)], "#d9c9a4", "#bda780", 5)
        cliff([(-40, 812), (90, 798), (230, 806), (330, 828), (400, 880), (470, 960), (540, 1014)], "#e6d3a6", "#b99b6c", 10)
        for _ in range(60):                                  # steppe bushes on top
            x = r.uniform(-20, 320)
            ellipse(c, x, 803 + 0.06 * abs(x - 120) + r.uniform(-4, 4), r.uniform(7, 18), r.uniform(4, 8))
            c.set_source_rgba(*hexc("#8a8a58")[:3], 0.8)
            c.fill()
        _grad(c, SEA_Y, SEA_Y + 130, [(0, "#8fb0b4"), (0.5, "#6f999d"), (1, "#7fa8a4")])      # the sea
        c.rectangle(0, SEA_Y, W, 140)
        c.fill()
        for _ in range(70):
            x, y = r.uniform(0, W), SEA_Y + r.uniform(3, 110)
            c.move_to(x, y)
            c.line_to(x + r.uniform(20, 70), y)
            c.set_source_rgba(1, 1, 1, r.uniform(0.08, 0.28))
            c.set_line_width(r.uniform(1.5, 3))
            c.stroke()
        # shingle: wet and dark at the water, dry and pale in front
        top = [(-20, 1118), (200, 1106), (460, 1120), (760, 1104), (1100, 1122)]
        smooth_path(c, top)
        c.line_to(1100, HH)
        c.line_to(-20, HH)
        c.close_path()
        g = cairo.LinearGradient(0, 1100, 0, HH)
        for u, col in ((0, "#8d8676"), (0.06, "#a89e88"), (0.22, "#c6b99d"), (0.6, "#b5a68a"), (1, "#8f8169")):
            g.add_color_stop_rgba(u, *hexc(col))
        c.set_source(g)
        c.fill_preserve()
        c.save()
        c.clip()
        cols = ["#8e8a80", "#b8ada0", "#d8ccb6", "#76706a", "#a58a72", "#c9b79a", "#e6dccb", "#9a9690"]
        for i in range(3600):                                # pebbles, bigger towards us
            y = 1112 + (HH - 1112) * (i / 3600) ** 1.15
            k = lerp(0.22, 1.5, (y - 1112) / (HH - 1112))
            x = r.uniform(-20, W + 20)
            q = r.uniform(5, 15) * k
            ellipse(c, x, y + q * 0.35, q * 1.1, q * 0.55, 0)
            c.set_source_rgba(0.28, 0.22, 0.14, 0.22)
            c.fill()
            ellipse(c, x, y, q, q * r.uniform(0.5, 0.72), r.uniform(-0.3, 0.3))
            c.set_source_rgba(*mix(hexc(r.choice(cols)), hexc("#c6b99d"), 0.35)[:3], 0.88)
            c.fill()
            if q > 9:
                ellipse(c, x - q * 0.25, y - q * 0.22, q * 0.4, q * 0.14, 0)
                c.set_source_rgba(1, 1, 0.96, 0.28)
                c.fill()
        for _ in range(13):                                  # strands of kelp
            x, y = r.uniform(0, W), r.uniform(1150, 1270) if r.random() < 0.6 else r.uniform(1500, 2050)
            k = lerp(0.5, 1.6, (y - 1112) / (HH - 1112))
            pts = [(x + j * 26 * k, y + 8 * k * math.sin(j * 1.9 + x)) for j in range(5)]
            smooth_path(c, pts)
            c.set_source_rgba(*hexc("#5d4a2c")[:3], 0.75)
            c.set_line_width(6 * k)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.stroke()
        c.restore()
        return s
    return _cached(("e018beach", seed), build)


def surf(c, t):
    """Small waves running up the far edge of the beach."""
    for i in range(3):
        k = ((t * 0.28 + i / 3) % 1.0)
        y = SEA_Y + 46 + 66 * k
        a = math.sin(math.pi * k) ** 0.7
        pts = [(x, y + 5 * math.sin(x / 90 + i * 2 + t * 0.6) + 3 * math.sin(x / 31 + i)) for x in range(-20, W + 60, 40)]
        smooth_path(c, pts)
        c.set_source_rgba(1, 1, 1, 0.75 * a)
        c.set_line_width(3 + 7 * k)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()
        smooth_path(c, [(x_, y_ + 9) for x_, y_ in pts])
        c.set_source_rgba(0.25, 0.4, 0.42, 0.20 * a)
        c.set_line_width(7)
        c.stroke()


def wash(c, t, x, y0=1104, a=1.0, side=1, over=None):
    """A sheet of shallow sea covering everything beyond its foam edge at x (side 1 = to the right, -1 = to the left).
    Draw it once behind the seal, then again with over=waterline: only the water in front of that line, over his belly."""
    edge = []
    for i in range(16):
        y = y0 + i * (HH - y0) / 15
        edge.append((x + side * (-0.55 * (y - y0) * 0.45 + 20 * math.sin(i * 1.1 + t * 1.3) + 9 * math.sin(i * 2.7 - t * 2.1)), y))
    far = W + 60 if side > 0 else -60
    c.save()
    if over is not None:
        c.rectangle(-100, over, W + 200, HH)
        c.clip()
        c.push_group()
    smooth_path(c, edge)
    c.line_to(far, HH + 10)
    c.line_to(far, y0)
    c.close_path()
    g = cairo.LinearGradient(0, y0, 0, HH)
    g.add_color_stop_rgba(0, *hexc("#7fa8a4")[:3], 0.97 * a)
    g.add_color_stop_rgba(0.35, *hexc("#6a9fa2")[:3], 0.90 * a)
    g.add_color_stop_rgba(1, *hexc("#3f7379")[:3], 0.95 * a)
    c.set_source(g)
    c.fill_preserve()
    c.clip()
    r = rng(5)
    for i in range(46):                                      # ripples
        y = y0 + 12 + (HH - y0) * r.random()
        xx = r.uniform(-100, W) + 26 * math.sin(t * 0.8 + i)
        L = r.uniform(40, 150)
        c.move_to(xx, y)
        c.curve_to(xx + L * 0.3, y - 7, xx + L * 0.7, y + 7, xx + L, y)
        c.set_source_rgba(1, 1, 1, r.uniform(0.10, 0.30) * a)
        c.set_line_width(r.uniform(2, 4.5))
        c.stroke()
    if over is not None:                                     # the water in front: its foam edge, soft at the waterline
        c.reset_clip()
        for off, w, al in ((0, 15, 0.92), (side * 24, 6, 0.6), (side * 46, 4, 0.35)):
            smooth_path(c, [(x_ + off, y_) for x_, y_ in edge])
            c.set_source_rgba(1, 1, 1, al * a)
            c.set_line_width(w)
            c.stroke()
        g = c.pop_group()
        m = cairo.LinearGradient(0, over, 0, over + 34)
        m.add_color_stop_rgba(0, 0, 0, 0, 0.35)
        m.add_color_stop_rgba(1, 0, 0, 0, 1)
        c.set_source(g)
        c.mask(m)
        c.restore()
        return
    c.restore()
    for off, w, al in ((0, 15, 0.92), (side * 24, 6, 0.6), (side * 46, 4, 0.35)):
        smooth_path(c, [(x_ + off, y_) for x_, y_ in edge])
        c.set_source_rgba(1, 1, 1, al * a)
        c.set_line_width(w)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.stroke()


SEA_STOPS = [(0.00, ("#bfe6e6", "#5fb0bb", "#2b7688")), (0.10, ("#6fb9c4", "#2f7f94", "#17546c")), (0.35, ("#2d6f88", "#174a63", "#0d3149")),
             (0.70, ("#143f57", "#0c2a40", "#081d30")), (1.00, ("#0c2438", "#08192a", "#050f1c"))]


def open_sea(c, t, depth=0.1, flow=0.0, rays=True, snow=70, seed=7, drift=0.0):
    """flow: total distance the specks have run up the frame (px); drift: the same sideways (px, to the left)."""
    d = clamp(depth)
    for (d0, c0), (d1, c1) in zip(SEA_STOPS, SEA_STOPS[1:]):
        if d <= d1:
            k = (d - d0) / (d1 - d0)
            cols = [mix(hexc(a), hexc(b), k) for a, b in zip(c0, c1)]
            break
    g = cairo.LinearGradient(0, 170, 0, 2090)
    for u, col in zip((0, 0.5, 1), cols):
        g.add_color_stop_rgba(u, *col[:3], 1)
    c.set_source(g)
    c.paint()
    r = rng(seed)
    ra = max(0.0, 1 - d / 0.30)
    if rays and ra > 0.02:
        for i in range(8):
            x0 = r.uniform(-260, W) + 24 * math.sin(t * 0.4 + i)
            w = r.uniform(50, 120)
            c.move_to(x0, 100)
            c.line_to(x0 + w, 100)
            c.line_to(x0 + w * 2.2 + 330, 2100)
            c.line_to(x0 + 330 - w * 0.4, 2100)
            c.close_path()
            g = cairo.LinearGradient(0, 100, 0, 1800)
            g.add_color_stop_rgba(0, 1, 1, 0.94, 0.17 * ra * (0.7 + 0.3 * math.sin(t * 0.9 + i * 2)))
            g.add_color_stop_rgba(1, 1, 1, 0.94, 0)
            c.set_source(g)
            c.fill()
    for i in range(snow):                                    # drifting specks: the speed shows
        x, y, q = r.uniform(0, W + 80), r.uniform(0, 2000), r.uniform(1.4, 4.2)
        k = 0.5 + q / 4.2 * 0.7
        x = (x - drift * k + 12 * math.sin(t * 0.5 + i)) % (W + 80) - 40
        y = 130 + (y - flow * k) % 2000
        c.arc(x, y, q, 0, TAU)
        c.set_source_rgba(0.93, 0.98, 1, lerp(0.42, 0.30, d) * (0.5 + 0.5 * math.sin(i * 2.1) ** 2))
        c.fill()


def shallow(seed=183):
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 170, HH, [(0, "#d9f1ea"), (0.25, "#9dd6d0"), (0.7, "#5fa9a8"), (1, "#3d7f80")])
        c.paint()
        c.move_to(0, 470)
        for x in range(0, W + 20, 20):
            c.line_to(x, 470 + 10 * math.sin(x / 70) + 4 * math.sin(x / 23))
        c.line_to(W, 0)
        c.line_to(0, 0)
        c.close_path()
        c.set_source_rgba(*hexc("#f1fbf6"))
        c.fill_preserve()
        c.set_source_rgba(1, 1, 1, 0.9)
        c.set_line_width(7)
        c.stroke()
        for _ in range(9):
            x0 = r.uniform(-200, W)
            c.move_to(x0, 470)
            c.line_to(x0 + 70, 470)
            c.line_to(x0 + 330, 1600)
            c.line_to(x0 + 150, 1600)
            c.close_path()
            g = cairo.LinearGradient(0, 470, 0, 1600)
            g.add_color_stop_rgba(0, 1, 1, 0.92, 0.28)
            g.add_color_stop_rgba(1, 1, 1, 0.92, 0.02)
            c.set_source(g)
            c.fill()
        c.move_to(0, 1440)
        c.curve_to(300, 1400, 700, 1470, W, 1420)
        c.line_to(W, HH)
        c.line_to(0, HH)
        c.close_path()
        _grad(c, 1400, HH, [(0, "#b9b596"), (1, "#7d8468")])
        c.fill_preserve()
        c.save()
        c.clip()
        for i in range(900):
            y = 1410 + 750 * (i / 900) ** 1.2
            q = r.uniform(7, 20) * lerp(0.6, 1.7, (y - 1410) / 750)
            ellipse(c, r.uniform(0, W), y, q, q * 0.6, r.uniform(-0.3, 0.3))
            c.set_source_rgba(*mix(hexc(r.choice(["#8e8a80", "#d8ccb6", "#a58a72", "#e6dccb", "#7c8478"])), hexc("#8fb5a8"), 0.3)[:3], 0.85)
            c.fill()
        c.restore()
        return s
    return _cached(("e018shallow", seed), build)


# ================================================================ the flipper, up close
SKINS = {"mum": ("#b08a66", "#d2ae86", "#7c5a3e", "#4c3524"), "pup": ("#4b4340", "#7a706b", "#2a2422", "#171210"),
         "silver": ("#8f8d89", "#c3c0ba", "#615e5b", "#37332f")}


def hair(c, x, y, L, ang, kind, w=10.0, sway=0.0, a=1.0, tone=0.5):
    """One flat stiff hair from its root (x, y), lying along ang; sway bends its tip."""
    base, light, dark, line = (hexc(q) for q in SKINS[kind])
    tip = x + math.cos(ang + sway) * L, y + math.sin(ang + sway) * L
    mid = x + math.cos(ang + sway * 0.25) * L * 0.5, y + math.sin(ang + sway * 0.25) * L * 0.5
    nx, ny = -math.sin(ang), math.cos(ang)
    for grow, col, al in ((2.4, line, 0.75), (0.0, mix(dark, light, tone), 1.0)):
        ww = w / 2 + grow
        c.move_to(x + nx * ww * 0.8, y + ny * ww * 0.8)
        c.curve_to(x + nx * ww, y + ny * ww, mid[0] + nx * ww, mid[1] + ny * ww, tip[0], tip[1])
        c.curve_to(mid[0] - nx * ww, mid[1] - ny * ww, x - nx * ww, y - ny * ww, x - nx * ww * 0.8, y - ny * ww * 0.8)
        c.close_path()
        c.set_source_rgba(*col[:3], al * a)
        c.fill()
    c.move_to(x + nx * w * 0.12, y + ny * w * 0.12)
    c.curve_to(lerp(x, mid[0], 0.6), lerp(y, mid[1], 0.6), mid[0], mid[1], lerp(mid[0], tip[0], 0.6), lerp(mid[1], tip[1], 0.6))
    c.set_source_rgba(*mix(light, (1, 1, 1, 1), 0.35)[:3], 0.45 * a)
    c.set_line_width(max(1.0, w * 0.16))
    c.stroke()


def skin(kind="mum", seed=185):
    """Leathery skin with short flat hairs lying down the frame."""
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        base, light, dark, line = (hexc(q) for q in SKINS[kind])
        c.set_source_rgba(*base)
        c.paint()
        for _ in range(150):
            ellipse(c, r.uniform(0, W), r.uniform(0, HH), r.uniform(60, 220), r.uniform(40, 120), r.uniform(0, 3))
            c.set_source_rgba(*(light if r.random() < 0.5 else dark)[:3], 0.07)
            c.fill()
        for i in range(21):                                  # shallow creases across the flipper
            y = i * HH / 20 + r.uniform(-34, 34)
            pts = [(x, y + 26 * math.sin(x / 190 + i * 1.9) + r.uniform(-9, 9)) for x in range(-40, W + 80, 80)]
            for dy, col, al, w in ((0, line, 0.24, 4), (5, light, 0.22, 5)):
                smooth_path(c, [(x_, y_ + dy) for x_, y_ in pts])
                c.set_source_rgba(*col[:3], al)
                c.set_line_width(w)
                c.stroke()
        for i in range(430):                                 # hairs, row behind row
            y = -90 + (HH + 90) * i / 430
            x = r.uniform(-20, W + 20)
            hair(c, x, y, r.uniform(120, 190), math.pi / 2 + r.gauss(0, 0.13), kind, r.uniform(7, 11), r.uniform(-0.12, 0.12), 0.80, r.uniform(0.25, 0.75))
        g = cairo.RadialGradient(W / 2, 1050, 200, W / 2, 1050, 1250)
        g.add_color_stop_rgba(0, 1, 0.97, 0.9, 0.10)
        g.add_color_stop_rgba(1, 0.1, 0.05, 0.02, 0.34)
        c.set_source(g)
        c.paint()
        return s
    return _cached(("e018skin", kind, seed), build)


def lab(seed=187):
    def build():
        s, c = new_surface(W, HH)
        r = rng(seed)
        _grad(c, 170, 1330, [(0, "#dfe9e4"), (1, "#c3d5d0")])
        c.paint()
        for x in (70, 560):                                  # a window onto the sea
            c.rectangle(x, 560, 450, 300)
            _grad(c, 560, 860, [(0, "#cfe3ea"), (0.55, "#eaf1ea"), (0.56, "#8fb4b6"), (1, "#7aa3a6")])
            c.fill_preserve()
            c.set_source_rgba(*hexc("#f7f4ea"))
            c.set_line_width(20)
            c.stroke()
        _grad(c, 1290, HH, [(0, "#c69a68"), (0.06, "#b48757"), (0.3, "#96693f"), (1, "#6f4a2c")])     # the wooden bench
        c.rectangle(0, 1290, W, HH - 1290)
        c.fill()
        for i in range(26):
            y = 1304 + i * 34
            c.move_to(0, y)
            for x in range(0, W + 40, 40):
                c.line_to(x, y + 4 * math.sin(x / 130 + i * 1.3))
            c.set_source_rgba(0.28, 0.15, 0.06, r.uniform(0.08, 0.2))
            c.set_line_width(r.uniform(2, 5))
            c.stroke()
        c.rectangle(0, 1284, W, 12)
        c.set_source_rgba(1, 0.93, 0.8, 0.5)
        c.fill()
        return s
    return _cached(("e018lab", seed), build)
