# The microwave background and the birth of light

At the end of every line of sight is a wall of glowing gas, 13.9 Gpc away and 371 000 years after the start. This note says what it looks like, how to make it from the engine's seed, how to fly to it, and what to build.

Code: `photoreal/tools/objects/cmb/`. Pictures: branch `cloud/cmb-images`.

**Labels.** READ full text; ABSTRACT abstract, listing or search extract; SECONDHAND quoted by another source; DERIVED computed here; PRIOR from memory. **No paper could be opened in full in this run: the session's network allowed search results only.** So nothing here is marked READ, and every literature number should be read at source before it is relied on. The checks that matter do not rest on that: the solver was written from known equations and its results land on the measured values below.

## 1. What is there

### Spectrum

- An exact blackbody, T0 = 2.7255 K (2.72548 +- 0.00057, ABSTRACT 2007.02292 citing the FIRAS work). It peaks at 160.2 GHz in intensity per frequency (DERIVED). Expansion keeps the shape: T = T0 (1+z).
- The Sun moves at 369.82 +- 0.11 km/s towards l = 264.021, b = 48.253, which makes a dipole of 3362.08 +- 0.99 uK (ABSTRACT, Planck 2018 I and III). For any observer T(n) = T0 / (gamma (1 - beta.n)), exact, and the spectrum stays a blackbody along each ray. At high speed the same formula gives the bright spot ahead, and aberration must move the pattern too.

### Pattern

| Feature | Measured (ABSTRACT, Planck 2018 I peak table) | Our solver (DERIVED, unlensed) |
|---|---|---|
| TT peak 1 | l = 220.6 +- 0.6, 5733 +- 39 uK^2 | 221, 5755 |
| TT peak 2 | 538.1 +- 1.3, 2586 +- 23 | 537, 2619 |
| TT peak 3 | 809.8 +- 1.0, 2518 +- 17 | 815, 2606 |
| EE peak 1 | 145 +- 3, 1.11 +- 0.04 | 140, 1.11 |
| EE peak 2 | 398.3 +- 1.0, 21.45 +- 0.31 | 395, 21.6 |
| TE trough 1 | 146.0 +- 1.1, -46.7 +- 1.4 | 152, -46.0 |
| TE peak 1 | 308.2 +- 0.8, 117.1 +- 1.9 | 310, 120.8 |
| sigma8 | 0.811 +- 0.006 (Planck 2018 VI) | 0.823 |
| 100 theta* | 1.0411 +- 0.0003 | 1.0398 |

The third peak is 3.5% high. Lensing, which smooths peaks, is not in the tabulated curve; massless neutrinos and a simple recombination model take the rest. Good for pictures, not for fitting parameters.

What the eye should find: hot and cold spots about a degree across; finer grain down to 5 arcmin and then smoothness (photon diffusion wipes out anything finer); polarisation of a few per cent, radial and tangential rings about spots with the sign flipped between hot and cold (ABSTRACT, 1506.07135).

### Added on the way

- **Lensing** by matter in front bends rays by about 2.5 arcmin, coherent over degrees (PRIOR). We take the potential from the same field.
- **Clusters.** Hot electrons lift photons to higher energy: dark below 217.5 GHz, bright above (DERIVED null). A 10^15 Msun cluster at z = 0.3 has y = 2.4e-4 at its centre, about -600 uK at 150 GHz (DERIVED from the Arnaud+ 2010 profile; its P0 = 8.403 is ABSTRACT, the other shape numbers PRIOR). A WMAP study found the profile about 30% too strong for some clusters (ABSTRACT). Bulk motion adds -tau v/c at all frequencies.
- **Changing gravity** (integrated Sachs-Wolfe) adds large, faint patches, and is in the solver's source.
- **Reionisation** scatters 5.5% of the light again: it damps the fine pattern by exp(-tau) and adds the polarisation bump at l < 10. Ours is a smooth step at z = 7.7; the bubbles belong to `cloud/early-universe`.

