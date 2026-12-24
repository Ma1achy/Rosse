# Birds: one record, many kinds

23 to 24 Dec 2026. Job `birds`. Code: `photoreal/tools/objects/birds/`. Pictures: branch `cloud/birds-images`.

**What to know first**

- Every bird comes from one record of 84 numbers, a coat painted in pigments, and a seed. One body, one feather, one wing and one flight rule serve all of them. There is no model per species.
- There are 73 real kinds and 4 imagined ones. The imagined ones are marked in the record (`real: false`) and are left out unless asked for.
- No place owns a list of birds. Each kind states its needs, and `live::suits` asks the point itself.
- The pictures come from our own path tracer on a processor. They are the reference for the engine. **Nothing here has run on a graphics card, and no time per frame has been measured.**
- **No paper could be opened.** The network refused every site that was tried (PubMed Central, Zaragoza, White Rose). Everything below rests on search summaries and memory. Reading them in full is still owed.
- A judge who had not seen the work scored eight draft portraits 2 to 4 out of 10. Its first three faults were then worked on. **It has not judged the final pictures.**

**Labels.** SEARCH: read only as a search summary. PRIOR: memory. DERIVED: worked out here. COUNTED: counted by our own code. OURS: our choice.

## 1. The record

`genome.rs` holds the numbers, `kinds.rs` the kinds. A kind says only where it departs from its founder: `root` > `duck` > `diving duck` > `goldeneye`. There are 13 founders below the root.

| Group | Numbers |
|---|---|
| Body | mass, width and depth to length, fullest point, keel, air held by feathers, density |
| Neck, head | length, thickness, spread into the breast; size, length, crown, brow, cheek, nape |
| Bill | length, depth, width, tip width, bend and where it starts, hook, nail, bag, casque, knob, flatness |
| Eye | size, place, how far both look ahead, ring |
| Wing | span, aspect ratio, pointed or round, slots, share beyond the wrist, arm feathers, how far the folded tip passes |
| Tail | length, fork or wedge, outer and middle streamers, width, number, held angle |
| Leg, foot | shank, bare share, thickness, place of the hip, toe length, web, lobes, hind toe, claw, two toes back |
| Plumes | crest, back plumes, ruff, train, facial disc |
| Habits | pitch, neck carriage, crouch, gliding, bounding, diving, wariness, warmth |

**What follows from what**

| Result | Rule | Label |
|---|---|---|
| Body length | volume = mass / density x (1 + air in feathers); solved for trunk, neck and head together | DERIVED |
| Span, wing area over all kinds | exponents 0.39 and 0.72 of mass; ours are tested to lie within 0.06 and 0.10 | SEARCH |
| Cruising speed | 4.3 x (wing loading)^0.31, radar on 138 kinds; other weight and air by the square root | SEARCH |
| Stroke angle | 67 x span^-0.24 degrees | SEARCH |
| Beats a second | from a Strouhal number of 0.21, or 0.25 for bounding fliers | SEARCH |
| Shank thickness | mass^0.36. Owls were measured at 0.43 | PRIOR |
| Birds in a km2 | log D = 1.96 - 0.49 log M, times food. The source warns it is weak without raptors | SEARCH |
| Flight distance from people | mass^0.28. Larger birds go sooner; no exponent was found | PRIOR |
| Waterline | the water pushed aside weighs as much as the bird, found from the drawn shape | DERIVED |

Sizes of each kind are typical adult values from memory (PRIOR), rounded. AVONET could not be opened. Proportions of trunk and head, and every pigment dose, are ours by eye.

**One animal** (`one`): size moves all parts together (2.2 % spread), ratios move a little apart, pigment doses more. Hens have their own coat where the sexes differ. Chicks are small, big-headed and downy.

**A kind nobody named** (`drawn`): a point between two relations, with its own spread and some regions of the coat exchanged. This gives new mixtures, not new plans. That is the main limit of the generator.

## 2. Feathers

