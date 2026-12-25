# TeenyTinyology — series bible

Short, calm, cute educational videos (TikTok / YouTube Shorts) about tiny creatures and the animals they live with.
Tagline: *Teeny creatures. Big stories.*

Everything is generated in code: vector art (pycairo), original synthesized music + sound effects (numpy),
narration from ElevenLabs. No stock footage, no sampled audio, no other people's music or characters.

This file is the bible for the **Shorts**. The channel's second format, **Lessons** (landscape whiteboard videos
in `lessons/`, `engine/board.py`), has its own rules: read `docs/lessons.md` before any Lessons work.

## Decisions (locked unless the owner changes them)
| | |
|---|---|
| Name | **TeenyTinyology** — one word, capital T on Teeny and Tiny; handle `@teenytinyology`, hashtag `#TeenyTinyology`. The logo/banner wordmark shows it as "teeny tiny ology" (lowercase, gold "ology"). Renamed from "Teenyology" (Oct 2026) because "Teeny" alone read as "teen" — never use the old name |
| Format | 1080×1920, 30 fps, H.264 + AAC, loudness −14 LUFS (true peak −1.5 dB) |
| Length | whatever the narration needs, usually 45–90 s; never squeeze the voice to hit a length |
| Narrator | ElevenLabs **Miles** (`uk7wwhXdWYHKKZ8KTCVw`), model `eleven_multilingual_v2`, speed 1.0 (Remi was tried in ep. 001 and dropped) |
| Music | the **TeenyTinyology theme** (celesta + marimba, 74 BPM, D major) — `engine/audio/music.py`, shaped by moods |
| SFX | `engine/audio/sfx.py` (pop, boing, gulp, slurp, sparkle, whoosh, …) — the owner loves these, use generously but softly |
| Art style | **illustrated** (ink + watercolor, paper grain) — chosen after ep. 001 comparison. Use `--style illustrated` |
| Captions | soft cream one-line bubbles, peach highlight on the spoken word, centre y=1400 (`scene.CAP_Y`) |
| Font | **Nunito** (rounded, SIL OFL) via `engine/text.py` — alternatives on file: Quicksand, Fredoka, Baloo 2 |
| Brand | Profile picture + YouTube banner in `assets/brand/` (made by `branding/logo.py` `final` and `branding/banner.py` `m1_midnight`). Palette "midnight": navy `#1e2a3a`, cream `#f3ead8`, gold `#f2b84b`. Wordmark font **Outfit** semibold; the "o" of "ology" is a magnifying glass. Channel description in `assets/brand/channel.md` |
| Watermark | small round badge, top-left: navy disc with the gold magnifying-glass "o" and a thin cream keyline — `scene.watermark()`, centre (112, 254), r 52, alpha 0.85. Opt in per episode with `ctx["watermark"] = True`; it rides above the captions and fades with the open/close. `watermark(art=True)` swaps in the profile picture instead. Owner picked the lens mark over the wordmark and over the avatar (e002) |
| End card | the series logo plate (navy pill, "teeny tiny ology" with the lens "o"): `brand_plate()` in `engine/kit.py`, centred in the safe zone at y≈1400. No tagline (owner removed "Teeny creatures. Big stories.") |
| API key | `ELEVENLABS_API_KEY` in `.env` (git-ignored). Never print it, never commit it |

