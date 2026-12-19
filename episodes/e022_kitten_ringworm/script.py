"""Episode 022 narration: Peaches (kitten) and Lime (the fungus Microsporum canis).

Pauses are seconds of silence after each line. "|" marks a caption break (never spoken).
Load-bearing hedges from facts.md:
  - "or even from an old blanket": direct contact is the main route, objects less often (rows 8, 9)
  - "a year or more", "in a dry home" (row 7); "more often", not "only" (row 10)
  - "some of her hairs", "not every case lights up", "up close, too": the lamp is a first check (rows 14-16)
  - "something Lime leaves in the hair": sources disagree on the exact substance (row 17)
  - "most healthy cats", "in the end": sources say 1-3 months up to a year (row 19)
  - "helps protect": treatment cuts the spread, it doesn't rule it out (row 20)
"""
from engine.voice import Line

SCRIPT = [
    # ---- hook
    Line("hook", "Ringworm isn't a worm.", 0.5),
    Line("fungus", "It's a fungus | that lives on skin and hair.", 0.7),

    # ---- meet them
    Line("peaches", "This is Peaches. | She's ten weeks old, | and she has a round bald patch.", 0.6),
    Line("lime", "This is Lime. | It's the fungus that did it, | and its body is all thin threads.", 0.6),

    # ---- what it does to a hair
    Line("eat", "The threads grow into her hairs, | and feed on them, | until the hairs snap.", 0.9),
    Line("spores", "Around each hair, | Lime builds a coat of tiny spores. | Each one can start a new fungus.", 0.6),

    # ---- how it gets about
    Line("last", "Loose hairs carry them around, | and in a dry home, | they can last a year or more.", 0.6),
    Line("from", "Kittens catch it more often | than grown cats do, | from another cat, | or even from an old blanket.", 0.8),

    # ---- the ring, and the name
    Line("ring", "People can catch it too. | On our skin, | it spreads outwards | while the middle heals, | and that leaves a ring.", 0.8),
    Line("name", "The worm in the name | is just a very old mistake.", 0.8),

    # ---- the lamp
    Line("lamp", "At the vet, the lights go off, | and a special lamp comes on.", 0.5),
    Line("glow", "Some of her hairs | shine apple green.", 1.0),
    Line("why", "That glow is something | Lime leaves inside the hair.", 0.5, take=1),
    Line("test", "Not every case lights up, | so the vet checks some hairs | up close, too.", 0.7),

    # ---- the way out
    Line("treat", "Most healthy cats | get over it in the end, | but treatment makes it quicker, | and helps protect | everyone at home.", 0.8),
    Line("end", "Three months later, | the bald patch | is soft fur again.", 1.4),
]

# (line_id, word or None, effect, gain, offset): every sound effect, anchored to a word that appears once in its line
SFX = [
    ("hook", "worm", "pop", 0.05, 0.0),
    ("fungus", "fungus", "shimmer", 0.045, 0.0),
    ("fungus", "hair", "scratch", 0.035, 0.0),
    ("peaches", "Peaches", "sparkle", 0.08, 0.0),
    ("lime", "Lime", "sparkle", 0.08, 0.0),
    ("lime", "threads", "ruffle", 0.035, 0.0),
    ("eat", "grow", "shimmer", 0.04, 0.0),
    ("eat", "feed", "crunch", 0.035, 0.0),
    ("eat", "snap", "snap", 0.05, 0.0),
    ("spores", "spores", "bubbles", 0.03, 0.0),
    ("last", "carry", "whoosh", 0.035, 0.0),
    ("last", "year", "chime", 0.045, 0.0),
    ("from", "cat", "pop", 0.04, 0.0),
    ("from", "blanket", "ruffle", 0.04, 0.0),
    ("from", "Kittens", "boing", 0.04, 0.0),
    ("ring", "People", "pop", 0.04, 0.0),
    ("ring", "outwards", "shimmer", 0.04, 0.0),
    ("ring", "leaves", "chime", 0.05, 0.0),
    ("name", "worm", "boing", 0.045, 0.0),
    ("lamp", "off", "click", 0.06, 0.0),
    ("lamp", "lamp", "click", 0.06, 0.0),
    ("glow", "shine", "shimmer", 0.06, 0.0),
    ("why", "inside", "pop", 0.035, 0.0),
    ("test", "so", "click", 0.05, -0.36),
    ("test", "checks", "pop", 0.04, 0.0),
    ("treat", "quicker", "sparkle", 0.05, 0.0),
    ("treat", "treatment", "bubbles", 0.03, 0.0),
    ("end", "soft", "chime", 0.06, 0.0),
    ("end", "again", "boing", 0.04, 1.2),
]
