# E008 judge pass 3 (2026-11-23) — render 5, focused on the pass-2 fixes

**Ready to publish.** Overall 8.5 (pass 2: 8). Facts 8.5 · Science visuals 7.5 · Story clarity 8.5 · Visual polish 8 ·
UI/UX 8.5 · Pacing & audio 8. Checks: 0 errors; −14.0 LUFS, −2.3 dBTP.

## Must fix
None.

## Should fix
1. 50.4–53.4 s: on "catch" Mochi no longer faces the camera, but her 3/4 head and centred pupils look over Crumb's head
   toward the right edge. → dip the head 6–10° and move the pupils down-right ~5 px on "catch" (needs a gaze/look
   parameter in `mochi.draw`; the rig has none yet).

## Nice to have
- 0–4 s (and cover.png): Crumb's tail tip ends at x ≈ 978 (target < 930; was 1075). Thin line. Same in s_mochi 48–53.5 s.
- 81.5–93 s: the middle carrier sits at x ≈ 440, so the five-dot pattern looks lopsided.
- 99.5–100.3 s: the "you" figure's body touches the caption bubble's top edge.
- cover.png: strong; Mochi's eyes are closed — an eyes-open frame (48.5–51 s) would land the title harder.
- 53.6–57 s: Crumb's rump at x ≈ 20 (left of the 60 margin); no cut.
- Still open from pass 2: paw-prints tag over Crumb (29 s), cyst ghosting (33 s), nucleus hidden (63–69 s).

## Follow-up on the pass-2 fixes
Frame 0 tail: partial. Nerve-cell tag: ok. Copies label: ok. "catch" gaze: partial. Scent-card start: ok.
Crowd/carriers/car: ok (middle carrier off-centre). "you" sparkle: ok. Cover: ok.
