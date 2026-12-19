You are the lead designer AND front-end developer on this. Design and build a two-page website mockup that would win an
award: a living, illustrated encyclopedia of the tiny creatures among us (parasites, bacteria, fungi, single cells, mites,
water bears) and how they shape our world. The brand is TeenyTinyology, a channel of calm, cute, carefully fact-checked
animated shorts. The owner's words: "a really cool website about the tiny creatures living among us and how they shape our
world", "nice animations", "the characters in the page", "a really really cool design". It is for curious people of any age,
many arriving from a search such as "cat tapeworm", most on phones. It sells nothing.

Attached: a contact sheet of the cast (these are the real art files you have), a video cover that shows the world they live in,
and the brand banner.

# What to deliver
Four files, nothing else: index.html (home), noodle.html (one full creature page), style.css, app.js. Plain HTML, CSS and
JavaScript, readable, not minified, no build step, NO external requests at all (no CDN, no web fonts, no remote images).
Answer with each file in exactly this form, then at most 8 short lines of notes:
<<<FILE: index.html>>>
...
<<<END>>>

# The idea to build on (yours to make brilliant)
The "o" of the logo is a magnifying glass: looking closer IS the brand. The signature moment is the home page's opening scene:
Mochi the cat, huge, asleep in a warm illustrated room, breathing. She looks like one sleepy cat. The visitor moves a gold
magnifying glass over her (mouse, finger drag, and keyboard) and inside the lens the world changes scale: you are suddenly
down in the fur, in the ear, in the gut, and somebody lives there, animated, looking back at you. Each find can be opened.
When nobody touches it, the lens drifts by itself from find to find so the first five seconds already show the trick.
Inside the lens draw a real magnified place with layered SVG/canvas/CSS (strands of fur crossing the view, the warm pink folds
of an ear, the velvety wall of the gut, a close-up hair), not a flat circle with a picture in it. Magnify, with parallax.
Finds on Mochi (positions on mochi-asleep.webp, as % of its width / height, body faces right, head at the right):
Pip in the fur on her back (38, 22) · Noodle in the gut, the belly (45, 62) · Waffle in the ear (71, 12) ·
Lime on the hairs of her rump (14, 48) · Cashew in the gut too, place her at (60, 45).
Mochi is a cartoon cat who happily plays host to everyone for the sake of the tour; say so in one small friendly line
("Mochi is playing every part at once. A real cat would rarely have all of them.").

After that the home page should travel, not list. Suggested journey, change it if you have something better:
1. The cat scene. 2. "Where they live": the same trick at other scales, each a full-bleed illustrated world with its own colour
and its own cast: a dog's paw and a mosquito (Biscuit, Nacho, Poppy, Dilly), a patch of moss and a blade of grass (Teddy,
Peanut, Willow, Button), the night sea (Dumpling, Twinkle), a warm ancient sea floor (Penny), a cow's stomach (Pesto).
3. "How they shape our world": three big, striking, true stories (below). 4. The field guide: every creature, filterable by kind
(Worms and flukes / Bacteria / Fungi / Single cells / Insects and mites / Water bears), with instant search by name, animal or
place; this is the working heart of the encyclopedia. 5. A quiet closing and footer.
A true-size idea somewhere would be wonderful: show how small each one really is.

noodle.html: the full page for the flea tapeworm, the model for hundreds of pages to come. Opening with Noodle large and alive;
the answer in two sentences right at the top for people who came from a search; fast facts; the life cycle as the star of the page
(an interactive or scroll-driven illustrated loop, six steps, using the art listed); what she looks like on a cat versus a grain of
rice; anatomy with labels on noodle-head.webp and on the body; a true-to-scale length comparison you can play with (1 cm segment,
30 cm ruler, 10 to 70 cm worm); the Short, embedded vertically with its poster and controls, presented beautifully; what to do for
a cat; sources; who else lives on Mochi (links). Calm, kind, never gross, never scary.

