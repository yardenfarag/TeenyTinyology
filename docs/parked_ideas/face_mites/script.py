"""Episode 008 narration — Bean (a face mite, Demodex folliculorum) living on "you".

Pauses are seconds of silence after each line. "|" marks a caption break (never spoken).
Hedges from facts.md that are load-bearing:
  - "almost every grown-up" (never "everyone": teens/kids not all)
  - sleep hormone: "scientists think"
  - origin: "most likely from your mum" (route not narrated)
  - becoming part of us: "scientists think … may"
  - never "bug"/"insect", no "no anus" myth, no medical talk
Scientific name on the END CARD only.
"""
from engine.voice import Line

SCRIPT = [
    # ---- hook
    Line("hook", "Right now, | on your face, | someone is asleep.", 0.5),
    Line("lash", "Head down... | in one of your eyelashes.", 0.9),

    # ---- meet Bean
    Line("bean", "This is Bean. | She's a face mite.", 0.5),
    Line("tiny", "Several of her could fit | on the head of a pin.", 0.6),
    Line("everyone", "And almost every grown-up | has face mites.", 0.5),
    Line("harmless", "Don't worry. | For most people, | they're harmless.", 0.9),

    # ---- her day
    Line("home", "Bean lives in a tiny hair pore, | upside down.", 0.4),
    Line("eats", "She eats the oil your skin makes.", 0.5),
    Line("day", "And all day long, | she stays tucked in.", 0.9),

    # ---- the night
    Line("turn", "But at night, | while you sleep...", 0.4),
    Line("out", "she climbs out.", 0.6),
    Line("mate", "She's looking for a mate.", 0.5),
    Line("slow", "She walks very slowly | across your skin, | in the dark.", 0.4),
    Line("daylight", "Daylight isn't good for her.", 0.6),
    Line("hormone", "And scientists think | she uses your sleep hormone | to keep going all night.", 1.0),
    Line("back", "Before morning, | she crawls into a pore again, | and lays her eggs.", 0.5),
    Line("weeks", "In about two weeks, | her babies are doing the same.", 0.9),

    # ---- where yours came from + the twist
    Line("where", "So where did yours come from?", 0.5),
    Line("mum", "Most likely, | from your mum, | when you were a baby.", 1.0),
    Line("strange", "And here's the strange part.", 0.5),
    Line("genes", "Face mites have lived on us for so long | they've lost genes they don't need.", 0.5),
    Line("part", "Scientists think | they may be slowly | becoming part of us.", 1.0),

    # ---- close
    Line("tonight", "So tonight, | when you fall asleep...", 0.4),
    Line("wakes", "Bean wakes up.", 1.4),
]

# (line_id, word or None, effect, gain, offset) — every sound effect, anchored to a word
# Filled in at the narration-preview stage.
SFX = [
]
