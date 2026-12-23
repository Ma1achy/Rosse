# Discs and planetary systems: what they look like, one record per system, and what to build (23 Dec 2026)

Builds on [star-planet-formation.md](star-planet-formation.md) ("the notes"). Code: `photoreal/tools/objects/discs-systems/`. Pictures: branch `cloud/discs-systems-images`. **Newest pictures, costs and faults: section 9.**

**Labels.** READ in full text; ABSTRACT; SECONDHAND (a search extract, or a paper quoting another); DERIVED or measured here; OURS (a choice we made); PRIOR (memory). **No paper could be opened in this session**: arxiv.org is blocked by the environment. New numbers are therefore ABSTRACT or SECONDHAND at best; "READ in the notes" means the earlier job read them.

**Main points**
1. A whole system is one function of (star mass, [Fe/H], age, 64-bit key). It costs about 1 ms in Python, needs no history and can be asked for any age in any order.
2. It matches most published planet counts, the two sizes of small planet and the slope of the gap between them. It shows too many double and triple transits, by about half (section 3).
3. A disc needs no simulation and no brick: a density formula, one table of dust columns from the star, one very small table of scattered light, and 20 to 40 well-placed samples per ray.
4. Light scattered more than once is a third of the visible light. It cannot be left out, but a 30 x 20 table carries it.
5. Only 1 % of the dust should be small grains. With 10 % the scattering surface sits far too high, discs look like fog and stars vanish behind them.

## 1. What is really there

### Young discs

| Feature | Measured | Source |
|---|---|---|
| Rings and gaps | in 62 discs known; the commonest pattern. Spirals in 22, crescents in 13 | PP7 review, Bae et al. (2210.13314), SECONDHAND |
| Who has them | under 50 % of discs below about 0.01 Msun, over 80 % above | same |
| Ring widths, spacings, contrast | 5-155 au, mostly under 10 au wide | READ in the notes |
| Gap cut by a planet | depth 1/(1 + 0.04 K), K = q^2 h^-5 / alpha, for K up to 1e4; width 0.41 q^1/2 h^-3/4 alpha^-1/4 of its orbit | Kanagawa et al. (1505.04482, 1609.02706), SECONDHAND, two sources agree |
| Low-viscosity change to that depth | K = 3.93 q^2.3 h^-6.14 alpha^-0.66 | Pichierri et al. 2023, SECONDHAND, **not used** |
| Spiral arms | shape from Rafikov 2002; heavy planets open the pitch beyond it and add a second inner arm | Zhu et al. (1507.03599), Bae & Zhu (1811.09628), SECONDHAND |
| Scattering surface | 16.2 au (r/100 au)^1.22 at 1.65 um | READ in the notes |
| Large grains | a few au high at 100 au against about 10 for the gas, in at least 3 edge-on discs | Villenave et al. (2008.06518), ABSTRACT |
| CO layer | 12CO z/r above 0.3, 13CO and C18O about 0.2 (a second paper says under 0.1 for C18O) | Law et al. (2109.06217), SECONDHAND |
| Opaque millimetre rings look thin | scattering with albedo about 0.9 hides mass by 3 to 30 times | Zhu et al. (1904.02127), SECONDHAND |
| Millimetre opacity | 0.5-2 cm2/g for largest grain 0.1-1 mm; albedo 0.6-0.95 | papers using Birnstiel et al. (1812.04043), SECONDHAND |
| Moon-forming disc, PDS 70 c | under 1.2 au (a third of the Hill radius); 0.007 Mearth if 1 mm grains, 0.031 if 1 um; may vary by 42 % | Benisty et al. (2108.07123), ABSTRACT |
| Round a double star | cavity 2-5 separations; GG Tau: pair 35 au apart, ring about 190-260 au, three shadows, streamers | 2008.08008, 1906.11582, 2005.09037, SECONDHAND |
| Outbursts | about 2 mag for FU Ori types (up to 6 READ in the notes); fade 10-50 yr; every 112 (74-180) thousand years in Class II | SECONDHAND |

### Dusty old discs

| Feature | Measured | Source |
|---|---|---|
| Thickness | H/r 0.003 to 0.2, median 0.02 in 13 belts; an older set of 24 gives inclinations of 1-20 degrees. **Methods disagree by up to ten times** | ARKS III (2601.12128), REASONS (2501.09058), SECONDHAND |
| Smallest thickness for dust | full width about 0.04 +- 0.02 of r | SECONDHAND |
| How many show | 17 % of old Sun-like stars | ABSTRACT in the notes |
| Zodiacal cloud | smooth fan, three asteroid bands, a ring near 1 au; T = 286 K r^-0.467 | Kelsall et al. (astro-ph/9806250), SECONDHAND; fan shape constants PRIOR |

### Planets

