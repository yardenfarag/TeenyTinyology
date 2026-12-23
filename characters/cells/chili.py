"""Model-sheet cells for Chili (paste into characters/model_sheet.py: import chili, add CELLS_CHILI to CELLS)."""
import math

from characters import chili, peanut
from engine.core import hexc


def _ground(c, y, col="#d9c29a"):
    c.set_source_rgba(*hexc(col))
    c.rectangle(0, y, 600, 200)
    c.fill()


def cell_chili(c, st, t):
    _ground(c, 430)
    chili.draw(c, st, 290, 430, 1.55, t=t, happy=0.5)


def cell_chili_walk(c, st, t):
    _ground(c, 470)
    for k, w in enumerate((0.0, 23.0, 46.0, 69.0)):
        y = 170 + k * 100
        chili.draw(c, st, 290, y, 0.62, walk=w + t * 40, t=t + k, shadow=False)
        c.set_source_rgba(0.4, 0.3, 0.2, 0.3)
        c.rectangle(90, y, 400, 2)
        c.fill()


def cell_chili_alarm(c, st, t):
    _ground(c, 440)
    chili.draw(c, st, 300, 440, 1.35, t=t, alarm=1.0)


def cell_chili_bite(c, st, t):
    # skin: a fold of grey elephant hide; she grips it with her jaws, gaster up
    c.set_source_rgba(*hexc("#8d8486"))
    c.move_to(0, 380)
    c.curve_to(200, 360, 360, 400, 600, 360)
    c.line_to(600, 600)
    c.line_to(0, 600)
    c.fill()
    for k in range(9):
        c.move_to(30 + k * 64, 400 + 8 * math.sin(k))
        c.curve_to(50 + k * 64, 430, 40 + k * 64, 470, 60 + k * 64, 520)
        c.set_source_rgba(0.35, 0.3, 0.3, 0.35)
        c.set_line_width(3)
        c.stroke()
    chili.draw(c, st, 250, 392, 1.35, t=t, alarm=1.0, bite=1.0, shadow=False)


def cell_chili_steps(c, st, t):
    _ground(c, 470)
    for k, a in enumerate((0.05, 0.2, 0.4, 0.7)):
        x, y = 150 + (k % 2) * 260, 260 + (k // 2) * 200
        chili.draw(c, st, x, y, 0.62, t=t, alarm=a, bite=0.0)


def cell_brood(c, st, t):
    _ground(c, 470, "#cdb48c")
    chili.draw_egg(c, st, 90, 200, 1.3)
    chili.draw_egg(c, st, 130, 215, 1.3, ang=0.8)
    chili.draw_egg(c, st, 105, 240, 1.3, ang=2.0)
    chili.draw_larva(c, st, 210, 230, 0.6, grown=0.35, wiggle=t)
    chili.draw_larva(c, st, 380, 230, 0.95, grown=1.0, wiggle=t + 1)
    chili.draw_pupa(c, st, 190, 420, 0.9, dark=0.0)
    chili.draw_pupa(c, st, 430, 420, 0.9, dark=0.8)


def cell_swarm(c, st, t):
    # sisters pour out of a hole and run up a trunk-like curve
    c.set_source_rgba(*hexc("#8d8486"))
    c.move_to(330, 600)
    c.curve_to(330, 420, 380, 260, 560, 150)
    c.line_to(600, 220)
    c.curve_to(450, 320, 440, 440, 460, 600)
    c.fill()
    c.arc(120, 470, 34, 0, 6.3)
    c.set_source_rgba(*hexc("#3a2430"))
    c.fill()
    c.arc(120, 470, 9, 0, 6.3)
    c.set_source_rgba(0.05, 0.02, 0.02, 1)
    c.fill()
    path = [(120, 470), (220, 500), (330, 480), (370, 380), (420, 280), (520, 200), (600, 160)]
    chili.draw_swarm(c, st, path, 4, s=0.15, t=t, seed=3, width=12, fade=20)
    chili.draw_swarm_area(c, st, [(40, 130), (230, 110), (260, 260), (60, 290)], 3, s=0.13, t=t)


CELLS_CHILI = {"chili": [("Chili, the acacia ant", cell_chili), ("Walking (four steps)", cell_chili_walk),
               ("Alarm: gaster up, jaws open", cell_chili_alarm), ("Alarm 0.05 · 0.2 · 0.4 · 0.7", cell_chili_steps),
               ("Bite: gripping elephant skin", cell_chili_bite), ("Her young: eggs, grubs, pupae", cell_brood),
               ("Sisters pour out and swarm", cell_swarm)]}
