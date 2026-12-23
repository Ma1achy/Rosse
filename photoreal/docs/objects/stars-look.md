# Making close-up stars look like stars

23 Dec 2026, third pass (`stars-look-3`). Code: `photoreal/tools/objects/stars-look/`, on top of the tested generator in `stars-close/`. Pictures: branch `cloud/stars-look-3-images` (second pass: `cloud/stars-look-2-images`, first: `cloud/stars-look-images`). Physics, labels and the point-star join: `stars-close.md`.

**Labels.** READ, ABSTRACT, SECONDHAND, DERIVED, PRIOR (memory), OURS as in `stars-close.md`, and MEASURED HERE: taken by us from a real picture we could open.

**References, third try.** The network again refused every site we tried (arXiv, NASA, ESO, ESA, NSO, Zenodo, Wikimedia, journals, amateur forums), so papers are still search extracts (ABSTRACT) or memory. But package registries are open, and two solar analysis packages ship small real frames as test data. We looked at these at full size: Solar Orbiter 17.4 nm whole Sun (3072 px, 1 Apr 2022), SDO 17.1 nm whole Sun (128 px) and an active region at 17.1 nm (769 x 705), SDO 19.3 nm (410 px), SDO white light, a DKIST surface patch, and a SOHO/LASCO C3 coronagraph frame with an ejection in it (102 px, 13 May 2013). Source: test data inside `sunpy` 8.0.2 and `sunkit-image` 0.7.0 on PyPI. None is copied into this repository. **No real H-alpha picture and no real picture of any other star could be opened**: prominences, spicules, giants, dwarfs, winds and nebulae are still judged from memory and text.

## 00. What the third pass changed

| Fault | Cause | Cure |
|---|---|---|
| Prominence looked like fur or flames | one noise, combed, everywhere the same | `chromo.py`: about 11,000 separate threads hung in a folded sheet. Each has its own width, length, brightness and draining knots; feet between bubbles; dark plumes on their own clocks; laid down in five groups from far to near, so near ones cover far ones |
| Combed swirls on the H-alpha disc | line filter on the surface | fibrils are curves that start on the bright network and bend into the canopy field; below them a soft floor, plage as a broken sponge, spots |
| Ejection: polygon facets, plastic bag | the front hung on the nearest straight piece of a 64-piece path | the front is the level set of one closed-form bubble; its layers are integrated in closed form over each step, so they stay thin and cannot alias; smooth shock ahead; the old corona inside is swept out and streamers beside it are pushed aside |
| Even comb of streamers | two noises of fixed width | width and strength vary from place to place, as in the LASCO frame: a few rays, long gaps |
| Red dwarf: loops with no feet, yellow wires, beach ball | drained loops and open fans drawn in a band that shows only part of a loop | `warm_loops`: only closed lines with feet of opposite sign; temperature runs as in a static loop, so the light dies towards both feet; no open wires; the spots seen are the star's own buried poles, so loops stand on them |
| Whole Sun evenly mottled | one noise | `quiet_corona`: areas of differing brightness, wisps drawn out across dark channels, thin filaments, holes, bright points; fans and links between regions as threads; an even corona whose height was fitted to a real frame |
| Red giant white and marbled | wrong cells, too much light | 3,900 K; cells 0.056 radii wide (granules scale as T / g), drawn after the real DKIST patch: even bright plateaus, thin dark lanes; limb darkening by a power law; 1.4 stops less |
| Spotted dwarf | as above | granules are far below a pixel, so none are drawn; more and smaller spot groups |
| Fast star plastic | nothing but shading | disc of thrown-off gas with a one-armed wave, seen partly in front; weak pulsation waves |
| O-star wind pink fur | noise 10 times longer along the ray than across | clumps as long as they are wide, three streams with a sharp leading edge, colour mostly blue scattered starlight, H-alpha and He II 468.6 as density squared |
| Flare loops six times too wide | | 67 km at half depth (measured mean 48, least 21: ABSTRACT); 11,000 threads instead of 2,600; widened by the pixel only |

New: `whitedwarf`, `wrneb`, `carbon`, `brown`.