- **Shape.** A vane is a bent strip laid on the body at its own height. Rows are staggered. A vane that cannot lie on the body is not laid.
- **Edge.** Near the edge the barbs part, bundle and thin out. This is decided when a ray meets the vane, so it costs no geometry.
- **Pattern.** Bars, streaks, scales, tips, spots, eyes and mirrors are closed forms along growth time and across the vane. The idea is from Prum and Williamson 2002 (SEARCH). We do not run their equations.
- **Borders.** A colour border runs through a feather where it lies on the body, not round whole feathers. This removed the jagged edges the judge named.
- **Colour.** Only amounts are stored: dark and rusty melanin, yellow and red carotenoid, ordered scattering (blue), and the thickness of the layer over the barbules (gloss). Kubelka and Munk's closed form turns them into reflectance at any wavelength. Melanin falls off as an exponential (SEARCH). The slopes and the carotenoid edges are PRIOR.
- **Gloss.** One film with a sharpened peak stands in for the stack measured in mallards (SEARCH). It turns from green to blue when seen aslant. Its strength is OURS.
- **Shine of barbs.** Barbs are rods, so the mirror direction is turned at random about their length.

## 3. Wings, legs, water

- **Closed wing.** Hand feathers, arm feathers, five rows of coverts and the long inner feathers lie as sheets on the flank, each at its own height.
- **Open wing.** Shoulder, elbow and wrist carry ten hand feathers and 6 to 32 arm feathers. Each lies over the next one outward.
- **Gap.** A wing is either closed or open. The fold between the two is not modelled as one motion.
- **Neck.** A curve that keeps its length, solved for each pose.
- **Walking.** The planted foot stays put and the head holds still, then darts (SEARCH). Both are tested.
- **Afloat.** Waterline from mass; feet paddle under it, webs open on the push and closed on the return. Wet feathers shine and hold beads.
- **Wake.** Kelvin's closed form gives both trains of waves. Rings come from paddling, landing and running.
- **Diving.** By foot or by wing, with a trail of bubbles.

The three numbers for light in water are held here because `planet-water` (cloud/ocean-2) is not on this branch. **They should be replaced by that module.**

## 4. Where they live

`Needs` holds food, nest, warmth, water depth, salt, cover, reeds, party size, space and share of the year. `suits` multiplies them, so one missing need bars the kind. A wader goes no deeper than its legs. Ice shuts the water. A cliff bird needs a cliff within an hour's flight. `settle` places a party on a fixed lattice, so the same seed gives the same birds.

Built: colonies on ledges by room and spacing, mixed feeding flocks, share present by month, flight distance as a number.
Not built: fleeing as a motion, hunters, weather, roosts at dusk.

**Crowding in the pictures.** The lake and the marsh hold far more birds than the density law gives: 1500 and 3600 times. That stands for a day when many birds have gathered. It is a choice for the picture, not a result.

## 5. Detail and cost (COUNTED)

| Mallard, wings open | Triangles | Feathers and parts | MB |
|---|---|---|---|
| detail 1, to about 5 m | 790 942 | 14 379 | 25.9 |
| 0.3, about 22 m | 116 270 | 6 585 | 4.6 |
| 0.1 | 25 109 | 2 106 | 1.1 |
| 0.05 | 8 221 | 825 | 0.33 |
| 0.004, over 100 m | 1 730 | 228 | 0.08 |

MB assumes packed data (36 bytes a point, 6 a triangle, 96 a feather); the tracer itself holds more. Detail follows the size of one feather on screen, at 3024 pixels and 60 degrees.

**10 000 birds.** 72 shared shapes (6 birds x 12 steps of the beat), one matrix each (48 bytes, 0.48 MB in all). The flock picture held 112 183 triangles and placed 15.6 million, **too many for the budget of 1 ms**. Still needed: a form of about 40 triangles for birds under 12 pixels, then the density form. `live::cover` gives the share of a pixel that a flock covers, but it is not drawn yet.

**Shader steps for one feather pixel, reference tracer:** one pattern, up to 9 reflectances, 2 noise reads for the edge, 4 for tone and barbs. An engine version should store the pigment result per feather and band.

**Band change** redoes only reflectance. Nothing is grown again.

**No popping is not shown.** Levels are chosen per bird and there is no blend between them.

## 6. How others do it

| Source | What we take |
|---|---|
| Surface model for pennaceous feathers, SIGGRAPH 2024 (SEARCH) | barbs and barbules mixed by share of area, not drawn one by one |
| Rock dove neck feathers, 2022 (SEARCH) | lobes for cortex, medulla and gaps |
| Iridescent feathers with diverse structures, SIGGRAPH Asia 2024 (SEARCH) | spread of layer thickness from barbule to barbule |
| DreamWorks feather system, 2019 (SEARCH) | up to 25 000 feathers a bird is normal in film |
| MPC feather system, 2019; Pixar talk, 2026 (SEARCH) | crossing feathers are the main cost. We lay them on the body instead |
| Flock demos on graphics cards (SEARCH) | 10 000 with instancing on a common card, by hobby projects only |

