# Planet climate: warmth, water and life on a planet as one system

23 December 2026. Code: `photoreal/tools/objects/planet-climate/`. Pictures and clips: branch `cloud/planet-climate-images`.

**Labels.** ABSTRACT: search text of the paper or its record. SECONDHAND: quoted by another source. DERIVED: our arithmetic, or measured on our own code or data. FIT: chosen so that Earth's own heights give Earth's own climate. PRIOR: from memory. OURS: our choice. **This session could search the web, but every paper site refused to open, so nothing is READ.** No satellite or ground photograph could be opened either: pictures were judged against measured facts and memory, not beside photographs.

## 1. In short

- From a world's record (stars, orbit, tilt, spin, air, relief) one program makes twelve months of warmth, wind, vapour, rain, snow, soil water, sea currents and cloud on 6 x 128 x 128 cells, then rivers, lakes and salt on the finer land. **7 to 8 seconds on one core.**
- Water is counted. What rises equals what falls to about 1 part in 10^8 on every world tried; what the climate hands to the rivers equals what reaches the sea or dries in lakes to about 1 part in 10^7.
- Fed with Earth's own heights and nothing else about Earth's weather, it gives a mean of 14.5 C (measured 13.8), 33 % of land under 250 mm of rain (measured 35 %), monsoons, trade-wind deserts, and one river mouth of 234 000 m3/s where the Amazon is (about 200 000).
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

**Deltas** (`delta.rs`). Where a river above 400 m3/s meets a sea shallower than some 420 m, it builds land: about 1.8 km2 for each m3/s (within a factor of five of well-known deltas: PRIOR), as a fan whose arms split like a tree, each 4.8 Q^0.5 m wide (Leopold & Maddock 1953, PRIOR). Plain, banks, lagoons, mud in the water and mud banks under the sea follow from the distance to the arms. It is one rule for every distance: the arms seen at your feet are there from orbit. Mangroves and reed marsh then come from `cover()` by themselves.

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

| Measure | Made | Measured |
|---|---|---|
| Mean warmth, all / land | 14.5 / 8.1 C | 13.8 / 8.3 |
| Pattern of yearly warmth | match .967, spread of error 3.9 K | |
| Rain, all / land | 1009 / 916 mm | 920 / 701 |
| Pattern of yearly rain (square roots), all / land | match .34 / .55 | |
| Land under 250 mm | 33 % | 35 % |
| Vapour in the column | 22.7 kg/m2 | 23.5 |
| Rivers to the sea and closed lakes | 66 800 km3 a year | 40 000 to 47 000 (PRIOR) |
| Largest river mouth | 234 000 m3/s, on the Amazon | about 200 000 |
| Light sent back | .30 | .29 to .30 (PRIOR) |

| Latitude | -85 | -65 | -45 | -25 | -5 | 5 | 25 | 45 | 65 | 85 |
|---|---|---|---|---|---|---|---|---|---|---|
| Warmth made, C | -30.6 | -0.9 | 11.2 | 21.7 | 25.8 | 25.6 | 21.2 | 7.0 | -5.0 | -9.3 |
| measured | -40.5 | -7.2 | 9.5 | 21.2 | 25.4 | 25.9 | 22.3 | 7.6 | -5.6 | -14.5 |
| Rain made, mm | 143 | 442 | 996 | 439 | 3290 | 2918 | 368 | 797 | 507 | 136 |
| measured | 3 | 267 | 1036 | 757 | 1456 | 1885 | 681 | 852 | 382 | 72 |

The tropical rain belt is twice too strong and too narrow, and the dry belts are too dry.

| Place | Amazon | Congo | Sahel | Sahara | Kalahari | Australia | India | SE China | Paris | Prairie | Moscow | Siberia | Pampas | Atacama |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| made, mm | 1334 | 2329 | 1131 | 347 | 234 | 498 | 967 | 499 | 614 | 98 | 529 | 251 | 88 | 1368 |
| measured | 2532 | 2019 | 613 | 24 | 299 | 303 | 1057 | 1496 | 747 | 352 | 483 | 250 | 1083 | 47 |

