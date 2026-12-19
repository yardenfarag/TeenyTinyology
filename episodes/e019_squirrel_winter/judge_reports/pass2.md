# Judge report, pass 2 (e019, MP4 of 16 Dec 2026, 13:56)

## Verdict
This is clearly better than pass 1. The story now works with the sound off: the muscle gaps stay open until Popcorn's nitrogen closes them, the urea visibly comes apart inside her, and Walnut is round on the word "round". The facts hold up against the main study.

**It is not ready to publish yet.** Two drawing faults sit on the hero during the two lines that name her actions, "curls into a ball" and "climbs out":
- The curl fault is left over from pass 1. The fix missed because of an offset in the leg code.
- The climb-out fault is a one-frame jump. Pass 1 had it as a nice-to-have. Frame by frame it is worse than that, so I moved it up.

Both are small picture fixes and nothing needs re-voicing. After them I would call it publishable.

How I judged it: I looked at every contact sheet, a selection of full-size frames, and my own strips at 5–30 frames a second. I reopened the three main sources. I cannot hear audio.

## Scorecard (1–10)
Facts 9 · Science visuals 8.5 · Story clarity 8.5 · Visual polish 7.5 · UI/UX 8 · Pacing & audio 7.5 · **Overall 8** (about 8.7 with the two Must-fix items done)

## Pass 1 items, checked in the new picture
| Pass 1 item | Now |
|---|---|
| Must 1: box between her legs in the curl | **Still open**, milder (Must fix 1) |
| Must 2: muscle repaired too early | **Fixed.** The ball hovers with its tag, the food greys out, and the gaps stay open until 53 s |
| Must 3: face under the app buttons in spring | **Fixed** at 69.5–71.4 s (nose about x 893). The same fault now shows briefly in the next scene (Should fix 1) |
| Should 1: "splits" not shown | **Fixed.** Urea enters at her two ends, pulls apart inside, and never crosses her face |
| Should 2: "round with fat" late | **Fixed.** She is plump as she walks in and full on the word |
| Should 3: Popcorn's scale | **Fixed enough.** Red cells gone, wall cells larger, and a label says "drawn far too big" |
| Should 4: Popcorn muddy | **Fixed.** Solid cream and gold, she stands out well |
| Should 5: first frame reads as a snail shell | **Partly.** The cover now says "A squirrel"; frame 0 does not (Should fix 3) |
| Should 6: warm-ups | **Fixed** in `facts.md` and `post.md`; not on screen, which is acceptable |
| Should 7: "nitrogen" unexplained | **Fixed** ("part of all protein") |
| Should 8: gold ring invisible | **Fixed.** One large ringed ball sits beside the label |
| Should 9: crunch too early | **Fixed.** It is tied to "round", when the food is at her mouth |
| Nice: jaw cut by the hole, emergence month, muscle loss not shown | **Fixed.** Dashed outlines now show the autumn size of the muscles |
| Nice: climb-out pop | **Still open** (Must fix 2) |
| Nice: wide hook shot, empty field, 80 s length | Unchanged, all acceptable |

## Must fix (blocks publishing)
1. **[17.5–19.3 s, `key_017.97.png`, `key_018.63.png`] The framed panel between her legs is still there.**
   - **What shows:** a thin second line runs down beside the near hind leg and along its foot. Another shows beside the foreleg. Together with the thick belly line they still frame a flat brown panel.
   - **Why, colour:** the far leg's fill measures about (149, 107, 67) and the wall beside it (151, 109, 69). Only the outline is visible.
   - **Why, position:** `episode.py` tries to hide the far legs behind the near ones (`START["hf"]` is the near heel + 9, `START["ff"]` the near wrist + 8). But `walnut._hind` and `walnut._fore` already shift the far hip by +12 and the far shoulder by +14. So a sliver always sticks out in front.
   - **Fix:** don't draw the far legs at all in this shot (a switch in `walnut.draw`), or fill them a clearly darker brown.
   - **Also:** the wall is at its lightest exactly under her belly, which helps it look like a panel. Put a soft dark shadow there. Check a strip from 17.5 to 19.4 s at 10 fps.

2. **[about 69.30 s] She teleports out of the hole in a single frame, on "climbs out".**
   - **What shows:** in one frame she is cut off at the waist by the rim. In the next her nose is about 125 px further right and 80 px higher, and the legs, feet, tail and ground shadow all appear at once. For the next few frames her hind feet stand on the open black hole.
   - **Why:** `s_spring` swaps drawing branches at `OUT`, and the two branches don't end and start in the same place.
   - **Fix:** match her position and pose on both sides of `OUT`, then keep the hole's front edge in front of her until her hind feet pass it. Put a hand on the rim first, then bring one hind foot over. If that is too much work, cut to a new shot with her already standing beside the hole.

## Should fix (clearly better)
1. **[72.45–72.8 s] Her face is under the app buttons again at the start of the last scene.** Her nose is at about x 996 and her eye at x 916 until she stands up. Start the scene with her already half upright, or about 100 px further left.
2. **[about 19.1–19.2 s] Her tail pokes through the burrow wall** into the soil at the lower left for two or three frames. The episode's own notes list this as fixed. Clip the tail to the chamber, or swing it round closer to her body.
3. **[0–1 s] Frame 0 still doesn't say what she is.**
   - The upside-down head and concentric stripes are hard to read at thumbnail size, and the word "squirrel" only arrives at about 1.5 s.
   - `post.md` recommends this frame as the YouTube thumbnail. Use the cover's wording on the opening label, on two lines: "A squirrel, / six months without food".
