# Star life

Imagined life that lives on stars, from one cell to an infected region of the galaxy. Astrophage, Taumoeba and the Petrova line come from Andy Weir's novel *Project Hail Mary*; the plasma being that gained a shell is the owner's (`photoreal/docs/briefs/STAR-LIFE.md`, part 1, which decides what it is). Off by default, under `imaginedLife`. Code: `photoreal/tools/objects/star-life/`. Pictures: branch `cloud/star-life-images`.

**Labels.** SEARCH: read as a search extract only. Every paper site we tried refused this machine, so no source below was read in full. PRIOR: from memory. DERIVED: worked out here. BRIEF: the owner's number. OURS: chosen, with its reason.

**Invented, and nothing else is:** energy kept as neutrino mass; a plasma that holds itself together inside a cool shell; heat turned into one narrow line at 26 µm by one face. All that follows is ordinary physics with those three as input.

## 1. What the rules say (`cell.ts`, `rules.ts`, `num.ts`)

Everything is a formula of (seed, stars, edits, time). Nothing is stepped, so any year is reached at the same cost and with the same bits. Existence uses whole-number hashes and our own exponential and logarithm.

| Law | Number | From |
|---|---|---|
| Heat of a shell | black body at 370 K, 1 060 W/m², peak 7.8 µm | BRIEF |
| Push of starlight over weight | 1.00 at the Sun for a coat of 6e-14 kg, .02 at a red dwarf, over 10 at a hot white star. Does not change with distance | DERIVED |
| Which stars can be lived on | that ratio between .45 and 2.2: sun-like stars, 6 % of all in our stand-in field | DERIVED; width OURS |
| Drive | 10 m/s², .36 mW a cell. A face smaller than its wave cannot make a beam: pattern (1 + cos)², half the power is push | OURS; DERIVED |
| Trip to a quarry at .72 au | 2.4 days | DERIVED |
| One round: star, planet, star | 26 days; numbers double in .5 to 3 years | DERIVED from OURS |
| Crowding | growth stops at a cover of 12 to 42 %, by seed. Over 24 % a mat founders after 4 to 18 years | OURS |
| Stages | none; early from 1e-6; bloom from 3 % cover; collapse while it falls. Causes of a fall: hunters, carbon spent, crowding | OURS |
| After a fall | blooms return in numbered windows, each with its own seed | OURS |
| Quarry | air with enough carbon gas to brake in and to coat a bloom; nearest to where a cell neither gains nor loses heat | BRIEF; DERIVED |
| Voyage to another star | .05 to .12 of light's speed; range set by how long a full cell stays warm in the dark | OURS; DERIVED |
| Nitrogen | kills half the hunters in a day at .06 bar, steepness 3. It sits in the metal-sulphur site that opens shells, as in the enzyme that fixes nitrogen, whose half-filling pressure for one kind is 30 to 58 kPa (SEARCH, 9) and about 10 kPa for the common kind (PRIOR) | OURS |
| Where hunters live | the .05 bar deck of the quarry. Venus: .0018 bar of nitrogen there, all live. A wet world like ours: .39 bar as they sink, under 1 in 100 | DERIVED |
| Seeding | 12 % of wet, nitrogen-rich worlds the hunters reach | OURS ("a chance", BRIEF) |
| Rarity | .35 outbreaks in a cube of 400 pc in 12 000 years, each within 60 pc | OURS |

**Gaps filled.** *What the hunter is:* carbon-and-water life that arose in the cloud drops of one quarry world, where dead cells rained in with metal and heat. *What a dead hunter leaves:* chemistry, not a body plan: 20 of 64 building blocks, their handedness, one of four metals, the length of its oils. *The neutrinos:* they leave unseen; a mass death makes no flash. *Delay:* `seen()` answers with the state as it was when the light left.

**Honest limit.** Inside its 60 pc an outbreak reaches nearly every star that can host it (97 % in the drawn case). Rarity comes from how few outbreaks there are, not from patches inside one.

## 2. What each thing is made of

