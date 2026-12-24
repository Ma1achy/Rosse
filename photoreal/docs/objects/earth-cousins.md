# Earth cousins

Worlds much like Earth but not Earth, with life that began as Earth's and drifted. Code: `photoreal/tools/objects/life-core/kinship.ts` and `earth.ts` (the drift), `photoreal/tools/objects/earth-cousins/` (worlds, placing, pictures). Pictures and clips: branch `cloud/earth-cousins-images`. First pass, 24 December 2026.

**Labels.** SEARCH: read only as a search summary; no paper was opened in full. PRIOR: memory. LAW: arithmetic from physics. COUNTED: by our own code. OURS: our choice.

## 1. In short

1. **One number, `kinship`.** 1 gives Earth's own genome back unchanged, for any world (test). Below .08 nothing of Earth's plan is left and `founders()` of life-core draws the life. Between them one function lets a genome drift.
2. **Drift has three causes, and each change keeps its reason:** a *law* the world asks for, the *line's* own chance direction, or a *new use* for an old part. `tell()` prints them; every world's list is beside its pictures.
3. **A line walks one road.** Its chance direction is drawn once and does not depend on kinship, so the same seed at .8, .6, .4 and .2 is one family. A new part, once begun, stays (tests).
4. **Nothing is a filter.** Every step grows the body, tree or flower again from changed numbers. Colour comes from pigments under the star, or, for hair, from the nearest that two hair pigments come to the ground behind the animal.
5. **Six worlds** are written as conditions only. None lists a plant or an animal.
6. **Nothing has run on a graphics card.** The pictures come from the path tracer of the plant and animal jobs. Costs are counts.

`kinship` belongs to `imaginedLife`: off by default, only on habitable worlds. The switch itself is in `cloud/alien-lands` (`world.ts`, `grows()`); this branch does not hold it yet, so here only the picture tool calls the drift.

## 2. How it fits together

| Part | File | What it does |
|---|---|---|
| Earth at kinship 1 | `life-core/earth.ts`, `earth-birds.json` | 3 four-legged builds, 73 birds with 84 numbers each, the plant job's trees and shrubs, its meadow herbs, each with what it asks of a place |
| Drift | `life-core/kinship.ts` | `driftBeast`, `driftBird`, `driftTree`, `driftHerb`; `LAW`; reasons |
| Worlds | `earth-cousins/worlds.ts` | conditions; which of Earth's kinds could have come from there; individuals |
| Placing | `earth-cousins/build.ts` | ground, plants by their wants, animals by theirs, sight lines, the view |
| Beasts | `earth-cousins/src/beast.rs` | the deer plan of `animals` with a third leg pair, sail, web, hump, nose, dewlap, helmet, nose horn, second horns, marks, mane, shag |
| Birds | `earth-cousins/src/fowl.rs` | the bird job's genome with numbers changed, as triangles that share a picture with beasts and plants |
| Sheets, clips, counts | `sheet.ts`, `clip.sh`, `cost.ts` | |

Small openings made in other jobs' code, for their owners: ten spare bones and `Plan::mid` in `animals` (off unless set); `horn` made public there; in `living-ground`, `look.turf`, `Herb.pigment`, `Species.tips` and `adopt()`. With none of them used, nothing changes; both jobs' tests pass.

`alien-lands` is brought in as files (`life-core/`, `net.ts`, its versions of six `living-ground` files), not as a git merge. Its tracer changes and the animals job's touch the same lines; a merge keeping one side would have marked the other as merged and lost it. Whoever joins the branches must merge `living-ground/draw/src/main.rs` and `scene.rs` by hand.

## 3. The laws

| Condition | What answers | Rule | Label |
|---|---|---|---|
| Pull | height of animals | g^-0.5 | LAW in kind, exponent OURS |
| | leg length, neck, bone thickness | g^-0.6, g^-0.5, (M g L)^(1/3) | LAW, amounts OURS |
| | tree height; trunk; spread | g^-0.6; for that height; g^-0.22 | water lifting SEARCH, buckling PRIOR |
| Mean warmth | ears, tail, bill, legs | longer when warm (Allen) | SEARCH: well supported, bills most |
| | body size | 1 % a degree in length (Bergmann) | SEARCH: weak, many exceptions |
| | leaf length | rises with warmth and wet, falls in cold nights and dry heat | SEARCH |
| Winter | coat depth, shag, mane, chambered nose, hump | depth for the same heat loss | SEARCH for insulation, rest PRIOR |
| Air | heaviest flapping bird; wing area; leaf size | 16 kg x (rho/g^3)^0.55; S = 2 m g/(rho v^2) | 16 kg SEARCH, exponent weakened (OURS) |
| Star | leaf pigments | below 5300 K a red accessory pigment or a dark all-taking one; above 6050 K yellow screens | SEARCH for direction, amounts OURS |
| Soil | green against gold and crimson | little nitrogen, little chlorophyll | PRIOR |
| Frost in light | bronze evergreens | red screen | SEARCH: disputed for autumn leaves |
| No seasons | evergreen | swing under 6 C | PRIOR |
| Isolation | size toward 1 kg; grazing birds with small wings and heavy legs; tangled small-leaved shrubs | Foster's rule; moa | SEARCH; the shrubs are disputed |
| Hunting, openness | stripes, spots, plates; group size; horns; display | Jarman's scheme | SEARCH, amounts OURS |

