# Effects and indirect light: a literature review

Scope: bounce light, leaves, snow, caustics, ice haloes, sky glows, glints and moving things, for a WebGPU planet renderer on a laptop GPU at 3024 x 1890 (5.7 million pixels, 2.76 times 1080p).

**Labels.** READ = full text read. IN PART = some of the text read directly. ABSTRACT = abstract only. SECONDHAND = taken from a search digest, page not opened. RECALLED = from memory, check before use. One label is added: COMPUTED = worked out for this review from a named formula or data file. No paper host could be opened, so no paper here is marked READ. The directly read sources are project documents and two data sets.

## 1. Which light methods suit outdoor nature with thin leaves

1. **Land scale: height-field horizon light.** Terrain is a height field, so sky visibility and the bent sky direction come from a few horizon angles per point. Nothing is traced per frame, so there is no ray noise, and there are no walls to leak through.
2. **Metres to centimetres: a screen-space visibility bitmask with a set thickness.** It costs about the same as horizon ambient occlusion but lets light pass behind stems and leaves. Its known loss is whatever lies off screen.
3. **Inside canopies: a leaf-density volume, not per-leaf rays.** Leaves pass almost as much green and infrared light as they reflect. Dim the light through leaf area with a two-stream formula, using the reflectance and transmittance in section 3.
4. **Avoid as the main method: probes with depth moments, distance fields and voxel cones.** All three need thick, closed, opaque surfaces. Leaves are thinner than any affordable cell, so these leak, over-darken or crawl.
5. **Per-pixel path reuse (ReSTIR GI) and hash caches are the best general answer only with fast ray hardware.** Core WebGPU has none (RECALLED). Leaf edges also uncover new pixels every frame, which is where these methods are noisiest.

## 2. Sources

### Indirect light

