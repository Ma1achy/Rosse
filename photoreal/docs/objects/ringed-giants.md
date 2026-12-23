# Ringed giants

23 Dec 2026. Joins `planet-giants.md` (planets) with rings. Code: `photoreal/tools/objects/ringed-giants/`. Pictures: branch `cloud/ringed-giants-images`.

**Labels.** READ, ABSTRACT, SECONDHAND, DERIVED, PRIOR as in the shared rules; OURS is a choice of our own. **Paper, agency and image sites were refused by this session's network, so nothing was READ in full and no photograph could be opened beside our pictures.** SECONDHAND means a web-search summary of the named source. LOOK.md asks for 15 rendering sources read in full: not met. Comparison with real pictures is from captions and memory (PRIOR), and that is the weakest part of this work.

**Who owns what.** `cloud/rings-small-bodies` had pushed nothing when this began, nor when it ended. The ring model here (`ringmodel.py`, `slab.py`) is built to be taken over by that job: a ring system is only sheets of arrays. The planets are `planet-giants`' own: its flow, its paint and its solved air columns are called, not copied. Three small edits to its maps are in `saturnmap.py`, in a form that can move into `giants.paint`.

**Later work: `rings-ice.md`** corrects the exposure and tint of the rings, replaces the boulders of sections 3.8 and 8.7-8.8 with touching pieces of ice whose light matches the sheet within 3 %, and adds edge waves, propellers, spokes, straw, a bending wave and tall clumps.

## 1. Rules used

| Rule | Value | Basis |
|---|---|---|
| C ring | 74,491-91,975 km, depth 0.05-0.35 | SECONDHAND, PDS ring table |
| B ring | 91,975-117,500 km; inner part (to 99,000) 1.1-1.5; the third part nearly opaque | SECONDHAND, PDS table; Nicholson 2019 (arXiv 1907.06980) for the third |
| Cassini Division | 117,500-122,050 km, depth 0-0.2 | SECONDHAND, PDS |
| A ring | 122,050-136,770 km; Keeler gap 136,487-136,522 | SECONDHAND, PDS and Cassini tables |
| Encke gap, plateaus, names and places of narrow gaps, resonance places | in `ringmodel.py` | PRIOR |
| D ring | 1e-5 to 1e-3 | SECONDHAND, PDS |
| F ring core | peak depth 0.43 on average in 2005-2008 | SECONDHAND, Albers 2012. Ours is 0.24 |
| Particles | a few cm to 10 m, falling as a power law; sheet tens of metres thick or less | SECONDHAND, Cassini reviews |
| Particle light | strongly backward; B brightest, C darkest; 7 % carbon-like matter in 93 % ice fits the spectrum | SECONDHAND, Ciarniello; Spilker, EPSC 2011 |
| Dense rings at high phase | darker than the classical layer, because they are so thin | SECONDHAND, Porco 2008 |
| Opposition surge | sharp, near zero phase | SECONDHAND, French 2007 |
| Uranus: outer ring | 51,149 km, 20-96 km wide, eccentricity 0.0079, depth 0.5-2.5 with most at the narrow end | SECONDHAND, NASA and PDS |
| Uranus: alpha, beta | 44,718 and 45,661 km, 8.5 and 9.5 km, depths 0.4 and 0.3 | SECONDHAND, PDS |
| Neptune: Adams ring | 62,933 km, 15 km, 0.003; arcs near 0.1 | SECONDHAND, NASA and PDS |
| Neptune: arcs today | Fraternite and Egalite steady, Liberte and Courage nearly gone | SECONDHAND, arXiv 2110.12669. We draw the 1989 state |
| Rings to 0.6 au, 37 of them, gap at 0.4 au | reading of the J1407 eclipse; about 200 times Saturn's | SECONDHAND, Kenworthy & Mamajek 2015 |
| Rings of rock inside the ice line | allowed; a rock ring sits closer in | SECONDHAND, Schlichting & Chang 2011 |
| A ring round Earth 466 million years ago | proposed from 21 crater places | SECONDHAND, Tomkins 2024 |
| Young rings from a torn moon | proposed for Saturn | SECONDHAND, Wisdom 2022; Teodoro 2023 (arXiv 2309.15156); arXiv 2603.14088 |

## 2. How rings are drawn

