# Ground history: ground made by what happened to it

23 Dec 2026. Job `ground-history`. Code: `photoreal/tools/objects/ground-history/`. Pictures: branch `cloud/ground-history-images`.

**What to know first**

- One chain serves every world: world -> conditions -> history -> ground state -> picture. The routine that draws reads the state only. A test checks that it imports no process and that no process file names a planet.
- A rock record says what the rock is made of and how strong, porous and soluble it is. Its cracks, pits, coats, scree and soil come from thirteen operators.
- One sandstone body with one seed gives eight clearly different places. Only the world record changes.
- The table that picked a land by name no longer picks anything. It gives a word for people to read (`names.ts`).
- **No paper and no photograph could be opened.** This session could search but not fetch. Every source below was read as a search summary, or is from memory. The side-by-side with real photographs is still owed.
- Nothing here has run on a graphics card. Costs are counts, or seconds on a shared 4-core machine.

**Labels.** SEARCH: read only as a search summary. PRIOR: memory. DERIVED: worked out or measured here. OURS: our own choice. Nothing is labelled READ, because nothing was read in full.

## 1. The interface

World -> conditions at a place -> history -> ground state -> picture. Import these; do not copy them.

| Step | Call | File | Gives |
|---|---|---|---|
| World | `World`, `WORLDS`, `stands(w, T)`, `airDensity`, `airColumn` | `world.ts` | gravity, air, star, liquid, swings of temperature, wind, hits, age, life. Named worlds are presets; no process reads a name |
| Rock | `Stone`, `STONES` | `stone.ts` | what it is made of, strength, porosity, how it dissolves and decays, beds, sheets, melt. **Never cracks, pits, coats or stones** |
| Place | `Spot` | `conditions.ts` | what the land maps know: height, slope, hollow, walls above, drainage area, distance carried, sink, sand supply, waves, warm water |
| Conditions | `conditions(world, spot, grainDensity)` -> `Cond` | `conditions.ts` | temperature, rain, run-off, dryness, frost share, wind over its threshold, sand flow, flood depth, largest grain moved, grain that floats |
| Laws | one function each | `laws.ts` | numbers with their source beside them |
| History | `historyOf(world, stone, years)` -> `Episode[]` | `history.ts` | ordered list of `{ process, years, then? }`; `then` holds what was different about the world at that time |
| Working through | `live(world, stone, spot, episodes, palette)` -> `Ground` | `history.ts` | the ground state at one place |
| Operators | `OPS[process](state, step)` | `operators.ts` | one for each process; leaves the state untouched when its means are missing |
| Ground state | `NAMES`, `G`, `get`, `set` | `state.ts` | a row of plain numbers, below |
| Page | `makePage(body, n, cell, x, y)` -> `Page` | `page.ts` | worn heights, and the state as maps of a quarter of the size each way |
| Reading | `heightAt(page, x, y)`, `coverAt(page, x, y)`, `stateAt(page, x, y, row)` | `page.ts` | smooth reads; states blend, so kinds have no borders |
| Picture | `ground(row, body(stone, seed), site, out)` | `ground.ts` | height above the page, colour, gloss at any pixel size. Reads the row and the rock only |

**Ground state** (lengths marked log2 are kept as powers of two)

| Group | Numbers |
|---|---|
| Loose cover | `cover` depth m, `grain` log2 m, `sort` spread, `rnd` roundness, `fine` share of silt and clay, `damp`, `cr cg cb` colour |
| Stones | `stones` share of ground, `stoneL` largest (log2 m), `stoneR` roundness, `stoneCut` planed by wind, `sunk` buried share, `er eg eb` colour |
| Cracks of the cover | `plate` width (log2 m), `plateD` depth, `plateO` opening, `plateE` raised rim, `plateF` stones in the rims, `plateHex` pattern, `plateOn` strength |
| Break of the rock | `block` spacing (log2 m), `open`, `step` how far blocks stand out, `hex` columns, `worn` corner radius, `flakeT` `flake` sheets, `shell` glass chips |
| Holes | `pit` (log2 m) `pitA` share `pitBed` along beds; `bub` `bubA` gas bubbles |
| Wind | `flute`, `polish`, `wx wy` direction, `rip ripH` ripples, `rip2 rip2H` large ripples of thin air |
| Skins | `rust`, `varn`, `dust` with `dr dg db`, `lime`, `salt`, `frost`, `glass`, `rope`, `rind`, `bleach` |
| Life | `mat` with `mr mg mb`, `lichen`, `turf` |
| No air | `pock`, `pockMin`, `ripe` |
| Built by water | `terrace`, `rill` |
| Thaw | `melt`: how far lying snow or bare ice has thawed |

