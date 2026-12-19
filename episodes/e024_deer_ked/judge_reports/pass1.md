# e024_deer_ked, judge pass 1

No earlier reports exist for this episode. I looked at all 14 contact sheets, about 20 full-size key and safe-zone frames, and my own 2.5-6 fps strips of ten moments. I can't hear audio, so sound is judged from the measurements and the SFX list only. My temp files are deleted and nothing was written to the project.

## Verdict
A strong episode, close to publishable. The hook is clear, both new characters are appealing and consistent, the science is well hedged, and the gene card explains "half as active" even with the sound off. I found no false claim in the main story.

Four things should be fixed first:
- One line plays over the wrong animal.
- The study card has an ugly overlap and wings falling across its labels.
- The "claws hold on" beat doesn't show the claws holding.
- The oak leaves on the twig are smaller than the fly, just before the film says how tiny she is.

All four can be fixed in the drawing code without re-voicing. One word of narration ("Nearly") is also worth changing if you re-voice anything.

## Scorecard (1-10)
| Facts | Science visuals | Story clarity | Visual polish | UI/UX | Pacing & audio | **Overall** |
|---|---|---|---|---|---|---|
| 9 | 7 | 8 | 7.5 | 8 | 7.5 | **7.8** |

## Must fix (blocks publishing)

1. **64.35-65.7 s, "Nearly full-grown," plays over Cinnamon** (`key_065.72.png`)
   - **Problem:** the film cuts to a visibly older deer in her winter coat, labelled "Cinnamon in her winter coat", exactly as the caption says "Nearly full-grown,". With the sound off, this says the deer is nearly full-grown. The baby isn't on screen until "drops" (65.93 s).
   - **Fix:** hold `s_baby` (Acorn with the big young one in her belly) through "full-grown" and cut to `s_drop` at about 65.6 s, just before "it drops". Re-time the walk and the winter-coat label. The label then gets only about 1 s, so shorten it ("winter") or drop it.

2. **48.0-49.8 s, study card: one fly climbs out of the other, then wings fall over the labels** (`key_049.78.png`)
   - **Problem:** the second ked starts at the same x (300) as the first. From about 48.2 to 48.7 s there are two heads, twelve legs and four wings in one heap, which looks like a drawing bug or a fly splitting in two. `lessons_new.md` praises this idea, but at full size it fails. It repeats the "one face at a time" lesson (e010).
   - **Problem:** at 49.3-49.8 s the shed wings drift across "before landing" and "living on a deer". One lands under the *winged* fly, as if she had lost it.
   - **Fix:** bring the second fly in from the right edge, or start it at about x 560, clear of the first. Make the wings fall only 60-80 px and fade before y 830 (scene coords), both on the right fly's side.

3. **36.3-38.8 s, "strong claws help Acorn hold on": no claw is seen holding anything** (`key_036.47.png`, `key_037.34.png`)
   - **Problem:** the label says "two big hooks on every foot", but the front feet are cut off by the top rim of the glass. The other claws are about 20 px, dark on dark brown, and hang beside her legs. None is closed round a hair. This repeats the "every narrated beat needs a visual payoff" lesson.
   - **Fix:** on "claws", push the glass view in on one or two feet (about 2x). Draw one hair in front of each foot with the two hooks closed round it, and tug the hair while the foot stays put.

4. **5.4-8.9 s and 11.8-16.2 s, whole oak leaves smaller than the fly** (`key_012.27.png`)
   - **Problem:** the leaf is about 400 px and the fly's body about 450 px. A real oak leaf is 6-12 cm and she is 3.5 mm, so it should be roughly 20-30 times longer than she is. The viewer is told she is as big as an oak leaf seconds before "half as long as a grain of rice". This repeats the "background props are rulers too" lesson (e003, e005).
   - **Same issue, milder, at 66.6-74 s:** the ground leaves are about 10 times too small, and whole leafy seedlings are only about as tall as the fly.
   - **Fix on the twig:** replace the two small leaves with parts that belong at this scale: a bud, lichen, a leaf stalk, or one huge out-of-focus leaf edge running off the frame.
   - **Fix on the ground:** use one or two leaf edges that run off the frame, with thick veins. Swap the seedlings for moss tips or grass blades that leave the top of the frame.

## Should fix (clearly better)

