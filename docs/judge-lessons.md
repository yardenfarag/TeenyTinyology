# Judge lessons: what the video-judge keeps catching

A running list of lessons from every judge pass, written as general rules for **future** episodes.
Read it before writing a script (step 2), before the look frames (step 4) and before rendering (step 6).
After every judge pass: save the full report in `episodes/<ep>/judge_reports/passN.md`, then add or strengthen
lessons here (cite the episode). When a lesson is caught a second time, mark it **(repeat)**. It should
probably become an engine default or a checklist item.

## Now automatic (`python -m engine.ep check <ep>`, runs after every render)
`engine/checks.py` catches these lessons by itself. They are still listed below so the reasons stay on record.
A failing check cites its lesson. When a new lesson can be measured, add a check rather than another paragraph,
and plant the mistake in a tiny timeline to prove the check catches it.

| Lesson below | Check |
|---|---|
| Never say a sound; SFX anchored to words in the line | script · spoken sound, sfx |
| ElevenLabs stray sound (voice QA must be empty) | script · voice QA |
| Hooks and closing lines must survive the host list | script · absolute claim (WARN: re-read facts.md hedges) |
| Introduce characters as "This is <Name>." | script · intro |
| Assert the timeline has no holes | timeline · hole |
| Cut, not crossfade, when the same character is in both shots | timeline · double character (e010) |
| A transition needs an overlap or it is a cut | timeline · transition |
| End card readable for at least 4 s | timeline · end card |
| Frame 0 must not be black | timeline / layout / mp4 · frame 0 |
| No caption < 0.9 s; no weak line endings; no one-word orphans | timeline · caption |
| Safe zones; nothing under the app UI | layout · app UI (ERROR), safe zone (WARN) |
| No caption overlapping a label; top labels vs the watermark; tag/label collisions | layout · on caption, on watermark, overlap |
| A label beside a caption needs about 2 s | layout · label time |
| On-screen labels must not repeat the caption | layout · echo (labels only; name tags are exempt) |
| Draw labels after `c.restore()` | layout · zoomed label |
| Labels ≥ 34 px | layout · text size |
| A camera must never show past its background | layout · black edge |
| Black frames; frozen > 2 s (captions + badge masked; the still end card is exempt) | layout / mp4 · black frame, frozen |
| Judge a scene against the episode's own baseline | layout · still scene |
| Don't hold a still frame > 5 s, even inside a lively scene | layout · still stretch (sliding 4 s window, added after e007 pass 1) |
| Loudness, true peak, sample peak, silence | mp4 · loudness, true peak, clipping, silence |
| Format (1080×1920, 30 fps, H.264 + AAC); an MP4 older than the code | mp4 · format, stale |

