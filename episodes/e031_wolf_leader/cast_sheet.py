"""The cast picture of e031 (Barley, his pack, the cougar and Cashew).

    .venv/Scripts/python -m episodes.e031_wolf_leader.cast_sheet         -> for-review/e031_wolf_leader/1_cast/e031_cast_v1.png
    .venv/Scripts/python -m episodes.e031_wolf_leader.cast_sheet walk    -> ..._walk_v1.png (8 steps of the walk and of the trot)
"""
import sys
from pathlib import Path

from characters import barley, cashew
from engine import style
from engine.core import TAU, hexc, new_surface, text_center
from episodes.e031_wolf_leader import cougar

OUT = Path(__file__).resolve().parents[2] / "for-review" / "e031_wolf_leader" / "1_cast"
BG, INK = hexc("#e4e9ec"), hexc("#33271a")
W, H = 2760, 3500


def label(c, txt, x, y, size=30, bold=False):
    text_center(c, txt, x, y, size, INK, bold=bold)


def sheet():
    st = style.get("illustrated")
    sf, c = new_surface(W, H)
    c.set_source_rgba(*BG)
    c.paint()
    label(c, "e031: Barley (a grey wolf), his pack, and Cashew (Toxoplasma, from e008)", W / 2, 66, 46, bold=True)
    barley.draw(c, st, 510, 980, 1.42)
    label(c, "Barley, standing", 520, 1050)
    heads = (("profile", {}), ("turning", dict(turn=0.5)), ("looking at us", dict(turn=1.0)), ("howling", dict(nod=-0.8, mouth=0.7, ear=-0.7)), ("blink", dict(turn=0.6, blink=1)), ("ears back", dict(turn=0.8, ear=-0.8)))
    for i, (txt, k) in enumerate(heads):
        x, y = 1580 + (i % 3) * 410, 290 + (i // 3) * 460
        barley.draw_head(c, st, x, y, 1.25, **k)
        label(c, txt, x + 20, y + 270)
    poses = (("howling", dict(neck=-1, nod=-0.1, mouth=0.3, ear=-0.8)), ("nose to the ground", dict(neck=1.0, nod=0.05)), ("looking at us", dict(turn=0.75)), ("trotting", dict(walk=300, gait=1, tail=0.45)))
    for i, (txt, k) in enumerate(poses):
        x = 290 + i * 655
        barley.draw(c, st, x, 1660, 0.82, **k)
        label(c, txt, x + 60, 1725)
    for i, (txt, k) in enumerate((("black brother", dict(coat="black")), ("pale mother", dict(coat="pale", turn=0.4)), ("grey father", dict(coat="grey")), ("the silver female he meets", dict(coat="silver", turn=0.4)))):
        x = 290 + i * 655
        barley.draw(c, st, x, 2270, 0.82, **k)
        label(c, txt, x + 60, 2335)
    for i, (txt, k) in enumerate((("pup", dict(pup=True)), ("black pup", dict(pup=True, coat="black", turn=0.6)))):
        barley.draw(c, st, 260 + i * 440, 2830, 0.80, **k)
        label(c, txt, 290 + i * 440, 2895)
    cougar.draw(c, st, 1480, 2830, 0.98)
    label(c, "cougar (one pose, plus her tracks and droppings)", 1480, 2895)
    cougar.draw_droppings(c, st, 2230, 2560, 1.2)
    for i, (cat, txt) in enumerate(((True, "cougar print: no claws"), (False, "wolf print: claws"))):
        cougar.draw_track(c, 2080 + i * 340, 2760, 1.5, 0.0, 1.0, cat=cat)
        label(c, txt, 2080 + i * 340, 2895, 26)
    cashew.draw(c, st, 420, 3180, 3.2, happy=0.6)
    cashew.draw_oocyst(c, st, 1180, 3180, 130, 1.0)
    cashew.draw_cyst(c, st, 1860, 3180, 150, 1.0, n=26)
    for x, txt in ((420, "Cashew, one living cell"), (1180, "her young in a hard case, from a cat"), (1860, "a tiny sac in the brain")):
        label(c, txt, x, 3410)
    return sf


def walk():
    st = style.get("illustrated")
    sf, c = new_surface(2760, 1880)
    c.set_source_rgba(*BG)
    c.paint()
    s = 0.60
    for gait, (txt, stride) in enumerate((("walk: hind foot, then the front foot on the same side", barley.STRIDE), ("trot: opposite feet together", barley.TROT))):
        label(c, txt, 1350, 50 + gait * 920, 34, bold=True)
        for i in range(8):
            x, y, w = 300 + (i % 4) * 665, 450 + gait * 920 + (i // 4) * 420, stride * i / 8
            barley.draw(c, st, x, y, s, walk=w, gait=gait, tail=0.1 + 0.35 * gait)
            for key, col in (("nh", "#c0392b"), ("nf", "#c0392b"), ("fh", "#2c6fbb"), ("ff", "#2c6fbb")):
                fx, fy = barley.foot_world(x, y, s, key, w, gait)
                stand = barley.foot_world(0, 0, s, key)[1]
                c.arc(fx, y + 18, 6, 0, TAU)
                c.set_source_rgba(*hexc(col))
                c.fill() if fy - y > stand - 2 else c.stroke()
            label(c, str(i + 1), x, y + 50, 24)
    return sf


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    if "walk" in sys.argv:
        walk().write_to_png(str(OUT / "e031_cast_walk_v1.png"))
    else:
        sheet().write_to_png(str(OUT / "e031_cast_v1.png"))
