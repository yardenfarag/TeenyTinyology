# e011 judge report: pass 2 (MP4 81.8 s)

# e011 judge report: pass 2 (MP4 81.86 s)

## Verdict
**Publishable: nothing left that must block it.** Three of the four pass 1 "Must fix" items are solved and the fourth is partly solved. Most of the "Should fix" items are solved too, and the catch, the coat opening, the hatching and the droppings shot are clearly better.

Two of the fixes brought in new flaws, and I would correct both before uploading:
- In the jump, the two frogs sit one on top of the other, which looks like mating.
- The heron's toes have sharp, cut-off tops that look like torn paper over her shin.

Both are drawing or timing changes. The narration does not need touching. Automatic checks: 0 errors, and I agree. The 3 warnings come from approved narration.

I looked at all 14 sheets, 5-15 fps strips around every changed passage (8-12 fps on most of the fast actions), and full-size frames. I can't hear audio. Sound is judged from the measurements and the cue times.

## Scorecard (1–10)
Facts 9 · Science visuals 8 · Story clarity 8.5 · Visual polish 7.5 · UI/UX 8.5 · Pacing & audio 8.5 · **Overall 8.3** (pass 1: 7.5)

## Pass 1 items

**Must fix**

| # | Item | Status |
|---|---|---|
| 1 | Heron's feet | **Fixed, with a new flaw.** Solid hanging toes, a slanted swing, spreading on contact, label after landing, Basil clear of the leg. The toe tops are new (Should fix 2) |
| 2 | Basil's face cut off | **Fixed.** His nose stays at x about 860 |
| 3 | Worms leaving the snail's face | **Partly.** Well away from the face now, but they cross the front of the shell (Should fix 3) |
| 4 | The catch | **Fixed.** Her head stays centred, and Basil is held between the two halves of the bill with his legs sticking out |

**Should fix**

| # | Item | Status |
|---|---|---|
| 1 | "missing a leg" caption on Basil | Fixed |
| 2 | "normal legs" tag | Fixed in both shots |
| 3 | Jump running off both edges | Fixed, but it caused the stacking (Should fix 1) |
| 4 | Caption over the feet in the swim | Fixed, apart from about 0.1 s at the cut (41.4 s) |
| 5 | Four separate back legs on the tadpole | Fixed. They are easy to count from 31 s |
| 6 | Basil's mood and hop | Fixed. The frown reads, and the hop is a real one |
| 7 | Where the dropping comes out | Fixed. It starts behind the tail feathers |
| 8 | Jump cut to the droppings shot | Fixed. Clearly closer, and the egg cloud is readable |
| 9 | Coat swap | Fixed. Two halves drift and fade, and her face keeps its size |
| 10 | Hatchling through the open end | Fixed |
| 11 | "real size" label | Fixed |
| 12 | Lens before the swallow finished | Fixed. Lens and x-ray arrive together, after the lump |
| 13 | Sounds | Fixed. Each cue sits within about 0.1 s of its action |
| 14 | Label about other hosts | Fixed |

**Nice to have**

| # | Item | Status |
|---|---|---|
| 1 | Title bubble and badge | Fixed |
| 2 | Badge on the other frog | Partly. It crosses his leg for about 0.3 s during the camera move, then sits only on the pad |
| 3 | Lens rim over the snail's feelers | Partly. Only the tips touch now |
| 4 | Top-left worm's head | Fixed |
| 5 | Sparkles on faces | Fixed |
| 6 | Eggs popping up at random | Fixed. They drift out from her body |
| 7 | "Missing leg" ring | Better. Thicker, though still over the notch |
| 8 | "later, as young frogs" | Fixed |
| 9 | `post.md` | Fixed |
| 10 | `facts.md` row 13 | Still open. Harmless, as it never reaches the viewer |

## Must fix (blocks publishing)
None.

## Should fix (clearly better)

1. **[39.8-40.5 s and 41.1-41.4 s] The two frogs in the jump look like a mating pair.** *(Caused by a fix: "a fix is checked like new work".)*
   - Both wait at the same x, only 60 px apart in height, so the "normal legs" frog sits exactly on Basil's back for 0.7 s. That is how frogs mate, and viewers will comment on it.
   - After landing, Basil's nose overlaps the other frog's rear.
   - It also hides the comparison, because the normal frog's legs are behind Basil.
   - **Fix:**
     - Let the normal frog go first. Start his jump at about `J0 - 0.45`, so he is already in the air at the cut and lands at about 40.2 s. Then Basil jumps on "jump" and falls short.
     - Use scale about 0.85, X0 about 240 and FULL about 600, keeping the 0.59 ratio. That leaves a clear gap at the landing and keeps the far frog's nose at about x 930.
     - Add a "Basil" tag, as in the swim.

