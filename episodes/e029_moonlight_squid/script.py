"""Episode 029 narration: Dumpling (Hawaiian bobtail squid) and Twinkle (glowing bacterium). Script approved by the owner 2026-12-19.

Pauses are seconds of silence after each line. "|" marks a caption break (never spoken).
Hedges: "Scientists think" for the hiding (row 6); "most of them" at dawn (row 9); glow follows, never "matches exactly" (row 5).
"""
from engine.voice import Line

SCRIPT = [
    Line("hook", "This little squid hides | by turning on a light.", 0.9),
    Line("dumpling", "This is Dumpling. | She's a bobtail squid, | shorter than your thumb.", 0.6),
    Line("day", "All day, | she stays buried in the sand.", 0.5),
    Line("night", "At night, she comes out | to hunt shrimp.", 0.7),
    Line("problem", "There's just one problem. | Against the moonlight, | she's a dark shape, | easy to see from below.", 1.0),
    Line("twinkle", "This is Twinkle. | She's a bacterium, | and she can glow.", 0.6),
    Line("pocket", "Dumpling keeps millions | like her in a pocket | in her belly.", 0.6),
    Line("crowd", "Alone, Twinkle stays dark. | Packed together, | they all light up.", 0.9),
    Line("down", "Their glow shines down, | just like the moonlight. | And the dark shape | fades away.", 1.0),
    Line("ink", "If it's too bright, | Dumpling uses her ink | like a curtain.", 0.7),
    Line("test", "Scientists made the light above | brighter and darker. | The squid's glow | went up and down with it.", 0.7),
    Line("think", "They think it hides her | from hungry fish below.", 0.7),
    Line("trade", "And Twinkle gets food | and a safe home.", 0.8),
    Line("born", "But Dumpling wasn't born | with her light. | She hatched dark, | and the first few bacteria | came in from the sea.", 0.7),
    Line("dawn", "Every morning, | she pushes most of them | back out.", 0.6),
    Line("grow", "The ones that stay | grow all day.", 0.6),
    Line("end", "And by night, | Dumpling is wearing | her own bit of moonlight again.", 1.0),
]

# (line_id, word or None, effect, gain, offset): every sound effect, anchored to a word that appears once in its line
SFX = [
    ("hook", "squid", "bubbles", 0.05, -0.3),
    ("hook", "light", "shimmer", 0.07, 0.0),
    ("dumpling", "Dumpling", "sparkle", 0.08, 0.0),
    ("dumpling", "thumb", "pop", 0.05, 0.0),
    ("day", "buried", "ruffle", 0.06, 0.0),
    ("night", "comes", "whoosh", 0.05, 0.0),
    ("night", "shrimp", "boing", 0.05, 0.1),
    ("problem", "dark", "hum", 0.02, 0.0),
    ("twinkle", "Twinkle", "sparkle", 0.08, 0.0),
    ("twinkle", "glow", "chime", 0.05, 0.1),
    ("pocket", "pocket", "pop", 0.05, 0.0),
    ("crowd", "dark", "pop", 0.04, 0.0),
    ("crowd", "light", "shimmer", 0.08, 0.0),
    ("down", "shines", "whoosh", 0.04, 0.0),
    ("down", "fades", "shimmer", 0.05, 0.0),
    ("ink", "curtain", "whoosh", 0.05, -0.1),
    ("test", "brighter", "blip", 0.05, 0.0),
    ("test", "up", "riser", 0.03, 0.0),
    ("think", "fish", "bubbles", 0.04, 0.0),
    ("trade", "food", "gulp", 0.06, 0.1),
    ("trade", "home", "pop", 0.05, 0.1),
    ("born", "dark", "pop", 0.04, 0.0),
    ("born", "came", "bubbles", 0.04, 0.0),
    ("dawn", "pushes", "whoosh", 0.05, 0.1),
    ("grow", "grow", "pop", 0.04, 0.0),
    ("end", "moonlight", "shimmer", 0.07, 0.0),
]
