"""L003 — Mitochondria were once bacteria. Narrator: Miles. Every claim is sourced in facts.md.

Line ids are grouped by board region (plan.md): a the powerhouse · b the clues · c the idea, the proof ·
d the merger · e no way back · f it happened again · w wrap-up.

No questions in the narration (owner). BOARD holds, per region, what is WRITTEN on the board and what is DRAWN, so
the owner can review spoken words, board text and drawings separately (owner, 2026-12-11).
"""
from engine.voice import Line

SCRIPT = [
    # A — the powerhouse (hook)
    Line("a1", "You've been told that the mitochondria are the powerhouse of the cell.", 0.5),
    Line("a2", "It's true. They burn food with oxygen, and make ATP: the molecule your cells spend for energy.", 0.5),
    Line("a3", "A single cell can hold hundreds of them. Some hold thousands.", 0.6),
    Line("a4", "Here is the part you weren't told.", 0.5),
    Line("a5", "Your DNA sits in the nucleus of the cell. "
               "But each mitochondrion carries a small loop of DNA of its own.", 0.5),
    Line("a6", "Thirty-seven genes, kept apart from all the others.", 0.7),
    Line("a7", "The reason is that a mitochondrion was once a bacterium, living on its own.", 0.5),
    Line("a8", "And it still carries the evidence.", 0.9),

    # B — the clues
    Line("b1", "Put a mitochondrion beside a bacterium.", 0.4),
    Line("b2", "They're about the same size: around a thousandth of a millimetre across.", 0.5),
    Line("b3", "Most bacteria keep their DNA in a loop. So does a mitochondrion.", 0.5),
    Line("b4", "It builds some of its own proteins, on its own ribosomes: the machines that assemble proteins.", 0.4),
    Line("b5", "And those ribosomes resemble a bacterium's, more than the ones in the rest of your cell.", 0.6),
    Line("b6", "That has a side effect. A few antibiotics are designed to jam the ribosomes of bacteria.", 0.4),
    Line("b7", "Your mitochondria look enough like bacteria to get hit as well.", 0.9),
    Line("b8", "A cell can't build a mitochondrion from scratch. "
               "New ones only come from old ones, which grow, and split in two. As bacteria do.", 0.5),
    Line("b9", "And it's wrapped in two membranes. So are many bacteria.", 0.6),
    Line("b10", "Five clues, all pointing the same way.", 0.9),

    # C — the idea, the proof
    Line("c1", "The idea is more than a century old.", 0.4),
    Line("c2", "In 1905, a Russian botanist, Konstantin Mereschkowski, argued that chloroplasts, "
               "the green parts of plant cells, began as bacteria living inside other cells.", 0.5),
    Line("c3", "In the 1920s, an American, Ivan Wallin, said the same of mitochondria.", 0.4),
    Line("c4", "Neither idea caught on.", 0.7),
    Line("c5", "In 1967, the American biologist Lynn Margulis put the whole case together in one paper.", 0.4),
    Line("c6", "By her own account, about fifteen journals turned it down.", 0.9),
    Line("c7", "What settled it was a new kind of evidence. From the late 1970s on, scientists could read "
               "the sequences of molecules, letter by letter, and compare them between living things.", 0.5),
    Line("c8", "Compare enough of them, and you get a family tree.", 0.5),
    Line("c9", "On that tree, the mitochondrion's genes don't sit with the genes in your nucleus. "
               "They sit with one large group of bacteria: the alphaproteobacteria.", 0.6),
    Line("c10", "Its relatives there include the germ that causes typhus.", 0.4),
    Line("c11", "Every family has one.", 1.0, take=1),
    Line("c12", "Margulis had named three parts of the cell that were once bacteria. The mitochondrion. "
                "The chloroplast. And the whip-like tail that some cells swim with.", 0.5),
    Line("c13", "No evidence ever turned up for the tail. Two out of three.", 1.0),

    # D — the merger
    Line("d1", "That leaves the other partner: the cell the bacterium moved into.", 0.4),
    Line("d2", "It wasn't a bacterium. The best evidence so far says it was an archaeon.", 0.5),
    Line("d3", "Archaea are single-celled microbes with no nucleus. Under a microscope they look like bacteria. "
               "But their genes show they are a separate branch of life.", 0.6),
    Line("d4", "Its closest relatives known today are a group called the Asgard archaea. "
               "They were first described in 2015, from traces of DNA in mud from the deep sea floor.", 0.5),
    Line("d4b", "Nobody had seen one. All anyone had was its DNA.", 0.6),
    Line("d5", "A team in Japan was already trying to grow microbes from deep-sea mud in the lab. "
               "It took them twelve years. In 2020, they reported the first living Asgard archaeon.", 0.4),
    Line("d6", "It takes two weeks or more just to double its numbers. It could not be hurried.", 0.9),
    Line("d7", "Roughly two billion years ago, a bacterium ended up living inside a cell like that. And stayed.", 0.7),
    Line("d8", "This is called endosymbiosis. It's Greek, for living together, within.", 0.7),
    Line("d9", "You will often hear that the bigger cell swallowed the smaller one. That part isn't settled.", 0.5),
    Line("d10", "No archaeon has ever been seen swallowing another cell. The two may have lived side by side first, "
                "trading food, until one closed around the other.", 0.6, take=1),
    Line("d11", "However it happened, it worked. Every animal, every plant, every fungus, "
                "every creature whose cells have a nucleus, descends from that partnership.", 0.5),
    Line("d12", "Those creatures are called eukaryotes.", 0.9),

    # E — no way back
    Line("e1", "A mitochondrion can't go back to living alone.", 0.4),
    Line("e2", "Free-living relatives of that bacterium usually have a few thousand genes. "
               "A human mitochondrion has thirty-seven.", 0.6),
    Line("e3", "Most of the others were lost. Some moved into the cell's nucleus.", 0.5),
    Line("e4", "Today, more than a thousand different proteins work in our mitochondria. "
               "All but thirteen are made by the cell, and shipped in.", 0.6),
    Line("e5", "So it is no longer a bacterium. It's an organelle: a working part of a cell.", 0.8),
    Line("e6", "But the former lodger has gained some power. Mitochondria help decide when a cell dies. "
               "When they release one particular protein, the cell takes itself apart.", 0.9),
    Line("e7", "And the body hasn't entirely forgotten what they were.", 0.4),
    Line("e8", "After a serious injury, broken cells spill the contents of their mitochondria into the blood. "
               "The immune system reacts much as it does to bacteria.", 0.6),
    Line("e9", "After about two billion years, it still hasn't quite accepted them.", 1.0),

    # F — it happened again
    Line("f1", "And it happened again.", 0.5),
    Line("f2", "Later, a cell that already had mitochondria took in a second bacterium. "
               "A cyanobacterium: one that lives on sunlight.", 0.5, take=1),
    Line("f3", "It became the chloroplast: the part of a plant cell that uses sunlight to make food.", 0.5),
    Line("f4", "It too has its own loop of DNA, and its own ribosomes.", 0.5),
    Line("f5", "So a plant cell carries the descendants of two different bacteria. "
               "One to catch the energy of sunlight. One to burn the food.", 0.9),
    Line("f6", "And it is still going on. In 2024, researchers described a former bacterium, "
               "living inside a sea alga, as a new organelle in the making.", 0.5),
    Line("f7", "It takes nitrogen gas, and turns it into a form the alga can use. "
               "They named it the nitroplast.", 1.0),

    # W — wrap-up (zoom out to the whole board; each region lights up as it is named)
    Line("w1", "So the powerhouse of the cell was once a bacterium. It moved in roughly two billion years ago, "
               "lost most of its genes, and never left.", 0.6),
    Line("w2", "It's in there now, burning your last meal.", 1.0),
]

