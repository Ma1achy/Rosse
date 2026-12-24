# The zoom inward

One unbroken way from a hand's breadth of ground, leaf, skin or water down to one proton: the lower end of the one scene, by the one rule that detail follows size on screen. Code: `photoreal/tools/objects/inner-zoom/`. Pictures and the clip: branch `cloud/inner-zoom-images`.

**Labels.** SEARCH: seen only as a search summary. PRIOR: from memory. DERIVED: worked out here. MEASURED: by our own code. COUNTED: operations read off the code. OURS: a choice. Every paper site that was tried refused this machine, so nothing is marked READ, and no photograph was opened: comparisons are with written facts and with what judges know.

## 1. In short

1. **It can be done with functions of place and seed alone.** A grain's skin, its ledges, its sheets and its atoms come from one function and one address. Nothing is stored but short lists of what is near.
2. **Precision is no obstacle.** A camera a nanometre from an atom on a planet 1.4 thousand million parsecs away keeps steps of 1e-18 m (test). One flat double there steps by more than a thousand million metres.
3. **The eye must change, not the thing.** Light stops at about 0.24 um. Below that the camera becomes an electron microscope, then a probe, then a drawn view that says it is one. Each has its own sharpness, noise and look, and no colour that it does not have.
4. **Atoms are cheap.** The density of an atom along a line of sight is one curve: 64 numbers an element, one read an atom a pixel. The atoms were solved here and agree with the published tables to a few parts in a million.
5. **The ends are true.** Sand ends in silicon and oxygen, a leaf in the magnesium of its own chlorophyll, the sea in water and salt, the silicone creature in silicon with two oxygens and two carbons.
6. **What is not known is said.** Under 1e-16 m no picture is offered.

## 2. The ladder

Costs are COUNTED or estimated for a view that fills 3024 x 1890 (5.7 million pixels). They are not timings; only the three sketches of section 7 have run on WebGPU, and on a software one. The same table is `ladder.ts`, which tests hold free of gaps.

| Field across | What is there | What makes it | Eye by default | Cost | Handing over to the next |
|---|---|---|---|---|---|
| 0.1 to 0.01 m | ground, leaf, water by the hand | grain.h bed(), leaf veins | light microscope | parts, 6 reads, 900 ops, 3125 kB; 5.1 G ops a frame | grains under 2 px are the page: cover, slope spread, self shadow |
| 0.01 to 0.001 m | single grains, net of veins, small animals | grain.h make() | light microscope | parts, 8 reads, 1500 ops, 781 kB; 8.6 G ops a frame | the plain form of a grain gains its skin as octaves grow over a pixel |
| 0.001 to 0.0001 m | one grain, skin cells, plankton | grain.h skin(), small_life | light microscope | shader, 6 reads, 2600 ops, 195 kB; 14.9 G ops a frame | light gives way to electrons over a third of a decade; the shape is the same function |
| 0.0001 to 0.00001 m | blows, chips; guard cells; one diatom | grain.h marks() | electrons, scanning (SEM) | shader, 2 reads, 3200 ops, 59 kB; 18.3 G ops a frame | each octave fades in between 1.5 and 4 px |
| 0.00001 to 0.000001 m | trains of ledges, etch pits; bacteria, chloroplasts | grain.h rise[] | electrons, scanning (SEM) | shader, 2 reads, 3400 ops, 59 kB; 19.4 G ops a frame | trains of 90, 21 and 4 nm, coarsest first |
| 0.000001 to 1e-7 m | single sheets of the lattice; membranes, viruses | quartz.sheets(), leaf.sheets() | probe (AFM) | shader, 2 reads, 900 ops, 59 kB; 5.1 G ops a frame | a sheet is there where its middle lies under the skin |
| 1e-7 to 1e-8 m | edges of sheets; proteins and ribosomes in their crowd | atoms(), crowd.cpp | probe (AFM) | parts, 10 reads, 2200 ops, 1953 kB; 12.6 G ops a frame | step heights equal the sum of the atoms that make them |
| 1e-8 to 1e-9 m | atoms in their order or disorder; molecules | matter.py | drawn view | shader, 10 reads, 700 ops, 20 kB; 4.0 G ops a frame | the probe height is a level of the same density that is drawn next |
| 1e-9 to 1e-10 m | single atoms and what holds them | atoms.json, H2plus | drawn view | table, 8 reads, 220 ops, 8 kB; 1.3 G ops a frame | same sum over atoms, fewer in view |
| 1e-10 to 1e-12 m | inner shells of one atom | atoms.json | drawn view | table, 1 reads, 60 ops, 8 kB; 0.3 G ops a frame | brightness by logarithm; one curve all the way in |
| 1e-12 to 1e-13 m | an even mist of electrons and nothing else | n(0) of the same curve | drawn view | table, 1 reads, 20 ops, 0 kB; 0.1 G ops a frame | the nucleus is a point of its own charge until it reaches 2 px |
| 1e-13 to 2e-15 m | charge of the nucleus, soft-edged | dense.nuclear() | drawn view | table, 1 reads, 40 ops, 2 kB; 0.2 G ops a frame | charge along the line of sight, same total as the point |
| 2e-15 to 1e-16 m | charge of one proton, an exponential; pressure and spin only as curves | dense.nuclear('H') | drawn view | table, 1 reads, 30 ops, 1 kB; 0.2 G ops a frame | one of the nucleus' own, picked by seed |
| 1e-16 to 1e-18 m | quarks are smaller than 4.3e-19 m, if they have a size. No picture is offered | - | drawn view | table, 0 reads, 4 ops, 0 kB; 0.0 G ops a frame | the picture stays as it is, blurs out, and says why |

