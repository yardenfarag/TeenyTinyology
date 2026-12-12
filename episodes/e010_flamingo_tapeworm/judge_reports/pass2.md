# e010 judge report: pass 2 (MP4 `010-the-shrimp-that-turned-red_illustrated.mp4`, 81.2 s, rendered 15:25)

## Verdict
The re-render fixed nearly everything from pass 1, and the fixes look good. The bill now opens and shows the combs, Pepper visibly goes into the bill, the dropping no longer looks like an egg, and no shot shows two Lychees. **One fix broke something.** The new, longer tag "the shrimp, to scale" runs under the app's button rail, and the automatic checks report it as an **ERROR**. It is a one-number fix. **Publishable after that change and a re-render with 0 ERRORs.** No narration change, and no further judge pass needed if nothing else moves.

I looked at all 14 sheets, 8-frame strips around all 13 scene boundaries, 12 key or safe-zone frames at full size, and close-up strips of the scenes you named. I can't hear audio, so sound is judged from measurements.

## Scorecard (1–10)
Facts 9 · Science visuals 9 · Story clarity 9 · Visual polish 8.5 · UI/UX 8 (9 once the tag is fixed) · Pacing & audio 8.5 · **Overall 8.5**

## Pass 1 items

| Pass 1 item | Status | What I see now |
|---|---|---|
| Must 1: "not tested yet" label | **Fixed** | Now "in a test, sandpipers chose red", 52.3–55.8 s. `facts.md` row 10 and `out/post.md` are corrected too |
| Must 2: two Lychees in the dissolves | **Fixed** | Clean one-frame cuts at 59.30 and 65.47 s, with no ghosts |
| Should 1: dropping looks like an egg | **Fixed** | A broken cream-and-olive streak at 17.6–18.0 s and 70.5–70.9 s |
| Should 2: "her real size" tags | **Wording fixed, new problem** | "Pepper, to scale" is clear of the rail. "the shrimp, to scale" is not (Must fix 1) |
| Should 3: two faces stacked in the lens | **Fixed** | 24.2 s: a one-frame swap, then a springy growth. 66.4 s: the young worm fades out before the adult appears |
| Should 4: combs label over a closed beak | **Fixed** | The bill is wide open at about 48.3–49.8 s, combs visible, while the label is up |
| Should 5: water dots on top of the beak | **Fixed** | Streaks sit behind the bill: in at the tip, out near the base |
| Should 6: label across Lychee's cheek and forehead | **Mostly fixed** | Clear of the cheek and eye. The right end still touches the neck outline (Nice to have 1) |
| Should 7: "algae and brine shrimp" touching the neck | **Fixed** | Right edge at x 475, above the head and clear of the neck |
| Should 8: shrimp behind the caption | **Fixed** | The lower shrimp stay well below the caption at 27.5–34 s |
| Nice 1: glints over Lychee's body | **Fixed** | None on the bird or the belly x-ray in the frames I checked |
| Nice 2: leg reads as a pillar | **Partly fixed** | Bubbles added, but faint and only from about 38.0 s. The flamingo at 39 s explains it |
| Nice 3: Pepper turning transparent | **Fixed** | She stays solid until the bill closes over her, about 56.7 s |
| Nice 4: egg over Pepper's eye | **Fixed** | It stops just in front of her mouth, about 75.3 s |

## Must fix (blocks publishing)

1. **[5.0–6.75 s, `safezone_01_005.66.png`] The tag "the shrimp, to scale" goes under the app button rail.**
   - Its box is x 565–956 and the rail starts at 930. The last letter already touches the rail, and the camera push makes it worse. This came from the longer wording, and I agree with the automatic ERROR.
   - Fix: in `s_wait`, move `DOT_W` from x 760 to about **x 722**. The tag would then span roughly x 523–914.
   - By my estimate that is clear of Lychee's front leg (about x 480 at tag height) and his foot, which is lower. Check 5.4–6.4 s after rendering.

## Should fix
None.

## Nice to have