2. **[48.9-52.2 s] The tops of the heron's toes look like torn paper.**
   - Each toe is a separate outlined shape with a square, pale top, drawn over the shin. In the air this reads as a cut-off glove. On the ground it makes a zigzag of white points, and it stays on screen for 2.5 s.
   - **Fix in `heron_leg`:** draw the toes before the shin so its rounded end covers their tops. Or round and narrow the first point and use one outline for shin and toes (`st.silhouette`). Match the toe colour to the shin.

3. **[15.4-17.5 s and 72.3-73.5 s] The worms travel across the front of the shell.** *(Partial repeat: "exits happen where they really do".)*
   - The first specks fade in on the lower part of the shell and then climb its spiral in a dotted line. It looks as if they come through the shell or crawl on it. The returning young do the same on the way down.
   - **Fix:** draw each speck before `snail()` while it is inside the shell's outline (about the first 45% of its path), so it appears from behind the shell's edge. On the way back, draw it behind the shell until it reaches the foot.

4. **[55.2-58.5 s] The glass cuts off the extra legs on the line about the extra legs.**
   - Basil is drawn at 1.12 in a glass of radius 168, so both extra feet are outside the left rim and his mouth touches the right one. I missed this in pass 1.
   - **Fix:** scale about 0.82, centred on the glass, so all his feet and his nose fit. Use `happy=-0.6` here as well; he is smiling while being described as easy to catch.

## Nice to have
1. **[49.3 and 50.5 s] The foot splashes are tiny.** The drops stay within the width of the shin, although the picture shakes and a splash plays. Raise `k` from 0.9 to about 1.8 and throw the drops outward.
2. **[32.4-35 s] Basil's lowest foot is tucked behind the top of the magnifier.** Move him up about 30 px, so all four feet stay visible on "still a mystery".
3. **[37.5-39.8 s]** Move the end point of the camera about 60 px down, so the other frog leaves the frame completely.
4. **`facts.md`:** a blank line before row 16 splits the table in two. Row 13 can say "front part of the stomach in birds", as noted in pass 1.

## What works (keep doing this)
- **The catch.** The neck unrolls, the bill closes on him, the camera follows her head, the lump travels down, and only then the glass opens. The order is now clear with the sound off.
- **The tadpole's four legs** grow one after another, his smile fades on "wrong", and the bones in the glass multiply.
- **The hatching.** The lid pops and she slides out of the open end. Very cute.
- **The swim comparison.** Both frogs tagged, different strokes, and a gap that visibly grows.
- **Honest labels.** "in tests", "two ideas so far", "in wild ponds, fewer of these frogs survived", "also grow up in hawks, ducks and badgers".
- **Hook, cover and end card** are strong and consistent. Loudness is -14.0 LUFS, true peak -2.5 dB, with no silences. The new splashes and gulp did not disturb the levels.

## Fact-check table
Only the text that changed was re-checked, against `facts.md` and the sources read in pass 1. No new web research this pass.

| Claim (as narrated/shown) | Verdict | Source |
|---|---|---|
| "circled: Fig next to the snail, to scale" | Correct (about 0.8 mm with the tail; drawn at about 1/60 of the tadpole's length) | [Wikipedia, *R. ondatrae*](https://en.wikipedia.org/wiki/Ribeiroia_ondatrae) |
| "later, as young frogs" | Correct | [Animal Diversity Web](https://animaldiversity.org/accounts/Pseudacris_regilla) |
| "normal legs" tag, with 41% and 37% | Correct. The study compared against infected frogs with normal legs | [Goodman & Johnson 2011](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0020193) |
| "these worms also grow up in hawks, ducks and badgers" | Correct | [Wikipedia, *R. ondatrae*](https://en.wikipedia.org/wiki/Ribeiroia_ondatrae) |
| `post.md`: "frogs with misshapen legs jumped 41% less far and swam 37% more slowly" | Correct | Goodman & Johnson 2011 |
| `post.md`: "one known cause of frogs with extra or missing legs, not the only one" | Correct | [Johnson Lab](https://www.colorado.edu/lab/johnson-laboratory/research/amphibian-deformities-and-disease) |
| `post.md`: "she can only grow up inside an animal that eats frogs, such as a heron" | Fine. It matches the approved narration. Fish also carry the young stage, so "eats frogs" is the story's route, not the only one | Wikipedia, *R. ondatrae* |
| All narration | Unchanged; verified in pass 1 | `episodes/e011_frog_flatworm/judge_reports/pass1.md` |

Nothing in the project was changed except what `judge_kit` wrote to `c:\dev-projects\TeenyTinyology\episodes\e011_frog_flatworm\review\judge\`. My strips are in `C:\Users\yarde\AppData\Local\Temp\claude\s\579712432280\scratchpad\judge2\`. The most useful ones are `y6.png` (stacked frogs), `m2.png` and `foot4.png` (toes), `m1.png` and `y2.png` (worms on the shell) and `y3.png` (cut-off legs in the glass).
