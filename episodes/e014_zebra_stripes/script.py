"""Episode 014 narration: Ziggy (plains zebra foal) and Mustard (horsefly, Tabanus bromius).

Pauses are seconds of silence after each line. "|" marks a caption break (never spoken).
Load-bearing hedges from facts.md:
  - "very hard to land on", never "impossible": some flies do land (row 4)
  - "Stripes don't hide Ziggy": flies came just as close to zebras as to horses (row 3)
  - "flies like her / on a farm in Britain": European horseflies, captive zebras, not filmed in Africa (row 1)
  - "Hardly any landed on the stripes": the team's own wording (row 6); bare heads, no difference: on-screen label only (row 7)
  - "can kill animals like Ziggy": some diseases, some flies (row 8)
  - "the best explanation so far" and "still a mystery" (rows 9, 10)
"""
from engine.voice import Line

SCRIPT = [
    # ---- hook
    Line("hook", "For a hungry fly, | a zebra is very hard | to land on.", 0.7),

    # ---- who
    Line("ziggy", "This is Ziggy. | He's a zebra foal, | and his stripes are still brown.", 0.6),
    Line("mustard", "This is Mustard. | She's a horsefly, | and she needs blood | to make her eggs.", 1.2),

    # ---- what happens
    Line("hide", "Stripes don't hide Ziggy from her. | She flies straight in.", 0.5),
    Line("slow", "But up close, | she doesn't slow down | in time.", 0.5),
    Line("bump", "She bumps into him, | and flies off again.", 0.8),
    Line("horse", "The horse next door | has no stripes. | She lands there easily.", 0.8),

    # ---- how we know
    Line("farm", "Scientists filmed flies like her | on a farm in Britain.", 0.5),
    Line("ten", "Out of ten flies near a horse, | about three landed. | On a zebra, | just one did.", 1.1),
    Line("differ", "But horses and zebras | differ in more than stripes.", 0.5),
    Line("coats", "So the team dressed horses | in black, white | or striped coats.", 0.5),
    Line("result", "Plenty of flies landed | on the plain ones. | Hardly any landed | on the stripes.", 1.9),

    # ---- why it matters
    Line("africa", "In Africa, | some biting flies | carry diseases that can kill | animals like Ziggy.", 0.6),
    Line("best", "So keeping flies off | is the best explanation so far | for why zebras have stripes.", 0.6),
    Line("how", "How the stripes spoil a landing | is still a mystery.", 0.7),

    # ---- the end
    Line("tail", "And for the few flies | that do make it, | there's always the tail.", 1.0),
]

# (line_id, word or None, effect, gain, offset): every sound effect, anchored to a word that appears once in its line
SFX = [
    ("hook", "hungry", "bumble", 0.06, -0.2),
    ("hook", "land", "boing", 0.05, 0.1),
    ("ziggy", "Ziggy", "sparkle", 0.08, 0.0),
    ("ziggy", "brown", "ruffle", 0.04, 0.0),
    ("mustard", "Mustard", "sparkle", 0.08, 0.0),
    ("mustard", "blood", "pop", 0.045, 0.0),
    ("mustard", "eggs", "pop", 0.05, 0.0),
    ("hide", "flies", "bumble", 0.06, 0.0),
    ("slow", "slow", "whoosh", 0.05, 0.0),
    ("bump", "bumps", "boing", 0.07, 0.0),
    ("bump", "flies", "bumble", 0.05, 0.0),
    ("horse", "lands", "pop", 0.05, 0.2),
    ("farm", "filmed", "click", 0.05, 0.0),
    ("ten", "three", "pop", 0.05, 0.0),
    ("ten", "just", "pop", 0.05, 0.0),
    ("differ", "more", "shimmer", 0.04, 0.0),
    ("coats", "black", "ruffle", 0.05, 0.0),
    ("coats", "white", "ruffle", 0.05, 0.0),
    ("coats", "striped", "ruffle", 0.05, 0.0),
    ("result", "Plenty", "bumble", 0.04, 0.0),
    ("result", "Hardly", "boing", 0.05, 0.0),
    ("africa", "Africa", "wind", 0.04, 0.0),
    ("best", "best", "chime", 0.06, 0.0),
    ("how", "mystery", "shimmer", 0.045, 0.0),
    ("tail", "tail", "whoosh", 0.07, 0.0),
    ("tail", "tail", "chime", 0.06, 0.5),
]