**The whole Sun against a real frame.** Brightness over the inner 89 % of the disc at 128 pixels, over the median (MEASURED HERE; the AIA frame is one day, so its regions differ from ours):

| Percentile | 1 | 5 | 10 | 25 | 75 | 90 | 95 | 99 | 99.9 |
|---|---|---|---|---|---|---|---|---|---|
| Real, 17.1 nm | 0.31 | 0.42 | 0.51 | 0.70 | 1.47 | 2.26 | 3.47 | 6.88 | 10.6 |
| Ours | 0.35 | 0.45 | 0.51 | 0.68 | 1.54 | 2.63 | 3.95 | 8.06 | 12.7 |

Above the limb both fall by a factor of e over about 0.05 radii, but the real limb ring is about 1.6 times brighter than ours.

**Rounds, third pass** (`rounds/` on the images branch). 1: everything rebuilt once; prominence as croquet hoops first, then right; nebula boxy, wind invisible, bands too hard. 2: quiet corona fitted to the real frame, Be disc, thin shells. 3: full size: dwarf's umbra looked like cheese, front too faint against its core, aurora like lightning. 4: those fixed, and the stretched pair's spots restored after a change had blurred them. 5: red giant's cells, a stray hot pixel on the Sun.

**Honest notes.** Coronal holes away from the poles, dark channels and the aurora's shape are placed by smooth random fields, not solved from the magnetic field. The brown dwarf's hue, limb-darkening numbers and the rubble ring's reflectance are PRIOR. The white dwarf's ring is a real kind of object (rubble inside the tidal limit) but its fine grooves are borrowed from planetary rings. In that picture the star is capped at 5,000 times the ring's light. The nebula's shape follows text about M1-67 (clumps, arcs, one brighter side), not a picture.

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
| Dark hydrogen fibrils | 120-380 km wide, 0.4-5.2 Mm long; another set 320-850 km and 3-8.5 Mm; live 2.5-11 min (ABSTRACT) | curves 270 km wide, 2-17 Mm long, living 4-9 min |
| Penumbral filaments | 165-250 km wide, some under 80 (ABSTRACT) | 260 and 680 km |
| Umbral dots | 229-272 km, 0.29 of quiet light, 8 min (ABSTRACT) | about 300 km; static |
| Granules | 1.3 Mm, 15 % rms total flux | 1.34 Mm, 15.0 % rms (tested) |
| Coronal strands | 200-800 km; 513 typical, 388 in faint regions (ABSTRACT) | 283 km full width at half depth, scatter 22 %, up to 1.25 times wider at the top |
| Flare loops | 48 km on average, 21 at least (ABSTRACT) | 67 km, scatter 30 % |
| Prominence threads | 430-660 km (ABSTRACT, 0801-0911 series) | median 340 km, 200-900 km |
| Prominence plumes | 2-6 Mm wide, rise 15 Mm, 13-17 km/s, 5-15 min (ABSTRACT) | 2-5 Mm, 17 Mm, 8-15 min |
| Dust arcs of a carbon star | 1.6 arcsec thick, 5-20 apart, 40-200 degrees long (ABSTRACT) | thickness a tenth of the spacing, caps of 60-200 degrees, own centres |
| Granule size on a giant | 27 % of the diameter at log g about -0.4 (ABSTRACT) | 2.8 % at log g 1.1, by T / g |
| Rain clumps | 500 +- 200 km (ABSTRACT) | as wide as their thread, about 2-4 Mm long |
| Flare ribbons | beads 300-470 km (ABSTRACT) | kernels about 1 Mm |
| Spicules | 5.5 Mm greatest height, 304 km, 108 s, 13 degrees (ABSTRACT) | 3.4 +- 2.1 Mm over all ages at one moment, 205 km, median 160 s, 17 degrees (tested) |
| Spotted share of a donor star | 18-25 % of a hemisphere (ABSTRACT) | asked 13 %, got 16 % of the whole star |
| Umbra share of a spot | about a fifth (PRIOR) | 0.32 (tested) |

