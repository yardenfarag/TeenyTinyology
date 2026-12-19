"""Episode 020 narration. Pauses are seconds of silence after each line. "|" marks a caption break.

What each line tells the viewer that no earlier line did:
  hook    a plant can do this to a cat                     chew    she damages the leaf: 20 times more scent
  mochi   who she is, which plant it is                    japan   who tested it, and on which plant
  sniff, lick, bite   how it starts, one step at a time                                    fewer   what they found
  rub     what she does next, with which parts of her      why     what is not settled
  roll    the roll itself                                  ten     how long it lasts
  good    why it feels good                                close   where that leaves the two of them
  third   not every cat does this          
  oil     the turn: something sticks to her fur
  poppy   who is coming, and what she wants
  turns   what the scent does to a mosquito
"""
from engine.voice import Line

SCRIPT = [
    Line("hook", "One sniff of this plant can turn a calm cat upside down.", 0.8, take=2),
    Line("mochi", "This is Mochi. She's a cat, and the plant is called catnip.", 0.5),
    Line("sniff", "She sniffs the leaves.", 0.45),
    Line("lick", "She licks them.", 0.5),
    Line("bite", "And she chews a little.", 0.5),
    Line("rub", "Then she rubs them| with her chin,| and with both cheeks.", 0.5),
    Line("roll", "And down she goes.", 1.7),
    Line("good", "The scent seems to set off her body's own feel-good chemicals.", 0.7, take=1),
    Line("third", "About one cat in three hardly reacts to it at all.", 0.8),
    Line("oil", "But as Mochi rolls,| oil from the leaves| gets into her fur.", 0.7),
    Line("poppy", "This is Poppy. She's a mosquito, and she needs blood to make her eggs.", 0.6),
    Line("turns", "The scent that Mochi loves is irritating to mosquitoes. Poppy turns away.", 1.0),
    Line("chew", "Chewing helps, too. A damaged leaf gives off about twenty times more scent.", 0.7),
    Line("japan", "Scientists in Japan tested cats with silver vine, a plant with the same effect.", 0.5),
    Line("fewer", "Fewer mosquitoes landed on the cats that had rubbed against it.", 0.9),
    Line("why", "That may be why cats began doing this, long ago, but it hasn't been proved.", 0.8),
    Line("ten", "After about ten minutes, Mochi has had enough.", 0.5),
    Line("close", "For now, she smells lovely to herself, and irritating to Poppy.", 0.8),
]

# (line_id, word or None, effect, gain, offset) — every sound effect, anchored to a word
SFX = [
    ("hook", "upside", "boing", 0.14, 0.0),
    ("mochi", "Mochi", "pop", 0.18, -0.1),
    ("sniff", "sniffs", "ruffle", 0.12, 0.15),
    ("lick", "licks", "slurp", 0.12, 0.1),
    ("bite", "chews", "crunch", 0.10, 0.1),
    ("rub", "rubs", "ruffle", 0.14, 0.1),
    ("rub", "cheeks", "ruffle", 0.13, -0.1),
    ("roll", "goes", "whoosh", 0.14, -0.15),
    ("roll", "goes", "ruffle", 0.18, 0.45),
    ("roll", "goes", "purr", 0.03, 0.8),
    ("good", "feel-good", "sparkle", 0.14, 0.0),
    ("third", "hardly", "tick", 0.16, 0.0),
    ("oil", "rolls", "ruffle", 0.13, -0.1),
    ("oil", "gets", "shimmer", 0.12, 0.0),
    ("poppy", "Poppy", "whine", 0.10, -0.7),
    ("poppy", "eggs", "pop", 0.12, 0.0),
    ("turns", "irritating", "boing", 0.10, 0.0),
    ("turns", "turns", "whine", 0.09, 0.0),
    ("chew", "Chewing", "crunch", 0.12, 0.0),
    ("chew", "twenty", "shimmer", 0.14, 0.0),
    ("japan", "silver", "pop", 0.14, -0.1),
    ("fewer", "Fewer", "whine", 0.05, -0.2),
    ("fewer", "rubbed", "sparkle", 0.10, 0.0),
    ("why", "long", "shimmer", 0.10, 0.0),
    ("ten", "enough", "ruffle", 0.12, 0.1),
    ("close", "lovely", "sparkle", 0.12, 0.0),
    ("close", "irritating", "whine", 0.07, 0.0),
]