| Source | Label | Method or numbers | Cost and hardware reported | What goes wrong | What we would take |
|---|---|---|---|---|---|
| Majercik et al. 2019, DDGI [1] | SECONDHAND | Grid of probes; each holds irradiance plus mean distance and mean squared distance in octahedral maps; Chebyshev test rejects hidden probes | About 1 ms per frame claimed in a 2019 vendor talk; ray count not given with it | Leaks come from too few probes and from a two-moment guess at visibility | The idea of blending slowly over time |
| Majercik et al. 2021, scaling DDGI [2] | ABSTRACT | Self-shadow bias, probe states, cascaded volumes for large worlds, faster change of light | Not found | Transition speed must be traded against flicker | Cascades around the camera; put unused probes to sleep |
| RTXGI-DDGI volume guide [3] | IN PART | Probe every 2-3 m advised; example 256 rays per probe; 6x6 irradiance texels plus border; example 16x16 distance texels | Ray buffer alone: 8 bytes per ray, so 128 x 128 probes at 256 rays is 32 MiB per layer | Guide warns against zero-thickness walls; leaks when walls are thin against probe spacing; view bias is scene dependent; noise never quite reaches zero | Evidence that leaf cards will leak. Pause updates once stable |
| Jimenez et al. 2016, GTAO [4] | SECONDHAND | Exact cosine-weighted slice integral between two horizons | 0.5 ms, PS4, 1080p | One horizon per side: thin things cast shadows as if infinitely deep | The slice maths and the multi-bounce tint fit |
| XeGTAO notes [5] | IN PART | Full resolution, 3 slices x 6 samples, 5x5 denoise. The original used 1 slice, 12 samples, half resolution | 1.4 ms at 3840 x 2160 on RTX 3070; 0.56 ms at 1080p on RTX 2060; 2.39 ms at 1080p on i7-1195G7 graphics. Bent normals add about 25% | Leans on temporal anti-aliasing to finish the noise | Best cost guide for our size: 5.7 MP is 69% of 4K, so about 1 ms on an RTX 3070 (COMPUTED, linear scaling) |
| Therrien et al. 2023, visibility bitmask [6] | SECONDHAND | 32 sectors per slice in one integer; each sample blocks only the sectors its thickness covers | RTX 2080, 1080p: 0.01-0.02 ms over GTAO; sampling about 0.5-1.1 ms by setting; denoise 0.3 ms; 128 sectors cost 5-10% more | Thickness is a guess; off-screen light is missing | Main near-field method. Thickness per material: leaf mm, trunk dm |
| SSRT3 project notes [7] | IN PART | Same authors' plugin; constant thickness, with an option to grow it with distance | Not given | Meant to replace all indirect light, so it needs a fallback off screen | Grow thickness with distance to keep far grass from vanishing |
| Lumen talks and guide [8] | SECONDHAND | Screen probes on surfaces, world radiance cache behind them, under one ray per pixel | Whole-system budget 8 ms (30 fps) or 4 ms (60 fps) at 1080p on consoles | Distance fields cannot hold very thin features; docs note leaks; users report moving dark blotches on foliage | Screen probes placed on surfaces. Do not trace leaves as distance fields |
| GI-1.0, AMD [9] | SECONDHAND | Screen probes over a world hash cache; as low as 1/4 ray per pixel | 3.5 ms (Kitchen) and 4.2 ms (Sponza) with direct light, 1080p, RX 6900 XT; another report gives 1.9-3.1 ms | Needs ray hardware; test scenes are buildings | Two levels: fine on screen, coarse in the world |
| SHaRC guide [10] | IN PART | Hash of voxels; update traces about 4% of pixels (one per 5x5) | 40 bytes per voxel; 2^22 entries = 160 MiB; 64 bytes and 256 MiB with directions | Artefacts when a path is shorter than a voxel; fast cameras fill the table; leaks not discussed | Memory yardstick: too large for our gain |
| kajiya overview [11] | IN PART | Half-resolution ReSTIR GI, one pixel in four traces; irradiance cache of 12 clip maps of 32^3, at most 65,536 entries | RX 6800 XT, 1080p: diffuse 2.3 ms, cache 0.55 ms, reflections 2.2 ms, frame 8.4 ms | Author lists leaks and instability on fine geometry, noise at newly seen pixels, a cache that is not stable in time | Clear list of failures. The cache is never shown directly, only seen by rays |
| Ouyang et al. 2021, ReSTIR GI [12] | ABSTRACT | Reuses secondary hit points across pixels and frames | Error (MSE) 9.3 to 166 times lower at one sample per pixel; plain path tracing in one scene took 8.0 ms on RTX 3090 | Correlated blotches; smooth shine is weak | Not for this target without ray hardware |
| Osborne & Sannikov 2024, radiance cascades [13] | SECONDHAND | Near light: many probes, few directions. Far light: few probes, many directions. Cost does not depend on light count | See next row | Rings round small lights in the plain form (a bilinear fix exists); small penumbrae are wrong; 3D memory is heavy | The near/far split rule suits horizon scans |
| Split Radiance Cascades 2026 [14] | SECONDHAND | Sparse hash probes; one ray shared by several cascades | 13.2 ms per frame, 6.1 ms of it rays; another digest says 11.5 ms on an RTX 3080 laptop. The two may count different stages | Too slow for us | A laptop cost for 3D cascades |
| Screen-space cascades thesis, Chalmers [15] | SECONDHAND | 6 cascades at 1080p | Not found | Off-screen light missing; bright halo on background; upscaling marks | Reason to choose the bitmask instead |
| Crassin et al. 2011, voxel cone tracing [16] | ABSTRACT; faults RECALLED | Prefiltered voxels sampled with widening cones | Not found | Leaks through anything thinner than a voxel; voxels pop as the clip map moves | Only the idea of prefiltered opacity, for canopies |
| Timonen & Westerholm 2010 [17] | ABSTRACT | Exact horizons for a height field in linear time per direction | 1024^2 field, 64 directions: 23 fps on GTX 280 | Overhangs and trees are not in a height field | Land-scale sky light. Horizons change only when land does, so do them once |
| Snyder & Nowrouzezahrai 2008 [18] | ABSTRACT | Height pyramid, about 4 levels per halving, samples spaced by log distance | Up to 1024^2 in real time | Coarse levels soften far ridges | Log-spaced steps; read coarser heights further out |
| Far Cry 3 transfer volumes, 2012 [19] | SECONDHAND | Baked transfer in spherical harmonics; about 70 probes per 64 m square sector | Not found | Baked for a fixed world | Store transfer, not light, so the sun can move |
| Patry 2021, Ghost of Tsushima [20] | SECONDHAND | Quadratic harmonics probes, 16 x 16 x 3 per 200 m tile, 20 x 80 tiles; sky visibility convolved with the current sky | Not found | 12.5 m spacing cannot see a bush | Same split for us: stored visibility times live sky |

The Tsushima grid is 1.23 million probes (COMPUTED). At 9 values x 3 colours x 2 bytes that would be 66 MB uncompressed, which shows why a sky-visibility field with one channel is attractive.

### Matter, optics and movement

