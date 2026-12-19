"""Episode 018 narration: Potato (southern elephant seal pup) and Bubbles (seal louse, Lepidophthirus macrorhini).

Pauses are seconds of silence after each line. "|" marks a caption break (never spoken).
Load-bearing hedges from facts.md:
  - nobody has filmed lice at depth: the pressure test was in a lab chamber (rows 14-16)
  - "grown elephant seals": a pup's first trips are much shallower (rows 11, 12)
  - "the lice on his flippers" at the end, not Bubbles: nobody has followed one louse for months (row 18)
  - oxygen through the skin is Murray & Nicholls 1965, in cold water; how lice stand the PRESSURE is open (rows 10, 17)
"""
from engine.voice import Line

SCRIPT = [
    # ---- hook
    Line("hook", "This insect goes deep-sea diving.", 0.7),
    Line("ride", "She travels on the back flipper | of an elephant seal.", 0.8),

    # ---- the beach
    Line("beach", "It starts on a beach | in the far south.", 0.5),
    Line("potato", "This is Potato. | He's a pup, | born this morning.", 0.6),
    Line("bubbles", "This is Bubbles. | She's a seal louse, | and she lives on | Potato's mother.", 0.6),
    Line("eggs", "Her eggs can't hatch in water, | so she has to lay them on land.", 0.6),
    Line("stay", "His mother leaves | in three weeks, | but Potato will stay | for about two months.", 0.5),
    Line("cross", "So Bubbles crawls across.", 0.8),
    Line("dig", "She digs into the top layer | of his skin, | drinks a little blood, | and lays several eggs a day.", 0.8),
    Line("milk", "Potato triples | his weight on milk, | loses his black baby coat, | and learns to swim.", 0.9),

    # ---- the sea
    Line("sea", "Then he leaves the beach | for about six months at sea.", 0.5),
    Line("cling", "Bubbles goes too, | holding on with her claws.", 0.8),
    Line("slow", "The water is cold, | so she slows right down, | and seems to breathe | through her skin.", 0.8),
    Line("deep", "Grown elephant seals | have dived more than | two kilometres down.", 0.5),
    Line("press", "Down there, the water squeezes | about two hundred times | harder than air.", 0.8),

    # ---- the test
    Line("lab", "Scientists put seventy-five of these lice | under pressure, | some at that same squeeze.", 0.5),
    Line("lived", "Sixty-nine survived.", 1.45),
    Line("how", "Exactly how they do it | is still not known.", 0.8),

    # ---- home
    Line("end", "And once Potato is back on land, | the lice on his flippers | can lay eggs again.", 1.2),
]

# (line_id, word or None, effect, gain, offset): every sound effect, anchored to a word that appears once in its line
SFX = [
    ("hook", "diving", "bubbles", 0.07, 0.0),
    ("ride", "flipper", "whoosh", 0.05, -0.1),
    ("beach", "beach", "wind", 0.09, -0.6),
    ("potato", "Potato", "sparkle", 0.08, 0.0),
    ("bubbles", "Bubbles", "sparkle", 0.08, 0.0),
    ("eggs", "water", "pop", 0.04, 0.0),
    ("eggs", "lay", "pop", 0.05, 0.0),
    ("stay", "leaves", "splash", 0.035, 0.55),
    ("cross", "crawls", "ruffle", 0.04, 0.0),
    ("dig", "digs", "scratch", 0.035, 0.0),
    ("dig", "drinks", "slurp", 0.04, 0.0),
    ("dig", "eggs", "pop", 0.05, 0.0),
    ("milk", "triples", "boing", 0.05, 0.0),
    ("milk", "loses", "ruffle", 0.05, 0.0),
    ("milk", "swim", "bubbles", 0.05, 0.0),
    ("sea", "leaves", "splash", 0.06, 1.42),
    ("cling", "holding", "snap", 0.035, 0.0),
    ("slow", "slows", "hum", 0.02, 0.0),
    ("slow", "skin", "bubbles", 0.04, 0.0),
    ("deep", "dived", "whoosh", 0.05, 0.0),
    ("press", "squeezes", "hum", 0.02, 0.0),
    ("lab", "seventy-five", "pop", 0.04, 0.0),
    ("lab", "pressure", "click", 0.04, 0.0),
    ("lived", "survived", "chime", 0.06, 0.0),
    ("how", "known", "shimmer", 0.045, 0.0),
    ("end", "land", "wind", 0.07, -0.4),
    ("end", "eggs", "chime", 0.05, 0.0),
]
