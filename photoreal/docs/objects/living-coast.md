# Living coast: how the sea meets the land

24 December 2026. Code: `photoreal/tools/objects/planet-ocean/src/coast/` (Rust, no outside crates), drawn by the sea renderer of `planet-ocean.md`; there is no second sea. Pictures and clips: branch `cloud/living-coast-images`. Labels as in `COMMON.md`: READ, ABSTRACT, SECONDHAND, DERIVED, PRIOR; OURS marks a choice of our own.

## 1. In short

1. **A coast is solved once, then only read.** A map of 29 numbers a texel says when a crest reaches each place, how high it is for four sizes of wave, how long ago it broke and in which way, what is thrown back, how water is set up, where it runs and where white water off rock drifts. The moving sea is a closed form of that map and the clock.
2. **Waves have numbers.** Wave n has one size, one delay and one ragged crest, everywhere and for ever. Any moment can be asked for directly. Same bits with 1 or 4 threads (tested).
3. **The lip is a path, not a painting:** water leaves the crest level and falls with g. It lands, throws a second splash and turns into a bore.
4. **Rock is solid.** Bodies of blocks (from the job `crags`), kept as sparse bricks. The water line is found per pixel, so water neither cuts through rock nor floats off it.
5. **Spray is packets of drops** with a formula for each path, shading each other and lit through.
6. **No GPU version exists.** Nothing here was timed on a graphics card.

## 2. Sources

Every paper and talk host refused this session (list in section 12), so **nothing was read in full**. ABSTRACT means abstract or search extract; formulas marked PRIOR were typed from memory. Sources 1 to 26 of `planet-ocean.md` stand behind the base.