| Fact | Value | Source |
|---|---|---|
| Per star, 0.5-16 Rearth, under 400 d | F 0.89 (+.23 -.16), G 1.67 (+.21 -.16), K 2.56 (+.29 -.24) | Kunimoto & Matthews (2004.05296), SECONDHAND |
| The same from another team | F 1.05, G 1.26, K 1.61 | 2308.00103, SECONDHAND |
| M dwarfs, 1-4 Rearth, under 200 d | 2.5 +- 0.2; under 50 d: 0.56 at 1-1.5, 0.46 at 1.5-2 | Dressing & Charbonneau (1501.01623), ABSTRACT |
| Two sizes | peaks about 1.3 and 2.4 Rearth, gap 1.5-2.0, at least 2 times fewer | Fulton et al. (1703.10375), ABSTRACT, peaks SECONDHAND |
| Gap moves | R ~ P^(-0.10 +- 0.03); ~ Mstar^(0.15 +- 0.04) | Petigura et al. (2201.10020), 2507.07181, ABSTRACT |
| Larger ones by star mass | 2.1 to 2.6 Rearth from 0.5 to 1.4 Msun; no change with metals or after 1 Gyr | Petigura et al., ABSTRACT |
| Giants | 14 per 100 stars at 2-8 au, 9 at 8-32 au | ABSTRACT in the notes |
| Hot Jupiters | 0.4-1 % of Sun-like stars | SECONDHAND |
| Inner small with outer giant | 41 % against 17.6 % for all stars; reverse 42 % against 27.6 %; only 1.7 sigma. The notes quote 90 % for the reverse: **disputed** | Rosenthal et al. (2112.03399), SECONDHAND |
| Far small planets | 0.35 super-Earths per star on Jupiter-like orbits | Zang et al. 2025 (2504.20158), ABSTRACT |
| Rocky, habitable zone | 0.37-0.60 per star, errors nearly as large | Bryson et al. (2010.14812), SECONDHAND |
| Spacing | 93 % of neighbours at least 10 mutual Hill radii apart; stability time climbs steeply to about 9 | Weiss et al. (1706.06204), Obertas et al. (1703.08426), SECONDHAND |
| Near resonance | 70 +- 15 % under 100 Myr, 24 +- 8 % to 1 Gyr, 15 +- 2 % after | Dai et al. (2406.06885), ABSTRACT |
| Eccentricity | warm Jupiters Beta(1.00, 2.79); 0.3 for lone small planets, 0.04 in families | 2510.02591, 1807.00549, SECONDHAND |
| Mass and radius | R ~ M^0.27 to about 4 Mearth, M^0.67 to 127, then M^-0.06 | Mueller et al. (2311.12593), SECONDHAND |
| Giants' heavy elements | 57.9 Mearth (M/MJ)^0.61 | Thorngren et al. (1511.07854), SECONDHAND |
| Moons of giants | total 1e-4 of the planet: Jupiter 2.1e-4, Saturn 2.5e-4 | Canup & Ward 2006, SECONDHAND |
| Rocky spins | any direction; about 0.7 of break-up before moons and tides brake them | Kokubo & Genda 2010, SECONDHAND |
| Giant companions' spins | 5-20 % of break-up | 2010.07315, SECONDHAND |
| Second stars | planets at 15 % of the usual rate for pairs 10 au apart, normal beyond 200 au; about 10 % of tight pairs have a planet over 6 Rearth | Moe & Kratter (1912.01699), Armstrong et al. (1404.5617), SECONDHAND |

### By wavelength

- **Visible, near infrared:** starlight off small grains high above the disc. Near side brightest; dark lane edge-on; dust reddens the lane's edges.
- **Middle infrared (10-30 um):** warm skin and inner rim. The model covers it, **no sheet drawn**.
- **Millimetre:** sharp flat rings of sand near 20 K; edge-on a thin line, no lane.
- **CO lines:** two warm surfaces with a cold middle; one velocity at a time gives butterfly shapes.
- **Ultraviolet, X-ray, gamma, centimetre:** the star, its flares and its jet, not the disc (PRIOR). The disc only absorbs. Star job and `cloud/pillars`.

## 2. How others draw them

| Who | Method | Cost reported | Take or avoid |
|---|---|---|---|
| Research codes: MCFOST, RADMC-3D, TORUS | photon packets on a grid, then ray tracing | 1e4 to 1e8 packets; temperatures agree within 10 % (benchmark 0903.1231) or 3 % (exoALMA VII). No times found | the truth we copy in method |
| RadJAX (2509.03623) | line ray tracing on a GPU, for fitting | none found | same line physics as `lines.py` |
| DTU thesis, reflection nebulae | photon map blurred into a light volume by 3D FFT, then ray marched, real time | not found | close cousin: scattered light is smooth, so store it coarsely |
| SpaceEngine | one ray-marched shader for many nebula types, suggested for circumstellar discs (blog, 2017); rings and accretion discs also marched, called very heavy for the GPU | no numbers | we found no released protoplanetary disc |
| Game clouds (1609.05344) | few steps, jitter, blending over time | not in the extract | jitter fits us |

No real-time renderer of these discs with a description of its light transport was found. That is a limit of the search, not proof there is none.

**What procedural versions usually get wrong:** a flat glowing plate; discs lit from inside instead of from the star over a flared surface; the same thickness at every wavelength; evenly spaced equal grooves; spirals that wind the wrong way or do not turn with a planet; warps without shadows; a disc round every star; planets drawn at random, with no link between size, orbit, neighbours and age.

## 3. The generator

### Inputs, key, streams

`System = f(star mass, [Fe/H], age, key, companion)`. The key is 64 bits: hash of the star's own frame and cell address, never its position. Every random number is `pcg4d(key low, key high, stream << 20 | index, draw >> 2)[draw & 3]`: 32-bit integer arithmetic only, so WGSL gives the same words. Known answer: `test_hash_known_words`. **Stream numbers are never reused or renumbered**, so adding a draw does not change old systems.

| Stream | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Use | layout | giants | inner | outer | make-up | orbit | spin | moons | rings (free) | belts | disc | outbursts, chain | air | embryos | gaps | crescents |

### Order of drawing

