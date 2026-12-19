No new characters in this episode. Suggested addition to the "shared art" note in CLAUDE.md (below the cast table):

`episodes/e020_catnip/art.py`: a full-body moving Mochi that matches `characters/mochi.py` (same coat, face and scale). Poses
STAND, SNIFF, CHIN, CHEEK, CHEEK2, BOW, SIDE, TUCK, TURN, OPEN, BACK..BACK3, BLISS, `walk(dist)`, `wriggle(t)`, `Track` and
`Flow` to move between them, `tongue()` for licking, and recolours for unnamed cats (`grey()`, `ginger()`, `wild()`). The body has
separate distances to the back, the sides and the belly, and it can twist, so she really turns over. If a second episode needs a walking or rolling cat, move it into
`characters/mochi.py`.
