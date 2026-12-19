/* The cast and their checked facts (from each episode's facts.md). Shared by the four dark options. */
const ART = "../../mockup/assets/cast/";
const STILL = matchMedia("(prefers-reduced-motion: reduce)").matches;
const art = (id, still = STILL) => `${ART}${id}${still ? "-still" : ""}.webp`;
const LOGO = `teeny tiny<b><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="13.6" cy="9.8" r="7.2" fill="none" stroke="currentColor" stroke-width="4.6"/><path d="M7.6 15.8 3 20.6" stroke="currentColor" stroke-width="5.4" stroke-linecap="round"/></svg>logy</b>`;

const CREATURES = [
  { id: "noodle", name: "Noodle", what: "flea tapeworm", kind: "Worms", sci: "Dipylidium caninum", home: "A cat's or dog's gut", size: "10 to 70 cm long", hue: "#f0dcb4", w: 760, h: 453, find: "cat dog mochi biscuit flea rice",
    facts: ["Those moving grains of rice on a cat's fur are pieces of a flea tapeworm. Cats catch it by swallowing a flea while they groom, and a vet can clear it.",
      "Noodle has no mouth. She holds on to the gut with four suckers and a crown of tiny hooks, and soaks up food through her skin."], video: true },
  { id: "pip", name: "Pip", what: "cat flea", kind: "Insects and mites", sci: "Ctenocephalides felis", home: "A cat's fur", size: "", hue: "#e0894c", w: 460, h: 346, find: "cat mochi bed",
    facts: ["Young fleas have no legs. They live in the cat's bed and eat the crumbs they find, mostly dried flea droppings.",
      "Fleas can carry young tapeworms from cat to cat."] },
  { id: "waffle", name: "Waffle", what: "ear mite", kind: "Insects and mites", sci: "Otodectes cynotis", home: "A cat's ear", size: "About half a millimetre", hue: "#f3c98b", w: 303, h: 480, find: "cat mochi",
    facts: ["She lives on top of the skin and feeds on tiny flakes.", "From egg to grown-up takes about three weeks. A vet can treat it."] },
  { id: "lime", name: "Lime", what: "ringworm fungus", kind: "Fungi", sci: "Microsporum canis", home: "Skin and hair", size: "Threads far too thin to see", hue: "#b6e07a", w: 620, h: 451, find: "cat kitten fur",
    facts: ["Ringworm is a fungus, not a worm. Its body is all thin threads.",
      "Some infected hairs shine apple green under a special lamp. In a dry home, its spores can last a year or more."] },
  { id: "cashew", name: "Cashew", what: "Toxoplasma", kind: "Single cells", sci: "Toxoplasma gondii", home: "Many animals, and the gut of a cat", size: "One single cell", hue: "#c3a8f0", w: 480, h: 240, find: "cat mouse mochi",
    facts: ["She can make copies of herself in lots of animals, but she can only have babies inside a cat.",
      "Infected mice lose some of their fear. Whether she does it on purpose is still a mystery."] },
  { id: "nacho", name: "Nacho", what: "paw bacterium", kind: "Bacteria", sci: "Pseudomonas", home: "Between a dog's toes", size: "One single cell", hue: "#f2b84b", w: 520, h: 187, find: "dog biscuit smell corn chips",
    facts: ["Some dogs' paws smell like corn chips. Nobody has proved which microbe makes the smell, but Nacho is one of the suspects."] },
  { id: "poppy", name: "Poppy", what: "mosquito", kind: "Insects and mites", sci: "", home: "Gardens, and other places near still water", size: "", hue: "#a9b4d6", w: 560, h: 370, find: "dog biscuit heartworm",
    facts: ["Only female mosquitoes bite. They need blood to make eggs.", "A mosquito's bite is how heartworm reaches a dog."] },
  { id: "dilly", name: "Dilly", what: "dog heartworm", kind: "Worms", sci: "Dirofilaria immitis", home: "The arteries of a dog's lungs", size: "A grown female is as long as a ruler", hue: "#f4c9d2", w: 680, h: 282, find: "dog biscuit mosquito",
    facts: ["She reaches a dog through a mosquito bite.", "Vets can prevent it."] },
  { id: "teddy", name: "Teddy", what: "water bear, or tardigrade", kind: "Water bears", sci: "Milnesium tardigradum", home: "Drops of water on moss", size: "About as small as a grain of sand", hue: "#f0a694", w: 620, h: 280, find: "moss space",
    facts: ["When the moss dries, she pulls in her head and legs and becomes a dry little barrel called a tun. She can wait like that for years.",
      "Dried tardigrades have survived ten days in open space. Awake, Teddy is soft and easy to hurt."] },
  { id: "willow", name: "Willow", what: "lancet liver fluke", kind: "Worms", sci: "Dicrocoelium dendriticum", home: "A snail, then an ant, then a cow", size: "", hue: "#f2b3a2", w: 157, h: 281, find: "ant snail cow peanut button clover grass",
    facts: ["Willow sits beside an ant's brain. As the evening cools, the ant climbs a blade of grass and bites down. Scientists think Willow does the steering.",
      "A cow that eats the grass may eat the ant too."] },
  { id: "sprinkle", name: "Sprinkle", what: "hummingbird flower mite", kind: "Insects and mites", sci: "Proctolaelaps kirmsei", home: "Firebush flowers", size: "About half a millimetre", hue: "#f08a5c", w: 480, h: 435, find: "bird hummingbird sprout flower",
    facts: ["She rides from flower to flower inside a hummingbird's nose. It does not hurt the bird."] },
  { id: "pesto", name: "Pesto", what: "grass-digesting bacterium", kind: "Bacteria", sci: "Ruminococcus flavefaciens", home: "A cow's rumen, the biggest part of its stomach", size: "One single cell", hue: "#d8d25a", w: 560, h: 205, find: "cow clover grass",
    facts: ["On her own, a cow can't break down the toughest part of grass. Pesto cuts it into sugar, and leaves acids behind that feed the cow.",
      "There are billions of microbes in every spoonful of the rumen."] },
  { id: "popcorn", name: "Popcorn", what: "gut bacterium", kind: "Bacteria", sci: "Alistipes", home: "A ground squirrel's gut", size: "One single cell", hue: "#ffe08a", w: 480, h: 238, find: "squirrel walnut winter",
    facts: ["Walnut the ground squirrel sleeps all winter without a meal. Popcorn splits a waste called urea, and some of its nitrogen ends up in Walnut's muscles."] },
  { id: "twinkle", name: "Twinkle", what: "glowing bacterium", kind: "Bacteria", sci: "Vibrio fischeri", home: "A pocket in a bobtail squid's belly", size: "One single cell", hue: "#6fe9d6", w: 560, h: 560, find: "squid dumpling sea light",
    facts: ["Alone, she stays dark. Packed together, millions of them light up.",
      "Their glow shines down like moonlight, and the squid's dark shape fades away. Scientists think it hides her from hungry fish below."] },
  { id: "penny", name: "Penny", what: "nummulite", kind: "Single cells", sci: "Nummulites gizehensis", home: "A warm sea floor, about fifty million years ago", size: "One single cell, as wide as a coin", hue: "#f6dfa6", w: 560, h: 522, find: "pyramid sea shell camel pancake",
    facts: ["She was one single cell that added new rooms to her shell, round and round.",
      "Millions of shells like hers pressed together and turned to stone. The Great Pyramid is full of them."] },
];
const byId = id => CREATURES.find(c => c.id === id);
const cap = s => s[0].toUpperCase() + s.slice(1);

/* Does a creature match what was typed? Whole words or word starts only, so "ant" does not find "elephant". */
const matches = (c, typed) => {
  const words = [c.name, c.what, c.kind, c.home, c.find, c.sci].join(" ").toLowerCase().split(/[^a-z]+/);
  return typed.toLowerCase().trim().split(/\s+/).filter(Boolean).every(t => words.some(w => w.startsWith(t)));
};

/* The inside of a profile. Each option styles it its own way. */
const bio = c => `
  <h2>${c.name}</h2>
  <p class="what">${cap(c.what)}${c.sci ? ` <i>${c.sci}</i>` : ""}</p>
  ${c.facts.map(f => `<p>${f}</p>`).join("")}
  <dl><div><dt>Lives in</dt><dd>${c.home}</dd></div>${c.size ? `<div><dt>Size</dt><dd>${c.size}</dd></div>` : ""}</dl>
  ${c.video ? `<figure><video controls preload="none" playsinline poster="../../mockup/assets/noodle-poster.jpg" src="../../mockup/assets/noodle-short.mp4"></video><figcaption>Watch: The rice grain that's a tapeworm</figcaption></figure>` : ""}`;

document.querySelectorAll(".logo").forEach(l => l.innerHTML = LOGO);
