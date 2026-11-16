# Facts

Species the story follows: fluke *Dicrocoelium dendriticum* · ant *Formica* sp. · grazer: cattle · a land snail.
Research 2026-11-16 (vet manuals, museum press, abstracts; Gasque & Fredensborg 2023 and Criscione 2020 not read in
full text).

| # | Claim (plain words) | Key numbers | Source | Hedge |
|---|---|---|---|---|
| 1 | Life cycle: grazer → eggs in droppings → land snail eats them → snail releases slime balls full of young flukes (cercariae) → ant eats a slime ball → grazer eats the ant | — | https://www.merckvetmanual.com/digestive-system/fluke-infections-in-ruminants/dicrocoelium-dendriticum-in-ruminants ; https://wcvm.usask.ca/learnaboutparasites/parasites/dicrocoelium-dendriticum.php ; https://en.wikivet.net/Dicrocoelium_dendriticum | High |
| 2 | Slime balls leave the snail through its breathing pore | — | WikiVet / Merck (row 1) | Say "pushes them out", never "coughs" or "sneezes" |
| 3 | Final hosts: sheep, cattle, goats, deer and other grazers; humans very rarely | — | Merck (row 1) | Say "a cow", never "only cows" |
| 4 | Ants: *Formica* species | — | Merck ; Martín-Vega 2018 (row 6) | High |
| 5 | Most larvae encyst in the ant's abdomen; usually one (sometimes two) goes to the head, beside the suboesophageal ganglion (part of the ant's brain) | 1, rarely 2 | Martín-Vega et al. 2018 Sci Rep 8:8587 https://pmc.ncbi.nlm.nih.gov/articles/PMC5988677 ; https://www.nhm.ac.uk/discover/news/2018/june/the-brain-worm-that-turns-ants-into-zombies.html | High |
| 6 | The head fluke is thought to cause the behaviour | — | Martín-Vega 2018 ("proposed manipulator") | **"Scientists think"** |
| 7 | The head fluke is presumed **not** infective to the grazer; the belly flukes are | — | Martín-Vega 2018 ; Criscione et al. 2020 PNAS (altruism tested) https://www.bio.tamu.edu/wp-content/uploads/2020/10/20_Criscione-etal-2020-PNAS.pdf | **"probably won't make it"**; never "sacrifices herself" as fact |
| 8 | Flukes from one slime ball are clones of each other ("sisters" is a fair simplification) | — | Criscione 2020 ; dailyparasite blog | "sisters" OK |
| 9 | Infected ants leave the others as it cools, climb to the top of grass and clamp on with their jaws | — | Merck ; Wikipedia *Dicrocoelium dendriticum* | High |
| 10 | Cold locks the jaw muscles (tetany below ~15 °C) | < 15 °C | Merck vet manual | "her jaws lock"; OK |
| 11 | Temperature, not the clock, drives it: attached when cool (morning and evening, all day on cool days), let go when warm; hardly any attached at ≥ 36 °C | 8 °C clear, 36 °C none | Gasque & Fredensborg 2023 Behav Ecol 34:960 https://wur.nl/en/news-wur/show-1/when-the-temperature-drops-parasites-turn-ants-into-zombies.htm ; Botnevik et al. 2016 J Parasitol doi:10.1645/16-53 | Say "when it cools / when it warms", never "at 8 pm" or "every night" as a clock |
| 12 | Between clinging spells the ant goes back to normal behaviour | — | Wikipedia ; Martín-Vega 2018 ("long periods of normal behaviour above 20 °C") | High |
| 13 | Why let go: scientists suggest it protects the ant and the parasite from deadly heat while keeping it on the grass when grazers feed | — | Gasque & Fredensborg 2023 (WUR press) | **"Scientists think"** |
| 14 | In the grazer, young flukes leave the cyst in the gut and travel up the bile ducts to the liver | — | Merck | High |
| 15 | Adult: lancet-shaped, about 6–10 mm long | 6–10 mm | Merck ; WCVM | "about a centimetre" |
| 16 | Eggs start ~10–12 weeks after infection; whole cycle about 6 months | — | MSD vet manual | Don't narrate numbers |
| 17 | (look) First hosts are land snails of many kinds: *Zebrina*, *Cochlicopa*, *Helicella / Xerolenta* (white heath snails with dark bands), over 50 species | — | https://www.cdc.gov/dpdx/dicrocoeliasis | Button is drawn as a white banded heath snail; say "a snail" |
| 18 | (look) Ant hosts are usually genus *Formica* ("wood ants, field ants"); the classic N. American host *F. fusca* is dark brown-black like Peanut. Red wood ants (*F. rufa* group, e.g. *F. polyctena*) are red and black | — | CDC (row 17) ; Merck ; https://en.wikipedia.org/wiki/Formica | "wood ant" = genus-level name; a judge may ask why she isn't red |
| 19 | (look) Snail slime balls leave through the breathing hole (pneumostome), on the right side at the shell lip; right-handed shell | — | WikiVet (row 1) | Drawn that way in `button.py` |
| 20 | (look) Adult fluke: flat, lancet-shaped, see-through, dark egg-filled uterus in the back half; liver flukes live in the bile ducts; the liver is on a cow's right side | — | Merck ; CDC | Drawn that way in `willow.py` / `clover.py` |