### Recombination

DERIVED with an effective three-level atom, hydrogen and helium:

| z | Age | T | Free electrons per hydrogen | Sky by eye |
|---|---|---|---|---|
| 3000 | 64 kyr | 8180 K | 1.08 | blue-white, 4 times the Sun's disc |
| 1500 | 216 kyr | 4090 K | 0.96 | warm white, 0.2 of the Sun's disc |
| 1300 | 276 kyr | 3550 K | 0.57 | |
| 1090 | 371 kyr | 2970 K | 0.13 | orange, 3e7 cd/m^2, like a lamp filament |
| 800 | 620 kyr | 2180 K | 0.0035 | orange, 1e6 cd/m^2 |
| 500 | 1.3 Myr | 1370 K | 0.0007 | deep orange, 1600 cd/m^2 |
| 300 | 3.0 Myr | 820 K | 0.0004 | dull red, 0.02 cd/m^2 |
| 230 | 4.6 Myr | 630 K | 0.0003 | 4e-6 cd/m^2, the limit of sight |

The last scattering layer is 40 Mpc thick (comoving, full width at half height, z = 968 to 1171). The mean free path is 16 Mpc at its middle, 5 Mpc at z = 1200 and 1.6 Mpc at z = 1400. The true contrast of everything in it is a few parts in 100 000, so **to an eye the wall is perfectly smooth**.

One link worth having: the free electrons ripple about 5 times as strongly as the gas (ABSTRACT, Senatore, Tassev & Zaldarriaga 0812.3652/3658). Our slope rule d_e = d_b + 11.5 dT/T with dT/T = d_b/3 gives 4.8.

### Foregrounds of a disc galaxy

Synchrotron (nu^-3.1 in brightness temperature), free-free (nu^-2.1), spinning dust (a bump near 25 GHz), warm dust (19.6 K, beta 1.55), CO lines (not drawn). Dust rules above 200 GHz, synchrotron and spinning dust below 40 GHz, and the clean window is 70 to 150 GHz. Spectral numbers and the high-latitude levels they are tied to are PRIOR. Planck 2015 X (ABSTRACT) warns that the low-frequency parts are hard to separate from one another. Sky models such as PySM (ABSTRACT, 1608.02841) add small scales as random noise; ours come from the volume.

## 2. How others draw it, and what we take

All ABSTRACT unless marked. None of these gives a true fly-through of the layer; I found no published volume rendering of recombination as a place.

