# Niches: plants, biomes and odd corners that come out of the place

23 December 2026. Code: `photoreal/tools/objects/niches/`. Pictures and the clip: branch `cloud/niches-images`. Built on `planet-climate.md` (`cover()`: how much of each layer) and `plant-kinds.md` (the plants themselves).

**Labels.** SEARCH: read only as a search summary. PRIOR: from memory. DERIVED: computed here. COUNTED: counted by our code. OURS: our choice, no source. INVENTED: life no one has measured. **Nothing here is READ in full: every paper site tried refused to open (section 2).** No photograph could be opened either, so "like the real thing" is judged by eye and memory.

## 1. In short

- No place owns a list of plants any more. `places.ts` and `scenes.ts` in living-ground state conditions and ask; the two plant tables in planet-climate's `kinds` command are gone too.
- **A place** is one record of some 35 numbers (`place.rs`). **A kind** is one row of numbers (`kinds.tsv`, 228 rows: every plant of plant-kinds and 47 new ones). **Growing** is one rule (`rule.rs`): how well each kind fits, how strong it is, who gets the light.
- Totals are `cover()`'s. On old, ordinary ground they are equal to within 1.2 % of the ground (tested); where rock, age, light, heat, snow or grazing forbid what the climate allows, stated laws take from the total and the layer below gets the room.
- Small climates come from the height map alone (`shape.rs`): sun by slope and season with shadows, sky seen, cold air, water, snow drift, shelter. The same code runs from 24 m a cell to 4.5 cm.
- **Twenty odd corners come out unasked** (section 6), each held by a test that looks for the plants where the cause is and for their absence where it is not.
- The fast rule exists as a shader (`niches.wgsl`) and gives the CPU's answer to 5 parts in 10 000 on 6 800 random places.

## 2. Research

Sites that refused: cs.purdue.edu, ecoevorxiv.org, biodiversitylibrary.org; after three refusals of the same kind no more were tried. All sources below are SEARCH.

