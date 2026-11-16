# e007 judge report — pass 1 (2026-11-16, render 1)

## Verdict
Factually sound; the story reads clearly in one watch. No wrong claims in the narration or the labels, so **no
re-voice is needed**. Publishable after one fix pass on animation and staging.
Scorecard: Facts 9 · Science visuals 8 · Story clarity 8 · Visual polish 6.5 · UI/UX 8 · Pacing & audio 7 · **Overall 7.5**

## Must fix
1. **[59.73-59.83 s, 63.60-63.80 s] Peanut turns by a horizontal scale flip** (`c.scale(sx)` through zero in `ant()`):
   a flat sliver for two frames, twice. The descent then covers the blade in ~1.0 s and she snaps to horizontal in
   0.2 s. Repeat of the e005 "squashed scale(fx)" lesson. Fix: turn by rotation (pivot round the blade ~0.4 s, legs
   stepping), descent >= 1.3 s, step-off eased over 0.4 s; no ground flip.
2. **[5.25-13.75 s] The hook holds 8.5 s of near-still frame** once she clamps (motion 0.03-0.5 against an episode
   median of 0.93). The per-scene check averaged it away. Fix: blade sway with her riding it, background blades
   moving, a clearly visible push-in over "She isn't hunting. She's waiting."
3. **Three narrated verbs have no action:**
   a. "She can't let go." [54.4-55.9 s; frozen 53.0-56.5 s]: jaws are a 45 px wedge, nothing moves. Tug with the jaw
      pinned, in a closer framing (head >= 300 px wide).
   b. "...a little ant comes with it." + gulp [69.5-72.1 s]: the cow's head is pixel-static; the chew is invisible.
      Make the chew readable and add a swallow on "ant".
   c. "...and goes back to work." [60.9-63.4 s]: she stands nose to nose with the others for 2.5 s. Have her pick
      up a crumb and walk off >= 250 px.

## Should fix
4. Peanut's body is see-through (the blade shows through her gaster in the hero shot; another ant shows through).
   Opaque underpaint in `characters/peanut.py`.
5. [52.5-56.5 s] The night push-in parks Peanut under the caption; frame the head and jaws.
6. [25.5-28.5 s, 42.5-45.3 s] "her brain" points only at the upper lobe; Willow sits by the unlabelled lower knot and
   floats ~20 px clear of it (Martin-Vega 2018: direct contact). Label both; draw her touching; give the label 2 s.
7. [39.9-42.0 s] The "Willow" tag bubble covers the see-through head she is travelling to. Move or drop it; a faint
   see-through strip along the thorax would read as "inside".
8. [73.1-83.8 s] The two still-scene warnings are real. Keep the chew going, ear flick, tail swish; add the missing
   fact as a label on "Willow probably won't make it", e.g. "no cyst to protect her".
9. [73.1-78.7 s] Clover's muzzle reaches x~960, under the right rail.
10. "wood ant" over a black-brown ant: defensible (genus Formica; F. fusca is black) but searches return the red
    F. rufa group. Owner's call; no re-voice either way. (Owner already decided at the cast review: keep Peanut.)

## Nice to have
- Liver lens: one sister has a face, the other is blank. Give both a face.
- The adult's egg tube is red herringbone; the real uterus is dark brown.
- End card: text centred at x=480, plate at x=540; "three animals" but only two shown.
- A far-leg knee pokes out of Peanut's back in the climbing pose.
- [45.8-47.5 s] three ants overlap into one tangle.
- [68.6-69.0 s] the lens leader runs across Clover's face.
- `boing` on "cows" lands on a cow standing still.
- "Their eggs leave" 0.88 s: fine as is.
- facts.md: row 5 (the worm is IN contact with the front of the ganglion; up to three recorded), row 7 ("presumed
  not infective" is Criscione 2020), row 8 (clonemates "often" co-transmitted), row 9/12 (ants detach above 18-20 °C
  in Martin-Vega 2018, beside Merck's < 15 °C).

## What works
Frame 0 thumbnail and the question answered at 66 s; the hedging; the "earlier" flashback; the tints; every scale
change inside a lens; anatomy (antennae, petiole, breathing hole on the right, tongue, liver side, tails, cysts);
cysts popping on "settled"; the cow lowering her head; labels that add facts; -14.0 LUFS, true peak -1.6 dBFS.

## Judge-lessons that repeat
Every narrated beat needs a visual payoff (3a-c) · Don't hold a still frame > 5 s (2) · per-scene motion check
misses stretches inside a scene (suggest a sliding 4 s window) · tag bubble on its subject (7) · turn by structure,
not scale (1) · tiny key actions need a close-up (jaws) · character under the caption band (5).

## Fact-check
Every narrated claim and every on-screen label: Correct (see the table in the judge's hand-back; sources: Merck Vet
Manual, CDC DPDx, Martin-Vega 2018, Criscione 2020, sci.news / WUR 2023). "She's a wood ant": acceptable at genus
level. "beside Peanut's brain": correct as a simplification.

## Could not verify
Audio by ear · the WUR press page returned 404 (8 °C / 36 °C figures not narrated) · full texts of Gasque &
Fredensborg 2023, Criscione 2020, Botnevik 2016 · motion numbers are the judge's own 4 fps scan.
