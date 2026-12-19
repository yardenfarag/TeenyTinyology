"""Episode 027 narration: Biscuit (dog), Jelly (a Spanish slug, Arion vulgaris) and Linguini (Angiostrongylus vasorum).

Pauses are seconds of silence after each line. "|" marks a caption break (never spoken).
Load-bearing hedges from facts.md:
  - "some slugs", "can": most slugs are clean, shares differ a lot from place to place (rows 2, 3)
  - "an animal like a fox or a dog": wolves, coyotes and others are hosts too (row 5)
  - "can grow ten times longer": 25-30 cm against 1.8-2.5 cm (row 10)
  - "may carry it": larvae leave slugs in slime in the lab, how often dogs catch them that way is open (row 16)
  - "can be deadly", "many dogs recover" (label only): no shares given (rows 14, 15); no dosing, no product names
"""
from engine.voice import Line

SCRIPT = [
    # ---- hook
    Line("hook", "Dogs shouldn't eat slugs.", 0.4),
    Line("why", "Some carry | a worm that can end up | in a dog's heart.", 0.8),

    # ---- Jelly, and what it ate
    Line("jelly", "This is Jelly. | It's a garden slug, | and a few weeks ago, | it ate some fox droppings.", 0.5),
    Line("fox", "There were baby worms inside.", 0.6),
    Line("linguini", "This is Linguini. | She's a lungworm, | thinner than a hair.", 0.6),
    Line("wait", "To grow up, | she needs an animal | like a fox, or a dog.", 0.6),

    # ---- Biscuit
    Line("biscuit", "This is Biscuit. | He's a dog, | and he tastes everything.", 0.5),
    Line("grass", "Today it's grass, | and Jelly goes down with it.", 1.0),

    # ---- the way to the heart
    Line("digest", "Jelly gets digested. | Linguini doesn't.", 0.7),
    Line("route", "She leaves his gut, | and settles where his heart | pumps blood to his lungs.", 0.7),
    Line("grown", "Grown up, she's | two centimetres long, | and striped.", 0.5),
    Line("stripes", "The red is her gut, | full of blood. | The white is the tubes | that make her eggs.", 0.7),
    Line("other", "She isn't the heartworm | that mosquitoes spread. | That one can grow | ten times longer.", 0.7),

    # ---- what it does
    Line("eggs", "Linguini's eggs | hatch in his lungs.", 0.5),
    Line("cough", "The babies get coughed up, | swallowed, | and leave in his droppings, | for the next slug.", 0.8),
    Line("signs", "Some dogs seem fine at first. | Others cough, get tired, | or bleed for no clear reason.", 0.5),
    Line("deadly", "Untreated, it can kill.", 0.5),

    # ---- what helps
    Line("vet", "But vets can test for it, | treat it, and help prevent it.", 0.5),
    Line("where", "It's found in much of Europe, | and parts of eastern Canada, | and it's spreading.", 0.6),
    Line("slime", "Slime may carry it too, | so bring bowls | and toys in at night.", 0.8),
    Line("end", "Biscuit is better now. | He still tastes everything. | Just not slugs.", 1.4),
]

# (line_id, word or None, effect, gain, offset): every sound effect, anchored to a word that appears once in its line
SFX = [
    ("hook", "slugs", "boing", 0.05, 0.0),
    ("why", "worm", "shimmer", 0.045, 0.0),
    ("jelly", "Jelly", "sparkle", 0.08, 0.0),
    ("jelly", "ate", "crunch", 0.035, 0.0),
    ("jelly", "droppings", "blip", 0.04, 0.0),
    ("jelly", "fox", "footsteps", 0.03, 0.0),
    ("fox", "worms", "bubbles", 0.03, 0.0),
    ("linguini", "Linguini", "sparkle", 0.08, 0.0),
    ("linguini", "hair", "whoosh", 0.04, 0.0),
    ("wait", "dog", "pop", 0.04, 0.0),
    ("biscuit", "Biscuit", "sparkle", 0.08, 0.0),
    ("biscuit", "tastes", "slurp", 0.05, 0.0),
    ("grass", "grass", "crunch", 0.05, 0.0),
    ("grass", "down", "slurp", 0.05, 0.0),
    ("grass", "it", "gulp", 0.08, 0.25),
    ("digest", "digested", "bubbles", 0.04, 0.0),
    ("digest", "doesn't", "pop", 0.05, 0.0),
    ("route", "leaves", "whoosh", 0.04, 0.0),
    ("route", "heart", "chime", 0.05, 0.0),
    ("grown", "Grown", "pop", 0.05, 0.0),
    ("grown", "striped", "sparkle", 0.06, 0.0),
    ("stripes", "red", "blip", 0.035, 0.0),
    ("stripes", "white", "blip", 0.035, 0.0),
    ("other", "mosquitoes", "whine", 0.10, 0.0),
    ("other", "longer", "boing", 0.04, 0.0),
    ("eggs", "eggs", "bubbles", 0.035, 0.0),
    ("eggs", "hatch", "pop", 0.05, 0.0),
    ("cough", "swallowed", "gulp", 0.05, 0.0),
    ("cough", "slug", "blip", 0.04, 0.0),
    ("vet", "vets", "chime", 0.05, 0.0),
    ("vet", "treat", "pop", 0.04, 0.0),
    ("where", "Europe", "pop", 0.04, 0.0),
    ("where", "Canada", "pop", 0.04, 0.0),
    ("slime", "bowls", "click", 0.04, 0.0),
    ("slime", "toys", "pop", 0.04, 0.0),
    ("end", "tastes", "crunch", 0.05, 0.0),
    ("end", "slugs", "chime", 0.07, 0.0),
]
