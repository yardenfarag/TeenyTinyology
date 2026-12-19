# e032 (Pretzel and Matcha), video judge, pass 1

Reviewed: `C:\dev-projects\TeenyTinyology\episodes\e032_salamander_algae\out\032-green-salamander-eggs_illustrated.mp4` (83.4 s). I looked at all 14 sheets, about half of the 71 full-size key frames plus two safe-zone overlays, strips at 2.5-8 frames per second of every transition and scene except the old-notebook one (43-48 s, seen on the sheets and key frames), and ran a motion scan. There are no earlier reports for this episode.

## Verdict
This is a strong, accurate episode with good art. The zoom from the baby into one of her own cells (48-52 s) and the egg turning green (27-31 s) are among the best shots in the series. **Every narrated line holds up, and no line needs re-voicing.** It should **not be published as is**: three pictures say something different from the words with the sound off, and they are in the problem and proof parts of the story. All three are small code changes. **It can be published after the three must-fixes**, plus the first five should-fixes if time allows.

## Scorecard (1-10)
Facts 9 · Science visuals 7 · Story clarity 7.5 · Visual polish 8 · UI/UX 8 · Pacing & audio 8.5 · **Overall 7.8**

## Must fix (blocks publishing)

**1. [17.3-19.4 s, `key_018.33.png`] The eggs turn green before Matcha exists.**
- On "Pretzel is right in the middle", every egg except hers is washed with a murky green. It is the `focus` fill in `art.mass`, colour `#5b7a55` at 0.38.
- Green is the one colour that carries meaning here (green = algae = good news). The frame says "the neighbours have algae, Pretzel doesn't", on the line about too little oxygen and before algae are introduced.
- Fix: remove the green wash. The gold ring, the tag and the blue beads stopping short already do the job. If dimming is still wanted, lower the opacity of the other eggs, or use a neutral blue-grey close to the water (about `#5d7f8c` at 0.2).

**2. [39.5-43 s, `key_040.86.png`, `key_041.21.png`] "Fewer babies hatch" looks like the opposite.**
- In the "without algae" lump about 40% of the embryos fade to near nothing (`dead=`), while the "with algae" lump stays completely full. Seven babies swim out of eggs that never empty.
- On a phone the right lump half-empties, so it looks as if *more* hatched there.
- Fix:
  - Empty exactly 7 eggs on the left and 4 on the right, each as its baby swims out.
  - Keep the embryos that did not make it visible, as still, cloudy cream dots in closed eggs. Do not fade them away.
- Also move the right-hand group about 45 px left. One baby's head reaches x≈952, under the app buttons (`safezone_06_040.86.png`).

**3. [10.6-14.7 s, `key_012.65.png`] "wood frog tadpoles" labels the salamander eggs.**
- The label sits alone above the big egg lump for 4 s. It appears before the word is said, while the real tadpole is a half-cropped head at the left edge. With the sound off, the lump is named "wood frog tadpoles". This repeats the lesson "a tag with no pointer names whatever is nearest".
- The action is also at the frame edge. The hero tadpole is never fully in the picture, and the push-in (focus x 380) makes it worse.
- Fix:
  - Shift the lump right and make it smaller (about `MX` 690, `MS` 0.80), so the tadpole's whole body and its bump are on screen.
  - Use a small tag with a pointer, "wood frog tadpole", that appears once it is in view (about 11.3 s).

## Should fix (clearly better, in order)

**4. [62.5-66.3 s, `key_064.88.png`] The algae do not "drift off into the pond"; they cling to her.**
- The cloud leaves through the same tear, in the same direction, and stops around her head, belly and gills. It reads as "she takes them with her".
- Fix: let her swim clear, then spread the cloud outward and away from her across the open water at upper right, with much longer travel (250 → about 600 px), thinning as it goes.

**5. [38.6 s to 78 s] Matcha has no ending.**
- She is named and loved, then never seen again in the story. The unhappy cell at 51-61 s is deliberately not her, but viewers will think it is, so the last they see of "her" is stressed and stuck.
- Fix: at 64-66 s let Matcha, with her face, her two threads back and a smile, lead the cloud out into the pond. This solves items 4 and 5 together without a word.

**6. [43.5-48 s, `key_046.50.png`] The 1888 drawing looks like a shrimp or an insect.**
- Three straight hairs stand up from the top of the head like antennae, above ring marks on the back and a huge eye.
- Fix: remove the hairs, or draw them as three short feathery gills behind the eye, pointing back, as on Pretzel. Make the eye smaller.

