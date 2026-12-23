"""Model-sheet cells for the buffalo (e036, unnamed) and the size line-up, in the characters/model_sheet.py format.

Paste the functions and CELLS_BUFFALO into model_sheet.py (add `buffalo, elephant, ziggy` to its import line).
"""
import math

from characters import buffalo, elephant, ziggy
from engine.core import hexc, text_center


def _ground(c, y):
    c.rectangle(0, y, 600, 600 - y)
    c.set_source_rgba(*hexc("#d9c39a")[:3], 0.55)
    c.fill()


B_S = 0.56


def cell_buffalo(c, st, t):
    _ground(c, 470)
    buffalo.draw(c, st, 270, 470, B_S, blink=(t % 3) < 0.12, tail=t * 2, swish=0.3, breathe=math.sin(t * 1.6))


def cell_buffalo_walk(c, st, t):
    _ground(c, 470)
    buffalo.draw(c, st, 270, 470, B_S, walk=(t * 200) % 3000, tail=t * 2)


def cell_buffalo_graze(c, st, t):
    _ground(c, 470)
    buffalo.draw(c, st, 250, 470, B_S, graze=1.0, chew=t * 1.4, tail=t * 2, swish=0.4)


def cell_buffalo_alert(c, st, t):
    _ground(c, 470)
    buffalo.draw(c, st, 260, 470, B_S, alert=1.0, tail=t)


def cell_buffalo_defend(c, st, t):
    _ground(c, 470)
    buffalo.draw(c, st, 250, 470, B_S, defend=1.0, hook=0.35, stamp=0.6, tail=t)


def cell_buffalo_herd(c, st, t):
    _ground(c, 440)
    for i, (x, y, s, kw) in enumerate(((150, 400, 0.34, dict(seed=3, bull=False, graze=1.0)), (440, 405, 0.34, dict(seed=5, alert=1.0)),
                                       (300, 470, 0.40, dict(seed=1, defend=1.0, stamp=0.3)), (110, 500, 0.38, dict(seed=7, bull=False, alert=0.6)))):
        buffalo.draw(c, st, x, y, s, tail=t + i, **kw)


def cell_lineup(c, st, t):
    """Ziggy, his mother, the buffalo and the elephant at true size (Ziggy at s = 0.20)."""
    _ground(c, 500)
    k = 0.20
    buffalo.draw(c, st, 470, 500, k * buffalo.ZIGGY_K, tail=t)
    elephant.draw(c, st, 175, 500, k * elephant.ZIGGY_K, ear=0.3, tail=t)
    ziggy.draw_mother(c, st, 250, 560, k * ziggy.MOTHER_K, tail=t)
    ziggy.draw(c, st, 440, 560, k, tail=t)
    for x, y, lab in ((110, 190, "elephant cow 2.6 m"), (480, 330, "buffalo 1.5 m"), (250, 588, "zebra 1.3 m"), (440, 588, "Ziggy 0.85 m")):
        text_center(c, lab, x, y, 19, hexc("#3a2a1a"), bold=True)


CELLS_BUFFALO = {
    "buffalo": [("Buffalo (bull, no name)", cell_buffalo), ("Walking", cell_buffalo_walk), ("Grazing, chewing", cell_buffalo_graze),
                ("Alert: head up, staring", cell_buffalo_alert), ("Defending: horns forward, stamping", cell_buffalo_defend),
                ("The herd (seeds; two cows)", cell_buffalo_herd), ("Sizes: elephant, buffalo, zebra, Ziggy", cell_lineup)],
}


def _style_e(c, st, t):
    _ground(c, 520)
    elephant.draw(c, st, 250, 520, 0.46, ear=0.3, tail=t)


def _style_b(c, st, t):
    _ground(c, 470)
    buffalo.draw(c, st, 270, 470, B_S, tail=t)


STYLE_CELLS = [("Elephant", _style_e), ("Buffalo", _style_b)]
