# E023 Caramel and Churro: judge pass 1

I watched the encoded MP4 as frames: all 14 sheets, key and safe-zone frames, and extra 4–15 fps strips of every action. I did not render or change anything in the project. No earlier judge report exists for this episode. I cannot hear audio.

## Verdict
**Not publishable yet; close after one fix pass.** The story is strong and the script is sound: an egg that only the horse's own tongue can open. I found no false sentence in the narration. Three picture problems land on key moments:
- Four dark flashes in about 1.4 s on "After a week or so".
- Churro shrinks from about 350 px to a speck on the line that says she grows.
- The egg's lid opens behind the tongue, so the event the story is built on is never seen.

All three can be fixed in `episode.py` without re-voicing.

## Scorecard (1–10)
| Facts | Science visuals | Story clarity | Visual polish | UI/UX | Pacing & audio | **Overall** |
|---|---|---|---|---|---|---|
| 9 | 7 | 8 | 6.5 | 8 | 7 | **7.3** |

## Must fix (blocks publishing)

1. **[19.8–21.2 s, `s_egg`, the `TAU * 2.6` tint] Four day/night dips in about 1.4 s read as a strobe.**
   - At 10 fps the frame goes dark at about 19.9, 20.2, 20.6 and 21.0 s. The 0.5 s contact sheet hides this: it looks like one calm dusk.
   - **Repeat** of "time-passing effects must read as intentional" (e009 pass 1: three dips in 2 s).
   - Fix: one slow night across the whole line, with a moon crossing and a blue multiply. Or no tint, with Churro visibly filling the egg. If one night feels short for a week, add the label "about 10 days".

2. **[44.2–48.9 s vs 50.7–53.5 s, `s_grip` then `s_grow`] Churro grows backwards.**
   - She hangs on the wall about 350 px long. After two seconds of snow, in the same setting at nearly the same zoom, she is a speck of about 15 px in a ring. Then she grows to about 430 px.
   - Cause: grip draws her at scale 1.72, and grow starts at 0.09.
   - **Repeat** of "a thing that grows never goes back" (e015, e016).
   - Fix: make `s_grow` start at the size and colour she had at 48.9 s, and show the speck as a comparison, such as a small dot beside her tagged "when she hatched".
   - Alternative: draw her tiny in `s_grip` and show the hooks through a lens, then grow from there.

3. **[31.9–33.5 s, `s_open`, `key_031.95.png`] "One lick opens the egg" hides the opening.**
   - The tongue covers the lid from "lick" until Churro is already riding on it. The `snap` plays on a lid nobody can see, and the open lid first appears at about 33.75 s.
   - She also seems to pass through the side of the egg, not out of the top.
   - **Repeat** of "every narrated beat needs a visual payoff".
   - Fix: bring the tongue in lower, so it rubs the lower two thirds and the lid stays in clear view. Flip the lid on "opens", let her head come out of the hole, then let her step onto the tongue on "carries".
   - The empty egg then sits alone for about 1.2 s (34.3–35.5 s). That gives you the time.

## Should fix (clearly better)

4. **[11.5–14.5 s, `s_glue`, `key_012.63.png`] Laid eggs are drawn on top of the fly.**
   - The hairs pass behind her, but their eggs are painted after her. One pale egg sits on her back, then on her wing, then on her belly.
   - Fix: draw finished eggs with their hairs, behind her. Keep only the egg being laid in front.

5. **[74.0–77.5 s, `s_missed`] The last lick misses the dot.**
   - The tongue comes out on "itch" but stops about 100 px above the glinting egg, and stays there until the cut. The loop does not close.
   - Fix: aim the tongue tip at the missed egg, or pick a missed egg higher on the leg. Cut just before it touches.

6. **[36.3–40.9 s, `s_mouth` lens] "Burrows" does not burrow, and the throat still has a tooth in it.**
   - The tunnel is already finished and she wiggles in place. The tongue strands slide sideways although she points up.
   - Fix: make the strands stream downward past her, and let the tunnel's end advance with her head.
   - On "swallows", the half-faded tooth and tunnel stay visible through the red wash. The lens is then empty for about 0.9 s (39.95–40.86 s).
   - Fix: take the tooth and tunnel out completely, and close the lens when she is gone.

7. **[42.0–44.2 s and all stomach shots] She hangs in the wrong place for her species.**
   - `facts.md` row 9 says "drawn just above the ridge", and the MSD manual puts them around the ridge. The x-ray dots are at the very top of the dome, and the close-ups hang everyone from the ceiling, far above the ridge.
   - The narration stays true ("first part").
   - Fix: move the x-ray dots down to just above the pale/red line. In the close-up, either lower the holding line towards the ridge or correct row 9.