**Infected star** (`mat.h`, `infected.py`, `near.h`). One field says how good a place is: patches stirred by the star's own slow flow (giant cells, eddies, faster equator), gathered on supergranule edges, thinned where the field stands upright and over dark spots. The cover asked for is a cut through that field, so a growing bloom only spreads from where it is, and the mean cover equals the record's number. Depth takes the same share of every wave: no tint. Close by, the map becomes a marched layer above the granules. *Collapse:* holes with crowded rims that run together (OURS).

**The star's light** in the record is `L (1 - cover)`. Planets, climate, clouds and the arc read that number and no other.

**The arc** (`arc.py`). Strands leave a pole along the star's open field lines (its own field model), turn for the planet, come back to the sunny side of the star. Speeding up half way and braking the rest gives density: bright at both ends, thin in the middle. Seen at one moment the stream is bowed by *v T u (1-u)²*, because each cell aims at where the planet will be and must have its speed by then (DERIVED). Every drive points at the star in the first half and at the planet in the second, on both ways, so a watcher beyond the planet sees the planet's half 26 times brighter than the star's, one behind the star sees it some 260 times fainter, and all see a dim place where the drives turn round. In visible light it is a faint shadow: depth up to .4 at the feet of the densest strands during a bloom, a few hundredths elsewhere near the star.

**Quarry world** (`quarry.cpp`). The crowd's depth is arrivals x 9 days x shadow of a cell over the planet's area: .9 at a star cover of .04 %, 27 at 1.2 %, 820 at 36 %. So a quarry turns black long before its star looks ill. Its pattern is where cells landed on each past day, carried by the air (once round in 4.4 days, slow drift to the poles). The clean cloud is a stand-in with a Venus-like brightness; planet-air owns the real one.

**The cell** (`shell.py`, `tracer.cpp`). Real triangles, traced. Four causes give the form: rolled carbon closes with twelve corners, so it is slightly faceted; carbon grows by winding steps round a flaw, so leaves end in a spiral stair (SEARCH, 5); a cooled shell creases; one dish sends the line. A skin that returns 3 % looking down and nearly all at a glance: black, with form from the bright rim, the star below, neighbours and edges.

**The hunter** (`hunter.py`). Soft arms run together, a lip that wraps its prey, bubbles in which shells dissolve, rust-coloured grains of metal. Light passes through it. Nitrogen: it pulls in, wrinkles and clouds.

**Planets of an infected star** (`climate/`). `light.ts` gives the share of light left, year by year; `dimmed.patch` lets `planet-climate` run on from its settled state with that light, sea and snow remembering. No temperature is set by us:

| Year | Star's light | Mean | Sea frozen |
|---|---|---|---|
| 30 | 1.00 | 14.8 °C | 6 % |
| 38 | .89 | 10.7 °C | 10 % |
| 40 | .70 | -4 °C | 37 % |
| 42 | .62 | -32 °C | 99 % |
| 52 | .61 | -55 °C | 100 % |
| 58, four years after the fall | .99 | -15 °C | 90 % |

The world freezes in four years and thaws far more slowly: ice throws back the light that returned. Published models tip at a loss of 4 to 11 % if it lasts for centuries (SEARCH, 12), so 39 % is far past the edge.

**Seeded worlds** (`seeded.ts`). Life-core draws each world's plans from that world's own seed. The shared record only sets pigment by metal, gloss by oil, and which way stems wind. Result: unlike forests, one chemistry, one hand.

## 3. Looks: targets

| Feature to show | Shown |
|---|---|
| Threads, curls and patches like algae from orbit, no two alike | yes |
| Mat follows field, flow and cells of the star | yes |
| Same grey at every wavelength | yes |
| Black that reads as form without lifting it | yes |
| Leaves seen through, one over another | yes |
| Drive only in its own band, from one face | yes |
| Arc uneven along its length and by viewpoint | yes |
| Crowd to single cell without a jump | rule and test only, no clip |
| Mat with real height, side-lit gaps | partly: edges look furred |
| Quarry haze with distance and beams | partly |

## 4. Rounds

