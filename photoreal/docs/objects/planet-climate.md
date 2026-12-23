# Planet climate: warmth, water and life on a planet as one system

23 December 2026. Code: `photoreal/tools/objects/planet-climate/`. Pictures and clips: branch `cloud/planet-climate-images`.

**Labels.** ABSTRACT: search text of the paper or its record. SECONDHAND: quoted by another source. DERIVED: our arithmetic, or measured on our own code or data. FIT: chosen so that Earth's own heights give Earth's own climate. PRIOR: from memory. OURS: our choice. **This session could search the web, but every paper site refused to open, so nothing is READ.** No satellite or ground photograph could be opened either: pictures were judged against measured facts and memory, not beside photographs.

## 1. In short

- From a world's record (stars, orbit, tilt, spin, air, relief) one program makes twelve months of warmth, wind, vapour, rain, snow, soil water, sea currents and cloud on 6 x 128 x 128 cells, then rivers, lakes and salt on the finer land. **7 to 8 seconds on one core.**
- Water is counted. What rises equals what falls to about 1 part in 10^9; what the climate hands to the rivers equals what reaches the sea or dries in lakes to about 1 part in 10^7.
- Fed with Earth's own heights and nothing else about Earth's weather, it gives a mean of 14.0 to 14.5 C (measured 13.8), 34 % of land under 250 mm of rain (measured 35 %), monsoons, trade-wind deserts, and one river mouth of 235 000 m3/s where the Amazon is (about 200 000).
- One rule, `cover()` in `life.rs`, turns climate and the shape of the ground into shares of trees, shrubs, herbs, moss, rock, sand, salt, soil, snow and ice. It is asked for a pixel of the globe and for a square metre alike. What a pixel cannot resolve is passed in as a spread, so the coarse answer is the mean of the fine ones (tested). No biome is looked up; gallery forest, oasis, tree line, cloud forest, mangrove and fire-kept savanna come out of the same few laws.
- Only shares and states are stored. Light sent back is worked out at the end, at eight wavelengths, in one file (`optics.rs`).

## 2. How others do it

| Source | What it does | What we take, what is missing for us |
|---|---|---|
| AutoBiomes, Fischer and others 2020 (ABSTRACT) | Terrain, then a simple climate (warmth, wind, rain), then biomes | The order. Biomes there are classes; ours are mixtures |
| Cordonnier and others 2016 (ABSTRACT) | Mountains from uplift and rivers | Already in `planet-land`, which we use |
| Cordonnier and others 2017 (ABSTRACT) | Plants and erosion act on each other | The two-way link; ours is one way (section 9) |
| Bruneton & Neyret 2012, forests in real time (ABSTRACT) | Near trees one by one, far wood as a shader on the ground, with a seamless change | One stand of trees read at every distance (`stand.rs`) |
| WorldEngine, Planet Nomads and similar (SECONDHAND) | A chart of warmth against wetness gives a colour | What to avoid: flat zones with lines between |
| `planet-clouds-4` (ours) | A weather simulation, 3 to 4 minutes on four threads | Kept as the source of moving weather. Too slow to give each world its climate, so the climatology here is solved for directly |

**A change to the plan.** `planet-architecture.md` 2.3 lets a 192 x 96 simulation make the `ClimateMap`. At the measured cost that is minutes a world. This work makes the map in seconds from yearly balances and leaves the simulation to supply the 16 flow snapshots, relaxed toward these maps.

## 3. The climate

Cube of six squares, the same sectors and equal-angle cells as `planet-land`'s globe. All flows are written for the edges between cells, so what leaves one enters another. Solved with a fixed number of multigrid rounds, own exponentials and no thread-order effects: the same bits on 1 and 4 threads (tested).