| Source (all SECONDHAND unless said) | Method | Good | Wrong or costly | Taken |
|---|---|---|---|---|
| Spencer, SwRI, ring rendering page | one-dimensional mask turned round the axis; shadow painted black | simple | one Sun angle | radius table only |
| Whigham 2011, planetary rings | one strip, colour ramp, noise by adaptive density | cheap; names the far-field shimmer | no light transport | averages over the pixel, done exactly |
| Porco et al. 2008; Salo & Karjalainen 2003 | rays traced through simulated particles | the truth for dense rings | hours | sign and size of the thinning effect |
| Tiscareno 2010 (arXiv 0911.3161) | wakes as a few numbers | closed form | not opened | leaning streaks, azimuth change |
| French et al. (arXiv 1007.0349) | Hubble brightness against tilt and phase | - | - | surge |
| Cassini natural-colour releases | red, green and blue filters | true colour | exposure differs by picture | cream and gold, greyer A ring |
| Cassini backlit mosaics PIA08329, PIA17172 | many frames, exposure and colour adjusted | shows E and G rings | not one honest exposure | the view; ours says its exposure |
| Cassini equinox pictures (Daphnis waves, PIA11571) | - | relief of the sheet | - | not drawn yet |
| Elite Dangerous, forum and talks | sprites far, rocks near | real time | users report pops | what to avoid |
| Rumpelnik 2020, TU Wien | smooth level change for terrain | - | about ground | fade by size on screen |
| Tessendorf 2002, deep particles | very many particles with self-shadow | - | offline | fog for the unseen share |
| Schafhitzel; Elek | planet air in real time | - | no rings | - |
| Baum & Code 1953 | light bent at a planet's edge | closed form | PRIOR | soft edge of the planet's shadow |

**What drawn rings get wrong:** even stripes; the same look on both sides; black, hard shadow; no change with phase; planet not visible through them; the ring's shadow missing or sharp; colour ramp shimmer far off; rocks that pop in.

## 3. How it works

1. **Sheets.** Depth, particle brightness at eight wavelengths and dust share against radius, 1.2 km apart for Saturn. Measured edges, seeded fine structure, trains of waves that tighten outward from their resonances.
2. **Light in a sheet.** First-order light uses the exact slab factor with a power-law phase curve (exponent 3.09, PRIOR, Dones 1993) and a surge for boulders, and a strongly forward curve for dust. Later orders come from `slab.py`, which solves the scattering integral for each depth and albedo; they are cut to 0.7 (OURS) because real rings are only a few boulders thick.
3. **Averages, not samples.** For each view these are stored as running sums along the radius, for 14 eye heights. Any span is then averaged exactly with two reads. This is why thin gaps neither shimmer nor vanish. Uranus's rings are far under a pixel and still keep their true light.
4. **Planet's shadow on the rings.** Bending in the edge air spreads the light (Baum & Code), haze takes some (OURS), and the star's disc blurs it. No step anywhere.
5. **Rings' shadow on the globe.** Same table along the star's direction, averaged over the pixel and the star's disc. Bands curve because the globe is a true ellipsoid.
6. **Ringshine and planetshine.** Ring light on the globe, and globe light on both ring faces, are summed over small grids and read smoothly.
7. **Globe.** `globe.py` bakes the weather once to a map and stores the light of each air column by phase, so any camera can use it. The day's edge keeps the solver's own twilight curve.
8. **Near the plane.** `boulders.py`: eight sizes from 4 m to 1.6 cm, each with a seeded grid. A boulder is drawn once it is about a pixel wide; until then its share stays in the fog.
9. **Sky.** Stars by true counts, colours and light. **In the pictures the sky is exposed 40 times longer than the planet**, and this is the one departure from a single exposure: at an honest exposure only a few stars show beside a sunlit planet.

**Exact or not.** Exact for the model: ellipsoid, ring-plane crossing, radial averages of transmission, slab equation (to quadrature), star-disc size in shadows. Approximate: particle phase curves, the 0.7 for thin layers, leaning-wake azimuth change, slope light on clouds, the drawn hexagon, boulders without collisions, light between boulders as a slab average.

## 4. What we must build

Paths under `photoreal/src/`. No second tree, no new renderer: a ring is one closed-form crossing between march segments.

