# Video judge, pass 1: e017 `e017_dog_tick` ("How a tick gets onto your dog")

Judged from: all 14 contact sheets, 24 full-resolution key frames, one safe-zone overlay, 11 short frame strips and 10 full-size crops pulled from the MP4, `episode.py`, `script.py`, `facts.md`, `checks.md`, `docs/judge-lessons.md`, the run brief, the cover and `post.md`. There are no earlier reports for this episode. I cannot hear audio.

## Verdict
A good, calm, honest episode. The hook is strong, and the science is hedged unusually well ("may help", "in a lab", "isn't known yet"). Lentil seen from above looks like a real *Ixodes* and is charming, the leap at 47 s works, and Biscuit's walk is believable. It is **not publishable as-is, but it is close**, and I found nothing that needs a new recording.

The blocking problems are all in the pictures:
- The tick-removal instructions contradict what is on screen.
- The side view of Lentil, the hero shot for about 15 s, has mouthparts that never enter the skin and back legs that look unattached.
- The full-fed tick has six legs.
- The static electricity, the whole point of the film, is almost invisible on a phone.

## Scorecard (1–10)
Facts 8.5 · Science visuals 6.5 · Story clarity 8 · Visual polish 7 · UI/UX 8 · Pacing & audio 8 (measurements only) · **Overall 7.5**

## Must fix (blocks publishing)

**1. [67.4–71.5 s, `s_remove`, key_068.43] The removal advice is mixed up, and this is the part people will copy.**
- The label "the tick tool: slide it under, then turn" lies across a large pair of tweezers that is closing on the tick. The tool itself is only a small card at the right. With the sound off this reads as "turn the tweezers". The CDC says the opposite for tweezers: pull steadily, don't twist or jerk.
- The label order is also the reverse of the narration, which says "fine tweezers **or** a tick tool".
- "and don't squeeze" has no object, and it plays while the tweezers are visibly squeezing something. The real rule is: do not squeeze the tick's **body**.
- Fix (no new voice):
  - On "tweezers" (about 66.5 s), show "tweezers: pull straight up, slowly".
  - On "tick tool", put the tool's instruction inside its own card (bigger, with a tiny tool-under-tick drawing), so the words belong to the tool. Keep the tweezers high or out of the way at that moment.
  - On "squeeze", show "never squeeze her body", pointing at the pale back half.
  - Each label needs about 2 s. Cut words if it doesn't fit.

**2. [50.4–55.2, 62.5–71.5 s, `lentil.draw_side`, key_051.31, key_068.43] The side view of Lentil is below the standard of the rest, and it is the hero for about 15 s.**
- **Her mouth is not in the skin.** The scene is a cross-section with the pink layer visible, but the beak tip stops at the surface line and the feelers lie flat on top. "Starts to feed" shows a tick standing with her nose on the skin. `draw_side` puts the beak tip at (0,0) and the scenes place that at `SKIN_Y + 4`, so it can never go in. This repeats the lesson "Feeding needs the mouth ON the food" (e015, e016).
  - Fix: push the barbed beak visibly down into the pale and pink layers, with the two feelers folded out on the surface. It then slides out during the pull, which would also pay off the removal shot.
- **The near back legs look unattached.** They start as a round-ended capsule hanging under the belly, in front of it, with a gap. The thighs are nearly horizontal, as thick as her head, all the same tube width, with no claws, pads or hairs, although the top view has all of these. The result looks like a small robot or a beetle.
  - Fix: start the hips inside the body outline (under the shield, front half), thin the shins, and add the claws and hairs from `draw`.
- **The front leg crosses her eye**, and she has no visible mouth or cheek, so she loses her character. Move that knee forward, clear of the eye.

**3. [55.2–56.3 s, `lentil.draw(fed=1)`, key_055.87] The full-fed tick shows six legs.**
- The swollen body covers the fourth pair completely, right where the viewer sees her from above, large and still for about 0.8 s. Young ticks and adults have eight legs, and six says "insect" or "larva". The run brief asks for the "right number of legs".
- Fix: as `fed` rises, push pairs 3 and 4 outwards and forwards so all eight feet clear the outline. In a real full tick the legs bunch near the front.