| Subject | Source | What we take |
|---|---|---|
| Niche theory | [Hirzel & Le Lay 2008](https://groups.nceas.ucsb.edu/monitoring-kb/dot/references/Hirzel%20and%20Le%20Lay%202008.pdf/at_download/file) | what a kind could bear (fit) kept apart from what it holds after rivals (share) |
| | [Peterson & Soberon 2012](https://kuscholarworks.ku.edu/bitstream/1808/13781/1/Integrating_Concepts_Peterson_2012.pdf) | a third limit: whether it ever got there (`pool`) |
| Response curves | [USDA chapter citing Whittaker, Austin, ter Braak](https://research.fs.usda.gov/download/treesearch/39217.pdf) | one hump for each condition: best value and tolerance. Real curves are often lopsided; ours only for light |
| Indicator values | [Dengler and others 2023, EIVE 1.0](https://zenodo.org/records/7538305) | the idea of position **and** width for light, water, reaction, nitrogen, warmth. Its table was not opened |
| | [Radula and others 2018](https://agris.fao.org/search/zh/records/65dec6697c7033e84bebcfb9) | ground shape tells soil water better than plants do, so water is computed |
| Who holds how much | [Shipley's trait model, tested by Laughlin](https://experts.nau.edu/en/datasets/a-strong-test-of-a-maximum-entropy-model-of-trait-based-community/) | shares from traits alone find the leading kind in about half of plots: expect no more of ours |
| Small climates | [microclima, Maclean and others 2019](https://rdrr.io/github/ilyamaclean/microclima/f/vignettes/runningmicroclima.Rmd) | order of work: height, coast, cold air, then slope and canopy |
| | [McCune & Keon 2002](https://sites.science.oregonstate.edu/~mccuneb/radiation.htm) | light by slope, aspect, latitude. Theirs is a fit; ours is summed over the sun's path because it must hold on any world |
| | [De Frenne and others 2019](https://cnrs.fr/en/node/3709) | under trees the hottest hours are about 4 C cooler, the coldest about 1 C warmer |
| Cold air | [Clements and others 2003, Peter Sinks](https://www.inscc.utah.edu/~whiteman/homepage/articles/Clements2003J%20Appl%20Meteorol.pdf) | 22 K over 100 m in a closed sink, and no trees at its foot |
| | [Andrews Forest](https://andrewsforest.oregonstate.edu/sites/default/files/lter/pubs/pdf/pub5160.pdf) | pooling is the rule, not the exception, under wood |
| Water in the ground | [Sorensen and others 2006](https://hess.copernicus.org/articles/10/101/2006/) | upslope area over slope; explains some 30 % of plant richness in one boreal study |
| Snow | [Winstral and others 2002, as cited](https://repository.library.noaa.gov/view/noaa/54254/noaa_54254_DS1.pdf) | the steepest rise upwind tells shelter and drift |
| Rock and soil | [Brady and others 2005](https://faculty.washington.edu/toby/doc/Brady2005AREES.pdf), [serpentine review 2020](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2020.574616/full) | little calcium for much magnesium, nickel, poor growth, open stands, kinds of their own |
| | [Iron and lime plants 2022](https://link.springer.com/article/10.1007/s11104-022-05746-1) | why lime and sour plants part: iron and phosphorus on lime, aluminium on sour soil |
| Time | [Aplet & Vitousek 1994, Mauna Loa](https://agris.fao.org/search/en/records/65de60a77c7033e84beada10) and [an earlier stage study](https://www.taylorfrancis.com/books/9781134732524/chapters/10.4324/9780203012802-48) | lichen shows after some 4 years, ohia leads from 50 to 1 400, faster where warm |
| Clumps | [Tropical tree clusters](https://pmc.ncbi.nlm.nih.gov/articles/PMC1609130) | each kind has its own clump size; no link with how common it is |
| Patterns | [Rietkerk's scale-dependent feedback, short review](https://arxiv.org/pdf/1801.01399) | help near by, want further off |
| | [Bog patterns, Couwenberg & Joosten](https://epub.ub.uni-greifswald.de/files/10501/Ecosphere_Couwenberg.pdf) | the same operator for hummock and pool |
| Tree line | [Paulsen & Koerner](https://pmc.ncbi.nlm.nih.gov/articles/PMC3535059) | 6.4 C over at least 94 days |
| Lime pavement | [JNCC H8240](https://sac.jncc.gov.uk/habitat/H8240), [Chester thesis](https://chesterrep.openrepository.com/entities/publication/f8cc7ac8-f825-48f3-98a8-6d7e34651d09) | cracks some 60 cm deep are richest; steadier, damper, darker |
| Hot water | [Castenholz 2015](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4390855/), [USGS](https://www.usgs.gov/observatories/yvo/news/where-pigment-ends-photosynthetic-fringe-and-upper-temperature-limit) | no light-fed life above 73 to 74 C |
| Fog | [Mongabay 2026 on Chile](https://news.mongabay.com/2026/07/can-fog-harvesting-help-solve-water-scarcity-in-chiles-atacama-desert/) | nets catch 0.2 to 4.9 l/m2 a day; best between 700 and 1 100 m |
| Fairy rings | [RHS](https://www.rhs.org.uk/biodiversity/fairy-rings), [Utah State](https://www.usu.edu/herbarium/education/fun-facts-about-fungi/fairy-rings) | 20 to 30 cm outward a year; lush in front, starved behind |
| Varnish | [Lingappa and others 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8237629) | a few to tens of micrometres in 1 000 years, wants light |
| Red snow | [Arctic study](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4690372/) | light sent back falls from about 75 to 40 %; needs melting snow |
| Numbers of kinds | [Sabatini and others 2022](https://eprints.whiterose.ac.uk/194088/) | the study to compare with; its counts were not in the search text |
| Other suns | [Kiang and others 2007](https://www.life.illinois.edu/govindjee/publication/2007_Kiang_etal_2.pdf) | dark leaves under red suns |
| Drawing | [Cordonnier and others 2017](https://hal.archives-ouvertes.fr/hal-01518967/) | plants and ground act on each other; ours goes one way (section 12) |
| | [EcoBrush 2017](https://people.cs.uct.ac.za/~Jgain/wp-content/papercite-data/pdf/gain2017.pdf) | a run simulation stored by conditions. We use a closed form, so nothing is stored |
| | [Horizon Zero Dawn](https://pt.slideshare.net/guerrillagames/gpubased-procedural-placement-in-horizon-zero-dawn) | density maps to plants on the card in about 0.25 ms: the size of budget for placing |

## 3. The place

`Site` holds what a country side shares: twelve months from planet-climate, latitude, wind, sea fog. `Spot` holds what shape, rock and water say of one square. `place()` joins them. Light, water, reaction and food come out in Ellenberg's figures, so a row of the table can be read against them.

| Condition | Law | Standing |
|---|---|---|
| Sun on the ground | the sun's path over the warm months, 16 hours a day, on the tilted square, cut by a horizon in 16 directions; 24 % comes from the seen sky | exact but for the 16 directions; the 24 % PRIOR |
| Warmth | `cover()`'s: 2.5 K between faces, 45 % of evaporation; lapse from the world's record | as there |
| Cold air | open hollows 8 K x (1 - exp(-depth/60 m)); closed ones up to 16 K more | sizes fitted to 5 K and 22 K over 100 m |
| Water from above | run-off x upslope area over slope (TOPMODEL's idea) | carrying power 2 600 m2/yr OURS |
| Standing water | fills a hollow until the air takes what the catchment sends | same law as planet-climate's lakes |
| Water figure | 12 x (share of the want met, surplus, ground water, damp air) | OURS, set on 13 climates |
| Soil depth | `cover()`'s depth x rock, never more than rock can have rotted since it was bare (77 m a million years); bare smooth rock 25 times slower and grit stays on it some 1 500 years; fines and cracks gather some | 77 from Heimsath as in planet-climate; 25 and 1 500 OURS |
| Reaction | rock (from its minerals), less what rain washes out, plus lime left in dry soil and brought by limy water, less needle litter; peat goes to pH 3.7 | shape PRIOR, sizes OURS |
| Food | rock's decay rate, silt, litter; a fifth of it on new rock (no nitrogen yet); a tenth on peat | OURS |
| Salt | what stays where only the air takes water away; dry closed hollows, salt rock, sea spray over 60 m | OURS |
| Metals, gypsum | from the rock's minerals | OURS |
| Air humidity | climate, then walls that shut out sky beside wet ground, wood, spray, fog | OURS |
| Wind | climate's gusts by shelter; broken by plants near by | OURS |
| Snow | degree days, with drift by shelter; drifts outlast level snow | melt as planet-climate |
| Fog | caught where wind drives it into a slope, more by wood than by herbs | OURS within the nets' range |
| Heat from below | hot water spreads over its pool, brims, runs down and cools by the area crossed, 60 W/m2/K | PRIOR 40 to 100 |
| Time | years bare, scaled by growth, give a place in succession 0 to 1 | OURS |

Rocks (`rock.rs`) are shares of calcite, gypsum, halite and serpentine with a decay rate, as in ground-history's `Stone`. "Good for lime plants" is typed nowhere.

## 4. The kinds

One row: layer, what it roots in; best value and tolerance for warmth, light, water, reaction, food; the most salt, cold, metal, gypsum, snow, wind and fire it bears; the least damp it needs; place in succession; strength; height, width, clump, life span; warmth of ground for hot places; the shape that draws it.

- **97 rows marked E** carry light, water, reaction and food after Ellenberg's table **typed from memory**. They have not been checked against the table; do that first when it can be opened.
- 119 rows P: field-guide knowledge from memory. 4 rows O (litter and seedlings): ours. 8 rows I: invented life.
- **Bearing a poison costs.** Strength = C x (1 - .42 metal) (1 - .30 gypsum) (1 - .52 salt^1.3). So serpentine and salt plants lose on ordinary ground, as they do in nature. The direction is known, the sizes are OURS.

## 5. The rule

1. **Fit** = product of bells, times limits. Past `d2 = 26` a kind is dropped.
2. **Weight** = (fit x strength x place in succession)^1.7 x clump. The power is OURS: better fit pushes others out more than in proportion.
3. **Trees first.** In closed wood the low are overtopped. Their leaves then set the light for shrubs, herbs, moss, fungi.
4. **Shares** = weight over the layer's sum. Layer total from `cover()` x the laws in `limits()`.
5. **Three passes.** Crowns, needles, shelter and moss of one pass change light, damp, reaction, wind and water of the next.
6. **Neighbours** (`pattern.rs`): help near by, want further off, one operator. Causes: dry ground (spots and bands), wind and snow at the tree line (islands), sour wet peat (hummocks and pools). No cause, no pattern; the mean does not move (tested).
7. **Fungi that live for decades** eat outward 22 cm a year and cannot go back: rings.
8. **A plant reads the ground at its own size.** Trees and shrubs on a fine map take their share from the coarser one; a tree does not live by one crack.
9. **Coarse.** `coarse()` asks the same rule at twelve typical squares inside the footprint. Hills of 4 m squares against one answer for all: trees .907 and .944, herbs .047 and .023, tree kinds differ by .070 of the ground in all. Lakes must be told apart: the coarse question does not know them.

## 6. Odd corners, and which rule makes each

None is placed. Each made-up land in `lands.rs` gives climate, heights, rock, age and where water or heat comes out; it names no plant. The numbers are from `src/tests.rs` (COUNTED).

| Corner | What makes it | Counted |
|---|---|---|
| Ferns in lime pavement | a crack holds soil, damp and shade; the scraped top holds grit for only 1 500 years | ferns .158 of the ground in cracks, .029 on top |
| Serpentine barren | metal thins every layer by law; kinds that bear it are weak elsewhere | wood .01 on it, .33 beside; its own kinds .90 against .03 |
| Salt pan rings | salt stays where only the air takes water; each kind has a most-salt | crust at 7.5 of 9; samphire and saltgrass thickest at 3, saltbush at 2, joshua tree at 0 |
| Hanging garden | water leaves the rock at a tight bed; wet rock counts as a ledge | green .38 at the seep, .10 away; ferns .65 of it |
| Two sides of a gorge | sun path, sky seen, damp walls | shaded: water 5.7; sunny: 3.2 |
| Sinkhole wood | shelter, near water and washed-in soil on the floor; dry thin soil above | wood .65 on the floor, .12 on the plateau |
| Fog oasis | fog caught where wind meets the slope, between two heights | green .00 below, .45 in it, .00 above |
| Rock pools on a dome | rain beats what a sealed hollow loses in the wet season; bare rock keeps no soil | pools found; herbs .12 on rock, .89 in grit |
| Cushions on a crest | wind takes tall kinds; snow blown off leaves frost | .34 on the crest, .00 in the hollow |
| Snow beds, red snow | drift by shelter; melt by degree days; an alga that wants old wet snow | snow-bed kinds .37 where snow lies over 9 months, .14 under 7.5 |
| Tree islands | wind, snow and a short season switch on the neighbour rule | 3 % of the slope in islands, 74 % open |
| Hot-spring bands | water cools by area crossed; each mat has a best warmth | mats at 69, 57, 45 and 33 C; none above 75 |
| Cave mouth | the seen sky shrinks with depth | herbs .17, .17, .00 inward; moss .32, .59, .66 |
| Fairy rings | 22 cm outward a year, never back | all 19 ring mushrooms on a front |
| Bog pools | sour wet peat switches on the neighbour rule; moss lifts what it covers | pools .40; heath .99 on hummocks, bog moss 1.00 in the wet |
| Tufa garden | limy water at the surface sets reaction to 8.1 | lime moss .12 in the flow, .00 beside |
| Varnish and lichen | stone out of the sun stays wet longer after dew | varnish .50 in sun, .09 in shade; lichen .06 and .09 |
| Plants on branches | damp air, bark, old wood | bark hidden .87 in cloud wood, .00 in a dry one |
| Lava to old wood | years bare, faster on broken ground and in warmth | crusts first; wood 0, 0, .70, .95 at about 5, 60, 450, 10 000 years |
| Mown or grazed turf | teeth keep wood out and favour what sprouts from the ground | closed turf, trees 1 % |

**Rules found missing because a corner did not come out:** water balance for lakes (pools brimmed in deserts); grit washing off bare rock (domes were green); a wet season filling pools; dew lasting on shaded stone (varnish and lichen did not part); drifts outlasting level snow; peat filling shallow water; turf closing under grazing; heat killing lichens, not only roots; no light-fed life above 75 C; run-off that starts little by little. Some showed as failing tests, some in pictures.

## 7. Other worlds

The same code reads star, gravity, air and liquid from the record. The rows were measured under one sun. Outside 5 000 to 6 600 K, 0.75 to 1.3 g, or without water, **nothing grows unless `imaginedLife` is on; it is off by default** (tested). With it on, trees come only from rows marked I and from `invent.ts`; small plants also from the known rows. Tall kinds lose under strong gravity, squat ones under weak. On planet-climate's globe: `--niches 1 --imagined 1`.

## 8. Checks

`cargo test --release` (35 tests, all pass, 2 to 4 minutes on 4 threads), `node tests/shader.mjs`.

| Check | Result (COUNTED) |
|---|---|
| Right plants in 13 climates | leading kinds as expected in each; the list is in the test |
| Totals against `cover()` on old ordinary ground | within .012 |
| Shares of land, generated Earth-like world | see below |
| Kinds in 400 m2 | open lime land 43, oak wood 36, tundra 12, desert 0. Published plots of that size mostly hold 10 to 60 (PRIOR). **We have too few in rich places:** the table has 228 rows for a planet |
| North and south faces, 38 degrees north | water 3.7 against 1.5, trees .27 against .00; the same figures swapped at 38 south |
| Lime plants on sour rock | none among the leaders; sour plants the other way round likewise |
| Only the rock changed | 51 to 93 % of the plant cover changes hands between rock pairs |
| No edges between classes | walk from taiga to tropics in 400 steps: largest change in any kind's share .057 |
| No jump as rain rises | 500 to 800 mm in steps of 20: largest change in tree cover .078 |
| Same seed, same place | equal to the bit, whatever the number of threads |
| No made-up life by default | nothing grows under a red sun until `imaginedLife` is on |
| Pattern keeps the mean | .300 before and after |

**Shares of land** (COUNTED, one generated world, 1440 x 720 squares). Biome names are read off the answer afterwards; no rule uses them.

| | climate alone | with rock and kinds |
|---|---|---|
| ice, bare cold ground | 3.6 % | 4.8 % |
| tundra, alpine meadow | 12.6 | 11.4 |
| northern forest | 7.1 | **2.4** |
| leaf-shedding forest | 5.1 | **14.4** |
| warm wet forest | 6.5 | **1.3** |
| rain forest | .4 | .4 |
| dry forest, savanna | 28.0 | 27.9 |
| grassland | 11.0 | 11.6 |
| scrub, desert | 25.6 | 25.7 |

Forests outside the dry tropics add up to 19.1 and 18.5. **How they are split is a fault:** oak still takes ground that on Earth belongs to spruce on its cold side and to evergreen broad leaves on its warm side. The table has only a few evergreen trees for mild wet winters. Winter chill as a need helped a little. This world also has little land in the far north and next to none on the wet equator, so Earth's shares are not its own.

## 9. Cost

**Processor, one thread** (COUNTED here): asking for one place 8 us, one full answer with clumps 35 to 55 us. A 512 x 512 page with three passes: 262 144 x 3 x about 60 us = 47 s of one core, 12 s on four. A page is made once and kept. Shape maps (horizons, sun, flood, cold air) are a tenth of that.

**What the engine should do instead.** Totals, light, water, soil on the processor or in slow compute, once a page; the choice of kinds in `niches.wgsl`.

| Item, 3024 x 1890 | Count |
|---|---|
| Pages alive (4 nested sizes, 512 x 512) | 4 of place, 1 to 2 redone a second when walking |
| One page through `niches.wgsl` | 262 144 texels x (5 texture reads + 7 vec4 reads and 2 noise a kind x 12 to 30 kinds on the page) = 1.3 M texture reads, 22 to 55 M buffer reads, no steps |
| Memory | five rgba16f maps a page = 10.5 MB; four kinds and shares packed in 8 bytes = 2 MB; 4 pages: 50 MB. The table: 228 x 112 bytes = 26 kB |
| At drawing time | 2 reads a pixel for the ground (who, how much): 11.4 M reads a frame. The rule itself never runs a pixel |
| Plants placed | our pictures hold 500 to 78 000 ground plants and up to some 5 000 trees near the eye; one candidate per lattice cell, 8 bytes each: under 1 MB |
| Processor a frame | none; page work in the background |

**One error knob:** the plant size, in pixels, below which a kind is drawn as colour in the ground instead of as itself. Lattice spacing, reach and page size follow from it. The switch keeps the mean because both take the same share.

No GPU timing was made. The shader was run in software only, for right answers.

## 9b. Every wavelength

`tint.rs` gives each plant, coat and rock a near-infrared share as well as red, green, blue (all PRIOR). `v4-line`, `v4-band1`, `v4-band2` on the images branch are one view in visible light, near infrared and heat.

## 10. What the engine takes over

| Stays as it is | Build new | Leave behind |
|---|---|---|
| `kinds.tsv`, `rock.rs`, the laws in `place.rs`, `rule.rs`, `niches.wgsl` | place maps as pages of the planet's cube grid; horizons from the coarser page; background queue | our path tracer, 0.1 m height sheets for cliffs, `lands.rs` |

Order: (1) totals and place maps for coarse pages, colour only; (2) `niches.wgsl` for the tree layer and instances; (3) herbs and coats near the eye; (4) pattern and rings; (5) other worlds.

Knobs: `imaginedLife` (off), the error knob, `pool` (which kinds ever arrived in a province), grazing, seed.

## 11. Rounds

Each round: pictures of the made-up lands at 800 x 500, faults written down, rules or views changed. Rounds 1 to 4 were put in this table afterwards from notes; a fault may stand one round off.

| Round | Seen | Changed |
|---|---|---|
| 1 | trees in the desert; pools brimming under a dry sky; springs without bands; pavement and hanging garden already right | young trees follow old ones; lake balance; water sheets that cool |
| 2 | contour lines in the ground; spiked boulders; bog without pools | numbers stored plainly, not packed; softer boulders; peat laws, neighbour rule for bogs |
| 3 | pasture had turned to wood; clumps flickered with the size of cells | grazing limit; clumps fade out below what a cell can show |
| 4 | far and near disagreed on steep ground; all coats one flat tint | twelve typical squares; coats as patches |
| 5 | domes green all over; a sinkhole with no wood on its floor; pasture bare between tufts; varnish and lichen on the same faces; no snow in snow beds | grit washes off bare rock; old plateau keeps its clay; turf closes; dew on shaded stone; drifts |
| 6 | bog, boulders and turf hold up; gorge hidden by its own trees; warm pools half dry | views from above; still warm water stays |
| 7 | six spots in the valley; snow far too red; tree line hidden by trees | red cut by half and kept to patches; look back down the slope |
| 8 | the full-size set; the clip jumped: trees .24 to .43 in one frame, because run-off began the moment a month's rain beat its evaporation | excess spread as storms spread it; a test for it; the rest stands below as faults |

## 12. What still gives it away

Judged by eye; no photograph could be opened to compare with.

1. **Cliffs hang like curtains.** All ground is one height for each point, so gorge and sinkhole walls are drawn folds: no overhang, no fallen block, beds too soft. It is the first thing one sees.
2. **Middle distance goes smooth.** Past some 200 m herbs are a colour in the ground, and slopes look like felt, with brown ripples (lime meadow, wet flush).
3. **Too few kinds for a planet.** 228 rows stand for some 300 000 plant species. The same foxglove, spruce and cypress turn up on every continent, and monkey-puzzle beside linden.
4. **Biomes are split wrongly on the cool side:** too much oak, too little needle forest and evergreen wet forest (section 8).
5. **All plants of a kind are in the same week.** Everything flowers at once, so meadows look sown. Flowering month is not in the table.
6. **No dead plants, few old ones.** Little fallen wood, no browsing marks, no paths, no gaps from storms.
7. **Snow is paint on the ground,** with soft edges and no thickness; plants stand clean out of it. Red snow is a little too pink.
8. **Tree islands are weak in the picture** though the numbers show the pattern; from above they read as open wood.
9. **Hot springs:** the colour bands are thin next to the grey water; steam is missing; reeds stand taller and nearer the hot pool than they should.
10. **Fog oasis without fog.** The rule knows the fog, the picture does not draw it.
11. **Lava is a rough brown field,** not ropes and clinker.
12. **Moss sits in mats of one height** with cut edges, clearest on pavement and tufa.
13. **Rings of mushrooms** are right in the numbers but hard to find in the picture of the pasture.
14. **Salt pan:** the crust is one flat white; no polygons.
15. **Grain** in the cave and in deep shade: too few light samples.
16. **A straight seam** crosses the valley in the land tool's finest height patch (7.8 m); the valley sheets use the next patch (30 m) so that it does not show. To be mended in planet-land.
17. **Heat picture:** the haze below the horizon ends in a straight line.
18. **The clip jumps in its second half.** Plants change by size and the tree share by at most .10 a frame, but whole crowns next to the eye come and go, and the lake at the end fills within a few frames and shows steps in its edge.
19. **Numbers from memory.** The 97 rows marked E have not been checked against a table.

## 13. To be fetched by someone with access

- **Hosts to allow:** cs.purdue.edu, ecoevorxiv.org, www.biodiversitylibrary.org.
- **Tables to check rows against (do not commit):** Ellenberg-type values for Europe (zenodo.org/records/7538305); sPlot plot counts for kinds per area.
- **Photographs to judge against:** lime pavement, serpentine edge, tufa spring, lava of known age, one tree line, one salt pan.

## 14. Corrections made on the way

- The still pictures were drawn just before the run-off law was changed. The corner tests give the same numbers to within .04 after it.
- The place lists in living-ground and the two plant tables in planet-climate are gone; planet-climate's `clip.rs` lost `Site::read` to `planet.rs` so that both tools share it.
- Desert had trees because a fixed share of young trees was added everywhere. Now it follows the wood that is there.
- Salt sat in every small hollow of rock. It needs loose ground, depth and dry air.
- Hot pools ran dry where their spill was thin; still water now stays.
