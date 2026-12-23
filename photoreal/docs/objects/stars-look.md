# Making close-up stars look like stars

23 Dec 2026, second pass (`stars-look-2`). Code: `photoreal/tools/objects/stars-look/`, on top of the tested generator in `stars-close/`. Pictures and clips: branch `cloud/stars-look-2-images` (first pass: `cloud/stars-look-images`). Physics, labels and the point-star join: `stars-close.md`.

**Labels.** READ, ABSTRACT, SECONDHAND, DERIVED, PRIOR (memory), OURS as in `stars-close.md`. **Every page we tried to open was refused by this session's network** (arXiv, NASA, Cornell, film sites, Wikipedia), from the shell and from the page reader. So nothing is READ. Numbers come from search extracts (marked ABSTRACT) or memory. No reference picture could be looked at either: "beside the references" was done from memory, which is the weakest part of this job. The second pass was refused by the same sites, so this still holds.

## 0. What the second pass changed

**Threads are now curves, not noise.** The first pass gave each point of the corona the address of its field line's foot and read noise there. That bends strands correctly, but a strand then widens with the field, blurs, and cannot be filled or drained on its own. Now a loop strand, flare loop, spicule, rope thread or accretion stream is a list of points with gas on it (`threads.py`), laid on the picture as a Gaussian tube (`threads.h`). The march keeps only the smooth gas between them. It looks better and costs far less.

| Fault | Cause | Cure |
|---|---|---|
| Loops were single fat tubes | width followed the field | bundles of about 26 neighbouring field lines; each thread nearly constant in width, the bundle allowed to grow 1.2-1.9 times; both feet found by following the line, so always in opposite polarity |
| Loops had no life | brightness was noise | heating in bursts, one clock per bundle with small offsets per thread: fill from the feet, cool through the bands, drain, rain. Open lines are cool fans |
| Flare | hoops in one brightness | loops close in order of length and in patches along the ribbon; hot tops, cooled outer strands, rain at the end |
| Spicules like fur | one lattice, one lean | bushes seeded on the supergranule network, a shared lean and fan per bush, log-normal height, two life histories (rise and fall, or rise and fade); bright beyond the limb, dark in front of the disc |
| Ejection: circle of short hairs | noise on direction | dented front of thin folded layers, open at the back; empty cavity; core of nine strands wound round each other, long threads running into the legs |
| Supergiant a potato | thin edge, lumpy outline, burnt out | outline almost round, deep soft edge (scale height 0.045 radii), few huge cells with wide lanes, two uneven molecular layers at 1.12 and 1.34 radii, exposure 1.4 stops lower |
| Spots pasted on | a mask with a fringe | `spots.py` / `spots.h`: groups of buried poles, see section 4a |
| Coronal holes bright and hard-edged | open-line gas far too bright | five to ten times fainter, edge blended |

## 1. Why the old pictures did not glow, and what changed

| Cause | Fix |
|---|---|
| Surface printed at mid-grey | Linear light, disc centre printed 4.5 stops above mid-grey, through a film-like curve: centre goes white, limb and fall-off keep colour |
| No glare | True brightness convolved with the measured scatter of the eye, 10/theta^3 + 5/theta^2, plus a 1.2 % even veil from inside the lens. About a quarter of the light leaves the core |
| Edge a cut-out | Giants, winds, prominences, spicules and corona are marched volumes. The Sun's own photosphere *is* a sharp edge at this scale (scale height 0.0002 radii), so its softness is glare and spicules, not a blurred limb |
| Nothing follows the field | One field shapes it all: hair is combed along it, loops and streamers are labels carried along its lines |

**The one idea that did most of the work.** Give every point in the corona the address of the place where its field line lands. Any pattern written on the surface then becomes strands, fans, streamers and arcades that are bent, sheared and tangled exactly as the field is. Nothing is drawn as a curve. A flare is the same thing with "time since this line reconnected" as the pattern.

## 2. How others draw it