| Source | What makes it look good, method, cost | What is wrong or missing | We take |
|---|---|---|---|
| Cosmic Sculpture, 1610.00501 | Temperature as relief on a ball; the shape carries what colour cannot | A surface, no thickness | Exaggeration must be stated |
| Hayden dome shows (press accounts) | Blue-green false-colour shell as the end of the journey | A painted sphere | The journey; not the wallpaper |
| OpenSpace, Bock+ 2020 | One system from craft to early universe; volumes and level of detail | Sky shell | Nested scales |
| VIRUP, 2110.04308 | Whole universe in VR with sky survey layers | Same | Same |
| HiPS / Aladin, Fernique+ 2015 | Tile pyramid on HEALPix, loads what is seen | Needs special projection code | Paged pyramid; we prefer cube faces |
| HEALPix viewer, Frolov 2305.11507 | Exact pixel edges on the GPU at any zoom | One platform (Metal) | Do the mapping per pixel, not by mesh |
| Planck colour scale (ESA wiki) | One map for tiny ripples and a bright galaxy | Not even in lightness | Linear near zero, logarithmic above |
| Kovesi, 1509.03700 | Even lightness steps | Even at large scale only | Our diverging scale is built that way |
| Cabral & Leedom 1993; APS 2007 note on polarisation | Smeared noise shows direction everywhere | Hides strength | Texture depth follows polarised strength |
| Liguori+ 2003, astro-ph/0306248 | Sky from a primordial field in shells, with the full transfer function | All-sky only, one observer | Same idea on Cartesian octaves, so any observer |
| WebSky, Stein+ 2020 | Clusters, lensing and dust from one halo field. A talk slide gives 4336 CPU hours and 7.7 TB for the halo run (SECONDHAND) | Offline | Everything in front from one field |
| libsharp, 1303.4945; GPU versions | Harmonic transforms; up to 30 times faster on GPU than CPU | Global: no zoom, no other observer | Checks only |
| Hillaire 2016 (Frostbite) | Clouds with depth; integrates light over each step exactly | Single scattering plus tricks | Exact step integral, used here |
| Hillaire 2020 | Small tables for multiple scattering | Planet geometry | Tabulated mean opacity |
| Schneider, Nubis 2015-2022 | Cheap samples first, detail only near edges; about 2 ms | Sculpted shapes | Skip empty space; bake the field |
| Crassin+ 2009, GigaVoxels | Rays ask for the bricks they need; 5-20 fps on old hardware (slide) | | How our octree pages the layer |
| Polyphorm; THOR 2507.11603 | Cosmic gas by marching with a transfer function | Chosen colours | Colour from temperature only |
| THESAN gallery | Bubbles with depth and lit edges | Slices mostly | Opacity contrast is what gives form |
| Interstellar, James+ 2015 | Ray bundles stop flicker; film glare. Up to 100 h a frame (press) | Disc colour tuned down | Glare after linear light |
| Spencer+ 1995; Ritschel+ 2009 | Glare of the eye widens apparent range; real time on GPU | | Wide wings on everything |

What procedural versions usually get wrong: a painted ball with a hard edge; false colours shown as if real; fractal noise with no preferred size, where the true pattern has a strongly preferred one and an end; hard-edged fire or filaments, though the gas is smooth below 10 Mpc.

### Target features

| # | Feature | Shown |
|---|---|---|
| 1 | One preferred spot size, about 1 degree from home | yes, `fullsky`, `patch` |
| 2 | Finer spots within, then smooth below 5 arcmin | yes, `patch` |
| 3 | Large faint patches over tens of degrees | yes, `fullsky` |
| 4 | Polarisation following the spots | yes, `patch-polarised` |
| 5 | Spots grow to clouds that fill the view | yes, `approach`, clip |
| 6 | Near clouds hide far ones; soft edges | yes, `wall-1200`, `wall-300` |
| 7 | Hot gas white-yellow, cool gas ember | yes, raised contrast, stated |
| 8 | Fog closes in; detail fades near the middle | yes, `approach` last row |
| 9 | Colour of the whole sky with age | yes, `ages` |
| 10 | Blinding brightness further back | yes, `approach` last frame, `ages` |
| 11 | Cluster dark, then absent, then bright with frequency; shock | yes, `cluster` |
| 12 | Galaxy takes over at both ends of the spectrum | yes, `bands` |
| 13 | Structure over three decades in the layer | **no.** Nature has under two: 10 Mpc to the horizon. Adding finer detail would be false |

## 3. The seeded sky

`cloud/early-universe` grows its galaxies from octave lattices of hashed noise: spacing 512 cMpc, 256, 128 and so on. We use **the same hash, seed and windows**, bit for bit, and only change the kernel. There, noise times sqrt(P(k)) is density. Here, noise times sqrt(P_R(k)) is the primordial curvature R, and any other linear quantity is R times a transfer function S(k, time) from our solver.

Each S(k, time) is split over a band into a few products U(k) V(time) (1 to 9 terms, 0.4% cut). Each U gives one lattice volume; V weights samples along the ray. Three scalars hold the sky:

- **T**, the full line-of-sight source (temperature, gravity, Doppler, changing gravity);
- **psi_E**, whose second spin derivative is -(Q + iU), so polarisation is local and has no seams;
- **phi**, whose gradient bends the view.

**How far the link goes.**