**The water budget, 1000 km3 a year** (`planet-climate climate` prints it; the log of each world holds it):

| World | Rises: sea + land | Falls: sea + land | Left over / rain | Runs off | Reaches the sea + dries in lakes |
|---|---|---|---|---|---|
| Earth's heights | 454.9 + 59.7 | 377.3 + 137.4 | 6e-9 | 66.8 | 62.1 + 4.7 |
| terra | 408.2 + 66.8 | 348.7 + 126.3 | 6e-9 | 53.3 | 53.3 + 0.0 |
| dune | 75.4 + 54.3 | 9.6 + 120.1 | 9e-9 | 54.4 | 54.3 + 0.1 |

The land's side closes with its stores: rain on land = rise + run-off + growth of ice + change in the ground (Earth: 137.4 = 59.7 + 66.8 + 11.4 - 0.5). Ice still grows in the balance year because no ice flows back to the sea; in nature it returns as icebergs. **A leak we nearly missed:** where the balance asked for less than no rain, rain was held at none, which made 1.2 % extra water on the dry world, and our own check added that term back and so hid it. It is now taken off the month's rain elsewhere, and the test counts everything.

**Lines by height** (mean over land cells, m):

| Latitude | 0-10 N | 20-30 N | 40-50 N | 50-60 N | 60-70 N | 40-50 S |
|---|---|---|---|---|---|---|
| Tree line | 2980 | 3240 | 1700 | 1110 | 530 | 840 |
| Snow line | 4290 | 5440 | 3620 | 2750 | 1810 | 2390 |

The snow line is highest in the dry belts and lower at the equator, as on Earth. The tropical tree line is some 800 m low (3800 to 4000 m is usual: PRIOR).