**For sister jobs**

| Job | Take | Give |
|---|---|---|
| ground-close | the stones, cover, crack and skin groups as the input of your shapes | better shapes behind `ground()`; keep its arguments |
| rivers-lakes | `Cond.q`, `depth`, `moves`, `floats` and the operator `run` | `Spot.area`, `km`, `sink`, water level |
| ocean-2 | `Spot.surf`, the operator `salts` | wave strength along the coast |
| plant-kinds, living-ground | `turf`, `lichen`, `mat` shares, `cover`, `fine`, `damp`, `Cond.moist` and `T` | cover shares back into `turf`; it shields ground from wind and run-off |

To add a process: write one operator, add its name to `Process` and to the order in `historyOf`, and add a test that it leaves nothing without its means.

## 2. Audit: what was typed in by hand

From `land-kinds/matter.ts`, `biomes.ts`, `tiles.ts`, the lands, and `terrain/`.

| Property | Where it was set | Process that should make it | Now |
|---|---|---|---|
| Joint width, opening, step (`crack` L, open, step) | each of 13 rock records | burial and lifting, frost, cooling, solution | bed thickness x 1.1, then frost, cooling and solution change it |
| Columns (`crack.kind` = column, L 1.3) | dolerite record | cooling rate | 0.3 x diffusivity / front speed |
| Curved chips (`shell`) | obsidian record | melt that set before crystals could grow | depth of glass against depth in the flow |
| Thin sheets (`slab`) | slate, shale, sinter records | cleavage; daily heating; frost | cleavage is a rock property; heating and frost add flakes |
| Pits (`pits` L, deep, share) | sandstone, limestone, redbed, travertine | salt in porous rock; solution | from salts, porosity, dryness and time; along weak beds and in shelter |
| Gas bubbles | basalt record | gas and pressure | gas law at the depth and air pressure |
| Rust, dark, lichen | every record, 0 to 1.6 | decay, varnish, life | decay depth and iron; varnish growth less wear; moisture and warmth |
| Soil colour (`SOIL`, 12 mixtures) | by land | decay, leaching, dust, humus | rock minerals turned to clay and iron oxides by age and warmth, plus humus and dust |
| Stone size, cover, roundness (`rubble`, `Floor`) | by land | frost, heat, wind lag, floods, distance carried | each from its operator |
| Mud plate width, salt plate width | 0.24 m, 1.1 to 1.7 m | drying depth; brine rolls | 3 x drying depth; diffusion over evaporation |
| Ripple spacing | 0.105 m | hop length; drag in thin air | from wind, gravity and air density |
| Snow cups 0..1 | by land | thaw days | from crossings of the freezing point |
| Wetness | by land | supply against evaporation | from the conditions |
| Which land stands where (`biomes.ts`) | a table of 40 soft boxes | everything above | replaced; the table gives names only |
| Wall faces (`face.ts`: relief, massive, stain) | by scene | bed strength, run-off | not touched here; `ground.ts` draws its own faces |

**Already caused, and kept:** rivers, slopes, valley sediment, dunes and lava on the maps; mat colours from water temperature; crater counts from age; colour from minerals by the Kubelka-Munk law; roughness of fracture faces; biome climate (`takeUp`), now used only for names and for the stand-in trees.

## 3. The laws

All in `laws.ts`, each with its label beside it. "Stretched" says where we use a law outside the range it was measured in.