8. **[51.4–53.9 s, `s_grow`] The label is early, and the bean is inside the horse.**
   - "up to 2 cm long" fades in on the word "speck", while she is small. Start it on "size". If you need 2 s, let it run on into the pause.
   - The bean floats in the stomach and covers the larva on the right. It looks like something Caramel swallowed.
   - **Repeat** of "a size comparison goes on a card, never inside a magnified setting" (e005).
   - Fix: put the bean in a cream disc or on a small card, and remove that neighbour.

9. **[56.0–59.0 s, `s_many`] The picture fights the line.**
   - Red sores and empty attachment marks are there before the larvae pop in. For four frames they sit under the caption "Most horses show no sign of it,".
   - About 25 larvae then smile through "can hurt the stomach". The face must not contradict the line (e012).
   - Fix: cut on "though", let each sore appear with or after its larva, and use neutral mouths.
   - At 59.0 s the stomach is back to a few larvae with no explanation. A tag such as "another horse" would stop it reading as Caramel getting ill and then well.

10. **[63.5–67.0 s, `s_soil`] The busiest 3.5 s of the video has several visible glitches.**
    - 64.1 s: turning round, she is wider than the burrow and overlaps solid soil.
    - 64.6–65.2 s: the dark case is smaller than she is, so pink ends stick out of it.
    - 65.5 s: the tiny fly appears on the front of a solid dropping.
    - 65.5–65.9 s: she roughly doubles in size.
    - 65.9–66.1 s: the pile slides apart, then snaps back together.
    - Fix: widen the chamber before she turns. Swap larva to case in one frame at equal size. Bring the fly up through the gap behind the front dropping, at a constant size. Leave the pile parted.
    - For time, start the burrowing in the pause before this line (62.9–63.5 s).
    - A label "3 to 5 weeks later" (MSD) would add a fact nobody says.

11. **[30.1–30.5 s, `s_lick`, `egg_keep` 0.55] Licked eggs shrink to about half size in a frame or two.**
    - This includes ones the tongue has not touched, so it looks like a scale glitch, not empty shells.
    - Fix: keep the size. Make licked eggs pale and see-through with the lid off, only after the tongue passes.

12. **[8.2–10.7 s and 67.0–69.2 s, both fly lenses] The pointer does not reach the leg.**
    - On "picked out his front legs" the ring is in empty air left of the legs (`key_009.19.png`).
    - On "leg" at 68.15 s it is against his neck and jaw (`key_068.15.png`), where a tiny fly reads as dirt (e012).
    - Fix: land the ring on the front leg by the word "legs"/"leg", on a path that stays clear of the head.
    - In the second lens the male's head is hidden behind her wings, so he reads as extra wings. Put him in front or above. Drop "first she finds a mate" once he leaves, because it still shows while she is at the leg.

13. **[0.0–1.3 s, frame 0] The hook label is flat and crowds the badge.**
    - "Yellow dots on a horse's leg" repeats the caption that follows. It sits 24 px from the badge on the same row, so the two read as one button.
    - I agree with the automatic echo warning here.
    - Suggestion: "These dots are alive". It is true, short and a much stronger thumbnail. Put it in the caption slot (y about 1400, free until 1.05 s) or at y ≥ 370.
    - The cover has the same flat title.

14. **[40.86–41.3 s, `s_xray`] A whip zoom right after a cut.**
    - Head close-up, cut to wide, then 1.45x to 2.5x in about 0.4 s, with his head flying through the badge corner. All of that happens under "The first part", a 0.76 s caption.
    - Fix: start at about 2.0x on the belly and push in gently.

## Nice to have
- **Hook, 0–5 s:** he is already licking at frame 0. Keep the tongue in until "waiting… licked", so the 30 s lick still feels new. That would also help the low motion score of 0.36x.
- **`key_070.19.png`:** the hand has three fingers on the handle plus a separate mitten of fingers below it. Redraw it as one grip.
- **`key_071.63.png`:** the vet faces us while giving the paste, and his forearm is a hard box over the upper arm. Turn his head towards Caramel and join the sleeve.
- **`key_068.15.png`:** the dashed green tuft on Caramel's chin looks like a drawing error. Put real grass blades in his lips.
- **20.9–21.3 s:** Churro's side is cut flat by the egg wall when she bends.
- **61.5–63.4 s:** the badge sits on the outline of his back for most of the shot.
- **Cover:** the second title line ends at y about 1675, near the edge of TikTok's grid crop. Move the title up about 60 px.
- **`facts.md`, row 6:** Dove's eggs opened at room temperature with moisture and rubbing, so that source does not support "warmth". The line is still fine. Credit warmth to ADW (heat from the tongue) and WCVM (warm breath).
- **`facts.md`, lid direction:** I also found no source for which end faces the hair's tip. Keep it unlabelled.

## Automatic checks
No ERRORs are open.
- **"only this part makes acid" echo:** I disagree. It gives the other half of the fact and points at it. Keep it.
- **"Every" in the hook:** fine, because it says "on this leg".
- **Hook stillness and label echo:** agreed, see 13 and the first nice-to-have.
- **Four captions under 0.9 s:** real but mild (0.73–0.89 s). Joining them would likely exceed the bubble width.
- **196 words a minute:** it feels rushed only at 40.8–48.7 s and 63.5–68.3 s. Fixes 10 and 14 help without a new voice take.
- **Loudness −14.0 LUFS, true peak −2.1 dB, no silences:** good.

