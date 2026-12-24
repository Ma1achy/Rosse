# Wild worlds

Nine imagined planets, from orbit to the ground. Code: `photoreal/tools/objects/wild-worlds/`. Pictures and clips: branch `cloud/wild-worlds-images`; its README judges each one.

**Labels.** SEARCH: only a search summary was seen, not the paper. READ: read in full. COUNTED: by our own code. DERIVED: arithmetic here. PRIOR: memory. OURS: our choice. INVENTED: no measurement can exist.

## 1. In short

1. **Each world has one cause.** Its land, sky, weather and life follow from it. The reasons are stored with numbers and marked KNOWN, GUESS, DERIVED or INVENTED: `node record.ts` prints them.
2. **All of it is off by default**, under `imaginedLife` and `imaginedLand`. With life off, nothing grows (test).
3. **Other jobs' systems are reused**: air (`planet-air`), suns and eclipses (`many-suns`), rings, the inside of a giant (`giant-descent`), plants and animals (`life-core`), ground (`living-ground`). Section 6 says where I departed from this.
4. **One unbroken path goes from orbit to eye height** on `tethra`. The ground of the place turns into the ground of the globe between 4 and 12 km, so no edge shows in shape; a slight change of tint in the sea remains.
5. **Nothing has run on a graphics card.** The pictures come from our path tracer. Section 8 gives counts, not times, and they are too high for a laptop today.

## 2. The worlds

| World | Cause | What follows | Invented |
|---|---|---|---|
| `limn` | one face always turned to a small red star | endless sunset; leaves hung broadside to a sun 5 degrees up, 11 times the light of a level leaf; near black pigment; ice at its back; steady wind from the ice | nothing beyond the life itself |
| `tethra` | a warm sea moon that keeps one face to a ringed giant | the giant never moves and is 20 degrees wide; each noon it hides the star for 2.3 hours; the rings, lit from behind, shed 31 lux, so the eclipse is a dusk | life that wakes for the eclipse |
| `aloft` | a giant as near its star as Earth is, so its clouds are water and one layer is a spring day | no ground; no gas lifts in hydrogen, so bags keep helium out and warm themselves in the sun; nothing under 1.1 m radius can float; rafts carry gardens where rain runs off the bags | rafts, and seeds born afloat |
| `dyad` | two unlike suns | two shadows, each filled by the other star; gold leaves for the white star above, near black ones for the red star below | one plant with both |
| `halyard` | eight bars of air at 95 C, and steady wind | water stays liquid (it boils at 170 C); air 9 kg/m3; a 4.5 m/s breeze pushes like 12 m/s here; a leaf flies at 4.5 times its weight on a line at 56 degrees, above the fog | the kites |
| `mere` | so cold that methane rains | water ice as rock; 21 W/m2 through orange haze; low, wide, waxy plates that catch what falls from the air | the life; its chemistry is a published guess |
| `salina` | hot brine that dries in the sun | each pool builds its own dam; bare white above 73 C, then yellow, orange, rust and brown mats as the water cools | nothing beyond the life itself |
| `ebb` | a great moon close by | 3.4 m of tide at sea, about 13 m on the shelf, every 14 hours; trees on stilts | cups that shut to a spindle before the flood |
| `nox` | a planet thrown out of its system | 0.45 W/m2 of its own heat under 86 bar of hydrogen; no stars, for the air is 17 depths thick; all light is living light, fed by springs | the light budget |

**Dropped:** a world of giant fungi, because `alien-lands` has one.

## 3. Research

The network refused most paper sites, so these are SEARCH unless marked. Numbers were checked against our own laws where possible.