4. **[29.9–31.5 s] The muscle gaps glow gold while they are still open.** Gold is also the signal for "repaired" at 53.5 s. Use a dim or reddish pulse here, or no glow, so gold means one thing.

## Nice to have
- **[14.6–17.4 s, `key_015.53.png`]** Her belly sticks out in front while her hips stay narrow, with a slightly angular lower corner near x 600, y 1150. Wider hips and a smoother curve would read as fat all over, not a pot belly.
- **[46–48 s, `key_048.07.png`]** The label "one of many kinds, drawn far too big" sits on top of a green bacterium at its right end, and its text almost touches the bubble's edge. Move that bacterium and add padding.
- **[18.7–19.2 s]** The cream belly patch cuts across her foreleg with a straight, hard edge. Soften it when you fix the legs.
- **[about 72.1–72.4 s]** The field is empty for a moment after she leaves. Trim 0.2 s if you re-time anything.

## Automatic checks
There are 0 errors, and all 5 warnings are acceptable:
- **Still scene, gut (43.4–52.8 s):** I disagree with this one. The urea, the split and the drifting bacteria keep it alive.
- **Still scene, test card (55.2–60.8 s):** acceptable. The balls travelling to the muscles can now be read.
- **180 words per minute:** still on the fast side. A slightly longer pause after "Popcorn splits it" would help; no re-voicing needed.
- **Two captions at 0.77 s and 0.80 s:** minor.
- **Loudness:** −14.1 LUFS, true peak −2.3 dB, no silent gaps. Good.

**Repeated lessons:** a fix is checked like new work (curl, tail); measure the face against the app buttons in every side-on scene; one colour, one meaning.

## What works (keep doing this)
- The muscle story now has one clear arc: gaps, fat bounces off, food greys out, nitrogen arrives, gaps close.
- The urea split is the best moment of science in the film. The pull-apart is readable, her face stays clear, and one ball stays with her, so "some of the nitrogen" is literally true on screen.
- The heartbeat strip slowing at its true pace.
- Walnut's walk, her rise to eat and her run. The contrast between fat autumn and thin spring is now obvious.
- The two-squirrel test card: the full and nearly empty guts and the many or few balls explain the experiment without sound.
- Honest wording throughout, no questions, no spoken sounds, and Latin names only on the end card, which holds about 4 s.

## Fact-check table
"Reopened" means I read the source again in this pass.

| Claim (as narrated/shown) | Verdict | Source |
|---|---|---|
| About six months without a meal or a drink | Correct with "can" and "about". The study says a "~6-month hibernation season". Some wild animals eat stored plants on brief wakings | [Regan 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8936132/), [Animal Diversity Web](https://animaldiversity.org/accounts/Spermophilus_tridecemlineatus/) (both reopened) |
| Loses very little muscle | Correct | [Hindle 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4302166/) (via pass 1) |
| 7 dark stripes, 6 pale ones; burrow, not a tree | Correct; one of two accepted ways to count | Animal Diversity Web (reopened) |
| Up to 4 grams of fat a day; up to a third lighter | Correct | Animal Diversity Web (reopened) |
| Body about 5 degrees Celsius | Correct; 4–6 °C given as the range, 6.1 °C average minimum in that study | [PMC3008751](https://pmc.ncbi.nlm.nih.gov/articles/PMC3008751) (reopened) |
| Heart from over 200 to fewer than ten beats a minute | Correct; 200–400 active, 3–10 cold. Animal Diversity Web says "as low as 20", so expect a comment | PMC3008751 (reopened) |
| Fat can't repair muscle; nitrogen normally comes from food; "part of all protein" | Correct | Regan 2022; textbook chemistry |
| Urea is full of nitrogen, "two parts nitrogen", normally leaves in urine | Correct; two nitrogen atoms per molecule | Textbook chemistry |
| Walnut can't break urea apart; only some gut bacteria can | Correct; "vertebrates lack urease" | Regan 2022 (reopened) |
| Popcorn (*Alistipes*) as the example | Correct; the group with the most detectable urea-splitting genes in winter squirrels, up about sixfold by late winter | Regan 2022 (reopened) |
| Some of the nitrogen ends up in her muscles | Correct | Regan 2022 (reopened) |
| Far less nitrogen reached the muscles without most bacteria | Correct and cautious; the paper found no significant uptake into protein in those animals | Regan 2022 (reopened) |
| Strongest late in winter; 2 to 3 times more than in summer | Correct for nitrogen built into liver and muscle protein. Animals were tested while warmed up, now noted in `facts.md` | Regan 2022 (reopened) |
| Not her only protection; her own body recycles some too | Correct; the paper names both routes | Regan 2022 (reopened) |
| What would have been waste helped keep her strong | Fair with "helped" | Regan 2022 |

## File notes
I changed nothing in the project and started no render. I deleted my temp folder. The code behind the two Must-fix items:
- `c:\dev-projects\TeenyTinyology\episodes\e019_squirrel_winter\episode.py`: `s_curl` (`START["hf"]`, `START["ff"]`) and `s_spring` (the switch at `OUT`)
- `c:\dev-projects\TeenyTinyology\characters\walnut.py`: `_hind`, `_fore`, and the "far legs, darker" loop in `draw`
