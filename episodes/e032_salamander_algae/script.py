"""Episode 032 narration: Pretzel (spotted salamander) and Matcha (green alga). Script cleared by the coordinator 2026-12-19 (owner's waiver for the night run).

Pauses are seconds of silence after each line. "|" marks a caption break (never spoken).
Hedges: "helps keep" (row 3); "tend to be" (row 8); "is known to" (row 12); "seem stressed" + "still a mystery"
(row 13); "most of" (row 14). Algae are never called plants, the eggs never "shine" or make light, and the algae
are never said to feed her (sugar is disputed, see facts.md).
"""
from engine.voice import Line

SCRIPT = [
    Line("hook", "When these eggs turn | green, it's good news | for the babies inside.", 0.8),
    Line("pretzel", "This is Pretzel. | She's a spotted salamander, | still just a dot in an egg.", 0.6),
    Line("jelly", "Around her, thick jelly | helps keep hungry tadpoles out.", 0.6),
    Line("problem", "But oxygen is slow to get in, | and Pretzel is right | in the middle.", 0.9),
    Line("matcha", "This is Matcha. | She's a green alga, | a tiny cell that lives | on sunlight.", 0.6),
    Line("swim", "She swims in through the jelly | and divides, again and again, | until the whole egg is green.", 0.7),
    Line("light", "When the sun comes out, | the algae fill the egg | with oxygen.", 0.7),
    Line("waste", "And Pretzel's waste | helps them grow.", 0.6),
    Line("without", "Without them, | fewer babies hatch, | and they tend to be smaller.", 0.9),
    Line("outside", "For over a hundred years, | scientists thought the algae | stayed outside the baby.", 0.6),
    Line("inside", "Then they looked closer, | and found some living | inside the baby's own cells.", 1.2),
    Line("rare", "No other animal with | a backbone is known | to live like this.", 0.8),
    Line("mystery", "The algae in there | seem stressed, | so this part is still a mystery.", 0.8),
    Line("hatch", "When Pretzel hatches, | most of the algae drift | off into the pond.", 0.7),
    Line("adult", "By autumn, she leaves | the water and gets | her yellow spots.", 0.7),
    Line("end", "And one rainy spring night, | she walks back to the pond | to lay eggs of her own.", 0.6),
    Line("loop", "Soon, they turn green too.", 1.0),
]

# (line_id, word or None, effect, gain, offset): every sound effect, anchored to a word that appears once in its line
SFX = [
    ("hook", "eggs", "bubbles", 0.05, -0.3),
    ("hook", "green", "shimmer", 0.07, 0.0),
    ("pretzel", "Pretzel", "sparkle", 0.08, 0.0),
    ("pretzel", "dot", "pop", 0.05, 0.0),
    ("jelly", "tadpoles", "boing", 0.05, 0.1),
    ("problem", "slow", "hum", 0.02, 0.0),
    ("matcha", "Matcha", "sparkle", 0.08, 0.0),
    ("matcha", "sunlight", "chime", 0.05, 0.0),
    ("swim", "swims", "bubbles", 0.04, 0.0),
    ("swim", "divides", "pop", 0.05, 0.0),
    ("swim", "whole", "bubbles", 0.04, 0.0),
    ("swim", "green", "shimmer", 0.06, 0.0),
    ("light", "sun", "chime", 0.05, 0.0),
    ("light", "fill", "bubbles", 0.05, 0.0),
    ("waste", "grow", "pop", 0.05, 0.0),
    ("without", "fewer", "blip", 0.04, 0.0),
    ("outside", "hundred", "tick", 0.04, 0.0),
    ("inside", "found", "blip", 0.05, 0.0),
    ("inside", "cells", "shimmer", 0.07, 0.0),
    ("rare", "backbone", "chime", 0.04, 0.0),
    ("mystery", "stressed", "hum", 0.02, 0.0),
    ("hatch", "hatches", "pop", 0.06, 0.0),
    ("hatch", "drift", "bubbles", 0.05, 0.0),
    ("adult", "spots", "sparkle", 0.06, 0.0),
    ("end", "rainy", "wind", 0.03, -0.2),
    ("end", "walks", "footsteps", 0.04, 0.0),
    ("end", "eggs", "pop", 0.04, 0.0),
    ("loop", "green", "shimmer", 0.07, 0.0),
]