## Compared with e012 (Maple and Truffle)
**The core is new.** Glued eggs, the shut egg, the lick, the acid-free stomach, the scraping and the vet have no match in e012. No joke is repeated. The larvae and flies look clearly different.

**Roughly a quarter of the running time echoes it:**

| e023 | e012 | How close |
|---|---|---|
| Soil cut, burrow with oval chamber, dark case, fly climbs out on top (63.5–67 s) | 58–67 s | Nearly the same shot |
| Host side-on in snow (48.9–50.7, 53.9–56.0 s) | 36.5–39 s | Same shot |
| Head cutaway with a larva in a lens (35.5–40.9 s) | 30–36 s | Same device, different organ |
| Fly in a lens beside the host (8–10.7 s) | 11–16.5 s | Same device |
| "first she finds a mate", then a horse | "find a mate, and then a reindeer" | Same beat |
| End card | 79.5–84 s | Same layout, fine as series style |

**Line shapes that repeat:**
- "This is Caramel. He's a horse, and a fly has picked out his front legs." / "This is Maple. She's a reindeer, and that summer, a fly was after her."
- "This is Churro. She's a horse bot fly, and she's still inside her egg." / "This is Truffle. She's a bot fly, and she's about a millimetre long."
- "Most horses show no sign of it, though large numbers can hurt…" / "Most reindeer cope well with a few. Too many can make them weak."

`idea.md` promises "no digging scene, no winter-landscape beat", and both are in the video. This does not block publishing. Since the soil scene needs work anyway, frame it differently: stay above ground on the pile, show the case in a lens, and let the fly push out between the droppings.

## What works (keep doing this)
- The cause and effect is very clear: egg, shut, three needs, itch, lick. The three wordless pictures at 25–27 s work with the sound off.
- The fourth-wall-free ending ("Any dot they miss just waits for an itch") is a calm, strong loop.
- Anatomy is good: the pale upper and red lower stomach, seen from the correct left side; the gap between front and back teeth; spines pointing backwards; the fly's long curled tail end; droppings leaving from under the tail.
- Caramel is appealing and stays on-model in every scene.
- The fly has no smile, and the script stays silent where sources disagree (how long she lives, whether she eats).
- `post.md` is accurate, its titles are statements people would search for, and it gives no dosing advice.

## Fact-check table
| Claim (as narrated/shown) | Verdict | Source |
|---|---|---|
| The fly picks the front legs | Correct | WCVM https://wcvm.usask.ca/learnaboutparasites/parasites/gasterophilus.php · ADW https://animaldiversity.org/accounts/Gasterophilus_intestinalis/ |
| Each egg glued near the tip of a hair | Correct; one hair can carry several eggs | WCVM; K-State https://www.k-state.edu/news/kansasbugs/articles/2022/09/fall-brings-horse-bot-flies.html |
| One fly can lay hundreds | Correct (150–1,000) | K-State |
| Ready after a week or so | Correct (about 7–11 days) | WCVM, K-State; Dove 1918 https://archive.org/details/somebiologicalco00dove |
| Needs warmth, moisture and a good rub | Correct as the usual case; warmth is not in Dove | Dove (moisture, friction); ADW (saliva, tongue heat); WCVM (warm breath) |
| One lick opens the egg and carries her in | Correct; licking starts the hatching | MSD https://www.msdvetmanual.com/digestive-system/gastrointestinal-parasites-of-horses/gastrointestinal-parasites-of-minor-clinical-importance-in-horses |
| About a month in tongue and gums, then swallowed | Correct (28 days / about 4 weeks) | MSD, K-State, WCVM |
| First part of the stomach makes no acid; "only this part makes acid" | Correct; acid comes from the lower, glandular part. The sources imply "none" for the first part, they don't state it outright | Ohio State https://cfaes.osu.edu/fact-sheet/gastrointestinal-tract-horse |
| She holds on there | Words correct; **picture too high**, should be by the ridge | MSD ("surrounding the margo plicatus") |
| Hooks and rows of spines | Correct (mouth hooks, rings of barbs). I did not confirm the number "two" myself | ADW |
| Stays through the winter, up to 2 cm | Correct | MSD (up to 8–10 months in the horse), WCVM (size) |
| Most horses show no sign; large numbers can hurt | Correct and well hedged | WCVM, MSD |
| Spring: leaves in droppings, becomes a fly in the soil | Correct (3–5 weeks in soil) | ADW, MSD |
| First she finds a mate | Correct | ADW |
| Owners scrape eggs; a vet can treat | Correct | K-State, MSD |
| A missed dot waits for an itch | Fine; Dove found the young die after about 40–48 days, and the line gives no time | Dove |
