"""Episode 024 narration: Acorn (a deer ked, Lipoptena andaluciensis) and Cinnamon (a young red deer, Cervus elaphus).

Pauses are seconds of silence after each line. "|" marks a caption break (never spoken).
Load-bearing hedges from facts.md:
  - "break off near the base", "never grow back": rows 5-7; "soon", no number of minutes (row 6)
  - "for something big and dark to move": measured in Lipoptena cervi, partly by sight (rows 8, 9)
  - "only about half as active": the genes, not her sight (row 14); "probably sees less well" (row 15)
  - "The scientists think": the energy idea is their suggestion (row 16)
  - life-cycle lines (one at a time, drops, hardens, comes out late summer) come from L. cervi and the family (17-21)
"""
from engine.voice import Line

SCRIPT = [
    # ---- hook
    Line("hook", "This fly gives up her wings | for a deer.", 0.55),
    Line("back", "And they never grow back.", 0.8),

    # ---- the edge of the woods, late summer
    Line("acorn", "This is Acorn. | She's a deer ked, | a fly half as long | as a grain of rice.", 0.5),
    Line("wait", "In late summer, | she waits for something big and dark | to move.", 0.4),
    Line("people", "Sometimes that's a person, | by mistake.", 0.7),
    Line("cinnamon", "This is Cinnamon. | She's a red deer, | just three months old.", 0.5),

    # ---- in the fur
    Line("land", "Acorn lands on her | and slips in between the hairs.", 0.5),
    Line("wings", "Soon, both of her wings | break off near the base.", 0.7),
    Line("easy", "Without them, | it's easier to move | through the fur.", 0.5),
    Line("hold", "When Cinnamon grooms herself, | strong claws help Acorn hold on.", 0.5),
    Line("blood", "She's here for blood, | the only thing she eats.", 0.8),

    # ---- the turn: her eyes
    Line("turn", "But her wings aren't all | she gives up.", 0.5),
    Line("study", "In 2026, scientists found | that once keds live on a deer, | their eyesight genes | are only about half as active.", 0.6),
    Line("blind", "Acorn isn't blind, | but she probably sees less well.", 0.5),
    Line("energy", "The scientists think | this saves energy | for digesting blood | and having young.", 0.7),

    # ---- the next one
    Line("baby", "She carries one baby at a time.", 0.4),
    Line("case", "Once it's full-grown, | it drops to the ground | and hardens into a dark case.", 0.7),
    Line("new", "Late next summer, | a new fly climbs out, | with a fresh pair of wings.", 0.6),
    Line("end", "It will keep them until | it finds a deer.", 1.2),
]

# (line_id, word or None, effect, gain, offset): every sound effect, anchored to a word that appears once in its line
SFX = [
    ("hook", "fly", "flap", 0.05, 0.0),
    ("hook", "gives", "snap", 0.06, 0.0),
    ("hook", "wings", "snap", 0.06, 0.12),
    ("hook", "deer", "chime", 0.05, 0.0),
    ("acorn", "Acorn", "sparkle", 0.08, 0.0),
    ("acorn", "rice", "pop", 0.05, 0.0),
    ("wait", "waits", "wind", 0.05, -0.3),
    ("wait", "big", "footsteps", 0.04, 0.0),
    ("people", "Sometimes", "flap", 0.06, 0.1),
    ("people", "mistake", "boing", 0.045, 0.0),
    ("cinnamon", "Cinnamon", "sparkle", 0.08, 0.0),
    ("cinnamon", "three", "birdsong", 0.04, 0.0),
    ("land", "lands", "whoosh", 0.05, -0.5),
    ("land", "slips", "ruffle", 0.045, 0.0),
    ("wings", "break", "snap", 0.06, 0.0),
    ("wings", "base", "snap", 0.05, -0.1),
    ("easy", "move", "ruffle", 0.04, 0.0),
    ("hold", "grooms", "ruffle", 0.05, 0.0),
    ("hold", "claws", "click", 0.05, 0.0),
    ("blood", "blood", "slurp", 0.05, 0.1),
    ("turn", "gives", "shimmer", 0.05, 0.0),
    ("study", "scientists", "pop", 0.045, 0.0),
    ("study", "deer", "pop", 0.045, 0.0),
    ("study", "half", "riser", 0.02, -0.8),
    ("study", "active", "click", 0.045, 0.0),
    ("energy", "digesting", "blip", 0.035, 0.0),
    ("energy", "young", "blip", 0.035, 0.0),
    ("baby", "one", "pop", 0.05, 0.0),
    ("case", "drops", "whoosh", 0.04, 0.1),
    ("case", "ground", "pop", 0.05, 0.35),
    ("case", "hardens", "crunch", 0.03, 0.0),
    ("new", "climbs", "crunch", 0.04, -0.1),
    ("new", "wings", "flap", 0.07, 0.0),
    ("end", "keep", "flap", 0.06, 0.0),
    ("end", "deer", "chime", 0.06, 0.45),
]