1. **39.8-42.2 s, "a thin tube goes through the skin" is not what is drawn.** The tube is a hair-thin red line standing straight up from the *top of her head*, among hairs of the same colour (`key_041.76.png`). It looks like another hair, and no skin is shown. Either tilt to a small side-view cutaway in the glass (head, tube, skin line, red below), or change the label to something visible. "males drink blood too" is supported by facts row 12.

2. **1.5-2.6 s and 4.15 s, the hook's sounds miss its action.** The wings break at "gives" (1.56 s) and just after "wings" (about 2.1 s). There is no snap on either, only a flap on "wings". The only snap is on "never" (4.15 s), when nothing breaks and both wings are gone. Put `snap` on "gives" and on "wings" (+0.12), and replace the one on "never" with something soft or nothing.

3. **44.72-45.2 s, the turn lands on an empty sheet.** The caption "aren't all she gives up." sits on blank paper for about 0.3 s, then two legs poke in from the left edge (45.0 s). Have the winged fly already in place at the cut, or hold the close-up of her eyes until "In 2026".

4. **42.5-44.7 s, the push-in meant for her eyes is dominated by her belly.** At 44.0 s the red belly is the biggest, brightest thing in frame and the caption sits on top of it. Aim the push at her face (focus about 100 px higher) so the belly leaves at the bottom. Let the red fade a little, and make the eye-dimming stronger because it is hardly visible.

5. **73.96-77 s, the ending doesn't finish.**
   - The new fly enters nearly as big as the deer's body and right beside it, so for a second it looks like a giant insect attacking (`key_074.46.png`). Start it lower left and partly off frame, so it reads as close to the camera, with clear air between them.
   - The line is "until it finds a deer", but at the cut (76.9 s) the fly is still hovering above her back. Let it land by about 76.5 s with an ear flick from the deer. The `chime` on "deer" can mark it.

6. **0-5.5 s, 24.8-25.4 s and 34.5-38.8 s, the glass crops the face side.** Her head touches the top rim and her front feet are cut off, while there is spare room below her. This is also the thumbnail (`key_000.40.png`). Move her down about 35-45 px inside the glass, or shrink her by about 10%. The wings will then need to end nearer the lower rim.

7. **64.6-65.6 s, wording: "Nearly full-grown".** The cited source (UNH) says she feeds the larva "until it is fully grown. Then she drops it", and H12 says the same stage is dropped. "Nearly" was added as a hedge but moves away from the source. If any line is re-voiced, use "Once it's full-grown, it drops to the ground…", which also makes clear who "it" is. It doesn't block on its own.

8. **69.4-71 s, "Late next summer" over sprouting seedlings.** Fresh shoots say spring, and they are still growing when the fly comes out. Finish the growth by "Late" and use the rest of the line for summer: full-height green, warmer light, perhaps a dry seed head.

9. **Short captions with the sound off.** "When Cinnamon" (0.62 s), "It will keep them" (0.61 s) and "But her wings" (0.73 s) are too quick to read. Move the `|`: "When Cinnamon grooms herself," and "But her wings aren't all | she gives up." should both fit on one line. Keep "It will keep them" on screen until the next phrase really starts, or write the ending as one caption. Overall speech is 186 words per minute against a target of 140-150, which makes this worse.

## Nice to have

1. **34-38.8 s:** the gap between Cinnamon's jaw and her back shows a bright cream wedge of sky that looks like a row of teeth or a bone. Darken it with a shadow, put a tree behind it, or close the gap.
2. **64.5-66.6 s:** the tip of her ear touches the bottom of the "winter coat" label. Lower the deer or move the label about 25 px.
3. **8.9-11.9 s:** the rice is grey-beige with a thick dark outline and looks like a seed or a mushroom stalk. Make it whiter and slightly glassy. The fly's right feet also go under the app buttons (x > 930), so shift the pair about 40 px left.
4. **16.1-18 s:** the walker faces us while the wood slides sideways behind, so the figure looks like it is gliding. Scale the background up slowly instead.
5. **62.1 s:** the fur turns from red-brown to grey 2 s before anything says it is winter. A few snow specks at the cut would carry the jump.
6. **25.4-25.9 s:** her wing tips are under the caption as she slips in. Start her about 60 px higher.
7. **End card:** the "after" fly has bright eyes again, though her eyes have been duller since the turn. Use `dim=1`.
8. **72.0 s:** the wings end in a straight flat edge at the rim of the case. Follow the curve of the opening.

