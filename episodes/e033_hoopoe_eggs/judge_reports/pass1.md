# e033 judge report, pass 1 (Papaya and Cheddar: the bird that paints her eggs)

MP4: `C:\dev-projects\TeenyTinyology\episodes\e033_hoopoe_eggs\out\033-bird-paints-her-eggs_illustrated.mp4` (85.4 s). There are no earlier reports for this episode.

## Verdict
**Not publishable yet; publishable after five picture fixes. No line needs re-voicing.** The narration is careful: every spoken claim holds up, and "they think… helps… how much, they're still learning" is the right strength. Papaya is one of the best animals in the series: walk, probing, crest, belly and egg painting are all believable. What blocks it:
- giant eggs that hover on the back wall
- a head turn where the beak disappears
- the male's crest cut off by a straight edge
- eggs that lose their paint between shots
- one picture that promises more protection than the science (and your own facts.md) allows

## Scorecard (1-10)
Facts 9 · Science visuals 7 · Story clarity 8.5 · Visual polish 7 · UI/UX 8 · Pacing & audio 8 · **Overall 7.5** (about 8.5-9 once the Must fixes are in)

## Must fix (blocks publishing)

1. **[14.0-15.05 s and 62.0-65.3 s] The giant egg floats on the back wall.**
   - Its shadow and the wood crumbs lie on the vertical wall, and a strip of wall shows between them and the floor. It is clear in both shots and lasts 4.3 s in total.
   - Cause: in `s_egg` the shadow is at scene y 1232, and in `s_think` at `EEY + 19*BS` = about 1204, but `FLOOR` is 1400.
   - Fix: put the shadow, egg base and crumbs at about `FLOOR + 15`. That means egg centre about y 1215 in both scenes. Move the `framed()` focus with it, and zoom `s_egg` around the floor contact point so the base stays put. Check that the base stays above the caption (screen y 1360).

2. **[11.55-11.60 s and 39.52-39.57 s] The beak vanishes while she turns her head.**
   - For 2 frames she faces us as a round ball with two eyes, two half-smiles and no beak. In the next or previous frame the beak tip pokes out from behind her breast. It is short, but the beak is what makes her a hoopoe, and it happens twice, the second time on the word "beak".
   - Cause: in `characters/papaya.py`, `draw()`, the branch `front = h.cy > -0.2` paints the beak before the body. `draw_head()` already solves this with `toward = h.sy > 0.5`.
   - Fix: use the same `toward` test in `draw()`. When it is true, skip the early `_draw_bill` and draw the beak plus `_held` after `_head_front`. Then check a 30 fps strip of both turns.

3. **[26.3-27.5 s] The male's open crest is sliced by a vertical straight line.**
   - The left half stands out in front of the hole's rim, the right half stays inside, and the feathers end in a hard edge at about x 915-920 above the hole.
   - Cause: the clip `rectangle(0, 0, DOOR[0]+60, DOOR[1]+34)` in `s_dark`.
   - Fix: let only the beak and caterpillar poke into the room (x < `DOOR[0]-45`) and keep the whole crest inside the hole. Open it to about 0.5 so it fits, or move his head lower and further back.

4. **[22-27 s, 38.5 s, 43.0 to 47.6 s] The eggs go back and forth in colour** (repeat of the e015/e016 lesson "never goes back").
   - At 22-27 s they are already greenish (k = 0.35), while the lens shows her oil still white and no painting has happened.
   - At 38.5 s they are bluer again (k = 0.10).
   - At 43.0 s three eggs carry brown smears. When we return at 47.6 s all seven are clean blue, so the paint we just watched go on is gone.
   - Fix: use k = 0 to 0.10 in `s_dark`. Start `s_colour` with the same three patches as the last frame of `s_paint` (pass `patches=pt` at full strength and let them merge into brown).

5. **[64.0-65.3 s] The picture overclaims.**
   - On "helps protect the chicks", all six germs turn grey and stop, and none gets in. That shows total protection, which facts.md row 16 forbids ("never 'keeps her eggs safe'"). It also contradicts your own test card at 56 s, where two germs are inside the painted egg.
   - Fix: let one or two of the six stay violet and slip through the shell, and weaken only the rest. Keep "simplified".

## Should fix (clearly better)