| Part | Law | Numbers |
|---|---|---|
| Starlight | Mean over the day by latitude and date, summed over all stars; a locked world keeps one face | exact for a round orbit; first order in eccentricity |
| Heat balance | `C dT/dt = light kept - infrared lost + sharing between neighbours + currents` (North and others 1983, ABSTRACT) | Sharing 0.42 W/m2/K (FIT), by pressure, heat capacity and 1/spin after Williams & Kasting 1997 (form PRIOR; they use a stronger power of the spin, softened here: OURS). Land heat store: air and 2 m of ground; sea: top 60 m (PRIOR) |
| Infrared lost | Grey layer whose depth grows with warmth | Matches 203.3 + 2.09 (T - 273.15) within 2 W/m2 from -25 to 27 C (that line: PRIOR; match DERIVED) |
| Ice and light | Snow .68 to .40 and ice .52 to .28 from a sunlike to a red star | Direction and size after Shields and others 2013 (ABSTRACT); the share of light sent back by ice differs by some 40 % between F and M stars (Rushby and others, SECONDHAND) |
| Dry ground | No evaporation and deep mixing make parched, sunlit land up to 9 K warmer | FIT to deserts |
| Belts of wind | Pressure low under the rising air, high at the cells' edge, low under the storms. Edge at 30 degrees x spin^-0.4 | Wider cells on slow worlds: Kaspi & Showman 2015 (ABSTRACT); the power is OURS |
| Warm ground lowers pressure | 130 Pa/K over some 800 km | Lindzen & Nigam 1987 (ABSTRACT); size FIT. This alone gives the monsoons |
| Wind | Pressure, turning and friction in balance; closed form | Friction rates FIT to 10 to 25 degrees of turning at mid latitude |
| Mountains | Part of the wind that would climb is turned along the range, more the steeper and higher | PRIOR form (blocked flow), OURS numbers |
| Rise and sinking | `beta v = f dw/dz`: air going poleward rises, air going to the equator sinks | Sverdrup balance; the pattern of dry west and wet east coasts: Rodwell & Hoskins 2001 (ABSTRACT) |
| Sea evaporation | Bulk formula, exchange 1.35e-3 (PRIOR 1.1 to 1.5e-3), never more than the light can pay for | |
| Rain | `exp(11.4 (r - 0.522))` mm a day, r = vapour over what a full column holds | Bretherton, Peters & Back 2004 (ABSTRACT). Levels off at 14 mm a day (FIT). Colder columns by what they hold (OURS) |
| Windward rain | Uplift x vapour x 0.04 besides what cooling on the way up already gives | Smith & Barstad 2004 for the idea (ABSTRACT); efficiency FIT on 80 km cells |
| Land water | Bucket of 150 mm, evaporation after Priestley & Taylor (PRIOR), melt 4.5 mm a day per K (PRIOR 3 to 8), ground water draining over 90 days | |
| Sea currents | Stommel gyres from the year's wind; wind drift; water drawn up where the wind parts it. The heat they take comes out again, to the joule, where cold open sea lies near land. Warm layer as the root of the spin | PRIOR forms; sizes FIT. Heat moving to the night side of locked worlds: Hu & Yang 2014 (ABSTRACT) |
| Cloud | From column humidity, plus sheets over cool sea under sinking air | Klein & Hartmann 1993 (ABSTRACT): cloud follows stability |

**Faults that taught us something.** (1) Rising deep water cooled the surface and nothing returned the heat: Earth lost 15 W/m2. (2) The two-point exchange between skewed cells made warmth low by 1.2 K and rain by a third along sector edges; a cross term fixed it. (3) Capping rain without letting full columns empty sent vapour drifting to the wrong places. (4) A gyre depth that ignored the spin evened out day and night on a locked sea world to 6 K.

## 4. Rivers, lakes, salt

Run-off of each climate cell is shared over the land inside it with weights that sum to one. A flood from the sea inward finds every cell's way out. In a closed basin the lake grows until it evaporates what comes in; what is left of the floor is salt. Bigger inflow than that spills over. Mean flow and its yearly wave are kept.

The wet strip beside a stream is 25 m to each side where it drains 1 km2 and grows with the 0.35 power (OURS). A map cell wider than the strip gets only its share. This matters: taking "land drained" as wetness made every 3 km cell look like a river bank, so a savanna became a forest when seen from further away.

## 5. Soil and life

`cover(climate, place)`; the numbers stand in `life.rs`.