| Source | Label | Method or numbers | Cost | What goes wrong | What we would take |
|---|---|---|---|---|---|
| PROSPECT-5/D, Jacquemoud & Baret; Féret et al. [21] | Model run (COMPUTED); papers SECONDHAND | Leaf as N plates; pigments, water, dry matter give reflectance and transmittance | Offline table | Gives totals, not shine or angle | Per-species leaf colour, both faces |
| van der Kooi & Stavenga, petals [22] | SECONDHAND | Petal as pigment and scattering layers (Kubelka-Munk); air spaces send light back; more thickness raises reflection and lowers transmission | n/a | Numbers not retrieved | Petals: high scatter, one pigment dip |
| Warren & Brandt 2008, ice constants [23] | Data file READ | Refractive and absorption index of ice | n/a | Weak visible absorption is uncertain near 400 nm | All ice, snow and halo colour |
| Kokhanovsky & Zege 2004 and later [24] | SECONDHAND; formula RECALLED | Snow albedo = exp(-constant x root of absorption x grain size) | A few instructions | Assumes thick, clean snow | Main snow colour law |
| Darecki, Stramski & Sokolski 2011 [25] | SECONDHAND | 1 kHz sampling and mm-size collectors needed to resolve flashes; peaks to 15 times the mean | n/a | Flash rates not retrieved | Caustics must be allowed to go far above white |
| Hieronymi & Macke 2012 [26] | SECONDHAND | Peaks over 7 times the mean down to 3 m in winds up to 5 m/s; 1.5 times at 30 m; waves 0.2-5 m long give the strongest peaks | n/a | n/a | Contrast against depth |
| Caustics on RTX, NVIDIA blogs [27] | SECONDHAND | Light-view water map; photon footprints or a warped mesh, brightness from area change | Water caustics about 0.5-2 ms on RTX; mesh caustics 0.8-4.3 ms; tracing about 60% | Mesh folds and stretched triangles | Area-ratio mesh, no rays: flat bed plus height offset |
| Deliot & Belcour 2023, glints [28] | ABSTRACT | Counts lit flakes per pixel footprint with a binomial law on an anisotropic grid | 1.5 to 5 times faster than earlier work; stable cost | ms not found; grid changes can show as swaps | Main snow and sand glint method |
| Kneiphof & Klein 2024 [29] | ABSTRACT | Adds area lights: chance of a flake reflecting = share of flake directions that hit the light | Little or no extra over the area-light and glint parts | ms not found | Sun disc and bright sky as sized sources |
| Zirr & Kaplanyan 2016; Chermain et al. 2020 [30] | ABSTRACT / SECONDHAND | Two-scale flakes; later a normalised version with a dictionary under 1 MiB | ms not found | 2016 form does not converge to the smooth surface with many flakes | Check: far view must equal smooth snow |
| Nguyen et al., snow sparkle statistics [31] | ABSTRACT | Sparkle contrast and spots per mm2 from field photos | n/a | Values not retrieved; snow type not reliably told | Count per area and contrast as our own test measures |
| Kok et al. 2012; Martin & Kok 2018 [32] | SECONDHAND | Impact threshold about 0.82 of fluid threshold on Earth, about 0.1 on Mars | n/a | Threshold still debated | Hysteresis: blowing sand stops later than it starts |

## 3. Numbers by effect

### Leaves (PROSPECT, COMPUTED with the open Python package)

R = reflectance, T = transmittance, whole hemisphere. Inputs: N structure, Cab chlorophyll and Car carotenoid in ug/cm2.

| Leaf | 450 nm R/T | 550 nm R/T | 650 nm R/T | 850 nm R/T |
|---|---|---|---|---|
| Ordinary green, N 1.5, Cab 40, Car 8 | 0.041 / 0.001 | 0.151 / 0.150 | 0.045 / 0.025 | 0.442 / 0.474 |
| Thin young, N 1.2, Cab 20, Car 5 | 0.043 / 0.017 | 0.200 / 0.290 | 0.067 / 0.106 | 0.406 / 0.554 |
| Thick, N 2.2, Cab 60, Car 12 | 0.041 / 0.000 | 0.151 / 0.059 | 0.045 / 0.004 | 0.512 / 0.355 |
| Yellow autumn, Cab 3, Car 8 | 0.053 / 0.019 | 0.341 / 0.318 | 0.300 / 0.292 | 0.467 / 0.466 |
| Red autumn, Cab 5, anthocyanin 10 | 0.046 / 0.009 | 0.095 / 0.073 | 0.241 / 0.233 | 0.472 / 0.471 |
| White petal stand-in, no pigment, N 1.8 | 0.506 / 0.406 | 0.529 / 0.440 | 0.520 / 0.449 | 0.515 / 0.453 |

- The blue reflectance of about 0.04 is mostly surface shine. Do not add a full gloss term on top of it.
- A thin leaf passes more green than it reflects (0.29 against 0.20). This is why backlit leaves glow yellow-green.
- Canopy dimming (Goudriaan form, RECALLED): I(L) = I0 exp(-K sqrt(1 - w) L). Here L is leaf area per ground area, K = 0.5 / sin(sun height), and w = R + T.
- Deep canopy reflectance: (1 - s)/(1 + s) with s = sqrt(1 - w). For the ordinary leaf this gives 0.01 blue, 0.09 green, 0.02 red and 0.56 infrared (COMPUTED). A forest is therefore much darker than one leaf.

