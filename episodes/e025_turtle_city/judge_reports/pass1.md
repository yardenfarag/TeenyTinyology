# e025 video-judge, pass 1

## Verdict
Pass 1 of e025; there are no earlier reports. I used the review packet already in the folder (built 14:08–14:09, after the 14:05 MP4) and checked full-size frames from the MP4.

This is a strong episode. The story is clear, the hedging is honest, the numbers match the paper, and the turtle is one of the best-built characters in the series. The dot count (43–50 s) makes 146,000 believable. **It can be published after two small fixes:**
- The scientist's arm is see-through and does not line up with its hand for about 4 s.
- The "a day later" lens shows animals swimming through clear water and arriving on a turtle that is lying on a dry beach.

Neither fix needs re-voicing. The "Should fix" list is mostly drawing artefacts on Coral, plus two lines whose picture doesn't show what is said. I could not listen to the audio.

## Scorecard (1–10)
Facts 9 · Science visuals 7.5 · Story clarity 8.5 · Visual polish 7 · UI/UX 8 · Pacing & audio 8 · **Overall 8**

## Must fix (blocks publishing)
1. **[about 39–43.0 s, `s_clean`, `art.wiping_hand`] The arm is see-through and the hand doesn't sit on it.** This is the biggest object on screen.
   - **See-through:** at 41.2 s and 42.2 s the turtle's right hind flipper and the shell edge show through the sleeve. This repeats the e007 lesson "a see-through wash needs an opaque underpaint". Paint the arm shape solid in the sleeve colour before `st.part`.
   - **Misaligned:** the glove sits to the left of the sleeve, whose square cut end sticks out beside the wrist (41.2, 42.2, 43.0 s). At 39.8 s, with the hand nearly straight, it lines up.
   - **Likely cause:** a sign error. The hand is rotated by `ang`, so its heel (0, 150) lands at `x - sin(ang)*150`, but the code has `wx = x - math.sin(ang) * -150 * s`, which is plus. Use `wx = x - math.sin(ang) * 150 * s`. Start the sleeve about 20 px higher so the cuff covers its cut edge.

2. **[53.2–56.4 s, `s_back` lens] Water inside the glass on a dry beach, and the animals arrive there.**
   - The turtle lies on sand at night. The lens shows bright blue daylight water, empty at first, and then worms and copepods swim in on "Hundreds of animals".
   - The line says they *had already* moved in. The study credits her day back in the ocean and ruled out beach sand as the source. The picture teaches the opposite: they board while she lies on the beach.
   - This repeats the e009 lessons "events happen where and when they really did" and "effects respect the medium".
   - **Fix A (better story):** for "A day later", show about 1 s of her swimming with a clean shell while a few specks settle, then cut to the beach.
   - **Fix B (smaller):** have the animals already there when the lens opens. Give it a night tint, a thin shiny film of water on the shell and dark air above, with the animals lying or wriggling in the film and nothing swimming overhead.

## Should fix (clearly better)
3. **[56.5–59.1 s, `s_breathe`] "The tiny ones are unlikely to hurt a turtle" has no tiny ones on screen.** This is the most repeated lesson in the list. We see a turtle breathing and the label "she comes up for every breath", an unrelated fact. With the sound off, caption and label tell two different stories. Put a lens with Orzo and a copepod over her shell while she swims calmly, and drop the breathing label or replace it with one about the tiny animals.

4. **[9.5–10.4 s, `s_jaws`] The clam isn't in her mouth when it is crushed.** It sits beyond the beak tip, behind the lower jaw. At 10.08–10.16 s the jaw closes *through* it and the shards are drawn on her chin. By 10.25 s the clam is gone and the bits drift away, so she seems to break it and eat nothing. Move it about 60–80 px back between the jaws: lower jaw in front, upper beak overlapping. Hold a visible crack for 3–4 frames, then let shards leave from the beak edge.

