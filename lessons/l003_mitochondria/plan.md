# L003 — Mitochondria were once bacteria

Working title: **"Your mitochondria were once bacteria"**. About 5 to 6 minutes (L002 ran 5:55).
Owner's pick, 2026-12-11, out of the topic order.

**Approved by the owner 2026-12-11.** A biology-first version (v2: how the energy machinery works, no history) was
tried the same day and dropped: the owner preferred this one.

**How to read this plan:** the Steps table is a summary of what each step teaches. None of it is final wording.
The narrator's exact words, and the exact words written on the board, are in `script.py` (`SCRIPT` and `BOARD`).

## Objective
After this lesson you can:
- say what **endosymbiosis** is: one cell living inside another, until the two become a single living thing;
- give the clues that a mitochondrion descends from a free-living bacterium: it has its own loop of DNA, its own
  ribosomes of the bacterial kind, it only ever comes from another mitochondrion, it has two membranes, and its
  genes place it with a known group of bacteria;
- explain why a mitochondrion can no longer live on its own (it lost most of its genes, and some moved to the
  cell's nucleus);
- name the second case (chloroplasts, from a different bacterium) and know that it is still happening today.

**Lesson type:** story. A timeline where each event answers "how do we know?", with a case file in the middle
(the clues, side by side). The two common wrong pictures ("the cell swallowed it", "mitochondria are bacteria")
are corrected where they come up.

**The bridge to what viewers know:** "the mitochondria are the powerhouse of the cell". Everybody has heard it.
Almost nobody was told the stranger half.

## Steps
| # | Question it answers | What the viewer learns |
|---|---|---|
| 1 | What is odd about this part of the cell? | Hook: your DNA sits in the nucleus of each cell. But one part of the cell carries a small loop of DNA of its own. That part is the **mitochondrion**: it burns food with oxygen to make **ATP**, the cell's energy currency (the "powerhouse"). Most cells hold hundreds or thousands of them. The lesson explains why it has its own DNA |
| 2 | What makes a mitochondrion look like a bacterium? | The clues, side by side: a bacterium on the left, a mitochondrion on the right. About the same size. Its own DNA, in a loop, as in bacteria. Its own **ribosomes** (the machines that build proteins), descended from bacterial ones: a few antibiotics aimed at bacteria also hurt mitochondria. The cell cannot build one from scratch; new ones only come from old ones splitting in two, as bacteria do. Two membranes around it |
| 3 | Who worked it out, and how was it proved? | The idea is over a century old (1905 for chloroplasts, the 1920s for mitochondria) and was brushed aside. In 1967 **Lynn Margulis** made the full case, in a paper she later said about fifteen journals had turned down. Proof came from the late 1970s on, when the "letters" of molecules could be compared across living things: the mitochondrion lands with one large group of bacteria, the **alphaproteobacteria**, a group that includes the typhus germ. Margulis also said a third cell part, the whip-like tail some cells swim with, was once a bacterium; that one never held up |
| 4 | Who were the two cells, and what happened? | The host was not a bacterium. The best evidence so far says it was an **archaeon**: a single-celled microbe with no nucleus that looks like a bacterium but belongs to a separate branch of life. Its closest known living relatives, the Asgard archaea, turned up in 2015 as DNA in deep-sea mud; a team in Japan needed twelve years to grow one in the lab. Roughly two billion years ago a bacterium ended up living inside such a cell, and stayed: **endosymbiosis** (Greek for "living together, within"). Wrong picture 1: "the cell swallowed it". How it got in is still argued over. Every animal, plant and fungus, and every other creature whose cells have a nucleus (**eukaryotes**), descends from that partnership |
| 5 | Why can't it leave? | Free-living relatives of that bacterium usually have a few thousand genes. A human mitochondrion has 37. Most were lost; some moved into the nucleus. More than a thousand different proteins work in a mitochondrion, and all but thirteen are made by the cell and shipped in. Wrong picture 2: "mitochondria are bacteria". They are descendants that can no longer live alone: an **organelle** (a working part of a cell). And the former lodger has gained power: it helps decide when the cell dies |
| 6 | Did it only happen once? | No. Later, a cell that already had mitochondria took in a second bacterium, one that lives on sunlight (a **cyanobacterium**). It became the **chloroplast**: that is where plants and algae come from. And it is still going on: in 2024 researchers described a former bacterium inside a sea alga as a new cell part in the making |
| — | Wrap | zoom out to the whole board; each region lights up as it is named; outro logo over the faded board |

## The final board (6 regions, 3 × 2 frames: board 5760 × 2160)
```
 ┌──────────────────────┬──────────────────────┬──────────────────────┐
 │ 1  The powerhouse    │ 2  The clues         │ 3  The idea, the     │
 │ (logo, then erased)  │ bacterium | mito-    │    proof             │
 │ a cell: nucleus with │ chondrion, side by   │ timeline 1905 ·      │
 │ DNA, mitochondria;   │ side; five ticks:    │ 1920s · 1967 ·       │
 │ one drawn large with │ size · DNA loop ·    │ late 1970s on;       │
 │ its own gold loop;   │ ribosomes · splits   │ "about 15 × no";     │
 │ "food + oxygen: ATP" │ in two · 2 membranes │ small family tree:   │
 │                      │                      │ mitochondrion with   │
 │                      │                      │ the alphaproteo-     │
 │                      │                      │ bacteria             │
 ├──────────────────────┼──────────────────────┼──────────────────────┤
 │ 6  It happened again │ 5  No way back       │ 4  The merger        │
 │ a plant cell: mito-  │ gold loop shrinking: │ archaeon + bacterium │
 │ chondria AND green   │ a few thousand genes │ in three frames:     │
 │ chloroplasts; "from  │ : 37; a few genes    │ neighbours, close    │
 │ a sunlight bacterium"│ moving to the        │ partners, inside;    │
 │ 2024: a new one,     │ nucleus; proteins    │ "roughly 2 billion   │
 │ in the making        │ shipped back; "helps │ years ago"; "how it  │
 │                      │ decide when the cell │ got in: still argued"│
 │                      │ dies"                │                      │
 └──────────────────────┴──────────────────────┴──────────────────────┘
```
- Each region has a section title (`b.title`) in navy with a gold underline and a gold step number (1 to 6), so
  the snake-shaped final map reads in order (kept from L002).
- **Colours, one meaning each across the whole board:**
  - blue: the host cell (the archaeon in region 4, our own cell and its nucleus everywhere else);
  - red: the bacterium and everything descended from it (the mitochondrion);
  - gold: DNA and genes;
  - green: only the sunlight bacterium and the chloroplast (region 6);
  - navy: writing, ticks, arrows.
- **The gold loop of DNA is the throughline.** It appears in every region: inside the mitochondrion (1), inside
  both the bacterium and the mitochondrion (2), as the thing being compared to build the family tree (3), inside
  the bacterium as it moves in (4), shrinking while a few genes move to the nucleus (5), and inside the
  chloroplast (6).
- **Camera route:** 1 → 2 → 3 (pan right), 3 → 4 (straight down), 4 → 5 → 6 (pan left), then zoom out to the
  whole board. Every move goes between neighbouring regions.
- **Eraser:** the logo is wiped off region 1 before the cell is drawn. In region 4 the three frames stay on the
  board side by side (nothing erased), so the before and after can be compared.
- **Honest drawing notes on the board:**
  - "drawn as a bean; in a living cell they keep joining and splitting" (one short label in region 1);
  - region 4 shows the bacterium ending up inside without a mouth-like gulp, next to the label "how it got in:
    still argued";
  - no exact date on the board: "roughly 2 billion years ago".
- **No references to earlier lessons** and no terms that have not been taught (kept from the owner's L002 notes).
  Every new term is defined in the same line: mitochondrion, ATP, ribosome, archaeon, endosymbiosis, eukaryote,
  organelle, cyanobacterium, chloroplast.
- **No questions in the narration.** The hook is a statement ("one part of your cell has DNA of its own").

## Humour (dark and dry), candidates, each sourced in `facts.md`
- step 2: a few antibiotics are aimed at the ribosomes of bacteria. Mitochondria still look enough like one to
  get hit.
- step 3: the mitochondrion's relatives include the typhus germ. Every family has one.
- step 3: Margulis said three cell parts were once bacteria. She was right about two. Fifteen rejections, and two
  out of three.
- step 4: twelve years to grow one microbe in the lab. It doubles its numbers about every two to three weeks, and
  it could not be hurried.
- step 5: the former lodger now helps decide when the cell dies.
- step 5: after a serious injury, broken cells spill their mitochondria into the blood, and the immune system
  reacts much as it does to bacteria. Two billion years, and it still has not quite accepted them.
The script will use the strongest three or four.

## What the facts check changed (full list with sources in `facts.md`)
The first draft of this plan was checked claim by claim on 2026-12-11. These points were corrected:
- **Not "swallowed".** No archaeon has ever been seen swallowing another cell. The lesson says the bacterium
  "ended up living inside", and that how is still argued over.
- **Not "the typhus germ is its closest relative".** That was the 1998 view. Today: the mitochondrion belongs with
  the alphaproteobacteria, a group that includes the typhus germ.
- **Not "its genes moved to the nucleus".** Most of the genes were lost; only some moved.
- **Not "divides like a bacterium" in detail.** It splits in two as bacteria do, but in our cells the machinery
  that pinches it is the cell's own. The lesson only says "splits in two".
- **The date.** Sources range from about 1.2 to 2.2 billion years. The lesson says "roughly two billion years ago".
- **"About fifteen journals"** comes from Margulis's own later account, so the lesson says "she later said".
- **The host and the 2024 discovery** are current best readings, not settled: "the best evidence so far" and
  "in the making".
- **Not every complex cell has mitochondria today** (a few microbes lost theirs later), so the lesson says they
  all *descend from* a cell that had them.

Not yet verified: Britannica could not be opened (it blocks automated reading), and several papers were read as
abstracts only. `facts.md` marks each of these. A second, adversarial fact audit runs before the final render.

## Questions for the owner
1. Length: about 5 to 6 minutes, like L002. OK, or shorter?
2. Step 3 names real people and dates (a little history). Keep it, or go straight from the clues to the merger?
3. Anything to add or drop before I write the script?