| Source | Used for |
|---|---|
| [Hu and Yang 2014](https://www.pnas.org/doi/10.1073/pnas.1315215111) | sea heat on locked planets |
| [Continents on Proxima b, 2005.14185](https://arxiv.org/abs/2005.14185) | how land moves the open sea |
| [Sea-ice drift, 1912.11377](https://arxiv.org/abs/1912.11377) | ice that flows to the lit side |
| [Climate regimes of locked planets, 2608.25451](https://arxiv.org/abs/2608.25451) | which states exist |
| [Showman and Polvani 2011, 1103.3101](https://arxiv.org/abs/1103.3101) | winds of locked planets |
| [Heller and Barnes 2013, 1209.5323](https://arxiv.org/abs/1209.5323); [Heller 2012, 1209.0050](https://arxiv.org/abs/1209.0050) | light, eclipses and heat of exomoons |
| [Sagan and Salpeter 1976](https://ntrs.nasa.gov/citations/19760019038) | floaters, sinkers and hunters in giants |
| [Yates and others 2016, 1611.09074](https://arxiv.org/abs/1611.09074); [Lingam and Loeb, 1905.11410](https://arxiv.org/abs/1905.11410) | life in cool clouds |
| [Sudarsky and others 2000, astro-ph/9910504](https://arxiv.org/abs/astro-ph/9910504) | water clouds on warm giants |
| [Kiang and others 2007, I](https://arxiv.org/abs/astro-ph/0701382), [II](https://arxiv.org/abs/astro-ph/0701391); [Lehmer and others 2021, 2107.04120](https://arxiv.org/abs/2107.04120) | pigments under other stars |
| [O'Malley-James and others, 1110.3728](https://arxiv.org/abs/1110.3728) | plants under two suns |
| [Stevenson 1999](https://www.nature.com/articles/21811); [Abbot and Switzer 2011, 1102.1108](https://arxiv.org/abs/1102.1108) | warm planets without a star |
| [Stevenson, Lunine and Clancy 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4644080) | membranes in methane |
| [Lora and others 2018, 1712.04069](https://arxiv.org/abs/1712.04069) | hazy cold air |
| [Dallol](https://pmc.ncbi.nlm.nih.gov/articles/PMC6837875); [Atacama halite](https://pmc.ncbi.nlm.nih.gov/articles/PMC4594028) | life and its limits in salt |
| [Goldenfeld, Chan and Veysey 2006, nlin/0601028](https://arxiv.org/abs/nlin/0601028); [Chan and Goldenfeld, 0706.3230](https://arxiv.org/abs/0706.3230) | why terraces build their own dams |
| Nugent, Shaw and Vollmer 2015 | colour of hot springs |
| [Leaves that fold](https://pmc.ncbi.nlm.nih.gov/articles/PMC7379275), [and how](https://pmc.ncbi.nlm.nih.gov/articles/PMC3337191); [plants that bend to a flow, 1905.08055](https://arxiv.org/abs/1905.08055); Martone and others 2012 | the trees of `ebb` |
| [Lingam and Loeb 2017, 1707.04594](https://arxiv.org/abs/1707.04594); [2025, 2507.03850](https://arxiv.org/abs/2507.03850) | tides and life |
| [Living light](https://pmc.ncbi.nlm.nih.gov/articles/PMC12102453) | colour and cost of light |
| [Spiders that fly on threads](https://pmc.ncbi.nlm.nih.gov/articles/PMC6065530); NASA Glenn's kite pages | the kite law |
| Takai and others 2008 | growth at 122 C |
| [Leaf angle under a low sun](https://pmc.ncbi.nlm.nih.gov/articles/PMC4817431) | hanging leaves of `limn` |
| UNESCO and NASA pages on Ha Long Bay | towers of limestone |
| Guides to landscape pictures (three) | something near, something far, a line that leads |

No photograph was opened for checking shape or colour; the network gave none. That is a gap.

## 4. How it is made

- **Air.** Sixteen wavelengths, every order of scattering, solved once for each world by `planet-air`; 0.14 to 0.21 MB each. Above 12 km each pixel walks the air itself.
- **Ground.** A height function asked at the size of a pixel, in a fan of triangles, with colour detail by size on screen. Towers and buttes are true solids. Pools are cells of a slope, each with its own level, and dams between.
- **Kites, bags, rafts.** Shape by law: lift, line angle, smallest bag. Blades and leaves are `life-core` organs.
- **Globe.** The same seed as a sphere, with weather wound up by storms and read as cloud cover.
- **Close pictures.** A first draft lists who grows there; the camera then goes to one of them and nothing else may stand between. This one rule mended most weak close views.
- **Descent.** One path in five stages. Each stage makes the ground fine enough for its nearest moment, so things grow in from about three pixels.

## 5. Rounds

| Round | Judged | Changed |
|---|---|---|
| 1 | rough sheet: empty, neon, spiky, one looked like Earth | life added; cliffs made true solids; light budget for `nox` |
| 2 | `limn` leaves a wall; giant missing; `mere` lurid; kites like flags | hanging leaves; ringed giant and its eclipse; film dyes overlap; kite law |
| 3 | `salina` read as badland from above; clouds from orbit like cut paper; close views showed nothing | low camera, uneven flutes; weather rescaled; cameras that find a subject |
| 4 | leaf tips cut square; bags like cabbages; no depth in `aloft`; tide did not match its moon | tips fixed; thin taut bags; haze; the moon moved out |
| 5 | `nox` shore black; the place stood out as a disc from above; moon without cloud | camera at the water; ground joined to globe; eye below the horizon of the place now counts as high |

## 6. What works, and what does not

**Works:** being judged; the final pictures are still drawing.

**Does not, or is weak:**

- Being judged; see the pictures branch.

**Departures from the brief:** clouds from orbit and the fog of `halyard` are the tracer's own decks, not `planet-clouds-4`; `rivers-lakes` and `sky-light` were not joined; tools for giants and rings were run from their own branches and are not copied here; `earth-cousins` and `alien-beasts` were not on the server; no visible, near-infrared and thermal sheets were made; most sources are search summaries.

**Fault in `life-core`, not mended there:** the ruffle of a flat blade does not narrow with the blade, so a strongly ruffled leaf ends in a square cut. `plan()` in `grow.ts` limits the ruffle. The mend belongs in `organ()`.

## 7. Tests

`node --test tests/*.test.ts`: 11 tests. Laws against Sun, Earth and Moon; nine causes, none shared; life off by default and possible where asked; no plant with life off; ground repeatable, finite and steady between scales; pools below their dams; folding keeps lengths; kites fly in thick air and not in thin; bags float at the stated size; the drawn flood is the one the moon raises; globes finite, with gaps in the cloud; the way down never climbs or jumps. `life-core` 13, `alien-lands` 22 and `living-ground` tests pass. The tracer still gives the same bytes on three old views.

## 8. Cost

Counts at 3024 x 1890 (COUNTED). Triangles are those sent if every seen copy is drawn at the level it was given, with no culling of what is hidden and no clusters.

| View | Copies | Triangles, million | A pixel | Shapes | Shapes, MB | Lamps | Air reads | Cloud steps |
|---|---|---|---|---|---|---|---|---|
| limn-wide | 80 000 | 345 | 60 | 124 | 94 | 0 | 2 | 0 |
| tethra-wide | 19 400 | 88 | 15 | 51 | 80 | 0 | 2 | 0 |
| tethra-eye | 21 100 | 97 | 17 | 57 | 92 | 0 | 2 | 0 |
| aloft-wide | 5 500 | 24 | 4 | 78 | 7 | 0 | 1 | 0 (backdrop, 34 MB) |
| dyad-wide | 24 100 | 94 | 16 | 121 | 117 | 0 | 2, two suns | 0 |
| halyard-wide | 9 300 | 24 | 4 | 4 467 | 110 | 0 | 2 | 24 |
| mere-eye | 5 600 | 5 | 1 | 701 | 58 | 0 | 2 | 0 |
| salina-eye | 9 500 | 42 | 7 | 86 | 101 | 0 | 2 | 0 |
| ebb-wide | 46 300 | 123 | 22 | 77 | 57 | 0 | 2 | 0 |
| nox-eye | 2 800 | 12 | 2 | 57 | 42 | 596 | 2 | 0 |
| tethra-orbit | 1 | 4 | 1 | 1 | 55 | 0 | 32 | 26 |

A laptop chip should be sent 2 to 4 million triangles (PRIOR). So plants need cluster levels that go below one triangle a leaf: a far tree here keeps thousands. `halyard` makes one mesh for each line; a line should be one ribbon drawn from three numbers. The 32 air reads from orbit fall to 2 with a table made for the eye's height.

## 9. What the engine must build

In order of picture gained for work.

| # | Piece | Exists | Missing | Inputs | Memory | Cost | Distances | Depends on | Cheapest / better |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Cause and reasons in the planet record | `record.ts`, `laws.ts`, tests | fields in the engine's body record | seed, star, orbit, air | 1 to 2 KB a planet | none a frame | all | body record | the nine by name / worlds drawn from laws and seed |
| 2 | Air of any gas with several suns and eclipses | `planet-air`, `many-suns`, `wild.rs` | tables on the card, remade when a sun moves | gas, haze, suns, covers | 0.2 MB a world, 2 MB for the view | 2 reads a pixel | orbit to ground | 1 | one sun, fixed table / all suns, moving |
| 3 | Plants whose detail falls to a few triangles | three levels in `life-core` | clusters, and far crowns as cards made from the plant | genome, size on screen | 60 to 120 MB, to be cut to 40 | 2 to 4 M triangles | 0.3 m to 5 km | shared plant store | cards beyond 100 m / clusters throughout |
| 4 | Ground of a place that is also the ground of the globe | `join()` in `descent.ts` | one function asked at every size, in tiles on the card | seed, world | 30 MB of tiles | 1 to 2 reads a pixel | 20 000 km to 0.1 m | shared terrain | blend as here / one function |
| 5 | Things that hang in the sky: giant, rings, moons | `disc` pictures | phase and shade as the moon moves | giant, orbit, time | 10 MB a picture | 1 read | sky | 2, rings, giants | two pictures / drawn live |
| 6 | Pools at many levels | `stairs.ts` | mirror and depth for each level | hill, spring, seed | 4 MB | 1 mirror ray where wet | 0.2 m to 1 km | 4, water | sky in the pool only / short rays |
| 7 | Living light as many lamps | 596 lamps | choice of a few lamps a pixel, held in time | where life glows | under 1 MB | 1 to 2 lamp rays | 0 to 400 m | 3 | glow without light / lamps sampled |
| 8 | Tethered and folding life | `kite`, `folded` | motion on the card from wind and tide | wind, tide, time | none | corner work only | 5 m to 9 km | 3 | sway / fold and flight |
| 9 | Clouds as a place to live | backdrop with depth | a live cloud volume with bags inside it | giant's weather | 34 MB a view now | 60 to 100 steps at quarter size | 50 m to 400 km | giants, clouds | backdrop / volume |

**Order:** 1 and 2 give the light of every world. 3 and 4 make them affordable. 5 and 6 carry the two best pictures. 7 to 9 follow.