1. Giants: chance rises as 10^(1.7 [Fe/H]) and with star mass; broken power law in distance.
2. A tight inner family or a loose rocky one; the tight one is likelier with a giant at 1-10 au.
3. Neptune-class planets beyond the snow line, mostly outside the giants.
4. Spacing rule (8 mutual Hill radii, 6.5 beside a giant), then a check with the largest eccentricity that secular theory will ever produce.
5. Make-up. **The size gap is not drawn: it follows** from core mass, envelope mass and a stripping limit in starlight.
6. Moons, rings, spin, belts, disc.

Youth is a path to that end state (`at`): growth, inward drift, last mergers, resonant chains that break near 110 Myr, envelopes lost between 10 Myr and 3 Gyr, belts that grind down, planets swallowed by the dying star.

**Budget.** The birth disc holds at least twice the solids of the finished planets (OURS). Planets plus dust never exceed it (tested). The star's infrared excess must be debited from the star: a disc catches about 10-20 % of the light.

### The record other jobs read

Little-endian; `f32` unless noted; angles in radians. Reference frame of a system: its invariable plane, z along its spin; the frame's rotation in the galaxy is one quaternion on the system.

**System, 64 B**

| Offset | Field | Unit |
|---|---|---|
| 0 | key | u64 |
| 8, 12, 16 | star mass now, [Fe/H], age | Msun, dex, Myr |
| 20, 24, 28 | luminosity, radius, temperature | Lsun, Rsun, K |
| 32 | accretion light | Lsun |
| 36, 40 | disc lifetime, birth dust | Myr, Mearth |
| 44, 48, 52 | first planet / count, first belt / count, disc index | u32 (24 + 8 bits); disc -1 = none |
| 56, 60 | layout and star phase, companion index | u32 |

**Planet, 128 B**

| Offset | Field | Unit |
|---|---|---|
| 0 | kind (8 bits), flags (locked, resonant, embryo), index | u32 |
| 4, 8 | mass, transit radius | Mearth, Rearth |
| 12, 16, 20, 24 | iron, silicate, water, hydrogen-helium | mass fractions, sum 1 |
| 28 | heavy elements in the envelope | fraction |
| 32, 36, 40, 44, 48 | a, e, inclination, node, pericentre from node | au, rad |
| 52 | Hill radius at pericentre | au |
| 56, 64 | phase, turns per tick | u64, turns x 2^64; a tick is 1/16 s |
| 72, 80 | spin phase, spin per tick | u64 |
| 88, 92 | tilt from the orbit's pole, azimuth of tilt | rad |
| 96, 100 | flattening, J2 | |
| 104, 108, 112 | absorbed-light temperature, own-heat temperature, Bond albedo | K, K |
| 116 | surface pressure; 0 = none or no surface | bar |
| 120 | main gases, up to four 8-bit ids | u32 |
| 124 | first moon (24 bits), count (7), ring (1) | u32 |

Density, period, starlight and gravity follow from these and are not stored. The Python names match (`system.Planet`); it keeps `radius`, `density`, `flux` and `period` for convenience, and spin phase is not in it yet.