- *Exact in linear theory:* a mass or void at the wall and the ripple it makes come from the same noise. An observer elsewhere sees a different cut of the same field: neighbours see nearly the same sky, and two observers over 28 Gpc apart share nothing. The volume near our own wall is where that other observer finds galaxies today.
- *What we cannot see:* the galaxies we see and the wall we see are different places. They share only scales larger than the gap between them, through lensing and changing gravity, and both use the shared field.
- *From the field:* noise bands 0-5 for the whole sky, that is, 90% of the temperature power at l = 500, 68% at 800 and almost none past 1000. The close patch and the layer use bands 0-7, nothing random.
- *Drawn at random:* the missing power of the whole-sky map above that, from the spectrum, with the right T-E link. A page made on demand replaces it with field detail. **The swap would be a visible change in fine grain**, so the renderer should fill pages from the field from the start and use random detail nowhere.
- *Limits:* kernels stop at 28 cells (14 Gpc for the coarsest), so the very largest scales (l = 2, 3) are approximate. Early-universe scales its density by the Eisenstein-Hu fit to sigma8 = 0.810; ours comes out at 0.823, a 1.6% mismatch in amplitude.

The projected map has the power theory gives for the same bands to about 2 to 5% (tested).

## 4. A place, not wallpaper

**Stopped clock.** The world is frozen as Home sees it: a place at distance rho is shown at the age its light left. Time then runs back with depth, and recombination is a shell at 13.88 Gpc. The camera moves through that frozen world. Extinction per comoving Mpc is n_e sigma_T a. Light arriving from z at a camera standing at zc has its temperature multiplied by (1+zc)/(1+z). That one rule joins 2.7 K at home to 3000 K in the wall without a break:

| To go | z there | Mean sky | By eye |
|---|---|---|---|
| 13.9 Gpc (home) | 0 | 2.7 K | nothing |
| 2.4 Gpc | 28 | 79 K | nothing |
| 600 Mpc | 200 | 548 K | nothing |
| 300 Mpc | 386 | 1050 K | dull red, 9 cd/m^2, a dim room |
| 120 Mpc | 666 | 1820 K | bright orange |
| 0 | 1090 | 2970 K | orange, painful |
| 45 Mpc past | 1374 | 3750 K | blinding warm white |

The layer is marched front to back with scattering and glow; the source is the local mean light plus the Doppler term from the gas velocity. In this gas scattering beats true absorption by far, so "glow" is trapped blackbody light, scattered, not freshly emitted.

**Contrast.** One gain multiplies every ripple alike: temperature, electron density and velocity. Gain 1 is the truth and is blank (`true-contrast`, first tile). The approach pictures use about 3000 to 12 000 and say so. Until the real sky passes 2700 K, wavelengths are scaled so that its mean looks like 2700 K. Opacity ripple is held to 1 in the logarithm and temperature ripple is softly limited, so at such gains the picture shows where things are, not their linear size.

**Now everywhere.** With one clock for all space there is no wall. Every place is 13.8 Gyr old and filled with 2.7 K radiation from all sides. To join the modes, slide the age of a place from "now" to "now minus light time" by a factor s from 0 to 1, for matter and radiation alike: at s = 0 the layer is beyond reach, and as s rises it comes in from infinity, first over the far horizon, to 13.9 Gpc at s = 1. The background *seen from home* must stay the same throughout, because it is light already here: read it from the sky map at every s, and allow the marched layer only at s = 1.

**A real traveller** is a third case: moving out takes time, the wall recedes and cools, and it can never be reached. The flight is possible only in the stopped clock. The interface should say so.

**Seams between levels.** Far: one shell map. From about 3 Gpc: baked pages. Both are cut from the same field, so shapes agree across the swap, but the map holds the layer's thickness as seen from home and the pages hold it for the moving eye. The clip cross-fades between 3.1 and 2.3 Gpc.

## 5. In the renderer

Checked against `cloud/octree-base`. Background light belongs in the one march as the light a ray ends on:

    L = L_bg(n, band) * exp(-tau) + integral of S exp(-t) dt,   L_bg = B_nu(T(n))

