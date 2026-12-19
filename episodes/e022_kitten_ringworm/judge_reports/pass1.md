# video-judge report

Judged: `c:\dev-projects\TeenyTinyology\episodes\e022_kitten_ringworm\out\022-ringworm-isnt-a-worm_illustrated.mp4`. This is pass 1: the package has no earlier judge reports. I looked at all 14 contact sheets, sampled full-size frames from the MP4, and ran a frame-difference scan. I could not listen to the audio. Nothing in the project was changed, and my temporary files are deleted.

## Verdict
This is a strong, cute and well-researched episode. The hook is clear, the green glow is a real payoff, and the hedges in the narration hold up. I found no false statement in the narration.

It is not publishable as-is, because two pictures teach the wrong thing:
- The "helps protect everyone at home" shot shows a child cuddling a kitten that is still infected. One of the episode's own sources says not to do this.
- Lime's threads are drawn growing down into living skin, while the label says it only eats the dead part.

Both are drawing fixes with no re-voicing. After them come a visible layer pop in the lamp scene, two cut-off arms at 42.6s, and a fast voice.

## Scorecard (1–10)
| Facts | Science visuals | Story clarity | Visual polish | UI/UX | Pacing & audio | Overall |
|---|---|---|---|---|---|---|
| 9 | 6.5 | 8 | 7 | 8 | 7 | 7.5 |

## Must fix (blocks publishing)
1. **[70.9–73.6s, `s_home`] The protection line shows the risky behaviour.**
   - On "and helps protect everyone at home", the girl holds Peaches in her lap with the patch still half there (`patch=0.55`). Biscuit's nose is on her back, and Mochi sits beside them.
   - International Cat Care, one of the sources in facts.md, says "don't let children interact with infected cats" and to restrict the cat to one easily cleaned room. Merck says to isolate infected pets from other pets until they are clinically cured.
   - With the sound off, this reads as "keep cuddling her".
   - **Fix:** put Peaches on her own in a basket or on clean bedding, behind a low gate or at one side of the frame. Put the girl, Biscuit and Mochi at the other side, all looking at her. The label "dogs can catch it too, so every pet gets a check" still works. Don't just set `patch=0`, because the next shot shows the fur growing back.
   - The earlier cuddle (40.7–42.6s, "People can catch it too") may stay, since it shows how people catch it. Drop the three floating hearts there, which endorse it.

2. **[about 12–23s, `s_lime` and `s_eat`] Lime grows into living skin.**
   - Lime's lower threads run through the flat dead layer and over two rows of plump cells with nuclei (clearest at 17.4s and 22.3s). At 19.9–22.7s the label says "it only eats the dead part".
   - The ABCD guideline says it "cannot colonise deeper parts of the skin or the follicle itself".
   - **Fix:** use `lime.draw(skip=…)` or flatten the lower arms so every thread stays in or above the thin dead layer, or runs along the hair. Do the same for the lenses in the hook (3–5.5s) and for `s_why` (58.4–61.9s).

## Should fix (clearly better)
1. **[19.9–22.9s] The label "above the root" and the picture are slightly off.**
   - The "root" of a hair is everything below the skin. The fungus gets into the hair inside the follicle and grows down, stopping just above the living bulb.
   - The drawing shows threads only from skin level upwards (`low=0.14`).
   - **Fix:** start the threads lower, just above the bulb, and write "it only eats the dead part, never the living bulb". Update row 5 of facts.md, which says "none in the root, as in the sources".

2. **[54.63 to 54.70s, `exam()`] Layer pop at the key moment.**
   - While the lamp rises, Peaches is drawn in front of the vet's arm. When `arrive` reaches 1 she jumps behind it in one frame. Her right ear vanishes, the sleeve cuts across her cheek, and the lamp covers her left ear tip.
   - This continues to 58.4s and repeats with the black kitten at 61.8–63.5s.
   - **Fix:** keep one drawing order throughout. Move the lamp higher and further right (about 80–100 px) so the sleeve, hand and lamp all clear her head.

