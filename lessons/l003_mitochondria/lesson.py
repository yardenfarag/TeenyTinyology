"""L003 — Mitochondria were once bacteria. A 3 x 2 board (5760 x 2160), one region per step (plan.md):

    A the powerhouse      | B the clues     | C the idea, the proof
    F it happened again   | E no way back   | D the merger            camera: A → B → C → D → E → F → whole board

Colours, one meaning each (plan.md): blue = the host cell and its nucleus · red = the bacterium and its descendant,
the mitochondrion · gold = DNA and genes · green = the sunlight bacterium and the chloroplast · navy = writing,
arrows, ticks. The gold loop of DNA is the throughline: it appears in every region.

    .venv/Scripts/python -m lessons.l003_mitochondria.lesson check
    .venv/Scripts/python -m lessons.l003_mitochondria.lesson stills
    .venv/Scripts/python -m lessons.l003_mitochondria.lesson render
"""
import argparse
import math
import os

import cairo
import numpy as np

from engine import board as B
from engine import render
from engine.audio import mix
from engine.board_kit import (Pen, arrow, box, check_layout, cross, curve_arrow, dashes, double_arrow, oval,
                              rod, still_stretches, strokes_on_text, tick)
from engine.core import TAU
from engine.voice import narrate

from .script import SCRIPT

HERE = os.path.dirname(__file__)
OUT = os.path.join(HERE, "out")
REGION = {"A": (0, 0), "B": (1920, 0), "C": (3840, 0), "D": (3840, 1080), "E": (1920, 1080), "F": (0, 1080)}
LABEL, NOTE, TITLE = 64, 52, 100
HOST, BACT, DNA, SUN = B.BLUE, B.RED, B.GOLD_DK, B.GREEN


# ================================================================ drawings (board coordinates)
def _local(cx, cy, ang):
    ca, sa = math.cos(ang), math.sin(ang)
    return lambda x, y: (cx + x * ca - y * sa, cy + x * sa + y * ca)


def mito(cx, cy, L, T, ang=0.0, seed=1, folds=6, skip=3):
    """A mitochondrion: the smooth outer membrane (a capsule) and the inner membrane folded into fingers that reach
    in from alternate sides. No finger grows at fold `skip`, which leaves room for the loop of DNA.
    Returns dict(outer, inner, loop=(x, y), spot=fn(k) -> a free place for a ribosome next to fold k, at=local->board)."""
    at = _local(cx, cy, ang)
    r = T / 2 - T * 0.13
    hl = L / 2 - T / 2
    s = 2 * hl / folds
    wf, rc, d = s * 0.19, s * 0.13, r * 1.3
    fx = lambda k: -hl + s * (k + 0.5)                     # noqa: E731

    def finger(x):                                         # hangs from the top edge, drawn left to right
        f = [(x - wf - rc + rc * math.cos(a), -r + rc + rc * math.sin(a)) for a in np.linspace(-math.pi / 2, 0, 5)]
        f += [(x + wf * math.cos(a), -r + d - wf + wf * math.sin(a)) for a in np.linspace(math.pi, 0, 9)]
        return f + [(x + wf + rc + rc * math.cos(a), -r + rc + rc * math.sin(a))
                    for a in np.linspace(math.pi, 1.5 * math.pi, 5)]

    pts = [(-hl, -r)]
    for k in range(folds):
        if k % 2 == 0 and k != skip:
            pts += finger(fx(k))
    pts += [(hl + r * math.cos(a), r * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 15)]
    for k in reversed(range(folds)):
        if k % 2 == 1 and k != skip:
            pts += [(x, -y) for x, y in reversed(finger(fx(k)))]
    pts += [(-hl + r * math.cos(a), r * math.sin(a)) for a in np.linspace(math.pi / 2, 1.5 * math.pi, 15)]
    pts += pts[1:3]
    side = 1 if skip % 2 == 1 else -1                      # the loop sits where the missing finger would have been
    return dict(outer=rod(cx, cy, L, T, ang, seed), inner=B.wobble([at(x, y) for x, y in pts], seed + 1, 0.8),
                loop=at(fx(skip), side * r * 0.2), spot=lambda k: at(fx(k), (0.62 if k % 2 == 0 else -0.62) * r), at=at)


def small_mito(cx, cy, L, T, ang=0.0, seed=1):
    """A little mitochondrion for a crowded cell: the capsule and one squiggle for the folded membrane inside."""
    at = _local(cx, cy, ang)
    sq = [at(u * L * 0.3, T * 0.2 * math.sin(u * 7.5)) for u in np.linspace(-1, 1, 22)]
    return rod(cx, cy, L, T, ang, seed), B.wobble(sq, seed + 3, 0.6)


def chloro(cx, cy, L, T, ang=0.0, seed=1):
    """A chloroplast: a lens-shaped outline with two little stacks (three short lines each) inside and room for the loop of DNA between
    them. Returns (outline, [stacks], loop point)."""
    at = _local(cx, cy, ang)
    stacks = []
    for k, u in enumerate((-0.25, 0.25)):
        for j in (-1, 0, 1):
            stacks.append([at(u * L - L * 0.075, j * T * 0.17), at(u * L + L * 0.075, j * T * 0.17)])
    return oval(cx, cy, L / 2, T / 2, ang, seed, amt=1.5), stacks, at(0, 0)


def archaeon(cx, cy, r, seed=1, arms=((-2.4, 0.9, 0.5), (-0.7, 1.0, -0.6), (0.6, 0.8, 0.5), (2.5, 0.9, -0.5))):
    """The host microbe: a small round cell with long, branching arms. arms = (angle, length in radii, curl).
    Returns (body, [arm polylines])."""
    body = oval(cx, cy, r, r * 0.88, seed=seed, amt=1.2)
    out = []
    for k, (a, ln, curl) in enumerate(arms):
        p0 = (cx + r * 1.0 * math.cos(a), cy + r * 0.88 * math.sin(a))
        p1 = (p0[0] + r * ln * 0.5 * math.cos(a + curl * 0.4), p0[1] + r * ln * 0.5 * math.sin(a + curl * 0.4))
        p2 = (p0[0] + r * ln * math.cos(a + curl), p0[1] + r * ln * math.sin(a + curl))
        out.append(B.wobble(B.spline([p0, p1, p2], n=8), seed + 10 + k, 0.8))
        tw = (p1[0] + r * ln * 0.38 * math.cos(a - curl * 1.3), p1[1] + r * ln * 0.38 * math.sin(a - curl * 1.3))
        out.append(B.wobble(B.spline([p1, ((p1[0] + tw[0]) / 2 + 3, (p1[1] + tw[1]) / 2 - 3), tw], n=5), seed + 20 + k, 0.6))
    return body, out


def squiggle(cx, cy, length, amp, ang=0.0, waves=2.5, seed=1):
    at = _local(cx, cy, ang)
    return B.wobble([at(u * length / 2, amp * math.sin(u * waves * math.pi)) for u in np.linspace(-1, 1, 26)], seed, 0.6)


def peanut(cx, cy, L, T, seed=1):
    """A cell pinching in two: one outline with a waist."""
    top, bot = [], []
    for u in np.linspace(-1, 1, 40):
        h = T / 2 * (1 - 0.62 * math.exp(-(u / 0.2) ** 2)) * math.sqrt(max(0.0, 1 - abs(u) ** 6))
        top.append((cx + u * L / 2, cy - h))
        bot.append((cx + u * L / 2, cy + h))
    return B.wobble(top + bot[::-1] + top[:3], seed, 0.7)


def sun(cx, cy, r, seed=1):
    rays = [B.line(cx + r * 1.3 * math.cos(a), cy + r * 1.3 * math.sin(a), cx + r * 1.85 * math.cos(a),
                   cy + r * 1.85 * math.sin(a), sag=0, seed=seed + k) for k, a in enumerate(np.linspace(0, TAU, 9)[:-1])]
    return B.circle(cx, cy, r, seed=seed), rays