**7. [70.2-73.9 s, `key_072.06.png`] The "rainy night" has almost no rain, and the ground looks like water.**
- The rain is a few 1 px dashes. The ground between the leaves is navy, nearly the pond's own colour, so the leaves look as if they float on water before the pond arrives.
- Fix:
  - Make the ground dark warm brown (about `#241c16`) so the blue pond stands out when it slides in.
  - Make the rain 3-4 times stronger: longer bright streaks and small splash rings on the leaves.
  - If there is room, let her snout touch the waterline before the cut. She now stops about 220 px short.

**8. [73.9-78.4 s, `key_074.37.png`, `key_076.19.png`] "To lay eggs of her own": no laying, and the scale is reversed.**
- A huge finished lump is already there while she walks past below it. The lump is drawn about 1.5 times her length. In reality she is 15-25 cm and the lump 6-10 cm, so she should be about twice as long as it.
- Fix: draw her bigger (0.92 → about 1.4), holding the twig right beside the lump. Let the lump start small and swell on "lay". That is also true, because the jelly swells in water.

**9. [31.5-38.6 s, `key_034.80.png`] "When the sun comes out" has almost no visible sun, and the label fights it.**
- "the weeks go by" stays up for 7 s across a line about the sun coming out, and the light only changes a little.
- Fix: end that label at about 33.2 s. Start the light lower just before "When", then bring clear sun rays and a brighter egg in on "sun". Optional after "oxygen" (about 35.2-38 s): "at night, the oxygen drops again", which `facts.md` row 7 already supports.

**10. [34-38.6 s, again at 48-48.8 and 62-63 s, `key_037.36.png`] A white blob covers her gills.**
- The egg's shine is drawn over the baby and hides the feathery gills just as they grow in. It looks like a smear.
- Fix: fade `gloss` to about 0.15 once she has gills (age > 0.6), or draw it behind her.

**11. [7.8-10.3 s, `key_007.93.png`] A frozen hold early in the video.**
- My motion scan gives 0.2-0.4 for about 2.5 s, against 2-5 in normal scenes. That is a dot in a circle, 8 seconds in, where people swipe away.
- Fix: a visible push-in, a slow roll of the dot (salamander eggs do turn inside their jelly), a wobble on "dot", and a few drifting specks.

**12. [66.3-70.2 s, `key_067.86.png`] The water she leaves looks like a grey stone ramp.**
- The cutaway at lower left is beige-grey, so "leaves the water" is lost.
- Fix: tint it the pond's blue-green, with a brighter waterline and a ripple where her tail comes out.

## Nice to have
- **[20.5-25.5 s, `key_022.47.png`]** The sub-line "green alga" repeats the caption word for word. Use a new fact such as "two threads to swim with". Matcha's threads also pass behind the tag; put the tag below her.
- **[49.9-53.4 s]** "greatly enlarged" says little. "a salamander cell" would explain the picture with the sound off.
- **[36.3-38.6 s]** The orange waste beads are 18 px wide and hard to see, and the algae's growth is only 16%. Enlarge both by about half.
- **[0-3 s]** On "turn green" the eggs go from green to slightly deeper green. Start paler (0.78 → about 0.45) so something visibly turns, while keeping frame 0 clearly green.
- **[5.6-7 s, 17-19 s]** Pretzel's dark dot sits right on the dark twig. Run the twig just below her egg.
- **[55.5-56.9 s]** The green circle nearly touches the cat's ears. Make it about 10% smaller or move Mochi down 20 px.
- **[63.8-66 s]** The torn egg has a ruler-straight cut. A slightly curved, ragged edge would look more like a membrane.

## Automatic checks
0 errors. On the warnings:
- **s_egg still scene:** not a problem in 27-35 s, where she grows the whole time. Item 9 will lift the rest.
- **s_rare still scene:** fine.
- **Caption "No other animal with", 0.87 s:** leave it. Putting the whole phrase on one line comes out slightly too wide by my estimate (about 786 px against the 770 limit), and breaking before "with" makes it shorter still.
- **Not flagged by the checks:** the frozen hold at 7.8-10.3 s (item 11).

Sound measures well: -14.1 LUFS, true peak -2.5 dB, no silences. The effects match what is on screen, except the footsteps at 72 s, which are fine as they are.

## Repeats from `docs/judge-lessons.md`
- A tag with no pointer names the nearest thing: item 3.
- One colour must mean one thing: item 1.
- Every narrated verb needs a picture: items 4, 7, 8, 9.
- Props are rulers: item 8.
- A label repeats the caption: "green alga".
- No frozen hold over 2 s: item 11.

