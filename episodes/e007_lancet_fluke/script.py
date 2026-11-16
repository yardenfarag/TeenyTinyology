"""Episode 007 narration — Peanut & Willow (a lancet liver fluke steers an ant up a grass blade: snail → ant → cow).

Pauses are seconds of silence after each line. "|" marks a caption break (never spoken).
Every claim is checked in facts.md; the hedges there are load-bearing:
  - temperature, not the clock: "as the evening cools", "when the morning warms" (never "every night at…")
  - the head fluke doing the steering: "scientists think"
  - Willow's fate: "probably won't make it" (presumed not infective; altruism is a hypothesis)
  - why let go in the heat: "scientists think"
  - "a cow", never "only cows"; no "zombie", no "mind control"
Scientific names go on the END CARD only.
"""
from engine.voice import Line

SCRIPT = [
    # ---- hook
    Line("hook", "As the evening cools, | this ant climbs to the top | of a blade of grass...", 0.4),
    Line("bite", "and bites down.", 0.9),
    Line("wait", "She isn't hunting. | She's waiting.", 1.0),

    # ---- meet Peanut
    Line("peanut", "This is Peanut. | She's a wood ant.", 0.5),
    Line("day", "By day, she's a busy worker, | always on the go.", 0.8),

    # ---- the turn: someone else
    Line("turn", "But Peanut isn't alone.", 0.8),
    Line("sesame", "This is Willow. | She's a lancet liver fluke, | a tiny flatworm.", 0.5),
    Line("where", "And she's sitting right beside | Peanut's brain.", 1.0),

    # ---- how she got there
    Line("snail", "Willow and her sisters came from a snail, | packed in a little ball of slime.", 0.5),
    Line("ate", "Peanut found one... | and ate it.", 0.8),
    Line("split", "Most of her sisters settled | in Peanut's belly.", 0.4),
    Line("head", "But Willow made her way | up to her head.", 0.9),

    # ---- the steering
    Line("steer", "Scientists think | it's Willow who does the steering.", 0.6),
    Line("climb", "When the air cools, | Peanut leaves the others | and climbs...", 0.3),
    Line("clamp", "and clamps on with her jaws.", 0.5),
    Line("lock", "In the cold, | her jaws lock tight. | She can't let go.", 1.0),

    # ---- morning
    Line("warm", "When the morning warms up, | her jaws relax.", 0.4),
    Line("back", "Peanut climbs down... | and goes back to work.", 0.5),
    Line("again", "Until the evening cools again.", 0.9),

    # ---- the cow
    Line("why", "So why the grass?", 0.5),
    Line("cow", "Because cows eat grass.", 0.4),
    Line("munch", "", 1.0, sfx="crunch"),
    Line("eaten", "And sometimes, | a little ant comes with it.", 1.0),

    # ---- Willow's fate, the sisters' journey
    Line("fate", "Willow probably won't make it.", 0.6),
    Line("sisters", "But her sisters will. | They grow up in the cow's liver.", 0.6),
    Line("cycle", "Their eggs leave with the cow's droppings... | a snail eats them... | and it all begins again.", 1.4),
]

# Sound effects anchored to the narration: (line id, word in that line or None = line start, effect, gain, offset s).
# Never anchor to a word that appears twice in its line.
SFX = [
    ("hook", "climbs", "footsteps", 0.04, 0.0),
    ("bite", "bites", "snap", 0.07, 0.0),
    ("wait", "waiting", "tick", 0.05, 0.0),
    ("peanut", "Peanut", "sparkle", 0.08, 0.0),
    ("day", "go", "footsteps", 0.05, 0.0),
    ("turn", "alone", "shimmer", 0.05, 0.0),
    ("sesame", "Willow", "sparkle", 0.08, 0.0),
    ("where", "brain", "blip", 0.07, 0.0),
    ("snail", "snail", "bubbles", 0.04, 0.0),
    ("snail", "slime", "slurp", 0.06, 0.0),
    ("ate", "ate", "gulp", 0.07, 0.0),
    ("head", "head", "pop", 0.07, 0.0),
    ("steer", "steering", "chime", 0.06, 0.0),
    ("climb", "climbs", "footsteps", 0.05, 0.0),
    ("clamp", "clamps", "snap", 0.07, 0.0),
    ("lock", "lock", "click", 0.07, 0.0),
    ("warm", "relax", "shimmer", 0.04, 0.0),
    ("back", "work", "footsteps", 0.05, 0.0),
    ("again", "cools", "whoosh", 0.04, 0.0),
    ("why", "grass", "blip", 0.06, 0.0),
    ("cow", "cows", "boing", 0.05, 0.0),
    ("eaten", "ant", "gulp", 0.06, 0.0),
    ("fate", "probably", "shimmer", 0.04, 0.0),
    ("sisters", "liver", "pop", 0.06, 0.0),
    ("cycle", "eggs", "pop", 0.06, 0.0),
    ("cycle", "snail", "slurp", 0.05, 0.0),
    ("cycle", "begins", "chime", 0.07, 0.0),
]
