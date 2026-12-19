# e015 judge, pass 2

# e015 judge, pass 2

MP4 judged: `c:\dev-projects\TeenyTinyology\episodes\e015_catnip\out\015-why-cats-go-crazy-for-catnip_illustrated.mp4` (md5 `d02fdeb9…`, 79.37 s, rendered 13:40).

## Verdict
Much better than pass 1. Both blockers are fixed: the roll now holds together frame by frame, and the test cats are ginger, so the "hardly reacts" cat no longer contradicts itself. The labels and the closing line now match their sources, and I found no factual errors.

**Not publishable yet, because of one new bug from the lick/chew fix.** Mochi walks in with a catnip leaf already in her mouth and keeps it for 4 seconds, before the story has her meet the plant. It looks like a one-line fix. Since that needs a re-render, fix Poppy's paper-flip turn in the same pass.

**How I judged it**
- I built the judge kit and looked at all 14 sheets and a selection of the full-size key and safe-zone frames.
- I checked the roll frame by frame (18.1–19.7 s), plus both of Poppy's turns and the moment the leaf disappears. Other key moments I checked at 5–12 frames per second.
- I cannot hear audio.

## Scorecard (1–10)
Facts 9 · Science visuals 8 · Story clarity 8 · Visual polish 7.5 · UI/UX 8.5 · Pacing & audio 8 · **Overall 8**

## Must fix (blocks publishing)
1. **[5.31–9.33 s] Mochi arrives with a leaf in her mouth.**
   - **Problem:** from the first frame of her introduction a large leaf sticks out of her mouth, under the "a few minutes earlier" label and her name tag. It then vanishes in one frame, at about 9.37 s.
   - **Why it matters:** this shot should show a calm cat who has not touched the plant. It breaks "One sniff of this plant…" and the sniff, lick, chew order. It also sits beside her face in her introduction. Repeat lesson: "a fix is checked like new work".
   - **Cause:** in `mouthful()` (`episodes/e015_catnip/episode.py`, about line 278), the branch `elif t < RUB:` also catches every time before `SNF - 0.8`.
   - **Fix:** change it to `elif CHEW + 0.06 <= t < RUB:`. Then re-check 5.3–14.3 s.

## Should fix (clearly better)
1. **[about 42.33–42.43 s and 72.80–72.87 s] Poppy turns by being squashed flat and mirrored.**
   - **Problem:** `turned()` scales her width down to 16% and flips it. For two frames she is a paper-thin sliver with a slit eye, in the middle of the frame, on the word "turns". It happens again inside the lens on the last line.
   - **Why it matters:** this is the e007 lesson "never turn a character by scaling it through zero", and pass 1 asked for no mirror flip. It lasts only about 0.1 s, so I don't block on it alone.
   - **Fix, either:**
     - Turn by rotation only: she pitches up, climbs steeply and curves back to the left, leaving through the top-left. No flip is needed.
     - Draw one simple head-on pose and swap it in for the 3–4 narrow frames.

2. **[14.77–17.5 s] The new cheek leaves look pasted on.**
   - They fade in as see-through ghosts over her face and the plant (14.80–14.90 s).
   - Once solid, their pointed tips cut zigzag notches into her face. Around 15.2–15.8 s the white muzzle between two tips looks like a beak or fang, and a tip touches her far eye at about 15.1–15.2 s.
   - Fix: swing the leaves in from the plant at full strength. Let rounded leaf sides lie over the cheek, not the tips, and keep the eye and muzzle clear.

3. **[43.7–44.1 s] Empty shot after Poppy leaves** (pass 1 item, only partly fixed).
   - Her tail tip leaves at about 43.75 s, then there is only fur and green blur for about 0.35 s in a pause. She is mostly gone by 43.5 s.
   - Fix: start the chewing shot about 0.3 s sooner, or slow her exit.

## Nice to have
1. **[31.0–33.2 s]** The lens's dashed line runs across Mochi's face to the marker on her forehead. Put the marker on the cheek or the edge of the cap nearest the lens, or stop the line at her outline.
2. **[69.4–74.5 s]** Evening Mochi still has a white chest and a hard-edged back patch that daytime Mochi lacks. Open from pass 1.
3. **[28.98–31.7 s]** The caption breaks as "But as Mochi" / "rolls, oil from the leaves". Use `But as Mochi rolls,| oil from the leaves| gets into her fur.`
4. **[51.8–55.4 s]** The "silver vine" tag still floats well above the branch, over the cat's back, with no pointer. Move it just above the leaves.
5. **[19.10–19.13 s]** One small leftover in the roll: the near hind shin folds under the thigh in a single frame. It is hard to see at full speed, so only fix it if you are in that code anyway.
6. **[71.9–72.5 s]** The real-size Poppy passes behind the lens handle just before she turns. Shift the lens or her path by about 60 px.

**On the automatic checks** (0 errors, 9 warnings)
- *Still scenes:* I disagree for the Japan, sleeping-cat and idea cards, which all visibly move. The leaf card (45.5–49.6 s) is calm, but the burst to twenty carries it.
- *Catnip tag at 10.75 s:* its top is at y 187, still below the app's top bar (170). Fine.
- *Short captions (0.77 s and 0.87 s) and 183 words per minute:* real but minor.
- *1.7 s pause on the roll:* earned.
- The checks cannot see the leaf bug or the flip.

## Pass 1 items