### Ice and snow

| Wavelength (nm) | n | Absorption (1/m) | Albedo, grain 0.2 mm | Albedo, 1 mm | Fading depth, 0.5 mm grain, 250 kg/m3 |
|---|---|---|---|---|---|
| 450 | 1.3157 | 0.0026 | 0.998 | 0.995 | 85 cm |
| 550 | 1.3110 | 0.052 | 0.989 | 0.976 | 19 cm |
| 600 | 1.3094 | 0.120 | 0.984 | 0.964 | 12.5 cm |
| 650 | 1.3080 | 0.276 | 0.975 | 0.945 | 8.2 cm |
| 700 | 1.3069 | 0.521 | 0.966 | 0.926 | 6.0 cm |
| 900 | 1.3032 | 5.86 | 0.891 | 0.772 | 1.8 cm |
| 1030 | 1.3010 | 28.4 | 0.775 | 0.566 | 0.8 cm |

- n and absorption index k: Warren & Brandt data file (READ). Absorption = 4 pi k / wavelength (COMPUTED).
- Albedo (COMPUTED): exp(-4 sqrt((1 - w0) / (3 (1 - g)))), with 1 - w0 = 1.6 a d / 3 and g = 0.75. This shortens to exp(-3.4 sqrt(a d)), with a the absorption and d the grain diameter in m. The constants 1.6 and 0.75 are RECALLED; published shape constants run about 3.6 to 4.5 (RECALLED).
- Angle form (RECALLED): R = R0 A^(u(m) u(m0) / R0), where u(m) = (3/7)(1 + 2m), A is the albedo above and m is the cosine of the angle.
- Fading depth is for clean snow; a little soot cuts the blue sharply. Clean ice keeps half its 650 nm light over 2.5 m and half its 450 nm light over 270 m (COMPUTED), so blue ice needs metres of clear path.

### Water caustics

| Quantity | Value | Label |
|---|---|---|
| Brightness | original area / warped area of each surface patch, times transmission and exp(-c z) | RECALLED |
| First focus under a ripple of height a, k = 2 pi / length | z = 4 / (a k^2) for n = 1.333 | COMPUTED |
| Ripple 5 cm long, 1 mm high | focus 0.25 m | COMPUTED |
| 10 cm, 3 mm / 30 cm, 1 cm / 1 m, 3 cm | 0.34 m / 0.91 m / 3.4 m | COMPUTED |
| Blur by the sun's disc (0.53 deg above water, 0.40 deg below) | 7 mm per metre of depth | COMPUTED |
| Light seen on boulders: same ripple as a mirror | focus 1 / (2 a k^2), eight times closer; the beam tilts by twice the slope | COMPUTED |
| Share reflected by water at 0, 60, 70, 80 deg | 2%, 6%, 13%, 35% | RECALLED |
| Peak over mean | up to 15 near the surface; over 7 to 3 m; about 1.5 at 30 m | SECONDHAND [25, 26] |
| Variation of light | about 4 times larger above 2 m than at 25 m | SECONDHAND [26] |
| Time scale | tens of ms to seconds | SECONDHAND |
| Dera & Stramski flashes | a flash is light over 1.5 times the mean; hundreds per minute near 1 m, tens of ms each, strongest in light winds of 2-5 m/s | RECALLED |

Contrast rises to the first focus, then falls as beams cross and the sun's disc blurs them. A 1 cm line survives to roughly 1.5 m and a 5 cm line to about 7 m (COMPUTED). So filter by depth, not by screen size alone.

### Ice crystals and drops

| Effect | Number | Label |
|---|---|---|
| Halo radius, minimum bend for prism angle A | 2 asin(n sin(A/2)) - A | RECALLED |
| 22 deg halo (A = 60): 450 / 550 / 650 nm | 22.27 / 21.92 / 21.69 deg: red inside | COMPUTED from [23] |
| 46 deg halo (A = 90) | 46.98 / 45.95 / 45.31 deg | COMPUTED |
| Sun dog, same height as the sun | sin((D+60)/2) = n' / 2; n' = sqrt(n^2 - sin^2 h) / cos h; D is the turn in azimuth | RECALLED; digests of [33] agree on the trend |
| Sun dog distance from sun at h = 0, 20, 30, 40, 50, 60 deg | 21.8, 23.1, 24.8, 27.6, 32.4, 44.6 deg; none above 60.7 deg | COMPUTED, n = 1.310 |
| Plate tilt in pillar simulations | flat spread to 3 deg, tailing to 6 deg; more tilt, taller pillar; tilts can follow a normal curve | SECONDHAND [33] |
| Well-held plates | about 1 deg or less | RECALLED |
| Shapes | tumbling columns: rings; flat plates: sun dogs, pillars, upper arc; level columns: tangent arcs | SECONDHAND / RECALLED |
| Corona red rings, drop radius r in um | 16/r, 31/r, 47/r deg | SECONDHAND [34] |
| Iridescence | same colours in patches: thin cloud, near-equal drops, within about 40 deg of the sun | RECALLED |
| Glory | rings round the shadow of the head, a few degrees for 5-10 um drops, narrower for larger; use a Mie table | RECALLED |

