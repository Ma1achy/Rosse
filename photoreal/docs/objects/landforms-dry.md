# Dry landforms: wind, desert, faults, slides, ice

Job `landforms-dry`. Code: `photoreal/tools/objects/landforms/`. Pictures: branch `cloud/landforms-dry-images`. Shared rules for the three landform jobs: `landforms/interface.md`.

**What to know first**

- Dunes are now solved, not drawn. One model of blown sand gives crescents, ridges, long dunes, star dunes and plant-held dunes; only the winds, the amount of sand and the plants differ.
- Every landform here follows from a cause and reads the ground under it. None is a stamp.
- **No photograph or full paper could be opened in this session.** The network policy refuses arXiv, Wikipedia, Wikimedia and the NASA and HiRISE picture servers. Sources marked SEARCH were read only as search summaries. The comparisons below are against published numbers and memory, not against pictures side by side. This is the largest gap in the work.
- Nothing here has run on a graphics card. Times are seconds on one core of a shared 4-core cloud machine, often with other jobs beside it.

## State of each landform

States: none, first (recognisable), good (a geologist would name it), finished (good, with near, middle and far views checked against photographs). **Nothing is marked finished, because no photograph could be opened.**

| Landform | Cause rule | Where it occurs | Size law and source | State | Map cost | Faults left |
|---|---|---|---|---|---|---|
| Crescent dunes | one wind, little sand, hard floor | arid lee plains, crater floors on Mars | smallest dune about 20 catch-up lengths (PRIOR; idea SEARCH, Parteli 2007); 1 to 10 m high, 10 to 100 m wide typical (SEARCH) | good | 50 s, 2 MB | largest are over 30 m high, above the usual range; colliding ones make chains |
| Transverse ridges | one wind, much sand | sand sea margins | height near spacing / 12 (SEARCH, Lorenz 2010) | good | 62 s, 2 MB | crests a little too continuous |
| Long dunes | two winds more than 90 degrees apart | Namib, Titan | simple Namib ones: mean height 22 m, spacing 972 m (SEARCH) | good | 59 s, 2 MB | ours stand closer together; no small dunes on their flanks |
| Star dunes | three or more winds, deep sand | sand sea centres | over 100 m high, spacing over 1 km (SEARCH) | good | 67 s, 2 MB | ground view plain |
| Plant-held dunes (parabolic) | one wind, plants that outgrow burial | coasts, desert margins | arms form when Q / (V^(1/3) Vv) falls below about 0.5 (SEARCH, Duran and Herrmann) | first | 29 s, 4 MB | arms thin and straight; bodies still crescent-like |
| Wind ripples | same law, short run | sand below rest slope | 0.1 to 0.15 m on Earth (PRIOR); 1 to 5 m large ripples on Mars (SEARCH, Lapotre 2016, 2021) | good | 11 s, 0.5 MB | does not yet turn with the local slope |
| Canyon, mesa, butte | streams cut, scarps retreat; one map, read at a later age | layered rock, any dry world | retreat 1 to 3 m per 1000 years at the Book Cliffs (SEARCH) | good | 4 s, 2 MB | joint pillars too regular close up; far walls repeat every 8 to 10 km |
| Yardangs | wind along soft beds | dry lake beds, Mars, Titan | length to width 3.5 in the Lut, 4 for least drag; up to 80 m high (SEARCH) | first | none, closed form | some have knife corners; prow not blunt enough |
| Salt pan | brine sinks in cells under the crust | closed basins | polygons 1 to 2 m, whatever the crust (SEARCH, Lasser 2023) | good on the ground, first from the air | none, closed form | from the air it lacks brine stains and shore lines |
| Rift valley | linked fault segments facing each other, worn as they grow | stretched crust | throw is an ellipse-like curve along each fault; no single ratio of throw to length holds (SEARCH, Lathrop 2022) | first | 15 s, 3 MB | no lakes; dated fans not separated |
| Folded ranges | folds rise, hard beds outlast soft | squeezed crust | fold spacing 8 km, height 1 km: ours, Zagros-like (PRIOR) | good | 17 s, 3 MB | one style of fold; no thrusts |
| Landslide | a spoon-shaped piece of a slope lets go and flows | steep slopes | friction 0.1 to 0.2 for great slides (SEARCH, Lucas) | good | 20 to 32 s, 1.2 MB | friction set by hand, not yet from volume |
| Chaos ice | plain broken, rafted, frozen again | thin warm ice shells | blocks have no single size (SEARCH) | good | 15 s, 8 MB | raft edges scalloped |
| Hoodoos | joints cut spurs of a retreating edge; soft beds thin, hard ones cap | jointed, bedded soft rock; Bryce: over 170 freeze and thaw days a year (SEARCH, park pages) | ours 8 to 30 m; fins 30 to 60 m high there (SEARCH) | good | none, solid by distance | pillars too alike; rock too knobbly; feet narrow on steep ground and look stuck on |
| Fins and arches | joints part a sheet; weak feet are eaten through; the opening is a catenary, the shape that carries itself | massive sandstone on a weak bed | ours: span about 27 m | good | none, solid by distance | one opening shape |
| Sand over cliffs (climbing, echo and lee dunes) | the sand solver run over cliff country | canyon mouths | from the solver | good | 30 s, 1 MB | square 2.5 km wide, fades at its edge |
| Titan's dunes | long dunes, four times larger, dark grains | Titan's equator | about 100 m high, 1 to 3 km apart (SEARCH, Lorenz) | first | shares the long-dune square | air is a stand-in on an Earth-sized globe |
| Grooved ice | swaths of tilted blocks, later ones cut earlier ones | stretched ice shells | ridge spacing 0.7 to 2 km: ours (PRIOR) | good | none, closed form | no craters |
| Blades | troughs shelter ice from loss less than crests; all lie one way | methane ice on Pluto | spacing 2 km, height 0.5 km: ours; published values not confirmed | first | none, closed form | valley floors bare |
| Cantaloupe ground | lighter ice rose through the crust | Triton | dimples 30 to 40 km (SEARCH) | first, weak | none, closed form | reads as pits, not a melon skin |
| Hollows | a rock part turns to vapour, floors stop at one depth | fresh rock on Mercury | tens of m deep (PRIOR) | first, weak | none, closed form | edges angular |