3. **[42.58–42.7s, `s_arms`] Two cut-off arms.**
   - The shot opens on two forearms ending in square, outlined stumps with no hands. The slide starts too far in for about 4 frames.
   - No hand is seen in the whole 5.8 s scene, so at 43–48s the shapes barely read as arms.
   - **Fix:** best is to draw simple hands and keep them in frame. At minimum, extend the shape past the frame for the whole slide.

4. **[46.3–48.2s] The caption sits on the payoff.** The bottom edge of the ring on the darker arm touches the caption bubble at "and that leaves a ring". Move both arms up about 90 px, or push in less than 1.36.

5. **[37.2–40.7s] "Kittens catch it…" never shows anyone catching it.**
   - Both kittens already have patches when the hairs cross from the black kitten to Peaches. She also has her patch on the blanket.
   - This is a repeat of "every narrated beat needs a visual payoff".
   - **Fix:** draw Peaches with `patch=0` until the hairs land, then let the patch appear. Or use an unmarked kitten in the blanket shot.

6. **[68.9–70.9s] "Treatment" is shown as an ordinary bubble bath.**
   - A viewer could conclude that shampoo cures it. International Cat Care says a combination of medicine by mouth and treatment on the skin is used in most cases.
   - This shot has no label. Add "medicine, plus special washes", or place a small medicine bottle beside the tub. Give no doses.

7. **[whole video] The voice is fast.**
   - There are 213 words in about 75 s, so about 169 words per minute even with the pauses. The check measured 194 while talking, and the target is 140–150.
   - Seven labels of 6–9 words also compete with the captions, and three captions are under 0.9 s: "It's a fungus", "Some of her hairs", "the bald patch".
   - **Fix:** the cheapest option is slightly longer pauses after "snap", "a ring" and "apple green", plus merging those short captions by removing the `|`. A slower re-voice would be better. approvals.json notes that nobody has listened to this narration, so it should be heard once.

8. **[63.53s] Harsh flash mid-sentence.**
   - The cut from the near-black room to the bright clinic is the biggest jump in the film. The mean grey change is 114, and the next largest is 32.
   - **Fix:** bring the lights up over about 0.3 s at the end of `s_dark` with a click, then cut.

9. **[63.5–66.6s and 68.9–70.9s] The gloved hands are weak.**
   - A tiny mitten with three stubby fingers sits on a huge flat plank of a sleeve. It only touches the tweezers, and the sleeve shifts from cream to pink-brown.
   - The episode already has a good joined arm and gripping hand (`vet_arm` and `fist`). Use them here, and make the hand about 1.5 times bigger.

10. **[73.5–75.0s] "Three months later" over an unchanged patch.**
    - At "later" the patch is still almost fully bald, with nothing to show that time has passed.
    - Start with the patch half grown, or reuse the wall calendar (three page flips).

11. **[31.5–34.5s] The calendar runs a full year while Peaches sits there as the same ten-week-old kitten with a patch.** It reads as if she was ill for a year. After she scratches, let her walk off, or push in to the blanket, the lens and the calendar only.

## Nice to have
- **[4–5.9s]** The growing hook lens covers Peaches' front legs and touches her chin. This goes against the episode's own note in `lessons_new.md`. Move it about 60 px right and 40 px down.
- **[54.9–63.5s]** The lamp's lit face points at the viewer, not at the kitten. Tilt it, or add a soft cone of violet light falling on her head.
- **[2.2s, 8.7s, 35–39s]** Faint outlines of the raised leg or shoulder show through her body as a pale circle when she scratches, bats or kneads.
- **[22.4–22.7s]** The broken hair falls down through the skin. Let it land on the surface or leave sideways.
- **[34.6–38.7s]** Mochi's half-closed eyes read as grumpy. Her body is cut by the frame edge, and her cream chest merges with Peaches' face. Open her eyes and move her back and up.
- **[40.7s and 70.9s]** The girl's eyebrows slant like a scheming look, and her sleeves look like pasted-on patches. Raise the inner ends of the brows and hide the sleeve seams.
- **[77.3–77.9s]** The pounce, the liveliest move in the film, has no sound. Add a soft boing or landing anchored to "again" with an offset. A quiet water sound in the bath would help too.
- **[66.5–68.9s]** The black kitten passes six months but barely grows.