**How a step hands over without a jump.**
- *Octaves.* Every bump has a size; it fades in while it grows from 1.5 to 4 pixels (`fbm`, `marks`). What is still too small is kept as roughness.
- *Same function, other eye.* Light and electrons look at the same `solid()`. The change of eye is a cross-fade over a third of a decade (`instrument.ts`, `auto`); in the film .4 to .8 of a decade, with both eyes named on the label.
- *Skin to sheets.* The smooth skin is cut by the planes of the crystal: a sheet is there where its middle lies under the skin. Terraces and steps follow; none is placed.
- *Sheets to atoms.* A silicon stays if it lies under the skin, an oxygen if a silicon holds it; one that is held once carries hydrogen. Step height is then the sum of real atoms: 0.334 nm.
- *Probe to drawn.* The probe's height is a level of the density that the drawn view shows next.
- *Atom to nucleus.* The electrons are shown by a logarithm whose span follows the picture, the nucleus by its own measure: a dot of fixed size from about 10 pm on, then, once wider than a pixel, its measured charge. The even mist of electrons sinks behind it. Nothing new appears between 1 pm and 100 fm, so the clip goes quicker there.

### Coordinates

universe > galaxy > star system > body > page > grain > lattice (`address.ts`). Each frame is a whole-number cell in its parent and a double inside. Two places are compared in the deepest frame both share, whole cells first. In a crystal the cell numbers of the lattice are the address: atom 4 of cell (412345, -98765, 201234) of grain (x, y, z) of page p. The graphics card gets differences only, in the unit of the deepest frame, so f32 is enough at every step.

## 3. The honest eye

| Eye | Sharp to (usual, best) | Answers to | Noise | What it does to the thing |
|---|---|---|---|---|
| light | 240 nm, 20 nm with tricks | pigment, index, dyes | counting | little |
| ultraviolet | 127 nm, 80 | rings in DNA and protein | counting | kills cells |
| X-ray (2.3 to 4.4 nm) | 25 nm, 7 | carbon against water, about 10 to 1 | counting | burns in a few pictures |
| electrons, scanning | 1.5 nm, 0.4 | tilt, edges, heavier matter | counting | vacuum, metal coat |
| electrons, through a slice | 1.5 nm, 0.05 | mass and stain | counting | cut, dried, stained |
| electrons, through ice | 0.8 nm, 0.12 | electric potential | very high | frozen |
| probe | 0.2 nm, 0.05 | height at constant force | heat, line by line | touched |
| **drawn** | - | numbers from theory, or from very many scattering events | none | it is not a photograph |