Clean this time: no doubled characters (all cuts), no questions, no spoken sound words, Latin names only on the end card, end card held long enough, captions clear of the app buttons, main subjects centred (except item 3).

## What works (keep doing this)
- The one-shot zoom from baby to skin to cell, with a plain-faced alga instead of a happy one.
- The egg filling with algae while the embryo grows from dot to bean to baby.
- Backbones lighting up across fish, bird and cat on the word "backbone".
- Careful hedges that match the evidence: "helps keep", "tend to be", "some", "is known", "seem stressed", "most of".
- Honest choices: the baby is never green, hatchlings have front legs only, toes are 4 in front and 5 behind, the spots come after she leaves the water.

## Fact-check table
| Claim (narrated / shown) | Verdict | Source |
|---|---|---|
| Green eggs are good news for the babies | OK | https://pmc.ncbi.nlm.nih.gov/articles/PMC3080989/ (fewer embryo deaths, earlier hatching) |
| Thick jelly helps keep hungry (wood frog) tadpoles out | OK. With the jelly removed, tadpoles ate every egg at medium and high tadpole numbers | https://pmc.ncbi.nlm.nih.gov/articles/PMC10442864/ |
| Oxygen is slow to get in | OK | same paper ("interfering with oxygen diffusion throughout the egg mass") |
| Matcha is a green alga, one cell, lives on sunlight | OK | https://pmc.ncbi.nlm.nih.gov/articles/PMC3080989/ |
| She swims in and divides until the egg is green | OK. How algae first arrive is not fully settled; coming from the mother is thought unlikely to be the main way | https://pmc.ncbi.nlm.nih.gov/articles/PMC5413350/ , https://pmc.ncbi.nlm.nih.gov/articles/PMC3080989/ |
| In sun the algae fill the egg with oxygen | OK | https://pmc.ncbi.nlm.nih.gov/articles/PMC4230919/ ("during daylight hours") |
| Pretzel's waste helps them grow | OK (ammonia) | same paper; Kerney 2011 |
| Without algae fewer hatch, and they tend to be smaller | OK as hedged. Fewer: well supported. Smaller: I only found secondary sources; the 1944 study itself is not open | https://pmc.ncbi.nlm.nih.gov/articles/PMC10442864/ , https://mdsg.umd.edu/topics/k-12-lesson-plans/symbiosis-backbone/primer-modern-research2 (seen as a search extract only) |
| For over 100 years algae were thought to stay outside; "1888", "2011" | OK (Orr 1888; Kerney 2011) | https://pmc.ncbi.nlm.nih.gov/articles/PMC3080989/ , https://www.mdsg.umd.edu/topics/k-12-lesson-plans/symbiosis-backbone/primer-modern-research1 |
| Some live inside the baby's own cells | OK | https://pmc.ncbi.nlm.nih.gov/articles/PMC3080989/ |
| No other animal with a backbone is known to live like this | OK, still stated in a January 2026 preprint (not yet peer reviewed) | https://sciety.org/articles/activity/10.64898/2026.01.07.698294 , https://pmc.ncbi.nlm.nih.gov/articles/PMC5413350/ |
| The algae inside seem stressed; still a mystery | OK | https://pmc.ncbi.nlm.nih.gov/articles/PMC5413350/ |
| Most algae go out into the pond at hatching | Line OK, **picture weak** (item 4) | https://pmc.ncbi.nlm.nih.gov/articles/PMC3080989/ |
| Leaves the water by autumn, then gets yellow spots | OK (2-4 months; spots about a week later) | https://biokids.umich.edu/critters/Ambystoma_maculatum , https://dwr.virginia.gov/wildlife/information/spotted-salamander/ |
| "a few weeks earlier", "a few years later" | OK (hatch in 4-7 weeks; females first breed at 2-7 years) | https://biokids.umich.edu/critters/Ambystoma_maculatum |
| Walks back to the pond on a rainy spring night to lay eggs | Line OK, **picture has size reversed** (item 8) | https://dwr.virginia.gov/wildlife/information/spotted-salamander/ (lumps 2.5-4 in, adults 5.9-9.8 in) |
| End card names | OK | as above |

Not checked directly: the Journal of Experimental Biology page refused to open, so the daylight oxygen claim rests on the PMC paper that cites it. The web pages were read through a page reader that returns extracts, not word by word. I judged sound from measurements only.

Housekeeping: my strips are in `C:\Users\yarde\AppData\Local\Temp\claude\s\367332298066\scratchpad\e032_judge_p1`. I first wrote them into the shared scratch folder `f`, which already held strips from 16 December. If that folder had single-letter files such as `a.png` or `b.png`, I overwrote them. In the project I only built the review packet.
