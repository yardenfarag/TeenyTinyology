# Cast rows for CLAUDE.md (same columns)
| Name | Species | Look | Personality | File |
|---|---|---|---|---|
| **Peaches** | kitten (ten weeks, female) | dilute calico: white with soft blue-grey and peach patches, blue-green eyes, pink-lined ears too big for her head, round belly, short legs, short pointed banded tail; ragged fur outline. Always face her right (the coat differs on the other side). `draw` with `walk` (`WALK_STEP`), `sit`, `scratch` + `rake`, `bat` + `swing`, `crouch`, `stretch` + `lift`; `patch` 1 bald .. 0 regrown, `draw_glow` (only the glowing hairs, over a darkened scene), `head_world`, `patch_world`, `draw_head` | playful, wobbly, easily distracted | `characters/peaches.py` |
| **Lime** | ringworm fungus (*Microsporum canis*, "it"; + spores, lab-dish spores, infected hairs) | pale lime-green, see-through branching threads with cross-walls, a tiny face on the knot where they meet; only ever grows at the tips, never crawls (not a mushroom, not a worm). `draw(grow=0..1)`, `sprout`, `draw_spore`, `draw_spindle` (blue-stained, lab dish only), `Hair` (`inside` threads, `coat` of spores outside, `glow`: only the inside of the hair shines, never the spores; `dim` for the dark) | calm, quiet, stays put | `characters/lime.py` |

Also in `episodes/e022_kitten_ringworm/art.py`, worth moving to shared code if reused: `girl` (the child from person.py with arms
that join and hold what is on her lap), `vet_arm` + `fist` (an arm from the shoulder, a hand round a handle), `black_kitten` (Peaches' rig as another kitten).
