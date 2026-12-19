# Lessons from e029 (to merge into docs/judge-lessons.md by the coordinator)

## Pictures
- **Water seen from below needs wave directions spread by the golden angle.** Sine waves with random directions look
  like fur or blotches; many small waves at golden-angle steps, plus a fine net of bright creases, read as a surface.
- **Compute water at a quarter of the size with numpy and scale it up.** 0.2 to 0.5 s a frame, no streaks, and the
  same function gives the surface, the light net on the sand and the view from below.
- **Out-of-focus dark grass in front** (drawn at 1/9 size, scaled up) tells the viewer at once that they are lying on
  the bottom looking up. Without it the view from below read as a view from above.
- **Fading a shape into a background: move its colour towards the water's colour as well as its see-through-ness.**
  Alpha alone leaves a grey ghost and shows the overlapping parts.
- **One long pull-back** (bacterium, pocket, squid) explains where a thing sits better than a cut plus a label.
- **A pointer tag on a layered drawing must be tied to the drawing's scale.** With a slow zoom a fixed tag slides off
  its layer (the "ink" tag ended up on the mirror). Place it as centre + offset x scale.
- **Food crumbs flying to a face:** start them on the mouth's side, or they cross the eyes.
- **The pictures must keep the episode's own rule in every scene.** If the story says "packed together they light up", no
  earlier scene may show a packed crowd that is dark, and the packing must happen where the story says it does (in the pocket).
- **"Too bright" is a dark body with over-bright spots and a halo.** Raising the glow of the whole body turns it into a
  pale cut-out, as if the skin were shining.
- **A body half hidden in sand is clipped at the sand line, and that line must not move with the body.**
- **"It hides her" has to be drawn from the side of whoever is being hidden from.** A bright squid above a fish says the
  opposite with the sound off.
- **A number true in one condition is not a label for the whole graph** ("about a third" held only at high light).
- **Tiny things that travel to an opening start on the side of that opening**, and are drawn behind the body until they reach it.

## Engine or character notes (nothing changed, for whoever owns them)
- `dumpling.draw_front` now has `dig_out` 0..1 (the raking arms are cut at the sand line and pulled down under it) and
  `lift` (she rises out of the sand while the heaps and the sand line stay where they are). Use these, never a fade.
- `checks.py` "still scene" compares with the episode's own 75th percentile. In an episode full of moving water, a quiet
  scene is flagged although something always moves.
- `scene.label` measures text at 4x size but draws it at 1x, so some sizes come out up to 20 px too wide and the words touch
  the right end of the pill (worst at sizes 40, 48, 54; fine at 36, 46, 50 to 52, 60). Worked around by choosing sizes here.
- **A sideways-scrolled sand texture must be wider than the fastest row can slide**, or the wrap shows as a hard line
  across the floor (seen at full size only, not in the overview).