| # | Source | What makes it look good | Taken | Physically wrong, or limits |
|---|---|---|---|---|
| 1 | Spencer et al. 1995, glare for digital images (ABSTRACT) | bloom from scatter in the eye, flare from the lens; raises apparent brightness | glare from true brightness | streaks of the lens left out |
| 2 | Yoshida 2008 (ABSTRACT) | glare raises perceived brightness 20-35 %; a plain blur did nearly as well | proof that glare is worth its cost, and that the cheap version may be a few blurs | |
| 3 | CIE small-angle glare formula (ABSTRACT) | 10/theta^3 + 5/theta^2 x (1 + (age/62.5)^4), 0.1 to 30 degrees | our kernel | below 0.1 degree is an extrapolation |
| 4 | *Sunshine* effects: fxguide, American Cinematographer (ABSTRACT) | distant Sun built from many moving layers with small eruptions; matched to film stock | layers with their own clocks; film curve | layers there are art, not physics |
| 5 | Horizon cloud talks 2015-2023 (ABSTRACT) | march with base shape and fine noise; about 2 ms on a PlayStation 4 | budget reference; empty-space steps | |
| 6 | Hillaire 2016, Frostbite (ABSTRACT) | energy-conserving step: source x (1 - exp(-dtau)) | used in every absorbing march here | |
| 7 | Cabral and Leedom 1993; volume versions, Falk and Weiskopf 2008 (ABSTRACT) | average noise along stream lines | the hair and penumbra | |
| 8 | Aurora on a GPU, Lawlor (ABSTRACT) | height profile x a flux map on the ground | same split as our foot label x height | straight field lines |
| 9 | Cheung et al. 2019 flare; Chen et al. 2023, 2025 (ABSTRACT) | loops emerge from heating at feet, bands from temperature | loop laws, bands from one temperature | |
| 10 | "Coronal Veil", 2021 (ABSTRACT) | many apparent loops are folds in sheets seen edge-on | patterns at three scales on the foot, so sheets and strands both occur | |
| 11 | sunkit-image composite; multi-scale normalisation (ABSTRACT) | local contrast filter per band, then red, green, blue | band-to-colour idea only; **no local filter**, one fixed gain per band | published pictures are far more processed than ours |
| 12 | NASA band guide (ABSTRACT) | 30.4 chromosphere; 17.1 quiet loops, gold; 19.3 bronze; 21.1 active, violet | colours | false colour |
| 13 | Chiavassa et al. 2009, 2010 (ABSTRACT) | one cell of 30 mas and many of 5-15 on a 44 mas star | three cell sizes, one huge | |
| 14 | Antares, PIONIER 2017 (ABSTRACT) | cells from 45 % down to 5 % of the diameter | same range | |
| 15 | Betelgeuse plume, Kervella 2009 (ABSTRACT) | lopsided envelope with a bright plume | plumes in the marched envelope | |
| 16 | Raymer 2012; Bisikalo; spiral shocks in 3D discs (ABSTRACT) | warped lumpy disc, gas around the pair, shock along the stream | bulge, two-armed shock, outer spiral haze | our gas is placed, not computed |
| 17 | Nested rings in ejections, 2024 (ABSTRACT) | threads of a twisted rope seen by a close spacecraft | helical threads in cavity and core | |
| 18 | Tamburri et al. 2025, flare loops (ABSTRACT) | loops 48 km wide on average, 21 at least | ours are six times wider | |
| 19 | Hobby Sun shaders: Godot, Blender, a Unity write-up (ABSTRACT) | big noise plus fast fine noise; radial flares | nothing; they are what we want to avoid | corona and spots unrelated |

| 20 | synthesizAR, loop bundle example (ABSTRACT) | 500 strands in a bundle of 1 Mm radius, 50 Mm long, each with its own temperature history | same idea, 26 strands | half-circle loops |
| 21 | Klimchuk and DeForest 2020, 20 Hi-C loops (ABSTRACT) | width and brightness are not anti-correlated: loops do not flatten or widen as tubes should | constant thread width | the reason is unsettled |
| 22 | Brooks and Warren 2025 (ABSTRACT) | the longest loops do spread, and threads separate visibly | bundles grow by a chosen 1.2-1.9 times | |
| 23 | Pereira et al. 2012, Hinode (ABSTRACT) | spicules 5.5 Mm high, 304 km wide, 108 s, 13 degrees | all four | |
| 24 | Betelgeuse with AMBER, 2014 (ABSTRACT) | CO and water layer at 1.2 radii | inner layer placed near it | the outer layer is ours |
| 25 | AE Aqr and BV Cen spot maps, Watson et al. 2006, 2007 (ABSTRACT) | 18 and 25 % of a hemisphere spotted; high spot off the pole; more spots facing the companion | the companion rule in `spots.py` | |

**Usual faults of procedural stars:** orange Sun in ordinary light; cells with drawn outlines; corona as a halo picture; loops as hoops; one brightness for all bands; everything at mid-grey.