How far a law has been taken up is `1 - kinship^1.7` (OURS). Six legs have no example among backboned animals: they are OURS and labelled so in the printed reasons.

**Colour.** `hide()` tries 572 mixes of the two hair pigments and keeps the nearest to turf, dead leaves, soil and shade. Hair has no green or blue, so the miss is printed too. Petals are carotenoid and two forms of anthocyanin; the dye that stands out most from the world's own grass, to the eyes there, wins. Blue bare skin and blue feathers are scattering structure, not pigment.

## 4. The worlds

| World | Conditions | What answered |
|---|---|---|
| **Ember** | 4150 K, light .72, pull 1.10, day 41 h | wine-red and near-black woods, a lake, sail-backed oxen |
| **Stilt** | pull .42, air .85 | trees like masts, long-legged dark grazers with sails |
| **Deep air** | air 4.6, pull .82, 22 C | broad-leaved glades, stork- and vulture-like gliders over 20 kg, leaping grazers with skin between the legs |
| **Long winter** | mean -3 C, 44 C swing, snow .62 of the year | bronze evergreens, shaggy humped oxen with swollen noses, white owls |
| **Fowl isle** | never reached by mammals, sea all round | geese, peafowl and pigeons of tens of kilograms graze; tangled shrubs |
| **Gold lea** | 6650 K, no seasons, starved soil | gold and crimson meadows all year, long-horned antelope |

