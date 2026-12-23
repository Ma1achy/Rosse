# Planet air: skies, haze, twilight and the limb

23 Dec 2026. Code: `photoreal/tools/objects/planet-air/`. Pictures: branch `cloud/planet-air-images`. Sources and looks: `air-rendering-review.md`. Builds on `planet-atmospheres.md`; its records, gas and Mie code and Monte Carlo truth are used, not copied.

**Labels.** ABSTRACT, SECONDHAND, PRIOR, DERIVED as in the review. Nothing is READ: the session's network refused every paper. DERIVED means our own test, repeatable with the named script.

## 1. In short

1. **Light scattered more than once is kept as a few harmonics of the light field, per height and star angle.** Six numbers do for Earth, fifteen for dusty air. The same tables serve ground, flight and orbit.
2. **Four colour bands, at 429, 473, 561 and 627 nm, with one matrix**, give sky colours about 1 unit from the full spectrum on Earth, where 3 is just seen. The usual 440, 550, 680 nm cannot do it with any matrix.
3. **The green near the horizon is mostly real.** Clean molecular air makes it; haze removes it; four evenly spaced bands exaggerate it.
4. **Bent and widened starlight goes into the sunlight table**, so dusk, the shadow's edge and the red arc come out without extra work.
5. **Mountain shadow in haze costs one read a step** from a map of shadow-top height.

## 2. Where the green cast comes from

Distance from the white-light line, Duv x 1000, + is green; daylight itself is +3, about 3 is just seen. Star at 5 degrees, looking 90 degrees from it (`green.py`, DERIVED).

| Case | 1 deg up | 3 | 8 | 20 | 45 |
|---|---|---|---|---|---|
| Earth, 16 wavelengths | +1 | +5 | +8 | +7 | +6 |
| no ozone | +2 | +5 | +8 | +6 | +5 |
| molecules only, no haze | +9 | +12 | +12 | +9 | +8 |
| hazy | -2 | 0 | +3 | +5 | +5 |
| scattered once only | +5 | +9 | +10 | +8 | +7 |
| 4 evenly spaced bands | +1 | +5 | +10 | +11 | +10 |
| 440, 550, 680 nm, no matrix | -8 | -2 | +1 | 0 | 0 |
| after white balance at 5500 K | +1 | +5 | +9 | +8 | +7 |
| after the film curve too | +1 | +6 | +9 | +9 | +8 |

So: not ozone, not the film curve, hardly the white balance. It is the colour of clean air between the orange horizon and the blue above. The old pictures looked green because they had thin haze and showed that zone in dim mid-grey, where the eye takes it for a cast. Remedies used: realistic fine and coarse haze, all later scatterings, the right bands, and exposure for the scene. No colour was adjusted by hand.

## 3. Truth, and how good it is

- `truth.py` (from `planet-atmospheres`): spectral Monte Carlo in spherical shells. EXACT up to noise, but for straight, unpolarised light.
- The harmonic solver is an independent method. At order 6 to 8 it agrees with the tracer to 1.5-3.5 % in open sky, near the noise. That tests both.
- **Polarisation** (`polar.py`, molecules only): leaving it out changes blue light by up to 8 % overhead and 15 % low opposite the star, red by 2 %. The colour change is under 0.3 units nearly everywhere, 0.9 at most. So it is left out of the cheap model. This agrees with Mishchenko et al. 1994 (over 10 %, ABSTRACT).
- **Refraction**: 33.3, 9.6 and 5.2 arc minutes at 0, 5 and 10 degrees; textbook 34, 9.9, 5.3 (PRIOR).
- **Ozone and blue twilight**: removing ozone turns the zenith at -3 degrees grey, as Lange et al. 2023 and Hulburt 1953 say (ABSTRACT).
- **Not compared with measured skies.** The data of Kider et al. 2014 and any twilight brightness series were out of reach. This is the largest gap in the brief's step 2.

## 4. The light solver

At each of 44 heights and 59 star angles the light field is held as A_lm, its moments with harmonics up to order N that are even about the star's plane: (N+1)(N+2)/2 numbers. Light sent along a direction is

    j = sum over particles c of  density_c sca_c  sum_l (2l+1) chi_cl  sum_m B_lm(direction) A_lm