## 3. Measured looks, and ours in the same units

| Thing | Measured | Ours |
|---|---|---|
| Dark hydrogen fibrils | 120-380 km wide, 0.4-5.2 Mm long; another set 320-850 km and 3-8.5 Mm; live 2.5-11 min (ABSTRACT) | combed noise at 180 and 490 km, 3-15 Mm long, sliding along the field |
| Penumbral filaments | 165-250 km wide, some under 80 (ABSTRACT) | 260 and 680 km |
| Umbral dots | 229-272 km, 0.29 of quiet light, 8 min (ABSTRACT) | about 300 km; static |
| Granules | 1.3 Mm, 15 % rms total flux | 1.34 Mm, 15.0 % rms (tested) |
| Coronal strands | 200-800 km; 513 typical, 388 in faint regions (ABSTRACT) | 283 km full width at half depth, scatter 22 %, up to 1.25 times wider at the top |
| Flare loops | 48 km on average, 21 at least (ABSTRACT) | 283 km: six times too wide |
| Rain clumps | 500 +- 200 km (ABSTRACT) | as wide as their thread, about 2-4 Mm long |
| Flare ribbons | beads 300-470 km (ABSTRACT) | kernels about 1 Mm |
| Spicules | 5.5 Mm greatest height, 304 km, 108 s, 13 degrees (ABSTRACT) | 3.4 +- 2.1 Mm over all ages at one moment, 205 km, median 160 s, 17 degrees (tested) |
| Spotted share of a donor star | 18-25 % of a hemisphere (ABSTRACT) | asked 13 %, got 16 % of the whole star |
| Umbra share of a spot | about a fifth (PRIOR) | 0.26 (tested) |

**Rounds, second pass** (`rounds/` on the images branch). 1: threads for loops, flare, spicules and ejection; first big cells. 2: spot groups on the donor; softer lanes. 3: young star, pulsating star, fast star, gallery; several looked like the Moon or like plastic. 4: whole Sun and M dwarf; coronal holes came out bright, which was worse than before and was corrected. 5: dark holes, exposures, O-star wind five times fainter in H-alpha. 6: full size, which showed jagged dashes in the ejection's core that small sheets had hidden; the rope's path had a corner. Cured.

**Motion.** Two clips of 48 frames at 630 x 420: loops over 2 hours, a flare over 2.4 hours. No frame changes more than 1.4 times as much as the usual one, so nothing pops. The cheap setting has not been compared in motion.

## 4. What is drawn, and how

| Layer | Method | Marched? |
|---|---|---|
| Spot groups (`groups`) | each parent pair split into about 25 buried poles of the same total flux: compact leader, broken trail, pores, spread plage, two emerging in between | field sum |
| Twist and braid (`untwist`) | space is turned about a few vertical axes by an angle that vanishes at the surface. The turn keeps volume, so divergence stays zero exactly | no |
| Photosphere (`surface`) | temperature map; granules are cells that are born, swell, darken and split, with lanes of changing width and hills up to 350 km | relief: 14 steps, only when slanted and near |
| Penumbra | noise combed along the horizontal field; the same threads roughen the edge, so there is no saw-tooth | no |
| Hydrogen hair (`halpha`) | two widths combed along a canopy field: regions plus a smooth quiet-Sun potential | no; spicules at the limb are marched |
| Prominences (`prom_density`) | bent curtain of falling threads, arches, feet, rising dark plumes; dark on the disc, bright beyond it by scattering | yes |
| Loops (`threads.py`) | bundles of traced lines; gas from (thread, time) | no, laid down as curves |
| Gas between loops (`euv` with `haze`) | foot address and scaling law as before, smooth part only; half width and height | yes |
| Flare (`arcade`) | lines reconnect in order of length and in patches; newest feet are the ribbons; older loops cool from 20 million K through the bands | no, curves |
| Spicules (`spicules`) | jets in bushes on the network: optical depth and source per curve; an uneven layer below | curves over a march |
| Eclipse corona, ejection | scattering by electrons whose density carries the foot address; the ejection has a marched front and cavity, and a core of rope threads | yes, core as curves |
| Young star (`ball`, `funnels`) | spotted star; streams along a tilted dipole from the disc's inner edge; hot patches where they land; dusty disc as five thin sheets | streams as curves |
| Pulsating star (`cepheid`) | radius and temperature curves of one cycle, cells on top | no |
| Giants (`giant_ray`) | temperature field and lumpy surface height inside a deep soft atmosphere, then molecules, gas plumes and new dust to 6 radii | yes |
| O, B, Be, Wolf-Rayet (`wind_ray`) | clumps that ride out and stretch, spiral arms rooted in the turning star, a disc for the Be star; lines go as density squared | yes |
| AGB dust | sharp-backed arcs, radial tails, shadows cast outward, lit from inside | yes, 3 shadow samples a step |
| Feeding pair (`pair_ray`) | Roche-shaped donor with cells, spots and gravity darkening, heated side; opaque stream on its ballistic path; thick disc with bulge, two-armed shock and boundary layer; hot spray; haze round the pair | yes |