# What goes on the board in each region: (title, [written text], [drawings]). Draft for the owner's script review;
# the board stage (lesson.py) builds from this, and every label gets a row in facts.md's on-screen labels table.
BOARD = {
    "a": ("1  The powerhouse",
          ["nucleus: your DNA", "mitochondrion", "food + oxygen → ATP", "= energy the cell can spend",
           "hundreds to thousands in one cell", "its own DNA: 37 genes (in humans)",
           "drawn as a bean; in life they join and split", "once a bacterium"],
          ["a cell with its nucleus and a handful of small red mitochondria",
           "one mitochondrion drawn large, with a gold loop of DNA inside",
           "a small free bacterium with the same gold loop"]),
    "b": ("2  The clues",
          ["bacterium", "mitochondrion", "same size: about 1/1000 mm across", "DNA in a loop",
           "own ribosomes: they build proteins", "a few antibiotics hit both",
           "never from scratch: old ones split in two", "two membranes: like many bacteria", "5 clues"],
          ["a bacterium and a mitochondrion one above the other, each with a gold loop and dots for ribosomes",
           "a tick beside each clue as it is named", "a pill with an arrow to each of the two",
           "two small cells pinching in two"]),
    "c": ("3  The idea, the proof",
          ["1905  Mereschkowski: chloroplasts", "1920s  Wallin: mitochondria", "neither caught on",
           "1967  Lynn Margulis", "about 15 × no (her own account)", "late 1970s on: comparing sequences",
           "your nucleus", "mitochondrion", "typhus germ", "alphaproteobacteria",
           "Margulis: three parts were once bacteria", "mitochondrion ✓   chloroplast ✓   the swimming tail ✗",
           "2 out of 3"],
          ["a timeline with four marks", "a paper with fifteen small crosses beside it",
           "two rows of letters with the one differing letter underlined",
           "a small family tree: the mitochondrion on the bacteria's branch, away from the nucleus"]),
    "d": ("4  The merger",
          ["not a bacterium", "an archaeon (best evidence so far)", "single cell, no nucleus",
           "looks like a bacterium", "a separate branch of life", "closest known relatives: Asgard archaea",
           "2015: known only from DNA in deep-sea mud", "12 years of trying", "2020: grown in the lab",
           "2 weeks or more to double", "roughly 2 billion years ago", "endosymbiosis = living together, within",
           "swallowed? not settled (not seen in archaea)", "maybe: side by side → trading food → closed around",
           "cells with a nucleus = eukaryotes"],
          ["the host cell in blue with long arms; the bacterium in red with its gold loop",
           "sea-floor mud with gold bits of DNA, a dashed cell with a question mark, a flask with one small cell",
           "three frames: the two cells as neighbours, then close partners, then one inside the other",
           "a fish, a leaf and a mushroom"]),
    "e": ("5  No way back",
          ["free-living relatives: a few thousand genes", "a human mitochondrion: 37",
           "most were lost", "some moved to the nucleus", "1,000+ proteins", "all but 13: shipped in",
           "no longer a bacterium", "organelle = a working part of a cell", "helps decide when the cell dies",
           "serious injury: the immune system reacts much as it does to bacteria"],
          ["a big gold loop above a small one inside a mitochondrion", "gold pieces moving into the blue nucleus",
           "arrows carrying proteins from the cell into the mitochondrion",
           "a mitochondrion releasing a dot, and a cell coming apart",
           "a broken cell spilling small red mitochondria, two torn open with gold DNA leaking; an immune cell turning\n"
           "towards them"]),
    "f": ("6  It happened again",
          ["cyanobacterium: lives on sunlight", "chloroplast", "own DNA loop, own ribosomes",
           "plant cell: two former bacteria", "catches sunlight", "burns the food", "described in 2024", "a sea alga",
           "nitroplast", "an organelle in the making", "about 100 million years old",
           "turns nitrogen gas into a form the alga can use"],
          ["a sun, and a green bacterium moving into a cell that already has red mitochondria",
           "a plant cell with red mitochondria and green chloroplasts, each chloroplast with a gold loop",
           "a small sea alga with one new part, outlined in navy, with its own gold loop"]),
}
