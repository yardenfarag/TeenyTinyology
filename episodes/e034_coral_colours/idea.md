# E034: idea

Coral looks like a rock or a plant, but thousands of tiny, nearly see-through animals build it. Golden-brown algae living
inside their cells feed them. Lose the algae, and a reef can turn white.

The honest "oh, really": the algae give the golden brown AND most of the food that builds the reef. The bright pinks and
blues are made by the coral herself, and scientists think they work as sunscreen that shades the algae. So even the colours
the algae do not make are there partly because of them.

Species: *Acropora millepora* (Great Barrier Reef), algae of the genus *Cladocopium*.

## Beats
1. Hook: a colourful reef fades to white
2. Sherbet: polyp, stone cup, thousands joined together, nearly see-through over white stone
3. Butter: golden-brown, over a million in a thumbnail-sized patch; food for shelter
4. Turn: brown is Butter's, pinks and blues are Sherbet's own (sunscreen for the algae)
5. The sugar helped build the Great Barrier Reef
6. Warm water: algae lost, white stone shows; still alive, hungry
7. Cooler water: the few that stayed multiply, colour returns (Keppel Islands, 2020); close: a reef seen from space, algae too small to see

## Cast
- Sherbet, coral polyp (new) · Butter, golden-brown alga (new)

## For the artist: pictures the script needs
Real size: a polyp is 1 to 2 mm wide; an alga is about 0.01 mm, so about 1/100 to 1/200 of her width. At Sherbet's own scale the algae
are only fine golden-brown grain. Butter's face appears only in a much closer view (lens or zoom).

**Sherbet (all views: `open` 0 pulled into her cup .. 1 fully open, `sway` / time, blink)**
1. Hero, side view slightly from above, large (about 600 px wide): ring of soft tapering tentacles (a multiple of six, 12 looks right) round ONE mouth in the
   middle of the top disc, short soft column, sitting in her white stony cup (a porous little tube with a projecting lower
   lip, as in this species). Small gentle face on the column, clear of the mouth. The mouth on the disc is the real one.
2. `algae` 0..1: how much golden-brown grain is inside her flesh (tentacles, disc and column). 1 = healthy, 0 = none,
   about 0.05 = a few left. Grain, not freckles on the skin.
3. `pigment` 0..1: her own pink to purple-blue, strongest at tentacle tips and disc rim. Separate from `algae`, because one
   scene shows the brown alone, then adds the pink.
4. With algae=0 and pigment=0 she is clear as jelly, with the white cup showing through. Still alive: moving, blinking.
5. `catch`: a tentacle curls in to the mouth with a speck of plankton (optional).
6. A pulled-in pose and a smooth opening from it (hook or intro). `mood`: content / hungry (droopy, not ill or sad-crying).
7. `to_world` or fixed points for: mouth, a tentacle tip, a spot in the column (where the lens looks for Butter), cup rim.
8. Neighbours: the same polyp without a face (`face=False`), cheap to draw about 15 to 40 times at small size, joined by a
   continuous thin skin over the stone.

**Branch and colony (if you have time, in sherbet.py; otherwise I draw them in scenery.py, say which)**
9. One finger-like branch covered in scale-like cups in rows, with one larger polyp at the very tip, paler at the tip.
   Same `algae` / `pigment` values, so a branch can fade to white and recover.
10. Bushy colony of such branches, same controls.

**Butter (a very close view, 200 to 400 px across)**
11. Round golden-brown cell, no tail while inside the coral: big folded golden-brown light-catching part lining the cell,
    a round nucleus, a small pale starch store. Small face. `glow` 0..1 when she works in sunlight, blink, gentle bob.
12. Holding out / releasing a sugar drop (pale gold, shiny): the sugar leaves through her wall; no arms.
13. Faceless sisters in slightly different golden browns, cheap to draw 30 or more times.
14. Dividing: one cell, pinched, then two round cells (`split` 0..1). Needed for the return of the colour.
15. `pale` 0..1 for the heat scene (duller and paler, not dying horribly).
Inside the coral each alga sits in its own little bubble in a coral cell: an optional thin clear ring round her.
