# Judge report, pass 1 (e016, MP4 of 14:52, 16 Dec 2026), saved shortened by the coordinator
Not publishable yet; one fix pass should do it. Facts 9, Science visuals 6, Story 7.5, Visual polish 5.5, UI 8, Pacing & audio 7.5, **Overall 6.5**.

## Must fix
1. **~22.5-23.0, ~32.0-32.2, ~74.0-74.4 s: Licorice spins like a clock hand when she curls/uncurls** (tail behind the caption; slaps Coconut's cheek at 32.0). Cause: `licorice.path()` fixes the head's heading and adds up bend from the head. Fix: anchor the tail: after building the points rotate by minus the tail's heading and pin the tail to the ground (or his fingers), so the head rolls in along a still body. At least 1 s. Same resting angle in the already-curled shots.
2. **0.0-0.9 (thumbnail!), 3.6-4.6, 36.85-37.1, 38.9-39.5 s: the chest rub is not on the chest.** Hands wave over his knees. Cause: in `coconut.rub_chest` near wrist x 56-72, chest edge there x 26-36, far hand x 112. Fix: near wrist x 0-15, hand turned back, fingers on the cream fur, millipede flat under the palm.
3. **1.1-3.4, 5.0-5.9, 37.3-38.8 s: on the back he waves her in the air** (key_037.49, key_038.64). Cause: `in_hand()` pushes the longer part outward. Fix: for back poses lay her along the back's edge (`Tube.edge`), hand on top, sliding up and down.
4. **~0.93-1.17 and ~37.1 s: the arm breaks between places** (about 8 frames of a square stump with a loose hand). Cause: `rub()` blends in 0.36 s straight past the shoulder; `_limb_soft` cuts the root off. Fix: waypoint in front of the chest over 0.5 s or more, or change place on a camera cut. Check at 30 fps.
5. **~61.5-63 s: millipedes cut off with a straight vertical edge** (key_062.40). Cause: `c.rectangle` clips in `s_proof`. Fix: clip the first to the log's dark oval with the front rim over her; start the second under real leaves.

## Should fix
1. **The link that carries the whole point is never drawn: liquid on fur, mosquito turns away.** Leave a wet brown sheen where he rubs (36.9-40.5 s). At 77-79 s let Poppy approach that sheen and veer off.
2. 43.5-46.9 s: "shared" is not shown. Right-hand neighbour reaches for her; one monkey slides side or tail along Coconut's back. Fourth monkey partly off frame / under app buttons: group ~10% smaller or x 990 -> ~900.
3. ~39.5-39.7 s: the tail teleports (pose blend + `tail_up` layer swap). Tail already up at a cut on "through", or swing round the outside over 0.6 s.
4. ~27.2-29.2 s: ants moonwalk (`ant()` always `flip=True`). Back off one step, turn by rotating (never mirror through zero), walk off forwards.
5. ~65.1 s: finger never touches her (20 px gap). Move target 30-40 px left and down, hold contact 0.2 s.
6. Pale green smudge between chest and far arm in every chest-rub pose (key_036.87, ~x 690, y 890): `_limb_soft` fades the far arm with no body behind it. Draw it solid when `far_front=1`.
7. Caption "Then he rubs" lasts 0.60 s: break as "Then he rubs her | along his back,".
8. 34.5-36.8 s: drool looks like white pins. Start at the lip line, thinner, uneven, no round ends.

## Nice to have
- 40.87 s: Coconut suddenly shrinks ~25% across the cut; match the size, then pull back.
- 56-59.8 s: label the blue half "rainy season" too.
- 69.5 s: Licorice falls through the "11 of 15 died" label; start the label after she lands.

## Facts
All narration claims check out, including the hook's "all over himself". One correction for `facts.md`: the 2000 paper (Valderrama) names only the back, rolling and tail wiping; credit the rest of the body to the New York Times (2000, "head to foot", seen only as a search excerpt).

## What works, keep
Capuchin anatomy, walk, sit-down, sleeping pair at dusk; "It isn't proof"; "11 of 15"; the lab scene without sound; centred labels, plain English.
