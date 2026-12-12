# e010 judge report — pass 1 (MP4 010-the-shrimp-that-turned-red_illustrated.mp4, 81.2 s)

## Verdict
This is a strong episode. The story is clear and closes its loop, the hook works, scale is handled honestly, and the sound measures clean. It is **not publishable as-is, but it is close**. One on-screen label is factually misleading, and two dissolves show two Lychees at once (a repeat lesson). Both can be fixed without touching the voice. **No narration line needs to change.** "She can live longer" holds up: a 2015 peer-reviewed paper states it for this exact worm and shrimp.

Pass 1, so there are no earlier reports to compare with. I looked at all 14 sheets, selected key and safe-zone frames, and about 50 extra frames pulled from the MP4. I can't hear audio, so sound is judged from measurements only.

## Scorecard (1–10)
Facts 8 (9 once the label is fixed) · Science visuals 8 · Story clarity 9 · Visual polish 7.5 · UI/UX 8 · Pacing & audio 8.5 · **Overall 8**

## Must fix (blocks publishing)

1. **[52.1–55.8 s, `safezone_08_052.51.png`] The label "not tested yet: it's their best guess" is misleading.**
   - The colour idea has been tested, though not with flamingos. Sánchez, Hortas, Figuerola & Green 2009 (*Ethology* 115:196–200, "Sandpipers Select Red Brine Shrimps Rich in Both Carotenoids and Parasites") gave 10 *Calidris* sandpipers 20 red and 20 pale shrimp. They recorded "a strong preference for red, infected shrimps". I read the abstract, not the full paper.
   - The National Geographic line behind facts.md row 10 ("haven't done the critical experiment") appears to be about shrimp swarms and flamingos, not colour choice.
   - Fix the label text only. For example: **"in one test, sandpipers picked the red ones"**. Safer still: "tested with sandpipers, not yet with flamingos". I found no flamingo test, but that is absence of evidence.
   - The narration "Scientists think that makes her easier to find" stays correct for flamingos. No re-voice.
   - Also correct `out/post.md` ("although nobody has tested it directly yet"), facts.md row 10, and the label table row.

2. **[59.3–59.75 s and 65.5–65.9 s] Two Lychees on screen during the dissolves (REPEAT: "use a cut when the same character is in both shots", e001, e007, e009).**
   - At 59.4 s a ghost flamingo facing left overlaps the lake Lychee, and the ghost algae sit inside Tilly's lens.
   - At 65.6–65.75 s it is worse: two crossed flamingos facing opposite ways, plus a ghost red Pepper, just as "Inside him…" starts.
   - Fix: `transition="cut"` on `s_colour` and `s_grown` (the only two scenes using the default fade after the hook). Alternatively, dissolve to empty parchment and bring Lychee in after it ends.

## Should fix (clearly better)

1. **[17.6–18.0 s and 70.5–70.95 s] The dropping looks like an egg.** It is a smooth, cream, outlined oval leaving the tail, right after "she swallows an egg" and again right after "makes eggs of her own". With the sound off, it reads as a flamingo laying an egg. In `dropping()`, drop the outline and the oval. Draw an irregular white-and-olive-brown streak, or two or three uneven blobs.

2. **[4.6–6.9 s] The tag "her real size" has the wrong "her".** Pepper has no name yet, and the caption says "the worm is waiting for a flamingo". So the tag reads as the *worm's* size, and "real size" isn't literal on a phone either. Change it to **"the shrimp, to scale"**. At 39.7–42.6 s, "Pepper, real size" would be better as "Pepper, to scale".

3. **[24.0–24.3 s, in the lens] The hatchling-to-young change shows two faces stacked.** There are four eyes, two hook crowns and doubled cheeks, on Tilly's introduction beat. The same thing happens at 66.45–66.75 s, when the young worm and the adult overlap with two heads. Fade the old face out before the new one appears, or hide the swap behind the existing sparkle or a squash-pop.

4. **[47.95–50.4 s] "Tiny combs in his beak strain out the food" plays over a nearly closed beak.** The combs only show properly at 55.6–56.6 s, after the label has gone. This is the visual-payoff repeat. Open the bill once, fairly wide, around 48.5–49.5 s, or move the label to the scoop.

5. **[47.8–55 s] "Pumping water" is hard to see, and the water dots sit on top of the beak.** The white specks are painted over the black bill tip and the pink base, so they read as dust (48.6, 50.8, 53.0 s). Draw the intake dots behind the bill or only outside its outline. Make the outflow a few clear streaks leaving the bill's edge.

6. **[52.1–55.5 s] The top label lies across Lychee's cheek blush and forehead.** The camera push to 1.25 lifts his head into the label. Keep the zoom at about 1.0–1.08 for this line, or aim the push lower, so the centred label sits on open water. Re-check its whole window after changing the text.

7. **[59.7–62.3 s] "algae and brine shrimp" touches Lychee's neck.** Its right edge covers the neck outline at about x 485, right where the orange pigment dots travel down. Move the label about 40 px left, or put it above the algae.

8. **[7–9.8 s, 27.5–34 s] A background shrimp swims behind the caption bubble.** The lower-left one (`MATES[2]`, y 1600) has its eyes and whiskers poking out beside the text (8.6, 30.5, 33.2 s). This is the "face under the caption band" lesson. In these zoomed shots, move it to about y 1750 or further left.

## Nice to have

