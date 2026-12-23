"""Scenery for episode 036: the whistling-thorn tree (Vachellia drepanolobium, unnamed prop), drawn in code.

Must-haves (from field-guide descriptions and photos of the species):
  1. A small tree or shrub, usually 2-3 m where lions hide (1-6 m in all), often with SEVERAL stems from the ground.
  2. Grey-black bark; thin zig-zag twigs.
  3. A flat-ish, open, see-through crown of tiny feathery (twice-divided) grey-green leaves.
  4. LONG straight white spines in pairs at the nodes (up to about 7 cm).
  5. At many nodes the two spines grow from one swollen round bulb, about 2-3 cm across: green-purple when young,
     dark purple-black and glossy when old, with small round holes that the ants chew. Wind over the holes whistles.
  6. Inside a bulb: one hollow room where the acacia ants keep their eggs, grubs and pupae.

Units: the tree is drawn on Ziggy's scale. At s = 1, 1 m = UNITS_PER_M units, so a tree drawn at the same s as
characters/ziggy.py stands at its true height beside him (Ziggy's withers ~0.85 m = 402 units).

draw_tree(c, st, x, y, s, seed=1, broken=0, bare=0, sway=0, h=2.5, galls=1, gall_k=2.5)
      (x, y) = the ground at the foot of the stems. broken 0 standing .. 1 an elephant has snapped the stems: stumps
      with splintered ends stay, the top falls over to the right and lies on the ground. bare 0 in leaf .. 1 stripped.
      sway = how far the crown leans in the wind (about -0.04 .. 0.04; animate it with a sine). h = height in metres.
      gall_k: the bulbs are drawn this many times their true size, so they still read in a wide shot (1 = true).
draw_stand(c, st, x, y, s, n=5, seed=3, width=None, bare=0, sway=0)  a thicket of several trees (where a lioness hides).
draw_thorn(c, st, x, y, s, hole=True, cut=0, inside=None, t=0, young=0, seed=2)
      the close-up: one bulb on a twig with its two spines. (x, y) = the middle of the bulb; at s = 1 the bulb is
      THORN_R * 2 = 200 units across (1 cm = 80 units; ants at true size: chili.draw(..., s * ANT_K)).
      cut 0 whole .. 1 the near wall cut away (it opens from the middle out); inside(c, cx, cy, r) draws what lives in
      the room (world coords, clipped to it). hole: the small round door the ants chew (HOLE gives where).
"""
import math

import cairo

from engine.core import TAU, Palette, clamp, ease, ellipse, hexc, lerp, mix, rng, shade

UNITS_PER_M = 402 / 0.85            # Ziggy's scale: his withers (402 units at s = 1) are about 0.85 m
THORN_R = 100.0                     # bulb radius in the close-up at s = 1 (a 2.5 cm bulb: 1 cm = 80 units)
ANT_K = 0.1                         # chili / nugget s per thorn s for true size (ants: 1 mm = 80 units)
HOLE = (0.55, 0.62)                 # where the door sits on the bulb (angle in rad from straight down, radius k)

BARK = Palette("#4e4642", "#8a8079", "#2a2422", "#1c1715")
BARK_FAR = Palette("#6b625c", "#9a918a", "#463e39")
WOOD = Palette("#e2cc9c", "#f6e8c8", "#b89a68", "#7a6040")
LEAF = hexc("#7f9150")
LEAF_L = hexc("#b0bd78")
LEAF_D = hexc("#4f6232")
SPINE = hexc("#f4efe2")
GALL = Palette("#3e2534", "#8a5c78", "#1d0f18", "#120810")
GALL_Y = Palette("#6c7a3a", "#a8b46a", "#3c4a1c", "#24300e")
INK = hexc("#2a1a10")