**Not started:** dome dunes, megadunes, blowouts, desert pavement, mushroom rocks, inselbergs, tafoni; dust storms, dust devils; strike-slip valleys, pull-apart basins, wrinkle ridges, thrust sheets; scree, creep lobes, rock glaciers; melt sheets, shatter, double and oblique impacts; swirls, sublimation pits; polygon plains; dust and weathering colours; more joined landscapes.

**Faults seen in the full-size pictures:** fold, rift and slide maps end at their edge, and the ground beyond shows straight streaks towards the horizon; skies over airless worlds are plain black, since stars are too faint at a daylight exposure; the salt pan's old crust is browner than intended; the nearest canyon walls look like curtains; the yardang prow in the ground view is a flat cut face.

## How the main pieces work

**Blown sand** (`sand.ts`). Each step: (1) a lid is laid over the ground that falls at most 14 degrees behind a crest, standing for the still air there; (2) drag over the lid from a Fourier transform, stronger on rising ground and leading the crest a little (factors 3.2 and 1.4, PRIOR); (3) the flux chases its full value over a catch-up length; what it gains is dug, what it loses is laid down, never more than is there; (4) sand slides sideways and down the slope; (5) anything steeper than 33.5 degrees slips. Solved on 256 or 512 cells, then refined twice or once to 1024 cells of 2 m. Approximate: no change of the wind by height or by the air layer above, so the largest dunes are not limited by the air's depth as real ones are.

**Any world.** All lengths go with the catch-up length, which goes with grain size times grain density over air density. The same square is stretched, so thin Martian air gives a large factor and Titan's thick air a small one. Today the stretch is set by hand per site; it should come from the body's record.

**Covering a sand sea.** One solved square of 2 to 4 MB covers any area: three shifted copies on a triangle lattice, each owning its own ground, with a narrow blend. No visible repeat was found in our views. In the blends two dunes can cross; the better version runs the solver a few hundred steps on the joined ground.

**Cliffs by age** (`scarps.ts`). Water is routed over a rough plain, streams are kept, and a front runs outward from them, faster in broken rock. The arrival distance less the age enters one profile through planet-land's rock column: hard beds stand, soft beds lie at 32 to 37 degrees. So one 1024-square map holds every stage from slot to lone butte. The same distance gives rays a safe step, which removed holes in thin towers.

**Rifts and folds** (`crust.ts`). Our faults or folds move the ground in 50 steps while planet-land's river solver wears it. Beds move with the ground, so colours and hard ledges follow the folds.

**Slides** (`slide.ts`). Depth-averaged flow with Coulomb friction. It stops when under 1 percent of the mass still moves.

**Overhangs** (`towers.ts`). The ground stays a height. Rock that overhangs is a distance function, asked through the call the renderer already makes for loose stones, so nothing new was added to the renderer. In the engine it needs a small distance brick in the octree cell it stands in.

**Joined desert** (`joined.ts`). The sand solver takes the cliff map as hard ground. Bare moats at the walls, dunes that stream from the tips of buttes and crossing trains between them all come out of the run; none was placed.

**Desert air.** The shared Earth air has a haze depth of 0.008, cleaner than any real desert. Our sites use 0.10 with dust that takes up blue light (PRIOR; 0.1 to 0.4 is usual). This filled the black shadows. The air job may want to raise the shared value.

## How others draw it

All SEARCH unless marked. Costs were not given in the summaries.

