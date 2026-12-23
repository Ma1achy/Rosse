# Making close-up stars look like stars

23 Dec 2026. Code: `photoreal/tools/objects/stars-look/`, on top of the tested generator in `stars-close/`. Pictures and clips: branch `cloud/stars-look-images`. Physics, labels and the point-star join: `stars-close.md`.

**Labels.** READ, ABSTRACT, SECONDHAND, DERIVED, PRIOR (memory), OURS as in `stars-close.md`. **Every page we tried to open was refused by this session's network** (arXiv, NASA, Cornell, film sites, Wikipedia), from the shell and from the page reader. So nothing is READ. Numbers come from search extracts (marked ABSTRACT) or memory. No reference picture could be looked at either: "beside the references" was done from memory, which is the weakest part of this job.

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
| 18 | Tamburri et al. 2025, flare loops (ABSTRACT) | loops 48 km wide on average, 21 at least | our strands are ten times wider; see section 7 | |
| 19 | Hobby Sun shaders: Godot, Blender, a Unity write-up (ABSTRACT) | big noise plus fast fine noise; radial flares | nothing; they are what we want to avoid | corona and spots unrelated |

**Usual faults of procedural stars:** orange Sun in ordinary light; cells with drawn outlines; corona as a halo picture; loops as hoops; one brightness for all bands; everything at mid-grey.

## 3. Measured looks, and ours in the same units

| Thing | Measured | Ours |
|---|---|---|
| Dark hydrogen fibrils | 120-380 km wide, 0.4-5.2 Mm long; another set 320-850 km and 3-8.5 Mm; live 2.5-11 min (ABSTRACT) | combed noise at 180 and 490 km, 3-15 Mm long, sliding along the field |
| Penumbral filaments | 165-250 km wide, some under 80 (ABSTRACT) | 260 and 680 km |
| Umbral dots | 229-272 km, 0.29 of quiet light, 8 min (ABSTRACT) | about 300 km; static |
| Granules | 1.3 Mm, 15 % rms total flux | 1.34 Mm, 15.0 % rms (tested) |
| Coronal strands | 200-800 km, median 645 (ABSTRACT) | 600 km at the feet, wider aloft with the field |
| Flare ribbons | beads 300-470 km (ABSTRACT) | kernels about 1 Mm |
| Spicules | 4-8 Mm, minutes (`stars-close.md`) | exponential heights, 7 minute lives, 260 km wide |

**Rounds.** Eight, each with a small sheet in `rounds/` on the images branch. What each one fixed: 1 field, hair and glare; 2 first gas stars; 3 metering, so loops stop burning out; 4 heated side of the donor, observatory composite; 5 true hue of cool giants, scattering instead of heat in the Wolf-Rayet wind; 6 separate spicules, warmer cells; 7 M dwarf; 8 cell outlines, frame-edge glare, saw-teeth at field boundaries, streamer edges. The supergiant got worse in round 6 (too dark, a planet) and was put back at a brighter exposure.

## 4. What is drawn, and how

| Layer | Method | Marched? |
|---|---|---|
| Spot groups (`groups`) | each parent pair split into about 25 buried poles of the same total flux: compact leader, broken trail, pores, spread plage, two emerging in between | field sum |
| Twist and braid (`untwist`) | space is turned about a few vertical axes by an angle that vanishes at the surface. The turn keeps volume, so divergence stays zero exactly | no |
| Photosphere (`surface`) | temperature map; granules are cells that are born, swell, darken and split, with lanes of changing width and hills up to 350 km | relief: 14 steps, only when slanted and near |
| Penumbra | noise combed along the horizontal field; the same threads roughen the edge, so there is no saw-tooth | no |
| Hydrogen hair (`halpha`) | two widths combed along a canopy field: regions plus a smooth quiet-Sun potential | no; spicules at the limb are marched |
| Prominences (`prom_density`) | bent curtain of falling threads, arches, feet, rising dark plumes; dark on the disc, bright beyond it by scattering | yes |
| Loops (`euv`) | foot address, line length and field give heating; scaling law gives temperature and density; six bands together, with moss, fans, rain and dark open regions | yes |
| Flare | lines reconnect in order of length; feet of the newest are the ribbons; older ones cool from 22 million K through the bands | same march |
| Eclipse corona, ejection | scattering by electrons whose density carries the foot address; the ejection is a rope with front, cavity and twisted core | yes |
| Giants (`giant_ray`) | temperature field and lumpy surface height inside a deep soft atmosphere, then molecules, gas plumes and new dust to 6 radii | yes |
| O, B, Be, Wolf-Rayet (`wind_ray`) | clumps that ride out and stretch, spiral arms rooted in the turning star, a disc for the Be star; lines go as density squared | yes |
| AGB dust | sharp-backed arcs, radial tails, shadows cast outward, lit from inside | yes, 3 shadow samples a step |
| Feeding pair (`pair_ray`) | Roche-shaped donor with cells, spots and gravity darkening, heated side; opaque stream on its ballistic path; thick disc with bulge, two-armed shock and boundary layer; hot spray; haze round the pair | yes |

**Colour.** Cool stars: Betelgeuse's magnitudes (PRIOR) imply a hue of 2840-2950 K at a surface of 3600 K, because molecules remove green and blue. We keep the parent's brightness and use that hue. H-alpha alone has one colour, so its pictures are printed orange (false colour).

