"""Episode 033 narration: Papaya (Eurasian hoopoe, Upupa epops) and Cheddar (bacterium, Enterococcus faecalis).

Pauses are seconds of silence after each line. "|" marks a caption break (never spoken).
Hedges (rows of facts.md): "can get in" (4); "most of" the smell (9); "some, like Cheddar" (10); "they think ... helps" and
"how much, they're still learning" (16); "some" bacteria from the mother (18).
"Dents" hold the oil; "openings" let germs in. They are two different things: never swap the words.
"""
from engine.voice import Line

SCRIPT = [
    Line("hook", "This beautiful bird paints | her eggs with stinking oil.", 0.9),
    Line("papaya", "This is Papaya. | She's a hoopoe, | with a crest that opens | like a fan.", 0.6),
    Line("eggs", "She lays pale blue eggs | in a hole in a tree.", 0.7),
    Line("problem", "But eggshells have | tiny openings, | and germs can get in.", 0.9),
    Line("pouch", "Most birds make oil | for their feathers in a pouch | above the tail.", 0.6, take=1),
    Line("dark", "When Papaya is nesting, | hers turns dark brown | and smells like rotten meat.", 1.0),
    Line("cheddar", "This is Cheddar. | She's a bacterium, | one of many living in that oil.", 0.6),
    Line("make", "They make most of the smell. | And some, like Cheddar, | make germ-killers.", 0.8),
    Line("paint", "With her beak, | Papaya spreads the oil | on her belly and her eggs.", 0.7),
    Line("dents", "Tiny dents in the shells | hold it in place, | Cheddar included.", 0.7),
    Line("colour", "Soon, the blue eggs | are greenish brown.", 0.9),
    Line("test", "Scientists kept the oil | off some eggs. | Those stayed blue, | and more germs got inside.", 0.7),
    Line("hatch", "In other nests, they broke down | the germ-killers, | and more eggs failed to hatch.", 0.8),
    Line("think", "So they think the paint | helps protect the chicks. | How much, they're still learning.", 1.3),
    Line("trade", "Cheddar gets food | and a warm home.", 0.7),
    Line("chicks", "The chicks make smelly oil too, | with some bacteria | from their mother.", 0.9),
    Line("end", "So the brown on these eggs | isn't dirt. | It's paint, | and it's alive.", 1.0),
]

# (line_id, word or None, effect, gain, offset): every sound effect, anchored to a word that appears once in its line
SFX = [
    ("hook", "paints", "slurp", 0.04, 0.0),
    ("hook", "stinking", "boing", 0.05, 0.0),
    ("papaya", "This", "flap", 0.06, -0.45),
    ("papaya", "Papaya", "flap", 0.07, -0.22),
    ("papaya", "Papaya", "sparkle", 0.08, 0.0),
    ("papaya", "opens", "ruffle", 0.07, 0.0),
    ("eggs", "lays", "pop", 0.05, 0.0),
    ("problem", "openings", "blip", 0.04, 0.0),
    ("problem", "germs", "hum", 0.02, 0.0),
    ("pouch", "feathers", "ruffle", 0.05, 0.0),
    ("pouch", "pouch", "pop", 0.05, 0.0),
    ("dark", "dark", "bubbles", 0.04, 0.0),
    ("dark", "rotten", "boing", 0.05, 0.1),
    ("cheddar", "Cheddar", "sparkle", 0.08, 0.0),
    ("cheddar", "many", "bubbles", 0.04, 0.0),
    ("make", "smell", "whoosh", 0.04, 0.0),
    ("make", "germ-killers", "chime", 0.05, 0.1),
    ("paint", "spreads", "ruffle", 0.06, 0.0),
    ("paint", "eggs", "slurp", 0.04, 0.0),
    ("dents", "dents", "blip", 0.05, 0.0),
    ("dents", "hold", "slurp", 0.04, 0.0),
    ("dents", "Cheddar", "pop", 0.05, 0.1),
    ("colour", "greenish", "shimmer", 0.06, 0.0),
    ("test", "kept", "click", 0.04, 0.0),
    ("test", "inside", "blip", 0.04, 0.0),
    ("hatch", "broke", "pop", 0.04, 0.0),
    ("think", "protect", "chime", 0.05, 0.0),
    ("trade", "food", "gulp", 0.05, 0.1),
    ("trade", "warm", "pop", 0.04, 0.0),
    ("chicks", "smelly", "boing", 0.05, 0.0),
    ("chicks", "mother", "sparkle", 0.05, 0.0),
    ("end", "dirt", "pop", 0.04, 0.0),
    ("end", "alive", "chime", 0.06, 0.0),
]
