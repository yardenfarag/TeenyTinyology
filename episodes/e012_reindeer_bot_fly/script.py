"""Episode 012 narration: Maple (reindeer cow) and Truffle (reindeer nose bot fly, Cephenemyia trompe).

Pauses are seconds of silence after each line. "|" marks a caption break (never spoken).
Load-bearing hedges from facts.md:
  - the hook is set in SPRING: no source has reindeer sneezing in winter (rows 25, 26)
  - "at her nose and lips": never "into her nostrils" (row 2); "dozens" (row 3); "sprays", in mid-air (rows 1, 4)
  - "dry out" (row 5); "nose and throat" (row 17); "stays tiny for months" (row 10)
  - "can send her flying": one way out, shares not measured (row 25); "a few weeks" (row 13)
  - "no working mouth" (row 15); never "lives a few days" (row 16); "most cope" (row 21)
"""
from engine.voice import Line

SCRIPT = [
    # ---- hook (spring)
    Line("hook", "This reindeer can't stop sneezing.", 1.0),
    Line("who", "Something has been | living in her nose | since last summer.", 0.9),

    # ---- last summer
    Line("maple", "This is Maple. | She's a reindeer, | and that summer, a fly was after her.", 0.6),
    Line("bee", "It looks like a bumblebee, | but it doesn't want flowers.", 0.6),
    Line("spray", "In mid-air, it sprays dozens of live young | right at her nose and lips.", 0.9),
    Line("truffle", "This is Truffle. | She's a bot fly, | and she's about a millimetre long.", 0.7),
    Line("hurry", "Out here, she would dry out. | So she crawls inside, | and keeps going.", 0.6),
    Line("settle", "She settles at the back | of Maple's nose and throat.", 0.9),

    # ---- winter
    Line("winter", "Then comes the winter.", 0.6),
    Line("warm", "Every breath Maple takes | is warmed up in her nose, | and Truffle | stays tiny for months.", 0.9),

    # ---- spring
    Line("spring", "In spring, she grows fast.", 0.5),
    Line("cope", "Most reindeer cope well with a few. | Too many can make them weak.", 0.8),
    Line("tickle", "And all that wriggling | tickles.", 0.5),
    Line("sneeze", "", 1.5, sfx="sneeze"),
    Line("out", "One good sneeze, | and Truffle is out.", 0.8),

    # ---- the ground
    Line("dig", "She digs into the ground, | and her skin turns | into a hard, dark case.", 0.8),
    Line("wings", "A few weeks later, | she climbs out with wings.", 0.7),
    Line("mouth", "But she has no working mouth. | She will never eat again.", 0.8),
    Line("left", "All she has to do now | is find a mate, | and then a reindeer.", 1.0),
    Line("end", "And for Maple, | it's summer again.", 1.4),
]

# (line_id, word or None, effect, gain, offset): every sound effect, anchored to a word that appears once in its line
SFX = [
    ("hook", "sneezing", "sneeze", 0.20, 0.15),
    ("who", "living", "shimmer", 0.045, 0.0),
    ("maple", "Maple", "sparkle", 0.08, 0.0),
    ("maple", "fly", "bumble", 0.06, -0.2),
    ("bee", "bumblebee", "bumble", 0.06, -0.3),
    ("spray", "sprays", "whoosh", 0.05, -0.1),
    ("spray", "right", "pop", 0.045, 0.0),
    ("truffle", "Truffle", "sparkle", 0.08, 0.0),
    ("hurry", "crawls", "ruffle", 0.035, 0.0),
    ("settle", "settles", "pop", 0.05, 0.0),
    ("winter", "winter", "wind", 0.10, -0.6),
    ("warm", "breath", "wind", 0.05, -0.2),
    ("spring", "grows", "boing", 0.05, 0.0),
    ("cope", "many", "pop", 0.045, 0.0),
    ("tickle", "wriggling", "bubbles", 0.035, 0.0),
    ("out", "out", "pop", 0.05, 0.1),
    ("dig", "digs", "ruffle", 0.05, 0.0),
    ("dig", "case", "snap", 0.04, 0.0),
    ("wings", "climbs", "crunch", 0.04, -0.2),
    ("wings", "wings", "bumble", 0.06, 0.0),
    ("left", "mate", "chime", 0.05, 0.0),
    ("left", "reindeer", "bumble", 0.05, -0.2),
    ("end", "summer", "chime", 0.06, 0.0),
]