1. **[42.5–46.6 s, 57.5–59.3 s, 65.9–69.8 s]** White water glints are painted over Lychee's body, and over the belly x-ray (`key_068.99.png`), although his body is above the water. Draw the surface glints behind the bird and keep only the underwater tint in front.
2. **[37.6–39.3 s]** The flamingo leg is a good idea, but it reads as a pink pillar or tree trunk until the next cut. A slow ripple or a puff of sediment as it lands would sell "a leg stepped in". Also, `far_leg`'s docstring says it is "about as wide as she is long", but it is drawn 330 px wide against her ~540 px.
3. **[56.5–56.8 s]** Pepper turns transparent while the bill is still open (56.65 s), so she seems to dissolve. Hold her opaque until the bill covers her at about 56.75 s.
4. **[74.9–75.4 s]** The last egg ends up over Pepper's right eye. Stop it just in front of her mouth, which also makes the loop clearer.

**Automatic checks:** 0 ERRORs. I'd accept all five WARNs:
- The frame-0 echo is the thumbnail title and is gone before it competes.
- The end card is calm but Tilly still sways.
- The pace was approved by ear.
- "droppings." alone works as a reveal.
- 0.88 s versus 0.9 s is not noticeable.

Sound measures −14.0 LUFS, −2.6 dB true peak, with no silent gaps. The sound effects fit visible actions on paper.

## What works (keep doing this)
- **Hook:** one red shrimp among clear ones, the title on frame 0, the voice at about 1 s, and the worm revealed in the lens on "worm".
- **Honest scale:** the 6 px shrimp beside the bird, the half-millimetre worm, and the lens used only for faces.
- **The colour twist (59.5–65 s)** is careful: the pink comes from his food, and "helped turn Pepper red" leaves room for the other pigment. Nothing suggests the worm makes flamingos pink.
- **Feeding pose:** head truly upside down, bill pointing back at his feet, nostril on the half that is now underneath.
- **Cause and effect on the body:** orange drops fill in gradually, the egg pouch empties on "stops making eggs", and the background shrimp keep theirs.
- **The ending** returns to a clear shrimp with no moral and no question.
- **End card:** species named and described plainly, readable for more than 4 s.

## Fact-check table

| Claim (as narrated/shown) | Verdict | Source |
|---|---|---|
| This shrimp is red because of a worm; normally see-through | Correct. "uninfected individuals are practically transparent" | https://pmc.ncbi.nlm.nih.gov/articles/PMC4777290 |
| Orange drops of fat, and she turns red | Correct and well hedged. That paper also credits haemoglobin; Amat 1991 argued against it, so don't harden the wording | same; https://hal.sorbonne-universite.fr/hal-03039955v1/file/VOLUME_1991_41_fasc4_p237-244.pdf |
| She swallows an egg from flamingo droppings | Correct. Droppings are "the primary source" of eggs | https://pmc.ncbi.nlm.nih.gov/articles/PMC13735564 |
| Hatches and settles inside her | Correct. It goes through the gut wall into the body cavity, mostly the thorax | same |
| She stops making eggs | Correct for this story. Not every infected shrimp in the wild is affected | same; HAL paper above |
| **She can live longer** / "in a lab study, infected shrimp lived longer" | **Supported; upgrade row 8 from "snippet only".** A 2015 PeerJ paper: "*A. parthenogenetica* infected with *F. liguloides* live longer than uninfected ones", citing Amat 1991. The Amat abstract (via search results) reports higher survival over four months in the lab. NatGeo: "It also lengthens their lives." All trace largely to one lab study, so keep "can" and the label. I could not open Amat's full text | https://pmc.ncbi.nlm.nih.gov/articles/PMC4493677 ; https://link.springer.com/article/10.1007/BF00025985 ; https://www.nationalgeographic.com/science/article/parasites-make-their-hosts-sociable-so-they-get-eaten |
| A young tapeworm: half a millimetre long | Correct. 0.43–0.49 mm measured, not counting the tail | HAL paper above |
| Has to get inside a flamingo to grow up | Correct. Flamingos are the final host | https://pmc.ncbi.nlm.nih.gov/articles/PMC13735564 |
| Eats head upside down, pumping water; combs strain the food | Correct | https://nationalzoo.si.edu/animals/news/why-are-flamingos-pink-and-other-flamingo-facts |
| Scientists think red makes her easier to find | Correct as narrated | https://doi.org/10.1111/j.1439-0310.2008.01601.x |
| **"not tested yet: it's their best guess"** | **Misleading. Tested with sandpipers, which strongly preferred red** | same |
| Lychee's pink comes from his food; the same kind of colour | Correct (carotenoids from algae and brine shrimp) | National Zoo, as above |
| Grown up: about 5 cm long, 2 mm wide | Matches facts.md row 14 (Schuster 2019). I did not re-read that paper | https://www.zin.ru/journals/parazitologiya/content/2019/prz_2019_6_1_Schuster.pdf |
| End card: *Flamingolepis liguloides* | Fine. Amat 1991 also lists *F. dolguschini* as the same species, which supports row 15 | HAL paper above |
| About 1 cm, swims belly-up, saltier than the sea | No problem seen. Rests on facts.md rows 3–4; not re-checked | facts.md |

**Suggested lesson for `docs/judge-lessons.md`:** "'Not tested yet' is an absolute claim. Search for the test itself, including with other predators, before printing it. A journalist's remark about one experiment doesn't cover the whole idea."

No project files were changed, apart from the review packet regenerated by `judge_kit` in `c:\dev-projects\TeenyTinyology\episodes\e010_flamingo_tapeworm\review\judge\`. My extra frame grabs are in `C:\Users\yarde\AppData\Local\Temp\claude\s\393581908466\scratchpad\judge\`.