## 7. Tests

`cargo test`: 23 tests. Scaling of span and area, speed and beat, size from mass, floating by weight, divers lower than dabblers, feet on the ground for all kinds, planted foot and still head, neck length, needs that bar and admit, waders by leg length, spacing and repeatable seeds, spread inside a kind, no more light back than arrives, marks of each pigment, one heat law, size kept at lower detail, skein spacing, every point a number, spray.

They found real faults: points that were not numbers along every bill, and swans drawn 40 % over their volume.

## 8. Rounds

1. First body, coat and wing. Faults: scaled skin, flank gone, neck like a pipe.
2. Coat smoothed, wings under the flank feathers, bank and boughs. Faults: owl's face, purple crows.
3. All kinds drawn small; colours and proportions put right. Places grown and filled by needs.
4. Full-size portraits. Faults: feathers standing up at the neck, dark specks on bills. Tests written.
5. Blind judge: colour borders, broken geometry at the neck, scaly surface, eyes like buttons. The first two were fixed, the third eased, brows added for hunters.
6. Breast closed in front, wings held out properly, cheaper far form.

## 9. What still looks wrong

Worst first.

1. **Coat up close.** Vanes still read as scales or flakes on the breast of ducks, puffins, robins and eagles. Real contour feathers melt into each other.
2. **Joints at the neck.** Small dark chips and stray white pieces remain where neck, breast and back meet (mallard, eider).
3. **Heads.** Bills are fitted cones. The eider's wedge is wrong. Small eyes lack a clear glint. Lids are plain rings.
4. **Long necks are hoses.** Swan, heron, flamingo and pelican lack the kinks and thickness changes of real vertebrae. The swan's neck leans back too far, and its head is small.
5. **Weak kinds:** golden eagle (nape feathers like loose chips), eider (crumpled back), hummingbird, owls.
6. **Outlines.** Not every kind can be told by shape alone. Mallard, teal, pochard and shoveler are close to each other. So are the two gulls and the fulmar, and the robin, blue tit and goldfinch. From below, with wings open, many more can be told apart. That view also shows a pinched waist between the tail coverts and the tail, and spans drawn 3 to 9 % short of the record for most kinds.
7. **Closed wings** of floating birds are almost hidden. The mallard's green wing patch shows as a scrap.
8. **One kind.** The 48 mallards differ in size, sex, dose and what they are doing. They do not yet differ in age, wear or moult.
9. **Waterline** is a clean cut, with no wetting or rise of the water against the feathers.
10. **Take-off clip:** splashes come and go between frames.
11. **Seeds** give mixtures of relations, some with patchwork coats (9, 14, 27 and 41 on the sheet).
12. **Grain.** 8 to 48 rays a pixel, no smoothing. The lake is the noisiest.
13. **Thermal picture** has flat temperatures: one value for the coat, bill, eyes and legs. `coat_temp` gives the law but is not used in the picture yet. Feathers reflect 4 % there (OURS).

Not shown at all: moult, hovering, stoops and plunges as clips, birds asleep in numbers, any reaction.

## 10. What the next pass should do

1. Read the papers in full, and replace remembered sizes with AVONET.
2. Head: lids and sockets as skin, bill growing out of the face, gape.
3. A fold for the wing that runs from open to closed in one motion.
4. Forms for 40 triangles and for density, with a blend between levels, and a clip that shows no jump.
5. Reactions to the viewer, hunters and weather; roosts.
6. More founding plans, so that seeds give plans nobody typed.
7. The shared water module, and the shared life core once it exists. None was found on `earth-animals` or `alien-lands`, and `alien-seas-2` does not exist yet.

## 11. Shared files

None were changed. Read from other jobs: `animals` (vectors, flock rule, ground file) and `living-ground` (boxes, plant scenes, sky, film step).

## 12. Sources

All SEARCH.

