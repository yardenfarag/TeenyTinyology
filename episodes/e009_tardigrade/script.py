"""Episode 009 narration — Teddy the tardigrade (Milnesium tardigradum): moss, the tun, space, rain.

Pauses are seconds of silence after each line. "|" marks a caption break (never spoken).
Hedges from facts.md that are load-bearing:
  - space: "many came home alive", never "all" (full sunlight UV killed most)
  - the 30-years-frozen tardigrade is ANOTHER species: "another tardigrade", never Dumpling
  - never "indestructible" / "survives anything": the toughness belongs to the tun; awake she is delicate
  - no numbers for radiation or heat; "for years" without a number
Scientific names on the END CARD only. No questions anywhere (owner, e008).
"""
from engine.voice import Line

SCRIPT = [
    # ---- hook
    Line("hook", "These tiny animals | went to space, with no spacesuit.", 0.5),
    Line("alive", "And many of them | came back alive.", 1.0),

    # ---- meet Teddy
    Line("teddy", "This is Teddy. | She's a tardigrade.", 0.5),
    Line("bear", "People also call them water bears, | because they look like tiny bears.", 0.6),
    Line("size", "She's about as small | as a grain of sand.", 0.5),
    Line("drops", "She lives in the tiny drops | of water on a patch of moss.", 0.6),
    Line("legs", "She has eight short legs, | with tiny claws.", 0.4),
    Line("name", "Tardigrade is Latin | for slow walker.", 0.9),

    # ---- the problem
    Line("problem", "There's just one problem.", 0.5),
    Line("sun", "When the sun comes out, | the moss dries up.", 0.6),

    # ---- the tun
    Line("curl", "So Teddy pulls in her head | and legs, and curls up | into a tiny dry ball.", 0.5),
    Line("tun", "Scientists call this a tun, | an old word for a barrel.", 0.6),
    Line("dry", "Almost all the water | leaves her body.", 0.4),
    Line("waiting", "Waiting.", 0.9),
    Line("years", "She can stay like this for years.", 0.9),

    # ---- how tough the tun is
    Line("flight", "Scientists once sent | thousands of them into space, | outside the spaceship.", 0.4),
    Line("days", "For ten days, | they sat in open space.", 0.5),
    Line("earth", "Back on Earth, | the scientists gave them water.", 0.4),
    Line("woke", "Many woke up... | and even laid eggs.", 1.0),
    Line("frozen", "Another tardigrade spent thirty years in a freezer, | in moss from Antarctica.", 0.4),
    Line("babies", "Then she woke up, | and had babies.", 1.0),

    # ---- the honest twist
    Line("trick", "But tardigrades | are only this tough | when they're dried up.", 0.4),
    Line("soft", "Awake, Teddy is soft, | and easy to hurt.", 0.9),

    # ---- rain / close (cycle)
    Line("rain", "Then, one day, it rains again. | Slowly, Teddy uncurls... | and goes to find breakfast.", 0.9),  # one clip: "Slowly" on its own kept starting mid-sound (7 takes)
    Line("end", "When it's dry, she waits. | When it rains, she wakes up.", 1.4),
]

# (line_id, word or None, effect, gain, offset) — every sound effect, anchored to a word
# Never anchor to a word that appears twice in its line. A soft rain/drip effect may be added to sfx.py at preview.
SFX = [
    ("hook", "space", "whoosh", 0.05, 0.0),
    ("alive", "alive", "chime", 0.06, 0.0),
    ("teddy", "Teddy", "sparkle", 0.08, 0.0),
    ("size", "sand", "pop", 0.05, 0.0),
    ("drops", "drops", "bubbles", 0.03, 0.0),
    ("legs", "claws", "footsteps", 0.035, 0.0),
    ("name", "walker", "tick", 0.05, 0.0),
    ("problem", "problem", "tick", 0.05, 0.0),
    ("sun", "dries", "shimmer", 0.04, 0.0),
    ("curl", "ball", "boing", 0.04, 0.0),
    ("tun", "tun", "pop", 0.06, 0.0),
    ("dry", "leaves", "shimmer", 0.035, 0.0),
    ("waiting", "Waiting", "tick", 0.04, 0.0),
    ("flight", "spaceship", "whoosh", 0.05, 0.0),
    ("earth", "water", "splash", 0.04, 0.0),
    ("woke", "eggs", "pop", 0.06, 0.0),
    ("frozen", "freezer", "shimmer", 0.04, 0.0),
    ("babies", "babies", "sparkle", 0.07, 0.0),
    # no sound on "hurt": a bright chime read as cheerful there (e009 judge pass 2)
    ("rain", "rains", "splash", 0.04, 0.0),
    ("rain", "uncurls", "boing", 0.04, 0.0),
    ("rain", "breakfast", "footsteps", 0.035, 0.0),
    ("end", "wakes", "chime", 0.07, 0.0),
]
