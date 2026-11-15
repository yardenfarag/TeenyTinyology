"""Episode 006 narration — Sprout & Sprinkle (hummingbird flower mites ride in a hummingbird's nose: phoresy).

Pauses are seconds of silence after each line. "|" marks a caption break (never spoken).
Every claim is checked in facts.md; the hedges there are load-bearing:
  - static electricity: a 2025 LAB result -> "scientists think … may help" (never "pulls them")
  - picking the right flower: contested -> "somehow, she can tell" (never "by smell")
  - "about a day" for a firebush flower (informal source); "just a few seconds" (no number)
  - never "fastest runner", never "only this hummingbird", never "every mite sticks to one flower"
Scientific names go on the END CARD only, never in narration or captions (owner, e006). "Phoresy" is spoken.
"""
from engine.voice import Line

SCRIPT = [
    # ---- hook
    Line("hook", "This hummingbird has passengers. | And they're riding... in his nose.", 0.9),

    # ---- meet Sprout and the flower
    Line("sprout", "This is Sprout. | He's a rufous-tailed hummingbird.", 0.5),
    Line("flower", "He drinks nectar from firebush flowers.", 0.6),

    # ---- meet Sprinkle
    Line("sprinkle", "And inside this flower | lives Sprinkle. | She's a hummingbird flower mite.", 0.5),
    Line("size", "About half a millimetre long.", 0.8),
    Line("home", "This flower is her whole world. | She eats its nectar and pollen... | and lays her eggs here.", 0.8),

    # ---- the problem
    Line("problem", "There's just one problem. | A firebush flower lasts only about a day.", 0.6),
    Line("fly", "And a mite can't fly.", 0.9),
    Line("ride", "She needs a ride.", 0.4),
    Line("arrive", "", 1.3, sfx="hum"),

    # ---- boarding
    Line("dip", "When Sprout dips his beak | in to drink, | Sprinkle has just a few seconds.", 0.4),
    Line("run", "She dashes up his beak... | and climbs into his nostril.", 0.8),
    Line("static", "Scientists think static electricity from the bird | may even help mites leap aboard.", 0.9),

    # ---- the ride
    Line("phoresy", "Riding along like this is called phoresy. | It comes from the Greek for \"being carried.\"", 0.9),
    Line("harmless", "The mites don't hurt Sprout. | They just ride.", 0.6),

    # ---- the right stop
    Line("stops", "Sprout visits all kinds of flowers. | But Sprinkle waits... | for a firebush.", 0.6),
    Line("know", "Somehow, she can tell | when they've arrived.", 0.5),
    Line("off", "She hurries back down Sprout's beak... | and into a brand-new flower.", 0.8),

    # ---- the cycle
    Line("eggs", "Here, she'll lay her eggs.", 0.6),
    Line("cycle", "Tomorrow, this flower will fade too... | and another hummingbird will come by.", 1.4),
]

# Sound effects anchored to the narration: (line id, word in that line or None = line start, effect, gain, offset s).
# Never anchor to a word that appears twice in its line. Filled in for the narration preview.
SFX = [
    ("hook", "passengers", "sparkle", 0.07, 0.0),
    ("hook", "nose", "blip", 0.08, 0.0),
    ("sprout", "Sprout", "chirp", 0.06, 0.0),
    ("flower", "nectar", "slurp", 0.06, 0.0),
    ("sprinkle", "Sprinkle", "sparkle", 0.08, 0.0),
    ("size", "millimetre", "pop", 0.06, 0.0),
    ("home", "pollen", "tick", 0.06, 0.0),
    ("home", "eggs", "pop", 0.07, 0.0),
    ("ride", "ride", "chime", 0.07, 0.1),
    ("dip", "dips", "slurp", 0.06, 0.0),
    ("dip", "seconds", "tick", 0.06, 0.0),
    ("run", "dashes", "footsteps", 0.05, 0.0),
    ("run", "nostril", "pop", 0.07, 0.0),
    ("static", "electricity", "shimmer", 0.05, 0.0),
    ("static", "leap", "boing", 0.06, 0.0),
    ("phoresy", "phoresy", "sparkle", 0.08, 0.0),
    ("harmless", "ride", "whoosh", 0.04, 0.0),
    ("stops", "flowers", "whoosh", 0.05, 0.0),
    ("stops", "firebush", "chime", 0.07, 0.0),
    ("know", "arrived", "blip", 0.07, 0.0),
    ("off", "hurries", "footsteps", 0.05, 0.0),
    ("off", "flower", "pop", 0.07, 0.0),
    ("eggs", "eggs", "pop", 0.07, 0.0),
    ("cycle", "fade", "shimmer", 0.04, 0.0),
    ("cycle", "hummingbird", "hum", 0.12, 0.0),
]