### Refraction near the ground

| Effect | Number | Label |
|---|---|---|
| Air index change | about -1e-6 per K (0.93e-6 at 293 K) | SECONDHAND [35]; COMPUTED |
| Ray bending | dn/dz = -(n-1)/T (dT/dz + 0.034 K/m) | RECALLED |
| Ray follows the Earth | 1/6.4 K/m on the simple rule [35]; 0.12-0.13 K/m with the pressure term, for 278-288 K | SECONDHAND; COMPUTED |
| Everyday bending radius | about 6 Earth radii | SECONDHAND [35] |
| Inferior mirage, largest grazing angle | sqrt(2 (n-1) dT / T): 3.0, 4.2, 6.0, 8.5 mrad for ground 5, 10, 20, 40 K hotter | COMPUTED |
| Turbulence strength Cn2 near ground | 1e-16 to 1e-13 m^(-2/3); hot midday ground to about 1e-12 | SECONDHAND [36]; upper value RECALLED |
| Image wander (variance) | 2.91 Cn2 L D^(-1/3); times about 3/8 for a nearby point | SECONDHAND; factor RECALLED |
| Eye, D = 4 mm, L = 1 km | 8, 26, 83 urad rms for 1e-14, 1e-13, 1e-12 | COMPUTED |
| Green flash | 1-2 s; often seen from near sea level | SECONDHAND [35] |
| Red-green split at horizon | 1% of 34 arcmin, about 20 arcsec, a little over 1 s of sunset | COMPUTED |

A pixel is about 350 urad at a 60 deg view. Shimmer over 1 km is therefore under a quarter pixel even at 1e-12. Show it only through long lenses or over very hot ground at low angles.

### Sky glows

Unit rule: L = 1.08e5 x 10^(-0.4 m) cd/m2, m in magnitudes per square arcsecond. One S10 unit is about 27.78 magnitudes, or 8.3e-7 cd/m2 (COMPUTED).

| Glow | Brightness and place | Label |
|---|---|---|
| Darkest natural sky | V = 22; 1.71-1.74e-4 cd/m2 | SECONDHAND [37] |
| Shares at zenith | airglow 60-65%, zodiacal 27-30%, scattered starlight 4-7% | SECONDHAND [37] |
| Green airglow, 557.7 nm, 90-100 km | 250 rayleigh gives 4.8e-5 cd/m2; brighter towards the horizon by up to about 6 before haze | COMPUTED; 250 R and 6 RECALLED |
| Red airglow, 630 nm, 100 R, 250-300 km | 4.5e-6 cd/m2 | COMPUTED; inputs RECALLED |
| Zodiacal light on the ecliptic at 30, 60, 90 deg | about 2000, 500, 200 S10: 1.7e-3, 4e-4, 1.7e-4 cd/m2 | RECALLED; units COMPUTED |
| Zodiacal light at the ecliptic pole | about 60 S10: 5e-5 cd/m2 | RECALLED |
| Counterglow | 150-250 S10 in all; 40 +/- 5 above its surroundings | SECONDHAND [38] |
| Noctilucent cloud height and size | 80-85 km, mean 82.7 km; particle radius 73-85 nm, sometimes over 100 | SECONDHAND [39] |
| Noctilucent cloud timing | sun 6 to 16 deg below the horizon | SECONDHAND [39] |
| Noctilucent cloud brightness | 0.01 to 0.3 cd/m2, near the twilight sky behind it | own estimate, weak |
| Belt of Venus | pink band over the blue-grey shadow; best in modest haze, gone about 15 min after sunset | SECONDHAND [40] |
| Its place | shadow top rises about as fast as the sun sinks, sooner than it blurs; band about 10-20 deg high | RECALLED |

### Glints

