# e020 judge, pass 1 (first render, before Mochi's body was redrawn)

## Verdict
A charming, honest, easy-to-follow episode. The hook frame is strong, the hedges are good, the story runs from behaviour to mosquito to unproven idea, and the sound measures clean. **Not publishable as-is; publishable after a short fix pass.**

Two things block it:
- Mochi's legs come apart in the roll, which is the signature move.
- The grey cat introduced as "hardly reacts" is the same cat that blissfully rubs on silver vine 25 s later.

Just behind those, the lick, chew and rub barely happen on screen. The label on the blood test, the "asleep" label and the closing line also say something slightly different from their sources.

**How I judged it**
- Everything visual below comes from frames extracted from the MP4 (md5 `d5c70552…`, 78.23 s). I did not run the judge kit, because its key frames are drawn from the current code.
- `scenery.cheek_leaves` is in the current code, but I do not see it in this video. Some rub fixes may already be under way; I have not checked them.
- `review/checks.md` is older than the MP4 (12:40 against 12:58) and says "no MP4 in out/ yet", so the automatic video and audio checks have never run on this file. I measured the basics myself:

| Check | Result |
|---|---|
| Loudness | -14.1 LUFS |
| True peak | -2.5 dBTP |
| Gaps of 0.7 s or more below -45 dB | none |
| Near-frozen half-seconds (caption band and badge masked) | none |
| Black frames | only the last two, in the closing fade |
| Format | 1080x1920, 30 fps, H.264 + AAC |

There are no earlier judge reports for this episode. I cannot hear audio.

## Scorecard (1–10)
Facts 8 · Science visuals 7 · Story clarity 8 · Visual polish 6.5 · UI/UX 8 · Pacing & audio 7.5 · **Overall 7.5**

## Must fix (blocks publishing)
1. **[18.37–18.75 s, frames 551–563] Mochi's legs break during the roll.**
   - Problem: the hind legs cross through each other (about 18.43), and a leg becomes a footless stump (18.50). Between two neighbouring frames (about 18.53 to 18.57) both hips and one foreleg jump from below the body to above it, while the other foreleg still points down. Near 18.73 the near thigh flips back down.
   - Why it matters: this is the moment the whole video promises, at close range in a silent pause. It reads as a glitch. Repeat lesson: "look frames hide the arrivals".
   - Fix: the knees and elbows flip bend direction halfway between the SIDE, TURN and BACK poses. Add one or two in-between poses with all four legs tucked to the belly, keep the bend direction fixed until the paws are above the body, then open the legs. Check every frame from 18.2 to 19.0 s. The get-up at 66.3–67.3 s looked fine in the frames I sampled.

2. **[24.5–28.3 s, then 48.97–58.7 s] The cat that "hardly reacts" is the cat used in the Japan test.**
   - Problem: it has the same grey coat, cap, white tail tip and amber eyes. At 51–54 s it rubs with eyes shut, under "a plant with the same effect". It is then also both sleeping cats.
   - Why it matters: a viewer will think the indifferent cat changed its mind, or that the video contradicts itself. Sound-off viewers have only the picture.
   - Fix: give the test cats another coat, for example black-and-white or ginger. Both sleeping cats can share that coat.

## Should fix (clearly better)
1. **[11.6–16.8 s and 43.5–44.9 s] Lick, chew and rub have almost no contact** (repeat lesson: every narrated verb needs a visual payoff).
   - *Lick:* the tongue shows for about 6 frames (11.77–11.93 s) and hangs down over her own chin as a pink oval. No leaf moves.
   - *Chew:* only tiny green specks beside her smile. No leaf is held in her mouth, even in the second close-up at 43.5 s.
   - *Rub:* her head slides in front of the plant, and the leaves hardly bend or drag.
   - Fix: put one clear leaf edge at her mouth and lick it two or three times. For the chew, clamp a leaf in the mouth and make it shorter. For the rub, lay leaves over the cheek that move with it.
   - The line is also rushed: "She licks them," is on screen for 0.63 s. A 0.3–0.4 s beat between the three actions would give them room.

2. **[21.3–24.5 s] "measured in the blood of five cats" loses its qualifier.** The rise was measured with silver vine's chemical (nepetalactol), not catnip. `facts.md` says "not measured" for catnip, yet the label sits over a cat in catnip. Fix: "measured in five cats, with silver vine".