**The automatic warnings**
- There are no ERRORs.
- "Still scene" is fair for `s_arms`; hands would help.
- `s_name` (strike-through), `s_test` and `s_end` look fine by eye.

## What works (keep doing this)
- The frame-0 idea is instant: kitten scratching, worm in the lens, red X. The cover is just as clear.
- Peaches is the best new animal rig in a while. Her trot, bat, crouch and pounce are all lively and on-model.
- Careful science staging: spores outside and threads inside the hair, only the hair glowing, one hair left dark for "some", and spore size matching the hair.
- Showing the ring on light and dark skin is accurate and rare in popular videos.
- "Not every case lights up", with a second kitten who doesn't glow, avoids the usual myth.
- The struck-out "worm" on the old page is simple and funny, and it works with the sound off.
- The ending is calm, with no question, and the plain-language vet line on the end card is good.

## Fact-check table
| Claim (as narrated/shown) | Verdict | Source |
|---|---|---|
| Ringworm is a fungus, not a worm | Correct | CDC https://www.cdc.gov/ringworm/about/index.html |
| Lives on skin and hair | Correct (nails too) | ABCD https://www.abcdcatsvets.org/guideline-for-dermatophytosis/ |
| Threads grow into hairs and feed on them until they snap | Correct | ABCD |
| Picture: threads among living skin cells | **Wrong** | ABCD: "cannot colonise deeper parts of the skin or the follicle itself" |
| "only eats the dead part, above the root" | Imprecise: it grows down inside the follicle to just above the bulb | https://link.springer.com/doi/10.1007/s12281-019-00366-2 (search excerpt only; confirm before rewriting row 5) |
| Coat of spores around infected hairs | Correct | ABCD |
| Each spore about 3 thousandths of a millimetre | Plausible; I could not confirm the size either. Keep "about" | facts.md row 6 |
| Last a year or more in a dry home; die sooner in damp | Correct | ABCD (12 months or more; short-lived in humidity). International Cat Care (up to two years) https://icatcare.org/articles/ringworm-in-cats |
| Kittens catch it more often; defences may still be growing | Correct, well hedged | ABCD, International Cat Care |
| From another cat, "or even" an old blanket | Correct; "even" is the right weight | https://pmc.ncbi.nlm.nih.gov/articles/PMC7560770 |
| Red on light skin, brown or grey on darker skin | Correct | CDC |
| Spreads outwards while the middle heals, leaving a ring | Standard description; the CDC page I opened confirms only the ring shape | CDC |
| The word is about 600 years old | Correct (early 1400s) | https://www.merriam-webster.com/dictionary/ringworm , https://dsl.ac.uk/entry/dost/ringworme |
| "Worm" is a very old mistake | Acceptable; the belief in a real worm is only weakly sourced | Etymonline (search excerpt only) |
| Some hairs shine apple green under the lamp | Correct | Merck https://www.merckvetmanual.com/integumentary-system/dermatophytosis/dermatophytosis-in-dogs-and-cats |
| The glow is inside the hair; spores don't glow | Hair-shaft glow confirmed; the spore part rests on facts.md row 15 | PMC7560770 |
| Not every case lights up | Correct (ABCD about 50% of strains; Merck 91–100% of untreated animals) | ABCD, Merck |
| Big rough spores in a lab dish | Not re-checked this pass | facts.md row 18 |
| Most healthy cats get over it; treatment is quicker and protects others | Correct | ABCD (1–3 months), Merck |
| Picture: child cuddling a still-infected kitten on the "protect" line | **Contradicts advice** | International Cat Care: "don't let children interact with infected cats" |
| Dogs can catch it; every pet gets a check | Correct | ABCD, International Cat Care |
| Fur back after three months | Reasonable (infection resolves in 6–12 weeks) | Merck |
| End card: *Microsporum canis*, behind most ringworm in cats | Not re-checked; facts.md cites ABCD for more than 90% | facts.md row 3 |

## Lessons worth adding to `docs/judge-lessons.md`
- Check health pictures against the safety advice in our own sources, not only the spoken line.
- A fungus or parasite drawn over a cutaway must stay in the layer it really lives in.
- If a drawing order depends on a progress value, check the frame where it flips.
- An object that slides in must not show its unfinished end on the first frame of the shot.