| Source | Method | What we take |
|---|---|---|
| Paris and others 2019, Desertscapes | sand moved in packets by rules, over rock and plants, interactive | wind shadow, plants, rock wear in one frame |
| Nilles and others 2024 | the same on a graphics card, better shadows, echo dunes at cliffs | proof that the live version is possible |
| Paris and others 2019, Implicit 3D features | signed-distance arches, hoodoos, caves placed by geology | plan for overhangs |
| Edwards 2013, Journey; Zucconi's write-up 2019 | ripple layers by slope, sharpened coarse copies, glitter | ripples by slope; glitter not done yet |
| Sauermann, Kroy, Herrmann 2001; Schwammle and Herrmann | continuum sand flux with a catch-up length, still air behind crests | the solver |
| Zhang, Narteau, Rozier 2012; Rubin and others | star arms point against each wind for odd numbers of winds; sand cover controls the form | star dunes from separate heaps |
| Duran and Herrmann 2006 | plants against burial | plant-held dunes |
| Ward and Anderson | cliffs driven by streams at their feet | retreat from streams |
| Braun and Willett 2013 (through planet-land) | rivers in one pass down the tree | rifts, folds |

## Checks

`tests/sand.test.ts` and `tests/ground.test.ts`, 11 tests, all pass. They cover: drag strength and lead against the closed form; sand kept within 3 percent over 350 steps (then corrected); no slope over rest; flat sand stays flat; no seams in the quilt; cliff profile and its inverse; bound on the ray step; slide mass kept, resting on slopes gentler than friction and never on steeper ones; salt ridge height; no ray steps through overhanging rock.

## What we must build

| Piece | Exists | Missing | Memory | Cost per pixel | Needed at | Cheapest good version |
|---|---|---|---|---|---|---|
| Sand square, solved | `sand.ts` | worker in the live engine; stretch from the body record | 2 MB at 16 bit with coarser copies about 2.7 MB | none | sand seas | one square per wind kind, made ahead |
| Quilt reader | `tile.ts` | WGSL; seam choice | none | 1 to 3 reads, mostly 1 | all | nearest owner only beyond 5 km |
| Ripples | `dunes.ts` | bend with slope; glitter | 0.5 MB | 4 reads under 0.6 of a crest spacing, else 0 | under about 100 m | normal only |
| Cliff map and profile | `scarps.ts` | join to planet-land's own streams | 2 MB and 16 kB | 1 read, 3 cell patterns, 1 table read | to the horizon | drop cell patterns finer than a pixel |
| Overhangs | `towers.ts`, closed form | distance brick in an octree cell | about 0.3 MB for 64 cells a side | bounded march in the brick | under about 2 km | height only when far |
| Rift and fold maps | `crust.ts` | use planet-land's plates | 3 MB | 3 to 5 reads and gullies | all | planet-land's pages |
| Slides, chaos | `slide.ts`, `ice.ts` | placing by cause | 1 to 8 MB | 2 reads and 7 to 8 noise waves | all | bake detail into pages |

Measured in this CPU viewer: 12 to 105 march steps a view ray and 4 to 69 shadow steps a hit; a full picture took 1.5 to 6 minutes on four cores. In the live engine these heights would be baked into surface pages, so a covered pixel would cost the page read already counted by `planet-surfaces`.

Build order: quilt and sand squares; dusty air; cliff map with safe steps; ripples; pages for the rest; overhang bricks.

## Next pass

1. Open photographs, once the network allows it, and compare each view.
2. Rounder yardang prows; wider arms on plant-held dunes; salt pan from the air.
3. Redo cantaloupe ground and hollows; give hoodoos more variety and smoother rock.
4. Mushroom rocks, inselbergs, scree and rock glaciers, strike-slip valleys, wrinkle ridges, impact forms, dust devils.
5. A second joined place: rift wall, fans, salt pan and dunes.

**Downloads to ask for:** network access to arxiv.org, upload.wikimedia.org, images-assets.nasa.gov, eoimages.gsfc.nasa.gov and hirise.lpl.arizona.edu.

## Sources read as search summaries

Sauermann, Kroy, Herrmann (arXiv cond-mat/0101377); Kroy, Sauermann, Herrmann (cond-mat/0101380); Schwammle and Herrmann (cond-mat/0304695); Andreotti, Claudin, Douady (cond-mat/0201103, 0201105); Parteli, Duran, Herrmann (0705.1778); Kok and others, physics of wind-blown sand (1201.4353); Zhang and others 2012 (Nature Geoscience, ngeo1503); Gadal and others 2019 (1901.09597); Duran and others (cond-mat/0504621); Lorenz and others 2010 (hal-00457315); Andreotti and others 2009 (nature07787); Lapotre and others 2016, 2018, 2021 (Caltech library); Paris and others 2019 (cgf.13815; 10.1145/3342765); Nilles and others 2024 (SciTePress 123156); Lut yardangs, University of Tehran journal 62251; Pelletier and others 2018; Lasser and others 2023 (1902.03600); Ward and Anderson abstracts, GSA 2005 to 2019; NPS Bryce Canyon pages; Lathrop and others 2022 (feart.2022.907543); Lucas and others 2011; McEwen 1989; block heights in chaos (2104.12033); Moores and others 2017 (1707.06670).