| Process | Law and numbers | Source | Stretched |
|---|---|---|---|
| Mud cracks | spacing = 3 x layer depth, for layers over about 2 mm. Another study finds plate area growing as depth to the 4/3 in thin films | Goehring and others 2010; Ma, Lowensohn, Burton 2019: SEARCH | used for ground ice, where the layer is the yearly cold wave |
| Rock joints | spacing 0.8 to 1.2 x bed thickness when saturated | Bai and Pollard 2000: SEARCH | massive rock without beds: 2.2 m, OURS |
| Salt plates | about 1 m to a few metres, set by brine rolls in the ground, not by crust thickness | Lasser, Nield, Goehring 2023: SEARCH | gravity left out of our form |
| Columns | front speed x width / diffusivity = 0.3 (field), 0.2 (starch) | Goehring and Morris 2008: SEARCH | none |
| Cooling front | conduction: width comes out as 0.3 of the depth below the cooled face; 6e-7 m/s when water gets in | DERIVED; PRIOR | - |
| Bubbles | gas law at total pressure, at most 0.65 | DERIVED; limit PRIOR | - |
| Frost cracking | time spent 3 to 8 K below freezing; strong rock cracks as cold as -15 C | Walder and Hallet 1985, Anderson 1998, Hallet 1991, Rempel 2016: SEARCH | other liquids: span scaled by freezing point |
| Heat stress | cube of the swing, counted by cycles | mechanism Delbo and others 2014: SEARCH; exponent and rate PRIOR | long days |
| Wind threshold | 0.111 sqrt(density ratio x g d + 3e-4 / (rho d)); impact over fluid threshold 0.8 Earth, 0.1 Mars, over 1 Venus and Titan | Shao and Lu 2000, Kok and others 2012: SEARCH | none. We get 0.24 m/s Earth, 1.6 Mars, 0.03 Venus |
| Wind wear | sand flow x grain energy / strength, set to 7.7 to 210 micron a year for Mars with much sand | NTRS record: SEARCH | dense air |
| Flood transport | Shields number 0.045; gravity cancels between drag and weight; thresholds alike on Earth, Mars, Titan | Burr and others 2006 and later work: SEARCH; 0.045 PRIOR | none |
| Rounding | saturating with distance; weak rock wears up to 100 times faster; water ice rounds in a few km | Attal and Lave 2009; Titan tumbler 2020, 2022: SEARCH; distances PRIOR | - |
| Fining downstream | exponential, 2 % a km; field rates are 10 to 100 times the wear in tumblers, so it is mostly sorting | Sternberg 1875 through 2021 studies: SEARCH; 2 % PRIOR | - |
| Soil depth | made at 53 m a million years bare, falling by e every 0.5 m; thin on crests | Heimsath and others 1997, 2000: SEARCH | - |
| Decay rate | activation energy 60 kJ/mol; run-off to the 0.65 | White and Blum 1995: SEARCH; power PRIOR | over 300 K, where one study warns it is too fast |
| Weathered rind | 0.08 to 0.34 mm a thousand years in the wet tropics; line then root of time | Guadeloupe studies, Sak and others 2004: SEARCH | - |
| Varnish | 0.6 to 2 micron a thousand years over long times, 12 to 40 when young | Liu and Broecker 2000: SEARCH | - |
| Salt holes | salt sits 4 to 20 times richer in back walls, near the drying front; rims stay dry | Bruthans group 2018, 2022: SEARCH; growth as root of time OURS | - |
| Broken airless soil | median depths 3 to 9 m on lunar plains; growth limits itself. Depth and age match poorly in the data | 2025 study; Quaide and Oberbeck 1975: SEARCH; power 0.6 OURS | - |
| Life of stones | 1.9, 4.6, 10.3, 22 million years for 10 g to 10 kg; half of stones over 2 m gone in 40 to 80 | Horz and others 1975, Basilevsky and others 2013: SEARCH | our fit gives 54 for 2 m |
| Smallest crater | a stone must outweigh the air it sweeps up | DERIVED | - |
| Stone pavement | grows on settling dust that lifts the stones | Wells and McFadden: SEARCH | our lag still works by loss of fines |
| Scree | rests near 35 degrees; largest stones roll furthest | talus studies: SEARCH | taken as free of gravity |
| Large ripples of thin air | grow with viscosity over density | Lapotre and others 2016: PRIOR | the constant is ours |

**How others make ground by process** (all SEARCH)

| Work | Method | What we take |
|---|---|---|
| Dorsey and others 1999, weathered stone | a thin volume along the surface; water carries minerals | skins kept apart from the body |
| Beardall and others 2007, Jones and others 2010 | rock wears by its curvature, on voxels | corners round with rind depth, in closed form |
| Cordonnier and others 2017 | layers of rock, sand, humus and plants; events act on them in turn | layers and events; plants shield the ground |
| Iben and O'Brien 2006 | cracks grown from a stress field on a mesh | the idea of one pattern with many drivers; our pattern needs no growth step |
| Federl and Prusinkiewicz | finite elements for drying mud and bark | that thickness sets the scale |
| Vanek and others 2011 | tiles of several resolutions on the GPU | a page maker that could move there |

## 4. The operators

Order in every history: small hits, decay, heat, frost, run-off, spray and waves, minerals left by drying, springs, wind wear, drifting sand, drying, plants, snow. A melt sets first. A world that was wet and no longer is gets four earlier episodes with its old air. Slow and deep comes first, quick and shallow last.

