"""Episode 019 narration: Walnut (thirteen-lined ground squirrel, Ictidomys tridecemlineatus) and Popcorn (a gut bacterium, Alistipes).

Pauses are seconds of silence after each line. "|" marks a caption break (never spoken).
Load-bearing hedges from facts.md:
  - "can go about six months": the study's season is ~6 months, the wild one 6 to 8 (row 1); "very little muscle" (row 2)
  - "normally": animals get nitrogen from food; urea normally leaves in urine, and some still does in winter (rows 8, 9)
  - "some of the nitrogen": the bacteria keep some nitrogen, some urea still leaves (row 12)
  - "far less": not none (row 14); "not her only protection": her own body recycles nitrogen too (row 16)
"""
from engine.voice import Line

SCRIPT = [
    # ---- hook
    Line("hook", "This squirrel can go about six months | without a meal or a drink.", 0.4),
    Line("yet", "Yet she loses | very little muscle.", 0.8),

    # ---- meet Walnut
    Line("walnut", "This is Walnut. | She's a thirteen-lined ground squirrel, | and she lives in a burrow, | not a tree.", 0.6),
    Line("fat", "By autumn, she's round with fat, | her fuel for the winter.", 0.5),
    Line("ball", "Deep underground, | she curls into a ball, | and her body goes cold.", 0.5),
    Line("heart", "Her heart slows from over | two hundred beats a minute | to fewer than ten.", 0.8),

    # ---- the problem
    Line("need", "But fat can't repair muscle. | Muscle needs nitrogen, | and that normally comes from food.", 0.6),
    Line("urea", "One kind of waste is full of nitrogen: | urea, which normally leaves | in her urine.", 0.6),
    Line("cant", "Walnut can't break urea apart. | Someone inside her can.", 0.8),

    # ---- Popcorn
    Line("popcorn", "This is Popcorn. | She's a bacterium, | and she lives in Walnut's gut.", 0.6),
    Line("split", "Urea seeps in, | and Popcorn splits it.", 0.6),
    Line("back", "Some of the nitrogen | ends up in Walnut's muscles.", 0.8),

    # ---- how we know
    Line("less", "When scientists removed | most of the gut bacteria, | far less nitrogen | reached the muscles.", 0.6),
    Line("late", "And the recycling was strongest | late in winter.", 0.7),
    Line("only", "It's not her only protection, | but it helps.", 0.8),

    # ---- the end
    Line("spring", "In spring, she climbs out | thin, hungry, | and ready to run.", 0.6),
    Line("end", "What would have been waste | helped keep her strong.", 1.4),
]

# (line_id, word or None, effect, gain, offset): every sound effect, anchored to a word that appears once in its line
SFX = [
    ("hook", "squirrel", "shimmer", 0.04, 0.0),
    ("yet", "muscle", "chime", 0.05, 0.0),
    ("walnut", "Walnut", "sparkle", 0.08, 0.0),
    ("walnut", "burrow", "pop", 0.05, 0.0),
    ("fat", "round", "crunch", 0.045, 0.0),
    ("fat", "fuel", "gulp", 0.035, 0.0),
    ("ball", "curls", "ruffle", 0.05, 0.0),
    ("ball", "cold", "shimmer", 0.045, 0.0),
    ("need", "fat", "boing", 0.04, 0.0),
    ("need", "nitrogen", "pop", 0.05, 0.0),
    ("urea", "urea", "pop", 0.05, 0.0),
    ("cant", "apart", "boing", 0.04, 0.0),
    ("cant", "inside", "shimmer", 0.045, 0.0),
    ("popcorn", "Popcorn", "sparkle", 0.08, 0.0),
    ("split", "seeps", "bubbles", 0.03, 0.0),
    ("split", "splits", "snap", 0.045, 0.0),
    ("split", "splits", "chime", 0.045, 0.3),
    ("back", "nitrogen", "bubbles", 0.03, 0.0),
    ("back", "muscles", "chime", 0.055, 0.0),
    ("less", "scientists", "sparkle", 0.045, 0.0),
    ("less", "less", "boing", 0.03, 0.0),
    ("late", "strongest", "shimmer", 0.045, 0.0),
    ("only", "helps", "chime", 0.05, 0.0),
    ("spring", "climbs", "ruffle", 0.045, 0.0),
    ("spring", "run", "footsteps", 0.05, 0.1),
    ("end", "strong", "chime", 0.07, 0.0),
]
