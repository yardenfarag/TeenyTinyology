# L003 "Mitochondria were once bacteria" — judge pass 2 (2026-12-12)

Reviewed: the second render of `out/l003-mitochondria.mp4` (386.1 s; board fixes from pass 1, narration unchanged).
All 33 contact sheets, the key frames for regions 3–6 and the wrap, plus the judge's own frames at 5 fps around
every pan and every changed scene; lags from a read-only run of `build()`. The judge cannot hear audio.

**Verdict: publishable as-is.** All 12 pass-1 "Should fix" items are fixed in the encoded video or were left for the
owner by design (the narration-only ones). No Must fix, no new Should fix.

## Pass-1 "Should fix" items
| # | Item | Status | Evidence |
|---|---|---|---|
| 1 | Camera leaves on the last syllable | Fixed | last labels complete before the camera leaves: "2 out of 3" 0.79 s, "= eukaryotes" 1.64 s, "!" 1.16 s, "nitroplast" 1.00 s. "2 out of 3" is at the 0.8 s floor: don't shave it |
| 2 | "twelve years" on a still board | Fixed | "12 years of trying" 211.43–212.05 ("twelve" at 211.63); "2020:" 212.96 |
| 3 | b6 antibiotics line | Not changed (narration, offered to the owner) | the board still says the true version |
| 4 | "(never seen)" | Fixed on the board | "(not seen in archaea)", written 241.32; softer than the spoken "ever" |
| 5 | Human mitochondrion drawn as a bacterium | Fixed | `key_272.97.png`: capsule with two folds and a small gold loop |
| 6 | Whole mitochondria vs "contents" | Fixed | `key_315.61.png`: two of three torn open, gold squiggles on "contents" |
| 7 | Differing letter unreadable | Fixed | "AUCCAUCA / AUCUAUCA", fourth letter underlined in both rows |
| 8 | "alphaproteobacteria" read as one twig's label | Fixed | bracket drawn first, then the label; "typhus germ" lands inside it |
| 9 | "2024" over "an organelle in the making" | Fixed | "described in 2024" (351.00), grey "about 100 million years old" (358.57) |
| 10 | Unexplained circle with a dot | Fixed | immune cell drawn 312.14 ("immune" at 312.64), labelled 312.70 |
| 11 | Alga nucleus empty, chloroplast on the outline | Fixed | `key_366.69.png` |
| 12 | post.md attribution | Fixed | "by its author's account" |

Taken "Consider" items also landed: "maybe:" at 223.99 before the first merger frame (224.42); the gold underline
under "food + oxygen → ATP" on "burning" (377.67); navy nitrogen lines and "2 weeks or more to double".

Asked specifically: no first drawing in regions 2–6 is over the 1.5 s limit; only the gold step number is written
while a region slides in, every title starts after the camera stops; "And it is still going on" does not clash with
"about 100 million years old" (with "in the making" between them it reads as a process that is not finished).

## New problems
**Must fix:** none. **Should fix:** none.

**Consider (polish, none blocks publishing):**
1. Region 5, 4:23–4:26: the "can't go back" pictogram's cross lands 265.70–265.90, after e1 ends (265.39): about
   1.3 s behind its words. `go("E", c["e1"].start - 0.9)` still leaves "= eukaryotes" about 1.2 s.
2. Region 2, 0:41–0:46: the first 4.5 s run about 1.25 s behind the voice. Write "The clues" faster (cps 15 → 24)
   and shorten its underline: recovers about 0.3 s.
3. 5:03–5:07: the broken cell sits unexplained for about 3.5 s. Start "serious injury:" on "After".
4. "about 100 million years old" is grey, the faintest line in its block, yet carries the hedge. Navy would match.
5. One gold squiggle overlaps the tip of the broken cell's blue outline (x≈1284, y≈742 in `key_315.61.png`).
6. The digit 5 in Gochi Hand reads like "S" ("5 clues", the step-5 ring). Context saves it.

## New or changed labels: fact check
All true or defensible: "12 years of trying / 2020: grown in the lab" and "2 weeks or more to double" (Imachi 2020,
PMC7015854); "(not seen in archaea)" (same; Hamm 2024, PMC11291902); "described in 2024" and "about 100 million
years old" (UC Santa Cruz press release; a press-release figure, as facts.md notes); the injury scene (Zhang 2010,
PMC2843437); the letter rows (illustrative); the bracket over the red group (Gray 2012: within the
alphaproteobacteria; the sister-group view is listed in facts.md as an expected comment); post.md attribution.
Not verified: anything by ear; the full text of Coale 2024. Unchanged narration was not re-checked; b6, d10, c13
and f6 stay "fragile, not wrong".

Format and audio in spec: −14.1 LUFS, true peak −1.4 dBFS, no still over 5 s (longest 4.5 s at 3:25–3:30).

## Scorecard (1–10)
Teaching 8.5 · Facts 8.5 · Sync 8.5 · Board craft 9 · Pacing & audio 8.5 · **Overall 8.5** (pass 1: 8)

## After this pass
The six Consider items are not applied to the delivered render (so the code and the video stay in step). They go
in with the next render if the owner asks for any of the four optional re-voices (b6, d10, c13, f6).