| Operator | Leaves | Does nothing when |
|---|---|---|
| `cool` | columns or crust plates, ropes, glass, bubbles | the rock never melted |
| `rot` | rind, rust, clay, soil, rounded corners, solution pits | no liquid falls |
| `run` | rills, stream gravel by size, roundness and sorting, silt in sinks | no liquid |
| `frost` | closer joints, angular blocks, sorted ground, wedge plates | no pore liquid, or never in range |
| `heat` | flakes, split stones, grit | no daily swing, or no day |
| `wind` | grooves, polish, cut stones, lag | no air, or wind under threshold |
| `drift` | sand, two families of ripples | same |
| `settle` | dust, varnish, lime, salt holes | no air and no liquid |
| `salts` | spray pits, washed and rounded shore stones | no sea |
| `dry` | mud plates, curled when thin; salt plates | no liquid now or ever |
| `spring` | terraces, lime or silica, mats or iron by temperature | no warm water |
| `hits` | broken soil, pits, stones, darkening | air heavier than about 0.5 t/m2 |
| `grow`, `snow` | plants, lichen; snow, cups, melt holes | no life; too warm or no liquid |

**The page maker** (`page.ts`) wears the body in 8 to 110 fixed steps: faces go back by the rate of each bed, faster along joints; what comes loose lies or slides at 35 degrees; waves cut near open water; a river gets one way out by priority flood (Barnes and others 2014, PRIOR) and a bed that always falls. Then hits, sand banks, and the history at every fourth cell. Same seed, same bits (test).

**Two things the pictures taught**
1. With scree at its foot a wall goes back into a plane at the angle of rest. That is real, but our joints first tripled the wear, so every damp cliff became such a plane.
2. A pattern whose size follows the state smoothly is sheared into fans. Sizes now go in steps; only strengths blend.

## 5. Results

19 tests, 2 s: `node --test tests/*.test.ts`. The older sets still pass with both branches joined: land-kinds 19, terrain 12, planet-surfaces 29, planet-land 25.

**Brightness at every distance** (DERIVED, test: within 22 %)

| Ground | 2 mm | 1 cm | 5 cm | 30 cm | 2 m |
|---|---|---|---|---|---|
| Desert floor | .317 | .308 | .300 | .307 | .313 |
| Mud | .365 | .356 | .352 | .350 | .350 |
| Salt | .683 | .673 | .669 | .668 | .670 |
| Airless | .047 | .046 | .046 | .045 | .045 |
| Bare lava | .061 | .060 | .060 | .059 | .059 |
| Frost ground with snow patches | .571 | .572 | .578 | .655 | .685 |

The last row is the weakest: snow patches grow brighter by a fifth when they go below a pixel.

@@WORLDS@@

## 6. Cost

@@COST@@

## 7. What we must build

| Piece | Exists | Missing | Inputs | Memory | Cost | Needed at | Cheapest good version |
|---|---|---|---|---|---|---|---|
| Conditions and history on the worker | `conditions.ts`, `history.ts`, `operators.ts` | a queue beside the land worker; climate maps in place of `Spot.wet`, `dT` | record, land maps | none kept | 0.13 s for 64 x 64 places, 0.5 s for 128 x 128 | all pages | one history for a whole page |
| Page maker | `page.ts` | `det.ts` powers in place of engine ones, for equal bits on all machines; Rust | body, seed | working arrays 10 MB | 4.4 s at 512, 0.8 s at 256 | cells of 0.1 to 4 m | 256 cells |
| State textures | 71 planes of floats | packing to 8 bit; most ground uses 25 to 40 | page | table above | 4 to 6 texture reads | under 1 km | 32 numbers |
| Pattern library | `lib.ts`, `cells.ts` | WGSL copy, tested number for number | seed | none | table above | under 1 km | drop the third size of each |
| Tile maker | `land-kinds/tiles.ts` | compute passes, moving rows | state, patterns | as in `land-kinds.md` | one ask a cell | under 1 km | - |
| Rock and stones as solids | height only | reads in the octree cell, as `terrain-shared` says | same patterns | brick | - | under 30 m | height |
| Shares from maps | `Spot` | area, sink, sand, vents from `planet-land`; waves from `ocean-2` | maps | in maps | 1 read | all | - |

Build order: pattern library with its test; state packing; `ground()` in WGSL against this code; page maker on the worker; climate maps; solids.

## 8. Rounds

@@ROUNDS@@

## 9. What still gives it away

@@GIVE@@

## 10. Not opened, and downloads to ask for

Refused by the session's network rules: en.wikipedia.org, arxiv.org, esurf.copernicus.org, ncbi.nlm.nih.gov, pubs.usgs.gov, api.crossref.org. Wanted first: arXiv 1201.4353 (Kok and others, wind), 1211.6762 (Goehring, cracks), 1807.06126 (drying films); Heimsath 1997; Attal and Lave 2009 for wear a km by rock; the USGS spectral library.