### 4a. The spot function, for every job

    from spots import SpotSet
    m = SpotSet(seed=13, cover=.13, t_star=3900, companion=(1, 0, 0))   # a tidally stretched donor
    flux = m.sample(directions, pixel_size)[:, 0]                      # over the quiet surface's flux; T = T0 * flux ** .25
    spot_at(map, direction, pixel_size)                                # the same in spots.h; m.c is the record

`directions` are unit vectors from the star's centre in its turning frame, so it works on a sphere, a flattened star or a Roche lobe: multiply the local gravity-darkened flux. Columns: flux, umbra, penumbra, plage, field in gauss.

- The only input to the look is the field of buried poles. Strong vertical field is umbra; round it, threads are combed along the horizontal field; spread weak field is plage.
- Groups: compact leader nearer the equator, broken follower, pores; tilt 0.27 degrees a degree of latitude with 12 degrees of scatter; polarity swaps across the equator; belts of latitude.
- With a companion: half the groups gather on the facing side, and a large high spot sits off the pole.
- Contrast grows with temperature: 250 K for the coolest dwarfs, 1700 K for the Sun (PRIOR).
- Time: groups appear quickly and fade slowly, from nothing to nothing; tested for jumps.
- Limits: the sphere's field is used on a stretched star, so threads near the pointed end are slightly wrong. The Sun's own views still use the older `groups` with full field and corona.

**Colour.** Cool stars: Betelgeuse's magnitudes (PRIOR) imply a hue of 2840-2950 K at a surface of 3600 K, because molecules remove green and blue. We keep the parent's brightness and use that hue. H-alpha alone has one colour, so its pictures are printed orange (false colour).

**Total light.** Mean sigma T^4 over the sphere is the star's luminosity to 0.05 % (tested, Sun and M dwarf, spots included). For any band, `match_point_light` scales the star's own linear light to the point star's flux: exact by construction. The gas-dominated stars rely on that factor; their unscaled totals are not physical.

**Time.** Every pattern is a function of (seed, time). Slots of noise are cross-faded with sine and cosine weights, cells carry their own clock, disc shear uses two overlapping lifetimes. There is no history.

## 5. Target list against our own views

Judged by us, from memory of real pictures.

| Feature | Shown? |
|---|---|
| Bundles of thin threads, constant width, feet in opposite field | yes |
| Threads at different stages: some empty, some draining, rain | yes, rain faint |
| Cool fans at region edges | yes |
| Flare arcade of fine loops with cooled outer strands | yes; ribbons still partly hidden |
| Dark coronal holes with plumes, spongy quiet corona | yes; regions on this Sun are small |
| Spicules in leaning clumps, uneven height | yes; a few stand too straight |
| Front, cavity, twisted core | yes; only about a third of real ones show all three (ABSTRACT) |
| Supergiant: few huge cells, soft lanes, fading limb | yes |
| Spot groups with umbra, threads, leader and follower | yes |
| Nine kinds under one exposure, then each under its own | yes, 14 stops between them |
| Dark waist on a fast star | yes |
| Accretion streams, landing arcs, disc with a hole | yes; disc very dim in visible light, as it should be |
| One pulsation cycle | yes; subtle, since size changes by 10 % |
| Glare growing with exposure, texture at short exposure | yes |
| Combed hair round spots, prominences, eclipse streamers | kept from the first pass |

**Exposure.** `exposures.png` shows one linear picture at five exposures. The Sun shows spots and limb darkening up to about 3 stops above mid-grey; from 5 stops the disc is white and the wings of the eye's scatter take over. Nothing but the exposure changes. In `kinds.png` the disc fills the same share of the frame for every star; true sizes differ by a factor of about 50,000.

## 6. Cost

