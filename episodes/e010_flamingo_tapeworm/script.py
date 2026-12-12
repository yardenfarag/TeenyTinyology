"""Episode 010 narration: Pepper (brine shrimp), Tilly (flamingo tapeworm), Lychee (greater flamingo).

Pauses are seconds of silence after each line. "|" marks a caption break (never spoken).
Load-bearing hedges from facts.md:
  - "scientists think" the red helps flamingos find her (tested with sandpipers, not with flamingos, row 10)
  - the worm does not make flamingos pink; both colours come from the same kind of pigment (rows 2, 12)
  - "can live longer" (lab study, row 8); never "only a flamingo" (row 9)
"""
from engine.voice import Line

SCRIPT = [
    # ---- hook
    Line("hook", "This shrimp is red | because of a worm.", 0.5),
    Line("wait", "And the worm is waiting | for a flamingo.", 1.0),

    # ---- meet Pepper, and the egg
    Line("pepper", "This is Pepper. | She's a brine shrimp.", 0.5),
    Line("lake", "She lives in a salty lake, | and she's almost see-through.", 0.6),
    Line("eats", "One day, along with her lunch, | she swallows an egg.", 0.5),
    Line("egg", "It came from a flamingo's | droppings.", 1.0),

    # ---- Tilly, and the change
    Line("tilly", "This is Tilly. | She's a tapeworm.", 0.5),
    Line("settle", "She hatches, settles down | inside Pepper... | and Pepper starts to change.", 0.6),
    Line("red", "Her body fills | with tiny orange drops of fat, | and she turns red.", 0.8),
    Line("stops", "She stops making eggs, | but she can live longer.", 0.5),
    Line("alive", "Tilly needs her alive. | For now.", 1.0),

    # ---- Lychee
    Line("grow", "To grow up, Tilly | has to get inside a flamingo.", 0.7),
    Line("lychee", "This is Lychee. | He's a flamingo.", 0.5),
    Line("feeds", "He eats with his head upside down, | pumping water through his beak.", 0.6),
    Line("stands", "A red shrimp stands out. | Scientists think | that makes her easier to find.", 0.8, take=1),
    Line("scoop", "Lychee scoops up Pepper... | and Tilly has made it.", 1.0),

    # ---- the twist
    Line("pink", "Lychee's pink comes from his food.", 0.4),
    Line("same", "It's the same kind of colour | that helped turn Pepper red.", 1.0),

    # ---- the cycle
    Line("eggs", "Inside him, Tilly grows up, | and makes eggs of her own.", 0.5),
    Line("drop", "His droppings carry them | back to the lake...", 0.5),
    Line("end", "where a clear little shrimp | is looking for lunch.", 1.4),
]

# (line_id, word or None, effect, gain, offset): every sound effect, anchored to a word that appears once in its line
SFX = [
    ("hook", "red", "pop", 0.06, 0.0),
    ("wait", "waiting", "tick", 0.05, 0.0),
    ("pepper", "Pepper", "sparkle", 0.08, 0.0),
    ("lake", "lake", "bubbles", 0.03, 0.0),
    ("eats", "swallows", "gulp", 0.06, 0.1),
    ("egg", "droppings", "splash", 0.045, 0.0),
    ("tilly", "Tilly", "sparkle", 0.08, 0.0),
    ("settle", "hatches", "pop", 0.07, 0.0),
    ("settle", "change", "shimmer", 0.045, 0.0),
    ("red", "drops", "bubbles", 0.03, 0.0),
    ("red", "red", "chime", 0.06, 0.0),
    ("stops", "stops", "tick", 0.05, 0.0),
    ("grow", "flamingo", "whoosh", 0.045, 0.0),
    ("lychee", "Lychee", "sparkle", 0.08, 0.0),
    ("feeds", "upside", "boing", 0.04, 0.0),
    ("feeds", "pumping", "slurp", 0.05, 0.0),
    ("stands", "stands", "blip", 0.06, 0.0),
    ("scoop", "scoops", "slurp", 0.06, 0.0),
    ("scoop", "made", "chime", 0.07, 0.0),
    ("pink", "food", "pop", 0.05, 0.0),
    ("same", "colour", "shimmer", 0.045, 0.0),
    ("eggs", "eggs", "pop", 0.06, 0.0),
    ("drop", "back", "splash", 0.045, 0.0),
    ("end", "lunch", "chime", 0.07, 0.1),
]