## Automatic checks
- There are 0 errors. Loudness is -14.0 LUFS, true peak is -2.4 dB, and there are no silences.
- I looked by eye at the scenes flagged "still". `s_hook`, `s_person`, `s_case` and `s_new` are alive enough, so I disagree with those warnings.
- `s_rice`, `s_study` and `s_energy` are flat cards with real movement, and they are fine.
- The caption-length and pace warnings are real (Should fix 9).

## Repeats from judge-lessons.md
- Visual payoff for narrated verbs: Must 3, Should 1.
- Props as rulers: Must 4.
- One face at a time: Must 2.

Checked and clean: no questions, no spoken sound words, no overlapping captions, the hypothesis is drawn on paper with question marks, Latin names appear only on the end card, characters are introduced as "This is…", and the species is named on the end card.

## What works (keep doing this)
- The hook: both wings come off on the words, in the first 3 s, over a lovely deer portrait.
- 27.5-31 s: the tug, the first break, the second break and the visible stubs. It is clear, gentle and well timed.
- 14.3-16 s: the soft dark shape arriving as she turns and opens her wings, then the cut to the walker.
- The gene bars at 50-52 s: one number, one bar each, and the level sinks on "half".
- The energy idea kept on paper, with dashed arrows and question marks.
- The baby growing inside her, with its dark end at the back as in the real animal.
- Cinnamon herself: fading spots, ears that turn separately, planted hooves, and a believable winter coat and year-older version.

## Fact-check table
| Claim (as narrated/shown) | Verdict | Source |
|---|---|---|
| A fly that gives up her wings on a deer; they never grow back | Correct | [Aberystwyth University](https://www.aber.ac.uk/en/news/archive/2026/06/title-287435-en.html) ("shed their wings permanently") |
| Half as long as a grain of rice, 3.5 mm | Correct: females average 3.5 mm | [Usai et al. 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12865754/) |
| Late summer, waits for something big and dark to move | Correct, measured in the relative *L. cervi* | [UNH Extension](https://extension.unh.edu/sites/default/files/migrated_unmanaged_files/Resource004227_Rep6067.pdf) ("large, dark, moving objects"); [*L. cervi* paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC7776119) (August-October) |
| Sometimes a person, by mistake | Fine. UNH confirms they bite people; I did not re-open the source for "by mistake" | UNH, above |
| "her bites can itch for weeks" | Plausible, for *L. cervi* only. Rests on Wikipedia in facts.md; add a medical source | not re-checked |
| Wings break off near the base, soon after landing | Correct; a stump stays | UNH; *L. cervi* paper, above |
| Easier to move through the fur without wings; claws help her hold on | Plausible, with sources cited in facts.md | not re-opened |
| Blood is the only thing she eats | Fine for adults | UNH (feeds on blood); "only" not re-checked |
| 2026: eyesight genes about half as active on a deer | Correct. The two groups were collected in different seasons, and the authors say so. Keep that note in facts.md and consider adding it to the video description | Aberystwyth, above ("around half"); [ScienceBlog](https://scienceblog.com/wildscience/2026/06/01/a-blood-feeding-fly-dims-its-own-eyes-once-it-settles-on-a-host/), [Florence repository](https://flore.unifi.it/handle/2158/1475932) (search extracts only; the paper's PDF refused me) |
| Not blind, probably sees less well | Correct and well hedged | Aberystwyth, above |
| Scientists think it saves energy for digesting blood and having young | Correct, given as their idea | Aberystwyth, above |
| One baby at a time, fed inside her | Correct | UNH, above |
| "Nearly full-grown", it drops and hardens into a dark case | **Imprecise:** sources say *fully* grown when dropped. The rest is correct | UNH, above; [Härkönen et al. 2012](https://pmc.ncbi.nlm.nih.gov/articles/PMC3514306) |
| A new winged fly climbs out late next summer | Correct for *L. cervi* (August-September) | Härkönen 2012, above |
| Lives on red deer, *Cervus elaphus* | Correct; also found on fallow deer | Usai 2025, above |
| Red deer calf, three months old in late summer, spots fading; grey-brown winter coat | Plausible, from facts.md | not re-opened |