## The cast (permanent names — never rename)
| Name | Species | Look | Personality | File |
|---|---|---|---|---|
| **Mochi** | cat (female) | cream fur, caramel saddle + head cap, sea-green eyes, pink nose over soft whisker pads; lying sphinx pose with forelegs forward, tail curled over the hind paw. Rig (e005 rebuild): torso + haunch + neck are one `Style.silhouette`, the head turns by yaw (3/4 → camera → looking back), `turn`/`lick`/`tongue` for grooming | sleepy, gentle, a bit vain | `characters/mochi.py` |
| **Pip** | flea (+ larva, cocoon) | amber-brown, chubby | curious, cheeky, springy | `characters/pip.py` |
| **Peanut** | ant (a wood ant, genus *Formica*, in e007) | glossy black-brown, big eyes; `jaw` (jaws open / clamp on a grass tip), see-through head (`xray_head` + `draw_brain`, `WILLOW_SPOT`) and belly (`xray_belly`, `BELLY_SPOTS`) | busy, brave | `characters/peanut.py` |
| **Noodle** | tapeworm (*Dipylidium caninum*) | cream segments, tiny face on the scolex | calm, patient, always hungry | `characters/noodle.py` |
| **Plum** | songbird | plum-purple, peach breast, teal wing tips | cheerful, fussy about feathers | `characters/plum.py` |
| **Pickle** | field cricket (female) | leafy green, olive folded wings, very long antennae, egg-laying spike | calm, careful, a little shy; doesn't chirp (only males do) | `characters/pickle.py` |
| **Pixie** | mayfly (female; + nymph) | pale honey body, brown bands, glassy wings, three tail threads | delicate, dreamy | `characters/pixie.py` |
| **Doodle** | horsehair worm (male) | long glossy dark-brown string, pale head tip, forked tail | quiet, determined traveller | `characters/doodle.py` |
| **Roly** | tongue-eating isopod (*Cymothoa exigua*) | tan vaulted shell, 7 pairs of hooked legs, two pairs of widely separated antennae, dark eyes | calm, settled, unhurried — finds one place and stays | `characters/roly.py` |
| **Mango** | spotted rose snapper (*Lutjanus guttatus*) | rose flanks with rows of silvery-blue dots, yellow belly, one dark blotch high on the back | placid, completely unbothered; keeps eating | `characters/mango.py` |
| **Biscuit** | dog (male) | honey-tan fur (also around the eyes), chocolate floppy ears, cream muzzle and belly, toed paws, teal collar with a gold tag; lying pose + curled-up nap (`draw_curled`) + chest x-ray (`draw_chest`: lung, heart, pulmonary artery) | happy, sun-loving, a bit lazy | `characters/biscuit.py` |
| **Poppy** | mosquito (female — only females bite) | slate-grey with cream bands, banded legs, glassy wings, long proboscis, thin lightly-haired antennae; belly swells red when fed | busy, businesslike | `characters/poppy.py` |
| **Dilly** | dog heartworm (*Dirofilaria immitis*, female; + larva, microfilariae) | smooth pearly white-pink thread, no segments, blunt head with a tiny face, blunt tail (the male's is a corkscrew) | curious, patient traveller | `characters/dilly.py` |
| **Kiwi** | shore crab / European green crab (*Carcinus maenas*, male) | moss-green shell with pale speckle, five teeth each side behind the eyes, three lobes between them, eyes on stalks, yellow-olive belly, burnt-orange claw tips; `draw` (front view, `raise_`/`pinch`/`claw` size, `sac` callback under the shell, `xray`), `draw_underside` (`flap` 0 = narrow male tail flap → 1 = wide female shape, `lift`, `under` callback) | easy-going, proud of his shell, becomes a doting carer | `characters/kiwi.py` |
| **Toffee** | parasitic barnacle (*Sacculina carcini*, female; + larva, kentrogon, roots, sac, hatchlings; unnamed dwarf males) | cream-brown oval sac with the mantle opening (and her tiny face) at the far end from the stalk; toffee-coloured bean-shaped larva with one dark eye; pink-cream roots | patient, quiet, makes herself at home | `characters/toffee.py` |
| **Sprout** | hummingbird (rufous-tailed hummingbird, *Amazilia tzacatl*, male) | glittering emerald head and throat (tiny scale feathers), grey lower breast, whitish vent, slightly forked chestnut tail with dusky tips, long narrow dark wings, small dark eye, long straight red bill with a black tip; `draw` hover (upright, wing blur) or perched; `nostril()` / `bill_tip()` world points | zippy, always in a hurry, a bit of a show-off | `characters/sprout.py` |
| **Sprinkle** | hummingbird flower mite (*Proctolaelaps kirmsei*, female; + eggs) | pale-honey oval under one back shield with paired fine hairs, eight slim jointed legs from the front half, front pair held forward as feelers, small pointed mouthparts; two tiny dot eyes (owner kept them, e006 — real ones are eyeless); main view `draw_top` (from above), side view `draw` (run / tuck) | tiny, plucky, a determined little traveller | `characters/sprinkle.py` |
| **Willow** | lancet liver fluke (*Dicrocoelium dendriticum*; "she", both male and female like Roly; + cyst, tailed swimmer, slime ball, egg) | blush-peach, see-through flatworm shaped like a willow leaf, pointed at both ends, a small sucker at the front tip; `draw(grown=0)` young (short, plump: the one beside the ant's brain) .. `grown=1` adult (long lancet, leaf-vein lines in the back half); her face reads upright when she is posed head-up | calm, patient, quietly in charge | `characters/willow.py` |
| **Clover** | cow (female, Hereford-type) | chestnut-red coat, white face, chest, belly, socks and tail tuft, pink muzzle, small cream horns, ears held out sideways, yellow ear tag; `draw` standing (`graze` 0 head up .. 1 muzzle at the grass, `mouth`, `tongue`), `draw_head` close-up, `draw_liver` x-ray (liver, bile ducts `DUCTS`, gall bladder) | peaceful, slow, thinks mostly about grass | `characters/clover.py` |
| **Button** | land snail (a white banded heath snail) | chalk-white round shell with cocoa bands that follow the coil, oat-grey body, eyes on the tips of the two long tentacles; breathing hole on her side under the shell's edge (`pore`, `out` callback, `PORE`): slime balls squeeze out THERE, never near the face (owner, e007: it read as coming from the mouth) | slow, mild, never in a hurry | `characters/button.py` |
| **Crumb** | house mouse (*Mus musculus*, female) | soft grey-brown back, cream belly and chin, big round pink-lined ears at the back of the head, black bead eyes, twitchy pink nose + whiskers, pink hands and long hind feet, long thin pink tail; `draw` side view (`walking`, `sniff`, `lift` nose up/down, `ear`, `tail`), x-ray head (`brain` callback, `BRAIN` sits behind the eye; the near ear ghosts out), `to_world` | brave, nosy, a bit too relaxed | `characters/crumb.py` |
| **Cashew** | *Toxoplasma gondii* (single-celled parasite, "she"; + tissue cyst, oocyst, dividing pair) | pale lilac crescent like a cashew nut: rounded back, pointed front with a small darker cap, round nucleus behind the middle, tiny face near the front; `draw_cyst` (round sac packed with small crescents, Cashew in the middle), `draw_oocyst` (hard shell; ready = two sacs of four), `draw_pair` (two daughters form inside, then part). Owner rejected the name "Bean" (e008) | curious, quiet, unhurried | `characters/cashew.py` |
| **Teddy** | tardigrade / water bear (*Milnesium tardigradum*, female) | the classic water-bear look (owner, e009, from a reference; a see-through tube design was rejected): chunky fleshy peach-pink body of thick rounded rolls with deep creases, big dome head, short round tube mouth pointing forward (lip + six little plates inside), two small dark eyes, no smile; eight chunky stub legs (4th pair at the rear, pointing back) with long thin curved claws; `draw(tun=0..1)` dries her into a short wrinkled brown barrel (head, mouth, legs pulled in) and back; `draw_eggs` (eggs inside her shed skin) | calm, patient, unhurried: she waits things out | `characters/teddy.py` |
| **Pepper** | brine shrimp (*Artemia parthenogenetica*, female) | almost see-through blue-green body with a green gut line, turning red with orange fat drops (`red` 0..1); swims belly-up, eleven leafy legs waving above her, two dark eyes on stalks, egg pouch behind the legs, thin ringed tail end with a fork; `inside` callback + `INSIDE`, `to_world`, `MOUTH` | busy, cheerful, always eating | `characters/pepper.py` |
| **Tilly** | flamingo tapeworm (*Flamingolepis liguloides*, "she", really both; + egg, larva, resting young) | butter-yellow: a long flat ribbon of very short, wide segments, thin neck, small round head with four suckers and a crown of eight slim hooks ON TOP of the face (owner, e010: side hooks made the face look like it was on the back of her head), so pose her head-up. Keep her at true size in her hosts (`IN_PEPPER`, `lychee.TILLY_SIZE`) and show the face through `kit.lens` | patient, cosy, a good planner | `characters/tilly.py` |
| **Lychee** (say LEE-chee; `voice.SAY` respells it for the narrator) | flamingo (greater flamingo, *Phoenicopterus roseus*, male) | pale pink, rose-red wing coverts, black flight feathers, long pink legs and neck, bent pink bill with a black tip, pale yellow eye; `feed` 0 head up .. 1 head down and upside down, `step` walk, `tuck` one leg up, `pink` 0 pale .. 1, `belly` x-ray with `GUT`; `bill_tip`, `head_world`; `draw_head` = close-up of the head upside down at work (`head_point`, `GAPE`) | elegant, a little dreamy | `characters/lychee.py` |
| **Basil** | Pacific chorus frog (*Pseudacris regilla*, male; + tadpole) | leaf-green back, cream belly, dark stripe from the nostril through the golden eye to the shoulder, round toe pads, two EXTRA paler back legs (six legs in all); `draw` side view (`leap`), `draw_top` from above (the view where all the legs can be counted; `kick` = swimming stroke, `missing` = another frog without one leg), `draw_tadpole` bronze-brown with a see-through tail fin (`legs`, `extra`, `green`, `BUD`) | cheerful, bouncy, never gives up | `characters/basil.py` |
| **Fig** | flatworm (*Ribeiroia ondatrae*, "she", really both; + resting stage in a thin coat, egg, hatchling, unnamed ram's horn snail) | fig-pink, flat, widest at the front, two plum zigzag rows of grains, a sucker at the front and one past the middle, one plain tail as a swimmer; pose her head-up. Draw her at true size (`IN_BASIL`) and show the face through `kit.lens` | quiet, determined, in no hurry once settled | `characters/fig.py` |
| **Hazel** | great blue heron (*Ardea herodias*, female) | slate-blue back and wings, pale face, black band into a long plume, rusty-grey neck with dark streaks, shaggy breast plumes, red-brown thighs, dull yellow dagger beak, yellow eye; `draw` (`coil` neck pulled back, `strike`, `step`, `gulp`, `hold` callback in the beak, `belly` x-ray with `STOMACH`), `bill_tip`, `head_world` | patient, dignified, very good at waiting | `characters/hazel.py` |
| **Maple** | reindeer (Eurasian tundra reindeer, *Rangifer tarandus tarandus*, female) | soft brown coat, cream mane down the neck, pale rings round the eyes and above the wide hooves, furry nose, slim curved antlers (females have them too); `winter` 0 dark short summer coat .. 1 pale thick one, `graze`, `nod` (the two halves of a sneeze), `stamp`, nose cutaway (`cut`, `AIRWAY`, `POUCH`), `head_world` | patient, sturdy, a bit of a sneezer | `characters/maple.py` |
| **Truffle** | reindeer nose bot fly (*Cephenemyia trompe*, female; + newborn, full-grown young, case) | the grown fly is round and furry like a bumblebee, yellow-orange with a dark band and a rusty tail; `draw_larva(grown=0..1)` pale slim speck → plump cream young with two small hooks; `draw_pupa` dark hard case. Use `mouth=False` for the grown fly: she has no working mouth | cosy, patient, curious | `characters/truffle.py` |
| **Nacho** | bacterium from between a dog's toes (*Pseudomonas*, "she") | plump tortilla-gold rod with round ends, rosy cheeks, one fine tail that spins; `draw_whiff` ribbons of smell, `draw_chip`. Yeast cells beside her are drawn BIGGER than she is | warm, easy-going, loves a damp corner | `characters/nacho.py` |
| **Waffle** | ear mite (*Otodectes cynotis*, female; + egg, six-legged young) | milk-white oval body with fine ridges, honey-brown legs: two thick pairs forward with tiny wine-glass suckers, the third pair trailing two very long hairs, the fourth pair very short; `draw` from above, `draw_egg` | homely, busy, no idea she is a bother | `characters/waffle.py` |
| **Olive** | brown-throated three-toed sloth (*Bradypus variegatus*, female) | shaggy grey-brown hair washed with green (`green` 0..1.25), small round head, cream face with a dark stripe out from each eye, a mouth that always looks like a smile, three long claws on every hand and foot; draw `part="far"`, then the trunk at `TRUNK_X`, then `"near"`; `sit` on the ground. Never show her licking or eating her fur: nobody has seen it | unhurried, gentle, permanently pleased | `characters/olive.py` |
| **Dusty** | sloth moth (*Cryptoses choloepi*, female; + egg, caterpillar, sloth pellets) | slim straw-brown moth with streaked narrow forewings, fluffy ochre collar, long fine feelers, big dark eyes; folded she looks like a splinter of straw; `open_`, `beat` | light on her feet, a little shy, very punctual | `characters/dusty.py` |
| **Muffin** | calf (female, Clover's calf) | fluffy chestnut-red coat, white face, belly, socks and tail tuft, pink nose, a curl between the ears, long knobbly legs; same `s` scale family as Clover (0.86 to Clover's 0.98); `graze`, `reach`, `grown`, `belly` x-ray with `draw_stomach` (one stomach, four chambers; `size` newborn → months later) | wobbly, hungry, licks everything | `characters/muffin.py` |
| **Pesto** | grass-digesting bacterium (*Ruminococcus flavefaciens*, "she") | round pesto-yellow ball with a coat of tiny green threads; no tail, cannot swim: she drifts, sticks and divides, her daughters stay beside her in a chain (`friends`); `draw_fibre` (grass or hay strand with `bites`), `draw_sugar`, `draw_acid`, `draw_rod` (other bacteria) | cheerful, clingy, always hungry | `characters/pesto.py` |
| **Walnut** | thirteen-lined ground squirrel (*Ictidomys tridecemlineatus*, female) | slim long body, short legs, small low ears, thin modest tail; seven dark bands with pale spots and six thin pale lines along the back, tan flanks, cream belly; `fat` 0 spring .. 1.5 autumn, `draw_back` from above (the lines can be counted). Lives in a grassland burrow, never in a tree | watchful, neat, a deep sleeper | `characters/walnut.py` |
| **Popcorn** | urea-splitting gut bacterium (*Alistipes*, "she") | plump rod with round ends, cream with buttery gold patches, softly bumpy outline, rosy cheeks; no tail: she drifts. Nitrogen is always drawn blue | warm, thrifty, wastes nothing | `characters/popcorn.py` |
| **Ziggy** | zebra foal (plains zebra, *Equus quagga*, male) | cream coat with soft BROWN stripes, fuzzy upright mane running on along his back, long knobbly legs, dark velvet muzzle; the same jointed rig draws a grown zebra (`draw_mother`) and a plain bay horse (`draw_horse`, `coat` = cloths), both unnamed | springy, curious, easily surprised | `characters/ziggy.py` |
| **Mustard** | horsefly (band-eyed brown horsefly, *Tabanus bromius*, female: only females bite) | stout mustard-brown body with dark bands, huge green eyes with one wine-red band, short thick antennae, one pair of clear wings. Tiny beside an animal (scale 0.03-0.06): show her face through `kit.lens` | bold, hungry, a poor judge of stripes | `characters/mustard.py` |
| **Coconut** | wedge-capped capuchin monkey (*Cebus olivaceus*, male) | brown coat, cream shoulders and face, bare pinkish face with amber-brown eyes, dark wedge cap pointing to the brow, dark hands and feet, long furry tail with a dark curled tip; sit / walk / rub / sleep poses, `wet` fur, group mates `MATE_A/B/C`. Keep `yaw` under 1.1; never a human pose or smile | calm, clever, a bit vain about his fur | `characters/coconut.py` |
| **Licorice** | millipede (*Orthoporus dorsovittatus*, female) | glossy blue-black, about 55 rings with copper seams, two pairs of red-brown legs on most rings moving in waves, short bent feelers; `curl` 0 walking .. 1 flat spiral, `ooze` | slow, polite, best left alone | `characters/licorice.py` |
| **Dumpling** | Hawaiian bobtail squid (*Euprymna scolopes*, "she", about 3 cm; + hatchling) | plump round body, red-brown and gold spots over pale pearly skin, two clear paddle fins, big gold-ringed dark eyes, eight short arms; views from the side, in the sand (`draw_front`), from below (`draw_below`) and the light pocket cut open (`draw_pocket`). Her real mouth is hidden: the smile is a skin crease | calm, tidy, a night owl | `characters/dumpling.py` |
| **Twinkle** | glowing bacterium (*Vibrio fischeri*, "she") | fat little bent rod, dusky sea-blue when dark, bright blue-green when she glows (`glow`), a tuft of four fine tails at one end. A packed crowd is never dark, a lone one never glows | shy on her own, shines in company | `characters/twinkle.py` |
| **Pancake** | dromedary camel (*Camelus dromedarius*, female) | sandy coat, shaggier and darker on the one hump, long dipping neck, split upper lip, slit nostrils, double lashes, knobbly knees, broad two-toed feet; she paces (both legs of one side together). No saddle or harness | calm, dignified, always chewing | `characters/pancake.py` |
| **Penny** | nummulite (*Nummulites gizehensis*, "she": one single cell, extinct) | flat round cream shell like a coin, lens-shaped from the side, tiny face on the flat side; cut open it is a tight flat spiral of many tiny rooms (`cut`), fine threads from the rim (`threads`). Never drawn like a snail: no opening, foot or feelers | quiet, patient, proud of her many rooms | `characters/penny.py` |
| **Barley** | grey wolf (*Canis lupus*, male) | grizzled buff-grey with a dark saddle and cape, pale cheeks, chest and legs, small slanted amber eyes, long muzzle, long legs, narrow chest, big feet, straight bushy tail hanging down with a dark tip (never curled: he is not a dog); `coat` and `pup` draw the rest of the pack, unnamed, no two alike | quiet, watchful, steps off on his own | `characters/barley.py` |
| **Pretzel** | spotted salamander (*Ambystoma maculatum*, female; + egg, baby, hatchling) | near-black wet skin, two uneven rows of round yellow spots, orange ones on the head, slate belly, long upturned mouth, FOUR toes in front and FIVE behind, long round tail; `draw`, `draw_top`, `draw_baby` (`age`). The baby is never green | steady, curious, unbothered by rain | `characters/pretzel.py` |
| **Matcha** | green alga (*Oophila amblystomatis*, "she": one single cell) | round leaf-green cell with a thin clear coat and two equal threads at the front; `divide`, `light`, `stress`. Never called a plant; she never glows | sunny, sociable, always dividing | `characters/matcha.py` |
| **Papaya** | hoopoe (Eurasian hoopoe, *Upupa epops*, female; + eggs, chicks, her mate) | cinnamon-orange head and breast, fan crest with black tips (`crest`), long thin down-curved beak, black-and-cream barred wings, black tail with one white band; `POSES`, `walk`, `fly`, `draw_egg` (`k` pale blue .. greenish brown), `draw_chick`. Brown means her nesting oil; she needs a pale, warm room behind her | house-proud, calm, untroubled by the smell | `characters/papaya.py` |
| **Cheddar** | bacterium from the hoopoe's smelly oil (*Enterococcus faecalis*, "she") | plump cheddar-orange oval with a thick pale rim, nearly always with a sister stuck to her left side; no tail, no hairs: she drifts; `glow` = light rim for wide shots | cosy, friendly, a good house guest | `characters/cheddar.py` |
| **Sherbet** | coral polyp (*Acropora millepora*, "she": one of thousands that build one branching coral) | soft see-through body, ring of TWELVE round-tipped tentacles, one mouth in the middle of the flat top (her smile IS that mouth), white stone cup. Two separate colours: `algae` = golden-brown grain inside her, `pigment` = her own pink / purple / blue / green; both 0 = clear, white stone shows, still alive. `draw_branch`, `draw_colony`, `draw_cut`, `draw_tissue` | gentle, hospitable, never moves house | `characters/sherbet.py` |
| **Butter** | golden-brown alga (genus *Cladocopium*, "she": one single cell) | round amber cell, one lobed golden-brown body along the edge, pale middle with her face; NO threads inside the coral (`swimmer` is the free form). Never green, never called a plant, she never glows | warm, generous, loves the sun | `characters/butter.py` |
| **Chestnut** | eastern screech owl (*Megascops asio*, reddish-brown, female) | bark-brown with rust streaks, big round head with ragged ear tufts, pale V over big yellow eyes, dull green-grey beak, pale face ringed dark, feathered legs; `draw` (perched: `head` offset, `yaw`, `pitch`, `roll`, `tuft`, `gape`, `back`/`hold` callbacks at the beak tip), `fly` (`beat`, `glide`, `feet` stretched to grab), `beak_world`. 425 units tall, 1 unit = 0.5 mm. Never bend her head below her chest from the front: she looks headless | watchful, practical, hard to surprise | `characters/chestnut.py` |
| **Mallow** | eastern screech owl chick (female; + four weeks old) | round ball of white down, eyes shut, one curl on her crown, pink-lined beak; `draw` (`gape` with `pitch` about -0.45, `reach`, `hunch`, `curl=False` + `seed` = her brothers and sisters), `draw_grown` / `fly_grown` (grey-brown, barred, yellow eyes, keeps the curl) | sleepy, hungry, cosy | `characters/mallow.py` |
| **Ramen** | Texas blind snake (*Rena dulcis*, male) | looks like a shiny earthworm: pinkish brown, the same thickness from head to tail, blunt at both ends with one tiny tail spine, smooth scale rows (no rings), two small dark eye dots; `draw` along any points, `wave`, `coil_on` (round her beak), `other` = colour of another snake. 400 long, half-thickness 4.5 on Chestnut's scale | wriggly, easily startled, at home in a mess | `characters/ramen.py` |
| **Chili** | acacia ant (*Crematogaster mimosae*, female worker; + eggs, legless grubs, bare pupae) | reddish-brown head and thorax, two spines on the back of the thorax, a two-segment waist whose round second knot joins the TOP of a glossy near-black HEART-SHAPED gaster (soft round heart: notch at the waist, ROUND tip, never a pointed spade; the waist plugs into its front edge, the near hind leg tucks behind it, owner e036), elbowed antennae with a club, small toothed jaws, a determined little brow; 3.5 mm (`LENGTH_MM`, shared ant scale `UNITS_PER_MM` = 80 per mm at s = 1, same as Nugget); `draw` (`walk` planted tripod gait, `alarm` gaster flipped up over her back + jaws open, `bite` head down and jaws clamped on skin, `carry`, `mirror` set per shot), `mandible_world`, `draw_small` / `draw_swarm` (sisters along a path of world points, density per 100 px) / `draw_swarm_area`, `draw_egg` / `draw_larva` / `draw_pupa` / `draw_brood`. Lives in the whistling thorn's swollen bulbs (`characters/whistling_thorn.draw_thorn`, `ANT_K` for true size) | fierce for her size, house-proud, a loyal guard: "Touch my tree and you'll hear about it." | `characters/chili.py` |
| **Nugget** | big-headed ant (*Pheidole megacephala*, female MAJOR worker; + unnamed minor workers) | light amber-brown, gaster a little darker; a huge head, far bigger than her body, with a dent at the back and a line down the middle (heart-shaped from above), big blunt jaws, small eye low on the face, short first antenna segment and a 3-segment club; rounded thorax hump, two short spines, a two-segment waist, a plain oval gaster joined at its front (she can't flip it up like Chili); 3.4 mm, minors 2 mm (`LENGTH_MM`, `MINOR_MM`, same `UNITS_PER_MM` rig as Chili, so draw both at one s for true size); `draw` (`walk`, `alarm`, `bite`, `carry` "egg" / "larva" / "pupa"), `draw_minor`, `draw_minors` (a crowd along a path or over an area: the minors do most of the fighting), `draw_chamber` (soil cut open with one nest room; she lives underground, never in the thorns), `mandible_world` | cheerful, sturdy, completely unaware of the trouble she causes: "New place! Lovely soil. Who's hungry?" | `characters/nugget.py` |
| **Whiskey** | lioness (African lion, *Panthera leo*, female, Ol Pejeta, Kenya) | sleek plain golden-tawny coat, cream chin, throat, belly and inner legs, NO mane; round ears with black backs; long tail with a black tuft; a big heavy head with a long flat nose bridge, broad dark-tipped nose, deep square chin and full whisker pads on a thick visible neck; amber eyes with round pupils, a pale patch under each, dark rims; broad pink-brown nose, black rim round the mouth, a dark spot where the whisker rows start; long low body, deep chest, thick forelegs, big round paws (claws never shown), a loose belly flap. `draw` side view (`walk` in local units, `settle`, `crouch` 0..1 = the ambush crouch, with `walk` = the stalk, shoulder blades up; `run` = gallop phase, 0 stretched out in the air; `sit`, `lie` 0..1; `turn` 0 profile .. 1 face to camera; `yawn`, `blink`, `look`, `ear`/`ear2`, `tail`, `swish`, `flick`, `breathe`; `coat` "whiskey" "sand" "honey" "dusk" + `seed` (nick in one ear) + `size` = the other lionesses of her pride, unnamed), `draw_head` close-up, `head_world`, `foot_world`. The head is drawn from outlines in three views (profile, three-quarter, front); `turn` < 0.25 is a TRUE profile with one eye (every body pose), the three-quarter (`turn` 0.5) only when she looks at the camera. Profile: a long deep wedge (length ≈ 1.75 × depth at the eye), straight top line, eye high and 57% back from the nose with a dark line running forward from it, small low ears, long mouth line to below the eye; head, neck and trunk are ONE silhouette; the jaw hinges below the eye for the yawn. `ZIGGY_K` = 1.11 (her s beside Ziggy at s = 1). Never show blood or prey. Keep her in TRUE PROFILE (one eye; owner e036: two eyes on a profile head looked wrong); no camera-facing view yet | patient, sleek, a quiet planner: she waits for the right moment | `characters/whiskey.py` |
| **Clementine** | chimpanzee (eastern chimpanzee, *Pan troglodytes schweinfurthii*, adult female, Mahale, Tanzania) | near-black fine hair, warm brown bare face with a heavy brow, long flat upper lip, short pale chin hairs, big round ears, amber-brown eyes, long hands; `draw` full body (`pose` "sit" / "walk" on her knuckles, `STRIDE` = body units per walk cycle, `unwell` 0..1, `feed` + `mouth` / `leaf_out` / `fold` / `off` = a leaf going in between her lips, `item` + `grip` = something else in her fingers, `head_dip`), `draw_front` / `draw_profile` head only, `leaf` (`fold` 0 flat .. 1 accordion; `plain` = smooth food leaf), `to_world`, `GUT`. True profile, one eye; never a human pose or smile | steady, sensible, knows what helps | `characters/clementine.py` |
| **Ziti** | nodule worm (*Oesophagostomum stephanostomum*, male; + young worms) | plain cream-white thread about 2 cm long, blunt head with a tiny face, a small fan at the tail end (males have it); `draw` along points HEAD FIRST (`hold` = mouth pressed to the gut wall, `mood`, `seed` = other worms), `wave`, `draw_young`. Lives in the large intestine: smooth wall, no villi | easy-going, clingy, takes things as they come | `characters/ziti.py` |
| **Bagel** | king penguin (*Aptenodytes patagonicus*, male, sub-Antarctic beach) | traced from photos: silver-grey back, navy-black flippers, black head with an orange ear patch and orange throat, cream belly behind a dark side stripe, long slim beak with a coral plate, scaly dark feet, stiff short tail; about 90 cm (1100 units, 0.8 mm each); `draw` (`bend` + `nod` bend the body, `tuck` folds the neck in, `reach(target, turn)` solves all three for a beak position, `food` = something between the open jaws, `gape`, `walk` + `STRIDE`, `egg` / `fold` = the belly fold over the egg on his feet, `on_feet` callback for the chick, `belly` x-ray callback with `STOMACH`, `swim`, `seed` = colony mates and mum), `draw_egg` (pear-shaped, pale green-white; `crack`, `half`), `world`. No nest; true profile, one eye | steady, patient, a careful dad | `characters/bagel.py` |
| **Puff** | king penguin chick, just hatched ("she") | small dark head, short beak with a pale egg tooth, thin wobbly neck, heavy belly, charcoal skin showing through short sparse silvery down (never the fluffy brown coat: that comes later); `draw` (`gape`, `reach`, `pitch`, `full`, `wet`, `gulp` = a bite sliding down the neck), `mouth_world`. On Bagel's scale at 0.95 | wobbly, loud, hungry | `characters/puff.py` |
| **Tater** | stomach bacterium (species not named in the studies, "she") | plump violet rod with a thick pale rim, a tangle of DNA, short fine hairs, tiny face; no tail: she drifts; `munch`, `divide`, `sleepy`, `pale` (= dead), `face=False` for the others; `draw_spheniscin` = the germ-fighting protein, a gold folded ribbon with three bridges, drawn far too big | cheerful, greedy, loves leftovers | `characters/tater.py` |

The full drawing parameters of Walnut .. Butter (e019–e034) are in each episode's `cast_rows.md` and module docstring.
Twelve episodes the owner decided not to publish were deleted (2026-12-19); their code is only in the git history (commit b5e8fef) and their characters stay in the cast.
Numbers follow the upload order: e013 calf, e014 zebra, e015 catnip, e016 monkey (renumbered 2026-12-19).

New characters get a short, cute name in the same spirit (Biscuit, Toffee, Bean, Poppy, Button, Kiwi…) and are
added with the `new-character` skill. Every character draws through a `Style` (`engine/style.py`) so it works in all
three looks; the `real` style may switch to anatomically correct drawings and has no cartoon faces.
A character that bends (a neck turning, a body curling) draws its overlapping body parts with `st.silhouette(c, [paths…])`:
one outline around the union, one continuous fill. Stacked separately outlined ovals read as "a pile of lumps" and
can't move (owner, Mochi rebuild, e005).
Not cast members, but shared art: `characters/person.py` (the vet / any person: `draw_head`, `draw_body`, `draw_hand`, a kneeling little girl `draw_child` with `hug` / `scratch` and a `front` callback for what she hugs; nobody in
particular), `mochi.draw_sit` (sitting, scratching an ear), `biscuit.draw_pads` and `draw_step` (paw close-ups),
`clover.draw_rumen` (the rumen fills her LEFT side: mirror her so she faces the viewer's left).
Also made for the dropped e036 (ants and lions, deleted 2026-12-23, never committed): `characters/elephant.py` (an African savanna elephant cow, nobody in particular: `walk`, `reach` + `branch`, `pull` + `chew`, `flinch` + `shake` after ant bites, `push` a tree over; `trunk_line_world` / `trunk_width(u)` for ants climbing the trunk; `ZIGGY_K` = 2.03) and `characters/buffalo.py` (an African buffalo, a bull by default: boss over the forehead, horns down past the hanging fringed ear then up to a free tip; `bull=False` a cow, `seed` herd mates; `walk`, `graze` + `chew`, `alert`, `defend` + `hook` + `stamp`; `ZIGGY_K` = 1.56; never in contact with a lion on screen). Their model-sheet cells live in `characters/cells/`. The whistling-thorn tree (`draw_tree` with `broken`, `draw_stand`, `draw_thorn` close-up cut open with the ants inside) is `characters/whistling_thorn.py`.
Also shared art, still inside its episode (move it to `characters/` when a second episode needs it): a walking, rolling
full-body Mochi in `episodes/e015_catnip/art.py`, and the cougar of the deleted wolf episode (git history: `git show b5e8fef:episodes/e031_wolf_leader/cougar.py`).
Roly is a **protandrous hermaphrodite**: `roly.draw(..., female=False)` is the smaller male stage, and the
same character becomes the larger female. She is an **isopod, not a louse** — never call her one.

## Narration rules
- Write for the ear: short sentences, one idea each, ~140–150 words per minute.
- Avoid monotony: vary sentence length, use a hook, a turn ("There's just one problem.") and
  short beats ("Waiting."). Calm documentary tone — never childish ("grew and grew", "secret passenger").
- **No questions in the narration** (owner, e008): no rhetorical questions ("So why…?", "And people?"), no closing
  that turns to the viewer ("was that really you?"). Open science becomes a statement ("…is still a mystery").
- Never have the narrator *say* a sound (splash, crunch, gulp, pop, buzz, boing…) — the sound effect does it.
  Silent beat: `Line(id, "", pause, sfx="splash")`.
- Every sound effect lives in the script module's `SFX` list, anchored to a word
  (`(line_id, word, effect, gain, offset)`), so the narration preview and the final video sound identical.
- Characters are introduced as "This is <Name>. <She/He>'s a <species>…" (owner preference).
- **The owner approves the narration by ear before any video work** — always send a voice+music preview MP3.
- Each script `Line` is synthesised separately (neighbouring lines passed as context) with an explicit `pause` after it:
  0.4–0.6 s normally, 0.8–1.0 s after a key fact or a joke, 0.3 s inside rhythmic beats ("Itch… lick… gulp!").
- Open with a hook in the first 2 seconds; end with the cycle/tagline. Name characters early and often.
- Facts must be checked against reliable sources and listed in the episode's `facts.md`; when unsure, soften ("scientists think…").
- Captions come from the ElevenLabs word timestamps automatically — never hand-time them.

## UI / UX rules (always — every frame is viewed on a phone, sound often off)
- **Centre the composition** (owner, e008): the main subject, labels and captions sit on the frame's centre line
  (x 540), not leaning to the top-left. Don't shift things away from the app icons "to be safe".
- Safe zones (1080×1920): keep text and key action inside **x 60–1020, y 200–1460**, and never under the app's
  real UI: the right rail (x > 930, y 700–1520), the bottom (y > 1520: username, description, progress bar) and the
  top bar (y < 170). Captions are centred at x 540 (`scene.CAP_X`), bubble at most 770 px wide (`scene.CAP_MAX_W`) so it ends before the rail.
- Scenes are drawn with `scene.STAGE_LIFT` (170 px up) so characters stand above the captions; backgrounds are taller
  than the frame (`backgrounds.HH`) so nothing runs out at the bottom. Full-screen cards (diagrams) undo the lift.
- Captions: one line, never overlapping each other or a label; they carry the story with the sound off.
- Text UI is soft and gentle: cream bubbles with diffuse shadows (`scene.soft_bubble`, `tag`, `label`), warm dark
  ink, rounded font. No hard borders, no black boxes. Labels ≥ 34 px, captions 50 px.
- Frame 0 is the thumbnail: open on a hook card/teaser, music from the first frame, voice within ~1.5 s.
- Check every new layout with `judge_kit` safe-zone overlays.

## Animation rules ("really cute")
- Everything alive moves: blinking every 2–4 s, breathing, idle sway, antenna wiggle.
- Anticipation before big moves, squash & stretch on landings (`core.squash`), ease everything (`ease`, `back_out`).
- Tie sound effects and motion to word timestamps (`cue.word("gulp")`).
- One clear subject per moment; name-tags (`scene.tag`) the first time a character appears.
- Transitions: 0.45 s crossfade by default, iris into "inside the body" shots.

## Project layout
```
engine/          core.py (math/geometry/text) · style.py (3 looks) · scene.py (timeline, captions, tags)
                 render.py (stills, contact sheets, MP4) · voice.py (ElevenLabs + timing)
                 audio/ music.py (theme) · sfx.py · mix.py (ducking, loudness) · common.py
                 kit.py (shared Shorts blocks: cameras, lens, parchment cards, end-card plate, worm paths, episode audio mix)
                 ep.py (one command per stage) · checks.py (automatic pre-judge checks)
                 board.py (Lessons whiteboard) · judge_kit.py / lesson_kit.py (review packets)
characters/      one module per cast member + model_sheet.py
episodes/eNNN_slug/ idea.md · facts.md · script.py · episode.py · approvals.json · voice_cache/ · review/ · out/
lessons/lNNN_slug/  plan.md · facts.md · script.py · lesson.py · voice_cache/ · out/   (bake_* = engine tests)
.claude/skills/  new-episode · new-character · new-lesson      .claude/agents/  video-judge · lesson-judge
for-review/      copies for the owner to watch (git-ignored)
tests/           old experiments (not used by episodes)
```

## Commands (run from the project root with the project venv)
Setup on a new machine: `python -m venv .venv && .venv/Scripts/python -m pip install -r requirements.txt`, then copy
`.env.example` to `.env` and add the ElevenLabs key.
```
.venv/Scripts/python -m characters.model_sheet review.png [--only mochi,pip]
.venv/Scripts/python -m engine.ep status [e006]          # where every episode is, and the next step
.venv/Scripts/python -m engine.ep new 6 slug-words       # scaffold an episode + its for-review/ folders
.venv/Scripts/python -m engine.ep preview e006           # narration preview -> for-review/<pkg>/2_narration/eNNN_narration_vN.mp3
.venv/Scripts/python -m engine.ep look e006              # look frames -> for-review/<pkg>/3_look_frames/
.venv/Scripts/python -m engine.ep stills e006            # storyboard stills + contact sheet
.venv/Scripts/python -m engine.ep check e006             # automatic checks -> episodes/<pkg>/review/checks.md
.venv/Scripts/python -m engine.ep render e006            # MP4 + QA sheet, then the automatic checks
.venv/Scripts/python -m engine.ep judge-kit e006         # packet for the video-judge agent
.venv/Scripts/python -m engine.ep final e006             # deliverables -> for-review/<pkg>/4_final/
.venv/Scripts/python -m engine.ep approve e006 narration "note"   # record an owner approval (script|narration|look|final)
.venv/Scripts/python -m engine.ep review                 # the owner's review page, http://localhost:8765 (Shorts + Lessons);
                                                         # the owner also starts and continues Claude runs from it
.venv/Scripts/python -m engine.ep feedback e006          # the owner's open comments from the review page (lessons: l002)
.venv/Scripts/python -m engine.ep resolve e006 7 "what was done"   # close comment #7; the owner sees the reply
```
`--style` defaults to `illustrated`. `python -m episodes.<pkg>.episode stills|look|render|captions|check` still works.
Shared building blocks live in `engine/kit.py`. Import them from there, never from another episode. When a helper
shows up in a second episode, move it into `engine/kit.py`.
The owner reviews files in `for-review/` at the project root (git-ignored), on the **review page**
(`python -m engine.ep review`, computer browser only). It shows every stage folder as a tab with players, timestamped
and per-line comments, and an Approve button per gate. When asking for feedback, put the files in `for-review/` and
give a deep link, e.g. `http://localhost:8765/#e006/2_narration` or `#l002/3_board`, plus the full file path as a
fallback. (The owner can't open chat attachments or other app folders.) Before every iteration, read the owner's
comments (`engine.ep feedback <ep>`, stored in `<episodes|lessons>/<pkg>/feedback.json`). Close each one you address
with `engine.ep resolve <ep> <id> "what was done"`. Approvals clicked on the page land in `approvals.json`; check
`engine.ep status <ep>` rather than assuming a gate is approved.

**Runs started from the page** (`engine/agent.py`): the owner can write a **New idea** (Short or Lesson) and press
Start, or press **Continue** on a project (optionally approving the current gate and adding a note). The server then
runs Claude Code headless (`claude -p … --permission-mode dontAsk`, project Python / file tools / web research
allowed, git commit/push/reset/checkout denied), one run at a time, with a live log on the page. Ideas are kept in
`docs/ideas.json`; run logs in `.cache/agent/`. In such a run nobody can answer questions, so:
work only up to the **next owner gate** and stop; never pass a gate `engine.ep status` doesn't show approved; read
`engine.ep feedback` first, fix and `resolve` every open comment, and produce new versioned files; put everything to
review in `for-review/<pkg>/<stage>/`; new characters stop at `1_cast/`; never commit. **End every run with a short
plain-language note to the owner** (≤ 6 sentences, no code): what was done, which tab to look at, any question. The
page shows that note.
Keep it organised (owner request): one folder per episode/lesson named like its package (`for-review/e005_mochi_noodle/`),
with numbered stage folders `1_cast/`, `2_narration/`, `3_look_frames/`, `4_final/` (lessons: `1_plan/`, `2_narration/`,
`3_board/`, `4_final/`). Versions go in the file name (`e005_narration_v2.mp3`). Engine/format experiments go in `_setup/`.
Never drop files loose at the top level.

## Quality checklist (before showing anything)
0. `python -m engine.ep check <ep>` (runs after every `render`): **zero ERRORs**, and every WARN read and either
   fixed or explained. The checks cover safe zone / app UI, overlaps, label time, caption echoes, black / frozen
   frames, transitions, end-card hold, loudness / peaks / silence and the script rules. The judge sees the report.
1. Contact sheet of the *encoded MP4* (`render.sample_frames`) — every scene, transition and caption checked by eye.
2. No text or key action outside the safe zone; no caption overlapping a label.
3. Characters on-model (compare with `model_sheet`), eyes blink, nothing frozen for > 2 s.
4. Loudness measured (`mix.measure_lufs`) ≈ −14 LUFS; voice clearly above music.
5. Facts re-read against `facts.md`. Report honestly what could not be verified (Claude cannot listen to audio).
6. The `video-judge` agent has reviewed the MP4 and its "Must fix" items are resolved; its report is saved in
   `episodes/<pkg>/judge_reports/` and new lessons are added to `docs/judge-lessons.md`.
7. `docs/judge-lessons.md` re-read: none of the known mistakes repeat in this episode.