| Part | Law |
|---|---|
| Soil depth | Made at 77 m a million years where bare, less by exp(-2.3 z) (Heimsath and others 1997: form ABSTRACT, numbers PRIOR), faster where warm and wet; worn by the square of slope, the unseen slope included |
| Water | The months run twice through that soil; what streams feed in is added |
| Growing season | Days above 0.9 C. Trees need 94 days averaging 6.4 C: Paulsen & Koerner 2014 (ABSTRACT) |
| Most wood | Grows in a line with rain to about 650 mm a year in warm lands, then closes: Sankaran and others 2005 (ABSTRACT; slope PRIOR), restated as rain over possible evaporation |
| Fire | Grass must grow, then dry. Open or closed: at middling rain a place is grass with few trees or shut wood (Staver, Archibald & Levin 2011, ABSTRACT). Patches burn at their own times and heal |
| Growth | Miami model, Lieth 1975 (coefficients PRIOR; the search could not confirm them) |
| Mangrove | Coldest month above 16 to 20 C, tidal mud (Duke and others 1998, SECONDHAND) |
| Leaves | Needles by winter cold; shed in cold or drought; out above about 7 C (PRIOR) |
| Snow, ice | Degree days; glaciers where snow outlasts the summer |
| Other suns | **THEORY.** Leaves that use the light there is: near black under a red dwarf, bright past 1.1 um (after Kiang and others 2007, ABSTRACT) |

**Land is steeper the closer one measures** (DERIVED, six sites of `planet-land`, rms slope):

| Site | 3 km maps, read at 1.4 km | 1016 m | 312 m | 90 m | 30 m |
|---|---|---|---|---|---|
| tropical range | .058 | .188 | .266 | .344 | .397 |
| northern valley | .039 | .172 | .265 | .380 | .437 |
| mixed forest | .030 | .069 | .111 | .180 | .215 |
| savanna | .015 | .053 | .078 | .102 | .120 |

So a coarse cell must carry the slope it cannot show, or its soil comes out too deep and its cliffs vanish.

## 6. Checks on Earth

Input: ITU-R P.1511 heights and the GLOBE land mask, both out of PyPI packages, read as data (`earth.py`); neither is kept in the repository. Compared with ITU-R P.1510 (yearly warmth) and P.837-5 (yearly rain, itself from a reanalysis). NOAA, NASA and Wikimedia hosts were closed to this session.

@@EARTH@@