1. **[65.5-67.4 s] Say the missing half of the first test.**
   - The card shows "stayed blue, more germs got inside" but never says that, per National Geographic, eggs from females kept from their oil were just as likely to hatch. This is the strongest reason scientists are still unsure.
   - The label "more to find out" only echoes the caption. Replace it with the fact: **"in one test, as many hatched without the oil"** (36 px, centred). This keeps the voice and makes the episode fully honest.
   - Source to cite in facts.md: National Geographic (press). The paper's abstract instead reports that the link between bacteria and hatching disappeared.

2. **[70.0-74.7 s] Chick scene.**
   - (a) From about 71.8 s to the cut, the mother's beak tip rests on the second chick's forehead and looks like a stab. Raise or pull back her head (head x about 108 to 80, pitch 0.45 to 0.25) once feeding is over.
   - (b) The lens leader ends exactly on the first chick's beak tip, so the swap seems to happen at its mouth. Aim it where her belly touches the chick's side.
   - (c) Only orange bacteria cross; the green and tan ones stay behind. The evidence leans the other way: the 2026 review names *Peptoniphilus* and *Helcococcus* as dependent on the mother, while the 2014 cross-fostering study found a low mother-to-chick rate and raised mostly *Enterococcus* without her. Let the green and tan ones cross too.
   - (d) The beaks of chicks 3 and 4 cross and read as one odd double beak. Turn chick 4 the other way.

3. **[4.7-5.1 s] The flight starts under the badge.** Her head, then her wing, pass behind the magnifying-glass badge, and she is fully in frame for only about 0.5 s, although the butterfly-like flight is her signature. Start the path lower (y 640 to about 820) and begin the scene about 0.25 s earlier, inside the 0.9 s pause after the hook.

4. **[about 5.82-5.88 s] The landing ghosts.** For 2 frames see-through spread wings lie over the folded-wing bird. The wings have not finished folding when the fade starts. Fold over 5-6 frames, then swap in one frame with no fade. Her legs also stay tiny stubs until the swap, so "feet first" never shows; extend them by about 5.5 s.

5. **[sound] The wing sound plays where nobody flies.** `flap` sits on "bird" (hook) and "hole" (about 12.3 s), where she stands still, while the real flight and landing have none. Move both to the `papaya` line: one at the entry, one at the braking beat just before "Papaya".

6. **[0-1.5 s] Thumbnail label.** Its left end touches the badge (about x 165 against 164), and its right end lies over the dark rim of the nest hole, so "eggs" sits on a busy edge. Move it to screen y of about 480, between the hole and the crest, or lower the hole. It also repeats the first sentence (automatic WARN), which is acceptable for a title.

7. **[3.3-4.6 s] "Stinking" is nearly invisible.** The pale olive wisps vanish against the straw wall, mostly behind her crest. Double their strength, darken the green, and start them left and right of the crest. The wisps at 26 s are better but could also be stronger.

8. **[42.3-43.1 s] The egg painting arrives late.** The stain only shows about 0.4 s before the cut, after "eggs" has been said. Start `g` at the moment the beak touches (`EGGS - 0.25`) and finish by `EGGS + 0.35`.

## Nice to have
- [45.3-45.9 s] Cheddar glides through the air above the oil, then sinks in. She lives in the oil: let her travel inside the film.
- [44.5-47 s] The oil film has small steps and a straight seam at each dent's edges. Draw the film over the dents in one smooth shape.
- [63-65 s] The unborn chick's beak is as long as its head. Hatchlings, and your own chicks at 61 s, have short ones. Halve it.
- [39.6-39.85 s] The small pink gland tip stays on her rump like a pin, then blinks out. Fade it.
- [52.3-53.5 s] Germs swim behind the "simplified" label. Spread their start points away from x 540.
- [57.0-58.2 s] The second test card is nearly still until the powder arrives. Bring the powder in on "other nests".
- Captions: "How much," lasts 0.75 s. Showing "How much, they're still learning." as one line would be better if the caption breaker allows it. "Cheddar gets food" at 0.87 s is fine.

**Automatic checks:** zero ERRORs. I disagree with the "near-dead" warning on `s_test`; it moves well. It is fair only for the first second of `s_hatch`. Loudness (-14.0 LUFS), true peak (-2.2 dB) and silence are all good.

