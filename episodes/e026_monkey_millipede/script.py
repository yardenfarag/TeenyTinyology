"""Episode 026 narration: Coconut (wedge-capped capuchin), Licorice (millipede) and Poppy (mosquito).

Pauses are seconds of silence after each line. "|" marks a caption break (never spoken).
Load-bearing hedges from facts.md:
  - "may be his bug spray" (row 14): the repellent idea is the researchers' explanation, not proven on wild monkeys
  - "may make more liquid flow" (row 7): the authors wonder about this, they did not test it
  - "fewer landed, fewer fed" (rows 10, 11): a lab test over warm blood, with another mosquito species, no monkeys in it
  - "have only been seen doing this in the rainy season" (row 12): this group, over several study years
  - "rain may bring out the millipedes too" (row 13): the authors' own other explanation
  - "many don't survive" (row 9): 11 of the 15 millipedes the team collected were dead; Licorice is one of the four
"""
from engine.voice import Line

SCRIPT = [
    # ---- hook
    Line("hook", "This monkey is rubbing | a millipede all over himself.", 0.4),
    Line("spray", "It may be his bug spray.", 0.9),

    # ---- Coconut's problem
    Line("coconut", "This is Coconut. | He's a capuchin monkey.", 0.6),
    Line("rain", "In the rainy season, | his forest floods, | and mosquitoes bite | day and night.", 0.7),
    Line("poppy", "This is Poppy. | She's a mosquito.", 0.8),

    # ---- Licorice's defence
    Line("licorice", "This is Licorice. | She's a millipede.", 0.6),
    Line("ooze", "If something grabs her, | she curls up, | and a dark liquid | oozes from her sides.", 0.5),
    Line("taste", "It tastes horrible, | so most animals keep away.", 0.8),

    # ---- the turn: he wants it
    Line("pick", "But Coconut picks her up.", 0.8),
    Line("mouth", "First he puts her in his mouth, | which may make more | liquid flow.", 0.5),
    Line("rub", "Then he rubs her | along his back, | and through the rest of his fur.", 0.8),
    Line("share", "Soon, others want some too. | Up to four monkeys | have shared one millipede.", 1.0),

    # ---- what we know
    Line("lab", "In a lab, scientists tested | the chemicals in that liquid | on hungry mosquitoes.", 0.5),
    Line("fewer", "Fewer of them landed, | and fewer of them fed.", 0.8),
    Line("only", "And these monkeys | have only been seen | doing this in the rainy season.", 0.6),
    Line("proof", "It isn't proof, though. | Rain may bring out | the millipedes too.", 0.9),
    Line("harm", "The liquid can burn | people's skin and eyes, | so please don't copy him.", 0.9),

    # ---- the end
    Line("done", "Many of the millipedes | don't survive the rubbing.", 0.6),
    Line("walk", "Licorice does. | She uncurls, | and walks away.", 0.7, take=1),
    Line("end", "And with luck, | Coconut gets fewer bites tonight.", 1.4),
]

# (line_id, word or None, effect, gain, offset): every sound effect, anchored to a word that appears once in its line
SFX = [
    ("hook", "rubbing", "ruffle", 0.07, 0.0),
    ("hook", "himself", "ruffle", 0.06, 0.0),
    ("spray", "spray", "boing", 0.04, 0.0),
    ("coconut", "Coconut", "sparkle", 0.08, 0.0),
    ("rain", "rainy", "bubbles", 0.03, 0.0),
    ("rain", "floods", "splash", 0.045, 0.0),
    ("rain", "bite", "whine", 0.04, 0.0),
    ("poppy", "Poppy", "whine", 0.05, -0.1),
    ("licorice", "Licorice", "sparkle", 0.08, 0.0),
    ("ooze", "grabs", "blip", 0.045, 0.0),
    ("ooze", "curls", "boing", 0.04, 0.0),
    ("ooze", "oozes", "bubbles", 0.04, 0.0),
    ("taste", "away", "whoosh", 0.045, 0.0),
    ("pick", "picks", "pop", 0.06, 0.0),
    ("mouth", "mouth", "slurp", 0.05, 0.0),
    ("mouth", "flow", "bubbles", 0.04, 0.0),
    ("rub", "rubs", "ruffle", 0.07, 0.0),
    ("rub", "back", "ruffle", 0.06, 0.0),
    ("rub", "fur", "ruffle", 0.06, 0.0),
    ("share", "others", "boing", 0.045, 0.0),
    ("share", "four", "ruffle", 0.06, 0.0),
    ("lab", "tested", "click", 0.05, 0.0),
    ("lab", "mosquitoes", "whine", 0.035, 0.0),
    ("fewer", "landed", "tick", 0.05, 0.0),
    ("fewer", "fed", "tick", 0.05, 0.0),
    ("only", "only", "chime", 0.045, 0.0),
    ("proof", "Rain", "bubbles", 0.03, 0.0),
    ("proof", "millipedes", "footsteps", 0.03, 0.0),
    ("harm", "burn", "blip", 0.04, 0.0),
    ("walk", "uncurls", "shimmer", 0.05, 0.0),
    ("walk", "walks", "footsteps", 0.035, 0.0),
    ("end", "luck", "chime", 0.06, 0.0),
    ("end", "tonight", "chirp", 0.03, 0.0),
]
