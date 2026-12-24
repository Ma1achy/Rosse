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
| 20 | [Callaghan et al. 2012](https://data-ww3.ifremer.fr/BIB/Callaghan_etal_JGR2012.pdf) | whitecaps fade in 1.4 to 4.8 s; surface film lengthens it | time constants 1.0, 2.1 to 3.7 and 9 to 16 s | ABSTRACT |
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
| Spray | reach = h (0.8 + 3.4 where it breaks on the wall); drag 0.18 /s heavy, 0.9 /s mist | fall tested against a stone's |
| Stack | hump u²/2g in front (at most 0.28 of the swell), hollow beside, slick and white ring by drift time | by eye |
| Island | crossing behind it from the linear runs | by eye |
| Pool | own level, each wave adds, drains in 7 s | OURS |
| Hand-over from wave to wave | - | largest step in 1/60 s: 0.05 m |

## 5. The land answers

Notch depth and height, bench, stack skirts and the bands of weed, barnacle and black lichen are all sized from the swell of the site. Rock under the reach of waves loses detail below 5 cm: worn round. Shingle: coarse at the crest and at the step, fine between, two old storm ridges. These are closed forms chosen by hand per site (`site.rs`), **not** the result of wearing the land by the solved waves; that loop is open.

## 6. Light

Wall of a wave seen against the light: path through its thickness, light behind it blurred, green left over. Foam 0.50 to 0.86 bright by freshness and thickness (measured about 0.55 fresh; ours is brighter). Rock: one traced ray to the star and five ways to the sky per pixel, once, since rock and star stand still. Rock is mirrored in the water. Salt haze holds the rock's shadow; its strength is OURS (the search for measurements failed).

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