def flask(cx, cy, s=1.0, seed=1):
    pts = [(-34, -80), (-34, -40), (-84, 52), (-74, 68), (74, 68), (84, 52), (34, -40), (34, -80)]
    return B.wobble([(cx + x * s, cy + y * s) for x, y in pts], seed, 1.0)


def fish(cx, cy, s=1.0, seed=1):
    tail = [(cx + 38 * s, cy), (cx + 66 * s, cy - 22 * s), (cx + 58 * s, cy), (cx + 66 * s, cy + 22 * s), (cx + 38 * s, cy)]
    return oval(cx, cy, 42 * s, 23 * s, seed=seed, amt=1.0), B.wobble(tail, seed + 1, 0.6), B.circle(cx - 22 * s, cy - 5 * s, 3.5 * s)


def leaf(cx, cy, s=1.0, seed=1):
    edge = B.spline([(cx - 46 * s, cy + 22 * s), (cx - 14 * s, cy - 30 * s), (cx + 46 * s, cy - 24 * s),
                     (cx + 14 * s, cy + 28 * s), (cx - 46 * s, cy + 22 * s)], n=8)
    return B.wobble(edge, seed, 0.8), B.line(cx - 58 * s, cy + 32 * s, cx + 34 * s, cy - 16 * s, sag=-4, seed=seed + 1)


def mushroom(cx, cy, s=1.0, seed=1):
    cap = B.spline([(cx - 44 * s, cy), (cx - 32 * s, cy - 32 * s), (cx, cy - 46 * s), (cx + 32 * s, cy - 32 * s),
                    (cx + 44 * s, cy), (cx - 44 * s, cy)], n=6)
    stem = [(cx - 12 * s, cy), (cx - 15 * s, cy + 40 * s), (cx + 15 * s, cy + 40 * s), (cx + 12 * s, cy)]
    return B.wobble(cap, seed, 0.8), B.wobble(stem, seed + 1, 0.6)


