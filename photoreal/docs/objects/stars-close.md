# Stars you can fly up to

23 Dec 2026. Reference code: `photoreal/tools/objects/stars-close/`. Pictures: branch `cloud/stars-close-images`.

**Newer pictures:** how these stars are drawn so that they glow, with a marched atmosphere, is in `stars-look.md`.

**Labels.** READ: full text opened. ABSTRACT: search text attributed to the paper itself. SECONDHAND: another source quotes it. CODE: seen in a published package that cites the paper. DERIVED: our arithmetic or test. PRIOR: from memory. OURS: a choice or fit of our own. **arXiv and most journal sites were refused by this session's network, so nothing is READ.** Numbers marked PRIOR or SECONDHAND need one look at the paper before they are frozen into the shader.

**Main result.** One generator takes mass, age, metallicity, spin and seed, and gives surface and corona in bands from ultraviolet to infrared, plus H-alpha, extreme ultraviolet, X-ray and millimetre pictures. Eleven kinds come from the same surface function; two more add a wind integral and one a dust integral. Every pattern is a closed function of time. A single procedural magnetic field, divergence-free in closed form, places the spots, bends the loops, stands up the prominences, shapes the streamers and winds the solar wind.

**Main problem found.** The renderer does not know what star a point is. A point star carries the spectrum of a whole *stellar population* (section 1). Joining onto it exactly is easy; the light joined onto is wrong by up to a factor of 3 in the infrared for a giant and 10 for a young star. The right fix is to give points real star spectra and debit the difference from the unresolved light.

## 1. The light a point star has today, and how to join it