Shares of land against a published table of biomes (41.5 % forest, 19.3 % desert and dry scrub, 11.4 % northern forest, 8.7 % tundra; SECONDHAND, and it counts today's farmland by what would grow there):

@@BIOMES@@

**Not right yet:** the lee of the Andes is far too dry (83 mm against about 1080) because no jet runs along the range; the coast of the Atacama is too wet; small tropical islands get twice their rain; interior China and the southern United States get about 40 %; polar coasts are too warm and too wet; the rain belt over open sea is too even from west to east.

## 7. Seams

All-sea world, yearly mean in the middle of a sector against its edge, twelve latitudes: warmth within 0.1 K, wind within 0.3 m/s, rain within 6 % (mostly under 3 %). A faint paler streak in rain near the cube's corners can still be found on the map sheets.

## 8. Cost

CPU, one core of this machine (x86-64, shared), 6 x 128^2 climate:

| Stage | Seconds |
|---|---|
| Raw ground from plates (`planet-surfaces`, TypeScript) | 0.3 |
| First climate, 6 x 64^2 | 2 |
| Rivers cut the land, 6 x 256^2 (`planet-land`, TypeScript) | 7.5 (30 at 6 x 512^2) |
| Final climate: coarse start, then two years at 6 x 128^2 | 7.5 |
| Rivers and lakes, 6 x 256^2 | 0.1 |
| **A whole world** | **about 18** (40 with the 512^2 land used for the pictures) |
| Cloud map 6 x 768^2, one moment | 10 (3.3 on four threads) |
| One landing site: 60 to 80 nested land maps | 120 to 290 on four threads |

Memory of a finished world, as 16-bit maps: climate 6 x 128^2 x 40 numbers = 7.9 MB; land and rivers 6 x 512^2 x 5 = 15.7 MB; cloud 6 x 768^2 x 6 at 8 bits = 21 MB. Twenty worlds without cloud: under 0.5 GB, or 160 MB if far ones keep only the climate.

Shader reads at 3024 x 1890 (5.7 million pixels). COUNTED from the code, not timed:

| Where | Reads |
|---|---|
| Finished ground pixel in a frame | **0 climate reads.** Shares lie in the surface page: 3 page reads and 1 horizon (plan, 2.6), 4 x 5.7 M = 23 M a frame |
| Making one page texel, once | 10 climate textures of four numbers (12 months of warmth, rain, possible evaporation, and four single maps), 3 river maps, about 27 noise octaves near the ground and 6 to 10 from orbit, one run of `cover()` (two rounds of 12 months) |
| A new view of 5.7 M texels, all pages new | 57 M climate reads and 17 M river reads, spread over the frames the pages take |
| Cloud pixel, reference march here | 40 steps x (5 map reads + 1 star x 5 steps x 5 reads) = up to 1200. The live version reads stored star depth instead (`planet-clouds-4`) |

Cheaper settings: *default* keeps mean and two yearly waves of each month series (5 numbers for 12): 5 climate textures a texel instead of 10. *Cheap* also asks `cover()` on every fourth texel where a texel is under 3 m, since climate, slope class and soil change slowly there. Neither was built; the counts are arithmetic.

## 9. What must be built

| Piece | Here now | Missing | Needs |
|---|---|---|---|
| `ClimateMap` | `climate.rs`, deterministic, no crates | WASM build; second star's own round (`lag`, `turns` are read only for the sky) | record, `LightList` |
| Rivers, lakes, salt | `rivers.rs` | share the solver's own rivers with `planet-land` instead of routing again | land map |
| `cover()` | `life.rs` | a WGSL twin for page baking, checked to 1e-5 | climate, page heights |
| Reflectance | `optics.rs`, eight bands, PRIOR values | library spectra; radio | plan 9.1 |
| Stand of trees | `stand.rs` | species mix by niche inside a stand; GPU culling | `living-ground` shapes |
| Weather map | `weather.rs`, one moment | motion: take `planet-clouds-4`'s flow | its GCM relaxed to these maps |
| Life acts back | none | dark forest and wet leaves should warm and water the climate: a second round of the climate with the cover's own reflectance | 8 s more a world |

Build order: climate to WASM; pages take shares from `cover()`; stand and `living-ground` shapes; flow from the simulation; library spectra; the second round.

## 10. The rounds

@@ROUNDS@@

## 11. What still gives it away

@@AWAY@@

## 12. Sources

Seen as abstract or search text in this session unless marked: North, Mengel & Short 1983 · Williams & Kasting 1997 (paper found, formula not seen) · Kaspi & Showman 2015 · Guendelman & Kaspi 2019 · Bretherton, Peters & Back 2004 · Smith & Barstad 2004 · Lindzen & Nigam 1987 · Back & Bretherton 2009 · Rodwell & Hoskins 2001 · Klein & Hartmann 1993 · Shields and others 2013 · Hu & Yang 2014 · Budyko curve with Fu's parameter 2.6 (Zhang and others 2004, SECONDHAND) · Trenberth and others 2007 · Peel, Finlayson & McMahon 2007 (hot desert 14.2 %, savanna 11.5 % of land) · Sankaran and others 2005 · Staver, Archibald & Levin 2011 · Archibald and others 2013 · Paulsen & Koerner 2014 · Heimsath and others 1997 · Fan, Li & Miguez-Macho 2013 (ground water within reach of roots under 7 to 17 % of land) · Ohmura, Kasser & Funk 1992 · Osland and others 2017, Duke and others 1998 (mangroves) · Lieth 1975 (PRIOR) · Kiang and others 2007 · Bruneton & Neyret 2012 · Cordonnier and others 2016, 2017 · Fischer and others 2020 (AutoBiomes) · endorheic land about a fifth of all land (Nature Geoscience 2018, SECONDHAND).

**Downloads to ask for:** ETOPO 2022 at 60 arc seconds coarsened (NOAA), GPCP monthly rain, ERA5 monthly means of wind and warmth at 1 degree, MODIS land cover shares (MCD12C1), the USGS spectral library. They would replace every FIT above that rests on one yearly map.
