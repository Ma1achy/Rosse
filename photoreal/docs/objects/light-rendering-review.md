# How light in air and cloud is worked out: review of sources

23 Dec 2026, for `sky-light.md`. **No paper could be opened.** arXiv, NASA, Copernicus, the SIGGRAPH course site, university and picture hosts were all refused, by the shell and by the page reader; only a search service answered. So nothing here is READ. ABSTRACT: search text quoting or describing the source itself. SECONDHAND: another source describes it. PRIOR: memory, one look needed before a number is relied on. DERIVED: our own test. Sources already covered in `air-rendering-review.md` and `cloud-rendering-review.md` are only named again where they matter for light.

## 1. Methods

| # | Source | Method | What it stores | Cost reported | Error, known failures | What we take |
|---|---|---|---|---|---|---|
| **Air** | | | | | | |
| 1 | Bruneton & Neyret 2008 | all orders of scattering in tables | 4-D tables by height and three angles | 5 s to fill, 2008 hardware (ABSTRACT, earlier review) | one air for the whole planet; no cloud in it | one table for all views |
| 2 | Elek & Kmoch 2010; Elek 2009 | spectral tables, air and water | as 1, more wavelengths | not found | - | more than three bands |
| 3 | Hosek & Wilkie 2012 | dome fitted to brute force, fully spectral, with ground albedo (ABSTRACT) | small coefficient set | a formula a pixel | ground level, sun above horizon | target |
| 4 | Hillaire 2020 | small tables; later light as a geometric series, taken as even in all directions | tables of 192 x 108 and less | phone to PC (ABSTRACT) | 8-21 % open sky, up to 53 % near a low sun (DERIVED, planet-air) | sky table for the background |
| 5 | Wilkie et al. 2021 ("Prague") | fitted radiance and attenuation, any height, after sunset, with polarisation | large data file | - | Earth only | target for twilight |
| 6 | Linan 2023 (Zaragoza thesis) | real-time spectral air with approximate multiple scattering (ABSTRACT) | as 4 | - | a thesis | four chosen bands, as planet-air found |
| 7 | Schneegans et al. 2024 | tables with true Mie phase functions, Mars (ABSTRACT) | as 1 | a few reads a pixel | one haze a planet | true phase functions |
| 8 | planet-air (this repository) | harmonics of the light field by height and star angle | 15 numbers x 44 x 59 | about 2-3 s to solve | 2-4 % (DERIVED there); **1-2 % against our tracer** (DERIVED here) | used unchanged as the background |
| **Cloud, closed forms** | | | | | | |
| 9 | Wrenninge, Kulla & Lundqvist 2013 | a sum of softened single scatterings ("octaves") | nothing | one read a term | shape set by eye; **49 % rms here, 43 % too dark** (DERIVED) | contestant |
| 10 | Hillaire 2016, Frostbite; Unreal's cloud documentation | energy-keeping step; octaves; the manual advises one | shadow map | one octave advised for speed (ABSTRACT) | as 9 | the step; contestant |
| 11 | Bouthors et al. 2006, 2008 | slab solutions fitted to the "collector area" on the lit surface, order by order (ABSTRACT) | fitted tables | 2-10 frames/s in 2008 (ABSTRACT) | mesh clouds | slab contestant |
| 12 | Premoze, Ashikhmin & Shirley 2003; Premoze 2004 | small-angle path integral | blur widths along the light's way | - | can be biased (SECONDHAND, Max & Schussman) | the idea of light bent many times by a little |
| 13 | Tessendorf | small-angle theory for the forward part (ABSTRACT) | - | offline | forward light only | same |
| 14 | Goudsmit & Saunderson 1940 (PRIOR) | exact spread by angle after any number of small bends: moments fall as exp(-t(1 - chi)) | one 2-D table | one read | path length differences left out | **our table of small bends** |
| 15 | Schneider 2015-2023, Nubis | Beer law, "powder" term, and since 2023 a voxel grid of star depth and a height-based ambient term (SECONDHAND) | 3-D grid of depth | 2 ms on PS4 for the first (ABSTRACT); none found for the last | taste, not transport | depth stored near the eye |
| **Similarity and truncation** | | | | | | |
| 16 | Wyman, Patterson & Wilson 1989; Zhao, Ramamoorthi & Bala 2014 | media that spread light alike with fewer scatterings; higher orders need a new phase function | altered coefficients | 3.6-3.7 times faster than the full path tracer (ABSTRACT, from a figure) | first order only near surfaces | the grid's scaled medium |
| 17 | Joseph, Wiscombe & Weinman 1976 (PRIOR) | delta-Eddington: a share of the peak counts as unscattered | - | - | 9-12 % near a surface under a low star, 1-4 % elsewhere (DERIVED, `slab1d.py`) | the same, with share g^2 |
| 18 | Nakajima & Tanaka 1988 | truncated solution, then the true phase function put back for the first scattering (TMS) and the second (IMS) | - | - | under 1 % reported for later versions in haze (ABSTRACT) | the split between beam and grid |
| **Diffusion** | | | | | | |
| 19 | Stam 1995; Max et al. 2004 | diffusion inside cloud cores | grid | offline | invalid near edges and in thin parts (SECONDHAND through 20) | contestant |
| 20 | Koerner et al. 2014 | flux-limited diffusion | grid, one number | 0.6 s against 0.4 s plain and 23 minutes traced (ABSTRACT) | better at edges; "ad hoc" by its first author's later paper (ABSTRACT, 21) | contestant |
| 21 | Koerner & Jakob 2018 | P_N, higher harmonics on a grid (ABSTRACT) | grid, many numbers | - | - | what to do if four numbers are not enough |
| **Carried on a grid** | | | | | | |
| 22 | Geist et al. 2004; Geist & Westall | "lattice-Boltzmann lighting": light hops between cells; tends to diffusion (ABSTRACT) | a number for each link of a cell | not real time then; GPU later | one cell a step, so slow to settle | **nearest relative of our first idea** |
| 23 | Kaplanyan & Dachsbacher 2010; Billeter et al. 2012 | light propagation volumes, with scattering | low harmonics a cell | real time (ABSTRACT) | even, isotropic media; light smears | contestant ("six directions") |
| 24 | Fattal 2009 | light propagation maps, against ray effects and smearing (PRIOR; not found by search) | map for each direction | offline | - | why many directions matter |
| 25 | Elek et al. 2014 | grids turned along the light's main directions (ABSTRACT) | one lobe a cell for each grid | real time, no figure found | a grid for each light | beam kept out of the grid |
| 26 | Evans 1998, SHDOM | ordinates for carrying, harmonics for storing, short characteristics (ABSTRACT) | up to hundreds of numbers a cell | memory is the limit (ABSTRACT, Pincus & Evans 2009) | biased until converged (same) | **the pattern of our solver** |
| 27 | Kunasz & Auer 1988 (PRIOR) | short characteristics: a cell reads only its upwind neighbours | - | - | smears a little a step | the sweep |
| 28 | Larsen, Morel and others on thick cells | simple schemes fail when a cell is optically thick; diffusion as an accelerator (ABSTRACT) | - | - | acceleration weakens where media change sharply (ABSTRACT, 2003) | leaning sources in cells; coarse correction |
| **Points, beams, caches** | | | | | | |
| 29 | Jarosz et al. 2008, 2011; Krivanek et al. 2014 | radiance caching with gradients; photon beams; points, beams and paths joined | cache or photon map | "orders of magnitude" over path tracing for the cache (ABSTRACT) | kernel bias; many bounces in white cloud | - |
| 30 | Marco et al. 2018 | caching with second derivatives and shadows (ABSTRACT) | cache | no figure found | - | - |
| 31 | Elek et al. 2012 | photon map kept from frame to frame for clouds (ABSTRACT) | photon map | interactive | noise in motion | warm start from the last frame |
| 32 | Lin, Wyman & Yuksel 2021 | ReSTIR for volumes | reservoirs a pixel | 55 ms single, 142 ms three bounces (ABSTRACT; hardware not given) | three bounces, where cloud needs hundreds; needs a denoiser | nothing for thick cloud |
| **Learned** | | | | | | |
| 33 | Kallweit et al. 2017 | network predicts the light from a hierarchy of density samples | network | seconds a picture (ABSTRACT) | "substantially higher" bias on shapes it was not trained on (ABSTRACT) | the list of looks to reach |
| 34 | Hu et al. 2023 (MRPNN) and two 2026 preprints | smaller networks with physical inputs (ABSTRACT) | network | real time claimed | claims unchecked | not tried: a physical method did not lose |
| 35 | Sloan et al. 2002 and followers | precomputed transfer; clouds with sky light in harmonics (SECONDHAND) | a vector a point | one dot product | shape must not change | - |
| **Film** | | | | | | |
| 36 | Fong, Wrenninge, Kulla & Habel 2017 (Pixar, Sony, Disney course) | path tracing has taken over; many scatterings are the dearest case (ABSTRACT) | - | - | - | null-collision tracing for the truth |
| 37 | Novak et al. 2014; Kutz et al. 2017 | ratio and residual tracking; spectral tracking | - | - | band weights drift apart over many scatterings (met here: DERIVED) | the tracer |
| 38 | Disney 2021, *Raya* | octaves of direct light early on; path tracing for the finals (ABSTRACT) | - | - | - | - |
| - | Weta, Manuka on clouds | searched, not found | | | | |
| - | Microsoft Flight Simulator 2020, 2024 | no talk or paper found; a report of a 2024 developer stream says fog, cloud and haze now share one scattering system, which removed the line on the horizon (SECONDHAND) | | | | the same aim as ours |