## What works (keep doing this)
- The walk is right: planted feet, real strides, small head movement, body level. The probing (body tipped flat, beak to the ground) is excellent.
- The crest stays flat and opens only at moments, as in life. Wing bars, the single white tail band and butterfly-shaped wings are correct.
- "Openings" go right through the shell and "dents" stop part way. These are two clearly different drawings, which many articles muddle.
- Mint beads, violet germs and brown oil keep their meaning through the whole film.
- The hook frame shows the action half done, and the last line is strong with a good zoom into the living oil.
- Centring is good throughout. Captions and labels stay clear of the app buttons.

## Fact-check table
PubMed and the Granada repository blocked automated reading and I did not go around them. The Granada papers were checked through search extracts of the abstracts, open-access PMC papers and press coverage.

| Claim (as narrated/shown) | Verdict | Source |
|---|---|---|
| Paints her eggs with oil, using her beak, also on the belly | Correct | Martínez-García 2015 abstract extract (agris.fao.org/search/en/records/679bac30969e37f4376fdc8d); PMC8097196 |
| Crest opens like a fan | Correct (erectile crest) | en.wikipedia.org/wiki/Eurasian_hoopoe |
| Pale blue eggs in a tree hole | Correct: "milky blue when laid", bluish-grey in the papers | Wikipedia; Soler 2014, doi.org/10.1007/s00114-014-1201-3 |
| Shells have tiny openings; germs can get in | Correct | PMC6655735, PMC8914949 (found via search) |
| Most birds make feather oil in a pouch above the tail | Correct with "most" | facts.md row 6 (PMC13130528); not separately re-read |
| Hers turns dark brown when nesting | Correct: only breeding females and chicks | PMC13130528; Soler 2008 extract |
| Smells like rotten meat | Correct as a comparison | Wikipedia ("smells like rotting meat") |
| Bacteria make most of the smell | Acceptable: antibiotics significantly cut 7 of 10 compounds, in chicks; authors say "probably responsible" for the smell | PMC2842625 |
| Some, like Cheddar, make germ-killers | Correct | Soler 2008; PMC4249055 (*E. faecalis* had the greatest antibiotic activity) |
| Tiny dents hold the oil; they stop part way | Correct ("do not completely penetrate the shell") | eurekalert.org/news-releases/752723; PMC8097196 |
| Blue eggs soon greenish brown | Correct | Soler 2014; PMC8097196 |
| Oil kept off: eggs stayed blue, more germs inside | Correct; pictured as 9 against 2, so "simplified" is needed | Soler 2014; Martín-Vivaldi 2014 extract (doi 10.1111/1365-2656.12243) |
| Germ-killers broken down: more eggs failed to hatch | Correct: protease raised bacterial growth and hatching failures, not in starlings. The 5 of 6 against 3 of 6 on the card is illustrative, not data | Soler 2008 (doi 10.1111/j.1365-2435.2008.01448.x) |
| They think it helps; how much is still being learned | Correct and well hedged; the picture at 64 s is not (Must 5) | nationalgeographic.com/science/article/the-bird-that-paints-its-eggs-with-bacteria ("just as likely" to hatch; "might take a larger study") |
| Cheddar gets food and a warm home | Acceptable: the secretion and "probably" shed skin layers | PMC13130528 |
| Chicks make smelly oil too, with some bacteria from the mother | Correct with "some"; transmission is mixed | PMC2842625; PMC4249055; doi 10.1007/s00248-017-1125-5 |
| The brown isn't dirt, it's paint, and it's alive | Correct. **Viewers may object:** Wikipedia says the eggs "quickly discolour in the increasingly dirty nest". Soler 2014 settles it: eggs kept from the oil stayed blue, and incubator eggs smeared by hand changed colour. Add this to facts.md and the video description | Soler 2014 |
| End card: *Upupa epops*, *Enterococcus faecalis* | Correct | PMC4249055 |

**Re-voicing: none needed.** After the fixes, check 30 fps strips of 4.4-6.1, 11.3-11.9, 26.2-27.5 and 39.2-39.9 s, plus stills at 14.3, 14.9, 47.6, 63.0, 64.8 and 73.7 s, before the new render.