**4. [4–7 s, 30.5–32 s, 45–47.5 s, `art.sparks`] The static electricity is hardly there.**
- It is the hook's surprise and the film's subject. On screen it is two or three pale yellow squiggles, 30–45 px long, yellow on green and tan, blinking on and off.
- In the hook they sit inside the blurred layer, so "But static electricity" plays over a blurry dog with a fuzzy back. I only found the sparks by zooming in. This is the old repeat "every narrated beat needs a visual payoff".
- Fix:
  - Make the sparks 2–3 times bigger, with a white core and a darker gold edge, and more of them at once.
  - In the hook, draw them sharp, on top of the blur, between the dog and Lentil's raised leg.
  - At 45–47 s, let some hair tips and her front leg visibly lean toward each other, with a few soft curved pull lines across the gap.

## Should fix (clearly better)

**5. [27.5–29 s, key_028.35; also the bent head in the hook at 1–3 s] Biscuit's sniffing pose comes apart at the neck.**
- The collar becomes a short upright strip that stops halfway down the neck, and the gold tag hangs by his chin attached to nothing.
- The shoulders make a hump, and the neck looks like a thin wedge behind a very round head.
- He also sniffs the air: his nose is about 110 px above the path.
- Fix: wrap the collar across the whole neck at right angles to the lowered neck, hang the tag from its lowest point, smooth the line from shoulders to neck, and lower the head until the muzzle is among the grass tips.

**6. [57.6–61 s, key_060.12 and 59.0 s] "Check the ears, under the collar" shows petting, not checking.**
- The hand lies flat on top of the ear and then flat on top of the collar, hiding both. Nothing is lifted or looked under.
- Fix: fold the ear flap up with two fingers to show the paler inside. Slip the fingertips under the collar band, with the collar drawn over the fingers, and lift it a little. The paw beat with the lens is the model: it works.
- At 61–62 s the other hand only touches the paw with closed fingers. Put the thumb over the paw so it holds it.

**7. [15–20.5 s] The ordinary way a tick gets on is said but never shown.**
- The title promises "how a tick gets onto your dog". The usual answer is simple: the animal brushes past and she holds on.
- On "grab a passing animal" the dog walks by far behind her and she snaps at the air. The only arrival we see is the static leap. A viewer can leave thinking ticks normally fly onto dogs, which the episode itself says is unknown.
- Fix: a label such as "usual way: he brushes past, she holds on" at about 18–20.5 s, or a quick shot of fur brushing the blade and a front foot hooking a hair.

**8. [39.2–48.9 s] The dog changes sides between two shots.**
- In `s_wild` Biscuit comes from the **left** toward Lentil on the right. At the next cut (42.3 s) his fur comes in from the **right**, with Lentil on the left.
- Fix: mirror `s_wild` (stem and lens on the left, `left=True` for the dog). That also matches the hook, where he stands on her right.

**9. [55.2 s and 56.4 s, `s_days`] Two hard pops on the card.**
- On "drop", the side view (head down, left) becomes a top view (head up, right) in one frame, and she then rises before she falls.
- Fix: let her pull her beak out and roll off the edge, or hide the change behind the ledge or a squash.
- At 56.4 s the label says "she sheds her skin first", but there is no skin: grey turns red in one frame. Leave an empty pale skin beside the adult.
- The label wording also trips ("first… later"). Try "weeks or months later, out of her old skin".
- This card is also the near-still scene the automatic check flagged. These changes would fix that too.

**10. [10.3–12 s, `art.fingertip`, key_011.18] The fingertip outline is broken.**
- The black line is a lumpy, angular line that runs inside the colour at the top corners and outside it along the sides, leaving a green gap and a pale halo. At full-frame size it looks like a drawing error.
- Fix: one smooth outline exactly on the fill, about half as thick, in brown rather than black.

**11. [57.6–76 s] The arm is a grey pipe.**
- A perfectly straight sleeve about 1,300 px long comes from the top-left in four scenes and is the heaviest thing in the frame.
- Fix: add an elbow bend or a soft curve, narrow it, and add a few sleeve folds. Better still, let it come from lower on the side, as if the person were sitting beside him.

