"""Episode 034 narration: Sherbet (a coral polyp, Acropora millepora) and Butter (a golden-brown alga, genus Cladocopium).

Pauses are seconds of silence after each line. "|" marks a caption break (never spoken).
Hedges: "can turn white" (row 1); "most of her food" (row 7); "Scientists think" for the sunscreen (row 10);
"helped" (rows 11, 12); "in time" and "can" for the recovery (row 15); "nearly all of them" belongs to one study (row 16).
Never say or show that the algae make every colour (row 9).
"""
from engine.voice import Line

SCRIPT = [
    Line("hook", "When its tiny helpers | go missing, a whole coral reef | can turn white.", 0.8),
    Line("sherbet", "This is Sherbet. | She's a coral polyp, | an animal about as wide | as a grain of rice.", 0.5),
    Line("cup", "She has one mouth, | a ring of tentacles, | and a cup of white stone | she makes herself.", 0.45),
    Line("joined", "Thousands like her, | joined together, | make up one coral.", 0.4),
    Line("clear", "And her body | is almost see-through.", 0.55),
    Line("butter", "This is Butter. | She's one of the golden-brown | algae living inside | Sherbet's body.", 0.6),
    Line("million", "Over a million can live | in a patch of coral | the size of your thumbnail.", 0.55),
    Line("sugar", "They turn sunlight into sugar, | and most of Sherbet's food | comes from them.", 0.45),
    Line("trade", "In return, they get a safe home.", 0.6),
    Line("pinks", "Not every colour is theirs. | The pinks and purples, | Sherbet makes herself.", 0.5),
    Line("shade", "Scientists think those colours | work like sunscreen | for the algae.", 0.6),
    Line("reef", "All that sugar helped | corals like her build | the Great Barrier Reef.", 0.7),
    Line("warm", "But if the sea | stays too warm, | Sherbet loses her algae.", 0.6),
    Line("white", "The white stone | shows through her. | She's still alive, | but very hungry.", 0.8),
    Line("cool", "If the water cools in time, | the few algae left | inside her can fill | her up again.", 1.0),
    Line("back", "In 2020, scientists watched | corals like her turn white. | Six months later, | nearly all of them | had their colour back.", 1.0),
    Line("end", "So a reef you can see from space | was built with the help | of algae too small to see.", 1.0),
]

# (line_id, word or None, effect, gain, offset): every sound effect, anchored to a word that appears once in its line
SFX = [
    ("hook", "helpers", "bubbles", 0.05, -0.3),
    ("hook", "white", "shimmer", 0.06, -0.2),
    ("sherbet", "Sherbet", "sparkle", 0.08, 0.0),
    ("sherbet", "rice", "pop", 0.05, 0.0),
    ("cup", "mouth", "blip", 0.05, 0.0),
    ("cup", "ring", "ruffle", 0.05, 0.0),
    ("cup", "cup", "click", 0.05, 0.0),
    ("joined", "joined", "pop", 0.05, 0.0),
    ("joined", "coral", "whoosh", 0.04, -0.2),
    ("clear", "see-through", "shimmer", 0.05, 0.0),
    ("butter", "Butter", "sparkle", 0.08, 0.0),
    ("butter", "inside", "bubbles", 0.04, 0.0),
    ("million", "thumbnail", "pop", 0.05, 0.0),
    ("million", "million", "riser", 0.03, -0.2),
    ("sugar", "sunlight", "chime", 0.05, 0.0),
    ("sugar", "Sherbet", "pop", 0.05, 0.0),
    ("sugar", "food", "gulp", 0.06, 0.1),
    ("trade", "home", "pop", 0.05, 0.0),
    ("pinks", "pinks", "shimmer", 0.06, 0.0),
    ("shade", "sunscreen", "whoosh", 0.05, 0.0),
    ("reef", "build", "click", 0.05, 0.0),
    ("reef", "Reef", "chime", 0.05, 0.0),
    ("warm", "warm", "hum", 0.02, 0.0),
    ("warm", "loses", "bubbles", 0.05, 0.0),
    ("white", "shows", "shimmer", 0.04, 0.0),
    ("cool", "cools", "whoosh", 0.05, 0.0),
    ("cool", "fill", "pop", 0.05, 0.0),
    ("cool", "again", "sparkle", 0.08, -0.1),
    ("back", "white", "shimmer", 0.04, 0.0),
    ("back", "colour", "sparkle", 0.06, 0.0),
    ("end", "space", "whoosh", 0.04, 0.0),
    ("end", "small", "chime", 0.06, 0.0),
]