## On-screen labels and tags (each is a claim; checked 2026-11-16)
| Label | Based on | Note |
|---|---|---|
| "Peanut / under 1 cm long" | *Formica* workers are roughly 4-9 mm (https://en.wikipedia.org/wiki/Formica_rufa ; https://en.wikipedia.org/wiki/Formica_fusca) | safe upper bound |
| "Willow / still a youngster" | the stage in the ant is the juvenile (metacercaria), row 5 | - |
| "her brain" + "her brain, lower part" | she sits against the front of the lower nerve knot (suboesophageal ganglion), part of the ant's brain, row 5 | both parts are labelled; Willow is drawn touching the knot (judge pass 1) |
| "she has no cyst" | the head fluke is the one that does not encyst, rows 5 and 7 | states only the observed fact. That the missing cyst is WHY she probably dies is an inference (secondary sources), so the label does not say "to protect her" (judge pass 2) |
| "each sister curls up in a cyst" | abdomen flukes encyst; the head one does not, row 5 | - |
| "how? still a puzzle" | mechanism unresolved (Martin-Vega 2018, row 6) | - |
| "below about 15 °C" | jaw-muscle tetany below 15 °C (Merck, row 10) | shown only in the cold-night shot |
| "in the bile ducts" | row 14 | shortened so it clears Clover's ear (judge pass 2) |
| "eggs, as small as dust" | eggs are about 36-45 x 22-30 micrometres (https://www.cdc.gov/dpdx/dicrocoeliasis) | drawn as specks beside the snail |
| "earlier" | the snail stage comes before the ant stage, row 1 | no time span claimed |
| End card: "grows up in three animals: a land snail, an ant (Formica) and a grazing animal" | rows 1, 3, 4 | "a grazing animal", never "a cow" only |

## Source notes from judge pass 1 (2026-11-16)
- Row 5: Martin-Vega 2018 has the head fluke in **direct contact** with the front of the ganglion (not just near it);
  up to three were found in one head. "right beside Peanut's brain" stands as a simplification.
- Row 7: "presumed not infective" comes from **Criscione et al. 2020**, not Martin-Vega 2018.
- Row 8: clonemates are **often** (not always) swallowed together; "sisters" is still fair.
- Rows 9-12: Martin-Vega 2018 reports ants letting go above about 18-20 °C, beside Merck's "< 15 °C" for the jaw
  cramp. The label says "below **about** 15 °C" and must keep the "about".
- The WUR press page (row 11) returned 404 for the judge; the 8 °C / 36 °C figures are not narrated or shown.

## Do NOT say
- "zombie" (owner style: calm documentary; also overstated); "mind control".
- "every night at…" or "every evening" as a fixed rule (temperature-driven). The hook says "this ant", one ant, evenings.
- "coughs / sneezes out slime"; "only cows"; "the fluke eats her brain" (it sits beside the ganglion).
- "Willow sacrifices herself" as fact (hypothesis, Criscione 2020).
- Never say a sound (crunch, munch, chomp).
