# e034

Judge pass 1. `C:\dev-projects\TeenyTinyology\episodes\e034_coral_colours\out\034-why-coral-reefs-are-colourful_illustrated.mp4` (89.8 s). The packet is newer than the MP4, so I did not rebuild it. This is the first pass, so there are no earlier items to check off.

## Verdict
A strong episode. The reef is beautiful, the narration is honest and well hedged, and the story is easy to follow. I found **no factual error in the narration, so nothing needs re-voicing**.

It is not publishable as rendered. Two pictures work against the science, both in the second half where the title question gets answered:
1. Sherbet's pink vanishes together with the algae, 15 s after we are told the pink is her own.
2. "Six months later" plays for about 1.5 s over a fully white reef.

Both are small code or label fixes. After those two it can be published. The first five "Should fix" items would lift it clearly, and S1 to S3 sit in the same 10 seconds.

## Scorecard (1–10)
Facts 9 · Science visuals 7.5 · Story clarity 8 · Visual polish 8 · UI/UX 8.5 · Pacing & audio 8.5 · **Overall 8.2** (about 9 after Must fix and S1 to S5)

## Must fix (blocks publishing)

**1. [59.6–62.7 s, `s_lost` / `faded()`] Her own pink disappears along with the algae, unexplained.**
- **What happens:** At 42.4–47 s we learn "The pinks and purples, Sherbet makes herself", with the label "pink and purple: her own". At 60–62 s the algae leave and the pink fades at the same time. The narration gives one reason: "The white stone shows through her."
- **Why it matters:** An attentive viewer concludes that the pink came from the algae after all, or that the video contradicts itself. This is the exact overclaim `facts.md` row 9 tries to avoid, made by the picture.
- **What the science says:** Both outcomes are real.
  - Heat can lower the coral's own pigment, "sometimes as a precursor to bleaching" (Frontiers 2023). In *A. millepora* itself, a gene for such a pigment protein drops within 6 hours of heat (Smith-Keune & Dove 2008).
  - GBRMPA says bleached corals look either white, or bright yellow, pink, blue or purple from their own "sunscreen chemicals".
- **Fix (label only):** Add "too much heat can fade her pink too", about 61.3–63.6 s, at the usual top spot. Let the pink finish fading under that label: brown goes first (59.5–61), then pink (61.2–62.6). The two-step fade shows that they are two separate colours.
- **Optional:** Add one sentence to `post.md`: "Some bleached corals turn bright pink, blue or yellow instead of white." Add both sources to `facts.md`.

**2. [75.4–76.9 s, `s_back`] "Six months later" is shown on a bleached reef.**
- **What happens:** From 75.4 s the label says "the same reef, six months later" and the caption says "Six months later,". The reef stays completely white until about 76.9 s. With the sound off this says the reef was still white after six months, which is the opposite of the study.
- **Second problem:** The label also repeats the caption almost word for word (known lesson: no echoes).
- **Fix:**
  - Start the colour wave on "Six" instead of "nearly": `wave(t, SIX - 0.1, 1.05, 1.15, back=True)`. The hero colony is then coloured by "later", and the rest fills in on "nearly all of them".
  - Change the labels to the real dates: "Keppel Islands, April 2020" in `s_2020` and "October 2020" in `s_back`. The study tagged colonies 18–21 April and re-surveyed them 7–17 October 2020. Two dates explain the time jump without repeating the caption.

## Should fix (clearly better)