1. *First tracer, cells as height maps:* rubble with moiré rings. Cause: relief read from a coarse map with a marching step. Thrown away; real leaves instead.
2. *Leaf shells:* read as scratched stone, too grey. Smoother stairs, tighter gloss, horizon low in the frame.
3. *Hunter:* popcorn. Cause: ripples as small as a grid cell and air-to-water bending. Smooth skin, set in a drop, seen from above.
4. *Arc:* a hard dark band and a stream lying along the planet's orbit. Causes: all drives turned at one place; cells did not match the planet's speed. Both laws put right; the stream now falls on the planet.
5. *Quarry:* even grey marble. Narrower landing place, landings in pulses, stretched by the wind.
6. *Seeded worlds:* near-black plants and grainy soil. Thinner pigment, a little haze, finer soil.
7. *Tracer:* a white rough ball lost 9 % of its light. Light thrown into the rough surface now comes out after one more bounce; the test holds within 3 %.

8. *Mat close by:* edges stood up like fur, because one stored column was drawn as a tall wall. Layer cut from 2.6 to 1.55 thousand km; threads and curls now lie down. Still the weakest star view.
9. *Arrivals:* strands ran past the planet. Their aim is narrowed to under half its radius. *Flight clip:* a whip turn in half a second is now spread over five.

## 4a. What works, what does not

**Works:** the rules and their tests (20); the infected star at all stages and its clip; the arc from the side, from the planet and in flight; the cell whole, dividing, broken and in thousands, in three bands; the hunter feeding and dying by dose; the climate answering to the dimmed light; seeded worlds that are kin at a glance; the map.

**Does not, or not yet:**
- No real photograph was opened, so no picture has been judged beside one.
- Nothing runs on a graphics chip. The default and cheap settings are counted, not built, and no picture compares them with the reference.
- No clip shows a cell change from crowd to mesh. The rule sums to one and moves smoothly in a test; that it cannot be seen is unproven.
- The mat's edges close by are still a little rough, and the quarry's wind pattern has wood-grain lines.
- The quarry's clean cloud is a stand-in: `planet-air-2` needs some 25 GB of other branches to draw Venus, too much here.
- The infected world freezes in four years because planet-climate gives the sea 60 m of mixed water and no ice thickness. True freezing is somewhat slower and thawing slower still. Dead forests vanish at once.
- Inside an outbreak nearly every fit star is reached. If patches are wanted inside one, lower `LAW.land`.
- Shed heat at 26 µm and beyond is counted as a full black body; a 10 µm cell gives somewhat less there.
- The star field is a stand-in: `universe-catalogue` holds galaxies, not single stars yet.

## 5. Cost at 3024 x 1890 (5.7 million pixels)

Counts, not timings. "Reads" are texture reads.

| Piece | In the engine | Memory |
|---|---|---|
| Mat on a whole star | field baked to a cube map, 6 x 1024², two layers, renewed about once a day of star time, one face a frame; a pixel: 2 reads, 2 exponentials. Drawn direct, as here: 26 flow steps of 18 noises, about 500 noises a sample | 25 MB, 16-bit |
| Mat close by | march of 24 to 32 steps in the thin layer only, 1 map read and 2 tile reads a step; reference uses 72 to 96 steps with 8 noises | patch 1024², 2 MB |
| Arc | 5 200 + 2 600 strands of 520 points in the still; 600 strands of 64 points as camera-facing strips are enough for a laptop: 77 000 triangles, additive, one pass | 1.2 MB |
| Quarry crowd | cube map 6 x 512², made on the CPU in the background (72 past moments a texel), one read and the two-stream formula a pixel | 1.6 MB |
| Cells near | four forms by radius on screen (`ladder.ts`): triangles over 14 px, a ball with normals from 1.2 to 24, a point, then cover only. Weights sum to 1. Cells hide each other, so at most 9 300 meshes of 14 px; under 6 million triangles in the worst view, one shell shape shared by all copies | 5 shapes x 5 levels: 28 MB |
| Rules | a region of 60 pc: 5 900 host stars; one outbreak took 11 s on one busy core here (every pair is asked; a grid of cells would cut it), so a background worker, kept as one record of 13 numbers a star | 1 MB |

Settings: reference (this code), default (table above), cheap (mat map at 512², 200 strands, no cell meshes under 40 px). The default and cheap versions are designed and counted, not built.