- Lit flakes in a pixel: draw from Binomial(N, p). N = flake density x footprint area. p = share of flake directions that mirror the sun into the eye (SECONDHAND, [28, 29]).
- For a flat spread of mirror directions, the sun's disc widens to a half-angle of 0.13 deg in flake tilt, so p is about 2.7e-6 for flakes spread over a hemisphere (COMPUTED). One million grains per m2 then gives about 3 sun glints per m2, and preferred flat crystals give more.
- Crawl comes from flakes tied to the screen or from grid level swaps. Tie flakes to the ground, blend levels, and spread the count so the mean never changes.
- Measured snow density is reported in spots per mm2 [31], but no value was retrieved. This gap is still open.

### Moving things

| Effect | Number | Label |
|---|---|---|
| Sand start, u*t | Shao-Lu form: sqrt(0.0123 (s g d + 3e-4 / (rho d))): 0.24, 0.26, 0.28, 0.37 m/s for 0.1, 0.2, 0.25, 0.5 mm (s = density ratio, rho = air density) | COMPUTED; form RECALLED |
| Sand stop | 0.82 x start (Earth); 0.1 x (Mars) | SECONDHAND [32] |
| Sand flux | proportional to (rho/g) u* (u*^2 - u*t^2); hops 1-10 cm high, some 10-100 cm long | RECALLED |
| Fresh loose snow, u*t | 0.07-0.25 m/s | SECONDHAND [41] |
| Old, wind-packed or wet snow | 0.25-1.0 m/s | SECONDHAND [41] |
| Snow in 10 m wind | starts at 5-9 m/s; typical 7.5 fresh, 8.0 aged | SECONDHAND [41] |
| Wind to friction speed | u* = 0.4 U10 / ln(10 / z0); about U10 / 25 on smooth snow | RECALLED |
| Spindrift | drifting snow stays under about 2 m; above that it is blowing snow | SECONDHAND [41] |
| Whitecaps begin | 3.7 m/s fit limit; negligible below 3-4 m/s | SECONDHAND [42] |
| Whitecap cover | 3.18e-3 (U-3.70)^3 % to 11.25 m/s; 4.82e-4 (U+1.98)^3 % from 9.25 to 23.09: 0.8% at 10, 5% at 20 | SECONDHAND [42] |
| Older cover law | 3.84e-6 U^3.41: 1.0% at 10, 3.9% at 15, 10.5% at 20 | RECALLED; COMPUTED |
| Spume torn from crests | above about 9-11 m/s, drops 20 um to over 1 mm | RECALLED |
| Bubble spray flux | dF/dr = 1.373 U^3.41 r^-3 (1 + 0.057 r^1.05) 10^(1.19 exp(-B^2)), B = (0.380 - log r)/0.650, r 0.8-10 um | RECALLED |
| Dust devils | under 1 m to tens of m wide; metres to hundreds of m high; spin to 25 m/s, rise to 10 m/s; seconds to thousands of seconds | SECONDHAND [43] |
| Ember surface | 750-950 C at 1-4 m/s wind; another test peaked at 700 C | SECONDHAND [44] |
| Ember brightness, black body | 900 K 0.2, 1000 K 2.6, 1100 K 22, 1200 K 135, 1300 K 630 cd/m2 | COMPUTED |
| Ember fall speed, char stick 1, 2, 5, 10 mm (200 kg/m3) | 1.6, 2.3, 3.6, 5.1 m/s; it lifts when the plume is faster | COMPUTED, drag 1.2, air 1.0 kg/m3 |
| Ember cooling once burning stops | 0.2, 0.4, 1.0, 2.0 s (e-fold near 1000 K) | COMPUTED |
| Firefly (*Photinus pyralis*) | 0.3 s flash every 5.5 s; 5-7 s range; faster when warm; rising J path; yellow, 520-620 nm | SECONDHAND [45] |
| Firefly brightness | 1/400 to 1/50 candela, mostly near 1/400 (1912 measurement) | SECONDHAND [45] |
| Sea sparkle start | shear 0.02-0.3 N/m2 by species; peak per cell level above 1 N/m2 | SECONDHAND [46] |
| Sea sparkle light | about 475 nm; order 1e10 photons per flash; other species 1e8 upward | SECONDHAND [46]; range RECALLED |
| Same in light units | 1e10 photons is 4.2e-9 J, 3e-7 lm s by day vision; night vision is far more sensitive | COMPUTED |
| Flash length | about 0.1 s, rise 20 ms or so | RECALLED |
| Old Faithful | 32-56 m high, mean 40 m; 1.5-5 min; 27.9 +/- 9.4 m3 of water; water 95 C, boils at 93 C there | SECONDHAND [47] |
| Its launch speed | sqrt(2 g h): 28 m/s for 40 m, 33 m/s for 56 m, more with drag; throat at the speed of sound for 20-30 s | COMPUTED; SECONDHAND |
| Pollen fall | Stokes, rho g d^2 / (18 mu): 1.2 cm/s at 20 um, 2.7 at 30 um; pine 60 um with air sacs, a few cm/s | COMPUTED; sizes RECALLED |
| Falling strip: flutter or tumble | Fr = sqrt(M / (rho L^2 W)); flutter below 0.67 +/- 0.05, tumble above | SECONDHAND [48]; definition RECALLED |
| Same for leaves | critical width = areal mass / (0.45 rho): 7 cm at 40 g/m2, 15 cm at 80 g/m2. Narrower tumbles, wider flutters | COMPUTED for flat strips |
| Disc regimes | steady, flutter, chaotic, tumble, by Reynolds number and inertia; leaves near Re 1000 | SECONDHAND [48] |

