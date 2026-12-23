# Niches: plants, biomes and odd corners that come out of the place

23 December 2026. Code: `photoreal/tools/objects/niches/`. Pictures and the clip: branch `cloud/niches-images`. Built on `planet-climate.md` (`cover()`: how much of each layer) and `plant-kinds.md` (the plants themselves).

**Labels.** SEARCH: read only as a search summary. PRIOR: from memory. DERIVED: computed here. COUNTED: counted by our code. OURS: our choice, no source. INVENTED: life no one has measured. **Nothing here is READ in full: every paper site tried refused to open (section 2).** No photograph could be opened either, so "like the real thing" is judged by eye and memory.

## 1. In short

- No place owns a list of plants any more. `places.ts` and `scenes.ts` in living-ground state conditions and ask; the two plant tables in planet-climate's `kinds` command are gone too.
- **A place** is one record of some 35 numbers (`place.rs`). **A kind** is one row of numbers (`kinds.tsv`, 227 rows: every plant of plant-kinds and 44 new ones). **Growing** is one rule (`rule.rs`): how well each kind fits, how strong it is, who gets the light.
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
| Soil depth | `cover()`'s depth x rock, never more than rock can have rotted since it was bare (77 m a million years); bare smooth rock 8 times slower; fines and cracks gather some | 77 from Heimsath as in planet-climate; factor 8 OURS |
| Reaction | rock (from its minerals), less what rain washes out, plus lime left in dry soil and brought by limy water, less needle litter; peat goes to pH 3.7 | shape PRIOR, sizes OURS |
| Food | rock's decay rate, silt, litter; a fifth of it on new rock (no nitrogen yet); a tenth on peat | OURS |
| Salt | what stays where only the air takes water away; dry closed hollows, salt rock, sea spray over 60 m | OURS |
| Metals, gypsum | from the rock's minerals | OURS |
| Air humidity | climate, then walls that shut out sky beside wet ground, wood, spray, fog | OURS |
| Wind | climate's gusts by shelter; broken by plants near by | OURS |
| Snow | degree days, with drift by shelter | melt as planet-climate |
| Fog | caught where wind drives it into a slope, more by wood than by herbs | OURS within the nets' range |
| Heat from below | hot water spreads over its pool, brims, runs down and cools by the area crossed, 60 W/m2/K | PRIOR 40 to 100 |
| Time | years bare, scaled by growth, give a place in succession 0 to 1 | OURS |

Rocks (`rock.rs`) are shares of calcite, gypsum, halite and serpentine with a decay rate, as in ground-history's `Stone`. "Good for lime plants" is typed nowhere.

## 4. The kinds

One row: layer, what it roots in; best value and tolerance for warmth, light, water, reaction, food; the most salt, cold, metal, gypsum, snow, wind and fire it bears; the least damp it needs; place in succession; strength; height, width, clump, life span; warmth of ground for hot places; the shape that draws it.

- **97 rows marked E** carry light, water, reaction and food after Ellenberg's table **typed from memory**. They have not been checked against the table; do that first when it can be opened.
- 118 rows P: field-guide knowledge from memory. 4 rows O (litter and seedlings): ours. 8 rows I: invented life.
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

@@CORNERS@@

## 7. Other worlds

The same code reads star, gravity, air and liquid from the record. The rows were measured under one sun. Outside 5 000 to 6 600 K, 0.75 to 1.3 g, or without water, **nothing grows unless `imaginedLife` is on; it is off by default** (tested). With it on, trees come only from rows marked I and from `invent.ts`; small plants also from the known rows. Tall kinds lose under strong gravity, squat ones under weak. On planet-climate's globe: `--niches 1 --imagined 1`.

@@REST@@
