"""Episode 016 narration: Muffin (calf), Clover (her mother) and Pesto (the bacterium Ruminococcus flavefaciens).

Pauses are seconds of silence after each line. "|" marks a caption break (never spoken).
Load-bearing hedges from facts.md:
  - "on her own" + "the tough fibre": a cow does digest the sugars and protein in grass (rows 1, 2)
  - "within days": when they arrive is disputed at birth, agreed within days (rows 9, 10); "can come from" (row 12)
  - "bacteria like her": several kinds do this (row 17); the cow gets the acids, not the sugar (rows 16, 20)
  - "most of her energy" (row 20); "more than a hundred litres" (row 6); one stomach, so "a chamber" (row 7)
"""
from engine.voice import Line

SCRIPT = [
    # ---- hook
    Line("hook", "On her own, a cow can't break down | the toughest part of grass.", 0.5),
    Line("help", "Something inside her | has to help.", 1.0),

    # ---- meet Muffin
    Line("muffin", "This is Muffin. | She's Clover's calf, | and she's one day old.", 0.7),
    Line("milk", "For now, she drinks milk. | That's the easy part.", 0.8),
    Line("grass", "But grass is full of tough fibre, | and that needs some help.", 0.9),

    # ---- Pesto moves in
    Line("pesto", "This is Pesto. | She's a bacterium, | and tough fibre is her favourite food.", 0.7),
    Line("from", "Bacteria like her can come from the hay, | from the ground, | or from Clover's tongue.", 0.7),
    Line("days", "Within days of being born, | Muffin has swallowed plenty of them.", 0.7),
    Line("rumen", "They settle in a part | of her stomach | called the rumen.", 0.5),
    Line("perfect", "It's warm, it's dark, | and there's almost no air. | For Pesto, it's perfect.", 1.0),

    # ---- the first grass
    Line("first", "A few weeks later, | Muffin is eating grass.", 0.6),
    Line("cling", "Pesto clings to it, | and cuts the fibre into sugar.", 0.5),
    Line("eats", "She eats that herself.", 0.8),
    Line("acid", "But she leaves acids behind, | and those feed Muffin.", 0.6),
    Line("energy", "They'll give her most | of the energy she needs.", 0.8),
    Line("grow", "They also help the rumen grow. | One day, it can hold | more than a hundred litres.", 0.9),
    Line("billions", "With billions of microbes | in every spoonful.", 0.9),

    # ---- the end
    Line("end", "So when a cow | eats grass, she's feeding | someone else first.", 0.6),
    Line("back", "And they feed her back.", 1.4),
]

# (line_id, word or None, effect, gain, offset): every sound effect, anchored to a word that appears once in its line
SFX = [
    ("hook", "grass", "crunch", 0.05, 0.0),
    ("help", "Something", "shimmer", 0.045, 0.0),
    ("muffin", "Muffin", "sparkle", 0.08, 0.0),
    ("milk", "drinks", "slurp", 0.045, 0.0),
    ("grass", "tough", "crunch", 0.045, 0.0),
    ("grass", "help", "boing", 0.04, 0.0),
    ("pesto", "Pesto", "sparkle", 0.08, 0.0),
    ("from", "hay", "ruffle", 0.04, 0.0),
    ("from", "ground", "pop", 0.04, 0.0),
    ("from", "tongue", "slurp", 0.045, 0.0),
    ("days", "swallowed", "gulp", 0.05, 0.0),
    ("rumen", "settle", "bubbles", 0.03, 0.0),
    ("perfect", "perfect", "chime", 0.06, 0.0),
    ("first", "eating", "crunch", 0.05, 0.0),
    ("cling", "clings", "pop", 0.05, 0.0),
    ("cling", "cuts", "snap", 0.035, 0.0),
    ("eats", "eats", "gulp", 0.04, 0.0),
    ("acid", "behind", "bubbles", 0.035, 0.0),
    ("energy", "energy", "chime", 0.05, 0.0),
    ("grow", "grow", "boing", 0.04, 0.0),
    ("billions", "billions", "bubbles", 0.04, 0.0),
    ("end", "grass", "crunch", 0.045, 0.0),
    ("back", "back", "chime", 0.07, 0.0),
]