`eye` is one parameter of the one camera, automatic unless the person chooses. In every picture the label names it. Light: the picture is path or phase and pigment, blurred by the wave and by defocus (`scope.py`: bright field, interference contrast, dark field, fluorescence). Scanning electrons: brightness by 1/cos of the tilt, thin edges, the side of the detector, hollows that keep their electrons, sharp to 1.5 nm. Through ice: a phase picture a little out of focus, with its rings, at a dose life can bear. Probe: height in one brown scale, called false colour on the picture. **Not built:** ultraviolet and X-ray exist as rows of the table only; polarised light only in the one alien slice.

**Quartz is destroyed by the electrons that could show its atoms** (zeolites, its relatives, fall to glass at 7e3 to 3e4 electrons a square angstrom at room temperature, SEARCH). So its atoms are shown by the probe and drawn, never as an electron photograph.

## 4. The makers

| Maker | From | Gives | Exact or not |
|---|---|---|---|
| `grain.h` | cell address, seed | which grains lie where, kind (quartz, feldspar, rock, shell, iron ore, garnet), form by 13 cut planes and scoops, skin: blows, chips, scratches, etch pits turned as the crystal says, trains of ledges of 90, 21 and 4 nm | OURS, sizes from surveys of sand (SEARCH). Pits are three-sided on this face |
| `quartz.sheets`, `atoms` | skin and lattice | terraces, steps, the atoms at a surface | cell published; the surface is cut, not relaxed: real quartz rearranges and takes up water |
| `matter.py` | formula | quartz, ice with free hydrogens that keep the ice rules, halite, iron, graphene; chlorophyll a from its bond graph; siloxane chains | crystals exact (Si-O 1.604 and 1.613 A, density 2.649; ice .920). Chlorophyll: formula and bonds exact, its shape by springs |
| `water.cpp` | salt, warmth, seed | 216 waters with ions, moved by a fixed number of seeded steps | first peak of the oxygens at 2.7 to 2.8 A, height 2.5; second at 4.5. Charges cut off, not summed for ever |
| `leaf.py` | vein order, leaf address | outline, veins, jigsaw skin, pores, guard cells and their chloroplasts, a slice, piles of 15.7 nm sacks, photosystem II | shapes OURS, sizes SEARCH |
| `small_life.py` | record: maker, size, numbers by place, pigment | 14 kinds: diatoms, armoured and horned swimmers, ciliates, desmids, threads, colonies, bacteria, copepods | OURS |
| `sea.py` | - | diatom glass at three sizes of pore, a bacterium with its skins, viruses | sizes SEARCH |
| `crowd.cpp` | numbers a cubic micrometre | ribosomes, enzymes, folding barrels, transfer RNA, a strand of DNA, seated by dart-throwing | counts SEARCH and PRIOR; forms are lumps, not solved structures; the balls used for seating fill .49 of the room, the bodies in them less |
| `hide.cpp`, `alien.py` | the silicone row of `cloud/other-life` | the hide of a Kiln with drawn glass, its smoke, foam cells, a scroll for a nucleus | imagined; OURS |
| `atoms.py` | number of protons | density of H to Fe | hydrogen exact; others by the local density approximation, round and alone: **bonds are sums of separate atoms** except in H2+ |
| `dense.H2plus` | distance | one electron on two protons | exact to 5e-6 hartree (MEASURED) |
| `dense.nuclear` | element | charge of a nucleus | measured form; parameters PRIOR, radii within 3.5 % of the tables |
| `motion.ts` | seed, time | jostle by heat; run and tumble | see below |

