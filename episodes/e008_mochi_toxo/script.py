"""Episode 008 narration — Crumb, Cashew & Mochi (Toxoplasma gondii: cat -> mouse -> cat).

Pauses are seconds of silence after each line. "|" marks a caption break (never spoken).
Hedges from facts.md that are load-bearing:
  - the classic "brave around cats" story is told as what scientists THOUGHT; newer studies: fear of almost everything
  - steering vs side effect: "still a mystery" (NO questions anywhere: owner, e008)
  - chimps "seem drawn to"; hyena cubs "wander closer" (observational)
  - people: "lots of people", no number, no health talk; personality links = "some studies link it" + "other big
    studies found no difference" + "nobody knows for sure" (the studies/driving/nodiff/unknown lines must stay together)
Scientific names on the END CARD only, except "Toxoplasma" (owner asked to name it early, e008; it is the
name the public knows). Copies vs babies: asexual copies in many warm-blooded animals, sexual stage only in cats.
"""
from engine.voice import Line

SCRIPT = [
    # ---- hook (cliffhanger, paid off on screen at the end)
    Line("hook", "This mouse is walking | straight up to a cat.", 0.4),
    Line("scared", "And she isn't scared at all.", 1.0),

    # ---- meet Crumb, meet Cashew
    Line("crumb", "This is Crumb. | She's a house mouse.", 0.5),
    Line("normal", "Normally, one sniff of a cat, | and she'd be gone.", 0.8),
    Line("changed", "But something inside Crumb | has changed.", 0.8),
    Line("cashew", "This is Cashew. | She's a parasite called | Toxoplasma, just a single cell.", 0.5),
    Line("brain", "And she lives in Crumb's brain.", 1.0),

    # ---- how she got there
    Line("soil", "Crumb picked her up | nibbling in the garden, | where a cat had been.", 0.5),
    Line("cysts", "Cashew made copies of herself, and they settled down in tiny cysts.", 0.8),

    # ---- the change
    Line("brave", "Since then, | Crumb has become bold.", 0.4),
    Line("smell", "Even the smell of a cat | doesn't scare her anymore.", 1.0),

    # ---- why, and the honest twist
    Line("thing", "Here's the thing.", 0.3),
    Line("finish", "Cashew can make copies of herself in lots of animals.", 0.4),
    Line("babies", "But she can only have babies | inside a cat.", 0.5),
    Line("mochi", "This is Mochi. | She's a cat.", 0.6),
    Line("catch", "And a brave mouse | is much easier to catch.", 0.8),
    Line("thought", "That's what scientists used to think Cashew was up to.", 0.6),
    Line("newer", "But newer studies found | infected mice lose their fear | of almost everything, | not just cats.", 0.6),
    Line("mystery", "Whether Cashew does it on purpose, or it's just a side effect, is still a mystery.", 1.0),

    # ---- bigger than mice
    Line("chimps", "Infected chimpanzees seem drawn to the smell of leopards.", 0.5),
    Line("hyenas", "And infected hyena cubs | wander closer to lions.", 0.8),

    # ---- people (these four lines stay together)
    Line("people", "Lots of people carry Toxoplasma too. | Most never notice.", 0.6),
    Line("studies", "Some studies link it | to more risk-taking,", 0.3),
    Line("driving", "like more car accidents, | or starting your own business.", 0.6),
    Line("nodiff", "Other big studies | found no difference at all.", 0.5),
    Line("unknown", "For now, nobody knows for sure.", 1.0),

    # ---- close (calm, on the story)
    Line("end", "Too small to see... | yet it reaches mice, | chimpanzees, hyenas... | and maybe even you.", 1.4),
]

# (line_id, word or None, effect, gain, offset) — every sound effect, anchored to a word
# Never anchor to a word that appears twice in its line.
SFX = [
    ("hook", "walking", "footsteps", 0.04, 0.0),
    ("scared", "all", "shimmer", 0.04, 0.0),
    ("crumb", "Crumb", "sparkle", 0.08, 0.0),
    ("normal", "gone", "whoosh", 0.05, 0.0),
    ("changed", "changed", "shimmer", 0.05, 0.0),
    ("cashew", "Cashew", "sparkle", 0.08, 0.0),
    ("brain", "brain", "blip", 0.07, 0.0),
    ("soil", "nibbling", "crunch", 0.035, 0.0),
    ("cysts", "copies", "pop", 0.06, 0.0),
    ("cysts", "cysts", "sparkle", 0.04, 0.0),
    ("brave", "bold", "boing", 0.05, 0.0),
    ("smell", "anymore", "chime", 0.05, 0.0),
    ("thing", "thing", "tick", 0.05, 0.0),
    ("babies", "babies", "chime", 0.05, 0.0),
    ("mochi", "Mochi", "purr", 0.02, 0.0),          # 0.05 pushed the mix to +3.6 dBFS (render 1)
    ("catch", "catch", "tick", 0.05, 0.0),
    ("thought", "think", "whoosh", 0.04, 0.0),
    ("newer", "everything", "shimmer", 0.04, 0.0),
    ("mystery", "mystery", "chime", 0.05, 0.0),
    ("chimps", "leopards", "shimmer", 0.04, 0.0),
    ("hyenas", "lions", "footsteps", 0.04, 0.0),
    ("people", "notice", "sparkle", 0.05, 0.0),
    ("driving", "business", "click", 0.05, 0.0),
    ("nodiff", "difference", "blip", 0.05, 0.0),
    ("unknown", "sure", "shimmer", 0.04, 0.0),
    ("end", "see", "sparkle", 0.06, 0.0),
    ("end", "you", "chime", 0.07, 0.0),
]