- **Every band from about 1 GHz to 1 THz.** The present sky adds galaxies behind the transmission, `i_total = i_fg + t_fg * (i_bg + ...)` (`src/shaders/photometric/sky-and-lensing.wgsl:107`, sky from line 91). The background goes in that bracket, ahead of the test for zero field density, since it is not a galaxy setting. Bands stop in the infrared today, so the full-spectrum work must come first.
- **Dust floor.** `dust_ir_emit3` (`src/shaders/photometric/volume/dust-ir.wgsl:35`) emits only absorbed starlight. Add the background to the heating: T_d^(4+beta) = T_star^(4+beta) + (T0(1+z))^(4+beta). A cloud is then seen by contrast, (B(T_d) - B(T_cmb)) (1 - exp(-tau)), and vanishes when it is no warmer than the sky (da Cunha+ 2013, ABSTRACT). The loop above does this by itself once L_bg is not black.
- **Early gas.** The same T0(1+z) sets spin temperature and Compton cooling in `cloud/early-universe`.
- **Jets.** Electrons scatter the background into X-rays with power per electron scaling as (1+z)^4 (ABSTRACT, 1901.00057). It beats synchrotron below B = 3.2 (1+z)^2 uG (SECONDHAND, from the 0.32 nT form). The jet needs one number, U_cmb(z), and its beaming.
- **Clusters.** Two integrals along the same march through the hot gas, y = integral of n_e kT sigma_T/mc^2 and tau v/c, multiply L_bg. X-rays come from the same n^2.
- **Tone.** The sky is at 2.7 K +- 0.0001; subtract the mean in 32-bit before anything is stored in 16-bit floats. Half floats keep 11 bits, so T itself cannot hold the ripples.

## 6. What must be built

Memory is computed from sizes. Costs are operation counts, not timings.

| Piece | Exists (`cloud/octree-base`) | Missing | Inputs, seed | Memory | Cost | Distance | Depends on | Cheapest / better |
|---|---|---|---|---|---|---|---|---|
| Mean background in each band | `planck()` for optics only, `observe/budget.ts:27` | Bands below 1 THz; term in the sky sum | T0, z, observer speed | none | 1 exp per pixel per band | all | full spectrum bands | per frame constant / dipole and aberration per pixel |
| Dust floor and contrast | `volume/dust-ir.wgsl:35` | Background heating | z | none | 1 pow per sample | all | row above | |
| Tables | CPU here | Ship as data: x_e(z), opacity, U(k), V(time) | cosmology | under 100 KB | none | all | | |
| Sky map | no | Page filler, 3 scalars on cube faces, r16f after mean removed | shared field seed | 1024^2 x 6 x 2 B = 13 MB each; T only is enough for most | 1 read, +2 for lensing, +8 for polarisation | beyond 3 Gpc | noise of early-universe | T at 512^2 (3 MB) / three maps plus pages |
| Finer sky pages | octree paging | Fill at 5 arcmin and finer | same | 256^2 x 2 B each | fill: about 40 samples per texel per band, each 1-8 volumes | zoomed in | page cache | stop at l = 2000 / 4000 |
| Layer pages in the octree | page pool, march | Three fields (temperature, electron ripple, velocity potential), rgba16f | same | as baked here: 22 MB near, 40 MB far; a frustum needs less | per pixel: 62 steps at 300 Mpc, 21-46 in the fog (default) | within 3 Gpc | one more primitive kind in the march | 31 steps, 8 Mpc cells / reference 127 steps |
| Redshift of light in transit | no | One factor (1+zc)/(1+z) on source temperature | rho | none | 1 multiply | within 3 Gpc | layer pages | |
| Eye colour of a blackbody | `spectra.ts` bands | 1D table, 300 to 60 000 K | none | 4000 x 3 floats | 1 read per step | T above 600 K | | |
| Cluster shadow | no | y, tau v/c accumulators | hot gas field | 2 channels | 2 adds per step | any | cluster gas | analytic profile / full field |
| Galaxy foregrounds | gas, dust fields | Synchrotron, free-free, spinning dust emission | field strength, electrons | none new | 4 terms per step | inside a galaxy | radio bands | |
| Instrument | `observe/*` | Microwave channels: beam, noise | table in `foreground.py` | none | existing blur | home | bands | |

