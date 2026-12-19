# Judge report, pass 1 (e030, MP4 of 11:18, 19 Dec 2026), saved shortened by the coordinator
Facts 9, Science visuals 8, Story 7.5, Visual polish 7.5, UI 8.5, Pacing & audio 8, **Overall 8**. Publish after fixes; no re-voicing.

## Must fix
1. **33.1-33.8 s, "So do millions": a ruler-straight brown slab appears under the sand,** with buried shells already inside before any have landed. Cause: `s_pile` caps the fill with `min(FLOOR_U + 30, ...)`, a flat line, and `under` fades in the whole lower frame. Fix: give the cap the sand's wavy edge and colour, darkening slowly; or keep the sand opaque and only show shells that have fallen onto it.
2. **48.4-50.3 s, "They stack up": nothing is stacked.** About 26 loose squares flicker in the air in new random places 15 times a second. Cause: `r = rng(int(t * 15))` in `s_blocks`. Fix: fixed seed, start time and landing spot on the current top course for each block; slide or drop about 20 px in 0.25 s and stay. Fewer and larger (10-14).

## Should fix
3. **70.1-72.8 s, "as small as a coin": no coin on screen; the lens makes Penny a third of the pyramid's width.** The point of the episode is said but not seen. In `s_end_zoom` put `props.coin` beside Penny in the lens at equal size (both about 0.6 scale), landing on "coin" (71.45).
4. **42.4-44.4 s: the biggest time jump is invisible with the sound off.** Same cliff and label carry across the cut. In `s_cut` use "millions of years later" from C0 to about 44.2, then the tools label.
5. **66.53-66.9 s: "is carved from an old sea floor" stays up over the stone full of Penny's shells** = says the Sphinx is nummulites (facts.md row 9 forbids). Cause: `F0 = end.start - 0.62`. Use about -0.22 and start the zoom-out (`O1`) at F0 + 0.1.
6. **50.4-50.9 s: the pyramid turns white in 0.4 s, unexplained, then brown again at 63 s.** Hold the white longer, label "covered in smooth white stone" (perhaps first Strabo label), and "today" on the Sphinx shot. Number label needs its noun: "about 2,300,000 blocks" (keep that it is an estimate).
7. **60.9-63.3 s: "made this morning" muddles the joke** (it is the builders' lunch). Use "the builders' lunch: about 4,500 years ago" above "about 50 million years old".
8. **46.93-46.97 s: the cut block swaps in one frame** from flat layered wall to pillow-shaped block, lower right corner below the ground. Cause: `if g >= 1: props.block(...)`. Keep the cliff's layers and cracks on the block face, straight base; or crossfade 0.2 s under the dust.
9. **44.6-46.5 s: about a dozen mallet blows are silent.** Left man: 44.63, 44.99, 45.36, 45.73, 46.09, 46.46 (right man 0.18 s later). Add clicks at gain 0.02-0.03 for the left man, offsets from "cutting".
10. **20.9-21.6 s: the body filling with red dots looks like a rash.** Fill from the feet up as a moving edge, mixed soft colours, over a parchment body.
11. **63.3-66.5 s: Pancake makes the Sphinx look small** (real one about 20 m high) and hides its hind leg. `ws` 0.30 -> about 0.14, walk her past the front paws.
12. **63.3-66.5 s: "cut straight out of the ground" is not shown.** Draw low rock walls behind it with the same layer lines running through (it sits in a cut ditch).

## Nice to have
- 8.0-8.7 s: hold Pancake facing us about 0.5 s, start the sea after.
- 9.5-10.5 s: bubbles past her face hint at drowning; move them to the sides.
- 13.5-14.5 s: fish pass behind the label and badge, then 0.4 s nearly empty; cut to Penny sooner.
- 58-59 s: one enlarged lentil hardening beside a shell would show why people mixed them up.
- 53.7-56.1 s: lens handle touches Strabo's tag. 2.0 s: target block more speckled than its neighbours. 56.2-56.35 s: speech bubble briefly empty.

## Facts
All hold. "Hundreds of rooms": no source with a count. Strabo's translation adds "not improbable": "only a story" is our comment, not his view. Real quarrymen undercut blocks; ours is a fair simplification.

## Keep
Thumbnail, both zooms, rooms growing, shells to stone, equal-size coin with guide lines, 30,000,000,000,000 beside 1, Strabo's chip heap, camel pace.
