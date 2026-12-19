"""Episode 025 narration: Coral (loggerhead sea turtle, Caretta caretta) and Orzo (a free-living roundworm, Chromadora).

Pauses are seconds of silence after each line. "|" marks a caption break (never spoken).
Load-bearing hedges from facts.md:
  - "Scientists think many of them land on her shell": the paper infers that passengers arrive while she digs (row 5)
  - "helps him hold on": tail glue is known from many sea roundworms, not tested on turtle shells (row 8)
  - "about": a share of each sample was counted and scaled up (row 12); "unlikely to hurt" / "too many ... can" (rows 16, 17)
  - "may be one reason": turtles spreading tiny animals is the researchers' suggestion (row 20)
Coral is a turtle's name here: nothing in this story is a reef, and no line says "coral" for anything else.
"""
from engine.voice import Line

SCRIPT = [
    # ---- hook
    Line("hook", "There's a city on this turtle's back. | Most of it is too small to notice.", 0.8),

    # ---- how the city fills up
    Line("coral", "This is Coral. | She's a loggerhead sea turtle, | and her jaws can crush a clam.", 0.5),
    Line("dig", "When she digs for one, | sand and tiny animals | swirl up around her.", 0.5),
    Line("land", "Scientists think many of them | land on her shell, | and stay.", 0.7),
    Line("orzo", "This is Orzo. | He's a roundworm, | less than a millimetre long.", 0.6),
    Line("glue", "Glue from the tip of his tail | helps him hold on.", 0.7),

    # ---- the neighbours
    Line("barn", "Barnacles are | the buildings here. | In the gaps between them, | the rushing water slows down.", 0.5),
    Line("shrimp", "Skeleton shrimp | hang on with hooked back legs.", 0.9),

    # ---- the count
    Line("count", "In Florida, scientists cleaned | two dozen turtle shells, | to find out how many animals | live there.", 0.5),
    Line("avg", "On average, about | thirty-four thousand.", 0.7),
    Line("record", "One turtle carried | more than a hundred | and forty-six thousand.", 0.9),
    Line("back", "A day later, | one of those turtles came back.", 0.4),
    Line("moved", "Hundreds of animals | had already moved in.", 0.9),

    # ---- good for whom
    Line("harm", "The tiny ones are unlikely | to hurt a turtle. | Too many barnacles can.", 0.7),
    Line("sea", "Orzo can't swim across a sea. | But turtles like Coral can travel | thousands of kilometres.", 0.6),
    Line("why", "It may be one reason | the same tiny animals | live on shores far apart.", 0.8),
    Line("end", "Wherever Coral goes, | the city goes too.", 1.4),
]

# (line_id, word or None, effect, gain, offset): every sound effect, anchored to a word that appears once in its line
SFX = [
    ("hook", "city", "shimmer", 0.045, 0.0),
    ("hook", "small", "sparkle", 0.06, 0.0),
    ("coral", "Coral", "sparkle", 0.08, 0.0),
    ("coral", "crush", "crunch", 0.06, 0.1),
    ("dig", "digs", "ruffle", 0.05, 0.0),
    ("dig", "swirl", "whoosh", 0.035, 0.0),
    ("land", "shell", "bubbles", 0.03, 0.0),
    ("orzo", "Orzo", "sparkle", 0.08, 0.0),
    ("glue", "Glue", "pop", 0.045, 0.0),
    ("glue", "hold", "boing", 0.035, 0.0),
    ("barn", "buildings", "pop", 0.045, 0.0),
    ("barn", "rushing", "whoosh", 0.035, 0.0),
    ("shrimp", "hooked", "click", 0.05, 0.0),
    ("count", "cleaned", "scratch", 0.035, 0.0),
    ("avg", "thirty-four", "chime", 0.05, 0.0),
    ("record", "hundred", "riser", 0.03, -0.5),
    ("record", "thousand", "chime", 0.06, 0.0),
    ("back", "back", "ruffle", 0.04, 0.0),
    ("moved", "already", "bubbles", 0.03, 0.0),
    ("harm", "barnacles", "click", 0.05, 0.0),
    ("sea", "swim", "bubbles", 0.03, 0.0),
    ("sea", "Coral", "whoosh", 0.04, 0.0),
    ("sea", "thousands", "shimmer", 0.04, 0.0),
    ("why", "reason", "pop", 0.04, 0.0),
    ("end", "city", "chime", 0.07, 0.0),
]
