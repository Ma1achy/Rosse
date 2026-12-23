# Drawing the sea: a review of methods, physics and looks

Date of all searches and fetches: 2026-12-23. Job: `planet-ocean`.

## 0. Read this first: what was and was not opened

This cloud session can reach only package registries and GitHub. Every paper host (ACM, HAL, ISTA, GPUOpen, arXiv, Ifremer, SIGGRAPH), and every NASA, ESA, NOAA and photograph page, was refused by the network. So **no original paper was read in full here, and no photograph was opened.** What was read in full or in large part is authors' code, model manuals and engineering notes on GitHub, crates.io, npm and PyPI. Nothing was run, and no code is copied.

| Label | Meaning here |
| --- | --- |
| **READ** | I went through the raw text myself. "(part)" means only the sections named |
| **ABSTRACT** | Abstract or publisher summary, seen as search extracts |
| **SECONDHAND** | A source that read it says so. The source is named |
| **DERIVED** | My arithmetic from labelled inputs |
| **PRIOR** | My memory. Check before use |

Count, sections 1 to 4: 16 READ, 25 ABSTRACT, about 30 SECONDHAND.

## 1. Sources that were READ

| # | Source | What it is |
| --- | --- | --- |
| R1 | [EncinoWaves](https://github.com/blackencino/EncinoWaves), C. Horvath, 2015: `DirectionalSpreading.h` | The author's own code for the 2015 spectra paper. (`Spectra.h` was seen only through a page reader) |
| R2 | [jdupuy/whitecaps](https://github.com/jdupuy/whitecaps), Dupuy and Bruneton, 2012 (part: foam, precompute, variance, Fresnel, spectrum) | Authors' demo. Holds their Elfouhaily spectrum too |
| R3 | [WAVEWATCH III manual](https://github.com/NOAA-EMC/WW3/tree/develop/manual/eqs) (part: DB1, ST6, FLD1, FLD2, TR1) | Wind input, breaking, drag, surf |
| R4 | [luovi ocean survey](https://github.com/nipatiitti/luovi/issues/18), 2026-10-21 | Careful reading notes on 15 ocean papers |
| R5 | [luovi foam note](https://github.com/nipatiitti/luovi/issues/39), 2026-10-24 | Reading notes on whitecap papers |
| R6 | [ocean-views-fft](https://github.com/andrygudets/ocean-views-fft), 2026 (part, most) | WebGL2 sea with a full physical write-up |
| R7 | [GodotOceanWaves](https://github.com/2Retr0/GodotOceanWaves), 2024 | Open FFT sea |
| R8 | [atlantis 0.1.0](https://crates.io/crates/atlantis) docs (part) | wgpu sea, timed on an M3 Max |
| R9 | [mulciber-ocean 0.7.0](https://crates.io/crates/mulciber-ocean) README | FFT sea with a true horizon |
| R10 | [@earthkit/water 0.1.0-beta](https://www.npmjs.com/package/@earthkit/water) README, `physics.d.ts` (part) | WebGPU sea on a globe |
| R11 | [inkwell-webgpu-water research note](https://github.com/siliconjungle/inkwell-webgpu-water/blob/main/docs/research.md), 2026 | WebGPU sea, with what failed |
| R12 | [py-wave-runup 0.1.12](https://pypi.org/project/py-wave-runup/) (part) | Stockdon 2006 and other run-up laws |
| R13 | [wavespectra 4.10.1](https://pypi.org/project/wavespectra/) `frequency.py` | JONSWAP and TMA as oceanographers code them |
| R14 | [hextile-demo](https://github.com/mmikk/hextile-demo) README, Mikkelsen 2022 | Practical hex tiling |
| R15 | [Crest](https://github.com/wave-harmonic/crest) `docs/user/waves.rst`, appearance page, links (part) | Unity water system |
| R16 | [GarrettGunnell/Water](https://github.com/GarrettGunnell/Water) README and shader (part) | FFT sea after the Atlas talk |

## 2. Rendering sources, one by one

"Not reported" means the source, or what I could see of it, gives no figure.

### 2.1 The FFT sea and its spectra

**Tessendorf, Simulating Ocean Water, 1999 to 2004.** [PDF](https://people.computing.clemson.edu/~jtessen/reports/papers_files/coursenotes2004.pdf). SECONDHAND (R4, R7), equations PRIOR.
- *Good:* hundreds of thousands of waves, each moving at its own speed; sharp crests from sideways displacement.
- *Method:* `h(k,t) = h0(k) e^{iωt} + h0*(−k) e^{−iωt}`, `ω² = g k tanh(kd)`. Slope is `i k h`. Sideways displacement is `D(k) = −i (k/|k|) h`, scaled by λ. Folding: `J = (1+λ∂xDx)(1+λ∂yDy) − (λ∂yDx)²`; foam and spray where J is small.
- *Cost:* not reported here.
- *Faults:* one periodic tile; the Phillips spectrum has no fetch and too much energy in short waves; no breaking.
- *Take:* everything but Phillips. Keep the sign of D under test: a flipped sign crowds points into troughs. R4 found this in published work.

**Horvath, Empirical Directional Wave Spectra, DigiPro 2015.** [doi](https://doi.org/10.1145/2791261.2791267). ABSTRACT, and the method READ in R1.
- *Good:* long crests at the peak, wide spread among short waves, and swell that forms parallel trains. This is what makes a wind sea look like one.
- *Method:* TMA in frequency; four spreading laws; a swell shape parameter that lengthens crests. Constants in section 7.
- *Cost:* the spectrum is built only when the wind changes.
- *Faults:* one wind for the whole tile. The paper recommends Donelan-Banner according to a third party (SECONDHAND, [berlenga PR 230](https://github.com/pcanilho/berlenga/pull/230)).
- *Take:* Donelan-Banner spreading. That PR measured the ratio of slope variance along to across the wind: cos² 2.72, Donelan-Banner 1.41, Hasselmann 1.17, against 1.48 it quotes for Cox and Munk.

**Normalisation trap.** READ in R4. Two popular open shaders set `h0 = (ξr,ξi)·sqrt(2 F Δk²)`. With Tessendorf's two-sided sum this gives **8.18 times** the right variance, so waves 2.9 times too high. Correct: `h0 = ½(ξr + iξi)·sqrt(F(k) Δkx Δky)` with unit normals and `F(k) = S(ω) D(ω,θ) (dω/dk)/k`. Test: `Hs = 4·sqrt(variance)`.

**Water and swell systems in film: Moana.** Habel and others, 2017, [doi](https://dl.acm.org/doi/abs/10.1145/3084363.3085091); Stomakhin and Byun, [Crashing Waves](https://disneyanimation.com/publications/moana-crashing-waves/). ABSTRACT.
- *Good:* measured spectra far away, hand-shaped heroes near.
- *Method:* TMA and directional spectra by FFT; breakers from a profile-curve deformer with procedural white water, or an APIC simulation for close shots.
- *Cost:* offline. *Faults:* artist driven, not repeatable from wind.
- *Take:* a breaker is a separate shape laid on the FFT sea, never the FFT sea pushed harder.

### 2.2 From boat to orbit

**Bruneton, Neyret and Holzschuch, 2010.** [HAL](https://inria.hal.science/inria-00443630v3). ABSTRACT; formulas READ in R2 and R6.
- *Good:* no change of brightness or colour from waves to a flat glitter disc.
- *Method:* each wave is drawn as shape, as normal, or as roughness according to pixel size. Mean Fresnel with slope spread σv towards the viewer: `F = 0.02 + 0.98 (1−cosθ)^(5 e^{−2.69σv}) / (1 + 22.7 σv^1.5)`. The sun uses a Gaussian slope law with Smith masking. The water body gets `1 − F`.
- *Cost:* real time; numbers not seen. R6 finds the fit within about 10%.
- *Faults:* no foam, no wind variation, and the method sums wave trains.
- *Take:* the three-way split, and mean Fresnel. Without the second, a distant sea turns far too bright near the horizon.

**Dupuy and Bruneton, whitecaps, 2012.** [PDF](https://liris.cnrs.fr/Documents/Liris-5812.pdf). Paper SECONDHAND (R4, R5), code READ (R2).
- *Good:* foam sits on crests and fades correctly into an even paler sea far away.
- *Method:* four 256² FFT patterns. Coverage in a footprint is `W = ½ + ½ erf((ε − μ)/(√2 σ))`, where μ and σ² come from mips of each pattern's part of J and its square: `k_i = ¼ + a + b + ab − c²`. Slope variance goes into a 3D table by pixel footprint.
- *Cost:* 5.33 MB; a whole frame under 10 ms at 1280x720 on a GTX 560 Ti.
- *Faults:* foam has no age. ε is set by hand. The demo doubles wave amplitude and uses λ up to 2.4. Foam albedo 0.4 is credited to Koepke, whose figure is 0.22.
- *Take:* the filtered coverage, exactly.

**LEADR, Dupuy and others, 2013.** [Project](https://liris.cnrs.fr/publis/?id=6298). ABSTRACT. Two mip-mapped maps hold first and second moments of slope; the footprint gives a shifted, stretched Beckmann lobe with masking. Cost not seen. *Take:* store `sx, sy, sx², sy², sx·sy` per band. When bands are added, include cross terms: `E[x²] = E1[x²] + E2[x²] + 2E1[x]E2[x]` (R4, from Atlas).

### 2.3 Games

| Source | Good | Method | Cost as reported | Faults | Take |
| --- | --- | --- | --- | --- | --- |
| **Atlas**, Mihelich and Tcheblokov, GDC 2019, [slides](https://gpuopen.com/gdc-presentations/2019/gdc-2019-agtd6-interactive-water-simulation-in-atlas.pdf). SECONDHAND (R4, R7, R16) | Heavy storm seas, bright green crests | Four FFT bands; two fetch-limited JONSWAP spectra; slope moments per band; J below a threshold adds "turbulent energy", then blur and fade; Beckmann | Wind waves 0.5 ms on RTX 2080 | Bands fade beyond about 30 periods; crest light is a fit | Band layout, foam loop, two spectra (wind sea and swell) |
| **Sea of Thieves**, Ang and others, 2018, [PDF](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf). SECONDHAND (R4, search) | Soft foam trails, readable swell | Tessendorf FFT; foam at peaks into a buffer blurred with feedback | Not reported | Shading not physical | Foam that spreads as it ages |
| **Assassin's Creed III / IV**, St-Amour, GDC 2013, [listing](https://www.gdcvault.com/play/1017710/Rendering-Assassin-s-Creed). SECONDHAND ([fxguide](https://www.fxguide.com/fxfeatured/assassins-creed-iii-the-tech-behind-or-beneath-the-action/)) | Each Beaufort force has its own look | Precomputed looping FFT displacement; settings per force for scale, chop and foam decay | Not reported | Loops and tiles | Check pictures force by force |
| **Far Cry 5**, Grujic and Cutocheras, GDC 2018, [talk](https://www.youtube.com/watch?v=4oDtGnQNCx4). SECONDHAND ([forum report](https://forums.overclockers.co.uk/threads/new-water-engine-in-far-cry-5-fp16-calculations-on-amd-graphics-cards.18814970/)) | Many water types in one pass | Flow maps, foam, tessellation, half precision | Target 2 ms a frame | Mostly rivers and lakes | Half floats where error allows |
| **Crest**, Bowles and others, SIGGRAPH 2017 and 2019, [docs](https://crest.readthedocs.io/en/latest). READ (R15, part) | Steady detail at every range | Nested rings doubling in size, each with camera-centred textures; FFT or Gerstner inputs combined once; waves damped by depth; wave-particle bumps for wakes | Not reported | Spectrum set by sliders; short interactive waves unstable about 10 km from origin | Combine once, sample once; rings that morph over the outer 15 to 30% (R4) |
| **Unreal Water**, [docs](https://dev.epicgames.com/documentation/en-us/unreal-engine/water-system-in-unreal-engine). SECONDHAND | Easy coasts and rivers | Spline water bodies, tiled mesh, single-layer water shading, optional shallow-water simulation | Not reported | Default waves are a Gerstner sum (PRIOR), our old fault | Water as an absorbing, scattering layer |
| **Horizon Forbidden West**, Malan, SIGGRAPH 2022, [PDF](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-Water-Malan.pdf). SECONDHAND (search, R4, R11) | Curling surf | Baked cross-sections bend a flat sheet; pieces joined into wavefronts | Not reported | Baked, not from the spectrum | Surf fronts as separate strips |

### 2.4 Independent WebGPU and wgpu seas

| Source | What it shows us | Cost as reported |
| --- | --- | --- |
| **atlantis** (R8) | Three 256² tiles of 256, 32 and 4 m; two-pass FFT in workgroup memory; projected grid; foam history at 8 Hz on the two longest bands only; filter along the footprint's long axis with 5 taps | M3 Max, whole sea: 3.7 to 4.3 ms at 1080p, 9.0 to 9.4 ms at 4K. The directional filter alone added 20 to 30% |
| **inkwell** (R11) | Three 128² bands of 240, 64 and 12 m plus a 256² shallow-water grid. Rejected: seven Gerstner waves, sine normals, painted caustics, detached crest sheets | 6.9 ms GPU a frame; hardware not stated |
| **mulciber** (R9) | Tiles of 383, 61 and 11.3 m, 128²; polar grid whose last ring is at infinity; squared slopes in mips give roughness | Not reported |
| **earthkit** (R10) | Swell phase solved over depth so crests bend round headlands; foam threshold set from wind statistics; breaking at 0.78 of depth | Not reported |
| **ocean-views-fft** (R6) | Turned tiles; Doppler drift; gust patches; foam with exhaustion; bubbles under foam | FXAA at depth edges 0.3 ms; whole frame not seen |

**The most useful lessons in R6:**
- In light wind the longest tile carried nearly nothing, so 35 repeats of a 100 m tile lined up in rows. Bands must follow the wind.
- Foam from the full Jacobian covers every steep ripple in identical spots. It takes J from long waves only, averaged over 14 m.
- An FFT crest never loses energy, so foam lays an endless trail unless a "spent" factor stops it after 0.6 to 1.4 s.
- Bilinear reads of short waves make them pulse in place. Use cubic reads near the camera.
- Its own admission: patterns still repeat every 1000, 447 and 80 m.

**Crest light after Atlas** (R16, READ): the term grows with wave height, with looking towards the sun `(L·−V)^4`, and with slope facing away from the sun `(½ − ½ L·N)^3`. A fit, with no thickness or absorption in it.

### 2.5 Waves that vary by place

**Wave particles, Yuksel, House and Keyser, 2007.** [Page](https://www.cemyuksel.com/research/waveparticles/). ABSTRACT. Moving bumps carry wave crests, split as they spread, and are splatted into a height field. Stable; hundreds of floating objects in real time on a Core 2 Duo 2.13 GHz and GeForce 7900 GTX. *Fault:* one speed for all wavelengths (PRIOR), and it needs history. *Take:* wakes only.

**Water Wave Packets, Jeschke and Wojtan, 2017.** [Record](https://research-explorer.ista.ac.at/record/470). ABSTRACT. Each particle is a packet of wave energy, so it travels at group speed while its crests run through it at phase speed. Cost not seen. *Good:* true dispersion, shores and reflections. *Fault:* history, and very many packets for an open sea. *Take:* the idea that a group moves at half the crest speed. A closed-form packet from a seed needs no history, so it fits our time rule.

**Water Surface Wavelets, Jeschke and others, 2018.** [Record](https://research-explorer.ista.ac.at/record/134). ABSTRACT. A grid stores wave *amplitude* over place, direction and wavelength. Amplitude varies slowly, so cells may be larger than the waves; the fine shape comes from a repeating profile. Real time claimed; figures not seen. *Fault:* a simulated 4D grid, few directions, and wave heights with no fixed phase across cells (PRIOR). *Take:* the split itself: slow amplitude fields from the wind, fast phase from the FFT.

**Heitz and Neyret, 2018; Deliot and Heitz, 2019.** [HAL](https://hal.archives-ouvertes.fr/LJK/hal-01824773v1). ABSTRACT. A triangle grid; each corner owns a random patch of the source; three patches blend at any point. For a Gaussian source it is enough to keep mean and variance: `x = Σ w_i x_i / sqrt(Σ w_i²)` (formula PRIOR). More than 20 times faster than earlier noise by example. Non-Gaussian input needs a table to and from Gaussian. *Take:* **an FFT height, slope or displacement field is already Gaussian, so it needs no table**. Mikkelsen's version (R14) drops the histogram step, allows patches to turn, and warns that the average normal must be straight up.

**Lutz, Schoentgen and Gilet, 2024.** [doi](https://doi.org/10.1145/3675388). ABSTRACT. Tiling and blending made for FFT oceans, turnable, with fewer fetches. It is the closest published answer to our fault. Details not seen: first on the download list.

**Fournier and others, Dynamic Wave Trains, 2026.** [doi](https://doi.org/10.1111/cgf.70495). SECONDHAND (R4). Five to eight single-wavelength trains, each modulated by tiled Gaussian noise; direction and strength follow maps, so ripples turn with gusts and vanish in lee. Five trains cost 1.15 ms at 1080p and 5.72 ms at 4K on an RTX 3060. *Faults:* spiky spectrum fitted by hand, bending computed point by point, moiré from hardware filtering. *Take:* cat's paws may be one such train of about 0.3 m wavelength.

**Arc Blanc, Algis, 2025.** [arXiv](https://arxiv.org/abs/2503.03326). SECONDHAND (R4). Three 256² bands of 256, 16 and 4 m, cut without overlap. Heights 0.38 ms on an RTX 2070 Super, 1.55 ms with velocities. *Take:* sharp band cuts.

### 2.6 Glints

**Chermain and others, 2020.** [doi](https://doi.org/10.1111/cgf.14141). ABSTRACT. A dictionary of 1D lobes under 1 MiB; converges to the smooth lobe; single scattering. **Deliot and Belcour, 2023.** [doi](https://doi.org/10.1111/cgf.14866). ABSTRACT. Counts glinting facets per pixel by a random draw on an anisotropic grid. Costs not seen. I found nothing on the Zeltner paper.

*Fault for us:* both assume independent flakes. Water facets are smooth and moving. R6 adapts the second: multiply the smooth lobe by `1 − s + s·count/λ`, with a Poisson count whose mean is `λ = 2.4 p(slope) σ²` a pixel, so mean light is kept. *Take:* that, for 1 px to about 30 m footprints only. Nearer, the real waves glint. Farther, counts are so large that the lobe is right.

## 3. Wave and air physics

| Topic | What we use | Source, label |
| --- | --- | --- |
| Growing sea | JONSWAP with fetch laws | R1, R4, R13, READ |
| Shallow water | TMA: JONSWAP times a depth factor. Wavespectra uses the exact `tanh²(kd)/(1 + 2kd/sinh 2kd)` | R13 READ |
| Whole range down to ripples | Elfouhaily 1997, long and short parts; the only one here that handles centimetre waves | R2 READ as code |
| Slope of growth with distance | Kahma and Calkoen: `ε = 5.2e−7 X^0.9`, `ω = 13.7 X^−0.27` | SECONDHAND, [NOAA report](https://repository.library.noaa.gov/view/noaa/62217) |
| Physics of forecast models | WAVEWATCH III: input grows as `(U/c − 1)²`; long waves shelter short ones; no breaking below a threshold steepness (saturation 0.035²); short-wave breaking is driven by longer waves passing | R3 READ |
| Coastal model | SWAN: same balance plus surf breaking (γ 0.73), bed friction 0.038 m² s⁻³ and triads. It carries energy, not phase | SECONDHAND, [manual](https://swanmodel.sourceforge.io/download/zip/swantech.pdf) and [Baltic hindcast](https://arxiv.org/pdf/1705.00559) |
| Groups | Longuet-Higgins 1984: group length set by spectral width alone. Goda's mean run of high waves is 1.4 to 2.4 waves | ABSTRACT, [ADS](https://ui.adsabs.harvard.edu/abs/1984RSPTA.312..219L/abstract); SECONDHAND |
| Surf type | Iribarren `ξ0 = tanα / sqrt(H0/L0)`: spilling under 0.5, plunging 0.5 to 3.3, surging above | SECONDHAND, [Battjes 1974](https://journals.tdl.org/icce/article/viewFile/2921/2586) |
| Breaking depth | H/d 0.78 for a solitary wave on a flat bed; Battjes-Janssen mean 0.73; reefs 0.55 | R3 READ |
| Run-up | Stockdon 2006 | R12 READ |
| Ship wakes | Half-angle 19.47° up to a critical Froude number; the bright part narrows as 1/Fr for fast hulls | ABSTRACT, [Rabaud and Moisy](https://arxiv.org/abs/1304.2653); [Darmon](https://arxiv.org/abs/1309.6751) |
| Windrows | Lines of foam along the wind, 2 to 300 m apart, often 2 to 3 times mixed-layer depth; usual onset near 3 m/s | SECONDHAND, [Thorpe 2004](https://ftp.soest.hawaii.edu/kelvin/OCN665_old/papers/thorpe_arfm_2004.pdf), [Smith 2001](https://airsea.ucsd.edu/wp-content/uploads/sites/10/2019/12/Smith-2001.pdf) |
| Cat's paws | Dark moving patches: steep ripples show dark water instead of bright horizon sky; momentum enters in bursts | SECONDHAND, [LibreTexts](https://geo.libretexts.org/Bookshelves/Oceanography/Oceanography_101_(Miracosta)/10%3A_Waves/10.08%3A_Cat's_Paws) |

**Groups come free.** Any directional band of finite width gives groups and short crests. Our old sea failed because each size had only a few directions. No artificial envelope is needed on top of an FFT (DERIVED).

**Hurricane.**
- *Drag:* levels off near 33 to 35 m/s at about 0.0025 to 0.0026 (Donelan 2004, Powell 2003; SECONDHAND, [GRL](https://agupubs.onlinelibrary.wiley.com/doi/10.1029/2004GL019460)). WAVEWATCH's law falls beyond 30 m/s (READ).
- *Slope:* buoy slopes rise linearly to about 15 m/s, then more slowly, and level off above 30 m/s (ABSTRACT, [Davis and others 2023](https://repository.library.noaa.gov/view/noaa/59196)). These buoys see only waves longer than a few metres (PRIOR).
- *Foam:* whitecap cover stays constant at high wind, reported as 4%, while streaks of foam and spray join and then dominate; near 40 m/s they merge into a white-out ([Holthuijsen and others 2012](https://doi.org/10.1029/2012JC007983), ABSTRACT; the 4% from a [textbook chapter](https://ftp.soest.hawaii.edu/kelvin/OCN665_old/papers/Pages%20from%20The+Near-Surface+Layer+of+the+Ocean-2.pdf), SECONDHAND).
- *Consequence:* a hurricane is **not** a gale with more whitecaps. It needs two more layers: wind-aligned streaks, then airborne spray that hides the horizon.

**Titan.**
- Waves need 0.4 to 0.7 m/s at 10 m; ethane about 0.6 (Hayes and others 2013, ABSTRACT, [record](https://authors.library.caltech.edu/records/9bk4e-hb562)).
- Cassini glints on Punga Mare fit slopes of 6° ± 1°, waves about 2 cm high, wind about 0.76 m/s; wet mud is an alternative (Barnes and others 2014, ABSTRACT, [PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4959132/)).
- PlanetWaves (Detelich, Schneck, Perron and others): 1.5 m/s gives waves of 15 to 48 cm with periods 6 to 10.5 s; 4 m/s gives 2.7 to 3.2 m with periods up to 32 s; the threshold is almost never passed by daily winds (ABSTRACT, [USGS](https://www.usgs.gov/publications/modeling-seasonality-wind-driven-hydrocarbon-waves-titans-polar-lakes)).
- Check (DERIVED): `Hs ≈ 0.22 U²/g` with g 1.352 gives 2.6 m at 4 m/s, so plain JONSWAP with Titan's gravity lands close. Slowest ripple: 0.12 m/s at 3.4 cm (methane), against 0.23 m/s at 1.7 cm in water. Default Titan is a mirror; waves are the rare case, tall and very slow.

## 4. Light: glitter, foam, water colour

**Slope variance.** Cox and Munk 1954: total `0.003 + 0.00512 U` (READ in R6 and R10, quoting them; data end at 14 m/s). Along and across parts are PRIOR. Bréon and Henriot 2006 found near-perfect agreement from orbit ([copy](https://data-ww3.ifremer.fr/BIB/Breon_Henriot_JGR2006.pdf), ABSTRACT). Lenain and others 2019 agree by airborne lidar (ABSTRACT). Ebuchi and Kizu 2002 found a narrower, rounder law: total `(tan 16°)² = 0.082` at 14 m/s ([copy](https://data-ww3.ifremer.fr/BIB/Ebuchi_Kizu_JO2002.pdf), ABSTRACT). Cox and Munk gives 0.075 there, so the total is not lower; treat "narrower" with care until read.

**Whitecap cover.** `W = 3.84e−6 U^3.41` (Monahan and O'Muircheartaigh 1980; READ in R6 and R10). It passes 100% near 39 m/s (DERIVED), so it cannot be used in storms. Brumer and others 2017: `W = 7.38e−4 (U − 4.23)^1.42`, fitted 4.6 to 25 m/s, total foam including old foam (SECONDHAND, R5). It gives 0.5% at 8, 1.4% at 12, and 3.7% at 20 m/s, against Monahan's 0.5, 1.8 and 10.5%.

**Foam brightness.** Koepke 1984: 22% averaged over a whitecap's life; 20 to 55% when it breaks, down to 3 to 10% after 10 s (ABSTRACT, and [Dierssen 2019](https://www.frontiersin.org/articles/10.3389/feart.2019.00014/full) SECONDHAND). So fresh 0.5, fading; **not** 0.9.

**Foam life.** Callaghan and others 2012: 552 whitecaps; 0.2 to 10.4 s each; area-weighted 1.4 to 4.8 s; larger ones last longer; surfactants stretch the tail (SECONDHAND, R5). Growth then decay, not a jump then a pure exponential.

**Double counting.** If ε is set so that J < ε covers all of measured W, and foam then also lingers, foam comes out about ten times too much (R5: 30 to 40% against a target of 3.7%). Measured W already includes old foam. Set ε for *breaking* foam only, `W_A = W / (1 + τ_decay/τ_active)`.

**Water colour.** Pope and Fry 1997: least absorption 0.0044 m⁻¹ at 418 nm, 0.0565 at 550, 0.624 at 700 (ABSTRACT, [ADS](https://ui.adsabs.harvard.edu/abs/1997ApOpt..36.8710P)); 0.0092 at 450 and 0.2224 at 600 (READ, R6). Morel and Maritorena 2001 give attenuation from chlorophyll (SECONDHAND, [PDF](https://genius.ucsd.edu/Public/MorelMaritorena/Morel_and_Maritorena_JGR_01.pdf)); the form `Kd = Kw + χ C^e` is PRIOR. Below-surface reflectance `r = 0.089u + 0.125u²`, `u = bb/(a+bb)` (READ, R6). Clear deep water returns about 1%, so the open sea is dark blue and mostly reflects sky.

**Light through crests.** Red dies within a crest and blue is scattered away, leaving turquoise (R10 READ, which uses 3 m of water and single scattering). *Take:* path length from the wave shape, then `exp(−path·c)` in spectral bands and one scattering. That replaces the Atlas fit with something we can test.

**Bubbles.** They live 1.5 to 4 times longer than the foam above, 0.5 to 3 m deep, and leave a green trail (R6 READ, partly chosen by eye).

## 5. What a real sea looks like: target list

No picture was opened (section 0), so these come from descriptions. The Beaufort rows use wording found in search extracts of NOAA pages ([Storm Prediction Center](https://www.spc.noaa.gov/faq/tornado/beaufort.html), [Weather Prediction Center](https://www.wpc.ncep.noaa.gov/html/beaufort.shtml), [JetStream](https://www.noaa.gov/jetstream/ocean/waves/jetstream-max-wind-and-sea-scales)); marked PRIOR where the wording is from memory. **Before judging any render, someone must look at real photographs.** [NOAA's sea state PDF](https://www.weather.gov/media/marine/SeaState.pdf) is the first to try.

| # | State | Feature | Label |
| --- | --- | --- | --- |
| 1 | Calm, 0 to 1 | Mirror; ripples like scales, no foam; sky image stretched downwards | PRIOR |
| 2 | Calm | Smooth slicks, sharp-edged, beside ruffled water | SECONDHAND (NASA) |
| 3 | Light air | Cat's paws: dark patches tens of metres wide that move with gusts | SECONDHAND |
| 4 | Force 2 | Small wavelets, glassy crests, no breaking | SECONDHAND |
| 5 | Force 4 | Waves lengthen; white horses fairly frequent, yet foam covers well under 1% of the area | SECONDHAND, R5 |
| 6 | Breeze | Crests only a few wavelengths long, with gaps and groups; short waves cross at wide angles on aligned long ones | R1, DERIVED |
| 7 | Breeze | Old foam behind the crest is lacy and duller than the fresh patch on it | R5, R6 |
| 8 | Force 7 | Sea heaps up; foam starts to blow in streaks along the wind | SECONDHAND |
| 9 | Force 8 | 5.5 to 7.5 m waves (18 to 25 ft); crest edges break into spindrift; clear streaks | SECONDHAND |
| 10 | Force 10 | 9 to 12.5 m waves (29 to 41 ft), long overhanging crests, surface looks white | SECONDHAND |
| 11 | Force 12 | Air full of foam and spray, sea white, view cut short | SECONDHAND |
| 12 | Above 40 m/s | Streaks merge into a white-out; no separate whitecaps | ABSTRACT |
| 13 | Low sun | Green-blue light through thin crests, only when looking towards the sun | R6, R10 |
| 14 | Low sun | Glitter path: separate moving sparks near, a smooth band far; widens with wind | R6 |
| 15 | Surf | Crests turn parallel to the beach, bunch up and steepen; spill on flat beaches, plunge on steeper ones | R3, Battjes |
| 16 | Surf | White bore after breaking, then a thin sheet running up; foam lines left behind; rip gaps | PRIOR |
| 17 | Boat | V-shaped wake; bright turbulent strip behind the hull | Wake sources, PRIOR |
| 18 | Plane | Windrows; gust fronts as dark arcs; swell seen through wind sea at another angle | SECONDHAND, PRIOR |
| 19 | Orbit | Silver-grey glint, wide and dull where rough, narrow and bright where smooth | SECONDHAND, [NASA](https://science.nasa.gov/earth/earth-observatory/the-science-of-sunglint-84333/) |
| 20 | Orbit | Wind shadows trailing from islands, visible only inside the glint | SECONDHAND, same page |
| 21 | Orbit | Bands tens of km long from internal waves, rougher and smoother in turn; slicks flip from bright to dark across the glint (flip PRIOR) | SECONDHAND, [Sulu Sea](https://earthobservatory.nasa.gov/images/3586/internal-waves-sulu-sea) |
| 22 | Orbit, 10 m pixels | Several swell trains bending round an island and crossing | SECONDHAND, [ESA](https://www.esa.int/Applications/Observing_the_Earth/Copernicus/Sentinel-2/Sun_glitter_reveals_coastal_waves) |

## 6. Ranked choice of method

| Rank | Method | Verdict |
| --- | --- | --- |
| 1 | **FFT bands + slope and folding moments in mips + patches turned and shifted by place** | Build this |
| 2 | Closed-form wave packets from a seed | Add for swell fans, wakes, and storm swell crossing |
| 3 | One short wave train following the wind | Add for cat's paws if step 1's short band is not enough |
| 4 | Wavelet amplitude grid | Take the idea; do not simulate |
| 5 | Wave particles, shallow-water grids | Only near coasts and boats, if at all: both need history |
| 6 | Larger sum of plane waves | Reference check only |

### Recipe for step 1

1. **Bands.** Four of 256², cut sharply in k with no overlap. Example tiles 1021, 167, 27.7 and 4.7 m. **Scale the longest with the peak wavelength** (at least 6 λp); keep the shortest fixed. Turn the lattices against each other. Round no frequency to a loop.
2. **Spectrum.** JONSWAP with fetch and duration, Donelan-Banner spreading, capped at the fully grown limit, times the TMA depth factor. Ease γ from 3.3 to 1 near the cap; a hard switch makes Hs *fall* with fetch (1.75 to 1.44 m at 8 m/s, DERIVED). Swell is a separate band set with its own direction.
3. **Fields.** Height, two displacements, two slopes and three displacement derivatives make eight real fields, so four complex FFTs a band. Cost: 4 bands x 4 x 5N²log₂(N²) = 84 M flops a frame at 256², 377 M at 512² (DERIVED). Memory with moments and mips: about 8 MB and 34 MB for three RGBA16F maps a band.
4. **Moments.** Mip the slopes and their squares and cross product, and J and J².
5. **Repeats.** See below.
6. **Foam.** J from waves longer than about 1 to 2 m only; threshold from section 7; three stages: breaking patch (albedo 0.5), lace (falling to 0.1 to 0.2), and streaks along the wind. For the no-history rule, evaluate J at a few past times (t − 0.5, 1.5, 3, 5 s) at the same rest position and combine with the decay curve. atlantis rebuilds its history in the same way, from 16 samples at 8 Hz.
7. **Light.** Mean Fresnel, Beckmann lobe from moments, glint count in the middle range, spectral water body, crest path, foam.
8. **Mesh.** Rings that double, snapped to their own grid, with a morph on the outer 15 to 30%. A last ring at infinity gives the true horizon; on a planet the rings follow the curve.

### Removing the repeat

**Tile sizes with no common multiple do not fix the view from a plane.** With 5 m pixels only waves longer than 10 m are drawn, and these live in one or two bands. The eye then sees one tile repeating (DERIVED; R6 met the same). So the patches are needed on the *longest* band first.

- Triangle grid, patch about 3 to 6 λp across. Each corner gets a seeded random shift from its cell address, and is turned to the **local wind direction at that corner**.
- Blend with `w_i / sqrt(Σ w_i²)`. Ordinary weights (Σw = 1) lose two thirds of the variance where three patches meet equally, seen as a grid of calm spots (DERIVED).
- The weights vary in space, so slopes and J need the extra term `x_i ∇(w_i/√Σw²)`. Leaving it out makes light and shape disagree at seams.
- Second moments blend as `Σ w_i² E_i[s²] / Σ w_i²` plus the cross terms of the means.
- Change of wind *strength*: make the FFT for two or three sea states **with the same random numbers**, then interpolate their fields. Each wave has the same phase in both, so amplitudes mix without ghosts. This holds only for the same depth and the same tile sizes, so pick the tiles once per region from its longest waves (DERIVED).
- Turn whole patches, not the spectrum inside them, and turn swell by its own direction, not the wind's. Different turns in neighbouring patches make crossing crests in the overlap. Keep turns under about 15° between corners, which a smooth wind field does by itself.
- J and foam are not Gaussian: blend the displacement derivatives first, then compute J and coverage.
- Three patches triple the reads. Use them on the two longest bands; short bands need only an odd rotation.
- **Proof:** autocorrelation of a 50 km strip at 5 m pixels, before and after. No peak above the noise beyond the first few wave groups.

## 7. Constants

| Quantity | Value | Label |
| --- | --- | --- |
| JONSWAP | `S(ω) = α g² ω⁻⁵ exp(−1.25 (ωp/ω)⁴) γ^r`, `r = exp(−(ω−ωp)²/(2σ²ωp²))`, σ 0.07 below and 0.09 above the peak, γ 3.3 (range 1 to 7) | READ (R4, R13) |
| Fetch laws | `α = 0.076 (U²/(Fg))^0.22`, `ωp = 22 (g²/(UF))^(1/3)` | READ (R4). R7's page omits the ⅓ power |
| Fully grown cap | `ωp ≥ 0.855 g/U`, reached at `gF/U² ≈ 1.9e4`; α 0.0081 | READ (R4) |
| Duration as fetch | `t = 77.2 F^0.67 / (U^0.34 g^0.33)` s; use the smaller of true fetch and the F this gives | PRIOR (Coastal Engineering Manual) |
| TMA factor, quick form | `ωh = ω√(d/g)`; `½ωh²` up to 1, `1 − ½(2−ωh)²` to 2, then 1 | READ (R7) |
| Donelan-Banner | `D = β/(2 tanh βπ) sech²(βθ)`; with `x = ω/ωp`: β = 2.61x^1.3 below 0.95, 2.28x^−1.3 to 1.6, then `10^(−0.4 + 0.8393 exp(−0.567 ln x²))` | READ (R1, R4) |
| Hasselmann | cos^2s(θ/2); s = 6.97x^4.06 below the peak, 9.77x^(−2.33 − 1.45(Uωp/g − 1.17)) above; jumps at the peak | READ (R1) |
| Mitsuyasu | s = 11.5 (Uωp/g)^−2.5 times x^5 below, x^−2.5 above | READ (R1) |
| Swell shape | extra s = 16.1 tanh(ωp/ω) ξ², ξ from 0 to 1; renormalise the product | READ (R1) |
| Elfouhaily, long part | `kp = g(Ω/U)²`, `αp = 0.006√Ω`, `σ = 0.08(1 + 4Ω⁻³)`, `γ = 1.7` or `1.7 + 6 log Ω` above 1; `Bl = ½ αp (cp/c) Fp` | READ (R2). The demo itself doubts which log: check the paper |
| Elfouhaily, short part | `Bh = ½ αm (cm/c) exp(−¼(k/km − 1)²)`, `αm = 0.01(1 + ln(u*/cm))`, or `1 + 3 ln` above cm; km 370 rad/m, cm 0.23 m/s | READ (R2); km, cm PRIOR |
| Elfouhaily, spread | `Δ = tanh(¼ln2 + 4(c/cp)^2.5 + 0.13(u*/cm)(cm/c)^2.5)`, `F = (Bl+Bh)(1 + Δ cos 2φ)/(2πk⁴)` | READ (R2). Same up- and downwind: zero the half against the wind |
| Dispersion | `ω² = (gk + (σ/ρ)k³) tanh(kd)`, σ/ρ = 7.4e−5 m³/s² | READ (R6), form PRIOR |
| Drag | `10⁴Cd = 8.058 + 0.967U − 0.016U²`; hold u* = 2.026 m/s above 50.3 m/s | READ (R3) |
| Surface drift | 0.03 U along the wind, added as `k·u` | READ (R6) |
| Slope variance | total 0.003 + 0.00512U; along 0.00316U; across 0.003 + 0.00192U; slick 0.008 + 0.00156U | total READ (R6), rest PRIOR |
| Whitecap cover | `7.38e−4 (U − 4.23)^1.42`, zero below 4.23; hold near 4% above 20 to 25 m/s and add streaks | SECONDHAND; the hold is our choice |
| Foam threshold | `ε = 1 + σJ Φ⁻¹(W_A)`, σJ from the drawn long waves | READ (R5, R6) for total W; W_A is ours |
| Foam decay | area-weighted 1.4 to 4.8 s, use 3 s, longer for larger breakers; active stage 0.6 to 1.4 s | SECONDHAND; active READ (R6, chosen) |
| Foam reflectance | life average 0.22; fresh 0.5; thin 0.18; after 10 s 0.03 to 0.10 | SECONDHAND (R5) |
| Breaker index | 0.73 random seas, 0.78 solitary, 0.55 reef | READ (R3) |
| Run-up, 2% level | `R2 = 1.1(0.35β√(HL) + ½√(HL(0.563β² + 0.004)))`; `0.043√(HL)` when ξ < 0.3 | READ (R12) |
| Windrow spacing | 2 to 3 mixed-layer depths; 2 to 300 m | SECONDHAND |

**Check values** (DERIVED from the laws above, deep water):

| U m/s | Fetch km | Period s | λp m | Hs m | Slope variance | W Brumer | W Monahan |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | 50 | 3.7 | 22 | 0.56 | 0.029 | 0.05% | 0.09% |
| 8 | 100 | 5.8 | 52 | 1.75 | 0.044 | 0.5% | 0.5% |
| 12 | 100 | 6.6 | 69 | 2.5 | 0.064 | 1.4% | 1.8% |
| 20 | 300 | 11.3 | 200 | 7.3 | 0.105, beyond data | 3.7% | 10% |
| 35 | 300 | 13.6 | 291 | 12.0 | levels off | beyond fit | invalid |

The Kahma and Calkoen laws give 2.2 m at 12 m/s and 6.5 m at 20 m/s for the same fetches, so allow 10 to 15% between laws.

## 8. Faults to avoid, seen in others

- Waves 2.9 times too high from the normalisation trap, then "fixed" by hand.
- Foam on every ripple; foam twice counted; foam at 0.9 white.
- Bands fixed in size while the wind changes.
- Fading short waves with distance without moving their slope into roughness: the far sea turns to plastic.
- Changing k point by point with depth: crests tear, because phase is no longer continuous. Solve the phase over the depth map instead (R4, R10).
- Extending Cox-Munk or Monahan into storms.
- Isotropic filtering at grazing angles. A pixel is far longer than it is wide; R8 needed 5 taps along that axis.

## 9. Weakest points of this review

- The papers themselves were not read. Costs come through others, and no cost was seen for Bruneton 2010, wave packets, wavelets or either glint paper.
- The target list has not been checked against a single photograph.
- Constants marked PRIOR need a check: Cox-Munk along and across parts, duration law, km and cm.
- The patch-blending rules are my derivation. Lutz 2024 may already have better ones.

## 10. Downloads to ask for

Best single step: allow these hosts for the session, then upgrade labels. In order:

| Priority | Item | Host |
| --- | --- | --- |
| 1 | Lutz 2024, aperiodic ocean | dl.acm.org |
| 2 | Horvath 2015 (open copy) | cdn.shopify.com |
| 3 | Bruneton 2010; Heitz and Neyret 2018 | inria.hal.science |
| 4 | Atlas slides, about 99 MB | gpuopen.com |
| 5 | Beaufort and sea state photographs | www.weather.gov, www.spc.noaa.gov |
| 6 | Sunglint pages | science.nasa.gov, earthobservatory.nasa.gov, www.esa.int |
| 7 | Bréon 2006, Ebuchi 2002, Holthuijsen 2012 (hurricane sea photographs) | data-ww3.ifremer.fr |
| 8 | Dupuy 2012, LEADR | liris.cnrs.fr |
| 9 | Wave packets, wavelets | research-explorer.ista.ac.at, pub.ista.ac.at |
| 10 | Tessendorf notes; Fournier 2026; Hayes 2013; Morel 2001 | people.computing.clemson.edu, onlinelibrary.wiley.com, web.gps.caltech.edu, genius.ucsd.edu |
| 11 | Pope and Fry table, Ocean Optics Web Book | omlc.org, oceanopticsbook.info |