**S1. [69.8–70.7 s, `s_few`] The algae slide out from behind Butter like stacked coins.**
- At 69.95 and 70.15 s, full-size faceless algae emerge from behind Butter and her twin. They cross the cell walls, overlap her, and end up about 1.4x bigger than she is. The outer pair does the same behind the inner pair (70.3–70.5 s).
- On "fill her up again", the key action of the recovery, this reads as a layering glitch.
- **Fix:** Never let an alga cross a wall or pass behind another one. Each empty cell gets its own small alga (Butter's size after dividing, about 0.66), clipped to that cell. It pops in with a small `back_out`, then divides once. Order: 1, -1, 2, -2.

**S2. [70.2–71.0 s] We never see Sherbet get her colour back.**
- The line is "fill **her** up again". We see a few cells, then a hard cut to a reef in full colour. The main character stays white from 62 s until the end card, so her story has no ending.
- **Fix:** At about 69.95 s ("her up again") cut to the Sherbet close-up and wash golden brown back into her (`algae` 0.05 → 0.9 over about 0.8 s), with a smile and pink just starting in the tips. Hold until about 71.0 s.

**S3. [70.72–73.4 s, `s_2020`] The bleaching seems to happen twice.**
- Right after "fill her up again" the reef is fully coloured, so it looks like the recovery. Then it turns white again. That is confusing with the sound off.
- The scientists also tagged the colonies at the height of the bleaching, not while healthy.
- **Fix:** Start the scene already part-way through bleaching (about 35–45% white, warm greenish water) and let it finish on "turn white". With the "April 2020" label this is also closer to the study, and "watched" can stay as spoken.

**S4. [78–79.3 s, `wback`] Some corals are still snow-white six months later (one right beside the hero colony).**
- The study says the opposite. The survivors averaged a score of 5 out of 6, and only two colonies were still even mildly pale (score 3). About 6.5% had died. GBRMPA's bleaching diagram shows dead coral overgrown by turf algae, not white.
- **Fix:** Make those few slightly pale (about 0.3–0.4 of the white state), or one or two dull grey-green and fuzzy. Keep them away from the hero colony.

**S5. [77.5–79.3 s] The recovery ends a little too rosy.**
- "Nearly all of them had their colour back" is correct, but the same study's headline is the hidden cost: about 21% fewer eggs across the population. The description says this and the video does not.
- **Fix:** Chain a label after "October 2020", from about 77.4 s to the cut: "but they made fewer eggs that year" (about 1.9 s).

**S6. [10.5–11.9 s, `s_rice`] She looks twice as wide as the rice.**
- The line is "about as wide as a grain of rice", but her tentacles span about 2x the grain. The bracket measures only her cup. ADW's 1–2 mm is for the polyp.
- **Fix:** Match the open tentacles to the grain. Make the grain wider (`RW` about 330), set her to `s` about 0.82, and make the bracket as wide as her tentacles.

**S7. [21.2–22.5 s, `s_joined`] "One coral" is shown as a whole reef.**
- The zoom-out ends on dozens of colonies, so "make up one coral" has no clear subject. It also says the wrong thing about what one coral is.
- **Fix:** Stop the zoom-out at about 1.8–2x, so the big pink colony fills the width. Or add a `tag` "one coral" pointing at it, from about 21.2 s to the cut.

**S8. [5.43 s, hook → `s_meet`] The white reef snaps back to full colour in one frame, in the same framing.**
- It looks like a dropped frame and undoes the hook.
- **Fix:** `zoom_reef` already takes `white`. Let colour flow back over the first 0.35–0.4 s of the push-in, so it reads as "back to the start".

**S9. [39.5–42.1 s, `s_home`] Butter looks shocked on "they get a safe home".**
- `munch=0.6` gives a round "o" mouth for the whole line. It reads as alarm, not eating.
- **Fix:** Pulse the mouth only when a speck reaches her (about 0.2 s each) before "safe". From "safe home" on, give her a closed smile and a slow, content blink.

**S10. [25.9–27.9 and 67.5–69.2 s] Butter's tag line is hard to read.**
- "a coral alga, 0.01 mm wide" is about 25 px (`tag` uses 0.62 x 40), below the series minimum of 34 px. It is thin orange italic on a cream bubble over cream cells. It is also the only place her real size is given.
- The automatic check does not catch this because it records only the main text size.
- **Fix:** Use a larger tag for Butter here (`size` about 56 gives about 35 px), or a separate 40+ px label "0.01 mm wide" in the water above. "one polyp of a branching coral" (6.4–9.4 s) has the same size problem but better contrast.

## Nice to have
- **[28.2–28.6 s]** In the zoom-out, the flat cell strip floats across the sloping skin. Half-transparent gold rings and a dark outline show through it. Rotate the strip to the slope (about 25–30 degrees) as it shrinks, and fade it out sooner (about 0.15 s).
- **[37–39.4 s]** The label "she also catches food with her tentacles" has nothing to point at, and it competes with "most of Sherbet's food comes from them". `sherbet.draw` already has `catch` and `food`, so curl one tentacle in with a speck. Or shorten it to "she catches a little food too".
- **[59.3–61.3 s]** The neighbours' algae clearly leave through their mouths. Sherbet's start beside her cheeks, near her lower tentacles. Start a few just under her lip, and keep her mouth open until the last ones have left; it closes at about 61 s.
- **[64.4 s]** `boing` on "hungry" is a joke sound on the saddest word. Drop it or use a soft falling tone.
- **[33.5–35 s]** The thumb tip sits only about 20 px from the badge. Move the thumb and patch pair about 30–40 px right.
- **[85.3–89.8 s]** On the end card, everything sits in the top 65% of the frame. The plate is at about y 1180 on screen; the series rule says about 1400. e030 and e034 share 1180 and e033 uses 1200, so this is a series choice.
- **Automatic warnings:** I agree with all of them as warnings. The rice and million cards look fine by eye. The four captions under 0.9 s belong to unbroken sentences and read fine. "algae drawn larger than life" could start at about 28.8 s to reach 2 s.

## What works (keep doing this)
- The hook: a glowing reef fading to white, with the title on frame 0 and voice at 1.05 s. The cover is excellent.
- The colour code holds through the first two thirds: gold is algae, pink is hers, white is stone. The 42–47 s beat (gold alone, then pink added) is the clearest picture of this idea I have seen.
- Careful wording: "can turn white", "most of", "helped", "Scientists think", "in time", "nearly all".
- The white stone is drawn under the cells from the start, so "shows through her" is already understood.
- The space shot has Australia on the correct side with the reef running north, then Butter in the lens. It is a lovely ending.
- Composition is centred throughout, and captions stay clear of labels and the app buttons. Loudness is -14.0 LUFS, true peak -2.3 dB, with no silent gaps.

## Fact-check table

| Claim (as narrated/shown) | Verdict | Source |
|---|---|---|
| A reef can turn white when its algae go missing | Correct, "can" is right | https://oceanservice.noaa.gov/facts/coral_bleach.html |
| A coral polyp is an animal about as wide as a rice grain / "about 2 mm across" | Correct: polyps average 1–2 mm. The picture measures the cup only (S6) | https://animaldiversity.org/accounts/Acropora_millepora/ |
| One mouth, a ring of tentacles, a stone cup she makes | Correct | https://flowergarden.noaa.gov/education/coralbasics.html |
| Thousands joined together make one coral | Correct ("hundreds to thousands"). The picture is unclear (S7) | same NOAA page |
| Body almost see-through | Correct ("actually transparent") | same NOAA page |
| Golden-brown algae live inside her | Correct | ADW page above; https://www.frontiersin.org/articles/10.3389/fmars.2023.1204843/full |
| Over a million in a thumbnail-sized patch / "about 1,400,000" | Correct for this species: about 1.4 million per cm² in healthy adults (abstract only) | Mieog 2009, https://researchportal.scu.edu.au/esploro/outputs/journalArticle/Quantification-of-algal-endosymbionts-Symbiodinium-in/991012820746302368 |
| Most of her food comes from them | Correct. Published shares differ (NOAA "up to 70%", GBRMPA up to 90% of energy), so "most" is the right word | NOAA Flower Garden page; https://elibrary.gbrmpa.gov.au/jspui/retrieve/fc2c582a-155f-427e-8cf9-e8351ea34b0c/Coral-Bleaching-Fact-Sheet.pdf (via search summary) |
| They get a safe home | Correct ("protected environment") | https://oceanservice.noaa.gov/education/tutorial_corals/coral02_zooxanthellae.html |
| "her waste helps to feed them" | Accepted from your `facts.md` row 8. I did not re-check it in a separate source | `facts.md` row 8 |
| Brown is from the algae, pink and purple are her own | Correct. Better than the common "algae give corals their colour" | Frontiers 2023 |
| Those colours work like sunscreen (scientists think) | Correct and well hedged. The 2013 paper called the role controversial; the 2023 review calls it well demonstrated in shallow water | https://eprints.soton.ac.uk/349897 (via search summary); Frontiers 2023 |
| (Shown) her pink vanishes when the algae leave | Possible but unexplained; some corals turn bright instead. **Must fix 1** | https://researchonline.jcu.edu.au/10092/ ; https://www.gbrmpa.gov.au/learn/reef-health/coral-bleaching (via search summary) |
| The sugar helped corals build the Great Barrier Reef | Fair ("helped"): NOAA links the algae's food to reef growth, and ESA says coral polyps built the reef | NOAA tutorial; https://www.esa.int/Applications/Observing_the_Earth/Earth_from_Space_World_s_largest_living_structure |
| More than 2,000 km long; visible from space | Correct | ESA |
| "over thousands of years" | Accepted from your `facts.md` row 18. I did not re-check it | `facts.md` row 18 |
| Too warm for too long: algae lost, stone shows, still alive but hungry | Correct | NOAA; https://www.southampton.ac.uk/news/2020/05/colourful-corals.page |
| The few algae left can fill her up again | Correct with "can". The direct study used another coral (*Porites divaricata*). Keep the returning algae unlabelled as a type | https://pmc.ncbi.nlm.nih.gov/articles/PMC2951366 |
| 2020: corals like her turned white | Correct: 76% bleached severely or worse. They were tagged at the peak, so "watched… turn white" is slightly loose but acceptable with S3 | Briggs 2024, open copy https://researchonline.jcu.edu.au/83562/1/83562.pdf |
| Six months later nearly all had their colour back | Correct. 6.5% died and egg output fell about 21%. The picture is wrong on timing (Must fix 2) and on the leftover white corals (S4) | same paper |
| Algae too small to see, 0.01 mm | Plausible and matches your `facts.md` row 17. I did not re-check the size separately | `facts.md` row 17 |

**Could not open:** Springer (login redirect), the Southampton PDF and the AIMS news page (both 403), and the text of the GBRMPA PDF. I used the open JCU copy of the 2020 study, NOAA, ADW, PMC and Frontiers instead. I cannot listen to audio, so sound is judged from measurements and the effects list only.

**Can it be published?** Not as rendered. Yes after Must fix 1 and 2. Re-check the new labels for overlaps, because both sit in busy label windows. No line needs re-voicing.

Scratch strips: `C:\Users\yarde\AppData\Local\Temp\claude\s\367332298066\scratchpad\judge_e034_p1\`. Most useful are `fill30.png` (S1), `cut5.png` (S8), `r_back.png` (Must fix 2) and `o_lost.png` (Must fix 1).