**12. `facts.md` row 12 misreads its source.**
- The 32 % (24 of 74) is **larvae and nymphs together**, for the head. The paper's table lists ears separately: for *I. ricinus* nymphs on dogs, head without ears 20/65 (30.8 %), front legs 16/65 (24.7 %), rump 20 %, neck 16.9 %, **ears only 2/65 (3.1 %)**. So "the ear: part of the head" is not supported, and the ear is an uncommon place for this exact tick.
- The film's line is still acceptable: it is one tick's story, and the CDC's list of places to check starts with the ears. Don't re-voice, but correct the row, and never write "ticks like the ears best" in the description.

**13. [`out/cover.png`] The cover reads as false reassurance.**
- "Ticks can't jump onto your dog", seen alone, sounds like "your dog is safe". It also leaves out the topic, and cream letters on a pale yellow sky are weak at thumbnail size.
- Fix: "Ticks can't jump. They still get on." or the title itself, in dark ink or on a navy plate.

## Nice to have

14. [12.0–13.4 s] The thought bubble sits almost empty for 1.4 s, with one small tick at its left end. Grow the bubble as items arrive, or show faint outlines from the start.
15. [17–20.5 s] The "passing animal" is clearly Biscuit, 4 s before "This is Biscuit". A blurred deer or hare would say "any animal" and keep his entrance fresh.
16. [76–80 s] On the end card Lentil is as tall as Biscuit's head, which is the "giant tick" problem noted in `lessons_new.md`. Put her inside a lens.
17. [32–34.3 s] The girl's sharply bent eyebrows look sly, and her pigtails look stuck on behind her ears. Softer arched brows would help. The rising hair is good.
18. [22.4–24.6 s] The breath, warmth and smell puffs start at the far edges and only just reach her legs before the cut. Start them closer, and make the purple smell dots larger.
19. [69.7–71 s] When the skin is pulled up, the raised patch leaves a straight dark line that stops abruptly to the right of her mouth.
20. [39.2–42 s] The bottom end of Lentil's grass stem is visible just under the caption, so the stem floats. Hide it behind foreground grass.
21. [36.5–39.3 s] The rabbit hairs look like dry reeds. Make them thinner, softer and more numerous.
22. [71.6 s] "It takes a few minutes" follows straight after the tweezers, so it can sound as if the pulling takes minutes. If anything is ever re-voiced: "The whole check takes a few minutes."
23. [all labels] Some label text is off-centre in its bubble ("a tiny pit on each front leg": 25 px on the left, 10 px on the right). This looks like a shared-engine width measurement.
24. Length is 80.4 s against the brief's 45–75 s. It doesn't drag, so I would leave it.

## Automatic checks
There are no ERRORs left. On the five WARNs:
- **"poppy seed" label, 1.8 s:** acceptable, because the caption says the same words.
- **Still scene `s_days`:** I agree with the check. See item 9.
- **187 words per minute:** this counts only the talking. Including the pauses it is roughly 130–140 by my estimate, so it is acceptable on paper. Someone should listen to 24.6–34 s.
- **"can't" in the hook:** fine, it is true for all ticks.
- **1.5 s pause after "enough":** right, it gives the leap its time.

## Lessons checked
- **Repeats found:**
  - Narrated verb not shown: static, "under the collar", "check the ears", "grab".
  - Mouth not on or in the food.
  - Being able to count the legs.
  - A label naming the wrong thing (the tool label over the tweezers).
  - A tiny animal drawn as a giant (end card).
- **Respected:** no questions, no Latin before the end card, no spoken sounds, plain cuts with no double characters, frame 0 works as a thumbnail, a hook in the first 2 s, the open science stated as a statement, two clear faces, centred captions clear of the app buttons, end card held for about 4 s.
- **Script brief:** each line adds something new. I found no repeated or already-answered point.

## What works (keep doing this)
- Lentil from above: one flat teardrop body, shield only on the front half, eight jointed legs, real feelers and beak, lovely waiting pose.
- The depth trick of a sharp tick in front of a blurred dog.
- The leap: lean, strain, launch with legs wide, landing squash, blade springing back.
- "Can't jump" shown as a strain that goes nowhere, and "can't fly" shown with a butterfly.
- Biscuit's walk: believable footfalls, four toes, knees and wrists that bend the right way.
- True size on a fingertip next to a poppy seed, and the tick as a speck with a lens on the dog.
- The lab experiment in two clear shots, with one tick left behind.
- The warm, calm ending.

