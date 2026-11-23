# E008 judge pass 1 (2026-11-23) — video-judge on 008-crumb-and-cashew_illustrated.mp4 (render 2)

Scorecard: Facts 8 · Science visuals 6.5 · Story clarity 8 · Visual polish 7 · UI/UX 7.5 · Pacing & audio 8 · **Overall 7.5**
Verdict: strong, honest episode; publishable after three must-fix items, all code-only (no re-voice).

## Must fix
1. 44.7–47.4 s (s_hosts): the oocyst "babies" sit in front of Mochi's nose/mouth — reads as babies coming out of the
   cat's face; earlier label said "from cat droppings". (repeat: exits where they really do, e001/e006) → move to the
   hind end, drifting out and down.
2. 23.0–26.2 s (s_brain): "a nerve cell" tag (pointer=False, parked at 740,1090) points at empty tissue, next to
   Cashew, so it reads as naming Cashew; the neuron it meant is under the app rail. → a neuron in the safe zone with
   Cashew inside it; tag with a pointer, saying the fact: "inside a nerve cell".
3. 14.6–17.4 s (s_hook push-in): watermark badge on Mochi's forehead/eye (repeat: e006 badge corner); push aimed at
   Mochi's face while the line is about Crumb. → re-aim at Crumb's head.

## Should fix
4. 32.5–34.0 s / 63–69 s: lens and cyst disconnected (copies vanish, lens empty 0.4 s, cyst grows 300 px from the
   leader's end). → grow the cyst around the copies at the leader's point, inside the nerve cell.
5. 66.0–67.5 s: the cyst touches the caption bubble (y 1236–1384). → higher (fixed with 4).
6. 50.4–53.6 s "a brave mouse is much easier to catch" + snap: only an ear flick; the cat-eats-mouse link never
   shown or labelled. (repeat: every verb needs a payoff) → reaction on "catch" + label "if a cat eats her, Cashew
   gets inside the cat"; softer sfx.
7. 69.3–72.6 s "drawn to the smell of leopards": chimp only sways. (repeat) → one-way lean/shuffle toward the scent.
8. 87.6–90.4 s: Dunedin had 837 tested (cohort 1,037), "little evidence", one verbal-memory difference. Label
   "1,000 New Zealanders" → "837 New Zealanders, followed from birth"; narration "no difference at all" slightly
   overstated ("little or no difference" would be exact — owner's call).
9. 67.2–69.6 s: "still being studied" echoes "is still a mystery". (repeat: label echo) → "the more cysts, the less
   fear (2020)".
10. 76.8–81.2 s: carriers' crescent ~20 px reads as a hair curl. → ~50 px crescent / glow on "carry".
11. Frame 0: subject tiny at the edge, tail into the rail zone. → tighter framing first ~1.5 s, then pull out.

## Nice to have
- Mouse/cat size ratio 3.3 vs real ~5.4 (tag invites the comparison) — shrink Crumb ~0.75x in the room.
- s_wild art a step below the cast (chimp arm strokes, hyena stick legs, lion reads as a sunflower/plush, eyes shut).
- "chimps in Gabon, 2016" → "captive chimps, Gabon (2016)" (primate-centre study).
- SFX: `bubbles` on "cysts" in brain tissue (medium), `ruffle` on "leopards" with no ruffle.
- 81.4–93.2 s people grid ghosted at 40% for 12 s — fade out fully or keep only carriers.
- 29.0–29.9 s paw-prints tag covers Crumb's hindquarters.
- s_wild 1.0→1.05 drift may tick (E004).
- facts.md row 13 still says "Bean"; no facts row for the dramatised hook (no study put a mouse beside a live cat).

## Checks
Agrees: 0 errors; the 4 WARNs as explained. Music present from frame 0; −14.0 LUFS, −1.6 dBTP.

## Held
Hook in 2 s; mystery as a hedged statement; species on end card; end card ≥ 4 s; no crossfade ghosts; brain-scale props
consistent (red cell ≈ Cashew, neuron body ≈ 2x Cashew); no contact shadows in open space; loudness.

## Fact-check (summary)
All narrated claims correct or acceptably hedged. Flags: the hook is a dramatisation (odour studies, Boillat's
anaesthetised rat) — add to facts.md; "used to think" slightly strong (manipulation idea still debated; the mystery
line balances it); "other big studies found no difference at all" slightly overstated (Dunedin: little evidence,
n = 837). Sources: CDC DPDx; Ingram 2013 PMC3776761; Boillat 2020 PMC6963786; Vyas/House PMC3157360; Poirotte 2016
(ScienceDaily 160209090622); Gering 2021 PMID 34158487; Flegr PMC4581702; Johnson 2018 (SciAm); Sugden 2016 PMC4757034.
