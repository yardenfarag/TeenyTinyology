"""Episode 021 narration: Mochi (cat) and Waffle (ear mite).

Pauses are seconds of silence after each line. "|" marks a caption break (never spoken).
Load-bearing hedges from facts.md:
  - "about half a millimetre" (row 16); "about three weeks" (row 2); never a number of eggs (row 7)
  - food: "flakes of skin", on the surface; never "only", never wax as food (rows 10-12)
  - the dark stuff is "mostly wax" (row 13)
  - the vet: Robert Lopez (row 34), told without a year (row 39); the girl who itched started it (row 34); he repeated it to be sure (row 35); "each time was milder" (row 37); busiest at night in HIS ear (row 38)
"""
from engine.voice import Line

SCRIPT = [
    # ---- hook
    Line("hook", "This cat can't stop scratching her ear.", 0.5),
    Line("what", "This is Mochi, | and something is walking around in there.", 1.0),

    # ---- meet Waffle
    Line("waffle", "This is Waffle. | She's an ear mite, | about half a millimetre long.", 0.7),
    Line("came", "She came from another cat. | When two cats lie close together, | a mite can just walk across.", 0.8),

    # ---- life in the ear
    Line("live", "Waffle doesn't dig into the skin. | She lives on top of it, | and feeds on tiny flakes.", 0.6),
    Line("eggs", "She glues her eggs in place, | one by one.", 0.6),
    Line("weeks", "About three weeks later, | her young are grown up, | and laying eggs of their own.", 0.9),

    # ---- what it does to the ear
    Line("wax", "All this bothers Mochi's ear, | so it makes extra wax.", 0.5),
    Line("coffee", "It turns dark and crumbly, | like coffee grounds.", 0.8),
    Line("some", "Some cats hardly notice. | Others itch and itch.", 0.9),

    # ---- the vet who tried it
    Line("girl", "It started with a little girl, | who got itchy | after hugging her cats.", 0.7),
    Line("vet", "A vet called Robert Lopez | wanted to know | if these mites could live on people.", 0.6),
    Line("own", "So he took mites from a cat, | and put them in his own ear.", 1.0),
    Line("heard", "Right away, | he could hear them moving.", 0.6),
    Line("night", "They were busiest at night, | while he was trying to sleep.", 0.8),
    Line("three", "Then he did it twice more, | to be sure.", 1.0),

    # ---- the way out
    Line("easy", "Luckily, a vet can treat Mochi, | and every other pet | in the house.", 0.8),
    Line("end", "And soon, | her ear is quiet again.", 1.4),
]

# (line_id, word or None, effect, gain, offset): every sound effect, anchored to a word that appears once in its line
SFX = [
    ("hook", "scratching", "scratch", 0.07, 0.0),
    ("what", "walking", "footsteps", 0.04, 0.0),
    ("waffle", "Waffle", "sparkle", 0.08, 0.0),
    ("came", "walk", "footsteps", 0.04, 0.0),
    ("live", "feeds", "crunch", 0.035, 0.2),
    ("eggs", "glues", "pop", 0.05, 0.2),
    ("eggs", "one", "pop", 0.05, 0.1),
    ("weeks", "grown", "pop", 0.05, 0.0),
    ("weeks", "eggs", "bubbles", 0.03, 0.0),
    ("wax", "extra", "slurp", 0.03, 0.0),
    ("coffee", "crumbly", "crunch", 0.04, 0.0),
    ("some", "itch", "scratch", 0.05, 0.0),
    ("girl", "itchy", "scratch", 0.035, 0.0),
    ("vet", "vet", "blip", 0.05, 0.0),
    ("own", "own", "boing", 0.05, 0.0),
    ("heard", "hear", "footsteps", 0.05, 0.1),
    ("night", "busiest", "footsteps", 0.045, 0.0),
    ("three", "twice", "boing", 0.045, 0.0),
    ("easy", "treat", "chime", 0.06, 0.0),
    ("end", "quiet", "shimmer", 0.04, 0.0),
]
