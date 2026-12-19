# New lessons from e017

- **A tiny creature beside a big one needs depth, or it reads as a giant.** Both sharp and the same size on one frame says
  "a tick as big as the dog's head". Keep the near one large and sharp, the far one small, low and out of focus
  (`scenery.blurred` + `live_blur`). Frame 0 too: it is the thumbnail. (Coordinator's review of the look frames.)
- **Measure planted feet, don't only look.** The walk itself was planted, but paws slid up to 12 px a frame while he
  stopped and set off, because the stride was simply faded out. Fix: each diagonal pair of paws makes one small lifted
  step to its resting place (`art._foot`). Check: print each paw's world x while its height is 0, over the whole scene.
- **A person's arms must grow out of the shoulders.** `person.draw_child` draws the arms as tubes on top of the dress; close
  up they look pinned on. `art.draw_girl` (neck into shoulders, sleeve, elbow, forearm into the lap) is the fix for close shots.
- **A lowered head needs a thick throat.** When the neck swings down to sniff, its lower line must start far back on the
  chest, and the pale chest marking must fade, or the neck looks pinched and pasted on.
- **Hairs drawn large need a slim root as well as a slim tip.** A blunt root end reads as cut straw.
- **Show the mouth going IN.** If the skin is drawn cut open, the beak must be seen inside it; standing with the nose on the
  surface does not read as feeding (third time: e015, e016, e017). Put the entry point, not the beak tip, at the skin line.
- **Safety steps: each instruction sits on its own tool.** "Slide it under, then turn" over a picture of tweezers tells people to
  twist the tweezers. One tool, one card, its own words. And say what not to squeeze ("her body").
- **An unseen force needs a drawing you can see at arm's length.** Static was 35 px pale yellow on green: invisible. White core,
  gold edge, 90+ px, sharp even when the thing behind it is blurred, plus dotted lines across the gap.
- **Count the legs again in the swollen pose.** A full tick hid her fourth pair and looked like an insect.
- **"Check the ears" means showing the ear turned up, "under the collar" means fingers under it.** A hand resting on top is petting.
- **Keep the animal on the same side from one shot to the next** (he came from the left, then his fur came from the right).
