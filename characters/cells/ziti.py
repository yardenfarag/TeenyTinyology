"""Model-sheet cells for Ziti the nodule worm."""
from characters import clementine, ziti


def cell_ziti(c, st, t):
    ziti.draw(c, st, ziti.wave(70, 270, 390, t, 0.05, 30), 58)


def cell_caught(c, st, t):
    ziti.draw(c, st, [(262, 170), (266, 250), (290, 330), (370, 380), (490, 370)], 46, mood=-0.6)
    clementine.leaf(c, st, 70, 310, 2.6, 0, 1.0)


CELLS_ZITI = {"ziti": [("Ziti", cell_ziti), ("Ziti caught in a folded leaf", cell_caught)]}