**Total light.** Mean sigma T^4 over the sphere is the star's luminosity to 0.05 % (tested, Sun and M dwarf, spots included). For any band, `match_point_light` scales the star's own linear light to the point star's flux: exact by construction. The gas-dominated stars rely on that factor; their unscaled totals are not physical.

**Time.** Every pattern is a function of (seed, time). Slots of noise are cross-faded with sine and cosine weights, cells carry their own clock, disc shear uses two overlapping lifetimes. There is no history.

## 5. Target list against our own views

Judged by us, from memory of real pictures.

| Feature | Shown? |
|---|---|
| Centre near white, coloured fall-off, light washing over the sky | yes |
| Combed hair curling round spots | yes, strong |
| Dark filaments, edge prominences with threads and arches | yes |
| Grass at the limb | weakest view: thin, blurred at the base, a few blades bend into loops |
| Uneven, soft-laned granules with relief | yes; too few bright points |
| Broken spot groups with fringed edges | yes; light bridges weak |
| Several tangled loop systems, hazy cores, dark poles | yes; core over-bright |
| Two ribbons and an arcade | arcade yes; ribbons half hidden under it |
| Fine streamers over closed helmets | yes |
| Three-part ejection with twisted core | yes |
| Few huge soft cells and lumpy edge on a supergiant | yes |
| Clumpy glowing Wolf-Rayet wind | yes |
| Dust arcs on an AGB star | partly: tails dominate arcs |
| Blazing pair with stream, spray and lumpy disc | yes; spiral shocks faint |
| Faculae in ordinary light | in the maths, hardly visible at this exposure (true of eyes too) |

## 6. Cost

The numbers were counted just before the last small changes (first-step offset, streamer weights), which add under 1 %. Counted by an instrumented build (`count.py`), averaged over the whole frame, one ray a pixel. Not timings. One noise is counted as 120 operations, one cell set 1200, one box read 90.

| View | Reference | Cheap (`LOOK_Q=0.4`) | Biggest item |
|---|---|---|---|
| Sun by eye, whole disc | 1 thousand | same | table read |
| Spot close-up | 13 | same | combing |
| Granules, slanted | 31 | same | cells |
| H-alpha disc | 17 | same | combing |
| Prominence at the limb | 76 | same | thread noise |
| Spicules close up | 196 | same | feet |
| Loops filling the view | 651 | 345 | strand noise |
| Red supergiant | 238 | 89 | cell pattern |
| O star | 163 | 65 | clumps |
| Wolf-Rayet | 163 | 65 | clumps |
| Feeding pair | 129 | 46 | disc noise |
| AGB dust | 988 | 381 | clumps and shadows |

Cheap against reference at full size (`cheap-*.png`, difference shown 30 times): the pair differs by 0.7 of 255 rms, the supergiant by 3.4, mostly an even brightness shift over the disc from the longer steps, which must be corrected before the setting can be used while zooming. Stills only; not yet compared in motion.

**What the GPU version should do** (DERIVED): replace computed noise by reads of one shared 128^3 two-channel tile (8 MB, or the dust tile already in the engine). Then loops need about 2800 reads at the cheap setting, still too many at full size, so march the corona at half width and height with last-frame reuse. The rest falls to 400-700 reads.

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

## 8. Weakest points

- **No picture and no paper could be opened.** All likeness is judged from memory. First thing to do next: open the sites, compare at equal size and blur.
- Envelope opacities, wind line strengths, disc temperatures and the ejection's mass are tuned by eye around plausible values.
- The pair's gas is placed along a true ballistic path and Roche surfaces, but it is not a flow solution.
- Coronal and white-light layers are combined at chosen gains. In one honest exposure the corona is a million times fainter than the disc.
- Loops: strands ten times wider than flare loops seen at 48 km; a coarse step leaves grain at small picture sizes.
- The field between boxes is coarse, so quiet-Sun loops are fuzzy; sharp edges of open regions show as lines on the disc.
- In motion: clips are 720 x 480 with one ray a pixel and fields held still; grain in the flare is visible. Cells change unevenly from frame to frame.
- White dwarfs, brown dwarfs, protostars and contact pairs keep their old pictures.
- Spots do not yet show the bright ring or moat; granules lack the bright points in lanes.

## Sources

Search extracts used (arXiv numbers where known): fibrils 2509.18646, 2402.04545, 1502.00295; Hi-C strands 2001.11254, 2009.02210, 2106.14579; Coronal Veil 2106.14877; flare loops 2508.05875; ribbon kernels 2603.12178, 2611.38229; MURaM 2301.07621, 2512.01201 and Cheung et al. 2019 (Nature Astronomy); supergiants 0907.1860, 1003.1407, 1602.05108, 1705.07829; Algols 1209.2167; spiral shocks astro-ph/9707256; circumbinary gas astro-ph/9805261; WR 124 astro-ph/9908200, 1304.3698; umbral dots 0812.0477, 1204.4088; ejections 2410.09601; hot-star magnetospheres 1505.04839; glare SSZG95 (Cornell), CIE via Vos 2003; Nubis and Frostbite course notes; sunkit-image documentation; fxguide and theasc.com on *Sunshine*. No held-out galaxy was used.

## Downloads to ask for

Access to arxiv.org, aanda.org, svs.gsfc.nasa.gov, sdo.gsfc.nasa.gov, nso.edu, eso.org and theasc.com. That alone would allow the missing comparison.
