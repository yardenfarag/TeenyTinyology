# Judge report, pass 1 (e029, MP4 of 11:15, 19 Dec 2026), saved shortened by the coordinator
Facts 8, Science visuals 7, Story 8, Visual polish 7.5, UI 8.5, Pacing & audio 8.5, **Overall 7.8**. Not publishable yet; no new voice needed.

## Must fix
1. **47-52 s, label "squid, about a third as bright" (`s_test`) is overstated.** Jones & Nishiguchi 2004: "only a fraction (about one-third) of bioluminescence at higher intensities". The graph repeats it at every level (`hers()` = 0.34 x lamp), and it works against the story. Fix: label "squid's light"; her curve rises and falls with the lamp without a fixed ratio (level when dim, flattening when bright). Correct row 5 of facts.md (paper: http://nishsymbiosislab.com/wp-content/uploads/2017/07/2-2004-JonesNish.pdf).
2. **13.45-13.7 s, "she comes out": she is sliced off flat.** Ruler-straight lower edge that lifts clear of the sand; mound turns into a bare body in one frame. Cause: `draw_front` clips at local y=46 (dumpling.py ~line 1011), `s_sand` moves that clip up with `lift` and paints the heap before her. Fix: subtract `lift / SS` so the clip stays at the sand line, draw the front heap over her until the arms are clear, sand slides off over about 0.25 s with the puff covering the swap.
3. **42.4-43.5 s, "If it's too bright": she becomes a flat pale cut-out,** as if her whole skin glows. Cause: `s_bright` calls `draw_below(glow=1.0, light=lt, alpha->0.95)`. Fix: as the moon dims bring back a soft dark body (glow about 0.45) with two over-bright belly spots and a halo. Optional label "a cloud covers the moon".
4. **22-25 s against 30-35 s: the pictures break the episode's own rule.** Twinkle is introduced in a packed pocket that is dark, then we hear that packed together they light up; the packing happens under "in the open sea" with no pocket. Fix A, `s_pocket`: raise `g0` from 0.16 to about 0.55. Fix B, `s_crowd`: as they pack (33-34 s) bring the pink pocket wall in around them.

## Should fix
1. 52.2-55.3 s, "They think it hides her": bright squid with a torch beam hangs above the fish, the opposite with the sound off. On "hides", cut to the fish's view with her almost gone, or put that view in a lens beside the fish.
2. 63.3-64.3 s: bacteria crawl over her cheek and arms (repeat lesson). `starts[2]` (1140, 820) and `starts[4]` (1150, 1010) in `s_first`: start both below her, e.g. (1060, 1400) and (880, 1480), behind her until the opening beside the funnel.
3. 0-2.5 s, hook: the light is already on before "turning on a light" (`g` starts at 0.31). Start near 0.08, belly spots on at `TURN`.
4. 10.8-11.6 s, digging in: arm outlines show through the sand; raised arms fade in mid-water. `rakers()` is drawn over the heap, `s_sand` fades with `alpha=arms`. Clip the arms at the sand line and pull them down under it.
5. 61.9-62.5 s, hatching: camera pushes the two lower eggs behind the caption; the empty egg has no hole. Move the focus less (end near 985, not 930); remove the fill inside the gap in `art.egg`.
6. Short captions: remove `|` so they read "she comes out to hunt shrimp.", "Dumpling keeps millions like her", "Alone, Twinkle stays dark." Words unchanged.

## Nice to have
- 69-71 s: pocket full and glowing by 70.3 s in daylight, before "all day" ends: tie `crowded` to the dusk change.
- 26 s and 56 s: glowing Twinkle turns almost white, looks less lit than her sisters.
- 43.5-46 s: empty hole in the pocket where Twinkle sits (`hero=False`).

## Facts
All other claims hold. ADW (not NMSF) names the lizardfish; correct facts.md. 2004 team could not watch the ink iris directly.

## Keep
Dark shape, light on, gone; tentacle strike; pull-back Twinkle to pocket to squid; ink closing on "curtain"; pushing the bacteria out; light spreading on "light up".