**Nothing here needs a second tree or a separate renderer.** The one addition to the march is that pages far out are laid on curved shells (x, y, distance), which makes the layer 40 cells thick instead of 300. If that is unwelcome, ordinary octree nodes that touch the shell work too, at more pages.

**Build order.** 1. mean background and dust floor; 2. tables; 3. sky map from the shared field; 4. dipole and instrument channels; 5. cluster shadow; 6. foreground emission; 7. layer pages and flight; 8. finer pages and polarisation.

**Settings.** Reference, default and cheap are in `layer.view(quality=)`. Steps per ray from 300 Mpc: 127, 62, 31. `quality.png` shows them with differences raised 30 times: the default differs from the reference by 0.4% of white on average and looks the same; the cheap one differs by 1.2% and **shows faint contour rings in the difference and, at high gain, in the picture**, so it needs a per-pixel start offset (blue noise, already in the engine) before use. Motion was judged only on the default setting. Two things did the work: because time depends on place in the frozen world, all the time terms and noise bands collapse into three baked numbers; and steps follow the mean free path.

## 7. What is exact and what is not

| Part | Status |
|---|---|
| Blackbody, redshift, dipole, distances, luminance integral | exact |
| Gaussian field, geometry, step integral | exact to stated truncation |
| Solver | linear theory; massless neutrinos; hierarchy cut at l = 12 |
| Recombination | effective three-level; no radiative transfer corrections; a few per cent of x_e |
| Electron ripple | local slope of the mean history |
| Light source in the layer | local mean light plus Doppler; angle dependence beyond that dropped |
| Lensing | straight rays, bands 0-3 |
| Whole-sky detail above l about 600 to 1000 | partly, then wholly, random |
| Galaxy in front, merger shapes | stand-ins |

Tests: `pytest test_cmb.py`, 15 checks, all pass. They run apart (`-k`), each under a minute.

Bugs found on the way, worth guarding against in the GPU version: rays lying exactly in a page face lost their light (a one-pixel seam down a meridian); the polarisation operator had the wrong sign, which turns every direction by 90 degrees and is invisible except in the T-E correlation; mirrored patch edges made the polarisation 2.5 times too strong; an underflow guard in the harmonic check hid 10% of the power; the Doppler term in the layer march had the wrong sign, which looked fine in every still and showed only as a mismatch in the clip's cross-fade.

The layer and the sky map now agree: from 2.7 Gpc short of the wall the two views correlate at 0.94 (0.49 with the wrong sign), and `test_layer_matches_sky` holds them to it. The march is 12 to 14% weaker there, from its smoother lookup and coarser pages.

Close patch, measured: rms temperature 102 uK (theory 101 above l = 30), rms polarisation 6.3 uK (theory 6.4), B under 2.5% of E in power. Kernel power across band overlaps is right to 4%; the ripple comes from cutting kernels at 28 cells.

## 8. Passes

See `rounds/` on the images branch.

1. First march: pink-white clipping at 548 K, flat fog.
2. Light scaled to 3000 K at first, contrast set by a stated gain: depth appears; khaki colour, arcs in the fog.
3. Sampling at the middle of each step removed the arcs; colour still tan.
4. Film curve given the slope of a real print: ember to yellow to white. Kept.
5. Finer pages for the middle distance; softer limit on ripples inside the fog.
6. The view along the layer, five rounds: page edges showed as a flat-topped horizon, then pale colour from too much gain; fixed with wider pages, less gain and a stated 2500 K mean.
7. Doppler sign corrected; every layer view drawn again. Exposure raised, and the matched sky set to 2700 K for a warmer glow.