**Placing.** Plants stand by their own wants at their own point (the plant job's rule). A stem whose kind cannot stand in water is refused below the waterline plus 12 cm; `build.ts` stops if one is found. Animals are placed by dry footing, slope, cover, room among trunks and a clear sight line, then near their own. Where herds feed, tall grass is thinned: turf stays short. Picture choices, not rules of life: where the eye is, the hour, that a herd stands in view, and in portraits that the first animal stands side on.

## 5. Research

| Source | What we take | Label |
|---|---|---|
| [Kiang and others 2007](https://arxiv.org/abs/astro-ph/0701391) | pigments may peak in blue at F stars, red-orange at K, infrared at M | SEARCH |
| [Lehmer and others 2021](https://faculty.washington.edu/dcatling/Lehmer2021_Color_of_Alien_Plants.pdf) | the same trend with a finer model: red or just beyond for G, K and early M | SEARCH |
| [Kokshenev, elastic similarity](https://arxiv.org/abs/physics/0303074) | McMahon's law fits hoofed animals, not land mammals as a whole | SEARCH |
| [Biewener, scaling of support](https://www.sccs.swarthmore.edu/users/08/bblonder/phys120/docs/biewener.pdf) | larger animals stand straighter to keep bone stress down | SEARCH |
| [Dynamic similarity, reduced gravity](https://www.sfu.ca/locomotionlab/assets/dynsimwalk1997.pdf) | equal v^2/(g L) gives like gaits; not exact for running | SEARCH |
| [Benitez-Lopez and others 2021](https://www.nature.com/articles/s41559-021-01426-y) | the island rule holds across land vertebrates, stronger on small remote islands | SEARCH |
| [Lomolino and others 2012](https://www.brown.edu/Research/Sax_Research_Lab/Documents/PDFs/Lomolino%20et%20al.%202012%20-%20of%20mice%20and%20mammoths.pdf) | large shrink, small grow | SEARCH |
| [Allen's rule](https://pubmed.ncbi.nlm.nih.gov/34507845/) | appendages change with warmth, bills clearly | SEARCH |
| [Gloger's rule reviewed](https://zendy.io/title/10.1111/brv.12503) | the simple form may not hold: not used | SEARCH |
| [Koch and others 2004](https://www.nature.com/articles/nature02417) | 122 to 130 m as the ceiling for redwoods; pull adds .01 MPa a metre | SEARCH |
| [Dudley, giant insects and dense air](https://cob.silverchair.com/jeb/article/201/8/1043/7948/Atmospheric-oxygen-giant-Paleozoic-insects-and-the) | dense air gives more lift; a later check found the gain modest, so our exponent is weak | SEARCH |
| [Argentavis](https://pmc.ncbi.nlm.nih.gov/articles/PMC1906724), [feather replacement and size](https://pmc.ncbi.nlm.nih.gov/articles/PMC1941455) | steady flapping ends near 15 kg; soarers reach 70 | SEARCH |
| [Wright and others 2017](https://spiral.imperial.ac.uk/handle/10044/1/54224) | leaf size over 7670 species: warm and wet large, night cold and dry heat small | SEARCH |
| [Red leaves in autumn](https://pmc.ncbi.nlm.nih.gov/articles/PMC9291080), [against](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10177003/) | the light screen is argued both ways | SEARCH |
| [Winter fur in arctic mammals](https://apps.dtic.mil/sti/tr/pdf/ADA085976.pdf) | insulation follows depth; above fox size winter hair is of like length | SEARCH |
| [Zimova and others 2018](https://www.umt.edu/mills-lab/publications/zimova-et-al-2018-bioreview_color-molting-basis.pdf) | white winter coats are for hiding, timed by day length | SEARCH |
| [Moa and wiry shrubs](https://newzealandecology.org/node/5439), [climate instead](https://theconversation.com/how-the-ice-ages-spurred-the-evolution-of-new-zealands-weird-and-wiry-native-plants-188140) | tangled twigs cut what birds get; ice-age climate is the rival cause | SEARCH |
| [Brashares and others 2000](https://biology.ucr.edu/people/faculty/Garland/BrasEA00.pdf) | group size and body size go with feeding style and openness | SEARCH |
| [Glider skeletons](https://pmc.ncbi.nlm.nih.gov/articles/PMC8059613) | convergence is real but incomplete: long slender limbs | SEARCH |
| [Murray, coat patterns](https://www.math.ttu.edu/~anpeace/files/Math5354Papers/murray_SciAm.pdf) | spots, stripes and plates from two spreading substances | SEARCH |
| [Prum and Torres 2004](https://kuscholarworks.ku.edu/entities/publication/adbb78f3-5e7d-41c5-acc4-4f81d0049bf9) | blue mammal skin is ordered collagen, not Rayleigh scattering | SEARCH |
| [Iridescent feathers](https://par.nsf.gov/servlets/purl/10410844) | variation from barbule to barbule makes the look | SEARCH |
| [Neural spine sails](https://en.wikipedia.org/wiki/Neural_spine_sail) | display is favoured now, heat control doubted: our stored reason follows that | SEARCH |
| [Ruvinsky and Gibson-Brown 2000](https://sites.northwestern.edu/ruvinsky/files/2022/11/RuvinskyGibson-Brown-Development-2000.pdf) | how paired limbs may have been set; no case for a third pair was found | SEARCH |
| [Hecker and others 2008](https://chrishecker.com/Real-time_Motion_Retargeting_to_Highly_Varied_User-Created_Morphologies) | motion must be found from the body, since the body is unknown beforehand | SEARCH |
| [Sims 1994](https://course.khoury.northeastern.edu/cs5100f12/resources/reading/sims_creatures.pdf) | a body as a small record whose parts repeat | SEARCH |
| [Wilhelms 1994](https://tr.soe.ucsc.edu/sites/default/files/technical-reports/UCSC-CRL-95-01.pdf) | bones, muscle, then a skin drawn as one surface | SEARCH |
| [Runions and others 2007](https://www.algorithmicbotany.org/papers/colonization.egwnp2007.pdf) | branches compete for space (used by the plant job) | SEARCH |
| [Owens and others 2016](https://www.algorithmicbotany.org/papers/inflorescence.sig16.pdf) | dense flower heads | SEARCH |
| [Lengyel and others 2001](https://www.hhoppe.com/fur.pdf), [Huang and others 2025](https://sites.cs.ucsb.edu/~lingqi/publications/paper_rthairlod.pdf) | shells and fins; strands that thicken as they get fewer | SEARCH |

Patent met, claims not read: US 5511158 (evolving directed graphs). We evolve no graphs and pick nothing by a user's choice. A lawyer should look before release.

**Not done:** no photograph was looked at beside our pictures. Judging was by eye and memory.