**Rounds, second pass** (`rounds/` on the images branch). 1: threads for loops, flare, spicules and ejection; first big cells. 2: spot groups on the donor; softer lanes. 3: young star, pulsating star, fast star, gallery; several looked like the Moon or like plastic. 4: whole Sun and M dwarf; coronal holes came out bright, which was worse than before and was corrected. 5: dark holes, exposures, O-star wind five times fainter in H-alpha. 6: full size, which showed jagged dashes in the ejection's core that small sheets had hidden; the rope's path had a corner. Cured.

**Motion.** Two clips of 48 frames at 630 x 420: loops over 2 hours, a flare over 2.4 hours. No frame changes more than 1.4 times as much as the usual one, so nothing pops. The cheap setting has not been compared in motion.

## 4. What is drawn, and how

| Layer | Method | Marched? |
|---|---|---|
| Spot groups (`groups`) | each parent pair split into about 25 buried poles of the same total flux: compact leader, broken trail, pores, spread plage, two emerging in between | field sum |
| Twist and braid (`untwist`) | space is turned about a few vertical axes by an angle that vanishes at the surface. The turn keeps volume, so divergence stays zero exactly | no |
| Photosphere (`surface`) | temperature map; granules are cells that are born, swell, darken and split, with lanes of changing width and hills up to 350 km | relief: 14 steps, only when slanted and near |
| Penumbra | noise combed along the horizontal field; the same threads roughen the edge, so there is no saw-tooth | no |
| Hydrogen fibrils (`chromo.fibrils`) | curves from the network along the canopy field, over a soft floor in `halpha` | no, curves |
| Prominences and filaments (`chromo.prominence`) | about 11,000 hanging threads: bright by scattering beyond the limb, dark on the disc | no, curves |
| Whole-Sun quiet corona (`quiet_corona`) | pattern by direction, baked to a cube map | no |
| Brown dwarf (`brown_map`) | sheared cloud deck over a hot layer; aurora as a folded arc | no, baked |
| Rubble ring (`dead_ray`), Be disc | one sample where the ray meets the plane | no |
| Nebula (`neb_ray`) | clumps with tails, broken arcs, ridges | yes, coarse grid |
| Loops (`threads.py`) | bundles of traced lines; gas from (thread, time) | no, laid down as curves |
| Gas between loops (`euv` with `haze`) | foot address and scaling law as before, smooth part only; half width and height | yes |
| Flare (`arcade`) | lines reconnect in order of length and in patches; newest feet are the ribbons; older loops cool from 20 million K through the bands | no, curves |
| Spicules (`spicules`) | jets in bushes on the network: optical depth and source per curve; an uneven layer below | curves over a march |
| Eclipse corona, ejection | scattering by electrons whose density carries the foot address; the front is a closed-form thin sheet, the core rope threads | yes, core as curves |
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

Counted by an instrumented build (`count.py`), not timed. One ray a pixel over the whole frame, background included. Weights and the rate are in the head of that file. **Milliseconds are DERIVED**: an M3 laptop's ten-core GPU does 4.1 million million operations a second on paper (PRIOR); we assume a third of that. So 2 ms at 3024 x 1890 is a budget of about 470 operations a pixel, and 0.1 ms at 300 x 300 about 1,500. Arithmetic of the march steps themselves is left out: add about a third for marched kinds.

**The fast setting** (`LOOK_Q=fast`, `fast_mode()`): (1) anything that depends only on a direction, or is carried along a field line from its foot, is read from a cube map baked beforehand; (2) all other noise comes from one shared 128^3 tile, so five or six octaves cost two reads; (3) smooth gas is marched on a grid of a quarter the width and height, while hard surfaces are drawn at every pixel; (4) threads thinner than 0.8 pixel are thinned to a third, with the light of all.

