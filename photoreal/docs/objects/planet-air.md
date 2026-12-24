# Planet air: skies, haze, twilight and the limb

**Two passes.** Sections 1 to 10: how light is scattered in clear and evenly hazy air. Sections 11 to 19: air that differs from place to place, the edge measured, true shape, the fast way, what still gives it away. Where they disagree, the second holds.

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
3. Venus at its ground is too dark in blue by a third. (Titan's haze: corrected in section 12.)
4. Later light ignores mountains and clouds: valleys in shadow are a little too bright.
5. Ground, sea, cirrus and globe clouds are stand-ins, and show it near the eye.
6. Air is the same all round a planet; no haze plumes, city or desert sources. (Done: section 12.)

**Downloads to ask for**: Kider et al. 2014 sky spectra (spectralskylight.github.io); Bruneton 2017 supplement; Lee's twilight chromaticities; ozone cross-sections (Serdyuchenko); TSIS-1 solar spectrum; OPAC haze tables; Wolff's Mars dust; NASA limb photographs; Curiosity sol 956 images. **Hosts to allow**: arxiv.org, ebruneton.github.io, science.nasa.gov, photojournal.jpl.nasa.gov, cgg.mff.cuni.cz.

---

# Second pass: air that belongs to a place

23 Dec 2026, `cloud/planet-air-2`. Code: `photoreal/tools/objects/planet-air/edge/`. Pictures: `cloud/planet-air-2-images`. Sections 1 to 10 are the first pass and still hold for clear air, except where noted here. Labels as before. **Nothing is READ: every paper and picture site was refused again** (list in the review).

## 11. What was wrong, and the cause of each

| Owner's fault | Cause found | Cure |
|---|---|---|
| 1. thin, even, neon line, then black | wide views showed the edge a few pixels high; one haze for the whole planet; a toe in the film curve crushed the fading blue; the light above 65 km was wrong through rounding (below) | true profile, checked; softer toe; layers with causes; close views |
| 2. the same everywhere | one height profile per planet | one haze field per planet from climate and wind (section 12) |
| 3. a perfect ball | it was one | true flattening, terrain and cloud in the outline, bent sight lines (section 14) |
| 4. light does not spill | exposure by a meter that made every scene mid-grey | one exposure: a white card in full starlight; the same lens spread for everything |
| 5. pink and flat | **the camera balanced for daylight.** Daylight is greener than bare sunlight, so everything lit by the sun outside the air turned pink: the star's own light came out as 1.08 : 0.98 : 0.98. Also land pages whose soils send back too much blue (0.77 of green; dry grass and sand give near 0.55, PRIOR) | balance on the star's own light; blue of bare soil capped in this renderer only, reported to `planet-land` |
| 6. near ground | same haze at every height and place | the same field, read at the ground |

**A rounding fault worth knowing.** `1 - exp(-d)` with a fast exponential good to 1e-6 is all error once the air is thinner than that in a step. Above 65 km the edge stopped fading: at 99 km it was some 30 times too bright. A series for d < 0.002 cures it. Any shader that fades an edge to black needs the same.

## 12. The haze field (`haze.rs`, `worlds.rs`)

Four kinds of extinction on longitude x latitude x height, one volume per planet, the same for every view.

**How Earth's is made.** From each texel and eight levels, air is followed back six days through the winds of `planet-clouds`' simulation (its two stored days, then its oldest state held). On the way it takes up what the place gives and loses it:

| Kind | Given off by | Lost by | Global mean depth set to |
|---|---|---|---|
| droplets (sulphate, organic) | warm wet land, sea, a little everywhere | rain, 4.5 days | .052 |
| salt; also thin ice | sea, as wind^2.6 | rain, 1.6 days | .026 |
| dust | dry, unfrozen, sandy land, as wind cubed above 3.5 m/s; stirred up to 5 km | rain, 4 days | .036 |
| smoke | some 22 fires in the dry season's lands, by seed, lifted 1.5 to 4.5 km | rain, 5 days | .014 |

Means after GOCART and AeroCom shares (ABSTRACT); lifetimes PRIOR; source rules OURS. Then in height:
- mixed evenly under the inversion, densest and dampest just below it; the inversion's height follows the simulation's stability, and is highest over desert by day. Air over land is counted from the mean ground, so **valleys fill** and summits stand clear;
- droplets swell with the simulated humidity, so air behind fronts is clean and moist tropical air is milky;
- **sheets**: neighbouring levels hold air from places far apart, so what was a patch is cut by shear into thin layers. Nothing is painted on the edge;
- a veil of thin ice under the tropopause where that air is truly damp (near saturation); the tropopause follows the simulated warmth, 8 to 17 km, and dips at troughs;
- the acid layer of the stratosphere, higher over the tropics.

Depth over the planet: .045, .095 and .30 at 5, 50 and 95 %; 3 in the heart of a plume.

**A second, finer map.** With texels of 156 km plumes looked like smudges (round 2). A 2-D map of 1024 x 512, made by the same back-tracing at three levels with the clouds' wind threads for what is smaller, says how much more or less of each kind stands there. One more read; plumes gain streaks and sharp fronts.

**Shade.** A second volume holds the depth of each kind toward the star, made again when the star has moved half a degree. So hazy air shades itself and the ground, also through the day-night line.

**Later light.** The solver of section 4 is run for four cases, little and much haze over dark and bright ground, and blended by the haze and the brightness (cloud included) of the place. APPROXIMATE: light does not cross between a plume and clean air beside it.

**Other worlds**

| World | From | Theory? |
|---|---|---|
| Mars | the same back-tracing in simulated Martian wind; dust to 30-60 km by latitude; a storm lifted where the shot puts it, depth 8 over its middle and 13 at its heart, carried two days, its front steep and broken into rising plumes; detached dust at 52 km; ice belts | storm's place OURS |
| Titan | even haze to 80 km, scale height 64 km; gap near 460 km; detached layer near 510 km, sinking toward the poles; northern hood. Haze depth 4.5 (Huygens, ABSTRACT) and darker grains than the old record, to match the disc's measured albedo (PRIOR). This settles section 10's point 3 | wave pattern OURS |
| Venus | deck topped at 70 km, 64 at the poles, scale height 4.2 to 3 km; fine haze above, thicker at the poles; thin sheets at 84 and 90 km; the dark substance in a sideways Y | placing OURS |
| Hot hydrogen giant | silicate cloud where the jet leaves it cold; fine haze on top; its heat shines through the gaps | THEORETICAL |
| Thin-aired moon | 60 Pa of nitrogen; haze of depth .02 in sheets 7 km apart that lean and join, strongest over rough land, after Pluto | THEORETICAL |
| Ash world | Earth's field plus a volcano: ash drawn out by the wind at 11 and 19 km, and an older veil of 0.45 um acid drops in three sheets, 17 to 26 km | THEORETICAL |

## 13. The edge, measured

`limb.py` prints and draws brightness against the height of a ray's lowest point (`profile.png`).

**Against the spectral Monte Carlo** (straight rays, all orders, haze .08, star at 40 degrees; its noise in brackets):

| Height, km | 473 nm | 561 nm | 693 nm |
|---|---|---|---|
| 3 | +3 % (.3) | +3 % (.3) | +1 % (.3) |
| 14 | +3 % (.3) | +3 % (.4) | +3 % (.5) |
| 30 | +4 % (.8) | +4 % (.7) | +5 % (1.1) |
| 45 | +2 % (1.9) | +2 % (2.4) | 0 % (3.7) |
| 60 | -3 % (3.8) | -3 % (5.4) | +1 % (8) |

A steady 3 to 5 % too bright below 40 km, probably from blending the four solved cases.

**Shape**, against what the limb instruments report (ABSTRACT; no published table could be opened): nearly level below the knee, then a clean exponential. Ours: blue has fallen to half at 21 km, red at 12-13 km; from 40 to 80 km the light falls by e every 7.25 km; a dip near 600 nm from ozone; at 60 km 1/400 of the brightness at 5 km. There is no end: at 100 km a millionth of a white card is left.

**What makes one place differ from another.** In blue, almost nothing: clean air decides it. The haze, the ice veil and the acid layer show in green to red below 25 km (up to a factor of 2 there), and everywhere at twilight. So an edge drawn uneven in blue is wrong; the unevenness of real pictures is cloud tops, haze colour below the knee, and low light.

**Reflectance from straight above** (`edge patch`; star at 60 degrees, haze .08), pi L / E cos:

| | 429 | 473 | 561 | 605 | 649 nm | Remembered satellite values near 440, 550, 670 (PRIOR) |
|---|---|---|---|---|---|---|
| sea | .147 | .108 | .045 | .032 | .026 | .13-.15, .05, .025 |
| sand | .206 | .220 | .311 | .366 | .409 | .24, .33, .45 |
| forest | .120 | .092 | .074 | .054 | .045 | .10, .08, .04 |

**Night.** Five shells: oxygen green at 96.5 km (250 rayleigh overhead), sodium at 90, hydroxyl at 88, a grey-green continuum, oxygen red at 262 km. Heights as satellites give them (ABSTRACT for green and sodium), strengths PRIOR. Seen edge on they are some 50 times brighter than overhead, unasked. Waves of 40 to 500 km cross them. `planet-aurora` owns the final version.

## 14. Shape

- **Flattening.** Camera ray, star and planet are stretched along the axis until the planet is a ball, once per ray. Only the angle to the star is taken from the true directions. Costs one multiplication; the outline is exact (test), heights are wrong by the flattening itself: 0.3 % on Earth.
- **Bent sight lines from space.** Along a bent ray n r sin(angle) is constant, so a straight ray that reads the air at the height where n r matches has the right lowest point. One small table of height against height, no extra steps. It squeezes the lowest layers by about a quarter, as real layers at the edge are squeezed. Not used on Venus, where light can be trapped.
- **The star's disc** is read back through twice the bend at the ray's lowest point: it is flattened by the edge and its lower limb goes first.
- Terrain and cloud stand in the outline because rays meet them before the ball.

## 15. Cost

**The fast way from orbit** (`edge strip`). Air is a smooth function of two angles: height of the lowest point and turn round the planet's middle. So it is marched for one table along the visible edge (three quarters of its rows evenly over the lowest 36 km, the rest to 110 km) and one over the visible disc, light kept as its logarithm, and each pixel reads one of them at its own height. Counted, and checked against marching every pixel, by day (star at 42 degrees) and looking toward a star just over the edge:

| | Rays | Steps a frame | rms error, day | star on the edge |
|---|---|---|---|---|
| each pixel (reference) | 5.7 M | 322 M | - | - |
| tables 112 x 128 + 48 x 64, same haze read and steps | 17,400 | 1.6 M | .2 % | .5 % |
| **64 x 128 + 32 x 64 (default)** | 10,200 | **.93 M** | .4 % | about 1 % |
| the same, light field of order 2 | 10,200 | .93 M | 1.2 % | 17 % |
| cheap: 64 x 64 + 32 x 32, order 2, plain filtered haze, steps 1.7 times longer | 5,100 | .28 M | 1.0 % | 18 % |

So order 2 will do by day and at night; **with the star within some 15 degrees of the edge in view, order 4 is needed**. Only these two views were tested. Tables were not tested in motion.

**Reads** (default; four bands in one texel; a smooth read of a volume is four filtered fetches):

| Part | Work a frame | Reads each | Reads |
|---|---|---|---|
| haze volume 4, fine map 1, shade volume 4, gas 1, sunlight 1 | .93 M steps | 11 | 10 M |
| light field, order 2: 6 numbers x 4 cases, every 2.5 steps | .37 M | 24 | 9 M (22 M at order 4) |
| pixel: light and passage from a table | 5.7 M at most | 2 | 11 M |
| airglow, night only: closed form, 5 shells x 13 parts, along the edge table | 8,200 rays | 0 | - |
| **From orbit** | | | **30 M (43 M with the star on the edge)** |
| cheap, from orbit | .28 M steps | 5 + 10 | 16 M |
| ground or flight: air grid 192 x 108 x 32, plain filtered haze | .66 M cells | 5 + 10 | 10 M |
| its star shadow: mountain map and cloud map | .66 M | 2 | 1.3 M |
| sky table 192 x 108 x 24 steps | .5 M | 15 | 7.5 M |
| pixel | 5.7 M | 2 | 11 M |
| **At the ground** | | | **30 M** |
| cheap, at the ground: 16 slices, no shafts, sky table made every second frame | | | 20 M |

At 30 billion filtered reads a second, the figure `planet-clouds` assumes for an M3 class GPU (PRIOR), that is 1.0 ms from orbit, 1.4 ms with the star on the edge, 1.0 ms at the ground, and .5 to .7 ms cheap. **An estimate, not a timing**, good to a factor of three; the budget is 1.5 ms. The first things to cut if it is missed: remake a quarter of the table rows a frame, then the smooth haze read.

**Memory**: haze volume 256 x 128 x 44 x 4 bytes = 5.8 MB, its shade the same (or half size), fine map 1024 x 512 x 4 bytes = 2 MB, four light fields of 48 heights x 59 star heights x 15 numbers, 340 kB each, edge and disc tables under .2 MB, air grid 10.6 MB. About 26 MB.

**Making the field**: 30 s on four shared CPU cores for Earth, once per weather step, on the climate worker; it is a pure function of the stored winds, so it can be spread over frames. Shade: 1.5 s here, a compute pass of 1.4 M cells x 28 steps on a GPU.

## 16. What we must build (changes to section 8)

| Piece | Exists | Missing | Inputs, seed | Memory | Cost | Needed at | Depends on | Cheapest / better |
|---|---|---|---|---|---|---|---|---|
| Haze field | `edge/src/haze.rs`, native | a stage in the climate worker after the fine page | stored winds, land map, seed | 7.2 MB | above | planet over 20 px | `planet-clouds` climate | 128 x 64 x 32, no fine map / as here |
| Its shade | `Haze::light` | compute pass | field, star | 5.2 MB | above | same | field | one number for all kinds / four |
| Edge and disc tables | `paint.rs: strip` | compute pass and the lookup in the composite | field, camera | .2 MB | above | over 20 px, outside the air | field, tables of section 8 | 64 x 64 + 32 x 32 / 112 x 128 + 48 x 64 |
| Cloud under haze | - | light and passage at four heights in the disc table, for cloud tops | same | .1 MB | none extra: noted while marching | orbit | cloud shell | ground value scaled by pressure / four heights |
| Air grid by place | `S/dust-volume-march.wgsl:71-117` | fill from the field | field | 10.6 MB | above | ground, flight | field | - |
| Flattening, bent height | `paint.rs: Cam`, `march.rs: Airs::true_z` | two lines in the ray set-up; one 1-D table | record | 2 kB | none | always | frames | - |
| Star's white | `film.py: white` | balance from the star record, not a fixed 5500 K | record | - | none | always | exposure | - |

The haze volume is a field of the one march. No second tree and no separate renderer is needed.

## 17. Rounds

Sheets in `rounds/` on the images branch.

| Round | Worst faults seen | Done |
|---|---|---|
| 0, inherited | neon ring, ball, pink land | - |
| 1, small tests | sunlit cloud pink; edge never fading above 65 km; Titan pale green | star's own white; series for thin air; darker Titan haze |
| 2 | plumes as smooth smudges; far views lit from the wrong side; land mauve; globes cropped and dark; hot giant's star not over its hot side; hill in front of the camera | fine plume map; star counted at the camera; blue of soils capped; framing |
| 3 | Mars's storm of depth 36 with black sky inside it; storm plumes hatched at the edge; Venus olive and cut off at 100 km; sunrise drowned in glare; prints flat | storm thinned, light field no longer extrapolated; noise matched to the step; Venus's absorber and top; exposure for the sun; stronger curve |
| 4 | ash as a round smudge; land too orange; pink belt missing, because a thin ice veil lay nearly everywhere and low sunlight crosses hundreds of km of it; no shafts; sea hatched | narrower eruption, drawn out by the wind; soil cap eased; veil only in truly damp air; valley view toward the sun; looser waves |

It got worse twice: cutting soil blue to 0.56 of green turned land orange (now 0.64), and marching each cloudy pixel once left clouds speckled (now three or four times).

## 18. Target list

| Feature | Shown |
|---|---|
| Whitish band lowest, blue deepening and fading over tens of km, no end | yes, `earth-edge-close` |
| Thin separate haze layers | at twilight yes; by day faint, as measured profiles say |
| Cloud tops cutting the edge | yes, `earth-edge-sunrise`, `earth-edge-dusk` |
| Airglow: green, orange below, red above, waves | yes, `earth-edge-night` |
| Plumes from desert, fire, sea; clean air behind fronts | yes, `earth-globe`, `earth-edge-dust` |
| Higher tropopause over the tropics | in the field; hard to see |
| True flattening; squeezed low layers; sun bent and flattened | yes; too small on Earth to notice |
| Light spilling from the bright side | yes, by the lens spread alone |
| Land and sea in believable colour | sea yes; land still a little red |
| Distance haze by height and weather, hazy valleys | yes, `earth-10km`, `earth-ground` |
| Shafts through cloud and past ridges | past ridges yes, `earth-shafts`; through gaps in cloud the code is there, no picture shows it |
| Valley fog joining the haze | yes, `earth-valley` |
| Shadow of the planet and pink belt | yes, `earth-belt` |
| Mars, Titan, Venus, hot giant, thin-aired moon, ash world | yes |

## 19. What still gives it away

In order of how soon a careful eye finds it:

1. **Coasts and snow edges from far off are jagged**, and bare land is one flat brick or tan: the land's coarse pages hold too little, and soils send back too much blue and red. Air cannot hide it.
2. **Clouds from 400 km**: closed cells look like cracked mud, and small heaps have rings round them. They are used as they are.
3. **Titan is mustard rather than orange from inside**, and from 10 km neither Titan nor Venus shows ground: right for Venus in visible light, doubtful for Titan, where Huygens saw it.
4. **Haze sheets by day are fainter than in many photographs.** The profiles agree with physics, but no measured profile could be laid over ours; pictures are often processed.
5. The hot giant and Venus are smooth: they have no simulated weather, only written patterns, stored at 150 to 650 km a texel.
6. Mars's storm: plumes are one family of noise with one look; no dust streets, no lightning, no arcs at the front.
7. The clear sky round a low sun leans teal (`earth-low-sun`). Section 2 found the same green in the full spectrum of clean air; more haze would hide it.
8. Fog and dust have a little grain at their edges at full size.
9. Far shadows of mountains and clouds end at the edge of their maps: a faint line on the sea in `earth-10km-dusk`.
10. Later light does not cross from bright cloud into clean air beside it, and thick haze is solved to depth 4 on Mars; deeper dust uses that case.
11. The airglow's strength and waves are PRIOR and OURS.
12. No photograph could be set beside any picture. Every "looks right" rests on published numbers, captions and memory.

**The next pass should**: lay the profile over OSIRIS or SCIAMACHY radiances; put real photographs beside `earth-edge-close`, `earth-edge-dusk` and `mars-edge`; move the tables to WGSL and time them; test them in motion; feed Titan and Venus from a simulated wind.

**Downloads to ask for** (hosts to allow): arxiv.org, agupubs.onlinelibrary.wiley.com, acp and amt.copernicus.org, science.nasa.gov, eol.jsc.nasa.gov, photojournal.jpl.nasa.gov, odin-osiris.usask.ca (measured limb radiance by height: the one table that would settle section 13), ntrs.nasa.gov, sebh.github.io, ebruneton.github.io.