## 6. What the engine must build

| Piece | Exists | Missing | Depends on |
|---|---|---|---|
| Infection record on a star | `index.ts` `region()` | call from the star catalogue; fields L, M, planets with air | universe catalogue, body records |
| Dimmed light | one number | the star's light list entry must read it, with delay | light list |
| Mat map and its cut | reference `mat.h` | WGSL bake, two reads in the star surface pass | stars-look-3 surface |
| Near layer | `near.h` | as a primitive in the one march | octree |
| Arc strips | `arc.py` | strip pass in the 26 µm band; shadow in others | band switch, threads pass |
| Line beside Planck | spectra as numbers | a light record with a line, a width and a direction | bands |
| Crowd on a quarry | `quarry.cpp` | a layer in planet-air's haze with black absorption and 370 K heat | planet-air-2 |
| Climate under changing light | `climate/dimmed.patch` | adopt in planet-climate; sea-ice thickness | planet-climate |
| Cells and hunter | `shell.py`, `hunter.py` | mesh at load, ladder, glossy black material | rock-look material record |
| Kinship | `kinship()`, `dress()` | life-core to take hand and pigment from the world's record | life-core |

Order: record, dimmed light, mat map, climate, arc, crowd, near layer, cells, hunter, seeding.

## 7. What can be remixed

`records/`: shells, hunters, blooms, each with ranges, parts and a version. Shown: `cell-kin` (the designed cell, eight relatives, one blend, two with lent parts) and `bloom-kin` (the designed bloom, eight relatives, one blend). *Lent parts:* a shell's body, stair, creases and face; a hunter's arms and flesh. *Limits:* blends of shells hold everywhere tried; a hunter with more than nine thin arms breaks up on a coarse grid. *Still one-offs:* the scenes, the coming-apart core, the path of the arc (its numbers are arguments, not yet a record).

## 8. Sources

All SEARCH unless marked. What we took is after the dash.