| Kind | Operations a pixel, second pass (reference; cheap) | Now, fast, full screen | ms full screen, target 2 | ms at 300 px, target 0.1 |
|---|---|---|---|---|
| Red giant | 249,000; 91,000 | 89 | 0.4 **met** | under 0.01 **met** |
| Spotted dwarf | not counted | 89 | 0.4 **met** | under 0.01 **met** |
| Brown dwarf | none | 90 | 0.4 **met** | under 0.01 **met** |
| Fast star with disc | 36,000; 11,000 | 222 | 0.9 **met** | 0.02 **met** |
| White dwarf with rubble | none | 266 | 1.1 **met** | 0.02 **met** |
| Red dwarf with corona | not counted | 505 | 2.1 just missed | 0.4 missed |
| Donor close up | 86,000; 31,000 | 627 | 2.7 missed | 0.04 **met** |
| Feeding pair | 128,000; 46,000 | 840 | 3.6 missed | 0.06 **met** |
| Wolf-Rayet nebula | none | 1,263 | 5.3 missed | 0.09 **met** |
| O star | 163,000; 65,000 | 1,285 | 5.4 missed | 0.09 **met** |
| Spicules close up | 32,000; 25,000 | 1,474 | 6.2 missed | not a whole star |
| Prominence | not counted | 1,841 | 7.8 missed | not a whole star |
| Red supergiant | 290,000; 108,000 | 2,047 | 8.7 missed | 0.14 missed |
| Young star | 6,000; 5,000 | 2,148 | 9.1 missed | 0.18 missed |
| Ejection with corona | 342,000; 136,000 | 2,176 | 9.2 missed | 0.5 missed |
| Whole Sun, 17.1 nm | 24,000; 9,000 | 2,585 | 10.9 missed | 0.6 missed |
| Carbon star | none | 2,728 | 11.5 missed | 0.18 missed |
| Loops filling the view | 68,000; 26,000 | 8,012 | 33.9 missed | not a whole star |
| Flare | 42,000; 20,000 | about 20,000 | about 86 missed | not a whole star |

Full-screen counts were made at 1,900-2,900 pixels wide for the thread views and at 480 for the others, whose count does not change with size. The flare was only counted at 540 pixels. Small stars with threads miss because the number of threads does not fall with size: at 300 pixels most should be merged into the glow.

**What is left to cut, in order.** Loops and flare: the close surface is combed at every pixel (60 to 190 tile reads); bake it into a map that follows the camera and it costs one read, which would leave about 1,500. Ejection, carbon star, O star, nebula and supergiant: 40 to 130 steps with 4 to 10 reads; an eighth-size grid with reuse of the last frame gives about a fourth. Threads: write 25 to 110 pixels each covered pixel; at a distance bake bundles, not strands, into the mesh. None of these three is built.

**Maps.** Six faces of 1,024 texels: 6.3 million texels, 13 MB a channel at half precision. Baking the fast setting's 512 maps costs 0.4 to 11 thousand million operations, that is 0.3 to 8 ms (DERIVED), once for minutes to months of star time, and can be spread over frames. The tile is 4 MB with two channels of 8 bits. Threads are followed along the field about once an hour of star time.

**Fast against reference** at about 500 pixels, the same noise in both, so that only the sampling differs, rms of 255: red giant 1.2, carbon star 2.0, brown dwarf 2.1, ejection 2.3, O star 2.5, whole Sun 5.2, loops 6.5, prominence 7.1, nebula 8.8. Mean shift at most 1.6. Side by side most look the same; the gas between loops and in the O star's streams shows speckle, and the nebula is softer. `cheap-*.png` show pairs and the difference 30 times over. Stills only: not compared in motion.

| Distance (star diameter) | Needed |
|---|---|
| under 3 px | the point star; glare does the rest |
| 3-50 px | limb-darkened disc, glare, coarse envelope for giants and winds |
| 50-1000 px | baked map, loops merged into bundles, wide-field corona |
| over 1000 px | single threads, fibrils, granules, relief, spicules |

**What the GPU version should do** (DERIVED). A thread segment is a stretched version of the point-source sprite the engine already draws, added to the linear picture before glare. Absorbing threads (prominence, fibrils) need two sums, depth and depth times source, and one compose step per group. That is one small addition to the point pass and should be agreed first.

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

Plain list, picture by picture.