**Moving.** A bacterium that stops pushing stops within a tenth of an atom (DERIVED, SEARCH). So speed is the push of that instant, and heat moves everything: a 1 um ball spreads by 0.43 um2/s. `jostle` halves a window of time again and again, so any moment is reached at once with the same bits, whichever way one comes (test). It is pinned at the ends of windows of 64 s, so that nothing drifts out of its room: an honest shortcut, wrong for times beyond a window.

**Star life.** The cells of `cloud/star-life` are one more case and were not redone: its black shell is carbon leaves, for which `graphene()` gives the atoms.

**Same thing when one returns.** Every choice is a hash of an address: the same three lines in C++, Python and TypeScript give the same bits (test). The *pictures* of the two C++ path tracers use fast arithmetic and are the same to the eye, not to the bit; what exists where is decided by the hash and by sums that a strict build must do in plain IEEE order. That strict build has not been made.

## 5. Inside the proton: what is known

- Charge: radius 0.8409 fm from muonic hydrogen (SEARCH), falling off as an exponential (the dipole form). That is what the last picture shows.
- Pressure: outward within about 0.6 fm, near 1e35 Pa at the middle, inward outside (Burkert and others, SEARCH). It rests on a model of scattering data, and later lattice work questions the assumptions.
- Spin: 38 % from the spin of quarks, the rest from gluons and from going round (lattice, physical masses, SEARCH).
- Glue: its form factors have been measured near the threshold of J/psi (Duran and others, SEARCH); the mass sits nearer the middle than the charge (PRIOR).
- Quarks: smaller than 4.3e-19 m at 95 %, if they have a size (ZEUS, SEARCH).
- **Not known, and not drawn:** where three quarks "are". Three coloured balls on springs is a picture of nothing measured. Below 1e-16 m the renderer should hold the last picture, let it blur, and say why.

## 6. What earlier ones did, and where they misled

| Work | Good | Misled |
|---|---|---|
| Powers of Ten (1977) | one line of sight, one speed, one factor at a time | light all the way down; coloured dots for electrons; ends in quarks as spots (PRIOR for how it looks) |
| The Scale of the Universe (2010, 2012) | things side by side by size | icons, no place: nothing is inside anything |
| ScaleTrotter (2019) | nucleus to atoms of DNA; each scale embedded in the next | colours as signs; no instrument |
| cellVIEW (2015) | thousands of millions of atoms at 60 Hz by repeated parts and fewer spheres far off | flat drawn style (its aim) |
| Goodsell's paintings (PRIOR) | true crowding | - |

Taken: one line of sight, repeated parts, colours called signs on the picture. New here, as far as we found: the eye that changes with the size and says so.

## 7. Shader or parts, and three sketches

`gpu/*.wgsl`, run with default limits by `gpu/check.py`.

| Sketch | Idea | A pixel (COUNTED) | Full screen | Memory |
|---|---|---|---|---|
| `atom.wgsl` | sum of one curve read an atom within 3.2 A | 40 to 90 reads at 1 nm across, 1 to 4 at 0.1 nm; about 12 ops each, after a list by tile (as written it asks all atoms) | 3 to 6 G ops at 1 nm | 11 elements x 64 x 4 B = 2.8 kB |
| `lattice.wgsl` | one cell of log density baked once into 40^3, repeated for ever; march it | up to 260 steps of 8 reads as written; with a 3D texture and steps by slope 25 to 40 reads | 1 to 2 G reads: the dearest step, wants half size | 256 kB; 128 kB at 16 bits |
| `pond.wgsl` | one 32 B record a creature, light by edge and pigment, blur by depth | 5 to 20 creatures near a pixel, 60 to 200 ops each, once drawn as quads (as written it asks all) | about 7 G ops | 256 records: 8 kB |

The atom sketch agrees with the reference to 0.9 % on average, 2.1 % at the worst hundredth (MEASURED).

