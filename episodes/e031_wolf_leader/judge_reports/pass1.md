# e031: How a wolf becomes the leader (judge pass 1)

Video judged: `C:\dev-projects\TeenyTinyology\episodes\e031_wolf_leader\out\031-how-a-wolf-becomes-the-leader_illustrated.mp4` (90.3 s)

I looked at all 16 half-second sheets, the key frames and the safe-zone frames. I also made dense strips (4 to 15 frames a second) of the trot, walk, stop and head turn, sniff, howl, meeting, family scenes, day and season change, iris and cards. I can't hear audio. Sound is judged only from measurements and the sound list.

## Verdict
This is a strong episode, and Barley is the best large animal in the series so far. He reads as a wolf, not a grey dog, and the walk, trot, stop and head turn hold up frame by frame. The script is more careful than most press coverage of the same study.

**It should not be published exactly as rendered. It can be published after the three Must fix items.** All three are small picture changes. **No line needs re-voicing.**

The biggest problem is a picture that says something the script avoids. At 22.9 s the circle wipe opens out of the black brother's body and lands on the parasite, right after "less likely to survive".

No earlier reports exist for this episode. The automatic checks show 0 errors. I agree with the warnings, except that most "still scene" ones are fine by eye.

## Scorecard (1–10)
| Facts | Science visuals | Story clarity | Visual polish | UI/UX | Pacing & audio | Overall |
|---|---|---|---|---|---|---|
| 9 | 7.5 | 8 | 8 | 8 | 8 | **8.0** (about 8.7 after the Must and top Should fixes) |

## Must fix (blocks publishing)

1. **[22.8–23.4 s, `s_cashew`] The circle wipe opens on the black brother's back and reveals Cashew inside it.**
   - Why it matters: the caption just before is "Wolves who leave are less likely to survive." So the picture says he carries the parasite and that she is why leavers die. The paper found no difference in causes of death, and the story gives her to Barley, not his brother. Cashew is also cut in half at the circle's left edge for about 0.2 s.
   - Fix: replace the iris with a plain cut, or a 0.3 s fade from the empty snowstorm once the brother has walked out of frame. If you want an iris, open it from the sky, well clear of any wolf. Change `transition="iris", iris_center=(500, 1000)` at line 260 of `episode.py`.

2. **[28.7–31.4 s, lens on the cougar] The eggs inside the cat are drawn at the wrong stage.**
   - Why it matters: they show two sacs with four crescents each. That is the ripe, infective stage, which forms only after 1 to 5 days outside the cat (CDC). Inside the cat, and when shed, each is one plain round blob.
   - Fix: pass `sporulated=0.0` to `cashew.draw_oocyst` in the cougar lens. Keep the two-sac version in the droppings lenses at 35.5 s and 78.3 s, where it is right.

3. **[41.2–42.2 s, `s_inside`] Dusk, night, dawn and green summer flash past in about 1 second behind Barley's head.**
   - Why it matters: this is a **repeat** of the e009 "strobe" lesson. The whole background jumps from dark blue to pink to green while the viewer reads "for life". The moon also appears half behind the label and touches the lens.
   - Fix: make one slow change, dusk to summer, from "she can" (about 40.6 s) to the end of the scene, about 1.6 s. Or do dusk to night to summer with at least 0.8 s each, and the moon kept away from the label.

## Should fix (clearly better)

1. **[56.4–58.4 s, leader card] The weakest result looks as firm as the strongest one.**
   - The label "more likely, not certain" mostly repeats the caption. In the paper's final model the leader result only just reaches its limit: the 95% range is -0.004 to 7.664, p = 0.05. A simpler test in the same paper is clearer (p < 0.001), so the narration is fair and can stay.
   - Seven seconds later the video shows "leaders: about 2 in 10", the same share as "stayed home: about 2 in 10". A careful viewer will notice.
   - Fix: change the label to **"this part is less certain"**. It adds something new and prepares the "but" at 61.8 s.

2. **[70.4–71.6 s] The second howl is too small and half under the app buttons.**
   - The answering wolf is the point of this beat. She is about 170 px wide at x 835–1004, y about 1140–1270, and everything right of x 930 is covered.
   - Fix: move her to about x 840 and raise the scale from 0.20 to about 0.26. Shift Barley and his rock 40–60 px left to make room.

3. **[69.3–71.6 s] The howl is rushed.**
   - Barley's head goes from level to fully up in about 0.3 s, holds about 1 s, then drops. The answer is cut off by the next scene while she is still howling.
   - Fix: lengthen the silent pause in the script from 2.4 s to about 3.4 s. This is a timing change, not a voice change. Let the head rise over 0.6–0.7 s with a small dip first, and hold the call about 1.5 s. The sound in `sounds.py` and the windows in `s_howl` need the same stretch.

