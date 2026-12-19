# Judge report: e021 Ziggy & Mustard, "Why zebras have stripes" (pass 1)

There are no earlier reports for this episode, so nothing is carried over.

## Verdict
This is a strong episode. The story is clear (problem, evidence, "but", test, result), the hedging is honest, and the zebra and horse drawings are among the best in the series. The narration matches the main paper, which I read as full text. Publish **after three small picture/label fixes**; none needs a re-voice. One label gives the wrong number for what was filmed. One shot shows what looks like a foal with black stripes, after the episode taught that foals are brown. The key shot ("she doesn't slow down") shows the fly slowing down.

## Scorecard (1-10)
| Facts | Science visuals | Story clarity | Visual polish | UI/UX | Pacing & audio | Overall |
|---|---|---|---|---|---|---|
| 8.5 | 7.5 | 9 | 8.5 | 8.5 | 7.5 (measurements only) | **8.3** |

## Must fix
1. **[30.9-33.4 s, `s_farm`] The label "3 zebras and 9 horses" appears on the word "filmed", over a camera.**
   - In Caro 2019, 3 zebras and **nine** horses were the *direct observations*: a person stood 1-2 m away and counted by eye (Study 1).
   - The *videos* (Study 3) covered three zebras and **seven** horses.
   - The next card's 28 and 10 in 100 also come from the by-eye count, not the film.
   - Fix: change the label to "3 zebras and 7 horses". Or use a neutral "a horse farm in Somerset" and put "counted by eye: 3 zebras, 9 horses" on the ten-flies card.
   - Also correct facts.md rows 1 and 4. Row 1 says the flies "were filmed" at 3 zebras and 9 horses.

2. **[54.7-60.5 s, `s_africa`; `key_057.28.png`] The second zebra reads as a foal with black stripes.**
   - It is drawn at 0.55 against 0.82, a ratio of 0.67. That is almost exactly Ziggy's ratio to his mother (0.65).
   - It walks with its nose on the big zebra's rump while the narrator says "animals like Ziggy". This contradicts "his stripes are still brown / they darken as he grows".
   - The code comment says two grown zebras are intended, but viewers will see mother and baby.
   - Its muzzle also touches the leader's rump, and the leader's tail swings across its face, for the whole shot.
   - Fix, either: draw the rear animal with `ziggy.draw` (brown, an unnamed foal), or keep an adult that is clearly farther back, higher on the plain, with a visible gap.

3. **[20.0-23.2 s, `s_slow`] The picture contradicts "she doesn't slow down".**
   - I measured the background scroll in the MP4. It peaks at about 280 px/s at 20.7-21.2 s, then drops to 240 at 21.7 s and 220 from 22.2 s to the hit. That is about 20% slower, starting during the words "doesn't slow down".
   - Her feet also sink gently into the fur from about 22.8 s, roughly 0.3-0.4 s before the bump marks. It reads as a soft touchdown followed by a hop.
   - Fix: re-time the `z_fly` keys so speed is constant or slightly rising up to HIT. Keep her feet clear of the fur until the hit frame, and let the streaks lengthen.

## Should fix
1. **[13.2-15.0 s, `s_mustard`] "she needs blood to make her eggs" shows neither blood nor eggs. Repeat of "every narrated beat needs a visual payoff".**
   - She pokes her mouth at a fence rail, and the `pop` on "eggs" has nothing to belong to.
   - Fix: on "eggs", pop in a small lens or paper bubble with a cluster of eggs under a leaf.

2. **[0-4.4 s, `s_hook`] The failed landings barely read on a phone. Repeat of "tiny key actions need a close-up".**
   - The fly is a speck of about 12 px. At both touches (about 0.75 s and 3.5 s) its ring disappears into the spiky brown back hair. The `boing` sounds over almost nothing.
   - Fix: add the cream bump marks at both contact points, make the rebound bigger, and darken or thicken the trail against the hedge. A stronger jolt in the lens would also help.

3. **[66.3-69.4 s, `s_how`] The label "one idea: they dazzle her up close" is defensible but dated.**
   - Tombak 2022 lists "dazzle"-related effects as one idea. But the filming team's later papers reject the main version: How 2020 refutes the aperture effect, and Caro 2023 says it "can dismiss disruption of optic flow".
   - Their current working hypothesis is that thin, high-contrast stripes break up the large dark patches that attract flies.
   - Fix: "one idea: no big dark shape to aim at". This also suits the plain and striped coats just shown.

4. **[37.5-39.3 s, `s_ten`] One fly covers the zebra's ear and forehead for almost 2 s. Repeat of "a tiny animal never crosses a face".**
   - The lower row of flies sits too close to the head.
   - Fix: lift both rows 35-40 px, or move the fourth fly in the lower row to the right.

5. **[`out/post.md`] "Just as many flies came close to the zebras" is stronger than the paper.**
   - Circling rates were 1.11 per minute (zebras) and 2.25 per minute (horses): not significantly different, but the average was half, with only three zebras.
   - Fix: "Flies came close to the zebras too, but far fewer landed."

