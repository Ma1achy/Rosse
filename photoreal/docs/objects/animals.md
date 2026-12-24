# Animals

Procedural animals for Earth-like worlds, on land, in the air and in the sea. Code: `photoreal/tools/objects/animals/` (Rust, no outside crates; CPU reference). Pictures and clips: branch `cloud/earth-animals-images`. First pass, 23 December 2026.

**What to know first**

- **One system.** Every animal is bones, flesh as volumes, a skin laid over the flesh, a covering (hair, feathers, scales, bare), a way of moving in closed form, and a list of needs. A kind is numbers. The imagined animals of `alien-seas` can move in as other numbers.
- **The grazer holds at first glance, not at a long look.** Fresh judges, who saw only the picture, said "a living deer" in the first second in rounds 5, 7 and 8; in round 9 one said a game model that passes as living only when small. Marks for "would I take it for a photograph", rounds 1 to 9: 3.5, 4, 4, 5, 6, 5, 5.5, 4, 5 of 10. Judges differ by about a point on like pictures, so the trend after round 5 is flat. Section 7 lists every round.
- **Nothing passed as a photograph.** On the scale 0 toy to 10 photograph, the best is the wide school at 6. Whale 5, near fish 5, grazer 5, herd and waterhole 4, flock and near bird 3.
- **Not good enough, kept only as code:** running deer (2), sea turtle (2), gazelle and large antelope near (3), butterfly (3). **Left out by us:** buzzard, midges, fox, wolf, marmot (the last three come out as deer in other coats). Ducks read as pigeons. **Not built:** rabbit, bees, crab, and landing and perching birds in a place.
- **No photograph and no paper could be opened.** This machine may not reach photo or journal sites. Section 2 lists what was found by search summary only. Nothing here was laid beside a real photograph. That is the first thing the next pass should do.
- **Nothing has run on a graphics card.** Costs are counts.

**Labels.** SEARCH: read only as a search summary. PRIOR: memory. DERIVED: arithmetic. COUNTED: by our own program. OURS: our choice.

## 1. How it works

| Part | File | What it does |
|---|---|---|
| Flesh | `loft.rs` | A loft is a bent axis with a cross-section that changes along it. Its points hang on bones. A muscle is a loft between two bones that thickens as it shortens. Parts melt into each other over a stated width |
| Plan | `deer.rs`, `head.rs` | Joints, 40-odd lofts, hollows and swellings, and the face: cheek, brow, lids round a real eyeball, nostrils, lip line. `Build` holds 28 numbers that make another kind or another individual |
| Skin | `skin.rs` | Found once in the resting body as a mesh. For a pose the bones carry it, then it is laid back onto the posed flesh, and the slide is evened out over neighbours. So skin moves over blade and muscle and does not tear |
| Coat | `coat.rs` | Direction, length, lift and two hair pigments at each point. Strands are real tapering rods. Ears, lashes, whiskers, hooves, wet nose, horns, antlers |
| Gait | `gait.rs` | Footfalls in closed form; legs solved backward from the planted hoof |
| Habits | `cast.rs` | Who stands where and what it does at time t; far form |
| Bird | `bird.rs` | Every feather is a bent blade: 10 primaries, 13 secondaries and tertials, 4 rows of coverts above and 2 below, 12 tail feathers, scapulars, 5 000 to 9 000 body feathers with loose barbs |
| Fish | `fish.rs` | Travelling wave, rayed fins, mirror scales |
| Groups | `flock.rs` | One rule for flock and school |
| Others | `more.rs` | Whale, turtle, butterfly, midges |
| Life | `life.rs` | Needs, numbers, sizes, flight distance, `animals` on or off |

The pictures are drawn by the path tracer of the plant job (`living-ground/draw`). It gained hair rods, feather, eye, nose, fin and scale surfaces, a lens that leaves sharp parts unfiltered, plants pressed aside by hooves, and water with a true surface window.

**Motion needs no memory.** Hoof k of a leg is planted where the path will be at the middle of that stance, so any moment can be asked for directly. Ear flicks, looks and tail flicks are drawn from the seed and the number of a time slot.

**Legs.** The foreleg is straight from elbow to fetlock while it carries weight, and folds only at the knee in swing. In the hind leg hock and knee move together, as their linkage makes them do in hoofed animals (PRIOR). If a leg falls short, the trunk sinks on that side.

## 2. Research

