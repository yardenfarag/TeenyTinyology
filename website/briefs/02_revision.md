You designed this website mockup for TeenyTinyology (current files below; pictures show how it renders now). The opening cat scene is superb and the
illustration style is right: keep both. This round turns a lovely opening plus an ordinary page into one unforgettable journey. Return the complete
new index.html, noodle.html, style.css and app.js, each as
<<<FILE: name>>>
...
<<<END>>>
then at most 6 short lines of notes. All earlier rules still hold: no external requests, plain readable code, works without JavaScript, 360 to 1600 px,
reduced motion, real buttons, AA contrast, only the given facts with their hedges, plain English statements, no questions, no slogans, nothing about how the
page was made. No cards in a grid with shadows, no small capitals labels, no numbered eyebrows, no emoji.

# Home page: the big change
Now: five beautiful worlds are hidden behind tabs (most visitors will see one), and then "How they shape our world" repeats three of the same places as small
blob pictures beside text. Merge them. After Mochi the visitor scrolls DOWN through one continuous illustrated descent: full-bleed worlds, each about a screen
tall (up to 120vh where the story needs it), each flowing into the next through a drawn edge (grass roots, a waterline, sand), no cream gaps between them, no
tabs, no repeated stories. Place links (garden, moss, cow, sea, ancient sea) stay as a small jump list that follows along, quiet, never covering the art; on phones a
simple row at the start is enough. Every world keeps its lens and its creatures, which still open their profiles. Order:
1. Garden: Biscuit, Nacho, Poppy, Dilly. Poppy must hover clear of his head; drop the label floating on the sun and put names beside their owners.
2. Moss and grass: Teddy, Peanut, Willow, Button. Let the visitor dry the moss: a button "Dry the moss" / "Make it rain" swaps Teddy for teddy-tun and back,
   the drops vanish, the moss pales, rain falls. Text: when the moss dries she pulls in her head and legs; she can wait like that for years; rain wakes her.
   Peanut sits at the top of the blade, jaws to the tip, with Willow found by the lens in her head.
3. Cow: Clover (use clover.webp, the real cow of the series; remove the invented black-patched cow), standing large in a meadow, then the ground and her belly open into the rumen with
   Pesto at work on the grass. Headline "A cow needs help to eat grass." with that story's text.
4. Night sea: the showpiece. Dumpling swims above; below, we look up from where the hungry fish is: squid-below-dark.webp is a dark shape against moonlit water. One big
   button "Turn on her light" cross-fades to squid-below-lit.webp and the shape melts into the water (the lit art is painted #9fd8ea, so the water straight
   behind her must be that colour, brightest in a round pool of moonlight, darker blue further out); Twinkle and many sisters light up one after another. Headline "A little squid hides by turning on a light."
   Pressing again turns it off. Both pictures have the same size and fit exactly on top of each other.
5. Ancient sea floor to pyramid: Penny alive on a warm sea floor fifty million years ago; penny-cut shows her many rooms; as you scroll, shells rain down and pile up
   (penny-pile), the pile becomes banded stone, the water leaves, and the last screen is the Great Pyramid at sunset with Pancake the camel (pancake.webp) in front,
   its blocks speckled with round shells. Headline "The Great Pyramid is full of tiny seashells." Fix the science: Penny's kind is a flat round coin, NOT a snail. Remove every coiled
   snail-like shell you drew; loose shells are flat discs with fine wavy lines from the middle, or thin lens shapes seen from the side.
Use a sticky stage with scroll-driven layers where it helps (4 and 5 at most), short enough that nobody feels trapped; with reduced motion or no JavaScript it is simply a
tall picture that reads from top to bottom.

Then "How small they are": one full-width strip that travels from a ruler to the invisible: a 30 cm ruler with Noodle (10 to 70 cm) and Dilly (as long as a ruler);
a coin with Penny; a grain of sand with Teddy; a half-millimetre dot with Waffle and Sprinkle; then the single cells, too small to see: Nacho, Pesto, Twinkle, Popcorn, Cashew.
Make it a native sideways scroller or a slider that zooms; each stop is a drawn object at a believable relative size with the creature shown big in a lens beside it.

The field guide works well and stays: 15 creatures first, the hosts (now also Clover, Pancake, Sprout the hummingbird, Walnut the ground squirrel) in their own smaller row titled
"The animals they live with". Give the guide more life: on hover or focus a creature hops and its home colour blooms behind it as a watercolour wash, each with its own hue. The count should say
"15 creatures". Search for "dog" must find Noodle, Nacho, Poppy and Dilly; "bird" finds Sprinkle; "ant" finds Willow (whole words or word starts only).

Opening scene details: the headline must say what this place is to a stranger: "The tiny creatures living among us", with the line "Move the lens over Mochi. Five of them live here." Keep
it big, above Mochi, on one line on desktop. The glowing dots for finds not yet met pulse softly; a met one turns into a small checked paw print. At first load the lens moves in from the side.
Inside the lens make the places more magnificent: fur strands passing in front of AND behind Pip with parallax, Lime's threads wrapped round one huge hair shaft, the ear tunnel receding in depth,
and the gut wall as a velvety carpet of small fingers. On phones the Lime label is cut off at the left edge: keep the label inside the screen.

# noodle.html
- Opening: the "Her head" arrow is far too thick and runs over her face; use a fine ink arrow (3 px on screen at any size) that stops beside the head. On phones the pink gut wall runs under
  the text: keep text on plain ground. Something is 5 px too wide at 390 px: fix it.
- The life cycle must be the best thing on the page, and now it is small with empty navy round it. Make it nearly a full screen: a huge central stage (about 60% of the width on desktop) where each step is a
  full illustrated scene with its own little action (the piece dries and cracks and eggs roll out; the baby flea nibbles along the bed; the young worm curled up inside see-through Pip; Pip springs into the fur;
  Mochi leans to lick and Pip is gone with a small puff; Noodle grows segment by segment and one piece drifts off to become step 1). The six stops sit round it as now. Autoplay starts
  when it comes into view, stops on any touch, and scene changes travel along the ring. Draw the room, bed, fur and gut around them in the same quality as the home page cat scene.
- Anatomy: the labels "New segments" and "Oldest" point at nothing; make each arrow touch its part, at every width.
- Length to scale: use a drawn worm made of segments (small near the head, larger toward the end, with her tiny face), which gains segments as the slider moves; the ruler has cm marks and numbers. Show it full width.
- "Holding on" drawings etc. are good. Keep sources, care text, the Short.

# New art in assets/cast/ (name.webp loops, name-still.webp stills; sizes in px)
clover 900x586 (faces right) · pancake 820x678 (faces right) · penny-cut 620x617 (opened shell with rooms) · penny-pile 1100x343 (heap of empty shells) · squid-below-dark 620x423 · squid-below-lit 620x423 ·
sprout 596x603 (hummingbird, flying, faces right) · walnut-asleep 503x430 (rolled up asleep). noodle-head now has a face. Host notes: Clover, a cow, peaceful, thinks mostly about grass. Pancake, a camel, never in a hurry.
Sprout, a rufous-tailed hummingbird, always in a hurry. Walnut, a thirteen-lined ground squirrel who sleeps in a burrow through the winter.

Spend your effort on the drawing and choreography of the sea, the pyramid and the life cycle.