**Moon, 64 B:** mass, radius (km), water, a (km), e, inclination (from the planet's equator), node, pericentre; phase and rate (u64); tidal heat (W/m2); origin (disc, impact, captured). **Ring, 16 B:** inner and outer radius (km), normal optical depth, ice share. **Belt, 64 B:** radius, width, H/r, inclination, node, e, pericentre, optical depth, dust mass, ice share, halo, clump strength and its planet. **Disc, 256 B:** 20 numbers of `system.Disc`, 10 gaps of 16 B at half precision, 3 wakes, 1 crescent, 2 planet discs.

A system with 8 planets and 20 moons is 2.6 kB. Surfaces and air take seeds from `child(stream, index)`; they must not read the system key directly.

### Tests against surveys (12,000 stars a class)

| | F | G | K | M | Published |
|---|---|---|---|---|---|
| 0.5-16 Rearth, under 400 d | 1.39 | 1.93 | 2.50 | | 0.89, 1.67, 2.56 (or 1.05, 1.26, 1.61) |
| 1-4 Rearth, under 200 d | | | | 2.27 | 2.5 |
| 1-1.5 / 1.5-2 Rearth, under 50 d | | | | 0.71 / **0.22** | 0.56 / 0.46 |
| Giants 2-8 au / 8-32 au | .21 / .11 | .16 / .07 | .11 / .05 | .04 / .01 | .14 / .09, mixed stars |
| Hot giants | .8 % | .6 % | .4 % | .2 % | 0.4-1 % |
| Outer giant, given an inner small planet / all | .43 / .28 | .34 / .23 | .25 / .17 | | .41 / .18 |
| Rocky, habitable zone | .12 | .28 | .45 | .31 | .37-.60, wide errors |

- Size peaks 1.31 and 2.61 Rearth, gap at 1.78, about 4 times fewer there. Slope -0.10.
- Transits seen, 1 : 2 : 3 : 4 planets = 1 : **.33** : **.11** : .03 against Kepler's 1 : .21 : .07 : .03 (1637, 346, 119, 43 systems, SECONDHAND). Our transit filter is simple.
- Near resonance 62 %, 20 %, 19 % at 50, 500, 5000 Myr, against 70, 24, 15.
- **Stability:** 96 of 97 systems last 100,000 inner orbits in our own integrator. The survivor rate over Gyr is not tested.
- **The Solar System is an ordinary draw:** at least three light inner planets, none inside 0.25 au, with a Jupiter at 3-8 au, comes about once in 170 G stars; with a second giant and an ice giant too, about once in 4,000 (6 cases).
- Interiors: eight solid bodies within 4.5 %, four giants within 8 %.

## 4. Orbits and time

- **Position** is Kepler's problem in closed form: starter plus two Halley steps, error below 5e-14 for e up to 0.97. In `f32` do it on the CPU and send offsets.
- **Phase** is integer: `phase0 + rate x ticks` in 64-bit turns, wrapping exactly. The integer rate *defines* the period, so nothing is lost after 1e12 turns, and time runs backwards as well. As `f64` radians the same phase is wrong by about 1e-3 after 5 Gyr. WGSL needs two u32 and a 64-bit multiply (about 12 operations).
- **Slow change** of e, pericentre, node and tilt: sums of N turning vectors (Laplace-Lagrange with general relativity), solved once per system. Jupiter and Saturn agree with our integrator within 0.01 in e. Resonant wobbles and close encounters are left out.
- **Near a body** use that body's frame. A moon at 1 au in system-frame `f32` moves in 9 km steps (READ in the notes); in the planet's frame at 4e5 km, 0.03 km.
- **Transits, eclipses, shadows:** time of alignment is closed form; light lost uses circular discs and limb darkening (error under 1e-7 in simple cases); umbra, penumbra and ring-shaped eclipses in one formula for round bodies. Flattened bodies, air and rings as light blockers belong to the other jobs.
- **Two clocks:** ages in Myr choose *which* system; ticks move bodies within it. At play speeds above about a tenth of an orbit per frame, draw the orbit as an arc of its mean light.
- **Patterns:** wakes and clumps turn rigidly with their planet, so they never wind up. Turbulent texture must be drawn as patches that live a few orbits and fade in pairs (as `cloud/disc-volume` plans); our sheets are single instants.

## 5. The disc: structure and light

`field.dens(point)` returns small and large grains separately. Surface density is a power law with exponential edge, times gaps, wakes, crescent; Gaussian in height; a tilt that depends on radius gives warps. A strongly tilted centre is **torn** from the outer disc: a smooth warp fills every angle between and shades a whole half, a torn one gives the two narrow shadow lanes that are seen. Envelopes use the falling-gas solution of Ulrich with cavities cut out.

`transfer.py` is the truth: Monte Carlo for dust temperature and multiple scattering, a direct march for the rest.

| Check | Result |
|---|---|
| Mie sphere, x = 10, n = 1.5 | 2.8820, the known value |
| 1.25 mm opacity, albedo | 2.8 cm2/g, 0.89 (published 0.5-2 or 2.0; 0.6-0.95): **ours is about 40 % high** |
| Light conserved with pure scattering | within 1 % |
| Rendered light against escaping packets, 3 angles | 0-7 % on the fine grid or in moderate discs; up to 13 % in heavy discs on a coarse one |
| Scattering surface at 100 au, 15-110 Mearth | 12-22 au required, 16-20 found (16.2 measured) |
| Thin dust temperature against quadrature | within 4 % |
| Slab formula for scattered millimetre light | 2 to 17 % low, worst at albedo 0.95 and depth 1 |

**HH 30, the hardest test, is only half passed** (`hh30.py`). Separation of the two bright cups at 0.6, 1.6 and 4.4 um: measured 0.88, 0.57, 0.42 arcsec (READ in the notes); a disc of 100 Mearth, 130 au, 5 % small grains gives 1.14, 0.64, 0.30. Size and order are right, the change with wavelength is too steep, and our millimetre line is 0.10 against 0.22 arcsec thick. Two grain sizes are too few: real surfaces also hold grains of a few microns. **Add a third population (about 1-10 um, settled slightly)** before trusting colours beyond 2 um.

**Two methods worth keeping**
- *Scattered light as one lobe.* Store mean light J and flux H per cell. Treat them as a Henyey-Greenstein lobe of sharpness |H|/J; scattering it with parameter g gives exactly a lobe of sharpness g |H|/J. Always positive, light conserved, 4 numbers a cell. The usual J + 3 g H form goes negative and added up to 25 %.
- *Read logs.* Columns and J fall exponentially into the disc. Interpolating their logarithms removes a 4-7 % error.

**Measured work** (`cost.py`; samples per ray that meets the disc, error median / worst 5 %)

| Step setting | Face-on | 52 deg | 80 deg | 89.3 deg |
|---|---|---|---|---|
| 0.5, visible | 34: 1.3 / 4 % | 39: .5 / 1 % | 43: .1 / 0 % | 44: .1 / 0 % |
| 1.0, visible | 18: **20 / 39 %** | 20: 3.2 / 13 % | 22: .5 / 3 % | 22: .3 / 1 % |
| 2.0, 1.25 mm | 21: 1.7 / 5 % | 23: .3 / 1 % | 27: 0 / 0 % | 27: .1 / 1 % |

| Scattered-light table | 60 x 40 | 30 x 20 | 18 x 12 | none |
|---|---|---|---|---|
| Error, median / worst 5 % | .6 / 2 % | 2.8 / 5 % | 4.1 / 11 % | **46 / 55 %** |

**Closed-form temperature.** Midplane 88 K L^1/4 r^-0.41, skin 300 K L^1/4 r^-0.37 (r in au), blended between 1.2 and 4.4 scale heights. Median within 1 % at the midplane and 1-8 % in the skin, but up to 36 % low between 1 and 3 scale heights beyond 10 au. The 150 K r^-1/2 midplane in the notes ran 27-54 % hotter than Monte Carlo. Heating by accretion is not included.

## 6. What we must build

Counts are arithmetic operations, estimated from the formulas, **not timings**. "px" means pixels the object covers.

| Piece | In our code already | Missing | Inputs, seed | Memory | Cost | Needed at | Depends on | Cheapest that looks right / better |
|---|---|---|---|---|---|---|---|---|
| 1. System record | stars from hashed cells with light and age (`camera-starfield.ts:1109`, `:1249`); hash (`volume/lattice.ts:62`) | the generator in TypeScript; star mass; the 64-bit key | cell address, star index | 2.6 kB a system | about 1e5 per system, on the CPU, once | within about 5 pc; stars alone beyond | star record (`cloud/stars-close`) | this generator / better M dwarfs |
| 2. Birth of stars | `associationClock` starts at full assembly; weight 0 at age 0 (`star-clusters.ts:30`) | embedded phase, a birth time per star | cluster id | 0 | none per frame | all | | as in the notes, still the first gain |
| 3. System and body frames | on `cloud/nested-frames`: `rosse-core/frames.ts` (universe > galaxy > system > body); **not on this branch** | create a system frame from a record | record | 200 B a frame | none | inside a system | | required |
| 4. Orbits and phase | `stellarTimeMyr` only, in Myr (`types.ts:136`) | integer ticks; positions, secular terms on the CPU | record, ticks | 16 B a body | about 200 per body per frame, 20 N for slow terms | inside a system | 1, 3 | fixed ellipses / secular |
| 5. Planets as points | up to 256 exact bright points (`generated/abi.ts:21`) | phase-dependent light, dimming in eclipse | record | 0 | 100 per body | body under 3 px | 1, 4 | Lambert phase / planet jobs' curve |
| 6. Disc primitive | 96 B primitives in the one tree (`volume/layout.ts:59`, `prims.ts:15`), kinds 1-4 (`layout.ts:62`); samples at primitives already (`vt-sample.wgsl:678`) | kind 5, "disc", pointing to 256 B in `vt_tables` | disc record | 96 + 256 B | density 150-400 a sample (25 per gap near the point) | disc over 1 px | 3 | no noise, 4 gaps / wakes, warp, texture |
| 7. Sample placement | the sheet step limits to a share of layer height (`dust-volume-march.wgsl:444`) | the same rule for the disc's own flared height, taking over inside its bounds | 6 | 0 | 40 a step | over 1 px | 6 | setting 0.5, jittered: 34-44 samples / 0.25 |
| 8. Starlight in the disc | light volume for the galaxy (`dust-volume-march.wgsl:154`), far too coarse here | table of log dust columns from the star | 6 | 128 x 64 x 2 at 16 bit = 32 kB; with warp or wakes x 64 azimuths = 2 MB | built once: 1.6e4 cells x 3 samples (1e6 with azimuth); 1 read a sample | over 3 px | 6 | round table plus a formula for the tilted shadow / full table |
| 9. Scattered light | one factor for multiple scattering (`layout.ts:80`) | 30 x 20 x 4 table | 6, 8 | 14 kB (4 channels x 3 bands, 16 bit) | 1 to 3 reads a sample. Building: light passes over 600 cells, 16 directions, 6 rounds: about 1e7, spread over frames | over 10 px | 8 | shared table by (optical depth, H/r, albedo) / own solve |
| 10. Dust heat | dust glow in infrared from starlight in the galaxy (`layout.ts:82`) | closed-form temperature and the slab formula | 6 | 0 | 60 a sample | infrared and millimetre views | 6 | closed form / table from a Monte Carlo bake |
| 11. Large grains as a sheet | none | one plane crossing when their height is under a pixel | 6 | 0 | 100 per px | millimetre views | 6 | sheet / march |
| 12. Disc to point | stars fade by size | add the disc's band light to the star's point; take it from the star | 6, 9 | 12 B a star | 10 a star | under 1-3 px | 6 | constant share (10-20 %) by angle / table |
| 13. Envelope and cavity | cavity primitive (`prims.ts:22`), not falling gas | 2D table of the infall shape | record | 64 x 64 at 16 bit = 8 kB, shared by all | 1 read + 30 a sample | Class 0-I within about 100 pc | 6-9 | table / same |
| 14. Belts and zodiacal dust | none | torus and fan primitives, thin light only | belt record | 64 B | 24-48 samples x 120 | belt over 3 px; fan when inside a system | 3, 6 | 8 samples at the plane crossing + 16 / 48 |
| 15. CO and other lines | nebular lines only (`physics/gas/lines.ts`) | velocity along the ray, level populations | 6 | 0 | 150 a sample a channel | radio instrument views | 6, 10 | one summed band / channels |
| 16. Outbursts | none | event slots on accretion light | key, age | 0 | 100 a star on the CPU | all: whole cavities brighten | 1, 2 | |
| 17. Planet's own disc | none | second, small copy of 6 lit by planet and star | record | 256 B | as 6, few px | within about 100 au | 6 | ellipsoid / copy |

**One octree, one march.** The disc is a primitive with its own sample rule. No second tree, no bricks, no new pass. Hard planets need the surface pass that `cloud/stars-close` already asks for.

**Load.** One disc filling a 3024 x 1890 view is 5.7 million rays x 40 samples x about 300 operations: 7e10 per frame. **That is too much for 8 ms on an M3 by this count.** It must be drawn at half resolution or less in each direction with samples spread over frames (4 to 8 times less), noise only where a pixel resolves it, and gaps tested by radius first. Then about 1e10 remain, still to be measured. Discs under a tenth of the view are not a problem. Only one can fill the view.

**Build order**
1. Record in TypeScript with the known-answer test and the population tests (1). No picture changes; every planet job can start.
2. Birth clock and outbursts on point stars (2, 16).
3. System frames, integer time, planets as points (3, 4, 5).
4. Disc primitive with placed samples, star columns and light table, round discs only (6-9, 12). Check against `transfer.py`, then measure on a real GPU.
5. Belts and zodiacal dust (14).
6. Heat and the millimetre sheet (10, 11).
7. Wakes, warps, crescents, envelopes (8 with azimuth, 13).
8. Planet discs, lines (17, 15).

## 7. Exact, approximate, weakest

- **Exact:** phase, Kepler positions, alignment times, mass budget, Mie spheres, single scattering, vertical columns, infall streamlines.
- **Approximate, error stated:** everything in the check tables above.
- **Round pairs of stars** light comes from one central point; streamers are not modelled.
- **Weakest:**
  1. No paper opened: the constants marked PRIOR (interior curves, envelope fit, stability limits, optical constants of large grains) need checking against their sources.
  2. Too many multi-transit systems; too few 1.5-2 Rearth planets round M dwarfs; F stars 1.5 times too rich.
  3. Air, albedo and surface pressure are placeholders for the atmosphere job.
  4. Gap, wake and crescent profiles are drawn shapes, not solved flow.
  5. Migration and mergers are smooth paths to a drawn end, not dynamics.
  6. The disc's cost is not measured on any GPU.
  7. Edge-on lanes shrink too fast from visible to 4.4 um (HH 30, section 5).

## 8. Downloads to ask for

| Item | Why |
|---|---|
| Allow arxiv.org, ar5iv.labs.arxiv.org | turns the labels above into READ |
| Kunimoto & Matthews 2020 and Dressing & Charbonneau 2015 rate tables | bin by bin instead of totals |
| NASA Exoplanet Archive, confirmed planets with mass and radius | direct check of section 3 |
| `dsharp_opac` optical constants | replace our mixture table (`dust.py`) |
| REASONS and ARKS belt tables | belt sizes and thickness |
| DSHARP radial profiles | gap depths |

## 9. Third pass: `planet-discs-3` (23 Dec 2026)

Code: `photoreal/tools/objects/planet-discs-3/`. Pictures: branch `cloud/planet-discs-3-images`. The second pass and its sources are in [planet-disc-rendering-review.md](planet-disc-rendering-review.md). **No paper page or photograph could be opened** (arXiv and journal hosts are blocked in this environment), so everything new here is SECONDHAND, from search extracts. Comparisons with photographs are from memory (PRIOR), not side by side.

### What was wrong, and the cause

| Fault | Cause | Cure |
|---|---|---|
| Jet like a light tube | a painted Gaussian column with noise along it | the solved flow of `../jets-2`, unchanged and shared (below) |
| Grooves of a gramophone record | sheared noise wound for 2.6 radians, plus ring noise at a fixed spacing | billows sheared for 1.1 radians at most; no ring noise at all. Rings, arms and crescents now come only from a solved flow or from ice fronts |
| Then: bricks in the outer disc | noise cells lying along radius and azimuth | the noise lives in a turned 3D space, so cells follow neither; turned again at every octave |
| Gap like a white bowl | the gap was full of dust (0.1-0.9 optical depths per au), and the inner disc kept its light off the wall | dust held back at the wall, so star and wall see each other; wall eaten into by the billows; streams kept from the flow |
| Brown fog over the surface | far too little dust (a few optical depths through the disc), so there was no surface to see | about 10 times more dust in a thinner layer: the light now stops where the gas is steep, in 1-2 au instead of 3-4 |

The numbers in section 6 for grid sizes are replaced by the ones below.

### What the search gave

| Fact | Value | Source | Used for |
|---|---|---|---|
| Rings | gaps from a few to tens of au wide, at any radius; gap to ring from nearly equal to a few percent; spirals in 3 of 18, crescents in few | DSHARP II (1812.04041) | unequal gaps, few of them |
| PDS 70 | planets at 22 and 34 au, sand ring at 74 au, thin inner disc inside 18 au; stream-like arm to planet c | 2108.07123, 2506.11709, 2403.04855 | the `giants` system, scaled by 1.3 |
| Two shadows | inner disc of HD 143006 tilted by 39 +- 4 degrees; narrow lanes | 1809.01082 and a later interferometry paper | `broken` |
| Companion | HD 100453: M dwarf at about 120 au, disc cut at 42-48 au, two nearly equal arms | 1510.02212, 1512.04949 | `companion` |
| Dust trap | gas varies by about 2 round the ring, sand by more than 100 | 1306.1768 and follow-ups | `vortex` |
| Late infall | makes both two-armed and ragged spirals | 2603.03442, 2102.08781 | `infall` |
| Gaps by wavelength | shallower in scattered light than in heat; the wall's puffed top makes a narrow bright ring | 1411.6063, 1608.05123 | check of `bands` |
| HH 30 | sand no higher than about 1 au at 100 au; grains to 3 um fully mixed; knots at 121 km/s | 2412.07523 | layers, jet speed |
| HH 30 jet | knots form near 100 au, move at 100-300 km/s, path wiggles | astro-ph/0701587 | jet set-up |
| Evaporating discs | front a few disc radii out, round on the lit side, tail straight away from the hot star | astro-ph/9908018, astro-ph/9704256 | `proplyd.py` |
| Cloud passes in games | 2-3 ms for a whole pass, quarter of the pixels each frame | 1609.05344; two theses, 2024 and 2026 | speed goal is reasonable |

### Systems by cause

| Name | Cause | In starlight | In sand |
|---|---|---|---|
| `giants` | two planets of 1.8 and 2.5 Jupiters | one wide gap crossed by streams, ragged lit wall | broken ring |
| `vortex` | a gap edge that rolled up | nearly even ring | one bright crescent |
| `snow` | ice fronts at three radii (shapes OURS) | three unequal rings, smooth | the same rings, sharper |
| `companion` | star of 0.22 of the mass, solved flow | cut, lopsided disc with a pulled-out arm | two arms |
| `infall` | clumps landing, tails from outside | open ragged spiral, tail crossing it | faint arms |
| `heavy` | own weight, solved flow | several thick arms | the same arms |
| `broken` | inner disc tipped by 68 degrees | two shadows, each half lit differently | ring, untouched by shadow |
| `main` | three light planets | two unequal gaps, wakes | several rings |

New flows: `flows.py` (`giants` 36 orbits, `companion` 9, `vortex` 60; 320 x 640 cells; 10-50 minutes each on one busy core). They are on the images branch under `flow/`; copy them to `cache/`.

### The jet, shared

`jetrun.sh` runs the young-star scene of `../jets-2` as it stands. That flow keeps its shape while length x density is constant, so one unit is read as 10 au and 1e4 per cm3 instead of 100 au and 1e3. This is exact for the flow and its cooling. `light.jet` joins the two sides and sets the total line light (3e-4 Lsun inside 300 au, PRIOR). It carries hydrogen, [S II] with [O I], and [O III]. **Approximate:** the column is squeezed near the star, because the solver cannot hold a throat narrower than about 8 au; light is kept (tested). The wide slow wind is a separate faint hollow cone, not solved.

### One disc in every band

Visible, near-infrared and warm-dust pictures are the same march through the same grid; only opacities, star colour and heat change. The sand is drawn from the sand map of the *same* flow or the same ice fronts. So a gap seen in one band is the same gap in the other, and where they differ the physics differs.

### Surroundings

- **Young system:** falling envelope, cavity cut by the outflow, streamers, parent cloud in front of the star field (`views.py young`).
- **Evaporating disc (`proplyd.py`):** front at 2.4 disc radii, tail straight away from the hot star, hydrogen and oxygen light outside the front, dark dusty flow and opaque disc inside, neighbours whose tails all point away from the same star, glowing wall behind. **Approximate:** closed-form shape, n ~ r^-2 outside the front, colours of lines PRIOR.

### Speed: where the time goes, what is baked

**No graphics card was used. Everything below is counted, or an estimate and marked so.**

`baked.py` does on the processor what a shader would do. The whole disc is baked once into two star-centred 3D textures: (A) density of two grain sizes and their columns to the star; (B) light scattered many times, on a coarse grid. Marching then evaluates no noise, no flow map and no shadow ray. Error is rms over the frame against the same march with 640 steps and the full texture, so it does not include the error of the grid or of the coarse light table against the truth.

| Steps matched to the layer: setting | Samples a pixel at 20 / 60 / 86 degrees | Error, % rms | Worst 5 % of pixels |
|---|---|---|---|
| 20 | 4 / 7 / 7 | 12 / 4.5 / 4.5 | 26 / 9 / 7 % |
| 32 | 7 / 12 / 11 | 5.3 / 1.9 / 3.2 | 11 / 3 / 4 % |
| **48 (default)** | 10 / 18 / 16 | 2.5 / 0.9 / 2.9 | 4 / 1 / 2 % |
| 80 | 17 / 30 / 27 | 1.0 / 0.4 / 2.8 | 1.5 / 0.5 / 2 % |
| even steps, 48 | 28 / 31 / 42 | **40 / 21 / 5** | 76 / 38 / 6 % |

| Texture A | Memory (4 x 16 bit) | Error at 20 / 60 / 86 degrees, % rms |
|---|---|---|
| 288 x 144 x 512 | 162 MB | 0.9 / 0.5 / 3.0 |
| **288 x 72 x 256** | 40 MB | 4.7 / 3.7 / 4.2 |
| 192 x 72 x 256 | 27 MB | 5.2 / 3.9 / 4.2 |
| 192 x 48 x 128 | 9 MB | 13 / 10 / 8 |

| Texture B | Error at 20 / 60 / 86 degrees, % rms |
|---|---|
| 64 x 36 x 32 (the full table; edge-on this is the floor of the test) | 0.1 / 0.05 / 3.0 |
| 32 x 18 x 16 | 7 / 5 / 4 |
| left out | **33 / 21 / 23** |

- Curves: `cost.png`. Edge-on the error stops at about 2.8 % in a small share of pixels; more steps do not cure it. Runs with different jitter disagree there too, so it is noise, but its cause was not found.
- Stepping back at the surface wins a little per step but costs 20-60 % more samples. Matched steps with a slightly higher setting are the better buy.
- **Steps matched to the height of the layer matter most:** at about 30 samples the error is more than ten times smaller than with even steps seen from above, and half as large edge-on.

**One sample** is two 3D reads and about 120 operations: 3 exponentials for the reddened starlight, 4 to read back stored logarithms, 6 scattering lobes, 3 for the ray. By this count (by hand) the lobes and exponentials are about two thirds of the arithmetic.

**Estimate for a full view, 3024 x 1890 (not a timing):** 5.7 million rays x 18 samples x 120 operations = 1.2e10 operations and 2e8 filtered 3D reads a frame. If a laptop chip of about 3.5e12 operations a second reaches a third of its peak, that is about 10 ms at full resolution: **over the 3 to 5 ms goal**. Half-size rays with the engine's jitter and running mean bring it to about 3 ms, inside it. Texture reads may be the real limit and must be measured first.

**What is baked, and when**

| Thing | Changes when | Cost |
|---|---|---|
| Flow maps, jet volume | never: shipped as data | none at run time |
| Texture A, 5.3 million cells | the disc turns, or the eye comes close | about 900 operations a cell, 5e9 once; spread over 60 frames, 8e7 a frame |
| Texture B | with A | 7e4 cells, a small solve spread over frames |
| Fine wedge near the eye | the eye moves by a tenth of its distance | our pictures use 9e7 to 1.3e8 cells, far too many for a game; 192 x 96 x 256 (5e6 cells, 36 MB) is a guess, **not tried** |
| Jet | knots move about 1 au a week at 200 km/s: at normal play still | one more 3D read, only inside its box |

### What we must build: changes to section 6

| Piece | In our code already | New here | Memory | Needed at |
|---|---|---|---|---|
| Two-level star-centred texture (rows 7, 8) | none on this branch | whole disc plus fine wedge, same layout, blended at the edge (`disc.py`, `build_wedge`, `read_wedge`) | 40 MB, and about 36 MB near only (untried size) | wedge inside about 200 au |
| Billows (row 4 of the review) | none | `puffs`: turned noise, faded at the cell size | 0 | in the bake only |
| Ice fronts | none | `front`: three radii, the same for dust and sand | 0 | everywhere |
| Shared jet | `../jets-2` | one volume for all young stars, scaled by one number; mirrored and turned by seed | 45 MB at rgba8, or its smaller setting | disc over 100 px |
| Planet's own disc | none | closed form, with its shadow | 0 | within about 100 au |
| Evaporating disc | none | closed form, thin glowing skin | 0 | cluster scale; one ellipse when under 20 px |

**Build order:** matched steps and texture A with a round disc; texture B; flow maps; billows; wedge; jet; planet's disc; evaporating disc.

### Checks

`python -m pytest -q test_discs.py` (9 tests): columns only grow outward; billows do not wind up, jump, or make rings; wedge agrees with the whole grid within 8 %; jet light equals what it was given and survives the squeeze; thin dust scatters the light it should within 6 %; a planet's disc is flat and a third of its Hill radius; the front closes and points away from the hot star.

### Rounds

| Round | Worst faults | Change |
|---|---|---|
| 1 | noise cells visible as chequers; planets too bright by about 40 | domes instead of plain noise; accretion light about 1.5e-5 Lsun |
| 2 | surface and gap are fog | more dust, thinner layer |
| 3 | gap view still fog, wall unlit | measured the depth on a probe grid, cleared the inside, ragged wall |
| 4 | bricks in the outer disc | turned 3D noise |
| 5 | radial streaks like a zoom blur; speckle | half the billow height; octaves end at the cell size |
| 6 | light planets still make fine grooves; young system flat | wakes smoothed; denser envelope; larger jet for it |

### What still gives it away

1. **Radial streaks from above.** Real discs show a few broad shadows; ours still has many thin ones, worst in `vortex` and `main`.
2. **Speckle on the tipped inner disc** (`broken`): the grid is coarse near the poles. Finer latitudes did not cure it.
3. **The shadow edge in `broken` is ruled.** Real ones are soft: the star has size and the inner disc is ragged.
4. **The companion's second arm hardly shows in starlight**, though it is clear in sand. HD 100453 has two nearly equal arms.
5. **Hydrogen pink is one flat colour** over the slow outflow; real ones change along their length.
6. **Close views have nothing finer than about 0.15 au**, so the nearest cloud looks soft. Drawing finer noise while marching was stopped after ten minutes on one picture, so its look was never judged.
7. **Thin arcs** in the outer disc of `giants` are wakes from the flow solver, too even.
8. **The nebula behind the evaporating disc** is flat paper, and its neighbours look like copies of one shape.
9. **Everything stands still.** Knots, billows and shadows can move in the code, but no moving system was drawn in this pass.
10. **A planet's own disc is evenly beige** outside its bright core, with little relief.
11. **The flight is 960 x 600**, not 1600 wide: it took about 80 minutes at that size (the last frames 50 s each on 4 cores). Its jet ends too squarely at the bottom of the first second, where the solved box ends.
12. **No side-by-side with a photograph**, for want of network access.

**Next pass:** fewer and broader shadows (tie them to the inner rim, not the billows); a soft-edged shadow; a WGSL kernel of `short` timed on a real laptop; a clip with time running.
**Network access that would help:** arxiv.org, ar5iv.labs.arxiv.org, aanda.org, and the picture sites of ESA, ESO and NASA.

## Sources

Numbers in brackets are arXiv identifiers. Beyond those above: 2008.08008 (cavities, Hirsh et al. 2020), 1504.02917 (truncation), 1006.3485 (inner rims), 2301.04617 (scattering curves of discs), 2003.02290 and 1908.05833 (whether "peas in a pod" is real: **disputed**), 2501.07976 and 2007.06573 (wide giants: 5.8 % of FGK and 23 % of BA stars at 5-300 au), 2509.20428 (newer giant metal relation), 2508.05734 (small planets by star type). SpaceEngine: spaceengine.org/news/blog170628, blog210611, blog220830. None of the held-out galaxies was used; no galaxy enters this work at all.