## Nice to have
1. **[28.0-29.5 s]** She touches down at about 28.5 s, but the `pop` is on "easily" plus 0.1 s, about 0.4-0.5 s late. Anchor it to "lands" with +0.2.
2. **[36.4-37.0 s]** "28 in 100" overlaps the horse's chest by about 30 px. Start it 40 px further right. "28 in 100 landed" would also stand alone with the sound off.
3. **[46.2-46.9 s and the white-cloth close-up]** The "white" coat is beige-grey on a cream sky. Lighten it one or two steps.
4. **[53.0-54.7 s]** "on their bare heads: no difference" is the hardest label in the episode and gets 1.8 s while "on the stripes." is still up. "bare heads: just as many flies" is quicker to understand.
5. **[61-66 s, `safezone_16_063.20.png`]** The "cooling" circle runs about 40 px under the app buttons. Shift the side circles inward by about 40 px.
6. **[36.9-37.3 s]** The zebra fades in with its legs passing behind the caption bubble. Start its fade once the pull-back has nearly finished.
7. **facts.md row 2:** the San Diego Zoo page supports brown and white foals but not the darkening. Wikipedia's "Plains zebra" does, so cite that. The zoo page also gives predator protection as the reason for stripes. Expect comments about it; Caro 2014 and 2023 are the answer.

## Automatic checks
- There are 0 errors. I looked at each "still scene" warning: `s_ten`, `s_differ` and `s_best` are cards with clear movement and are fine. `s_hook` is the only one I agree with (Should fix 2).
- The 1.8 s labels are acceptable except the bare-heads one.
- The 1.9 s pause after `result` is used well by the bare-head shot.
- "There's always the tail" is fine: it reads as "always there to use", and the paper supports heavy tail flicking.
- **Pace: 185 words per minute while talking, against the series target of 140-150.** On paper this is the largest departure from the rules. Short lines and pauses soften it, but someone should listen before publishing.

## What works (keep doing this)
- The "But horses and zebras differ in more than stripes" turn, then dressing the horses. It teaches why a control matters in two lines.
- The three coats changing exactly on their words, and the white / black / striped close-ups with the same framing.
- The stripe anatomy: rings on the legs, rump fan, shoulder arch, upright mane, and brown foal beside black mother in one frame.
- Mustard looks like the real species: green eyes with one wine-red band, stout body, one pair of wings, true size in the wide shots.
- The tail ending: the fly sits within the tail's reach, the swat lands on "tail", and the last shot matches the first, so it loops well.
- "best explanation so far" and "still a mystery" are hedged correctly. Nothing is shown as filmed in Africa.

## Fact-check table
| Claim | Verdict | Source |
|---|---|---|
| A zebra is very hard for a hungry fly to land on | OK for the horseflies tested | [Caro 2019](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0210831) |
| Foal stripes are brown and darken | OK | [Plains zebra, Wikipedia](https://en.wikipedia.org/wiki/Plains_zebra); brown and white only: [San Diego Zoo](https://animals.sandiegozoo.org/animals/zebra) |
| Horsefly needs blood for eggs; only females bite | OK | Caro 2019; [Tabanus bromius, Wikipedia](https://en.wikipedia.org/wiki/Tabanus_bromius) |
| Stripes don't hide him; she flies in | OK (circling rate not significantly different) | Caro 2019 |
| No slowing in the last half second; bumps; slows at horses | Narration OK, **picture wrong** (Must fix 3) | Caro 2019 |
| Filmed on a farm in Britain | OK (Dundry, North Somerset) | Caro 2019 |
| Label "3 zebras and 9 horses" on "filmed" | **Wrong pairing**: videos were 3 and 7 | Caro 2019, Studies 1 and 3 |
| About 3 in 10 against 1 in 10; 28 and 10 in 100 | OK (27.9% and 9.9%), counted by eye | Caro 2019 |
| Seven horses; black, white, striped coats; far fewer on stripes; heads no different | OK (p = 0.427 for heads) | Caro 2019 |
| African biting flies carry diseases that can kill zebras; one is a kind of sleeping sickness | OK (trypanosomiasis named) | Caro 2019 |
| Best explanation so far | OK | [2025 review, abstract](https://pmc.ncbi.nlm.nih.gov/articles/PMC12586280); [Tombak 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC9633588) |
| How it works is still a mystery | OK ("still poorly understood") | [Caro 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10088525); [How 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7482270) |
| "one idea: they dazzle her" | Defensible, dated | Tombak 2022 against Caro 2023 |
| Tail | OK (111.72 against 43.20 flicks a minute) | Caro 2019 |

## What I could not verify
- **Sound:** I cannot hear audio. Voice quality, the pronunciation of "Ziggy" and "Mustard", whether 185 wpm feels rushed, and how the effects sit under the voice are unchecked. Measured: -14.0 LUFS, true peak -2.4 dBFS, no silences.
- **Black against white coats:** I did not check the separate landing numbers. The paper compares stripes with "uniform coats" together, so "plenty on the plain ones" is supported as a group.
- **2025 review:** I saw only a search summary of its abstract, not the full paper. I did not open Caro 2014 or the UC Davis press release this pass.
- **Motion:** judged from frame strips at 4-10 frames per second plus the scroll measurement, not live playback.

I changed nothing in the project. My working frames are in `C:\Users\yarde\AppData\Local\Temp\claude\s\367332298066\scratchpad\f`.