What still gives it away: close to the wall there is nothing small to focus on, so stills look like an out-of-focus photograph. That is the truth of the gas. Motion helps, because near clouds slide over far ones. A next pass could try polarised light seen through a filter, or the slow swelling of sound waves as the clock runs.

## Downloads to ask for

Access to arxiv.org and aanda.org for full texts. No data files are needed.

## Sources

Extracts seen in this run: [Planck 2018 I](https://arxiv.org/pdf/1807.06205), [Planck 2018 VI](https://arxiv.org/abs/1807.06209), [Planck 2015 X](https://arxiv.org/abs/1502.01588), [Planck 2015 XVI](https://arxiv.org/pdf/1506.07135), [Planck 2018 III](https://arxiv.org/pdf/1807.06207), [temperature and motion](https://arxiv.org/pdf/2007.02292), [perturbed recombination](https://arxiv.org/abs/0812.3652) and [companion](https://arxiv.org/abs/0812.3658), [Arnaud+ 2010](https://ar5iv.labs.arxiv.org/html/0910.1234), [da Cunha+ 2013](https://arxiv.org/pdf/1302.0844), [jets and the background](https://ar5iv.arxiv.org/html/1901.00057), [PySM](https://ar5iv.labs.arxiv.org/html/1608.02841), [Liguori+ 2003](https://arxiv.org/pdf/astro-ph/0306248), [WebSky](https://ui.adsabs.harvard.edu/abs/2020arXiv200108787S), [libsharp](https://arxiv.org/pdf/1303.4945), [Cosmic Sculpture](https://arxiv.org/pdf/1610.00501), [HEALPix viewer](https://arxiv.org/pdf/2305.11507), [HiPS](https://www.aanda.org/10.1051/0004-6361/201526075), [Planck palette](https://wiki.cosmos.esa.int/planckpla2015/index.php/Planck_high_dynamic_range_colour_palette), [Kovesi](https://arxiv.org/pdf/1509.03700), [Cabral & Leedom](https://cs.brown.edu/courses/cs237/2000/1999/cabral.pdf), [polarisation by line convolution](https://meetings-archive.aps.org/apr/2007/y11/2), [Hillaire 2016](https://media.contentapi.ea.com/content/dam/eacom/frostbite/files/s2016_pbs_frostbite_sky_clouds.pdf), [Hillaire 2020](https://diglib.eg.org/handle/10.1111/cgf14050), [Nubis 2015](https://www.advances.realtimerendering.com/s2015/The%20Real-time%20Volumetric%20Cloudscapes%20of%20Horizon%20-%20Zero%20Dawn%20-%20ARTR.pdf), [Nubis 2022](https://advances.realtimerendering.com/s2022/SIGGRAPH2022-Advances-NubisEvolved-NoVideos.pdf), [GigaVoxels](https://publications.graphics.tudelft.nl/papers/423), [THESAN images](https://wwwmpa.mpa-garching.mpg.de/thesan/images.html), [Polyphorm](https://www.sci.utah.edu/~beiwang/visastro2020/VisAstro2020-CosmicWeb.pdf), [THOR](https://arxiv.org/pdf/2507.11603), [Interstellar](https://arxiv.org/abs/1502.03808v1), [Spencer+ 1995](https://w1.graphics.cornell.edu/pubs/1995/SSZG95.pdf), [Ritschel+ 2009](https://resources.mpi-inf.mpg.de/hdr/TemporalGlare), [OpenSpace](https://par.nsf.gov/servlets/purl/10200184), [VIRUP](https://arxiv.org/pdf/2110.04308), [Scientific American on the orange sky](https://www.scientificamerican.com/article/the-quest-to-unlock-the-secrets-of-the-baby-universe/). Ma & Bertschinger 1995, Seljak & Zaldarriaga 1996, Callin 2006, Peebles 1968 and Wyman+ 2013 are used from memory (PRIOR).