| Piece | Exists | Missing | Inputs, seed | Memory | Cost | Needed at | Depends on | Cheapest / better |
|---|---|---|---|---|---|---|---|---|
| Ring record to radius table | `ringmodel.py` | record from `planet-kinds`; port to the CPU worker | record, seed | 8192 radii x 12 half floats = 200 kB | once a planet | all | record | 1024 radii / 65,536 |
| View table: running sums or mip chain | `scene.RingTab` | mip-chain form, because running sums need 32-bit floats | table, star height | 8192 x 14 heights x 2 faces x 8 half floats = 3.7 MB, plus a third for mips | rebuilt when the star's height moves 0.1 degree | all | table | 6 heights, one face / 14, both |
| Later orders of light | `slab.py` | nothing | star height | 15 x 8 x 14 values | with the above | all | - | one fitted curve / solved |
| Ring crossing in the march | march in `photometric/volume/` | one ray-plane test and a sorted insert | view table | - | 4 reads, about 120 operations a pixel | ring pixels | view table | same |
| Planet's shadow on ring | `scene.planet_shadow` | one blurred edge table | scale height, star size | 2048 values | 1 read, 40 operations (reference uses 5 slices) | ring pixels | - | smooth step / table |
| Rings' shadow on globe | `scene._render` | same read along the star's direction | view table | - | 1 read, 30 operations | lit globe pixels | view table | same |
| Ringshine, planetshine | `ringshine`, `planetshine` | spread the sums over frames | view table, mean colours | 49 x 96 and 2 x 28 x 72 texels x 8 B = 70 kB | 23 M and 4.6 M terms at full size; a sixteenth is enough at 24 x 48 from 10 x 30 patches | over 50 px | - | 24 x 48 / full |
| Moon shadows | `scene.moon_shadow` | light list | moons | - | 20 operations a moon | rings, globe | - | same |
| Arcs, ellipse, F strands, young clumps | `modulate`, `clumps` | bake clumps to a (radius, longitude) page | seed, time | young ring page 2048 x 1024 x 2 B = 4 MB | live: up to 9 + 27 + 26 noise or blob terms a pixel; baked: 1 read | within some 20 radii | - | page / live |
| Fog and boulders | `boulders.py` | GPU cell walk with a step cap; hand-over to the sheet | place, seed | none | reference up to a few thousand cell tests at grazing angles. Budget: 64 tests and 1 shadow walk of 16 | under 25 km | view table | 3 largest sizes, no shadow walk / all |
| Relief of the sheet (edge waves) | - | height at gap edges and its shadow | moons | - | 1 read | near equinox | - | normal map / marched |
| Air columns by phase | `globe.light` | belongs to `planet-giants` | columns | 15 x 4 x 5 x 64 x 160 x 3 half floats = 18 MB; 80 x 32 is enough at 4.6 MB | 16 reads | over 20 px | - | 6 phases / 15 |

**Three settings.** Reference: as rendered. Default: 14 heights, 8192 radii, blurred edge table, 64 cell tests. Cheap: 6 heights, 2048 radii, no wake azimuth, boulders of the three largest sizes, no planetshine.

**Full screen, default:** 5.7 M pixels x (ring 160 + globe 400 + shadow 60 operations) is about 3.5 G operations. This is a count, not a timing; nothing here has run on a GPU.

**Build order:** 1. radius table, view table, crossing, both shadows. 2. Dark face, dust, narrow rings. 3. Ringshine and planetshine. 4. Fog, boulders and the hand-over. 5. Clump pages. 6. Relief at gap edges, spokes, propellers.

## 5. Features to show

| Feature | Shown |
|---|---|
| B, C, A, Cassini Division, Encke and Keeler gaps, thin F | yes |
| Waves in the A ring | yes, faint; best in `rings-close` |
| Lit, unlit, near edge-on; brightness by angle and phase | yes; the B ring turns from brightest to darkest across the sheet |
| Planet seen through the rings | yes |
| Soft shadow of the planet on the rings | yes; about 300 km wide, a few pixels in the whole-planet views, as it should be |
| Rings' shadow bands, ringshine on the night side | yes |
| Flattened globe, gold haze, faint bands, hexagon, dark eye | yes; the hexagon is drawn, not solved |
| Uranus-like: pale, bright cap, tilted, thin dark rings | yes; at whole-planet scale only the outer ring is easy to see, which is true to size |
| Neptune-like: dark spot, white clouds with shadows, arcs | yes |
| Small moons and their shadows | yes; `saturn-moon`, `saturn-edge`, `neptune` |
| Giant with far wider rings; rocky world at dusk; young clumpy ring | yes, **theoretical** |
| Flight down to boulders | yes, one path |
| Spokes, propellers, edge waves with shadows, kinked Encke ringlets | no |

## 6. Rounds and faults

0. Plain globe: rings right at once, stars invisible, young ring looked like motion blur; boulders were perfect balls.
1. Real globes: Saturn overexposed and too white; hexagon a flat patch; unlit B ring too orange; Uranus's rings did not cross the disc; Neptune's arcs were hidden behind the planet.
2. Exposure, gold and hexagon fixed. Later scattering made less colourful. Boulders became lopsided heaps. Rings of the wide system carried in to the planet. Clumps became round blobs, because lattice noise showed as small blocks.
3. **Got worse:** cloud relief plus cloud shadows made Neptune look like plaster, and put dark specks on Uranus. Relief removed there, shadows halved and faded near the day's edge, Uranus's turned off.
4. Neptune paler. Backlit Saturn moved fully into shadow (the star had been just past the limb). Craters added to moons.