3. **[71.35–73 s] "…and terrible to Poppy" goes beyond its source.**
   - The episode's own source (Melo 2021) found the aversion runs through an irritant sensor. Smell "appears to play little role" in those tests.
   - The main claim at 39 s ("irritating") is right; the closing line turns it into a bad smell.
   - Better: "For now, she smells lovely to herself, and irritating to Poppy."
   - This needs the owner's OK and a re-voice. If the line stays, record it in `facts.md` as a joke, not as "U21, M21".

4. **[56–59 s] "all fast asleep for the ten-minute test" hides that the cats were sedated.**
   - It reads as a nap. The paper says they were anaesthetised with medetomidine.
   - Fix: "given a sleeping drug for the ten-minute test", at the same 34 px size.
   - On the same card most mosquitoes sit along the back, but only landings on the **head** were tested. Move the landing points to the head and ears.

5. **[39.4–43 s and 71.4–73.4 s] Poppy's reaction reads wrong.**
   - On "irritating" (39.4–39.7 s) her eye closes in a soft U, which looks happy. It happens again at 71.5–71.9 s on "terrible" (repeat lesson from e009).
   - On "turns away" she does not turn. She tips her nose up and flies on in the same direction, over the fur. At the end she also crosses past Mochi and leaves over the plant.
   - Fix: use a squeezed ">" eye or keep it open. Have her back off up and to the left, the way she came, before climbing. A wider loop back by rotation also works. Do not mirror-flip her.

6. **[30.2–32.6 s] The oil lens points at the wrong place.**
   - The marker sits on her cream belly/flank, which no leaf touches, while the lens shows striped caramel fur.
   - The evidence is for oil on the **face and head**, transferred by rubbing.
   - Fix: put the marker on the cheek or caramel head cap beside the plant, and match the lens fur to that spot.

7. **[65.7–68.8 s] The safety label has no subject and arrives on an unrelated line.**
   - "no substitute for flea, tick or heartworm medicine" plays over "After about ten minutes, Mochi has had enough". The words "catnip" and "mosquito" are not on screen, so *what* is no substitute is unclear.
   - Fix: "catnip can't replace flea or heartworm medicine". That is shorter, so it can be larger than 34 px.

8. **[45.4–46.6 s] The leaf card briefly teaches the opposite.** The whole leaf gives off its scent dot about 1.2 s before the chewed leaf gives off anything. Start both with one dot, then let the chewed leaf burst to twenty on "twenty". The final 1 against 20 count is correct and very clear.

## Nice to have
1. **[51.4–54.9 s]** The "silver vine" tag floats well above the branch with nothing linking them. Drop it to just above the leaves, or add a pointer.
2. **[0–5.3 s]** Mochi is already on her back at frame 0, so "can turn a calm cat upside down" shows no turning. That is fine for the thumbnail, but a bigger wriggle on "upside" would help.
3. **[68.8 s]** Evening Mochi has a white chest and paler fur that daytime Mochi lacks. Match the two drawings. The evening tint also makes her muddy grey; a little more light on her face would help the last shot.
4. **[70–73 s]** "Lovely to herself" shows her resting with eyes closed. I saw no sniff or lick of her own fur. One visible sniff would carry the joke.
5. **[42.95–43.5 s]** After Poppy leaves, the tip of her tail lingers at the right edge over an empty shot. Clear her fully or cut 0.3 s sooner.
6. **[61–65 s]** "leopards, jaguars and lynx do it too" is true, but it comes from five zoo animals given silver vine's chemical, and here it sits beside a catnip plant. "seen in zoo leopards, jaguars and lynx too" is safer.
7. Yellow-green balls mean oil in the lens and scent on the leaf card, while scent elsewhere is wavy lines. One mark per meaning would be cleaner.

**On the automatic warnings**
- *Still scene:* I disagree that the six flagged scenes are near-dead. The Japan, sleeping-cat, idea, evening and end-card shots all have visible movement. The leaf card is the weakest, from 45 to 46.6 s, and Should-fix 8 cures it.
- *Pause of 1.7 s on the roll:* justified.
- *Pace of 182 words per minute and the 0.63 s caption:* real, and they cause part of Should-fix 1.

