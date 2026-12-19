"""Episode 023 narration: Caramel (horse) and Churro (common horse bot fly, Gasterophilus intestinalis).

Pauses are seconds of silence after each line. "|" marks a caption break (never spoken).
What each line adds is listed in facts.md ("What each line tells the viewer"). Load-bearing hedges from facts.md:
  - "a week or so" (row 5); "for about a month" in "his tongue and gums" (row 8)
  - "makes no acid", never "there is no acid there": acid from below can splash up (row 10)
  - "through the winter" (row 11); "most horses show no sign" + "large numbers" (rows 14, 15)
  - nothing about how long the fly lives (row 17) and never "never eats" (row 18): sources disagree
  - no dosing or timing advice about treatment (row 19)
"""
from engine.voice import Line

SCRIPT = [
    # ---- hook: the leg, close
    Line("hook", "Every yellow dot on this leg | is waiting to be licked.", 0.8),

    # ---- how the dots got there
    Line("caramel", "This is Caramel. | He's a horse, | and a fly has picked out his front legs.", 0.6),
    Line("glue", "She glues each egg | near the tip of a single hair.", 1.1),
    Line("churro", "This is Churro. | She's a horse bot fly, | and she's still inside her egg.", 0.7),

    # ---- the problem, and the lick
    Line("ready", "After a week or so, | she's ready to hatch. | But the egg stays shut.", 0.7),
    Line("need", "It needs warmth, moisture, | and a good rub.", 0.5),
    Line("itch", "And Caramel has an itchy leg.", 0.5),
    Line("lick", "", 1.5, sfx="slurp"),
    Line("inside", "One lick opens the egg, | and carries Churro inside.", 0.9),

    # ---- inside the horse
    Line("month", "For about a month, she burrows | in his tongue and gums. | Then he swallows her.", 0.7),
    Line("acid", "The first part | of a horse's stomach | makes no acid.", 0.7),
    Line("grip", "That's where she holds on, | with two hooks | and rows of spines.", 0.7),
    Line("winter", "She stays through the winter, | and grows from a speck | to the size of a bean.", 1.1),
    Line("sign", "Most horses show no sign of it, | though large numbers | can hurt the stomach.", 0.9),

    # ---- out, and round again
    Line("spring", "In spring, she lets go, | and leaves in his droppings.", 0.9),
    Line("soil", "In the soil underneath, | she turns into a fly, | and goes looking | for a horse's leg.", 1.3),
    Line("owners", "Many owners scrape | the eggs off, | and a vet can treat | what's already inside.", 0.8),
    Line("end", "Any dot they miss | just waits for an itch.", 1.4),
]

# (line_id, word or None, effect, gain, offset): every sound effect, anchored to a word that appears once in its line
SFX = [
    ("hook", "dot", "sparkle", 0.05, 0.0),
    ("hook", "licked", "shimmer", 0.045, 0.0),
    ("caramel", "Caramel", "sparkle", 0.08, 0.0),
    ("caramel", "fly", "bumble", 0.06, -0.2),
    ("glue", "glues", "pop", 0.05, 0.0),
    ("glue", "tip", "pop", 0.045, 0.0),
    ("churro", "Churro", "sparkle", 0.08, 0.0),
    ("ready", "ready", "boing", 0.04, 0.0),
    ("ready", "shut", "click", 0.05, 0.0),
    ("need", "warmth", "shimmer", 0.04, 0.0),
    ("need", "moisture", "bubbles", 0.035, 0.0),
    ("need", "rub", "ruffle", 0.04, 0.0),
    ("itch", "itchy", "ruffle", 0.04, 0.0),
    ("inside", "opens", "snap", 0.045, 0.0),
    ("inside", "carries", "whoosh", 0.05, 0.0),
    ("month", "burrows", "ruffle", 0.035, 0.0),
    ("month", "swallows", "gulp", 0.07, 0.1),
    ("acid", "acid", "bubbles", 0.03, 0.0),
    ("grip", "hooks", "click", 0.05, 0.0),
    ("winter", "winter", "wind", 0.08, -0.4),
    ("winter", "bean", "boing", 0.04, 0.0),
    ("sign", "large", "pop", 0.045, 0.0),
    ("spring", "lets", "pop", 0.05, 0.0),
    ("soil", "turns", "shimmer", 0.045, 0.0),
    ("soil", "fly", "bumble", 0.06, 0.0),
    ("soil", "leg", "shimmer", 0.04, 0.0),
    ("owners", "scrape", "ruffle", 0.05, 0.0),
    ("end", "dot", "chime", 0.06, 0.0),
]