- **Prominence:** the middles of the two thick columns saturate to an even orange; real ones keep Doppler and depth contrast. A few straight horizontal strands look like scratches. No real H-alpha frame was compared.
- **H-alpha disc:** the edges of penumbrae are toothed; fibrils are hard to follow one by one; no large filament lies on the disc in this view. Spicules show a faint straight seam at the limb in the close view.
- **Ejection:** the core is too clean, a glowing leaf with a tuft of dots at its tip; real cores are ragged. Too symmetric about its axis.
- **Whole Sun:** loops are sharper and more evenly spaced than real ones, which are mostly soft fans; the bright ring at the limb is too weak; moss inside regions is missing. Holes and channels do not follow the field.
- **Loops:** the lowest ones still pile into a burnt core; a thin dotted line shows along the limb at both sides.
- **Flare:** arcs are now fine, but too parallel; ribbons half hidden; the cooled outer loops too faint.
- **Red dwarf with corona:** at the limb the feet merge into a white rope; the surface is plain, as it should be, and so dull. The loops' colours are bands mapped to light.
- **Spotted dwarf:** umbrae are flat; no faculae.
- **Red giant:** lanes a little too sharp, like cracked mud at first look; no soft edge to the star.
- **Fast star:** the surface is still very smooth, and nobody has seen one closer than a few pixels.
- **O star:** some swirl still looks like brushed hair. The real wind has never been resolved.
- **White dwarf:** rings too much like a planet's; no larger bodies, no shadow, no hot gas at the inner edge that can be seen.
- **Wolf-Rayet nebula:** petals and curls look like flame; real clumps are smaller and rounder, with clearer empty space between them.
- **Carbon star:** the shells' outlines are faintly polygonal, and the inner two are too regular.
- **Brown dwarf:** black bands and light bands have nearly two brightnesses only; the aurora is a neat line. Colour from memory.
- **Not redone:** stretched pair, supergiant, young star, pulsating star, eclipse, granules, Wolf-Rayet close up. The spots of the stretched pair keep their threads.
- **Motion:** no clip was made in this pass. The new kinds are functions of time, but only stills were judged.
- **Light totals:** cell patterns now have zero mean (tested), and any picture can still be tied to the point star by `match_point_light`; the nebula, dust and rubble views print their gas at chosen gains.

**Next pass:** a camera-following surface map for loops and flare; merging of threads with distance; a real H-alpha frame; moss and soft fans; motion.

## Sources

Search extracts used (arXiv numbers where known): fibrils 2509.18646, 2402.04545, 1502.00295; Hi-C strands 2001.11254, 2009.02210, 2106.14579; Coronal Veil 2106.14877; flare loops 2508.05875; ribbon kernels 2603.12178, 2611.38229; MURaM 2301.07621, 2512.01201 and Cheung et al. 2019 (Nature Astronomy); supergiants 0907.1860, 1003.1407, 1602.05108, 1705.07829; Algols 1209.2167; spiral shocks astro-ph/9707256; circumbinary gas astro-ph/9805261; WR 124 astro-ph/9908200, 1304.3698; umbral dots 0812.0477, 1204.4088; ejections 2410.09601; hot-star magnetospheres 1505.04839; loop widths and threads 2007.15085, 2512.12417, 1209.0789; rain 2305.11691; spicules 1208.4404, 2512.13390; Betelgeuse layers 1408.2994, dimming 2201.10551; spot maps astro-ph/0602393, 0707.0739; tilt of groups 1412.2329; accretion spots 2507.01162; Cepheid radius 2606.29561; three-part ejections 1207.1599; third pass: prominences 1602.03821, 0801.1958, 0911.5091, 2008ApJ 689 L73; mottles 1207.3956, 1502.00295; ejections 1207.1599, 2212.04013, 0907.5245; coronal holes 1711.11476, moats 2012.15406; Luhman 16 1401.8145, 2408.09606, 2609.22026; M1-67 astro-ph/0211326, astro-ph/0107489, 2007.14373; IRC +10216 1210.3483, astro-ph/0703390; pi1 Gruis nature25001; hot winds astro-ph/0412346, astro-ph/9508004, 0911.3361; glare SSZG95 (Cornell), CIE via Vos 2003; Nubis and Frostbite course notes; sunkit-image documentation; fxguide and theasc.com on *Sunshine*. No held-out galaxy was used.

## Downloads to ask for

Real H-alpha pictures of prominences and the disc first of all: nothing else would help as much. Access to arxiv.org, aanda.org, svs.gsfc.nasa.gov, sdo.gsfc.nasa.gov, nso.edu, eso.org and theasc.com. That alone would allow the missing comparison.