| # | Source | Gives | We take | Read |
|---|---|---|---|---|
| 1 | [Battjes 1974, by way of the Iribarren number page](https://en.wikipedia.org/wiki/Iribarren_number) | spilling below 0.4, plunging 0.4 to 2.0, surging above (value at breaking) | `throws()` | SECONDHAND |
| 2 | [Breaker types on 1:10, JMSE 2020](https://www.doi.org/10.3390/JMSE8040296) | the number alone does not fix the type | soft limits, not switches | ABSTRACT |
| 3 | Weggel 1972 | height over depth at breaking by slope and steepness | `gamma()` | PRIOR |
| 4 | [Dally, Dean, Dalrymple 1985](https://data-ww3.ifremer.fr/BIB/Dally_etal_JGR1985.pdf) | a broken wave falls toward a stable share of the depth; decay near 0.17 | decay; stable share 0.42 | ABSTRACT |
| 5 | [Stockdon et al. 2006](https://pubs.usgs.gov/publication/70030520) | set-up and swash from slope, height, length; ten beaches | `runup()`, tested | ABSTRACT |
| 6 | [Hughes, Baldock 2004](https://data-ww3.ifremer.fr/BIB/Hugues_Baldock_JGR2004.pdf) | Shen and Meyer's ballistic swash against a steep beach; uprush shorter than backwash | parabola with 44 % up, 56 % down; thin film | ABSTRACT |
| 7 | [Erikson et al. 2005](https://data-ww3.ifremer.fr/BIB/Erikson_CE2005.pdf) | uprush meets backwash | the highest of five swashes wins | ABSTRACT |
| 8 | [Longuet-Higgins 1982](https://data-ww3.ifremer.fr/BIB/Longuet-Higgins_JFM1982.pdf) and [deep-water simulation 2021](https://arxiv.org/pdf/2103.05851) | front of a plunging wave is one curve; cavity near an ellipse, sides 1 to 1.7, tilted 45 degrees | shape of the hollow | ABSTRACT |
| 9 | [Lidar of plunging waves](https://core.ac.uk/download/483550855.pdf) | that curve holds in the field; bed changes it | same | ABSTRACT |
| 10 | [Plunging breakers, JFM 2023](https://arxiv.org/pdf/2210.01925v1) | jet as a falling body, cavity area | lip falls freely | ABSTRACT |
| 11 | [Svendsen's roller, by way of Haller, Catalan 2009](https://data-ww3.ifremer.fr/BIB/Haller_Cataln_JGR2009.pdf) | water carried on the front, about 0.9 H² | roller 2.4 H long at most | ABSTRACT |
| 12 | [Sutherland, O'Donoghue 1998](https://data-ww3.ifremer.fr/BIB/Sutherland_ODonoghue_JWPCOE1998.pdf); [Seelig, Ahrens 1981](https://apps.dtic.mil/sti/pdfs/ADA101879.pdf) | how much shores throw back | wall 0.78, sand 0.06 (OURS inside the range) | ABSTRACT |
| 13 | [Smith, Sprinks 1975](https://data-ww3.ifremer.fr/BIB/Smith_Sprinks_JFM1975.pdf); [mild-slope equation](https://en.wikipedia.org/wiki/Mild-slope_equation) | bending and spreading round an island | the linear runs | ABSTRACT |
| 14 | [Castelle et al. 2016](https://pearl.plymouth.ac.uk/handle/10026.1/9772); [MacMahan et al. 2006](https://data-ww3.ifremer.fr/BIB/MacMahan_etal_CE2006.pdf); [NWS](https://www.weather.gov/safety/ripcurrent-science) | rips 50 to 500 yards apart, up to 1 m/s | gaps in the bar, currents by breaking | ABSTRACT |
| 15 | [Coco et al. 1999, by way of Coastal Wiki](https://www.coastalwiki.org/wiki/Beach_cusps) | cusp spacing 1.63 times the swash's length, 1 to 3 by theory | cusps 27 m on sand, 9.5 m on shingle | SECONDHAND |
| 16 | [Chen, Rivera-Arreba, Hofland 2023](https://repository.tudelft.nl/file/File_5ef91790-46e0-4280-8db8-d17d017e3f24) | sheets from walls break into drops, several metres up | packets, two kinds of drop | ABSTRACT |
| 17 | [Violent overtopping, Brunel thesis](https://bura.brunel.ac.uk/bitstream/2438/11454/3/FullText.pdf) | jet near the wave's own speed; several depths high | `reach()` | ABSTRACT |
| 18 | [Runup on cylinders, velocity head](https://dx.doi.org/10.1016/0029-8018(92)90048-9); [ICCE](https://icce-ojs-tamu.tdl.org/icce/article/view/2854) | crest plus m u²/2g in front | hump before a stack | ABSTRACT |
| 19 | [Run-up and hollow at a cylinder](https://strathprints.strath.ac.uk/59449/1/Xiao_etal_Techno_Ocean_2016_Numerical_study_on_wave_run_up_height_and_depression_depth_.pdf) | highest in front, lowest near 135 degrees | hollow behind and beside | ABSTRACT |
| 20 | [Callaghan et al. 2012](https://data-ww3.ifremer.fr/BIB/Callaghan_etal_JGR2012.pdf) | whitecaps fade in 1.4 to 4.8 s; surface film lengthens it | fresh 1.0 s, sheet 2.1 to 3.7 s, last threads 9 to 16 s | ABSTRACT |
| 21 | [Lekner, Dorf 1988](https://opg.optica.org/abstract.cfm?URI=ao-27-7-1278) | sand 0.182 dry, 0.091 wet | wet sand half as bright | ABSTRACT |
| 22 | [Nolet et al. 2014](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4226492/) | wet sand by wavelength | noted; other bands not built | ABSTRACT |
| 23 | [Sunamura 2015](https://www.jstage.jst.go.jp/article/pjab/91/9/91_PJA9109B-04/_html/-char/en) and [Rocky shore morphology](https://marinespecies.org/traits/wiki/Rocky_shore_morphology) | notch height follows wave exposure; foot of the cliff at high tide | notch and bench sized by the swell | ABSTRACT |
| 24 | [Orford 1975, Bluck, by way of gravel beach pages](https://www.marinespecies.org/traits/wiki/Gravel_beach) | coarse high and at the step, zones by size | stone size by height | SECONDHAND |
| 25 | [NOAA ShoreZone](https://alaskafisheries.noaa.gov/mapping/DataDictionary/BioBand/BioBands_VER.htm); [MarLIN](https://marlin.ac.uk/habitats/detail/101) | black lichen marks the top of the tide, barnacles below, wider with exposure | bands of life by height over the swell | ABSTRACT |
| 26 | [Blowholes](https://en.wikipedia.org/wiki/Blowhole_(geology)) | pressed air; up to 30 m at La Bufadora | **not built** | SECONDHAND |
| 27 | [Horizon Forbidden West water, SIGGRAPH 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf) | a breaking section baked offline, run along the crest by a compute pass | same idea, but the section is a formula and its place comes from the map | ABSTRACT |
| 28 | [Moana: crashing waves, 2017](https://disneyanimation.com/publications/moana-crashing-waves/) | profile curves as keys, then fluid where needed, 40 shots | section curves; offline cost not given | ABSTRACT |
| 29 | [Thürey et al. 2007](https://matthias-research.github.io/pages/publications/breakingWaves.pdf) | sheet over a height field, drops where it lands | sheet plus packets | ABSTRACT |
| 30 | [Celeris 2017](https://arxiv.org/pdf/1611.05984); [an indie shore renderer](https://80.lv/articles/real-time-shoreline-simulation-in-custom-c-coastal-renderer) | full shallow-water solves on the card; 300,000 foam particles | not used: they need history and cannot be asked for a date | ABSTRACT |

## 3. The map

Solved on a worker, all in + - * / and root with our own sine, exponential and logarithm (`det.rs`).

| Step | What | Exact or not |
|---|---|---|
| Arrival | a front runs at the speed the depth allows (fast marching) | first order on the grid |
| Height | three runs of the mild-slope equation: open, worn by breaking, with walls | linear theory |
| Breaking | along each front, for four sizes of wave (0.35, 0.8, 1.25, 1.8 of the significant height) | published fits |
| The rest | what does not run with the front (thrown back, crossing behind an island) as one complex number | exact sum of both parts |
| What follows | set-up, currents by breaking, seconds since white water left its rock, way to the wall | OURS on published pieces |

**Pages.** A page is 460² to 1200² texels; texels were 0.17 m in a cove, 0.27 m on shingle, 0.6 m at a cliff, 0.94 m on a beach, 1 m round an island. As stored here: 29 numbers of 32 bits; packed to 16 bits **58 bytes a texel**, 12 to 84 MB a page. Solve on 4 cloud threads: 6 s (cove), 12 s (beach), 15 s (shingle), 20 s (cliff), 44 s (1100² reef). That is far too much for every coast of a planet, so:

| Height of the eye | Page | Texel | Runs |
|---|---|---|---|
| orbit to 20 km | none: mean white share for each metre of coast, from height, period and slope | - | closed form, **not built** |
| 20 km to 1 km | arrival by fast marching and breaking only | 8 to 30 m | no wave run; **not built apart** |
| below 1 km | the whole map | 0.5 to 2 m | three runs |
| at the water | the same map; the finer bed enters in the closed forms | - | - |

A new tide needs a new solve; the pictures hold one tide each. Between two solved tides a blend is **not built**.

## 4. The meeting

| Part | Law | Check |
|---|---|---|
| Sizes | Rayleigh with groups | highest third of 20,000 waves = 1.00 ± 0.08 of the significant height |
| Breaking depth | Weggel | 0.92 of the depth on 1 in 30 (test allows 0.65 to 1.2) |
| Lip | x = 0.72 √(gh) t, z = h − 0.46 g t² | lands 1.0 h ahead |
| Run-up | Stockdon for size, parabola for motion | one wave in fifty: 0.98 m against 1.09 (1 in 20); 0.92 against 1.07 (1 in 10): **10 to 14 % low** |
| Wet sand | half as bright; film mirrors, fading in 5.5 s; on stone 1.6 s | OURS for the times |
| Lines of bubbles, hem, cusps | at each wave's highest reach, 9 s | by eye |
| Rock | sheet climbs with the wave's head, falls at 0.45 g, drains in streams; dark as high as common waves reach | OURS |
| Spray | reach = h (0.9 + 4.6 where it breaks on the wall); drag 0.18 /s heavy, 0.9 /s mist | fall tested against a stone's |
| Stack | hump u²/2g in front (at most 0.28 of the swell), hollow beside, slick and white ring by drift time | by eye |
| Island | crossing behind it from the linear runs | by eye |
| Pool | own level, each wave adds, drains in 7 s | OURS |
| Hand-over from wave to wave | - | largest step in 1/60 s: 0.05 m |

## 5. The land answers

Notch depth and height, bench, stack skirts and the bands of weed, barnacle and black lichen are all sized from the swell of the site. Rock under the reach of waves loses detail below 5 cm: worn round. Shingle: coarse at the crest and at the step, fine between, two old storm ridges. These are closed forms chosen by hand per site (`site.rs`), **not** the result of wearing the land by the solved waves; that loop is open.

## 6. Light

Wall of a wave seen against the light: path through its thickness, light behind it blurred, green left over. Foam 0.50 to 0.86 bright by freshness and thickness (measured about 0.55 fresh; ours is brighter). Rock: one traced ray to the star and five ways to the sky per pixel, once, since rock and star stand still. Rock is mirrored in the water. Salt haze holds the rock's shadow; its strength is OURS (the one search for measurements was refused, and not repeated).

## 7. What the engine must build

Paths under `photoreal/src/`; none of this exists there. Costs are counts at one look a pixel.

| Piece | Inputs, seed | Memory | Cost | Needed at | Cheapest / better |
|---|---|---|---|---|---|
| Coast solve on a worker (Rust to WASM) | bed, rock at the water line, swell, tide | 58 B a texel | seconds, section 3 | below 1 km | arrival and breaking / all |
| Wave reading in the height page | map, clock, seed | - | 1 smooth read of 15 to 29 numbers, 4 waves, about 12 noises | below 1 km | heights only / with lip |
| Lip: sideways shift in the height page | same | - | 1 curve | below 150 m | none / sheet |
| Foam and wash in the light | same | - | 10 to 20 noises, 2 lace reads | below 2 km | lace by age / tongues, lines |
| Way out of the surface | same | - | four more cheap reads; a mesh has it already | below 300 m | mesh / four reads |
| Rock bodies as sparse bricks | site, seed | 4 bytes a cell here, 1 packed: 12,900 bricks of 9³ for a stack, 9 MB | some 40 steps and 5 to 10 true questions a ray; 65 times cheaper than without bricks | below 1 km | brick / true rock at the face |
| Height of shadow, highest rock | rock, star | 900² x 8 B = 6 MB | rebuilt when the star moves | always | 256² / 900² |
| Spray | map, clock | 40 B a packet | 0 to 20,000 packets a frame, each a formula; a box of depth for shade | below 700 m | sprites / shaded packets |
| Salt haze | map | 96² | 12 steps | below 1 km | even / shadowed |

**Build order.** 1. Solve on a worker, foam by age. 2. Heights and wash. 3. Rock line and shadow page. 4. Lip. 5. Spray. 6. Coarse pages.

## 8. What can be remixed

A coast is a record (`shots.rs`: site, height, period and way of the swell, wind, tide, light, eye) and a site (`site.rs`: loose bed, rock bodies, basins). Free to vary: height 0.1 to 6 m, period 5 to 16 s, way within some 60 degrees of straight on, tide, seed, all light. Parts that can be lent: `tower` (stack, boulder), cliff face with narrow inlet, cusps, bar with rips, shingle bank, reef with pass, basin, every rock row of `mass.rs`. One-offs: the ledge of the pool, the layout of each site.

## 9. Rounds

Strips of nine frames, one second apart, are in `rounds/` of the pictures branch. Eleven rounds; **seven** were shown to a fresh judge who saw only the pictures (the job asked for ten), the other four were judged by the maker. The judges saw strips, not films in motion. **All judges called every view computer made.** Their certainty is not comparable from judge to judge, only roughly.

| Round | Judge | Named first | Done |
|---|---|---|---|
| 1, 2 | maker | whirlpools round boulders, haze, spikes | wall flag, map evened over the wave |
| 3 | fresh | folded sheet parked at the cliff; dry sand block | beach set-up had been applied to walls |
| 4 | fresh | sugary roller; water too polite at rock | stones laid once, collars, runnels |
| 5, 6 | maker | foam sheared like paint; cove too rough | carrying distance without noise |
| 7 | fresh, stills | foam as torn paper, no lace; blob stones | lace opens with age, true pebbles and cobbles |
| 8 | fresh | dark patch on the beach | slopes near the shore were guessed, now read |
| 9 | fresh | bores lose their white; cyan slivers | bores last; no light through far crests |
| 10 | fresh | hard edges of foam in the wash; frozen foam | ragged start, slow drift |
| 11 | fresh, the finished clips | bore swaps for a thin lobe; weak jets; pool without inflow | nothing more: left for the next pass |

| View | Sure it is computer made: round 3 or 4 | 8 | 9 | 10 | 11 |
|---|---|---|---|---|---|
| strand | certain | 90 % | 75 % | 65 % | 60 % |
| shingle | certain | 75 % | 85 % | 88 % | 85 % |
| storm | certain | 95 % | 97 % | 93 % | 90 % |
| stack | certain | 97 % | 95 % | 92 % | 90 % |

Shingle did not improve after round 8 in the judges' eyes. Cove was judged once (95 %), the pool twice (94 %, 97 %, the worst), the reef pass as a still once (93 %).

**Pops** (`steady.py`, largest change from frame to frame over the median): strand 1.5, storm 1.4, stack 1.4, pool 1.7, cove 1.4, reef pass 1.2. Shingle 3.0, which rises evenly over 40 frames as the wash covers the stones: no pop.

## 10. From all heights

The same map and the same closed forms draw the water line, the cliff, 300 m (`strand-air`), 520 m (`isle`) and 2.6 km (`far`): there is no change of method up to there, so nothing can switch. What grows with the footprint: detail of noise fades, light through crests stops where a pixel is a sixth of the swell, spray is not made beyond 700 m. **Above that nothing was built:** the coarse pages of section 3 and surf from orbit are designs only.

## 11. What still gives it away

1. **Breakers from the side** are too even along their length: one roll of white. A lip can be seen in section and in the cuts, but seldom as a clear green lip with a hollow in the pictures.
2. **The storm's crest in front of the wall** is a smooth ridge with foam on it. Near the camera it strikes with little burst; the far corner is good.
3. **Spray** has no joined sheet at its root. It starts as packets.
4. **Foam** is right as lace on the beach and still a stretched texture on steep water.
5. **Pool, the weakest view:** level rises and falls, but no tongue of water is seen pouring in, its edge is knife clean, wet rock behind it flashes, and its rock looks smeared close by.
   On the shingle a crest just before breaking can look like torn shards. On the strand the inner bore gives way too suddenly to the wash.
6. **Run-up is 10 to 14 % low** against the formula, since the slope read from the map is a little too flat.
7. **Tide** moves the whole line only by a new solve, and no clip shows it. **Blowholes** are not built. The boulder awash shows and hides, but only in the cove and the stack.
8. **Wash** does not move sand or stones, does not sink into shingle except by drying fast, and cusps do not steer it beyond their height.
9. **Sky** is one stored moment: clouds stand still in the clips. Some small clouds are round discs.
10. **Bands:** colours are visible light only. No infrared or radio sheet was made.
11. **Island:** the sheltered side is nearly as white as the weather side (`isle`); its foam follows breaking relative to the local height, not the energy left.
12. The clips are 960 px wide, drawn at two looks a side; stills are 1920 px.

**Next pass:** a lip that varies along the crest and is lit through; a connected sheet at walls before it breaks into packets; map solved at three tides and blended; coarse pages for the air and orbit; land worn by its own map.

## 12. What could not be opened

Refused by this session's network rules on 24 December 2026: `advances.realtimerendering.com`, `repository.tudelft.nl`, `core.ac.uk`, `data-ww3.ifremer.fr`, `www.ncbi.nlm.nih.gov`, `history.siggraph.org`. No photograph was seen in this job; judging rests on written descriptions and memory. **To ask for:** sources 5, 6, 9, 16 and 27 in full, and photographs of surf at cliffs and stacks.

**Records.** Same bits: the map with 1 and 4 threads, and the sea at one moment asked for directly, after 50 other moments and from a second solve (test `same_moment_same_bits`). The map and the ground it is solved on call no function of the platform's library; a test reads the source for that. It was run on one machine only, so equality between machines is by construction, not seen. The moving sea (`sea.rs`) still uses the platform's 32-bit exponential, hyperbolic cosine and sine, so there only one machine is promised; foam and light may differ in their last bits by the rules of `clock.md`, but heights that others stand or float on should be moved to `det.rs`. The pictures were made just before the last such calls were removed, so their maps differ from today's in low bits.