## 4. Patents

This is a reading list, not legal advice. No claims were read. Status is from search digests only.

| Number | Status as found | Keep away from |
|---|---|---|
| US 2021/0012562 A1, probe-based global illumination (NVIDIA) | Published application; grant not checked. A 2019 vendor slide said no patents existed, which predates or conflicts with this | Ray-updated probes that store visibility or distance and weight irradiance by it |
| US 11,315,310 B2, reservoir resampling with a GI structure (NVIDIA) | Issued 26 April 2022 | Reservoir reuse over space and time that shades from a cached light structure |
| US 11,948,246 B2, decoupled shading and reuse (NVIDIA) | Number indicates a grant; status not checked | Splitting reservoir reuse from shading |
| US 9,367,946 B2, volumetric scene data (NVIDIA) | Granted 14 June 2016; listed active | Voxelising a scene into a view-centred 3D clip map. No separate cone tracing patent was found |
| US 8,878,849 B2, horizon split ambient occlusion (NVIDIA) | Listed active; expiry not seen. The application number suggests a 2007 filing, so perhaps 2027 or later | Splitting horizon occlusion into separate parts as claimed. Have this read before shipping horizon or bitmask occlusion |
| US 11,367,241 and US 11,830,125 B2, ray-guided water caustics (NVIDIA) | Numbers indicate grants; status unchecked | A light-view map of water points and normals that guides traced caustic rays. A plain warped mesh with no rays is a different route, but have it checked |
| Radiance cascades | No filing found; unverified | Nothing known |
| Glints | One search, nothing found; unverified | Nothing known |

## 5. What recent games and film do in nature scenes

- **Ghost of Tsushima (2020).** Sky visibility lives in a coarse harmonics grid and is lit by the current sky [20]. A blog gives about 83,000 grass blades in about 2.5 ms on PS4. The makers mention up to 60,000 leaves at once. Wind is a global field plus small moving vortex particles that others sample; volume mattered more than accuracy. All SECONDHAND [49].
- **Horizon Zero Dawn (2017).** The vegetation talk covers wind in shaders and pass order; 1080p at 30 fps was the PS4 target. No light timings were found (SECONDHAND).
- **Red Dead Redemption 2 (2018).** The 2019 talk covers one joined system for sky, cloud and fog, with a world cloud map of two layers. Its bounce-light method was not found. A frame study reports relit environment cubes (SECONDHAND).
- **Far Cry 3 (2012).** Baked transfer probes, about 70 per 64 m sector, because light maps would not fit an open world (SECONDHAND).
- **Assassin's Creed Shadows (2025).** Screen march first, then rays against a scene tree, with probes behind; diffuse and specular. The talk names heavy vegetation as a scaling problem. Timings not found (SECONDHAND [50]).
- **Avatar: Frontiers of Pandora (2023).** Press reports describe leaf translucency in the lighting, and flat, flickering shadows at low settings (SECONDHAND).
- **Film.** Leaves are usually two-sided sheets with reflectance and transmittance maps, path traced with many bounces (RECALLED). The look comes from repeated green transmission, which the leaf table supplies.

The shared lesson is to separate stored visibility from live sky and sun. Fine leaf shadow is then added on screen, where detail is cheap.

**A budget to try (own estimate, not a published figure):** horizon sky light 0.2 ms, half-resolution bitmask with light 1.5 ms, denoise 0.6 ms, canopy volume 0.4 ms, caustic mesh 0.5 ms, glints 0.5 ms. Measure each on the target machine.

## 6. Hosts refused, and what to ask for

**Refused by the network:** arxiv.org and its mirrors (ar5iv, web3), advances.realtimerendering.com, dev.epicgames.com, patents.google.com, en.wikipedia.org, imgeself.github.io. No way round was tried. GitHub text and the Python package index worked. Three searches (pollen fall speed, spume onset, dust devil field sizes) failed inside the search tool. The pollen and spume rows therefore rest on memory and arithmetic.