5. The dive flickered: brightness jumped by up to 7.6 of 255 levels between frames. The path swung the whole distance flown round with the heading, moving the ring sideways by kilometres a frame. Now each frame adds only its own step, and a test guards it. The large flight stills were made before this fix: same place and height, slightly different boulders from the clip.

**Three clearest differences from real pictures now (from memory):** Saturn's globe has slightly stronger, smoother bands than natural-colour views; the lit A ring is too even; Neptune's clouds are too many and too evenly spread.

## 7. Cost of each pass

- **Weather maps.** Tracing was the biggest cost. Parcels are now traced on a grid half as fine and the noise made at full detail: 15 s became 3 s at 384 rows on four cores (measured, CPU). The change is 11 % of the map's own spread at that coarse size (`tests/compare_bake.py`); it was not measured at 2048 rows.
- **One map serves every camera.** Earlier each picture traced its own pixels.
- **Boulders.** Drawn from one pixel wide instead of a third of one. Later a thinner search slab (gain not measured alone), then crowding read only for seats the ray can meet, and planet light kept between frames. With those last two, one 600 x 338 frame (4 rays a pixel) went from 9.7 s to 6.4 s high up and from 17 s to 9.8 s among the boulders (measured, CPU, one run each).
- **Picture time** on four shared CPU cores at 2400 x 1500, nine rays a pixel: 20 to 60 s. This says nothing about a GPU.
- **Not done:** the side-by-side of full and cheap settings with contrast raised 30 times, still and moving, that LOOK.md asks for.

## 8. Weakest points

1. No real photograph could be opened. Colours and contrast rest on published numbers seen second-hand and on memory.
2. Particle light is a fitted law. The 0.7 for later orders and the dust curve are ours.
3. Plateau and gap places in the C ring and Cassini Division are from memory and may be off by a hundred kilometres or more.
4. Sky exposed 40 times longer than the planet.
5. `gain` and `sat` in `views.py` are small colour corrections made by eye on top of the solved columns, towards measured albedos.
6. The dusk ground is a stand-in for `planet-land`.
7. The boulder field ignores collisions, so some boulders overlap.
8. **Boulders and fog are brighter than the sheet they replace**, by 14 % at 100 m, 16 % at 400 m, 6 % at 1.5 km, 0 % at 6 km and 24 % at 30 km (`tests/compare_handover.py`, one place, one straight-down view). The blend is spread from 90 to 25 km, so this shows as a slow drift and not a jump. Part of it is that the patch uses one depth while the real sheet has waves 10-30 km long. Next: read the depth at each radius inside the patch, and solve the crowding so that its mean light is kept, not only its mean depth.

9. The linear float pictures (about 43 MB each) were not pushed; the commands in the README make them again.

**Next pass should try:** edge waves and propellers with shadows at equinox; spokes; a bright patchy A ring at 1-10 km; solved hexagon; the arcs as they are today; the cheap-against-full comparison.

**Downloads to ask for:** Cassini ring depth profiles (PDS ring node), Colwell 2009, French 2007, Porco 2008, Nicholson 2018 on Uranus's rings; network access to `pds-rings.seti.org`, `arxiv.org`, `photojournal.jpl.nasa.gov`.

## 9. Sources

All through search summaries. PDS ring tables for Saturn, Uranus and Neptune; NASA ring fact sheets; Nicholson et al. (arXiv 1907.06980); Albers et al. 2012; Hedman et al. 2013 (arXiv 1210.4727); Ciarniello et al. (VIMS); Spilker, EPSC 2011-549; Porco et al. 2008 (AJ 136, 2172); French et al. (arXiv 1007.0349); Tiscareno et al. 2010 (arXiv 0911.3161); Salo & Karjalainen 2003; Cassini releases PIA07551, PIA08253, PIA08282, PIA08319, PIA08329, PIA09212, PIA11571, PIA12634, PIA17172; Neptune's arcs (arXiv 0902.0092, 1906.11728, 2110.12669); Uranus's rings (arXiv 2206.05385, 2401.04634); Kenworthy & Mamajek 2015 (arXiv 1501.05652); Schlichting & Chang 2011 (arXiv 1104.3863); Tomkins et al. 2024; Teodoro et al. 2023 (arXiv 2309.15156); arXiv 2603.14088; Spencer's ring rendering page; Whigham 2011; Rumpelnik 2020; Frontier forum threads. PRIOR: Dones 1993, Baum & Code 1953, Chandrasekhar's slab.