## Fact-check table
| Claim (narrated or shown) | Verdict | Source |
|---|---|---|
| Ticks can't jump or fly | True | https://www.lymediseaseaction.org.uk/about-ticks/ · https://pmc.ncbi.nlm.nih.gov/articles/PMC7616434/ |
| Static electricity may help one reach your dog | True with "may". Dogs are not mentioned in the paper | PMC7616434 · https://www.bristol.ac.uk/news/2023/june/static-electricity-attracts-ticks-to-hosts.html |
| A young tick is the size of a poppy seed, a little over 1 mm | True | PMC7616434 ("typical length ≈ 1 mm") · Lyme Disease Action |
| Needs a blood meal to grow up, one at each stage | True | https://www.ecdc.europa.eu/en/disease-vectors/facts/tick-factsheets/ixodes-ricinus |
| Climbs vegetation and waits for a passing animal | True. Holding out the front legs is standard tick behaviour; I didn't get a direct quote for it | ECDC · Lyme Disease Action |
| Sensors on the front legs pick up breath, warmth and smell | Supported: the organ has carbon dioxide, temperature and chemical receptors. Sensing heat from a distance was shown in other tick species; I found no proof for this one. The wording is fine | PMC7616434 · ECDC · https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6707551/ |
| Rubbing past grass can charge fur, like a balloon on hair | Supported as a general statement about animals | Bristol release |
| Charged rabbit fur pulled young ticks through the air in a lab | True (a rabbit foot charged by rubbing it on acrylic) | PMC7616434 |
| "gaps several times their own length" | True ("several millimeters or centimeters") | PMC7616434 · Bristol |
| How often it happens outdoors isn't known yet | Holds: I found no field study either | Search, December 2026 |
| Crawls to his ear and feeds | Possible, but uncommon for this species at this stage (2 of 65). Fix `facts.md` row 12 | https://pmc.ncbi.nlm.nih.gov/articles/PMC11846248/ |
| Drinks for days, "usually around a week", drops off, becomes an adult | Supported: "a few days" and "5 to 7 days" on the same page | Lyme Disease Action · ECDC |
| "weeks or months later" | Plausible. I did not open the lab-rearing paper | Cited in `facts.md` |
| Check ears, under the collar, between the toes | True (part of a longer list) | https://www.cdc.gov/ticks/prevention/preventing-ticks-on-pets.html |
| Remove a tick right away | True | Same CDC page |
| Some ticks carry diseases, Lyme is one | Well established. I did not open a separate source | Cited in `facts.md` |
| Tweezers close to the skin, straight up; tool: slide under, turn | Both true, for **different tools**. The picture mixes them (item 1) | https://www.cdc.gov/ticks/after-a-tick-bite/index.html · https://pdsa.org.uk/pet-help-and-advice/pet-health-hub/conditions/how-to-remove-a-tick-from-a-dog-or-cat |
| Don't squeeze | True, meaning the tick's **body** | CDC · PDSA |
| Tick in a closed jar | True (sealed container) | CDC |
| "It takes a few minutes" | Common sense, no source. Harmless | none |

## Could not verify
- Anything by ear: voice quality, how "Lentil" is pronounced, whether the effects feel right, whether the fast lines feel rushed. Measured loudness is good: −14.0 LUFS, true peak −2.3 dB, no silences.
- The paper texts were read through a page-reading tool, not line by line. The percentages in item 12 came back the same in two separate readings, but check the table once before editing `facts.md`.
- Sources I did not open: the National Geographic quote, the UK Big Tick Project, the rearing paper and the dog-gait paper.
- Smooth motion at 30 frames per second. I saw strips of 2.5–7 frames per second, not playback.

No project files were changed, and my temporary folder has been deleted.

**Suggested order:** items 1–4, then 5, 6, 8, 9 and 10. Render strips of the side-view feeding and pull, the drop, and the sniff before the next full render. After that it needs one short second pass on those scenes only.