1. Tomita and others 2002, and Henrard's shell model: optical constants of carbon onions ([paper](https://web.tohoku.ac.jp/sspp/tomita/doc/paper/tomita02PRB.pdf)) - graphite's constants shell by shell; no simple black.
2. Nair and others 2008: graphene takes 2.3 % a layer ([abstract](https://ui.adsabs.harvard.edu/abs/2008Sci...320.1308N/abstract)) - a leaf of 25 nm lets part of the light through.
3. Yang and others 2008: reflectance .045 % of tube forests ([note](https://www.nature.com/articles/nnano.2008.29)) - carbon can be far blacker than graphite.
4. Mizuno and others 2009: emissivity over .97 from a 2 µm forest ([paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC2669394)) - black in heat too.
5. Growth spirals on graphite, step 6.7 Å ([museum page](https://pages.mtu.edu/~jaszczak/namibia-2.html)); screw flaws in graphite ([2022](https://arxiv.org/abs/2206.09105)) - the stair.
6. Heat of particles smaller than the wave ([2005](https://arxiv.org/pdf/physics/0503025)) - a 10 µm cell at 370 K is just large enough for the plain law near its peak; at 26 µm and beyond it sheds less than we count. Error noted, not modelled.
7. Lozneanu and Sanduloviciu 2004, 2008: cell-like charge balls ([2008](https://arxiv.org/pdf/0708.4067)) - the owner's premise has a laboratory cousin. We could not confirm division from the extract.
8. Tsytovich and others 2007: dust helices in simulated plasma that divide ([report](https://phys.org/news105869123.html)) - division by splitting; simulated only.
9. Nitrogen's half-filling pressure in one nitrogenase, 30 to 58 kPa ([1993](https://pmc.ncbi.nlm.nih.gov/articles/PMC1132180)) - why nitrogen could be a poison at a dose.
10. Martin 2003: plankton patchiness by stirring ([record](https://eprints.soton.ac.uk/2190/)); stirring and reaction make thin threads ([newsletter](https://iprc.soest.hawaii.edu/newsletters/newsletter_sections/iprc_climate_vol3_2/marine_ecosystem_mixing.pdf)) - the mat's rule.
11. Baltic blooms from orbit ([NASA](https://science.nasa.gov/earth/earth-observatory/beguiling-bloom-in-the-baltic-sea-147135), [ESA](https://www.esa.int/Applications/Observing_the_Earth/Copernicus/Sentinel-2/Sentinel-2_catches_eye_of_algal_storm)) - eddies tens of km wide, threads along fronts.
12. Voigt and Marotzke 2010 and later: snowball threshold at 89 to 96 % of sunlight ([2010](https://link.springer.com/article/10.1007/s00382-009-0633-5), [2012](https://cp.copernicus.org/articles/8/2079/2012/cp-8-2079-2012.pdf)) - check on the frozen world.
13. Truscott and Brindley's plankton model, by lecture slide ([slide](https://ifisc.uib-csic.es/~emilio/papers/ReactingGEOMIX2001/Blooms/tsld015.htm)); cycles in Rosenzweig-MacArthur systems ([2021](https://arxiv.org/pdf/2101.12107)) - blooms that go off and hunters that hold prey low.
14. Source-surface field model, open lines from polar holes ([Riley 2006](https://research.ssl.berkeley.edu/cism/papers/RileyAPJ06.pdf)) - where streams leave.
15. Carroll-Nellenback and others 2019: settlement fronts and stars that cannot be settled ([abstract](https://arxiv.org/abs/1902.04450)) - spread with unfit stars. We leave stellar motion out: 12 000 years is short.
16. Lin and Loeb 2015: seeded life clusters ([abstract](https://ui.adsabs.harvard.edu/abs/2015ApJ...810L...3L/abstract)) - seeded worlds lie in groups.
17. Venus' upper haze, 70 to 90 km, two grain sizes ([SPICAV](https://hal-insu.archives-ouvertes.fr/insu-01321374)) - the haze's height scale.
18. Venus' dark matter in the ultraviolet ([2018](https://arxiv.org/pdf/1801.03820)) - a dark absorber near the cloud top shows as wind streaks.
19. Comet dust trails at 24 µm ([Reach and others 2007](https://arxiv.org/pdf/0704.2253)) - a stream seen in one infrared band as a thin line along an orbit.
20. Dips of KIC 8462852 redden, so they are fine dust ([2018](https://arxiv.org/abs/1806.08842)) - the opposite of our grey dimming, and how a watcher would tell them apart.
21. Drawing black on black ([guide](https://digital-photography-school.com/how-to-shoot-black-objects-on-black-backgrounds)) - light from behind and beside; do not lift the black.
22. Swallowing by a zipping cup ([2010](https://www.arxiv.org/pdf/1011.0370)) - the hunter's lip.
23. Granular media drawn at several scales ([Meng 2015](https://cs.dartmouth.edu/~wjarosz/publications/meng15granular.html), [Müller 2016](https://cs.dartmouth.edu/~wjarosz/publications/muller16efficient.html)) - the ladder: shape, then ball, then volume; 2.5 to 12 times faster there.
24. Curl noise ([Bridson 2007](https://www.dneg.com/wp-content/uploads/2022/11/2007.pdf)) - flows that neither gather nor thin.
25. Halos and see-through lines in dense line sets ([Everts](https://www.cg.tuwien.ac.at/courses/CA/material/papers/DepthHalos.pdf)) - what would help the arc read in depth; not done.
26. Clouds in games ([Nubis 2017](https://advances.realtimerendering.com/s2017/Nubis%20-%20Authoring%20Realtime%20Volumetric%20Cloudscapes%20with%20the%20Decima%20Engine%20-%20Final%20.pdf), [2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-NubisEvolved-NoVideos.pdf)) - 2 ms by skipping hidden pixels; the near layer's plan.
27. Film volume rendering ([course 2017](https://graphics.pixar.com/library/ProductionVolumeRendering/paper.pdf)) - tracking in the hunter's flesh.
28. Light lost by rough surfaces ([Heitz 2018](https://jcgt.org/published/0007/04/01/paper.pdf)) - fault 7 in section 4.

We opened no photographs: every picture host refused. The looks were judged against descriptions and memory, not beside real frames.

