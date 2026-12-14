# e011 judge report: pass 1 (MP4 81.8 s, rendered 2026-12-14 12:13)

## Verdict
This is a strong episode: a clear hook, an honest story and a complete life cycle. I found no factually wrong narration, so **no re-voicing is needed**. Every hedge the facts sheet asks for survives into the captions and labels.

The weak spots are in the moving passages, as you suspected:
- The heron's feet drop from the sky like tree trunks.
- Basil's face runs off the frame in his own introduction.
- The worms appear to come out of the snail's face.
- The moment Basil is caught sits under the caption and the app buttons.

**Publishable after fixes.** All of them are drawing, camera or timing changes. Automatic checks: 0 errors, and I agree. The three warnings (pace, two caption breaks) come from approved narration; the two breaks read fine.

I looked at all 14 sheets, 8-12 fps strips (6 fps for "easier to catch") around every action and nearly every cut, and full-size frames. I can't hear audio; sound is judged from the measurements and the SFX list.

## Scorecard (1–10)
Facts 9 · Science visuals 7 · Story clarity 8 · Visual polish 6.5 · UI/UX 7 · Pacing & audio 8 · **Overall 7.5**

## Must fix (blocks publishing)

1. **[48.9-49.2 s and 49.9-50.2 s] The heron's feet fall straight down with see-through toes.**
   - The underwater toes (alpha about 0.42) are already drawn while the foot is in the air. They show as grey, translucent sausages over the sky and reeds, and the first foot also slides behind the label.
   - With no bend and no swing, the scaly columns read as palm trunks, on the line that introduces the predator.
   - **Fix in `heron_leg`:**
     - Above the water line, draw the toes solid and outlined, hanging together and pointing down. Switch to the underwater version only once `foot_y` reaches 1258, spreading on contact.
     - Bring each leg in on a slanted path with a swing, for example from x -120 with the lean going 0.25 to 0.07.
     - Start the label after the first foot lands (about 49.3 s).
   - The right leg also touches Basil's nose from 50.3 to 51.7 s. Move Basil about 50 px left.

2. **[about 9.3-10.35 s] Basil's nose and mouth are cut off by the right edge on "starting to grow".**
   - His face is also under the app buttons (x > 930). `cam_b` pushes to 1.5-1.58 at focus x 470 while he sits at x 660.
   - **Fix:** focus x about 600 and zoom about 1.35, or let him drift back to x about 560 during the push. Keep his nose at x ≤ 920 and his leg bud near the centre.

3. **[10.5-18 s] The worms come out of the snail's head and feelers.** *(Repeat: e007 owner note on Button, "never near the face"; also "exits happen where they really do".)*
   - `SHELL_EDGE` (-88, -50) lands between the feelers and the front of the shell.
   - **Fix:** let them leave from under the shell's lower rim, about (SNAIL x - 20..+30, SNAIL y - 25), drawn behind the shell and foot so they emerge from beneath it.
   - From 71.5 to 73.5 s the hatchlings also swarm at its face. Send them to the side of the foot instead.

4. **[59.6-60.2 s] The catch, the story's climax, is in the worst part of the frame.**
   - The camera pans up while her head is still down, so the bill drops to y 1300-1450, beside the caption. Basil ends up at x about 915-975, at the edge of the app buttons. The top 60% of the frame is empty sky and bushes (frame at 59.9 s).
   - Basil is about 60 px long and hangs under the lower bill instead of being held between the two halves.
   - **Fix:**
     - Hold the strike framing until `back` is about 0.6, then push in, or tie the focus to `hazel.head_world`. Keep her head at screen y 600-1150 and x 350-850.
     - Put Basil between the two halves of the bill. Open `mouth` to about 0.45 while `got`, move the hold offset up about 8-10 units, and draw the lower bill in front of his belly.
     - Use about 1.6-1.8x size for these 0.9 s; the facts sheet already notes this frog is enlarged.

## Should fix (clearly better)

1. **[36.9-37.65 s] "missing a leg." sits on six-legged Basil.** The camera leaves the other frog 0.75 s too early, so the caption covers Basil's face, then his body. Change the move from `BAS-0.75 → BAS+0.1` to about `BAS-0.2 → BAS+0.5`. The rings on "two" still land in time.

2. **[40.0-43.7 s] The comparison frog is never explained.** There is a faded frog in the jump and an identical one in the swim, and the label gives percentages without saying compared with what. Tag it **"normal legs"** in both shots. That matches the study, which compared against infected frogs without malformations.

