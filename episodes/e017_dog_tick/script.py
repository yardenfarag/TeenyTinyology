"""Episode 017 narration: Lentil (a young castor bean tick, Ixodes ricinus) and Biscuit (dog).

Pauses are seconds of silence after each line. "|" marks a caption break (never spoken).
Load-bearing hedges from facts.md:
  - "may help" / "may be enough": the pull is shown in the lab with charged rabbit fur, not on walking dogs (rows 2, 9-11)
  - "can build up static": animals do charge up when they rub against grass (row 8)
  - "isn't known yet": no outdoor measurement found (row 10)
  - "for days": about 5 to 7, or "a few days", depending on the source (row 13); "some ticks carry diseases" (row 15)
"""
from engine.voice import Line

SCRIPT = [
    # ---- hook
    Line("hook", "Ticks can't jump, | and they can't fly.", 0.45),
    Line("static", "But static electricity | may help one reach your dog.", 0.7),

    # ---- Lentil waits
    Line("lentil", "This is Lentil. | She's a young tick, | the size of a poppy seed.", 0.5),
    Line("meal", "To grow up, she needs | a big meal of blood.", 0.55),
    Line("climb", "So she climbs the grass, | holds out her front legs, | and waits to grab | a passing animal.", 0.6),
    Line("sense", "Sensors on those legs pick up | breath, warmth and smell.", 0.6),

    # ---- Biscuit comes by
    Line("biscuit", "This is Biscuit. | He's a dog, | and he loves long grass.", 0.6),
    Line("charge", "Rubbing past it can charge | his fur with static, | like a balloon rubbed on hair.", 0.6),
    Line("lab", "In a lab, charged rabbit fur | pulled young ticks | through the air.", 0.7),
    Line("wild", "How often that happens | outdoors isn't known yet.", 0.5),
    Line("reach", "But if Lentil | can't quite reach Biscuit, | a small pull may be enough.", 1.5),

    # ---- on board
    Line("ear", "She crawls up to his ear, | and starts to feed.", 0.7),
    Line("days", "If nobody finds her, she'll drink | for days, then drop off | and become an adult.", 0.7),

    # ---- after the walk
    Line("check", "So after a walk, check the ears, | under the collar, | and between the toes.", 0.6),
    Line("disease", "Some ticks carry diseases, | so remove one right away.", 0.5),
    Line("remove", "Use fine tweezers or a tick tool, | close to the skin, | and don't squeeze.", 0.7),
    Line("end", "It takes a few minutes. | Biscuit thinks it's a massage.", 1.4),
]

# (line_id, word or None, effect, gain, offset): every sound effect, anchored to a word that appears once in its line
SFX = [
    ("hook", "jump", "boing", 0.04, 0.0),
    ("hook", "fly", "pop", 0.04, 0.0),
    ("static", "static", "shimmer", 0.05, 0.0),
    ("lentil", "Lentil", "sparkle", 0.08, 0.0),
    ("meal", "grow", "pop", 0.04, 0.0),
    ("climb", "climbs", "footsteps", 0.03, 0.0),
    ("climb", "holds", "blip", 0.035, 0.0),
    ("sense", "breath", "wind", 0.03, 0.0),
    ("sense", "warmth", "shimmer", 0.035, 0.0),
    ("biscuit", "Biscuit", "sparkle", 0.08, 0.0),
    ("biscuit", "long", "ruffle", 0.045, 0.0),
    ("charge", "Rubbing", "ruffle", 0.045, 0.0),
    ("charge", "static", "shimmer", 0.045, 0.0),
    ("charge", "balloon", "pop", 0.05, 0.0),
    ("lab", "pulled", "whoosh", 0.05, 0.0),
    ("wild", "outdoors", "birdsong", 0.035, 0.0),
    ("reach", "enough", "riser", 0.03, 0.15),
    ("reach", "enough", "whoosh", 0.07, 1.0),
    ("reach", "enough", "pop", 0.07, 1.45),
    ("ear", "crawls", "footsteps", 0.025, 0.0),
    ("ear", "feed", "slurp", 0.035, 0.0),
    ("days", "drink", "slurp", 0.03, 0.0),
    ("days", "drop", "pop", 0.05, 0.0),
    ("days", "adult", "chime", 0.05, 0.0),
    ("check", "ears", "ruffle", 0.04, 0.0),
    ("check", "collar", "click", 0.04, 0.0),
    ("check", "toes", "pop", 0.04, 0.0),
    ("remove", "squeeze", "pop", 0.05, 0.25),
    ("end", "massage", "chime", 0.07, 0.0),
]
