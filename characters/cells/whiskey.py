"""Model-sheet cells for Whiskey (paste into characters/model_sheet.py: from characters import whiskey (ziggy is there already
or import it too); add CELLS_WHISKEY's entry to CELLS)."""
import math

from characters import whiskey, ziggy


def cell_whiskey(c, st, t):
    whiskey.draw(c, st, 255, 470, 0.49, look=(0.4, 0.1), tail=t, ear=0.3, breathe=math.sin(t * 2))


def cell_whiskey_face(c, st, t):
    whiskey.draw_head(c, st, 230, 320, 1.75, look=(0.3, 0.0), ear=0.3, blink=0.0)


def cell_whiskey_face34(c, st, t):
    whiskey.draw_head(c, st, 250, 330, 1.75, turn=0.5, look=(0.2, 0.1), ear=0.3)


def cell_whiskey_crouch_head(c, st, t):
    hx, hy = whiskey.head_world(0, 0, 1.0, crouch=1.0)
    whiskey.draw(c, st, 330 - hx, 330 - hy, 1.0, crouch=1.0, ear=0.8, look=(0.6, 0.0), tail=t)


def cell_whiskey_walk(c, st, t):
    for i, w in enumerate((0, 117, 235, 352)):
        whiskey.draw(c, st, 140 + (i % 2) * 290, 300 + (i // 2) * 230, 0.25, walk=w + t * 40, tail=t + i, detail=0.5)


def cell_whiskey_crouch(c, st, t):
    whiskey.draw(c, st, 250, 460, 0.49, crouch=1.0, ear=0.8, look=(0.6, 0.0), tail=t, flick=0.6)


def cell_whiskey_stalk(c, st, t):
    for i, w in enumerate((0, 160)):
        whiskey.draw(c, st, 235, 300 + i * 230, 0.43, crouch=1.0, walk=w, ear=0.8, look=(0.6, 0.0), tail=t + i, detail=0.6)


def cell_whiskey_run(c, st, t):
    whiskey.draw(c, st, 300, 430, 0.42, run=0.0, ear=0.1, look=(0.5, 0.0), tail=t)


def cell_whiskey_gallop(c, st, t):
    for i, p in enumerate((0.0, 0.2, 0.58, 0.8)):
        whiskey.draw(c, st, 160 + (i % 2) * 290, 300 + (i // 2) * 240, 0.205, run=p, tail=t, detail=0.5)


def cell_whiskey_rest(c, st, t):
    whiskey.draw(c, st, 290, 330, 0.36, sit=1.0, tail=t, flick=0.4)
    whiskey.draw(c, st, 300, 540, 0.40, lie=1.0, yawn=1.0, tail=t, flick=0.8)


def cell_whiskey_pride(c, st, t):
    whiskey.draw(c, st, 140, 330, 0.25, coat="sand", seed=1, size=0.97, walk=60, tail=t + 1, detail=0.6)
    whiskey.draw(c, st, 420, 330, 0.25, coat="honey", seed=2, size=1.03, walk=200, tail=t + 2, detail=0.6)
    whiskey.draw(c, st, 270, 540, 0.32, tail=t, walk=320, detail=0.7)


def cell_whiskey_size(c, st, t):
    s = 0.23
    ziggy.draw_mother(c, st, 95, 520, s * ziggy.MOTHER_K, tail=t)
    ziggy.draw(c, st, 228, 520, s, tail=t + 1)
    whiskey.draw(c, st, 390, 520, s * whiskey.ZIGGY_K, tail=t, detail=0.6)


CELLS_WHISKEY = {
    "whiskey": [("Whiskey", cell_whiskey), ("Her face, from the side", cell_whiskey_face),
                ("Head and neck in the crouch", cell_whiskey_crouch_head), ("Walking (a cat's walk)", cell_whiskey_walk), ("The ambush crouch", cell_whiskey_crouch),
                ("Stalking, low", cell_whiskey_stalk), ("Charging", cell_whiskey_run), ("Gallop: out, landing, gathered, push", cell_whiskey_gallop),
                ("Sitting · lying, yawning", cell_whiskey_rest), ("The pride (unnamed)", cell_whiskey_pride),
                ("Size: the mare, Ziggy, Whiskey", cell_whiskey_size)],
}
