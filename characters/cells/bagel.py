"""Model-sheet cells for Bagel (king penguin), Puff (his chick) and Tater (a stomach bacterium)."""
import math

from characters import bagel, puff, tater


def cell_bagel(c, st, t):
    bagel.draw(c, st, 250, 490, 0.36, breathe=math.sin(t * 2))


def cell_egg(c, st, t):
    bagel.draw(c, st, 150, 450, 0.70, egg=1, fold=0.05, bend=0.5)


def cell_xray(c, st, t):
    from episodes.e038_penguin_lunch import scenery
    bagel.draw(c, st, 250, 490, 0.36, flip=0.42, belly=lambda cc: scenery.stomach(cc, t, 0.2, 0.2), egg=1)


def cell_puff(c, st, t):
    puff.draw(c, st, 260, 430, 1.75, phase=t)


def cell_beg(c, st, t):
    puff.draw(c, st, 240, 440, 1.75, gape=0.9, reach=0.7, pitch=-0.6, full=0.5, phase=t)


def cell_tater(c, st, t):
    tater.draw(c, st, 270, 260, 1.15, mood=1.0, phase=t)


def cell_protein(c, st, t):
    tater.draw(c, st, 250, 330, 0.8, 0.1, face=False, pale=1.0, seed=3, phase=t)
    tater.draw_spheniscin(c, 270, 140, 1.4)


CELLS_BAGEL = {"bagel": [("Bagel", cell_bagel), ("Bagel and the egg", cell_egg), ("Bagel, belly x-ray", cell_xray)]}
CELLS_PUFF = {"puff": [("Puff", cell_puff), ("Puff begging", cell_beg)]}
CELLS_TATER = {"tater": [("Tater", cell_tater), ("dead bacterium + spheniscin", cell_protein)]}