chi_cl are the Legendre moments of the phase function. Order 2 is **exact** for molecules, whose phase function has only l = 0 and 2; the earlier three-number closure stopped at l = 1 and missed that. Each sweep carries light once through the whole sphere; Anderson mixing brings 6-9 sweeps for thin air, 16-20 for Titan and thick hydrogen. Venus settles only slowly, to 4e-5 of the whole after 160 sweeps, and is **not accurate at its ground** (section 7).

**Forward peak** (delta-M: f = chi at order N+1). The peak stays in the beam while solving. In the picture the full phase function is used, so the glow is right. Close to the star, light that left the beam is dimmed by 0.7 of the peak's depth, fading out over about 6.5 degrees. Those two constants are FITTED to the tracer on Earth and Mars; Titan and hydrogen were not used in the fit.

**A bug worth knowing.** Our first version let the peak count twice in the first sweep. Earth hid it (3 %); Mars showed it (11-32 % in open sky at orders 2 and 4). Any air model should be tested in dust, not only on Earth.

**Error against Monte Carlo**, rms %, open sky at star heights 40, 5, 0.5, -3 degrees, then within 10 degrees of the star (`compare.py methods worlds`, DERIVED, noise 1-4 %):

| Method | Numbers | Earth, open sky | Earth, near star | Mars, 40 and 5 deg | near | Titan | Hydrogen, 10 bar |
|---|---|---|---|---|---|---|---|
| scattered once | 0 | 34 37 46 49 | 20 10 31 28 | 55 43 | 39 10 | 100 100 | 85 92 |
| isotropic later light (Hillaire's closure) | 1 | 8 11 21 14 | 7 31 53 31 | 12 10 | 10 183 | 88 93 | 52 58 |
| earlier closure | 3 | 8 14 23 19 | 8 32 54 34 | 8 19 | 3 185 | 7 9 | 1 4 |
| order 1 | 3 | 3 4 7 11 | 3 8 12 6 | 17 34 | 12 20 | 5 14 | 6 3 |
| **order 2 (default)** | 6 | 2 2 3 4 | 3 1 4 5 | 9 21 | 6 26 | 4 6 | 7 3 |
| **order 4 (reference, dust)** | 15 | 2 2 3 4 | 4 2 4 3 | 3 7 | 5 16 | 4 6 | 7 3 |
| order 6 | 28 | 2 2 2 4 | 3 1 2 4 | 3 8 | 4 5 | 4 7 | 7 3 |

Orders 1 and 2 use half the peak, the others all of it. The first two rows of older methods run on the earlier 36-shell grid. For Titan and hydrogen a steady 4-7 % is left that more orders do not remove; for Titan finer steps remove part of it.

## 5. Colour bands

rms colour error x 1000 in uv, worst in brackets, over 225 views from day to -7 degrees (`compare.py bands`, DERIVED). The matrix is fitted on the two Earths; the other worlds are tests.

| Bands, nm | Earth | Mars | Smoke | 3000 K star |
|---|---|---|---|---|
| 440 550 680, best matrix | 7.7 (50) | 13 (42) | 5.7 (13) | 16 (62) |
| 451 561 627 | 4.7 (26) | 6.3 (20) | 3.3 (6) | 8.4 (37) |
| **429 473 561 627** | 1.0 (4.6) | 2.8 (11) | 1.1 (2.1) | 2.4 (9.2) |
| 429 451 517 561 605 649 | 0.2 (0.7) | 1.0 (5.0) | 0.1 (0.2) | 0.3 (0.8) |

Four is one `vec4f` table fetch, so it costs no more than three. For a very red star fit the matrix again; it is a least-squares solve on the CPU. Matrix, bands to X, Y, Z: [9.39 2.05 30.38 30.97], [-2.98 14.29 47.0 13.86], [33.8 38.3 1.01 0.04]. Bands hold W m^-2 sr^-1 um^-1.

## 6. Effects and where each comes from

| Effect | Cause in the model | Exact or approximate |
|---|---|---|
| Glow, warm horizon, blue ranges | haze and gas on one ray to the ground | tables: section 4 |
| Shafts, hill shadows | shadow-top height map for the star's two edges | exact on an 80 m grid; later light is not shadowed |
| Planet's shadow, pink band, blue hour | sunlight table with bending, thinning and the star's width; ozone | bending for one wavelength |
| Flattened sun, green rim | sight lines bent for each wavelength | exact for a still round atmosphere |
| Purple light | stratospheric acid layer, depth 0.005, or 0.05 after an eruption | sizes PRIOR |
| Rainbow, glory | Mie on real drop sizes: 0.32 mm and 8 um | exact for round drops, scattered once |
| 22-degree halo, sundogs, parhelic circle | rays through hexagonal prisms, turned at random or lying flat | geometric optics; mix of crystals is OURS |
| Valley fog | noise-topped layer, simple depth law for its inner light | crude |
| Glare | CIE-type law 10/t^3 + 5/t^2 at 4 % of the eye's strength, on everything | strength OURS |
| Camera | daylight balance 5500 K, exposure curve, 18 % deeper colour as film and cameras do | OURS; set `sat=1` for a plain record |

Check values that came out unasked: halo peak 22.0 degrees; bow at 138.7 degrees from the star (red); glory ring near 2.1 degrees from the antisolar point.

## 7. Other air

- **Mars**: blue glow close to the low sun, butterscotch by day, from dust alone. Dust 1.5 um (PRIOR).
- **Titan**: even golden haze, pale outer shell. Our record has haze depth 7.5 at 0.55 um; Huygens gives about 4.5 at 531 nm (ABSTRACT). **The record should be corrected**, which will change its fitted albedo.
- **Venus**: tan light under cloud. At the ground, star at 40 degrees, against the tracer (noise 12 % blue, 9 % green, 6 % red): with 44 heights blue is 53 % too dark, green 26 %, red right within 6 %; with 100 heights 37 %, 13 % and 4 %. So the ground picture is too orange, and thick air wants its own height grid. Light there bends more than the ground curves, so a level ray never leaves; the tracer of bent rays stops such rays. Brightness was not checked against Venera's 6,900-10,500 lux (ABSTRACT).
- **Ten-bar hydrogen world** (THEORETICAL): yellow sky, because the blue is scattered away on the long path; thick blue limb from space.
- **Red dwarf world**: to a daylight camera the sky is amber; to an eye used to that light it is a dull blue. Both are shown.
- **Comet**: 1/r^2 dust with the nucleus's shadow through it. No jets.

## 8. What we must build

Checked on this branch; paths under `photoreal/src/`. S is `shaders/photometric/`. Counts are for 3024x1890 = 5.7 M pixels. Nothing here was timed on a graphics card.

| Piece | Exists | Missing | Inputs, seed | Memory | Cost | Needed at | Depends on | Cheapest / better |
|---|---|---|---|---|---|---|---|---|
| Air tables on the CPU | reference solver `tools/objects/planet-air/src/air.rs` | a worker build (WASM), 4 bands | body record | order 2: 44 x 59 x 6 vec4f16 = 125 kB; sunlight 2 x 96 x 256 vec4f16 = 393 kB | about 2 s (order 2), 3.5 s (order 4) of four cores with 16 bands on this machine; bands are independent, so about a quarter for four; once per planet | over 1 px | record | order 1 / order 4 |
| Sky table | none | elevation x azimuth, redrawn as star or height moves | tables | 192 x 108 vec4f16 = 166 kB | 20,736 rays x about 50 steps = 1.0 M steps a frame | ground, flight | tables | half a frame late / each frame |
| Air in front of ground | light froxels `S/dust-volume-march.wgsl:71-117` | the same grid filled with planet air | tables, shadow map | 32 slices x 192 x 108 x 2 x 8 B = 10.6 MB | 0.66 M cells x 2 table reads; one read a pixel | ground to low orbit | depth | no shafts / epipolar lines |
| Limb from space | march `S/dust-volume-march.wgsl` | shells as a closed form, own step rule | tables | none | only pixels on the limb and disc: 35-60 steps | over 20 px | frames | 35 steps / 58 |
| Shadow-top map | none | sweep over height map when the star moves | land pages | 1024^2 x 2 x 2 B = 4 MB | 2 M cell updates a refresh, spread over frames; 1 read a step | ground | `planet-land` | one edge / two edges |
| Four bands | `Light` holds 3 | a fourth channel for planet light, matrix before exposure | star, record | - | nil | all | `Light` type | 451 561 627 / six bands |
| Phase functions | none | 1D table, angle x particle | record | 256 x 5 vec4f16 = 10 kB | one read per particle a pixel | all | - | two-lobe fit / table |
| Star disc and glare | glare `photometric/film/halation.ts`, `photometric/observe/psf.ts` | bent disc from a sight table; range up to 1.6e9 cd/m2 | tables | 256 x 1 | pixels of the disc | ground | exposure | bend the centre only / each band |
| Halo, bow, glory | none | tables made offline, blended into cloud and rain light | cloud type | 1D 8 kB each; flat plates 2D 360 x 360 | one read a cloud or rain sample | ground, flight | `planet-clouds` | halo ring only / plates |
| Light from below | none | the tables accept a second source at the ground | city map | as tables | one more table set | night | off by default | - |

**Cost of one view, by method** (steps x reads x numbers a step, four bands):

| Way | Work a pixel | Error, open sky / near a low star |
|---|---|---|
| A. March each pixel, order 4 | 55 steps x (2 sunlight reads + 4 x 15 numbers) | 2-4 % / 2-4 % |
| B. March each pixel, order 2, half the steps | 28 steps x (1 read + 4 x 6) | about 4 % / 5-9 % |
| **C. Sky table and froxels, order 2 (default)** | 2 reads a pixel, plus 1.7 M table steps a frame: about 0.3 steps a pixel | as B, plus table blur (not measured) |
| D. As C with Hillaire's closure | as C, with 1 number instead of 6 | 8-21 % / 7-53 % |

View steps against 4 times finer ones: 53 steps 1.0 % rms; half that 3.3 %; a quarter 6.6 %; an eighth 14 % (`compare.py steps`). An exponential-layer rule was tried in place of the straight one: better at half the steps (2.4 %), worse below, slower; dropped.

**Three settings.** Reference: A with 16 bands. Default: C. Cheap: C with a 96 x 54 sky table, 16 slices, no shafts, order 1. Default and cheap are designs: **only their light model and step counts were tested, not the tables themselves, in motion or at raised contrast.**

**Build order**: 1 tables on the CPU with four bands; 2 sky table and star disc with glare; 3 air froxels and limb march, one rule for both; 4 shadow-top map; 5 particle tables for cloud, rain, ice; 6 light from below.

**Interfaces.** `planet-clouds`: give cloud depth toward the star, take light and passage at a distance. `planet-land`: give height pages. `planet-aurora`: owns the night glow, for which a flat 1.6e-4 cd/m2 stands in here. `planet-kinds`: had not been pushed; records are Python presets.

## 9. Rounds

| Round | Worst faults seen | Done |
|---|---|---|
| 0, inherited | grey dull sky, dot of a sun, green cast, sharp horizon | - |
| 1 | peppered sea, black or white orbit views, ragged cirrus | waves as drawn trains plus a spread of slopes; metering without empty space |
| 2 | cloud decks from orbit, grey valley, clipped arc | baked weather map; exposure for each scene |
| 3 | overexposed Mars, banded comet shadow, Venus never finishing | exposure; finer steps; trapped rays |
| 4 | no glory, weak sun glare | right law for light turned back by thick cloud; stronger glare |
| 5 | Mars wrong by a third against the tracer; flat fog | peak counted once; fog as its own layer |
| 6 | night and backlit scenes blown out; neon blue-green in the twilight arc | fixed exposure; bright light spreads to neighbouring film layers |
| 7, full size | lit sea on the night side; straight edge on clouds at the day-night line | sea from orbit reflects its own sky; clouds pass smoothly from lit above to lit below |

## 10. Weak points

1. No real photograph or measured sky could be set beside ours in this session. Every "looks right" rests on descriptions and memory.
2. Haze sizes, ozone and solar tables are PRIOR.
3. Venus at its ground is too dark in blue by a third; Titan's haze depth disagrees with Huygens and it looks too pale from space.
4. Later light ignores mountains and clouds: valleys in shadow are a little too bright.
5. Ground, sea, cirrus and globe clouds are stand-ins, and show it near the eye.
6. Air is the same all round a planet; no haze plumes, city or desert sources.

**Downloads to ask for**: Kider et al. 2014 sky spectra (spectralskylight.github.io); Bruneton 2017 supplement; Lee's twilight chromaticities; ozone cross-sections (Serdyuchenko); TSIS-1 solar spectrum; OPAC haze tables; Wolff's Mars dust; NASA limb photographs; Curiosity sol 956 images. **Hosts to allow**: arxiv.org, ebruneton.github.io, science.nasa.gov, photojournal.jpl.nasa.gov, cgg.mff.cuni.cz.