4. **[80.5–85.5 s, closing shot] The mother's face is hidden behind Barley's rump and tail for the whole last scene.**
   - Only an ear tip shows. The episode's own `facts.md` (row 17) asks for her to be seen beside him, because mothers often lead too.
   - Fix: move her about 110 px left and 40 px up, or let her walk slightly ahead on the far side so her whole head is clear.

5. **[42.6–45.4 s, mouse scene] The cougar reads as a cut-off head sitting on a rock.**
   - There is no neck or shoulder, and the chin fringe ends exactly on the stone. The mouse is also about 420 px long beside a 355 px wide cougar head, at least twice too big.
   - Fix: draw the shoulders and back behind the rock, and sink the chin 30–40 px behind its edge. Shrink the mouse to about 60%, or put it clearly nearer the camera with a lower, separate ground line.

6. **[35.3–38.4 s and 78.2–80.5 s, droppings lenses] The eggs lie on the pink flesh background that means "inside a body" everywhere else.**
   - Here the lens points at droppings on snow and grass.
   - Fix: use a brown, grainy background in these two lenses.

7. **[7.5–10.2 s] "about 45 kg" is the bottom of the range for a male.**
   - The National Park Service gives males 100–130 lb, average 110 lb, which is 50 kg.
   - Fix: change the label to **"about 50 kg"**.

8. **[14.3–22.8 s] The hero changes to another wolf without a word.**
   - With the sound off, "That's risky" shows a dark wolf nobody has introduced.
   - Fix: pin a small tag "his brother" to the black wolf at about 18.4–20.8 s. The label slot is free there.

9. **[18.1–22.8 s] The black brother looks a bit like a hyena or boar.**
   - The low head, high shoulder hump and missing neck cause it, and the tail swings between his hind legs.
   - Fix: reduce `neck` from 0.42 to about 0.25 and set `tail` to about 0, so it hangs straight behind. The flat ears and the snow already show the cold.

10. **[78.2–80.5 s] The dashed line from the lens to the droppings runs across Barley's hip and back leg.**
    - Fix: draw it behind him, or move the droppings about 60 px left so the line passes between the wolves.

## Nice to have
- **[14.25–18.1 s] "most leave at 1 to 4 years old"** is a range, not a "most". "usually at about 2 years old" is clearer and matches the Park Service average (2 years 1 month).
- **[35.8–37.3 s] "more than twice as likely" has no picture of its own.** If there is room, swap the label on "twice" to "near cougars: about 4 in 10, far away: about 1 or 2 in 10" (real figures 36–37% and 14.5%). Keep it on screen at least 2 s.
- **[34.0–38.4 s] The small cougar on the rock is partly under the app buttons** (x 850–1000). Move it about 80 px left.
- **[53.1–53.3 s] The card is completely blank for about 0.2–0.3 s** between the paw prints and the wolves. Let them overlap. This is the same kind of gap as the 56–57 s one you already fixed.
- **[61.5–63.8 s] One sheet of paper on an empty card for more than 2 s.** A slow push-in or the paw print being stamped on "one" would help.
- **[69.6–70.8 s] Barley's half-closed eye looks angry while he howls.** Close it fully: `blink` up to 1.0 instead of 0.8.
- **[82.5–84.6 s] "may change the path" shows the pack walking as before.** A slight turn, or their line of prints curving away from an older straight line, would pay off the last sentence.
- **[85.6–90 s, end card]** The group leans left: the tail reaches about x 90, and Cashew sits alone at the right. Scale both to about 92% and centre them together. The small grey names are also faint on the parchment.
- **Paws in close-up:** the flat sole and round heel make the standing feet look slightly like shoes. A smaller heel and a bit more gap under the wrist would fix it. This isn't visible at normal phone size.

## What works (keep doing this)
- **Walk and trot are right.** The walk steps hind, then front, on the same side. The trot uses diagonal pairs. Planted feet stay put, the wrist folds back and the hock bends the right way.
- **The stop and head turn (6.8–7.8 s)** are smooth, with no stretching. Both eyes and ears appear in the right order.
- **The sniff (34.6–35.8 s)** bends from shoulder and neck and looks like a real canid.
- **The wolf's build:** long legs, narrow chest, straight low tail, amber slanted eyes, and every pack member coloured differently.
- **The honesty is shown as well as spoken:** raw shares instead of the "46 times" headline, "one study", "a link, not proof", "seen together / cause not shown yet".
- **The paw-print wall really shows 229 prints' worth of wolves** arriving on the words.
- **Captions** are readable and never collide with labels. Sound levels are good: -14.0 LUFS, peak -2.4 dB, no silent gaps, music from the first frame.