5. **[59.2–61.3 s, `s_heavy`] Pale hairlines float in the water above her shell.** Thin parallel streaks hang off the upper right edge near (560, 690) and (670, 720). At 60.25 s barnacle discs also lie over the far flipper. They look like barnacles on the far side drawn edge-on. Skip any barnacle whose surface faces away from the viewer (with a small margin) and draw the rest before the shell's outline. Check the other `city` shots too.

6. **Coral's rig shows its joints in three places:**
   - **56.5–59.1 s:** a hard black spur or step in the belly outline near (380–440, 780), just behind the near flipper. It stays for the whole shot.
   - **63.9–64.2 s:** the far flipper shows as a short squared-off stub beside her beak, as if cut off. This is the first frame after the cut, on "But turtles like Coral". Start the wing beat about 0.4 s later in its phase (64.8 s looks good).
   - **60.25 s:** the neck meets the shell with a notched, torn-paper edge.

7. **[77.7 s and 80.5 s, end card] Her flipper tip touches "Caretta caretta".** It hits the "C" and "a" on each downstroke. Raise her about 40 px, or use `amp≈0.6` on the card.

8. **[13.3–15.7 s, `s_dig` lens] The pointer circle sits on clear water.** It is at about (725, 1010), to the right of the sand cloud, so the lens seems to magnify nothing. The cloud and the bright specks are over her back, around x 450–600. Aim it there.

9. **[50.3–53.3 s] "One of those turtles came back" doesn't read as coming back.** She crawls parallel to the waterline, and her track runs off the left edge. Start the track at the waterline and bring her up the sand at an angle, or show her just leaving the foam.

10. **[50.7–53.4 s, label] "her shell was scraped bare the night before" is stronger than the source.** The paper says some front sections could not be sampled because time ran out. We also only saw a sponge, never a scraper. Use "her shell was cleaned the night before". It stays true and matches the shot.

11. **[59.1–61.3 s] Coral's face slides under the app buttons.** At 60.25 s the beak reaches x≈1000 and the buttons cover the front of her eye, in the shot that carries her tired expression. Move her about 80 px left or end the push-in at 1.03. The beak also crosses x 930 in frame 0 and at about 67 s, but there the eye stays clear.