Counted by instrumented builds (`count.py`, `count_threads.py`), averaged over the whole frame, one ray a pixel. **Not timings.** One noise is 120 operations, a cell set 1200, a box read 90, a thread dab 80, a pixel written by a dab 12.

**Threads at 3024 x 1890:**

| View | Threads | Writes a pixel | Thousand operations a pixel | Vertices |
|---|---|---|---|---|
| Loops filling the view | 2916 | 73 | 0.9 | 4.5 MB |
| Same, five times farther: reference, cheap | 2916 | 8.7, 3.1 | 0.13, 0.05 | 4.5 MB |
| Whole star, eight regions: reference, cheap | 10286 | 3.7, 1.1 | 0.06, 0.02 | 15.8 MB |
| Spicules | 4926 | 9 | 0.11 | 1.1 MB |
| Flare arcade | 1027 | 8 | 0.10 | 1.3 MB |
| Ejection core | 1500 | 31 | 0.4 | 6.2 MB |
| Accretion streams | 6000 | 101 | 1.3 | 6.7 MB |

**Everything, thousand operations a pixel.** Views marked * march the smooth gas at half width and height, which is how the full-size pictures are made; the figure is the full march divided by four.

| View | First pass: reference, cheap | Now: reference | Now: cheap (`LOOK_Q=0.4`) | Biggest item now |
|---|---|---|---|---|
| Loops filling the view * | 651, 345 | 68 | 26 | noise in the smooth gas |
| Flare * | not counted | 42 | 20 | same |
| Whole Sun at 17.1 nm * | not counted | 24 | 9 | spongy surface |
| Spicules | 196, 196 | 32 | 25 | combed surface |
| Ejection with corona | not counted | 342 | 136 | streamer noise |
| Red supergiant | 238, 89 | 290 | 108 | cells |
| Red giant | not counted | 249 | 91 | cells |
| Donor star close up, with spots | not counted | 86 | 31 | disc and stream noise |
| Feeding pair | 129, 46 | 128 | 46 | disc noise |
| O star | 163, 65 | 163 | 65 | clumps |
| Young star with streams and disc | none | 6 | 5 | threads and disc |
| Fast star | none | 36 | 11 | thin disc noise |
| Red dwarf, white dwarf, pulsating star | none | under 1 | same | cells |

The supergiant costs a fifth more than before: its atmosphere is deeper. Baking its flux pattern into a cube map (it changes over months) would remove most of that.

**The cheap setting.** Longer steps, one octave less, and, where threads are thinner than 0.8 pixel, a third of them carrying the light of all. Against the reference at 450 pixels: supergiant 1.5 of 255 rms with a mean shift of 0.2 (the first pass had 3.4, mostly a shift; steps now integrate the thin atmosphere in closed form); young star 2.8; whole Sun 4.4, all in the finest grain, the same to the eye side by side. `cheap-*.png` show each pair and the difference 30 times over. Stills only: not compared in motion.

**What the GPU version should do** (DERIVED). Threads need no new renderer: each segment is a stretched version of the point-source sprite the engine already draws, a quad with a Gaussian across it, added to the linear picture before glare. That is one small addition to the point pass and should be agreed first. Vertices come from a compute pass that follows field lines once an hour of star time and updates only the gas each frame. For the marched part, replace computed noise by reads of one shared 128^3 two-channel tile (8 MB, or the dust tile already in the engine), march at half size, and reuse the last frame.

**Shimmer.** A Gaussian narrower than 0.72 pixel loses up to 10 % of its light when it falls between pixels, so threads would flicker as they move. The pre-filter is 0.72 pixel and the light is kept to 1.3 % at the worst place (tested).

**Baked once, not per pixel:** connectivity boxes. Two regions at 80 x 80 x 44 and a coarse shell: 82 million field sums, shared by every camera and re-baked only as the field drifts (hours). 10 numbers a cell; stored as half floats 11 MB, or 5 MB with the far foot dropped. Against lines followed exactly, 17.1 nm light agrees to 2 % in total and 0.991 in correlation (tested).

| Distance (star diameter) | Needed |
|---|---|
| under 3 px | the point star; glare does the rest |
| 3-50 px | limb-darkened disc, glare, coarse envelope for giants and winds |
| 50-1000 px | spots, combed hair at one width, loops from boxes, wide-field corona |
| over 1000 px | second hair width, granules, relief, spicules, strand noise |

**Cheapest version that still looks right:** disc, glare and film curve, which cost almost nothing and gave most of the glow; then boxes with one strand scale; then the hair baked into a map around the camera.