1. **[48.0–50.4 s and 52.3–55 s] Both top labels touch Lychee's neck.** "tiny combs in his beak…" covers the neck outline by about 40–60 px. "in a test…" just touches it at 52.3–53 s. Both stay readable and hide nothing important. Moving his head about 40 px right, or the labels up about 30 px, would clear it.
2. **[52.3 s] "sandpipers" is not explained.** Many viewers won't know it is a bird. "in a test, sandpipers (shorebirds) chose red" would help if it fits the width. The current text is accurate.
3. **[about 66.4 s] The lens is empty for about one frame** between the young worm and the adult. It reads as a blink. Leave it unless you are editing there anyway.
4. **[57.5–59 s, 65.5–70 s] The caption covers Lychee's feet.** This was already there in pass 1 and hides nothing important.
5. **[58–69.5 s] A short broken pink line sits at the lower right of the belly x-ray**, about (600, 980) in `key_068.99.png`. It looks like body hatching showing through the window. Tiny.
6. **`facts.md`, label table:** the "in a lab study…" row still says "snippet only: weakest line", which no longer matches the upgraded row 8.

## The places you asked about

- **Beak scene (47.4–57.1 s):** It now explains itself with the sound off. Opening, pumping and closing are smooth, and Pepper is taken in between the two halves with the upper one in front. The tag points at her, and she is the only red shrimp among the clear ones.
- **Hatching (23–25 s):** The egg splits, she hops out, the shell fades, and then she becomes the young worm. One face at all times.
- **Droppings:** Both read as bird droppings. The amber egg haze spreads afterwards and leads into the next scene.
- **Colour card (59.3–65.5 s):** Labels are clear of the bird, and the pigment dots travel from food to bill to neck to body. Lychee's feet stay just above the caption at the end of the push. Nothing suggests the worm makes flamingos pink.
- **Sandpiper label against the narration and row 10:** They agree. The narration says scientists *think* red makes her easier to find, and the label gives the real evidence without claiming it was done with flamingos. I re-checked this because the source link changed. The search summary of the abstract matches: 10 sandpipers, 20 red and 20 pale shrimp, strong preference for red. CORE blocked direct access, so I did not read the page itself.
- **Scene boundaries:** All 13 are clean one-frame cuts with no flashes, holes or ghost figures. Captions carry across some cuts for a fraction of a second, as intended.

**Automatic checks:** 1 ERROR (Must fix 1) and 4 WARNs. I'd accept all four: the thumbnail title echo, the pace approved by ear, "droppings." alone as a reveal, and 0.88 s against 0.9 s. Sound measures −14.0 LUFS and −2.6 dB true peak, with no silent gaps.

## What works (keep doing this)
- The bill opening exactly while the combs label is up.
- Swapping faces in one frame with a springy growth instead of a dissolve.
- Water drawn behind the bill, so the pump reads as movement and not dust.
- Scale kept honest throughout, with the lens used for faces.
- The calm loop back to a clear shrimp, with no question and no moral.

## Fact-check table
The narration is unchanged, so the pass 1 verdicts stand. Only changed items are listed.

| Claim (as shown) | Verdict | Source |
|---|---|---|
| "in a test, sandpipers chose red" | Correct | [Sánchez et al. 2009, abstract on CORE](https://core.ac.uk/works/21247126) (seen through search, not opened) |
| "Scientists think that makes her easier to find" | Correct, properly hedged for flamingos | same |
| "the shrimp, to scale" / "Pepper, to scale" | Correct: about 1 cm beside a bird of about 130 cm | `facts.md` rows 3 and 13 |
| `out/post.md`: "in one test, sandpipers strongly preferred the red ones" | Correct | as row 1 |

**Suggested lesson for `docs/judge-lessons.md`:** "When a tag's text gets longer, re-check its right edge at the end of the camera push, and run the layout check before rendering." This is a repeat of "a fix is checked like new work".

No project files were changed, apart from the review packet regenerated by `judge_kit` in `c:\dev-projects\TeenyTinyology\episodes\e010_flamingo_tapeworm\review\judge\`. My extra frame strips are in `C:\Users\yarde\AppData\Local\Temp\claude\s\393581908466\scratchpad\p2\`.