# Look
Match the art: ink and watercolour on paper grain, hand-made, cosy, natural-history-museum-meets-picture-book. The brand colours are
navy #1e2a3a, cream #f3ead8, gold #f2b84b; use them as the thread, but let each world own a bold colour of its own (moss, deep sea
blue-black with blue-green light, gut coral, sand). Big confident type. Full-bleed scenes with real depth: foreground, middle, back.
Draw the scenery yourself in inline SVG (rooms, grass, moss, sea, stone, fur, gut folds) with the same dark warm-brown uneven ink line
(#2a1a10, 2 to 4 px) and washy fills, so the cast looks at home. The scenery must be as good as the characters: a vague blob
background is a failure.
Do NOT produce: a centred heading over three cards, rounded white cards in a grid with soft shadows, glassmorphism, gradients
in text, purple, pill badges above headings, numbered eyebrows (01, 02), small all-caps letter-spaced labels, emoji, stock icon
sets, coloured left borders, generic bento layouts, a newsletter form, invented statistics, testimonials or partner logos.
The logo: set "teeny tiny" in cream and "ology" in gold, lowercase, Outfit 600; the first "o" of "ology" is a ring with a short
thick handle at its lower left (see the banner). Build it as inline SVG or CSS.

# Motion
Everything living moves (the art already loops: breathing, blinking). Add purposeful motion: the lens with a little springy lag,
parallax, creatures that react to the pointer, scenes that arrive as you scroll, the life cycle that plays. 60 fps: transforms and
opacity only, one requestAnimationFrame loop, pause work that is off screen. Content must be visible without JavaScript and must
never stay hidden if an observer does not fire. Respect prefers-reduced-motion: use the -still.webp files and no drifting.

# Hard rules
- Responsive from 360 px to 1600 px wide; design the phone version with the same love. Nothing may scroll sideways by accident.
- Real buttons and links, visible focus, alt text, contrast AA, 44 px touch targets. The lens scene needs a keyboard way in and
  must not trap page scrolling on phones.
- Links between the two pages work. The other creatures have no page yet: opening one shows a short animated "profile" in a dialog,
  using the facts below, with the line "Full page coming soon" and no dead links.
- Use ONLY the facts below for science. Do not add numbers, claims, sources or causes. Keep every hedge (may, about, scientists think).
- Plain everyday English, short sentences. Statements, not questions: no rhetorical questions in headings or text. No slogans, no
  jokes at the creature's expense, no nicknames for species. Scientific names appear small, in italics, on creature pages and profiles.
- The words are written for visitors: never mention the mockup, the design, or how the page was made.

# Art files (all in assets/cast/, each name.webp is a transparent loop and name-still.webp the still of the same size)
- biscuit.webp 760x408
- button.webp 520x331
- cashew.webp 480x240
- dilly.webp 680x282
- dumpling.webp 720x376
- lime.webp 620x451 (a tangle of threads with a small face in the middle)
- mochi-asleep.webp 1143x436 (the hero cat, lying asleep, head resting on paws at the right)
- mochi.webp 760x438 (awake, head up)
- nacho.webp 520x187
- noodle-eggs.webp 286x300 (egg packet)
- noodle-grain.webp 300x131 (one shed piece, looks like a rice grain)
- noodle-head.webp 296x420 (close-up of the head, hooks at the top end, suckers and face)
- noodle.webp 760x453 (whole worm, head at the left)
- noodle-young.webp 296x300 (the young worm waiting inside a flea)
- peanut.webp 560x283
- penny.webp 560x522 (fine pale threads all round, best on a darker ground)
- pesto.webp 560x205 (with three sisters in a chain)
- pip-larva.webp 460x101 (baby flea)
- pip.webp 460x346
- popcorn.webp 480x238
- poppy.webp 560x370
- sprinkle.webp 480x435 (seen from above)
- teddy.webp 620x280
- teddy-tun.webp 320x192 (Teddy dried up, does not move)
- twinkle.webp 560x560 (has her own blue-green glow, best on dark)
- waffle.webp 303x480 (seen from above, head up)
- willow.webp 157x281 (head up)
Other: assets/noodle-short.mp4 (720x1280, 50 to 60 seconds, has sound, controls on, never autoplays), assets/noodle-poster.jpg (720x1280).
Fonts in assets/fonts/: outfit-variable.ttf (100 to 900), nunito-400-normal.ttf, nunito-700-normal.ttf, nunito-800-normal.ttf,
nunito-400-italic.ttf, fredoka-600-normal.ttf, caveat-700-normal.ttf (handwriting, for notes on drawings only, 22 px or larger).
Art faces right unless noted. Use width/height attributes, lazy-load what is below the first screen.

# The cast and the checked facts
Hosts: Mochi, a cat, sleepy and a bit vain. Biscuit, a dog who loves sun and long walks. Peanut, a wood ant, always busy. Button, a land
snail. Dumpling, a bobtail squid, shorter than your thumb.

Creatures (name · what · kind · where · size · facts):
- Noodle · flea tapeworm · Worms and flukes · a cat's or dog's gut · adults 10 to 70 cm · *Dipylidium caninum* · has no mouth, soaks up food through her skin · has a page
- Pip · cat flea · Insects and mites · a cat's fur; the young live in its bed · *Ctenocephalides felis* · young fleas have no legs and eat the crumbs they find, mostly dried flea droppings · fleas carry young tapeworms from cat to cat (no size given: do not state one)
- Waffle · ear mite · Insects and mites · a cat's ear · about half a millimetre · *Otodectes cynotis* · lives on top of the skin and feeds on tiny flakes; from egg to grown-up takes about three weeks; a vet can treat it
- Lime · ringworm fungus · Fungi · skin and hair · threads far too thin to see · *Microsporum canis* · ringworm is a fungus, not a worm; its spores can last a year or more in a dry home; some infected hairs shine apple green under a special lamp
- Cashew · Toxoplasma · Single cells · many animals, and the gut of a cat · a single cell · *Toxoplasma gondii* · can make copies of herself in lots of animals, but can only have babies inside a cat; infected mice lose some of their fear, and whether she does it on purpose is still a mystery
- Nacho · paw bacterium · Bacteria · between a dog's toes · a single cell · *Pseudomonas* · some dogs' paws smell like corn chips; nobody has proved which microbe makes the smell, but she is one of the suspects
- Poppy · mosquito · Insects and mites · gardens and other places near still water · only female mosquitoes bite, because they need blood to make eggs
- Dilly · dog heartworm · Worms and flukes · the arteries of a dog's lungs · a grown female is as long as a ruler · *Dirofilaria immitis* · reaches a dog through a mosquito bite; vets can prevent it
- Teddy · water bear (tardigrade) · Water bears · drops of water on moss · about as small as a grain of sand · *Milnesium tardigradum* · when the moss dries she pulls in her head and legs and becomes a dry little barrel called a tun; she can wait like that for years; dried tardigrades have survived ten days in open space; awake she is soft and easy to hurt
- Willow · lancet liver fluke · Worms and flukes · a snail, then an ant, then a cow · *Dicrocoelium dendriticum* · sits beside an ant's brain; as the evening cools the ant climbs a blade of grass and bites down; scientists think Willow does the steering; a cow that eats the grass may eat the ant too
- Sprinkle · hummingbird flower mite · Insects and mites · firebush flowers · about half a millimetre · *Proctolaelaps kirmsei* · rides from flower to flower inside a hummingbird's nose, and does not hurt the bird
- Pesto · grass-digesting bacterium · Bacteria · a cow's rumen, the biggest part of its stomach · a single cell · *Ruminococcus flavefaciens* · cuts tough grass fibre into sugar, and leaves acids behind that feed the cow
- Popcorn · gut bacterium · Bacteria · a ground squirrel's gut · a single cell · *Alistipes* · splits a waste called urea; some of the nitrogen ends up in the sleeping squirrel's muscles
- Twinkle · glowing bacterium · Bacteria · a pocket in a bobtail squid's belly · a single cell · *Vibrio fischeri* · alone she stays dark; packed together, millions of them light up
- Penny · nummulite · Single cells · a warm sea floor about fifty million years ago · as wide as a coin · *Nummulites gizehensis* · one single cell that added new rooms to her shell, round and round

Three stories for "How they shape our world":
1. The Great Pyramid is full of tiny seashells. About fifty million years ago the desert was a sea floor, and Penny lived there: one single cell, as
   wide as a coin. Millions of shells pressed together and turned to stone. People cut it into more than two million blocks.
2. A cow eats grass, but on her own she can't break down the toughest part of it. Billions of microbes in every spoonful of her rumen do it for her. What
   Pesto and the others leave behind gives the cow most of her energy.
3. A little squid hides by turning on a light. Millions of glowing bacteria live in a pocket in Dumpling's belly. Their glow shines down like moonlight, and
   her dark shape fades away. Scientists think it hides her from hungry fish below.

Facts for noodle.html:
- Short answer: "Those moving grains of rice on a cat's fur are pieces of a flea tapeworm. Cats catch it by swallowing a flea while they groom, and a vet can clear it."
- Fresh pieces are about 1 cm long and can move. Dried, they are hard, yellowish and about 2 mm, like a grain of rice. Each is full of egg packets.
- Grown worms: 10 to 70 cm. Dogs get it too.
- Life cycle: (1) A piece of tapeworm dries in the cat's bed, breaks open, and the eggs spill out [noodle-grain, noodle-eggs]. (2) A young flea eats the crumbs
  it finds, and an egg with them [pip-larva]. (3) Inside the flea the egg hatches and a young worm waits [noodle-young]. (4) The grown flea jumps onto a warm cat,
  and in the warm fur the young worm gets ready [pip]. (5) The bite itches, the cat licks, and swallows the flea with the worm inside it [mochi]. (6) In the gut the worm holds on
  and grows, segment after segment; the oldest break off and end up on the fur [noodle]. Then it begins again.
- Anatomy: four suckers (two on the side you see) and a crown of tiny hooks hold on to the gut. No mouth, no stomach, no gut: food goes in through her skin. New segments form just
  behind the head, so the oldest are at the far end. Every segment has both male and female parts, and fills with eggs.
- For the cat: most cats barely notice. Some lick or scoot their bottom along the floor. A vet can clear the worm with medicine, and stopping the fleas stops the next one.
- People: it is rare; mostly children, by swallowing a flea.
- Sources: CDC DPDx, Dipylidium https://www.cdc.gov/dpdx/dipylidium · CDC, About Dipylidium infection https://www.cdc.gov/dipylidium/about/index.html · Companion Animal Parasite
  Council https://capcvet.org/guidelines/dipylidium-caninum/ · Merck Veterinary Manual, fleas https://www.merckvetmanual.com/integumentary-system/fleas-and-flea-allergy-dermatitis/fleas-in-dogs-and-cats
- Video title: "The rice grain that's a tapeworm".

Take the time to make the opening scene and the life cycle extraordinary; they decide everything. Then finish the rest to the same standard.