# ================================================================ the lesson
def build():
    b = B.Board(w=5760, h=2160)
    pen = Pen(b, TITLE)

    def R(r, x, y):
        ox, oy = REGION[r]
        return ox + x, oy + y

    def RP(r, pts):
        ox, oy = REGION[r]
        return [(ox + x, oy + y) for x, y in pts]

    def W(r, txt, x, y, t, size=NOTE, col=B.NAVY, **kw):
        kw.setdefault("cps", 22)
        return pen.write(txt, *R(r, x, y), size, col, t, **kw)

    def quick(strokes, t, each, col, **kw):
        """Several small strokes in a row with no pause between them (dots, dashes, a pile of crosses)."""
        t = pen._at(t, "strokes")
        for s_ in strokes:
            t = b.stroke(s_, t, each, col, **kw).t1
        pen.free = t
        return t

    def head(r, txt, t):
        """The gold step number in its ring, then the section title with its gold underline."""
        pen.write(str("ABCDEF".index(r) + 1), *R(r, 100, 188), 62, B.GOLD_DK, t, cps=20, align="center")
        pen.stroke(B.circle(*R(r, 100, 166), 39, seed=3), pen.free, 0.2, B.GOLD, width=6)
        return pen.title(txt, *R(r, 172, 190), pen.free, cps=15)

    def go(r, t, dur=1.1):
        if pen.free > t + 0.05:
            pen.notes.append(f"pen still busy {pen.free - t:.1f}s after the camera should leave for {r} (t={t:.1f})")
        ox, oy = REGION[r]
        end = b.cam.move(max(t, pen.free), dur, cx=ox + 960, cy=oy + 540)
        pen.wait(end - 0.75)
        return end

    def loop(x, y, r, t, dur=0.25, seed=1, width=7):
        return pen.stroke(B.circle(x, y, r, seed=seed), t, dur, DNA, width=width)

    def dots(pts, t, col, each=0.05, r=5, width=11, seed=0):
        return quick([B.circle(x, y, r, seed=seed + i) for i, (x, y) in enumerate(pts)], t, each, col, width=width)

    def smito(r, x, y, L, T, a, t, seed, width=5):
        o, sq = small_mito(*R(r, x, y), L, T, a, seed=seed)
        pen.stroke(o, t, 0.12, BACT, width=width)
        return pen.stroke(sq, pen.free, 0.06, BACT, width=3)

    # ---- intro: the logo, wiped off before the hook
    t = b.logo(*R("A", 960, 470), 0.3)
    pen.wait(t + 0.5)
    e = pen.erase(*R("A", 330, 330), *R("A", 1590, 700), t + 0.5, 1.0, height=130, residue=0.0)
    voice, c, _, end = narrate(SCRIPT, os.path.join(HERE, "voice_cache"), t0=e.t1 + B.ERASER_IN + 0.3)
    t_voice = c["a1"].start

    def w(lid, word, k=0):
        hits = [s for ww, s, _ in c[lid].words if word.lower() in ww.lower()]
        assert len(hits) > k, f"{lid}: no word containing {word!r} (#{k}) in {[x[0] for x in c[lid].words]}"
        return hits[k]

    # ================================================================ A: the powerhouse
    pen.stroke(oval(*R("A", 390, 600), 300, 245, seed=11), c["a1"].start, 0.5, HOST, width=8)
    first = [(540, 490, 0.4), (575, 650, -0.3), (400, 775, 0.1)]
    more = [(215, 715, -0.5), (430, 405, 0.15), (455, 610, 1.2), (150, 545, 1.4), (520, 748, 0.6)]
    for i, (x, y, a) in enumerate(first):
        smito("A", x, y, 104, 46, a, w("a1", "mitochondria") - 0.25 if i == 0 else pen.free, 20 + i)
    head("A", "The powerhouse", w("a1", "powerhouse") - 0.2)
    it = W("A", "food + oxygen", 800, 300, w("a2", "food") - 0.2, LABEL, cps=16)
    ax = 800 + it.w
    pen.stroke(arrow(*R("A", ax + 22, 280), *R("A", ax + 100, 280), head=18), w("a2", "make") - 0.1, 0.15, B.NAVY, width=6)
    W("A", "ATP", ax + 122, 300, w("a2", "ATP") - 0.1, LABEL, cps=14)
    W("A", "= energy the cell can spend", 800, 364, w("a2", "spend") - 0.5, NOTE, B.MUTED)
    for i, (x, y, a) in enumerate(more[:3]):
        smito("A", x, y, 104, 46, a, w("a3", "hundreds") - 0.5 if i == 0 else pen.free, 30 + i)
    it = W("A", "hundreds", 80, 915, w("a3", "hundreds"), NOTE, cps=20)
    for i, (x, y, a) in enumerate(more[3:]):
        smito("A", x, y, 84, 38, a, pen.free, 36 + i)
    W("A", "to thousands in one cell", 80 + it.w + 16, 915, w("a3", "thousands") - 0.2, NOTE, cps=24)
    # the part you weren't told: one mitochondrion, drawn large
    M = mito(*R("A", 1290, 665), 800, 320, seed=40)
    pen.stroke(curve_arrow(RP("A", [(628, 470), (760, 450), (872, 560)]), head=20), c["a4"].start - 0.1, 0.3, B.MUTED,
               width=5)
    pen.stroke(M["outer"], pen.free, 0.6, BACT, width=9)
    pen.stroke(M["inner"], pen.free, 0.9, BACT, width=6)
    nuc = B.circle(*R("A", 290, 585), 92, seed=50)
    pen.hatch(nuc, w("a5", "Your") - 0.1, 0.2, HOST, alpha=0.13)
    pen.stroke(nuc, pen.free, 0.3, HOST, width=7)
    for k, (dx, dy, a) in enumerate(((-28, -22, 0.5), (26, 4, -0.7), (-14, 34, 0.2))):
        pen.stroke(squiggle(*R("A", 290 + dx, 585 + dy), 62, 9, a, seed=52 + k), w("a5", "DNA") if k == 0 else pen.free,
                   0.1, DNA, width=6)
    W("A", "nucleus: your DNA", 330, 312, w("a5", "nucleus") - 0.2, NOTE, align="center", cps=20)
    pen.stroke(arrow(*R("A", 250, 338), *R("A", 262, 486), head=16), pen.free, 0.15, B.NAVY, width=5)
    W("A", "mitochondrion", 1150, 478, w("a5", "mitochondrion") - 0.2, LABEL, align="center", cps=18)
    lx, ly = M["loop"]
    loop(lx, ly, 40, w("a5", "loop") - 0.1, 0.3, seed=55, width=8)
    it = W("A", "its own DNA:", 960, 890, w("a5", "own") - 0.3, LABEL, cps=18)
    pen.stroke(arrow(lx + 8, REGION["A"][1] + 832, lx + 2, ly + 72, head=16), pen.free, 0.12, B.NAVY, width=5)
    g = W("A", "37 genes", 960 + it.w + 22, 890, w("a6", "Thirty"), LABEL, DNA, cps=14)
    W("A", "(in humans)", 960 + it.w + 22 + g.w + 20, 890, pen.free, NOTE, B.MUTED, cps=24)
    W("A", "drawn as a bean; in life they join and split", 880, 956, w("a6", "apart"), NOTE, B.MUTED, cps=30)
    pen.stroke(rod(*R("A", 1640, 290), 190, 84, 0.0, seed=60), w("a7", "once") - 0.2, 0.3, BACT, width=7)
    loop(*R("A", 1610, 290), 20, pen.free, 0.15, seed=61, width=6)
    W("A", "once a bacterium", 1640, 392, w("a7", "bacterium") - 0.2, NOTE, BACT, align="center", cps=20)
    pen.stroke(arrow(*R("A", 1640, 415), *R("A", 1575, 492), head=18), pen.free, 0.15, B.NAVY, width=5)
    pen.stroke(B.circle(lx, ly, 60, seed=62), w("a8", "evidence") - 0.3, 0.35, B.GOLD, width=13, alpha=0.75)

    # ================================================================ B: the clues
    go("B", c["b1"].start - 0.8)
    head("B", "The clues", pen.free)
    bx = 440
    MB = mito(*R("B", bx, 780), 600, 220, seed=70)
    pen.stroke(MB["outer"], w("b1", "mitochondrion") - 0.2, 0.35, BACT, width=8)
    pen.stroke(MB["inner"], pen.free, 0.5, BACT, width=5)
    pen.stroke(rod(*R("B", bx, 440), 600, 220, 0.0, seed=72), w("b1", "bacterium") - 0.2, 0.4, BACT, width=8)
    W("B", "bacterium", 770, 455, pen.free, LABEL, cps=26)
    W("B", "mitochondrion", 770, 795, pen.free, LABEL, cps=30)
    col_x, tick_x = 1250, 1195

    def clue(txt, y, t):
        return W("B", txt, col_x, y, t, LABEL, cps=18)

    def sub(txt, y, t):
        return W("B", txt, col_x, y + 60, t, NOTE, B.MUTED, cps=24)

    def ticked(y, t):
        pen.stroke(tick(*R("B", tick_x, y - 8)), t, 0.15, B.NAVY, width=9)

    # 1 size
    pen.stroke(double_arrow(*R("B", 108, 336), *R("B", 108, 544)), w("b2", "size") - 0.6, 0.15, B.NAVY, width=5)
    pen.stroke(double_arrow(*R("B", 108, 676), *R("B", 108, 884)), pen.free, 0.15, B.NAVY, width=5)
    clue("same size", 330, w("b2", "size") - 0.1)
    sub("about 1/1000 mm across", 330, w("b2", "thousandth") - 0.3)
    ticked(330, pen.free)
    # 2 DNA in a loop
    loop(*R("B", bx - 70, 440), 46, w("b3", "loop") - 0.3, 0.3, seed=74, width=8)
    clue("DNA in a loop", 470, pen.free)
    lx, ly = MB["loop"]
    loop(lx, ly, 30, w("b3", "mitochondrion") - 0.2, 0.25, seed=75, width=7)
    ticked(470, pen.free)
    # 3 own ribosomes
    dots([MB["spot"](k) for k in (0, 1, 2, 4, 5)], w("b4", "ribosomes") - 0.2, BACT, seed=80)
    clue("own ribosomes", 558, pen.free)
    sub("they build proteins", 558, w("b4", "machines") - 0.2)
    dots(RP("B", [(210, 400), (270, 490), (500, 395), (570, 470), (640, 410), (520, 500)]), w("b5", "bacterium") - 0.3,
         BACT, seed=86)
    ticked(558, pen.free)
    # the side effect: a pill that hits both
    pen.stroke(rod(*R("B", 250, 610), 112, 46, 0.0, seed=90), w("b6", "side") - 0.1, 0.3, B.NAVY, width=6)
    pen.hatch(rod(*R("B", 226, 610), 58, 42, 0.0, seed=91), pen.free, 0.15, B.NAVY, alpha=0.4, gap=8, width=10)
    it = W("B", "a few antibiotics", 330, 627, w("b6", "antibiotics") - 0.3, NOTE, cps=24)
    pen.stroke(arrow(*R("B", 250, 580), *R("B", 250, 554), head=13), w("b6", "jam"), 0.1, B.NAVY, width=6)
    pen.stroke(arrow(*R("B", 250, 640), *R("B", 250, 666), head=13), w("b7", "hit") - 0.2, 0.1, B.NAVY, width=6)
    W("B", "hit both", 330 + it.w + 18, 627, pen.free, NOTE, cps=20)
    # 4 never from scratch: old ones split
    clue("never from scratch", 706, w("b8", "scratch") - 0.5)
    pen.stroke(peanut(*R("B", 1795, 750), 110, 40, seed=93), w("b8", "grow") - 0.1, 0.25, BACT, width=5)
    sub("old ones split in two", 706, w("b8", "split") - 0.4)
    pen.stroke(peanut(*R("B", 1795, 798), 110, 40, seed=94), w("b8", "bacteria") - 0.3, 0.25, BACT, width=5)
    ticked(706, pen.free)
    # 5 two membranes
    clue("two membranes", 852, w("b9", "two") - 0.2)
    pen.stroke(rod(*R("B", bx, 440), 600 - 34, 220 - 34, 0.0, seed=95), w("b9", "So") - 0.2, 0.45, BACT, width=5)
    sub("like many bacteria", 852, w("b9", "many") - 0.1)
    ticked(852, pen.free)
    it = W("B", "5 clues", 1680, 942, w("b10", "Five"), LABEL, cps=14)
    pen.stroke(B.line(*R("B", 1676, 960), *R("B", 1684 + it.w, 957), sag=3), w("b10", "pointing"), 0.25, B.NAVY, width=7)

    # ================================================================ C: the idea, the proof
    go("C", c["c1"].start - 0.6)
    head("C", "The idea, the proof", pen.free)
    ty = 340
    pen.stroke(arrow(*R("C", 100, ty), *R("C", 1830, ty), head=20, sag=3), w("c1", "century") - 0.3, 0.6, B.NAVY, width=6)

    def year(txt, x, t):
        pen.stroke(B.line(*R("C", x, ty - 18), *R("C", x, ty + 18), sag=0), t, 0.08, B.NAVY, width=6)
        W("C", txt, x, ty - 30, pen.free, LABEL, align="center", cps=16)

    year("1905", 170, w("c2", "1905") - 0.2)
    W("C", "Mereschkowski", 100, 412, w("c2", "Konstantin") - 0.1, NOTE, cps=18)
    W("C", "chloroplasts", 100, 468, w("c2", "chloroplasts") - 0.1, NOTE, SUN, cps=18)
    co, cs, _ = chloro(*R("C", 300, 548), 124, 62, seed=100)
    pen.hatch(co, w("c2", "green") - 0.2, 0.15, SUN, alpha=0.16)
    pen.stroke(co, pen.free, 0.25, SUN, width=6)
    quick(cs, pen.free, 0.06, SUN, width=4)
    pen.stroke(rod(*R("C", 140, 548), 76, 34, 0.0, seed=104), w("c2", "bacteria") - 0.3, 0.2, SUN, width=5)
    pen.stroke(arrow(*R("C", 188, 548), *R("C", 226, 548), head=12), pen.free, 0.1, B.NAVY, width=5)
    year("1920s", 590, w("c3", "1920") - 0.2)
    W("C", "Wallin", 520, 412, w("c3", "Ivan") - 0.1, NOTE, cps=16)
    W("C", "mitochondria", 520, 468, w("c3", "mitochondria") - 0.3, NOTE, BACT, cps=20)
    pen.stroke(rod(*R("C", 560, 548), 76, 34, 0.0, seed=106), pen.free, 0.15, BACT, width=5)
    pen.stroke(arrow(*R("C", 608, 548), *R("C", 646, 548), head=12), pen.free, 0.1, B.NAVY, width=5)
    smito("C", 716, 548, 116, 52, 0.0, pen.free, 108)
    W("C", "neither caught on", 440, 640, w("c4", "Neither"), NOTE, B.MUTED, align="center", cps=22)
    year("1967", 960, w("c5", "1967") - 0.2)
    W("C", "Lynn Margulis", 890, 412, w("c5", "Lynn") - 0.1, NOTE, cps=16)
    pen.stroke(box(*R("C", 896, 446), *R("C", 976, 556), r=8, seed=110), w("c5", "paper") - 0.5, 0.3, B.NAVY, width=5)
    quick([B.line(*R("C", 910, 470 + k * 21), *R("C", 962, 470 + k * 21), sag=0, seed=111 + k) for k in range(4)], pen.free,
          0.05, B.MUTED, width=4)
    xs = []                                                 # fifteen small crosses beside the paper
    for k in range(15):
        xs += list(cross(*R("C", 1022 + (k % 5) * 31, 468 + (k // 5) * 34), 0.5))
    quick(xs, w("c6", "fifteen") - 0.5, 0.045, B.NAVY, width=5)
    W("C", "about 15 × no", 890, 622, w("c6", "turned") - 0.2, NOTE, cps=20)
    W("C", "(her own account)", 890, 680, pen.free, NOTE, B.MUTED, cps=26)
    year("late 1970s on", 1480, w("c7", "1970") - 0.5)
    W("C", "AUCCAUCA", 1300, 428, w("c7", "sequences") - 0.3, LABEL, DNA, cps=16)
    s2 = W("C", "AUCUAUCA", 1300, 498, w("c7", "letter") - 0.3, LABEL, DNA, cps=16)
    W("C", "comparing", 1630, 432, w("c7", "compare") - 0.3, NOTE, cps=22)
    W("C", "sequences", 1630, 490, pen.free, NOTE, cps=22)
    la, lb = s2.spans[3]                                    # the one letter that differs, underlined in both rows
    quick([B.line(s2.x + la - 3, REGION["C"][1] + yy, s2.x + lb + 3, REGION["C"][1] + yy, sag=0, seed=120 + k)
           for k, yy in enumerate((443, 513))], pen.free, 0.1, B.NAVY, width=7)
    # the family tree: a trunk, one branch up to the nucleus, one branch down to a group of bacteria
    def T(pts):
        return RP("C", [(x, y - 15) for x, y in pts])

    pen.stroke(arrow(*R("C", 1330, 545), *R("C", 1330, 676), head=16), w("c8", "get") - 0.3, 0.2, B.MUTED, width=5)
    pen.stroke(B.wobble(B.spline(T([(1290, 735), (1330, 736), (1370, 735)]), n=6), 121, 0.8), w("c8", "family") - 0.2, 0.2,
               B.NAVY, width=7)
    pen.stroke(B.spline(T([(1370, 735), (1402, 690), (1430, 662)]), n=5), pen.free, 0.12, B.NAVY, width=7)
    pen.stroke(B.spline(T([(1370, 735), (1402, 790), (1430, 820)]), n=5), pen.free, 0.12, B.NAVY, width=7)
    pen.stroke(B.spline(T([(1430, 820), (1462, 778), (1524, 764)]), n=6), w("c9", "mitochondrion") - 0.3, 0.15, BACT,
               width=7)
    W("C", "mitochondrion", 1540, 765, pen.free, NOTE, BACT, cps=22)
    pen.stroke(B.spline(T([(1430, 662), (1462, 640), (1524, 632)]), n=6), w("c9", "nucleus") - 0.6, 0.2, HOST, width=7)
    W("C", "your nucleus", 1540, 633, pen.free, NOTE, HOST, cps=20)
    quick([B.spline(T([(1430, 820), (1470, 822), (1510, 818)]), n=5),
           B.spline(T([(1430, 820), (1466, 846), (1506, 852)]), n=5)], w("c9", "group") - 0.4, 0.1, BACT, width=7)
    pen.stroke(RP("C", [(1416, 908), (1416, 921), (1850, 921), (1850, 908)]), w("c9", "alphaproteobacteria") - 0.5, 0.2,
               B.NAVY, width=4)
    W("C", "alphaproteobacteria", 1404, 964, pen.free, NOTE, BACT, cps=24)
    pen.stroke(B.spline(T([(1430, 820), (1456, 874), (1524, 886)]), n=6), w("c10", "typhus") - 0.6, 0.15, BACT, width=7)
    W("C", "typhus germ", 1540, 887, pen.free, NOTE, BACT, cps=20)
    # Margulis's three
    W("C", "Margulis: three parts were once bacteria", 100, 742, w("c12", "three") - 0.6, NOTE, cps=28)
    smito("C", 155, 812, 104, 46, 0.0, w("c12", "mitochondrion") - 0.3, 130)
    m1 = W("C", "mitochondrion", 222, 828, pen.free, NOTE, cps=24)
    co, cs, _ = chloro(*R("C", 690, 812), 110, 54, seed=132)
    pen.stroke(co, w("c12", "chloroplast") - 0.3, 0.15, SUN, width=5)
    quick(cs, pen.free, 0.05, SUN, width=4)
    m2 = W("C", "chloroplast", 760, 828, pen.free, NOTE, cps=24)
    pen.stroke(oval(*R("C", 146, 902), 44, 29, seed=134, amt=1.0), w("c12", "tail") - 0.5, 0.15, B.NAVY, width=5)
    pen.stroke(squiggle(*R("C", 228, 902), 76, 11, 0.0, waves=2.0, seed=135), pen.free, 0.12, B.NAVY, width=4)
    m3 = W("C", "the swimming tail", 284, 918, pen.free, NOTE, cps=24)
    s1, s2_ = cross(*R("C", 284 + m3.w + 42, 900), 0.8)
    quick([s1, s2_], w("c13", "tail") - 0.1, 0.1, B.NAVY, width=8)
    pen.stroke(tick(*R("C", 222 + m1.w + 34, 826)), w("c13", "Two") - 0.25, 0.12, B.NAVY, width=8)
    pen.stroke(tick(*R("C", 760 + m2.w + 34, 826)), pen.free, 0.12, B.NAVY, width=8)
    W("C", "2 out of 3", 800, 930, w("c13", "three") - 0.2, LABEL, cps=16)

    # ================================================================ D: the merger
    go("D", c["d1"].start - 0.45)
    head("D", "The merger", pen.free)
    body, arms = archaeon(*R("D", 250, 470), 90, seed=140)
    pen.stroke(body, w("d1", "cell") - 0.3, 0.4, HOST, width=8)
    quick(arms, pen.free, 0.08, HOST, width=5)
    pen.stroke(rod(*R("D", 112, 300), 92, 40, 0.3, seed=150), w("d1", "bacterium") - 0.2, 0.15, BACT, width=5)
    loop(*R("D", 104, 298), 9, pen.free, 0.06, seed=151, width=4)
    pen.stroke(arrow(*R("D", 146, 330), *R("D", 186, 384), head=14), pen.free, 0.12, B.NAVY, width=5)
    W("D", "not a bacterium", 450, 325, w("d2", "wasn't"), NOTE, B.MUTED, cps=20)
    W("D", "an archaeon", 450, 390, w("d2", "archaeon") - 0.3, LABEL, HOST, cps=16)
    W("D", "(best evidence so far)", 450, 450, pen.free, NOTE, B.MUTED, cps=28)
    W("D", "single cell, no nucleus", 450, 506, w("d3", "single") - 0.1, NOTE, cps=20)
    W("D", "looks like a bacterium", 450, 562, w("d3", "look") - 0.3, NOTE, cps=20)
    W("D", "a separate branch of life", 450, 618, w("d3", "separate") - 0.3, NOTE, cps=22)
    W("D", "closest known relatives:", 1040, 296, w("d4", "closest") - 0.2, NOTE, B.MUTED, cps=26)
    W("D", "Asgard archaea", 1040, 362, w("d4", "Asgard") - 0.2, LABEL, HOST, cps=16)
    it = W("D", "2015:", 1040, 426, w("d4", "2015") - 0.2, NOTE, cps=16)
    W("D", "known only from DNA", 1040 + it.w + 14, 426, w("d4", "traces") - 0.2, NOTE, cps=22)
    W("D", "in deep-sea mud", 1040, 482, w("d4", "mud") - 0.3, NOTE, cps=22)
    sx = 1770
    pen.stroke(squiggle(*R("D", sx, 412), 164, 7, 0.0, waves=3.0, seed=160), pen.free, 0.2, B.MUTED, width=6)
    quick([squiggle(*R("D", sx + dx, 412 + dy), 34, 5, a, waves=1.5, seed=162 + k)
           for k, (dx, dy, a) in enumerate(((-52, 24, 0.3), (0, 34, -0.4), (50, 22, 0.6)))], pen.free, 0.06, DNA, width=5)
    quick(dashes(B.circle(*R("D", sx, 304), 42, seed=166), 4, 3), w("d4b", "seen") - 0.4, 0.035, HOST, width=5)
    W("D", "?", sx, 326, pen.free, LABEL, B.NAVY, align="center", cps=10)
    pen.stroke(B.line(*R("D", sx - 82, 464), *R("D", sx + 82, 462), sag=3, seed=168), w("d4b", "DNA") - 0.2, 0.2, B.GOLD,
               width=8, alpha=0.8)
    pen.stroke(flask(*R("D", sx, 578), 0.85, seed=170), w("d5", "lab") - 0.5, 0.35, B.NAVY, width=5)
    W("D", "12 years of trying", 1040, 540, w("d5", "twelve") - 0.2, NOTE, cps=24)
    it = W("D", "2020:", 1040, 596, w("d5", "2020") - 0.2, NOTE, cps=16)
    W("D", "grown in the lab", 1040 + it.w + 14, 596, pen.free, NOTE, cps=26)
    body2, arms2 = archaeon(*R("D", sx, 610), 14, seed=172, arms=((-2.3, 1.5, 0.5), (-0.8, 1.5, -0.5)))
    pen.stroke(body2, w("d5", "living") - 0.2, 0.15, HOST, width=5)
    quick(arms2[::2], pen.free, 0.06, HOST, width=3)
    W("D", "2 weeks or more to double", 1040, 651, w("d6", "two") - 0.2, NOTE, cps=24)
    # roughly two billion years ago: three frames
    W("D", "roughly 2 billion years ago", 1240, 710, w("d7", "Roughly"), NOTE, cps=24)
    fy = 815
    W("D", "maybe:", 64, fy + 16, w("d7", "ago") - 0.1, NOTE, B.MUTED, cps=18)
    f1, a1 = archaeon(*R("D", 320, fy), 56, seed=180, arms=((-0.6, 0.9, 0.5), (0.5, 0.8, -0.5), (2.6, 0.8, 0.5)))
    pen.stroke(f1, w("d7", "bacterium") - 0.5, 0.2, HOST, width=6)
    quick(a1, pen.free, 0.04, HOST, width=4)
    pen.stroke(rod(*R("D", 440, fy - 34), 62, 28, 0.4, seed=183), pen.free, 0.1, BACT, width=5)
    loop(*R("D", 436, fy - 36), 6, pen.free, 0.04, seed=184, width=4)
    pen.stroke(arrow(*R("D", 492, fy), *R("D", 540, fy), head=14), w("d7", "ended") - 0.2, 0.1, B.NAVY, width=5)
    pen.stroke(oval(*R("D", 615, fy), 52, 46, seed=185, amt=1.0), pen.free, 0.2, HOST, width=6)
    quick([B.spline(RP("D", [(645, fy - 40), (702, fy - 66), (744, fy - 34)]), n=8),
           B.spline(RP("D", [(645, fy + 40), (702, fy + 66), (744, fy + 34)]), n=8),
           B.spline(RP("D", [(570, fy + 26), (540, fy + 44), (528, fy + 62)]), n=6)], pen.free, 0.06, HOST, width=4)
    pen.stroke(rod(*R("D", 712, fy), 62, 28, 1.5, seed=188), pen.free, 0.1, BACT, width=5)
    loop(*R("D", 712, fy - 4), 6, pen.free, 0.04, seed=189, width=4)
    pen.stroke(arrow(*R("D", 776, fy), *R("D", 832, fy), head=14), w("d7", "inside") - 0.4, 0.1, B.NAVY, width=5)
    pen.stroke(oval(*R("D", 950, fy), 86, 76, seed=190, amt=1.5), pen.free, 0.25, HOST, width=6)
    pen.stroke(rod(*R("D", 956, fy + 4), 74, 34, 0.3, seed=191), pen.free, 0.12, BACT, width=5)
    loop(*R("D", 950, fy + 2), 8, w("d7", "stayed") - 0.1, 0.1, seed=192, width=4)
    W("D", "endosymbiosis", 1240, 786, w("d8", "endosymbiosis") - 0.2, 74, cps=16)
    W("D", "= living together, within", 1240, 847, w("d8", "living") - 0.3, NOTE, B.MUTED, cps=24)
    it = W("D", "swallowed?", 110, 709, w("d9", "swallowed") - 0.2, NOTE, B.MUTED, cps=18)
    it2 = W("D", "not settled", 110 + it.w + 26, 709, w("d9", "settled") - 0.5, NOTE, cps=20)
    W("D", "(not seen in archaea)", 110 + it.w + 26 + it2.w + 26, 709, w("d10", "seen") - 0.8, NOTE, B.MUTED, cps=24)
    W("D", "side by side", 330, 954, w("d10", "side") - 0.2, NOTE, align="center", cps=22)
    quick([arrow(*R("D", 671, fy - 10), *R("D", 695, fy - 10), head=8), arrow(*R("D", 695, fy + 10), *R("D", 671, fy + 10), head=8)],
          w("d10", "trading") - 0.3, 0.07, B.NAVY, width=4)
    W("D", "trading food", 640, 954, pen.free, NOTE, align="center", cps=22)
    W("D", "closed around", 950, 954, w("d10", "closed") - 0.2, NOTE, align="center", cps=22)
    for ic, word in ((fish(*R("D", 1290, 898), 0.75, seed=200), "animal"), (leaf(*R("D", 1415, 898), 0.7, seed=203), "plant"),
                     (mushroom(*R("D", 1530, 893), 0.68, seed=206), "fungus")):
        quick(ic, w("d11", word) - 0.2, 0.1, B.NAVY, width=5)
    W("D", "…", 1590, 906, pen.free, NOTE, B.NAVY, cps=10)
    it = W("D", "cells with a nucleus", 1140, 962, w("d11", "nucleus") - 0.5, NOTE, cps=24)
    pen.stroke(curve_arrow(RP("D", [(1050, 796), (1130, 800), (1212, 872)]), head=16), w("d11", "descends") - 0.1, 0.25,
               B.NAVY, width=5)
    W("D", "= eukaryotes", 1140 + it.w + 16, 962, w("d12", "Those"), NOTE, HOST, cps=18)

    # ================================================================ E: no way back
    go("E", c["e1"].start - 0.45)
    head("E", "No way back", pen.free)
    smito("E", 830, 172, 116, 52, 0.0, w("e1", "can't") - 0.3, 210)
    pen.stroke(B.spline(RP("E", [(968, 104), (938, 170), (968, 236)]), n=8), pen.free, 0.15, HOST, width=7)
    pen.stroke(arrow(*R("E", 902, 172), *R("E", 1080, 172), head=16), w("e1", "back") - 0.2, 0.15, B.NAVY, width=5)
    s1, s2_ = cross(*R("E", 1016, 172), 0.9)
    quick([s1, s2_], w("e1", "alone") - 0.2, 0.1, B.NAVY, width=8)
    loop(*R("E", 185, 410), 98, w("e2", "Free") - 0.1, 0.5, seed=220, width=10)
    tx = 325
    W("E", "free-living relatives:", tx, 380, pen.free, NOTE, cps=26)
    W("E", "a few thousand genes", tx, 436, w("e2", "thousand") - 0.3, NOTE, DNA, cps=22)
    Ms = mito(*R("E", 185, 612), 214, 100, seed=222, folds=3, skip=1)
    pen.stroke(Ms["outer"], w("e2", "human") - 0.3, 0.2, BACT, width=6)
    pen.stroke(Ms["inner"], pen.free, 0.2, BACT, width=4)
    loop(*Ms["loop"], 11, pen.free, 0.08, seed=223, width=5)
    it = W("E", "a human mitochondrion:", tx, 629, pen.free, NOTE, cps=28)
    W("E", "37", tx + it.w + 16, 629, w("e2", "thirty") - 0.1, LABEL, DNA, cps=10)
    pen.stroke(arrow(*R("E", 185, 520), *R("E", 185, 560), head=13), pen.free, 0.1, B.NAVY, width=5)
    quick([squiggle(*R("E", 270 + dx, 518 + dy), 20, 3, a, waves=1.0, seed=226 + k)
           for k, (dx, dy, a) in enumerate(((0, 0, 0.9), (22, 20, 0.4), (-12, 36, 1.2), (28, -14, 0.2)))],
          w("e3", "lost") - 0.4, 0.05, DNA, width=5, alpha=0.4)
    W("E", "most were lost", tx, 500, pen.free, NOTE, B.MUTED, cps=22)
    it = W("E", "some moved to the nucleus", tx, 558, w("e3", "Some") - 0.1, NOTE, cps=28)
    nuc = B.circle(*R("E", 1045, 546), 72, seed=230)
    pen.hatch(nuc, w("e3", "nucleus") - 0.4, 0.15, HOST, alpha=0.13)
    pen.stroke(nuc, pen.free, 0.25, HOST, width=7)
    pen.stroke(arrow(*R("E", tx + it.w + 14, 544), *R("E", 962, 544), head=13), pen.free, 0.08, DNA, width=5)
    quick([squiggle(*R("E", 1045 + dx, 546 + dy), 46, 7, a, seed=232 + k) for k, (dx, dy, a) in
           enumerate(((-22, -16, 0.5), (20, 10, -0.6)))], pen.free, 0.08, DNA, width=6)
    W("E", "nucleus", 1045, 668, pen.free, NOTE, HOST, align="center", cps=22)
    ME = mito(*R("E", 1575, 452), 430, 200, seed=240, folds=4, skip=1)
    pen.stroke(ME["outer"], c["e4"].start - 0.2, 0.35, BACT, width=7)
    pen.stroke(ME["inner"], pen.free, 0.45, BACT, width=5)
    lx, ly = ME["loop"]
    loop(lx, ly, 15, pen.free, 0.08, seed=242, width=5)
    W("E", "1,000+ proteins", 1575, 305, w("e4", "thousand") - 0.4, LABEL, align="center", cps=20)
    it = W("E", "all but 13:", 1380, 614, w("e4", "thirteen") - 0.3, NOTE, cps=20)
    dots(RP("E", [(1150, 500), (1168, 548), (1150, 596), (1200, 520), (1205, 574)]), w("e4", "made") - 0.2, B.NAVY,
         each=0.04, r=4, width=9, seed=244)
    for k, (y0, y1) in enumerate(((498, 425), (546, 462), (596, 498))):
        pen.stroke(curve_arrow(RP("E", [(1232, y0), (1290, (y0 + y1) / 2 + 22), (1348, y1)]), head=14),
                   w("e4", "shipped") - 0.3 if k == 0 else pen.free, 0.1, B.NAVY, width=5)
    W("E", "shipped in", 1380 + it.w + 14, 614, pen.free, NOTE, cps=22)
    W("E", "no longer a bacterium", 80, 748, w("e5", "longer") - 0.3, NOTE, B.MUTED, cps=24)
    it = W("E", "organelle", 80, 812, w("e5", "organelle") - 0.2, LABEL, cps=16)
    W("E", "= a working part of a cell", 80 + it.w + 18, 812, w("e5", "working") - 0.4, NOTE, cps=24)
    smito("E", 822, 888, 104, 46, 0.0, w("e6", "lodger") - 0.2, 250)
    W("E", "helps decide when the cell dies", 80, 905, w("e6", "decide") - 0.5, NOTE, cps=24)
    dots(RP("E", [(888, 882)]), w("e6", "release") - 0.1, B.NAVY, r=4, width=9, seed=252)
    pen.stroke(arrow(*R("E", 898, 884), *R("E", 928, 884), head=10), pen.free, 0.06, B.NAVY, width=4)
    quick(dashes(oval(*R("E", 1000, 884), 52, 46, seed=254, amt=1.0), 5, 4), w("e6", "apart") - 0.6, 0.045, HOST, width=6)
    quick([B.circle(*R("E", 1000 + dx, 884 + dy), 8, seed=256 + k) for k, (dx, dy) in
           enumerate(((-62, -50), (60, -54), (68, 30), (-52, 58)))], pen.free, 0.05, HOST, width=4)
    # the injury: a broken cell, its mitochondria spilled open (their gold DNA leaking), then the immune cell
    broken = oval(*R("E", 1215, 782), 84, 76, seed=260, start=0.75, over=-1.3, amt=1.5)
    pen.stroke(broken, w("e7", "body") - 0.2, 0.35, HOST, width=7)
    it = W("E", "serious injury:", 1100, 905, w("e8", "injury") - 0.3, NOTE, cps=24)
    for k, (x, y, a) in enumerate(((1335, 745, 0.3), (1392, 818, -0.5), (1452, 760, 0.9))):
        o, sq = small_mito(*R("E", x, y), 76, 34, a, seed=262 + k)
        if k != 1:                                         # two of the three are torn open at one end
            n = len(o)
            gx, gy = o[int(n * 0.9)]
            cx_, cy_ = R("E", x, y)
            d = math.hypot(gx - cx_, gy - cy_) or 1
            ux, uy = (gx - cx_) / d, (gy - cy_) / d
            o = o[:int(n * 0.8)]
        pen.stroke(o, w("e8", "spill") - 0.3 if k == 0 else pen.free, 0.12, BACT, width=5)
        pen.stroke(sq, pen.free, 0.06, BACT, width=3)
        if k != 1:
            quick([squiggle(gx + ux * 15 - uy * 7, gy + uy * 15 + ux * 7, 20, 4, a + 0.6, waves=1.0, seed=266 + k),
                   squiggle(gx + ux * 32 + uy * 8, gy + uy * 32 - ux * 8, 20, 4, a - 0.5, waves=1.0, seed=268 + k)],
                  w("e8", "contents") - 0.1 if k == 0 else pen.free, 0.06, DNA, width=5)
    imm = oval(*R("E", 1750, 782), 62, 56, seed=270, amt=1.2)
    pen.stroke(imm, w("e8", "immune") - 0.5, 0.3, B.NAVY, width=6)
    pen.hatch(B.circle(*R("E", 1760, 782), 19, seed=271), pen.free, 0.1, B.NAVY, alpha=0.75, gap=6, width=8)
    W("E", "the immune system", 1100 + it.w + 14, 905, pen.free, NOTE, cps=26)
    pen.stroke(arrow(*R("E", 1676, 782), *R("E", 1520, 780), head=16), w("e8", "reacts") - 0.2, 0.15, B.NAVY, width=6)
    W("E", "reacts much as it does to bacteria", 1100, 961, pen.free, NOTE, cps=34)
    W("E", "!", 1750, 706, w("e9", "accepted") - 0.3, LABEL, B.NAVY, align="center", cps=8)

    # ================================================================ F: it happened again
    go("F", c["f1"].start - 0.45)
    head("F", "It happened again", pen.free)
    pen.stroke(oval(*R("F", 400, 590), 300, 232, seed=280), w("f2", "cell") - 0.3, 0.5, HOST, width=8)
    nuc = B.circle(*R("F", 290, 575), 72, seed=281)
    pen.hatch(nuc, pen.free, 0.12, HOST, alpha=0.13)
    pen.stroke(nuc, pen.free, 0.22, HOST, width=6)
    pen.stroke(squiggle(*R("F", 290, 575), 66, 10, 0.4, seed=282), pen.free, 0.08, DNA, width=6)
    for k, (x, y, a) in enumerate(((500, 450, 0.3), (592, 548, -0.5))):
        smito("F", x, y, 106, 46, a, w("f2", "mitochondria") - 0.3 if k == 0 else pen.free, 284 + k)
    pen.stroke(rod(*R("F", 880, 462), 124, 56, -0.3, seed=290), w("f2", "second") - 0.2, 0.22, SUN, width=6)
    loop(*R("F", 868, 466), 12, pen.free, 0.08, seed=291, width=5)
    pen.stroke(arrow(*R("F", 806, 490), *R("F", 720, 530), head=16), pen.free, 0.12, B.NAVY, width=5)
    W("F", "cyanobacterium:", 760, 596, w("f2", "cyanobacterium") - 0.2, NOTE, SUN, cps=20)
    sc, rays = sun(*R("F", 880, 302), 30, seed=293)
    pen.stroke(sc, w("f2", "sunlight") - 0.6, 0.15, B.NAVY, width=5)
    quick(rays, pen.free, 0.03, B.NAVY, width=5)
    quick([arrow(*R("F", 880 + dx, 374), *R("F", 880 + dx * 0.8, 418), head=10, sag=0, seed=304 + k)
           for k, dx in enumerate((-30, 0, 30))], pen.free, 0.06, B.MUTED, width=4)
    W("F", "lives on sunlight", 760, 652, pen.free, NOTE, cps=26)
    C1 = chloro(*R("F", 500, 680), 176, 92, 0.2, seed=300)
    pen.hatch(C1[0], w("f3", "chloroplast") - 0.4, 0.15, SUN, alpha=0.16)
    pen.stroke(C1[0], pen.free, 0.3, SUN, width=6)
    quick(C1[1], pen.free, 0.06, SUN, width=4)
    W("F", "chloroplast", 400, 902, pen.free, LABEL, SUN, align="center", cps=18)
    pen.stroke(arrow(*R("F", 446, 846), *R("F", 484, 742), head=14), pen.free, 0.12, B.NAVY, width=5)
    loop(*C1[2], 13, w("f4", "loop") - 0.2, 0.12, seed=310, width=5)
    it = W("F", "own DNA loop,", 80, 962, pen.free, NOTE, cps=22)
    at_c = _local(*R("F", 500, 680), 0.2)
    dots([at_c(-70, 24), at_c(-22, 30), at_c(66, 20), at_c(-10, -30)], w("f4", "ribosomes") - 0.3, SUN, r=4, width=8, seed=312)
    W("F", "own ribosomes", 80 + it.w + 16, 962, pen.free, NOTE, cps=22)
    for k, (x, y, a, ln) in enumerate(((335, 425, -0.2, 150), (290, 725, 0.3, 140))):
        co, cs, lp = chloro(*R("F", x, y), ln, 76, a, seed=320 + k * 5)
        pen.stroke(co, w("f5", "plant") - 0.3 if k == 0 else pen.free, 0.2, SUN, width=6)
        quick(cs, pen.free, 0.05, SUN, width=4)
        loop(*lp, 10, pen.free, 0.06, seed=322 + k, width=4)
    W("F", "plant cell:", 760, 748, pen.free, NOTE, cps=20)
    W("F", "two former bacteria", 760, 804, w("f5", "two") - 0.3, NOTE, cps=24)
    pen.stroke(oval(*R("F", 790, 856), 26, 15, seed=330, amt=0.8), w("f5", "catch") - 0.3, 0.1, SUN, width=5)
    W("F", "catches sunlight", 832, 874, pen.free, NOTE, SUN, cps=24)
    pen.stroke(rod(*R("F", 790, 914), 54, 24, 0.0, seed=331), w("f5", "burn") - 0.3, 0.1, BACT, width=5)
    W("F", "burns the food", 832, 932, pen.free, NOTE, BACT, cps=24)
    # the sea alga and its new part (described in 2024; the partnership itself is about 100 million years old)
    pen.stroke(squiggle(*R("F", 1545, 384), 590, 8, 0.0, waves=5.0, seed=342), w("f6", "still") - 0.2, 0.35, B.MUTED, width=5)
    W("F", "described in 2024", 1250, 318, w("f6", "2024") - 0.4, LABEL, cps=22)
    pen.stroke(oval(*R("F", 1485, 618), 38, 24, 0.2, seed=340, amt=0.8), w("f6", "former") - 0.2, 0.2, B.NAVY, width=6)
    loop(*R("F", 1483, 618), 9, pen.free, 0.06, seed=341, width=4)
    pen.stroke(B.circle(*R("F", 1420, 560), 140, seed=343), w("f6", "inside") - 0.4, 0.35, HOST, width=7)
    anuc = B.circle(*R("F", 1362, 522), 40, seed=344)
    pen.hatch(anuc, pen.free, 0.08, HOST, alpha=0.13)
    quick([anuc], pen.free, 0.1, HOST, width=5)
    quick([squiggle(*R("F", 1362, 522), 38, 6, 0.4, seed=346)], pen.free, 0.06, DNA, width=5)
    co, cs, _ = chloro(*R("F", 1470, 498), 92, 48, -0.2, seed=345)
    o, sq = small_mito(*R("F", 1368, 628), 72, 32, 0.5, seed=348)
    quick([co] + cs, pen.free, 0.07, SUN, width=4)
    quick([o, sq], pen.free, 0.07, BACT, width=4)
    W("F", "a sea alga", 1605, 472, w("f6", "alga") - 0.3, NOTE, HOST, cps=22)
    W("F", "an organelle in the making", 1250, 752, w("f6", "organelle") - 0.4, NOTE, cps=28)
    W("F", "about 100 million years old", 1250, 808, pen.free, NOTE, B.MUTED, cps=30)
    W("F", "turns nitrogen gas into", 1250, 864, w("f7", "nitrogen") - 0.2, NOTE, cps=26)
    W("F", "a form the alga can use", 1250, 920, w("f7", "form") - 0.3, NOTE, cps=26)
    it = W("F", "nitroplast", 1612, 638, w("f7", "nitroplast") - 0.3, 58, cps=14)
    pen.stroke(arrow(*R("F", 1604, 620), *R("F", 1534, 618), head=14), pen.free, 0.1, B.NAVY, width=5)
    pen.stroke(B.line(*R("F", 1610, 658), *R("F", 1616 + it.w, 655), sag=3), pen.free, 0.15, B.NAVY, width=6)

    # ================================================================ wrap: the whole board, each region lights up
    t_wrap = c["w1"].start - 0.45
    if pen.free > t_wrap:
        pen.notes.append(f"pen still busy {pen.free - t_wrap:.1f}s into the final zoom-out")
    b.cam.frame(max(t_wrap, pen.free), 1.6, 0, 0, 5760, 2160, margin=220)
    pen.wait(c["w1"].start + 1.0)
    for reg, word in zip("ABCDEF", ("powerhouse", "bacterium", "moved", "billion", "genes", "never")):
        x0, y0 = REGION[reg]
        bx_ = [(x0 + 40, y0 + 40), (x0 + 1880, y0 + 40), (x0 + 1880, y0 + 1040), (x0 + 40, y0 + 1040), (x0 + 40, y0 + 40)]
        pen.stroke(B.wobble(bx_, 7, 3.0), w("w1", word), 0.4, B.GOLD, width=22, alpha=0.8)

    pen.stroke(B.line(*R("A", 795, 322), *R("A", 1415, 316), sag=4, seed=9), w("w2", "burning") - 0.1, 0.5, B.GOLD, width=18,
               alpha=0.8)

    # ---- outro: the board fades to a background and the series logo plays over it, with its jingle
    t = b.veil(max(c["w2"].end + 0.5, pen.free + 0.3), 1.2).t1
    t = b.logo(2880, 960, t - 0.7, size=600, sub="@teenytinyology")
    dur = t + 2.5
    b.meta = dict(pen=pen, t_voice=t_voice, t_wrap=t_wrap)
    return b, voice, c, dur


def thumbnail(path):
    """1280x720 YouTube thumbnail: the lesson's claim in big marker letters ("were once", never "are"), one large
    mitochondrion with its gold loop of DNA, a small free bacterium beside it, the logo."""
    b = B.Board()
    b.write("Mitochondria", 100, 250, 150, B.NAVY, 0.0, dur=0.1)
    b.write("were once", 100, 420, 140, B.NAVY, 0.0, dur=0.1)
    tt = b.write("BACTERIA", 100, 640, 210, BACT, 0.0, dur=0.1)
    b.stroke(B.line(92, 706, 112 + tt.w, 698, sag=6), 0.0, 0.1, B.GOLD, width=22)
    M = mito(1450, 430, 720, 320, seed=40)
    b.stroke(M["outer"], 0.0, 0.1, BACT, width=13)
    b.stroke(M["inner"], 0.0, 0.1, BACT, width=9)
    lx, ly = M["loop"]
    b.stroke(B.circle(lx, ly, 58, seed=62), 0.0, 0.1, B.GOLD, width=16, alpha=0.75)
    b.stroke(B.circle(lx, ly, 38, seed=55), 0.0, 0.1, DNA, width=11)
    b.stroke(rod(1300, 830, 330, 140, -0.08, seed=60), 0.0, 0.1, BACT, width=12)
    b.stroke(B.circle(1250, 834, 34, seed=61), 0.0, 0.1, DNA, width=10)
    b.stroke(curve_arrow([(1490, 820), (1640, 790), (1660, 640)], head=34), 0.0, 0.1, B.NAVY, width=9)
    b.logo(520, 900, 0.0, size=90, sub="Lessons")
    return render.thumbnail(lambda c, t: b.render(c, t, "none"), 30.0, path)


def report(b, c):
    """The automatic checks: late items (lag test), still stretches, layout. Printed before stills and renders."""
    pen, t0, t1 = b.meta["pen"], b.meta["t_voice"], b.meta["t_wrap"]
    late = [(round(lag, 1), round(t, 1), what) for lag, t, what in pen.lags if lag > 1.5]
    print(f"narration starts at {t0:.2f} s (preview times + {t0 - 0.8:.2f})")
    print("items > 1.5 s after their cue:", late or "none")
    print("camera / pen notes:", pen.notes or "none")
    print("still stretches > 5 s:", [(round(a, 1), round(z, 1)) for a, z in still_stretches(b, t0, c["w2"].end)] or "none")
    probs = check_layout(b, t0, t1) + [f'line through text: stroke at {t:.1f}s crosses "{txt}"'
                                       for t, txt in strokes_on_text(b, t0, t1)]
    print(f"layout: {len(probs)} problem(s)")
    for p in probs:
        print("  -", p)


def frame_fn(b):
    return lambda cc, t: b.render(cc, t, "marker")


def region_times(b, c):
    """One moment per region with everything in it drawn: just before the camera leaves it. Then the whole board."""
    return [m[0] - 0.05 for m in b.cam.moves] + [c["w2"].end]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["check", "stills", "render", "thumbnail"])
    ap.add_argument("--copy-to", default="")
    ap.add_argument("--version", default="v1")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    if a.cmd == "thumbnail":
        print(thumbnail(os.path.join(OUT, "thumbnail.png")))
        return
    b, voice, c, dur = build()
    fn = frame_fn(b)
    print(f"duration {dur:.1f} s")
    report(b, c)
    if a.cmd == "check":
        return
    if a.cmd == "stills":
        for f in os.listdir(OUT):
            if f.startswith("still_"):
                os.remove(os.path.join(OUT, f))
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1920, 1080)
        paths = []
        for i, t in enumerate(region_times(b, c)):
            b.render(cairo.Context(s), t, "none")     # no marker in the review stills: nothing hidden
            p = os.path.join(OUT, f"still_{i + 1:02d}.png")
            s.write_to_png(p)
            paths.append(p)
        sheet = render.contact_sheet(paths, os.path.join(OUT, "sheet.png"), cols=3, width=2700)
        print(sheet)
        if a.copy_to:
            import shutil
            os.makedirs(a.copy_to, exist_ok=True)
            for i, p in enumerate(paths):
                shutil.copy(p, os.path.join(a.copy_to, f"l003_board_{a.version}_{i + 1:02d}.png"))
            shutil.copy(sheet, os.path.join(a.copy_to, f"l003_board_{a.version}_sheet.png"))
        return
    wav = B.mixdown(b, voice, dur, os.path.join(OUT, "l003_audio.wav"))
    p = os.path.join(OUT, "l003-mitochondria.mp4")
    render.encode(fn, dur, p, size=(1920, 1080), audio_wav=wav)
    print(p, f"{mix.measure_lufs(p):.1f} LUFS")
    print(thumbnail(os.path.join(OUT, "thumbnail.png")))


if __name__ == "__main__":
    main()