- **At the pixel:** skin, marks, ledges, sheets, crystals, atoms, nuclei, water by a repeated tile, membranes, diatom glass.
- **Made parts, in the background:** which grains lie near (about 1000 for a view of 1.6 mm, a million for a hand's breadth, there as page data), creatures, the crowd (9000 bodies for 130 nm: a list, or six repeated blocks), chlorophyll and other molecules (a list of atoms, kept while in view), the water tile (4 s of one core as written, once).
- **First to leave out:** second bounce inside grains, chips under 4 px, the crowd's second light.

## 8. What the engine must build, in order

| # | Piece | Exists | Missing | Memory, cost |
|---|---|---|---|---|
| 1 | Frames `page`, `grain`, `lattice` under the body | `src/rosse-core/frames.ts` on endless-zoom; `address.ts` here | cells in every frame, not the universe only | 200 B a frame |
| 2 | `eye` on the camera with automatic choice, its label and size bar | `instrument.ts`, `label.py` | a control; a pass that cross-fades two eyes | one more target while fading |
| 3 | Grains from the page's own minerals, as instances | `grain.h`; `minerals.ts` on planet-elements | take shares from the place instead of the fixed beach mix | 64 B a grain, 64 kB near |
| 4 | The skin function in WGSL, light and electrons | `grain.h` | port; one shared octave rule | about 3000 ops a pixel |
| 5 | Sheets and atoms | `quartz.py`, `atom.wgsl` | list by tile; other minerals' cells | 3 kB of curves |
| 6 | Crystal block march | `lattice.wgsl` | 3D texture, slope steps, faults | 128 kB a mineral |
| 7 | Small life as records and quads | `small_life.py`, `pond.wgsl`, `motion.ts` | numbers from `small-green` and the place's water | 32 B each |
| 8 | Leaf skin and slices for `studio-life` plants | `leaf.py` | read pores, veins and pigments from the plant's record | shader |
| 9 | Crowd blocks | `crowd.cpp` | bake to blocks, or spheres with fewer far off | 2 MB |
| 10 | Other chemistries | `alien.py` | one inner record a row of `chem.ts` | - |
| 11 | The film test: down and up again, first and last frame the same | `clip.py`, down only, with `jumps` | the way back; handovers under three times their neighbours | - |

## 9. What can be remixed

| Record | Ranges | Can be lent |
|---|---|---|
| Grain | kind; 13 planes at .70 to .94 of its size; roundness .10 to .36; 0 to 4 scoops; milk; stain | `skin()` to any stone; ledges to any crystal face |
| Mark | size, share, depth, form (V, three-sided pit, chip) | to bone, shell, glass, metal |
| Small creature | `KINDS`: maker, size, numbers in sea and pond, pigment | cilia, shell pores, ribbons, dots of pigment, horn |
| Glass of a diatom | three pore sizes, order, jitter | to shells, alien skins |
| Foam slice | cell size, wall, needles, scroll | to any other chemistry |
| Molecule | bond graph and lengths | any graph |

Limits: grains with roundness over .4 turn to pebbles without character; `KINDS` mixes only by swapping numbers, not by blending two bodies. **Still one-offs:** the copepod, the comb jelly, the virus, the Kiln's hide. The sheet `relatives.png` shows eight makers, each with eight unpicked seeds. A mix of two designs of one kind was not drawn.

## 10. Rounds

1. *Fresh judge.* Leaf: polygons called a jigsaw, one lonely chloroplast, ruled stripes. Sea: a copepod like an icon, bacteria too large, one kind of virus turning into another. Pond: laid out like a textbook plate. Hydrogen: sums along the line of sight read as cuts, so nodes seemed wrong. Changed: lobed cells with one wall; the slice shows wall, cytoplasm, mitochondrion and vacuole; sacks bend, swell and close at their ends; jointed copepod; one short-tailed virus in both pictures; life gathers on clumps of waste; true cuts of hydrogen.
2. *Fresh judge.* The copepod's limbs did not show; one diatom changed from dark to bright field and lost its middle; water was noise with a sodium nobody could find; veins vanished between two pictures. Changed: one dark field for the diatom at three sizes; veins and cell shade carried down; a thin cut of water; a cloudy, bristled copepod; facets on the virus.
3. *Fresh judge.* Sodium lay under an oxygen; sixty swimmers round a diatom that had three in the picture before; the caption of the bond was loose. Changed: the cut goes through sodium and its nearest waters, sodium and nitrogen are named, numbers agree between sizes, whole chlorophyll with its tail. Our own look at the sand: a flat static first picture and marbled steps. Changed: ripples of the wind, a low sun, ledges that no longer fold.
4. *Fresh judge.* The last sea picture (a proton) was not inside the one before (an oxygen nucleus). Sacks of a pile ended in sawteeth, then in loops one picture later. Of 72 unpicked small creatures the judge would keep 39: three rows were near-copies. Changed: the sea now ends through a hydrogen of the water shown; sacks close round their ends in both pictures; outlines, tails, spines and pores vary by seed.
5. *Fresh judge, all four ladders.* Silica glass has no axis, so needles cannot shine between crossed polarisers; cells, scrolls and beads changed size from one alien picture to the next; books of leaves were called leaves; an unlabelled bond. Our own check found a wrong number in a caption on the inner shell. Changed: dark needles in glowing strained rubber; one size constant and one height function for each thing; names on the silicon and its four oxygens; sharp terraces. Not agreed: that the sand's ledges are unrelated from picture to picture. They are one function at one place; that a judge could not see it is a fault all the same, and the film is the answer to it.
6. *Fresh judge, the film.* It found ghosts in the sand from 1.5 to 6 s, a change of eye that lost its landmark, one name on the label while two eyes were mixed, atoms that seemed not to match the bumps before them, a glow that went out in six frames, and a last frame inside the nucleus. Causes: the line of sight turned a little between 60 and 2 mm, so neighbouring keys did not lie on one another; the drawn view showed three sheets of atoms at once. Changed: one line of sight with a far eye; the probe takes over while the plateau is still in view; both eyes are named while they change; upper atoms stand out; a slower fall of brightness; the end comes while the nucleus is whole. The new film was measured, and looked at by us, not by a seventh judge.


## 11. Weak points

- The leaf is the thinnest at arm's length: its light is worked out on a flat sheet, not traced.
- Neighbouring pictures of the leaf and sea ladders look at the same address, but the step from light to a slice, and from a membrane's side to its face, is a cut, not one motion. Only sand has the unbroken clip.
- Electron density is a sum of lone atoms: the build-up of charge in the Si-O bond, a few hundredths of the density, is missing.
- **The film does not yet meet the plan's rule for jumps.** Frame against moved frame, the middle change of brightness is .0055 of full, the worst .066 (at 1.9 um, electrons to probe; next 2.7 and 2 pm), so the worst frames stand out by twelve times. It is a cross-fade of two kinds of picture, not a break in place.
- One stuck chip shows an unexplained black face under electrons in the film.
- The film starts at a hand's breadth of sand, not at a hand: no hand was drawn.
- Light on sand is still a little grainy, and its grains look frosted rather than glassy at 1 mm.
- Judges still call the copepod, the comb jelly and the pond's desmids drawings.
- A knocked beach grain would seldom keep such clean growth ledges, and real quartz in air wears a disordered, wet skin; our place is the best place on the grain.
- Brightness in the drawn part of the film follows the picture: a fall in it is a change of exposure, not of charge. The label does not say so.
- Molecules in the crowd are lumps with the right size and number.
- Metals and their free electrons, crystal faults other than steps and screws, blood, wood, feather, soil and the animal's own skin are in the research but not drawn.
- Sizes of the smallest marks on sand were not found; ours are guesses between the published ones.

## 12. Sources

All SEARCH unless marked.

| Source | Used for |
|---|---|
| [Quartz grain microtextures, Mexican beaches](https://rmcg.unam.mx/index.php/rmcg/article/view/354), [another study](https://link.springer.com/article/10.1007/s12517-022-10334-9), [SEM of quartz sand](https://www.hajim.rochester.edu/optics/sites/cml/opt307/spr15/lin/index.html) | blows, conchoidal scars, dishes |
| [Growth faces of natural quartz by AFM](https://www.osti.gov/biblio/949484) | terraces 0.1 to 1 um, steps one to several cells (the search gave this without saying which page) |
| [Ledges and etch pits on quartz](https://pubmed.ncbi.nlm.nih.gov/17816189), [dissolution of quartz faces](https://www.pnnl.gov/publications/defect-distribution-and-dissolution-morphologies-low-index-surfaces-alpha-quartz) | ledges under 1 nm, 10 to 90 nm apart; pits at faults |
| [Growth spirals on natural quartz, 1965](https://www.degruyterbrill.com/document/doi/10.1524/zkri.1965.121.2-4.297/html), [steps on a phosphate crystal](https://pubs.rsc.org/en/content/articlehtml/2021/ra/d0ra08968k) | spirals on the rhomb face; step equals sheet spacing |
| [Alpha quartz data](https://soilsfacstaff.cals.wisc.edu/facstaff/barak/virtual_museum/alpha-quartz/alpha-quartz_data.html), [structure type](https://som.web.cmu.edu/structures/S097-alpha-quartz.html), [review](https://arxiv.org/pdf/1612.07049) | cell and places of atoms |
| [Charge in stishovite](https://journals.iucr.org/a/issues/2000/s1/00/a28893/a28893.pdf), [bonded interactions in silica](https://www.pnnl.gov/publications/bonded-interactions-silica-polymorphs-silicates-and-siloxane-molecules) | what our sum of atoms leaves out |
| [Electron damage of zeolites](https://resolve.cambridge.org/core/journals/mrs-online-proceedings-library-archive/article/electron-irradiation-of-zeolites/0B5C4A99D2641D0E23C4F1D3BD220104), [of quartz](https://link.springer.com/doi/10.1007/BF00202027) | why no electron photograph of its atoms |
| [Ptychography at the limit of lattice vibration](https://arxiv.org/pdf/2101.00465) | under 20 pm of blur |
| [Pentacene by AFM](https://www.nature.com/articles/nmeth1109-792.pdf), [false bonds](https://ar5iv.arxiv.org/html/1410.1933) | what a probe does and does not show |
| [Hydrogen under magnification](https://www.physics.purdue.edu/~robichf/papers/prl110.213001.pdf) | the nearest thing to a photograph of a state |
| [Corral of iron on copper](https://www.doi.org/10.1038/363524A0), [review](https://aip.brightspotcdn.com/PTO.v46.i11.17_1.online.pdf) | electrons of a metal as waves |
| [Secondary electrons, topographic contrast](https://arxiv.org/pdf/2511.14491v1), [detectors](https://www.uvic.ca/research/advancedmicroscopy/assets/docs/camtec/2010/secondary_electron_detectors.pdf), [practical notes](https://www.globalsino.com/EM/page4855.html) | 1/cos law, escape depth, bright edges |
| [Soft X-ray cell tomography](https://pmc.ncbi.nlm.nih.gov/articles/PMC3927064) | 25 nm, carbon ten times water |
| [NIST atomic tables](https://math.nist.gov/DFTdata/atomdata/narrative.html) | check of `atoms.py`; the energies themselves PRIOR |
| [Structure of water by X-rays](https://escholarship.org/content/qt86z7z9r1/qt86z7z9r1.pdf?t=lnq8k3) | peaks at 2.80 and 4.5 A |
| [Hydrogen disorder in ice](https://arxiv.org/pdf/1504.04158) | ice rules |
| [Sacks of the chloroplast](https://pmc.ncbi.nlm.nih.gov/articles/PMC2879734), [spinach, 2025](https://elifesciences.org/reviewed-preprints/105496) | 15.7, 4.5, 3.2 nm; pairs of photosystem II, evenly spread |
| [AFM of grana](https://pmc.ncbi.nlm.nih.gov/articles/PMC4145131), [packing](https://pmc.ncbi.nlm.nih.gov/articles/PMC3234741) | 3 to 5 nm proud, 16 to 20 nm wide |
| [Stomata of Arabidopsis](https://pmc.ncbi.nlm.nih.gov/articles/PMC519085/table/tbl1), [leaf sections](https://pressbooks.online.ucf.edu/bsc2011c/chapter/30-4-leaves/) | 100 pores a mm2 |
| [Coscinodiscus: three layers](https://pmc.ncbi.nlm.nih.gov/articles/PMC4496668/figure/f1), [pores](https://www.nature.com/articles/s41598-021-94069-9.pdf) | 2 um, 400 and 200 nm; holes 1300, 250 and 50 nm |
| [Ultrastructure of Pelagibacter](https://pmc.ncbi.nlm.nih.gov/articles/PMC5244296) | volume .037 um3: ours is .036 |
| [Drag of the small](https://arxiv.org/pdf/2410.20648), [swimming](https://arxiv.org/pdf/0812.2887), [run and tumble](https://en.wikipedia.org/wiki/Run-and-tumble_motion) | no coasting; runs of 1 s at 20 um/s |
| [Macromolecules in cytoplasm](https://bionumbers.hms.harvard.edu/bionumber.aspx?id=112267), [share of room](https://bionumbers.hms.harvard.edu/bionumber.aspx?id=110500), [ribosomes](https://bionumbers.hms.harvard.edu/bionumber.aspx?id=109049) | 200 to 300 g/l, 20 to 40 %, 18 000 |
| [Blood cells](https://www.histologyguide.com/EM-view/EM-206-red-blood-cells/07-photo-1.html), [feather barbules](https://pmc.ncbi.nlm.nih.gov/articles/PMC3107640) | read, not drawn |
| [Fumed silica](https://en.wikipedia.org/wiki/Fumed_silica) | beads and chains of smoke; ours are far larger, as from a slow flame (OURS) |
| [Proton radius](https://arxiv.org/pdf/1510.01293), [charge of nuclei](https://arxiv.org/pdf/2505.04876), [archive](https://discovery.phys.virginia.edu/research/groups/ncd/index.html) | section 5; parameters PRIOR |
| [Clusters in oxygen-16](https://news.ncsu.edu/2014/03/tp-lee-oxygen/), [carbon-12](https://www.nature.com/articles/s41467-023-38391-y.pdf) | nuclei are not smooth inside; not drawn |
| [Pressure in the proton](https://www.nature.com/articles/s41586-018-0060-z), [glue](https://link.springer.com/article/10.1038/s41586-023-05730-4), [spin](https://arxiv.org/pdf/2003.08486), [size of quarks](https://ar5iv.arxiv.org/html/1604.01280) | section 5 |
| [Powers of Ten](https://www.loc.gov/exhibits/eames/science.html), [Scale of the Universe](https://www.scientificamerican.com/blog/symbiartic/an-interactive-scale-of-everything-in-the-universe/), [ScaleTrotter](https://arxiv.org/pdf/1907.12352), [cellVIEW](https://diglib.eg.org/bitstream/handle/10.2312/vcbm20151209/061-070.pdf), [survey](https://hal.archives-ouvertes.fr/hal-01873724) | section 6 |

**To allow for a next pass:** pmc.ncbi.nlm.nih.gov, arxiv.org and a site with free micrographs, so that numbers can be read in full and pictures looked at beside ours.

## 13. Running it

`./build.sh`, then `python3 quartz.py out 640 480 .35`, `leaf.py`, `sea.py`, `alien.py`, `pond.py`, `crowd.py`, `face.py`, `states.py`; `clip.py keys dir 0 85` and `clip.py film dir out.mp4`; `python3 gpu/check.py out`. Tests: `node --test tests/zoom.test.ts`, `python3 -m unittest tests/test_matter.py`.