3. **[39.8-41.5 s] The jump runs past both edges.** Basil's back feet start at x about 5, and the comparison frog lands at x about 1015, under the app buttons, so the payoff is hidden. Use X0 about 300, FULL about 480, and scale about 1.0. Keep the 0.59 ratio.

4. **[41.5-42.4 s] The caption covers Basil's extra legs at the start of the swim.** Start the frogs at y about 1230 instead of 1370.

5. **[30.8-35 s] The extra legs on the tadpole don't count up and don't match the frog.**
   - One bright green leg sticks out high on the tail root. The other is hidden behind the normal leg, so viewers see "one odd leg".
   - On the frog, both extra legs sit between the normal back legs.
   - **Fix:** root both extras at the hip beside `BUD`, where the resting worms are. Fan them so four separate feet show at 31.5 s, and tint them closer to the tadpole's olive-brown.

6. **[43.6-51.8 s] Basil smiles through "That's bad for Basil" and while the heron's feet land.** `happy=0` is still a clear smile, and the "failed hop" reads as breathing. Add a flat or slightly down-turned mouth for `happy < 0` in `basil.draw`. Make the hop real (lift about 90 px, a clumsy landing, the extra legs tangling), and add a small crouch when each foot lands.

7. **[66.95-67.2 s] The dropping starts on top of Hazel's tail tip.** *(Repeat: exits.)* It should come from under the base of the tail. Move `REAR` about 45-60 px toward the legs and 20 px down, and draw it behind the tail feathers.

8. **[65.84 s] Jump cut.** The same pond at the same zoom, but Hazel hops about 365 px to the right and the lens vanishes. Open the droppings shot clearly closer (zoom about 1.5 on her back half and the water). That also makes the dropping and the amber egg cloud readable on a phone; both are tiny now. The current push cuts off her bill at 68.4-68.6 s.

9. **[63.0 → 63.1 s] Fig's coat disappears in one frame and she shrinks to a much smaller face.** *(Repeat: e010, "swap at equal size".)* Open the coat into two shell halves that drift and fade, and start the worm with her face the same size as in the coat (scale about 1.7 instead of 1.15).

10. **[69.8-70.1 s] The hatchling appears on top of the closed egg wall.** *(Repeat: e006, "into an opening".)* Draw the back rim, then the hatchling, then the front wall, so she slides out through the open end.

11. **[12.7-15.6 s] "the tiny pink speck is her real size".** *(Repeat: e010 moved "her real size" to "to scale".)* Real size depends on the phone, and there are about 12 identical specks. Suggest **"circled: Fig next to the snail, to scale"**. Dim or delay the other specks until the snail line.

12. **[61.0-61.35 s] Fig's lens opens "in the stomach" while the swallowed lump is still halfway down the neck.** The x-ray arrives only around 61.4-61.6 s. Delay the lens about 0.35 s and bring the x-ray in with it.

13. **Sound does not match two visible actions.**
    - The heron's feet land with splashes and a camera shake, but the only cue is a `tick` on "inside". Use a soft `splash` at each landing (about 49.3 and 50.4 s).
    - The swallow has no sound. Add a soft `gulp` at about 60.6 s, on "Fig", with a low gain.

14. **[48.8-51.9 s] "they grow up in herons, hawks and badgers".** "They" has no clear owner with Basil alone on screen, and the list reads as complete. Suggest **"these worms also grow up in hawks, ducks and badgers"**. It is true, and it doesn't give Hazel away 3 s early.

## Nice to have

1. **[Frame 0]** The title bubble (top y 310) almost touches the badge (bottom y 306). Move it down about 40 px.
2. **[37.4-39.8 s]** The badge sits on the other frog's back leg. Let that frog leave the frame, or keep him clear of the corner. *(Repeat: e006/e008.)*
3. **[20.4-28.9 s, 32.3-35 s]** The magnifier's rim cuts across the snail's feelers for about 11 s. Move the snail 40 px right and down, or the lens 30 px up.
4. **[24.5-28.6 s]** The top-left worm's head is clipped by the rim. Use dy about -140 instead of -160.
5. **[46.1, 61.4, 70.0 s]** Sparkles start in the middle of the lens, so yellow crosses sit on Fig's or the hatchling's face for a few frames. Start them at radius 60% or more.
6. **[64.5-65.2 s]** The eggs pop up at random spots. Let them drift out from Fig's body.
7. **[36.4-37 s]** The "missing leg" ring lies over the notch in the lily pad and is faint. Rotate that pad or use a thicker cream ring.
8. **[34.8 → 35.0 s]** The jump from tadpole to frog is unexplained. A short label such as "weeks later, as frogs" for the missing-leg shot would bridge it.
9. **`post.md`:**
   - "frogs with legs like these" should be "frogs with misshapen legs", since the study pooled all malformations.
   - "The frog with six legs" is the safer title; the worms gave him two, not six.