## 7. What we must build

| Piece | In our code already | Missing | Memory | Needs | Cheapest / better |
|---|---|---|---|---|---|
| Glare from raster light | telescope pass takes 256 bright points (`src/photometric/generated/abi.ts:21`) | surfaces and gas through the same spread | none new | disc pass | five blurs of rising width / the existing transform |
| Metering | auto-exposure exists (`tools/auto-exposure.md`) | spot metering on the star, a lock while flying in | 0 | | fixed stops / meter |
| Surface pass | none (see `stars-close.md` 8.4) | maps for spots, granules, hair | 5-10 MB tiles | nested frames | baked / computed |
| Connectivity boxes | none | bake pass; read in the octree march as a field | 5-11 MB | field poles | one box per region / shell too |
| Giant, wind, dust fields | dust march, primitives | three density functions and a source term | 1 primitive each | march | cheap setting / reference |
| Feeding pair | none | Roche hit, stream path of 36 points, disc field | 0.6 kB | march, orbit | |
| Band composites | instrument presets (`src/photometric/observe/telescope.ts:41`) | six bands, an occulter | small tables | boxes | |

Build order: glare and metering; surface pass; hair and spots; giant and wind fields; boxes and loops; pair; flare and ejection.

## 8. What still gives it away

- **No picture and no paper could be opened**, again. Likeness is judged from memory. First thing to do next: open the sites and compare at equal size and blur.
- Loops: the shortest, lowest ones still pile up into a burnt core. Real cores are mossy and broken. Threads run a little too smoothly and evenly from foot to foot.
- Flare: ribbons lie half hidden, and flare loops are six times wider than the finest seen.
- Spicules: single tall ones still read as blades. Real ones blur, split and sway; ours have no Doppler sway in motion.
- Ejection: the folds of the front are too regular, faint seams remain near the legs; it drives no shock and does not bend the streamers beside it.
- Giants: the cells are a pattern, not a flow. Lanes do not sink and no shock lifts the limb. The envelope's streaks are too radial at long exposure.
- Spots on far stars: threads are cut off at the penumbra's edge in some places; no light bridges at that size; the pointed end of a donor uses the sphere's field.
- The plain stars (white dwarf, pulsating star) are correct and dull: a bright disc is all there is to see. The pulsating star has no shock or line glow at its smallest size.
- The gravity-darkened waist uses a softened law (temperature as gravity to the power 0.25 less a third of the flattening, PRIOR); the total light of that star is not renormalised for it.
- H-alpha glow of winds, accretion streams and the ejection's mass are tuned by eye.
- White light and corona are combined at chosen gains. In one honest exposure the corona is a million times fainter than the disc.
- Umbra share, spot contrast and the Cepheid's temperatures come from memory.
- Not redone: granules, combed hair, prominences, eclipse, feeding disc, Wolf-Rayet and AGB stars, brown dwarfs, contact pairs.

## Sources

Search extracts used (arXiv numbers where known): fibrils 2509.18646, 2402.04545, 1502.00295; Hi-C strands 2001.11254, 2009.02210, 2106.14579; Coronal Veil 2106.14877; flare loops 2508.05875; ribbon kernels 2603.12178, 2611.38229; MURaM 2301.07621, 2512.01201 and Cheung et al. 2019 (Nature Astronomy); supergiants 0907.1860, 1003.1407, 1602.05108, 1705.07829; Algols 1209.2167; spiral shocks astro-ph/9707256; circumbinary gas astro-ph/9805261; WR 124 astro-ph/9908200, 1304.3698; umbral dots 0812.0477, 1204.4088; ejections 2410.09601; hot-star magnetospheres 1505.04839; loop widths and threads 2007.15085, 2512.12417, 1209.0789; rain 2305.11691; spicules 1208.4404, 2512.13390; Betelgeuse layers 1408.2994, dimming 2201.10551; spot maps astro-ph/0602393, 0707.0739; tilt of groups 1412.2329; accretion spots 2507.01162; Cepheid radius 2606.29561; three-part ejections 1207.1599; glare SSZG95 (Cornell), CIE via Vos 2003; Nubis and Frostbite course notes; sunkit-image documentation; fxguide and theasc.com on *Sunshine*. No held-out galaxy was used.

## Downloads to ask for

Access to arxiv.org, aanda.org, svs.gsfc.nasa.gov, sdo.gsfc.nasa.gov, nso.edu, eso.org and theasc.com. That alone would allow the missing comparison.