| Source | What we take | Label |
|---|---|---|
| [Alexander and Jayes 1983, through later papers](https://pmc.ncbi.nlm.nih.gov/articles/PMC3730652) | mammals of any size move alike at equal v^2/(g h). Stride 2.4 h Fr^0.34 and duty factors are PRIOR: no source opened gave them | SEARCH, PRIOR |
| [Heglund and Taylor 1988](https://cob.silverchair.com/jeb/article-pdf/2638526/jexbio_138_1_301.pdf) | stride frequency at like speeds falls as mass^-0.15; trot to gallop speed rises as mass^0.22 | SEARCH |
| [Hildebrand 1977](https://www.originalwisdom.com/wp-content/uploads/bsk-pdf-manager/2019/04/Hildebrand_1977_Analysis-of-Asymmetrical-Gaits.pdf), [Biancardi and Minetti 2012](https://www.originalwisdom.com/wp-content/uploads/bsk-pdf-manager/2019/10/Biancardi-and-Minetti_2012_Biomechanical-determinants-of-transverse-and-rotary-gallop-in-cursorial-mammals.pdf) | order of feet; two forms of gallop with different duty factors | SEARCH |
| [Wilhelms and Van Gelder 1997](https://tr.soe.ucsc.edu/sites/default/files/technical-reports/UCSC-CRL-97-10.pdf) | muscles over bones that change shape with the joints | SEARCH |
| [Vaillant and others 2013](https://hal.archives-ouvertes.fr/hal-00819270) | skin carried by bones, then set onto a field; our version differs (no history, slide evened over neighbours) | SEARCH |
| [Campione and Evans 2012](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3403949/) | limb bone girth follows mass across four-legged animals; the reason `bone` rises with size | SEARCH |
| [Roe deer sizes](https://animaldiversity.org/accounts/Capreolus_capreolus/) | shoulder 63 to 84 cm, ear 12 to 14 cm, 17 to 30 kg; ours is a larger deer, 0.90 m, with ears in the same proportion | SEARCH |
| [Bubenik 1996, hair of white-tailed deer](https://rcin.org.pl//Content/12666/PDF/BI002_2613_Cz-40-2_Acta-T41-nr6-73-82_o.pdf) | 2.0 to 4.5 guard hairs a square millimetre by region | SEARCH |
| [Yan and others 2015](https://sites.cs.ucsb.edu/~lingqi/publications/paper_fur.pdf) | animal hair has a wide scattering pith; so ours is a rod with a strong matte part, not a glass thread | SEARCH |
| [Cook and others 2007](https://graphics.pixar.com/library/StochasticSimplification/paper.pdf), [Pixar on Ratatouille](https://graphics.pixar.com/library/500MillionHairs/paper.pdf) | fewer, thicker hairs with the same cover as things get small | SEARCH |
| [Zhu and others 2022](https://sites.cs.ucsb.edu/~lingqi/publications/paper_fur_aggregation.pdf) | one thick rod can stand for a bundle; 3.8 to 13.5 times faster | SEARCH |
| [Disney on fur levels](https://media.disneyanimation.com/uploads/production/publication_asset/137/asset/lod_paper.pdf), [DNEG, 300 bison](https://www.dneg.com/wp-content/uploads/2022/11/2020.pdf) | crowds of furred animals live from thinning by size on screen | SEARCH |
| [Disney, flesh for Zootopia](https://media.disneyanimation.com/uploads/production/publication_asset/134/asset/flesh_final_2016_04_22_10_00.pdf) | muscles that act by stretch, a sliding layer, then fat: that is what gives weight | SEARCH |
| [Pennycuick 1990](https://cob.silverchair.com/jeb/article-pdf/150/1/171/2640396/jexbio_150_1_171.pdf) | wing beats 1.08 m^1/3 g^1/2 b^-1 S^-1/4 rho^-1/3 | SEARCH |
| [Streit and Heidrich 2002](https://diglib.eg.org:443/xmlui/handle/10.2312/8939), [Baron and others 2022](https://history.siggraph.org/learning/procedural-shading-for-rendering-the-appearance-of-feathers-by-baron-dhillon-and-patterson/) | shaft, vane and barbs as the parts of a feather's look | SEARCH |
| [Ballerini and others 2008](https://pmc.ncbi.nlm.nih.gov/articles/PMC2234121) | a bird answers six or seven nearest neighbours, whatever the spacing | SEARCH |
| [Bainbridge 1958](https://www.umesc.usgs.gov/data_library/fisheries/fish_passage/bainbridge.html) and later | a fish goes 0.6 to 0.8 of its length a tail beat | SEARCH |
| Videler and Hess 1984, through the reef job | side swing 0.02 - 0.0825 x + 0.1625 x^2 | SEARCH |
| [Jordan and others 2012](https://pubmed.ncbi.nlm.nih.gov/23160173/), [disordered layers](https://pubmed.ncbi.nlm.nih.gov/25339688/) | silver is many clear plates of mixed thickness; mirror at all angles | SEARCH |
| [Pitcher and Partridge 1979](https://link.springer.com/article/10.1007/BF00395444) | a herring takes 0.7 of its length cubed in a school | SEARCH |
| [Kelley and Ouellette 2013](https://www.nature.com/articles/srep01073) | midge swarms stand still, have no common heading, and keep one density | SEARCH |
| [Damuth 1981](https://pdodds.w3.uvm.edu/files/papers/others/1981/damuth1981a.pdf) | numbers fall as mass^-0.75; the constant 10^4.23 is PRIOR | SEARCH, PRIOR |
| [Lindstedt and others 1986](https://pdodds.w3.uvm.edu/teaching/courses/2009-08UVM-300/docs/others/1986/lindstedt1986a.pdf) | the well-known line for hunters' home ranges was printed ten times too high; we use the corrected one | SEARCH |
| [de Boer and others 2004](https://bioone.org/journals/wildlife-biology/volume-10/issue-1/wlb.2004.007/Flight-distance-in-roe-deer-Capreolus-capreolus-and-fallow-deer/10.2981/wlb.2004.007.full) | roe and fallow deer leave at 42 m upwind to 65 m downwind of a walker | SEARCH |
| [Bavarian Forest collars](https://bioone.org/journals/folia-zoologica/volume-62/issue-1/fozo.v62.i1.a10.2013/Activity-patterns-of-European-roe-deer-Capreolus-capreolus-are-strongly/10.25225/fozo.v62.i1.a10.2013.full) | 1 to 3 roe deer a square kilometre; active at dusk and dawn | SEARCH |
| [Red deer keep time with near neighbours](https://peerj.com/articles/344) | near animals do the same thing. **Not built** | SEARCH |

**Patents met, claims not read, kept away from:** US 10297065 (blend shapes with simulation), US 8290757 (deforming simulation meshes for posed characters), US 7042456 (modelling and rendering feathers). We use no blend shapes, no simulation, and no feather mesh bound to guide curves. A lawyer should look before release.

**Photographs.** Ten links for each kind were asked for. None could be opened, so none is listed as looked at. Judging was by eye, by memory of anatomy, and by fresh judges.

## 3. Life follows conditions

`life.rs`. No place owns a list of animals.

- **On or off.** `World::allows()` needs life, more than 8 kPa of oxygen and a mean of -20 to 45 C. The setting `animals` is on by default only there. Off: nothing is made and no plant is pressed aside, so the planet is the same.
- **A kind is one row:** mass, food, best warmth and tolerance, cover, steepest ground, distance to water, depth in the sea, snow, group size, day or night, flies or not. Fourteen rows exist. `suits()` multiplies them, so one missing need bars a kind.
- **Numbers.** Plant eaters: 10^4.23 M^-0.75 a square kilometre (M in grams), times plant growth against 0.6 kg of carbon a square metre a year. A meadow gives 1 to 5 deer a square kilometre, which fits the 1 to 3 counted in the Bavarian Forest. Hunters: 90 kg for each 10 000 kg of prey (PRIOR).
- **Rarity.** Groups are thrown by chance for each square kilometre at that density. In the test meadow most squares are empty, and the mean over 400 squares is right.
- **Size** rises a little with cold and food (OURS: 6 % for 10 C, 5 % for a doubling of growth).
- **Flight.** A deer leaves at about 48 m, spread 38 to 58; other sizes by mass^0.25 (OURS). The school opens round the eye at about 0.9 m. **Not built:** the change from standing to running away as the camera nears; the pictures place them by hand.
- **Marks.** Plants under a hoof lie flat and those beside lean away. **Not built:** trails, droppings, burrows, nests, grazed edges as fields on the ground.

`KINDS` and `densities` are not yet called by the planet. The pictures use hand-written casts, which say who stands where. That is a stage, not a rule.

## 4. Light and bands

- Nothing is stored as a colour. Hair and feathers hold two pigments. Their light comes from a two-flow layer over the pigments' absorption, at any wavelength (`reflect()`).
- **Near infrared.** Pigment absorbs far less there (powers -3.3 and -4.75 of wavelength, PRIOR), so a brown deer is pale and stands out less against bright leaves. The 1982 field work on finding deer by remote sensing could not be opened to check the figure.
- **Thermal infrared.** Coat 21 to 25 C, wet nose 27, eyes 34, in air of 17 C (PRIOR, not solved). A heat balance through coat depth is the next step.
- **No ultraviolet or radio values** were found. Feathers and scales do reflect in ultraviolet; ours are marked missing there.
- Suns: the picture tool holds one sun. The animals read it only through the tool's light call, so `many-suns` needs no change here.
- **Under water** the sun is bent and dimmed with depth, gathered by the waves, open water glows in every direction, and the surface shows its bright window with true reflection. Coefficients are PRIOR for clear coastal water. The `underwater` job's solved light field should replace this.

## 5. Cost at 3024 x 1890, as counts

COUNTED by the program at a picture 1600 wide. Hair count goes with size on screen, so at 3024 wide multiply the near rows by about 3.6 for the same `e`, or set `e` to 1.9.

| Animal, size on screen | Triangles | Strands | Memory as packed 8 B a vertex, 12 B a strand |
|---|---|---|---|
| Deer 1 000 px long | 83 000 to 100 000 | 400 000 | about 6 MB |
| Deer 180 px | 28 000 | 140 000 | 2 MB |
| Deer under 60 px | 500 to 900 | 0 | 10 kB |
| Deer under 20 px | 300 to 400 | 0 | 5 kB |
| Pigeon 400 px and more | 140 000 | 255 000 barbs | 5 MB |
| Pigeon in a flock, 30 m or more | about 25 000 | 0 | 0.3 MB |
| Herring near, middle, far | 20 000, 5 000, 1 500 | 0 | far and middle shapes are shared: 140 shapes serve the school of 1 500 |
| Midges, 400 | 3 200 | 0 | 40 kB |

- **Too much for the live engine as it is:** near feathers and hair. The engine wants cards or shells for hair under 300 px, a baked body plumage with only wing and tail feathers as shapes, and birds under 60 px as about 200 triangles. A flock of 70 with today's middle form is 1.7 M triangles.
- **One pose, near:** 90 000 points, each carried by 4 bones and laid on the flesh 3 times at about 5 distance reads each. That is 1.3 M distance reads a frame for one near deer, each over about 40 lofts of which 3 to 6 are close. Better: bake the slide for a dozen poses of the stride.
- **One error knob** `e` sets cell size, strand width, and the change to the far form.
- **Do the levels agree?** `levels.py` draws one animal at one place at three levels and compares them in linear light:

| Against the full form | Cover | Brightness | Light taken from the picture, shadow included |
|---|---|---|---|
| Deer, tubes with 6 sides | 1.05 | 0.99 | 1.07 |
| Deer, tubes with 5 sides | 0.99 | 0.99 | 1.00 |
| Large antelope, 6 sides | 0.93 | 0.96 | 0.95 |
| Large antelope, 5 sides | 1.04 | 0.94 | 1.06 |

The engine plan allows 1 %. So these are **not good enough yet**; they need a correction for each kind, as the plant job has. The change between levels is a switch, not a blend.

## 6. What we must build

| Piece | Exists | Missing | Inputs, seed | Cost | Needed at | Depends on | Cheapest | Better |
|---|---|---|---|---|---|---|---|---|
| Animal pass in the engine | nothing live | raster of skinned meshes, instanced | shapes, bone matrices | 35 matrices a deer | under 200 m | depth shared with plants | far form only | near form with hair |
| Hair and plumage near | strands, blades (reference) | shells or cards, a baked light table | pigments, flow | see section 5 | over 60 px | animal pass | tinted skin and a fringe | strands over 400 px |
| Skin slide | `skin.rs` | baked corrections by stride phase | plan | none a frame | over 150 px | skinning | bones only | baked |
| Level correction | `levels.py` | a gain for each kind; dithered blend | kind | none | all | - | one mean gain | by sun height |
| Placing | `life.rs` | calls from climate, land and niche maps; day's round between water, food and cover | conditions, seed | CPU, per square kilometre | all | `niches` | groups at rest points | paths over the day |
| Reaction | flight distance | start of flight as a closed form in time since the camera came near | camera path | none | under 100 m | placing | all leave together | alert, then flee, then stop |
| Marks | pressed plants | trails, droppings, burrows as fields in ground history | placing | pages | under 50 m | `ground-history` | trails to water | all |
| Imagined animals | the same system | port `alien-seas` swimmers as lofts and waves | their numbers | - | - | `alien-seas` | shapes | with behaviour |

**Build order:** far form and placing; animal pass; skinning with baked slide; hair and plumage; reaction; marks; imagined animals.

## 7. Rounds

After each round a fresh judge saw only the picture and did not know what had changed. Judges differ by about a point on like pictures.

| Round | Grazer | Bird | Fish |
|---|---|---|---|
| 1 | 3.5 | looked at by us only | 3.5: flat fins, chalky sides |
| 2 | 4 | 4 | 3.5: speckled fins, bodies through each other |
| 3 | 4 | 3 | 4.5: eyes, thin gill line |
| 4 | 5 | 4 | 5: loose fin scraps, swollen from the front |
| 5 | 6, "a living deer" | 3: straight cut between wing and breast | 5: upper left group bent like eggs |
| 6 | 5 | 3: head like scales | |
| 7 | 5.5, "a living deer" | 3: folded wing | |
| 8 | 4, "a living deer", holes at the hock | | |
| 9 | 5: eyes, muzzle, lower legs | | |

What helped most: skin laid over flesh; colour from two pigments; fish sides that mirror the water, with each fish rolled a little its own way; keeping bodies in a school apart. **The bird did not get better after round 2**, though its parts did. Its folded wing needs a real plan of the feather groups.

One picture of each family was judged once: school 6, whale 5, herd 4, waterhole 4, gazelles 3, flock 3, butterfly 3, turtle 2, run 2. After the running deer was judged its thigh was made heavier. That helps a little and was not judged again.

## 8. What still gives each one away

- **Grazer near:** eyes narrow and without a glint from the front; muzzle narrow, then a bulb; lower legs smooth, with no tendon groove or sharp hock; one coat of even gloss; tail and rump ragged; the hind hooves hidden rather than planted in sight.
- **Grazer running:** the haunch pinches where the leg folds; the back sags; the body rides low.
- **Herd:** one body and nearly one coat; the fawn is a small adult.
- **Bird near:** the folded wing is a few large blades over small tiles; the far wing stands off the back; neck patch in flakes; bill without gape or cere; feet never seen in the grass.
- **Flock:** all from the side, one size, gaps between wing feathers, no blur at the tips.
- **Fish near:** gill cover a thin drawn line, eyes all alike, cloudy flanks where there should be hard flashes, some bodies bent too much, fin edges speckled.
- **School:** no eyes or gills on the nearest fish; thin tails.
- **Whale:** tail seen edge-on; scars like dashes; throat grooves not seen.
- **Turtle:** shell too high, scales like a net, head without lids or beak.
- **Butterfly:** thin body, smeared pattern.
- **All:** no motion blur in stills; animals of one kind are too alike.

**Clips** (24 frames a second, 960 x 540, on the images branch): walk 2 s, run 1.5 s, school turning 3 s, flock 2 s. No judge has seen them. No bird is shown landing.

## 9. Tests

`cargo test --release` in `animals/`: 22 tests (15 on bodies, 7 on life). They check, among others: planted hooves do not slide; the gallop does not fall; the skin has no holes in four builds; the fish wave matches its law; members of a group keep apart when settled, and bodies squeezed together by a diver are spread again; numbers and rarity; `animals` off on a world without oxygen. Two gaps: the hoof test skips the last fifth or so of a stance and moments a leg cannot reach; no test covers the look of anything. The plant job's 31 tests still pass with the changed tracer.

`levels.py` measures how well the levels of detail agree (section 5).

## 10. To ask for

- **Allow these hosts, or put copies in the shared folder:** a photo site with open licences (Wikimedia Commons, iNaturalist) and the journal sites in section 2. Without photographs, proportions and colours stay from memory.
- **For checking only:** slow side-on film of a deer walking, trotting and galloping, a pigeon folding its wing, and a herring school turning.