- A star record holds red luminosity (1e6 Lsun in SDSS r), population age and metallicity. `compileBandLut` (`src/photometric/spectra.ts:507`) turns age and metallicity into three band fluxes per unit red light. `tile-cull-count.wgsl:295-331` multiplies by luminosity and inverse square; line 306-314 adds a hot or cool tilt for the brighter diffuse stars.
- Catalogue stars get their colour by choosing an age (`src/photometric/scene/solar-neighbourhood.ts:55`) and, beyond g - r = 0.87, by fake extinction (`colourDepth`, line 79).
- Our Python copy (`join.py`) reproduces `compileBandLut` to 1.4 % at worst over six filters, all ages and metallicities (DERIVED; `point_light.json` holds the renderer's own numbers). The remainder is its native-resolution filter integration, which the copy does not repeat.

**The join, exact in every band.** Let P be the point's flux in a band and D the disc integral of the star's own surface. Multiply the surface radiance by q = P/D for that band. The total is then P at every size. q is one number per band per star, worked out when the star is promoted.

**What q has to absorb.** Best single star of the same red light and g - r colour (DERIVED):

| Record | Matched star | q near-UV | u | g | r | i | Euclid H |
|---|---|---|---|---|---|---|---|
| 1 Lsun, 10 Gyr | 5240 K, 1.25 Rsun | 2.0 | 1.5 | 0.98 | 0.99 | 1.13 | 2.2 |
| 0.003 Lsun, 10 Gyr | 4886 K, 0.086 Rsun (no such star) | 4.0 | 1.6 | 0.98 | 0.99 | 1.07 | 1.5 |
| 100 Lsun, 10 Gyr | 5621 K, 10.3 Rsun | 1.3 | 1.6 | 1.10 | 0.99 | 1.17 | 2.8 |
| 10 Lsun, 1 Gyr | 6466 K, 2.5 Rsun | 4.6 | 0.87 | 0.95 | 0.99 | 1.10 | 2.3 |
| 1e4 Lsun, 10 Myr | 7980 K, 55 Rsun | 31 | 1.8 | 0.99 | 1.00 | 1.6 | 10 |
| 1e5 Lsun, 3 Myr | 30,200 K, 48 Rsun | 1.06 | 0.96 | 1.00 | 1.00 | 1.01 | 1.2 |

A population is a hot part plus a cool part, so no single star fits it away from g and r. Faint records are worst: a 0.003 Lsun star should be a 3300 K dwarf, but today it is painted the colour of an old galaxy.

**Fix, in order.** (a) Use q now: exact light, approximate colour. (b) Give each star record a temperature, gravity and metallicity from `evolve.py`, and add a star block to the band table: 24 temperatures x 3 gravities x 2 metallicities x one vec4 = 2.3 kB per band set. (c) Debit: unresolved light of a cell = population light minus the sum of its resolved stars, per band. Then q = 1 to within the table error, and the galaxy's total colour does not change. The debit can go negative in a band if the drawn stars are bluer than their population allows; draw the stars from the population's own mass function to prevent it.

**Point to disc.** Below 1 pixel diameter all light stays in the point; between 1 and 3 pixels it moves over with a smoothstep; above 3 pixels all is disc. The disc in this range is smooth limb darkening times edge coverage. Measured error of the total with 16 sub-rays and no correction: under 1.4 % (DERIVED, sheet `curves`). On the GPU use closed-form edge coverage or divide by the drawn sum. Detail (granules, spots) fades in by its own size against the pixel, each about a zero mean, so it carries no light with it.

**Closest approach today** is limited by `nearClip`, floored at 1.5e-4 scene units (`src/photometric/renderer.ts:1473`), which is 0.7 parsec in the Milky Way (4.7 kpc a unit). Positions are 32-bit kiloparsec-scale floats with one origin residue (`splat-types.wgsl:106`). A solar radius is 2.3e-11 kpc. Nothing here can be drawn without the nested frames.

## 2. Surface rules

| Property | Rule used | Basis |
|---|---|---|
| Granule size | log10(A/Mm) = 1.3210 log T - 1.0970 log g + 0.0306, +-0.036 dex | Trampedach et al. 2013 (1303.1780), SECONDHAND. Sun 1.33 Mm. Gives 1.26e11 m for pi1 Gruis; measured 1.2e11 m (Paladini et al. 2018, ABSTRACT). A strong check far outside the fit |
| Granule contrast | rms % = 15 + 40 log(T/5772) - 1.6 (log g - 4.44), 1 to 24 | OURS, a plane through: Sun 15, red giant tip 18, 2800 K dwarf 1.1 (Ludwig et al. 2002), SECONDHAND |
| Granule life | 7 min x (gsun/g) x sqrt(T/Tsun) | 7 min PRIOR; scaling as 1/nu_max, SECONDHAND; fails for the smallest dwarfs (2602.08978, ABSTRACT). Gives 0.3 yr for a supergiant; R Doradus shows about a month (Vlemmings et al. 2024, ABSTRACT), so it may be 3-4 times slow there |
| Supergranules | 30 Mm on the Sun (1005.5376, SECONDHAND), one day; same ratio to granules elsewhere | ratio OURS |
| Metallicity | granules about 30 % smaller at the lowest metallicity | Magic et al. 2013 (1302.2621), ABSTRACT; **not yet in the code** |
| Who convects | dwarfs below about 8300 K, giants below 7000, white dwarfs below 14,000 | PRIOR and ABSTRACT mixed |
| Hot stars | weak 1.2 % patches, 0.12 radius | OURS; iron-bump convection |
| Limb darkening | from our own atmospheres, by band | see below |
| Spot temperature | T_u = -3.58e-5 T^2 + 0.801 T + 666.5 | Herbst et al. 2021 (2011.03761), SECONDHAND. A later paper disputes its signs; the alternatives agree within the 220 K scatter |
| Penumbra | 46 % of the umbral deficit | Sun 4100 and 5000 K, SECONDHAND |
| Umbra over spot area | 0.16 | Hathaway 2013, penumbra/umbra 5.5, ABSTRACT |
| Umbra edge | vertical field 0.72 of the peak, penumbra 0.25, peak 3000 G | thresholds OURS, chosen to give the 0.16 |
| Spotted fraction | 0.25 below Ro = 0.21 (Cao & Pinsonneault 2022, 2209.10549, ABSTRACT); falls as Ro^-2.25 | slope OURS, set so the Sun gets 0.15 % |
| Rossby number | period / 12.3 d x sqrt(L) | Reiners et al. 2022 (2204.00342), SECONDHAND |
| Latitudes | drift from 28 to 6 degrees through the cycle; poleward for periods under about 4 days | Hathaway 2011, SECONDHAND; Isik et al. 2018 (1810.06728): polar spots at 8 x solar spin, ABSTRACT |
| Tilt of pairs | 32 degrees x sin(latitude) | Stenflo & Kosovichev 2012, SECONDHAND |
| Differential rotation | Sun: 14.71 - 2.40 s^2 - 1.79 s^4 deg/day | Snodgrass & Ulrich 1990, SECONDHAND. Scaling to other stars is contested; we keep the solar shear, less for slow stars |
| Cycle length | 11 yr x sqrt(P/25.4 d) | OURS. Published laws disagree; do not trust it |
| Gravity darkening | flux = g_eff (tan V / tan theta)^2 | Espinosa Lara & Rieutord 2011, equations PRIOR, checked: Achernar T ratio 0.742 against 0.740 measured (Domiciano de Souza et al. 2014, SECONDHAND) |

**Atmospheres** (`atmosphere.py`). Hydrostatic, local equilibrium, our own opacities: H-minus (John 1988, PRIOR), hydrogen and ionised helium, scattering, smooth curves for metal lines, TiO, water, methane, sodium, potassium, hydrogen pairs and a silicate cloud. A star takes about 60 ms (measured, one CPU core, NumPy).
- Solar limb darkening against the Neckel 2005 fit (SECONDHAND): within 0.045 from 0.5 to 1.0 micron and 0.065 at 0.45, always too dark at the edge.
- Before scaling, the integrated flux misses sigma T^4 by 3-4 % for hot stars, 13 % for the Sun and 21-27 % for cool ones. It is then scaled to be exact, so shape errors remain, not total light.
- B - V of 2900, 5772 and 9800 K dwarfs comes out within 0.35 mag of known types (PRIOR); V - I within 0.2 for the hotter two but about 0.9 mag too blue at 2900 K. L dwarfs are red and T dwarfs blue in J - K, as observed.
- Molecular curves are ours, tuned to those colours. **They are the first thing to replace** with published spectra.

Quadratic limb-darkening terms u1/u2 (DERIVED):

| T, log g | B | V | I | K |
|---|---|---|---|---|
| 3300, 5 | .82/.01 | .41/.24 | .26/.25 | .33/.16 |
| 4500, 4.6 | 1.20/-.43 | 1.06/-.35 | .62/-.07 | .10/.34 |
| 5772, 4.44 | .81/.03 | .51/.21 | .33/.21 | .08/.24 |
| 9800, 4 | .33/.31 | .27/.23 | .17/.15 | .07/.05 |
| 40,000, 4 | .10/.11 | .08/.08 | .05/.05 | .02/.01 |

**Energy.** Mean sigma T^4 over the surface is L at all times. Light blocked by spots is given to the quiet surface, in closed form from the spot areas. A pattern with zero mean in total flux is not zero-mean in one band, because band light curves upward with temperature; a second-order term takes that out. For a supergiant it is a 4.7 % correction in V and none in K; what remains is 1.3 % in V and 0.3 % in K (DERIVED).

## 3. Magnetic field

`field.py`. Potential field from the surface to 2.5 radii (the usual source surface, SECONDHAND), Parker spiral beyond.

- **Below the source surface:** a dipole plus pairs of point sources of opposite sign buried under the surface, one pair per active region. Each source q at radius r0 has an image -q Rss/r0 at Rss^2/r0. Then the potential is constant on the source surface and the field there is exactly radial. This is the textbook image charge, and replaces the usual spherical-harmonic sum.
- **Above:** B_r falls as 1/r^2 from its value at the footpoint, turned by the angle Omega (r - Rss)/v; B_phi = -B_r Omega r sin(theta)/v (with r measured from the source surface). Divergence is zero identically.
- **Spots from the field.** A source at depth d gives a vertical field (1 + rho^2/d^2)^-1.5 of its peak. Umbra and penumbra are two contours of it, so depth and strength follow from spot area. The same sources feed the loops.
- **Loops without tracing.** For one pair the field is grad(alpha) x grad(beta), with alpha = cos t1 - cos t2 (the two angles at the poles) and beta the angle round the axis. Any function of (alpha, beta) is constant along field lines. A strand is a cell of noise in those two numbers. Exact for the pair alone; median misalignment with the full field near a large region is under 6 degrees (tested).
- **Time.** Pairs are born in hashed 30-day slots with a fixed identity, grow, shear with the surface and fade. Any date can be asked for directly.
- **Cost:** 4 x 15 operations per pair per point below the source surface. Bake B_r on the source surface into a 128 x 256 map once per update (32,768 points; about 50 million operations for 26 pairs); above it every query is one lookup.
- **Tests:** divergence below 2e-4 of the gradient from the surface to 215 radii (limited by differencing); net flux below 0.2 %; field radial and continuous at the source surface; spiral angle right at 1 au.
- **Left out:** currents. No twist, so no sigmoids or true flux ropes. A curl of any vector can be added without breaking zero divergence.

## 4. Above the surface

| Layer | Model | Basis |
|---|---|---|
| Spicules | cells in position angle at the limb, 7 layers, 5-minute lives, top at 38 scale heights (about 6-7 Mm on the Sun) | heights 4-8 Mm, 150-400 s, 15-40 km/s (type I); 50-150 s, 30-110 km/s (type II): Pereira et al. 2012 (1208.4404), ABSTRACT. Number and width OURS |
| Prominences | bent sheet over the sign-change line of a pair; absorbs on the disc, scatters beyond the limb | 30-110 Mm long, threads about 210 km, SECONDHAND; brightness 5.5 % of the continuum OURS |
| Loops | T = 1400 (pL)^(1/3); heating 9.8e4 p^(7/6) L^(-5/6) | Rosner et al. 1978, SECONDHAND. Heat per area follows B/L (Schrijver et al. 2004: B^1.0+-0.3 L^-1.0+-0.5, SECONDHAND). Strand temperature spread OURS |
| Bands | 30.4 nm log T 4.75, 17.1 nm 5.9, 19.3 nm 6.18, 21.1 nm 6.28, 9.4 nm 6.85, soft X-ray 6.75 wide | centres SECONDHAND, widths OURS |
| Scattered corona | n = 1e8 (0.036 r^-1.5 + 1.55 r^-6 + 2.99 r^-16) | SECONDHAND. Gives 1.7e-6 of the disc at 1.1 radii and 2.5e-8 at 2 (DERIVED) |
| Streamers | density follows the zero line of B_r on the source surface | OURS |
| Dust corona | 2.2e-9 x (r/4)^-2.25 of the disc | slope Koutchmy & Lamy 1985, SECONDHAND; level PRIOR |
| X-ray output | Lx/Lbol = 10^-3.13, falling as Ro^-2.7 beyond 0.13 | Wright et al. 2011 (1109.4634), SECONDHAND. **Our Ro uses another turnover time**; the Sun still lands at 1.6e27 erg/s |
| Corona temperature | 0.11 MK x Fx^0.26 | Johnstone & Guedel 2015 (1505.00643), ABSTRACT |
| Stars with none | A stars; giants past the dividing line cut by 20 to 10,000 | cuts OURS. Arcturus 5e-11 of its light (1808.06092, ABSTRACT) |
| O stars | 10^-6.91 of the light, from wind shocks | 1212.4235, SECONDHAND |
| Flares | Davenport et al. 2014 curve; energy index -1.8; length ~ E^0.39 | CODE; Maehara et al. 2015 (1504.00074), ABSTRACT. Flare light 0.3 x X-ray light, OURS, to give an active M dwarf about 18 a day (GJ 1243: Hawley et al. 2014, DERIVED) |
| Flare light | 9000-14,000 K at peak | Kowalski et al. 2013, SECONDHAND |
| Ejections | front, cavity and core in scattered light | 300-500 km/s, 47-61 degrees, 0.5-6 a day, minimum to maximum, SECONDHAND |
| Radio | millimetre: about 6500-7500 K disc, bright limb | 7700 K at 115 GHz SECONDHAND. Metre waves exceed 1e6 K, ABSTRACT: **not drawn** |
| Gamma rays | quiet disc and flares: a faint point source is enough | halo 6.8e-7 /cm2/s above 100 MeV within 20 degrees (1104.2093, ABSTRACT) |

Absolute X-ray surface brightness is **not** tied to Lx yet: the shapes and temperatures follow it, the integral does not.

## 5. Kinds

| Kind | What differs | Sizes and temperatures |
|---|---|---|
| M dwarf | TiO bands; granules 0.2 Mm, 1-4 % contrast; up to a quarter spotted; constant flares | 3300 K |
| Sun-like | everything in sections 2-4 | |
| A | almost blank; oblate and bright-poled when fast. One in ten magnetic (OURS), with patches | Altair 6860/8450 K, Vega about 7900/10,150 K, SECONDHAND/ABSTRACT |
| O, B | blank, weak limb darkening; wind seen in ultraviolet and X-rays | winds: Vink et al. 2001, CODE |
| Wolf-Rayet | no surface: the edge is the wind's. Emission lines (**not modelled**) carry the visible colour | hydrostatic about 1 Rsun and 1.3e5 K; mass loss 10^(-13.6 + 1.63 log L), attributed to Nugis & Lamers 2000, SECONDHAND, conflicting versions seen |
| Red giant | thousands of cells | |
| Red supergiant | a few hundred cells plus larger plumes; lopsided light | 3440-3815 K, up to 1500 Rsun (Levesque et al. 2005, ABSTRACT); Betelgeuse 44.3 mas with two bright spots (Haubois et al. 2009, ABSTRACT) |
| AGB | dust forms where grains reach 1100 K (silicate) or 1500 K (carbon), PRIOR; spiral shells from a companion | wind about 15 km/s; CW Leo shells 800-1000 yr apart (Cernicharo et al. 2015, ABSTRACT) |
| Luminous blue variable | dense slow wind; swells to about 8000 K in outburst (outburst **not modelled**) | quiet 14,000-35,000 K (Smith et al. 2004, ABSTRACT) |
| White dwarf | plain hot disc; granules under a kilometre below 14,000 K | R = 0.0114 sqrt((M/1.44)^-2/3 - (M/1.44)^2/3), SECONDHAND |
| Brown dwarf | cloud bands, strongest near 1250 K; deep red to the eye | L ~ M^2.6 t^-1.3 (Burrows & Liebert 1993), SECONDHAND, prefactors PRIOR. 0.2-1.5 % light changes in L, 0.8-4.6 % in T dwarfs (Metchev et al. 2015, ABSTRACT) |
| Protostar | large, spotted, cool. LkCa 4: 80 % of the surface at 2750 K (Gully-Santiago et al. 2017, ABSTRACT): **our 25 % ceiling is too low for these** | accretion spots, disc and jet belong to the disc job |
| Metal-poor | hotter, bluer, small | first stars: 9 Msun 1.4 Rsun, 60 Msun 3.1 Rsun, 9e4 K (Schaerer 2002, ABSTRACT, R DERIVED). **Our 60 Msun case is far too large and cool**; use that table |

`evolve.py` gives the phase from mass and age. Zero-age fits (Tout et al. 1996) and lifetimes (Hurley et al. 2000) are PRIOR, solar metallicity only; joins and metal scaling are OURS. The Sun comes out within 2 %. Low-mass dwarfs run 200-300 K too hot (PRIOR comparison). Replace with the full published fits when they can be read.

**Changing stars** (`vary.py`). Cepheid radius: log R = 0.68 log P + 1.14 (ABSTRACT); delta Cephei changes 10.7 % in radius (SECONDHAND), matched. RR Lyrae and Mira amplitudes are PRIOR. Mira sizes double between 1 and 3 micron bands (ABSTRACT): needs an outer molecular layer, **not modelled**. Published edges of the instability strip disagreed, so the generator does not yet decide by itself who pulsates.

**Pairs.** Shape is an equipotential of the Roche potential for spinning, stretched and touching stars alike, with one solver. Lobe size: Eggleton 1983, agrees with our integration to 1.2 %. Contact pairs: one surface, one temperature, T ~ g^0.08. The stream is a ballistic path of a few hundred steps, computed once per system. Companions per star: 0.50 at 1 Msun, 1.28 at 3-5, 1.8 at 8-17, 2.1 at 28 (Moe & Di Stefano 2017, SECONDHAND); periods for Sun-like stars log-normal, 5.03 +- 2.28 in log days (Raghavan et al. 2010, SECONDHAND).

**Clusters from inside** need nothing new: they are point stars. At 1000 stars per pc3 the nearest neighbour is 0.055 pc away (DERIVED), so even in a globular core one star at a time is ever more than a point.

## 6. One camera for all of it

Surface brightness relative to the disc: corona 1e-6 at the limb, 1e-8 to 1e-9 at a few radii, dark sky lower still. All layers are already in one linear unit, so one exposure number serves them. Sheet `exposure` shows the consequence with a real pupil:
- exposed for the disc, nothing else exists;
- exposed for the corona, light spread by the telescope from the disc drowns it;
- cover the disc *before* the optics (an eclipse, or an occulter) and corona and stars appear together.

So the corona cannot be shown beside the bare disc in one honest frame. That is right, and the way out is physical: planets that eclipse, an occulter control, H-alpha and X-ray instruments (`src/photometric/observe/telescope.ts:41` has the presets to extend), and film's shoulder.

What the telescope pass must learn: it takes up to 256 bright points for exact spikes (`src/photometric/generated/abi.ts:21`). A disc of any size has to enter as pixels in the raster and go through the same convolution. Pixel sums are kept as 96-bit integers (`telescope.wgsl:79-113`), so a stellar disc does not overflow there; half-float textures on the way would.

## 7. How others draw stars

No paper with frame times or hardware was found. SpaceEngine's method was not found. What exists: hobby shaders with layered noise, or moving Worley cells with dark lanes that fade below a pixel (SECONDHAND: bpodgursky.com 2017; two GitHub projects). Solar physics tools draw potential-field lines from GPU arrays (JHelioviewer, 1705.07628, ABSTRACT) or fill 50,000 loops with hydrostatic solutions (Schrijver et al. 2004, SECONDHAND).

Usual faults (OURS): plain noise instead of cells; orange Suns; one contrast for all wavelengths; no fade of detail below a pixel, so the disc shimmers; corona as glow in front of the disc at arbitrary brightness; spots, loops and prominences unrelated to each other; light that jumps when the sphere replaces the sprite.

## 8. What we must build

Costs are operation counts, not timings. px = pixels on the star. N = magnetic pairs (11-17 for the Sun, at most about 30).

| Piece | In our code already | Missing | Inputs, seed | Memory | Cost | Distance | Depends on | Cheapest that looks right / better |
|---|---|---|---|---|---|---|---|---|
| 1. Star record | luminosity, age, metallicity (`camera-starfield.ts:855`), hashed cells | mass, T, g, spin, axis, companions | cell address, index | 32 B per promoted star | about 200 per star | all | none | table of T(L, age) / full evolution fits |
| 2. Star spectra for points | population table (`spectra.ts:507`) | temperature x gravity block; debit of the unresolved light | T, g, metals | 2.3 kB per band set | one table read per star, as now | all | 1 | factor q (section 1) / real spectra and debit |
| 3. Nested frames | one origin residue (`splat-types.wgsl:106`) | star-centred frame; near limit | | | | under 1 pc | other job | none: required |
| 4. Star surface | none; the march has no hard surface | **one new screen pass**: ray against sphere or Roche level, writes colour and depth. The march then stops at that depth | record, time | 1 depth target if not shared with planets | sphere 20 per px; Roche about 20 steps x 40, only for fast or close pairs | over 1 px | 3 | sphere / Roche |
| 5. Limb darkening | none | 14 T x 12 mu table per star, log light in 3 bands | 2 | 1.3 kB per star | 1 read + 10 per px | over 1 px | 2 | two coefficients per band / table |
| 6. Granules | noise tiles exist for dust only | cells on the surface | seed, time slot, cell address in the star's frame | 0, or 5 MB for a tile | about 3000 per px computed (2 time slots x 27 cells + warp); 2 slots x 3 reads from a baked tile | granule over 0.5 px | 4 | animated tile, three-way projected / computed |
| 7. Supergranules, faculae | none | second cell scale | as 6 | 0 | about 2200 per px, or 6 reads | over 5 px | 6, 8 | tile |
| 8. Magnetic pairs | none | birth list on the CPU | seed, time | 48 B x N | about 100 per pair per frame | over 3 px | 1 | |
| 9. Spots | none | contours of 8 | 8 | 0 | 30 x pairs in the pixel's tile, about 100 inside a penumbra | over 3 px | 8 | |
| 10. Hot loops | none | bounded volume per pair in the existing march | 8 | one 96 B octree primitive (`vt-traverse.wgsl:63`) per pair | 40-100 steps x 120 per ray through the box | region over 20 px | 4, 8 | baked cards / march |
| 11. Scattered corona | chord integrals exist for shells only | smooth density with a streamer map | 8 | 64 kB map | 16-32 steps x 25 per px | over 3 px, only if disc is covered | 4, 8 | closed-form chord x map read at closest approach / march |
| 12. Limb shell, prominences | none | limb formula; one sheet hit per prominence | 8 | 0 | 7 layers x 25 at limb pixels; about 200 per sheet pixel | limb shell over 1 px | 4, 8 | |
| 13. Wind and dust shells | dust march, primitives | radial density kinds | record | 1 primitive | 32-64 steps x 40 per px | shell over 1 px | 1 | closed form for r^-2 / march with clumps |
| 14. Pulsation, orbits, eclipses | time value (`stellarTimeMyr`) is far too coarse | seconds-accurate clock; radius and T by phase | record, time | 0 | under 100 per star per frame | all: points vary too | 1 | |
| 15. Flares, ejections | none | event list per day slot | seed, time | 32 B per event | under 100 per event; ejection as 11 | all | 8, 14 | point brightening / full |
| 16. Discs in the telescope | points only | disc pixels through the same convolution | 4 | none new | the existing pass | over 1 px | 4 | |
| 17. New bands | visible to infrared filters | H-alpha, EUV and X-ray response, occulter | | small tables | as the layers above | any | 10-12 | |

**Hard surface, plainly.** The octree march cannot stop at a surface today. The smallest addition is piece 4: a pass that finds the nearest star or planet surface per pixel and gives the march a far limit. It adds no tree and no second renderer. Planets need the same pass.

**How much runs at once.** A star at one screen height fills 2.8 million pixels at 3024 x 1890. Computed granules are 9 billion operations there; a baked tile brings the whole surface to about 20 texture reads a pixel. Only one star can fill the screen; a close pair makes two. All others are points or plain discs.

**Build order.**
1. Star spectra and records for points, with the debit (1, 2). Improves every picture now, no new pass.
2. Surface pass with sphere and limb darkening, and the point-to-disc change (4, 5, 16). Needs nested frames (3).
3. Granule tile, magnetic pairs, spots (6, 8, 9).
4. Roche shapes, orbits, eclipses, pulsation (14).
5. Wind and dust shells (13).
6. Loops, limb shell, prominences, corona, with their bands and an occulter (10-12, 17).
7. Flares and ejections (15).

## 9. Exact, approximate, weakest

- **Exact:** zero divergence, energy budget, shapes, orbits, light total at each size once q is applied, strands on their own pair's field.
- **Approximate, error known:** limb darkening, band means of ripples, edge blend (1.4 %).
- **The cheap light curve for spotted stars** (one term per spot) is off by up to 0.09 of the light when spots overlap in a heavily spotted star whose full change is 0.28. Good for the Sun; for active stars use the disc integral.
- **Weakest:** no source opened in full; molecular bands; wind stars have no emission lines; evolution of massive, metal-free and very low-mass stars; giants use one granule law with no 3D look at the edge; activity-cycle length; X-ray brightness not normalised.

## Downloads to ask for

| Item | Why |
|---|---|
| Opening arxiv.org and aanda.org to the session | turn every label above into READ |
| Hurley et al. 2000 (astro-ph/0001295) and Tout et al. 1996 | full metallicity tables for `evolve.py` |
| A small published grid of model spectra, about 60 stars at 256 wavelengths (15 kB after binning) | replaces our molecular curves |
| Claret limb-darkening tables, 3 bands | independent check of section 2 |
| Schaerer 2002 table; Crowther 2007 table 2 | metal-free and Wolf-Rayet stars |

## Sources

Numbers in brackets are arXiv identifiers. Search text used: Trampedach 1303.1780; Magic 1302.2621; Tremblay 1307.2810; Ludwig astro-ph/0208584; Herbst 2011.03761; Cao & Pinsonneault 2209.10549; Reiners 2204.00342; Isik 1810.06728; Hathaway 1108.1722; Rieutord & Rincon 1005.5376; Aufdenberg astro-ph/0603327 (Vega); Pereira 1208.4404; Wright 1109.4634; Johnstone & Guedel 1505.00643; Okamoto 2011.02117; Maehara 1504.00074; Hawley 1410.7779; Davenport 1411.3723; Vink astro-ph/0101509; Paladini 2018 (Nature 553, 310); Haubois 0910.4167; Levesque astro-ph/0504337; Cernicharo 1412.1948; Smith astro-ph/0407202; Metchev 1411.3051; Gully-Santiago 1701.06703; Schaerer astro-ph/0110697; Moe & Di Stefano 1606.05347. None of the held-out galaxies was used.