Shares of land against a published table of biomes (41.5 % forest, 19.3 % desert and dry scrub, 11.4 % northern forest, 8.7 % tundra; SECONDHAND, and it counts today's farmland by what would grow there):

| Ice | Bare cold | Tundra | Alpine meadow | Northern forest | Leaf-shedding | Warm wet forest | Rain forest | Dry forest, savanna wood | Savanna | Grassland | Scrub | Desert |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 8.3 % | 2.7 | 8.8 | 4.5 | 9.4 | 2.1 | 2.4 | .8 | 18.1 | 10.1 | 6.0 | 16.2 | 10.5 |

All forest: 32.8 %. Rain forest and leaf-shedding forest are far too small, dry wood too large: the tropical rain is strong but its season too long, and the eastern sides of continents too dry. The words are read off the shares afterwards; no rule uses them.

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

Every round: draw, look at full size, name the three worst faults, mend. Small pictures from most of them are on the images branch.

| Round | Three worst faults | What was done |
|---|---|---|
| 1. First globes | Overcast everywhere; flat land; one tone | Cloud cover from the climate, not from noise; soil and rock tones; light through the air |
| 2. Weather | Cloud like marbled ink; deserts in blotches; checkerboard rain | Shorter tracing, storms placed by how stormy the month is; pressure smoothed over 800 km; dryness averaged over the year |
| 3. Cloud body | Flat grey decks; no shade; hard rims | Cloud water spread log-normally, columns marched, light through the layers |
| 4. Ground | Trees like beehives; green grass in the dry season; soil like clay | Grown plants from `living-ground` near the eye; grass greenness from soil water; clods, stones, litter |
| 5. From the air | Visible border between pages; a savanna that became forest with distance; melted mountains | One stand at every distance; wet strips by stream size; unseen slope; gullies down the fall line |
| 6. Whole land | Purple-grey sheets with hard outlines: **the ground under leafless trees was missing, so light was lost**; ice only in whole climate cells; blocky river strips | Litter under crowns; the parts now add up; ice from snow that outlasts the summer at that very place; round strips |
| 7. Coasts and tropics | Rivers end in drowned inlets, no deltas; flat teal shallows; equatorial cloud in curls | Deltas built where a big river meets a shallow sea; water colour from depth, light and mud; tropical towers follow the wind for hours, not days |
| 8. Fire and water | Lush grass on burnt ground; dry grass lime green; **water made from nothing on the dry world** | One fire history for soil and plants; straw tint; the leak closed |
| 9. The descent | A seam straight across the sky; tall cloud with upright walls; square blocks of steepness from 200 km | Ice cloud spread and read smoothly; towers rise from their rims; steepness read between points |

## 11. What still gives it away

1. Tree crowns from the air are domes of a few kinds; from close by each species has only some shapes, and far crowns repeat in brightness.
2. Mountains inside a landing site are good; between the 3 km globe map and the finer squares the relief is too soft, and rivers break or lakes are cut where two squares of `planet-land` meet.
3. Ice sheets and glaciers are bright and smooth, and the edge of a high ice field can follow the 80 km cells of the climate in straight pieces: no crevasses, no dirt, no flow lines. Seen from 100 km they look like cloud.
4. Clouds keep one grain at every size. Seen from the side, low distant towers show upright streaks, because cloud is kept as columns. Fog is missing.
5. Dry ground close by is one kind of clod; no gravel fans, no salt polygons, no dune ripples of the right size.
6. Grass tufts are sparse and all of one height; there are no fallen logs, no black trunks after fire, no animals or tracks.
7. **Dry-season wood is one even mauve-brown from orbit, over whole regions.** This is the worst fault on the globes: it is still land of a single colour. The model's tropical rain forest is too small.
8. River water has no bars or rapids; strips of river wood look beaded from 14 km; the arms of a delta are ribbons of even width that sometimes cross; lagoons have pale rims that are too even.
9. The rain belt over the ocean is a band of nearly equal strength all round.
10. Permafrost only appears through cold soil and short seasons; there is no patterned ground. The sea breeze is part of the warm-ground pressure, not a daily wind.

11. The last frames of the descent clip pass through a treetop.

**How far the checks go.** No photograph could be opened, so the comparison with real satellite and ground pictures that was asked for was not done. The pictures were drawn over some hours while faults were being mended, so earlier ones (tree line, range and savanna from the air) lack the last changes to grass and cloud. That a far view equals the mean of near ones is tested for `cover()` and for the stand of trees, not for deltas or cloud.

## 12. Sources

Seen as abstract or search text in this session unless marked: North, Mengel & Short 1983 · Williams & Kasting 1997 (paper found, formula not seen) · Kaspi & Showman 2015 · Guendelman & Kaspi 2019 · Bretherton, Peters & Back 2004 · Smith & Barstad 2004 · Lindzen & Nigam 1987 · Back & Bretherton 2009 · Rodwell & Hoskins 2001 · Klein & Hartmann 1993 · Shields and others 2013 · Hu & Yang 2014 · Budyko curve with Fu's parameter 2.6 (Zhang and others 2004, SECONDHAND) · Trenberth and others 2007 · Peel, Finlayson & McMahon 2007 (hot desert 14.2 %, savanna 11.5 % of land) · Sankaran and others 2005 · Staver, Archibald & Levin 2011 · Archibald and others 2013 · Paulsen & Koerner 2014 · Heimsath and others 1997 · Fan, Li & Miguez-Macho 2013 (ground water within reach of roots under 7 to 17 % of land) · Ohmura, Kasser & Funk 1992 · Osland and others 2017, Duke and others 1998 (mangroves) · Lieth 1975 (PRIOR) · Kiang and others 2007 · Bruneton & Neyret 2012 · Cordonnier and others 2016, 2017 · Fischer and others 2020 (AutoBiomes) · endorheic land about a fifth of all land (Nature Geoscience 2018, SECONDHAND).

**Downloads to ask for:** ETOPO 2022 at 60 arc seconds coarsened (NOAA), GPCP monthly rain, ERA5 monthly means of wind and warmth at 1 degree, MODIS land cover shares (MCD12C1), the USGS spectral library. They would replace every FIT above that rests on one yearly map.