Not automatic (still the judge's and your job): facts, anatomy, "every narrated verb has a visual payoff", a tag
pointing at the wrong thing, faces under the caption band, scale consistency, story clarity.
The per-episode `verify.py` scripts in e002/e004 are superseded by `engine.checks`.

## Story & script
- **Hook in the first 2 s.** Open on a teaser frame with the episode's big question on screen before the narrator
  starts (e001 pass 1).
- **Narration about mystery: a hedged statement, never a question** (owner, e008, replacing an e001 note that asked
  for questions: "i prefer we not ask stuff"). "How the worm pulls this off… scientists are still figuring out" was
  flat because it was vague, not because it was a statement: name the open question plainly ("Whether she does it on
  purpose, or it's a side effect, is still a mystery.").
- **Name the exact species when a story follows one life cycle.** A group name ("horsehair worm", "flea",
  "tapeworm") covers many species with different hosts and cycles. Put the scientific name (italic) on the end
  card, and record in `facts.md` which species the story follows (owner, e001: the end card said "horsehair worm";
  it is *Paragordius varius*). The judge missed this, so check it explicitly.
- **Hedge open science honestly.** "Scientists think so… but how is still a mystery" is fine. Never state a
  hypothesis as settled (e001 pass 1: an overstated claim had to be reworded).
- **Every narrated beat needs a visual payoff** **(repeat ×10: e009 pass 1 ("rains" with no rain, "leaves her body" with invisible 6 px drops, "easy to hurt" with nothing hurting), e008 pass 1 ("drawn to", "catch", "carry"), e001 pass 2, l001 pass 1, e003 pass 1 twice, e004 pass 1, e005 pass 1 three times, e006 pass 1, e007 pass 1 three times)**. e007: "She can't let go" over a frozen ant (now she tugs twice, legs scrabbling, in a head close-up); a `gulp` over a cow whose chew was a 10 px jaw twitch at wide-shot scale (an action must be sized for the shot it is seen in: `clover` now grinds sideways and a bump travels down her throat); "goes back to work" over an ant standing still (now she picks up a crumb and walks off with the line). A NEGATIVE verb ("can't", "won't", "isn't") still needs the attempt on screen. e006: "may even help mites leap aboard" showed sparks and then a mite simply appearing on the petal; the leap (the episode's newest fact) never happened on screen. **A "how it happened" line that comes after the event needs its own actor**: Sprinkle was already in the nostril, so the lens silently rewound. Use a second individual (the line said "mites") and put the verb on its word. e005: "holds on with a crown of hooks" over a head floating in open gut (now sunk among villi drawn IN FRONT of the crown, with a tug on "hooks"/"suckers"); "the oldest ones break off" while the tail was off frame (now the body ends inside the frame and the last two segments pop free on "break"); "swallows Pip" with no swallow (now eyes shut, chin dip on the gulp, a lip lick). Verbs of action (holds, breaks, swallows, hatches) are the ones that go missing: list every verb in the script and name the frame that shows it.
  e004: the "a sac" tag was placed *at* the sac's own coordinates, so the sac grew out behind its own name tag.
  A tag's pointer tip goes at the thing; the bubble must not sit on it. When the thing is the beat, use
  `pointer=False` and put the bubble beside it, and make the sub-line add a fact the caption does not say.
  e003: "the heart is just a stop" played over nothing (Dilly was drawn *under* the heart), and "Poppy doesn't
  inject her" had no Dilly on screen at all. Root cause both times: drawing order and late entrances, not the
  idea. Engine fix: `biscuit.draw_chest` now draws the worm callback last. Check: for each line, name the thing
  the viewer should see move on its key word, then scrub to that word. If the narrator says
  "until she finds the water", start her far away from the water (e001). On a whiteboard: when the narrator states a
  rule ("split in two directions, and you get…"), draw the rule, not just its result (l001: "1 way / 2 ways / 3 ways"
  tags; a dividing cell). Before rendering, list every line whose time on screen adds nothing new to the board.
- **An etymology must fit the history, not just the mechanism** (l002 pass 1). "That loop is the 'auto' in
  autoinducer" sounded right and was false: "autoinduction" was named in 1970 because the cells make their own
  inducer; the *luxI* feedback loop was found in the 1980s. A name can't come from a mechanism discovered after it.
  facts.md had marked it "confirmed" from sources that only supported the loop. Check every "that's why it's called…"
  against a source about the *naming*, with its date.
- **Closing summaries are claims too.** "All of them, single cells" was false for one item in its own list
  (*Streptomyces* threads, l001 pass 1). Re-check every word of the recap against facts.md.
- **An absolute "never" is true only from the moment it becomes true** (e004 pass 1). "He'll never shed his shell
  again" was said at infection; the crab keeps moulting (and changes shape) for months until the sac emerges, and
  only then stops. Place each "never / no more" line at the point in the story where it starts to hold, and check
  the order of the beats against the timeline in facts.md, not just each claim on its own.
- **Hooks and closing lines must survive the host list on Wikipedia** **(repeat of the l001 "absolute claim" lesson:
  e003 pass 1)**. "This worm can't grow up without a dog" was the owner-approved hook, and false: coyotes, foxes and
  wolves are normal hosts, cats occasional. The same overstatement sat in the thumbnail label and the closing line,
  and the episode's own facts.md already said "dogs are her main home". Re-voicing cost two lines and one more
  owner approval. **Checklist item before the narration preview:** read every can't / only / always / never /
  needs in the hook, the thumbnail text and the closing line against the hedge column of facts.md. Describe the
  story's own animal ("grows up inside two animals: a dog… and a mosquito") instead of a rule for the species.
- **An absolute opening claim and a later exception must meet on screen** (l001 pass 3). "Every bacterium is a
  single cell" plus a later "threads of many cells" label reads as a contradiction unless the label says
  "exception". Better: soften the opening ("almost every").
- **Name every example, or say why you can't.** In a list of examples, one unnamed item stands out: the owner
  asked why the star-shaped bacterium alone had no name (l001). It had been renamed (*Stella* to *Allostella*,
  2025) and we had quietly dropped the name. Use the current name and keep the old one in a note, since that is
  what viewers search for.
- **A board note must mean something to a viewer.** "(not to scale!)" is a note to ourselves; "really thousands of
  times bigger" is the fact it stands for (owner, l001).
- **Board labels are shorter than the narration, so they lose qualifiers** **(repeat ×3: l001 passes 1–3: "more
  surface", "strongest glue", "a third of Europe")**. "small = more surface" dropped "per
  volume" and became false (l001 pass 1). Check each label as a stand-alone claim.
- **Define every term at first use, on the board if the script doesn't** (l001 pass 1: flagella, archaeon).
- **On a big board, draw in sentence order.** When the narrator names a thing before describing its shape
  ("A vibrio is a curved rod"), write the label first. Otherwise the label waits behind the drawing and lands
  seconds late (l001: up to 10 s) **(repeat ×3: l001 passes 1–3)**. Check with the lag test: board item start minus
  its cue word, and run it over the whole lesson, not just the start and end (mid-lesson stills of 6–10 s, pass 3).
- **On-screen tags must add information, not repeat the caption** (e008 pass 1: "still being studied" under "is still a mystery") (e001 pass 2: the tag "like Pixie once was"
  repeated the caption) **(repeat: e004 pass 2, ~15 labels)**. A label written as "the key words of the line" is an
  echo by construction; write each label as the one fact the line did *not* say, or leave the line alone.

- **A tag with no pointer must sit ON its subject, or it names whatever is nearest** (e008 pass 1). "a nerve cell"
  was parked (pointer=False) in empty tissue because the neuron it meant sat under the app rail, so on a phone it
  named Cashew. Bring the subject into the safe zone instead of moving the tag away from it, and point at it.
- **An episode's own SFX can break the loudness limit** (e008 render 1): a 3 s `purr` at gain 0.05 under the voice
  pushed the AAC file to +3.6 dBFS (true peak +2.3). Long low-frequency effects (purr, hum) stay at gain <= 0.02 under
  speech. To test a fix fast, run the episode's `make_audio` alone and encode it to AAC (192k) before a full render.
- **A cause the story relies on must be on screen once** (e008 pass 1). "A brave mouse is easier to catch" assumed
  the viewer knew a cat eating the mouse moves the parasite; nothing showed or said it. When a step of a cycle is
  implied, give it a label ("if a cat eats her, Cashew gets inside").

## Narration audio
- **ElevenLabs clips carry stray sound at their edges** (l001 preview, owner: "cut midway", "missed heartbeats", "a
  sound like he is going to speak"). With neighbouring lines sent as context, a clip often ends with 0.5–0.9 s of
  silence and then the first ~50 ms of the NEXT sentence, cut hard. Some start with the previous sentence's tail.
  Now an engine default: `voice.clean` strips edge fragments, caps silences inside a line at 0.6 s, fades the edges,
  and writes lines that still sound wrong to `voice_cache/qa.json`. Re-take those before the owner listens.
- **ffmpeg `loudnorm` silently stops being linear** when the gain would push peaks past its true-peak limit. It then
  compresses dynamically, lifting quiet parts: the l001 jingle came out at the voice's level, whatever gain it was
  given (l001 pass 1). Lessons use `mix.normalize_linear`: one gain plus a soft limiter on the few peaks. **(repeat: e008
  renders 1 and 3: the Shorts' loudnorm overshot to +2.3 / +1.2 dBTP on one transient.)** Since e008 the Shorts
  (`kit.episode_audio`) use it too.
- **Long narrations go to the owner in batches** (`engine.preview ... --batches`), one per section, with a
  timestamped line list. Nobody can review six minutes in one pass.

## Audio (engine defaults and checks)
- **Harsh synthetic sibilants make AAC overshoot** (e008 renders 1-3). The voice had near-Nyquist sample jumps
  (0.7 per sample on "changed", "This is"); AAC cuts above ~16 kHz and the cut rang, so a -3 dBTP WAV came out at
  +3 dBTP. Neither lowering the purr nor a lower limiter ceiling fixed it. Engine default now: `kit.episode_audio`
  rolls the mix off above 15 kHz (`mix.soft_lowpass`) and normalises with `mix.normalize_linear`; AAC then adds
  ~0.4 dB. To test, run the episode's `make_audio` alone and encode to AAC 192k before a full render.
- **`mix.mixdown` padded the ducking curve with zeros.** The music is multiplied by a curve derived from
  the voice; `fit()` pads with 0.0, so any stretch where the picture outlasts the narration — i.e. every
  end card — had its music multiplied by zero. e002 shipped 2.0 s of *absolute digital silence* under its
  end card before this was found. Now padded with 1.0 (engine fix, e002 judge pass 2).
- **Measure true peak and sample peak, not just LUFS.** e002 passed at −14.0 LUFS while carrying a
  **+1.97 dBFS** clip from one sound cue stacking on the voice. Loudness normalisation does not remove it.
  Decode to f32 and assert `max|x| <= 1.0` and peak ≤ −1.5 dBFS.
- **Check for silence explicitly.** Decode and assert no window ≥ 0.75 s has RMS < −60 dB. A silent tail
  under a still end card is the Shorts loop point.
- **One loud cue can clip the whole mix.** Keep SFX gains low where they land on a stressed word under the
  voice; e002's `click` at 0.13 had to come down to 0.07.

## Facts against what viewers will check
- **Viewers check Wikipedia, so facts must survive it** (owner, l001: Wikipedia dates the Black Death 1346–1353; we
  said "1347 to 1351" from peer-reviewed sources). Where reliable sources disagree, write what is true under all of
  them: "mid-1300s", "at least a third", "the 1890s", "thought to kill" for estimates. An adversarial fact audit
  before the final render found 12 such fragile claims that five judge passes had accepted.

- **A colour that means one thing across the board must mean it in every region** (l002 pass 1). Gold dots were
  the signal in five regions and cholera toxin in one, so that region showed "few cells: lots of dots, many: none",
  the opposite of the lesson. Before drawing a region, list the throughline symbols and their meaning; a new thing
  gets a new mark.
- **Draw fills before the outlines they sit under** (l002 pass 2). A gold hatch drawn after blue cells tinted them
  slate grey, the colour that meant "dark, alone" elsewhere on the board. Hatch the area first, then the cells.
- **A re-voiced line that gets longer needs new board content** (l002 pass 2, repeat of "a fix is checked like new
  work"). Correcting b9 added 3 s and left 8.6 s with a still board. After any re-voice, re-run the still-stretch check.
- **The thumbnail must not contradict the lesson** (l002, own QA). "How bacteria COUNT themselves" for a lesson whose
  point is "they don't count heads". Read the thumbnail text against the misconception step.
- **Re-check the cue order after inserting an item** (l002 pass 1 fixes). A new underline cued to a later line was
  queued before two earlier labels and held them back 10 s. Run the lag test after every fix pass.
- **The camera must not leave a region until its last label has had about 0.8 s on screen** (l003 pass 1). The pan
  started 1.0 s before the next line, which is exactly when the previous line ended: the new term "= eukaryotes" was
  readable for 0.3 s and a punchline's visual ("2 out of 3") left during its own pause. The pause after a region's
  last line belongs to that region. Start the pan about 0.45 s before the next line (the title then writes under
  its first words) and re-run the lag test, since the next region's first items shift.
- **The lag test only sees items that have a cue** (l003 pass 1). "after 12 years of trying" was chained on
  `pen.free` behind "2020: grown in the lab", so it showed zero lag while landing 2.3 s after "twelve years" was
  said, on a still board. Any label that answers a spoken phrase gets its own cue word; chain only what the
  narrator does not name.
- **A mark's shape is part of the colour code** (l003 pass 1, repeat of the l002 colour lesson). Red rod + gold loop
  meant "bacterium" and red rod with folds meant "mitochondrion" everywhere, except one drawing labelled "a human
  mitochondrion" that used the plain rod, under the words "no longer a bacterium".
- **Letter strings on the board: no G in Gochi Hand** (l003 pass 1). Its capital G reads as 6 ("AU6CCA6U"). And a
  ring drawn round a letter runs through it; underline the letter instead. Its digit 5 reads like "S" (l003 pass 2:
  "5 clues", the step-5 number): keep a 5 next to a word that settles it.
- **A later pan pushes the next region's first drawings back** (l003 pass 2). Fixing the early camera exit cost
  region 5's opening pictogram 0.5 s (it finished after its own sentence). When the pan moves, re-time the first
  two items of the next region too: a faster title (higher `cps`), or the pan offset tuned per region to the slack
  the last label has.

## Science in the pictures
- **A gesture for "can't" must not show a different ability** (e006 pass 2). A big hop for "a mite can't fly" showed a
  mite that jumps; these mites can't jump either (2025 press). Use a reach that goes nowhere instead.
- **Check each insect's resting posture, not just its anatomy.** Mayflies rest with their wings *upright*, pressed
  together over the back (e001 pass 2). Look up a photo of the resting pose for every new character.
- **Events happen where and when they really did** **(repeat: e009 pass 3: a parachute opening in black space, with the whole craft under it — only the descent capsule returns, and a chute needs air; now the module drifts off, a re-entry glow, the sky turns blue, then the chute pops)** (e009 pass 1: a dried tardigrade woke inside the lens while the capsule was still in orbit, but they were revived with water back on Earth; the lens now fills with water first).
- **Exits and entrances happen where they really do** **(repeat: e006 pass 1; e008 pass 1: oocysts drawn at the cat's face on "have babies" — now they leave from behind the tail)**. The worm leaves through the tip of the abdomen,
  underwater, not out of the back (e001 pass 1). e006: mite eggs appeared at the mouthparts and rode on a front leg;
  mesostigmatid mites lay from an opening on the underside between the leg bases. Look up the opening before
  animating "lays eggs" (or births, droppings); slide the egg out from under the body and step away from it.
- **Keep scale consistent across scenes.** If a diagram says "several times longer", every later shot must show
  that length (e001 pass 2). Larvae are tiny; draw them at true relative scale (e001 pass 1).
- **Background props are rulers too** **(repeat of true relative scale: e003 pass 1; repeat e005 pass 1 twice)**. e005: a 30 cm ruler drawn inside the magnified gut made the gut ~35 cm wide (a cat's is ~1 cm): a size comparison goes on a card of its own, never inside a magnified setting. And egg packets drawn 1/7 of the larva and 4x the crumbs reversed real sizes (120-200 µm vs a 2-5 mm larva): keep one hero item with a glint instead of drawing everything big. Red blood cells drawn at
  one size in every blood shot made the babies 1/7 of their mother's length and as thick as her, made the foot-long
  adult thinner than one cell, and made the young adult shorter than the babies. Set the prop's size per shot from
  the subject's real size: a red cell is about as wide as a microfilaria and a speck next to an adult worm.
  Engine default now: `bg.blood_cells(rad=...)`. Keep the cute close-ups inside a lens, where a new scale is
  obvious. And when the props shrink, the shot loses motion: give it a camera move (e003, motion scan).
- **Show consequences on the body.** After a parasite leaves, the host looks emptier (e001 pass 2).
- **Tiny key actions need a close-up.** A 25 px swallow reads as nothing on a phone. Zoom in or exaggerate
  (e001 pass 2).

## Drawing bugs that only show at some parameter values
*(found in e002's own storyboard pass, before the judge — the same class of error will recur)*
- **Never size an interior shape for the extreme pose and rely on another shape to cover the excess.**
  Mango's mouth cavity was drawn deep enough to sit behind a fully-dropped jaw, so at every smaller gape
  the uncovered part hung outside her head as a dark smear (e002). It read as a shadow, and two rounds of
  hunting `st.shadow` went nowhere. Build the shape **from** the live parameter instead — the cavity is now
  the wedge between the two biting edges at the current jaw angle, so it cannot leak at any value.
- **Decorative motion inside a body must not look like a character** (e007 pass 2, fix-introduced). To give the
  inside-the-head shot more motion I slid a "mouthful" along the food pipe: a separately outlined capsule, twice the
  tube's width, in the worm's own beige, passing her head on "This is Willow" with her name tag sitting on it. It
  read as a second worm, then faded out mid-frame like a glitch. If a tube must bulge, deform the tube's own outline
  (15-20%, no end caps, no outline, no highlight), and never near the hero or under a tag. Same for a swallow:
  `clover._neck` now bulges the throat line itself; the first version was a white ellipse with its own outline
  and read as a button. Prefer motion that cannot be mistaken for a thing: light, specks, the hero's own idle.
- **A blade drawn in a few long segments shows joints** (e007, own QA). `taper` stroked each flattened segment at
  its own width, so a nearly straight blade came out as a bamboo cane. Resample to short, even steps first.
- **Never hide a growing thing with a mask rectangle** (e004 pass 1: the needle "pushed in" by sliding a
  shell-coloured rectangle down over it; once in, the rectangle sat inside the crab as a green pillar for 6 s).
  Draw the thing to its current length from the live parameter instead.
- **Never stride an outline polyline.** Dilly's ink line used every 5th point, so it cut straight chords across
  tight bends and the long worm looked faceted (e003 pass 1). Draw outlines through every point.
- **Paint occlusion before the occupant, never after.** The throat vignette inside Mango's mouth was painted
  after the `inside()` callback, so it dimmed the parasite in the one shot the whole episode is built around
  (e002). Anything that darkens a cavity goes down first.
- **A character scaled to fill its container reads as texture, not an animal.** Roly at full gape width
  became a striped wall with eyes at the bottom (e002). Leave margin on all four sides so the silhouette
  still reads.
- **Ground shadows need ground.** `st.shadow` under a swimming fish is a grey smudge that never connects
  (owner, e002) **(repeat: e007 pass 2: Peanut's contact shadow hung on the sky while she was on the grass blade;
  `peanut.draw(shadow=False)` off the ground)**. Characters in open water or in flight get no contact shadow; characters resting on a
  surface do.
- **A head drawn as a separate outlined shape reads as a mask.** Roly's cephalon is immersed in her first
  body segment, so the head-on view is one continuous silhouette with a suture line, not a face plate stuck
  on the front (e002). Check what is anatomically continuous before splitting a drawing into parts.
- **Foreshorten a body seen end-on.** Drawn at its true length, a head-on isopod is a tall cone; it needs a
  `tilt` that says how far above it the camera sits (e002).

- **Never turn a character by scaling it through zero** **(repeat of the e005 rig lesson: e007 pass 1)**. Peanut
  "turned round" on the blade and on the ground with `c.scale(sx)` animated 1 -> -1: two frames of a flat sliver, on
  the hero, on the line that names the action. A side-view rig can only turn by ROTATING. Plan the staging so it
  never needs the mirror: she walks round the blade to the other side, comes down head-first, steps off still
  heading the same way, and the "next evening" is a new shot. If a mirrored pose is ever needed, change it in a cut
  or behind something, never on screen.
- **A see-through wash needs an opaque underpaint on any character that stands in front of something** (e007 pass 1).
  The illustrated fill is 88% opaque, so the grass blade showed as a pale stripe through Peanut's body for the whole
  hero shot, and one ant showed through another. `peanut._solid`, `clover._white`: paint the shape solid first.
- **Build animals that move on a structure, not out of stacked ovals** (owner, e005 Mochi). A body made of separately
  outlined ellipses (torso, chest, neck stroke, head) looked like "a pile of lumps", and every pose that moved the
  head exposed a bulge or a floating head; three patch rounds failed. Fix: a rig (anchor points for neck root, head,
  legs, tail) whose body parts are drawn as one `Style.silhouette`, and a head that turns by yaw (face morphs 3/4 →
  front → 3/4) instead of a squashed `scale(fx)`. Check every new pose in a short motion test, not only stills.

## Animation & polish
- **One setting, one camera** (owner, e004 v1: "a lot of scenes put together, not smooth"). Each scene had its own
  `framed(...)` with its own zoom and focus, so every scene boundary re-framed the same crab and read as a jump even
  with nothing moving in the story. Drive the camera from a keyframe list for the whole setting (`cam_at(t)` in e004)
  and let scenes only change what is drawn; then boundaries can be plain cuts. Keep the character where he is
  (Kiwi stays on the rock after the launch instead of jumping home). Measure it: mean grey change per 0.1 s on the
  encoded file, captions masked, and list the biggest steps; anything that is not a planned transition is a jump.
- **A transition needs an overlap or it is a cut.** `render_frame` draws the first live scene plainly; an iris or fade
  only plays while the previous scene is still live, so extend the previous scene's end by `trans_dur` (e004:
  both irises and the end-card fade were silently cuts).
- **The climax needs real animation:** anticipation (crouch), action (leg kick, stretch), an eased arc, a landing
  into the effect. A pose sliding along a path looks flat **(repeat: e001 pass 1 + pass 2)**.
  Root cause in e001: the action had no time. Its window was squeezed between the end of a line and a sound cue, so
  it began before the scene did. **Budget the silence for a big action in the script** (the pause before the
  silent beat). A jump needs ≥ 1.3 s: 0.5 s crouch, 0.8 s airborne. Then check the scene's start and end times
  against the action's start and end. Pickle now has `kick=` (take-off pose).
- **End-card icons are held to the same standard as scenes.** A fix in a character's pose must reach every place
  she is drawn, including the icons (e001 pass 3: flat-winged mayfly icon).
- **Effects respect the medium.** Bubbles only under water, splashes at the waterline (e001 pass 3). **(repeat: e009 pass 1: big clear spheres floating in the air over the moss read as soap bubbles; water droplets cling to leaf tips.)**
- **Use a cut, not a crossfade, between two shots of the same character at different positions or zoom.** **(repeat: e009 pass 1: four fades ghosted Teddy — a giant half-faded Teddy across the wall shot, a tun over the capsule, a tun over the Earth, two Teddys under the end-card title. Default to `transition="cut"` whenever the same character is in both shots. Pass 2 found three more: list every `tl.add` and ask "is she in both shots?" for each.)** A
  crossfade shows two copies of her (e001 pass 3) **(repeat: e007 pass 2, e010 pass 1: two Lychees, twice; now an automatic check)**. e007's day-to-evening dissolve had
  Peanut leaving on the right in one shot and standing at the blade in the other: five ghost ants for 8 frames. A
  dissolve for "time passes" is fine for the LIGHT; keep every character out of the incoming shot until it is over
  (she now runs in from the edge after the fade).
- **Two fast things at once cannot be followed** (e007 pass 2). Peanut's 0.33 s turn happened under a 0.4 s whip
  zoom. Finish the camera move first, then do the action in the settled frame, and give a turn at least 0.5 s.
- **Lighting stays continuous within a sequence.** A night jump means a moonlit underwater shot (e001 pass 2).
  Use `bg.underwater(night=True)` for that, plus `pickle.draw(..., night=True)` for pale antennae.
- **A dark wash with a caption on it reads as a rendering glitch**, the same way a grey dim does. e002's
  sex-change beat darkened the frame and wrote "forward, into the mouth" over it; it looked like a fault.
  Move the character instead and let a normal label carry the words.
- **Time-passing effects must read as intentional.** **(repeat: e009 pass 1: three day/night tint dips in 2 s read as a strobe; now one slow night with a moon crossing.)** A grey dim looks like a glitch. Use a moon, stars and a blue
  cast, or skip the effect (e001 pass 2). Tint with cairo `OPERATOR_MULTIPLY` (blue), not a semi-transparent
  dark paint (which turns grey).
- **Don't hold a still frame > 5 s** **(repeat ×4: e001 pass 2, l001 pass 1 and pass 2, e007 pass 1)**. e007: once
  Peanut clamped onto the blade, the hook held 8.5 s of near-still picture inside the first 14 s; a character who
  is WAITING still needs a world that moves (the blade swaying with her on it, nearer blades moving, a push-in you
  can see). The per-scene motion check missed it because the scene's climb raised its average: scan with a sliding
  4 s window, not per scene. Add a slow push-in or a
  small idle motion (e001). On a lesson's final zoom-out, give every recap word and the teaser something new on the
  board: light up each region as it is named, underline, draw the teaser (l001). **Checklist item:** before
  rendering, list the stretches where nothing new appears on the board (board item starts, camera moves, erasers)
  and fix every one over 5 s at the start or end of a lesson.
- **A fix is checked like new work** **(repeat ×9: e009 pass 2 (the fix for "woke in orbit" filled the lens with water in orbit — water in space, same error; and only 4 of 7 ghosting fades were switched to cuts: check EVERY boundary, not the ones the judge named), e003 pass 2, e004 passes 2 and 3, e005 passes 2 and 3, e006 pass 2, e007 pass 2)**. e007: the motion fixes brought in a capsule that read as a worm, a white swallow "button", a label parked on a newly flicking ear and crossfade ghosts. **Every element added to answer a "too still" note is new art: check what it resembles, what it passes behind and what now moves under existing labels.** e006: a re-targeted flight path for the closing bird ran its bill straight through another flower on the way; **when a fix re-targets a path, check what lies between the start and the new target.** e005 pass 3: lengthening a label window (to reach 2 s) parked it on the worm's tail exactly when the segments broke off. When you extend a label, re-scrub its new END against the camera framing at that moment, not just its start. e005: sinking Noodle's head among villi (to show her grip) put her face behind the caption bubble in every wide shot and gave the new foreground villi flat rectangular bottoms. **Check after moving a character:** scrub the whole setting and make sure its face stays out of the caption band (y 1340–1460 screen) in every frame; foreground props run off the background or fade out, never end in a straight edge. e004: the pass-1 push-in carried a
  label off the frame; the pass-2 parked label then collided with a tag that still drifted with the camera. After a
  fix, re-scrub the whole window the fix lives in, with every other moving element in it, not just the fixed item. e003 moved two labels away from the badge but kept
  their 0.8 s windows, and a new "heart" tag covered the very worm the fix was meant to show. After every fix pass,
  re-time what moved and re-scrub the shot it lives in.
- **A label beside a caption needs about 2 s** (e003 pass 2: three labels read for 0.8–1 s) **(repeat ×3: e004, e005 pass 1: five labels 0.6–1.5 s)**. Measure on the MP4. Root cause every time: a window from one word to the next line's start. Run a label from its cue to the NEXT label's cue (chain them), not to the end of its own line.
- **A tag must not appear before its subject is on screen** (e005 pass 1). The "Pip" tag was anchored to the larva's x and clamped to the screen edge while he was still off frame, so for 2 s it pointed at an egg packet. Start the character on screen (or start the tag when he enters), never clamp a pointer onto something else.
- **Draw labels after `c.restore()`** (e003 pass 2). Inside a camera push they grow, drift and can leave the safe zone.
  **(repeat: e004 pass 2)** A label anchored to a *world* point through `cam.screen()` drifts with the push just the
  same: the pass-1 push-in carried "rock barnacles" off the left edge. Park labels at fixed scene coordinates, or clamp
  the anchored centre into x 60+half-width .. 900-half-width.
- **A second character on a travelling wave sweeps across the hero** (e003 pass 2: the male covered Dilly's face at
  the babies beat). Scan the whole window, not one still; draw the newcomer behind the hero. And know which end of a
  path is the head: `along(path, d, L)` puts the head at distance d, i.e. the far end when a worm "grows" along it.
- **A fix is checked like new work** (l001 pass 2). Pass-1 fixes brought in a new overstated label ("strongest
  glue") and late tags (queued after the drawings). Re-run the lag test and re-read every new label against
  facts.md before re-rendering.
- **Night scenes:** dark ink outlines vanish on dark blue. Lighten antennae and outlines at night (e001 pass 2).

## Measuring pacing (checks worth running before the judge)
- **Mask the caption band and the watermark before differencing.** Captions change every ~1.5 s and add
  roughly +0.5 to +1.0 of mean grey change on their own — enough to lift a frozen scene over a fixed
  threshold. e002 reported "no static stretches" while nine of twenty scenes were visually near-dead
  (judge pass 2). Mask y 1300–1500 and the watermark corner, then compare each scene's mean against
  **this episode's own 75th percentile**, flagging below ~0.45×.
- **Scan the encoded MP4 for frozen stretches**, don't eyeball the contact sheet. Sample every 0.5 s,
  downscale to greyscale and take the mean absolute difference between neighbours. e002's first render had
  a **10.5 s** dead stretch on its diagram card that the contact sheet did not make obvious.
- **Judge a scene against this episode's own baseline, not an absolute number.** A live e002 scene moves
  ~5–15 (mean abs grey change per 0.5 s); the diagram card moved ~0.9. The ratio is the signal.
- **But the measure under-reports camera motion on a flat background.** Zooming uniform parchment changes
  almost no pixels, so a card can read as frozen to the metric while visibly growing on screen (e002).
  On a card, confirm by eye across the span; on a painted scene, trust the number.
- **A diagram card needs a big push-in, not a polite one.** 1.0 → 1.17 over 11 s was invisible; 0.94 → 1.40
  with a slow pan reads clearly (e002).
- **Check for black frames too** (mean < 12 and std < 6). It catches both an uncovered timeline and an
  unwanted fade. **Frame 0 must not be black** — it is the thumbnail, so an episode opts out of the
  opening fade with `ctx["fade_in"] = 0`.
- **Assert the timeline has no holes before rendering.** Walk 0 → duration and check every moment has a
  live scene. e002 once lost a `tl.add()` during an edit and rendered **12 s of black** — the run still
  exited 0 and still reported −14 LUFS, so nothing downstream caught it.
- **Clear the stills folder before each run.** Stale frames get swept into the contact sheet and look like
  a timing bug (e002, cost a debugging cycle).

- **A "problem → need" pair must match the real cause** (e006 pass 1). "A flower lasts about a day… she needs a ride"
  was true sentence by sentence, but mites walk flower to flower on one cluster and ride when the cluster runs out.
  Check cause-and-effect pairs in the script against facts.md, not each sentence alone; if the line is approved, make
  the picture carry the real cause (e006: the whole cluster browns, no new buds).

## Lenses
- **A lens must never cover the action of the line it plays over** (e006 pass 1). A lens following Sprout's head hid
  the purple flower on "Sprout visits all kinds of flowers". For every line in a lens scene, name the subject and
  check it is outside the lens disk; fade or move the lens for that line.
- **A lens that follows a character must glide, never swap sides** (e006, own QA): a rule "above him, unless that
  overlaps, then below" made it jump between frames.
- **The same object keeps its colours inside and outside a lens** (e006 pass 1); if the lens shows a part that
  really is a different colour (the black bill tip), frame the lens so the familiar part is in it too.
- **A lens magnifies ink outlines too** (e006 pass 2). Drawing the world through a 6x-zoomed context turned a thin
  outline into a black band and the red bill read black. Inside a lens, draw characters AT the lens scale (s * Z)
  instead of scaling the context, then compare lens and main-view colours at the leader point.
- **A lens that tracks a moving subject must stay readable along its whole path** (e006 pass 3): checking the
  colour at one leader point missed a stretch where the lens magnified the bill's dark edge until it filled the glass.
  Scrub the full path; move the sample point off dark edges and shadows.
- **"Into an opening": paint the hole, then the thing going in, then the lip in front** (e006 pass 2: the flower's
  mouth was painted over the bill, so the bill stopped at the petals). `flower(part="body"|"lobes")` in e006.
- **Characters' heads stay out of the badge corner too, not just labels** **(repeat: e008 pass 1: a push-in onto Crumb put Mochi's eye on the badge; aim the push at the subject of the line and check the corner at its end key)** (e006 pass 1: a beak close-up put the
  badge on Sprout's crown). Check every close-up whose subject sits at x < 200, y < 480 (scene coords).

## Labels and tags (they outlive their qualifiers)
- **A label must not state what the episode's own `facts.md` forbids** **(repeat: e009 pass 1: three suns + "strong radiation" in orbit when facts.md says sunlight's UV killed most; a "dried: almost nothing harms her" card with a radiation icon). Fill facts.md's on-screen labels table at the look stage, one row per label with its fact row, so every label is checked before it is drawn.** e002's `facts.md` says in writing
  that "back on the gills" is safe but "he never left the gills" is not, because males are recorded in the
  mouth in copula — and the episode then shipped the label **"he never moves in"** (judge pass 2). Before
  writing a label, re-read the hedge section, not just the fact rows.
- **A label must not restate the authors' hypothesis as observation.** "Mango had been using her as a
  tongue" is the hypothesis; the evidence is the abrasion. The narration hedged and the label did not.
- **Two places in one frame need to be drawn as two places.** The owner wanted the brooding female and the
  male visible together; drawing both inside the gill chamber read as "they both live on the gills" and
  contradicted an earlier beat. An inset with its own label fixed it (e002).
- **On-screen counters are claims, and they must not tick through fast transport** (e003 pass 1). A "day 56 → 70"
  counter running while she rode the bloodstream implied a two-week float, and "day 70" at the heart sat outside
  Wikipedia's 75–120 days. Freeze counters when the action is quick, and show the hedged range ("about 3 months
  after the bite") on arrival.
- **A label parked near a face whose mouth moves reads as a speech bubble** (e007 passes 2 and 3: three labels in
  a row ended up on Clover's ear, the last one beside her chewing jaw: "she has no cyst" looked like the cow talking).
  A label that explains a lens goes beside the lens. Before parking any label, list the heads on screen for its
  whole window (the camera drifts under parked labels) and keep 150 px clear of them.
- **Size an idle loop for how long it runs** (e007 pass 3). A chew made big enough to read for 2 s of eating then ran
  ten more times as "chewing the cud" and became a flapping mouth. `clover`: big jaw travel only while grass shows.
- **Top labels collide with the watermark** (e003 pass 1: three labels within 2–8 px of the badge). Labels centred
  at x 480 that are wider than ~600 px reach the badge's x range (60–164). Keep top labels at rendered y ≥ 370, or
  centre wide ones at x 540.
- **If a line asks the viewer to count, the pose must let them** **(repeat: e009 pass 1: "eight short legs" over a side view showing four; the far-side legs now sit well back and a tone darker)**. "Fourteen hooked feet / seven pairs" over
  a head-on pose where only four legs a side cleared the silhouette (e002). Rear pereopods are the longest,
  so they should reach past the body even foreshortened.

## UI / UX
- **Captions never overlap, not even for one frame** **(repeat: e001 pass 1 + pass 2)**. Now an engine default:
  `scene.draw_captions` draws exactly one bubble at a time.
- **Captions break at natural phrase boundaries,** never ending a line on a/the/of/to. A one-word orphan
  ("mystery.") should not sit alone on screen (e001 pass 2). Now an engine default: `voice.chunk_captions` picks
  breaks by cost, preferring punctuation and avoiding weak endings and orphans. Where it still splits a phrase
  badly, put `|` in the script text to force a break there. The `|` is never spoken.
- **Centre captions in the safe zone, not the frame.** A line that fits the frame can still run under the app's
  right rail (e001 pass 3). Since e008 captions are centred at `CAP_X = 540` (owner: centre everything) with
  `CAP_MAX_W = 770` (bubble width incl. padding), so the widest bubble still ends at x 925, before the rail.
- **No caption shorter than ~0.9 s on screen.** A 0.4 s bubble reads as a flicker with the sound off (e001 pass 3).
  If you force a break with `|`, check the timing of the piece it creates.
- **Read the full caption list before the look frames.** Print it with `narrate(...)` and check every line.
- **Safe zones:** content in x 60–1020, y 200–1460, never under the app rail/top/bottom; compose on the centre
  line x 540 (owner, e008: "you tend to put stuff leaning to the top left… it's not necessary"); captions at y=1400.
- **End card:** arrows must not touch labels, and the card stays fully readable for at least 4 s (e001 pass 2)
  **(repeat: e003 pass 1, 2.5 s)**. When the card follows the last line, `DUR = end + ~4.9` and bring the plate
  in within 0.7 s of the card.
- **A camera must never show past its background** (e003, own QA). A `Cam` whose focus point is not its screen
  point at z ≈ 1 slid the meadow sideways and showed black strips. e003's `framed()` clamps the focus so the
  frame stays on the painted background; scan every 0.25 s for black edge columns before rendering.
- **Owner on sounds (e003):** the cartoon `buzz` (square wave) is not a mosquito. Use `sfx.whine` (wingbeat tone,
  fly-by). `purr` belongs to cats (Mochi); don't put it on a dog. Footsteps don't go on legless animals.

- **Slow drifts on a cached bitmap tick.** A very slow zoom or push (e.g. 0.94→1.12 over 5 s) on a cached background
  surface steps visibly at 30 fps ("moving in ticks", owner, E004). Either hold the camera still, or move fast enough
  that the step per frame is well over a pixel. Never drift a static card.

## Labels that claim something about the science (e010)
- **"Not tested yet" is an absolute claim** (e010 pass 1). The label said it about flamingos choosing red shrimp, but
  the idea had been tested with sandpipers, which strongly preferred the red ones. Search for the test itself,
  including with other animals, before printing it; a journalist's remark about one experiment is not the whole idea.
- **A falling dropping must not be one neat pale oval** (e010 pass 1): right after "she swallows an egg" it reads as a
  flamingo laying an egg. Draw a few uneven white and olive blobs.
- **One face at a time when a character changes stage** (e010 pass 1). Cross-fading the hatchling into the young worm
  stacked two faces (four eyes). Swap them in one frame at equal size, then let the new one grow.
- **Water effects go behind the animal that makes them** (e010 pass 1): white specks over the black beak read as dust.
- **A reworded tag is a new tag** (e010 pass 2, again "a fix is checked like new work"). "her real size" became "the
  shrimp, to scale" and its longer box slid under the app buttons. Run `engine.ep check <ep> --only timeline,layout`
  after the fixes and before the render, not after it.

## Simplified narration (e009)
- **Visuals must not amplify an approved simplification; they carry the honest version** (e009 pass 1). The approved
  line "only this tough when they're dried up" is true for heat, drying and vacuum, not for radiation or cold. The card
  first showed cold and radiation as dried-only tricks. When a line simplifies, write the limits into facts.md's hedges
  and pick on-screen examples that are true without the simplification.
- **A closed eye drawn as a soft U curve reads as happy or sleepy** (e009 pass 3). For pain or discomfort keep the eyes
  open (or squeezed into a ">"), add a short shiver, a lean away from the cause and a flush where it hits.
- **Food labels need the species' main diet, not an "omnivore" listing** (e009 pass 1: "algae: her breakfast" for a
  *Milnesium*, which mainly hunts rotifers and nematodes). Check what the animal is usually seen eating.

## Motion between the look frames (e011)
- **Look frames hide the arrivals** (e011 pass 1). 28 approved stills were fine; the faults were in between: heron feet
  falling like pillars, a face leaving the frame during a push-in, the catch sliding under the caption. After the look
  gate, render a 6-10 fps strip of every entrance, exit, push-in and swap before the first full render.
- **A big foot needs an air pose and a water pose** (e011 pass 1). Toes drawn "seen through water" were already
  see-through in the sky. Draw it solid above the water line and dim below, toes hanging in the air and spreading on
  contact, on a slanted swing with a tilt, never straight down.
- **When the camera pushes in, follow the face, not a fixed point** (e011 pass 1). Tie the focus to a helper such as
  `hazel.head_world(...)` when the head moves during the push; keep faces at x <= 920.
- **Things leave an animal where they really do, and never near the face** **(repeat: e007 Button; e011 pass 1: worms
  from the snail's feelers, a dropping from the tail tip)**. Check the exit point at full size; route small things over
  the body rather than past the face.
- **A comparison needs its other half named on screen** (e011 pass 1). "41% shorter" beside an untagged second frog
  left out "than what". Tag the other animal ("normal legs").
- **Let the caption finish before the camera leaves its subject** (e011 pass 1: "missing a leg." sat on six-legged Basil).
- **"happy = 0" was still a smile** (e011 pass 1). For a bad moment use a really flat or turned-down mouth
  (`basil`: happy < 0).
- **Anything held in a beak goes behind both halves of it**, across its middle; drawn on top it looks like it is riding.

## Five episodes in one night (e012, e013, e020, e021 and the dropped dog-paw one)
- **A thing thrown out of an animal starts at the body part's live position, in the direction of the push** (e012 pass 1).
  Truffle left from where the nose had been before the sneeze. Use `head_world(...)` at time t, not a fixed point.
- **One kind of glass, one magnification** (e012 pass 1 and 2). The same creature in two same-size lenses must be the same
  size, unless she has grown in between.
- **The face must not contradict the line** (e012). "She has no working mouth" over a smiling mouth. Switch the mouth off from
  that line to the end card.
- **Labels with an average must fit "a few" and "too many" in the narration** (e012). "about 18 each" beside "most cope well
  with a few" made the average animal sound sick.
- **A tiny animal never crosses a face** (e012 pass 2). A fly of 20 px over Maple's cheek reads as dirt. Keep its path in open sky.
- **Microbes have sizes too** (dropped dog-paw episode). A yeast cell is bigger than a rod-shaped bacterium. Check every neighbour in a crowd.
- **A mark given to everyone but the hero says something about the hero** (dropped dog-paw episode). Question marks over three suspects of four
  said that the fourth was guilty.
- **`back_out` is for small things** (dropped dog-paw episode pass 2). On a person sliding in over 1800 px the overshoot put his eyes under the label.
- **A character part shown more than 2x bigger than before is new art** (dropped dog-paw episode). Biscuit's normal paw fell apart in close-up.
- **A lying person is a rotated head on a pillow plus a bed**, chin towards the blanket (e021). Two animals side by side keep
  both faces whole, with a gap between the heads.
- **Test a limb rig at small values** (0.05-0.4), not only at 0 and 1 (e021: a hole in Mochi's flank while the leg lifted).
- **A real person's motive is a fact** (e021). "He wanted to know what it feels like" was our guess; his own letter says why.
- **Props need a hand, and the hand an arm that leaves the frame** (e021). Aim the arm's far end well outside the frame at
  the lowest hit point.
- **"They" after a line about the host means the host** (e021). "if they could live on people" first read as the cats.
- **An idea nobody has proved is drawn on paper, with arrows and question marks**, never as something happening (e020).
- **Which side of the animal you see matters for an x-ray** (e013). The rumen fills a cow's left side, so she faces the
  viewer's left.
- **A thing that grows or is dug starts at zero and never goes back** (e020, e013 pass 1). Olive's dip was already there before
  she dug it; Muffin's rumen shrank at a cut on the line "help the rumen grow". Carry the last value over the cut.
- **Young to grown-up is a one-frame swap under a squash and sparkles**, never a dissolve (two heads, two rumens), and the
  grown animal keeps a mark of her own plus a tag ("Muffin, all grown up"), so she is not taken for her mother (e013).
- **Feeding needs the mouth ON the food** (e013 the udder, e020 the dung). Work the pose back from the lips, then check it full size.
- **A moth near a mouth is being eaten** (e020). Walk it over the forehead instead.
- **"The most found" is a record claim** (e020), like "the only" and "no study": write "some carry more than 120".
- **The ending gets no unrelated label** (e020). If a small fact must go there, pin a tag to the thing itself.

## Ten episodes by parallel agents (e014-e016, e019, e029-e034)
The full notes are in each episode's `lessons_new.md`; these are the ones worth checking every time.

### The story in the pictures
- **Draw the link, not only the two ends** (e016). "A is the reason for B" needs the moment where A does it: wet shiny fur, and
  a mosquito that meets it and turns away.
- **Draw the problem and leave it open** (e019). If the gap is already being filled while the line only names the need, the
  repair later means nothing.
- **The pictures keep the episode's own rule in every scene** (e029). If packed bacteria light up, no scene shows a dark crowd.
- **One colour, one meaning** (e019, e032, e034). Gold meant "mended", green meant "has algae": use them for nothing else. Two
  colours with two causes fade one after the other, each with its own reason.
- **When the line gives a share, the picture shows that share** (e034). "Nearly 75%" was first drawn as all. "Helps" is drawn
  as helps: some germs still get in (e033). "Fewer hatch" needs emptied eggs that can be counted (e032).
- **"It hides her" is drawn from the side of whoever is being hidden from** (e029).
- **A verb needs contact** (e015). Licking touches the leaf, chewing makes it shorter, rubbing puts some of it before the cheek.
- **"Round with fat" must be true when the word is spoken** (e019): start plump, finish on the word. "She doesn't slow down" must
  be measured, not eased: a smooth path slowed her by 20% on those words (e014).
- **The main character gets the turn and an ending herself** (e032, e034): her own colour coming back, one last wordless shot.
- **A thing compared in size shares the frame with its measure, at that word** (e030 the coin, e034 the rice), and the widest
  part is the part that is measured.
- **An animal that stands for "does not react" never comes back as one that does** (e015). Every unnamed one gets its own coat.
- **A circle into "inside the body" names that animal as the host** (e031). The lens background also says where you are: pink
  flesh only inside a body.

### Labels
- **A time label and its picture change on the same frame** (e030, e034). "Six months later" over a still-white reef says the opposite.
- **A label must carry the limits of its source** (e015, e014, e029): the drug, the other plant, the condition, what was filmed.
- **Odds are not chances** (e031). Draw the raw shares and say "more likely".
- **"Safe" needs a source for safe from what** (e034).
- **A label adds something, it does not repeat or contradict the caption** (e014 "slowed down" beside "doesn't slow down", e031).
- **A pointer tag on a zooming drawing is placed as centre + offset x scale** (e029), or it slides off its layer.
- **A caption can outlive its scene** (e030): check what the last words say over the next picture.
- **`scene.label` measures text at 4x size and draws it at 1x**, so the pill comes out up to 20 px too wide at sizes 40, 42, 48
  and 54 (e029, e031). Sizes 36, 39, 45, 46, 50-52 and 60 are fine. Engine bug, not fixed yet.

### Moving animals
- **Check every move at 30 frames a second, not only its end poses** (e019, e015, e016, e033): rolling up, rolling over, head
  turns, an arm changing place, a landing. Slower strips hide the jump.
- **Never swap drawings in the middle of one movement** (e019). Run one path through the poses. For a landing, bring the legs
  down early, fold the wings over 5-6 frames, match head height and tilt, then swap in a single frame (e033).
- **A leg or arm that swings past its own root flips its joint** (e015, e016). Give it depth, or move it round the shoulder by
  angle and distance. Blend angles the short way round.
- **A rolling body is not a tube** (e015): separate distances to back, sides and belly, a waist, a twist.
- **A long body that winds up is anchored at the end that keeps still** (e016).
- **Stripes on a bent leg move as whole rings with their joint** (e014); colour that darkens down a leg is a round fade at the joint.
- **Look at the space between the legs** (e019): a far leg in the colour of the wall leaves a box.
- **Short fur**: smooth shading, fine low-contrast hairs, about one tuft in five breaking a single outline (e016). A coat patch
  ends in hairs, not a line (e015). A head with its own outline looks stuck on (e031).
- **A wolf is not a grey dog** (e031): elbow half way up, narrow chest, long muzzle with almost no step, small slanted eyes, tail down.
- **A long beak or snout counts in the animal's width** (e019, e033): centre body plus beak, and keep it clear of the app buttons.
- **A smaller copy behind a big animal reads as its baby** (e014).

### Faces, mouths, food
- **Nothing crosses the face**: crumbs start on the mouth's side (e029), leaves stay off eyes and muzzle (e015), things leaving a
  mouth go round it (e034), the wall of an egg stays clear in the middle (e032), the lens handle points down-left, so the lens
  goes to the right of a face (e031).
- **Keep a feeding hand a hand's width from the lips** (e016), or it hides what the line is about.
- **An open round mouth reads as alarm** (e034). For eating use short pulses, then a closed smile.

### Backgrounds and cameras
- **A picture shown smaller than the frame shows its edges** (e034). Keep scene zooms at 1 or more, and step through every zoom
  at 0.1 s: a few black frames between two sizes never show in the look set.
- **In a deep zoom the finer picture fades in only once it covers the whole frame** (e030, e032).
- **Choose the background against the star's colour** (e032 green eggs in green water, e033 orange bird on tan wood, e016 dark
  animal in a dark hand).
- **Things that float follow the water line** (e030). A giant thing stands on the floor line and the camera zooms round that
  contact point (e033).
- **Water from below** (e029): waves at golden-angle steps plus a fine net of bright creases, computed at a quarter of the size;
  dark out-of-focus grass in front tells the viewer where they are.
- **Never reseed a random picture by time** (e030): it flickers. One start time and one landing place per piece.
- **`back_out(0)` is not exactly 0** (e030). Test `> 0.01`, or shadows appear before their things.
- **`elif t < X` also holds for every moment before the start** (e015). After a fix look at the whole shot again.
- **Blur see-through pictures in floats, not in 8 bits** (e032): pale outlines round every soft blob.
- **Run the layout check after the last fix and before the render starts** (e014, **repeat** of e010).
- **The "still scene" check compares with the episode's own average** (e029, e030): one fast zoom or much moving water gets calm
  scenes flagged. Confirm by eye on a strip.

### From e035 (owl and blind snake)
- **Before saying "just one study", search for newer studies, also on related species** (a second owl-and-snake study had come
  out a year earlier). An old radio page is no proof that nobody looked again.
- **A mark drawn on top of a character takes the same squash as the body**, or it floats off in the crouch.
- **An owl grabs with her feet, and prey held in the feet is drawn in front of the tail and under the toes** (`chestnut.fly(grip=)`).
  Pull a long animal out along its own tunnel; never blend it straight through the soil.
- **Swap a flying pose for a perched one on a cut, or open the wings over 5-6 frames** (`spread`). Repeat of e019, e033.
- **A light from above on a bending body**: let the light and dark stripes thin out where it turns, never flip sides in one step.
- **Young ants are legless grubs, termites have no narrow waist.**

### From e036 (ants, elephants and lions; pass 1)
- **"X sees Y" is drawn from X's side** (**repeat** of e029 "it hides her"): on the verb the one who sees faces the other, lifts
  the head and pricks the ears, and the sight line starts at THEIR eye. Animals walking away read as "she sees them".
- **Every link of a cause-and-effect chain gets its own picture** (**repeat**, visual payoff ×11): a "swarm" is 15+ bodies, each
  50+ px on a phone (push in or use a lens), and the bite lands with a reaction (the trunk jerks back).
- **"Kill" needs contact and a result that stays**: attackers gang onto the victim, who ends on her back, legs up, and stays on
  screen. No blood. "Eat their young" = the brood pile visibly shrinks. A fade-out reads as "they left".
- **Frame 0 carries a headline pill that is not the spoken hook** (**repeat** of e001): near y 300-350, clear of the watermark
  badge (y 202-306); the main animal whole and centred.
- **Measure text at the size it is drawn** (**repeat** of the `scene.label` 4x bug): `text.width` measured at 4x and divided,
  so captions lost the space after a word ("buffaloismade"). Fixed in the engine: `text.width` now measures at the draw size.
- **Circle the place the source names** (**repeat**, viewers check Wikipedia): the ring sat on Madagascar, the sources say
  Mauritius. Check map points and coastlines (the Horn of Africa) against real coordinates; Ol Pejeta is about 0° N, 37° E.
- **A comparison label needs its other half** (**repeat** of e011): "5-7x more trees broken" + "than where guards survive".
- **A scene ends after its caption** (**repeat**): start the next place's shot at `next_line.start - 0.05`.
- **Show the whole size-comparison object** (**repeat** of e034): scale the lens contents so the rice grain fits whole.
- **Fade a lens as one group** (rim and contents together), or a dark disc flashes for a few frames.
- **"It fights back" needs an action and a reaction**: a horn toss and a step, a flinch from the lion; a whoosh, not a boing.
- (pass 2) **A "distant" animal stands near the horizon, small, far from any face** (**repeat** of e012): feet on the horizon
  line, ~100 px, open grass and a trunk between it and the hero. At the hero's ground line it reads as a toy she sniffs.
- (pass 2) **A pinned pose ignores a reaction pose**: `elephant` `branch` pins the trunk tip, so `flinch` did nothing. Move the
  pinned target itself (20-30 px, ease out) and frame the eye so the squint is seen.
- (pass 2) **Two animals at two depths, never stacked**: the back one smaller and clearly higher, head above the front one's
  back line and to one side; a chin on another's head reads as a two-headed animal. Pans that reveal them last ≥ 0.6 s.
- (pass 2) **Cut every scene at `next_line.start - 0.05`** unless the caption belongs with the next picture (**repeat**).
- (pass 2) **Map routes end on a coast**: smoothed curves cut corners over land; keep every control point at sea.
- (pass 3) **A moved route must not end under a label** (**repeat** of "a label covers what it should show"): after moving map
  routes, check every end dot is visible; the Kenya bubble swallowed the Asia ship.

## e037 (chimp and leaves)
- **A faster trip needs a shorter road that ends**: two equal gut tubes with the load stopped at 6 of 24 hours read as "stuck". End
  each tube at its own hour and let the load drop out of the open end.
- **A push-in must not cut the neighbours' heads** (**repeat** of heads in the badge corner): when several faces share a table, cut
  to one of them alone instead of zooming in on the group.
- **"Them" means all of them** (**repeat**, visual payoff): if two are stuck, the tool pulls two, and both come off on the word.
- **Something drops while she walks on**: a walk pose frozen for a second reads as a statue; keep the step cycle running.
- **Loose bodies of one colour leave one at a time**, up and over, never across each other or the hero.
- **Chewing = lips closed, jaw grinding, a full cheek**; a mouth that opens and shuts empty looks like talking.
- **A lens thread over dark fur is cream, and it starts at the thing shown** (the leaf in her hand, not her chin).
- (pass 2) **An arm folded back over its own shoulder must not fade with it**: `_limb` fades the root into the body, so a hand on the
  belly lost its wrist and looked cut off. Use `solid=` for a forearm that lies across the trunk, and look at every new pose at full size.
- (pass 2) **Watchers look at the one they copy**: turn or tilt each head to that one animal and ring it; facing "roughly that way" says someone else.

## e038 (penguin's packed lunch)
- **Look for a photo of the action, not only of the animal**: the real egg hand-over photo showed the neck folded and the beak straight down.
  An even bend from hip to head reads as a rubber hoop: lower back upright, neck drawn in, body tipped a little (`bagel.reach`, `tuck`).
- **Food in a mouth is clipped to the gap between the jaws** and drawn before them, or it sticks to the cheek; it enters on the verb, then a swallow.
- **A flap that opens shares one outline with the body**: stroke its edge BEFORE the body is filled. Fading one line into another leaves
  doubled, smudged or missing edges. Look at it at 0, 0.25, 0.5, 0.75 and 1, full size.
- **Feet that fill the frame are new art** (**repeat** of "bigger than 2x"): rounded toes, a web, dark claws growing out of the toes.
- **Waves pass behind animals on the shore**: paint beach, surf, then the birds on their own clear layer.
- **No trees where none grow**: jagged snow lines on far mountains read as pine trees (the sub-Antarctic islands have none).
- **A broken shell has weight**: pieces fly, land and stay in the next shot; nothing fades out in mid-air.
- (pass 2) **Whoever moves a thing touches it from the first frame**: the beak hooks the far side of the egg and stays there.
- (pass 3) **He gets under the egg, it does not climb onto him**: beak rolls it, it lies still, the feet shuffle in.
- (pass 3) **"Many more died" is not "all died"**: keep some of the crowd alive in the picture.
