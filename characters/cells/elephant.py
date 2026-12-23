"""Model-sheet cells for the elephant (e036, unnamed), in the characters/model_sheet.py format.

Paste the functions and CELLS_ELEPHANT into model_sheet.py (add `elephant` to its import line; `_ground` and `_branch` are helpers).
"""
import math

from characters import elephant
from engine.core import hexc, smooth_path


def _ground(c, y, x0=0, x1=600):
    c.rectangle(x0, y, x1 - x0, 600 - y)
    c.set_source_rgba(*hexc("#d9c39a")[:3], 0.55)
    c.fill()


def _branch(c, st, pts, w=16):
    """A stand-in whistling-thorn branch: a dark twig with paired white thorns and small leaves."""
    smooth_path(c, pts)
    c.set_source_rgba(*hexc("#4a3426"))
    c.set_line_width(w)
    c.set_line_cap(1)
    c.stroke()
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        for k in range(3):
            f = (k + 0.5) / 3
            x, y = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
            for sgn in (-1, 1):
                c.move_to(x, y)
                c.line_to(x + 10 * sgn, y - 22)
                c.set_source_rgba(*hexc("#f4efe4"))
                c.set_line_width(3)
                c.stroke()
            for j in range(4):
                c.arc(x + 14 * math.cos(j * 1.6 + k), y + 10 + 9 * math.sin(j * 1.6 + k), 6, 0, 6.3)
                c.set_source_rgba(*hexc("#7c9a4c")[:3], 0.9)
                c.fill()


# ---------------------------------------------------------------- elephant
E_S = 0.46


def cell_elephant(c, st, t):
    _ground(c, 520)
    elephant.draw(c, st, 250, 520, E_S, ear=1.0, flap=t * 1.2, blink=(t % 3) < 0.12, breathe=math.sin(t * 1.5), tail=t * 2, sway=t)


def cell_elephant_walk(c, st, t):
    _ground(c, 520)
    w = (t * 260) % 4000
    elephant.draw(c, st, 250, 520, E_S, walk=w, ear=0.2, tail=t * 2, sway=t)


def cell_elephant_reach(c, st, t):
    _ground(c, 540)
    x, y, s = 200, 540, 0.40
    br = (900, -720)
    bx, by = x + br[0] * s, y + br[1] * s
    _branch(c, st, [(600, by - 60), (bx + 40, by - 20), (bx - 20, by + 12), (bx - 70, by + 30)])
    elephant.draw(c, st, x, y, s, reach=1.0, branch=br, ear=0.4, tail=t)


def cell_elephant_eat(c, st, t):
    _ground(c, 520)
    elephant.draw(c, st, 250, 520, E_S, pull=1.0, chew=t * 1.5, ear=0.2, tail=t)


def cell_elephant_flinch(c, st, t):
    _ground(c, 520)
    elephant.draw(c, st, 270, 520, E_S, flinch=1.0, shake=t * 9, tail=t * 3, swish=0.6)


def cell_elephant_push(c, st, t):
    _ground(c, 520)
    x, y, s = 220, 520, E_S
    fx, fy = elephant.forehead_world(x, y, s, push=1.0)
    lean = 0.28
    c.save()                                                   # a small whistling-thorn trunk, leaning over
    c.translate(fx + 14 - (520 - fy) * math.tan(lean), 520)
    c.rotate(lean)
    c.rectangle(-11, -300, 22, 300)
    c.set_source_rgba(*hexc("#5a4030"))
    c.fill()
    c.restore()
    elephant.draw(c, st, x, y, s, push=1.0, ear=0.5, tail=t)


def cell_elephant_cute_real(c, st, t):
    _ground(c, 520)
    elephant.draw(c, st, 250, 520, E_S, ear=0.0, tail=t)


CELLS_ELEPHANT = {
    "elephant": [("Elephant (no name): ears out", cell_elephant), ("Walking", cell_elephant_walk),
                 ("Trunk in a branch (stand-in branch)", cell_elephant_reach), ("Trunk to mouth, chewing", cell_elephant_eat),
                 ("Bitten: flinches back", cell_elephant_flinch), ("Pushing a tree over", cell_elephant_push)],
}
