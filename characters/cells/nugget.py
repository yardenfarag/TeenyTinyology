"""Model-sheet cells for Nugget (paste into characters/model_sheet.py: import nugget, add these cells to CELLS)."""
import math

from characters import chili, nugget, peanut
from engine.core import hexc, text_center


def _ground(c, y, col="#d9c29a"):
    c.set_source_rgba(*hexc(col))
    c.rectangle(0, y, 600, 200)
    c.fill()


def cell_nugget(c, st, t):
    _ground(c, 440)
    nugget.draw(c, st, 270, 440, 1.5, t=t, happy=0.7)


def cell_nugget_walk(c, st, t):
    _ground(c, 470)
    for k, w in enumerate((0.0, 21.0, 42.0, 63.0)):
        y = 170 + k * 100
        nugget.draw(c, st, 290, y, 0.6, walk=w + t * 40, t=t + k, shadow=False)
        c.set_source_rgba(0.4, 0.3, 0.2, 0.3)
        c.rectangle(90, y, 400, 2)
        c.fill()


def cell_nugget_carry(c, st, t):
    _ground(c, 460)
    nugget.draw(c, st, 170, 280, 0.95, t=t, carry="egg", walk=20)
    nugget.draw(c, st, 330, 460, 0.95, t=t, carry="larva", walk=50)


def cell_majors_minors(c, st, t):
    _ground(c, 470)
    nugget.draw(c, st, 200, 470, 0.95, t=t, alarm=1.0)
    nugget.draw_minor(c, st, 430, 470, 0.95, t=t, alarm=0.7, walk=30)
    nugget.draw_minor(c, st, 430, 300, 0.95, t=t + 1, walk=10, mirror=True)
    nugget.draw_minors(c, st, [(30, 170), (200, 190), (380, 160), (560, 190)], 3.5, s=0.3, t=t)


def cell_minors_crowd(c, st, t):
    _ground(c, 300, "#cdb48c")
    nugget.draw_minors(c, st, [(40, 330), (520, 330), (540, 540), (20, 540)], 3.0, s=0.3, t=t, area=True)
    nugget.draw_minors(c, st, [(0, 180), (250, 230), (560, 160)], 3.0, s=0.3, t=t, seed=8)


def cell_underground(c, st, t):
    nugget.draw_chamber(c, st, 300, 420, 520, 250, t=t, frame=(0, 0, 600, 600))
    chili.draw_larva(c, st, 95, 404, 0.4, grown=0.8, wiggle=t)
    for k in range(3):
        chili.draw_egg(c, st, 330 + 15 * k, 412 - 6 * (k % 2), 0.55, ang=k)
    nugget.draw(c, st, 215, 420, 0.9, t=t, happy=0.8)
    nugget.draw_minor(c, st, 450, 420, 0.9, t=t + 1, head_dip=0.3)


def cell_lineup(c, st, t):
    k = 0.58
    _ground(c, 520)
    pk = k * 6.0 * chili.UNITS_PER_MM / 300.0           # Peanut is ~300 units long at s = 1 (a wood ant ~6 mm)
    chili.draw(c, st, 150, 250, k, t=t)
    nugget.draw(c, st, 410, 250, k, t=t)
    nugget.draw_minor(c, st, 150, 400, k, t=t)
    peanut.draw(c, st, 380, 520, pk, phase=t * 4, wiggle=t * 3, walking=False)
    for x, y, txt in ((150, 285, "Chili 3.5 mm"), (410, 285, "Nugget 3.4 mm"), (150, 435, "a minor 2 mm"),
                      (130, 520, "Peanut ~6 mm")):
        text_center(c, txt, x, y + 8, 22, hexc("#3a2a1a"), bold=True)


CELLS_NUGGET = {"nugget": [("Nugget, a big-headed ant", cell_nugget), ("Walking (four steps)", cell_nugget_walk),
                ("Carrying an egg · a grub", cell_nugget_carry), ("Major (Nugget) and minors", cell_majors_minors),
                ("Minors: a crowd", cell_minors_crowd), ("At home underground", cell_underground),
                ("Same scale: Chili, Nugget, Peanut", cell_lineup)]}
