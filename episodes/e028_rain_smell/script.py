"""Episode 028 narration. Pauses are seconds of silence after each line. "|" marks a caption break."""
from engine.voice import Line

SCRIPT = [
    Line("hook", "...", 0.9),
]

# (line_id, word or None, effect, gain, offset) — every sound effect, anchored to a word
SFX = [
]
