"""Episode 011 narration: Basil (Pacific chorus frog), Fig (flatworm), Hazel (great blue heron).

Pauses are seconds of silence after each line. "|" marks a caption break (never spoken).
Load-bearing hedges from facts.md:
  - "tiny worms", plural: a frog carries many of them (row 2)
  - how they change the legs is "still a mystery" (row 9)
  - "scientists think" the extra legs make him easier to catch (row 12)
  - "an animal that eats frogs, like a heron": mammals can be hosts too (row 13)
"""
from engine.voice import Line

SCRIPT = [
    # ---- hook
    Line("hook", "This frog has six legs.", 0.5),
    Line("did", "Tiny worms did that.", 1.0),

    # ---- meet Basil and Fig
    Line("basil", "This is Basil. | He's a tadpole, | and his legs are just starting to grow.", 0.7),
    Line("fig", "This is Fig. | She's a flatworm, | less than a millimetre long.", 0.6),
    Line("snail", "She has just left a pond snail, | and now she needs a tadpole.", 0.8),

    # ---- the change
    Line("burrow", "She finds Basil, and burrows in | beside his growing legs.", 0.5, take=1),
    Line("others", "So do many others.", 0.8),
    Line("rest", "Fig wraps herself in a thin coat, | and rests.", 0.6),
    Line("wrong", "But now, | his legs start to grow wrong.", 0.5),
    Line("mystery", "How the worms do this | is still a mystery.", 0.8),
    Line("extra", "Some frogs end up missing a leg. | Basil gets two extra.", 1.0),

    # ---- the turn
    Line("jump", "Now he can't jump as far, | and he swims more slowly.", 0.8),
    Line("good", "That's bad for Basil. | But it may be good for Fig.", 0.9),
    Line("needs", "To grow up, she has to get inside | an animal that eats frogs.", 0.8),

    # ---- Hazel
    Line("hazel", "This is Hazel. | She's a heron.", 0.6),
    Line("easier", "Scientists think the extra legs | make a frog easier to catch.", 0.9),
    Line("strike", "Hazel strikes... | and Fig has a new home.", 1.0),

    # ---- the cycle
    Line("eggs", "There, she grows up, | and makes eggs of her own.", 0.5),
    Line("drop", "Hazel's droppings carry them | back to the pond...", 0.5),
    Line("hatch", "where the young worms hatch, | and look for a snail.", 0.7),
    Line("end", "Nearby, a new tadpole | is starting to grow his legs.", 1.4),
]

# (line_id, word or None, effect, gain, offset): every sound effect, anchored to a word that appears once in its line
SFX = [
    ("hook", "six", "boing", 0.05, 0.0),
    ("did", "worms", "pop", 0.06, 0.0),
    ("basil", "Basil", "sparkle", 0.08, 0.0),
    ("basil", "grow", "pop", 0.05, 0.0),
    ("fig", "Fig", "sparkle", 0.08, 0.0),
    ("snail", "left", "bubbles", 0.03, 0.0),
    ("burrow", "finds", "whoosh", 0.04, 0.0),
    ("burrow", "burrows", "pop", 0.06, 0.0),
    ("others", "many", "bubbles", 0.03, 0.0),
    ("rest", "wraps", "shimmer", 0.04, 0.0),
    ("wrong", "wrong", "tick", 0.05, 0.0),
    ("mystery", "mystery", "shimmer", 0.045, 0.0),
    ("extra", "two", "boing", 0.05, 0.0),
    ("jump", "jump", "boing", 0.045, 0.0),
    ("jump", "swims", "splash", 0.04, 0.0),
    ("good", "good", "chime", 0.05, 0.0),
    ("needs", "inside", "splash", 0.035, 0.15),
    ("needs", "eats", "splash", 0.035, 0.1),
    ("hazel", "Hazel", "sparkle", 0.08, 0.0),
    ("easier", "easier", "blip", 0.05, 0.0),
    ("strike", "strikes", "splash", 0.06, 0.0),
    ("strike", "Fig", "gulp", 0.045, 0.1),
    ("strike", "home", "chime", 0.07, 0.0),
    ("eggs", "eggs", "pop", 0.06, 0.0),
    ("drop", "back", "splash", 0.04, 0.0),
    ("hatch", "hatch", "pop", 0.05, 0.0),
    ("end", "legs", "chime", 0.07, 0.1),
]