# ---------------------------------------------------------------- helpers
def _smooth(pts, n=6):
    m = len(pts)
    out = []
    for i in range(m - 1):
        p0 = pts[i - 1] if i > 0 else pts[i]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < m else p2
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[j] + (p2[j] - p0[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    out.append(tuple(pts[-1]))
    return out


def _band(ctr, w0, w1):
    """Closed outline of a tapering branch along centre line ctr (widths w0 at the start .. w1 at the end)."""
    n = len(ctr)
    a, b = [], []
    for i, (x, y) in enumerate(ctr):
        x0, y0 = ctr[max(0, i - 1)]
        x1, y1 = ctr[min(n - 1, i + 1)]
        d = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / d, (x1 - x0) / d
        w = lerp(w0, w1, i / max(1, n - 1)) / 2
        a.append((x + nx * w, y + ny * w))
        b.append((x - nx * w, y - ny * w))
    return a + b[::-1]


def _poly(pts):
    def path(cc):
        cc.move_to(*pts[0])
        for p in pts[1:]:
            cc.line_to(*p)
        cc.close_path()
    return path


def _part(c, st, pts, pal, seed, alpha=1.0):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    r = max(max(xs) - min(xs), max(ys) - min(ys)) / 2
    _poly(pts)(c)
    c.set_source_rgba(*pal.base[:3], alpha)
    c.fill()
    st.part(c, _poly(pts), pal, cx, cy, r, seed=seed, alpha=alpha)


def _stroke(c, pts, w, col, a=1.0):
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.set_source_rgba(col[0], col[1], col[2], a)
    c.set_line_width(w)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.stroke()


# ---------------------------------------------------------------- the tree's shape (cached per seed and height)
_TREES = {}


def _grow(seed, h):
    key = (seed, round(h, 3))
    if key in _TREES:
        return _TREES[key]
    r = rng(seed * 97 + 11)
    H = h * UNITS_PER_M
    stems, twigs, nodes, clumps = [], [], [], []
    ns = r.choice((3, 4, 4, 5))
    for i in range(ns):
        u = (i + 0.5) / ns - 0.5
        a = u * 0.7 + r.uniform(-0.06, 0.06)                  # lean from upright
        x0 = u * H * 0.06 + r.uniform(-4, 4)
        pts = [(x0, 0.0)]
        top = H * r.uniform(0.42, 0.56)
        zig = 1
        while -pts[-1][1] < top:
            seg = H * r.uniform(0.07, 0.1)
            zig = -zig
            aa = a + zig * 0.1
            pts.append((pts[-1][0] + seg * math.sin(aa), pts[-1][1] - seg * math.cos(aa)))
            a *= 1.03
        w0 = H * r.uniform(0.022, 0.03)
        stems.append((pts, w0, w0 * 0.55))
        for k in range(len(pts) // 3, len(pts)):              # spines along the stem's upper part
            nodes.append((pts[k], a, 0.6, r.random() < 0.25))
        nb = r.choice((2, 3))                                  # it forks into the crown
        for j in range(nb):
            ba = a + (j - (nb - 1) / 2) * 0.6 + r.uniform(-0.1, 0.1)
            bp = [pts[-1]]
            crown_top = H * r.uniform(0.86, 1.0)
            zig = 1
            while -bp[-1][1] < crown_top and len(bp) < 9:
                seg = H * r.uniform(0.06, 0.09)
                zig = -zig
                aa = ba + zig * 0.16
                bp.append((bp[-1][0] + seg * math.sin(aa), bp[-1][1] - seg * math.cos(aa)))
                ba = max(-1.0, min(1.0, ba * 1.06 + math.copysign(0.03, ba)))   # bends outward: a flat-topped crown
            stems.append((bp, w0 * 0.5, w0 * 0.18))
            clumps.append((bp[-1], H * r.uniform(0.11, 0.15)))
            for k in range(1, len(bp)):
                ang = math.atan2(bp[k][0] - bp[k - 1][0], -(bp[k][1] - bp[k - 1][1]))
                nodes.append((bp[k], ang, 0.8, r.random() < 0.4))
                if k >= 2 and r.random() < 0.75:               # side twigs with leaf sprays
                    side = r.choice((-1, 1))
                    ta = ang + side * r.uniform(0.6, 1.0)
                    tp = [bp[k]]
                    for _ in range(r.choice((2, 3))):
                        seg = H * r.uniform(0.04, 0.06)
                        tp.append((tp[-1][0] + seg * math.sin(ta), tp[-1][1] - seg * math.cos(ta)))
                        ta += side * 0.12
                        nodes.append((tp[-1], ta, 0.55, r.random() < 0.35))
                    twigs.append(tp)
                    clumps.append((tp[-1], H * r.uniform(0.07, 0.11)))
    for _ in range(4):                                         # fill the crown between the branch tips
        p, rr = r.choice(clumps)
        clumps.append(((p[0] + r.uniform(-1, 1) * rr, p[1] + r.uniform(0.2, 0.8) * rr), rr * 0.9))
    sprigs = []
    for (cx, cy), rr in clumps:
        for _ in range(int(rr / H * 420)):
            a = r.uniform(0, TAU)
            d = math.sqrt(r.random())
            sprigs.append((cx + math.cos(a) * d * rr, cy + math.sin(a) * d * rr * 0.55, r.uniform(-0.9, 0.9) + math.pi,
                           r.uniform(0.7, 1.2), r.random()))
    _TREES[key] = (H, stems, twigs, nodes, clumps, sprigs)
    return _TREES[key]


def _swayed(p, H, sway):
    x, y = p
    k = (max(0.0, -y) / H) ** 2
    return x + sway * H * k, y + abs(sway) * H * 0.1 * k


def _draw_sprig(c, x, y, L, a, tone, alpha):
    """A tiny feathery leaf: a midrib with little leaflets either side."""
    ca, sa = math.cos(a), math.sin(a)
    col = mix(LEAF_D, LEAF_L, tone)
    c.move_to(x, y)
    c.line_to(x + ca * L, y + sa * L)
    c.set_source_rgba(*LEAF_D[:3], 0.6 * alpha)
    c.set_line_width(max(0.8, L * 0.05))
    c.stroke()
    for i in range(1, 6):
        u = i / 6
        px, py = x + ca * L * u, y + sa * L * u
        for side in (-1, 1):
            lx, ly = -sa * side, ca * side
            ellipse(c, px + lx * L * 0.09, py + ly * L * 0.09, L * 0.1, L * 0.045, a + side * 1.1)
            c.set_source_rgba(*col[:3], 0.85 * alpha)
            c.fill()


def _gall(c, st, x, y, r, a, young=0.0, holes=1, seed=0):
    """A swollen bulb at a node, its two spines rising in a V from it."""
    pal = Palette(mix(GALL.base, GALL_Y.base, young), mix(GALL.light, GALL_Y.light, young),
                  mix(GALL.dark, GALL_Y.dark, young), GALL.line)
    pts = []
    for i in range(36):                                        # round, a little lobed at the top (two fused bases)
        u = i / 36 * TAU
        k = 1 + 0.08 * math.cos(2 * u) - 0.06 * math.exp(-((u - math.pi * 1.5) / 0.35) ** 2)
        pts.append((x + r * k * math.cos(u + a), y + r * k * 0.92 * math.sin(u + a)))
    _part(c, st, pts, pal, seed)
    st.shine(c, x - r * 0.3, y - r * 0.35, r * 0.35, r * 0.2, -0.4, 0.4)
    if holes:
        c.arc(x + r * 0.35, y + r * 0.25, max(0.8, r * 0.13), 0, TAU)
        c.set_source_rgba(0.05, 0.02, 0.03, 0.95)
        c.fill()


def _spines(c, x, y, a, L, w, gall_r=0.0):
    """A pair of long straight white spines from a node, either side of the twig direction a."""
    for side in (-1, 1):
        sa = a + side * 0.75
        bx, by = x + math.sin(sa) * gall_r * 0.6, y - math.cos(sa) * gall_r * 0.6
        tx, ty = x + math.sin(sa) * (L + gall_r), y - math.cos(sa) * (L + gall_r)
        _stroke(c, [(bx, by), (tx, ty)], w * 1.7, INK, 0.55)
        _stroke(c, [(bx, by), (tx, ty)], w, SPINE, 0.95)


# ---------------------------------------------------------------- the tree
def _tree_parts(c, st, H, stems, twigs, nodes, clumps, sprigs, sway, bare, galls, gall_k, far, seed, part):
    """part: 'wood' (stems, twigs, spines, bulbs) or 'leaves'."""
    sw = lambda p: _swayed(p, H, sway)
    bark = BARK_FAR if far else BARK
    if part == "leaves":
        lv = 1.0 - clamp(bare)
        if lv <= 0.01:
            return
        for k, ((cx, cy), rr) in enumerate(clumps):            # soft wash under each spray
            x, y = sw((cx, cy))
            ellipse(c, x, y + rr * 0.08, rr * 1.05 * (0.4 + 0.6 * lv), rr * 0.5 * (0.4 + 0.6 * lv), 0)
            c.set_source_rgba(*LEAF[:3], 0.33 * lv)
            c.fill()
        n = int(len(sprigs) * lv)
        for (sx, sy, a, L, tone) in sprigs[:n]:
            x, y = sw((sx, sy))
            _draw_sprig(c, x, y, H * 0.03 * L, a + sway * 2, tone, 1.0)
        return
    for i, (pts, w0, w1) in enumerate(stems):
        ctr = _smooth([sw(p) for p in pts], 5)
        _part(c, st, _band(ctr, w0, w1), bark, seed + i)
        st.line(c, ctr[: len(ctr) * 2 // 3], max(1.0, w0 * 0.12), bark.light, 0.35, seed=i)
    for j, tp in enumerate(twigs):
        _stroke(c, [sw(p) for p in tp], max(2.0, H * 0.006), shade(bark.base, -0.2), 1.0)
    rr = rng(seed + 5)
    L = H * 0.05
    for k, (p, a, ln, has_gall) in enumerate(nodes):
        x, y = sw(p)
        gr = 0.0125 * UNITS_PER_M * gall_k if (has_gall and galls) else 0.0      # a 2.5 cm bulb, enlarged gall_k times
        _spines(c, x, y, a, L * ln, max(1.4, H * 0.003), gr)
        if gr > 0:
            _gall(c, st, x, y, gr, rr.uniform(-0.3, 0.3), holes=rr.random() < 0.7, seed=seed + 50 + k)


def _splinters(c, st, x, y, w, up, seed):
    """Jagged broken ends of a snapped stem: pale torn wood. up = +1 on a stump (points up), -1 on the fallen part."""
    r = rng(seed)
    n = 6
    pts = [(x - w / 2, y + 3 * up)]
    for i in range(n + 1):
        u = i / n
        px = x - w / 2 + w * u
        tip = r.uniform(0.3, 1.0) * w * 0.9 if i % 2 == 0 else r.uniform(0.0, 0.25) * w
        pts.append((px, y - up * tip))
    pts.append((x + w / 2, y + 3 * up))
    _part(c, st, pts, WOOD, seed)


def draw_tree(c, st, x, y, s=1.0, seed=1, broken=0.0, bare=0.0, sway=0.0, h=2.5, galls=1, gall_k=2.5, far=False,
              alpha=1.0):
    H, stems, twigs, nodes, clumps, sprigs = _grow(seed, h)
    k = ease(clamp(broken))
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.push_group()
    st.shadow(c, 0, 4, H * 0.3, H * 0.03, 0.18)
    if k <= 0:
        _tree_parts(c, st, H, stems, twigs, nodes, clumps, sprigs, sway, bare, galls, gall_k, far, seed, "wood")
        _tree_parts(c, st, H, stems, twigs, nodes, clumps, sprigs, sway, bare, galls, gall_k, far, seed, "leaves")
    else:
        hb = H * 0.3                                            # where the stems snap
        crossings = []
        for i, (pts, w0, w1) in enumerate(stems[:len(stems)]):
            for a_, b_ in zip(pts, pts[1:]):
                if -a_[1] <= hb < -b_[1]:
                    u = (hb + a_[1]) / (-(b_[1] - a_[1]))
                    crossings.append((a_[0] + (b_[0] - a_[0]) * u, lerp(w0, w1, 0.3) * 1.0, i))
        # the fallen top: everything above the break, swung over round the break and laid on the ground
        ang = 1.45 * k
        pivx = crossings[len(crossings) // 2][0] if crossings else 0.0
        c.save()
        c.rectangle(-H * 3, -H * 3, H * 6, H * 3 + H * 0.02)        # nothing sinks below the ground
        c.clip()
        c.translate(pivx + H * 0.12 * k, -hb * (1 - k) - H * 0.06 * k)
        c.rotate(ang)
        c.translate(-pivx, hb)
        c.save()
        c.rectangle(-H * 3, -H * 3, H * 6, H * 3 - hb)
        c.clip()
        _tree_parts(c, st, H, stems, twigs, nodes, clumps, sprigs, 0.0, max(bare, k), galls, gall_k, far, seed, "wood")
        _tree_parts(c, st, H, stems, twigs, nodes, clumps, sprigs, 0.0, max(bare, k), galls, gall_k, far, seed, "leaves")
        c.restore()
        for cx, w, i in crossings:
            _splinters(c, st, cx, -hb, w * 1.1, -1, seed + 300 + i)
        c.restore()
        # the stumps
        c.save()
        c.rectangle(-H * 3, -hb, H * 6, H * 3)
        c.clip()
        _tree_parts(c, st, H, stems, twigs, nodes, clumps, sprigs, 0.0, 1.0, galls, gall_k, far, seed, "wood")
        c.restore()
        for cx, w, i in crossings:
            _splinters(c, st, cx, -hb, w * 1.1, 1, seed + 200 + i)
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def tree_top(x, y, s, h=2.5):
    """World y of the top of the crown (for framing a shot)."""
    return y - h * UNITS_PER_M * s


def draw_grass(c, x0, x1, y, s=1.0, seed=9, t=0.0, dens=1.0, col="#c9b06a"):
    """Dry savanna grass tufts along a ground line (plain strokes)."""
    r = rng(seed)
    n = int((x1 - x0) / (14 * s) * dens)
    base = hexc(col)
    for _ in range(n):
        gx = r.uniform(x0, x1)
        L = r.uniform(30, 70) * s
        lean = r.uniform(-0.4, 0.4) + 0.05 * math.sin(t * 1.5 + gx * 0.02)
        tone = r.uniform(-0.25, 0.2)
        c.move_to(gx, y + 2)
        c.curve_to(gx + lean * L * 0.3, y - L * 0.5, gx + lean * L * 0.7, y - L * 0.8, gx + lean * L, y - L)
        c.set_source_rgba(*shade(base, tone)[:3], 0.85)
        c.set_line_width(max(1.0, 2.4 * s))
        c.stroke()


def draw_stand(c, st, x, y, s=1.0, n=5, seed=3, width=None, bare=0.0, sway=0.0, grass=True, t=0.0):
    """A thicket: n trees of mixed heights side by side, the back ones a little paler; (x, y) = ground at its middle."""
    r = rng(seed)
    width = width or n * 1.0 * UNITS_PER_M * s
    items = []
    for i in range(n):
        u = (i + 0.5) / n - 0.5 + r.uniform(-0.08, 0.08)
        back = i % 2 == 1
        items.append((back, x + u * width, r.uniform(1.8, 3.2) * (0.92 if back else 1.0), seed * 10 + i, r.uniform(0.8, 1.2)))
    for back, tx, h, sd, ph in sorted(items, key=lambda it: not it[0]):
        draw_tree(c, st, tx, y - (8 * s if back else 0), s * (0.94 if back else 1.0), seed=sd, h=h, bare=bare,
                  sway=sway * ph, far=back, alpha=1.0)
    if grass:
        draw_grass(c, x - width * 0.6, x + width * 0.6, y, s * 2.2, seed=seed + 1, t=t)


# ---------------------------------------------------------------- the close-up: one bulb
def draw_thorn(c, st, x, y, s=1.0, hole=True, cut=0.0, inside=None, t=0.0, young=0.0, seed=2, twig=True, spines=True):
    R = THORN_R
    r = rng(seed)
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    if twig:                                                    # the twig it grows on, with a leaf spray
        tw = [(-R * 2.8, R * 1.05), (-R * 1.2, R * 0.92), (0, R * 0.85), (R * 1.4, R * 0.98), (R * 2.8, R * 0.9)]
        ctr = _smooth(tw, 6)
        _part(c, st, _band(ctr, R * 0.26, R * 0.2), BARK, seed + 1)
        st.line(c, ctr, 2.0, BARK.light, 0.4)
        for i in range(5):
            _draw_sprig(c, R * 1.5 + i * R * 0.2, R * 0.92, R * (0.9 + 0.15 * i), -0.5 - 0.35 * i, 0.3 + 0.12 * i, 1.0)
    if spines:                                                  # two long white spines in a V from the bulb's top
        for side in (-1, 1):
            a = side * 0.62
            bx, by = side * R * 0.45, -R * 0.55
            L = R * 2.6
            tx, ty = bx + math.sin(a) * L, by - math.cos(a) * L
            nx, ny = math.cos(a), math.sin(a)
            w = R * 0.075
            pts = [(bx - nx * w, by - ny * w), (tx - nx * 1.2, ty - ny * 1.2), (tx, ty - 1), (tx + nx * 1.2, ty + ny * 1.2),
                   (bx + nx * w, by + ny * w)]
            _part(c, st, pts, Palette("#fbf8ef", "#ffffff", "#ddd3bd", "#6a5a44"), seed + 3 + side)
    # the bulb: slightly two-lobed at the top where the two spine bases fused
    pal = Palette(mix(GALL.base, GALL_Y.base, young), mix(GALL.light, GALL_Y.light, young),
                  mix(GALL.dark, GALL_Y.dark, young), GALL.line)
    outer = []
    for i in range(72):
        u = i / 72 * TAU
        k = 1 + 0.05 * math.cos(2 * u) - 0.07 * math.exp(-((((u - math.pi * 1.5) + math.pi) % TAU - math.pi) / 0.3) ** 2)
        outer.append((R * k * math.cos(u), R * k * 0.94 * math.sin(u)))
    cut = clamp(cut)
    wall = R * 0.16
    rin = R - wall
    _part(c, st, outer, pal, seed + 7)
    if cut < 1:                                                 # surface: gloss, fine wrinkles, the groove
        st.shine(c, -R * 0.35, -R * 0.42, R * 0.32, R * 0.16, -0.45, 0.35)
        st.shine(c, -R * 0.42, -R * 0.48, R * 0.1, R * 0.05, -0.45, 0.6)
        c.move_to(0, -R * 0.86)
        c.curve_to(R * 0.06, -R * 0.4, R * 0.04, R * 0.2, -R * 0.02, R * 0.7)
        c.set_source_rgba(*pal.dark[:3], 0.45)
        c.set_line_width(2.2)
        c.stroke()
    if hole:                                                    # the door the ants chewed
        ha, hk = HOLE
        hx, hy = math.sin(ha) * R * hk, math.cos(ha) * R * hk
        c.arc(hx, hy, R * 0.085, 0, TAU)
        c.set_source_rgba(*WOOD.dark[:3], 1)
        c.fill()
        c.arc(hx - 1, hy + 1, R * 0.06, 0, TAU)
        c.set_source_rgba(0.05, 0.02, 0.02, 1)
        c.fill()
    if cut > 0:                                                 # the near wall cut away, opening from the middle out
        rc = rin * ease(cut) + 0.001
        c.save()
        c.arc(0, 0, rc, 0, TAU)
        c.clip()
        g = cairo.RadialGradient(0, R * 0.2, rin * 0.1, 0, 0, rin)
        g.add_color_stop_rgba(0, *hexc("#6b4a34")[:3], 1)
        g.add_color_stop_rgba(1, *hexc("#2c1a12")[:3], 1)
        c.set_source(g)
        c.paint()
        for _ in range(26):                                     # the chewed inner wall: faint scratches along it
            a = r.uniform(0, TAU)
            d = rin * r.uniform(0.86, 0.98)
            c.arc(0, 0, d, a, a + r.uniform(0.1, 0.3))
            c.set_source_rgba(*WOOD.base[:3], 0.18)
            c.set_line_width(R * 0.02)
            c.stroke()
        if inside:
            c.save()
            c.translate(0, 0)
            inside(c, 0.0, 0.0, rin)
            c.restore()
        c.restore()
        # the cut face of the wall: a pale ring of wood at the edge of the opening
        ring_in = rc
        ring_out = rc + wall * min(1.0, cut * 3)
        c.save()
        c.new_sub_path()
        c.arc(0, 0, ring_out, 0, TAU)
        c.close_path()
        c.new_sub_path()
        c.arc_negative(0, 0, ring_in, TAU, 0)
        c.close_path()
        c.set_source_rgba(*WOOD.base[:3], 1)
        c.fill_preserve()
        c.set_source_rgba(*WOOD.dark[:3], 0.6)
        c.set_line_width(2.0)
        c.stroke()
        c.restore()
        if cut > 0.98:
            c.arc(0, 0, ring_out, 0, TAU)
            c.set_source_rgba(*INK[:3], 0.7)
            c.set_line_width(2.4)
            c.stroke()
    c.restore()


def hole_world(x, y, s):
    """World position of the bulb's door in a draw_thorn at (x, y, s)."""
    ha, hk = HOLE
    return x + math.sin(ha) * THORN_R * hk * s, y + math.cos(ha) * THORN_R * hk * s
