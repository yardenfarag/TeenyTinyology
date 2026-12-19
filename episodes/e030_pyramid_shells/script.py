"""Episode 030 narration: Penny (Nummulites gizehensis) and Pancake (a camel). Script approved by the owner 2026-12-19.

Pauses are seconds of silence after each line. "|" marks a caption break (never spoken).
Hedges: "full of" shells (row 1); "more than two million" (row 6); "probably" for the quarry (row 7); "was told" (row 8).
"""
from engine.voice import Line

SCRIPT = [
    Line("hook", "The Great Pyramid | is full of tiny seashells.", 0.9),
    Line("pancake", "This is Pancake. | She's a camel, | and she's standing | on the bottom of an old sea.", 0.8),
    Line("sea", "About fifty million years ago, | this desert was under water.", 0.8),
    Line("penny", "This is Penny. | She's as wide as a coin, | and she lives on the sea floor.", 0.6),
    Line("cell", "Your body is made | of trillions of cells. | Penny is just one.", 1.0),
    Line("rooms", "As she grows, | she adds new rooms to her shell, | round and round.", 0.7),
    Line("pile", "When she dies, | her shell stays behind. | So do millions and millions of others.", 0.7),
    Line("stone", "Slowly, they press together | and turn to stone.", 0.8),
    Line("dry", "The sea goes away. | The stone stays.", 0.9),
    Line("cut", "Then, about four and a half thousand | years ago, people start | cutting it into blocks.", 0.6),
    Line("blocks", "They stack up more than | two million of them.", 1.0),
    Line("lunch", "Long after that, | a traveller sees | little round shapes | in the stone.", 0.5),
    Line("lentils", "He's told it's the builders' lunch: | lentils, turned to stone.", 0.9),
    Line("older", "It was Penny, | and she was much older than lunch.", 0.9),
    Line("sphinx", "Even the Great Sphinx | is carved from an old sea floor.", 0.7),
    Line("end", "So one of the biggest things | people ever built | began with a creature | as small as a coin.", 1.0),
]

# (line_id, word or None, effect, gain, offset): every sound effect, anchored to a word that appears once in its line
SFX = [
    ("hook", "Pyramid", "wind", 0.04, -0.4),
    ("hook", "seashells", "sparkle", 0.07, 0.0),
    ("pancake", "Pancake", "sparkle", 0.08, 0.0),
    ("pancake", "standing", "footsteps", 0.05, -0.4),
    ("pancake", "sea", "bubbles", 0.05, 0.0),
    ("sea", "under", "splash", 0.05, 0.0),
    ("penny", "Penny", "sparkle", 0.08, 0.0),
    ("penny", "coin", "chime", 0.05, 0.0),
    ("penny", "floor", "bubbles", 0.04, 0.0),
    ("cell", "trillions", "shimmer", 0.05, 0.0),
    ("cell", "one", "pop", 0.06, 0.0),
    ("rooms", "adds", "pop", 0.05, 0.0),
    ("rooms", "shell", "pop", 0.05, 0.0),
    ("pile", "stays", "pop", 0.05, 0.0),
    ("pile", "others", "ruffle", 0.05, 0.0),
    ("stone", "press", "ruffle", 0.04, 0.0),
    ("stone", "turn", "click", 0.05, 0.0),
    ("dry", "away", "whoosh", 0.05, 0.0),
    ("dry", "stays", "wind", 0.04, 0.0),
    *[("cut", "cutting", "click", 0.025, -0.366 * k) for k in range(6, 0, -1)],      # the first blows, six beats of the left man's mallet
    ("cut", "cutting", "click", 0.06, 0.0),
    ("cut", "blocks", "click", 0.06, 0.1),
    ("blocks", "stack", "pop", 0.05, 0.0),
    ("blocks", "million", "riser", 0.03, -0.2),
    ("lunch", "traveller", "footsteps", 0.05, 0.0),
    ("lunch", "round", "blip", 0.05, 0.0),
    ("lentils", "lunch", "boing", 0.05, 0.0),
    ("older", "Penny", "sparkle", 0.06, 0.0),
    ("sphinx", "Sphinx", "chime", 0.05, 0.0),
    ("end", "biggest", "wind", 0.03, 0.0),
    ("end", "coin", "chime", 0.06, 0.0),
]
