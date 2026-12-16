"""Episode 013 narration: Biscuit (dog) and Nacho (a bacterium between his toes, the genus Pseudomonas).

Pauses are seconds of silence after each line. "|" marks a caption break (never spoken).
Load-bearing hedges from facts.md:
  - "some dogs" (row 1); the smell is the bacteria's work, but WHICH bacteria is unproven: said once, clearly (rows 2-4)
  - "one of her relatives" makes the corn chip molecule: one species does, five others tested did not (rows 5-7)
  - "mostly by panting", "a little, through the pads": never "only" (rows 16, 17)
  - the group's Latin name is on the end card only (owner rule)
"""
from engine.voice import Line

SCRIPT = [
    # ---- hook
    Line("hook", "Some dogs' paws | smell like corn chips.", 0.6),
    Line("tiny", "And something tiny | is probably making that smell.", 0.9),

    # ---- the paw
    Line("biscuit", "This is Biscuit. | He's just back from a long walk.", 0.6),
    Line("sweat", "Dogs cool down mostly by panting. | But they sweat a little, too, | through the pads of their paws.", 0.7),
    Line("gap", "That sweat collects between his toes, | where it's warm and damp.", 0.9),

    # ---- Nacho and the crowd
    Line("nacho", "This is Nacho. | She's a bacterium, | and this suits her perfectly.", 0.7),
    Line("from", "Bacteria like her live in soil and water. | One step in a puddle | is enough to get on board.", 0.8),
    Line("crowd", "And she has plenty of company. | A whole crowd of microbes | lives between a dog's toes.", 0.8),
    Line("eat", "Skin microbes feed on things like sweat and oil, | and what they leave behind | can smell.", 0.7),
    Line("armpit", "It's the same story | in our armpits.", 1.0),

    # ---- the suspects
    Line("proved", "Nobody has proved | which microbe makes the corn chip smell.", 0.6),
    Line("vets", "But vets have their suspects, | and Nacho is one of them.", 0.8),
    Line("molecule", "One of her close relatives | makes a molecule | that's also found in corn chips.", 1.0),

    # ---- what it means for the dog
    Line("normal", "A light corn chip smell | is completely normal.", 0.6),
    Line("vet", "But if it turns strong, | or the skin looks red and sore, | it's time to see a vet.", 0.9),
    Line("end", "As for Biscuit, | he has no complaints.", 1.4),
]

# (line_id, word or None, effect, gain, offset): every sound effect, anchored to a word that appears once in its line
SFX = [
    ("hook", "smell", "shimmer", 0.05, 0.0),
    ("hook", "corn", "crunch", 0.06, 0.1),
    ("tiny", "tiny", "pop", 0.05, 0.0),
    ("biscuit", "Biscuit", "sparkle", 0.08, 0.0),
    ("sweat", "sweat", "pop", 0.045, 0.0),
    ("sweat", "pads", "bubbles", 0.03, 0.0),
    ("gap", "collects", "slurp", 0.03, 0.0),
    ("nacho", "Nacho", "sparkle", 0.08, 0.0),
    ("nacho", "perfectly", "boing", 0.04, 0.0),
    ("from", "puddle", "splash", 0.08, 0.0),
    ("from", "board", "pop", 0.05, 0.0),
    ("crowd", "crowd", "bubbles", 0.04, 0.0),
    ("crowd", "toes", "pop", 0.045, 0.0),
    ("eat", "feed", "gulp", 0.05, 0.0),
    ("eat", "smell", "shimmer", 0.05, 0.0),
    ("armpit", "armpits", "boing", 0.05, 0.1),
    ("proved", "proved", "tick", 0.05, 0.0),
    ("vets", "suspects", "click", 0.05, 0.0),
    ("vets", "Nacho", "boing", 0.05, 0.0),
    ("molecule", "molecule", "chime", 0.05, 0.0),
    ("molecule", "chips", "crunch", 0.05, 0.0),
    ("normal", "normal", "chime", 0.05, 0.0),
    ("vet", "red", "blip", 0.045, 0.0),
    ("vet", "vet", "chime", 0.04, 0.0),
    ("end", "complaints", "sparkle", 0.05, 0.0),
]