**Downloads worth asking for, most useful first:**

1. Therrien 2023 (arXiv 2301.11376): the full timing table and thickness faults.
2. Deliot & Belcour 2023 (2306.05051) and Kneiphof & Klein 2024 (2408.13611): timings in ms and motion faults.
3. Patry 2021 slides: bounce light, leak handling and memory.
4. Darecki et al. 2011 and Dera & Stramski 1986: flashes per minute, length and depth.
5. Nguyen et al., "Statistical Analysis of Sparkle in Snow Images": the density table.
6. Leinert et al. 1998: zodiacal and airglow tables, to replace recalled values.
7. Kokhanovsky & Zege 2004: exact shape constant and angle terms.
8. Lee 2015, Belt of Venus: heights and brightness.
9. Majercik 2019 and 2021, GI-1.0: ray counts and pass timings.
10. van der Kooi & Stavenga (PMC4698304, PMC6579775): petal reflectance and transmittance.
11. Claims of US 8,878,849 and US 11,367,241, and the state of US 2021/0012562.

## References

[1] jcgt.org/published/0008/02/01 · [2] arXiv 2009.10796 · [3] github.com/NVIDIAGameWorks/RTXGI-DDGI, docs/DDGIVolume.md · [4] Activision ATVI-TR-16-01 · [5] github.com/GameTechDev/XeGTAO · [6] arXiv 2301.11376 · [7] github.com/cdrinmatane/SSRT3 · [8] Unreal Engine Lumen performance and technical pages; SIGGRAPH 2022 Advances course · [9] arXiv 2310.19855 · [10] github.com/NVIDIA-RTX/SHARC, docs/Integration.md · [11] github.com/EmbarkStudios/kajiya, docs/gi-overview.md · [12] doi 10.1111/cgf.14378 · [13] arXiv 2408.14425 · [14] arXiv 2607.20384 · [15] odr.chalmers.se, "Screen Space Global Illumination Using Radiance Cascades in 3D Video Games" · [16] Crassin et al., "Interactive Indirect Illumination Using Voxel Cone Tracing" · [17] Computer Graphics Forum 29(2), 723-731 · [18] doi 10.1111/j.1467-8659.2008.01266.x · [19] gdcvault.com/play/1015326 · [20] SIGGRAPH 2021 Advances course; 2020 shading course slides · [21] `prosail` on PyPI; ipgp.fr/~jacquemoud · [22] PMC4698304, PMC5332578, PMC6579775 · [23] doi 10.1029/2007JD009744; data from the refractiveindex.info database · [24] Frontiers in Environmental Science 2021, 757575; The Cryosphere 12, 2371 · [25] doi 10.1029/2011JC007338 · [26] Ocean Science 8, 455 and 8, 103 · [27] developer.nvidia.com blogs on DXR water caustics and UE4 caustics · [28] arXiv 2306.05051 · [29] arXiv 2408.13611 · [30] doi 10.1145/2856400.2856409; doi 10.1111/cgf.14141 · [31] library.imaging.org/jist/articles/66/5/050404 · [32] arXiv 1201.4353, 1610.10059, 1812.05658 · [33] atoptics.co.uk; arXiv 1412.8033; JOSA A 4, 570 · [34] Wikipedia "Corona (optical phenomenon)", citing Laven · [35] aty.sdsu.edu/explain; green flash pages there · [36] two US patents on turbulence and optical links (one is US 11,032,475) · [37] arXiv 2604.09427, 1405.4209; Wikipedia "Sky brightness" · [38] MNRAS 288, 1022; Lamy & Perrin review · [39] doi 10.1007/BF00173768; Annales Geophysicae 40, 407; arXiv 2312.08966 · [40] doi 10.1364/AO.54.00B194 · [41] Clifton et al. 2006 (Journal of Glaciology) and EGUsphere 2023-488, among digests quoting Pomeroy & Gray 1990 and Li & Pomeroy 1997 · [42] Callaghan et al. 2008; ACP 16, 13725; Goddijn-Murphy et al. 2011 · [43] doi 10.1029/2005RG000188 and works citing it · [44] doi 10.1007/s10694-020-01074-x and the summary table of glowing-ember studies · [45] Coblentz 1912 and field accounts, by digest · [46] pubmed 17565113; PMC2195232; PMC5029497 · [47] nps.gov Old Faithful pages; pubs.usgs.gov/publication/70275178 · [48] doi 10.1103/PhysRevLett.81.345; Nature 388, 252 · [49] gdcvault.com/play/1027350 and 1027214; gamedeveloper.com; blog.playstation.com · [50] SIGGRAPH 2025 Advances course