12. **Captions (I agree with the checker's warnings).** "Barnacles are" / "the buildings here." should be one bubble: it is 33 characters, and the 34-character "Most of it is too small to notice." already fits. "There's a city" lasts 0.58 s and is the first caption anyone reads. Break after "on", or let the bubble appear about 0.35 s before the voice.

## Nice to have
- **[4–5.8, 54–56.4, 74.5–77 s lenses]** Worms and copepods are drawn on the brown area *below* the ink line. That line reads as a cut through the shell, so they seem to live inside it. Keep animals on or above the line, or drop the line and shade the brown as a surface seen from above.
- **[72–73 s map]** She ends with her head on the grass. Stop her at the wet line or the sand.
- **[38.6–42 s]** Barnacles vanish under a sponge. The team lifted them off with a putty knife and scraped before wiping. A flat scraper for the first half would be more accurate and would match the `scratch` sound.
- **[68–73 s card]** The checker calls it nearly still. By eye it is fine: the turtle crosses, the trail fills in and two lenses open.
- **[33.8–37 s]** Measured against Orzo's scale in the barnacle shot, the skeleton shrimp would be about 25 mm long. Real ones average about 12 mm. Orzo isn't in this shot, so few will notice, but don't put them together at this size.
- **[pace]** The checker measures 185 words per minute against a target of about 145. The narration gate was waived and nobody has heard it, so listen to the count section (37–50 s), where three numbers come quickly.

## What works (keep doing this)
- The hook: label, push-in to the shell, then the lens on "small". It shows the idea in 4 s, even muted.
- One dot = ten animals, with a crowd that only grows, and a counter that lands on the real 33,781 and 146,190.
- Coral's anatomy: five side plates a side with the first touching the neck plate, two claws per front flipper, the big head, the wing-like stroke.
- Orzo: a true 1 mm ruler, no segments, and the glue shown as an action when the current hits at 26.5 s.
- Streaks above the barnacles and a slow swirl between them: "the rushing water slows down" is clear without sound.
- Hedges kept in both voice and labels: "scientists think", "may be one reason", "drifting algae and currents may carry them too".
- Plain cuts throughout, so no doubled characters. Nothing on screen suggests a reef despite her name. No questions in the narration. Latin names only on the end card.

## Fact-check table
| Claim (as narrated/shown) | Verdict | Source |
|---|---|---|
| Loggerheads crush hard-shelled prey; label "crabs and sea snails too" | Correct | NOAA: "powerful jaws are designed to crush their prey"; molluscs and crustaceans https://www.fisheries.noaa.gov/species/loggerhead-turtle |
| Digging stirs up sand and animals; "scientists think many of them land on her shell, and stay" | Correct and properly hedged | Ingels et al. 2020 https://www.mdpi.com/1424-2818/12/5/203 · National Geographic https://www.nationalgeographic.com/animals/article/loggerhead-sea-turtles-carry-thousands-of-hitchhikers |
| Orzo: sea roundworm under 1 mm, found on the shells | Fine. *Chromadora* on the shells is confirmed. I could not confirm that it was "among the most common" (facts.md row 7), but that is not said on screen. I did not re-check the length. | Ingels 2020 |
| Tail glue helps him hold on; "many sea roundworms can do this" | Fine with "helps" and "many". The family has a tail spout; the glue itself is known from related worms, not tested in this genus or on turtles. Not universal among sea roundworms, so never say "all". | https://nemaplex.ucdavis.edu/Taxadata/Chrmidae.aspx · https://journals.flvc.org/jon/article/view/66823 |
| Barnacles are cousins of crabs; water slows between them | First part correct. I found general support for shell water flow shaping where passengers live, but did not re-read the exact passage on barnacle gaps. | Pfaller et al. 2006 https://accstr.ufl.edu/wp-content/uploads/sites/419/Pfaller_et_al_Biodiversity_Notes_2006.pdf |
| Skeleton shrimp hold on with their back legs; "47 of 52 turtles" | Correct (47 of 52, 90%) | Pfaller et al. 2008 https://accstr.ufl.edu/wp-content/uploads/sites/419/Pfaller_et_al_JNatHist_2008.pdf · Ingels 2020 (grasping limbs) |
| Two dozen shells cleaned in Florida | Correct: 24 samples from 23 turtles, St. George Island, 2018 | Ingels 2020 |
| Average about 34,000; record more than 146,000 | Correct: 33,781 ± 30,596; maximum 146,190 | Ingels 2020 |
| A day later one came back with hundreds aboard (353) | Correct. **The picture is wrong** (item 2): they boarded in the ocean. | Ingels 2020 |
| Label "scraped bare the night before" | Overstated (item 10) | Ingels 2020, Methods |
| Tiny ones unlikely to hurt; too many barnacles can; label "damage a shell and slow a swimmer" | Correct. Most barnacles are harmless, and a heavy coat can also be a *sign* of illness: useful for replies to comments. | National Geographic · https://oliveridleyproject.org/ufaqs/what-are-barnacles-and-why-do-they-attach-to-sea-turtles |
| She comes up for every breath | Correct, but unrelated to the line (item 3) | NOAA |
| Turtles can travel thousands of kilometres between feeding grounds and nesting beaches | Correct: "hundreds to thousands of miles" | NOAA |
| May be one reason the same tiny animals live on far-apart shores | Correct as hedged; the authors call hitchhiking likely but unproven without genetic data | Ingels 2020 |

## New lessons worth adding to `C:\dev-projects\TeenyTinyology\docs\judge-lessons.md`
- A lens shows the place the animal is in *now*: no blue water in the glass when the host is on land.
- "Had already" means the thing is there when the shot opens. Don't animate the arrival.
- Check a hand-and-sleeve rig at both ends of its swing, not only upright.

I changed nothing in the project, and my temporary files are deleted.
