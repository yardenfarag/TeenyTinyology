"""Model-sheet cells for Clementine the chimpanzee."""
from characters import clementine as k


def cell_sit(c, st, t):
    k.draw(c, st, 230, 520, 0.56)


def cell_unwell(c, st, t):
    k.draw(c, st, 220, 520, 0.56, unwell=1.0, look=(0, 0.6))


def cell_feed(c, st, t):
    k.draw(c, st, 210, 520, 0.56, feed=True, leaf_out=0.88, fold=0.6, mouth=0.65, look=(0.3, 0.5))


def cell_walk(c, st, t):
    k.draw(c, st, 270, 480, 0.50, "walk", walk=t * 0.5)


def cell_heads(c, st, t):
    k.draw_front(c, st, 160, 320, 0.95)
    k.draw_profile(c, st, 410, 320, 0.95)


CELLS_CLEMENTINE = {"clementine": [("Clementine", cell_sit), ("Clementine unwell", cell_unwell), ("Clementine feeding a leaf", cell_feed),
                                   ("Clementine knuckle-walking", cell_walk), ("Clementine: heads", cell_heads)]}