## 2. Radiation in real clouds

| # | Source | Finding | Use |
|---|---|---|---|
| 39 | I3RC, Cahalan et al. 2005 | step cloud, 32 columns, mean depth 10; 13 of 16 codes agree within 0.5 % (ABSTRACT) | test of the tracer |
| 40 | Mayer, MYSTIC phase 1 report | two rows of the step cloud's shares stand in the search text without their headings: .32473 / .47666 / .19861 and .43065 / .41840 / .15095; each sums to 1 (ABSTRACT) | **our tracer gives .3249 / .4765 / .1986 for the star at 60 degrees, albedo .99.** The second row was not matched to a case |
| 41 | Hogan et al. 2016, 2019, SPARTACUS | light through cloud sides, and light trapped between cloud and ground; the trapping alone changes the mean effect between 1.7 and 19.6 W/m2 (ABSTRACT) | cloud and ground must share one solution |
| 42 | Marshak et al. 2006; Vant-Hull et al. 2007 | cloud sides seen near the point opposite the sun are lit, farther off shaded, and retrievals go wrong (ABSTRACT) | lit and shaded sides scored apart |
| 43 | Liu et al. 2026 | clear air beside small cumulus is 20-25 % brighter than far from it (ABSTRACT) | air lit by cloud: comes out of the grid |
| 44 | Thomason & Krider 1982; Koshak et al. 1994; Luque et al. 2020 | lightning in cloud as diffusion or photon paths; pulses widened by tens of microseconds; light leaves over 60-70 % of the cloud's width (ABSTRACT) | lightning lights the whole tower |
| 45 | Patat et al. 2006; Koomen et al. 1952 | twilight brightness measured; single scattering rules to 5 degrees below the horizon (ABSTRACT); **no table of numbers could be read** | wanted for a check |
| 46 | Wikipedia's table of luminances | sunlit cloud 10,000 cd/m2, clear sky 7,000, overcast 2,000 (SECONDHAND) | order of size only |
| 47 | Gedzelman & Lock 2003 | corona seen from depth .001, best colour .05 to .5, washed out by 4 (ABSTRACT) | test of the table of small bends |
| 48 | Forster et al. 2017, 2022 | 22 degree halo with a quarter of cirrus; 37 % smooth crystals fit best (ABSTRACT) | share of smooth crystals |
| 49 | Lynch, "Optics of sunbeams" | beams show best within 15 degrees of the sun and of the point opposite; clear, not hazy, air makes them common (ABSTRACT) | where to look for shafts |

## 3. What this led to

1. Nothing cheap that works from a point's own depth can light twilight, fog or the shaded side: the light there comes from elsewhere. Some record of light in space is needed.
2. Every such record that failed did so for one of three reasons: the star's beam was put in it and smeared; it had too few directions; or it moved light one cell at a time.
3. So: beam apart, by a table; many directions, few numbers kept; whole planes swept, with coarse blocks to carry the slow part. That is SHDOM's pattern cut down until a game could hold it.