1. [AVONET, Tobias and others 2022](https://ora.ox.ac.uk/objects/uuid:90e8ab5a-d07f-4e4a-b18b-fb28f0367337): what is measured for 11 009 kinds; the table itself was not reached.
2. [Flight speeds among bird species, Alerstam and others 2007](https://journals.plos.org/plosbiology/article/info:doi/10.1371/journal.pbio.0050197): cruising speed against wing loading.
3. [Strouhal number and stroke angle, Nudds, Taylor and Thomas 2004](https://www.biology.ox.ac.uk/node/1030801): beats a second, stroke angle.
4. [Cruising at a tuned Strouhal number, Taylor and others 2003](https://www.biology.ox.ac.uk/node/1030831): range 0.2 to 0.4.
5. [Wing scaling, summary in PMC10474823](https://pmc.ncbi.nlm.nih.gov/articles/PMC10474823): span M^0.39, area M^0.72.
6. [Surface model for pennaceous feathers, SIGGRAPH 2024](https://zaguan.unizar.es/record/145695/files/texto_completo.pdf): barbs, barbules, medulla.
7. [Rendering iridescent rock dove neck feathers, 2022](https://light.informatik.uni-bonn.de/?p=852): lobes of one feather.
8. [Digitally rendered iridescent feathers, Cornell 2024](https://news.cornell.edu/index%2ephp/node/330121): variation between barbules.
9. [Reaction and diffusion in feathers, Prum and Williamson 2002](https://pmc.ncbi.nlm.nih.gov/articles/PMC1690965): pattern as growth.
10. [Structural colours of mallards, Stavenga and others 2017](https://link.springer.com/doi/10.1007/s00359-018-1295-8): multilayer account of green heads.
11. [Duck speculum, 2012](https://pmc.ncbi.nlm.nih.gov/articles/PMC3405756): film over a lattice of melanin.
12. [Melanin forms and colour of feathers](https://pubs.rsc.org/en/content/articlehtml/2016/ra/c6ra17463a): slope of reflectance.
13. [Buoyancy of ducks, Stephenson and others 1989](https://cob.silverchair.com/jeb/article-pdf/147/1/507/2548741/jexbio_147_1_507.pdf): 0.623 kg in 918 cm3.
14. [Diving birds and buoyancy, Ribak and others 2010](https://pmc.ncbi.nlm.nih.gov/articles/PMC2935360): divers hold less air.
15. [Foot swimming of grebes, Johansson and Lindhe-Norberg](https://cob.silverchair.com/jeb/article-pdf/204/10/1687/3144399/jexbio_204_10_1687.pdf): feet sweep sideways.
16. [Upwash in ibis formation, Portugal and others 2014](https://www.nature.com/articles/nature12939): wingtip beside wingtip, beats in step with the wake.
17. [Topological flocks, Ballerini and others 2008](https://pmc.ncbi.nlm.nih.gov/articles/PMC2234121): six to seven neighbours.
18. [Head bobbing in quail](https://pmc.ncbi.nlm.nih.gov/articles/PMC3987125): hold and thrust.
19. [Neck vertebrae of birds](https://pmc.ncbi.nlm.nih.gov/articles/PMC6549945): 10 to 26, S shape.
20. [Range of motion of 61 wings, Baliga and others 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6810231): soaring wings are held stiffly.
21. [Owl hind limbs, Madan and others 2017](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5361165/): shank width M^0.43.
22. [Population density and body size in birds, Juanes 1986](https://www.journals.uchicago.edu/doi/10.1086/284613): log D = 1.96 - 0.49 log M.
23. [Flightiness of birds, Blumstein 2006](https://blumsteinlab.eeb.ucla.edu/wp-content/uploads/sites/104/2017/05/Blumstein2006-AB.pdf): large birds flee sooner.
24. [Wave riding by ducklings, Yuan and others 2021](https://strathprints.strath.ac.uk/id/eprint/78035): young in a line behind the mother.
25. [Kelvin wake pattern](https://en.wikipedia.org/wiki/Kelvin_wake_pattern): wedge of 19.47 degrees.
26. [Feather wettability, PMC4032543](https://pmc.ncbi.nlm.nih.gov/articles/PMC4032543): drops stand on air pockets; why cormorants dry.
27. [Dynamic soaring, PMC5840797 and others](https://pmc.ncbi.nlm.nih.gov/articles/PMC5840797): cycle of about 10 s, height about 10 m.
28. [Heat from legs and bills, PMC8165734 and McQueen and others 2023](https://pubmed.ncbi.nlm.nih.gov/37990562/): legs cooler than the coat in the cold; bill about 2 C above it.
29. [Hummingbird feather system, DreamWorks 2019](https://research.dreamworks.com/wp-content/uploads/2019/10/talk_hummingbird_abstract.pdf): 25 000 feathers a bird.
30. [Groomed feathers, MPC 2019](https://history.siggraph.org/?p=82813): crossing feathers.