## What works (keep doing this)
- The first frame: an upside-down cat, big eyes and a clear title, all inside the safe zone.
- Careful wording: "can", "seems to", "about one in three", "hardly reacts", "may be why… hasn't been proved".
- Keeping the catnip and silver vine evidence apart in the narration.
- The unproven idea drawn on paper with an arrow and a question mark.
- Poppy at true size with a lens on her, and the 1 against 20 scent card.
- The grey cat's deadpan sniff and exit.
- Hard cuts between shots of the same cat, so no ghosting. Captions are readable and centred, and no label collides with them.
- Scientific names only on the end card, which holds for over 4 s. No questions and no spoken sound words.

## Fact-check table
| Claim (as narrated/shown) | Verdict | Source |
|---|---|---|
| A sniff can turn a calm cat upside down | Correct; "can" is needed | Bol 2017 https://pmc.ncbi.nlm.nih.gov/articles/PMC5356310 · Uenoyama 2021 https://pmc.ncbi.nlm.nih.gov/articles/PMC7817105/ |
| Catnip is in the mint family | Correct; scalloped, heart-shaped grey-green leaves. The card's flat-based leaf could be more heart-shaped | https://extension.illinois.edu/herbs/catnip |
| Sniffs, licks, chews, rubs chin and cheeks, rolls | Correct. Sniffing, licking, chin/cheek rubbing and rolling are on Bol's list; damage by cats is in the 2022 study | Bol 2017 · https://www.eurekalert.org/news-releases/955589 |
| Scent seems to set off feel-good chemicals; "five cats" | Narration fine. **Label misleading:** 5 cats, P = 0.034, with silver vine's nepetalactol | Uenoyama 2021 |
| About one cat in three hardly reacts | Correct: about 68% of 100 cats responded. A 2017 study argues all cats respond, many only quietly, so "hardly" is the right word | Bol 2017 · Espín-Iturbe 2017 https://agris.fao.org/search/en/records/65dfebe863b8185d9caff9b5 |
| Very young kittens don't roll in it | Supported: only juveniles and adults showed active responses. I saw a search summary only and could not confirm the "under 3 months" cut-off | Espín-Iturbe 2017, as above |
| Oil from the leaves gets into her fur | Supported indirectly (the amount was below the detection limit). Shown on the belly; the evidence is for face and head | Uenoyama 2021 |
| Poppy needs blood for eggs; only females bite | Correct | CDC https://www.cdc.gov/mosquitoes/about/life-cycle-of-aedes-mosquitoes.html |
| The scent is irritating to mosquitoes; tested on dengue and malaria mosquitoes | Correct (*Aedes aegypti*, *Anopheles gambiae*) | Melo 2021 https://pmc.ncbi.nlm.nih.gov/articles/PMC8764911/ |
| A damaged leaf gives off about 20 times more scent | Correct for catnip (silver vine: about 10 times). Checked in the press release, not the paper | https://www.eurekalert.org/news-releases/955589 |
| Scientists in Japan tested cats with silver vine | Correct | Uenoyama 2021 |
| Fewer mosquitoes landed on cats that had rubbed | Correct (P = 0.019). Landings counted on heads only | Uenoyama 2021 |
| "all fast asleep for the ten-minute test" | **Misleading:** the cats were anaesthetised | Uenoyama 2021 |
| 3 against 6 mosquitoes on the card | Fair as a picture; "about half" comes from the test with the pure chemical | Uenoyama 2021 |
| May be why cats began this; not proved | Correctly hedged | Uenoyama 2021 |
| Leopards, jaguars and lynx do it too | True of 1 leopard, 2 jaguars and 2 lynx, given nepetalactol | Uenoyama 2021 |
| About ten minutes, then enough | Correct: most lost interest within 10 min; the usual range is 5–15 | Uenoyama 2021 |
| No substitute for flea, tick or heartworm medicine | Sound advice. The source covers heartworm only, so add one for fleas and ticks | American Heartworm Society https://www.heartwormsociety.org/images/Think_12_PDFs/Natural-Fact-sheet.Final.pdf |
| "Smells… terrible to Poppy" | **Overstated:** irritation, not a bad smell, in the cited tests | Melo 2021 |

I found no errors in the upload text (`c:\dev-projects\TeenyTinyology\episodes\e020_catnip\out\post.md`). I changed nothing in the project and deleted my temporary files.