## Fact-check table
| Claim (as narrated/shown) | Verdict | Source |
|---|---|---|
| A wolf pack is usually a family, and the parents lead | Correct | [NPS, Life of a Wolf](https://www.nps.gov/articles/life-of-a-wolf.htm) |
| To lead, a young male usually has to leave home | Correct for males: "males typically become breeders through dispersal". Females more often by staying | [PMC9710779](https://pmc.ncbi.nlm.nih.gov/articles/PMC9710779/) |
| "about 45 kg" | Low end. Male average is 110 lb (50 kg). Change it | [NPS Yellowstone wolves](https://www.nps.gov/yell/learn/nature/wolf.htm) |
| "most leave at 1 to 4 years old" | Supported as a range, average 2 years 1 month. "most" is loose | same NPS page |
| Wolves who leave are less likely to survive | Correct: "those that disperse suffer higher mortality rates" | [Meyer et al. 2022, PMC9691632](https://pmc.ncbi.nlm.nih.gov/articles/PMC9691632/) |
| Picture at 22.9 s: the brother carries the parasite | Not supported by the story or study. Must fix 1 | same: no difference in causes of death |
| A single cell, "about 0.006 mm long" | Correct: 4–8 thousandths of a mm | [CDC](https://www.cdc.gov/dpdx/toxoplasmosis/index.html) |
| Can only have babies inside a cat | Correct: the cat family are "the only known definitive hosts". The short word "babies" is a fair simplification | CDC |
| Ripe two-sac eggs inside the cougar | Wrong stage. They ripen outside in 1–5 days. Must fix 2 | CDC |
| In Yellowstone, mostly the cougar | Correct: bobcats very few, lynx extremely rare | PMC9691632 |
| More than twice as likely near cougars | Correct: 14.46% against 36.14% and 36.90%, so about 2.5 times | PMC9691632 |
| "he probably caught her like this" | Correctly hedged: "likely… direct contact with infected cougars or their shed oocysts" | PMC9691632 |
| In the brain, can stay for life | Correct in general: cysts "may remain throughout the life of the host". Wolf brains were not examined, so "can" is needed and is there | CDC |
| In mice, she can take away fear | Correct: infected mice lost fear of predators in general, not only cats | [Boillat et al. 2020, PMC6963786](https://pmc.ncbi.nlm.nih.gov/articles/PMC6963786) |
| More than 200 wolves, "229 wolves, 2000 to 2020" | Correct: 229 animals, 256 samples | PMC9691632 |
| More likely to leave home, 4 in 10 against 2 in 10 | Correct: 36.26% and 18.42%, p < 0.001. Model p = 0.026 | PMC9691632 |
| More likely to become leaders | Supported by the paper, but shaky: the model range just touches zero, p = 0.05. The paper says both "46 times higher odds" and "almost twice as likely". Keep the line, sharpen the label (Should fix 1) | PMC9691632 |
| They think it may make wolves bolder | Correct as an idea. Not measured in these wolves | PMC9691632 |
| Only one study | I found no later study of the same question | web search, 2026-12-19 |
| Most leaders they tested didn't carry it | Correct: 23.73% of 59 leader samples were positive (followers 30.45%) | PMC9691632 |
| Barley meets a female and starts a family | Correct as one way packs form | NPS, Life of a Wolf |
| If he leads them near cougars they may catch it, and it may change the pack's path | Correctly hedged. The authors offer this as an idea, not a result | PMC9691632 |

**Overclaim check:** the narration does not overclaim anywhere. "may have helped", "they think it may", "only one study", "a link, not proof", "they may catch" and "may change" are all in place. The two problems are in pictures: the circle wipe out of the brother, and the leader card label.

## Lessons worth adding
- A circle wipe into "inside the body" names the animal it opens on as the host. Open it only on the one that carries the parasite.
- The parasite's eggs are plain blobs inside the cat and have two sacs only outside it.
- The lens background says where you are. Pink flesh belongs only inside a body.

**Publish: not yet. Yes after the three Must fix items and a quick look at those seconds. No re-voicing needed.**

My scratch strips are in `C:\Users\yarde\AppData\Local\Temp\claude\s\367332298066\scratchpad\judge_e031`. The review packet is in `C:\dev-projects\TeenyTinyology\episodes\e031_wolf_leader\review\judge`.