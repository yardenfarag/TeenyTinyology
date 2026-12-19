"""Episode 031 narration: Barley (grey wolf) and Cashew (Toxoplasma gondii, from e008).

Pauses are seconds of silence after each line. "|" marks a caption break (never spoken).
Load-bearing hedges (facts.md): "may have helped" in the hook; "usually" (rows 1, 2); "mostly" (row 5); the lines
result / bolder / honest / link stay together and in this order; "if" and "may" at the close (row 18). Never "46 times".
"""
from engine.voice import Line

from . import sounds  # noqa: F401  (adds this episode's howls to the sound library)

SCRIPT = [
    # ---- hook: Barley in front of his pack
    Line("hook", "Something too small to see | may have helped this wolf | become a leader.", 0.8),

    # ---- how wolves come to lead
    Line("barley", "This is Barley. | He's a grey wolf, | and he wasn't born in charge.", 0.6),
    Line("family", "A wolf pack | is usually a family, | and the parents lead.", 0.6),
    Line("leave", "So to lead, | a young male | usually has to leave home.", 0.5),
    Line("risk", "That's risky. | Wolves who leave | are less likely to survive.", 0.8),

    # ---- Cashew, and where wolves get her
    Line("cashew", "This is Cashew. | She's a parasite, | just a single cell.", 0.5),
    Line("cats", "She can only have babies | inside a cat. | In Yellowstone, | that's mostly the cougar.", 0.6),
    Line("share", "Wolves who live near cougars | are more than twice as likely | to carry her.", 0.6),
    Line("inside", "Now she's in Barley's brain, | and she can stay for life.", 0.8),

    # ---- the turn
    Line("mice", "In mice, | she can take away fear.", 0.5),
    Line("gone", "One evening, | Barley walked away | from his family.", 0.7),

    # ---- the study, and what it does not show
    Line("study", "Scientists tested the blood | of more than two hundred | wolves there.", 0.5),
    Line("result", "The ones with the parasite | were more likely | to leave home, | and to become leaders.", 1.0),
    Line("bolder", "They think it may | make wolves bolder.", 0.5),
    Line("honest", "But it's only one study, | and most leaders they tested | didn't carry it.", 0.4),
    Line("link", "So it's a link, | not proof.", 0.6),

    # ---- Barley's own pack
    Line("howl", "", 3.3, sfx="howl_pair"),
    Line("mate", "Out there, | Barley met a female. | Now he leads | a family of his own.", 0.6),
    Line("loop", "If he leads them near cougars, | they may catch the parasite too.", 0.7),
    Line("end", "So a creature | made of one cell | may change the path | of a whole wolf pack.", 1.0),
]

# (line_id, word or None, effect, gain, offset): every sound effect, anchored to a word that appears once in its line
SFX = [
    ("hook", "Something", "howl", 0.05, -0.9),
    ("hook", "leader", "sparkle", 0.06, 0.0),
    ("barley", "Barley", "sparkle", 0.08, 0.0),
    ("barley", "charge", "boing", 0.04, 0.0),
    ("family", "family", "pop", 0.05, 0.0),
    ("family", "parents", "footsteps", 0.05, 0.0),
    ("leave", "home", "wind", 0.05, -0.2),
    ("risk", "survive", "wind", 0.05, 0.0),
    ("cashew", "Cashew", "sparkle", 0.08, 0.0),
    ("cashew", "single", "pop", 0.05, 0.0),
    ("cats", "babies", "pop", 0.05, 0.0),
    ("cats", "cougar", "footsteps", 0.04, 0.0),
    ("share", "twice", "blip", 0.05, 0.0),
    ("inside", "brain", "blip", 0.05, 0.0),
    ("inside", "life", "shimmer", 0.05, 0.0),
    ("mice", "fear", "shimmer", 0.05, 0.0),
    ("gone", "walked", "footsteps", 0.05, 0.0),
    ("gone", "family", "wind", 0.04, 0.0),
    ("study", "blood", "pop", 0.05, 0.0),
    ("study", "two", "tick", 0.05, 0.0),
    ("result", "leave", "whoosh", 0.05, 0.0),
    ("result", "leaders", "chime", 0.05, 0.0),
    ("bolder", "bolder", "boing", 0.05, 0.0),
    ("honest", "carry", "blip", 0.05, 0.0),
    ("link", "link", "click", 0.05, 0.0),
    ("mate", "female", "sparkle", 0.06, 0.0),
    ("mate", "leads", "footsteps", 0.05, 0.0),
    ("mate", "family", "pop", 0.05, 0.0),
    ("loop", "near", "ruffle", 0.04, 0.0),
    ("loop", "catch", "shimmer", 0.05, 0.0),
    ("end", "cell", "pop", 0.05, 0.0),
    ("end", "pack", "chime", 0.06, 0.0),
]
