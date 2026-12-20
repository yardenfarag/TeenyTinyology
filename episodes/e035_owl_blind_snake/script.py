"""Episode 035 narration: Chestnut (eastern screech owl, Megascops asio), her chick Mallow, and Ramen (Texas blind snake,
Rena dulcis).

Pauses are seconds of silence after each line. "|" marks a caption break (never spoken).
Hedges (rows of facts.md): "usually" (8); "some ... get eaten" (9); "some can harm" (6); "scientists think", "isn't
proven", "points the same way" (13); on purpose or not = "still a mystery" (14). Never say that she hires, keeps or chooses him as a cleaner.
"""
from engine.voice import Line

SCRIPT = [
    Line("hook", "There's a live snake | in this owl's nest, | and she brought it | home herself.", 0.9),
    Line("chestnut", "This is Chestnut. | She's a screech owl, | about as tall as a pencil.", 0.6),
    Line("mallow", "This is Mallow. | She's one of the chicks, | just a few days old.", 0.7),
    Line("store", "Their nest is also the pantry.", 0.6),
    Line("maggots", "But leftovers go bad, | and soon there are maggots, | the young of flies.", 0.6),
    Line("harm", "They eat the owls' food, | and some can harm the chicks.", 1.0),
    Line("ramen", "This is Ramen. | He's a blind snake, | as thin as a shoelace.", 0.6),
    Line("under", "He lives underground | and eats young ants | and termites.", 0.7),
    Line("grab", "One night, he comes up, | and Chestnut grabs him.", 0.9),
    Line("alive", "Usually, she brings | her prey home dead. | Ramen arrives alive.", 0.8),
    Line("some", "Some snakes like him | get eaten. | But Ramen wriggles free | and digs into the mess below.", 0.8),
    Line("finds", "There, he finds the maggots, | a lot like his usual food.", 1.0),
    Line("study", "In Texas, scientists found | live blind snakes | in fourteen owl nests.", 0.6),
    Line("result", "Chicks living with snakes | grew faster, | and more of them survived.", 1.0),
    Line("think", "Scientists think the snakes helped, | by eating the maggots. | It isn't proven, | but a study of another owl | points the same way.", 0.8, take=2),
    Line("mystery", "Whether Chestnut spares him | on purpose, | or he's just hard to kill, | is still a mystery.", 1.0),
    Line("leave", "At about four weeks old, | Mallow leaves the nest. | Ramen goes back to the soil.", 1.0),
    Line("end", "He arrived looking like dinner, | and he stayed for dinner.", 1.0),
]

# (line_id, word or None, effect, gain, offset): every sound effect, anchored to a word that appears once in its line
SFX = [
    ("hook", "snake", "boing", 0.05, 0.0),
    ("hook", "herself", "ruffle", 0.06, 0.0),
    ("chestnut", "Chestnut", "sparkle", 0.08, 0.0),
    ("chestnut", "This", "flap", 0.07, -0.35),
    ("chestnut", "pencil", "pop", 0.05, 0.0),
    ("mallow", "Mallow", "sparkle", 0.08, 0.0),
    ("mallow", "chicks", "ruffle", 0.05, 0.0),
    ("store", "pantry", "pop", 0.05, 0.0),
    ("maggots", "bad", "bubbles", 0.04, 0.0),
    ("maggots", "maggots", "boing", 0.05, 0.0),
    ("maggots", "flies", "whine", 0.03, 0.0),
    ("harm", "eat", "slurp", 0.04, 0.0),
    ("harm", "harm", "hum", 0.02, 0.0),
    ("ramen", "Ramen", "sparkle", 0.08, 0.0),
    ("ramen", "shoelace", "pop", 0.05, 0.0),
    ("under", "eats", "gulp", 0.05, 0.0),
    ("grab", "up", "pop", 0.05, 0.0),
    ("grab", "grabs", "whoosh", 0.07, -0.35),
    ("alive", "dead", "pop", 0.04, 0.0),
    ("alive", "alive", "boing", 0.06, 0.0),
    ("some", "eaten", "gulp", 0.05, 0.0),
    ("some", "wriggles", "boing", 0.05, 0.0),
    ("some", "digs", "scratch", 0.04, 0.0),
    ("finds", "maggots", "gulp", 0.05, 0.2),
    ("finds", "usual", "gulp", 0.04, 0.1),
    ("study", "found", "click", 0.04, 0.0),
    ("study", "fourteen", "sparkle", 0.05, 0.0),
    ("result", "faster", "shimmer", 0.06, 0.0),
    ("result", "survived", "chime", 0.06, 0.0),
    ("think", "eating", "slurp", 0.04, 0.0),
    ("think", "study", "pop", 0.05, 0.0),
    ("mystery", "purpose", "blip", 0.04, 0.0),
    ("mystery", "hard", "boing", 0.04, 0.0),
    ("leave", "leaves", "flap", 0.07, 0.0),
    ("leave", "soil", "scratch", 0.04, 0.0),
    ("end", "arrived", "ruffle", 0.04, 0.0),
    ("end", "stayed", "gulp", 0.05, 0.55),
]