| Pass 1 item | Status |
|---|---|
| Must 1: legs break in the roll | **Resolved** (tiny leftover at 19.13 s) |
| Must 2: "hardly reacts" cat reused in the test | **Resolved**, ginger test cats |
| Should 1: lick, chew, rub lack contact | **Mostly resolved.** Tongue laps the leaf three times; leaf is clamped and shrinks; leaves drag on the cheek. The fix brought in Must 1 and Should 2 above |
| Should 2: "five cats" label | **Resolved** |
| Should 3: "terrible to Poppy" | **Resolved**, re-voiced as "irritating" |
| Should 4: "asleep" and landing points | **Resolved.** The sleeping drug is stated and mosquitoes sit on the heads |
| Should 5: Poppy's reaction | **Partly.** Eyes stay open and she leaves the way she came, but by a mirror flip |
| Should 6: oil lens points at the belly | **Resolved**, now on the caramel cap (see the line across her face) |
| Should 7: safety label has no subject | **Resolved**, and readable for about 3 s |
| Should 8: leaf card teaches the opposite | **Resolved.** One dot each, then 1 against 20 |
| Nice 1: silver vine tag floats | Open |
| Nice 2: hook has no visible turn | **Improved**, a bigger wriggle on "upside" |
| Nice 3: evening Mochi's coat | Open |
| Nice 4: "lovely to herself" not shown | **Resolved**, she turns her nose to her own back |
| Nice 5: tail tip and empty shot | Partly, see Should 3 |
| Nice 6: zoo cats label | **Resolved**, says "zoo" |
| Nice 7: balls mean both oil and scent | Open, harmless |

## What works (keep doing this)
- The roll is now the best animation in the episode: bow, shoulder, hips, then paws opening.
- Frame 0: upside-down cat, big eyes, clear title, all in the safe zone. The cover also works.
- The lick: three clear laps on a real leaf edge.
- The grey cat's flat sniff and exit. Every unnamed cat now has its own coat.
- Labels carry the study's limits: five cats, silver vine, sleeping drug, zoo.
- The unproven idea sits on paper with an arrow and a question mark.
- The sound measures clean: -14.1 LUFS, true peak -2.0 dB, no silent gaps.
- Scientific names appear only on the end card, which holds over 4 s. No questions and no spoken sounds.

## Fact-check table

| Claim (as narrated/shown) | Verdict | Source |
|---|---|---|
| A sniff can turn a calm cat upside down; sniffing, licking, chin and cheek rubbing, rolling | Correct, "can" is needed | Bol 2017 https://pmc.ncbi.nlm.nih.gov/articles/PMC5356310 |
| Catnip is in the mint family | Correct. This page mentions blue flowers; the drawing follows the common white, purple-dotted form | https://extension.illinois.edu/herbs/catnip |
| Scent seems to set off feel-good chemicals; "measured in five cats, with silver vine" | Correct: beta-endorphin rose in 5 cats, P = 0.034. More exactly, with silver vine's pure chemical on paper | Uenoyama 2021 https://pmc.ncbi.nlm.nih.gov/articles/PMC7817105/ |
| About one cat in three hardly reacts | Correct: 68 of 100 responded | Bol 2017 |
| Very young kittens don't roll in it | Supported: no active response under 3 months. Search summaries only, full paper not read | Espín-Iturbe 2017 https://agris.fao.org/search/en/records/65dfebe863b8185d9caff9b5 |
| Oil from the leaves gets into her fur | Supported indirectly. The authors conclude rubbing transfers it; the amount was below what they could measure. Studied with silver vine's chemical | Uenoyama 2021 |
| Poppy needs blood for eggs; only females bite | Correct | CDC https://www.cdc.gov/mosquitoes/about/life-cycle-of-aedes-mosquitoes.html |
| The scent is irritating; tested on dengue and malaria mosquitoes | Correct. It works without touching, so turning away in the air is fair | Melo 2021 https://pmc.ncbi.nlm.nih.gov/articles/PMC8764911/ |
| A damaged leaf gives off about 20 times more scent | Correct for catnip (silver vine: 10 times). Press release only | https://www.eurekalert.org/news-releases/955589 |
| Scientists in Japan; fewer mosquitoes on cats that had rubbed | Correct: P = 0.019, heads only, *Aedes albopictus*, 10 minutes | Uenoyama 2021 |
| Given a sleeping drug for the ten-minute test | Correct in plain words (medetomidine) | Uenoyama 2021 |
| 3 against 6 mosquitoes drawn | Fair as a picture. "Half" comes from the pure-chemical test | Uenoyama 2021 |
| May be why cats began this; not proved | Correctly hedged | Uenoyama 2021 |
| Seen in zoo leopards, jaguars and lynx too | Correct: 1, 2 and 2 animals, with silver vine's chemical | Uenoyama 2021 |
| About ten minutes, then enough | Correct: most lost interest within 10 minutes; usual range 5–15 | Uenoyama 2021 |
| Catnip can't replace flea or heartworm medicine | Sound advice. The PDF would not open as text for me; a search summary of it agrees on heartworm. The flea half rests on the weaker source in `facts.md` | American Heartworm Society https://www.heartwormsociety.org/images/Think_12_PDFs/Natural-Fact-sheet.Final.pdf |
| "For now, she smells lovely to herself, and irritating to Poppy" | Fine as a light closing line; "irritating" now matches the source | Uenoyama 2021 · Melo 2021 |

The upload text (`c:\dev-projects\TeenyTinyology\episodes\e015_catnip\out\post.md`) has no errors.

I edited no project files. The judge kit refreshed its packet in `c:\dev-projects\TeenyTinyology\episodes\e015_catnip\review\judge\`, and I deleted my own temporary folder.
