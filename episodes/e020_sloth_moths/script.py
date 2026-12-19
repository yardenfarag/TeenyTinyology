"""Episode 020 narration: Olive (three-toed sloth) and Dusty (sloth moth).

Pauses are seconds of silence after each line. "|" marks a caption break (never spoken).
Load-bearing hedges from facts.md:
  - "fifteen, or many more": the average in one study, and the record end (rows 1, 14)
  - "some scientists think": the moth-algae link is only a correlation (rows 3, 4, 8-11)
  - "nobody has ever seen that happen": eating the algae (rows 6, 7)
  - "why she climbs down is still a mystery" (row 12); "easy to catch", never "most dangerous" (rows 38-40)
  - "a sloth", never the same one (row 19)
"""
from engine.voice import Line

SCRIPT = [
    # ---- hook
    Line("hook", "This sloth is turning green.", 0.5),
    Line("moths", "And her fur is full of moths.", 1.0),

    # ---- meet Olive and Dusty
    Line("olive", "This is Olive. | She's a three-toed sloth.", 0.6),
    Line("algae", "The green is algae, | growing on her long, damp hair.", 0.8),
    Line("dusty", "This is Dusty. | She's a sloth moth, | and this fur is her home.", 0.7),
    Line("ride", "One sloth can carry fifteen of them, | or many more. | They do her no harm.", 0.9),

    # ---- the climb down
    Line("but", "But Dusty's young | can't grow up in here.", 0.6),
    Line("week", "Luckily, about once a week, | Olive climbs all the way down | to the ground.", 0.5),
    Line("poop", "To poop.", 1.1),
    Line("slow", "Down here, she's slow, | and easy to catch.", 0.8),
    Line("chance", "But for Dusty, | this is the moment.", 0.5),
    Line("eggs", "She leaves the fur, | and lays her eggs in the dung.", 0.8),
    Line("young", "Her caterpillars live in it, | and eat it.", 0.6),
    Line("fly", "A few weeks later, they are moths, | and they fly up | to look for a sloth.", 1.0),

    # ---- the open question
    Line("more", "Sloths with more moths | also have more algae.", 0.6),
    Line("think", "Some scientists think | the moths help it grow, | and that sloths eat a little of it.", 0.6),
    Line("seen", "But nobody has ever seen | a sloth do that.", 0.9),
    Line("mystery", "Why she makes that risky trip, | instead of pooping from the tree, | is still a mystery.", 0.9),
    Line("end", "She's already on her way | back up.", 0.5),
    Line("slowly", "Very slowly.", 1.4),
]

# (line_id, word or None, effect, gain, offset): every sound effect, anchored to a word that appears once in its line
SFX = [
    ("hook", "green", "shimmer", 0.05, 0.0),
    ("moths", "moths", "flap", 0.06, 0.0),
    ("olive", "Olive", "sparkle", 0.08, 0.0),
    ("algae", "growing", "bubbles", 0.03, 0.0),
    ("dusty", "Dusty", "sparkle", 0.08, 0.0),
    ("ride", "fifteen", "flap", 0.05, 0.0),
    ("ride", "more", "flap", 0.045, 0.0),
    ("but", "grow", "blip", 0.04, 0.0),
    ("week", "climbs", "ruffle", 0.05, 0.0),
    ("week", "ground", "ruffle", 0.045, 0.0),
    ("poop", "poop", "pop", 0.07, 0.35),
    ("poop", "poop", "pop", 0.06, 0.6),
    ("slow", "catch", "tick", 0.05, 0.0),
    ("chance", "moment", "chime", 0.05, 0.0),
    ("eggs", "leaves", "flap", 0.06, 0.0),
    ("eggs", "eggs", "pop", 0.05, 0.0),
    ("young", "eat", "crunch", 0.035, 0.15),
    ("fly", "moths", "pop", 0.05, 0.0),
    ("fly", "fly", "flap", 0.06, 0.0),
    ("fly", "sloth", "chime", 0.05, 0.0),
    ("more", "algae", "shimmer", 0.045, 0.0),
    ("think", "help", "bubbles", 0.03, 0.0),
    ("mystery", "mystery", "shimmer", 0.045, 0.0),
    ("end", "back", "ruffle", 0.045, 0.0),
    ("slowly", "slowly", "ruffle", 0.04, 0.2),
]