10. **`facts.md` row 13:** the gut question can be settled. Adults live in the proventriculus (the front part of the stomach) in birds and in the stomach in mammals, so the x-ray is right as drawn.

## What works (keep doing this)
- **The hook:** a strange frog from above, six counted legs, and the cause named within 5 s. It works with the sound off. Frame 0 and `cover.png` are both strong and consistent.
- **The top-down view** of Basil. The legs can really be counted.
- **The burrowing sequence (20.3-24.9 s):** approach, wriggle through the skin, tail lost, others following. Clear and correct.
- **Honest hedging on screen:** "two ideas so far: injury, or a chemical", and the wild-pond label never says birds did it.
- **"Basil, to scale"** beside Hazel, and true-size specks beside the snail.
- **The strike itself:** coil, unrolling neck, fast hit, and a lump travelling down the neck.
- **The ending** closes the circle calmly. The end card holds over 4 s, with the Latin name only there.
- **Cuts between scenes are clean:** no double characters, no flashes. Loudness is -14.0 LUFS and true peak -2.5 dB, with no silences.

## Fact-check table
| Claim (as narrated/shown) | Verdict | Source |
|---|---|---|
| Worms caused this frog's extra legs | Correct for this species; worded as "this frog" | Johnson 1999 (not re-opened; from `facts.md`); [Johnson Lab](https://www.colorado.edu/lab/johnson-laboratory/research/amphibian-deformities-and-disease) |
| Up to six extra legs have been found | Correct ("up to 6 extra limbs or 10 limbs total") | [Johnson Lab](https://www.colorado.edu/lab/johnson-laboratory/research/amphibian-deformities-and-disease) |
| A tadpole can be almost 5 cm long | Correct (about 46.6 mm) | [Animal Diversity Web](https://animaldiversity.org/accounts/Pseudacris_regilla) |
| Fig is less than a millimetre long | Correct (about 0.8 mm with the tail) | [Wikipedia, *R. ondatrae*](https://en.wikipedia.org/wiki/Ribeiroia_ondatrae) |
| Leaves a pond snail, burrows in by the growing legs, rests without a tail | Correct; only the drawn exit point is wrong (Must fix 3) | [Wikipedia, *Ribeiroia*](https://en.wikipedia.org/wiki/Ribeiroia) |
| How they do it is still a mystery; injury or a chemical | Correct and well hedged; a 2012 wood frog study found more retinoic acid in infected limb buds | [Wikipedia](https://en.wikipedia.org/wiki/Ribeiroia_ondatrae); [National Geographic](https://www.nationalgeographic.com/science/article/a-flurry-of-frog-legs) (search summary only) |
| Some frogs end up missing a leg | Fine; not re-checked this pass | `facts.md` row 8 |
| Jumps 41% shorter, swimming 37% slower | Correct (swimming = burst speed); on-screen comparison group missing (Should fix 2) | [Goodman & Johnson 2011](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0020193) |
| In wild ponds, fewer of these frogs survived | Correct (survival per two weeks 0.50 vs 0.64) | same |
| Scientists think extra legs make a frog easier to catch | Correct as a hypothesis | [Johnson Lab](https://www.colorado.edu/lab/johnson-laboratory/research/amphibian-deformities-and-disease) |
| They grow up in herons, hawks and badgers | Correct but incomplete (ducks, other birds and mammals) | [Wikipedia](https://en.wikipedia.org/wiki/Ribeiroia_ondatrae) |
| Grows up in the heron's stomach (x-ray) | Correct: the proventriculus. The *R. ondatrae* page says ileum, the genus page says proventriculus, and a search summary of a host study agrees with the genus page | [Wikipedia, *Ribeiroia*](https://en.wikipedia.org/wiki/Ribeiroia) |
| Eggs leave in droppings and hatch after two to three weeks in water, then look for a snail | Correct | [Wikipedia](https://en.wikipedia.org/wiki/Ribeiroia_ondatrae) |
| End card: young in snails and tadpoles, grown up in herons | Correct as a summary; fish are also hosts for the young stage | same |
